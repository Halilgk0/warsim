// Ekran kartı çökerse (2026-12-30, oyuncu bildirimi: telefonda her açılışta "Grafik bağlantısı koptu", yeniden yüklemek
// düzeltmiyor). Zayıf telefonun sürücüsü uzun süren işi çökmüş sayıp keser; oyun aynı işi baştan yapınca yine kesilir, ikinci
// kesilmede Chrome grafiği sayfaya ~2 dakika kapatır. Üç katmanlı koruma:
//
// - Açılıştaki zemin boyası parça parça verilir, her parçanın bitmesi beklenir (gameRenderer.ts paintSliced); ekran kartının hızı
//   baştan ölçülür, yavaşsa zemin dokusu ve çözünürlük küçülür.
// - Yine de çökerse düzey yükselir ve saklanır (sonraki açılışlar da öyle başlar). 1: hafif çizim (pil tasarrufu ayarları, küçük
//   zemin dokusu, kenar yumuşatma yok, yalnız görünen gölgelendiriciler hazırlanır). 2: ayrıca ana menünün arkasında 3B harita
//   yok, yalnız resim. Menüde ya da açılışta çökmüşse doğrudan 2: menü o cihazda hiç açılmıyordu.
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
}

const KEY = 'warsim.gl';
/** Chrome ikinci çökmeden sonra grafiği bu kadar kapatır (2 dk + pay). */
const BLOCK_MS = 126_000;

function read(): Rec {
  try {
    const r = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Partial<Rec> | null;
    if (r && (r.level === 1 || r.level === 2 || r.level === 0)) {
      return { level: r.level, n: Number(r.n) || 0, at: Number(r.at) || 0, step: String(r.step ?? ''), gpu: String(r.gpu ?? ''), tell: !!r.tell };
    }
  } catch {
    /* depolama kapalı ya da kayıt bozuk */
  }
  return { level: 0, n: 0, at: 0, step: '', gpu: '', tell: false };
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

/** Şu an yapılan iş (çökerse koda yazılır): A açılış, Z zemin boyası, D derleme, C çizim. */
export function glStep(s: 'A' | 'Z' | 'D' | 'C'): void {
  step = s;
}

/** Ekran kartı süreci çöktü (arka plandayken belleğin geri alınması sayılmaz). heavy: menüde ya da açılışta. */
export function noteGlCrash(gpu: string, heavy: boolean): void {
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
  return `G${rec.level}${rec.step || '-'}${rec.n}${gpu ? ` · ${gpu}` : ''}`;
}
