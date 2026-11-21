// Radar sistemlerinin modelleri (radarSets.ts): her sistem çizim ve fotoğraftan kurulur. Taban (yerde duran kısım) ve baş (dönen
// anten) ayrı ArchBatch; baş yerel +Z'ye bakar, dönme ekseni orijinde, `headY` yüksekliğinde. Yapının zemini (sığınak, jeneratör,
// çit) structures.ts `radarGrounds`'ta.
//
// Kaynaklar (Wikimedia Commons):
//  - Freya: "Limber Freya" çizimi (Freya-skizze.jpg; 6,2 m genişlik, iki 2,4 m dizi, üstte 1 m IFF), Lešany müzesi fotoğrafları.
//  - Wassermann L: "Wassermann L Girder Chimney" çizimi (30 m anten, 6 m genişlik), Bergen aan Zee 1943 fotoğrafı.
//  - SCR-270: "SCR-270-set-up.jpg" (römork, döner tabla, kafes kule, 17 m dizi), Guadalcanal 1942 fotoğrafı.
//  - AMES Type 7: RAF Sopley 1945 (IWM CH15188; 9,1 × 7,6 m dizi, zırhlı döner yuva, beton taban).
//  - AN/CPS-1 MEW: "AN-CPS-1 MEW.jpg" ve NAID 6922416 (sırt sırta iki parabolik silindir yansıtıcı, çelik kafes platform).
//  - Chain Home: Poling 1945 (IWM CH15173: üç 110 m çelik verici kule, dört 73 m ahşap alıcı kule), Bawdsey (CH15337: çıkma
//    platformlar), Stenigot.
// Renkler: Alman koyu gri (RAL 7021), ABD zeytin yeşili, İngiliz yeşil-gri; Chain Home kuleleri galvaniz, alıcı kuleleri kreozotlu ahşap.

import * as THREE from 'three';
import { ArchBatch, SURF, type Surf } from './arch';
import type { RadarSetId } from '../sim/structures/radarSets';

type B = ArchBatch;
const BOX = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
const BOXC = new THREE.BoxGeometry(1, 1, 1);
const CYL = new THREE.CylinderGeometry(1, 1, 1, 12).translate(0, 0.5, 0);
const CYL8 = new THREE.CylinderGeometry(1, 1, 1, 8).translate(0, 0.5, 0);
const A = (b: B, geo: THREE.BufferGeometry, sx: number, sy: number, sz: number, x: number, y: number, z: number, color: number, surf: Surf = SURF.metal, ry = 0) =>
  b.add(geo, sx, sy, sz, x, y, z, ry, color, surf);

const C = {
  feldgrau: 0x4c5049,
  german: 0x3f4340,
  olive: 0x4f5638,
  oliveLight: 0x5d6544,
  raf: 0x5a6156,
  galv: 0x8b9093,
  timber: 0x4a3a2c,
  steel: 0x34373a,
  mesh: 0x7c8286,
  dipole: 0xb8bcbc,
  concrete: 0x928d84,
  concreteOld: 0x7f7a72,
  tyre: 0x232323,
  window: 0x2c343a,
  earth: 0x5a4c3a,
  turf: 0x415428,
};

