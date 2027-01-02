// Oyun kaydı: dünyanın stratejik durumunu düz JSON'a çevirir ve geri kurar.
//
// Saklananlar: zaman, taraflar (araştırma, kasa, defter, personel), tüm yapılar (inşaat, hasar, hangar, tesisler,
// uçaksavar silahları, fabrika sırası, maden verimi), yapay zekâ zamanlayıcıları, pazar, olay günlüğü.
// Havadaki uçaklar kayıtta üslerine dönmüş sayılır (hangarda bakımda); mermi, bomba ve paraşütler saklanmaz.
// Arazi düzleştirmeleri yapılardan yeniden üretilir.

import { Vector3 } from 'three';
import { World, type LogEntry, type Sandbox, type WorldRules } from './world';
import { Structure, STRUCTURE_DEFS, flattenStructure, type StructureKind } from './structures/structure';
import { reserveAirframeIds, type Airframe, type BaseUpgrade } from './structures/airbase';
import { AA_WEAPONS, type AASensorId, type AAWeaponId } from './structures/airDefense';
import type { GunItem } from './structures/factory';
import { Commander, type CommanderOptions, type CommanderState } from './commander';
import { DEEP_MIN, deepFloor, type LedgerEntry, type MarketOffer, type MoneyCat } from './economy';
import { foundTown, maintHousing } from './campaign';
import type { MissionReport } from './missionResult';
import { SLOT_ORDER, TECH_BY_ID, type Slot } from './tech';
import type { NationId } from './nations';
import { loadMap } from './terrain';
import { loadHistory, loadStanding, saveHistory, saveStanding, type HistorySave, type StandingSave } from './standing';
import { MAP_BASE } from './mapData';
import { hashSeed, type SimIds } from './rng';
import { L, count } from '../i18n';

/** 2: 300 km haritalar (eski 150 km kayıtları yüklenemez). */
export const SAVE_VERSION = 2;

/** 2026-10-21 öncesi kayıtlarda canı değişen yapıların eski azami canı. */
const LEGACY_MAX_HP: Partial<Record<StructureKind, number>> = { house: 60, park: 80, apartment: 240, radar: 240, shops: 300, airbase: 3000 };

interface SlotSave {
  current: { id: string; progress: number; paid: number } | null;
  queue: string[];
}

interface TeamSave {
  name: string;
  color: string;
  ai: boolean;
  /** Koruma (çok oyunculu oda: oyundan ayrılan oyuncu; Team.shield). */
  shield?: boolean;
  /** Oyundan ayrıldığı an (sunucu saati, ms; Team.awayAt). */
  awayAt?: number;
  flightCounter: number;
  /** Depodaki toplar (eski kayıtlarda yok). */
  gunStock?: Partial<Record<AAWeaponId, number>>;
  /** Depoda mühimmatı eksik araçlar (2027-01-02); yoksa hepsi dolu. */
  gunLoading?: { gun: AAWeaponId; full: number; empty: boolean }[];
  /** Eski kayıtlarda `defense` hattı yok. */
  research: { done: string[]; slots: Record<'tech' | 'vehicle', SlotSave> & Partial<Record<Slot, SlotSave>>; points: number; totalPoints: number };
  people: number;
  capacity: number;
  recruit: number;
  money: number;
  ledger: LedgerEntry[];
  earned: number;
  spent: number;
  kills?: number;
  peakFleet?: number;
  /** Uçak türü başına [kalkış, düşürme] (2026-12-10 öncesi kayıtlarda yok). */
  typeStats?: Record<string, [number, number]>;
  eliminated?: boolean;
  lastStand?: number | null;
  /** Kalem kalem gelir ve gider (2026-11-12 öncesi kayıtlarda yok). */
  flow?: Partial<Record<MoneyCat, number>>;
  /** Basic sandbox mode (yoksa normal harekât). */
  sandbox?: Sandbox;
  /** Seçilen ülke (erken erişim, 2026-12-08; ülkesiz kayıtta yok). */
  nation?: NationId;
}

