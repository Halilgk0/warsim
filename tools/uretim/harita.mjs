// Harita kartlarının hazır resimleri: src/ui/harita/<harita>.webp (240 px; renkler src/ui/mapColors.ts, 720 px'ten küçültülür).
// Yeni harita eklenince ya da haritanın biçimi (natural, preview) ya da renkleri değişince:  node tools/uretim/harita.mjs
// Kaynakla uyuşuyor mu:  node tools/uretim/harita.mjs --denetle
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { build } from 'esbuild';
import sharp from 'sharp';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
const OUT = join(ROOT, 'src/ui/harita');
const PX = 240;
const js = join(ROOT, 'tools/sim/.out/harita_resim.mjs');
await build({
  stdin: { contents: "export { MAPS } from './src/sim/maps'; export { mapPixels } from './src/ui/mapColors';", resolveDir: ROOT, loader: 'ts' },
  bundle: true, format: 'esm', platform: 'node', outfile: js, logLevel: 'error',
});
const { MAPS, mapPixels } = await import(pathToFileURL(js));
mkdirSync(OUT, { recursive: true });
let bad = 0;
for (const def of MAPS) {
  const s = PX * 3;
  const img = sharp(Buffer.from(mapPixels(def, s)), { raw: { width: s, height: s, channels: 4 } }).removeAlpha().resize(PX, PX, { kernel: 'lanczos3' });
  const file = join(OUT, `${def.id}.webp`);
  if (process.argv.includes('--denetle')) {
    const a = await img.raw().toBuffer();
    const b = await sharp(readFileSync(file)).removeAlpha().raw().toBuffer();
    let sum = 0;
    for (let i = 0; i < a.length; i++) sum += Math.abs(a[i] - b[i]);
    const d = sum / a.length;
    if (d > 4) bad++;
    console.log(`${def.id}: ortalama fark ${d.toFixed(2)}${d > 4 ? '  ESKİMİŞ' : ''}`);
  } else {
    const out = await img.webp({ quality: 80, effort: 6 }).toBuffer();
    writeFileSync(file, out);
    console.log(`${def.id}: ${(out.length / 1024).toFixed(1)} KB`);
  }
}
process.exit(bad ? 1 : 0);
