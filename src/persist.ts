// Hesaplar ve oyun kayıtları. Hesap sunucuda: ad + şifre (src/net/api.ts, worker/). Kayıtlar bulutta; her kayıt önce bu
// tarayıcıya (IndexedDB, önbellek ve yedek) yazılır, sonra buluta yüklenir. Bağlantı yoksa kayıt bu cihazda bekler ve
// bağlantı gelince yüklenir. Misafir oyun kaydedilmez.
//
// Eski sürümde hesap yalnız bir addı (şifresiz, yalnız bu tarayıcıda: warsim.accounts.v1 / warsim.session.v1). O
// hesabın sahibi şifre belirleyip giriş yapınca bu tarayıcıdaki kayıtları yeni hesaba geçer ve buluta yüklenir.

import type { SaveData } from './sim/save';
import { L, LANG } from './i18n';
import { ApiError, api, authToken, clientHash, gunzip, gzip, storeAuth, storedAccount } from './net/api';
import type { DiscordLink } from './net/social';
import { NAME_MAX, PLAY_TEST_UNTIL, SAVE_SLOTS_BASE, RENT_SLOTS, cleanName, keepFor, nameKey, nameProblem, rentActive, slotsFor, tierOf, type TurtleItem, type TurtlePackId, type TurtleTax, type FeedbackKind, type FeedbackStatus, type MapStats, type Tier, type NationStats, type AircraftStats, type SandboxStats } from './net/shared';
import { EARLY } from './edition';
import { legacyCampaign } from './saveSlots';
import { dropAccountStats } from './net/statsOutbox';

export { NAME_MAX, cleanName, nameKey };

/** Hesabın görünümlerinin cihazdaki kopyası (looksSync.ts). */
export const LOOKS_KEY = 'warsim.gorunum.hesap';
/** Günlük görev sayaçlarının cihazdaki kopyası (questStore.ts; içinde hesabın `ad anahtarı:açılış anı`). */
export const QUESTS_KEY = 'warsim.gorev';

const LEGACY_ACC_KEY = 'warsim.accounts.v1';
const LEGACY_SESSION_KEY = 'warsim.session.v1';
const DB_NAME = 'warsim';
const DB_VERSION = 1;

export interface Account {
  /** Görünen ad (girildiği gibi). */
  name: string;
  /** Eşleştirme anahtarı (küçük harf, boşluklar sadeleşmiş). */
  key: string;
  created: number;
  lastLogin: number;
  /** Öğretici "Oyuna başla"da sorulmasın ("Bir daha sorma"). */
  noTutorial?: boolean;
  /** Hesapta e-posta var mı (false ise sorulur; sunucudan gelmemişse bilinmiyor, sorulmaz). */
  hasEmail?: boolean;
  /** Hesabın dili: e-postalar bu dilde gider. */
  lang?: 'tr' | 'en' | null;
  /** Okunan haberlerin kimlikleri (okunmamış işareti). */
  newsSeen?: string[];
  /** Tek seferlik destekçi paketi toplamı (sent, iadeler düşülmüş) ve sayılan ödeme sayısı. */
  support?: number;
  supportCount?: number;
  /** Kalıcı seviye (0–3): tek seferlik ödemelerin toplamından (shared.ts supportTier). Eski sunucu yanıtında yok. */
  founder?: number;
  /** Kurucu destekçi rozeti: abonelikten önce (2026-12-02) tek seferlik ödedi. Eski sunucu yanıtında yok (o zaman founder > 0). */
  pioneer?: boolean;
  /** Aylık abonelik (2026-12-02): seviye, geçerli olduğu son an, dönem sonu (ms), yenilenecek mi. Hiç olmadıysa yok. */
  sub?: { level: number; until: number; end: number; renews: boolean };
  /** Şimdiye kadarki en yüksek seviye (abonelik bitince fazladan yerlerdeki kayıtlar tutulur). */
  peak?: number;
  /** Etkin seviye (rozet, 0–3) ve kayıt yeri sayısı: sunucunun son yanıtındaki hâli (accountTier güncelini hesaplar). */
  badge?: number;
  slots?: number;
  /** Katkı puanı: incelenen geri bildirimlerden (rütbe rozeti). */
  contrib?: number;
  /** Test pilotu (Google Play kapalı testi; 2026-12-09): indirimin başladığı ve bittiği an (ms; başlamadıysa from null). */
  tester?: { from: number | null; until: number };
  /** Hangar anahtarı bakiyesi, görünüm listesinin sürümü (looksSync.ts), mağazanın yenilendiği gün (net/shop.ts). Eski sunucu yanıtında yok. */
  keys?: number;
  looksRev?: number;
  shopRoll?: number;
  /** Oyuncu etiketi (2026-12-20; 6 karakter, büyük harf ve rakam): arkadaşlar bununla bulur. Eski sunucu yanıtında yok. */
  tag?: string | null;
  /** Zümrüt Kaplumbağa (2026-12-11): bakiye, kiralık kayıt yerinin bitişi (ms; yoksa null), hiç kiralandı mı. */
  turtles?: number;
  rentUntil?: number | null;
  rentEver?: boolean;
}

