// Ülke seçimi (erken erişim, 2026-12-08 kullanıcı isteği): oyuncu harekâtın başında bir ülke seçer. Başlangıç uçakları o
// ülkenindir; araştırma panosunda ve fabrikanın üretim listesinde yalnız o ülkenin uçakları görünür. Hava savunma ve radar ortak
// kalır; mühendislik 2026-12-10'dan beri ülkeye göre (nationTech.ts). Botlar şimdilik ülkesiz (karışık ağaç). Ülkesiz eski
// kayıtlar eskisi gibi bütün ağacı görür.
//
// Başlangıç filosu her ülkede 4 avcı + 2 saldırı uçağı (eski düzen: 4 Hurricane I + 2 Ju 87 B). Ülkenin en eski avcısı ve en
// eski iki kişilik saldırı uçağı; ülkenin ağacında böyle bir uçak yoksa (İngiltere'nin pike uçağı yok) en eski bombardıman.
// `research`: başlangıçta açık uçaklar (filodakiler ve ülke yolunun başındaki bombardıman: Almanya He 111, Japonya Ki-21).

import { SPECS } from './aircraft/specs';
import { TECH, type Research } from './tech';

export type NationId = 'uk' | 'us' | 'de' | 'su' | 'jp';

export interface NationDef {
  id: NationId;
  /** specs.ts `origin` (Türkçe; sim anahtarı, ekranda originName ile çevrilir). */
  origin: string;
  fighter: string;
  strike: string;
  research: string[];
}

export const NATIONS: readonly NationDef[] = [
  { id: 'uk', origin: 'Birleşik Krallık', fighter: 'hurricane1', strike: 'blenheim', research: ['hurricane1', 'blenheim'] },
  { id: 'us', origin: 'ABD', fighter: 'p40e', strike: 'sbd3', research: ['p40e', 'sbd3'] },
  { id: 'de', origin: 'Almanya', fighter: 'bf109e', strike: 'ju87b', research: ['bf109e', 'ju87b', 'he111'] },
  { id: 'su', origin: 'Sovyetler Birliği', fighter: 'i16', strike: 'il2', research: ['i16', 'il2'] },
  { id: 'jp', origin: 'Japonya', fighter: 'a6m2', strike: 'd3a1', research: ['a6m2', 'd3a1', 'ki21'] },
];

export function nationOf(id: string | undefined | null): NationDef | undefined {
  return id ? NATIONS.find((n) => n.id === id) : undefined;
}

/** Bu uçak tarafın ülkesinin mi (ülkesiz tarafta hep evet). */
export function inNation(nation: NationId | undefined, specId: string): boolean {
  const n = nationOf(nation);
  return !n || SPECS[specId]?.origin === n.origin;
}

/** Ülkenin araştırma ağacındaki uçak sayısı (sonraki aşama uçakları hariç). */
export function nationTreeSize(n: NationDef): number {
  return TECH.filter((t) => t.kind === 'aircraft' && !t.future && t.specId && SPECS[t.specId]?.origin === n.origin).length;
}

/**
 * Araştırmayı ülkeye göre başlat: başka ülkelerin başlangıç uçakları (Hurricane I, Bf 109 E, Ju 87 B, He 111) kapanır, ülkenin
 * başlangıç uçakları açılır. Kayıt yüklenirken de çağrılır (Research kurulurken bütün başlangıç uçaklarını açar).
 */
export function applyNation(r: Research, n: NationDef): void {
  for (const t of TECH) {
    if (t.kind === 'aircraft' && t.starting && t.specId && SPECS[t.specId]?.origin !== n.origin) r.done.delete(t.id);
  }
  for (const id of n.research) r.done.add(`ac_${id}`);
  r.setNation(n.id);
}
