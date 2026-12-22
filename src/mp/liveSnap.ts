// Canlı anlık kayıt (2026-12-20, çok oyunculu izleme): dünyanın kayıpsız kopyası. Oda kaydı ve eşitleme kaydı (sim/save.ts) havadaki
// kolları, mermileri ve pilotların aklını saklamaz: o kayıttan kurulan dünya oynayanlarınkinden ayrılır. Lobide oyunu izleyen cihaz
// ise oynayanlarla bit bit aynı dünyayı yürütmeli (o anki savaş, gece ve gündüz; sonra "Oyuna katıl" yeniden yüklemesiz). Bu yüzden
// dünyanın nesne çizgesinin kendisi yazılır: her nesne bir kez (paylaşılan ve döngülü bağlar kimlikle), sınıflar listeden
// (CLASSES), modül sabitleri (uçak tanımları, yükler, mermi kuşakları…) kimlikleriyle kalsın diye yollarıyla. Sayılar tam bitleriyle
// (JSON en kısa gidiş-dönüş biçimi; -0, NaN, sonsuz ayrı), anahtar ve öğe sırası aynen. Çizgenin dışındaki durum da taşınır: arazi
// düzleştirmeleri (terrain.ts) ve botların akın belleği (commander.ts). İşlevler (araştırmanın ödeme bağları) yeniden bağlanır.
// Tanınmayan sınıf ya da değer hata verir: yanlış dünya kurmaktansa izleme kurulmaz. Denetim: scratchpad izle/canli_ikiz.ts (aynı
// süreçte A ve kopyası B saatlerce aynı özetle yürür).

import { Euler, Matrix4, Quaternion, Vector3 } from 'three';
import { World } from '../sim/world';
import { Aircraft } from '../sim/aircraft/aircraft';
import { Brain } from '../sim/ai/brain';
import { FlightGroup } from '../sim/ai/flightGroup';
import { Commander, raidMemoryOf, setRaidMemory, type RaidMemory } from '../sim/commander';
import { TeamIntel } from '../sim/intel';
import { Rng, noteWorld } from '../sim/rng';
import { SantaSky } from '../sim/santa';
import { Airbase } from '../sim/structures/airbase';
import { AASite } from '../sim/structures/airDefense';
import { Factory } from '../sim/structures/factory';
import { FireStation } from '../sim/structures/fireStation';
import { RadarSite } from '../sim/structures/radar';
import { Structure } from '../sim/structures/structure';
import { Research } from '../sim/tech';
import { applyTerrainEdits, captureTerrainEdits, terrainEdits } from '../sim/terrain';
import * as atmosphere from '../sim/atmosphere';
import * as campaign from '../sim/campaign';
import * as commander from '../sim/commander';
import * as daylight from '../sim/daylight';
import * as economy from '../sim/economy';
import * as eras from '../sim/eras';
import * as intel from '../sim/intel';
import * as mapData from '../sim/mapData';
import * as maps from '../sim/maps';
import * as missionResult from '../sim/missionResult';
import * as mods from '../sim/mods';
import * as nationTech from '../sim/nationTech';
import * as nations from '../sim/nations';
import * as roads from '../sim/roads';
import * as santa from '../sim/santa';
import * as standing from '../sim/standing';
import * as tech from '../sim/tech';
import * as world from '../sim/world';
import * as aaEvade from '../sim/ai/aaEvade';
import * as flightGroup from '../sim/ai/flightGroup';
import * as formation from '../sim/ai/formation';
import * as levelBomb from '../sim/ai/levelBomb';
import * as missions from '../sim/ai/missions';
import * as aero from '../sim/aircraft/aero';
import * as ammo from '../sim/aircraft/ammo';
import * as flightModel from '../sim/aircraft/flightModel';
import * as specs from '../sim/aircraft/specs';
import * as stores from '../sim/aircraft/stores';
import * as aaWeapons from '../sim/structures/aaWeapons';
import * as airDefense from '../sim/structures/airDefense';
import * as airbase from '../sim/structures/airbase';
import * as factory from '../sim/structures/factory';
import * as fireStation from '../sim/structures/fireStation';
import * as radar from '../sim/structures/radar';
import * as structure from '../sim/structures/structure';

/** Biçim sürümü: değişirse eski istemcinin kaydı açılmaz (izleme kurulmaz, oyun etkilenmez). */
const VERSION = 1;

/** Dünyada bulunabilen sınıflar (sırası biçimin parçası: sona eklenir). */
const CLASSES: readonly (abstract new (...a: never[]) => object)[] = [
  World, Aircraft, Brain, FlightGroup, Commander, TeamIntel, Rng, SantaSky, Airbase, AASite, Factory, FireStation, RadarSite,
  Structure, Research, Vector3, Quaternion, Matrix4, Euler,
];

