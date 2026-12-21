-- Odanın sürümü (2026-12-21): erken erişim (erken.warsimbox.com) ve ana oyun aynı veritabanını kullanır, odaları ise ayrı Worker'ların
-- oda sunucularında (Durable Object) çalışır. Her sunucu yalnız kendi sürümünün odalarını açar, listeler, sayar ve arkadaş listesinde
-- gösterir (worker/index.ts editionOf). 'erken' ya da 'ana'; bu güne dek açılan odaların hepsi erken erişimde.
ALTER TABLE rooms ADD COLUMN edition TEXT NOT NULL DEFAULT 'erken';
