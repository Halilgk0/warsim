// Boyanmış zeminin (groundPaint.ts) işlemcideki eşi: aynı gürültü, aynı orman sınırı, aynı parseller. 3B ağaçlar ve çit
// çalıları (groundTrees.ts) yerlerini buradan alır; böylece boyalı taçların, çitlerin ve gölgelerin tam üstünde dururlar.
// Gölgelendiricideki bir formül değişirse buradaki de değişmeli (aynı adlar: gH → cell, gN → noise, gWood → wood, gParcel → parcel).

import { mulberry32, smoothstep } from '../core/math';
import { MAP_SIZE } from '../sim/mapData';
import { TERRAIN_N, TERRAIN_W } from '../sim/terrain';

/** Orman ağaçlarının ızgarası (m): hücre başına bir taç. */
export const CROWN_CELL = 13;
/** Açık arazideki tek ağaçların ızgarası (m). */
export const LONE_CELL = 34;
/** Örtü değeri (orman) bunun üstündeyse orman. */
export const WOOD_EDGE = 0.42;
/** Ağaç gövdesinin yapı ve yol açıklığının kenarına en az uzaklığı (m; gölgelendiricide de aynı). */
export const WOOD_PAD = 5;

/** Rastgele sayı dokusu (256², dört kanal): gürültü ve hücre sayıları. */
export const noiseData = ((): Uint8Array => {
  const rng = mulberry32(40917);
  const d = new Uint8Array(256 * 256 * 4);
  for (let i = 0; i < d.length; i++) d[i] = Math.floor(rng() * 256);
  return d;
})();

/** Tarla (0), orman (1), yapı yeri (2), 255: köşe başına; groundPaint.ts doldurur, gölgelendirici dokudan okur. */
export const coverData = new Uint8Array(TERRAIN_W * TERRAIN_W * 4);

/** Hücrenin k'inci rastgele sayısı (0..1). */
export function cell(i: number, j: number, k: number): number {
  return noiseData[(((j & 255) << 8) + (i & 255)) * 4 + k] / 255;
}

