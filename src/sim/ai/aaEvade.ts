// Uçaksavardan kaçınma.
//
// - Rota: intikal ve dönüşte bilinen düşman bataryalarının menzili dolanılır. Bataryanın tavanının üstünden geçen ya da
//   görev hedefinin dibindeki (kaçınılamaz; bastırma kolunun işi) bataryalar hesaba katılmaz.
//   Hedefi ya da bu bacağın varış noktasını (rota noktası, dönüş üssü) menziline alan batarya da dolanılmaz: oraya
//   varmak için menzile girmek zorunlu. Eskiden yalnız hedefin 4 km yakınındakiler sayılmıyordu; hedefini 5–8 km öteden
//   ağır toplar koruyan pike ve taarruz kolları menzilin kenarında sonsuza dek daire çiziyordu (2026-11-21, oyuncu
//   bildirimi; ölçüm tools/sim/ucaksavar_daire: Ju 87 ve Il-2 25 dakikada hedefe hiç varamıyordu).
//   Yatay bombardımanda koşu çizgisini (IP → hedef) menziline alan batarya da dolanılmaz: koşu düz uçulur, o menzilden
//   nasılsa geçilecek. Eskiden hedefi uçaksavar halkasıyla korunan kol IP'ye gelirken halkadan 40°'yi aşan sapıyor, IP'de
//   koşu çizgisine 60–70° kırarak dönüyordu (2026-12-11, oyuncu bildirimi: "hedefe yaklaşınca savruluyor, yeniden
//   konumlanıyor"; ölçüm tools/sim/yatay_bukum).
//   Güvenlik: AVOID_MAX boyunca dolanan uçak (aradaki CLEAR_RESET'ten kısa serbest anlar sayacı sıfırlamaz) PRESS süresince
//   dolanmayı bırakıp doğrudan gider.
// - Flak altında zikzak: ağır flak mermisi ~10 sn uçar ve atış o anki rotaya göre kestirilir; kol 8 sn'de bir 14°
//   yön ve biraz irtifa değiştirirse patlama yüzlerce metre öteye düşer. Bombalama koşusunda yapılmaz (nişan bozulur).
// - Kaçamak: hafif uçaksavarın izli mermileri gelirken taarruz uçağı hedeften çıkarken yön değiştirir.

