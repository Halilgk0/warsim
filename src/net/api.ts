// Sunucuyla konuşma (worker/index.ts): istek, oturum belirteci, şifrenin tarayıcıda özetlenmesi, hata iletileri.
// Sunucu aynı adreste /api altında (Cloudflare). Sunucu yoksa (itch.io paketi, bağlantı yok) hesap işlemleri anlaşılır
// bir iletiyle başarısız olur; misafir oyun etkilenmez.

import { L } from '../i18n';
import { EARLY } from '../edition';
import { CLIENT_HASH_ITER, clientSalt, nameKey } from './shared';

/** Eski adres (Vercel). Orada sunucu yok: hesaplar warsimbox.com'daki sunucuya gider, menü yeni adresi duyurur. */
export const OLD_SITE = typeof location !== 'undefined' && location.hostname === 'warsimbox.vercel.app';
export const NEW_SITE = 'https://warsimbox.com/';

const BASE = (import.meta.env.VITE_API as string | undefined) ?? (OLD_SITE ? `${NEW_SITE}api` : '/api');
const TIMEOUT_MS = 15000;

/** Sunucunun hata kodu ve kullanıcıya gösterilecek ileti. */
export class ApiError extends Error {
  constructor(readonly code: string, readonly status: number, readonly extra: Record<string, unknown> = {}) {
    super(apiMessage(code, extra));
  }
}

