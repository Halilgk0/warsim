// Bir uçağın 4K dokusu (masaüstü uygulamasının Ultra'sı; platform.ts RICH): doku.py dört karoda çalışır (DOKU_KARO), karolar 4096'lık
// resimlere birleşir, dokular.mjs public/ucak4k'ya sıkıştırır. Geometri ve UV oyundaki 2K sürümünkiyle aynıdır: önce o pişmiş olmalı.
//   node tools/blender/dort_k.mjs <geo json> <çalışma klasörü> <tür> [aynı anda kaç karo] [hedef klasör]
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, openSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const sharp = createRequire(import.meta.url)('sharp');
const here = dirname(fileURLToPath(import.meta.url));
const [geo, work, kind, jobs = '1', dst = join(here, '../../public/ucak4k')] = process.argv.slice(2);
const blender = process.env.BLENDER ?? 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe';
const PAY = 64;
const dir = (i, j) => join(work, `karo_${i}${j}`);
const tiles = [[0, 0], [1, 0], [0, 1], [1, 1]];
const done = ([i, j]) => existsSync(join(dir(i, j), `${kind}_aos.png`));

const bake = ([i, j]) => new Promise((ok, no) => {
  mkdirSync(dir(i, j), { recursive: true });
  const log = join(work, `karo_${i}${j}.log`);
  const fd = openSync(log, 'w');
  const t0 = Date.now();
  const p = spawn(blender, ['--background', '--factory-startup', '--python', join(here, 'doku.py'), '--', geo, dir(i, j), kind],
    { env: { ...process.env, DOKU_KARO: `${i},${j}` }, stdio: ['ignore', fd, fd] });
  p.on('exit', () => {
    if (!/^BITTI/m.test(readFileSync(log, 'utf8'))) no(new Error(`karo ${i}${j} yarım kaldı: ${log}`));
    else {
      console.log(`karo ${i}${j}`, Math.round((Date.now() - t0) / 1000), 'sn');
      ok();
    }
  });
});
const left = tiles.filter((t) => !done(t));
await Promise.all(Array.from({ length: Math.max(1, +jobs) }, async () => {
  for (let t = left.shift(); t; t = left.shift()) await bake(t);
}));

/**
 * Parça aralarındaki boşluk en yakın boyayla dolar: uzaktan bakışta ek yerinde açık ya da koyu çizgi çıkmasın (4K'da boşluk payı 2K'dakinin
 * yarısı kadar; siyah boyada açık gri boşluk belli oluyordu). dolu: 4096² örtü; b: RGB.
 */
function doldur(b, dolu) {
  const kat = [{ n: 4096, v: Float32Array.from(b), w: Uint8Array.from(dolu) }];
  for (let u = kat[0]; u.n > 4; u = kat[kat.length - 1]) {
    const m = u.n >> 1;
    const v = new Float32Array(m * m * 3);
    const w = new Uint8Array(m * m);
    for (let y = 0; y < m; y++) for (let x = 0; x < m; x++) {
      const p0 = y * 2 * u.n + x * 2;
      const o = y * m + x;
      let t = 0;
      for (const p of [p0, p0 + 1, p0 + u.n, p0 + u.n + 1]) if (u.w[p]) {
        t++;
        for (let c = 0; c < 3; c++) v[o * 3 + c] += u.v[p * 3 + c];
      }
      if (!t) continue;
      for (let c = 0; c < 3; c++) v[o * 3 + c] /= t;
      w[o] = 1;
    }
    kat.push({ n: m, v, w });
  }
  for (let k = kat.length - 2; k >= 0; k--) {
    const a = kat[k];
    const u = kat[k + 1];
    for (let o = 0; o < a.n * a.n; o++) if (!a.w[o]) {
      const p = ((o / a.n | 0) >> 1) * u.n + ((o % a.n) >> 1);
      for (let c = 0; c < 3; c++) a.v[o * 3 + c] = u.v[p * 3 + c];
    }
  }
  for (let q = 0; q < dolu.length; q++) if (!dolu[q]) for (let c = 0; c < 3; c++) b[q * 3 + c] = Math.round(kat[0].v[q * 3 + c]);
}

let dolu = null;
const sira = tiles.every((t) => existsSync(join(dir(...t), `${kind}_dolu.png`))) ? ['dolu'] : []; // eski karolarda örtü yok: doldurulmaz
for (const name of [...sira, 'albedo', 'normal', 'aos']) {
  // v yukarı, resim aşağı doğru: üst karolar v = 1
  const parts = await Promise.all(tiles.map(async ([i, j]) => ({
    input: await sharp(join(dir(i, j), `${kind}_${name}.png`)).removeAlpha().extract({ left: PAY, top: PAY, width: 2048, height: 2048 }).png().toBuffer(),
    left: i * 2048, top: (1 - j) * 2048,
  })));
  const b = await sharp({ create: { width: 4096, height: 4096, channels: 3, background: '#000' } }).composite(parts).removeAlpha().raw().toBuffer();
  if (name === 'dolu') {
    dolu = Uint8Array.from({ length: 4096 * 4096 }, (_, q) => +(b[q * 3] > 127));
    continue;
  }
  if (dolu && name !== 'normal') doldur(b, dolu);
  await sharp(b, { raw: { width: 4096, height: 4096, channels: 3 } }).png().toFile(join(work, `${kind}_${name}.png`));
}
mkdirSync(dst, { recursive: true });
const r = spawnSync(process.execPath, [join(here, 'dokular.mjs'), work, dst, kind, '--4k'], { stdio: 'inherit' });
process.exit(r.status ?? 1);
