-- Profil'de ülke ve uçak istatistiği (2026-12-10, kullanıcı isteği: "hangi ülke ile ne kadar oynandığını ... en çok oynanan uçağı").
-- campaigns.nation: harekâtta oyuncunun seçtiği ülke (sim/nations.ts kimliği: uk, us, de, su, jp; ülkesiz harekâtta boş). İlk
-- bildirilen kalır; ülke başına oynama süresi bu sütunla campaigns.play_sec'ten toplanır.
-- campaign_aircraft: harekât başına, oyuncunun her uçak türünün kalkış ve düşürme sayısı. İstemci harekâtın toplamlarını gönderir,
-- sunucu en büyüğünü tutar (aynı bildirim iki kez gelse ya da eski kayıt yüklense de sayılar geri gitmez).
-- Yalnız eklemeli: eski worker sütunu ve tabloyu bilmeden çalışır.
ALTER TABLE campaigns ADD COLUMN nation TEXT;

CREATE TABLE campaign_aircraft (
  account_id INTEGER NOT NULL,
  campaign TEXT NOT NULL,
  spec TEXT NOT NULL,
  sorties INTEGER NOT NULL DEFAULT 0,
  kills INTEGER NOT NULL DEFAULT 0,
  updated INTEGER NOT NULL,
  PRIMARY KEY (account_id, campaign, spec)
);

-- Hesap hangi sunucudan silinirse silinsin satırları da gider (canlı worker bu tabloyu bilmez; yasal metin hesabın bütün
-- verisinin silindiğini söylüyor).
CREATE TRIGGER campaign_aircraft_hesapla_sil AFTER DELETE ON accounts
BEGIN
  DELETE FROM campaign_aircraft WHERE account_id = OLD.id;
END;
