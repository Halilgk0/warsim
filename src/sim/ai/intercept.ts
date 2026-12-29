// Önleme (2026-12-25; art yakıcılı ve füzeli jetler): tırmanış çizelgesi ve hedefin arkasına dolanma.
//
//  - Tırmanış: jet en iyi tırmanmayı ses hızının hemen altında yapar (F-100 ve F8U'da Mach ~0,9). Önce alçakta o hıza koşar, sonra
//    hızı tutacak diklikte tırmanır. Eskiden burnu hemen hedefin irtifasına kaldırıp Mach 0,55'te asılı kalıyor, 8 km'ye üç
//    buçuk dakikada çıkıyordu.
//  - Kol tırmanışı (groupClimb, limitFollow): devriyeye ve dönüşe giden kol da aynı çizelgeyle tırmanır; lider gazın birazını kanat
//    adamlarına bırakır, geride kalan önce hızlanır. Eskiden F-100D devriyeye 520 km/sa ile çıkıyor, kol 3 km'ye yayılıyor, düşman
//    gelince hızsız yakalanıyordu.
//  - Arkaya dolanma: ısı güdümlü füze yalnız arkadan görür; karşıdan gelen bombardıman uçağına burun buruna giden avcı yanından geçip
//    dönüyor, iki dakika kovalamak zorunda kalıyordu. Yer kontrolü gerçekte avcıyı hedefin yanına açar, uygun anda içe döndürür
//    (stern conversion): dönüş hedefin 2–3 km arkasında, onunla aynı yönde biter.
//
//    Hesap hedefle birlikte kayan eksende: s hedefin önündeki, l yanındaki uzaklık. φ avcının rotasının hedefinkine göre açısı (dışa
//    doğru artı), r dönüş yarıçapı. İçe dönüş Θ kadar döner (dışa bakarken 2π − φ, içe bakarken −φ), Θ·r/V sürer ve avcıyı içe
//    r·(1 − cos φ), hedefin yönünde −r·sin φ taşır; bu sürede hedef Vt·Θ·r/V yol alır. Hedefin `back` arkasında bitmesi için dönüş
//    l = r·(1 − cos φ), s = Vt·Θ·r/V + r·sin φ − back noktasında başlar.

import { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import type { FlyCommand } from '../aircraft/pilot';
import { storesDrag, sustainedG } from '../aircraft/flightModel';
import { dragAt, sustainableLoad, thrustAt } from '../aircraft/aero';
import { damageEffects } from '../aircraft/damage';
import { soundSpeed } from '../atmosphere';
import { groundLevel } from '../terrain';
import { G, clamp, smoothstep } from '../../core/math';
import * as dm from '../dmath';

/** En iyi tırmanma hızı (Mach) art yakıcıyla: ses hızının hemen altı. */
const CLIMB_MACH = 0.88;
/** Alevsiz önlemede hız (Mach): en iyi tırmanma hızının üstünde, hedefe yol alarak; düz uçuşta bu hıza çıkamayan jette (Panther) azami
 *  hızının bu kadarı. */
const CLIMB_MACH_DRY = 0.78;
const DRY_TOP = 0.88;
/** Kol tırmanışı en iyi tırmanma hızının bu kadar üstünde (Mach). */
const DRY_FAST = 0.06;
/** Kol tırmanışında liderin gazı: kanat adamlarının yetişme payı. */
const LEAD_THROTTLE = 0.95;

/** Bu irtifada tutulacak tırmanma hızı (Mach): başarım tablosundan. group: kol yolda, acelesiz tırmanıyor. */
function climbMach(ac: Aircraft, h: number, group: boolean): number {
  if (ac.engine.afterburner) return CLIMB_MACH;
  const t = ac.spec.perfDry ?? ac.spec.perf;
  const v = group ? t.vy : t.vmax;
  const x = clamp(h / 500, 0, v.length - 1.001);
  const i = Math.floor(x);
  const M = (v[i] + (v[i + 1] - v[i]) * (x - i)) / soundSpeed(h);
  return group ? Math.min(M + DRY_FAST, CLIMB_MACH) : Math.min(M * DRY_TOP, CLIMB_MACH_DRY);
}

/** Uçağın şimdiki gazı ve hızıyla sürdürebileceği tırmanma dikliği (sinüs); tutacağı hızın altındaysa payın çoğu hızlanmaya kalır. */
function climbSin(ac: Aircraft, h: number, best: number): number {
  const s = ac.spec;
  const fx = damageEffects(ac.damage);
  const T = thrustAt(s, ac.speed, h, ac.engine, ac.mods, fx.thrustMul);
  const D = dragAt(s, ac.speed, h, 1, ac.mass, (1 + storesDrag(ac)) * fx.dragMul);
  const M = ac.speed / soundSpeed(h);
  return ((T - D) / (ac.mass * G)) * (0.14 + 0.86 * smoothstep(best * 0.57, best, M)) + Math.max(0, M - best) * 2.5;
}

const DRY = { throttle: 1, spool: 1, wep: false, afterburner: false };

/**
 * Devriye çemberinin yarıçapı (2026-12-29): yüksekte alevsiz jet dar çemberi hız ve irtifa kaybetmeden dönemez (F-104 ve F-100 kolları
 * 9 km'lik devriyede dönerek 5 km'ye ve 500 km/sa'e iniyordu). Kuru güçte sürdürebileceği dönüşün yarısıyla döner; seçilen çember
 * yetiyorsa o kalır.
 */
export function patrolCircle(ac: Aircraft, radius: number, speed: number): number {
  const h = Math.max(ac.pos.y, 0);
  const fx = damageEffects(ac.damage);
  const T = thrustAt(ac.spec, speed, h, DRY, ac.mods, fx.thrustMul);
  const n = sustainableLoad(ac.spec, speed, h, ac.mass, T, (1 + storesDrag(ac)) * fx.dragMul, ac.spec.nMax);
  const g = clamp(1 + (n - 1) * 0.45, 1.06, 2);
  return Math.max(radius, (speed * speed) / (G * Math.sqrt(g * g - 1)));
}

/** headingWithAlt'ın verdiği yönün dikliğini jetin tırmanış çizelgesine göre yeniden kurar (alt: çıkılacak irtifa). */
export function jetClimb(dir: Vector3, ac: Aircraft, alt: number, group = false): void {
  const h = Math.max(ac.pos.y, 0);
  const up = alt - h;
  const flat = dm.hypot2(dir.x, dir.z);
  if (up < (group ? 60 : 500) || flat < 1e-3) return;
  const hx = dir.x / flat;
  const hz = dir.z / flat;
  // Önünde alçaktan aşılamayacak yamaç varsa hızlanmayı bekletmez: olağan tırmanış açısı kalır
  for (let d = 500; d <= 4000; d += 500) if (groundLevel(ac.pos.x + hx * d, ac.pos.z + hz * d) + 200 > h) return;
  const sin = clamp(Math.min(climbSin(ac, h, climbMach(ac, h, group)), up * 0.0007), 0.02, 0.78);
  const cos = Math.sqrt(1 - sin * sin);
  dir.set(hx * cos, sin, hz * cos);
}

/**
 * Kol liderinin yoldaki tırmanışı: tırmanma hızını tutar, gazı kanat adamlarına pay bırakacak kadar açar; kol dağıldıkça (lag:
 * en gerideki kanat adamının uzaklığı) biraz daha kısar. Son 300 m'de hızı yine davranış belirler.
 */
export function groupClimb(ac: Aircraft, cmd: FlyCommand, alt: number, lag: number): void {
  const up = alt - Math.max(ac.pos.y, 0);
  if (up < 60) return;
  jetClimb(cmd.dir, ac, alt, true);
  if (up < 300) return;
  cmd.throttle = clamp(LEAD_THROTTLE - Math.max(0, lag - 700) / 12000, 0.78, LEAD_THROTTLE);
  cmd.speed = null;
}

/**
 * Lideri tırmanışta izleyen kanat adamı: yerine doğru liderden dik tırmanmaz, hızını düşürecekse önce hızlanır (along: yerinin ne
 * kadar gerisinde). Çok geride kalan art yakıcısını yakar.
 */
export function limitFollow(ac: Aircraft, leader: Aircraft, along: number, cmd: FlyCommand): void {
  const dir = cmd.dir;
  const flat = dm.hypot2(dir.x, dir.z);
  if (flat > 1e-3 && dir.y > 0) {
    const h = Math.max(ac.pos.y, 0);
    const best = leader.speed / soundSpeed(h) + 0.01 + clamp(along / 3000, 0, 1) * 0.08;
    const sin = clamp(Math.max(leader.fwd.y, climbSin(ac, h, best)), 0.02, 0.9);
    dir.y = Math.min(dir.y, (flat * sin) / Math.sqrt(1 - sin * sin));
  }
  if (along > 900) cmd.afterburner = cmd.burnerDash = true;
}

export interface SternState {
  /** Dolanılan hedef, seçilen yan (hedefin yönüne göre sol +1, sağ −1) ve içe dönüşün başlayıp başlamadığı. */
  id: number;
  side: number;
  turning: boolean;
}

export function newSternState(): SternState {
  return { id: -1, side: 1, turning: false };
}

/**
 * Hedefin yanından açılıp arkasına dolanma. pos, vel: hedefin (ya da izinin) konumu ve hızı; back: arkasında yerleşilecek uzaklık.
 * true: bu adımda dolanıyor (cmd'nin yönü ve yükü yazıldı); false: hedefin arkasında ya da dolanmaya uygun değil.
 */
export function sternTurn(ac: Aircraft, id: number, pos: Vector3, vel: Vector3, back: number, st: SternState, cmd: FlyCommand): boolean {
  const vt = dm.hypot2(vel.x, vel.z);
  const v = Math.max(ac.speed, 150);
  if (vt < 60 || v < vt * 0.85) return false;
  const ux = vel.x / vt;
  const uz = vel.z / vt;
  const nx = -uz;
  const nz = ux;
  const dx = ac.pos.x - pos.x;
  const dz = ac.pos.z - pos.z;
  const s = dx * ux + dz * uz;
  const l = dx * nx + dz * nz;
  const hv = dm.hypot2(ac.fwd.x, ac.fwd.z) || 1;
  const along = clamp((ac.fwd.x * ux + ac.fwd.z * uz) / hv, -1, 1);
  if (st.id !== id) {
    st.id = id;
    st.turning = false;
    // Yan: hedefin rotasının zaten bulunduğu yanı; tam karşısındaysa burnunun baktığı yan
    const drift = ac.fwd.x * nx + ac.fwd.z * nz;
    st.side = Math.abs(l) > 700 ? Math.sign(l) : drift !== 0 ? Math.sign(drift) : 1;
  }
  // Arkasında ve aynı yöne bakıyor: dolanma bitti
  if (s < -back * 0.5 && along > 0.55) return false;
  if (s < -back * 2.5) return false;
  const n = Math.min(clamp(sustainedG(ac) * 1.25, 3, 4), ac.spec.nMax * 0.75);
  const r = (v * v) / (G * Math.sqrt(n * n - 1));
  const out = ((ac.fwd.x * nx + ac.fwd.z * nz) / hv) * st.side;
  const phi = out >= 0 ? dm.acos(along) : -dm.acos(along);
  const turn = phi > 0 ? 2 * Math.PI - phi : -phi;
  const need = r * (1 - along);
  const sTurn = (vt * turn * r) / v + r * out - back;
  // Yatışa giriş ~1 sn
  if (!st.turning && s < sTurn + v + vt) st.turning = true;
  if (st.turning) {
    // İçe dönüş: hedefin gerisinde kalacak noktanın üstüne
    let tq = 0;
    let qx = 0;
    let qz = 0;
    for (let i = 0; i < 2; i++) {
      qx = pos.x + ux * (vt * tq - back) - ac.pos.x;
      qz = pos.z + uz * (vt * tq - back) - ac.pos.z;
      tq = Math.min(dm.hypot2(qx, qz) / v, 25);
    }
    const ql = dm.hypot2(qx, qz) || 1;
    cmd.dir.set(qx / ql, clamp((pos.y - 60 - ac.pos.y) / Math.max(ql, 1500), -0.2, 0.2), qz / ql).normalize();
    if (ac.spec.climbRun) jetClimb(cmd.dir, ac, pos.y);
    cmd.maxG = n;
    cmd.turnGain = 3;
  } else {
    // Açılma: hedefle birlikte kayan dönüş noktasına
    let t = 0;
    let ax = 0;
    let az = 0;
    const off = st.side * Math.max(need, r * 1.2);
    for (let i = 0; i < 3; i++) {
      const f = vt * t + Math.max(sTurn, 0);
      ax = pos.x + ux * f + nx * off - ac.pos.x;
      az = pos.z + uz * f + nz * off - ac.pos.z;
      t = Math.min(dm.hypot2(ax, az) / v, 90);
    }
    const al = dm.hypot2(ax, az) || 1;
    cmd.dir.set(ax / al, clamp((pos.y + 150 - ac.pos.y) / Math.max(al, 2500), -0.2, 0.3), az / al).normalize();
    if (ac.spec.climbRun) jetClimb(cmd.dir, ac, pos.y + 150);
    cmd.maxG = 3;
  }
  cmd.liftUse = 0.85;
  cmd.speed = null;
  cmd.throttle = 1;
  return true;
}
