// Sürüm (2026-12-03): ana oyun (warsimbox.com) ya da erken erişim sunucusu (erken.warsimbox.com). Erken erişim aynı oyunun
// yapım aşamasındaki özellikleri taşıyan ayrı derlemesidir: `npm run build:erken` (vite --mode erken, .env.erken), sunucusu
// wrangler.erken.jsonc. Hesaplar ve oturumlar ortak; kayıtlar ayrı (saves_erken), skor sayılmaz, yalnız 3. seviye destekçiler
// girer. Ana menüde 3. seviye hesapta "Erken erişim" düğmesi yeni sekmede buraya oturumla (#oturum=…) geçer.
// Erken erişime özel bir yenilik kodda `if (EARLY)` ile açılır; git'te `erken` dalında durur, bitince main'e geçer.

export const EARLY = import.meta.env.VITE_EDITION === 'erken';

/** Erken erişim sunucusunun adresi (geliştirmede npm run dev:erken). */
export const EARLY_URL = import.meta.env.DEV ? 'http://localhost:5174/' : 'https://erken.warsimbox.com/';
/** Ana oyunun adresi (erken erişimden dönüş). */
export const MAIN_URL = import.meta.env.DEV ? 'http://localhost:5173/' : 'https://warsimbox.com/';