const _q = new THREE.Quaternion();
const _d = new THREE.Vector3();
const _up = new THREE.Vector3(0, 1, 0);
/** a'dan b'ye kare kesitli çubuk. */
function bar(b: B, ax: number, ay: number, az: number, bx: number, by: number, bz: number, w: number, color: number, surf: Surf = SURF.metal): void {
  _d.set(bx - ax, by - ay, bz - az);
  const len = _d.length();
  if (len < 1e-3) return;
  const g = BOXC.clone().scale(w, len, w).applyQuaternion(_q.setFromUnitVectors(_up, _d.normalize()));
  b.push(g.translate((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2), color, surf);
}

/** Kutu çerçeve: 12 kenar; `faces` ön ve arka yüzde (z0, z1) X çaprazlar, `sides` yan yüzlerde. */
function frameBox(b: B, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, w: number, color: number, faces = false, sides = false): void {
  for (const z of [z0, z1]) {
    bar(b, x0, y0, z, x1, y0, z, w, color);
    bar(b, x0, y1, z, x1, y1, z, w, color);
    bar(b, x0, y0, z, x0, y1, z, w, color);
    bar(b, x1, y0, z, x1, y1, z, w, color);
    if (faces) {
      bar(b, x0, y0, z, x1, y1, z, w * 0.7, color);
      bar(b, x1, y0, z, x0, y1, z, w * 0.7, color);
    }
  }
  for (const [x, y] of [[x0, y0], [x1, y0], [x0, y1], [x1, y1]]) bar(b, x, y, z0, x, y, z1, w, color);
  if (sides) for (const x of [x0, x1]) {
    bar(b, x, y0, z0, x, y1, z1, w * 0.7, color);
    bar(b, x, y1, z0, x, y0, z1, w * 0.7, color);
  }
}

/** Tel örgü yansıtıcı: z düzleminde ince çubuk ızgarası (dx, dy aralıkla). */
function mesh(b: B, x0: number, x1: number, y0: number, y1: number, z: number, dx: number, dy: number, color = C.mesh): void {
  const nx = Math.max(1, Math.round((x1 - x0) / dx));
  const ny = Math.max(1, Math.round((y1 - y0) / dy));
  for (let i = 1; i < nx; i++) {
    const x = x0 + ((x1 - x0) * i) / nx;
    A(b, BOXC, 0.025, y1 - y0, 0.025, x, (y0 + y1) / 2, z, color);
  }
  for (let j = 1; j < ny; j++) {
    const y = y0 + ((y1 - y0) * j) / ny;
    A(b, BOXC, x1 - x0, 0.025, 0.025, (x0 + x1) / 2, y, z, color);
  }
}

/** Tekerlek: x ekseninde lastik ve jant. */
function wheel(b: B, x: number, y: number, z: number, r: number, w: number): void {
  b.push(new THREE.CylinderGeometry(r, r, w, 14).rotateZ(Math.PI / 2).translate(x, y, z), C.tyre, SURF.plain);
  b.push(new THREE.CylinderGeometry(r * 0.55, r * 0.55, w + 0.02, 10).rotateZ(Math.PI / 2).translate(x, y, z), 0x55594f, SURF.metal);
}

/** Kutu gövdeli kamyon (operasyon ya da güç aracı): kabin, kasa, iki dingil; ry yönüne bakar. */
function van(b: B, x: number, z: number, ry: number, color: number, len = 6.2): void {
  b.setOrigin(x, z, ry);
  A(b, BOX, 2.2, 0.35, len, 0, 0.75, 0, C.steel);
  A(b, BOX, 2.1, 1.5, 1.7, 0, 1.1, len / 2 - 0.85, color);
  A(b, BOX, 2.0, 0.55, 0.06, 0, 1.75, len / 2 + 0.01, C.window, SURF.plain);
  A(b, BOX, 2.3, 2.3, len - 2.0, 0, 1.1, -1.0, color);
  A(b, BOX, 0.06, 1.8, 0.9, 1.16, 1.3, -1.6, 0x3b4031);
  for (const wz of [len / 2 - 1.1, -len / 2 + 1.3]) for (const s of [-1, 1]) wheel(b, s * 0.95, 0.5, wz, 0.5, 0.35);
  b.setOrigin(0, 0, 0);
}

/** Kafes kule: dört ayak (taban yarı genişliği h0, tepe h1), her kat X çaprazlı yüzler. */
function latticeTower(b: B, cx: number, cz: number, height: number, h0: number, h1: number, levels: number, w: number, color: number, surf: Surf = SURF.metal): void {
  const hw = (y: number) => h0 + ((h1 - h0) * y) / height;
  const corner = (k: number, y: number): [number, number, number] => {
    const [sx, sz] = [[-1, -1], [1, -1], [1, 1], [-1, 1]][k % 4];
    return [cx + sx * hw(y), y, cz + sz * hw(y)];
  };
  for (let k = 0; k < 4; k++) {
    bar(b, ...corner(k, 0), ...corner(k, height), w, color, surf);
    const [x, , z] = corner(k, 0);
    A(b, BOX, w * 3.5, 0.6, w * 3.5, x, 0, z, C.concrete, SURF.concrete);
  }
  for (let i = 0; i < levels; i++) {
    const y0 = (i * height) / levels;
    const y1 = ((i + 1) * height) / levels;
    for (let k = 0; k < 4; k++) {
      bar(b, ...corner(k, y1), ...corner(k + 1, y1), w * 0.6, color, surf);
      bar(b, ...corner(k, y0), ...corner(k + 1, y1), w * 0.45, color, surf);
      bar(b, ...corner(k + 1, y0), ...corner(k, y1), w * 0.45, color, surf);
    }
  }
}

/**
 * Parabolik silindir yansıtıcı (MEW): x boyunca `width`, y'de `height`, odak f; +Z'ye bakar. İnce levha (`t` kalınlık): ön ve
 * arka yüz çakışmasın (çakışınca Blender'ın ortam gölgesi yüzü tamamen kapalı sayıp karartıyordu).
 */
function parabolicSheet(width: number, height: number, f: number, t = 0.05): THREE.BufferGeometry {
  const nx = 6;
  const ny = 8;
  const pos: number[] = [];
  const idx: number[] = [];
  const row = nx + 1;
  const layer = row * (ny + 1);
  for (const dz of [0, -t]) {
    for (let j = 0; j <= ny; j++) {
      const y = -height / 2 + (height * j) / ny;
      for (let i = 0; i <= nx; i++) pos.push(-width / 2 + (width * i) / nx, y, (y * y) / (4 * f) + dz);
    }
  }
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = j * row + i;
    const c = a + row;
    idx.push(a, a + 1, c, a + 1, c + 1, c);
    idx.push(layer + a, layer + c, layer + a + 1, layer + a + 1, layer + c, layer + c + 1);
  }
  // Kenarlar: dört yanda iki yüzü birleştiren şerit
  const edge = (p: number, q: number) => idx.push(p, q, layer + p, q, layer + q, layer + p);
  for (let i = 0; i < nx; i++) {
    edge(i + 1, i);
    edge(ny * row + i, ny * row + i + 1);
  }
  for (let j = 0; j < ny; j++) {
    edge(j * row, (j + 1) * row);
    edge((j + 1) * row + nx, j * row + nx);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  const ng = g.toNonIndexed();
  ng.computeVertexNormals();
  return ng;
}

export interface RadarRig {
  /** Yerde duran kısım (yapı yerel ekseni; Blender'da dokulanır). */
  base: ArchBatch;
  /** Sistemin zemindeki binaları ve araçları (ortak yapı yüzeyinde kalır, dokulanmaz; ansiklopedi görselinde yok). */
  grounds?: ArchBatch;
  /** Dönen anten (yerel +Z'ye bakar) ve dönme ekseninin yüksekliği; sabit sistemde null. */
  head: ArchBatch | null;
  headY: number;
  /** Ortadaki kum torbası set ve antene giden hat (yerde dönen kabinli sistemler). */
  pit: boolean;
  /** Dikenli tel halkalarının yarıçapı (kuleler sığsın). */
  fenceR: number;
}

// ------------------------------------------------------------------ Freya

/** Limber Freya: haç taban ve vidalı ayaklar, döner kabin, iki direkte 6,2 m'lik iki dizi (altta verici, üstte alıcı), üstte IFF. */
function freya(): RadarRig {
  const base = new ArchBatch();
  for (const [dx, dz] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
    bar(base, 0, 0.45, 0, dx * 2.7, 0.3, dz * 2.7, 0.24, C.german);
    A(base, CYL, 0.06, 0.6, 0.06, dx * 2.7, 0.05, dz * 2.7, C.steel);
    A(base, CYL, 0.28, 0.06, 0.28, dx * 2.7, 0, dz * 2.7, C.steel);
    A(base, BOXC, 0.5, 0.04, 0.04, dx * 2.7, 0.68, dz * 2.7, C.steel);
  }
  A(base, CYL, 0.42, 1.0, 0.42, 0, 0, 0, C.german);
  const head = new ArchBatch();
  const G = C.german;
  // Döner tabla ve kabin (önünde pencereler, yanda kapı)
  A(head, CYL, 0.95, 0.14, 0.95, 0, 0, 0, C.steel);
  A(head, BOX, 2.5, 2.1, 1.9, 0, 0.14, -0.25, G);
  A(head, BOX, 2.65, 0.08, 2.05, 0, 2.24, -0.25, C.steel);
  A(head, BOX, 1.4, 0.45, 0.04, 0, 1.45, 0.71, C.window, SURF.plain);
  A(head, BOX, 0.04, 1.8, 0.8, 1.26, 0.2, -0.3, 0x34383a);
  // İki direk: kabinin üstünden dizilerin arkasına
  for (const s of [-1, 1]) {
    bar(head, s * 0.85, 2.3, -0.6, s * 0.95, 7.3, -0.5, 0.16, G);
    bar(head, s * 0.85, 2.3, -0.6, s * 2.2, 4.8, -0.5, 0.08, G);
  }
  const W = 3.1;
  const Z0 = -0.45;
  const Z1 = 0.45;
  for (const [y0, y1] of [[2.4, 4.8], [4.8, 7.2]]) {
    frameBox(head, -W, W, y0, y1, Z0, Z1, 0.07, G, true, true);
    mesh(head, -W, W, y0, y1, Z0, 0.45, 0.6);
    // Dikey yarım dalga dipoller: 6 sütun × 2 sıra, önde besleme çubuğu
    for (let c = 0; c < 6; c++) {
      const x = -W + 0.55 + (c * (2 * W - 1.1)) / 5;
      for (const yc of [y0 + 0.65, y1 - 0.65]) A(head, BOXC, 0.035, 1.0, 0.035, x, yc, Z1 + 0.12, C.dipole);
    }
    A(head, BOXC, 2 * W - 0.6, 0.03, 0.03, 0, (y0 + y1) / 2, Z1 + 0.12, C.dipole);
  }
  // IFF şeridi
  frameBox(head, -2.5, 2.5, 7.35, 8.35, -0.15, 0.15, 0.05, G, true);
  for (let c = 0; c < 4; c++) A(head, BOXC, 0.9, 0.03, 0.03, -1.9 + c * 1.27, 7.85, 0.25, C.dipole);
  return { base, head, headY: 1.0, pit: true, fenceR: 48 };
}

// ------------------------------------------------------------------ Wassermann

/** Wassermann L: beton kaide ve korunak duvarı, döner kabin, 30 m × 6 m'lik kafes anten, tepede sivri uç; dört gergi teli. */
function wassermann(): RadarRig {
  const base = new ArchBatch();
  A(base, CYL8, 3.4, 1.0, 3.4, 0, 0, 0, C.concrete, SURF.concrete);
  // Korunak duvarı (girişi güneyde)
  for (const [x, z, sx, sz] of [[0, -5, 10.5, 0.5], [-5, 0, 0.5, 10.5], [5, 0, 0.5, 10.5], [-3.3, 5, 3.9, 0.5], [3.3, 5, 3.9, 0.5]] as const) {
    A(base, BOX, sx, 2.6, sz, x, 0, z, C.concreteOld, SURF.concrete);
  }
  const APEX = 44;
  for (let k = 0; k < 4; k++) {
    const a = Math.PI / 4 + (k * Math.PI) / 2;
    const ax = Math.cos(a) * 30;
    const az = Math.sin(a) * 30;
    bar(base, 0, APEX, 0, ax, 0.8, az, 0.05, 0x2e2e2c);
    A(base, BOX, 1.6, 0.9, 1.6, ax, 0, az, C.concrete, SURF.concrete);
  }
  const head = new ArchBatch();
  const G = C.german;
  A(head, CYL, 1.2, 0.3, 1.2, 0, 0, 0, C.steel);
  A(head, BOX, 3.0, 2.6, 3.0, 0, 0.3, 0, G);
  A(head, BOX, 0.9, 1.9, 0.04, 0.6, 0.4, 1.52, 0x34383a);
  A(head, BOX, 3.1, 0.1, 3.1, 0, 2.9, 0, C.steel);
  const W = 3;
  const D = 0.8;
  const Y0 = 5.5;
  const Y1 = 35.5;
  // Kabinden antenin altına daralan geçiş
  for (const [x, z] of [[-1.3, -1.3], [1.3, -1.3], [1.3, 1.3], [-1.3, 1.3]]) bar(head, x, 3.0, z, x * (W / 1.3), Y0, z * (D / 1.3), 0.14, G);
  const n = 12;
  const lv = (i: number) => Y0 + ((Y1 - Y0) * i) / n;
  for (const [x, z] of [[-W, -D], [W, -D], [W, D], [-W, D]]) bar(head, x, Y0, z, x, Y1, z, 0.16, G);
  for (let i = 0; i <= n; i++) {
    const y = lv(i);
    for (const z of [-D, D]) bar(head, -W, y, z, W, y, z, 0.09, G);
    for (const x of [-W, W]) bar(head, x, y, -D, x, y, D, 0.07, G);
    if (i === n) break;
    const y1 = lv(i + 1);
    for (const x of [-W, W]) {
      bar(head, x, y, -D, x, y1, D, 0.05, G);
      bar(head, x, y, D, x, y1, -D, 0.05, G);
    }
    bar(head, -W, y, -D, W, y1, -D, 0.05, G);
  }
  mesh(head, -W, W, Y0, Y1, -D, 0.75, 1.25);
  // Dipoller (dört Freya dizisi üst üste): 4 sütun × 12 sıra
  for (let i = 0; i < n; i++) {
    const yc = (lv(i) + lv(i + 1)) / 2;
    for (let c = 0; c < 4; c++) A(head, BOXC, 0.04, 1.1, 0.04, -W + 0.75 + c * 1.5, yc, D + 0.25, C.dipole);
  }
  // Tepe: sivri uç ve yatak
  for (const [x, z] of [[-W, -D], [W, -D], [W, D], [-W, D]]) bar(head, x, Y1, z, 0, 43, 0, 0.1, G);
  A(head, CYL, 0.3, 1.0, 0.3, 0, 43, 0, C.steel);
  return { base, head, headY: 1.0, pit: false, fenceR: 48 };
}

// ------------------------------------------------------------------ SCR-270

/** SCR-270: dört tekerlekli römork ve destek ayakları, döner tablada kafes kule, 17 m'lik dizi (4 × 8 yatay dipol, arkada yansıtıcı çubuklar); yanında operasyon ve güç kamyonları. */
function scr270(): RadarRig {
  const base = new ArchBatch();
  const O = C.olive;
  A(base, BOX, 2.3, 0.45, 7.6, 0, 0.9, 0, O);
  bar(base, 0, 1.0, 3.8, 0, 0.6, 5.6, 0.14, C.steel);
  for (const wz of [-2.6, -1.6, 2.2]) for (const s of [-1, 1]) wheel(base, s * 1.05, 0.55, wz, 0.55, 0.32);
  for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
    bar(base, sx * 1.1, 1.1, sz * 3.2, sx * 3.2, 0.1, sz * 3.6, 0.14, O);
    A(base, BOX, 0.5, 0.08, 0.5, sx * 3.2, 0, sz * 3.6, C.steel);
  }
  const gr = new ArchBatch();
  van(gr, -14, 6, 0.15, C.oliveLight, 6.4);
  van(gr, -15, -6, -0.1, C.olive, 5.6);
  const head = new ArchBatch();
  A(head, CYL, 1.0, 0.18, 1.0, 0, 0, 0, C.steel);
  // Kafes kule (dört ayak, iki katta X)
  const T = 6.5;
  for (const [x, z] of [[-1.1, -0.9], [1.1, -0.9], [1.1, 0.9], [-1.1, 0.9]]) bar(head, x, 0.18, z, x * 0.3, T, z * 0.3, 0.12, O);
  for (const y of [2.5, 4.6]) {
    const k = 1 - (0.7 * y) / T;
    bar(head, -1.1 * k, y, -0.9 * k, 1.1 * k, y, -0.9 * k, 0.07, O);
    bar(head, -1.1 * k, y, 0.9 * k, 1.1 * k, y, 0.9 * k, 0.07, O);
    bar(head, -1.1 * k, y, -0.9 * k, 1.1 * k, y - 2.2, 0.9 * k, 0.05, O);
  }
  // Vinç payandası
  bar(head, 0.9, 0.2, -1.6, 0.2, 5.0, -0.3, 0.1, O);
  // Dizi: orta omurga, 8 kol, kol başına 4 yatay dipol; arkada iki yansıtıcı çubuk
  const Y0 = 2.0;
  const Y1 = 17.6;
  const HW = 2.8;
  for (const x of [-0.3, 0.3]) bar(head, x, Y0, 0, x, Y1, 0, 0.1, O);
  const n = 8;
  for (let i = 0; i < n; i++) {
    const y = Y0 + ((Y1 - Y0) * (i + 0.5)) / n;
    bar(head, -0.3, Y0 + ((Y1 - Y0) * i) / n, 0, 0.3, Y0 + ((Y1 - Y0) * (i + 1)) / n, 0, 0.05, O);
    bar(head, -HW, y, 0, HW, y, 0, 0.06, O);
    for (const s of [-1, 1]) bar(head, s * 0.3, y + 0.9, 0, s * HW, y, 0, 0.03, O);
    for (const x of [-2.1, -0.7, 0.7, 2.1]) A(head, BOXC, 1.3, 0.04, 0.04, x, y, 0.55, C.dipole);
    bar(head, 0, y, 0, 0, y, 0.55, 0.04, O);
    for (const dy of [-0.45, 0.45]) A(head, BOXC, 2 * HW, 0.03, 0.03, 0, y + dy, -0.6, C.mesh);
  }
  for (const s of [-1, 1]) bar(head, s * HW, Y0 + 1, -0.6, s * HW, Y1 - 1, -0.6, 0.04, O);
  return { base, grounds: gr, head, headY: 1.35, pit: false, fenceR: 48 };
}

