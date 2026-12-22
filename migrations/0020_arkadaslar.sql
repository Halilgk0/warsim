-- Oyuncu etiketi, arkadaşlar ve özel odalar (2026-12-20; çok oyunculu, worker/index.ts ve worker/room.ts). 0019 kaplumbağalara ayrıldı.

-- tag: oyuncu etiketi, 6 karakter, büyük harf ve rakam (karışan 0/O, 1/I/L yok; shared.ts TAG_CHARS). Sunucu verir: yeni hesaba
-- açılırken, eskilere ilk istekte ya da zamanlı görevde. Ad gibi benzersiz; boş etiketler (henüz verilmemiş) çakışmaz.
-- seen_at: hesabın son görüldüğü an (ms; arkadaş listesinde "çevrimiçi"); istekte en çok 5 dakikada bir yazılır.
ALTER TABLE accounts ADD COLUMN tag TEXT;
ALTER TABLE accounts ADD COLUMN seen_at INTEGER NOT NULL DEFAULT 0;
CREATE UNIQUE INDEX IF NOT EXISTS accounts_tag ON accounts (tag);

-- Arkadaşlık: a isteyen, b istenen. state 0: istek bekliyor, 1: arkadaş. İki hesap arasında tek satır.
CREATE TABLE IF NOT EXISTS friends (
  a INTEGER NOT NULL,
  b INTEGER NOT NULL,
  state INTEGER NOT NULL DEFAULT 0,
  created INTEGER NOT NULL,
  updated INTEGER NOT NULL,
  PRIMARY KEY (a, b)
);
CREATE INDEX IF NOT EXISTS friends_b ON friends (b, state);

-- Özel oda: kuran (host) koltuk sayısını (2–5) ve harekâtın ayarlarını (settings: harita, büyüklük, bot sayısı; JSON) belirler.
-- state 'lobby': oyun başlamadı; 'play': harekât başladı (oyuncu–taraf eşleşmesi room_members.seat'te). name: odanın ve kaydının
-- adı (yalnız kuran değiştirir). online: odadaki oyuncu sayısı, online_at: oda sunucusunun (Durable Object) yazdığı an.
CREATE TABLE IF NOT EXISTS rooms (
  id TEXT PRIMARY KEY,
  host INTEGER NOT NULL,
  name TEXT NOT NULL,
  seats INTEGER NOT NULL,
  settings TEXT NOT NULL,
  state TEXT NOT NULL DEFAULT 'lobby',
  created INTEGER NOT NULL,
  updated INTEGER NOT NULL,
  online INTEGER NOT NULL DEFAULT 0,
  online_at INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS rooms_host ON rooms (host);

-- Odanın üyeleri. seat: harekâttaki taraf (oyun başlayınca yazılır), nation: seçtiği ülke, looks: oyuna girerken takılı görünümleri
-- (JSON; öteki oyuncular da görür). hidden 1: üye odayı kendi listesinden sildi (yalnız onda gizli; kuran silince oda herkesten gider).
CREATE TABLE IF NOT EXISTS room_members (
  room TEXT NOT NULL,
  account INTEGER NOT NULL,
  seat INTEGER,
  nation TEXT,
  joined INTEGER NOT NULL,
  hidden INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (room, account)
);
CREATE INDEX IF NOT EXISTS room_members_account ON room_members (account);

-- Davet: kuran arkadaşını çağırır; davetli odaya girince üye olur, davet silinir.
CREATE TABLE IF NOT EXISTS room_invites (
  room TEXT NOT NULL,
  account INTEGER NOT NULL,
  by INTEGER NOT NULL,
  at INTEGER NOT NULL,
  PRIMARY KEY (room, account)
);
CREATE INDEX IF NOT EXISTS room_invites_account ON room_invites (account);

-- Odanın kaydı (herkesin listesinde aynı kayıt): oyunu yöneten istemci (oda sunucusunun seçtiği) aralıklarla yükler. turn: kaydın
-- alındığı tur, meta: liste özeti (JSON, SaveMeta gibi), data: gzip'li kayıt.
CREATE TABLE IF NOT EXISTS room_saves (
  room TEXT PRIMARY KEY,
  turn INTEGER NOT NULL,
  at INTEGER NOT NULL,
  meta TEXT NOT NULL,
  data BLOB NOT NULL
);
