// Havadan havaya güdümlü füzeler (2026-12-25; ortak katalog ve radar güdümü 2026-12-26). Uçuş, arayıcı ve tapa burada; kimin ne zaman
// ateşlediği ve nasıl kaçıldığı ai/missiles.ts'te. Bütün sayılar MissileDef'te (stores.ts MISSILES, kaynaklar üstünde): burada füzeye ya
// da uçağa özel kod yok.
//
//  - Uçuş: katı yakıt birkaç saniye yanar, sonra füze yalnız süzülür ve yavaşlar. Sürükleme ses hızı çevresinde tepe yapar; dönüş hız yer.
//    Azami dönüş dinamik basınçla azalır: yüksekte ya da yavaşlamış füze sert dönen uçağı izleyemez.
//  - Isı arayıcı ('ir'): yalnız sıcak egzozu görür, hedefin arkasından bakmalıdır (art yakıcı alevini daha geniş açıdan ve uzaktan görür).
//    Başlık gövdeden `gimbal`dan çok dönemez, `track`ten hızlı kayan hedefi izleyemez. Güneşe ve alçaktaki hedefin arkasındaki sıcak
//    zemine aldanabilir. Kilidi kaybeden füze güdümsüz devam eder.
//  - Yarı etkin radar ('sarh'): her yönden atılır ama hedefi atan uçağın radarı aydınlatır (`illumination`). Uçak burnunu çevirir ya da
//    vurulursa füze kör kalır; radarı zayıf, hedef uzak ya da alçaksa nişan daha çok gezinir ve füze ıskalar.
//  - Güdüm: oransal seyrüsefer (görüş hattının dönme hızıyla orantılı yanal ivme), atıştan `guideDelay` sonra başlar.
//  - Tapa: hedefin yakınından geçerken patlar; parçalar uzaklıkla seyrelir, sürekli çubuk halkası dışında zararsızdır. Atışların bir kısmı
//    (`dud`) motor ya da başlık arızasıyla boşa gider.

import { Vector3 } from 'three';
import type { World } from './world';
import type { Aircraft } from './aircraft/aircraft';
import type { Structure } from './structures/structure';
import type { MissileDef } from './aircraft/specs';
import { RHO0, sigma, soundSpeed } from './atmosphere';
import { groundLevel, terrainHeight } from './terrain';
import { sunAt, worldHour } from './daylight';
import { DEG, G, clamp, smoothstep } from '../core/math';
import * as dm from './dmath';
import { gauss, rand, rnd } from './rng';

/** Kilidin neden koptuğu (günlük ve durum satırı). */
export type MissileLoss = 'aspect' | 'track' | 'sun' | 'ground' | 'passed' | 'dud' | 'gone' | 'radar' | 'spent' | 'flare' | 'chaff';

export interface Missile {
  id: number;
  def: MissileDef;
  pos: Vector3;
  /** Önceki adımdaki konum (tapa ve çizim ara değeri). */
  prev: Vector3;
  vel: Vector3;
  /** Gövde ekseni (birim): dönerken hıza göre hücum açısı kadar içe bakar. */
  axis: Vector3;
  /** Atıştan bu yana (s), motorun kalan yanma süresi (s). */
  t: number;
  burn: number;
  team: number;
  ownerId: number;
  flightId: number;
  sourceName: string;
  /** İzlenen uçak; −1: güdümsüz. */
  targetId: number;
  /** Atıldığı hedef (kilit kopsa da değişmez). */
  aimedId: number;
  loss: MissileLoss | null;
  /** Görüş hattının izin verilenden hızlı kaydığı süre (s): kısa taşma kilidi koparmaz. */
  slip: number;
  /** Başlığın hedefi görmediği süre (s): egzoz saklandı ya da atan uçağın radarı hedefi aydınlatmıyor. */
  dark: number;
  /** Radar güdümlüde nişanın hedefin üstünde gezinme evreleri (atışta çekilir; ısı güdümlüde yok). */
  sway: number[] | null;
}

