// Masaüstü uygulamasının paketini Cloudflare KV'ye yükler (2026-12-22). Sitenin dosya sınırı 25 MiB, paketler ~110 MB: dosya
// 24 MiB'lık parçalara bölünür (KV değer sınırı 25 MiB), parçalar `<yer>/<launcher sürümü>-<özet>/<i>` anahtarlarına, bilgisi
// `<yer>/son`'a yazılır, sonra o yerin eski parçaları silinir. Yer: Windows kurulumu `erken` ya da `ana`, Linux paketleri
// `<sürüm>-deb`, `<sürüm>-appimage` (türü dosyanın uzantısından). Sunucu (worker/index.ts `installer`) parçaları sırayla tek dosya
// olarak verir: /indir/dosya, /indir/dosya/deb, /indir/dosya/appimage; indirme sayfası public/indir/.
//
// Kullanım (proje kökünden). Windows kurulumu launcher/ içinde `npm run dist` ya da `npm run dist:erken` ile üretilir; Linux
// paketleri yalnız Linux'ta üretilir (.github/workflows/masaustu-linux.yml, GitHub'daki ön sürümden indirilir):
//   node tools/launcher/yukle.mjs launcher/dist-erken/WarSimBox-Erken-Kurulum-1.0.0.exe erken
//   node tools/launcher/yukle.mjs WarSimBox-Erken-1.0.0.deb erken
//   node tools/launcher/yukle.mjs launcher/dist/WarSimBox-Kurulum-1.0.0.exe ana
// Sona --local yazılırsa yerel deneme sunucusunun KV'sine (wrangler dev) yükler.
import { readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { basename, extname, join } from 'node:path';

const [file, edition, flag] = process.argv.slice(2);
const KINDS = { '.exe': 'win', '.deb': 'deb', '.appimage': 'appimage' };
const kind = file && KINDS[extname(file).toLowerCase()];
if (!kind || !['erken', 'ana'].includes(edition)) {
  console.error('kullanım: node tools/launcher/yukle.mjs <paket (.exe, .deb, .AppImage)> <erken|ana> [--local]');
  process.exit(1);
}
const where = flag === '--local' ? '--local' : '--remote';
const config = edition === 'erken' ? 'wrangler.erken.jsonc' : 'wrangler.jsonc';
const space = kind === 'win' ? edition : `${edition}-${kind}`;
const PART = 24 * 1024 * 1024;

const buf = readFileSync(file);
const sha256 = createHash('sha256').update(buf).digest('hex');
const version = JSON.parse(readFileSync('launcher/package.json', 'utf8')).version;
const prefix = `${space}/${version}-${sha256.slice(0, 12)}`;
const parts = Math.ceil(buf.length / PART);
const tmp = mkdtempSync(join(tmpdir(), 'wsb-kurulum-'));

/** wrangler kv (Windows'ta npx bir .cmd: kabukla; anahtar ve yollarda boşluk yok) */
const kv = (args, opts = {}) =>
  execFileSync('npx', ['wrangler', 'kv', ...args, '--binding', 'INDIR', '-c', config, where], { shell: true, encoding: 'utf8', ...opts });

try {
  for (let i = 0; i < parts; i++) {
    const p = join(tmp, `${i}.bin`);
    writeFileSync(p, buf.subarray(i * PART, Math.min(buf.length, (i + 1) * PART)));
    console.log(`parça ${i + 1}/${parts} yükleniyor`);
    kv(['key', 'put', `${prefix}/${i}`, '--path', p], { stdio: 'inherit' });
  }
  const meta = { version, file: basename(file), size: buf.length, parts, prefix, sha256, at: Date.now() };
  const m = join(tmp, 'son.json');
  writeFileSync(m, JSON.stringify(meta));
  kv(['key', 'put', `${space}/son`, '--path', m], { stdio: 'inherit' });
  console.log('bilgi yazıldı:', JSON.stringify(meta));
  // Bu yerin eski parçaları. wrangler çıktının başına sürüm satırı yazabiliyor: yalnız JSON dizisi alınır
  const out = kv(['key', 'list', '--prefix', `${space}/`]);
  const keys = JSON.parse(out.slice(out.indexOf('['), out.lastIndexOf(']') + 1));
  const old = keys.map((k) => k.name).filter((n) => n !== `${space}/son` && !n.startsWith(`${prefix}/`));
  for (const n of old) kv(['key', 'delete', n], { stdio: 'inherit' });
  if (old.length) console.log(`eski ${old.length} parça silindi`);
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
