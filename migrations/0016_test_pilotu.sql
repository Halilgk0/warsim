-- Test pilotu (2026-12-09): Google Play kapalı testine katılanlara rozet ve destekçi paketinde 14 gün %20 indirim
-- (src/net/shared.ts PLAY_TEST_UNTIL, TESTER_DAYS). Yalnız ekleme: eski worker bu sütunlar varken de çalışır.
-- tester_at: hesap test pilotu olarak işaretlendiği an (ms; 0: değil). tester_how: 'play' (Play uygulamasından girdi) ya da
-- 'admin' (yönetici aracı). tester_from: indirimin başladığı an (işaretten sonra hesapla oyuna ilk giriş; NULL: henüz girmedi).
ALTER TABLE accounts ADD COLUMN tester_at INTEGER NOT NULL DEFAULT 0;
ALTER TABLE accounts ADD COLUMN tester_how TEXT;
ALTER TABLE accounts ADD COLUMN tester_from INTEGER;
-- İndirimli siparişte indirimin tutarı (sent): seviye tam fiyatla sayılsın diye toplama eklenir (iade edilen oranda düşer).
ALTER TABLE support_orders ADD COLUMN credit_cents INTEGER NOT NULL DEFAULT 0;