export type SaveKind = 'manual' | 'auto';

export interface SaveMeta {
  id: string;
  account: string;
  title: string;
  kind: SaveKind;
  created: number;
  gameTime: number;
  playerName: string;
  enemies: number;
  money: number;
  structures: number;
  /** Harita (eski kayıtlarda yok). */
  mapId?: string;
  /** Harita büyüklüğü (m; önceki kayıtlarda yok: 300 km). */
  mapSize?: number;
  /** Harekâtın kimliği (World.campaignId; 2026-12-12'den önceki kayıtlarda yok): otomatik kayıt yalnız kendi harekâtının üstüne yazar. */
  campaign?: string;
  /** Sandbox harekâtı (2026-12-15'ten önceki kayıtlarda yazmaz). */
  sandbox?: true;
  /** Kayıt biçimi sürümü. */
  v?: number;
  /** Kayıt yeri (1..5). Yoksa kayıt yerlerinden önceki fazla kayıt: temizlenmeyi bekler. */
  slot?: number;
  /** Bu tarayıcıdaki kopya buluta yüklendi mi (yalnız yerel önbellekte). */
  synced?: boolean;
  /** Listede: yalnız bu cihazda (buluta yüklenmeyi bekliyor). */
  pending?: boolean;
}

/** Ad geçerli mi: 2–20 karakter, harf/rakam/boşluk/-/_ . */
export function nameError(n: string): string | null {
  const p = nameProblem(n);
  if (p === 'short') return L('En az 2 karakter', 'At least 2 characters');
  if (p === 'chars') return L('Yalnız harf, rakam, boşluk, - _ .', 'Only letters, digits, spaces, - _ .');
  return null;
}

// ---------------------------------------------------------------- hesap

let session: Account | null = null;
const watchers: ((acc: Account | null) => void)[] = [];

/** Hesap her değiştiğinde (giriş, çıkış, sunucudan gelen yeni hâl) çağrılır. */
export function watchAccount(fn: (acc: Account | null) => void): void {
  watchers.push(fn);
}

function setAccount(acc: Account | null, token: string | null): void {
  session = acc;
  storeAuth(token, acc);
  for (const fn of watchers) fn(acc);
}

/** Açık hesabın sunucudan gelen yeni hâli. İstek sürerken çıkış yapıldıysa ya da başka hesaba geçildiyse yok sayılır. */
function adopt(acc: Account): void {
  const now = currentAccount();
  if (!authToken() || (now && (now.key !== acc.key || now.created !== acc.created))) return;
  // Haber izi yalnız büyür: sunucuya henüz ulaşmamış iz (markNewsSeen, PATCH yolda) yanıttaki eski listeyle silinmesin;
  // silinince bir kez açılan pencere yeniden açılıyordu (2026-12-21)
  const local = now?.newsSeen?.filter((id) => !acc.newsSeen?.includes(id)) ?? [];
  setAccount(local.length ? { ...acc, newsSeen: [...(acc.newsSeen ?? []), ...local] } : acc, authToken());
}

/** Hesabı değiştiren istek: yanıttaki hesap benimsenir (hata yanıtında gelirse de: istemci geride kalmıştır). */
export async function accountApi<T extends { account: Account }>(method: string, path: string, body?: unknown): Promise<T> {
  try {
    const r = await api<T>(method, path, body);
    adopt(r.account);
    return r;
  } catch (e) {
    const acc = e instanceof ApiError ? (e.extra.account as Account | undefined) : undefined;
    if (acc) adopt(acc);
    throw e;
  }
}

/** Açık hesap (sayfa yenilenince hatırlanır; sunucuyla refreshSession doğrular). */
export function currentAccount(): Account | null {
  if (session) return session;
  if (!authToken()) return null;
  session = storedAccount<Account>();
  return session;
}

function setSession(token: string, acc: Account): void {
  setAccount(acc, token);
  syncLang(acc);
}

/** Hesaptaki dil oyuncunun seçtiği dille aynı olsun. Dil düğmesi sayfayı yeniden açar: yeni dil açılışta buradan gider. */
function syncLang(acc: Account): void {
  if (acc.lang === LANG) return;
  acc.lang = LANG;
  storeAuth(authToken(), acc);
  void api('PATCH', '/me', { lang: LANG }).catch(() => {});
}

