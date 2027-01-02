// Oyuncu komutları (2026-12-20, çok oyunculu kilit adımın ilk basamağı): oyuncunun dünyayı değiştiren her işi düz veri olarak
// buradan geçer. Bütün istemciler aynı 60 Hz simülasyonu yürütür; ağdan yalnız komutlar gider ve her istemcide aynı adımda
// `runCommand` ile çalışır. Komut JSON'a yazılabilir: nesneleri kimlikle anar (yapı, üs, kol, uçak, gövde, yol, teklif), yalnız konum,
// sayı ve kısa metin taşır. İstemcinin yerel durumuna (kamera, seçim, ayarlar, world.playerTeam, cihaz saati) bakmaz: tarafı çağıran
// verir. Bayat ya da geçersiz komut (nesne yok, başkasının, veri bozuk, kural izin vermiyor) hiçbir şeyi değiştirmeden reddedilir: her
// denetim değişiklikten önce yapılır. Tek oyunculuda game.issue komutu hemen çalıştırır, arayüz sonucu eskisi gibi alır.

import { Vector3 } from 'three';
import type { LaunchGroup, SandboxKey, World } from './world';
import type { Structure, StructureKind } from './structures/structure';
import { BASE_UPGRADES, type Airbase, type BaseUpgrade } from './structures/airbase';
import { AA_WEAPONS, type AAWeaponId } from './structures/airDefense';
import { QUEUE_MAX } from './structures/factory';
import type { Aircraft } from './aircraft/aircraft';
import { SPECS, type AircraftSpec, type Loadout, type Placement } from './aircraft/specs';
import { checkPlacement, makeLoadout } from './aircraft/stores';
import { BELTS } from './aircraft/ammo';
import type { FlightGroup } from './ai/flightGroup';
import { FORMATION_NAMES } from './ai/formation';
import { MISSION_NAMES, TASK_NAMES, targetKind, type MissionPlan } from './ai/missions';
import { REPEATABLE, addHistory, addStanding, clonePlanData, stopStanding, type HistPick } from './standing';
import { TECH_BY_ID } from './tech';
import { nationOf, type NationId } from './nations';
import { canSwitch, switchCampaign } from './nationSwitch';
import { L } from '../i18n';

/** Konum [x, y, z] (m). */
export type Vec3 = [number, number, number];

/** Görev planının düz hâli: konumlar dizi (kayıttaki tekrarlanan görevle aynı biçim, standing.ts StandingSave). */
export type PlanData = Omit<MissionPlan, 'targetPos' | 'waypoints'> & { targetPos: Vec3 | null; waypoints: Vec3[] };

/** Serbest yük: askı başına mühimmat ve silah kiti (hazır yük kimliği). Yük nesnesini komut çalışırken sim kurar. */
export interface CustomLoad {
  place: Placement[];
  kit: string | null;
}

/** Görev paketindeki bir tip (LaunchGroup'un düz hâli). */
export type GroupData = Omit<LaunchGroup, 'custom'> & { custom?: CustomLoad };

/** Görev geçmişine yazılanlar (yalnız görüntü: planlayıcının "Geçmiş" penceresi aynı ayarları yeniden kurar). */
export interface HistoryData {
  force: HistPick[];
  escort: HistPick[];
  laps: number;
  /** Hedefin kalkıştaki adı. */
  target: string;
}