/** Hız sınırlarının ölçüldüğü dinamik basınç: deniz seviyesi, Mach 2. */
const Q_REF = 0.5 * RHO0 * 680 * 680;
/** Dönüşün hız bedeli için etkin kanat alanı (m²). */
const LIFT_AREA = 0.1;
/** Tapa atıştan bu kadar sonra kurulur (s): atan uçağın yanında patlamaz. */
const ARM_TIME = 0.9;

const _los = new Vector3();
const _rv = new Vector3();
const _om = new Vector3();
const _acc = new Vector3();
const _dir = new Vector3();
const _tv = new Vector3();
const _a = new Vector3();
const _b = new Vector3();
const _sun = new Vector3();

/** Güneşin yönü (birim) ve ufkun üstünde olup olmadığı; saniyede bir hesaplanır (simülasyon saati: her cihazda aynı). */
const sunCache = { t: NaN, world: null as World | null, up: false, dir: new Vector3() };
export function sunDirection(w: World): Vector3 | null {
  const t = Math.floor(w.time);
  if (t !== sunCache.t || w !== sunCache.world) {
    sunCache.t = t;
    sunCache.world = w;
    const s = sunAt(worldHour(w.time, w.rules?.clock, true));
    const e = s.elevation * DEG;
    const a = s.azimuth * DEG;
    sunCache.up = s.elevation > 3;
    sunCache.dir.set(dm.sin(a) * dm.cos(e), dm.sin(e), -dm.cos(a) * dm.cos(e));
  }
  return sunCache.up ? _sun.copy(sunCache.dir) : null;
}

/**
 * Hedefin egzozunun başlığa görünen gücü (tam arkadan, kuru tam güçteki jet = 1). los: füzeden hedefe birim yön. Art yakıcı alevi hem
 * daha parlak hem yandan da görünür; gazı kesen jetin izi küçülür; pistonlu motorun egzozu zayıftır. Her yönden gören başlık (`front`)
 * önden ve yandan da ısının o kadarını görür.
 */
export function irSignal(e: Aircraft, los: Vector3, def: MissileDef): number {
  const s = e.spec;
  const flame = e.engine.flame ?? 0;
  const jet = s.engine.kind === 'jet';
  const hot = jet ? 0.2 + 0.8 * e.engine.spool + 1.6 * flame : 0.3 + 0.1 * Math.min(s.engines, 4);
  const lim = def.aspect + (jet ? 28 * flame : 20);
  const cos = e.fwd.dot(los);
  const rear = smoothstep(dm.cos((lim + 9) * DEG), dm.cos((lim - 9) * DEG), cos);
  return hot * (def.front ? def.front + (1 - def.front) * rear : rear);
}

/** Bu irtifada arkadan en uzak etkili atış (m): kalın havada füze çabuk yavaşlar. */
export function missileRange(def: MissileDef, h: number): number {
  return def.rangeMax * (0.42 + 0.58 * clamp(h / 12000, 0, 1));
}

/** Isı başlığının bu hedefi kilitleyebileceği en uzak mesafe (m). */
export function lockRange(def: MissileDef, signal: number): number {
  return signal <= 0 ? 0 : def.sense * Math.sqrt(signal);
}

/**
 * Uçağın radarının hedefi ne kadar iyi aydınlattığı (0 göremiyor … 1 tam): uzaklık hedefin radar kesitiyle (avcı ~5 m², dört motorlu
 * ~70 m²) ve radarın gücüyle ölçülür; hedef antenin konisinde olmalı; aşağıdaki, yere yakın hedef darbeli radarda yer yankısına karışır.
 */
