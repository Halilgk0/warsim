// Taksi (2026-12-31, kullanıcı isteği): aciliyeti olmayan görevde uçak pist başında belirmez. Apronun park yerinde motorunu çalıştırır,
// taksi yolundan ve pist başının ötesindeki çevre yolundan gelir, sırası gelince piste girip kalkar. Önleme ve alarm kolu eskisi gibi
// pist başından kalkar (Airbase.update).
//
// Yol üssün çizimine göredir (render/structures.ts airfieldGrounds, APRON_BAYS): orada yol ya da park yeri değişirse burası da değişir.
// Koordinatlar: a = üssün ortasından kalkış başına doğru, pist boyunca (m); v = pist ekseninden apron yanına doğru (m). Yol iki
// düzlükle değil, uçağın yerini ve yönünü alınan yoldan (s) veren tek işlevle tanımlı: gövde yolun üstündeki iki noktaya (burun ve ana
// tekerler) oturur, bu yüzden dönüşe yumuşak girer. Durum düz sayılar: canlı kopyaya (mp/liveSnap.ts) olduğu gibi girer.

import { clamp, mulberry32 } from '../../core/math';
import type { AircraftSpec } from '../aircraft/specs';
import * as dm from '../dmath';

/** Paralel taksi yolunun ekseni (v) ve pist başının ötesindeki çevre yolunun ekseni (a), m. */
export const TAXI_V = 150;
export const CROSS_A = 1170;
/** Apron park yerleri: burun çizgisi (v), sıra arası, sütun arası ve sütun sayısı. Yer numarası: sıra × 8 + sütun. */
export const BAY_NOSE = 204;
export const BAY_ROW = 62;
export const BAY_STEP = 80;
export const BAY_COLS = 8;
/** Sütunun pist boyunca yeri (u, m). */
export const bayU = (col: number): number => (col - (BAY_COLS - 1) / 2) * BAY_STEP;

/** Emirden kalkış koşusuna süre (sn; ilk uçak, ölçülen 94–110): bot nöbeti ve planlayıcının süreleri için. */
export const TAXI_TIME = 95;
/** Pist kenarından bu kadar uzakta (v, m) izin beklenir. */
const HOLD_V = 64;
/** Hızlar (m/s): park yerinden çıkış, uzun taksi yolu, çevre yolu, piste giriş ve üç dönüş. */
const PACE_BAY = 6;
const PACE_LONG = 16;
const PACE_CROSS = 10;
const PACE_LINE = 8;
const PACE_TURN = [5.5, 5.5, 6.5];
/** Pilotun yavaşlaması (m/s²). */
const BRAKE = 1.1;
const HALF_PI = Math.PI / 2;

export interface TaxiRun {
  /** Uçağın kimliği ve park yeri. */
  id: number;
  bay: number;
  /** Kalkış yönü (Airbase.departureSign; taksi başlarken). */
  sign: 1 | -1;
  /** Park yerindeki başlangıç noktası ve pistteki şerit (v). */
  a0: number;
  v0: number;
  lane: number;
  /** Dönüş yarıçapları: taksi yoluna, çevre yoluna, piste. */
  r1: number;
  r2: number;
  r3: number;
  /** Dönüşlerin başı ve sonu (yolun başından, m). */
  at: number[];
  /** Yolun boyu; kalan yol bu kadarken izin beklenir. */
  len: number;
  hold: number;
  /** Alınan yol (m) ve hız (m/s); gövdenin dönüş hızı (rad/sn; dümen için). */
  s: number;
  v: number;
  yaw: number;
  /** Önündeki uçağa payı (merkezden; iki uçağınki toplanır). */
  size: number;
  /** Burun tekeriyle ana tekerler arası (yönü verir). */
  chord: number;
  /** Harekete hazır olduğu an ve pilotun hız huyu. */
  startAt: number;
  k: number;
  /** Piste girme izni aldı. */
  cleared: boolean;
}

export function newTaxiRun(spec: AircraftSpec, id: number, bay: number, sign: 1 | -1, lane: number, now: number): TaxiRun {
  const rnd = mulberry32((id * 2654435761 + 9176) >>> 0);
  const wide = spec.span > 24;
  const r1 = wide ? 28 : 22;
  const r2 = wide ? 22 : 20;
  const r3 = wide ? 28 : 24;
  const a0 = -sign * bayU(bay % BAY_COLS);
  const v0 = BAY_NOSE + (bay >= BAY_COLS ? BAY_ROW : 0) + spec.length / 2;
  const chord = clamp(spec.length * 0.7, 7, 18);
  const at: number[] = [];
  let d = 0;
  for (const part of [v0 - TAXI_V - r1, r1 * HALF_PI, CROSS_A - r2 - a0 - r1, r2 * HALF_PI, TAXI_V - r2 - lane - r3, r3 * HALF_PI]) at.push((d += part));
  // Dönüş bitince gövde pist yönüne tam oturana dek düz gider
  const len = d + chord / 2 + 2;
  return {
    id, bay, sign, a0, v0, lane, r1, r2, r3, at, len, hold: len - at[4] + (HOLD_V - lane - r3), s: 0, v: 0, yaw: 0,
    size: Math.max(15, spec.length / 2 + spec.span * 0.2 + 4), chord, startAt: now + 2 + rnd() * 4, k: (wide ? 0.88 : 0.94) + rnd() * 0.12, cleared: false,
  };
}

