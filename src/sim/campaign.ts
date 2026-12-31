// Kampanya kurulumu: oyuncu ve 1–5 düşman ülke (herkes herkese karşı). Her taraf aynı şeylerle başlar:
// ana hava üssü, üssün yanında uçak fabrikası, 1 maden ocağı, belediye binası ve ana caddesinde 4 ev (16 kişi), birkaç
// uçak ve başlangıç parası.

import type { World, WorldRules } from './world';
import { type Behavior, Commander } from './commander';
import { MAINT_CREW, fmtMoney, oreRichness } from './economy';
import { ERA_START, eraFleet, eraName, fleetPlanes, openEra, type StartEra } from './eras';
import { SPECS, originName } from './aircraft/specs';
import { STRUCTURE_DEFS, type StructureKind } from './structures/structure';
import { MAP_ID, MAP_SIZE, TEAM_SITES, type SiteDef } from './mapData';
import { newAirframe, type Airbase } from './structures/airbase';
import { applyNation, botNations, nationOf, type NationId } from './nations';
import { clamp } from '../core/math';
import { L, count, lower } from '../i18n';
import * as dm from './dmath';

export const MAX_ENEMIES = 5;

/**
 * Kasabayı kur: belediye binası (önünden ana cadde çıkar) ve caddeye dizili evler; hepsi bedava ve bitmiş. Belediyeye
 * yer bulunamazsa evler eskisi gibi üssün çevresine konur. Eski kayıtlar da bununla belediyeye kavuşur (save.ts).
 */
export function foundTown(w: World, team: number, base: Airbase, houses: number): void {
  const c = base.s.pos;
  let hall = false;
  for (let k = 0; k < 8 && !hall; k++) {
    const deg = ((team * 3 + k) % 8) * 45;
    const p = w.findSpot(team, 'townhall', c.x, c.z, 2300, 5200, team * 7 + k, (deg * Math.PI) / 180, true);
    if (!p) continue;
    w.addStructure(team, 'townhall', w.structureName(team, 'townhall'), p.x, p.z, deg);
    hall = true;
  }
  for (let k = 0; k < houses; k++) {
    const lot = hall ? w.findLot(team, 'house', true) : null;
    if (lot) {
      w.addStructure(team, 'house', w.structureName(team, 'house'), lot.x, lot.z, (lot.heading * 180) / Math.PI);
      continue;
    }
    const p = w.findSpot(team, 'house', c.x, c.z, 2300, 5200, team * 7 + k, 0, true, true);
    if (p) w.addStructure(team, 'house', w.structureName(team, 'house'), p.x, p.z, 0);
  }
}

/** Bakım personeli kuralından önceki kayda verilen bedava konut (save.ts; oyuncuya bir kez söylenir). */
export interface MaintGift {
  /** Eksik kişi (konutla karşılanan + karşılanamayan). */
  short: number;
  /** Kurulan binalar ve toplam kişi. */
  buildings: number;
  people: number;
  /** Yer bulunamadığı için bakımcı istemeyen uçak sayısı (son çare). */
  exempt: number;
}

/**
 * Bakım personeli kuralından (2026-11-13) önceki kayıt: bu taraf eskiden kalkabildiği kadar uçağı yine kaldırabilsin diye
 * eksik konut bedava kurulur (evler kira da getirir). Eksik: bakımcılar, eskiden boşta kalan fazlayla (konut − itfaiye
 * kadrosu − bütün uçakların uçuş mürettebatı) karşılanamayan kısım. Binalar kasabanın yollarına dizilir, gerekirse sokak
 * bedava uzar; yolda yer yoksa üssün çevresine. Hiç yer bulunamazsa kalan kadar uçak bakımcısız kalır (noMaint).
 */
