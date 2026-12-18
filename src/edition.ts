// Sürüm (2026-12-03): ana oyun (warsimbox.com) ya da erken erişim sunucusu (erken.warsimbox.com). Erken erişim aynı oyunun
// yapım aşamasındaki özellikleri taşıyan ayrı derlemesidir: `npm run build:erken` (vite --mode erken, .env.erken), sunucusu
// wrangler.erken.jsonc. Hesaplar ve oturumlar ortak; kayıtlar ayrı (saves_erken), skor sayılmaz, yalnız 3. seviye destekçiler
// girer. Ana menüde 3. seviye hesapta "Erken erişim" düğmesi yeni sekmede buraya oturumla (#oturum=…) geçer.
// Erken erişime özel bir yenilik kodda `if (EARLY)` ile açılır; git'te `erken` dalında durur, bitince main'e geçer.

// import.meta.env Node'da (başsız sim, derlemede ansiklopedi sayfaları) yok: orada ortam değişkenine bakılır (vite.config.ts erken
// kipte VITE_EDITION'ı koyar; araçlar da VITE_EDITION=erken ile çalıştırılabilir), o da yoksa ana sürüm sayılır
const edition = import.meta.env?.VITE_EDITION ?? (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env?.VITE_EDITION;
export const EARLY = edition === 'erken';
/** Günlük mağaza, hangar anahtarı ve günlük görevler (2026-12-18; ui/shop.ts, ui/quests.ts). Üçü birlikte açılır ve kapanır. */
export const SHOP = true;
/** Uçak görünümleri oyunda (özelleştirme penceresi, kendi uçaklarında süsler). */
export const LOOKS = EARLY || SHOP;

/** Erken erişim sunucusunun adresi (geliştirmede npm run dev:erken). */
export const EARLY_URL = import.meta.env?.DEV ? 'http://localhost:5174/' : 'https://erken.warsimbox.com/';
/**
 * Şu an erken erişimde olan yenilikler: karşılama penceresinde listelenir (mainMenu.ts `earlyWelcome`). Yeni madde eklenince
 * pencere oyuncuya bir kez daha açılır, yeni madde işaretli. Yenilik ana oyuna geçince buradan silinir. Kimlik değişmez.
 */
export const EARLY_FEATURES: { id: string; tr: string; en: string }[] = [
  {
    id: 'yilbasi',
    tr: 'Özelleştirme ve yılbaşı görünümleri: ana menüde her uçağa iki görünüm (karlı, ışık zincirli, süslü); ampuller gece yanıp söner, süsler kendi uçaklarında görünür. Nadirliği olan ilk etkinlik hazırlığı.',
    en: 'Customisation and holiday looks: two looks per aircraft in the main menu (snowy, string lights, decorated); the bulbs twinkle at night and the decorations show on your own aircraft. First event preparation, with rarities.',
  },
  {
    id: 'gunluk-magaza',
    tr: 'Günlük mağaza ve günlük görevler: mağazada her gün dört görünüm var, hangar anahtarıyla alınır; biten her günlük görev bir anahtar verir, denemen için hesabına 30 anahtar konuldu. Aldığın görünüm yılbaşı hangarında ışıklar tek tek yanarken açılır. Yılbaşı sandığı kalktı, sandıktan çıkan görünümler de. Burada aldıkların ve kazandıkların ana oyuna geçmez.',
    en: 'Daily shop and daily quests: the shop has four looks every day, bought with hangar keys; each daily quest you finish gives you a key, and your account has 30 keys to try it with. A look you buy is unveiled in a New Year hangar as the lights come on one by one. The New Year crate is gone, and so are the looks it gave. What you buy and earn here does not carry over to the main game.',
  },
];

/** Ana oyunun adresi (erken erişimden dönüş). */
export const MAIN_URL = import.meta.env?.DEV ? 'http://localhost:5173/' : 'https://warsimbox.com/';