export function apiMessage(code: string, extra: Record<string, unknown> = {}): string {
  switch (code) {
    case 'name_short': return L('Ad en az 2 karakter olmalı', 'The name must be at least 2 characters');
    case 'name_chars': return L('Adda yalnız harf, rakam, boşluk, - _ . olabilir', 'Only letters, digits, spaces, - _ . are allowed');
    case 'taken': return L('Bu ad alınmış; başka bir ad seç', 'This name is taken; choose another one');
    case 'email_bad': return L('E-posta adresini kontrol et (ör. ad@ornek.com)', 'Check your email address (e.g. name@example.com)');
    case 'need_account': return L('Görüş ve öneri göndermek için giriş yap', 'Log in to send feedback and suggestions');
    case 'need_email': return L('Hata raporu ve öneri göndermek için hesabına e-posta ekle', 'Add an email to your account to send bug reports and suggestions');
    case 'feedback_empty': return L('Göndermeden önce mesajını yaz', 'Write your message before sending');
    case 'not_enough_turtles': {
      const need = Number(extra.need ?? 0);
      const have = Number(extra.have ?? 0);
      return L(`Kaplumbağan yetmiyor: ${need.toLocaleString('tr-TR')} gerekiyor, ${have.toLocaleString('tr-TR')} var`, `Not enough turtles: you need ${need.toLocaleString('en-GB')} and have ${have.toLocaleString('en-GB')}`);
    }
    case 'turtles_off': return L('Kaplumbağa satışı şu an kapalı; biraz sonra tekrar dene', 'Turtles are not on sale right now; try again later');
    case 'balance_stale': return L('Hesabın az önce değişti ve yenilendi; hiçbir şey alınmadı, istiyorsan yeniden dokun', 'Your account had just changed and was refreshed; nothing was bought, tap again if you still want it');
    case 'not_enough_keys': return L(`Anahtarın yetmiyor: ${extra.need ?? 0} gerekiyor, ${extra.have ?? 0} var`, `Not enough keys: you need ${extra.need ?? 0} and have ${extra.have ?? 0}`);
    case 'offer_gone': return L('Vitrin değişti: bu görünüm artık orada değil. Anahtarın gitmedi.', 'The display has changed and this look is no longer there. No keys were spent.');
    case 'bad_look': return L('Bu görünüm bulunamadı; sayfayı yenileyip tekrar dene', 'This look was not found; reload the page and try again');
    case 'bad_pack': case 'bad_item': return L('Bu ürün bulunamadı', 'This item was not found');
    case 'bad_price': return L('Fiyat 0 ile 1.000.000 arasında bir sayı olmalı', 'The price must be a number between 0 and 1,000,000');
    case 'feedback_limit': return L('Günlük geri bildirim hakkın doldu; 24 saat sonra tekrar dene', "You've used today's feedback limit; try again in 24 hours");
    case 'discord_limit': return L('Çok fazla kod istedin; bir saat sonra tekrar dene', 'You asked for too many codes; try again in an hour');
    case 'email_taken': return L('Bu e-posta başka bir hesapta kayıtlı; o hesapla giriş yap ya da başka bir adres yaz', 'This email is already on another account; log in to it or enter another address');
    case 'code_wrong': {
      const left = Number(extra.left ?? 0);
      return L(`Kod yanlış (${left} deneme hakkın kaldı)`, `Wrong code (${left} ${left === 1 ? 'try' : 'tries'} left)`);
    }
    case 'code_expired': return L('Bu kodun süresi doldu; yeni kod iste', 'This code is no longer valid; request a new one');
    case 'mail_wait': {
      const s = Number(extra.wait ?? 60);
      return L(`Yeni kod için ${s} saniye bekle`, `Wait ${s} seconds for a new code`);
    }
    case 'mail_limit': return L('Çok fazla kod istendi; daha sonra tekrar dene', 'Too many codes requested; try again later');
    case 'mail_off':
    case 'mail_failed': return L('Kod şu an gönderilemedi; biraz sonra tekrar dene', 'Could not send the code right now; try again later');
    case 'not_accepted': return L('Devam etmek için Gizlilik Politikası’nı ve KVKK metnini kabul etmelisin', 'To continue, accept the Privacy Policy and the KVKK notice');
    case 'no_account': return L('Bu adla bir hesap yok', 'There is no account with this name');
    case 'wrong': {
      const left = Number(extra.left ?? 0);
      return L(`Şifre ya da kod yanlış (${left} deneme hakkın kaldı)`, `Wrong password or code (${left} ${left === 1 ? 'try' : 'tries'} left)`);
    }
    case 'locked': {
      const min = Math.max(1, Math.ceil((Number(extra.until ?? 0) - Date.now()) / 60000));
      return L(`Çok fazla yanlış deneme; ${min} dakika sonra tekrar dene`, `Too many wrong attempts; try again in ${min} min`);
    }
    case 'no_session': return L('Oturumun kapanmış; yeniden giriş yap', 'Your session has ended; please log in again');
    case 'too_big': return L('Kayıt çok büyük', 'The save is too large');
    case 'too_many': return L('Kayıt sınırı (30) doldu; eski bir kaydı sil', 'Save limit (30) reached; delete an old save');
    case 'no_player': return L('Bu profil açılamıyor: oyuncu skorlarını gizlemiş ya da hesabını silmiş olabilir', 'This profile cannot be opened: the player may have hidden their scores or deleted their account');
    case 'no_save': return L('Kayıt bulunamadı', 'Save not found');
    case 'no_slot': return L('Boş kayıt yeri yok; birini silip yer aç', 'No free save slot; delete one to make room');
    case 'support_off': return L('Destekçi paketi şu an alınamıyor; biraz sonra tekrar dene', 'The supporter pack is not available right now; try again later');
    case 'bad_amount':
    case 'bad_level': return L('Geçersiz seviye; sayfayı yenileyip tekrar dene', 'Invalid level; reload the page and try again');
    case 'have_level': return L('Bu seviye zaten sende', 'You already have this level');
    case 'no_sub': return L('Hesabında yönetilecek bir ödeme yok', 'There is no payment to manage on your account');
    case 'support_limit': return L('Çok fazla deneme; biraz sonra tekrar dene', 'Too many attempts; try again later');
    case 'turtles_failed':
    case 'support_failed': return L('Ödeme sayfası açılamadı; biraz sonra tekrar dene', 'Could not open the payment page; try again later');
    case 'need_tier': return L('Erken erişim 3. seviye destekçilere açık', 'Early access is open to level 3 supporters');
    case 'poll_over': return L('Oylama bitti', 'Voting has ended');
    case 'poll_locked': return L('Oy vermiştin; verilen oylar artık değiştirilemiyor', 'You already voted; votes can no longer be changed');
    case 'poll_limit': return L('Oyunu çok sık değiştirdin; bir saat sonra tekrar dene', 'You changed your vote too often; try again in an hour');
    case 'bad_quest':
    case 'no_quest': return L('Bu görevin günü geçti', 'This quest has expired');
    case 'quest_open': return L('Görev henüz bitmedi', 'This quest is not finished yet');
    case 'quest_done': return L('Biten görev değiştirilemez', 'A finished quest cannot be changed');
    case 'reroll_used': return L('Bugünkü görev değiştirme hakkını kullandın; yarın yenilenir', "You've used today's quest change; it resets tomorrow");
    case 'reroll_none': return L('Bu görevin yerine verilecek başka görev yok', 'There is no other quest to swap this one for');
    // Arkadaşlar ve özel odalar (2026-12-20, çok oyunculu)
    case 'search_limit': return L('Çok hızlı arıyorsun; biraz bekleyip tekrar dene', 'You are searching too fast; wait a moment and try again');
    case 'bad_tag': return L('Etiket 6 karakterdir: harf ve rakam (ör. 7PT7GN)', 'A tag has 6 characters, letters and digits (e.g. 7PT7GN)');
    case 'no_tag': return L('Bu etiketle bir oyuncu yok', 'No player has this tag');
    case 'friend_self': return L('Kendini arkadaş ekleyemezsin', 'You cannot add yourself as a friend');
    case 'friends_full': return L('Arkadaş sınırı (100) doldu', 'The friend limit (100) is reached');
    case 'requests_full': return L('Yanıt bekleyen 30 isteğin var; önce bazılarını geri al', 'You have 30 requests waiting for an answer; cancel some first');
    case 'friend_limit': return L('Bir saatte çok fazla istek gönderdin; sonra tekrar dene', 'You sent too many requests this hour; try again later');
    case 'you_blocked': return L('Bu oyuncuyu engelledin; önce engeli kaldır', 'You blocked this player; unblock them first');
    case 'blocks_full': return L('Engel sınırı (200) doldu', 'The block limit (200) is reached');
    case 'report_limit': return L('Bu oyuncuyu bugün zaten bildirdin ya da günlük bildirim sınırın doldu', 'You already reported this player today or reached the daily report limit');
    case 'not_friend': return L('Odaya yalnız arkadaşlarını çağırabilirsin', 'You can only invite your friends to a room');
    case 'not_host': return L('Bunu yalnız odayı kuran yapabilir', 'Only the player who created the room can do this');
    case 'room_started': return L('Oyun başladı: odaya yeni oyuncu girmiyor', 'The game has started; no new players can join');
    case 'room_full': return L('Oda dolu', 'The room is full');
    case 'invite_limit': return L('Bu odaya çok fazla davet gönderildi', 'Too many invites have been sent for this room');
    case 'not_invited': return L('Bu odaya davetin yok', 'You have no invite to this room');
    case 'rooms_full':
    case 'room_slots_full': return L('Çok oyunculu oda yerlerin dolu: Kayıtlar sekmesinden bir odayı sil', 'Your multiplayer room slots are full: delete a room in the Saves tab');
    case 'bad_seats':
    case 'seats_low': return L('Oyuncu sayısı 2 ile 5 arasında ve odadakilerden az olmamalı', 'The player count must be 2 to 5 and not less than the players already in the room');
    case 'bad_name': return L('Oda adını yaz', 'Enter a room name');
    case 'not_member': return L('Bu odanın üyesi değilsin', 'You are not a member of this room');
    case 'no_room': return L('Oda bulunamadı: kuran silmiş olabilir', 'Room not found; its host may have deleted it');
    case 'bad_ticket':
    case 'need_websocket':
    case 'rooms_off': return L('Odaya bağlanılamadı; biraz sonra tekrar dene', 'Could not connect to the room; try again shortly');
    case 'seats_empty': return L('Bütün koltuklar dolu ve herkes odada olmalı', 'Every seat must be filled and everyone must be in the room');
    case 'not_ready': return L('Herkes hazır olmadan oyun başlamaz', 'The game cannot start until everyone is ready');
    case 'bad_start': return L('Oyun başlatılamadı; tekrar dene', 'Could not start the game; try again');
    case 'offline': return L('Sunucuya ulaşılamadı; bağlantını kontrol et', 'Could not reach the server; check your connection');
    case 'dev_api': return L('Yerel API sunucusu yanıt vermiyor: ikinci bir terminalde npm run serve çalıştır', 'The local API server is not responding: run npm run serve in a second terminal');
    default: return L('Sunucuda bir sorun oldu; biraz sonra tekrar dene', 'Something went wrong on the server; try again later');
  }
}

