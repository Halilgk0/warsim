// Tarayıcı ve sunucu (worker/) ortak kuralları: hesap adı, şifre ve skor ölçütleri. DOM ve i18n kullanmaz.

export const NAME_MIN = 2;
export const NAME_MAX = 20;
export const PASS_MIN = 6;
export const PASS_MAX = 100;

export function cleanName(n: string): string {
  return n.replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
}

/**
 * Eşleştirme anahtarı: küçük harf; I, İ, ı ve i aynı sayılır (Türkçe "Işık" ile İngilizce "ivan" yazımı iki dilde de
 * tutsun, birbirine benzeyen adlarla başkasının kılığına girilmesin). Sunucuda yerel ayara güvenmeden aynı sonuç.
 */
export function nameKey(n: string): string {
  return cleanName(n).replace(/[Iİı]/g, 'i').toLowerCase();
}

/** Ad kuralı: 2–20 karakter; harf, rakam, boşluk, - _ . (null: geçerli; değilse hata kodu). */
export function nameProblem(n: string): 'short' | 'chars' | null {
  const c = cleanName(n);
  if (c.length < NAME_MIN) return 'short';
  if (!/^[\p{L}\p{N} _.-]+$/u.test(c)) return 'chars';
  return null;
}

export const EMAIL_MAX = 254;

export const cleanEmail = (e: string): string => e.trim().toLowerCase();

/** Yazım denetimi: bütün e-posta sağlayıcıları geçerli. Adresin gerçekten var olduğunu göstermez. */
export function validEmail(e: string): boolean {
  const c = cleanEmail(e);
  return c.length <= EMAIL_MAX && /^[a-z0-9][a-z0-9._%+-]*@([a-z0-9-]+\.)+[a-z][a-z0-9-]+$/.test(c);
}

/**
 * Tek hesap kuralının eşleştirme anahtarı: aynı kutuya giden yazımlar aynı sayılır. "+etiket" atılır; Gmail noktaları da
 * yok sayar. E-posta yine yazıldığı adrese gider.
 */
export function emailKey(e: string): string {
  const c = cleanEmail(e);
  const at = c.indexOf('@');
  const local = c.slice(0, at).split('+')[0];
  const domain = c.slice(at + 1);
  return domain === 'gmail.com' || domain === 'googlemail.com' ? `${local.replace(/\./g, '')}@gmail.com` : `${local}@${domain}`;
}

/**
 * Oyun içi anket (2026-12-25, kullanıcı kararı): uçaksavar araçları ana oyuna şimdi mi gelsin, 2. nesil uçaklarla mı. Oy vermenin tek
 * şartı hesap; hesap başına bir oy. Verilen oy `locks` anına dek değiştirilebilir. 2026-12-30'da oylar yarı yarıya çıkınca oylama bir
 * gün uzadı (31 Aralık sonu, TSİ) ve 28 Aralık'tan beri kilitli olan oylar yeniden açıldı: değiştirme bitişe dek serbest (kullanıcı). Sonuç oy verene, süre bitince herkese görünür. Ana oyun ve
 * erken erişim aynı oyları sayar (ortak veritabanı). Pencere ui/poll.ts; süre bitince oy verilemez ama menüdeki
 * düğme ve pencere sonuçlarla kalır (2026-12-29, kullanıcı; kaldırılması yine kullanıcının sözüyle).
 */
export const POLL = { id: 'araclar-2026-12', locks: Date.UTC(2026, 11, 31, 21, 0, 0), ends: Date.UTC(2026, 11, 31, 21, 0, 0), choices: ['simdi', 'nesil2'] } as const;
export type PollChoice = (typeof POLL.choices)[number];
/** counts: seçeneklerin oyları (POLL.choices sırasıyla); oy vermeyene ve misafire null (süre bitince herkese). */
export type PollReply = { id: string; ends: number; total: number; mine: PollChoice | null; counts: number[] | null };

