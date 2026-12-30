// Yerel deneme hesabı (yalnız yerel D1; canlı veritabanına dokunmaz): bilinen şifreyle giriş yapılabilen, skorlu, harita skorlu,
// katkı puanlı bir hesap kurar (e-posta addan: denemepilot@example.com). Aynı adla yeniden çalıştırılınca hesap ve verileri silinip baştan kurulur.
//   node tools/yerel_hesap.mjs                      "Deneme Pilot" / deneme123
//   node tools/yerel_hesap.mjs "Ad" şifre
// Sonra: npm run build && npm run serve (http://localhost:8787) ya da npm run dev + npm run serve (http://localhost:5173), Giriş yap.

import { execSync } from 'node:child_process';
import { pbkdf2Sync, createHash, randomBytes } from 'node:crypto';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const name = (process.argv[2] ?? 'Deneme Pilot').replace(/\s+/g, ' ').trim();
const pass = process.argv[3] ?? 'deneme123';
if (pass.length < 6) {
  console.log('Şifre en az 6 karakter olmalı.');
  process.exit(1);
}
// İstemci ve sunucuyla aynı kurallar (shared.ts nameKey, clientSalt, CLIENT_HASH_ITER; worker passHash)
const key = name.replace(/[Iİı]/g, 'i').toLowerCase();
const sha = (t) => createHash('sha256').update(t).digest('hex');
const client = pbkdf2Sync(pass, `warsimbox:v1:${key}`, 150000, 32, 'sha256').toString('hex');
const salt = randomBytes(16).toString('hex');
const mail = `${key.replace(/[^a-z0-9]/g, '') || 'deneme'}@example.com`;
const q = (s) => (s === null ? 'NULL' : `'${String(s).replace(/'/g, "''")}'`);

function isoWeek(t) {
  const d = new Date(t);
  const day = (d.getUTCDay() + 6) % 7;
  d.setUTCDate(d.getUTCDate() - day + 3);
  const year = d.getUTCFullYear();
  const jan4 = new Date(Date.UTC(year, 0, 4));
  const week = 1 + Math.round(((d.getTime() - jan4.getTime()) / 86400000 - 3 + ((jan4.getUTCDay() + 6) % 7)) / 7);
  return `${year}-W${String(week).padStart(2, '0')}`;
}

const now = Date.now();
const id = `(SELECT id FROM accounts WHERE name_key = ${q(key)})`;
// Harekâtlar: haritalı (anakara, kanyon), haritası bilinmeyen eski bir harekât ve bir dakikadan kısa (sayılmaz) bir harekât
const camps = [
  ['yerel-a1', 'anakara', 120, 1, 4200000, 38, 26000],
  ['yerel-a2', 'anakara', 85, 0, 3100000, 44, 19000],
  ['yerel-k1', 'kanyon', 64, 1, 2600000, 31, 15000],
  ['yerel-t1', 'takimada', 22, 0, 900000, 18, 7000],
  ['yerel-eski', null, 40, 0, 1500000, 25, 9000],
  ['yerel-kisa', 'kanyon', 0, 0, 0, 2, 30],
];
const sum = (i) => camps.reduce((s, c) => s + c[i], 0);
const all = { kills: sum(2), wins: sum(3), earned: sum(4), peak: Math.max(...camps.map((c) => c[5])), play_sec: sum(6) };
const sql = [
  ...['sessions', 'saves', 'saves_erken', 'campaigns', 'stats', 'feedback', 'support_orders', 'support_subs', 'turtle_ledger', 'turtle_orders', 'discord_links', 'discord_codes'].map((t) => `DELETE FROM ${t} WHERE account_id = ${id};`),
  // Anahtar, görünüm ve görevler: erken erişimin ayrı satırları eksi hesap numarasıyla (worker/index.ts wallet)
  ...['looks', 'key_ledger', 'quest_days', 'quest_claims'].map((t) => `DELETE FROM ${t} WHERE account_id IN (${id}, -${id});`),
  `DELETE FROM accounts WHERE name_key = ${q(key)};`,
  `INSERT INTO accounts (name, name_key, pass_salt, pass_hash, recovery_hash, created, last_login, email, email_key, legal_version, legal_at, news_opt, lang, contrib)
   VALUES (${q(name)}, ${q(key)}, ${q(salt)}, ${q(sha(`${salt}:${client}`))}, ${q(sha(randomBytes(16).toString('hex')))}, ${now - 50 * 864e5}, ${now},
     ${q(mail)}, ${q(mail)}, 'yerel', ${now}, 0, 'tr', 130);`,
  ...camps.map(([c, map, kills, won, earned, peak, play]) => `INSERT INTO campaigns (account_id, campaign, kills, earned, peak, won, game_time, play_sec, updated, map)
   VALUES (${id}, ${q(c)}, ${kills}, ${earned}, ${peak}, ${won}, ${play * 2}, ${play}, ${now}, ${q(map)});`),
  `INSERT INTO stats (account_id, period, kills, wins, earned, peak, play_sec) VALUES (${id}, 'all', ${all.kills}, ${all.wins}, ${all.earned}, ${all.peak}, ${all.play_sec});`,
  `INSERT INTO stats (account_id, period, kills, wins, earned, peak, play_sec) VALUES (${id}, ${q(isoWeek(now))}, 31, 1, 1200000, 31, 9000);`,
];

const dir = mkdtempSync(join(tmpdir(), 'yerel-hesap-'));
const file = join(dir, 'hesap.sql');
writeFileSync(file, sql.join('\n'));
try {
  execSync(`npx wrangler d1 execute warsimbox --local --file "${file}"`, { stdio: ['ignore', 'ignore', 'inherit'] });
} finally {
  rmSync(dir, { recursive: true, force: true });
}
console.log(`Yerel hesap hazır: ad "${name}", şifre "${pass}" (yalnız yerel veritabanında).`);
