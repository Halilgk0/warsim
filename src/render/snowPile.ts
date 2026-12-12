// Biriken kar (2026-12-12, kış haritası, erken erişim): yüzey karının (arch.ts) üstüne gerçek kalınlık. Her yerde aynı seviyede
// değil, kar nerede toplanırsa orada:
// - Çatı karı: eğime göre (düz çatıda kalın, dik çatıda ince, yer yer kaymış); rüzgâraltı yamaçta kalın; kenarda yuvarlanır ve
//   saçaktan taşar. Alınan yüzey çatının kendi üst yüzleri: yeni çatı kendiliğinden kar alır.
// - Duvar dibi yığını: rüzgâraltında yüksek, rüzgâra bakan yanda alçak, duvar boyunca dalgalı; kapı, vitrin ve hangar ağzı açık.
// - Küreme seti ve küme (snowBank, snowHeap): pist, taksi yolu ve apron kenarına küremenin yığdığı kar (airbaseWinter.ts).
// - Üstü kapalı parça (hangar döşemesi, sundurma altındaki araç) işaretlenir, yüzey karı da almaz (arch.ts roofed).
// Parçalar ArchBatch'e, birleştirmeden hemen önce eklenir (addSnow): yapı başına çizim çağrısı artmaz, araziye oturtma ve inşaat
// kırpması kendiliğinden işler. Ev başına ~200–650, fabrika ~17 bin, hava üssü küreme setleriyle ~31 bin üçgen; Düşük kalitede daha iri
// bölünür (yaklaşık yarısı).

import * as THREE from 'three';
import { SURF, type ArchBatch, type RawParts } from './arch';
import { snowU } from './snow';
import { quality } from '../ui/settings';

/** Rüzgârın estiği yön (dünya ekseninde, birim): arazideki kar dalgalarıyla aynı (terrain.ts). Kar bu yana yığılır. */
const WIND_X = 0.949;
const WIND_Z = 0.316;

export interface SnowOpt {
  /** Yapının dünyadaki dönüşü (Y, radyan) ve yeri: rüzgâr yönü ve derinlik için. */
  yaw: number;
  x?: number;
  y: number;
  z?: number;
  seed: number;
  /** Önü açık tutulan yerler (hangar ağzı): [x, z, yön, yarı en, boy]; yön burnun baktığı yan (sin, cos). */
  clear?: number[][];
  /** Parçalardan bulunamayan gövdeler (ince duvarlı hangar): [cx, cz, yarı en, yarı boy, ry, yükseklik]. */
  bodies?: number[][];
}

