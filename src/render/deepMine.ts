// Derin maden ocağı (2027-01-02, kullanıcı isteği: "2. nesil uçakların olduğu dönemden gibi"). 1960'ların derin kömür ocağı; eski
// ocağın (cityModels.ts mine: 1930'ların kafes kulesi, tuğla bacası) yanında ilk bakışta ayrılır:
// - iki betonarme kuyu kulesi, tepelerinde taşan camlı vinç dairesi (Parkside ve Seafield ocakları: 1957–66, 60 m'lik iki kule);
// - kömür hazırlama tesisi: tuğla gövdede açık ve koyu levhaların sıralandığı kuşaklar, önünde huni biçimli beton çöktürücü
//   (Killoch, İskoçya; fotoğraftan), açık renk kapalı bant galerileri;
// - raylı yükleme bunkeri, hazneli vagonlar ve dizel manevra lokomotifi, damperli ocak kamyonları, dönemin otomobilleri;
// - düz çatılı büro ve duş binası, fan dairesi, trafo sahası, çelik tahkimat kemerleri istifi.
// Yerel eksen cityModels.ts'teki gibi: x enine, z boyuna, ön +z; taban y = 0. Parçalar yapının tek ağında, doku dosyası yok.

import * as THREE from 'three';
import { BOX, CYL, DISC } from './props';
import { SURF, type ArchBatch, type Surf } from './arch';
import { LAMP, type LampSet } from './lamps';
import type { BodyInfo } from './construction';
import { beam, cityParts, heap } from './cityModels';

type Rng = () => number;
type P3 = readonly [number, number, number];
const pick = <T>(rng: Rng, a: readonly T[]): T => a[Math.floor(rng() * a.length)];
const A = (b: ArchBatch, geo: THREE.BufferGeometry, sx: number, sy: number, sz: number, x: number, y: number, z: number, ry: number, color: number, surf: Surf): void =>
  b.add(geo, sx, sy, sz, x, y, z, ry, color, surf);

/** Arsanın üstü (cityModels.ts pad). */
const TOP = 0.15;
const M = SURF.metal;
const CONC = 0xb6b2a7;
const CONC2 = 0xc6c2b7;
const CONC3 = 0x8f8b82;
const GLASS = 0x3c4c58;
const STEEL = 0x4b545a;
const DARK = 0x26282a;
const ROOF = 0x44474b;
const COAL = 0x2c2b2d;
const PALE = 0xd3d3cb;
const GREY = 0x868c8b;
const YELLOW = 0xc79a2e;

/** Kuleler: yer, gövdenin eni, boyu ve yüksekliği. Direk tepesi (engel ışığı) yükseklik + HEAD. */
const TOWERS = [
  { x: -26, z: -28, w: 9, d: 11.5, h: 40, glass: 4.6 },
  { x: -58, z: -28, w: 8, d: 10, h: 33, glass: 3.6 },
] as const;
const HEAD = 17.5;
const STACK = { x: 4.6, z: -53, h: 37 };
/** Saha ışık direkleri ve ışığın yere düştüğü yer. */
const MASTS: readonly (readonly [number, number, number, number])[] = [
  [-28.5, 41, -24, 36], [-28.5, 4, -24, 4], [-46, -6.4, -46, -12], [-9, -6.4, -9, -12], [22.5, 33, 27, 36], [24.5, -10, 32, -10], [76, 22, 70, 24], [46, 58, 46, 53], [-75.5, 41, -66, 48],
];
const MAST_H = 10.5;

// ------------------------------------------------------------------ biçimler

