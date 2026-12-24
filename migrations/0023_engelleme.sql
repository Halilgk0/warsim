-- Engelleme (2026-12-24, Google Play'in kullanıcı içeriği kuralı; worker/index.ts "engelleme ve bildirme"). a engelleyen, b engellenen.
-- Engellenen, engelleyeni aramada bulamaz, istek gönderemez, kurduğu odaya izin isteyemez; engellendiği söylenmez.
CREATE TABLE IF NOT EXISTS blocks (
  a INTEGER NOT NULL,
  b INTEGER NOT NULL,
  at INTEGER NOT NULL,
  PRIMARY KEY (a, b)
);
CREATE INDEX IF NOT EXISTS blocks_b ON blocks (b);