export function maintHousing(w: World, team: number): MaintGift {
  const out: MaintGift = { short: 0, buildings: 0, people: 0, exempt: 0 };
  const base = w.airbasesOf(team)[0];
  if (!base || w.teams[team]?.eliminated) return out;
  w.countStaff(team);
  let crew = 0;
  for (const b of w.airbasesOf(team)) for (const af of b.inventory) crew += SPECS[af.specId].crew;
  for (const s of w.structures) if (s.team === team && s.factory) for (const q of s.factory.queue) crew += SPECS[q.specId].crew;
  const maint = w.maintOf(team);
  const p = w.teams[team].personnel;
  const spare = Math.max(0, p.capacity - p.staff - crew);
  out.short = Math.max(0, maint - spare);
  let left = out.short;
  let seed = 0;
  const KINDS: StructureKind[] = ['apartment', 'house', 'midhouse', 'smallhouse'];
  const spot = (kind: StructureKind): { x: number; z: number; heading: number } | null => {
    let lot = w.findLot(team, kind, true);
    for (let k = 0; k < 3 && !lot && w.growRoads(team, true); k++) lot = w.findLot(team, kind, true);
    if (lot) return lot;
    const sp = w.findSpot(team, kind, base.s.pos.x, base.s.pos.z, 2300, 6500, team * 13 + seed++, 0, true, true);
    return sp ? { ...sp, heading: 0 } : null;
  };
  while (left > 0) {
    // Büyük açıkta apartman, sonra ev; sığmayan tür bir küçüğüne düşer
    const want = left >= 12 ? 0 : left >= 4 ? 1 : left === 3 ? 2 : 3;
    let kind: StructureKind | null = null;
    let at: { x: number; z: number; heading: number } | null = null;
    for (let i = want; i < KINDS.length && !at; i++) {
      at = spot(KINDS[i]);
      kind = KINDS[i];
    }
    if (!at || !kind) break;
    w.addStructure(team, kind, w.structureName(team, kind), at.x, at.z, (at.heading * 180) / Math.PI);
    const n = STRUCTURE_DEFS[kind].population ?? 0;
    out.buildings++;
    out.people += n;
    left -= n;
  }
  // Son çare: yer kalmadıysa eksik kadar uçak bakımcı istemez (kimse uçamaz hâle düşmesin)
  for (const b of w.airbasesOf(team)) {
    for (const af of b.inventory) {
      if (left <= 0) break;
      if (af.noMaint) continue;
      af.noMaint = true;
      left -= MAINT_CREW;
      out.exempt++;
    }
  }
  return out;
}

/**
 * Basic sandbox mode kurulumu (maç kuralları 2026-12-14). Anahtarlar (build…supply) oyuncunun, kurallar herkesin:
 * her şey bedava ekonomiyi kapatır, sonsuz maçta kimse elenmez, saat ve mevsim haritanın görünümünü sabitler. Başlangıç dönemi
 * (2026-12-15) bütün tarafların filosunu, araştırmasını, parasını ve maden sayısını belirler (eras.ts).
 */
export interface SandboxSetup {
  money: number;
  /** Başlangıç dönemi (yoksa erken pervaneli: oyunun olağan başlangıcı). */
  era?: StartEra;
  build?: boolean;
  research?: boolean;
  produce?: boolean;
  repair?: boolean;
  supply?: boolean;
  /** Personel kuralı yok (yalnız oyuncu). */
  noCrew?: boolean;
  /** Her şey bedava (herkes için): ekonomi kapalı. */
  free?: boolean;
  /** Oyun sonu yok: kimse elenmez. */
  endless?: boolean;
  /** En yüksek oyun hızı (8× için 8; yoksa 4). */
  maxSpeed?: number;
  /** Başlangıç saati (0–24) ve günün akış hızı (1 normal, 0,25 yavaş, 0 durur); yoksa ayarlardaki gün döngüsü. */
  clock?: { start: number; rate: number };
  /** Mevsim (yoksa takvime göre). */
  season?: 'winter' | 'summer';
  /** Botların davranışı (sırayla 1. bot, 2. bot…; yoksa normal). */
  behaviors?: Behavior[];
}

/** Sandbox kurulumunun maç kuralları (dünyaya ve kayda yazılır). */
function sandboxRules(sb: SandboxSetup): WorldRules {
  const r: WorldRules = {};
  if (sb.endless) r.endless = true;
  if (sb.maxSpeed && sb.maxSpeed > 4) r.maxSpeed = sb.maxSpeed;
  if (sb.clock) r.clock = { start: sb.clock.start, rate: sb.clock.rate };
  if (sb.season) r.season = sb.season;
  return r;
}

