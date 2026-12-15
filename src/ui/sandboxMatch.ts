// Basic sandbox mode'un hazır maçları ve oyuncunun kendi maçı (erken erişim; 2026-12-15 kullanıcı isteği). Hazır maç tek dokunuşla
// rakipleri, parayı ve kuralları doldurur. Başlangıç dönemi (sim/eras.ts) ayrı seçilir, hazır maçın parası döneme göre değişir.
// Botların ülkeleri, harita, üs yeri, saat ve mevsim hazır maçla değişmez. "Kendi maçın" penceredeki bütün seçimleri bu tarayıcıda
// saklar (`warsim.sandbox`); üs yeri saklanmaz (haritaya ve büyüklüğüne bağlı).

import { MAX_ENEMIES } from '../sim/campaign';
import { BEHAVIORS, type Behavior } from '../sim/commander';
import { ERA_START, START_ERAS, type StartEra } from '../sim/eras';
import { nationOf, type NationId } from '../sim/nations';
import type { Sandbox, SandboxKey } from '../sim/world';
import type { Mark } from './sandboxScene';

/**
 * Başlangıç parası en çok 1.000.000 kr (2026-12-14 kullanıcı isteği: oyunun üst çubuğundaki para göstergesi ve düğmeler bozulmasın;
 * 10 milyonda dar telefonda çubuk sığmıyordu).
 */
export const SB_MONEY_MAX = 1_000_000;

/** Oyuncunun anahtarları (pencerede ve duraklatma menüsünde açılıp kapanır; world.ts `Sandbox`). */
export const SB_KEYS: readonly SandboxKey[] = ['build', 'research', 'produce', 'repair', 'supply', 'noCrew'];

export type SbSeason = 'auto' | 'summer' | 'winter';

/** Sandbox penceresindeki seçimler (bot sayısı ana menüyle ortak olduğu için ayrı durur). */
export interface SbConfig {
  era: StartEra;
  money: number;
  /** Botların davranışı ve ülkesi (1. bot ilk; boş ülke rastgele). */
  behaviors: Behavior[];
  bots: (NationId | null)[];
  fast: Record<SandboxKey, boolean>;
  /** Herkes için kurallar: her şey bedava, oyun sonu yok, 8× hız. */
  free: boolean;
  endless: boolean;
  speed8: boolean;
  /** Başlangıç saati ve gün akışı (null: ayarlardaki gün döngüsüne göre; dokunulunca sabitlenir) ve mevsim. */
  start: number | null;
  flow: number | null;
  season: SbSeason;
}

/** Saklanan maç: seçimler ve bot sayısı. */
export interface SbMatch extends SbConfig {
  enemies: number;
}

const fastOf = (on: readonly SandboxKey[]): Record<SandboxKey, boolean> => {
  const r = {} as Record<SandboxKey, boolean>;
  for (const k of SB_KEYS) r[k] = on.includes(k);
  return r;
};

/** Pencerenin ilk hâli: oyunun olağan başlangıcı (Klasik harekât). */
export const newConfig = (): SbConfig => ({
  era: 1, money: ERA_START[1].money,
  behaviors: Array.from({ length: MAX_ENEMIES }, () => 'normal' as Behavior),
  bots: Array.from({ length: MAX_ENEMIES }, () => null),
  fast: fastOf([]), free: false, endless: false, speed8: true, start: null, flow: null, season: 'auto',
});

export interface Preset {
  id: string;
  mark: Mark;
  name: [string, string];
  desc: [string, string];
  enemies: number;
  behavior: Behavior;
  /** Oyuncunun parası (dönem pahalandıkça artar; kaydırıcının basamaklarından). */
  money: Record<StartEra, number>;
  fast: readonly SandboxKey[];
  free?: boolean;
  endless?: boolean;
}

export const PRESETS: readonly Preset[] = [
  {
    id: 'classic', mark: 'plane', name: ['Klasik harekât', 'Classic campaign'], desc: ['2 normal bot, her zamanki kurallar', '2 normal bots, the usual rules'],
    enemies: 2, behavior: 'normal', money: { 1: ERA_START[1].money, 2: ERA_START[2].money, 3: ERA_START[3].money, 4: ERA_START[4].money }, fast: [],
  },
  {
    id: 'quick', mark: 'fast', name: ['Hızlı savaş', 'Quick war'], desc: ['2 saldırgan bot, bütün işlerin anında', '2 aggressive bots, all your jobs instant'],
    enemies: 2, behavior: 'aggressive', money: { 1: 150000, 2: 250000, 3: 250000, 4: 400000 }, fast: ['build', 'research', 'produce', 'repair'],
  },
  {
    id: 'five', mark: 'bomb', name: ['Beşe karşı bir', 'One against five'], desc: ['5 saldırgan bot, onarımın anında', '5 aggressive bots, your repairs instant'],
    enemies: 5, behavior: 'aggressive', money: { 1: 100000, 2: 150000, 3: 250000, 4: 400000 }, fast: ['repair'],
  },
  {
    id: 'builder', mark: 'hammer', name: ['Rahat inşa', 'Easy building'], desc: ['1 barışçıl bot, 1 milyon kr, süre ve personel yok', '1 peaceful bot, 1 million kr, no timers or crews'],
    enemies: 1, behavior: 'peaceful', money: { 1: SB_MONEY_MAX, 2: SB_MONEY_MAX, 3: SB_MONEY_MAX, 4: SB_MONEY_MAX }, fast: ['build', 'research', 'produce', 'repair', 'noCrew'], endless: true,
  },
  {
    id: 'unlimited', mark: 'infinity', name: ['Sınırsız hava savaşı', 'Unlimited air war'], desc: ['3 normal bot, her şey bedava ve sınırsız', '3 normal bots, everything free and unlimited'],
    enemies: 3, behavior: 'normal', money: { 1: ERA_START[1].money, 2: ERA_START[2].money, 3: ERA_START[3].money, 4: ERA_START[4].money },
    fast: SB_KEYS, free: true, endless: true,
  },
];

