// Askıların üst kenarı baştan sona kanadın (gövdenin) altında mı, arada boşluk var mı, kanadın üstünden çıkıyor mu (2027-01-01; kullanıcı
// Buccaneer'in füze askısını uçaktan ayrı görmüştü). Her uçağın her hazır yükü, oyunun kendi modelinde.
//   node tools/ucak/aski.mjs [uçak ...] [--jet] [--port=5348]     uçak verilirse hepsini, verilmezse yalnız kusurluları yazar
// "kanatsız": üst kenarın kanadın dışında kalan payı (%6'ya kadar hoş görülür), "boşluk" ve "üstten taşma" metre. Javelin'in Firestreak
// askısı bilerek sayılır: gerçeğinde kökünün sivri kaportası hücum kenarının önüne uzar. Askısız (ASKI YOK): gövdeye yaslı tanklar.
// Geçici tarayıcı profili, vite geliştirme sunucusu bu çalışma kopyasından.
import { spawn } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
const { chromium } = createRequire(join(process.env.PLAYWRIGHT_REC ?? join(ROOT, 'tools/rec'), 'package.json'))('playwright-core');
const args = process.argv.slice(2);
const port = Number(args.find((a) => a.startsWith('--port='))?.slice(7) ?? 5348);
const asked = args.filter((a) => !a.startsWith('--'));

/** Sayfada çalışır: verilen uçakların yükleri, [uçak, askı|yük|adet, ölçü ya da ileti]. */
async function scan(ids) {
  const M = await import('/src/render/models.ts');
  const { SPEC_LIST } = await import('/src/sim/aircraft/specs.ts');
  const { STORES, pylonsOf } = await import('/src/sim/aircraft/stores.ts');
  const probe = M.buildAircraftModel('p51', { gear: false, detail: 1 });
  // three'yi modelin kendisinden al
  const V3 = probe.root.position.constructor, M4 = probe.root.matrixWorld.constructor;
  const out = [];
  const list = SPEC_LIST.filter((s) => s.hardpoints?.length && ids.includes(s.id));
  for (const sp of list) {
    let m;
    try { m = M.buildAircraftModel(sp.model, { gear: false, detail: 1 }); } catch (e) { out.push([sp.id, 'MODEL', e.message]); continue; }
    m.root.updateMatrixWorld(true);
    // Üçgenler (dünya ekseni)
    const tri = [];
    m.root.traverse((o) => {
      if (!o.isMesh || !o.visible) return;
      const g = o.geometry, pos = g.attributes.position, ix = g.index, n = ix ? ix.count : pos.count;
      const v = Array.from({ length: pos.count }, (_, i) => new V3().fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld));
      for (let i = 0; i < n; i += 3) { const a = v[ix ? ix.getX(i) : i], c = v[ix ? ix.getX(i + 1) : i + 1], d = v[ix ? ix.getX(i + 2) : i + 2]; if (a && c && d) tri.push([a, c, d]); }
    });
    // (x,z)'de kanadın/gövdenin alt ve üst yüzü
    const H = new Map();
    const kutu = 0.25;
    for (const t of tri) {
      const x0 = Math.min(t[0].x, t[1].x, t[2].x), x1 = Math.max(t[0].x, t[1].x, t[2].x), z0 = Math.min(t[0].z, t[1].z, t[2].z), z1 = Math.max(t[0].z, t[1].z, t[2].z);
      for (let i = Math.floor(x0 / kutu); i <= Math.floor(x1 / kutu); i++) for (let k = Math.floor(z0 / kutu); k <= Math.floor(z1 / kutu); k++) { const a = i + '|' + k; (H.get(a) ?? H.set(a, []).get(a)).push(t); }
    }
    const dik = (x, z) => {
      const ys = [];
      for (const [a, c, d] of H.get(Math.floor(x / kutu) + '|' + Math.floor(z / kutu)) ?? []) {
        const D = (c.z - d.z) * (a.x - d.x) + (d.x - c.x) * (a.z - d.z);
        if (Math.abs(D) < 1e-9) continue;
        const u = ((c.z - d.z) * (x - d.x) + (d.x - c.x) * (z - d.z)) / D, w = ((d.z - a.z) * (x - d.x) + (a.x - d.x) * (z - d.z)) / D;
        if (u < -1e-4 || w < -1e-4 || u + w > 1.0001) continue;
        ys.push(u * a.y + w * c.y + (1 - u - w) * d.y);
      }
      return ys.sort((q, e) => q - e);
    };
    const gor = new Set();
    for (const h of sp.hardpoints) for (const lo of sp.loadouts) for (const pl of lo.place) {
      if (pl.hp !== h.id || h.kind === 'bay' || h.kind === 'cheek' || h.kind === 'tip') continue;
      const key = h.id + '|' + pl.store + '|' + pl.n;
      if (gor.has(key)) continue;
      gor.add(key);
      const st = STORES[pl.store];
      let ms;
      try { ms = M.buildStoreMeshes(sp.model, sp, [{ hp: h.id, store: st, n0: pl.n * pylonsOf(h, pl), side: pl.side }], 1); } catch (e) { out.push([sp.id, key, 'HATA ' + e.message]); continue; }
      const sm = ms[0];
      if (!sm) { continue; }
      const kid = sm.children[0];
      if (!kid) { out.push([sp.id, key, 'ASKI YOK']); continue; }
      // Askının köşeleri: örnek başına bir küme; tek parça rafta yan başına
      const g = kid.geometry.attributes.position, mx = new M4(), kume = [];
      for (let i = 0; i < kid.count; i++) {
        kid.getMatrixAt(i, mx);
        const P = []; for (let k = 0; k < g.count; k++) P.push(new V3().fromBufferAttribute(g, k).applyMatrix4(mx));
        if (kid.userData.rack && h.kind !== 'center') { kume.push({ p: P.filter((q) => q.x > 0) }); } else if (P.reduce((s, q) => s + q.x, 0) >= -1e-3 * P.length || h.kind === 'center') kume.push({ p: P });
      }
      let en = null;
      for (const c of kume) {
        if (!c.p.length) continue;
        const ym = Math.max(...c.p.map((q) => q.y));
        const ust = c.p.filter((q) => q.y > ym - 0.05);
        const xm = ust.reduce((a, q) => a + q.x, 0) / ust.length, za = Math.min(...ust.map((q) => q.z)), zb = Math.max(...ust.map((q) => q.z));
        let acik = 0, bos = 0, tas = 0; const N = 16;
        for (let i = 0; i < N; i++) {
          const z = za + 0.02 + ((zb - za - 0.04) * i) / (N - 1);
          const yer = ust.filter((q) => Math.abs(q.z - z) < Math.max(0.08, (zb - za) / 8));
          const yy = yer.length ? Math.max(...yer.map((q) => q.y)) : ym;
          const ys = dik(xm, z);
          if (!ys.length) { acik++; continue; }
          if (ys[0] > yy + 0.004) bos = Math.max(bos, ys[0] - yy);
          if (yy > ys[ys.length - 1] + 0.004) tas = Math.max(tas, yy - ys[ys.length - 1]);
        }
        const s = { x: +xm.toFixed(2), za: +za.toFixed(2), zb: +zb.toFixed(2), acik: Math.round((acik / N) * 100), bos: +bos.toFixed(3), tas: +tas.toFixed(3) };
        if (!en || s.acik * 10 + s.bos * 1000 + s.tas * 1000 > en.acik * 10 + en.bos * 1000 + en.tas * 1000) en = s;
      }
      out.push([sp.id, key, en]);
    }
  }
  return out;
}

