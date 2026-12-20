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

/**
 * ln(ρ/ρ0). Üslü hesaplar (yoğunluk, motorların irtifa düşüşü) exp(üs · ln σ) ile yapılır: belirlenimci dm.pow
 * simülasyonun en sık çağrılan işleviydi ve exp + log'dan ~3 kat yavaş.
 */
export function logSigma(h: number): number {
  if (h < TROPO) return 4.2559 * dm.log(1 - (LAPSE * Math.max(h, -500)) / T0);
  return LOG_SIGMA_TROPO - (h - TROPO) / 6341.6;
}

// Son değerler: bir adımda aynı uçağın irtifasıyla art arda çağrılıyor (çağrıların ~%85'i). Saf işlevin önbelleği:
// sonucu değiştirmez, dünyalar arasında paylaşılsa da determinizmi bozmaz.
const SIGMA_N = 8;
const sigmaH = new Float64Array(SIGMA_N).fill(NaN);
const sigmaV = new Float64Array(SIGMA_N);
let sigmaAt = 0;

/** Yoğunluk oranı ρ/ρ0. */
export function sigma(h: number): number {
  for (let i = 0; i < SIGMA_N; i++) if (sigmaH[i] === h) return sigmaV[i];
  const v = dm.exp(logSigma(h));
  sigmaH[sigmaAt] = h;
  sigmaV[sigmaAt] = v;
  sigmaAt = (sigmaAt + 1) & (SIGMA_N - 1);
  return v;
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
