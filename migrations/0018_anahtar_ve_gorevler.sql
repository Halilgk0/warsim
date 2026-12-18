-- Hangar anahtarı, günlük mağaza, uçak görünümleri ve günlük görevler (2026-12-18; src/net/shop.ts, src/net/looks.ts,
-- src/net/quests.ts, worker/index.ts). Yılbaşı ikmal sandığı hiç yayınlanmadan kalktı: görünümler günlük mağazadan anahtarla alınır.

-- keys: hangar anahtarı bakiyesi. looks_rev: görünüm listesinin sürümü (her değişiklikte artar, oyun listeyi yalnız o zaman yeniden
-- ister). shop_roll: mağazanın en son yenilendiği gün (shop.ts shopDay; günde bir yenileme, 0: hiç).
ALTER TABLE accounts ADD COLUMN keys INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN looks_rev INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN shop_roll INTEGER NOT NULL DEFAULT 0;

-- Erken erişim sitesinin (erken.warsimbox.com) ayrı bakiyesi (2026-12-18, kullanıcı: "orada alınanlar normal oyuna taşınmıyor"):
-- aynı üç değer; her hesaba denemek için 30 anahtar. Erken erişimin görünüm, anahtar defteri ve görev satırları aşağıdaki tablolarda
-- eksi hesap numarasıyla durur (account_id = -id; worker/index.ts `wallet`).
ALTER TABLE accounts ADD COLUMN erken_keys INTEGER NOT NULL DEFAULT 30;
ALTER TABLE accounts ADD COLUMN erken_looks_rev INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN erken_shop_roll INTEGER NOT NULL DEFAULT 0;

-- Hesabın görünümleri. keys: ödenen anahtar (satır yazılırken boş, anahtar aynı işlemde düşülünce dolar: bir görünüm iki kez
-- ödenmez). worn: uçağa takılı (uçak başına en çok bir).
CREATE TABLE IF NOT EXISTS looks (
  account_id INTEGER NOT NULL,
  plane TEXT NOT NULL,
  look TEXT NOT NULL,
  keys INTEGER,
  worn INTEGER NOT NULL DEFAULT 0,
  at INTEGER NOT NULL,
  PRIMARY KEY (account_id, plane, look)
);

-- Anahtar defteri: her kazanç ve harcama (destek, denetim).
CREATE TABLE IF NOT EXISTS key_ledger (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  account_id INTEGER NOT NULL,
  -- + görev ya da alım, − mağaza
  delta INTEGER NOT NULL,
  -- işlemden sonraki bakiye
  balance INTEGER NOT NULL,
  -- 'quest', 'look', 'admin'
  reason TEXT NOT NULL,
  -- '20440:gece-avi' (gün:görev), 'uçak:görünüm' ya da yöneticinin notu
  ref TEXT,
  at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS key_ledger_account ON key_ledger (account_id, at);

-- Günlük görevler: hesabın o günkü görevleri ve ilerlemesi. day: Türkiye takvimindeki gün (quests.ts questDay). picks: görevler,
-- grup sırasıyla, virgülle. progress: görev → ilerleme (JSON; hedefle sınırlı, sunucu en yükseğini tutar: bütün cihazlar birlikte).
-- rerolled: o gün değiştirilen görev (günde bir kez, quests.ts rerollPick; NULL: hak duruyor).
CREATE TABLE IF NOT EXISTS quest_days (
  account_id INTEGER NOT NULL,
  day INTEGER NOT NULL,
  picks TEXT NOT NULL,
  progress TEXT NOT NULL DEFAULT '{}',
  updated INTEGER NOT NULL,
  rerolled TEXT,
  PRIMARY KEY (account_id, day)
);

-- Anahtarı alınan görevler (görev başına bir satır, bir kez). credited: anahtar hesaba eklendi (satırla aynı işlemde; yinelenen
-- istek satırı yeniden ekleyemez, anahtarı yeniden vermez).
CREATE TABLE IF NOT EXISTS quest_claims (
  account_id INTEGER NOT NULL,
  day INTEGER NOT NULL,
  quest TEXT NOT NULL,
  at INTEGER NOT NULL,
  credited INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (account_id, day, quest)
);