interface StructureSave {
  id: number;
  team: number;
  kind: StructureKind;
  name: string;
  pos: [number, number, number];
  heading: number;
  build: number;
  hp: number;
  repairing?: boolean;
  lastHit?: number;
  /** Kayıt anındaki azami can (yoksa eski sürüm: LEGACY_MAX_HP). */
  maxHp?: number;
  attachedTo: number | null;
  richness: number;
  earned: number;
  /** Maden ocağı derin ocağa çevriliyor (2027-01-02). */
  deepen?: { left: number; total: number };
  airbase?: {
    inventory: Airframe[];
    upgrades: BaseUpgrade[];
    job: { key: BaseUpgrade; left: number; total: number } | null;
    runwayDamage: number;
    craters: { u: number; v: number }[];
    alert: { enabled: boolean; specId: string; count: number; radius: number };
    lostCount: number;
  };
  aa?: {
    level: number;
    weapons: AAWeaponId[];
    /** Takılmakta olan yuvalara kalan süre (eski kayıtlarda yok). */
    installs?: number[];
    /** Çukur numaraları (2026-12-01; yoksa sırayla). */
    pits?: number[];
    /** Mühimmatı sınırlı araçların (Gepard, füzeliler; 2027-01-02) kalanı, dolan payı ve boşalıp boşalmadığı; ötekilerde null. Yoksa hepsi dolu. */
    ammo?: ({ n: number; fill: number; empty: boolean } | null)[];
    sensors: AASensorId[];
    job: { key: string; label: string; left: number; total: number } | null;
    crew: number;
    shotsFired: number;
    /** Uçağa isabet ve düşürme sayısı (2026-11-21; eski kayıtlarda yok). */
    hits?: number;
    kills?: number;
  };
  /** Radar seviyesi. Erken erişimin 11-21 – 12-10 arası kayıtlarında `level` yerine sistem (`set`) var: Freya 1, ötekiler 2. */
  radar?: { level?: 1 | 2; set?: string };
  /** İtfaiye merkezi: seviye ve süren yükseltme (ekipler kayıtta merkeze dönmüş sayılır). */
  fire?: { level: 1 | 2 | 3; job: { left: number; total: number } | null; repaired: number };
  factory?: { queue: { specId: string; progress: number; paid: number; noMaint?: boolean }[]; repeat: boolean; guns?: GunItem[]; /** Teslim üssü (2026-11-20; yoksa bağlı üs ya da en yakın). */ to?: number | null };
}

export interface SaveData {
  v: number;
  scenarioId: string;
  mapId: string;
  /** Harita büyüklüğü (m); önceki kayıtlarda yok (300 km). */
  mapSize?: number;
  time: number;
  /** Gerçek oynanma süresi (sn). Eski kayıtlarda yok: orada sayaç oyun zamanından sürer. */
  playTime?: number;
  playerTeam: number;
  playerName: string;
  setup: { enemies: number; mixed?: boolean } | null;
  /** Harekâtın kazananı (yoksa sürüyor). */
  winner?: number | null;
  /** Sandbox maç kuralları (yalnız sandbox harekâtında). */
  rules?: WorldRules;
  /** Harekâtın kimliği (skor tablosu; eski kayıtlarda yok). */
  campaign?: string;
  personnelEnabled: boolean;
  economyEnabled: boolean;
  teams: TeamSave[];
  structures: StructureSave[];
  /** Şehir yolları: kimlik, taraf, iki uç (2026-11-12 öncesi kayıtlarda yok: yüklenirken her tarafa belediye verilir). */
  roads?: [number, number, number, number, number, number][];
  /** Yol kuralı açık mı (harekât). */
  roadRules?: boolean;
  /** Bakım personeli kuralıyla kaydedildi (2026-11-13). Yoksa eski kayıt: o anki uçaklar ve siparişler bakımcı istemez. */
  maintRule?: boolean;
  /** Kayıt anında havada olup üssüne dönmüş sayılan uçaklar, taraf başına (yükleyince oyuncuya söylenir). */
  returned?: Record<number, number>;
  commanders: { team: number; opts: CommanderOptions; state: CommanderState }[];
  market: { offers: MarketOffer[]; nextRefresh: number; nextId: number };
  nameCounters: [string, number][];
  logs: LogEntry[];
  /** Görev sonuçları (yoksa boş: eski kayıt). */
  missionReports?: MissionReport[];
  missionTally?: [string, { success: number; fail: number; none: number }][];
  /** Tekrarlanan görevler (2026-11-26 öncesi kayıtlarda yok). */
  standing?: StandingSave[];
  /** Görev geçmişi (2026-11-26 öncesi kayıtlarda yok). */
  history?: HistorySave[];
  camera?: { x: number; z: number; distance: number; yaw: number; pitch: number };
  /** Simülasyonun tohumu, üretecinin durumu ve kimlik sayaçları (rng.ts; 2026-12-20 öncesi kayıtlarda yok). */
  seed?: number;
  rng?: number[];
  ids?: Partial<SimIds>;
  /** Dünyanın dönemli iş sayaçları ve mermi kimlikleri (World.timerState; 2026-12-20 öncesi kayıtlarda yok). */
  timers?: number[];
}