/** Sunucunun bir yanıtla gönderdiği güncel hesap (ör. görev anahtarı eklendi); aynı hesapsa saklanır. */
export function adoptAccount(acc: Account): void {
  adopt(acc);
}

/** Sayfa açılınca: oturum hâlâ geçerli mi (kapanmışsa çıkış). Bağlantı yoksa son bilinen hâl kalır. */
export async function refreshSession(): Promise<void> {
  if (!authToken()) return;
  try {
    const r = await accountApi<{ account: Account }>('GET', '/me');
    syncLang(r.account);
  } catch (e) {
    if (e instanceof ApiError && e.code === 'no_session') setAccount(null, null);
  }
}

/**
 * Test pilotu (2026-12-09): hesapla oyuna girince, yalnız gerekiyorsa sunucuya bildirilir: Play uygulamasındaki işaretsiz hesap
 * (kapalı test sürerken, shared.ts PLAY_TEST_UNTIL) ya da işaretli ama indirimi henüz başlamamış hesap (bu giriş başlatır). Erken
 * erişim sitesi bildirmez (orada destekçi paketi yok, süre boşa başlamasın).
 */
export async function noteTester(play: boolean): Promise<boolean> {
  const acc = currentAccount();
  if (!acc || !authToken() || EARLY) return false;
  if (acc.tester ? acc.tester.from : !(play && Date.now() < PLAY_TEST_UNTIL)) return false;
  try {
    const r = await accountApi<{ account: Account }>('POST', '/tester', { play });
    return !!r.account.tester !== !!acc.tester || r.account.tester?.from !== acc.tester?.from;
  } catch {
    /* bağlantı yok: sonraki girişte */
    return false;
  }
}

/** Test pilotu indiriminin bittiği an (ms); indirim şu an yoksa 0. */
export function testerUntil(acc: Account | null = currentAccount(), now = Date.now()): number {
  const t = acc?.tester;
  return t?.from && t.until > now ? t.until : 0;
}

interface AuthResult {
  token: string;
  account: Account;
  recoveryCode?: string;
}

/** Giriş. Başarısızsa ApiError (iletisi oyuncuya gösterilir). */
export async function login(name: string, password: string): Promise<Account> {
  const r = await api<AuthResult>('POST', '/login', { name: cleanName(name), pass: await clientHash(name, password) });
  setSession(r.token, r.account);
  adoptLegacy(r.account);
  return r.account;
}

/** Adrese doğrulama kodu gönder. Hesap açarken ad da verilir: alınmışsa kod gönderilmeden hata döner. */
export async function requestEmailCode(email: string, name?: string): Promise<void> {
  await api('POST', '/email/code', { email, name: name === undefined ? undefined : cleanName(name), lang: LANG });
}

/** Yeni hesap (adres koduyla doğrulanır); kurtarma kodu bir kez döner (oyuncuya gösterilmeli). */
export async function register(name: string, password: string, email: string, news: boolean, code: string): Promise<{ account: Account; recoveryCode: string }> {
  const r = await api<AuthResult>('POST', '/register', { name: cleanName(name), pass: await clientHash(name, password), email, code, accepted: true, news, lang: LANG });
  setSession(r.token, r.account);
  adoptLegacy(r.account);
  return { account: r.account, recoveryCode: r.recoveryCode ?? '' };
}

/** Şifremi unuttum: kurtarma koduyla yeni şifre; yeni kurtarma kodu döner. */
export async function recoverAccount(name: string, code: string, password: string): Promise<{ account: Account; recoveryCode: string }> {
  const r = await api<AuthResult>('POST', '/recover', { name: cleanName(name), code, pass: await clientHash(name, password) });
  setSession(r.token, r.account);
  adoptLegacy(r.account);
  return { account: r.account, recoveryCode: r.recoveryCode ?? '' };
}

export type StatsRow = Record<'kills' | 'wins' | 'earned' | 'peak' | 'play_sec', number>;