/** Oyuncu komutları: `op` türü ayırır. Kimlikler world.structureById, flightById, aircraftById… ile bulunur. */
export type Command =
  // İnşaat ve yapılar (heading radyan)
  | { op: 'build'; kind: StructureKind; x: number; z: number; heading: number }
  | { op: 'move'; id: number; x: number; z: number; heading: number }
  | { op: 'demolish'; id: number }
  | { op: 'road'; ax: number; az: number; bx: number; bz: number }
  | { op: 'roadRemove'; id: number }
  | { op: 'baseFactory'; base: number }
  | { op: 'repair'; id: number; on: boolean }
  | { op: 'baseUpgrade'; base: number; key: BaseUpgrade }
  | { op: 'aaJob'; id: number; key: string }
  | { op: 'fireUpgrade'; id: number }
  | { op: 'deepenMine'; id: number }
  | { op: 'installGun'; id: number; slot: number; gun: AAWeaponId }
  /** Üssün alarm kolu: verilen alanlar değişir. */
  | { op: 'alert'; base: number; enabled?: boolean; spec?: string; count?: number }
  // Üretim (factory: fabrika yapısının kimliği)
  | { op: 'orderAircraft'; factory: number; spec: string; n: number }
  /** Bu türün siparişini iptal et: index o türü gösteriyorsa o sıra, yoksa en sondaki. */
  | { op: 'cancelOrder'; factory: number; spec: string; index?: number }
  | { op: 'cancelAllOrders'; factory: number }
  | { op: 'orderGun'; factory: number; gun: AAWeaponId; n: number }
  | { op: 'cancelGun'; factory: number; gun: AAWeaponId }
  /** Teslim üssü (null: bağlı olduğu üs, yoksa en yakını). */
  | { op: 'deliverTo'; factory: number; base: number | null }
  | { op: 'factoryRepeat'; factory: number; on: boolean }
  | { op: 'disposeAircraft'; spec: string; n: number }
  | { op: 'disposeGun'; gun: AAWeaponId; n: number }
  // Pazar ve hazine
  | { op: 'buyOffer'; offer: number; base: number; n: number }
  | { op: 'sellAirframe'; base: number; airframe: number }
  | { op: 'refill' }
  // Araştırma
  | { op: 'research'; id: string }
  | { op: 'researchCancel'; id: string }
  // Görevler ve kollar
  | { op: 'launch'; base: number; plan: PlanData; groups: GroupData[]; escorts: GroupData[]; repeat?: boolean; history?: HistoryData }
  /** Tekrarlanan görevi durdur (standing.ts). */
  | { op: 'stopRepeat'; id: number }
  | { op: 'recall'; flight: number }
  /** Avcıya hava hedefi (ac: kendi avcımız, target: düşman uçağı). */
  | { op: 'airOrder'; ac: number; target: number }
  | { op: 'clearOrder'; ac: number }
  /** Dönüşteki avcı kolunu yeni hava hedefine çevir. */
  | { op: 'redirect'; flight: number; target: number }
  /** Saldırı koluna yeni yapı hedefi. */
  | { op: 'retarget'; flight: number; target: number }
  // Harekât
  | { op: 'sandbox'; key: SandboxKey; on: boolean }
  | { op: 'nation'; nation: NationId }
  | { op: 'nationMixed' };

export type CommandOp = Command['op'];

/** Reddin nedeni: taraf yok, veri bozuk, nesne yok (bayat), başkasının nesnesi ya da kural izin vermedi. */
export type CommandError = 'bad_team' | 'invalid' | 'not_found' | 'not_owner' | 'refused';

export interface CommandResult {
  ok: boolean;
  error?: CommandError;
  /** Oyuncuya gösterilecek neden (kuralın kendi metni; varsa). */
  reason?: string;
  /** Kurulan yapının ya da yolun kimliği. */
  id?: number;
  /** Kalkan kolların kimlikleri. */
  flights?: number[];
  /** Kaç iş oldu: sipariş, satış, iptal, dönüşten çevrilen uçak, kasaya eklenen para. */
  n?: number;
  /** Ülkeye geçiş: araştırılmış sayılan uçak ve iade edilen para. */
  planes?: number;
  refund?: number;
  /** Bildirim metni (avcıya emir). */
  text?: string;
  /** Çok oyunculu: komut gönderildi, sonucu çalıştığı adımda gelir (game.issue). */
  pending?: true;
}

/** İnşa rafındaki yapılar (ui/build.ts SHELF; yol ayrı komut). Raftan kalkmış eski türler (shops, office, depot) kurulmaz. */
const BUILD_KINDS: ReadonlySet<StructureKind> = new Set<StructureKind>([
  'airbase', 'aa', 'radar', 'factory', 'smallhouse', 'midhouse', 'house', 'apartment', 'cornershop', 'store', 'mine', 'deepmine', 'townhall', 'firestation', 'park',
]);