/** Dünyayı kayda çevir. */
export function serializeWorld(w: World, scenarioId: string): SaveData {
  // Havadaki uçakların mürettebatı eve dönmüş sayılır
  const teams: TeamSave[] = w.teams.map((t) => ({
    name: t.name, color: t.color, ai: t.ai, ...(t.shield ? { shield: true } : {}), ...(t.awayAt !== undefined ? { awayAt: t.awayAt } : {}),
    flightCounter: t.flightCounter, gunStock: { ...t.gunStock }, ...(t.gunLoading.length ? { gunLoading: t.gunLoading.map((e) => ({ ...e })) } : {}),
    research: {
      done: [...t.research.done],
      slots: {
        tech: { current: t.research.slots.tech.current ? { ...t.research.slots.tech.current } : null, queue: [...t.research.slots.tech.queue] },
        vehicle: { current: t.research.slots.vehicle.current ? { ...t.research.slots.vehicle.current } : null, queue: [...t.research.slots.vehicle.queue] },
        defense: { current: t.research.slots.defense.current ? { ...t.research.slots.defense.current } : null, queue: [...t.research.slots.defense.queue] },
      },
      points: t.research.points, totalPoints: t.research.totalPoints,
    },
    people: t.personnel.people, capacity: t.personnel.capacity, recruit: t.personnel.recruit,
    money: t.money, ledger: t.ledger.map((e) => ({ ...e })), earned: t.earned, spent: t.spent, kills: t.kills, peakFleet: t.peakFleet,
    typeStats: Object.fromEntries(Object.entries(t.typeStats).map(([k, v]) => [k, [v[0], v[1]] as [number, number]])),
    eliminated: t.eliminated, lastStand: t.lastStand, flow: { ...t.flow }, sandbox: t.sandbox ? { ...t.sandbox } : undefined,
    nation: t.nation,
  }));
  const returned: Record<number, number> = {};
  const structures: StructureSave[] = w.structures.map((s) => {
    const o: StructureSave = {
      id: s.id, team: s.team, kind: s.kind, name: s.name, pos: [s.pos.x, s.pos.y, s.pos.z], heading: s.heading,
      build: s.build, hp: s.hp, maxHp: s.maxHp, attachedTo: s.attachedTo, richness: s.richness, earned: s.earned,
      repairing: s.repairing, lastHit: Number.isFinite(s.lastHit) ? s.lastHit : undefined, deepen: s.deepen ? { ...s.deepen } : undefined,
    };
    const ab = s.airbase;
    if (ab) {
      o.airbase = {
        inventory: ab.inventory.map((af) => {
          const c = { ...af };
          // Havadaki ya da kalkış sırasındaki uçak üssüne dönmüş, hemen hazır sayılır (2026-12-01, oyuncu bildirimi: yükleyince
          // bütün filo 2 dk bakımda görünüyor, duraklatılmış oyunda hiç hazır olmuyordu; oyuncu "uçaklar kayboldu" sandı)
          if (c.status === 'airborne') {
            c.status = 'ready';
            c.readyAt = w.time;
            returned[s.team] = (returned[s.team] ?? 0) + 1;
          }
          c.aircraftId = null;
          return c;
        }),
        upgrades: [...ab.upgrades], job: ab.job ? { ...ab.job } : null, runwayDamage: ab.runwayDamage,
        craters: ab.craters.map((c) => ({ ...c })),
        alert: { enabled: ab.alert.enabled, specId: ab.alert.specId, count: ab.alert.count, radius: ab.alert.radius },
        lostCount: ab.lostCount,
      };
    }
    if (s.aa) {
      o.aa = {
        level: s.aa.level, weapons: s.aa.mounts.map((m) => m.weapon), installs: s.aa.mounts.map((m) => m.install), pits: s.aa.mounts.map((m) => m.pit), sensors: [...s.aa.sensors],
        job: s.aa.job ? { ...s.aa.job } : null, crew: s.aa.crew, shotsFired: s.aa.shotsFired,
        hits: s.aa.hits, kills: s.aa.kills,
      };
      if (s.aa.mounts.some((m) => AA_WEAPONS[m.weapon].stock)) o.aa.ammo = s.aa.mounts.map((m) => (AA_WEAPONS[m.weapon].stock ? { n: m.rounds, fill: m.fill, empty: m.empty } : null));
    }
    if (s.radar) o.radar = { level: s.radar.level };
    if (s.fire) o.fire = { level: s.fire.level, job: s.fire.job ? { ...s.fire.job } : null, repaired: s.fire.repaired };
    if (s.factory) o.factory = { queue: s.factory.queue.map((q) => ({ ...q })), repeat: s.factory.repeat, guns: s.factory.gunQueue.map((q) => ({ ...q })), to: s.factory.deliverTo };
    return o;
  });
  return {
    v: SAVE_VERSION,
    scenarioId,
    mapId: w.mapId,
    mapSize: w.mapSize,
    time: w.time,
    playTime: w.playTime,
    playerTeam: w.playerTeam,
    playerName: w.playerName,
    setup: w.setup ? { ...w.setup } : null,
    winner: w.winner,
    rules: w.rules ? structuredClone(w.rules) : undefined,
    campaign: w.campaignId || undefined,
    personnelEnabled: w.personnelEnabled,
    economyEnabled: w.economyEnabled,
    teams,
    structures,
    roads: w.roads.map((r) => [r.id, r.team, r.ax, r.az, r.bx, r.bz]),
    roadRules: w.roadRules,
    maintRule: true,
    returned,
    commanders: w.commanders.map((c) => ({ team: c.team, opts: { ...c.opts }, state: c.saveState() })),
    market: { offers: w.market.offers.map((o) => ({ ...o })), nextRefresh: w.market.nextRefresh, nextId: w.market.nextId },
    nameCounters: [...w.nameCounters],
    logs: w.logs.map((l) => ({ ...l })),
    missionReports: w.missionReports.map((r) => ({ ...r })),
    missionTally: [...w.missionTally].map(([k, v]) => [k, { ...v }]),
    standing: w.standing.map(saveStanding),
    history: w.missionHistory.map(saveHistory),
    seed: w.seed,
    rng: w.rng.getState(),
    ids: { ...w.ids },
    timers: w.timerState(),
  };
}