const TYPED = {
  Float64Array, Float32Array, Int32Array, Uint32Array, Int16Array, Uint16Array, Int8Array, Uint8Array, Uint8ClampedArray,
} as const;
type TypedName = keyof typeof TYPED;

/** Modül sabitlerinin arandığı modüller (ad → modül; adlar yolun ilk parçası). */
const MODULES: Record<string, object> = {
  atmosphere, campaign, commander, daylight, economy, eras, intel, mapData, maps, missionResult, mods, nationTech, nations, roads,
  santa, standing, tech, world, aaEvade, flightGroup, formation, levelBomb, missions, aero, ammo, flightModel, specs, stores,
  aaWeapons, airDefense, airbase, factory, fireStation, radar, structure,
};

/** Yolun parçası: özellik adı ya da dizideki yer; Map ve Set için kaçıncı öğe. */
type Seg = string | number | { m: number } | { s: number };

interface Rect { i0: number; j0: number; i1: number; j1: number }

export interface LiveSnap {
  v: number;
  mapId: string;
  mapSize: number;
  /** Modül sabitlerinin yolları. */
  c: Seg[][];
  /** Nesnelerin anahtar dizileri (aynı biçimdeki nesneler paylaşır). */
  k: string[][];
  /** Nesneler kimlik sırasıyla; ilki dünya. */
  o: unknown[][];
  /** Arazi düzleştirmeleri: bölgeler ve oradaki yükseklikler (Float32, base64). */
  t: { r: Rect[]; v: string[] };
  /** Botların akın belleği, taraf sırasıyla (kodlanmış değer). */
  m: unknown[];
}

// Nesne türleri (o[i][0])
const PLAIN = 0;
const CLASS = 1;
const ARRAY = 2;
const MAP = 3;
const SET = 4;
const TYPEDARR = 5;
const VEC = 6;
const BARE = 7;