/** Kesik piramit: altta w0×d0, üstte w1×d1; taban y = 0 (huni ağzı, taşan saçak, otomobil kabini). */
function frustum(w0: number, d0: number, w1: number, d1: number, h: number): THREE.BufferGeometry {
  const ring = (w: number, d: number, y: number): number[][] => [[-w / 2, y, -d / 2], [w / 2, y, -d / 2], [w / 2, y, d / 2], [-w / 2, y, d / 2]];
  const B = ring(w0, d0, 0);
  const T = ring(w1, d1, h);
  const p: number[] = [];
  for (let i = 0; i < 4; i++) {
    const j = (i + 1) % 4;
    p.push(...B[i], ...T[i], ...T[j], ...B[i], ...T[j], ...B[j]);
  }
  p.push(...T[0], ...T[3], ...T[2], ...T[0], ...T[2], ...T[1], ...B[0], ...B[1], ...B[2], ...B[0], ...B[2], ...B[3]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return g;
}

/** Cephe levhaları: w×h'lik kuşakta yan yana levhaların her ikincisi (levha başına iki üçgen); ry yönüne bakar, duvarın 10 cm önünde durur. */
function strips(b: ArchBatch, w: number, h: number, step: number, x: number, y: number, z: number, ry: number, col: number): void {
  const n = Math.max(1, Math.round(w / step) | 1);
  const s = w / n;
  const p: number[] = [];
  for (let i = 0; i < n; i += 2) {
    const a = -w / 2 + i * s;
    p.push(a, 0, 0, a + s, 0, 0, a + s, h, 0, a, 0, 0, a + s, h, 0, a, h, 0);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  b.push(g, col, SURF.corrugated, ry, x, y, z);
}

/** Cam kuşağı: duvar yüzünde yatay şerit; ry yönüne bakan duvarın düzleminde (x, z). */
const glass = (b: ArchBatch, w: number, h: number, x: number, y: number, z: number, ry = 0): void => A(b, BOX, w, h, 0.2, x, y, z, ry, GLASS, SURF.curtain);

/** Aracın yerel (lx, lz) noktası. */
function spot(x: number, z: number, ry: number): (lx: number, lz: number) => [number, number] {
  const c = Math.cos(ry);
  const s = Math.sin(ry);
  return (lx, lz) => [x + lx * c + lz * s, z - lx * s + lz * c];
}

/** Aracın parçaları: kutu, kesik piramit ve teker, aracın kendi ekseninde (burun +z); gövde düz boya (SURF.metal'in aşınması üst yüzde alaca durur). */
function rig(b: ArchBatch, x: number, z: number, ry: number) {
  const at = spot(x, z, ry);
  return {
    box(sx: number, sy: number, sz: number, lx: number, y: number, lz: number, col: number, surf: Surf = SURF.plain): void {
      const [px, pz] = at(lx, lz);
      A(b, BOX, sx, sy, sz, px, y, pz, ry, col, surf);
    },
    cone(w0: number, d0: number, w1: number, d1: number, h: number, lx: number, y: number, lz: number, col: number, surf: Surf = SURF.plain): void {
      const [px, pz] = at(lx, lz);
      b.push(frustum(w0, d0, w1, d1, h), col, surf, ry, px, y, pz);
    },
    /** Teker çiftleri; half 0: otomobilin altından geçen tek silindir (iki yanı görünür, yarı üçgen). */
    wheels(r: number, w: number, half: number, zs: readonly number[]): void {
      for (const lz of zs) {
        for (const s of half ? [-1, 1] : [0]) {
          const [px, pz] = at(s * half, lz);
          b.push(new THREE.CylinderGeometry(r, r, w, half ? 10 : 8).rotateZ(Math.PI / 2), 0x1a1b1c, SURF.plain, ry, px, TOP + r, pz);
        }
      }
    },
  };
}

// ------------------------------------------------------------------ parçalar

/**
 * Betonarme kuyu kulesi: nervürlü gövde, önünde camlı merdiven şeridi; tepede gövdeden taşan vinç dairesi (beton döşeme, renkli
 * parapet, çepeçevre cam, açık renk levha kuşağı), çatıda asansör makine dairesi ve engel ışığı direği.
 */
function windingTower(b: ArchBatch, t: (typeof TOWERS)[number], accent: number): void {
  const { x, z, w, d, h } = t;
  A(b, BOX, w, h, d, x, 0, z, 0, CONC, SURF.concrete);
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) A(b, BOX, 1.5, h, 1.5, x + sx * (w / 2 - 0.4), 0, z + sz * (d / 2 - 0.4), 0, CONC2, SURF.concrete);
    // Yan yüzde iki ince nervür
    for (const k of [-1, 1]) A(b, BOX, 0.6, h, 0.9, x + sx * (w / 2), 0, z + k * (d / 6), 0, CONC2, SURF.concrete);
  }
  // Merdiven şeridi (ön) ve arka yüzde küçük pencereler
  A(b, BOX, 1.8, h - 14, 0.3, x, 11, z + d / 2, 0, GLASS, SURF.curtain);
  for (let y = 14; y < h - 5; y += 6) A(b, BOX, 1.3, 1.6, 0.2, x, y, z - d / 2, 0, GLASS, SURF.curtain);
  // Taşan saçak ve vinç dairesi
  const W = w + 4.2;
  const D = d + 4.4;
  b.push(frustum(w + 0.5, d + 0.5, W - 0.4, D - 0.4, 2.4), CONC2, SURF.concrete, 0, x, h - 2.4, z);
  let y = h;
  const layer = (hh: number, inset: number, col: number, surf: Surf): void => {
    A(b, BOX, W - 2 * inset, hh, D - 2 * inset, x, y, z, 0, col, surf);
    y += hh;
  };
  layer(0.9, 0, CONC2, SURF.concrete);
  layer(1.5, 0.3, accent, SURF.corrugated);
  layer(t.glass, 0.5, GLASS, SURF.curtain);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) A(b, BOX, 0.7, t.glass, 0.7, x + sx * (W / 2 - 0.6), y - t.glass, z + sz * (D / 2 - 0.6), 0, CONC2, SURF.concrete);
  layer(2.2, 0.3, PALE, SURF.corrugated);
  layer(0.9, 0, CONC2, SURF.concrete);
  // Çatı: makine dairesi, havalandırma, direk
  A(b, BOX, W * 0.5, 2.7, D * 0.36, x, y, z - D * 0.16, 0, accent, SURF.corrugated);
  A(b, BOX, W * 0.5 + 0.5, 0.25, D * 0.36 + 0.5, x, y + 2.7, z - D * 0.16, 0, ROOF, SURF.felt);
  A(b, BOX, 1.6, 1.1, 1.6, x - W * 0.27, y, z + D * 0.27, 0, GREY, M);
  A(b, BOX, 1.6, 1.1, 1.6, x + W * 0.27, y, z + D * 0.27, 0, GREY, M);
  A(b, BOX, 0.16, h + HEAD - y - 2.7, 0.16, x, y + 2.7, z - D * 0.16, 0, 0xb0453a, M);
}

/** Kapalı bant galerisi: iki uç arasında açık renk sac kutu, koyu çatı kapağı, iki yanda pencere şeridi; ts: beton ayakların yeri (0–1). */
function gallery(b: ArchBatch, p: P3, q: P3, w: number, h: number, ts: readonly number[]): void {
  b.push(beam(...p, ...q, w, h), PALE, SURF.corrugated);
  b.push(beam(p[0], p[1] + h / 2 + 0.08, p[2], q[0], q[1] + h / 2 + 0.08, q[2], w + 0.5, 0.26), ROOF, SURF.plain);
  b.push(beam(p[0], p[1] + h * 0.12, p[2], q[0], q[1] + h * 0.12, q[2], w + 0.14, 0.7), GLASS, SURF.plain);
  const len = Math.hypot(q[0] - p[0], q[2] - p[2]);
  const nx = -(q[2] - p[2]) / len;
  const nz = (q[0] - p[0]) / len;
  for (const t of ts) {
    const x = p[0] + (q[0] - p[0]) * t;
    const z = p[2] + (q[2] - p[2]) * t;
    const y = p[1] + (q[1] - p[1]) * t - h / 2;
    for (const s of [-1, 1]) b.push(beam(x + nx * s * 3.3, 0, z + nz * s * 3.3, x + nx * s * 1.2, y, z + nz * s * 1.2, 0.8), CONC, SURF.concrete);
    for (const k of [0.45, 0.97]) {
      const r = 3.3 - 2.1 * k;
      b.push(beam(x - nx * r, y * k, z - nz * r, x + nx * r, y * k, z + nz * r, 0.6), CONC, SURF.concrete);
    }
  }
}

/** Hazırlama tesisinin bir bloğu: tuğla gövde, ortada ve tepede açık-koyu levha kuşağı, altlarında pencere şeridi, taşan düz çatı. */
function plantBlock(b: ArchBatch, x: number, z: number, w: number, d: number, h: number, brick: number, sides: readonly number[]): void {
  A(b, BOX, w, 8.4, d, x, 0, z, 0, brick, SURF.brickWin);
  A(b, BOX, w, h - 8.4, d, x, 8.4, z, 0, brick, SURF.brick);
  const band = (y: number, hh: number): void => {
    A(b, BOX, w + 0.3, hh, d + 0.3, x, y, z, 0, PALE, SURF.corrugated);
    for (const s of [-1, 1]) strips(b, w + 0.3, hh, 1.9, x, y, z + s * (d / 2 + 0.25), s > 0 ? 0 : Math.PI, GREY);
    for (const s of sides) strips(b, d + 0.3, hh, 1.9, x + s * (w / 2 + 0.25), y, z, (s * Math.PI) / 2, GREY);
  };
  band(h - 4.4, 4.4);
  if (h > 16) {
    band(9.2, 2.6);
    for (const s of [-1, 1]) glass(b, w - 3, 1.5, x, h - 7.4, z + s * (d / 2 + 0.06));
  }
  A(b, BOX, w + 1.1, 0.4, d + 1.1, x, h, z, 0, ROOF, SURF.felt);
}

