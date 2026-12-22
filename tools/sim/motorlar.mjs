// Motorlar arası determinizm denetimi (çok oyunculu kilit adım):
//   node tools/sim/motorlar.mjs [dmath girdi sayısı=300000] [motorlar] [sim dakikası=10] [tohum=1] [bot=4]
//   node tools/sim/motorlar.mjs 300000 node,chromium,firefox,webkit 20
//   node tools/sim/motorlar.mjs 0 node,chromium,chromium:en 10        (yalnız simülasyon; chromium İngilizce arayüzle de)
// Aynı paket (tools/sim/motor_giris.ts) Node'da ve Playwright tarayıcılarında çalışır:
// - dmath: işlev başına çıktı özeti her motorda aynı olmalı (Math.* ile ayrışma sayısı da yazılır: tarayıcıların kendi Math.*'ı
//   birbirini tutmaz).
// - sim: aynı tohumla bot harekâtı (Anakara 200 km), başta ve her oyun dakikasında dünya özeti (sim/stateHash.ts); dizi her motorda
//   aynı olmalı. Tarayıcılar sayfayı yerel sunucudan (5291) ?lang=tr ile açar; ":en" eki İngilizce arayüzle çalıştırır (simülasyon
//   dile bakmamalı). Node hep Türkçe.
// Tarayıcılar: chromium (Playwright'ın), chrome (bilgisayardaki Chrome, geçici profille), firefox, webkit. Kurulum (bir kez):
//   cd tools/rec && npm i && npx playwright-core install chromium firefox webkit
// playwright-core başka yerdeyse: PLAYWRIGHT_CORE=<klasör>. Kullanıcının kendi Chrome profili hiç açılmaz.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync } from 'node:fs';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
const N = Number(process.argv[2] ?? 300000);
const ENGINES = (process.argv[3] ?? 'node,chromium,firefox,webkit').split(',');
const MINS = Number(process.argv[4] ?? 10);
const RUN = { minutes: MINS, bots: Number(process.argv[6] ?? 4), seed: Number(process.argv[5] ?? 1), map: 'anakara', size: 200000 };
const PORT = Number(process.env.PORT ?? 5291);
const OUT = join(ROOT, 'tools/sim/.out');
mkdirSync(OUT, { recursive: true });

function bundle(platform, format, file) {
  const out = join(OUT, file);
  const b = spawnSync(
    process.execPath,
    [join(ROOT, 'node_modules/esbuild/bin/esbuild'), join(ROOT, 'tools/sim/motor_giris.ts'), '--bundle', `--platform=${platform}`, `--format=${format}`, `--outfile=${out}`, '--log-level=error'],
    { stdio: 'inherit', cwd: ROOT },
  );
  if (b.status !== 0) process.exit(b.status ?? 1);
  return out;
}

function findPlaywright() {
  const tries = [process.env.PLAYWRIGHT_CORE, join(ROOT, 'tools/rec/node_modules/playwright-core'), join(ROOT, 'node_modules/playwright-core')];
  for (const t of tries) if (t && existsSync(join(t, 'package.json'))) return createRequire(import.meta.url)(t);
  return null;
}

/** Playwright'ın beklediği chromium sürümü yoksa kurulu herhangi bir chromium. */
function anyChromium() {
  const base = process.env.PLAYWRIGHT_BROWSERS_PATH ?? join(process.env.LOCALAPPDATA ?? '', 'ms-playwright');
  if (!existsSync(base)) return undefined;
  for (const d of readdirSync(base).filter((n) => /^chromium-\d+$/.test(n)).sort().reverse()) {
    for (const exe of ['chrome-win64/chrome.exe', 'chrome-win/chrome.exe', 'chrome-linux/chrome', 'chrome-mac/Chromium.app/Contents/MacOS/Chromium']) {
      if (existsSync(join(base, d, exe))) return join(base, d, exe);
    }
  }
  return undefined;
}

const results = new Map();

if (ENGINES.includes('node')) {
  const f = bundle('node', 'esm', 'motor_giris.mjs');
  await import(pathToFileURL(f).href);
  const api = globalThis.__motor;
  const r = { dmath: N > 0 ? api.dmath(N) : null, sim: MINS > 0 ? api.sim(RUN) : null };
  results.set(`node ${process.version}`, r);
  if (r.sim) console.log(`node: harita ${r.sim.mapMs.toFixed(0)} ms, ${MINS} dk ${(r.sim.stepMs / 1000).toFixed(1)} sn`);
}