/** Sandbox anahtarları (ui/sandboxMatch.ts SB_KEYS). */
const SANDBOX_KEYS: readonly SandboxKey[] = ['build', 'research', 'produce', 'repair', 'supply', 'noCrew'];
const ROES: ReadonlySet<string> = new Set(['free', 'defensive', 'avoid']);
const DOCTRINES: ReadonlySet<string> = new Set(['cover', 'free']);
const SPEEDS: ReadonlySet<string> = new Set(['eco', 'cruise', 'max']);
/** Bir komutta en çok bu kadar tip, ara nokta, askı, adet (bozuk ya da kötü niyetli veri simülasyonu yormasın). */
const MAX_GROUPS = 16;
const MAX_WAYPOINTS = 16;
const MAX_PLACE = 64;
const MAX_COUNT = 1000;

// ---------------------------------------------------------------- denetim

/** Komut reddedildi: denetimler değişiklikten önce atar, runCommand yakalar. */
class Rejected {
  constructor(readonly result: CommandResult) {}
}

function reject(error: CommandError, reason?: string): never {
  throw new Rejected(reason ? { ok: false, error, reason } : { ok: false, error });
}

/** Sonlu sayı. */
const fin = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);
const within = (v: unknown, lo: number, hi: number): v is number => fin(v) && v >= lo && v <= hi;
const int = (v: unknown, lo: number, hi: number): v is number => within(v, lo, hi) && Number.isInteger(v);
const isId = (v: unknown): v is number => int(v, 0, Number.MAX_SAFE_INTEGER);
const isStr = (v: unknown, max = 64): v is string => typeof v === 'string' && v.length <= max;
const isBool = (v: unknown): v is boolean => typeof v === 'boolean';
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null;
/** Tablonun kendi anahtarı ('constructor' gibi miras adlar sayılmaz). */
const key = <K extends string>(rec: Record<K, unknown>, v: unknown): v is K => typeof v === 'string' && Object.hasOwn(rec, v);
const isVec = (v: unknown): v is Vec3 => Array.isArray(v) && v.length === 3 && v.every(fin);
const idOrNull = (v: unknown): v is number | null => v === null || isId(v);

function need(cond: unknown, error: CommandError = 'invalid'): void {
  if (!cond) reject(error);
}

/** Tarafın kendi yapısı (yıkıntı da: yıkıntıyı kaldırma gibi işler için). */
function ownStructure(w: World, team: number, id: unknown): Structure {
  if (!isId(id)) reject('invalid');
  const s = w.structureById(id);
  if (!s) reject('not_found');
  if (s.team !== team) reject('not_owner');
  return s;
}

function ownBase(w: World, team: number, id: unknown): Airbase {
  const s = ownStructure(w, team, id);
  if (!s.airbase) reject('invalid');
  return s.airbase;
}

function ownFactory(w: World, team: number, id: unknown): Structure {
  const s = ownStructure(w, team, id);
  if (!s.factory) reject('invalid');
  return s;
}

function ownFlight(w: World, team: number, id: unknown): FlightGroup {
  if (!isId(id)) reject('invalid');
  const fl = w.flightById(id);
  if (!fl) reject('not_found');
  if (fl.team !== team) reject('not_owner');
  return fl;
}

function ownAircraft(w: World, team: number, id: unknown): Aircraft {
  if (!isId(id)) reject('invalid');
  const ac = w.aircraftById(id);
  if (!ac) reject('not_found');
  if (ac.team !== team) reject('not_owner');
  return ac;
}

function anyAircraft(w: World, id: unknown): Aircraft {
  if (!isId(id)) reject('invalid');
  const ac = w.aircraftById(id);
  if (!ac) reject('not_found');
  return ac;
}

