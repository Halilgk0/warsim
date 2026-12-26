// Atışın bant × zaman haritası: her bandın, atıştan önceki motor düzeyinin kaç dB üstüne çıktığı (50 ms adım). Örnek atışların ortancası hedeftir.
// node harita.mjs --ornek=dosya@an,an,… [--goster] dosya@an …   → hedefe ortalama uzaklık (dB) ve bant eğrileri
import { execFileSync } from 'node:child_process';
import { FFMPEG as FF } from '../sfx/audio.mjs';
const R = 32000;
const pcm = (f, ss, t) => { const b = execFileSync(FF, ['-nostdin', '-loglevel', 'error', '-ss', String(ss), '-t', String(t), '-i', f, '-ac', '1', '-ar', String(R), '-f', 'f32le', '-'], { maxBuffer: 1 << 30 }); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length - (b.length % 4))); };
function bq(x, type, f) { const w = (2 * Math.PI * f) / R, al = Math.sin(w) / 1.414, c = Math.cos(w); const [b0, b1, b2] = type === 'hp' ? [(1 + c) / 2, -(1 + c), (1 + c) / 2] : [(1 - c) / 2, 1 - c, (1 - c) / 2]; const a0 = 1 + al, a1 = -2 * c, a2 = 1 - al; const y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < x.length; i++) { const v = (b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; } return y; }
export const B = [[20, 80], [80, 250], [250, 800], [800, 2500], [2500, 8000], [8000, 15000]];
const STEP = 0.05, N = 32;
export function rise(f, at) {
  const x = pcm(f, at - 0.9, 0.9 + STEP * N + 0.2); const bs = [x, ...B.map(([l, h]) => bq(bq(x, 'hp', l), 'lp', h))]; const db = (a, t0, t1) => { let e = 0, n = 0; for (let i = Math.max(0, Math.round(t0 * R)); i < Math.min(a.length, Math.round(t1 * R)); i++) { e += a[i] * a[i]; n++; } return 10 * Math.log10(e / n + 1e-12); };
  // başlangıç: toplam düzeyin en çok sıçradığı an
  let o = 0.9, m = -99; for (let t = 0.55; t < 1.25; t += 0.01) { const d = db(bs[0], t, t + 0.06) - db(bs[0], t - 0.12, t); if (d > m) { m = d; o = t; } }
  return bs.map((a) => { const bed = db(a, Math.max(0.02, o - 0.6), o - 0.05); return Array.from({ length: N }, (_, k) => Math.max(0, db(a, o + k * STEP, o + (k + 1) * STEP) - bed)); });
}
const med = (l) => { const s = [...l].sort((a, b) => a - b); return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
const orn = process.argv.find((a) => a.startsWith('--ornek='))?.slice(8).split('@') ?? []; if (orn.length < 2) throw new Error('--ornek=dosya@an,an,… gerekli');
const refs = orn.at(-1).split(',').map((t) => rise(orn.slice(0, -1).join('@'), +t));
export const target = refs[0].map((_, b) => Array.from({ length: N }, (_, k) => med(refs.map((r) => r[b][k]))));
export const dist = (r) => { let s = 0, w = 0; for (let b = 0; b < 6; b++) for (let k = 0; k < 24; k++) { const g = k < 8 ? 2 : 1; s += g * Math.abs(r[b][k] - target[b][k]); w += g; } return s / w; };
export const show = (r) => ['tüm ', '20-80', '80-250', '250-800', ',8-2,5k', '2,5-8k', '8-15k'].map((n, b) => n.padEnd(8) + r[b].filter((_, k) => k < 12 || k % 2 === 0).map((v) => v.toFixed(0).padStart(3)).join('')).join('\n');
if (process.argv[1]?.endsWith('harita.mjs')) {
  const a = process.argv.slice(2).filter((x) => !x.startsWith('--ornek=')), g = a[0] === '--goster'; if (g) { a.shift(); console.log('HEDEF (örneklerin ortancası; ilk 0,6 sn 50 ms, sonra 100 ms adım)\n' + show(target)); console.log('atışların hedefe uzaklığı:', refs.map((r) => dist(r).toFixed(1)).join(' ')); }
  const rows = []; for (const q of a) { const i = q.lastIndexOf('@'); const r = rise(q.slice(0, i), +q.slice(i + 1)); rows.push([dist(r), q]); if (g) console.log('\n' + q + '\n' + show(r)); }
  rows.sort((x, y) => x[0] - y[0]); console.log('\nuzaklık (dB, küçük iyi):'); for (const [d, q] of rows) console.log(d.toFixed(1).padStart(5), q);
}