// ------------------------------------------------------------------ AMES Type 7

/** Type 7: beton taban, sekiz yüzlü zırhlı döner yuva, orta kolonda 9,1 × 7,6 m'lik "şilte" anten (tel örgü ve dipoller), yanlarında X çaprazlar. */
function type7(): RadarRig {
  const base = new ArchBatch();
  A(base, BOX, 9, 0.3, 9, 0, 0, 0, C.concrete, SURF.concrete);
  base.push(new THREE.CylinderGeometry(1.35, 1.9, 1.6, 8).translate(0, 1.1, 0), C.raf, SURF.metal);
  A(base, BOX, 0.7, 0.9, 0.06, 0, 0.5, 1.75, 0x3a3e38, SURF.metal, 0);
  const head = new ArchBatch();
  const R = C.raf;
  A(head, BOX, 0.9, 6.6, 0.9, 0, 0, -0.3, R);
  const HW = 4.55;
  const Y0 = 0.5;
  const Y1 = 8.1;
  const Z0 = -0.75;
  const Z1 = 0.55;
  frameBox(head, -HW, HW, Y0, Y1, Z0, Z1, 0.1, R, false, true);
  // Kat kirişleri ve dikmeler
  for (let i = 1; i < 4; i++) {
    const y = Y0 + ((Y1 - Y0) * i) / 4;
    for (const z of [Z0, Z1]) bar(head, -HW, y, z, HW, y, z, 0.07, R);
    for (const x of [-HW, HW]) {
      bar(head, x, y - (Y1 - Y0) / 4, Z0, x, y, Z1, 0.05, R);
      bar(head, x, y - (Y1 - Y0) / 4, Z1, x, y, Z0, 0.05, R);
    }
  }
  for (let c = 1; c < 7; c++) {
    const x = -HW + (2 * HW * c) / 7;
    bar(head, x, Y0, Z1, x, Y1, Z1, 0.06, R);
  }
  // Kolondan çerçeveye payandalar
  for (const s of [-1, 1]) {
    bar(head, 0, 1.0, -0.3, s * HW, Y0, Z0, 0.08, R);
    bar(head, 0, 6.4, -0.3, s * HW, Y1, Z0, 0.08, R);
  }
  mesh(head, -HW, HW, Y0, Y1, Z1 - 0.05, 0.4, 0.5);
  // Yatay dipoller: 8 sütun × 4 sıra, örgünün önünde
  for (let r = 0; r < 4; r++) {
    const y = Y0 + ((Y1 - Y0) * (r + 0.5)) / 4;
    for (let c = 0; c < 8; c++) {
      const x = -HW + 0.57 + (c * (2 * HW - 1.14)) / 7;
      A(head, BOXC, 0.75, 0.04, 0.04, x, y, Z1 + 0.3, C.dipole);
      A(head, BOXC, 0.04, 0.04, 0.3, x, y, Z1 + 0.15, R);
    }
  }
  return { base, head, headY: 1.9, pit: false, fenceR: 48 };
}

