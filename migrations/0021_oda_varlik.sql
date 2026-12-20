-- Arkadaş listesinde "şu an lobide / oyunda" (2026-12-20, kullanıcı isteği; worker/room.ts here, worker/index.ts friendsReply).
-- room_id: hesabın en son bağlandığı oda, room_at: oda sunucusunun bunu yazdığı an (ms). Oda sunucusu bağlanınca ve bağlıyken iki
-- dakikada bir yazar, bağlantı kapanınca room_at 0 olur; beş dakikadan eskisi sayılmaz (sunucu kapanırsa kendiliğinden düşer).
ALTER TABLE accounts ADD COLUMN room_id TEXT;
ALTER TABLE accounts ADD COLUMN room_at INTEGER NOT NULL DEFAULT 0;
