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
    id: 'radarlar',
    tr: 'Gerçek radarlar: Freya, Chain Home, SCR-270, Type 7, Wassermann ve MEW; her birinin kendi menzili, alçak kapsaması ve isabeti var.',
    en: 'Real radars: Freya, Chain Home, SCR-270, Type 7, Wassermann and MEW, each with its own range, low-level coverage and accuracy.',
  },
  {
    id: 'ulke-yollari',
    tr: 'Araştırma ağacında ülke yolları: her uçak kendi ülkesinin bir önceki uçağından açılır.',
    en: 'National paths in the research tree: each aircraft unlocks from the previous aircraft of its own country.',
  },
  {
    id: 'ulke-muhendislik',
    tr: 'Ülkeye özel mühendislik: geliştirmeler ülkenin kendi motorlarına ve uçaklarına göre (Merlin, Daimler-Benz, Klimov, Homare…); motor geliştirmesi yalnız o motoru taşıyan uçakları güçlendirir. Her ülkeye 2–3 kendine özgü geliştirme.',
    en: 'Nation-specific engineering: upgrades follow each country’s own engines and aircraft (Merlin, Daimler-Benz, Klimov, Homare…); an engine upgrade only improves aircraft with that engine. Two or three unique upgrades per country.',
  },
  {
    id: 'yilbasi',
    tr: 'Özelleştirme ve yılbaşı görünümleri: ana menüde her uçağa iki görünüm (karlı, ışık zincirli, süslü); ampuller gece yanıp söner, süsler kendi uçaklarında görünür. Nadirliği olan ilk etkinlik hazırlığı.',
    en: 'Customisation and holiday looks: two looks per aircraft in the main menu (snowy, string lights, decorated); the bulbs twinkle at night and the decorations show on your own aircraft. First event preparation, with rarities.',
  },
  {
    id: 'sandbox',
    tr: 'Basic sandbox mode: Yeni harekât’ta başlangıç parası ve haritada üs yeri; oyunda Menü’den inşaat, araştırma ve üretim süreleri kalkar.',
    en: 'Basic sandbox mode: starting money and your base position in New campaign; in game, the Menu switches off build, research and production times.',
  },
  {
    id: 'bot-ulke',
    tr: 'Botlar da ülke seçer: her bot başka bir ülkenin uçaklarıyla ve kendi araştırma yoluyla oynar. Basic sandbox modunda hangi botun hangi ülkeyle oynayacağını sen seçersin.',
    en: 'Bots pick nations too: each bot flies another nation’s aircraft and follows its own research path. In Basic sandbox mode you choose which nation each bot plays.',
  },
  {
    id: 'yilbasi-sandik',
    tr: 'Yılbaşı ikmal sandığı: ana menüdeki mağazadan sandık al (deneme süresince ücretsiz); bombardıman uçağı sandığı paraşütle atar, içinden beş nadirlik basamağından bir görünüm çıkar. Garantiler var, aynı görünüm iki kez çıkmaz. Hangarda ve özelleştirmede uçak artık sürükleyerek çevrilir.',
    en: 'New Year supply crate: get crates from the shop in the main menu (free during the test); a bomber drops each crate by parachute and it holds a look from one of five rarity tiers. Guarantees included, and no look comes twice. In the hangar and customisation you now turn the aircraft by dragging.',
  },
];

/** Ana oyunun adresi (erken erişimden dönüş). */
export const MAIN_URL = import.meta.env?.DEV ? 'http://localhost:5173/' : 'https://warsimbox.com/';
