// Güdümlü füze taktiği (2026-12-25; türler ve radar güdümü 2026-12-26). Uçuşu ve arayıcısı sim/missiles.ts'te. Pilot takılı füzenin
// gerçek sınırlarıyla uçar (MissileDef): AIM-9B düz uçan hedefe, 2,5 G'nin altında atılır; soğutulan başlıklı, geniş açılı AIM-9E ve J
// dönen hedefe ve dönerken de.
//
// Isı güdümlü: füze yalnız sıcak egzozu görür. Pilot hedefin arkasına, 1–4 km'ye ve biraz altına yerleşir (egzoz göğün önünde kalsın),
// burnunu hedefte tutup kulaklığında başlığın tonunu bekler, sonra ateşler. Füzesi yoldayken uzaktan izler; bombardıman uçağına ikinciyi
// hemen arkasından yollar. Hedef füzenin izleyebileceğinden sert dönüyorsa ya da 900 m'den yakınsa topla dövüşür (combat.ts). Önünde
// dost varsa, hedef güneşin yanındaysa atmaz.
//
// Radar güdümlü (radarRun): karşıdan ve yandan da atılır, ama atan uçak füze vurana dek burnunu hedeften ayıramaz (radarı aydınlatmayı
// keserse füze kör kalır). Alçaktaki hedefte radar yer yankısına karıştığı için denenmez.
//
// Savunan: füzenin dumanını görürse (ya da kol arkadaşı uyarırsa) gazı keser, art yakıcıyı söndürür ve azami G ile füzeye doğru kırar:
// egzozu saklanır, görüş hattı başlığın izleyebileceğinden (AIM-9B'de 11°/sn) hızlı kayar. Görmeyen pilot düz uçar ve vurulur. Atıcısı
// olan uçakta (dispensers.ts) bir yandan flare ya da chaff atar (sim/decoys.ts).

import { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import type { MissileDef } from '../aircraft/specs';
import type { FlyCommand } from '../aircraft/pilot';
import type { World } from '../world';
import type { Brain } from './brain';
import { illumination, irSignal, lockRange, missileRange, sunDirection, type Missile } from '../missiles';
import { useDecoys } from '../decoys';
import { jetClimb } from './intercept';
import { groundLevel } from '../terrain';
import { DEG, angleBetween, clamp } from '../../core/math';
import { L } from '../../i18n';
import * as dm from '../dmath';
import { rnd } from '../rng';

export interface IrState {
  /** Başlığın hedefi kesintisiz gördüğü süre (s): "ton"; radar güdümlüde radarın hedefi tuttuğu süre. */
  tone: number;
  lock: number;
  /** Tonun ya da radar kilidinin geldiği uçak (yalnız ekranda gösterilir; −1 yok). */
  on: number;
  /** Son atılan füze ve atış anı. */
  shotId: number;
  shotAt: number;
  /** Bana gelen, gördüğüm füze (−1 yok), gördüğüm an ve tepki sürem. */
  threat: number;
  seenAt: number;
  react: number;
}

export function newIrState(): IrState {
  return { tone: 0, lock: 0, on: -1, shotId: -1, shotAt: -1e9, threat: -1, seenAt: 0, react: 0 };
}

const _rel = new Vector3();
const _los = new Vector3();
const _aim = new Vector3();
const _to = new Vector3();
const _tv = new Vector3();

/** Füzenin yolunda dost var mı: atış yönünün 7° çevresinde, hedeften ~800 m öteye dek. */
function friendAhead(ac: Aircraft, world: World, los: Vector3, R: number): boolean {
  for (const f of world.aircraft) {
    if (f === ac || f.team !== ac.team || !f.airborne) continue;
    _to.subVectors(f.pos, ac.pos);
    const d = _to.length();
    if (d > R + 800 || d < 1) continue;
    if (_to.dot(los) / d > 0.9925) return true;
  }
  return false;
}

/** Hedefin dönüşüne dayanma, AIM-9B'ye göre: başlığın takip hızı ve füzenin dönüşü (B 1, E ~1,2, J ~1,7). */
const agility = (d: MissileDef) => Math.sqrt((d.track / 11) * (d.nMax / 10));

/** Kuyruk açısı eşiği (cos), AIM-9B'nin 45°'lik görüşü için verilen değerden bu füzenin görüşüne ölçeklenir. */
const astern = (d: MissileDef, cos: number) => dm.cos(dm.acosFast(cos) * (d.aspect / 45));

/** Pilotun nişan alırken çektiği G'nin üst sınırı: füzenin atış sınırı, ama uçağın kendisi de yorulmasın. */
const shotG = (ac: Aircraft, d: MissileDef) => Math.min(d.launchG, ac.spec.nMax * 0.8);

/** Bu düşman ısı güdümlü füzeye uygun duruyor mu: menzilde, kuyruğu bana dönük, sakin uçuyor. Hedef dağıtımı füzeli avcıya önce bunu verir. */
export function shotLooksGood(ac: Aircraft, e: Aircraft): boolean {
  const def = ac.missileOf('ir');
  if (!def || Math.abs(e.n) > 3 * agility(def)) return false;
  _rel.subVectors(e.pos, ac.pos);
  const R = _rel.length();
  if (R < def.rangeMin || R > missileRange(def, ac.pos.y) * 1.4) return false;
  _los.copy(_rel).divideScalar(R);
  return e.fwd.dot(_los) > astern(def, 0.72) && ac.fwd.dot(_los) > 0.5;
}

/** Bu hedefe giden dost füze sayısı: aynı uçağa art arda füze harcanmaz. */
function inbound(world: World, tgt: Aircraft, team: number): number {
  let n = 0;
  for (const m of world.missiles) if (m.team === team && m.targetId === tgt.id) n++;
  return n;
}

/** Pilotun atıştan önce tonu dinlediği süre (s). */
const toneTime = (ac: Aircraft) => clamp(0.85 / ac.skill, 0.55, 1.7);
/** Radar kilidinin oturması için beklediği süre (s). */
const lockTime = (ac: Aircraft) => clamp(2 / ac.skill, 1.4, 3);

/** Raydaki füzenin durumu, ekranda göstermek için (yalnız okur): tonun ya da radar kilidinin doluluğu (0–1) ve baktığı uçak. */
export function lockState(ac: Aircraft): { def: MissileDef; fill: number; targetId: number } | null {
  const ir = ac.brain.ir;
  const def = (ir.lock > 0 ? ac.missileOf('sarh') : null) ?? ac.missileOf('ir') ?? ac.missileOf('sarh');
  if (!def) return null;
  const fill = Math.min(1, def.seeker === 'sarh' ? ir.lock / lockTime(ac) : ir.tone / toneTime(ac));
  return { def, fill, targetId: fill > 0 ? ir.on : -1 };
}

/**
 * Fırsat atışı: liderini koruyan (ya da hedefi füzeye uygun olmayan) pilot, önünde egzozunu gördüğü sakin bir düşman varsa birkaç
 * saniyeliğine burnunu ona çevirir ve füzesini atar. true: bu adımda nişan alıyor.
 */
export function missileSnap(ac: Aircraft, brain: Brain, world: World, dt: number, cmd: FlyCommand): boolean {
  const def = ac.missileOf('ir');
  if (!def || world.time - brain.ir.shotAt < 3) return false;
  const ir = brain.ir;
  const far = Math.min(missileRange(def, ac.pos.y) * 0.9, 7000);
  const quick = agility(def);
  const side = astern(def, 0.76);
  let best: Aircraft | null = null;
  let bestS = 0;
  for (const e of world.aircraft) {
    if (e.team === ac.team || !e.airborne || e.status !== 'flying' || e.santa) continue;
    _rel.subVectors(e.pos, ac.pos);
    const R = _rel.length();
    if (R < def.rangeMin || R > far) continue;
    _los.copy(_rel).divideScalar(R);
    const off = angleBetween(ac.fwd, _los);
    if (off > 24 * DEG || Math.abs(e.n) > 3 * quick || e.fwd.dot(_los) < side || lockRange(def, irSignal(e, _los, def)) < R) continue;
    const s = 2 - off / (24 * DEG) - R / far + (e === brain.target ? 0.6 : 0) - inbound(world, e, ac.team) * 2;
    if (s > bestS) {
      bestS = s;
      best = e;
    }
  }
  if (!best) return false;
  _rel.subVectors(best.pos, ac.pos);
  const R = _rel.length();
  _los.copy(_rel).divideScalar(R);
  if (friendAhead(ac, world, _los, R)) return false;
  const err = angleBetween(ac.fwd, _los);
  const g = shotG(ac, def);
  cmd.dir.copy(_los);
  cmd.maxG = g + 2;
  cmd.turnGain = 3;
  cmd.speed = null;
  cmd.throttle = 0.9;
  if (err < 4 * DEG) {
    ir.tone += dt;
    ir.on = best.id;
  }
  brain.status = `${L('Fırsat: füze için nişan alıyor', 'Opportunity: lining up a missile shot')} (${best.callsign}, ${(R / 1000).toFixed(1)} km)`;
  if (ir.tone > toneTime(ac) && ac.n < g && err < 2.8 * DEG) {
    brain.fireMissile = best.id;
    brain.fireWith = def;
    ir.tone = 0;
    brain.status = `${L('Füze ateşlendi!', 'Missile away!')} ${best.callsign}`;
  }
  return true;
}

/**
 * Radar güdümlü füzeyle saldırı (AIM-9C). true: pilot radarını hedefte tutuyor (kilit bekliyor ya da yoldaki füzesini yönlendiriyor).
 * Kuyruktan yaklaşırken ısı güdümlüsü varsa onu yeğler: atıp serbest kalır.
 */
function radarRun(ac: Aircraft, brain: Brain, tgt: Aircraft, world: World, dt: number, cmd: FlyCommand, own: Missile | undefined): boolean {
  const ir = brain.ir;
  const guiding = !!own && own.def.seeker === 'sarh' && own.targetId === tgt.id;
  const def = ac.missileOf('sarh');
  if (!guiding && !def) return false;
  _rel.subVectors(tgt.pos, ac.pos);
  const R = Math.max(_rel.length(), 1);
  _los.copy(_rel).divideScalar(R);
  const km = `${(R / 1000).toFixed(1)} km`;
  if (guiding) {
    // Çok yaklaştıysa çarpışmamak için bırakır
    if (R < 600) return false;
    cmd.dir.copy(_los);
    cmd.maxG = Math.min(ac.spec.nMax, 6);
    cmd.turnGain = 3;
    cmd.throttle = 0.8;
    cmd.speed = null;
    cmd.afterburner = false;
    cmd.minAlt = 220;
    brain.status = `${L('Füzesini radarla yönlendiriyor', 'Guiding its missile by radar')} (${tgt.callsign}, ${km})`;
    return true;
  }
  const tail = tgt.fwd.dot(_los);
  tgt.velocity(_tv);
  const closure = ac.speed * ac.fwd.dot(_los) - _tv.dot(_los);
  // Karşıdan gelen hedefe tam menzil, kaçana beşte ikisi
  const far = missileRange(def!, Math.min(ac.pos.y, tgt.pos.y)) * (0.4 + 0.3 * (1 - tail));
  const light = illumination(ac, tgt);
  if (tail > 0.6 && ac.missileOf('ir')) return false;
  if (R > far * 1.3 || R < def!.rangeMin + Math.max(0, closure) * 1.6 || light < 0.3 || Math.abs(tgt.n) > 5 || inbound(world, tgt, ac.team) > 0) {
    ir.lock = Math.max(0, ir.lock - dt * 2);
    return false;
  }
  const err = angleBetween(ac.fwd, _los);
  cmd.dir.copy(_los);
  cmd.maxG = shotG(ac, def!) + 1.5;
  cmd.turnGain = 3;
  cmd.speed = null;
  cmd.throttle = 1;
  cmd.minAlt = 220;
  if (err < 12 * DEG) {
    ir.lock += dt;
    ir.on = tgt.id;
  }
  brain.status = `${L('Radar kilidi: füze için bekliyor', 'Radar lock: waiting to fire')} (${tgt.callsign}, ${km})`;
  if (ir.lock > lockTime(ac) && light > 0.45 && R < far * 0.92 && err < 7 * DEG && ac.n < shotG(ac, def!) && world.time - ir.shotAt > 3 && !friendAhead(ac, world, _los, R)) {
    brain.fireMissile = tgt.id;
    brain.fireWith = def;
    ir.lock = 0;
    brain.status = `${L('Radar güdümlü füze ateşlendi!', 'Radar-guided missile away!')} ${tgt.callsign}`;
  }
  return true;
}

/**
 * Füzeyle saldırı. true: pilot bu adımda füze için uçuyor (yerleşme, ton bekleme, füzesini izleme); false: topla dövüşür. Ateş kararı
 * brain.fireMissile'a yazılır (world.ts atar).
 */
export function missileRun(ac: Aircraft, brain: Brain, tgt: Aircraft, world: World, dt: number, cmd: FlyCommand): boolean {
  if (tgt.santa) return false;
  const ir = brain.ir;
  const own = ir.shotId >= 0 ? world.missileById(ir.shotId) : undefined;
  if (radarRun(ac, brain, tgt, world, dt, cmd, own)) return true;
  const def = ac.missileOf('ir');
  const flying = !!own && own.targetId === tgt.id;
  if (!def && !flying) return false;
  _rel.subVectors(tgt.pos, ac.pos);
  const R = Math.max(_rel.length(), 1);
  _los.copy(_rel).divideScalar(R);
  const tail = tgt.fwd.dot(_los);
  const err = angleBetween(ac.fwd, _los);
  tgt.velocity(_tv);
  const closure = ac.speed * ac.fwd.dot(_los) - _tv.dot(_los);
  const bomber = tgt.spec.role !== 'fighter';

  // Füzesi yolda: hedefin arkasında, topa girmeden izler
  if (flying && R > 750) {
    cmd.dir.copy(_los);
    cmd.maxG = Math.min(ac.spec.nMax, 5);
    cmd.throttle = clamp(0.7 - (closure - 10) * 0.012, 0.25, 0.95);
    cmd.speed = null;
    cmd.afterburner = false;
    brain.status = `${L('Füzesini izliyor', 'Watching its missile')} (${tgt.callsign})`;
    // Bombardıman uçağına ikinci füze hemen arkasından: tek füzenin düşürme şansı düşük
    if (def && bomber && own!.t > 1.4 && world.time - ir.shotAt > 1.4 && ac.skill > 0.85 && err < 3 * DEG && ac.n < shotG(ac, def) && R > def.rangeMin &&
      R < missileRange(def, ac.pos.y) * 0.9 && inbound(world, tgt, ac.team) < 2 && !friendAhead(ac, world, _los, R)) {
      brain.fireMissile = tgt.id;
      brain.fireWith = def;
    }
    return true;
  }
  // Hedefe başka bir dostun füzesi gidiyor: sonucu beklenir (füze az)
  if (!def || inbound(world, tgt, ac.team) > 0) return false;

  const low = Math.min(ac.pos.y, tgt.pos.y);
  const far = missileRange(def, low);
  const quick = agility(def);
  const g = shotG(ac, def);
  // Pilotun atış uzaklığı kestirimi: usta erken atmaz, acemi menzilin sınırından atar. Uzun menzilli füzede de avcıya gözle seçtiği
  // uzaklıktan atar
  const open = Math.min(far * clamp(1.02 - 0.22 * ac.skill, 0.68, 0.95), bomber ? 9000 : 6000) * (bomber ? 1.1 : 1);
  const near = def.rangeMin + Math.max(0, closure) * 1.2;
  // Arkasında değilse, çok yakınsa ya da hedef sert dönüyorsa füzeye uygun değil: topla (ya da önce arkasına geçerek) dövüşür
  const hard = Math.abs(tgt.n) > 3.4 * quick && R < 2600;
  if (tail < 0.4 || R < near * 0.85 || R > 12000 || hard) {
    ir.tone = Math.max(0, ir.tone - dt * 2);
    return false;
  }
  cmd.speed = null;
  cmd.minAlt = 220;
  // Ton 45°'den de gelir ama hedef biraz dönünce kaybolur: usta pilot ~35°'nin içine girmeden atmaz
  const sees = tail > astern(def, clamp(0.66 + 0.14 * ac.skill, 0.72, 0.83)) && lockRange(def, irSignal(tgt, _los, def)) > R;
  if (sees && R < open && err < 4 * DEG) {
    // Ton: burun hedefte, yük az; yaklaşma hızı atış penceresini uzatacak kadar
    ir.tone += dt;
    ir.on = tgt.id;
    cmd.dir.copy(_los);
    cmd.turnGain = 2.6 + 0.6 * ac.skill;
    cmd.maxG = g + 1.5;
    cmd.throttle = clamp(0.75 - (closure - 30) * 0.012, 0.3, 1);
    brain.status = `${L('Füze: başlığın tonunu bekliyor', 'Missile: waiting for the tone')} (${tgt.callsign}, ${(R / 1000).toFixed(1)} km)`;
    const sun = sunDirection(world);
    // Güneşin çevresinde aldanma açısının ~2,5 katı pay bırakır
    const glare = !!sun && sun.dot(_los) > dm.cos(def.sunAngle * 2.5 * DEG) && ac.skill > 0.75;
    if (ir.tone > toneTime(ac) && ac.n < g && err < 2.8 * DEG && Math.abs(tgt.n) < (2.2 + 1.2 / ac.skill) * quick && !glare &&
      world.time - ir.shotAt > 2.5 && !friendAhead(ac, world, _los, R)) {
      brain.fireMissile = tgt.id;
      brain.fireWith = def;
      ir.tone = 0;
      brain.status = `${L('Füze ateşlendi!', 'Missile away!')} ${tgt.callsign}`;
    }
    return true;
  }
  ir.tone = Math.max(0, ir.tone - dt * 2);
  // Yerleşme: hedefin ~2 km arkasına ve biraz altına; uzaktayken ileride olacağı yere keser
  const back = Math.min(open * 0.7, 2200);
  const tgo = clamp((R - back) / Math.max(closure, 60), 0, 14);
  _aim.copy(tgt.pos).addScaledVector(_tv, tgo);
  _aim.addScaledVector(tgt.fwd, -back * 0.4);
  _aim.y -= R > 2500 ? 140 : 40;
  _aim.y = Math.max(_aim.y, groundLevel(tgt.pos.x, tgt.pos.z) + 260);
  if (R < open * 1.15) cmd.dir.copy(_los);
  else {
    cmd.dir.subVectors(_aim, ac.pos).normalize();
    // Üstteki hedefe tırmanış hızını koruyarak: dik çekince Mach 0,3'e düşüp hedefi kaçırıyordu
    if (ac.spec.climbRun) jetClimb(cmd.dir, ac, _aim.y);
  }
  cmd.maxG = Math.min(ac.spec.nMax * 0.8, 5);
  cmd.liftUse = 0.85;
  cmd.throttle = R > open ? 1 : clamp(0.8 - (closure - 40) * 0.012, 0.35, 1);
  if (R > open && closure < (ac.burner.on ? 140 : 90)) {
    cmd.afterburner = true;
    cmd.burnerDash = R > 6000;
  } else cmd.afterburner = false;
  brain.status = `${L('Füze: hedefin arkasına yerleşiyor', 'Missile: settling in astern of')} ${tgt.callsign} (${(R / 1000).toFixed(1)} km)`;
  return true;
}

/** Bana gelen füzeyi görmeye çalış (algı adımında, ~0,5 sn'de bir): motoru yanan füzenin dumanı seçilir; kol arkadaşı da uyarır. */
export function watchMissiles(ac: Aircraft, world: World, ir: IrState): void {
  if (!world.missiles.length || ir.threat >= 0) return;
  for (const m of world.missiles) {
    if (m.team === ac.team || m.targetId !== ac.id) continue;
    _to.subVectors(m.pos, ac.pos);
    const d = _to.length();
    if (d > 4500) continue;
    const front = ac.fwd.dot(_to) / Math.max(d, 1);
    const rear = Math.min(0.9, ac.spec.rearView + ac.mods.rearViewAdd);
    const look = front > 0.3 ? 1 : front > -0.4 ? 0.7 : ac.spec.crew > 1 ? 0.7 : rear * 0.75;
    let p = (m.burn > 0 ? 0.55 : 0.22) * look;
    if (ac.flight) {
      let calls = 0;
      for (const f of ac.flight.members) if (f !== ac && f.airborne && f.pos.distanceToSquared(ac.pos) < 3000 * 3000) calls++;
      p += Math.min(calls, 2) * (m.burn > 0 ? 0.12 : 0.05);
    }
    if (rnd() < p * clamp(ac.skill, 0.6, 1.25)) {
      ir.threat = m.id;
      ir.seenAt = world.time;
      ir.react = (0.45 + rnd() * 0.6) / Math.max(0.6, ac.skill);
      return;
    }
  }
}

/** Füzeden kaçış; true: pilot bu adımda füzeye karşı uçuyor. Ağır bombardıman uçağı kaçamaz. */
export function missileBreak(ac: Aircraft, brain: Brain, world: World, cmd: FlyCommand): boolean {
  const ir = brain.ir;
  if (ir.threat < 0) return false;
  const m = world.missileById(ir.threat);
  if (!m || m.targetId !== ac.id) {
    ir.threat = -1;
    return false;
  }
  if (world.time < ir.seenAt + ir.react) return false;
  const decoying = useDecoys(world, ac, m);
  if (ac.spec.nMax <= 4) return false;
  _to.subVectors(m.pos, ac.pos);
  const d = Math.max(_to.length(), 1);
  _to.divideScalar(d);
  // Füzeye doğru azami G: füze yana gelir, egzoz saklanır. Yere yakın değilse hafif alçalan dönüş hızı korur
  cmd.dir.copy(_to);
  cmd.dir.y = clamp(cmd.dir.y, -0.3, 0.2);
  cmd.maxG = ac.spec.nMax * clamp(0.86 + 0.12 * ac.skill, 0.9, 1);
  cmd.turnGain = 5;
  cmd.liftUse = 1;
  cmd.throttle = 0.3;
  cmd.speed = null;
  cmd.afterburner = false;
  cmd.minAlt = 220;
  const drop = !decoying ? '' : m.def.seeker === 'ir' ? L(', flare atıyor', ', dropping flares') : L(', chaff atıyor', ', dropping chaff');
  brain.status = `${L('Savunma: füzeden kaçıyor', 'Defensive: breaking into a missile')}${drop} (${(d / 1000).toFixed(1)} km)`;
  return true;
}
