// Yılbaşı süsleri (2026-12-11, erken erişim; kış haritasıyla birlikte, winterOn): şehir yapılarının saçaklarında ve beşik
// çatının alın kenarlarında renkli ampul dizileri, evlerin çoğunda saçak boyunca kırmızı fiyonklu yeşil çelenk, kapılarda
// çelenk, ön bahçesi olan evlerin yarısında süslü küçük göknar, belediye meydanında ve hava üssünde büyük yılbaşı ağacı.
// Ampuller gündüz küçük renkli taneler (yapının tek ağında), gece yanar (lamps.ts LampSet; yarısı sırayla yanıp söner);
// gündüz uzaktan seçilen çelenk ve ağaçlardır. Saçak çizgileri, kapılar ve ön bahçe model kurulurken toplanır
// (cityModels.ts setFestiveSink): yeni çatı, kapı ya da bahçe yardımcısı süsü kendiliğinden alır. Süs yapının rastgele
// sayı akışına dokunmaz (kendi tohumu): binanın biçimi süsle ve süssüz aynı.
// Bedel: ev başına ~1.000–2.500 üçgen, belediye ~5.000; gece ışıkları Orta ve Yüksek'te (yapı başına bir çizim çağrısı).

import * as THREE from 'three';
import { BOX, CYL } from './props';
import { SURF, type ArchBatch, type Surf } from './arch';
import type { LampSet } from './lamps';

/**
 * Model kurulurken toplanan süs yerleri (yapı ekseninde): saçaklar ve alın kenarları [ax, ay, az, bx, by, bz], kapılar
 * [x, y, z, ry, genişlik], ön bahçe [kapı x, ön cephe z, ön çit z] (yalnız bahçeli evde; ön cephe +z'ye bakar).
 */
export interface FestiveSink {
  eaves: number[][];
  rakes: number[][];
  doors: number[][];
  yard?: number[];
}

export const festiveSink = (): FestiveSink => ({ eaves: [], rakes: [], doors: [] });

/** Süslenen şehir yapıları (sanayi, park ve maden süslenmez). */
export const FESTIVE_KINDS = new Set(['smallhouse', 'midhouse', 'house', 'apartment', 'cornershop', 'store', 'shops', 'office', 'townhall', 'firestation']);

// Gündüz ampul rengi (boyalı cam) ve gece ışığı: kırmızı, yeşil, sarı, mavi, sıcak beyaz
export const BULB = [0xc8302a, 0x2a8a44, 0xe0b030, 0x3060c8, 0xeee6d2];
export const GLOW = [0xff4a38, 0x4cff7a, 0xffc848, 0x5a8cff, 0xffe8c0];
export const OCT = new THREE.OctahedronGeometry(1, 0);
const TET = new THREE.TetrahedronGeometry(1, 0);
const TORUS = new THREE.TorusGeometry(1, 0.34, 5, 12);
/** Çelenk yeşili: saçak altında ve koyu kapıda siyah okunmasın (koyu göknar yeşili gölgede kaybolup kabloya benziyordu). */
const FIR = 0x3f8a4c;
export const RIBBON = 0xb02024;

/** Yapı başına en çok ampul (büyük yapının uzun saçakları). */
const MAX_BULBS = 420;

/** İki nokta arasında kare kesitli çubuk (kablo, çelenk parçası): eğik de olabilir. */
export function rod(b: ArchBatch, ax: number, ay: number, az: number, bx: number, by: number, bz: number, t: number, color: number, surf: Surf): void {
  const dx = bx - ax;
  const dy = by - ay;
  const dz = bz - az;
  const h = Math.hypot(dx, dz);
  const L = Math.hypot(h, dy);
  if (L < 0.01) return;
  const g = new THREE.BoxGeometry(t, t, L);
  g.rotateX(-Math.atan2(dy, h));
  b.push(g, color, surf, Math.atan2(dx, dz), (ax + bx) / 2, (ay + by) / 2, (az + bz) / 2);
}

const flatCache = new WeakMap<THREE.BufferGeometry, Float32Array>();
/** Geometrinin indekssiz köşeleri (önbellekte). */
function flat(geo: THREE.BufferGeometry): Float32Array {
  let a = flatCache.get(geo);
  if (!a) {
    const g = geo.index ? geo.toNonIndexed() : geo;
    a = Float32Array.from(g.getAttribute('position').array as Float32Array);
    flatCache.set(geo, a);
  }
  return a;
}

