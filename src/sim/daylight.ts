// Gün döngüsü: dünya zamanından günün saati ve güneşin yeri. Simülasyon (Noel Babanın gecesi, santa.ts) ve çizim (gök,
// ışık; render/atmosphere.ts bunları dışa aktarır) aynı hesabı kullanır. Simülasyon her zaman varsayılan gün döngüsüyle
// hesaplar (ayarlardaki "hep gündüz" ve kayıt kipinin saat kaydırması yalnız görüntüyü değiştirir): gece her cihazda aynı an.

import * as dm from './dmath';

/** Oyun zamanında bir gün (s): 48 dakika. Hız çarpanı ve duraklatma güneşi de etkiler. */
export const DAY_LENGTH = 48 * 60;
/** Yeni oyun (dünya zamanı 0) bu saatte başlar. */
export const DAY_START = 8;
/** "Hep gündüz" ayarında saat. */
export const FIXED_HOUR = 11;
const DEG = Math.PI / 180;
/**
 * Haritaların enlemi ve mevsimi: güney yarımkürede yaz ortası. Öğle güneşi kuzeyde, yani strateji görünümünde ışık
 * ekranın üstünden gelir (kuzey yarımkürede alttan gelirdi: kabartma ters okunur, tepeler çukur gibi görünür).
 * Gün doğumu ~05:00, batımı ~19:00; öğle yüksekliği 68°.
 */
const LAT = -40 * DEG;
const DECL = -18 * DEG;

/** Dünya zamanından günün saati (0–24). shift: saat kaydırma (kayıt kipi). */
export function dayHour(time: number, shift = 0): number {
  const h = (DAY_START + shift + (time / DAY_LENGTH) * 24) % 24;
  return h < 0 ? h + 24 : h;
}

/** Sandbox saati (2026-12-14): başlangıç saati ve akış hızı (1 normal, 0,25 dört kat yavaş, 0 durur). */
export interface WorldClock { start: number; rate: number }

/**
 * Dünyanın günün saati: sandbox saati verilmişse o (gün döngüsü ayarından bağımsız), yoksa ayar açıkken dayHour, kapalıyken
 * hep gündüz (FIXED_HOUR).
 */
export function worldHour(time: number, clock: WorldClock | undefined, cycle: boolean, shift = 0): number {
  if (!clock) return cycle ? dayHour(time, shift) : FIXED_HOUR;
  const h = (clock.start + shift + ((time * clock.rate) / DAY_LENGTH) * 24) % 24;
  return h < 0 ? h + 24 : h;
}

/** Güneşin yüksekliği ve pusulası (derece; pusula kuzeyden saat yönünde) günün saatine göre. */
export function sunAt(hour: number): { elevation: number; azimuth: number } {
  const H = (hour - 12) * 15 * DEG;
  const e = dm.asin(dm.sin(LAT) * dm.sin(DECL) + dm.cos(LAT) * dm.cos(DECL) * dm.cos(H));
  const az = dm.atan2(-dm.sin(H) * dm.cos(DECL), dm.sin(DECL) * dm.cos(LAT) - dm.cos(DECL) * dm.sin(LAT) * dm.cos(H));
  return { elevation: e / DEG, azimuth: (az / DEG + 360) % 360 };
}

/** Simülasyonun gecesi (güneş ufkun 6° altında): varsayılan gün döngüsüyle, sandbox saati varsa onunla. */
export function simNight(time: number, clock: WorldClock | undefined): boolean {
  return sunAt(worldHour(time, clock, true)).elevation < -6;
}