export interface Profile {
  account: Account;
  all: StatsRow | null;
  week: StatsRow | null;
  /** Tüm zamanlar sırası (ölçüt başına). */
  ranks: StatsRow | null;
  saves: number;
  email: string | null;
  /** Yenilik e-postası izni. */
  news: boolean;
  /** Gizlilik ve KVKK metinleri kabul edildi mi. */
  accepted: boolean;
  /** Skorlar herkese açık tabloda görünür mü. */
  scorePublic: boolean;
  /** Bağlantı yok: son bilinen profil (bu cihazda saklanan) gösteriliyor. */
  offline?: boolean;
  /** İnceleme istenen geri bildirimler (en yeni 20; metnin başı). */
  feedback?: FeedbackItem[];
  /** Harita başına skorlar (2026-12-03; haritası bilinen harekâtlardan) ve sayılan bütün harekâtlar. Eski sunucu göndermez. */
  maps?: MapStats[];
  campaigns?: number;
  /** Ülke başına oynama (2026-12-10; ülkesi bilinen harekâtlar, en çok oynanan önce) ve en çok uçurulan uçaklar. Eski sunucu göndermez. */
  nations?: NationStats[];
  aircraft?: AircraftStats[];
  /** Sandbox harekâtları (2026-12-15): öbür skorlardan ayrı. Hiç oynanmadıysa ve eski sunucuda yok. */
  sandbox?: SandboxStats;
  /** Bağlı Discord hesabı (2026-12-31; migration 0027); bağlı değilse null, sunucu bilmiyorsa yok (satır çizilmez). */
  discord?: DiscordLink | null;
}

export interface FeedbackItem {
  id: number;
  kind: FeedbackKind;
  text: string;
  status: FeedbackStatus;
  points: number;
  created: number;
  updated: number;
  /** Geliştiricinin notu (ör. reddetme nedeni). */
  note?: string | null;
}

/** Son açılan profil (internetsizken gösterilir). */
const PROFILE_KEY = 'warsim.profile.v1';

export async function fetchProfile(): Promise<Profile> {
  try {
    const p = await accountApi<Profile>('GET', '/profile');
    try {
      // E-posta saklanmaz (internetsizken gösterilmez)
      localStorage.setItem(PROFILE_KEY, JSON.stringify({ ...p, email: null }));
    } catch {
      /* depolama kapalı */
    }
    return p;
  } catch (e) {
    const acc = currentAccount();
    if (!(e instanceof ApiError && e.code === 'offline') || !acc) throw e;
    // İnternetsiz: bu hesabın son bilinen profili; hiç açılmadıysa boş skorlarla
    let cached: Profile | null = null;
    try {
      const raw = localStorage.getItem(PROFILE_KEY);
      cached = raw ? (JSON.parse(raw) as Profile) : null;
    } catch {
      cached = null;
    }
    if (cached && cached.account?.key === acc.key) return { ...cached, offline: true };
    return { account: acc, all: null, week: null, ranks: null, saves: 0, email: null, news: false, accepted: true, scorePublic: true, offline: true };
  }
}

/** E-posta ekle ya da değiştir (yeni adres için kod gerekir), yenilik iznini ayarla (metin onayı arayüzde alınır). */
/** Skorların herkese açık tabloda görünüp görünmeyeceği. */
export async function saveScorePublic(on: boolean): Promise<void> {
  await api('PATCH', '/me', { scorePublic: on });
}

/** Discord bağlama kodu (Profil → Discord): 10 dakika geçerli, yenisi eskisini siler. */
export const discordCode = (): Promise<{ code: string; expires: number }> => api('POST', '/discord/code');

/** Bağlı Discord hesabı; değilse null (kod gösterilirken arada bir sorulur). */
export const discordStatus = async (): Promise<DiscordLink | null> => (await api<{ link: DiscordLink | null }>('GET', '/discord')).link;

/** Discord bağlantısını kaldırır. */
export async function discordUnlink(): Promise<void> {
  await api('DELETE', '/discord');
}

export async function saveEmail(email: string, news: boolean, code?: string): Promise<{ email: string; news: boolean }> {
  return accountApi<{ account: Account; email: string; news: boolean }>('POST', '/email', { email, code, accepted: true, news });
}

/** Hesabı kalıcı olarak sil (şifreyle); bu cihazdaki kopyalar da silinir, oturum kapanır. */
export async function deleteAccount(password: string): Promise<void> {
  const acc = currentAccount();
  if (!acc) throw new ApiError('no_session', 401);
  await api('DELETE', '/me', { pass: await clientHash(acc.name, password) });
  for (const m of await localList(acc.key).catch(() => [] as SaveMeta[])) await localDelete(m.id).catch(() => {});
  try {
    // Eski e-posta erteleme kaydı (artık okunmuyor) kalmasın; profilin kopyası ve gönderilmemiş skorlar da silinir
    localStorage.removeItem('warsim.emailLater.' + acc.key);
    const raw = localStorage.getItem(PROFILE_KEY);
    if (raw && (JSON.parse(raw) as Profile).account?.key === acc.key) localStorage.removeItem(PROFILE_KEY);
    dropAccountStats(acc.key);
    localStorage.removeItem(LOOKS_KEY);
    const quests = JSON.parse(localStorage.getItem(QUESTS_KEY) ?? 'null') as { who?: string } | null;
    if (quests?.who === `${acc.key}:${acc.created}`) localStorage.removeItem(QUESTS_KEY);
  } catch {
    /* depolama kapalı */
  }
  setAccount(null, null);
}

