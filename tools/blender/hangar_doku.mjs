// Yılbaşı hangarının dosyaları public/hangar'a: ışık haritaları JPEG 4:4:4 (kanallar ayrı ışık sırası; renk seyreltmesi sıraları
// birbirine karıştırırdı), telefon için yarı boy; model ve ampul listesi olduğu gibi.   node tools/blender/hangar_doku.mjs <çıktı klasörü>
import { copyFileSync, mkdirSync, statSync } from 'node:fs';
import sharp from 'sharp';

const from = process.argv[2];
const to = new URL('../../public/hangar/', import.meta.url);
mkdirSync(to, { recursive: true });
const path = (n) => decodeURIComponent(new URL(n, to).pathname).replace(/^\/([A-Za-z]:)/, '$1');
let sum = 0;
for (const k of ['govde', 'zemin']) {
  for (const c of 'abc') {
    const src = `${from}/${k}-${c}.png`;
    const { width } = await sharp(src).metadata();
    for (const [size, ek] of [[width, ''], [width / 2, '-k']]) {
      const out = path(`${k}-${c}${ek}.jpg`);
      await sharp(src).removeAlpha().resize(size, size, { kernel: 'lanczos3' }).jpeg({ quality: 90, chromaSubsampling: '4:4:4', mozjpeg: true }).toFile(out);
      const b = statSync(out).size;
      sum += ek ? 0 : b;
      console.log(`${k}-${c}${ek}.jpg`, size, Math.round(b / 1024), 'KB');
    }
  }
}
for (const f of ['hangar.glb', 'hangar.json']) {
  copyFileSync(`${from}/${f}`, path(f));
  sum += statSync(path(f)).size;
  console.log(f, Math.round(statSync(path(f)).size / 1024), 'KB');
}
console.log('tam boy toplam', (sum / 1048576).toFixed(2), 'MB');
