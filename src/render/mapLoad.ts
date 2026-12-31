// Haritanın paralel yüklenmesi: yükseklikler ve arazi örtüsü satır dilimleri hâlinde birkaç işçide üretilir (mapWorker.ts). Sonuç tek
// seferlik üretimle (terrain.ts loadMap + landcover.ts computeLandcover) birebir aynı; ana iş parçacığı bu sırada ekranı çizebilir.
// Araziyi okuyan bir şey çalışmıyorken kullanılır. İşçi açılamazsa tek seferde yüklenir.
//
// 2026-12-31 (telefon):
// - Dilimler küçük ve sırayla dağıtılır: telefonun yavaş çekirdekleri az, hızlıları çok dilim alır. Eskiden her işçiye eşit pay
//   düşüyor, harita en yavaş çekirdeği bekliyordu.
// - Üretilen harita cihazda saklanır, sonraki açılışta okunur (mapWorker.ts harita deposu).
// - Süren yükleme bırakılabilir: menüde başka harita seçilince eskisi yarıda kalır, yenisi başlar.

import { TERRAIN_W, beginExternalLoad, endExternalLoad, heights, loadMap, mapKey, terrainMap } from '../sim/terrain';
import { mapById } from '../sim/maps';
import { adoptLandcoverRows, landcoverReady } from './landcover';
import type { MapJob, MapPart, MapReply } from './mapWorker';

/** Depoda duran haritalar (anahtarları): yalnız bunlar için depoya bakılır, öbürleri hemen üretilir. */
const HINT = 'warsim.harita';

function stored(): string[] {
  try {
    const v = JSON.parse(localStorage.getItem(HINT) ?? '[]') as unknown;
    return Array.isArray(v) ? v.map(String) : [];
  } catch {
    return [];
  }
}
function setStored(list: string[]): void {
  try {
    if (list.length) localStorage.setItem(HINT, JSON.stringify(list));
    else localStorage.removeItem(HINT);
  } catch {
    /* depolama kapalı */
  }
}

/** Süren yükleme (hep tek): aynı harita istenirse ona katılınır, başkası istenirse bırakılır. */
let current: { key: string; done: Promise<boolean>; stop: () => void } | null = null;

const newWorker = (): Worker => new Worker(new URL('./mapWorker.ts', import.meta.url), { type: 'module' });

/** Haritayı yükle. true: yüklendi; false: bu arada başka bir harita istendi (yerine o yükleniyor). */
export function loadMapParallel(id: string, size: number): Promise<boolean> {
  const key = mapKey(mapById(id).id, size);
  if (current?.key === key) return current.done;
  current?.stop();
  current = null;
  if (terrainMap.key === key) return Promise.resolve(true);
  if (typeof Worker === 'undefined') {
    loadMap(id, size);
    return Promise.resolve(true);
  }
  let stopped = false;
  const workers = new Set<Worker>();
  const close = (w: Worker): void => {
    w.terminate();
    workers.delete(w);
  };
  let drop: () => void = () => undefined;
  const me = {
    key,
    done: Promise.resolve(false),
    stop: () => {
      stopped = true;
      for (const w of [...workers]) close(w);
      drop();
    },
  };
  current = me;
  beginExternalLoad(id, size);

  const take = (p: MapPart): void => {
    heights.set(p.heights, p.j0 * TERRAIN_W);
    adoptLandcoverRows(p.j0, p.lc);
  };
  /** İşçiye iş ver, yanıtını bekle. */
  const ask = (w: Worker, job: MapJob): Promise<MapReply> => new Promise((resolve, reject) => {
    w.onmessage = (e: MessageEvent<MapReply>) => resolve(e.data);
    w.onerror = (e) => reject(e);
    w.postMessage(job);
  });
  const open = (): Worker => {
    const w = newWorker();
    workers.add(w);
    return w;
  };

  /** Depodaki harita (yoksa, eskiyse ya da bozuksa false). */
  const fromStore = async (): Promise<boolean> => {
    if (!stored().includes(key)) return false;
    const w = open();
    const ok = await new Promise<boolean>((resolve) => {
      w.onmessage = (e: MessageEvent<MapReply>) => {
        if (stopped) return;
        if ('part' in e.data) take(e.data.part);
        else resolve('loaded' in e.data && e.data.loaded);
      };
      w.onerror = () => resolve(false);
      w.postMessage({ op: 'load', id, size, key } satisfies MapJob);
    });
    close(w);
    if (!ok && !stopped) setStored(stored().filter((k) => k !== key));
    return ok && !stopped;
  };

  const make = async (): Promise<void> => {
    // Belleği az telefonda (en çok 2 GB) dört işçi: her işçi ~10 MB tutar, tepe değer sekmeyi kapattırmasın
    const few = ((navigator as { deviceMemory?: number }).deviceMemory ?? 8) <= 2;
    const n = Math.max(2, Math.min(few ? 4 : 8, navigator.hardwareConcurrency || 4));
    let row = 0;
    // Sıradaki dilim: başta büyük, sona doğru küçük; son dilimler yavaş çekirdeğe düşse de öbürleri uzun beklemez. En çok
    // 48 satır (~2 MB): sekiz işçinin elindekiler zayıf telefonun belleğini zorlamasın
    const next = (): MapJob | null => {
      const left = TERRAIN_W - row;
      if (left <= 0) return null;
      const j0 = row;
      row += Math.min(left, Math.max(24, Math.min(48, Math.ceil(left / (2 * n)))));
      return { op: 'make', id, size, j0, j1: row, keep: key };
    };
    const list = Array.from({ length: n }, open);
    await Promise.all(list.map(async (w) => {
      for (let job = next(); job && !stopped; job = next()) {
        const r = await ask(w, job);
        if (!stopped && 'part' in r) take(r.part);
      }
    }));
    if (!stopped) void keep(list);
  };

  /** Yazmalar bitince harita depoda tamamlanmış sayılır (sayfa beklemez); sonra işçiler kapanır. */
  const keep = async (list: Worker[]): Promise<void> => {
    try {
      const ok = await Promise.all(list.map((w) => ask(w, { op: 'end' })));
      if (!ok.every((r) => 'stored' in r && r.stored)) return;
      const r = await ask(list[0], { op: 'seal', key });
      if ('sealed' in r) setStored(r.sealed);
    } catch {
      /* depo kapalı: harita sonraki açılışta yeniden üretilir */
    } finally {
      for (const w of list) close(w);
    }
  };

  const run = async (): Promise<boolean> => {
    try {
      if (!(await fromStore()) && !stopped) await make();
      if (stopped) return false;
      endExternalLoad(id, size);
    } catch (e) {
      if (stopped) return false;
      for (const w of [...workers]) close(w);
      console.warn('harita işçileri açılamadı, tek seferde yükleniyor', e);
      loadMap(id, size);
      return true;
    } finally {
      if (current === me) current = null;
    }
    landcoverReady();
    return true;
  };
  me.done = Promise.race([run(), new Promise<boolean>((r) => { drop = () => r(false); })]);
  return me.done;
}

/** Harita yükleniyor mu. */
export const mapBusy = (): boolean => current !== null;

/** Süren yükleme varsa bitsin (yerine başka harita istendiyse o da). */
export async function mapSettled(): Promise<void> {
  while (current) await current.done;
}
