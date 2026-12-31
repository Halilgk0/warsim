// Türetilen uçak başarımı (specs.ts derive): azami hız, tırmanma ve dönüş hesapları her açılışta yeniden yapılınca zayıf telefonda
// saniyeyi aşıyordu (2026-12-31). Derlemede bir kez hesaplanıp bu dosyanın yerine konur (tools/turetim/vite.ts); geliştirmede ve
// başsız simülasyonda tablo boştur, specs.ts kendisi hesaplar. Sayılar iki yolda bit bit aynıdır (JSON çift duyarlığı korur).

import type { AircraftSpec } from './specs';

/** Uçak kimliği → packDerived'in sırasıyla sayılar. */
export const DERIVED: Record<string, readonly number[]> = {};

const KEYS = [
  'cd0', 'cdWave', 'vMax', 'vMaxAlt', 'vMaxSL', 'vStall', 'climbRate', 'ceiling', 'thrust', 'nSustain', 'turnSpeed', 'turnTime',
  'cruiseAlt', 'cruiseThrottle', 'cruiseSpeed', 'cruiseFlow', 'fuelMinutes', 'vDive',
] as const satisfies readonly (keyof AircraftSpec)[];

/** Türetilen değerler tek dizide (irtifa eğrileri dışında: onlar gerekince hesaplanır, specs.ts perfCurve). */
export function packDerived(s: AircraftSpec): number[] {
  return KEYS.map((k) => s[k]);
}

/** Tablodaki değerleri uçağa yaz. */
export function unpackDerived(s: AircraftSpec, row: readonly number[]): void {
  KEYS.forEach((k, i) => (s[k] = row[i]));
}
