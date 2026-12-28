// İniş takımı denetimi: her uçak modelinde tekerleklerin yere, bacakların ve kapakların gövdeye oturması (ölçüm takim.ts'te).
// Geçici tarayıcı profiliyle (kullanıcının Chrome profiline dokunmaz) vite geliştirme sunucusunda (erken kipi: bütün uçaklar) çalışır.
//   node tools/ucak/takim.mjs                         kodla kurulan modeller (Düşük ve Orta/Yüksek ayrıntı), çizelge
//   node tools/ucak/takim.mjs --glb                   ek olarak Blender modelleri (Orta/Yüksek, hangar)
//   node tools/ucak/takim.mjs --sheets <klasör>       göz denetimi tabakaları (--place game|fit|both; varsayılan both;
//                                                     game: eski yerleşim gearHeight, fit: oyunun şimdiki yerleşimi groundLift;
//                                                     --scale 2.5: büyük kareler, ayrıntıya yakından bakmak için)
//   node tools/ucak/takim.mjs --json <dosya> bf109g   yalnız verilen uçaklar, ölçümler JSON'a da
// Ortam: PORT (varsayılan 5348). Eşikler: teker yere ±3 cm, bacak/destek ucu gövdeye ≤ 3 cm boşluk, kapak üst kenarı ≤ 3 cm.
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
const require = createRequire(join(ROOT, 'tools/rec/package.json'));
const { chromium } = require('playwright-core');
const PORT = Number(process.env.PORT ?? 5348);

const argv = process.argv.slice(2);
const opt = (name) => {
  const i = argv.indexOf(name);
  if (i < 0) return null;
  const v = argv[i + 1];
  argv.splice(i, 2);
  return v;
};
const flag = (name) => {
  const i = argv.indexOf(name);
  if (i < 0) return false;
  argv.splice(i, 1);
  return true;
};
const glb = flag('--glb');
const sheetsDir = opt('--sheets');
const place = opt('--place') ?? 'both';
const scale = Number(opt('--scale') ?? 1);
const jsonOut = opt('--json');
const pay = opt('--pay');
const tail = flag('--kuyruk');
const only = argv.length ? argv : null;
const TOL = 0.03;

const vite = spawn(process.execPath, [join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(PORT), '--strictPort', '--mode', 'erken'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((r) => vite.stdout.on('data', (d) => String(d).includes('Local') && r()));
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });

const cm = (v) => (v === null || v === undefined || Number.isNaN(v) ? '   –  ' : (v * 100).toFixed(1).padStart(6));
const worst = (l) => (l.length ? l.reduce((a, v) => (Math.abs(v) > Math.abs(a) ? v : a), 0) : null);

/** Bir satırın kusurları (eşik dışı) ve özet sayıları. */
function judge(r) {
  const main = r.wheels.filter((w) => w.role === 'main');
  const rest = r.wheels.filter((w) => w.role !== 'main');
  const flags = [];
  const fitMain = worst(main.map((w) => w.fit));
  const fitRest = worst(rest.map((w) => w.fit));
  const gameMain = worst(main.map((w) => w.game));
  const gameRest = worst(rest.map((w) => w.game));
  const rollMain = worst(main.map((w) => w.roll));
  const hangarMain = worst(main.map((w) => w.hangar));
  if (!r.wheels.length) flags.push('tekerlek kaydı yok');
  if (fitRest !== null && Math.abs(fitRest) > TOL) flags.push(`${r.td ? 'kuyruk' : 'burun'} tekeri ${cm(fitRest).trim()} cm`);
  if (fitMain !== null && Math.abs(fitMain) > TOL) flags.push(`ana teker ${cm(fitMain).trim()} cm`);
  if (r.td && !rest.length) flags.push('kuyruk tekeri kaydı yok');
  const legs = r.points.map((p) => {
    if (p.a.none) return { ...p, bad: '2 m içinde gövde yok', v: null };
    if (p.a.out !== undefined) return { ...p, bad: `üst yüzeyin ${cm(p.a.out).trim()} cm üstünde`, v: p.a.gap };
    return { ...p, bad: p.a.gap > TOL ? `${cm(p.a.gap).trim()} cm boşluk` : null, v: p.a.gap };
  });
  for (const l of legs) if (l.bad) flags.push(`${l.what} (${l.x.toFixed(2)}, ${l.y.toFixed(2)}, ${l.z.toFixed(2)}) ${l.bad}`);
  const legGap = legs.length ? Math.max(...legs.map((l) => (l.v === null ? 9 : l.v))) : null;
  for (const d of r.doors) if ((d.worst !== null && d.worst > TOL) || d.none) flags.push(`kapak ${d.name} üst kenarı ${d.worst === null ? '' : `${cm(d.worst).trim()} cm`}${d.none ? ` (${d.none}/${d.n} noktanın 2 m içinde gövde yok)` : ''} boşlukta`);
  const doorGap = r.doors.length ? Math.max(...r.doors.map((d) => d.worst ?? 0)) : null;
  if (r.propClear !== null && r.propClear < 0.12) flags.push(`pervane ucu yerden ${cm(r.propClear).trim()} cm`);
  if (r.nonFinite) flags.push(`sonlu olmayan köşe verisi: ${r.nonFinite} sayı (sıfır boylu parça?)`);
  if (r.frameClear !== null && r.frameClear < 0) flags.push(`gövde yere gömülü ${cm(r.frameClear).trim()} cm (${r.frameLowAt.map((v) => v.toFixed(2)).join(', ')})`);
  return { flags, fitMain, fitRest, gameMain, gameRest, rollMain, hangarMain, legGap, doorGap };
}

