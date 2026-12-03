-- Erken erişim sunucusunun kayıtları (2026-12-03, erken.warsimbox.com): ana oyunun kayıtlarıyla aynı biçim, ayrı tablo.
-- Erken erişimdeki harekât yapım aşamasındaki özellikleri taşır; ana oyunda açılmasın, ana oyunun kayıt yerlerini kapatmasın.
CREATE TABLE IF NOT EXISTS saves_erken (
  id TEXT PRIMARY KEY,
  account_id INTEGER NOT NULL,
  kind TEXT NOT NULL,
  created INTEGER NOT NULL,
  meta TEXT NOT NULL,
  data BLOB NOT NULL
);
CREATE INDEX IF NOT EXISTS saves_erken_account ON saves_erken(account_id, created);
