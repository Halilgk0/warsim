// Namlu alevi dokusu (2026-12-23): 4×4 hücre, hücre 256 px, kayıpsız webp → src/render/doku/namlu_alevi.webp.
// Kanallar: R parlaklık, G sıcak çekirdek (gölgelendiricide beyaza yakın), B sönme eşiği (alev ömrü boyunca düşük değerli yerler önce
// kaybolur: uçlar ve kenarlar parçalanarak söner, çekirdek en son). Oyunda üretilmez (telefonda açılış yavaşlardı).
// Hücreler (render/effects.ts FLASH_CELLS ile aynı):
//   0–3, 13  alev dili (yandan; taban hücrenin solunda = namlu ucu): klasik, düğümlü (Mach diski), çatallı, parçalı, geniş
//   4–5      ince alev ucu (yelpaze gibi dağılan küçük diller): düz, kıvrık
//   6–8, 14  ateş topu (ortada; ikincil alev, düzensiz loblu)
//   9–11, 15 önden yıldız (ortada): dört kollu haç (gizleyici, fren), beş-altı yaprak, çok ışın, yedi düzensiz yaprak
//   12       çekirdek (ortada; namlu ağzındaki ilk parlama)
// Kullanım: node tools/efekt/namlu_dokusu.mjs [önizleme.png]
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const OUT = path.join(ROOT, 'src/render/doku/namlu_alevi.webp');
const PREVIEW = process.argv[2] ?? null;
const FF = [
  path.join(ROOT, 'tools/rec/node_modules/ffmpeg-static/ffmpeg.exe'),
  path.join(ROOT, 'tools/rec/node_modules/ffmpeg-static/ffmpeg'),
  'C:/Users/Helss_0/OneDrive/Masaüstü/projeler/warsim/tools/rec/node_modules/ffmpeg-static/ffmpeg.exe',
].find((f) => fs.existsSync(f));
if (!FF) throw new Error('ffmpeg bulunamadı (tools/rec içinde npm install)');

const C = 256;
const N = C * 4;

// --- gürültü --------------------------------------------------------------
function hash(x, y, s) {
  let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 1442695041)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}
function vnoise(x, y, s) {
  const xi = Math.floor(x);
  const yi = Math.floor(y);
  const xf = x - xi;
  const yf = y - yi;
  const u = xf * xf * (3 - 2 * xf);
  const v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi, s);
  const b = hash(xi + 1, yi, s);
  const c = hash(xi, yi + 1, s);
  const d = hash(xi + 1, yi + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x, y, s, oct = 5) {
  let sum = 0;
  let amp = 0.5;
  let f = 1;
  let norm = 0;
  for (let i = 0; i < oct; i++) {
    sum += amp * vnoise(x * f, y * f, s + i * 101);
    norm += amp;
    amp *= 0.5;
    f *= 2.03;
  }
  return sum / norm;
}
/** Bükülmüş gürültü: alevin girdaplı dokusu. */
function warp(x, y, s, k = 1.4) {
  const wx = fbm(x + 5.2, y + 1.3, s + 7, 4);
  const wy = fbm(x + 1.7, y + 9.2, s + 9, 4);
  return fbm(x + k * wx, y + k * wy, s);
}
/** Açıya göre dikişsiz gürültü (yıldız ve ateş topunun kenarı). */
function ring(th, s, k = 1.6, oct = 4) {
  return fbm(Math.cos(th) * k + 7.3, Math.sin(th) * k + 3.1, s, oct);
}
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
/** a'dan b'ye yumuşak geçiş (a > b ise azalan). */
function smooth(a, b, x) {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
}

// --- hücreler ---------------------------------------------------------------
/** Yandan alev: birkaç alev dilinin birleşimi. Her dil namlu ucundan çıkan eğik bir orta çizgi boyunca incelir ve kendi ucunda
 *  sivrilir (ue: boyu, ve: ucunun yana kayması, W: en geniş yerinin yarı eni). u 0 (namlu ucu) .. 1, v −1..1. */