const h2 = (i: number, j: number, s: number): number => {
  const v = Math.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453;
  return v - Math.floor(v);
};
/** Değer gürültüsü (0–1), hücre 1 birim. */
export function noise2(x: number, z: number, s: number): number {
  const i = Math.floor(x);
  const j = Math.floor(z);
  let f = x - i;
  let g = z - j;
  f = f * f * (3 - 2 * f);
  g = g * g * (3 - 2 * g);
  const a = h2(i, j, s);
  const b = h2(i + 1, j, s);
  const c = h2(i, j + 1, s);
  const d = h2(i + 1, j + 1, s);
  return a + (b - a) * f + (c - a) * g + (a - b - c + d) * f * g;
}
const ss = (a: number, b: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

/** Kar derinliği (snow.ts snowDepth'in işlemcideki eşi, güneş yönü hariç): 0–1,25. */
function depthAt(y: number, z: number): number {
  const line = snowU.snowLine.value + z * snowU.snowGradZ.value;
  const b = snowU.snowBand.value;
  return snowU.snowBase.value + (1.25 - snowU.snowBase.value) * ss(line - b, line + b, y);
}

/** Kar parçası: konum, normal, ton; bitince ham parça olarak yığına eklenir. */
class Piece {
  readonly p: number[] = [];
  readonly n: number[] = [];
  readonly t: number[] = [];

  /**
   * İndeksli ağ: köşeler (x, y, z), köşe başına ton; pürüzsüz normal, yüzü yukarı. soft: köşe başına 0–1, normali yukarı
   * çevirir: yığının eteği yerdeki karla aynı ışığı alır, keskin kenarı görünmeden ona karışır.
   */
  sheet(v: number[], tone: number[] | number, idx: number[], soft?: number[]): void {
    const nv = v.length / 3;
    const nr = new Float32Array(nv * 3);
    let up = 0;
    for (let i = 0; i < idx.length; i += 3) {
      const a = idx[i] * 3;
      const b = idx[i + 1] * 3;
      const c = idx[i + 2] * 3;
      const ux = v[b] - v[a];
      const uy = v[b + 1] - v[a + 1];
      const uz = v[b + 2] - v[a + 2];
      const wx = v[c] - v[a];
      const wy = v[c + 1] - v[a + 1];
      const wz = v[c + 2] - v[a + 2];
      const nx = uy * wz - uz * wy;
      const ny = uz * wx - ux * wz;
      const nz = ux * wy - uy * wx;
      up += ny;
      for (const k of [a, b, c]) {
        nr[k] += nx;
        nr[k + 1] += ny;
        nr[k + 2] += nz;
      }
    }
    const f = up < 0 ? -1 : 1;
    for (let i = 0; i < nv; i++) {
      const l = Math.hypot(nr[i * 3], nr[i * 3 + 1], nr[i * 3 + 2]) || 1;
      for (let k = 0; k < 3; k++) nr[i * 3 + k] *= f / l;
      const q = soft?.[i] ?? 0;
      if (q > 0) {
        const nx = nr[i * 3] * (1 - q);
        const ny = nr[i * 3 + 1] * (1 - q) + q;
        const nz = nr[i * 3 + 2] * (1 - q);
        const m = Math.hypot(nx, ny, nz) || 1;
        nr[i * 3] = nx / m;
        nr[i * 3 + 1] = ny / m;
        nr[i * 3 + 2] = nz / m;
      }
    }
    const put = (i: number): void => {
      this.p.push(v[i * 3], v[i * 3 + 1], v[i * 3 + 2]);
      this.n.push(nr[i * 3], nr[i * 3 + 1], nr[i * 3 + 2]);
      this.t.push(typeof tone === 'number' ? tone : tone[i]);
    };
    for (let i = 0; i < idx.length; i += 3) {
      put(idx[i]);
      put(idx[i + (f < 0 ? 2 : 1)]);
      put(idx[i + (f < 0 ? 1 : 2)]);
    }
  }

  /** Düz yüzlü üçgen (çatı karının kenarı). */
  tri(a: number[], b: number[], c: number[], t: number): void {
    const ux = b[0] - a[0];
    const uy = b[1] - a[1];
    const uz = b[2] - a[2];
    const wx = c[0] - a[0];
    const wy = c[1] - a[1];
    const wz = c[2] - a[2];
    let nx = uy * wz - uz * wy;
    let ny = uz * wx - ux * wz;
    let nz = ux * wy - uy * wx;
    const l = Math.hypot(nx, ny, nz);
    if (l < 1e-7) return;
    nx /= l;
    ny /= l;
    nz /= l;
    this.p.push(...a, ...b, ...c);
    for (let k = 0; k < 3; k++) {
      this.n.push(nx, ny, nz);
      this.t.push(t);
    }
  }

  flush(raw: RawParts, surf: number = SURF.snow): void {
    const n = this.p.length / 3;
    if (!n) return;
    const g = new THREE.BufferGeometry();
    const pos = Float32Array.from(this.p);
    const col = new Float32Array(n * 3);
    let x0 = Infinity;
    let y0 = Infinity;
    let z0 = Infinity;
    let x1 = -Infinity;
    let y1 = -Infinity;
    let z1 = -Infinity;
    for (let i = 0; i < n; i++) {
      const t = this.t[i];
      // Ton 1 temiz kar; aşağısı toprak karışmış (küreme seti): sıcak griye
      col[i * 3] = t;
      col[i * 3 + 1] = t * (0.96 + 0.04 * t);
      col[i * 3 + 2] = t * (0.88 + 0.12 * t);
      x0 = Math.min(x0, pos[i * 3]);
      x1 = Math.max(x1, pos[i * 3]);
      y0 = Math.min(y0, pos[i * 3 + 1]);
      y1 = Math.max(y1, pos[i * 3 + 1]);
      z0 = Math.min(z0, pos[i * 3 + 2]);
      z1 = Math.max(z1, pos[i * 3 + 2]);
    }
    const nor = Float32Array.from(this.n);
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.setAttribute('surf', new THREE.BufferAttribute(new Float32Array(n).fill(surf), 1));
    g.setAttribute('pl', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute('ps', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute('pn', new THREE.BufferAttribute(nor.slice(), 3));
    raw.parts.push(g);
    raw.meta.push(n, x0, y0, z0, x1, y1, z1);
    raw.surfs.push(surf);
    raw.rects.push((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, 0);
  }
}

// ------------------------------------------------------------------ örtü (üstü kapalı mı)

const CELL = 24;

/** Üstü örten parçalar (çatı, kemer, kat): düşey ışın sorgusu için üçgenleri ve ızgarası. */
class Covers {
  private readonly tris: (Float32Array | null)[];
  private readonly grid = new Map<number, number[]>();

  constructor(private readonly raw: RawParts) {
    const n = raw.parts.length;
    this.tris = new Array(n).fill(null);
    for (let p = 0; p < n; p++) {
      const s = raw.surfs[p];
      if (s >= SURF.leaf || s === SURF.water || s % 1) continue;
      const m = p * 7;
      if (Math.min(raw.rects[p * 5 + 2], raw.rects[p * 5 + 3]) < 0.6 || raw.meta[m + 5] < 2) continue;
      for (let i = Math.floor(raw.meta[m + 1] / CELL); i <= Math.floor(raw.meta[m + 4] / CELL); i++) {
        for (let j = Math.floor(raw.meta[m + 3] / CELL); j <= Math.floor(raw.meta[m + 6] / CELL); j++) {
          const k = i * 4096 + j;
          const l = this.grid.get(k);
          if (l) l.push(p);
          else this.grid.set(k, [p]);
        }
      }
    }
  }

  /** (x, z)'de y'den yüksekte bir yüzey var mı (self hariç). */
  above(x: number, y: number, z: number, self: number): boolean {
    const l = this.grid.get(Math.floor(x / CELL) * 4096 + Math.floor(z / CELL));
    if (!l) return false;
    const me = this.raw.meta;
    for (const p of l) {
      if (p === self) continue;
      const m = p * 7;
      if (me[m + 5] <= y || x < me[m + 1] || x > me[m + 4] || z < me[m + 3] || z > me[m + 6]) continue;
      const a = (this.tris[p] ??= this.raw.parts[p].getAttribute('position').array as Float32Array);
      for (let i = 0; i < a.length; i += 9) {
        const x0 = a[i];
        const z0 = a[i + 2];
        const e1x = a[i + 3] - x0;
        const e1z = a[i + 5] - z0;
        const e2x = a[i + 6] - x0;
        const e2z = a[i + 8] - z0;
        const d = e1x * e2z - e2x * e1z;
        if (d > -1e-6 && d < 1e-6) continue;
        const qx = x - x0;
        const qz = z - z0;
        const u = (qx * e2z - e2x * qz) / d;
        if (u < 0 || u > 1) continue;
        const v = (e1x * qz - qx * e1z) / d;
        if (v < 0 || u + v > 1) continue;
        if (a[i + 1] + u * (a[i + 4] - a[i + 1]) + v * (a[i + 7] - a[i + 1]) > y) return true;
      }
    }
    return false;
  }
}

// ------------------------------------------------------------------ çatı karı

/** Çatı sayılmayan yüzeyler: cam, zemin, su, bitki, kar; düz (boyalı işaret) ve kum torbası. */
const NO_CAP = new Set<number>([SURF.plain, SURF.curtain, SURF.grass, SURF.paving, SURF.asphalt, SURF.runway, SURF.sandbag, SURF.water, SURF.earth, SURF.psp, SURF.leaf, SURF.flowers, SURF.snow, SURF.packed, SURF.hangarDoor]);

/**
 * Kemer çatı (çok yüzlü, dikdörtgen tabanlı): yüzleri bölmek yerine üstüne ızgara serilir (enine 8, boyuna ~6 m), yükseklik
 * çatının yüzlerinden okunur. Üçgen yaklaşık altıda bire iner. Uymayan biçimde (kubbe, külah) false.
 */
function archGrid(raw: RawParts, p: number, pos: Float32Array, src: number[], area: number, coarse: number, vx: number[], vy: number[], vz: number[], tri: number[]): boolean {
  const r = p * 5;
  const cx = raw.rects[r];
  const cz = raw.rects[r + 1];
  const c = Math.cos(raw.rects[r + 4]);
  const s = Math.sin(raw.rects[r + 4]);
  let u0 = Infinity;
  let u1 = -Infinity;
  let w0 = Infinity;
  let w1 = -Infinity;
  let cu = 0;
  let cw = 0;
  for (const i of src) {
    for (let k = i; k < i + 9; k += 3) {
      const dx = pos[k] - cx;
      const dz = pos[k + 2] - cz;
      const u = dx * c - dz * s;
      const w = dx * s + dz * c;
      u0 = Math.min(u0, u);
      u1 = Math.max(u1, u);
      w0 = Math.min(w0, w);
      w1 = Math.max(w1, w);
    }
    const ax = pos[i + 3] - pos[i];
    const ay = pos[i + 4] - pos[i + 1];
    const az = pos[i + 5] - pos[i + 2];
    const bx = pos[i + 6] - pos[i];
    const by = pos[i + 7] - pos[i + 1];
    const bz = pos[i + 8] - pos[i + 2];
    const nx = ay * bz - az * by;
    const nz = ax * by - ay * bx;
    cu += Math.abs(nx * c - nz * s);
    cw += Math.abs(nx * s + nz * c);
  }
  const lu = u1 - u0;
  const lw = w1 - w0;
  if (area < lu * lw * 0.86) return false;
  const along = (l: number): number => Math.max(2, Math.round(l / (6.2 * coarse)));
  const nu = cu > cw ? (coarse > 1 ? 6 : 8) : along(lu);
  const nw = cu > cw ? along(lw) : coarse > 1 ? 6 : 8;
  for (let j = 0; j <= nw; j++) {
    for (let i = 0; i <= nu; i++) {
      const u = u0 + lu * (0.002 + (0.996 * i) / nu);
      const w = w0 + lw * (0.002 + (0.996 * j) / nw);
      const x = cx + u * c + w * s;
      const z = cz - u * s + w * c;
      let y = -Infinity;
      for (const k of src) {
        const x0 = pos[k];
        const z0 = pos[k + 2];
        const e1x = pos[k + 3] - x0;
        const e1z = pos[k + 5] - z0;
        const e2x = pos[k + 6] - x0;
        const e2z = pos[k + 8] - z0;
        const d = e1x * e2z - e2x * e1z;
        if (d > -1e-6 && d < 1e-6) continue;
        const a = ((x - x0) * e2z - e2x * (z - z0)) / d;
        const b = (e1x * (z - z0) - (x - x0) * e1z) / d;
        if (a < -0.02 || b < -0.02 || a + b > 1.02) continue;
        y = Math.max(y, pos[k + 1] + a * (pos[k + 4] - pos[k + 1]) + b * (pos[k + 7] - pos[k + 1]));
      }
      if (y === -Infinity) {
        vx.length = vy.length = vz.length = 0;
        return false;
      }
      vx.push(x);
      vy.push(y);
      vz.push(z);
    }
  }
  const N = nu + 1;
  for (let j = 0; j < nw; j++) {
    for (let i = 0; i < nu; i++) {
      const a = j * N + i;
      // Üst yüzün normali yukarı: (a, aşağı satır, sağ) sırası
      tri.push(a, a + N, a + 1, a + 1, a + N, a + N + 1);
    }
  }
  return true;
}

/**
 * Bir parçanın üst yüzlerine kar: yüzler birleştirilir, uzun kenarlar bölünür, her köşe eğime, rüzgâra ve gürültüye göre
 * yükselir; açık kenarlarda yuvarlanıp hafif taşar, altına yan yüz iner.
 */
function capPart(raw: RawParts, p: number, cov: Covers, wx: number, wz: number, depth: number, coarse: number, seed: number): void {
  const m = p * 7;
  const pos = raw.parts[p].getAttribute('position').array as Float32Array;
  // Üst yüzler ve alanı
  const src: number[] = [];
  let area = 0;
  for (let i = 0; i < pos.length; i += 9) {
    const ux = pos[i + 3] - pos[i];
    const uy = pos[i + 4] - pos[i + 1];
    const uz = pos[i + 5] - pos[i + 2];
    const vx = pos[i + 6] - pos[i];
    const vy = pos[i + 7] - pos[i + 1];
    const vz = pos[i + 8] - pos[i + 2];
    const nx = uy * vz - uz * vy;
    const ny = uz * vx - ux * vz;
    const nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz);
    if (l < 1e-6 || ny / l < 0.36) continue;
    src.push(i);
    area += ny / 2;
  }
  // Küçük üst yüzlerde (kasa, araç, kapı saçağı) yüzey karı yeter
  if (area < 6) return;
  const vx: number[] = [];
  const vy: number[] = [];
  const vz: number[] = [];
  let tri: number[] = [];
  const arch = src.length > 16 && archGrid(raw, p, pos, src, area, coarse, vx, vy, vz, tri);
  // Birleştir (2 cm): komşu yüzler köşe paylaşsın
  const weld = new Map<number, number>();
  const at = (i: number): number => {
    const key = ((Math.round(pos[i] * 50) + 131072) * 262144 + (Math.round(pos[i + 2] * 50) + 131072)) * 4096 + Math.round(pos[i + 1] * 50);
    let k = weld.get(key);
    if (k === undefined) {
      k = vx.length;
      weld.set(key, k);
      vx.push(pos[i]);
      vy.push(pos[i + 1]);
      vz.push(pos[i + 2]);
    }
    return k;
  };
  if (!arch) {
    for (const i of src) {
      const a = at(i);
      const b = at(i + 3);
      const c = at(i + 6);
      if (a !== b && b !== c && a !== c) tri.push(a, b, c);
    }
  }
  // Uzun kenarları böl (komşuda da aynı kenar bölünür: aralık açılmaz)
  const maxE = Math.min(11, Math.max(2.8, Math.sqrt(area) / 3.4)) * coarse;
  for (let pass = 0; pass < (arch ? 0 : 6); pass++) {
    const mids = new Map<number, number>();
    const midOf = (a: number, b: number): number => {
      const lo = Math.min(a, b);
      const hi = Math.max(a, b);
      if (Math.hypot(vx[a] - vx[b], vy[a] - vy[b], vz[a] - vz[b]) <= maxE) return -1;
      const key = lo * 1048576 + hi;
      let k = mids.get(key);
      if (k === undefined) {
        k = vx.length;
        mids.set(key, k);
        vx.push((vx[a] + vx[b]) / 2);
        vy.push((vy[a] + vy[b]) / 2);
        vz.push((vz[a] + vz[b]) / 2);
      }
      return k;
    };
    const out: number[] = [];
    let cut = false;
    for (let i = 0; i < tri.length; i += 3) {
      const a = tri[i];
      const b = tri[i + 1];
      const c = tri[i + 2];
      const ab = midOf(a, b);
      const bc = midOf(b, c);
      const ca = midOf(c, a);
      const n = (ab >= 0 ? 1 : 0) + (bc >= 0 ? 1 : 0) + (ca >= 0 ? 1 : 0);
      if (!n) out.push(a, b, c);
      else {
        cut = true;
        if (n === 3) out.push(a, ab, ca, ab, b, bc, ca, bc, c, ab, bc, ca);
        else if (n === 1) {
          if (ab >= 0) out.push(a, ab, c, ab, b, c);
          else if (bc >= 0) out.push(a, b, bc, a, bc, c);
          else out.push(a, b, ca, ca, b, c);
        } else if (ab < 0) out.push(a, b, bc, a, bc, ca, ca, bc, c);
        else if (bc < 0) out.push(a, ab, ca, ab, b, c, ab, c, ca);
        else out.push(a, ab, c, ab, bc, c, ab, b, bc);
      }
    }
    tri = out;
    if (!cut) break;
  }
  // Üstü kapalı üçgenler düşer (duvarın tepesi çatının altında, alçak çatı yükseğin altında)
  const keep: number[] = [];
  for (let i = 0; i < tri.length; i += 3) {
    const a = tri[i];
    const b = tri[i + 1];
    const c = tri[i + 2];
    if (!cov.above((vx[a] + vx[b] + vx[c]) / 3, (vy[a] + vy[b] + vy[c]) / 3 + 0.06, (vz[a] + vz[b] + vz[c]) / 3, p)) keep.push(a, b, c);
  }
  if (!keep.length) return;
  // Köşe normalleri ve açık kenarlar
  const nv = vx.length;
  const N = new Float32Array(nv * 3);
  const edges = new Map<number, number>();
  for (let i = 0; i < keep.length; i += 3) {
    const a = keep[i];
    const b = keep[i + 1];
    const c = keep[i + 2];
    const ux = vx[b] - vx[a];
    const uy = vy[b] - vy[a];
    const uz = vz[b] - vz[a];
    const wx2 = vx[c] - vx[a];
    const wy2 = vy[c] - vy[a];
    const wz2 = vz[c] - vz[a];
    const nx = uy * wz2 - uz * wy2;
    const ny = uz * wx2 - ux * wz2;
    const nz = ux * wy2 - uy * wx2;
    for (const k of [a, b, c]) {
      N[k * 3] += nx;
      N[k * 3 + 1] += ny;
      N[k * 3 + 2] += nz;
    }
    for (const [s, e] of [[a, b], [b, c], [c, a]]) {
      const key = s * 1048576 + e;
      const rev = e * 1048576 + s;
      if (edges.has(rev)) edges.delete(rev);
      else edges.set(key, 1);
    }
  }
  const out = new Float32Array(nv * 2); // açık kenarın dışa yönü (yatay)
  const rim = new Uint8Array(nv);
  for (const key of edges.keys()) {
    const s = Math.floor(key / 1048576);
    const e = key % 1048576;
    const dx = vx[e] - vx[s];
    const dz = vz[e] - vz[s];
    const l = Math.hypot(dx, dz) || 1;
    // Dış yön: kenar × yukarı
    for (const k of [s, e]) {
      out[k * 2] -= dz / l;
      out[k * 2 + 1] += dx / l;
      rim[k] = 1;
    }
  }
  // Kalınlık
  const cx = (raw.meta[m + 1] + raw.meta[m + 4]) / 2;
  const cz = (raw.meta[m + 3] + raw.meta[m + 6]) / 2;
  const ext = Math.max(4, Math.hypot(raw.meta[m + 4] - raw.meta[m + 1], raw.meta[m + 6] - raw.meta[m + 3]) / 2);
  const T0 = Math.min(0.75, Math.max(0.2, 0.17 + 0.016 * Math.sqrt(area))) * (0.5 + 0.55 * depth);
  const L = Math.max(5, Math.sqrt(area) / 3.2);
  const top: number[] = [];
  const thick = new Float32Array(nv);
  for (let k = 0; k < nv; k++) {
    const l = Math.hypot(N[k * 3], N[k * 3 + 1], N[k * 3 + 2]) || 1;
    const nx = N[k * 3] / l;
    const ny = N[k * 3 + 1] / l;
    const nz = N[k * 3 + 2] / l;
    const a = noise2(vx[k] / L, vz[k] / L, seed);
    const b = noise2(vx[k] / (L * 0.36), vz[k] / (L * 0.36), seed + 3);
    const n = a * 0.65 + b * 0.35;
    // Eğim: 45°'ye kadar kalın, 60°'de biter; dik yamaçta yer yer kaymış (açık kalan yerde yüzeyin kendi karı görünür)
    const f = ss(0.38, 0.54, ny) * (0.42 + 0.58 * ss(0.56, 0.9, ny)) * ss(0.2, 0.44, n + (ny - 0.56) * 1.2);
    // Rüzgâraltı yamaç ve düz çatının rüzgâraltı yarısı kalın
    const lee = 1 + 0.6 * (nx * wx + nz * wz) + 0.3 * (((vx[k] - cx) * wx + (vz[k] - cz) * wz) / ext);
    let t = T0 * f * Math.max(0.35, lee) * (0.55 + 0.95 * n);
    let px = 0;
    let pz = 0;
    if (rim[k]) {
      t *= 0.62;
      const ol = Math.hypot(out[k * 2], out[k * 2 + 1]) || 1;
      const push = Math.min(0.16, t * 0.5);
      px = (out[k * 2] / ol) * push;
      pz = (out[k * 2 + 1] / ol) * push;
    }
    thick[k] = t;
    const e = Math.max(t, 0.015);
    top.push(vx[k] + nx * e + px, vy[k] + ny * e, vz[k] + nz * e + pz);
  }
  const o = new Piece();
  const idx: number[] = [];
  for (let i = 0; i < keep.length; i += 3) {
    if (Math.max(thick[keep[i]], thick[keep[i + 1]], thick[keep[i + 2]]) > 0.035) idx.push(keep[i], keep[i + 1], keep[i + 2]);
  }
  o.sheet(top, 1, idx);
  const P = (k: number): number[] => [top[k * 3], top[k * 3 + 1], top[k * 3 + 2]];
  const Q = (k: number): number[] => [vx[k], vy[k] - 0.04, vz[k]];
  for (const key of edges.keys()) {
    const s = Math.floor(key / 1048576);
    const e = key % 1048576;
    if (thick[s] < 0.04 && thick[e] < 0.04) continue;
    o.tri(P(s), Q(s), Q(e), 0.97);
    o.tri(P(s), Q(e), P(e), 0.97);
  }
  o.flush(raw);
}

// ------------------------------------------------------------------ duvar dibi yığını

/** Duvar sayılan yüzeyler: dibinde kar birikir. */
const WALLS = new Set<number>([1, 2, 3, 4, 5, 6, 7, 17, 18, 22, 23, 25, 26, 27, 28, 29]);

interface Body { cx: number; cz: number; hx: number; hz: number; c: number; s: number; h: number; round: boolean; arch: boolean; ring?: boolean }

const inRect = (b: Body, x: number, z: number, m: number): boolean => {
  const dx = x - b.cx;
  const dz = z - b.cz;
  if (b.round) return Math.hypot(dx, dz) < b.hx + m;
  return Math.abs(dx * b.c - dz * b.s) < b.hx + m && Math.abs(dx * b.s + dz * b.c) < b.hz + m;
};

function drifts(raw: RawParts, n0: number, cov: Covers, wx: number, wz: number, depth: number, coarse: number, opt: SnowOpt): void {
  const bodies: Body[] = [];
  const doors: number[][] = [];
  const R = raw.rects;
  for (let p = 0; p < n0; p++) {
    const s = raw.surfs[p];
    const m = p * 7;
    const r = p * 5;
    const h = raw.meta[m + 5] - raw.meta[m + 2];
    const lo = Math.min(R[r + 2], R[r + 3]);
    const hi = Math.max(R[r + 2], R[r + 3]);
    const cnt = raw.meta[m];
    // Kum torbası halkası (top çukuru, anten çevresi): dış dibi dolar
    const ring = s === SURF.sandbag && cnt >= 90 && lo > 2 && hi - lo < hi * 0.06 && h >= 0.5 && raw.meta[m + 2] < 0.2;
    if (ring || (raw.meta[m + 2] < 0.6 && h >= 2 && lo >= 1.1 && WALLS.has(s))) {
      bodies.push({ cx: R[r], cz: R[r + 1], hx: R[r + 2], hz: R[r + 3], c: Math.cos(R[r + 4]), s: Math.sin(R[r + 4]), h, round: ring || (cnt >= 90 && hi - lo < hi * 0.04), arch: cnt >= 90, ring });
    } else if (raw.meta[m + 2] < 1 && h >= 1.5 && h < 15 && lo <= 0.35 && hi >= 0.4 && hi < 13 && (s === SURF.wood || s === SURF.hangarDoor || s === SURF.metal || s === SURF.curtain || s === SURF.plain)) {
      // Kapı, vitrin, kapı panosu: uzun ekseni boyunca bir çizgi
      const alongX = R[r + 2] >= R[r + 3];
      const a = R[r + 4] + (alongX ? Math.PI / 2 : 0);
      doors.push([R[r], R[r + 1], Math.sin(a), Math.cos(a), hi]);
    }
  }
  for (const [cx, cz, hx, hz, ry, h] of opt.bodies ?? []) bodies.push({ cx, cz, hx, hz, c: Math.cos(ry), s: Math.sin(ry), h, round: false, arch: false });
  const clear = opt.clear ?? [];
  const seed = opt.seed;
  bodies.forEach((b, bi) => {
    // Çevre noktaları: yerel konum ve dışa yön
    const loop: number[][] = [];
    if (b.round) {
      const n = Math.max(10, Math.round((b.hx * 6.28) / 3.2));
      for (let i = 0; i < n; i++) {
        const a = (-i / n) * Math.PI * 2;
        loop.push([Math.cos(a) * b.hx, Math.sin(a) * b.hx, Math.cos(a), Math.sin(a)]);
      }
    } else {
      const C = [[-b.hx, -b.hz], [b.hx, -b.hz], [b.hx, b.hz], [-b.hx, b.hz]];
      const D = [[0, -1], [1, 0], [0, 1], [-1, 0]];
      for (let i = 0; i < 4; i++) {
        const [ax, az] = C[i];
        const [ex, ez] = C[(i + 1) % 4];
        const len = Math.hypot(ex - ax, ez - az);
        const step = (len > 36 ? 5.2 : 3.1) * coarse;
        const n = Math.max(len > 5 ? 2 : 1, Math.round(len / step));
        const prev = D[(i + 3) % 4];
        for (let k = 0; k < n; k++) {
          const t = k / n;
          const nx = k ? D[i][0] : (D[i][0] + prev[0]) * 0.85;
          const nz = k ? D[i][1] : (D[i][1] + prev[1]) * 0.85;
          loop.push([ax + (ex - ax) * t, az + (ez - az) * t, nx, nz]);
        }
      }
    }
    const Hb = Math.min(2.1, Math.max(0.34, 0.5 + 0.085 * (b.h - 3))) * (0.35 + 0.65 * depth);
    const v: number[] = [];
    const tone: number[] = [];
    const soft: number[] = [];
    const tall: number[] = [];
    const n = loop.length;
    let any = false;
    // Yalnız yakındaki kapı, ağız ve gövdeler (üste yüzden çok gövde var); yığın duvardan en çok ~9 m uzanır
    const reach = Math.hypot(b.hx, b.hz) + 10;
    const nearDoors = doors.filter((q) => Math.hypot(q[0] - b.cx, q[1] - b.cz) < reach + q[4] * 1.5 + 6);
    const nearGates = clear.filter((q) => Math.hypot(q[0] - b.cx, q[1] - b.cz) < reach + q[3] + q[4] + 4);
    const others = bodies.filter((q, k) => k !== bi && Math.hypot(q.cx - b.cx, q.cz - b.cz) < reach + Math.hypot(q.hx, q.hz));
    for (let i = 0; i < n; i++) {
      const [lx, lz, nx, nz] = loop[i];
      const X = b.cx + lx * b.c + lz * b.s;
      const Z = b.cz - lx * b.s + lz * b.c;
      const NX = nx * b.c + nz * b.s;
      const NZ = -nx * b.s + nz * b.c;
      const w = NX * wx + NZ * wz;
      const corner = Math.hypot(nx, nz) > 1.1;
      let h = Hb * (w > 0 ? 0.5 + 0.75 * w : 0.5 - 0.22 * w) * (0.32 + 1.35 * noise2(X / 7.5, Z / 7.5, seed + 11));
      if (corner) h *= 0.75;
      if (b.ring) h = Math.max(h, 0.4);
      const ox = X + NX * (0.9 + h * 1.3);
      const oz = Z + NZ * (0.9 + h * 1.3);
      for (const [dx, dz, ux, uz, half] of nearDoors) {
        const qx = X - dx;
        const qz = Z - dz;
        if (Math.abs(qx) > half + 4 || Math.abs(qz) > half + 4) continue;
        const along = Math.max(0, Math.abs(qx * ux + qz * uz) - half);
        const off = Math.abs(qx * uz - qz * ux);
        if (off < 2.5) h *= ss(0.4, 2.6, Math.hypot(along, off * 0.4));
      }
      for (const [gx, gz, gy, half, len] of nearGates) {
        const qx = ox - gx;
        const qz = oz - gz;
        const fw = qx * Math.sin(gy) + qz * Math.cos(gy);
        if (fw > -3 && fw < len && Math.abs(qx * Math.cos(gy) - qz * Math.sin(gy)) < half + 1) h = 0;
      }
      let hidden = false;
      for (let k = 0; k < others.length && !hidden; k++) hidden = inRect(others[k], ox, oz, -0.15);
      if (hidden) h = 0;
      else if (h > 0.1 && cov.above(ox, 0.9, oz, -1)) h *= 0.12;
      if (h < 0.1) h = 0;
      else any = true;
      tall.push(h);
      const inset = b.arch && !b.round ? Math.max(b.hx, b.hz) * (1 - Math.sqrt(Math.max(0, 1 - (h / b.h) ** 2))) + 0.12 : 0.12;
      const f = h ? 1 : 0;
      const wob = 0.75 + 0.6 * noise2(X / 3.1, Z / 3.1, seed + 23);
      const d1 = f * (0.28 + h * 0.5) * wob;
      const d2 = f * (0.75 + h * 1.55) * wob;
      v.push(X - NX * inset, h ? h + 0.05 : -0.1, Z - NZ * inset);
      v.push(X + NX * d1, h ? h * 0.62 : -0.1, Z + NZ * d1);
      v.push(X + NX * d2, -0.05, Z + NZ * d2);
      tone.push(1, 1, 0.95);
      soft.push(0, 0.3, 1);
    }
    if (!any) return;
    const idx: number[] = [];
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      if (!tall[i] && !tall[j]) continue;
      for (let r = 0; r < 2; r++) {
        const a = i * 3 + r;
        const c = j * 3 + r;
        idx.push(a, c, a + 1, a + 1, c, c + 1);
      }
    }
    const o = new Piece();
    o.sheet(v, tone, idx, soft);
    o.flush(raw);
  });
}

// ------------------------------------------------------------------ küreme seti ve küme

/** Setin kesiti [yan yer, yükseklik]: yola bakan yüz dik (bıçağın kestiği), dışa uzanan yüz yatık. Düşük kalitede sade. */
const BANK = [[-0.4, 0], [-0.22, 0.68], [0, 1], [0.24, 0.46], [0.7, 0]];
const BANK_LOW = [[-0.4, 0], [-0.12, 0.92], [0.14, 0.8], [0.66, 0]];

/**
 * Küremenin yol kenarına yığdığı set: pts boyunca (kırık çizgi), h yükseklik ve w en (m) boyunca düzensiz; uçlarda söner.
 * dirt: 0 temiz, 1 toprak ve kum karışmış. Yatık yüz çizginin sağında (−tz, tx); flip: solunda.
 */
export function snowBank(raw: RawParts, pts: [number, number][], h: number, w: number, seed: number, step = 7, dirt = 0.25, flip = false): void {
  const run: [number, number, number, number][] = []; // x, z, teğet
  let total = 0;
  const segs: number[] = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
    segs.push(l);
    total += l;
  }
  if (total < 4) return;
  const n = Math.max(2, Math.round(total / step));
  for (let k = 0; k <= n; k++) {
    let d = (total * k) / n;
    let i = 0;
    while (i < segs.length - 1 && d > segs[i]) d -= segs[i++];
    const t = Math.min(1, d / segs[i]);
    const tx = (pts[i + 1][0] - pts[i][0]) / segs[i];
    const tz = (pts[i + 1][1] - pts[i][1]) / segs[i];
    run.push([pts[i][0] + tx * segs[i] * t, pts[i][1] + tz * segs[i] * t, tx, tz]);
  }
  const v: number[] = [];
  const tone: number[] = [];
  const soft: number[] = [];
  const K = step > 14 ? BANK_LOW : BANK;
  const M = K.length;
  const sg = flip ? -1 : 1;
  run.forEach(([x, z, tx, tz], k) => {
    const d = (total * k) / n;
    const end = ss(0, Math.min(9, total * 0.3), d) * ss(0, Math.min(9, total * 0.3), total - d);
    const a = noise2(d / 23, 1.5, seed);
    const b = noise2(d / 8.5, 4.5, seed + 5);
    const hh = h * end * (0.2 + 0.95 * a + 0.75 * b);
    const ww = w * (0.45 + 0.55 * end) * (0.7 + 0.6 * a);
    K.forEach(([u, f], r) => {
      // Her sıra kendi başına oynar: sırt çizgisi ve etekler koşut gitmesin (koşut gidince boruya benziyordu)
      const q = noise2(d / 6, r * 1.7, seed + 9);
      const o = sg * (u * ww + (q - 0.5) * w * (f ? 0.34 : 0.2));
      v.push(x - tz * o, f ? hh * f * (0.72 + 0.56 * noise2(d / 7, r * 2.3 + 8, seed + 17)) + 0.02 : -0.08, z + tx * o);
      tone.push(f ? 1 - dirt * 0.25 * (0.4 + q) : 0.97 - dirt * (r ? 0.2 : 0.45) * (0.4 + q));
      soft.push(f ? (f < 0.5 ? 0.3 : 0) : r ? 1 : 0.15);
    });
  });
  const idx: number[] = [];
  for (let k = 0; k < n; k++) {
    for (let r = 0; r + 1 < M; r++) {
      const i = k * M + r;
      idx.push(i, i + 1, i + M, i + M, i + 1, i + M + 1);
    }
  }
  const o = new Piece();
  o.sheet(v, tone, idx, soft);
  o.flush(raw);
}

/** Küme: küremenin köşeye yığdığı düzensiz kar tepesi (r yarıçap, h yükseklik). */
export function snowHeap(raw: RawParts, x: number, z: number, r: number, h: number, seed: number, dirt = 0.3): void {
  const n = 9;
  const v: number[] = [];
  const tone: number[] = [];
  const soft: number[] = [];
  const rings = [[1.12, 0], [0.66, 0.42], [0.32, 0.86]];
  rings.forEach(([f, y], k) => {
    for (let i = 0; i < n; i++) {
      const a = ((i + k * 0.5) / n) * Math.PI * 2;
      const q = h2(i, k, seed);
      const rr = r * f * (0.78 + 0.44 * q);
      v.push(x + Math.cos(a) * rr, y ? h * y * (0.75 + 0.5 * h2(i, k + 7, seed)) : -0.08, z + Math.sin(a) * rr);
      tone.push((k ? 1 : 0.97) - dirt * (k ? 0.25 : 0.3) * (0.4 + q));
      soft.push(k ? (k === 1 ? 0.2 : 0) : 1);
    }
  });
  const top = v.length / 3;
  v.push(x + r * 0.08, h, z - r * 0.05);
  tone.push(1);
  const idx: number[] = [];
  for (let k = 0; k < 2; k++) {
    for (let i = 0; i < n; i++) {
      const a = k * n + i;
      const b = k * n + ((i + 1) % n);
      idx.push(a, b, a + n, a + n, b, b + n);
    }
  }
  for (let i = 0; i < n; i++) idx.push(2 * n + i, 2 * n + ((i + 1) % n), top);
  const o = new Piece();
  o.sheet(v, tone, idx, soft);
  o.flush(raw);
}

/** Yere serili düz kar parçası (çiğnenmiş alan ya da patika): çokgen (x, z), orta noktadan yelpaze. */
export function snowPatch(raw: RawParts, poly: [number, number][], y: number, surf: number = SURF.packed, tone = 1): void {
  let cx = 0;
  let cz = 0;
  for (const [x, z] of poly) {
    cx += x / poly.length;
    cz += z / poly.length;
  }
  const v = [cx, y, cz];
  for (const [x, z] of poly) v.push(x, y, z);
  const idx: number[] = [];
  for (let i = 0; i < poly.length; i++) idx.push(0, i + 1, ((i + 1) % poly.length) + 1);
  const o = new Piece();
  o.sheet(v, tone, idx);
  o.flush(raw, surf);
}

/** Patika: kırık çizgi boyunca w enli, kenarı düzensiz çiğnenmiş kar şeridi. */
export function snowPath(raw: RawParts, pts: [number, number][], w: number, y: number, seed: number): void {
  const v: number[] = [];
  let n = 0;
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, az] = pts[i];
    const [bx, bz] = pts[i + 1];
    const l = Math.hypot(bx - ax, bz - az);
    const tx = (bx - ax) / l;
    const tz = (bz - az) / l;
    const k = Math.max(1, Math.round(l / 5));
    for (let j = i ? 1 : 0; j <= k; j++) {
      const t = j / k;
      const x = ax + (bx - ax) * t;
      const z = az + (bz - az) * t;
      const l0 = (w / 2) * (0.7 + 0.6 * h2(n, 1, seed));
      const r0 = (w / 2) * (0.7 + 0.6 * h2(n, 2, seed));
      v.push(x - tz * l0, y, z + tx * l0, x + tz * r0, y, z - tx * r0);
      n++;
    }
  }
  const idx: number[] = [];
  for (let k = 0; k + 1 < n; k++) idx.push(k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 2, k * 2 + 1, k * 2 + 3);
  const o = new Piece();
  o.sheet(v, 1, idx);
  o.flush(raw, SURF.packed);
}