function table(rows, title) {
  console.log(`\n=== ${title} (${rows.length} model; cm) ===`);
  console.log('model         düzen   açı    gh   lift | eski:  ana  öbür  koşu hangar | şimdi: öbür | bacak kapak | pervane gövde | üçgen (takım)');
  const out = [];
  for (const r of rows) {
    const j = judge(r);
    out.push({ ...r, judge: j });
    console.log(
      `${r.kind.padEnd(13)} ${(r.td ? 'kuyruk' : 'burun').padEnd(6)} ${r.deg.toFixed(1).padStart(4)} ${r.gh.toFixed(2).padStart(5)} ${(r.lift ?? NaN).toFixed(3).padStart(6)} |`
      + ` ${cm(j.gameMain)}${cm(j.gameRest)}${cm(j.rollMain)}${cm(j.hangarMain)} | ${cm(j.fitRest)}        | ${cm(j.legGap)}${cm(j.doorGap)} | ${cm(r.propClear)}${cm(r.frameClear)} | ${String(r.tris).padStart(6)} (${r.gearTris})`
      + (j.flags.length ? `\n    ! ${j.flags.join('\n    ! ')}` : ''),
    );
  }
  const n = out.filter((r) => r.judge.flags.length).length;
  console.log(`--- kusurlu: ${n} / ${out.length}`);
  // gap: yalnız boşluklar (+) sıralanır; gömülü uç (−) gövdenin içindedir, kusur değil
  const top = (key, label, gap = false) => {
    const l = out.filter((r) => r.judge[key] !== null && (!gap || r.judge[key] > 0))
      .sort((a, b2) => (gap ? b2.judge[key] - a.judge[key] : Math.abs(b2.judge[key]) - Math.abs(a.judge[key]))).slice(0, 8);
    console.log(`en kötü ${label}: ${l.map((r) => `${r.kind} ${cm(r.judge[key]).trim()}`).join(', ') || 'yok'}`);
  };
  top('gameMain', 'eski yerleşimde (gearHeight) duruşta ana teker');
  top('rollMain', 'eski yerleşimde kalkış koşusunda ana teker');
  top('hangarMain', 'eski hangar vitrininde ana teker');
  top('fitRest', 'şimdiki yerleşimde (groundLift) kuyruk/burun tekeri');
  top('legGap', 'bacak/destek ucu boşluğu', true);
  top('doorGap', 'kapak üst kenarı boşluğu', true);
  const fixed = out.filter((r) => r.doorFix?.length);
  console.log(`kapağı kodda gövdeye uzatılan (fitDoors; Blender modeline yüklemede aynı kayma, yeniden pişirmede kendiliğinden): ${fixed.length} model: ${fixed.map((r) => r.kind).join(' ')}`);
  return out;
}