/** Gizlilik Politikası ve KVKK metninin sürümü (yürürlük günü): metin değişince bu da değişir, hesapta saklanır. */
export const LEGAL_VERSION = '2026-12-31';

/**
 * Kayıt yerleri (2026-11-10; 2026-11-21'de 4 → 3, 2026-11-25'te 3 → 2): hesap başına SAVE_SLOTS_BASE yer, destekçi paketiyle bir ya da iki fazla
 * (slotsFor). Her yerde bir kayıt. Otomatik kayıt aynı adlı oyunun önceki otomatik kaydının yerine, yoksa son yere, o doluysa
 * boş bir yere yazılır. Kayıt sayısı hesabın yer sayısını aşarsa (yer azalınca: 4 kaydı olan eski hesap, iade) uyarı
 * gösterilir; SAVE_CLEANUP_DAYS içinde inmezse sunucu en eski kayıtları siler.
 */
export const SAVE_SLOTS_BASE = 2;
export const SAVE_SLOTS_MAX = 5;
export const SAVE_CLEANUP_DAYS = 7;
/**
 * 2026-11-25'te yer 3 → 2 (kullanıcı kararı): o günden önce açılmış hesabın üçüncü kaydı silinmez, yüklenir ama üstüne
 * yazılamaz (yer sayısının dışında). Yalnız bu kadarı tutulur; fazlası eskisi gibi temizlenir.
 */
export const SAVE_SLOTS_OLD = 3;
export const SAVE_SLOTS2_AT = Date.UTC(2026, 10, 25);

/**
 * Hesabın tutabileceği kayıt sayısı (fazlası temizlenir): yer sayısı, eski hesapta en az SAVE_SLOTS_OLD. Abonelik bitince
 * fazladan yerlerdeki kayıtlar silinmez (2026-12-02): şimdiye kadarki en yüksek seviyenin (peak, iade edilmemiş) yer sayısı
 * kadar tutulur; yer sayısının dışındakiler "eski yer" olur (yüklenir, üstüne yazılmaz).
 */
export function keepFor(created: number, tier: number, peak = tier, rented = false): number {
  // Kiralık yer (kaplumbağa) bir kez kiralandıysa süresi dolsa da o yerdeki kayıt tutulur ("eski yer")
  const n = Math.max(slotsFor(tier), slotsFor(peak)) + (rented ? RENT_SLOTS : 0);
  return created < SAVE_SLOTS2_AT ? Math.max(n, SAVE_SLOTS_OLD) : n;
}

/**
 * Zümrüt Kaplumbağa (2026-12-11, kullanıcı tasarımı): satın alınan oyun parası. Satıcı Xsolla (worker/xsolla.ts); paketler Xsolla
 * katalogunda aynı kimlikle durur: fiyat değişince `node tools/xsolla-katalog.mjs yaz` (oyunda `cents` görünür, ödenen Xsolla'daki). Bakiye ve
 * harcamalar sunucuda (accounts.turtles, turtle_ledger; migration 0026). Paketler ürünlere bilerek tam oturmaz: artan kaplumbağa
 * bir sonraki paketle bir ürünü tamamlar (ör. 100 + 500 = 1 hafta kiralık yer). Kaplumbağanın süresi dolmaz.
 */
export const TURTLE_PACKS = [
  { id: 't800', turtles: 800, cents: 299 },
  { id: 't1200', turtles: 1200, cents: 399 },
  { id: 't1700', turtles: 1700, cents: 499 },
  // 2026-12-18 (kullanıcı): 500'lük kalktı, 3.000'lik geldi; 1.200 + 1.700'ün toplamından (8,98 $) ucuz
  { id: 't3000', turtles: 3000, cents: 799 },
] as const;
export type TurtlePackId = (typeof TURTLE_PACKS)[number]['id'];

