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
const BULB = [0xc8302a, 0x2a8a44, 0xe0b030, 0x3060c8, 0xeee6d2];
const GLOW = [0xff4a38, 0x4cff7a, 0xffc848, 0x5a8cff, 0xffe8c0];
const OCT = new THREE.OctahedronGeometry(1, 0);
const TORUS = new THREE.TorusGeometry(1, 0.34, 5, 12);
const CONE = new THREE.ConeGeometry(1, 1, 10).translate(0, 0.5, 0);
const FIR = 0x23472c;
const RIBBON = 0xb02024;

/** Yapı başına en çok ampul (büyük yapının uzun saçakları). */
const MAX_BULBS = 420;

/** İki nokta arasında kare kesitli çubuk (kablo, çelenk parçası): eğik de olabilir. */
function rod(b: ArchBatch, ax: number, ay: number, az: number, bx: number, by: number, bz: number, t: number, color: number, surf: Surf): void {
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

/**
 * Saçak ve alın kenarı boyunca ampul dizileri: ince kablo, 0,5 m arayla ampul. Ev ya tek renk sıcak beyaz ya da dört renk;
 * dizilerin yarısı yanıp söner (komşu ampuller sırayla). lamps null: gece ışığı yok (Düşük kalite).
 */
export function eaveLights(b: ArchBatch, lamps: LampSet | null, f: FestiveSink, rng: () => number): void {
  let budget = MAX_BULBS;
  const warm = rng() < 0.3;
  const blink = rng() < 0.55 ? 1.4 + rng() * 0.9 : 0;
  for (const [ax, ay, az, bx, by, bz] of [...f.eaves, ...f.rakes]) {
    const len = Math.hypot(bx - ax, by - ay, bz - az);
    if (len < 1.2 || budget <= 0) continue;
    rod(b, ax, ay - 0.015, az, bx, by - 0.015, bz, 0.03, 0x262826, SURF.metal);
    const n = Math.max(1, Math.round(len / 0.5));
    for (let i = 0; i <= n && budget > 0; i++, budget--) {
      const t = i / n;
      const x = ax + (bx - ax) * t;
      const y = ay + (by - ay) * t - 0.1;
      const z = az + (bz - az) * t;
      const k = warm ? 4 : i % 4;
      b.add(OCT, 0.07, 0.105, 0.07, x, y, z, 0, BULB[k], SURF.plain);
      lamps?.lamp(x, y, z, GLOW[k], 0.08, 0.55, blink, (i % 2) * 0.5);
    }
  }
}

/** Fiyonk: iki ilmek ve sarkan kurdele; yüzü ry yönüne bakar (ilmekler yanal). */
function bow(b: ArchBatch, x: number, y: number, z: number, ry: number, s = 1): void {
  b.add(BOX, 0.4 * s, 0.2 * s, 0.07, x, y - 0.1 * s, z, ry, RIBBON, SURF.plain);
  b.add(BOX, 0.11 * s, 0.38 * s, 0.05, x, y - 0.46 * s, z, ry, 0xa01c20, SURF.plain);
}

/**
 * Saçak çelengi: kozalak yeşili kalın halat, 2,4 m'lik sarkık kavislerle; kavislerin birleştiği yerde kırmızı fiyonk.
 * Yalnız yatay saçaklarda (alın kenarında ampul yeter). Gündüz uzaktan seçilen süs (ampuller gündüz ufak).
 */
export function garlands(b: ArchBatch, f: FestiveSink): void {
  for (const [ax, ay, az, bx, by, bz] of f.eaves) {
    const len = Math.hypot(bx - ax, bz - az);
    if (len < 2) continue;
    const n = Math.max(1, Math.round(len / 2.4));
    const ry = Math.atan2(bx - ax, bz - az);
    const sag = 0.22;
    const at = (t: number, s: number): [number, number, number] => [ax + (bx - ax) * t, ay + (by - ay) * t - 0.2 - s, az + (bz - az) * t];
    for (let i = 0; i < n; i++) {
      // V kavis: iki parça, ortası sag kadar aşağıda
      const p0 = at(i / n, 0);
      const pm = at((i + 0.5) / n, sag);
      const p1 = at((i + 1) / n, 0);
      rod(b, p0[0], p0[1], p0[2], pm[0], pm[1], pm[2], 0.16, FIR, SURF.leaf);
      rod(b, pm[0], pm[1], pm[2], p1[0], p1[1], p1[2], 0.16, FIR, SURF.leaf);
    }
    for (let i = 0; i <= n; i++) {
      const p = at(i / n, 0);
      bow(b, p[0], p[1] + 0.05, p[2], ry - Math.PI / 2);
    }
  }
}

/** Kapı çelengi: kozalak yeşili halka, altında kırmızı kurdele; kapının yüzünde, ry yönüne bakar. */
export function wreath(b: ArchBatch, x: number, y: number, z: number, ry: number, s = 1): void {
  const dx = Math.sin(ry);
  const dz = Math.cos(ry);
  b.add(TORUS, 0.34 * s, 0.34 * s, 0.34 * s * 0.6, x + dx * 0.05, y, z + dz * 0.05, ry, FIR, SURF.leaf);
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
 * Süslü yılbaşı ağacı (göknar): dört kat koni, tepede altın yıldız, renkli toplar, sarmal ampul dizisi (gece yanar,
 * üçte biri yanıp söner). Taban (x, y0, z), boy h (m). crate: kırmızı keçeli sandıkta (meydan ağacı); bahçe ağacı toprakta.
 */
export function xmasTree(b: ArchBatch, lamps: LampSet | null, x: number, y0: number, z: number, h: number, rng: () => number, crate = true): void {
  const k = h / 9;
  b.add(CYL, 0.28 * k, 1.2 * k, 0.28 * k, x, y0, z, 0, 0x4a3424, SURF.wood);
  if (crate) b.add(BOX, 1.6 * k, 0.6 * k, 1.6 * k, x, y0, z, 0.4, 0x8a2422, SURF.canvas);
  // Göknar oranı (dik katlar): kar dik yüzde az tutunur, yeşil görünür (45°'lik koni karla bembeyaz kalıyordu)
  const tiers = [
    [2.55, 3.2, 0.9],
    [2.15, 3.0, 2.8],
    [1.65, 2.7, 4.6],
    [1.05, 2.4, 6.3],
  ];
  tiers.forEach(([r, th, yb], i) => b.add(CONE, r * k, th * k, r * k, x, y0 + yb * k, z, i * 0.7, i % 2 ? 0x264d30 : FIR, SURF.leaf));
  // Yıldız: iki yassı sekizyüzlü, birbirine dik (küçük ağaçta da seçilsin)
  const st = Math.max(k, 0.42);
  for (const ry of [0, Math.PI / 2]) b.add(OCT, 0.5 * st, 0.62 * st, 0.12 * st, x, y0 + 9.0 * k + 0.1 * st, z, ry, 0xf2c440, SURF.metal);
  // Toplar: kat yüzeylerinde (küçük ağaçta daha az ve görece iri)
  const ball = [0xb82428, 0xd8a830, 0x2a58b0, 0xc8c8cc, 0x9a2a7a];
  const bs = Math.max(0.17 * k, 0.1);
  let j = 0;
  tiers.forEach(([r, th, yb]) => {
    const m = Math.max(2, Math.round(r * 2.6 * Math.sqrt(k)));
    for (let i = 0; i < m; i++, j++) {
      const u = 0.12 + rng() * 0.35;
      const a = (i / m) * Math.PI * 2 + rng() * 0.6;
      const rr = r * (1 - u) * k + 0.08 * k;
      b.add(OCT, bs, bs, bs, x + Math.cos(a) * rr, y0 + (yb + u * th) * k, z + Math.sin(a) * rr, a, ball[j % ball.length], SURF.metal);
    }
  });
  // Sarmal ampul dizisi: alttan tepeye (büyük ağaçta beş, küçükte üç tur)
  const N = Math.max(18, Math.round(64 * Math.min(1, k * 1.4)));
  const turns = h >= 6 ? 5 : 3;
  const bk = Math.max(k, 0.5);
  for (let i = 0; i < N; i++) {
    const s = i / (N - 1);
    const yy = y0 + (1.2 + s * 7.2) * k;
    // Koninin dış zarfı: alttan tepeye daralır (katların alt kenarlarıyla uyumlu)
    const env = (2.35 * (1 - s) + 0.45) * k;
    const a = s * Math.PI * 2 * turns;
    const px = x + Math.cos(a) * env;
    const pz = z + Math.sin(a) * env;
    const c = i % 4;
    b.add(OCT, 0.07 * bk, 0.1 * bk, 0.07 * bk, px, yy, pz, 0, BULB[c], SURF.plain);
    lamps?.lamp(px, yy, pz, GLOW[c], 0.11 * bk, 0.6, i % 3 === 0 ? 1.7 : 0, (i % 2) * 0.5);
  }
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