/** Huni biçimli beton çöktürücü: dar ayak, açılan gövde ve kaburgalar, su yüzeyi, üstünde köprü ve karıştırıcı. */
function thickener(b: ArchBatch, x: number, z: number): void {
  b.push(new THREE.CylinderGeometry(4.3, 4.7, 3.4, 20).translate(0, 1.7, 0), CONC3, SURF.concrete, 0, x, 0, z);
  b.push(new THREE.CylinderGeometry(8.6, 4.3, 7.4, 20, 1, true).translate(0, 3.7, 0), CONC, SURF.concrete, 0, x, 3.4, z);
  b.push(new THREE.CylinderGeometry(8.95, 8.95, 1.2, 20).translate(0, 0.6, 0), CONC2, SURF.concrete, 0, x, 10.8, z);
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2;
    const c = Math.cos(a);
    const s = Math.sin(a);
    b.push(beam(x + c * 4.5, 3.2, z + s * 4.5, x + c * 8.8, 10.9, z + s * 8.8, 0.55), CONC2, SURF.concrete);
  }
  A(b, DISC, 8.2, 0.06, 8.2, x, 12, z, 0, 0x4f5f5a, SURF.water);
  A(b, BOX, 18.6, 0.35, 1.7, x, 12.5, z, 0, STEEL, M);
  for (const s of [-1, 1]) A(b, BOX, 18.6, 0.08, 0.08, x, 13.7, z + s * 0.8, 0, YELLOW, M);
  for (let i = -4; i <= 4; i += 2) for (const s of [-1, 1]) A(b, BOX, 0.08, 0.9, 0.08, x + i * 2.2, 12.85, z + s * 0.8, 0, YELLOW, M);
  A(b, CYL, 0.95, 1.5, 0.95, x, 12.85, z, 0, 0x5f7f86, M);
}

/** Hazneli kömür vagonu: şasi, iki boji, altı daralan gövde, kömür. */
function hopper(b: ArchBatch, x: number, z: number, full: boolean, col: number): void {
  A(b, BOX, 2.3, 0.35, 9, x, 1.0, z, 0, DARK, M);
  for (const s of [-1, 1]) {
    A(b, BOX, 2.0, 0.75, 2.3, x, 0.42, z + s * 3.1, 0, DARK, M);
    A(b, BOX, 1.9, 0.5, 0.35, x, 0.85, z + s * 4.65, 0, STEEL, M);
  }
  b.push(frustum(2.2, 5.2, 2.9, 8.5, 1.5), col, M, 0, x, 1.35, z);
  A(b, BOX, 2.9, 1.2, 8.5, x, 2.85, z, 0, col, M);
  for (const k of [-1, 1]) A(b, BOX, 3.05, 1.2, 0.2, x, 2.85, z + k * 1.5, 0, col, M);
  A(b, BOX, 2.6, full ? 0.22 : 0.05, 8.2, x, 4.05, z, 0, full ? COAL : DARK, full ? SURF.earth : SURF.plain);
}

/** Dizel manevra lokomotifi: uzun kaput, arkada camlı kabin, sarı-siyah tamponlar. */
function shunter(b: ArchBatch, x: number, z: number, col: number): void {
  A(b, BOX, 2.5, 0.6, 8.2, x, 1.0, z, 0, DARK, M);
  A(b, BOX, 2.1, 0.6, 6.2, x, 0.42, z, 0, DARK, M);
  for (const s of [-1, 1]) A(b, BOX, 2.55, 0.62, 0.25, x, 0.99, z + s * 4.1, 0, YELLOW, M);
  A(b, BOX, 1.7, 1.7, 4.6, x, 1.6, z + 1.6, 0, col, SURF.plain);
  A(b, BOX, 1.2, 1.1, 0.1, x, 1.9, z + 3.92, 0, 0x5a6264, M);
  A(b, BOX, 2.5, 1.3, 2.5, x, 1.6, z - 2.2, 0, col, SURF.plain);
  A(b, BOX, 2.4, 0.9, 2.4, x, 2.9, z - 2.2, 0, GLASS, SURF.plain);
  A(b, BOX, 2.7, 0.2, 2.8, x, 3.8, z - 2.2, 0, 0xd8d4c6, SURF.plain);
  A(b, BOX, 0.35, 0.7, 0.35, x, 3.3, z + 1.2, 0, DARK, M);
  A(b, BOX, 2.52, 0.18, 8.0, x, 1.7, z, 0, 0xd8d4c6, SURF.plain);
}

/** Altmışların otomobili: üç hacimli alçak gövde, geniş cam. */
function car60(b: ArchBatch, x: number, z: number, ry: number, col: number): void {
  const r = rig(b, x, z, ry);
  r.wheels(0.31, 1.64, 0, [1.28, -1.22]);
  r.box(1.66, 0.34, 4.15, 0, TOP + 0.24, 0, col);
  r.cone(1.66, 4.15, 1.52, 3.95, 0.3, 0, TOP + 0.58, 0, col);
  r.cone(1.44, 2.25, 1.16, 1.4, 0.46, 0, TOP + 0.88, -0.2, GLASS);
  r.box(1.2, 0.06, 1.44, 0, TOP + 1.33, -0.2, col);
  r.box(1.7, 0.12, 4.3, 0, TOP + 0.3, 0, 0xb9bcbd);
  r.box(1.3, 0.16, 0.06, 0, TOP + 0.5, 2.07, 0xd9d6c4);
}

/** İşçi otobüsü: yuvarlak köşeli düz burunlu, iki renkli. */
function bus(b: ArchBatch, x: number, z: number, ry: number, col: number): void {
  const r = rig(b, x, z, ry);
  r.wheels(0.48, 0.3, 1.02, [3.0, -2.7]);
  r.box(2.4, 1.05, 9.4, 0, TOP + 0.4, 0, col);
  r.box(2.34, 0.85, 9.2, 0, TOP + 1.45, 0, GLASS);
  for (let i = -3; i <= 3; i++) r.box(2.42, 0.85, 0.14, 0, TOP + 1.45, i * 1.3, 0xddd8c8);
  r.cone(2.42, 9.4, 2.1, 8.9, 0.4, 0, TOP + 2.3, 0, 0xddd8c8);
  r.box(2.0, 0.14, 0.1, 0, TOP + 0.55, 4.72, 0xb9bcbd);
}

