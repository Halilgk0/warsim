// Türetilen uçak başarımı (specs.ts derive): azami hız, tırmanma ve dönüş hesapları her açılışta yeniden yapılınca zayıf telefonda
// saniyeyi aşıyordu (2026-12-31). Derlemede bir kez hesaplanıp bu dosyanın yerine konur (tools/turetim/vite.ts); geliştirmede ve
// başsız simülasyonda tablo boştur, specs.ts kendisi hesaplar. Sayılar iki yolda bit bit aynıdır (JSON çift duyarlığı korur).

import type { AircraftSpec } from './specs';

/** Uçak kimliği → packDerived'in sırasıyla sayılar. */
export const DERIVED: Record<string, readonly number[]> = {};

const KEYS = [
  'cd0', 'vMax', 'vMaxAlt', 'vMaxSL', 'vStall', 'climbRate', 'ceiling', 'thrust', 'nSustain', 'turnSpeed', 'turnTime',
  'cruiseAlt', 'cruiseThrottle', 'cruiseSpeed', 'cruiseFlow', 'fuelMinutes', 'vDive',
] as const satisfies readonly (keyof AircraftSpec)[];

/** Türetilen değerler tek dizide: tek sayılar, sonra 500 m arayla azami hız ve tırmanma. */
export function packDerived(s: AircraftSpec): number[] {
  return [...KEYS.map((k) => s[k]), ...s.perf.vmax, ...s.perf.climb];
}

/** Tablodaki değerleri uçağa yaz. */
export function unpackDerived(s: AircraftSpec, row: readonly number[]): void {
  KEYS.forEach((k, i) => (s[k] = row[i]));
  const n = (row.length - KEYS.length) / 2;
  s.perf.alt = Array.from({ length: n }, (_, i) => i * 500);
  s.perf.vmax = row.slice(KEYS.length, KEYS.length + n);
  s.perf.climb = row.slice(KEYS.length + n);
}
