// Başlangıç dönemi (basic sandbox mode, erken erişim; 2026-12-15 kullanıcı isteği: "hazır maçlara istenilen dönemden başlama
// eklenebilir"). Maç dört dönemden birinden başlar; dönem bütün taraflar için aynıdır:
//  1 erken pervaneli: oyunun her zamanki başlangıcı (hiçbir şey değişmez),
//  2 gelişmiş pervaneli: önceki dönemin bütün mühendislik, hava savunma ve radar işleri ile ilk iki basamağın uçakları açık,
//  3 ilk jetler: pervaneli dönemlerin bütün işleri ve uçakları açık,
//  4 her şey açık: ülkenin ağacında araştırılacak bir şey kalmaz.
// Filo her dönemde 4 avcı + 2 saldırı uçağı; filonun uçakları önkoşullarıyla birlikte açılır. İlk jetler döneminde avcıların ikisi
// jet, ikisi iyi pervaneli (gerçekte de ilk jetler azdı): tek tip jet filosunda dalaş çok dengesizdi, F-80C hep kazanıyor, Kikka hep
// kaybediyordu. Uçaklar pahalandıkça başlangıç parası ve maden sayısı da artar (ERA_START): 35.000 kr ile bir jet filosu ayakta
// kalmıyor. Dönem yalnız başlangıcı değiştirir, harekât içinde başka kural yoktur; kayıtta araştırmanın kendisi durur, ayrıca dönem
// saklanmaz.

import { L } from '../i18n';
import { SPECS } from './aircraft/specs';
import { START_MONEY } from './economy';
import { applyNation, inNation, nationOf, type NationId } from './nations';
import { Research, SLOT_ORDER, TECH, TECH_BY_ID, requiresOf, techVisible, type Slot } from './tech';

export type StartEra = 1 | 2 | 3 | 4;
export const START_ERAS: readonly StartEra[] = [1, 2, 3, 4];

/** Dönemin adı (araştırma panosundaki çağ adlarıyla aynı). */
export const eraName = (e: StartEra): string => (e === 1 ? L('Erken pervaneli', 'Early piston') : e === 2 ? L('Gelişmiş pervaneli', 'Late piston')
  : e === 3 ? L('İlk jetler', 'First jets') : L('Her şey açık', 'Everything open'));

export interface EraFleet {
  /** Avcı: dört uçak, `wing` varsa iki. */
  fighter: string;
  /** İkinci avcı çifti (ilk jetler dönemi: jetlerin yanında pervaneli avcı). */
  wing?: string;
  /** İki saldırı uçağı. */
  strike: string;
}

/** Filonun uçakları sırayla: tip ve adet. */
export const fleetPlanes = (f: EraFleet): [string, number][] => (f.wing ? [[f.fighter, 2], [f.wing, 2], [f.strike, 2]] : [[f.fighter, 4], [f.strike, 2]]);

/** "4 Hurricane I, 2 Blenheim IV" (adet ve ad bölünmez boşlukla: satır yalnız iki uçağın arasından kırılır). */
export const fleetText = (f: EraFleet, sep = ', '): string => fleetPlanes(f).map(([id, n]) => `${n} ${SPECS[id].abbr}`.replace(/ /g, '\u00a0')).join(sep);

/**
 * Ülkelerin dönem filoları (1. dönem nations.ts'te). Dönemin ilk yıllarının uçakları: daha iyileri araştırmaya kalır. Aynı dönemin
 * avcıları birbirine denk seçildi (tools/sim/sandbox_donem).
 */
const FLEETS: Record<NationId, Record<2 | 3 | 4, EraFleet>> = {
  uk: { 2: { fighter: 'spitfire9', strike: 'mosquito' }, 3: { fighter: 'meteor3', wing: 'spitfire14', strike: 'mosquito' }, 4: { fighter: 'meteor8', strike: 'canberra' } },
  us: { 2: { fighter: 'f6f5', strike: 'a20g' }, 3: { fighter: 'f80c', wing: 'p51d', strike: 'ad4' }, 4: { fighter: 'f86f', strike: 'b57b' } },
  de: { 2: { fighter: 'fw190a5', strike: 'ju87d' }, 3: { fighter: 'me262', wing: 'fw190d9', strike: 'ar234' }, 4: { fighter: 'mig15ddr', strike: 'ar234c3' } },
  su: { 2: { fighter: 'la5fn', strike: 'il2m3' }, 3: { fighter: 'mig9', wing: 'la7', strike: 'il10' }, 4: { fighter: 'mig15', strike: 'il28' } },
  jp: { 2: { fighter: 'ki84', strike: 'd4y3' }, 3: { fighter: 'kikka', wing: 'n1k2', strike: 'ki102' }, 4: { fighter: 'f86f40', strike: 'ki102' } },
};

