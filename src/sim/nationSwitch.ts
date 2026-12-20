// Eski (ülkesiz) harekâtın ülkeye geçişi (2026-12-10, kullanıcı kararı). Ağaç ayrımından önce başlamış harekât ortak ağaçla
// sürer; kayıt açılınca oyuncuya bir kez sorulur (ui/nationSwitch.ts): beş ülkeden biri ya da "Karışık devam et". Ülke seçilince
// oyuncu ve botlar birlikte çevrilir; botlar oyuncudan ve birbirinden farklı rastgele ülke alır (nations.ts `botNations`).
//
// Araştırma karşılığı: sınıf (avcı: hafif, enerji, ağır; saldırı: taarruz, pike; bombardıman) ve pervaneli/jet ayrı sayılır.
// Ortak ağaçta o sınıfta ulaşılan en ileri basamak (`rank`), seçilen ülkenin o sınıftaki uçaklarını o basamağa dek açar. Ülkenin
// başlangıç uçakları hep açık. Mühendislik ve hava savunma araştırmaları olduğu gibi kalır (ülkede gizlenen düğüm işe yaramaz).
//
// Yabancı uçaklar: hangardakiler uçar, onarılır, satılır; araştırmaları düşer, yenisi üretilmez. Fabrika bandındakiler biter
// (tekrarlı üretim durur: world.orderBlock). Süren yabancı uçak araştırması ödenen parasının tamamı geri verilerek iptal edilir.

import { SPECS, originName } from './aircraft/specs';
import { TECH, TECH_BY_ID, type TechNode } from './tech';
import { NATIONS, applyNation, botNations, inNation, nationOf, type NationDef, type NationId } from './nations';
import type { World } from './world';
import { L } from '../i18n';

type ClassKey = `${'f' | 'a' | 'b'}${'p' | 'j'}`;

function classKey(t: TechNode): ClassKey | null {
  const sp = t.specId ? SPECS[t.specId] : undefined;
  if (t.kind !== 'aircraft' || !sp) return null;
  const c = t.line === 'hafif' || t.line === 'enerji' || t.line === 'agir' ? 'f' : t.line === 'bombardiman' ? 'b' : 'a';
  return `${c}${sp.generation.startsWith('J') ? 'j' : 'p'}`;
}

/** Ortak ağaçta sınıf × (pervaneli/jet) başına araştırılmış en ileri basamak. */
function reachedRanks(done: ReadonlySet<string>): Partial<Record<ClassKey, number>> {
  const out: Partial<Record<ClassKey, number>> = {};
  for (const id of done) {
    const t = TECH_BY_ID[id];
    const k = t && classKey(t);
    if (k) out[k] = Math.max(out[k] ?? 0, t.rank ?? 0);
  }
  return out;
}

/** Ülkenin araştırma ağacındaki uçak düğümleri. */
function nationPlanes(n: NationDef): TechNode[] {
  return TECH.filter((t) => t.kind === 'aircraft' && !t.future && !!t.specId && SPECS[t.specId]?.playable && SPECS[t.specId].origin === n.origin);
}

/** Bu araştırmayla ülkeye geçilince araştırılmış sayılacak uçak düğümleri (başlangıç uçakları dahil). */
export function equivalentPlanes(done: ReadonlySet<string>, n: NationDef): string[] {
  const reach = reachedRanks(done);
  const start = new Set(n.research.map((id) => `ac_${id}`));
  return nationPlanes(n).filter((t) => start.has(t.id) || (t.rank ?? 0) <= (reach[classKey(t)!] ?? 0)).map((t) => t.id);
}

/** Tarafın filosu (hangarların envanteri havadakileri de içerir): uçak türü başına adet. */
function fleetOf(w: World, team: number): Map<string, number> {
  const m = new Map<string, number>();
  for (const b of w.airbasesOf(team)) for (const af of b.inventory) m.set(af.specId, (m.get(af.specId) ?? 0) + 1);
  return m;
}

export interface SwitchPreview {
  nation: NationId;
  /** Araştırılmış sayılacak uçaklar / ülkenin ağacındaki uçaklar. */
  planes: number;
  tree: number;
  /** Filoda yabancı kalacak uçak / filo. */
  foreign: number;
  fleet: number;
}

