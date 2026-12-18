// Adayların oyundaki dosyaları: node tools/uretim/anahtar/simge.mjs <çizim klasörü>  → aday/<ad>.webp (640) ve aday/<ad>-kucuk.webp (144)
// Seçilen aday public/magaza/anahtar.webp ve anahtar-kucuk.webp olarak kopyalanır (src/hangarKeys.ts).
//
// Üretim sırası:
//   RENK=y blender --background --factory-startup --python oge3.py -- <çizim klasörü (mutlak yol)> sade2 sade1 --px 1100 --ornek 220
//   GUC=0.5 node parla.mjs <çizim klasörü> sade2 sade1
//   node simge.mjs <çizim klasörü>
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const require = createRequire(new URL('../../../package.json', import.meta.url));
const sharp = require('sharp');
const src = process.argv[2], out = fileURLToPath(new URL('./aday', import.meta.url));
mkdirSync(out, { recursive: true });
const PAD = 0.02;
async function kare(file, size, to, opt) {
  const { data, info } = await sharp(file).trim({ background: '#00000000', threshold: 60 }).png().toBuffer({ resolveWithObject: true });
  const side = Math.round(Math.max(info.width, info.height) * (1 + PAD * 2));
  const l = Math.round((side - info.width) / 2), t = Math.round((side - info.height) / 2);
  const sq = await sharp({ create: { width: side, height: side, channels: 4, background: '#0000' } }).composite([{ input: data, left: l, top: t }]).png().toBuffer();
  let im = sharp(sq).resize(size, size, { kernel: 'lanczos3' });
  if (opt?.sharpen) im = im.sharpen({ sigma: 0.7, m1: 0.6, m2: 1.4 });
  await im.webp({ quality: opt?.q ?? 88, alphaQuality: 95 }).toFile(to);
}
const list = [
  ['jet', 'sade2_p', 'sade2_p'],
  ['jet-serit', 'sade1_p', 'sade1_p'],
  ['jet-onceki', 'jetk_p', 'jetk_p'],
];
for (const [ad, buyuk, kucuk] of list) {
  await kare(`${src}/${buyuk}.png`, 640, `${out}/${ad}.webp`, { q: 90 });
  await kare(`${src}/${kucuk}.png`, 144, `${out}/${ad}-kucuk.webp`, { q: 90, sharpen: true });
}
