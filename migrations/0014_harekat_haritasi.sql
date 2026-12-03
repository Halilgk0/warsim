-- Harekâtın haritası (2026-12-03, kullanıcı isteği): Profil'de skorlar harita başına da gösterilir (skor tablosu değişmez).
-- İstemci her bildirimde haritanın kimliğini (anakara, takimada, kanyon…) gönderir; harekâtın ilk bildirildiği harita yazılır.
-- Bu sütundan önce bildirilen harekâtlarda boş kalır, o kayıt yeniden oynanınca dolar (bütün geçmişiyle o haritaya sayılır).
-- Yalnız eklemeli: eski worker sütunu bilmeden çalışır.
ALTER TABLE campaigns ADD COLUMN map TEXT;