export type V3 = [number, number, number];

/**
 * Köşe renkli üçgen toplayıcı (flama, çizgili tente, şeker çubuğu, insan figürü): çok sayıda küçük parça tek parça olarak
 * yığına eklenir (parça başına maliyet yok). at(): sonraki köşelerin yeri ve dönüşü (Y, radyan).
 */
export class Paint {
  private readonly p: number[] = [];
  private readonly c: number[] = [];
  private readonly col = new THREE.Color();
  private ox = 0;
  private oy = 0;
  private oz = 0;
  private cs = 1;
  private sn = 0;

  at(x: number, y: number, z: number, yaw = 0): this {
    this.ox = x;
    this.oy = y;
    this.oz = z;
    this.cs = Math.cos(yaw);
    this.sn = Math.sin(yaw);
    return this;
  }

  private put(x: number, y: number, z: number): void {
    this.p.push(x * this.cs + z * this.sn + this.ox, y + this.oy, z * this.cs - x * this.sn + this.oz);
    this.c.push(this.col.r, this.col.g, this.col.b);
  }

  /** Üçgen (ön yüz: saat yönünün tersi); both: iki yüzü de. */
  tri(a: V3, b: V3, c: V3, color: number, both = false): void {
    this.col.setHex(color);
    for (const q of both ? [a, b, c, a, c, b] : [a, b, c]) this.put(q[0], q[1], q[2]);
  }

  quad(a: V3, b: V3, c: V3, d: V3, color: number, both = false): void {
    this.tri(a, b, c, color, both);
    this.tri(a, c, d, color, both);
  }

  /** Hazır geometri: ölçek, kendi Y dönüşü ve yeri (at()'in çerçevesinde). */
  add(geo: THREE.BufferGeometry, sx: number, sy: number, sz: number, x: number, y: number, z: number, color: number, ry = 0): void {
    const a = flat(geo);
    this.col.setHex(color);
    const c = Math.cos(ry);
    const s = Math.sin(ry);
    for (let i = 0; i < a.length; i += 3) {
      const X = a[i] * sx;
      const Z = a[i + 2] * sz;
      this.put(X * c + Z * s + x, a[i + 1] * sy + y, Z * c - X * s + z);
    }
  }

  /** İnce şerit ip: iki yüzlü dörtgen (çubuktan üç kat ucuz). */
  rope(a: V3, b: V3, t: number, color: number): void {
    this.quad([a[0], a[1] - t / 2, a[2]], [b[0], b[1] - t / 2, b[2]], [b[0], b[1] + t / 2, b[2]], [a[0], a[1] + t / 2, a[2]], color, true);
  }

  /** Yol boyunca boru, halka halka renk (şeker çubuğu): n kenarlı, uçları açık. */
  tube(path: V3[], r: number, n: number, colors: number[]): void {
    const rings: V3[][] = path.map((q, i) => {
      const a = path[Math.max(0, i - 1)];
      const b = path[Math.min(path.length - 1, i + 1)];
      const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize();
      // Çubuk düşey düzlemde kıvrılır: yan eksen kıvrım düzleminin dikmesi
      const u = new THREE.Vector3(0, 1, 0).cross(d);
      if (u.lengthSq() < 1e-4) u.set(1, 0, 0).addScaledVector(d, -d.x);
      u.normalize();
      const w = d.clone().cross(u);
      return Array.from({ length: n }, (_, k): V3 => {
        const t = (k / n) * Math.PI * 2;
        return [q[0] + (u.x * Math.cos(t) + w.x * Math.sin(t)) * r, q[1] + (u.y * Math.cos(t) + w.y * Math.sin(t)) * r, q[2] + (u.z * Math.cos(t) + w.z * Math.sin(t)) * r];
      });
    });
    for (let i = 0; i + 1 < rings.length; i++) {
      for (let k = 0; k < n; k++) {
        const j = (k + 1) % n;
        this.quad(rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k], colors[i % colors.length]);
      }
    }
  }

  flush(b: ArchBatch, surf: Surf): void {
    if (!this.p.length) return;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(this.p), 3));
    g.setAttribute('color', new THREE.BufferAttribute(Float32Array.from(this.c), 3));
    g.computeVertexNormals();
    b.push(g, null, surf);
    this.p.length = 0;
    this.c.length = 0;
  }
}