/** Damperli ocak kamyonu: kaput, yarım kabin, kabinin üstüne uzanan eğik kasa, iri tekerler. */
function dumper(b: ArchBatch, x: number, z: number, ry: number, full: boolean): void {
  const r = rig(b, x, z, ry);
  r.wheels(0.95, 0.75, 1.25, [2.5]);
  r.wheels(0.95, 1.1, 1.1, [-1.7]);
  r.box(1.5, 0.7, 7.2, 0, TOP + 0.9, 0.2, DARK);
  r.box(2.0, 1.25, 2.2, 0.35, TOP + 1.5, 3.1, YELLOW);
  r.box(1.5, 0.8, 0.12, 0.35, TOP + 1.7, 4.22, DARK);
  r.box(1.2, 1.9, 1.5, -0.95, TOP + 1.5, 2.6, YELLOW);
  r.box(1.24, 0.75, 1.3, -0.95, TOP + 2.5, 2.65, GLASS);
  r.cone(2.5, 3.6, 3.3, 5.0, 1.6, 0, TOP + 1.9, -1.5, YELLOW);
  r.box(3.2, 0.2, 2.2, 0, TOP + 3.5, 2.0, YELLOW);
  if (full) r.cone(2.9, 4.4, 1.6, 2.4, 0.7, 0, TOP + 3.45, -1.5, COAL, SURF.earth);
  else r.box(3.0, 0.05, 4.7, 0, TOP + 3.48, -1.5, DARK);
}

/** Paletli dozer: bıçak, paletler, kaput, tenteli kabin. */
function dozer(b: ArchBatch, x: number, y: number, z: number, ry: number): void {
  const r = rig(b, x, z, ry);
  for (const s of [-1, 1]) r.cone(0.55, 3.4, 0.55, 2.5, 0.95, s * 0.95, y, 0, DARK);
  r.box(1.3, 0.9, 2.0, 0, y + 0.7, 0.7, YELLOW);
  r.box(1.4, 0.7, 1.3, 0, y + 0.7, -0.85, YELLOW);
  r.box(1.3, 0.9, 1.2, 0, y + 1.4, -0.8, GLASS);
  r.box(1.6, 0.12, 1.6, 0, y + 2.3, -0.8, YELLOW);
  r.box(3.3, 1.1, 0.2, 0, y + 0.05, 2.5, 0xb08a2c);
  for (const s of [-1, 1]) r.box(0.16, 0.2, 2.2, s * 1.1, y + 0.4, 1.5, DARK);
}

/** Çelik tahkimat kemerleri (ahşap direğin yerini alan): yere yatık, üst üste istif; h istifin boyu. */
function arches(b: ArchBatch, x: number, z: number, ry: number, h: number): void {
  const n = 6;
  const p: number[] = [];
  const q = (a: number[], c: number[], e: number[], f: number[]): void => void p.push(...a, ...c, ...e, ...a, ...e, ...f);
  const at = (i: number, r: number, y: number): number[] => [Math.cos((i / n) * Math.PI) * r, y, Math.sin((i / n) * Math.PI) * r * 1.15];
  for (let i = 0; i < n; i++) {
    q(at(i, 2.15, 0), at(i, 2.15, h), at(i + 1, 2.15, h), at(i + 1, 2.15, 0));
    q(at(i, 1.9, h), at(i, 1.9, 0), at(i + 1, 1.9, 0), at(i + 1, 1.9, h));
    q(at(i, 2.15, h), at(i, 1.9, h), at(i + 1, 1.9, h), at(i + 1, 2.15, h));
  }
  q(at(0, 1.9, 0), at(0, 1.9, h), at(0, 2.15, h), at(0, 2.15, 0));
  q(at(n, 2.15, 0), at(n, 2.15, h), at(n, 1.9, h), at(n, 1.9, 0));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  b.push(g, 0x5d4a3f, M, ry, x, TOP, z);
}

/** Güç trafosu: tank, iki yanda radyatör dilimleri, yağ deposu, üç porselen geçit izolatörü. */
function transformer(b: ArchBatch, x: number, z: number): void {
  A(b, BOX, 4.2, 0.5, 5, x, 0, z, 0, CONC3, SURF.concrete);
  A(b, BOX, 2.2, 2.6, 3.4, x, 0.5, z, 0, 0x76817f, M);
  for (const s of [-1, 1]) A(b, BOX, 0.7, 2.1, 2.8, x + s * 1.5, 0.7, z, 0, 0x67716f, SURF.corrugated);
  b.push(new THREE.CylinderGeometry(0.4, 0.4, 2.6, 8).rotateX(Math.PI / 2), 0x76817f, M, 0, x + 0.6, 3.7, z);
  for (const k of [-1, 0, 1]) A(b, BOX, 0.24, 1.3, 0.24, x - 0.5, 3.1, z + k, 0, 0x6a3a2c, M);
}

// ------------------------------------------------------------------ yerleşim

