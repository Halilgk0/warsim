// Uçak yazıları (servis adı, seri numarası) için maske: beyaz harf, siyah zemin → tools/blender/yazi/<ad>.png. doku.py STYLES 'yazi' okur.
//   node tools/blender/yazi.mjs <ad> "U.S. AIR FORCE" [harf aralığı, harf boyunun kesri; 0.16] [kalınlık, harf boyunun kesri; 0.19]
// Harfler köşeleri kırık blok harf (ABD uçaklarındaki düz çizgili yazı), çizgi olarak burada tanımlı: yazı tipi dosyası kullanılmaz.
import { mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

/** Çizgi harfler: 3 birim en, 5 birim boy (orta çizgi); y aşağı. [en, yol] */
const G = {
  A: [3, 'M0,5V1L1,0H2L3,1V5M0,3H3'], B: [3, 'M0,2.5H2.3L3,1.8V.7L2.3,0H0V5H2.3L3,4.3V3.2L2.3,2.5'], C: [3, 'M3,1.05V1L2,0H1L0,1V4L1,5H2L3,4V3.95'],
  D: [3, 'M0,0H2L3,1V4L2,5H0Z'], E: [3, 'M2.6,0H0V5H2.6M0,2.5H1.8'], F: [3, 'M2.6,0H0V5M0,2.5H1.7'], G: [3, 'M3,1.05V1L2,0H1L0,1V4L1,5H2L3,4V2.8H2.1'],
  H: [3, 'M0,0V5M3,0V5M0,2.5H3'], I: [0, 'M0,0V5'], J: [3, 'M3,0V4L2,5H1L0,4V3.4'], K: [3, 'M0,0V5M3,0L0,3M1.1,2L3,5'], L: [2.8, 'M0,0V5H2.8'],
  M: [3.6, 'M0,5V0L1.8,2.7L3.6,0V5'], N: [3, 'M0,5V0L3,5V0'], O: [3, 'M1,0H2L3,1V4L2,5H1L0,4V1Z'], P: [3, 'M0,5V0H2L3,1V1.8L2,2.8H0'],
  Q: [3, 'M1,0H2L3,1V4L2,5H1L0,4V1ZM1.8,3.6L3.2,5.2'], R: [3, 'M0,5V0H2L3,1V1.8L2,2.8H0M1.5,2.8L3,5'], S: [3, 'M3,1.02V1L2,0H1L0,1V1.6L.9,2.5H2.1L3,3.4V4L2,5H1L0,4V3.98'],
  T: [3, 'M0,0H3M1.5,0V5'], U: [3, 'M0,0V4L1,5H2L3,4V0'], V: [3, 'M0,0L1.5,5L3,0'], W: [4, 'M0,0L.9,5L2,1.4L3.1,5L4,0'], X: [3, 'M0,0L3,5M3,0L0,5'], Y: [3, 'M0,0L1.5,2.4L3,0M1.5,2.4V5'],
  Z: [3, 'M0,0H3L0,5H3'], 0: [3, 'M1,0H2L3,1V4L2,5H1L0,4V1Z'], 1: [1.2, 'M0,1.1L1.2,0V5'], 2: [3, 'M0,1.4V1L1,0H2L3,1V1.9L0,5H3'], 3: [3, 'M0,1L1,0H2L3,1V1.7L2.2,2.5H1.2M2.2,2.5L3,3.3V4L2,5H1L0,4'],
  4: [3, 'M2.3,5V0L0,3.4H3'], 5: [3, 'M3,0H0V2.1H2L3,3.1V4L2,5H1L0,4'], 6: [3, 'M3,1L2,0H1L0,1V4L1,5H2L3,4V3.2L2,2.3H0'], 7: [3, 'M0,0H3L1.2,5'],
  8: [3, 'M.8,2.5L0,1.7V1L1,0H2L3,1V1.7L2.2,2.5H.8L0,3.3V4L1,5H2L3,4V3.3L2.2,2.5'], 9: [3, 'M0,4L1,5H2L3,4V1L2,0H1L0,1V1.9L1,2.8H3'], '-': [2, 'M0,2.5H2'], '/': [2, 'M0,5L2,0'], ' ': [1.6, ''],
  '^': [3, 'M0,5L1.1,0H1.9L3,5M.62,3.35H2.38'], // eğik bacaklı A (F-100'ün servis yazısı): "U.S. ^IR FORCE"
};
const [name, text, gapArg, wArg] = process.argv.slice(2);
if (!name || !text) {
  console.error('kullanım: node tools/blender/yazi.mjs <ad> "METİN" [aralık] [kalınlık]');
  process.exit(2);
}
const w = Number(wArg ?? 0.19) * 6;
const gap = Number(gapArg ?? 0.16) * 6;
const PX = 64;
let x = w / 2;
let body = '';
for (const ch of text) {
  if (ch === '.') {
    body += `<rect x="${x - w / 2}" y="${5 + w / 2 - w}" width="${w}" height="${w}" fill="#fff"/>`;
    x += w + gap * 0.8;
    continue;
  }
  const g = G[ch.toUpperCase()];
  if (!g) throw new Error(`harf yok: ${ch}`);
  if (g[1]) body += `<path d="${g[1]}" transform="translate(${x} 0)" fill="none" stroke="#fff" stroke-width="${w}" stroke-linejoin="miter" stroke-linecap="square"/>`;
  x += g[0] + (ch === ' ' ? 0 : w) + gap;
}
const W = x - gap - w / 2 + 0.1;
// Yükseklik tam harf boyu: üst çizginin üstünden alt çizginin altına
const H = 5 + w;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.ceil(W * PX)}" height="${Math.ceil(H * PX)}" viewBox="0 ${-w / 2} ${W} ${H}"><rect x="0" y="${-w / 2}" width="${W}" height="${H}" fill="#000"/>${body}</svg>`;
const out = join(dirname(fileURLToPath(import.meta.url)), 'yazi', `${name}.png`);
mkdirSync(dirname(out), { recursive: true });
await sharp(Buffer.from(svg)).grayscale().png({ palette: true, colours: 16 }).toFile(out);
console.log(out, `${Math.ceil(W * PX)}×${Math.ceil(H * PX)}`);