/** Dünyayı değiştiren iş yapıldıysa ok, yapılamadıysa (kural izin vermedi) refused. */
const result = (ok: boolean, extra: Omit<CommandResult, 'ok' | 'error'> = {}): CommandResult => (ok ? { ok: true, ...extra } : { ok: false, error: 'refused', ...extra });

// ---------------------------------------------------------------- görev planı

/** Görev planının düz hâli (arayüz komutu kurarken). */
export function planData(p: MissionPlan): PlanData {
  const { targetPos, waypoints, ...rest } = p;
  return { ...rest, targetPos: targetPos ? [targetPos.x, targetPos.y, targetPos.z] : null, waypoints: waypoints.map((v) => [v.x, v.y, v.z]) };
}

/** Düz plandan görev planı: her alan denetlenir, yalnız bilinen alanlar alınır. */
function planFrom(d: unknown): MissionPlan {
  if (!isObj(d)) reject('invalid');
  const p = d as Partial<PlanData>;
  need(key(MISSION_NAMES, p.type) && (p.targetPos === null || isVec(p.targetPos))
    && Array.isArray(p.waypoints) && p.waypoints.length <= MAX_WAYPOINTS && p.waypoints.every(isVec)
    && idOrNull(p.targetStructureId) && idOrNull(p.targetAircraftId) && idOrNull(p.targetFlightId) && idOrNull(p.targetBaseId)
    && within(p.altitude, 0, 20000) && isBool(p.lowLevel) && within(p.agl, 0, 5000) && SPEEDS.has(p.speed as string)
    && key(FORMATION_NAMES, p.formation) && ROES.has(p.roe as string) && DOCTRINES.has(p.doctrine as string) && isStr(p.loadoutId)
    && key(BELTS, p.belt) && within(p.fuelFrac, 0, 1) && within(p.patrolRadius, 0, 200000) && within(p.stationTime, 0, 1e6)
    && (p.laps === undefined || within(p.laps, 0, 1000)) && int(p.passes, 0, 100) && key(TASK_NAMES, p.task));
  const q = p as PlanData;
  const plan: MissionPlan = {
    type: q.type, targetPos: q.targetPos ? new Vector3(q.targetPos[0], q.targetPos[1], q.targetPos[2]) : null,
    targetStructureId: q.targetStructureId, targetAircraftId: q.targetAircraftId, targetFlightId: q.targetFlightId, targetBaseId: q.targetBaseId,
    waypoints: q.waypoints.map((v) => new Vector3(v[0], v[1], v[2])),
    altitude: q.altitude, lowLevel: q.lowLevel, agl: q.agl, speed: q.speed, formation: q.formation, roe: q.roe, doctrine: q.doctrine,
    loadoutId: q.loadoutId, belt: q.belt, fuelFrac: q.fuelFrac, patrolRadius: q.patrolRadius, stationTime: q.stationTime, passes: q.passes, task: q.task,
  };
  if (q.laps !== undefined) plan.laps = q.laps;
  return plan;
}

/** Görevin hedefi geçerli mi: bölge, düşman yapısı, düşman uçağı, kendi kolumuz (eskort) ya da kendi üssümüz (transfer). */
function checkTarget(w: World, team: number, p: MissionPlan): void {
  switch (targetKind(p.type)) {
    case 'point':
      if (!p.targetPos) reject('invalid');
      return;
    case 'structure': {
      const s = p.targetStructureId === null ? undefined : w.structureById(p.targetStructureId);
      if (!s) reject('not_found');
      if (s.team === team) reject('refused');
      return;
    }
    case 'aircraft': {
      const a = p.targetAircraftId === null ? undefined : w.aircraftById(p.targetAircraftId);
      if (!a) reject('not_found');
      if (a.team === team) reject('refused');
      return;
    }
    case 'flight': {
      const f = p.targetFlightId === null ? undefined : w.flightById(p.targetFlightId);
      if (!f) reject('not_found');
      if (f.team !== team) reject('not_owner');
      return;
    }
    case 'base': {
      const b = p.targetBaseId === null ? undefined : w.structureById(p.targetBaseId);
      if (!b?.airbase) reject('not_found');
      if (b.team !== team) reject('not_owner');
      return;
    }
  }
}