/** Kayıttan dünyayı kur (arazi temiz başlar, yapıların düzleştirmeleri yeniden uygulanır). */
export function deserializeWorld(d: SaveData): World {
  if (!d || d.v !== SAVE_VERSION) throw new Error(L('bu kayıt eski bir harita sürümüne ait; yeni haritalarda açılamaz', 'this save belongs to an old map version and cannot be opened on the new maps'));
  // Önce kaydın haritası (arazi üretimi; büyüklüğü olmayan önceki kayıtlar 300 km), sonra dünya
  loadMap(d.mapId, d.mapSize ?? MAP_BASE);
  // Tohum kayıttan; eski kayıtta harekâtın kimliğinden ve zamanından (aynı kayıt her yüklemede aynı dünyayı kurar)
  const w = new World(d.seed ?? hashSeed(`${d.campaign ?? ''}|${d.scenarioId}|${d.time}`));
  // Yeniden kurulum dünyanın bağlamında: yapıların kimlikleri ve rastgele değerleri bu dünyadan
  return w.run(() => restore(w, d));
}

function restore(w: World, d: SaveData): World {
  w.mapId = d.mapId;
  w.mapSize = d.mapSize ?? MAP_BASE;
  w.time = d.time;
  w.playTime = d.playTime ?? d.time;
  w.playerTeam = d.playerTeam;
  w.playerName = d.playerName;
  w.setup = d.setup ? { ...d.setup } : null;
  w.taxi = !!d.setup;
  w.winner = d.winner ?? null;
  w.rules = d.rules ? structuredClone(d.rules) : null;
  w.campaignId = d.campaign ?? '';
  w.personnelEnabled = d.personnelEnabled;
  w.economyEnabled = d.economyEnabled;
  for (const ts of d.teams) {
    const t = w.addTeam(ts.name, ts.color, [], ts.ai);
    t.flightCounter = ts.flightCounter;
    if (ts.shield) t.shield = true;
    if (typeof ts.awayAt === 'number') t.awayAt = ts.awayAt;
    const r = t.research;
    r.done.clear();
    for (const id of ts.research.done) r.done.add(id);
    // Artık olmayan araştırma (erken erişimin radar sistemleri, 12-10'da kaldırıldı) sıradan düşer, sürüyorsa parası döner
    let refund = 0;
    for (const k of SLOT_ORDER) {
      const sl = ts.research.slots[k];
      if (!sl) continue;
      const cur = sl.current && TECH_BY_ID[sl.current.id] ? sl.current : null;
      if (sl.current && !cur) refund += sl.current.paid;
      r.slots[k].current = cur ? { ...cur } : null;
      r.slots[k].queue.length = 0;
      r.slots[k].queue.push(...sl.queue.filter((id) => TECH_BY_ID[id]));
    }
    r.moveOldDefenseJobs();
    r.points = ts.research.points;
    r.totalPoints = ts.research.totalPoints;
    r.version++;
    t.personnel.people = ts.people;
    t.personnel.capacity = ts.capacity;
    t.personnel.recruit = ts.recruit;
    t.personnel.reserved = 0;
    t.money = ts.money + refund;
    t.gunStock = ts.gunStock ? { ...ts.gunStock } : {};
    t.gunLoading = ts.gunLoading ? ts.gunLoading.map((e) => ({ ...e })) : [];
    t.ledger.push(...ts.ledger);
    t.earned = ts.earned;
    t.spent = ts.spent;
    t.kills = ts.kills ?? 0;
    t.peakFleet = ts.peakFleet ?? 0;
    t.typeStats = {};
    for (const [k, v] of Object.entries(ts.typeStats ?? {})) if (Array.isArray(v)) t.typeStats[k] = [Number(v[0]) || 0, Number(v[1]) || 0];
    t.eliminated = ts.eliminated ?? false;
    t.lastStand = ts.lastStand ?? null;
    t.flow = ts.flow ? { ...ts.flow } : {};
    if (ts.sandbox) t.sandbox = { ...ts.sandbox };
    if (ts.nation) {
      t.nation = ts.nation;
      t.research.setNation(ts.nation);
    }
  }
  let maxAirframe = 0;
  for (const o of d.structures) {
    const def = STRUCTURE_DEFS[o.kind];
    const pos = new Vector3(o.pos[0], o.pos[1], o.pos[2]);
    // Taban düzleştirmesi (inşaattakiler dahil: inşaat başlarken düzleştirilmişti)
    flattenStructure(o.kind, pos.x, pos.z, o.heading, pos.y);
    const s = new Structure(o.team, o.kind, o.name, pos, o.heading, o.build >= 1, o.id);
    s.build = o.build;
    // Bina canları değişince eski kayıttaki can orana göre taşınır (sağlam ev %33 hasarlı görünmesin)
    const savedMax = o.maxHp ?? LEGACY_MAX_HP[o.kind] ?? def.hp;
    s.hp = Math.min(s.maxHp, (o.hp * s.maxHp) / savedMax);
    s.attachedTo = o.attachedTo;
    // Derin ocağın damarı en az orta: kuraldan önce (2 Ocak 2027) zayıf damara kurulmuş derin ocak tabana çıkar
    s.richness = o.kind === 'deepmine' && o.richness < DEEP_MIN ? deepFloor(o.richness) : o.richness;
    s.deepen = o.deepen ? { ...o.deepen } : null;
    s.earned = o.earned;
    s.repairing = o.repairing ?? false;
    s.lastHit = o.lastHit ?? -Infinity;
    if (s.airbase && o.airbase) {
      const ab = s.airbase;
      for (const af of o.airbase.inventory) {
        ab.inventory.push({ ...af });
        maxAirframe = Math.max(maxAirframe, af.id);
      }
      for (const u of o.airbase.upgrades) ab.upgrades.add(u);
      ab.job = o.airbase.job ? { ...o.airbase.job } : null;
      ab.runwayDamage = o.airbase.runwayDamage;
      ab.craters.push(...o.airbase.craters);
      Object.assign(ab.alert, o.airbase.alert, { cooldown: 0 });
      ab.lostCount = o.airbase.lostCount;
    }
    if (s.aa && o.aa) {
      const aa = s.aa;
      aa.level = o.aa.level;
      aa.mounts.length = 0;
      o.aa.weapons.forEach((wpn, i) => {
        aa.addMount(wpn, o.aa?.pits?.[i]);
        const left = o.aa?.installs?.[i] ?? 0;
        aa.mounts[i].install = left;
        aa.mounts[i].installTotal = left > 0 ? AA_WEAPONS[wpn].installTime : 0;
        const load = o.aa?.ammo?.[i];
        if (load && AA_WEAPONS[wpn].stock) {
          aa.mounts[i].rounds = Math.max(0, Math.min(AA_WEAPONS[wpn].mag, load.n));
          aa.mounts[i].fill = load.fill;
          aa.mounts[i].empty = load.empty || load.n <= 0;
        }
      });
      aa.sensors.clear();
      for (const sn of o.aa.sensors) aa.sensors.add(sn);
      aa.job = o.aa.job ? { ...o.aa.job } : null;
      aa.crew = o.aa.crew;
      aa.shotsFired = o.aa.shotsFired;
      aa.hits = o.aa.hits ?? 0;
      aa.kills = o.aa.kills ?? 0;
    }
    if (s.radar && o.radar) s.radar.level = o.radar.level ?? (o.radar.set && o.radar.set !== 'freya' ? 2 : 1);
    if (s.fire && o.fire) {
      s.fire.level = o.fire.level;
      s.fire.job = o.fire.job ? { ...o.fire.job } : null;
      s.fire.repaired = o.fire.repaired;
    }
    if (s.factory && o.factory) {
      s.factory.queue.push(...o.factory.queue.map((q) => ({ ...q })));
      s.factory.repeat = o.factory.repeat;
      s.factory.deliverTo = o.factory.to ?? null;
      s.factory.gunQueue.push(...(o.factory.guns ?? []).map((q) => ({ ...q })));
    }
    w.structures.push(s);
  }
  reserveAirframeIds(maxAirframe);
  if (d.roads) {
    for (const [id, team, ax, az, bx, bz] of d.roads) w.addRoad(team, ax, az, bx, bz, id);
    w.roadRules = d.roadRules ?? false;
  } else if (d.setup) {
    // Yolsuz eski harekât kaydı: ayakta kalan her tarafa üssünün yakınında bedava belediye ve ana cadde. Eski evler
    // yerinde kalır; yeni evler yola dizilir
    for (const t of w.teams) {
      const base = w.airbasesOf(t.id)[0];
      if (!t.eliminated && base) foundTown(w, t.id, base, 0);
    }
    w.roadRules = true;
  }
  for (const c of d.commanders) {
    const cm = new Commander(c.team, { ...c.opts });
    cm.loadState(c.state);
    w.commanders.push(cm);
  }
  w.market.offers.push(...d.market.offers.map((o) => ({ ...o })));
  w.market.nextRefresh = d.market.nextRefresh;
  w.market.nextId = d.market.nextId;
  for (const [k, v] of d.nameCounters) w.nameCounters.set(k, v);
  w.logs.push(...d.logs);
  if (d.missionReports) w.missionReports.push(...d.missionReports);
  for (const [k, v] of d.missionTally ?? []) w.missionTally.set(k, { ...v });
  for (const s of d.standing ?? []) w.standing.push(loadStanding(s, d.time));
  w.nextStandingId = Math.max(1, ...w.standing.map((s) => s.id + 1));
  for (const h of d.history ?? []) w.missionHistory.push(loadHistory(h));
  // Bakım personeli kuralından önceki harekât kaydı: her tarafa eksik konut bedava (campaign.ts maintHousing); oyuncuya
  // oyun bir kez söyler (game.ts applySave). Ad sayaçları ve günlük yüklendikten sonra: yeni evlerin adı çakışmasın
  if (!d.maintRule && d.setup && d.personnelEnabled) {
    for (const t of w.teams) {
      const g = maintHousing(w, t.id);
      if (t.id === w.playerTeam) w.maintGift = g;
      if (g.buildings > 0) {
        w.log(L(`Bakım personeli kuralı: filo için ${g.buildings} konut (${g.people} kişi) bedava kuruldu`, `Ground crew rule: ${count(g.buildings, 'home')} (${g.people} people) built for the fleet for free`), t.id, 'build');
      }
    }
  }
  // Kimlik sayaçları ve üretecin durumu kayıt anındaki gibi (yeniden kurulan yapılar sayacı zaten kimliklerinin üstüne çıkardı)
  if (d.ids) for (const k of Object.keys(w.ids) as (keyof SimIds)[]) w.ids[k] = Math.max(w.ids[k], d.ids[k] ?? 1);
  if (d.rng?.length === 4) w.rng.setState(d.rng);
  if (d.timers) w.setTimerState(d.timers);
  return w;
}
