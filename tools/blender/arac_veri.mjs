// Araçlı uçaksavarların biçim tablosunu (src/sim/structures/aaVehicleGeo.ts) Blender çıktısından üretir.
//   node tools/blender/arac_veri.mjs <çıktı klasörü> [araç …]
// Her araç için <çıktı>/<araç>/<araç>_bilgi.json (toplar.py pişirmesi: beşik ekseni, namlu uçları, geri tepme, gövde kutusu) ve
// <çıktı>/<araç>/olu.log (arac_olu.py çıktısı; OLU_JSON satırı) okunur. Araç verilmezse ikisi de olan bütün araçlar. Tablodaki
// öteki araçlar yerinde kalır (bir aracı yeniden ölçmek ötekileri silmez).
// İsteğe bağlı <çıktı>/<araç>/ates.txt: ateş hattı, "yön en düşük" satırları (namlu ağzından çıkan mermi yolu kabine, kaputa ya da
// kalkık panele çarpıyorsa; modelcinin kutu engelli denetimi). Ölü bölge her yönde gövde çarpışmasıyla ateş hattının büyüğü.
// TIP_NODES: namlusu ana beşikte değil paralel bir parçada (lp<k>, beşikle aynı açıyla kendi muylusunda döner) olan ağızlar; modelcinin
// bildirdiğinden. Sırası _bilgi.json tips ile aynı; -1 ana beşik (geri teper), k lp<k>.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const OUT = path.join(ROOT, 'src/sim/structures/aaVehicleGeo.ts');
const [dir, ...only] = process.argv.slice(2);
if (!dir) {
  console.error('kullanım: node tools/blender/arac_veri.mjs <çıktı klasörü> [araç …]');
  process.exit(1);
}

const TIP_NODES = {
  btr152d: [-1, -1, 0, 0], // dış çift arka beşiklerde (lp0), geri tepmez
  skink: [-1, -1, 0, 0], // üst çift kendi beşiğinde (lp0)
};

const r3 = (v) => Math.round(v * 1000) / 1000;
const r1 = (v) => Math.round(v * 10) / 10;

/** Mevcut tablodaki kayıtlar (yeniden ölçülmeyenler korunur). */
function current() {
  const s = fs.existsSync(OUT) ? fs.readFileSync(OUT, 'utf8') : '';
  const m = s.match(/AA_VEHICLE_GEO[^=]*=\s*(\{[\s\S]*\});/);
  if (!m) return {};
  return Function(`return ${m[1]}`)();
}

const table = current();
const ids = only.length ? only : fs.readdirSync(dir).filter((d) => fs.existsSync(path.join(dir, d, `${d}_bilgi.json`)) && fs.existsSync(path.join(dir, d, 'olu.log')));
for (const id of ids) {
  const info = JSON.parse(fs.readFileSync(path.join(dir, id, `${id}_bilgi.json`), 'utf8'));
  const log = fs.readFileSync(path.join(dir, id, 'olu.log'), 'utf8');
  const line = log.split(/\r?\n/).find((l) => l.startsWith('OLU_JSON '));
  if (!line) {
    console.error(`${id}: olu.log içinde OLU_JSON yok`);
    process.exit(1);
  }
  const olu = JSON.parse(line.slice(9));
  const fireF = path.join(dir, id, 'ates.txt');
  if (fs.existsSync(fireF)) {
    const fire = new Map();
    for (const l of fs.readFileSync(fireF, 'utf8').split(/\r?\n/)) {
      const m = l.match(/^(\d+)\s+(-?\d+(?:\.\d+)?)/);
      if (m) fire.set(Number(m[1]), Number(m[2]));
    }
    olu.min = olu.min.map((v, i) => (v === null ? null : Math.max(v, fire.get(Math.round(i * olu.step)) ?? -90)));
    console.log(`${id}: ateş hattı ${fire.size} yönde`);
  }
  const tips = info.tips?.length ? info.tips : [info.tip];
  const rec = info.recoil?.length === 2 ? info.recoil : [0, 0];
  table[id] = {
    step: olu.step,
    dead: olu.min.map((v) => (v === null ? 999 : r1(v))),
    elev: [r1(olu.elev[0]), r1(olu.elev[1])],
    box: info.base_box.map(r3),
    pitch: info.pitch.map(r3),
    tips: tips.map((t) => t.map(r3)),
    recoil: rec.map(r3),
  };
  const nodes = info.tip_nodes ?? TIP_NODES[id];
  if (nodes) {
    if (nodes.length !== tips.length) {
      console.error(`${id}: TIP_NODES ${nodes.length}, namlu ${tips.length}`);
      process.exit(1);
    }
    table[id].tipNode = nodes;
  }
  const never = table[id].dead.filter((v) => v > table[id].elev[1]).length;
  const worst = Math.max(...table[id].dead.filter((v) => v <= 90));
  console.log(`${id}: ${table[id].dead.length} yön, en yüksek ölü bölge ${worst}°, ateş edemediği ${never} yön, ${tips.length} namlu`);
}

const body = Object.keys(table).sort().map((id) => {
  const g = table[id];
  return `  ${id}: {\n    step: ${g.step}, elev: [${g.elev.join(', ')}],\n    dead: [${g.dead.join(', ')}],\n    box: [${g.box.join(', ')}], pitch: [${g.pitch.join(', ')}],\n    tips: [${g.tips.map((t) => `[${t.join(', ')}]`).join(', ')}], recoil: [${g.recoil.join(', ')}],${g.tipNode ? `\n    tipNode: [${g.tipNode.join(', ')}],` : ''}\n  },`;
}).join('\n');

const head = fs.readFileSync(OUT, 'utf8').split('export const AA_VEHICLE_GEO')[0];
fs.writeFileSync(OUT, `${head}export const AA_VEHICLE_GEO: Partial<Record<AAWeaponId, AAVehicleGeo>> = {\n${body}\n};\n`);
console.log(`yazıldı: ${path.relative(ROOT, OUT)} (${Object.keys(table).length} araç)`);