/** Hazır maçı seçimlere yaz (dönem, botların ülkeleri, saat ve mevsim aynı kalır); bot sayısını döndürür. */
export function applyPreset(c: SbConfig, p: Preset): number {
  c.money = p.money[c.era];
  c.behaviors.fill(p.behavior);
  c.fast = fastOf(p.fast);
  c.free = !!p.free;
  c.endless = !!p.endless;
  c.speed8 = true;
  return p.enemies;
}

/** Seçimler bu hazır maç mı (sonradan değişen tek ayar maçı "kendi ayarın" yapar; her şey bedavaysa tutara bakılmaz). */
const isPreset = (c: SbConfig, enemies: number, p: Preset): boolean =>
  enemies === p.enemies && c.behaviors.slice(0, enemies).every((b) => b === p.behavior) && SB_KEYS.every((k) => c.fast[k] === p.fast.includes(k))
  && c.free === !!p.free && c.endless === !!p.endless && c.speed8 && (c.free || c.money === p.money[c.era]);

export const presetOf = (c: SbConfig, enemies: number): Preset | undefined => PRESETS.find((p) => isPreset(c, enemies, p));

/** Dönemi değiştir: hazır maç seçiliyse parası yeni döneme göre; değilse tutar ancak eski dönemin olağan parasıysa değişir. */
export function setEra(c: SbConfig, enemies: number, era: StartEra): void {
  const p = presetOf(c, enemies);
  const usual = c.money === ERA_START[c.era].money;
  c.era = era;
  if (p) c.money = p.money[era];
  else if (usual) c.money = ERA_START[era].money;
}

/** İki maç aynı mı (yalnız oynanan botlar; bedavayken tutar sayılmaz). */
export function sameMatch(a: SbMatch, b: SbMatch): boolean {
  const n = a.enemies;
  return n === b.enemies && a.era === b.era && a.free === b.free && a.endless === b.endless && a.speed8 === b.speed8
    && a.start === b.start && a.flow === b.flow && a.season === b.season && (a.free || a.money === b.money)
    && SB_KEYS.every((k) => a.fast[k] === b.fast[k])
    && a.behaviors.slice(0, n).every((x, i) => x === b.behaviors[i]) && a.bots.slice(0, n).every((x, i) => x === b.bots[i]);
}

export const matchOf = (c: SbConfig, enemies: number): SbMatch => ({ ...c, behaviors: [...c.behaviors], bots: [...c.bots], fast: { ...c.fast }, enemies });

const KEY = 'warsim.sandbox';

/** Saklanan kendi maçı; yoksa ya da bozuksa null. Her alan denetlenir: bilinmeyen değer olağana döner. */
export function loadMine(): SbMatch | null {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return null;
    const d = JSON.parse(raw) as Partial<Record<keyof SbMatch, unknown>>;
    if (!d || typeof d !== 'object') return null;
    const base = newConfig();
    const num = (v: unknown, lo: number, hi: number): number | null => (typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi ? v : null);
    const enemies = num(d.enemies, 1, MAX_ENEMIES);
    const money = num(d.money, 0, SB_MONEY_MAX);
    if (enemies === null || money === null) return null;
    const behaviors = Array.isArray(d.behaviors) ? d.behaviors as unknown[] : [];
    const bots = Array.isArray(d.bots) ? d.bots as unknown[] : [];
    const fast = (d.fast && typeof d.fast === 'object' ? d.fast : {}) as Partial<Sandbox>;
    return {
      enemies: Math.round(enemies), money: Math.round(money),
      era: START_ERAS.find((e) => e === d.era) ?? 1,
      behaviors: base.behaviors.map((_, i) => BEHAVIORS.find((b) => b === behaviors[i]) ?? 'normal'),
      bots: base.bots.map((_, i) => nationOf(typeof bots[i] === 'string' ? bots[i] as string : null)?.id ?? null),
      fast: fastOf(SB_KEYS.filter((k) => fast[k] === true)),
      free: d.free === true, endless: d.endless === true, speed8: d.speed8 !== false,
      start: num(d.start, 0, 24), flow: num(d.flow, 0, 1),
      season: d.season === 'winter' || d.season === 'summer' ? d.season : 'auto',
    };
  } catch {
    return null;
  }
}

/** Kendi maçını sakla (depolama kapalıysa yalnız bu oturumda kalır). */
export function saveMine(m: SbMatch): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(m));
  } catch {
    /* yalnız bu oturum */
  }
}