/** Değer gürültüsünün k'inci kanalı (0..1). */
export function noise(x: number, z: number, k: number): number {
  const i = Math.floor(x);
  const j = Math.floor(z);
  let u = x - i;
  let v = z - j;
  u = u * u * (3 - 2 * u);
  v = v * v * (3 - 2 * v);
  const a = cell(i, j, k);
  const b = cell(i + 1, j, k);
  const c = cell(i, j + 1, k);
  const d = cell(i + 1, j + 1, k);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

const clampN = (v: number) => (v < 0 ? 0 : v > TERRAIN_N ? TERRAIN_N : v);

/** Örtünün k'inci kanalı, çift doğrusal (0..1). */
export function coverLin(x: number, z: number, k: number): number {
  const gx = (x / MAP_SIZE + 0.5) * TERRAIN_N;
  const gz = (z / MAP_SIZE + 0.5) * TERRAIN_N;
  const i = Math.floor(gx);
  const j = Math.floor(gz);
  const u = gx - i;
  const v = gz - j;
  const i0 = clampN(i);
  const i1 = clampN(i + 1);
  const j0 = clampN(j) * TERRAIN_W;
  const j1 = clampN(j + 1) * TERRAIN_W;
  const a = coverData[(j0 + i0) * 4 + k];
  const b = coverData[(j0 + i1) * 4 + k];
  const c = coverData[(j1 + i0) * 4 + k];
  const d = coverData[(j1 + i1) * 4 + k];
  return (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v) / 255;
}

/** Örtünün k'inci kanalı, kübik (0..1): gölgelendiricideki gCubic. */
export function coverCubic(x: number, z: number, k: number): number {
  const gx = (x / MAP_SIZE + 0.5) * TERRAIN_N;
  const gz = (z / MAP_SIZE + 0.5) * TERRAIN_N;
  const i = Math.floor(gx);
  const j = Math.floor(gz);
  const u = gx - i;
  const v = gz - j;
  const u1 = 1 - u;
  const v1 = 1 - v;
  const wx0 = (u1 * u1 * u1) / 6;
  const wx1 = (4 - 6 * u * u + 3 * u * u * u) / 6;
  const wx3 = (u * u * u) / 6;
  const wx2 = 1 - wx0 - wx1 - wx3;
  const wz0 = (v1 * v1 * v1) / 6;
  const wz1 = (4 - 6 * v * v + 3 * v * v * v) / 6;
  const wz3 = (v * v * v) / 6;
  const wz2 = 1 - wz0 - wz1 - wz3;
  const i0 = clampN(i - 1) * 4 + k;
  const i1 = clampN(i) * 4 + k;
  const i2 = clampN(i + 1) * 4 + k;
  const i3 = clampN(i + 2) * 4 + k;
  const row = (jj: number): number => {
    const o = clampN(jj) * TERRAIN_W * 4;
    return coverData[o + i0] * wx0 + coverData[o + i1] * wx1 + coverData[o + i2] * wx2 + coverData[o + i3] * wx3;
  };
  return (row(j - 1) * wz0 + row(j) * wz1 + row(j + 1) * wz2 + row(j + 2) * wz3) / 255;
}

/** Orman değeri: WOOD_EDGE üstü orman (gölgelendiricide gWood). */
export function wood(x: number, z: number): number {
  const e = coverCubic(x, z, 1);
  if (e < 0.06) return -1;
  return e + (noise(x / 210, z / 210, 0) - 0.5) * 0.34 + (noise(x / 52, z / 52, 1) - 0.5) * 0.2;
}

/** Yüksek yaylanın oynak sınırı (gölgelendiricide hj). */
export function ragged(h: number, x: number, z: number): number {
  return h + (noise(x / 470 + 9, z / 470 + 9, 0) - 0.5) * 260 + (noise(x / 96 + 5, z / 96 + 5, 0) - 0.5) * 90;
}

/** Ağaçsız dairenin kenarı pergelle çizilmiş gibi durmasın: yarıçaptan düşülen pay (m; gölgelendiricide gOpen). */
export function openWobble(x: number, z: number, r: number): number {
  return (noise(x / 38 + 7, z / 38 + 7, 2) - 0.5) * Math.min(22, r * 0.24);
}

/**
 * İğne yapraklı payı (0..1; gölgelendiricide aynısı). Yükseklikle artar; alçakta meşcere meşcere (~340 m'lik öbekler): yapraklı
 * ormanın içinde koyu çam kümeleri (2026-12-27; eskiden ovada her on altı ağaçtan biri, ağaç ağaç serpili). Kışın yapraklı
 * ağaç yapraksız: çam kümeleri geniş, orman beyazın içinde koyu yeşil ve kahve okunur.
 */
export function pineShare(h: number, x: number, z: number): number {
  return pineAt(noise(x / 420 + 3, z / 420 + 3, 1) * 0.66 + noise(x / 130 + 7, z / 130 + 7, 1) * 0.34, smoothstep(420, 950, ragged(h, x, z)), pineSeason.winter);
}
/** Meşcere gürültüsü (0..1) ve yayla payından iğne yapraklı payı; PINE_GLSL ile aynı. */
const pineAt = (n: number, high: number, winter: boolean): number => {
  const e = winter ? 0.46 : 0.62;
  return Math.max(0.05 + 0.85 * smoothstep(e - 0.16, e + 0.16, n), 0.06 + 0.9 * high);
};
/** Mevsim (terrain.ts setWinter): kışın çam kümeleri geniş. */
export const pineSeason = { winter: false };
/** pineAt'in gölgelendiricideki eşi (gWinter 0/1). */
export const PINE_GLSL = /* glsl */ `
  float gPine( float n, float high ) {
    float e = mix( 0.62, 0.46, gWinter );
    return max( 0.05 + 0.85 * smoothstep( e - 0.16, e + 0.16, n ), 0.06 + 0.9 * high );
  }
`;

export interface Parcel {
  /** Ürün, ton, tarla eşiği, tür. */
  id: [number, number, number, number];
  dOut: number;
  eid: number;
  /** En yakın dış kenarın yönü (dışa). */
  ex: number;
  ez: number;
  /** Şeritlerin yönü. */
  dx: number;
  dz: number;
  /** Ortası. */
  mx: number;
  mz: number;
}

const _p: Parcel = { id: [0, 0, 0, 0], dOut: 0, eid: 0, ex: 0, ez: 0, dx: 1, dz: 0, mx: 0, mz: 0 };

/** Noktanın parseli (gölgelendiricide gParcel). Dönen nesne her çağrıda aynıdır. */
export function parcel(x: number, z: number): Parcel {
  const rpx = x / 4300 + noise(x / 1400, z / 1400, 0) * 0.35;
  const rpz = z / 4300 + noise(x / 1400, z / 1400, 1) * 0.35;
  const rcx = Math.floor(rpx);
  const rcz = Math.floor(rpz);
  let bd = 1e9;
  let bx = rcx;
  let bz = rcz;
  for (let j = -1; j <= 1; j++) {
    for (let i = -1; i <= 1; i++) {
      const ox = rcx + i + 0.15 + 0.7 * cell(rcx + i, rcz + j, 0) - rpx;
      const oz = rcz + j + 0.15 + 0.7 * cell(rcx + i, rcz + j, 1) - rpz;
      const d = ox * ox + oz * oz;
      if (d < bd) {
        bd = d;
        bx = rcx + i;
        bz = rcz + j;
      }
    }
  }
  const a = (cell(bx + 53, bz + 17, 0) - 0.5) * 2.6;
  const ca = Math.cos(a);
  const sa = Math.sin(a);
  const wx = x + (noise(x / 620 + 11, z / 620 + 11, 0) - 0.5) * 130;
  const wz = z + (noise(x / 620 + 11, z / 620 + 11, 1) - 0.5) * 130;
  const qx = ca * wx + sa * wz;
  const qz = -sa * wx + ca * wz;
  const H = 270 + 160 * cell(bx + 53, bz + 17, 2);
  const W = H * 1.5;
  const salt = bx * 73 + bz * 179;
  let r = Math.floor(qz / H);
  let fy = qz / H - r;
  let b0 = (cell(r, salt, 0) - 0.5) * 0.55;
  let b1 = (cell(r + 1, salt, 0) - 0.5) * 0.55;
  if (fy < b0) {
    r -= 1;
    fy += 1;
    b1 = b0;
    b0 = (cell(r, salt, 0) - 0.5) * 0.55;
  } else if (fy > 1 + b1) {
    r += 1;
    fy -= 1;
    b0 = b1;
    b1 = (cell(r + 1, salt, 0) - 0.5) * 0.55;
  }
  const y0 = (fy - b0) * H;
  const y1 = (1 + b1 - fy) * H;
  const ri = r * 131 + salt;
  const fxx = qx / W + cell(r, salt, 1);
  let cc = Math.floor(fxx);
  let fx = fxx - cc;
  let e0 = (cell(cc, ri, 0) - 0.5) * 0.6;
  let e1 = (cell(cc + 1, ri, 0) - 0.5) * 0.6;
  if (fx < e0) {
    cc -= 1;
    fx += 1;
    e1 = e0;
    e0 = (cell(cc, ri, 0) - 0.5) * 0.6;
  } else if (fx > 1 + e1) {
    cc += 1;
    fx -= 1;
    e0 = e1;
    e1 = (cell(cc + 1, ri, 0) - 0.5) * 0.6;
  }
  const x0 = (fx - e0) * W;
  const x1 = (1 + e1 - fx) * W;
  const n = 1 + Math.floor(cell(cc, ri, 2) * 3.3);
  const along = cell(cc, ri, 3) < 0.5;
  const w = along ? y0 + y1 : x0 + x1;
  const s = ((along ? y0 : x0) / w) * n;
  const si = Math.floor(s);
  const sf = s - si;
  for (let k = 0; k < 4; k++) _p.id[k] = cell(cc * 7 + si, ri * 7 + 3, k);
  _p.dx = along ? ca : -sa;
  _p.dz = along ? sa : ca;
  const ds = ((0.5 - sf) * w) / n;
  const mu = along ? (x1 - x0) * 0.5 : ds;
  const mv = along ? ds : (y1 - y0) * 0.5;
  _p.mx = x + ca * mu - sa * mv;
  _p.mz = z + sa * mu + ca * mv;
  _p.dOut = y0;
  _p.ex = sa;
  _p.ez = -ca;
  _p.eid = cell(r, salt, 2);
  if (y1 < _p.dOut) {
    _p.dOut = y1;
    _p.ex = -sa;
    _p.ez = ca;
    _p.eid = cell(r + 1, salt, 2);
  }
  if (x0 < _p.dOut) {
    _p.dOut = x0;
    _p.ex = -ca;
    _p.ez = -sa;
    _p.eid = cell(cc, ri, 1);
  }
  if (x1 < _p.dOut) {
    _p.dOut = x1;
    _p.ex = ca;
    _p.ez = sa;
    _p.eid = cell(cc + 1, ri, 1);
  }
  return _p;
}

/** Parsel ekili mi (örtü ortasından okunur: tarla bölgesinin sınırı bütün parsellerden oluşur). */
export function farmed(p: Parcel): boolean {
  return coverLin(p.mx, p.mz, 0) > 0.12 + 0.3 * p.id[2];
}

/** Kenar türü: toprak yol, çit, ot. Gölgelendiricide aynı eşikler. */
export const TRACK_MAX = 0.34;
export const HEDGE_MAX = 0.86;
/** Çitteki boşluk (bu değerin altında çalı yok). */
export function hedgeGap(x: number, z: number): number {
  return noise(x / 44 + 19, z / 44 + 19, 0);
}
/** Parselin türü bundan büyükse meyve bahçesi. */
export const ORCHARD_MIN = 0.93;
export const ORCHARD_CELL = 9;