/** Botun davranışının adı (günlük). */
export const behaviorName = (b: Behavior): string =>
  b === 'peaceful' ? L('barışçıl', 'peaceful') : b === 'defensive' ? L('savunmacı', 'defensive') : b === 'aggressive' ? L('saldırgan', 'aggressive') : L('normal', 'normal');

/** Günlüğe sandbox kurallarının özeti (oyuncu neyi seçtiğini görsün). */
function logSandbox(w: World, sb: SandboxSetup): void {
  const parts: string[] = [];
  if (sb.era && sb.era > 1) parts.push(L(`başlangıç dönemi ${lower(eraName(sb.era))}`, `starting era ${lower(eraName(sb.era))}`));
  const fast = [sb.build && L('inşaat', 'building'), sb.research && L('araştırma', 'research'), sb.produce && L('üretim', 'production'), sb.repair && L('onarım', 'repair')]
    .filter((x): x is string => !!x);
  if (fast.length) parts.push(L(`anında ${fast.join(', ')}`, `instant ${fast.join(', ')}`));
  if (sb.supply) parts.push(L('sınırsız yakıt ve mermi', 'unlimited fuel and ammo'));
  if (sb.noCrew) parts.push(L('personel gerekmez', 'no personnel needed'));
  if (sb.free) parts.push(L('her şey bedava', 'everything is free'));
  if (sb.endless) parts.push(L('oyun sonu yok', 'no end of game'));
  if (sb.maxSpeed && sb.maxSpeed > 4) parts.push(L(`${sb.maxSpeed}× hız`, `${sb.maxSpeed}× speed`));
  const bots = w.teams.slice(1).map((t, k) => `${t.name}: ${behaviorName(sb.behaviors?.[k] ?? 'normal')}`);
  parts.push(L(`botlar ${bots.join(', ')}`, `bots ${bots.join(', ')}`));
  w.log(`Sandbox: ${parts.join('; ')}.`, 0, 'info');
}

export interface CampaignOptions {
  enemies: number;
  playerName: string;
  /** Ana menü arka planı: oyuncu tarafını da yapay zekâ yönetir. */
  demo?: boolean;
  /**
   * Ana üs yerleri (oyuncu ilk; yüklü haritanın ölçeğinde, startSites.ts rollStartSites). Yoksa haritanın sabit yerleri
   * (ana menü arka planı, senaryolar ve ölçümler).
   */
  sites?: SiteDef[];
  /** Basic sandbox mode: başlangıç parası, anında anahtarları (oyunda duraklatma menüsünden de) ve maç kuralları. */
  sandbox?: SandboxSetup;
  /** Oyuncunun ülkesi (erken erişim, nations.ts): başlangıç uçakları, araştırma panosu ve üretim listesi ona göre. */
  nation?: NationId;
  /**
   * Botların ülkeleri (sandbox; sırayla 1. bot, 2. bot…; boş olan rastgele). Oyuncu ülkeli başlarsa botlar da ülke alır
   * (nations.ts `botNations`), ülkesiz oyuncuda (ana sürüm, ölçümler) botlar da ülkesiz.
   */
  bots?: (NationId | null)[];
  /**
   * Çok oyunculu (2026-12-20): insan taraflar sırayla 0, 1…, adları ve ülkeleri odadan (aynı ülke birden çok kişide olabilir); botlar
   * onlardan sonra. Yoksa yalnız 0. taraf insan (tek oyunculu, eskisi gibi).
   */
  humans?: { name: string; nation: NationId }[];
}

