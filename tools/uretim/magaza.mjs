// Günlük mağazanın bölme resimleri: public/magaza/<uçak>-<görünüm>.webp (640×800). Oyunun modellerinden, geçici tarayıcı profiliyle
// (kullanıcının Chrome profiline dokunmaz) çizilir: magaza.ts, sahne src/render/bay.ts.
//   node tools/uretim/magaza.mjs                           bütün görünümler (239 resim)
//   node tools/uretim/magaza.mjs spitfire5:gece he177a5    yalnız bunlar (uçak adı: o uçağın bütün görünümleri)
// Uçağın modeli, görünüm ya da bölme sahnesi değişince yeniden çalıştır; kendiliğinden güncellenmez.
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import sharp from 'sharp';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
const { chromium } = createRequire(join(ROOT, 'tools/rec/package.json'))('playwright-core');
const OUT = process.env.OUT ?? join(ROOT, 'public/magaza');
const PORT = Number(process.env.PORT ?? 5344);
const MOD = '/tools/uretim/magaza.ts';
mkdirSync(OUT, { recursive: true });

const vite = spawn(process.execPath, [join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((r) => vite.stdout.on('data', (d) => String(d).includes('Local') && r()));
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
let total = 0;
try {
  const p = await b.newPage();
  p.on('pageerror', (e) => console.log('HATA', e.message));
  p.on('console', (m) => ['error', 'warning'].includes(m.type()) && console.log(m.type(), m.text().slice(0, 300)));
  await p.addInitScript(() => localStorage.setItem('warsim.lang', 'tr'));
  // Boş bir sayfa yeter (oyun yüklenmez): modül vite üzerinden gelir
  await p.goto(`http://localhost:${PORT}/ansiklopedi/`);
  const all = await p.evaluate(async (m) => (await import(m)).names(), MOD);
  const wanted = process.argv.slice(2);
  const names = wanted.length ? all.filter((n) => wanted.some((w) => n === w || n.startsWith(`${w}:`))) : all;
  for (const name of names) {
    // GENIS=1920x1080,900,-260: deneme çekimi (görüntü, tablanın eni, kayması)
    const wide = process.env.GENIS?.split(/[x,]/).map(Number);
    const url = await p.evaluate(async ([m, n, a]) => (await import(m)).shot(n, ...a), [MOD, name, wide ?? []]);
    const { size } = await sharp(Buffer.from(url.split(',')[1], 'base64')).resize(wide ? wide[0] : 640, wide ? wide[1] : 800, { kernel: 'lanczos3' }).webp({ quality: 76, effort: 6 })
      .toFile(join(OUT, `${name.replace(':', '-')}.webp`));
    total += size;
    if (wanted.length) console.log(name, `${(size / 1024).toFixed(0)} KB`);
  }
  console.log(`${names.length} resim, toplam ${(total / 1048576).toFixed(2)} MB`);
} finally {
  await b.close();
  vite.kill();
}
process.exit(0);
