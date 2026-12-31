// İşçi: haritanın bir satır diliminin yüksekliklerini ve arazi örtüsünü üretir (mapLoad.ts). terrain.ts'i içe aktarmaz
// (yalnız saf hesap modülleri): ana iş parçacığındaki tek seferlik üretimle aynı işlevler, aynı sonuç.
//
// Harita deposu (2026-12-31): üretilen dilimler cihazda (IndexedDB) da saklanır; oyun sonraki açılışta haritayı yeniden üretmez, okur
// (zayıf telefonda saniyeler sürüyor ve ısıtıyordu). Deponun sürümü bu işçinin dosya adıdır: üretimin kodu değişince adı da değişir,
// eski harita okunmaz. Dilim başına özet tutulur; tutmayan ya da eksik harita yok sayılır ve yeniden üretilir.

import { MAP_BASE, MAP_HALF, TEAM_SITES } from '../sim/mapData';
import { mapById } from '../sim/maps';
import { TERRAIN_N, TERRAIN_W, fillRows, prepareMap } from '../sim/terrainGen';
import { type LandcoverGrids, fillLandcover } from './landcoverGen';

/** make: dilimi üret (keep: depoya da yaz). load: haritayı depodan oku, dilim dilim yolla. end: yazmalar bitsin. seal: harita tamam, eskileri sil. */
export type MapJob =
  | { op: 'make'; id: string; size: number; j0: number; j1: number; keep: string | null }
  | { op: 'load'; id: string; size: number; key: string }
  | { op: 'end' }
  | { op: 'seal'; key: string };
/** Üretilen ya da okunan satırlar. */
export interface MapPart { j0: number; j1: number; heights: Float32Array; lc: LandcoverGrids }
export type MapReply = { part: MapPart } | { loaded: boolean } | { stored: boolean } | { sealed: string[] };

/** Depoda en çok bu kadar harita kalır (200 km'lik harita ~29 MB). */
const KEEP_MAPS = 2;
const VERSION = /mapWorker-([\w-]+)\.js$/.exec(self.location.pathname)?.[1] ?? '';

interface Slice { j0: number; j1: number; heights: Float32Array; forest: Uint8Array; field: Uint8Array; kind: Uint8Array; sum: number }
interface Meta { key: string; at: number }

const post = (m: MapReply, move: Transferable[] = []): void => (self as unknown as Worker).postMessage(m, move);

/** 32 bitlik özet (bozuk dosyayı yakalamak için). */
function digest(parts: (Float32Array | Uint8Array)[]): number {
  let s = 2166136261;
  for (const p of parts) {
    const w = new Uint32Array(p.buffer, p.byteOffset, p.byteLength >> 2);
    for (let i = 0; i < w.length; i++) s = Math.imul(s ^ w[i], 16777619);
    const b = new Uint8Array(p.buffer, p.byteOffset + (w.length << 2), p.byteLength & 3);
    for (let i = 0; i < b.length; i++) s = Math.imul(s ^ b[i], 16777619);
  }
  return s >>> 0;
}
const sumOf = (s: Omit<Slice, 'sum'>): number => digest([s.heights, s.forest, s.field, s.kind]);

let dbp: Promise<IDBDatabase> | null = null;
function db(): Promise<IDBDatabase> {
  dbp ??= new Promise((resolve, reject) => {
    const r = indexedDB.open('warsim-harita', 1);
    r.onupgradeneeded = () => {
      r.result.createObjectStore('dilim');
      r.result.createObjectStore('harita', { keyPath: 'key' });
    };
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error);
    r.onblocked = () => reject(new Error('blocked'));
  });
  return dbp;
}
const got = <T>(r: IDBRequest<T>): Promise<T> => new Promise((resolve, reject) => {
  r.onsuccess = () => resolve(r.result);
  r.onerror = () => reject(r.error);
});
const ended = (t: IDBTransaction): Promise<void> => new Promise((resolve, reject) => {
  t.oncomplete = () => resolve();
  t.onerror = () => reject(t.error);
  t.onabort = () => reject(t.error);
});
const slicesOf = (key: string): IDBKeyRange => IDBKeyRange.bound([key, -1], [key, Infinity]);

/** Süren yazmalar; biri olmazsa harita tamamlanmış sayılmaz. */
let writes: Promise<void>[] = [];
let failed = false;

/** Dilimi depoya ver. put içeriği kopyalayınca döner (diziler artık sayfaya aktarılabilir); yazma arkada sürer (writes). */
async function store(key: string, s: Omit<Slice, 'sum'>): Promise<void> {
  try {
    const t = (await db()).transaction('dilim', 'readwrite');
    writes.push(ended(t).catch(() => { failed = true; }));
    t.objectStore('dilim').put({ ...s, sum: sumOf(s) } satisfies Slice, [`${VERSION}|${key}`, s.j0]);
  } catch {
    failed = true;
  }
}

/** Eğim saklanmaz: yüksekliklerden, üretimdeki hesapla (landcoverGen.ts). above, below: komşu satırlar (haritanın kenarında yok). */
function slopeOf(h: Float32Array, above: Float32Array | null, below: Float32Array | null, cell: number): Float32Array {
  const W = TERRAIN_W;
  const N = TERRAIN_N;
  const rows = h.length / W;
  const out = new Float32Array(h.length);
  for (let j = 0; j < rows; j++) {
    const at = j * W;
    const up = j > 0 ? h.subarray(at - W, at) : above ?? h.subarray(0, W);
    const down = j < rows - 1 ? h.subarray(at + W, at + 2 * W) : below ?? h.subarray(at, at + W);
    for (let i = 0; i < W; i++) {
      out[at + i] = Math.hypot(h[at + Math.min(i + 1, N)] - h[at + Math.max(i - 1, 0)], down[i] - up[i]) / (2 * cell);
    }
  }
  return out;
}