interface Spot {
  a: number;
  v: number;
}

/** Yolun s metresindeki yeri (başından önce ve sonundan sonra düz uzar). */
function spotAt(r: TaxiRun, s: number, out: Spot): Spot {
  const [e1, e2, e3, e4, e5, e6] = r.at;
  if (s <= e1) {
    out.a = r.a0;
    out.v = r.v0 - s;
  } else if (s <= e2) {
    const t = (s - e1) / r.r1;
    out.a = r.a0 + r.r1 * (1 - dm.cos(t));
    out.v = TAXI_V + r.r1 * (1 - dm.sin(t));
  } else if (s <= e3) {
    out.a = r.a0 + r.r1 + (s - e2);
    out.v = TAXI_V;
  } else if (s <= e4) {
    const t = (s - e3) / r.r2;
    out.a = CROSS_A - r.r2 * (1 - dm.sin(t));
    out.v = TAXI_V - r.r2 * (1 - dm.cos(t));
  } else if (s <= e5) {
    out.a = CROSS_A;
    out.v = TAXI_V - r.r2 - (s - e4);
  } else if (s <= e6) {
    const t = (s - e5) / r.r3;
    out.a = CROSS_A - r.r3 * (1 - dm.cos(t));
    out.v = r.lane + r.r3 * (1 - dm.sin(t));
  } else {
    out.a = CROSS_A - r.r3 - (s - e6);
    out.v = r.lane;
  }
  return out;
}

const _f: Spot = { a: 0, v: 0 };
const _b: Spot = { a: 0, v: 0 };

/** Uçağın yeri (a, v) ve gövdesinin yönü (da, dv birim değil): burun ve ana teker noktalarının ortası ve doğrultusu. */
export function taxiPose(r: TaxiRun, out: { a: number; v: number; da: number; dv: number }): void {
  spotAt(r, r.s + r.chord / 2, _f);
  spotAt(r, r.s - r.chord / 2, _b);
  out.a = (_f.a + _b.a) / 2;
  out.v = (_f.v + _b.v) / 2;
  out.da = _f.a - _b.a;
  out.dv = _f.v - _b.v;
}

/** d metre sonra v hızına inmek için şimdi en çok bu hız. */
const slowTo = (v: number, d: number): number => Math.sqrt(v * v + 2 * BRAKE * Math.max(d, 0));
/** d metre sonra durmak için şimdi en çok bu hız. */
const stopIn = (d: number): number => (d <= 0.3 ? 0 : slowTo(0, d - 0.3));

/** Yolun bu yerindeki olağan hız (dönüşe yavaşlayarak girer). */
function paceAt(r: TaxiRun): number {
  const [e1, e2, e3, e4, e5, e6] = r.at;
  const s = r.s;
  if (s < e1) return Math.min(PACE_BAY, slowTo(PACE_TURN[0], e1 - s));
  if (s < e2) return PACE_TURN[0];
  if (s < e3) return Math.min(PACE_LONG, slowTo(PACE_TURN[1], e3 - s));
  if (s < e4) return PACE_TURN[1];
  if (s < e5) return Math.min(PACE_CROSS, slowTo(PACE_TURN[2], e5 - s));
  return s < e6 ? PACE_TURN[2] : PACE_LINE;
}

/** Kalan yol (m). */
export const toGo = (r: TaxiRun): number => r.len - r.s;
/** Çevre yoluna kalan yol (m; geçince eksi): bütün uçaklarda ortak nokta. Yolun sonu şeride göre 22 m değişir, sıradaki pay onunla ölçülmez. */
const toCross = (r: TaxiRun): number => r.at[3] - r.s;

/**
 * Sıradaki (line[i]) uçağın istenen hızı: yolun hızı, izin yoksa bekleme noktasında durma, sırada önünde olanlara yaklaşmama. Önündeki
 * uçağın kalan yolu daha uzunsa (henüz önünden geçmedi) uçak park yerinde bekler: bu yüzden hepsine bakılır, yalnız hemen öndekine
 * bakan uçak uzak yerden gelenin üstüne çıkıyordu. held: pist başında, kalkışa daha başlanamaz.
 */
export function taxiSpeed(line: readonly TaxiRun[], i: number, now: number, held: boolean): number {
  const r = line[i];
  if (now < r.startAt) return 0;
  let v = paceAt(r) * r.k;
  const left = toGo(r);
  if (!r.cleared) v = Math.min(v, stopIn(left - r.hold));
  else if (held) v = Math.min(v, stopIn(left));
  for (let j = i - 1; j >= 0 && v > 0; j--) {
    const lead = line[j];
    const gap = toCross(r) - toCross(lead) - r.size - lead.size;
    v = Math.min(v, gap > 0 ? slowTo(lead.v, gap) : lead.v * Math.max(0, 1 + gap / 12));
  }
  return v;
}

/** Uçağın kuyruğu park yerinden ve apronun ön sırasından çıktı mı (yeri boşalır, arkasındaki sıra geçebilir). */
export const offApron = (r: TaxiRun): boolean => r.s > r.at[1] + r.chord;
