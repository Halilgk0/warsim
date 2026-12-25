// Hangar anahtarı (2026-12-17, kullanıcı: "skinler anahtar ile alınabilsin, günlük görevlerden anahtar gelsin, kaplumbağalar
// ile de alınabilsin"): günlük mağazanın görünümleri bununla alınır (net/shop.ts KEY_COST). Biten her günlük görev bir anahtar verir
// (net/quests.ts QUEST_KEYS); ana sitede zümrüt kaplumbağayla da alınır (net/shared.ts TURTLE_ITEMS). Bakiye hesaptadır, sunucu değiştirir; erken erişim sitesinin bakiyesi ayrıdır (her hesaba 30 anahtar, ana oyuna geçmez).
// Simge kullanıcının seçtiği sade jet motoru anahtarı (12-18; tools/uretim/anahtar/oge3.py).

import { currentAccount, type Account } from './persist';

/** Açık hesabın anahtarları (misafirde 0; yöneticinin düştüğü bakiye eksiye inmişse 0). */
export const keyCount = (acc: Account | null = currentAccount()): number => Math.max(0, acc?.keys ?? 0);

/** Simgenin büyük ve küçük boyu. */
export const KEY_IMG = `${import.meta.env.BASE_URL}magaza/anahtar.webp`;
export const KEY_ICON = `${import.meta.env.BASE_URL}magaza/anahtar-kucuk.webp`;