/** Avro kullanan ülkeler (kaplumbağa paketleri ve destekçi paketi orada avro). */
export const EURO_COUNTRIES: readonly string[] = ['AT', 'BE', 'BG', 'CY', 'DE', 'EE', 'ES', 'FI', 'FR', 'GR', 'HR', 'IE', 'IT', 'LT', 'LU', 'LV', 'MT', 'NL', 'PT', 'SI', 'SK'];

/**
 * Paketlerin ülkeye göre fiyatı (2026-12-12, kullanıcı: oyunda görünen fiyat ödeme sayfasındakiyle aynı olmalı). Burada yazan ülkeler
 * vergisi içinde fiyat görür (Türkiye ₺, avro ülkeleri €, İngiltere £, avro dışı Avrupa $), öbürleri dolar. Ödeme sayfası da aynı
 * parayla açılır (worker/xsolla.ts `currency`): yoksa Xsolla doları kendi kuruyla çeviriyor, piyasanın ~%6 üstünde. Aynı tablo Xsolla
 * kataloğuna ülke fiyatı olarak yazılır (tools/xsolla-katalog.mjs): burada değişince aracı da çalıştır. Tutarlar paranın yüzde biri;
 * her para en çok 2 ondalıklı olmalı.
 * Satıcıya kalanın eşitlenmesi (2026-12-14, kullanıcı): Xsolla oyuncunun ödediğinin %95'ini verir, içindeki vergiyi de düşer. Avrupa'da
 * vergi fiyatın içinde olduğu için fiyat yükseltildi: her pakette kalan, ABD ile Almanya'nın eski rakamları arasında (1.700'lükte
 * 4,28–4,72 $). Türkiye alım gücü yüzünden bilerek aynı kaldı; öbür dolar ülkeleri de.
 */
export interface TurtleMarket { currency: string; countries: readonly string[]; cents: Readonly<Record<TurtlePackId, number>> }
export const TURTLE_MARKETS: readonly TurtleMarket[] = [
  { currency: 'TRY', countries: ['TR'], cents: { t800: 14999, t1200: 19999, t1700: 24999, t3000: 39999 } },
  {
    currency: 'EUR',
    countries: EURO_COUNTRIES,
    cents: { t800: 319, t1200: 429, t1700: 529, t3000: 849 },
  },
  { currency: 'GBP', countries: ['GB'], cents: { t800: 269, t1200: 359, t1700: 449, t3000: 719 } },
  // Avro dışı Avrupa (KDV %21–27): dolarla ama vergi içinde, mağaza notu buna göre (ui/turtles.ts TAX_NOTE inUsd)
  { currency: 'USD', countries: ['CZ', 'DK', 'HU', 'IS', 'NO', 'PL', 'RO', 'SE'], cents: { t800: 349, t1200: 499, t1700: 599, t3000: 949 } },
];
const DOLLARS: TurtleMarket = { currency: 'USD', countries: [], cents: Object.fromEntries(TURTLE_PACKS.map((p) => [p.id, p.cents])) as Record<TurtlePackId, number> };
export const turtleMarket = (country: string): TurtleMarket => TURTLE_MARKETS.find((m) => m.countries.includes(country)) ?? DOLLARS;
/** Verginin fiyattaki yeri: içinde; ABD'de üstüne (posta koduna göre ödeme sayfasında eklenir, önceden bilinemez); öbür ülkelerde söz verilmez. */
export type TurtleTax = 'in' | 'top' | null;
export const turtleTax = (country: string): TurtleTax => (country === 'US' ? 'top' : turtleMarket(country) === DOLLARS ? null : 'in');

/**
 * Kaplumbağayla alınanlar: hangar anahtarı (2026-12-18, yılbaşı sandığının yerine ve onun fiyatına; net/shop.ts) ve ek kayıt yeri
 * kiralama (1 hafta, 2 hafta, 1 ay).
 */
