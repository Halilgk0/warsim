-- Oyun içi anket (2026-12-25; worker/index.ts "anket", kurallar net/shared.ts POLL). Hesap başına bir oy; süre bitene dek değiştirilebilir.
CREATE TABLE IF NOT EXISTS poll_votes (
  poll TEXT NOT NULL,
  account_id INTEGER NOT NULL,
  choice TEXT NOT NULL,
  at INTEGER NOT NULL,
  PRIMARY KEY (poll, account_id)
);
CREATE INDEX IF NOT EXISTS poll_votes_account ON poll_votes (account_id);