export function illumination(ac: Aircraft, e: Aircraft): number {
  const r = ac.spec.radar;
  if (!r || r.guide === undefined || ac.status !== 'flying') return 0;
  _b.subVectors(e.pos, ac.pos);
  const R = Math.max(_b.length(), 1);
  if (_b.dot(ac.fwd) < R * dm.cos(r.cone * DEG)) return 0;
  const reach = r.track * Math.sqrt(e.spec.size / 5.5);
  const near = clamp((reach - R) / (reach * 0.4), 0, 1);
  if (near <= 0) return 0;
  // Yer yankısı: hedef ufkun ~4° üstündeyse arkasında gök var; değilse yerden yüksekliği temizler
  const clear = Math.max(smoothstep(0.03, 0.09, _b.y / R), smoothstep(700, 3000, e.pos.y - groundLevel(e.pos.x, e.pos.z)));
  return near * (r.lookDown + (1 - r.lookDown) * clear);
}

/** Sürükleme çarpanı: ses altında az, ses hızında tepe, sonra azalır. */
function dragK(M: number): number {
  return M < 0.85 ? 0.55 : M < 1.1 ? 0.55 + 2.8 * (M - 0.85) : 1.25 / (1 + 0.45 * (M - 1.1));
}

/** Atış: füze raydan uçağın hızıyla ayrılır; motor hemen ateşlenir. */
export function launchMissile(w: World, ac: Aircraft, def: MissileDef, tgt: Aircraft, at: Vector3): Missile {
  const dud = rnd() < def.dud;
  const m: Missile = {
    id: w.nextMissileId(), def, pos: at.clone(), prev: at.clone(), vel: ac.velocity(new Vector3()).addScaledVector(ac.fwd, 12),
    axis: ac.fwd.clone(), t: 0, burn: def.burn, team: ac.team, ownerId: ac.id, flightId: ac.flight?.id ?? 0, sourceName: ac.callsign,
    targetId: dud ? -1 : tgt.id, aimedId: tgt.id, loss: dud ? 'dud' : null, slip: 0, dark: 0,
    sway: def.seeker === 'sarh' ? Array.from({ length: 6 }, () => rnd() * Math.PI * 2) : null,
  };
  // Raydan çıkışta küçük sapma
  m.axis.x += gauss() * 0.004;
  m.axis.y += gauss() * 0.004 - (dud ? 0.02 : 0);
  m.axis.z += gauss() * 0.004;
  m.axis.normalize();
  w.missiles.push(m);
  w.events.push({ kind: 'missileLaunch', id: m.id, pos: at.clone(), vel: m.vel.clone() });
  return m;
}

/**
 * Yerdeki rampadan atış (MIM-72C, 9M37M; kime ne zaman atıldığı structures/airDefense.ts'te): füze raydan kendi motoruyla, rampanın baktığı
 * yönde çıkar (v = √(2·ivme·ray)) ve ötekilerle aynı kurallarla uçar. Atan uçak olmadığı için ownerId = −yapının kimliği.
 */
export function launchFromRail(w: World, s: Structure, def: MissileDef, tgt: Aircraft, at: Vector3, dir: Vector3, rail: number): Missile {
  const dud = rnd() < def.dud;
  const m: Missile = {
    id: w.nextMissileId(), def, pos: at.clone(), prev: at.clone(), vel: dir.clone().multiplyScalar(Math.sqrt((2 * rail * def.thrust) / def.mass)),
    axis: dir.clone(), t: 0, burn: def.burn, team: s.team, ownerId: -s.id, flightId: 0, sourceName: s.name,
    targetId: dud ? -1 : tgt.id, aimedId: tgt.id, loss: dud ? 'dud' : null, slip: 0, dark: 0, sway: null,
  };
  w.missiles.push(m);
  w.events.push({ kind: 'missileLaunch', id: m.id, pos: at.clone(), vel: m.vel.clone() });
  return m;
}

