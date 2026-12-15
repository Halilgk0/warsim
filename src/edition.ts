// Sürüm (2026-12-03): ana oyun (warsimbox.com) ya da erken erişim sunucusu (erken.warsimbox.com). Erken erişim aynı oyunun
// yapım aşamasındaki özellikleri taşıyan ayrı derlemesidir: `npm run build:erken` (vite --mode erken, .env.erken), sunucusu
// wrangler.erken.jsonc. Hesaplar ve oturumlar ortak; kayıtlar ayrı (saves_erken), skor sayılmaz, yalnız 3. seviye destekçiler
// girer. Ana menüde 3. seviye hesapta "Erken erişim" düğmesi yeni sekmede buraya oturumla (#oturum=…) geçer.
// Erken erişime özel bir yenilik kodda `if (EARLY)` ile açılır; git'te `erken` dalında durur, bitince main'e geçer.

// import.meta.env Node'da (başsız sim, derlemede ansiklopedi sayfaları) yok: orada ortam değişkenine bakılır (vite.config.ts erken
// kipte VITE_EDITION'ı koyar; araçlar da VITE_EDITION=erken ile çalıştırılabilir), o da yoksa ana sürüm sayılır
const edition = import.meta.env?.VITE_EDITION ?? (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env?.VITE_EDITION;
export const EARLY = edition === 'erken';

/** Erken erişim sunucusunun adresi (geliştirmede npm run dev:erken). */
export const EARLY_URL = import.meta.env?.DEV ? 'http://localhost:5174/' : 'https://erken.warsimbox.com/';
/**
 * Şu an erken erişimde olan yenilikler: karşılama penceresinde listelenir (mainMenu.ts `earlyWelcome`). Yeni madde eklenince
 * pencere oyuncuya bir kez daha açılır, yeni madde işaretli. Yenilik ana oyuna geçince buradan silinir. Kimlik değişmez.
 */
export const EARLY_FEATURES: { id: string; tr: string; en: string }[] = [
  {
    id: 'oyuncu-profili',
    tr: 'Oyuncu profilleri: skor tablosunda adın solundaki düğme o oyuncunun hesap seviyesini, rozetlerini, skorlarını, ülke istatistiklerini ve en çok uçtuğu uçakları açar. Seninkinin görünmesini istemezsen Profil’deki “Skorlarım ve oyuncu profilim herkese açık olsun” kutusunu kapat.',
    en: 'Player profiles: the button to the left of a name on the leaderboard opens that player’s account level, badges, scores, nation statistics and most-flown aircraft. If you do not want yours to be seen, untick “Show my scores and player profile to everyone” in your Profile.',
  },
  {
    id: 'yilbasi',
    tr: 'Özelleştirme ve yılbaşı görünümleri: ana menüde her uçağa iki ya da üç görünüm (karlı, ışık zincirli, süslü…); ampuller gece yanıp söner, süsler kendi uçaklarında görünür. Nadirliği olan ilk etkinlik hazırlığı.',
    en: 'Customisation and holiday looks: two or three looks per aircraft in the main menu (snowy, string lights, decorated…); the bulbs twinkle at night and the decorations show on your own aircraft. First event preparation, with rarities.',
  },
  {
    id: 'yilbasi-sandik',
    tr: 'Yılbaşı ikmal sandığı: ana menüdeki mağazadan sandık al (deneme süresince ücretsiz); bombardıman uçağı sandığı paraşütle atar, içinden beş nadirlik basamağından bir görünüm çıkar. Garantiler var, aynı görünüm iki kez çıkmaz. Hangarda ve özelleştirmede uçak artık sürükleyerek çevrilir.',
    en: 'New Year supply crate: get crates from the shop in the main menu (free during the test); a bomber drops each crate by parachute and it holds a look from one of five rarity tiers. Guarantees included, and no look comes twice. In the hangar and customisation you now turn the aircraft by dragging.',
  },
  {
    id: 'yilbasi-geyik',
    tr: 'İki yeni yılbaşı görünümü: destansı Ren geyiği (geyik boynuzları, küçük altın çanlar, parlayan kırmızı burun; destansı ya da efsanevi görünümü olmayan 24 avcı ve jete) ve efsanevi Noel Baba’nın kızağı (sırtta hediye çuvallı, fenerli kızak; yalnız büyük bombardıman uçaklarına; taretlere ve bomba kapaklarına engel olmaz). Efsanevi görünümlü kendi uçağın düşünce patlamanın içinde havai fişekler (Yılbaşı gecesi) ya da altın yıldız ve paraşütlü hediyeler (kızak) açılır.',
    en: 'Two new holiday looks: the epic Reindeer (antlers, little golden bells and a glowing red nose; for the 24 fighters and jets that had no epic or legendary look) and the legendary Santa’s sleigh (a lantern-lit sleigh with a sack of presents on the back; heavy bombers only, clear of turrets and bomb doors). When one of your own aircraft in a legendary look goes down, fireworks (New Year’s Eve) or a golden star and presents on parachutes (sleigh) burst inside the explosion.',
  },
];

/** Ana oyunun adresi (erken erişimden dönüş). */
export const MAIN_URL = import.meta.env?.DEV ? 'http://localhost:5173/' : 'https://warsimbox.com/';