/** Şifre değiştir (mevcut şifreyle); öbür cihazlardaki oturumlar kapanır. */
export async function changePassword(oldPass: string, newPass: string): Promise<void> {
  const acc = currentAccount();
  if (!acc) throw new ApiError('no_session', 401);
  await api('POST', '/password', { old: await clientHash(acc.name, oldPass), pass: await clientHash(acc.name, newPass) });
}

export function logout(): void {
  if (authToken()) void api('POST', '/logout', undefined, { keepalive: true }).catch(() => {});
  cleanupBy = null;
  setAccount(null, null);
}

/** Eski (şifresiz) sürümden kalan, bu tarayıcıdaki hesap adı: sahibi şifre belirlesin diye ana menü sorar. */
export function legacyAccountName(): string | null {
  if (currentAccount()) return null;
  try {
    const key = localStorage.getItem(LEGACY_SESSION_KEY);
    if (!key) return null;
    const list = JSON.parse(localStorage.getItem(LEGACY_ACC_KEY) ?? '[]') as { name: string; key: string }[];
    return list.find((a) => a.key === key)?.name ?? null;
  } catch {
    return null;
  }
}

/** Eski hesabın (bu tarayıcıda açık olanın) kayıtları yeni hesaba geçer (ad değişmiş olabilir); eski oturum kapanır. */
function adoptLegacy(acc: Account): void {
  let oldKey: string | null = null;
  try {
    oldKey = localStorage.getItem(LEGACY_SESSION_KEY);
    localStorage.removeItem(LEGACY_SESSION_KEY);
  } catch {
    return;
  }
  const keys = new Set([acc.key]);
  if (oldKey) keys.add(oldKey);
  void rekeyLocal(keys, acc.key).catch(() => {});
}

/**
 * Eski hesaba e-posta sorulacak mı: hesapta adres yoksa her girişte (oyun açılınca ve giriş yapınca), adres bağlanana
 * kadar. Ertelenmez (2026-11-10 kararı; önceden kapatınca 7 gün sorulmuyordu, eski `warsim.emailLater.*` anahtarları artık
 * okunmuyor).
 */
export function shouldAskEmail(): boolean {
  return currentAccount()?.hasEmail === false;
}

/** Hesap bu haberi okudu mu. Hesabı olmayan için okundu bilgisi tutulmaz: null. */
export function newsSeenByAccount(id: string): boolean | null {
  const acc = currentAccount();
  return acc ? !!acc.newsSeen?.includes(id) : null;
}

/** Haber okundu: hesaba yazılır, başka cihazda da işaret kalkar. Misafirde bir şey yapmaz. */
export function markNewsSeen(id: string): void {
  const acc = currentAccount();
  if (!acc || acc.newsSeen?.includes(id)) return;
  acc.newsSeen = [...(acc.newsSeen ?? []), id];
  storeAuth(authToken(), acc);
  void api('PATCH', '/me', { newsSeen: id }).catch(() => {});
}

/** Teşekkür penceresi gösterildi mi: hesapta haber izinde (başka cihazda da), misafirde bu tarayıcıda. */
const THANKS_KEY = 'warsim.tesekkur';
export function thanksShown(id = 'tesekkur-6s'): boolean {
  const acc = currentAccount();
  if (acc) return !!acc.newsSeen?.includes(id);
  try {
    return localStorage.getItem(THANKS_KEY) === '1';
  } catch {
    return false;
  }
}

export function markThanksShown(id = 'tesekkur-6s'): void {
  if (currentAccount()) {
    markNewsSeen(id);
    return;
  }
  try {
    localStorage.setItem(THANKS_KEY, '1');
  } catch {
    /* yazılamıyor */
  }
}

/** Misafirin "Bir daha sorma" tercihi (bu tarayıcıda). */
const TUTORIAL_OFF_KEY = 'warsim.tutorial.off';

/** Öğretici sorulmayacak mı: hesap açıksa hesabın tercihi, değilse bu tarayıcınınki. */
export function tutorialPromptOff(): boolean {
  const acc = currentAccount();
  if (acc) return !!acc.noTutorial;
  try {
    return localStorage.getItem(TUTORIAL_OFF_KEY) === '1';
  } catch {
    return false;
  }
}

