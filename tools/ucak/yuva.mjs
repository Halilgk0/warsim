// İniş takımının yuvaya oturması (oyunda toplanan takım: src/render/gearMotion.ts; çizelge src/render/gearTuck.ts):
//   node tools/ucak/yuva.mjs [tür ...]                     hesap ve çizelge: önce ve sonra dışarıda kalan (en derin nokta, pay), dosyaya yazmaz
//   node tools/ucak/yuva.mjs --yaz [tür ...]               sonucu gearTuck.ts'e yazar (türler verilirse yalnız onların satırları değişir)
//   node tools/ucak/yuva.mjs --tabaka <klasör> [tür ...]   göz denetimi: takımın toplanma kareleri (önden, alttan, arkadan), tabaka başına 6 uçak
//   node tools/ucak/yuva.mjs --teker [tür ...]             dönen tekerler: sayısı, yuvarlaklığı, aksı (iki ayrıntı düzeyinde)
//     [--port=5347]. Türler verilmezse katalogdaki bütün modeller. Takımı ya da gövdesi değişen uçakta: --yaz <tür>, sonra --tabaka ile bak.
// Geçici tarayıcı profili (kullanıcının Chrome profiline dokunmaz), vite geliştirme sunucusu bu çalışma kopyasından. Hesap sayfada: yuva.ts.
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
// Playwright tools/rec'in kendi node_modules'ünde (çalışma kopyasında yoksa PLAYWRIGHT_REC ile ana kopyanın tools/rec'i verilir)
const { chromium } = createRequire(join(process.env.PLAYWRIGHT_REC ?? join(ROOT, 'tools/rec'), 'package.json'))('playwright-core');
const sharp = createRequire(import.meta.url)('sharp');
const TABLE = join(ROOT, 'src/render/gearTuck.ts');
const args = process.argv.slice(2);
const port = Number(args.find((a) => a.startsWith('--port='))?.slice(7) ?? 5347);
const write = args.includes('--yaz');
const wheels = args.includes('--teker');
const at = args.indexOf('--tabaka');
const sheets = at >= 0 ? args[at + 1] : null;
let kinds = args.filter((a, i) => !a.startsWith('--') && (at < 0 || i !== at + 1));

const vite = spawn(process.execPath, [join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(port), '--strictPort', '--mode', 'erken'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((r) => vite.stdout.on('data', (d) => String(d).includes('Local') && r()));
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });

/** Listeyi 6 sayfada paralel işler; fn sayfada çalışır (uçak ve seçenek alır). */
async function pool(list, fn, opt) {
  const out = new Array(list.length).fill(null);
  let k = 0;
  await Promise.all(Array.from({ length: Math.min(6, list.length) }, async () => {
    const p = await b.newPage();
    p.on('pageerror', (e) => console.log('HATA', e.message));
    await p.route('**/bos.html', (r) => r.fulfill({ contentType: 'text/html', body: '<!doctype html><body></body>' }));
    await p.goto(`http://localhost:${port}/bos.html`);
    while (k < list.length) {
      const i = k++;
      out[i] = await p.evaluate(fn, [list[i], opt]).catch((e) => void console.log('!!', list[i], String(e).slice(0, 200)));
    }
    await p.close();
  }));
  return out;
}

const cm = (v) => (v * 100).toFixed(1);
const part = (r) => `${cm(r[1])} cm %${Math.round(r[2] * 100)}`;
/** Satırın sondaki varsayılan değerleri yazılmaz (gearMotion.ts Tuck). */
const REST = [90, 0, 0, 0, 0, 1, 1, 1, 0];
const short = (t) => {
  const o = [...t];
  while (o.length > 1 && o.at(-1) === REST[o.length - 1]) o.pop();
  return o;
};

try {
  if (!kinds.length) kinds = (await pool([0], async () => [...new Set((await import('/src/sim/aircraft/specs.ts')).SPEC_LIST.map((s) => s.model))]))[0];
  if (sheets) {
    mkdirSync(sheets, { recursive: true });
    const pics = await pool(kinds, async ([k]) => (await import('/tools/ucak/yuva.ts')).sheet(k));
    const list = kinds.map((k, i) => ({ k, d: pics[i] })).filter((q) => q.d);
    for (let i = 0; i < list.length; i += 6) {
      const im = await Promise.all(list.slice(i, i + 6).map(async ({ d }) => {
        const buf = Buffer.from(d.split(',')[1], 'base64');
        return { buf, ...(await sharp(buf).metadata()) };
      }));
      let y = 0;
      const file = join(sheets, `yuva_${String(i / 6).padStart(2, '0')}.jpg`);
      await sharp({ create: { width: Math.max(...im.map((q) => q.width)), height: im.reduce((a, q) => a + q.height, 0), channels: 3, background: '#ffffff' } })
        .composite(im.map((q) => ({ input: q.buf, left: 0, top: (y += q.height) - q.height })))
        .jpeg({ quality: 86 })
        .toFile(file);
      console.log(file, list.slice(i, i + 6).map((q) => q.k).join(' '));
    }
  } else if (wheels) {
    for (const detail of [1, 0]) {
      const res = await pool(kinds, async ([k, d]) => (await import('/tools/ucak/yuva.ts')).spinning(k, d), detail);
      console.log(detail ? 'Orta ve üstü' : 'Düşük');
      kinds.forEach((k, i) => console.log(' ', k.padEnd(12), res[i]?.join('  ') || 'dönen teker yok'));
    }
  } else {
    const res = await pool(kinds, async ([k]) => (await import('/tools/ucak/yuva.ts')).solve(k));
    kinds.forEach((k, i) => {
      for (const r of res[i] ?? []) console.log(k.padEnd(12), r.base.padEnd(10), part(r.was).padEnd(16), '→', part(r.out).padEnd(16), JSON.stringify(short(r.t)));
    });
    if (write) {
      const src = readFileSync(TABLE, 'utf8').replaceAll('\r\n', '\n');
      const mark = 'export const TUCK';
      const rows = new Map([...src.slice(src.indexOf(mark)).matchAll(/^ {2}(\w+): (\{.*\}),$/gm)].map((m) => [m[1], m[2]]));
      kinds.forEach((k, i) => {
        if (!res[i]) return;
        const l = res[i].map((r) => [r.base, short(r.t)]).filter(([, t]) => t.length > 1 || t[0] !== REST[0]);
        if (l.length) rows.set(k, `{ ${l.map(([n, t]) => `${n}: [${t.join(', ')}]`).join(', ')} }`);
        else rows.delete(k);
      });
      writeFileSync(TABLE, `${src.slice(0, src.indexOf(mark))}export const TUCK: Record<string, Record<string, readonly number[]>> = {\n${[...rows].map(([k, v]) => `  ${k}: ${v},\n`).join('')}};\n`);
      console.log(`${rows.size} uçağın satırı yazıldı: ${TABLE}`);
    }
  }
} finally {
  await b.close();
  vite.kill();
}
