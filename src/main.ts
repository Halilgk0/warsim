import './style.css';
import { Game } from './game';
import { gpuInfo } from './diag';
import { glBlockLeft, glCode, presumeWeak } from './glGuard';
import { EN, L, LANG } from './i18n';
import { loadMapParallel } from './render/mapLoad';
import { startPixels } from './render/pixelLoad';
import { MAPS } from './sim/maps';
import { savedSize } from './ui/mainMenu';
import { goLight } from './ui/settings';
import { initXmas } from './ui/xmas';
import { readyCurves } from './sim/aircraft/specs';
import { setSimGuard } from './sim/rng';
import { DESKTOP } from './platform';

// Determinizm bekçisi (sim/rng.ts): simülasyonun rastgele sayısı ya da kimliği adım ve komut dışında çekilirse konsola yazar.
// Geliştirmede hep açık; derlenmiş oyunda adreste ?simguard ile.
if (new URLSearchParams(location.search).has('simguard')) setSimGuard('warn');

// Sayfanın dili (büyük harfe çevirme: Türkçede i → İ, İngilizcede i → I) ve index.html'deki sabit metinler
document.documentElement.lang = LANG;
if (EN) {
  for (const el of document.querySelectorAll<HTMLElement>('[data-en]')) el.textContent = el.dataset.en!;
  for (const el of document.querySelectorAll<HTMLElement>('[data-en-title]')) el.title = el.dataset.enTitle!;
}

// iOS: yazı kutusuna odaklanınca sayfayı büyütmesin diye kutular 16 px (style.css .ios)
if (/iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)) {
  document.documentElement.classList.add('ios');
}

// Yılbaşı süsleri (erken erişim, mevsiminde; ui/xmas.ts): menüler kurulmadan <html> sınıfı
initXmas();

/** Açılamadı: yükleme ekranında açıklama (yoksa oyuncu sonsuza dek "yükleniyor" görür). */
function fail(text: string): void {
  const el = document.getElementById('loading');
  if (!el) return;
  el.classList.remove('hidden');
  // err: ilerleme çubuğu yok (index.html #loading)
  el.innerHTML = `<div><b>WarSimBox</b><span class="err" style="max-width: 340px; text-align: center; line-height: 1.45">${text}</span></div>`;
}

/** Three.js WebGL 2 ister (eski ya da grafik hızlandırması kapalı tarayıcılarda yok). */
function webgl2(): boolean {
  try {
    const gl = document.createElement('canvas').getContext('webgl2');
    // Boyamayı kaldıramadığı bilinen ekran kartı: çökmeden baştan hafif çizimle açılır
    if (gl && presumeWeak(gpuInfo(gl).name)) goLight(true);
    return !!gl;
  } catch {
    return false;
  }
}

if (import.meta.env.DEV && new URLSearchParams(location.search).has('rec')) {
  // Video kaydı (yalnız geliştirme sunucusunda; tools/rec)
  void import('./rec/recorder').then((m) => m.startRecorder());
} else if (!webgl2() && glBlockLeft()) {
  void waitForGl();
} else if (!webgl2()) {
  fail(L(
    'Bu tarayıcı 3B grafiği (WebGL 2) desteklemiyor ya da grafik hızlandırması kapalı. Güncel Chrome, Safari, Edge ya da Firefox ile dene.',
    'This browser does not support 3D graphics (WebGL 2), or hardware acceleration is turned off. Try an up-to-date Chrome, Safari, Edge or Firefox.',
  ));
  void retryGl();
} else {
  void start().finally(registerOfflineCache);
}

/**
 * İnternetsiz oyun (2026-11-19): service worker oyunun dosyalarını önbelleğe alır, sonraki açılışlar bağlantısız da çalışır
 * (dist/sw.js derlemede üretilir: tools/sw/vite.ts). Geliştirme sunucusunda yok. Sahne hazır olunca kaydedilir: ilk açılışın
 * indirmesiyle ve hazırlığıyla yarışmasın. Kurulumda kod iner; sesler ve görseller `fill` iletisiyle arkada tamamlanır.
 */
function registerOfflineCache(): void {
  // Masaüstü uygulaması oyunu kendi indirdiği dosyalardan açar (launcher/): service worker gerekmez
  if (!import.meta.env.PROD || !('serviceWorker' in navigator) || DESKTOP) return;
  const sw = navigator.serviceWorker;
  const fill = () => setTimeout(() => sw.controller?.postMessage('fill'), 2000);
  sw.addEventListener('controllerchange', fill);
  setTimeout(() => void sw.register('./sw.js').then(fill).catch(() => {}), 3000);
}