export function setTutorialPromptOff(off: boolean): void {
  const acc = currentAccount();
  if (acc) {
    if (off) acc.noTutorial = true;
    else delete acc.noTutorial;
    storeAuth(authToken(), acc);
    void api('PATCH', '/me', { noTutorial: off }).catch(() => {});
    return;
  }
  try {
    if (off) localStorage.setItem(TUTORIAL_OFF_KEY, '1');
    else localStorage.removeItem(TUTORIAL_OFF_KEY);
  } catch {
    /* depolama kapalı: yalnız bu oturum */
  }
}

// ---------------------------------------------------------------- yerel önbellek (IndexedDB)

let dbp: Promise<IDBDatabase> | null = null;

function db(): Promise<IDBDatabase> {
  if (!dbp) {
    dbp = new Promise((resolve, reject) => {
      const req = indexedDB.open(DB_NAME, DB_VERSION);
      req.onupgradeneeded = () => {
        const d = req.result;
        if (!d.objectStoreNames.contains('saves')) d.createObjectStore('saves', { keyPath: 'id' }).createIndex('account', 'account');
        if (!d.objectStoreNames.contains('blobs')) d.createObjectStore('blobs');
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => {
        dbp = null;
        reject(req.error ?? new Error(L('Kayıt deposu açılamadı', 'Could not open save storage')));
      };
    });
  }
  return dbp;
}

function done(tx: IDBTransaction): Promise<void> {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error ?? new Error(L('Kayıt işlemi başarısız', 'Save operation failed')));
    tx.onabort = () => reject(tx.error ?? new Error(L('Kayıt işlemi iptal edildi', 'Save operation was aborted')));
  });
}

function request<T>(r: IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error ?? new Error(L('Kayıt okunamadı', 'Could not read the save')));
  });
}

async function localList(account: string): Promise<SaveMeta[]> {
  const d = await db();
  const tx = d.transaction('saves', 'readonly');
  return request(tx.objectStore('saves').index('account').getAll(account) as IDBRequest<SaveMeta[]>);
}

async function localPut(meta: SaveMeta, json: string | null): Promise<void> {
  const d = await db();
  const tx = d.transaction(['saves', 'blobs'], 'readwrite');
  tx.objectStore('saves').put(meta);
  if (json !== null) tx.objectStore('blobs').put(json, meta.id);
  await done(tx);
}

async function localBlob(id: string): Promise<string | undefined> {
  const d = await db();
  const tx = d.transaction('blobs', 'readonly');
  return request(tx.objectStore('blobs').get(id) as IDBRequest<string | undefined>);
}

async function localDelete(id: string): Promise<void> {
  const d = await db();
  const tx = d.transaction(['saves', 'blobs'], 'readwrite');
  tx.objectStore('saves').delete(id);
  tx.objectStore('blobs').delete(id);
  await done(tx);
}

/** Eski hesap anahtarlarının yerel kayıtları yeni hesaba geçer (buluta yüklenmeyi bekler). */
async function rekeyLocal(keys: Set<string>, to: string): Promise<void> {
  for (const k of keys) {
    if (k === to) continue;
    for (const m of await localList(k)) await localPut({ ...m, account: to, synced: false }, null);
  }
}

/** Sunucuya uygun kimlik (eski kayıtların kimliğinde hesap adı vardı: Türkçe harf, boşluk). */
const newSaveId = (): string => `s${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}`;
const cloudId = (id: string): boolean => /^[\w:.-]{1,120}$/.test(id);

// ---------------------------------------------------------------- kayıtlar

async function upload(meta: SaveMeta, json: string): Promise<void> {
  const { synced: _s, pending: _p, ...clean } = meta;
  await api('PUT', `/saves/${encodeURIComponent(meta.id)}`, { meta: clean, data: await gzip(json) });
}

/** Bu cihazda bekleyen (buluta yüklenmemiş) kayıtları yükle. Bağlantı yoksa sessizce bekler. */
export async function syncPending(account: string): Promise<void> {
  for (const m of await localList(account)) {
    if (m.synced) continue;
    const json = await localBlob(m.id);
    if (!json) continue;
    let meta = m;
    if (!cloudId(m.id)) {
      meta = { ...m, id: newSaveId() };
      await localPut({ ...meta, synced: false }, json);
      await localDelete(m.id);
    }
    try {
      await upload(meta, json);
    } catch (e) {
      // Sınıra takılan (çok büyük, çok fazla) kayıt bu cihazda kalır; bağlantı yoksa sonra yeniden denenir
      if (e instanceof ApiError && (e.code === 'offline' || e.code === 'no_session' || e.code === 'server')) return;
      continue;
    }
    await localPut({ ...meta, synced: true }, null);
  }
}

let cleanupBy: number | null = null;

/** Fazla kayıtların sunucuda silineceği an; son listeye göre. Yoksa null. */
export function savesCleanupBy(): number | null {
  return cleanupBy;
}