function tongue(u, v, p) {
  const edge = warp(u * 4 + p.s, v * 3, p.s + 2);
  const fine = fbm(u * 10 + p.s, v * 10, p.s + 6, 4);
  const inner = smooth(0.18, 0.86, warp(u * 3.4 + 3 + p.s, v * 4.2, p.s + 3, 1.8));
  let keep = 1;
  let heat = 0;
  let dMin = 9;
  for (const l of p.lobes) {
    const r = u / l.ue;
    if (r >= 1.05) continue;
    const rr = Math.min(r, 1);
    const w = Math.max(0.012, l.W * Math.pow(Math.sin(Math.PI * Math.pow(Math.max(rr, 1e-4), l.a ?? 0.62)), 0.85));
    const vc = l.ve * Math.pow(rr, l.bend ?? 1.25);
    let d = Math.abs(v - vc) / w;
    d += (edge - 0.5) * p.T * (0.25 + r) + (fine - 0.5) * 0.42 * (0.15 + r);
    const b = smooth(1.05, 0.5, d) * smooth(1.02, 0.78, r + (fine - 0.5) * 0.2) * (l.k ?? 1);
    keep *= 1 - clamp(b);
    heat = Math.max(heat, Math.exp(-((d / 0.42) ** 2)) * Math.pow(Math.max(0, 1 - r), 1.5) * (l.k ?? 1));
    dMin = Math.min(dMin, d);
  }
  let body = (1 - keep) * smooth(0, 0.02, u) * (0.5 + 0.62 * inner);
  heat *= 0.7 + 0.5 * inner;
  if (p.knot) {
    const kd = Math.hypot((u - 0.2) / 0.06, v / 0.34);
    const k = Math.exp(-kd * kd);
    body = Math.max(body, k);
    heat = Math.max(heat, k * 0.95);
  }
  const er = clamp(0.18 + 0.55 * fbm(u * 6 + 11 + p.s, v * 6, p.s + 5, 4) + 0.38 * (1 - u) - 0.32 * Math.min(1, dMin));
  return [clamp(body), clamp(heat) * clamp(body * 1.6), er];
}

/** Ortada ateş topu: x, y −1..1. */
function burst(x, y, p) {
  const r = Math.hypot(x, y);
  const th = Math.atan2(y, x);
  let R = p.R * (0.72 + 0.55 * ring(th, p.s, 1.8));
  for (const l of p.lobes) {
    let dt = Math.abs(th - l.a) % (Math.PI * 2);
    if (dt > Math.PI) dt = Math.PI * 2 - dt;
    R += l.h * Math.exp(-((dt / l.w) ** 2));
  }
  const n = warp(x * 2.6 + p.s, y * 2.6, p.s + 1);
  const fine = fbm(x * 9 + p.s, y * 9, p.s + 6, 4);
  const rr = r + (fine - 0.5) * 0.12;
  let body = smooth(R * (1.0 + 0.25 * (n - 0.5)), R * 0.86, rr) * (0.3 + 0.8 * smooth(0.3, 0.75, n));
  body *= smooth(0.97, 0.88, r);
  const heat = Math.exp(-((r / (R * 0.45)) ** 2)) * 0.75;
  const er = clamp(0.2 + 0.55 * fbm(x * 4 + 9, y * 4 + p.s, p.s + 2, 4) + 0.42 * (1 - r / Math.max(R, 0.05)));
  return [clamp(body), clamp(heat) * clamp(body * 1.5), er];
}

/** Önden yıldız: x, y −1..1. */
function star(x, y, p) {
  const r = Math.hypot(x, y);
  const th = Math.atan2(y, x);
  let edge = p.round * (0.8 + 0.4 * ring(th, p.s, 2.2));
  for (const q of p.petals) {
    let dt = Math.abs(th - q.a) % (Math.PI * 2);
    if (dt > Math.PI) dt = Math.PI * 2 - dt;
    // Yaprak uca doğru incelir: açısal en yarıçapla daralır
    const w = q.w * (1 - 0.55 * smooth(0, q.l, r));
    edge = Math.max(edge, q.l * Math.exp(-((dt / w) ** 2)));
  }
  const n = warp(x * 3 + p.s, y * 3, p.s + 1);
  edge *= 0.85 + 0.3 * n;
  let body = smooth(edge, edge * 0.3, r) * (0.65 + 0.6 * n);
  body = Math.max(body, Math.exp(-((r / 0.16) ** 2)));
  body *= smooth(0.97, 0.86, r);
  const heat = Math.exp(-((r / 0.24) ** 2));
  const er = clamp(0.22 + 0.5 * fbm(x * 5 + 3, y * 5 + p.s, p.s + 2, 4) + 0.45 * (1 - r));
  return [clamp(body), clamp(heat) * clamp(body * 1.6), er];
}

