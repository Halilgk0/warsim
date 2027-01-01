/**
 * Uçak modelleri arka planda kurulur (2027-01-01): yeni bir tür sahneye ilk çıkınca modelinin kurulması telefonda kareyi 0,5–1,5 sn
 * donduruyordu. Kurulum işçide yapılır, hazır ağlar sayfaya kopyalanmadan aktarılır (modelPack.ts); uçak o zamana dek (bilgisayarda ~0,2 sn,
 * telefonda 1 sn kadar) çizilmez.
 *
 * - İşçi bu dosyanın kendisidir (aynı paket parçası, vite.config.ts "modeller"): model kodu ikinci kez inmez. Bu yüzden bu dosya ve
 *   içe aktardıkları sayfaya dokunmaz (belge, pencere) ve oyunun kalanını içe aktarmaz.
 * - Yalnız oyun akarken (backgroundModels): yükleme ekranında, video kaydında ve görsel araçlarında model istendiği karede kurulur.
 * - İşçi açılamazsa, yanıt vermezse ya da bellek azsa (en çok 2 GB) model eskisi gibi sayfada kurulur.
 */
import { adoptModel, builtAway, modelBuilt, packModel } from './models';

interface Ask { kind: string; detail: number }
interface Reply extends Ask { data: unknown; error?: string }

const NAME = 'ucak-modeli';
/** Bu kadar süre hiç yanıt gelmezse işçiden vazgeçilir (ms). */
const STUCK_MS = 10000;
/** Boşta kalan işçi bu süre sonra kapatılır (ms): bellekte ikinci bir model kodu durmasın. */
const IDLE_MS = 20000;

const scope = globalThis as unknown as {
  WorkerGlobalScope?: unknown; name?: string; onmessage: ((e: MessageEvent<Ask>) => void) | null; postMessage(m: Reply, move: Transferable[]): void;
};
if (scope.WorkerGlobalScope && scope.name === NAME) {
  scope.onmessage = ({ data: { kind, detail } }) => {
    const move = new Set<ArrayBuffer>();
    try {
      scope.postMessage({ kind, detail, data: packModel(kind, detail, move) }, [...move]);
    } catch (e) {
      scope.postMessage({ kind, detail, data: null, error: String(e) }, []);
    }
  };
}

let live = false;
let worker: Worker | null = null;
/** İşçi bu cihazda kullanılmaz (undefined: henüz bakılmadı). */
let off: boolean | undefined;
const asked = new Set<string>();
/** İşçide kurulamayanlar: sayfada kurulur. */
const failed = new Set<string>();
/** Son yanıtın (ya da boş kuyruğa ilk isteğin) anı. */
let beat = 0;
let idle: ReturnType<typeof setTimeout> | undefined;
/** Son karenin anı. */
let seen = 0;

/** Oyun akıyor mu (her karede): kapalıyken modelReady hep true (model istendiği yerde kurulur). */
export function backgroundModels(on: boolean): void {
  live = on;
  // Sayfa uyutulduysa (sekme gizli, telefon kilitli) işçi de durmuştur: bekleme süresi baştan sayılır
  const now = performance.now();
  if (now - seen > 2000) beat = now;
  seen = now;
}

/** Türün modeli kurulu mu. Değilse arka planda kurdurur ve false döner: çizen sonraki karelerde yeniden sorar. */
export function modelReady(kind: string, detail: number): boolean {
  if (modelBuilt(kind, detail)) return true;
  const key = `${kind}|${detail}`;
  if (!live || failed.has(key) || !builtAway(kind)) return true;
  if (asked.has(key)) {
    if (performance.now() - beat < STUCK_MS) return false;
    stop(true);
    return true;
  }
  const w = open();
  if (!w) return true;
  clearTimeout(idle);
  if (!asked.size) beat = performance.now();
  asked.add(key);
  w.postMessage({ kind, detail } satisfies Ask);
  return false;
}

function open(): Worker | null {
  off ??= typeof Worker === 'undefined' || ((navigator as { deviceMemory?: number }).deviceMemory ?? 8) <= 2;
  if (off || worker) return worker;
  try {
    worker = new Worker(import.meta.url, { type: 'module', name: NAME });
  } catch {
    off = true;
    return null;
  }
  worker.onmessage = ({ data: { kind, detail, data, error } }: MessageEvent<Reply>) => {
    const key = `${kind}|${detail}`;
    asked.delete(key);
    beat = performance.now();
    if (error) {
      console.warn('uçak modeli arka planda kurulamadı', key, error);
      failed.add(key);
    } else if (!modelBuilt(kind, detail)) adoptModel(data);
    if (!asked.size) idle = setTimeout(() => stop(false), IDLE_MS);
  };
  // Açılamadı (modül işçisi bilmeyen eski tarayıcı): bekleyenler sayfada kurulur
  worker.onerror = () => stop(true);
  return worker;
}

function stop(forGood: boolean): void {
  if (forGood) off = true;
  clearTimeout(idle);
  worker?.terminate();
  worker = null;
  asked.clear();
}
