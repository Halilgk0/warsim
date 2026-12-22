// Araçlı uçaksavarların kodla kurulan modelleri: Düşük kalitede ve Blender modeli inene dek. Ölçüler gerçek araçtan (Blender
// modellerini kuranların planları: scratchpad arac/cikti/<araç>/plan.md, ve yaygın kaynaklar); ayrıntı az, biçim ve renk doğru.
// Eksenler Blender modeliyle aynı: köken taretin (silah kaidesinin) dönüş ekseni, +z ileri, +x aracın solu, y yerden.
// Dört parça: gövde (base), dönen kısım (yaw), beşik (pitch: pitchG'nin ekseninde), geri tepen namlular (recoil).
import * as THREE from 'three';
import { SURF, type ArchBatch, type Surf } from './arch';
import { AA_WEAPONS, type AAWeaponId } from '../sim/structures/airDefense';

type B = ArchBatch;
type V3 = THREE.Vector3;

const BOX = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
const BOXC = new THREE.BoxGeometry(1, 1, 1);
/** Dikey silindir, tabanı y = 0'da (yarıçap 1, boy 1). */
const CYV = new THREE.CylinderGeometry(1, 1, 1, 14).translate(0, 0.5, 0);
/** x ekseninde ortalanmış silindir (teker, makara). */
const CYX = new THREE.CylinderGeometry(1, 1, 1, 12).rotateZ(Math.PI / 2);
/** z boyunca 0…1 uzanan silindir (namlu). */
const CYZ = new THREE.CylinderGeometry(1, 1, 1, 8).rotateX(Math.PI / 2).translate(0, 0, 0.5);
const SPH = new THREE.SphereGeometry(1, 14, 10);

const D = 0x3c3e41;
const RUB = 0x2a2a29;
const TRK = 0x3a3733;
const WOOD = 0x6b5a3c;
const BRASS = 0x8a7440;
const GLASS = 0x4d5a63;
const M = SURF.metal;

const box = (b: B, w: number, h: number, d: number, x: number, y: number, z: number, c: number, ry = 0, s: Surf = M) => b.add(BOX, w, h, d, x, y, z, ry, c, s);
const boxc = (b: B, w: number, h: number, d: number, x: number, y: number, z: number, c: number, ry = 0) => b.add(BOXC, w, h, d, x, y, z, ry, c, M);
const cyl = (b: B, r: number, h: number, x: number, y: number, z: number, c: number) => b.add(CYV, r, h, r, x, y, z, 0, c, M);
const drumX = (b: B, r: number, w: number, x: number, y: number, z: number, c: number) => b.add(CYX, w, r, r, x, y, z, 0, c, M);
const tubeZ = (b: B, r: number, len: number, x: number, y: number, z: number, c = D) => b.add(CYZ, r, r, len, x, y, z, 0, c, M);
const ball = (b: B, rx: number, ry: number, rz: number, x: number, y: number, z: number, c: number) => b.add(SPH, rx, ry, rz, x, y, z, 0, c, M);

