// Sergi hangarının dosyaları public/vitrin'e: ışık haritaları JPEG 4:4:4 (kanallar ayrı ışık), telefon için yarı boy.
//   node tools/blender/vitrin_doku.mjs <çıktı klasörü>
import { copyFileSync, mkdirSync, statSync } from 'node:fs';
import sharp from 'sharp';

const from = process.argv[2];
const to = new URL('../../public/vitrin/', import.meta.url);
mkdirSync(to, { recursive: true });
const path = (n) => decodeURIComponent(new URL(n, to).pathname).replace(/^\/([A-Za-z]:)/, '$1');
for (const k of ['govde', 'zemin']) {
  const { width } = await sharp(`${from}/${k}.png`).metadata();
  for (const [size, ek] of [[width, ''], [width / 2, '-k']]) {
    const out = path(`${k}${ek}.jpg`);
    await sharp(`${from}/${k}.png`).removeAlpha().resize(size, size, { kernel: 'lanczos3' }).jpeg({ quality: 88, chromaSubsampling: '4:4:4', mozjpeg: true }).toFile(out);
    console.log(`${k}${ek}.jpg`, size, Math.round(statSync(out).size / 1024), 'KB');
  }
}
for (const f of ['vitrin.glb', 'vitrin.json']) {
  copyFileSync(`${from}/${f}`, path(f));
  console.log(f, Math.round(statSync(path(f)).size / 1024), 'KB');
}