export const TURTLE_ITEMS = {
  key: { turtles: 400, keys: 1, days: 0 },
  slot7: { turtles: 600, keys: 0, days: 7 },
  slot14: { turtles: 1100, keys: 0, days: 14 },
  slot30: { turtles: 2000, keys: 0, days: 30 },
} as const;
/** Bir alımda en çok anahtar. */
export const KEY_BUY_MAX = 10;
export type TurtleItem = keyof typeof TURTLE_ITEMS;
export const isTurtleItem = (v: unknown): v is TurtleItem => typeof v === 'string' && Object.prototype.hasOwnProperty.call(TURTLE_ITEMS, v);

/** Kiralık yer sayısı (aynı anda bir); yeni kiralama süreyi uzatır. */
export const RENT_SLOTS = 1;
/** Kiralık yer şu an geçerli mi (until: bittiği an, ms). */
export const rentActive = (until: number | null | undefined, now = Date.now()): boolean => !!until && now < until;
/** Yeni kiralamanın bitişi: süren kiralama varsa onun sonuna eklenir. */
export const rentExtend = (until: number | null | undefined, days: number, now = Date.now()): number =>
  Math.max(until ?? 0, now) + days * 86_400_000;
/** Yer numarası geçerli mi (1..n; n verilmezse en büyük yer sayısı). */
export const validSlot = (s: unknown, n = SAVE_SLOTS_MAX): s is number => typeof s === 'number' && Number.isInteger(s) && s >= 1 && s <= n;

/**
 * Destekçi paketi (2026-11-21): ödeme Polar'ın sayfasında (satıcı Polar); kart bilgisi oyuna ve sunucuya gelmez. Üç seviye:
 * 1. seviye 3 $ (el sıkışma rozeti), 2. seviye 7 $ (kanatlar, +1 kayıt yeri), 3. seviye 10 $ (altın kask, +2 kayıt yeri, erken
 * erişim). Tutarlar sent.
 *
 * 2026-12-02'den 2026-12-06'ya dek seviyeler aylık abonelikti; 2026-12-06'dan beri (kullanıcı kararı) yine TEK SEFERLİK ve
 * kalıcı: seviye hesabın tek seferlik ödemelerinin toplamından (supportTier; iade düşülür), birikir, üst seviyeye geçerken
 * yalnız fark ödenir (levelCost). 1. seviyenin eşiği 1 $: eski serbest tutarlı düzende 1 $ ödeyenler. Abonelik kodu (tierOf'un
 * abonelik kısmı, sub_* sütunları) duruyor ama yeni abonelik açılmaz. KURUCU DESTEKÇİ rozeti yalnız abonelikten önce
 * (FOUNDER_UNTIL) tek seferlik ödeyenlere.
 */
export const SUPPORT_TIERS = [100, 700, 1000] as const;
/** Seviyelerin fiyatı (sent; tek seferlik, toplam): 3, 7, 10 $ (2026-12-06 kullanıcı kararı). */
export const LEVEL_PRICES = [300, 700, 1000] as const;
/**
 * Destekçi paketinin para birimi (2026-12-28, oyuncu isteği #115; kullanıcı kararı): avro kullanan ülkelerde avro, başka her yerde
 * dolar. Rakamlar aynı (3, 7, 10 €) ve toplamda 1 € = 1 $ sayılır: dolarla başlayan avroyla yükseltebilir, kimsenin seviyesi değişmez.
 * Ülkeyi sunucu bulur (worker countryOf); Polar'daki ürünün iki para biriminde de serbest fiyatı olmalı.
 */
export type SupportCurrency = 'usd' | 'eur';
export const supportCurrency = (country: string): SupportCurrency => (EURO_COUNTRIES.includes(country) ? 'eur' : 'usd');
/** Tek ödemenin en az ve en çok tutarı (sent; Polar'daki serbest fiyatlı ürünün sınırlarıyla uyumlu olmalı). */
export const SUPPORT_MIN = 100;
export const SUPPORT_MAX = 5000;
/** Bu andan önceki tek seferlik ödemeler kurucu destekçi rozeti verir (abonelik 2026-12-02 akşamı başladı; arada tek seferlik satış yoktu). */
export const FOUNDER_UNTIL = Date.UTC(2026, 11, 3);