/** Namlu ağzındaki ilk parlama: küçük, beyaz-sıcak, hafif yamuk. */
function core(x, y) {
  const n = fbm(x * 3 + 2, y * 3 + 5, 77, 4);
  const e = (x / 0.46) ** 2 + (y / 0.3) ** 2;
  const body = Math.exp(-e * 2.1) * (0.85 + 0.3 * n);
  return [clamp(body), clamp(body * 1.15), clamp(0.45 + 0.55 * Math.exp(-e))];
}

let seed = 12345;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function petals(n, l0, l1, w0, w1, jit = 0.5, start = rnd() * Math.PI * 2) {
  return Array.from({ length: n }, (_, k) => ({
    a: start + (k / n) * Math.PI * 2 + (rnd() - 0.5) * jit,
    l: l0 + rnd() * (l1 - l0),
    w: w0 + rnd() * (w1 - w0),
  }));
}
function lobes(n, h0, h1) {
  return Array.from({ length: n }, () => ({ a: rnd() * Math.PI * 2, h: h0 + rnd() * (h1 - h0), w: 0.35 + rnd() * 0.5 }));
}

const CELLS = [];
// 0–3: alev dilleri (yandan). Yan diller dar ve az açılır, ucu yuvarlakça: diken gibi görünmesin.
const LOBES_RAGGED = Array.from({ length: 6 }, (_, k) => ({
  ue: 0.48 + rnd() * 0.45,
  ve: (rnd() - 0.5) * 0.7,
  W: 0.16 + rnd() * 0.16,
  a: 0.45 + rnd() * 0.2,
  k: k === 0 ? 1 : 0.8,
}));
LOBES_RAGGED[0].ve = 0.04;
LOBES_RAGGED[0].ue = 0.97;
LOBES_RAGGED[0].W = 0.36;
CELLS[0] = (u, v) => tongue(u, v, { s: 11, T: 0.75, lobes: [
  { ue: 0.98, ve: 0.04, W: 0.4 }, { ue: 0.74, ve: 0.3, W: 0.22, a: 0.48, k: 0.85 }, { ue: 0.66, ve: -0.28, W: 0.21, a: 0.48, k: 0.85 },
  { ue: 0.52, ve: 0.14, W: 0.2, a: 0.5, k: 0.8 }, { ue: 0.58, ve: -0.12, W: 0.18, a: 0.5, k: 0.75 },
] });
CELLS[1] = (u, v) => tongue(u, v, { s: 23, T: 0.7, knot: true, lobes: [
  { ue: 0.96, ve: -0.05, W: 0.34, a: 0.7 }, { ue: 0.6, ve: 0.26, W: 0.19, a: 0.5, k: 0.8 }, { ue: 0.56, ve: -0.24, W: 0.19, a: 0.5, k: 0.8 },
] });
CELLS[2] = (u, v) => tongue(u, v, { s: 37, T: 0.75, lobes: [
  { ue: 0.95, ve: 0.24, W: 0.28, a: 0.55 }, { ue: 0.86, ve: -0.22, W: 0.27, a: 0.55 }, { ue: 0.5, ve: 0.02, W: 0.26, k: 0.85 },
  { ue: 0.62, ve: 0.36, W: 0.15, a: 0.45, k: 0.7 },
] });
CELLS[3] = (u, v) => tongue(u, v, { s: 41, T: 0.85, lobes: LOBES_RAGGED });
// 4–5: ince alev uçları
CELLS[4] = (u, v) => tongue(u, v, { s: 53, T: 0.6, lobes: [{ ue: 0.98, ve: 0.05, W: 0.22, a: 0.6 }, { ue: 0.62, ve: -0.14, W: 0.14, a: 0.5, k: 0.8 }] });
CELLS[5] = (u, v) => tongue(u, v, { s: 67, T: 0.65, lobes: [{ ue: 0.96, ve: 0.4, W: 0.23, bend: 1.8, a: 0.55 }, { ue: 0.64, ve: 0.08, W: 0.15, a: 0.5, k: 0.8 }] });
// 6–8: ateş topları
const B6 = { s: 71, R: 0.6, lobes: lobes(5, 0.06, 0.2) };
const B7 = { s: 83, R: 0.55, lobes: lobes(7, 0.05, 0.22) };
const B8 = { s: 97, R: 0.62, lobes: lobes(4, 0.08, 0.18) };
CELLS[6] = (x, y) => burst(x, y, B6);
CELLS[7] = (x, y) => burst(x, y, B7);
CELLS[8] = (x, y) => burst(x, y, B8);
// 9–11: yıldızlar
const S9 = { s: 101, round: 0.2, petals: petals(4, 0.78, 0.9, 0.16, 0.22, 0.12, Math.PI / 4) };
const S10 = { s: 113, round: 0.24, petals: petals(6, 0.5, 0.85, 0.22, 0.36, 0.6) };
const S11 = { s: 127, round: 0.2, petals: petals(10, 0.45, 0.92, 0.07, 0.13, 0.35) };
CELLS[9] = (x, y) => star(x, y, S9);
CELLS[10] = (x, y) => star(x, y, S10);
CELLS[11] = (x, y) => star(x, y, S11);
// 12: çekirdek
CELLS[12] = (x, y) => core(x, y);
// 13–15: ek çeşitler
CELLS[13] = (u, v) => tongue(u, v, { s: 131, T: 0.8, lobes: [
  { ue: 0.9, ve: 0, W: 0.48, a: 0.5 }, { ue: 0.78, ve: 0.36, W: 0.24, a: 0.45, k: 0.85 }, { ue: 0.74, ve: -0.34, W: 0.24, a: 0.45, k: 0.85 },
  { ue: 0.58, ve: 0.2, W: 0.2, a: 0.5, k: 0.8 }, { ue: 0.62, ve: -0.18, W: 0.2, a: 0.5, k: 0.8 },
] });
const B14 = { s: 149, R: 0.5, lobes: lobes(6, 0.1, 0.28) };
const S15 = { s: 157, round: 0.22, petals: petals(7, 0.45, 0.9, 0.12, 0.3, 0.9) };
CELLS[14] = (x, y) => burst(x, y, B14);
CELLS[15] = (x, y) => star(x, y, S15);
const SIDE = new Set([0, 1, 2, 3, 4, 5, 13]);