function placementFrom(v: unknown): Placement {
  if (!isObj(v)) reject('invalid');
  const p = v as Partial<Placement>;
  need(isStr(p.hp) && isStr(p.store) && int(p.n, 0, MAX_COUNT) && (p.side === undefined || p.side === 1 || p.side === -1));
  const q = p as Placement;
  return q.side ? { hp: q.hp, store: q.store, n: q.n, side: q.side } : { hp: q.hp, store: q.store, n: q.n };
}

/** Serbest yük: askı kuralları (stores.ts checkPlacement) ve araştırma tutmalı; planlayıcı da bunlarla kalkışı kapatır. */
function customFrom(spec: AircraftSpec, v: unknown, has: (id?: string) => boolean): Loadout {
  if (!isObj(v)) reject('invalid');
  const c = v as Partial<CustomLoad>;
  need(Array.isArray(c.place) && c.place.length <= MAX_PLACE && (c.kit === null || c.kit === undefined || isStr(c.kit)));
  const place = (c.place as unknown[]).map(placementFrom);
  if (!checkPlacement(spec, place, has).ok) reject('refused');
  // Planlayıcının pickLoadout'uyla aynı yük
  const kit = c.kit ? spec.loadouts.find((l) => l.id === c.kit) : undefined;
  return makeLoadout(spec, `custom:${spec.id}`, L('Serbest yük', 'Custom load'), place, kit?.replaceGuns, kit?.reqs[0]);
}

function groupFrom(v: unknown, has: (id?: string) => boolean): LaunchGroup {
  if (!isObj(v)) reject('invalid');
  const g = v as Partial<GroupData>;
  need(key(SPECS, g.specId) && int(g.count, 1, MAX_COUNT)
    && (g.loadoutId === undefined || isStr(g.loadoutId)) && (g.belt === undefined || key(BELTS, g.belt))
    && (g.formation === undefined || key(FORMATION_NAMES, g.formation)) && (g.roe === undefined || ROES.has(g.roe))
    && (g.fuelFrac === undefined || within(g.fuelFrac, 0, 1)) && (g.split === undefined || g.split === null || int(g.split, 0, MAX_COUNT)));
  const d = g as GroupData;
  const out: LaunchGroup = { specId: d.specId, count: d.count };
  if (d.loadoutId !== undefined) out.loadoutId = d.loadoutId;
  if (d.belt !== undefined) out.belt = d.belt;
  if (d.formation !== undefined) out.formation = d.formation;
  if (d.roe !== undefined) out.roe = d.roe;
  if (d.custom !== undefined) out.custom = customFrom(SPECS[d.specId], d.custom, has);
  if (d.fuelFrac !== undefined) out.fuelFrac = d.fuelFrac;
  if (d.split !== undefined) out.split = d.split;
  return out;
}

function histPickFrom(v: unknown): HistPick {
  if (!isObj(v)) reject('invalid');
  const p = v as Partial<HistPick>;
  need(key(SPECS, p.specId) && int(p.count, 0, MAX_COUNT) && isStr(p.loadoutId) && isStr(p.belt) && isStr(p.formation) && isBool(p.manual)
    && (p.custom === null || (Array.isArray(p.custom) && p.custom.length <= MAX_PLACE)) && (p.kit === null || isStr(p.kit))
    && (p.split === null || within(p.split, 0, MAX_COUNT)) && fin(p.fuel) && isBool(p.fuelAuto));
  const x = p as HistPick;
  return {
    specId: x.specId, count: x.count, loadoutId: x.loadoutId, belt: x.belt, formation: x.formation, manual: x.manual,
    custom: x.custom ? x.custom.map(placementFrom) : null, kit: x.kit, split: x.split, fuel: x.fuel, fuelAuto: x.fuelAuto,
  };
}