/** Yüzeyin karsız hâli (arch.ts roofed): süsün rengi karın altında kaybolmasın. */
export const bare = (s: Surf): Surf => (s + 0.25) as Surf;

/** Sarkan ip üstünde nokta (t 0–1). */
const hang = (a: V3, b: V3, sag: number, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t];

/**
 * İki direk arasında sarkan ip: ampuller (bulbs adet, iri) ve aralarında renkli üçgen flamalar (flags adet, boyu size m).
 * Gece ampuller yanar; blink > 0 ise sırayla yanıp söner.
 */
export function festoon(p: Paint, lamps: LampSet | null, a: V3, b: V3, sag: number, bulbs: number, flags: number, size = 0.8, blink = 0): void {
  const n = 4;
  for (let i = 0; i < n; i++) p.rope(hang(a, b, sag, i / n), hang(a, b, sag, (i + 1) / n), 0.07, 0x3a3c38);
  const L = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1;
  const ux = ((b[0] - a[0]) / L) * size * 0.46;
  const uz = ((b[2] - a[2]) / L) * size * 0.46;
  for (let i = 0; i < flags; i++) {
    const q = hang(a, b, sag, (i + 0.5) / flags);
    p.tri([q[0] - ux, q[1], q[2] - uz], [q[0], q[1] - size * 1.15, q[2]], [q[0] + ux, q[1], q[2] + uz], BULB[i % 5], true);
  }
  for (let i = 1; i < bulbs; i++) {
    const q = hang(a, b, sag, i / bulbs);
    const k = i % 4;
    p.add(TET, 0.16, 0.2, 0.16, q[0], q[1] - 0.12, q[2], BULB[k], i);
    lamps?.lamp(q[0], q[1] - 0.12, q[2], GLOW[k], 0.13, 0.75, blink, (i % 2) * 0.5, true);
  }
}

/** Beş köşeli yıldız (iki yüzlü, ortası kabarık), yüzü yaw yönüne bakar; R yarıçap. */
export function star(p: Paint, x: number, y: number, z: number, R: number, yaw: number, color = 0xf2c440, dark = 0xcf9a2e): void {
  p.at(x, y, z, yaw);
  for (const s of [-1, 1]) {
    for (let i = 0; i < 10; i++) {
      const at = (k: number): V3 => {
        const a = Math.PI / 2 + (k / 10) * Math.PI * 2;
        const r = k % 2 ? R * 0.42 : R;
        return [Math.cos(a) * r, Math.sin(a) * r, 0];
      };
      const [u, v] = s > 0 ? [at(i), at(i + 1)] : [at(i + 1), at(i)];
      p.tri([0, 0, s * R * 0.24], u, v, i % 2 ? dark : color);
    }
  }
  p.at(0, 0, 0);
}

/** Şeker çubuğu direk: kırmızı-beyaz halkalı, tepesi R yarıçapla yaw yönüne kıvrılır. Dönüş: kıvrımın ucu (lamba yeri). */
export function cane(p: Paint, x: number, z: number, h: number, r: number, R: number, yaw: number, sides = 5): V3 {
  const path: V3[] = [];
  // İnce direkte az halka (bir arada çok sayıda), iri takta sık
  const n = sides > 6 ? 6 : 5;
  const m = sides > 6 ? 6 : 3;
  for (let i = 0; i < n; i++) path.push([0, ((h - R) * i) / n, 0]);
  for (let i = 0; i <= m; i++) {
    const a = (i / m) * Math.PI * 0.95;
    path.push([0, h - R + Math.sin(a) * R, R - Math.cos(a) * R]);
  }
  p.at(x, 0, z, yaw).tube(path, r, sides, [0xc22a2a, 0xf4efe6]);
  p.at(0, 0, 0);
  const e = path[path.length - 1];
  return [x + Math.sin(yaw) * e[2], e[1], z + Math.cos(yaw) * e[2]];
}

/**
 * Saçak ve alın kenarı boyunca ampul dizileri: ince kablo, step (m) arayla ampul. Ev ya tek renk sıcak beyaz ya da dört renk;
 * dizilerin yarısı yanıp söner (komşu ampuller sırayla). lamps null: gece ışığı yok (Düşük kalite). Büyük yapıda (hava üssü)
 * aralık geniş, ampul iri (size) ve dört yüzlü: uzaktan seçilir, üçgeni az.
 */
