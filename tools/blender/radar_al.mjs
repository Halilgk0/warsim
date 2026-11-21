// Radar sistemlerinin oyundaki geometrisini Blender'a aktarır (top.py okur). Oyunun kendi kodu çalışır (radarModels.ts
// radarRig): geçici tarayıcı profiliyle vite geliştirme sunucusunda kurulur, iki parça ayrı yazılır:
//   base (yerde duran kısım, yapı ekseninde), head (dönen anten, dönme ekseninde; offset ekseninin yüksekliği).
// Zemindeki ortak binalar (rig.grounds) yazılmaz: yapı yüzeyinde kalır. Biçim top_al.mjs ile aynı.
//   node tools/blender/radar_al.mjs [sistem ...]     (varsayılan hepsi) → tools/blender/cikti/radar/<sistem>.json
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
const require = createRequire(join(ROOT, 'tools/rec/package.json'));
const { chromium } = require('playwright-core');
const OUT = join(ROOT, 'tools/blender/cikti/radar');
const PORT = 5344;
mkdirSync(OUT, { recursive: true });

const vite = spawn(process.execPath, [join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((r) => vite.stdout.on('data', (d) => String(d).includes('Local') && r()));
const b = await chromium.launch({ channel: 'chrome', headless: true });
try {
  const p = await b.newPage();
  p.on('pageerror', (e) => console.log('HATA', e.message));
  await p.goto(`http://localhost:${PORT}/ansiklopedi/`);
  const all = await p.evaluate(async () => (await import('/src/sim/structures/radarSets.ts')).RADAR_SET_ORDER);
  const wanted = process.argv.slice(2);
  for (const id of wanted.length ? wanted : all) {
    const data = await p.evaluate(async (sid) => {
      const M = await import('/src/render/radarModels.ts');
      const rig = M.radarRig(sid);
      const toS = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);
      const hex = (r, gg, bb) => (Math.round(toS(r) * 255) << 16) | (Math.round(toS(gg) * 255) << 8) | Math.round(toS(bb) * 255);
      const r5 = (v) => Math.round(v * 1e5) / 1e5;
      const parts = [];
      for (const [name, batch, oy] of [['base', rig.base, 0], ['head', rig.head, rig.headY]]) {
        if (!batch) continue;
        const mesh = batch.build({ add() {} }, undefined);
        if (!mesh) continue;
        const geo = mesh.geometry;
        const pos = geo.getAttribute('position');
        const nrm = geo.getAttribute('normal');
        const col = geo.getAttribute('color');
        const surf = geo.getAttribute('surf');
        const o = { name, offset: [0, oy, 0], pos: [], nrm: [], col: [], surf: [] };
        for (let i = 0; i < pos.count; i++) {
          o.pos.push(r5(pos.getX(i)), r5(pos.getY(i)), r5(pos.getZ(i)));
          o.nrm.push(r5(nrm.getX(i)), r5(nrm.getY(i)), r5(nrm.getZ(i)));
          o.col.push(hex(col.getX(i), col.getY(i), col.getZ(i)));
          o.surf.push(Math.round(surf.getX(i)));
        }
        parts.push(o);
      }
      return { gun: sid, tip: null, parts };
    }, id);
    writeFileSync(join(OUT, `${id}.json`), JSON.stringify(data));
    console.log(id, data.parts.map((q) => `${q.name} ${q.pos.length / 9}`).join(', '));
  }
} finally {
  await b.close();
  vite.kill();
}
process.exit(0);