/** Bu seviyeye geçmek için ödenecek tutar (sent; toplamdan fark). Zaten varsa 0. */
export function levelCost(cents: number, level: number): number {
  const price = LEVEL_PRICES[level - 1];
  if (price === undefined || supportTier(cents) >= level) return 0;
  return Math.max(price - cents, SUPPORT_MIN);
}
/**
 * Test pilotu (2026-12-09, kullanıcı kararı): Google Play kapalı testine katılanlara "Test pilotu" rozeti ve destekçi paketinde
 * TESTER_DAYS gün %20 indirim. Rozet ve süre oyuncunun hesapla oyuna bir sonraki girişinde başlar. İndirim kodu yok: sunucu ödeme
 * tutarını indirimli açar (worker supportCheckout), seviye tam fiyatla sayılır (siparişin indirim payı credit_cents). Kapalı testte
 * Play uygulamasını yalnız testçiler kurabildiği için uygulamadan giren hesap PLAY_TEST_UNTIL'e dek kendiliğinden işaretlenir
 * (Play'de herkese açılmadan önce: kapalı test 2026-12-04'te başladı, 14 gün sürmeden üretime çıkılamaz); kalanlar yönetici
 * aracıyla (tools/admin.mjs test-pilotu). Kapalı test bitti: yeni oyuncu işaretlenmez, verilmiş rozet kalır (kullanıcı); tarih ileri
 * alınmaz.
 */
export const PLAY_TEST_UNTIL = Date.UTC(2026, 11, 18, 21);
export const TESTER_DAYS = 14;
export const TESTER_OFF = 0.2;
/**
 * Test pilotlarına teşekkür hediyesi (2026-12-30, kullanıcı): rozetli her hesaba bir kez bu kadar Zümrüt Kaplumbağa, oyuna girince
 * (worker/index.ts testerGift; penceresi game.ts showTesterGift). Google Play ve Discord duyurusunda söz verildi.
 */
export const TESTER_TURTLES = 1000;

/** Testçi indiriminin bittiği an (ms; başlamadıysa 0). */
export const testerEnds = (from: number | null | undefined): number => (from ? from + TESTER_DAYS * 86400000 : 0);

/** İndirimli tutar (sent): seviyenin farkından %20 az, en az SUPPORT_MIN (o zaman indirim azalır ya da kalkar). */
export const testerPrice = (cost: number): number => (cost ? Math.max(SUPPORT_MIN, Math.round(cost * (1 - TESTER_OFF))) : 0);

/** Erken erişim (yapım aşamasındaki harita ve özellikler) bu seviyeden. */
export const EARLY_ACCESS_TIER = 3;
/** Yenilenen aboneliğin ödeme bildirimi gecikirse seviye dönem sonundan sonra bu kadar daha sürer (ms). */
export const SUB_GRACE_MS = 12 * 3600 * 1000;
/** Yenileme ödemesi alınamayan (past_due; Polar 21 güne kadar yeniden dener) abonelik dönem sonundan sonra bu kadar sürer (ms). */
export const SUB_PAST_DUE_MS = 2 * 86400 * 1000;
/**
 * Abonelik iadesi (2026-12-02 kullanıcı kararı): oyuncu aboneliği oyunda iptal edince son ödeme iade edilir, ancak o ödemenin
 * üstünden REFUND_DAYS gün geçmemiş VE o ödemeden beri toplam REFUND_PLAY_SEC'ten az oynanmışsa (biri aşılırsa iade yok, abonelik
 * dönem sonuna kadar sürüp biter). Seviye değiştirince biten eski aboneliğe iade yok. Kurucuların tek seferlik ödemeleri eski
 * kuralla (2,5 saat), elle.
 */
export const REFUND_DAYS = 7;
export const REFUND_PLAY_SEC = 2 * 3600;

export type Tier = 0 | 1 | 2 | 3;
const clampTier = (t: number): Tier => (t >= 3 ? 3 : t >= 2 ? 2 : t >= 1 ? 1 : 0);

