// Uçak yakın çekimleri ve karşılaştırma paftası (model ya da doku değişince önce ve sonra):
//   node tools/ucak/yakin.mjs <çıktı klasörü> [tür ...] [--port=5349] [--gorunus=tam,burun,yan,kanat,takim,motor,park,alt,sogutucu]
//     Türler verilmezse Blender dokulu bütün uçaklar. Her tür için <tür>_<görünüş>.png ve 2×2 (ya da 3×2) pafta <tür>.jpg.
//   node tools/ucak/yakin.mjs <çıktı klasörü> [tür ...] --ucgen   üçgen sayıları (ayrıntılı, detay ağı, sade, park eden uçağın üç görünüşü) → ucgen.json
//   node tools/ucak/yakin.mjs <çıktı klasörü> tür ... --motor-olc   yıldız motor yüzünün yerleşimi (models.ts RADIAL_FACES)
//   node tools/ucak/yakin.mjs <çıktı klasörü> [uçak ...] --yuk   yüklü uçaklar (dış yükler ve askıları): uçak başına <uçak>_yuk.jpg,
//     her yük alttan (en çok 4) ve ilk iki yüke yakın. Uçaklar specs.ts kimliğiyle; verilmezse dış yükü olan bütün uçaklar.
//   node tools/ucak/yakin.mjs --karsilastir <önce klasörü> <sonra klasörü> <çıktı klasörü>
//     Aynı adlı paftaları yan yana koyar (solda önce, sağda sonra).
// Geçici tarayıcı profili (kullanıcının Chrome profiline dokunmaz), vite geliştirme sunucusu bu çalışma kopyasından.
import { spawn } from 'node:child_process';
import { mkdirSync, readdirSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
// Playwright tools/rec'in kendi node_modules'ünde (çalışma kopyasında yoksa PLAYWRIGHT_REC ile ana kopyanın tools/rec'i verilir)
const require = createRequire(join(process.env.PLAYWRIGHT_REC ?? join(ROOT, 'tools/rec'), 'package.json'));
const sharp = createRequire(import.meta.url)('sharp');
const args = process.argv.slice(2);

if (args[0] === '--karsilastir') {
  const [, a, b, out] = args;
  mkdirSync(out, { recursive: true });
  for (const f of readdirSync(a).filter((n) => n.endsWith('.jpg'))) {
    if (!existsSync(join(b, f))) continue;
    const ma = await sharp(join(a, f)).metadata();
    const w = ma.width;
    const h = ma.height;
    await sharp({ create: { width: w * 2 + 12, height: h, channels: 3, background: '#20262a' } })
      .composite([{ input: join(a, f), left: 0, top: 0 }, { input: join(b, f), left: w + 12, top: 0 }])
      .jpeg({ quality: 86 })
      .toFile(join(out, f));
    console.log(f);
  }
  process.exit(0);
}

const { chromium } = require('playwright-core');
const out = args[0];
const port = Number(args.find((a) => a.startsWith('--port='))?.slice(7) ?? 5349);
const views = (args.find((a) => a.startsWith('--gorunus='))?.slice(10) ?? 'tam,burun,yan,takim').split(',');
let kinds = args.slice(1).filter((a) => !a.startsWith('--'));
mkdirSync(out, { recursive: true });

const vite = spawn(process.execPath, [join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(port), '--strictPort', '--mode', 'erken'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((r) => vite.stdout.on('data', (d) => String(d).includes('Local') && r()));
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const p = await b.newPage();
  p.on('pageerror', (e) => console.log('HATA', e.message));
  p.on('console', (m) => m.type() === 'error' && console.log('KONSOL', m.text()));
  await p.goto(`http://localhost:${port}/ansiklopedi/`);
  if (!kinds.length) kinds = readdirSync(join(ROOT, 'public/ucak')).filter((n) => n.endsWith('.glb')).map((n) => n.slice(0, -4));
  // Üçgen bütçesi: türlerin ayrıntılı ve sade model üçgenleri, <çıktı>/ucgen.json (önce ve sonra karşılaştırmak için)
  if (args.includes('--ucgen')) {
    const res = {};
    for (const k of kinds) {
      res[k] = await p.evaluate(async (kind) => (await import('/tools/ucak/yakin.ts')).triCounts(kind), k);
      console.log(k.padEnd(12), JSON.stringify(res[k]));
    }
    writeFileSync(join(out, 'ucgen.json'), JSON.stringify(res, null, 1));
    kinds = [];
  }
  // Yıldız motor yüzü ölçümü (models.ts RADIAL_FACES): türler verilir, sonuç <çıktı>/motor_olcu.json
  if (args.includes('--motor-olc')) {
    const res = {};
    for (const k of kinds) {
      res[k] = await p.evaluate(async (kind) => (await import('/tools/ucak/yakin.ts')).radialFit(kind), k);
      console.log(k, JSON.stringify(res[k].props));
    }
    writeFileSync(join(out, 'motor_olcu.json'), JSON.stringify(res, null, 1));
    kinds = [];
  }
  // Yüklerin yerden yüksekliği: çizelge, 5 cm'den alçak olan işaretli
  if (args.includes('--yer')) {
    const ids = args.slice(1).some((a) => !a.startsWith('--')) ? kinds : await p.evaluate(async () => {
      const { SPEC_LIST } = await import('/src/sim/aircraft/specs.ts');
      const m = await import('/tools/ucak/yakin.ts');
      return SPEC_LIST.filter((x) => m.storeLoadouts(x.id).length).map((x) => x.id);
    });
    let bad = 0;
    const rows = [];
    for (const k of ids) {
      const list = await p.evaluate(async (id) => (await import('/tools/ucak/yakin.ts')).storeClearance(id), k);
      for (const r of list) {
        const low = Math.min(r.rest, r.level);
        if (low < 5) bad++;
        rows.push({ id: k, ...r });
        console.log(`${low < 5 ? '!' : ' '} ${k.padEnd(14)} ${r.lo.padEnd(10)} duruş ${String(r.rest).padStart(6)}  düz ${String(r.level).padStart(6)}  ${r.at}`);
      }
    }
    writeFileSync(join(out, 'yer.json'), JSON.stringify(rows, null, 1));
    console.log(`--- yerden 5 cm'den alçak yük: ${bad} / ${rows.length}`);
    kinds = [];
  }
  // Yüklü uçaklar: yük başına alttan görünüş, ilk iki yüke yakın
  if (args.includes('--yuk')) {
    if (!kinds.length || args.slice(1).filter((a) => !a.startsWith('--')).length === 0) {
      kinds = await p.evaluate(async () => {
        const { SPEC_LIST } = await import('/src/sim/aircraft/specs.ts');
        const m = await import('/tools/ucak/yakin.ts');
        return SPEC_LIST.filter((x) => m.storeLoadouts(x.id).length).map((x) => x.id);
      });
    }
    for (const k of kinds) {
      const los = await p.evaluate(async (id) => (await import('/tools/ucak/yakin.ts')).storeLoadouts(id), k);
      const tiles = [];
      const shots = [...los.slice(0, 4).map((lo) => [lo, false]), ...los.slice(0, 2).map((lo) => [lo, true])];
      for (const [lo, close] of shots) {
        const url = await p.evaluate(async ([id, l, c]) => (await import('/tools/ucak/yakin.ts')).loadShot(id, l, c), [k, lo, close]);
        if (!url) continue;
        const fn = join(out, `${k}_${lo}${close ? '_yakin' : ''}.png`);
        writeFileSync(fn, Buffer.from(url.split(',')[1], 'base64'));
        tiles.push(fn);
      }
      if (!tiles.length) continue;
      const tw = 640;
      const th = 400;
      const cols = Math.min(3, tiles.length);
      const rows = Math.ceil(tiles.length / cols);
      const comp = await Promise.all(tiles.map(async (fn, i) => ({ input: await sharp(fn).resize(tw, th).toBuffer(), left: (i % cols) * tw, top: Math.floor(i / cols) * th })));
      await sharp({ create: { width: tw * cols, height: th * rows, channels: 3, background: '#20262a' } }).composite(comp).jpeg({ quality: 88 }).toFile(join(out, `${k}_yuk.jpg`));
      console.log(k, los.join(' '));
    }
    kinds = [];
  }
  for (const k of kinds) {
    const tiles = [];
    for (const v of views) {
      const url = await p.evaluate(async ([kind, view]) => {
        const m = await import('/tools/ucak/yakin.ts');
        return m.closeShot(kind, view);
      }, [k, v]);
      const buf = Buffer.from(url.split(',')[1], 'base64');
      const f = join(out, `${k}_${v}.png`);
      writeFileSync(f, buf);
      tiles.push(f);
    }
    // Pafta: ikişerli satırlar, her kare yarı boyda (640×400)
    const tw = 640;
    const th = 400;
    const cols = 2;
    const rows = Math.ceil(tiles.length / cols);
    const comp = await Promise.all(tiles.map(async (f, i) => ({
      input: await sharp(f).resize(tw, th).toBuffer(), left: (i % cols) * tw, top: Math.floor(i / cols) * th,
    })));
    await sharp({ create: { width: tw * cols, height: th * rows, channels: 3, background: '#20262a' } })
      .composite(comp).jpeg({ quality: 88 }).toFile(join(out, `${k}.jpg`));
    console.log(k);
  }
} finally {
  await b.close();
  vite.kill();
}