const browsers = ENGINES.filter((e) => e !== 'node');
if (browsers.length) {
  const pw = findPlaywright();
  if (!pw) {
    console.error('playwright-core bulunamadı (PLAYWRIGHT_CORE=<klasör>)');
    process.exit(2);
  }
  const code = readFileSync(bundle('browser', 'iife', 'motor_giris.js'), 'utf8');
  // Boş sayfa ve paket yerel sunucudan (dil ?lang ile seçilir; about:blank'te localStorage yok)
  const server = createServer((req, res) => {
    if (req.url?.startsWith('/motor.js')) {
      res.writeHead(200, { 'content-type': 'text/javascript; charset=utf-8' });
      res.end(code);
    } else {
      res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
      res.end('<!DOCTYPE html><meta charset="utf-8"><title>motor</title><script src="/motor.js"></script>');
    }
  });
  await new Promise((ok) => server.listen(PORT, '127.0.0.1', ok));
  for (const spec of browsers) {
    const [name, lang = 'tr'] = spec.split(':');
    let browser;
    try {
      if (name === 'chrome') browser = await pw.chromium.launch({ channel: 'chrome', headless: true });
      else if (name === 'chromium') {
        try {
          browser = await pw.chromium.launch({ headless: true });
        } catch {
          browser = await pw.chromium.launch({ headless: true, executablePath: anyChromium() });
        }
      } else browser = await pw[name].launch({ headless: true });
    } catch (e) {
      console.log(`${name}: açılamadı (${String(e.message).split('\n')[0]})`);
      continue;
    }
    const page = await browser.newPage();
    const logs = [];
    page.on('console', (m) => logs.push(m.text()));
    page.on('pageerror', (e) => logs.push(`HATA ${e.message}`));
    await page.goto(`http://127.0.0.1:${PORT}/?lang=${lang}`);
    await page.waitForFunction(() => !!globalThis.__motor);
    const version = browser.version();
    const dmath = N > 0 ? await page.evaluate((n) => globalThis.__motor.dmath(n), N) : null;
    const sim = MINS > 0 ? await page.evaluate((o) => globalThis.__motor.sim(o), RUN) : null;
    const key = `${name}${lang !== 'tr' ? `:${lang}` : ''} ${version}`;
    results.set(key, { dmath, sim });
    if (sim) console.log(`${key}: harita ${sim.mapMs.toFixed(0)} ms, ${MINS} dk ${(sim.stepMs / 1000).toFixed(1)} sn, dil ${sim.lang}`);
    for (const l of logs) console.log(`  [${name}] ${l}`);
    await browser.close();
  }
  server.close();
}

const names = [...results.keys()];
if (!names.length) process.exit(1);
let same = true;

// dmath: her motorda Math.* ile ayrışma ve özetlerin eşitliği
const withDmath = names.filter((n) => results.get(n).dmath);
if (withDmath.length) {
  const fns = results.get(withDmath[0]).dmath.map((r) => r.name);
  console.log(`\ndmath (${N} rastgele + kenar girdi, işlev başına): özet, Math.* ile bit bit ayrışan sonuç sayısı, en büyük fark (ULP)`);
  console.log(['işlev'.padEnd(7), ...withDmath.map((n) => n.slice(0, 26).padEnd(27))].join(' '));
  let dmSame = true;
  for (const fn of fns) {
    const row = [fn.padEnd(7)];
    const ref = results.get(withDmath[0]).dmath.find((r) => r.name === fn).digest;
    for (const n of withDmath) {
      const r = results.get(n).dmath.find((x) => x.name === fn);
      const ok = r.digest === ref;
      if (!ok) dmSame = false;
      row.push(`${r.digest.slice(0, 8)}${ok ? ' ' : '!'} ${String(r.diff).padStart(6)} ${r.diff ? `≤${r.maxUlp}u` : ''}`.padEnd(27));
    }
    console.log(row.join(' '));
  }
  console.log(dmSame ? 'dmath özetleri bütün motorlarda AYNI' : 'UYARI: dmath özetleri motorlar arasında FARKLI (! işaretli)');
  same &&= dmSame;
}

// sim: özet dizileri
const withSim = names.filter((n) => results.get(n).sim);
if (withSim.length) {
  const ref = results.get(withSim[0]).sim.hashes;
  console.log(`\nsim (${RUN.map} ${RUN.size / 1000} km, ${RUN.bots + 1} bot taraf, tohum ${RUN.seed}, ${MINS} dk): dakika başına dünya özeti`);
  let simSame = true;
  for (const n of withSim) {
    const s = results.get(n).sim;
    const bad = s.hashes.findIndex((h, i) => h !== ref[i]);
    if (bad >= 0 || s.hashes.length !== ref.length) simSame = false;
    console.log(`${n.slice(0, 34).padEnd(35)} son ${s.hashes[s.hashes.length - 1]}  ${bad < 0 ? 'AYNI' : `FARKLI (${bad}. dk'dan)`}  uçak ${s.aircraft}, yapı ${s.structures}, bağlam dışı ${s.guard}`);
  }
  console.log(simSame ? 'sim özet dizileri bütün motorlarda AYNI' : 'UYARI: sim özet dizileri FARKLI');
  same &&= simSame;
}
process.exitCode = same ? 0 : 1;