/** Ülkesiz (karışık ağaçlı) tarafın filoları: oyuncu ve çift sıradaki botlar ilkini, tek sıradakiler ikincisini alır (yalnız ortak ağacın uçakları). */
const MIXED: Record<2 | 3 | 4, [EraFleet, EraFleet]> = {
  2: [{ fighter: 'spitfire9', strike: 'mosquito' }, { fighter: 'fw190a5', strike: 'ju87d' }],
  3: [{ fighter: 'meteor3', wing: 'p51d', strike: 'ar234' }, { fighter: 'me262', wing: 'la7', strike: 'ar234' }],
  4: [{ fighter: 'f86f', strike: 'canberra' }, { fighter: 'mig15', strike: 'il28' }],
};

/** Dönemin olağan başlangıç parası (oyuncunun varsayılanı ve botların parası) ve bedava maden sayısı. */
export const ERA_START: Record<StartEra, { money: number; mines: number }> = {
  1: { money: START_MONEY, mines: 1 },
  2: { money: 75000, mines: 2 },
  3: { money: 100000, mines: 3 },
  4: { money: 150000, mines: 3 },
};

/** Tarafın dönem filosu; 1. dönemde harekâtın olağan filosu. */
export function eraFleet(era: StartEra, nation: NationId | undefined, team: number): EraFleet {
  const n = nationOf(nation);
  if (era === 1) return n ? { fighter: n.fighter, strike: n.strike } : { fighter: team % 2 ? 'bf109e' : 'hurricane1', strike: 'ju87b' };
  return n ? FLEETS[n.id][era] : MIXED[era][team % 2];
}

/** Düğümü bütün önkoşullarıyla aç (başka ülkenin uçağı, gizli ve sonraki aşama düğümleri hariç). */
function open(r: Research, id: string, nation: NationId | undefined): void {
  const t = TECH_BY_ID[id];
  if (!t || t.future || r.done.has(id) || !techVisible(t, nation) || (t.specId && !inNation(nation, t.specId))) return;
  r.done.add(id);
  for (const q of requiresOf(t, nation)) open(r, q, nation);
}

/**
 * Tarafın araştırmasını döneme getir (ülke `applyNation` ile verilmiş olmalı). Botta Me 262 A-1a/U4 açılmaz: bot avcıları hıza göre
 * üretir, tek 50 mm toplu bombardıman avcısını her işe gönderirdi (commander.ts ülke ağacında da yok).
 */
export function openEra(r: Research, era: StartEra, fleet: EraFleet, ai: boolean): void {
  if (era === 1) return;
  const rank = era === 2 ? 2 : era === 3 ? 4 : 6;
  for (const t of TECH) {
    if (ai && t.id === 'ac_me262u4') continue;
    if (t.kind === 'aircraft' ? (t.rank ?? 1) <= rank : t.era < era) open(r, t.id, r.nation);
  }
  for (const [id] of fleetPlanes(fleet)) open(r, `ac_${id}`, r.nation);
  r.version++;
}

const finished = new WeakMap<Research, { version: number; nation?: NationId; done: Record<Slot, boolean> }>();

/** Hatta araştırılacak iş kalmadı mı ("her şey açık" başlangıcında baştan; ekranda "boşta" yerine söylenir). */
export function lineDone(r: Research, slot: Slot): boolean {
  let c = finished.get(r);
  if (!c || c.version !== r.version || c.nation !== r.nation) {
    const done = Object.fromEntries(SLOT_ORDER.map((k) => [k, true])) as Record<Slot, boolean>;
    for (const t of TECH) if (!t.future && !r.done.has(t.id) && techVisible(t, r.nation) && !(t.specId && !inNation(r.nation, t.specId))) done[r.slotOf(t)] = false;
    c = { version: r.version, nation: r.nation, done };
    finished.set(r, c);
  }
  return c.done[slot];
}

const opened = new Map<string, { open: number; all: number }>();

/** Ülkenin ağacında dönem başında açık olan ve toplam uçak sayısı (pencerede dönem seçilirken gösterilir). */
export function eraAircraft(era: StartEra, nation: NationId): { open: number; all: number } {
  const key = `${era}-${nation}`;
  let v = opened.get(key);
  if (!v) {
    const r = new Research();
    applyNation(r, nationOf(nation)!);
    openEra(r, era, eraFleet(era, nation, 0), false);
    const tree = TECH.filter((t) => t.kind === 'aircraft' && !t.future && t.specId && inNation(nation, t.specId));
    v = { open: tree.filter((t) => r.done.has(t.id)).length, all: tree.length };
    opened.set(key, v);
  }
  return v;
}
