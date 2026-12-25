// Art yakıcı, ses duvarı ve güdümlü füze çekimleri (2026-12-25): efektleri hareket hâlinde ve sesli denetlemek ve tanıtım için.
// Kayıt: node tools/rec/record.mjs --size=1280x720 --dir=jet jet_kalkis jet_sesduvari jet_fuze

import * as THREE from 'three';
import type { World } from '../sim/world';
import type { Aircraft } from '../sim/aircraft/aircraft';
import type { Airbase } from '../sim/structures/airbase';
import { newAirframe } from '../sim/structures/airbase';
import { landCenter, plan, sweep, theater } from '../sim/scenarios';
import { soundSpeed } from '../sim/atmosphere';
import { groundLevel } from '../sim/terrain';
import { sunAt } from '../render/atmosphere';
import { Director, ease, phase } from './director';
import type { Subject, Take, TakeCtx } from './takes';

const notes = new Map<string, THREE.Vector3>();
/** Kayıt başında bir kez yazılan ya da verilen anda (at) tazelenen not. */
function note(c: TakeCtx, key: string, at: number, make: () => THREE.Vector3): THREE.Vector3 {
  if (!notes.has(key) || Math.abs(c.t - at) < c.dt * 0.6) notes.set(key, make());
  return notes.get(key)!;
}

const baseOf = (w: World): Airbase => w.structures.find((s) => s.kind === 'airbase' && s.team === 0)!.airbase!;

/** Kalkış koşusu ekseninde nokta: başlangıçtan ileri, sağa, pist üstünden yükseklik. */
function runway(ab: Airbase, along: number, lateral: number, y: number): THREE.Vector3 {
  const s = ab.takeoffStart(0);
  const d = ab.runwayPoint(0, 0).sub(s).setY(0).normalize();
  return s.addScaledVector(d, along).add(new THREE.Vector3(-d.z, 0, d.x).multiplyScalar(lateral)).setY(ab.s.pos.y + 1.2 + y);
}

/** Çekim için art yakıcı pilotun kararına bakmadan yanık tutulur (yalnız kayıt kipinde). */
function forceBurner(a: Aircraft): void {
  Object.defineProperty(a.burner, 'on', { get: () => true, set: () => {}, configurable: true });
}

/** Alçaktan ses hızına yakın geçiş: uçak düz uçar, pilot tam güçte hızlanır. */
function lowPass(specId: string, clock: number, agl: number, mach: number) {
  return (w: World): void => {
    const ab = theater(w, { forward: false }).blueMain;
    const hdg = (sunAt(clock).azimuth + 90) % 360;
    const h = (hdg * Math.PI) / 180;
    const f = new THREE.Vector3(Math.sin(h), 0, -Math.cos(h));
    const p = ab.s.pos.clone().addScaledVector(f, -9000);
    p.y = Math.max(groundLevel(p.x, p.z), groundLevel(ab.s.pos.x, ab.s.pos.z)) + agl;
    w.spawnAirborneFlight(0, specId, 1, p, hdg, plan('cap', specId, {
      targetPos: p.clone().addScaledVector(f, 60000), altitude: p.y, speed: 'max', patrolRadius: 4000, stationTime: 600,
    }), null);
    for (const a of w.aircraft) {
      a.speed = mach * 338;
      forceBurner(a);
    }
  };
}

