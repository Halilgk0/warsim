// Oyunun nerede açıldığı. Google Play'deki uygulama (TWA) siteyi Chrome'da açar; Play kuralları uygulama içinden Play dışı
// ödemeye yönlendirmeyi yasaklar, bu yüzden destekçi paketi orada gösterilmez (sitede alınan rozet ve kayıt yerleri yine geçer).
// Tanıma: TWA ilk açılışta yönlendireni android-app://<paket> verir; sonraki yeniden yüklemelerde kaybolmasın diye sekme
// boyunca saklanır. Uygulamanın başlangıç adresine ?kaynak=play eklenirse o da tanınır.

const PACKAGE = 'com.warsimbox.app';
const KEY = 'warsim.play';

function detect(): boolean {
  try {
    const on = document.referrer.startsWith(`android-app://${PACKAGE}`)
      || new URLSearchParams(location.search).get('kaynak') === 'play'
      || sessionStorage.getItem(KEY) === '1';
    if (on) sessionStorage.setItem(KEY, '1');
    return on;
  } catch {
    return false;
  }
}

/** Google Play uygulamasının içinde mi. */
export const IN_PLAY_APP = typeof document !== 'undefined' && detect();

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

/**
 * Zengin sürüm (2026-12-26 kullanıcı kararı): Ultra kalite masaüstü uygulamasında tarayıcıdakinden belirgin daha iyi (4K uçak dokuları,
 * iki kat keskin uçak gölgesi). Dosyalar launcher'ın indirme listesinde değil: uygulama Ultra'da uçağa yakından bakılınca ister; tarayıcı hiç istemez. Geliştirmede adrese `uygulama`
 * eklenince tarayıcıda da görünür.
 */
export const RICH = !!DESKTOP || (typeof location !== 'undefined' && !!import.meta.env?.DEV && new URLSearchParams(location.search).has('uygulama'));
