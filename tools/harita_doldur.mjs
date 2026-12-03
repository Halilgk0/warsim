// Geçmiş harekâtların haritası (2026-12-03, migration 0014'ten sonra bir kez): Profil'in harita skorları için campaigns.map boş
// kalan harekâtları doldurur. İki kaynak:
//   1. Buluttaki kayıtlar: kaydın verisinin (gzip) yalnız başı açılır; JSON'un başında harekât kimliği (campaign) ve harita (mapId)
//      durur. Haritası yazılmamış eski kayıt haritalardan önceki tek haritadır: anakara. Eski "legacy-<kayıt>" harekâtları da kayıt
//      verisinde kendi kimliğiyle yazılıdır.
//   2. Son bildirimi harita seçimi gelmeden (2026-10-19, haber yeni-haritalar) yapılan harekât: anakara.
// Kaydı silinmiş ve 19 Ekim'den sonra oynanmış harekâtın haritası bilinemez, boş kalır (yalnız Toplam'da sayılır).
// Yalnız boş olanı yazar (map IS NULL): yeniden çalıştırmak zararsız.
//
//   node tools/harita_doldur.mjs                 yerel veritabanı, yalnız sayar (bir şey yazmaz)
//   node tools/harita_doldur.mjs evet            yerel veritabanına yazar
//   node tools/harita_doldur.mjs --remote        canlı veritabanı, yalnız sayar
//   node tools/harita_doldur.mjs --remote evet   canlı veritabanına yazar

import { execSync } from 'node:child_process';
import { gunzipSync, constants } from 'node:zlib';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const remote = process.argv.includes('--remote');
const write = process.argv.includes('evet');
const where = remote ? '--remote' : '--local';
/** Haritaların geldiği gün (newsData.ts yeni-haritalar); öncesinde tek harita vardı. */
const MAPS_FROM = Date.UTC(2026, 9, 19);
/** Kayıt verisinin başından okunan bayt (gzip): JSON'un başındaki alanlar için yeter. */
const HEAD = 16384;
const PAGE = 200;

function query(sql) {
  const out = execSync(`npx wrangler d1 execute warsimbox ${where} --json --command "${sql.replace(/"/g, '\\"')}"`, { encoding: 'utf8', maxBuffer: 256 << 20, stdio: ['ignore', 'pipe', 'inherit'] });
  return JSON.parse(out.slice(out.indexOf('[')))[0].results;
}

/** Kesik gzip'in açılabilen başı (metin). */
function head(hex) {
  try {
    return gunzipSync(Buffer.from(hex, 'hex'), { finishFlush: constants.Z_SYNC_FLUSH }).toString('utf8');
  } catch {
    return '';
  }
}

const q = (s) => `'${String(s).replace(/'/g, "''")}'`;
const updates = [];
let saves = 0;
let found = 0;
for (let last = ''; ;) {
  const rows = query(`SELECT id, account_id, hex(substr(data, 1, ${HEAD})) AS head FROM saves WHERE id > ${q(last)} ORDER BY id LIMIT ${PAGE}`);
  if (!rows.length) break;
  for (const r of rows) {
    saves++;
    const text = head(r.head);
    const camp = /"campaign":"([^"]+)"/.exec(text)?.[1];
    if (!camp) continue;
    const map = /"mapId":"([a-z0-9_-]{2,24})"/.exec(text)?.[1] ?? 'anakara';
    found++;
    updates.push(`UPDATE campaigns SET map = ${q(map)} WHERE account_id = ${Number(r.account_id)} AND campaign = ${q(camp)} AND map IS NULL;`);
  }
  last = rows[rows.length - 1].id;
}
updates.push(`UPDATE campaigns SET map = 'anakara' WHERE map IS NULL AND updated < ${MAPS_FROM};`);

const before = query('SELECT COUNT(*) AS n, SUM(map IS NULL) AS bos FROM campaigns')[0];
console.log(`${remote ? 'Canlı' : 'Yerel'} veritabanı: ${saves} kayıt okundu, ${found} kayıtta harekât kimliği bulundu.`);
console.log(`Harekât: ${before.n}, haritası boş: ${before.bos ?? 0}.`);
if (!write) {
  console.log('Yalnız sayıldı; yazmak için sona "evet" ekle.');
  process.exit(0);
}
const dir = mkdtempSync(join(tmpdir(), 'harita-doldur-'));
const file = join(dir, 'doldur.sql');
writeFileSync(file, updates.join('\n'));
try {
  execSync(`npx wrangler d1 execute warsimbox ${where} --file "${file}"${remote ? ' --yes' : ''}`, { stdio: ['ignore', 'ignore', 'inherit'] });
} finally {
  rmSync(dir, { recursive: true, force: true });
}
const after = query('SELECT COUNT(*) AS n, SUM(map IS NULL) AS bos FROM campaigns')[0];
console.log(`Yazıldı. Haritası boş kalan harekât: ${after.bos ?? 0} / ${after.n}.`);
