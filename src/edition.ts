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
    id: 'cok-oyunculu',
    tr: 'Arkadaşlarla çok oyunculu: Arkadaşlar düğmesinden hesabının etiketiyle arkadaş ekle, Oyuna başla’da “Oda kur” ile özel oda aç ya da arkadaşının odasına gir. Oyuncular ve botlar birlikte en çok 5 taraf; lobide haritayı, botları ve ülkeni seçersin. Dolu ya da başlamış odayı lobiden izleyebilir, kurucudan katılma izni isteyebilirsin. Oyundan ayrılanın tarafını bot oynamaz: üsleri ve yapıları en çok 24 saat hasar almaz.',
    en: 'Multiplayer with friends: add friends by their account tag from the Friends button, then open a private room with “Create a room” under Start game, or join a friend’s room. Players and bots together make at most 5 sides; in the lobby you pick the map, the bots and your country. You can watch a full or running room from the lobby and ask the host to let you in. No bot takes over a player who leaves: their bases and buildings take no damage for up to 24 hours.',
  },
  {
    id: 'yilbasi',
    tr: 'Özelleştirme ve yılbaşı görünümleri: ana menüde her uçağa iki ya da üç görünüm (karlı, ışık zincirli, süslü…); ampuller gece yanıp söner, süsler kendi uçaklarında görünür. Nadirliği olan ilk etkinlik hazırlığı.',
    en: 'Customisation and holiday looks: two or three looks per aircraft in the main menu (snowy, string lights, decorated…); the bulbs twinkle at night and the decorations show on your own aircraft. First event preparation, with rarities.',
  },
  {
    id: 'gunluk-magaza',
    tr: 'Günlük mağaza ve günlük görevler: mağazada her gün dört görünüm var, hangar anahtarıyla alınır; biten her günlük görev bir anahtar verir, denemen için hesabına 30 anahtar konuldu. Aldığın görünüm yılbaşı hangarında ışıklar tek tek yanarken açılır. Yılbaşı sandığı kalktı, sandıktan çıkan görünümler de. Burada aldıkların ve kazandıkların ana oyuna geçmez.',
    en: 'Daily shop and daily quests: the shop has four looks every day, bought with hangar keys; each daily quest you finish gives you a key, and your account has 30 keys to try it with. A look you buy is unveiled in a New Year hangar as the lights come on one by one. The New Year crate is gone, and so are the looks it gave. What you buy and earn here does not carry over to the main game.',
  },
  {
    id: 'yilbasi-geyik',
    tr: 'İki yeni yılbaşı görünümü: destansı Ren geyiği (geyik boynuzları, küçük altın çanlar, parlayan kırmızı burun; destansı ya da efsanevi görünümü olmayan 24 avcı ve jete) ve efsanevi Noel Baba’nın kızağı (sırtta hediye çuvallı, fenerli kızak; yalnız büyük bombardıman uçaklarına; taretlere ve bomba kapaklarına engel olmaz). Efsanevi görünümlü kendi uçağın düşünce patlamanın içinde havai fişekler (Yılbaşı gecesi) ya da altın yıldız ve paraşütlü hediyeler (kızak) açılır.',
    en: 'Two new holiday looks: the epic Reindeer (antlers, little golden bells and a glowing red nose; for the 24 fighters and jets that had no epic or legendary look) and the legendary Santa’s sleigh (a lantern-lit sleigh with a sack of presents on the back; heavy bombers only, clear of turrets and bomb doors). When one of your own aircraft in a legendary look goes down, fireworks (New Year’s Eve) or a golden star and presents on parachutes (sleigh) burst inside the explosion.',
  },
  {
    id: 'nesil2-jetler',
    tr: 'Yeni jetlerin ilk yedisi, ABD araştırma ağacında: F9F-2 Panther, F-84F Thunderstreak, A-4B Skyhawk, F-100D Super Sabre, F8U-2 Crusader, F-104A Starfighter ve B-66B Destroyer. Art yakıcı, ses duvarını aşma, güdümlü füzeler, onlardan kaçmak için flare ve chaff.',
    en: 'The first seven new jets, in the US research tree: F9F-2 Panther, F-84F Thunderstreak, A-4B Skyhawk, F-100D Super Sabre, F8U-2 Crusader, F-104A Starfighter and B-66B Destroyer. Afterburners, breaking the sound barrier, guided missiles, and flares and chaff to escape them.',
  },
  {
    id: 'nesil2-almanya',
    tr: 'Almanya’nın üç yeni jeti: Batı Almanya’dan F-84F Thunderstreak ve CL-13 Sabre Mk.6, Doğu Almanya’dan Il-28. Sovyetler Birliği’nin Il-28’i ve ABD’nin F-86F Sabre’ı da baştan yapıldı.',
    en: 'Three new jets for Germany: the F-84F Thunderstreak and CL-13 Sabre Mk.6 from West Germany and the Il-28 from East Germany. The Soviet Il-28 and the American F-86F Sabre have been rebuilt too.',
  },
  {
    id: 'nesil2-sovyet',
    tr: 'Sovyetler Birliği’nin yedi yeni uçağı: Yak-23, MiG-17F, MiG-19PT, MiG-21F-13, Su-7B, Yak-28B ve dört motorlu Tu-4. Almanya’ya da F-104G Starfighter, G.91 R/3 ve MiG-19S geldi. ABD’nin B-29’u baştan yapıldı; füzelerin ve roketlerin artık kendi modelleri var, füzenin kilit alanı ekranda görünür.',
    en: 'Seven new aircraft for the Soviet Union: Yak-23, MiG-17F, MiG-19PT, MiG-21F-13, Su-7B, Yak-28B and the four-engined Tu-4. Germany also gets the F-104G Starfighter, G.91 R/3 and MiG-19S. The American B-29 has been rebuilt; missiles and rockets now have models of their own, and a missile’s lock zone is drawn on the screen.',
  },
  {
    id: 'nesil2-ingiltere',
    tr: 'İngiltere’nin altı yeni jeti: Venom FB.4, Hunter F.6, Javelin FAW.9, Scimitar F.1, Lightning F.6 ve Buccaneer S.2. Yanlarında ısı güdümlü yeni füzeler: Firestreak, Red Top ve deneme füzesi SRAAM. Hunter’ın siyah gösteri boyası ile Scimitar’ın deneysel boyası günlük mağazaya sıradışı görünüm olarak geliyor.',
    en: 'Six new jets for the United Kingdom: Venom FB.4, Hunter F.6, Javelin FAW.9, Scimitar F.1, Lightning F.6 and Buccaneer S.2. With them come new heat-seeking missiles: the Firestreak, the Red Top and the experimental SRAAM. The Hunter’s black display paint and the Scimitar’s experimental paint arrive in the daily shop as uncommon looks.',
  },
  {
    id: 'nesil2-japonya',
    tr: 'Japonya’nın ilk üç ses üstü jeti: yalnız önleme yapan F-104J Starfighter, iki koltuklu hafif avcı T-2 ve bomba ile roket taşıyan taarruz jeti F-1. Üçü de art yakıcılı; burunlarında altı namlulu top, araştırılınca Sidewinder taşırlar. T-2’nin Blue Impulse boyası günlük mağazaya sıradışı görünüm olarak gelir.',
    en: 'Japan’s first three supersonic jets: the F-104J Starfighter, a pure interceptor, the two-seat T-2 light fighter and the F-1 attack jet with bombs and rockets. All three have afterburners and a six-barrelled gun in the nose, and carry Sidewinders once researched. The T-2’s Blue Impulse paint arrives in the daily shop as an uncommon look.',
  },
  {
    id: 'sergi-hangari',
    tr: 'Özelleştirme yenilendi: uçaklar artık kapalı bir sergi hangarında, tekerlekleri üstünde duruyor. Sürükleyip çevrelerinde dolaş, gündüz ve gece ışığında bak. Üç yeni sıradışı boya: F-84F’e köpekbalığı ağızlı Kızıl diş, CL-13 Sabre’a sarı-siyah Yaban arısı ve yeşil-gri Orman sisi.',
    en: 'Customise has a new home: aircraft now stand on their wheels in a closed showroom hangar. Drag to walk around them and see them by day or by night. Three new uncommon paints: Red fang, with a shark mouth, for the F-84F, and the yellow-and-black Wasp and green-and-grey Forest mist for the CL-13 Sabre.',
  },
  {
    id: 'derin-maden',
    tr: 'Derin maden ocağı: iki beton kuyu kulesi olan modern bir ocak. Damarı en az orta olur, verimli çıkma olasılığı daha yüksektir ve aynı damardan biraz daha fazla kazandırır. Önce Derin kuyu madenciliği araştırılır (Araştırma → Mühendislik); sonra İnşa → Ekonomi bölümünden sıfırdan kurulur ya da eldeki bir maden ocağı panelinden derin ocağa çevrilir.',
    en: 'Deep mine: a modern mine with two concrete winding towers. Its vein is average at worst and more often a good one, and it earns a little more from the same vein. Research Deep-shaft mining first (Research → Engineering); then build one from scratch under Build → Economy, or turn a mine you already have into a deep mine from its panel.',
  },
  {
    id: 'jet-nesilleri',
    tr: 'Araştırma ağacındaki jetler yeniden dizildi: art yakıcısı ya da havadan havaya füzesi olan her jet artık ikinci nesilde. Buccaneer S.2 ve F-104G, araştırılınca işaret fişeği ve radarı yanıltan şeritler atar.',
    en: 'The jets in the research trees have been rearranged: every jet with an afterburner or air-to-air missiles now belongs to the second generation. Once researched, the Buccaneer S.2 and the F-104G release flares and chaff.',
  },
  {
    id: 'fuzeli-araclar',
    tr: 'Almanya ve ABD’ye ikişer yeni hava savunma aracı: radarıyla nişan alan 35 mm’lik Flakpanzer Gepard ve XM246, ısı güdümlü füze atan Strela-10M ve Imp. Chaparral. Araştırma ağacının sonundalar. Füzeli araçlar tek tek atar, dört füzesi bitince rampasını uzun sürede yeniler; hava üssü başına en çok iki tane alınır. Arama radarı olanlar gördükleri uçakları karargâha da bildirir.',
    en: 'Two new air-defence vehicles each for Germany and the United States: the Flakpanzer Gepard and the XM246, whose 35 mm guns are laid by radar, and the Strela-10M and Imp. Chaparral, which fire heat-seeking missiles. They sit at the end of the research tree. A missile vehicle fires one missile at a time and takes long to reload once all four are gone; you can own at most two per airbase. The ones with a search radar also report the aircraft they see to headquarters.',
  },
];

/** Ana oyunun adresi (erken erişimden dönüş). */
export const MAIN_URL = import.meta.env?.DEV ? 'http://localhost:5173/' : 'https://warsimbox.com/';
