// Arkadaşlar ve özel odalar (2026-12-20, çok oyunculu): tarayıcı ve sunucu (worker/) ortak kuralları ve yanıt biçimleri.
// DOM, i18n ve oyun kodu kullanmaz (sunucu da derler).

import { NATION_IDS, type PlayerBadges } from './shared';

// ---------------------------------------------------------------- oyuncu etiketi

/**
 * Oyuncu etiketi: 6 karakter, büyük harf ve rakam, en az bir harf ve bir rakam (kullanıcı kararı 2026-12-20). Sunucu verir; adla
 * birlikte benzersiz. Karışan karakterler yok: 0/O, 1/I/L (telefonda okunup yazılırken karışmasın).
 */
export const TAG_LEN = 6;
export const TAG_LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ';
export const TAG_DIGITS = '23456789';
export const TAG_CHARS = TAG_LETTERS + TAG_DIGITS;

/** Etikette istenmeyen harf dizileri (rastgele üretimde küfür ya da nefret simgesi çıkmasın). */
const TAG_BLOCK = ['FUCK', 'FUK', 'SHT', 'CUNT', 'DCK', 'DICK', 'COCK', 'PUSY', 'PUSSY', 'NAZ', 'KKK', 'SS', 'AMK', 'AMN', 'APTAL', 'GAY', 'PUT', 'GOT', 'YARAK', 'SKT', 'SKM', 'SKY', 'MK', 'PKK', 'XXX', 'SEX', 'SEKS', 'ANAN', 'PEZ'];