/** Hesabın etkin seviyesi: kurucu seviyesi ile süresi dolmamış aboneliğin seviyesinin büyüğü. */
export function tierOf(founder: number, subLevel: number, subUntil: number, now = Date.now()): Tier {
  return clampTier(Math.max(founder, subUntil > now ? subLevel : 0));
}

/** Seviye erken erişimde mi (3. seviye). */
export const earlyAccess = (tier: number): boolean => tier >= EARLY_ACCESS_TIER;

/**
 * Basic sandbox mode ana oyunda bu seviyeden (2026-12-15, kullanıcı kararı: 2. ve 3. seviye; erken erişim sitesi yine 3. seviyenin).
 * Sandbox harekâtının yalnız oynama süresi skora girer, öbür sonuçları Profil'in ayrı Sandbox bölümünde durur.
 */
export const SANDBOX_TIER = 2;
/** Seviye sandbox oynayabilir mi. */
export const sandboxAccess = (tier: number): boolean => tier >= SANDBOX_TIER;

/** Fazla kayıt yeri: basamak 2'de 1, 3'te 2. */
const EXTRA_SLOTS = [0, 0, 1, 2] as const;

/** Tek seferlik ödemelerin (kurucu destekçi) toplamının basamağı: 0 (yok), 1, 2, 3. */
export function supportTier(cents: number): Tier {
  return cents >= SUPPORT_TIERS[2] ? 3 : cents >= SUPPORT_TIERS[1] ? 2 : cents >= SUPPORT_TIERS[0] ? 1 : 0;
}

/** Hesabın günlük geri bildirim hakkı: herkese 3 (2026-12-01'e kadar destekçi seviyesi başına +1'di). */
export const FEEDBACK_PER_DAY = 3;

/**
 * Katkı puanı çarpanı (2026-12-01): destekçi seviyesi kararla kazanılan puanı artırır: 1.: +%50, 2.: +%100, 3.: +%150. Karar
 * anındaki seviye geçerlidir (önceki puanlar geriye dönük değişmez).
 */
export const contribMul = (tier: number): number => 1 + 0.5 * clampTier(tier);

/** Seviyenin kayıt yeri sayısı. */
export function slotsFor(tier: number): number {
  return SAVE_SLOTS_BASE + EXTRA_SLOTS[clampTier(tier)];
}

/** Basamağın kazandırdığı fazla kayıt yeri. */
export const extraSlots = (tier: number): number => EXTRA_SLOTS[tier as 0 | 1 | 2 | 3] ?? 0;

/** Geri bildirim: görüş metninin en büyük uzunluğu ve "Steam'de _ $ veririm" üst sınırı. */
export const FEEDBACK_MAX = 2000;
export const PRICE_MAX = 1000000;

/**
 * Katkı puanı (2026-11-24): oyuncu geri bildirimini "incelensin" diye gönderirse yönetici e-postadaki düğmelerle karar verir.
 * Hata raporu doğrulanırsa 50, öneri kabul edilirse 30, sonra yapılınca 20 daha (toplam 70 / 50). Uygun değil ve tekrar
 * (aynısını başkası önce bildirdi) 0. Puan savaş skorlarından ayrı; rütbe rozeti profilde ve skor tablolarında görünür.
 */
export type FeedbackKind = 'bug' | 'idea';
export type FeedbackStatus = 'review' | 'verified' | 'accepted' | 'done' | 'rejected' | 'duplicate';
export type FeedbackAct = 'verify' | 'accept' | 'done' | 'reject' | 'dup';
export const FEEDBACK_ACTS: readonly FeedbackAct[] = ['verify', 'accept', 'done', 'reject', 'dup'];
export const CONTRIB_VERIFIED = 50;
export const CONTRIB_ACCEPTED = 30;
export const CONTRIB_DONE = 20;

