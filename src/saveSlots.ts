// Kayıt yerleri (2026-11-10; 2026-11-21'de 4 → 3, destekçi paketiyle 4 ya da 5): hesabın yer sayısı sunucudan gelir
// (persist.ts saveSlotCount). Otomatik kayıt, aynı harekâtın önceki otomatik kaydının yerine yazılır; yoksa son yere, o doluysa
// boş bir yere. Boş yer yoksa oyun başlamadan sorulur: eski bir otomatik kaydın üstüne yazılsın mı (oyuncu onaylamadan başka
// harekâtın kaydına dokunulmaz). Elle kayıtta oyuncu yeri seçer; dolu yerin
// üstüne onayla yazar. Yer sayısı azalmış hesapta yer sayısının dışındaki dolu yerler de gösterilir: tutulabilecek sayının
// (keep) içindeyse "eski yer" (abonelik bitti, 2026-11-25'ten önceki hesabın üçüncü kaydı; yüklenir, üstüne yazılmaz),
// dışındaysa silinmeyi bekler (iade). Yeri olmayan kayıtlar kayıt yerlerinden önceki fazla kayıtlardır.

import type { SaveMeta } from './persist';
import { nameKey, validSlot } from './net/shared';

/** Gösterilen yer sayısı: hesabın yer sayısı; dışında kalan dolu yer varsa ona kadar. */
export function shownSlots(list: SaveMeta[], n: number): number {
  let max = n;
  for (const m of list) if (validSlot(m.slot) && m.slot > max) max = m.slot;
  return max;
}

/** Yer başına kayıt (1..k → dizinde 0..k−1); aynı yerde iki kayıt görünürse (bekleyen yerel kopya) en yenisi. */
export function slotsOf(list: SaveMeta[], n: number): (SaveMeta | null)[] {
  const out: (SaveMeta | null)[] = Array.from({ length: shownSlots(list, n) }, () => null);
  for (const m of list) {
    if (!validSlot(m.slot)) continue;
    const cur = out[m.slot - 1];
    if (!cur || m.created > cur.created) out[m.slot - 1] = m;
  }
  return out;
}

/** Kayıt yerlerinden önceki, yeri olmayan kayıtlar (temizlenmeyi bekleyen). */
export function legacySaves(list: SaveMeta[]): SaveMeta[] {
  return list.filter((m) => !validSlot(m.slot));
}

/**
 * Boş yere yeni kayıt yazılabilir mi: yer, yer sayısının içinde ve kayıt sayısı tutulabilecek sayının (keep) altında. Eski
 * yerlerdeki kayıtlar (abonelik bitti, eski hesap) boş yerleri kapatmaz.
 */
export function canFill(list: SaveMeta[], n: number, slot: number, keep = n): boolean {
  return slot <= n && slotsOf(list, n).filter(Boolean).length + legacySaves(list).length < Math.max(n, keep);
}

/** Yer, yer sayısının dışında mı ("eski yer": yüklenir, üstüne yazılmaz). */
export const isOldSlot = (m: SaveMeta | undefined | null, n: number): boolean => !!m && validSlot(m.slot) && m.slot > n;

/**
 * Otomatik kaydı aranan oyun (2026-12-12, oyuncu bildirimi #91): harekâtın kimliği (World.campaignId), yeni başlayacak harekâtta
 * null (hiçbir kayıt onun değil). Eskiden yalnız komutan adına bakılıyordu; hesabı açık oyuncuda ad hep hesabın adı olduğu için
 * her yeni harekât eskisinin otomatik kaydını uyarısız siliyordu.
 */
export interface AutoKey {
  campaign: string | null;
  playerName: string;
}

/** Kısa, sabit kimlik özeti (FNV-1a, onaltılık). */
function hashId(s: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193);
  return (h >>> 0).toString(16).padStart(8, '0');
}

/** Kimliksiz (çok eski) harekât kaydının kimliği kaydın kendisinden türer: aynı kayıt yeniden yüklenince yine aynı. */
export const legacyCampaign = (saveId: string): string => `legacy-${hashId(saveId)}`;

/** Yeni harekâtın kimliği; başı başlama anıdır (startedAt okur). */
export const newCampaignId = (): string => `c${Date.now().toString(36)}${Math.random().toString(36).slice(2, 10)}`;

/** Harekâtın başlama anı (ms); kimliğinden okunur, okunamazsa 0. */
const startedAt = (campaign: string): number => (/^c[0-9a-z]{9,}$/.test(campaign) ? parseInt(campaign.slice(1, 9), 36) || 0 : 0);

/**
 * Otomatik kayıt bu harekâtın mı. Kimliği yazılmamış (2026-12-12'den önceki) kayıtta harekât başlamadan alınan kayıt onun
 * olamaz; kalanı eski kuralla (komutan adı) tahmin edilir, kesinleştirmek için kaydın içine bakılır (persist.ts knowCampaigns).
 */
export function isOwnAuto(m: SaveMeta, key: AutoKey): boolean {
  if (m.kind !== 'auto' || key.campaign === null) return false;
  if (m.campaign) return m.campaign === key.campaign;
  return m.created >= startedAt(key.campaign) && nameKey(m.playerName) === nameKey(key.playerName);
}

/**
 * Bu harekâtın otomatik kaydı hangi yere yazılır: önceki otomatik kaydının yeri (yer sayısının içindeyse), yoksa son yerden
 * geriye ilk boşu, o da yoksa oyuncunun üstüne yazılmasını onayladığı otomatik kaydın yeri (over: kaydın kimliği). Eski yerdeki
 * kaydın üstüne yazılmaz (2026-12-02): oradan açılan oyunun son hâli boş bir yere gider. Yer yoksa null.
 */
export function autoSlotFor(list: SaveMeta[], key: AutoKey, n: number, keep = n, over: string | null = null): number | null {
  const slots = slotsOf(list, n);
  const own = slots.slice(0, n).find((m) => m && isOwnAuto(m, key));
  if (own) return own.slot!;
  for (let s = n; s >= 1; s--) if (!slots[s - 1] && canFill(list, n, s, keep)) return s;
  return over === null ? null : replaceableAutos(list, n).find((m) => m.id === over)?.slot ?? null;
}

/** Üstüne yazılabilecek otomatik kayıtlar (yer sayısının içindekiler), en eskisi önce. */
export function replaceableAutos(list: SaveMeta[], n: number): SaveMeta[] {
  return slotsOf(list, n).slice(0, n).filter((m): m is SaveMeta => m?.kind === 'auto').sort((a, b) => a.created - b.created);
}