/** a'dan b'ye kare kesitli çubuk. */
const _q = new THREE.Quaternion();
const _d = new THREE.Vector3();
const _u = new THREE.Vector3(0, 1, 0);
function rod(b: B, ax: number, ay: number, az: number, bx: number, by: number, bz: number, w: number, c = D): void {
  _d.set(bx - ax, by - ay, bz - az);
  const len = _d.length();
  const g = BOXC.clone().scale(w, len, w).applyQuaternion(_q.setFromUnitVectors(_u, _d.normalize()));
  b.push(g.translate((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2), c, M);
}

/**
 * Dışbükey kesitin uzatılmışı. axis 'x': kesit (z, y), x0…x1 arası (yandan görünüş: gövde, kaput, eğik ön levha); axis 'z': kesit
 * (x, y), z0…z1 arası (önden görünüş: eğik yanlı gövde, taret). Yüzler dışa döner (ağırlık merkezine göre).
 */
function prism(pts: [number, number][], a0: number, a1: number, axis: 'x' | 'z' = 'x'): THREE.BufferGeometry {
  const P = (u: number, v: number, a: number): [number, number, number] => (axis === 'x' ? [a, v, u] : [u, v, a]);
  const tris: [number, number, number][][] = [];
  const n = pts.length;
  for (let i = 1; i < n - 1; i++) {
    tris.push([P(...pts[0], a1), P(...pts[i], a1), P(...pts[i + 1], a1)]);
    tris.push([P(...pts[0], a0), P(...pts[i], a0), P(...pts[i + 1], a0)]);
  }
  for (let i = 0; i < n; i++) {
    const p = pts[i];
    const q = pts[(i + 1) % n];
    tris.push([P(...p, a0), P(...p, a1), P(...q, a1)], [P(...p, a0), P(...q, a1), P(...q, a0)]);
  }
  let cu = 0;
  let cv = 0;
  for (const [u, v] of pts) {
    cu += u / n;
    cv += v / n;
  }
  const C = new THREE.Vector3(...P(cu, cv, (a0 + a1) / 2));
  const pos: number[] = [];
  const A = new THREE.Vector3();
  const Bv = new THREE.Vector3();
  const Cv = new THREE.Vector3();
  const N = new THREE.Vector3();
  const T = new THREE.Vector3();
  for (const t of tris) {
    A.set(...t[0]);
    Bv.set(...t[1]);
    Cv.set(...t[2]);
    N.subVectors(Bv, A).cross(T.subVectors(Cv, A));
    T.copy(A).add(Bv).add(Cv).multiplyScalar(1 / 3).sub(C);
    if (N.dot(T) < 0) pos.push(...t[0], ...t[2], ...t[1]);
    else pos.push(...t[0], ...t[1], ...t[2]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}
const side = (b: B, pts: [number, number][], x0: number, x1: number, c: number, s: Surf = M) => b.push(prism(pts, x0, x1, 'x'), c, s);
const front = (b: B, pts: [number, number][], z0: number, z1: number, c: number, s: Surf = M) => b.push(prism(pts, z0, z1, 'z'), c, s);

/** Lastikli teker (iki yanda simetrik çağrılır): lastik, jant, göbek. */
function tyre(b: B, r: number, w: number, x: number, y: number, z: number, P: number): void {
  drumX(b, r, w, x, y, z, RUB);
  drumX(b, r * 0.62, w + 0.02, x, y, z, P);
  drumX(b, r * 0.22, w + 0.06, x, y, z, D);
}

/** Palet takımı (bir yan): palet halkası, yol tekerleri, ön/arka dişli ve avara. */
function trackRun(b: B, x: number, w: number, yTop: number, wheels: number[], rw: number, yw: number, sprocket: [number, number, number], idler: [number, number, number], P: number): void {
  const [zs, ys, rs] = sprocket;
  const [zi, yi, ri] = idler;
  // Palet halkası (dışbükey kesit): arka ve ön makaranın dış ucu, yerdeki alt kol, üstte düz dönüş kolu
  const [fz, fy, fr] = zs > zi ? sprocket : idler;
  const [bz, by, br] = zs > zi ? idler : sprocket;
  const zMin = Math.min(...wheels);
  const zMax = Math.max(...wheels);
  const top = Math.max(yTop, fy + fr, by + br);
  side(b, [[bz - br, by], [zMin, 0.03], [zMax, 0.03], [fz + fr, fy], [fz, top], [bz, top]], x - w / 2, x + w / 2, TRK);
  for (const z of wheels) {
    drumX(b, rw, w * 0.9, x, yw, z, RUB);
    drumX(b, rw * 0.7, w + 0.04, x, yw, z, P);
  }
  drumX(b, rs, w * 0.7, x, ys, zs, D);
  drumX(b, ri, w * 0.7, x, yi, zi, D);
}

/** İki yana ayna: f(s) s = 1 sol (+x), -1 sağ. */
const both = (f: (s: number) => void) => {
  f(1);
  f(-1);
};

/** Ağır makineli (M2, KPV, DŞK) gövdesi beşikte: kutu gövde, arkada tutamak; namlu recoil'de. */
function hmgBody(pb: B, t: V3, len: number, w: number): void {
  boxc(pb, w, w * 1.3, len, t.x, t.y, -len * 0.45, D);
  boxc(pb, w * 0.7, w * 0.5, 0.12, t.x, t.y, -len * 0.95, D);
}
/** Namlular: ucuna kadar (beşik eksenine göre z0'dan), ağızlık. */
function barrels(rb: B, tips: V3[], z0: number, r: number, brake = 1.6): void {
  for (const t of tips) {
    tubeZ(rb, r, t.z - z0 - 0.12, t.x, t.y, z0);
    tubeZ(rb, r * brake, 0.12, t.x, t.y, t.z - 0.12);
  }
}

/** M3 yarı paletli (M13, M16): TM 9-710 ölçüleri, dönüş ekseni boji merkezinin 0,36 m gerisinde. */
function m3(b: B, P: number): void {
  const o = 0.36;
  box(b, 0.9, 0.2, 5.9, 0, 0.5, 1.9, D);
  both((s) => {
    tyre(b, 0.49, 0.22, s * 0.81, 0.49, 3.442 + o, P);
    trackRun(b, s * 0.81, 0.305, 0.9, [-0.565, -0.235, 0.235, 0.565].map((z) => z + o), 0.135, 0.2, [1.0 + o, 0.62, 0.3], [-1.01 + o, 0.6, 0.28], P);
    // Arka bölme yan duvarı, katlanıp dışa sarkan levha, kabin yanı ve kapı
    box(b, 0.05, 0.62, 2.86, s * 0.94, 1.05, 0.15, P);
    box(b, 0.03, 0.28, 1.6, s * 0.985, 1.37, 0.1, P);
    box(b, 0.05, 0.95, 0.89, s * 0.94, 1.05, 2.03, P);
    // Ön çamurluk, far
    side(b, [[3.05 + o, 1.02], [3.28 + o, 1.16], [4.3 + o, 1.16], [4.45 + o, 1.0]], s > 0 ? 0.55 : -1.0, s > 0 ? 1.0 : -0.55, P);
    b.add(CYZ, 0.09, 0.09, 0.12, s * 0.72, 1.28, 3.95 + o, 0, D, M);
    // Benzin bidonu kaput yanında
    box(b, 0.12, 0.42, 0.3, s * 0.6, 1.18, 2.95 + o, P);
  });
  box(b, 1.93, 0.08, 2.86, 0, 0.94, 0.15, D);
  box(b, 1.93, 0.72, 0.05, 0, 0.95, -1.28, P);
  // Arka bölmede yakıt depoları, yedek mermi sandıkları
  both((s) => box(b, 0.45, 0.5, 0.4, s * 0.68, 1.0, 1.3, P));
  for (let k = 0; k < 3; k++) box(b, 0.3, 0.3, 0.26, -0.7 + k * 0.03, 1.0 + k * 0.3, -1.0, P);
  // Kabin: ön cam zırhı (kaldırılmış), koltuklar, direksiyon
  box(b, 1.82, 0.6, 0.05, 0, 1.05, 2.45, P);
  // Ön cam: boyalı çerçeve, iki cam; zırh kapağı kaputa yatık değil, camın önünde kalkık (görüş yarıkları)
  box(b, 1.82, 0.05, 0.06, 0, 2.05, 2.45, P);
  both((s) => box(b, 0.05, 0.42, 0.06, s * 0.89, 1.63, 2.45, P));
  both((s) => box(b, 0.8, 0.36, 0.02, s * 0.44, 1.66, 2.43, GLASS));
  box(b, 0.05, 0.42, 0.06, 0, 1.63, 2.45, P);
  box(b, 1.82, 0.28, 0.04, 0, 1.65, 2.5, P);
  both((s) => box(b, 0.36, 0.03, 0.02, s * 0.44, 1.83, 2.53, D));
  both((s) => box(b, 0.5, 0.4, 0.45, s * 0.45, 1.0, 1.85, D));
  // Kaput, radyatör zırhı (panjurlar), tampon, vinç
  side(b, [[2.47 + o - 0.36, 1.02], [2.47 + o - 0.36, 1.63], [4.03 + o - 0.36, 1.56], [4.03 + o - 0.36, 1.02]], -0.52, 0.52, P);
  box(b, 0.98, 0.72, 0.06, 0, 0.86, 4.06, P);
  for (let k = 0; k < 5; k++) box(b, 0.9, 0.03, 0.02, 0, 0.98 + k * 0.11, 4.1, D);
  box(b, 1.95, 0.23, 0.18, 0, 0.82, 4.75, P);
  drumX(b, 0.13, 0.7, 0, 0.93, 4.92, D);
}

/** BTR-152 (A, D): üç akslı zırhlı gövde, üstü açık; dönüş ekseni bölmenin ortasında. */
function btr152(b: B, P: number): void {
  box(b, 0.9, 0.2, 6.2, 0, 0.45, -0.1, D);
  both((s) => {
    for (const z of [2.25, -0.985, -2.091]) tyre(b, 0.52, 0.245, s * 0.83, 0.52, z, P);
    // Yan gövde: alt kısım düz, üst kısım hafif içe yatık; kapı, mazgallar
    box(b, 0.06, 0.64, 6.15, s * 1.07, 0.62, -0.47, P);
    b.push(prism([[s * 1.1, 1.25], [s * 1.04, 1.25], [s * 0.91, 2.02], [s * 0.97, 2.02]], -3.07, 0.92, 'z'), P, M);
    box(b, 0.04, 0.55, 0.8, s * 1.11, 1.3, 0.71, P);
    for (const z of [-0.5, -1.4, -2.3]) box(b, 0.03, 0.1, 0.18, s * 1.02, 1.7, z, D);
    // Çamurluklar
    side(b, [[1.65, 1.0], [1.85, 1.2], [2.75, 1.2], [3.0, 0.95]], s > 0 ? 0.45 : -1.12, s > 0 ? 1.12 : -0.45, P);
  });
  // Kaput ve radyatör zırhı, ön cam (zırh kapakları kalkık), tampon
  side(b, [[0.92, 0.62], [3.1, 0.62], [3.1, 0.75], [2.73, 1.36], [1.275, 1.57], [0.92, 1.99]], -0.9, 0.9, P);
  for (let k = 0; k < 4; k++) box(b, 0.9, 0.03, 0.02, 0, 0.82 + k * 0.12, 3.02 - k * 0.07, D);
  box(b, 1.5, 0.05, 0.5, 0, 1.99, 0.75, P);
  box(b, 2.0, 0.2, 0.15, 0, 0.6, 3.15, D);
  // Arka levha, kapı, yedek teker; bölmede taban, oturak sıraları
  box(b, 1.75, 1.4, 0.06, 0, 0.62, -3.07, P);
  b.add(CYZ, 0.5, 0.5, 0.25, 0, 1.25, -3.4, 0, RUB, M);
  b.add(CYZ, 0.3, 0.3, 0.27, 0, 1.25, -3.41, 0, P, M);
  box(b, 1.95, 0.06, 3.9, 0, 0.98, -1.1, D);
  both((s) => box(b, 0.35, 0.4, 2.6, s * 0.75, 1.0, -1.6, WOOD, 0, SURF.wood));
}

/** Panzer IV şasisi (Wirbelwind, Ostwind II, Kugelblitz): 8 yol tekeri (4 boji), 4 dönüş makarası, eteksiz. */
function pz4(b: B, P: number, axisZ: number): void {
  const o = -axisZ;
  both((s) => {
    const wz = [-1.67, -1.12, -0.6, -0.05, 0.47, 1.02, 1.54, 2.09].map((z) => z + o - 0.2);
    trackRun(b, s * 1.24, 0.4, 0.98, wz, 0.235, 0.29, [2.62 + o, 0.62, 0.33], [-2.72 + o, 0.55, 0.3], P);
    for (let k = 0; k < 4; k++) drumX(b, 0.1, 0.25, s * 1.24, 0.97, -1.8 + k * 1.15 + o, RUB);
    // Çamurluk
    box(b, 0.5, 0.04, 5.6, s * 1.22, 1.05, 0.1 + o, P);
  });
  // Alt gövde, üst yapı, ön levha (sürücü görüş kapağı, makineli yuvası), motor güvertesi ve izgaralar
  side(b, [[-2.85 + o, 0.5], [2.4 + o, 0.5], [2.85 + o, 1.0], [2.82 + o, 1.25], [-2.85 + o, 1.25]], -0.95, 0.95, P);
  box(b, 2.88, 0.72, 4.0, 0, 1.25, 0.55 + o, P);
  box(b, 2.88, 0.45, 1.6, 0, 1.25, -2.0 + o, P);
  box(b, 1.0, 0.12, 0.05, 0.4, 1.68, 2.56 + o, D);
  b.add(CYZ, 0.08, 0.08, 0.1, -0.5, 1.6, 2.55 + o, 0, D, M);
  for (let k = 0; k < 4; k++) box(b, 1.0, 0.03, 0.1, 0, 1.71, -2.4 + k * 0.25 + o, D);
  box(b, 0.25, 0.08, 1.6, 0.95, 1.7, -1.9 + o, D);
  // Yan kutular, yedek palet baklaları, kriko, egzoz
  box(b, 0.35, 0.3, 0.9, 1.18, 1.25, -1.6 + o, P);
  for (let k = 0; k < 5; k++) box(b, 0.36, 0.06, 0.14, 0, 1.6 + k * 0.004, 2.68 - k * 0.15 + o, TRK);
  b.add(CYZ, 0.09, 0.09, 0.5, -0.35, 0.95, -2.95 + o, 0, 0x4a3e34, M);
}

/** M24 Chaffee'den uzatılmış şasi (M19A1): kule arkada (eksen arkadaki boşlukta), 5 çift yol tekeri. */
function m24(b: B, P: number): void {
  both((s) => {
    trackRun(b, s * 1.219, 0.406, 0.86, [2.96, 2.185, 1.41, 0.635, -0.14], 0.325, 0.36, [3.45, 0.62, 0.34], [-0.84, 0.56, 0.29], P);
    for (const z of [2.6, 1.8, 1.0, 0.2]) drumX(b, 0.115, 0.3, s * 1.219, 0.79, z, RUB);
    box(b, 0.06, 0.26, 5.1, s * 1.37, 1.24, 1.4, P);
  });
  side(b, [[-1.17, 0.45], [3.6, 0.45], [3.97, 0.95], [3.62, 1.5], [-1.17, 1.5]], -0.98, 0.98, P);
  box(b, 2.74, 0.26, 5.1, 0, 1.24, 1.4, P);
  // Motor güvertesi ızgaraları (ortada), sürücü kapakları önde, far ve alet çerçevesi
  for (let k = 0; k < 5; k++) box(b, 1.6, 0.03, 0.12, 0, 1.5, 1.2 + k * 0.28, D);
  both((s) => {
    cyl(b, 0.28, 0.06, s * 0.6, 1.5, 3.2, P);
    b.add(CYZ, 0.09, 0.09, 0.12, s * 1.05, 1.42, 3.75, 0, D, M);
  });
  box(b, 1.2, 0.3, 0.05, 0, 0.95, 3.85, WOOD, 0, SURF.wood);
}

/** M41 Walker Bulldog şasisi (M42): eksen ortada, 5 çift yol tekeri, 3 dönüş makarası. */
function m41(b: B, P: number): void {
  both((s) => {
    trackRun(b, s * 1.31, 0.53, 0.95, [-2.15, -1.12, -0.09, 0.94, 1.97], 0.33, 0.38, [-2.6, 0.62, 0.34], [2.85, 0.55, 0.3], P);
    for (const z of [-1.6, 0.4, 1.5]) drumX(b, 0.11, 0.35, s * 1.31, 0.88, z, RUB);
    box(b, 0.6, 0.05, 5.6, s * 1.32, 1.08, 0.15, P);
  });
  side(b, [[-2.95, 0.48], [2.6, 0.48], [3.1, 0.95], [2.65, 1.62], [-2.95, 1.62]], -1.05, 1.05, P);
  box(b, 3.0, 0.5, 5.4, 0, 1.12, 0.0, P);
  for (let k = 0; k < 6; k++) box(b, 2.2, 0.03, 0.14, 0, 1.62, -2.6 + k * 0.28, D);
  both((s) => b.add(CYZ, 0.1, 0.1, 0.12, s * 1.1, 1.45, 2.95, 0, D, M));
  // Sürücü kapağı solda, motor egzozu arkada
  cyl(b, 0.3, 0.06, 0.6, 1.62, 2.0, P);
}

/** M113 (M163): yüzer gövde, yan yüzdürme kutuları, ön eğik levhada trim kapağı; eksen arka levhadan 1,80 m önde. */
function m113(b: B, P: number): void {
  both((s) => {
    trackRun(b, s * 1.08, 0.381, 0.74, [-0.89, -0.223, 0.444, 1.111, 1.777], 0.305, 0.35, [2.444, 0.5, 0.25], [-1.5, 0.46, 0.25], P);
    box(b, 0.16, 0.92, 3.3, s * 1.35, 0.85, -0.05, P);
    box(b, 0.04, 0.22, 3.9, s * 1.29, 0.62, 0.25, RUB);
  });
  side(b, [[-1.82, 0.45], [2.35, 0.41], [2.75, 0.84], [1.76, 1.83], [-1.7, 1.83]], -0.86, 0.86, P);
  side(b, [[-1.82, 0.8], [2.6, 0.8], [2.75, 0.84], [1.76, 1.83], [-1.7, 1.83]], -1.27, 1.27, P);
  // Trim kapağı (ön levhada yüzdürme), farlar, sürücü kapağı solda önde, egzoz sağda
  side(b, [[1.85, 1.68], [2.72, 0.86], [2.86, 0.9], [2.0, 1.78]], -1.1, 1.1, P);
  both((s) => box(b, 0.28, 0.18, 0.2, s * 1.05, 1.62, 1.9, D));
  cyl(b, 0.3, 0.06, 0.75, 1.83, 1.2, P);
  b.add(CYZ, 0.07, 0.07, 0.4, -0.85, 1.85, 1.0, 0, D, M);
  for (let k = 0; k < 4; k++) box(b, 0.7, 0.025, 0.08, 0.1, 1.84, 1.2 + k * 0.14, D);
  // Arka rampa, bidonlar, yatak rulosu
  box(b, 1.8, 1.2, 0.05, 0, 0.55, -1.84, P);
  both((s) => box(b, 0.15, 0.45, 0.3, s * 1.1, 0.95, -1.9, P));
  b.add(CYZ, 0.12, 0.12, 2.2, -1.15, 1.95, -1.4, 0, 0x55573c, SURF.wood);
}

/** BTR-D (BTR-ZD): alçak alüminyum gövde, 6 küçük yol tekeri; ZU-23-2 tavanın arkasındaki kaidede. */
function btrd(b: B, P: number): void {
  both((s) => {
    trackRun(b, s * 1.04, 0.32, 0.62, [-1.95, -1.15, -0.35, 0.45, 1.25, 2.05], 0.22, 0.27, [-2.45, 0.42, 0.24], [3.25, 0.45, 0.22], P);
    box(b, 0.5, 0.04, 5.6, s * 1.08, 0.78, 0.6, P);
  });
  side(b, [[-2.45, 0.38], [3.0, 0.38], [3.55, 0.7], [2.6, 1.2], [-2.45, 1.2]], -1.3, 1.3, P);
  // Kabin (önde yükselti), kapaklar, el tutamakları
  box(b, 1.8, 0.35, 1.6, 0, 1.2, 1.7, P);
  for (const x of [-0.5, 0.5]) cyl(b, 0.25, 0.05, x, 1.55, 1.9, P);
  both((s) => box(b, 0.04, 0.04, 3.0, s * 1.25, 1.25, 0.2, D));
  // Kaide: ZU-23-2'nin oturduğu yükselti
  cyl(b, 0.75, 0.12, 0, 1.2, 0, D);
}

/** ZSU-57-2 (T-54'ten hafifletilmiş): 4 büyük yol tekeri, ince zırh; büyük açık taret. */
function zsu57(b: B, P: number): void {
  both((s) => {
    trackRun(b, s * 1.36, 0.58, 0.92, [-2.05, -0.75, 0.55, 1.85], 0.41, 0.41, [-2.95, 0.55, 0.34], [3.05, 0.55, 0.32], P);
    box(b, 0.62, 0.04, 6.1, s * 1.38, 1.0, 0.1, P);
    // Çamurluk kutuları, yakıt depoları
    box(b, 0.5, 0.38, 1.5, s * 1.38, 1.04, 1.9, P);
  });
  side(b, [[-3.1, 0.45], [2.8, 0.45], [3.25, 0.95], [2.55, 1.6], [-3.1, 1.6]], -1.08, 1.08, P);
  box(b, 3.25, 0.45, 5.2, 0, 1.15, -0.25, P);
  for (let k = 0; k < 5; k++) box(b, 1.8, 0.03, 0.14, 0, 1.6, -2.7 + k * 0.28, D);
  both((s) => b.add(CYZ, 0.1, 0.1, 0.12, s * 0.75, 1.45, 3.05, 0, D, M));
  // Sürücü kapağı solda önde
  cyl(b, 0.3, 0.06, 0.6, 1.6, 2.2, P);
}

/** GM-575 (ZSU-23-4M2): 6 yol tekeri, düz güverte, geniş alçak taret. */
function gm575(b: B, P: number): void {
  both((s) => {
    trackRun(b, s * 1.25, 0.38, 0.82, [-2.1, -1.2, -0.3, 0.6, 1.5, 2.4], 0.3, 0.33, [-2.65, 0.52, 0.28], [2.9, 0.52, 0.26], P);
    box(b, 0.45, 0.04, 5.8, s * 1.32, 0.95, 0.15, P);
    box(b, 0.45, 0.32, 1.2, s * 1.32, 0.99, 2.1, P);
  });
  side(b, [[-2.95, 0.45], [2.75, 0.45], [3.3, 0.88], [2.8, 1.5], [-2.95, 1.5]], -1.05, 1.05, P);
  box(b, 3.1, 0.4, 5.4, 0, 1.1, 0.0, P);
  for (let k = 0; k < 4; k++) box(b, 1.6, 0.03, 0.12, 0, 1.5, -2.6 + k * 0.26, D);
  both((s) => b.add(CYZ, 0.09, 0.09, 0.12, s * 1.0, 1.35, 3.12, 0, D, M));
  cyl(b, 0.28, 0.05, 0.65, 1.5, 2.3, P);
}

/** Panzer I Ausf. A (Flakpanzer I): üst yapısı kaldırılmış, platformlu küçük gövde; 4 yol tekeri ve büyük arka avara. */
function pz1(b: B, P: number): void {
  both((s) => {
    trackRun(b, s * 0.92, 0.28, 0.72, [-1.0, -0.35, 0.3, 0.95], 0.26, 0.29, [1.75, 0.6, 0.25], [-1.75, 0.38, 0.34], P);
    for (const z of [-0.6, 0.15, 0.9]) drumX(b, 0.08, 0.2, s * 0.92, 0.72, z, RUB);
    box(b, 0.3, 0.03, 3.6, s * 0.95, 0.85, 0.15, P);
  });
  side(b, [[-1.95, 0.42], [1.7, 0.42], [2.05, 0.78], [1.75, 1.15], [-1.95, 1.15]], -0.76, 0.76, P);
  box(b, 2.06, 0.08, 3.0, 0, 1.15, -0.2, D);
  // Platformun katlanır yan kenarları (açık), sürücü kapağı önde
  both((s) => box(b, 0.04, 0.3, 2.6, s * 1.05, 1.0, -0.2, P));
  box(b, 0.7, 0.25, 0.5, 0.15, 1.15, 1.5, P);
}

/** Sd.Kfz. 6 (5 t çekici, 6/2): ön tekerler, uzun paletler, arkada geniş platform. */
function sdkfz6(b: B, P: number): void {
  both((s) => {
    tyre(b, 0.46, 0.2, s * 0.85, 0.46, 3.55, P);
    trackRun(b, s * 0.83, 0.28, 0.92, [-1.6, -1.1, -0.6, -0.1, 0.4, 0.9, 1.4], 0.3, 0.33, [1.95, 0.62, 0.3], [-2.05, 0.55, 0.28], P);
    // Platformun katlanmış yan kenarları (yatay, dışa açık: mürettebatın durduğu yer)
    box(b, 0.55, 0.04, 3.4, s * 1.4, 1.35, -0.2, WOOD, 0, SURF.wood);
    side(b, [[2.6, 1.0], [2.8, 1.1], [4.1, 1.1], [4.25, 0.95]], s > 0 ? 0.5 : -1.05, s > 0 ? 1.05 : -0.5, P);
  });
  box(b, 0.85, 0.22, 6.4, 0, 0.55, 0.9, D);
  box(b, 2.2, 0.1, 3.6, 0, 1.25, -0.2, WOOD, 0, SURF.wood);
  // Kabin (açık, brandasız), kaput, radyatör
  box(b, 2.0, 0.45, 1.1, 0, 1.0, 2.1, P);
  box(b, 1.9, 0.35, 0.05, 0, 1.45, 2.65, GLASS);
  side(b, [[2.65, 1.0], [2.65, 1.6], [4.2, 1.5], [4.3, 1.0]], -0.55, 0.55, P);
  box(b, 0.95, 0.55, 0.05, 0, 0.95, 4.3, D);
  both((s) => b.add(CYZ, 0.1, 0.1, 0.12, s * 0.6, 1.25, 4.3, 0, D, M));
}

/** Sd.Kfz. 251 Ausf. D: eğik levhalı zırhlı yarı paletli; bölme üstü açık. */
function sdkfz251(b: B, P: number): void {
  both((s) => {
    tyre(b, 0.45, 0.2, s * 0.8, 0.45, 2.85, P);
    trackRun(b, s * 0.82, 0.28, 0.82, [-1.9, -1.4, -0.9, -0.4, 0.1, 0.6, 1.1], 0.28, 0.3, [1.55, 0.6, 0.28], [-2.3, 0.52, 0.27], P);
    // Eğik yan levhalar (alt içe, üst dışa) ve kapaklı yan kutular
    b.push(prism([[s * 0.98, 0.75], [s * 0.9, 0.75], [s * 0.95, 1.2], [s * 1.04, 1.2]], -2.6, 1.9, 'z'), P, M);
    b.push(prism([[s * 1.04, 1.2], [s * 0.96, 1.2], [s * 0.86, 1.75], [s * 0.93, 1.75]], -2.6, 1.0, 'z'), P, M);
    box(b, 0.12, 0.3, 1.2, s * 1.04, 1.0, -0.8, P);
  });
  // Burun (motor), eğik ön levha, sürücü görüş kapakları, arka kapılar
  side(b, [[1.9, 0.75], [3.05, 0.75], [3.15, 1.05], [2.3, 1.48], [1.0, 1.72], [1.0, 0.75]], -0.88, 0.88, P);
  box(b, 1.75, 0.08, 3.5, 0, 0.82, -0.85, D);
  box(b, 1.8, 1.0, 0.06, 0, 0.75, -2.6, P);
  both((s) => box(b, 0.3, 0.07, 0.04, s * 0.3, 1.62, 1.1, D));
}

/** GAZ-MM kamyonu (72-K): kabin, kaput, ahşap kasa; top kasanın ortasında. */
function gazmm(b: B, P: number): void {
  box(b, 0.8, 0.18, 5.1, 0, 0.55, 0.7, D);
  both((s) => {
    tyre(b, 0.42, 0.17, s * 0.8, 0.42, 2.95, P);
    tyre(b, 0.42, 0.34, s * 0.78, 0.42, -0.25, P);
    // Çamurluklar
    side(b, [[2.4, 0.82], [2.6, 0.98], [3.3, 0.98], [3.45, 0.75]], s > 0 ? 0.45 : -1.0, s > 0 ? 1.0 : -0.45, P);
    box(b, 0.04, 0.5, 2.8, s * 1.0, 1.0, -0.2, WOOD, 0, SURF.wood);
  });
  box(b, 2.04, 0.06, 2.8, 0, 0.95, -0.2, WOOD, 0, SURF.wood);
  box(b, 2.04, 0.5, 0.04, 0, 1.0, -1.6, WOOD, 0, SURF.wood);
  box(b, 2.04, 0.5, 0.04, 0, 1.0, 1.2, WOOD, 0, SURF.wood);
  // Kabin (ahşap çerçeveli sac), ön cam, kaput, radyatör ızgarası, farlar
  box(b, 1.5, 1.0, 1.0, 0, 0.95, 1.75, P);
  box(b, 1.55, 0.06, 1.1, 0, 1.95, 1.75, P);
  box(b, 1.3, 0.35, 0.04, 0, 1.5, 2.26, GLASS);
  side(b, [[2.25, 0.85], [2.25, 1.45], [3.35, 1.38], [3.4, 0.85]], -0.4, 0.4, P);
  box(b, 0.7, 0.5, 0.05, 0, 0.88, 3.42, D);
  both((s) => b.add(CYZ, 0.09, 0.09, 0.12, s * 0.55, 1.15, 3.3, 0, D, M));
}

/** Kodla kurulan model: gövde, dönen kısım, beşik, namlular. tips: beşik eksenine göre namlu uçları (Blender ölçüsü ya da tahmin). */
export function vehicleCode(w: AAWeaponId, P: number, base: B, yb: B, pb: B, rb: B, pivot: V3, tips: V3[]): void {
  const py = pivot.y;
  switch (w) {
    case 'm13':
    case 'm16': {
      m3(base, P);
      cyl(base, 0.4, 0.4, 0, 0.98, 0, D);
      cyl(base, 0.55, 0.26, 0, 1.36, 0, P);
      // Döner tabla, yan çerçeveler, zırh kalkanı ve kanatları, koltuk, şarj motoru
      cyl(yb, 0.62, 0.08, 0, 1.62, 0, P);
      both((s) => {
        box(yb, 0.08, py - 1.6, 0.7, s * 0.42, 1.68, 0.0, P);
        box(yb, 0.45, 0.55, 0.03, s * 0.62, 1.7, 0.32, P, s * 0.5);
      });
      box(yb, 0.75, 0.6, 0.03, 0, 1.7, 0.42, P);
      box(yb, 0.4, 0.08, 0.35, 0, 1.92, -0.5, D);
      box(yb, 0.35, 0.3, 0.4, 0.55, 1.7, -0.35, P);
      // Beşik: muylu tamburları, makineliler, mermi kutuları (dışta), refleks nişangâh
      both((s) => drumX(pb, 0.36, 0.12, s * 0.3, 0, 0, P));
      for (const t of tips) {
        hmgBody(pb, t, 0.65, 0.11);
        boxc(pb, 0.26, 0.5, 0.3, t.x + Math.sign(t.x || 1) * 0.2, t.y - 0.05, -0.3, P);
      }
      boxc(pb, 0.12, 0.14, 0.12, 0, 0.38, 0.0, D);
      barrels(rb, tips, 0.1, 0.022);
      break;
    }
    case 'btr152a':
    case 'btr152d': {
      btr152(base, P);
      cyl(base, 0.28, 0.45, 0, 0.98, 0, D);
      // Dönen sütun, mermi kutuları, nişancı oturağı, el çarkları, koruma çemberi
      cyl(yb, 0.22, py - 1.45, 0, 1.43, 0, P);
      both((s) => box(yb, 0.3, 0.45, 0.55, s * 0.5, 1.5, -0.05, P));
      box(yb, 0.4, 0.06, 0.35, 0, 1.75, -0.75, D);
      rod(yb, 0, 1.45, -0.2, 0, 1.75, -0.7, 0.05);
      both((s) => drumX(yb, 0.12, 0.03, s * 0.35, py - 0.25, -0.45, D));
      for (let k = 0; k < 10; k++) {
        const a0 = Math.PI * (0.15 + k * 0.07);
        const a1 = Math.PI * (0.15 + (k + 1) * 0.07);
        rod(yb, Math.cos(a0) * 0.85, py - 0.3, -Math.sin(a0) * 0.85, Math.cos(a1) * 0.85, py - 0.3, -Math.sin(a1) * 0.85, 0.035);
      }
      boxc(pb, Math.max(0.4, Math.abs(tips[0]?.x ?? 0) * 2 + 0.2), 0.2, 0.7, 0, 0, -0.1, P);
      for (const t of tips) hmgBody(pb, t, 0.9, 0.12);
      boxc(pb, 0.08, 0.2, 0.08, 0, 0.32, 0.1, D);
      barrels(rb, tips, 0.25, 0.03, 1.5);
      break;
    }
    case 'm163': {
      m113(base, P);
      cyl(yb, 0.74, 0.1, 0, 1.83, 0, P);
      box(yb, 1.3, 0.3, 1.2, 0, 1.9, -0.1, P);
      // Nişancı kalkanı (arkada yüksek), koruma kemeri, radar kolu ve çanak (sağda)
      box(yb, 1.25, 0.95, 0.06, 0, 1.95, -0.62, P);
      both((s) => box(yb, 0.06, 0.7, 0.9, s * 0.64, 1.95, -0.2, P));
      rod(yb, 0.6, 2.9, -0.55, -0.6, 2.9, -0.55, 0.05);
      box(yb, 0.12, 0.7, 0.12, -0.78, 1.95, 0.15, D);
      b2disc(yb, -0.78, 2.7, 0.3, 0.26);
      // Top gövdesi, besleme oluğu kemeri; altı namlu demeti
      boxc(pb, 0.32, 0.3, 0.6, 0, 0, -0.25, P);
      rod(pb, 0.1, 0.1, -0.5, 0.3, 0.55, -0.9, 0.12, D);
      for (const t of tips.length > 1 ? tips : [new THREE.Vector3(0, 0, tips[0]?.z ?? 1.5)]) tubeZ(rb, tips.length > 1 ? 0.016 : 0.09, (t.z ?? 1.5) - 0.1, t.x, t.y, 0.1);
      boxc(rb, 0.2, 0.2, 0.06, tips.length ? tips.reduce((a, t) => a + t.x, 0) / tips.length : 0, tips.length ? tips.reduce((a, t) => a + t.y, 0) / tips.length : 0, (tips[0]?.z ?? 1.5) - 0.2, D);
      break;
    }
    case 'm19a1':
    case 'm42': {
      if (w === 'm19a1') m24(base, P);
      else m41(base, P);
      // Açık taret: zırh duvarları (önde kısa, yanlarda "kulak"), taban; mermi kutuları arkada
      const top = w === 'm19a1' ? 1.5 : 1.62;
      cyl(yb, 1.0, 0.1, 0, top, 0, P);
      both((s) => side(yb, [[-0.9, top], [1.1, top], [1.25, top + 0.35], [0.55, top + 0.85], [-0.9, top + 0.85]], s > 0 ? 0.92 : -0.98, s > 0 ? 0.98 : -0.92, P));
      box(yb, 1.9, 0.45, 0.05, 0, top, 1.12, P);
      box(yb, 1.9, 0.75, 0.05, 0, top, -0.95, P);
      for (let k = 0; k < 4; k++) box(yb, 0.3, 0.18, 0.4, -0.55 + k * 0.37, top + 0.4, -0.75, P);
      // Beşik: iki Bofors gövdesi, şarjör yuvaları (dört mermilik taraklar dik), soğutma gömleği
      for (const t of tips) {
        boxc(pb, 0.28, 0.42, 0.9, t.x, t.y + 0.05, -0.25, D);
        boxc(pb, 0.2, 0.4, 0.14, t.x, t.y + 0.42, -0.3, BRASS);
      }
      both((s) => drumX(pb, 0.2, 0.1, s * 0.5, 0.08, 0, P));
      for (const t of tips) {
        tubeZ(rb, 0.075, 0.7, t.x, t.y, 0.2, D);
        tubeZ(rb, 0.045, t.z - 0.9 - 0.2, t.x, t.y, 0.9);
        tubeZ(rb, 0.07, 0.22, t.x, t.y, t.z - 0.22);
      }
      break;
    }
    case 'flakpz1':
    case 'sdkfz62': {
      if (w === 'flakpz1') pz1(base, P);
      else sdkfz6(base, P);
      const top = w === 'flakpz1' ? 1.23 : 1.35;
      // Toplar (2 cm Flak 38, 3,7 cm Flak 36): üç kollu alt kaide yerine araca cıvatalı döner tabla, kalkan
      cyl(yb, 0.55, 0.1, 0, top, 0, D);
      box(yb, 0.75, py - top - 0.15, 0.6, 0, top + 0.1, -0.05, P);
      both((s) => box(yb, 0.06, py - top + 0.05, 0.7, s * 0.4, top + 0.1, 0, P));
      box(yb, 1.3, 0.7, 0.04, 0, py - 0.45, 0.42, P);
      box(yb, 0.35, 0.06, 0.3, -0.3, top + 0.55, -0.65, D);
      boxc(pb, 0.3, 0.3, 1.1, 0, 0, -0.15, D);
      boxc(pb, 0.12, 0.4, 0.3, w === 'sdkfz62' ? 0.25 : 0.2, 0.05, -0.2, BRASS);
      for (const t of tips) {
        tubeZ(rb, w === 'sdkfz62' ? 0.06 : 0.04, 0.5, t.x, t.y, 0.35, D);
        tubeZ(rb, w === 'sdkfz62' ? 0.035 : 0.025, t.z - 0.85, t.x, t.y, 0.85);
        tubeZ(rb, w === 'sdkfz62' ? 0.055 : 0.04, 0.15, t.x, t.y, t.z - 0.15);
      }
      break;
    }
    case 'sdkfz251': {
      sdkfz251(base, P);
      cyl(base, 0.25, py - 1.4, 0, 0.88, 0, D);
      // Kaide, kalkan (eğik, iki yanda kanat), nişancı oturağı
      cyl(yb, 0.4, 0.1, 0, py - 0.55, 0, D);
      box(yb, 1.2, 0.75, 0.04, 0, py - 0.45, 0.45, P);
      both((s) => box(yb, 0.45, 0.65, 0.04, s * 0.75, py - 0.45, 0.3, P, s * 0.55));
      box(yb, 0.35, 0.06, 0.3, 0, py - 0.5, -0.55, D);
      // Üç MG 151/20, kayış kutuları
      for (const t of tips) {
        boxc(pb, 0.1, 0.14, 1.0, t.x, t.y, -0.25, D);
        boxc(pb, 0.18, 0.3, 0.25, t.x, t.y - 0.25, -0.2, P);
      }
      barrels(rb, tips, 0.25, 0.022, 1.4);
      break;
    }
    case 'wirbelwind':
    case 'ostwind2':
    case 'kugelblitz': {
      pz4(base, P, 0);
      if (w === 'kugelblitz') {
        // Alçak sabit yaka ve küre taret (beşikle döner: küre pitch'te)
        cyl(base, 0.95, 0.25, 0, 1.68, 0, P);
        cyl(yb, 0.85, 0.12, 0, 1.9, 0, P);
        ball(pb, 0.78, 0.74, 0.78, 0, 0, 0, P);
        box(pb, 0.34, 0.2, 0.24, 0, 0.66, -0.15, P);
        for (const t of tips) tubeZ(rb, 0.05, t.z - 0.6, t.x, t.y, 0.6, D);
        barrels(rb, tips, 0.6, 0.028, 1.4);
        break;
      }
      // Açık taret: dokuz (Wirbelwind) ya da altı (Ostwind) kenarlı eğik duvarlar
      const n = w === 'wirbelwind' ? 9 : 6;
      const R = w === 'wirbelwind' ? 0.95 : 1.05;
      const H = w === 'wirbelwind' ? 0.8 : 1.0;
      cyl(yb, R * 0.95, 0.1, 0, 1.9, 0, D);
      for (let k = 0; k < n; k++) {
        const a = ((k + 0.5) / n) * Math.PI * 2;
        const wd = 2 * R * Math.sin(Math.PI / n) + 0.02;
        const x = Math.sin(a) * R * 0.92;
        const z = Math.cos(a) * R * 0.92;
        yb.push(prism([[-wd / 2, 0], [wd / 2, 0], [wd / 2 - 0.04, H], [-wd / 2 + 0.04, H]], -0.03, 0.03, 'z').rotateX(-0.18).rotateY(a).translate(x, 1.95, z), P, M);
      }
      // Beşik: dört 2 cm Flak 38 (dörtlü kare) ya da iki 3,7 cm Flak 43 yan yana, şarjörler
      boxc(pb, w === 'wirbelwind' ? 0.75 : 0.9, 0.45, 0.8, 0, 0, -0.15, D);
      for (const t of tips) {
        boxc(pb, 0.13, 0.15, 0.85, t.x, t.y, -0.15, D);
        boxc(pb, 0.08, 0.22, 0.16, t.x + Math.sign(t.x || 1) * 0.12, t.y, -0.05, P);
      }
      barrels(rb, tips, 0.3, w === 'wirbelwind' ? 0.028 : 0.04, 1.4);
      break;
    }
    case 'gazmm': {
      gazmm(base, P);
      cyl(base, 0.3, 0.3, 0, 0.98, 0, D);
      // 72-K: dönen kaide, kalkan, oturaklar, tarak yatağı
      cyl(yb, 0.4, 0.1, 0, 1.28, 0, D);
      box(yb, 0.5, py - 1.4, 0.5, 0, 1.38, 0, P);
      box(yb, 1.0, 0.6, 0.04, 0, py - 0.35, 0.35, P);
      both((s) => box(yb, 0.3, 0.06, 0.3, s * 0.45, 1.65, -0.5, D));
      boxc(pb, 0.22, 0.25, 0.9, 0, 0, -0.1, D);
      boxc(pb, 0.08, 0.3, 0.2, 0, 0.28, -0.1, BRASS);
      for (const t of tips) {
        tubeZ(rb, 0.045, 0.5, t.x, t.y, 0.3, D);
        tubeZ(rb, 0.022, t.z - 0.8, t.x, t.y, 0.8);
      }
      break;
    }
    case 'btrzd': {
      btrd(base, P);
      // ZU-23-2: üç ayaklı kaide yerine dönen tabla, iki nişancı oturağı, nişangâh direği, kalkansız
      cyl(yb, 0.62, 0.1, 0, 1.32, 0, D);
      box(yb, 0.9, py - 1.45, 0.6, 0, 1.42, 0, P);
      both((s) => box(yb, 0.3, 0.06, 0.3, s * 0.45, 1.75, -0.6, D));
      box(yb, 0.06, 0.5, 0.06, 0.25, 1.75, -0.35, D);
      boxc(pb, 0.55, 0.3, 1.0, 0, 0, -0.1, D);
      for (const t of tips) boxc(pb, 0.18, 0.32, 0.3, t.x + Math.sign(t.x || 1) * 0.18, t.y, -0.1, P);
      for (const t of tips) {
        tubeZ(rb, 0.04, 0.6, t.x, t.y, 0.35, D);
        tubeZ(rb, 0.022, t.z - 0.95, t.x, t.y, 0.95);
        tubeZ(rb, 0.04, 0.2, t.x, t.y, t.z - 0.2);
      }
      break;
    }
    case 'zsu57': {
      zsu57(base, P);
      // Büyük açık taret: eğik yan ve arka duvarlar, önde alçak; arkada çıkıntı (mermi rafı)
      box(yb, 2.9, 0.08, 2.75, 0, 1.6, -0.18, D);
      both((s) => front(yb, [[s * 1.5, 1.6], [s * 1.42, 1.6], [s * 1.32, 2.55], [s * 1.4, 2.55]], -1.55, 1.2, P));
      box(yb, 2.9, 0.45, 0.06, 0, 1.6, 1.18, P);
      box(yb, 2.9, 0.75, 0.6, 0, 1.75, -1.75, P);
      for (let k = 0; k < 8; k++) box(yb, 0.12, 0.5, 0.12, -0.9 + k * 0.26, 2.0, -1.4, BRASS);
      // Beşik: iki S-68 kama ve yuvası, beşik kalkanı
      boxc(pb, 1.1, 0.5, 0.35, 0, 0, 0.6, P);
      for (const t of tips) boxc(pb, 0.3, 0.4, 1.4, t.x, t.y, -0.3, D);
      for (const t of tips) {
        tubeZ(rb, 0.09, 1.0, t.x, t.y, 0.8, D);
        tubeZ(rb, 0.055, t.z - 1.8 - 0.3, t.x, t.y, 1.8);
        tubeZ(rb, 0.085, 0.3, t.x, t.y, t.z - 0.3);
      }
      break;
    }
    case 'zsu234': {
      gm575(base, P);
      // Geniş alçak kapalı taret, arkasında radar çanağı (katlanmış değil, dik), yanlarda kutular
      front(yb, [[-1.45, 1.5], [1.45, 1.5], [1.25, 2.35], [-1.25, 2.35]], -1.35, 1.4, P);
      box(yb, 0.5, 0.15, 0.5, 0.7, 2.35, 0.3, P);
      box(yb, 0.18, 0.6, 0.18, 0, 2.35, -0.95, D);
      b2disc(yb, 0, 3.05, -0.95, 0.55);
      both((s) => box(yb, 0.25, 0.5, 1.4, s * 1.5, 1.6, 0, P));
      // Dört 2A7: iki yanda üst ve alt, soğutma gömlekleri
      for (const t of tips) tubeZ(rb, 0.04, t.z - 0.1, t.x, t.y, 0.1, D);
      for (const t of tips) tubeZ(rb, 0.05, 0.18, t.x, t.y, t.z - 0.18);
      boxc(pb, 1.5, 0.3, 0.3, 0, 0, 0.05, P);
      break;
    }
    default: {
      // Bilinmeyen araç: kutu gövde ve tek beşik
      const v = AA_WEAPONS[w].vehicle!;
      box(base, v.width, 1.2, v.length, 0, 0.4, 0, P);
      cyl(yb, 0.6, py - 1.6, 0, 1.6, 0, P);
      boxc(pb, 0.4, 0.3, 0.8, 0, 0, 0, D);
      barrels(rb, tips, 0.3, 0.03);
    }
  }
}

/** Radar çanağı: ince, öne bakan disk ve göbek. */
function b2disc(b: B, x: number, y: number, z: number, r: number): void {
  b.add(CYZ, r, r, 0.05, x, y, z, 0, 0x8e9290, M);
  b.add(CYZ, r * 0.15, r * 0.15, 0.25, x, y, z + 0.05, 0, D, M);
}