/**
 * Ekran kartı az önce iki kez çöktü (glGuard.ts): Chrome grafiği sayfaya ~2 dakika kapatır, sayfayı yenilemek açmaz. Geri sayımla
 * beklenir, açılınca oyun hafif çizimle kendiliğinden başlar.
 */
async function waitForGl(): Promise<void> {
  const el = document.getElementById('loading');
  const span = el?.querySelector('span');
  for (let i = 0; ; i++) {
    const left = Math.ceil(glBlockLeft() / 1000);
    if (left <= 0 || (i % 5 === 4 && webgl2())) break;
    if (span) span.textContent = L(`Ekran kartı toparlanıyor, oyun ${left} sn içinde daha hafif çizimle açılacak…`, `The graphics chip is recovering; the game opens with lighter graphics within ${left} s…`);
    await new Promise((r) => setTimeout(r, 1000));
  }
  if (!webgl2()) {
    fail(`${L('Tarayıcı grafiği geri vermedi. Tarayıcıyı ya da uygulamayı tamamen kapatıp yeniden aç.', 'The browser did not give the graphics back. Close the browser or the app completely and open it again.')}<br><small>${L('Kod', 'Code')}: ${glCode().replace(/[<&]/g, '')}</small>`);
    return;
  }
  if (span) span.textContent = L('Yükleniyor…', 'Loading…');
  void start().finally(registerOfflineCache);
}

/** Grafik yok ama kayıtlı çökme de yok (engel eski sürümden ya da başka sayfadan kalmış olabilir): geri gelirse sayfa kendiliğinden açılır. */
async function retryGl(): Promise<void> {
  for (let i = 0; i < 30; i++) {
    await new Promise((r) => setTimeout(r, 5000));
    if (webgl2()) return location.reload();
  }
}

/** İki kare sonra (tarayıcı arada çizsin). */
const nextPaint = () => new Promise<void>((r) => requestAnimationFrame(() => requestAnimationFrame(() => r())));

/**
 * Açılış: harita ve üretilen dokular işçilerde hazırlanmaya başlar (harita cihazda saklıysa okunur), yükleme ekranı arka görseliyle çizilir, sonra oyun kurulur:
 * ana menü hemen kullanılır, 3B sahne harita gelince arkada hazırlanır (game.ts start; 2026-12-31). Eskiden menü haritayı ve sahneyi
 * bekliyordu: yavaş telefonda 10 sn'den uzun.
 */
async function start(): Promise<void> {
  try {
    // Oyuncunun seçtiği büyüklükte (varsayılan 200 km): yeni harekât haritayı yeniden üretmeden başlar
    void loadMapParallel(MAPS[0].id, savedSize());
    startPixels();
    const bg = new Image();
    bg.src = `${import.meta.env.BASE_URL}${(window as unknown as { __acilis?: string }).__acilis ?? 'yukleme.jpg'}`;
    await Promise.race([bg.decode().catch(() => {}), new Promise((r) => setTimeout(r, 300))]);
    await nextPaint();
    const game = new Game();
    // Konsoldan inceleme kolaylığı için
    (window as unknown as { game: Game }).game = game;
    await game.start();
    readyCurves();
    // Ateş alanı (dev/ates.ts): ?ates
    if (import.meta.env.DEV && new URLSearchParams(location.search).has('ates')) void import('./dev/ates').then((m) => m.startRange(game));
    // Jet denemesi (dev/jetler.ts): ?jetler
    if (import.meta.env.DEV && new URLSearchParams(location.search).has('jetler')) void import('./dev/jetler').then((m) => m.startJets(game));
    // Hava savunma denemesi (dev/savunma.ts): ?savunma, ?savunma=de
    if (import.meta.env.DEV && new URLSearchParams(location.search).has('savunma')) void import('./dev/savunma').then((m) => m.startDefence(game));
    if (import.meta.env.DEV && new URLSearchParams(location.search).has('magaza')) {
      // Geliştirmede mağazayı doğrudan aç (anahtar seçim sayfası: tools/uretim/anahtar/)
      const wait = setInterval(() => {
        if (!game.ready || !document.getElementById('loading')!.classList.contains('hidden')) return;
        clearInterval(wait);
        game.modals.close();
        game.shop.open();
      }, 200);
    }
  } catch (e) {
    console.error(e);
    fail(L('Oyun başlatılamadı. Sayfayı yenile; düzelmezse başka bir tarayıcı dene.', 'The game could not start. Reload the page; if that does not help, try another browser.'));
  }
}
