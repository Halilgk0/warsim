// Oda sunucusuyla (worker/room.ts, Cloudflare Durable Object) konuşma biçimi (2026-12-20, çok oyunculu). İstemci ve sunucu ortak;
// DOM ve oyun kodu kullanmaz.
//
// Kilit adımlı oyun: her cihaz aynı simülasyonu çalıştırır, yalnız emirler gider. Sunucu saati tutar: her TURN_MS'de bir tur
// yollar; turun emirleri o turun başında, sonra `s` simülasyon adımı (60 Hz) işlenir. Emri veren cihaz da emrini turla geri alır:
// bütün cihazlarda aynı adımda işlenir. Belirli turlarda cihazlar dünyanın özetini (stateHash) yollar; tutmazsa herkes oyunu yöneten
// cihazın (authority: odaya ilk giren) anlık kaydını aynı turda yükler. Yeni gelen oyuncu da aynı yolla katılır.

import type { PlayerBadges } from './shared';
import type { RoomSettings } from './social';

export const PROTO = 1;
/** Tur aralığı: 100 ms, 1×'te 6 adım. */
export const TURN_MS = 100;
export const STEPS_PER_TURN = 6;
/** Hızlar (host seçer): 0 durdu, 1×, 2×, 4×. */
export const ROOM_SPEEDS = [0, 1, 2, 4] as const;
/** Dünya özeti her HASH_EVERY turda bir (2 sn); oda kaydı her SAVE_EVERY turda bir (2 dk). */
export const HASH_EVERY = 20;
export const SAVE_EVERY = 1200;
/** Anlık kayıt WebSocket'ten parça parça gider (Durable Object'e gelen ileti en çok 1 MiB). */
export const SNAP_CHUNK = 200000;
/** Emrin JSON uzunluğu sınırı. */
export const CMD_MAX = 4000;
/**
 * Sunucu son turları bellekte tutar (5 dk): kısa kopmadan dönen cihaz dünyasını korur, kaçırdığı turlar ona yeniden gider (herkes
 * anlık kayıt yüklemesin: anlık kayıt havadaki kolları saklamaz).
 */
export const LOG_TURNS = 3000;

export interface LobbyPlayer extends PlayerBadges {
  id: number;
  tag: string;
  name: string;
  nation: string | null;
  ready: boolean;
  host: boolean;
  online: boolean;
  /** Oyunu yüklemiş, şu an oynuyor (oyun sürerken; lobide bekleyen ve bağlı olmayan değil). */
  playing: boolean;
  /** Harekâttaki tarafı (oyun başladıysa). */
  seat: number | null;
  /** Takılı görünümler: uçak → görünüm. */
  looks: Record<string, string>;
}

export interface LobbyState {
  name: string;
  seats: number;
  settings: RoomSettings;
  phase: 'lobby' | 'play';
  players: LobbyPlayer[];
  /** Oyunu yöneten (authority) ve hızı belirleyen oyuncunun hesabı. */
  authority: number | null;
  speed: number;
  /**
   * Ülke seçimi (kullanıcı kararı 2026-12-20: ülke lobide değil oyuna girerken seçilir): kuran "Başlat" deyince herkes seçer,
   * hepsi seçince ya da süre dolunca oyun başlar (seçmeyene rastgele ülke). left: kalan süre (ms, iletinin yollandığı an).
   */
  pick?: { left: number } | null;
  /** Kuranın cihazında atılan başlangıç yerleri (lobinin küçük haritası herkeste aynı; metre, haritanın ortasından). */
  sites?: { x: number; z: number }[] | null;
  /** Odaya girmek için izin isteyenler (arkadaş listesinden "İzin iste"; kurucu lobide ya da oyunun içinde izin verir ya da reddeder). */
  asks?: RoomAsk[] | null;
  /** Odayı izleyenler (üye olmayanlar: oda ya da oyun doluyken girenler; oyuna giremezler, lobide boş koltuk açılırsa oturabilirler). */
  watchers?: RoomWatcher[];
}

export interface RoomWatcher { id: number; tag: string; name: string }

export interface RoomAsk { id: number; tag: string; name: string; at: number }
/** Bekleyen izin isteği en çok (eskisi düşer). */
export const ASKS_MAX = 10;

/** Ülke seçiminin süresi. */
export const PICK_MS = 30000;

/** Harekâtın başlangıcı: herkes aynı tohum ve dizilişle aynı dünyayı kurar. */
export interface RoomStart {
  seed: number;
  /** Ana menünün başlangıç dizilişi (startSites.ts; oda kuranın cihazı hesaplar). */
  layout: unknown;
  settings: RoomSettings;
  /** Oyuncular taraf sırasıyla (taraf = dizideki yer); botlar onlardan sonra. */
  players: { id: number; tag: string; name: string; nation: string; looks: Record<string, string> }[];
}