export const JET_TAKES: Take[] = [
  // Kalkış: arkadan yaklaşan kamera lülenin açılışını ve alevin yanışını görür, sonra pist kenarından geçiş
  {
    id: 'jet_kalkis', map: 'anakara', seed: 91, clock: 20.6, clouds: 0.5,
    setup(w) {
      const ab = theater(w, { forward: false }).blueMain;
      for (let i = 0; i < 6; i++) ab.addAirframe(newAirframe('f100d', 0, 0.9));
      w.launchPackage(ab, plan('cap', 'f100d', {
        targetPos: runway(ab, 30000, 0, 0), altitude: 5000, patrolRadius: 3000, stationTime: 600,
      }), [{ specId: 'f100d', count: 1 }]);
    },
    trigger: (w): Subject | null => {
      const a = w.aircraft.find((x) => x.spec.id === 'f100d' && x.onGround);
      return a && (a.engine.flame ?? 0) > 0.02 ? { ids: [a.id] } : null;
    },
    offset: -2.2, maxWait: 200, duration: 14, shake: 0,
    shot(c) {
      const a = c.ac(c.s.ids[0])!;
      const cut = 8;
      if (c.t < cut) {
        const k = phase(c.t, 0, cut, ease.smooth);
        return c.d.wing(a, { offset: [-6.5 - 3 * k, 0.6 + 1.2 * k, -17 - 5 * k], look: [0, 0.2, -5 + 3 * k], roll: 0, fov: 50 });
      }
      if (Math.abs(c.t - cut) < c.dt * 0.6) c.d.cut();
      const cam = note(c, 'kalkis', cut, () => {
        const ab = baseOf(c.w);
        const s = ab.takeoffStart(0);
        const along = Math.hypot(a.pos.x - s.x, a.pos.z - s.z) + a.speed * 2.6 + 60;
        return runway(ab, along, 38, 1.4);
      });
      return c.d.tripod(cam, a.pos.clone().add(new THREE.Vector3(0, 0.6, 0)), c.dt, 46, 0.05);
    },
  },
  // Havada yakış: lüle açılır, alev tutuşur, uçak hızlanır (alacakaranlık)
  {
    id: 'jet_yakis', map: 'anakara', seed: 92, clock: 17.4, clouds: 0.7, clearClouds: true,
    setup(w) {
      const ab = theater(w, { forward: false }).blueMain;
      const hdg = (sunAt(17.4).azimuth + 150) % 360;
      const h = (hdg * Math.PI) / 180;
      const p = ab.s.pos.clone().setY(3200);
      const far = p.clone().add(new THREE.Vector3(Math.sin(h), 0, -Math.cos(h)).multiplyScalar(60000));
      w.spawnAirborneFlight(0, 'f100d', 1, p, hdg, plan('cap', 'f100d', { targetPos: far, altitude: 3200, patrolRadius: 4000, stationTime: 600 }), null);
    },
    trigger: (w): Subject | null => {
      const a = w.aircraft.find((x) => x.spec.id === 'f100d');
      return a && w.time > 5 ? { ids: [a.id] } : null;
    },
    offset: 0, maxWait: 60, duration: 8,
    shot(c) {
      const a = c.ac(c.s.ids[0])!;
      if (c.t > 2 && !a.burner.on) forceBurner(a);
      const k = phase(c.t, 0, 8, ease.smooth);
      const th = (152 + 14 * k) * (Math.PI / 180);
      const R = 15 + 5 * k;
      return c.d.wing(a, { offset: [-Math.sin(th) * R, 2.2 - 0.8 * k, Math.cos(th) * R - 3], look: [0, 0, -6], roll: 0.4, fov: 52 });
    },
  },
  // Ses duvarı: önce yanında uçan kamera (buhar konisi doğar, büyür, söner), sonra yerden geçiş ve patlama
  {
    id: 'jet_sesduvari', map: 'anakara', seed: 91, clock: 15.5, clouds: 0.6, clearClouds: true,
    setup: lowPass('f8u2', 15.5, 260, 0.9),
    trigger: (w): Subject | null => {
      const a = w.aircraft.find((x) => x.spec.id === 'f8u2');
      return a && a.speed / soundSpeed(a.pos.y) > 0.935 ? { ids: [a.id] } : null;
    },
    offset: -1, maxWait: 60, duration: 12,
    shot(c) {
      const a = c.ac(c.s.ids[0])!;
      const cut = 6;
      if (c.t < cut) {
        const k = phase(c.t, 0, cut, ease.smooth);
        const th = (128 - 40 * k) * (Math.PI / 180);
        const R = 30;
        return c.d.wing(a, { offset: [Math.sin(th) * R, 4, Math.cos(th) * R], look: [0, 0, 0], roll: 0.2, fov: 48 });
      }
      if (Math.abs(c.t - cut) < c.dt * 0.6) c.d.cut();
      const cam = note(c, 'gecis', cut, () => {
        const f = a.velocity(new THREE.Vector3());
        const p = a.pos.clone().addScaledVector(f, 2.4);
        const side = new THREE.Vector3(-f.z, 0, f.x).normalize();
        p.addScaledVector(side, 44);
        p.y -= 26;
        return p;
      });
      return c.d.tripod(cam, a.pos.clone(), c.dt, 52, 0.04);
    },
  },
  // Füze: atan uçağın kanadından, sonra füzenin arkasından hedefe, en sonda infilak
  {
    id: 'jet_fuze', map: 'anakara', seed: 93, clock: 16, clouds: 0.8, clearClouds: true,
    setup(w) {
      const t = theater(w, { forward: false });
      const c = landCenter();
      const y = groundLevel(c.x, c.z) + 5000;
      w.spawnAirborneFlight(0, 'f100d', 1, new THREE.Vector3(c.x - 9000, y - 100, c.z), 90, { ...plan('sweep', 'f100d', sweep(c, y, 12000)), loadoutId: 'aim9' }, t.blueMain);
      w.spawnAirborneFlight(1, 'il28', 2, new THREE.Vector3(c.x - 4000, y, c.z), 90, plan('levelBomb', 'il28', { targetStructureId: t.blueMain.s.id, altitude: y }), t.redMain);
    },
    trigger: (w): Subject | null => {
      const m = w.missiles.find((x) => x.team === 0 && x.targetId >= 0);
      return m ? { ids: [m.ownerId, m.targetId, m.id] } : null;
    },
    offset: -1.4, maxWait: 240, duration: 10,
    shot(c) {
      if (c.t < -0.9) notes.clear();
      const a = c.ac(c.s.ids[0]);
      const e = c.ac(c.s.ids[1]);
      const m = c.w.missiles.find((x) => x.id === c.s.ids[2]);
      if (m) notes.set('fuze', m.pos.clone());
      if (e) notes.set('hedef', e.pos.clone());
      if (e) notes.set('hedefHiz', e.velocity(new THREE.Vector3()));
      const target = notes.get('hedef') ?? new THREE.Vector3();
      const own = a ? c.d.wing(a, { offset: [-7, 2.4, -17], look: [0.5, 0.2, 30], roll: 0.5, fov: 50 }) : null;
      if (own && (c.t < 1.1 || (!m && !notes.has('kam')))) return own;
      // Füzenin arkası: hedef ilerde büyür; hedefe yaklaşınca kamera geride kalır, infilaktan sonra hedefle birlikte süzülüp ona bakar
      if (m) {
        const near = 1 - phase(m.pos.distanceTo(target), 60, 700, ease.smooth);
        const right = new THREE.Vector3(-m.axis.z, 0, m.axis.x).normalize();
        const pos = m.pos.clone().addScaledVector(m.axis, -11 - 75 * near).addScaledVector(right, 22 * near).add(new THREE.Vector3(0, 1.6 + 7 * near, 0));
        notes.set('kam', pos.clone());
        notes.set('son', new THREE.Vector3(c.t, 0, 0));
        const chase = { pos, look: m.pos.clone().addScaledVector(m.axis, 40).lerp(target, 0.3 + 0.7 * near), fov: 48 };
        return own ? Director.blend(own, chase, phase(c.t, 1.1, 2.2)) : chase;
      }
      const t0 = notes.get('son')?.x ?? c.t;
      const v = notes.get('hedefHiz') ?? new THREE.Vector3();
      const pos = notes.get('kam')!.addScaledVector(v, c.dt * (1 - 0.35 * phase(c.t, t0, t0 + 3, ease.smooth)));
      return { pos: pos.clone(), look: target.clone(), fov: 48, handheld: 0.5 };
    },
  },
];