/** Düz uçuşta kat edilen yol (m), atıştan her `step` saniyede bir: hangardaki grafik. */
export function missileReach(def: MissileDef, rail: number, secs: number, step = 0.5): number[] {
  const out = [0];
  let v = Math.sqrt((2 * rail * def.thrust) / def.mass);
  let s = 0;
  let burn = def.burn;
  const dt = 1 / 60;
  for (let n = 1; n * dt <= secs + 1e-9; n++) {
    const mass = def.mass - def.propellant * (1 - burn / def.burn);
    const drag = 0.5 * RHO0 * sigma(500) * v * v * def.cdA * dragK(v / soundSpeed(500)) * (burn > 0 ? 0.8 : 1);
    v += (((burn > 0 ? def.thrust : 0) - drag) / mass) * dt;
    burn = Math.max(0, burn - dt);
    s += v * dt;
    if (n % Math.round(step / dt) === 0) out.push(s);
  }
  return out;
}

function lose(m: Missile, why: MissileLoss): void {
  m.targetId = -1;
  m.loss = why;
}
/** Flare ya da chaff füzeyi kandırdı (decoys.ts). */
export const loseTarget = lose;

/** Nişanın gezinme frekansları (rad/s): her eksende yavaş ve hızlı bir dalga. */
const SWAY = [4.1, 5.3, 4.7, 9.7, 11.9, 10.6];

/**
 * Yarı etkin radarda füzenin gördüğü hedef noktası, uçağın üstünde gezinir (yansıma her an başka yerinden güçlü gelir). Gezinme radarın
 * kendi isabeti (`RadarDef.guide`) kadardır, aydınlatma zayıfladıkça büyür. Konum ve hız sapması _a ve _b'ye yazılır.
 */
function radarSway(m: Missile, amp: number): void {
  const p = m.sway!;
  const at = (i: number) => {
    const u = SWAY[i] * m.t + p[i];
    const w = SWAY[i + 3] * m.t + p[i + 3];
    return [(dm.sin(u) * 0.75 + dm.sin(w) * 0.4) * amp, (dm.cos(u) * SWAY[i] * 0.75 + dm.cos(w) * SWAY[i + 3] * 0.4) * amp];
  };
  const [x, vx] = at(0);
  const [y, vy] = at(1);
  const [z, vz] = at(2);
  _a.set(x, y, z);
  _b.set(vx, vy, vz);
}