/** Yönetici işlemi bu durumda geçerli mi; geçerliyse yeni durum ve eklenecek puan. "Yapıldı" incelemedeki mesaja onayı da verir. */
export function feedbackStep(kind: FeedbackKind, status: FeedbackStatus, act: FeedbackAct): { status: FeedbackStatus; add: number } | null {
  const base = kind === 'bug' ? CONTRIB_VERIFIED : CONTRIB_ACCEPTED;
  const open = status === 'review' || status === 'rejected' || status === 'duplicate';
  if (act === 'verify' && kind === 'bug' && open) return { status: 'verified', add: base };
  if (act === 'accept' && kind === 'idea' && open) return { status: 'accepted', add: base };
  if (act === 'done' && (status === 'verified' || status === 'accepted')) return { status: 'done', add: CONTRIB_DONE };
  if (act === 'done' && open) return { status: 'done', add: base + CONTRIB_DONE };
  if (act === 'reject' && status === 'review') return { status: 'rejected', add: 0 };
  if (act === 'dup' && status === 'review') return { status: 'duplicate', add: 0 };
  return null;
}

/** Rütbe eşikleri (puan): sıra rozetin numarasıdır (1 Hangar çırağı … 13 Efsane test pilotu). İlk puan 1. rütbeyi verir. */
export const CONTRIB_RANKS = [1, 300, 400, 500, 600, 700, 800, 900, 1000, 1150, 1300, 1500, 1750] as const;

/** Rütbe adları (Türkçe, İngilizce); sunucu da okur (durum e-postası), bu yüzden L() değil. */
export const CONTRIB_RANK_NAMES: readonly (readonly [string, string])[] = [
  ['Hangar çırağı', 'Hangar apprentice'],
  ['Yer personeli', 'Ground crew'],
  ['Mekanisyen', 'Mechanic'],
  ['Kıdemli mekanisyen', 'Senior mechanic'],
  ['Test teknisyeni', 'Test technician'],
  ['Uçuş mühendisi', 'Flight engineer'],
  ['Test pilotu', 'Test pilot'],
  ['Kıdemli test pilotu', 'Senior test pilot'],
  ['Baş test pilotu', 'Chief test pilot'],
  ['Tasarım mühendisi', 'Design engineer'],
  ['Baş mühendis', 'Chief engineer'],
  ['Uçuş müfettişi', 'Flight inspector'],
  ['Efsane test pilotu', 'Legendary test pilot'],
];

/** Puandan rütbe (0: henüz puan yok). */
export function contribRank(points: number): number {
  let r = 0;
  for (let i = 0; i < CONTRIB_RANKS.length; i++) if (points >= CONTRIB_RANKS[i]) r = i + 1;
  return r;
}

/** Skor tablosu ölçütleri (veritabanı sütunu). */
export const METRICS = ['kills', 'wins', 'earned', 'peak', 'play_sec'] as const;
export type Metric = (typeof METRICS)[number];

/** İstemci şifre özeti: PBKDF2-SHA256 (tur sayısı; değişirse eski şifreler tutmaz). */
export const CLIENT_HASH_ITER = 150000;
export const clientSalt = (key: string): string => `warsimbox:v1:${key}`;

/** Sunucuya gönderilen harekât istatistiği (o harekâtın o anki toplamları). */
export interface StatsReport {
  campaign: string;
  kills: number;
  earned: number;
  peak: number;
  won: boolean;
  gameTime: number;
  /** Son bildirimden bu yana gerçek zamanda oynanan süre (s; artış). */
  playSec: number;
  /** Harekâtın haritası (maps.ts kimliği; 2026-12-03'ten önceki sürümler göndermez). Profil'in harita skorları için. */
  map?: string;
  /** Oyuncunun seçtiği ülke (NATION_IDS; ülkesiz harekât ve 2026-12-10'dan önceki sürümler göndermez). Profil'in ülke istatistiği. */
  nation?: string;
  /** Oyuncunun uçak türleri: kimlik → [kalkış, düşürme], harekâtın toplamları (2026-12-10). Profil'in uçak istatistiği. */
  aircraft?: Record<string, [number, number]>;
  /** Sandbox harekâtı (2026-12-15): skora yalnız oynama süresi girer, kalanı Profil'in Sandbox bölümüne. */
  sandbox?: boolean;
}

