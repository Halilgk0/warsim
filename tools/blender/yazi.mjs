// Uçak yazıları (servis adı, seri numarası) için maske: beyaz harf, siyah zemin → tools/blender/yazi/<ad>.png. doku.py STYLES 'yazi' okur.
//   node tools/blender/yazi.mjs <ad> "U.S. AIR FORCE" [harf aralığı, harf boyunun kesri; 0.16] [kalınlık, harf boyunun kesri; 0.19]
//     (yatay oranı 1 değilken yalnız düz çizgili harfler; 'yuvarlak' tarzı F-86: "USAF" 0.25 0.145 yuvarlak)
//     [kare: küçük pahlı harfler] [yatay çizginin dikeye oranı; 1]   (son ikisi F-84F: "FS-642" 0.062 0.17 kare 0.8)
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
// Kiril harfleri (Yak-23'ün bakım yazıları): Latin eşi olanlar aynı çizgiyi alır
for (const [k, l] of [...'АВЕКМНОРСТХ'].map((c, i) => [c, 'ABEKMHOPCTX'[i]])) G[k] = G[l];
Object.assign(G, {
  Б: [3, 'M2.7,0H0V5H2L3,4V3.2L2,2.3H0'], Г: [2.6, 'M0,5V0H2.6'], Д: [3.6, 'M0,5.5V4.7H3.6V5.5M.55,4.7L1,0H3V4.7'], Ж: [4.4, 'M2.2,0V5M0,0L2.2,2.5L4.4,0M0,5L2.2,2.5L4.4,5'],
  З: G[3], И: [3, 'M0,0V5L3,0V5'], Л: [3, 'M0,5H.35L.85,4.3L1.1,0H3V5'], П: [3, 'M0,5V0H3V5'], У: [3, 'M0,0L1.6,3M3,0L1.15,4.4L.65,5H.1'], Ч: [3, 'M0,0V1.8L1,2.8H3M3,0V5'],
  Щ: [4.3, 'M0,0V4.7H4.3V5.5M1.9,0V4.7M3.8,0V4.7'], Ы: [4.1, 'M0,0V5H1.6L2.5,4.1V3.1L1.6,2.2H0M4.1,0V5'], Э: [3, 'M0,1L1,0H2L3,1V4L2,5H1L0,4M1.1,2.5H3'], Я: [3, 'M3,5V0H1L0,1V1.8L1,2.8H3M1.6,2.8L0,5'],
});
// Japonca uyarılar (F-104J, T-2, F-1): 5 birimlik karede çizgi harfler; ince kalınlıkla (0.1) basılır
Object.assign(G, {
  危: [5, 'M1.7,0L.4,1.6M1.4,.7H3.4L2.7,1.6M.2,1.6H4.8M.9,1.6L.7,3.4L0,5M1.8,2.7H3.9V3.7H3.2M1.8,2.7V4.5L2.2,5H4.5L4.8,4.2'],
  険: [5, 'M.2,0V5M.2,.2H1.5L.9,1.7L1.5,2.6L1.3,3.3L.7,3.4M3.4,0L2,1.5M3.4,0L4.9,1.5M2.6,1.5H4.2M2.2,2.2H4.7V3.4H2.2ZM3.4,1.5V3.5L2,5M3.5,3.5L4.9,5'],
  空: [5, 'M2.5,-.1V.7M.2,1.7V.7H4.8V1.7M1.9,.9L1.7,1.7L.5,2.4M3.1,.9V1.8L3.4,2.1H4.6M.9,2.9H4.1M2.5,2.9V4.9M.2,4.9H4.8'],
  気: [5, 'M1.2,0L.2,1.5M1,.6H4.6M1.1,1.4H4.1M.4,2.2H3.9V3.6L4.3,4.8L4.9,4.9V4M.6,3L3,5M3,2.8L.3,5'],
  取: [5, 'M.1,.3H2.7M.6,.3V4.2M2.2,.3V5M.6,1.6H2.2M.6,2.9H2.2M0,4.3L2.5,3.9M2.9,1H4.6L4.2,2.8L2.7,5M3,1.8L3.7,3.4L4.9,5'],
  入: [5, 'M1.6,.2H2.5V1.4L1.7,3.2L.1,5M2.5,1.4L3.3,3.2L4.9,5'], 口: [5, 'M.6,.6H4.4V4.8H.6Z'],
  ス: [5, 'M.8,.5H4L3.2,2.3L.4,4.8M2.7,3L4.5,4.8'], ピ: [5, 'M1,.5V4L1.5,4.6H4.2M1,2.3L3.7,1.5M4.1,.5L4.4,.2L4.7,.5L4.4,.8Z'], ー: [5, 'M.4,2.5H4.6'],
  ド: [5, 'M1.6,.2V5M1.6,1.9L4,3.1M3.2,.3L3.6,1.1M4.1,0L4.5,.8'], ブ: [5, 'M.6,.9H3.9L3.5,2.8L1.5,4.9M4,-.1L4.3,.5M4.7,-.3L5,.3'],
  レ: [5, 'M1.2,.4V4.7L2.4,4.2L4.2,2.3'], キ: [5, 'M.5,1.6L4.1,1M.3,3.3L4.5,2.6M2,.1L2.9,5'],
});
/** Küçük pahlı harfler ('kare'); üçüncü değer köşe birleşimi. Eğik bacaklar taban çizgisinin altına iner, maske kenarı keser. */
const K = {
  A: [3.2, 'M-.144,5.6L1.2,0H2L3.344,5.6M.65,3.4H2.55'], C: [2.8, 'M2.8,1.1V.7L2.1,0H.7L0,.7V4.3L.7,5H2.1L2.8,4.3V3.9'], E: [2.5, 'M2.5,0H0V5H2.5M0,2.4H2.05'],
  F: [2.5, 'M2.5,0H0V5M0,2.35H2.2'], O: [2.8, 'M.7,0H2.1L2.8,.7V4.3L2.1,5H.7L0,4.3V.7Z'], R: [2.85, 'M0,5V0H2.15L2.85,.7V2.1L2.15,2.8H0M1.66,3.2L2.9,5.6'],
  S: [2.9, 'M2.9,.95V.7L2.2,0H.7L0,.7V1.65L.7,2.35H2.2L2.9,3.05V4.3L2.2,5H.7L0,4.3V4.05'], U: [2.8, 'M0,0V4.3L.7,5H2.1L2.8,4.3V0'],
  0: [3, 'M.9,0H2.1L3,.9V4.1L2.1,5H.9L0,4.1V.9Z'], 2: [2.9, 'M0,.7V.3L.3,0H2.6L2.9,.3V2.1L2.6,2.4H.35L0,2.75V5M0,5H2.9', 'round'],
  4: [3.05, 'M2.55,5V0M2.53,-.56L0,3.75H3.05', 'round'], 6: [3, 'M3,.7V.3L2.7,0H.3L0,.3V4.7L.3,5H2.7L3,4.7V2.7L2.7,2.4H0', 'round'], '-': [0.6, 'M0,2.4H.6'],
};
/** Yuvarlak köşeli ince harfler ('yuvarlak'): F-86'nın kanat ve kuyruk yazısı. */
const Y = {
  A: [3.2, 'M-.144,5.6L1.3,0H1.9L3.344,5.6M.62,3.4H2.58'], C: [3, 'M3,1.3C2.9,.45 2.3,0 1.5,0C.6,0 0,.5 0,1.5V3.5C0,4.5 .6,5 1.5,5C2.3,5 2.9,4.55 3,3.7'], E: [2.5, 'M2.5,0H0V5H2.5M0,2.4H2.1'],
  F: [2.6, 'M2.6,0H0V5M0,2.4H2.1'], L: [2.4, 'M0,0V5H2.4'], O: [3, 'M1.5,0C2.4,0 3,.5 3,1.5V3.5C3,4.5 2.4,5 1.5,5C.6,5 0,4.5 0,3.5V1.5C0,.5 .6,0 1.5,0Z'],
  R: [3, 'M0,5V0H1.8C2.6,0 3,.5 3,1.3C3,2.1 2.6,2.6 1.8,2.6H0M1.95,3.05L3.1,5.4'], S: [3, 'M2.95,1.25C2.9,.4 2.3,0 1.5,0C.6,0 .05,.45 .05,1.25C.05,3.1 3,1.9 3,3.7C3,4.55 2.4,5 1.5,5C.6,5 0,4.5 0,3.65'],
  U: [3, 'M0,0V3.6C0,4.6 .6,5 1.5,5C2.4,5 3,4.6 3,3.6V0'],
  // Kraliyet Donanması'nın gövde yazısı (Buccaneer): "ROYAL NAVY" 0.09 0.165 yuvarlak
  N: [3, 'M0,5V0L3,5V0'], V: [3.2, 'M-.1,-.5L1.6,5L3.3,-.5'], Y: [3.1, 'M-.15,-.5L1.55,2.6L3.25,-.5M1.55,2.6V5'],
};
const [name, text, gapArg, wArg, tarz, yatayArg] = process.argv.slice(2);
if (!name || !text) {
  console.error('kullanım: node tools/blender/yazi.mjs <ad> "METİN" [aralık] [kalınlık] [kare] [yatay oranı]');
  process.exit(2);
}
const w = Number(wArg ?? 0.19) * 6;
const gap = Number(gapArg ?? 0.16) * 6;
const PX = 64;
// Yatay çizgi ince: yol y'de 1/yatay uzatılır, çizimde yatay ile basılır
const yatay = Number(yatayArg ?? 1);
const uzat = (d) => yatay === 1 ? d : d.replace(/([MLHV])([^MLHVZ]*)/g, (_, c, v) => {
  const n = v.split(',').map(Number);
  return c + (c === 'H' ? n[0] : c === 'V' ? n[0] / yatay : `${n[0]},${n[1] / yatay}`);
});
let x = w / 2;
let body = '';
for (const ch of text) {
  if (ch === '.') {
    body += `<rect x="${x - w / 2}" y="${5 + (w * yatay) / 2 - w}" width="${w}" height="${w}" fill="#fff"/>`;
    x += w + gap * 0.8;
    continue;
  }
  const g = (tarz === 'kare' && K[ch.toUpperCase()]) || (tarz === 'yuvarlak' && Y[ch.toUpperCase()]) || G[ch.toUpperCase()];
  if (!g) throw new Error(`harf yok: ${ch}`);
  if (g[1]) body += `<path d="${uzat(g[1])}" transform="translate(${x} 0) scale(1 ${yatay})" fill="none" stroke="#fff" stroke-width="${w}" stroke-linejoin="${g[2] ?? 'miter'}" stroke-linecap="square"/>`;
  x += g[0] + (ch === ' ' ? 0 : w) + gap;
}
const W = x - gap - w / 2 + 0.1;
// Yükseklik tam harf boyu: üst çizginin üstünden alt çizginin altına
const H = 5 + w * yatay;
const Y0 = (-w * yatay) / 2;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.ceil(W * PX)}" height="${Math.ceil(H * PX)}" viewBox="0 ${Y0} ${W} ${H}"><rect x="0" y="${Y0}" width="${W}" height="${H}" fill="#000"/>${body}</svg>`;
const out = join(dirname(fileURLToPath(import.meta.url)), 'yazi', `${name}.png`);
mkdirSync(dirname(out), { recursive: true });
await sharp(Buffer.from(svg)).grayscale().png({ palette: true, colours: 16 }).toFile(out);
console.log(out, `${Math.ceil(W * PX)}×${Math.ceil(H * PX)}`);
