// Arkadaşlar ve özel odalar (2026-12-20, çok oyunculu): sunucu istekleri (worker/index.ts "arkadaşlar", "özel odalar"). Kurallar ve
// yanıt biçimleri social.ts. Arkadaş listesinin son hâli burada tutulur: ana menüdeki sayı ve pencere aynı yerden okur.

import { api } from './api';
import type { FoundPlayer, FriendState, FriendsReply, ReportReason, RoomInfo, RoomSettings } from './social';

let last: FriendsReply | null = null;
let lastKey = '';
let loading: Promise<FriendsReply> | null = null;
const subs = new Set<() => void>();

const notify = (): void => {
  for (const f of subs) f();
};

/** Son bilinen arkadaş listesi (hesap değişince boşalır). */
export const friendsView = (): FriendsReply | null => last;

/** Liste değişince (yenilendi, istek kabul edildi). Çağrı aboneliği kaldırır. */
export function onFriends(f: () => void): () => void {
  subs.add(f);
  return () => subs.delete(f);
}

/** Hesap değişti (giriş, çıkış): eski hesabın listesi gösterilmesin. */
export function resetFriends(key: string): boolean {
  if (key === lastKey) return false;
  lastKey = key;
  last = null;
  loading = null;
  notify();
  return true;
}

/** Arkadaş listesi, istekler ve oda davetleri sunucudan (aynı anda gelen istekler birleşir). */
export function refreshFriends(): Promise<FriendsReply> {
  if (loading) return loading;
  const key = lastKey;
  loading = api<FriendsReply>('GET', '/friends')
    .then((r) => {
      if (key === lastKey) {
        last = r;
        notify();
      }
      return r;
    })
    .finally(() => {
      loading = null;
    });
  return loading;
}

/** Yanıt bekleyen işler: gelen arkadaşlık istekleri ve oda davetleri (ana menüdeki sayı). */
export function friendsPending(v: FriendsReply | null = last): number {
  return v ? v.incoming.length + v.invites.length : 0;
}

/** Oyuncu ara: ad ya da etiket (büyük/küçük harf fark etmez). */
export const searchPlayers = (q: string): Promise<FoundPlayer[]> =>
  api<{ results: FoundPlayer[] }>('GET', `/friends/search?q=${encodeURIComponent(q)}`).then((r) => r.results);

/** Arkadaşlık isteği gönder ya da gelen isteği kabul et. */
export async function addFriend(tag: string): Promise<FriendState> {
  const r = await api<{ state: FriendState }>('POST', '/friends/add', { tag });
  void refreshFriends().catch(() => undefined);
  return r.state;
}

/** Arkadaşlıktan çıkar, isteği reddet ya da geri al. */
export async function removeFriend(tag: string): Promise<void> {
  await api('POST', '/friends/remove', { tag });
  if (last) {
    const drop = <T extends { tag: string }>(rows: T[]): T[] => rows.filter((x) => x.tag !== tag);
    last = { ...last, friends: drop(last.friends), incoming: drop(last.incoming), outgoing: drop(last.outgoing) };
    notify();
  }
  void refreshFriends().catch(() => undefined);
}

/** Bu oyuncuyu engelledim mi (son bilinen listeye göre). */
export const isBlocked = (tag: string): boolean => !!last?.blocked?.some((x) => x.tag === tag);

/** Engelle: arkadaşlık, istekler ve aradaki oda davetleri silinir; o oyuncu beni bulamaz. */
export async function blockPlayer(tag: string): Promise<void> {
  await api('POST', '/friends/block', { tag });
  await refreshNow();
}

export async function unblockPlayer(tag: string): Promise<void> {
  await api('POST', '/friends/unblock', { tag });
  await refreshNow();
}

/** Oyuncuyu geliştiriciye bildir (e-postayla gider). */
export const reportPlayer = (tag: string, reason: ReportReason): Promise<unknown> => api('POST', '/friends/report', { tag, reason });

/** İşlemden sonraki liste: önceden başlamış bir yenileme eski hâli getirebilir, o bitince bir daha sorulur. */
async function refreshNow(): Promise<void> {
  await loading?.catch(() => undefined);
  await refreshFriends().catch(() => undefined);
}

// ---------------------------------------------------------------- özel odalar

/** Hesabın listesindeki odalar (kayıtlar sekmesi). */
export const listRooms = (): Promise<RoomInfo[]> => api<{ rooms: RoomInfo[] }>('GET', '/rooms').then((r) => r.rooms);

export const createRoom = (o: { name: string; seats: number; settings: RoomSettings; nation: string | null }): Promise<RoomInfo> =>
  api<{ room: RoomInfo }>('POST', '/rooms', o).then((r) => r.room);

export const renameRoom = (id: string, name: string): Promise<{ name: string }> => api<{ name: string }>('PATCH', `/rooms/${id}`, { name });

/** Kuran silerse oda herkesten gider (deleted: true); kurmayan silerse yalnız kendi listesinden. */
export const deleteRoom = (id: string): Promise<{ deleted: boolean }> => api<{ deleted: boolean }>('DELETE', `/rooms/${id}`);

export const inviteToRoom = (id: string, tag: string): Promise<unknown> => api('POST', `/rooms/${id}/invite`, { tag });
/** Odaya girmek için kurucudan izin iste (izin verirse davet gelir). */
export const askRoom = (id: string): Promise<unknown> => api('POST', `/rooms/${id}/ask`);

export async function joinRoom(id: string, nation: string | null = null): Promise<RoomInfo> {
  const r = await api<{ room: RoomInfo }>('POST', `/rooms/${id}/join`, { nation });
  if (last) {
    last = { ...last, invites: last.invites.filter((x) => x.room !== id) };
    notify();
  }
  return r.room;
}

export async function declineRoom(id: string): Promise<void> {
  await api('POST', `/rooms/${id}/decline`);
  if (last) {
    last = { ...last, invites: last.invites.filter((x) => x.room !== id) };
    notify();
  }
}

/** Oda bağlantısının bileti (60 sn geçerli). */
export const roomTicket = (id: string): Promise<string> => api<{ ticket: string }>('POST', `/rooms/${id}/ticket`).then((r) => r.ticket);

export interface RoomSaveReply {
  turn: number;
  at: number;
  meta: Record<string, unknown>;
  /** gzip + base64 (persist.ts kayıtlarıyla aynı biçim). */
  data: string;
}

export const getRoomSave = (id: string): Promise<RoomSaveReply> => api<RoomSaveReply>('GET', `/rooms/${id}/save`);

export const putRoomSave = (id: string, turn: number, meta: Record<string, unknown>, data: string): Promise<{ stored: boolean }> =>
  api<{ stored: boolean }>('PUT', `/rooms/${id}/save`, { turn, meta, data });