/** Ülke kimlikleri (sim/nations.ts NationId ile aynı; sunucu bildirimdeki ülkeyi bununla süzer). */
export const NATION_IDS = ['uk', 'us', 'de', 'su', 'jp'] as const;

/** Profil: oyuncunun seçtiği bir ülkeyle oynanan harekâtlar (2026-12-10; sunucu campaigns.nation, bir dakikadan uzunlar). */
export interface NationStats {
  nation: string;
  campaigns: number;
  play_sec: number;
  /** Zafer ve düşürme (2026-12-16). Cihazda saklanan eski profilde yok. Erken erişim harekâtında zafer sayılmaz, düşürme uçaklarınkidir. */
  wins?: number;
  kills?: number;
}

/** Profil: bir uçak türünün bütün harekâtlardaki kalkış ve düşürme sayısı (2026-12-10; sunucu campaign_aircraft). */
export interface AircraftStats {
  spec: string;
  sorties: number;
  kills: number;
}

/** Profil: bir haritada oynanan harekâtların toplamı (sunucu campaigns tablosundan; filo en büyüğü). */
export interface MapStats {
  map: string;
  campaigns: number;
  kills: number;
  wins: number;
  earned: number;
  peak: number;
  play_sec: number;
}

/** Profil: sandbox harekâtları (2026-12-15; normal skorlardan ayrı, sırasız; sunucuda "sandbox:" önekli harekât satırları). */
export interface SandboxStats {
  campaigns: number;
  kills: number;
  wins: number;
  earned: number;
  peak: number;
  play_sec: number;
  nations?: NationStats[];
  aircraft?: AircraftStats[];
}

/** Adın yanında herkese görünen rozetler (skor tablosu ve başka oyuncunun profili): tutar ve indirim bilgisi gitmez. */
export interface PlayerBadges {
  /** Destekçi rozeti (1–3; yoksa yok). */
  badge?: number;
  /** Kurucu destekçi (2026-12-02'den önce tek seferlik ödeyen). */
  founder?: boolean;
  /** Test pilotu (Google Play kapalı testine katıldı; 2026-12-09). */
  tester?: boolean;
  /** Katkı puanı (yoksa yok): rütbe rozeti bundan. */
  contrib?: number;
}

export interface LeaderRow extends PlayerBadges {
  rank: number;
  name: string;
  value: number;
  /** Yalnız oyuncunun kendi satırında: skoru gizli, tabloda sırası yok (rank 0). */
  hidden?: boolean;
}

/**
 * Başka bir oyuncunun profili (2026-12-15; skor tablosundaki profil düğmesi, sunucu /player): yalnız oyun bilgileri. Hesap
 * bilgisi (e-posta, tarihler, dil, kayıtlar, ödeme tutarı), geri bildirimler ve sandbox sonuçları gönderilmez. Skorlarını gizleyen
 * oyuncunun profili de yoktur.
 */
export interface PlayerProfile extends PlayerBadges {
  name: string;
  /** Oyuncunun etiketi (arkadaş eklemek için; kullanıcı isteği 2026-12-20). */
  tag?: string;
  /** Skorlarını gizliyor: yalnız etiketle (arkadaş listesinden) açılan profilde; ad, etiket ve rozetler gelir, skor gelmez. */
  hidden?: boolean;
  all: Record<Metric, number> | null;
  week: Record<Metric, number> | null;
  /** Tüm zamanlar sırası, tablodaki yerle aynı (eşit değerde ada göre); değeri 0 olan ölçütte 0. */
  ranks: Record<Metric, number> | null;
  campaigns: number;
  maps: MapStats[];
  nations?: NationStats[];
  aircraft?: AircraftStats[];
}
