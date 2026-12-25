-- Zümrüt Kaplumbağa (2026-12-11): satın alınan oyun parası (satıcı Xsolla; worker/xsolla.ts). Bakiye hesapta; her alım, harcama ve iade
-- defterde (destek, denetim). İade edilen kaplumbağa harcanmışsa bakiye eksiye düşer.
-- Kiralık kayıt yeri: bitiş anı (ms) ve hiç kiralandı mı (süresi dolan yerdeki kayıt silinmez, "eski yer" olur; shared.ts keepFor).
-- Satış açılmadan bu migration olmadan da çalışır (worker sütunları ve tabloları yoksa boş sayar).
ALTER TABLE accounts ADD COLUMN turtles INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN slot_rent_until INTEGER;
ALTER TABLE accounts ADD COLUMN slot_rent_ever INTEGER NOT NULL DEFAULT 0;

CREATE TABLE IF NOT EXISTS turtle_ledger (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  account_id INTEGER NOT NULL,
  -- + alım, − harcama ve iade
  delta INTEGER NOT NULL,
  -- işlemden sonraki bakiye
  balance INTEGER NOT NULL,
  -- 'pack:t1700', 'refund:t1700', 'item:slot7', 'item:key', 'item:keyx3', 'admin'
  reason TEXT NOT NULL,
  -- sipariş numarası, kiralığın yeni bitişi ya da yöneticinin notu
  ref TEXT,
  at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS turtle_ledger_account ON turtle_ledger (account_id, at);

-- Xsolla siparişleri: bir sipariş bir kez sayılır (bildirim yeniden gelebilir, iade ödemeden önce gelebilir)
CREATE TABLE IF NOT EXISTS turtle_orders (
  -- Xsolla sipariş numarası; deneme siparişinde 'sandbox:' önekli
  id TEXT PRIMARY KEY,
  account_id INTEGER NOT NULL,
  -- 't1700' (birden çoksa 't800x2+t1200')
  pack TEXT NOT NULL,
  -- eklenen kaplumbağa (ödemeden önce iptal edilen siparişte 0)
  turtles INTEGER NOT NULL,
  -- oyuncunun ödediği, Xsolla'nın yazımıyla ('1.99')
  amount TEXT NOT NULL,
  currency TEXT NOT NULL,
  country TEXT,
  transaction_id TEXT,
  -- 'paid' ya da 'canceled' (iade)
  status TEXT NOT NULL,
  -- iade nedeni, kısmi iade tutarı
  note TEXT,
  created INTEGER NOT NULL,
  updated INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS turtle_orders_account ON turtle_orders (account_id, created);
CREATE INDEX IF NOT EXISTS turtle_orders_transaction ON turtle_orders (transaction_id);