export function deepMine(b: ArchBatch, rng: Rng): void {
  const { pad, flat, tree, door, roofClutter } = cityParts;
  const brick = pick(rng, [0x8a4c3a, 0x95543f, 0x7e4739]);
  // Dönemin renkli levhaları: soluk turkuaz, aşı sarısı, adaçayı yeşili
  const accent = pick(rng, [0x6d979f, 0xb58f45, 0x7d9371]);
  pad(b, 159, 123, 0x77726a, SURF.earth);

  // ---- Yollar ve sahalar
  flat(b, 7.5, 76, -22, 23, 0x4b4c4e, SURF.asphalt, 0, 0.1);
  flat(b, 82, 11, -33, -11.5, 0x9c988f, SURF.runway, 0, 0.12);
  flat(b, 104, 7, 26, 53.5, 0x4b4c4e, SURF.asphalt, 0, 0.1);
  flat(b, 7, 68, 30, 16, 0x4b4c4e, SURF.asphalt, 0, 0.11);
  flat(b, 42, 7, 54, -13.5, 0x4b4c4e, SURF.asphalt, 0, 0.1);
  flat(b, 46, 34, 53, 33, 0x4d4a47, SURF.earth, 0, 0.09);

  // ---- Kuyu ağzı binası ve iki kule
  const hx = -43;
  const hz = -28;
  A(b, BOX, 58.8, 0.7, 21.8, hx, 0, hz, 0, CONC3, SURF.concrete);
  A(b, BOX, 58, 5.6, 21, hx, 0, hz, 0, brick, SURF.brick);
  A(b, BOX, 57.6, 1.9, 20.6, hx, 5.6, hz, 0, GLASS, SURF.curtain);
  A(b, BOX, 58.2, 2.2, 21.2, hx, 7.5, hz, 0, PALE, SURF.corrugated);
  for (const s of [-1, 1]) strips(b, 58, 2.2, 2.3, hx, 7.5, hz + s * 10.7, s > 0 ? 0 : Math.PI, GREY);
  for (const s of [-1, 1]) strips(b, 21, 2.2, 2.3, hx + s * 29.2, 7.5, hz, (s * Math.PI) / 2, GREY);
  A(b, BOX, 59, 0.35, 22, hx, 9.7, hz, 0, ROOF, SURF.felt);
  for (let i = 0; i <= 9; i++) for (const s of [-1, 1]) A(b, BOX, 0.55, 7.5, 0.5, hx - 28.7 + i * 6.38, 0, hz + s * 10.6, 0, CONC2, SURF.concrete);
  for (const x of [-65.3, -46.2, -33.4]) A(b, BOX, 4.4, 4.6, 0.3, x, 0, hz + 10.55, 0, accent, SURF.hangarDoor);
  A(b, BOX, 3.6, 4.2, 0.3, -20.7, 0, hz + 10.55, 0, accent, SURF.hangarDoor);
  for (const x of [-42, -69]) {
    A(b, BOX, x < -60 ? 3.4 : 15, 1.1, 5, x, 10.05, hz, 0, GLASS, SURF.curtain);
    A(b, BOX, x < -60 ? 3.8 : 15.6, 0.2, 5.6, x, 11.15, hz, 0, CONC2, SURF.felt);
  }
  roofClutter(b, rng, -42, 10.05, hz + 6.5, 16, 5);
  for (const t of TOWERS) windingTower(b, t, accent);

  // Birinci kulenin yanında skip boşaltma bunkeri; bant galerisi buradan çıkar
  A(b, BOX, 6, 11, 9.4, -18.8, 12.4, hz, 0, CONC, SURF.concrete);
  A(b, BOX, 6.3, 2.0, 9.7, -18.8, 21.6, hz, 0, accent, SURF.corrugated);
  A(b, BOX, 6.8, 0.3, 10.2, -18.8, 23.6, hz, 0, ROOF, SURF.felt);
  b.push(frustum(3.2, 5.6, 6, 9.4, 2.8), CONC2, SURF.concrete, 0, -18.8, 9.7, hz);
  gallery(b, [-16, 16.4, hz], [26.2, 28.2, -32], 3.5, 3.1, [0.36, 0.9]);

  // ---- Kömür hazırlama tesisi: yüksek baş blok, ana blok, alçak ek
  const pz = -32;
  plantBlock(b, 33, pz, 14, 26, 34, brick, [-1, 1]);
  plantBlock(b, 53, pz, 26, 26, 23.5, brick, [1]);
  plantBlock(b, 72, pz + 2, 12, 19, 13.5, brick, [1]);
  A(b, BOX, 15, 1.7, 7, 54, 23.9, pz - 2, 0, PALE, SURF.corrugated);
  A(b, BOX, 15.8, 0.3, 7.8, 54, 25.6, pz - 2, 0, ROOF, SURF.felt);
  A(b, BOX, 6.5, 2.4, 8, 32, 34.4, pz + 3, 0, accent, SURF.corrugated);
  A(b, BOX, 7, 0.25, 8.5, 32, 36.8, pz + 3, 0, ROOF, SURF.felt);
  roofClutter(b, rng, 53, 23.9, pz + 8, 20, 5);
  // Toz siklonları ve boruları (ek bloğun çatısında)
  for (let i = 0; i < 3; i++) {
    const x = 68.8 + i * 3.2;
    b.push(new THREE.CylinderGeometry(1.2, 1.2, 2.6, 10), 0x9aa2a0, M, 0, x, 18, pz + 1);
    b.push(new THREE.CylinderGeometry(1.2, 0.3, 2.4, 10), 0x9aa2a0, M, 0, x, 15.5, pz + 1);
    A(b, BOX, 0.8, 0.8, 0.8, x, 19.3, pz + 1, 0, 0x8a9290, M);
  }
  b.push(beam(66, 19.9, pz + 1, 76, 19.9, pz + 1, 0.7), 0x8a9290, M);
  // Kapılar, yükleme sundurması
  for (const x of [44, 57]) A(b, BOX, 5, 5.4, 0.3, x, 0, pz + 13.05, 0, accent, SURF.hangarDoor);
  A(b, BOX, 9, 0.3, 3.4, 50.5, 6.2, pz + 14.6, 0, CONC2, SURF.concrete);
  // Baş bloğun önünde boydan boya camlı merdiven evi
  A(b, BOX, 4.4, 27, 2.2, 30.4, 0, pz + 14, 0, CONC2, SURF.concrete);
  A(b, BOX, 2.8, 23.5, 0.2, 30.4, 2.9, pz + 15.1, 0, GLASS, SURF.curtain);
  A(b, BOX, 4.9, 0.35, 2.7, 30.4, 27, pz + 14, 0, ROOF, SURF.felt);
  A(b, BOX, 1.4, 2.3, 0.2, 30.4, TOP, pz + 15.12, 0, accent, M);

  thickener(b, 66, 4);
  b.push(beam(61, 13.2, pz + 12, 63.5, 13.2, 3, 0.5), 0x6f7a79, M);
  A(b, BOX, 0.4, 13.1, 0.4, 62.2, 0, -8.6, 0, STEEL, M);

  // ---- Raylı yükleme bunkeri ve ikinci galeri
  const rx = [12, 17];
  const bz = 14;
  A(b, BOX, 10.6, 0.34, 122.6, 14.5, 0, 0, 0, 0x6b665e, SURF.earth);
  const ties: number[] = [];
  for (let z = -60; z <= 60; z += 2) {
    for (const x of rx) ties.push(x - 1.25, 0.37, z - 0.14, x - 1.25, 0.37, z + 0.14, x + 1.25, 0.37, z + 0.14, x - 1.25, 0.37, z - 0.14, x + 1.25, 0.37, z + 0.14, x + 1.25, 0.37, z - 0.14);
  }
  const tg = new THREE.BufferGeometry();
  tg.setAttribute('position', new THREE.Float32BufferAttribute(ties, 3));
  tg.computeVertexNormals();
  b.push(tg, 0x4b3e33, SURF.wood);
  for (const x of rx) for (const s of [-1, 1]) A(b, BOX, 0.14, 0.52, 122.4, x + s * 0.74, 0, 0, 0, 0x5a5552, M);
  for (const x of rx) {
    A(b, BOX, 2.3, 0.5, 0.4, x, 1.0, -59.6, 0, 0xb0453a, M);
    for (const s of [-1, 1]) A(b, BOX, 0.3, 1.5, 0.7, x + s * 0.74, 0, -60, 0, STEEL, M);
  }
  // Yolun hemzemin geçidi
  A(b, BOX, 10.4, 0.5, 6.4, 14.5, 0, 53.5, 0, 0x6a5a48, SURF.wood);
  for (const z of [bz - 5.6, bz, bz + 5.6]) for (const x of [8.9, 14.5, 20.1]) A(b, BOX, 1.0, 9.6, 1.0, x, 0, z, 0, CONC, SURF.concrete);
  A(b, BOX, 12.6, 8.4, 13, 14.5, 9.4, bz, 0, CONC, SURF.concrete);
  for (const s of [-1, 1]) {
    for (let i = 0; i < 4; i++) A(b, BOX, 0.45, 8.4, 0.7, 14.5 + s * 6.3, 9.4, bz - 5.4 + i * 3.6, 0, CONC2, SURF.concrete);
    for (const x of rx) b.push(frustum(1.5, 1.7, 5.4, 5.8, 3.2), CONC3, SURF.concrete, 0, x, 6.2, bz + s * 3.1);
  }
  A(b, BOX, 12.9, 3.5, 7.4, 14.5, 17.8, bz, 0, PALE, SURF.corrugated);
  for (const s of [-1, 1]) strips(b, 12.9, 3.5, 1.9, 14.5, 17.8, bz + s * 3.8, s > 0 ? 0 : Math.PI, GREY);
  A(b, BOX, 13.6, 0.35, 8.1, 14.5, 21.3, bz, 0, ROOF, SURF.felt);
  // Kumanda kabini (raya bakar)
  A(b, BOX, 3, 1.1, 3.6, 21.9, 6.0, bz + 4.6, 0, accent, SURF.corrugated);
  A(b, BOX, 2.9, 1.3, 3.5, 21.9, 7.1, bz + 4.6, 0, GLASS, SURF.curtain);
  A(b, BOX, 3.4, 0.25, 4, 21.9, 8.4, bz + 4.6, 0, ROOF, SURF.felt);
  A(b, BOX, 0.5, 6, 0.5, 22.6, 0, bz + 4.6, 0, STEEL, M);
  gallery(b, [43.8, 14.9, pz + 8.4], [20.8, 19.6, bz], 3.1, 2.8, [0.56]);

  // ---- Trenler: yüklenen katar (önünde dizel lokomotif), boş vagonlar
  const wag = pick(rng, [0x7f8788, 0x6f6257, 0x7a5a48]);
  for (let i = 0; i < 5; i++) hopper(b, rx[0], 32.6 - i * 9.5, i < 2, wag);
  shunter(b, rx[0], 42.1, pick(rng, [0x4f7057, 0x3f6078, 0xa85a38]));
  for (let i = 0; i < 2; i++) hopper(b, rx[1], -30 - i * 9.5, false, wag);

  // ---- Kömür stoku: yığınlar, döküm bandı, dozer, ocak kamyonları
  heap(b, rng, 50, 32, 15, 10, COAL);
  heap(b, rng, 63, 38, 10.5, 6.8, COAL);
  heap(b, rng, 41, 40, 8, 4.6, 0x35332f);
  heap(b, rng, 65, 23, 6, 3.4, 0x3a3733);
  A(b, BOX, 4.4, 5.6, 4.4, 36.6, 0, 20.4, 0, PALE, SURF.corrugated);
  A(b, BOX, 5, 0.25, 5, 36.6, 5.6, 20.4, 0, ROOF, SURF.felt);
  b.push(beam(37.5, 4.2, 21.4, 47.6, 12.6, 30.2, 1.5, 0.35), DARK, M);
  b.push(beam(37.5, 3.7, 21.4, 47.6, 12.1, 30.2, 1.8, 0.4), YELLOW, M);
  for (const s of [-1, 1]) b.push(beam(43.5 - s * 1.5, 0, 26.6 + s * 1.7, 43.2 - s * 0.5, 8.4, 26.4 + s * 0.6, 0.3), YELLOW, M);
  dozer(b, 58.6, TOP, 20.2, 0.5);
  dumper(b, 74, 33, 0.12, true);
  dumper(b, 52, 53.6, Math.PI / 2, false);

  // ---- Büro binası: üç katlı, cam ve renkli levha kuşakları, yan duvarlar tuğla
  const ox = -54;
  const oz = 32;
  A(b, BOX, 36.6, 0.5, 11.6, ox, 0, oz, 0, CONC3, SURF.concrete);
  A(b, BOX, 36, 10.8, 11, ox, 0, oz, 0, PALE, SURF.plaster);
  for (const s of [-1, 1]) {
    A(b, BOX, 0.5, 11, 11.3, ox + s * 18, 0, oz, 0, brick, SURF.brick);
    for (let k = 0; k < 3; k++) {
      glass(b, 34.6, 1.7, ox, 1.3 + k * 3.5, oz + s * 5.5);
      A(b, BOX, 34.6, 0.95, 0.16, ox, 0.35 + k * 3.5, oz + s * 5.5, 0, accent, SURF.corrugated);
    }
  }
  A(b, BOX, 37.4, 0.4, 12.4, ox, 10.9, oz, 0, CONC2, SURF.felt);
  A(b, BOX, 7, 2.6, 4.5, ox + 9, 11.3, oz - 1, 0, PALE, SURF.plaster);
  A(b, BOX, 2.4, 1.3, 2, ox - 7, 11.3, oz + 1.5, 0, GREY, M);
  A(b, BOX, 1.6, 1, 1.6, ox - 3, 11.3, oz - 2, 0, GREY, M);
  // Giriş: cam kapılar ve ince beton sundurma
  A(b, BOX, 6.4, 3.1, 0.5, ox + 9, 0, oz + 5.5, 0, GLASS, SURF.curtain);
  A(b, BOX, 8, 0.28, 4.4, ox + 9, 3.3, oz + 7.6, 0, CONC2, SURF.concrete);
  for (const s of [-1, 1]) A(b, BOX, 0.2, 3.2, 0.2, ox + 9 + s * 3.4, TOP, oz + 9.3, 0, STEEL, M);

  // ---- Duş ve giyinme binası: alçak, tepe ışıklı; kuyu ağzına kapalı köprü
  const dz = 5;
  A(b, BOX, 30, 5.2, 16, -60, 0, dz, 0, brick, SURF.brick);
  for (const s of [-1, 1]) glass(b, 28, 1.2, -60, 3.3, dz + s * 8);
  A(b, BOX, 30.8, 0.4, 16.8, -60, 5.2, dz, 0, CONC2, SURF.felt);
  for (let i = 0; i < 4; i++) {
    A(b, BOX, 4.4, 1.2, 11, -70.5 + i * 7, 5.6, dz, 0, GLASS, SURF.curtain);
    A(b, BOX, 4.9, 0.2, 11.5, -70.5 + i * 7, 6.8, dz, 0, CONC2, SURF.felt);
  }
  door(b, rng, -50, dz + 8, 0, 2, 2.4);
  A(b, BOX, 3.2, 2.9, 14.6, -60, 3.4, -10.2, 0, PALE, SURF.corrugated);
  A(b, BOX, 3.34, 1.0, 14.2, -60, 4.6, -10.2, 0, GLASS, SURF.curtain);
  A(b, BOX, 3.7, 0.25, 15, -60, 6.3, -10.2, 0, ROOF, SURF.felt);
  for (const s of [-1, 1]) A(b, BOX, 0.5, 3.4, 0.5, -60 + s * 1.3, 0, -10.2, 0, CONC2, SURF.concrete);

  // ---- Otopark: çizgili asfalt, dönemin otomobilleri ve işçi otobüsü; çim şeridi, ağaçlar, bayrak direkleri
  flat(b, 48, 14, -54, 50.5, 0x505153, SURF.asphalt, 0, 0.1);
  for (let i = 0; i <= 12; i++) A(b, BOX, 0.14, 0.03, 4.8, -76 + i * 3, TOP + 0.08, 54.4, 0, 0xd6d2c4, SURF.plain);
  const paint = [0x6f97a0, 0xcfc3a0, 0x9a4238, 0x5a7088, 0xd5d1c4, 0x5d6b52, 0x8a8f92, 0xb98d4a];
  const first = Math.floor(rng() * 8);
  for (let i = 0; i < 12; i++) {
    if (i === 4 || i === 9 || rng() < 0.22) continue;
    car60(b, -74.5 + i * 3, 54.3 + rng() * 0.5, rng() < 0.3 ? Math.PI : 0, paint[(first + i) % paint.length]);
  }
  bus(b, -40, 46.3, Math.PI / 2, pick(rng, [0x9a4238, 0x3f6b62, 0x4f6a8a]));
  flat(b, 38, 3.6, -56, 41.2, 0x6c8643, SURF.grass, 0, 0.12);
  for (const x of [-72, -61, -49.5]) tree(b, rng, x, 41.2, 5 + rng() * 1.5, false);
  tree(b, rng, -76.5, 22, 7.5, true);
  flat(b, 12, 20, -36.5, 7, 0x6c8643, SURF.grass, 0, 0.1);
  tree(b, rng, -37, 9, 6.8, false);
  for (let i = 0; i < 3; i++) {
    A(b, BOX, 0.12, 9, 0.12, -37 + i * 2.4, TOP, 38.4, 0, 0xd8d6ce, M);
    A(b, BOX, 1.5, 0.95, 0.05, -36.2 + i * 2.4, TOP + 7.9, 38.4, 0, [accent, 0xe2ded2, 0xb0453a][i], SURF.canvas);
  }
  // Bisiklet sundurması
  A(b, BOX, 2.6, 0.16, 12, -32.4, 2.4, 24, 0, accent, SURF.corrugated);
  for (let i = 0; i < 4; i++) A(b, BOX, 0.14, 2.4, 0.14, -33.4, 0, 18.6 + i * 3.6, 0, STEEL, M);

  // ---- Malzeme sahası: portal vinç, tahkimat kemerleri, borular, kablo makaraları
  flat(b, 22, 46, -5.5, 21, 0x837d72, SURF.earth, 0, 0.09);
  for (const x of [-14.5, 4]) {
    A(b, BOX, 0.3, 0.3, 40, x, 0, 21, 0, STEEL, M);
    for (const s of [-1, 1]) b.push(beam(x, 0.5, 26 + s * 3, x, 8.4, 26 + s * 0.7, 0.5), YELLOW, M);
    A(b, BOX, 0.8, 0.6, 7.4, x, 0.2, 26, 0, DARK, M);
  }
  for (const s of [-1, 1]) A(b, BOX, 21.5, 1.0, 0.45, -5.2, 8.4, 26 + s * 0.8, 0, YELLOW, M);
  A(b, BOX, 2, 1, 2.2, -8.5, 9.4, 26, 0, STEEL, M);
  A(b, BOX, 0.1, 5, 0.1, -8.5, 3.9, 26, 0, DARK, M);
  A(b, BOX, 0.7, 0.6, 0.5, -8.5, 3.4, 26, 0, YELLOW, M);
  for (let i = 0; i < 5; i++) arches(b, -9.5 - (i % 2) * 0.3, 7 + i * 3.1, Math.PI, 0.9 + ((i * 7) % 3) * 0.35);
  arches(b, -8.5, 34, Math.PI / 2, 1.1);
  arches(b, -3.5, 34, Math.PI / 2, 0.8);
  for (let k = 0; k < 3; k++) for (let i = 0; i < 4 - k; i++) b.push(new THREE.CylinderGeometry(0.34, 0.34, 8, 7).rotateX(Math.PI / 2), 0x6f7776, M, 0, -1.6 + i * 0.72 + k * 0.36, TOP + 0.34 + k * 0.6, 10);
  for (let i = 0; i < 2; i++) {
    for (const s of [-1, 1]) b.push(new THREE.CylinderGeometry(1.25, 1.25, 0.14, 12).rotateZ(Math.PI / 2), 0x9a7a52, SURF.wood, 0, 0.8 + s * 0.6, TOP + 1.25, 19 + i * 3);
    b.push(new THREE.CylinderGeometry(0.9, 0.9, 1.1, 10).rotateZ(Math.PI / 2), DARK, M, 0, 0.8, TOP + 1.25, 19 + i * 3);
  }
  for (const [x, z] of [[-1, 38], [1.6, 38.4], [0.2, 40.6]]) A(b, BOX, 2, 1.3, 1.6, x, TOP, z, 0.1, 0x94794f, SURF.wood);

  // ---- Fan dairesi: kuyudan gelen hava kanalı, yukarı açılan egzoz ağzı
  A(b, BOX, 13, 5.6, 8.4, -59, 0, -50.5, 0, brick, SURF.brickWin);
  A(b, BOX, 13.8, 0.35, 9.2, -59, 5.6, -50.5, 0, CONC2, SURF.felt);
  b.push(beam(-58, 2.6, -38, -58, 2.6, -46.6, 4.2, 4), CONC, SURF.concrete);
  A(b, BOX, 4.2, 3.4, 4.2, -69, 0, -50.5, 0, CONC, SURF.concrete);
  b.push(frustum(3.6, 3.6, 6.2, 6.2, 8.2), 0xa9b0ad, SURF.corrugated, 0, -69, 3.4, -50.5);
  A(b, BOX, 5.7, 0.06, 5.7, -69, 11.6, -50.5, 0, 0x1e2021, SURF.plain);

  // ---- Trafo sahası ve şalt binası
  flat(b, 24, 13, -36, -50.5, 0x8f8a80, SURF.earth, 0, 0.1);
  transformer(b, -43, -49);
  transformer(b, -36, -49);
  for (const x of [-46, -39.5, -33]) A(b, BOX, 0.5, 8, 0.5, x, 0, -55, 0, CONC2, SURF.concrete);
  A(b, BOX, 14, 0.5, 0.5, -39.5, 7.6, -55, 0, STEEL, M);
  for (let i = 0; i < 6; i++) A(b, BOX, 0.18, 1.1, 0.18, -45 + i * 2.2, 6.5, -55, 0, 0x6a3a2c, M);
  A(b, BOX, 9, 4, 6.4, -28.5, 0, -50, 0, brick, SURF.brick);
  A(b, BOX, 9.8, 0.35, 7.2, -28.5, 4, -50, 0, CONC2, SURF.felt);
  A(b, BOX, 2, 2.6, 0.2, -28.5, 0, -46.75, 0, accent, M);

  // ---- Kazan dairesi ve ince beton baca (külahı hearth.ts tüttürür: ölçüsü madenin bacasıyla aynı)
  A(b, BOX, 13, 7.6, 10, -8, 0, -49.5, 0, brick, SURF.brickWin);
  A(b, BOX, 13.8, 0.4, 10.8, -8, 7.6, -49.5, 0, CONC2, SURF.felt);
  A(b, BOX, 5, 1.6, 3, -9, 8, -50, 0, PALE, SURF.corrugated);
  A(b, BOX, 4.6, 1.2, 4.6, STACK.x, 0, STACK.z, 0, CONC3, SURF.concrete);
  b.push(new THREE.CylinderGeometry(1.3, 1.95, STACK.h, 14).translate(0, STACK.h / 2, 0), CONC2, SURF.concrete, 0, STACK.x, 0, STACK.z);
  for (const [y, h] of [[STACK.h - 3.4, 1.7], [STACK.h - 7.2, 1.7]]) {
    const r = 1.95 - (0.65 * (y + h / 2)) / STACK.h + 0.05;
    b.push(new THREE.CylinderGeometry(r, r, h, 14).translate(0, h / 2, 0), 0xa8463a, SURF.plain, 0, STACK.x, y, STACK.z);
  }
  b.push(new THREE.CylinderGeometry(1.45, 1.4, 1.2, 14), 0x3a3836, SURF.plain, 0, STACK.x, STACK.h + 0.5, STACK.z);
  b.push(beam(-1.5, 4.4, -51.5, STACK.x - 1, 4.4, STACK.z + 0.6, 1.4), 0x8a9290, M);

  // ---- Kapı kulübesi, bariyer, saha ışıkları
  A(b, BOX, 4.4, 1.2, 4.4, -30.5, 0, 57.6, 0, brick, SURF.brick);
  A(b, BOX, 4.3, 1.7, 4.3, -30.5, 1.2, 57.6, 0, GLASS, SURF.curtain);
  A(b, BOX, 5.4, 0.28, 5.4, -30.5, 2.9, 57.6, 0, CONC2, SURF.felt);
  for (let i = 0; i < 4; i++) A(b, BOX, 1.8, 0.16, 0.12, -25.2 + i * 1.8, 1.1, 59.8, 0, i % 2 ? 0xe2ded2 : 0xb0453a, M);
  A(b, BOX, 0.4, 1.2, 0.4, -26.5, 0, 59.8, 0, STEEL, M);
  for (const [x, z, px, lz] of MASTS) {
    const ry = Math.atan2(px - x, lz - z);
    A(b, BOX, 0.24, MAST_H, 0.24, x, 0, z, 0, 0x9aa09e, M);
    b.push(new THREE.BoxGeometry(0.14, 0.12, 1.9).translate(0, 0, 0.8), 0x9aa09e, M, ry, x, MAST_H, z);
    b.push(new THREE.BoxGeometry(0.55, 0.16, 0.9).translate(0, -0.06, 1.7), 0xe6d9a0, SURF.plain, ry, x, MAST_H, z);
  }

  // ---- Tel çit: beton direkler, üç sıra tel; yol kapısı ve ray geçitleri açık
  const post = (x: number, z: number): void => A(b, BOX, 0.2, 2.5, 0.2, x, 0, z, 0, CONC3, SURF.concrete);
  const gap = (x: number, z: number): boolean => (x > 8 && x < 21) || (z > 0 && x > -27 && x < -17);
  for (let x = -79; x <= 79.1; x += 9.875) {
    for (const z of [-61.2, 61.2]) if (!gap(x, z)) post(x, z);
  }
  for (let z = -51; z <= 51.1; z += 10.2) for (const x of [-79.2, 79.2]) post(x, z);
  for (const y of [0.8, 1.6, 2.35]) {
    for (const [x0, x1, z] of [[-79, 8, -61.2], [21, 79, -61.2], [-79, -27, 61.2], [-17, 8, 61.2], [21, 79, 61.2]]) A(b, BOX, x1 - x0, 0.05, 0.05, (x0 + x1) / 2, y, z, 0, STEEL, M);
    for (const x of [-79.2, 79.2]) A(b, BOX, 0.05, 0.05, 122.4, x, y, 0, 0, STEEL, M);
  }
}

