// Oyunun nerede açıldığı. Google Play'deki uygulama (TWA) siteyi Chrome'da açar; Play kuralları uygulama içinden Play dışı
// ödemeye yönlendirmeyi yasaklar, bu yüzden destekçi paketi orada gösterilmez (sitede alınan rozet ve kayıt yerleri yine geçer).
// Tanıma: TWA ilk açılışta yönlendireni android-app://<paket> verir; sonraki yeniden yüklemelerde kaybolmasın diye sekme
// boyunca saklanır. Uygulamanın başlangıç adresine ?kaynak=play eklenirse o da tanınır.

const PACKAGE = 'com.warsimbox.app';
const KEY = 'warsim.play';

/** Kendi sitemizin ?kaynak=play taşıyan adresi mi. */
function marked(href: string): boolean {
  if (!href) return false;
  const u = new URL(href);
  return u.origin === location.origin && u.searchParams.get('kaynak') === 'play';
}

function detect(): boolean {
  try {
    const on = document.referrer.startsWith(`android-app://${PACKAGE}`)
      || marked(location.href) || marked(document.referrer)
      || sessionStorage.getItem(KEY) === '1';
    if (on) sessionStorage.setItem(KEY, '1');
    return on;
  } catch {
    return false;
  }
}

/** Google Play uygulamasının içinde mi. */
export const IN_PLAY_APP = typeof document !== 'undefined' && detect();

// Uygulamada yeni sekmede açılan kendi sayfamız (gizlilik, koşullar, ansiklopedi) sekme belleğini taşımıyordu: oradan oyuna dönünce satın
// alma düğmeleri görünüyordu (2026-12-26). Bağlantı açılırken işaret hem sekme belleğiyle (opener) hem adresle taşınır.
if (IN_PLAY_APP) {
  const keep = (e: Event): void => {
    const a = (e.target as Element | null)?.closest?.<HTMLAnchorElement>('a[target="_blank"]');
    if (!a || a.origin !== location.origin) return;
    const u = new URL(a.href);
    u.searchParams.set('kaynak', 'play');
    a.href = u.href;
    a.rel = 'opener';
  };
  document.addEventListener('click', keep, true);
  document.addEventListener('auxclick', keep, true);
}

/**
 * Masaüstü uygulaması (Windows launcher, launcher/; 2026-12-22): oyun penceresinin preload'ı `window.wsbDesktop` verir.
 * Tam ekran pencerenin kendisidir (F11, Alt+Enter; tarayıcının tam ekranı değil), ana menüde "Çık" düğmesi oyun penceresini kapatır.
 */
export interface DesktopApi {
  platform: string;
  isFullscreen(): boolean;
  setFullscreen(on: boolean): void;
  quit(): void;
}

export const DESKTOP: DesktopApi | null =
  typeof window !== 'undefined' ? ((window as { wsbDesktop?: DesktopApi }).wsbDesktop ?? null) : null;
