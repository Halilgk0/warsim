-- Discord bağlantısı (2026-12-31; worker/index.ts "discord"): oyuncu Profil'de kısa bir kod alır, kodu Discord sunucusundaki bota
-- yazınca oyun hesabı o Discord hesabına bağlanır. Bir hesapta bir Discord, bir Discord'da bir hesap; yenisi eskisinin yerine geçer.
-- Yalnız Discord'un verdiği kullanıcı numarası ve görünen ad tutulur. Tablolar yokken de oyun çalışır (Profil satırı çizmez).
CREATE TABLE IF NOT EXISTS discord_links (
  account_id INTEGER PRIMARY KEY,
  discord_id TEXT NOT NULL UNIQUE,
  -- Discord'da görünen ad (Profil'de gösterilir)
  name TEXT NOT NULL,
  at INTEGER NOT NULL
);
-- Bağlama kodu: hesap başına bir tane, kısa süreli, bir kez kullanılır
CREATE TABLE IF NOT EXISTS discord_codes (
  account_id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  expires INTEGER NOT NULL
);