function historyFrom(v: unknown): HistoryData {
  if (!isObj(v)) reject('invalid');
  const h = v as Partial<HistoryData>;
  need(Array.isArray(h.force) && h.force.length <= MAX_GROUPS && Array.isArray(h.escort) && h.escort.length <= MAX_GROUPS
    && within(h.laps, 0, 1000) && isStr(h.target, 200));
  return { force: (h.force as unknown[]).map(histPickFrom), escort: (h.escort as unknown[]).map(histPickFrom), laps: h.laps as number, target: h.target as string };
}

/** Görev kalkışı (planlayıcı): paket kalkar; istenirse görev geçmişine yazılır ve tekrarlanan görev olur. */
function launch(w: World, team: number, c: Extract<Command, { op: 'launch' }>): CommandResult {
  const base = ownBase(w, team, c.base);
  const plan = planFrom(c.plan);
  checkTarget(w, team, plan);
  const research = w.teams[team].research;
  const has = (id?: string) => research.has(id);
  need(Array.isArray(c.groups) && c.groups.length > 0 && c.groups.length <= MAX_GROUPS);
  need(c.escorts === undefined || (Array.isArray(c.escorts) && c.escorts.length <= MAX_GROUPS));
  need(c.repeat === undefined || isBool(c.repeat));
  const groups = c.groups.map((g) => groupFrom(g, has));
  const escorts = (c.escorts ?? []).map((g) => groupFrom(g, has));
  const hist = c.history === undefined ? null : historyFrom(c.history);
  const flights = w.launchPackage(base, plan, groups, escorts);
  if (!flights.length) return result(false, { flights: [] });
  const repeat = !!c.repeat && REPEATABLE.has(plan.type);
  if (hist && plan.type !== 'ferry') {
    addHistory(w, {
      team, baseId: base.s.id, time: w.time, played: w.playTime, plan: clonePlanData(plan), force: hist.force, escort: hist.escort,
      laps: hist.laps, repeat, flights: flights.map((f) => f.name), targetName: hist.target,
    });
  }
  if (repeat) addStanding(w, base.s.id, plan, groups, escorts, flights.map((f) => f.id), team);
  return { ok: true, flights: flights.map((f) => f.id) };
}

// ---------------------------------------------------------------- çalıştırma

/**
 * Komutu `team` tarafı adına çalıştır. Tek oyunculuda game.issue hemen çağırır; çok oyunculuda her istemci aynı adımda aynı sırayla
 * çağırır. Reddedilen komut dünyaya dokunmaz.
 */
export function runCommand(w: World, team: number, cmd: Command): CommandResult {
  if (!Number.isInteger(team) || !w.teams[team]) return { ok: false, error: 'bad_team' };
  if (!isObj(cmd) || typeof cmd.op !== 'string') return { ok: false, error: 'invalid' };
  try {
    return exec(w, team, cmd);
  } catch (e) {
    if (e instanceof Rejected) return e.result;
    throw e;
  }
}

