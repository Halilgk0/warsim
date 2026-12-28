// Sergi hangarının dosyaları public/vitrin'e: ışık haritaları, yüzey katları ve zemin izleri JPEG 4:4:4 (kanallar ayrı değer taşır),
// telefon için yarı boy.
//   node tools/blender/vitrin_doku.mjs <çıktı klasörü>
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import sharp from 'sharp';

const from = process.argv[2];
const to = new URL('../../public/vitrin/', import.meta.url);
mkdirSync(to, { recursive: true });
const path = (n) => decodeURIComponent(new URL(n, to).pathname).replace(/^\/([A-Za-z]:)/, '$1');
const kb = (f) => Math.round(statSync(path(f)).size / 1024) + ' KB';
const jpeg = async (im, ad, quality) => {
  await im.jpeg({ quality, chromaSubsampling: '4:4:4', mozjpeg: true }).toFile(path(ad));
  console.log(ad, kb(ad));
};
const { boy: S, kat, iz } = JSON.parse(readFileSync(`${from}/yuzey.json`, 'utf8'));
const serit = () => sharp(readFileSync(`${from}/yuzey.raw`), { raw: { width: S, height: S * kat, channels: 3 }, limitInputPixels: false });
const izler = () => sharp(readFileSync(`${from}/iz.raw`), { raw: { width: iz, height: iz, channels: 3 } });
const isler = [
  jpeg(serit(), 'yuzey.jpg', 80), jpeg(serit().resize(S / 2, (S * kat) / 2, { kernel: 'cubic' }), 'yuzey-k.jpg', 78),
  jpeg(izler(), 'iz.jpg', 80), jpeg(izler().resize(iz / 2, iz / 2), 'iz-k.jpg', 78),
];
for (const k of ['govde', 'zemin']) {
  if (!existsSync(`${from}/${k}.png`)) continue;
  const { width } = await sharp(`${from}/${k}.png`).metadata();
  for (const [size, ek] of [[width, ''], [width / 2, '-k']]) isler.push(jpeg(sharp(`${from}/${k}.png`).removeAlpha().resize(size, size, { kernel: 'lanczos3' }), `${k}${ek}.jpg`, 88));
}
await Promise.all(isler);
for (const f of ['vitrin.glb', 'vitrin.json']) {
  copyFileSync(`${from}/${f}`, path(f));
  console.log(f, kb(f));
}