/** Turda dünyaya işlenen olaylar: oyuncu ayrıldı (tarafı korumaya girer, oda ayarıyla) ya da döndü. */
export type TurnEvent = { k: 'away'; seat: number } | { k: 'back'; seat: number };

export type ClientMsg =
  | { t: 'nation'; nation: string }
  | { t: 'ready'; on: boolean }
  | { t: 'seats'; n: number }
  | { t: 'settings'; settings: RoomSettings }
  | { t: 'kick'; id: number }
  | { t: 'start'; seed: number; layout: unknown }
  /** Oyun sürerken lobiden oyuna gir ("Oyuna katıl"; yeniden bağlanan oturum adreste join=1 ile kendiliğinden girer). */
  | { t: 'join' }
  | { t: 'cmd'; c: unknown }
  | { t: 'hash'; turn: number; h: string }
  | { t: 'speed'; s: number }
  | { t: 'snap'; id: number; i: number; n: number; d: string }
  | { t: 'loaded'; turn: number }
  | { t: 'ping'; at: number }
  /** Kuran ülke seçimini iptal eder: lobiye dönülür. */
  | { t: 'pickCancel' }
  /** Kuranın önizlediği başlangıç yerleri (lobide herkesin küçük haritasında). */
  | { t: 'sites'; sites: { x: number; z: number }[] }
  /** Kuran izin isteğini yanıtlar: izin verirse davet yazılır. */
  | { t: 'answer'; id: number; allow: boolean }
  /**
   * İzleme (lobi, oyun sürerken): oyuncu sayılmadan o anki oyunu yürüt. Sunucu oyunu yönetenden sessiz canlı kayıt ister (kimse
   * beklemez, kimse yeniden yüklemez); kayıttan sonraki turlar izleyiciye de gider. Oyunda kimse yoksa oda kaydı (donuk) gelir.
   */
  | { t: 'watch' }
  /** Oyunu yöneten: canlı kayıt (mp/liveSnap.ts, kayıpsız) parça parça; turn: kaydın alındığı tur. */
  | { t: 'live'; id: number; turn: number; i: number; n: number; d: string }
  /** İzleyici dünyayı kurdu (turn. tur, sürüm epoch): bundan sonra "Oyuna katıl" yeniden yüklemesiz olur. */
  | { t: 'watching'; turn: number; epoch: number };

export type ServerMsg =
  | { t: 'welcome'; you: number; lobby: LobbyState; proto: number }
  | { t: 'lobby'; lobby: LobbyState }
  /**
   * Dünyanın sürümü (epoch): her yeni başlangıçta, oda kaydı yüklenince ve anlık kayıtla eşitlemede artar. Kopan cihaz dönerken
   * son turunu ve sürümünü yollar; sürüm aynıysa ve turlar sunucuda duruyorsa kaldığı yerden sürer (resumed).
   */
  | { t: 'begin'; start: RoomStart; turn: number; epoch: number }
  | { t: 'load'; turn: number; start: RoomStart; epoch: number }
  | { t: 'snapNeed'; id: number; turn: number; epoch: number }
  /** Başkasının anlık kaydı gelecek; oyunun ortasında gelen de tarafını ve odanın ayarını buradan bilir (start). */
  | { t: 'snapWait'; id: number; turn: number; epoch: number; start: RoomStart }
  /** Kaldığın yerden: ardından kaçırılan turlar gelir. */
  | { t: 'resumed'; turn: number; epoch: number }
  | { t: 'snap'; id: number; i: number; n: number; d: string; turn: number }
  | { t: 'turn'; n: number; s: number; at?: number; c?: [number, unknown][]; e?: TurnEvent[] }
  | { t: 'saveNow'; turn: number }
  | { t: 'renamed'; name: string }
  | { t: 'deleted' }
  | { t: 'kicked' }
  | { t: 'pong'; at: number; now: number }
  | { t: 'error'; code: string }
  /** Oyunu yöneten: turn. turdan sonra canlı kayıt yolla (live), dünyan yerinde kalır. */
  | { t: 'liveNeed'; id: number; turn: number }
  /**
   * İzleyici: id'li kayıt gelecek (live: canlı kayıt; değilse herkesin yüklediği eşitleme kaydı, snap iletileri), ardından turn'den
   * sonraki turlar. start: odanın başlangıcı (taraflar, ayarlar).
   */
  | { t: 'watchWait'; id: number; turn: number; epoch: number; start: RoomStart; live: boolean }
  | { t: 'live'; id: number; i: number; n: number; d: string; turn: number }
  /** İzleyici, oyunda kimse yokken: oda kaydı (save: yoksa başlangıç dünyası) donuk gösterilir, tur gelmez. */
  | { t: 'watchSave'; turn: number; epoch: number; start: RoomStart; save: boolean }
  /** İzleyici oyuna katıldı (dünyası oyunla aynı, yeniden yükleme yok): bundan sonra oyuncu; tarafı sonraki turla kendisine döner. */
  | { t: 'joined'; turn: number };
