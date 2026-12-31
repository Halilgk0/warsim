// WarSimBox sunucusu (Cloudflare Worker): oyunun dosyalarını Cloudflare'in varlık sunucusu verir, bu kod yalnız
// /api/* isteklerine bakar. Veritabanı D1 (migrations/).
//
// - Hesap: ad + şifre. Şifre tarayıcıda PBKDF2 ile uzatılır (bedava planda istek başına ~10 ms işlemci süresi var;
//   ağır özetleme sunucuda yapılamaz). Sunucu gelen istemci özetini rastgele tuzla SHA-256'dan geçirip saklar.
// - Hesap açılırken e-posta adresi ve Gizlilik/KVKK onayı zorunlu; eski hesaplar isterse sonradan ekler. Adres, ona
//   gönderilen 6 haneli kodla doğrulanmadan kaydedilmez. Kod gönderimi sınırlı (başkasının kutusuna yağdırılmasın, Gmail
//   sınırı aşılmasın). Yenilik e-postası izni ayrı ve isteğe bağlı (news_opt); e-postalar hesabın dilinde gider. Bir adresle
//   tek hesap (email_key): kod doğrulanmadan söylenmez, adresin kayıtlı olup olmadığını yalnız kutunun sahibi öğrenir. Adres
//   yalnız sahibinin profilinde döner; publicAccount'a girmez (tarayıcıda saklanmaz, skor tablosuna gitmez).
// - Oturum: rastgele belirteç; veritabanında yalnız özeti. Art arda 8 yanlış şifrede hesap 15 dakika kilitlenir.
// - Kurtarma kodu: hesap açılınca bir kez gösterilir; şifre unutulunca bununla yenilenir (kod da yenilenir).
// - Kayıtlar: gzip'li veri + liste için özet; otomatik kayıtlardan en yeni 3'ü, elle kayıtlardan en çok 30'u kalır.
// - İstatistik: istemci harekâtın o anki toplamlarını yollar; sunucu harekâtın önceki en yüksek değerlerine göre artışı
//   hesaplar, akla yatkınlık sınırlarıyla kırpar ve tüm zamanlar + bu haftanın toplamlarına ekler.
// - Geri bildirim: warsimbox@gmail.com kutusuna e-posta olarak gelir, veritabanına yazılmaz. Görüş ve öneri için e-postalı
//   hesap gerekir (Yanıtla düğmesi oyuncuya yazar); "Steam'de _ $ veririm" misafire de açık, misafir komutan adı yazar.
// - Haber e-postası: zamanlı görev dakikada bir, son haberi almamış ve izin vermiş tek hesaba gönderir (worker/newsMail.ts). Kime
//   gittiği news_seen listesinde "mail:<haber>" olarak durur; oyuncu bu önekle yazamaz, istemciye dönmez, hesapla silinir.
// - Yönetici: ADMIN_KEY gizli değişkeniyle hesap bilgisi (kimlik doğrulama soruları için), kurtarma kodu sıfırlama ve
//   hesap silme.
// - Destekçi paketi (2026-11-21): oyuncu seviyeyi seçer, sunucu Polar'da ödeme oturumu açar (hesap kimliği metadata'da),
//   ödeme Polar'ın sayfasında yapılır; kart bilgisi buraya gelmez. 2026-12-02'den beri aylık abonelik: Polar'ın imzalı
//   abonelik bildirimleri (subscription.*) support_subs'a, siparişler (order.*) support_orders'a yazılır; hesabın etkin seviyesi
//   kurucu seviyesi (eski tek seferlik ödemeler) ile süresi dolmamış aboneliğin büyüğüdür (shared.ts tierOf).
// - Günlük görevler (2026-12-14, /quests; src/net/quests.ts): her hesap her gün üç görev alır. İlerlemeyi oyun sayar ve bildirir,
//   burada günün en yüksek değeri tutulur; biten görevin hangar anahtarını burası bir kez verir.
// - Günlük mağaza (2026-12-18, /shop; src/net/shop.ts): günün dört görünümü herkese aynı, günde bir kez yenilenir, anahtarla alınır.
//   Dörtlüyü istek değil bu kod hesaplar. Anahtar bakiyesi ve görünümler hesapta; her değişiklik deftere yazılır (key_ledger).
// - Erken erişim (2026-12-18): anahtar, görünümler ve görevler ana oyundan ayrı (`wallet`): hesapta erken_* sütunları (her hesaba
//   30 anahtar), tablolarda eksi hesap numarası. Orada alınan ana oyuna geçmez; anahtar satın alınmaz, yalnız görevlerden gelir.
// - Zümrüt Kaplumbağa (2026-12-12): oyun parası, satıcı Xsolla (xsolla.ts); bakiyeyi yalnız Xsolla'nın imzalı bildirimi artırır.
//   Kaplumbağayla hangar anahtarı ve ek kayıt yeri alınır. Yalnız ana sunucuda.
// - Discord (2026-12-31, /discord; migration 0027): oyuncu Profil'de kısa bir kod alır, Discord sunucusundaki bota yazınca hesabı
//   bağlanır. Bot ayrı bir Worker'dır (warsimbox-discord) ve buraya yalnız Cloudflare içinden, DiscordGate ile gelir: kodu kullanır,
//   bağlı oyuncunun herkese açık profilini ve bağlı destekçilerin seviyesini okur (Discord'daki destekçi rolü). İnternetten açılan bir ucu yok.

import { WorkerEntrypoint } from 'cloudflare:workers';
import { CLAIM_DAYS, QUEST_BY_ID, QUEST_KEYS, SANTA_KEYS, cleanProgress, dailyPicks, questDay, questSeed, rerollPick, type QuestDayState } from '../src/net/quests';
import { LOOK_TOTAL, isLook, lookKey } from '../src/net/looks';
import { KEY_COST, WELCOME_KEYS, dailyOffers, shopDay, shopDayEnd } from '../src/net/shop';
import { FEEDBACK_ACTS, TESTER_TURTLES, FEEDBACK_MAX, LEGAL_VERSION, POLL, type PollReply, feedbackStep, type FeedbackAct, type FeedbackKind, type FeedbackStatus, METRICS, PRICE_MAX, SAVE_CLEANUP_DAYS, keepFor, validSlot, type LeaderRow, type Metric, type PlayerBadges, type PlayerProfile, type MapStats, type NationStats, type AircraftStats, type SandboxStats, type StatsReport, NATION_IDS, cleanEmail, cleanName, emailKey, nameKey, nameProblem, slotsFor, supportTier, validEmail, FEEDBACK_PER_DAY, contribMul, tierOf, type Tier, SUB_GRACE_MS, SUB_PAST_DUE_MS, REFUND_DAYS, REFUND_PLAY_SEC, EARLY_ACCESS_TIER, LEVEL_PRICES, levelCost, supportCurrency, type SupportCurrency, SUPPORT_MIN, SUPPORT_MAX, FOUNDER_UNTIL, PLAY_TEST_UNTIL, testerEnds, testerPrice, KEY_BUY_MAX, RENT_SLOTS, TURTLE_ITEMS, TURTLE_PACKS, isTurtleItem, rentActive, rentExtend, turtleMarket, turtleTax } from '../src/net/shared';
import { DISCORD_CODE_MS, makeDiscordCode, normDiscordCode, type DiscordLink, BLOCKS_MAX, REPORTS_PER_DAY, REPORT_REASONS, FRIENDS_MAX, FRIEND_REQUESTS_MAX, HERE_MS, ONLINE_MS, ROOMS_MAX, ROOM_ONLINE_STALE_MS, ROOM_SEATS_MAX, ROOM_SEATS_MIN, SEARCH_MAX, SEARCH_MIN, SEARCH_PREFIX_MIN, SEEN_EVERY_MS, cleanRoomName, cleanRoomSettings, isTag, makeTag, normTag, roomSlotsFor, type FoundPlayer, type FriendRoom, type FriendRow, type FriendState, type FriendsReply, type RoomInfo, type RoomInvite, type RoomMember } from '../src/net/social';
import { codeMail } from './codeMail';
import { RoomServer } from './room';
import { latestNewsMail, newsMail, unsubPage, unsubUrl } from './newsMail';
import { THANKS_PLAY_SEC, thanksMail } from './thanksMail';
import { feedbackListPage, feedbackMail, reviewPage } from './feedbackMail';
import { reportMail } from './reportMail';
import { feedbackStatusMail } from './feedbackStatusMail';
import { type MailEnv, mailReady, sendMail } from './mail';
import { type XsollaEnv, type XsollaEvent, type XsollaOrder, payPage, readOrder, xsollaNo, xsollaOk, xsollaReady, xsollaSandbox, xsollaSignature } from './xsolla';

interface Env extends MailEnv, XsollaEnv {
  DB: D1Database;
  ADMIN_KEY?: string;
  /** Oyunun dosyaları (dist/): olmayan adreste 404.html buradan. */
  ASSETS: Fetcher;
  /** Polar (destekçi paketi): kurum erişim belirteci, bildirim sırrı (whsec_…), ürün kimliği; API adresi (deneme: sandbox). */
  POLAR_TOKEN?: string;
  POLAR_WEBHOOK_SECRET?: string;
  POLAR_PRODUCT_ID?: string;
  /**
   * Aylık abonelik ürünleri (2026-12-02): 1., 2. ve 3. seviyenin Polar ürün kimlikleri, virgülle ayrılmış. Belirteç (POLAR_TOKEN)
   * şu izinleri ister: checkouts:write, subscriptions:write (seviye değişince eski aboneliği bitirmek), customer_sessions:write
   * (Aboneliği yönet sayfası).
   */
  POLAR_SUB_PRODUCTS?: string;
  POLAR_API?: string;
  /** Ödeme bitince dönülen site (yerelde http://localhost:5173). */
  SITE_URL?: string;
  /**
   * Sürüm (2026-12-03): "erken" erken erişim sunucusudur (erken.warsimbox.com, wrangler.erken.jsonc). Hesaplar ve oturumlar
   * ortak; kayıtlar ayrı tabloda (saves_erken), yalnız 3. seviye; skor sayılmaz; zamanlı görev ve Polar bildirimi yok.
   */
  EDITION?: string;
  /** Oda sunucuları (Durable Object, oda başına bir tane; worker/room.ts) ve oda biletinin imza anahtarı (yoksa ADMIN_KEY). */
  ROOMS?: DurableObjectNamespace;
  ROOM_KEY?: string;
  /** Masaüstü uygulamasının kurulumu (2026-12-22): KV'de parçalar ve bilgisi (`installer`; yükleme tools/launcher/yukle.mjs). */
  INDIR?: KVNamespace;
  /** Yalnız yerel denemede: isteğin geldiği ülke (kaplumbağanın ülke fiyatlarını denemek için). */
  DEV_COUNTRY?: string;
}

const isEarly = (env: Env): boolean => env.EDITION === 'erken';
/**
 * Odanın sürümü (migration 0022): erken erişim ve ana oyun aynı veritabanını kullanır, odaları ise ayrı Worker'ların oda
 * sunucularında (Durable Object) çalışır. Her sunucu yalnız kendi sürümünün odalarını açar, listeler, sayar ve gösterir.
 */
const editionOf = (env: Env): string => (isEarly(env) ? 'erken' : 'ana');
/** Kayıt tablosu: erken erişimin kayıtları ana oyunun kayıtlarına karışmaz. */
const saveTable = (env: Env): string => (isEarly(env) ? 'saves_erken' : 'saves');
/** Erken erişim sunucusuna giriş seviyesi (shared.ts EARLY_ACCESS_TIER). */
const canEarly = (a: AccountRow): boolean => accountTier(a) >= EARLY_ACCESS_TIER;

/**
 * Anahtar, görünüm ve görevlerin cüzdanı (2026-12-18, kullanıcı: erken erişimde alınanlar ana oyuna geçmez). Erken erişim sitesi
 * hesabın erken_* sütunlarını (her hesaba 30 anahtar, migration 0018) ve looks, key_ledger, quest_days, quest_claims tablolarında eksi
 * hesap numarasını kullanır. Sürüm bir dağıtımda değişmez: her istekte `api` seçer.
 */
interface Wallet { keys: 'keys' | 'erken_keys'; rev: 'looks_rev' | 'erken_looks_rev'; roll: 'shop_roll' | 'erken_shop_roll'; sign: 1 | -1 }
const MAIN_WALLET: Wallet = { keys: 'keys', rev: 'looks_rev', roll: 'shop_roll', sign: 1 };
const EARLY_WALLET: Wallet = { keys: 'erken_keys', rev: 'erken_looks_rev', roll: 'erken_shop_roll', sign: -1 };
let wallet = MAIN_WALLET;
/** Cüzdanın tablolardaki hesap numarası (erken erişimde eksi). */
const wid = (a: Pick<AccountRow, 'id'>): number => wallet.sign * a.id;
/** Hesaptaki anahtar, görünüm listesinin sürümü ve mağazanın yenilendiği gün (migration 0018'den önce sütun yok: 0). */
const keysOf = (a: AccountRow): number => a[wallet.keys] ?? 0;
const revOf = (a: AccountRow): number => a[wallet.rev] ?? 0;
const rollOf = (a: AccountRow): number => a[wallet.roll] ?? 0;

interface AccountRow {
  id: number;
  name: string;
  name_key: string;
  pass_salt: string;
  pass_hash: string;
  recovery_hash: string;
  created: number;
  last_login: number;
  no_tutorial: number;
  fails: number;
  locked_until: number;
  email: string | null;
  legal_version: string | null;
  news_opt: number;
  news_at: number | null;
  lang: string | null;
  /** Okunan haberlerin kimlikleri (JSON dizisi). */
  news_seen?: string;
  /** 1: skorlar herkese açık tabloda görünür (varsayılan), 0: gizli. */
  score_public: number;
  /** Fazla kayıt uyarısının ilk gösterildiği an (ms; migration 0008). Kayıt sayısı yerlere sığınca boşalır. */
  saves_warned?: number | null;
  /** Destekçi paketi toplamı (sent, iadeler düşülmüş; migration 0009), seviyesi (0–3) ve sayılan ödeme sayısı (0010). */
  support_cents?: number;
  support_tier?: number;
  support_count?: number;
  /** Geçerli abonelik (migration 0013): seviye, geçerli olduğu son an, dönem sonu, yenilenecek mi; şimdiye kadarki en yüksek seviye. */
  sub_level?: number;
  sub_until?: number;
  sub_end?: number;
  sub_renews?: number;
  support_peak?: number;
  /** Katkı puanı (migration 0011): incelenen geri bildirimlerin toplamı. */
  contrib?: number;
  /** Test pilotu (migration 0016): işaretlendiği an (0: değil), nasıl ('play' / 'admin'), indirimin başladığı an. */
  tester_at?: number;
  tester_how?: string | null;
  tester_from?: number | null;
  /** Hangar anahtarı, görünüm listesinin sürümü, günlük mağazanın en son yenilendiği gün (migration 0018). */
  keys?: number;
  looks_rev?: number;
  shop_roll?: number;
  /** Erken erişim sitesinin aynı üç değeri (migration 0018; `wallet`). */
  erken_keys?: number;
  erken_looks_rev?: number;
  erken_shop_roll?: number;
  /** Zümrüt Kaplumbağa (migration 0026): bakiye, kiralık kayıt yerinin bitişi (ms), hiç kiralandı mı. */
  turtles?: number;
  slot_rent_until?: number | null;
  slot_rent_ever?: number;
  /** Oyuncu etiketi (migration 0020; null: henüz verilmedi, undefined: sütun yok) ve son görülme anı. */
  tag?: string | null;
  seen_at?: number;
}

const NEWS_SEEN_MAX = 200;
const SESSION_DAYS = 90;
const MAX_FAILS = 8;
const LOCK_MS = 15 * 60 * 1000;
/** Yersiz kayıt sınırları: yalnız kayıt yerlerinden (2026-11-10) önceki istemciler için. */
const AUTO_KEEP = 3;
const MANUAL_MAX = 30;
const SAVE_MAX_BYTES = 1_500_000;
const CODE_MS = 10 * 60 * 1000;
const CODE_GAP_MS = 60 * 1000;
const CODE_TRIES = 5;
const DAY_MS = 86400000;
/** Gönderim sınırları: adres başına, IP başına (telefon operatörlerinde çok oyuncu aynı IP'de olabilir), toplam (Gmail ~500/gün). */
const LIMIT_ADDRESS = { max: 6, ms: DAY_MS };
const LIMIT_IP = { max: 20, ms: 60 * 60 * 1000 };
const LIMIT_ALL = { max: 400, ms: DAY_MS };
/** Discord bağlama kodu: hesap başına saatte (her basışta yenisi). */
const LIMIT_DISCORD = { max: 20, ms: 60 * 60 * 1000 };
/** Geri bildirim sınırları: hesap (günde shared.ts FEEDBACK_PER_DAY) ve misafir (IP) başına, toplam. Kodlarla birlikte Gmail'in
 * günlük sınırının altında kalır. */
const LIMIT_FB_GUEST = { max: 5, ms: 60 * 60 * 1000 };
const LIMIT_FB_ALL = { max: 50, ms: DAY_MS };
/** Oyuncu bildirimleri toplamı (aynı Gmail kutusu, ayrı sayaç). */
const LIMIT_REPORT_ALL = { max: 40, ms: DAY_MS };

// ---------------------------------------------------------------- yardımcılar

const enc = new TextEncoder();

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });
}

/** Hata: istemci kodu kendi dilinde iletiye çevirir. */
const fail = (status: number, error: string, extra: Record<string, unknown> = {}) => json({ error, ...extra }, status);

