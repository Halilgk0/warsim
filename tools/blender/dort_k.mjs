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

for (const name of ['albedo', 'normal', 'aos']) {
  // v yukarı, resim aşağı doğru: üst karolar v = 1
  const parts = await Promise.all(tiles.map(async ([i, j]) => ({
    input: await sharp(join(dir(i, j), `${kind}_${name}.png`)).removeAlpha().extract({ left: PAY, top: PAY, width: 2048, height: 2048 }).png().toBuffer(),
    left: i * 2048, top: (1 - j) * 2048,
  })));
  await sharp({ create: { width: 4096, height: 4096, channels: 3, background: '#000' } }).composite(parts).png().toFile(join(work, `${kind}_${name}.png`));
}
mkdirSync(dst, { recursive: true });
const r = spawnSync(process.execPath, [join(here, 'dokular.mjs'), work, dst, kind, '--4k'], { stdio: 'inherit' });
process.exit(r.status ?? 1);
