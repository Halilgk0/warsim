-- Destekçi aboneliği (2026-12-02, kullanıcı kararı): seviyeler artık aylık abonelik (Polar, her ay kendiliğinden yenilenir).
-- Seviye değişince yeni abonelik o gün başlar, eskisi hemen biter (worker revokeOlder). Bu tarihten önce tek seferlik ödeyenler
-- "kurucu destekçi": seviyeleri kalıcı (accounts.support_cents yalnız tek seferlik siparişlerden, shared.ts supportTier).
-- Hesap silinince abonelikleri de silinir (worker eraseAccount; Polar'daki abonelik önce iptal edilir).
CREATE TABLE support_subs (
  -- Polar abonelik kimliği
  id TEXT PRIMARY KEY,
  account_id INTEGER NOT NULL,
  -- Seviye (1–3; ürününden)
  level INTEGER NOT NULL,
  -- Polar'daki durum: active, trialing, past_due, canceled, incomplete, ...
  status TEXT NOT NULL,
  -- Dönemin sonu (ms) ve dönem sonunda bitecek mi (oyuncu iptal etti)
  period_end INTEGER,
  cancel_at_end INTEGER NOT NULL DEFAULT 0,
  -- Başlangıç (ms): hesabın en yeni aboneliği geçerlidir
  started INTEGER NOT NULL,
  -- Bittiği an (ms; iptal, sona erme, iade)
  ended INTEGER,
  -- Seviyenin geçerli olduğu son an (ms; yenilenme gecikmesi için küçük pay dahil)
  until INTEGER NOT NULL DEFAULT 0,
  -- 1: en az bir kez ödendi (etkin oldu); 1: ödemesi tam iade edildi
  activated INTEGER NOT NULL DEFAULT 0,
  refunded INTEGER NOT NULL DEFAULT 0,
  -- Polar müşteri kimliği (aboneliği yönetme sayfası için)
  customer_id TEXT,
  -- Polar'daki son değişiklik (ms): sırasız gelen eski bildirim yenisinin üstüne yazmasın
  modified INTEGER NOT NULL DEFAULT 0,
  updated INTEGER NOT NULL
);
CREATE INDEX support_subs_account ON support_subs (account_id);

-- Siparişin aboneliği (aylık ödemeler; boşsa tek seferlik eski paket). Kurucu seviyesi yalnız tek seferliklerden sayılır.
ALTER TABLE support_orders ADD COLUMN sub_id TEXT;

-- Hesabın geçerli aboneliği (support_subs'tan her bildirimde yeniden hesaplanır): seviye, geçerli olduğu son an, dönemin
-- sonu, yenilenecek mi. Etkin seviye = en büyüğü (kurucu seviyesi, süresi dolmamışsa abonelik seviyesi).
ALTER TABLE accounts ADD COLUMN sub_level INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN sub_until INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN sub_end INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN sub_renews INTEGER NOT NULL DEFAULT 0;
-- Hesabın şimdiye kadarki en yüksek seviyesi (iade edilmemiş): fazladan kayıt yerlerindeki kayıtlar abonelik bitince
-- silinmez, "eski yer" olur (yüklenir, üstüne yazılmaz; shared.ts keepFor).
ALTER TABLE accounts ADD COLUMN support_peak INTEGER NOT NULL DEFAULT 0;
UPDATE accounts SET support_peak = support_tier;