/** Başlangıç madeni: aday yerler arasından ortalama verime en yakın olanı (her taraf eşit şansla başlasın). */
function startingMine(w: World, base: Airbase): void {
  const team = base.s.team;
  const c = base.s.pos;
  let best: { x: number; z: number; d: number } | null = null;
  for (const r of [5000, 7500, 10000]) {
    for (let k = 0; k < 12; k++) {
      const a = (k / 12) * Math.PI * 2 + team;
      const x = c.x + dm.cos(a) * r;
      const z = c.z + dm.sin(a) * r;
      if (!w.checkPlacement(team, 'mine', x, z, 0, null, true).ok) continue;
      const d = Math.abs(oreRichness(x, z) - 0.75);
      if (!best || d < best.d) best = { x, z, d };
    }
  }
  const spot = best ?? w.findSpot(team, 'mine', c.x, c.z, 4000, 12000, team, 0, true);
  if (spot) w.addStructure(team, 'mine', w.structureName(team, 'mine'), spot.x, spot.z, 0);
}

/** Uçak fabrikası üssün yanına (ürünler doğrudan hangara); yer yoksa yakına. */
function startingFactory(w: World, base: Airbase): void {
  const team = base.s.team;
  // Başlangıç yapıları bedava: yerleşim kontrolü parayı sormaz (fabrika 37.800, başlangıç parası 25.000)
  const chk = w.checkBaseFactory(base, true);
  if (chk.ok) {
    const p = base.factoryPad();
    const f = w.addStructure(team, 'factory', L(`${base.s.name} fabrikası`, `${base.s.name} factory`), p.x, p.z, (base.s.heading * 180) / Math.PI);
    f.attachedTo = base.s.id;
    return;
  }
  const spot = w.findSpot(team, 'factory', base.s.pos.x, base.s.pos.z, 2500, 9000, team, 0, true);
  if (spot) w.addStructure(team, 'factory', w.structureName(team, 'factory'), spot.x, spot.z, 0);
}

/** Harekâtı kur (dünyanın bağlamında: rastgelelik ve kimlikler dünyanın tohumundan, rng.ts). */
export function setupCampaign(w: World, o: CampaignOptions): void {
  w.run(() => setupIn(w, o));
}

