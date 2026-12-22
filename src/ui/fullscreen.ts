// Tarayıcının tam ekranı (sekme ve adres çubuğu gizlenir). Kullanıcı hareketi (tıklama) sırasında çağrılmalı.
// Masaüstü uygulamasında (platform.ts DESKTOP) tam ekran pencerenin kendisidir: düğme pencereyi tam ekrana alır ya da çıkarır,
// oyuna girerken kendiliğinden tam ekran olmaz (oyuncu launcher'da tam ekranı ya da pencereyi seçer).

import { DESKTOP } from '../platform';

export function isFullscreen(): boolean {
  return DESKTOP ? DESKTOP.isFullscreen() : !!document.fullscreenElement;
}

/** Tarayıcı tam ekranı destekliyor mu (iPhone Safari desteklemez: düğmeler gizlenir). */
export function fullscreenSupported(): boolean {
  if (DESKTOP) return true;
  return !!document.documentElement.requestFullscreen && document.fullscreenEnabled !== false;
}

export function enterFullscreen(): void {
  if (DESKTOP) return;
  const el = document.documentElement;
  if (document.fullscreenElement || !el.requestFullscreen) return;
  // Gömülü sayfada ya da izin yoksa sessizce vazgeç; telefonda ekranı yataya kilitlemeyi dene (Android)
  el.requestFullscreen({ navigationUI: 'hide' })
    .then(() => {
      const o = screen.orientation as ScreenOrientation & { lock?: (o: string) => Promise<void> };
      if (window.matchMedia('(pointer: coarse)').matches) o.lock?.('landscape').catch(() => undefined);
    })
    .catch(() => undefined);
}

export function toggleFullscreen(): void {
  if (DESKTOP) DESKTOP.setFullscreen(!DESKTOP.isFullscreen());
  else if (document.fullscreenElement) document.exitFullscreen().catch(() => undefined);
  else enterFullscreen();
}

/** Tam ekrana girip çıkınca çağrılır. */
export function onFullscreenChange(fn: () => void): void {
  document.addEventListener('fullscreenchange', fn);
  // Masaüstü uygulamasının preload'ı pencere tam ekrana girip çıkınca bu olayı verir
  if (DESKTOP) window.addEventListener('wsbfullscreen', fn);
}