/**
 * Hesabın etkin destekçi seviyesi (0–3): kurucu seviyesi ile süresi dolmamış aboneliğin büyüğü (shared.ts tierOf). Abonelik
 * oyun açıkken biterse sunucuya sormadan da düşer. Eski sunucu yanıtında (founder yok) sunucunun rozeti.
 */
export function accountTier(acc: Account | null = currentAccount(), now = Date.now()): Tier {
  if (!acc) return 0;
  if (acc.founder === undefined) return tierOf(acc.badge ?? 0, 0, 0);
  return tierOf(acc.founder, acc.sub?.level ?? 0, acc.sub?.until ?? 0, now);
}

/** Kalıcı seviye: tek seferlik ödemelerin toplamından (0: yok). */
export const founderTier = (acc: Account | null = currentAccount()): number => acc?.founder ?? 0;

/** Kurucu destekçi rozeti (abonelikten önce ödeyenler); eski sunucu yanıtında kalıcı seviyesi olan herkes (o zaman hepsi öyleydi). */
export const isFounder = (acc: Account | null = currentAccount()): boolean => acc?.pioneer ?? (acc?.founder ?? 0) > 0;

/** Hesabın kayıt yeri sayısı (etkin seviyeden; giriş yoksa temel sayı). */
export function saveSlotCount(): number {
  const acc = currentAccount();
  if (!acc) return SAVE_SLOTS_BASE;
  if (acc.founder === undefined) return acc.slots ?? SAVE_SLOTS_BASE;
  // Kiralık yer (kaplumbağa) süresi dolana dek bir yer daha
  return slotsFor(accountTier(acc)) + (rentActive(acc.rentUntil) ? RENT_SLOTS : 0);
}

/** Hesabın tutabileceği kayıt sayısı: yer sayısının dışındaki kayıtlar bu sayıya kadar "eski yer" (shared.ts keepFor). */
export function saveKeepCount(): number {
  const acc = currentAccount();
  if (!acc) return SAVE_SLOTS_BASE;
  const tier = accountTier(acc);
  return keepFor(acc.created, tier, Math.max(acc.peak ?? 0, tier), !!acc.rentEver);
}

/** Zümrüt Kaplumbağa bakiyesi (giriş yoksa 0). */
export const turtleBalance = (acc: Account | null = currentAccount()): number => acc?.turtles ?? 0;

/** Kaplumbağa satışının durumu: açık mı, ödemeler deneme mi. */
export interface TurtleSales {
  ready: boolean;
  test: boolean;
  /** Oyuncunun ülkesindeki fiyatlar (paranın yüzde biri) ve verginin yeri (shared.ts turtleMarket, turtleTax). */
  currency: string;
  prices: Readonly<Record<TurtlePackId, number>>;
  tax: TurtleTax;
}
let sales: Promise<TurtleSales> | null = null;
/** Sayfa başına bir kez sorulur (bağlantı yoksa sonraki açılışta yeniden). */
export function turtleSales(): Promise<TurtleSales> {
  sales ??= api<TurtleSales>('GET', '/turtles').catch((e: unknown) => {
    sales = null;
    throw e;
  });
  return sales;
}

/** Kaplumbağa paketi: Xsolla'daki ödeme sayfasının adresi. Kaplumbağalar ödeme onaylanınca hesaba eklenir (refreshSession getirir). */
export async function buyTurtles(pack: TurtlePackId): Promise<string> {
  return (await api<{ url: string }>('POST', '/turtles/buy', { pack, lang: LANG })).url;
}

/**
 * Kaplumbağa harca (n hangar anahtarı ya da kiralık kayıt yeri). Görünen bakiye de gider: hesaptaki farklıysa hiçbir şey alınmaz,
 * güncel hesap gelir ('balance_stale'); böylece yanıtı kaybolan alım ikinci dokunuşta yinelenmez.
 */
export async function spendTurtles(item: TurtleItem, n = 1): Promise<void> {
  await accountApi<{ account: Account }>('POST', '/turtles/spend', { item, n, balance: turtleBalance() });
}

/** Günlük mağazanın bedava yenilemesi (günde bir): hesaptaki güne yazılır. */
export async function rollShop(day: number): Promise<void> {
  await accountApi<{ account: Account }>('POST', '/shop/roll', { day });
}