function exec(w: World, team: number, c: Command): CommandResult {
  const t = w.teams[team];
  switch (c.op) {
    case 'build': {
      need(BUILD_KINDS.has(c.kind) && fin(c.x) && fin(c.z) && fin(c.heading));
      const s = w.placeStructure(team, c.kind, c.x, c.z, c.heading);
      return s ? { ok: true, id: s.id } : result(false);
    }
    case 'move': {
      const s = ownStructure(w, team, c.id);
      need(fin(c.x) && fin(c.z) && fin(c.heading));
      return result(w.moveStructure(s, c.x, c.z, c.heading));
    }
    case 'demolish':
      return result(w.demolishStructure(ownStructure(w, team, c.id)));
    case 'road': {
      need(fin(c.ax) && fin(c.az) && fin(c.bx) && fin(c.bz));
      const r = w.placeRoad(team, c.ax, c.az, c.bx, c.bz);
      return r ? { ok: true, id: r.id } : result(false);
    }
    case 'roadRemove':
      need(isId(c.id));
      return result(w.removeRoad(team, c.id));
    case 'baseFactory': {
      const f = w.placeBaseFactory(ownBase(w, team, c.base));
      return f ? { ok: true, id: f.id } : result(false);
    }
    case 'repair': {
      const s = ownStructure(w, team, c.id);
      need(isBool(c.on));
      return result(w.setRepair(s, c.on));
    }
    case 'baseUpgrade': {
      const b = ownBase(w, team, c.base);
      need(key(BASE_UPGRADES, c.key));
      return result(w.startBaseUpgrade(b, c.key));
    }
    case 'aaJob': {
      const s = ownStructure(w, team, c.id);
      need(s.aa && isStr(c.key));
      return result(w.startAAJob(s, c.key));
    }
    case 'fireUpgrade': {
      const s = ownStructure(w, team, c.id);
      need(s.fire);
      return result(w.startFireUpgrade(s));
    }
    case 'deepenMine':
      return result(w.startDeepen(ownStructure(w, team, c.id)));
    case 'installGun': {
      const s = ownStructure(w, team, c.id);
      need(s.aa && int(c.slot, 0, 63) && key(AA_WEAPONS, c.gun));
      return result(w.installGun(s, c.slot, c.gun));
    }
    case 'alert': {
      const b = ownBase(w, team, c.base);
      need((c.enabled === undefined || isBool(c.enabled)) && (c.count === undefined || int(c.count, 1, 4))
        && (c.spec === undefined || (key(SPECS, c.spec) && SPECS[c.spec].airDuty)));
      if (c.enabled !== undefined) b.alert.enabled = c.enabled;
      if (c.spec !== undefined) b.alert.specId = c.spec;
      if (c.count !== undefined) b.alert.count = c.count;
      return { ok: true };
    }
    case 'orderAircraft': {
      const s = ownFactory(w, team, c.factory);
      need(key(SPECS, c.spec) && int(c.n, 1, QUEUE_MAX));
      // Üretim penceresi yalnız araştırılmış uçağı sunar (ui/production.ts); world.orderAircraft araştırmaya bakmaz (botlar da onu çağırır)
      if (!SPECS[c.spec].playable || !t.research.hasAircraft(c.spec)) reject('refused');
      let n = 0;
      while (n < c.n && w.orderAircraft(s, c.spec)) n++;
      return result(n > 0, { n });
    }
    case 'cancelOrder': {
      const s = ownFactory(w, team, c.factory);
      need(key(SPECS, c.spec) && (c.index === undefined || int(c.index, 0, MAX_COUNT)));
      const q = s.factory!.queue;
      let i = c.index !== undefined && q[c.index]?.specId === c.spec ? c.index : -1;
      for (let k = q.length - 1; i < 0 && k >= 0; k--) if (q[k].specId === c.spec) i = k;
      if (i < 0) reject('not_found');
      w.cancelOrder(s, i);
      return { ok: true, n: 1 };
    }
    case 'cancelAllOrders': {
      const s = ownFactory(w, team, c.factory);
      const n = s.factory!.queue.length;
      for (let i = n - 1; i >= 0; i--) w.cancelOrder(s, i);
      return result(n > 0, { n });
    }
    case 'orderGun': {
      const s = ownFactory(w, team, c.factory);
      need(key(AA_WEAPONS, c.gun) && int(c.n, 1, QUEUE_MAX));
      let n = 0;
      while (n < c.n && w.orderGun(s, c.gun)) n++;
      return result(n > 0, { n });
    }
    case 'cancelGun': {
      const s = ownFactory(w, team, c.factory);
      need(key(AA_WEAPONS, c.gun));
      if (!s.factory!.gunQueue.some((x) => x.gun === c.gun)) reject('not_found');
      w.cancelGun(s, c.gun);
      return { ok: true, n: 1 };
    }
    case 'deliverTo': {
      const s = ownFactory(w, team, c.factory);
      const b = c.base === null ? null : ownBase(w, team, c.base);
      need(!b?.s.destroyed);
      s.factory!.deliverTo = b ? b.s.id : null;
      return { ok: true };
    }
    case 'factoryRepeat': {
      const s = ownFactory(w, team, c.factory);
      need(isBool(c.on));
      s.factory!.repeat = c.on;
      return { ok: true };
    }
    case 'disposeAircraft': {
      need(key(SPECS, c.spec) && int(c.n, 1, MAX_COUNT));
      let n = 0;
      while (n < c.n && w.disposeAircraft(team, c.spec)) n++;
      return result(n > 0, { n });
    }
    case 'disposeGun': {
      need(key(AA_WEAPONS, c.gun) && int(c.n, 1, MAX_COUNT));
      let n = 0;
      while (n < c.n && w.disposeGun(team, c.gun)) n++;
      return result(n > 0, { n });
    }
    case 'buyOffer': {
      const b = ownBase(w, team, c.base);
      need(isId(c.offer) && int(c.n, 1, 100));
      const err = w.buyOffer(team, c.offer, b, c.n);
      return err ? { ok: false, error: 'refused', reason: err } : { ok: true };
    }
    case 'sellAirframe': {
      const b = ownBase(w, team, c.base);
      need(isId(c.airframe));
      const af = b.inventory.find((x) => x.id === c.airframe);
      if (!af) reject('not_found');
      return result(w.sellAirframe(b, af));
    }
    case 'refill': {
      const add = w.refillMoney(team);
      return result(add > 0, { n: add });
    }
    case 'research': {
      need(key(TECH_BY_ID, c.id));
      t.research.enqueue(c.id);
      return result(t.research.isActive(c.id) || t.research.isQueued(c.id));
    }
    case 'researchCancel': {
      need(key(TECH_BY_ID, c.id));
      if (!t.research.isActive(c.id) && !t.research.isQueued(c.id)) reject('not_found');
      t.research.cancel(c.id);
      return { ok: true };
    }
    case 'launch':
      return launch(w, team, c);
    case 'stopRepeat': {
      need(isId(c.id));
      const o = w.standing.find((x) => x.id === c.id);
      if (!o) reject('not_found');
      if (o.team !== team) reject('not_owner');
      stopStanding(w, o.id, L('oyuncu durdurdu', 'stopped by the player'));
      return { ok: true };
    }
    case 'recall':
      w.recallFlight(ownFlight(w, team, c.flight));
      return { ok: true };
    case 'airOrder': {
      const ac = ownAircraft(w, team, c.ac);
      const e = anyAircraft(w, c.target);
      if (!w.canOrder(ac) || e.team === ac.team || !e.airborne) reject('refused');
      return { ok: true, text: w.orderAirTarget(ac, e) };
    }
    case 'clearOrder':
      return result(w.clearAirOrder(ownAircraft(w, team, c.ac)));
    case 'redirect': {
      const fl = ownFlight(w, team, c.flight);
      const e = anyAircraft(w, c.target);
      const n = w.redirectFlight(fl, e);
      return n > 0 ? { ok: true, n } : { ok: false, error: 'refused', reason: w.redirectBlock(fl, e) ?? undefined, n: 0 };
    }
    case 'retarget': {
      const fl = ownFlight(w, team, c.flight);
      need(isId(c.target));
      const s = w.structureById(c.target);
      if (!s) reject('not_found');
      return result(w.retargetStrike(fl, s));
    }
    case 'sandbox': {
      need(SANDBOX_KEYS.includes(c.key) && isBool(c.on));
      if (!t.sandbox) reject('refused');
      t.sandbox[c.key] = c.on;
      return { ok: true };
    }
    case 'nation': {
      need(nationOf(c.nation));
      if (!canSwitch(w, team)) reject('refused');
      const r = switchCampaign(w, team, c.nation);
      return { ok: true, planes: r.planes, refund: r.refund };
    }
    case 'nationMixed':
      if (!w.setup) reject('refused');
      w.setup.mixed = true;
      return { ok: true };
    default:
      return { ok: false, error: 'invalid' };
  }
}