/** Sunucunun kendi sayfaları. `no-transform`: Cloudflare ziyaret ölçüm betiğini ekleyemez (public/_headers ile aynı neden). */
const htmlPage = (status: number, body: BodyInit | null, extra: Record<string, string> = {}): Response =>
  new Response(body, { status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store, no-transform', ...extra } });

function hex(buf: ArrayBuffer | Uint8Array): string {
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function randomHex(bytes: number): string {
  return hex(crypto.getRandomValues(new Uint8Array(bytes)));
}

async function sha256(text: string): Promise<string> {
  return hex(await crypto.subtle.digest('SHA-256', enc.encode(text)));
}

/** Sabit süreli karşılaştırma (yanıt süresinden özet sızmasın). */
function same(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

/** Kurtarma kodu: 12 karakter, karışmayan harf ve rakamlar (0/O, 1/I yok), 4'lü gruplar. */
function newRecoveryCode(): string {
  const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const r = crypto.getRandomValues(new Uint8Array(12));
  const s = [...r].map((x) => A[x % A.length]).join('');
  return `${s.slice(0, 4)}-${s.slice(4, 8)}-${s.slice(8)}`;
}

const normCode = (c: string): string => c.toUpperCase().replace(/[^A-Z0-9]/g, '');

/** İstemci özeti: 64 haneli onaltılık (PBKDF2 çıktısı). */
const validClientHash = (h: unknown): h is string => typeof h === 'string' && /^[0-9a-f]{64}$/.test(h);

async function passHash(salt: string, clientHash: string): Promise<string> {
  return sha256(`${salt}:${clientHash}`);
}

/** ISO hafta (UTC, pazartesi başlar): '2026-W44'. */
function isoWeek(t: number): string {
  const d = new Date(t);
  const day = (d.getUTCDay() + 6) % 7;
  d.setUTCDate(d.getUTCDate() - day + 3);
  const year = d.getUTCFullYear();
  const jan4 = new Date(Date.UTC(year, 0, 4));
  const week = 1 + Math.round(((d.getTime() - jan4.getTime()) / 86400000 - 3 + ((jan4.getUTCDay() + 6) % 7)) / 7);
  return `${year}-W${String(week).padStart(2, '0')}`;
}

async function body<T>(req: Request): Promise<T | null> {
  try {
    return (await req.json()) as T;
  } catch {
    return null;
  }
}

function newsSeenList(a: AccountRow): string[] {
  try {
    const v: unknown = JSON.parse(a.news_seen ?? '[]');
    return Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string' && !x.startsWith('mail:')) : [];
  } catch {
    return [];
  }
}

/** Hesabın sahibine dönen bilgi (tarayıcıda saklanır; skor tablosuna gitmez). */
const publicAccount = (a: AccountRow) => {
  const cents = a.support_cents ?? 0;
  const tier = accountTier(a);
  const sub = a.sub_level ? { level: a.sub_level, until: a.sub_until ?? 0, end: a.sub_end ?? 0, renews: !!a.sub_renews } : undefined;
  return {
    name: a.name, key: a.name_key, created: a.created, lastLogin: a.last_login, noTutorial: !!a.no_tutorial, hasEmail: !!a.email, lang: a.lang, newsSeen: newsSeenList(a),
    support: cents, supportCount: a.support_count ?? 0, founder: supportTier(cents), pioneer: (a.support_tier ?? 0) > 0, sub, peak: supportPeak(a), badge: tier, slots: accountSlots(a), contrib: a.contrib ?? 0,
    // Hangar anahtarı ve günlük mağaza (migration 0018; uygulanmadan önce sütunlar yok). Erken erişim sitesinde kendi cüzdanı
    keys: keysOf(a), looksRev: revOf(a), shopRoll: rollOf(a),
    // Kaplumbağa ve kiralık kayıt yeri (migration 0026; uygulanmadan önce sütunlar yok)
    turtles: a.turtles ?? 0, rentUntil: a.slot_rent_until ?? null, rentEver: !!a.slot_rent_ever,
    // Test pilotu: yalnız işaretli hesaba (indirimin başladığı ve bittiği an; başlamadıysa from yok)
    tester: a.tester_at ? { from: a.tester_from ?? null, until: testerEnds(a.tester_from) } : undefined,
    // Oyuncu etiketi (migration 0020; arkadaş araması): profilde büyük harfle
    tag: a.tag ?? null,
  };
};

/** Test pilotu indirimi şu an geçerli mi (işaretli, başlamış, 14 günü dolmamış). */
const testerOn = (a: AccountRow, now = Date.now()): boolean => !!a.tester_at && !!a.tester_from && now < testerEnds(a.tester_from);

/** Hesabın etkin destekçi seviyesi (kurucu seviyesi ya da süresi dolmamış abonelik; shared.ts tierOf). */
function accountTier(a: Pick<AccountRow, 'support_cents' | 'sub_level' | 'sub_until'>, now = Date.now()): Tier {
  return tierOf(supportTier(a.support_cents ?? 0), a.sub_level ?? 0, a.sub_until ?? 0, now);
}

/** Şimdiye kadarki en yüksek seviye (kayıt tutma; migration 0013'ten önce yazılmamışsa kurucu seviyesi). */
const supportPeak = (a: Pick<AccountRow, 'support_cents' | 'support_peak'>): number => Math.max(a.support_peak ?? 0, supportTier(a.support_cents ?? 0));

/** Hesabın tutabileceği kayıt sayısı (abonelik bitince fazladan yerlerdeki kayıtlar silinmez). */
const accountKeep = (a: AccountRow): number => keepFor(a.created, accountTier(a), supportPeak(a), !!a.slot_rent_ever);

/** Hesabın kayıt yeri sayısı: destekçi seviyesinin yerleri + süresi dolmamış kiralık yer (kaplumbağa). */
const accountSlots = (a: AccountRow, now = Date.now()): number =>
  slotsFor(accountTier(a, now)) + (rentActive(a.slot_rent_until, now) ? RENT_SLOTS : 0);

/** Geçerli dil kodu ya da yok. */
const langCode = (v: unknown): 'tr' | 'en' | null => (v === 'tr' || v === 'en' ? v : null);

async function openSession(env: Env, accountId: number): Promise<string> {
  const token = randomHex(32);
  const now = Date.now();
  await env.DB.batch([
    env.DB.prepare('INSERT INTO sessions (token_hash, account_id, created, expires) VALUES (?, ?, ?, ?)')
      .bind(await sha256(token), accountId, now, now + SESSION_DAYS * 86400000),
    // Süresi dolan oturumlar burada temizlenir (zamanlanmış iş yok)
    env.DB.prepare('DELETE FROM sessions WHERE expires <= ?').bind(now),
  ]);
  return token;
}

async function authed(req: Request, env: Env): Promise<AccountRow | null> {
  const m = /^Bearer ([0-9a-f]{64})$/.exec(req.headers.get('authorization') ?? '');
  if (!m) return null;
  const row = await env.DB.prepare(
    'SELECT a.* FROM sessions s JOIN accounts a ON a.id = s.account_id WHERE s.token_hash = ? AND s.expires > ?',
  ).bind(await sha256(m[1]), Date.now()).first<AccountRow>();
  if (row) await noteSeen(env, row);
  return row ?? null;
}

/**
 * Oturumlu istekte (migration 0020): etiketi olmayan hesaba etiket verilir, son görülme anı en çok SEEN_EVERY_MS'de bir yazılır
 * (arkadaş listesinde "çevrimiçi"). Sütunlar yoksa (migration uygulanmadan) hiçbir şey yapmaz.
 */
async function noteSeen(env: Env, a: AccountRow): Promise<void> {
  if (a.tag === undefined) return;
  try {
    if (a.tag === null) await ensureTag(env, a);
    const now = Date.now();
    if (now - (a.seen_at ?? 0) >= SEEN_EVERY_MS) {
      await env.DB.prepare('UPDATE accounts SET seen_at = ? WHERE id = ?').bind(now, a.id).run();
      a.seen_at = now;
    }
  } catch (e) {
    console.error('etiket', e);
  }
}

/** Zamanlı görev: etiketi olmayan eski hesaplara sırayla etiket (sütun yoksa sessizce geçer). */
async function backfillTags(env: Env): Promise<void> {
  const { results } = await env.DB.prepare('SELECT id, tag FROM accounts WHERE tag IS NULL LIMIT 40').all<{ id: number; tag: string | null }>();
  for (const r of results) await ensureTag(env, r);
}

/** crypto ile [0, n) tam sayı (etiket üretimi; n ≤ 256, kayma payı önemsiz olsun diye 32 bit). */
const randInt = (n: number): number => crypto.getRandomValues(new Uint32Array(1))[0] % n;

/** Hesabın etiketi yoksa verir (benzersiz: çakışırsa yeniden). Hesap satırına da yazar. */
async function ensureTag(env: Env, a: Pick<AccountRow, 'id' | 'tag'>): Promise<string | null> {
  if (a.tag) return a.tag;
  for (let i = 0; i < 6; i++) {
    const tag = makeTag(randInt);
    try {
      const r = await env.DB.prepare('UPDATE accounts SET tag = ? WHERE id = ? AND tag IS NULL').bind(tag, a.id).run();
      if (r.meta.changes) return (a.tag = tag);
      // Başka bir istek az önce verdi
      const cur = await env.DB.prepare('SELECT tag FROM accounts WHERE id = ?').bind(a.id).first<{ tag: string | null }>();
      if (cur?.tag) return (a.tag = cur.tag);
    } catch {
      /* etiket başka hesapta (benzersiz dizin): yeniden üret */
    }
  }
  return null;
}

/** Kilit ve yanlış deneme sayacı. true: deneme yapılabilir. */
function unlocked(a: AccountRow): boolean {
  return a.locked_until <= Date.now();
}

async function noteFail(env: Env, a: AccountRow): Promise<Response> {
  const fails = a.fails + 1;
  const lock = fails >= MAX_FAILS ? Date.now() + LOCK_MS : 0;
  await env.DB.prepare('UPDATE accounts SET fails = ?, locked_until = ? WHERE id = ?').bind(lock ? 0 : fails, lock, a.id).run();
  return lock ? fail(429, 'locked', { until: lock }) : fail(401, 'wrong', { left: MAX_FAILS - fails });
}

// ---------------------------------------------------------------- e-posta doğrulama

const codeHash = (email: string, code: string): Promise<string> => sha256(`${email}:${code}`);

/** Sınır sayaçlarını artırır; biri aşıldıysa true. Süresi dolan pencere baştan başlar. */
async function limited(env: Env, list: { key: string; max: number; ms: number }[], now: number): Promise<boolean> {
  const res = await env.DB.batch<{ count: number }>(list.map((l) => env.DB.prepare(
    `INSERT INTO mail_limits (key, window_start, count) VALUES (?1, ?2, 1)
     ON CONFLICT (key) DO UPDATE SET count = CASE WHEN window_start <= ?3 THEN 1 ELSE count + 1 END,
       window_start = CASE WHEN window_start <= ?3 THEN ?2 ELSE window_start END
     RETURNING count`,
  ).bind(l.key, now, now - l.ms)));
  return res.some((r, i) => r.results[0].count > list[i].max);
}

const clientIp = (req: Request): string => req.headers.get('cf-connecting-ip') ?? 'yerel';

/**
 * Geri bildirim: hata raporu ya da öneri, e-postalı hesapla (ad hesaptan; oyuncu değiştiremez). warsimbox@gmail.com'a e-posta
 * olur. Oyuncu "incelensin" derse mesaj saklanır, e-postada karar düğmeleri olur (katkı puanı, 2026-11-24). Eski sürümlerin
 * "Steam'de _ $ veririm" fiyatı (misafir de) hâlâ kabul edilir: önbellekteki eski paket bir süre daha çalışır.
 */
async function sendFeedback(req: Request, env: Env): Promise<Response> {
  const a = await authed(req, env);
  const b = await body<{ message?: string; price?: number | null; name?: string; lang?: string; kind?: string; review?: boolean; diag?: string }>(req);
  const message = String(b?.message ?? '').trim().slice(0, FEEDBACK_MAX);
  const price = b?.price === null || b?.price === undefined ? null : Number(b.price);
  if (price !== null && (!Number.isFinite(price) || price < 0 || price > PRICE_MAX)) return fail(400, 'bad_price');
  if (!message && price === null) return fail(400, 'feedback_empty');
  if (message && !a) return fail(401, 'need_account');
  if (message && !a!.email) return fail(403, 'need_email');
  const kind: FeedbackKind | null = b?.kind === 'bug' || b?.kind === 'idea' ? b.kind : null;
  const name = a?.name ?? cleanName(String(b?.name ?? ''));
  const problem = nameProblem(name);
  if (problem) return fail(400, `name_${problem}`);
  if (!mailReady(env)) return fail(503, 'mail_off');
  const now = Date.now();
  const who = a
    ? { key: `fb:hesap:${a.id}`, max: FEEDBACK_PER_DAY, ms: DAY_MS }
    : { key: `fb:ip:${await sha256(clientIp(req))}`, ...LIMIT_FB_GUEST };
  if (await limited(env, [who, { key: 'fb:all', ...LIMIT_FB_ALL }], now)) return fail(429, 'feedback_limit');
  // İnceleme: yalnız türü seçilmiş, hesapla yazılmış mesaj
  let id: number | null = null;
  if (b?.review && message && kind && a && env.ADMIN_KEY) {
    const row = await env.DB.prepare("INSERT INTO feedback (account_id, kind, message, status, points, created, updated) VALUES (?, ?, ?, 'review', 0, ?, ?) RETURNING id")
      .bind(a.id, kind, message, now, now).first<{ id: number }>();
    id = row?.id ?? null;
  }
  try {
    const email = a?.email ?? null;
    const links = id !== null && kind ? await reviewLinks(env, id, kind) : null;
    const list = id !== null ? await feedbackListUrl(env) : null;
    await sendMail(env, env.MAIL_FROM!, feedbackMail({ name, email, lang: a?.lang ?? langCode(b?.lang), message, price, kind, id, links, list, diag: kind === 'bug' && message ? String(b?.diag ?? '').replace(/[\u0000-\u001f]/g, ' ').slice(0, 900) || null : null }), email);
  } catch (e) {
    console.error(e);
    if (id !== null) await env.DB.prepare('DELETE FROM feedback WHERE id = ?').bind(id).run();
    return fail(502, 'mail_failed');
  }
  return json({ ok: true, review: id !== null });
}

/** Karar bağlantısının imzası: yönetici anahtarıyla, mesaj ve işlem başına (tahmin edilemez, başka işleme taşınamaz). */
const reviewToken = (env: Env, id: number, act: FeedbackAct): Promise<string> => sha256(`fb-review:${id}:${act}:${env.ADMIN_KEY ?? ''}`);

/** Tüm geri bildirimler sayfasının imzası ve adresi (her yönetici e-postasında ve onay sayfasında). */
const listToken = (env: Env): Promise<string> => sha256(`fb-list:${env.ADMIN_KEY ?? ''}`);
async function feedbackListUrl(env: Env): Promise<string> {
  const site = (env.SITE_URL ?? 'https://warsimbox.com').replace(/\/$/, '');
  return `${site}/api/feedback/list?t=${await listToken(env)}`;
}

/** Bu durumda geçerli karar bağlantıları (sayfada yalnız yapılabilecek düğmeler görünür). */
async function validLinks(env: Env, f: { id: number; kind: FeedbackKind; status: FeedbackStatus }): Promise<{ act: FeedbackAct; url: string }[]> {
  return (await reviewLinks(env, f.id, f.kind)).filter((l) => feedbackStep(f.kind, f.status, l.act));
}

/** Yöneticinin e-postasındaki karar düğmeleri (türe göre): işlem ve adres. */
async function reviewLinks(env: Env, id: number, kind: FeedbackKind): Promise<{ act: FeedbackAct; url: string }[]> {
  const site = (env.SITE_URL ?? 'https://warsimbox.com').replace(/\/$/, '');
  const acts: FeedbackAct[] = kind === 'bug' ? ['verify', 'done', 'reject', 'dup'] : ['accept', 'done', 'reject', 'dup'];
  return Promise.all(acts.map(async (act) => ({ act, url: `${site}/api/feedback/review?id=${id}&a=${act}&t=${await reviewToken(env, id, act)}` })));
}

interface FeedbackRow { id: number; account_id: number; kind: FeedbackKind; message: string; status: FeedbackStatus; points: number; created: number; updated: number; note: string | null; name: string | null; email: string | null; lang: string | null; cents?: number | null; sub_level?: number | null; sub_until?: number | null }

/** Yöneticinin notunun en büyük uzunluğu (oyuncunun e-postasına ve Profil'ine gider). */
const NOTE_MAX = 500;

/**
 * Yöneticinin kararı (e-postadaki düğme): GET onay sayfasını gösterir (Gmail ve tarayıcılar bağlantıyı kendiliğinden açabilir,
 * puan yalnız sayfadaki "Onayla" ile verilir), POST uygular: durum ve puan değişir, hesabın toplamı yeniden hesaplanır, oyuncuya
 * durum e-postası gider (hizmet bildirimi: yenilik izninden bağımsız).
 */
async function reviewFeedback(req: Request, env: Env, url: URL): Promise<Response> {
  const page = (status: number, html: string) => htmlPage(status, html, { 'x-robots-tag': 'noindex' });
  const id = Number(url.searchParams.get('id'));
  const act = url.searchParams.get('a') as FeedbackAct;
  if (!env.ADMIN_KEY || !Number.isInteger(id) || !FEEDBACK_ACTS.includes(act) || !same(url.searchParams.get('t') ?? '', await reviewToken(env, id, act))) {
    return page(400, reviewPage({ state: 'bad' }));
  }
  const f = await env.DB.prepare('SELECT f.*, a.name AS name, a.email AS email, a.lang AS lang, a.support_cents AS cents, a.sub_level AS sub_level, a.sub_until AS sub_until FROM feedback f LEFT JOIN accounts a ON a.id = f.account_id WHERE f.id = ?')
    .bind(id).first<FeedbackRow>();
  if (!f) return page(404, reviewPage({ state: 'gone' }));
  const raw = feedbackStep(f.kind, f.status, act);
  // Destekçi seviyesi puanı artırır (shared.ts contribMul; karar anındaki seviye)
  const step = raw ? { ...raw, add: Math.round(raw.add * contribMul(accountTier({ support_cents: f.cents ?? 0, sub_level: f.sub_level ?? 0, sub_until: f.sub_until ?? 0 }))) } : null;
  const list = await feedbackListUrl(env);
  if (req.method !== 'POST') return page(200, reviewPage({ state: step ? 'ask' : 'stale', f, act, add: step?.add ?? 0, links: await validLinks(env, f), list }));
  if (!step) return page(409, reviewPage({ state: 'stale', f, act, add: 0, links: await validLinks(env, f), list }));
  const form = await req.formData().catch(() => null);
  const note = String(form?.get('note') ?? '').trim().slice(0, NOTE_MAX) || null;
  const now = Date.now();
  // Aynı anda iki onay gelirse yalnız biri geçer (durum hâlâ okunduğu gibiyse); boş not önceki notu silmez
  const upd = await env.DB.prepare('UPDATE feedback SET status = ?, points = points + ?, updated = ?, note = COALESCE(?, note) WHERE id = ? AND status = ?')
    .bind(step.status, step.add, now, note, id, f.status).run();
  if (!upd.meta.changes) return page(409, reviewPage({ state: 'stale', f, act, add: 0, links: await validLinks(env, f), list }));
  const sum = await env.DB.prepare('UPDATE accounts SET contrib = (SELECT COALESCE(SUM(points), 0) FROM feedback WHERE account_id = ?1) WHERE id = ?1 RETURNING contrib')
    .bind(f.account_id).first<{ contrib: number }>();
  const total = sum?.contrib ?? 0;
  let mailed = false;
  if (f.email && mailReady(env)) {
    try {
      await sendMail(env, f.email, feedbackStatusMail({ name: f.name ?? '', lang: f.lang, kind: f.kind, status: step.status, add: step.add, total, message: f.message, note }));
      mailed = true;
    } catch (e) {
      console.error(e);
    }
  }
  const after = { ...f, status: step.status, points: f.points + step.add, updated: now, note: note ?? f.note };
  return page(200, reviewPage({ state: 'done', f: after, act, add: step.add, total, mailed, links: await validLinks(env, after), list }));
}

/** Tüm geri bildirimler (yöneticinin imzalı bağlantısı): bekleyenler önce, durum, puan, not ve geçerli karar düğmeleri. */
async function feedbackList(env: Env, url: URL): Promise<Response> {
  const page = (status: number, html: string) => htmlPage(status, html, { 'x-robots-tag': 'noindex' });
  if (!env.ADMIN_KEY || !same(url.searchParams.get('t') ?? '', await listToken(env))) return page(400, reviewPage({ state: 'bad' }));
  const { results } = await env.DB.prepare(
    "SELECT f.id, f.kind, f.status, f.points, f.created, f.updated, f.note, substr(f.message, 1, 400) AS message, a.name AS name FROM feedback f LEFT JOIN accounts a ON a.id = f.account_id ORDER BY CASE f.status WHEN 'review' THEN 0 WHEN 'verified' THEN 1 WHEN 'accepted' THEN 1 ELSE 2 END, f.created DESC LIMIT 200",
  ).all<{ id: number; kind: FeedbackKind; status: FeedbackStatus; points: number; created: number; updated: number; note: string | null; message: string; name: string | null }>();
  const rows = await Promise.all(results.map(async (r) => ({ ...r, links: await validLinks(env, r) })));
  return page(200, feedbackListPage(rows));
}

/** Yönetici aracı: kararı ve "yapıldı"yı bekleyen mesajlar, karar bağlantılarıyla. */
async function adminFeedback(req: Request, env: Env): Promise<Response> {
  if (!env.ADMIN_KEY || !same(req.headers.get('x-admin-key') ?? '', env.ADMIN_KEY)) return fail(403, 'forbidden');
  const { results } = await env.DB.prepare(
    "SELECT f.id, f.kind, f.status, f.points, f.created, substr(f.message, 1, 300) AS text, a.name AS name FROM feedback f LEFT JOIN accounts a ON a.id = f.account_id WHERE f.status IN ('review', 'verified', 'accepted') ORDER BY f.created ASC LIMIT 100",
  ).all<{ id: number; kind: FeedbackKind; status: FeedbackStatus; points: number; created: number; text: string; name: string | null }>();
  const list = await Promise.all(results.map(async (r) => ({ ...r, created: new Date(r.created).toISOString(), links: await reviewLinks(env, r.id, r.kind) })));
  return json({ open: list });
}

/** Doğrulama kodu gönder. Hesap açarken ad da gelir: alınmışsa kod gönderilmeden söylenir. */
async function emailCode(req: Request, env: Env): Promise<Response> {
  const b = await body<{ email?: string; name?: string; lang?: string }>(req);
  const email = cleanEmail(String(b?.email ?? ''));
  if (!validEmail(email)) return fail(400, 'email_bad');
  if (typeof b?.name === 'string') {
    const problem = nameProblem(b.name);
    if (problem) return fail(400, `name_${problem}`);
    if (await env.DB.prepare('SELECT 1 FROM accounts WHERE name_key = ?').bind(nameKey(b.name)).first()) return fail(409, 'taken');
  }
  if (!mailReady(env)) return fail(503, 'mail_off');
  const now = Date.now();
  const prev = await env.DB.prepare('SELECT sent_at FROM email_codes WHERE email = ?').bind(email).first<{ sent_at: number }>();
  const wait = prev ? Math.ceil((prev.sent_at + CODE_GAP_MS - now) / 1000) : 0;
  if (wait > 0) return fail(429, 'mail_wait', { wait });
  if (await limited(env, [
    // Aynı kutuya giden yazımlar sınırı aşamasın
    { key: `to:${await sha256(emailKey(email))}`, ...LIMIT_ADDRESS },
    { key: `ip:${await sha256(clientIp(req))}`, ...LIMIT_IP },
    { key: 'all', ...LIMIT_ALL },
  ], now)) return fail(429, 'mail_limit');
  const n = crypto.getRandomValues(new Uint32Array(1))[0] % 1000000;
  const code = String(n).padStart(6, '0');
  await env.DB.batch([
    env.DB.prepare('DELETE FROM email_codes WHERE expires <= ?').bind(now),
    env.DB.prepare('DELETE FROM mail_limits WHERE window_start <= ?').bind(now - 2 * DAY_MS),
    env.DB.prepare('INSERT OR REPLACE INTO email_codes (email, code_hash, expires, tries, sent_at) VALUES (?, ?, ?, 0, ?)')
      .bind(email, await codeHash(email, code), now + CODE_MS, now),
  ]);
  try {
    await sendMail(env, email, codeMail(code, b?.lang === 'en'));
  } catch (e) {
    console.error(e);
    await env.DB.prepare('DELETE FROM email_codes WHERE email = ?').bind(email).run();
    return fail(502, 'mail_failed');
  }
  return json({ ok: true });
}

/** Kodu denetler: doğruysa kod silinir ve null döner, değilse hata yanıtı (art arda yanlışta kod geçersiz olur). */
async function wrongCode(env: Env, email: string, code: unknown): Promise<Response | null> {
  const row = await env.DB.prepare('SELECT code_hash, expires, tries FROM email_codes WHERE email = ?').bind(email)
    .first<{ code_hash: string; expires: number; tries: number }>();
  if (!row || row.expires <= Date.now()) return fail(400, 'code_expired');
  if (same(await codeHash(email, String(code ?? '').replace(/\D/g, '')), row.code_hash)) {
    await env.DB.prepare('DELETE FROM email_codes WHERE email = ?').bind(email).run();
    return null;
  }
  const left = CODE_TRIES - row.tries - 1;
  if (left > 0) await env.DB.prepare('UPDATE email_codes SET tries = tries + 1 WHERE email = ?').bind(email).run();
  else await env.DB.prepare('DELETE FROM email_codes WHERE email = ?').bind(email).run();
  return left > 0 ? fail(400, 'code_wrong', { left }) : fail(400, 'code_expired');
}

/** Adres başka bir hesapta mı (accountId: bu hesabın kendisi sayılmaz). Kod doğrulandıktan sonra sorulur. */
async function emailTaken(env: Env, email: string, accountId = 0): Promise<boolean> {
  return !!(await env.DB.prepare('SELECT 1 FROM accounts WHERE email_key = ? AND id != ?').bind(emailKey(email), accountId).first());
}

// ---------------------------------------------------------------- hesap

/** Hesabı ve ona bağlı bütün verileri siler. Hesaba bağlı yeni tablo eklenirse buraya da eklenmeli. */
async function eraseAccount(env: Env, a: AccountRow): Promise<{ sessions: number; saves: number; campaigns: number; stats: number }> {
  // Süren destekçi aboneliği Polar'da bitirilir: silinen hesap için bir daha ücret alınmasın
  const live = await env.DB.prepare("SELECT id FROM support_subs WHERE account_id = ? AND ended IS NULL AND status IN ('active', 'trialing', 'past_due')").bind(a.id).all<{ id: string }>();
  for (const r of live.results) await revokeSub(env, r.id);
  // Uçak istatistiği (migration 0017): ayrı, tablo yoksa (migration uygulanmadan) hesap silme yine sürer
  await env.DB.prepare('DELETE FROM campaign_aircraft WHERE account_id = ?').bind(a.id).run().catch(() => undefined);
  // Anahtar, görünümler ve günlük görevler (migration 0018; erken erişimin satırları eksi numarayla): tablo yoksa hesap silme yine sürer
  // Anket oyu (migration 0025): tablo yoksa hesap silme yine sürer
  await env.DB.prepare('DELETE FROM poll_votes WHERE account_id = ?').bind(a.id).run().catch(() => undefined);
  for (const t of ['looks', 'key_ledger', 'quest_days', 'quest_claims']) await env.DB.prepare(`DELETE FROM ${t} WHERE account_id IN (?1, -?1)`).bind(a.id).run().catch(() => undefined);
  // Kaplumbağa defteri ve siparişleri (migration 0026)
  for (const t of ['turtle_ledger', 'turtle_orders']) await env.DB.prepare(`DELETE FROM ${t} WHERE account_id = ?`).bind(a.id).run().catch(() => undefined);
  // Discord bağlantısı ve kodu (migration 0027)
  for (const t of ['discord_links', 'discord_codes']) await env.DB.prepare(`DELETE FROM ${t} WHERE account_id = ?`).bind(a.id).run().catch(() => undefined);
  // Arkadaşlar ve odalar (migration 0020): kurduğu odalar herkesten silinir (kuranın silmesi gibi), üyelikleri ve davetleri gider.
  // Öteki üyelerin kaydındaki tarafı oyunda kalır (adı oda kaydında). Tablo yoksa hesap silme yine sürer
  await eraseSocial(env, a.id).catch(() => undefined);
  const done = await env.DB.batch([
    // saves_erken: erken erişim sunucusunun kayıtları (migration 0015)
    ...['sessions', 'saves', 'campaigns', 'stats', 'support_orders', 'support_subs', 'feedback', 'saves_erken'].map((t) => env.DB.prepare(`DELETE FROM ${t} WHERE account_id = ?`).bind(a.id)),
    env.DB.prepare('DELETE FROM email_codes WHERE email = ?').bind(a.email ?? ''),
    env.DB.prepare('DELETE FROM accounts WHERE id = ?').bind(a.id),
  ]);
  const [sessions, saves, campaigns, stats] = done.map((r) => r.meta.changes);
  return { sessions, saves: saves + (done[7]?.meta.changes ?? 0), campaigns, stats };
}

/** Oyuncu kendi hesabını siler: şifre gerekir. */
async function deleteMe(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ pass?: string }>(req);
  if (!validClientHash(b?.pass)) return fail(400, 'bad_pass');
  if (!unlocked(a)) return fail(429, 'locked', { until: a.locked_until });
  if (!same(await passHash(a.pass_salt, b!.pass!), a.pass_hash)) return noteFail(env, a);
  await eraseAccount(env, a);
  return json({ ok: true });
}

async function register(req: Request, env: Env): Promise<Response> {
  const b = await body<{ name?: string; pass?: string; email?: string; code?: string; accepted?: boolean; news?: boolean; lang?: string }>(req);
  const name = cleanName(b?.name ?? '');
  const problem = nameProblem(name);
  if (problem) return fail(400, `name_${problem}`);
  if (!validClientHash(b?.pass)) return fail(400, 'bad_pass');
  // Eski adresteki paket e-posta sormaz: oradaki eski oyuncular kayıtlarını taşımak için hesap açabilsin
  const email = req.headers.get('origin') === OLD_ORIGIN ? null : cleanEmail(String(b?.email ?? ''));
  if (email !== null) {
    if (!validEmail(email)) return fail(400, 'email_bad');
    if (b?.accepted !== true) return fail(400, 'not_accepted');
  }
  const key = nameKey(name);
  if (await env.DB.prepare('SELECT 1 FROM accounts WHERE name_key = ?').bind(key).first()) return fail(409, 'taken');
  // Kod en sonda: yanlış ad ya da şifre yüzünden harcanmasın
  if (email !== null) {
    const bad = await wrongCode(env, email, b?.code);
    if (bad) return bad;
    if (await emailTaken(env, email)) return fail(409, 'email_taken');
  }
  const salt = randomHex(16);
  const code = newRecoveryCode();
  const now = Date.now();
  const news = !!email && b?.news === true;
  const res = await env.DB.prepare(
    `INSERT INTO accounts (name, name_key, pass_salt, pass_hash, recovery_hash, created, last_login, email, email_key, legal_version, legal_at, news_opt, news_at, lang)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
  ).bind(name, key, salt, await passHash(salt, b!.pass!), await sha256(normCode(code)), now, now, email, email && emailKey(email), email && LEGAL_VERSION, email && now, news ? 1 : 0, news ? now : null, langCode(b?.lang)).run();
  const id = res.meta.last_row_id;
  const acc = await env.DB.prepare('SELECT * FROM accounts WHERE id = ?').bind(id).first<AccountRow>();
  // Oyuncu etiketi hesap açılırken (migration 0020)
  await noteSeen(env, acc!);
  return json({ token: await openSession(env, id), account: publicAccount(acc!), recoveryCode: code });
}

async function login(req: Request, env: Env): Promise<Response> {
  const b = await body<{ name?: string; pass?: string }>(req);
  if (!validClientHash(b?.pass)) return fail(400, 'bad_pass');
  const a = await env.DB.prepare('SELECT * FROM accounts WHERE name_key = ?').bind(nameKey(b?.name ?? '')).first<AccountRow>();
  if (!a) return fail(404, 'no_account');
  if (!unlocked(a)) return fail(429, 'locked', { until: a.locked_until });
  if (!same(await passHash(a.pass_salt, b!.pass!), a.pass_hash)) return noteFail(env, a);
  const now = Date.now();
  await env.DB.prepare('UPDATE accounts SET fails = 0, locked_until = 0, last_login = ? WHERE id = ?').bind(now, a.id).run();
  a.last_login = now;
  await noteSeen(env, a);
  return json({ token: await openSession(env, a.id), account: publicAccount(a) });
}

/** Şifre unutuldu: kurtarma koduyla yeni şifre; kod yenilenir, öbür oturumlar kapanır. */
async function recover(req: Request, env: Env): Promise<Response> {
  const b = await body<{ name?: string; code?: string; pass?: string }>(req);
  if (!validClientHash(b?.pass)) return fail(400, 'bad_pass');
  const a = await env.DB.prepare('SELECT * FROM accounts WHERE name_key = ?').bind(nameKey(b?.name ?? '')).first<AccountRow>();
  if (!a) return fail(404, 'no_account');
  if (!unlocked(a)) return fail(429, 'locked', { until: a.locked_until });
  if (!same(await sha256(normCode(b?.code ?? '')), a.recovery_hash)) return noteFail(env, a);
  const salt = randomHex(16);
  const code = newRecoveryCode();
  const now = Date.now();
  await env.DB.batch([
    env.DB.prepare('UPDATE accounts SET pass_salt = ?, pass_hash = ?, recovery_hash = ?, fails = 0, locked_until = 0, last_login = ? WHERE id = ?')
      .bind(salt, await passHash(salt, b!.pass!), await sha256(normCode(code)), now, a.id),
    env.DB.prepare('DELETE FROM sessions WHERE account_id = ?').bind(a.id),
  ]);
  a.last_login = now;
  return json({ token: await openSession(env, a.id), account: publicAccount(a), recoveryCode: code });
}

async function logout(req: Request, env: Env): Promise<Response> {
  const m = /^Bearer ([0-9a-f]{64})$/.exec(req.headers.get('authorization') ?? '');
  if (m) await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(await sha256(m[1])).run();
  return json({ ok: true });
}

/**
 * Erken erişim sunucusuna geçiş (2026-12-03): aynı hesaba yeni bir oturum açılır, oyun onu yeni sekmede erken erişimin adresine
 * (#oturum=…) verir. Ayrı oturum: birinde çıkış yapmak öbürünü kapatmaz. Yalnız 3. seviye.
 */
async function forkSession(env: Env, a: AccountRow): Promise<Response> {
  if (!canEarly(a)) return fail(403, 'need_tier');
  return json({ token: await openSession(env, a.id) });
}

async function updateMe(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ noTutorial?: boolean; lang?: string; newsSeen?: string; scorePublic?: boolean }>(req);
  const seen = b?.newsSeen;
  if (typeof seen === 'string' && /^[a-z0-9-]{1,40}$/.test(seen)) {
    // Tek komutta: art arda açılan iki haberden biri kaybolmaz
    await env.DB.prepare(
      `UPDATE accounts SET news_seen = json_insert(news_seen, '$[#]', ?) WHERE id = ? AND json_array_length(news_seen) < ${NEWS_SEEN_MAX} AND NOT EXISTS (SELECT 1 FROM json_each(accounts.news_seen) WHERE value = ?)`,
    ).bind(seen, a.id, seen).run();
    const list = newsSeenList(a);
    if (!list.includes(seen) && list.length < NEWS_SEEN_MAX) a.news_seen = JSON.stringify([...list, seen]);
  }
  if (typeof b?.noTutorial === 'boolean') {
    await env.DB.prepare('UPDATE accounts SET no_tutorial = ? WHERE id = ?').bind(b.noTutorial ? 1 : 0, a.id).run();
    a.no_tutorial = b.noTutorial ? 1 : 0;
  }
  if (typeof b?.scorePublic === 'boolean') {
    await env.DB.prepare('UPDATE accounts SET score_public = ? WHERE id = ?').bind(b.scorePublic ? 1 : 0, a.id).run();
    a.score_public = b.scorePublic ? 1 : 0;
  }
  const lang = langCode(b?.lang);
  if (lang && lang !== a.lang) {
    await env.DB.prepare('UPDATE accounts SET lang = ? WHERE id = ?').bind(lang, a.id).run();
    a.lang = lang;
  }
  return json({ account: publicAccount(a) });
}

/** E-posta ekle ya da değiştir (yeni adres kodla doğrulanır), yenilik iznini aç ya da kapat. Metin onayı yoksa bu sırada alınır. */
async function setEmail(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ email?: string; code?: string; accepted?: boolean; news?: boolean }>(req);
  const email = cleanEmail(String(b?.email ?? ''));
  if (!validEmail(email)) return fail(400, 'email_bad');
  if (!a.legal_version && b?.accepted !== true) return fail(400, 'not_accepted');
  if (email !== a.email) {
    const bad = await wrongCode(env, email, b?.code);
    if (bad) return bad;
    if (await emailTaken(env, email, a.id)) return fail(409, 'email_taken');
  }
  const news = b?.news === true;
  const now = Date.now();
  await env.DB.prepare(
    'UPDATE accounts SET email = ?, email_key = ?, legal_version = COALESCE(legal_version, ?), legal_at = COALESCE(legal_at, ?), news_opt = ?, news_at = ? WHERE id = ?',
  ).bind(email, emailKey(email), LEGAL_VERSION, now, news ? 1 : 0, news ? a.news_at ?? now : null, a.id).run();
  a.email = email;
  return json({ account: publicAccount(a), email, news });
}

/**
 * Profilin skor sorguları, sırayla: tüm zamanlar, bu hafta, harita skorları, harekât sayısı. Oyuncunun kendi profili ve başkasının
 * baktığı profil (playerProfile) aynı kurallarla hesaplanır.
 */
const scoreQueries = (env: Env, id: number): D1PreparedStatement[] => [
  env.DB.prepare("SELECT kills, wins, earned, peak, play_sec FROM stats WHERE account_id = ? AND period = 'all'").bind(id),
  env.DB.prepare('SELECT kills, wins, earned, peak, play_sec FROM stats WHERE account_id = ? AND period = ?').bind(id, isoWeek(Date.now())),
  env.DB.prepare(
    `SELECT map, COUNT(*) AS campaigns, SUM(kills) AS kills, SUM(won) AS wins, SUM(earned) AS earned, MAX(peak) AS peak, SUM(play_sec) AS play_sec
     FROM campaigns WHERE account_id = ? AND map IS NOT NULL AND play_sec >= 60 AND campaign NOT LIKE 'sandbox:%' GROUP BY map`,
  ).bind(id),
  env.DB.prepare("SELECT COUNT(*) AS n FROM campaigns WHERE account_id = ? AND play_sec >= 60 AND campaign NOT LIKE 'erken:%' AND campaign NOT LIKE 'sandbox:%'").bind(id),
];

/**
 * Ülke başına oynama (süre, harekât, zafer, düşürme) ve en çok uçurulan uçaklar (sırayla iki sorgu): normal harekâtlar ya da yalnız
 * sandbox harekâtları. Erken erişim harekâtının satırında düşürme 0'dır (skora girmez): orada uçakların düşürmeleri sayılır.
 */
const flownQueries = (env: Env, id: number, sandbox: boolean): D1PreparedStatement[] => {
  const which = sandbox ? "LIKE 'sandbox:%'" : "NOT LIKE 'sandbox:%'";
  return [
    env.DB.prepare(
      `SELECT c.nation AS nation, COUNT(*) AS campaigns, SUM(c.play_sec) AS play_sec, SUM(c.won) AS wins,
         SUM(MAX(c.kills, COALESCE((SELECT SUM(x.kills) FROM campaign_aircraft x WHERE x.account_id = c.account_id AND x.campaign = c.campaign), 0))) AS kills
       FROM campaigns c WHERE c.account_id = ? AND c.nation IS NOT NULL AND c.play_sec >= 60 AND c.campaign ${which} GROUP BY c.nation ORDER BY play_sec DESC`,
    ).bind(id),
    env.DB.prepare(`SELECT spec, SUM(sorties) AS sorties, SUM(kills) AS kills FROM campaign_aircraft WHERE account_id = ? AND campaign ${which} GROUP BY spec ORDER BY sorties DESC, kills DESC LIMIT 8`).bind(id),
  ];
};

/**
 * Profil: hesap bilgisi, skorlar (tüm zamanlar + bu hafta), her ölçütte tüm zamanlar sırası (gizli hesaplar sayılmaz), kayıt sayısı;
 * harita başına skorlar ve harekât sayısı (campaigns tablosundan; skor tablosu bunları kullanmaz). Bir dakikadan kısa oynanan
 * harekât sayılmaz (açılıp hemen kapatılanlar). Sandbox harekâtları ("sandbox:" önekli satırlar) bunların hiçbirine girmez, ayrı
 * toplanır (`sandbox`); yalnız oynama süreleri toplam süreye (stats) eklenmiştir.
 */
async function profile(env: Env, a: AccountRow): Promise<Response> {
  const ranks = METRICS.map((m) => `(SELECT COUNT(*) FROM stats x JOIN accounts b ON b.id = x.account_id WHERE x.period = 'all' AND b.score_public = 1 AND x.${m} > s.${m}) + 1 AS ${m}`).join(', ');
  const [all, wk, maps, camps, rank, saves, fb, sb] = await env.DB.batch([
    ...scoreQueries(env, a.id),
    env.DB.prepare(`SELECT ${ranks} FROM stats s WHERE s.account_id = ? AND s.period = 'all'`).bind(a.id),
    env.DB.prepare(`SELECT COUNT(*) AS n FROM ${saveTable(env)} WHERE account_id = ?`).bind(a.id),
    env.DB.prepare('SELECT id, kind, substr(message, 1, 160) AS text, status, points, created, updated, note FROM feedback WHERE account_id = ? ORDER BY created DESC LIMIT 20').bind(a.id),
    env.DB.prepare(
      `SELECT COUNT(*) AS campaigns, SUM(kills) AS kills, SUM(won) AS wins, SUM(earned) AS earned, MAX(peak) AS peak, SUM(play_sec) AS play_sec
       FROM campaigns WHERE account_id = ? AND play_sec >= 60 AND campaign LIKE 'sandbox:%'`,
    ).bind(a.id),
  ]);
  // Ülke ve uçak istatistiği (2026-12-10, migration 0017): ayrı sorgu, sütun ya da tablo yoksa boş döner. Ülke seçimi erken
  // erişimde olduğu için erken harekâtlar da sayılır (skor tablosuna girmezler)
  let nations: unknown[] | undefined;
  let aircraft: unknown[] | undefined;
  const sbRow = sb.results[0] as unknown as SandboxStats | undefined;
  const sandbox: Record<string, unknown> | undefined = sbRow?.campaigns ? { ...sbRow } : undefined;
  try {
    const [n, ac, sn, sac] = await env.DB.batch([...flownQueries(env, a.id, false), ...flownQueries(env, a.id, true)]);
    nations = n.results;
    aircraft = ac.results;
    if (sandbox) Object.assign(sandbox, { nations: sn.results, aircraft: sac.results });
  } catch {
    /* migration 0017 uygulanmadı: alanlar gönderilmez, Profil bölümü çizmez */
  }
  // Bağlı Discord hesabı (migration 0027): tablo yoksa alan gönderilmez, Profil satırı çizmez
  const discord = await discordLink(env, a.id).catch(() => undefined);
  return json({
    account: publicAccount(a), all: all.results[0] ?? null, week: wk.results[0] ?? null, ranks: rank.results[0] ?? null,
    saves: (saves.results[0] as { n: number } | undefined)?.n ?? 0,
    email: a.email, news: !!a.news_opt, accepted: !!a.legal_version, scorePublic: !!a.score_public,
    feedback: fb.results, maps: maps.results, campaigns: (camps.results[0] as { n: number } | undefined)?.n ?? 0, nations, aircraft, sandbox, discord,
  });
}

/** Şifre değiştir: mevcut şifre gerekir; bu oturum açık kalır, öbür cihazlardaki oturumlar kapanır. */
async function changePassword(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ old?: string; pass?: string }>(req);
  if (!validClientHash(b?.old) || !validClientHash(b?.pass)) return fail(400, 'bad_pass');
  if (!unlocked(a)) return fail(429, 'locked', { until: a.locked_until });
  if (!same(await passHash(a.pass_salt, b!.old!), a.pass_hash)) return noteFail(env, a);
  const salt = randomHex(16);
  const token = /^Bearer ([0-9a-f]{64})$/.exec(req.headers.get('authorization') ?? '')![1];
  await env.DB.batch([
    env.DB.prepare('UPDATE accounts SET pass_salt = ?, pass_hash = ?, fails = 0 WHERE id = ?').bind(salt, await passHash(salt, b!.pass!), a.id),
    env.DB.prepare('DELETE FROM sessions WHERE account_id = ? AND token_hash != ?').bind(a.id, await sha256(token)),
  ]);
  return json({ ok: true });
}

// ---------------------------------------------------------------- kayıtlar

function b64ToBytes(s: string): Uint8Array {
  const bin = atob(s);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

function bytesToB64(b: Uint8Array): string {
  let s = '';
  for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000));
  return btoa(s);
}

interface SaveRow { id: string; created: number; meta: Record<string, unknown> }

/**
 * Yeri olmayan ya da hesabın yer sayısının (n) dışında kalan kayıtları boş yerlere yerleştirir: otomatikler son yerden geriye,
 * elle olanlar 1. yerden başlayarak; en yenisi önce. Yer kalmazsa yersiz kalır (çağıran, kayıtlar sığınca çağırır).
 */
async function placeSaves(env: Env, a: AccountRow, rows: SaveRow[], n: number): Promise<void> {
  const free = new Set(Array.from({ length: n }, (_, i) => i + 1));
  for (const r of rows) if (validSlot(r.meta.slot, n)) free.delete(r.meta.slot);
  const out = rows.filter((r) => !validSlot(r.meta.slot, n)).sort((x, y) => y.created - x.created);
  const up = Array.from({ length: n }, (_, i) => i + 1);
  const ups: D1PreparedStatement[] = [];
  for (const r of out) {
    const order = r.meta.kind === 'auto' ? [...up].reverse() : up;
    const slot = order.find((s) => free.has(s));
    if (slot === undefined) break;
    free.delete(slot);
    r.meta = { ...r.meta, slot };
    ups.push(env.DB.prepare(`UPDATE ${saveTable(env)} SET meta = ? WHERE id = ? AND account_id = ?`).bind(JSON.stringify(r.meta), r.id, a.id));
  }
  if (ups.length) await env.DB.batch(ups);
}

/** En yeni keep kaydı tutar, öbürlerini siler; kalanları döndürür. */
async function trimSaves(env: Env, accountId: number, rows: SaveRow[], keep: number): Promise<SaveRow[]> {
  const kept = new Set([...rows].sort((x, y) => y.created - x.created).slice(0, keep).map((r) => r.id));
  const gone = rows.filter((r) => !kept.has(r.id));
  if (gone.length) await env.DB.batch(gone.map((r) => env.DB.prepare(`DELETE FROM ${saveTable(env)} WHERE id = ? AND account_id = ?`).bind(r.id, accountId)));
  return rows.filter((r) => kept.has(r.id));
}

/**
 * Süresi dolan fazla kayıtlar (zamanlı görev; 2026-11-24): oyuncu girmese de uyarının yazıldığı andan (kural değişikliğinde
 * kuralın yayın tarihi, iadede ilk bildirim) SAVE_CLEANUP_DAYS sonra en yeni kayıtlar tutulabilecek sayı kadar kalır.
 */
async function cleanupExpiredSaves(env: Env, now: number): Promise<void> {
  const { results } = await env.DB.prepare('SELECT * FROM accounts WHERE saves_warned IS NOT NULL AND saves_warned <= ? LIMIT 10')
    .bind(now - SAVE_CLEANUP_DAYS * DAY_MS).all<AccountRow>();
  for (const a of results) {
    const saves = await env.DB.prepare('SELECT id, created FROM saves WHERE account_id = ?').bind(a.id).all<{ id: string; created: number }>();
    await trimSaves(env, a.id, saves.results.map((r) => ({ ...r, meta: {} })), accountKeep(a));
    await env.DB.prepare('UPDATE accounts SET saves_warned = NULL WHERE id = ?').bind(a.id).run();
  }
}

/**
 * Kayıt listesi, en yenisi önce; hesabın yer sayısıyla (slots). Kayıt sayısı yer sayısını aşıyorsa (yer 4'ten 3'e indi, iade,
 * kayıt yerlerinden önceki fazla kayıtlar): ilk listede uyarı zamanı yazılır ve cleanupBy döner; SAVE_CLEANUP_DAYS sonra en
 * yeni kayıtlar yer sayısı kadar kalır, en eskiler silinir. Sığınca yeri olmayan ya da yer sayısının dışında kalanlar boş
 * yerlere geçer.
 */
async function listSaves(env: Env, a: AccountRow): Promise<Response> {
  const now = Date.now();
  const n = accountSlots(a, now);
  // Tutulabilecek kayıt: yer sayısı; 2026-11-25'ten önce açılmış hesapta en az 3, aboneliği biten hesapta en yüksek seviyesinin
  // yer sayısı (yer sayısının dışındakiler "eski yer": yalnız yüklenir)
  const keep = accountKeep(a);
  const { results } = await env.DB.prepare(`SELECT id, created, meta FROM ${saveTable(env)} WHERE account_id = ?`).bind(a.id).all<{ id: string; created: number; meta: string }>();
  let rows: SaveRow[] = results.map((r) => ({ id: r.id, created: r.created, meta: JSON.parse(r.meta) as Record<string, unknown> }));
  let cleanupBy: number | null = null;
  // Erken erişimde fazla kayıt temizliği yok (accounts.saves_warned ana oyunun kayıtlarına ait); yalnız 3. seviye girer
  if (isEarly(env)) {
    if (rows.length <= n) await placeSaves(env, a, rows, n);
    rows.sort((x, y) => y.created - x.created);
    return json({ saves: rows.map((r) => r.meta), cleanupBy, slots: n });
  }
  if (rows.length > keep) {
    const warned = a.saves_warned ?? now;
    if (a.saves_warned == null) await env.DB.prepare('UPDATE accounts SET saves_warned = ? WHERE id = ?').bind(now, a.id).run();
    cleanupBy = warned + SAVE_CLEANUP_DAYS * DAY_MS;
    if (now >= cleanupBy) {
      rows = await trimSaves(env, a.id, rows, keep);
      cleanupBy = null;
    }
  }
  if (rows.length <= keep && a.saves_warned != null) await env.DB.prepare('UPDATE accounts SET saves_warned = NULL WHERE id = ?').bind(a.id).run();
  if (rows.length <= n) await placeSaves(env, a, rows, n);
  rows.sort((x, y) => y.created - x.created);
  return json({ saves: rows.map((r) => r.meta), cleanupBy, slots: n });
}

async function putSave(req: Request, env: Env, a: AccountRow, id: string): Promise<Response> {
  const b = await body<{ meta?: Record<string, unknown>; data?: string }>(req);
  if (!b?.meta || typeof b.data !== 'string') return fail(400, 'bad_save');
  let data: Uint8Array;
  try {
    data = b64ToBytes(b.data);
  } catch {
    return fail(400, 'bad_save');
  }
  if (data.length > SAVE_MAX_BYTES) return fail(413, 'too_big');
  const owner = await env.DB.prepare(`SELECT account_id FROM ${saveTable(env)} WHERE id = ?`).bind(id).first<{ account_id: number }>();
  if (owner && owner.account_id !== a.id) return fail(403, 'forbidden');
  const kind = b.meta.kind === 'auto' ? 'auto' : 'manual';
  const created = typeof b.meta.created === 'number' ? b.meta.created : Date.now();
  const slot = validSlot(b.meta.slot) ? b.meta.slot : null;
  // Yer sayısının dışındaki yere yazılmaz (2026-11-24): eski hesabın üçüncü kaydı yalnız yüklenir ve silinir
  const n = accountSlots(a);
  if (slot !== null && slot > n) return fail(409, 'no_slot');
  if (!owner && slot !== null) {
    // Dolu yerin üstüne yazmak her zaman olur; boş yere yeni kayıt ancak kayıt sayısı tutulabilecek sayının altındaysa (eski
    // yerlerdeki kayıtlar boş yerleri kapatmasın)
    const keep = accountKeep(a);
    const [taken, count] = await env.DB.batch<{ n: number }>([
      env.DB.prepare(`SELECT COUNT(*) AS n FROM ${saveTable(env)} WHERE account_id = ? AND json_extract(meta, '$.slot') = ?`).bind(a.id, slot),
      env.DB.prepare(`SELECT COUNT(*) AS n FROM ${saveTable(env)} WHERE account_id = ?`).bind(a.id),
    ]);
    if (!taken.results[0]?.n && (slot > n || (count.results[0]?.n ?? 0) >= keep)) return fail(409, 'no_slot');
  }
  if (!owner && kind === 'manual' && slot === null) {
    // Yersiz elle kayıt: yalnız kayıt yerlerinden önceki istemciler (eski sınır)
    const n = await env.DB.prepare(`SELECT COUNT(*) AS n FROM ${saveTable(env)} WHERE account_id = ? AND kind = 'manual'`).bind(a.id).first<{ n: number }>();
    if ((n?.n ?? 0) >= MANUAL_MAX) return fail(409, 'too_many');
  }
  const meta = JSON.stringify({ ...b.meta, id, account: a.name_key, kind, ...(slot ? { slot } : {}) });
  const put = env.DB.prepare(`INSERT OR REPLACE INTO ${saveTable(env)} (id, account_id, kind, created, meta, data) VALUES (?, ?, ?, ?, ?, ?)`)
    .bind(id, a.id, kind, created, meta, data);
  if (slot !== null) {
    // Kayıt yeri: o yerdeki önceki kayıt (elle ya da otomatik) yerini bırakır
    await env.DB.batch([
      env.DB.prepare(`DELETE FROM ${saveTable(env)} WHERE account_id = ? AND id != ? AND json_extract(meta, '$.slot') = ?`).bind(a.id, id, slot),
      put,
    ]);
    return json({ ok: true, meta: JSON.parse(meta) });
  }
  await put.run();
  if (kind === 'auto') {
    // Otomatik kayıtlardan en yeni AUTO_KEEP tanesi kalır
    await env.DB.prepare(
      `DELETE FROM ${saveTable(env)} WHERE account_id = ? AND kind = 'auto' AND id NOT IN (SELECT id FROM ${saveTable(env)} WHERE account_id = ? AND kind = 'auto' ORDER BY created DESC LIMIT ?)`,
    ).bind(a.id, a.id, AUTO_KEEP).run();
  }
  return json({ ok: true, meta: JSON.parse(meta) });
}

async function getSave(env: Env, a: AccountRow, id: string): Promise<Response> {
  const row = await env.DB.prepare(`SELECT meta, data FROM ${saveTable(env)} WHERE id = ? AND account_id = ?`).bind(id, a.id).first<{ meta: string; data: ArrayBuffer }>();
  if (!row) return fail(404, 'no_save');
  return json({ meta: JSON.parse(row.meta), data: bytesToB64(new Uint8Array(row.data)) });
}

async function deleteSave(env: Env, a: AccountRow, id: string): Promise<Response> {
  await env.DB.prepare(`DELETE FROM ${saveTable(env)} WHERE id = ? AND account_id = ?`).bind(id, a.id).run();
  return json({ ok: true });
}

// ---------------------------------------------------------------- istatistik

const num = (v: unknown, max: number): number => (typeof v === 'number' && Number.isFinite(v) ? Math.max(0, Math.min(max, v)) : 0);

/**
 * Harekâtın o anki toplamları gelir. Önceki en yüksek değerlere göre artış hesaplanır ve akla yatkınlıkla kırpılır:
 * oyun süresi gerçek zamandaki en yüksek hızı (32×) aşamaz, oynama süresi (artış) son bildirimden bu yana geçeni aşamaz,
 * düşürme ve kazanç oyun süresine oranlı sınırlı. Aynı harekât yeniden yüklenince önceki en yükseğe kadar sayılmaz.
 */
async function reportStats(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const r = await body<StatsReport>(req);
  if (!r || typeof r.campaign !== 'string' || !/^[\w:.-]{6,80}$/.test(r.campaign)) return fail(400, 'bad_stats');
  // Erken erişim (2026-12-03): yalnız oynama süresi sayılır (iade kuralı ve teşekkür süreyle işler); düşürme, kazanç, filo ve
  // zafer skora girmez. Harekât satırı "erken:" önekiyle ayrı tutulur (süre kırpması için), Profil'in harekât sayısına girmez.
  // Sandbox harekâtı (2026-12-15, iki sitede de): skora yine yalnız oynama süresi girer, ama sonuçları "sandbox:" önekli satırda
  // gerçek değerleriyle durur (Profil'in Sandbox bölümü). Harekât kimliği aynı olsa da normal harekâtla karışmaz.
  const sandbox = r.sandbox === true;
  const early = isEarly(env) && !sandbox;
  const campaign = sandbox ? `sandbox:${r.campaign}` : early ? `erken:${r.campaign}` : r.campaign;
  const now = Date.now();
  const prev = await env.DB.prepare('SELECT * FROM campaigns WHERE account_id = ? AND campaign = ?').bind(a.id, campaign)
    .first<{ kills: number; earned: number; peak: number; won: number; game_time: number; play_sec: number; updated: number }>();
  const p = prev ?? { kills: 0, earned: 0, peak: 0, won: 0, game_time: 0, play_sec: 0, updated: 0 };
  const since = prev ? Math.max(0, (now - p.updated) / 1000) : Infinity;
  const gameTime = num(r.gameTime, 1e8);
  const dGame = Math.min(Math.max(0, gameTime - p.game_time), prev ? since * 32 + 120 : gameTime);
  const dKills = early ? 0 : Math.min(Math.max(0, Math.round(num(r.kills, 1e6)) - p.kills), Math.ceil(5 + dGame / 10));
  const dEarned = early ? 0 : Math.min(Math.max(0, Math.round(num(r.earned, 1e12)) - p.earned), Math.ceil(20000 + dGame * 400));
  // Oynama süresi artış olarak gelir (eski kayıt yüklenince sayaç geri gitmesin); son bildirimden bu yana geçen süreyi aşamaz.
  // İnternetsiz oynanan harekât (2026-11-19) bağlantı gelince tek bildirimle birkaç saati getirebilir: tek bildirimde en çok 12
  // saat; ilk kez bildirilen harekâtta oyun saatinin ilerlediği kadar (oyun hızı en az 1×, oynama oyun saatini aşamaz)
  const dPlay = Math.min(Math.round(num(r.playSec, 12 * 3600)), prev ? Math.ceil(since + 60) : Math.ceil(Math.max(900, gameTime + 60)));
  const peak = early ? 0 : Math.min(Math.round(num(r.peak, 400)), p.peak + Math.ceil(20 + dGame / 5));
  const won = !early && r.won === true && gameTime >= 300 && !p.won ? 1 : 0;
  // Harekâtın haritası (Profil'in harita skorları): ilk bildirilen kalır; eski istemci göndermez
  const map = !early && typeof r.map === 'string' && /^[a-z0-9_-]{2,24}$/.test(r.map) ? r.map : null;
  await env.DB.prepare(
    `INSERT INTO campaigns (account_id, campaign, kills, earned, peak, won, game_time, play_sec, updated, map) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
     ON CONFLICT (account_id, campaign) DO UPDATE SET kills = kills + ?, earned = earned + ?, peak = MAX(peak, ?), won = MAX(won, ?),
       game_time = game_time + ?, play_sec = play_sec + ?, updated = ?, map = COALESCE(map, ?)`,
  ).bind(a.id, campaign, dKills, dEarned, peak, won, dGame, dPlay, now, map, dKills, dEarned, peak, won, dGame, dPlay, now, map).run();
  const add = env.DB.prepare(
    `INSERT INTO stats (account_id, period, kills, wins, earned, peak, play_sec) VALUES (?, ?, ?, ?, ?, ?, ?)
     ON CONFLICT (account_id, period) DO UPDATE SET kills = kills + ?, wins = wins + ?, earned = earned + ?, peak = MAX(peak, ?), play_sec = play_sec + ?`,
  );
  const score = sandbox ? [0, 0, 0, 0, dPlay] : [dKills, won, dEarned, peak, dPlay];
  await env.DB.batch(['all', isoWeek(now)].map((period) => add.bind(a.id, period, ...score, ...score)));
  // Profil'in ülke ve uçak istatistiği (2026-12-10, migration 0017): ayrı ve korumalı, sütun ya da tablo yoksa (migration
  // uygulanmadan) skor bildirimi eskisi gibi işler
  await noteNationAircraft(env, a.id, campaign, r, p.game_time + dGame, now).catch(() => undefined);
  // Hesabın toplam oynama süresi: istemci 6 saatte teşekkür penceresini açar
  const total = await env.DB.prepare("SELECT play_sec FROM stats WHERE account_id = ? AND period = 'all'").bind(a.id).first<{ play_sec: number }>();
  return json({ ok: true, counted: { kills: dKills, earned: dEarned, peak, won: !!won, playSec: dPlay }, totalPlaySec: total?.play_sec ?? 0 });
}

/**
 * Harekâtın ülkesi (ilk bildirilen kalır; ülke seçimi yalnız erken erişimde) ve oyuncunun uçak türlerinin kalkış ve düşürme sayıları.
 * İstemci harekâtın toplamlarını gönderir, en büyükleri tutulur: bildirim iki kez gelse ya da eski kayıt yüklense de geri gitmez.
 * Profil'de görünür: oyuncunun kendisine ve, skorları herkese açıksa, skor tablosundan profiline bakanlara (tabloya girmez). Sayılar
 * harekâtın sayılan oyun süresine göre akla yatkın üst sınırla kırpılır (oyun saatinin 10 saniyesine bir kalkış ya da düşürme, artı 50).
 */
async function noteNationAircraft(env: Env, accountId: number, campaign: string, r: StatsReport, gameTime: number, now: number): Promise<void> {
  const cap = Math.ceil(50 + gameTime / 10);
  const nation = typeof r.nation === 'string' && (NATION_IDS as readonly string[]).includes(r.nation) ? r.nation : null;
  const list = r.aircraft && typeof r.aircraft === 'object' && !Array.isArray(r.aircraft) ? Object.entries(r.aircraft) : [];
  const rows = list
    .filter(([k, v]) => /^[a-z0-9]{2,24}$/.test(k) && Array.isArray(v))
    .slice(0, 120)
    .map(([k, v]) => [k, Math.round(Math.min(num(v[0], 1e5), cap)), Math.round(Math.min(num(v[1], 1e5), cap))] as const)
    .filter(([, s, k]) => s > 0 || k > 0);
  const stmts: D1PreparedStatement[] = [];
  if (nation) stmts.push(env.DB.prepare('UPDATE campaigns SET nation = COALESCE(nation, ?) WHERE account_id = ? AND campaign = ?').bind(nation, accountId, campaign));
  const up = env.DB.prepare(
    `INSERT INTO campaign_aircraft (account_id, campaign, spec, sorties, kills, updated) VALUES (?, ?, ?, ?, ?, ?)
     ON CONFLICT (account_id, campaign, spec) DO UPDATE SET sorties = MAX(sorties, ?), kills = MAX(kills, ?), updated = ?`,
  );
  for (const [spec, s, k] of rows) stmts.push(up.bind(accountId, campaign, spec, s, k, now, s, k, now));
  if (stmts.length) await env.DB.batch(stmts);
}

/**
 * Herkese görünen rozet alanları (skor tablosu, başka oyuncunun profili): tutar gitmez, yalnız rozetin basamağı (etkin seviye),
 * kurucu destekçi işareti (abonelikten önceki ödeme: support_tier), test pilotu rozeti (indirim bilgisi gitmez) ve katkı puanı.
 */
const badgeFields = (r: Pick<AccountRow, 'support_cents' | 'support_tier' | 'sub_level' | 'sub_until' | 'tester_at' | 'contrib'>, now: number): PlayerBadges => ({
  badge: accountTier(r, now) || undefined, founder: (r.support_tier ?? 0) > 0 || undefined, tester: (r.tester_at ?? 0) > 0 || undefined, contrib: r.contrib || undefined,
});

async function leaderboard(url: URL, env: Env, a: AccountRow | null): Promise<Response> {
  const metric = url.searchParams.get('metric') as Metric;
  if (!METRICS.includes(metric)) return fail(400, 'bad_metric');
  const period = url.searchParams.get('period') === 'week' ? isoWeek(Date.now()) : 'all';
  // Sütun adı yalnız beyaz listeden (METRICS): sorguya kullanıcı girdisi girmez
  const { results } = await env.DB.prepare(
    `SELECT a.name AS name, s.${metric} AS value, a.support_cents AS support_cents, a.support_tier AS support_tier, a.sub_level AS sub_level, a.sub_until AS sub_until, a.contrib AS contrib, a.tester_at AS tester_at FROM stats s JOIN accounts a ON a.id = s.account_id
     WHERE s.period = ? AND s.${metric} > 0 AND a.score_public = 1 ORDER BY s.${metric} DESC, a.name_key ASC LIMIT 200`,
  ).bind(period).all<{ name: string; value: number; support_cents: number; support_tier: number; sub_level: number; sub_until: number; contrib: number; tester_at: number }>();
  const now = Date.now();
  const rows: LeaderRow[] = results.map((r, i) => ({ rank: i + 1, name: r.name, value: r.value, ...badgeFields(r, now) }));
  let me: LeaderRow | null = null;
  if (a) {
    const mine = await env.DB.prepare(`SELECT ${metric} AS value FROM stats WHERE account_id = ? AND period = ?`).bind(a.id, period).first<{ value: number }>();
    if (mine && mine.value > 0) {
      if (a.score_public) {
        const above = await env.DB.prepare(`SELECT COUNT(*) AS n FROM stats s JOIN accounts b ON b.id = s.account_id WHERE s.period = ? AND b.score_public = 1 AND s.${metric} > ?`).bind(period, mine.value).first<{ n: number }>();
        me = { rank: (above?.n ?? 0) + 1, name: a.name, value: mine.value, ...badgeFields(a, now) };
      } else me = { rank: 0, name: a.name, value: mine.value, hidden: true, ...badgeFields(a, now) };
    }
  }
  return json({ metric, period, rows, me });
}

/**
 * Başka bir oyuncunun profili (2026-12-15; skor tablosundaki profil düğmesi): yalnız oyun bilgileri (shared.ts PlayerProfile).
 * Hesaptan yalnız burada yazılı sütunlar okunur: e-posta, tarihler, dil, kayıtlar, ödeme tutarı, geri bildirimler ve sandbox
 * sonuçları gitmez. Skorlarını gizleyen oyuncu tabloda olmadığı gibi adla burada da yoktur (yanıt olmayan adla aynıdır); etiketle
 * (arkadaş listesinden) adı, etiketi ve rozetleri gelir, skoru gelmez. Sıra tablodaki yerle
 * aynı kuralla (eşit değerde ada göre) ve yalnız değeri olan ölçütte sayılır.
 */
async function playerProfile(url: URL, env: Env): Promise<Response> {
  // Etiketle (arkadaş listesinden, 2026-12-20): skorunu gizleyenin de adı, etiketi ve rozetleri gelir (arama da bunları verir), skoru gelmez
  const tag = normTag(url.searchParams.get('tag') ?? '');
  const key = nameKey(url.searchParams.get('name') ?? '');
  const a = isTag(tag)
    ? await env.DB.prepare(`SELECT ${CARD_COLS} FROM accounts WHERE tag = ?`).bind(tag).first<CardRow>()
    : key ? await env.DB.prepare(`SELECT ${CARD_COLS} FROM accounts WHERE name_key = ? AND score_public = 1`).bind(key).first<CardRow>() : null;
  return a ? json(await playerCard(env, a)) : fail(404, 'no_player');
}

/** Herkese gösterilebilen profilin okuduğu hesap sütunları (yalnız bunlar). */
const CARD_COLS = 'id, name, name_key, tag, score_public, support_cents, support_tier, sub_level, sub_until, contrib, tester_at';
type CardRow = Pick<AccountRow, 'id' | 'name' | 'name_key' | 'tag' | 'score_public' | 'support_cents' | 'support_tier' | 'sub_level' | 'sub_until' | 'contrib' | 'tester_at'>;

/** Hesabın herkese gösterilebilen profili: başka oyuncunun baktığı pencere ve Discord'daki /profil kartı (DiscordGate). */
async function playerCard(env: Env, a: CardRow): Promise<PlayerProfile> {
  const own = (await ensureTag(env, a)) ?? undefined;
  if (!a.score_public) return { name: a.name, tag: own, hidden: true, ...badgeFields(a, Date.now()), all: null, week: null, ranks: null, campaigns: 0, maps: [] };
  const ranks = METRICS.map((m) => `CASE WHEN s.${m} > 0 THEN 1 + (SELECT COUNT(*) FROM stats x JOIN accounts b ON b.id = x.account_id
    WHERE x.period = 'all' AND b.score_public = 1 AND x.${m} >= s.${m} AND (x.${m} > s.${m} OR b.name_key < ?2)) ELSE 0 END AS ${m}`).join(', ');
  const [all, wk, maps, camps, rank] = await env.DB.batch([
    ...scoreQueries(env, a.id),
    env.DB.prepare(`SELECT ${ranks} FROM stats s WHERE s.account_id = ?1 AND s.period = 'all'`).bind(a.id, a.name_key),
  ]);
  const out: PlayerProfile = {
    name: a.name, tag: own, ...badgeFields(a, Date.now()),
    all: (all.results[0] as PlayerProfile['all'] | undefined) ?? null,
    week: (wk.results[0] as PlayerProfile['week'] | undefined) ?? null,
    ranks: (rank.results[0] as PlayerProfile['ranks'] | undefined) ?? null,
    campaigns: (camps.results[0] as { n: number } | undefined)?.n ?? 0,
    maps: maps.results as unknown as MapStats[],
  };
  try {
    const [n, ac] = await env.DB.batch(flownQueries(env, a.id, false));
    out.nations = n.results as unknown as NationStats[];
    out.aircraft = ac.results as unknown as AircraftStats[];
  } catch {
    /* migration 0017 uygulanmadı: ülkeler ve uçaklar gönderilmez */
  }
  return out;
}

// ---------------------------------------------------------------- Discord bağlantısı (2026-12-31, migration 0027)

/** Destekçi seviyesinin okunduğu sütunlar; Discord'daki rol için yalnız seviye ve kurucu işareti çıkar, tutar çıkmaz. */
const LEVEL_COLS = 'support_cents, support_tier, sub_level, sub_until';
type LevelRow = Pick<AccountRow, 'support_cents' | 'support_tier' | 'sub_level' | 'sub_until'>;
const supporterOf = (a: LevelRow, now: number): { badge: Tier; founder: boolean } => ({ badge: accountTier(a, now), founder: (a.support_tier ?? 0) > 0 });

const discordLink = (env: Env, id: number): Promise<DiscordLink | null> =>
  env.DB.prepare('SELECT name, at FROM discord_links WHERE account_id = ?').bind(id).first<DiscordLink>();

/** Yeni bağlama kodu: hesabın önceki kodu ve süresi geçmiş bütün kodlar gider. */
async function discordCode(env: Env, a: AccountRow): Promise<Response> {
  const now = Date.now();
  if (await limited(env, [{ key: `dc:${a.id}`, ...LIMIT_DISCORD }], now)) return fail(429, 'discord_limit');
  const expires = now + DISCORD_CODE_MS;
  for (let i = 0; i < 4; i++) {
    const code = makeDiscordCode(randInt);
    try {
      await env.DB.batch([
        env.DB.prepare('DELETE FROM discord_codes WHERE account_id = ? OR expires <= ?').bind(a.id, now),
        env.DB.prepare('INSERT INTO discord_codes (account_id, code, expires) VALUES (?, ?, ?)').bind(a.id, code, expires),
      ]);
      return json({ code, expires });
    } catch (e) {
      // Kod başka bir hesabınkiyle çakıştı (yok denecek kadar az): yeniden üret
      if (!/UNIQUE/i.test(String(e))) throw e;
    }
  }
  return fail(500, 'server');
}

/**
 * Discord servisinin (warsimbox-discord) oyun sunucusuna açılan tek kapısı: yalnız Cloudflare'in servis bağlantısıyla çağrılır
 * (o Worker'ın wrangler.jsonc'si: services → GAME), adresi yoktur. Kodu kullanıp hesabı bağlar ve bağlı oyuncunun herkese
 * gösterilebilen profilini, rolleri için bağlı destekçilerin seviyesini verir; başka hiçbir şeye erişmez.
 */
export class DiscordGate extends WorkerEntrypoint<Env> {
  /** Kodu kullanır: hesap bu Discord hesabına bağlanır (ikisinin de eski bağlantısı kalkar). Kod yanlışsa ya da süresi geçtiyse null. */
  async link(code: string, discordId: string, name: string): Promise<{ name: string; badge: Tier; founder: boolean } | null> {
    const c = normDiscordCode(String(code));
    if (!c || !/^\d{5,25}$/.test(discordId)) return null;
    const now = Date.now();
    const DB = this.env.DB;
    const used = await DB.prepare('DELETE FROM discord_codes WHERE code = ? AND expires > ? RETURNING account_id').bind(c, now).first<{ account_id: number }>();
    const a = used && await DB.prepare(`SELECT id, name, ${LEVEL_COLS} FROM accounts WHERE id = ?`).bind(used.account_id).first<LevelRow & { id: number; name: string }>();
    if (!a) return null;
    await DB.batch([
      DB.prepare('DELETE FROM discord_links WHERE account_id = ? OR discord_id = ?').bind(a.id, discordId),
      DB.prepare('INSERT INTO discord_links (account_id, discord_id, name, at) VALUES (?, ?, ?, ?)').bind(a.id, discordId, String(name).slice(0, 80), now),
    ]);
    return { name: a.name, ...supporterOf(a, now) };
  }

  /** Discord hesabını bağlamış destekçiler: Discord numarası, etkin seviye, kurucu işareti (servis rolleri bununla verir ve geri alır). */
  async supporters(): Promise<{ id: string; badge: Tier; founder: boolean }[]> {
    const now = Date.now();
    const { results } = await this.env.DB.prepare(
      `SELECT l.discord_id, ${LEVEL_COLS} FROM discord_links l JOIN accounts a ON a.id = l.account_id WHERE a.support_cents > 0 OR a.support_tier > 0 OR a.sub_until > ?`,
    ).bind(now).all<LevelRow & { discord_id: string }>();
    return results.map((r) => ({ id: r.discord_id, ...supporterOf(r, now) }));
  }

  /** Bağlı oyuncunun profili (skorlarını gizleyende yalnız ad ve rozetler); bağlı değilse null. Discord'daki ad değiştiyse yenilenir. */
  async card(discordId: string, name?: string): Promise<PlayerProfile | null> {
    const DB = this.env.DB;
    const a = await DB.prepare(`SELECT ${CARD_COLS} FROM accounts WHERE id = (SELECT account_id FROM discord_links WHERE discord_id = ?)`).bind(discordId).first<CardRow>();
    if (!a) return null;
    if (name) this.ctx.waitUntil(DB.prepare('UPDATE discord_links SET name = ?1 WHERE account_id = ?2 AND name <> ?1').bind(name.slice(0, 80), a.id).run().catch(() => undefined));
    return playerCard(this.env, a);
  }
}

// ---------------------------------------------------------------- arkadaşlar (2026-12-20, migration 0020)

/** Rozet alanlarının sütunları (badgeFields): arkadaş listesi, arama ve oda üyeleri. */
const BADGE_COLS = 'x.support_cents AS support_cents, x.support_tier AS support_tier, x.sub_level AS sub_level, x.sub_until AS sub_until, x.contrib AS contrib, x.tester_at AS tester_at';
type BadgeRow = Pick<AccountRow, 'support_cents' | 'support_tier' | 'sub_level' | 'sub_until' | 'contrib' | 'tester_at'>;
type PeerRow = BadgeRow & { id: number; name: string; tag: string | null; seen_at: number };

const peerOf = (r: PeerRow, now: number) => ({ tag: r.tag ?? '', name: r.name, ...badgeFields(r, now), online: now - (r.seen_at ?? 0) < ONLINE_MS || undefined });

/** Hesap silinince: arkadaşlıklar, kurduğu odalar (herkesten), üyelikleri ve davetleri. */
async function eraseSocial(env: Env, id: number): Promise<void> {
  const hosted = await env.DB.prepare('SELECT id FROM rooms WHERE host = ?').bind(id).all<{ id: string }>();
  for (const r of hosted.results) await dropRoom(env, r.id);
  await env.DB.batch([
    env.DB.prepare('DELETE FROM friends WHERE a = ?1 OR b = ?1').bind(id),
    env.DB.prepare('DELETE FROM room_members WHERE account = ?').bind(id),
    env.DB.prepare('DELETE FROM room_invites WHERE account = ?1 OR by = ?1').bind(id),
  ]);
  await env.DB.prepare('DELETE FROM blocks WHERE a = ?1 OR b = ?1').bind(id).run();
}

/** İki hesap arasındaki ilişki satırı (tek satır; a isteyen). */
const relationOf = (env: Env, me: number, other: number) =>
  env.DB.prepare('SELECT a, b, state FROM friends WHERE (a = ?1 AND b = ?2) OR (a = ?2 AND b = ?1)').bind(me, other).first<{ a: number; b: number; state: number }>();

// ---------------------------------------------------------------- engelleme ve bildirme (2026-12-24, migration 0023)

/** by, whom'u engelledi mi. Tablo yoksa (migration uygulanmadan) kimse engelli sayılmaz. */
const blockedBy = async (env: Env, by: number, whom: number): Promise<boolean> =>
  !!(await env.DB.prepare('SELECT 1 FROM blocks WHERE a = ? AND b = ?').bind(by, whom).first().catch(() => null));

/**
 * Oyuncuyu engelle: aradaki arkadaşlık, istek ve oda davetleri silinir. Engellenen, engelleyeni aramada bulamaz, istek gönderemez,
 * kurduğu odaya izin isteyemez; engellendiği ona söylenmez. Birlikte üye oldukları oda durur.
 */
async function blockAdd(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ tag?: string }>(req);
  const tag = normTag(String(b?.tag ?? ''));
  const t = isTag(tag) ? await accountByTag(env, tag) : null;
  if (!t) return fail(404, 'no_tag');
  if (t.id === a.id) return fail(400, 'bad_tag');
  const n = await env.DB.prepare('SELECT COUNT(*) AS n FROM blocks WHERE a = ? AND b != ?').bind(a.id, t.id).first<{ n: number }>();
  if ((n?.n ?? 0) >= BLOCKS_MAX) return fail(409, 'blocks_full');
  await env.DB.batch([
    env.DB.prepare('INSERT OR IGNORE INTO blocks (a, b, at) VALUES (?, ?, ?)').bind(a.id, t.id, Date.now()),
    env.DB.prepare('DELETE FROM friends WHERE (a = ?1 AND b = ?2) OR (a = ?2 AND b = ?1)').bind(a.id, t.id),
    env.DB.prepare('DELETE FROM room_invites WHERE (account = ?1 AND by = ?2) OR (account = ?2 AND by = ?1)').bind(a.id, t.id),
  ]);
  return json({ state: 'blocked' satisfies FriendState });
}

async function blockRemove(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ tag?: string }>(req);
  const tag = normTag(String(b?.tag ?? ''));
  const t = isTag(tag) ? await accountByTag(env, tag) : null;
  if (t) await env.DB.prepare('DELETE FROM blocks WHERE a = ? AND b = ?').bind(a.id, t.id).run();
  return json({ state: 'none' satisfies FriendState });
}

/** Oyuncuyu bildir: geliştiricinin kutusuna e-posta (saklanmaz). Aynı oyuncu günde bir kez, hesap başına günde REPORTS_PER_DAY. */
async function reportPlayer(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ tag?: string; reason?: string }>(req);
  const tag = normTag(String(b?.tag ?? ''));
  const reason = REPORT_REASONS.find((r) => r === b?.reason);
  if (!reason) return fail(400, 'bad_reason');
  const t = isTag(tag) ? await accountByTag(env, tag) : null;
  if (!t) return fail(404, 'no_tag');
  if (t.id === a.id) return fail(400, 'bad_tag');
  if (!mailReady(env)) return fail(503, 'mail_off');
  const now = Date.now();
  // Önce aynı oyuncu: yinelenen bildirim günlük hakkı harcamasın
  if (await limited(env, [{ key: `bildir:${a.id}:${t.id}`, max: 1, ms: DAY_MS }], now)) return fail(429, 'report_limit');
  if (await limited(env, [{ key: `bildir:${a.id}`, max: REPORTS_PER_DAY, ms: DAY_MS }, { key: 'bildir:hepsi', ...LIMIT_REPORT_ALL }], now)) return fail(429, 'report_limit');
  const hosted = await env.DB.prepare('SELECT name FROM rooms WHERE host = ? ORDER BY updated DESC LIMIT 5').bind(t.id).all<{ name: string }>().catch(() => ({ results: [] as { name: string }[] }));
  try {
    await sendMail(env, env.MAIL_FROM!, reportMail({
      by: a.name, byTag: (await ensureTag(env, a)) ?? '', name: t.name, tag: t.tag, reason, rooms: hosted.results.map((r) => r.name),
    }));
  } catch (e) {
    console.error(e);
    await env.DB.prepare('DELETE FROM mail_limits WHERE key = ?').bind(`bildir:${a.id}:${t.id}`).run();
    return fail(502, 'mail_failed');
  }
  return json({ ok: true });
}

/** Arkadaş penceresi: etiket, arkadaşlar (önce çevrimiçiler), gelen ve giden istekler, oda davetleri, engellediklerim. */
async function friendsReply(env: Env, a: AccountRow): Promise<Response> {
  const now = Date.now();
  const [rel, inv] = await env.DB.batch([
    env.DB.prepare(
      `SELECT f.a AS fa, f.state AS state, f.created AS created, f.updated AS updated, x.id AS id, x.name AS name, x.tag AS tag, x.seen_at AS seen_at,
         x.room_id AS room_id, x.room_at AS room_at, ${BADGE_COLS}
       FROM friends f JOIN accounts x ON x.id = CASE WHEN f.a = ?1 THEN f.b ELSE f.a END WHERE f.a = ?1 OR f.b = ?1`,
    ).bind(a.id),
    env.DB.prepare(
      `SELECT i.room AS room, i.at AS at, r.name AS name, r.seats AS seats, r.state AS state, x.name AS by_name, x.tag AS by_tag,
         (SELECT COUNT(*) FROM room_members m WHERE m.room = r.id) AS members
       FROM room_invites i JOIN rooms r ON r.id = i.room JOIN accounts x ON x.id = i.by WHERE i.account = ? AND r.edition = ? ORDER BY i.at DESC LIMIT 20`,
    ).bind(a.id, editionOf(env)),
  ]);
  const out: FriendsReply = { tag: await ensureTag(env, a), friends: [], incoming: [], outgoing: [], invites: [] };
  /** Şu an bir odaya bağlı arkadaşlar (oda sunucusu yazar, migration 0021): oda → satırlar. */
  const here = new Map<string, FriendRow[]>();
  for (const r of rel.results as unknown as (PeerRow & { fa: number; state: number; created: number; updated: number; room_id: string | null; room_at: number | null })[]) {
    if (!r.tag) r.tag = await ensureTag(env, r);
    const row: FriendRow = { ...peerOf(r, now), at: r.state ? r.updated : r.created };
    if (r.state) {
      out.friends.push(row);
      if (r.room_id && now - (r.room_at ?? 0) < HERE_MS) here.set(r.room_id, [...(here.get(r.room_id) ?? []), row]);
    } else (r.fa === a.id ? out.outgoing : out.incoming).push(row);
  }
  if (here.size) await friendRooms(env, a, here);
  out.friends.sort((x, y) => Number(!!y.online) - Number(!!x.online) || x.name.localeCompare(y.name, 'tr'));
  out.incoming.sort((x, y) => y.at - x.at);
  out.outgoing.sort((x, y) => y.at - x.at);
  out.invites = (inv.results as unknown as { room: string; at: number; name: string; seats: number; state: string; by_name: string; by_tag: string; members: number }[])
    .map((r): RoomInvite => ({ room: r.room, name: r.name, seats: r.seats, members: r.members, state: r.state === 'play' ? 'play' : 'lobby', by: { tag: r.by_tag ?? '', name: r.by_name }, at: r.at }));
  const blocked = await env.DB.prepare(
    `SELECT k.at AS at, x.id AS id, x.name AS name, x.tag AS tag, x.seen_at AS seen_at, ${BADGE_COLS} FROM blocks k JOIN accounts x ON x.id = k.b WHERE k.a = ? ORDER BY k.at DESC`,
  ).bind(a.id).all<PeerRow & { at: number }>().catch(() => null);
  if (blocked) out.blocked = blocked.results.map((r) => ({ ...peerOf(r, now), online: undefined, at: r.at }));
  return json(out);
}

/**
 * Arkadaşların bağlı olduğu odalar ve bu hesabın oraya nasıl gireceği (FriendRoom.join): odanın üyesiyse doğrudan; davetliyse ya da
 * oda arkadaşlara açık ve kurucunun arkadaşıysa boş koltuk varken doğrudan, oda ya da oyun doluysa izleyici olarak; yoksa kurucunun
 * iznini ister. Odada olan arkadaş çevrimiçi sayılır (oyundayken istek atmayabilir).
 */
async function friendRooms(env: Env, a: AccountRow, here: Map<string, FriendRow[]>): Promise<void> {
  const { results } = await env.DB.prepare(
    `SELECT r.id AS id, r.name AS name, r.state AS state, r.seats AS seats, r.settings AS settings,
       (SELECT COUNT(*) FROM room_members m WHERE m.room = r.id) AS members,
       EXISTS (SELECT 1 FROM room_members m WHERE m.room = r.id AND m.account = ?1) AS mine,
       EXISTS (SELECT 1 FROM room_invites i WHERE i.room = r.id AND i.account = ?1) AS invited,
       EXISTS (SELECT 1 FROM friends f WHERE f.state = 1 AND ((f.a = ?1 AND f.b = r.host) OR (f.b = ?1 AND f.a = r.host))) AS host_friend
     FROM rooms r WHERE r.id IN (SELECT value FROM json_each(?2)) AND r.edition = ?3`,
  ).bind(a.id, JSON.stringify([...here.keys()]), editionOf(env)).all<{ id: string; name: string; state: string; seats: number; settings: string; members: number; mine: number; invited: number; host_friend: number }>();
  for (const r of results) {
    let settings: unknown = {};
    try { settings = JSON.parse(r.settings); } catch { /* varsayılan */ }
    const open = r.invited || (r.host_friend && cleanRoomSettings(settings, r.seats).access === 'friends');
    const join: FriendRoom['join'] = r.mine ? 'member' : !open ? 'ask' : r.state === 'play' || r.members >= r.seats ? 'watch' : 'open';
    const room: FriendRoom = { id: r.id, name: r.name, state: r.state === 'play' ? 'play' : 'lobby', members: r.members, seats: r.seats, join };
    for (const row of here.get(r.id) ?? []) {
      row.room = room;
      row.online = true;
    }
  }
}

/**
 * Oyuncu arama: etiketle (büyük/küçük harf fark etmez) ya da adla (shared.ts nameKey: büyük/küçük, I/İ/ı/i aynı); üç karakterden
 * itibaren adın başıyla da. Hesap başına dakikada 40 arama. Etiketi olmayan eski hesaba bu sırada etiket verilir.
 */
async function friendSearch(url: URL, env: Env, a: AccountRow): Promise<Response> {
  const q = (url.searchParams.get('q') ?? '').trim().slice(0, 40);
  if (q.length < SEARCH_MIN) return json({ results: [] });
  const now = Date.now();
  if (await limited(env, [{ key: `ara:${a.id}`, max: 40, ms: 60000 }], now)) return fail(429, 'search_limit');
  const tag = normTag(q);
  const key = nameKey(q);
  const like = key.length >= SEARCH_PREFIX_MIN ? `${key.replace(/[\\%_]/g, (c) => `\\${c}`)}%` : '';
  const { results } = await env.DB.prepare(
    `SELECT x.id AS id, x.name AS name, x.name_key AS name_key, x.tag AS tag, x.seen_at AS seen_at, ${BADGE_COLS} FROM accounts x
     WHERE x.tag = ?1 OR x.name_key = ?2 OR (?3 != '' AND x.name_key LIKE ?3 ESCAPE '\\')
     ORDER BY (x.tag = ?1) DESC, (x.name_key = ?2) DESC, x.name_key LIMIT ${SEARCH_MAX}`,
  ).bind(tag, key, like).all<PeerRow & { name_key: string }>();
  const ids = results.map((r) => r.id);
  const rel = ids.length
    ? await env.DB.prepare(`SELECT a, b, state FROM friends WHERE (a = ?1 AND b IN (${ids.map(() => '?').join(',')})) OR (b = ?1 AND a IN (${ids.map(() => '?').join(',')}))`)
      .bind(a.id, ...ids, ...ids).all<{ a: number; b: number; state: number }>()
    : { results: [] };
  // Beni engelleyen aramada görünmez; benim engellediğim "engelli" görünür
  const walls = ids.length
    ? await env.DB.prepare(`SELECT a, b FROM blocks WHERE (a = ?1 AND b IN (${ids.map(() => '?').join(',')})) OR (b = ?1 AND a IN (${ids.map(() => '?').join(',')}))`)
      .bind(a.id, ...ids, ...ids).all<{ a: number; b: number }>().catch(() => ({ results: [] as { a: number; b: number }[] }))
    : { results: [] };
  const out: FoundPlayer[] = [];
  for (const r of results) {
    if (walls.results.some((w) => w.a === r.id)) continue;
    const mine = walls.results.some((w) => w.b === r.id);
    if (!r.tag) r.tag = await ensureTag(env, r);
    if (!r.tag) continue;
    const f = rel.results.find((x) => x.a === r.id || x.b === r.id);
    const state: FriendState = r.id === a.id ? 'self' : f?.state ? 'friend' : f ? (f.a === a.id ? 'sent' : 'got') : mine ? 'blocked' : 'none';
    out.push({ ...peerOf(r, now), ...(mine ? { online: undefined } : {}), state });
  }
  return json({ results: out });
}

/** Etiketin sahibi (yoksa null). */
const accountByTag = (env: Env, tag: string) =>
  env.DB.prepare('SELECT id, name, tag FROM accounts WHERE tag = ?').bind(tag).first<{ id: number; name: string; tag: string }>();

/** Arkadaş sayısı ve yanıt bekleyen giden istekler. */
async function friendCounts(env: Env, id: number): Promise<{ friends: number; out: number }> {
  const r = await env.DB.prepare('SELECT COALESCE(SUM(state = 1), 0) AS f, COALESCE(SUM(state = 0 AND a = ?1), 0) AS o FROM friends WHERE a = ?1 OR b = ?1').bind(id).first<{ f: number; o: number }>();
  return { friends: r?.f ?? 0, out: r?.o ?? 0 };
}

/** Arkadaş ekle: istek gönderir; o oyuncu zaten istek gönderdiyse kabul eder (iki taraf da arkadaş olur). */
async function friendAdd(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ tag?: string }>(req);
  const tag = normTag(String(b?.tag ?? ''));
  if (!isTag(tag)) return fail(400, 'bad_tag');
  const t = await accountByTag(env, tag);
  if (!t) return fail(404, 'no_tag');
  if (t.id === a.id) return fail(400, 'friend_self');
  if (await blockedBy(env, t.id, a.id)) return fail(404, 'no_tag');
  if (await blockedBy(env, a.id, t.id)) return fail(409, 'you_blocked');
  const rel = await relationOf(env, a.id, t.id);
  const now = Date.now();
  if (rel?.state === 1) return json({ state: 'friend' satisfies FriendState });
  const mine = await friendCounts(env, a.id);
  if (rel && rel.a === t.id) {
    // Gelen isteği kabul: iki tarafın da arkadaş sınırı
    if (mine.friends >= FRIENDS_MAX || (await friendCounts(env, t.id)).friends >= FRIENDS_MAX) return fail(409, 'friends_full');
    await env.DB.prepare('UPDATE friends SET state = 1, updated = ? WHERE a = ? AND b = ?').bind(now, t.id, a.id).run();
    return json({ state: 'friend' satisfies FriendState });
  }
  if (rel) return json({ state: 'sent' satisfies FriendState });
  if (mine.friends >= FRIENDS_MAX) return fail(409, 'friends_full');
  if (mine.out >= FRIEND_REQUESTS_MAX) return fail(429, 'requests_full');
  if (await limited(env, [{ key: `istek:${a.id}`, max: 30, ms: 3600000 }], now)) return fail(429, 'friend_limit');
  await env.DB.prepare('INSERT OR IGNORE INTO friends (a, b, state, created, updated) VALUES (?, ?, 0, ?, ?)').bind(a.id, t.id, now, now).run();
  return json({ state: 'sent' satisfies FriendState });
}

/** Arkadaşlıktan çıkar, gelen isteği reddet ya da giden isteği geri al (ikisi arasındaki satır silinir). */
async function friendRemove(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ tag?: string }>(req);
  const tag = normTag(String(b?.tag ?? ''));
  if (!isTag(tag)) return fail(400, 'bad_tag');
  const t = await accountByTag(env, tag);
  if (t) await env.DB.prepare('DELETE FROM friends WHERE (a = ?1 AND b = ?2) OR (a = ?2 AND b = ?1)').bind(a.id, t.id).run();
  return json({ state: 'none' satisfies FriendState });
}

// ---------------------------------------------------------------- özel odalar (2026-12-20, migration 0020; oda sunucusu worker/room.ts)

interface RoomRow { id: string; host: number; name: string; seats: number; settings: string; state: string; created: number; updated: number; online: number; online_at: number; edition: string }

/** Bu sürümün odası (öteki sürümün odası yok sayılır: katılma, bilet, kayıt, davet). */
const roomById = (env: Env, id: string) => env.DB.prepare('SELECT * FROM rooms WHERE id = ? AND edition = ?').bind(id, editionOf(env)).first<RoomRow>();
const memberOf = (env: Env, room: string, acc: number) =>
  env.DB.prepare('SELECT seat, nation, hidden FROM room_members WHERE room = ? AND account = ?').bind(room, acc).first<{ seat: number | null; nation: string | null; hidden: number }>();

/** Odanın üyeleri (katılma sırasıyla), adları, etiketleri ve rozetleriyle. */
async function roomMembers(env: Env, rooms: RoomRow[]): Promise<Map<string, RoomMember[]>> {
  const out = new Map<string, RoomMember[]>(rooms.map((r) => [r.id, []]));
  if (!rooms.length) return out;
  const now = Date.now();
  const { results } = await env.DB.prepare(
    `SELECT m.room AS room, m.seat AS seat, m.nation AS nation, m.account AS id, x.name AS name, x.tag AS tag, x.seen_at AS seen_at, ${BADGE_COLS}
     FROM room_members m JOIN accounts x ON x.id = m.account WHERE m.room IN (${rooms.map(() => '?').join(',')}) ORDER BY m.joined`,
  ).bind(...rooms.map((r) => r.id)).all<PeerRow & { room: string; seat: number | null; nation: string | null }>();
  const host = new Map(rooms.map((r) => [r.id, r.host]));
  for (const r of results) out.get(r.room)?.push({ tag: r.tag ?? '', name: r.name, ...badgeFields(r, now), nation: r.nation, seat: r.seat, host: host.get(r.room) === r.id });
  return out;
}

async function roomInfos(env: Env, a: AccountRow, rooms: RoomRow[]): Promise<RoomInfo[]> {
  const members = await roomMembers(env, rooms);
  const saves = rooms.length
    ? (await env.DB.prepare(`SELECT room, at, meta FROM room_saves WHERE room IN (${rooms.map(() => '?').join(',')})`).bind(...rooms.map((r) => r.id)).all<{ room: string; at: number; meta: string }>()).results
    : [];
  const now = Date.now();
  return rooms.map((r): RoomInfo => {
    const s = saves.find((x) => x.room === r.id);
    let settings: unknown = {};
    try { settings = JSON.parse(r.settings); } catch { /* bozuk ayar: varsayılan */ }
    return {
      id: r.id, name: r.name, seats: r.seats, state: r.state === 'play' ? 'play' : 'lobby', settings: cleanRoomSettings(settings, r.seats),
      members: members.get(r.id) ?? [], online: now - r.online_at < ROOM_ONLINE_STALE_MS ? r.online : 0, host: r.host === a.id,
      created: r.created, updated: r.updated, save: s ? { at: s.at, meta: JSON.parse(s.meta) as Record<string, unknown> } : null,
    };
  });
}

/** Hesabın listesindeki odalar (kendi gizlediği hariç), en son oynanan önce. */
async function roomList(env: Env, a: AccountRow): Promise<Response> {
  const { results } = await env.DB.prepare(
    'SELECT r.* FROM rooms r JOIN room_members m ON m.room = r.id AND m.account = ? WHERE m.hidden = 0 AND r.edition = ? ORDER BY r.updated DESC LIMIT ?',
  ).bind(a.id, editionOf(env), ROOMS_MAX).all<RoomRow>();
  return json({ rooms: await roomInfos(env, a, results) });
}

/** Hesabın oda yerleri dolu mu (bu sürümde listesindeki, gizlemediği odalar; `roomSlotsFor`). */
async function roomSlotsFull(env: Env, a: AccountRow): Promise<boolean> {
  const n = await env.DB.prepare('SELECT COUNT(*) AS n FROM room_members m JOIN rooms r ON r.id = m.room WHERE m.account = ? AND m.hidden = 0 AND r.edition = ?')
    .bind(a.id, editionOf(env)).first<{ n: number }>();
  return (n?.n ?? 0) >= roomSlotsFor(accountTier(a));
}

/** Oda kur: koltuk sayısı (2–5), ad ve harekâtın ayarları (ülke oyuna girerken seçilir). Kuran ilk üyedir. */
async function roomCreate(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ name?: string; seats?: number; settings?: unknown; nation?: string }>(req);
  const seats = Math.round(Number(b?.seats));
  if (!(seats >= ROOM_SEATS_MIN && seats <= ROOM_SEATS_MAX)) return fail(400, 'bad_seats');
  const name = cleanRoomName(String(b?.name ?? '')) || `${a.name}`;
  if (await roomSlotsFull(env, a)) return fail(409, 'room_slots_full');
  const id = randomHex(8);
  const now = Date.now();
  const settings = cleanRoomSettings(b?.settings, seats);
  const nation = typeof b?.nation === 'string' && (NATION_IDS as readonly string[]).includes(b.nation) ? b.nation : null;
  await env.DB.batch([
    env.DB.prepare('INSERT INTO rooms (id, host, name, seats, settings, state, created, updated, edition) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)')
      .bind(id, a.id, name, seats, JSON.stringify(settings), 'lobby', now, now, editionOf(env)),
    env.DB.prepare('INSERT INTO room_members (room, account, nation, joined) VALUES (?, ?, ?, ?)').bind(id, a.id, nation, now),
  ]);
  const r = await roomById(env, id);
  return json({ room: (await roomInfos(env, a, [r!]))[0] });
}

/** Oda adını değiştir: yalnız kuran; herkesin listesinde değişir. Oda sunucusu açıksa odadakilere de söylenir. */
async function roomRename(req: Request, env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  if (r.host !== a.id) return fail(403, 'not_host');
  const b = await body<{ name?: string }>(req);
  const name = cleanRoomName(String(b?.name ?? ''));
  if (!name) return fail(400, 'bad_name');
  await env.DB.prepare('UPDATE rooms SET name = ? WHERE id = ?').bind(name, r.id).run();
  await tellRoom(env, r.id, { t: 'renamed', name });
  return json({ ok: true, name });
}

/** Odayı ve ona bağlı her şeyi siler (kuran sildi ya da hesabını sildi); oda sunucusu odadakileri çıkarır. */
async function dropRoom(env: Env, id: string): Promise<void> {
  await env.DB.batch(['room_members', 'room_invites', 'room_saves'].map((t) => env.DB.prepare(`DELETE FROM ${t} WHERE room = ?`).bind(id))
    .concat(env.DB.prepare('DELETE FROM rooms WHERE id = ?').bind(id)));
  await tellRoom(env, id, { t: 'deleted' });
}

/**
 * Odayı sil (kullanıcı kararı 2026-12-20): kuran silince oda herkesin listesinden gider. Kurmayan silince yalnız kendi listesinden:
 * oyun başlamadıysa koltuğu boşalır (üyelikten çıkar), başladıysa tarafı oyunda kalır, oda yalnız onda gizlenir.
 */
async function roomDelete(env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  if (r.host === a.id) {
    await dropRoom(env, r.id);
    return json({ ok: true, deleted: true });
  }
  if (r.state === 'lobby') {
    await env.DB.prepare('DELETE FROM room_members WHERE room = ? AND account = ?').bind(r.id, a.id).run();
    await tellRoom(env, r.id, { t: 'left', account: a.id });
  } else await env.DB.prepare('UPDATE room_members SET hidden = 1 WHERE room = ? AND account = ?').bind(r.id, a.id).run();
  return json({ ok: true, deleted: false });
}

/** Arkadaşı odaya çağır: yalnız kuran, yalnız arkadaşını, oyun başlamadan ve boş koltuk varken. */
async function roomInvite(req: Request, env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  if (r.host !== a.id) return fail(403, 'not_host');
  if (r.state !== 'lobby') return fail(409, 'room_started');
  const b = await body<{ tag?: string }>(req);
  const tag = normTag(String(b?.tag ?? ''));
  const t = isTag(tag) ? await accountByTag(env, tag) : null;
  if (!t) return fail(404, 'no_tag');
  if ((await relationOf(env, a.id, t.id))?.state !== 1) return fail(403, 'not_friend');
  const [members, invites] = await env.DB.batch<{ n: number }>([
    env.DB.prepare('SELECT COUNT(*) AS n FROM room_members WHERE room = ?').bind(r.id),
    env.DB.prepare('SELECT COUNT(*) AS n FROM room_invites WHERE room = ?').bind(r.id),
  ]);
  if (await memberOf(env, r.id, t.id)) return json({ ok: true, member: true });
  if ((members.results[0]?.n ?? 0) >= r.seats) return fail(409, 'room_full');
  if ((invites.results[0]?.n ?? 0) >= 20) return fail(429, 'invite_limit');
  await env.DB.prepare('INSERT OR REPLACE INTO room_invites (room, account, by, at) VALUES (?, ?, ?, ?)').bind(r.id, t.id, a.id, Date.now()).run();
  return json({ ok: true });
}

/**
 * Daveti kabul et (ya da kendi listesinden gizlediği odaya dön): üye olur, oda listesine girer. Girebilen (davetli ya da arkadaşlara
 * açık odada kurucunun arkadaşı) boş koltuk yoksa (oda dolu ya da oyun başladı: oyun ancak bütün koltuklar dolunca başlar) üye
 * olmaz, izler (watch: true; kullanıcı kararı 2026-12-20): lobiye girer, arkada süren oyunu görür, oyuna giremez. Daveti durur:
 * lobide koltuk boşalınca aynı istekle oturur.
 */
async function roomJoin(req: Request, env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  const b = await body<{ nation?: string }>(req);
  const m = await memberOf(env, r.id, a.id);
  if (m) {
    if (m.hidden) {
      if (await roomSlotsFull(env, a)) return fail(409, 'room_slots_full');
      await env.DB.prepare('UPDATE room_members SET hidden = 0 WHERE room = ? AND account = ?').bind(r.id, a.id).run();
    }
    await env.DB.prepare('DELETE FROM room_invites WHERE room = ? AND account = ?').bind(r.id, a.id).run();
    return json({ room: (await roomInfos(env, a, [r]))[0] });
  }
  // Arkadaşlara açık odaya kurucunun arkadaşı davetsiz girer (arkadaş listesinden "Şimdi gir"); öteki herkes davetle ya da kurucunun izniyle
  if (!(await mayEnter(env, a, r))) return fail(403, 'not_invited');
  const n = await env.DB.prepare('SELECT COUNT(*) AS n FROM room_members WHERE room = ?').bind(r.id).first<{ n: number }>();
  if (r.state !== 'lobby' || (n?.n ?? 0) >= r.seats) return json({ room: (await roomInfos(env, a, [r]))[0], watch: true });
  if (await roomSlotsFull(env, a)) return fail(409, 'room_slots_full');
  const nation = typeof b?.nation === 'string' && (NATION_IDS as readonly string[]).includes(b.nation) ? b.nation : null;
  await env.DB.batch([
    env.DB.prepare('INSERT INTO room_members (room, account, nation, joined) VALUES (?, ?, ?, ?)').bind(r.id, a.id, nation, Date.now()),
    env.DB.prepare('DELETE FROM room_invites WHERE room = ? AND account = ?').bind(r.id, a.id),
  ]);
  // Lobidekiler yeni oyuncuyu hemen görsün (izlerken oturan da)
  await tellRoom(env, r.id, { t: 'members' });
  return json({ room: (await roomInfos(env, a, [r]))[0] });
}

/** Odaya girebilir mi (üye değilken): davetli ya da oda arkadaşlara açık ve kurucunun arkadaşı. */
async function mayEnter(env: Env, a: AccountRow, r: RoomRow): Promise<boolean> {
  if (await env.DB.prepare('SELECT 1 FROM room_invites WHERE room = ? AND account = ?').bind(r.id, a.id).first()) return true;
  return roomAccessOf(r) === 'friends' && (await relationOf(env, a.id, r.host))?.state === 1;
}

/** Odanın giriş ayarı (RoomAccess). */
function roomAccessOf(r: RoomRow): 'friends' | 'invite' {
  let s: unknown = {};
  try { s = JSON.parse(r.settings); } catch { /* varsayılan */ }
  return cleanRoomSettings(s, r.seats).access;
}

/**
 * Odaya girmek için kurucudan izin iste (arkadaş listesinden "İzin iste", kullanıcı isteği 2026-12-20): istek oda sunucusuna gider,
 * kurucu lobide ya da oyunun içinde izin verince davet yazılır; isteyen davetle girer (boş koltuk yoksa izler). Yalnız odadaki birinin
 * arkadaşı ister (oda ona arkadaş listesinde görünür); boş koltuğa oturacakken kendi oda yerleri doluysa istek gitmez.
 */
async function roomAsk(env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  if (await memberOf(env, r.id, a.id)) return json({ ok: true, member: true });
  const [n, fr] = await env.DB.batch<{ n: number }>([
    env.DB.prepare('SELECT COUNT(*) AS n FROM room_members WHERE room = ?').bind(r.id),
    env.DB.prepare('SELECT COUNT(*) AS n FROM room_members m JOIN friends f ON f.state = 1 AND ((f.a = ?2 AND f.b = m.account) OR (f.b = ?2 AND f.a = m.account)) WHERE m.room = ?1').bind(r.id, a.id),
  ]);
  if (!(fr.results[0]?.n ?? 0)) return fail(403, 'not_invited');
  if (r.state === 'lobby' && (n.results[0]?.n ?? 0) < r.seats && await roomSlotsFull(env, a)) return fail(409, 'room_slots_full');
  // Kurucu bu oyuncuyu engellediyse istek ona gösterilmez; isteyen yanıtsız kalmış gibi görür
  if (await blockedBy(env, r.host, a.id)) return json({ ok: true });
  await tellRoom(env, r.id, { t: 'ask', id: a.id, tag: (await ensureTag(env, a)) ?? '', name: a.name });
  return json({ ok: true });
}

async function roomDecline(env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  await env.DB.prepare('DELETE FROM room_invites WHERE room = ? AND account = ?').bind(r.id, a.id).run();
  return json({ ok: true });
}

/** Oda bileti: tarayıcı WebSocket'e başlık koyamaz; oturumlu istekle 60 sn geçerli, odaya ve hesaba bağlı imzalı bilet alınır. */
const roomKey = (env: Env): string => env.ROOM_KEY ?? env.ADMIN_KEY ?? 'yerel-oda';

async function roomTicket(env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  // Üye ya da izleyebilen (davetli, arkadaşlara açık odada kurucunun arkadaşı)
  if (!(await memberOf(env, r.id, a.id)) && !(await mayEnter(env, a, r))) return fail(403, 'not_member');
  const exp = Date.now() + 60000;
  const sig = await sha256(`oda:${r.id}:${a.id}:${exp}:${roomKey(env)}`);
  return json({ ticket: `${a.id}.${exp}.${sig}` });
}

/**
 * Odaya bağlantı (WebSocket): bilet doğrulanır, oyuncunun bilgisi (ad, etiket, rozetler, takılı görünümler) ve odanın satırı oda
 * sunucusuna (Durable Object, oda başına bir tane) başlıkla iletilir. Üye olmayan izleyicidir (bileti roomTicket'ta izinle alındı).
 */
async function roomSocket(req: Request, env: Env, url: URL, id: string): Promise<Response> {
  if (req.headers.get('upgrade') !== 'websocket') return fail(426, 'need_websocket');
  if (!env.ROOMS) return fail(503, 'rooms_off');
  const [acc, exp, sig] = (url.searchParams.get('t') ?? '').split('.');
  const accId = Number(acc);
  if (!Number.isInteger(accId) || !(Number(exp) > Date.now()) || !same(sig ?? '', await sha256(`oda:${id}:${accId}:${exp}:${roomKey(env)}`))) return fail(401, 'bad_ticket');
  const r = await roomById(env, id);
  if (!r) return fail(404, 'no_room');
  const m = (await memberOf(env, id, accId)) ?? { seat: null, nation: null, hidden: 0 };
  const a = await env.DB.prepare(`SELECT x.id AS id, x.name AS name, x.tag AS tag, x.seen_at AS seen_at, ${BADGE_COLS} FROM accounts x WHERE x.id = ?`).bind(accId).first<PeerRow>();
  if (!a) return fail(404, 'no_account');
  // Takılı görünümler (ana oyunun cüzdanı): öteki oyuncular da görür (kullanıcı kararı 2026-12-20)
  const looks = await env.DB.prepare('SELECT plane, look FROM looks WHERE account_id = ? AND worn = 1').bind(wid(a)).all<{ plane: string; look: string }>().catch(() => ({ results: [] as { plane: string; look: string }[] }));
  const player = {
    id: a.id, tag: a.tag ?? '', name: a.name, ...badgeFields(a, Date.now()), nation: m.nation, seat: m.seat, host: r.host === a.id,
    looks: Object.fromEntries(looks.results.map((l) => [l.plane, l.look])),
  };
  const fwd = new Request(req.url, req);
  fwd.headers.set('x-wsb-player', encodeURIComponent(JSON.stringify(player)));
  fwd.headers.set('x-wsb-room', encodeURIComponent(JSON.stringify(r)));
  return env.ROOMS.get(env.ROOMS.idFromName(id)).fetch(fwd);
}

/** Oda sunucusuna sunucudan haber (ad değişti, oda silindi, oyuncu ayrıldı). Oda kapalıysa (kimse yok) bir şey yapmaz. */
async function tellRoom(env: Env, id: string, msg: Record<string, unknown>): Promise<void> {
  if (!env.ROOMS) return;
  await env.ROOMS.get(env.ROOMS.idFromName(id)).fetch('https://oda/tell', { method: 'POST', body: JSON.stringify(msg) }).catch(() => undefined);
}

/** Odanın kaydı (üyeye ve izleyebilene: oyunda kimse yokken lobide donuk görünür): oyunu yöneten istemcinin son yüklediği. */
async function roomSaveGet(env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  if (!(await memberOf(env, r.id, a.id)) && !(await mayEnter(env, a, r))) return fail(403, 'not_member');
  const row = await env.DB.prepare('SELECT turn, at, meta, data FROM room_saves WHERE room = ?').bind(r.id).first<{ turn: number; at: number; meta: string; data: ArrayBuffer }>();
  if (!row) return fail(404, 'no_save');
  return json({ turn: row.turn, at: row.at, meta: JSON.parse(row.meta), data: bytesToB64(new Uint8Array(row.data)) });
}

/** Odanın kaydını yükle (üye; turu öncekinden geri olmayan). Oyun başlayınca oda 'play' olur. */
async function roomSavePut(req: Request, env: Env, a: AccountRow, r: RoomRow): Promise<Response> {
  const m = await memberOf(env, r.id, a.id);
  if (!m || m.seat === null) return fail(403, 'not_member');
  const b = await body<{ turn?: number; meta?: Record<string, unknown>; data?: string }>(req);
  const turn = Math.round(Number(b?.turn));
  if (!b?.meta || typeof b.data !== 'string' || !(turn >= 0)) return fail(400, 'bad_save');
  let data: Uint8Array;
  try {
    data = b64ToBytes(b.data);
  } catch {
    return fail(400, 'bad_save');
  }
  if (data.length > SAVE_MAX_BYTES) return fail(413, 'too_big');
  const now = Date.now();
  const res = await env.DB.prepare(
    `INSERT INTO room_saves (room, turn, at, meta, data) VALUES (?1, ?2, ?3, ?4, ?5)
     ON CONFLICT (room) DO UPDATE SET turn = ?2, at = ?3, meta = ?4, data = ?5 WHERE room_saves.turn <= ?2`,
  ).bind(r.id, turn, now, JSON.stringify({ ...b.meta, room: r.id }), data).run();
  await env.DB.prepare('UPDATE rooms SET updated = ? WHERE id = ?').bind(now, r.id).run();
  return json({ ok: true, stored: !!res.meta.changes });
}

/** /rooms/<id>[/<iş>] yönlendirmesi. */
async function roomRoute(req: Request, env: Env, url: URL, a: AccountRow, id: string, act: string): Promise<Response> {
  const m = req.method;
  const r = await roomById(env, id);
  if (!r) return fail(404, 'no_room');
  if (act === '' && m === 'PATCH') return roomRename(req, env, a, r);
  if (act === '' && m === 'DELETE') return roomDelete(env, a, r);
  if (act === 'invite' && m === 'POST') return roomInvite(req, env, a, r);
  if (act === 'join' && m === 'POST') return roomJoin(req, env, a, r);
  if (act === 'decline' && m === 'POST') return roomDecline(env, a, r);
  if (act === 'ask' && m === 'POST') return roomAsk(env, a, r);
  if (act === 'ticket' && m === 'POST') return roomTicket(env, a, r);
  if (act === 'save' && m === 'GET') return roomSaveGet(env, a, r);
  if (act === 'save' && m === 'PUT') return roomSavePut(req, env, a, r);
  void url;
  return fail(404, 'not_found');
}

// ---------------------------------------------------------------- destekçi paketi (Polar)

const POLAR_API = 'https://api.polar.sh/v1';
/** Ödeme oturumu ve abonelik sayfası açma sınırı: hesap başına (Polar'a gereksiz istek gitmesin). */
const LIMIT_SUPPORT = { max: 20, ms: 60 * 60 * 1000 };
/** Bildirimin zaman damgası en çok bu kadar eski ya da ileri olabilir (yeniden oynatma). */
const WEBHOOK_TOLERANCE_S = 300;
/** Sayılan sipariş durumları (iade edilen kısım tutardan düşülür). */
const PAID_STATES = ['paid', 'partially_refunded', 'refunded'];
/** Polar abonelik durumları: dönem sonuna kadar geçerli; ödemesi gecikmiş (Polar yeniden dener). */
const SUB_LIVE = ['active', 'trialing'];
const SUB_LATE = 'past_due';

/** Polar API isteği (belirteç POLAR_TOKEN). */
async function polar(env: Env, method: string, path: string, payload?: unknown): Promise<{ status: number; out: Record<string, unknown> | null }> {
  const res = await fetch(`${env.POLAR_API ?? POLAR_API}${path}`, {
    method,
    headers: { authorization: `Bearer ${env.POLAR_TOKEN}`, ...(payload ? { 'content-type': 'application/json' } : {}) },
    body: payload ? JSON.stringify(payload) : undefined,
  }).catch((e: unknown) => {
    console.error(e);
    return null;
  });
  const out = res ? await res.json().catch(() => null) as Record<string, unknown> | null : null;
  return { status: res?.status ?? 0, out };
}

/** Aylık ürünlerin kimlikleri (1., 2., 3. seviye; POLAR_SUB_PRODUCTS). */
const subProducts = (env: Env): string[] => (env.POLAR_SUB_PRODUCTS ?? '').split(',').map((x) => x.trim()).filter(Boolean);
/** Ürünün seviyesi (aylık ürünlerden biri değilse 0). */
function levelOfProduct(env: Env, id: unknown): number {
  const i = subProducts(env).indexOf(String(id));
  return i >= 0 ? i + 1 : 0;
}

interface SubRow {
  id: string; account_id: number; level: number; status: string; period_end: number | null; cancel_at_end: number; started: number;
  ended: number | null; until: number; activated: number; refunded: number; customer_id: string | null; modified: number;
}

/** Hesabın geçerli aboneliği: en son başlayanı (ödemesi hiç alınmamış oturumlar sayılmaz). */
async function currentSub(env: Env, accountId: number): Promise<SubRow | null> {
  return env.DB.prepare(
    "SELECT * FROM support_subs WHERE account_id = ? AND status NOT IN ('incomplete', 'incomplete_expired') ORDER BY started DESC, id DESC LIMIT 1",
  ).bind(accountId).first<SubRow>();
}

/**
 * Hesabın abonelik sütunları support_subs'tan: geçerli aboneliğin seviyesi, geçerli olduğu son an, dönem sonu, yenilenecek mi;
 * şimdiye kadarki en yüksek seviye (iade edilmemiş; tek seferlik ödemelerin kalıcı seviyesi dahil). support_cents önce yazılmış olmalı.
 */
async function recomputeSupport(env: Env, accountId: number): Promise<void> {
  const cur = await currentSub(env, accountId);
  const paid = await env.DB.prepare('SELECT support_cents AS c FROM accounts WHERE id = ?').bind(accountId).first<{ c: number }>();
  const peak = await env.DB.prepare('SELECT MAX(level) AS p FROM support_subs WHERE account_id = ? AND activated = 1 AND refunded = 0')
    .bind(accountId).first<{ p: number | null }>();
  const renews = !!cur && SUB_LIVE.includes(cur.status) && !cur.cancel_at_end && cur.ended === null && !cur.refunded;
  await env.DB.prepare('UPDATE accounts SET sub_level = ?, sub_until = ?, sub_end = ?, sub_renews = ?, support_peak = MAX(?, ?) WHERE id = ?')
    .bind(cur?.level ?? 0, cur?.until ?? 0, cur?.period_end ?? 0, renews ? 1 : 0, supportTier(paid?.c ?? 0), peak?.p ?? 0, accountId).run();
}

/**
 * Aboneliği Polar'da hemen bitirir (seviye değişince eskisi, iade, hesap silme): ücret bir daha alınmaz. Başarılıysa (ya da
 * Polar'da zaten bitmiş ya da yoksa) satır bitmiş işaretlenir; olmazsa zamanlı görev yeniden dener (revokeStaleSubs).
 */
async function revokeSub(env: Env, id: string): Promise<boolean> {
  if (!env.POLAR_TOKEN) return false;
  const r = await polar(env, 'DELETE', `/subscriptions/${encodeURIComponent(id)}`);
  if (r.status !== 200 && r.status !== 403 && r.status !== 404) {
    console.error('polar revoke', id, r.status, JSON.stringify(r.out).slice(0, 300));
    return false;
  }
  const now = Date.now();
  await env.DB.prepare('UPDATE support_subs SET ended = COALESCE(ended, ?1), until = MIN(until, ?1), updated = ?1 WHERE id = ?2').bind(now, id).run();
  return true;
}

/**
 * Seviye değişince (2026-12-02 kullanıcı kararı: birikme yok) yeni abonelik etkin olunca hesabın öteki süren abonelikleri hemen
 * biter; kalan günleri aktarılmaz.
 */
async function revokeOlder(env: Env, accountId: number): Promise<void> {
  const cur = await currentSub(env, accountId);
  if (!cur || !SUB_LIVE.includes(cur.status) || cur.ended !== null) return;
  const { results } = await env.DB.prepare(
    "SELECT id FROM support_subs WHERE account_id = ? AND id != ? AND ended IS NULL AND status IN ('active', 'trialing', 'past_due')",
  ).bind(accountId, cur.id).all<{ id: string }>();
  for (const r of results) await revokeSub(env, r.id);
  if (results.length) await recomputeSupport(env, accountId);
}

/** Zamanlı görev: bildirim sırasında bitirilemeyen eski abonelikler (Polar'a ulaşılamadı) yeniden denenir. */
async function revokeStaleSubs(env: Env): Promise<void> {
  if (!env.POLAR_TOKEN) return;
  const { results } = await env.DB.prepare(
    `SELECT o.id AS id, o.account_id AS account_id FROM support_subs o WHERE o.ended IS NULL AND o.status IN ('active', 'trialing', 'past_due')
       AND EXISTS (SELECT 1 FROM support_subs n WHERE n.account_id = o.account_id AND n.id != o.id AND n.started > o.started
         AND n.activated = 1 AND n.ended IS NULL AND n.status IN ('active', 'trialing')) LIMIT 3`,
  ).all<{ id: string; account_id: number }>();
  for (const r of results) if (await revokeSub(env, r.id)) await recomputeSupport(env, r.account_id);
}

/**
 * Ödeme oturumu (2026-12-02'den beri aylık abonelik): oyuncunun seçtiği seviyenin (1–3) aylık ürünü için Polar'da oturum açılır,
 * ödeme sayfasının adresi döner. Hesap kimliği ve seviye metadata'ya yazılır (Polar aboneliğe ve siparişe kopyalar); e-posta ve
 * başka hesap bilgisi gönderilmez. Kurucu seviyesi ve altı ile süren aboneliğin kendi seviyesi satın alınmaz (yenilemesi ve
 * iptali Aboneliği yönet sayfasında). Başka seviye seçilirse ödemeyle yeni abonelik başlar, eskisi biter (revokeOlder).
 */
async function supportCheckout(req: Request, env: Env, a: AccountRow): Promise<Response> {
  // 2026-12-06'dan beri tek seferlik (kullanıcı kararı): serbest fiyatlı tek ürün (POLAR_PRODUCT_ID), tutar seviyenin fiyatından
  // hesabın tek seferlik toplamı düşülerek (shared.ts levelCost). Seviye ödeme bildirimiyle toplamdan gelir.
  if (!env.POLAR_TOKEN || !env.POLAR_PRODUCT_ID) return fail(503, 'support_off');
  const b = await body<{ level?: number; lang?: string }>(req);
  const level = Number(b?.level);
  if (!Number.isInteger(level) || level < 1 || level > 3) return fail(400, 'bad_level');
  const full = levelCost(a.support_cents ?? 0, level);
  if (!full) return fail(409, 'have_level');
  const now = Date.now();
  // Test pilotu indirimi (2026-12-09): tutar sunucuda indirimli açılır (kod yok); indirim payı (credit) siparişe yazılır, seviye tam
  // fiyatla sayılır (orderEvent)
  const amount = testerOn(a, now) ? testerPrice(full) : full;
  const credit = full - amount;
  if (amount < SUPPORT_MIN || amount > SUPPORT_MAX) return fail(400, 'bad_amount');
  if (await limited(env, [{ key: `sp:hesap:${a.id}`, ...LIMIT_SUPPORT }], now)) return fail(429, 'support_limit');
  const site = (env.SITE_URL ?? 'https://warsimbox.com').replace(/\/$/, '');
  const l = langCode(b?.lang) === 'en' ? 'en' : 'tr';
  const ip = clientIp(req);
  // Ödeme penceresi oyunun üstünde açılır (gömülü): oyunun adresi; yerel denemede localhost. Polar'da Settings → Embedding'de
  // listelenmiş olmalı
  const origin = req.headers.get('origin') ?? '';
  const embed = origin === new URL(site).origin || /^http:\/\/localhost(:\d+)?$/.test(origin) ? origin : new URL(site).origin;
  const open = (currency: SupportCurrency) => polar(env, 'POST', '/checkouts/', {
    products: [env.POLAR_PRODUCT_ID],
    amount,
    currency,
    metadata: { account: a.id, level, full, ...(credit > 0 ? { credit } : {}) },
    embed_origin: embed,
    success_url: `${site}/destek/?durum=tamam&l=${l}`,
    return_url: `${site}/destek/?durum=geri&l=${l}`,
    // Vergi ve para birimi için alıcının ülkesi (Polar'ın önerisi: Worker'da CF-Connecting-IP)
    ...(ip !== 'yerel' ? { customer_ip_address: ip } : {}),
  });
  // Avro ülkelerinde avro (2026-12-28). Avro oturumu açılamazsa (ör. Polar'daki üründe avro fiyatı yok) aynı tutar dolarla denenir:
  // oyuncu ödemesiz kalmasın. Gerçekten açılan para birimi pencereye döner
  let currency = supportCurrency(countryOf(req, env));
  let r = await open(currency);
  const opened = () => r.status >= 200 && r.status < 300 && typeof r.out?.url === 'string';
  if (!opened() && currency !== 'usd') {
    console.error('polar checkout', currency, r.status, JSON.stringify(r.out).slice(0, 500));
    currency = 'usd';
    r = await open(currency);
  }
  if (!opened()) {
    console.error('polar checkout', currency, r.status, JSON.stringify(r.out).slice(0, 500));
    return fail(502, 'support_failed');
  }
  return json({ url: r.out?.url, amount, credit, currency });
}

/**
 * Test pilotu (2026-12-09): oyun hesapla açılınca istemci gerekiyorsa çağırır (Play uygulamasında işaretsizken ya da işaretli
 * ama indirimi başlamamışken). Play uygulamasından gelen işaretsiz hesap PLAY_TEST_UNTIL'e dek işaretlenir: kapalı testte
 * uygulamayı yalnız testçiler kurabilir. İşaretli hesabın indirimi bu ilk girişte başlar (yönetici aracıyla işaretlenen de bir
 * sonraki girişinde). Erken erişim sunucusu işaretlemez (Play uygulaması ana siteyi açar).
 */
async function noteTester(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ play?: boolean }>(req);
  const now = Date.now();
  let at = a.tester_at ?? 0;
  if (!at && b?.play === true && !isEarly(env) && now < PLAY_TEST_UNTIL && /Android/.test(req.headers.get('user-agent') ?? '')) {
    at = now;
    await env.DB.prepare("UPDATE accounts SET tester_at = ?, tester_how = 'play' WHERE id = ? AND tester_at = 0").bind(now, a.id).run();
  }
  if (at && !a.tester_from && !isEarly(env)) await env.DB.prepare('UPDATE accounts SET tester_from = ? WHERE id = ? AND tester_from IS NULL').bind(now, a.id).run();
  const fresh = at ? await env.DB.prepare('SELECT * FROM accounts WHERE id = ?').bind(a.id).first<AccountRow>() : null;
  return json({ account: publicAccount(fresh ?? a) });
}

// ---------------------------------------------------------------- günlük görevler (2026-12-14; src/net/quests.ts)

interface QuestDayRow {
  day: number;
  picks: string;
  progress: string;
  /** O gün değiştirilen görev (günde bir kez; null: hak duruyor). */
  rerolled: string | null;
}

const questRowOf = (env: Env, a: AccountRow, day: number) =>
  env.DB.prepare('SELECT day, picks, progress, rerolled FROM quest_days WHERE account_id = ? AND day = ?').bind(wid(a), day).first<QuestDayRow>();

/** Günün satırı; yoksa görevleri hesaplanıp yazılır (aynı anda gelen iki istek aynı görevleri hesaplar, biri yazar). */
async function questRow(env: Env, a: AccountRow, day: number): Promise<QuestDayRow> {
  const r = await questRowOf(env, a, day);
  if (r) return r;
  const picks = dailyPicks(questSeed(a.name_key, a.created), day).join(',');
  await env.DB.prepare('INSERT OR IGNORE INTO quest_days (account_id, day, picks, updated) VALUES (?, ?, ?, ?)').bind(wid(a), day, picks, Date.now()).run();
  return (await questRowOf(env, a, day)) ?? { day, picks, progress: '{}', rerolled: null };
}

function questProgress(s: string): Record<string, unknown> {
  try {
    const o: unknown = JSON.parse(s);
    return o && typeof o === 'object' && !Array.isArray(o) ? (o as Record<string, unknown>) : {};
  } catch {
    return {};
  }
}

/** Satırın oyuna giden hâli: görevler, hedefle sınırlı ilerleme, anahtarı alınanlar, değiştirme hakkı kullanıldı mı. */
function questStateOf(r: QuestDayRow, claimed: string[]): QuestDayState {
  const picks = r.picks.split(',').filter((id) => QUEST_BY_ID[id]);
  const prog = questProgress(r.progress);
  return {
    day: r.day, picks, progress: Object.fromEntries(picks.map((id) => [id, cleanProgress(id, prog[id]) ?? 0])),
    claimed: claimed.filter((id) => picks.includes(id)), rerolled: !!r.rerolled,
  };
}

/** Bildirim ve anahtar için geçerli gün: bugün ya da anahtarı hâlâ alınabilen önceki günler (Türkiye saati). */
const questDayOk = (day: unknown, today: number): day is number => typeof day === 'number' && Number.isInteger(day) && day <= today && day >= today - CLAIM_DAYS;

/** Görevin ilerleme JSON'undaki yolu. Kimlikler yalnız harf ve tire (quests.ts): tırnak içinde güvenle durur. */
const questPath = (id: string): string => `$."${id}"`;

/**
 * Görevlerin durumu: bugün (yoksa yazılır) ve anahtarı hâlâ alınabilen önceki günler (yalnız varsa). now: sunucunun saati (oyun günü
 * kendi saatine göre değil buna göre sayar); account: anahtar sayısı güncel hesap.
 */
async function questsReply(env: Env, a: AccountRow, welcome = false): Promise<Response> {
  const gift = welcome ? await welcomeGift(env, a) : null;
  const tester = welcome ? await testerGift(env, a) : null;
  // welcome, testerGift: hesap hediyeyi aldı (şimdi ya da önce; oyun pencereyi hesap başına bir kez açar), gift: bu istek verdi
  return json({
    ...(await questsBody(env, a)), ...(gift ? { welcome: WELCOME_KEYS } : {}), ...(gift === 'new' ? { gift: WELCOME_KEYS } : {}),
    ...(tester ? { testerGift: TESTER_TURTLES } : {}),
  });
}

/**
 * Hoş geldin hediyesi (net/shop.ts WELCOME_KEYS; 2026-12-21): ana oyunda her hesaba bir kez, görevler ilk istendiğinde (oyun açılınca).
 * Erken erişimin cüzdanına verilmez (null).
 */
const welcomeGift = async (env: Env, a: AccountRow): Promise<'new' | 'had' | null> =>
  (isEarly(env) ? null : giftOnce(env, a, 'hosgeldin', WELCOME_KEYS, 'key_ledger', wallet.keys));

/** Test pilotlarına teşekkür (shared.ts TESTER_TURTLES; 2026-12-30): rozetli hesaba bir kez, oyun açılınca. Yalnız ana sunucuda. */
const testerGift = async (env: Env, a: AccountRow): Promise<'new' | 'had' | null> =>
  (isEarly(env) || !a.tester_at ? null : giftOnce(env, a, 'test-pilotu', TESTER_TURTLES, 'turtle_ledger', 'turtles'));

/**
 * Hesaba bir kezlik hediye. quest_claims'teki gün 0 satırı bir kez yazılır; bakiye (accounts'taki sütun) ve defter satırı (reason 'gift',
 * ref hediyenin adı), görev anahtarı gibi, yalnız bu işlemde yazılan satıra bağlı: aynı anda gelen iki istek iki kez vermez. 'new': bu
 * istek verdi, 'had': daha önce verilmişti.
 */
async function giftOnce(env: Env, a: AccountRow, id: string, n: number, ledger: 'key_ledger' | 'turtle_ledger', col: string): Promise<'new' | 'had'> {
  const w = wid(a);
  if (await env.DB.prepare('SELECT 1 AS x FROM quest_claims WHERE account_id = ? AND day = 0 AND quest = ?').bind(w, id).first()) return 'had';
  const fresh = 'EXISTS (SELECT 1 FROM quest_claims WHERE account_id = ?1 AND day = 0 AND quest = ?2 AND credited = 0)';
  const now = Date.now();
  const done = await env.DB.batch([
    env.DB.prepare('INSERT OR IGNORE INTO quest_claims (account_id, day, quest, at) VALUES (?1, 0, ?2, ?3)').bind(w, id, now),
    env.DB.prepare(
      `INSERT INTO ${ledger} (account_id, delta, balance, reason, ref, at) SELECT ?1, ?3, ${col} + ?3, 'gift', ?2, ?4 FROM accounts WHERE id = ?5 AND ${fresh}`,
    ).bind(w, id, n, now, a.id),
    env.DB.prepare(`UPDATE accounts SET ${col} = ${col} + ?3 WHERE id = ?4 AND ${fresh}`).bind(w, id, n, a.id),
    env.DB.prepare('UPDATE quest_claims SET credited = 1 WHERE account_id = ? AND day = 0 AND quest = ?').bind(w, id),
  ]);
  return (done[2]?.meta.changes ?? 0) > 0 ? 'new' : 'had';
}

async function questsBody(env: Env, a: AccountRow): Promise<{ now: number; today: number; days: QuestDayState[]; account: unknown }> {
  const now = Date.now();
  const today = questDay(now);
  const rows: QuestDayRow[] = [];
  for (let d = today - CLAIM_DAYS; d < today; d++) {
    const r = await questRowOf(env, a, d);
    if (r) rows.push(r);
  }
  rows.push(await questRow(env, a, today));
  const claims = (await env.DB.prepare('SELECT day, quest FROM quest_claims WHERE account_id = ? AND day >= ?').bind(wid(a), today - CLAIM_DAYS).all<{ day: number; quest: string }>()).results;
  return {
    now, today,
    days: rows.map((r) => questStateOf(r, claims.filter((c) => c.day === r.day).map((c) => c.quest))), account: publicAccount(await reload(env, a)),
  };
}

/**
 * Noel Baba'yı düşürmenin ödülü (yılbaşı sürprizi, sim/santa.ts; 2026-12-19): günde bir kez SANTA_KEYS anahtar, quest_claims'te o günün
 * 'noel' satırı. Düşürmeyi sunucu göremez, istemciye güvenir: günlük sınır kötüye kullanımı günde SANTA_KEYS anahtarla sınırlar.
 * Yinelenen istek anahtar eklemez; yanıtta santa: bu istek anahtar verdi mi.
 */
async function santaClaim(env: Env, a: AccountRow): Promise<Response> {
  const now = Date.now();
  const day = questDay(now);
  const w = wid(a);
  const K = wallet.keys;
  const fresh = "EXISTS (SELECT 1 FROM quest_claims WHERE account_id = ?1 AND day = ?2 AND quest = 'noel' AND credited = 0)";
  const res = await env.DB.batch([
    env.DB.prepare("INSERT OR IGNORE INTO quest_claims (account_id, day, quest, at) VALUES (?1, ?2, 'noel', ?3)").bind(w, day, now),
    env.DB.prepare(
      `INSERT INTO key_ledger (account_id, delta, balance, reason, ref, at) SELECT ?1, ?3, ${K} + ?3, 'santa', ?2 || ':noel', ?4 FROM accounts WHERE id = ?5 AND ${fresh}`,
    ).bind(w, day, SANTA_KEYS, now, a.id),
    env.DB.prepare(`UPDATE accounts SET ${K} = ${K} + ?3 WHERE id = ?4 AND ${fresh}`).bind(w, day, SANTA_KEYS, a.id),
    env.DB.prepare("UPDATE quest_claims SET credited = 1 WHERE account_id = ? AND day = ? AND quest = 'noel'").bind(w, day),
  ]);
  return json({ ...(await questsBody(env, a)), santa: (res[0]?.meta.changes ?? 0) > 0 });
}

/**
 * İlerleme bildirimi: { day, progress: { görev: sayı } }. Yalnız o günün görevleri, hedefle sınırlı; sunucu her görevin en yüksek
 * değerini tutar (iki cihazdan gelen bildirim birbirini geri götürmez). Tek istekte, birbirini beklemeden.
 */
async function questProgressPut(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ day?: unknown; progress?: unknown }>(req);
  const today = questDay(Date.now());
  if (!b || !questDayOk(b.day, today) || !b.progress || typeof b.progress !== 'object') return fail(400, 'bad_quest');
  const row = await questRow(env, a, b.day);
  const picks = row.picks.split(',');
  const have = questProgress(row.progress);
  const sets: D1PreparedStatement[] = [];
  for (const [id, v] of Object.entries(b.progress as Record<string, unknown>)) {
    if (!picks.includes(id)) continue;
    const n = cleanProgress(id, v);
    if (n === null || n <= (cleanProgress(id, have[id]) ?? 0)) continue;
    sets.push(env.DB.prepare(
      'UPDATE quest_days SET progress = json_set(progress, ?1, MAX(COALESCE(json_extract(progress, ?1), 0), ?2)), updated = ?3 WHERE account_id = ?4 AND day = ?5',
    ).bind(questPath(id), n, Date.now(), wid(a), b.day));
  }
  if (sets.length) await env.DB.batch(sets);
  return questsReply(env, a);
}

/**
 * Biten görevin anahtarı: { day, quest }. Bir görevin anahtarı bir kez verilir (yinelenen istek aynı yanıtı alır, anahtar eklemez).
 * Satır yalnız görev o günün görevleri arasındaysa ve hedefine ulaştıysa yazılır: arada görev değiştirilirse anahtar verilmez.
 */
async function questClaim(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ day?: unknown; quest?: unknown }>(req);
  const now = Date.now();
  const today = questDay(now);
  if (!b || !questDayOk(b.day, today) || typeof b.quest !== 'string') return fail(400, 'bad_quest');
  const q = QUEST_BY_ID[b.quest];
  const row = await questRowOf(env, a, b.day);
  if (!q || !row || !row.picks.split(',').includes(q.id)) return fail(404, 'no_quest');
  if ((cleanProgress(q.id, questProgress(row.progress)[q.id]) ?? 0) < q.target) return fail(409, 'quest_open');
  // credited 0 olan satır yalnız bu işlemde yazılandır: anahtar ve defter satırı ona bağlı. ?1: cüzdanın numarası, hesap satırı ayrı.
  const fresh = 'EXISTS (SELECT 1 FROM quest_claims WHERE account_id = ?1 AND day = ?2 AND quest = ?3 AND credited = 0)';
  const w = wid(a);
  const K = wallet.keys;
  await env.DB.batch([
    env.DB.prepare(
      `INSERT OR IGNORE INTO quest_claims (account_id, day, quest, at) SELECT ?1, ?2, ?3, ?4 FROM quest_days
         WHERE account_id = ?1 AND day = ?2 AND (',' || picks || ',') LIKE ?5 AND COALESCE(json_extract(progress, ?6), 0) >= ?7`,
    ).bind(w, b.day, q.id, now, `%,${q.id},%`, questPath(q.id), q.target),
    env.DB.prepare(
      `INSERT INTO key_ledger (account_id, delta, balance, reason, ref, at) SELECT ?1, ?4, ${K} + ?4, 'quest', ?2 || ':' || ?3, ?5 FROM accounts WHERE id = ?6 AND ${fresh}`,
    ).bind(w, b.day, q.id, QUEST_KEYS, now, a.id),
    env.DB.prepare(`UPDATE accounts SET ${K} = ${K} + ?4 WHERE id = ?5 AND ${fresh}`).bind(w, b.day, q.id, QUEST_KEYS, a.id),
    env.DB.prepare('UPDATE quest_claims SET credited = 1 WHERE account_id = ? AND day = ? AND quest = ?').bind(w, b.day, q.id),
  ]);
  return questsReply(env, a);
}

/**
 * Görev değiştir: { day, quest } (quests.ts rerollPick; 2026-12-14 kullanıcı kararı: günde bir kez, bedava). Yalnız bugünün bitmemiş
 * ve anahtarı alınmamış görevi. Yanıtı kaybolan istek yinelenince aynı yanıtı alır. Satır tek koşullu yazımla değişir: arada görev
 * biterse, anahtarı alınırsa ya da öbür cihaz değiştirirse yazılmaz.
 */
async function questReroll(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ day?: unknown; quest?: unknown }>(req);
  const today = questDay(Date.now());
  if (!b || b.day !== today || typeof b.quest !== 'string') return fail(400, 'bad_quest');
  const q = QUEST_BY_ID[b.quest];
  if (!q) return fail(404, 'no_quest');
  const seed = questSeed(a.name_key, a.created);
  for (let turn = 0; turn < 2; turn++) {
    const row = await questRow(env, a, today);
    if (row.rerolled === q.id) return questsReply(env, a);
    const picks = row.picks.split(',');
    if (!picks.includes(q.id)) return fail(404, 'no_quest');
    if (row.rerolled) return fail(409, 'reroll_used');
    const claimed = await env.DB.prepare('SELECT 1 AS x FROM quest_claims WHERE account_id = ? AND day = ? AND quest = ?').bind(wid(a), today, q.id).first();
    if (claimed || (cleanProgress(q.id, questProgress(row.progress)[q.id]) ?? 0) >= q.target) return fail(409, 'quest_done');
    const prev = await questRowOf(env, a, today - 1);
    const next = rerollPick(seed, today, picks, q.id, prev ? prev.picks.split(',') : dailyPicks(seed, today - 1));
    if (!next) return fail(409, 'reroll_none');
    const done = await env.DB.prepare(
      `UPDATE quest_days SET picks = ?1, rerolled = ?2, updated = ?3 WHERE account_id = ?4 AND day = ?5 AND picks = ?6 AND rerolled IS NULL
         AND COALESCE(json_extract(progress, ?7), 0) < ?8 AND NOT EXISTS (SELECT 1 FROM quest_claims WHERE account_id = ?4 AND day = ?5 AND quest = ?2)`,
    ).bind(picks.map((id) => (id === q.id ? next : id)).join(','), q.id, Date.now(), wid(a), today, row.picks, questPath(q.id), q.target).run();
    if (done.meta.changes) return questsReply(env, a);
  }
  return fail(409, 'reroll_used');
}

// ---------------------------------------------------------------- günlük mağaza ve görünümler (src/net/shop.ts, src/looksSync.ts)

/** Hesabın işlemden sonraki hâli. */
const reload = async (env: Env, a: AccountRow): Promise<AccountRow> =>
  (await env.DB.prepare('SELECT * FROM accounts WHERE id = ?').bind(a.id).first<AccountRow>()) ?? a;

/** Oyuncunun görünümleri ve uçaklara takılı olanlar. */
async function looksReply(env: Env, a: AccountRow): Promise<Response> {
  const rows = (await env.DB.prepare('SELECT plane, look, worn FROM looks WHERE account_id = ? ORDER BY at').bind(wid(a)).all<{ plane: string; look: string; worn: number }>()).results;
  return json({
    rev: revOf(a), owned: rows.map((r) => lookKey(r.plane, r.look)),
    worn: Object.fromEntries(rows.filter((r) => r.worn).map((r) => [r.plane, r.look])),
  });
}

/** Gün dönerken yola çıkmış alım: önceki günün görünümü bu kadar süre daha alınır. */
const SHOP_GRACE_MS = 2 * 60 * 1000;

/**
 * Günlük mağazadan görünüm al: { day, plane, look }. Görünüm o gün bu hesabın dörtlüsünde olmalı (shop.ts dailyOffers; yenilediyse
 * ikinci dörtlü). Hesapta zaten varsa yanıtı kaybolan alımın yinelenmesidir: hesap döner, anahtar gitmez. Görünüm, defter ve bakiye
 * tek işlemde yazılır; satır anahtar düşülene dek `keys IS NULL` durur, iki cihazdan aynı anda gelen istek iki kez ödetmez.
 */
async function shopBuy(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ day?: unknown; plane?: unknown; look?: unknown }>(req);
  if (!b || typeof b.plane !== 'string' || typeof b.look !== 'string' || !isLook(b.plane, b.look)) return fail(400, 'bad_look');
  const { plane, look } = b as { plane: string; look: string };
  const w = wid(a);
  const owned = (): Promise<unknown> => env.DB.prepare('SELECT 1 AS x FROM looks WHERE account_id = ? AND plane = ? AND look = ?').bind(w, plane, look).first();
  if (await owned()) return json({ account: publicAccount(a) });
  const now = Date.now();
  const today = shopDay(now);
  const day = b.day === today || (b.day === today - 1 && now < shopDayEnd(today - 1) + SHOP_GRACE_MS) ? (b.day as number) : null;
  const offer = day === null ? null : dailyOffers(day, rollOf(a) === day ? 1 : 0).find((o) => o.spec === plane && o.skin === look);
  if (!offer) return fail(409, 'offer_gone', { account: publicAccount(a) });
  const cost = KEY_COST[offer.rarity];
  const short = (r: AccountRow): Response => fail(402, 'not_enough_keys', { need: cost, have: Math.max(0, keysOf(r)), account: publicAccount(r) });
  if (keysOf(a) < cost) return short(a);
  // ?1 hesap satırı, ?2 uçak, ?3 görünüm, ?4 bedel; cüzdanın numarası (erken erişimde eksi) `open`ın verilen sırasında
  const { keys: K, rev: R } = wallet;
  const open = (n: number): string => `EXISTS (SELECT 1 FROM looks WHERE account_id = ?${n} AND plane = ?2 AND look = ?3 AND keys IS NULL)`;
  const done = await env.DB.batch([
    env.DB.prepare(`INSERT OR IGNORE INTO looks (account_id, plane, look, worn, at) SELECT ?6, ?2, ?3, 0, ?5 FROM accounts WHERE id = ?1 AND ${K} >= ?4`).bind(a.id, plane, look, cost, now, w),
    env.DB.prepare(`INSERT INTO key_ledger (account_id, delta, balance, reason, ref, at) SELECT ?6, -?4, ${K} - ?4, 'look', ?2 || ':' || ?3, ?5 FROM accounts WHERE id = ?1 AND ${open(6)}`)
      .bind(a.id, plane, look, cost, now, w),
    env.DB.prepare(`UPDATE accounts SET ${K} = ${K} - ?4, ${R} = ${R} + 1 WHERE id = ?1 AND ${open(5)}`).bind(a.id, plane, look, cost, w),
    env.DB.prepare('UPDATE looks SET keys = ? WHERE account_id = ? AND plane = ? AND look = ? AND keys IS NULL').bind(cost, w, plane, look),
  ]);
  const fresh = await reload(env, a);
  // Satır yazılmadıysa aynı anda gelen öteki istek ya aynı görünümü aldı ya da anahtarı harcadı
  if (!done[0].meta.changes && !(await owned())) return short(fresh);
  return json({ account: publicAccount(fresh) });
}

/** Günün bedava yenilemesi: { day }. Günde bir (yinelenen istek aynı yanıtı alır); hesabın dörtlüsü o gün ikincisi olur. */
async function shopRoll(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ day?: unknown }>(req);
  const day = shopDay(Date.now());
  if (b?.day !== day) return fail(409, 'offer_gone', { account: publicAccount(a) });
  const R = wallet.roll;
  await env.DB.prepare(`UPDATE accounts SET ${R} = ?1 WHERE id = ?2 AND ${R} < ?1`).bind(day, a.id).run();
  return json({ account: publicAccount(await reload(env, a)) });
}

/** Görünüm tak ya da çıkar: `set` uçak → görünüm (boş: çıkar). Sahip olunmayan görünüm takılmaz. Güncel listenin tamamı döner. */
async function wearLooks(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ set?: Record<string, unknown> }>(req);
  const set = Object.entries(b?.set && typeof b.set === 'object' ? b.set : {});
  if (!set.length || set.length > 300 || set.some(([p, l]) => p.length > 40 || typeof l !== 'string' || l.length > 40)) return fail(400, 'bad_look');
  await env.DB.batch([
    env.DB.prepare(
      `UPDATE looks SET worn = COALESCE(look = (SELECT value FROM json_each(?2) WHERE key = looks.plane), 0)
       WHERE account_id = ?1 AND plane IN (SELECT key FROM json_each(?2))`,
    ).bind(wid(a), JSON.stringify(Object.fromEntries(set))),
    env.DB.prepare(`UPDATE accounts SET ${wallet.rev} = ${wallet.rev} + 1 WHERE id = ?`).bind(a.id),
  ]);
  return looksReply(env, await reload(env, a));
}

/** Aboneliği yönet: Polar'ın müşteri sayfası (iptal, iptali geri alma, kart, faturalar); kısa ömürlü oturum adresi. */
async function supportPortal(env: Env, a: AccountRow): Promise<Response> {
  if (!env.POLAR_TOKEN) return fail(503, 'support_off');
  const row = await env.DB.prepare('SELECT customer_id FROM support_subs WHERE account_id = ? AND customer_id IS NOT NULL ORDER BY started DESC LIMIT 1')
    .bind(a.id).first<{ customer_id: string }>();
  if (!row) return fail(404, 'no_sub');
  if (await limited(env, [{ key: `sp:hesap:${a.id}`, ...LIMIT_SUPPORT }], Date.now())) return fail(429, 'support_limit');
  const site = (env.SITE_URL ?? 'https://warsimbox.com').replace(/\/$/, '');
  const r = await polar(env, 'POST', '/customer-sessions/', { customer_id: row.customer_id, return_url: `${site}/` });
  const url = r.out?.customer_portal_url;
  if (r.status < 200 || r.status >= 300 || typeof url !== 'string') {
    console.error('polar portal', r.status, JSON.stringify(r.out).slice(0, 300));
    return fail(502, 'support_failed');
  }
  return json({ url });
}

/**
 * Aboneliği iptal (2026-12-02 kullanıcı kararı): son ödeme REFUND_DAYS gün içindeyse VE o ödemeden beri REFUND_PLAY_SEC'ten
 * az oynandıysa ödeme iade edilir ve abonelik hemen biter; değilse iade yok, abonelik dönem sonunda biter (yenilenmez).
 * confirm olmadan yalnız ne olacağını söyler (oyuncuya onaydan önce gösterilir). Oynama süresi stats'tan (play_sec; ödeme
 * bildirimindeki değer play_sec_at).
 */
async function supportCancel(req: Request, env: Env, a: AccountRow): Promise<Response> {
  if (!env.POLAR_TOKEN) return fail(503, 'support_off');
  const b = await body<{ confirm?: boolean }>(req);
  const now = Date.now();
  const cur = await currentSub(env, a.id);
  if (!cur || cur.ended !== null || cur.refunded || cur.until <= now || !(SUB_LIVE.includes(cur.status) || cur.status === SUB_LATE)) return fail(404, 'no_sub');
  const order = await env.DB.prepare(
    "SELECT id, net_cents, refunded_cents, created, play_sec_at FROM support_orders WHERE sub_id = ? AND status IN ('paid', 'partially_refunded') ORDER BY created DESC LIMIT 1",
  ).bind(cur.id).first<{ id: string; net_cents: number; refunded_cents: number; created: number; play_sec_at: number | null }>();
  const stats = await env.DB.prepare("SELECT play_sec FROM stats WHERE account_id = ? AND period = 'all'").bind(a.id).first<{ play_sec: number }>();
  const played = order ? Math.max(0, (stats?.play_sec ?? 0) - (order.play_sec_at ?? 0)) : 0;
  const late = !order || now - order.created >= REFUND_DAYS * DAY_MS;
  const long = played >= REFUND_PLAY_SEC;
  // Ödemesiz dönem (%100 indirim): iade edilecek tutar yok
  const free = !!order && order.net_cents - order.refunded_cents <= 0;
  const refund = !!order && !free && !late && !long;
  const info = {
    refund, amount: order ? order.net_cents - order.refunded_cents : 0, paidAt: order?.created ?? null, playedMin: Math.floor(played / 60),
    why: refund ? null : !order ? 'no_order' : free ? 'free' : late ? 'days' : 'play', level: cur.level,
    // İadesiz iptalde seviyenin süreceği son an (ödemesi gecikmişte payıyla)
    until: SUB_LIVE.includes(cur.status) && cur.period_end ? cur.period_end : cur.until, canceled: !!cur.cancel_at_end,
  };
  if (!b?.confirm) return json(info);
  if (!refund && cur.cancel_at_end) return json({ ...info, done: true });
  if (await limited(env, [{ key: `sp:hesap:${a.id}`, ...LIMIT_SUPPORT }], now)) return fail(429, 'support_limit');
  if (refund && order) {
    // İade tutarı vergisiz (Polar vergiyi orantılı kendisi iade eder): siparişin güncel hâlinden
    const o = await polar(env, 'GET', `/orders/${encodeURIComponent(order.id)}`);
    const left = cents(o.out?.net_amount) - cents(o.out?.refunded_amount);
    if (o.status !== 200 || left <= 0) {
      console.error('polar order', order.id, o.status, JSON.stringify(o.out).slice(0, 300));
      if (o.status !== 200) return fail(502, 'support_failed');
    } else {
      const r = await polar(env, 'POST', '/refunds/', { order_id: order.id, reason: 'customer_request', amount: left, comment: 'Oyun içi iptal: iade koşulları uygun' });
      // 403 RefundedAlready: zaten iade edilmiş
      if (r.status !== 201 && r.status !== 200 && r.status !== 403) {
        console.error('polar refund', order.id, r.status, JSON.stringify(r.out).slice(0, 300));
        return fail(502, 'support_failed');
      }
    }
    await env.DB.batch([
      env.DB.prepare("UPDATE support_orders SET refunded_cents = net_cents, status = 'refunded', updated = ? WHERE id = ?").bind(now, order.id),
      env.DB.prepare('UPDATE support_subs SET refunded = 1, until = MIN(until, ?1), ended = COALESCE(ended, ?1), updated = ?1 WHERE id = ?2').bind(now, cur.id),
    ]);
    await revokeSub(env, cur.id);
  } else {
    const r = await polar(env, 'PATCH', `/subscriptions/${encodeURIComponent(cur.id)}`, { cancel_at_period_end: true });
    // 403 AlreadyCanceledSubscription: zaten iptal edilmiş
    if (r.status !== 200 && r.status !== 403) {
      console.error('polar cancel', cur.id, r.status, JSON.stringify(r.out).slice(0, 300));
      return fail(502, 'support_failed');
    }
    // Etkin abonelikte pay kalkar (yenilenmeyecek); ödemesi gecikmiş abonelik payıyla biter
    await env.DB.prepare('UPDATE support_subs SET cancel_at_end = 1, until = ?, updated = ? WHERE id = ?').bind(info.until, now, cur.id).run();
  }
  await recomputeSupport(env, a.id);
  return json({ ...info, done: true });
}

/**
 * Standard Webhooks imzası: "v1,<base64>" = HMAC-SHA256(anahtar, "<id>.<zaman>.<gövde>"). Anahtar "whsec_" sonrasının
 * base64 çözümü; 8 Eylül 2026'dan önceki Polar sırlarında sırrın kendisi (ikisi de denenir).
 */
async function webhookSigned(secret: string, h: Headers, raw: string): Promise<boolean> {
  const id = h.get('webhook-id');
  const ts = h.get('webhook-timestamp');
  const sig = h.get('webhook-signature');
  if (!id || !ts || !sig) return false;
  const t = Number(ts);
  if (!Number.isFinite(t) || Math.abs(Date.now() / 1000 - t) > WEBHOOK_TOLERANCE_S) return false;
  const given = sig.split(' ').map((p) => p.split(',')).filter((p) => p[0] === 'v1' && p[1]).map((p) => p[1]);
  if (!given.length) return false;
  const keys: Uint8Array[] = [];
  try {
    keys.push(b64ToBytes(secret.replace(/^whsec_/, '')));
  } catch {
    /* base64 değil: eski biçim */
  }
  keys.push(enc.encode(secret));
  const content = enc.encode(`${id}.${ts}.${raw}`);
  for (const k of keys) {
    const key = await crypto.subtle.importKey('raw', k, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
    const mac = bytesToB64(new Uint8Array(await crypto.subtle.sign('HMAC', key, content)));
    if (given.some((g) => same(g, mac))) return true;
  }
  return false;
}

interface PolarOrder {
  id?: unknown;
  status?: unknown;
  subtotal_amount?: unknown;
  discount_amount?: unknown;
  net_amount?: unknown;
  total_amount?: unknown;
  refunded_amount?: unknown;
  refunded_tax_amount?: unknown;
  currency?: unknown;
  product_id?: unknown;
  subscription_id?: unknown;
  metadata?: Record<string, unknown> | null;
}

interface PolarSub {
  id?: unknown;
  status?: unknown;
  product_id?: unknown;
  customer_id?: unknown;
  current_period_end?: unknown;
  cancel_at_period_end?: unknown;
  started_at?: unknown;
  created_at?: unknown;
  modified_at?: unknown;
  ended_at?: unknown;
  metadata?: Record<string, unknown> | null;
}

const cents = (v: unknown): number => (typeof v === 'number' && Number.isFinite(v) ? Math.max(0, Math.round(v)) : 0);
/** ISO zamanı → ms (yoksa null). */
function isoMs(v: unknown): number | null {
  if (typeof v !== 'string') return null;
  const t = Date.parse(v);
  return Number.isFinite(t) ? t : null;
}

/** Bildirimdeki hesap kimliği (metadata.account) geçerli ve hesap duruyorsa onu döndürür. */
async function liveAccount(env: Env, v: unknown): Promise<number> {
  const id = Number(v);
  if (!Number.isInteger(id) || id <= 0) return 0;
  return (await env.DB.prepare('SELECT 1 FROM accounts WHERE id = ?').bind(id).first()) ? id : 0;
}

/**
 * Polar'ın bildirimi (Standard Webhooks imzalı): abonelik (subscription.*) ya da sipariş (order.paid, order.refunded,
 * order.updated). Başka ürünün, hesabı silinmiş ya da kimliksiz olanı yok sayılır.
 */
async function supportWebhook(req: Request, env: Env): Promise<Response> {
  if (!env.POLAR_WEBHOOK_SECRET) return fail(503, 'support_off');
  const raw = await req.text();
  if (!(await webhookSigned(env.POLAR_WEBHOOK_SECRET, req.headers, raw))) return fail(403, 'bad_signature');
  let ev: { type?: unknown; data?: unknown };
  try {
    ev = JSON.parse(raw) as typeof ev;
  } catch {
    return fail(400, 'bad_body');
  }
  const type = String(ev.type);
  if (type.startsWith('subscription.') && ev.data && typeof ev.data === 'object') return json(await subscriptionEvent(env, ev.data as PolarSub));
  if (['order.paid', 'order.refunded', 'order.updated'].includes(type) && ev.data && typeof ev.data === 'object') return json(await orderEvent(env, ev.data as PolarOrder));
  return json({ ok: true, skip: 'type' });
}

/**
 * Abonelik bildirimi (2026-12-02): satır yazılır (Polar'daki değişiklik zamanı eskiyse yok sayılır: bildirimler sırasız gelebilir),
 * seviyenin geçerli olduğu son an hesaplanır, hesabın sütunları yenilenir. Etkin abonelik geldiyse hesabın öteki abonelikleri biter.
 * Geçerlilik: etkin abonelik dönem sonuna kadar (yenilenecekse yenileme bildirimi gecikirse diye SUB_GRACE_MS fazla), ödemesi
 * gecikmiş abonelik dönem sonundan SUB_PAST_DUE_MS sonrasına kadar, biten abonelik bittiği ana kadar.
 */
async function subscriptionEvent(env: Env, s: PolarSub): Promise<Record<string, unknown>> {
  if (typeof s.id !== 'string') return { ok: true, skip: 'sub' };
  const level = levelOfProduct(env, s.product_id);
  if (!level) return { ok: true, skip: 'product' };
  const old = await env.DB.prepare('SELECT * FROM support_subs WHERE id = ?').bind(s.id).first<SubRow>();
  const accountId = (await liveAccount(env, s.metadata?.account)) || (old ? await liveAccount(env, old.account_id) : 0);
  if (!accountId) return { ok: true, skip: 'account' };
  const now = Date.now();
  const modified = isoMs(s.modified_at) ?? isoMs(s.created_at) ?? now;
  if (old && old.modified > modified) return { ok: true, skip: 'stale' };
  const status = String(s.status ?? '');
  const periodEnd = isoMs(s.current_period_end);
  const cancelAtEnd = s.cancel_at_period_end === true;
  const ended = isoMs(s.ended_at) ?? old?.ended ?? null;
  const started = isoMs(s.started_at) ?? old?.started ?? isoMs(s.created_at) ?? now;
  let until = 0;
  if (ended !== null) until = ended;
  else if (SUB_LIVE.includes(status) && periodEnd) until = periodEnd + (cancelAtEnd ? 0 : SUB_GRACE_MS);
  else if (status === SUB_LATE && periodEnd) until = periodEnd + SUB_PAST_DUE_MS;
  // İade edilen abonelik iade anında bitti
  if (old?.refunded) until = Math.min(until, old.until);
  const activated = old?.activated || SUB_LIVE.includes(status) || status === SUB_LATE ? 1 : 0;
  const customer = typeof s.customer_id === 'string' ? s.customer_id : old?.customer_id ?? null;
  await env.DB.prepare(
    `INSERT INTO support_subs (id, account_id, level, status, period_end, cancel_at_end, started, ended, until, activated, refunded, customer_id, modified, updated)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
     ON CONFLICT (id) DO UPDATE SET level = excluded.level, status = excluded.status, period_end = excluded.period_end,
       cancel_at_end = excluded.cancel_at_end, started = excluded.started, ended = excluded.ended, until = excluded.until,
       activated = MAX(activated, excluded.activated), customer_id = excluded.customer_id, modified = excluded.modified, updated = excluded.updated`,
  ).bind(s.id, accountId, level, status, periodEnd, cancelAtEnd ? 1 : 0, started, ended, until, activated, customer, modified, now).run();
  await recomputeSupport(env, accountId);
  if (SUB_LIVE.includes(status) && ended === null) await revokeOlder(env, accountId);
  return { ok: true };
}

/**
 * Polar'daki indirim kodunun payı (sent; 2026-12-31): seviye indirimli alışta da tam fiyatla sayılır. Eskiden yalnız ödenen
 * sayılıyordu: %100 indirimle alan oyuncunun siparişi geldi ama seviyesi 0 kaldı. Ara toplam ve indirim vergisiz ya da vergili
 * gelebilir, pay ödenenle orantılanır; bedava siparişte ödenen olmadığı için ara toplamdan. Yuvarlama ya da vergi yüzünden seviye
 * birkaç sentle kaçmasın: sonuç oturumun tam fiyatına (metadata.full; eski oturumda seviyenin fiyatı) yakınsa ona oturur.
 * credit: aynı siparişte test pilotu indiriminin payı.
 */
function discountShare(o: PolarOrder, paid: number, credit: number): number {
  const sub = cents(o.subtotal_amount);
  const off = Math.min(cents(o.discount_amount), sub);
  if (!off) return 0;
  const full = cents(Number(o.metadata?.full)) || (LEVEL_PRICES[Number(o.metadata?.level) - 1] ?? 0);
  if (!paid) return full > sub && full <= sub * 1.3 ? full : sub;
  const share = sub > off ? Math.round((paid * off) / (sub - off)) : 0;
  return Math.abs(paid + credit + share - full) <= full * 0.02 ? full - paid - credit : share;
}

/**
 * Sipariş bildirimi: sipariş yazılır (aynı bildirim yeniden gelirse üstüne), iade edilen kısım hiç azalmaz (bildirimler sırasız
 * gelebilir). Tek seferlik siparişler kalıcı seviyeyi verir (toplam iadeler düşülerek yeniden hesaplanır; abonelikten önce
 * olanlar ayrıca kurucu destekçi rozetini);
 * aylık ödemeler yalnız kayıt içindir (iade kuralı için ödeme anındaki oynama süresi). Aylık ödemesi tam iade edilen abonelik
 * o an biter ve Polar'da da sona erdirilir.
 */
async function orderEvent(env: Env, o: PolarOrder): Promise<Record<string, unknown>> {
  if (typeof o.id !== 'string') return { ok: true, skip: 'order' };
  const oneTime = !!env.POLAR_PRODUCT_ID && o.product_id === env.POLAR_PRODUCT_ID;
  const monthly = !!levelOfProduct(env, o.product_id);
  if (!oneTime && !monthly) return { ok: true, skip: 'product' };
  const status = String(o.status ?? '');
  if (!PAID_STATES.includes(status)) return { ok: true, skip: 'status' };
  const subId = monthly && typeof o.subscription_id === 'string' ? o.subscription_id : null;
  let accountId = await liveAccount(env, o.metadata?.account);
  if (!accountId && subId) {
    const row = await env.DB.prepare('SELECT account_id FROM support_subs WHERE id = ?').bind(subId).first<{ account_id: number }>();
    accountId = row ? await liveAccount(env, row.account_id) : 0;
  }
  if (!accountId) return { ok: true, skip: 'account' };
  const currency = String(o.currency ?? '').toLowerCase();
  if (currency !== 'usd' && currency !== 'eur') console.error('polar order currency', o.id, currency);
  // Tutar oyuncunun ödediğinden (vergi dahil): Türkiye'de KDV fiyatın içinde, vergi öncesi tutar (net_amount) 1 $'lık ödemede
  // 0,83 $ kalıyordu. İade de vergisiyle birlikte düşülür. (Sütun adı net_cents eski.)
  const paid = o.total_amount !== undefined ? cents(o.total_amount) : cents(o.net_amount);
  const refunded = cents(o.refunded_amount) + (o.total_amount !== undefined ? cents(o.refunded_tax_amount) : 0);
  // İndirimin payı: seviye tam fiyatla sayılsın diye toplama eklenir. Test pilotu indiriminde ödeme oturumunun metadata'sından (Polar
  // siparişe kopyalar; ödenenin yarısından büyük olamaz: %20 indirimde payı ödenenin dörtte biri), indirim kodunda siparişin kendisinden
  const pilot = Math.min(cents(Number(o.metadata?.credit)), Math.round(paid / 2));
  const credit = pilot + discountShare(o, paid, pilot);
  const now = Date.now();
  await env.DB.batch([
    env.DB.prepare(
      // play_sec_at: ilk bildirimdeki toplam oynama süresi (iade kuralı: ödemeden sonra 2,5 saat ve üstü oynandıysa iade yok);
      // sonraki bildirimler değiştirmez. Bedava siparişin payı da ilk yazıldığı gibi kalır (elle verilen seviye bozulmasın)
      `INSERT INTO support_orders (id, account_id, net_cents, refunded_cents, currency, status, created, updated, play_sec_at, sub_id, credit_cents)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, COALESCE((SELECT play_sec FROM stats WHERE account_id = ?2 AND period = 'all'), 0), ?, ?)
       ON CONFLICT (id) DO UPDATE SET net_cents = excluded.net_cents, refunded_cents = MAX(refunded_cents, excluded.refunded_cents),
         status = excluded.status, updated = excluded.updated,
         credit_cents = CASE WHEN net_cents = 0 AND credit_cents > 0 THEN credit_cents ELSE excluded.credit_cents END`,
    ).bind(o.id, accountId, paid, refunded, currency, status, now, now, subId, credit),
    // Kalıcı seviye yalnız tek seferlik siparişlerden: toplam tutar (dolar ve avro bire bir, shared.ts supportCurrency) ve sayılan
    // ödeme sayısı (iadesi tam yapılmamış ödemeler). İndirim payı ödemenin iade edilmeyen oranında sayılır; bedava siparişte (%100
    // indirim) tamamı
    env.DB.prepare(
      `UPDATE accounts SET
         support_cents = (SELECT COALESCE(SUM(MAX(0, net_cents - refunded_cents)
             + CASE WHEN net_cents > 0 THEN credit_cents * MAX(0, net_cents - refunded_cents) / net_cents WHEN status = 'refunded' THEN 0 ELSE credit_cents END), 0)
           FROM support_orders
           WHERE account_id = ?1 AND sub_id IS NULL AND currency IN ('usd', 'eur') AND status IN ('paid', 'partially_refunded', 'refunded')),
         support_count = (SELECT COUNT(*) FROM support_orders
           WHERE account_id = ?1 AND sub_id IS NULL AND currency IN ('usd', 'eur') AND status IN ('paid', 'partially_refunded')
             AND (net_cents > refunded_cents OR net_cents = 0 AND credit_cents > 0))
       WHERE id = ?1`,
    ).bind(accountId),
  ]);
  // Kurucu destekçi (rozet): yalnız abonelikten önceki (FOUNDER_UNTIL) tek seferlik ödemelerden; kalıcı seviye ise bütün tek
  // seferlik ödemelerin toplamından (support_cents). Eşikler tek yerde (shared.ts supportTier)
  const early = await env.DB.prepare(
    `SELECT COALESCE(SUM(MAX(0, net_cents - refunded_cents)), 0) AS c FROM support_orders
     WHERE account_id = ? AND sub_id IS NULL AND currency = 'usd' AND created < ? AND status IN ('paid', 'partially_refunded', 'refunded')`,
  ).bind(accountId, FOUNDER_UNTIL).first<{ c: number }>();
  await env.DB.prepare('UPDATE accounts SET support_tier = ? WHERE id = ?').bind(supportTier(early?.c ?? 0), accountId).run();
  if (subId && paid > 0 && refunded >= paid) {
    await env.DB.prepare('UPDATE support_subs SET refunded = 1, until = MIN(until, ?1), ended = COALESCE(ended, ?1), updated = ?1 WHERE id = ?2').bind(now, subId).run();
    await revokeSub(env, subId);
  }
  await recomputeSupport(env, accountId);
  return { ok: true };
}

// ---------------------------------------------------------------- Zümrüt Kaplumbağa

/** İsteğin geldiği ülke (iki harf, Cloudflare'den); bilinmiyorsa boş. Paketlerin fiyatı ve vergisi buna göre (shared.ts). */
const countryOf = (req: Request, env: Env): string =>
  String(env.DEV_COUNTRY ?? (req.cf as { country?: unknown } | undefined)?.country ?? '').toUpperCase();

/** Kaplumbağa satışının durumu (oturum istemez): açık mı, deneme ödemesi mi, fiyatlar ve vergi nasıl. */
function turtleSales(req: Request, env: Env): Response {
  const country = countryOf(req, env);
  const m = turtleMarket(country);
  return json({ ready: xsollaReady(env), test: xsollaSandbox(env), currency: m.currency, prices: m.cents, tax: turtleTax(country) });
}

/** Kaplumbağa paketi: Xsolla'da ödeme oturumu açar, sayfanın adresi döner. Bakiyeyi ödeme bildirimi artırır (turtlesPaid). */
async function turtleBuy(req: Request, env: Env, a: AccountRow): Promise<Response> {
  if (!xsollaReady(env)) return fail(503, 'turtles_off');
  const b = await body<{ pack?: string; lang?: string }>(req);
  const pack = TURTLE_PACKS.find((p) => p.id === b?.pack);
  if (!pack) return fail(400, 'bad_pack');
  if (await limited(env, [{ key: `kp:hesap:${a.id}`, ...LIMIT_SUPPORT }], Date.now())) return fail(429, 'support_limit');
  const url = await payPage(env, {
    account: a.id, pack: pack.id, country: countryOf(req, env), en: langCode(b?.lang) === 'en',
    site: (env.SITE_URL ?? 'https://warsimbox.com').replace(/\/$/, ''),
  });
  return url ? json({ url }) : fail(502, 'turtles_failed');
}

/**
 * Kaplumbağa harca: { item, n, balance }. Hangar anahtarı (n adet) ya da kiralık kayıt yeri (süren kiralamanın sonuna eklenir).
 * İstemci ekranında gördüğü bakiyeyi yollar; hesaptaki ondan farklıysa hiçbir şey alınmaz: yanıtı kaybolan bir alım ikinci dokunuşta
 * iki kez sayılmaz.
 */
async function turtleSpend(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ item?: string; n?: number; balance?: number }>(req);
  if (!b || !isTurtleItem(b.item)) return fail(400, 'bad_item');
  const item = TURTLE_ITEMS[b.item];
  const n = item.keys ? b.n ?? 1 : 1;
  if (!Number.isInteger(n) || n < 1 || n > KEY_BUY_MAX) return fail(400, 'bad_item');
  const cost = item.turtles * n;
  const keys = item.keys * n;
  const have = a.turtles ?? 0;
  if (b.balance !== have) return fail(409, 'balance_stale', { account: publicAccount(a) });
  if (have < cost) return fail(402, 'not_enough_turtles', { need: cost, have });
  const now = Date.now();
  const until = item.days ? rentExtend(a.slot_rent_until, item.days, now) : null;
  const done = await env.DB.batch([
    env.DB.prepare('INSERT INTO turtle_ledger (account_id, delta, balance, reason, ref, at) SELECT id, ?1, turtles + ?1, ?2, ?3, ?4 FROM accounts WHERE id = ?5 AND turtles = ?6')
      .bind(-cost, `item:${b.item}${n > 1 ? `x${n}` : ''}`, until === null ? null : String(until), now, a.id, have),
    env.DB.prepare("INSERT INTO key_ledger (account_id, delta, balance, reason, ref, at) SELECT id, ?1, keys + ?1, 'turtles', ?2, ?3 FROM accounts WHERE id = ?4 AND turtles = ?5 AND ?1 > 0")
      .bind(keys, String(cost), now, a.id, have),
    env.DB.prepare(
      `UPDATE accounts SET turtles = turtles - ?1, keys = keys + ?2, slot_rent_until = COALESCE(?3, slot_rent_until),
         slot_rent_ever = MAX(slot_rent_ever, ?4) WHERE id = ?5 AND turtles = ?6`,
    ).bind(cost, keys, until, item.days ? 1 : 0, a.id, have),
  ]);
  const fresh = await reload(env, a);
  if (!done[2].meta.changes) return fail(409, 'balance_stale', { account: publicAccount(fresh) });
  return json({ account: publicAccount(fresh) });
}

/**
 * Xsolla'nın bildirimi (imzalı). user_validation: ödeme sırasında "bu oyuncu var mı". order_paid: kaplumbağalar eklenir.
 * order_canceled ve refund: geri alınır. partial_refund: yalnız siparişe not (çoğu vergi iadesi; gerekirse yönetici düşer).
 * Ötekiler yalnız onaylanır. 400 yanıtı yeniden denenmez; beklenmeyen hata 500 döner, Xsolla 12 saat boyunca yeniden yollar.
 */
async function xsollaWebhook(req: Request, env: Env): Promise<Response> {
  if (!env.XSOLLA_WEBHOOK_SECRET || !env.XSOLLA_PROJECT_ID) return fail(503, 'turtles_off');
  const raw = await req.text();
  const sign = /^Signature ([0-9a-f]{40})$/i.exec(req.headers.get('authorization') ?? '')?.[1].toLowerCase() ?? '';
  if (!same(sign, await xsollaSignature(env.XSOLLA_WEBHOOK_SECRET, raw))) return xsollaNo('INVALID_SIGNATURE', 'Invalid signature');
  let ev: XsollaEvent | null = null;
  try {
    ev = JSON.parse(raw) as XsollaEvent | null;
  } catch {
    /* aşağıda reddedilir */
  }
  if (!ev || typeof ev !== 'object') return xsollaNo('INVALID_PARAMETER', 'Invalid body');
  const project = ev.settings?.project_id ?? ev.billing?.settings?.project_id;
  if (project !== undefined && String(project) !== env.XSOLLA_PROJECT_ID) return xsollaNo('INVALID_PARAMETER', 'Unknown project');
  const type = ev.notification_type;
  if (type === 'user_validation') return (await liveAccount(env, ev.user?.id)) ? xsollaOk() : xsollaNo('INVALID_USER', 'Invalid user');
  if (type === 'order_paid' || type === 'order_canceled') {
    const o = readOrder(ev);
    if (!o) return xsollaNo('INVALID_PARAMETER', 'No order id');
    return type === 'order_paid' ? turtlesPaid(env, o) : turtlesBack(env, o);
  }
  if (type === 'refund' || type === 'partial_refund') {
    const tx = String(ev.transaction?.id ?? '');
    const row = await env.DB.prepare('SELECT id FROM turtle_orders WHERE transaction_id = ?').bind(tx).first<{ id: string }>();
    if (!row) console.error('xsolla iade: sipariş yok', type, tx);
    else if (type === 'refund') await takeBack(env, row.id, String(ev.refund_details?.reason ?? '').slice(0, 200) || null);
    else {
      const sum = ev.purchase?.total;
      await env.DB.prepare('UPDATE turtle_orders SET note = ?, updated = ? WHERE id = ?').bind(`kısmi iade ${sum?.amount ?? '?'} ${sum?.currency ?? ''}`.slice(0, 200), Date.now(), row.id).run();
    }
  }
  return xsollaOk();
}

/** Ödenen sipariş: kaplumbağalar bir kez eklenir (sipariş satırı varsa hiçbir şey değişmez). */
async function turtlesPaid(env: Env, o: XsollaOrder): Promise<Response> {
  if (o.sandbox && !xsollaSandbox(env)) {
    console.error('xsolla: deneme siparişi sayılmadı', o.id);
    return xsollaOk();
  }
  if (!o.turtles) {
    console.error('xsolla: siparişte tanınan paket yok', o.id);
    return xsollaNo('INVALID_PARAMETER', 'Unknown items');
  }
  const account = await liveAccount(env, o.user);
  if (!account) {
    console.error('xsolla: siparişin hesabı yok', o.id);
    return xsollaNo('INVALID_USER', 'Invalid user');
  }
  const now = Date.now();
  await env.DB.batch([
    env.DB.prepare(
      `INSERT INTO turtle_ledger (account_id, delta, balance, reason, ref, at) SELECT id, ?1, turtles + ?1, ?2, ?3, ?4 FROM accounts
       WHERE id = ?5 AND NOT EXISTS (SELECT 1 FROM turtle_orders WHERE id = ?3)`,
    ).bind(o.turtles, `pack:${o.pack}`, o.id, now, account),
    env.DB.prepare('UPDATE accounts SET turtles = turtles + ?1 WHERE id = ?2 AND NOT EXISTS (SELECT 1 FROM turtle_orders WHERE id = ?3)').bind(o.turtles, account, o.id),
    orderRow(env, o, account, o.turtles, 'paid', now),
  ]);
  return xsollaOk();
}

const orderRow = (env: Env, o: XsollaOrder, account: number, turtles: number, status: 'paid' | 'canceled', now: number): D1PreparedStatement =>
  env.DB.prepare(
    `INSERT INTO turtle_orders (id, account_id, pack, turtles, amount, currency, country, transaction_id, status, note, created, updated)
     VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11, ?11) ON CONFLICT (id) DO NOTHING`,
  ).bind(o.id, account, o.pack, turtles, o.amount, o.currency, o.country, o.transaction, status, status === 'paid' ? null : o.reason, now);

/** İptal edilen sipariş. Ödeme bildirimi henüz gelmediyse iptal satırı yazılır: sonradan gelen ödeme kaplumbağa eklemez. */
async function turtlesBack(env: Env, o: XsollaOrder): Promise<Response> {
  const account = await liveAccount(env, o.user);
  if (account && (!o.sandbox || xsollaSandbox(env))) await orderRow(env, o, account, 0, 'canceled', Date.now()).run();
  await takeBack(env, o.id, o.reason);
  return xsollaOk();
}

/** Siparişin kaplumbağaları bir kez geri alınır. Harcanmışsa bakiye eksiye düşer; alınan anahtar ve kiralık yer durur. */
async function takeBack(env: Env, id: string, reason: string | null): Promise<void> {
  const now = Date.now();
  await env.DB.batch([
    env.DB.prepare(
      `INSERT INTO turtle_ledger (account_id, delta, balance, reason, ref, at)
       SELECT a.id, -o.turtles, a.turtles - o.turtles, 'refund:' || o.pack, o.id, ?2 FROM turtle_orders o JOIN accounts a ON a.id = o.account_id
       WHERE o.id = ?1 AND o.status = 'paid'`,
    ).bind(id, now),
    env.DB.prepare(
      `UPDATE accounts SET turtles = turtles - (SELECT turtles FROM turtle_orders WHERE id = ?1)
       WHERE id = (SELECT account_id FROM turtle_orders WHERE id = ?1 AND status = 'paid')`,
    ).bind(id),
    env.DB.prepare("UPDATE turtle_orders SET status = 'canceled', note = COALESCE(?2, note), updated = ?3 WHERE id = ?1 AND status = 'paid'").bind(id, reason, now),
  ]);
}

// ---------------------------------------------------------------- yönetici

/**
 * Test pilotları (2026-12-09; tools/admin.mjs): GET liste (Play Console'daki testçi listesiyle karşılaştırmak için e-postayla),
 * POST ?name= elle işaretler (indirimi oyuncunun bir sonraki girişinde başlar), DELETE ?name= işareti kaldırır (rozet ve indirim
 * gider; ödenmiş siparişin indirim payı kalır).
 */
async function adminTester(req: Request, env: Env, url: URL): Promise<Response> {
  if (!env.ADMIN_KEY || !same(req.headers.get('x-admin-key') ?? '', env.ADMIN_KEY)) return fail(403, 'forbidden');
  const iso = (t: number | null) => (t ? new Date(t).toISOString() : null);
  if (req.method === 'GET') {
    const { results } = await env.DB.prepare('SELECT name, email, tester_at, tester_how, tester_from FROM accounts WHERE tester_at > 0 ORDER BY tester_at')
      .all<{ name: string; email: string | null; tester_at: number; tester_how: string | null; tester_from: number | null }>();
    return json({
      autoUntil: iso(PLAY_TEST_UNTIL),
      testers: results.map((r) => ({ name: r.name, email: r.email, how: r.tester_how, at: iso(r.tester_at), from: iso(r.tester_from), until: iso(testerEnds(r.tester_from)) })),
    });
  }
  const a = await env.DB.prepare('SELECT * FROM accounts WHERE name_key = ?').bind(nameKey(url.searchParams.get('name') ?? '')).first<AccountRow>();
  if (!a) return fail(404, 'no_account');
  if (req.method === 'POST') {
    if (!a.tester_at) await env.DB.prepare("UPDATE accounts SET tester_at = ?, tester_how = 'admin' WHERE id = ?").bind(Date.now(), a.id).run();
    return json({ name: a.name, already: !!a.tester_at });
  }
  if (req.method === 'DELETE') {
    await env.DB.prepare('UPDATE accounts SET tester_at = 0, tester_how = NULL, tester_from = NULL WHERE id = ?').bind(a.id).run();
    return json({ name: a.name, was: !!a.tester_at });
  }
  return fail(405, 'method');
}

/** Defterin son satırları, okunur biçimde (tablo yoksa boş). */
async function ledgerLines(env: Env, table: 'turtle_ledger' | 'key_ledger', a: AccountRow): Promise<string[]> {
  const rows = await env.DB.prepare(`SELECT delta, balance, reason, ref, at FROM ${table} WHERE account_id = ? ORDER BY id DESC LIMIT 20`).bind(table === 'key_ledger' ? wid(a) : a.id)
    .all<{ delta: number; balance: number; reason: string; ref: string | null; at: number }>().catch(() => null);
  return (rows?.results ?? []).map((r) => `${new Date(r.at).toISOString()}  ${r.delta > 0 ? '+' : ''}${r.delta} → ${r.balance}  ${r.reason}${r.ref ? ` (${r.ref})` : ''}`);
}

/** Yönetici bilgisi: hangar anahtarı, görünümler ve defteri (migration 0018; isteğin geldiği sitenin cüzdanı). */
async function keyInfo(env: Env, a: AccountRow): Promise<Record<string, unknown>> {
  const looks = await env.DB.prepare('SELECT plane, look, keys, at FROM looks WHERE account_id = ? ORDER BY at DESC').bind(wid(a)).all<{ plane: string; look: string; keys: number | null; at: number }>().catch(() => null);
  return {
    balance: keysOf(a), looks: `${looks?.results.length ?? 0}/${LOOK_TOTAL}`,
    lastLooks: (looks?.results ?? []).slice(0, 10).map((r) => `${new Date(r.at).toISOString()}  ${lookKey(r.plane, r.look)} (${r.keys ?? '?'} anahtar)`),
    ledger: await ledgerLines(env, 'key_ledger', a),
  };
}

/** Yönetici bilgisi: kaplumbağa bakiyesi, kiralık yer, son siparişler ve defter (migration 0026). */
async function turtleInfo(env: Env, a: AccountRow): Promise<Record<string, unknown>> {
  const iso = (t: number | null | undefined) => (t ? new Date(t).toISOString() : null);
  const orders = await env.DB.prepare('SELECT id, pack, turtles, amount, currency, country, transaction_id, status, note, created FROM turtle_orders WHERE account_id = ? ORDER BY created DESC LIMIT 20')
    .bind(a.id).all<{ id: string; pack: string; turtles: number; amount: string; currency: string; country: string | null; transaction_id: string | null; status: string; note: string | null; created: number }>().catch(() => null);
  return {
    balance: a.turtles ?? 0, rentUntil: iso(a.slot_rent_until),
    orders: (orders?.results ?? []).map(({ created, ...o }) => ({ ...o, paidAt: iso(created), daysSince: Math.floor((Date.now() - created) / DAY_MS) })),
    ledger: await ledgerLines(env, 'turtle_ledger', a),
  };
}

/**
 * Yönetici: hangar anahtarı ya da kaplumbağa ekler, düşer (destek, kısmi iade); defterde 'admin' ve notuyla. Anahtar erken erişim
 * sitesinden çağrılınca onun cüzdanına işlenir.
 */
async function adminGrant(req: Request, env: Env, url: URL, what: 'turtles' | 'keys'): Promise<Response> {
  if (!env.ADMIN_KEY || !same(req.headers.get('x-admin-key') ?? '', env.ADMIN_KEY)) return fail(403, 'forbidden');
  if (req.method !== 'POST') return fail(405, 'method');
  const n = Number(url.searchParams.get('n'));
  const note = (url.searchParams.get('note') ?? '').trim().slice(0, 200);
  if (!Number.isInteger(n) || !n || Math.abs(n) > 100_000) return fail(400, 'bad_number');
  if (!note) return fail(400, 'no_note');
  const a = await env.DB.prepare('SELECT * FROM accounts WHERE name_key = ?').bind(nameKey(url.searchParams.get('name') ?? '')).first<AccountRow>();
  if (!a) return fail(404, 'no_account');
  const keys = what === 'keys';
  const K = keys ? wallet.keys : 'turtles';
  await env.DB.batch([
    env.DB.prepare(`INSERT INTO ${keys ? 'key_ledger' : 'turtle_ledger'} (account_id, delta, balance, reason, ref, at) SELECT ?5, ?1, ${K} + ?1, 'admin', ?2, ?3 FROM accounts WHERE id = ?4`)
      .bind(n, note, Date.now(), a.id, keys ? wid(a) : a.id),
    env.DB.prepare(`UPDATE accounts SET ${K} = ${K} + ? WHERE id = ?`).bind(n, a.id),
  ]);
  const fresh = await reload(env, a);
  return json({ name: a.name, before: a[K] ?? 0, balance: fresh[K] ?? 0 });
}

async function admin(req: Request, env: Env, url: URL): Promise<Response> {
  if (!env.ADMIN_KEY || !same(req.headers.get('x-admin-key') ?? '', env.ADMIN_KEY)) return fail(403, 'forbidden');
  const name = url.searchParams.get('name') ?? '';
  const a = await env.DB.prepare('SELECT * FROM accounts WHERE name_key = ?').bind(nameKey(name)).first<AccountRow>();
  if (!a) return fail(404, 'no_account');
  if (req.method === 'DELETE') {
    // KVKK silme başvurusu (oyuncu Profil'den kendi de silebilir)
    return json({ name: a.name, deleted: await eraseAccount(env, a) });
  }
  if (req.method === 'GET') {
    // Kimlik doğrulama soruları için: açılış tarihi, son giriş, son harekâtlar ve kayıtlar
    const saves = await env.DB.prepare('SELECT meta FROM saves WHERE account_id = ? ORDER BY created DESC LIMIT 5').bind(a.id).all<{ meta: string }>();
    const stats = await env.DB.prepare("SELECT * FROM stats WHERE account_id = ? AND period = 'all'").bind(a.id).first<{ play_sec?: number }>();
    // Destekçi paketi siparişleri ve iade kuralı için ödemeden sonra oynanan süre
    const orders = await env.DB.prepare('SELECT id, net_cents, credit_cents, refunded_cents, currency, status, created, play_sec_at, sub_id FROM support_orders WHERE account_id = ? ORDER BY created DESC')
      .bind(a.id).all<{ id: string; net_cents: number; credit_cents: number; refunded_cents: number; currency: string; status: string; created: number; play_sec_at: number | null; sub_id: string | null }>();
    const subs = await env.DB.prepare('SELECT * FROM support_subs WHERE account_id = ? ORDER BY started DESC').bind(a.id).all<SubRow>();
    const iso = (t: number | null) => (t ? new Date(t).toISOString() : null);
    const keys = await keyInfo(env, a);
    const turtles = await turtleInfo(env, a);
    return json({
      name: a.name, email: a.email, lang: a.lang, legalVersion: a.legal_version, newsOpt: !!a.news_opt,
      created: new Date(a.created).toISOString(), lastLogin: new Date(a.last_login).toISOString(), stats,
      tester: a.tester_at ? { how: a.tester_how, at: iso(a.tester_at), from: iso(a.tester_from ?? null), until: iso(testerEnds(a.tester_from)) } : null,
      support: { tier: accountTier(a), founderCents: a.support_cents ?? 0, founderTier: a.support_tier ?? 0, peak: supportPeak(a), count: a.support_count ?? 0,
        subs: subs.results.map((r) => ({ id: r.id, level: r.level, status: r.status, started: iso(r.started), periodEnd: iso(r.period_end), until: iso(r.until), cancelAtEnd: !!r.cancel_at_end, ended: iso(r.ended), refunded: !!r.refunded })),
        orders: orders.results.map((o) => ({
        id: o.id, monthly: !!o.sub_id, amount: o.net_cents / 100, discount: o.credit_cents / 100, refunded: o.refunded_cents / 100, currency: o.currency, status: o.status,
        paidAt: new Date(o.created).toISOString(), daysSince: Math.floor((Date.now() - o.created) / DAY_MS),
        playedSinceMin: o.play_sec_at === null ? null : Math.round(((stats?.play_sec ?? 0) - o.play_sec_at) / 60),
      })) },
      keys, turtles,
      saves: saves.results.map((r) => {
        const m = JSON.parse(r.meta);
        return { title: m.title, created: new Date(m.created).toISOString(), mapId: m.mapId, mapSize: m.mapSize, enemies: m.enemies, gameTime: m.gameTime };
      }),
    });
  }
  // POST: yeni kurtarma kodu (şifre değişmez; oyuncu bu kodla "Şifremi unuttum"dan yeni şifre belirler)
  const code = newRecoveryCode();
  await env.DB.prepare('UPDATE accounts SET recovery_hash = ?, fails = 0, locked_until = 0 WHERE id = ?').bind(await sha256(normCode(code)), a.id).run();
  return json({ name: a.name, recoveryCode: code });
}

// ---------------------------------------------------------------- anket

/** Son sayım: her açılışta bütün oylar okunmasın diye kısa süre bellekte (bu örneğe gelen oyda yenilenir). */
let pollCache: { at: number; counts: number[] } | null = null;

async function pollCounts(env: Env, fresh = false): Promise<number[]> {
  if (!fresh && pollCache && Date.now() - pollCache.at < 15_000) return pollCache.counts;
  const { results } = await env.DB.prepare('SELECT choice, COUNT(*) AS n FROM poll_votes WHERE poll = ? GROUP BY choice').bind(POLL.id).all<{ choice: string; n: number }>();
  const counts = POLL.choices.map((c) => results.find((r) => r.choice === c)?.n ?? 0);
  pollCache = { at: Date.now(), counts };
  return counts;
}

/** Anketin durumu: sonuç yalnız oy verene, süre bitince herkese (oy vermeden sonuca bakılmasın). */
async function pollReply(env: Env, a: AccountRow | null, fresh = false): Promise<Response> {
  const row = a ? await env.DB.prepare('SELECT choice FROM poll_votes WHERE poll = ? AND account_id = ?').bind(POLL.id, a.id).first<{ choice: string }>() : null;
  const mine = POLL.choices.find((c) => c === row?.choice) ?? null;
  const counts = await pollCounts(env, fresh);
  return json({
    id: POLL.id, ends: POLL.ends, total: counts.reduce((s, n) => s + n, 0), mine, counts: mine || Date.now() >= POLL.ends ? counts : null,
  } satisfies PollReply);
}

/**
 * Oy: tek şart hesap (seviye, e-posta, oynama süresi aranmaz). POLL.locks anına dek ikinci oy öncekinin yerine geçer; sonrasında yalnız
 * ilk oy yazılır, verilmiş oy değişmez (aynı seçeneği yeniden gönderen, ör. bağlantısı kopan, sonucu yine alır).
 */
async function pollVote(req: Request, env: Env, a: AccountRow): Promise<Response> {
  const b = await body<{ poll?: string; choice?: string }>(req);
  const now = Date.now();
  if (b?.poll !== POLL.id || now >= POLL.ends) return fail(409, 'poll_over');
  const choice = POLL.choices.find((c) => c === b?.choice);
  if (!choice) return fail(400, 'bad_choice');
  if (await limited(env, [{ key: `anket:${a.id}`, max: 30, ms: 3_600_000 }], now)) return fail(429, 'poll_limit');
  const locked = now >= POLL.locks;
  const put = await env.DB.prepare(
    `INSERT INTO poll_votes (poll, account_id, choice, at) VALUES (?, ?, ?, ?) ON CONFLICT (poll, account_id) DO ${locked ? 'NOTHING' : 'UPDATE SET choice = excluded.choice, at = excluded.at'}`,
  ).bind(POLL.id, a.id, choice, now).run();
  if (locked && !put.meta.changes) {
    const row = await env.DB.prepare('SELECT choice FROM poll_votes WHERE poll = ? AND account_id = ?').bind(POLL.id, a.id).first<{ choice: string }>();
    if (row && row.choice !== choice) return fail(409, 'poll_locked');
  }
  return pollReply(env, a, true);
}

/** Yönetici: sayım (tools/admin.mjs anket). */
async function adminPoll(req: Request, env: Env): Promise<Response> {
  if (!env.ADMIN_KEY || !same(req.headers.get('x-admin-key') ?? '', env.ADMIN_KEY)) return fail(403, 'forbidden');
  const { results } = await env.DB.prepare('SELECT poll, choice, COUNT(*) AS n, MAX(at) AS last FROM poll_votes GROUP BY poll, choice ORDER BY poll, n DESC').all();
  return json({ id: POLL.id, ends: POLL.ends, rows: results });
}

// ---------------------------------------------------------------- yönlendirme

async function api(req: Request, env: Env, url: URL): Promise<Response> {
  const path = url.pathname.replace(/^\/api/, '');
  const m = req.method;
  wallet = isEarly(env) ? EARLY_WALLET : MAIN_WALLET;
  if (path === '/news/unsubscribe') return newsUnsubscribe(req, env, url);
  if (m === 'POST' && path === '/email/code') return emailCode(req, env);
  if (m === 'POST' && path === '/feedback') return sendFeedback(req, env);
  if (path === '/feedback/review') return reviewFeedback(req, env, url);
  if (m === 'GET' && path === '/feedback/list') return feedbackList(env, url);
  if (m === 'POST' && path === '/register') return register(req, env);
  if (m === 'POST' && path === '/login') return login(req, env);
  if (m === 'POST' && path === '/recover') return recover(req, env);
  if (m === 'POST' && path === '/logout') return logout(req, env);
  if (path === '/admin/feedback') return adminFeedback(req, env);
  if (path === '/admin/tester') return adminTester(req, env, url);
  if (path === '/admin/keys') return adminGrant(req, env, url, 'keys');
  // Kaplumbağa yalnız ana sunucuda satılır, harcanır ve düzeltilir (erken erişim sitesinde satın alma yok)
  if (path === '/admin/turtles') return isEarly(env) ? fail(404, 'not_found') : adminGrant(req, env, url, 'turtles');
  if (path === '/admin/poll') return adminPoll(req, env);
  if (path === '/admin') return admin(req, env, url);
  // Polar'ın bildirimi yalnız ana sunucuya (erken erişim aynı veritabanını kullanır, sipariş iki kez yazılmasın)
  if (m === 'POST' && path === '/support/webhook') return isEarly(env) ? fail(404, 'not_found') : supportWebhook(req, env);
  // Destekçi paketinin para birimi (oturum istemez): pencere fiyatları buna göre yazar, ödemede yine sunucu seçer
  if (m === 'GET' && path === '/support') return isEarly(env) ? fail(404, 'not_found') : json({ currency: supportCurrency(countryOf(req, env)) });
  if (m === 'GET' && path === '/turtles') return isEarly(env) ? fail(404, 'not_found') : turtleSales(req, env);
  if (m === 'POST' && path === '/turtles/webhook') return isEarly(env) ? fail(404, 'not_found') : xsollaWebhook(req, env);
  if (m === 'GET' && path === '/leaderboard') return leaderboard(url, env, await authed(req, env));
  // Anket: soru ve oy sayısı herkese açık, oy hesapla (2026-12-25; migration 0025)
  if (m === 'GET' && path === '/poll') return pollReply(env, await authed(req, env));
  // Başka oyuncunun profili: skor tablosu gibi herkese açık; erken erişim sunucusunda yalnız 3. seviye (aşağıda)
  if (m === 'GET' && path === '/player' && !isEarly(env)) return playerProfile(url, env);
  // Odaya WebSocket bağlantısı: tarayıcı başlık gönderemez, oturum yerine imzalı bilet (roomTicket)
  const ws = /^\/rooms\/([0-9a-f]{16})\/ws$/.exec(path);
  if (m === 'GET' && ws) return roomSocket(req, env, url, ws[1]);
  const a = await authed(req, env);
  if (!a) return fail(401, 'no_session');
  // Arkadaşlar ve özel odalar (2026-12-20; migration 0020)
  if (m === 'GET' && path === '/friends') return friendsReply(env, a);
  if (m === 'GET' && path === '/friends/search') return friendSearch(url, env, a);
  if (m === 'POST' && path === '/friends/add') return friendAdd(req, env, a);
  if (m === 'POST' && path === '/friends/remove') return friendRemove(req, env, a);
  if (m === 'POST' && path === '/friends/block') return blockAdd(req, env, a);
  if (m === 'POST' && path === '/friends/unblock') return blockRemove(req, env, a);
  if (m === 'POST' && path === '/friends/report') return reportPlayer(req, env, a);
  // Erken erişimde odalar yalnız 3. seviyeye (oyunun kendisi gibi; arkadaş listesi hesabındır, herkese açık)
  if (isEarly(env) && /^\/rooms(\/|$)/.test(path) && !canEarly(a)) return fail(403, 'need_tier');
  if (m === 'GET' && path === '/rooms') return roomList(env, a);
  if (m === 'POST' && path === '/rooms') return roomCreate(req, env, a);
  const room = /^\/rooms\/([0-9a-f]{16})(?:\/([a-z]+))?$/.exec(path);
  if (room) return roomRoute(req, env, url, a, room[1], room[2] ?? '');
  if (m === 'GET' && path === '/player') return canEarly(a) ? playerProfile(url, env) : fail(403, 'need_tier');
  if (m === 'POST' && path === '/poll') return pollVote(req, env, a);
  if (path === '/me') return m === 'PATCH' ? updateMe(req, env, a) : m === 'DELETE' ? deleteMe(req, env, a) : json({ account: publicAccount(a) });
  if (m === 'GET' && path === '/profile') return profile(env, a);
  if (m === 'POST' && path === '/password') return changePassword(req, env, a);
  // Discord bağlantısı (2026-12-31; migration 0027)
  if (m === 'POST' && path === '/discord/code') return discordCode(env, a);
  if (m === 'GET' && path === '/discord') return json({ link: await discordLink(env, a.id) });
  if (m === 'DELETE' && path === '/discord') {
    await env.DB.prepare('DELETE FROM discord_links WHERE account_id = ?').bind(a.id).run();
    return json({ ok: true });
  }
  if (m === 'POST' && path === '/email') return setEmail(req, env, a);
  if (m === 'POST' && path === '/session/fork') return forkSession(env, a);
  const save = /^\/saves\/([\w:.-]{1,120})$/.exec(path);
  // Erken erişim kayıtları yalnız 3. seviyeye (abonelik bitince kayıtlar silinmez, yeniden abone olunca döner)
  if ((path === '/saves' || save) && isEarly(env) && !canEarly(a)) return fail(403, 'need_tier');
  if (m === 'GET' && path === '/saves') return listSaves(env, a);
  if (save) {
    const id = decodeURIComponent(save[1]);
    if (m === 'PUT') return putSave(req, env, a, id);
    if (m === 'GET') return getSave(env, a, id);
    if (m === 'DELETE') return deleteSave(env, a, id);
  }
  // Erken erişimde yalnız oynama süresi sayılır (reportStats)
  if (m === 'POST' && path === '/stats') return reportStats(req, env, a);
  // Görevler, görünümler ve mağaza: erken erişimde yalnız 3. seviyeye (kendi cüzdanıyla, `wallet`)
  if (isEarly(env) && /^\/(quests|looks|shop)(\/|$)/.test(path) && !canEarly(a)) return fail(403, 'need_tier');
  if (m === 'GET' && path === '/quests') return questsReply(env, a, true);
  if (m === 'PUT' && path === '/quests/progress') return questProgressPut(req, env, a);
  if (m === 'POST' && path === '/quests/claim') return questClaim(req, env, a);
  if (m === 'POST' && path === '/quests/noel') return santaClaim(env, a);
  if (m === 'POST' && path === '/quests/reroll') return questReroll(req, env, a);
  if (m === 'GET' && path === '/looks') return looksReply(env, a);
  if (m === 'PUT' && path === '/looks/worn') return wearLooks(req, env, a);
  if (m === 'POST' && path === '/shop/buy') return shopBuy(req, env, a);
  if (m === 'POST' && path === '/shop/roll') return shopRoll(req, env, a);
  if (m === 'POST' && path === '/tester') return noteTester(req, env, a);
  if (m === 'POST' && path === '/support/checkout') return supportCheckout(req, env, a);
  if (!isEarly(env)) {
    if (m === 'POST' && path === '/turtles/buy') return turtleBuy(req, env, a);
    if (m === 'POST' && path === '/turtles/spend') return turtleSpend(req, env, a);
  }
  if (m === 'POST' && path === '/support/portal') return supportPortal(env, a);
  if (m === 'POST' && path === '/support/cancel') return supportCancel(req, env, a);
  return fail(404, 'not_found');
}

/** Eski adres (Vercel) kayıtlarını buraya taşıyabilsin diye başka kaynaktan yalnız ona izin verilir. */
const OLD_ORIGIN = 'https://warsimbox.vercel.app';
const CORS = {
  'access-control-allow-origin': OLD_ORIGIN,
  'access-control-allow-methods': 'GET, POST, PUT, PATCH, DELETE',
  'access-control-allow-headers': 'authorization, content-type',
  'access-control-max-age': '86400',
  vary: 'origin',
};

/** Olmayan adres: oyunun 404 sayfası (404 durum koduyla; arama motoru sayfa yok saysın). */
async function notFound(url: URL, env: Env): Promise<Response> {
  const page = env.ASSETS ? await env.ASSETS.fetch(new URL('/404.html', url)).catch(() => null) : null;
  if (!page?.ok) return fail(404, 'not_found');
  return htmlPage(404, page.body);
}

// ---------------------------------------------------------------- haber e-postası

const NEWS_MAIL_DAYS = 7;
/** Günlük tavan: ortak sınırın (LIMIT_ALL) kalanı doğrulama kodlarına ve geri bildirime kalır. */
const LIMIT_NEWS = { max: 250, ms: DAY_MS };

/** Çıkma bağlantısının imzası: yalnız sunucu üretebilir, oturum gerekmez. */
const newsToken = (env: Env, id: number): Promise<string> => sha256(`news-unsub:${id}:${env.ADMIN_KEY ?? ''}`);

/** Sıradaki tek hesaba son haberi gönderir. Önce işaretlenir: görev yarıda kesilse de kimseye iki kez gitmez. */
async function sendNextNewsMail(env: Env, now: number): Promise<void> {
  const news = latestNewsMail();
  if (!news || !mailReady(env) || !env.ADMIN_KEY || now > news.at + NEWS_MAIL_DAYS * DAY_MS) return;
  const mark = `mail:${news.id}`;
  const a = await env.DB.prepare(
    `SELECT id, email, lang FROM accounts WHERE news_opt = 1 AND email IS NOT NULL AND news_at <= ?
     AND NOT EXISTS (SELECT 1 FROM json_each(accounts.news_seen) WHERE value = ?) ORDER BY id LIMIT 1`,
  ).bind(news.at, mark).first<{ id: number; email: string; lang: string | null }>();
  if (!a) return;
  // Ayrı sorulur: haber tavanı dolunca görev ortak sayacı artırmaya devam etmesin, kodlar tıkanmasın.
  if (await limited(env, [{ key: 'news', ...LIMIT_NEWS }], now)) return;
  if (await limited(env, [{ key: 'all', ...LIMIT_ALL }], now)) return;
  await env.DB.prepare("UPDATE accounts SET news_seen = json_insert(news_seen, '$[#]', ?) WHERE id = ?").bind(mark, a.id).run();
  const en = a.lang === 'en';
  try {
    await sendMail(env, a.email, newsMail(news, en, unsubUrl(a.id, await newsToken(env, a.id), en)));
  } catch (e) {
    console.error(e);
    // Bu adrese özgü ret yeniden denenmez, sıra tıkanmasın. Bağlantı ya da oturum hatasında işaret kalkar, sonraki dakika yeniden.
    if (!/smtp rcpt:/.test(String(e))) {
      await env.DB.prepare('UPDATE accounts SET news_seen = (SELECT json_group_array(value) FROM json_each(accounts.news_seen) WHERE value != ?) WHERE id = ?').bind(mark, a.id).run();
    }
  }
}

const THANKS_MARK = 'mail:tesekkur-6s';

/**
 * Teşekkür e-postası: toplam oynama süresi 6 saati geçen, yenilik e-postasına izin vermiş tek hesaba, hesabın dilinde, bir kez.
 * İzin vermeyene gitmez (gizlilik metni: duyuru e-postaları yalnız izinle). Önce işaretlenir: iki kez gitmez.
 */
async function sendNextThanksMail(env: Env, now: number): Promise<void> {
  if (!mailReady(env) || !env.ADMIN_KEY) return;
  const a = await env.DB.prepare(
    `SELECT a.id, a.email, a.lang, a.name, s.play_sec FROM accounts a JOIN stats s ON s.account_id = a.id AND s.period = 'all'
     WHERE s.play_sec >= ? AND a.news_opt = 1 AND a.email IS NOT NULL
     AND NOT EXISTS (SELECT 1 FROM json_each(a.news_seen) WHERE value = ?) ORDER BY a.id LIMIT 1`,
  ).bind(THANKS_PLAY_SEC, THANKS_MARK).first<{ id: number; email: string; lang: string | null; name: string; play_sec: number }>();
  if (!a) return;
  if (await limited(env, [{ key: 'news', ...LIMIT_NEWS }], now)) return;
  await env.DB.prepare("UPDATE accounts SET news_seen = json_insert(news_seen, '$[#]', ?) WHERE id = ?").bind(THANKS_MARK, a.id).run();
  const en = a.lang === 'en';
  try {
    await sendMail(env, a.email, thanksMail(a.name, a.play_sec, en, unsubUrl(a.id, await newsToken(env, a.id), en)));
  } catch (e) {
    console.error(e);
    if (!/smtp rcpt:/.test(String(e))) {
      await env.DB.prepare('UPDATE accounts SET news_seen = (SELECT json_group_array(value) FROM json_each(accounts.news_seen) WHERE value != ?) WHERE id = ?').bind(THANKS_MARK, a.id).run();
    }
  }
}

/** Haber e-postasından çıkma: bağlantı sayfayı açar, çıkma POST ile (e-posta programının tek tıkla çıkması da POST). */
async function newsUnsubscribe(req: Request, env: Env, url: URL): Promise<Response> {
  const en = url.searchParams.get('l') === 'en';
  const id = Number(url.searchParams.get('u'));
  const token = await newsToken(env, id);
  if (!env.ADMIN_KEY || !Number.isInteger(id) || !same(url.searchParams.get('t') ?? '', token)) return htmlPage(400, unsubPage(en, 'bad'));
  if (req.method === 'POST') {
    await env.DB.prepare('UPDATE accounts SET news_opt = 0, news_at = NULL WHERE id = ?').bind(id).run();
    return htmlPage(200, unsubPage(en, 'done'));
  }
  return htmlPage(200, unsubPage(en, 'ask', `${url.pathname}?u=${id}&t=${token}&l=${en ? 'en' : 'tr'}`));
}

// ---------------------------------------------------------------- masaüstü uygulamasının kurulumu

/**
 * KV'deki paketin bilgisi: Windows kurulumu `erken/son` ya da `ana/son`; Linux paketleri `<sürüm>-deb/son`, `<sürüm>-appimage/son`.
 * Parçalar `<önek>/<i>` anahtarlarında, en çok 24 MiB (KV değer sınırı 25 MiB; sitenin dosya sınırı da 25 MiB olduğu için paket
 * oradan verilemiyor). Yükleme: tools/launcher/yukle.mjs.
 */
interface InstallerMeta {
  version: string;
  file: string;
  size: number;
  parts: number;
  prefix: string;
  sha256: string;
  at: number;
}

/** İndirilen paketler: KV'deki yerin eki ve dosya türü */
const PACKAGES = {
  win: { space: '', type: 'application/vnd.microsoft.portable-executable' },
  deb: { space: '-deb', type: 'application/vnd.debian.binary-package' },
  appimage: { space: '-appimage', type: 'application/octet-stream' },
} as const;
type PackageKind = keyof typeof PACKAGES;
const PACKAGE_KINDS = Object.keys(PACKAGES) as PackageKind[];

/** Telefon ve tablet: paket yalnız bilgisayara verilir (iPad kendini Mac gibi tanıtır; onu indirme sayfası dokunmatikten ayırır). */
const MOBILE_UA = /Android|iPhone|iPad|iPod|Mobile|Windows Phone|IEMobile|Opera Mini|Silk|Kindle/i;

function installerMeta(env: Env, kind: PackageKind): Promise<InstallerMeta | null> {
  if (!env.INDIR) return Promise.resolve(null);
  return env.INDIR.get<InstallerMeta>(`${isEarly(env) ? 'erken' : 'ana'}${PACKAGES[kind].space}/son`, { type: 'json', cacheTtl: 60 });
}

/**
 * /indir/bilgi: paketlerin sürümü ve boyu (indirme sayfası okur; Windows'unki eski sayfa için üst düzeyde de). /indir/dosya (Windows),
 * /indir/dosya/deb, /indir/dosya/appimage: paketin kendisi; parçalar sırayla tek dosya olarak akar (FixedLengthStream: boyu belli,
 * akış işlemci süresi harcamaz). Telefondan gelen ya da paket yoksa indirme sayfasına.
 */
async function installer(req: Request, env: Env, ctx: ExecutionContext, url: URL): Promise<Response> {
  if (url.pathname === '/indir/bilgi') {
    const metas = await Promise.all(PACKAGE_KINDS.map((k) => installerMeta(env, k)));
    const out: Record<string, unknown> = {};
    PACKAGE_KINDS.forEach((k, i) => {
      const m = metas[i];
      out[k] = m ? { version: m.version, file: m.file, size: m.size, at: m.at } : null;
    });
    const win = metas[0];
    return json(win ? { version: win.version, file: win.file, size: win.size, at: win.at, ...out } : { version: null, ...out });
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') return fail(405, 'method');
  const page = new URL('/indir/', url).toString();
  const name = url.pathname.slice('/indir/dosya'.length).replace(/^\//, '') || 'win';
  if (!Object.prototype.hasOwnProperty.call(PACKAGES, name)) return Response.redirect(page, 302);
  const kind = name as PackageKind;
  const kv = env.INDIR;
  const meta = await installerMeta(env, kind);
  if (!kv || !meta || MOBILE_UA.test(req.headers.get('user-agent') ?? '')) return Response.redirect(page, 302);
  const headers = {
    'content-type': PACKAGES[kind].type,
    'content-disposition': `attachment; filename="${meta.file}"`,
    'cache-control': 'no-store',
    'x-content-type-options': 'nosniff',
  };
  if (req.method === 'HEAD') return new Response(null, { headers: { ...headers, 'content-length': String(meta.size) } });
  const { readable, writable } = new FixedLengthStream(meta.size);
  ctx.waitUntil(
    (async () => {
      try {
        for (let i = 0; i < meta.parts; i++) {
          const part = await kv.get(`${meta.prefix}/${i}`, { type: 'stream', cacheTtl: 3600 });
          if (!part) throw new Error(`parça ${i} yok`);
          await part.pipeTo(writable, { preventClose: true });
        }
        await writable.close();
      } catch (e) {
        console.error('kurulum', e);
        await writable.abort(e).catch(() => {});
      }
    })(),
  );
  return new Response(readable, { headers });
}

async function route(req: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
  const url = new URL(req.url);
  if (url.pathname === '/indir/bilgi' || url.pathname === '/indir/dosya' || url.pathname.startsWith('/indir/dosya/')) return installer(req, env, ctx, url);
  if (!url.pathname.startsWith('/api/')) return notFound(url, env);
  try {
    return await api(req, env, url);
  } catch (e) {
    console.error(e);
    return fail(500, 'server');
  }
}

// Oda sunucusu (Durable Object): wrangler.jsonc durable_objects bu adla arar
export { RoomServer };

export default {
  async fetch(req: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    if (req.headers.get('origin') !== OLD_ORIGIN) return route(req, env, ctx);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    const res = await route(req, env, ctx);
    for (const [k, v] of Object.entries(CORS)) res.headers.set(k, v);
    return res;
  },
  async scheduled(_event: ScheduledController, env: Env, ctx: ExecutionContext): Promise<void> {
    // Zamanlı görevler yalnız ana sunucuda (erken erişimde tetik tanımlı değil; yine de e-postalar iki kez gitmesin)
    if (isEarly(env)) return;
    ctx.waitUntil(sendNextNewsMail(env, Date.now()).then(() => sendNextThanksMail(env, Date.now())));
    // Fazla kayıt temizliği e-postadan bağımsız (e-posta hatası onu durdurmasın)
    ctx.waitUntil(cleanupExpiredSaves(env, Date.now()).catch((e: unknown) => console.error('kayıt temizliği', e)));
    // Etiketi olmayan eski hesaplar (migration 0020): dakikada 40 hesaba etiket
    ctx.waitUntil(backfillTags(env).catch((e: unknown) => console.error('etiket', e)));
    // Seviye değişince bitirilemeyen eski abonelikler (Polar'a ulaşılamadı) yeniden denenir
    ctx.waitUntil(revokeStaleSubs(env).catch((e: unknown) => console.error('abonelik', e)));
  },
} satisfies ExportedHandler<Env>;