/** Hesabın kayıtları, en yenisi önce: bulut + bu cihazda bekleyenler. Bağlantı yoksa yalnız bu cihazdakiler. */
export async function listSaves(account: string): Promise<SaveMeta[]> {
  let local = await localList(account).catch(() => [] as SaveMeta[]);
  let cloud: SaveMeta[] | null = null;
  try {
    await syncPending(account);
    local = await localList(account);
    const r = await api<{ saves: SaveMeta[]; cleanupBy?: number | null; slots?: number }>('GET', '/saves');
    cloud = r.saves;
    cleanupBy = r.cleanupBy ?? null;
    const acc = currentAccount();
    if (acc && r.slots && acc.slots !== r.slots) {
      acc.slots = r.slots;
      storeAuth(authToken(), acc);
    }
  } catch {
    cloud = null;
  }
  if (!cloud) return local.map((m) => ({ ...m, pending: !m.synced })).sort((a, b) => b.created - a.created);
  const ids = new Set(cloud.map((m) => m.id));
  // Bulutta olmayan ama yüklenmiş görünen yerel kopya başka cihazda silinmiş ya da elenmiş (eski otomatik): önbellekten çıkar
  for (const m of local) if (m.synced && !ids.has(m.id)) void localDelete(m.id).catch(() => {});
  const pending = local.filter((m) => !m.synced && !ids.has(m.id)).map((m) => ({ ...m, pending: true }));
  return [...cloud, ...pending].sort((a, b) => b.created - a.created);
}

/**
 * Kaydet: önce bu cihaza, sonra buluta; o yerdeki önceki kayıt (elle ya da otomatik) silinir. cloud: buluta yüklendi mi
 * (yoksa bağlanınca yüklenir).
 */
export async function writeSave(account: string, title: string, kind: SaveKind, data: SaveData, slot: number): Promise<{ meta: SaveMeta; cloud: boolean }> {
  const me = data.teams[data.playerTeam];
  const meta: SaveMeta = {
    id: newSaveId(),
    account, title, kind, created: Date.now(), gameTime: data.playTime ?? data.time, playerName: data.playerName,
    enemies: data.setup?.enemies ?? Math.max(0, data.teams.length - 1), money: Math.round(me?.money ?? 0),
    structures: data.structures.filter((s) => s.team === data.playerTeam && s.hp > 0).length,
    mapId: data.mapId, mapSize: data.mapSize, v: data.v, slot, ...(data.campaign ? { campaign: data.campaign } : {}),
    ...(me?.sandbox ? { sandbox: true as const } : {}),
  };
  const json = JSON.stringify(data);
  await localPut({ ...meta, synced: false }, json);
  for (const m of await localList(account)) if (m.slot === slot && m.id !== meta.id) await localDelete(m.id);
  try {
    await upload(meta, json);
  } catch (e) {
    // Yer yok (yer sayısı başka cihazda azalmış): bu cihazda da bekletilmez
    if (e instanceof ApiError && e.code === 'no_slot') await localDelete(meta.id).catch(() => {});
    if (e instanceof ApiError && (e.code === 'too_big' || e.code === 'too_many' || e.code === 'no_slot')) throw e;
    return { meta, cloud: false };
  }
  await localPut({ ...meta, synced: true }, null);
  return { meta, cloud: true };
}

export async function readSave(id: string): Promise<SaveData> {
  const cached = await localBlob(id).catch(() => undefined);
  if (cached) return JSON.parse(cached) as SaveData;
  const r = await api<{ meta: SaveMeta; data: string }>('GET', `/saves/${encodeURIComponent(id)}`);
  const json = await gunzip(r.data);
  await localPut({ ...r.meta, synced: true }, json).catch(() => {});
  return JSON.parse(json) as SaveData;
}

/** Kimliği listede yazmayan kayıtların harekâtı (bu oturumda okunanlar; liste her yenilendiğinde yeniden okunmasın). */
const knownCampaigns = new Map<string, string>();

/**
 * Kimliği yazılmamış (2026-12-12'den önceki) kayıtların harekâtını kaydın içinden okuyup listeye yazar. Okunamayan (bağlantı yok)
 * kayıt olduğu gibi kalır.
 */
export async function knowCampaigns(metas: SaveMeta[]): Promise<void> {
  for (const m of metas) {
    if (m.campaign) continue;
    let c = knownCampaigns.get(m.id);
    if (!c) {
      const d = await readSave(m.id).catch(() => null);
      if (!d) continue;
      c = d.campaign ?? legacyCampaign(m.id);
      knownCampaigns.set(m.id, c);
    }
    m.campaign = c;
  }
}

export async function deleteSave(id: string): Promise<void> {
  if (cloudId(id)) {
    try {
      await api('DELETE', `/saves/${encodeURIComponent(id)}`);
    } catch (e) {
      // Bulutta hiç olmayan (bekleyen) kayıt yalnız bu cihazdan silinir
      if (!(e instanceof ApiError && e.code === 'no_save')) throw e;
    }
  }
  await localDelete(id);
}