// ------------------------------------------------------------------ MEW

/** AN/CPS-1 MEW: 6,5 m'lik çelik kafes platform (korkuluk, merdiven); döner kaide üstünde sırt sırta iki parabolik silindir yansıtıcı (7,6 m), önlerinde dalga kılavuzu besleyiciler. */
function mew(): RadarRig {
  const base = new ArchBatch();
  const O = C.olive;
  const H = 6.5;
  const S = C.galv;
  for (const [x, z] of [[-4.5, -4.5], [4.5, -4.5], [4.5, 4.5], [-4.5, 4.5]]) {
    bar(base, x, 0, z, x * 0.9, H, z * 0.9, 0.22, S);
    A(base, BOX, 0.9, 0.5, 0.9, x, 0, z, C.concrete, SURF.concrete);
  }
  for (const y of [0.4, 3.3]) {
    const k = 1 - (0.1 * y) / H;
    const k2 = 1 - (0.1 * (y + 2.9)) / H;
    for (const [ax, az, bx, bz] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) {
      bar(base, ax * 4.5 * k, y, az * 4.5 * k, bx * 4.5 * k2, y + 2.9, bz * 4.5 * k2, 0.1, S);
      bar(base, bx * 4.5 * k, y, bz * 4.5 * k, ax * 4.5 * k2, y + 2.9, az * 4.5 * k2, 0.1, S);
      bar(base, ax * 4.5 * k2, y + 2.9, az * 4.5 * k2, bx * 4.5 * k2, y + 2.9, bz * 4.5 * k2, 0.12, S);
    }
  }
  A(base, BOX, 10.4, 0.3, 10.4, 0, H, 0, 0x6e6a60, SURF.wood);
  for (let i = 0; i < 16; i++) {
    const k = i % 4;
    const t = Math.floor(i / 4);
    const p = -5 + (k + 0.5) * 2.5;
    const [x, z] = [[p, -5.1], [5.1, p], [-p, 5.1], [-5.1, -p]][t];
    A(base, BOX, 0.08, 1.1, 0.08, x, H + 0.3, z, 0x7a6a50, SURF.wood);
  }
  for (const [x, z, sx, sz] of [[0, -5.1, 10.2, 0.04], [0, 5.1, 10.2, 0.04], [-5.1, 0, 0.04, 10.2], [5.1, 0, 0.04, 10.2]] as const) A(base, BOXC, sx, 0.04, sz, x, H + 1.25, z, 0x3a3226);
  // Merdiven
  for (const s of [-0.5, 0.5]) bar(base, 5.2 + s * 0, 0, -1 + s * 1.6, 5.2, H, 3.2 + s * 1.6, 0.08, S);
  for (let i = 1; i < 12; i++) A(base, BOXC, 0.12, 0.05, 1.6, 5.2, (H * i) / 12, -1 + (4.2 * i) / 12, S);
  const gr = new ArchBatch();
  van(gr, -16, 10, 0.2, O, 6.6);
  van(gr, -17, -4, -0.05, C.oliveLight, 6.0);
  const head = new ArchBatch();
  A(head, CYL, 0.65, 1.2, 0.65, 0, 0, 0, O);
  A(head, BOX, 1.0, 0.5, 1.4, 0, 1.2, 0, C.steel);
  // Omurga: iki yansıtıcıyı tutan eğri sırt (iki dikme)
  for (const s of [-1, 1]) bar(head, s * 0.4, 1.6, 0, s * 0.4, 5.6, 0, 0.22, O);
  const f = 1.3;
  for (const [dir, yc] of [[1, 2.6], [-1, 4.2]] as const) {
    const sheet = parabolicSheet(7.6, 2.8, f);
    if (dir < 0) sheet.rotateY(Math.PI);
    b2push(head, sheet.translate(0, yc, dir * -0.35), O);
    // Arkada eğri kaburgalar (3 parça), önde besleyici dalga kılavuzu ve kolları
    for (let r = 0; r < 5; r++) {
      const x = -3.6 + r * 1.8;
      for (let k = 0; k < 3; k++) {
        const ya = -1.4 + (k * 2.8) / 3;
        const yb = ya + 2.8 / 3;
        const za = (ya * ya) / (4 * f) - 0.35 - 0.06;
        const zb = (yb * yb) / (4 * f) - 0.35 - 0.06;
        bar(head, x, yc + ya, dir * za, x, yc + yb, dir * zb, 0.07, C.steel);
      }
    }
    A(head, BOXC, 7.4, 0.12, 0.2, 0, yc, dir * (f - 0.35), C.steel);
    for (const x of [-3.2, 0, 3.2]) bar(head, x, yc - 1.1, dir * -0.1, x, yc, dir * (f - 0.35), 0.06, C.steel);
  }
  return { base, grounds: gr, head, headY: H + 0.3, pit: false, fenceR: 48 };
}