/**
 * Şantiye (construction.ts): iskele yalnız alçak binaların çevresinde. Parçalardan kümelemek burada bütün ocağı tek kafese sarıyordu:
 * bant galerileri binaları birbirine bağlıyor. Kuleler kayar kalıpla, yanlarındaki kule vinçle yükselir: gövdeleri inşaat boyunca
 * büyür, vinç daireleri en son gelir.
 */
export function deepMineSites(): BodyInfo {
  const box = (x0: number, x1: number, z0: number, z1: number, h: number): THREE.Box3 => new THREE.Box3(new THREE.Vector3(x0, 0, z0), new THREE.Vector3(x1, h, z1));
  return {
    clusters: [box(-72, -14, -38.5, -17.5, 9), box(26, 66, -45, -19, 23), box(-72.3, -35.7, 26.3, 37.7, 10.8)],
    mainTop: TOWERS[0].h,
    crane: [-5, -21.5, 50, 46, -1.75],
  };
}

/** Gece ışıkları (lamps.ts): kule ve baca tepelerinde yanıp sönen kırmızı engel ışığı, saha direkleri ve yerdeki ışıkları. */
export function deepMineLamps(l: LampSet): void {
  TOWERS.forEach((t, i) => l.lamp(t.x, t.h + HEAD + 0.1, t.z - (t.d + 4.4) * 0.16, LAMP.red, 0.32, 1.2, 1.8, i * 0.5));
  l.lamp(STACK.x, STACK.h + 1.5, STACK.z, LAMP.red, 0.28, 1.1, 1.8, 0.25);
  for (const [x, z, px, pz] of MASTS) {
    const d = Math.hypot(px - x, pz - z);
    l.lamp(x + ((px - x) / d) * 1.7, MAST_H - 0.25, z + ((pz - z) / d) * 1.7, LAMP.flood, 0.4, 1.3);
    l.pool(px, 0.28, pz, 14, LAMP.flood, 0.2);
  }
}