/** Aranan ya da yazılan metni etiket biçimine çevirir: büyük/küçük harf, boşluk, tire ve baştaki # fark etmez. */
export function normTag(s: string): string {
  return s.trim().replace(/^#/, '').replace(/[\s-]/g, '').replace(/[ıiİ]/g, 'I').toUpperCase();
}

/** Geçerli etiket biçimi mi (normTag'den sonra). */
export const isTag = (s: string): boolean =>
  s.length === TAG_LEN && [...s].every((c) => TAG_CHARS.includes(c)) && /[A-Z]/.test(s) && /\d/.test(s);

/** Yeni etiket. rand(n): [0, n) aralığında tam sayı (sunucuda crypto). Uygunsuz dizi çıkarsa yeniden üretilir. */
export function makeTag(rand: (n: number) => number): string {
  for (;;) {
    const s = Array.from({ length: TAG_LEN }, () => TAG_CHARS[rand(TAG_CHARS.length)]).join('');
    if (isTag(s) && !TAG_BLOCK.some((w) => s.includes(w))) return s;
  }
}

// ---------------------------------------------------------------- Discord bağlantısı

/**
 * Bağlama kodu (2026-12-31; Profil → Discord): etiketle aynı karakterler (karışan harf ve rakam yok), dörder dörder yazılır
 * ("K7PQ-2M9X"). Kısa süre geçerli, bir kez kullanılır; oyuncu onu Discord sunucusundaki bota yazar.
 */
export const DISCORD_CODE_LEN = 8;
export const DISCORD_CODE_MS = 10 * 60 * 1000;
export const makeDiscordCode = (rand: (n: number) => number): string => {
  const s = Array.from({ length: DISCORD_CODE_LEN }, () => TAG_CHARS[rand(TAG_CHARS.length)]).join('');
  return `${s.slice(0, 4)}-${s.slice(4)}`;
};
/** Yazılan kodu saklanan biçime çevirir (küçük harf, boşluk ve tire fark etmez); biçimi bozuksa null. */
export function normDiscordCode(s: string): string | null {
  const c = s.toUpperCase().replace(/[^A-Z0-9]/g, '');
  return c.length === DISCORD_CODE_LEN && [...c].every((x) => TAG_CHARS.includes(x)) ? `${c.slice(0, 4)}-${c.slice(4)}` : null;
}
/** Bağlı Discord hesabı (Profil). */
export interface DiscordLink { name: string; at: number }

// ---------------------------------------------------------------- arkadaşlar

/** Arkadaş sayısı ve yanıt bekleyen isteklerin sınırı (hesap başına). */
export const FRIENDS_MAX = 100;
export const FRIEND_REQUESTS_MAX = 30;
/** Engellenen oyuncu sınırı (hesap başına). */
export const BLOCKS_MAX = 200;
/** Oyuncuyu bildirme (2026-12-24): nedenler; hesap başına günde en çok bu kadar, aynı oyuncuyu günde bir kez. */
export const REPORT_REASONS = ['name', 'harass', 'cheat'] as const;
export type ReportReason = (typeof REPORT_REASONS)[number];
export const REPORTS_PER_DAY = 5;
/** Bu kadar süre içinde görülen hesap "çevrimiçi"; sunucu son görülme anını en çok bu sıklıkla yazar. */
export const ONLINE_MS = 10 * 60 * 1000;
export const SEEN_EVERY_MS = 4 * 60 * 1000;
/** Arama: en az iki karakter; adın başıyla arama en az üç karakterden. Sonuç sayısı. */
export const SEARCH_MIN = 2;
export const SEARCH_PREFIX_MIN = 3;
export const SEARCH_MAX = 8;

/** Oyuncuyla ilişkisi: arkadaş, istek gönderildi, istek geldi, kendisi, benim engellediğim, yok. */
export type FriendState = 'friend' | 'sent' | 'got' | 'self' | 'blocked' | 'none';

export interface FriendRow extends PlayerBadges {
  tag: string;
  name: string;
  /** Arkadaşlıktan ya da isteğin geldiği andan beri (ms). */
  at: number;
  online?: boolean;
  /** Yalnız arkadaşta: şu an bağlı olduğu oda (lobide ya da oyunda). */
  room?: FriendRoom;
}

/**
 * Arkadaşın şu an bağlı olduğu oda (arkadaş listesinde "Şu an lobide / oyunda", kullanıcı isteği 2026-12-20). join: bu hesap nasıl
 * girer: odanın üyesi ya da boş koltuklu açık oda ("Şimdi gir", doğrudan), oda ya da oyun dolu ama girebilir ("İzle": lobiye
 * izleyici olarak, oyuna giremez; oyun ancak bütün koltuklar dolunca başladığı için başlamış oyun hep doludur), kurucunun iznini
 * ister ("İzin iste"; izin verilince boş koltuk varsa oturur, yoksa izler).
 */
export interface FriendRoom {
  id: string;
  name: string;
  state: 'lobby' | 'play';
  members: number;
  seats: number;
  join: 'member' | 'open' | 'watch' | 'ask';
}

/** Oda sunucusu bağlı oyuncunun odasını en çok bu sıklıkla yazar (accounts.room_at); bundan eski kayıt sayılmaz. */
export const HERE_EVERY_MS = 2 * 60 * 1000;
export const HERE_MS = 5 * 60 * 1000;

export interface FoundPlayer extends PlayerBadges {
  tag: string;
  name: string;
  state: FriendState;
  online?: boolean;
}

/** Arkadaş penceresi: hesabın etiketi, arkadaşlar, gelen ve giden istekler, oda davetleri, engellediklerim. */
export interface FriendsReply {
  tag: string | null;
  friends: FriendRow[];
  incoming: FriendRow[];
  outgoing: FriendRow[];
  invites: RoomInvite[];
  /** Engellediğim oyuncular (migration 0023'süz sunucuda yok). */
  blocked?: FriendRow[];
}

// ---------------------------------------------------------------- özel odalar

/** Koltuk sayısı (kullanıcı kararı: en az 2, en çok 5 oyuncu; sayıyı kuran belirler). */
export const ROOM_SEATS_MIN = 2;
export const ROOM_SEATS_MAX = 5;
/** Oda adı uzunluğu; bir hesabın listesinde gösterilen en çok oda (yer sınırından önceki eski odalar için tavan). */
export const ROOM_NAME_MAX = 32;
export const ROOMS_MAX = 20;
/**
 * Çok oyunculu oda yerleri (kullanıcı kararı 2026-12-20): her oyuncuya 2, 2. ve 3. seviye destekçiye 3. Listesindeki (gizlemediği)
 * her oda bir yer tutar: kurduğu da katıldığı da. Kişisel kayıt yerlerinden ayrıdır.
 */
export const ROOM_SLOTS = 2;
export const roomSlotsFor = (tier: number): number => (tier >= 2 ? 3 : ROOM_SLOTS);
/** Oda sunucusunun yazdığı oyuncu sayısı bu kadar eskiyse sayılmaz (sunucu kapandıysa liste "0" der). */
export const ROOM_ONLINE_STALE_MS = 3 * 60 * 1000;

/** Harekâtın ayarları (oda kurulurken; oyun başlayınca değişmez). size: metre. bots: bilgisayar tarafı sayısı. */
export interface RoomSettings {
  map: string;
  size: number;
  bots: number;
  /**
   * Koruma (2026-12-20, kullanıcı kararı; eskiden ayrılanın tarafını bot yönetiyordu): oyundan ayrılan oyuncunun tarafını kimse
   * yönetmez; açıksa üsleri ve yapıları o dönene dek hasar almaz (sim Team.shield). Eski odalarda yok: açık sayılır.
   */
  shield: boolean;
  /** Odaya kim girer (RoomAccess). */
  access: RoomAccess;
}

/**
 * Odaya giriş (kullanıcı kararı 2026-12-20): 'friends' kurucunun her arkadaşı arkadaş listesinden doğrudan girer; 'invite' yalnız
 * davetle ya da kurucunun izniyle (arkadaş listesinde "İzin iste", kurucu lobide izin verir). Kurucunun arkadaşı olmayan hep izin ister.
 */
export type RoomAccess = 'friends' | 'invite';

/** Bütün taraflar: oyuncular + botlar en çok 5 (kullanıcı kararı 2026-12-20; botlar da yer tutar). */
export const ROOM_SIDES_MAX = 5;
/**
 * Odayı izleyenler en çok (üye olmayanlar: oda ya da oyun dolu, kullanıcı kararı 2026-12-20). Her izleyiciye oyunu yöneten cihaz
 * bir kez canlı kayıt yollar (telefonda kısa takılma): sınır onu korur.
 */
export const ROOM_WATCHERS_MAX = 6;
/**
 * Oyundan ayrılanın koruması en çok bu kadar sürer (gerçek saat; kullanıcı kararı 2026-12-20: dönmeyen oyuncu oyunun bitmesini
 * engellemesin). Süre sunucunun tur saatiyle ölçülür (her cihazda aynı turda dolar); oda boşken geçen süre de sayılır.
 */
export const ROOM_SHIELD_MS = 24 * 3600 * 1000;
export const ROOM_SIZES = [150000, 200000, 300000] as const;

/** Sunucuya gelen ayarları düzeltir (geçersizse makul değer). */
export function cleanRoomSettings(v: unknown, seats: number): RoomSettings {
  const o = (v && typeof v === 'object' ? v : {}) as Record<string, unknown>;
  const map = typeof o.map === 'string' && /^[a-z0-9_-]{2,24}$/.test(o.map) ? o.map : 'anakara';
  const size = (ROOM_SIZES as readonly number[]).includes(Number(o.size)) ? Number(o.size) : 200000;
  const bots = Math.max(0, Math.min(ROOM_SIDES_MAX - seats, Math.round(Number(o.bots) || 0)));
  return { map, size, bots, shield: o.shield !== false, access: o.access === 'invite' ? 'invite' : 'friends' };
}

export const cleanRoomName = (s: string): string => s.replace(/\s+/g, ' ').trim().slice(0, ROOM_NAME_MAX);
export const validNation = (n: unknown): n is (typeof NATION_IDS)[number] => typeof n === 'string' && (NATION_IDS as readonly string[]).includes(n);

export interface RoomMember extends PlayerBadges {
  tag: string;
  name: string;
  nation: string | null;
  /** Harekâttaki tarafı (oyun başladıysa). */
  seat: number | null;
  host: boolean;
}

/** Kayıt listesindeki oda. */
export interface RoomInfo {
  id: string;
  name: string;
  seats: number;
  state: 'lobby' | 'play';
  settings: RoomSettings;
  members: RoomMember[];
  /** Şu an odada oynayan (oda sunucusunun son yazdığı; eskimişse 0). */
  online: number;
  /** Bu hesap odayı kuran mı (silme ve ad değiştirme yalnız onda herkese işler). */
  host: boolean;
  created: number;
  updated: number;
  /** Son oda kaydı (oyun başladıysa): ne zaman, oyun saati, gün. */
  save?: { at: number; meta: Record<string, unknown> } | null;
}

export interface RoomInvite {
  room: string;
  name: string;
  seats: number;
  members: number;
  state: 'lobby' | 'play';
  by: { tag: string; name: string };
  at: number;
}