export function eaveLights(b: ArchBatch, lamps: LampSet | null, f: FestiveSink, rng: () => number, step = 0.5, size = 1): void {
  let budget = MAX_BULBS;
  const big = size > 1;
  const paint = big ? new Paint() : null;
  const warm = rng() < 0.3;
  const blink = rng() < 0.55 ? 1.4 + rng() * 0.9 : 0;
  for (const [ax, ay, az, bx, by, bz] of [...f.eaves, ...f.rakes]) {
    const len = Math.hypot(bx - ax, by - ay, bz - az);
    if (len < 1.2 || budget <= 0) continue;
    if (paint) paint.rope([ax, ay, az], [bx, by, bz], 0.06, 0x262826);
    else rod(b, ax, ay - 0.015, az, bx, by - 0.015, bz, 0.03, 0x262826, SURF.metal);
    const n = Math.max(1, Math.round(len / step));
    for (let i = 0; i <= n && budget > 0; i++, budget--) {
      const t = i / n;
      const x = ax + (bx - ax) * t;
      const y = ay + (by - ay) * t - 0.1;
      const z = az + (bz - az) * t;
      const k = warm ? 4 : i % 4;
      if (paint) paint.add(TET, 0.09 * size, 0.12 * size, 0.09 * size, x, y, z, BULB[k], i);
      else b.add(OCT, 0.07, 0.105, 0.07, x, y, z, 0, BULB[k], SURF.plain);
      lamps?.lamp(x, y, z, GLOW[k], 0.08 * size, big ? 0.7 : 0.55, blink, (i % 2) * 0.5, true);
    }
  }
  paint?.flush(b, bare(SURF.plain));
}

/** Fiyonk: iki ilmek ve sarkan kurdele; yüzü ry yönüne bakar (ilmekler yanal). */
export function bow(b: ArchBatch, x: number, y: number, z: number, ry: number, s = 1): void {
  b.add(BOX, 0.4 * s, 0.2 * s, 0.07, x, y - 0.1 * s, z, ry, RIBBON, SURF.plain);
  b.add(BOX, 0.11 * s, 0.38 * s, 0.05, x, y - 0.46 * s, z, ry, 0xa01c20, SURF.plain);
}

/**
 * Saçak çelengi: kozalak yeşili kalın halat, 2,4 m'lik sarkık kavislerle; kavislerin birleştiği yerde kırmızı fiyonk.
 * Yalnız yatay saçaklarda (alın kenarında ampul yeter). Gündüz uzaktan seçilen süs (ampuller gündüz ufak). k: büyük yapıda
 * kavis boyu, kalınlık ve fiyonk çarpanı (hangar kapısı).
 */
export function garlands(b: ArchBatch, f: FestiveSink, k = 1): void {
  for (const [ax, ay, az, bx, by, bz] of f.eaves) {
    const len = Math.hypot(bx - ax, bz - az);
    if (len < 2) continue;
    const n = Math.max(1, Math.round(len / (2.4 * k)));
    const ry = Math.atan2(bx - ax, bz - az);
    const sag = 0.22 * k;
    const at = (t: number, s: number): [number, number, number] => [ax + (bx - ax) * t, ay + (by - ay) * t - 0.2 - s, az + (bz - az) * t];
    for (let i = 0; i < n; i++) {
      // V kavis: iki parça, ortası sag kadar aşağıda
      const p0 = at(i / n, 0);
      const pm = at((i + 0.5) / n, sag);
      const p1 = at((i + 1) / n, 0);
      rod(b, p0[0], p0[1], p0[2], pm[0], pm[1], pm[2], 0.17 * k, FIR, bare(SURF.leaf));
      rod(b, pm[0], pm[1], pm[2], p1[0], p1[1], p1[2], 0.17 * k, FIR, bare(SURF.leaf));
    }
    for (let i = 0; i <= n; i++) {
      const p = at(i / n, 0);
      bow(b, p[0], p[1] + 0.05, p[2], ry - Math.PI / 2, k);
    }
  }
}