const buf = Buffer.alloc(N * N * 4);
const prev = PREVIEW ? Buffer.alloc(N * N * 3) : null;
const t0 = Date.now();
for (let c = 0; c < 16; c++) {
  const ox = (c % 4) * C;
  const oy = Math.floor(c / 4) * C;
  const f = CELLS[c];
  for (let y = 0; y < C; y++) {
    for (let x = 0; x < C; x++) {
      const a = (x + 0.5) / C;
      const b = ((y + 0.5) / C) * 2 - 1;
      const [r, g, e] = SIDE.has(c) ? f(a, b) : f(a * 2 - 1, b);
      const i = ((oy + y) * N + ox + x) * 4;
      buf[i] = Math.round(255 * r);
      buf[i + 1] = Math.round(255 * g);
      buf[i + 2] = Math.round(255 * e);
      buf[i + 3] = 255;
      if (prev) {
        // Önizleme: ateş rengi, sıcakta beyaz (oyundaki gibi kabaca)
        const j = ((oy + y) * N + ox + x) * 3;
        const hr = 1;
        const hg = 0.62 + 0.38 * g;
        const hb = 0.25 + 0.7 * g;
        prev[j] = Math.round(255 * clamp(r * hr));
        prev[j + 1] = Math.round(255 * clamp(r * hg));
        prev[j + 2] = Math.round(255 * clamp(r * hb));
      }
    }
  }
}
console.log(`üretildi ${Date.now() - t0} ms`);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'namlu-'));
const raw = path.join(tmp, 'alev.rgba');
fs.writeFileSync(raw, buf);
fs.mkdirSync(path.dirname(OUT), { recursive: true });
execFileSync(FF, ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${N}x${N}`, '-i', raw, '-c:v', 'libwebp', '-lossless', '1', '-compression_level', '6', '-frames:v', '1', OUT]);
console.log(`yazıldı ${OUT} (${(fs.statSync(OUT).size / 1024).toFixed(0)} KB)`);
if (prev) {
  const rp = path.join(tmp, 'onizleme.rgb');
  fs.writeFileSync(rp, prev);
  execFileSync(FF, ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${N}x${N}`, '-i', rp, '-frames:v', '1', PREVIEW]);
  console.log(`önizleme ${PREVIEW}`);
}
fs.rmSync(tmp, { recursive: true, force: true });