/** Bir adım: güdüm, uçuş, tapa. */
export function stepMissiles(w: World, dt: number): void {
  const list = w.missiles;
  if (!list.length) return;
  const sun = sunDirection(w);
  let k = 0;
  for (const m of list) {
    const d = m.def;
    m.prev.copy(m.pos);
    m.t += dt;
    const h = Math.max(m.pos.y, 0);
    const sg = sigma(h);
    const v = Math.max(m.vel.length(), 1);
    const q = 0.5 * RHO0 * sg * v * v;
    const mass = d.mass - d.propellant * (1 - m.burn / d.burn);
    _dir.copy(m.vel).divideScalar(v);
    _acc.set(0, 0, 0);
    let pull = 0;

    // --- Arayıcı ve güdüm
    const tgt = m.targetId >= 0 ? w.aircraftById(m.targetId) : undefined;
    if (m.targetId >= 0 && (!tgt || tgt.status === 'dead' || tgt.status === 'recovered')) lose(m, 'gone');
    else if (tgt && m.t > d.life) lose(m, 'spent');
    else if (tgt) {
      _rv.subVectors(tgt.pos, m.pos);
      tgt.velocity(_tv);
      _tv.sub(m.vel);
      let light = 1;
      if (m.sway) {
        // Yarı etkin radar: hedefi atan uçağın radarı görüyor mu, ne kadar iyi
        const own = w.aircraftById(m.ownerId);
        light = own ? illumination(own, tgt) : 0;
        radarSway(m, (own?.spec.radar?.guide ?? 0) / Math.max(light, 0.12));
        _rv.add(_a);
        _tv.add(_b);
      }
      const R = Math.max(_rv.length(), 0.5);
      _los.copy(_rv).divideScalar(R);
      const vc = -_tv.dot(_los);
      const tgo = vc > 1 ? R / vc : 9;
      // Görüş hattının dönme hızı (rad/s): ω = (R × V) / R²
      _om.crossVectors(_rv, _tv).divideScalar(R * R);
      if (vc <= 0 && m.t > ARM_TIME) lose(m, 'passed');
      else {
        // Son anda (0,35 sn) görüş hattı her zaman hızla kayar: orada kilit denetlenmez
        if (tgo > 0.35) {
          const off = dm.acosFast(clamp(m.axis.dot(_los), -1, 1)) / DEG;
          m.slip = off > d.gimbal || _om.length() > d.track * DEG ? m.slip + dt : Math.max(0, m.slip - dt * 2);
          const blind = m.sway ? light <= 0.02 : lockRange(d, irSignal(tgt, _los, d)) < R;
          m.dark = blind ? m.dark + dt : Math.max(0, m.dark - dt);
          if (m.slip > 0.16) lose(m, 'track');
          else if (m.sway) {
            // Kısa kopmayı füze belleğiyle atlatır; sonra kör kalır
            if (m.dark > 0.9) lose(m, 'radar');
          } else if (m.dark > 0.35) lose(m, 'aspect');
          else if (sun && sun.dot(_los) > dm.cos(d.sunAngle * DEG) && rnd() < d.sunRate * dt) lose(m, 'sun');
          else if (_los.y < -0.14 && tgt.pos.y - groundLevel(tgt.pos.x, tgt.pos.z) < 1200 && rnd() < d.groundRate * dt) lose(m, 'ground');
        }
        if (m.targetId >= 0 && m.t > d.guideDelay) {
          // Oransal seyrüsefer: a = N · Vk · (ω × görüş hattı), hıza dik bileşeni
          _acc.crossVectors(_om, _los).multiplyScalar(d.navGain * vc);
          _acc.addScaledVector(_dir, -_acc.dot(_dir));
          const max = d.nMax * G * Math.min(q / Q_REF, 1.2);
          pull = _acc.length();
          if (pull > max) {
            _acc.multiplyScalar(max / pull);
            pull = max;
          }
        }
      }
    }

    // --- Uçuş
    const M = v / soundSpeed(h);
    const burning = m.burn > 0;
    const drag = q * d.cdA * dragK(M) * (burning ? 0.8 : 1) + (mass * pull * (mass * pull)) / Math.max(q * LIFT_AREA, 1);
    const maxTurn = d.nMax * G * Math.min(q / Q_REF, 1.2);
    // Gövde, dönüşün gerektirdiği hücum açısı kadar (en çok ~11°) içe bakar; itki gövde ekseninde
    m.axis.copy(_dir);
    if (pull > 0.5) m.axis.addScaledVector(_acc, (0.19 * (pull / Math.max(maxTurn, 1))) / pull).normalize();
    if (burning) {
      m.vel.addScaledVector(m.axis, (d.thrust / mass) * dt);
      m.burn = Math.max(0, m.burn - dt);
    }
    m.vel.addScaledVector(_dir, (-drag / mass) * dt);
    m.vel.addScaledVector(_acc, dt);
    m.vel.y -= G * dt;
    m.pos.addScaledVector(m.vel, dt);

    // --- Tapa: bu adımda en yakın geçiş (iki tarafın da hareketiyle)
    if (m.t > ARM_TIME && fuse(w, m)) continue;
    const g = groundLevel(m.pos.x, m.pos.z);
    if (m.pos.y <= g) {
      m.pos.y = g;
      w.events.push({ kind: 'groundHit', pos: m.pos.clone(), water: terrainHeight(m.pos.x, m.pos.z) < 0 });
      continue;
    }
    if (m.t > Math.max(60, d.life + 10)) continue;
    list[k++] = m;
  }
  list.length = k;
}