/** Yansıtıcı yaprağı ArchBatch'e (köşe rengiyle). */
function b2push(b: B, g: THREE.BufferGeometry, color: number): void {
  b.push(g, color, SURF.metal);
}

// ------------------------------------------------------------------ Chain Home

/** Chain Home: üç 110 m'lik çelik verici kule (üç çıkma platform, aralarında perde anten telleri), iki 73 m'lik ahşap alıcı kule. */
function chainHome(): RadarRig {
  const b = new ArchBatch();
  const S = C.galv;
  const TX: [number, number][] = [[-45, -48], [0, -48], [45, -48]];
  for (const [x, z] of TX) {
    latticeTower(b, x, z, 110, 4.4, 1.3, 12, 0.32, S);
    // Çıkma platformlar: 15, 61 ve 107 m (ızgara çerçeve, ince döşeme)
    for (const [y, w, d] of [[15, 13, 5], [61, 12, 4.5], [107, 11, 4]] as const) {
      frameBox(b, x - w / 2, x + w / 2, y - 0.6, y, z - d / 2, z + d / 2, 0.14, S, false, true);
      A(b, BOX, w, 0.06, d, x, y, z, 0x6f7376, SURF.metal);
    }
  }
  // Perde anten telleri: komşu kulelerin platformları arasında
  for (let i = 0; i < TX.length - 1; i++) {
    const [ax, az] = TX[i];
    const [bx] = TX[i + 1];
    for (const y of [106, 98, 90, 60, 52]) bar(b, ax + 5, y, az, bx - 5, y - 1.2, az, 0.05, 0x2e2e2c);
    for (const t of [0.25, 0.5, 0.75]) {
      const x = ax + 5 + (bx - ax - 10) * t;
      bar(b, x, 106, az, x, 52, az, 0.03, 0x2e2e2c);
    }
  }
  // Ahşap alıcı kuleler: dar, sık kuşaklı; tepede ve ortada çapraz kollar
  for (const [x, z] of [[-40, 46], [40, 46]] as const) {
    latticeTower(b, x, z, 73, 3.4, 1.1, 9, 0.38, C.timber, SURF.wood);
    for (const y of [72, 46]) {
      A(b, BOXC, 9, 0.25, 0.25, x, y, z, C.timber, SURF.wood);
      A(b, BOXC, 0.25, 0.25, 9, x, y, z, C.timber, SURF.wood);
    }
  }
  // Ortada alıcı binası: beton, toprak setli
  const gr = new ArchBatch();
  A(gr, BOX, 12, 3.2, 8, 0, 0, 0, C.concrete, SURF.concrete);
  A(gr, BOX, 12.6, 0.4, 8.6, 0, 3.2, 0, C.concreteOld, SURF.concrete);
  for (const s of [-1, 1]) A(gr, BOX, 15, 2.6, 2.5, 0, 0, s * 6, C.turf, SURF.grass);
  return { base: b, grounds: gr, head: null, headY: 0, pit: false, fenceR: 74 };
}

const BUILDERS: Record<RadarSetId, () => RadarRig> = {
  freya, chainhome: chainHome, scr270, type7, wassermann, mew,
};

/** Sistemin modeli (her çağrıda yeni). */
export function radarRig(set: RadarSetId): RadarRig {
  return BUILDERS[set]();
}