/** Kapı çelengi: kozalak yeşili halka, altında kırmızı kurdele; kapının yüzünde, ry yönüne bakar. */
export function wreath(b: ArchBatch, x: number, y: number, z: number, ry: number, s = 1): void {
  const dx = Math.sin(ry);
  const dz = Math.cos(ry);
  b.add(TORUS, 0.34 * s, 0.34 * s, 0.34 * s * 0.6, x + dx * 0.05, y, z + dz * 0.05, ry, FIR, bare(SURF.leaf));
  // Kurdele: fiyonk ve iki sarkan uç
  b.add(BOX, 0.26 * s, 0.13 * s, 0.06, x + dx * 0.16, y - 0.4 * s, z + dz * 0.16, ry, RIBBON, SURF.plain);
  const lx = Math.cos(ry);
  const lz = -Math.sin(ry);
  for (const sd of [-1, 1]) b.add(BOX, 0.06 * s, 0.3 * s, 0.04, x + dx * 0.15 + lx * sd * 0.06 * s, y - 0.72 * s, z + dz * 0.15 + lz * sd * 0.06 * s, ry, 0xa01c20, SURF.plain);
  // Kırmızı yemişler
  for (let i = 0; i < 5; i++) {
    const a = 0.8 + i * 1.2;
    b.add(OCT, 0.05 * s, 0.05 * s, 0.05 * s, x + dx * 0.12 + lx * Math.cos(a) * 0.34 * s, y + Math.sin(a) * 0.34 * s, z + dz * 0.12 + lz * Math.cos(a) * 0.34 * s, 0, 0xc0282a, SURF.plain);
  }
}

/** Kapı çelenkleri (FestiveSink'teki her kapıya; büyük kapıda büyük). */
export function doorWreaths(b: ArchBatch, f: FestiveSink): void {
  for (const [x, y, z, ry, w] of f.doors) wreath(b, x, y, z, ry, w > 2 ? 1.6 : 1);
}

/**
 * Süslü yılbaşı ağacı (göknar): dört (iri ağaçta beş) kat; her katta uçları sarkık dallar, dal uçlarında kar yükü, araları
 * yeşil. Tepede altın yıldız, dal uçlarında toplar, dalların üstünden dolanan ampul dizisi (gece yanar, üçte biri yanıp söner).
 * Taban (x, y0, z), boy h (m). crate: kırmızı keçeli sandıkta (meydan ağacı); bahçe ağacı toprakta. Kar elle konur: düz
 * koninin yüzey karı bütün yüzü aynı boyuyordu, ağaç metal koniye benziyordu.
 */