function b64(bytes: Uint8Array): string {
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

function unb64(text: string): Uint8Array {
  const s = atob(text);
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out;
}

/** Modül sabitleri havuzu: nesne → yol (ilk görüldüğü). Kayıt anında kurulur (haritanın bilgileri haritayla değişir). */
function constPool(): Map<object, Seg[]> {
  const pool = new Map<object, Seg[]>();
  const queue: [unknown, Seg[]][] = [];
  for (const name of Object.keys(MODULES).sort()) {
    const mod = MODULES[name] as Record<string, unknown>;
    for (const k of Object.keys(mod)) queue.push([mod[k], [name, k]]);
  }
  for (let q = 0; q < queue.length; q++) {
    const [v, path] = queue[q];
    if (v === null || typeof v !== 'object' || pool.has(v)) continue;
    pool.set(v, path);
    if (ArrayBuffer.isView(v)) continue;
    if (v instanceof Map) {
      let i = 0;
      for (const x of v.values()) queue.push([x, [...path, { m: i++ }]]);
    } else if (v instanceof Set) {
      let i = 0;
      for (const x of v) queue.push([x, [...path, { s: i++ }]]);
    } else if (Array.isArray(v)) {
      for (let i = 0; i < v.length; i++) queue.push([v[i], [...path, i]]);
    } else {
      for (const k of Object.keys(v)) queue.push([(v as Record<string, unknown>)[k], [...path, k]]);
    }
  }
  return pool;
}

function resolve(path: Seg[]): object {
  let cur: unknown = MODULES[path[0] as string];
  for (let i = 1; i < path.length && cur != null; i++) {
    const seg = path[i];
    if (typeof seg === 'object') {
      const list = 'm' in seg ? [...(cur as Map<unknown, unknown>).values()] : [...(cur as Set<unknown>)];
      cur = list['m' in seg ? seg.m : seg.s];
    } else cur = (cur as Record<string | number, unknown>)[seg];
  }
  if (cur === null || typeof cur !== 'object') throw new Error(`canlı kayıt: sabit bulunamadı ${JSON.stringify(path)}`);
  return cur;
}

/** Dünyanın kayıpsız kopyası. Tur arasında çağrılır (adımın ortasında değil). */
export function liveSnapshot(w: World): LiveSnap {
  const pool = constPool();
  const consts: Seg[][] = [];
  const constIx = new Map<object, number>();
  const shapes: string[][] = [];
  const shapeIx = new Map<string, number>();
  const list: object[] = [];
  const ids = new Map<object, number>();

  const ref = (o: object): string => {
    const path = pool.get(o);
    if (path) {
      let c = constIx.get(o);
      if (c === undefined) {
        c = consts.length;
        consts.push(path);
        constIx.set(o, c);
      }
      return `c${c}`;
    }
    let id = ids.get(o);
    if (id === undefined) {
      id = list.length;
      ids.set(o, id);
      list.push(o);
    }
    return `r${id}`;
  };
  const enc = (v: unknown): unknown => {
    switch (typeof v) {
      case 'number':
        if (v !== v) return 'n';
        if (v === Infinity) return 'i';
        if (v === -Infinity) return 'j';
        return v === 0 && 1 / v < 0 ? 'z' : v;
      case 'string':
        return `s${v}`;
      case 'boolean':
        return v;
      case 'undefined':
        return 'u';
      case 'function':
        return 'F';
      case 'object':
        return v === null ? null : ref(v);
      default:
        throw new Error(`canlı kayıt: yazılamayan değer (${typeof v})`);
    }
  };
  const shape = (keys: string[]): number => {
    const key = keys.join('\u0000');
    let s = shapeIx.get(key);
    if (s === undefined) {
      s = shapes.length;
      shapes.push(keys);
      shapeIx.set(key, s);
    }
    return s;
  };

  const entry = (o: object): unknown[] => {
    if (Array.isArray(o)) {
      if (Object.getPrototypeOf(o) !== Array.prototype) throw new Error('canlı kayıt: dizi alt sınıfı');
      const e: unknown[] = [ARRAY];
      for (let j = 0; j < o.length; j++) e.push(j in o ? enc(o[j]) : 'h');
      return e;
    }
    if (o instanceof Map) {
      const e: unknown[] = [MAP];
      for (const [k, v] of o) e.push(enc(k), enc(v));
      return e;
    }
    if (o instanceof Set) {
      const e: unknown[] = [SET];
      for (const v of o) e.push(enc(v));
      return e;
    }
    if (ArrayBuffer.isView(o)) {
      const v: ArrayBufferView = o;
      const ctor: unknown = v.constructor;
      const name = v.constructor.name as TypedName;
      if (!(name in TYPED) || TYPED[name] !== ctor) throw new Error(`canlı kayıt: tanınmayan dizi ${v.constructor.name}`);
      return [TYPEDARR, name, b64(new Uint8Array(v.buffer, v.byteOffset, v.byteLength))];
    }
    const proto = Object.getPrototypeOf(o) as object | null;
    const keys = Object.keys(o);
    if (proto === Vector3.prototype && keys.length === 3 && keys[0] === 'x' && keys[1] === 'y' && keys[2] === 'z') {
      const v = o as Vector3;
      return [VEC, enc(v.x), enc(v.y), enc(v.z)];
    }
    let e: unknown[];
    if (proto === Object.prototype) e = [PLAIN, shape(keys)];
    else if (proto === null) e = [BARE, shape(keys)];
    else {
      const cls = CLASSES.indexOf((proto as { constructor: abstract new (...a: never[]) => object }).constructor);
      if (cls < 0) throw new Error(`canlı kayıt: tanınmayan sınıf ${(proto as { constructor?: { name?: string } }).constructor?.name ?? '?'}`);
      e = [CLASS, cls, shape(keys)];
    }
    const rec = o as Record<string, unknown>;
    for (const k of keys) {
      // Oyunun bağladıkları dünyaya ait değil: görsel olaylar (çizim tüketir) ve günlük görev dinleyicisi
      if (o === w && k === 'events') e.push(enc([]));
      else if (o === w && k === 'quest') e.push(null);
      else e.push(enc(rec[k]));
    }
    return e;
  };
  const out: unknown[][] = [];
  const drain = (): void => {
    for (let i = out.length; i < list.length; i++) out.push(entry(list[i]));
  };
  ref(w);
  drain();
  // Çizgenin dışındakiler: botların akın belleği (nesneleri listenin sonuna eklenir) ve arazi düzleştirmeleri
  const raid = w.teams.map((t) => {
    const m = raidMemoryOf(t);
    return m ? enc(m) : null;
  });
  drain();
  const edits = captureTerrainEdits();
  return {
    v: VERSION, mapId: w.mapId, mapSize: w.mapSize, c: consts, k: shapes, o: out,
    t: { r: edits.rects, v: edits.values.map((a) => b64(new Uint8Array(a.buffer, a.byteOffset, a.byteLength))) },
    m: raid,
  };
}

/** Sınıfın zincirinde bu anahtar için erişimci var mı (varsa değer tanımlanarak yazılır, kurucu alanı gibi). */
function accessorIn(proto: object | null, key: string): boolean {
  for (let p = proto; p && p !== Object.prototype; p = Object.getPrototypeOf(p) as object | null) {
    const d = Object.getOwnPropertyDescriptor(p, key);
    if (d) return !!(d.get || d.set);
  }
  return false;
}

/** Canlı kayıttan dünya. Haritası yüklü olmalı (terrain.loadMap). Eski dünyanın arazi düzleştirmeleri geri alınır. */
export function reviveLive(d: LiveSnap): World {
  if (!d || d.v !== VERSION) throw new Error('canlı kayıt: sürüm uymuyor');
  const consts = d.c.map(resolve);
  const objs: object[] = d.o.map((e) => {
    switch (e[0]) {
      case PLAIN: return {};
      case BARE: return Object.create(null) as object;
      case CLASS: {
        const C = CLASSES[e[1] as number];
        if (!C) throw new Error('canlı kayıt: sınıf yok');
        return Object.create(C.prototype as object) as object;
      }
      case ARRAY: return [];
      case MAP: return new Map();
      case SET: return new Set();
      case TYPEDARR: {
        const C = TYPED[e[1] as TypedName] as (typeof TYPED)[TypedName] | undefined;
        if (!C) throw new Error('canlı kayıt: dizi türü yok');
        const bytes = unb64(e[2] as string);
        const Make = C as unknown as new (buffer: ArrayBufferLike, offset: number, length: number) => object;
        return new Make(bytes.buffer, 0, bytes.byteLength / C.BYTES_PER_ELEMENT);
      }
      case VEC: return new Vector3();
      default: throw new Error('canlı kayıt: bilinmeyen nesne');
    }
  });
  const dec = (v: unknown): unknown => {
    if (typeof v !== 'string') return v;
    switch (v.charCodeAt(0)) {
      case 115: return v.slice(1); // s
      case 114: return objs[Number(v.slice(1))]; // r
      case 99: return consts[Number(v.slice(1))]; // c
      case 122: return -0; // z
      case 110: return NaN; // n
      case 105: return Infinity; // i
      case 106: return -Infinity; // j
      case 117: return undefined; // u
      case 70: return undefined; // F: işlev, sonra bağlanır
      default: throw new Error('canlı kayıt: bilinmeyen değer');
    }
  };
  const define = new Map<string, boolean[]>();
  d.o.forEach((e, i) => {
    const o = objs[i];
    switch (e[0]) {
      case ARRAY: {
        const a = o as unknown[];
        for (let j = 1; j < e.length; j++) if (e[j] !== 'h') a[j - 1] = dec(e[j]);
        a.length = e.length - 1;
        return;
      }
      case MAP: {
        const m = o as Map<unknown, unknown>;
        for (let j = 1; j < e.length; j += 2) m.set(dec(e[j]), dec(e[j + 1]));
        return;
      }
      case SET: {
        const s = o as Set<unknown>;
        for (let j = 1; j < e.length; j++) s.add(dec(e[j]));
        return;
      }
      case TYPEDARR:
        return;
      case VEC: {
        const v = o as Vector3;
        v.x = dec(e[1]) as number;
        v.y = dec(e[2]) as number;
        v.z = dec(e[3]) as number;
        return;
      }
    }
    const cls = e[0] === CLASS;
    const keys = d.k[(cls ? e[2] : e[1]) as number];
    const at = cls ? 3 : 2;
    const rec = o as Record<string, unknown>;
    let def: boolean[] | undefined;
    if (cls) {
      const key = `${e[1] as number}:${e[2] as number}`;
      def = define.get(key);
      if (!def) {
        def = keys.map((k) => accessorIn(Object.getPrototypeOf(o) as object, k));
        define.set(key, def);
      }
    }
    for (let j = 0; j < keys.length; j++) {
      const k = keys[j];
      const v = dec(e[at + j]);
      if (k === '__proto__' || def?.[j]) Object.defineProperty(o, k, { value: v, writable: true, enumerable: true, configurable: true });
      else rec[k] = v;
    }
  });
  const w = objs[0] as World;
  if (!(w instanceof World)) throw new Error('canlı kayıt: dünya yok');
  noteWorld(w);
  // Arazi: eski dünyanın düzleştirmeleri gider, bu dünyanınkiler gelir; çizim iki bölgeyi de yeniler
  const old = captureTerrainEdits().rects;
  applyTerrainEdits({ rects: d.t.r.map((r) => ({ ...r })), values: d.t.v.map((s) => new Float32Array(unb64(s).buffer)) });
  terrainEdits.dirty.push(...old, ...d.t.r.map((r) => ({ ...r })));
  d.m.forEach((m, i) => {
    const t = w.teams[i];
    if (t && m !== null) setRaidMemory(t, dec(m) as RaidMemory);
  });
  for (const t of w.teams) w.bindTeam(t);
  return w;
}