function setupIn(w: World, o: CampaignOptions): void {
  const n = clamp(Math.round(o.enemies), 1, MAX_ENEMIES);
  w.playerName = o.playerName;
  w.setup = { enemies: n };
  w.taxi = !o.demo;
  w.mapId = MAP_ID;
  w.mapSize = MAP_SIZE;
  w.personnelEnabled = true;
  const sb = o.sandbox;
  w.economyEnabled = !sb?.free;
  w.rules = sb ? sandboxRules(sb) : null;
  w.roadRules = true;
  const humans = o.humans?.length ? o.humans : null;
  // İnsan taraf sayısı; botların ülkeleri insanlardan sonraki taraflar için (bots[i - H])
  const H = humans?.length ?? 1;
  const bots = humans ? botNations(humans[0].nation, n + 1 - H, o.bots) : nationOf(o.nation) ? botNations(o.nation, n, o.bots) : [];
  const era = sb?.era ?? 1;
  const start = ERA_START[era];
  for (let i = 0; i <= n; i++) {
    const ts = TEAM_SITES[i];
    const site = o.sites?.[i] ?? ts.site;
    const human = humans?.[i];
    const ai = humans ? i >= H : i > 0 || !!o.demo;
    // Çok oyunculuda insan tarafın adı oyuncunun adı (üssün adı da)
    const name = human?.name ?? ts.name;
    const t = w.addTeam(name, ts.color, [], ai);
    t.money = start.money;
    if (i === 0 && sb) {
      t.money = sb.money;
      t.sandbox = { build: !!sb.build, research: !!sb.research, produce: !!sb.produce, repair: !!sb.repair, supply: !!sb.supply, noCrew: !!sb.noCrew, money: sb.money };
    }
    // Ülke seçen oyuncu kendi ülkesinin avcısı ve saldırı uçağıyla başlar (İngiltere'de pike uçağı yok: Blenheim, 3 kişilik); botlar da
    const nation = nationOf(human ? human.nation : i === 0 && !humans ? o.nation : bots[i - H]);
    if (nation) {
      t.nation = nation.id;
      applyNation(t.research, nation);
    }
    const fleet = eraFleet(era, nation?.id, i);
    openEra(t.research, era, fleet, ai);
    const base = w.addStructure(i, 'airbase', L(`${name} ana üs`, `${name} main base`), site.x, site.z, site.heading).airbase!;
    startingFactory(w, base);
    for (let k = 0; k < start.mines; k++) startingMine(w, base);
    // 4 ev (16 kişi): 6 uçağın bakımcısı (6) ve uçuş mürettebatı (4 avcı + 2 saldırı uçağı; en çok üç kişilik: 4 + 6)
    foundTown(w, i, base, 4);
    for (const [id, num] of fleetPlanes(fleet)) for (let k = 0; k < num; k++) base.addAirframe(newAirframe(id, i));
    base.alert.specId = fleet.fighter;
    if (ai) {
      // Sandbox davranışı: saldırgan bot ilk baskına erken kalkar (4–6 dk), ötekiler eskisi gibi
      const behavior = i > 0 ? sb?.behaviors?.[i - 1] : undefined;
      const firstRaid = behavior === 'aggressive' ? 240 + i * 60 : 600 + i * 120;
      w.commanders.push(new Commander(i, { research: true, upgrades: true, production: true, cap: true, raids: true, firstRaid, ...(behavior && behavior !== 'normal' ? { behavior } : {}) }));
    }
  }
  if (o.demo) return;
  const side = (t: { name: string; nation?: NationId }) => (t.nation ? `${t.name} (${originName(nationOf(t.nation)!.origin)})` : t.name);
  if (humans) {
    // Çok oyunculu: herkesin günlüğünde bütün taraflar; başlangıç satırları her insan tarafın kendi günlüğünde
    const all = w.teams.map(side).join(', ');
    w.log(L(`Çok oyunculu harekât başladı: ${all} — herkes herkese karşı.`, `Multiplayer campaign started: ${all} — free for all.`), null, 'info');
    for (let h = 0; h < H; h++) startLog(w, h, era, start.mines, sb);
    return;
  }
  const foes = w.teams.slice(1).map(side).join(', ');
  w.log(L(`Harekât başladı: ${n} düşman ülke (${foes}) — herkes herkese karşı.`, `Campaign started: ${count(n, 'enemy nation')} (${foes}) — free for all.`), null, 'info');
  if (sb) logSandbox(w, sb);
  startLog(w, 0, era, start.mines, sb);
}

/** Tarafın günlüğüne başlangıç varlıkları ve ilk adım. */
function startLog(w: World, team: number, era: StartEra, mines: number, sb: SandboxSetup | undefined): void {
  const me = nationOf(w.teams[team].nation);
  const money = w.economyEnabled ? fmtMoney(w.teams[team].money) : L('sınırsız (her şey bedava)', 'unlimited (everything is free)');
  const planes = fleetPlanes(eraFleet(era, me?.id, team)).map(([id, c]) => `${c} ${SPECS[id].abbr}`);
  const last = planes.pop();
  const fleet = me || era > 1
    ? L(`${planes.join(', ')} ve ${last}`, `${planes.join(', ')} and ${last}`)
    : L('4 avcı ve 2 pike bombardıman', '4 fighters and 2 dive bombers');
  w.log(L(`Başlangıç: ana hava üssü, uçak fabrikası, ${mines} maden ocağı, belediye binası ve caddesinde 4 ev (16 kişi${sb?.noCrew ? '' : ": 6'sı uçakların bakımcısı"}), ${fleet}. Hazine ${money}.`,
    `Start: main airbase, aircraft factory, ${count(mines, 'mine')}, a town hall with 4 houses on its street (16 people${sb?.noCrew ? '' : ", 6 of them the aircraft's ground crew"}), ${fleet}. Treasury ${money}.`), team, 'info');
  w.log(L('Ana üssü seçip görev planla; İnşa, Araştırma ve Hazine üst çubukta (klavyede B, T, M). Duraklatma menüsü: ☰ Menü ya da Esc.',
    'Select the main base to plan a mission; Build, Research and Treasury are in the top bar (B, T, M on the keyboard). Pause menu: ☰ Menu or Esc.'), team, 'info');
}