// ---------------------------------------------------------------- oturum

const AUTH_KEY = 'warsim.auth.v1';

let token: string | null = null;

export function authToken(): string | null {
  if (token) return token;
  try {
    const raw = localStorage.getItem(AUTH_KEY);
    token = raw ? (JSON.parse(raw) as { token?: string }).token ?? null : null;
  } catch {
    token = null;
  }
  return token;
}

/** Oturumu sakla (hesabın son bilinen hâliyle: sayfa açılır açılmaz ad görünsün). */
export function storeAuth(t: string | null, account: unknown = null): void {
  token = t;
  try {
    if (t) localStorage.setItem(AUTH_KEY, JSON.stringify({ token: t, account }));
    else localStorage.removeItem(AUTH_KEY);
  } catch {
    /* depolama kapalı: yalnız bu oturum */
  }
}

/**
 * Erken erişime geçiş (edition.ts): ana oyun yeni sekmede adresin sonuna #oturum=<belirteç> koyar (adres parçası sunucuya
 * gitmez). Belirteç saklanır, adres çubuğundan ve geçmişten hemen silinir; hesabın bilgisi açılışta /me ile gelir.
 */
function takeHandoff(): void {
  if (!EARLY || typeof location === 'undefined') return;
  const m = /^#oturum=([0-9a-f]{64})$/.exec(location.hash);
  if (!m) return;
  storeAuth(m[1], null);
  history.replaceState(history.state, '', location.pathname + location.search);
}
takeHandoff();