export function xmasTree(b: ArchBatch, lamps: LampSet | null, x: number, y0: number, z: number, h: number, rng: () => number, crate = true): void {
  const k = h / 9;
  b.add(CYL, 0.28 * k, 1.2 * k, 0.28 * k, x, y0, z, 0, 0x4a3424, SURF.wood);
  if (crate) b.add(BOX, 1.6 * k, 0.6 * k, 1.6 * k, x, y0, z, 0.4, 0x8a2422, SURF.canvas);
  // Katlar (9 birimlik boyda): [dal ucu yarıçapı, yükseklik, taban]
  const tiers = h >= 12
    ? [[2.8, 2.7, 0.8], [2.4, 2.6, 2.2], [1.95, 2.4, 3.7], [1.45, 2.2, 5.15], [0.9, 2.15, 6.6]]
    : [[2.55, 3.2, 0.9], [2.15, 3.0, 2.8], [1.65, 2.7, 4.6], [1.05, 2.4, 6.3]];
  const n = h >= 12 ? 14 : h >= 6 ? 12 : 8;
  const fir = new Paint();
  const sn = new Paint();
  const dec = new Paint();
  const VAL = 0.74;
  const at = (a: number, r: number, y: number): V3 => [x + Math.cos(a) * r * k, y0 + y * k, z - Math.sin(a) * r * k];
  const mix3 = (p: V3, q: V3, t: number, up = 0): V3 => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + up, p[2] + (q[2] - p[2]) * t];
  const ball = [0xc8282c, 0xe0ae30, 0x2f62c4, 0xe8e8ec, 0xa8307e];
  const bs = Math.max(0.16 * k, 0.085);
  const every = h >= 6 ? 2 : 3;
  let j = 0;
  tiers.forEach(([r, th, yb], t) => {
    const top: V3 = at(0, 0, yb + th);
    const tips: V3[] = [];
    const vals: V3[] = [];
    for (let i = 0; i < n; i++) {
      const a = ((i + (t % 2) * 0.5) / n) * Math.PI * 2;
      tips.push(at(a, r * (0.92 + 0.14 * rng()), yb - 0.09 * r));
      vals.push(at(a + Math.PI / n, r * VAL, yb + 0.13 * r));
    }
    const inner = at(0, 0, yb + 0.5 * r);
    for (let i = 0; i < n; i++) {
      const tip = tips[i];
      const v1 = vals[i];
      const v0 = vals[(i + n - 1) % n];
      fir.tri(top, tip, v1, t % 2 ? 0x2c6a3a : 0x2f7040);
      fir.tri(top, v0, tip, t % 2 ? 0x347a45 : 0x2a6438);
      // Dalların altı (alçaktan bakınca ağacın içi görünmesin)
      fir.tri(inner, v1, tip, 0x173a20);
      fir.tri(inner, tip, v0, 0x173a20);
      // Dal ucundaki kar: sırtta başlar, uca doğru yayılır; kimi dal silkelenmiş
      if (rng() > 0.14) {
        const up = 0.05 * k;
        const s0 = mix3(top, tip, 0.5 + 0.2 * rng(), up);
        const s1 = mix3(top, tip, 0.985, up * 1.5);
        const w = 0.45 + 0.4 * rng();
        const e = 0.8 + 0.12 * rng();
        sn.tri(s0, s1, mix3(top, mix3(tip, v1, w), e, up), 0xffffff);
        sn.tri(s0, mix3(top, mix3(tip, v0, w), e, up), s1, 0xffffff);
      }
      if ((i + t) % every === 0) dec.add(OCT, bs, bs * 1.1, bs, tip[0], tip[1] - bs * 0.9, tip[2], ball[j++ % ball.length]);
    }
  });
  // Yıldız: birbirine dik iki beş köşe (her yandan seçilsin)
  const st = Math.max(k, 0.42);
  for (const ry of [0.5, 0.5 + Math.PI / 2]) star(dec, x, y0 + 9.0 * k + 0.12 * st, z, 0.62 * st, ry);
  // Ampul dizisi: dalların üstünden sarılarak çıkar (iri ağaçta altı, küçükte üç tur)
  const N = h >= 12 ? 84 : Math.max(18, Math.round(64 * Math.min(1, k * 1.4)));
  const turns = h >= 12 ? 6 : h >= 6 ? 5 : 3;
  const bk = Math.max(k, 0.5);
  for (let i = 0; i < N; i++) {
    const s = i / (N - 1);
    const y = 1.1 + s * 7.2;
    const a = s * Math.PI * 2 * turns;
    // O yükseklikte en dıştaki katın yüzü
    let rr = 0.2;
    tiers.forEach(([r, th, yb], t) => {
      const f = Math.abs((((a / (Math.PI * 2)) * n - (t % 2) * 0.5) % 1 + 1) % 1 - 0.5) * 2; // 1 dal ucu, 0 iki dal arası
      if (y >= yb && y < yb + th) rr = Math.max(rr, r * (VAL + (1 - VAL) * f) * (1 - (y - yb) / th) + 0.1);
    });
    const [px, py, pz] = at(a, rr, y);
    const c = i % 4;
    dec.add(OCT, 0.07 * bk, 0.1 * bk, 0.07 * bk, px, py, pz, BULB[c]);
    lamps?.lamp(px, py, pz, GLOW[c], 0.11 * bk, 0.6, i % 3 === 0 ? 1.7 : 0, (i % 2) * 0.5, true);
  }
  fir.flush(b, bare(SURF.leaf));
  sn.flush(b, SURF.snow);
  dec.flush(b, bare(SURF.plain));
  lamps?.lamp(x, y0 + 9.1 * k, z, 0xffe6a0, 0.32 * st, 1.0, 0, 0);
}

/**
 * Ön bahçede süslü küçük göknar (bahçeli evlerin yarısında): kapının solunda, ön çite yakın; bahçe sığsa (çiçek tarhı ve
 * banka yer kalmıyorsa) konmaz.
 */
export function yardTree(b: ArchBatch, lamps: LampSet | null, f: FestiveSink, y0: number, rng: () => number): void {
  if (!f.yard || rng() < 0.5) return;
  const [doorX, fz, e] = f.yard;
  const h = 2.6 + rng() * 0.9;
  const r = (2.55 * h) / 9;
  const z = e - 0.75 - r;
  if (z - r < fz + 1.9) return;
  xmasTree(b, lamps, doorX - 2.9, y0, z, h, rng, false);
}