/**
 * Depodaki haritayı dilim dilim yolla: bellekte en çok üç dilim durur (bütünü 45 MB, iki kopyası zayıf telefonda çoktu). Eksik ya da
 * bozuk çıkarsa false: sayfa haritayı baştan ürettirir, yollanan satırların üstüne yazılır.
 */
async function load(id: string, size: number, key: string): Promise<boolean> {
  if (!VERSION) return false;
  const k = `${VERSION}|${key}`;
  const d = await db();
  if (!(await got(d.transaction('harita').objectStore('harita').get(k)))) return false;
  const W = TERRAIN_W;
  const cell = prepareMap(mapById(id), size);
  const keys = await got(d.transaction('dilim').objectStore('dilim').getAllKeys(slicesOf(k)));
  const read = async (n: number): Promise<Slice | null> => (n < keys.length
    ? ((await got(d.transaction('dilim').objectStore('dilim').get(keys[n]))) as Slice | undefined) ?? null : null);
  let row = 0;
  let above: Float32Array | null = null;
  let s = await read(0);
  let coming = read(1);
  for (let n = 0; s; n++) {
    const next: Slice | null = await coming;
    coming = read(n + 2);
    if (s.j0 !== row || s.heights.length !== (s.j1 - s.j0) * W || sumOf(s) !== s.sum) return false;
    const { j0, j1, heights, forest, field, kind } = s;
    const slope = slopeOf(heights, above, next && next.heights.subarray(0, W), cell);
    above = heights.slice(-W);
    post({ part: { j0, j1, heights, lc: { forest, field, kind, slope } } }, [heights.buffer, forest.buffer, field.buffer, kind.buffer, slope.buffer]);
    row = j1;
    s = next;
  }
  if (row !== W) return false;
  const t = d.transaction('harita', 'readwrite');
  t.objectStore('harita').put({ key: k, at: Date.now() } satisfies Meta);
  await ended(t);
  return true;
}

/** Harita bütün dilimleriyle yazıldı: okunabilir. En son kullanılan KEEP_MAPS dışındakiler ve eski sürümler silinir. */
async function seal(key: string): Promise<string[]> {
  const d = await db();
  const t = d.transaction(['harita', 'dilim'], 'readwrite');
  const done = ended(t);
  const maps = t.objectStore('harita');
  const slices = t.objectStore('dilim');
  maps.put({ key: `${VERSION}|${key}`, at: Date.now() } satisfies Meta);
  const all = ((await got(maps.getAll())) as Meta[]).sort((a, b) => b.at - a.at);
  const keep = all.filter((m) => m.key.startsWith(`${VERSION}|`)).slice(0, KEEP_MAPS).map((m) => m.key);
  for (const m of all) if (!keep.includes(m.key)) maps.delete(m.key);
  for (const k of (await got(slices.getAllKeys())) as [string, number][]) if (!keep.includes(k[0])) slices.delete(k);
  await done;
  return keep.map((k) => k.slice(VERSION.length + 1));
}

async function make(job: Extract<MapJob, { op: 'make' }>): Promise<void> {
  const { id, size, j0, j1, keep } = job;
  const def = mapById(id);
  const cell = prepareMap(def, size);
  // Eğim için komşu satırlar da gerekir (kenarda kırpılır)
  const a = Math.max(0, j0 - 1);
  const b = Math.min(TERRAIN_W, j1 + 1);
  const h = new Float32Array((b - a) * TERRAIN_W);
  fillRows(def, cell, a, b, h);
  const rows = (j1 - j0) * TERRAIN_W;
  const lc: LandcoverGrids = {
    forest: new Uint8Array(rows), field: new Uint8Array(rows), kind: new Uint8Array(rows),
    slope: new Float32Array(rows),
  };
  fillLandcover(h, a, j0, j1, {
    n: TERRAIN_N, w: TERRAIN_W, cell, half: MAP_HALF,
    cellK: MAP_BASE / TERRAIN_N / cell,
    // Haritanın dekor şehirleri 2026-11-13'te kaldırıldı: şehir zemini ve çevresindeki orman açıklığı yok (landcover.ts aynı)
    cities: [],
    statics: TEAM_SITES.map((t) => ({ x: t.site.x, z: t.site.z, r: 2600 })),
    desert: def.biome === 'desert',
  }, lc);
  const heights = h.slice((j0 - a) * TERRAIN_W, (j1 - a) * TERRAIN_W);
  if (keep && VERSION && !failed) await store(keep, { j0, j1, heights, forest: lc.forest, field: lc.field, kind: lc.kind });
  post({ part: { j0, j1, heights, lc } }, [heights.buffer, lc.forest.buffer, lc.field.buffer, lc.kind.buffer, lc.slope.buffer]);
}

self.onmessage = (e: MessageEvent<MapJob>) => {
  const job = e.data;
  // Hata sayfaya gitsin (işçinin onerror'u): sayfa haritayı tek seferde yükler
  if (job.op === 'make') void make(job).catch((err) => setTimeout(() => { throw err; }));
  else if (job.op === 'load') {
    void load(job.id, job.size, job.key).catch(() => false).then((loaded) => post({ loaded }));
  } else if (job.op === 'end') {
    const wait = writes;
    writes = [];
    void Promise.all(wait).then(() => post({ stored: !!VERSION && !failed }));
  } else void seal(job.key).catch(() => []).then((sealed) => post({ sealed }));
};