import type { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import type { World } from '../world';
import { DEG, clamp } from '../../core/math';
import * as dm from '../dmath';

/** Kesintisiz dolanma sınırı (sn) ve sonra doğrudan gidilen süre (sn). */
const AVOID_MAX = 240;
const PRESS = 180;
/** Hedefe son yaklaşmada (taarruz ve pike kolunun görev evresi; evrenin kendi süre sınırı var) dolanma sınırı (sn). */
export const AVOID_FINAL = 60;
/** Dolanma sayacını sıfırlayan kesintisiz serbest uçuş (sn). */
const CLEAR_RESET = 60;

/** Yatay uzaklık: (x, z) noktasından a–b doğru parçasına. */
function segDist(x: number, z: number, a: Vector3, b: Vector3): number {
  const ux = b.x - a.x;
  const uz = b.z - a.z;
  const l2 = ux * ux + uz * uz;
  const t = l2 > 0 ? clamp(((x - a.x) * ux + (z - a.z) * uz) / l2, 0, 1) : 0;
  return dm.hypot2(x - a.x - ux * t, z - a.z - uz * t);
}

function rotateH(dir: Vector3, a: number): void {
  const c = dm.cos(a);
  const s = dm.sin(a);
  const x = dir.x * c - dir.z * s;
  dir.z = dir.x * s + dir.z * c;
  dir.x = x;
}

/**
 * Rota üstündeki düşman bataryalarının menzilinden yana sap (en çok limit sn; sonra PRESS boyunca doğrudan). `keep`: görev hedefi (yakınındaki ya da onu menziline alan
 * bataryalar dolanılmaz); `dest`: bu bacağın varış noktası (rota noktası, dönüş üssü; onu menziline alan batarya da); `runFrom`:
 * yatay bombardımanın IP'si (IP → `keep` koşu çizgisini menziline alan batarya da).
 */
export function avoidAA(
  ac: Aircraft, world: World, dir: Vector3, keep: Vector3 | null, dest: Vector3 | null = null, limit = AVOID_MAX, runFrom: Vector3 | null = null,
): boolean {
  const hl = dm.hypot2(dir.x, dir.z);
  if (hl < 1e-3) return false;
  if (world.time < ac.aaPressUntil) return false;
  const hx = dir.x / hl;
  const hz = dir.z / hl;
  let px = 0;
  let pz = 0;
  for (const s of world.structures) {
    if (s.kind !== 'aa' || s.team === ac.team || s.destroyed || !s.active || !s.aa) continue;
    const env = s.aa.envelope();
    if (env.range <= 0 || ac.pos.y - s.pos.y > env.ceiling + 300) continue;
    const R = env.range + 800;
    if (keep && dm.hypot2(s.pos.x - keep.x, s.pos.z - keep.z) < Math.max(4000, R)) continue;
    if (dest && dm.hypot2(s.pos.x - dest.x, s.pos.z - dest.z) < R) continue;
    if (runFrom && keep && segDist(s.pos.x, s.pos.z, runFrom, keep) < R) continue;
    const rx = s.pos.x - ac.pos.x;
    const rz = s.pos.z - ac.pos.z;
    const along = rx * hx + rz * hz;
    if (along < -R) continue;
    // Önümüzdeki 9 km'lik yolun bataryaya en yakın noktası
    const t = clamp(along, 0, 9000);
    const close = dm.hypot2(rx - hx * t, rz - hz * t);
    if (close > R) continue;
    // Bataryanın rota çizgisine göre bulunduğu yanın tersine
    let lx = rx - hx * along;
    let lz = rz - hz * along;
    let ll = dm.hypot2(lx, lz);
    if (ll < 1) {
      lx = -hz;
      lz = hx;
      ll = 1;
    }
    const w = (R - close) / R;
    px -= (lx / ll) * w;
    pz -= (lz / ll) * w;
    // Zaten menzilin içindeyse doğrudan dışarı
    const d = dm.hypot2(rx, rz);
    if (d < R && d > 1) {
      px -= (rx / d) * ((R - d) / R);
      pz -= (rz / d) * ((R - d) / R);
    }
  }
  if (px === 0 && pz === 0) {
    // Sayaç ancak CLEAR_RESET boyunca serbest kalınca sıfırlanır: sıkı halkada dönerken bataryalar bir an arkada kalıp sayacı
    // sıfırlıyordu, güvenlik hiç devreye girmiyordu (2026-11-24, oyuncu bildirimi; tools/sim/ucaksavar_halka)
    if (ac.aaClearSince < 0) ac.aaClearSince = world.time;
    else if (world.time - ac.aaClearSince > CLEAR_RESET) ac.aaAvoidSince = -1;
    return false;
  }
  ac.aaClearSince = -1;
  if (ac.aaAvoidSince < 0) ac.aaAvoidSince = world.time;
  else if (world.time - ac.aaAvoidSince > limit) {
    ac.aaAvoidSince = -1;
    ac.aaPressUntil = world.time + PRESS;
    return false;
  }
  const nx = hx + px * 1.6;
  const nz = hz + pz * 1.6;
  const nl = dm.hypot2(nx, nz) || 1;
  dir.x = (nx / nl) * hl;
  dir.z = (nz / nl) * hl;
  return true;
}

/** Flak yakına patladıysa (son 25 sn) zikzak: yön ve irtifa düzenli aralıkla değişir. */
export function flakWeave(ac: Aircraft, world: World, dir: Vector3): boolean {
  const last = Math.max(ac.flakTime, ac.flight?.flakTime ?? -1e9);
  if (world.time - last > 25) return false;
  const bomber = ac.spec.role === 'bomber';
  const half = bomber ? 8 : 5;
  const sign = Math.floor((world.time + (ac.flight?.id ?? ac.id) * 1.3) / half) % 2 === 0 ? 1 : -1;
  rotateH(dir, (bomber ? 14 : 22) * DEG * sign);
  dir.y += 0.05 * sign;
  return true;
}

/** Hafif uçaksavar ateşi altında (son 3 sn) kaçamak: 1,6 sn'de bir 25° yana. */
export function aaJink(ac: Aircraft, world: World, dir: Vector3): boolean {
  if (world.time - ac.aaFireTime > 3) return false;
  const sign = Math.floor(world.time / 1.6 + ac.id * 0.37) % 2 === 0 ? 1 : -1;
  rotateH(dir, 25 * DEG * sign);
  return true;
}
