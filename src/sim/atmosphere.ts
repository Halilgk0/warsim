// Standart atmosfer (ISA). Yoğunluk irtifayla düşer: kaldırma, sürükleme, motor gücü ve jet itkisi buna bağlıdır.
// Ses hızı sıcaklıkla düşer: aynı gerçek hız yüksekte daha büyük Mach sayısı demektir.
import * as dm from './dmath';

export const RHO0 = 1.225;
const T0 = 288.15;
const LAPSE = 0.0065;
const TROPO = 11000;
const T_TROPO = T0 - LAPSE * TROPO;
const LOG_SIGMA_TROPO = 4.2559 * dm.log(T_TROPO / T0);

/** Sıcaklık (K). */
export function temperature(h: number): number {
  return h < TROPO ? T0 - LAPSE * Math.max(h, -500) : T_TROPO;
}

function logSigmaOf(h: number): number {
  if (h < TROPO) return 4.2559 * dm.log(1 - (LAPSE * Math.max(h, -500)) / T0);
  return LOG_SIGMA_TROPO - (h - TROPO) / 6341.6;
}

// Yoğunluk tablosu (2026-12-20): ln σ ve σ, −500 … 20.000 m arasında 4 m aralıklı düğümlerde bir kez hesaplanır, arası
// doğrusal (bağıl fark < 5e-8). Her adımda her uçak için bir log ve bir exp ediliyordu: irtifa her adımda yeni, önbellek
// tutmuyordu. Düğümler dm ile, ara değer yalnız toplama ve çarpmayla: her motorda aynı. Tablonun dışında formül.
const TAB_BASE = -500;
const TAB_STEP = 4;
const TAB_INV = 1 / TAB_STEP;
const TAB_N = (20000 - TAB_BASE) / TAB_STEP + 1;
const TAB_TOP = TAB_BASE + (TAB_N - 1) * TAB_STEP;
const LOG_TAB = new Float64Array(TAB_N);
const SIGMA_TAB = new Float64Array(TAB_N);
for (let i = 0; i < TAB_N; i++) {
  const l = logSigmaOf(TAB_BASE + i * TAB_STEP);
  LOG_TAB[i] = l;
  SIGMA_TAB[i] = dm.exp(l);
}

/**
 * ln(ρ/ρ0). Üslü hesaplar (yoğunluk, motorların irtifa düşüşü) exp(üs · ln σ) ile yapılır: belirlenimci dm.pow
 * simülasyonun en sık çağrılan işleviydi ve exp + log'dan ~3 kat yavaş.
 */
export function logSigma(h: number): number {
  if (h > TAB_BASE && h < TAB_TOP) {
    const u = (h - TAB_BASE) * TAB_INV;
    const i = u | 0;
    const a = LOG_TAB[i];
    return a + (LOG_TAB[i + 1] - a) * (u - i);
  }
  return logSigmaOf(h);
}

/** Yoğunluk oranı ρ/ρ0. */
export function sigma(h: number): number {
  if (h > TAB_BASE && h < TAB_TOP) {
    const u = (h - TAB_BASE) * TAB_INV;
    const i = u | 0;
    const a = SIGMA_TAB[i];
    return a + (SIGMA_TAB[i + 1] - a) * (u - i);
  }
  return dm.exp(logSigmaOf(h));
}

/** Ses hızı (m/s). */
export function soundSpeed(h: number): number {
  return 20.05 * Math.sqrt(temperature(h));
}

/** Gösterge (eşdeğer) hava hızı: aerodinamik kuvvetler bununla ölçeklenir. */
export function ias(tas: number, h: number): number {
  return tas * Math.sqrt(sigma(h));
}

export function mach(tas: number, h: number): number {
  return tas / soundSpeed(h);
}