// ------------------------------------------------------------------

/**
 * Yapının bütün parçalarına biriken kar (b.build'den hemen önce; yalnız kış haritası açıkken çağrılır): önce üstü kapalı
 * parçalar işaretlenir, sonra çatı karı ve duvar dibi yığınları eklenir.
 */
export function addSnow(b: ArchBatch, opt: SnowOpt): void {
  const raw = b.raw;
  const n0 = raw.parts.length;
  if (!n0) return;
  const depth = depthAt(opt.y, opt.z ?? 0);
  const coarse = quality().models > 0 ? 1 : 1.6;
  // Rüzgâr yapının ekseninde
  const c = Math.cos(opt.yaw);
  const s = Math.sin(opt.yaw);
  const wx = WIND_X * c - WIND_Z * s;
  const wz = WIND_X * s + WIND_Z * c;
  const cov = new Covers(raw);
  for (let p = 0; p < n0; p++) {
    const surf = raw.surfs[p];
    // Kesirli yüzey (winterDecor.ts bare): elle işaretlenmiş süs, kar almaz
    if (surf >= SURF.leaf || surf === SURF.curtain || surf % 1) continue;
    const m = p * 7;
    const x0 = raw.meta[m + 1];
    const y1 = raw.meta[m + 5];
    const z0 = raw.meta[m + 3];
    const w = raw.meta[m + 4] - x0;
    const d = raw.meta[m + 6] - z0;
    if (w * d < 0.4) continue;
    // Barınak: üstünde en az 0,5 m boşlukla örtü (beş noktadan dördü)
    let k = 0;
    for (const [u, v] of [[0.5, 0.5], [0.2, 0.2], [0.8, 0.2], [0.2, 0.8], [0.8, 0.8]]) if (cov.above(x0 + w * u, y1 + 0.5, z0 + d * v, p)) k++;
    if (k >= 4) {
      const a = raw.parts[p].getAttribute('surf') as THREE.BufferAttribute;
      (a.array as Float32Array).fill(surf + 0.25);
      continue;
    }
    if (y1 > 1.7 && !NO_CAP.has(surf) && Math.min(raw.rects[p * 5 + 2], raw.rects[p * 5 + 3]) > 0.5) capPart(raw, p, cov, wx, wz, depth, coarse, opt.seed + p * 0.37);
  }
  drifts(raw, n0, cov, wx, wz, depth, coarse, opt);
}