/** Oyuncu tarafı için beş ülkenin özeti (pencere kartları) ve önerilen ülke: filosunda kendi uçağı en çok olan, eşitse daha çok açılan. */
export function switchPreviews(w: World, team: number): { list: SwitchPreview[]; best: NationId } {
  const done = w.teams[team].research.done;
  const fleet = fleetOf(w, team);
  const total = [...fleet.values()].reduce((s, v) => s + v, 0);
  const list = NATIONS.map((n) => {
    const own = [...fleet].filter(([id]) => SPECS[id]?.origin === n.origin).reduce((s, [, v]) => s + v, 0);
    return { nation: n.id, planes: equivalentPlanes(done, n).length, tree: nationPlanes(n).length, foreign: total - own, fleet: total };
  });
  const best = [...list].sort((a, b) => a.foreign - b.foreign || b.planes - a.planes)[0].nation;
  return { list, best };
}

/** Tek tarafı ülkeye çevir. Döner: araştırılmış sayılan uçak sayısı ve iade edilen para. */
function switchTeam(w: World, team: number, n: NationDef): { planes: number; refund: number } {
  const t = w.teams[team];
  const r = t.research;
  const grant = equivalentPlanes(r.done, n);
  const keep = new Set(grant);
  let refund = 0;
  // Süren yabancı (ya da şimdi bedava açılan) uçak araştırması: ödenen paranın tamamı döner
  for (const sl of Object.values(r.slots)) {
    const cur = sl.current;
    const node = cur ? TECH_BY_ID[cur.id] : undefined;
    if (cur && node?.kind === 'aircraft' && (!inNation(n.id, node.specId!) || keep.has(node.id))) {
      if (cur.paid > 0) refund += cur.paid;
      sl.current = null;
    }
    const q = sl.queue.filter((id) => TECH_BY_ID[id]?.kind !== 'aircraft' || (inNation(n.id, TECH_BY_ID[id].specId!) && !keep.has(id)));
    sl.queue.splice(0, sl.queue.length, ...q);
  }
  for (const k of Object.keys(r.waiting) as (keyof typeof r.waiting)[]) r.waiting[k] = null;
  // Yabancı uçakların araştırması düşer (üretilemez); ülkenin karşılık gelen uçakları açılır
  for (const id of [...r.done]) {
    const node = TECH_BY_ID[id];
    if (node?.kind === 'aircraft' && !inNation(n.id, node.specId!)) r.done.delete(id);
  }
  for (const id of grant) r.done.add(id);
  t.nation = n.id;
  applyNation(r, n);
  if (refund > 0) r.refunder?.(refund);
  return { planes: grant.length, refund };
}

/**
 * Harekâtı ülkeye çevir: seçen taraf (team: komutu veren oyuncu) seçtiği ülkeye, her bot ondan ve birbirinden farklı rastgele bir
 * ülkeye. Ülkesi olan taraf (zaten çevrilmiş) atlanır; başka bir oyuncunun tarafına (yapay zekâ değil) dokunulmaz, o kendisi seçer.
 */
export function switchCampaign(w: World, team: number, player: NationId): { planes: number; refund: number } {
  const me = w.teams[team];
  const out = switchTeam(w, me.id, nationOf(player)!);
  const bots = w.teams.filter((t) => t.id !== me.id && !t.nation && t.ai);
  const picks = botNations(player, bots.length);
  bots.forEach((t, i) => switchTeam(w, t.id, nationOf(picks[i])!));
  if (w.setup) delete w.setup.mixed;
  const foes = bots.map((t) => `${t.name} (${originName(nationOf(t.nation)!.origin)})`).join(', ');
  w.log(L(`Ülke seçildi: ${originName(nationOf(player)!.origin)}. Rakipler: ${foes}.`, `Nation chosen: ${originName(nationOf(player)!.origin)}. Rivals: ${foes}.`), null, 'info');
  return out;
}

/** Taraf ülkesiz (karışık) harekâtta ve ülkeye geçmesi sorulabilir mi. */
export function canSwitch(w: World, team: number): boolean {
  return !!w.setup && !!w.teams[team] && !w.teams[team].nation;
}