const result = {};
try {
  const p = await b.newPage();
  p.on('pageerror', (e) => console.log('HATA', e.message));
  p.on('console', (m) => m.type() === 'error' && console.log('konsol:', m.text()));
  await p.goto(`http://localhost:${PORT}/ansiklopedi/`);
  if (pay) {
    // Kalkış ve inişte kuyruk ile egzozun pistten en az yüksekliği: node tools/sim/calistir.mjs govde_acisi hepsi seri=a.json (parça parça), sonra --pay a.json,b.json
    const seri = Object.assign({}, ...pay.split(',').map((f) => JSON.parse(readFileSync(f, 'utf8'))));
    const rows = await p.evaluate(async (s) => {
      const M = await import('/tools/ucak/takim.ts');
      return Object.entries(s).map(([id, v]) => M.tailClear(id, v, 1)).filter(Boolean);
    }, seri);
    for (const r of rows.sort((a, c) => Math.min(a.up, a.dn) - Math.min(c.up, c.dn))) console.log(`${Math.min(r.up, r.dn) < 0.3 ? '!' : ' '} ${r.id.padEnd(14)} kalkış ${r.up.toFixed(2).padStart(5)} m (${r.upAng.toFixed(1)}°, ${r.upT.toFixed(1)} sn)  iniş ${r.dn.toFixed(2).padStart(5)} m (${r.dnAng.toFixed(1)}°)${r.flame === null ? '' : `  alevin ucu ${r.flame.toFixed(2)} m`}`);
  }
  if (tail) {
    // Kuyruk payı: kalkışta burun en çok kaç derece kalkabilir (ops.ts liftoffAngle bunun altında kalmalı)
    const rows = await p.evaluate(async (o) => {
      const M = await import('/tools/ucak/takim.ts');
      return M.kinds().filter((k) => !o || o.includes(k.kind)).map((k) => ({ ...M.tailStrike(k, 1), pay: M.tailStrike(k, 1, 0.42).strike }));
    }, only);
    for (const r of rows.sort((a, c) => a.strike - c.strike)) console.log(`${r.kind.padEnd(13)} ${(r.td ? 'kuyruk' : 'burun').padEnd(6)} duruş ${r.rest.toFixed(1).padStart(4)}°  kuyruk değer ${r.strike.toFixed(1).padStart(5)}°  42 cm payla ${r.pay.toFixed(1).padStart(5)}°  (${r.at.map((v) => v.toFixed(2)).join(', ')})  ${r.ids.join(' ')}`);
    if (jsonOut) writeFileSync(jsonOut, JSON.stringify(rows, null, 1));
  }
  for (const detail of tail || pay ? [] : [0, 1]) {
    const rows = await p.evaluate(async ([d, o]) => (await import('/tools/ucak/takim.ts')).measureAll(d, o ?? undefined), [detail, only]);
    result[`kod${detail}`] = table(rows, detail ? 'kodla kurulan, Orta/Yüksek ayrıntı' : 'kodla kurulan, Düşük ayrıntı');
  }
  if (glb) {
    await p.evaluate(async () => (await import('/src/render/models.ts')).loadAllSkins());
    const rows = await p.evaluate(async (o) => (await import('/tools/ucak/takim.ts')).measureAll(1, o ?? undefined), only);
    result.glb = table(rows, 'Blender modelleri (Orta/Yüksek, hangar)');
  }
  if (sheetsDir) {
    mkdirSync(sheetsDir, { recursive: true });
    const all = await p.evaluate(async () => (await import('/tools/ucak/takim.ts')).kinds().map((k) => k.kind));
    const list = only ?? all;
    const PER = scale > 1 ? Math.max(2, Math.round(10 / scale)) : 10;
    for (const pl of place === 'both' ? ['game', 'fit'] : [place]) {
      for (let i = 0; i < list.length; i += PER) {
        const part = list.slice(i, i + PER);
        const title = `${pl === 'game' ? 'eski yerleşim (gearHeight)' : 'şimdiki yerleşim (groundLift)'} · ${glb ? 'Blender' : 'kod'} · ${i / PER + 1}`;
        const url = await p.evaluate(async ([l, pp, t, sc]) => (await import('/tools/ucak/takim.ts')).sheet(l, pp, t, sc), [part, pl, title, scale]);
        const f = join(sheetsDir, `takim_${pl}_${String(i / PER + 1).padStart(2, '0')}.jpg`);
        writeFileSync(f, Buffer.from(url.split(',')[1], 'base64'));
        console.log(f);
      }
    }
  }
  if (jsonOut) writeFileSync(jsonOut, JSON.stringify(result, null, 1));
} finally {
  await b.close();
  vite.kill();
}