/** Yakınlık tapası: füzenin bu adımdaki yolu bir düşman uçağa en yakın noktasından tapanın içinde geçtiyse patlar. */
function fuse(w: World, m: Missile): boolean {
  const d = m.def;
  for (const ac of w.aircraft) {
    if (ac.team === m.team || ac.status === 'dead' || ac.status === 'recovered' || ac.onGround) continue;
    if (Math.abs(ac.pos.x - m.pos.x) > 60 || Math.abs(ac.pos.z - m.pos.z) > 60 || Math.abs(ac.pos.y - m.pos.y) > 60) continue;
    // Hedefe göre bağıl yol: a (adım başı) → b (adım sonu)
    _a.subVectors(m.prev, ac.prevValid ? ac.prevPos : ac.pos);
    _b.subVectors(m.pos, ac.pos);
    _rv.subVectors(_b, _a);
    const l2 = _rv.lengthSq();
    const s = l2 > 1e-6 ? clamp(-_a.dot(_rv) / l2, 0, 1) : 0;
    _a.addScaledVector(_rv, s);
    const near = _a.length();
    // Büyük uçağın gövdesi ve kanadı tapaya daha yakındır
    const body = ac.spec.size * 0.3;
    const gap = Math.max(0, near - body);
    // En yakın nokta bu adımın içindeyse (ya da gövdeye değdiyse) patlar; hâlâ yaklaşıyorsa bekler
    if (gap > d.fuse || (s >= 1 && gap > 0.5)) continue;
    const at = _a.clone().add(ac.pos);
    detonate(w, m, ac, at, gap);
    return true;
  }
  return false;
}

/**
 * Harp başlığı: parçalar uzaklıkla seyrelir; sürekli çubuk halkası açılırken ulaştığı her yeri keser (az ama ağır isabet). Arkadan
 * yaklaşan ısı güdümlü füze çoğunlukla kuyruğun ve motorun yanında, radar güdümlü gövdenin ortasında patlar.
 */
function detonate(w: World, m: Missile, first: Aircraft, at: Vector3, gap: number): void {
  const d = m.def;
  const owner = w.aircraftById(m.ownerId) ?? null;
  first.velocity(_tv);
  w.events.push({ kind: 'missileBurst', pos: at, vel: _tv.clone(), hit: true });
  for (const ac of w.aircraft) {
    if (ac.team === m.team || ac.status !== 'flying' || ac.onGround) continue;
    const near = ac === first ? gap : Math.max(0, ac.pos.distanceTo(at) - ac.spec.size * 0.3);
    if (near > d.blastRadius) continue;
    const f = 1 - dm.pow(near / d.blastRadius, d.rod ? 3 : 1.2);
    // Gövdeye değen füze (tapadan önce çarptı) çok daha ağır yaralar
    const total = d.damage * f * rand(0.7, 1.25) * (near < 0.8 ? 1.4 : 1);
    const hits = d.rod ? 3 : near < 3 ? 5 : near < 6 ? 4 : 2;
    const pods = ac.spec.engines > 1;
    const engine = pods ? Math.floor(rnd() * ac.spec.engines) : 0;
    _dir.subVectors(ac.pos, at);
    if (_dir.lengthSq() < 0.01) _dir.copy(m.vel);
    w.markSplash(ac, _dir, hits > 2);
    for (let i = 0; i < hits; i++) {
      // Isı arayıcı egzoza gider: tek motorlu jette kuyruk ve motor, çok motorluda bir motorun çevresi yaralanır; uzakta seyrek serpinti.
      // Radar yansımasına giden füze uçağın her yerini vurabilir
      const r = rnd();
      const zone = near >= 7 || m.sway ? null : pods ? (r < 0.5 ? 'nacelle' : r < 0.75 ? 'wingIn' : 'rear') : r < 0.55 ? 'rear' : r < 0.85 ? 'tail' : 'wingIn';
      w.hitAircraft(ac, total / hits, 'cannon', _dir, owner, m.sourceName, m.team, null, zone, engine, d.short);
    }
    // Yerden atılan füzenin isabeti bataryanın karnesine
    if (m.ownerId < 0) w.creditAA(-m.ownerId, ac);
  }
}
