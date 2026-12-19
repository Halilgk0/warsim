// Noel Baba'nın kızağının pişirilmiş dokularını yayına hazırlar (noel.py çıktısı; sharp, renk yönetimi yok: kanal değerleri aynen
// kalır) ve glb ile birlikte hedef klasöre koyar (yalnız yerel yılbaşı sürprizi: public/noel).
//   noel_albedo.png → noel_albedo.webp (kayıplı 86; renk dokusu)
//   noel_normal.png → noel_normal.webp (yakın kayıpsız 60: kayıplıda renk alt örneklemesi ince kabartmayı bozar)
//   noel_orm.png    → noel_orm.webp    (yarı boy, yakın kayıpsız 60: R kapalılık, G pürüzlülük, B metal; altın sınırı keskin kalsın)
//   node tools/blender/noel_doku.mjs <noel.py çıktı klasörü> <hedef klasör>
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { copyFileSync, statSync } from 'node:fs';

const require = createRequire(import.meta.url);
const sharp = require('sharp');
const [src, dst] = process.argv.slice(2);
const size = (await sharp(join(src, 'noel_albedo.png')).metadata()).width;
const jobs = [
  ['noel_albedo.png', 'noel_albedo.webp', size, { quality: 86 }],
  ['noel_normal.png', 'noel_normal.webp', size, { nearLossless: true, quality: 60 }],
  ['noel_orm.png', 'noel_orm.webp', size / 2, { nearLossless: true, quality: 60 }],
];
let total = 0;
for (const [a, b, sz, opt] of jobs) {
  await sharp(join(src, a)).removeAlpha().resize(sz, sz, { kernel: 'lanczos3' }).webp({ ...opt, effort: 5 }).toFile(join(dst, b));
  const n = statSync(join(dst, b)).size;
  total += n;
  console.log(b, sz, `${(n / 1048576).toFixed(2)} MB`);
}
copyFileSync(join(src, 'noel.glb'), join(dst, 'noel.glb'));
total += statSync(join(dst, 'noel.glb')).size;
console.log('noel.glb', `${(statSync(join(dst, 'noel.glb')).size / 1048576).toFixed(2)} MB`);
console.log('toplam', (total / 1048576).toFixed(1), 'MB');
