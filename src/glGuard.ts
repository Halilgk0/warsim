// Ekran kartı çökerse (2026-12-30, oyuncu bildirimi: telefonda her açılışta "Grafik bağlantısı koptu", yeniden yüklemek
// düzeltmiyor). Zayıf telefonun sürücüsü uzun süren işi çökmüş sayıp keser; oyun aynı işi baştan yapınca yine kesilir, ikinci
// kesilmede Chrome grafiği sayfaya ~2 dakika kapatır. Üç katmanlı koruma:
//
// - Açılıştaki zemin boyası parça parça verilir, her parçanın bitmesi beklenir (gameRenderer.ts paintSliced); ekran kartının hızı
//   baştan ölçülür, yavaşsa zemin dokusu ve çözünürlük küçülür.
// - Yine de çökerse düzey yükselir ve saklanır (sonraki açılışlar da öyle başlar). 1: hafif çizim (pil tasarrufu ayarları, küçük
//   zemin dokusu, kenar yumuşatma yok, yalnız görünen gölgelendiriciler hazırlanır). 2: ayrıca ana menünün arkasında 3B harita
//   yok, yalnız resim. Menüde ya da açılışta çökmüşse doğrudan 2: menü o cihazda hiç açılmıyordu.
// - 2. düzeyde zemin ekran kartında boyanmaz (plainGround.ts sade zemin), yapı ve yolların gölgelendiricisi kısadır, sahne parça
//   parça hazırlanır (gameRenderer.ts warmPlain). Parçalardan biri çökertirse adı saklanır: sonraki açılışta o parça çizilmez
//   (zemin ve yapılar: en yalın malzemeyle çizilir). Oyunda çökerse çözünürlük bir basamak daha iner (thin).
// - PowerVR GE8xxx (ucuz telefonların çoğu) boyamayı parça parça da kaldıramıyor (oyuncunun kodu G2Z2): çökmesi beklenmeden 2.
// - Tarayıcının engeli bitene dek bekleme ekranı (main.ts).
//
// Oyuncu Ayarlar → Grafik'te pil tasarrufunu kapatır ya da kaliteyi yükseltirse düzey sıfırlanır (clearGlGuard).

export type GlLevel = 0 | 1 | 2;

interface Rec {
  level: GlLevel;
  /** Toplam çökme sayısı ve sonuncusunun zamanı (Date.now). */
  n: number;
  at: number;
  /** Sonuncusunda yapılan iş ve ekran kartı (ekrandaki kısa kod için). */
  step: string;
  gpu: string;
  /** Oyuncuya "hafif çizime geçildi" denmedi. */
  tell: boolean;
  /** 2. düzeyde de çökerten sahne parçaları ve oyundaki çökme sayısı. */
  skip: string[];
  thin: number;
  /** Oyuncu ayarlardan tam çizimi seçti: ekran kartının adına bakılıp yeniden hafifletilmez. */
  own: boolean;
}

const KEY = 'warsim.gl';
/** Chrome ikinci çökmeden sonra grafiği bu kadar kapatır (2 dk + pay). */
const BLOCK_MS = 126_000;

function read(): Rec {
  try {
    const r = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Partial<Rec> | null;
    if (r && (r.level === 1 || r.level === 2 || r.level === 0)) {
      return { level: r.level, n: Number(r.n) || 0, at: Number(r.at) || 0, step: String(r.step ?? ''), gpu: String(r.gpu ?? ''), tell: !!r.tell,
        skip: Array.isArray(r.skip) ? r.skip.map(String) : [], thin: Number(r.thin) || 0, own: !!r.own };
    }
  } catch {
    /* depolama kapalı ya da kayıt bozuk */
  }
  return { level: 0, n: 0, at: 0, step: '', gpu: '', tell: false, skip: [], thin: 0, own: false };
}

const rec = read();
let step = 'A';

function write(): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(rec));
  } catch {
    /* depolama kapalı: yalnız bu oturumda */
  }
}

export const glLevel = (): GlLevel => rec.level;
/** Sade zemin ve kısa gölgelendiriciler. */
export const glPlain = (): boolean => rec.level === 2;
/** Bu sahne parçası sade hâliyle de çökertti. */
export const glBare = (part: string): boolean => rec.level === 2 && rec.skip.includes(part);
/** Oyunda (hazırlık bittikten sonra) çökme sayısı: çözünürlük o kadar basamak iner. */
export const glThin = (): number => (rec.level === 2 ? rec.thin : 0);

/** Şu an yapılan iş (çökerse koda yazılır): A açılış, Z zemin boyası, D derleme, C çizim; sade çizimde "D:" ya da "C:" ve parçanın adı. */
export function glStep(s: 'A' | 'Z' | 'D' | 'C' | `${'D' | 'C'}:${string}`): void {
  step = s;
}

/** Boyamayı kaldıramadığı bilinen ekran kartı: çökmesi beklenmeden hafif çizim. true: şimdi geçildi. */
export function presumeWeak(gpu: string): boolean {
  if (rec.level === 2 || rec.own || !/PowerVR.*\bGE8\d{3}/i.test(gpu)) return false;
  rec.level = 2;
  rec.gpu = gpu;
  write();
  return true;
}

/** Ekran kartı süreci çöktü (arka plandayken belleğin geri alınması sayılmaz). heavy: menüde ya da açılışta. */
export function noteGlCrash(gpu: string, heavy: boolean): void {
  if (rec.level === 2) {
    const part = step.slice(2);
    if (part && !rec.skip.includes(part)) rec.skip.push(part);
    else if (step === 'C') rec.thin++;
  }
  rec.level = heavy || rec.level > 0 ? 2 : 1;
  rec.n++;
  rec.at = Date.now();
  rec.step = step;
  rec.gpu = gpu;
  rec.tell = true;
  write();
}

export function clearGlGuard(): void {
  if (!rec.level) return;
  rec.level = 0;
  rec.tell = false;
  rec.skip = [];
  rec.thin = 0;
  rec.own = true;
  write();
}

/** Hafif çizime geçildiği bir kez söylenir. */
export function takeGlTold(): boolean {
  if (!rec.tell) return false;
  rec.tell = false;
  write();
  return true;
}

/** Tarayıcının engeli en geç kaç ms sonra biter (0: yakında çökme yok). */
export function glBlockLeft(): number {
  const left = rec.at + BLOCK_MS - Date.now();
  return rec.n > 0 && left > 0 && left <= BLOCK_MS ? left : 0;
}

/** Ekran görüntüsünden okunacak kısa kod: düzey, iş, çökme sayısı, ekran kartı. */
export function glCode(): string {
  const gpu = rec.gpu.replace(/^ANGLE \((.*)\)$/, '$1').split(',').slice(0, 2).join(' ').trim().slice(0, 60);
  return `G${rec.level}${rec.step || '-'}${rec.step.length > 1 ? ' ' : ''}${rec.n}${gpu ? ` · ${gpu}` : ''}`;
}
