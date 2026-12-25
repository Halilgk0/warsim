// Asıl glb'nin yalnız -orta ve -lod ağlarını, normalleri düzeltilmiş kopyanınkilerle değiştirir (orta_normal.py çıktısı). Yakın ağların
// sıkıştırılmış verisi bayt bayt asıl dosyadan gelir: yeniden sıkıştırmak 65.535 köşeyi aşan ağda (8,8 cm) dizinleri bozuyordu.
//   node tools/blender/orta_aktar.mjs <asıl.glb> <düzeltilmiş.glb> <çıkış.glb>
import fs from 'node:fs';

const [asil, duz, cikis] = process.argv.slice(2);
if (!cikis) throw new Error('kullanım: orta_aktar.mjs <asıl.glb> <düzeltilmiş.glb> <çıkış.glb>');

function oku(f) {
  const b = fs.readFileSync(f);
  const n = b.readUInt32LE(12);
  const j = JSON.parse(b.subarray(20, 20 + n).toString('utf8'));
  const p = 20 + n;
  return { j, bin: b.subarray(p + 8, p + 8 + b.readUInt32LE(p)) };
}

const A = oku(asil);
const B = oku(duz);
const out = structuredClone(A.j);
out.accessors = [];
out.bufferViews = [];
out.meshes = [];
const parca = [];
let boy = 0;

/** Kaynağın tampon görünümünü çıkışa ekler, yeni dizinini verir. */
function gorunum(src, i) {
  const v = src.j.bufferViews[i];
  const veri = src.bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength);
  const pay = (4 - (boy % 4)) % 4;
  if (pay) { parca.push(Buffer.alloc(pay)); boy += pay; }
  out.bufferViews.push({ ...v, buffer: 0, byteOffset: boy });
  parca.push(veri);
  boy += veri.length;
  return out.bufferViews.length - 1;
}

function erisim(src, i) {
  const a = { ...src.j.accessors[i] };
  if (a.bufferView !== undefined) a.bufferView = gorunum(src, a.bufferView);
  out.accessors.push(a);
  return out.accessors.length - 1;
}

let degisen = 0;
for (const nd of out.nodes) {
  if (nd.mesh === undefined) continue;
  let src = A;
  let m = A.j.meshes[nd.mesh];
  if (/-(orta|lod)$/.test(nd.name)) {
    const y = B.j.nodes.find((x) => x.name === nd.name);
    if (!y || y.mesh === undefined) throw new Error('düzeltilmişte yok: ' + nd.name);
    src = B;
    m = B.j.meshes[y.mesh];
    degisen++;
  }
  const yeni = { ...m, primitives: m.primitives.map((p) => {
    const q = structuredClone(p);
    q.attributes = Object.fromEntries(Object.entries(p.attributes).map(([k, i]) => [k, erisim(src, i)]));
    if (p.indices !== undefined) q.indices = erisim(src, p.indices);
    const d = q.extensions?.KHR_draco_mesh_compression;
    if (d) d.bufferView = gorunum(src, d.bufferView);
    return q;
  }) };
  out.meshes.push(yeni);
  nd.mesh = out.meshes.length - 1;
}
if (!degisen) throw new Error('orta/uzak ağ yok: ' + asil);

const bin = Buffer.concat([...parca, Buffer.alloc((4 - (boy % 4)) % 4)]);
out.buffers = [{ byteLength: bin.length }];
let js = Buffer.from(JSON.stringify(out), 'utf8');
js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 0x20)]);
const bas = Buffer.alloc(20);
bas.write('glTF', 0, 'latin1');
bas.writeUInt32LE(2, 4);
bas.writeUInt32LE(28 + js.length + bin.length, 8);
bas.writeUInt32LE(js.length, 12);
bas.write('JSON', 16, 'latin1');
const bb = Buffer.alloc(8);
bb.writeUInt32LE(bin.length, 0);
bb.write('BIN\0', 4, 'latin1');
fs.writeFileSync(cikis, Buffer.concat([bas, js, bb, bin]));
console.log(cikis.split(/[\\/]/).pop(), `${degisen} ağ değişti,`, `${Math.round(fs.statSync(asil).size / 1024)} -> ${Math.round((28 + js.length + bin.length) / 1024)} KB`);
