// İnşa menüsünün maketleri: public/uretim/raf-<tür>.webp (renkli) ve raf-<tür>-cizgi.webp (teknik çizim; araştırma isteyen yapı ve
// ayrıntı kartı). Oyunun modellerinden, geçici tarayıcı profiliyle (kullanıcının Chrome profiline dokunmaz) çizilir: yapilar.ts.
//   node tools/uretim/yapilar.mjs                  bütün maketler
//   node tools/uretim/yapilar.mjs store park       yalnız bunlar
// Yapının modeli değişince ya da rafa yeni yapı eklenince çalıştır; kendiliğinden güncellenmez. Sonunda çizimlerin taban köşelerini
// yazar: değişen satırı src/ui/build.ts EDGES'e geçir (ölçü çizgileri oraya oturur).
import { spawn } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import sharp from 'sharp';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
const { chromium } = createRequire(join(ROOT, 'tools/rec/package.json'))('playwright-core');
const OUT = join(ROOT, 'public/uretim');
const PORT = 5341;
const MOD = '/tools/uretim/yapilar.ts';

/** Maketin dolu kutusu ve tabanının üç köşesi: solda, önde ve sağda en uçtaki dolu pikseller. */
async function measure(png) {
  const { data, info } = await sharp(png).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const full = (x, y) => data[(y * info.width + x) * 4 + 3] > 40;
  let [x0, y0, x1, y1] = [info.width, info.height, -1, -1];
  for (let y = 0; y < info.height; y++) for (let x = 0; x < info.width; x++) if (full(x, y)) [x0, y0, x1, y1] = [Math.min(x0, x), Math.min(y0, y), Math.max(x1, x), Math.max(y1, y)];
  const w = x1 - x0 + 1;
  const h = y1 - y0 + 1;
  const low = (x) => { for (let y = y1; ; y--) if (full(x, y)) return (y - y0) / h; };
  const row = Array.from({ length: w }, (_, i) => x0 + i).filter((x) => full(x, y1));
  const front = ((row[0] + row[row.length - 1]) / 2 - x0) / w;
  return { box: { left: x0, top: y0, width: w, height: h }, edge: [w / h, low(x0), front, low(x1)].map((v) => Number(v.toFixed(3))) };
}

const vite = spawn(process.execPath, [join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((r) => vite.stdout.on('data', (d) => String(d).includes('Local') && r()));
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  p.on('pageerror', (e) => console.log('HATA', e.message));
  await p.addInitScript(() => {
    localStorage.setItem('warsim.lang', 'tr');
    localStorage.setItem('warsim.settings.v2', JSON.stringify({ graphics: { quality: 'high', resolution: '1', dayCycle: false, auto: false } }));
  });
  await p.goto(`http://localhost:${PORT}/`, { waitUntil: 'domcontentloaded' });
  const ready = (mode) => p.waitForFunction((m) => window.game?.mode === m && document.getElementById('loading').classList.contains('hidden'), mode, { timeout: 240000, polling: 400 });
  await ready('menu');
  const all = await p.evaluate(async (m) => (await import(m)).names(), MOD);
  const wanted = process.argv.slice(2);
  const names = wanted.length ? all.filter((n) => wanted.includes(n)) : all;
  const edges = [];
  let playing = false;
  for (const name of names) {
    if (!playing && (await p.evaluate(async ([m, n]) => (await import(m)).needsGame(n), [MOD, name]))) {
      await p.evaluate(() => { window.game.modals.close(); window.game.newCampaign('Maket', 1, 'anakara', 200000); });
      await p.waitForTimeout(1500);
      await ready('play');
      await p.evaluate(() => window.game.setTimeScale(0));
      playing = true;
    }
    const s = await p.evaluate(async ([m, n]) => (await import(m)).shot(n), [MOD, name]);
    const png = (url) => Buffer.from(url.split(',')[1], 'base64');
    const { box, edge } = await measure(png(s.color));
    const save = (src, w, o, suffix) => sharp(src).extract(box).resize(w, 300, { fit: 'inside', withoutEnlargement: true }).webp(o).toFile(join(OUT, `raf-${name}${suffix}.webp`));
    const size = [(await save(png(s.color), 400, { quality: 78, alphaQuality: 88 }, '')).size];
    if (name !== 'roaddel') size.push((await save(png(s.line), 340, { quality: 60, alphaQuality: 80 }, '-cizgi')).size);
    console.log(name, `${box.width}×${box.height}`, size.map((v) => `${(v / 1024).toFixed(1)} KB`).join(' + '));
    edges.push(`  ${name}: [${edge.join(', ')}],`);
  }
  console.log(`\nTaban köşeleri (src/ui/build.ts EDGES; üs, batarya, radar, fabrika ve yol orada yok):\n${edges.join('\n')}`);
} finally {
  await b.close();
  vite.kill();
}
process.exit(0);
