// Yatay bombardıman. IP'den (başlangıç noktası) hedefe düz ve sabit koşu.
// Lider bombardımancı nişangâhla bombanın düşeceği noktayı hesaplar, yanal hatayı küçük yön
// düzeltmeleriyle sıfırlar; düşüş noktası hedefe ulaşınca bırakır. Kol, liderin bıraktığı anda
// seri halinde bırakır: formasyon genişliği kadar bir halı deseni oluşur.
// Nişangâh hatası irtifayla büyür; gelişmiş nişangâh araştırması yarıya indirir.

import { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import type { Brain } from './brain';
import type { FlyCommand } from '../aircraft/pilot';
import type { World } from '../world';
import { clamp } from '../../core/math';
import { headingWithAlt, routeTo } from './nav';
import { predictImpact } from './strike';
import { flakWeave } from './aaEvade';
import { L } from '../../i18n';
import * as dm from '../dmath';
import { gauss } from '../rng';

const _i = new Vector3();
const _aim = new Vector3();

/** Seri atışta bombalar arası süre (s). */
export const STICK_INTERVAL = 0.22;

export function bombRunLeader(ac: Aircraft, brain: Brain, world: World, cmd: FlyCommand): void {
  const fl = ac.flight!;
  const p = fl.plan;
  const gt = p.targetStructureId !== null ? world.structureById(p.targetStructureId) : undefined;
  const t = world.time;
  if (!gt) return;
  if (!fl.bomb.started) {
    fl.bomb.started = true;
    const agl = Math.max(ac.pos.y - gt.pos.y, 800);
    const sigma = 75 * (agl / 4000) * ac.mods.bombsightMul * ac.mods.strikeAimMul;
    fl.bomb.aimOffset.set(gauss() * sigma, 0, gauss() * sigma);
    world.log(L(`${fl.name} bombardıman koşusuna başladı: ${gt.name}`, `${fl.name} began its bomb run: ${gt.name}`), ac.team, 'strike');
  }
  const fhx = ac.fwd.x;
  const fhz = ac.fwd.z;
  const fl2 = dm.hypot2(fhx, fhz) || 1;
  const fx = fhx / fl2;
  const fz = fhz / fl2;
  if (fl.bomb.released) {
    // Bırakış sonrası: 10 sn düz, sonra eve dön
    if (t - fl.bomb.releaseTime < 10) headingWithAlt(cmd.dir, ac, fx, fz, p.altitude);
    else {
      const home = world.airbaseById(fl.returnBaseId)?.s.pos ?? ac.pos;
      routeTo(cmd.dir, ac, home.x - ac.pos.x, home.z - ac.pos.z, p.altitude);
      // Bombalar atıldı: hedef bölgesinin flakından zikzakla çık
      flakWeave(ac, world, cmd.dir);
    }
    cmd.maxG = 1.8;
    brain.status = L('Bombalar atıldı: hedeften çıkış', 'Bombs away: egressing');
    return;
  }
  _aim.copy(gt.pos).add(fl.bomb.aimOffset);
  predictImpact(ac, gt.pos.y, _i);
  const ex = _aim.x - _i.x;
  const ez = _aim.z - _i.z;
  const along = ex * fx + ez * fz;
  const cross = -ex * fz + ez * fx;
  const toAimX = _aim.x - ac.pos.x;
  const toAimZ = _aim.z - ac.pos.z;
  const distAim = dm.hypot2(toAimX, toAimZ);
  // Bombanın ileri atımı: yüksek ve hızlı jet bombardıman uçağında 10 km'yi aşar (sabit 9 km sınırı geç bıraktırıyordu)
  const reach = Math.max(9000, dm.hypot2(_i.x - ac.pos.x, _i.z - ac.pos.z) + 3000);
  if (distAim > reach || along < -2000) {
    // Koşu yönünü yakala
    headingWithAlt(cmd.dir, ac, toAimX, toAimZ, p.altitude);
  } else {
    // Sağ = (-fz, fx). Yanal hatayı küçük yön düzeltmeleriyle sıfırla
    const k = clamp(cross / 1500, -0.3, 0.3);
    headingWithAlt(cmd.dir, ac, fx - fz * k, fz + fx * k, p.altitude);
  }
  cmd.speed = ac.spec.cruiseSpeed;
  cmd.maxG = 1.5;
  cmd.turnGain = 1;
  const bombs = ac.bombCount;
  const stickHalf = (bombs * STICK_INTERVAL * ac.speed) / 2;
  brain.status = `${L('Bombardıman koşusu', 'Bomb run')}: ${Math.round(Math.max(along, 0))} m · ${L('yanal', 'cross')} ${Math.round(cross)} m`;
  if (along <= stickHalf && distAim < reach) {
    fl.bomb.released = true;
    fl.bomb.releaseTime = t;
    world.log(L(`${fl.name}: "Bombalar bırakılıyor!"`, `${fl.name}: "Bombs away!"`), ac.team, 'strike');
  }
}

/** Liderin gerisinde bu kadar (m, liderin yönünde) kalan kol uçağı liderin işaretini beklemez, kendi nişanıyla bırakır. */
const STRAGGLE = 600;

/**
 * Kol uçağının liderin gerisinde kaldığı mesafe (m) ve kendi bombasının nişan noktasına kalan yolu (m; seri yarısı dahil,
 * ≤ 0: bırakma noktasında ya da geçti).
 */
export function straggle(ac: Aircraft, world: World): { lag: number; toGo: number } | null {
  const fl = ac.flight;
  const lead = fl?.leader();
  const gt = fl?.plan.targetStructureId != null ? world.structureById(fl.plan.targetStructureId) : undefined;
  if (!fl || !lead || lead === ac || !gt) return null;
  const lx = lead.fwd.x;
  const lz = lead.fwd.z;
  const ll = dm.hypot2(lx, lz) || 1;
  const lag = ((lead.pos.x - ac.pos.x) * lx + (lead.pos.z - ac.pos.z) * lz) / ll;
  _aim.copy(gt.pos).add(fl.bomb.aimOffset);
  predictImpact(ac, gt.pos.y, _i);
  const fx = ac.fwd.x;
  const fz = ac.fwd.z;
  const fl2 = dm.hypot2(fx, fz) || 1;
  const along = ((_aim.x - _i.x) * fx + (_aim.z - _i.z) * fz) / fl2;
  return { lag, toGo: along - (ac.bombCount * STICK_INTERVAL * ac.speed) / 2 };
}

/**
 * Kol bırakınca her uçak serisini atar. Liderin gerisinde kalmış uçak (yüklü He 111 6 km'de kolun gerisine düşüyordu) liderle
 * aynı anda bırakırsa bombası kaldığı mesafe kadar kısa düşüyordu: 6 km'den 2,3 km (2026-12-01, tools/sim/yatay_kosu). O
 * uçak düz uçmayı sürdürür, kendi bırakma noktasına gelince (en geç 2 dk sonra) bırakır. Nişan hatası kolun ortak hatasıdır.
 */
export function stickDrop(ac: Aircraft, brain: Brain, world: World): void {
  const t = world.time;
  const fl = ac.flight;
  if (!fl || !fl.bomb.released || ac.bombCount <= 0) return;
  const st = straggle(ac, world);
  if (st && st.lag > STRAGGLE && st.toGo > 0 && t - fl.bomb.releaseTime < 120) return;
  if (t - brain.attack.lastBomb >= STICK_INTERVAL) {
    brain.releaseBomb = true;
    brain.attack.lastBomb = t;
  }
}
