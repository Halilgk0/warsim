// Işıyan parçaların parlamasını ekler: node parla.mjs <klasör> <ad…>  (<ad>.png + <ad>_isik.png → <ad>_p.png)
// Parlama öğenin üstüne ekleme ile, dışına saydam hâle olarak gelir (koyu zeminde ışık gibi durur).
import { createRequire } from 'node:module';
const require = createRequire(new URL('../../../package.json', import.meta.url));
const sharp = require('sharp');
const [dir, ...names] = process.argv.slice(2);
const GUC = Number(process.env.GUC ?? 1);
for (const n of names) {
  const { data: a, info } = await sharp(`${dir}/${n}.png`).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const { width: w, height: h } = info;
  const e = await sharp(`${dir}/${n}_isik.png`).ensureAlpha().raw().toBuffer();
  // Önçarpımlı ışık
  const pre = Buffer.alloc(w * h * 3);
  for (let i = 0; i < w * h; i++) {
    const k = e[i * 4 + 3] / 255;
    for (let c = 0; c < 3; c++) pre[i * 3 + c] = Math.round(e[i * 4 + c] * k);
  }
  const blur = async (s) => sharp(pre, { raw: { width: w, height: h, channels: 3 } }).blur(s).raw().toBuffer();
  const b1 = await blur(w * 0.010), b2 = await blur(w * 0.032);
  const out = Buffer.alloc(w * h * 4);
  for (let i = 0; i < w * h; i++) {
    const al = a[i * 4 + 3] / 255;
    const g = [0, 1, 2].map((c) => (b1[i * 3 + c] * 0.55 + b2[i * 3 + c] * 0.75) * GUC);
    const p = [0, 1, 2].map((c) => a[i * 4 + c] * al + g[c]);
    const ga = Math.min(1, Math.max(...g) / 255);
    const oa = al + (1 - al) * ga;
    for (let c = 0; c < 3; c++) out[i * 4 + c] = oa > 0.002 ? Math.max(0, Math.min(255, Math.round(p[c] / oa))) : 0;
    out[i * 4 + 3] = Math.round(oa * 255);
  }
  await sharp(out, { raw: { width: w, height: h, channels: 4 } }).png().toFile(`${dir}/${n}_p.png`);
  console.log(n);
}