const vite = spawn(process.execPath, [join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(port), '--strictPort', '--mode', 'erken'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((r) => vite.stdout.on('data', (d) => String(d).includes('Local') && r()));
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
let bad = 0;
try {
  const open = async () => {
    const p = await b.newPage();
    p.on('pageerror', (e) => console.log('HATA', e.message.slice(0, 400)));
    await p.route('**/bos.html', (r) => r.fulfill({ contentType: 'text/html', body: '<!doctype html><body></body>' }));
    await p.goto(`http://localhost:${port}/bos.html`);
    return p;
  };
  const first = await open();
  const ids = asked.length ? asked : await first.evaluate(async (jet) => (await import('/src/sim/aircraft/specs.ts')).SPEC_LIST
    .filter((s) => s.hardpoints?.length && (!jet || s.generation?.startsWith('J'))).map((s) => s.id), args.includes('--jet'));
  // Beş sayfa, uçaklar sırayla dağıtılır
  const pages = [first, ...(await Promise.all(Array.from({ length: Math.min(5, ids.length) - 1 }, open)))];
  const rows = (await Promise.all(pages.map((p, i) => p.evaluate(scan, ids.filter((_, k) => k % pages.length === i))))).flat();
  for (const [id, key, s] of rows) {
    if (typeof s === 'string') {
      if (asked.length || s !== 'ASKI YOK') console.log('!', id, key, s);
      continue;
    }
    const poor = s.acik > 6 || s.bos > 0.008 || s.tas > 0.008;
    if (poor) bad++;
    if (poor || asked.length) console.log(poor ? 'KUSUR' : 'tamam', id, key, 'x', s.x, 'z', s.za, '…', s.zb, `| kanatsız %${s.acik}, boşluk ${s.bos}, üstten taşma ${s.tas}`);
  }
  console.log(`${rows.length} yük bakıldı, ${bad} kusurlu`);
} finally {
  await b.close();
  vite.kill();
}
process.exit(bad ? 1 : 0);