export function storedAccount<T>(): T | null {
  try {
    const raw = localStorage.getItem(AUTH_KEY);
    return raw ? ((JSON.parse(raw) as { account?: T }).account ?? null) : null;
  } catch {
    return null;
  }
}

// ---------------------------------------------------------------- istek

/** Sunucunun saati − cihazın saati (ms): yanıtların Date başlığından; bir dakikadan küçük fark sayılmaz. */
let skew = 0;
/** Sunucunun saatiyle şimdi: günün döndüğü an cihazın yanlış saatine bağlı kalmasın (günlük mağaza). */
export const serverNow = (): number => Date.now() + skew;

/** Sunucu adresinin tam hâli (oda bağlantısı: WebSocket; http → ws). */
export function apiSocketUrl(path: string): string {
  const u = new URL(`${BASE}${path}`, location.href);
  u.protocol = u.protocol === 'https:' ? 'wss:' : 'ws:';
  return u.href;
}

export async function api<T>(method: string, path: string, body?: unknown, opts: { keepalive?: boolean } = {}): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers['content-type'] = 'application/json';
  const t = authToken();
  if (t) headers.authorization = `Bearer ${t}`;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), TIMEOUT_MS);
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, {
      method, headers, body: body === undefined ? undefined : JSON.stringify(body), signal: ctrl.signal, keepalive: opts.keepalive,
    });
  } catch {
    throw new ApiError('offline', 0);
  } finally {
    clearTimeout(timer);
  }
  const at = Date.parse(res.headers.get('date') ?? '');
  if (at) skew = Math.abs(at - Date.now()) > 60000 ? at - Date.now() : 0;
  let data: Record<string, unknown> = {};
  try {
    data = (await res.json()) as Record<string, unknown>;
  } catch {
    // Sunucu yok (ör. yalnız dosya sunan bir adres): yanıt JSON değil. Geliştirmede Vite'ın vekili yerel API sunucusuna
    // (npm run serve, 8787) ulaşamayınca JSON'suz 500 döner: ne yapılacağı söylensin
    if (import.meta.env.DEV && res.status >= 500) throw new ApiError('dev_api', res.status);
    throw new ApiError(res.ok || res.status === 404 ? 'offline' : 'server', res.status);
  }
  if (!res.ok) throw new ApiError(String(data.error ?? 'server'), res.status, data);
  return data as T;
}

// ---------------------------------------------------------------- şifre

function hex(buf: ArrayBuffer): string {
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

/** Şifre tarayıcıda PBKDF2 ile uzatılır (~0,1–0,3 sn); sunucuya yalnız bu özet gider. */
export async function clientHash(name: string, password: string): Promise<string> {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits(
    { name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode(clientSalt(nameKey(name))), iterations: CLIENT_HASH_ITER }, key, 256,
  );
  return hex(bits);
}

// ---------------------------------------------------------------- sıkıştırma (kayıt verisi)

export async function gzip(text: string): Promise<string> {
  const stream = new Blob([text]).stream().pipeThrough(new CompressionStream('gzip'));
  return bytesToB64(new Uint8Array(await new Response(stream).arrayBuffer()));
}

export async function gunzip(b64: string): Promise<string> {
  const stream = new Blob([b64ToBytes(b64)]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Response(stream).text();
}

function bytesToB64(b: Uint8Array): string {
  let s = '';
  for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000));
  return btoa(s);
}

function b64ToBytes(s: string): Uint8Array<ArrayBuffer> {
  const bin = atob(s);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}
