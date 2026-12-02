// Kayıt yerleri (2026-11-10; 2026-11-21'de 4 → 3, destekçi paketiyle 4 ya da 5): hesabın yer sayısı sunucudan gelir
// (persist.ts saveSlotCount). Otomatik kayıt, aynı adlı oyunun önceki otomatik kaydının yerine yazılır; yoksa son yere, o doluysa
// boş bir yere. Boş yer yoksa otomatik kayıt alınamaz (oyun başlamadan söylenir). Elle kayıtta oyuncu yeri seçer; dolu yerin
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
 * Bu adlı oyunun otomatik kaydı hangi yere yazılır: önceki otomatik kaydının yeri (yer sayısının içindeyse), yoksa son yerden
 * geriye ilk boşu. Eski yerdeki kaydın üstüne yazılmaz (2026-12-02): oradan açılan oyunun son hâli boş bir yere gider. Yer
 * yoksa null.
 */
export function autoSlotFor(list: SaveMeta[], playerName: string, n: number, keep = n): number | null {
  const slots = slotsOf(list, n);
  const key = nameKey(playerName);
  const own = slots.find((m) => m?.kind === 'auto' && nameKey(m.playerName) === key && m.slot! <= n);
  if (own) return own.slot!;
  for (let s = n; s >= 1; s--) if (!slots[s - 1] && canFill(list, n, s, keep)) return s;
  return null;
}
