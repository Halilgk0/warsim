// Flare ve chaff: füzeye karşı atılan aldatıcılar (2026-12-26, kullanıcı: F8U-2'de "karşı tedbirler varmış").
//
//  - Flare: jet egzozundan parlak yanan fişek; ısı güdümlü füzeyi kendine çeker. Chaff: radar dalgasını yansıtan binlerce ince lif; radar
//    güdümlüyü şaşırtır. Yanlış aldatıcı işe yaramaz.
//  - Pilot üzerine gelen füzeyi gördüğünde (ai/missiles.ts missileBreak) kaçış dönüşüyle birlikte yarım saniyede bir atar.
//  - Kural basit: aldatıcı parladığı an (BLOOM) atan uçağa gelen her uygun füze için bir kez zar atılır (MissileDef.lure). Tutarsa füze
//    hedefini kaybeder ve düz gider; güneşe ya da sıcak zemine aldanan füzeyle aynı yol. Paylar tahmindir (kaynak vermiyor).
//
// Atıcıların verisi aircraft/dispensers.ts'te (F8U-2'de AN/ALE-29, Buccaneer ve F-104G'de AN/ALE-40).

import { Vector3 } from 'three';
import type { World } from './world';
import type { Aircraft } from './aircraft/aircraft';
import type { DecoyDef } from './aircraft/dispensers';
import { loseTarget, type Missile } from './missiles';
import { G } from '../core/math';
import { sigma } from './atmosphere';
import { groundLevel } from './terrain';
import { rand, rnd } from './rng';
import { L } from '../i18n';

/** Havadaki bir flare ya da chaff bulutu. */
export interface Decoy {
  id: number;
  flare: boolean;
  team: number;
  ownerId: number;
  pos: Vector3;
  /** Önceki adımdaki konum (çizimin ara değeri). */
  prev: Vector3;
  vel: Vector3;
  /** Atıldığı andaki yönü (chaff bulutu bu yönde uzar; çizim). */
  dir: Vector3;
  t: number;
}

/** Fişeğin parladığı / lif bulutunun açıldığı an (s). */
export const BLOOM = 0.35;
/** Flare'in yandığı, chaff bulutunun göründüğü süre (s). */
export const FLARE_LIFE = 5;
export const CHAFF_LIFE = 11;
/** Hava direnci (1/m, deniz seviyesi) ve yerçekiminin payı: flare taş gibi düşer, lifler hemen durup havada asılı kalır. */
const FLARE_DRAG = 0.0046;
const CHAFF_DRAG = 0.25;
const CHAFF_FALL = 0.01;
/** Kutudan çıkış hızı (m/s) ve pilotun iki fişek arası (s). */
const EJECT = 28;
const GAP = 0.5;

const _rt = new Vector3();

/** Uçaktan bir flare ya da chaff atar; kalmadıysa false. */
export function releaseDecoy(w: World, ac: Aircraft, flare: boolean): boolean {
  const def: DecoyDef | null = ac.spec.decoys;
  const s = ac.decoy;
  if (!def || (flare ? s.flares : s.chaff) <= 0) return false;
  const left = flare ? --s.flares : --s.chaff;
  const [x0, y, z] = flare ? def.at.flare : def.at.chaff;
  const x = def.both && left % 2 ? -x0 : x0;
  const side = def.side ?? 0;
  // Modelde +x sol kanat: sağ = ileri × yukarı
  _rt.crossVectors(ac.fwd, ac.upv);
  const pos = ac.pos.clone().addScaledVector(_rt, -x).addScaledVector(ac.upv, y).addScaledVector(ac.fwd, z);
  const out = EJECT * rand(0.9, 1.1);
  const vel = ac.velocity(new Vector3()).addScaledVector(ac.upv, -out * Math.sqrt(1 - side * side)).addScaledVector(_rt, rand(-3, 3) - Math.sign(x) * side * out);
  w.decoys.push({ id: ac.id * 200 + left + (flare ? 0 : 100), flare, team: ac.team, ownerId: ac.id, pos, prev: pos.clone(), vel, dir: vel.clone().normalize(), t: 0 });
  w.events.push({ kind: 'decoy', flare, pos: pos.clone(), vel: vel.clone() });
  return true;
}

/** Pilotun gelen füzeye karşı atışı: ısı güdümlüye flare, radar güdümlüye (radar uyarısı) chaff. true: atacak fişeği var. */
export function useDecoys(w: World, ac: Aircraft, m: Missile): boolean {
  const s = ac.decoy;
  const flare = m.def.seeker === 'ir';
  if ((flare ? s.flares : s.chaff) <= 0) return false;
  if (w.time >= s.next) {
    s.next = w.time + GAP * rand(0.85, 1.15);
    releaseDecoy(w, ac, flare);
  }
  return true;
}

/** Aldatıcı parladı: atan uçağa gelen uygun füzeler birer kez zar atar. */
function lure(w: World, d: Decoy): void {
  for (const m of w.missiles) {
    if (m.targetId !== d.ownerId || (m.def.seeker === 'ir') !== d.flare || rnd() >= m.def.lure) continue;
    loseTarget(m, d.flare ? 'flare' : 'chaff');
    const ac = w.aircraftById(d.ownerId);
    if (ac) w.log(d.flare
      ? L(`${ac.callsign}: gelen füze flare’e kandı`, `${ac.callsign}: the missile went for a flare`)
      : L(`${ac.callsign}: gelen füze chaff’a kandı`, `${ac.callsign}: the missile went for the chaff`), ac.team, 'combat');
  }
}

/** Bir adım: düşüş, parlama anı, sönüş. */
export function stepDecoys(w: World, dt: number): void {
  const list = w.decoys;
  if (!list.length) return;
  let k = 0;
  for (const d of list) {
    d.prev.copy(d.pos);
    const t0 = d.t;
    d.t += dt;
    const c = (d.flare ? FLARE_DRAG : CHAFF_DRAG) * sigma(Math.max(d.pos.y, 0));
    d.vel.multiplyScalar(1 / (1 + c * d.vel.length() * dt));
    d.vel.y -= (d.flare ? 1 : CHAFF_FALL) * G * dt;
    d.pos.addScaledVector(d.vel, dt);
    if (t0 < BLOOM && d.t >= BLOOM) lure(w, d);
    if (d.t > (d.flare ? FLARE_LIFE : CHAFF_LIFE) || d.pos.y <= groundLevel(d.pos.x, d.pos.z)) continue;
    list[k++] = d;
  }
  list.length = k;
}
