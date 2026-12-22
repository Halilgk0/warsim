// Prosedürel uçak modelleri: tanınabilir siluet (kanat planformu, burun, kanopi, naseller, kuyruk düzeni) ve yüksek
// ayrıntıda pürüzsüz gövde, gerçek kanat profili, küçük parçalar (pilot, anten, pitot, namlular, yuvarlak egzozlar).
// Boya, kamuflaj, malzeme dokusu ve armalar skin.ts'te (gölgelendirici). Düşük kalitede eski low-poly düzey.
// Eksenler: burun +Z, üst +Y, kanat açıklığı X. Ölçüler metre, gerçek boyutlara yakın.
// Dış yükler (bomba, roket, atılabilir tank) ayrı parçadır; harcanınca gizlenir.

import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { SPEC_LIST, type AircraftSpec } from '../sim/aircraft/specs';
import type { Hardpoint, StoreDef } from '../sim/aircraft/stores';
import { gearHeight, groundAngle } from '../sim/aircraft/flightModel';
import { ATMO_PARS, linkAtmosphere } from './atmosphere';
import { FALLBACK_LIVERY, LIVERIES, MODEL_NATION, nationOf, type MarkSpot, type Nation } from './liveries';
import { skinMaterial, type SkinInfo } from './skin';
import { LAMP, LampSet } from './lamps';
import { pylonSpan, slipperTank, storeGeometry, type Mount, type StoreColors } from './storeModels';
import type { TexDone, TexJob } from './texWorker';

type V3 = [number, number, number];
type Geo = THREE.BufferGeometry;

/** Ayrıntı düzeyi: 0 low-poly (düşük kalite), 1 yüksek. cached() model kurarken ayarlar. */
let DETAIL = 1;
/** Yüksek ayrıntıda ek çözünürlük çarpanı (videosu çekilen uçaklarda daha çok kenar ve profil noktası). */
let RES = 1;
const HIRES: Record<string, number> = { b29: 1.25, a26: 1.35, lancaster: 1.25, halifax: 1.25, b17: 1.25, b25: 1.3, ju88: 1.3, he111: 1.3, blenheim: 1.4, pe2: 1.4, p38: 1.4, mosquito: 1.4, whirlwind: 1.4, beaufighter: 1.25, hornet: 1.2, bf110: 1.4, ad4: 1.5, sb2c: 1.5, sbd: 1.5, ju87d: 1.5, ju87b: 1.5, hs123: 1.5, il10: 1.5, il2m3: 1.5, il2: 1.5, seafury: 1.5, a6m: 1.5, a6m5: 1.5, i16: 1.5, f8f: 1.5, f4u: 1.5, f6f: 1.5, p40: 1.5, la7: 1.5, yak3: 1.5, p47: 1.5, typhoon: 1.5, fw190: 1.5, p51d: 1.5, bf109g: 1.5, bf109f: 1.5, bf109e: 1.5, hurricane: 1.5, seahurricane: 1.5, hurricane4: 1.5, spitfire: 1.5, spitfire5: 1.5, spitfire9: 1.5, spitfire14: 1.5, tempest: 1.5, mig15: 2.4, mig15ddr: 2.4, sabre: 1.6, sabre40: 1.6, f84: 1.6, p80: 1.6, me262: 1.6, me262u4: 1.6, kikka: 1.6, meteor: 1.6, meteor8: 1.6, attacker: 1.6, vampire: 1.6, he162: 1.6, ar234: 1.25, canberra: 1.5, il28: 1.5, ar234c: 1.5, b57b: 1.5, tu14: 1.5 };
/** Dönel parçaların kenar sayısı ayrıntıya göre. */
const sg = (n: number) => (DETAIL ? Math.round(n * 2.25 * RES) : n);

/** Profil yumuşatma (Chaikin köşe kesme, uçlar sabit): taşma yapmaz, kırık çizgi kavise döner. */
function chaikin(p: [number, number][], it: number): [number, number][] {
  let a = p;
  for (let k = 0; k < it; k++) {
    const b: [number, number][] = [a[0]];
    for (let i = 0; i < a.length - 1; i++) {
      const [z0, r0] = a[i];
      const [z1, r1] = a[i + 1];
      b.push([z0 * 0.75 + z1 * 0.25, r0 * 0.75 + r1 * 0.25], [z0 * 0.25 + z1 * 0.75, r0 * 0.25 + r1 * 0.75]);
    }
    b.push(a[a.length - 1]);
    a = b;
  }
  return a;
}

/** Geometriyi cam ya da koyu parça olarak işaretle (ayrı malzemeyle çizilir). */
function tag(g: Geo, part: 'glass' | 'dark'): Geo {
  g.userData.part = part;
  return g;
}

/** Eklem bilgisi: ad, dönme noktası (model ekseninde), gövde siluetinin parçası mı, menteşe ekseni (varsa). */
interface JointTag { name: string; pivot: V3; big: boolean; axis?: V3 }

/**
 * Hareketli parça (eklem): pervane, taret, kumanda yüzeyi, kapak, değişken açılı kanat. Eklemin parçaları sabit
 * gövdeden ayrı, kendi içinde türlerine göre birleşir (kaç parça olursa olsun gövde, cam ve ayrıntı için en çok üç
 * çizim); grup pivot noktasında durur, oyun onu döndürür (model.joints[ad]). Geometri model ekseninde kalır: boya
 * deseni ve armalar dönen parçada kaymaz. big: siluetin parçası (kanat gibi), uzakta da çizilir; değilse küçük
 * ayrıntı sayılır, ekranda küçük kalan uçakta gizlenir. Yapılardaki dönen top ve antenler de aynı ilkeyle kurulu.
 */
function joint(name: string, pivot: V3, geos: Geo[], big = false, axis?: V3): Geo[] {
  const j: JointTag = { name, pivot, big, axis };
  for (const g of geos) g.userData.joint = j;
  return geos;
}

/** İniş takımı kaydı (yere oturtma ve ölçüm): tekerlekler (aks X ekseninde) ve bacakların gövdeye bağlandığı uçlar, model ekseninde. */
export interface GearWheel { x: number; y: number; z: number; r: number; w: number }
export interface GearPoint { x: number; y: number; z: number; what: 'leg' | 'stay' | 'nose' | 'tail' }
export interface GearRec { wheels: GearWheel[]; points: GearPoint[] }
/** baseModel kurarken açık: tekerlek ve takım kurucuları buraya yazar. */
let gearSink: GearRec | null = null;
function notePoint(p: THREE.Vector3, what: GearPoint['what']): void {
  gearSink?.points.push({ x: p.x, y: p.y, z: p.z, what });
}
/** Model tanımının içinde elle kurulan takımın bağlantı ucu (parça listesine boş girer). */
function gearMark(p: THREE.Vector3, what: GearPoint['what']): Geo[] {
  notePoint(p, what);
  return [];
}

/** 8 köşeli kutu benzeri gövde (0-3 alt halka, 4-7 üst halka, aynı sırada). */
function hexa(v: V3[]): Geo {
  const quads = [
    [0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0],
  ];
  const pos: number[] = [];
  for (const [a, b, c, d] of quads) pos.push(...v[a], ...v[b], ...v[c], ...v[a], ...v[c], ...v[d]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return g;
}

/** Kanat istasyonu: x yanal uzaklık, z hücum kenarı, c veter, y yükseklik, t kalınlık. */
interface Station { x: number; z: number; c: number; y: number; t: number }

/** İstasyonlar arası kanat dilimleri, iki yana simetrik. */
/** Aynalanan parçada üçgen sırasını çevir (yüzey normalleri dışa baksın: aydınlatma ve karın boyası doğru olsun). */
function flipWinding(g: Geo): Geo {
  const p = g.getAttribute('position');
  for (let i = 0; i < p.count; i += 3) {
    const x = p.getX(i + 1);
    const y = p.getY(i + 1);
    const z = p.getZ(i + 1);
    p.setXYZ(i + 1, p.getX(i + 2), p.getY(i + 2), p.getZ(i + 2));
    p.setXYZ(i + 2, x, y, z);
  }
  return g;
}

/** Profil kesitinin veter noktaları (0 hücum, 1 firar kenarı), kosinüs aralıklı: burun yuvarlaklığı sık örneklenir. */
let AF_N = 10;
const afX = (n: number) => Array.from({ length: n + 1 }, (_, i) => 0.5 * (1 - Math.cos((Math.PI * i) / n)));
let AF_X = afX(AF_N);
/** Profil nokta sayısı (RES ile): cached() ayarlar, bitince 10'a döner. */
function setAirfoilRes(n: number): void {
  if (n === AF_N) return;
  AF_N = n;
  AF_X = afX(n);
}
/** NACA 00xx yarım kalınlık (tam kalınlık 1 için; en kalın yer %30 veterde 0,5), firar kenarında 0. */
const nacaT = (x: number) => 5 * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4);

/** Profil kesiti: hücum kenarı noktası, veter (−z yönünde), kalınlık (m). */
interface Section { le: THREE.Vector3; c: number; t: number }

/**
 * Taşıyıcı yüzeyin veter aralığı [x0, x1] (0 hücum, 1 firar kenarı): kesitler aynı profilden kesilir, böylece ana yüzey
 * ve kumanda yüzeyi aynı kalınlıkta birleşir (aralarında yalnız menteşe aralığı kalır). Eğri yüz pürüzsüz, kesik kenar
 * (ana yüzeyin arkası, kumanda yüzeyinin önü) ve iki uç düz yüzle kapanır (keskin köşe).
 */
function airfoilPart(secs: Section[], thick: THREE.Vector3, x0: number, x1: number): Geo {
  const M = AF_N;
  const xs = AF_X.map((a) => x0 + (x1 - x0) * a);
  const sharedLe = x0 === 0;
  const pt = (s: Section, x: number, up: boolean) => {
    const h = s.t * nacaT(x) * (up ? 1 : -1) + s.t * 0.12 * Math.sin(Math.PI * x);
    return new THREE.Vector3(s.le.x + thick.x * h, s.le.y + thick.y * h, s.le.z - s.c * x + thick.z * h);
  };
  // Halka: üst yüz x1 → x0, alt yüz x0 → x1 (hücum kenarından kesilmemişse burun noktası ortak)
  const ring = (s: Section) => [
    ...xs.slice().reverse().map((x) => pt(s, x, true)),
    ...xs.slice(sharedLe ? 1 : 0).map((x) => pt(s, x, false)),
  ];
  const rings = secs.map(ring);
  const R = rings[0].length;
  const cut = sharedLe ? -1 : M; // kumanda yüzeyinde ön kesik: M (üst x0) ile M+1 (alt x0) arası
  const pos: number[] = [];
  for (const r of rings) for (const p of r) pos.push(p.x, p.y, p.z);
  const surf: number[] = [];
  for (let i = 0; i < rings.length - 1; i++) {
    for (let k = 0; k < R - 1; k++) {
      if (k === cut) continue;
      const a = i * R + k;
      const b = (i + 1) * R + k;
      surf.push(a, b, a + 1, a + 1, b, b + 1);
    }
  }
  // Üst yüzün ortasındaki üçgen kalınlık yönüne baksın
  const P = (i: number) => new THREE.Vector3(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
  const mid = Math.floor(M * 0.5) * 6;
  const n0 = P(surf[mid + 1]).sub(P(surf[mid])).cross(P(surf[mid + 2]).sub(P(surf[mid])));
  if (n0.dot(thick) < 0) for (let i = 0; i < surf.length; i += 3) [surf[i + 1], surf[i + 2]] = [surf[i + 2], surf[i + 1]];
  const sg0 = new THREE.BufferGeometry();
  sg0.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  sg0.setIndex(surf);
  sg0.computeVertexNormals();
  const smooth = sg0.toNonIndexed();
  // Düz yüzler: kesik kenar şeritleri ve iki uç kapağı, istenen yöne bakacak sarımla
  const flat: number[] = [];
  const tri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, want: THREE.Vector3) => {
    const n = b.clone().sub(a).cross(c.clone().sub(a));
    if (n.dot(want) < 0) [b, c] = [c, b];
    flat.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
  };
  const chord = new THREE.Vector3(0, 0, -1);
  for (let i = 0; i < rings.length - 1; i++) {
    const [ra, rb] = [rings[i], rings[i + 1]];
    if (sharedLe) {
      // Arka kesik: üst x1 (0) ile alt x1 (R-1)
      tri(ra[0], rb[0], ra[R - 1], chord);
      tri(ra[R - 1], rb[0], rb[R - 1], chord);
    } else {
      const want = chord.clone().negate();
      tri(ra[M], rb[M], ra[M + 1], want);
      tri(ra[M + 1], rb[M], rb[M + 1], want);
    }
  }
  const span = secs[secs.length - 1].le.clone().sub(secs[0].le).normalize();
  for (const [r, want] of [[rings[0], span.clone().negate()], [rings[rings.length - 1], span]] as [THREE.Vector3[], THREE.Vector3][]) {
    const c = r.reduce((s, p) => s.add(p), new THREE.Vector3()).divideScalar(r.length);
    for (let k = 0; k < R; k++) tri(c, r[k], r[(k + 1) % R], want);
  }
  const fg = new THREE.BufferGeometry();
  fg.setAttribute('position', new THREE.Float32BufferAttribute(flat, 3));
  fg.computeVertexNormals();
  return mergeGeometries([smooth, fg], false)!;
}

/**
 * Taşıyıcı yüzey (kanat, yatay ve dikey kuyruk): kesitler arası pürüzsüz profil yüzeyi, uçta kapak. thick: kalınlık
 * yönü (kanatta yukarı, dikey kuyrukta yan); üst yüzün normali bu yöne bakacak biçimde sarılır. Firar kenarında üst
 * ve alt yüz ayrı köşe: keskin kenar.
 */
function airfoilSurface(secs: Section[], thick: THREE.Vector3): Geo {
  const R = AF_N * 2 + 1;
  const pos: number[] = [];
  const ring = (s: Section) => {
    for (let k = 0; k < R; k++) {
      const up = k <= AF_N;
      const x = AF_X[up ? AF_N - k : k - AF_N];
      const h = s.t * nacaT(x) * (up ? 1 : -1) + s.t * 0.12 * Math.sin(Math.PI * x);
      pos.push(s.le.x + thick.x * h, s.le.y + thick.y * h, s.le.z - s.c * x + thick.z * h);
    }
  };
  for (const s of secs) ring(s);
  // Uç kapağı: son kesitin kopyası (kenarı keskin kalsın) ve ortası
  ring(secs[secs.length - 1]);
  const last = secs[secs.length - 1];
  const capC = pos.length / 3;
  pos.push(last.le.x, last.le.y, last.le.z - last.c * 0.4);
  const surf: number[] = [];
  for (let i = 0; i < secs.length - 1; i++) {
    for (let k = 0; k < R - 1; k++) {
      const a = i * R + k;
      const b = (i + 1) * R + k;
      surf.push(a, b, a + 1, a + 1, b, b + 1);
    }
  }
  const cap = secs.length * R;
  const capIdx: number[] = [];
  for (let k = 0; k < R - 1; k++) capIdx.push(cap + k, capC, cap + k + 1);
  capIdx.push(cap + R - 1, capC, cap);
  const P = (i: number) => new THREE.Vector3(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
  const triN = (list: number[], t: number) => {
    const a = P(list[t]);
    return P(list[t + 1]).sub(a).cross(P(list[t + 2]).sub(a));
  };
  const flip = (list: number[]) => {
    for (let i = 0; i < list.length; i += 3) [list[i + 1], list[i + 2]] = [list[i + 2], list[i + 1]];
  };
  // Sarım yönü: üst yüzün orta veterdeki üçgeni kalınlık yönüne, uç kapağı açıklık yönüne baksın
  const mid = Math.round(AF_N * 0.45) * 6;
  if (secs.length > 1 && triN(surf, mid).dot(thick) < 0) flip(surf);
  const out = secs.length > 1 ? last.le.clone().sub(secs[secs.length - 2].le) : thick;
  if (triN(capIdx, Math.round(AF_N / 2) * 3).dot(out) < 0) flip(capIdx);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex([...surf, ...capIdx]);
  g.computeVertexNormals();
  return g;
}

function wingFrom(st: Station[]): Geo[] {
  const out: Geo[] = [];
  // Kök dilimi gövdenin içine uzat: gövde kuyruğa doğru daralınca kanat kökünde boşluk kalmasın
  if (st.length && st[0].x > 0.05) st = [{ ...st[0], x: st[0].x * 0.3 }, ...st];
  if (DETAIL) {
    for (const s of [1, -1]) {
      out.push(airfoilSurface(st.map((p) => ({ le: new THREE.Vector3(s * p.x, p.y, p.z), c: p.c, t: p.t })), new THREE.Vector3(0, 1, 0)));
    }
    return out;
  }
  for (let i = 0; i < st.length - 1; i++) {
    const a = st[i];
    const b = st[i + 1];
    for (const s of [1, -1]) {
      const g = hexa([
        [s * a.x, a.y - a.t / 2, a.z], [s * a.x, a.y - a.t / 2, a.z - a.c], [s * b.x, b.y - b.t / 2, b.z - b.c], [s * b.x, b.y - b.t / 2, b.z],
        [s * a.x, a.y + a.t / 2, a.z], [s * a.x, a.y + a.t / 2, a.z - a.c], [s * b.x, b.y + b.t / 2, b.z - b.c], [s * b.x, b.y + b.t / 2, b.z],
      ]);
      out.push(s < 0 ? flipWinding(g) : g);
    }
  }
  return out;
}

interface WingOpts {
  /** Kök: gövde kenarı (x), hücum kenarı z, veter, y. */
  x0: number;
  z: number;
  root: number;
  y: number;
  /** Yarı açıklık ucu (x). */
  tipX: number;
  tip: number;
  /** Uçta hücum kenarının geri kayması (m). */
  sweep: number;
  dihedral: number;
  t: number;
  /** Kalınlığın uca doğru azalma oranı (controlWing; varsayılan 0,55). */
  tTaper?: number;
  shape?: 'tapered' | 'elliptic' | 'rounded' | 'gull';
  /** Martı kanatta kırılma noktası (açıklık oranı) ve iç panel dihedrali (negatif: ters martı). */
  breakAt?: number;
  innerDihedral?: number;
}

const tanD = (deg: number) => Math.tan((deg * Math.PI) / 180);

function wing(w: WingOpts): Geo[] {
  // Yatay kuyruk, yükselen gövde ekseniyle birlikte kalkar (ana kanatta kaldırma sıfır)
  const o = { ...w, y: w.y + tailLift(w.z - w.root * 0.5) };
  const span = o.tipX - o.x0;
  const st: Station[] = [];
  const shape = o.shape ?? 'tapered';
  if (shape === 'elliptic') {
    // Hücum ve firar kenarı eğri, uçlar yuvarlak
    const fs = DETAIL ? [0, 0.2, 0.36, 0.5, 0.62, 0.72, 0.8, 0.87, 0.92, 0.96, 0.985, 1] : [0, 0.35, 0.62, 0.82, 0.94, 1];
    for (const f of fs) {
      const c = Math.max(o.root * Math.sqrt(1 - f * f * 0.97), o.root * 0.12);
      const zMid = o.z - o.root * 0.32 - o.sweep * f;
      st.push({ x: o.x0 + span * f, z: zMid + c * 0.32, c, y: o.y + span * f * tanD(o.dihedral), t: o.t * (1 - 0.65 * f) });
    }
  } else if (shape === 'gull') {
    const b = o.breakAt ?? 0.3;
    const yb = o.y + span * b * tanD(o.innerDihedral ?? 14);
    const cb = o.root + (o.tip - o.root) * b * 0.5;
    st.push({ x: o.x0, z: o.z, c: o.root, y: o.y, t: o.t });
    st.push({ x: o.x0 + span * b, z: o.z - o.sweep * b, c: cb, y: yb, t: o.t * 0.9 });
    st.push({ x: o.x0 + span * 0.93, z: o.z - o.sweep * 0.93, c: cb + (o.tip - cb) * 0.9, y: yb + span * (0.93 - b) * tanD(o.dihedral), t: o.t * 0.45 });
    st.push({ x: o.tipX, z: o.z - o.sweep - o.tip * 0.12, c: o.tip * 0.6, y: yb + span * (1 - b) * tanD(o.dihedral), t: o.t * 0.3 });
  } else {
    st.push({ x: o.x0, z: o.z, c: o.root, y: o.y, t: o.t });
    if (shape === 'rounded' && DETAIL) {
      // Yuvarlak uç: son %10 açıklıkta veter çeyrek daire gibi kısalır
      const at = (f: number, cm: number, back: number, tm: number) => st.push({
        x: o.x0 + span * f, z: o.z - o.sweep * f - o.tip * back, c: (o.root + (o.tip - o.root) * f) * cm,
        y: o.y + span * f * tanD(o.dihedral), t: o.t * tm,
      });
      at(0.5, 1, 0, 0.75);
      at(0.9, 1, 0, 0.5);
      at(0.95, 0.9, 0.04, 0.42);
      at(0.98, 0.74, 0.1, 0.34);
      at(1, 0.5, 0.2, 0.25);
    } else if (shape === 'rounded') {
      const f = 0.92;
      st.push({ x: o.x0 + span * f, z: o.z - o.sweep * f, c: o.root + (o.tip - o.root) * f, y: o.y + span * f * tanD(o.dihedral), t: o.t * 0.5 });
      st.push({ x: o.tipX, z: o.z - o.sweep - o.tip * 0.15, c: o.tip * 0.55, y: o.y + span * tanD(o.dihedral), t: o.t * 0.3 });
    } else {
      st.push({ x: o.tipX, z: o.z - o.sweep, c: o.tip, y: o.y + span * tanD(o.dihedral), t: o.t * 0.45 });
    }
  }
  return wingFrom(st);
}

interface Fin {
  x?: number; y0: number; z0: number; h: number; root: number; tip: number; sweep: number; t: number;
  /** Dışa yatma açısı (derece). x verilirse çift kuyruk üretilir. */
  cant?: number;
}

function fins(fin: Fin): Geo[] {
  const f = { ...fin, y0: fin.y0 + tailLift(fin.z0 - fin.root * 0.5) };
  const sides = f.x ? [1, -1] : [1];
  return sides.map((s) => {
    const c = (((f.cant ?? 0) * Math.PI) / 180) * s;
    const x0 = (f.x ?? 0) * s;
    const x1 = x0 + Math.sin(c) * f.h;
    const y1 = f.y0 + Math.cos(c) * f.h;
    const nx = Math.cos(c);
    const ny = -Math.sin(c);
    const chordMid = (f.root + f.tip) / 2;
    finSink.push({
      x: x1, yTop: y1, yRoot: f.y0, zTop: f.z0 - f.sweep - f.tip * 0.35, zMid: f.z0 - f.sweep * 0.5 - chordMid * 0.5, chordMid,
    });
    if (DETAIL) {
      // Profilli dikey kuyruk: kök gövdeye gömülü, uç yuvarlatılmış
      const at = (k: number, cm: number, back: number, tm: number): Section => ({
        le: new THREE.Vector3(x0 + (x1 - x0) * k, f.y0 - 0.25 + (y1 - f.y0 + 0.25) * k, f.z0 - f.sweep * k - f.tip * back),
        c: (f.root + (f.tip - f.root) * k) * cm,
        t: f.t * (1 - 0.5 * k) * tm,
      });
      return airfoilSurface([at(0, 1, 0, 1), at(0.5, 1, 0, 1), at(0.9, 1, 0, 1), at(0.96, 0.88, 0.05, 0.85), at(1, 0.6, 0.18, 0.6)], new THREE.Vector3(nx, ny, 0));
    }
    const rt = f.t / 2;
    const tt = f.t / 4;
    const zl0 = f.z0;
    const zt0 = f.z0 - f.root;
    const zl1 = f.z0 - f.sweep;
    const zt1 = f.z0 - f.sweep - f.tip;
    // Dikey kuyruk gövdeye hafif gömülür (arada ışık sızmasın)
    const g = hexa([
      [x0 - nx * rt, f.y0 - 0.25 - ny * rt, zl0], [x0 - nx * rt, f.y0 - 0.25 - ny * rt, zt0],
      [x1 - nx * tt, y1 - ny * tt, zt1], [x1 - nx * tt, y1 - ny * tt, zl1],
      [x0 + nx * rt, f.y0 - 0.25 + ny * rt, zl0], [x0 + nx * rt, f.y0 - 0.25 + ny * rt, zt0],
      [x1 + nx * tt, y1 + ny * tt, zt1], [x1 + nx * tt, y1 + ny * tt, zl1],
    ]);
    return s < 0 ? flipWinding(g) : g;
  });
}


interface BodyOpts { x?: number; y?: number; z?: number; sx?: number; sy?: number; rot?: number; smooth?: boolean }

/** Dönel gövde. profile: [z, yarıçap] çiftleri (burundan kuyruğa); smooth: yüksek ayrıntıda profil kavislenir. */
function body(profile: [number, number][], seg = 8, o: BodyOpts = {}): Geo {
  const prof = DETAIL && o.smooth ? chaikin(profile, 2) : profile;
  const pts = prof.map(([z, r]) => new THREE.Vector2(Math.max(r, 0.001), z));
  const g = new THREE.LatheGeometry(pts, sg(seg), o.rot ?? 0);
  g.rotateX(Math.PI / 2);
  g.scale(o.sx ?? 1, o.sy ?? 1, 1);
  g.translate(o.x ?? 0, o.y ?? 0, o.z ?? 0);
  return g;
}

/** Çok boyutlu Chaikin (uçlar sabit). */
function chaikinN(p: number[][], it: number): number[][] {
  let a = p;
  for (let k = 0; k < it; k++) {
    const b: number[][] = [a[0]];
    for (let i = 0; i < a.length - 1; i++) {
      b.push(a[i].map((v, j) => v * 0.75 + a[i + 1][j] * 0.25), a[i].map((v, j) => v * 0.25 + a[i + 1][j] * 0.75));
    }
    b.push(a[a.length - 1]);
    a = b;
  }
  return a;
}


/**
 * Kuyruk yükselmesi: son kurulan gövdenin ekseninin z'deki yüksekliği (fuselage() ayarlar, cached() sıfırlar).
 * Yatay ve dikey kuyruk buna göre yukarı taşınır: model tanımlarındaki kuyruk yükseklikleri eksene göre kalır.
 */
let tailLift: (z: number) => number = () => 0;

function box(w: number, h: number, l: number, x: number, y: number, z: number): Geo {
  const g = new THREE.BoxGeometry(w, h, l);
  g.translate(x, y, z);
  return g;
}

const mirror = (x: number, make: (x: number) => Geo) => [make(x), make(-x)];

/**
 * Kanopi çerçeveleri: canopy() üretir, model kurulduktan sonra koyu parçalara eklenir (her model tanımına ayrı ayrı
 * eklemek gerekmesin). cached() her model için boşaltır.
 */
let frameSink: Geo[] = [];
/** Kanopiler ve dikey kuyruk tepeleri (pilot, anten direği ve teli için); cached() her model için boşaltır. */
/** İlk kanopiye mürettebat oturur; crew işaretli ek kayıtlara da (ikinci koltuk, navigatör, kuyruk nişancısı). */
interface CanopyRec { z: number; len: number; h: number; y: number; w: number; bubble: boolean; crew?: boolean }
/** Dikey kuyruk: uç x'i, tepe ve kök yüksekliği, tepe noktasının z'si, orta yükseklikte veter ortası ve veter. */
interface FinRec { x: number; yTop: number; yRoot: number; zTop: number; zMid: number; chordMid: number }
let canopySink: CanopyRec[] = [];
let finSink: FinRec[] = [];

/** Menteşe aralığı (veter oranı): ana yüzeyle kumanda yüzeyi arasında ince çizgi. */
const HINGE_GAP = 0.005;

/** Sivrilen yüzeyin açıklık oranı f'deki kesiti (wing() ile aynı biçim); side +1 sol (+x), −1 sağ. */
function taperSec(w: WingOpts, f: number, side: number): Section {
  const span = w.tipX - w.x0;
  return {
    le: new THREE.Vector3(side * (w.x0 + span * f), w.y + tailLift(w.z - w.root * 0.5) + span * f * tanD(w.dihedral), w.z - w.sweep * f),
    c: w.root + (w.tip - w.root) * f,
    t: w.t * (1 - (w.tTaper ?? 0.55) * f),
  };
}

/** Kesitin veterin x'indeki orta çizgi noktası (menteşe). */
function chordPt(s: Section, thick: THREE.Vector3, x: number): THREE.Vector3 {
  const h = s.t * 0.12 * Math.sin(Math.PI * x);
  return new THREE.Vector3(s.le.x + thick.x * h, s.le.y + thick.y * h, s.le.z - s.c * x + thick.z * h);
}

/**
 * Menteşe aralığının ortasında koyu şerit: aralıktan arkası (gök) görünmesin, menteşe ince koyu çizgi olsun. Yüzey
 * kesitleri boyunca, iki yüzü de dolu.
 */
function hingeStrip(secs: Section[], thick: THREE.Vector3, xh: number): Geo {
  const pos: number[] = [];
  const put = (...ps: THREE.Vector3[]) => {
    for (const p of ps) pos.push(p.x, p.y, p.z);
  };
  for (let i = 0; i < secs.length - 1; i++) {
    const a = chordPt(secs[i], thick, xh);
    const b = chordPt(secs[i], thick, xh + HINGE_GAP);
    const c = chordPt(secs[i + 1], thick, xh);
    const d = chordPt(secs[i + 1], thick, xh + HINGE_GAP);
    put(a, b, c, c, b, d, a, c, b, c, d, b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return tag(g, 'dark');
}

/**
 * Kumanda yüzeyli kanat ya da yatay kuyruk (iki yan). parts: açıklık parçaları [f0, f1, ad]: adlı parçada veterin
 * xh'tan arkası eklem (ad + 'L' sol/+x, 'R'; menteşe ekseni iki yanda da +x'e bakar, pozitif açı firar kenarını
 * kaldırır), önü sabit; ad null ise tam veter (kumanda yüzeyleri arası, uç). İki parça aynı profilden kesilir.
 * roundTip: uçta düz kapak yerine yuvarlanan parça, boyu katsayıyla (son f = 1 olmalı; 0 düz kapak).
 */
/**
 * Hücum kenarı yarıkları (slat): veterin önündeki `c` payı, açıklık aralıklarında (`at`, kanat payı 0..1) ayrı parça. Yarık
 * kavisli rayında öne ve aşağı kayar: eklem ekseni yarığın arkasında ve kanadın altında (rayın yay merkezi), adları
 * `slat<i>L/R` (gameRenderer.ts animateParts yavaş uçuşta ve yerde açar).
 */
interface Slats { c: number; at: [number, number][] }

function controlWing(w: WingOpts, xh: number, parts: [number, number, string | null][], roundTip = 0, slat?: Slats): Geo[] {
  const up = new THREE.Vector3(0, 1, 0);
  const out: Geo[] = [];
  // Ana yüzey: yarık önündeki açıklık aralıklarında hücum kenarı yarığın arkasından başlar
  const main = (f0: number, f1: number, x1: number, s: number) => {
    const cuts = [f0, ...(slat?.at.flat().filter((f) => f > f0 + 1e-6 && f < f1 - 1e-6) ?? []), f1].sort((a, b) => a - b);
    for (let i = 0; i < cuts.length - 1; i++) {
      const [a0, a1] = [cuts[i], cuts[i + 1]];
      const lead = slat?.at.some(([u0, u1]) => a0 >= u0 - 1e-6 && a1 <= u1 + 1e-6) ? slat.c : 0;
      out.push(airfoilPart([taperSec(w, a0, s), taperSec(w, a1, s)], up, lead, x1));
    }
  };
  for (const s of [1, -1]) {
    for (const [f0, f1, name] of parts) {
      const secs = [taperSec(w, f0, s), taperSec(w, f1, s)];
      if (!name) {
        main(f0, f1, 1, s);
        continue;
      }
      main(f0, f1, xh, s);
      out.push(hingeStrip(secs, up, xh));
      const a = chordPt(secs[0], up, xh + HINGE_GAP);
      const ax = chordPt(secs[1], up, xh + HINGE_GAP).sub(a).multiplyScalar(s);
      out.push(...joint(`${name}${s > 0 ? 'L' : 'R'}`, [a.x, a.y, a.z], [airfoilPart(secs, up, xh + HINGE_GAP, 1)], true, [ax.x, ax.y, ax.z]));
    }
    if (roundTip) {
      const t = taperSec(w, 1, s);
      // Uç kesitinden dışa: veter hücum kenarından da firar kenarından da kısalır, kalınlık incelir
      const cap = ([dx, cm, back, tm]: number[]): Section => ({
        le: new THREE.Vector3(t.le.x + s * dx * roundTip * t.c, t.le.y, t.le.z - t.c * back), c: t.c * cm, t: t.t * tm,
      });
      out.push(airfoilPart([t, ...[[0.018, 0.96, 0.012, 0.86], [0.04, 0.86, 0.05, 0.66], [0.056, 0.68, 0.13, 0.44], [0.066, 0.4, 0.27, 0.22]].map(cap)], up, 0, 1));
    }
    slat?.at.forEach(([u0, u1], i) => {
      const secs = [taperSec(w, u0, s), taperSec(w, u1, s)];
      const m = taperSec(w, (u0 + u1) / 2, s);
      // Yay merkezi: hücum kenarının 0,1 veter arkasında, 0,4 veter altında; 0,2 rad açılınca yarık ~0,08 veter öne, ~0,03 aşağı
      const pivot: V3 = [m.le.x, m.le.y - m.c * 0.4, m.le.z - m.c * 0.1];
      const ax = secs[1].le.clone().sub(secs[0].le).multiplyScalar(s);
      out.push(...joint(`slat${i}${s > 0 ? 'L' : 'R'}`, pivot, [airfoilPart(secs, up, 0, slat.c)], true, [ax.x, ax.y, ax.z]));
    });
  }
  return out;
}

/** Dikey kuyruk kesiti (fins() ile aynı biçim): yükseklik oranı k, veter ve kalınlık çarpanı, uçta geri kayma. */
function finSec(f: Fin, k: number, cm = 1, back = 0, tm = 1): Section {
  const y0 = f.y0 + tailLift(f.z0 - f.root * 0.5);
  return { le: new THREE.Vector3(0, y0 - 0.25 + (f.h + 0.25) * k, f.z0 - f.sweep * k - f.tip * back), c: (f.root + (f.tip - f.root) * k) * cm, t: f.t * (1 - 0.5 * k) * tm };
}

/**
 * İstikamet dümenli dikey kuyruk (ortada, tek): [k0, k1] yükseklik aralığında veterin xh'tan arkası 'rudder' eklemi
 * (menteşe ekseni yukarı), altı ve yuvarlak tepesi tam veter. Arma ve anten yerleri için finSink'e yazar.
 */
function controlFin(f: Fin, xh: number, k0: number, k1: number): Geo[] {
  const side = new THREE.Vector3(1, 0, 0);
  const y0 = f.y0 + tailLift(f.z0 - f.root * 0.5);
  const chordMid = (f.root + f.tip) / 2;
  finSink.push({ x: 0, yTop: y0 + f.h, yRoot: y0, zTop: f.z0 - f.sweep - f.tip * 0.35, zMid: f.z0 - f.sweep * 0.5 - chordMid * 0.5, chordMid });
  const a = finSec(f, k0);
  const b = finSec(f, k1);
  const h0 = chordPt(a, side, xh + HINGE_GAP);
  const ax = chordPt(b, side, xh + HINGE_GAP).sub(h0);
  return [
    airfoilPart([finSec(f, 0), a], side, 0, 1),
    airfoilPart([a, b], side, 0, xh),
    hingeStrip([a, b], side, xh),
    ...joint('rudder', [h0.x, h0.y, h0.z], [airfoilPart([a, b], side, xh + HINGE_GAP, 1)], true, [ax.x, ax.y, ax.z]),
    airfoilPart([b, finSec(f, 0.965, 0.88, 0.05, 0.85), finSec(f, 1, 0.6, 0.18, 0.6)], side, 0, 1),
  ];
}

/**
 * Çizimden alınan dikey kuyruk (ortada, tek): yükseklik başına [y, hücum kenarı z, veter], alttan üste (ilk kesit
 * gövdeye gömülü). [i0, i1] kesitleri arasında veterin xh'tan arkası 'rudder' eklemi. Kalınlık tepeye doğru incelir.
 */
function jetFin(raw: [number, number, number][], t: number, xh: number, r0: number, r1: number, x = 0, rudder = 'rudder', lean = 0, yRef = 0): Geo[] {
  const side = new THREE.Vector3(1, 0, 0);
  // Yüksek ayrıntıda kesitler yumuşar (kenar köşeli kalmasın); dümen sınırları en yakın kesite
  const list = (DETAIL ? chaikinN(raw, 2) : raw) as [number, number, number][];
  const near = (y: number) => list.reduce((b, q, i) => (Math.abs(q[0] - y) < Math.abs(list[b][0] - y) ? i : b), 0);
  const i0 = near(raw[r0][0]);
  const i1 = near(raw[r1][0]);
  const y0 = list[0][0];
  const top = list[list.length - 1];
  const mid = list[Math.floor(list.length / 2)];
  finSink.push({ x, yTop: top[0], yRoot: list[1][0], zTop: top[1] - top[2] * 0.35, zMid: mid[1] - mid[2] * 0.5, chordMid: mid[2] });
  const secs: Section[] = list.map(([y, le, c]) => ({ le: new THREE.Vector3(x + lean * (y - yRef), y, le), c, t: t * (1 - (0.6 * (y - y0)) / (top[0] - y0)) }));
  const span = secs.slice(i0, i1 + 1);
  const h0 = chordPt(secs[i0], side, xh + HINGE_GAP);
  const ax = chordPt(secs[i1], side, xh + HINGE_GAP).sub(h0);
  return [
    airfoilPart(secs.slice(0, i0 + 1), side, 0, 1),
    airfoilPart(span, side, 0, xh),
    hingeStrip(span, side, xh),
    ...joint(rudder, [h0.x, h0.y, h0.z], [airfoilPart(span, side, xh + HINGE_GAP, 1)], true, [ax.x, ax.y, ax.z]),
    airfoilPart(secs.slice(i1), side, 0, 1),
  ];
}

/**
 * Düz menteşeli dikey kuyruk (pervaneli uçaklar): menteşe gerçekteki gibi dik, sabit kısım ve dümen kendi sınırlarından
 * çizilir. fin: [y, hücum kenarı z], rudder: [y, firar kenarı z], alttan üste; dümen gövdenin altına da inebilir. İki
 * parça menteşede aynı kalınlıkta birleşir. Menteşe boyunca koyu direk aralığı örter. Tek kuyrukta (x = 0) gövde verilir:
 * çizimin satırları gövde çizgisinin üstünde kalsa da sabit kısım gövdenin içine iner, dümen gövdeye değer; arada boşluk kalmaz.
 */
function hingedFin(hull: JetHull, fin: [number, number][], rudder: [number, number][], hz: number, t0: number, t1: number, x = 0, name = 'rudder'): Geo[] {
  const side = new THREE.Vector3(1, 0, 0);
  const XH = 0.75;
  const fl = (DETAIL ? chaikinN(fin, 2) : fin) as [number, number][];
  const rl = (DETAIL ? chaikinN(rudder, 2) : rudder) as [number, number][];
  const y0 = rl[0][0];
  const y1 = rl[rl.length - 1][0];
  const tAt = (y: number) => t0 + (t1 - t0) * ((y - y0) / (y1 - y0));
  const yMid = (fl[0][0] + fl[fl.length - 1][0]) / 2;
  const mid = fl.reduce((b, q) => (Math.abs(q[0] - yMid) < Math.abs(b[0] - yMid) ? q : b));
  finSink.push({ x, yTop: fl[fl.length - 1][0], yRoot: fl[0][0], zTop: hz, zMid: (mid[1] + hz) / 2, chordMid: mid[1] - hz });
  const fixed: Section[] = fl.map(([y, raw]) => {
    // Çizim satırı menteşeyi geçmesin (ters parça çıkmasın)
    const le = Math.max(raw, hz + 0.02);
    return { le: new THREE.Vector3(x, y, le), c: (le - hz) / XH, t: tAt(y) };
  });
  const moving: Section[] = rl.map(([y, te]) => {
    const c = (hz - te) / (1 - XH);
    return { le: new THREE.Vector3(x, y, hz + XH * c), c, t: tAt(y) };
  });
  let yb = y0;
  if (x === 0) {
    const [, , top, bot] = hull.at(hz);
    const inside = (top + bot) / 2;
    if (inside < fl[0][0]) fixed.unshift({ ...fixed[0], le: fixed[0].le.clone().setY(inside), t: t0 });
    if (top - 0.02 < y0) {
      yb = top - 0.02;
      moving.unshift({ ...moving[0], le: moving[0].le.clone().setY(yb), t: t0 });
    }
  }
  return [
    airfoilPart(fixed, side, 0, XH),
    tag(rod(new THREE.Vector3(x, yb + 0.02, hz), new THREE.Vector3(x, y1 - 0.02, hz), Math.max(t0, t1) * 0.05, 4), 'dark'),
    ...joint(name, [x, (y0 + y1) / 2, hz], [airfoilPart(moving, side, XH + HINGE_GAP, 1)], true, [0, 1, 0]),
  ];
}

/**
 * Ayrık flap: yalnız alt yüzün arka parçası iner, üst yüz yerinde kalır (Hurricane, Spitfire gibi). secs içten dışa, bir
 * yan için; eklem adı name + L/R, firar kenarını indirme yönü controlWing'in flap'iyle aynı.
 */
function splitFlap(secs: Section[], name: string, xh: number, s: number, axisSign = s): Geo[] {
  const low = (q: Section, x: number) => new THREE.Vector3(q.le.x, q.le.y - q.t * nacaT(x) + q.t * 0.12 * Math.sin(Math.PI * x) - 0.005, q.le.z - q.c * x);
  const N = sg(3);
  const pos: number[] = [];
  for (let i = 0; i < secs.length - 1; i++) {
    for (let k = 0; k < N; k++) {
      const x0 = xh + ((1 - xh) * k) / N;
      const x1 = xh + ((1 - xh) * (k + 1)) / N;
      const [a, b, c, d] = [low(secs[i], x0), low(secs[i], x1), low(secs[i + 1], x0), low(secs[i + 1], x1)];
      for (const p of [a, b, c, c, b, d, a, c, b, c, d, b]) pos.push(p.x, p.y, p.z);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  const a = low(secs[0], xh);
  const ax = low(secs[secs.length - 1], xh).sub(a).multiplyScalar(axisSign);
  return joint(`${name}${s > 0 ? 'L' : 'R'}`, [a.x, a.y, a.z], [g], false, [ax.x, ax.y, ax.z]);
}

/** Pike freni: firar kenarında alt yüz levhası (SBD, SB2C); açılınca iki yanda da aşağı iner. */
function rowBrake(rows: WingRow[], x0: number, x1: number, xh: number): Geo[] {
  return [1, -1].flatMap((s) => splitFlap([rowSec(rowAt(rows, x0), s), rowSec(rowAt(rows, x1), s)], 'airbrake', xh, s, 1));
}

/** Yuvarlak kanat ucu çizimden: uç kesitinden dışa [dx (m), hücum kenarı geri kayması (m), veter (m)], kalınlık incelir. */
function wingTip(t: Section, s: number, rows: [number, number, number][]): Geo {
  const up = new THREE.Vector3(0, 1, 0);
  const list = DETAIL ? rows : rows.filter((_, i) => i % 2 === 1);
  const last = rows[rows.length - 1][0];
  const secs: Section[] = list.map(([dx, back, c]) => ({
    le: new THREE.Vector3(t.le.x + s * dx, t.le.y, t.le.z - back), c, t: t.t * (1 - 0.72 * (dx / last) ** 2),
  }));
  return airfoilPart([t, ...secs], up, 0, 1);
}

/**
 * Alt renkte boyanacak parça (takım kapağı, radyatör): boya yüzeyin normaline göre seçildiği için yan yüzler de aşağı
 * eğilir; yalnız bu parçanın ışığı değişir.
 */
function underPaint(g: Geo): Geo {
  const n = g.getAttribute('normal');
  for (let i = 0; i < n.count; i++) {
    const v = new THREE.Vector3(n.getX(i), n.getY(i) - 1.2, n.getZ(i)).normalize();
    n.setXYZ(i, v.x, v.y, v.z);
  }
  return g;
}

/** Bacağa bağlı kapak, çizilen çokgen: [z, y] noktaları; x düzleminde ince levha, alt renkte. */
function legFairing(x: number, pts: [number, number][]): Geo {
  const sh = new THREE.Shape();
  pts.forEach(([z, y], i) => (i ? sh.lineTo(-z, y) : sh.moveTo(-z, y)));
  sh.closePath();
  return underPaint(new THREE.ExtrudeGeometry(sh, { depth: 0.022, bevelEnabled: false }).rotateY(Math.PI / 2).translate(x - 0.011, 0, 0));
}

/** Gövde boyasında ince dikey levha (kuyruk ucunda dümenin altına kalan sabit parça gibi): [z, y] çokgeni, x = 0 ortalı. */
function tailSliver(pts: [number, number][], t: number): Geo {
  const sh = new THREE.Shape();
  pts.forEach(([z, y], i) => (i ? sh.lineTo(-z, y) : sh.moveTo(-z, y)));
  sh.closePath();
  return new THREE.ExtrudeGeometry(sh, { depth: t, bevelEnabled: false }).rotateY(Math.PI / 2).translate(-t / 2, 0, 0);
}

/** Çizimden kanat satırı: [x, y, hücum kenarı z, veter, kalınlık]; uçtan uca sıralı. */
type WingRow = [number, number, number, number, number];

function rowAt(rows: WingRow[], x: number): WingRow {
  for (let i = 0; i < rows.length - 1; i++) {
    if (x <= rows[i + 1][0]) {
      const k = (x - rows[i][0]) / (rows[i + 1][0] - rows[i][0] || 1);
      return rows[i].map((v, j) => v + (rows[i + 1][j] - v) * k) as WingRow;
    }
  }
  return rows[rows.length - 1];
}

const rowSec = (r: WingRow, s: number): Section => ({ le: new THREE.Vector3(s * r[0], r[1], r[2]), c: r[3], t: r[4] });

/**
 * Çizimden satır satır taşıyıcı yüzey (eliptik ya da kırık planlı kanat, yatay kuyruk), iki yan. [a0, a1] açıklığında
 * veterin xh'tan arkası kumanda yüzeyi (name + L/R). Yüksek ayrıntıda satırlar yumuşar. Kök gövde eksenine uzar.
 */
function planWing(raw: WingRow[], o: { xh: number; span: [number, number]; name?: string }): Geo[] {
  const up = new THREE.Vector3(0, 1, 0);
  const list = (DETAIL ? chaikinN(raw, 2) : raw) as WingRow[];
  // Kök gövdenin içine kadar: gövde kanadın arkasında daralsa da aralık kalmaz
  if (list[0][0] > 0.12) list.unshift([0.02, list[0][1], list[0][2], list[0][3], list[0][4]]);
  const near = (x: number) => list.reduce((b, q, i) => (Math.abs(q[0] - x) < Math.abs(list[b][0] - x) ? i : b), 0);
  const i0 = near(o.span[0]);
  const i1 = Math.max(i0 + 1, near(o.span[1]));
  const out: Geo[] = [];
  for (const s of [1, -1]) {
    const secs = list.map((r) => rowSec(r, s));
    const mid = secs.slice(i0, i1 + 1);
    const a = chordPt(mid[0], up, o.xh + HINGE_GAP);
    const ax = chordPt(mid[mid.length - 1], up, o.xh + HINGE_GAP).sub(a).multiplyScalar(s);
    if (i0 > 0) out.push(airfoilPart(secs.slice(0, i0 + 1), up, 0, 1));
    out.push(airfoilPart(mid, up, 0, o.xh), hingeStrip(mid, up, o.xh));
    out.push(...joint(`${o.name ?? 'aileron'}${s > 0 ? 'L' : 'R'}`, [a.x, a.y, a.z], [airfoilPart(mid, up, o.xh + HINGE_GAP, 1)], true, [ax.x, ax.y, ax.z]));
    if (i1 < secs.length - 1) out.push(airfoilPart(secs.slice(i1), up, 0, 1));
  }
  return out;
}

/** Ayrık flap satırlardan: [x0, x1] açıklığı, iki yan. */
function rowFlap(rows: WingRow[], x0: number, x1: number, xh: number, name = 'flap'): Geo[] {
  return [1, -1].flatMap((s) => splitFlap([rowSec(rowAt(rows, x0), s), rowSec(rowAt(rows, (x0 + x1) / 2), s), rowSec(rowAt(rows, x1), s)], name, xh, s));
}

/** Eğik bacakla inen levhalar için: y0'ın altında x, y ile orantılı kayar. */
function slantX(g: Geo, k: number, y0: number): Geo {
  const p = g.getAttribute('position');
  for (let i = 0; i < p.count; i++) p.setX(i, p.getX(i) + k * (y0 - p.getY(i)));
  g.computeVertexNormals();
  return g;
}

interface PropGearOpts {
  /** Üst menteşe (x, y, z), aks (x, y, z), tekerlek yarıçapı ve genişliği, tekerleğin bacağa göre kayması (+ içe). */
  top: V3; axle: V3; rw: number; tw: number; dx: number;
  /** Bacağa bağlı kapak: [z, y] çokgeni; yeri ve eğimi bacaktan (gearDoorOn). */
  door?: { pts: [number, number][] };
  /** Destekler: bacak üstünde oran k'dan gövdeye nokta (x hep +yan için). */
  stays?: { k: number; to: V3 }[];
  /** Dışa toplanır (Spitfire, Bf 109). */
  out?: boolean;
  /** Geriye toplanır (P-40, Lancaster gibi; menteşe yatay). */
  back?: boolean;
  /** Öne toplanır (B-17, B-29). */
  fore?: boolean;
  /** Yan başına çift tekerlek aralığı. */
  twin?: number;
  /** Kauçuk bloklu bacak (Mosquito): amortisör yok, krom piston çizilmez. */
  rubber?: boolean;
}

/**
 * Teker bacağın tam altındaysa (kayma yok, tek teker) bacak lastiğin içinden geçmesin: çatal. h iki bacağın eksenden
 * uzaklığı, k boyunduruğun bacak üstündeki oranı (lastiğin hemen üstü).
 */
function forkOf(o: PropGearOpts, r: number): { h: number; k: number } | null {
  if (o.dx || o.twin) return null;
  const len = o.top[1] - o.axle[1];
  const k = Math.max(0, Math.min(0.7, (o.top[1] - (o.axle[1] + o.rw + 0.05)) / len));
  return { h: o.tw / 2 + r * 0.62 + 0.02, k };
}

/**
 * Bacak kapağı bacağın üstüne yaslanır: tekerleğin karşı yüzünde (teker içteyse dışta), bacağın eğimiyle iner. Kapak
 * tekerleğin hizasına iniyorsa lastiğe değmeyecek kadar açılır. Elle verilen x eski çizimlerde bacaktan 15 cm kopuktu.
 */
function gearDoorOn(o: PropGearOpts, s: number, r: number): Geo {
  const pts = o.door!.pts;
  const y0 = pts[0][1];
  const k = (o.axle[0] - o.top[0]) / (o.top[1] - o.axle[1]);
  const side = o.dx < 0 ? -1 : 1;
  const yb = Math.min(...pts.map((p) => p[1]));
  const wheelTop = o.axle[1] + o.rw;
  const fork = forkOf(o, r);
  let off = (fork ? fork.h + r * 0.62 : r) + 0.011 + 0.006;
  if (yb < wheelTop) off = Math.max(off, o.tw / 2 + 0.025 - side * o.dx);
  const x = o.top[0] + k * (o.top[1] - y0) + side * off;
  return underPaint(slantX(legFairing(s * x, pts), s * k, y0));
}

/**
 * Takımı gövdeye oturtmak için yoklama (baseModel takımı kurarken açık): düşük ayrıntılı modelin boyalı gövde yüzeyleri, iki
 * ayrıntıda da aynı sonuç. Model tanımının içinde kapalı: kuyruk ve burun tekeri sonradan oturtulur (refitGear).
 */
let gearProbe: Probe | null = null;

/**
 * Nokta gövdenin içinde mi: üstünde yüzey var, altındaki ilk yüzey depth ile 1 m arasında. Yüzey sayısının tekliğine
 * bakılmaz: yoklamada eklemler (dümen, flap) yok, kimi parça açık; sayı yanıltıyor (Blenheim'ın kuyruk tekeri gövdenin
 * 38 cm altında "içeride" sayılıyordu).
 */
function inFrame(p: THREE.Vector3, depth: number): boolean {
  let above = false;
  let below = -Infinity;
  for (const y of gearProbe!.column(p.x, p.z)) {
    if (y >= p.y) above = true;
    else below = Math.max(below, y);
  }
  return above && p.y - below >= depth && p.y - below <= 1.0;
}

/**
 * Bacağın ya da desteğin gövdeye bağlanan ucu (from: öbür ucu). Çizimdeki uç kanadın, naselin ya da gövdenin altında boşlukta
 * kalıyorsa (2026-12-19 ölçümü: bacak ve destek uçlarının çoğu 3–50 cm aşağıda) bacak doğrultusunda gövdeye dek uzar; o
 * doğrultuda gövde yoksa (kanadın hücum kenarının önü: Sea Fury, F8F, P-51D) en yakın gövde noktasına eğilir. Öbür uç (aks)
 * ve eklemin menteşesi yerinde kalır: teker yere aynı yerden değer, toplanma aynı. center: yalnız ortada (burun, kuyruk).
 */
function seatEnd(top: THREE.Vector3, from: THREE.Vector3, center = false): THREE.Vector3 {
  if (!gearProbe || inFrame(top, 0.02)) return top;
  const u = top.clone().sub(from).normalize();
  for (let t = 0.01; t <= 1.0; t += 0.01) {
    const p = top.clone().addScaledVector(u, t);
    if (inFrame(p, 0.035)) return p;
  }
  let best: THREE.Vector3 | null = null;
  let bd = 1.0;
  for (let dz = -1.0; dz <= 0.401; dz += 0.05) {
    for (let dx = center ? 0 : -0.3; dx <= (center ? 0 : 0.301); dx += 0.05) {
      const x = top.x + dx;
      const z = top.z + dz;
      const yl = gearProbe.column(x, z).find((y) => y > top.y - 0.1);
      if (yl === undefined) continue;
      const p = new THREE.Vector3(x, yl + 0.045, z);
      const d = p.distanceTo(top);
      if (d < bd && inFrame(p, 0.035)) {
        bd = d;
        best = p;
      }
    }
  }
  return best ?? top;
}

/** Kapağın kodla kurulduğu (Blender'da pişirildiği) köşeler: kaydırılınca fitDoors ilk konuma göre kaymayı yazar. */
function keepOrig(g: Geo): void {
  g.userData.orig ??= Float32Array.from(g.getAttribute('position').array as ArrayLike<number>);
}

/**
 * Bacağa bağlı kapak bacakla gider: üst ucu oturtulan bacağın yatay kayması (d, bacağın üst ucunda) kapağın köşelerine bacak
 * boyunca orantılı (aks hizasında 0) eklenir. Yükseklik fitDoors'ta gövdeye göre (kapak kanadın üstünden çıkmasın).
 */
function glueDoor(g: Geo, d: THREE.Vector3, top: THREE.Vector3, axle: THREE.Vector3): Geo {
  if (d.x * d.x + d.z * d.z < 1e-6) return g;
  keepOrig(g);
  const L = top.clone().sub(axle);
  const l2 = L.lengthSq();
  const p = g.getAttribute('position');
  const q = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    q.fromBufferAttribute(p, i);
    const k = Math.max(0, Math.min(1, q.clone().sub(axle).dot(L) / l2));
    p.setXYZ(i, q.x + d.x * k, q.y, q.z + d.z * k);
  }
  return g;
}

/**
 * Pervanelilerin ana takımı: amortisörlü bacak, aks, lastik, kapak ve destekler; her yan kendi ekleminde. Kuyruk tekeri
 * (sabitse) modelin parçası. Bacağın ve desteklerin üst ucu gövdeye oturur (seatEnd); kapak çizimdeki yerinde kurulur, üst
 * kenarı baseModel'de gövdeye uzar (fitDoors).
 */
function propGear(o: PropGearOpts): Geo[] {
  const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const out: Geo[] = [];
  // Uçlar sol yanda oturtulur, sağa aynalanır (iki yan birebir aynı)
  const axle0 = v(...o.axle);
  const top1 = seatEnd(v(...o.top), axle0);
  const ends1 = (o.stays ?? []).map((q) => seatEnd(v(...q.to), v(...o.top).lerp(axle0, q.k)));
  const fo: PropGearOpts = { ...o, top: [top1.x, top1.y, top1.z] };
  // Görünen krom boyu çizimdeki bacaktan (üst ucu gövdeye uzayan bacakta da aynı)
  const exp = pistonLen(v(...o.top).distanceTo(axle0));
  const shock = (a: THREE.Vector3, b: THREE.Vector3, rr: number) => (o.rubber ? [gearShade(rod(a, b, rr, 8), 'paint')] : oleo(a, b, rr, exp));
  for (const s of [1, -1]) {
    const mir = (p: THREE.Vector3) => v(s * p.x, p.y, p.z);
    const top = mir(top1);
    const axle = mir(axle0);
    const at = (k: number) => top.clone().lerp(axle, k);
    // Destekler çizimdeki bacağın aynı noktasından çıkar
    const at0 = (k: number) => v(s * o.top[0], o.top[1], o.top[2]).lerp(axle, k);
    notePoint(top, 'leg');
    const stayEnds = ends1.map(mir);
    for (const p of stayEnds) notePoint(p, 'stay');
    const wx = axle.x - s * o.dx;
    const r = Math.min(0.09, o.rw * 0.2);
    const legs = forkOf(fo, r);
    let strut: Geo[];
    if (legs) {
      // Çatal: üst bacak lastiğin üstündeki boyunduruğa, oradan lastiğin iki yanında iki bacak aksa
      const y = at(legs.k);
      const side = (p: THREE.Vector3, k: number) => p.clone().setX(p.x + k * legs.h);
      strut = [
        ...(legs.k > 0.02 ? [gearShade(rod(top, y, r, 8), 'paint')] : []),
        gearShade(rod(side(y, 1), side(y, -1), r * 0.7, 6), 'paint'),
        ...[1, -1].flatMap((k) => shock(side(y, k), side(axle, k), r * 0.62)),
        rod(side(axle, 1), side(axle, -1), r * 0.5, 6),
      ];
    } else {
      // Aks bacaktan tekere; ikiz tekerde iki tekerin arasından geçer (B-29, dx 0: eski çubuk sıfır boyluydu, normalleri NaN)
      const [a0, a1] = o.twin ? [Math.min(axle.x, wx - o.twin), Math.max(axle.x, wx + o.twin)] : [axle.x, wx];
      strut = [...shock(top, axle, r), ...(Math.abs(a1 - a0) > 1e-3 ? [rod(v(a0, axle.y, axle.z), v(a1, axle.y, axle.z), r * 0.6, 6)] : [])];
    }
    const parts = [
      ...strut,
      ...(o.twin ? [1, -1].flatMap((k) => wheelParts(o.rw, o.tw, wx + k * o.twin!, axle.y, axle.z)) : wheelParts(o.rw, o.tw, wx, axle.y, axle.z)),
      ...(o.stays ?? []).map((q, i) => gearShade(rod(at0(q.k), stayEnds[i], r * 0.42, 5), 'paint')),
    ];
    // Kapak çizimdeki bacağa göre kurulur, oturan bacağın yatay kaymasıyla gider (Yak-3, P-51D: bacak hücum kenarının arkasına)
    const top0 = v(s * o.top[0], o.top[1], o.top[2]);
    const door = o.door ? [glueDoor(gearDoorOn(o, s, r), top.clone().sub(top0).setY(0), top0, axle)] : [];
    const axis: V3 = o.fore ? [s, 0, 0] : o.back ? [-s, 0, 0] : [0, 0, o.out ? -1 : 1];
    out.push(...joint(s > 0 ? 'takimL' : 'takimR', [s * o.top[0], o.top[1], o.top[2]], [...parts.map((g) => tag(g, 'dark')), ...door], false, axis));
  }
  return out;
}

/**
 * Model tanımında kurulan kuyruk ve burun tekeri: kurucusu ve değerleri. baseModel ana takım kurulduktan sonra yeniden kurar
 * (refitGear): teker yere ana tekerlerle birlikte değer (kuyruk tekerlekli uçakta TAIL_ANGLE duruşunda), üst ucu gövdeye oturur.
 */
interface GearBuild { fn: 'tail' | 'tailUp' | 'nose'; args: number[]; wheels: GearWheel[]; points: GearPoint[] }
function deferGear(fn: GearBuild['fn'], args: number[], make: () => Geo[]): Geo[] {
  const w0 = gearSink ? gearSink.wheels.length : 0;
  const p0 = gearSink ? gearSink.points.length : 0;
  const geos = make();
  const b: GearBuild = { fn, args, wheels: gearSink ? gearSink.wheels.slice(w0) : [], points: gearSink ? gearSink.points.slice(p0) : [] };
  for (const g of geos) g.userData.gearBuild = b;
  return geos;
}

/** Sabit kuyruk tekeri: üstte bağlantı, çatal, lastik (modelin parçası). */
function fixedTailWheel(z: number, y: number, r: number, w: number, topY: number, topZ: number): Geo[] {
  return deferGear('tail', [z, y, r, w, topY, topZ], () => tailWheelParts(z, y, r, w, topY, topZ));
}

/**
 * Kuyruk tekeri: bacak üst uçtan iner. Ayrıntılı modelde lastiğin üstündeki taçtan iki çatal kolu lastiğin iki yanından aksa
 * (eskiden bacak lastiğin ortasından göbeğe giriyordu).
 */
function tailWheelParts(z: number, y: number, r: number, w: number, topY: number, topZ: number): Geo[] {
  const top = new THREE.Vector3(0, topY, topZ);
  const axle = new THREE.Vector3(0, y, z);
  notePoint(top, 'tail');
  const rr = Math.max(0.018, r * 0.18);
  const wheel = wheelParts(r, w, 0, y, z);
  if (!DETAIL || top.distanceTo(axle) < r * 1.6) return [gearShade(rod(top, axle, rr, 5), 'paint'), ...wheel].map((g) => tag(g, 'dark'));
  const crown = axle.clone().addScaledVector(axle.clone().sub(top).normalize(), -r * 1.18);
  const h = w / 2 + rr * 0.7 + 0.008;
  const side = (p: THREE.Vector3, k: number) => p.clone().setX(k * h);
  return [
    gearShade(rod(top, crown, rr, 5), 'paint'),
    gearShade(rod(side(crown, 1), side(crown, -1), rr * 0.8, 5), 'paint'),
    ...[1, -1].map((k) => gearShade(rod(side(crown, k), side(axle, k), rr * 0.55, 4), 'paint')),
    rod(side(axle, 1.15), side(axle, -1.15), rr * 0.4, 5),
    ...wheel,
  ].map((g) => tag(g, 'dark'));
}

/** B-29'un camlı burnu (çizimden). */
const B29_NOSE: JetSec[] = [[15.029, 0.05, 0.428, -0.463, 0], [14.637, 0.7, 0.784, -0.82, 0], [13.745, 1.05, 1.141, -1.07, 0], [12.676, 1.2, 1.212, -1.283, 0]];

/**
 * B-29'un burun çerçeveleri (önden fotoğraftan, metre): ortada anahtar deliği biçimli kalın çerçeve, iki yanda çapraz
 * çerçeve, camın altı ve yanları metal; üstte kokpitin küçük camları burnun arkasına dek sürer.
 */
const B29_FRAMES = (() => {
  const SIDE = 0.5; // üst camların yan sınırı (halka açısı)
  // z 14,0 kesitinin biraz dışı: önden metal bölge oraya dek, arkası [z, a] yaması (üst üste biner, boşluk kalmaz)
  const rim = (a: number): [number, number] => [
    1.0 * Math.cos(a) ** (1 / 1.1),
    Math.sign(a) * (a < 0 ? 1.06 : 1.1) * Math.abs(Math.sin(a)) ** (1 / 1.1),
  ];
  const outline: [number, number][] = [[0, -0.4], [0.5, -0.37], [0.72, -0.17], [0.82, 0.1], [0.83, 0.36], [0.86, 0.54]];
  const rimPts = Array.from({ length: 9 }, (_, i) => rim(-Math.PI / 2 + ((SIDE + Math.PI / 2) * i) / 8));
  return {
    rings: [12.71], ribs: [], ribZ: [0, 0] as [number, number], r: 0.03, w: 0.03,
    metal: [[14.0, 12.64, -Math.PI / 2, SIDE]] as [number, number, number, number][], frontClip: 14.0,
    frontMetal: [[...rimPts, ...outline.slice().reverse()]],
    front: [
      outline,
      [[0.11, -0.39], [0.17, 0], [0.24, 0.3], [0.31, 0.52], [0.31, 0.7], [0.22, 0.84], [0, 0.9]],
      [[0, 0.9], [0, 1.0]],
      [[0.25, 0.33], [0.76, -0.06]],
      [[0.31, 0.7], [0.78, 0.72]],
    ] as [number, number][][],
    zLines: [
      [[14.0, SIDE], [12.72, SIDE]],
      [[13.55, SIDE], [13.55, Math.PI / 2]],
      [[13.12, SIDE], [13.12, Math.PI / 2]],
      [[14.15, Math.PI / 2], [12.74, Math.PI / 2]],
      [[13.75, 1.0], [12.74, 1.0]],
    ] as [number, number][][],
  };
})();

/** Lancaster'ın nişancı kabarcığı (çizimden). */
const LANC_NOSE: JetSec[] = [[10.48, 0.03, -0.351, -0.702, -0.526], [10.199, 0.42, 0.07, -1.053, -0.526], [9.427, 0.75, 0.772, -1.228, -0.281]];

/** He 111 H'nin burun kesitleri (cam kabuk ve çerçeveler aynı satırlardan). */
const HE111_NOSE: JetSec[] = [[8.04, 0.03, 0.081, -0.081, 0], [7.737, 0.45, 0.403, -0.444, 0], [7.233, 0.7, 0.706, -0.766, 0], [6.527, 0.8, 0.907, -0.927, 0]];

/** Blenheim IV burnunun ön camı ve cam kabuğu (çerçeveler ve metal glazedNose ile bunların üstünde). */
const BLEN_SCREEN: JetSec[] = [[4.056, 0.18, 0.247, -0.206, 0], [3.747, 0.44, 0.494, -0.412, 0]];
const BLEN_GLASS: JetSec[] = [[3.747, 0.44, 0.494, -0.412, 0], [3.13, 0.52, 0.679, -0.514, 0.103], [1.998, 0.5, 0.864, -0.206, 0.309]];

/** G4M2 burnunun ucundaki cam kafes (çizimin burun satırları; arkası gövdenin ilk kesiti). */
const G4M_TIP: JetSec[] = [[6.593, 0.028, 0.293, 0.224, 0.259], [6.531, 0.21, 0.417, 0.093, 0.255], [6.117, 0.468, 0.706, -0.203, 0.251]];
/** G4M2 kokpit serasının cam kesitleri ve ön camı (sera çerçeveleri glazedNose ile bunların üstünde). */
const G4M_CAB: JetSec[] = [[3.396, 0.74, 1.636, 0.8, 1.0], [2.397, 0.78, 1.705, 0.8, 1.0], [1.571, 0.785, 1.712, 0.8, 1.0], [0.75, 0.785, 1.7, 0.8, 1.0]];
const G4M_SCREEN: JetSec[] = [[3.748, 0.5, 1.3, 0.8, 0.95], [3.396, 0.74, 1.636, 0.8, 1.0]];

/** Camlı burun (bombardıman uçakları): cam yüzey ve çerçeveler; pilot verilirse kokpit de burada. */
function noseGlass(rows: JetSec[], zs: number[], bands: number[], pilot?: { z: number; len: number; h: number; y: number; w: number }, p = 2.2): Geo[] {
  if (pilot) canopySink.push({ ...pilot, bubble: true });
  const g = new JetHull(rows, p);
  return [tag(g.geo(12, [true, false]), 'glass'), ...glassFrames(g, zs, bands)];
}

/**
 * Camlı burnun çerçeve kafesi ve metal kısımları (2026-12-09; kullanıcı: "gerçekte neredeyse hiçbirinde tam cam yok"). Cam
 * kabuğun (rows, noseGlass ile aynı) üstüne gövde boyasında çerçeveler: rings halka çerçevelerin z'leri, ribs boyuna
 * çerçevelerin halka açıları (0 yan, π/2 üst; ±π/2 tek çizgi) ribZ aralığında. metal: gövde boyalı yamalar [z ön, z arka,
 * a0, a1] (iki yanda; camın metal olduğu yerler), windows: metalin üstünde pencere (koyu). w: halka çerçevenin yarı eni,
 * r: boyuna çerçevenin yarı eni. Çizimin önden görünüşüne göre de kurulur (küt kubbe burunlar, B-29): front önden
 * görünüşte [x, y] çerçeve çizgileri, frontMetal önden görünüşte metal bölgeler (çokgen), zLines [z, a] çizgileri; hepsi
 * x ≥ 0 yanda verilir, aynalanır. Önden verilen nokta kubbenin yüzeyine indirilir. frontClip: önden metal bölge bu z'nin
 * gerisine geçmez (arkası [z, a] yamasıyla uç uca; üst üste binen iki yüzey pişirmede koyu çizik bırakıyordu). Paylar yüzeyin dikinde (kubbenin
 * önünde halka yönündeki pay yüzeyde kayar). Boyuna çerçeveler yüzeye yatan yassı şerit (kapaksız; çubuk başına kapaklı
 * silindir üçgeni ikiye katlıyordu).
 */
function glazedNose(rows: JetSec[], o: {
  rings: number[]; ribs: number[]; ribZ: [number, number]; metal?: [number, number, number, number][];
  windows?: [number, number, number, number][]; w?: number; r?: number; p?: number;
  front?: [number, number][][]; frontMetal?: [number, number][][]; zLines?: [number, number][][]; frontClip?: number;
}): Geo[] {
  const p = o.p ?? 2.2;
  const g = new JetHull(rows, p);
  const w = o.w ?? 0.022;
  const tipZ = Math.max(...rows.map((q) => q[0]));
  const backZ = Math.min(...rows.map((q) => q[0]));
  // Kenar boyu: yüzey parçaları ve çizgi adımları bundan (Düşük'te seyrek)
  const edge = DETAIL ? 0.14 : 0.3;
  // Önden görünüşteki noktanın kubbedeki yeri [z, a]: z'de kesit noktayı içine alıyorsa yüzey daha öndedir
  const fit = (z: number, x: number, y: number) => {
    const [, sw, top, bot, wy] = g.at(z);
    const h = y >= wy ? top - wy : wy - bot;
    return [(Math.abs(x) / sw) ** p, (Math.abs(y - wy) / Math.max(h, 1e-3)) ** p, wy] as const;
  };
  // Noktalar bir kez hesaplanır (aynı girdi, aynı sonuç; sonuçlar yalnız okunur): bölünen üçgenler, ızgara ve çizgiler aynı
  // noktaları defalarca istiyordu, B-29'un ilk kurulumunun üçte ikisi buradaydı (2026-12-13)
  const memo = <T>(m: Map<string, T>, key: string, make: () => T): T => {
    let v = m.get(key);
    if (v === undefined) m.set(key, (v = make()));
    return v;
  };
  const domeMemo = new Map<string, [number, number]>();
  const onDome = (x: number, y: number): [number, number] => memo(domeMemo, `${x},${y}`, () => {
    let lo = backZ;
    let hi = tipZ;
    const inside = (z: number) => {
      const [X, Y] = fit(z, x, y);
      return X + Y <= 1;
    };
    let z = tipZ;
    if (!inside(hi)) {
      if (!inside(lo)) z = lo;
      else {
        for (let i = 0; i < 24; i++) {
          const m = (lo + hi) / 2;
          if (inside(m)) lo = m;
          else hi = m;
        }
        z = lo;
      }
    }
    const [X, Y, wy] = fit(z, x, y);
    return [z, Math.atan2(Math.sign(y - wy) * Math.sqrt(Y), Math.sqrt(X))];
  });
  // Yüzey noktası (pay dikte) ve dışa dik: komşu noktalardan
  type SP = { c: THREE.Vector3; n: THREE.Vector3 };
  const surfMemo = new Map<string, SP>();
  const surf = (z: number, a: number, sd: number, off: number): SP => memo(surfMemo, `${z},${a},${sd},${off}`, () => {
    const P = (zz: number, aa: number) => new THREE.Vector3(...g.pt(Math.min(tipZ, Math.max(backZ, zz)), aa, 0, sd));
    const c = P(z, a);
    const e = 0.01;
    const n = P(z + e, a).sub(P(z - e, a)).cross(P(z, a + e).sub(P(z, a - e)));
    if (n.lengthSq() < 1e-12) n.set(0, 0, 1);
    n.normalize();
    if (n.dot(c.clone().sub(new THREE.Vector3(0, g.at(z)[4], z - 0.5))) < 0) n.negate();
    return { c: c.addScaledVector(n, off), n };
  });
  // Önden nokta: uç kesitinin içine düşen nokta uç kapağındadır (önü düz); clip verilirse z ondan geri gitmez
  const frontMemo = new Map<string, SP>();
  const frontPt = (x: number, y: number, sd: number, off: number, clip = -Infinity): SP => memo(frontMemo, `${x},${y},${sd},${off},${clip}`, () => {
    const [X, Y] = fit(tipZ, x, y);
    if (X + Y <= 1) return { c: new THREE.Vector3(sd * x, y, tipZ + off), n: new THREE.Vector3(0, 0, 1) };
    const [z, a] = onDome(x, y);
    return surf(Math.max(z, clip), a, sd, off);
  });
  const sidesOf = (pts: [number, number][], isFront: boolean) =>
    pts.some(([u, q]) => (isFront ? u > 0.01 : Math.abs(Math.abs(q) - Math.PI / 2) > 1e-3)) ? [1, -1] : [1];
  // Yüzeye yatan yassı şerit: iki yan ve üst yüz
  const strip = (pts: SP[], hw: number): Geo => {
    const th = 0.014;
    const pos: number[] = [];
    const ring = pts.map((q, i) => {
      const t = pts[Math.min(i + 1, pts.length - 1)].c.clone().sub(pts[Math.max(i - 1, 0)].c).normalize();
      const s = t.cross(q.n).normalize().multiplyScalar(hw);
      const up = q.n.clone().multiplyScalar(th);
      return [q.c.clone().sub(s), q.c.clone().sub(s).add(up), q.c.clone().add(s).add(up), q.c.clone().add(s)];
    });
    for (let i = 0; i < ring.length - 1; i++) {
      for (let k = 0; k < 3; k++) {
        const a = ring[i][k];
        const b = ring[i][k + 1];
        const c = ring[i + 1][k];
        const d = ring[i + 1][k + 1];
        for (const v of [a, c, b, b, c, d]) pos.push(v.x, v.y, v.z);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    // Sarım dışa: ilk üçgenin yüzü dik ile ters ise hepsi çevrilir
    const A = ring[0][1];
    const C = ring[1][1];
    const Bv = ring[0][2];
    if (C.clone().sub(A).cross(Bv.clone().sub(A)).dot(pts[0].n) < 0) {
      const arr = geo.attributes.position.array as Float32Array;
      for (let i = 0; i < arr.length; i += 9) {
        for (let j = 0; j < 3; j++) {
          const tmp = arr[i + 3 + j];
          arr[i + 3 + j] = arr[i + 6 + j];
          arr[i + 6 + j] = tmp;
        }
      }
    }
    return toCreasedNormals(geo, Math.PI / 4);
  };
  // Çizgi (önden ya da [z, a] noktaları) yüzeyde eşit adımlarla örneklenir
  const line = (pts: [number, number][], isFront: boolean, hw: number): Geo[] =>
    sidesOf(pts, isFront).map((sd) => {
      const at = (q: [number, number]) => (isFront ? frontPt(q[0], q[1], sd, 0.006) : surf(q[0], q[1], sd, 0.006));
      const out: SP[] = [at(pts[0])];
      for (let i = 0; i < pts.length - 1; i++) {
        const A = pts[i];
        const B = pts[i + 1];
        const k = Math.max(1, Math.ceil(at(A).c.distanceTo(at(B).c) / (edge * 0.8)));
        for (let j = 1; j <= k; j++) out.push(at([A[0] + ((B[0] - A[0]) * j) / k, A[1] + ((B[1] - A[1]) * j) / k]));
      }
      return strip(out, hw);
    });
  // Yüzey parçası (üçgenler, köşe dikleriyle); sarım dışa
  const skin = (tri: SP[][]): Geo => {
    const pos: number[] = [];
    const nor: number[] = [];
    for (const [a, b, c] of tri) {
      const fn = b.c.clone().sub(a.c).cross(c.c.clone().sub(a.c));
      for (const v of fn.dot(a.n.clone().add(b.n).add(c.n)) < 0 ? [a, c, b] : [a, b, c]) {
        pos.push(v.c.x, v.c.y, v.c.z);
        nor.push(v.n.x, v.n.y, v.n.z);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    return geo;
  };
  // [z, a] yaması: bölme sayısı yüzeydeki uzunluktan (açı aralığı geniş, z kısa yama z'de bölünmez)
  const zaSkin = (z0: number, z1: number, a0: number, a1: number, off: number, sd: number): Geo => {
    const len = (f: (t: number) => THREE.Vector3) => {
      let L = 0;
      for (let i = 0; i < 8; i++) L += f(i / 8).distanceTo(f((i + 1) / 8));
      return L;
    };
    const zm = (z0 + z1) / 2;
    const am = (a0 + a1) / 2;
    const NZ = Math.min(24, Math.max(1, Math.ceil(len((t) => surf(z0 + (z1 - z0) * t, am, sd, 0).c) / edge)));
    const NA = Math.min(24, Math.max(2, Math.ceil(len((t) => surf(zm, a0 + (a1 - a0) * t, sd, 0).c) / edge)));
    const P = (i: number, j: number) => surf(z0 + ((z1 - z0) * i) / NZ, a0 + ((a1 - a0) * j) / NA, sd, off);
    const tri: SP[][] = [];
    for (let i = 0; i < NZ; i++) {
      for (let j = 0; j < NA; j++) {
        const a = P(i, j);
        const b = P(i + 1, j);
        const c = P(i, j + 1);
        const d = P(i + 1, j + 1);
        tri.push([a, b, c], [c, b, d]);
      }
    }
    return skin(tri);
  };
  // Önden çokgen metal bölge: üçgenlenir, kubbede uzun kalan kenarlar bölünür (yüzeyin içine sarkmasın). Bütün üçgenler
  // aynı derinlikte bölünür: farklı derinlikteki komşuların arasında çatlak kalıp cam görünüyordu
  const frontSkin = (poly: [number, number][]): Geo[] => {
    const tris = THREE.ShapeUtils.triangulateShape(poly.map(([u, q]) => new THREE.Vector2(u, q)), []);
    const clip = o.frontClip ?? -Infinity;
    return sidesOf(poly, true).map((sd) => {
      const tri: SP[][] = [];
      let longest = 0;
      for (const t of tris) {
        for (let e = 0; e < 3; e++) {
          const A = poly[t[e]];
          const B = poly[t[(e + 1) % 3]];
          longest = Math.max(longest, frontPt(A[0], A[1], sd, 0, clip).c.distanceTo(frontPt(B[0], B[1], sd, 0, clip).c));
        }
      }
      const depth = Math.min(5, Math.max(0, Math.ceil(Math.log2(longest / (edge * 1.3)))));
      const split = (A: [number, number], B: [number, number], C: [number, number], d: number) => {
        const pa = frontPt(A[0], A[1], sd, 0.012, clip);
        const pb = frontPt(B[0], B[1], sd, 0.012, clip);
        const pc = frontPt(C[0], C[1], sd, 0.012, clip);
        if (d < depth) {
          const mid = (U: [number, number], V: [number, number]): [number, number] => [(U[0] + V[0]) / 2, (U[1] + V[1]) / 2];
          const ab = mid(A, B);
          const bc = mid(B, C);
          const ca = mid(C, A);
          split(A, ab, ca, d + 1);
          split(ab, B, bc, d + 1);
          split(ca, bc, C, d + 1);
          split(ab, bc, ca, d + 1);
          return;
        }
        tri.push([pa, pb, pc]);
      };
      for (const [i, j, k] of tris) split(poly[i], poly[j], poly[k], 0);
      return skin(tri);
    });
  };
  const band = (z: number) => {
    const grow = (zz: number): JetSec => {
      const q = g.at(zz);
      return [zz, q[1] + 0.012, q[2] + 0.012, q[3] - 0.012, q[4]];
    };
    return new JetHull([grow(z + w), grow(z - w)], p, false).geo(14);
  };
  const hw = o.r ?? 0.02;
  return [
    ...o.rings.map(band),
    ...o.ribs.flatMap((a) => line([[o.ribZ[0], a], [o.ribZ[1], a]], false, hw)),
    // Metal camın üstünde payla: iri üçgenin ortası yüzeye sarkar, cam köşeleri dışarı taşıyordu
    ...(o.metal ?? []).flatMap(([z0, z1, a0, a1]) => [1, -1].map((sd) => zaSkin(z0, z1, a0, a1, 0.012, sd))),
    ...(o.windows ?? []).flatMap(([z0, z1, a0, a1]) => [1, -1].map((sd) => tag(zaSkin(z0, z1, a0, a1, 0.02, sd), 'dark'))),
    ...(o.frontMetal ?? []).flatMap(frontSkin),
    ...(o.front ?? []).flatMap((l) => line(l, true, hw)),
    ...(o.zLines ?? []).flatMap((l) => line(l, false, hw)),
  ];
}

/** Taret: cam kubbe ve namlular. guns: [x, y, z] namlu ucu (x aynalı, x 0 ise tek). */
function turretDome(y: number, z: number, r: number, sy: number, muzzle: V3, dx = 0.07, sz = 1): Geo[] {
  const base = new THREE.Vector3(0, y + r * sy * 0.3, z);
  return [
    tag(new THREE.SphereGeometry(r, sg(10), sg(7)).scale(1, sy, sz).translate(0, y, z), 'glass'),
    ...(dx ? [1, -1] : [0]).map((s) => tag(rod(base.clone().setX(s * dx), new THREE.Vector3(s * dx + muzzle[0], muzzle[1], muzzle[2]), 0.016, 5), 'dark')),
  ];
}

/** Burun tekeri (burun takımlı pervaneliler): üst menteşe, aks, lastik; arkaya toplanır (takimN). */
function noseWheel(topY: number, topZ: number, axleY: number, axleZ: number, r: number, w: number, twin = 0): Geo[] {
  return deferGear('nose', [topY, topZ, axleY, axleZ, r, w, twin], () => noseWheelParts(topY, topZ, axleY, axleZ, r, w, twin));
}

function noseWheelParts(topY: number, topZ: number, axleY: number, axleZ: number, r: number, w: number, twin: number): Geo[] {
  const a = new THREE.Vector3(0, topY, topZ);
  const b = new THREE.Vector3(0, axleY, axleZ);
  notePoint(a, 'nose');
  const wheels = twin ? [1, -1].flatMap((k) => wheelParts(r, w, k * twin, axleY, axleZ)) : wheelParts(r, w, 0, axleY, axleZ);
  const exp = pistonLen(a.distanceTo(b));
  let leg: Geo[];
  if (DETAIL && !twin && a.distanceTo(b) > r * 2) {
    // Tek teker: amortisör lastiğin üstündeki taca, çatal kolları lastiğin iki yanından aksa (eskiden piston göbeğe giriyordu)
    const crown = b.clone().addScaledVector(b.clone().sub(a).normalize(), -r * 1.15);
    const h = w / 2 + 0.03;
    const side = (p: THREE.Vector3, k: number) => p.clone().setX(k * h);
    leg = [
      ...oleo(a, crown, 0.055, exp),
      gearShade(rod(side(crown, 1), side(crown, -1), 0.034, 6), 'paint'),
      ...[1, -1].map((k) => gearShade(rod(side(crown, k), side(b, k), 0.024, 5), 'paint')),
      rod(side(b, 1.2), side(b, -1.2), 0.02, 5),
    ];
  } else leg = oleo(a, b, 0.055, exp);
  return joint('takimN', [0, topY, topZ], [...leg, ...wheels].map((g) => tag(g, 'dark')), false, [-1, 0, 0]);
}

/** Toplanır kuyruk tekeri: takimN eklemi, uçuşta görünmez. */
function retractTailWheel(z: number, y: number, r: number, w: number, topY: number, topZ: number): Geo[] {
  return deferGear('tailUp', [z, y, r, w, topY, topZ], () => joint('takimN', [0, topY, topZ], tailWheelParts(z, y, r, w, topY, topZ), false, [-1, 0, 0]));
}

/**
 * Model tanımındaki kuyruk ve burun tekerlerini ana takıma göre yeniden kur: kuyruk tekeri ana tekerlerle birlikte yere değsin
 * (TAIL_ANGLE duruşunda; 2026-12-19 ölçümünde 8 modelde 4–28 cm havadaydı), burun tekeri düz duruşta; üst ucu gövdeye otursun.
 * Teker en çok 40 cm kayar (fazlası model hatası: ölçüm aracı gösterir). list yerinde değişir.
 */
function refitGear(list: Geo[], spec: AircraftSpec | undefined, rec: GearRec): void {
  const builds = [...new Set(list.map((g) => g.userData.gearBuild as GearBuild | undefined).filter((b): b is GearBuild => !!b))];
  const mains = rec.wheels.filter((w) => Math.abs(w.x) > 0.45);
  if (!builds.length || !spec || !mains.length) return;
  const th = spec.tailDragger ? (groundAngle(spec) * Math.PI) / 180 : 0;
  const c = Math.cos(th);
  const sn = Math.sin(th);
  const lift = Math.max(...mains.map((w) => w.r - (w.y * c + w.z * sn)));
  const V = (y: number, z: number) => new THREE.Vector3(0, y, z);
  for (const b of builds) {
    const nose = b.fn === 'nose';
    if (nose === spec.tailDragger) continue;
    const a = b.args;
    const [z, y0, r, topY, topZ] = nose ? [a[3], a[2], a[4], a[0], a[1]] : [a[0], a[1], a[2], a[4], a[5]];
    // Aks: teker yere değer (burun tekerinde düz duruş, kuyrukta yer açısı)
    const y = nose ? r - lift : (r - lift - z * sn) / c;
    if (Math.abs(y - y0) > 0.4) continue;
    const top = seatEnd(V(topY, topZ), V(y, z), true);
    if (Math.abs(y - y0) < 0.005 && top.y === topY && top.z === topZ) continue;
    rec.wheels = rec.wheels.filter((w) => !b.wheels.includes(w));
    rec.points = rec.points.filter((p) => !b.points.includes(p));
    const old = list.filter((g) => g.userData.gearBuild === b);
    const jt = old[0].userData.joint as JointTag | undefined;
    const fresh = nose
      ? noseWheel(top.y, top.z, y, z, r, a[5], a[6])
      : b.fn === 'tailUp'
        ? retractTailWheel(z, y, r, a[3], top.y, top.z)
        : fixedTailWheel(z, y, r, a[3], top.y, top.z);
    // Elle bir ekleme konmuş sabit tekerlek (kendi eklemi olan kuyruk tekeri) aynı eklemde kalır
    if (jt && b.fn === 'tail') for (const g of fresh) g.userData.joint = jt;
    const i = list.indexOf(old[0]);
    for (const g of old) list.splice(list.indexOf(g), 1);
    list.splice(i, 0, ...fresh);
  }
}

/** Takım eklemleri (bacaklar, tekerlekler, kapaklar). */
const GEAR_JOINT = new Set(['takimL', 'takimR', 'takimN', 'kapakL', 'kapakR']);

/**
 * Takım kapakları gövdeye değsin (2026-12-19 ölçümü: 74 türde kapağın üst kenarı kanattan ya da naselden 3–86 cm aşağıda, boşlukta).
 * Kapağın üst kenarındaki köşeler üstlerindeki gövde yüzeyine dek uzar, alt kenarı yerinde kalır; yalnız kapaktan oluşan eklemin
 * (nasel ve burun yuvası kapakları) menteşesi de o kadar kalkar. Kayan köşeler (ilk konum ve kayma) eklem adıyla döner: Blender'da
 * pişirilmiş kapak yüklenince aynı köşeler aynı kadar kayar (fitBakedDoor; yeniden pişirme gerekmez). Düzeltilmiş geometriden
 * pişirilmiş kapağın köşeleri ilk konumda olmadığı için ona bir şey olmaz. Normaller değişmez (alt boya yönü, underPaint).
 */
function fitDoors(list: Geo[]): Map<string, number[]> {
  const out = new Map<string, number[]>();
  if (!gearProbe) return out;
  const lift = new Map<string, number>();
  for (const g of list) {
    const j = g.userData.joint as JointTag | undefined;
    if (!j || !GEAR_JOINT.has(j.name) || partOf(g) !== 'body') continue;
    const dy = fitDoor(g);
    if (dy > 0) lift.set(j.name, Math.min(lift.get(j.name) ?? Infinity, dy));
    // Kayan köşeler: [ilk x, y, z, kayma x, y, z]
    const o = g.userData.orig as Float32Array | undefined;
    if (!o) continue;
    const pos = g.getAttribute('position');
    if (!out.has(j.name)) out.set(j.name, []);
    const rec = out.get(j.name)!;
    for (let i = 0; i < pos.count; i++) {
      const dx = pos.getX(i) - o[i * 3];
      const dyv = pos.getY(i) - o[i * 3 + 1];
      const dz = pos.getZ(i) - o[i * 3 + 2];
      if (dx * dx + dyv * dyv + dz * dz > 0.0005 ** 2) rec.push(o[i * 3], o[i * 3 + 1], o[i * 3 + 2], dx, dyv, dz);
    }
  }
  for (const [name, dy] of lift) {
    const mine = list.filter((g) => (g.userData.joint as JointTag | undefined)?.name === name);
    if (!name.startsWith('kapak') || mine.some((g) => partOf(g) !== 'body')) continue;
    for (const g of mine) {
      const j = g.userData.joint as JointTag;
      g.userData.joint = { ...j, pivot: [j.pivot[0], j.pivot[1] + dy, j.pivot[2]] };
    }
  }
  return out;
}

/**
 * Kapağın üst kenarı gövdeye (fitDoors): üst kenardaki köşe üstündeki yüzeye dek uzar; üstünde 60 cm içinde yüzey yoksa (kanadın
 * hücum kenarının önü) önce boyuna en yakın yüzeyin altına kayar (kapağın ortasına doğru, en çok 60 cm). En küçük yükselme (yoksa 0).
 */
function fitDoor(g: Geo): number {
  const P = gearProbe!;
  const pos = g.getAttribute('position');
  const idx = g.index;
  const n = idx ? idx.count : pos.count;
  // Kapağın (z, y) izdüşümü: köşenin hemen üstü kapakla dolu değilse köşe üst kenarda
  const T: number[] = [];
  for (let i = 0; i < n; i++) {
    const k = idx ? idx.getX(i) : i;
    T.push(pos.getZ(k), pos.getY(k));
  }
  let zc = 0;
  for (let i = 0; i < pos.count; i++) zc += pos.getZ(i);
  zc /= pos.count;
  const covered = (z: number, y: number) => {
    for (let t = 0; t < T.length; t += 6) {
      const az = T[t], ay = T[t + 1], bz = T[t + 2], by = T[t + 3], cz = T[t + 4], cy = T[t + 5];
      const d = (by - cy) * (az - cz) + (cz - bz) * (ay - cy);
      if (Math.abs(d) < 1e-10) continue;
      const l1 = ((by - cy) * (z - cz) + (cz - bz) * (y - cy)) / d;
      const l2 = ((cy - ay) * (z - cz) + (az - cz) * (y - cy)) / d;
      if (l1 >= 0 && l2 >= 0 && l1 + l2 <= 1) return true;
    }
    return false;
  };
  // Köşenin üstündeki yüzeye kayma: [dy, dz]; değiyorsa ya da içerideyse null
  const lift = (x: number, y: number, z: number): [number, number] | null => {
    const ys = P.column(x, z);
    // Yüzey köşenin 3 cm altıyla 1,2 cm üstü arasındaysa değiyor
    if (ys.some((v) => v >= y - 0.03 && v <= y + 0.012)) return null;
    const up = ys.find((v) => v > y);
    return up !== undefined && up - y < 0.6 ? [up - y + 0.008, 0] : null;
  };
  const seen = new Map<string, [number, number]>();
  const p = new THREE.Vector3();
  let low = Infinity;
  for (let i = 0; i < pos.count; i++) {
    p.fromBufferAttribute(pos, i);
    const key = `${Math.round(p.x * 1e4)},${Math.round(p.y * 1e4)},${Math.round(p.z * 1e4)}`;
    let m = seen.get(key);
    if (m === undefined) {
      m = [0, 0];
      if (!covered(p.z + Math.sign(zc - p.z) * 0.01, p.y + 0.02) && !inFrame(p, 0)) {
        const ys = P.column(p.x, p.z);
        const touch = ys.some((v) => v >= p.y - 0.03 && v <= p.y + 0.012);
        const hit = touch ? null : lift(p.x, p.y, p.z);
        if (hit) m = hit;
        else if (!touch && !ys.some((v) => v > p.y && v - p.y < 0.6)) {
          // Üstü boş: boyuna en yakın yüzeyin altına (önce kapağın ortasına doğru)
          const toward = Math.sign(zc - p.z) || 1;
          for (let k = 1; k <= 30 && !m[0]; k++) {
            for (const sd of [toward, -toward]) {
              const h = lift(p.x, p.y, p.z + sd * k * 0.02);
              if (h) {
                m = [h[0], sd * k * 0.02];
                break;
              }
            }
          }
        }
      }
      seen.set(key, m);
    }
    if (!m[0]) continue;
    keepOrig(g);
    pos.setY(i, p.y + m[0]);
    pos.setZ(i, p.z + m[1]);
    low = Math.min(low, m[0]);
  }
  if (low === Infinity) return 0;
  g.computeBoundingBox();
  g.computeBoundingSphere();
  return low;
}

/**
 * Pişirilmiş kapağa fitDoors'un kaymaları: ilk konumu 3 mm içinde eşleşen köşe aynı kadar kayar (kopya; yoksa aynısı). Normaller
 * ve UV aynı kalır.
 */
function fitBakedDoor(g: Geo | undefined, moved: number[] | undefined): Geo | undefined {
  if (!g || !moved || !moved.length) return g;
  const cell = (v: number) => Math.round(v / 0.005);
  const hash = new Map<string, number[]>();
  for (let i = 0; i < moved.length; i += 6) {
    const key = `${cell(moved[i])},${cell(moved[i + 1])},${cell(moved[i + 2])}`;
    if (!hash.has(key)) hash.set(key, []);
    hash.get(key)!.push(i);
  }
  const out = g.clone();
  const pos = out.getAttribute('position');
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    let best = -1;
    let bd = 0.003 ** 2;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) {
      for (const k of hash.get(`${cell(x) + a},${cell(y) + b},${cell(z) + c}`) ?? []) {
        const d = (moved[k] - x) ** 2 + (moved[k + 1] - y) ** 2 + (moved[k + 2] - z) ** 2;
        if (d < bd) {
          bd = d;
          best = k;
        }
      }
    }
    if (best >= 0) pos.setXYZ(i, x + moved[best + 3], y + moved[best + 4], z + moved[best + 5]);
  }
  pos.needsUpdate = true;
  out.computeBoundingBox();
  out.computeBoundingSphere();
  return out;
}

/** Gövde yanında sıra egzoz boruları: n adet, z0'dan dz arayla kuyruğa, y yüksekliğinde, iki yan. */
function stubRow(H: JetHull, n: number, z0: number, dz: number, y: number, r = 0.04): Geo[] {
  return [1, -1].flatMap((s) => Array.from({ length: n }, (_, i) => {
    const z = z0 - i * dz;
    return tag(new THREE.CylinderGeometry(r * 0.75, r * 1.1, r * 2.6, sg(5)).rotateZ(-s * Math.PI / 2).rotateY(s * 0.55).translate(s * (H.sideX(z, y) + r * 0.6), y, z), 'dark');
  }));
}

/** Çizimden sivri pervane göbeği: [z, yarıçap] öndeki uçtan arkaya. */
const spinnerRows = (rows: [number, number][], y = 0, x = 0) => tag(body(rows, 10, { x, y, smooth: true }), 'dark');

/** Anten direği (dik ya da eğik), dark. Dibi gövdenin içine girer, aralık kalmaz. */
const mastRod = (y0: number, z0: number, y1: number, z1: number, r = 0.018) => tag(rod(new THREE.Vector3(0, y0 - 0.2, z0), new THREE.Vector3(0, y1, z1), r, 5), 'dark');

/**
 * İnce çerçeve: kırık çizgi boyunca tek parça dört (düşükte üç) yüzlü boru, dark; closed değilse uçları açık. Çerçeve başına
 * ayrı silindir (rod) her kırılmada kapak ve sg ile 9 yüz demekti: He 177'nin camlı burnu ve panelleriyle model 87 bin üçgene
 * çıkıyordu.
 */
function polyTube(pts: THREE.Vector3[], r: number, closed = false): Geo {
  const N = DETAIL ? 4 : 3;
  const n = pts.length;
  const pos: number[] = [];
  const nor: number[] = [];
  const idx: number[] = [];
  let ref = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < n; i++) {
    const prev = pts[closed ? (i - 1 + n) % n : Math.max(0, i - 1)];
    const next = pts[closed ? (i + 1) % n : Math.min(n - 1, i + 1)];
    const t = next.clone().sub(prev).normalize();
    let u = ref.clone().sub(t.clone().multiplyScalar(ref.dot(t)));
    if (u.lengthSq() < 1e-6) u = new THREE.Vector3(1, 0, 0).sub(t.clone().multiplyScalar(t.x));
    u.normalize();
    const w = t.clone().cross(u);
    ref = u;
    for (let k = 0; k < N; k++) {
      const a = ((k + 0.5) / N) * Math.PI * 2;
      const d = u.clone().multiplyScalar(Math.cos(a)).add(w.clone().multiplyScalar(Math.sin(a)));
      pos.push(pts[i].x + d.x * r, pts[i].y + d.y * r, pts[i].z + d.z * r);
      nor.push(d.x, d.y, d.z);
    }
  }
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const j = (i + 1) % n;
    for (let k = 0; k < N; k++) {
      const a = i * N + k, a1 = i * N + ((k + 1) % N), b = j * N + k, b1 = j * N + ((k + 1) % N);
      idx.push(a, a1, b, a1, b1, b);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setIndex(idx);
  return tag(g, 'dark');
}

/**
 * Takım parçasının görünüşü (ayrıntı ağında köşe rengi, baseModel gearLooks): kara lastik, krom piston, boyalı bacak, destek ve
 * jant (uçağın alt rengi). Etiketsiz koyu parça (aks, fren, makas yatağı) eskisi gibi koyu metal.
 */
type GearShade = 'tyre' | 'chrome' | 'paint';
function gearShade(g: Geo, s: GearShade): Geo {
  g.userData.shade = s;
  return g;
}

/**
 * Lastikli tekerlek (aks X ekseninde): yuvarlak omuzlu kara lastik, jant ve göbek. Ayrıntılı modelde jantın iki yüzü profilden:
 * kenar dudağı, çanak, göbek, aks kapağı; dış yüz boyalı, ana tekerin iç yüzü koyu (fren). Ortadaki teker (kuyruk, burun) iki
 * yüzü de boyalı.
 */
function wheelParts(r: number, w: number, x: number, y: number, z: number): Geo[] {
  gearSink?.wheels.push({ x, y, z, r, w });
  // Profil (yarıçap, eksen boyu) r ve w biriminde; torna ekseni rotateZ ile −x'e döner
  const lathe = (p: [number, number][], seg: number) => new THREE.LatheGeometry(p.map(([a, b]) => new THREE.Vector2(a * r, b * w)), sg(seg)).rotateZ(Math.PI / 2).translate(x, y, z);
  const tyre = gearShade(lathe([[0.6, 0.46], [0.84, 0.5], [0.96, 0.38], [1, 0.12], [1, -0.12], [0.96, -0.38], [0.84, -0.5], [0.6, -0.46]], 18), 'tyre');
  if (!DETAIL) return [
    tyre,
    gearShade(new THREE.CylinderGeometry(r * 0.6, r * 0.6, w * 0.86, sg(14)).rotateZ(Math.PI / 2).translate(x, y, z), 'paint'),
    new THREE.CylinderGeometry(r * 0.22, r * 0.28, w * 1.1, sg(10)).rotateZ(Math.PI / 2).translate(x, y, z),
  ];
  // Jantın bir yüzü, lastik topuğundan aksa (sd: +1 modelde +x yanı)
  const rim: [number, number][] = [[0.6, 0.4], [0.63, 0.48], [0.5, 0.44], [0.3, 0.36], [0.19, 0.47], [0, 0.53]];
  const face = (sd: number) => lathe(rim.map(([a, b]) => [a, -sd * b]), 8);
  const out = Math.sign(x) || 1;
  const inner = face(-out);
  return [tyre, gearShade(face(out), 'paint'), Math.abs(x) > 0.45 ? inner : gearShade(inner, 'paint')];
}

/** Amortisörün görünen krom boyu: çizimdeki bacağın ~%22'si (uçak yükü altında), 8–32 cm. */
function pistonLen(len: number): number {
  return Math.max(0.08, Math.min(0.32, len * 0.22));
}

/**
 * Amortisörlü bacak (oleo) top'tan axle'a: üstte boyalı silindir (yarıçap r), altında krom piston (k·r); ayrıntılı modelde
 * silindirin ucunda sızdırmazlık bileziği, aksta mafsal. Görünen piston boyu expose (eskiden bacağın %44'ü: üst ucu gövdeye
 * uzayan bacakta krom yarım metreyi buluyordu).
 */
function oleo(top: THREE.Vector3, axle: THREE.Vector3, r: number, expose: number, k = 0.66, seg = 8): Geo[] {
  const u = axle.clone().sub(top).normalize();
  const e = Math.min(expose, top.distanceTo(axle) * 0.6);
  const gland = axle.clone().addScaledVector(u, -e);
  const out = [gearShade(rod(top, gland, r, seg), 'paint'), gearShade(rod(gland.clone().addScaledVector(u, -0.03), axle, r * k, seg), 'chrome')];
  if (DETAIL) out.push(
    gearShade(rod(gland.clone().addScaledVector(u, -0.03), gland.clone().addScaledVector(u, 0.012), r * 1.14, 6), 'paint'),
    gearShade(rod(axle.clone().addScaledVector(u, -Math.min(e * 0.45, r * 1.4)), axle.clone().addScaledVector(u, r * 0.35), r * 0.86, 6), 'paint'),
  );
  return out;
}

/**
 * MiG-15 iniş takımı (katlanır, eklemli). Ana bacaklar kanat kökünde, içe (gövdenin içine) toplanır; burun bacağı öne,
 * burnun içine. Her bacakta amortisör silindiri ve krom piston, makas bağlantısı, aks, lastikli tekerlek ve bacakla
 * dönen kapak (toplanınca altta kalır, yuvayı örter). Tekerlek altları yer çizgisinde (−gh).
 */
function migGear(gh: number): Geo[] {
  const out: Geo[] = [];
  const cyl = (r: number, y0: number, y1: number, x: number, z: number) => new THREE.CylinderGeometry(r, r, y0 - y1, sg(10)).translate(x, (y0 + y1) / 2, z);
  const bar = (a: V3, b: V3, w: number) => rod(new THREE.Vector3(...a), new THREE.Vector3(...b), w, 6);
  const RW = 0.33;
  for (const s of [1, -1]) {
    const x = s * 1.55;
    const z = -0.45;
    const top = -0.12;
    const axle = -gh + RW;
    notePoint(new THREE.Vector3(x, top, z), 'leg');
    notePoint(new THREE.Vector3(x - s * 0.4, -0.16, z + 0.04), 'stay');
    const parts = [
      gearShade(cyl(0.075, top, -0.95, x, z), 'paint'),
      gearShade(cyl(0.052, -0.9, axle + 0.04, x, z), 'chrome'),
      ...(DETAIL ? [gearShade(cyl(0.086, -0.92, -0.965, x, z), 'paint')] : []),
      new THREE.CylinderGeometry(0.045, 0.045, 0.2, sg(8)).rotateZ(Math.PI / 2).translate(x - s * 0.1, axle, z),
      gearShade(bar([x, -0.92, z - 0.06], [x, -1.18, z - 0.17], 0.022), 'paint'),
      gearShade(bar([x, -1.18, z - 0.17], [x, axle + 0.05, z - 0.05], 0.022), 'paint'),
      gearShade(bar([x, -0.7, z], [x - s * 0.4, -0.16, z + 0.04], 0.03), 'paint'),
      ...wheelParts(RW, 0.16, x - s * 0.17, axle, z),
    ];
    // Kapak gövde boyasında (gümüş), bacak ve tekerlek koyu
    const door = new THREE.BoxGeometry(0.025, 0.85, 0.42).translate(x + s * 0.11, -0.62, z);
    out.push(...joint(s > 0 ? 'takimL' : 'takimR', [x, top, z], [...parts.map((g) => tag(g, 'dark')), door], false, [0, 0, 1]));
  }
  const NR = 0.24;
  const nz = 2.35;
  const ntop = -0.4;
  const naxle = -gh + NR;
  notePoint(new THREE.Vector3(0, ntop, nz), 'nose');
  const nose = [
    gearShade(cyl(0.06, ntop, -0.8, 0, nz), 'paint'),
    gearShade(cyl(0.044, -0.75, -1.0, 0, nz), 'chrome'),
    ...(DETAIL ? [gearShade(cyl(0.07, -0.775, -0.81, 0, nz), 'paint')] : []),
    gearShade(new THREE.BoxGeometry(0.3, 0.07, 0.12).translate(0, -1.02, nz), 'paint'),
    ...[1, -1].map((s) => gearShade(new THREE.BoxGeometry(0.03, -1.02 - naxle + 0.04, 0.1).translate(s * 0.11, (-1.02 + naxle) / 2, nz), 'paint')),
    new THREE.CylinderGeometry(0.03, 0.03, 0.26, sg(8)).rotateZ(Math.PI / 2).translate(0, naxle, nz),
    ...wheelParts(NR, 0.13, 0, naxle, nz),
  ];
  const nDoor = new THREE.BoxGeometry(0.36, 0.6, 0.025).translate(0, -0.7, nz - 0.13);
  out.push(...joint('takimN', [0, ntop, nz], [...nose.map((g) => tag(g, 'dark')), nDoor], false, [1, 0, 0]));
  return out;
}

/** MiG-15 gövde çizgisi [z, yarıçap] (dudak içinden kuyruğa) ve kesitin yükseklik oranı. */
const MIG_SKIN: [number, number][] = [
  [4.36, 0.405], [4.48, 0.42], [4.55, 0.45], [4.54, 0.485], [4.47, 0.51], [4.3, 0.545], [3.8, 0.6], [3.0, 0.665], [2.0, 0.72],
  [1.0, 0.74], [0.0, 0.735], [-1.0, 0.705], [-2.0, 0.65], [-3.0, 0.575], [-4.0, 0.49], [-4.7, 0.425], [-5.08, 0.39], [-5.12, 0.37],
];
const MIG_SY = 1.08;
/** Hava freni kapağı: ön kenar z, boy, yükseklik, orta y. */
const MIG_BRAKE = { zf: -2.85, len: 0.85, h: 0.55, y: 0.05 };

/** Gövdenin z'deki yarıçapı (dış çizgiden). */
function migRadius(z: number): number {
  for (let i = 3; i < MIG_SKIN.length - 1; i++) {
    const [z0, r0] = MIG_SKIN[i];
    const [z1, r1] = MIG_SKIN[i + 1];
    if (z <= z0 && z >= z1) return r0 + ((z - z0) / (z1 - z0)) * (r1 - r0);
  }
  return MIG_SKIN[MIG_SKIN.length - 1][1];
}

/**
 * Gövde yüzeyine oturan kavisli yama (hava freni kapağı ve yuvası): s yanında, z ve y aralığında. off: yüzeyden dışarı
 * pay; inner verilirse iç yüzü ve kenarları da kurulur (kalınlıklı kapak, açılınca içi de görünür).
 */
function brakeShell(s: number, z0: number, z1: number, y0: number, y1: number, off: number, inner: number | null): Geo {
  const NZ = sg(4);
  const NY = sg(3);
  const at = (i: number, j: number, o: number): V3 => {
    const z = z0 + ((z1 - z0) * i) / NZ;
    const y = y0 + ((y1 - y0) * j) / NY;
    const r = migRadius(z);
    return [s * (Math.sqrt(Math.max(r * r - (y / MIG_SY) ** 2, 0.01)) + o), y, z];
  };
  const pos: number[] = [];
  const quad = (a: V3, b: V3, c: V3, d: V3, want: V3) => {
    const n = new THREE.Vector3(...b).sub(new THREE.Vector3(...a)).cross(new THREE.Vector3(...c).sub(new THREE.Vector3(...a)));
    const flip = n.dot(new THREE.Vector3(...want)) < 0;
    const list = flip ? [a, c, b, b, c, d] : [a, b, c, c, b, d];
    for (const p of list) pos.push(...p);
  };
  for (let i = 0; i < NZ; i++) {
    for (let j = 0; j < NY; j++) {
      quad(at(i, j, off), at(i + 1, j, off), at(i, j + 1, off), at(i + 1, j + 1, off), [s, 0, 0]);
      if (inner !== null) quad(at(i, j, inner), at(i + 1, j, inner), at(i, j + 1, inner), at(i + 1, j + 1, inner), [-s, 0, 0]);
    }
  }
  if (inner !== null) {
    for (let i = 0; i < NZ; i++) {
      quad(at(i, 0, off), at(i + 1, 0, off), at(i, 0, inner), at(i + 1, 0, inner), [0, -1, 0]);
      quad(at(i, NY, off), at(i + 1, NY, off), at(i, NY, inner), at(i + 1, NY, inner), [0, 1, 0]);
    }
    for (let j = 0; j < NY; j++) {
      quad(at(0, j, off), at(0, j + 1, off), at(0, j, inner), at(0, j + 1, inner), [0, 0, 1]);
      quad(at(NZ, j, off), at(NZ, j + 1, off), at(NZ, j, inner), at(NZ, j + 1, inner), [0, 0, -1]);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}

/**
 * MiG-15 gövdesi: yuvarlak dudaklı burun hava girişi, içinde kanal, ortada dikey ayırıcı, dipte kompresör yüzü ve
 * göbeği; arkaya incelen gövde, kuyrukta egzoz borusu, türbin yüzü ve göbeği. Kesit biraz yüksek. Profil çizgileri dış
 * yüzde burundan kuyruğa, kanal ve borunun içinde ters yönde (yüzleri içe bakar).
 */
/** Hava freni yuvası: kapağın altında koyu, gövdeye oturan kavisli yama. Kapaktan küçük: kapalıyken görünmez, uzakta
 * kesik kesik çizgi vermez; kapak açılınca ortaya çıkar. */
function migWells(): Geo[] {
  const { zf, len, h, y } = MIG_BRAKE;
  return [1, -1].map((s) => tag(brakeShell(s, zf - 0.02, zf - len + 0.02, y - h / 2 + 0.02, y + h / 2 - 0.02, 0.004, null), 'dark'));
}

/**
 * Blender'da kurulan ya da dokulanan uçaklar (2026-11-20; tools/blender/README.md): yalnız ayrıntılı modelde (Orta ve
 * Yüksek kalite, hangar vitrini). Dosyalar public/ucak'ta; bir tür ilk kez istenince yüklenir (requestSkin), o zamana dek
 * kodla boyanmış model çizilir, yüklenince o türün modeli yeniden kurulur (skinStamp artar).
 * - Dokulu türler (SKIN_KINDS): oyunun kendi geometrisi UV ile geri gelir ('solid', 'j:<eklem>' ve uzak görünüş için
 *   seyreltilmiş '-lod' kopyaları; Draco), dokular boya (albedo), normal ve AO + parlaklık (WebP). Armalar ve egzoz isi
 *   gölgelendiriciden.
 * - MiG-15: gövde, kanat, kuyruk ve kanopi Blender'da kurulmuş geometri (mig15.glb; nesne adı "<parça>-<ad>": body, glass,
 *   dark; kumanda yüzeylerinde glTF extras: joint, pivot, axis, big), normal haritası ve AO. Boya, armalar, takım, hava
 *   frenleri, lambalar ve pilot kodla.
 */
const SKIN_KINDS = new Set([
  'hurricane', 'ju87b', 'bf109e', 'spitfire', 'bf110', 'he111', 'i16', 'a6m', 'blenheim',
  'spitfire5', 'spitfire9', 'bf109f', 'bf109g', 'p47', 'il2', 'il2m3', 'typhoon', 'tempest', 'il10', 'sbd', 'ju87d', 'sb2c', 'ju88', 'b25', 'b17',
  'p40', 'pe2', 'yak3', 'la7', 'p38', 'f6f', 'lancaster', 'mosquito', 'seafury', 'f8f', 'f4u', 'ad4', 'a26', 'b29', 'fw190', 'p51d',
  'me262', 'me262u4', 'meteor', 'meteor8', 'sabre', 'sabre40', 'f84', 'he162', 'p80', 'vampire', 'ar234', 'canberra', 'il28', 'ar234c', 'b57b', 'tu14',
  'ki43', 'ki61', 'ki84', 'd3a', 'g4m', 'd4y', 'ki44', 'b5n', 'b6n', 'yak1', 'ki51', 'ki21', 'ki45', 'n1k2', 'ki67', 'kikka', 'a6m5', 'ki102', 'j2m', 'hs129', 'hs123', 'do217', 'he112', 'fw190d', 'he177', 'me410', 'mig3', 'lagg3', 'il4', 'f4f', 'yak9', 'su9', 'pe8', 'mig9', 'la5fn', 'tu2', 'a20',
  'seahurricane', 'hurricane4', 'spitfire14', 'attacker', 'whirlwind', 'beaufighter', 'hornet', 'halifax',
]);
const glbSkin = new Map<string, { geos: Map<string, Geo>; albedo: THREE.Texture; normal: THREE.Texture; aos: THREE.Texture }>();
let glbMig: { geo: Geo; part: Part; joint: JointTag | null }[] | null = null;
let glbMigTex: { normal: THREE.Texture; ao: THREE.Texture } | null = null;
const skinLoads = new Map<string, Promise<void>>();
let skinVersion = 0;

/** Yüklenmiş Blender modellerinin sürümü: artınca modeller yeniden kurulmalı (park eden uçaklar). */
export function skinStamp(): number {
  return skinVersion;
}

/** Türün Blender modeli hazır mı (ya da hiç yok mu); değilse yüklemeyi başlatır. Hazır değilken kodla boyanmış model çizilir. */
export function requestSkin(kind: string): boolean {
  kind = skinOf(kind);
  if (kind === 'mig15' ? glbMig !== null : !SKIN_KINDS.has(kind) || glbSkin.has(kind)) return true;
  if (!skinLoads.has(kind)) skinLoads.set(kind, loadSkin(kind).catch((e) => console.warn('uçak modeli', kind, e)));
  return false;
}

/** Türün Blender modeli yüklenene dek bekle (hangar vitrini, görsel araçları). */
export async function ensureSkin(kind: string): Promise<void> {
  if (!requestSkin(kind)) await skinLoads.get(skinOf(kind));
}

/** Blender modelini başka türle paylaşan model (Doğu Almanya'nın MiG-15'i: aynı glb, arması gölgelendiricide). */
function skinOf(kind: string): string {
  return kind === 'mig15ddr' ? 'mig15' : kind;
}

/** Bütün Blender modelleri (ansiklopedi ve üretim görselleri). */
export async function loadAllSkins(): Promise<void> {
  await Promise.all(['mig15', ...SKIN_KINDS].map(ensureSkin));
}

let gltfLoader: Promise<import('three/examples/jsm/loaders/GLTFLoader.js').GLTFLoader> | null = null;
/** glTF yükleyici (Draco çözücüsü public/draco'da; işçide çözer, kare döngüsünü bekletmez). Toplar da kullanır (gunSkins.ts). */
export function gltf() {
  gltfLoader ??= (async () => {
    const [{ GLTFLoader }, { DRACOLoader }] = await Promise.all([
      import('three/examples/jsm/loaders/GLTFLoader.js'),
      import('three/examples/jsm/loaders/DRACOLoader.js'),
    ]);
    const draco = new DRACOLoader();
    draco.setDecoderPath(`${import.meta.env.BASE_URL}draco/`);
    draco.setDecoderConfig({ type: 'wasm' });
    return new GLTFLoader().setDRACOLoader(draco);
  })();
  return gltfLoader;
}

/**
 * Yeni yüklenen Blender dokularını ekran kartına gönderen (gameRenderer.ts: kare başına bir doku); yoksa ilk çizimde gider.
 * Bir türün üç dokusu aynı karede gidince oyun takılıyordu (2026-12-13). Model ancak dokuları gidince hazır sayılır.
 */
let uploader: ((list: THREE.Texture[]) => Promise<void>) | null = null;
export function setTextureUploader(fn: (list: THREE.Texture[]) => Promise<void>): void {
  uploader = fn;
}
export function uploadTextures(list: THREE.Texture[]): Promise<void> {
  return uploader ? uploader(list) : Promise.resolve();
}

const texLoader = new THREE.TextureLoader();
/** createImageBitmap seçenekleriyle güvenilir mi (GLTFLoader'ın sınaması: eski Safari ve Firefox seçenekleri yok sayıyor ya da bozuk uyguluyor). */
export const BITMAPS = (() => {
  if (typeof createImageBitmap === 'undefined' || typeof navigator === 'undefined') return false;
  const ua = navigator.userAgent;
  if (/^((?!chrome|android).)*safari/i.test(ua) && Number(/Version\/(\d+)/.exec(ua)?.[1] ?? -1) < 17) return false;
  const fx = /Firefox\/(\d+)\./.exec(ua);
  return !(fx && Number(fx[1]) < 98);
})();
/** Telefon ve tablet: uçak ve top dokuları yarı boyda (ekran kartında dörtte bir yer; tür başına ~50 MB yerine ~12 MB). */
const SMALL_TEX = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
/** Aynı anda çözülmüş ama gönderilmemiş en çok resim (2048² resim 16 MB): birçok tür birden istenince bellek şişmesin. */
const DECODE_SLOTS = 3;
let decoding = 0;
const decodeWait: (() => void)[] = [];

/**
 * Pişirilmiş doku (public altındaki yol). glTF UV'si ters v ile yazılır: doku çevrilmeden yüklenir. Oyunda (kuyruk varken) doku
 * ekran kartına gidince döner.
 * Dosya ana iş parçacığında çözülmez (2026-12-13): 2048² WebP ekran kartına giderken çözülünce kare ~30 ms, telefonda (işlemci
 * 4× yavaş) ~150 ms takılıyordu. Tam boy createImageBitmap ile (tarayıcı arka planda çözer), telefonda yarı boy işçide
 * (texWorker.ts; sayfadaki küçültme ana iş parçacığında kalıyordu). Gönderilen resim sonra kapatılır, yerine dosyanın kendisi
 * (img) konur: başka çizici (hangar vitrini) ya da yeniden kurulan bağlam ondan yükler. Görsel araçlarında (kuyruk yok), eski
 * Safari ve Firefox'ta ve çözülemeyen dosyada eski yol (TextureLoader; resim gönderilirken çözülür).
 * shrink: telefonda yarı boy (uçak ve top dokuları; en az 1024 olanlar).
 */
export async function bakedTexture(path: string, srgb: boolean, shrink = false): Promise<THREE.Texture> {
  const url = `${import.meta.env.BASE_URL}${path}`;
  const fast = uploader && BITMAPS ? await bitmapTexture(url, srgb, shrink && SMALL_TEX) : null;
  if (fast) return fast;
  const t = texSetup(await texLoader.loadAsync(url), srgb);
  await uploadTextures([t]);
  return t;
}

function texSetup(t: THREE.Texture, srgb: boolean): THREE.Texture {
  t.flipY = false;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = 4;
  return t;
}

/** Arka planda çözülen doku, gönderilmiş olarak; çözülemezse null (eski yol). */
async function bitmapTexture(url: string, srgb: boolean, half: boolean): Promise<THREE.Texture | null> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`doku ${res.status}: ${url}`);
  const blob = await res.blob();
  if (decoding < DECODE_SLOTS) decoding++;
  else await new Promise<void>((go) => decodeWait.push(go));
  try {
    const bmp = (half ? await decodeInWorker(blob, srgb) : null) ?? await decodeHere(blob, srgb);
    if (!bmp) return null;
    const t = texSetup(new THREE.Texture(bmp), srgb);
    t.needsUpdate = true;
    await uploadTextures([t]);
    retire(t, blob, bmp);
    return t;
  } finally {
    // Sıradakine yer devredilir
    const next = decodeWait.shift();
    if (next) next();
    else decoding--;
  }
}

/** Tam boy, tarayıcının arka planında; renk dönüşümü ve alfa TextureLoader yolundaki gibi (renk dokusunda varsayılan, ötekilerde hiç). */
async function decodeHere(blob: Blob, srgb: boolean): Promise<ImageBitmap | null> {
  try {
    return await createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: srgb ? 'default' : 'none' });
  } catch {
    return null;
  }
}

let texWorker: Worker | null | undefined;
const texJobs = new Map<number, (bmp: ImageBitmap | null) => void>();
let texJobId = 0;
/** Yarı boy, işçide (texWorker.ts); işçi açılamazsa ya da çözemezse null. */
function decodeInWorker(blob: Blob, srgb: boolean): Promise<ImageBitmap | null> {
  if (texWorker === undefined) {
    try {
      const w = new Worker(new URL('./texWorker.ts', import.meta.url), { type: 'module' });
      w.onmessage = (e: MessageEvent<TexDone>) => {
        texJobs.get(e.data.id)?.(e.data.bmp);
        texJobs.delete(e.data.id);
      };
      // Açılamadı (eski tarayıcı): bekleyenler tam boy çözülür, işçi bir daha denenmez
      w.onerror = () => {
        texWorker = null;
        w.terminate();
        for (const done of texJobs.values()) done(null);
        texJobs.clear();
      };
      texWorker = w;
    } catch {
      texWorker = null;
    }
  }
  const w = texWorker;
  if (!w) return Promise.resolve(null);
  return new Promise((done) => {
    const job: TexJob = { id: ++texJobId, blob, srgb };
    texJobs.set(job.id, done);
    w.postMessage(job);
  });
}

/**
 * Gönderilen resmi bırak (2048² resim bellekte 16 MB tutar): yerine dosyanın kendisi (img; tarayıcı çözülmüş hâlini gerekince
 * atar). Sürüm artmaz: gönderildiği çizici yeniden yüklemez, başka çizici img'den (tam boy) yükler.
 */
function retire(t: THREE.Texture, blob: Blob, bmp: ImageBitmap): void {
  const src = URL.createObjectURL(blob);
  const img = new Image();
  img.onload = () => {
    URL.revokeObjectURL(src);
    if (t.source.data === bmp) t.source.data = img;
    bmp.close();
  };
  img.onerror = () => URL.revokeObjectURL(src);
  img.src = src;
}
const skinTexture = (f: string, srgb: boolean) => bakedTexture(`ucak/${f}`, srgb, true);

async function loadSkin(kind: string): Promise<void> {
  const loader = await gltf();
  if (kind === 'mig15') {
    const [g, normal, ao] = await Promise.all([
      loader.loadAsync(`${import.meta.env.BASE_URL}ucak/mig15.glb`), skinTexture('mig15_normal.webp', false), skinTexture('mig15_ao.webp', false),
    ]);
    g.scene.updateMatrixWorld(true);
    const out: { geo: Geo; part: Part; joint: JointTag | null }[] = [];
    g.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      const node = m.userData.joint ? m : (m.parent ?? m);
      const ud = { ...node.userData, ...m.userData } as { joint?: string; pivot?: V3; axis?: V3; big?: number };
      const geo = (m.geometry as Geo).clone().applyMatrix4(m.matrixWorld);
      const name = (m.name || node.name || '').split('-')[0];
      const part: Part = name === 'glass' || name === 'dark' ? name : 'body';
      out.push({ geo, part, joint: ud.joint ? { name: ud.joint, pivot: ud.pivot!, axis: ud.axis, big: ud.big !== 0 } : null });
    });
    glbMig = out;
    glbMigTex = { normal, ao };
  } else {
    const [g, albedo, normal, aos] = await Promise.all([
      loader.loadAsync(`${import.meta.env.BASE_URL}ucak/${kind}.glb`),
      skinTexture(`${kind}_albedo.webp`, true), skinTexture(`${kind}_normal.webp`, false), skinTexture(`${kind}_aos.webp`, false),
    ]);
    g.scene.updateMatrixWorld(true);
    const geos = new Map<string, Geo>();
    g.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      const geo = (m.geometry as Geo).clone().applyMatrix4(m.matrixWorld);
      geo.computeBoundingSphere();
      // GLTFLoader düğüm adındaki ':' gibi işaretleri siler: anahtar her iki yanda da yalnız harf ve rakam ('solid', 'jaileronL',
      // seyrek kopyalar 'solidlod', 'jaileronLlod')
      const key = (m.name || m.parent?.name || '').replace(/[^A-Za-z0-9]/g, '');
      if (key.endsWith('lod')) matchWinding(geo);
      geos.set(key, geo);
    });
    glbSkin.set(kind, { geos, albedo, normal, aos });
  }
  // Bu türün önbellekteki ayrıntılı modelleri yeniden kurulsun (sade model Blender'dan etkilenmez)
  const own = (k: string) => skinOf(k.split('|')[0]) === kind && !k.endsWith('|0');
  for (const k of [...geoCache.keys()]) if (own(k)) geoCache.delete(k);
  for (const k of [...parkedCache.keys()]) if (own(k)) parkedCache.delete(k);
  skinVersion++;
}

/**
 * Seyreltilmiş geometride sarımı köşe normalleriyle çelişen üçgeni çevir. Oyunun dönel gövdelerinin bir kısmı içe sarımlı ve
 * normali de içe dönük (iki yüzlü çizimde ışık doğru); seyreltme bu bölgeleri birleştirince sarım karışıyor, iki yüzlü çizim
 * normali ters çevirip benek benek karanlık yüzler veriyordu.
 */
function matchWinding(g: Geo): void {
  const idx = g.index;
  const p = g.getAttribute('position');
  const n = g.getAttribute('normal');
  if (!idx || !n) return;
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  const c = new THREE.Vector3();
  for (let t = 0; t + 2 < idx.count; t += 3) {
    const i0 = idx.getX(t);
    const i1 = idx.getX(t + 1);
    const i2 = idx.getX(t + 2);
    a.fromBufferAttribute(p, i0);
    b.fromBufferAttribute(p, i1).sub(a);
    c.fromBufferAttribute(p, i2).sub(a);
    b.cross(c);
    const d = b.x * (n.getX(i0) + n.getX(i1) + n.getX(i2)) + b.y * (n.getY(i0) + n.getY(i1) + n.getY(i2)) + b.z * (n.getZ(i0) + n.getZ(i1) + n.getZ(i2));
    if (d < 0) {
      idx.setX(t + 1, i2);
      idx.setX(t + 2, i1);
    }
  }
  idx.needsUpdate = true;
}

/** Uçağın boyası (festive.ts karlı görünümü bunu bulup kar örtüsü eklenmiş kopyasıyla değiştirir). */
function markSkin(m: THREE.MeshPhongMaterial): THREE.MeshPhongMaterial {
  m.userData.acSkin = true;
  return m;
}

/** Boya malzemesi Blender'da pişirilmiş dokularla. */
function bakedPaint(m: THREE.MeshPhongMaterial, sk: { albedo: THREE.Texture; normal: THREE.Texture; aos: THREE.Texture }): THREE.MeshPhongMaterial {
  m.map = sk.albedo;
  m.normalMap = sk.normal;
  m.aoMap = sk.aos;
  m.aoMapIntensity = 1;
  m.defines = { ...m.defines, SKIN_BAKED: '', SKIN_BAKED_COLOR: '' };
  const key0 = m.customProgramCacheKey.bind(m);
  m.customProgramCacheKey = () => `${key0()}-bakedc`;
  return m;
}

/**
 * Boya türü başına boş birer malzeme: ilk uçak kalkınca ya da üsse yaklaşınca derleme beklenmesin (warm.ts). Ayrıntılı modelde
 * üç sürüm: Blender dokulu, doku inene dek çizilen kodla boyanmış (eskiden hazırlanmıyordu: Il-2 taarruzunda ilk kalkışta oyun
 * ~0,6 sn donuyordu, 2026-12-13) ve MiG-15'in normal ve AO dokulu boyası.
 */
function skinWarmMaterials(detail: number): THREE.Material[] {
  const albedo = new THREE.Texture();
  albedo.colorSpace = THREE.SRGBColorSpace;
  const tex = new THREE.Texture();
  return (['matte', 'gloss', 'metal'] as const).flatMap((finish) => {
    const make = () => skinMaterial({ livery: { finish, top: [0x808080], under: 0x808080 }, noseZ: 0, span: 10, soot: [], marks: [], nation: null }, detail);
    if (!detail) return [make()];
    const list = [bakedPaint(make(), { albedo, normal: tex, aos: tex }), make()];
    if (finish === 'metal') {
      const m = make();
      m.normalMap = tex;
      m.aoMap = tex;
      m.defines = { ...m.defines, SKIN_BAKED: '' };
      const key = m.customProgramCacheKey.bind(m);
      m.customProgramCacheKey = () => `${key()}-baked`;
      list.push(m);
    }
    return list;
  });
}

/** Pişirilmiş dokular boya malzemesine (Blender modeli olan tür, ayrıntılı modelde). */
function bakedSkin(kind: string, detail: number, m: THREE.MeshPhongMaterial): THREE.MeshPhongMaterial {
  const sk = detail ? glbSkin.get(kind) : undefined;
  if (sk) return bakedPaint(m, sk);
  if (skinOf(kind) !== 'mig15' || !glbMig || !glbMigTex || !detail) return m;
  m.normalMap = glbMigTex.normal;
  m.aoMap = glbMigTex.ao;
  m.aoMapIntensity = 1;
  m.defines = { ...m.defines, SKIN_BAKED: '' };
  const key = m.customProgramCacheKey.bind(m);
  m.customProgramCacheKey = () => `${key()}-baked`;
  return m;
}

function migFuselage(): Geo[] {
  const sy = MIG_SY;
  const skin = MIG_SKIN;
  const wells = migWells();
  const disc = (r: number, z: number, back: boolean) => {
    const g = new THREE.CircleGeometry(r, sg(14)).scale(1, sy, 1);
    if (back) g.rotateY(Math.PI);
    return tag(g.translate(0, 0, z), 'dark');
  };
  const hubCone = (r: number, len: number, z: number, dir: number) =>
    tag(new THREE.ConeGeometry(r, len, sg(10)).rotateX((dir * Math.PI) / 2).translate(0, 0, z + (dir * len) / 2), 'dark');
  return [
    ...wells,
    body(skin, 12, { sy, smooth: true }),
    tag(body([[3.9, 0.376], [4.1, 0.388], [4.36, 0.405]], 12, { sy }), 'dark'),
    disc(0.377, 3.9, false),
    hubCone(0.12, 0.26, 3.9, 1),
    new THREE.BoxGeometry(0.04, 0.8, 0.6).translate(0, 0, 4.2),
    tag(body([[-5.12, 0.37], [-5.06, 0.35], [-4.75, 0.336]], 12, { sy }), 'dark'),
    disc(0.337, -4.75, true),
    hubCone(0.13, 0.3, -4.75, -1),
  ];
}

// ---------------------------------------------------------------- çizimden kurulan jetler (F-84, F-86)

/** Gövde kesiti: z, yarı en, üst çizgi y, alt çizgi y, en geniş yerin y'si (kesit yumurta: üst ve alt yarı ayrı). */
type JetSec = [number, number, number, number, number];

const spow = (v: number, e: number) => Math.sign(v) * Math.abs(v) ** e;

/**
 * Üç görünüş çiziminden alınmış kesitlerle yüzey (gövde, kanopi, kanal). Kesitler sırayla bağlanır: z azalırken yüz
 * dışa, artarken içe bakar; böylece hava girişi kanalın içinden başlayıp dudağı dönerek gövdeye geçebilir. Yüksek
 * ayrıntıda kesitler Chaikin ile yumuşar. p: kesit dolgunluğu (2 elips, büyüdükçe kare); pTop: üst yarının ayrı
 * dolgunluğu (2'nin altı sivrilir: Me 262'nin üçgen kesiti).
 */
class JetHull {
  readonly secs: JetSec[];
  /** Dış yüzey: en öndeki kesitten kuyruğa (z azalan). */
  private readonly outer: JetSec[];

  /** smooth: Chaikin adım sayısı (true = 2); kesitleri zaten sık olan gövdede 1 üçgeni yarıya indirir. */
  constructor(raw: JetSec[], private readonly p = 2.2, smooth: boolean | number = true, private readonly pTop = p) {
    this.secs = (DETAIL && smooth ? chaikinN(raw, smooth === true ? 2 : smooth) : raw) as JetSec[];
    let nose = 0;
    this.secs.forEach((s, i) => {
      if (s[0] > this.secs[nose][0]) nose = i;
    });
    this.outer = this.secs.slice(nose);
  }

  /** Dış yüzeyin z'deki kesiti. */
  at(z: number): JetSec {
    const o = this.outer;
    for (let i = 0; i < o.length - 1; i++) {
      if (z <= o[i][0] && z >= o[i + 1][0]) {
        const k = (o[i][0] - z) / (o[i][0] - o[i + 1][0] || 1);
        return o[i].map((v, j) => v + (o[i + 1][j] - v) * k) as JetSec;
      }
    }
    return z > o[0][0] ? o[0] : o[o.length - 1];
  }

  /** Kesit halkasının a açısındaki noktası [x, y] (0 +x yanı, π/2 üst); off: yüzeyden dışarı pay. */
  ring(s: JetSec, a: number, off = 0): [number, number] {
    const [, w, top, bot, wy] = s;
    const sn = Math.sin(a);
    const e = 2 / (sn >= 0 ? this.pTop : this.p);
    const x = w * spow(Math.cos(a), e);
    const y = (sn >= 0 ? top - wy : wy - bot) * spow(sn, e);
    const k = 1 + off / (Math.hypot(x, y) || 1);
    return [x * k, wy + y * k];
  }

  /** Dış yüzey noktası (s: yan, −1'de x aynalı). */
  pt(z: number, a: number, off = 0, s = 1): V3 {
    const [x, y] = this.ring(this.at(z), a, off);
    return [s * x, y, z];
  }

  /** Bütün yüzey. caps: birinci ve son kesite kapak. */
  geo(seg: number, caps: [boolean, boolean] = [false, false]): Geo {
    const n = sg(seg);
    const list = this.secs;
    const pos: number[] = [];
    for (const s of list) {
      for (let k = 0; k < n; k++) {
        const [x, y] = this.ring(s, (k / n) * Math.PI * 2);
        pos.push(x, y, s[0]);
      }
    }
    const idx: number[] = [];
    for (let i = 0; i < list.length - 1; i++) {
      for (let k = 0; k < n; k++) {
        const a = i * n + k;
        const b = (i + 1) * n + k;
        const a1 = i * n + ((k + 1) % n);
        const b1 = (i + 1) * n + ((k + 1) % n);
        idx.push(a, b, a1, a1, b, b1);
      }
    }
    const cap = (i: number, front: boolean) => {
      const s = list[i];
      const ci = pos.length / 3;
      pos.push(0, (s[2] + s[3]) / 2, s[0]);
      for (let k = 0; k < n; k++) {
        const a = i * n + k;
        const a1 = i * n + ((k + 1) % n);
        idx.push(...(front ? [ci, a, a1] : [ci, a1, a]));
      }
    };
    if (caps[0]) cap(0, true);
    if (caps[1]) cap(list.length - 1, false);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }

  /** Kesitin z'deki düz kapağı (kanal ve boru dibi); facing: bakış yönü (+1 burna, −1 kuyruğa). */
  disc(z: number, facing: number, seg: number): Geo {
    const s = this.at(z);
    const n = sg(seg);
    const pos: number[] = [];
    for (let k = 0; k < n; k++) {
      const [x0, y0] = this.ring(s, (k / n) * Math.PI * 2);
      const [x1, y1] = this.ring(s, ((k + 1) / n) * Math.PI * 2);
      const c: V3 = [0, (s[2] + s[3]) / 2, z];
      if (facing > 0) pos.push(...c, x0, y0, z, x1, y1, z);
      else pos.push(...c, x1, y1, z, x0, y0, z);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.computeVertexNormals();
    return g;
  }

  /**
   * Gövdeye oturan kavisli yama: z aralığı, açı aralığı (ring ile aynı), yüzeyden pay. inner verilirse iç yüzü ve
   * kenarları da kurulur (kalınlıklı kapak, açılınca içi de görünür). Dış yüz pürüzsüz, kenarlar köşeli.
   */
  patch(s: number, z0: number, z1: number, a0: number, a1: number, off: number, inner: number | null = null, n = 3): Geo {
    const NZ = sg(n);
    const NA = sg(n);
    const at = (i: number, j: number, o: number) => this.pt(z0 + ((z1 - z0) * i) / NZ, a0 + ((a1 - a0) * j) / NA, o, s);
    const [mx, my] = this.ring(this.at((z0 + z1) / 2), (a0 + a1) / 2);
    const out = new THREE.Vector3(s * mx, my - this.at((z0 + z1) / 2)[4], 0);
    const pos: number[] = [];
    const face: number[] = [];
    const quad = (list: number[], a: V3, b: V3, c: V3, d: V3, want: THREE.Vector3) => {
      const n = new THREE.Vector3(...b).sub(new THREE.Vector3(...a)).cross(new THREE.Vector3(...c).sub(new THREE.Vector3(...a)));
      for (const p of n.dot(want) < 0 ? [a, c, b, b, c, d] : [a, b, c, c, b, d]) list.push(...p);
    };
    for (let i = 0; i < NZ; i++) {
      for (let j = 0; j < NA; j++) {
        quad(face, at(i, j, off), at(i + 1, j, off), at(i, j + 1, off), at(i + 1, j + 1, off), out);
        if (inner !== null) quad(pos, at(i, j, inner), at(i + 1, j, inner), at(i, j + 1, inner), at(i + 1, j + 1, inner), out.clone().negate());
      }
    }
    if (inner !== null) {
      const along = new THREE.Vector3(0, 0, Math.sign(z0 - z1));
      for (let j = 0; j < NA; j++) {
        quad(pos, at(0, j, off), at(0, j + 1, off), at(0, j, inner), at(0, j + 1, inner), along);
        quad(pos, at(NZ, j, off), at(NZ, j + 1, off), at(NZ, j, inner), at(NZ, j + 1, inner), along.clone().negate());
      }
      for (let i = 0; i < NZ; i++) {
        const e0 = new THREE.Vector3(...at(i, 0, off)).sub(new THREE.Vector3(...at(i, 1, off)));
        const e1 = new THREE.Vector3(...at(i, NA, off)).sub(new THREE.Vector3(...at(i, NA - 1, off)));
        quad(pos, at(i, 0, off), at(i + 1, 0, off), at(i, 0, inner), at(i + 1, 0, inner), e0);
        quad(pos, at(i, NA, off), at(i + 1, NA, off), at(i, NA, inner), at(i + 1, NA, inner), e1);
      }
    }
    // Dış yüzün normalleri komşu dörtgenlerde ortak (pürüzsüz); gövde eğrisini izler
    const fg = new THREE.BufferGeometry();
    fg.setAttribute('position', new THREE.Float32BufferAttribute(face, 3));
    const smooth = toCreasedNormals(fg, Math.PI / 3);
    if (!pos.length) return smooth;
    const rest = new THREE.BufferGeometry();
    rest.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    rest.computeVertexNormals();
    return mergeGeometries([smooth, rest], false)!;
  }

  /** Yan yüzeyde y yüksekliğindeki x (silah ağızları için). */
  sideX(z: number, y: number): number {
    const [, w, top, bot, wy] = this.at(z);
    const h = y >= wy ? top - wy : wy - bot;
    const e = 2 / (y >= wy ? this.pTop : this.p);
    const sn = Math.min(0.999, Math.abs(y - wy) / h) ** (1 / e);
    return w * Math.sqrt(1 - sn * sn) ** e;
  }

  /** Üst yüzeyde yanal x'teki y. */
  topY(z: number, x: number): number {
    const [, w, top, , wy] = this.at(z);
    const e = 2 / this.pTop;
    const c = Math.min(0.999, Math.abs(x) / w) ** (1 / e);
    return wy + (top - wy) * Math.sqrt(1 - c * c) ** e;
  }

  /** Alt yüzeyde yanal x'teki y. */
  botY(z: number, x: number): number {
    const [, w, , bot, wy] = this.at(z);
    const e = 2 / this.p;
    const c = Math.min(0.999, Math.abs(x) / w) ** (1 / e);
    return wy - (wy - bot) * Math.sqrt(1 - c * c) ** e;
  }
}

/** Kanat çiti: üst yüzde, hücum kenarından veterin üçte birine, ince levha; arkaya doğru yüzeye iner. */
function wingFence(x: number, s: Section): Geo {
  const top = (k: number) => s.t * nacaT(k) + s.t * 0.12 * Math.sin(Math.PI * k);
  const sh = new THREE.Shape();
  sh.moveTo(0, -0.02);
  for (const k of [0, 0.03, 0.08, 0.14, 0.21, 0.28, 0.34]) sh.lineTo(s.c * k, top(k) + 0.07 * (1 - (k / 0.34) ** 3));
  sh.lineTo(s.c * 0.34, -0.02);
  sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: false });
  return g.rotateY(Math.PI / 2).translate(x - 0.006, s.le.y, s.le.z);
}

/** Gövdeye gömülü oval ağız (silah ağzı): boyuna uzun, koyu, yüzeyden hafif kabarık. */
const portAt = (x: number, y: number, z: number, h: number, l: number) =>
  tag(new THREE.SphereGeometry(1, sg(3), sg(2)).scale(0.018, h, l).translate(x, y, z), 'dark');

/**
 * Gövde yanı hava girişi (iki yan): kanaldan dudağa dönüp arkaya kanat köküne inen çıkıntı, içinde koyu kanal. rake:
 * ağız eğimi (üst dudak bu kadar geride; birim yükseklik başına), z0'ın gerisine etki etmez. İç yarısı gövdeye gömülür.
 */
function sideIntake(x: number, secs: JetSec[], duct: JetSec[], rake: number, z0: number): Geo[] {
  const zf = Math.max(...secs.map((q) => q[0]));
  const yc = secs[0][4];
  const shear = (g: Geo) => {
    const p = g.getAttribute('position');
    for (let i = 0; i < p.count; i++) {
      const k = Math.min(1, Math.max(0, (p.getZ(i) - z0) / (zf - z0)));
      p.setZ(i, p.getZ(i) - rake * (p.getY(i) - yc) * k);
    }
    g.computeVertexNormals();
    return g;
  };
  const dh = new JetHull(duct, 2.1, false);
  return [1, -1].flatMap((sd) => [
    shear(new JetHull(secs, 2.1).geo(10)).translate(sd * x, 0, 0),
    tag(shear(dh.geo(10)).translate(sd * x, 0, 0), 'dark'),
    tag(shear(dh.disc(duct[0][0], 1, 10)).translate(sd * x, 0, 0), 'dark'),
  ]);
}

/**
 * Camlı burnun çerçeveleri: yüzeyde boyuna ince çubuklar (zs istasyonları boyunca; yanlarda, üstte, altta) ve enine halkalar.
 */
function glassFrames(g: JetHull, zs: number[], bands: number[]): Geo[] {
  const line = (a: number, sd: number) => zs.slice(1).map((z, i) => {
    const p = g.pt(zs[i], a, 0.006, sd);
    const q = g.pt(z, a, 0.006, sd);
    return tag(rod(new THREE.Vector3(...p), new THREE.Vector3(...q), 0.014, 4), 'dark');
  });
  const band = (z: number) => {
    const q = g.at(z);
    const grow = (zz: number): JetSec => [zz, q[1] + 0.01, q[2] + 0.01, q[3] - 0.01, q[4]];
    return tag(new JetHull([grow(z + 0.02), grow(z - 0.02)], 2.2, false).geo(14), 'dark');
  };
  return [...bands.map(band), ...line(0, 1), ...line(0, -1), ...line(Math.PI / 2, 1), ...line(-Math.PI / 2, 1)];
}

/**
 * Damla kanopi: öndeki köşeli ön cam, sürgülü kapağın kavisli camı, arkasında gövdeye inen metal bitiş. Çerçeveler
 * (ön cam dikmeleri ve kavisi, kapakta verilen z'ler) koyu, cam kesitinin biraz dışında. Pilot ve gösterge paneli
 * cached()'te canopySink'teki kayda göre yerleşir. p: cam kesitinin dolgunluğu; rails: kafesli kapakta boyuna çubukların
 * halka açıları (0 yan, π/2 üst).
 */
function jetCanopy(o: {
  screen: JetSec[]; glass: JetSec[]; aft: JetSec[]; frames: number[]; posts: [V3, V3];
  pilot: { z: number; len: number; h: number; y: number; w: number };
  p?: number; rails?: number[];
  /** Ön camın kesit üssü (varsayılan 3,2: köşeli düz camlar). */
  screenP?: number;
}): Geo[] {
  canopySink.push({ ...o.pilot, bubble: true });
  const p = o.p ?? 2.1;
  const hull = new JetHull(o.glass, p);
  const band = (z: number) => {
    const s = hull.at(z);
    const grow = ([zz, w, t, b, wy]: JetSec): JetSec => [zz, w + 0.012, t + 0.012, b, wy];
    return tag(new JetHull([grow([z + 0.02, s[1], s[2], s[3], s[4]]), grow([z - 0.02, s[1], s[2], s[3], s[4]])], p, false).geo(10), 'dark');
  };
  const z0 = o.glass[0][0];
  const z1 = o.glass[o.glass.length - 1][0];
  const rails = (o.rails ?? []).flatMap((a) => [1, -1].map((s) =>
    tag(rod(new THREE.Vector3(...hull.pt(z0, a, 0.006, s)), new THREE.Vector3(...hull.pt(z1, a, 0.006, s)), 0.012, 4), 'dark')));
  return [
    tag(new JetHull(o.screen, o.screenP ?? 3.2, false).geo(10, [true, false]), 'glass'),
    tag(hull.geo(10), 'glass'),
    new JetHull(o.aft, 2.1).geo(10, [false, true]),
    ...o.frames.map(band),
    ...rails,
    ...[1, -1].map((s) => tag(rod(new THREE.Vector3(s * o.posts[0][0], o.posts[0][1], o.posts[0][2]), new THREE.Vector3(s * o.posts[1][0], o.posts[1][1], o.posts[1][2]), 0.013, 5), 'dark')),
  ];
}

/** Bacağa ya da gövdeye bağlı ince kapak (düzlemi x'e dik): z'de w geniş, alt köşeleri yuvarlak, gövde boyasında. */
function gearDoor(x: number, yTop: number, yBot: number, z: number, w: number, r: number): Geo {
  const sh = new THREE.Shape();
  sh.moveTo(-w / 2, yTop);
  sh.lineTo(w / 2, yTop);
  sh.lineTo(w / 2, yBot + r);
  sh.quadraticCurveTo(w / 2, yBot, w / 2 - r, yBot);
  sh.lineTo(-w / 2 + r, yBot);
  sh.quadraticCurveTo(-w / 2, yBot, -w / 2, yBot + r);
  sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.024, bevelEnabled: false, curveSegments: sg(2) });
  return g.rotateY(Math.PI / 2).translate(x - 0.012, 0, z);
}

interface JetGearOpts {
  /** Ana bacak: x, z, üst ucu (menteşe) y, aks y, tekerlek yarıçapı ve genişliği, tekerleğin bacağa göre içe kayması; out: dışa, fore: öne katlanır. */
  main: { out?: boolean; fore?: boolean; x: number; z: number; top: number; axle: number; rw: number; tw: number; dx: number; door: { dx: number; top: number; bot: number; w: number; r: number } };
  /** Burun bacağı: menteşe (üst uç) y ve z, aks y ve z, tekerlek; öne bakan küçük kapak (varsa). */
  nose: { topY: number; topZ: number; axle: number; z: number; rw: number; tw: number; twin?: number; door?: { top: number; bot: number; w: number } };
  /** Burun takımı yuvasının boyuna iki kapağı: menteşe x'i ve y'si, z aralığı, yükseklik. */
  belly: { x: number; y: number; z0: number; z1: number; h: number };
}

/**
 * Katlanır takım (F-84, F-86): ana bacaklar içe, burun bacağı arkaya toplanır. Bacakta amortisör silindiri, krom
 * piston, makas, yan destek, aks ve lastikli tekerlek; bacakla dönen kapak gövde boyasında. Burun yuvasının iki kapağı
 * kendi eklemlerinde (kapakL, kapakR), takım toplanınca kapanır.
 */
function jetGear(o: JetGearOpts): Geo[] {
  const out: Geo[] = [];
  const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const { main: m, nose: n, belly: b } = o;
  // Bacağın ve desteğin üst ucu gövdeye oturur (sol yanda bulunur, sağa aynalanır); menteşe çizimdeki yerinde
  const low = m.axle + 0.44;
  const mTop1 = seatEnd(v(m.x, m.top, m.z), v(m.x, low, m.z));
  const side = m.out || m.fore;
  const stayFrom = side ? v(m.x, low + 0.1, m.z) : v(m.x, low + 0.1, m.z - 0.02);
  const stay1 = seatEnd(side ? v(m.x - 0.42, m.top + 0.03, m.z + 0.06) : v(m.x, m.top - 0.02, m.z - 0.42), stayFrom);
  for (const s of [1, -1]) {
    const x = s * m.x;
    const mir = (p: THREE.Vector3) => v(s * p.x, p.y, p.z);
    notePoint(mir(mTop1), 'leg');
    notePoint(mir(stay1), 'stay');
    const parts = [
      gearShade(rod(mir(mTop1), v(x, low, m.z), 0.072, 8), 'paint'),
      gearShade(rod(v(x, low + 0.04, m.z), v(x, m.axle + 0.01, m.z), 0.046, 8), 'chrome'),
      // Sızdırmazlık bileziği ve aks mafsalı
      ...(DETAIL ? [gearShade(rod(v(x, low + 0.035, m.z), v(x, low - 0.008, m.z), 0.082, 6), 'paint'), gearShade(rod(v(x, m.axle + 0.11, m.z), v(x, m.axle - 0.03, m.z), 0.058, 6), 'paint')] : []),
      rod(v(x, m.axle, m.z), v(x - s * (m.dx + m.tw * 0.55), m.axle, m.z), 0.04, 6),
      gearShade(rod(v(x, low - 0.02, m.z - 0.05), v(x, low - 0.22, m.z - 0.16), 0.02, 4), 'paint'),
      gearShade(rod(v(x, low - 0.22, m.z - 0.16), v(x, m.axle + 0.05, m.z - 0.05), 0.02, 4), 'paint'),
      // Destek: içe katlanan bacakta arkaya (menteşe ekseni boyunca); içe giden destek toplanınca 0,4 m yukarı dönüp
      // kanadın üstünden çıkıyordu (F-86, 2026-11-22). Dışa ve öne katlananlarda eskisi gibi içe
      gearShade(rod(mir(stayFrom), mir(stay1), 0.028, 5), 'paint'),
      ...wheelParts(m.rw, m.tw, x - s * m.dx, m.axle, m.z),
    ];
    const top0 = v(x, m.top, m.z);
    const door = glueDoor(gearDoor(x + s * m.door.dx, m.door.top, m.door.bot, m.z, m.door.w, m.door.r), mir(mTop1).sub(top0).setY(0), top0, v(x, m.axle, m.z));
    out.push(...joint(s > 0 ? 'takimL' : 'takimR', [x, m.top, m.z], [...parts.map((g) => tag(g, 'dark')), door], false, m.fore ? [s, 0, 0] : [0, 0, m.out ? -1 : 1]));
  }
  // Burun bacağı: üst ucu arkada, tekerlek önde (eğik); menteşe ekseni −x: pozitif açı tekerleği arkaya toplar. Üst ucu
  // gövdeye oturur, makas ve çatal çizimdeki bacak boyunca
  const axle = v(0, n.axle, n.z);
  const top = seatEnd(v(0, n.topY, n.topZ), axle, true);
  const along0 = (k: number) => v(0, n.topY, n.topZ).lerp(axle, k);
  const along = (k: number) => (k < 0.5 ? top.clone().lerp(along0(0.5), k / 0.5) : along0(k));
  notePoint(top, 'nose');
  const crown = along(0.9);
  const fork = n.tw * 0.62;
  const nose = [
    gearShade(rod(top, along(0.52), 0.06, 8), 'paint'),
    gearShade(rod(along(0.48), crown, 0.04, 8), 'chrome'),
    ...(DETAIL ? [gearShade(rod(along(0.5), along(0.535), 0.07, 6), 'paint')] : []),
    gearShade(rod(crown.clone().setX(-0.03), crown.clone().setX(fork), 0.03, 5), 'paint'),
    gearShade(rod(crown.clone().setX(fork), axle.clone().setX(fork), 0.026, 5), 'paint'),
    rod(axle.clone().setX(-fork * 0.4), axle.clone().setX(fork), 0.026, 5),
    gearShade(rod(along(0.5).add(v(0, 0, -0.05)), along(0.68).add(v(0, 0, -0.14)), 0.016, 4), 'paint'),
    gearShade(rod(along(0.68).add(v(0, 0, -0.14)), along(0.88).add(v(0, 0, -0.04)), 0.016, 4), 'paint'),
    ...(n.twin ? [1, -1].flatMap((sd) => wheelParts(n.rw, n.tw, sd * n.twin!, n.axle, n.z)) : wheelParts(n.rw, n.tw, 0, n.axle, n.z)),
  ];
  const noseDoor = n.door
    ? [glueDoor(new THREE.BoxGeometry(n.door.w, n.door.top - n.door.bot, 0.024).translate(0, (n.door.top + n.door.bot) / 2, n.topZ + 0.09), top.clone().sub(along0(0)).setY(0), along0(0), axle)]
    : [];
  out.push(...joint('takimN', [0, n.topY, n.topZ], [...nose.map((g) => tag(g, 'dark')), ...noseDoor], false, [-1, 0, 0]));
  for (const s of [1, -1]) {
    const z = (b.z0 + b.z1) / 2;
    // Açıkken dışa biraz yatık
    const door = gearDoor(s * b.x, b.y, b.y - b.h, z, b.z0 - b.z1, 0.09).translate(-s * b.x, -b.y, 0).rotateZ(s * 0.4).translate(s * b.x, b.y, 0);
    out.push(...joint(s > 0 ? 'kapakL' : 'kapakR', [s * b.x, b.y, z], [door], false, [0, 0, 1]));
  }
  return out;
}

/**
 * Hurricane Mk I takımı (çizimden): dar iz (2,3 m), bacaklar orta kanattan iner ve içe, gövde altına toplanır. Bacağın
 * dışında tekerleğin önünü de örten büyük üçgen kapak, içe ve arkaya iki destek. Kuyruk tekeri sabit, modelin parçası.
 */
function hurricaneGear(): Geo[] {
  const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const AX = -1.81;
  const out: Geo[] = [];
  // Bacak ve destek uçları kanada otursun (sol yanda bulunur, sağa aynalanır)
  const top1 = seatEnd(v(1.29, -0.76, 0.6), v(1.29, -1.36, 0.66));
  const inner = seatEnd(v(0.9, -0.84, 0.62), v(1.29, -1.22, 0.64));
  const rear = seatEnd(v(1.29, -0.88, -0.02), v(1.29, -1.28, 0.66));
  for (const s of [1, -1]) {
    const x = s * 1.29;
    const mir = (p: THREE.Vector3) => v(s * p.x, p.y, p.z);
    notePoint(mir(top1), 'leg');
    notePoint(mir(inner), 'stay');
    notePoint(mir(rear), 'stay');
    const parts = [
      ...oleo(mir(top1), v(x, AX, 0.75), 0.058, pistonLen(1.06)),
      rod(v(x, AX, 0.75), v(s * 1.03, AX, 0.75), 0.034, 6),
      gearShade(rod(v(x, -1.22, 0.64), mir(inner), 0.024, 5), 'paint'),
      gearShade(rod(v(x, -1.28, 0.66), mir(rear), 0.024, 5), 'paint'),
      ...wheelParts(0.335, 0.22, s * 1.14, AX, 0.75),
    ];
    const door = legFairing(s * 1.37, [[0.69, -0.86], [0.5, -0.86], [0.44, -1.55], [0.42, -1.83], [1.28, -1.91]]);
    out.push(...joint(s > 0 ? 'takimL' : 'takimR', [x, -0.76, 0.6], [...parts.map((g) => tag(g, 'dark')), door], false, [0, 0, 1]));
  }
  return out;
}

/** F-86F takımı: dar iz (2,25 m), kısa ana bacak, tekerlek bacağın içinde, burun tekerleği hava girişinin altında. */
function sabreGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 1.33, z: -0.12, top: -0.55, axle: -gh + 0.34, rw: 0.34, tw: 0.17, dx: 0.2, door: { dx: 0.09, top: -0.62, bot: -1.2, w: 0.25, r: 0.07 } },
    nose: { topY: -0.6, topZ: 4.32, axle: -gh + 0.24, z: 4.65, rw: 0.24, tw: 0.15, door: { top: -0.72, bot: -1.08, w: 0.36 } },
    belly: { x: 0.24, y: -0.74, z0: 4.2, z1: 3.2, h: 0.2 },
  });
}

/** F-84G takımı: geniş iz (5,4 m), bacak kanattan iner ve tekerleği örten büyük kapak, eğik uzun burun bacağı. */
function thunderjetGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 2.78, z: -0.54, top: -0.22, axle: -gh + 0.36, rw: 0.36, tw: 0.2, dx: 0.06, door: { dx: 0.13, top: -0.24, bot: -1.16, w: 0.78, r: 0.28 } },
    nose: { topY: -0.38, topZ: 4.5, axle: -gh + 0.25, z: 4.98, rw: 0.25, tw: 0.14 },
    belly: { x: 0.3, y: -0.6, z0: 4.25, z1: 2.85, h: 0.24 },
  });
}

/** F-80C takımı: 2,65 m iz, geniş kapaklı ana bacak, burun tekerleği kokpitin önünde. */
function shootingStarGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 1.33, z: -0.21, top: -0.35, axle: -gh + 0.345, rw: 0.345, tw: 0.18, dx: 0.08, door: { dx: 0.12, top: -0.42, bot: -1.0, w: 0.66, r: 0.16 } },
    nose: { topY: -0.46, topZ: 3.25, axle: -gh + 0.28, z: 3.37, rw: 0.28, tw: 0.15 },
    belly: { x: 0.24, y: -0.58, z0: 3.3, z1: 2.35, h: 0.2 },
  });
}

/** Me 262 takımı: yüksek duruş, 2,5 m iz, büyük ana tekerlekler gövdeye toplanır, uzun burun bacağı arkaya. */
function schwalbeGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 1.6, z: -0.08, top: -0.4, axle: -gh + 0.42, rw: 0.42, tw: 0.2, dx: 0.33, door: { dx: 0.09, top: -0.47, bot: -1.3, w: 0.3, r: 0.08 } },
    nose: { topY: -0.36, topZ: 3.7, axle: -gh + 0.33, z: 3.87, rw: 0.33, tw: 0.16 },
    belly: { x: 0.26, y: -0.5, z0: 3.2, z1: 2.2, h: 0.26 },
  });
}

/** Kikka takımı: ana bacaklar Sıfır'ınki (3,1 m iz, naselin içinde, içe toplanır), burun tekeri küçük ve burnun hemen altında. */
function kikkaGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 1.54, z: 0.03, top: -0.43, axle: -gh + 0.3, rw: 0.3, tw: 0.15, dx: 0.02, door: { dx: 0.09, top: -0.45, bot: -1.02, w: 0.34, r: 0.08 } },
    nose: { topY: -0.36, topZ: 3.5, axle: -gh + 0.2, z: 3.67, rw: 0.2, tw: 0.1 },
    belly: { x: 0.17, y: -0.4, z0: 3.62, z1: 2.45, h: 0.15 },
  });
}

/** Meteor takımı: iç kanattan iner (3,1 m iz), burun bacağı arkaya toplanır. */
/** Meteor takımı; nz: burun bacağının öne kayması (F.8'in uzun burnu). */
function meteorGear(gh: number, nz = 0): Geo[] {
  return jetGear({
    main: { x: 1.57, z: 0, top: -0.4, axle: -gh + 0.39, rw: 0.39, tw: 0.2, dx: 0.04, door: { dx: 0.11, top: -0.46, bot: -1.14, w: 0.52, r: 0.12 } },
    nose: { topY: -0.5, topZ: 3.75 + nz, axle: -gh + 0.31, z: 3.97 + nz, rw: 0.31, tw: 0.15 },
    belly: { x: 0.26, y: -0.58, z0: 3.7 + nz, z1: 2.6 + nz, h: 0.26 },
  });
}

/** Vampire takımı: kısa, ana bacaklar kirişlerin hemen dışında ve dışa, kanadın içine katlanır; burun tekerleği çok önde. */
function vampireGear(gh: number): Geo[] {
  return jetGear({
    main: { out: true, x: 1.72, z: -0.06, top: -0.02, axle: -gh + 0.335, rw: 0.335, tw: 0.15, dx: 0.04, door: { dx: 0.1, top: -0.05, bot: -0.7, w: 0.4, r: 0.1 } },
    nose: { topY: -0.42, topZ: 3.05, axle: -gh + 0.216, z: 3.38, rw: 0.216, tw: 0.12 },
    belly: { x: 0.24, y: -0.52, z0: 2.9, z1: 2.0, h: 0.22 },
  });
}

/** He 162 takımı: kısa, dar iz (1,5 m), ana bacaklar gövdeye yakın; burun tekerleği kokpitin önünde, büyük kapaklı. */
function salamanderGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 0.6, z: 0.15, top: -0.18, axle: -gh + 0.32, rw: 0.32, tw: 0.13, dx: -0.16, door: { dx: 0.26, top: -0.3, bot: -0.62, w: 0.45, r: 0.14 } },
    nose: { topY: -0.33, topZ: 3.25, axle: -gh + 0.235, z: 3.65, rw: 0.235, tw: 0.12 },
    belly: { x: 0.22, y: -0.34, z0: 3.2, z1: 2.25, h: 0.22 },
  });
}

/**
 * Ar 234 B takımı: gövdeye toplanan çok dar izli ana bacaklar (1,4 m), büyük alçak basınçlı lastikler (935 × 345 mm);
 * camlı burnun arkasında uzun burun bacağı, 630 mm tekerlek.
 */
function blitzGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 0.71, z: -0.45, top: -0.33, axle: -gh + 0.46, rw: 0.46, tw: 0.3, dx: -0.03, door: { dx: 0.2, top: -0.4, bot: -1.0, w: 0.5, r: 0.12 } },
    nose: { topY: -0.6, topZ: 3.9, axle: -gh + 0.315, z: 3.74, rw: 0.315, tw: 0.2 },
    belly: { x: 0.2, y: -0.73, z0: 3.95, z1: 3.0, h: 0.2 },
  });
}

/** Canberra takımı: ana bacaklar naselin içinde ve dışa toplanır, büyük lastikler; burunda çift tekerlek. */
function canberraGear(gh: number): Geo[] {
  return jetGear({
    main: { out: true, x: 2.5, z: -1.0, top: -0.25, axle: -gh + 0.45, rw: 0.45, tw: 0.22, dx: 0.05, door: { dx: 0.14, top: -0.35, bot: -1.0, w: 0.7, r: 0.15 } },
    nose: { topY: -0.88, topZ: 3.9, axle: -gh + 0.3, z: 4.0, rw: 0.3, tw: 0.13, twin: 0.14 },
    belly: { x: 0.26, y: -0.92, z0: 3.85, z1: 2.9, h: 0.24 },
  });
}

/** Il-28 takımı: yüksek duruş; ana bacaklar nasel altından iner ve öne toplanır, büyük lastikler; uzun tek burun bacağı. */
function beagleGear(gh: number): Geo[] {
  return jetGear({
    main: { fore: true, x: 3.21, z: -0.22, top: -1.05, axle: -gh + 0.62, rw: 0.62, tw: 0.26, dx: -0.3, door: { dx: -0.16, top: -1.2, bot: -1.72, w: 0.6, r: 0.12 } },
    nose: { topY: -0.76, topZ: 6.7, axle: -gh + 0.37, z: 6.82, rw: 0.37, tw: 0.18, door: { top: -0.85, bot: -1.5, w: 0.45 } },
    belly: { x: 0.3, y: -0.76, z0: 6.6, z1: 5.4, h: 0.3 },
  });
}

/**
 * Ar 234 C takımı: B serisinin dar izli ana bacakları (1,4 m) gövdeye toplanır, ağırlaşan uçak için daha büyük ana
 * lastikler; 630 × 220 mm burun tekerleği (airpages).
 */
function blitzCGear(gh: number): Geo[] {
  return jetGear({
    main: { x: 0.71, z: -0.5, top: -0.33, axle: -gh + 0.4, rw: 0.4, tw: 0.2, dx: -0.03, door: { dx: 0.12, top: -0.4, bot: -0.98, w: 0.47, r: 0.12 } },
    nose: { topY: -0.58, topZ: 3.85, axle: -gh + 0.315, z: 4.0, rw: 0.315, tw: 0.22 },
    belly: { x: 0.2, y: -0.62, z0: 3.8, z1: 2.75, h: 0.2 },
  });
}

/** B-57B takımı: ana bacaklar naselin içinden iner ve dışa toplanır, büyük lastikler; burunda çift tekerlek. */
function martinGear(gh: number): Geo[] {
  return jetGear({
    main: { out: true, x: 2.45, z: -0.95, top: -0.25, axle: -gh + 0.47, rw: 0.47, tw: 0.24, dx: 0.05, door: { dx: 0.15, top: -0.33, bot: -1.02, w: 0.74, r: 0.16 } },
    nose: { topY: -0.86, topZ: 4.15, axle: -gh + 0.3, z: 4.27, rw: 0.3, tw: 0.13, twin: 0.15 },
    belly: { x: 0.27, y: -0.9, z0: 4.4, z1: 3.3, h: 0.25 },
  });
}

/**
 * Tu-14 takımı (çizimden): ana bacaklar nasel altındaki bölmeden iner ve öne toplanır, tek büyük tekerlek (1150 mm);
 * burun gondolundan inen tek tekerlekli burun bacağı arkaya toplanır.
 */
function tu14Gear(gh: number): Geo[] {
  return jetGear({
    main: { fore: true, x: 3.05, z: 0.59, top: -1.05, axle: -gh + 0.59, rw: 0.59, tw: 0.34, dx: -0.28, door: { dx: -0.12, top: -1.12, bot: -1.62, w: 0.9, r: 0.15 } },
    nose: { topY: -0.92, topZ: 7.77, axle: -gh + 0.385, z: 7.89, rw: 0.385, tw: 0.2, door: { top: -0.96, bot: -1.5, w: 0.4 } },
    belly: { x: 0.26, y: -0.92, z0: 8.0, z1: 6.6, h: 0.3 },
  });
}

/**
 * Kanopi: gövde üstünde yarı gömülü damla. Çerçeve: ön cam kenarında ince koyu bant; kabarcık olmayan (çerçeveli)
 * kanopide ortada ve arkada da birer bant.
 */
function canopy(z: number, len: number, h: number, y: number, w = 0.42, bubble = false): Geo {
  canopySink.push({ z, len, h, y, w, bubble });
  const raw: [number, number][] = bubble
    ? [[z + len * 0.5, 0], [z + len * 0.35, h * 0.75], [z, h], [z - len * 0.25, h * 0.95], [z - len * 0.5, 0]]
    : [[z + len * 0.5, 0], [z + len * 0.3, h * 0.7], [z, h], [z - len * 0.35, h * 0.7], [z - len * 0.5, 0]];
  // Kabarcık kanopi yüksek ayrıntıda kavisli; çerçeveli kanopi köşeli kalır (düz cam paneller)
  const prof = DETAIL && bubble ? chaikin(raw, 2) : raw;
  const sx = w / h;
  const radiusAt = (zz: number): number => {
    for (let i = 0; i < prof.length - 1; i++) {
      const [z0, r0] = prof[i];
      const [z1, r1] = prof[i + 1];
      if (zz <= z0 && zz >= z1) return r0 + ((zz - z0) / (z1 - z0 || 1)) * (r1 - r0);
    }
    return 0;
  };
  const band = (zz: number) => {
    const r = radiusAt(zz) * 1.05 + 0.012;
    frameSink.push(tag(body([[zz + 0.035, r], [zz - 0.035, r]], 7, { y, sx }), 'dark'));
  };
  band(z + len * (bubble ? 0.33 : 0.3));
  if (!bubble) {
    band(z - len * 0.04);
    band(z - len * 0.3);
  }
  return tag(body(prof, 7, { y, sx }), 'glass');
}





/** Küçük bomba (kanat altı / gövde altı). */
const bombAt = (x: number, y: number, z: number, scale = 1) =>
  body([[0.9 * scale, 0], [0.65 * scale, 0.18 * scale], [-0.5 * scale, 0.18 * scale], [-0.85 * scale, 0.05]], 6, { x, y, z, smooth: true });
/** Roket rayı + roket. */
/** Atılabilir yakıt tankı. */
const tankAt = (y: number, z: number, x = 0, s = 1) => body([[1.5 * s, 0], [1.1 * s, 0.3 * s], [-1.0 * s, 0.3 * s], [-1.7 * s, 0]], 6, { x, y, z, smooth: true });

interface PropDef { z: number; r: number; blades: number; x?: number; y?: number }

interface ModelDef {
  solids: Geo[];
  props: PropDef[];
  /** Gövde yanı armasının z'si (yoksa arka gövdede, bel penceresi gibi parçalarla çakışıyorsa verilir). */
  markZ?: number;
  /** Arma gövdede değil de yandaki kirişteyse kirişin o z'deki yüksekliği. */
  markY?: number;
  /** Gövde armasının yarıçapı (m; yoksa gövde yüksekliğinden). */
  markR?: number;
  /** Kuyruk armasının yüksekliği (yoksa dikey kuyruğun ortası; yatay kuyruk ortada olunca altına iner). */
  finMarkY?: number;
  /** Gövde yanında arma yok (ülkesinin o dönemdeki kuralı; yalnız kanatta ve kuyrukta). */
  noFuselageMark?: boolean;
  bombs?: Geo[];
  rockets?: Geo[];
  tank?: Geo[];
  /** Dış ışıklar (model ekseninde): seyir lambaları ve iniş farı (yalnız ışıkları tanımlı uçaklarda). */
  lights?: { p: V3; kind: 'red' | 'green' | 'white' | 'landing' }[];
  /** Egzozlar modelde çizildi: yalnız is izleri [x, y, z, uzunluk]. */
  soot?: [number, number, number, number][];
  /** Anten direği modelde çizildi. */
  ownMast?: boolean;
  /** Pitot borusu modelde çizildi (yoksa kanat altına kendiliğinden eklenir). */
  ownPitot?: boolean;
  /** Kanat silahları gömülü: namlu çıkmaz (ağızlar modelde). */
  flushGuns?: boolean;
  /**
   * Motor çıkışları (model ekseninde, motor sırasıyla): yoğuşma izi, hasarlı motorun dumanı ve alevi buradan çıkar.
   * Yoksa uçağın boyutundan tahmin edilir (iki motorlu jette kanat açıklığının %20'si).
   */
  emitters?: V3[];
}



function defineModel(key: string): ModelDef {
  switch (key) {
    // ================================================================ İngiliz avcıları
    case 'hurricane':
    case 'seahurricane':
    case 'hurricane4': {
      // Hurricane Mk I, ölçüler üç görünüş çiziminden (114 piksel/m; y = 0 pervane ekseni, z = 0 kanat çeyrek veteri
      // yakını). Derin, kambur gövde: kokpitin gerisinde sırt yükselip kuyruğa iner. Kafesli sürgülü kapak. Kalın kök
      // kanat, gövdeye geniş kavisli köklerle bağlanır, orta kısmı düz, dış kısmı 3,5° yukarı. Karında büyük radyatör.
      // Her kanatta dört gömülü makineli tüfek. Flaplar ayrık, ana takım içe toplanır, kuyruk tekeri sabit. Arka gövde kumaş.
      // Sea Hurricane Mk IC (SEA): Mk I gövdesi ve Merlin III, dört 20 mm Hispano'lu kanat (namlular hücum kenarından taşar),
      // karında A biçimli iniş kancası. Mk IV (MK4): Merlin XX için 0,1 m uzun burun, zırhlı ve daha derin radyatör, evrensel
      // kanatta iki 7,7 mm (40 mm toplar, roket ve bomba askıda).
      const SEA = key === 'seahurricane';
      const MK4 = key === 'hurricane4';
      const NZ = MK4 ? 0.1 : 0;
      const H = new JetHull(([
        [2.51, 0.33, 0.3, -0.3, 0], [2.32, 0.38, 0.35, -0.45, -0.04], [1.96, 0.42, 0.42, -0.65, -0.1], [1.61, 0.46, 0.44, -0.75, -0.15],
        [1.26, 0.5, 0.46, -0.82, -0.18], [0.91, 0.53, 0.48, -0.84, -0.2], [0.56, 0.535, 0.5, -0.86, -0.2], [0.17, 0.535, 0.52, -0.88, -0.2],
        [-0.14, 0.535, 0.5, -0.89, -0.2], [-1.1, 0.535, 0.5, -0.89, -0.2], [-1.32, 0.535, 0.72, -0.89, -0.2], [-1.54, 0.53, 0.75, -0.88, -0.2],
        [-1.89, 0.52, 0.69, -0.86, -0.18], [-2.25, 0.5, 0.6, -0.84, -0.18], [-2.6, 0.48, 0.53, -0.82, -0.17], [-2.95, 0.45, 0.46, -0.8, -0.17],
        [-3.3, 0.42, 0.39, -0.77, -0.17], [-3.65, 0.37, 0.32, -0.74, -0.18], [-4.0, 0.33, 0.26, -0.7, -0.19], [-4.35, 0.29, 0.22, -0.67, -0.2],
        [-4.7, 0.25, 0.2, -0.64, -0.21], [-5.05, 0.2, 0.2, -0.6, -0.2], [-5.4, 0.13, 0.18, -0.55, -0.19], [-5.77, 0.05, 0.14, -0.5, -0.18],
      ] as JetSec[]).map(([z, w, t, b, wy]) => [z > 1.0 ? z + NZ : z, w, t, b, wy] as JetSec), 2.35, true, 2.1);
      const W: WingOpts = { x0: 1.45, z: 1.02, root: 2.406, y: -0.6, tipX: 5.57, tip: 1.2, sweep: 0.395, dihedral: 3.5, t: 0.5, tTaper: 0.7 };
      const T: WingOpts = { x0: 0.1, z: -4.75, root: 1.25, y: 0.08, tipX: 1.27, tip: 0.94, sweep: 0.24, dihedral: 0, t: 0.13 };
      const up = new THREE.Vector3(0, 1, 0);
      // Kök: gövde kenarından orta kanadın sonuna, hücum ve firar kenarı kavisle gövdeye iner [x, hücum z, firar z]
      const ROOT: [number, number, number][] = [[0.45, 1.34, -2.3], [0.53, 1.22, -2.11], [0.62, 1.1, -1.85], [0.75, 1.03, -1.63], [1.0, 1.02, -1.47], [1.18, 1.02, -1.41], [1.45, 1.02, -1.386]];
      const rootSec = (x: number, le: number, te: number, s: number): Section => ({ le: new THREE.Vector3(s * x, W.y, le), c: le - te, t: W.t });
      const TIP: [number, number, number][] = [[0.13, 0.06, 1.08], [0.26, 0.15, 0.92], [0.35, 0.25, 0.73], [0.44, 0.37, 0.5], [0.49, 0.47, 0.25], [0.52, 0.58, 0.07]];
      const tipF = (x: number) => (x - W.x0) / (W.tipX - W.x0);
      const yTip = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      // Kanat hücum kenarı boyunca nokta (silah ağzı, iniş farı)
      const lePt = (x: number, s: number) => taperSec(W, tipF(x), s).le;
      const stack = (sd: number, z0: number, z1: number) => tag(body([[z0, 0.001], [z0 - 0.04, 0.05], [z1 + 0.03, 0.058], [z1, 0.04]], 6, { x: sd * (H.sideX((z0 + z1) / 2, 0.08) + 0.012), y: 0.08, sx: 1.1, sy: 0.9, smooth: true }), 'dark');
      // Mk IV: zırhlı radyatör 6 cm daha derin
      const deep = (r: JetSec[]) => r.map(([z, w, t, b, wy]) => [z, w, t, b - (MK4 ? 0.06 : 0), wy - (MK4 ? 0.03 : 0)] as JetSec);
      const rad = new JetHull(deep([
        [-0.1, 0.42, -0.78, -1.14, -0.95], [-0.17, 0.46, -0.78, -1.2, -0.97], [-0.6, 0.46, -0.78, -1.28, -0.98], [-1.0, 0.44, -0.78, -1.24, -0.96], [-1.28, 0.4, -0.78, -1.15, -0.92], [-1.42, 0.28, -0.78, -0.92, -0.85],
      ]), 3);
      const radDuct = new JetHull(deep([[-0.1, 0.39, -0.83, -1.1, -0.96], [-0.45, 0.37, -0.85, -1.05, -0.96]]), 2.2, false);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(body([[3.105, 0], [3.02, 0.1], [2.85, 0.2], [2.66, 0.265], [2.5, 0.305]], 10, { smooth: true }).translate(0, 0, NZ), 'dark'),
          // Üç blok egzoz
          ...[1, -1].flatMap((sd) => [stack(sd, 2.23 + NZ, 1.89 + NZ), stack(sd, 1.88 + NZ, 1.57 + NZ), stack(sd, 1.55 + NZ, 1.25 + NZ)]),
          // Kokpit: gövde üstü koyu tekne; kafesli kapak
          tag(H.patch(1, -0.08, -1.12, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[0.17, 0.2, 0.53, 0.3, 0.4], [-0.12, 0.31, 0.78, 0.3, 0.5]],
            glass: [[-0.12, 0.31, 0.78, 0.3, 0.5], [-0.3, 0.33, 0.79, 0.3, 0.5], [-0.8, 0.33, 0.79, 0.3, 0.5], [-1.2, 0.32, 0.77, 0.3, 0.5]],
            aft: [[-1.15, 0.31, 0.77, 0.3, 0.5], [-1.34, 0.3, 0.76, 0.3, 0.5], [-1.6, 0.27, 0.72, 0.3, 0.5]],
            frames: [-0.13, -0.5, -0.82, -1.14],
            posts: [[0.18, 0.46, 0.17], [0.28, 0.75, -0.12]],
            pilot: { z: -0.55, len: 1.4, h: 0.36, y: 0.46, w: 0.3 },
            p: 3,
            rails: [0.4, 1.32],
          }),
          // Anten direği, kuyruktaki kısa direk ve aradaki tel
          tag(rod(new THREE.Vector3(0, 0.6, -2.12), new THREE.Vector3(0, 1.45, -2.12), 0.02, 5), 'dark'),
          tag(rod(new THREE.Vector3(0, 1.28, -5.74), new THREE.Vector3(0, 1.47, -5.74), 0.012, 4), 'dark'),
          tag(rod(new THREE.Vector3(0, 1.45, -2.12), new THREE.Vector3(0, 1.47, -5.74), 0.005, 3), 'dark'),
          // Kök ve orta kanat, dışında kanatçıklı kanat, çizimden yuvarlak uç
          ...[1, -1].flatMap((s) => [
            airfoilPart(ROOT.map(([x, le, te]) => rootSec(x, le, te, s)), up, 0, 1),
            wingTip(taperSec(W, 1, s), s, TIP),
            // Ayrık flap: orta kanat ve dış kanatta ayrı parça
            ...splitFlap([rootSec(0.56, 1.02, -1.386, s), rootSec(1.45, 1.02, -1.386, s)], 'flapD', 0.76, s),
            ...splitFlap([taperSec(W, 0, s), taperSec(W, tipF(3.24), s)], 'flap', 0.76, s),
            // Dört gömülü makineli tüfek ağzı (Mk IV evrensel kanadında dıştaki bir tane; Sea Hurricane IC'de yok)
            ...(SEA ? [] : MK4 ? [2.47] : [1.96, 2.13, 2.3, 2.47]).map((x) => {
              const q = lePt(x, s);
              return tag(new THREE.SphereGeometry(1, sg(4), sg(3)).scale(0.022, 0.022, 0.04).translate(q.x, q.y + 0.012, q.z - 0.004), 'dark');
            }),
            // Sea Hurricane IC: kanat başına iki 20 mm Hispano; hücum kenarında boyalı kısa kaplama, önünde koyu namlu
            ...(SEA ? [2.06, 2.62].flatMap((x) => {
              const q = lePt(x, s);
              const yb = q.y - 0.025;
              return [
                rod(new THREE.Vector3(q.x, yb, q.z - 0.12), new THREE.Vector3(q.x, yb, q.z + 0.17), 0.046, 8),
                tag(rod(new THREE.Vector3(q.x, yb, q.z + 0.12), new THREE.Vector3(q.x, yb, q.z + 0.7), 0.021, 6), 'dark'),
                tag(new THREE.CylinderGeometry(0.027, 0.027, 0.05, 6).rotateX(Math.PI / 2).translate(q.x, yb, q.z + 0.7), 'dark'),
              ];
            }) : []),
            // İniş farı camı
            (() => {
              const q = lePt(3.0, s);
              return tag(new THREE.BoxGeometry(0.24, 0.075, 0.05).translate(q.x, q.y + 0.012, q.z - 0.022), 'dark');
            })(),
          ]),
          ...controlWing(W, 0.8, [[0, tipF(3.24), null], [tipF(3.24), 1, 'aileron']]),
          // Karın radyatörü: geniş ağız, içi koyu, ayırıcılar ve üstte yağ soğutucusu
          underPaint(rad.geo(14)),
          tag(radDuct.geo(12), 'dark'),
          radFace(radDuct.disc(-0.45, 1, 12), 0, 0.07),
          ...mirror(1, (s) => underPaint(new THREE.BoxGeometry(0.014, 0.25, 0.12).translate(s * 0.23, -0.97, -0.13))),
          underPaint(new THREE.BoxGeometry(0.34, 0.1, 0.22).translate(0, -0.86, -0.16)),
          // Karbüratör girişi
          underPaint(new THREE.BoxGeometry(0.2, 0.09, 0.26).translate(0, -0.9, 0.92)),
          tag(new THREE.BoxGeometry(0.15, 0.05, 0.02).translate(0, -0.9, 1.05), 'dark'),
          // Kuyruk: yatay kuyruk ve dümenler, sabit kuyruk tekeri ve önündeki kaporta
          ...controlWing(T, 0.65, [[0, 0.96, 'elevator'], [0.96, 1, null]], 6),
          ...hingedFin(H, 
            [[-0.04, -4.75], [0.19, -4.54], [0.32, -4.63], [0.77, -4.88], [1.08, -5.18], [1.22, -5.46], [1.31, -5.67]],
            [[-0.59, -5.77], [-0.46, -6.25], [-0.3, -6.39], [-0.04, -6.44], [0.19, -6.43], [0.77, -6.35], [1.08, -6.19], [1.22, -6.02], [1.31, -5.84]],
            -5.73, 0.12, 0.05,
          ),
          underPaint(new JetHull([[-3.74, 0.015, -0.71, -0.75, -0.73], [-4.6, 0.07, -0.64, -0.8, -0.72], [-4.92, 0.06, -0.6, -0.82, -0.7], [-5.0, 0.02, -0.6, -0.76, -0.68]], 2.2, false).geo(8)),
          tag(rod(new THREE.Vector3(0, -0.62, -4.86), new THREE.Vector3(0, -0.88, -5.03), 0.026, 5), 'dark'),
          ...wheelParts(0.14, 0.085, 0, -0.88, -5.03).map((g) => tag(g, 'dark')),
          ...gearMark(new THREE.Vector3(0, -0.62, -4.86), 'tail'),
          // Sea Hurricane: karına yatık A biçimli iniş kancası, ucunda kanca
          ...(SEA ? [
            ...[1, -1].map((sd) => tag(rod(new THREE.Vector3(sd * 0.13, -0.835, -2.98), new THREE.Vector3(sd * 0.03, -0.715, -4.3), 0.018, 5), 'dark')),
            tag(new THREE.BoxGeometry(0.07, 0.08, 0.16).translate(0, -0.735, -4.38), 'dark'),
            // Katapult makaraları: gövde yanında, kanat kökünün altında
            ...[1, -1].map((sd) => tag(new THREE.CylinderGeometry(0.035, 0.035, 0.07, 6).rotateZ(Math.PI / 2).translate(sd * 0.47, -0.74, -1.62), 'dark')),
          ] : []),
        ],
        props: [{ z: 2.68 + NZ, r: 1.72, blades: 3 }],
        markZ: -2.75,
        markR: 0.47,
        tank: mirror(2.2, (x) => tankAt(-1.0, 0.3, x, 0.72)),
        soot: [[0.47, 0.08, 1.65 + NZ, 2.8 + NZ]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [W.tipX + 0.5, yTip, 0.1], kind: 'red' },
          { p: [-W.tipX - 0.5, yTip, 0.1], kind: 'green' },
          { p: [0, 0.4, -6.46], kind: 'white' },
          { p: [3.0, -0.51, 0.85], kind: 'landing' },
        ],
      };
    }
    case 'spitfire':
    case 'spitfire5':
    case 'spitfire9':
    case 'spitfire14': {
      // Spitfire, Mk Vb üç görünüş çiziminden (eliptik kanat 174,5 piksel/m; gövde boyu gerçek 9,12 m'ye 182 piksel/m).
      // Sivri burun, dar gövde, kabarık kapak. Kanat 6° yukarı, ince ve eliptik; alt yüzde düzensiz soğutucular: Mk I ve
      // V'te sağda dikdörtgen radyatör, solda yuvarlak yağ soğutucu; Mk IX'da iki yanda dikdörtgen. Takım dışa toplanır,
      // kuyruk tekeri sabit. Mk IX'un burnu 35 cm uzun, pervanesi dört palalı.
      // Mk XIV (ölçekli çizimi yok; Vb çiziminden belgelenen farklarla): Griffon 65 burnu 74 cm uzun (boy 9,96 m), beş palalı
      // Rotol pervane ve uzun sivri göbek, yanlarda altışar egzoz, silindir sıralarının üstünde sığ kabarcıklar, göbeğin hemen
      // ardından kanada dek uzanan karbüratör girişi, iki yanda daha büyük radyatör, büyütülmüş sivri dikey kuyruk ve geniş
      // dümen, toplanan kuyruk tekeri; C kanadı: kanat başına bir 20 mm, iki .303 ve üstte top kabarcığı.
      const n9 = key === 'spitfire9';
      const n14 = key === 'spitfire14';
      const v5 = key === 'spitfire5';
      const Z = (px: number) => (673 - px) / 182;
      const NZ = n9 ? 0.35 : n14 ? 0.74 : 0;
      const nz = (z: number) => z + NZ;
      const H = new JetHull(([
        [240, 0.31, 0.32, -0.32, 0, 1], [272, 0.33, 0.325, -0.62, -0.12, 1], [331, 0.39, 0.33, -0.785, -0.18, 1], [412, 0.43, 0.345, -0.87, -0.25, 1],
        [493, 0.46, 0.355, -0.89, -0.27, 0.5], [576, 0.47, 0.37, -0.92, -0.28, 0], [718, 0.47, 0.4, -0.95, -0.3, 0], [855, 0.46, 0.43, -0.93, -0.28, 0],
        [900, 0.455, 0.45, -0.915, -0.27, 0], [917, 0.45, 0.57, -0.905, -0.26, 0], [985, 0.43, 0.56, -0.88, -0.25, 0], [1103, 0.38, 0.52, -0.82, -0.24, 0],
        [1206, 0.335, 0.487, -0.75, -0.2, 0], [1346, 0.26, 0.42, -0.665, -0.17, 0], [1471, 0.19, 0.35, -0.57, -0.13, 0], [1596, 0.09, 0.25, -0.46, -0.12, 0], [1690, 0.03, 0.13, -0.38, -0.12, 0],
      ] as number[][]).map(([px, w, t, b, wy, k]) => [Z(px) + NZ * k, w, t, b, wy] as JetSec), 2.35, true, 2.1);
      // Kanat: [x, hücum kenarı (piksel), firar kenarı (piksel), kalınlık]
      const yAt = (x: number) => -0.7 + (x - 0.47) * tanD(6);
      const WR: WingRow[] = ([
        [0.47, 468, 1000, 0.38], [0.6, 468, 944, 0.34], [0.8, 468, 919, 0.33], [1.5, 470, 916, 0.31], [2.3, 478, 903, 0.27], [3.0, 488, 885, 0.235],
        [3.7, 503, 860, 0.19], [4.3, 522, 828, 0.15], [4.8, 549, 787, 0.11], [5.2, 581, 743, 0.08], [5.45, 606, 691, 0.05], [5.615, 632, 654, 0.015],
      ] as number[][]).map(([x, le, te, t]) => [x, yAt(x), Z(le), (te - le) / 174.5, t]);
      const TR: WingRow[] = ([[0.06, 1529, 1750], [0.26, 1529, 1750], [0.6, 1537, 1750], [1.02, 1556, 1743], [1.36, 1596, 1728], [1.53, 1625, 1699], [1.61, 1655, 1668]] as number[][])
        .map(([x, le, te]) => [x, 0.14, Z(le), (te - le) / 182, 0.11 * (1 - 0.5 * (x / 1.61) ** 2)]);
      const lePt = (x: number, s: number) => { const r = rowAt(WR, x); return new THREE.Vector3(s * x, r[1], r[2]); };
      const stack = (sd: number, z0: number, z1: number) => tag(body([[z0, 0.001], [z0 - 0.04, 0.05], [z1 + 0.03, 0.058], [z1, 0.04]], 6, { x: sd * (H.sideX((z0 + z1) / 2, 0.07) + 0.012), y: 0.07, sx: 1.1, sy: 0.9, smooth: true }), 'dark');
      const radiator = (x: number, deep: number, len: number, w: number) => {
        const r = rowAt(WR, Math.abs(x));
        const zf = r[2] - r[3] * 0.32;
        const top = r[1] - 0.1;
        const shell = new JetHull([[zf, w * 0.9, top, top - deep * 0.72, top - deep * 0.4], [zf - 0.1, w, top, top - deep * 0.92, top - deep * 0.45], [zf - len * 0.55, w, top, top - deep, top - deep * 0.45], [zf - len, w * 0.7, top, top - deep * 0.25, top - deep * 0.1]], 3.2, false);
        const duct = new JetHull([[zf, w * 0.8, top - 0.03, top - deep * 0.66, top - deep * 0.36], [zf - 0.3, w * 0.75, top - 0.03, top - deep * 0.6, top - deep * 0.36]], 2.6, false);
        return [underPaint(shell.geo(10).translate(x, 0, 0)), tag(duct.geo(8).translate(x, 0, 0), 'dark'), radFace(duct.disc(zf - 0.3, 1, 8).translate(x, 0, 0), 0, 0.08)];
      };
      const round = (x: number) => {
        const r = rowAt(WR, Math.abs(x));
        const zf = r[2] - r[3] * 0.28;
        return [underPaint(body([[zf - 0.85, 0.05], [zf - 0.55, 0.17], [zf - 0.1, 0.17], [zf, 0.12]], 10, { x, y: r[1] - 0.2, smooth: true })), tag(body([[zf + 0.005, 0.001], [zf + 0.002, 0.1]], 10, { x, y: r[1] - 0.2 }), 'dark')];
      };
      const ports = n14 ? [2.6, 2.85] : n9 ? [2.5] : v5 ? [2.65, 2.85, 3.05, 3.25] : [2.15, 2.45, 2.75, 3.0];
      // Mk XIV'ün uzun karbüratör girişi (mutlak z; ağzı göbeğin 27 cm gerisinde, kuyruğu kanat kökünde gövdeye karışır)
      const griffonIntake = () => {
        const shell = new JetHull([[2.86, 0.11, -0.62, -0.86, -0.76], [2.6, 0.13, -0.7, -0.95, -0.83], [2.0, 0.14, -0.78, -1.0, -0.88], [1.2, 0.14, -0.8, -1.0, -0.9], [0.6, 0.12, -0.85, -0.98, -0.92], [0.2, 0.06, -0.88, -0.94, -0.91]], 2.4, true);
        const duct = new JetHull([[2.86, 0.085, -0.66, -0.83, -0.75], [2.6, 0.09, -0.72, -0.91, -0.82]], 2.4, false);
        return [underPaint(shell.geo(6, [false, true])), tag(duct.geo(6), 'dark'), tag(duct.disc(2.6, 1, 6), 'dark')];
      };
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows(n14
            ? [[nz(3.02), 0], [nz(2.92), 0.1], [nz(2.77), 0.19], [nz(2.6), 0.27], [nz(2.39), 0.325]]
            : [[nz(3.0), 0], [nz(2.89), 0.17], [nz(2.69), 0.27], [nz(2.39), 0.325]]),
          // Mk XIV'te altışar yuvarlak kesitli egzoz (Merlin'in balık kuyruğu ikilileri yerine)
          ...(n14 ? stubRow(H, 6, nz(2.1), 0.17, 0.07, 0.045)
            : [1, -1].flatMap((sd) => [stack(sd, nz(2.04), nz(1.67)), stack(sd, nz(1.66), nz(1.33)), stack(sd, nz(1.32), nz(1.05))])),
          // Griffon: silindir sıralarının üstünde sığ kabarcıklar (kaportanın eğimini izler)
          ...(n14 ? [1, -1].map((sd) => body([[0.82, 0.004], [0.72, 0.03], [0.6, 0.045], [-0.4, 0.05], [-0.65, 0.03], [-0.82, 0.004]], 6, { sy: 0.55 }).rotateX(0.04).translate(sd * 0.2, 0.3, nz(1.43))) : []),
          tag(H.patch(1, -0.68, -1.34, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.006), 'dark'),
          // Kapağın gerisinde yan camlar
          ...[1, -1].map((sd) => tag(H.patch(sd, -1.4, -1.68, 0.72, 1.12, 0.005), 'dark')),
          ...jetCanopy({
            screen: [[-0.25, 0.2, 0.4, 0.15, 0.3], [-0.63, 0.29, 0.64, 0.15, 0.42]],
            glass: [[-0.63, 0.29, 0.64, 0.15, 0.42], [-0.8, 0.31, 0.67, 0.15, 0.44], [-1.05, 0.31, 0.67, 0.15, 0.44], [-1.31, 0.285, 0.58, 0.15, 0.42]],
            aft: [[-1.27, 0.28, 0.57, 0.2, 0.4], [-1.42, 0.27, 0.56, 0.2, 0.4]],
            frames: [-0.64, -1.3],
            posts: [[0.19, 0.38, -0.25], [0.27, 0.61, -0.63]],
            pilot: { z: -0.98, len: 1.3, h: 0.34, y: 0.33, w: 0.28 },
            p: 2.6,
          }),
          // Mk XIV'te VHF telsizle direk kalktı, sırtta daha geride kırbaç anten
          n14 ? mastRod(0.47, Z(1232), 1.0, Z(1238), 0.008) : mastRod(0.5, Z(1014), 1.22, Z(1012)),
          ...planWing(WR, { xh: 0.85, span: [2.8, 4.9] }),
          ...rowFlap(WR, 0.62, 2.7, 0.8),
          ...[1, -1].flatMap((s) => ports.map((x) => {
            const q = lePt(x, s);
            return tag(new THREE.SphereGeometry(1, sg(4), sg(3)).scale(0.02, 0.02, 0.035).translate(q.x, q.y + 0.01, q.z - 0.004), 'dark');
          })),
          // Mk Vb ve IX: kanatta 20 mm top ve dış gövdesi
          ...(v5 || n9 || n14 ? [1, -1].flatMap((s) => {
            const q = lePt(2.07, s);
            return [tag(rod(new THREE.Vector3(q.x, q.y + 0.01, q.z - 0.1), new THREE.Vector3(q.x, q.y + 0.01, q.z + 0.82), 0.022, 6), 'dark'), body([[q.z + 0.3, 0.03], [q.z + 0.05, 0.06], [q.z - 0.4, 0.06]], 8, { x: q.x, y: q.y + 0.01, smooth: true })];
          }) : []),
          // Mk XIV: C kanadının üstünde top kabarcığı
          ...(n14 ? [1, -1].map((s) => {
            const r = rowAt(WR, 2.2);
            const z0 = r[2] - 0.32;
            return body([[z0, 0.004], [z0 - 0.06, 0.035], [z0 - 0.14, 0.052], [z0 - 0.36, 0.055], [z0 - 0.5, 0.035], [z0 - 0.6, 0.004]], 6, { x: s * 2.2, y: r[1] + r[4] * 0.5, sy: 0.6 });
          }) : []),
          // Radyatör ve yağ soğutucu (model +x sol kanat); Mk XIV'te iki yanda daha derin ve uzun
          ...(n14 ? [1, -1].flatMap((s) => radiator(s * 1.25, 0.39, 1.45, 0.27)) : radiator(-1.25, 0.34, 1.25, 0.24)),
          ...(n9 ? radiator(1.25, 0.34, 1.25, 0.24) : n14 ? [] : round(1.25)),
          // Karbüratör girişi
          ...(n14 ? griffonIntake() : [
            underPaint(new THREE.BoxGeometry(0.22, 0.12, 0.42).translate(0, -0.93, nz(1.0))),
            tag(new THREE.BoxGeometry(0.17, 0.07, 0.02).translate(0, -0.93, nz(1.0) + 0.21), 'dark'),
          ]),
          ...planWing(TR, { xh: 0.58, span: [0.26, 1.53], name: 'elevator' }),
          // Mk XIV: daha yüksek, sivri dikey kuyruk ve geniş, sivri dümen
          ...(n14 ? hingedFin(H,
            [[0.1, Z(1428)], [0.35, Z(1496)], [0.6, Z(1546)], [0.9, Z(1586)], [1.15, Z(1617)], [1.33, Z(1647)], [1.45, Z(1675)]],
            [[-0.38, Z(1722)], [-0.14, Z(1792)], [0.25, Z(1806)], [0.8, Z(1800)], [1.1, Z(1782)], [1.3, Z(1748)], [1.46, Z(1694)]],
            Z(1681), 0.115, 0.04,
          ) : hingedFin(H,
            [[0.1, Z(1440)], [0.35, Z(1515)], [0.55, Z(1573)], [0.8, Z(1600)], [1.09, Z(1636)], [1.24, Z(1676)]],
            [[-0.38, Z(1720)], [-0.14, Z(1780)], [0.25, Z(1787)], [0.8, Z(1765)], [1.09, Z(1730)], [1.26, Z(1695)]],
            Z(1681), 0.11, 0.04,
          )),
          ...(n14 ? retractTailWheel : fixedTailWheel)(Z(1640), -0.55, 0.11, 0.07, -0.34, Z(1610)),
        ],
        props: [{ z: nz(2.6), r: n14 ? 1.59 : 1.64, blades: n14 ? 5 : n9 ? 4 : 3 }],
        markZ: -2.75,
        markR: 0.4,
        tank: [tankAt(-1.18, 0.6, 0, 0.8)],
        bombs: n9 || n14 ? [bombAt(0, -1.15, 0.5, 1.2)] : undefined,
        soot: [[0.42, 0.07, nz(n14 ? 1.3 : 1.45), 2.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [5.63, yAt(5.6), Z(640)], kind: 'red' },
          { p: [-5.63, yAt(5.6), Z(640)], kind: 'green' },
          { p: [0, 0.3, Z(n14 ? 1806 : 1790)], kind: 'white' },
          { p: [2.6, yAt(2.6) - 0.1, Z(500)], kind: 'landing' },
        ],
      };
    }
    case 'typhoon': {
      // Typhoon Mk Ib, üç görünüş çiziminden (74 piksel/m; yan görünüş 12° yer açısıyla çizilmiş). Burun altında büyük çene
      // radyatörü, yanlarda altı egzoz, damla kapak. Kalın kanat: iç kısım aşağı, dış kısım yukarı kırık (ters martı).
      // Hücum kenarından çıkan dört Hispano ve kılıfları. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.44,0.405,0.437,-0.221,0.081],[2.26,0.415,0.468,-0.745,-0.187],[2.08,0.487,0.5,-1.119,-0.374],[1.28,0.602,0.641,-1.246,-0.378],[1.16,0.609,0.64,-1.265,-0.389],[0.04,0.604,0.629,-1.083,-0.295],[-0.34,0.596,0.779,-1.02,-0.193],[-0.85,0.577,0.836,-0.937,-0.121],[-1.02,0.571,0.853,-0.921,-0.105],[-1.83,0.541,0.612,-0.846,-0.175],[-2.88,0.541,0.558,-0.749,-0.148],[-3.15,0.541,0.534,-0.724,-0.146],[-4.57,0.527,0.407,-0.635,-0.156],[-4.99,0.518,0.378,-0.609,-0.155],[-5.55,0.506,0.339,-0.569,-0.151],[-6.41,0.471,0.203,-0.507,-0.181],[-6.55,0.464,0.203,-0.497,-0.175]] as JetSec[], 2.5, true, 2.15);
      const WR = [[0.5,-0.429,1.608,3.311,0.5],[0.7,-0.45,1.365,2.662,0.48],[1.5,-0.535,1.311,2.433,0.42],[2.3,-0.62,1.23,2.216,0.34],[3.7,-0.474,1.135,1.932,0.26],[5.8,-0.256,1.027,1.486,0.14],[6,-0.235,0.973,1.392,0.11],[6.2,-0.215,0.797,1.013,0.07],[6.33,-0.201,0.351,0.108,0.02]] as WingRow[];
      const TR = [[0.08,0.403,-4.541,1.527,0.128],[0.25,0.403,-4.568,1.459,0.124],[1,0.403,-4.649,1.243,0.105],[1.6,0.403,-4.743,1.014,0.09],[1.9,0.403,-4.905,0.649,0.082],[2.06,0.403,-5.176,0.108,0.078]] as WingRow[];
      const lePt = (x: number, s: number) => { const r = rowAt(WR, x); return new THREE.Vector3(s * x, r[1], r[2]); };
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[3.0, 0], [2.85, 0.16], [2.62, 0.3], [2.4, 0.36]], -0.02),
          // Çene radyatörünün ağzı
          ...ellipseRad(0, -0.62, 2.287, 0.42, 0.25, 0.06, H),
          ...stubRow(H, 6, 1.974, 0.2, -0.01, 0.05),
          tag(H.patch(1, -0.357, -1.83, Math.PI / 2 - 0.72, Math.PI / 2 + 0.72, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[0.004, 0.17, 0.595, 0.295, 0.475], [-0.318, 0.27, 0.899, 0.295, 0.6990000000000001]],
            glass: [[-0.318, 0.27, 0.899, 0.295, 0.6990000000000001], [-0.784, 0.3, 0.984, 0.295, 0.764], [-1.368, 0.27, 0.832, 0.295, 0.6319999999999999], [-1.859, 0.08, 0.605, 0.355, 0.505]],
            aft: [[-1.832, 0.06, 0.579, 0.299, 0.479], [-1.976, 0.02, 0.5439999999999999, 0.27399999999999997, 0.45399999999999996]],
            frames: [-0.331],
            posts: [[0.16, 0.5449999999999999, 0.004], [0.25, 0.869, -0.318]],
            pilot: { z: -0.872, len: 1.3, h: 0.36, y: 0.47200000000000003, w: 0.28 },
          }),
          mastRod(0.49500000000000005, -2.88, 1.114, -2.828, 0.012),
          ...planWing(WR, { xh: 0.82, span: [3.7, 5.9] }),
          ...rowFlap(WR, 0.75, 3.65, 0.78),
          // Dört Hispano: kılıf ve namlu
          ...[1, -1].flatMap((s) => [2.57, 3.35].flatMap((x) => {
            const q = lePt(x, s);
            return [body([[q.z + 0.45, 0.03], [q.z + 0.1, 0.07], [q.z - 0.3, 0.07]], 8, { x: q.x, y: q.y, smooth: true }), tag(rod(new THREE.Vector3(q.x, q.y, q.z + 0.3), new THREE.Vector3(q.x, q.y, q.z + 0.95), 0.024, 6), 'dark')];
          })),
          ...planWing(TR, { xh: 0.6, span: [0.25, 1.85], name: 'elevator' }),
          ...hingedFin(H, [[0.08,-4.982],[0.399,-5.052],[1.026,-5.403],[1.455,-5.795],[1.565,-6.117]], [[-0.62,-6.236],[-0.503,-6.529],[-0.043,-6.873],[0.911,-6.809],[1.411,-6.564],[1.579,-6.183]], -6.183, 0.13, 0.05),
          ...retractTailWheel(-5.668, -0.741, 0.16, 0.09, -0.446, -5.301),
        ],
        props: [{ z: 2.58, y: -0.02, r: 2.1, blades: 4 }],
        markZ: -2.7,
        markR: 0.44,
        soot: [[0.5, -0.01, 1.5, 2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.35, -0.20415841584158417, 0.297], kind: 'red' },
          { p: [-6.35, -0.20415841584158417, 0.297], kind: 'green' },
          { p: [0, 0.911, -6.835], kind: 'white' },
          { p: [3.0, -0.5972277227722773, 1.203], kind: 'landing' },
        ],
      };
    }
    case 'tempest': {
      // Tempest Mk V (Seri 2), Tempest II üç görünüş çiziminden (180,8 piksel/m): yangın perdesinin gerisindeki gövde, kanat ve
      // kuyruk aynı; Tempest V'in burnu 0,23 m kısa. Sabre burnu, egzozlar ve çene radyatörü Typhoon'unki, 0,56 m öne alınmış
      // (motorla kokpit arasına gövde yakıt deposu girer). İnce yarı eliptik kanat (kökte %14,5, uçta %10): iç kısım düz, kırımdan
      // (2,45 m) dışı 5,2° dihedral; hücum kenarından az çıkan dört kısa namlulu Hispano Mk V. Damla kapak, uzun sırt yüzgeçli
      // büyük dikey kuyruk, gövdenin dibine inen dümen, toplanan kuyruk tekeri.
      const H = new JetHull([[2.96,0.4,0.46,-0.2,0.1],[2.84,0.42,0.5,-0.72,-0.17],[2.66,0.49,0.53,-1.08,-0.34],[2.2,0.56,0.6,-1.17,-0.36],[1.8,0.6,0.65,-1.16,-0.33],[1.4,0.61,0.69,-1.06,-0.255],[0.9,0.61,0.73,-0.92,-0.16],[0.4,0.6,0.755,-0.81,-0.09],[0,0.59,0.772,-0.765,-0.058],[-0.4,0.578,0.8,-0.745,-0.034],[-0.9,0.555,0.85,-0.713,0.006],[-1.4,0.535,0.84,-0.7,0.008],[-1.75,0.518,0.745,-0.68,-0.024],[-2.2,0.47,0.688,-0.652,-0.036],[-2.9,0.423,0.632,-0.6,-0.033],[-3.6,0.348,0.583,-0.545,-0.026],[-4.4,0.265,0.511,-0.469,-0.018],[-5,0.2,0.44,-0.455,-0.038],[-5.6,0.13,0.355,-0.42,-0.06],[-6.034,0.05,0.274,-0.43,-0.09]] as JetSec[], 2.5, true, 2.15);
      const WR = [[0.5,-0.54,1.372,2.79,0.395],[2.45,-0.54,1.366,2.6,0.331],[3,-0.49,1.366,2.516,0.31],[4,-0.398,1.333,2.267,0.263],[5,-0.306,1.261,1.836,0.2],[5.5,-0.26,1.206,1.538,0.162],[6,-0.214,1.128,1.145,0.117],[6.2,-0.196,1.007,0.753,0.076],[6.265,-0.19,0.8,0.27,0.03]] as WingRow[];
      const TR = [[0.08,0.29,-4.68,1.33,0.15],[0.6,0.29,-4.722,1.262,0.135],[1.4,0.29,-4.79,1.059,0.105],[1.75,0.29,-4.834,0.965,0.095],[1.95,0.29,-4.964,0.702,0.085],[2.04,0.29,-5.105,0.406,0.075],[2.07,0.29,-5.26,0.1,0.06]] as WingRow[];
      const lePt = (x: number, s: number) => { const r = rowAt(WR, x); return new THREE.Vector3(s * x, r[1], r[2]); };
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[3.57, 0], [3.43, 0.17], [3.2, 0.31], [2.95, 0.38]], 0),
          // Çene radyatörünün ağzı
          ...ellipseRad(0, -0.6, 2.847, 0.4, 0.27, 0.06, H),
          ...stubRow(H, 6, 2.53, 0.2, 0.01, 0.05),
          tag(H.patch(1, -0.4, -1.72, Math.PI / 2 - 0.66, Math.PI / 2 + 0.66, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[0, 0.2, 0.76, 0.42, 0.62], [-0.4, 0.33, 1.037, 0.42, 0.837]],
            glass: [[-0.4, 0.33, 1.037, 0.42, 0.837], [-0.75, 0.36, 1.075, 0.42, 0.86], [-1.15, 0.34, 1.0, 0.42, 0.8], [-1.5, 0.25, 0.865, 0.45, 0.7], [-1.74, 0.08, 0.75, 0.48, 0.62]],
            aft: [[-1.72, 0.075, 0.745, 0.45, 0.6], [-1.86, 0.02, 0.73, 0.45, 0.6]],
            frames: [-0.41],
            posts: [[0.19, 0.64, 0.0], [0.31, 1.0, -0.39]],
            pilot: { z: -0.95, len: 1.3, h: 0.36, y: 0.56, w: 0.28 },
          }),
          // Telsiz direği kapağın arkasında, tepesi hafif öne eğik
          mastRod(0.66, -2.72, 1.48, -2.67, 0.011),
          ...planWing(WR, { xh: 0.78, span: [3.8, 6.0] }),
          ...rowFlap(WR, 0.62, 3.75, 0.8),
          // Dört Hispano Mk V: kısa namlu hücum kenarından az çıkar, ağzın çevresinde küçük kılıf
          ...[1, -1].flatMap((s) => [2.58, 2.84].flatMap((x) => {
            const q = lePt(x, s);
            return [body([[q.z + 0.1, 0.026], [q.z + 0.03, 0.045], [q.z - 0.2, 0.045]], 8, { x: q.x, y: q.y, smooth: true }), tag(rod(new THREE.Vector3(q.x, q.y, q.z + 0.05), new THREE.Vector3(q.x, q.y, q.z + 0.24), 0.021, 6), 'dark')];
          })),
          ...planWing(TR, { xh: 0.64, span: [0.25, 2.0], name: 'elevator' }),
          ...hingedFin(H, [[0.48,-3.95],[0.65,-4.386],[0.816,-4.701],[0.982,-4.936],[1.314,-5.263],[1.563,-5.429],[1.728,-5.589],[1.795,-5.87]], [[-0.43,-6.09],[-0.346,-6.413],[-0.18,-6.568],[0.152,-6.67],[0.65,-6.692],[1.148,-6.634],[1.48,-6.507],[1.645,-6.383],[1.775,-6.17],[1.795,-6.06]], -6.034, 0.14, 0.05),
          ...retractTailWheel(-5.534, -0.719, 0.17, 0.09, -0.44, -5.39),
        ],
        props: [{ z: 3.14, y: 0, r: 2.13, blades: 4 }],
        markZ: -2.75,
        markR: 0.44,
        soot: [[0.5, 0.01, 2.06, 2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.27, -0.19, 0.62], kind: 'red' },
          { p: [-6.27, -0.19, 0.62], kind: 'green' },
          { p: [0, 0.6, -6.7], kind: 'white' },
          { p: [3.3, -0.5, 1.33], kind: 'landing' },
        ],
      };
    }
    case 'meteor': {
      // Meteor F.3, ölçüler F.4 üç görünüş çiziminden; kanat ucu F.3'ün 13,1 m açıklığına uzatıldı. İnce uzun gövde,
      // burun yanlarında dört 20 mm ağzı. Kanadın ortasından geçen kalın Derwent naselleri: geniş dudak, ortada dikey
      // ayırıcı. Kökte büyük içbükey firar kaplaması, iç kanat üstünde dalış frenleri. Yatay kuyruk dikey kuyruğu haç
      // gibi keser; dikey kuyruk gövdenin altına da iner, tepesi yuvarlak.
      const H = new JetHull([
        [4.6, 0.01, -0.1, -0.14, -0.12], [4.46, 0.26, 0.11, -0.355, -0.12], [4.09, 0.4, 0.33, -0.51, -0.1], [3.24, 0.56, 0.51, -0.635, -0.08], [2.31, 0.63, 0.64, -0.69, -0.04],
        [1.0, 0.645, 0.72, -0.73, -0.02], [-0.87, 0.61, 0.68, -0.61, 0.02], [-2.92, 0.5, 0.65, -0.42, 0.08], [-5.54, 0.26, 0.58, -0.14, 0.22], [-6.5, 0.14, 0.53, -0.08, 0.24], [-7.0, 0.03, 0.46, 0.0, 0.24],
      ], 2.15);
      const Wi: WingOpts = { x0: 0.4, z: 1.25, root: 3.4, y: -0.28, tipX: 2.5, tip: 3.25, sweep: 0.08, dihedral: 0, t: 0.42 };
      const W: WingOpts = { x0: 2.97, z: 1.05, root: 2.96, y: -0.26, tipX: 6.55, tip: 1.07, sweep: 0.93, dihedral: 3.9, t: 0.35 };
      const T: WingOpts = { x0: 0.06, z: -6.01, root: 1.85, y: 1.28, tipX: 2.0, tip: 0.95, sweep: 0.55, dihedral: 0, t: 0.13 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const up = new THREE.Vector3(0, 1, 0);
      const NX = 2.3;
      const NY = -0.31;
      const nacelle = (sd: number): Geo[] => {
        const o = { x: sd * NX, y: NY };
        return [
          body([[1.75, 0.24], [2.1, 0.26], [2.24, 0.31], [2.26, 0.37], [2.2, 0.43], [1.84, 0.55], [0.86, 0.62], [0.21, 0.625], [-0.87, 0.56], [-2.32, 0.37], [-2.92, 0.26], [-3.02, 0.25]], 12, { ...o, smooth: true }),
          tag(body([[1.4, 0.21], [1.76, 0.235]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.21, sg(12)).translate(o.x, o.y, 1.4), 'dark'),
          new THREE.BoxGeometry(0.13, 0.5, 0.55).translate(o.x, o.y, 1.72),
          tag(body([[-3.01, 0.235], [-2.5, 0.2]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.2, sg(12)).rotateY(Math.PI).translate(o.x, o.y, -2.5), 'dark'),
          tag(new THREE.ConeGeometry(0.09, 0.26, sg(8)).rotateX(-Math.PI / 2).translate(o.x, o.y, -2.64), 'dark'),
        ];
      };
      return {
        solids: [
          H.geo(13),
          ...[1, -1].flatMap((sd) => [[-0.02, 3.5], [-0.31, 3.5]].map(([y, z]) => portAt(sd * H.sideX(z, y), y, z, 0.035, 0.27))),
          tag(H.patch(1, 2.7, 1.3, Math.PI / 2 - 0.4, Math.PI / 2 + 0.4, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[3.29, 0.16, 0.56, 0.3, 0.52], [2.64, 0.355, 0.95, 0.3, 0.68]],
            glass: [[2.64, 0.355, 0.95, 0.3, 0.68], [2.31, 0.38, 1.01, 0.3, 0.7], [1.98, 0.38, 0.98, 0.3, 0.7], [1.5, 0.33, 0.88, 0.3, 0.7], [1.12, 0.12, 0.76, 0.4, 0.7]],
            aft: [[1.15, 0.14, 0.77, 0.4, 0.7], [1.05, 0.06, 0.745, 0.4, 0.69], [0.92, 0.015, 0.725, 0.5, 0.68]],
            frames: [2.64, 1.98],
            posts: [[0.1, 0.57, 3.27], [0.26, 0.92, 2.66]],
            pilot: { z: 2.15, len: 1.6, h: 0.34, y: 0.68, w: 0.36 },
          }),
          // İç kanat (nasele kadar, flaplı) ve dış kanat (kanatçık); uç yuvarlak
          ...controlWing(Wi, 0.78, [[0, 0.62, 'flap'], [0.62, 1, null]]),
          ...controlWing(W, 0.76, [[-0.2, 0, null], [0, 0.92, 'aileron'], [0.92, 1, null]], 3),
          // Kökteki içbükey firar kaplaması
          ...[1, -1].map((sd) => airfoilPart([
            { le: new THREE.Vector3(sd * 0.35, -0.28, -1.95), c: 1.0, t: 0.13 },
            { le: new THREE.Vector3(sd * 0.72, -0.28, -2.0), c: 0.42, t: 0.08 },
            { le: new THREE.Vector3(sd * 1.25, -0.28, -2.05), c: 0.1, t: 0.03 },
          ], up, 0, 1)),
          ...nacelle(1),
          ...nacelle(-1),
          // Dalış frenleri: iç kanat üstünde, arka kenarından menteşeli, ön kenarı kalkar; altında koyu yuva
          ...[1, -1].flatMap((sd) => [
            tag(new THREE.BoxGeometry(0.74, 0.008, 0.17).translate(sd * 1.26, -0.178, -1.2), 'dark'),
            ...joint(sd > 0 ? 'airbrakeL' : 'airbrakeR', [sd * 1.26, -0.17, -1.3], [new THREE.BoxGeometry(0.78, 0.014, 0.2).translate(sd * 1.26, -0.17, -1.2)], false, [sd, 0, 0]),
          ]),
          ...controlWing(T, 0.6, [[0, 0.96, 'elevator'], [0.96, 1, null]], 2.5),
          ...jetFin([[-0.35, -6.1, 0.7], [-0.14, -5.96, 1.26], [0.6, -5.8, 2.12], [1.12, -6.05, 1.93], [1.4, -6.24, 1.71], [1.78, -6.52, 1.31], [2.06, -6.77, 0.82], [2.2, -7.04, 0.33]], 0.17, 0.58, 1, 5),
          body([[-5.75, 0.01], [-6.1, 0.08], [-7.2, 0.08], [-8.08, 0.01]], 8, { y: 1.28, sy: 0.7, smooth: true }),
        ],
        props: [],
        markZ: -3.6,
        lights: [
          { p: [W.tipX + 0.2, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.2, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, 0.9, -8.0], kind: 'white' },
          { p: [1.2, -0.56, 0.9], kind: 'landing' },
        ],
      };
    }
    case 'meteor8': {
      // Meteor F.8 (G.41K). Ölçüler 1952 Observer siluetinden (yandan ve alttan görünüş, 57,6 px/m) ve fotoğraflardan; kanat,
      // nasel ve gövdenin ortası F.3 ile aynı (F.4 çiziminden). Kanattan önce 76 cm uzatılmış gövde: uzun, sivri burun, yanlarında
      // dört 20 mm ağzı; kokpit F.3'ünkünden biraz önde. Damla kanopinin camlı ön kısmı, arkasında sırta inen metal kaplama.
      // F.4 kanadı: açıklık 11,33 m, kesik küt uçlar. Derwent 8 nasellerinin ağzı geniş, ortasında ayırıcı yok. G 42'den gelen
      // kuyruk: düz kenarlı, uzun dikey kuyruk; yatay kuyruk dikey kuyruğun ortasında, birleşimde mermi biçimli kaplama; dümen
      // yatay kuyruğun altında da sürer, gövdenin ucunun arkasına iner.
      const H = new JetHull([
        [5.36, 0.01, -0.13, -0.2, -0.17], [5.24, 0.19, 0.0, -0.37, -0.19], [5.01, 0.3, 0.11, -0.48, -0.18], [4.8, 0.37, 0.2, -0.53, -0.16],
        [4.6, 0.43, 0.29, -0.58, -0.14], [4.3, 0.5, 0.38, -0.62, -0.12], [3.97, 0.555, 0.46, -0.65, -0.1], [3.6, 0.6, 0.5, -0.67, -0.09],
        [3.1, 0.63, 0.56, -0.69, -0.07], [2.31, 0.645, 0.64, -0.7, -0.04], [1.0, 0.65, 0.71, -0.73, -0.02], [-0.87, 0.61, 0.68, -0.61, 0.02],
        [-2.92, 0.5, 0.66, -0.42, 0.08], [-5.54, 0.27, 0.63, -0.09, 0.24], [-6.5, 0.18, 0.6, 0.02, 0.3], [-7.3, 0.09, 0.55, 0.17, 0.36],
        [-7.75, 0.02, 0.46, 0.34, 0.4],
      ], 2.15);
      // Kanat siluete ve üstten fotoğraflara göre F.3 modelinden 0,15–0,2 m önde; dış kanadın çeyrek veter çizgisi neredeyse dik
      // (hücum kenarı ~9° geri, firar kenarı ~19° ileri)
      const Wi: WingOpts = { x0: 0.4, z: 1.4, root: 3.4, y: -0.28, tipX: 2.5, tip: 3.25, sweep: 0.08, dihedral: 0, t: 0.42 };
      const W: WingOpts = { x0: 2.97, z: 1.25, root: 2.96, y: -0.26, tipX: 5.55, tip: 1.66, sweep: 0.42, dihedral: 3.9, t: 0.35 };
      const T: WingOpts = { x0: 0.06, z: -5.8, root: 1.6, y: 1.47, tipX: 2.15, tip: 0.7, sweep: 0.66, dihedral: 0, t: 0.12 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const up = new THREE.Vector3(0, 1, 0);
      const NX = 2.3;
      const NY = -0.31;
      const nacelle = (sd: number): Geo[] => {
        const o = { x: sd * NX, y: NY };
        return [
          // Derwent 8: geniş ağız (iç yarıçap ~0,34 m), kalın yuvarlak dudak; içeride koyu kanal, kanadın hücum kenarının önünde
          // kapanır (yoksa nasel içinden geçen kanat ağızdan görünüyor)
          body([[1.62, 0.33], [2.06, 0.345], [2.22, 0.38], [2.27, 0.43], [2.22, 0.49], [1.92, 0.57], [0.86, 0.625], [0.21, 0.63], [-0.87, 0.565], [-2.32, 0.37], [-2.92, 0.26], [-3.02, 0.25]], 12, { ...o, smooth: true }),
          tag(body([[1.45, 0.3], [1.64, 0.325]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.3, sg(12)).translate(o.x, o.y, 1.45), 'dark'),
          tag(body([[-3.01, 0.235], [-2.5, 0.2]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.2, sg(12)).rotateY(Math.PI).translate(o.x, o.y, -2.5), 'dark'),
          tag(new THREE.ConeGeometry(0.09, 0.26, sg(8)).rotateX(-Math.PI / 2).translate(o.x, o.y, -2.64), 'dark'),
        ];
      };
      return {
        solids: [
          H.geo(13),
          ...[1, -1].flatMap((sd) => [[-0.04, 4.32], [-0.34, 4.32]].map(([y, z]) => portAt(sd * H.sideX(z, y), y, z, 0.035, 0.27))),
          tag(H.patch(1, 3.05, 2.0, Math.PI / 2 - 0.4, Math.PI / 2 + 0.4, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[3.62, 0.17, 0.53, 0.3, 0.5], [3.0, 0.37, 0.96, 0.3, 0.66]],
            glass: [[3.0, 0.37, 0.96, 0.3, 0.66], [2.78, 0.395, 1.02, 0.3, 0.68], [2.55, 0.405, 1.035, 0.3, 0.69], [2.3, 0.4, 1.02, 0.3, 0.7], [2.05, 0.38, 0.98, 0.3, 0.7]],
            aft: [[2.07, 0.38, 0.98, 0.3, 0.7], [1.8, 0.33, 0.92, 0.35, 0.7], [1.55, 0.25, 0.85, 0.4, 0.7], [1.32, 0.14, 0.77, 0.45, 0.7], [1.15, 0.03, 0.72, 0.5, 0.7]],
            frames: [3.0, 2.06],
            posts: [[0.1, 0.55, 3.6], [0.27, 0.94, 3.02]],
            pilot: { z: 2.45, len: 1.6, h: 0.34, y: 0.66, w: 0.36 },
          }),
          // İç kanat (nasele kadar, flaplı) ve dış kanat (kanatçık); uç küt, köşeleri yuvarlak
          ...controlWing(Wi, 0.78, [[0, 0.62, 'flap'], [0.62, 1, null]]),
          ...controlWing(W, 0.76, [[-0.2, 0, null], [0, 0.95, 'aileron'], [0.95, 1, null]], 1.2),
          // Kökteki içbükey firar kaplaması
          ...[1, -1].map((sd) => airfoilPart([
            { le: new THREE.Vector3(sd * 0.35, -0.28, -1.8), c: 1.0, t: 0.13 },
            { le: new THREE.Vector3(sd * 0.72, -0.28, -1.85), c: 0.42, t: 0.08 },
            { le: new THREE.Vector3(sd * 1.25, -0.28, -1.9), c: 0.1, t: 0.03 },
          ], up, 0, 1)),
          ...nacelle(1),
          ...nacelle(-1),
          // Dalış frenleri: iç kanat üstünde, arka kenarından menteşeli, ön kenarı kalkar; altında koyu yuva
          ...[1, -1].flatMap((sd) => [
            tag(new THREE.BoxGeometry(0.74, 0.008, 0.17).translate(sd * 1.26, -0.178, -1.05), 'dark'),
            ...joint(sd > 0 ? 'airbrakeL' : 'airbrakeR', [sd * 1.26, -0.17, -1.15], [new THREE.BoxGeometry(0.78, 0.014, 0.2).translate(sd * 1.26, -0.17, -1.05)], false, [sd, 0, 0]),
          ]),
          ...controlWing(T, 0.62, [[0, 0.96, 'elevator'], [0.96, 1, null]], 2.2),
          // Dikey kuyruk: [y, hücum kenarı z] ve dümen [y, firar kenarı z], menteşe z −7,42 (geo_al tek satır okur)
          ...hingedFin(H, [[0.52, -5.93], [0.67, -6.01], [0.9, -6.13], [1.29, -6.34], [1.68, -6.55], [2.08, -6.76], [2.3, -6.9], [2.43, -7.01], [2.5, -7.12], [2.53, -7.25]], [[0.4, -8.2], [0.75, -8.15], [1.15, -8.08], [1.5, -8.0], [1.95, -7.95], [2.25, -7.89], [2.4, -7.83], [2.48, -7.74], [2.53, -7.6]], -7.42, 0.15, 0.06),
          body([[-5.92, 0.01], [-6.2, 0.07], [-7.7, 0.07], [-8.18, 0.01]], 8, { y: 1.47, sy: 0.8, smooth: true }),
        ],
        props: [],
        markZ: -3.9,
        lights: [
          { p: [W.tipX + 0.15, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.15, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, 0.75, -8.17], kind: 'white' },
          { p: [1.2, -0.56, 0.9], kind: 'landing' },
        ],
      };
    }
    case 'attacker': {
      // Supermarine Attacker FB.1. Ölçüler üç görünüş çiziminden (Commons, yandan 130,5 px/m boy 11,43 m'den, üstten 128,9 px/m
      // açıklık 11,25 m'den) ve fotoğraflardan. Kuyruk tekerlekli tek jet: Nene gövdenin ortasında, önden D biçimli yan hava
      // girişleri kokpitin hemen arkasında, uzun egzoz borusu kuyruğun ucunda. Kısa sivri burun; kokpitin yanları dik (kanopi
      // yassı bir güverteye oturur), damla kanopinin arkasında sırta inen metal kaplama. Spiteful'un laminer kanadı (kökte kalın
      // kaplama), uçları katlanır. Dikey kuyruğun önünde uzun sırt yüzgeci (FB.1), yatay kuyruk 10,5° dihedralli. Kuyrukta çift
      // teker, arkasında kanca.
      const H = new JetHull([
        [4.72, 0.012, 0.075, 0.045, 0.06], [4.674, 0.063, 0.153, -0.038, 0.057], [4.444, 0.204, 0.287, -0.184, 0.05],
        [4.215, 0.28, 0.372, -0.268, 0.05], [3.985, 0.336, 0.437, -0.333, 0.05], [3.755, 0.376, 0.49, -0.395, 0.05],
        [3.525, 0.412, 0.54, -0.448, 0.05], [3.295, 0.436, 0.575, -0.498, 0.04], [3.065, 0.456, 0.56, -0.54, 0.03],
        [2.605, 0.481, 0.545, -0.602, 0.02], [2.31, 0.485, 0.55, -0.63, 0.02], [2.1, 0.49, 0.565, -0.65, 0.02],
        [1.75, 0.5, 0.64, -0.68, 0.03], [1.39, 0.55, 0.77, -0.71, 0.04], [1.0, 0.68, 0.845, -0.745, 0.05], [0.6, 0.78, 0.855, -0.75, 0.05],
        [0.31, 0.8, 0.86, -0.75, 0.05], [-1.3, 0.79, 0.85, -0.76, 0.05], [-2.11, 0.776, 0.8, -0.74, 0.04],
        [-2.48, 0.753, 0.775, -0.73, 0.04], [-3.03, 0.714, 0.73, -0.69, 0.03], [-3.58, 0.667, 0.68, -0.656, 0.03],
        [-4.13, 0.613, 0.61, -0.614, 0.02], [-4.68, 0.559, 0.553, -0.56, 0.02], [-5.42, 0.427, 0.46, -0.45, 0.01],
        [-5.6, 0.411, 0.44, -0.44, 0.01], [-6.25, 0.34, 0.35, -0.38, 0], [-6.52, 0.318, 0.315, -0.33, 0], [-6.68, 0.3, 0.295, -0.305, 0],
      ], 2.15);
      // Kokpit güvertesi: yanları dik, kanopi üstüne oturur; gövdenin yuvarlak sırtından taşar (önden kutumsu ön gövde)
      const deck = new JetHull([
        [3.4, 0.2, 0.52, 0.2, 0.4], [3.15, 0.36, 0.565, 0.2, 0.43], [2.9, 0.42, 0.565, 0.2, 0.44], [2.3, 0.44, 0.56, 0.2, 0.45],
        [1.9, 0.43, 0.6, 0.2, 0.46], [1.6, 0.38, 0.66, 0.2, 0.48], [1.35, 0.25, 0.72, 0.25, 0.5],
      ], 3);
      const W: WingOpts = { x0: 0.5, z: 1.18, root: 2.6, y: -0.36, tipX: 5.42, tip: 1.07, sweep: 0.56, dihedral: 3.1, t: 0.32, tTaper: 0.65 };
      const T: WingOpts = { x0: 0.06, z: -4.7, root: 1.75, y: 0.18, tipX: 2.35, tip: 0.9, sweep: 0.5, dihedral: 10.5, t: 0.12 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const up = new THREE.Vector3(0, 1, 0);
      const pipe = new JetHull([[-6.675, 0.27, 0.265, -0.275, 0], [-6.2, 0.25, 0.245, -0.255, 0]], 2.05, false);
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Kanat topları: hücum kenarından çıkan kısa kılıf ve namlu (Hispano Mk V; iç 2,2 m, dış 2,47 m)
      const cannon = (x: number, sd: number): Geo[] => {
        const le = W.z - (W.sweep * (x - W.x0)) / (W.tipX - W.x0);
        const y = W.y + (x - W.x0) * tanD(W.dihedral) + 0.02;
        return [
          tag(rod(v(sd * x, y, le - 0.1), v(sd * x, y, le + 0.07), 0.055, 8), 'dark'),
          tag(rod(v(sd * x, y, le + 0.05), v(sd * x, y, le + 0.3), 0.026, 6), 'dark'),
          tag(rod(v(sd * x, y, le + 0.27), v(sd * x, y, le + 0.33), 0.032, 6), 'dark'),
        ];
      };
      return {
        solids: [
          H.geo(13),
          deck.geo(12),
          tag(pipe.geo(12), 'dark'),
          tag(pipe.disc(-6.2, -1, 12), 'dark'),
          tag(new THREE.ConeGeometry(0.1, 0.28, sg(10)).rotateX(-Math.PI / 2).translate(0, 0, -6.32), 'dark'),
          // Hava girişleri: dik dudak (z 2,17), dış kenarı gövdeden 0,7 m; içi koyu kanal
          ...sideIntake(0.47, [
            [1.95, 0.2, 0.46, -0.42, 0.02], [2.13, 0.215, 0.495, -0.455, 0.02], [2.175, 0.228, 0.51, -0.47, 0.02], [2.16, 0.237, 0.52, -0.48, 0.02],
            [2.1, 0.243, 0.53, -0.49, 0.02], [1.75, 0.265, 0.55, -0.51, 0.02], [1.39, 0.288, 0.56, -0.53, 0.02], [1.0, 0.3, 0.55, -0.53, 0.02],
            [0.5, 0.25, 0.45, -0.45, 0.02], [0.0, 0.1, 0.28, -0.28, 0.02],
          ], [[1.4, 0.19, 0.44, -0.4, 0.02], [1.96, 0.2, 0.46, -0.42, 0.02]], 0, 0),
          // Girişin iç duvarı (gövdenin yanı): yalnız girişten görünür
          ...[1, -1].map((sd) => tag(H.patch(sd, 2.15, 1.42, -0.55, 0.55, 0.004), 'dark')),
          tag(H.patch(1, 3.12, 1.88, Math.PI / 2 - 0.45, Math.PI / 2 + 0.45, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[3.18, 0.15, 0.58, 0.35, 0.52], [2.61, 0.36, 1.0, 0.35, 0.66]],
            glass: [[2.61, 0.36, 1.0, 0.35, 0.66], [2.38, 0.385, 1.04, 0.35, 0.67], [2.15, 0.385, 1.04, 0.35, 0.67], [1.95, 0.36, 1.015, 0.35, 0.68], [1.84, 0.34, 0.995, 0.35, 0.69]],
            aft: [[1.86, 0.345, 0.995, 0.4, 0.69], [1.6, 0.26, 0.945, 0.45, 0.72], [1.35, 0.15, 0.895, 0.5, 0.75], [1.1, 0.03, 0.85, 0.55, 0.78]],
            frames: [2.61, 1.86],
            posts: [[0.12, 0.56, 3.16], [0.25, 0.95, 2.63]],
            pilot: { z: 2.15, len: 1.6, h: 0.36, y: 0.6, w: 0.38 },
          }),
          // Kanat: kökten flap (açıklığın yarısı), kanatçık; uç yuvarlak
          ...controlWing(W, 0.78, [[0, 0.516, 'flap'], [0.516, 0.524, null], [0.524, 0.976, 'aileron'], [0.976, 1, null]], 3),
          // Kök kaplaması: kanat gövdeye kalınlaşarak girer, hücum kenarı kökte öne kıvrılır
          ...[1, -1].map((sd) => airfoilPart([
            { le: v(sd * 0.6, -0.33, 1.5), c: 3.1, t: 0.6 },
            { le: v(sd * 0.82, -0.335, 1.25), c: 2.63, t: 0.4 },
            { le: v(sd * 1.1, -0.33, 1.13), c: 2.43, t: 0.3 },
          ], up, 0, 1)),
          ...[1, -1].flatMap((sd) => [...cannon(2.2, sd), ...cannon(2.47, sd)]),
          ...controlWing(T, 0.65, [[0, 0.95, 'elevator'], [0.95, 1, null]], 3.4),
          // Dikey kuyruk ve sırt yüzgeci: [y, hücum kenarı z] ve dümen [y, firar kenarı z], menteşe z −5,14 (geo_al tek satır okur)
          ...hingedFin(H, [[0.8, -2.2], [0.82, -2.45], [0.85, -2.91], [0.9, -3.37], [0.97, -3.83], [1.02, -4.06], [1.09, -4.29], [1.2, -4.42], [1.3, -4.5], [1.5, -4.555], [1.7, -4.61], [1.85, -4.65], [1.94, -4.7], [1.99, -4.8], [2.01, -4.95]], [[0.55, -5.73], [0.67, -5.71], [1.0, -5.65], [1.4, -5.58], [1.8, -5.52], [1.95, -5.49], [2.02, -5.4], [2.04, -5.25]], -5.14, 0.14, 0.05),
          // Çift kuyruk tekeri: içeri (öne) toplanır
          ...joint('takimN', [0, -0.5, -4.66], [
            ...gearMark(v(0, -0.5, -4.66), 'tail'),
            tag(rod(v(0, -0.5, -4.66), v(0, -0.84, -4.8), 0.035, 6), 'dark'),
            tag(rod(v(-0.12, -0.84, -4.8), v(0.12, -0.84, -4.8), 0.018, 5), 'dark'),
            ...[1, -1].flatMap((s) => wheelParts(0.115, 0.07, s * 0.075, -0.84, -4.8)).map((g) => tag(g, 'dark')),
          ], false, [-1, 0, 0]),
          // Güverte kancası (kuyruk altında, geriye uzanır), burun üstünde pitot, burun altında anten
          tag(rod(v(0, -0.43, -5.3), v(0, -0.37, -6.45), 0.03, 5), 'dark'),
          tag(rod(v(0, -0.38, -6.42), v(0, -0.43, -6.56), 0.04, 5), 'dark'),
          tag(rod(v(0, 0.26, 4.42), v(0, 0.5, 4.46), 0.014, 5), 'dark'),
          tag(rod(v(0, 0.5, 4.44), v(0, 0.5, 4.64), 0.012, 5), 'dark'),
          tag(rod(v(0, -0.55, 2.66), v(0, -0.86, 2.49), 0.012, 5), 'dark'),
        ],
        props: [],
        markZ: -2.9,
        lights: [
          { p: [W.tipX + 0.2, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.2, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, 0.3, -6.66], kind: 'white' },
          { p: [1.6, -0.43, 0.75], kind: 'landing' },
        ],
      };
    }
    case 'sabre':
    case 'sabre40': {
      // F-86F, ölçüler üç görünüş çiziminden. Yumurta kesitli derin gövde, üst dudağında siyah radar kubbesi olan oval
      // burun girişi, burun yanlarında üçer silah ağzı, damla kanopi. 6-3 kanat (35° ok, 3° dihedral, açıklığın
      // ortasında küçük çit), 10° dihedralli yatay kuyruk, sırt yüzgeciyle kaynaşan dikey kuyruk. Egzoz gövde sonunda
      // biraz yukarıda; üstünde yatay kuyruğun kaportası uzanır. Hava frenleri arka gövdenin yanlarında.
      // F-86F-40 (sabre40, Japonya'nın Sabre'ı): aynı gövde; kanat uçları 12 inç (0,305 m) uzun, hücum kenarı ve firar kenarı
      // çizgisi uca dek sürer (açıklık 11,91 m, alan ~29 m²); çitin yerine iki parçalı hücum kenarı yarığı geri gelir.
      const F40 = key === 'sabre40';
      const H = new JetHull([
        [4.85, 0.35, 0.09, -0.49, -0.2], [5.0, 0.37, 0.11, -0.51, -0.2], [5.08, 0.4, 0.14, -0.54, -0.2], [5.12, 0.45, 0.2, -0.575, -0.2],
        [5.1, 0.495, 0.28, -0.6, -0.2], [5.0, 0.54, 0.39, -0.635, -0.2], [4.82, 0.58, 0.52, -0.675, -0.2], [4.13, 0.645, 0.66, -0.75, -0.2],
        [3.5, 0.69, 0.72, -0.82, -0.2], [2.53, 0.72, 0.8, -0.82, -0.2], [0.93, 0.71, 0.84, -0.82, -0.2], [-0.9, 0.7, 0.84, -0.79, -0.16],
        [-1.94, 0.63, 0.82, -0.6, -0.06], [-3.53, 0.47, 0.72, -0.32, 0.12], [-4.79, 0.36, 0.6, -0.1, 0.25], [-5.3, 0.32, 0.56, 0, 0.28], [-5.39, 0.31, 0.55, 0.01, 0.28],
      ], 2.25);
      const W: WingOpts = { x0: 0.72, z: 2.44, root: 3.01, y: -0.6, tipX: 5.65, tip: 1.45, sweep: 4.1, dihedral: 3, t: 0.32 };
      // F-40 ucu: hücum kenarının oku ve veterin incelmesi aynı oranla 0,305 m daha (doku.py META_FIX sabre40 aynı satırlar)
      if (F40) Object.assign(W, { tipX: 5.955, tip: 1.354, sweep: 4.354 });
      const T: WingOpts = { x0: 0.25, z: -4.03, root: 1.37, y: 0.51, tipX: 2.36, tip: 0.71, sweep: 1.63, dihedral: 10, t: 0.13 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const duct = new JetHull([[4.86, 0.34, 0.08, -0.48, -0.2], [4.2, 0.31, 0.04, -0.44, -0.2]], 2.1, false);
      const pipe = new JetHull([[-5.385, 0.292, 0.532, 0.028, 0.28], [-4.85, 0.265, 0.5, 0.05, 0.28]], 2.1, false);
      const fenceX = W.x0 + (W.tipX - W.x0) * 0.5;
      const fenceSec = taperSec(W, 0.5, 1);
      return {
        solids: [
          H.geo(12),
          tag(duct.geo(12), 'dark'),
          tag(duct.disc(4.2, 1, 12), 'dark'),
          tag(pipe.geo(12), 'dark'),
          tag(pipe.disc(-4.85, -1, 12), 'dark'),
          tag(new THREE.ConeGeometry(0.13, 0.3, sg(10)).rotateX(-Math.PI / 2).translate(0, 0.28, -5.0), 'dark'),
          // Radar telemetre kubbesi (üst dudak) ve burun yanlarının silah ağızları
          tag(new THREE.SphereGeometry(1, sg(7), sg(4)).scale(0.16, 0.11, 0.24).translate(0, 0.26, 4.97), 'dark'),
          ...[1, -1].flatMap((s) => [[0.13, 4.02], [-0.06, 4.1], [-0.26, 4.02]].map(([y, z]) => portAt(s * H.sideX(z, y), y, z, 0.034, 0.2))),
          // Kokpit: gövde üstü koyu tekne
          tag(H.patch(1, 3.05, 1.7, Math.PI / 2 - 0.42, Math.PI / 2 + 0.42, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[4.13, 0.25, 0.7, 0.4, 0.68], [3.25, 0.385, 1.14, 0.4, 0.8]],
            glass: [[3.25, 0.385, 1.14, 0.4, 0.8], [2.9, 0.41, 1.21, 0.4, 0.82], [2.5, 0.43, 1.24, 0.4, 0.82], [2.0, 0.41, 1.2, 0.4, 0.82], [1.56, 0.33, 1.08, 0.4, 0.84]],
            aft: [[1.58, 0.335, 1.09, 0.4, 0.84], [1.3, 0.25, 0.99, 0.4, 0.84], [1.0, 0.13, 0.89, 0.5, 0.82], [0.75, 0.03, 0.835, 0.6, 0.8]],
            frames: [3.25, 1.6],
            posts: [[0.17, 0.72, 4.1], [0.255, 1.08, 3.27]],
            pilot: { z: 2.35, len: 1.7, h: 0.42, y: 0.86, w: 0.42 },
          }),
          // Kanat: flap açıklığın yarısına, sonra kanatçık; uç yuvarlak. Çit üst yüzde, hücum kenarından veterin ortasına
          // F-40: flap ve kanatçık yerinde kalır (uzayan uç sabit), çit yok; yarıklar veterin önündeki %16, iki parça
          ...(F40
            ? controlWing(W, 0.72, [[-0.1, 0.428, 'flap'], [0.428, 0.443, null], [0.443, 0.894, 'aileron'], [0.894, 1, null]], 1, { c: 0.16, at: [[0.07, 0.48], [0.5, 0.96]] })
            : [...controlWing(W, 0.72, [[-0.1, 0.455, 'flap'], [0.455, 0.47, null], [0.47, 0.95, 'aileron'], [0.95, 1, null]], 1), ...mirror(fenceX, (x) => wingFence(x, fenceSec))]),
          ...controlWing(T, 0.68, [[0, 0.96, 'elevator'], [0.96, 1, null]], 1),
          ...jetFin([[0.55, -3.02, 2.3], [0.85, -3.29, 2.11], [1.05, -3.46, 1.95], [1.4, -3.77, 1.75], [2.0, -4.31, 1.38], [2.55, -4.79, 1.04], [2.76, -4.96, 0.9], [2.86, -5.1, 0.72], [2.89, -5.28, 0.42]], 0.15, 0.7, 2, 5),
          // Sırt yüzgeci: gövdeden dikey kuyruğun hücum kenarına kavisle kalkar
          airfoilPart([[0.7, -1.9, 1.7], [0.9, -2.62, 1.0], [1.02, -3.12, 0.55], [1.12, -3.53, 0.2]].map(([y, le, c]) => ({ le: new THREE.Vector3(0, y, le), c, t: 0.1 })), new THREE.Vector3(1, 0, 0), 0, 1),
          // Yatay kuyruk kaportası: egzozun üstünde arkaya uzanır
          body([[-3.9, 0.02], [-4.6, 0.14], [-5.4, 0.13], [-5.9, 0.05], [-6.02, 0.01]], 8, { y: 0.66, sx: 1.25, smooth: true }),
          // Hava frenleri: ön kenarından menteşeli, dışa açılır
          ...[1, -1].flatMap((s) => {
            const [a0, a1, zf, zb] = [-0.52, 0.17, -2.02, -3.05];
            const p = H.pt(zf, (a0 + a1) / 2, 0.02, s);
            return [
              tag(H.patch(s, zf - 0.03, zb + 0.03, a0 + 0.02, a1 - 0.02, 0.004), 'dark'),
              ...joint(s > 0 ? 'airbrakeL' : 'airbrakeR', p, [H.patch(s, zf, zb, a0, a1, 0.012, -0.012)], false, [0, 1, 0]),
            ];
          }),
        ],
        props: [],
        markZ: -3.5,
        // F-40 (hinomaru): düz dairenin üst kenarı gövdenin döndüğü yerde kesiliyordu; biraz aşağıda ve küçük
        ...(F40 ? { markY: 0.3, markR: 0.4 } : {}),
        lights: [
          { p: [W.tipX + 0.06, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.06, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, 2.4, -5.8], kind: 'white' },
          { p: [-1.17, -0.74, 1.5], kind: 'landing' },
        ],
      };
    }
    // ================================================================ Alman ve Amerikan avcıları
    case 'bf109e':
    case 'bf109f':
    case 'bf109g': {
      // Bf 109, gövde E sürümünün ayrıntılı yan görünüşünden (205,7 piksel/m), kanat bilinen ölçülerden. Dar, derin gövde;
      // alçak kanat, köşeli ve çerçeveli kapak, altta geniş yağ soğutucu, kanat altında sığ radyatörler. E'de kuyruk
      // destekli ve kanat ucu köşeli, sıkıştırıcı girişi köşeli. F ve G'de burun 30 cm uzun ve yuvarlak, göbek büyük,
      // kuyruk desteksiz, kanat ucu yuvarlak. G'de burunda iki MG 131 kabartısı. Takım dışa toplanır, geniş bir açıyla iner.
      const E = key === 'bf109e';
      const G = key === 'bf109g';
      const Z = (d: number) => (600 - d) / 205.7;
      const dN = E ? 0 : G ? 0.38 : 0.3;
      const nz = (z: number) => z + dN;
      const H = new JetHull(([
        [103, 0.29, 0.3, -0.28, 0.01, 1], [125, 0.32, 0.37, -0.36, 0, 1], [170, 0.35, 0.46, -0.43, 0.02, 1], [250, 0.385, 0.51, -0.45, 0.05, 1], [410, 0.42, 0.6, -0.465, 0.07, 0.4],
        [587, 0.44, 0.637, -0.47, 0.1, 0], [640, 0.44, 0.55, -0.47, 0.1, 0], [800, 0.44, 0.52, -0.46, 0.1, 0], [872, 0.43, 0.865, -0.42, 0.12, 0], [1000, 0.38, 0.83, -0.35, 0.14, 0],
        [1200, 0.3, 0.754, -0.205, 0.2, 0], [1400, 0.21, 0.705, -0.04, 0.26, 0], [1495, 0.16, 0.685, 0.03, 0.3, 0], [1600, 0.1, 0.62, 0.12, 0.33, 0], [1700, 0.03, 0.46, 0.23, 0.34, 0],
      ] as number[][]).map(([d, w, t, b, wy, k]) => [Z(d) + dN * k, w, t, b, wy] as JetSec), 2.5, true, 2.2);
      const yAt = (x: number) => -0.33 + (x - 0.44) * tanD(6.5);
      const WR: WingRow[] = (E
        ? [[0.44, 0.875, 2.07, 0.29], [1.5, 0.79, 1.85, 0.25], [2.7, 0.68, 1.62, 0.2], [3.9, 0.57, 1.38, 0.15], [4.45, 0.5, 1.2, 0.11], [4.75, 0.4, 0.92, 0.07], [4.9, 0.22, 0.45, 0.035], [4.935, 0.06, 0.12, 0.012]]
        : [[0.44, 0.875, 2.07, 0.29], [1.5, 0.79, 1.85, 0.25], [2.7, 0.68, 1.62, 0.2], [3.6, 0.6, 1.42, 0.16], [4.1, 0.52, 1.2, 0.12], [4.55, 0.38, 0.85, 0.075], [4.85, 0.18, 0.4, 0.035], [4.96, 0.0, 0.08, 0.01]]
      ).map(([x, le, c, t]) => [x, yAt(x), le, c, t]);
      const TR: WingRow[] = ([[0.05, -4.56, 1.02], [0.2, -4.58, 0.98], [1.0, -4.68, 0.88], [1.3, -4.82, 0.66], [1.45, -4.97, 0.34], [1.5, -5.08, 0.1]] as number[][])
        .map(([x, le, c]) => [x, 0.82, le, c, 0.1 * (1 - 0.4 * x / 1.5)]);
      const exh = (sd: number) => Array.from({ length: 6 }, (_, i) => {
        const z = nz(Z(238) - i * 0.15);
        return tag(new THREE.CylinderGeometry(0.03, 0.045, 0.1, sg(5)).rotateZ(-sd * Math.PI / 2).rotateY(sd * 0.55).translate(sd * (H.sideX(z, -0.13) + 0.025), -0.13, z), 'dark');
      });
      const rad = (s: number) => {
        const r = rowAt(WR, 1.6);
        const zf = -0.18;
        const y = r[1] - 0.08;
        const shell = new JetHull([[zf, 0.33, y, y - 0.14, y - 0.07], [zf - 0.12, 0.36, y, y - 0.19, y - 0.08], [zf - 0.5, 0.36, y, y - 0.19, y - 0.08], [zf - 0.8, 0.3, y, y - 0.03, y - 0.01]], 3.2, false);
        const duct = new JetHull([[zf, 0.3, y - 0.02, y - 0.12, y - 0.07], [zf - 0.2, 0.28, y - 0.02, y - 0.11, y - 0.07]], 2.8, false);
        return [underPaint(shell.geo(8).translate(s * 1.6, 0, 0)), tag(duct.geo(8).translate(s * 1.6, 0, 0), 'dark'), radFace(duct.disc(zf - 0.2, 1, 8).translate(s * 1.6, 0, 0), 0, 0.07)];
      };
      const oil = new JetHull([[nz(Z(245)), 0.1, -0.42, -0.47, -0.45], [nz(Z(270)), 0.17, -0.42, -0.53, -0.46], [nz(Z(350)), 0.19, -0.42, -0.55, -0.46], [nz(Z(390)), 0.16, -0.42, -0.5, -0.45], [Z(430), 0.05, -0.42, -0.45, -0.43]], 3, false);
      const hb = E ? 0.29 : 0.34;
      const glassY = 0.33;
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows(E
            ? [[Z(45), 0], [Z(60), 0.13], [Z(80), 0.22], [Z(103), hb]]
            : [[nz(Z(45)), 0], [nz(Z(50)), 0.08], [nz(Z(66)), 0.2], [nz(Z(90)), 0.29], [nz(Z(112)), hb]], 0.01),
          ...[1, -1].flatMap(exh),
          // Sıkıştırıcı girişi (sol yan): E'de köşeli, F ve G'de yuvarlak dirsek
          E ? underPaint(new THREE.BoxGeometry(0.1, 0.13, 0.34).translate(H.sideX(0.75, 0.12) + 0.02, 0.12, 0.75)) : body([[0.7, 0.03], [0.82, 0.07], [1.02, 0.075], [1.08, 0.05]], 8, { x: H.sideX(0.85, 0.12) + 0.02, y: 0.12 }),
          tag(new THREE.BoxGeometry(0.075, 0.1, 0.02).translate(H.sideX(E ? 0.75 : 0.85, 0.12) + 0.02, 0.12, E ? 0.92 : 1.08), 'dark'),
          ...(G ? [1, -1].map((s) => body([[nz(0.95), 0.02], [nz(1.1), 0.075], [nz(1.3), 0.075], [nz(1.42), 0.02]], 8, { x: s * 0.24, y: 0.53, sy: 0.75, smooth: true })) : []),
          ...[1, -1].map((s) => tag(new THREE.CylinderGeometry(0.018, 0.018, 0.1, sg(5)).rotateX(Math.PI / 2).translate(s * 0.13, 0.46, nz(Z(170))), 'dark')),
          tag(H.patch(1, -0.1, -1.3, Math.PI / 2 - 0.72, Math.PI / 2 + 0.72, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[Z(587), 0.2, 0.64, glassY, 0.47], [Z(625), 0.285, 0.865, glassY, 0.56]],
            glass: [[Z(625), 0.285, 0.865, glassY, 0.56], [Z(800), 0.3, 0.865, glassY, 0.56], [Z(872), 0.26, 0.865, glassY, 0.56]],
            aft: [[Z(868), 0.24, 0.86, 0.5, 0.56], [Z(880), 0.22, 0.86, 0.5, 0.56]],
            frames: [Z(630), Z(655), Z(800)],
            posts: [[0.18, 0.5, Z(587)], [0.25, 0.85, Z(625)]],
            pilot: { z: -0.72, len: 1.3, h: 0.36, y: 0.46, w: 0.28 },
            p: 4,
            rails: [1.12],
          }),
          mastRod(0.82, -1.25, 1.33, -1.25),
          tag(rod(new THREE.Vector3(0, 1.33, -1.25), new THREE.Vector3(0, 1.48, Z(1622)), 0.005, 3), 'dark'),
          ...planWing(WR, { xh: 0.72, span: E ? [2.9, 4.62] : [2.9, 4.5] }),
          ...rowFlap(WR, 0.5, 2.85, 0.72),
          ...rad(1),
          ...rad(-1),
          underPaint(oil.geo(10)),
          tag(new THREE.BoxGeometry(0.2, 0.05, 0.02).translate(0, -0.47, nz(Z(262))), 'dark'),
          ...planWing(TR, { xh: 0.55, span: [0.2, 1.42], name: 'elevator' }),
          ...(E ? [1, -1].map((s) => tag(rod(new THREE.Vector3(s * 0.75, 0.81, -4.92), new THREE.Vector3(s * 0.12, 0.2, Z(1570)), 0.018, 4), 'dark')) : []),
          ...hingedFin(H, 
            [[0.45, Z(1460)], [0.685, Z(1495)], [0.94, Z(1530)], [1.23, Z(1578)], [1.42, Z(1610)], [1.51, Z(1628)]],
            [[0.21, Z(1725)], [0.345, Z(1810)], [0.45, Z(1822)], [0.647, Z(1815)], [0.987, Z(1800)], [1.376, Z(1760)], [1.536, Z(1695)]],
            Z(1692), 0.1, 0.035,
          ),
          ...fixedTailWheel(Z(1625), -0.06, 0.14, 0.08, 0.17, Z(1590)),
        ],
        props: [{ z: nz(Z(85)), r: 1.5, blades: 3 }],
        markZ: -2.77,
        markR: 0.46,
        tank: E ? undefined : [tankAt(-0.75, 0.3, 0, 0.75)],
        bombs: [bombAt(0, -0.75, 0.4, 1.3)],
        soot: [[0.4, -0.13, nz(Z(420)), 2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [WR[WR.length - 1][0] + 0.005, yAt(4.9), 0.0], kind: 'red' },
          { p: [-WR[WR.length - 1][0] - 0.005, yAt(4.9), 0.0], kind: 'green' },
          { p: [0, 0.5, Z(1825)], kind: 'white' },
        ],
      };
    }
    case 'fw190': {
      // Fw 190 A, üç görünüş çiziminden (plan 92,9, yan 85,4 piksel/m). Yuvarlak BMW 801 kaportası, önünde soğutma fanı ve
      // büyük göbek; kısa, kalın gövde, kabarık kapak, arkasında gövdeye inen metal bitiş. Düz kenarlı geniş kanat, uzun
      // açıklıklı takım iç kanattan iner ve içe toplanır. Kanatta dışa uzanan top namluları.
      const Z = (d: number) => (920.9 - d) / 85.4;
      const H = new JetHull(([
        [740, 0.5, 0.47, -0.47, 0], [760, 0.55, 0.585, -0.64, -0.03], [850, 0.57, 0.667, -0.667, 0], [955, 0.5, 0.56, -0.67, -0.05], [1090, 0.45, 0.5, -0.6, -0.05],
        [1180, 0.38, 0.47, -0.5, -0.03], [1300, 0.22, 0.27, -0.35, -0.02], [1412, 0.05, 0.15, -0.24, -0.04],
      ] as number[][]).map(([d, w, t, b, wy]) => [Z(d), w, t, b, wy] as JetSec), 2.15, true, 2.15);
      const yAt = (x: number) => -0.5 + (x - 0.55) * tanD(5.5);
      const WR: WingRow[] = ([[0.55, 1.06, 2.4, 0.36], [1.5, 0.95, 2.18, 0.3], [3.0, 0.77, 1.82, 0.22], [4.5, 0.6, 1.46, 0.15], [5.04, 0.52, 1.22, 0.1], [5.18, 0.38, 0.85, 0.06], [5.25, 0.16, 0.3, 0.02]] as number[][])
        .map(([x, le, c, t]) => [x, yAt(x), le, c, t]);
      const TR: WingRow[] = ([[0.08, -4.66, 0.87], [1.2, -4.72, 0.8], [1.6, -4.86, 0.6], [1.78, -5.02, 0.32], [1.82, -5.12, 0.12]] as number[][])
        .map(([x, le, c]) => [x, 0.14, le, c, 0.1 * (1 - 0.4 * x / 1.82)]);
      const lePt = (x: number, s: number) => { const r = rowAt(WR, x); return new THREE.Vector3(s * x, r[1], r[2]); };
      const gill = (s: number, a0: number, a1: number) => tag(H.patch(s, 1.9, 0.92, a0, a1, 0.006), 'dark');
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(Z(740), 1, 16), 'dark'),
          // Soğutma fanı: göbeğin gerisinde parlak halka ve palalar
          new THREE.TorusGeometry(0.44, 0.03, sg(4), sg(10)).translate(0, 0, Z(742)),
          spinnerRows([[2.75, 0], [2.58, 0.14], [2.35, 0.28], [2.14, 0.38]]),
          ...[1, -1].flatMap((s) => [gill(s, -0.08, -0.03), gill(s, -0.58, -0.53)]),
          ...stubRow(H, 4, Z(852), 0.14, -0.3, 0.05),
          tag(H.patch(1, -0.5, -2.05, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[Z(955), 0.2, 0.65, 0.35, 0.44], [Z(1000), 0.32, 0.93, 0.35, 0.55]],
            glass: [[Z(1000), 0.32, 0.93, 0.35, 0.55], [Z(1040), 0.34, 0.95, 0.35, 0.56], [Z(1090), 0.26, 0.74, 0.35, 0.52]],
            aft: [[Z(1085), 0.25, 0.74, 0.3, 0.5], [Z(1125), 0.2, 0.62, 0.3, 0.45], [Z(1180), 0.03, 0.48, 0.3, 0.36]],
            frames: [Z(1002), Z(1085)],
            posts: [[0.18, 0.55, Z(955)], [0.3, 0.9, Z(1000)]],
            pilot: { z: -1.45, len: 1.3, h: 0.36, y: 0.5, w: 0.3 },
            p: 2.5,
          }),
          mastRod(0.72, Z(1090), 0.98, Z(1093), 0.012),
          tag(rod(new THREE.Vector3(0, 0.98, Z(1093)), new THREE.Vector3(0, 1.3, Z(1388)), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.74, span: [2.8, 4.9] }),
          ...rowFlap(WR, 0.6, 2.75, 0.74),
          ...[1, -1].flatMap((s) => [2.32, 2.67].map((x) => {
            const q = lePt(x, s);
            return tag(rod(new THREE.Vector3(q.x, q.y, q.z - 0.08), new THREE.Vector3(q.x, q.y, q.z + 0.4), 0.018, 5), 'dark');
          })),
          ...[1, -1].map((s) => tag(new THREE.BoxGeometry(0.03, 0.05, 0.5).translate(s * 0.12, H.topY(1.7, 0.12) + 0.004, 1.7), 'dark')),
          ...planWing(TR, { xh: 0.6, span: [0.08, 1.7], name: 'elevator' }),
          ...hingedFin(H, 
            [[0.1, Z(1290)], [0.29, Z(1310)], [0.7, Z(1335)], [1.0, Z(1358)], [1.22, Z(1382)]],
            [[-0.24, Z(1420)], [-0.12, Z(1445)], [0.3, Z(1450)], [0.75, Z(1440)], [1.1, Z(1428)], [1.31, Z(1400)]],
            Z(1410), 0.11, 0.05,
          ),
          ...retractTailWheel(Z(1385), -0.375, 0.13, 0.08, -0.2, Z(1370)),
        ],
        props: [{ z: 2.27, r: 1.65, blades: 3 }],
        markZ: -2.9,
        markR: 0.4,
        tank: [tankAt(-0.95, 0.25, 0, 0.75)],
        bombs: [bombAt(0, -0.95, 0.2, 1.3)],
        soot: [[0.55, -0.3, 0.95, 2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [5.27, yAt(5.2), 0.02], kind: 'red' },
          { p: [-5.27, yAt(5.2), 0.02], kind: 'green' },
          { p: [0, 0.5, Z(1452)], kind: 'white' },
        ],
      };
    }
    case 'p51d': {
      // P-51D Mustang, üç görünüş çiziminden (74,5 piksel/m). Düz yanlı uzun burun, damla kapak, karın altında uzun radyatör
      // kanalı. Laminer kanat: düz kenarlar, köşeli uç, 5° yukarı. Köşeli kuyruk. Takım içe, kuyruk tekeri de toplanır.
      const Z = (d: number) => (316.5 - d) / 74.5;
      const H = new JetHull(([
        [140, 0.33, 0.28, -0.33, 0], [170, 0.39, 0.37, -0.58, -0.06], [200, 0.44, 0.44, -0.71, -0.1], [270, 0.47, 0.5, -0.81, -0.15], [340, 0.49, 0.54, -0.81, -0.15], [420, 0.48, 0.52, -0.81, -0.15],
        [510, 0.41, 0.55, -0.8, -0.15], [585, 0.35, 0.48, -0.72, -0.13], [630, 0.3, 0.5, -0.6, -0.08], [710, 0.2, 0.62, -0.42, 0.02], [775, 0.05, 0.4, -0.25, 0.06],
      ] as number[][]).map(([d, w, t, b, wy]) => [Z(d), w, t, b, wy] as JetSec), 2.5, true, 2.1);
      const yAt = (x: number) => -0.55 + (x - 0.45) * tanD(5);
      const WR: WingRow[] = ([[0.45, 0.34, 2.68, 0.42], [1.5, 0.26, 2.45, 0.33], [3.0, 0.12, 1.98, 0.24], [4.5, -0.02, 1.5, 0.16], [5.3, -0.12, 1.29, 0.11], [5.52, -0.16, 1.0, 0.08], [5.62, -0.24, 0.62, 0.045], [5.66, -0.35, 0.25, 0.015]] as number[][])
        .map(([x, le, c, t]) => [x, yAt(x), le, c, t]);
      const TR: WingRow[] = ([[0.1, -4.81, 1.22], [1.0, -5.09, 1.05], [1.7, -5.27, 0.76], [1.93, -5.36, 0.5], [2.0, -5.6, 0.2]] as number[][])
        .map(([x, le, c]) => [x, 0.28, le, c, 0.13 * (1 - 0.4 * x / 2)]);
      const scoop = new JetHull([[Z(385), 0.28, -0.7, -0.87, -0.8], [Z(390), 0.33, -0.7, -1.12, -0.9], [Z(440), 0.33, -0.7, -1.14, -0.9], [Z(520), 0.3, -0.62, -0.93, -0.78], [Z(590), 0.16, -0.5, -0.62, -0.56]], 3, false);
      const sd = new JetHull([[Z(388), 0.28, -0.82, -1.08, -0.94], [Z(415), 0.26, -0.84, -1.05, -0.94]], 2.6, false);
      const lePt = (x: number, s: number) => { const r = rowAt(WR, x); return new THREE.Vector3(s * x, r[1], r[2]); };
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[3.0, 0], [2.78, 0.17], [2.57, 0.26], [2.37, 0.315]]),
          ...stubRow(H, 6, 1.83, 0.17, 0.07),
          tag(H.patch(1, -0.7, -2.5, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[Z(340), 0.18, 0.55, 0.25, 0.36], [Z(375), 0.33, 0.8, 0.25, 0.42]],
            glass: [[Z(375), 0.33, 0.8, 0.25, 0.42], [Z(420), 0.37, 0.84, 0.25, 0.42], [Z(470), 0.33, 0.84, 0.25, 0.42], [Z(508), 0.13, 0.57, 0.38, 0.47]],
            aft: [[Z(503), 0.12, 0.57, 0.4, 0.47], [Z(515), 0.03, 0.55, 0.4, 0.47]],
            frames: [Z(376)],
            posts: [[0.18, 0.5, Z(340)], [0.31, 0.77, Z(375)]],
            pilot: { z: -1.65, len: 1.4, h: 0.36, y: 0.42, w: 0.3 },
          }),
          mastRod(0.46, Z(585), 1.04, Z(585), 0.012),
          tag(rod(new THREE.Vector3(0, 0.84, Z(452)), new THREE.Vector3(0, 1.5, Z(735)), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.8, span: [3.37, 5.45] }),
          ...rowFlap(WR, 0.55, 3.35, 0.76),
          ...[1, -1].flatMap((s) => [2.3, 2.55, 2.8].map((x) => {
            const q = lePt(x, s);
            return tag(new THREE.SphereGeometry(1, sg(4), sg(3)).scale(0.022, 0.022, 0.035).translate(q.x, q.y + 0.01, q.z - 0.004), 'dark');
          })),
          underPaint(scoop.geo(12)),
          tag(sd.geo(8), 'dark'),
          radFace(sd.disc(Z(415), 1, 8), 0, 0.08),
          ...planWing(TR, { xh: 0.7, span: [0.1, 1.85], name: 'elevator' }),
          ...hingedFin(H, 
            [[0.45, Z(690)], [0.64, Z(710)], [1.0, Z(722)], [1.58, Z(740)], [1.64, Z(746)]],
            [[-0.25, Z(785)], [-0.16, Z(812)], [0.1, Z(820)], [0.85, Z(808)], [1.62, Z(795)]],
            Z(772), 0.12, 0.06,
          ),
          ...retractTailWheel(Z(675), -0.67, 0.14, 0.08, -0.36, Z(660)),
        ],
        props: [{ z: 2.46, r: 1.71, blades: 4 }],
        markZ: -3.0,
        markR: 0.36,
        tank: mirror(2.5, (x) => tankAt(-0.82, -0.15, x, 0.85)),
        bombs: mirror(2.5, (x) => bombAt(x, -0.82, -0.1, 1.0)),
        soot: [[0.5, 0.07, 1.1, 2.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [5.67, yAt(5.6), -0.45], kind: 'red' },
          { p: [-5.67, yAt(5.6), -0.45], kind: 'green' },
          { p: [0, 1.0, Z(807)], kind: 'white' },
          { p: [1.2, yAt(1.2) - 0.2, 0.25], kind: 'landing' },
        ],
      };
    }
    case 'p47': {
      // P-47D "razorback", üç görünüş çiziminden (68 piksel/m; 12° yer açısı çizimde). Çok geniş yıldız motor kaportası, derin
      // karın (turbo kanalı), keskin sırt ve çerçeveli kapak; eliptik büyük kanat ve dört palalı büyük pervane. Kanatta
      // sekiz silah ağzı. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.38,0.559,0.53,-0.796,-0.204],[2.19,0.594,0.59,-1.029,-0.307],[1.82,0.652,0.706,-1.076,-0.284],[1.01,0.676,0.779,-1.179,-0.317],[0.79,0.676,0.79,-1.206,-0.33],[-0.53,0.662,0.853,-1.183,-0.303],[-0.97,0.653,0.882,-1.176,-0.291],[-1.85,0.622,0.882,-1.103,-0.258],[-2.52,0.586,0.632,-1.047,-0.338],[-2.73,0.57,0.626,-1.029,-0.332],[-4.21,0.411,0.588,-0.808,-0.23],[-5.82,0.212,0.485,-0.501,-0.101],[-6.56,0.136,0.338,-0.316,-0.053],[-7.12,0.092,0.235,-0.176,-0.012]] as JetSec[], 2.3, true, 1.95);
      const WR = [[0.55,-0.781,0.618,2.986,0.58],[0.75,-0.76,0.574,2.824,0.54],[3,-0.524,0.382,2.411,0.32],[5.2,-0.292,0.235,1.617,0.17],[5.85,-0.224,0.132,1.103,0.11],[6.15,-0.192,-0.206,0.397,0.05],[6.21,-0.186,-0.397,0.088,0.015]] as WingRow[];
      const TR = [[0.1,0.338,-6,1.5,0.148],[1.2,0.338,-6.28,1.32,0.121],[2,0.338,-6.55,0.95,0.101],[2.35,0.338,-6.8,0.5,0.092],[2.45,0.338,-7,0.18,0.09]] as WingRow[];
      const lePt = (x: number, s: number) => { const r = rowAt(WR, x); return new THREE.Vector3(s * x, r[1], r[2]); };
      return {
        solids: [
          H.geo(16, [false, true]),
          // Kaporta ağzı: ince halka, içeride koyu motor yüzü, küçük göbek
          tag(H.disc(2.38, 1, 16).translate(0, 0, -0.12), 'dark'),
          tag(new JetHull([[2.38, 0.509, 0.48000000000000004, -0.746, -0.204], [2.26, 0.49900000000000005, 0.47000000000000003, -0.736, -0.204]], 2.2, false).geo(16), 'dark'),
          new THREE.CylinderGeometry(0.42, 0.42, 0.12, sg(10)).rotateX(Math.PI / 2).translate(0, -0.03, 2.2399999999999998),
          spinnerRows([[3.0, 0], [2.86, 0.1], [2.66, 0.17], [2.4, 0.2]], 0),
          tag(H.patch(1, -0.603, -2.515, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[-0.529, 0.22, 0.873, 0.5760000000000001, 0.753], [-0.926, 0.31, 1.118, 0.5760000000000001, 0.8980000000000001]],
            glass: [[-0.926, 0.31, 1.118, 0.5760000000000001, 0.8980000000000001], [-1.412, 0.33, 1.118, 0.5760000000000001, 0.8980000000000001], [-2, 0.31, 1.088, 0.5760000000000001, 0.8680000000000001], [-2.515, 0.22, 0.647, 0.5760000000000001, 0.527]],
            aft: [[-2.471, 0.2, 0.647, 0.5760000000000001, 0.527], [-3.029, 0.04, 0.676, 0.5760000000000001, 0.5760000000000001]],
            frames: [-0.941, -1.324, -1.721, -2.118],
            posts: [[0.2, 0.853, -0.529], [0.29, 1.088, -0.926]],
            pilot: { z: -1.485, len: 1.4, h: 0.36, y: 0.656, w: 0.3 },
            p: 3,
          }),
          // Sırtta anten direği
          mastRod(0.588, -2.926, 1.735, -2.926, 0.016),
          tag(rod(new THREE.Vector3(0, 1.735, -2.926), new THREE.Vector3(0, 2.103, -7), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.74, span: [3.4, 5.7] }),
          ...rowFlap(WR, 0.75, 3.35, 0.74),
          ...[1, -1].flatMap((s) => [2.55, 2.85, 3.15, 3.45].map((x) => {
            const q = lePt(x, s);
            return tag(new THREE.SphereGeometry(1, sg(4), sg(3)).scale(0.024, 0.024, 0.05).translate(q.x, q.y + 0.01, q.z - 0.006), 'dark');
          })),
          ...planWing(TR, { xh: 0.68, span: [0.1, 2.15], name: 'elevator' }),
          ...hingedFin(H, [[0.338,-5.529],[0.485,-5.824],[1.441,-6.412],[1.853,-6.706],[2.088,-7]], [[-0.191,-7.221],[-0.103,-7.559],[0.118,-7.735],[1.074,-7.735],[1.735,-7.515],[2.103,-7.147]], -7.074, 0.16, 0.06),
          ...retractTailWheel(-6.015, -0.647, 0.18, 0.1, -0.324, -5.824),
        ],
        props: [{ z: 2.515, r: 1.85, blades: 4 }],
        markZ: -3.0,
        markR: 0.4,
        soot: [[0.55, -0.5, 0.7, 2.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.22, -0.18718191780206328, -0.441], kind: 'red' },
          { p: [-6.22, -0.18718191780206328, -0.441], kind: 'green' },
          { p: [0, 0.559, -7.765], kind: 'white' },
          { p: [4.0, -0.5184112353865515, 0.059], kind: 'landing' },
        ],
      };
    }
    case 'bf110': {
      // Bf 110 C, üç görünüş çiziminden (70 piksel/m). İnce uzun gövde, çok çerçeveli uzun kapak, burunda silah ağızları, uç plakası gibi iki dikey kuyruk. DB 601 motorları ince nacellerde, kanat ucu köşeli. Takım geriye nacelle içine, kuyruk tekeri sabit.
      const H = new JetHull([[4.54,0.052,0.102,-0.102,-0.008],[4.17,0.26,0.286,-0.286,-0.023],[3.17,0.43,0.5,-0.471,-0.024],[2.67,0.444,0.529,-0.531,-0.044],[2.31,0.454,0.471,-0.575,-0.094],[1.74,0.47,0.471,-0.643,-0.131],[-0.61,0.47,0.471,-0.643,-0.131],[-1.11,0.459,0.657,-0.643,-0.045],[-2.69,0.388,0.591,-0.571,-0.037],[-3.11,0.365,0.564,-0.6,-0.064],[-5.97,0.14,0.386,-0.312,0.009],[-6.94,0.05,0.243,-0.214,-0.004]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.4,-0.428,1.943,3.514,0.5],[0.5,-0.42,1.914,3.428,0.48],[2.6,-0.252,1.629,2.572,0.38],[5,-0.06,1.429,2.043,0.25],[7.5,0.14,1.171,1.428,0.13],[8.08,0.186,1.071,1.257,0.09],[8.14,0.191,0.886,0.857,0.02]] as WingRow[];
      const TR = [[0.08,0.257,-6.043,1.471,0.12],[0.15,0.257,-6.043,1.471,0.12],[2.2,0.257,-6.114,1.257,0.12],[2.3,0.257,-6.4,0.714,0.12]] as WingRow[];
      const NR = [[3.171,0.3,0.2,-0.44,-0.12],[2.6,0.44,0.24,-0.86,-0.28],[1.6,0.47,0.29,-1.08,-0.36],[0.171,0.42,0.21,-1.08,-0.38],[-0.971,0.25,0.07,-0.86,-0.38],[-1.686,0.04,-0.3,-0.56,-0.4]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, 0, 0),
        tag(pod.disc(3.171, 1, 12).translate(s * x, 0, 0), 'dark'),
        spinnerRows([[3.557,0],[3.386,0.16],[3.143,0.28]], -0.12, s * x),
        ...[],
        ...Array.from({ length: 6 }, (_, i) => tag(new THREE.CylinderGeometry(0.035, 0.05, 0.13, sg(5)).rotateZ(-s * Math.PI / 2).rotateY(s * 0.55).translate(s * (x + 0.3 + 0.02), -0.35, 2.671 - i * 0.17), 'dark')),
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 2.364, -0.614, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({ screen: [[2.671,0.196,0.529,0.21,0.409],[2.314,0.3168,0.843,0.21,0.612]], glass: [[2.314,0.3168,0.843,0.21,0.612],[2.1,0.33,0.857,0.21,0.62],[0.171,0.33,0.857,0.21,0.62],[-0.614,0.28,0.643,0.21,0.502]], aft: [[-0.574,0.258,0.633,0.21,0.502],[-0.754,0.168,0.613,0.21,0.502]], frames: [2.314,1.6,1.314,0.886,0.457,0.171], posts: [[0.176,0.489,2.671],[0.291,0.813,2.314]], pilot: { z: 1.814, len: 1.35, h: 0.36, y: 0.39, w: 0.3 }, p: 3.4, rails: [1.2] }),
          ...podAt(2.34),
          ...planWing(WR, { xh: 0.78, span: [4.7,7.9] }),
          ...rowFlap(WR, 0.55, 4.65, 0.76),
          mastRod(0.857, 0.957, 1.757, 0.957, 0.014),
          tag(rod(new THREE.Vector3(0, 1.757, 0.957), new THREE.Vector3(2.32, 1.186, -6.857), 0.004, 3), 'dark'),
          tag(rod(new THREE.Vector3(0, 1.757, 0.957), new THREE.Vector3(-2.32, 1.186, -6.857), 0.004, 3), 'dark'),
          ...[0.09, -0.09, 0.2, -0.2].map((x) => tag(rod(new THREE.Vector3(x, 0.171, 4.171), new THREE.Vector3(x, 0.143, 4.714), 0.012, 5), 'dark')),
          tag(rod(new THREE.Vector3(0, 0.5, -0.614), new THREE.Vector3(0, 0.571, -1.257), 0.015, 5), 'dark'),
          ...planWing(TR, { xh: 0.55, span: [0.15,2.2], name: 'elevator' }),
          ...hingedFin(H, [[-0.286,-6.614],[0.357,-6.143],[0.929,-6.4],[1.186,-6.829]], [[-0.286,-6.943],[-0.071,-7.257],[0.286,-7.4],[0.786,-7.286],[1.186,-6.943]], -6.943, 0.1, 0.05, 2.32, 'rudder'),
          ...hingedFin(H, [[-0.286,-6.614],[0.357,-6.143],[0.929,-6.4],[1.186,-6.829]], [[-0.286,-6.943],[-0.071,-7.257],[0.286,-7.4],[0.786,-7.286],[1.186,-6.943]], -6.943, 0.1, 0.05, -2.32, 'rudderR'),
          ...fixedTailWheel(-6.757, -0.643, 0.19, 0.1, -0.157, -6.571),
          
        ],
        props: [{ z: 3.343, x: 2.34, y: -0.12, r: 1.6, blades: 3 }, { z: 3.343, x: -2.34, y: -0.12, r: 1.6, blades: 3 }],
        markZ: -2.2,
        markR: 0.42,
        soot: [[2.8,-0.35,2.5,3]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [8.16, 0.191, 0.458], kind: 'red' },
          { p: [-8.16, 0.191, 0.458], kind: 'green' },
          { p: [0,0.286,-7], kind: 'white' },
        ],
      };
    }
    case 'me262':
    case 'me262u4': {
      // Me 262 A-1a, ölçüler üç görünüş çiziminden. Üçgen kesitli gövde (geniş alt, dar üst), sivri burun ve üstünde dört
      // MK 108 ağzı, yana açılan kanopi. Kanat kökte kalın, firar kenarı motorun içinde kırılır; hücum kenarı oklu.
      // Kanat altında yuvarlak Jumo 004 naselleri: küçük giriş ve içinde göbek, arkada koyu egzoz ve soğan biçimli koni.
      // A-1a/U4 (me262u4): aynı gövde; MK 108 ağızları yok, burun ucundan tek 50 mm MK 214 A'nın namlusu ~2,1 m taşar
      // (top 4,16 m; dipte kalın geri tepme kovanı, uçta silindir namlu freni). Fotoğraf: W.Nr. 170083 "V083".
      const u4 = key === 'me262u4';
      const H = new JetHull([
        [4.4, 0.01, 0.01, -0.02, 0], [4.25, 0.3, 0.18, -0.18, -0.04], [3.95, 0.4, 0.36, -0.3, -0.08], [3.29, 0.58, 0.48, -0.46, -0.16], [2.01, 0.79, 0.61, -0.57, -0.24],
        [0.38, 0.85, 0.63, -0.66, -0.3], [-1.2, 0.76, 0.55, -0.66, -0.3], [-2.65, 0.52, 0.42, -0.46, -0.16], [-3.87, 0.36, 0.36, -0.3, -0.04], [-5.08, 0.18, 0.27, -0.18, 0.02], [-6.3, 0.03, 0.07, -0.11, -0.02],
      ], 2.15, true, 1.6);
      const W: WingOpts = { x0: 1.85, z: 0.997, root: 1.757, y: -0.25, tipX: 6.24, tip: 0.86, sweep: 1.51, dihedral: 4.5, t: 0.22 };
      const T: WingOpts = { x0: 0.1, z: -4.52, root: 1.28, y: 0.72, tipX: 1.79, tip: 0.63, sweep: 0.79, dihedral: 0, t: 0.11 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const up = new THREE.Vector3(0, 1, 0);
      const NX = 2.25;
      const NY = -0.74;
      const nacelle = (sd: number): Geo[] => {
        const o = { x: sd * NX, y: NY };
        return [
          body([[1.9, 0.17], [2.15, 0.2], [2.25, 0.25], [2.22, 0.3], [2.1, 0.36], [1.75, 0.43], [1.2, 0.45], [0.3, 0.455], [-0.6, 0.44], [-1.2, 0.34], [-1.6, 0.22], [-1.72, 0.18]], 12, { ...o, smooth: true }),
          tag(body([[1.3, 0.14], [1.92, 0.175]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.14, sg(12)).translate(o.x, o.y, 1.3), 'dark'),
          tag(body([[2.12, 0.001], [2.0, 0.06], [1.75, 0.09], [1.3, 0.09]], 8, { ...o, smooth: true }), 'dark'),
          tag(body([[-1.72, 0.17], [-1.2, 0.15]], 12, o), 'dark'),
          tag(body([[-1.98, 0.001], [-1.8, 0.05], [-1.55, 0.1], [-1.2, 0.09]], 8, { ...o, smooth: true }), 'dark'),
        ];
      };
      return {
        solids: [
          H.geo(14),
          ...(u4
            ? [
              tag(body([[6.56, 0.03], [6.55, 0.064], [6.25, 0.064], [6.24, 0.044], [4.76, 0.052], [4.75, 0.078], [4.2, 0.082]], 10, { y: -0.005 }), 'dark'),
              tag(new THREE.CircleGeometry(0.03, sg(10)).translate(0, -0.005, 6.56), 'dark'),
              // Namlu freninin üstünde iki bilezik
              ...[6.33, 6.47].map((z) => tag(body([[z + 0.03, 0.064], [z + 0.03, 0.074], [z - 0.03, 0.074], [z - 0.03, 0.064]], 10, { y: -0.005 }), 'dark')),
            ]
            : [1, -1].flatMap((sd) => [[0.4, 3.45], [0.2, 3.45]].map(([y, z]) => portAt(sd * H.sideX(z, y), y, z, 0.03, 0.24)))),
          tag(H.patch(1, 0.45, -1.05, Math.PI / 2 - 0.34, Math.PI / 2 + 0.34, 0.006), 'dark'),
          // Kanopi gövdeye yayılır: yanları gövde yanlarının devamı (camın en geniş yeri gövdenin o yükseklikteki genişliğinde,
          // gövdenin içinden çıkar ve aynı eğimle yukarı devam eder); tepesi gövde sırtının ~0,2 m üstünde. Ön cam küt, arkada
          // sırta yumuşak inen kaplama. (Önce dar ve yüksek bir kabarcık, sonra sırta eklenen kaplamayla kule gibi duruyordu.)
          ...jetCanopy({
            screen: [[1.0, 0.3, 0.66, 0.2, 0.45], [0.5, 0.37, 0.8, 0.2, 0.45]],
            glass: [[0.5, 0.37, 0.8, 0.2, 0.45], [0.15, 0.37, 0.84, 0.2, 0.45], [-0.35, 0.32, 0.84, 0.2, 0.45], [-0.8, 0.28, 0.8, 0.2, 0.45], [-1.15, 0.25, 0.75, 0.2, 0.45]],
            aft: [[-1.1, 0.25, 0.76, 0.2, 0.45], [-1.5, 0.21, 0.69, 0.2, 0.44], [-2.0, 0.14, 0.6, 0.2, 0.42], [-2.4, 0.06, 0.52, 0.2, 0.4], [-2.6, 0.01, 0.47, 0.2, 0.38]],
            frames: [0.5, -0.75, -1.1],
            posts: [[0.25, 0.58, 0.98], [0.3, 0.74, 0.54]],
            pilot: { z: -0.15, len: 1.4, h: 0.34, y: 0.5, w: 0.3 },
            p: 1.9,
          }),
          // İç kanat tek parça (kalın kök, firar kenarı kırılır); dışında flap ve kanatçık, uç yuvarlak
          ...[1, -1].map((sd) => airfoilPart([
            { le: new THREE.Vector3(sd * 0.4, -0.37, 1.5), c: 2.9, t: 0.32 },
            { le: new THREE.Vector3(sd * 0.88, -0.33, 1.33), c: 2.58, t: 0.3 },
            { le: new THREE.Vector3(sd * W.x0, W.y, W.z), c: W.root, t: W.t },
          ], up, 0, 1)),
          ...controlWing(W, 0.75, [[0, 0.47, 'flap'], [0.47, 0.485, null], [0.485, 0.95, 'aileron'], [0.95, 1, null]], 3),
          ...nacelle(1),
          ...nacelle(-1),
          ...controlWing(T, 0.7, [[0, 0.96, 'elevator'], [0.96, 1, null]], 3),
          ...jetFin([[0.1, -3.62, 2.69], [0.36, -3.93, 2.36], [0.8, -4.47, 1.78], [1.3, -4.99, 1.19], [1.75, -5.42, 0.72], [1.9, -5.56, 0.55], [1.97, -5.76, 0.27]], 0.14, 0.72, 1, 4),
          body([[-4.35, 0.01], [-4.7, 0.07], [-5.6, 0.07], [-6.1, 0.01]], 8, { y: 0.72, sy: 0.7, smooth: true }),
        ],
        props: [],
        markZ: -2.6,
        lights: [
          { p: [W.tipX + 0.17, tipY, W.z - W.sweep - W.tip * 0.4], kind: 'red' },
          { p: [-W.tipX - 0.17, tipY, W.z - W.sweep - W.tip * 0.4], kind: 'green' },
          { p: [0, 1.5, -6.12], kind: 'white' },
          { p: [1.4, -0.46, 0.9], kind: 'landing' },
        ],
      };
    }
    case 'kikka': {
      // Nakajima Kikka: kamuya açık üç görünüş çizimi yok. Ölçüler belgelenmiş değerlerden (boy 9,25 m, açıklık 10 m, kanat
      // alanı 13,2 m²) ve yandan, üstten, önden, arkadan görüntülerin oranlarından (yan görüntülerde yakın nacelle perspektif
      // düzeltmesiyle; üstten görüntü arkadan eğik çekilmiş, boyuna ölçüler yan görüntüden). Gövde Me 262 gibi üçgen kesitli
      // (geniş alt, dar sırt) ama daha küçük; kanat düz, uçlara doğru daralır, uçlar yuvarlak. Kanat altında iki Ne-20: büyük
      // girişli, şişkin nacelleler. Kanopi kafesli (ortada boyuna çubuk), arkası sırta iner. Burun yanlarında planlanan iki
      // 30 mm topun ağzı. Takım: ana bacaklar Sıfır'ınki (içe toplanır), küçük burun tekeri.
      const H = new JetHull([
        [4.1, 0.01, 0.0, -0.04, -0.02], [3.98, 0.13, 0.12, -0.17, -0.05], [3.815, 0.22, 0.2, -0.285, -0.08], [3.53, 0.31, 0.313, -0.37, -0.12],
        [2.96, 0.44, 0.427, -0.455, -0.18], [2.39, 0.51, 0.495, -0.5, -0.22], [1.82, 0.545, 0.53, -0.53, -0.25], [0.68, 0.56, 0.57, -0.57, -0.27],
        [-0.68, 0.56, 0.56, -0.6, -0.28], [-1.59, 0.52, 0.56, -0.52, -0.26], [-2.73, 0.36, 0.52, -0.455, -0.2], [-3.87, 0.2, 0.5, -0.37, -0.1],
        [-4.78, 0.09, 0.47, -0.285, 0.03], [-5.15, 0.02, 0.45, -0.23, 0.08],
      ], 2.4, true, 1.6);
      const W: WingOpts = { x0: 0.5, z: 0.665, root: 2.0, y: -0.38, tipX: 5.0, tip: 0.5, sweep: 0.7, dihedral: 2.5, t: 0.24 };
      const T: WingOpts = { x0: 0.12, z: -3.58, root: 1.45, y: 0.455, tipX: 2.15, tip: 0.8, sweep: 0.45, dihedral: 0, t: 0.13 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const up = new THREE.Vector3(0, 1, 0);
      const NX = 2.05;
      const NY = -0.58;
      const nacelle = (sd: number): Geo[] => {
        const o = { x: sd * NX, y: NY };
        return [
          body([[1.67, 0.25], [1.69, 0.28], [1.66, 0.33], [1.55, 0.37], [1.35, 0.4], [1.0, 0.415], [0.5, 0.42], [0.0, 0.415], [-0.6, 0.39], [-1.0, 0.335], [-1.2, 0.295], [-1.24, 0.285]], 12, { ...o, smooth: true }),
          tag(body([[1.1, 0.2], [1.68, 0.245]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.2, sg(12)).translate(o.x, o.y, 1.1), 'dark'),
          // Giriş göbeği (Ne-20'nin önündeki koni) boyalı
          body([[1.6, 0.001], [1.5, 0.06], [1.32, 0.095], [1.1, 0.095]], 8, { ...o, smooth: true }),
          tag(body([[-1.24, 0.275], [-0.95, 0.25]], 12, o), 'dark'),
          tag(body([[-1.52, 0.001], [-1.42, 0.06], [-1.26, 0.12], [-1.0, 0.12]], 8, { ...o, smooth: true }), 'dark'),
        ];
      };
      return {
        solids: [
          H.geo(14),
          ...[1, -1].map((sd) => portAt(sd * H.sideX(3.25, 0.1), 0.1, 3.25, 0.035, 0.22)),
          ...jetCanopy({
            screen: [[0.86, 0.26, 0.6, 0.25, 0.45], [0.49, 0.32, 0.82, 0.25, 0.47]],
            glass: [[0.49, 0.32, 0.82, 0.25, 0.47], [0.2, 0.33, 0.84, 0.25, 0.47], [-0.2, 0.32, 0.84, 0.25, 0.47], [-0.5, 0.29, 0.81, 0.25, 0.47]],
            aft: [[-0.47, 0.29, 0.81, 0.25, 0.47], [-0.75, 0.24, 0.73, 0.25, 0.46], [-1.0, 0.15, 0.64, 0.25, 0.45], [-1.12, 0.05, 0.59, 0.25, 0.45], [-1.18, 0.01, 0.575, 0.25, 0.45]],
            frames: [0.45, -0.15, -0.47],
            posts: [[0.225, 0.53, 0.84], [0.224, 0.72, 0.5]],
            pilot: { z: 0.05, len: 1.2, h: 0.32, y: 0.45, w: 0.28 },
            p: 1.9,
            rails: [Math.PI / 2],
          }),
          // Kanat kökü gövdenin içinden başlar (kesişme yeri açık kalmasın)
          ...[1, -1].map((sd) => airfoilPart([
            { le: new THREE.Vector3(sd * 0.2, W.y - 0.01, W.z + 0.05), c: 2.1, t: 0.25 },
            { le: new THREE.Vector3(sd * W.x0, W.y, W.z), c: W.root, t: W.t },
          ], up, 0, 1)),
          ...controlWing(W, 0.75, [[0, 0.318, 'flap'], [0.318, 0.45, null], [0.45, 0.95, 'aileron'], [0.95, 1, null]], 3),
          ...nacelle(1),
          ...nacelle(-1),
          ...controlWing(T, 0.7, [[0, 0.95, 'elevator'], [0.95, 1, null]], 3),
          ...jetFin([[0.3, -3.8, 1.33], [0.5, -3.93, 1.2], [0.85, -4.17, 0.96], [1.2, -4.41, 0.72], [1.42, -4.57, 0.56], [1.5, -4.72, 0.4]], 0.13, 0.68, 1, 4),
        ],
        props: [],
        markZ: -1.83,
        markR: 0.38,
        lights: [
          { p: [W.tipX + 0.04, tipY, W.z - W.sweep - W.tip * 0.4], kind: 'red' },
          { p: [-W.tipX - 0.04, tipY, W.z - W.sweep - W.tip * 0.4], kind: 'green' },
          { p: [0, 1.25, -5.14], kind: 'white' },
          { p: [1.1, W.y - 0.12, 0.55], kind: 'landing' },
        ],
      };
    }
    case 'mig15':
    // Doğu Almanya'nın MiG-15bis'i (mig15ddr): aynı model, arması gölgelendiricide (liveries.ts MODEL_NATION)
    case 'mig15ddr': {
      // Hareketli yüzeyler (eklem, menteşe ekseninde döner): kanadın firar kenarında içte flap, dışta kanatçık (%25
      // veter); yatay kuyrukta irtifa dümeni, dikey kuyrukta istikamet dümeni (%30). Hava frenleri ve katlanır iniş
      // takımı cached()'te (gövde yüzeyine göre). Işıklar: kanat uçlarında seyir lambaları (sol kırmızı, sağ yeşil),
      // dümen firar kenarında beyaz kuyruk lambası, sol kanat altında iniş farı (MiG-15bis).
      const W: WingOpts = { x0: 0.65, z: 1.4, root: 3.3, y: -0.1, tipX: 5.04, tip: 1.6, sweep: 3.0, dihedral: -2, t: 0.3 };
      const T: WingOpts = { x0: 0.05, z: -4.35, root: 1.2, y: 2.3, tipX: 1.7, tip: 0.6, sweep: 1.0, dihedral: 0, t: 0.1 };
      const F: Fin = { y0: 0.5, z0: -2.4, h: 2.4, root: 2.8, tip: 1.2, sweep: 2.4, t: 0.15 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const lightsMig: ModelDef['lights'] = [
        { p: [W.tipX + 0.04, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
        { p: [-W.tipX - 0.04, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
        { p: [0, F.y0 - 0.25 + (F.h + 0.25) * 0.85, F.z0 - F.sweep * 0.85 - (F.root + (F.tip - F.root) * 0.85) + 0.04], kind: 'white' },
        { p: [1.9, W.y - 0.3, 0.25], kind: 'landing' },
      ];
      if (glbMig && DETAIL) {
        // Blender denemesi: gövde, kanat, kuyruk ve kanopi glb'den; kanopi ve dikey kuyruk kayıtları (pilot, arma) elle
        canopySink.push({ z: 2.2, len: 1.6, h: 0.46, y: 0.72, w: 0.42, bubble: true });
        const chordMid = (F.root + F.tip) / 2;
        finSink.push({ x: 0, yTop: F.y0 + F.h, yRoot: F.y0, zTop: F.z0 - F.sweep - F.tip * 0.35, zMid: F.z0 - F.sweep * 0.5 - chordMid * 0.5, chordMid });
        const solids = glbMig.map((p) => {
          const g = p.geo.clone();
          if (p.part !== 'body') tag(g, p.part as 'glass' | 'dark');
          if (p.joint) g.userData.joint = p.joint;
          return g;
        });
        return { solids: [...migWells(), ...solids], props: [], noFuselageMark: true, tank: mirror(2.6, (x) => tankAt(-0.4, 0.6, x, 0.85)), lights: lightsMig };
      }
      return {
        solids: [
          ...migFuselage(),
          canopy(2.2, 1.6, 0.46, 0.72, 0.42, true),
          // Kanat: kökten (gövde içinden) flap, arada kısa sabit parça, kanatçık, uç; firar kenarının arka %25'i hareketli
          ...controlWing(W, 0.75, [[-0.1, 0.46, 'flap'], [0.46, 0.48, null], [0.48, 0.96, 'aileron'], [0.96, 1, null]]),
          ...controlFin(F, 0.7, 0.1, 0.93),
          ...controlWing(T, 0.7, [[0, 0.96, 'elevator'], [0.96, 1, null]]),
        ],
        props: [],
        // Sovyet MiG-15'te gövdede yıldız yok, yalnız dikey kuyrukta ve kanatlarda (fotoğraflar); Doğu Alman baklavası da gövdede yok
        noFuselageMark: true,
        tank: mirror(2.6, (x) => tankAt(-0.4, 0.6, x, 0.85)),
        lights: [
          { p: [W.tipX + 0.04, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.04, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, F.y0 - 0.25 + (F.h + 0.25) * 0.85, F.z0 - F.sweep * 0.85 - (F.root + (F.tip - F.root) * 0.85) + 0.04], kind: 'white' },
          { p: [1.9, W.y - 0.3, 0.25], kind: 'landing' },
        ],
      };
    }
    case 'f84': {
      // F-84G, ölçüler üç görünüş çiziminden. Uzun, neredeyse silindirik gövde, kalın dudaklı yuvarlak burun girişi ve
      // içinde yatay ayırıcı, burun üstünde dört silah ağzı. Düz kanat, uçlarında sabit tanklar (F-84G neredeyse hep
      // tanklı uçtu; bu yüzden gövdenin parçası, yük seçimi görüntüyü değiştirmez). Egzoz önünde karın hafif şişkin,
      // yatay kuyruk dikey kuyruğun üstünde, yuvarlak tepeli dikey kuyruk. Hava freni karında tek kapak.
      const H = new JetHull([
        [4.85, 0.28, 0.33, -0.23, 0.05], [5.06, 0.3, 0.355, -0.25, 0.05], [5.15, 0.32, 0.375, -0.27, 0.05], [5.2, 0.345, 0.405, -0.295, 0.05],
        [5.19, 0.375, 0.44, -0.32, 0.05], [5.1, 0.395, 0.47, -0.345, 0.05], [4.87, 0.43, 0.5, -0.37, 0.04], [3.78, 0.575, 0.65, -0.6, -0.02],
        [2.98, 0.66, 0.77, -0.7, -0.05], [1.14, 0.71, 0.84, -0.79, -0.08], [-0.55, 0.7, 0.81, -0.83, -0.1], [-2.02, 0.63, 0.72, -0.585, -0.02],
        [-3.86, 0.45, 0.62, -0.34, 0.08], [-4.8, 0.38, 0.53, -0.415, 0.06], [-6.03, 0.36, 0.415, -0.48, -0.03], [-6.5, 0.31, 0.385, -0.35, 0.02], [-6.61, 0.295, 0.37, -0.32, 0.02],
      ], 2.1);
      const W: WingOpts = { x0: 0.7, z: 1.125, root: 2.81, y: -0.25, tipX: 5.55, tip: 1.7, sweep: 0.55, dihedral: 5, t: 0.33 };
      const T: WingOpts = { x0: 0.06, z: -4.72, root: 1.25, y: 0.78, tipX: 2.34, tip: 0.73, sweep: 0.36, dihedral: 0, t: 0.13 };
      const tank = (s: number) => body([[1.93, 0.001], [1.8, 0.21], [1.52, 0.31], [1.05, 0.38], [0.2, 0.415], [-0.55, 0.4], [-1.5, 0.28], [-2.25, 0.13], [-2.61, 0.02]], 9, { x: s * 5.97, y: 0.22, smooth: true });
      const duct = new JetHull([[4.86, 0.27, 0.32, -0.22, 0.05], [4.1, 0.25, 0.3, -0.2, 0.05]], 2.05, false);
      const pipe = new JetHull([[-6.6, 0.275, 0.35, -0.3, 0.02], [-6.05, 0.25, 0.32, -0.27, 0.02]], 2.05, false);
      return {
        solids: [
          H.geo(12),
          tag(duct.geo(12), 'dark'),
          tag(duct.disc(4.1, 1, 12), 'dark'),
          tag(pipe.geo(12), 'dark'),
          tag(pipe.disc(-6.05, -1, 12), 'dark'),
          tag(new THREE.ConeGeometry(0.12, 0.3, sg(10)).rotateX(-Math.PI / 2).translate(0, 0.02, -6.2), 'dark'),
          // Girişin ortasında yatay ayırıcı; burun üstünde dört silah ağzı; gövde yanında soğutma ağızları
          new THREE.BoxGeometry(0.56, 0.03, 0.62).translate(0, -0.02, 4.72),
          ...mirror(1, (s) => portAt(s * 0.27, H.topY(4.98, 0.27), 4.98, 0.03, 0.16)),
          ...mirror(1, (s) => portAt(s * 0.41, H.topY(4.68, 0.41), 4.68, 0.03, 0.16)),
          ...[1, -1].map((s) => tag(H.patch(s, 1.55, 1.2, -0.62, -0.42, 0.006), 'dark')),
          // Kokpit: gövde üstü koyu tekne
          tag(H.patch(1, 2.15, 0.85, Math.PI / 2 - 0.42, Math.PI / 2 + 0.42, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[2.98, 0.25, 0.8, 0.5, 0.78], [2.23, 0.4, 1.2, 0.5, 0.84]],
            glass: [[2.23, 0.4, 1.2, 0.5, 0.84], [1.8, 0.43, 1.29, 0.5, 0.86], [1.2, 0.42, 1.27, 0.5, 0.86], [0.95, 0.38, 1.17, 0.5, 0.86], [0.5, 0.29, 1.05, 0.5, 0.86], [0.15, 0.2, 0.96, 0.5, 0.86]],
            aft: [[0.2, 0.21, 0.975, 0.5, 0.86], [-0.1, 0.13, 0.9, 0.5, 0.82], [-0.4, 0.03, 0.8, 0.5, 0.76]],
            frames: [2.23, 0.95, 0.2],
            posts: [[0.17, 0.82, 2.95], [0.27, 1.14, 2.25]],
            pilot: { z: 1.62, len: 1.7, h: 0.42, y: 0.9, w: 0.42 },
          }),
          // Kanat: uç tankın içine girer; firar kenarında flap ve kanatçık
          ...controlWing(W, 0.72, [[-0.1, 0.44, 'flap'], [0.44, 0.46, null], [0.46, 0.98, 'aileron'], [0.98, 1.05, null]]),
          ...joint('ucTank', [0, 0, 0], [
            tank(1), tank(-1),
            ...[1, -1].flatMap((s) => [new THREE.BoxGeometry(0.34, 0.012, 0.36).translate(s * 5.97, 0.22, -2.4), new THREE.BoxGeometry(0.012, 0.34, 0.36).translate(s * 5.97, 0.22, -2.4)]),
          ], true),
          ...controlWing(T, 0.68, [[0, 0.96, 'elevator'], [0.96, 1, null]], 1),
          ...jetFin([[0.49, -3.95, 2.6], [0.6, -4.2, 2.33], [0.7, -4.42, 2.09], [1.03, -4.72, 1.75], [1.64, -5.06, 1.34], [2.3, -5.38, 0.88], [2.54, -5.54, 0.61], [2.6, -5.62, 0.45], [2.65, -5.74, 0.2]], 0.14, 0.72, 2, 5),
          // Yatay kuyruğun dikey kuyruktaki kaportası
          body([[-4.6, 0.01], [-4.85, 0.1], [-5.6, 0.11], [-6.05, 0.02]], 8, { y: 0.78, sy: 0.6, smooth: true }),
          // Hava freni: karında, ön kenarından menteşeli, firar kenarı aşağı iner
          tag(H.patch(1, 1.08, 0.37, -Math.PI / 2 - 0.62, -Math.PI / 2 + 0.62, 0.004), 'dark'),
          ...joint('airbrakeL', H.pt(1.1, -Math.PI / 2, 0.02), [H.patch(1, 1.1, 0.35, -Math.PI / 2 - 0.65, -Math.PI / 2 + 0.65, 0.012, -0.012)], false, [1, 0, 0]),
        ],
        props: [],
        markZ: -3.7,
        lights: [
          { p: [6.39, 0.22, 0.2], kind: 'red' },
          { p: [-6.39, 0.22, 0.2], kind: 'green' },
          { p: [0, 2.2, -6.28], kind: 'white' },
          { p: [-1.35, -0.42, 0.75], kind: 'landing' },
        ],
      };
    }
    // ================================================================ Taarruz
    case 'il2': {
      // Il-2 Şturmovik, üç görünüş çiziminden (79 piksel/m). Zırhlı, sivri burun; üstünde hava girişi ve yanlarda altı egzoz. Tek kişilik kapak, gerisinde kaplamalı sırt. Geniş, sivrilen kanat, altında takım kaportaları; takım geriye toplanır, tekerleğin yarısı dışarıda kalır.
      const H = new JetHull([[2.54,0.38,0.291,-0.343,-0.051],[1.81,0.519,0.466,-0.657,-0.141],[1.11,0.568,0.633,-0.736,-0.106],[0.67,0.599,0.664,-0.785,-0.119],[-0.34,0.595,0.734,-0.694,-0.037],[-1.86,0.539,0.688,-0.557,0.016],[-2.88,0.506,0.633,-0.546,-0.004],[-4.14,0.506,0.582,-0.532,-0.02],[-5.85,0.338,0.544,-0.361,0.055],[-7.31,0.126,0.353,-0.097,0.11],[-8.45,0.013,0.101,0.076,0.088]] as JetSec[], 2.4, true, 2.2);
      const WR = [[0.42,-0.56,0.858,4.114,0.56],[0.55,-0.55,0.82,3.949,0.54],[1,-0.516,0.795,3.506,0.5],[2.1,-0.434,0.732,3.165,0.42],[4,-0.291,0.263,2.544,0.27],[5.5,-0.179,-0.154,1.962,0.16],[6.4,-0.111,-0.42,1.443,0.1],[7,-0.066,-0.724,0.76,0.05],[7.3,-0.044,-1.104,0.063,0.012]] as WingRow[];
      const TR = [[0.1,0.165,-5.471,2.848,0.148],[0.4,0.165,-5.559,2.697,0.14],[1,0.165,-5.977,2.19,0.126],[1.8,0.165,-6.547,1.392,0.106],[2.3,0.165,-6.927,0.632,0.094],[2.47,0.165,-7.243,0.063,0.09]] as WingRow[];
      return {
        solids: [
          H.geo(14, [true, true]),
          
          spinnerRows([[3.2,0],[3,0.14],[2.75,0.24],[2.56,0.29]], 0),
          ...stubRow(H, 6, 1.997, 0.2, 0.165, 0.04),
          tag(H.patch(1, -0.547, -1.99, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.344,0.208,0.734,0.36,0.587],[-0.597,0.33599999999999997,1.089,0.36,0.815]], glass: [[-0.597,0.33599999999999997,1.089,0.36,0.815],[-0.787,0.35,1.089,0.36,0.815],[-1.42,0.38,1.089,0.36,0.815],[-1.99,0.32,1.025,0.36,0.78]], aft: [[-1.95,0.294,1.015,0.36,0.78],[-2.813,0.24,0.759,0.36,0.633],[-4.142,0.04,0.582,0.36,0.536]], frames: [-0.597,-0.787,-1.382,-1.99], posts: [[0.187,0.694,-0.344],[0.309,1.059,-0.597]], pilot: { z: -1.104, len: 1.35, h: 0.36, y: 0.54, w: 0.3 }, p: 3.4, rails: [1.2] }),
          mastRod(0.987, -1.927, 1.392, -1.927, 0.012),
          tag(rod(new THREE.Vector3(0, 1.392, -1.927), new THREE.Vector3(0, 1.899, -7.053), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.74, span: [3.8,6.7] }),
          ...rowFlap(WR, 0.6, 3.75, 0.76),
          
          ...[1, -1].flatMap((s) => [[2.67,0.85],[0.82,0.55]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          underPaint(body([[-1.059, 0.05], [-0.409, 0.27], [0.591, 0.3], [0.991, 0.1]], 10, { x: 1.75, y: -0.82, sy: 0.85, smooth: true })),
          underPaint(body([[-1.059, 0.05], [-0.409, 0.27], [0.591, 0.3], [0.991, 0.1]], 10, { x: -1.75, y: -0.82, sy: 0.85, smooth: true })),
          // Burun üstü hava girişi
          tag(new THREE.BoxGeometry(0.24, 0.07, 0.03).translate(0, 0.228, 2.466), 'dark'),
          
          ...planWing(TR, { xh: 0.6, span: [0.4,2.2], name: 'elevator' }),
          ...hingedFin(H, [[0.354,-5.408],[0.544,-5.851],[1.873,-6.927],[2.025,-7.243]], [[-0.025,-7.686],[0.076,-8.446],[0.228,-8.319],[1.494,-7.939],[1.937,-7.686],[2.025,-7.306]], -7.243, 0.14, 0.05),
          ...fixedTailWheel(-7.977, -0.304, 0.21, 0.1, 0, -7.876),
        ],
        props: [{ z: 2.668, y: 0, r: 1.8, blades: 3 }],
        markZ: -3.4,
        markR: 0.38,
        soot: [[0.42,0.165,2.124,2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.32, -0.044, -1.136], kind: 'red' },
          { p: [-7.32, -0.044, -1.136], kind: 'green' },
          { p: [0, 0.076, -8.466], kind: 'white' },
        ],
      };
    }
    case 'ju87b': {
      // Ju 87 B Stuka, üç görünüş çiziminden (81 piksel/m). Ters martı kanat, sabit takım ve teker tulumları, çene radyatörü, uzun çerçeveli kapak ve arkada nişancının tüfeği. Yatay kuyruk altından destekli. Kanat altında açılan pike frenleri.
      const H = new JetHull([[2.32,0.34,0.309,-0.31,-0.025],[1.95,0.5,0.393,-0.494,-0.086],[1.4,0.5,0.518,-0.597,-0.084],[0.96,0.5,0.577,-0.679,-0.101],[0.22,0.46,0.68,-0.765,-0.1],[-0.21,0.447,0.741,-0.781,-0.081],[-0.77,0.431,0.736,-0.802,-0.094],[-2.86,0.37,0.716,-0.642,-0.017],[-4.22,0.28,0.527,-0.432,0.009],[-5.46,0.193,0.494,-0.308,0.061],[-6.69,0.108,0.346,-0.185,0.059],[-7.99,0.02,0.123,0.062,0.09]] as JetSec[], 2.6, true, 2.3);
      const WR = [[0.6,-0.38,0.222,3.358,0.54],[1.5,-0.6,0.198,3.025,0.5],[3,-0.35,0.074,2.691,0.36],[5,-0.017,-0.049,1.951,0.22],[6.5,0.233,-0.173,1.148,0.13],[6.85,0.292,-0.272,0.74,0.08],[6.9,0.3,-0.457,0.494,0.02]] as WingRow[];
      const TR = [[0.08,0.593,-6.383,1.024,0.13],[0.15,0.593,-6.383,1.024,0.13],[2.3,0.593,-6.383,1.024,0.13],[2.42,0.593,-6.568,0.679,0.13],[2.45,0.593,-6.753,0.247,0.13]] as WingRow[];
      return {
        solids: [
          H.geo(14, [true, true]),
          
          spinnerRows([[3,0],[2.85,0.18],[2.6,0.33],[2.35,0.38]], 0),
          ...stubRow(H, 6, 2.136, 0.21, -0.16, 0.045),
          tag(H.patch(1, -0.469, -2.864, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.21,0.185,0.802,0.43,0.656],[-0.519,0.2976,1.086,0.43,0.845]], glass: [[-0.519,0.2976,1.086,0.43,0.845],[-0.765,0.31,1.086,0.43,0.845],[-2,0.33,1.086,0.43,0.845],[-2.617,0.32,1.086,0.43,0.845],[-2.864,0.18,0.704,0.43,0.635]], aft: [[-2.824,0.166,0.694,0.43,0.635],[-3.004,0.108,0.674,0.43,0.635]], frames: [-0.519,-1.074,-1.383,-1.691,-2.062,-2.617], posts: [[0.167,0.762,-0.21],[0.274,1.056,-0.519]], pilot: { z: -1.074, len: 1.35, h: 0.36, y: 0.61, w: 0.3 }, p: 3.2, rails: [1.2,0.5] }),
          mastRod(1.049, -1.84, 1.914, -1.84, 0.018),
          tag(rod(new THREE.Vector3(0, 1.914, -1.84), new THREE.Vector3(0, 1.951, -7.37), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.8, span: [4,6.5] }),
          ...rowFlap(WR, 0.6, 3.95, 0.78),
          
          ...[1, -1].flatMap((s) => [[2.45,0.1]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          // Çene radyatörü
          underPaint(new JetHull([[1.951, 0.36, -0.4, -0.72, -0.56], [1.765, 0.42, -0.4, -1.02, -0.68], [0.988, 0.42, -0.5, -1.05, -0.72], [0.654, 0.3, -0.6, -0.72, -0.66]], 3.2, false).geo(10)),
          tag(new JetHull([[1.951, 0.32, -0.45, -0.68, -0.56], [1.642, 0.3, -0.46, -0.66, -0.56]], 2.6, false).geo(8), 'dark'),
          radFace(new JetHull([[1.951, 0.32, -0.45, -0.68, -0.56], [1.642, 0.3, -0.46, -0.66, -0.56]], 2.6, false).disc(1.642, 1, 8), 0, 0.08),
          // Sabit takım: üst kaporta, tulum, tekerlek; kuyruk destekleri; nişancı tüfeği
          ...[1, -1].flatMap((s) => [
            new JetHull([[0.654, 0.03, -1.92, -1.99, -1.96], [0.407, 0.16, -1.6, -2.1, -1.85], [-0.148, 0.2, -1.45, -2.1, -1.78], [-0.765, 0.12, -1.7, -1.95, -1.82], [-1.012, 0.02, -1.8, -1.86, -1.83]], 2.3, false).geo(10).translate(s * 1.46, 0, 0),
            legFairing(s * 1.46, [[0.222, -0.72], [-0.519, -0.72], [-0.765, -1.8], [0.407, -1.8]]).translate(-s * 1.46, 0, 0).scale(4, 1, 1).translate(s * 1.46, 0, 0),
            ...wheelParts(0.4, 0.18, s * 1.46, -1.91, 0.136).map((g) => tag(g, 'dark')),
            tag(rod(new THREE.Vector3(s * 0.08, -0.123, -6.321), new THREE.Vector3(s * 1.0, 0.568, -6.691), 0.016, 4), 'dark'),
            ...joint(s > 0 ? 'airbrakeL' : 'airbrakeR', [s * 3.4 * 1, -0.453, 0.2], [tag(new THREE.BoxGeometry(1.5, 0.02, 0.22).translate(s * 3.4 * 1, -0.453, 0.09), 'dark')], false, [s, 0, 0]),
          ]),
          tag(rod(new THREE.Vector3(0, 0.704, -2.864), new THREE.Vector3(0, 0.864, -3.481), 0.016, 5), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.15,2.3], name: 'elevator' }),
          ...hingedFin(H, [[0.247,-5.704],[0.617,-5.889],[0.716,-6.136],[1.914,-6.753],[1.951,-7.309]], [[-0.247,-6.691],[0.062,-7.988],[0.123,-8.025],[1.605,-7.988],[1.914,-7.864],[1.938,-7.432]], -7.37, 0.16, 0.08),
          ...fixedTailWheel(-7.185, -0.531, 0.14, 0.08, -0.247, -7.037),
        ],
        props: [{ z: 2.444, y: 0, r: 1.7, blades: 3 }],
        // Haç arka kabinle kuyruğun ortasında (kodlar iki yanında); eskiden kabinin hemen altındaydı
        markZ: -4.2,
        markR: 0.42,
        soot: [[0.5,-0.16,1.6,2.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.92, 0.3, -0.704], kind: 'red' },
          { p: [-6.92, 0.3, -0.704], kind: 'green' },
          { p: [0, 0.123, -8.045], kind: 'white' },
        ],
      };
    }
    case 'sbd': {
      // SBD-3 Dauntless, üç görünüş çiziminden (84,5 piksel/m). Yıldız motor, uzun çerçeveli kapak ve arkada çift tüfek. Geniş kanat, firar kenarında delikli pike flapları (delikler alt yüzde koyu), takım içe. Hem iniş flabı hem pike freni açılır.
      const H = new JetHull([[2.33,0.601,0.534,-0.534,-0.043],[1.54,0.72,0.734,-0.769,-0.078],[0.89,0.6,0.769,-0.791,-0.074],[-0.18,0.578,0.748,-0.828,-0.103],[-2.07,0.54,0.71,-0.661,-0.031],[-2.48,0.488,0.792,-0.593,0.044],[-3.25,0.39,0.71,-0.439,0.09],[-3.96,0.301,0.71,-0.297,0.166],[-4.56,0.25,0.711,-0.236,0.199],[-5.27,0.184,0.887,-0.165,0.319],[-6.09,0.081,0.705,-0.083,0.279],[-6.92,0.01,0.415,0,0.191]] as JetSec[], 2.35, true, 2.1);
      const WR = [[0.5,-0.62,0.912,3.574,0.58],[0.92,-0.62,0.829,3.053,0.55],[1.7,-0.62,0.711,2.923,0.48],[3.5,-0.314,0.509,2.343,0.32],[5.3,0.01,0.296,1.716,0.18],[6,0.136,0.119,1.302,0.1],[6.2,0.172,-0.118,0.828,0.06],[6.33,0.195,-0.591,0.118,0.012]] as WingRow[];
      const TR = [[0.1,0.355,-5.029,1.68,0.128],[0.3,0.355,-5.053,1.633,0.124],[1.2,0.355,-5.289,1.302,0.107],[2.2,0.355,-5.502,1.006,0.088],[2.55,0.355,-5.68,0.745,0.081],[2.7,0.355,-5.976,0.059,0.078]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.33, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.33, 0.551, 0.484, -0.484, -0.043], [2.23, 0.541, 0.474, -0.474, -0.043]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.331, 0.331, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0, 2.23),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.417;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, 0 + Math.sin(a) * r, 2.24), 'dark');
          })),
          spinnerRows([[2.9,0],[2.72,0.14],[2.5,0.26],[2.36,0.28]], 0),
          ...stubRow(H, 3, 1.835, 0.18, -0.42, 0.05),
          tag(H.patch(1, 0.228, -2.485, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[0.829,0.179,0.769,0.51,0.679],[0.178,0.288,1.183,0.51,0.934]], glass: [[0.178,0.288,1.183,0.51,0.934],[0.036,0.3,1.183,0.51,0.934],[-1.42,0.32,1.16,0.51,0.921],[-2.07,0.28,1.065,0.51,0.869],[-2.485,0.16,0.793,0.51,0.72]], aft: [[-2.445,0.147,0.783,0.51,0.72],[-2.625,0.096,0.763,0.51,0.72]], frames: [0.178,-0.65,-1.42,-1.715], posts: [[0.161,0.729,0.829],[0.265,1.153,0.178]], pilot: { z: -0.414, len: 1.35, h: 0.36, y: 0.69, w: 0.3 }, p: 3.2, rails: [1.2,0.4] }),
          mastRod(0.828, 0.971, 1.811, 0.971, 0.014),
          tag(rod(new THREE.Vector3(0, 1.811, 0.971), new THREE.Vector3(0, 2.308, -6.272), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.78, span: [4.2,5.9] }),
          ...rowFlap(WR, 0.55, 1.8, 0.74),
          
          
          ...rowBrake(WR, 1.85, 4.15, 0.74),
          tag(rod(new THREE.Vector3(0.05, 0.911, -2.425), new THREE.Vector3(0.05, 1.03, -3.076), 0.014, 5), 'dark'),
          tag(rod(new THREE.Vector3(-0.05, 0.911, -2.425), new THREE.Vector3(-0.05, 1.03, -3.076), 0.014, 5), 'dark'),
          ...planWing(TR, { xh: 0.58, span: [0.3,2.45], name: 'elevator' }),
          ...hingedFin(H, [[0.355,-4.733],[0.769,-4.911],[0.888,-5.266],[2.308,-6.272],[2.308,-6.508]], [[-0.355,-6.331],[-0.059,-6.922],[0.414,-7.064],[1.124,-6.922],[2.213,-6.686]], -6.295, 0.14, 0.05),
          ...fixedTailWheel(-6.414, -0.414, 0.1, 0.07, -0.118, -6.272),
        ],
        props: [{ z: 2.486, y: 0, r: 1.64, blades: 3 }],
        markZ: -3.1,
        markR: 0.38,
        soot: [[0.72,-0.42,1.25,2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.35, 0.195, -0.65], kind: 'red' },
          { p: [-6.35, 0.195, -0.65], kind: 'green' },
          { p: [0, 0.414, -7.084], kind: 'white' },
        ],
      };
    }
    case 'he111': {
      // He 111 H-3 (2026-12-22, fotoğraflardan yeniden): gövde, kanat ve kuyruk üç görünüş çiziminden (49,6 piksel/m). Burun ve
      // kokpit tavanı tek cam kabuk (gövdenin önü, z 4,9'da ulanır), üstünde gövde boyalı sık çerçeveler: önde sancağa kayık büyük
      // yuvarlak çerçeve, içinde sivri kemer, tepesinde Ikaria bilyeli yuvada MG 15 (yerde yukarı kalkık); arkası halka ve boyuna
      // çerçeveler, kokpitin yanları ve tabanı metal; pilot solda, gözcü sağda, tavanda kısa direk. Sırtta öne kaymış cam kapak ve
      // açık nişancı yeri (MG 15), karında iki sıra pencereli Bola (arkada MG 15, önde 20 mm MG FF), yanlarda bel pencereleri (MG 15).
      // Jumo 211D nacellesi: çene radyatörü, sancak üstünde kompresör emiş borusu (iki motor aynı), iki yanda alev söndürücülü egzoz,
      // kanat altında takım teknesi ve yanlara açılan iki kapak; çatallı bacak geriye toplanır. Kuyruk tekeri sabit.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Çerçeve ve süs boruları gövde boyasında (polyTube koyu döner)
      const bodyPart = (g: Geo) => {
        delete g.userData.part;
        return g;
      };
      const H = new JetHull([[4.9,0.843,1.16,-1.115,-0.068],[4.11,0.838,1.182,-1.21,-0.109],[3.1,0.831,1.21,-1.139,-0.059],[2.09,0.824,1.21,-1.069,-0.021],[-1.13,0.594,1.048,-0.706,0.101],[-5.17,0.34,0.664,-0.362,0.11],[-8.15,0.04,0.141,0.04,0.086]] as JetSec[], 2.35, true, 2.15);
      const WR = [[0.75,-0.1,5.822,5.746,0.9],[1,-0.1,5.822,4.496,0.82],[3.2,-0.1,5.822,4.839,0.72],[5.4,0.087,5.298,4.154,0.55],[10.3,0.504,4.108,2.661,0.25],[11,0.563,3.503,1.713,0.12],[11.3,0.589,2.898,0.242,0.02]] as WingRow[];
      const TR = [[0.1,0.101,-5.267,2.823,0.148],[1,0.101,-5.408,2.682,0.135],[2,0.101,-5.731,2.217,0.119],[3,0.101,-6.174,1.512,0.104],[3.7,0.101,-6.577,0.605,0.094],[3.93,0.101,-6.739,0.141,0.09]] as WingRow[];
      const NR = [[7.374,0.42,0.3,-0.52,-0.1],[6.83,0.55,0.42,-0.66,-0.1],[5.721,0.58,0.35,-0.62,-0.12],[4.41,0.38,0.22,-0.45,-0.12],[3.342,0.04,0,-0.25,-0.12]] as JetSec[];
      // ---- Burun ve kokpit: cam kabuk gövdeyle aynı üslerle (ulandığı yerde basamak kalmasın)
      const NG = new JetHull([...HE111_NOSE, [5.7, 0.832, 1.073, -1.022, -0.058], [4.9, 0.843, 1.16, -1.115, -0.068]] as JetSec[], 2.35, true, 2.15);
      canopySink.push({ z: 6.5, len: 1.0, h: 0.45, y: 0.34, w: 0.66, bubble: true });
      const ns = (z: number, a: number, s: number, off = 0.016) => v(...NG.pt(z, a, off, s));
      const step = DETAIL ? 0.14 : 0.3;
      // Çerçeve: yüzeye yatan yassı şerit (iki yan ve üst yüz, glazedNose'unki gibi; boru ikiye katlıyordu), noktalar yüzeyde
      // [c, dışa dik n]
      type FP = { c: THREE.Vector3; n: THREE.Vector3 };
      const ribbon = (pts: FP[], hw: number, closed = false): Geo => {
        const th = 0.014;
        const m = pts.length;
        const ring = pts.map((q, i) => {
          const nx = pts[closed ? (i + 1) % m : Math.min(i + 1, m - 1)];
          const pv = pts[closed ? (i - 1 + m) % m : Math.max(i - 1, 0)];
          const sd = nx.c.clone().sub(pv.c).normalize().cross(q.n).normalize().multiplyScalar(hw);
          const up = q.n.clone().multiplyScalar(th);
          return [q.c.clone().sub(sd), q.c.clone().sub(sd).add(up), q.c.clone().add(sd).add(up), q.c.clone().add(sd)];
        });
        const pos: number[] = [];
        for (let i = 0; i < (closed ? m : m - 1); i++) {
          const r0 = ring[i];
          const r1 = ring[(i + 1) % m];
          for (let k = 0; k < 3; k++) for (const p of [r0[k], r1[k], r0[k + 1], r0[k + 1], r1[k], r1[k + 1]]) pos.push(p.x, p.y, p.z);
        }
        // Sarım dışa: üst yüzün diki yüzeyin dikiyle ters ise hepsi çevrilir
        const A = ring[0][1];
        if (ring[1][1].clone().sub(A).cross(ring[0][2].clone().sub(A)).dot(pts[0].n) < 0) {
          for (let i = 0; i < pos.length; i += 9) for (let j = 0; j < 3; j++) [pos[i + 3 + j], pos[i + 6 + j]] = [pos[i + 6 + j], pos[i + 3 + j]];
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        return toCreasedNormals(g, Math.PI / 4);
      };
      // Yüzeyin dışa dik doğrultusu (çerçeve, bilyeli yuva ve halkası için)
      const nrm = (z: number, a: number, s: number) => {
        const e = 0.01;
        const n = ns(z + e, a, s, 0).sub(ns(z - e, a, s, 0)).cross(ns(z, a + e, s, 0).sub(ns(z, a - e, s, 0))).normalize();
        const c = ns(z, a, s, 0);
        return n.dot(v(c.x, c.y - NG.at(z)[4], 0.6)) < 0 ? n.negate() : n;
      };
      const fp = (z: number, a: number, s: number): FP => ({ c: ns(z, a, s, 0.004), n: nrm(z, a, s) });
      // Çerçeve: yüzeydeki [z, a] noktaları (s yan, a: 0 yan, π/2 üst) arasında örneklenen şerit (hw yarı en)
      const zaFrame = (pts: [number, number][], s: number, hw = 0.016) => {
        const out = [fp(pts[0][0], pts[0][1], s)];
        for (let i = 1; i < pts.length; i++) {
          const [z0, a0] = pts[i - 1];
          const [z1, a1] = pts[i];
          const n = Math.max(1, Math.ceil(ns(z0, a0, s).distanceTo(ns(z1, a1, s)) / step));
          for (let j = 1; j <= n; j++) out.push(fp(z0 + ((z1 - z0) * j) / n, a0 + ((a1 - a0) * j) / n, s));
        }
        return ribbon(out, hw);
      };
      // Önden görünüşteki [x, y] noktasının burundaki yeri [z, a, yan] (x < 0 sancak): kesit noktayı içine alıyorsa yüzey daha önde
      const secOf = (z: number, x: number, y: number) => {
        const [, w, t, b, wy] = NG.at(z);
        const up = y >= wy;
        const e = up ? 2.15 : 2.35;
        return [(Math.abs(x) / w) ** e, (Math.abs(y - wy) / Math.max(0.001, up ? t - wy : wy - b)) ** e, wy] as const;
      };
      const fvAt = (x: number, y: number): [number, number, number] => {
        let lo = 4.9;
        let hi = 8.04;
        for (let i = 0; i < 26; i++) {
          const m = (lo + hi) / 2;
          const [X, Y] = secOf(m, x, y);
          if (X + Y <= 1) lo = m;
          else hi = m;
        }
        const [X, Y, wy] = secOf(lo, x, y);
        return [lo, Math.atan2(Math.sign(y - wy) * Math.sqrt(Y), Math.sqrt(X)), x < 0 ? -1 : 1];
      };
      const fvPt = (x: number, y: number) => {
        const [z, a, s] = fvAt(x, y);
        return fp(z, a, s);
      };
      const fvFrame = (pts: [number, number][], closed = false, hw = 0.018) => {
        const out: FP[] = [];
        const m = closed ? pts.length : pts.length - 1;
        for (let i = 0; i < m; i++) {
          const [x0, y0] = pts[i];
          const [x1, y1] = pts[(i + 1) % pts.length];
          const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / (step * 0.7)));
          for (let j = 0; j < n; j++) out.push(fvPt(x0 + ((x1 - x0) * j) / n, y0 + ((y1 - y0) * j) / n));
        }
        if (!closed) out.push(fvPt(...pts[pts.length - 1]));
        return ribbon(out, hw, closed);
      };
      // Önde büyük yuvarlak çerçeve (önden görünüşte daire, sancağa kayık) ve dışında 7,05'teki halkaya uzanan çerçeveler
      const RC = [-0.1, -0.22, 0.55];
      const onRim = (t: number): [number, number] => [RC[0] + RC[2] * Math.cos(t), RC[1] + RC[2] * Math.sin(t)];
      const rimOut = (t: number): [number, number] => {
        let lo = RC[2];
        let hi = 1.6;
        for (let i = 0; i < 20; i++) {
          const m = (lo + hi) / 2;
          const [X, Y] = secOf(7.05, RC[0] + m * Math.cos(t), RC[1] + m * Math.sin(t));
          if (X + Y <= 1) lo = m;
          else hi = m;
        }
        return [RC[0] + lo * 0.985 * Math.cos(t), RC[1] + lo * 0.985 * Math.sin(t)];
      };
      const deg = Math.PI / 180;
      const [bz, ba, bs] = fvAt(-0.11, RC[1] + RC[2]);
      const ball = ns(bz, ba, bs, 0.03);
      const bn = nrm(bz, ba, bs);
      const mg = v(0, 0.915, 0.405);
      // Düşükte çerçevelerin seyreği (ana çizgiler kalır)
      const nRim = DETAIL ? 24 : 16;
      const noseParts: Geo[] = [
        tag(NG.geo(14, [true, false]), 'glass'),
        // Kokpitin yanları ve tabanı, burnun altındaki omurga metal; sancakta burnun alt çeyreği de metal (önden görünüşte açık mavi)
        ...[1, -1].flatMap((s) => [
          NG.patch(s, 6.52, 4.9, -Math.PI / 2, 0.25, 0.012, null, 5),
          NG.patch(s, s > 0 ? 6.95 : 7.05, 6.52, -Math.PI / 2, s > 0 ? -1.0 : -0.45, 0.012, null, 2),
        ]),
        fvFrame(Array.from({ length: nRim }, (_, i) => onRim((i / nRim) * Math.PI * 2)), true, 0.03),
        // Yuvarlak çerçevenin içinde sivri kemer
        fvFrame([[-0.11, 0.33], [-0.31, 0.1], [-0.41, -0.22], [-0.415, -0.67]], false, 0.02),
        fvFrame([[-0.11, 0.33], [0.09, 0.1], [0.2, -0.22], [0.215, -0.67]], false, 0.02),
        ...(DETAIL ? [28, 72, 110, 152, 198, 238, 270, 302, 342] : [28, 110, 198, 270, 342]).map((d) => fvFrame([onRim(d * deg), rimOut(d * deg)], false, 0.02)),
        // Halka çerçeveler (arkadakiler omurgaya dek) ve boyuna çerçeveler
        ...[1, -1].flatMap((s) => [
          zaFrame([[7.05, -Math.PI / 2], [7.05, Math.PI / 2]], s, 0.022),
          ...(DETAIL ? [zaFrame([[6.78, -1.0], [6.78, Math.PI / 2]], s, 0.018)] : []),
          zaFrame([[6.52, -1.0], [6.52, Math.PI / 2]], s, 0.024),
          ...(DETAIL ? [-1.0, -0.5, 0.0, 0.42, 0.85, 1.22] : [-1.0, 0.0, 0.85]).map((a) => zaFrame([[7.05, a], [6.52, a]], s, 0.018)),
          // Kokpit: pencere eşiği, yan pencerelerle tavan camları arası, tavanda boyuna; yanda iki dikme, tavanda ara kemerler
          ...(DETAIL ? [0.25, 0.8, 1.2] : [0.25, 0.8]).map((a) => zaFrame([[6.52, a], [4.93, a]], s, a < 1 ? 0.024 : 0.018)),
          ...[5.98, 5.42].map((z) => zaFrame([[z, 0.25], [z, Math.PI / 2]], s, 0.02)),
          ...(DETAIL ? [6.25, 5.7, 5.17].map((z) => zaFrame([[z, 0.8], [z, Math.PI / 2]], s, 0.016)) : []),
          zaFrame([[4.93, 0.25], [4.93, Math.PI / 2]], s, 0.026),
        ]),
        zaFrame([[7.05, Math.PI / 2], [4.93, Math.PI / 2]], 1, 0.02),
        // Ikaria yuvası: halka, bilye; MG 15 yerde yukarı kalkık (namlu, soğutma kılıfı), içeride gövde ve çift şarjör
        tag(new THREE.TorusGeometry(0.1, 0.02, sg(3), sg(10)).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(v(0, 0, 1), bn)).translate(ball.x, ball.y, ball.z), 'dark'),
        tag(new THREE.SphereGeometry(0.078, sg(6), sg(5)).translate(ball.x, ball.y, ball.z), 'dark'),
        tag(rod(ball, ball.clone().addScaledVector(mg, 0.72), 0.011, 5), 'dark'),
        tag(rod(ball.clone().addScaledVector(mg, 0.04), ball.clone().addScaledVector(mg, 0.3), 0.021, 6), 'dark'),
        ...(DETAIL ? [
          tag(rod(ball, ball.clone().addScaledVector(mg, -0.36), 0.03, 5), 'dark'),
          ...[1, -1].map((k) => tag(new THREE.CylinderGeometry(0.075, 0.075, 0.09, sg(6)).rotateZ(Math.PI / 2).translate(ball.x + k * 0.06, ball.y - 0.2, ball.z - 0.12), 'dark')),
        ] : []),
        // Tavanda kısa direk (pilotun üstünde)
        tag(rod(v(0, 0.86, 6.43), v(0, 1.42, 6.56), 0.013, 5), 'dark'),
        // Kokpitin arka duvarı
        tag(H.disc(4.905, 1, 14), 'dark'),
      ];
      // ---- Sırt nişancısı (B-Stand): açık yuva, öne kaymış cam kapak, MG 15
      const hood = new JetHull([[3.92, 0.1, 1.19, 1.1, 1.15], [3.5, 0.34, 1.36, 0.98, 1.18], [3.0, 0.43, 1.5, 0.95, 1.2], [2.45, 0.45, 1.58, 0.95, 1.21]] as JetSec[], 2.6, false);
      const hp = (z: number, a: number, off = 0.014) => v(...hood.pt(z, a, off, 1));
      const nArc = DETAIL ? 13 : 6;
      const nRail = DETAIL ? 8 : 4;
      // Kapağın çerçeveleri de yassı şerit (dışa dik: kapağın ekseninden uzağa)
      const hf = (z: number, a: number): FP => {
        const e = 0.01;
        const n = hp(z + e, a, 0).sub(hp(z - e, a, 0)).cross(hp(z, a + e, 0).sub(hp(z, a - e, 0))).normalize();
        const c = hp(z, a, 0);
        return { c: hp(z, a, 0.004), n: n.dot(v(c.x, c.y - hood.at(z)[4], 0)) < 0 ? n.negate() : n };
      };
      const hoodArc = (z: number, hw = 0.016) => ribbon(Array.from({ length: nArc }, (_, i) => hf(z, 0.12 + ((Math.PI - 0.24) * i) / (nArc - 1))), hw);
      const hoodRail = (a: number, hw = 0.016) => ribbon(Array.from({ length: nRail }, (_, i) => hf(3.92 - (1.47 * i) / (nRail - 1), a)), hw);
      // Açık yuvanın ağzı: üst yüzeyde koyu elips ve çevresinde halka
      const ringPts = (rx: number, rz: number, zc: number, off: number, n: number) =>
        Array.from({ length: n }, (_, i) => {
          const t = (i / n) * Math.PI * 2;
          const x = rx * Math.cos(t);
          const z = zc + rz * Math.sin(t);
          return v(x, H.topY(z, x) + off, z);
        });
      const hatch = (() => {
        const n = DETAIL ? 18 : 10;
        const rim = ringPts(0.3, 0.34, 1.95, 0.008, n);
        const c = v(0, H.topY(1.95, 0) - 0.02, 1.95);
        const pos: number[] = [];
        for (let i = 0; i < n; i++) pos.push(c.x, c.y, c.z, ...rim[(i + 1) % n].toArray(), ...rim[i].toArray());
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.computeVertexNormals();
        return tag(g, 'dark');
      })();
      const dg = v(0, 0.38, -0.925);
      const dp = v(0, 1.4, 1.98);
      const dorsal: Geo[] = [
        tag(hood.geo(12), 'glass'),
        hoodArc(2.45, 0.02),
        ...(DETAIL ? [hoodArc(2.95), hoodArc(3.42)] : []),
        hoodRail(Math.PI / 2),
        ...(DETAIL ? [0.14, Math.PI - 0.14, 0.75, Math.PI - 0.75] : [0.14, Math.PI - 0.14]).map((a) => hoodRail(a)),
        hatch,
        bodyPart(polyTube(ringPts(0.32, 0.36, 1.95, 0.03, DETAIL ? 20 : 10), 0.03, true)),
        tag(rod(v(0, 1.1, 2.05), dp, 0.022, 5), 'dark'),
        tag(rod(dp.clone().addScaledVector(dg, -0.12), dp.clone().addScaledVector(dg, 0.76), 0.011, 5), 'dark'),
        tag(rod(dp.clone().addScaledVector(dg, 0.03), dp.clone().addScaledVector(dg, 0.3), 0.021, 6), 'dark'),
        tag(rod(dp.clone().addScaledVector(dg, -0.3), dp.clone().addScaledVector(dg, 0.04), 0.032, 5), 'dark'),
        ...(DETAIL ? [1, -1].map((k) => tag(new THREE.CylinderGeometry(0.07, 0.07, 0.08, sg(6)).rotateZ(Math.PI / 2).translate(k * 0.055, dp.y + 0.08, dp.z + 0.12), 'dark')) : []),
      ];
      // ---- Karın gondolu (Bola): kutu kesitli, iki sıra küçük pencere; arkada MG 15, önde MG FF, ortada anten çubuğu
      const BOLA = new JetHull([[2.12, 0.16, -0.99, -1.1, -1.04], [1.96, 0.28, -0.96, -1.24, -1.09], [1.0, 0.32, -0.9, -1.3, -1.12], [0.2, 0.32, -0.8, -1.32, -1.12], [-0.5, 0.3, -0.72, -1.28, -1.08], [-0.8, 0.22, -0.68, -1.2, -1.02]] as JetSec[], 3.4, false);
      const bg = v(0, -0.45, -0.893);
      const bpv = v(0, -1.1, -0.82);
      const ff = v(0, -0.5, 0.866);
      const fpv = v(0, -1.16, 1.98);
      const gondola: Geo[] = [
        underPaint(BOLA.geo(10, [true, false])),
        tag(BOLA.disc(-0.8, -1, 10), 'dark'),
        ...[1, -1].flatMap((s) => [
          ...[-0.2, 0.1, 0.4, 0.7, 1.0].map((z) => tag(BOLA.patch(s, z + 0.08, z - 0.08, 0.16, 0.48, 0.006, null, 1), 'dark')),
          ...[0.15, 0.55, 0.95, 1.35].map((z) => tag(BOLA.patch(s, z + 0.09, z - 0.09, -0.46, -0.12, 0.006, null, 1), 'dark')),
        ]),
        tag(new THREE.SphereGeometry(0.06, sg(5), sg(4)).translate(bpv.x, bpv.y, bpv.z), 'dark'),
        tag(rod(bpv, bpv.clone().addScaledVector(bg, 0.72), 0.011, 5), 'dark'),
        tag(rod(bpv.clone().addScaledVector(bg, 0.03), bpv.clone().addScaledVector(bg, 0.28), 0.021, 6), 'dark'),
        tag(rod(fpv, fpv.clone().addScaledVector(ff, 0.55), 0.017, 5), 'dark'),
        tag(rod(v(0, -1.28, 0.62), v(0, -1.66, 0.58), 0.008, 4), 'dark'),
      ];
      // ---- Bel ve telsizci pencereleri (arkadakinde bilyeli yuvada MG 15), kanadın üstünde iki yan pencere
      const waist: Geo[] = [1, -1].flatMap((s) => {
        const sx = s * (H.sideX(0.21, 0.2) + 0.012);
        const p0 = v(sx, 0.2, 0.21);
        return [
          tag(H.patch(s, 0.42, 0.0, -0.04, 0.38, 0.006), 'dark'),
          tag(H.patch(s, 1.2, 0.82, 0.0, 0.4, 0.006), 'dark'),
          tag(H.patch(s, 4.64, 4.18, 0.12, 0.52, 0.006), 'dark'),
          tag(H.patch(s, 3.8, 3.32, 0.12, 0.52, 0.006), 'dark'),
          ...(DETAIL ? [tag(new THREE.TorusGeometry(0.075, 0.016, sg(3), sg(8)).rotateY(Math.PI / 2).translate(p0.x, p0.y, p0.z), 'dark')] : []),
          tag(new THREE.SphereGeometry(0.055, sg(5), sg(4)).translate(p0.x, p0.y, p0.z), 'dark'),
          tag(rod(p0, v(sx + s * 0.32, 0.12, -0.02), 0.011, 5), 'dark'),
          tag(rod(p0.clone().lerp(v(sx + s * 0.32, 0.12, -0.02), 0.1), p0.clone().lerp(v(sx + s * 0.32, 0.12, -0.02), 0.55), 0.02, 6), 'dark'),
        ];
      });
      // ---- Nacelle: Jumo 211D kaportası; altında motorun arkasında radyatör teknesi (önü çene radyatörü), kanadın altında takım
      // yuvası. Yuvanın iki kavisli kapağı kapalıyken naselin altını örter; açıkken yanlarda dışa yatık sarkar (fotoğraflarda kutu)
      const pod = new JetHull(NR, 2.2);
      const TUB = new JetHull([[6.4, 0.36, -0.48, -0.84, -0.64], [6.1, 0.44, -0.45, -1.0, -0.68], [5.6, 0.47, -0.4, -1.08, -0.68], [5.3, 0.47, -0.35, -1.2, -0.68], [4.9, 0.47, -0.3, -1.3, -0.68], [3.4, 0.47, -0.2, -1.3, -0.68], [2.95, 0.45, -0.15, -1.22, -0.66], [2.45, 0.24, -0.1, -0.92, -0.58], [2.1, 0.04, -0.1, -0.6, -0.5]] as JetSec[], 2.8, 1);
      const tube = (pts: THREE.Vector3[], r: number, rad = 6) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), DETAIL ? 12 : 4, r, sg(rad), false);
      const nLip = DETAIL ? 16 : 8;
      const podAt = (x: number, dy: number, dz: number): Geo[] => [1, -1].flatMap((s) => {
        const cx = s * x;
        const at = (z: number, a: number, off: number, k = 1) => {
          const [px, py, pz] = pod.pt(z, a, off, k);
          return v(cx + px, py + dy, pz + dz);
        };
        // Kompresör emiş borusu: iki motor aynı, boru motorun sancak üstünde
        const intake = [7.22, 6.9, 6.5, 6.15, 5.85].map((z, i) => at(z, 2.32, [0.1, 0.1, 0.095, 0.06, -0.02][i]));
        const pipes = [1, -1].map((k) => [7.12, 6.7, 6.2, 5.75, 5.4].map((z, i) => at(z, -0.32, [0.03, 0.065, 0.065, 0.065, 0.075][i], k)).map((p, i) => (i === 4 ? p.setY(p.y - 0.05) : p)));
        return [
          pod.geo(12, [false, true]).translate(cx, dy, dz),
          tag(pod.disc(7.374, 1, 12).translate(cx, dy, dz), 'dark'),
          spinnerRows([[7.898,0],[7.737,0.18],[7.334,0.33]], -0.1, cx).translate(0, dy, dz),
          TUB.geo(DETAIL ? 12 : 8, [false, true]).translate(cx, dy, dz),
          radFace(TUB.disc(6.4, 1, DETAIL ? 12 : 8).translate(cx, dy, dz), 0, 0.05),
          ...(DETAIL ? [bodyPart(polyTube(Array.from({ length: nLip }, (_, i) => {
            const [px, py] = TUB.pt(6.4, (i / nLip) * Math.PI * 2, 0.012);
            return v(cx + px, py + dy, 6.4 + dz);
          }), 0.022, true))] : []),
          tube(intake, 0.1, 5),
          tag(new THREE.CircleGeometry(0.085, sg(5)).translate(intake[0].x, intake[0].y, intake[0].z + 0.004), 'dark'),
          // Egzoz kanalı (kaportada koyu oyuk) ve alev söndürücülü boru, kelepçeler
          ...(DETAIL ? [1, -1].map((k) => tag(pod.patch(k, 7.25, 5.45, -0.62, -0.04, 0.004, null, 3).translate(cx, dy, dz), 'dark')) : []),
          ...pipes.flatMap((pp) => [
            tag(tube(pp, 0.055, 4), 'dark'),
            ...(DETAIL ? [6.8, 6.2, 5.7].map((z) => tag(rod(pp[0].clone().lerp(pp[4], (7.12 - z) / 1.72), at(z, -0.32, -0.01, pp[0].x > cx ? 1 : -1), 0.012, 4), 'dark')) : []),
          ]),
          ...(DETAIL ? [
            new THREE.BoxGeometry(0.3, 0.1, 0.42).translate(cx + 0.06, 0.44 + dy, 6.9 + dz),
            tag(new THREE.PlaneGeometry(0.26, 0.08).translate(cx + 0.06, 0.44 + dy, 7.112 + dz), 'dark'),
          ] : []),
        ];
      });
      // ---- Takım kapakları: yuvanın iki yanından menteşeli, açıkken dışa yatık sarkar; aralarında yuva açık (koyu). İkisi
      // bir eklemde, takım toplanınca kapanır
      const doors = [1, -1].flatMap((s) => joint(s > 0 ? 'kapakL' : 'kapakR', [s * (2.58 + 0.46), -0.68, 0], [
        ...[1, -1].map((k) => {
          const hx = s * 2.58 + k * 0.46;
          return legFairing(hx, [[5.28, -0.68], [2.97, -0.68], [3.0, -1.62], [5.25, -1.64]]).translate(-hx, 0.68, 0).rotateZ(k * 0.33).translate(hx, -0.68, 0);
        }),
        tag(TUB.patch(1, 5.28, 2.97, -Math.PI + 0.2, -0.2, 0.014, null, 3).translate(s * 2.58, 0, 0), 'dark'),
      ], false, [0, 0, 1]));
      // ---- Ana takım: dış bacak landingGear'da (propGear, tekerin dışında); iç bacak, aks, iki bacak arasında çapraz bağlar ve
      // iç destek burada, aynı eklemde (aynı menteşe ve eksen)
      const gearIn: Geo[] = [1, -1].flatMap((s) => {
        const top = v(s * 2.36, -0.6, 4.754);
        const axle = v(s * 2.36, -2.22, 4.854);
        const oTop = v(s * 2.8, -0.6, 4.754);
        const oAxle = v(s * 2.8, -2.22, 4.854);
        const on = (k: number, outer = false) => (outer ? oTop : top).clone().lerp(outer ? oAxle : axle, k);
        // Destek ucu teknenin altında (Düşükte tekne seyrek kenarlı: biraz yukarıda)
        const brace = v(s * 2.36, DETAIL ? -1.25 : -1.2, 3.35);
        const parts: Geo[] = [
          ...oleo(top, axle, 0.09, pistonLen(top.distanceTo(axle))),
          rod(v(s * 2.58, -2.22, 4.854), axle, 0.054, 6),
          gearShade(rod(on(0.47), on(0.47, true), 0.04, 5), 'paint'),
          ...(DETAIL ? [gearShade(rod(on(0.47), on(0.6, true), 0.026, 5), 'paint'), gearShade(rod(on(0.6), on(0.47, true), 0.026, 5), 'paint')] : []),
          gearShade(rod(on(0.82), brace, 0.038, 5), 'paint'),
        ];
        return [...gearMark(top, 'leg'), ...gearMark(brace, 'stay'), ...joint(s > 0 ? 'takimL' : 'takimR', [s * 2.8, -0.6, 4.754], parts.map((g) => tag(g, 'dark')), false, [-s, 0, 0])];
      });
      // ---- Yatay kuyrukta irtifa dümeni menteşe kaportaları (üstte ve altta)
      const hinges: Geo[] = DETAIL ? [1, -1].flatMap((s) => [0.45, 1.15, 1.85, 2.55, 3.15].flatMap((x) => {
        const r = rowAt(TR, x);
        const z = r[2] - r[3] * 0.6;
        return [1, -1].map((k) => new THREE.BoxGeometry(0.035, 0.035, 0.2).translate(s * x, r[1] + k * (r[4] * 0.32 + 0.012), z + 0.04));
      })) : [];
      return {
        solids: [
          H.geo(14, [false, true]),
          ...noseParts,
          ...dorsal,
          ...gondola,
          ...waist,
          ...podAt(2.58, 0, 0),
          ...doors,
          ...gearIn,
          ...planWing(WR, { xh: 0.78, span: [6.5,10.3] }),
          ...rowFlap(WR, 0.8, 6.4, 0.76),
          mastRod(1.17, 0.62, 1.95, 0.5, 0.016),
          tag(rod(new THREE.Vector3(0, 1.95, 0.5), new THREE.Vector3(0, 2.964, -6.88), 0.005, 3), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.1,3.5], name: 'elevator' }),
          ...hinges,
          ...hingedFin(H, [[0.504,-5.065],[0.706,-5.408],[1.915,-5.771],[2.722,-6.376],[2.964,-6.88]], [[0.403,-6.94],[0.706,-7.888],[1.815,-7.787],[2.621,-7.384],[2.964,-6.94]], -6.92, 0.18, 0.06),
          ...fixedTailWheel(-6.376, -0.645, 0.28, 0.14, -0.302, -6.073),
        ],
        props: [{ z: 7.535, x: 2.58, y: -0.1, r: 1.75, blades: 3 }, { z: 7.535, x: -2.58, y: -0.1, r: 1.75, blades: 3 }],
        markZ: -3.7,
        markR: 0.5,
        soot: [[3.13, -0.3, 5.35, 2.5], [2.03, -0.3, 5.35, 2.5]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [11.32, 0.589, 2.777], kind: 'red' },
          { p: [-11.32, 0.589, 2.777], kind: 'green' },
          { p: [0,0.806,-7.888], kind: 'white' },
        ],
      };
    }
    case 'ju88': {
      // Ju 88 A-4 (2026-12-22, fotoğraflardan yeniden): gövde, kuyruk ve nacelle üç görünüş çiziminden (55,2 piksel/m), kanat
      // önden görünüşe göre alçak ve ince (kökte veter düzlemi gövdenin alt yarısında, motorların dışında 5,7° dihedral); naseller
      // önden, arkadan ve üstten görünüşlerin ortasına (2,70). Böcek gözü: burun ve kokpit tek cam kabuk, üstünde gövde boyalı
      // sık çerçeveler (önde at nalı çerçeve, yatay kayıtlar, orta ve yan dikmeler, ön camın dikmeleri); çene ve kokpitin alt
      // yanları metal, kokpitin içi koyu. Ön camın sancak üstünde bilyeli yuvada MG 81 (A-Stand), kapağın arkasında iki bilyeli
      // yuvada geriye MG 81 (B-Stand). Karında sancağa kayık Bola: önde oval pencere, yanlarda küçük pencereler, arkada geriye
      // çift MG 81Z (C-Stand). Jumo 211J: önde halka radyatör (dudak, kanatçıklar, panjur aralığı), iki yanda altı egzoz ağzı ve
      // yan pencere; altta takım teknesi, bacağın arkasında iki yandan sarkan kapaklar. Tek bacak tekerin içinde, yerde dik
      // (gövde 12° kalkık), geriye toplanır. Kanat altında merdiven biçimli pike frenleri ve Junkers flap/kanatçık menteşeleri,
      // sırtta yön bulma çerçevesinin yuvarlak kapağı, kokpitin üstünde anten direği, karında çubuk anten. Kuyruk tekeri
      // toplanır, iki yandan kapaklı.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const H = new JetHull([[6.15,0.62,0.453,-0.815,0],[5.61,0.641,0.502,-0.995,-0.306],[4.16,0.67,0.634,-0.996,-0.246],[0.9,0.67,0.634,-0.825,-0.154],[-4,0.3,0.507,-0.542,-0.06],[-5.45,0.139,0.474,-0.271,0.071],[-6.35,0.04,0.453,-0.181,0.111]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.6,-0.65,4.791,3.678,0.56],[3.26,-0.45,4.791,3.569,0.52],[5.5,-0.226,4.338,2.899,0.38],[9.45,0.169,3.396,1.323,0.12],[9.9,0.214,3.07,0.634,0.06],[10.04,0.228,2.852,0.109,0.015]] as WingRow[];
      const TR = [[0.1,0.217,-3.724,1.866,0.129],[0.6,0.217,-3.778,1.812,0.122],[3,0.217,-4.213,1.268,0.091],[3.8,0.217,-4.449,0.851,0.08],[3.95,0.217,-4.72,0.363,0.078]] as WingRow[];
      const NR = [[6.693,0.55,0.097,-1.003,-0.453],[6.24,0.65,0.227,-1.253,-0.453],[4.881,0.55,0.147,-1.233,-0.453],[3.613,0.32,-0.003,-0.953,-0.453],[2.617,0.04,-0.153,-0.403,-0.453]] as JetSec[];
      const step = DETAIL ? 0.14 : 0.3;
      // Yüzey noktası ve dışa dik (bütün kabuklar aynı açı düzeninde: yan aynalanınca türevlerin çarpımı döner)
      const hullP = (hull: JetHull, z: number, a: number, k: number) => v(...hull.pt(z, a, 0, k));
      const hullN = (hull: JetHull, z: number, a: number, k: number) => {
        const e = 0.008;
        return hullP(hull, z + e, a, k).sub(hullP(hull, z - e, a, k)).cross(hullP(hull, z, a + e, k).sub(hullP(hull, z, a - e, k))).multiplyScalar(-k).normalize();
      };
      const toward = (n: THREE.Vector3) => new THREE.Quaternion().setFromUnitVectors(v(0, 0, 1), n);
      // ---- Burun ve kokpit: tek cam kabuk (önde camlı burun, arkada gövdenin üstünde kokpit kapağı); çenede kesit gövdenin
      // önüyle aynı (6,15'te ulanır, basamak kalmasın). Yandan görünüşte ön cam dik bir şerit, altında burun camı öne çıkan
      // "böcek gözü" (6,36'da hafif içe kırılır; yan fotoğraflar)
      const NOSE = [[7.164,0.03,0.091,-0.272,-0.091],[6.783,0.4,0.453,-0.634,-0.091],[6.5,0.517,0.57,-0.731,-0.049],[6.36,0.575,0.64,-0.779,-0.029],[6.26,0.607,0.84,-0.805,-0.013],[6.18,0.62,0.9,-0.815,0],[6.12,0.622,0.915,-0.815,0.01],[6.0,0.63,0.94,-0.78,0.08],[5.606,0.65,0.996,-0.453,0.362],[4.65,0.64,0.985,-0.25,0.42],[4.3,0.6,0.93,-0.05,0.45],[3.95,0.42,0.72,0.15,0.47],[3.7,0.22,0.645,0.3,0.5]] as JetSec[];
      const TIP = 7.164;
      const NG = new JetHull(NOSE, 2.2);
      canopySink.push({ z: 5.515, len: 1.3, h: 0.4, y: 0.634, w: 0.3, bubble: true });
      // Çerçeve: yüzeye yatan yassı şerit (iki yan ve üst yüz), noktalar yüzeyde [c, dışa dik n]
      type FP = { c: THREE.Vector3; n: THREE.Vector3 };
      const ribbon = (pts: FP[], hw: number, closed = false): Geo => {
        const th = 0.014;
        const m = pts.length;
        const ring = pts.map((q, i) => {
          const nx = pts[closed ? (i + 1) % m : Math.min(i + 1, m - 1)];
          const pv = pts[closed ? (i - 1 + m) % m : Math.max(i - 1, 0)];
          const sd = nx.c.clone().sub(pv.c).normalize().cross(q.n).normalize().multiplyScalar(hw);
          const up = q.n.clone().multiplyScalar(th);
          return [q.c.clone().sub(sd), q.c.clone().sub(sd).add(up), q.c.clone().add(sd).add(up), q.c.clone().add(sd)];
        });
        const pos: number[] = [];
        for (let i = 0; i < (closed ? m : m - 1); i++) {
          const r0 = ring[i];
          const r1 = ring[(i + 1) % m];
          for (let k = 0; k < 3; k++) for (const p of [r0[k], r1[k], r0[k + 1], r0[k + 1], r1[k], r1[k + 1]]) pos.push(p.x, p.y, p.z);
        }
        const A = ring[0][1];
        if (ring[1][1].clone().sub(A).cross(ring[0][2].clone().sub(A)).dot(pts[0].n) < 0) {
          for (let i = 0; i < pos.length; i += 9) for (let j = 0; j < 3; j++) [pos[i + 3 + j], pos[i + 6 + j]] = [pos[i + 6 + j], pos[i + 3 + j]];
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        return toCreasedNormals(g, Math.PI / 4);
      };
      const fp = (z: number, a: number, s: number): FP => {
        const n = hullN(NG, z, a, s);
        return { c: hullP(NG, z, a, s).addScaledVector(n, 0.004), n };
      };
      // Kabukta [z, a] noktaları arasında çerçeve (s yan; a: 0 yan, π/2 üst)
      const zaFrame = (pts: [number, number][], s: number, hw = 0.018) => {
        const out = [fp(pts[0][0], pts[0][1], s)];
        for (let i = 1; i < pts.length; i++) {
          const [z0, a0] = pts[i - 1];
          const [z1, a1] = pts[i];
          const n = Math.max(1, Math.ceil(hullP(NG, z0, a0, s).distanceTo(hullP(NG, z1, a1, s)) / step));
          for (let j = 1; j <= n; j++) out.push(fp(z0 + ((z1 - z0) * j) / n, a0 + ((a1 - a0) * j) / n, s));
        }
        return ribbon(out, hw);
      };
      // Önden görünüşteki [x, y] noktasının burundaki yeri [z, a, yan] (x < 0 sancak): uçtan geriye ilk içine alan kesit
      const secIn = (z: number, x: number, y: number) => {
        const [, w, t, b, wy] = NG.at(z);
        return [(Math.abs(x) / w) ** 2.2, (Math.abs(y - wy) / Math.max(0.001, y >= wy ? t - wy : wy - b)) ** 2.2, wy] as const;
      };
      const inSec = (z: number, x: number, y: number) => {
        const [X, Y] = secIn(z, x, y);
        return X + Y <= 1;
      };
      const zaOf = (z: number, x: number, y: number): [number, number, number] => {
        const [X, Y, wy] = secIn(z, x, y);
        return [z, Math.atan2(Math.sign(y - wy) * Math.sqrt(Y), Math.sqrt(X)), x < 0 ? -1 : 1];
      };
      const fvAt = (x: number, y: number): [number, number, number] => {
        let z = 7.164;
        while (z > 5.2 && !inSec(z, x, y)) z -= 0.02;
        let lo = z;
        let hi = Math.min(7.164, z + 0.02);
        for (let i = 0; i < 14; i++) {
          const m = (lo + hi) / 2;
          if (inSec(m, x, y)) lo = m;
          else hi = m;
        }
        return zaOf(lo, x, y);
      };
      // Kapağın arka yüzü: önden geriye noktayı içine almayan ilk kesit
      const rearAt = (x: number, y: number): [number, number, number] => {
        let z = 4.6;
        while (z > 3.75 && inSec(z, x, y)) z -= 0.02;
        let lo = z;
        let hi = z + 0.02;
        for (let i = 0; i < 14; i++) {
          const m = (lo + hi) / 2;
          if (inSec(m, x, y)) hi = m;
          else lo = m;
        }
        return zaOf(hi, x, y);
      };
      // Önden görünüşteki noktanın yüzeydeki yeri ve dikmesi; uçtaki küçük düz kapağın içindeki nokta kapağın üstünde
      const fvFP = (x: number, y: number, off = 0.004): FP => {
        if (inSec(TIP, x, y)) return { c: v(x, y, TIP + off), n: v(0, 0, 1) };
        const [z, a, s] = fvAt(x, y);
        const n = hullN(NG, z, a, s);
        return { c: hullP(NG, z, a, s).addScaledVector(n, off), n };
      };
      const fvLine = (pts: [number, number][], closed = false, hw = 0.02) => {
        const out: FP[] = [];
        const m = closed ? pts.length : pts.length - 1;
        for (let i = 0; i < m; i++) {
          const [x0, y0] = pts[i];
          const [x1, y1] = pts[(i + 1) % pts.length];
          const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / (step * 0.7)));
          for (let j = 0; j < n; j++) out.push(fvFP(x0 + ((x1 - x0) * j) / n, y0 + ((y1 - y0) * j) / n));
        }
        if (!closed) out.push(fvFP(...pts[pts.length - 1]));
        return ribbon(out, hw, closed);
      };
      // Önden çizgiler x ≥ 0 yanda verilir: ortadan geçen tam çizgi, kapalı halka ya da iki yanda ayrı çizgi
      const mir = (pts: [number, number][]) => pts.map(([x, y]) => [-x, y] as [number, number]);
      const across = (pts: [number, number][]) => [...mir(pts.slice(1)).reverse(), ...pts];
      const loopOf = (pts: [number, number][]) => [...pts, ...mir(pts.slice(1, -1)).reverse()];
      const pair = (pts: [number, number][], hw: number) => [fvLine(pts, false, hw), fvLine(mir(pts), false, hw)];
      // At nalı çerçeve önden (x ≥ 0 yarısı): üstü çizimden, altı köşeleri yuvarlak düz taban (alt sıra pencerelerin altı,
      // önden görünüşte "gülümseme")
      const LOW: [number, number][] = Array.from({ length: 9 }, (_, i) => {
        const t = (i * Math.PI) / 16;
        return [i < 8 ? 0.56 * Math.cos(t) ** 0.625 : 0, -0.03 - 0.57 * Math.sin(t) ** 0.625];
      });
      const LOOP: [number, number][] = [[0, 0.62], [0.25, 0.6], [0.42, 0.52], [0.5, 0.4], [0.54, 0.25], ...LOW];
      // Çenenin dış kenarı: burnun en alçak kesitinin önden görünüşü (yanda yan camların altından başlar)
      const rim: [number, number][] = [];
      {
        let zc = 6.15;
        for (let z = 6.0; z <= 6.4; z += 0.01) if (NG.at(z)[3] < NG.at(zc)[3]) zc = z;
        const [, cw, , cb, cwy] = NG.at(zc);
        for (let i = 0; i <= 8; i++) {
          const a = -0.19 - ((Math.PI / 2 - 0.19) * i) / 8;
          rim.push([0.99 * cw * Math.cos(a) ** (2 / 2.2), cwy - 0.99 * (cwy - cb) * Math.abs(Math.sin(a)) ** (2 / 2.2)]);
        }
        rim[rim.length - 1][0] = 0;
      }
      // Çene: önden çokgen (at nalının tabanının altı), kabuğun 12 mm dışında; kenarları uzun üçgenler bölünür
      const chin = (() => {
        const half: [number, number][] = [...LOW.slice(1).reverse(), ...rim.slice(0, -1)];
        const poly: [number, number][] = [...half, rim[rim.length - 1], ...mir(half.slice(1)).reverse()];
        const tris = THREE.ShapeUtils.triangulateShape(poly.map(([x, y]) => new THREE.Vector2(x, y)), []);
        const depth = DETAIL ? 2 : 1;
        const pos: number[] = [];
        const nor: number[] = [];
        const put = (q: [number, number]) => fvFP(q[0], q[1], 0.012);
        const split = (A: [number, number], B: [number, number], C: [number, number], d: number) => {
          if (d < depth) {
            const mid = (U: [number, number], W: [number, number]): [number, number] => [(U[0] + W[0]) / 2, (U[1] + W[1]) / 2];
            const ab = mid(A, B);
            const bc = mid(B, C);
            const ca = mid(C, A);
            split(A, ab, ca, d + 1);
            split(ab, B, bc, d + 1);
            split(ca, bc, C, d + 1);
            split(ab, bc, ca, d + 1);
            return;
          }
          const t = [put(A), put(B), put(C)];
          const fn = t[1].c.clone().sub(t[0].c).cross(t[2].c.clone().sub(t[0].c));
          for (const q of fn.dot(t[0].n.clone().add(t[1].n).add(t[2].n)) < 0 ? [t[0], t[2], t[1]] : t) {
            pos.push(q.c.x, q.c.y, q.c.z);
            nor.push(q.n.x, q.n.y, q.n.z);
          }
        };
        for (const [i, j, k] of tris) split(poly[i], poly[j], poly[k], 0);
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
        return g;
      })();
      // A-Stand: ön camın sancak yanında, dik şeridin ortasında bilyeli yuva; MG 81 ileri ve hafif aşağı
      const [az, aa, as] = fvAt(-0.16, 0.76);
      const an = hullN(NG, az, aa, as);
      const aBall = hullP(NG, az, aa, as).addScaledVector(an, 0.03);
      const aDir = v(-0.03, -0.2, 1).normalize();
      // B-Stand: kapağın arka ucundaki metal başlıkta yan yana iki bilyeli yuva (yuvarlak çerçeveli), MG 81 geriye
      const bStand = (k: number): Geo[] => {
        const [bz, ba, bs] = rearAt(k * 0.25, 0.74);
        const n = hullN(NG, bz, ba, bs);
        const c = hullP(NG, bz, ba, bs).addScaledVector(n, 0.02);
        const d = v(k * 0.06, -0.1, -1).normalize();
        return [
          new THREE.TorusGeometry(0.16, 0.028, DETAIL ? 5 : 3, DETAIL ? 24 : 12).applyQuaternion(toward(n)).translate(c.x, c.y, c.z),
          tag(new THREE.SphereGeometry(0.1, sg(6), sg(5)).translate(c.x, c.y, c.z), 'dark'),
          tag(rod(c, c.clone().addScaledVector(d, 0.66), 0.011, 5), 'dark'),
          tag(rod(c.clone().addScaledVector(d, 0.05), c.clone().addScaledVector(d, 0.34), 0.021, 6), 'dark'),
          ...(DETAIL ? [tag(rod(c, c.clone().addScaledVector(d, -0.34), 0.032, 5), 'dark')] : []),
        ];
      };
      const noseParts: Geo[] = [
        tag(NG.geo(12, [true, false]), 'glass'),
        // Kokpitin içi koyu (camdan gövdenin üstü görünüyordu), önde gövdenin ön duvarı
        ...[1, -1].map((s) => tag(H.patch(s, 6.1, 4.2, 0.8, Math.PI / 2, 0.006, null, 3), 'dark')),
        tag(H.disc(6.15, 1, 14), 'dark'),
        // Metal: kokpitin alt yanları (eşiğin altı) ve kapağın arka ucu, çene
        ...[1, -1].flatMap((s) => [NG.patch(s, 6.149, 3.7, -0.75, -0.05, 0.012, null, 5), NG.patch(s, 4.06, 3.7, -0.05, Math.PI / 2, 0.012, null, 3)]),
        chin,
        // Burun camı: at nalı çerçeve, yatay kayıtlar, ortada ve yanlarda dikmeler, yan camların altında çene kenarı, ön camın
        // üst kenarı ve dikmeleri; alt sırada kısa dikmeler
        fvLine(loopOf(LOOP), true, 0.026),
        fvLine(across([[0, 0.25], [0.53, 0.25]]), false, 0.02),
        fvLine(across([[0, -0.03], [0.555, -0.03]]), false, 0.022),
        fvLine(across([[0, -0.44], [0.488, -0.44]]), false, 0.022),
        fvLine([[0, 0.935], [0, -0.6]], false, 0.02),
        ...pair([[0.3, 0.6], [0.3, -0.44]], 0.018),
        ...pair([LOW[1], rim[0]], 0.02),
        fvLine(across([[0, 0.935], [0.2, 0.925], [0.34, 0.895], [0.47, 0.8], [0.53, 0.6], [0.5, 0.4]]), false, 0.022),
        ...(DETAIL ? [
          fvLine(across([[0, 0.49], [0.43, 0.49]]), false, 0.016),
          ...pair([[0.3, 0.6], [0.33, 0.9]], 0.016),
          ...pair([[0.18, -0.44], [0.18, -0.594]], 0.016),
          ...pair([[0.355, -0.44], [0.36, -0.55]], 0.016),
        ] : []),
        // Kokpit kapağı: eşik, orta kayıt, tavan kenarı, omurga; dikmeler (en arkadaki kalın)
        ...[1, -1].flatMap((s) => [
          zaFrame([[6.25, -0.05], [4.06, -0.05]], s, 0.026),
          zaFrame([[6.05, 0.55], [4.3, 0.55]], s, 0.018),
          zaFrame([[6.0, 1.12], [4.3, 1.12]], s, 0.018),
          ...(DETAIL ? [5.62, 5.22, 4.84, 4.47] : [5.22, 4.47]).map((z) => zaFrame([[z, -0.05], [z, Math.PI / 2]], s, 0.018)),
          zaFrame([[4.12, -0.05], [4.12, Math.PI / 2]], s, 0.024),
        ]),
        zaFrame([[6.0, Math.PI / 2], [3.75, Math.PI / 2]], 1, 0.02),
        // A-Stand: halka, bilye, namlu, soğutma kılıfı, içeride silah gövdesi
        tag(new THREE.TorusGeometry(0.1, 0.02, sg(3), sg(10)).applyQuaternion(toward(an)).translate(aBall.x, aBall.y, aBall.z), 'dark'),
        tag(new THREE.SphereGeometry(0.08, sg(6), sg(5)).translate(aBall.x, aBall.y, aBall.z), 'dark'),
        tag(rod(aBall, aBall.clone().addScaledVector(aDir, 0.62), 0.011, 5), 'dark'),
        tag(rod(aBall.clone().addScaledVector(aDir, 0.04), aBall.clone().addScaledVector(aDir, 0.32), 0.02, 6), 'dark'),
        ...(DETAIL ? [tag(rod(aBall, aBall.clone().addScaledVector(aDir, -0.34), 0.03, 5), 'dark')] : []),
        ...bStand(1),
        ...bStand(-1),
      ];
      // ---- Bola: sancağa kayık karın gondolu; önde oval pencere, yanlarda küçük pencereler, arkada çift MG 81Z geriye
      const BOLA = new JetHull([[6.08,0.08,-0.6,-0.86,-0.75],[5.88,0.28,-0.4,-1.2,-0.66],[5.55,0.33,-0.35,-1.33,-0.64],[4.7,0.33,-0.35,-1.36,-0.64],[4.15,0.32,-0.35,-1.33,-0.64],[3.75,0.28,-0.4,-1.22,-0.66],[3.52,0.2,-0.45,-1.08,-0.7]] as JetSec[], 2.6, 1);
      const GX = -0.21;
      const gondola: Geo[] = (() => {
        // Ön pencere: önden (x 0,01, y −0,9) noktasının ön yüzdeki yeri, yüzeyin dikinde koyu elips
        const wx = 0.01;
        const wyP = -0.9;
        const sec = (z: number) => {
          const [, w, t, b, wy] = BOLA.at(z);
          return [(wx / w) ** 2.6, (Math.abs(wyP - wy) / (wyP >= wy ? t - wy : wy - b)) ** 2.6, wy] as const;
        };
        let lo = 6.08;
        while (lo > 5.6 && sec(lo)[0] + sec(lo)[1] > 1) lo -= 0.01;
        let hi = lo + 0.01;
        for (let i = 0; i < 12; i++) {
          const m = (lo + hi) / 2;
          if (sec(m)[0] + sec(m)[1] <= 1) lo = m;
          else hi = m;
        }
        const [X, Y, wy0] = sec(lo);
        const wa = Math.atan2(Math.sign(wyP - wy0) * Math.sqrt(Y), Math.sqrt(X));
        const wn = hullN(BOLA, lo, wa, 1);
        const wc = hullP(BOLA, lo, wa, 1).add(v(GX, 0, 0)).addScaledVector(wn, 0.006);
        const gun = v(GX, -0.78, 3.53);
        const gd = v(0, -0.22, -1).normalize();
        return [
          underPaint(BOLA.geo(10, [true, false]).translate(GX, 0, 0)),
          tag(BOLA.disc(3.52, -1, 10).translate(GX, 0, 0), 'dark'),
          tag(new THREE.CircleGeometry(1, sg(8)).scale(0.11, 0.17, 1).applyQuaternion(toward(wn)).translate(wc.x, wc.y, wc.z), 'dark'),
          ...[1, -1].map((s) => tag(BOLA.patch(s, 5.62, 5.3, -0.25, 0.2, 0.006, null, 1).translate(GX, 0, 0), 'dark')),
          tag(new THREE.SphereGeometry(0.09, sg(6), sg(5)).translate(gun.x, gun.y, gun.z), 'dark'),
          ...[1, -1].flatMap((k) => {
            const g0 = gun.clone().setX(GX + k * 0.045);
            return [
              tag(rod(g0, g0.clone().addScaledVector(gd, 0.6), 0.011, 5), 'dark'),
              tag(rod(g0.clone().addScaledVector(gd, 0.05), g0.clone().addScaledVector(gd, 0.3), 0.019, 6), 'dark'),
            ];
          }),
        ];
      })();
      // ---- Nacelle: Jumo 211J, önde halka radyatör; altında takım teknesi (bacağın arkasındaki yuva), iki yandan menteşeli kapaklar
      const pod = new JetHull(NR, 2.2);
      const BELLY = new JetHull([[5.9,0.42,-0.6,-1.12,-0.75],[5.2,0.54,-0.55,-1.26,-0.82],[4.6,0.6,-0.5,-1.32,-0.85],[3.35,0.6,-0.5,-1.3,-0.85],[2.6,0.44,-0.5,-1.1,-0.78],[1.9,0.22,-0.5,-0.8,-0.68],[1.5,0.03,-0.5,-0.6,-0.58]] as JetSec[], 2.6, 1);
      // Tekne naselin ekseninden biraz içe; kapak menteşeleri teknenin iki yanında
      const BX = -0.05;
      const HW = 0.47;
      const podAt = (x: number, dy: number, dz: number): Geo[] => [1, -1].flatMap((s) => {
        const cx = s * x;
        const bx = cx + s * BX;
        const on = (z: number, a: number, k: number, off = 0) => {
          const n = hullN(pod, z, a, k);
          return { c: hullP(pod, z, a, k).add(v(cx, dy, dz)).addScaledVector(n, off), n };
        };
        const grow = (z: number): JetSec => {
          const q = pod.at(z);
          return [z, q[1] + 0.004, q[2] + 0.004, q[3] - 0.004, q[4]];
        };
        return [
          pod.geo(12, [false, true]).translate(cx, dy, dz),
          radFace(pod.disc(6.693, 1, 12).translate(cx, dy, dz), 0.1, 0.05),
          spinnerRows([[7.17,0],[7.03,0.19],[6.693,0.34]], -0.453, cx).translate(0, dy, dz),
          new THREE.TorusGeometry(0.53, 0.045, DETAIL ? 6 : 3, DETAIL ? 35 : 12).translate(cx, -0.453 + dy, 6.7 + dz),
          ...(DETAIL ? [
            // Radyatör halkasının kanatçıkları ve panjur aralığı
            ...Array.from({ length: 8 }, (_, i) => {
              const t = (i * Math.PI) / 4 + Math.PI / 8;
              return new THREE.BoxGeometry(0.17, 0.03, 0.04).rotateZ(t).translate(cx + 0.45 * Math.cos(t), -0.453 + dy + 0.45 * Math.sin(t), 6.66 + dz);
            }),
            tag(new JetHull([grow(6.16), grow(6.13)], 2.2, false).geo(14).translate(cx, dy, dz), 'dark'),
          ] : []),
          // Egzoz: iki yanda kaportada koyu oyuk, içinde altı ağız; üstte yuvarlak pencere
          ...[1, -1].flatMap((k) => [
            tag(pod.patch(k, 6.18, 5.3, -0.34, -0.1, 0.004, null, 2).translate(cx, dy, dz), 'dark'),
            ...(DETAIL ? [6.08, 5.94, 5.8, 5.66, 5.52, 5.38].map((z) => {
              const q = on(z, -0.22, k);
              return tag(rod(q.c.clone().addScaledVector(q.n, -0.01), q.c.clone().addScaledVector(q.n, 0.07).add(v(0, -0.01, -0.06)), 0.03, 5), 'dark');
            }) : []),
            (() => {
              const q = on(5.7, 0.4, k, 0.004);
              return tag(new THREE.CircleGeometry(0.065, sg(6)).applyQuaternion(toward(q.n)).translate(q.c.x, q.c.y, q.c.z), 'dark');
            })(),
          ]),
          underPaint(BELLY.geo(DETAIL ? 12 : 8, [true, true]).translate(bx, dy, dz)),
        ];
      });
      // Takım kapakları: yuvanın iki yanından menteşeli, açıkken dışa yatık sarkar; aralarında yuva açık (koyu). İkisi ve yuva
      // bir eklemde, takım toplanınca kapanır (yuva da gizlenir)
      const doors = [1, -1].flatMap((s) => {
        const bx = s * (2.7 + BX);
        return joint(s > 0 ? 'kapakL' : 'kapakR', [bx + s * HW, -1.2, 0], [
          ...[1, -1].map((k) => {
            const hx = bx + k * HW;
            return legFairing(hx, [[4.5, -1.2], [3.45, -1.2], [3.47, -1.75], [4.45, -1.75]]).translate(-hx, 1.2, 0).rotateZ(k * 0.35).translate(hx, -1.2, 0);
          }),
          tag(BELLY.patch(1, 4.5, 3.45, -Math.PI + 0.8, -0.8, 0.012, null, 3).translate(bx, 0, 0), 'dark'),
        ], false, [0, 0, 1]);
      });
      // ---- Pike frenleri: kanat altında motorların dışında, merdiven biçimli; menteşe önde, açılınca arkası aşağı döner
      const lowAt = (x: number, z: number) => {
        const r = rowAt(WR, x);
        const k = Math.min(0.98, Math.max(0.02, (r[2] - z) / r[3]));
        return r[1] - r[4] * nacaT(k) + r[4] * 0.12 * Math.sin(Math.PI * k);
      };
      const BZ = 4.12;
      const brakes = [1, -1].flatMap((s) => {
        const p0 = v(3.8, lowAt(3.8, BZ) - 0.03, BZ);
        const p1 = v(5.7, lowAt(5.7, BZ) - 0.03, BZ);
        const len = p0.distanceTo(p1);
        const tilt = Math.atan2(p1.y - p0.y, p1.x - p0.x);
        const mid = p0.clone().lerp(p1, 0.5).multiply(v(s, 1, 1));
        const place = (g: Geo) => underPaint(g.rotateZ(s * tilt).translate(mid.x, mid.y, mid.z));
        const parts: Geo[] = DETAIL
          ? [
              ...[-0.015, -0.245].map((z) => new THREE.BoxGeometry(len, 0.03, 0.03).translate(0, 0, z)),
              ...[-0.09, -0.17].map((z) => new THREE.BoxGeometry(len, 0.012, 0.045).translate(0, 0, z)),
              ...[-0.49, -0.35, -0.21, -0.07, 0.07, 0.21, 0.35, 0.49].map((f) => new THREE.BoxGeometry(0.025, 0.022, 0.26).translate(f * (len - 0.03) / 0.49 / 2, 0, -0.13)),
            ]
          : [new THREE.BoxGeometry(len, 0.025, 0.26).translate(0, 0, -0.13)];
        return joint(s > 0 ? 'airbrakeL' : 'airbrakeR', [mid.x, mid.y, mid.z], parts.map(place), false, [s * Math.cos(tilt), Math.sin(tilt), 0]);
      });
      // ---- Junkers flap ve kanatçık menteşeleri: kanadın altında kulaklar
      const brackets: Geo[] = DETAIL ? [1, -1].flatMap((s) => [1.6, 3.9, 4.6, 5.3, 6.4, 7.6, 8.8].map((x) => {
        const r = rowAt(WR, x);
        const za = r[2] - r[3] * 0.62;
        const zb = r[2] - r[3] * 0.8;
        const ya = lowAt(x, za);
        const yb = lowAt(x, zb);
        return legFairing(s * x, [[za, ya + 0.01], [zb, yb + 0.01], [zb - 0.04, yb - 0.05], [za - 0.12, ya - 0.06]]);
      })) : [];
      // ---- Sırtta yön bulma çerçevesinin yuvarlak kapağı (gövdeye oturur), üstünde ışınsal çizgiler
      const dfLoop: Geo[] = (() => {
        const n = DETAIL ? 16 : 10;
        const zc = 0.2;
        const P = (r: number, t: number, off = 0.012) => {
          const x = r * Math.cos(t);
          const z = zc + r * Math.sin(t);
          return v(x, H.topY(z, x) + off, z);
        };
        const pos: number[] = [];
        const c = P(0, 0);
        for (let i = 0; i < n; i++) {
          const t0 = (i / n) * Math.PI * 2;
          const t1 = ((i + 1) / n) * Math.PI * 2;
          const a0 = P(0.15, t0);
          const a1 = P(0.15, t1);
          const b0 = P(0.3, t0, 0.004);
          const b1 = P(0.3, t1, 0.004);
          for (const p of [c, a1, a0, a0, a1, b1, a0, b1, b0]) pos.push(p.x, p.y, p.z);
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.computeVertexNormals();
        return [g, ...(DETAIL ? Array.from({ length: 12 }, (_, i) => tag(rod(P(0.04, (i / 12) * Math.PI * 2, 0.016), P(0.27, (i / 12) * Math.PI * 2, 0.01), 0.005, 3), 'dark')) : [])];
      })();
      // ---- Kuyruk tekeri kapakları: gövdenin altında iki yandan menteşeli, açıkken dışa yatık (kuyruk tekeriyle bir eklemde)
      const tailDoors = joint('takimN', [0, -0.362, -4.449], [1, -1].map((k) => {
        const hx = k * 0.17;
        return legFairing(hx, [[-4.25, -0.38], [-4.88, -0.27], [-4.88, -0.52], [-4.3, -0.62]]).translate(-hx, 0.36, 0).rotateZ(k * 0.5).translate(hx, -0.36, 0);
      }), false, [-1, 0, 0]);
      return {
        solids: [
          H.geo(14, [false, true]),
          ...noseParts,
          ...gondola,
          ...podAt(2.7, 0, 0),
          ...doors,
          ...planWing(WR, { xh: 0.76, span: [5.6,9.4] }),
          ...rowFlap(WR, 0.8, 5.5, 0.74),
          ...brakes,
          ...brackets,
          ...dfLoop,
          mastRod(0.99, 5.1, 1.78, 4.95, 0.016),
          tag(rod(new THREE.Vector3(0, 1.78, 4.95), new THREE.Vector3(0, 2.264, -5.807), 0.004, 3), 'dark'),
          tag(rod(new THREE.Vector3(0.12, -0.74, -0.2), new THREE.Vector3(0.2, -1.36, -0.28), 0.008, 4), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.1,3.6], name: 'elevator' }),
          ...hingedFin(H, [[0.453,-4.358],[0.543,-4.72],[2.21,-5.717],[2.536,-6.26]], [[-0.181,-6.387],[0.326,-7.166],[1.63,-6.985],[2.391,-6.622],[2.536,-6.387]], -6.351, 0.16, 0.06),
          ...retractTailWheel(-4.72, -0.906, 0.25, 0.13, -0.362, -4.449),
          ...tailDoors,
        ],
        props: [{ z: 6.82, x: 2.7, y: -0.453, r: 1.8, blades: 3 }, { z: 6.82, x: -2.7, y: -0.453, r: 1.8, blades: 3 }],
        markZ: -1.2,
        markR: 0.52,
        soot: [[3.31, -0.63, 5.35, 2.4], [2.09, -0.63, 5.35, 2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [10.06, 0.228, 2.797], kind: 'red' },
          { p: [-10.06, 0.228, 2.797], kind: 'green' },
          { p: [0,1.087,-7.075], kind: 'white' },
        ],
      };
    }
    case 'b25': {
      // B-25J Mitchell (J-1 serisi): Commons'taki ölçülü üç görünüş çiziminden (145,9 piksel/m; pervane düzlemi z 4,515, motor ekseni
      // y −0,093) ve oyun görüntülerinden. Çerçeveli nişancı burnu: üstü ve önü cam, altı metal; önde esnek 12,7 mm'nin küresi ve
      // sağda sabit 12,7 mm, altta düz nişan camı. Kokpit gövde çizgisinde: eğik ön cam, yanlarda ve tavanda çerçeveli camlar; önünde
      // zeytin yeşili yansıma önleyici. Arkasında Bendix sırt tareti (metal etek, cam kubbe, iki 12,7 mm). Bel pencereleri şaşırtmalı
      // (sağdaki önde), kuyrukta camlı nişancı yeri, başlığı ve iki 12,7 mm. Kırık kanat: iç kısım dihedralli, dış kısım düz. Wright
      // R-2600 kaportasının tepesinde karbüratör ağzı, çevresinde on dört parmak egzoz, arkasında soğutma kapakları; naseller firar
      // kenarını çok aşar. Ana takım geriye nasele (bacak tekerin içinde; bölmenin iki kapağı açık sarkar), burun tekeri geriye.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const Z1 = v(0, 0, 1);
      const both = (f: (s: number) => Geo[]): Geo[] => [1, -1].flatMap(f);
      // Gövde: kokpitte ön cama yükselir, sırt kanadın arkasından kuyruğa iner; son kesitler kuyruk nişancısının yeri
      const H = new JetHull([
        [6.27, 0.684, 0.735, -0.962, -0.06], [6.02, 0.703, 0.76, -0.981, -0.05], [5.94, 0.706, 0.775, -0.984, -0.04], [5.8, 0.709, 0.9, -0.988, -0.02],
        [5.68, 0.716, 1.034, -0.994, 0], [5.51, 0.723, 1.103, -1.008, 0.01], [5.34, 0.727, 1.117, -1.015, 0.02], [3.97, 0.73, 1.117, -1.056, 0.02],
        [3.28, 0.728, 1.13, -1.056, 0.03], [2.95, 0.715, 1.124, -1.063, 0.03], [2.61, 0.705, 1.1, -1.063, 0.02], [0.89, 0.7, 1.076, -1.063, 0],
        [0.21, 0.703, 1.069, -1.049, 0], [-0.48, 0.709, 1.055, -1.029, 0], [-2.19, 0.709, 0.98, -0.93, 0.02], [-3.22, 0.682, 0.904, -0.844, 0.03],
        [-4.25, 0.624, 0.83, -0.715, 0.05], [-5.28, 0.531, 0.753, -0.569, 0.08], [-6.31, 0.47, 0.67, -0.391, 0.12], [-7, 0.462, 0.63, -0.254, 0.18],
        [-7.62, 0.46, 0.605, -0.125, 0.24], [-7.76, 0.4, 0.608, -0.085, 0.26], [-7.88, 0.32, 0.61, -0.055, 0.27], [-7.96, 0.3, 0.586, -0.021, 0.27],
        [-8.04, 0.27, 0.527, 0.013, 0.28], [-8.1, 0.22, 0.47, 0.07, 0.285], [-8.15, 0.17, 0.42, 0.12, 0.29],
      ] as JetSec[], 2.6, 1, 2.4);
      // Burun: küt uçlu, gövdenin ilk kesitine iner
      const NOSE: JetSec[] = [
        [8.095, 0.03, -0.17, -0.23, -0.2], [8.09, 0.09, -0.05, -0.33, -0.19], [8.06, 0.2, 0.06, -0.45, -0.19], [8.0, 0.27, 0.13, -0.52, -0.19],
        [7.91, 0.37, 0.219, -0.593, -0.187], [7.74, 0.449, 0.342, -0.78, -0.19], [7.57, 0.497, 0.431, -0.816, -0.17], [7.22, 0.562, 0.562, -0.878, -0.14],
        [6.88, 0.617, 0.64, -0.919, -0.1], [6.54, 0.661, 0.712, -0.946, -0.08], [6.27, 0.684, 0.735, -0.962, -0.06],
      ];
      const NG = new JetHull(NOSE, 2.4);
      // Önden görünüşteki noktanın burundaki yeri (en öndeki z)
      const onNose = (x: number, y: number): THREE.Vector3 => {
        const inside = (z: number) => {
          const [, w, t, b, wy] = NG.at(z);
          const h = y >= wy ? t - wy : wy - b;
          return (Math.abs(x) / w) ** 2.4 + (Math.abs(y - wy) / h) ** 2.4 <= 1;
        };
        let lo = 6.27;
        let hi = 8.095;
        for (let i = 0; i < 22; i++) {
          const m = (lo + hi) / 2;
          if (inside(m)) lo = m;
          else hi = m;
        }
        return v(x, y, lo);
      };
      // Top yuvası: halka ve küre, içinden namlu (düşük ayrıntıda yalnız namlu)
      const socket = (p: THREE.Vector3, d: THREE.Vector3, len: number, r = 0.075): Geo[] => {
        const q = new THREE.Quaternion().setFromUnitVectors(Z1, d);
        return [
          ...(DETAIL ? [
            tag(new THREE.TorusGeometry(r, 0.02, 4, sg(6)).applyQuaternion(q).translate(p.x, p.y, p.z), 'dark'),
            tag(new THREE.SphereGeometry(r * 0.78, sg(5), sg(3)).translate(p.x, p.y, p.z), 'dark'),
          ] : []),
          tag(rod(p, p.clone().addScaledVector(d, len), 0.013, 5), 'dark'),
        ];
      };
      // Gövdede z-açı dikdörtgeni (açı: 0 yan, π/2 üst) ve çevresinde çerçeve (gövde boyasında metal)
      const rect = (z0: number, z1: number, a0: number, a1: number, n = 3): [number, number][] => {
        const out: [number, number][] = [];
        for (let i = 0; i <= n; i++) out.push([z0 + ((z1 - z0) * i) / n, a0]);
        for (let i = 1; i <= n; i++) out.push([z1, a0 + ((a1 - a0) * i) / n]);
        for (let i = 1; i <= n; i++) out.push([z1 + ((z0 - z1) * i) / n, a1]);
        for (let i = 1; i < n; i++) out.push([z0, a1 + ((a0 - a1) * i) / n]);
        return out;
      };
      const frame = (sd: number, pts: [number, number][], r: number, closed = true, off = 0.012) => polyTube(pts.map(([z, a]) => v(...H.pt(z, a, off, sd))), r, closed);
      const line = (sd: number, z0: number, z1: number, a0: number, a1: number, r: number, n = 4) =>
        frame(sd, Array.from({ length: n + 1 }, (_, i): [number, number] => [z0 + ((z1 - z0) * i) / n, a0 + ((a1 - a0) * i) / n]), r, false);
      // Pencere: koyu iç, üstünde cam, çevresinde metal çerçeve (cam ve çerçeve yalnız ayrıntılı modelde)
      const win = (sd: number, z0: number, z1: number, a0: number, a1: number, r = 0.014, n = 2): Geo[] => [
        tag(H.patch(sd, z0, z1, a0, a1, 0.004, null, n), 'dark'),
        ...(DETAIL ? [tag(H.patch(sd, z0, z1, a0, a1, 0.009, null, n), 'glass'), frame(sd, rect(z0, z1, a0, a1, n + 1), r)] : []),
      ];
      // Kanat: kırık (iç kısım dihedralli, dış kısım düz), uç yuvarlak; yatay kuyruk gövdenin sırtında, uçlarında dikey kuyruklar
      const WR = [[0.6, -0.16, 3.116, 3.713, 0.64], [3.33, 0.11, 2.985, 3.134, 0.55], [6, 0.083, 2.743, 2.463, 0.35], [9, 0.053, 2.519, 1.772, 0.2], [9.5, 0.048, 2.513, 1.699, 0.17], [9.9, 0.044, 2.445, 1.45, 0.12], [10.1, 0.042, 2.3, 1.127, 0.09], [10.25, 0.041, 2.05, 0.6, 0.05], [10.32, 0.04, 1.8, 0.1, 0.02]] as WingRow[];
      const TR = [[0.3, 0.653, -5.507, 2.31, 0.17], [1.5, 0.653, -5.77, 2.04, 0.15], [2.5, 0.653, -6.015, 1.79, 0.13], [2.85, 0.653, -6.1, 1.52, 0.12], [3.1, 0.653, -6.165, 1.11, 0.1], [3.3, 0.653, -6.23, 0.72, 0.08]] as WingRow[];
      // Hücum kenarında naselin dışında yağ soğutucusu ağzı ve iniş farı
      const leSlot = (x0: number, x1: number, h: number, part: 'dark' | 'glass'): Geo[] => [1, -1].map((s) => {
        const a = rowAt(WR, x0);
        const b = rowAt(WR, x1);
        const lo0 = v(s * a[0], a[1] - h / 2, a[2] + 0.012);
        const lo1 = v(s * b[0], b[1] - h / 2, b[2] + 0.012);
        const hi0 = v(s * a[0], a[1] + h / 2, a[2] + 0.012);
        const hi1 = v(s * b[0], b[1] + h / 2, b[2] + 0.012);
        const g = new THREE.BufferGeometry().setFromPoints(s > 0 ? [lo0, lo1, hi0, hi0, lo1, hi1] : [lo0, hi0, lo1, hi0, hi1, lo1]);
        g.computeVertexNormals();
        return tag(g, part);
      });
      // Wright R-2600 nasellesi: kaporta motor ekseninde yuvarlak, arkası kanadın üstünden ve altından firar kenarının ötesine sivrilir
      const NR = [[4.33, 0.575, 0.482, -0.668, -0.093], [4.27, 0.625, 0.532, -0.718, -0.093], [4.15, 0.66, 0.567, -0.753, -0.093], [3.95, 0.685, 0.592, -0.778, -0.093], [3.7, 0.703, 0.61, -0.8, -0.095], [3.45, 0.716, 0.623, -0.82, -0.1], [3.25, 0.725, 0.64, -0.86, -0.11], [3, 0.72, 0.68, -0.92, -0.12], [2.4, 0.69, 0.69, -0.96, -0.13], [1.7, 0.665, 0.66, -0.967, -0.15], [1, 0.6, 0.545, -0.96, -0.2], [0.4, 0.52, 0.36, -0.925, -0.27], [-0.17, 0.47, 0.15, -0.86, -0.33], [-0.68, 0.3, -0.06, -0.77, -0.4], [-1.03, 0.17, -0.23, -0.68, -0.45], [-1.22, 0.07, -0.37, -0.57, -0.46], [-1.3, 0.02, -0.44, -0.49, -0.465]] as JetSec[];
      const pod = new JetHull(DETAIL ? NR : NR.filter((r) => ![4.27, 3.95, 3.45, 1.7, 0.4, -1.22].includes(r[0])), 2.15, 1);
      const NY = -0.093;
      // Karbüratör hava ağzı kaportanın tepesinde, dudaktan geriye
      const scoop = new JetHull([[4.32, 0.105, 0.6, 0.44, 0.52], [4.22, 0.115, 0.645, 0.48, 0.56], [3.95, 0.115, 0.685, 0.52, 0.6], [3.55, 0.1, 0.71, 0.56, 0.63], [3.15, 0.06, 0.71, 0.62, 0.66], [2.95, 0.02, 0.7, 0.66, 0.68]] as JetSec[], 2.4, 1);
      // Soğutma kapakları: kaportanın arkasında biraz açık halka, önünde koyu aralık
      const gills = new JetHull([[3.44, 0.722, 0.629, -0.826, -0.1], [3.24, 0.745, 0.67, -0.88, -0.11]] as JetSec[], 2.15, false);
      const podAt = (x: number, dy: number, dz: number): Geo[] => both((s) => [
        pod.geo(DETAIL ? 14 : 10, [false, true]).translate(s * x, dy, dz),
        // Ağız: içte koyu boru, dipte motor yüzü (yıldız motorun kendisi detay ağında), redüktör ve Hamilton Standard göbeği
        tag(new JetHull([[4.33, 0.555, 0.462, -0.648, -0.093], [4.2, 0.548, 0.455, -0.641, -0.093]], 2, false).geo(14).translate(s * x, dy, dz), 'dark'),
        tag(pod.disc(4.21, 1, 14).translate(s * x, dy, dz), 'dark'),
        tag(new THREE.CylinderGeometry(0.17, 0.2, 0.22, sg(10)).rotateX(Math.PI / 2).translate(s * x, NY + dy, 4.32 + dz), 'dark'),
        tag(body([[4.765, 0], [4.758, 0.045], [4.738, 0.09], [4.705, 0.13], [4.66, 0.16], [4.6, 0.183], [4.52, 0.2], [4.42, 0.205]], 7, { x: s * x, y: NY + dy, z: dz }), 'dark'),
        scoop.geo(8, [false, true]).translate(s * x, dy, dz),
        tag(scoop.disc(4.315, 1, 8).translate(s * x, dy, dz), 'dark'),
        ...(DETAIL ? [
          gills.geo(14).translate(s * x, dy, dz),
          tag(new JetHull([[3.46, 0.719, 0.626, -0.823, -0.1], [3.43, 0.721, 0.628, -0.825, -0.1]], 2.15, false).geo(14).translate(s * x, dy, dz), 'dark'),
        ] : []),
        // Parmak egzozlar: on dört silindirin her biri için, kaportanın çevresinde iki sıra; sivri ucu önde, ağzı geriye açık; çıplak,
        // isli metal (koyu)
        ...(DETAIL ? Array.from({ length: 14 }, (_, i) => {
          const a = Math.PI / 2 + ((i + 0.5) / 14) * Math.PI * 2;
          const z = i % 2 ? 3.62 : 3.7;
          const [px, py] = pod.ring(pod.at(z), a, 0.02);
          const sx = s * (x + px);
          return [
            tag(new THREE.ConeGeometry(0.052, 0.26, sg(4), 1, true).rotateX(Math.PI / 2).translate(sx, py + dy, z + dz), 'dark'),
            tag(new THREE.CircleGeometry(0.05, sg(4)).rotateY(Math.PI).translate(sx, py + dy, z - 0.128 + dz), 'dark'),
          ];
        }).flat() : []),
      ]);
      // Bomba bölmesi: kanadın altında; iki kapak yan kenarlarından menteşeli, açılınca koyu bölme görünür
      const BZ0 = 2.45;
      const BZ1 = 0.45;
      const BA = 0.6;
      const BOT = -Math.PI / 2;
      const bay: Geo[] = [
        tag(H.patch(1, BZ0, BZ1, BOT - BA, BOT + BA, 0.004), 'dark'),
        ...both((sd) => {
          const a0 = sd > 0 ? BOT : BOT - BA;
          const a1 = sd > 0 ? BOT + BA : BOT;
          const hp = H.pt((BZ0 + BZ1) / 2, sd > 0 ? a1 : a0, 0.01, 1);
          return joint(sd > 0 ? 'bayL' : 'bayR', [hp[0], hp[1], (BZ0 + BZ1) / 2], [H.patch(1, BZ0, BZ1, a0, a1, 0.012, -0.03)], false, [0, 0, sd]);
        }),
      ];
      // Bendix sırt tareti: gövdeye oturan halka, metal etek, cam kubbe (namlu yarıklarının iki yanında çerçeve); iki 12,7 mm geriye
      const TZ = 3.12;
      const TY = 1.13;
      const DR = 0.47;
      const DS = 0.55;
      const arc = (pts: (t: number) => THREE.Vector3, n: number, t0: number, t1: number) => polyTube(Array.from({ length: n + 1 }, (_, k) => pts(t0 + ((t1 - t0) * k) / n)), 0.011);
      const topTurret: Geo[] = [
        ...(DETAIL ? [tag(new THREE.TorusGeometry(0.5, 0.028, 4, sg(14)).rotateX(Math.PI / 2).translate(0, TY + 0.015, TZ), 'dark')] : []),
        new THREE.CylinderGeometry(DR - 0.005, 0.495, 0.15, sg(16), 1, true).translate(0, TY + 0.075, TZ),
        tag(new THREE.SphereGeometry(DR, sg(14), sg(6), 0, Math.PI * 2, 0, Math.PI / 2).scale(1, DS, 1).translate(0, TY + 0.15, TZ), 'glass'),
        ...(DETAIL ? [
          new THREE.TorusGeometry(DR + 0.003, 0.014, 4, sg(14)).rotateX(Math.PI / 2).translate(0, TY + 0.152, TZ),
          arc((t) => v(Math.cos(t) * (DR + 0.006), TY + 0.15 + DS * (DR + 0.006) * Math.sin(t), TZ), 8, 0.12, Math.PI - 0.12),
          ...[1, -1].map((s) => {
            const r = Math.sqrt(DR * DR - 0.15 * 0.15) + 0.006;
            return arc((t) => v(s * 0.15, TY + 0.15 + DS * r * Math.sin(t), TZ + r * Math.cos(t)), 8, 0.12, Math.PI - 0.12);
          }),
        ] : []),
        ...[1, -1].map((s) => tag(rod(v(s * 0.15, TY + 0.25, TZ + 0.05), v(s * 0.15, TY + 0.27, TZ - 1.12), 0.017, 5), 'dark')),
      ];
      // Kuyruk nişancısının camlı başlığı
      const TH = new JetHull([[-7.42, 0.1, 0.63, 0.52, 0.56], [-7.52, 0.2, 0.75, 0.5, 0.56], [-7.64, 0.27, 0.85, 0.5, 0.56], [-7.76, 0.28, 0.89, 0.5, 0.56], [-7.88, 0.24, 0.83, 0.5, 0.56], [-7.98, 0.16, 0.7, 0.5, 0.54], [-8.04, 0.06, 0.58, 0.5, 0.52]] as JetSec[], 2.4, 1);
      // Düşük ayrıntıda dikey kuyruğun seyrek çizgileri
      const FIN_LO: [number, number][] = [[-0.24, -6.85], [-0.09, -6.44], [0.137, -5.94], [0.45, -5.84], [1.89, -6.19], [2.3, -6.38], [2.392, -6.62]];
      const RUD_LO: [number, number][] = [[-0.268, -6.93], [-0.144, -7.55], [0.2, -7.67], [1.9, -7.67], [2.3, -7.2], [2.392, -6.89]];
      // Bombacı burunda (cam burundan görünür)
      canopySink.push({ z: 7.2, len: 0.7, h: 0.42, y: -0.2, w: 0.4, bubble: true });
      const waist = (sd: number, z0: number, z1: number): Geo[] => [
        ...win(sd, z0, z1, -0.15, 0.48, 0.018, 3),
        // Rüzgârlık penceresinin üstünde, tüfek alttan geriye
        ...(DETAIL ? [line(sd, z0 + 0.05, z1 - 0.05, 0.56, 0.56, 0.016, 5)] : []),
        tag(rod(v(...H.pt(z1 + 0.25, 0.04, 0.02, sd)), v(...H.pt(z1 - 0.5, 0.04, 0.17, sd)), 0.016, 5), 'dark'),
      ];
      const solids: Geo[] = [
        H.geo(DETAIL ? 14 : 12, [false, false]),
        tag(H.disc(6.27, 1, 14), 'dark'),
        tag(H.disc(-8.15, -1, 14), 'dark'),
        // Nişancı burnu: cam kabuk, üstünde metal çerçeveler; altı metal, önde top levhası, altta nişan camının çerçevesi
        ...noseGlass(NOSE, [], [], undefined, 2.4),
        ...glazedNose(NOSE, !DETAIL ? { rings: [], ribs: [], ribZ: [7.78, 6.29], p: 2.4, metal: [[7.72, 6.311, -Math.PI / 2, -0.12]] } : {
          rings: [6.285], ribs: [1.06, 0.55, -0.12], ribZ: [7.78, 6.29], r: 0.017, w: 0.026, p: 2.4,
          metal: [[7.72, 6.311, -Math.PI / 2, -0.12]],
          zLines: [
            [[7.78, -Math.PI / 2], [7.78, -0.8], [7.78, -0.12], [7.78, 0.6], [7.78, Math.PI / 2]],
            [[7.39, -0.12], [7.39, 0.55], [7.39, 1.06], [7.39, Math.PI / 2]],
            [[6.845, -0.12], [6.845, 0.55], [6.845, 1.06], [6.845, Math.PI / 2]],
          ],
          front: [
            [[0.243, 0.274], [0.215, 0.205], [0.19, 0.14]],
            [[0.19, -0.17], [0.168, -0.21], [0.145, -0.25]],
            [[0.145, -0.25], [0.145, -0.47], [0.145, -0.69]],
            [[0, -0.69], [0.07, -0.69], [0.145, -0.69]],
            [[0.215, 0.2], [0.32, 0.2], [0.42, 0.2]],
            [[0.19, -0.2], [0.3, -0.2], [0.42, -0.2]],
          ],
          frontMetal: [[[0, 0.14], [0.19, 0.14], [0.19, -0.17], [0, -0.17]]],
        }),
        ...socket(onNose(0, -0.014), v(0, -0.03, 1).normalize(), 0.5),
        ...socket(onNose(-0.36, -0.24), v(-0.04, 0, 1).normalize(), 0.3, 0.05),
        // Burnun yanlarında pitot boruları, camın arkasında küçük pencere; altta telsiz pusulasının damlası
        ...(DETAIL ? both((s) => {
          const a = v(...H.pt(5.88, 0.4, -0.01, s));
          return [tag(polyTube([a, a.clone().add(v(s * 0.05, 0, 0.02)), a.clone().add(v(s * 0.055, 0, 0.36))], 0.014), 'dark')];
        }) : []),
        ...both((sd) => win(sd, 6.15, 5.97, 0.3, 0.46, 0.01, 1)),
        ...(DETAIL ? [
          tag(rod(v(0.12, H.botY(6.18, 0.12) + 0.03, 6.18), v(0.12, -1.1, 6.2), 0.015, 4), 'dark'),
          body([[6.4, 0], [6.36, 0.035], [6.28, 0.055], [6.16, 0.05], [6.06, 0]], 6, { x: 0.12, y: -1.12 }),
        ] : []),
        // Kokpit: ortadan bölünmüş eğik ön cam, yanlarda küçük ön ve iki büyük pencere, tavanda iki cam
        tag(H.patch(1, 5.93, 5.7, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.004, null, 3), 'dark'),
        ...(DETAIL ? [
          tag(H.patch(1, 5.93, 5.7, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.009, null, 3), 'glass'),
          frame(1, rect(5.93, 5.7, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 4), 0.02),
          ...[Math.PI / 2, Math.PI / 2 - 0.36, Math.PI / 2 + 0.36].map((a) => line(1, 5.93, 5.7, a, a, 0.016, 3)),
        ] : []),
        ...both((sd) => [
          ...win(sd, 5.67, 5.49, 0.75, 1.1, 0.014),
          ...win(sd, 5.42, 4.93, 0.38, 0.95, 0.018),
          ...win(sd, 4.87, 4.45, 0.38, 0.95, 0.018),
        ]),
        tag(H.patch(1, 5.44, 4.96, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.004, null, 3), 'dark'),
        ...(DETAIL ? [
          tag(H.patch(1, 5.44, 4.96, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.009, null, 3), 'glass'),
          frame(1, rect(5.44, 4.96, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 4), 0.018),
          line(1, 5.44, 4.96, Math.PI / 2, Math.PI / 2, 0.015, 3),
          line(1, 5.2, 5.2, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.015, 4),
        ] : []),
        // Anten telleri dikey kuyrukların tepesinden kokpitin arkasındaki iki kısa direğe
        ...both((s) => {
          const y0 = H.topY(4.15, 0.36);
          return [
            tag(rod(v(s * 0.36, y0 - 0.05, 4.15), v(s * 0.36, y0 + 0.12, 4.12), 0.014, 4), 'dark'),
            tag(rod(v(s * 0.36, y0 + 0.12, 4.12), v(s * 3.33, 2.38, -6.64), 0.005, 3), 'dark'),
          ];
        }),
        ...topTurret,
        // Tepede telsiz pusulasının iki damlası, arkada kaçış kapağı
        ...both((s) => [body([[2.02, 0], [1.97, 0.045], [1.86, 0.065], [1.72, 0.055], [1.6, 0]], 6, { x: s * 0.27, y: H.topY(1.8, 0.27) + 0.025, sy: 0.75 })]),
        H.patch(1, 0.02, -0.99, Math.PI / 2 - 0.42, Math.PI / 2 + 0.42, 0.007),
        ...bay,
        // Bel nişancıları: sol pencere geride, sağdaki önde; karında anten
        ...waist(1, -1.41, -2.33),
        ...waist(-1, -0.7, -1.46),
        ...(DETAIL ? [tag(rod(v(0, H.botY(-1.0, 0) + 0.02, -1.0), v(0, H.botY(-1.0, 0) - 0.34, -1.14), 0.011, 4), 'dark')] : []),
        // Kuyruk nişancı yeri: yanlarda ve arkada çerçeveli camlar, altında iki 12,7 mm'nin ağzı; tepesinde camlı başlık
        ...both((sd) => win(sd, -7.72, -8.05, -0.2, 0.95, 0.014)),
        tag(H.patch(1, -7.97, -8.13, 0.55, Math.PI - 0.55, 0.004, null, 2), 'dark'),
        ...(DETAIL ? [tag(H.patch(1, -7.97, -8.13, 0.55, Math.PI - 0.55, 0.009, null, 2), 'glass')] : []),
        ...[1, -1].map((s) => tag(rod(v(s * 0.07, 0.36, -8.05), v(s * 0.07, 0.36, -8.72), 0.017, 5), 'dark')),
        tag(TH.geo(12, [false, false]), 'glass'),
        ...(DETAIL ? [
          ...[-7.6, -7.84].map((z) => {
            const [, w, top, , wy] = TH.at(z);
            return polyTube(Array.from({ length: 9 }, (_, k) => {
              const t = (k / 8) * Math.PI;
              return v(Math.cos(t) * (w + 0.008), wy + (top - wy + 0.008) * Math.sin(t) ** 0.83, z);
            }), 0.012);
          }),
          polyTube([-7.44, -7.6, -7.76, -7.92, -8.02].map((z) => v(0, TH.at(z)[2] + 0.01, z)), 0.012),
        ] : []),
        // Kuyruk tamponu
        body([[-6.72, 0], [-6.78, 0.05], [-6.9, 0.08], [-7.02, 0.07], [-7.1, 0]], 6, { y: -0.33, sx: 0.7 }),
        ...podAt(2.96, 0, 0),
        ...planWing(DETAIL ? WR : WR.filter((r) => r[0] !== 9.9 && r[0] !== 10.25), { xh: 0.83, span: [6.3, 9.6] }),
        ...rowFlap(WR, 0.85, 2.25, 0.75),
        ...rowFlap(WR, 3.68, 6.2, 0.75),
        ...leSlot(4.0, 4.45, 0.1, 'dark'),
        ...leSlot(5.92, 6.28, 0.13, 'glass'),
        ...planWing(DETAIL ? TR : TR.filter((r) => r[0] !== 2.85), { xh: 0.53, span: [0.3, 3.1], name: 'elevator' }),
        // Dikey kuyruklar yatay kuyruğun uçlarında; hücum kenarının dibinde mermi biçimli kaporta
        ...(DETAIL ? [
          ...hingedFin(H, [[-0.24, -6.85], [-0.09, -6.44], [0.03, -6.07], [0.137, -5.94], [0.45, -5.84], [1.89, -6.19], [2.3, -6.37], [2.392, -6.62]], [[-0.268, -6.93], [-0.17, -7.45], [0.05, -7.67], [1.9, -7.67], [2.27, -7.33], [2.392, -6.89]], -6.87, 0.17, 0.08, 3.33, 'rudder'),
          ...hingedFin(H, [[-0.24, -6.85], [-0.09, -6.44], [0.03, -6.07], [0.137, -5.94], [0.45, -5.84], [1.89, -6.19], [2.3, -6.37], [2.392, -6.62]], [[-0.268, -6.93], [-0.17, -7.45], [0.05, -7.67], [1.9, -7.67], [2.27, -7.33], [2.392, -6.89]], -6.87, 0.17, 0.08, -3.33, 'rudderR'),
        ] : [3.33, -3.33].flatMap((x) => hingedFin(H, FIN_LO, RUD_LO, -6.87, 0.17, 0.08, x, x > 0 ? 'rudder' : 'rudderR'))),
        ...both((s) => [body([[-5.48, 0], [-5.54, 0.04], [-5.66, 0.065], [-5.82, 0.072], [-5.96, 0.06]], 6, { x: s * 3.33, y: 0.653 })]),
        ...noseWheel(-0.98, 5.84, -1.93, 5.98, 0.33, 0.16),
      ];
      return {
        solids,
        props: [{ z: 4.515, x: 2.96, y: -0.093, r: 1.92, blades: 3 }, { z: 4.515, x: -2.96, y: -0.093, r: 1.92, blades: 3 }],
        markZ: -3.3,
        markR: 0.45,
        soot: [[3.66, 0.05, 3.5, 2.4], [2.26, 0.05, 3.5, 2.4], [2.96, 0.6, 3.5, 2.0]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [10.33, 0.04, 1.72], kind: 'red' },
          { p: [-10.33, 0.04, 1.72], kind: 'green' },
          { p: [0, 0.43, -8.13], kind: 'white' },
          { p: [6.1, 0.08, 2.74], kind: 'landing' },
          { p: [-6.1, 0.08, 2.74], kind: 'landing' },
        ],
      };
    }
    case 'b17': {
      // B-17E Flying Fortress (1941): T.O. 01-20EE-2'nin ölçülü üç görünüş çiziminden (55,4 piksel/m; taramanın 0,2° eğikliği
      // yüksekliklerde düzeltildi) ve fotoğraflardan (Swamp Ghost'un burun iskeleti, My Gal Sal, 41-2539). Eksen çizimin gövde
      // referans çizgisi, burun ucu z 11,25.
      // Burun: on panelli, çerçeveli pleksiglas kubbe (tepede orta dikme ve iki yana çapraz, ortada yatay kuşak, altta V biçimli
      // nişan camı, yanlarında küçük paneller), üç top yuvası; arkasındaki metal bölümde yan pencereler, yanak topu, tepede top
      // yuvası, altta telsiz pusulasının damla kaportası ve iki pitot. Kokpit gövdeyle aynı hizada (kabarcık yok): ortadan bölünmüş
      // eğik ön cam, yanlarda üçer pencere, tavanda iki pencere. Arkasında Sperry sırt tareti (metal alt halka, çerçeveli cam
      // başlık, iki 12,7 mm), telsiz odasının açık kapağı ve tüfeği, karında Sperry küre tareti, bel nişancılarının açık
      // pencereleri. Sırttan başlayan uzun yüzgeç ve büyük dümen; kuyruk ucunda E'nin iki tüfekli nişancı yeri. Kanat 4,5°
      // dihedralli; dört Wright Cyclone uzun nasellerde (altta turbo), naselin üstü kanadın üstünden firar kenarına iner. Ana takım
      // öne, nasele toplanır (teker yarı dışarıda); kuyruk tekeri öne toplanır.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Gövde kesitleri; son sekizi kuyruk nişancısının yeri: dümenin altında, üstü dümenin alt kenarına dek, arkası eğik camla koniye iner
      const H = new JetHull([
        [10.62, 0.72, 0.69, -0.67, 0.06], [10.3, 0.82, 0.78, -0.8, 0.05], [9.9, 0.91, 0.85, -0.9, 0.05], [9.45, 1.0, 0.91, -0.99, 0.06],
        [9.0, 1.06, 0.96, -1.05, 0.08], [8.62, 1.1, 1.04, -1.09, 0.1], [8.3, 1.12, 1.24, -1.11, 0.12], [8.0, 1.13, 1.35, -1.12, 0.13],
        [7.6, 1.14, 1.4, -1.13, 0.14], [6.9, 1.14, 1.43, -1.14, 0.15], [5.5, 1.14, 1.46, -1.15, 0.15], [4.2, 1.14, 1.47, -1.16, 0.15],
        [3.1, 1.14, 1.44, -1.16, 0.15], [2.0, 1.13, 1.32, -1.15, 0.12], [1.2, 1.125, 1.2, -1.12, 0.09], [0.4, 1.12, 1.135, -1.065, 0.05],
        [-0.9, 1.1, 1.13, -0.96, 0.06], [-2.3, 1.045, 1.09, -0.87, 0.09], [-3.7, 0.98, 1.08, -0.73, 0.14], [-5.2, 0.9, 1.06, -0.59, 0.2],
        [-6.6, 0.79, 1.06, -0.5, 0.26], [-8.0, 0.67, 1.06, -0.35, 0.33], [-8.8, 0.635, 1.17, -0.26, 0.38], [-9.4, 0.61, 1.23, -0.19, 0.41],
        [-10.0, 0.585, 1.25, -0.13, 0.42], [-10.35, 0.56, 1.2, -0.1, 0.42], [-10.56, 0.535, 0.97, -0.08, 0.4], [-10.8, 0.5, 0.82, -0.06, 0.36],
        [-11.0, 0.46, 0.7, -0.04, 0.31], [-11.12, 0.41, 0.58, -0.02, 0.26], [-11.2, 0.33, 0.44, 0.01, 0.21], [-11.26, 0.2, 0.27, 0.05, 0.15],
      ] as JetSec[], 2.2, true, 2.35);
      // Burun kubbesi: önü küt (çizimde ön yüz neredeyse dik), arkası gövdenin ilk kesiti
      const NOSE: JetSec[] = [
        [11.255, 0.24, 0.32, -0.14, 0.09], [11.235, 0.36, 0.43, -0.25, 0.09], [11.19, 0.44, 0.5, -0.33, 0.09], [11.1, 0.51, 0.555, -0.42, 0.09],
        [10.98, 0.58, 0.6, -0.52, 0.08], [10.84, 0.645, 0.64, -0.6, 0.07], [10.7, 0.7, 0.675, -0.655, 0.06], [10.62, 0.72, 0.69, -0.67, 0.06],
      ];
      const NG = new JetHull(NOSE, 2.2);
      // Önden görünüşteki noktanın kubbedeki yeri (en öndeki z)
      const onNose = (x: number, y: number): THREE.Vector3 => {
        const inside = (z: number) => {
          const [, w, t, b, wy] = NG.at(z);
          const h = y >= wy ? t - wy : wy - b;
          return (Math.abs(x) / w) ** 2.2 + (Math.abs(y - wy) / h) ** 2.2 <= 1;
        };
        let lo = 10.62;
        let hi = 11.255;
        for (let i = 0; i < 22; i++) {
          const m = (lo + hi) / 2;
          if (inside(m)) lo = m;
          else hi = m;
        }
        return v(x, y, lo);
      };
      const Z1 = v(0, 0, 1);
      // Top yuvası: kubbede ya da gövdede halka ve küre, içinden namlu
      // (düşük ayrıntıda yalnız namlu)
      const socket = (p: THREE.Vector3, d: THREE.Vector3, len: number, r = 0.075): Geo[] => {
        const q = new THREE.Quaternion().setFromUnitVectors(Z1, d);
        return [
          ...(DETAIL ? [
            tag(new THREE.TorusGeometry(r, 0.02, 4, sg(6)).applyQuaternion(q).translate(p.x, p.y, p.z), 'dark'),
            tag(new THREE.SphereGeometry(r * 0.78, sg(5), sg(3)).translate(p.x, p.y, p.z), 'dark'),
          ] : []),
          tag(rod(p, p.clone().addScaledVector(d, len), 0.012, 5), 'dark'),
        ];
      };
      const noseGun = (x: number, y: number): Geo[] => socket(onNose(x, y), v(x * 0.3, (y - 0.08) * 0.18, 1).normalize(), 0.42);
      // Gövdede z-açı dikdörtgeni (açı: 0 yan, π/2 üst) ve çevresinde çerçeve
      const rect = (z0: number, z1: number, a0: number, a1: number, n = 3): [number, number][] => {
        const out: [number, number][] = [];
        for (let i = 0; i <= n; i++) out.push([z0 + ((z1 - z0) * i) / n, a0]);
        for (let i = 1; i <= n; i++) out.push([z1, a0 + ((a1 - a0) * i) / n]);
        for (let i = 1; i <= n; i++) out.push([z1 + ((z0 - z1) * i) / n, a1]);
        for (let i = 1; i < n; i++) out.push([z0, a1 + ((a0 - a1) * i) / n]);
        return out;
      };
      const edge = (sd: number, pts: [number, number][], r: number, off = 0.013) => tag(polyTube(pts.map(([z, a]) => v(...H.pt(z, a, off, sd))), r, true), 'dark');
      // Pencere: koyu iç, üstünde cam, çevresinde çerçeve (cam ve çerçeve yalnız ayrıntılı modelde)
      const win = (sd: number, z0: number, z1: number, a0: number, a1: number, r = 0.012, n = 2): Geo[] => [
        tag(H.patch(sd, z0, z1, a0, a1, 0.004, null, n), 'dark'),
        ...(DETAIL ? [tag(H.patch(sd, z0, z1, a0, a1, 0.009, null, n), 'glass'), edge(sd, rect(z0, z1, a0, a1, n + 1), r)] : []),
      ];
      // Açık pencere (bel nişancıları, telsiz kapağı): yalnız koyu iç ve çerçeve
      const hole = (sd: number, z0: number, z1: number, a0: number, a1: number, r = 0.016): Geo[] => [
        tag(H.patch(sd, z0, z1, a0, a1, 0.005, null, 2), 'dark'),
        ...(DETAIL ? [edge(sd, rect(z0, z1, a0, a1, 3), r)] : []),
      ];
      // Kanat: kök gövde yanında (çizimde 1,40 m), hücum kenarı 8,8° geri, firar kenarı 6,8° öne; 4,5° dihedral; uç yuvarlak.
      // Kalınlık kökte NACA 0018, uçta 0010
      const WR = [[1.4, -0.45, 6.55, 5.8, 1.04], [3.05, -0.32, 6.295, 5.348, 0.91], [6.55, -0.045, 5.753, 4.389, 0.657], [10.0, 0.227, 5.219, 3.444, 0.446], [13.0, 0.463, 4.754, 2.621, 0.293], [15.0, 0.62, 4.44, 2.07, 0.207], [15.4, 0.652, 4.31, 1.76, 0.17], [15.7, 0.675, 3.95, 0.94, 0.1], [15.82, 0.685, 3.67, 0.32, 0.04]] as WingRow[];
      // Yatay kuyruk: 13,1 m açıklık, hücum kenarı geri ok açılı, firar kenarı neredeyse düz, uçları yuvarlak
      const TR = [[0.5, 0.48, -5.83, 3.29, 0.38], [1.0, 0.48, -5.9, 3.18, 0.36], [3.0, 0.48, -6.4, 2.53, 0.29], [5.0, 0.48, -6.9, 1.87, 0.22], [5.66, 0.48, -7.08, 1.66, 0.2], [6.1, 0.48, -7.23, 1.4, 0.17], [6.4, 0.48, -7.52, 0.81, 0.11], [6.53, 0.48, -7.8, 0.26, 0.05]] as WingRow[];
      // Dikey kuyruk: sırttan (z 0,7) başlayan uzun yüzgeç, tepesi 4,95 m; dümenin menteşesi hafif eğik (ortası alındı)
      const FIN: [number, number][] = [[1.14, 0.69], [1.31, -1.04], [1.52, -2.56], [1.68, -3.86], [1.83, -4.72], [1.96, -5.16], [2.12, -5.59], [2.39, -6.02], [2.77, -6.46], [3.3, -6.89], [3.64, -7.11], [4.15, -7.32], [4.46, -7.54], [4.67, -7.76], [4.84, -7.97], [4.91, -8.19], [4.95, -8.44]];
      const RUD: [number, number][] = [[1.21, -10.24], [1.9, -10.13], [2.43, -10.05], [3.3, -9.91], [4.1, -9.62], [4.45, -9.4], [4.71, -9.1], [4.85, -8.9]];
      // Hücum kenarında yağ soğutucusu ve ara soğutucu ağızları: gövdenin yanında ve iki nasel arasında
      const leSlot = (x0: number, x1: number, h: number): Geo[] => [1, -1].map((s) => {
        const a = rowAt(WR, x0);
        const b = rowAt(WR, x1);
        const lo0 = v(s * a[0], a[1] - h / 2, a[2] + 0.01);
        const lo1 = v(s * b[0], b[1] - h / 2, b[2] + 0.01);
        const hi0 = v(s * a[0], a[1] + h / 2, a[2] + 0.01);
        const hi1 = v(s * b[0], b[1] + h / 2, b[2] + 0.01);
        const g = new THREE.BufferGeometry().setFromPoints(s > 0 ? [lo0, lo1, hi0, hi0, lo1, hi1] : [lo0, hi0, lo1, hi0, hi1, lo1]);
        g.computeVertexNormals();
        return tag(g, 'dark');
      });
      // Wright Cyclone kaportası (yerel: z kaporta dudağından, y motor ekseninden) ve arkasındaki uzun nasel: üstü kanadın üstünden
      // firar kenarına iner, altında turbo; içteki naselde ana teker yuvası
      const COWL: JetSec[] = [[0, 0.6, 0.6, -0.6, 0], [-0.05, 0.67, 0.67, -0.67, 0], [-0.16, 0.705, 0.705, -0.705, 0], [-0.75, 0.716, 0.716, -0.716, 0], [-1.3, 0.716, 0.716, -0.72, 0], [-1.42, 0.72, 0.72, -0.725, 0]];
      const IN_TAIL: JetSec[] = [[-1.62, 0.7, 0.66, -0.72, -0.02], [-2.4, 0.68, 0.64, -0.76, -0.04], [-3.4, 0.62, 0.6, -0.78, -0.06], [-4.6, 0.5, 0.48, -0.72, -0.08], [-5.7, 0.36, 0.34, -0.6, -0.1], [-6.6, 0.18, 0.2, -0.38, -0.08], [-7.1, 0.04, 0.1, -0.15, -0.04]];
      const OUT_TAIL: JetSec[] = [[-1.62, 0.7, 0.66, -0.72, -0.02], [-2.4, 0.66, 0.6, -0.72, -0.04], [-3.3, 0.56, 0.5, -0.64, -0.06], [-4.3, 0.42, 0.36, -0.5, -0.08], [-5.2, 0.24, 0.22, -0.32, -0.08], [-5.9, 0.05, 0.08, -0.12, -0.06]];
      const shift = (rows: JetSec[], y: number, z: number): JetSec[] => rows.map(([a, w, t, b, wy]) => [a + z, w, t + y, b + y, wy + y]);
      // Motor eksenleri çizimin önden görünüşünden, pervane düzlemleri yandan
      const IN: [number, number, number] = [3.05, -0.3, 8.13];
      const OUT: [number, number, number] = [6.55, 0.02, 7.59];
      const engine = ([NX, NY, ZC]: [number, number, number], tail: JetSec[]): Geo[] => {
        const pod = new JetHull(shift([...COWL, ...tail], NY, ZC), 2.3, 1);
        const ZP = ZC + 0.3;
        return [1, -1].flatMap((s) => [
          pod.geo(14, [false, true]).translate(s * NX, 0, 0),
          // Ağız: içte koyu boru, dipte motor yüzü (yıldız motorun kendisi detay ağında), redüktör
          tag(new JetHull(shift([[-0.01, 0.6, 0.6, -0.6, 0], [-0.17, 0.59, 0.59, -0.59, 0]], NY, ZC), 2.3, false).geo(14).translate(s * NX, 0, 0), 'dark'),
          tag(pod.disc(ZC - 0.12, 1, 14).translate(s * NX, 0, -0.05), 'dark'),
          tag(new THREE.CylinderGeometry(0.27, 0.32, 0.26, sg(12)).rotateX(Math.PI / 2).translate(s * NX, NY, ZC - 0.03), 'dark'),
          ...crudeCyl(DETAIL ? Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2 + Math.PI / 2;
            return tag(new THREE.BoxGeometry(0.14, 0.16, 0.16).rotateZ(a).translate(s * NX + Math.cos(a) * 0.46, NY + Math.sin(a) * 0.46, ZC - 0.12), 'dark');
          }) : []),
          // Hamilton Standard göbeği: kısa, yuvarlak başlıklı
          tag(body([[ZP + 0.3, 0], [ZP + 0.28, 0.08], [ZP + 0.22, 0.15], [ZP + 0.12, 0.2], [ZP - 0.06, 0.22]], 6, { x: s * NX, y: NY }), 'dark'),
          // Kaportanın arkasında soğutma kapakları
          tag(new JetHull(shift([[-1.43, 0.73, 0.73, -0.735, 0], [-1.6, 0.728, 0.69, -0.74, -0.01]], NY, ZC), 2.3, false).geo(14).translate(s * NX, 0, 0), 'dark'),
          // Turbo: naselin altında koyu yuva, geriye bakan egzoz ağzı
          tag(new THREE.CylinderGeometry(0.2, 0.24, 0.1, sg(10)).translate(s * NX, NY - 0.79, ZC - 3.35), 'dark'),
          tag(rod(v(s * NX, NY - 0.83, ZC - 3.3), v(s * NX, NY - 0.86, ZC - 3.9), 0.07, 8), 'dark'),
        ]);
      };
      // Sperry sırt tareti: gövdeye oturan halka, metal alt gövde, sekiz dikmeli cam başlık, tepesinde metal kapak; iki 12,7 mm öne
      const TZ = 6.14;
      const TY = 1.445;
      const RIBS = DETAIL ? 8 : 4;
      const topTurret: Geo[] = [
        tag(new THREE.TorusGeometry(0.55, 0.035, 4, sg(14)).rotateX(Math.PI / 2).translate(0, TY + 0.02, TZ), 'dark'),
        new THREE.CylinderGeometry(0.5, 0.535, 0.36, sg(16), 1, true).translate(0, TY + 0.06, TZ),
        tag(new THREE.SphereGeometry(0.5, sg(14), sg(6), 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.6, 1).translate(0, TY + 0.22, TZ), 'glass'),
        ...Array.from({ length: RIBS }, (_, i) => {
          const a = (i / RIBS) * Math.PI * 2 + Math.PI / RIBS;
          const pts = Array.from({ length: 6 }, (_, k) => {
            const t = (k / 5) * (Math.PI / 2) * 0.9;
            return v(Math.cos(a) * 0.506 * Math.cos(t), TY + 0.22 + 0.6 * 0.506 * Math.sin(t), TZ + Math.sin(a) * 0.506 * Math.cos(t));
          });
          return tag(polyTube(pts, 0.011), 'dark');
        }),
        tag(new THREE.CylinderGeometry(0.12, 0.14, 0.05, sg(8)).translate(0, TY + 0.5, TZ), 'dark'),
        ...(DETAIL ? [
          tag(new THREE.TorusGeometry(0.505, 0.015, 4, sg(14)).rotateX(Math.PI / 2).translate(0, TY + 0.235, TZ), 'dark'),
          tag(new THREE.TorusGeometry(0.438, 0.012, 4, sg(14)).rotateX(Math.PI / 2).translate(0, TY + 0.37, TZ), 'dark'),
        ] : []),
        ...[1, -1].map((s) => tag(rod(v(s * 0.11, TY + 0.25, TZ + 0.3), v(s * 0.11, TY + 0.3, TZ + 1.55), 0.017, 5), 'dark')),
      ];
      // Sperry küre tareti: kanadın firar kenarının hemen arkasında, yarıdan çoğu gövdenin altında (41-2539'un fotoğrafı); nişan
      // camı ve iki 12,7 mm duruşta geriye (biraz aşağı)
      const BZ = 0.05;
      const BY = -1.08;
      const BR = 0.54;
      const gd = v(0, -0.24, -1).normalize();
      const gq = new THREE.Quaternion().setFromUnitVectors(Z1, gd);
      const ballTurret: Geo[] = [
        new THREE.SphereGeometry(BR, sg(12), sg(9)).translate(0, BY, BZ),
        tag(new THREE.TorusGeometry(0.58, 0.03, 4, sg(14)).rotateX(Math.PI / 2).translate(0, H.at(BZ)[3] + 0.02, BZ), 'dark'),
        tag(new THREE.CircleGeometry(0.17, sg(10)).applyQuaternion(gq).translate(0, BY + gd.y * (BR + 0.005), BZ + gd.z * (BR + 0.005)), 'glass'),
        ...(DETAIL ? [tag(new THREE.TorusGeometry(0.17, 0.015, 4, sg(10)).applyQuaternion(gq).translate(0, BY + gd.y * (BR + 0.006), BZ + gd.z * (BR + 0.006)), 'dark')] : []),
        ...[1, -1].map((s) => tag(rod(v(s * 0.15, BY - 0.12, BZ - 0.4), v(s * 0.15, BY - 0.12 + gd.y * 1.0, BZ - 0.4 + gd.z * 1.0), 0.018, 5), 'dark')),
      ];
      const solids: Geo[] = [
        H.geo(16, [true, true]),
        // Burun: kubbe camı ve çerçeveleri (Swamp Ghost'un camsız iskeletinden: tepede orta dikme, iki yana çapraz, merkezin biraz
        // üstünde yatay kuşak; altta çift çerçeveli ters yamuk nişan camı, iki yanında üçer panel), üç top yuvası
        ...noseGlass(NOSE, [], []),
        ...glazedNose(NOSE, {
          rings: [10.655], ribs: [], ribZ: [0, 0], r: 0.02, w: 0.034, p: 2.2,
          front: [
            [[0, 0.72], [0, 0.4], [0, 0.1]],
            [[0, 0.1], [0.36, 0.1], [0.72, 0.1]],
            [[0.19, 0.1], [0.38, 0.28], [0.57, 0.46]],
            [[0.27, 0.1], [0.175, -0.27], [0.08, -0.65]],
            [[0.235, 0.08], [0.145, -0.27], [0.05, -0.62]],
            [[0.215, -0.12], [0.42, -0.21], [0.63, -0.3]],
            [[0.155, -0.34], [0.26, -0.47], [0.37, -0.6]],
          ],
        }),
        tag(H.disc(10.62, 1, 16), 'dark'),
        ...noseGun(-0.42, 0.25),
        ...noseGun(0.4, 0.23),
        ...noseGun(-0.4, -0.4),
        // Metal burun (çizim ve fotoğraflardan, iki yan farklı). Sol: camın arkasında küçük pencere, yanak topunun büyük penceresi,
        // onun üstünde küçük pencere, seyrüseferci penceresi. Sağ: yanak topunun penceresi camın hemen arkasında, arkasında iki
        // seyrüseferci penceresi. Tepede çapraz iki dar pencere, camın arkasında top yuvası, kokpitin önünde küçük pencere
        ...win(1, 10.42, 10.18, 0.04, 0.32),
        ...win(1, 9.79, 9.44, 0.02, 0.36),
        ...socket(v(...H.pt(9.615, 0.19, 0.012, 1)), v(0.42, 0.02, 1).normalize(), 0.42),
        ...win(1, 9.72, 9.45, 0.86, 1.1),
        ...win(1, 9.14, 8.83, 0.02, 0.34),
        ...win(-1, 10.36, 9.98, 0.02, 0.34),
        ...socket(v(...H.pt(10.17, 0.18, 0.012, -1)), v(-0.42, 0.02, 1).normalize(), 0.42),
        ...win(-1, 9.12, 8.74, 0.02, 0.36),
        ...win(-1, 8.5, 8.12, 0.04, 0.34),
        ...[1, -1].flatMap((sd) => win(sd, 10.15, 9.92, 1.0, 1.24, 0.01)),
        ...socket(v(...H.pt(10.46, Math.PI / 2, 0.01)), v(0, 0.3, 1).normalize(), 0.45, 0.065),
        ...win(1, 8.98, 8.74, Math.PI / 2 - 0.17, Math.PI / 2 + 0.17, 0.01),
        // Telsiz pusulasının damla kaportası burnun altında, iki J pitot
        body([[9.98, 0], [9.95, 0.045], [9.9, 0.075], [9.82, 0.1], [9.72, 0.117], [9.6, 0.121], [9.5, 0.112], [9.42, 0.085], [9.37, 0.05], [9.34, 0]], 6, { y: -1.14, sx: 0.85 }),
        tag(rod(v(0, H.at(9.7)[3] + 0.03, 9.7), v(0, -1.08, 9.68), 0.03, 6), 'dark'),
        ...(DETAIL ? [1, -1] : []).map((s) => {
          const a = v(...H.pt(10.0, -0.72, -0.02, s));
          return tag(polyTube([a, a.clone().add(v(s * 0.06, -0.15, 0.01)), a.clone().add(v(s * 0.07, -0.18, 0.06)), a.clone().add(v(s * 0.07, -0.185, 0.34))], 0.012), 'dark');
        }),
        // Kokpit: ortadan bölünmüş eğik ön cam, yanlarda üçer pencere, tavanda iki pencere
        tag(H.patch(1, 8.5, 8.0, Math.PI / 2 - 0.52, Math.PI / 2 + 0.52, 0.004, null, 3), 'dark'),
        ...(DETAIL ? [tag(H.patch(1, 8.5, 8.0, Math.PI / 2 - 0.52, Math.PI / 2 + 0.52, 0.009, null, 3), 'glass')] : []),
        ...(DETAIL ? [edge(1, rect(8.5, 8.0, Math.PI / 2 - 0.52, Math.PI / 2 + 0.52, 4), 0.02)] : []),
        tag(polyTube([8.5, 8.33, 8.16, 8.0].map((z) => v(...H.pt(z, Math.PI / 2, 0.016))), 0.02), 'dark'),
        ...[1, -1].flatMap((sd) => [
          ...win(sd, 8.46, 8.04, 0.62, 1.03, 0.016),
          ...win(sd, 7.98, 7.32, 0.6, 1.06, 0.016),
          ...win(sd, 7.22, 6.86, 0.6, 1.02, 0.016),
          ...win(sd, 7.92, 7.5, 1.27, 1.45, 0.012),
        ]),
        // Anten direği kokpitin tavanında, teli dikey kuyruğun tepesine (sırt taretinin üstünden geçer)
        mastRod(1.44, 5.42, 1.8, 5.3, 0.018),
        tag(rod(v(0, 1.8, 5.3), v(0, 4.85, -8.6), 0.005, 3), 'dark'),
        ...topTurret,
        // Telsiz odası: tavanda açık kapak ve tek 12,7 mm, iki yanında küçük pencere
        ...hole(1, 1.95, 1.2, Math.PI / 2 - 0.3, Math.PI / 2 + 0.3),
        tag(rod(v(0, 1.15, 1.6), v(0, 1.62, 0.42), 0.017, 5), 'dark'),
        ...[1, -1].flatMap((sd) => win(sd, 1.85, 1.5, 0.55, 0.85)),
        ...ballTurret,
        // Bel nişancıları: açık pencereler (1 × 0,5 m, karşılıklı), tüfekler dışarı ve biraz geriye. Sağda arkalarında giriş kapısı
        // ve küçük penceresi; karnın altında iki kısa anten direği
        ...[1, -1].flatMap((sd) => [
          ...hole(sd, -2.1, -3.08, 0.13, 0.65),
          tag(rod(v(sd * 0.74, 0.48, -2.6), v(sd * 1.62, 0.55, -2.92), 0.017, 5), 'dark'),
        ]),
        ...(DETAIL ? [edge(-1, rect(-3.95, -4.75, -0.55, 0.5, 3), 0.008, 0.008)] : []),
        ...win(-1, -4.18, -4.48, -0.12, 0.16),
        ...(DETAIL ? [-2.5, -4.5] : []).map((z) => tag(rod(v(0, H.at(z)[3] + 0.02, z), v(0, H.at(z)[3] - 0.24, z - 0.04), 0.012, 4), 'dark')),
        // Kuyruk nişancı yeri: dümenin altında iki yanda düz pencere, arkada eğik cam; konik ucun tepesinden iki 12,7 mm
        ...[1, -1].flatMap((sd) => win(sd, -10.0, -10.42, 0.6, 1.2)),
        tag(H.patch(1, -10.37, -10.56, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.004, null, 2), 'dark'),
        ...(DETAIL ? [tag(H.patch(1, -10.37, -10.56, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.009, null, 2), 'glass')] : []),
        tag(new THREE.CircleGeometry(0.17, sg(12)).scale(1.15, 0.62, 1).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(Z1, v(0, 0.5, -0.87).normalize())).translate(0, 0.457, -11.205), 'dark'),
        ...[1, -1].map((s) => tag(rod(v(s * 0.11, 0.45, -10.9), v(s * 0.11, 0.45, -11.82), 0.017, 5), 'dark')),
        ...engine(IN, IN_TAIL),
        ...engine(OUT, OUT_TAIL),
        ...planWing(WR, { xh: 0.78, span: [9.8, 15.0] }),
        ...rowFlap(WR, 1.45, 9.6, 0.8),
        ...leSlot(1.6, 2.28, 0.13),
        ...leSlot(4.0, 5.5, 0.14),
        ...planWing(TR, { xh: 0.57, span: [0.5, 5.66], name: 'elevator' }),
        ...hingedFin(H, FIN, RUD, -8.82, 0.3, 0.08),
        ...retractTailWheel(-6.1, -0.93, 0.33, 0.19, -0.42, -5.55),
      ];
      return {
        solids,
        props: [{ z: IN[2] + 0.3, x: IN[0], y: IN[1], r: 1.765, blades: 3 }, { z: IN[2] + 0.3, x: -IN[0], y: IN[1], r: 1.765, blades: 3 }, { z: OUT[2] + 0.3, x: OUT[0], y: OUT[1], r: 1.765, blades: 3 }, { z: OUT[2] + 0.3, x: -OUT[0], y: OUT[1], r: 1.765, blades: 3 }],
        markZ: -0.95,
        markR: 0.62,
        soot: [[IN[0], IN[1] - 0.86, IN[2] - 4.2, 1.6], [OUT[0], OUT[1] - 0.8, OUT[2] - 4.0, 1.4]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [15.8, 0.69, 3.55], kind: 'red' },
          { p: [-15.8, 0.69, 3.55], kind: 'green' },
          { p: [0, 0.24, -11.28], kind: 'white' },
          { p: [8.47, 0.106, 5.44], kind: 'landing' },
          { p: [-8.47, 0.106, 5.44], kind: 'landing' },
        ],
      };
    }
    case 'seafury': {
      // Sea Fury FB.11, üç görünüş silüetinden (70 piksel/m). Centaurus yıldız motoru dar ve düzgün kaportada, uzun göbek, beş palalı pervane. Damla kapak, kısa açıklıklı eliptiğe yakın kanat, kanatta dört Hispano. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[1.87,0.629,0.629,-0.557,-0.012],[1.27,0.709,0.686,-0.729,-0.078],[-1.3,0.654,0.871,-0.703,0.021],[-3.01,0.505,0.8,-0.636,0.025],[-5.87,0.154,0.586,-0.343,0.084],[-7.19,0.048,0.4,-0.271,0.038]] as JetSec[], 2.3, true, 2);
      const WR = [[0.45,-0.531,0.629,3.115,0.5],[0.6,-0.52,0.514,2.857,0.48],[1.93,-0.42,0.371,2.671,0.42],[3.6,-0.295,0.257,2.1,0.28],[5,-0.19,0.157,1.471,0.15],[5.6,-0.145,0.014,0.957,0.08],[5.82,-0.129,-0.129,0.642,0.04],[5.85,-0.126,-0.343,0.286,0.012]] as WingRow[];
      const TR = [[0.08,0.486,-6.171,1.172,0.118],[0.3,0.486,-6.171,1.172,0.113],[1.5,0.486,-6.2,1.071,0.083],[1.85,0.486,-6.414,0.715,0.074],[1.95,0.486,-6.7,0.186,0.072]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(1.87, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[1.87, 0.579, 0.579, -0.507, -0.012], [1.77, 0.569, 0.569, -0.497, -0.012]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.39, 0.39, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0.036, 1.77),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.491;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, 0.036 + Math.sin(a) * r, 1.78), 'dark');
          })),
          spinnerRows([[2.7,0],[2.52,0.18],[2.25,0.32],[1.88,0.38]], 0),
          ...stubRow(H, 3, 0.343, 0.17, -0.3, 0.05),
          tag(H.patch(1, -1.679, -3.043, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-1.3,0.196,0.871,0.73,0.841],[-1.729,0.3168,1.186,0.73,1.035]], glass: [[-1.729,0.3168,1.186,0.73,1.035],[-2.014,0.33,1.2,0.73,1.042],[-2.586,0.33,1.057,0.73,0.964],[-3.043,0.12,0.8,0.73,0.823]], aft: [[-3.003,0.11,0.79,0.73,0.823],[-3.183,0.072,0.77,0.73,0.823]], frames: [-1.729], posts: [[0.176,0.831,-1.3],[0.291,1.156,-1.729]], pilot: { z: -2.229, len: 1.35, h: 0.36, y: 0.91, w: 0.3 }, p: 2.2 }),
          
          
          ...planWing(WR, { xh: 0.78, span: [3.4,5.5] }),
          ...rowFlap(WR, 0.7, 3.35, 0.76),
          
          ...[1, -1].flatMap((s) => [[2.05,0.28],[2.6,0.28]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          
          ...planWing(TR, { xh: 0.62, span: [0.3,1.8], name: 'elevator' }),
          ...hingedFin(H, [[0.543,-5.8],[0.686,-6.086],[1.729,-6.657],[2.014,-7.229]], [[-0.3,-7.014],[-0.057,-7.8],[0.229,-7.8],[1.657,-7.657],[2.014,-7.3]], -7.186, 0.13, 0.05),
          ...retractTailWheel(-6.157, -0.343, 0.16, 0.09, -0.129, -5.943),
        ],
        props: [{ z: 2.057, y: 0, r: 1.96, blades: 5 }],
        markZ: -3.1,
        markR: 0.38,
        soot: [[0.58,-0.3,0.95,2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [5.87, -0.126, -0.486], kind: 'red' },
          { p: [-5.87, -0.126, -0.486], kind: 'green' },
          { p: [0, -0.057, -7.82], kind: 'white' },
        ],
      };
    }
    case 'f8f': {
      // F8F-1 Bearcat, Bahriye düzenleme çiziminden (66,7 piksel/m; dikey kuyruk -1 sürümünün boyunda). Kısa, iri burun, küçük gövde, damla kapak; kısa açıklıklı köşeli kanat. Dört palalı büyük pervane, takım içe.
      const H = new JetHull([[2.23,0.692,0.72,-0.255,0.194],[1.75,0.716,0.8,-0.66,0.012],[1.15,0.746,0.9,-0.693,0.04],[0.1,0.733,1.029,-0.75,0.069],[-0.42,0.725,1.094,-0.732,0.108],[-2.42,0.57,0.945,-0.661,0.078],[-3.2,0.453,0.87,-0.55,0.104],[-4.7,0.24,1.006,-0.329,0.285],[-6.08,0.06,0.57,-0.03,0.246]] as JetSec[], 2.3, true, 2);
      const WR = [[0.7,-0.5,0.746,2.294,0.56],[1.54,-0.416,0.626,1.874,0.5],[3.5,-0.22,0.401,1.349,0.28],[5.2,-0.05,0.251,1.244,0.13],[5.4,-0.03,-0.124,0.449,0.04]] as WingRow[];
      const TR = [[0.08,0.495,-4.292,1.454,0.128],[0.2,0.495,-4.322,1.424,0.126],[1.2,0.495,-4.696,1.05,0.104],[2,0.495,-5.041,0.63,0.087],[2.3,0.495,-5.221,0.33,0.081],[2.42,0.495,-5.341,0.105,0.078]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.23, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.23, 0.642, 0.67, -0.205, 0.194], [2.13, 0.632, 0.66, -0.195, 0.194]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.429, 0.429, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0.232, 2.13),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.54;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, 0.232 + Math.sin(a) * r, 2.14), 'dark');
          })),
          spinnerRows([[2.5,0],[2.36,0.13],[2.15,0.17],[2,0.18]], 0),
          ...stubRow(H, 3, 1.525, 0.16, -0.5, 0.05),
          tag(H.patch(1, -0.823, -2.418, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.424,0.196,1.094,0.73,0.952],[-0.873,0.3168,1.439,0.73,1.174]], glass: [[-0.873,0.3168,1.439,0.73,1.174],[-1.248,0.33,1.469,0.73,1.19],[-1.848,0.31,1.319,0.73,1.108],[-2.418,0.1,0.945,0.73,0.902]], aft: [[-2.378,0.092,0.935,0.73,0.902],[-2.558,0.06,0.915,0.73,0.902]], frames: [-0.873], posts: [[0.176,1.054,-0.424],[0.291,1.409,-0.873]], pilot: { z: -1.4, len: 1.35, h: 0.36, y: 0.91, w: 0.3 }, p: 2.2 }),
          
          
          ...planWing(WR, { xh: 0.78, span: [3.3,5.2] }),
          ...rowFlap(WR, 0.7, 3.25, 0.76),
          ...[1, -1].flatMap((s) => [2.05,2.3].map((x: number) => {
            const q = rowAt(WR, x);
            return tag(new THREE.SphereGeometry(1, sg(4), sg(3)).scale(0.022, 0.022, 0.04).translate(s * x, q[1] + 0.012, q[2] - 0.005), 'dark');
          })),
          
          
          ...planWing(TR, { xh: 0.62, span: [0.2,2.2], name: 'elevator' }),
          ...hingedFin(H, [[0.87,-4.621],[1.019,-4.846],[1.994,-5.221],[2.144,-5.446]], [[-0.03,-6.076],[0.72,-6.121],[1.919,-6.046],[2.144,-5.746]], -5.566, 0.14, 0.06),
          ...retractTailWheel(-4.846, -0.66, 0.13, 0.07, -0.255, -4.726),
        ],
        props: [{ z: 2.455, y: 0, r: 1.92, blades: 4 }],
        markZ: -2.6,
        markR: 0.38,
        soot: [[0.58,-0.5,0.75,2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [5.42, -0.03, -0.349], kind: 'red' },
          { p: [-5.42, -0.03, -0.349], kind: 'green' },
          { p: [0, 0.72, -6.141], kind: 'white' },
        ],
      };
    }
    case 'f4u': {
      // F4U-4 Corsair, üç görünüş çiziminden (85 piksel/m). Ters martı kanat: kök aşağı iner, dirsekten yukarı kalkar; kökte koyu soğutma girişleri. Uzun burun, geride kapak, kısa takım dirsekten geriye toplanır.
      const H = new JetHull([[2.29,0.682,0.682,-0.612,-0.017],[1.17,0.729,0.738,-0.753,-0.067],[0.7,0.707,0.763,-0.847,-0.106],[-1.06,0.654,0.859,-0.755,-0.013],[-2.01,0.595,0.859,-0.706,0.014],[-2.54,0.552,0.86,-0.654,0.043],[-3.12,0.48,1.034,-0.598,0.153],[-3.95,0.376,0.925,-0.517,0.146],[-4.89,0.251,0.8,-0.338,0.185],[-6.42,0.083,0.575,-0.046,0.24],[-7.3,0.012,0.329,0.271,0.298]] as JetSec[], 2.3, true, 2);
      const WR = [[0.65,-0.55,0.676,2.705,0.55],[1.4,-0.744,0.676,2.705,0.5],[2.2,-0.95,0.676,2.682,0.42],[3.5,-0.661,0.641,2.47,0.3],[5,-0.327,0.582,2.117,0.17],[5.7,-0.171,0.406,1.647,0.1],[6,-0.105,0.171,1.177,0.06],[6.2,-0.06,-0.124,0.294,0.012]] as WingRow[];
      const TR = [[0.08,0.447,-5.712,1.435,0.138],[0.2,0.447,-5.735,1.389,0.136],[1.4,0.447,-5.853,1.106,0.109],[2.1,0.447,-6.006,0.882,0.093],[2.4,0.447,-6.241,0.471,0.086],[2.5,0.447,-6.476,0.059,0.084]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.29, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.29, 0.632, 0.632, -0.562, -0.017], [2.19, 0.622, 0.622, -0.552, -0.017]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.423, 0.423, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0.035, 2.19),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.532;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, 0.035 + Math.sin(a) * r, 2.2), 'dark');
          })),
          spinnerRows([[2.9,0],[2.7,0.13],[2.45,0.17],[2.28,0.18]], 0),
          ...stubRow(H, 4, 0.994, 0.16, -0.5, 0.05),
          tag(H.patch(1, -1.603, -2.559, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-1.065,0.179,0.859,0.68,0.809],[-1.653,0.288,1.271,0.68,1.059]], glass: [[-1.653,0.288,1.271,0.68,1.059],[-1.829,0.3,1.294,0.68,1.072],[-2.359,0.3,1.176,0.68,1.007],[-2.559,0.14,0.8,0.68,0.8]], aft: [[-2.519,0.129,0.79,0.68,0.8],[-2.699,0.084,0.77,0.68,0.8]], frames: [-1.653,-2.359], posts: [[0.161,0.819,-1.065],[0.265,1.241,-1.653]], pilot: { z: -2.1, len: 1.35, h: 0.36, y: 0.86, w: 0.3 }, p: 2.6 }),
          mastRod(0.8, -3.218, 1.506, -3.218, 0.012),
          tag(rod(new THREE.Vector3(0, 1.506, -3.218), new THREE.Vector3(0, 2.306, -5.359), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.78, span: [3.6,5.8] }),
          ...rowFlap(WR, 0.7, 3.5, 0.78),
          ...[1, -1].flatMap((s) => [2.95,3.2,3.45].map((x: number) => {
            const q = rowAt(WR, x);
            return tag(new THREE.SphereGeometry(1, sg(4), sg(3)).scale(0.022, 0.022, 0.04).translate(s * x, q[1] + 0.012, q[2] - 0.005), 'dark');
          })),
          
          ...[1, -1].map((s) => tag(new THREE.BoxGeometry(0.75, 0.1, 0.04).translate(s * 1.3, -0.688, 0.666), 'dark')),
          ...planWing(TR, { xh: 0.6, span: [0.2,2.2], name: 'elevator' }),
          ...hingedFin(H, [[0.682,-4.747],[0.8,-4.888],[2.212,-5.335],[2.353,-5.653]], [[-0.047,-6.441],[0.271,-6.653],[1.153,-6.476],[2.153,-6.3],[2.329,-5.947]], -5.712, 0.15, 0.06),
          ...retractTailWheel(-5.629, -0.812, 0.16, 0.08, -0.435, -5.535),
        ],
        props: [{ z: 2.429, y: 0, r: 2.04, blades: 4 }],
        markZ: -3.1,
        markR: 0.44,
        soot: [[0.62,-0.5,1,2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.22, -0.06, -0.271], kind: 'red' },
          { p: [-6.22, -0.06, -0.271], kind: 'green' },
          { p: [0, 0.271, -6.673], kind: 'white' },
        ],
      };
    }
    case 'ad4': {
      // AD-4 Skyraider, Bahriye düzenleme çiziminden ve bilinen ölçülerden (çizim küçük). Çok büyük tek motorlu taarruz uçağı: iri gövde, yüksek damla kapak, geniş ve düz kanat, yüksek köşeli kuyruk. Gövde yanlarında açılan hava frenleri, kanatta dört 20 mm top. Takım geriye toplanır.
      const H = new JetHull([[2.42,0.6,0.62,-0.66,-0.02],[2.1,0.63,0.68,-0.72,-0.02],[1.2,0.62,0.82,-0.82,0],[-0.5,0.6,0.95,-0.9,0.02],[-1.8,0.56,0.92,-0.92,0],[-3,0.5,0.8,-0.85,0],[-4.5,0.38,0.62,-0.6,0.02],[-6,0.24,0.48,-0.32,0.08],[-7,0.12,0.38,-0.12,0.14],[-7.8,0.03,0.28,0.02,0.16]] as JetSec[], 2.3, true, 2.05);
      const WR = [[0.45,-0.613,1.34,3.89,0.64],[0.6,-0.6,1.3,3.8,0.62],[2.5,-0.429,1.15,3.5,0.52],[5,-0.204,0.8,2.65,0.34],[7,-0.024,0.5,1.85,0.2],[7.4,0.012,0.35,1.55,0.12],[7.62,0.032,0,0.85,0.015]] as WingRow[];
      const TR = [[0.1,0.5,-6.15,1.67,0.16],[0.3,0.5,-6.15,1.65,0.16],[1.5,0.5,-6.4,1.3,0.14],[2.6,0.5,-6.8,0.8,0.09],[2.9,0.5,-7.1,0.2,0.04]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.42, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.42, 0.55, 0.57, -0.61, -0.02], [2.32, 0.54, 0.56, -0.6, -0.02]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.372, 0.372, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, -0.02, 2.32),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.468;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, -0.02 + Math.sin(a) * r, 2.33), 'dark');
          })),
          spinnerRows([[3.1,0],[2.92,0.18],[2.6,0.27],[2.35,0.29]], 0),
          ...stubRow(H, 4, 1.6, 0.2, -0.2, 0.06),
          tag(H.patch(1, -1, -3.1, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.55, 0.22, 1.0, 0.7, 0.85], [-1.05, 0.36, 1.35, 0.7, 0.95]], glass: [[-1.05, 0.36, 1.35, 0.7, 0.95], [-1.6, 0.4, 1.42, 0.7, 1.0], [-2.4, 0.35, 1.32, 0.7, 0.95], [-3.1, 0.1, 0.88, 0.65, 0.8]], aft: [[-3.05, 0.09, 0.87, 0.65, 0.8], [-3.3, 0.03, 0.8, 0.62, 0.75]], frames: [-1.06], posts: [[0.2, 0.92, -0.55], [0.33, 1.3, -1.05]], pilot: { z: -1.75, len: 1.4, h: 0.38, y: 0.94, w: 0.3 } }),
          
          
          ...planWing(WR, { xh: 0.8, span: [4.8,7] }),
          ...rowFlap(WR, 0.6, 4.75, 0.78),
          
          ...[1, -1].flatMap((s) => [[2.6,0.2],[2.9,0.2]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          ...[1, -1].flatMap((s) => joint(s > 0 ? 'airbrakeL' : 'airbrakeR', [s * H.sideX(-3.0, 0.15), 0.15, -3.0], [H.patch(s, -3.0, -3.9, -0.15, 0.55, 0.012, -0.012)], false, [0, 1, 0])),
          ...planWing(TR, { xh: 0.6, span: [0.3,2.6], name: 'elevator' }),
          ...hingedFin(H, [[0.2,-5.85],[0.4,-6],[0.6,-6.2],[1.5,-6.9],[2.4,-7.35],[2.7,-7.6]], [[-0.2,-8],[0.3,-8.35],[1.5,-8.3],[2.4,-8],[2.72,-7.75]], -7.62, 0.16, 0.07),
          ...retractTailWheel(-6.6, -0.5, 0.14, 0.09, -0.25, -6.45),
        ],
        props: [{ z: 2.62, y: 0, r: 2.06, blades: 4 }],
        markZ: -3.8,
        markR: 0.42,
        soot: [[0.68,-0.2,1.2,2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.64, 0.032, -0.425], kind: 'red' },
          { p: [-7.64, 0.032, -0.425], kind: 'green' },
          { p: [0, 0.3, -8.37], kind: 'white' },
        ],
      };
    }
    case 'a26': {
      // A-26B Invader, üç görünüş çiziminden (46,2 piksel/m). Düz, silahlı burun, tek pilot kapağı, ince laminer kanat, iki büyük R-2800 motoru; uzaktan kumandalı sırt ve karın taretleri. Burun tekerlekli takım.
      const H = new JetHull([[7.51,0.101,0.217,-0.261,-0.041],[6.75,0.407,0.493,-0.758,-0.183],[5.46,0.682,0.797,-0.866,-0.101],[4.81,0.76,0.908,-0.86,-0.046],[3.51,0.747,1.039,-0.847,0.021],[1.13,0.724,0.856,-0.823,-0.05],[-2.34,0.5,0.714,-0.505,0.056],[-4.5,0.3,0.866,-0.176,0.303],[-5.58,0.2,0.791,0,0.364],[-7.64,0.04,0.649,0.368,0.497]] as JetSec[], 2.5, true, 2.1);
      const WR = [[0.8,-0.1,3.665,3.09,0.72],[3.5,0.116,3.597,2.659,0.62],[6,0.316,3.529,2.318,0.46],[9,0.556,3.415,1.75,0.28],[10.2,0.652,3.325,1.319,0.15],[10.55,0.68,3.029,0.682,0.06],[10.67,0.69,2.688,0.113,0.015]] as WingRow[];
      const TR = [[0.25,0.823,-5.085,2,0.16],[1.5,0.823,-5.494,1.477,0.14],[3.4,0.823,-6.016,0.682,0.1],[3.55,0.823,-6.107,0.5,0.05]] as WingRow[];
      const NR = [[5.564,0.5,0.606,-0.649,-0.022],[5.023,0.74,0.758,-0.823,-0.032],[2.425,0.72,0.758,-0.866,-0.054],[0.694,0.35,0.541,-0.541,0],[-1.038,0.04,0,-0.13,-0.065]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number, dy: number, dz: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, dy, dz),
        tag(pod.disc(5.564, 1, 12).translate(s * x, dy, dz + -0.08), 'dark'),
        spinnerRows([[6.148,0],[5.932,0.1],[5.564,0.17]], 0, s * x).translate(0, dy, dz),
        ...[new THREE.TorusGeometry(0.4, 0.035, sg(4), sg(10)).translate(s * x, 0 + dy, 5.544 + dz)],
        ...[],
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 3.016, 1.451, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({ screen: [[3.507,0.268,1.039,0.83,0.974],[2.966,0.432,1.342,0.83,1.166]], glass: [[2.966,0.432,1.342,0.83,1.166],[2.642,0.45,1.364,0.83,1.178],[1.884,0.45,1.299,0.83,1.142],[1.451,0.25,0.974,0.83,0.963]], aft: [[1.491,0.23,0.964,0.83,0.963],[1.311,0.15,0.944,0.83,0.963]], frames: [2.966,2.209], posts: [[0.241,0.999,3.507],[0.397,1.312,2.966]], pilot: { z: 2.468, len: 1.35, h: 0.36, y: 1.01, w: 0.3 }, p: 2.6 }),
          ...podAt(2.97, 0, 0),
          ...planWing(WR, { xh: 0.78, span: [6.2,9.8] }),
          ...rowFlap(WR, 0.9, 6.1, 0.74),
          ...turretDome(0.823, -0.172, 0.34, 0.55, [0, 0.952, -1.146], 0.06),
          ...turretDome(-0.563, -2.337, 0.34, 0.55, [0, -0.693, -3.311], 0.06),
          ...[0.09, -0.09, 0.22, -0.22, 0.34, -0.34].map((x) => tag(rod(new THREE.Vector3(x, 0.39 - Math.abs(x) * 0.5, 6.646), new THREE.Vector3(x, 0.39 - Math.abs(x) * 0.5, 7.079), 0.014, 5), 'dark')),
          ...planWing(TR, { xh: 0.6, span: [0.25,3.2], name: 'elevator' }),
          ...hingedFin(H, [[0.823,-4.177],[1.299,-4.609],[2.165,-4.826],[3.247,-5.215],[3.528,-6.016]], [[0.541,-6.233],[0.433,-7.532],[1.732,-7.142],[3.03,-6.774],[3.528,-6.341]], -6.233, 0.17, 0.06),
          
          ...noseWheel(-0.75, 6.321, -1.775, 6.105, 0.39, 0.16),
        ],
        props: [{ z: 5.78, x: 2.97, y: 0, r: 1.9, blades: 3 }, { z: 5.78, x: -2.97, y: 0, r: 1.9, blades: 3 }],
        markZ: -3.4,
        markR: 0.42,
        soot: [[3.5,0,2.5,3]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [10.69, 0.69, 2.631], kind: 'red' },
          { p: [-10.69, 0.69, 2.631], kind: 'green' },
          { p: [0,1.948,-7.207], kind: 'white' },
        ],
      };
    }
    case 'b29': {
      // B-29 Superfortress, üç görünüş çiziminden (28 piksel/m). Silindir gövde, kokpitsiz yuvarlak camlı burun, uzaktan kumandalı dört taret ve kuyruk nişancısı, çok ince uzun kanat ve dört R-3350 motoru. Burun tekerlekli çift lastikli takım.
      const H = new JetHull([[12.68,1.2,1.212,-1.283,-0.035],[10.54,1.402,1.497,-1.47,0.013],[-0.16,1.47,1.497,-1.426,0.036],[-3.72,1.47,1.497,-1.07,0.214],[-7.29,1.257,1.414,-0.713,0.351],[-14.95,0.121,0.965,0.428,0.696]] as JetSec[], 2.05, true, 2.05);
      const WR = [[1.4,-0.1,6.294,5.347,1.05],[7,0.32,5.724,4.528,0.75],[13,0.77,4.833,3.28,0.5],[18,1.145,4.298,2.674,0.3],[20.8,1.355,3.977,2.246,0.18],[21.4,1.4,3.514,1.426,0.08],[21.53,1.41,2.801,0.179,0.015]] as WingRow[];
      const TR = [[0.7,1.212,-10.319,3.351,0.3],[2.5,1.212,-10.854,2.673,0.24],[4.5,1.212,-11.281,2.068,0.18],[5.8,1.212,-11.567,1.568,0.1],[6.6,1.212,-12.422,0.143,0.02]] as WingRow[];
      const NR = [[8.612,0.6,0.6,-0.6,0],[7.97,0.82,0.8,-0.8,0],[6.187,0.82,0.8,-0.8,0],[4.761,0.4,0.45,-0.45,0],[4.227,0.04,0.08,-0.08,0]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number, dy: number, dz: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, dy, dz),
        tag(pod.disc(8.612, 1, 12).translate(s * x, dy, dz + -0.08), 'dark'),
        spinnerRows([[9.218,0],[8.968,0.16],[8.612,0.25]], 0, s * x).translate(0, dy, dz),
        ...[new THREE.TorusGeometry(0.48, 0.035, sg(4), sg(10)).translate(s * x, 0 + dy, 8.592 + dz)],
        ...[],
      ]);
      return {
        solids: [
          H.geo(16, [true, true]),
          
          ...podAt(4.38, 0, 0),
          ...podAt(9.5, 0.38, -0.64),
          ...planWing(WR, { xh: 0.76, span: [13,20.5] }),
          ...rowFlap(WR, 1.6, 12.8, 0.74),
          // Camlı burun kalın çerçeveli çok panelli; alt yanlar ve arka alt yarı metal, altta önde nişancının düz camı (fotoğraflar)
          ...noseGlass(B29_NOSE, [], [], { z: 13.211, len: 1.5, h: 0.42, y: 0.606, w: 0.7 }),
          ...glazedNose(B29_NOSE, B29_FRAMES),
          tag(H.disc(12.68, 1, 16), 'dark'),
          // Dört taret, kuyruk ve gözetleme kubbeleri
          ...turretDome(1.533, 10.644, 0.48, 0.55, [0, 1.711, 9.289], 0.07),
          ...turretDome(1.533, -3.117, 0.48, 0.55, [0, 1.711, -4.508], 0.07),
          ...turretDome(-1.604, 10.323, 0.48, 0.5, [0, -1.711, 8.932], 0.07),
          ...turretDome(-0.499, -8.822, 0.48, 0.5, [0, -0.642, -10.212], 0.07),
          ...[0.08, -0.08].map((x) => tag(rod(new THREE.Vector3(x, 0.927, -14.847), new THREE.Vector3(x, 0.927, -15.773), 0.018, 5), 'dark')),
          tag(new THREE.SphereGeometry(0.25, sg(8), sg(5)).translate(0, 1.462, 7.328), 'glass'),
          ...planWing(TR, { xh: 0.62, span: [0.7,5.8], name: 'elevator' }),
          ...hingedFin(H, [[1.497,-4.258],[2.032,-7.289],[3.458,-9.428],[5.241,-10.497],[6.667,-11.21],[7.166,-12.28]], [[0.963,-12.636],[1.319,-14.526],[3.636,-14.24],[6.132,-13.706],[7.166,-12.636]], -12.458, 0.3, 0.1),
          
          ...noseWheel(-1.05, 13.567, -2.55, 14.03, 0.45, 0.18, 0.22),
        ],
        props: [{ z: 8.861, x: 4.38, y: 0, r: 2.52, blades: 4 }, { z: 8.861, x: -4.38, y: 0, r: 2.52, blades: 4 }, { z: 8.221, x: 9.5, y: 0.38, r: 2.52, blades: 4 }, { z: 8.221, x: -9.5, y: 0.38, r: 2.52, blades: 4 }],
        markZ: -6,
        markR: 0.75,
        soot: [[5.2,0,7,4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [21.55, 1.41, 2.712], kind: 'red' },
          { p: [-21.55, 1.41, 2.712], kind: 'green' },
          { p: [0,4.349,-14.49], kind: 'white' },
        ],
      };
    }
    case 'canberra': {
      // Canberra B.2, ölçüler üç görünüş siluetinden. Yuvarlak, kalın gövde; alçak, sivri burun ve ucunda bomba nişancısının
      // saydam konisi; önde damla kanopi. Çok geniş kök veterli kanat, kalın Avon naselleri kanadın ortasından geçer:
      // yuvarlak giriş ve ortada üç kollu göbek. Geniş dihedralli yatay kuyruk, kavisle kalkan büyük dikey kuyruk.
      const NOSE: JetSec[] = [[8.1, 0.01, -0.48, -0.52, -0.5], [8.0, 0.2, -0.3, -0.64, -0.48], [7.62, 0.41, -0.07, -0.69, -0.38]];
      const GL = new JetHull(NOSE, 2.1);
      const H = new JetHull([
        [7.62, 0.41, -0.07, -0.69, -0.38], [6.79, 0.68, 0.33, -0.86, -0.25], [5.72, 0.85, 0.6, -0.95, -0.15], [4.77, 0.98, 0.9, -0.98, -0.05], [-0.23, 1.0, 0.98, -0.98, 0], [-4.52, 0.98, 0.98, -0.79, 0.08],
        [-7.4, 0.5, 1.02, 0.17, 0.6], [-8.8, 0.45, 1.0, 0.4, 0.7], [-10.4, 0.25, 0.95, 0.55, 0.75], [-11.5, 0.06, 0.85, 0.7, 0.77],
      ], 2.05);
      const Wi: WingOpts = { x0: 0.4, z: 1.81, root: 5.75, y: 0.0, tipX: 3.5, tip: 5.55, sweep: 0.03, dihedral: 3, t: 0.75 };
      const W: WingOpts = { x0: 3.78, z: 1.76, root: 5.44, y: 0.2, tipX: 9.5, tip: 1.7, sweep: 1.42, dihedral: 4.5, t: 0.68 };
      const T: WingOpts = { x0: 0.3, z: -8.35, root: 2.3, y: 0.72, tipX: 3.78, tip: 1.27, sweep: 1.55, dihedral: 9.5, t: 0.2 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const NX = 3.17;
      const NY = 0.15;
      const nacelle = (sd: number): Geo[] => {
        const o = { x: sd * NX, y: NY };
        return [
          body([[2.2, 0.3], [2.7, 0.34], [2.92, 0.4], [2.96, 0.46], [2.88, 0.52], [2.5, 0.6], [1.6, 0.64], [0, 0.63], [-2, 0.56], [-3.6, 0.38], [-4.3, 0.3], [-4.4, 0.29]], 12, { ...o, smooth: true }),
          tag(body([[1.8, 0.27], [2.22, 0.3]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.27, sg(12)).translate(o.x, o.y, 1.8), 'dark'),
          body([[3.0, 0.001], [2.88, 0.08], [2.62, 0.13], [1.9, 0.14]], 8, { ...o, smooth: true }),
          ...[0, 1, 2].map((i) => {
            const an = Math.PI / 2 + (i * Math.PI * 2) / 3;
            return tag(rod(new THREE.Vector3(o.x + Math.cos(an) * 0.1, o.y + Math.sin(an) * 0.1, 2.5), new THREE.Vector3(o.x + Math.cos(an) * 0.32, o.y + Math.sin(an) * 0.32, 2.5), 0.02, 4), 'dark');
          }),
          tag(body([[-4.4, 0.26], [-3.9, 0.24]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.24, sg(12)).rotateY(Math.PI).translate(o.x, o.y, -3.9), 'dark'),
          tag(new THREE.ConeGeometry(0.12, 0.3, sg(8)).rotateX(-Math.PI / 2).translate(o.x, o.y, -4.05), 'dark'),
        ];
      };
      return {
        solids: [
          tag(GL.geo(13), 'glass'),
          tag(H.disc(7.62, 1, 13), 'dark'),
          H.geo(14),
          tag(H.patch(1, 5.95, 4.85, Math.PI / 2 - 0.42, Math.PI / 2 + 0.42, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[6.35, 0.2, 0.5, 0.1, 0.45], [5.95, 0.38, 0.84, 0.1, 0.55]],
            glass: [[5.95, 0.38, 0.84, 0.1, 0.55], [5.6, 0.44, 0.97, 0.1, 0.6], [5.1, 0.44, 0.99, 0.1, 0.62], [4.75, 0.38, 0.99, 0.2, 0.68]],
            aft: [[4.8, 0.39, 1.0, 0.2, 0.68], [4.2, 0.22, 0.98, 0.2, 0.72], [3.4, 0.02, 0.93, 0.3, 0.7]],
            frames: [5.95, 4.78],
            posts: [[0.1, 0.5, 6.32], [0.27, 0.8, 5.97]],
            pilot: { z: 5.35, len: 1.5, h: 0.42, y: 0.62, w: 0.4 },
          }),
          // İç kanat flaplı, dış kanat kanatçıklı; uç yuvarlak. Parmak hava frenleri iç kanadın üstünde
          ...controlWing(Wi, 0.85, [[0, 0.75, 'flap'], [0.75, 1, null]]),
          ...controlWing(W, 0.8, [[-0.15, 0, null], [0, 0.36, 'flapD'], [0.36, 0.37, null], [0.37, 0.98, 'aileron'], [0.98, 1, null]], 2.5),
          ...nacelle(1),
          ...nacelle(-1),
          ...[1, -1].flatMap((sd) => [
            tag(new THREE.BoxGeometry(1.4, 0.008, 0.72).translate(sd * 1.9, 0.46, -0.2), 'dark'),
            ...joint(sd > 0 ? 'airbrakeL' : 'airbrakeR', [sd * 1.9, 0.47, -0.6], [new THREE.BoxGeometry(1.5, 0.02, 0.8).translate(sd * 1.9, 0.47, -0.2)], false, [sd, 0, 0]),
          ]),
          ...controlWing(T, 0.7, [[0, 0.96, 'elevator'], [0.96, 1, null]], 3),
          ...jetFin([[0.85, -6.8, 4.6], [1.25, -7.38, 3.95], [1.7, -7.85, 3.4], [2.4, -8.6, 2.6], [3.0, -9.1, 2.05], [3.12, -9.3, 1.8], [3.19, -9.75, 1.25]], 0.24, 0.68, 2, 4),
        ],
        props: [],
        markZ: -5.6,
        lights: [
          { p: [W.tipX + 0.26, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.26, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, 2.2, -11.28], kind: 'white' },
          { p: [1.6, -0.36, 1.6], kind: 'landing' },
        ],
      };
    }
    // ================================================================ Çeşitlilik: pervaneliler
    case 'i16': {
      // I-16 tip 24, üç görünüş çiziminden (120,9 piksel/m). Çok kısa, fıçı gibi gövde; açık kokpit ve küçük ön cam, arkasında baş dayanağı. Düz kanat boyunca kanatçık. İki palalı pervane, kuyruk kızağı. Takım krankla içe toplanır.
      const H = new JetHull([[1.93,0.513,0.587,-0.571,-0.038],[0.81,0.637,0.637,-0.653,-0.06],[0.15,0.616,0.627,-0.612,-0.042],[-0.3,0.601,0.62,-0.565,-0.02],[-0.64,0.579,0.794,-0.528,0.08],[-1.03,0.54,0.901,-0.438,0.178],[-1.46,0.497,0.835,-0.339,0.201],[-1.71,0.472,0.792,-0.281,0.213],[-2.08,0.409,0.729,-0.202,0.226],[-2.87,0.232,0.475,-0.033,0.201],[-3.43,0.04,0.175,0.115,0.143]] as JetSec[], 2.2, true, 2.05);
      const WR = [[0.6,-0.341,1.349,2.358,0.46],[0.75,-0.339,1.307,2.233,0.44],[1.14,-0.333,1.266,1.985,0.4],[2.2,-0.317,1.183,1.761,0.28],[3.5,-0.297,1.076,1.448,0.16],[4.1,-0.288,1.001,1.058,0.1],[4.4,-0.284,0.811,0.604,0.05],[4.5,-0.282,0.48,0.082,0.012]] as WingRow[];
      const TR = [[0.08,0.091,-2.439,1.274,0.098],[0.2,0.091,-2.456,1.257,0.095],[0.65,0.091,-2.456,1.257,0.085],[1.2,0.091,-2.828,0.885,0.072],[1.55,0.091,-3.076,0.579,0.064],[1.7,0.091,-3.283,0.124,0.06]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(1.93, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[1.93, 0.463, 0.537, -0.521, -0.038], [1.83, 0.453, 0.527, -0.511, -0.038]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.318, 0.318, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0.008, 1.83),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.4;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, 0.008 + Math.sin(a) * r, 1.84), 'dark');
          })),
          spinnerRows([[2.3,0],[2.12,0.12],[1.97,0.2],[1.95,0.22]], 0),
          
          tag(H.patch(1, -0.38, -0.653, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.239,0.143,0.604,0.6,0.642],[-0.43,0.2304,0.877,0.6,0.806]], glass: [[-0.43,0.2304,0.877,0.6,0.806],[-0.537,0.24,0.902,0.6,0.82],[-0.653,0.22,0.902,0.6,0.82]], aft: [[-0.613,0.202,0.892,0.6,0.82],[-0.793,0.132,0.872,0.6,0.82]], frames: [-0.43], posts: [[0.129,0.564,-0.239],[0.212,0.847,-0.43]], pilot: { z: -0.926, len: 1.35, h: 0.36, y: 0.78, w: 0.3 }, p: 2.4 }),
          
          
          ...planWing(WR, { xh: 0.74, span: [1.14,3.9] }),
          ...rowFlap(WR, 0.6, 1.1, 0.74),
          
          ...[1, -1].flatMap((s) => [[1.5,0.15]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          
          ...planWing(TR, { xh: 0.55, span: [0.2,1.5], name: 'elevator' }),
          ...hingedFin(H, [[0.687,-2.042],[0.794,-2.291],[1.514,-3.035],[1.514,-3.2]], [[0.116,-3.382],[0.339,-3.655],[0.67,-3.68],[1.166,-3.531],[1.514,-3.2]], -3.035, 0.1, 0.04),
          ...fixedTailWheel(-3.225, -0.289, 0.04, 0.03, -0.033, -2.952),
        ],
        props: [{ z: 2.052, y: 0, r: 1.4, blades: 2 }],
        markZ: -1.7,
        markR: 0.3,
        soot: [[0.55,0.1,1.2,1.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [4.52, -0.282, 0.439], kind: 'red' },
          { p: [-4.52, -0.282, 0.439], kind: 'green' },
          { p: [0, 0.67, -3.7], kind: 'white' },
        ],
      };
    }
    case 'a6m':
    case 'a6m5': {
      // A6M2 Zero, üç görünüş çiziminden (96,5 piksel/m). İnce uzun gövde, uzun ve çok çerçeveli kapak, çok hafif yuvarlak uçlu geniş kanat. Eğik anten direği, kanatta 20 mm top, burunda iki tüfek. Takım içe, kuyruk tekeri sabit.
      const H = new JetHull([[2.07,0.487,0.418,-0.468,-0.06],[1.67,0.544,0.582,-0.652,-0.085],[1.2,0.558,0.599,-0.601,-0.049],[0.37,0.582,0.694,-0.601,-0.005],[-1.7,0.526,0.647,-0.497,0.029],[-2.12,0.498,0.601,-0.469,0.023],[-4.29,0.284,0.446,-0.325,0.03],[-5.54,0.124,0.257,-0.19,0.015],[-5.85,0.086,0.143,-0.155,-0.018],[-6.47,0.01,-0.083,-0.124,-0.105]] as JetSec[], 2.3, true, 2.05);
      const WR = [[0.45,-0.437,0.973,2.725,0.44],[0.6,-0.42,0.869,2.518,0.42],[2,-0.26,0.787,2.156,0.33],[4,-0.033,0.631,1.627,0.2],[5,0.081,0.548,1.368,0.13],[5.4,0.127,0.424,1.192,0.1],[5.75,0.167,0.217,0.778,0.05],[6,0.195,-0.146,0.031,0.012]] as WingRow[];
      // A6M5 Model 52 (a6m5): aynı gövde; kanat uçları katlanır uçların yerinden kesilmiş, yuvarlatılmış (açıklık 12 → 11 m,
      // alan 21,3 m²; doku.py META_FIX a6m5 aynı satırlar). Sakae 21'in tek tek egzoz boruları kaportanın arka kenarında, yanlarda
      // dikey sıra hâlinde (A6M2'nin alttaki iki çıkışı yok); kanatta uzun namlulu 20 mm Tip 99 Model 2. Oranlar ve ayrıntılar
      // belgelenmiş ölçülerle oyun ekran görüntülerinden (yandan, önden, üstten).
      const M52 = key === 'a6m5';
      const WR52 = [[0.45,-0.437,0.973,2.725,0.44],[0.6,-0.42,0.869,2.518,0.42],[2,-0.26,0.787,2.156,0.33],[4,-0.033,0.631,1.627,0.2],[5,0.081,0.548,1.368,0.13],[5.2,0.104,0.5,1.3,0.115],[5.35,0.121,0.4,1.14,0.095],[5.45,0.133,0.23,0.83,0.07],[5.52,0.135,-0.12,0.04,0.012]] as WingRow[];
      const Wn = M52 ? WR52 : WR;
      const tipX = M52 ? 5.52 : 6.02;
      const tipY = M52 ? 0.135 : 0.195;
      const tipZ = M52 ? -0.13 : -0.161;
      const v3 = (p: V3) => new THREE.Vector3(...p);
      // Egzoz boruları: kaportanın arka kenarından (z 1,24) kısa, kalın, gövdeye yatık; üstten 54°…142°
      const stacks = M52 ? [1, -1].flatMap((sd) => [0.94, 1.33, 1.71, 2.09, 2.48].map((t) => {
        const a = Math.PI / 2 - t;
        const p0 = v3(H.pt(1.24, a, -0.01, sd));
        const p1 = v3(H.pt(1.12, a, 0.03, sd));
        return tag(rod(p0, p1, 0.038, 6), 'dark');
      })) : [];
      const TR = [[0.08,0.124,-4.136,1.419,0.108],[0.3,0.124,-4.156,1.379,0.104],[1.2,0.124,-4.447,1.036,0.087],[1.9,0.124,-4.726,0.653,0.074],[2.2,0.124,-4.892,0.332,0.068],[2.33,0.124,-5.017,0.02,0.066]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.07, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.07, 0.437, 0.368, -0.418, -0.06], [1.97, 0.427, 0.358, -0.408, -0.06]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.259, 0.259, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, -0.025, 1.97),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.326;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, -0.025 + Math.sin(a) * r, 1.98), 'dark');
          })),
          spinnerRows([[2.6,0],[2.42,0.17],[2.2,0.25],[2.08,0.27]], 0),
          ...(M52 ? stacks : stubRow(H, 2, 1.667, 0.22, -0.45, 0.05)),
          tag(H.patch(1, 0.059, -1.804, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[0.393,0.179,0.694,0.42,0.597],[0.009,0.288,0.984,0.42,0.784]], glass: [[0.009,0.288,0.984,0.42,0.784],[-0.198,0.3,1.005,0.42,0.796],[-0.872,0.31,0.984,0.42,0.784],[-1.338,0.29,0.85,0.42,0.711],[-1.804,0.17,0.674,0.42,0.614]], aft: [[-1.764,0.156,0.664,0.42,0.614],[-1.944,0.102,0.644,0.42,0.614]], frames: [0.009,-0.198,-0.561,-0.872,-1.338], posts: [[0.161,0.654,0.393],[0.265,0.954,0.009]], pilot: { z: -0.664, len: 1.35, h: 0.36, y: 0.6, w: 0.3 }, p: 2.8, rails: [1.2] }),
          mastRod(0.725, -1.721, 1.503, -1.545, 0.012),
          tag(rod(new THREE.Vector3(0, 1.503, -1.545), new THREE.Vector3(0, 1.606, -5.597), 0.004, 3), 'dark'),
          ...planWing(Wn, { xh: 0.76, span: [3.1, M52 ? 5.2 : 5.5] }),
          ...rowFlap(Wn, 0.6, 3.05, 0.76),
          
          ...[1, -1].flatMap((s) => [[2.3, M52 ? 0.62 : 0.5]].map(([x, l]: number[]) => {
            const q = rowAt(Wn, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          
          ...planWing(TR, { xh: 0.6, span: [0.3,2.05], name: 'elevator' }),
          ...hingedFin(H, [[0.311,-4.032],[0.446,-4.291],[1.451,-5.224],[1.637,-5.535]], [[-0.166,-5.97],[-0.104,-6.467],[0.518,-6.208],[1.554,-5.846],[1.637,-5.618]], -5.587, 0.1, 0.04),
          ...fixedTailWheel(-5.98, -0.363, 0.06, 0.05, -0.187, -5.846),
        ],
        props: [{ z: 2.185, y: 0, r: 1.45, blades: 3 }],
        markZ: -2.9,
        markR: 0.32,
        soot: M52 ? [[0.56, 0.12, 1.05, 2.2]] : [[0.53,-0.45,1.25,2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [tipX, tipY, tipZ], kind: 'red' },
          { p: [-tipX, tipY, tipZ], kind: 'green' },
          { p: [0, -0.104, -6.487], kind: 'white' },
        ],
      };
    }
    case 'ki43': {
      // Ki-43-I Hayabusa (Tip 1 avcı, 1. model), üç görünüş çiziminden (300,6 piksel/m) ve uçar durumdaki Ki-43-IB'nin
      // fotoğraflarından. İnce, hafif gövde; Ha-25 yıldız motoru dar kaportada: ağzında halka yağ soğutucu, altında karbüratör
      // hava alığı, arkasında kaporta kanatçıkları, gövde yanında tek egzoz çıkışı. Kısa, kafesli kapak; ön camdan geçen
      // teleskopik nişangâh; sağ yanda anten direği. Hücum kenarı düz, tek parça kanat; kökünde teker yuvası çıkıntısı.
      // Takım içe toplanır (teker yuvada açıkta kalır), kuyruk tekeri sabit. İki palalı pervane.
      const H = new JetHull([[1.643,0.466,0.484,-0.474,-0.015],[1.557,0.556,0.554,-0.534,-0.01],[1.417,0.582,0.604,-0.562,0.001],[0.998,0.559,0.624,-0.589,-0.002],[0.532,0.522,0.64,-0.635,-0.017],[-0.067,0.477,0.645,-0.684,-0.04],[-0.798,0.429,0.655,-0.69,-0.123],[-1.131,0.408,0.649,-0.685,-0.127],[-1.464,0.386,0.566,-0.677,-0.108],[-1.903,0.356,0.541,-0.657,-0.078],[-3.061,0.284,0.437,-0.577,-0.09],[-4.258,0.205,0.323,-0.482,-0.099],[-5.456,0.125,0.211,-0.386,-0.108],[-6.048,0.053,0.155,-0.338,-0.112]] as JetSec[], 2.3, true, 2.05);
      const WR = [[0.285,-0.403,0.782,3.81,0.4],[0.449,-0.387,0.782,3.17,0.4],[0.609,-0.371,0.714,2.769,0.4],[0.768,-0.355,0.614,2.538,0.395],[0.928,-0.338,0.556,2.438,0.39],[2.365,-0.194,0.569,2.08,0.302],[3.7,-0.059,0.581,1.748,0.22],[5.08,0.08,0.581,1.362,0.135],[5.399,0.112,0.486,1.073,0.09],[5.559,0.128,0.384,0.807,0.06],[5.692,0.142,0.166,0.283,0.02]] as WingRow[];
      const TR = [[0.13,0.032,-5.17,1.264,0.1],[0.968,0.032,-5.371,0.99,0.086],[1.567,0.032,-5.511,0.758,0.073],[1.866,0.032,-5.582,0.622,0.062],[2.016,0.032,-5.655,0.479,0.052],[2.126,0.032,-5.755,0.283,0.03],[2.162,0.032,-5.83,0.11,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Gövdeyi saran ince koyu halka (kaporta kanatçıklarının menteşesi ve arka aralığı)
      const ring = (z: number, w: number) => {
        const q = H.at(z);
        return tag(new JetHull([[z + w, q[1] + 0.006, q[2] + 0.006, q[3] - 0.006, q[4]], [z - w, q[1] + 0.006, q[2] + 0.006, q[3] - 0.006, q[4]]], 2.3, false, 2.05).geo(16), 'dark');
      };
      // Karbüratör hava alığı: kaportanın altında boydan boya sığ çıkıntı, önünde ağzı
      const scoop = new JetHull([[1.64,0.13,-0.46,-0.6,-0.54],[1.5,0.165,-0.46,-0.665,-0.575],[1.1,0.165,-0.5,-0.705,-0.61],[0.83,0.07,-0.54,-0.63,-0.58]] as JetSec[], 3, true);
      return {
        solids: [
          H.geo(16, [false, true]),
          // Kaporta ağzı: iç dudak, arkasında motor boşluğu
          tag(H.disc(1.643, 1, 16).translate(0, 0, -0.2), 'dark'),
          tag(new JetHull([[1.643, 0.44, 0.458, -0.448, -0.015], [1.44, 0.43, 0.448, -0.438, -0.015]], 2.2, false).geo(16), 'dark'),
          // Halka yağ soğutucu (Ki-43-I'in ayırt edici parçası): pervane göbeğinin çevresinde, kaporta ağzını doldurur
          tag(body([[1.6, 0.25], [1.625, 0.27], [1.625, 0.415], [1.6, 0.43], [1.5, 0.43]], 14), 'dark'),
          // Küçük ayrıntılar yalnız ayrıntılı modelde (Orta ve Yüksek kalite): düşük ayrıntıda üçgen bütçesi Sıfır'ınkiyle aynı kalsın
          ...(DETAIL ? Array.from({ length: 24 }, (_, i) => {
            const a = (i / 24) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.014, 0.13, 0.03).rotateZ(a).translate(-Math.sin(a) * 0.342, Math.cos(a) * 0.342, 1.626), 'dark');
          }) : []),
          // İki sıra yedişer silindir: soğutucuyla kaporta arasındaki aralıktan uçları görünür
          ...(DETAIL ? Array.from({ length: 14 }, (_, i) => {
            const a = (i / 14) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.11, 0.13, 0.12).rotateZ(a).translate(-Math.sin(a) * 0.4, Math.cos(a) * 0.4, i % 2 ? 1.42 : 1.53), 'dark');
          }) : []),
          // Pervane göbeği (kırmızımsı kahve boyalı) ve ucunda marş çenesi
          body([[2.129, 0], [2.09, 0.095], [2.023, 0.145], [1.903, 0.19], [1.743, 0.221], [1.655, 0.215]], 12, { smooth: true }),
          tag(new THREE.CylinderGeometry(0.2, 0.2, 0.06, sg(12)).rotateX(Math.PI / 2).translate(0, 0, 1.63), 'dark'),
          tag(new THREE.CylinderGeometry(0.026, 0.03, 0.09, sg(8)).rotateX(Math.PI / 2).translate(0, 0, 2.16), 'dark'),
          // Kaporta kanatçıkları: menteşe çizgisi, arka aralık ve kanatçıkların arasındaki yarıklar (alttaki hava alığı hariç)
          ring(1.03, 0.008),
          ring(0.868, 0.014),
          ...(DETAIL ? Array.from({ length: 16 }, (_, i) => -1.15 + (i / 15) * (Math.PI + 2.3)).map((a) => tag(rod(v(...H.pt(1.03, a, 0.005)), v(...H.pt(0.875, a, 0.005)), 0.006, 3), 'dark')) : []),
          // Karbüratör hava alığı
          underPaint(scoop.geo(8, [false, true])),
          tag(scoop.disc(1.64, 1, 8).translate(0, 0, -0.03), 'dark'),
          // Egzoz: toplayıcı halkanın gövde yanındaki tek çıkışı (kaporta kanatçıklarının hemen arkasında)
          ...[1, -1].flatMap((s) => {
            const x = s * (H.sideX(0.7, 0) - 0.02);
            return [
              tag(new THREE.CylinderGeometry(0.062, 0.072, 0.26, sg(8)).scale(0.75, 1, 1).rotateX(Math.PI / 2).rotateY(s * 0.22).translate(x + s * 0.035, 0.005, 0.72), 'dark'),
              ...(DETAIL ? [tag(new THREE.CylinderGeometry(0.05, 0.05, 0.02, sg(8)).scale(0.75, 1, 1).rotateX(Math.PI / 2).rotateY(s * 0.22).translate(x + s * 0.064, 0.005, 0.585), 'dark')] : []),
            ];
          }),
          // Burun silahları: kaporta ağzının üstünde iki namlu ağzı, ön camın önünde silah kapaklarının kabartısı
          ...(DETAIL ? [1, -1] : []).flatMap((s) => [
            tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.028, 0.012, 0.07).translate(s * 0.216, H.topY(1.53, 0.216) + 0.002, 1.53), 'dark'),
            new THREE.SphereGeometry(1, sg(8), sg(6)).scale(0.08, 0.09, 0.36).translate(s * 0.225, H.topY(0.05, 0.225) - 0.06, 0.05),
          ]),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.22, -0.46, 0.36], [-0.46, -1.2, 0.6], [-1.2, -1.45, 0.4], [-1.45, -1.66, 0.22]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...jetCanopy({
            screen: [[-0.1, 0.11, 0.668, 0.5, 0.6], [-0.516, 0.285, 0.892, 0.45, 0.63]],
            glass: [[-0.516, 0.285, 0.892, 0.45, 0.63], [-1.071, 0.265, 0.873, 0.44, 0.61], [-1.3, 0.218, 0.806, 0.44, 0.6], [-1.6, 0.122, 0.681, 0.45, 0.58], [-1.85, 0.035, 0.565, 0.48, 0.55]],
            aft: [[-1.8, 0.05, 0.585, 0.46, 0.54], [-1.96, 0.02, 0.545, 0.46, 0.52]],
            frames: [-0.516, -1.071, -1.69],
            posts: [[0.11, 0.655, -0.1], [0.285, 0.87, -0.516]],
            pilot: { z: -0.8, len: 1.1, h: 0.36, y: 0.56, w: 0.27 },
            p: 2.8,
            rails: [1.3],
          }),
          // Teleskopik nişangâh (Tip 89): ön camın içinden geçen boru, ucunda mercek kapağı, altında ayağı
          tag(rod(v(0, 0.72, -0.2), v(0, 0.72, 0.09), 0.02, 6), 'dark'),
          ...(DETAIL ? [
            tag(rod(v(0, 0.72, 0.085), v(0, 0.72, 0.14), 0.032, 8), 'dark'),
            tag(rod(v(0, H.topY(0.03, 0) - 0.02, 0.03), v(0, 0.71, 0.03), 0.014, 5), 'dark'),
          ] : []),
          // Anten direği sağ yanda (model ekseninde −x), teli dikey kuyruğun tepesine
          tag(new THREE.CylinderGeometry(0.012, 0.024, 0.86, sg(6)).translate(-0.369, 0.9, 0.657), 'dark'),
          tag(rod(v(-0.369, 1.326, 0.655), v(0, 1.36, -5.97), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.835, span: [2.365, 5.08] }),
          ...rowFlap(WR, 0.6, 2.3, 0.78),
          // Pitot borusu: iskele kanadının hücum kenarından ileri
          tag(rod(v(3.962, -0.033, 0.5), v(3.962, -0.033, 1.02), 0.016, 5), 'dark'),
          tag(rod(v(3.962, -0.033, 1.0), v(3.962, -0.033, 1.29), 0.009, 5), 'dark'),
          ...planWing(TR, { xh: 0.645, span: [0.13, 2.016], name: 'elevator' }),
          ...hingedFin(H, [[0.271,-5.15],[0.471,-5.301],[1.07,-5.69],[1.269,-5.842],[1.349,-5.955],[1.372,-6.02]], [[-0.334,-6.121],[-0.28,-6.42],[-0.128,-6.643],[0.171,-6.682],[0.571,-6.637],[0.97,-6.544],[1.269,-6.344],[1.366,-6.088]], -6.056, 0.1, 0.04),
          ...fixedTailWheel(-5.32, -0.67, 0.08, 0.05, -0.4, -5.18),
        ],
        props: [{ z: 1.756, y: 0, r: 1.45, blades: 2 }],
        markZ: -3.3,
        markR: 0.33,
        soot: [[0.53, 0, 0.5, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.6, 0.132, 0.25], kind: 'red' },
          { p: [-5.6, 0.132, 0.25], kind: 'green' },
          { p: [0, 0.37, -6.7], kind: 'white' },
          { p: [2.57, -0.175, 0.55], kind: 'landing' },
        ],
      };
    }
    case 'ki61': {
      // Ki-61-I Hien (Tip 3 avcı), üç görünüş çiziminden (300,7 piksel/m) ve müze fotoğraflarından. DB 601'in lisanslı Ha-40
      // sıra motoru: uzun sivri burun, iki yanda altışar egzoz, sol yanda süperşarj hava alığı, üstte iki silah oluğu. Gövdenin
      // altında, kanatların arasında geniş radyatör teknesi. Çerçeveli kapak, arkasında camlı sabit bölüm ve yüksek sırt. Uzun, dar
      // kanat; takım içe toplanır (geniş iz), kuyruk tekeri toplanır. Üç palalı pervane.
      const H = new JetHull([[2.175,0.306,0.309,-0.303,-0.017],[2.062,0.343,0.379,-0.333,0.003],[1.829,0.392,0.466,-0.402,0.012],[1.596,0.422,0.524,-0.449,0.018],[1.131,0.427,0.595,-0.51,0.022],[0.665,0.427,0.665,-0.532,0.046],[-0.033,0.427,0.735,-0.527,0.084],[-0.532,0.427,0.775,-0.515,0.11],[-1.197,0.427,0.788,-0.502,0.123],[-1.896,0.422,0.901,-0.499,0.181],[-2.361,0.404,0.858,-0.492,0.163],[-3.292,0.349,0.755,-0.402,0.157],[-4.223,0.253,0.652,-0.299,0.157],[-5.155,0.143,0.55,-0.2,0.155],[-5.574,0.06,0.504,-0.153,0.155]] as JetSec[], 2.4, true, 2.1);
      const WR = [[0.429,-0.334,0.632,2.86,0.343],[0.519,-0.325,0.625,2.454,0.339],[0.615,-0.316,0.617,2.33,0.335],[2.81,-0.097,0.441,1.784,0.242],[3.01,-0.077,0.424,1.738,0.233],[5.404,0.162,0.231,1.186,0.132],[5.604,0.182,0.214,1.099,0.123],[5.803,0.202,0.138,0.871,0.078],[5.936,0.215,-0.017,0.515,0.029],[5.996,0.221,-0.2,0.133,0.015]] as WingRow[];
      const TR = [[0.15,0.39,-4.706,1.147,0.11],[0.416,0.39,-4.776,1.054,0.105],[0.815,0.39,-4.875,0.911,0.096],[1.214,0.39,-4.975,0.768,0.087],[1.613,0.39,-5.078,0.622,0.076],[1.812,0.39,-5.201,0.394,0.05],[1.899,0.39,-5.338,0.133,0.015]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Radyatör teknesi: gövdenin altında, ağzı önde
      const rad = new JetHull([[-1.17,0.36,-0.46,-0.62,-0.54],[-1.25,0.4,-0.46,-0.725,-0.6],[-1.5,0.41,-0.47,-0.747,-0.62],[-1.85,0.41,-0.47,-0.735,-0.62],[-2.2,0.37,-0.47,-0.695,-0.59],[-2.5,0.2,-0.47,-0.55,-0.52]] as JetSec[], 3, true);
      // Süperşarj hava alığı: burnun sol yanında (model ekseninde +x)
      const intake = new JetHull([[0.75,0.045,0.2,0.1,0.15],[0.62,0.075,0.25,0.04,0.145],[0.38,0.07,0.24,0.05,0.145],[0.2,0.03,0.19,0.1,0.145]] as JetSec[], 2.4, true);
      const ix = H.sideX(0.5, 0.145) - 0.015;
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[2.76, 0], [2.66, 0.086], [2.561, 0.145], [2.461, 0.195], [2.328, 0.246], [2.188, 0.286], [2.16, 0.29]], 0),
          ...stubRow(H, 6, 1.83, 0.26, -0.11, 0.036),
          intake.geo(8, [false, true]).translate(ix, 0, 0),
          tag(intake.disc(0.75, 1, 8).translate(ix, 0, -0.012), 'dark'),
          // Burun silahlarının olukları
          ...[1, -1].map((s) => tag(rod(v(s * 0.178, H.topY(1.33, 0.178) + 0.002, 1.33), v(s * 0.178, H.topY(0.7, 0.178) + 0.002, 0.7), 0.024, 5), 'dark')),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.12, -0.5, 0.42], [-0.5, -1.2, 0.72], [-1.2, -1.55, 0.6], [-1.55, -1.85, 0.3]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...jetCanopy({
            screen: [[-0.05, 0.15, 0.745, 0.5, 0.62], [-0.515, 0.33, 0.988, 0.47, 0.72]],
            glass: [[-0.515, 0.33, 0.988, 0.47, 0.72], [-0.831, 0.333, 1.011, 0.47, 0.73], [-1.197, 0.333, 0.974, 0.47, 0.72], [-1.45, 0.3, 0.935, 0.5, 0.74], [-1.7, 0.21, 0.905, 0.62, 0.79], [-1.9, 0.07, 0.882, 0.74, 0.83]],
            aft: [[-1.85, 0.09, 0.888, 0.72, 0.82], [-1.97, 0.035, 0.882, 0.76, 0.83]],
            frames: [-0.515, -0.981, -1.197],
            posts: [[0.15, 0.735, -0.05], [0.33, 0.96, -0.515]],
            pilot: { z: -0.85, len: 1.1, h: 0.36, y: 0.63, w: 0.27 },
            p: 2.8,
            rails: [1.25],
          }),
          // Anten direği sırtta, teli dikey kuyruğun tepesine
          mastRod(0.898, -1.975, 1.553, -1.975, 0.014),
          tag(rod(v(0, 1.553, -1.975), v(0, 1.64, -5.5), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.82, span: [3.01, 5.404] }),
          ...rowFlap(WR, 0.62, 2.8, 0.766),
          // Pitot borusu: iskele kanadının hücum kenarından ileri
          tag(rod(v(4.0, 0.022, 0.28), v(4.0, 0.022, 0.86), 0.016, 5), 'dark'),
          ...(DETAIL ? [tag(rod(v(4.0, 0.022, 0.84), v(4.0, 0.022, 1.11), 0.009, 5), 'dark')] : []),
          underPaint(rad.geo(10, [false, true])),
          radFace(rad.disc(-1.17, 1, 10).translate(0, 0, -0.03), 0.04, 0.06),
          ...planWing(TR, { xh: 0.642, span: [0.15, 1.812], name: 'elevator' }),
          ...hingedFin(H, [[0.662,-4.734],[0.828,-4.867],[1.161,-5.095],[1.493,-5.323],[1.613,-5.437],[1.659,-5.537]], [[-0.153,-5.62],[-0.116,-5.853],[-0.003,-6.014],[0.163,-6.066],[0.828,-6.056],[1.161,-6.011],[1.327,-5.966],[1.493,-5.888],[1.613,-5.77],[1.656,-5.637]], -5.579, 0.1, 0.04),
          ...retractTailWheel(-5.165, -0.522, 0.106, 0.06, -0.196, -5.055),
        ],
        props: [{ z: 2.278, y: 0, r: 1.5, blades: 3 }],
        markZ: -3.4,
        markY: 0.18,
        markR: 0.34,
        soot: [[0.44, -0.11, 0.4, 2.4]],
        ownMast: true,
        ownPitot: true,
        lights: [
          { p: [5.95, 0.215, -0.1], kind: 'red' },
          { p: [-5.95, 0.215, -0.1], kind: 'green' },
          { p: [0, 0.5, -6.08], kind: 'white' },
        ],
      };
    }
    case 'ki84': {
      // Ki-84-Ia Hayate (Tip 4 avcı), üç görünüş çiziminden (283,3 piksel/m) ve fotoğraflardan. Ha-45 (Homare) 18 silindirli yıldız
      // motoru dar kaportada, arkasında tek tek egzoz boruları, altında yağ soğutucu. Hücum kenarı düz kanat, kanatta iki 20 mm top;
      // damla biçimli çerçeveli kapak, arkasında anten direği. Takım içe, kuyruk tekeri toplanır. Dört palalı pervane.
      const H = new JetHull([[2.04,0.466,0.609,-0.581,-0.006],[1.906,0.537,0.676,-0.595,0.021],[1.659,0.607,0.736,-0.648,0.024],[1.412,0.632,0.771,-0.669,0.031],[0.671,0.635,0.821,-0.683,0.049],[-0.318,0.611,0.849,-0.665,0.072],[-0.653,0.597,0.856,-0.651,0.082],[-0.918,0.575,0.8,-0.637,0.062],[-1.8,0.517,0.8,-0.577,0.092],[-2.789,0.431,0.814,-0.482,0.146],[-3.777,0.341,0.761,-0.362,0.18],[-4.765,0.251,0.709,-0.224,0.223],[-5.754,0.191,0.658,-0.069,0.274],[-6.248,0.108,0.634,0.012,0.303],[-6.467,0.049,0.621,0.041,0.311]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.537,-0.415,0.485,2.596,0.394],[0.748,-0.392,0.485,2.293,0.381],[0.96,-0.369,0.485,2.22,0.369],[3.078,-0.136,0.485,1.82,0.244],[5.196,0.096,0.485,1.371,0.118],[5.408,0.119,0.441,1.165,0.106],[5.549,0.135,0.265,0.671,0.05],[5.612,0.142,0.035,0.194,0.015]] as WingRow[];
      const TR = [[0.148,0.44,-4.836,1.324,0.11],[0.325,0.44,-4.885,1.255,0.106],[1.172,0.44,-5.104,0.988,0.09],[2.019,0.44,-5.327,0.664,0.07],[2.231,0.44,-5.471,0.332,0.045],[2.309,0.44,-5.595,0.088,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Yağ soğutucu: kaportanın altında, ağzı önde
      const cooler = new JetHull([[1.21,0.16,-0.6,-0.86,-0.74],[1.12,0.2,-0.6,-0.92,-0.77],[0.72,0.2,-0.6,-0.92,-0.77],[0.57,0.15,-0.6,-0.84,-0.73]] as JetSec[], 3, true);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.04, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.04, 0.416, 0.559, -0.531, -0.006], [1.94, 0.406, 0.549, -0.521, -0.006]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.27, 0.27, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0.014, 1.94),
          ...(DETAIL ? crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * 0.36, 0.014 + Math.sin(a) * 0.36, 1.95), 'dark');
          })) : []),
          spinnerRows([[2.594, 0], [2.506, 0.134], [2.365, 0.198], [2.224, 0.236], [2.1, 0.254], [2.05, 0.25]], 0),
          // Egzoz: kaportanın arkasında tek tek borular (yanlarda beşer)
          ...[1, -1].flatMap((s) => [-0.95, -0.5, -0.05, 0.4, 0.85].map((a) => {
            const p = H.pt(0.82, a, 0.03, s);
            return tag(new THREE.CylinderGeometry(0.03, 0.036, 0.2, sg(5)).rotateX(Math.PI / 2).translate(p[0], p[1], p[2] - 0.06), 'dark');
          })),
          underPaint(cooler.geo(8, [false, true])),
          radFace(cooler.disc(1.21, 1, 8).translate(0, 0, -0.02), 0.04, 0.05),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.75, -1.2, 0.36], [-1.2, -2.1, 0.5], [-2.1, -2.5, 0.34]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...jetCanopy({
            screen: [[-0.653, 0.12, 0.865, 0.6, 0.73], [-1.218, 0.3, 1.17, 0.56, 0.85]],
            glass: [[-1.218, 0.3, 1.17, 0.56, 0.85], [-1.677, 0.3, 1.147, 0.56, 0.84], [-2.1, 0.29, 1.057, 0.56, 0.81], [-2.365, 0.22, 0.955, 0.62, 0.8], [-2.647, 0.1, 0.85, 0.72, 0.8]],
            aft: [[-2.6, 0.12, 0.868, 0.7, 0.8], [-2.82, 0.04, 0.818, 0.72, 0.78]],
            frames: [-1.218, -1.677, -2.1],
            posts: [[0.12, 0.855, -0.653], [0.3, 1.14, -1.218]],
            pilot: { z: -1.6, len: 1.1, h: 0.36, y: 0.79, w: 0.27 },
            p: 2.6,
          }),
          // Anten direği kapağın arkasında, teli dikey kuyruğun tepesine
          mastRod(0.81, -2.842, 1.58, -2.842, 0.014),
          tag(rod(v(0, 1.58, -2.842), v(0, 1.66, -6.38), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.779, span: [3.078, 5.196] }),
          ...rowFlap(WR, 0.75, 2.97, 0.72),
          // Kanat topları: namlu hücum kenarından az taşar
          ...[1, -1].map((s) => tag(rod(v(s * 2.0, -0.255, 0.38), v(s * 2.0, -0.255, 0.72), 0.03, 6), 'dark')),
          // Pitot borusu: iskele kanadının hücum kenarından ileri
          tag(rod(v(4.33, 0.001, 0.42), v(4.33, 0.001, 0.8), 0.016, 5), 'dark'),
          ...(DETAIL ? [tag(rod(v(4.33, 0.001, 0.78), v(4.33, 0.001, 1.0), 0.009, 5), 'dark')] : []),
          ...planWing(TR, { xh: 0.675, span: [0.148, 2.019], name: 'elevator' }),
          ...hingedFin(H, [[0.754,-5.48],[0.937,-5.621],[1.304,-5.9],[1.488,-6.041],[1.615,-6.195],[1.671,-6.354]], [[0.044,-6.53],[0.203,-6.986],[0.387,-7.127],[0.754,-7.113],[1.121,-7.01],[1.304,-6.933],[1.488,-6.823],[1.615,-6.671],[1.668,-6.513]], -6.479, 0.11, 0.04),
          ...retractTailWheel(-6.025, -0.309, 0.095, 0.055, -0.097, -5.93),
        ],
        props: [{ z: 2.181, y: 0, r: 1.525, blades: 4 }],
        markZ: -3.9,
        markY: 0.2,
        markR: 0.36,
        soot: [[0.6, 0.05, 0.72, 2.4]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.6, 0.142, 0.1], kind: 'red' },
          { p: [-5.6, 0.142, 0.1], kind: 'green' },
          { p: [0, 0.6, -7.15], kind: 'white' },
        ],
      };
    }
    case 'n1k2': {
      // Kawanishi N1K2-J Shiden-Kai. Kamuya açık üç görünüş çizimi bulunamadı: belgelenen ölçülerden (boy 9,346 m, açıklık 11,99 m,
      // pervane 3,3 m, yükseklik 3,96 m) ve yandan, üstten, önden fotoğraf benzeri görüntülerin oranlarından (79,7 piksel/m).
      // Homare 21 yıldız motoru, kaportanın arkasında iki yanda altışar dik dizili egzoz. Alçak kanat (N1K1-J orta kanattı), kanatta
      // dört 20 mm top, namluları hücum kenarından çıkar. Düz sırtlı derin gövde, üstünde çerçeveli sürgülü kapak, arkasında ahşap
      // anten direği. Takım içe, kuyruk tekeri dümenin önünde toplanır. Dört palalı pervane.
      const H = new JetHull([[1.93,0.5,0.5,-0.51,0],[1.86,0.56,0.57,-0.575,0],[1.69,0.62,0.64,-0.655,-0.01],[1.44,0.645,0.7,-0.74,-0.02],[1.07,0.655,0.73,-0.78,-0.02],[0.69,0.66,0.73,-0.78,-0.02],[0.2,0.645,0.73,-0.78,0],[-0.25,0.61,0.73,-0.78,0.02],[-1.0,0.575,0.73,-0.78,0.04],[-2.1,0.55,0.73,-0.77,0.05],[-3.1,0.45,0.72,-0.74,0.05],[-3.72,0.41,0.63,-0.665,0.04],[-4.3,0.36,0.54,-0.6,0.03],[-4.9,0.28,0.46,-0.54,0],[-5.6,0.18,0.36,-0.48,-0.04],[-6.15,0.11,0.27,-0.44,-0.08],[-6.32,0.04,0.2,-0.32,-0.06]] as JetSec[], 2.3, true, 2.1);
      // Kanat: kökte hücum kenarı 0,655, veter 2,555; 6° yukarı açı
      const WR = [[0.635,-0.57,0.655,2.555,0.37],[1.224,-0.508,0.562,2.323,0.33],[2.4,-0.385,0.424,1.919,0.26],[3.576,-0.261,0.308,1.572,0.2],[4.753,-0.138,0.169,1.248,0.14],[5.224,-0.088,0.123,1.168,0.125],[5.576,-0.051,-0.016,0.98,0.1],[5.81,-0.027,-0.19,0.635,0.07],[5.93,-0.014,-0.36,0.23,0.03]] as WingRow[];
      const TR = [[0.282,0.14,-5.044,1.236,0.11],[0.635,0.14,-5.17,1.09,0.1],[1.224,0.14,-5.357,0.853,0.08],[1.812,0.14,-5.53,0.64,0.06],[2.047,0.14,-5.657,0.43,0.045],[2.165,0.14,-5.85,0.12,0.015]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const wy = (s: number) => -0.57 + 0.105 * (s - 0.635);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(1.93, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[1.93, 0.45, 0.45, -0.46, 0], [1.83, 0.44, 0.44, -0.45, 0]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve ön sıra silindirler
          new THREE.CylinderGeometry(0.26, 0.26, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0, 1.84),
          ...(DETAIL ? crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * 0.35, Math.sin(a) * 0.35, 1.85), 'dark');
          })) : []),
          spinnerRows([[2.597, 0], [2.52, 0.13], [2.4, 0.2], [2.25, 0.25], [2.1, 0.275], [1.98, 0.28]], 0),
          // Yağ soğutucu ağzı: kaporta dudağının altında
          tag(new THREE.BoxGeometry(0.26, 0.07, 0.06).translate(0, -0.43, 1.9), 'dark'),
          // Egzoz: kaportanın arkasında iki yanda altışar, dik sıra; ağızlar dışa ve geriye
          ...[1, -1].flatMap((s) => (DETAIL ? [0.37, 0.24, 0.11, -0.02, -0.15, -0.27] : [0.24, -0.02, -0.27]).map((y) => {
            const p = v(s * (H.sideX(0.9, y) - 0.01), y, 0.9);
            return tag(rod(p, p.clone().add(v(s * 0.07, 0, -0.13)), DETAIL ? 0.034 : 0.05, 5), 'dark');
          })),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.4, -0.9, 0.3], [-0.9, -1.6, 0.42], [-1.6, -1.95, 0.3]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...jetCanopy({
            screen: [[-0.2, 0.15, 0.76, 0.6, 0.72], [-0.72, 0.37, 1.07, 0.58, 0.82]],
            glass: [[-0.72, 0.37, 1.07, 0.58, 0.82], [-1.0, 0.41, 1.11, 0.58, 0.84], [-1.57, 0.41, 1.1, 0.58, 0.84], [-1.8, 0.34, 0.99, 0.6, 0.81], [-1.95, 0.2, 0.85, 0.62, 0.77]],
            aft: [[-1.92, 0.22, 0.86, 0.62, 0.77], [-2.1, 0.06, 0.76, 0.66, 0.74]],
            frames: [-0.72, -1.17, -1.57],
            posts: [[0.14, 0.74, -0.2], [0.34, 0.98, -0.72]],
            pilot: { z: -1.25, len: 1.1, h: 0.36, y: 0.67, w: 0.27 },
            p: 2.6,
            rails: [0.62],
          }),
          // Ahşap anten direği kapağın arkasında, teli dikey kuyruğun tepesine
          mastRod(0.72, -2.41, 1.5, -2.45, 0.02),
          tag(rod(v(0, 1.5, -2.45), v(0, 1.6, -6.1), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.76, span: [3.3, 5.45] }),
          ...rowFlap(WR, 0.75, 3.25, 0.72),
          // Kanat topları (Tip 99-2): uzun namlular hücum kenarından ~0,55 m çıkar
          ...[1, -1].flatMap((s) => ([[2.3, 1.0], [2.6, 0.97]] as [number, number][]).map(([x, z1]) =>
            tag(rod(v(s * x, wy(x) - 0.04, 0.36), v(s * x, wy(x) - 0.04, z1), 0.028, 6), 'dark'))),
          // Pitot borusu: iskele kanadının hücum kenarından ileri
          tag(rod(v(4.6, wy(4.6) - 0.02, 0.15), v(4.6, wy(4.6) - 0.02, 0.5), 0.016, 5), 'dark'),
          ...(DETAIL ? [tag(rod(v(4.6, wy(4.6) - 0.02, 0.48), v(4.6, wy(4.6) - 0.02, 0.68), 0.009, 5), 'dark')] : []),
          ...planWing(TR, { xh: 0.74, span: [0.282, 1.95], name: 'elevator' }),
          ...hingedFin(H, [[0.45,-5.04],[0.6,-5.14],[0.85,-5.33],[1.23,-5.58],[1.45,-5.8],[1.56,-6.0],[1.58,-6.2]], [[-0.44,-6.25],[-0.44,-6.46],[-0.28,-6.65],[-0.03,-6.71],[0.35,-6.75],[0.73,-6.75],[1.17,-6.71],[1.42,-6.59],[1.56,-6.4],[1.58,-6.27]], -6.25, 0.1, 0.035),
          ...retractTailWheel(-5.9, -0.67, 0.11, 0.06, -0.38, -5.78),
        ],
        props: [{ z: 2.11, y: 0, r: 1.65, blades: 4 }],
        markZ: -4.2,
        markY: 0,
        markR: 0.36,
        soot: [[0.66, 0.05, 0.85, 2.4]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.9, -0.01, -0.28], kind: 'red' },
          { p: [-5.9, -0.01, -0.28], kind: 'green' },
          { p: [0, 0.3, -6.78], kind: 'white' },
        ],
      };
    }
    case 'd3a': {
      // Aichi D3A1 (Tip 99 gemi bombardıman uçağı, Model 11), üç görünüş çiziminden (255,1 piksel/m) ve fotoğraflardan. Kinsei 43 yıldız
      // motoru yuvarlak kaportada, göbeksiz üç palalı pervane; eliptik kanat, sabit takım ve teker tulumları, kanat altında döner pike
      // frenleri. Uzun çerçeveli kapak altında pilot ve arkaya bakan nişancı, önde teleskopik nişangâh. Dikey kuyruğun önünde uzun sırt yüzgeci.
      const H = new JetHull([[2.113,0.5,0.517,-0.517,0],[1.948,0.6,0.621,-0.619,0],[1.674,0.63,0.649,-0.645,0],[1.247,0.635,0.661,-0.659,0],[1.196,0.592,0.662,-0.662,-0.02],[0.694,0.589,0.731,-0.678,0.006],[0.145,0.58,0.768,-0.69,0.019],[-0.169,0.576,0.83,-0.694,0],[-1.07,0.551,0.83,-0.694,0],[-1.886,0.53,0.83,-0.685,0],[-2.246,0.514,0.72,-0.678,-0.02],[-2.442,0.508,0.655,-0.659,-0.022],[-3.422,0.46,0.574,-0.61,-0.038],[-4.598,0.38,0.474,-0.51,-0.038],[-5.578,0.285,0.378,-0.39,-0.026],[-6.558,0.172,0.257,-0.225,-0.004],[-7.146,0.098,0.167,-0.092,0.018],[-7.538,0.043,0.094,0.01,0.032],[-7.621,0.012,0.063,0.039,0.031]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.551,-0.41,0.87,3.508,0.46],[0.802,-0.41,0.858,3.026,0.46],[1.06,-0.41,0.843,2.93,0.46],[1.746,-0.41,0.819,2.905,0.446],[2.628,-0.313,0.731,2.807,0.39],[3.569,-0.21,0.613,2.628,0.33],[4.51,-0.106,0.474,2.35,0.269],[5.294,-0.02,0.323,2.025,0.219],[5.921,0.049,0.163,1.695,0.179],[6.392,0.101,0.008,1.358,0.149],[6.705,0.135,-0.116,1.086,0.129],[6.94,0.161,-0.227,0.804,0.114],[7.113,0.18,-0.333,0.466,0.05],[7.172,0.186,-0.427,0.212,0.02]] as WingRow[];
      const TR = [[0.433,0.063,-5.802,1.754,0.17],[0.747,0.063,-5.89,1.66,0.16],[1.06,0.063,-5.988,1.521,0.145],[1.374,0.063,-6.113,1.348,0.125],[1.688,0.063,-6.286,1.103,0.1],[2.001,0.063,-6.507,0.729,0.065],[2.099,0.063,-6.609,0.541,0.045],[2.174,0.063,-6.735,0.294,0.02]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const GX = 1.662;
      // Düşük ayrıntıda kanat ve tulum satırları seyrek
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 9);
      // Teker tulumu ve bacak kaportası (çizimin yan ve ön görünüşünden)
      const spat = (s: number): Geo[] => [
        new JetHull([[1.094,0.04,-1.494,-1.572,-1.533],[1.03,0.11,-1.33,-1.74,-1.533],[0.89,0.155,-1.176,-1.889,-1.532],[0.733,0.172,-1.117,-1.913,-1.515],[0.498,0.176,-1.105,-1.913,-1.509],[0.223,0.165,-1.121,-1.886,-1.503],[0.027,0.14,-1.188,-1.831,-1.51],[-0.169,0.105,-1.258,-1.768,-1.513],[-0.365,0.063,-1.345,-1.69,-1.518],[-0.521,0.024,-1.427,-1.599,-1.513]].filter((_, i) => DETAIL || i % 2 === 0 || i === 9) as JetSec[], 2.3, false).geo(10).translate(s * GX, 0, 0),
        new JetHull([[0.7,0.012,-0.58,-1.16,-0.87],[0.61,0.07,-0.58,-1.16,-0.87],[0.46,0.082,-0.58,-1.16,-0.87],[0.29,0.012,-0.58,-1.16,-0.87]] as JetSec[], 2.2, false).geo(8).translate(s * GX, 0, 0),
        ...wheelParts(0.468, 0.2, s * GX, -1.649, 0.507).map((g) => tag(g, 'dark')),
      ];
      // Pike freni: kanat altında, ön kirişin hizasında askılara bağlı dar levha; açılınca akışa dik döner
      const brake = (s: number): Geo[] => {
        const at = (x: number, k: number, drop: number) => { const q = rowAt(WR, x); return v(s * x, q[1] - 0.42 * q[4] - drop, q[2] - k * q[3]); };
        const a = at(2.5, 0.14, 0.11);
        const b = at(4.2, 0.14, 0.11);
        const ax = b.clone().sub(a);
        const len = ax.length();
        ax.normalize();
        const c = a.clone().add(b).multiplyScalar(0.5);
        const plate = new THREE.BoxGeometry(len, 0.016, 0.2).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(v(1, 0, 0), ax)).translate(c.x, c.y, c.z);
        const hang = DETAIL ? [2.6, 3.35, 4.1].map((x) => tag(rod(at(x, 0.14, 0.11), at(x, 0.14, -0.02), 0.014, 4), 'dark')) : [];
        return [...hang, ...joint(s > 0 ? 'airbrakeL' : 'airbrakeR', [c.x, c.y, c.z], [plate], false, [ax.x, ax.y, ax.z])];
      };
      const scoop = new JetHull([[1.54,0.13,-0.6,-0.72,-0.66],[1.38,0.155,-0.6,-0.81,-0.71],[1.3,0.16,-0.6,-0.823,-0.72],[0.757,0.16,-0.6,-0.79,-0.7],[0.6,0.1,-0.6,-0.73,-0.67]] as JetSec[], 3, true);
      const pq = rowAt(WR, 5.815);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.113, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.113, 0.45, 0.467, -0.467, 0], [2.013, 0.44, 0.457, -0.457, 0]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.22, 0.22, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0, 2.02),
          ...(DETAIL ? crudeCyl(Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.11, 0.11, 0.1).rotateZ(a).translate(Math.cos(a) * 0.34, Math.sin(a) * 0.34, 2.03), 'dark');
          })) : []),
          // Pervane göbeği (kaporta başlığı yok): mil, pala kökleri
          spinnerRows([[2.638, 0], [2.63, 0.045], [2.5, 0.05], [2.47, 0.095], [2.27, 0.1], [2.24, 0.15], [2.1, 0.16]], 0),
          // Kaporta arkasında alt yanlarda egzoz ağızları
          ...[1, -1].map((s) => {
            const p = H.pt(1.16, -0.9, 0.02, s);
            return tag(new THREE.CylinderGeometry(0.045, 0.055, 0.28, sg(6)).rotateX(Math.PI / 2).translate(p[0], p[1], p[2] - 0.1), 'dark');
          }),
          // Yağ soğutucu ağzı kaportanın altında
          underPaint(scoop.geo(8, [false, true])),
          radFace(scoop.disc(1.54, 1, 8).translate(0, 0, -0.03), 0.04, 0.06),
          ...(DETAIL ? [1, -1].flatMap((s) => [
            // Tüfek olukları (kaportanın arkasında, üstte) ve kaportadaki ateş delikleri
            tag(rod(v(...H.pt(1.18, 1.14, -0.016, s)), v(...H.pt(0.86, 1.14, -0.016, s)), 0.026, 5), 'dark'),
            tag(new THREE.SphereGeometry(0.035, 6, 4).scale(1, 1, 0.5).translate(...H.pt(2.06, 1.12, 0.0, s)), 'dark'),
          ]) : []),
          // Teleskopik nişangâh: ön camın içinden öne uzanır
          tag(rod(v(0, 0.855, 0.674), v(0, 0.855, 0.0), 0.024, 6), 'dark'),
          ...(DETAIL ? [0.498, 0.274].map((z) => tag(rod(v(0, 0.7, z), v(0, 0.855, z), 0.012, 4), 'dark')) : []),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.2, -1.0, 0.44], [-1.0, -1.9, 0.46], [-1.9, -2.3, 0.36]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...jetCanopy({
            screen: [[0.145, 0.14, 0.778, 0.58, 0.7], [-0.122, 0.37, 1.037, 0.58, 0.82]],
            glass: [[-0.122, 0.37, 1.037, 0.58, 0.82], [-0.694, 0.38, 1.03, 0.58, 0.82], [-1.294, 0.39, 1.0, 0.58, 0.81], [-1.886, 0.4, 0.966, 0.58, 0.8], [-2.089, 0.37, 0.866, 0.58, 0.76], [-2.246, 0.3, 0.76, 0.58, 0.7], [-2.391, 0.17, 0.68, 0.58, 0.64]],
            aft: [[-2.35, 0.2, 0.7, 0.58, 0.64], [-2.56, 0.08, 0.66, 0.58, 0.62]],
            frames: DETAIL ? [-0.122, -0.412, -0.694, -1.015, -1.294, -1.478, -1.886, -2.066] : [-0.122, -0.694, -1.294, -1.886],
            posts: [[0.14, 0.768, 0.145], [0.37, 1.02, -0.122]],
            pilot: { z: -0.45, len: 1.1, h: 0.36, y: 0.8, w: 0.27 },
            p: 3,
            rails: DETAIL ? [1.25, 0.62] : [],
          }),
          // Nişancının 7,7 mm tüfeği: arka camın içinden arkaya yukarı
          tag(rod(v(0, 0.74, -2.15), v(0, 0.84, -2.62), 0.016, 5), 'dark'),
          // Anten direği kapağın ortasında, teli dikey kuyruğun tepesine
          mastRod(1.0, -1.28, 1.45, -1.297, 0.016),
          tag(rod(v(0, 1.45, -1.297), v(0, 1.788, -6.448), 0.004, 3), 'dark'),
          ...planWing(WL, { xh: 0.79, span: [4.51, 6.94] }),
          ...rowFlap(WR, 1.02, 3.61, 0.835),
          ...[1, -1].flatMap((s) => [...spat(s), ...brake(s)]),
          // Pitot borusu: sancak kanadının hücum kenarından ileri (çizimdeki yerinde)
          tag(rod(v(-5.815, pq[1], pq[2] - 0.05), v(-5.815, pq[1], pq[2] + 0.4), 0.016, 5), 'dark'),
          ...(DETAIL ? [tag(rod(v(-5.815, pq[1], pq[2] + 0.38), v(-5.815, pq[1], pq[2] + 0.56), 0.009, 5), 'dark')] : []),
          ...planWing(TR, { xh: 0.62, span: [0.433, 2.001], name: 'elevator' }),
          ...hingedFin(H, [[0.553,-3.775],[0.627,-4.206],[0.678,-4.99],[0.706,-5.461],[0.733,-5.578],[0.878,-5.762],[1.035,-5.843],[1.192,-5.931],[1.348,-6.033],[1.505,-6.147],[1.662,-6.28],[1.819,-6.435],[1.929,-6.597],[1.976,-6.762]], [[0.29,-7.419],[0.408,-7.407],[0.721,-7.397],[1.035,-7.387],[1.192,-7.376],[1.348,-7.348],[1.505,-7.309],[1.662,-7.252],[1.819,-7.148],[1.929,-6.95],[1.976,-6.825]], -6.768, 0.14, 0.05),
          ...fixedTailWheel(-6.774, -0.5, 0.108, 0.07, -0.259, -6.578),
          // Gemi iniş kancası gövdenin altında toplu
          ...(DETAIL ? [tag(rod(v(0, -0.055, -7.107), v(0, -0.149, -7.413), 0.014, 4), 'dark')] : []),
        ],
        props: [{ z: 2.34, y: 0, r: 1.55, blades: 3 }],
        markZ: -3.4,
        markY: -0.02,
        markR: 0.32,
        soot: [[0.45, -0.5, 1.1, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [7.17, 0.19, -0.5], kind: 'red' },
          { p: [-7.17, 0.19, -0.5], kind: 'green' },
          { p: [0, 0.05, -7.64], kind: 'white' },
        ],
      };
    }
    case 'g4m': {
      // Mitsubishi G4M2 (Tip 1 kara taarruz uçağı, Model 22), üç görünüş çiziminden (145,2 piksel/m). Puro biçimli derin gövde, camlı
      // bombardıman burnu, geniş kokpit serası, sırtta 20 mm'lik döner taret, yanlarda nişancı kapakları, kuyruk konisinde 20 mm top.
      // Kasei motorları kanadın altına asılı derin nasellerde, göbekli dört palalı pervane. Düz konik orta kanat; yatay kuyruk dikey
      // kuyruğun dibinde, gövdenin üstünde. Ana takım nasellere öne toplanır, kuyruk tekeri sabit.
      const H = new JetHull([[6.117,0.468,0.706,-0.203,0.251],[5.704,0.672,0.909,-0.444,0.233],[4.877,0.823,1.13,-0.758,0.186],[4.498,0.854,1.195,-0.809,0.193],[4.051,0.892,1.257,-0.851,0.203],[3.637,0.909,1.312,-0.892,0.21],[3.224,0.923,1.35,-0.937,0.3],[2.397,0.933,1.35,-1.016,0.3],[0.744,0.933,1.35,-1.116,0.29],[-0.083,0.944,1.622,-1.233,0.195],[-1.736,0.961,1.44,-1.336,0.052],[-3.389,0.978,1.443,-1.316,0.064],[-5.043,0.995,1.419,-1.137,0.141],[-6.696,0.968,1.364,-1.092,0.136],[-8.349,0.93,1.257,-1.044,0.106],[-10.003,0.84,1.092,-0.947,0.073],[-11.656,0.682,0.865,-0.789,0.038],[-12.483,0.592,0.789,-0.627,0.081],[-13.034,0.379,0.431,-0.341,0.045],[-13.344,0.055,0.1,-0.024,0.038]] as JetSec[], 2.3, true, 2.2);
      const WR = [[0.72,0.193,1.395,4.802,0.775],[1.409,0.253,1.312,4.585,0.737],[4.164,0.49,0.978,3.751,0.582],[7.609,0.788,0.561,2.714,0.388],[9.676,0.966,0.313,2.091,0.272],[11.742,1.144,0.062,1.44,0.156],[12.087,1.174,-0.014,1.309,0.137],[12.328,1.195,-0.22,0.896,0.08],[12.417,1.203,-0.496,0.276,0.03]] as WingRow[];
      const TR = [[0.651,1.45,-9.755,2.384,0.3],[2.029,1.45,-10.085,1.932,0.26],[3.269,1.45,-10.395,1.529,0.21],[4.509,1.45,-10.705,1.119,0.15],[4.784,1.45,-10.802,0.964,0.12],[4.936,1.45,-11.036,0.551,0.04]] as WingRow[];
      const NR = [[3.479,0.71,0.706,-0.851,-0.073],[3.293,0.737,0.747,-0.885,-0.069],[2.466,0.74,0.775,-0.858,-0.041],[1.64,0.74,0.761,-0.885,-0.062],[0.813,0.725,0.72,-0.906,-0.093],[-0.014,0.634,0.431,-0.906,-0.238],[-0.84,0.482,0.155,-0.772,-0.308],[-1.392,0.31,0.017,-0.589,-0.286],[-1.874,0.055,-0.017,-0.086,-0.051]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number, dy: number, dz: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, dy, dz),
        tag(pod.disc(3.479, 1, 12).translate(s * x, dy, dz + -0.08), 'dark'),
        tag(new JetHull([[3.479, 0.62, 0.62, -0.76, -0.073], [3.38, 0.61, 0.61, -0.75, -0.073]], 2.2, false).geo(12).translate(s * x, dy, dz), 'dark'),
        spinnerRows([[4.106,0],[3.982,0.152],[3.789,0.276],[3.596,0.344],[3.44,0.372]], 0, s * x).translate(0, dy, dz),
        // Kaporta kulakçıklarının arkasında egzoz boruları (iki yanda üçer)
        ...(DETAIL ? [1, -1].flatMap((k) => [-0.5, -0.1, 0.3].map((a) => {
          const p = pod.pt(2.0, a, 0.02, k);
          return tag(new THREE.CylinderGeometry(0.035, 0.045, 0.26, sg(5)).rotateX(Math.PI / 2).translate(p[0] + s * x, p[1] + dy, p[2] - 0.08 + dz), 'dark');
        })) : []),
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          // Burun gövdeyle aynı boyalı metal; yanlarda üç sıra küçük pencere, yalnız uçta sık çerçeveli kısa cam kafes (kullanıcı
          // 12-08: "o kadar cam yok"; önceden bütün burun camdı)
          tag(H.disc(6.117, 1, 14), 'dark'),
          ...noseGlass(G4M_TIP, [6.593, 6.531, 6.117], DETAIL ? [6.45, 6.33, 6.2, 6.117] : [6.33, 6.117]),
          ...[1, -1].flatMap((sd) => [0.42, 0.85, -0.42, -0.85].map((ang) => {
            const tip = new JetHull(G4M_TIP, 2.2);
            return tag(rod(v(...tip.pt(6.117, ang, 0.006, sd)), v(...tip.pt(6.531, ang * 0.8, 0.006, sd)), 0.018, 4), 'dark');
          })),
          ...[1, -1].flatMap((sd) => ([
            [5.92, 5.72, 0.48, 0.66], [5.62, 5.2, 0.48, 0.66],
            [5.92, 5.68, 0.05, 0.27], [5.55, 5.15, 0.05, 0.27], [5.0, 4.62, 0.02, 0.3],
            [5.92, 5.7, -0.5, -0.3], [5.55, 5.15, -0.5, -0.3], [5.0, 4.68, -0.5, -0.3],
          ] as [number, number, number, number][]).map(([z0, z1, a0, a1]) => tag(H.patch(sd, z0, z1, a0, a1, 0.008), 'dark'))),
          // Burun tüfeği
          tag(rod(v(0, 0.26, 6.5), v(0, 0.24, 6.95), 0.014, 5), 'dark'),
          // Kokpit içi (camdan koyu görünür)
          tag(H.patch(1, 3.55, 0.8, Math.PI / 2 - 0.95, Math.PI / 2 + 0.95, 0.006), 'dark'),
          ...jetCanopy({
            screen: G4M_SCREEN,
            glass: G4M_CAB,
            aft: [[0.8, 0.79, 1.69, 0.8, 1.0], [-0.2, 0.86, 1.6, 0.8, 0.9]],
            frames: [],
            posts: [[0.48, 1.29, 3.748], [0.72, 1.6, 3.396]],
            pilot: { z: 2.85, len: 1.35, h: 0.4, y: 1.22, w: 0.75 },
            p: 3,
          }),
          // Kokpit serası çizimdeki gibi sık çerçeveli (2026-12-09; önceden seyrek halkalı tek cam): yanda dört bölme, büyük
          // camların üstünde ince şerit; çatıda omurganın iki yanında iki sıra cam, şeritle arasında kalın metal bant. Ön camda
          // orta dikme ve iki yanda çapraz çerçeve
          ...glazedNose(G4M_CAB, {
            p: 3, w: 0.036, r: 0.032,
            rings: [3.396, 3.017, 2.473, 1.915, 1.364, 0.8],
            ribs: [0.03, 0.58, 1.37, Math.PI / 2], ribZ: [3.396, 0.75],
            metal: [[3.396, 0.75, 0.88, 1.13]],
            zLines: [[[3.39, 0.05], [3.03, 0.56]]],
          }),
          ...glazedNose(G4M_SCREEN, { p: 3.2, w: 0.02, r: 0.022, rings: [], ribs: [0.9, Math.PI / 2], ribZ: [3.748, 3.396] }),
          ...podAt(2.911, 0, 0),
          ...planWing(WR, { xh: 0.82, span: [7.609, 11.742] }),
          ...rowFlap(WR, 1.1, 7.4, 0.84),
          // Sırt tareti: 20 mm top
          ...turretDome(1.443, -2.404, 0.586, 0.88, [0, 1.822, -3.789], 0),
          // Yan nişancı kapakları ve tüfekleri; sol arkada yuvarlak giriş kapısının çerçevesi
          ...[1, -1].flatMap((s) => [tag(H.patch(s, -4.63, -5.66, -0.2, 0.4, 0.008), 'dark'), tag(rod(v(s * 0.96, 0.12, -5.1), v(s * 1.02, 0.1, -5.75), 0.014, 5), 'dark')]),
          ...(DETAIL ? [tag(new THREE.TorusGeometry(0.47, 0.018, 4, 20).rotateY(Math.PI / 2).translate(H.sideX(-6.66, 0.02) + 0.005, 0.02, -6.66), 'dark')] : []),
          // Kuyruk konisi: camlı nişancı yeri ve 20 mm top
          ...[1, -1].map((s) => tag(H.patch(s, -12.05, -12.95, -0.55, 0.75, 0.008), 'dark')),
          tag(rod(v(0, 0.04, -13.1), v(0, 0.04, -13.8), 0.024, 6), 'dark'),
          // Telsiz anteni direği ve teli
          mastRod(1.4, -4.2, 1.72, -4.2, 0.02),
          tag(rod(v(0, 1.72, -4.2), v(0, 3.5, -11.0), 0.004, 3), 'dark'),
          // Pitot borusu burnun altında
          ...(DETAIL ? [tag(rod(v(0.25, -0.86, 3.75), v(0.25, -1.0, 3.75), 0.012, 4), 'dark'), tag(rod(v(0.25, -1.0, 3.72), v(0.25, -1.0, 4.0), 0.012, 4), 'dark')] : []),
          ...planWing(TR, { xh: 0.74, span: [0.651, 4.509], name: 'elevator' }),
          ...hingedFin(H, [[1.051,-8.432],[1.23,-8.694],[1.781,-9.228],[2.332,-9.758],[2.883,-10.282],[3.434,-10.84],[3.613,-11.105],[3.71,-11.415]], [[0.83,-12.779],[1.23,-12.683],[1.781,-12.545],[2.332,-12.407],[2.883,-12.269],[3.434,-12.059],[3.613,-11.897],[3.71,-11.677]], -11.697, 0.3, 0.1),
          ...fixedTailWheel(-9.211, -1.202, 0.255, 0.13, -0.95, -9.05),
        ],
        props: [{ z: 3.741, x: 2.911, y: 0, r: 1.7, blades: 4 }, { z: 3.741, x: -2.911, y: 0, r: 1.7, blades: 4 }],
        markZ: -6.66,
        markY: 0.02,
        markR: 0.5,
        soot: [[3.2, -0.2, 1.9, 3]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [12.43, 1.2, -0.45], kind: 'red' },
          { p: [-12.43, 1.2, -0.45], kind: 'green' },
          { p: [0, 0.04, -13.36], kind: 'white' },
        ],
      };
    }
    case 'd4y': {
      // Yokosuka D4Y3 Suisei (Model 33), üç görünüş çiziminden (261,4 piksel/m; çizim aynı gövdeli D4Y4, RATO roketleri ve dış bombası
      // alınmadı). Sıra motor için tasarlanmış ince gövdenin önünde geniş Kinsei kaportası ve altında yağ soğutucu çenesi; uzun çerçeveli
      // kapak altında pilot ve arkaya bakan nişancı, önde teleskopik nişangâh. Küçük, düz konik kanat; bomba gövde içindeki bölmede.
      // Takım içe toplanır, kuyruk tekeri sabit.
      const H = new JetHull([[2.483,0.451,0.461,-0.495,-0.047],[2.414,0.509,0.503,-0.559,-0.058],[2.223,0.574,0.574,-0.614,-0.05],[1.802,0.612,0.624,-0.645,-0.041],[1.649,0.581,0.641,-0.752,-0.085],[1.343,0.52,0.668,-0.886,-0.139],[0.96,0.448,0.698,-0.924,-0.143],[0.233,0.44,0.74,-0.932,-0.126],[-0.149,0.438,0.828,-0.935,-0.084],[-1.488,0.432,0.828,-0.935,-0.084],[-2.636,0.398,0.779,-0.855,-0.068],[-3.363,0.36,0.606,-0.775,-0.115],[-3.707,0.339,0.52,-0.736,-0.138],[-4.396,0.291,0.446,-0.681,-0.148],[-5.084,0.239,0.371,-0.604,-0.146],[-5.773,0.176,0.293,-0.52,-0.144],[-6.461,0.099,0.224,-0.417,-0.127],[-6.844,0.046,0.186,-0.331,-0.103],[-7.035,0.011,0.013,-0.216,-0.132]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.413,-0.314,0.593,2.636,0.462],[0.757,-0.296,0.593,2.561,0.441],[1.523,-0.258,0.557,2.387,0.393],[2.67,-0.199,0.499,2.123,0.322],[3.2,-0.173,0.472,1.999,0.289],[4.966,-0.083,0.386,1.574,0.179],[5.233,-0.069,0.333,1.366,0.162],[5.402,-0.061,0.26,1.146,0.152],[5.57,-0.052,0.143,0.83,0.141],[5.654,-0.048,0.05,0.597,0.06],[5.723,-0.045,-0.092,0.268,0.02]] as WingRow[];
      const TR = [[0.298,0.174,-5.228,1.503,0.13],[0.987,0.174,-5.354,1.282,0.115],[1.676,0.174,-5.48,1.06,0.095],[2.364,0.174,-5.627,0.792,0.07],[2.487,0.174,-5.721,0.604,0.05],[2.548,0.174,-5.807,0.432,0.035],[2.601,0.174,-5.964,0.115,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const cab = jetCanopy({
        screen: [[0.233, 0.12, 0.766, 0.56, 0.66], [-0.187, 0.3, 1.054, 0.56, 0.8]],
        glass: [[-0.187, 0.3, 1.054, 0.56, 0.8], [-0.608, 0.306, 1.064, 0.56, 0.8], [-1.297, 0.306, 1.018, 0.56, 0.78], [-1.985, 0.3, 0.949, 0.56, 0.75], [-2.674, 0.27, 0.822, 0.56, 0.7], [-3.363, 0.2, 0.66, 0.56, 0.62], [-3.63, 0.1, 0.57, 0.5, 0.54]],
        aft: [[-3.58, 0.12, 0.585, 0.5, 0.54], [-3.8, 0.05, 0.53, 0.48, 0.5]],
        frames: DETAIL ? [-0.187, -0.371, -0.784, -1.079, -1.415, -1.76, -2.345, -2.678, -3.018] : [-0.187, -1.079, -1.76, -2.678],
        posts: [[0.12, 0.756, 0.233], [0.3, 1.04, -0.187]],
        pilot: { z: -0.75, len: 1.1, h: 0.36, y: 0.8, w: 0.27 },
        p: 3,
        rails: DETAIL ? [1.2, 0.6] : [],
      });
      // Arka koltuk: nişancı / telsizci
      canopySink.push({ z: -2.3, len: 1.0, h: 0.3, y: 0.64, w: 0.27, bubble: true, crew: true });
      // Yağ soğutucu çenesi: kaportanın hemen arkasında, ağzı önde
      const chin = new JetHull([[1.78,0.3,-0.5,-0.86,-0.7],[1.6,0.33,-0.5,-0.91,-0.72],[1.0,0.33,-0.5,-0.93,-0.74],[0.8,0.25,-0.5,-0.93,-0.74]] as JetSec[], 3, true);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.483, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.483, 0.4, 0.411, -0.445, -0.047], [2.383, 0.39, 0.401, -0.435, -0.047]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.24, 0.24, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, -0.02, 2.39),
          ...(DETAIL ? crudeCyl(Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * 0.32, -0.02 + Math.sin(a) * 0.32, 2.4), 'dark');
          })) : []),
          spinnerRows([[3.244,0],[3.16,0.084],[2.988,0.164],[2.816,0.207],[2.682,0.222],[2.5,0.215]], 0),
          // Kaportanın arkasında yanlarda egzoz boruları, çenede yağ soğutucu ağzı
          ...[1, -1].flatMap((s) => (DETAIL ? [-0.55, -0.2, 0.15, 0.5] : [-0.2]).map((a) => {
            const p = H.pt(1.74, a, 0.025, s);
            return tag(new THREE.CylinderGeometry(0.028, 0.036, 0.22, sg(5)).rotateX(Math.PI / 2).translate(p[0], p[1], p[2] - 0.08), 'dark');
          })),
          underPaint(chin.geo(8, [false, true])),
          radFace(chin.disc(1.78, 1, 8).translate(0, 0, -0.03), 0.04, 0.06),
          ...(DETAIL ? [1, -1].flatMap((s) => [
            // Burun tüfeklerinin olukları ve kaportadaki ateş delikleri
            tag(rod(v(...H.pt(1.7, 1.2, -0.014, s)), v(...H.pt(1.3, 1.2, -0.014, s)), 0.024, 5), 'dark'),
            tag(new THREE.SphereGeometry(0.032, 6, 4).scale(1, 1, 0.5).translate(...H.pt(2.36, 1.15, 0.0, s)), 'dark'),
          ]) : []),
          // Teleskopik nişangâh
          tag(rod(v(0, 0.779, 0.635), v(0, 0.779, 0.15), 0.022, 6), 'dark'),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.25, -1.5, 0.42], [-1.5, -2.7, 0.44], [-2.7, -3.4, 0.36]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...cab,
          // Nişancının 13 mm tüfeği
          tag(rod(v(0, 0.64, -2.95), v(0, 0.7, -3.35), 0.018, 5), 'dark'),
          // Anten direği kapağın üstünde, teli dikey kuyruğun tepesine
          mastRod(1.0, -1.775, 1.582, -1.775, 0.016),
          tag(rod(v(0, 1.582, -1.775), v(0, 1.658, -6.079), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.715, span: [3.2, 5.402] }),
          ...rowFlap(WR, 0.5, 3.15, 0.8),
          ...rowBrake(WR, 0.8, 3.1, 0.8),
          ...planWing(TR, { xh: 0.607, span: [0.298, 2.364], name: 'elevator' }),
          ...hingedFin(H, [[0.281,-5.134],[0.358,-5.321],[0.492,-5.386],[0.759,-5.516],[1.027,-5.648],[1.295,-5.78],[1.429,-5.845],[1.563,-5.943],[1.651,-6.06],[1.697,-6.213]], [[-0.216,-7.043],[0.09,-7.029],[0.358,-6.928],[0.759,-6.848],[1.027,-6.796],[1.295,-6.743],[1.429,-6.699],[1.563,-6.601],[1.651,-6.48],[1.697,-6.347]], -6.343, 0.13, 0.05),
          ...fixedTailWheel(-6.454, -0.668, 0.084, 0.05, -0.427, -6.27),
        ],
        props: [{ z: 2.701, y: 0, r: 1.6, blades: 3 }],
        markZ: -4.3,
        markY: -0.12,
        markR: 0.34,
        soot: [[0.5, -0.1, 1.7, 2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [5.72, -0.045, -0.2], kind: 'red' },
          { p: [-5.72, -0.045, -0.2], kind: 'green' },
          { p: [0, 0.1, -7.06], kind: 'white' },
        ],
      };
    }
    case 'ki44': {
      // Ki-44-II Otsu Shoki (Tip 2 tek kişilik avcı), üç görünüş çiziminden (288,3 piksel/m) ve fotoğraflardan. Ha-109 yıldız motoru
      // geniş yuvarlak kaportada, altında yağ soğutucu çenesi; kısa, hızla incelen gövde ve küçük kanat (yüksek kanat yüklemesi).
      // Anten direği ön camın önünde. Kanatta iki 12,7 mm, burunda iki 12,7 mm. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[1.689,0.423,0.499,-0.427,0.016],[1.398,0.633,0.633,-0.643,-0.005],[1.12,0.685,0.675,-0.704,-0.014],[0.843,0.689,0.694,-0.718,-0.012],[0.565,0.666,0.683,-0.737,-0.027],[0.01,0.626,0.73,-0.796,-0.033],[-0.545,0.574,0.742,-0.8,-0.029],[-0.822,0.546,0.721,-0.787,-0.033],[-1.377,0.501,0.711,-0.735,-0.012],[-1.932,0.46,0.701,-0.694,0.004],[-2.487,0.418,0.687,-0.636,0.026],[-2.764,0.397,0.65,-0.605,0.023],[-3.319,0.359,0.6,-0.543,0.028],[-3.874,0.317,0.546,-0.479,0.034],[-4.429,0.276,0.498,-0.416,0.041],[-4.984,0.234,0.449,-0.352,0.049],[-5.539,0.189,0.406,-0.276,0.065],[-6.094,0.137,0.361,-0.196,0.082],[-6.58,0.059,0.277,-0.121,0.078],[-6.906,0.007,-0.052,-0.097,-0.075]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.284,-0.572,0.574,2.523,0.369],[0.562,-0.546,0.574,2.51,0.353],[0.839,-0.52,0.59,2.105,0.336],[1.117,-0.494,0.513,1.982,0.32],[1.394,-0.468,0.439,1.871,0.304],[2.504,-0.365,0.428,1.646,0.24],[3.337,-0.287,0.421,1.41,0.192],[3.892,-0.235,0.418,1.252,0.159],[4.169,-0.209,0.399,1.145,0.143],[4.447,-0.183,0.302,0.89,0.06],[4.724,-0.157,-0.021,0.097,0.02]] as WingRow[];
      const TR = [[0.187,0.073,-4.759,1.093,0.11],[0.361,0.073,-4.802,1.054,0.105],[0.708,0.073,-4.924,0.928,0.095],[1.054,0.073,-5.047,0.76,0.08],[1.401,0.073,-5.168,0.598,0.06],[1.575,0.073,-5.231,0.489,0.045],[1.748,0.073,-5.401,0.104,0.015]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Yağ soğutucu çenesi: kaportanın altında, ağzı önde
      const chin = new JetHull([[1.12,0.14,-0.6,-0.8,-0.71],[1.04,0.17,-0.6,-0.87,-0.74],[0.6,0.17,-0.6,-0.87,-0.74],[0.43,0.11,-0.6,-0.8,-0.72]] as JetSec[], 3, true);
      const gq = rowAt(WR, 1.831);
      const pq = rowAt(WR, 3.236);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(1.689, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[1.689, 0.373, 0.449, -0.377, 0.016], [1.589, 0.363, 0.439, -0.367, 0.016]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.22, 0.22, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0.016, 1.59),
          ...(DETAIL ? crudeCyl(Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * 0.32, 0.016 + Math.sin(a) * 0.32, 1.6), 'dark');
          })) : []),
          spinnerRows([[2.265, 0], [2.23, 0.033], [2.092, 0.147], [1.953, 0.212], [1.814, 0.264], [1.703, 0.288]], 0),
          // Kaportanın arkasında egzoz boruları (yanlarda dörder)
          ...[1, -1].flatMap((s) => (DETAIL ? [-0.9, -0.45, 0.0, 0.45] : [-0.45, 0.0]).map((a) => {
            const p = H.pt(0.67, a, 0.025, s);
            return tag(new THREE.CylinderGeometry(0.03, 0.038, 0.2, sg(5)).rotateX(Math.PI / 2).translate(p[0], p[1], p[2] - 0.07), 'dark');
          })),
          underPaint(chin.geo(8, [false, true])),
          radFace(chin.disc(1.12, 1, 8).translate(0, 0, -0.03), 0.04, 0.06),
          ...(DETAIL ? [1, -1].flatMap((s) => [
            // Burun makinelilerinin olukları ve ateş delikleri
            tag(rod(v(...H.pt(0.56, 1.2, -0.016, s)), v(...H.pt(0.15, 1.2, -0.016, s)), 0.026, 5), 'dark'),
            tag(new THREE.SphereGeometry(0.034, 6, 4).scale(1, 1, 0.5).translate(...H.pt(1.66, 1.2, 0.0, s)), 'dark'),
          ]) : []),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.75, -1.3, 0.34], [-1.3, -2.2, 0.48], [-2.2, -2.6, 0.32]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...jetCanopy({
            screen: [[-0.739, 0.15, 0.762, 0.6, 0.69], [-1.273, 0.27, 1.037, 0.6, 0.85]],
            glass: [[-1.273, 0.27, 1.037, 0.6, 0.85], [-1.6, 0.283, 1.035, 0.6, 0.86], [-1.897, 0.281, 1.02, 0.6, 0.85], [-2.21, 0.219, 0.904, 0.62, 0.8], [-2.487, 0.132, 0.787, 0.66, 0.74]],
            aft: [[-2.45, 0.14, 0.8, 0.66, 0.74], [-2.764, 0.05, 0.66, 0.62, 0.64]],
            frames: [-1.273, -1.897],
            posts: [[0.15, 0.752, -0.739], [0.27, 1.02, -1.273]],
            pilot: { z: -1.65, len: 1.1, h: 0.36, y: 0.71, w: 0.27 },
            p: 2.6,
          }),
          // Anten direği ön camın önünde, teli dikey kuyruğun tepesine
          mastRod(0.742, -0.191, 1.346, -0.191, 0.016),
          tag(rod(v(0, 1.346, -0.191), v(0, 1.339, -6.341), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.77, span: [2.227, 4.447] }),
          ...rowFlap(WR, 0.9, 2.2, 0.78),
          // Kanat makinelileri: namlu hücum kenarından taşar
          ...[1, -1].map((s) => tag(rod(v(s * 1.831, gq[1] - 0.02, gq[2] - 0.1), v(s * 1.831, gq[1] - 0.02, gq[2] + 0.33), 0.018, 5), 'dark')),
          // Pitot borusu iskele kanadında
          tag(rod(v(3.236, pq[1] - 0.04, pq[2] - 0.05), v(3.236, pq[1] - 0.04, pq[2] + 0.42), 0.014, 5), 'dark'),
          ...planWing(TR, { xh: 0.68, span: [0.187, 1.401], name: 'elevator' }),
          ...hingedFin(H, [[0.409,-5.331],[0.434,-5.369],[0.503,-5.458],[0.711,-5.669],[0.919,-5.884],[1.127,-6.096],[1.231,-6.204],[1.294,-6.296],[1.318,-6.365]], [[-0.104,-6.719],[-0.017,-6.854],[0.087,-6.88],[0.295,-6.897],[0.503,-6.892],[0.711,-6.866],[0.919,-6.809],[1.127,-6.696],[1.231,-6.597],[1.294,-6.504],[1.318,-6.448]], -6.407, 0.12, 0.04),
          ...retractTailWheel(-5.39, -0.597, 0.087, 0.05, -0.312, -5.245),
        ],
        props: [{ z: 1.769, y: 0, r: 1.5, blades: 3 }],
        markZ: -4.2,
        markY: 0.04,
        markR: 0.32,
        soot: [[0.6, 0, 0.67, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [4.72, -0.157, -0.05], kind: 'red' },
          { p: [-4.72, -0.157, -0.05], kind: 'green' },
          { p: [0, 0.2, -6.93], kind: 'white' },
        ],
      };
    }
    case 'b5n': {
      // Nakajima B5N2 (Tip 97 gemi taarruz uçağı, Model 12), üç görünüş çiziminden (256,3 piksel/m). Sakae yıldız motoru gövdeden geniş
      // kaportada, göbekli üç palalı pervane; uzun, sık çerçeveli kapak altında pilot, gözcü-bombacı ve arkaya bakan nişancı. Orta bölümü
      // düz, dış kanatları dihedralli geniş kanat. Bomba (ya da torpido) gövde altında. Takım içe toplanır, kuyruk tekeri sabit.
      const H = new JetHull([[2.497,0.536,0.554,-0.55,-0.018],[2.302,0.655,0.671,-0.667,-0.018],[2.107,0.735,0.737,-0.735,-0.019],[1.717,0.661,0.663,-0.663,-0.02],[1.483,0.585,0.64,-0.636,-0.018],[1.092,0.585,0.628,-0.667,-0.04],[-0.234,0.589,0.613,-0.698,-0.062],[-1.014,0.587,0.609,-0.698,-0.064],[-1.795,0.566,0.601,-0.669,-0.054],[-2.575,0.529,0.628,-0.648,-0.03],[-2.965,0.505,0.624,-0.624,-0.02],[-3.746,0.439,0.566,-0.568,-0.021],[-4.526,0.373,0.49,-0.492,-0.021],[-5.306,0.289,0.394,-0.398,-0.022],[-6.087,0.166,0.3,-0.283,-0.011],[-6.75,0.094,0.183,-0.168,-0.013],[-7.14,0.039,0.074,-0.059,-0.013],[-7.281,0.008,0.02,-0.012,-0.016]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.698,-0.42,0.856,3.603,0.575],[1.089,-0.411,0.825,3.17,0.547],[1.869,-0.392,0.763,2.971,0.491],[3.039,-0.278,0.667,2.669,0.408],[4.21,-0.129,0.574,2.364,0.324],[5.38,0.019,0.478,2.054,0.24],[6.161,0.118,0.416,1.849,0.184],[6.941,0.218,0.353,1.59,0.129],[7.331,0.267,0.265,1.274,0.101],[7.565,0.297,0.137,0.878,0.08],[7.721,0.317,-0.02,0.359,0.03]] as WingRow[];
      const TR = [[0.347,0.004,-5.462,1.615,0.14],[0.698,0.004,-5.577,1.457,0.13],[1.089,0.004,-5.704,1.286,0.12],[1.479,0.004,-5.833,1.11,0.105],[1.869,0.004,-5.958,0.94,0.09],[2.259,0.004,-6.131,0.704,0.07],[2.337,0.004,-6.215,0.574,0.055],[2.407,0.004,-6.356,0.336,0.02]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const GLASS: JetSec[] = [[0.624, 0.375, 1.003, 0.6, 0.8], [-0.156, 0.378, 0.983, 0.6, 0.8], [-0.78, 0.378, 0.958, 0.6, 0.79], [-1.405, 0.375, 0.925, 0.6, 0.78], [-2.029, 0.37, 0.893, 0.6, 0.76], [-2.341, 0.36, 0.886, 0.6, 0.75], [-2.653, 0.25, 0.739, 0.6, 0.68]];
      const cab = jetCanopy({
        screen: [[1.092, 0.2, 0.673, 0.6, 0.62], [0.624, 0.375, 1.003, 0.6, 0.8]],
        glass: GLASS,
        aft: [[-2.6, 0.27, 0.76, 0.6, 0.68], [-2.85, 0.1, 0.65, 0.6, 0.63]],
        frames: [0.624, 0, -0.624, -1.249, -1.873, -2.497],
        posts: [[0.19, 0.67, 1.092], [0.37, 0.99, 0.624]],
        pilot: { z: 0.15, len: 1.0, h: 0.36, y: 0.64, w: 0.3 },
        p: 3.2,
        rails: [],
      });
      // Kapak çizimdeki gibi sık çerçeveli: bölüm dikmeleri kalın (çizimde ~6 cm), iki sıra pencereyi ayıran yatay kayıt ve tepede iki
      // boyuna çerçeve. Cam yalnız pencerelerde görünür (tek parça saydam kubbe gibi durmasın).
      const gh = new JetHull(GLASS, 3.2);
      const frameBand = (z: number, half: number): Geo => {
        const q = gh.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.016, q[2] + 0.016, q[3], q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], 3.2, false).geo(10), 'dark');
      };
      const canopyFrames: Geo[] = [
        ...[0.624, 0, -0.624, -1.249, -1.873, -2.497].map((z) => frameBand(z, 0.035)),
        ...(DETAIL ? [0.31, -0.31, -0.94, -1.56, -2.18].map((z) => frameBand(z, 0.014)) : []),
        ...[0.23, 0.94].flatMap((a) => [1, -1].map((sd) => tag(rod(new THREE.Vector3(...gh.pt(0.624, a, 0.008, sd)), new THREE.Vector3(...gh.pt(-2.4, a, 0.008, sd)), 0.022, 4), 'dark'))),
      ];
      // Gözcü-bombacı ve arka nişancı
      canopySink.push({ z: -0.95, len: 1.0, h: 0.34, y: 0.62, w: 0.3, bubble: true, crew: true }, { z: -2.0, len: 0.9, h: 0.32, y: 0.6, w: 0.3, bubble: true, crew: true });
      const pq = rowAt(WR, 5.54);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.497, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.497, 0.486, 0.504, -0.5, -0.018], [2.397, 0.476, 0.494, -0.49, -0.018]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.25, 0.25, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, -0.018, 2.4),
          ...(DETAIL ? crudeCyl(Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.11, 0.11, 0.1).rotateZ(a).translate(Math.cos(a) * 0.36, -0.018 + Math.sin(a) * 0.36, 2.41), 'dark');
          })) : []),
          spinnerRows([[3.036, 0], [3.004, 0.082], [2.887, 0.117], [2.77, 0.14], [2.653, 0.156], [2.517, 0.164]], 0),
          // Kaportanın arkasında alt yanlarda egzoz ağızları
          ...[1, -1].map((s) => {
            const p = H.pt(1.6, -0.75, 0.02, s);
            return tag(new THREE.CylinderGeometry(0.045, 0.055, 0.3, sg(6)).rotateX(Math.PI / 2).translate(p[0], p[1], p[2] - 0.12), 'dark');
          }),
          // Kokpit içi (camdan koyu görünür)
          ...([[0.6, -0.6, 0.5], [-0.6, -1.8, 0.5], [-1.8, -2.7, 0.44]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...cab,
          ...canopyFrames,
          // Arka nişancının 7,7 mm tüfeği
          tag(rod(v(0, 0.82, -2.3), v(0, 0.9, -2.75), 0.016, 5), 'dark'),
          // Anten direği kapağın üstünde, teli dikey kuyruğun tepesine
          mastRod(0.95, -1.834, 1.51, -1.834, 0.018),
          tag(rod(v(0, 1.51, -1.834), v(0, 1.54, -6.0), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.745, span: [4.99, 7.331] }),
          ...rowFlap(WR, 1.089, 4.99, 0.82),
          // Pitot borusu iskele kanadında
          tag(rod(v(5.54, pq[1] - 0.05, pq[2] - 0.05), v(5.54, pq[1] - 0.05, pq[2] + 0.45), 0.015, 5), 'dark'),
          ...planWing(TR, { xh: 0.617, span: [0.347, 2.259], name: 'elevator' }),
          ...hingedFin(H, [[0.41,-5.345],[0.441,-5.384],[0.496,-5.416],[0.808,-5.591],[1.12,-5.769],[1.432,-5.944],[1.588,-6.042],[1.697,-6.165],[1.736,-6.282]], [[-0.012,-7.281],[0.027,-7.261],[0.183,-7.043],[0.339,-6.996],[0.496,-6.972],[0.808,-6.935],[1.12,-6.9],[1.432,-6.84],[1.588,-6.73],[1.697,-6.574],[1.736,-6.438]], -6.325, 0.15, 0.05),
          ...fixedTailWheel(-6.793, -0.464, 0.086, 0.05, -0.17, -6.64),
          // Gemi iniş kancası gövdenin altında toplu
          ...(DETAIL ? [tag(rod(v(0, -0.36, -5.15), v(0, -0.27, -5.9), 0.016, 4), 'dark')] : []),
        ],
        props: [{ z: 2.712, y: 0, r: 1.6, blades: 3 }],
        markZ: -4.6,
        markY: -0.02,
        markR: 0.42,
        soot: [[0.62, -0.3, 1.5, 2.6]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [7.72, 0.317, -0.2], kind: 'red' },
          { p: [-7.72, 0.317, -0.2], kind: 'green' },
          { p: [0, 0.02, -7.3], kind: 'white' },
        ],
      };
    }
    case 'b6n': {
      // Nakajima B6N2 Tenzan (Model 12). Kamuya açık üç görünüş çizimi yok: belgelenmiş ölçüler (açıklık 14,894 m, boy 10,865 m,
      // kanat alanı 37,2 m²) ve üstten, önden, arkadan, iki yandan görüntülerin oranları (yandan görünüş perspektif düzeltmesiyle).
      // Kasei 25'in büyük kaportası, altında yağ soğutucusu ağzı, uzun göbekli dört palalı pervane; uzun, sık çerçeveli kapak
      // altında pilot, gözcü ve arka nişancı; ucu tepede yuvarlanan, firar kenarı öne yatık dikey kuyruk (gemi asansörüne sığsın
      // diye). Kanat kökten dihedralli. Ana takım içe toplanır, büyük bacak kapağı tekerin üst yarısını örter.
      const H = new JetHull([[2.88,0.6,0.6,-0.62,-0.01],[2.7,0.67,0.67,-0.69,0],[2.4,0.705,0.69,-0.71,0],[1.95,0.712,0.69,-0.712,0],[1.15,0.71,0.68,-0.71,0],[0.65,0.7,0.645,-0.71,-0.01],[-0.25,0.7,0.62,-0.71,-0.03],[-1.25,0.69,0.61,-0.7,-0.04],[-1.95,0.66,0.61,-0.68,-0.04],[-2.43,0.56,0.6,-0.64,-0.03],[-3.02,0.54,0.52,-0.57,-0.03],[-3.99,0.5,0.49,-0.55,-0.03],[-4.58,0.47,0.47,-0.55,-0.04],[-5.37,0.4,0.43,-0.52,-0.03],[-5.75,0.32,0.4,-0.49,-0.03],[-6.15,0.22,0.38,-0.46,-0.03],[-6.54,0.14,0.32,-0.42,-0.04],[-6.93,0.09,0.24,-0.37,-0.05],[-7.32,0.05,0.12,-0.31,-0.08],[-7.6,0.01,-0.04,-0.16,-0.1]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.6,-0.489,0.666,3.17,0.475],[1.06,-0.44,0.633,3.074,0.459],[2.19,-0.322,0.58,2.827,0.41],[3.31,-0.204,0.528,2.569,0.358],[4.43,-0.087,0.475,2.311,0.31],[5.56,0.032,0.423,2.064,0.265],[6.24,0.104,0.391,1.906,0.236],[6.68,0.15,0.37,1.703,0.204],[6.91,0.174,0.336,1.509,0.177],[7.13,0.197,0.244,1.2,0.138],[7.36,0.221,0.016,0.796,0.09],[7.447,0.23,-0.3,0.25,0.03]] as WingRow[];
      const TR = [[0.3,0.2,-5.927,1.52,0.15],[0.6,0.2,-5.95,1.463,0.14],[1.2,0.2,-6.076,1.246,0.12],[1.69,0.2,-6.156,1.097,0.1],[2.14,0.2,-6.224,0.971,0.085],[2.36,0.2,-6.281,0.846,0.07],[2.59,0.2,-6.373,0.617,0.05],[2.72,0.2,-6.55,0.25,0.02]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const GLASS: JetSec[] = [[-0.05, 0.4, 0.91, 0.6, 0.76], [-0.6, 0.405, 0.915, 0.6, 0.76], [-1.2, 0.405, 0.915, 0.6, 0.76], [-1.75, 0.4, 0.905, 0.6, 0.755], [-2.1, 0.385, 0.86, 0.6, 0.74], [-2.33, 0.33, 0.77, 0.6, 0.7]];
      const FR = [-0.05, -0.65, -1.25, -1.85, -2.33];
      const cab = jetCanopy({
        screen: [[0.36, 0.27, 0.645, 0.6, 0.62], [-0.05, 0.4, 0.91, 0.6, 0.76]],
        glass: GLASS,
        aft: [[-2.3, 0.33, 0.78, 0.6, 0.7], [-2.55, 0.15, 0.66, 0.6, 0.64]],
        frames: FR,
        posts: [[0.27, 0.65, 0.36], [0.4, 0.9, -0.05]],
        pilot: { z: -0.4, len: 1.0, h: 0.36, y: 0.64, w: 0.3 },
        p: 3.2,
        rails: [],
      });
      // Kapak sık çerçeveli (B5N gibi): kalın bölüm dikmeleri, aralarında ince dikmeler, iki sıra pencereyi ayıran yatay kayıt ve tepede
      // boyuna çerçeveler. Cam yalnız pencerelerde görünür.
      const gh = new JetHull(GLASS, 3.2);
      const frameBand = (z: number, half: number): Geo => {
        const q = gh.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.016, q[2] + 0.016, q[3], q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], 3.2, false).geo(10), 'dark');
      };
      const canopyFrames: Geo[] = [
        ...FR.map((z) => frameBand(z, 0.035)),
        ...(DETAIL ? [-0.35, -0.95, -1.55, -2.1].map((z) => frameBand(z, 0.014)) : []),
        ...[0.23, 0.94].flatMap((a) => [1, -1].map((sd) => tag(rod(new THREE.Vector3(...gh.pt(-0.05, a, 0.008, sd)), new THREE.Vector3(...gh.pt(-2.3, a, 0.008, sd)), 0.022, 4), 'dark'))),
      ];
      // Gözcü ve arka nişancı
      canopySink.push({ z: -1.25, len: 1.0, h: 0.34, y: 0.62, w: 0.3, bubble: true, crew: true }, { z: -2.1, len: 0.8, h: 0.32, y: 0.6, w: 0.3, bubble: true, crew: true });
      // Kaportanın altındaki yağ soğutucusu ağzı
      const oil = new JetHull([[2.82, 0.15, -0.6, -0.9, -0.75], [2.4, 0.2, -0.6, -0.98, -0.79], [1.6, 0.2, -0.6, -0.97, -0.78], [1.0, 0.16, -0.62, -0.84, -0.73], [0.7, 0.08, -0.66, -0.72, -0.69]], 2.6);
      const pq = rowAt(WR, 6.6);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.88, 1, 16).translate(0, 0, -0.12), 'dark'),
          tag(new JetHull([[2.88, 0.55, 0.55, -0.57, -0.01], [2.78, 0.54, 0.54, -0.56, -0.01]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve öndeki silindir sırası (Kasei 14 silindirli, iki sıra)
          new THREE.CylinderGeometry(0.27, 0.27, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0, 2.78),
          ...(DETAIL ? crudeCyl(Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.13, 0.13, 0.11).rotateZ(a).translate(Math.cos(a) * 0.42, Math.sin(a) * 0.42, 2.79), 'dark');
          })) : []),
          spinnerRows([[3.25, 0], [3.21, 0.1], [3.13, 0.19], [3.04, 0.25], [2.96, 0.28], [2.9, 0.29]], 0),
          oil.geo(10, [false, true]),
          radFace(oil.disc(2.82, 0.85, 10).translate(0, 0, -0.04), 0.03, 0.06),
          // Kaportanın arkasında yanlarda kısa, kalın egzoz ağızları (üçer)
          ...[1, -1].flatMap((s) => [1.72, 1.56, 1.4].map((z, i) => {
            const p = H.pt(z, -0.12 - i * 0.12, 0.03, s);
            return tag(new THREE.CylinderGeometry(0.045, 0.055, 0.2, sg(6)).rotateX(Math.PI / 2).rotateY(s * 0.25).translate(p[0], p[1], p[2] - 0.08), 'dark');
          })),
          // Kokpit içi (camdan koyu görünür)
          ...([[0.3, -0.9, 0.5], [-0.9, -1.8, 0.5], [-1.8, -2.4, 0.44]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...cab,
          ...canopyFrames,
          // Arka nişancının 7,7 mm tüfeği (geriye yatık) ve karın tünelindeki tüfek
          tag(new THREE.BoxGeometry(0.07, 0.1, 0.4).translate(0, 0.8, -2.55), 'dark'),
          tag(rod(v(0, 0.82, -2.7), v(0, 0.84, -3.4), 0.014, 5), 'dark'),
          tag(rod(v(0, -0.5, -3.25), v(0, -0.8, -3.85), 0.014, 5), 'dark'),
          // Anten direği ön camın önünde, öne yatık; teli dikey kuyruğun tepesine
          tag(rod(v(0, 0.62, 0.5), v(0, 1.4, 0.74), 0.022, 5), 'dark'),
          tag(rod(v(0, 1.4, 0.74), v(0, 2.1, -6.95), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.75, span: [3.35, 6.95] }),
          ...rowFlap(WR, 1.06, 3.3, 0.78),
          // Pitot borusu iskele kanadında, ucun yakınında
          tag(rod(v(6.6, pq[1] - 0.04, pq[2] - 0.05), v(6.6, pq[1] - 0.04, pq[2] + 0.4), 0.014, 5), 'dark'),
          ...planWing(TR, { xh: 0.62, span: [0.3, 2.59], name: 'elevator' }),
          ...hingedFin(H, [[0.38,-5.8],[0.44,-6.05],[0.77,-6.15],[1.36,-6.34],[1.66,-6.44],[1.94,-6.56],[2.06,-6.74],[2.14,-6.9],[2.16,-6.98]], [[-0.14,-7.6],[0.1,-7.57],[0.7,-7.56],[1.29,-7.54],[1.6,-7.46],[1.81,-7.33],[2.0,-7.24],[2.12,-7.16],[2.16,-7.12]], -7.05, 0.16, 0.05),
          ...fixedTailWheel(-6.88, -0.84, 0.13, 0.06, -0.42, -6.62),
          // Gemi iniş kancası gövdenin altında toplu
          ...(DETAIL ? [tag(rod(v(0, -0.44, -5.4), v(0, -0.36, -6.3), 0.016, 4), 'dark')] : []),
        ],
        props: [{ z: 3.0, y: 0, r: 1.7, blades: 4 }],
        markZ: -4.63,
        markY: 0.0,
        markR: 0.4,
        soot: [[0.72, -0.05, 0.6, 1.5]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [7.45, 0.23, -0.35], kind: 'red' },
          { p: [-7.45, 0.23, -0.35], kind: 'green' },
          { p: [0, -0.06, -7.62], kind: 'white' },
        ],
      };
    }
    case 'hs129': {
      // Henschel Hs 129 B-2, üç görünüş çiziminden (Commons "Henschel Hs 129 B.svg"; 271 px/m, boy 9,75 m ve açıklık 14,2 m ile
      // sınandı; y = 0 motor ekseni, z = 0 kanat çeyrek veteri). Oyuncunun gönderdiği başka oyun görüntüleri yalnız ayrıntı ve boya
      // için. Üçgen kesitli dar gövde (altı geniş, üstü sivri), burnun ucu pervane hizasında; kokpit burunda, zırhlı küvetin üstünde
      // küçük pencereli çelik kapak ve kalın ön cam, nişangâh camın önünde dışarıda (içeriye sığmadı). Gövde yanlarında uzun kaplama.
      // Düz hücum kenarlı, firar kenarı uca doğru daralan kanat. Gnome-Rhône 14M motorları küçük kaportalarda, üç palalı pervane;
      // egzoz nasellerin üstünde iki boru. Ana takım geriye toplanır, teker naselin altından yarı görünür; kuyruk tekeri sabit.
      const H = new JetHull([[2.277,0.02,-0.02,-0.06,-0.04],[2.24,0.15,0.04,-0.11,-0.04],[2.148,0.31,0.137,-0.17,-0.03],[1.963,0.435,0.273,-0.214,-0.04],[1.779,0.51,0.384,-0.236,-0.05],[1.594,0.535,0.469,-0.258,-0.05],[1.41,0.535,0.561,-0.266,-0.05],[1.3,0.535,0.64,-0.268,-0.05],[1.1,0.535,0.99,-0.27,-0.05],[-0.07,0.535,0.99,-0.272,-0.05],[-0.13,0.535,0.965,-0.272,-0.05],[-0.435,0.535,0.97,-0.273,-0.05],[-1.17,0.53,0.978,-0.273,-0.06],[-2.28,0.51,0.978,-0.262,-0.07],[-2.65,0.5,0.974,-0.255,-0.07],[-3.39,0.48,0.937,-0.221,-0.06],[-4.125,0.443,0.882,-0.185,-0.05],[-4.86,0.395,0.819,-0.14,-0.03],[-5.6,0.336,0.764,-0.085,0],[-6.34,0.27,0.635,-0.004,0.06],[-6.71,0.22,0.524,0.063,0.12],[-7.08,0.15,0.432,0.151,0.2],[-7.45,0.02,0.33,0.3,0.31]] as JetSec[], 2.4, true, 1.3);
      // Kanat: hücum kenarı düz, ~3,7° dihedral; uç yuvarlak
      const WR = [[0.5,-0.057,0.524,2.81,0.42],[1.2,-0.011,0.524,2.64,0.4],[2.0,0.041,0.524,2.44,0.385],[3.0,0.106,0.524,2.18,0.37],[4.12,0.179,0.524,1.904,0.3],[5.0,0.236,0.524,1.69,0.25],[5.6,0.275,0.524,1.572,0.205],[6.34,0.323,0.524,1.347,0.155],[6.7,0.346,0.524,1.25,0.12],[6.9,0.359,0.5,1.13,0.1],[7.02,0.367,0.44,0.93,0.08],[7.09,0.372,0.33,0.66,0.06],[7.13,0.374,0.15,0.25,0.03]] as WingRow[];
      const TR = [[0.25,0.31,-6.03,1.17,0.12],[1.0,0.31,-6.15,1.045,0.105],[1.6,0.31,-6.26,0.93,0.09],[2.0,0.31,-6.33,0.855,0.08],[2.2,0.31,-6.42,0.75,0.07],[2.32,0.31,-6.52,0.58,0.055],[2.39,0.31,-6.64,0.31,0.04],[2.41,0.31,-6.74,0.06,0.02]] as WingRow[];
      // Nasel: kaporta (çap ~1,1 m, altında yağ soğutucusu çıkıntısı), arkasında kanat sırtına inen kaplama; alt yarısı firar
      // kenarına kadar uzanır, toplanan teker orada
      const NR = [[1.633,0.5,0.475,-0.4,0],[1.54,0.54,0.51,-0.5,0],[1.3,0.55,0.515,-0.62,-0.02],[0.86,0.55,0.515,-0.64,-0.03],[0.62,0.53,0.505,-0.6,-0.03],[0.45,0.46,0.48,-0.58,-0.04],[0.12,0.38,0.5,-0.58,-0.05],[-0.43,0.33,0.44,-0.56,-0.06],[-0.8,0.3,0.34,-0.54,-0.08],[-1.1,0.27,0.2,-0.5,-0.1],[-1.5,0.24,0.1,-0.46,-0.12],[-1.8,0.2,0.05,-0.4,-0.12],[-2.0,0.13,0.03,-0.27,-0.09],[-2.12,0.03,0.01,-0.08,-0.03]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const NX = 1.915;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 6 && i !== 10);
      const pod = new JetHull(NR, 2.3);
      const podAt = (s: number): Geo[] => {
        const x = s * NX;
        return [
          pod.geo(14, [false, true]).translate(x, 0, 0),
          // Kaporta ağzı: içte koyu boru, dipte motor yüzü; 14M'nin ön sıra silindirleri (14 silindir, iki sıra)
          tag(new JetHull([[1.633, 0.47, 0.445, -0.37, 0], [1.53, 0.46, 0.435, -0.36, 0]], 2.3, false).geo(14).translate(x, 0, 0), 'dark'),
          tag(pod.disc(1.633, 1, 14).translate(x, 0, -0.12), 'dark'),
          ...(DETAIL ? Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2 + 0.2;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.09).rotateZ(a).translate(x + Math.cos(a) * 0.3, Math.sin(a) * 0.3, 1.52), 'dark');
          }) : []),
          // Sivri göbek ve arkasındaki göbek silindiri (kaportaya kadar)
          spinnerRows([[2.15, 0], [2.1, 0.11], [2.03, 0.19], [1.96, 0.24], [1.9, 0.26], [1.64, 0.26]], 0, x),
          // Kaportanın arka kenarı (soğutma kapakları)
          ...(DETAIL ? [tag(new JetHull([[0.64, 0.535, 0.51, -0.605, -0.03], [0.6, 0.536, 0.511, -0.606, -0.03]], 2.3, false).geo(14).translate(x, 0, 0), 'dark')] : []),
          // Egzoz: kaportanın arkasında naselin üstünde iki boru, kanadın üstüne uzanır
          ...[1, -1].map((k) => tag(rod(v(x + k * 0.18, 0.48, 0.5), v(x + k * 0.18, 0.48, -0.08), 0.055, 6), 'dark')),
          // Kaportanın altında yağ soğutucusu ağzı
          tag(new JetHull([[1.55, 0.16, -0.45, -0.6, -0.52], [1.45, 0.17, -0.45, -0.63, -0.53]], 2.2, false).geo(8).translate(x, 0, 0), 'dark'),
        ];
      };
      // Kapak: kalın zırhlı ön cam, iki yanda küçük pencere (ortada dikme), üstü ve arkası çelik
      const SIDE: [number, number] = [0.8, 1.22];
      const frames: Geo[] = [
        ...[1.0, 0.57, 0.32].flatMap((z) => [1, -1].map((sd) => tag(rod(v(...H.pt(z, SIDE[0], 0.012, sd)), v(...H.pt(z, SIDE[1], 0.012, sd)), 0.022, 4), 'dark'))),
        ...SIDE.flatMap((a) => [1, -1].map((sd) => tag(rod(v(...H.pt(1.0, a, 0.012, sd)), v(...H.pt(0.32, a, 0.012, sd)), 0.02, 4), 'dark'))),
        // Ön camın çerçevesi
        ...[1.29, 1.12].map((z) => tag(rod(v(...H.pt(z, Math.PI / 2 - 0.78, 0.012)), v(...H.pt(z, Math.PI / 2 + 0.78, 0.012)), 0.022, 4), 'dark')),
      ];
      // Pilot zırhlı küvette, başı küçük pencerelerin hizasında
      canopySink.push({ z: 0.55, len: 0.9, h: 0.32, y: 0.55, w: 0.3, bubble: true });
      // Gövde yanlarında kanadın üstünde uzun kaplama
      const side = new JetHull([[-0.85, 0.01, 0.31, 0.29, 0.3], [-1.15, 0.1, 0.42, 0.18, 0.3], [-1.7, 0.13, 0.44, 0.16, 0.3], [-2.5, 0.12, 0.43, 0.17, 0.3], [-3.05, 0.06, 0.37, 0.23, 0.3], [-3.35, 0.01, 0.31, 0.29, 0.3]], 2.2);
      const sideX = (z: number) => H.ring(H.at(z), 0.53)[0];
      const pq = rowAt(WR, 5.9);
      return {
        solids: [
          H.geo(16, [false, true]),
          // Ön cam ve yan pencereler
          tag(H.patch(1, 1.29, 1.12, Math.PI / 2 - 0.78, Math.PI / 2 + 0.78, 0.006), 'glass'),
          ...[1, -1].map((sd) => tag(H.patch(sd, 1.0, 0.32, SIDE[0], SIDE[1], 0.006), 'glass')),
          ...frames,
          // Revi nişangâhı ön camın önünde, burnun üstünde: gövde, eğik yansıtıcı cam
          tag(new THREE.BoxGeometry(0.09, 0.14, 0.16).translate(0, 0.58, 1.47), 'dark'),
          tag(new THREE.BoxGeometry(0.11, 0.1, 0.008).rotateX(-0.5).translate(0, 0.69, 1.43), 'glass'),
          ...[1, -1].map((sd) => side.geo(10, [false, false]).translate(sd * sideX(-1.9), 0, 0)),
          // Burnun yanlarında namlular: altta MG 151/20, üstte MG 17
          ...[1, -1].map((sd) => tag(rod(v(sd * 0.4, -0.08, 1.8), v(sd * 0.4, -0.08, 2.1), 0.024, 6), 'dark')),
          ...[1, -1].map((sd) => tag(rod(v(sd * 0.26, 0.26, 1.55), v(sd * 0.26, 0.26, 1.8), 0.013, 5), 'dark')),
          // Anten direği kuyruğun önünde arkaya yatık; tel önde gövde sırtına, arkada dikey kuyruğun tepesine
          mastRod(0.82, -4.98, 1.73, -5.07, 0.018),
          tag(rod(v(0, 1.73, -5.07), v(0, 2.12, -6.35), 0.004, 3), 'dark'),
          tag(rod(v(0, 1.73, -5.07), v(0, 0.97, -2.6), 0.004, 3), 'dark'),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.76, span: [3.55, 6.9] }),
          ...rowFlap(WR, 0.6, 3.1, 0.78),
          // Pitot borusu iskele kanadının hücum kenarında, uzun
          tag(rod(v(5.9, pq[1], pq[2] - 0.05), v(5.9, pq[1], pq[2] + 0.95), 0.012, 5), 'dark'),
          ...planWing(TR, { xh: 0.64, span: [0.25, 2.35], name: 'elevator' }),
          ...hingedFin(H, [[0.756,-5.66],[1.077,-5.82],[1.742,-6.155],[2.137,-6.347],[2.155,-6.43],[2.185,-6.6]], [[0.328,-7.45],[0.45,-7.26],[0.546,-7.2],[0.893,-7.19],[1.41,-7.18],[1.768,-7.1],[2.018,-6.97],[2.166,-6.78],[2.185,-6.67]], -6.646, 0.14, 0.05),
          ...fixedTailWheel(-6.57, -0.384, 0.19, 0.08, 0.02, -6.33),
        ],
        props: [{ z: 1.78, x: NX, y: 0, r: 1.3, blades: 3 }, { z: 1.78, x: -NX, y: 0, r: 1.3, blades: 3 }],
        markZ: -3.94,
        markY: 0.3,
        markR: 0.34,
        soot: [[2.095, 0.5, -0.08, 1.3], [1.735, 0.5, -0.08, 1.3]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [7.12, 0.374, 0.0], kind: 'red' },
          { p: [-7.12, 0.374, 0.0], kind: 'green' },
          { p: [0, 0.33, -7.47], kind: 'white' },
        ],
      };
    }
    case 'hs123': {
      // Henschel Hs 123 A-1, dört görünüş çiziminden (Commons; ~56 piksel/m, açıklık 10,5 m ve boy 8,33 m ile sınandı; y = 0 pervane
      // ekseni, z = 0 iki kanadın ortak basınç merkezi). Oyuncunun gönderdiği başka oyun görüntüleri yalnız ayrıntı için. Yarım çift
      // kanatlı (alt kanat üsttekinin ~3/4'ü): üst kanat gövdenin üstünde kabin dikmelerinde, uçları yuvarlak, dış yarısında kanatçık;
      // kısa alt kanat gövdenin altından, iki kanat arasında dışa yatık I dikme. BMW 132 yıldız motoru uzun kaportada, kaportanın önünde
      // 18 supap kapağı kabarcığı; iki palalı pervane. Açık kokpit: üç parçalı küçük ön cam, arkasında baş dayanağı kamburu. Sabit takım
      // uzun, öne sivrilen tulumlarda (tekerin altı açıkta), bacak kaportası aşağı genişler; yatay kuyruk altından dikmeli.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Kaporta ayrı yüzey (yuvarlak, p = 2): arka kenarında gövdeye ~7 cm basamak
      const CW = new JetHull([[1.6,0.56,0.56,-0.56,0],[1.575,0.615,0.615,-0.615,0],[1.52,0.645,0.645,-0.645,0],[1.4,0.655,0.655,-0.655,0],[1.0,0.657,0.657,-0.657,0],[0.8,0.652,0.652,-0.652,0],[0.69,0.645,0.645,-0.645,0]] as JetSec[], 2, true);
      const H = new JetHull([[0.75,0.6,0.53,-0.55,-0.03],[0.6,0.62,0.537,-0.556,-0.03],[0.46,0.615,0.57,-0.57,-0.02],[0.32,0.605,0.6,-0.607,-0.02],[0.0,0.592,0.68,-0.64,0],[-0.54,0.58,0.75,-0.68,0.01],[-1.0,0.567,0.77,-0.665,0.03],[-1.4,0.55,0.76,-0.66,0.03],[-1.68,0.525,0.7,-0.65,0.03],[-2.25,0.487,0.7,-0.6,0.05],[-3.25,0.375,0.7,-0.5,0.09],[-4.54,0.25,0.61,-0.357,0.12],[-5.0,0.19,0.5,-0.28,0.11],[-5.73,0.06,0.38,-0.18,0.1],[-5.86,0.015,0.32,-0.13,0.1]] as JetSec[], 2.3, true, 2.1);
      // Üst kanat: hücum kenarı düz, ~1,7° dihedral (yan ve ön görünüşün ortası), uçları yuvarlak (çizimin üst görünüşünden)
      const WR = [[0,1.19,0.55,1.62,0.19],[3.6,1.299,0.55,1.62,0.155],[4.11,1.315,0.54,1.56,0.148],[4.46,1.326,0.5,1.45,0.14],[4.64,1.331,0.45,1.35,0.135],[4.82,1.337,0.39,1.19,0.125],[5.0,1.342,0.29,0.97,0.11],[5.18,1.347,0.09,0.59,0.08],[5.27,1.35,-0.12,0.18,0.04]] as WingRow[];
      // Alt kanat: dar, kumanda yüzeysiz, ~1° dihedral; kökü gövdenin alt yarısından geçer
      const WR2 = [[0,-0.535,0.0,1.05,0.16],[0.6,-0.526,-0.01,1.0,0.155],[1.5,-0.513,-0.01,0.96,0.145],[2.6,-0.496,-0.01,0.95,0.13],[3.4,-0.484,-0.02,0.93,0.12],[3.65,-0.48,-0.04,0.88,0.11],[3.82,-0.478,-0.09,0.76,0.09],[3.93,-0.476,-0.17,0.57,0.07],[3.98,-0.475,-0.3,0.3,0.04]] as WingRow[];
      const TR = [[0.25,0.45,-4.65,1.41,0.1],[0.8,0.45,-4.77,1.34,0.095],[1.2,0.45,-4.9,1.21,0.088],[1.6,0.45,-5.04,1.04,0.08],[1.85,0.45,-5.18,0.79,0.07],[1.95,0.45,-5.34,0.46,0.05],[1.98,0.45,-5.48,0.15,0.03]] as WingRow[];
      const up = v(0, 1, 0);
      const UWL = DETAIL ? WR : WR.filter((_, i) => i !== 4 && i !== 6);
      const LWL = (DETAIL ? chaikinN(WR2.filter((_, i) => i !== 1), 1) : WR2.filter((_, i) => i !== 1 && i !== 5)) as WingRow[];
      // Düz levha (ön cam): dört köşe, kalınlık t
      const pane = (pts: THREE.Vector3[], t: number): Geo => {
        const n = pts[1].clone().sub(pts[0]).cross(pts[2].clone().sub(pts[0])).normalize().multiplyScalar(t / 2);
        const a = pts.map((p) => p.clone().add(n));
        const b = pts.map((p) => p.clone().sub(n));
        const pos: number[] = [];
        const quad = (p: THREE.Vector3, q: THREE.Vector3, r: THREE.Vector3, s: THREE.Vector3) => {
          for (const w of [p, q, r, p, r, s]) pos.push(w.x, w.y, w.z);
        };
        quad(a[0], a[1], a[2], a[3]);
        quad(b[3], b[2], b[1], b[0]);
        for (let i = 0; i < 4; i++) {
          const j = (i + 1) % 4;
          quad(a[j], a[i], b[i], b[j]);
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.computeVertexNormals();
        return g;
      };
      // Ön cam: düz ön levha ve iki yan levha; kenarlarında koyu çerçeve
      const WS = { fb: v(0.19, 0.745, -1.38), ft: v(0.15, 0.93, -1.58), rt: v(0.18, 0.93, -1.72), rb: v(0.245, 0.71, -1.74) };
      const mir = (p: THREE.Vector3) => p.clone().setX(-p.x);
      const screen: Geo[] = [
        tag(pane([mir(WS.fb), WS.fb, WS.ft, mir(WS.ft)], 0.008), 'glass'),
        ...[1, -1].map((s) => {
          const q = (p: THREE.Vector3) => (s > 0 ? p.clone() : mir(p));
          return tag(pane([q(WS.fb), q(WS.rb), q(WS.rt), q(WS.ft)], 0.008), 'glass');
        }),
        ...[1, -1].flatMap((s) => {
          const q = (p: THREE.Vector3) => (s > 0 ? p.clone() : mir(p));
          return [[WS.fb, WS.ft], [WS.ft, WS.rt], [WS.rt, WS.rb]].map(([a, b]) => tag(rod(q(a), q(b), 0.013, 3), 'dark'));
        }),
        tag(rod(mir(WS.ft), WS.ft, 0.013, 3), 'dark'),
        tag(rod(mir(WS.fb), WS.fb, 0.016, 3), 'dark'),
      ];
      // Kokpit ağzı (koyu iç) ve deri kaplı kenar
      const CK = [Math.PI / 2 - 0.62, Math.PI / 2 + 0.62];
      const rim: Geo[] = [
        ...CK.map((a) => tag(rod(v(...H.pt(-1.62, a, 0.01)), v(...H.pt(-2.3, a, 0.01)), 0.022, 4), 'dark')),
        ...[-1.62, -2.3].map((z) => tag(rod(v(...H.pt(z, CK[0], 0.01)), v(...H.pt(z, CK[1], 0.01)), 0.022, 4), 'dark')),
      ];
      canopySink.push({ z: -1.95, len: 0.8, h: 0.36, y: 0.72, w: 0.24, bubble: true });
      // Baş dayanağı kamburu: önü dik, arkası gövde sırtına iner
      const hump = new JetHull([[-2.33,0.17,0.93,0.6,0.66],[-2.4,0.19,0.96,0.6,0.68],[-2.54,0.2,0.96,0.6,0.68],[-2.82,0.19,0.89,0.6,0.66],[-2.96,0.17,0.84,0.6,0.65],[-3.1,0.13,0.77,0.6,0.64],[-3.25,0.06,0.71,0.6,0.64]] as JetSec[], 2.2, true);
      // Kaportanın önündeki 18 kabarcık (dokuz silindirin supap kapakları): çizimdeki gibi eşit aralıklı, önü dolgun damla
      const drop = new THREE.SphereGeometry(1, DETAIL ? 10 : 5, DETAIL ? 6 : 3);
      const dp = drop.getAttribute('position');
      for (let k = 0; k < dp.count; k++) {
        const zz = dp.getZ(k);
        const f = zz > 0 ? 1 : 1 + 0.35 * zz;
        dp.setXYZ(k, dp.getX(k) * f, dp.getY(k) * f, zz);
      }
      drop.computeVertexNormals();
      const blisters: Geo[] = Array.from({ length: 18 }, (_, i) => drop.clone().scale(0.062, 0.07, 0.17).translate(0, 0.64, 1.2).rotateZ(((i + 0.5) / 18) * Math.PI * 2));
      // Teker tulumu (yan görünüşten; tekerin alt yarısı açıkta), aşağı genişleyen bacak kaportası, arkada ince destek
      const GX = 1.12;
      const spat = new JetHull([[0.79,0.02,-1.44,-1.5,-1.47],[0.75,0.09,-1.34,-1.61,-1.47],[0.68,0.13,-1.27,-1.66,-1.46],[0.54,0.155,-1.18,-1.67,-1.43],[0.39,0.165,-1.07,-1.66,-1.38],[0.2,0.165,-1.06,-1.65,-1.36],[0.0,0.155,-1.11,-1.64,-1.37],[-0.18,0.13,-1.2,-1.59,-1.39],[-0.32,0.09,-1.29,-1.54,-1.41],[-0.46,0.03,-1.39,-1.48,-1.43],[-0.5,0.01,-1.42,-1.45,-1.435]].filter((_, i) => DETAIL || i % 2 === 0) as JetSec[], 2.3, false);
      const gear = (s: number): Geo[] => [
        spat.geo(10, [true, true]).translate(s * GX, 0, 0),
        airfoilPart([
          { le: v(s * GX, -0.5, 0.17), c: 0.43, t: 0.09 },
          { le: v(s * GX, -0.86, 0.24), c: 0.48, t: 0.095 },
          { le: v(s * GX, -1.15, 0.45), c: 0.77, t: 0.1 },
        ], v(1, 0, 0), 0, 1),
        rod(v(s * GX, -0.56, -0.5), v(s * GX, -1.02, -0.27), 0.022, 5),
        ...wheelParts(0.31, 0.15, s * GX, -1.69, 0.34).map((g) => tag(g, 'dark')),
      ];
      // I dikme: alt kanattan (x 2,53) üst kanada (x 3,5) dışa yatık, geniş veterli
      const istrut = (s: number): Geo => {
        const n = v(0.873 * s, -0.488, 0);
        return airfoilPart([
          { le: v(s * 2.53, -0.47, -0.06), c: 0.48, t: 0.07 },
          { le: v(s * 3.015, 0.4, 0.15), c: 0.6, t: 0.07 },
          { le: v(s * 3.5, 1.265, 0.36), c: 0.72, t: 0.07 },
        ], n, 0, 1);
      };
      const pq = rowAt(WR, 4.3);
      return {
        solids: [
          H.geo(14, [false, true]),
          CW.geo(14, [false, true]),
          // Kaporta ağzı: içte koyu boru, dipte motor yüzü, dokuz silindir ve dişli kutusu
          tag(new JetHull([[1.6, 0.53, 0.53, -0.53, 0], [1.48, 0.52, 0.52, -0.52, 0]], 2, false).geo(14), 'dark'),
          tag(CW.disc(1.4, 1, 14).translate(0, 0, 0.04), 'dark'),
          new THREE.CylinderGeometry(0.22, 0.24, 0.12, sg(12)).rotateX(Math.PI / 2).translate(0, 0, 1.5),
          ...Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2 + Math.PI / 2;
            return tag(new THREE.CylinderGeometry(0.075, 0.085, 0.2, DETAIL ? 10 : 6).rotateZ(a - Math.PI / 2).translate(Math.cos(a) * 0.36, Math.sin(a) * 0.36, 1.49), 'dark');
          }),
          tag(new THREE.CylinderGeometry(0.15, 0.17, 0.16, sg(10)).rotateX(Math.PI / 2).translate(0, 0, 1.6), 'dark'),
          spinnerRows([[1.9, 0], [1.86, 0.05], [1.79, 0.09], [1.7, 0.11], [1.64, 0.12]], 0),
          ...blisters,
          // Kaportanın arkasında alt yanlarda egzoz ağzı
          ...[1, -1].map((s) => tag(rod(v(...CW.pt(0.72, -0.45, -0.02, s)), v(...H.pt(0.42, -0.45, 0.03, s)), 0.042, 6), 'dark')),
          // Gövdenin önünde iki MG 17 oluğu ve namlular
          ...[1, -1].flatMap((s) => [
            tag(H.patch(s, 0.69, 0.36, Math.PI / 2 - 0.47, Math.PI / 2 - 0.29, 0.004), 'dark'),
            tag(rod(v(...H.pt(0.4, Math.PI / 2 - 0.38, -0.01, s)), v(...H.pt(0.68, Math.PI / 2 - 0.38, -0.004, s)), 0.014, 5), 'dark'),
          ]),
          // Gövde yanlarında soğutma yarıkları
          ...(DETAIL ? [1, -1].flatMap((s) => [0.27, 0.33, 0.39, 0.45].flatMap((z) => [0.25, -0.3].map((a) => {
            const p = H.pt(z, a, 0.002, s);
            return tag(new THREE.BoxGeometry(0.012, 0.13, 0.022).rotateZ(-s * 0.08).translate(p[0], p[1], p[2]), 'dark');
          }))) : []),
          ...screen,
          // Revi nişangâhı ön camın arkasında
          tag(new THREE.BoxGeometry(0.07, 0.1, 0.16).translate(0, 0.8, -1.5), 'dark'),
          tag(H.patch(1, -1.6, -2.32, CK[0], CK[1], 0.006), 'dark'),
          ...rim,
          hump.geo(8, [true, false]),
          // Basamak: gövdenin altında kokpit hizasında
          tag(rod(v(0.15, -0.6, -1.62), v(0.15, -0.86, -1.6), 0.014, 4), 'dark'),
          tag(new THREE.BoxGeometry(0.12, 0.02, 0.06).translate(0.15, -0.86, -1.6), 'dark'),
          // Anten direği üst kanadın ortasında, teli dikey kuyruğun tepesine
          mastRod(1.29, 0.15, 1.78, 0.06, 0.016),
          tag(rod(v(0, 1.78, 0.06), v(0, 1.76, -5.62), 0.004, 3), 'dark'),
          // Kabin dikmeleri (N): her yanda öne ve arkaya, gövde sırtından üst kanadın altına dışa yatık
          ...[1, -1].flatMap((s) => [
            rod(v(s * 0.3, 0.46, 0.45), v(s * 0.68, 1.15, 0.3), 0.03, 6),
            rod(v(s * 0.3, 0.6, -0.55), v(s * 0.68, 1.15, -0.3), 0.03, 6),
            rod(v(s * 0.3, 0.48, 0.42), v(s * 0.68, 1.15, -0.28), 0.022, 5),
          ]),
          ...planWing(UWL, { xh: 0.74, span: [2.4, 5.0] }),
          ...[1, -1].map((s) => airfoilPart(LWL.map((r) => rowSec(r, s)), up, 0, 1)),
          // Alt kanadın iç firar kenarında ayrık iniş flapı (de.wikipedia "Spreiz-Landeklappen"; çizimin alt görünüşünde taralı
          // şerit: gövde yanından 2,1 m'ye, veterin son dörtte biri); üst kanatta flap yok
          ...rowFlap(WR2, 0.6, 2.1, 0.75),
          istrut(1),
          istrut(-1),
          ...gear(1),
          ...gear(-1),
          ...planWing(TR, { xh: 0.62, span: [0.25, 1.85], name: 'elevator' }),
          // Yatay kuyruğun altında dikmeler (gövde altından)
          ...[1, -1].map((s) => rod(v(s * 0.06, -0.14, -5.28), v(s * 0.8, 0.41, -5.45), 0.018, 5)),
          ...hingedFin(H, [[0.5,-4.72],[0.857,-4.82],[1.07,-4.96],[1.3,-5.11],[1.5,-5.25],[1.64,-5.39],[1.73,-5.54],[1.78,-5.68]], [[-0.17,-5.88],[-0.05,-6.1],[0.2,-6.38],[0.5,-6.45],[0.9,-6.43],[1.3,-6.33],[1.6,-6.13],[1.75,-5.93],[1.79,-5.8]], -5.73, 0.12, 0.05),
          ...fixedTailWheel(-5.36, -0.47, 0.12, 0.07, -0.22, -5.2),
          // Pitot borusu sol üst kanadın altında
          tag(rod(v(4.3, pq[1] - 0.09, pq[2] - 0.1), v(4.3, pq[1] - 0.09, pq[2] + 0.35), 0.012, 5), 'dark'),
        ],
        props: [{ z: 1.74, y: 0, r: 1.52, blades: 2 }],
        markZ: -3.55,
        markY: 0.12,
        markR: 0.3,
        soot: [[0.55, -0.35, 0.62, 2.0]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.27, 1.35, -0.2], kind: 'red' },
          { p: [-5.27, 1.35, -0.2], kind: 'green' },
          { p: [0, 0.6, -6.46], kind: 'white' },
        ],
      };
    }
    case 'ki51': {
      // Mitsubishi Ki-51 (Tip 99 saldırı uçağı), üç görünüş çiziminden (yan 151,6 piksel/m; plan açıklıkta 157,3, boyda 149,3 piksel/m:
      // çizimin üst görünüşü boyuna basık). Ha-26-II yıldız motoru kısa kaportada, kaportanın ortasında soğutma kapakları, üstünde karbüratör
      // ağzı, altında yağ soğutucu; göbekli üç palalı pervane. Uzun, sık çerçeveli kapak altında pilot ve arkaya bakan nişancı; kapağın arkası
      // eğik ve açık (nişancının tüfeği oradan ateş eder). Orta bölümü düz, dış kanatları dihedralli kanat; sabit takım uzun tulumlarda.
      const H = new JetHull([[2.243,0.471,0.465,-0.478,0],[2.15,0.544,0.59,-0.564,0],[2.058,0.58,0.617,-0.604,0],[1.6,0.585,0.622,-0.598,0],[1.52,0.587,0.624,-0.6,0],[1.505,0.6,0.636,-0.608,0],[1.245,0.605,0.642,-0.612,0],[1.225,0.588,0.628,-0.6,0],[0.871,0.62,0.67,-0.623,0.004],[0.673,0.642,0.655,-0.633,-0.009],[0.409,0.651,0.6,-0.637,-0.04],[-0.251,0.65,0.61,-0.63,-0.03],[-0.91,0.65,0.617,-0.623,-0.023],[-1.524,0.649,0.64,-0.605,-0.002],[-1.966,0.635,0.633,-0.594,0],[-2.23,0.625,0.66,-0.587,0.017],[-2.559,0.612,0.726,-0.571,0.058],[-3.219,0.562,0.686,-0.524,0.061],[-3.879,0.502,0.63,-0.472,0.059],[-4.538,0.423,0.547,-0.392,0.058],[-5.198,0.321,0.445,-0.3,0.053],[-5.858,0.198,0.307,-0.178,0.044],[-6.253,0.104,0.198,-0.096,0.031],[-6.451,0.051,0.135,-0.043,0.026],[-6.603,0.006,0.036,0.003,-0.001]] as JetSec[], 2.3, true, 2.1);
      // İlk iki satır kanat-gövde kaplaması (yan görünüşte kökün üstü pervane ekseninin 0,2 m üstüne çıkar, arkası gövdeye uzanır)
      const WR = [[0.62,-0.16,0.623,3.021,0.55],[0.75,-0.27,0.62,2.649,0.34],[1.364,-0.3,0.616,2.378,0.231],[1.679,-0.285,0.589,2.324,0.22],[1.992,-0.255,0.569,2.24,0.208],[2.304,-0.226,0.546,2.157,0.197],[2.617,-0.196,0.522,2.076,0.186],[3.242,-0.136,0.476,1.906,0.163],[3.868,-0.077,0.425,1.738,0.141],[4.493,-0.018,0.375,1.567,0.118],[5.118,0.042,0.328,1.4,0.096],[5.431,0.072,0.305,1.316,0.084],[5.587,0.086,0.291,1.269,0.079],[5.744,0.101,0.255,1.125,0.073],[5.869,0.113,0.181,0.918,0.069],[5.956,0.121,0.08,0.643,0.06],[6.012,0.127,-0.04,0.382,0.045],[6.044,0.13,-0.121,0.121,0.03]] as WingRow[];
      const TR = [[0.442,0.04,-4.802,1.494,0.15],[0.823,0.04,-4.913,1.323,0.129],[1.078,0.04,-4.987,1.206,0.115],[1.332,0.04,-5.064,1.085,0.101],[1.586,0.04,-5.137,0.965,0.087],[1.713,0.04,-5.174,0.908,0.08],[1.84,0.04,-5.211,0.844,0.073],[1.968,0.04,-5.298,0.683,0.06],[2.018,0.04,-5.399,0.502,0.04],[2.044,0.04,-5.512,0.301,0.02]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const GX = 1.389;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 3 && i !== 11 && i !== 14);
      // Teker tulumu (yan görünüşten; tekerleğin alt yarısı açıkta) ve bacak kaportası
      const spat = (s: number): Geo[] => [
        new JetHull([[0.891,0.03,-1.39,-1.43,-1.41],[0.838,0.08,-1.263,-1.613,-1.438],[0.719,0.12,-1.111,-1.679,-1.395],[0.567,0.14,-1.026,-1.692,-1.359],[0.409,0.14,-0.953,-1.705,-1.329],[0.211,0.14,-0.953,-1.718,-1.335],[0.02,0.14,-0.94,-1.732,-1.336],[-0.125,0.135,-1.125,-1.718,-1.421],[-0.303,0.12,-1.184,-1.685,-1.434],[-0.449,0.09,-1.283,-1.619,-1.451],[-0.554,0.025,-1.408,-1.514,-1.461]].filter((_, i) => DETAIL || i % 2 === 0) as JetSec[], 2.3, false).geo(10).translate(s * GX, 0, 0),
        new JetHull([[0.42,0.012,-0.3,-1.0,-0.65],[0.37,0.05,-0.3,-1.0,-0.65],[0.2,0.058,-0.3,-1.0,-0.65],[0.03,0.012,-0.3,-1.0,-0.65]] as JetSec[], 2.2, false).geo(8).translate(s * GX, 0, 0),
        ...wheelParts(0.4, 0.17, s * GX, -1.596, 0.409).map((g) => tag(g, 'dark')),
      ];
      // Kapak: çerçeveli uzun cam; arkası eğik (çizimde tepe kenarı arkaya taşar, altı açık)
      const GLASS: JetSec[] = [[0.475, 0.37, 1.026, 0.58, 0.66], [0, 0.375, 1.03, 0.58, 0.66], [-0.8, 0.375, 1.033, 0.58, 0.66], [-1.5, 0.372, 1.036, 0.58, 0.66], [-1.79, 0.35, 1.04, 0.85, 0.92], [-2.0, 0.32, 1.045, 1.0, 1.02], [-2.05, 0.2, 1.046, 1.035, 1.04]];
      const DIKME = [0.429, 0.112, -0.211, -0.547, -0.877, -1.194, -1.511];
      const cab = jetCanopy({
        screen: [[0.83, 0.26, 0.7, 0.6, 0.66], [0.475, 0.37, 1.026, 0.58, 0.66]],
        glass: GLASS,
        aft: [[-2.04, 0.02, 0.66, 0.6, 0.63], [-2.1, 0.01, 0.65, 0.6, 0.62]],
        frames: [],
        posts: [[0.25, 0.68, 0.83], [0.37, 1.0, 0.475]],
        pilot: { z: 0.05, len: 1.0, h: 0.36, y: 0.62, w: 0.3 },
        p: 2.6,
        rails: [],
      });
      // Kapak çizimdeki gibi sık çerçeveli: yedi dikme (kalın), yanlarda yarı yükseklikte boyuna kayıt, tepede iki boyuna çerçeve
      const gh = new JetHull(GLASS, 2.6);
      const frameBand = (z: number, half: number): Geo => {
        const q = gh.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.016, q[2] + 0.016, q[3], q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], 2.6, false).geo(10), 'dark');
      };
      const canopyFrames: Geo[] = [
        ...DIKME.map((z) => frameBand(z, 0.03)),
        ...[0.47, 1.11].flatMap((a) => [1, -1].map((sd) => tag(rod(new THREE.Vector3(...gh.pt(0.475, a, 0.008, sd)), new THREE.Vector3(...gh.pt(a > 1 ? -2.0 : -1.511, a, 0.008, sd)), a > 1 ? 0.02 : 0.024, 4), 'dark'))),
      ];
      // Arkaya bakan nişancı
      canopySink.push({ z: -1.15, len: 0.9, h: 0.34, y: 0.62, w: 0.3, bubble: true, crew: true });
      const scoop = new JetHull([[1.61,0.09,-0.55,-0.64,-0.6],[1.56,0.118,-0.55,-0.71,-0.63],[1.3,0.118,-0.55,-0.71,-0.63],[1.25,0.08,-0.55,-0.62,-0.58]] as JetSec[], 3, true);
      const intake = new JetHull([[1.5,0.09,0.7,0.6,0.62],[1.46,0.12,0.755,0.6,0.64],[1.25,0.12,0.75,0.6,0.64],[1.2,0.08,0.68,0.6,0.62]] as JetSec[], 3, true);
      const pq = rowAt(WR, 5.2);
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.243, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.243, 0.42, 0.415, -0.428, 0], [2.143, 0.41, 0.405, -0.418, 0]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve iki sıra silindir
          new THREE.CylinderGeometry(0.21, 0.21, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0, 2.15),
          ...(DETAIL ? crudeCyl(Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * 0.32, Math.sin(a) * 0.32, 2.16), 'dark');
          })) : []),
          spinnerRows([[2.606, 0], [2.553, 0.079], [2.454, 0.139], [2.322, 0.168], [2.25, 0.172]], 0),
          // Kaportanın üstünde karbüratör ağzı, altında yağ soğutucu
          intake.geo(8, [false, true]),
          tag(intake.disc(1.5, 1, 8).translate(0, 0, -0.02), 'dark'),
          underPaint(scoop.geo(8, [false, true])),
          radFace(scoop.disc(1.61, 1, 8).translate(0, 0, -0.03), 0.04, 0.06),
          // Soğutma kapaklarının arkasında alt yanlarda egzoz ağızları
          ...[1, -1].map((s) => {
            const p = H.pt(1.12, -0.75, 0.02, s);
            return tag(new THREE.CylinderGeometry(0.045, 0.055, 0.28, sg(6)).rotateX(Math.PI / 2).translate(p[0], p[1], p[2] - 0.1), 'dark');
          }),
          // Kokpit içi (camdan koyu görünür)
          ...([[0.45, -0.6, 0.5], [-0.6, -1.6, 0.5], [-1.6, -2.0, 0.42]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...cab,
          ...canopyFrames,
          // Nişancının 7,7 mm tüfeği: kapağın açık arkasından arkaya yukarı
          tag(rod(v(0, 0.78, -1.55), v(0, 0.92, -2.15), 0.016, 5), 'dark'),
          // Anten direği ön camın tepesinde, teli dikey kuyruğun tepesine
          mastRod(1.03, 0.46, 1.613, 0.475, 0.018),
          tag(rod(v(0, 1.613, 0.475), v(0, 1.95, -5.85), 0.004, 3), 'dark'),
          ...planWing(WL, { xh: 0.79, span: [2.461, 5.587] }),
          ...rowFlap(WR, 0.68, 1.5, 0.83),
          ...[1, -1].flatMap((s) => spat(s)),
          // Pitot borusu iskele kanadının hücum kenarından ileri
          tag(rod(v(5.2, pq[1] - 0.03, pq[2] - 0.05), v(5.2, pq[1] - 0.03, pq[2] + 0.4), 0.015, 5), 'dark'),
          ...planWing(TR, { xh: 0.55, span: [0.442, 1.968], name: 'elevator' }),
          ...hingedFin(H, [[0.511,-4.802],[0.564,-4.868],[0.663,-4.934],[0.927,-5.066],[1.177,-5.198],[1.422,-5.33],[1.666,-5.462],[1.784,-5.528],[1.896,-5.594],[1.949,-5.69],[1.966,-5.75]], [[0.366,-6.537],[0.696,-6.484],[1.026,-6.418],[1.422,-6.352],[1.685,-6.319],[1.817,-6.286],[1.916,-6.22],[1.962,-6.121],[1.969,-5.989]], -5.772, 0.14, 0.04),
          // Dümenin altında gövde ucuna inen sabit parça
          tailSliver([[-5.79, 0.31], [-6.53, 0.33], [-6.57, 0.06], [-6.3, 0.18]], 0.05),
          ...fixedTailWheel(-6.042, -0.505, 0.099, 0.06, -0.15, -5.89),
        ],
        props: [{ z: 2.388, y: 0, r: 1.45, blades: 3 }],
        markZ: -3.6,
        markY: 0.06,
        markR: 0.36,
        soot: [[0.62, -0.38, 1.05, 2.2]],
        ownMast: true,
        ownPitot: true,
        lights: [
          { p: [6.04, 0.13, -0.15], kind: 'red' },
          { p: [-6.04, 0.13, -0.15], kind: 'green' },
          { p: [0, 0.05, -6.6], kind: 'white' },
        ],
      };
    }
    case 'ki21': {
      // Mitsubishi Ki-21-Ic (Tip 97 ağır bombardıman uçağı), ordunun fabrika genel görünüş çiziminden (84,8 piksel/m; açıklık 22,5 m,
      // boy 15,97 m, motor arası 5,3 m) ve fotoğraflardan. Derin, dar gövdenin önünde kafes çerçeveli yarım küre cam burun; üstte sık
      // çerçeveli kokpit, arkasında telsiz yön bulma halkası ve uzun sırt serası; yanlarda nişancı pencereleri, karında tüfek kapağı,
      // kuyruk ucunda uzaktan kumandalı tüfek. Orta kanat: kalın, düz orta bölüm ve dihedralli dış kanatlar, kökte büyük kaplama.
      // Ha-5 Kai motorları kanadın altına asılı geniş nasellerde, üç palalı pervane; ana takım nasellere öne toplanır, kuyruk tekeri sabit.
      const H = new JetHull([[4.292,0.612,0.637,-0.489,0.074],[3.785,0.707,0.79,-0.625,0.083],[3.196,0.772,0.908,-0.702,0.103],[2.606,0.788,0.991,-0.761,0.12],[2.134,0.788,1.099,-0.789,0.16],[1.309,0.784,1.114,-0.817,0.2],[0.425,0.784,1.12,-0.848,0.21],[0.071,0.783,1.38,-0.856,0.215],[-0.696,0.775,1.388,-0.86,0.217],[-1.639,0.767,1.378,-0.857,0.213],[-2.818,0.758,1.354,-0.82,0.22],[-3.998,0.752,1.323,-0.748,0.241],[-5.177,0.739,1.288,-0.643,0.275],[-6.356,0.691,1.228,-0.489,0.322],[-7.535,0.604,1.123,-0.297,0.366],[-8.715,0.446,0.968,-0.072,0.401],[-9.658,0.291,0.77,0.126,0.48],[-10.366,0.285,0.702,0.159,0.513],[-10.696,0.244,0.646,0.167,0.52],[-10.861,0.178,0.531,0.271,0.625]] as JetSec[], 2.3, true, 2.1);
      // İlk iki satır kanat kökü kaplaması: firar kenarı gövde boyunca arkaya uzar, üstü gövde yanında ~1 m'ye çıkar
      const WR = [[0.62,0.26,1.412,5.459,1.23],[0.8,0.2,1.412,5.2,1.02],[1,0.197,1.373,4.845,0.972],[1.39,0.204,1.324,4.566,0.96],[1.85,0.236,1.251,4.403,0.89],[2.65,0.292,1.149,4.143,0.73],[3.45,0.34,1.048,3.885,0.55],[4.49,0.466,0.9,3.53,0.484],[5.72,0.628,0.729,3.109,0.415],[7.33,0.84,0.515,2.561,0.324],[8.74,1.026,0.338,2.1,0.244],[10,1.192,0.174,1.679,0.173],[10.55,1.264,0.099,1.482,0.142],[10.87,1.307,0.029,1.286,0.124],[11.05,1.352,-0.088,1.008,0.064],[11.18,1.384,-0.325,0.491,0.03],[11.25,1.402,-0.453,0.212,0.03]] as WingRow[];
      // Yatay kuyruk: çizimde 7,0 m açıklık, ölçü çizgisinde 7,6 m (Ic'nin büyütülmüş kuyruğu); açıklık 7,6 m'ye ölçeklendi
      const TR = [[0.674,0.395,-7.912,2.382,0.27],[1.292,0.395,-8.176,2.082,0.242],[1.909,0.395,-8.394,1.829,0.214],[2.526,0.395,-8.612,1.588,0.186],[3.144,0.395,-8.847,1.318,0.159],[3.453,0.395,-8.976,1.053,0.145],[3.607,0.395,-9.118,0.747,0.08],[3.736,0.395,-9.282,0.341,0.03]] as WingRow[];
      const NOSE: JetSec[] = [[5.106,0.03,0.077,0.077,0.077],[5.047,0.181,0.177,-0.024,0.077],[4.929,0.332,0.307,-0.153,0.077],[4.752,0.439,0.46,-0.289,0.085],[4.54,0.524,0.548,-0.395,0.077],[4.292,0.612,0.637,-0.489,0.074]];
      const NR = [[2.842,0.58,0.601,-0.566,0],[2.606,0.66,0.649,-0.613,0],[2.241,0.76,0.755,-0.708,0],[1.851,0.83,0.825,-0.802,0],[1.427,0.85,0.849,-0.825,0],[0.495,0.8,0.849,-0.837,-0.047],[-0.295,0.76,0.802,-0.755,-0.083],[-0.896,0.68,0.696,-0.613,-0.094],[-1.498,0.5,0.578,-0.46,-0.094],[-1.899,0.3,0.354,-0.295,-0.047],[-2.17,0.03,-0.035,-0.118,-0.083]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const NX = 2.65;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 4 && i !== 9 && i !== 14);
      const pod = new JetHull(NR, 2.2);
      const podAt = (s: number): Geo[] => [
        pod.geo(12, [false, true]).translate(s * NX, 0, 0),
        // Kaporta ağzı: içte koyu boru, dipte motor yüzü
        tag(new JetHull([[2.842, 0.53, 0.55, -0.52, 0], [2.74, 0.52, 0.54, -0.51, 0]], 2.2, false).geo(12).translate(s * NX, 0, 0), 'dark'),
        tag(pod.disc(2.842, 1, 12).translate(s * NX, 0, -0.1), 'dark'),
        ...(DETAIL ? Array.from({ length: 9 }, (_, i) => {
          const a = (i / 9) * Math.PI * 2;
          return tag(new THREE.BoxGeometry(0.11, 0.11, 0.1).rotateZ(a).translate(s * NX + Math.cos(a) * 0.4, Math.sin(a) * 0.4, 2.76), 'dark');
        }) : []),
        spinnerRows([[3.491, 0], [3.42, 0.1], [3.3, 0.18], [3.18, 0.225], [3.0, 0.25], [2.86, 0.26]], 0, s * NX),
        // Kaportanın arka kenarı (soğutma kapakları)
        ...(DETAIL ? [tag(new JetHull([[1.88, 0.842, 0.837, -0.814, 0], [1.83, 0.844, 0.839, -0.816, 0]], 2.2, false).geo(12).translate(s * NX, 0, 0), 'dark')] : []),
        // Egzoz boruları kaportanın arkasında, alt dış yanda
        ...[-0.75, -0.35].map((a) => {
          const p = pod.pt(1.75, a, 0.02, s);
          return tag(new THREE.CylinderGeometry(0.04, 0.05, 0.3, sg(5)).rotateX(Math.PI / 2).translate(p[0] + s * NX, p[1], p[2] - 0.12), 'dark');
        }),
      ];
      // Burun camı: yarım küre, kafes çerçeveli (çizim ve fotoğraflarda halkalar ve sekiz boylam)
      const ng = new JetHull(NOSE, 2.2);
      const NZ = [5.106, 5.047, 4.929, 4.752, 4.54, 4.292];
      const noseRibs: Geo[] = [Math.PI / 4, -Math.PI / 4].flatMap((a) => [1, -1].flatMap((sd) => NZ.slice(1).map((z, i) => tag(rod(v(...ng.pt(NZ[i], a, 0.006, sd)), v(...ng.pt(z, a, 0.006, sd)), 0.013, 4), 'dark'))));
      // Kokpit: çizimde dört dikme, ortada yatay kayıt; fotoğraflarda sık kafes
      const GLASS: JetSec[] = [[1.875, 0.68, 1.392, 0.55, 0.814], [1.309, 0.68, 1.397, 0.55, 0.814], [0.755, 0.68, 1.397, 0.55, 0.814], [0.189, 0.68, 1.395, 0.55, 0.814]];
      const SCREEN: JetSec[] = [[2.547, 0.42, 1.002, 0.55, 0.86], [1.875, 0.68, 1.392, 0.55, 0.814]];
      const cab = jetCanopy({
        screen: SCREEN,
        glass: GLASS,
        aft: [[0.2, 0.68, 1.395, 0.55, 0.814], [0.07, 0.7, 1.39, 0.55, 0.814]],
        frames: [],
        posts: [[0.42, 1.0, 2.547], [0.66, 1.38, 1.875]],
        pilot: { z: 1.3, len: 1.2, h: 0.4, y: 0.98, w: 0.55 },
        p: 3.2,
        rails: [],
      });
      const band = (hull: JetHull, p: number) => (z: number, half: number): Geo => {
        const q = hull.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.016, q[2] + 0.016, q[3], q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], p, false).geo(10), 'dark');
      };
      const gh = new JetHull(GLASS, 3.2);
      const cabBand = band(gh, 3.2);
      const cabFrames: Geo[] = [
        ...[1.875, 1.309, 0.755, 0.189].map((z) => cabBand(z, 0.035)),
        ...(DETAIL ? [1.59, 1.03, 0.47].map((z) => cabBand(z, 0.014)) : []),
        ...[0.39, 1.1].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...gh.pt(1.875, a, 0.008, sd)), v(...gh.pt(0.189, a, 0.008, sd)), 0.022, 4), 'dark'))),
        // Ön cam da bölmeli: ortada dikme, yanlarda kayıt ve ortası boyunca kemer
        ...(() => {
          const sh = new JetHull(SCREEN, 3.2, false);
          return [
            tag(rod(v(...sh.pt(2.547, Math.PI / 2, 0.008)), v(...sh.pt(1.875, Math.PI / 2, 0.008)), 0.02, 4), 'dark'),
            ...[0.39, 1.1].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...sh.pt(2.5, a, 0.008, sd)), v(...sh.pt(1.875, a, 0.008, sd)), 0.02, 4), 'dark'))),
            ...(DETAIL ? [band(sh, 3.2)(2.2, 0.014)] : []),
          ];
        })(),
      ];
      // Sırt serası: önü ve arkası sivri, iki büyük yan pencere, ortada yatay kayıt; arkasında nişancının tüfeği
      const GH: JetSec[] = [[-0.95, 0.15, 1.4, 1.0, 1.3], [-1.2, 0.45, 1.47, 0.85, 1.15], [-1.55, 0.6, 1.54, 0.78, 1.04], [-1.99, 0.63, 1.592, 0.75, 0.98], [-3.17, 0.63, 1.592, 0.75, 0.98], [-4.35, 0.63, 1.592, 0.75, 0.98], [-4.6, 0.55, 1.5, 0.8, 1.1], [-4.85, 0.2, 1.33, 0.95, 1.25]];
      const sera = new JetHull(GH, 3);
      const seraBand = band(sera, 3);
      const seraFrames: Geo[] = [
        ...[-1.55, -1.99, -3.17, -4.35].map((z) => seraBand(z, 0.035)),
        ...(DETAIL ? [-1.25, -2.58, -3.76, -4.6].map((z) => seraBand(z, 0.014)) : []),
        ...[0.14, 1.1].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...sera.pt(-1.3, a, 0.008, sd)), v(...sera.pt(-4.55, a, 0.008, sd)), 0.02, 4), 'dark'))),
      ];
      // Telsizci ve sırt nişancısı
      canopySink.push({ z: 0.5, len: 0.9, h: 0.36, y: 0.95, w: 0.5, bubble: true, crew: true }, { z: -3.6, len: 1.0, h: 0.34, y: 1.02, w: 0.45, bubble: true, crew: true });
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(-10.861, -1, 10), 'dark'),
          ...noseGlass(NOSE, NZ, DETAIL ? [5.0, 4.86, 4.7, 4.52, 4.3] : [4.7, 4.3]),
          ...(DETAIL ? noseRibs : []),
          // Burun tüfeği kubbenin ortasından
          tag(rod(v(0, 0.05, 4.95), v(0, 0.02, 5.42), 0.014, 5), 'dark'),
          // Kokpit ve sera içi (camdan koyu görünür)
          tag(H.patch(1, 2.5, 0.2, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.006), 'dark'),
          tag(H.patch(1, -1.1, -4.7, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.006), 'dark'),
          ...cab,
          ...cabFrames,
          tag(sera.geo(12), 'glass'),
          ...seraFrames,
          tag(rod(v(0, 1.48, -3.95), v(0, 1.72, -4.78), 0.016, 5), 'dark'),
          // Telsiz yön bulma halkası kokpitin arkasında
          tag(new THREE.TorusGeometry(0.24, 0.018, 4, sg(16)).rotateY(Math.PI / 2).translate(0, 1.66, -0.06), 'dark'),
          tag(rod(v(0, 1.34, -0.06), v(0, 1.43, -0.06), 0.02, 4), 'dark'),
          // Yan nişancı pencereleri ve tüfekleri; karında tüfek kapağı
          ...[1, -1].flatMap((s) => [tag(H.patch(s, -5.6, -6.18, -0.32, 0.5, 0.008), 'dark'), tag(rod(v(s * 0.74, 0.35, -5.85), v(s * 0.8, 0.3, -6.35), 0.014, 5), 'dark')]),
          tag(H.patch(1, -4.85, -5.55, -Math.PI / 2 - 0.35, -Math.PI / 2 + 0.35, 0.008), 'dark'),
          tag(rod(v(0, -0.6, -5.3), v(0, -0.66, -5.95), 0.014, 5), 'dark'),
          // Kuyruk ucunda uzaktan kumandalı tüfek
          tag(rod(v(0, 0.4, -10.75), v(0, 0.4, -11.2), 0.016, 5), 'dark'),
          // Anten direği kokpitin tepesinde, teli dikey kuyruğun tepesine
          mastRod(1.39, 1.8, 2.653, 1.8, 0.02),
          tag(rod(v(0, 2.653, 1.8), v(0, 3.25, -9.42), 0.004, 3), 'dark'),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.81, span: [5.72, 10.55] }),
          ...rowFlap(WR, 1.42, 5.72, 0.82),
          ...planWing(TR, { xh: 0.66, span: [0.674, 3.453], name: 'elevator' }),
          ...hingedFin(H, [[1.061,-8.125],[1.156,-8.196],[1.439,-8.314],[1.722,-8.438],[2.005,-8.561],[2.288,-8.679],[2.571,-8.809],[2.854,-8.939],[2.995,-9.021],[3.137,-9.163],[3.278,-9.357],[3.337,-9.575]], [[0.896,-10.566],[1.156,-10.542],[1.439,-10.519],[1.722,-10.495],[2.005,-10.472],[2.288,-10.454],[2.571,-10.425],[2.854,-10.383],[2.995,-10.301],[3.137,-10.136],[3.278,-9.882],[3.337,-9.658]], -9.617, 0.28, 0.08),
          ...fixedTailWheel(-9.835, -0.254, 0.236, 0.11, 0.09, -9.446),
        ],
        props: [{ z: 3.078, x: NX, y: 0, r: 1.7, blades: 3 }, { z: 3.078, x: -NX, y: 0, r: 1.7, blades: 3 }],
        markZ: -7.0,
        markY: 0.42,
        markR: 0.45,
        soot: [[2.95, -0.35, 1.8, 2.5]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [11.25, 1.402, -0.5], kind: 'red' },
          { p: [-11.25, 1.402, -0.5], kind: 'green' },
          { p: [0, 0.4, -10.9], kind: 'white' },
        ],
      };
    }
    case 'do217': {
      // Dornier Do 217 E-2: ABD Donanması tanıma silüetinden (Commons “Dornier Do 217E 3-view silhouette”, NAN 15 Temmuz 1943, kamu
      // malı; ~22,2 px/m, açıklık 19,0 m) ve belgelenmiş ölçülerden; ayrıntılar fotoğraf benzeri görüntülerden. Kuyruktaki dalış
      // freni takılı değil (serviste çoğu söküldü): düz kuyruk konisiyle boy ~17,2 m (frenle 18,2 m). Omuz kanat; yanları düz, sırtı
      // düz derin gövde. Basamaklı burun: altta sık çerçeveli kubbe cam (bomba nişancısı, MG 15), üstte çok parçalı kokpit camı ve
      // arkasında DL 131 sırt tareti (MG 131); burnun altında Bola gondolu (arkası camlı, MG 131), sağ altta MG 151/15. BMW 801'ler
      // kısa silindir kaportada (önde soğutma fanı, arkada soğutma kapakları ve iki yanda egzoz grupları); nasel kanadın altından
      // firar kenarını geçer, ana takım geriye nasele toplanır (açıkken iki kapak sarkar, tekerin önünde çamurluk). Yatay kuyruğun
      // uçlarında çift dikey kuyruk; uzun bacaklı kuyruk tekeri toplanır. Bomba bölmesi uzun, iki kapak yanlara açılır.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const H = new JetHull([[5.23,0.51,0.6,-0.88,-0.14],[4.9,0.55,0.66,-0.88,-0.08],[4.3,0.63,0.72,-0.87,-0.02],[3.6,0.7,0.74,-0.87,0.02],[2.6,0.77,0.74,-0.87,0.04],[1.7,0.815,0.74,-0.86,0.05],[0,0.825,0.74,-0.85,0.05],[-2.6,0.81,0.74,-0.79,0.06],[-3.9,0.8,0.74,-0.74,0.08],[-5.2,0.75,0.74,-0.65,0.12],[-6.5,0.68,0.73,-0.5,0.17],[-7.6,0.6,0.72,-0.36,0.22],[-8.75,0.49,0.71,-0.13,0.3],[-9.8,0.36,0.7,0.15,0.4],[-10.6,0.23,0.67,0.21,0.42],[-10.9,0.13,0.64,0.3,0.46],[-11.18,0.02,0.56,0.42,0.5]] as JetSec[], 2.5, true, 2.3);
      // Kanat: omuzda, veter düzlemi kökte +0,36 (üst yüzü gövde sırtıyla bir), uca doğru hafif yükselir; hücum kenarı az geriye
      // kaçar, firar kenarı nacelin dışında öne kırılır, uç yuvarlak
      const WR = [[0.6,0.36,1.42,3.86,0.6],[1.2,0.37,1.42,3.86,0.58],[2,0.38,1.37,3.72,0.55],[2.88,0.4,1.3,3.55,0.5],[3.89,0.42,1.24,3.36,0.45],[4.7,0.44,1.19,3.18,0.41],[5.79,0.47,1.1,3,0.35],[6.87,0.5,1.01,2.77,0.29],[7.96,0.53,0.96,2.59,0.23],[8.64,0.55,0.87,2.36,0.19],[9.04,0.56,0.69,2,0.15],[9.31,0.56,0.37,1.36,0.11],[9.45,0.56,0.06,0.73,0.07],[9.52,0.56,-0.18,0.28,0.03]] as WingRow[];
      // Yatay kuyruk: gövdenin üst yarısında, dihedralsiz; uçlarında dikey kuyruklar (±3,03 m)
      const TR = [[0.4,0.5,-8.72,1.86,0.2],[0.85,0.5,-8.79,1.73,0.18],[1.39,0.5,-8.88,1.59,0.16],[1.93,0.5,-9,1.4,0.14],[2.47,0.5,-9.11,1.22,0.12],[2.97,0.5,-9.17,1.11,0.11]] as WingRow[];
      // Burun kubbesi (cam): yandan küt, üstten sivri
      const NOSE: JetSec[] = [[5.96,0.03,-0.1,-0.18,-0.14],[5.9,0.18,0.06,-0.34,-0.14],[5.8,0.3,0.19,-0.47,-0.14],[5.68,0.4,0.34,-0.62,-0.14],[5.52,0.46,0.46,-0.74,-0.14],[5.36,0.49,0.54,-0.82,-0.14],[5.23,0.51,0.6,-0.88,-0.14]];
      // BMW 801 naseli: kısa silindir kaporta, arkasında kanadın altından firar kenarını geçen kuyruk
      const NR = [[3.22,0.6,0.6,-0.6,0],[3.14,0.65,0.65,-0.65,0],[2.9,0.665,0.665,-0.665,0],[1.9,0.665,0.665,-0.665,0],[1.6,0.6,0.68,-0.65,0.02],[0.9,0.49,0.6,-0.66,-0.03],[0.1,0.43,0.55,-0.66,-0.05],[-0.62,0.37,0.5,-0.62,-0.05],[-1.1,0.32,0.48,-0.5,-0.02],[-1.55,0.28,0.46,-0.36,0.04],[-1.9,0.2,0.44,-0.2,0.12],[-2.45,0.05,0.4,0.15,0.28],[-2.62,0.01,0.36,0.3,0.33]] as JetSec[];
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 2 && i !== 7 && i !== 11);
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [
        pod.geo(14, [false, true]).translate(x, 0, 0),
        // Kaporta ağzı: içte koyu boru, dipte motor yüzü; göbeğin arkasında BMW 801'in 12 palalı soğutma fanı
        tag(new JetHull([[3.22, 0.56, 0.56, -0.56, 0], [3.06, 0.55, 0.55, -0.55, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark'),
        tag(pod.disc(3.22, 1, 14).translate(x, 0, -0.22), 'dark'),
        ...(DETAIL ? Array.from({ length: 12 }, (_, i) => tag(new THREE.BoxGeometry(0.06, 0.3, 0.015).rotateY(0.45).translate(0, 0.37, 0).rotateZ((i / 12) * Math.PI * 2).translate(x, 0, 3.1), 'dark')) : []),
        spinnerRows([[3.92, 0], [3.86, 0.1], [3.76, 0.17], [3.62, 0.21], [3.47, 0.225], [3.3, 0.23]], 0, x),
        // Soğutma kapakları
        tag(new JetHull([[1.93, 0.669, 0.669, -0.669, 0], [1.86, 0.672, 0.672, -0.672, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark'),
        // Egzozlar: kapakların hemen arkasında iki yanda, altta dört, üstte iki kısa ağız
        ...[1, -1].flatMap((sd) => (DETAIL ? [0.72, 0.5, -0.3, -0.5, -0.7, -0.9] : [0.6, -0.6]).map((a) => {
          const p = v(...pod.pt(1.8, a, -0.02, sd));
          p.x += x;
          return tag(rod(p, p.clone().add(v(sd * Math.cos(a) * 0.06, Math.sin(a) * 0.03, -0.18)), 0.04, 5), 'dark');
        })),
      ];
      // Burun kafesi: önden görünüşteki dikey (x sabit) ve yatay (y sabit) çerçeveler, kubbe yüzeyinde
      const ng = new JetHull(NOSE, 2.2);
      const CN = DETAIL ? 12 : 6;
      const cz = Array.from({ length: CN }, (_, i) => 5.23 + (5.955 - 5.23) * (i / (CN - 1)));
      const cageLine = (line: THREE.Vector3[], r: number): Geo[] => line.slice(1).map((p, i) => tag(rod(line[i], p, r, 4), 'dark'));
      // Camlı bölge (önden görünüş ve fotoğraflar): ortada |x| ≤ 0,34, 0,36 ≥ y ≥ −0,66; kubbenin yanları, tepesi ve altı sac
      const GX = 0.34, GT = 0.36, GB = -0.66;
      const inGlass = (p: THREE.Vector3) => Math.abs(p.x) <= GX + 0.012 && p.y <= GT + 0.012 && p.y >= GB - 0.012;
      const meridian = (c: number, r = 0.012): Geo[] => {
        const up: THREE.Vector3[] = [];
        const dn: THREE.Vector3[] = [];
        for (const z of cz) {
          const q = ng.at(z);
          if (q[1] <= Math.abs(c) + 0.01) break;
          const a = Math.acos(Math.min(1, (Math.abs(c) / q[1]) ** 1.1));
          up.push(v(...ng.pt(z, a, 0.008, c < 0 ? -1 : 1)));
          dn.push(v(...ng.pt(z, -a, 0.008, c < 0 ? -1 : 1)));
        }
        return cageLine([...up, ...dn.reverse()].filter(inGlass), r);
      };
      const parallel = (d: number, r = 0.012): Geo[] => {
        const pts: THREE.Vector3[] = [];
        for (const z of cz) {
          const q = ng.at(z);
          const f = Math.abs(d - q[4]) / (d >= q[4] ? q[2] - q[4] : q[4] - q[3]);
          if (f >= 0.99) break;
          pts.push(v(...ng.pt(z, Math.sign(d - q[4]) * Math.asin(f ** 1.1), 0.008, 1)));
        }
        return cageLine([...pts.map((p) => p.clone().setX(-p.x)), ...pts.reverse()].filter(inGlass), r);
      };
      // Kubbenin sac kısmı (yanlar, tepe, alt): camın üstünde, kesit kesit açıları camın kenarını izleyen tek parça şeritler.
      // Dilim başına sabit açılı yamalar basamaklı ve üst üste biniyordu; pişirmede her biri ayrı ada olup beneklendi
      const sideA = (q: JetSec) => (q[1] > GX ? Math.acos(Math.min(1, (GX / q[1]) ** 1.1)) : 0);
      const topA = (q: JetSec) => (q[2] > GT ? Math.asin(Math.min(1, ((GT - q[4]) / (q[2] - q[4])) ** 1.1)) : Math.PI / 2);
      const botA = (q: JetSec) => (q[3] < GB ? Math.asin(Math.min(1, ((q[4] - GB) / (q[4] - q[3])) ** 1.1)) : Math.PI / 2);
      // Bölgenin bittiği z (arkada var, öne doğru kapanır)
      const edgeZ = (has: (q: JetSec) => boolean) => {
        let lo = cz[0];
        let hi = cz[CN - 1];
        for (let k = 0; k < 24; k++) {
          const m = (lo + hi) / 2;
          if (has(ng.at(m))) lo = m;
          else hi = m;
        }
        return lo;
      };
      // Sık satır ve sütun: seyrek şeridin kirişleri kubbenin altında kalıp cam yer yer sacın içinden görünüyordu
      const strip = (zEnd: number, a0: (q: JetSec) => number, a1: (q: JetSec) => number, na: number): Geo => {
        const NZ = DETAIL ? 28 : 8;
        const zs = Array.from({ length: NZ + 1 }, (_, i) => cz[0] + ((zEnd - cz[0]) * i) / NZ);
        const pos: number[] = [];
        for (const z of zs) {
          const q = ng.at(z);
          const lo = a0(q);
          const hi = a1(q);
          for (let j = 0; j <= na; j++) pos.push(...ng.pt(z, lo + ((hi - lo) * j) / na, 0.006));
        }
        const idx: number[] = [];
        for (let i = 0; i + 1 < zs.length; i++) {
          for (let j = 0; j < na; j++) {
            const a = i * (na + 1) + j;
            const b = a + na + 1;
            idx.push(a, a + 1, b, a + 1, b + 1, b);
          }
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setIndex(idx);
        g.computeVertexNormals();
        return g;
      };
      const zSide = edgeZ((q) => q[1] > GX);
      const sideHi = (q: JetSec) => Math.min(sideA(q), topA(q));
      const sideLo = (q: JetSec) => Math.min(sideA(q), botA(q));
      const SA = DETAIL ? 8 : 3;
      const TA = DETAIL ? 14 : 5;
      const noseSkin: Geo[] = [
        strip(zSide, (q) => -sideLo(q), sideHi, SA),
        strip(zSide, (q) => Math.PI - sideHi(q), (q) => Math.PI + sideLo(q), SA),
        strip(edgeZ((q) => q[2] > GT), topA, (q) => Math.PI - topA(q), TA),
        strip(edgeZ((q) => q[3] < GB), (q) => Math.PI + botA(q), (q) => 2 * Math.PI - botA(q), TA),
      ];
      // Gövde yanındaki çerçeveli pencere: koyu iç, cam, dört kenarda çerçeve (ayrıntılıda ortada dikme)
      const across = (hull: JetHull, z: number, a0: number, a1: number, sd: number, r: number): Geo[] =>
        cageLine([a0, (a0 + a1) / 2, a1].map((a) => v(...hull.pt(z, a, 0.008, sd))), r);
      const sideWin = (s: number, z0: number, z1: number, a0: number, a1: number): Geo[] => [
        tag(H.patch(s, z0, z1, a0, a1, 0.004), 'dark'),
        tag(H.patch(s, z0, z1, a0, a1, 0.01), 'glass'),
        tag(rod(v(...H.pt(z0, a0, 0.008, s)), v(...H.pt(z1, a0, 0.008, s)), 0.016, 4), 'dark'),
        tag(rod(v(...H.pt(z0, a1, 0.008, s)), v(...H.pt(z1, a1, 0.008, s)), 0.016, 4), 'dark'),
        ...across(H, z0, a0, a1, s, 0.016),
        ...across(H, z1, a0, a1, s, 0.016),
        ...(DETAIL ? across(H, (z0 + z1) / 2, a0, a1, s, 0.01) : []),
      ];
      const band = (hull: JetHull, p: number) => (z: number, half: number): Geo => {
        const q = hull.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.014, q[2] + 0.014, q[3] - 0.014, q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], p, false).geo(10), 'dark');
      };
      const cage: Geo[] = [
        ...(DETAIL ? [0, 0.17, -0.17] : [0]).flatMap((c) => meridian(c)),
        ...[GX, -GX].flatMap((c) => meridian(c, 0.02)),
        ...(DETAIL ? [0.1, -0.16, -0.42] : [-0.16]).flatMap((d) => parallel(d)),
        ...[GT, GB].flatMap((d) => parallel(d, 0.02)),
        ...noseSkin,
        band(ng, 2.2)(5.24, 0.025),
        // MG 15 küre yuvası, kubbenin önünde sağa kayık
        tag(new THREE.SphereGeometry(0.075, sg(8), sg(6)).translate(-0.08, -0.22, 5.9), 'dark'),
        tag(rod(v(-0.08, -0.22, 5.9), v(-0.08, -0.27, 6.45), 0.014, 5), 'dark'),
      ];
      // Kokpit: çok parçalı ön cam ve çatı; sık çerçeve (enine beş kalın, aralarda ince; boyuna tepe, üst ve orta yan kayıtlar)
      // Ön cam tavanla aynı kesitte (köşeli ön cam arkada tavandan geniş kalıp çerçeveleri camın dışına taşıyordu)
      const SCREEN: JetSec[] = [[5.25, 0.36, 0.62, 0.2, 0.47], [4.62, 0.49, 1.05, 0.2, 0.45]];
      const GLASS: JetSec[] = [[4.62, 0.49, 1.05, 0.2, 0.45], [4.2, 0.54, 1.07, 0.2, 0.45], [3.7, 0.58, 1.07, 0.2, 0.45], [3.3, 0.59, 1.05, 0.2, 0.45]];
      const sh = new JetHull(SCREEN, 2.4, false);
      const cab = jetCanopy({
        screen: SCREEN,
        screenP: 2.4,
        glass: GLASS,
        aft: [[3.31, 0.59, 1.05, 0.2, 0.45], [3.0, 0.57, 1.0, 0.2, 0.45]],
        frames: [],
        posts: [sh.pt(5.25, 0.7, 0.008), sh.pt(4.62, 0.7, 0.008)],
        pilot: { z: 4.1, len: 1.0, h: 0.42, y: 0.5, w: 0.5 },
        p: 2.4,
        rails: [],
      });
      const gh = new JetHull(GLASS, 2.4);
      const cabBand = band(gh, 2.4);
      const along = (hull: JetHull, z0: number, z1: number, a: number, sd: number, r: number) => tag(rod(v(...hull.pt(z0, a, 0.008, sd)), v(...hull.pt(z1, a, 0.008, sd)), r, 4), 'dark');
      const cabFrames: Geo[] = [
        ...[4.62, 4.24, 3.88, 3.55, 3.31].map((z) => cabBand(z, 0.03)),
        ...(DETAIL ? [4.43, 4.06, 3.72].map((z) => cabBand(z, 0.012)) : []),
        along(gh, 4.62, 3.31, Math.PI / 2, 1, 0.02),
        ...[0.95, 0.45].flatMap((a) => [1, -1].map((sd) => along(gh, 4.62, 3.31, a, sd, 0.018))),
        along(sh, 5.25, 4.62, Math.PI / 2, 1, 0.02),
        ...[0.95, 0.45].flatMap((a) => [1, -1].map((sd) => along(sh, 5.25, 4.62, a, sd, 0.016))),
        band(sh, 2.4)(4.95, 0.016),
      ];
      // Sırt tareti (DL 131): kokpitin arkasında yükseltilmiş kaporta, cam kubbe, tepede kaburgalar; MG 131 geriye bakar
      const TF = new JetHull([[3.0, 0.57, 1.0, 0.2, 0.45], [2.6, 0.55, 0.97, 0.2, 0.45], [1.7, 0.52, 0.93, 0.2, 0.45], [1.0, 0.4, 0.8, 0.3, 0.5], [0.4, 0.15, 0.74, 0.45, 0.6]], 2.4);
      const TZ = 2.14, TY = 0.93, TRAD = 0.42, TSY = 0.95;
      const domePt = (th: number, ph: number) => v(TRAD * Math.sin(th) * Math.cos(ph), TY + TRAD * TSY * Math.cos(th), TZ + TRAD * Math.sin(th) * Math.sin(ph));
      const turretFrames: Geo[] = [
        tag(new THREE.TorusGeometry(TRAD + 0.012, 0.035, 4, sg(18)).rotateX(Math.PI / 2).translate(0, TY, TZ), 'dark'),
        ...(DETAIL ? [0, Math.PI / 4, Math.PI / 2, (3 * Math.PI) / 4].flatMap((ph) => {
          const th = [-1.55, -1.0, -0.5, 0, 0.5, 1.0, 1.55];
          return th.slice(1).map((t, i) => tag(rod(domePt(th[i], ph), domePt(t, ph), 0.012, 4), 'dark'));
        }) : [0, Math.PI / 2].map((ph) => tag(rod(domePt(-1.5, ph), domePt(1.5, ph), 0.014, 4), 'dark'))),
      ];
      // Bola gondolu: burnun altından kanadın önüne; arkası camlı nişancı yeri, MG 131 geriye ve aşağı
      const BO = new JetHull([[5.15,0.08,-0.7,-0.88,-0.8],[4.9,0.3,-0.6,-1,-0.84],[4.6,0.36,-0.6,-1.06,-0.86],[3.6,0.37,-0.6,-1.08,-0.86],[3,0.37,-0.6,-1.19,-0.86],[2.35,0.37,-0.6,-1.2,-0.86]] as JetSec[], 2.4);
      const bg = new JetHull([[2.35, 0.37, -0.6, -1.2, -0.86], [2.1, 0.36, -0.6, -1.18, -0.86], [1.85, 0.33, -0.6, -1.12, -0.86]], 2.4, false);
      const bolaGlass: Geo[] = [
        tag(bg.geo(12), 'glass'),
        tag(bg.disc(1.85, -1, 12), 'dark'),
        ...[2.34, 1.87].map((z) => band(bg, 2.4)(z, 0.025)),
        ...(DETAIL ? [band(bg, 2.4)(2.1, 0.012)] : []),
        ...[0, -0.75].flatMap((a) => [1, -1].map((sd) => along(bg, 2.35, 1.85, a, sd, 0.016))),
        along(bg, 2.35, 1.85, -Math.PI / 2, 1, 0.016),
        tag(rod(v(0, -1.0, 1.86), v(0, -1.22, 1.05), 0.016, 5), 'dark'),
      ];
      // Bomba bölmesi: kanadın önünden arkasına uzun; iki kapak yan kenarlarından menteşeli, açılınca koyu bölme görünür
      const BZ0 = 1.1;
      const BZ1 = -5.2;
      const BA = 0.5;
      const BOT = -Math.PI / 2;
      const bay: Geo[] = [
        tag(H.patch(1, BZ0, BZ1, BOT - BA, BOT + BA, 0.004), 'dark'),
        ...[1, -1].flatMap((sd) => {
          const a0 = sd > 0 ? BOT : BOT - BA;
          const a1 = sd > 0 ? BOT + BA : BOT;
          const hp = H.pt((BZ0 + BZ1) / 2, sd > 0 ? a1 : a0, 0.01, 1);
          return joint(sd > 0 ? 'bayL' : 'bayR', [hp[0], hp[1], (BZ0 + BZ1) / 2], [H.patch(1, BZ0, BZ1, a0, a1, 0.012, -0.03)], false, [0, 0, sd]);
        }),
      ];
      // Burun nişancısı, sırt ve Bola nişancıları
      canopySink.push({ z: 5.3, len: 0.6, h: 0.3, y: -0.4, w: 0.4, bubble: true, crew: true }, { z: 2.14, len: 0.7, h: 0.36, y: 0.58, w: 0.42, bubble: true, crew: true });
      return {
        solids: [
          H.geo(16, [false, false]),
          // Burun kubbesi ve kafesi; arkasında koyu bölme
          tag(ng.geo(16, [true, false]), 'glass'),
          tag(H.disc(5.2, 1, 14), 'dark'),
          ...cage,
          // Kubbenin arkasında nişancının yan pencereleri
          ...[1, -1].flatMap((s) => [...sideWin(s, 5.15, 4.8, 0.14, 0.48), ...sideWin(s, 5.15, 4.8, -0.58, -0.24)]),
          // Kokpit içi (camdan koyu görünür)
          tag(H.patch(1, 5.2, 3.05, Math.PI / 2 - 0.75, Math.PI / 2 + 0.75, 0.006), 'dark'),
          ...cab,
          ...cabFrames,
          // Kokpitin yan camlarında iki MG 15
          ...[1, -1].map((s) => tag(rod(v(s * 0.58, 0.8, 3.75), v(s * 0.98, 0.76, 3.4), 0.014, 5), 'dark')),
          // Sırt tareti
          TF.geo(12, [false, true]),
          // Yön bulucu çerçevesinin damla kaportası: kabin camının arkasında, sırtta
          new THREE.SphereGeometry(1, sg(10), sg(6)).scale(0.1, 0.1, 0.28).translate(0, 1.1, 3.28),
          ...turretDome(TY, TZ, TRAD, TSY, [0, 1.1, 1.2], 0),
          ...turretFrames,
          // Bola gondolu ve burnun sağ altında MG 151/15 (kaporta ve namlu)
          BO.geo(12, [true, false]),
          ...bolaGlass,
          new THREE.SphereGeometry(1, sg(8), sg(6)).scale(0.08, 0.07, 0.38).translate(-0.2, -0.97, 4.85),
          tag(rod(v(-0.2, -0.99, 4.6), v(-0.2, -1.01, 5.5), 0.022, 5), 'dark'),
          ...bay,
          // Anten direği kanadın üstünde, telleri iki dikey kuyruğun tepesine
          mastRod(0.74, -0.07, 1.69, -0.2, 0.02),
          ...[1, -1].map((s) => tag(rod(v(0, 1.69, -0.2), v(s * 3.03, 2.08, -9.45), 0.004, 3), 'dark')),
          ...podAt(2.88),
          ...podAt(-2.88),
          ...planWing(WL, { xh: 0.74, span: [4.7, 8.64] }),
          ...rowFlap(WR, 0.85, 2.25, 0.78),
          ...rowFlap(WR, 3.55, 4.7, 0.78, 'flapD'),
          ...planWing(TR, { xh: 0.66, span: [0.85, 2.97], name: 'elevator' }),
          ...hingedFin(H, [[0.22,-9.55],[0.32,-9.25],[0.5,-8.95],[0.66,-8.8],[1,-8.85],[1.6,-8.95],[1.95,-9.04],[2.08,-9.21],[2.1,-9.49],[2.1,-9.75]], [[0.2,-9.77],[0.17,-10.2],[0.23,-10.35],[0.5,-10.38],[1.5,-10.38],[1.95,-10.35],[2.08,-10.22],[2.1,-10],[2.1,-9.77]], -9.77, 0.14, 0.07, 3.03, 'rudder'),
          ...hingedFin(H, [[0.22,-9.55],[0.32,-9.25],[0.5,-8.95],[0.66,-8.8],[1,-8.85],[1.6,-8.95],[1.95,-9.04],[2.08,-9.21],[2.1,-9.49],[2.1,-9.75]], [[0.2,-9.77],[0.17,-10.2],[0.23,-10.35],[0.5,-10.38],[1.5,-10.38],[1.95,-10.35],[2.08,-10.22],[2.1,-10],[2.1,-9.77]], -9.77, 0.14, 0.07, -3.03, 'rudderR'),
          ...retractTailWheel(-7.4, -1.01, 0.27, 0.13, -0.38, -7.1),
        ],
        props: [{ z: 3.34, x: 2.88, y: 0, r: 1.9, blades: 3 }, { z: 3.34, x: -2.88, y: 0, r: 1.9, blades: 3 }],
        markZ: -6.3,
        markY: 0.2,
        markR: 0.45,
        soot: [[3.45, -0.3, 1.8, 2.4], [2.31, -0.3, 1.8, 2.4], [3.4, 0.45, 1.8, 2.0], [2.36, 0.45, 1.8, 2.0]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [9.52, 0.56, -0.18], kind: 'red' },
          { p: [-9.52, 0.56, -0.18], kind: 'green' },
          { p: [0, 0.5, -11.18], kind: 'white' },
        ],
      };
    }
    case 'he177': {
      // Heinkel He 177 A-5 Greif: Kaboldy'nin He 177 A-1 üç görünüş çiziminden (Commons “Heinkel 177 A-1.svg”, CC BY-SA; açıklık
      // 31,44 m, ~77,6 px/m) ve A-5'in tanıma silüetinden. A-3'ten beri gövde bomba bölmesinin arkasında 1,6 m uzun (A-5 boyu 22,0 m):
      // çizimin o noktasından sonrası 1,6 m geriye kaydırıldı. Basamaksız camlı burun: kubbenin her yeri sık çerçeveli cam, kokpit
      // yanlarında 2×2 ve tavanda çerçeveli paneller, sağ üstte uzaktan kumandalı sırt taretinin nişan kubbesi; burnun altında uzun
      // Bola gondolu (önde MG 151, arkada MG 131), arkasında uzun bomba bölmesi (iki kapak). Sırtta önde alçak FDL 131Z (çift MG 131,
      // uzaktan kumandalı), arkada camlı HDL 131; kuyrukta camlı nişancı yeri ve MG 151. DB 610 çift motorları (iki DB 605 yan yana)
      // tek pervaneyi döndürür: halka radyatörlü kaporta, yanlarda uzun alev söndürücüler, dört palalı VDM pervane. Ana takım nasel
      // başına iki bacak: içteki içe, dıştaki dışa kanada toplanır. Kanat iç kısımda 0,8°, dışta 3,8° dihedralli; yüksek dikey kuyruk.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const tube = polyTube;
      const HP = 2.6, HPT = 2.4;
      const H = new JetHull([[7.238,0.857,0.651,-1.089,-0.22],[6.918,0.87,0.703,-1.089,-0.24],[6.598,0.896,0.728,-1.089,-0.25],[6.279,0.922,0.754,-1.089,-0.26],[5.959,0.922,0.767,-1.089,-0.26],[4.808,0.922,0.767,-1.089,-0.26],[4.527,0.922,0.767,-1.334,-0.28],[-4.599,0.922,0.767,-1.334,-0.28],[-5.232,0.922,0.767,-1.257,-0.27],[-5.871,0.922,0.767,-1.231,-0.26],[-7.15,0.909,0.767,-1.128,-0.23],[-7.789,0.857,0.767,-1.076,-0.2],[-8.429,0.806,0.767,-1.012,-0.17],[-9.068,0.754,0.767,-0.96,-0.13],[-9.707,0.69,0.767,-0.87,-0.08],[-10.347,0.638,0.754,-0.806,-0.04],[-10.986,0.574,0.728,-0.715,0],[-11.626,0.522,0.69,-0.612,0.04],[-12.265,0.458,0.638,-0.496,0.08],[-12.776,0.419,0.586,-0.406,0.1]] as JetSec[], HP, true, HPT);
      // Kanat: kökte 0,8°, motorların dışında 3,8° dihedral; motor yuvasının iki yanında hücum kenarı öne taşar
      const WR = [[0.8,-0.125,1.509,4.067,0.7],[2,-0.108,1.509,4.067,0.67],[2.3,-0.104,1.56,4.118,0.66],[2.6,-0.1,1.803,4.361,0.66],[2.85,-0.097,2.148,4.706,0.66],[3,-0.095,2.379,4.937,0.66],[4.24,-0.078,2.379,4.911,0.64],[4.5,-0.074,1.982,4.514,0.63],[4.75,-0.07,1.752,4.271,0.62],[5,-0.067,1.624,4.13,0.61],[5.22,-0.064,1.586,4.067,0.6],[5.61,-0.038,1.509,3.926,0.59],[6.25,0.005,1.458,3.773,0.56],[7.54,0.092,1.355,3.452,0.51],[8.83,0.178,1.24,3.133,0.46],[10.12,0.265,1.138,2.813,0.41],[11.41,0.351,1.036,2.519,0.36],[12.7,0.438,0.921,2.187,0.31],[13.99,0.524,0.818,1.879,0.26],[14.63,0.567,0.767,1.726,0.235],[15.02,0.594,0.742,1.612,0.22],[15.27,0.61,0.716,1.445,0.2],[15.4,0.619,0.678,1.305,0.18],[15.53,0.628,0.601,1.074,0.15],[15.59,0.632,0.537,0.908,0.13],[15.66,0.637,0.46,0.69,0.1],[15.71,0.64,0.332,0.383,0.06]] as WingRow[];
      // Yatay kuyruk: gövdenin ortasında, dihedralsiz, açıklık 9,4 m
      const TR = [[0.5,-0.03,-10.219,3.222,0.3],[0.84,-0.03,-10.257,3.184,0.29],[2.39,-0.03,-10.666,2.686,0.25],[3.68,-0.03,-11.012,2.25,0.21],[3.94,-0.03,-11.076,2.174,0.2],[4.19,-0.03,-11.152,2.085,0.19],[4.32,-0.03,-11.204,1.994,0.18],[4.45,-0.03,-11.293,1.829,0.16],[4.58,-0.03,-11.472,1.496,0.13],[4.65,-0.03,-11.69,1.074,0.09],[4.7,-0.03,-12.009,0.384,0.04]] as WingRow[];
      // Burun kubbesi (cam): yandan küt yuvarlak, ucu eksenin altında
      const NOSE: JetSec[] = [[8.171,0.058,-0.2,-0.303,-0.24],[8.133,0.303,-0.058,-0.445,-0.24],[8.069,0.393,-0.006,-0.496,-0.24],[8.005,0.496,0.161,-0.651,-0.24],[7.941,0.561,0.264,-0.754,-0.24],[7.877,0.625,0.342,-0.831,-0.24],[7.749,0.715,0.458,-0.947,-0.24],[7.621,0.78,0.535,-1.038,-0.24],[7.494,0.819,0.586,-1.089,-0.24],[7.366,0.844,0.625,-1.089,-0.24],[7.238,0.857,0.651,-1.089,-0.24]];
      // DB 610 naseli: ağzı halka radyatör, kaporta kanadın hücum kenarına iner, arkası kanadın üstünde ve altında incelir
      const NR = [[3.3,0.55,0.55,-0.55,0],[3.27,0.6,0.6,-0.6,0],[3.2,0.632,0.638,-0.626,0],[2.89,0.657,0.664,-0.664,0],[1.867,0.66,0.7,-0.7,0],[1.355,0.62,0.69,-0.677,0],[0.844,0.6,0.6,-0.61,0],[0.077,0.6,0.45,-0.41,0.02],[-0.69,0.4,0.32,-0.3,0.01],[-1.2,0.15,0.2,-0.14,0.03],[-1.33,0.03,0.14,-0.08,0.03]] as JetSec[];
      // Bola gondolu: burnun altından kanadın önüne; arkası bomba bölmesinin derin karnına karışır
      const BO = new JetHull([[7.24,0.1,-0.95,-1.1,-1],[7,0.33,-0.95,-1.3,-1.05],[6.73,0.42,-0.95,-1.527,-1.1],[6.6,0.44,-0.95,-1.6,-1.1],[6.28,0.45,-0.95,-1.63,-1.1],[5.3,0.45,-0.95,-1.63,-1.1],[5.1,0.44,-0.95,-1.58,-1.1],[4.86,0.42,-0.95,-1.47,-1.1],[4.68,0.38,-0.95,-1.34,-1.1],[4.4,0.3,-0.95,-1.3,-1.1]] as JetSec[], 2.4);
      const NX = 3.62;
      // Ayrıntılıda satırlar planWing'de dörde katlanır (Chaikin): sık satırların bir kısmı yeter
      const WL = WR.filter((_, i) => !(DETAIL ? [2, 8, 12, 14, 16, 17, 21, 24] : [1, 2, 4, 8, 10, 12, 14, 16, 17, 21, 23, 24, 25]).includes(i));
      const TL = TR.filter((_, i) => !(DETAIL ? [4, 6, 8] : [2, 4, 6, 8]).includes(i));
      // Kesitte y yüksekliğinin halka açısı (ring'in tersi)
      const angY = (hull: JetHull, p: number, pt: number, z: number, y: number) => {
        const q = hull.at(z);
        if (y >= q[4]) return Math.asin(Math.min(0.999, (y - q[4]) / (q[2] - q[4])) ** (pt / 2));
        return -Math.asin(Math.min(0.999, (q[4] - y) / (q[4] - q[3])) ** (p / 2));
      };
      const hy = (z: number, y: number) => angY(H, HP, HPT, z, y);
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [
        pod.geo(12, [false, true]).translate(x, 0, 0),
        // Halka radyatör: ağzın içinde koyu boru ve petek yüzü, dört dikme; önünde pervane göbeği
        tag(new JetHull([[3.3, 0.54, 0.54, -0.54, 0], [3.18, 0.53, 0.53, -0.53, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark'),
        tag(new THREE.RingGeometry(0.3, 0.54, sg(16), 1).translate(x, 0, 3.2), 'dark'),
        ...(DETAIL ? [0, 1, 2, 3].map((i) => tag(new THREE.BoxGeometry(0.05, 0.24, 0.04).translate(0, 0.42, 0).rotateZ((i / 4) * Math.PI * 2 + Math.PI / 4).translate(x, 0, 3.23), 'dark')) : []),
        tag(new THREE.CylinderGeometry(0.33, 0.33, 0.22, sg(12)).rotateX(Math.PI / 2).translate(x, 0, 3.3), 'dark'),
        spinnerRows([[4.2, 0], [4.13, 0.11], [3.913, 0.25], [3.6, 0.335], [3.4, 0.36]], 0, x),
        // Soğutma kapakları kaportanın ortasında
        tag(new JetHull([[2.68, 0.668, 0.676, -0.676, 0], [2.6, 0.67, 0.678, -0.678, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark'),
        // Uzun alev söndürücüler: iki yanda kaportanın üst yarısında, kanadın hücum kenarına dek; altta ikişer kısa ağız
        ...[1, -1].flatMap((sd) => {
          const a = 0.42;
          const p0 = v(...pod.pt(2.45, a, 0.035, sd));
          const p1 = v(...pod.pt(1.25, a, 0.035, sd));
          p0.x += x;
          p1.x += x;
          return [
            tag(rod(p0, p1, 0.05, 5), 'dark'),
            ...(DETAIL ? [-0.15, -0.4] : [-0.25]).map((b) => {
              const q = v(...pod.pt(2.15, b, -0.01, sd));
              q.x += x;
              return tag(rod(q, q.clone().add(v(sd * 0.05, -0.02, -0.16)), 0.035, 5), 'dark');
            }),
          ];
        }),
        // Kaportanın altında yağ soğutucusu ve kompresör hava alığı: yassı kaporta, önünde koyu ağız
        new THREE.BoxGeometry(0.44, 0.2, 0.7).translate(x, -0.62, 2.62),
        tag(new THREE.PlaneGeometry(0.38, 0.14).translate(x, -0.63, 2.975), 'dark'),
      ];
      // Burun kafesi: önden görünüşteki dikey (x sabit) ve yatay (y sabit) çerçeveler. Kubbenin her yanı cam; yalnız alt kenarın
      // altı (Bola'ya geçiş) sac
      // Satırlar zaten sık: Chaikin yumuşatması dört katı kesit verirdi
      const ng = new JetHull(NOSE, 2.2, false);
      const CN = DETAIL ? 11 : 6;
      const cz = Array.from({ length: CN }, (_, i) => 7.238 + (8.165 - 7.238) * (i / (CN - 1)));
      const cageLine = (line: THREE.Vector3[], r: number): Geo[] => (line.length > 1 ? [tube(line, r)] : []);
      const GT = 0.64, GB = -1.0;
      const inGlass = (p: THREE.Vector3) => p.y <= GT + 0.012 && p.y >= GB - 0.012;
      const meridian = (c: number, r = 0.012): Geo[] => {
        const up: THREE.Vector3[] = [];
        const dn: THREE.Vector3[] = [];
        for (const z of cz) {
          const q = ng.at(z);
          if (q[1] <= Math.abs(c) + 0.01) break;
          const a = Math.acos(Math.min(1, (Math.abs(c) / q[1]) ** 1.1));
          up.push(v(...ng.pt(z, a, 0.008, c < 0 ? -1 : 1)));
          dn.push(v(...ng.pt(z, -a, 0.008, c < 0 ? -1 : 1)));
        }
        return cageLine([...up, ...dn.reverse()].filter(inGlass), r);
      };
      const parallel = (d: number, r = 0.012): Geo[] => {
        const pts: THREE.Vector3[] = [];
        for (const z of cz) {
          const q = ng.at(z);
          const f = Math.abs(d - q[4]) / (d >= q[4] ? q[2] - q[4] : q[4] - q[3]);
          if (f >= 0.99) break;
          pts.push(v(...ng.pt(z, Math.sign(d - q[4]) * Math.asin(f ** 1.1), 0.008, 1)));
        }
        return cageLine([...pts.map((p) => p.clone().setX(-p.x)), ...pts.reverse()], r);
      };
      // Kubbenin alt kenarı sac: camın altında, kesit kesit açısı camın kenarını izleyen tek parça şerit
      const botA = (q: JetSec) => (q[3] < GB ? Math.asin(Math.min(1, ((q[4] - GB) / (q[4] - q[3])) ** 1.1)) : Math.PI / 2);
      const edgeZ = (has: (q: JetSec) => boolean) => {
        let lo = cz[0];
        let hi = cz[CN - 1];
        for (let k = 0; k < 24; k++) {
          const m = (lo + hi) / 2;
          if (has(ng.at(m))) lo = m;
          else hi = m;
        }
        return lo;
      };
      const strip = (zEnd: number, a0: (q: JetSec) => number, a1: (q: JetSec) => number, na: number): Geo => {
        const NZ = DETAIL ? 14 : 6;
        const zs = Array.from({ length: NZ + 1 }, (_, i) => cz[0] + ((zEnd - cz[0]) * i) / NZ);
        const pos: number[] = [];
        for (const z of zs) {
          const q = ng.at(z);
          const lo = a0(q);
          const hi = a1(q);
          for (let j = 0; j <= na; j++) pos.push(...ng.pt(z, lo + ((hi - lo) * j) / na, 0.006));
        }
        const idx: number[] = [];
        for (let i = 0; i + 1 < zs.length; i++) {
          for (let j = 0; j < na; j++) {
            const a = i * (na + 1) + j;
            const b = a + na + 1;
            idx.push(a, a + 1, b, a + 1, b + 1, b);
          }
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setIndex(idx);
        g.computeVertexNormals();
        return g;
      };
      const band = (hull: JetHull, p: number) => (z: number, half: number): Geo => {
        const q = hull.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.014, q[2] + 0.014, q[3] - 0.014, q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], p, false).geo(10), 'dark');
      };
      const nmg = v(...ng.pt(7.99, 1.05, 0.01, -1));
      const cage: Geo[] = [
        ...(DETAIL ? [0.2, -0.2, 0.58, -0.58, 0.74, -0.74] : []).flatMap((c) => meridian(c)),
        ...[0, 0.4, -0.4].flatMap((c) => meridian(c, 0.018)),
        ...(DETAIL ? [0.39, -0.11, -0.32, -0.51, -0.7] : [-0.11, -0.51]).flatMap((d) => parallel(d)),
        ...[0.1, -0.86].flatMap((d) => parallel(d, 0.018)),
        ...parallel(GB, 0.022),
        strip(edgeZ((q) => q[3] < GB), (q) => Math.PI + botA(q), (q) => 2 * Math.PI - botA(q), DETAIL ? 12 : 5),
        band(ng, 2.2)(7.25, 0.03),
        ...(DETAIL ? [7.62, 7.94].map((z) => band(ng, 2.2)(z, 0.01)) : []),
        // MG 81 küre yuvası: kubbenin sağ üstünde
        tag(new THREE.SphereGeometry(0.075, sg(8), sg(6)).translate(nmg.x, nmg.y, nmg.z), 'dark'),
        tag(rod(nmg, nmg.clone().add(v(0, -0.04, 0.5)), 0.013, 5), 'dark'),
      ];
      // Gövde yanında ve tavanda çerçeveli cam: koyu iç, cam, dört kenarda çerçeve
      const pane = (hull: JetHull, s: number, z0: number, z1: number, a0: number, a1: number, r = 0.016): Geo[] => {
        const am = (a0 + a1) / 2;
        const P = (z: number, a: number) => v(...hull.pt(z, a, 0.008, s));
        return [
          tag(hull.patch(s, z0, z1, a0, a1, 0.004), 'dark'),
          tag(hull.patch(s, z0, z1, a0, a1, 0.01), 'glass'),
          // Düşük ayrıntıda (uzaktan) çerçeve görünmez
          ...(DETAIL ? [tube([P(z0, a0), P(z0, am), P(z0, a1), P(z1, a1), P(z1, am), P(z1, a0)], r, true)] : []),
        ];
      };
      // Kokpit: yanlarda üst sırada basık, alt sırada büyük ikişer panel; tavanda üç sıra üçer panel
      const ZC = [[7.215, 6.89], [6.765, 6.41]];
      const sideRows = [[hy(6.8, 0.345), hy(6.8, 0.539)], [hy(6.8, -0.106), hy(6.8, 0.281)]];
      const roofA0 = hy(6.8, 0.6);
      const roofCols = [0, 1, 2].map((i) => [roofA0 + ((Math.PI - 2 * roofA0) * i) / 3, roofA0 + ((Math.PI - 2 * roofA0) * (i + 1)) / 3]);
      const cockpit: Geo[] = [
        ...[1, -1].flatMap((s) => ZC.flatMap(([z0, z1]) => sideRows.flatMap(([a0, a1]) => pane(H, s, z0, z1, a0, a1)))),
        ...[...ZC, [6.35, 5.98]].flatMap(([z0, z1]) => roofCols.flatMap(([a0, a1]) => pane(H, 1, z0, z1, a0, a1, 0.014))),
        // Kokpitin arkasında yanda tek kare pencere
        ...[1, -1].flatMap((s) => pane(H, s, 5.97, 5.69, hy(5.83, -0.04), hy(5.83, 0.28))),
      ];
      // FDL 131Z'nin nişan kubbesi: kokpit tavanının sağında basık cam kubbe, kaburgalı
      const SX = -0.27, SZ = 5.56, SR = 0.38, SSY = 0.62;
      const SY = H.topY(SZ, SX) - 0.04;
      const sightPt = (th: number, ph: number) => v(SX + SR * Math.sin(th) * Math.cos(ph), SY + SR * SSY * Math.cos(th), SZ + SR * Math.sin(th) * Math.sin(ph));
      const sight: Geo[] = [
        tag(new THREE.SphereGeometry(SR, sg(12), DETAIL ? 7 : 4, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, SSY, 1).translate(SX, SY, SZ), 'glass'),
        tag(new THREE.TorusGeometry(SR + 0.01, 0.028, 4, sg(16)).rotateX(Math.PI / 2).translate(SX, SY + 0.01, SZ), 'dark'),
        new THREE.CylinderGeometry(SR + 0.01, SR + 0.05, 0.22, sg(16), 1, true).translate(SX, SY - 0.11, SZ),
        ...(DETAIL ? [0, Math.PI / 3, (2 * Math.PI) / 3] : []).map((ph) => tube([-1.5, -0.9, -0.3, 0.3, 0.9, 1.5].map((t) => sightPt(t, ph)), 0.011)),
      ];
      // FDL 131Z: alçak sac kubbe, ön yüzünde yarık, çift MG 131 öne bakar (uzaktan kumandalı)
      const FZ = 1.995, FY = 0.7;
      const fdl: Geo[] = [
        new THREE.SphereGeometry(0.42, sg(12), sg(6), 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.55, 1).translate(0, FY, FZ),
        tag(new THREE.TorusGeometry(0.43, 0.03, 4, sg(16)).rotateX(Math.PI / 2).translate(0, FY + 0.01, FZ), 'dark'),
        tag(new THREE.BoxGeometry(0.26, 0.09, 0.08).translate(0, FY + 0.1, FZ + 0.37), 'dark'),
        ...[0.07, -0.07].map((x) => tag(rod(v(x, FY + 0.1, FZ + 0.3), v(x, FY + 0.12, FZ + 1.15), 0.017, 5), 'dark')),
      ];
      // HDL 131: arka sırtta camlı kubbe, kaburgalı; MG 131 geriye bakar
      const TZ = -3.8, TY = 0.8, TRAD = 0.44, TSY = 0.73;
      const domePt = (th: number, ph: number) => v(TRAD * Math.sin(th) * Math.cos(ph), TY + TRAD * TSY * Math.cos(th), TZ + TRAD * Math.sin(th) * Math.sin(ph));
      const hdl: Geo[] = [
        ...turretDome(TY, TZ, TRAD, TSY, [0, 1.02, -4.95], 0),
        // Kubbenin altında gövdeye oturan halka kaporta
        new THREE.CylinderGeometry(TRAD + 0.02, TRAD + 0.06, 0.2, sg(16), 1, true).translate(0, TY - 0.1, TZ),
        tag(new THREE.TorusGeometry(TRAD + 0.012, 0.035, 4, sg(18)).rotateX(Math.PI / 2).translate(0, TY, TZ), 'dark'),
        ...(DETAIL ? [0, Math.PI / 4, Math.PI / 2, (3 * Math.PI) / 4] : [0, Math.PI / 2]).map((ph) => tube([-1.55, -1.0, -0.5, 0, 0.5, 1.0, 1.55].map((t) => domePt(t, ph)), 0.012)),
      ];
      // Kuyruk nişancısı: gövde ucunda üstü kabarık camlı yer (alt yarısı sac), sık çerçeve; MG 151 geriye
      const TG = new JetHull([[-12.776, 0.419, 0.586, -0.406, 0.1], [-13.1, 0.39, 0.68, -0.33, 0.14], [-13.4, 0.355, 0.68, -0.27, 0.17], [-13.62, 0.29, 0.58, -0.21, 0.18], [-13.75, 0.17, 0.44, -0.12, 0.16], [-13.8, 0.05, 0.3, 0, 0.15]], 2.3);
      const tgBand = band(TG, 2.3);
      const tail: Geo[] = [
        tag(TG.geo(14, [false, true]), 'glass'),
        TG.patch(1, -12.77, -13.76, -Math.PI + 0.25, -0.25, 0.006),
        ...[-12.79, -13.1, -13.4, -13.62].map((z) => tgBand(z, 0.025)),
        ...(DETAIL ? [0.3, 0.75, 1.2] : [0.7]).flatMap((a) => [1, -1].map((sd) => tube([-12.79, -13.25, -13.7].map((z) => v(...TG.pt(z, a, 0.008, sd))), 0.014))),
        tube([-12.79, -13.25, -13.7].map((z) => v(...TG.pt(z, Math.PI / 2, 0.008))), 0.018),
        tag(rod(v(0, 0.15, -13.7), v(0, 0.16, -14.42), 0.022, 5), 'dark'),
      ];
      // Gövde yüzeyine oturan oval pencere: (z, halka açısı) düzleminde elips
      const oval = (hull: JetHull, s: number, zc: number, hz: number, ac: number, ha: number, off: number, n = 14): Geo => {
        const P = (k: number, t: number) => v(...hull.pt(zc + hz * k * Math.cos(t), ac + ha * k * Math.sin(t), off, s));
        const out = v(s, 0, 0);
        const pos: number[] = [];
        const tri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3) => {
          const nn = b.clone().sub(a).cross(c.clone().sub(a));
          for (const p of nn.dot(out) < 0 ? [a, c, b] : [a, b, c]) pos.push(p.x, p.y, p.z);
        };
        const c = P(0, 0);
        for (let i = 0; i < n; i++) {
          const t0 = (i / n) * Math.PI * 2, t1 = ((i + 1) / n) * Math.PI * 2;
          const a0 = P(0.6, t0), a1 = P(0.6, t1), b0 = P(1, t0), b1 = P(1, t1);
          tri(c, a0, a1);
          tri(a0, b0, b1);
          tri(a0, b1, a1);
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        return toCreasedNormals(g, Math.PI / 3);
      };
      // Bola: arkasında iki yanda nişancı penceresi, üst kenarında üç küçük pencere; önde MG 151, arkada MG 131
      const bola: Geo[] = [
        BO.geo(10, [true, false]),
        ...[1, -1].flatMap((s) => [
          ...pane(BO, s, 5.42, 5.05, -0.55, -0.05, 0.014),
          ...(DETAIL ? [6.38, 5.9, 5.58] : [5.9]).map((z) => tag(oval(H, s, z, 0.1, hy(z, -0.88), 0.07, 0.006, 10), 'dark')),
        ]),
        tag(rod(v(0, -1.42, 6.9), v(0, -1.47, 7.75), 0.022, 5), 'dark'),
        tag(new THREE.BoxGeometry(0.14, 0.12, 0.1).translate(0, -1.42, 7.0), 'dark'),
        tag(rod(v(0, -1.42, 4.8), v(0, -1.72, 4.2), 0.017, 5), 'dark'),
      ];
      // Bomba bölmesi: kanadın önünden arkasına uzun; iki kapak yan kenarlarından menteşeli, açılınca koyu bölme görünür
      const BZ0 = 4.3;
      const BZ1 = -2.99;
      const BA = 0.45;
      const BOT = -Math.PI / 2;
      const bay: Geo[] = [
        tag(H.patch(1, BZ0, BZ1, BOT - BA, BOT + BA, 0.004), 'dark'),
        ...[1, -1].flatMap((sd) => {
          const a0 = sd > 0 ? BOT : BOT - BA;
          const a1 = sd > 0 ? BOT + BA : BOT;
          const hp = H.pt((BZ0 + BZ1) / 2, sd > 0 ? a1 : a0, 0.01, 1);
          return joint(sd > 0 ? 'bayL' : 'bayR', [hp[0], hp[1], (BZ0 + BZ1) / 2], [H.patch(1, BZ0, BZ1, a0, a1, 0.012, -0.03)], false, [0, 0, sd]);
        }),
      ];
      // Pilot ve yanındaki nişancı; sırt ve kuyruk nişancıları
      canopySink.push({ z: 6.8, len: 0.9, h: 0.42, y: 0.15, w: 0.7, bubble: true }, { z: TZ, len: 0.7, h: 0.36, y: 0.79, w: 0.42, bubble: true, crew: true }, { z: -13.25, len: 0.7, h: 0.34, y: 0.3, w: 0.4, bubble: true, crew: true });
      return {
        solids: [
          H.geo(14, [false, false]),
          // Burun kubbesi ve kafesi; arkasında koyu bölme
          tag(ng.geo(14, [true, false]), 'glass'),
          tag(H.disc(7.2, 1, 14), 'dark'),
          ...cage,
          ...cockpit,
          ...sight,
          // Yön bulucu halkası kokpitin arkasında sırtta
          tag(new THREE.TorusGeometry(0.1, 0.014, 4, sg(10)).rotateY(Math.PI / 2).translate(0, 0.99, 4.4), 'dark'),
          tag(rod(v(0, 0.72, 4.4), v(0, 0.89, 4.4), 0.018, 4), 'dark'),
          ...fdl,
          ...hdl,
          ...tail,
          // Arka gövde yanında oval pencere ve küçük yuvarlak pencere
          ...[1, -1].flatMap((s) => [tag(oval(H, s, -8.7, 0.2, hy(-8.7, -0.35), 0.2, 0.006), 'dark'), tag(oval(H, s, -8.1, 0.08, hy(-8.1, 0.05), 0.07, 0.006, 10), 'dark')]),
          ...bola,
          ...bay,
          // Anten direği kanadın arkasında, teli dikey kuyruğa
          mastRod(0.767, -1.46, 1.65, -1.55, 0.022),
          tag(rod(v(0, 1.65, -1.55), v(0, 3.33, -10.66), 0.004, 3), 'dark'),
          ...podAt(3.62),
          ...podAt(-3.62),
          ...planWing(WL, { xh: 0.72, span: [9.8, 14.99] }),
          ...rowFlap(WR, 0.95, 5.0, 0.73),
          ...rowFlap(WR, 5.2, 9.7, 0.72, 'flapD'),
          ...planWing(TL, { xh: 0.64, span: [0.84, 4.58], name: 'elevator' }),
          ...hingedFin(H, [[0.715,-9.58],[0.819,-9.631],[1.076,-9.733],[1.721,-10.002],[2.365,-10.257],[3.01,-10.526],[3.396,-10.718],[3.654,-11.025],[3.783,-11.268],[3.899,-11.613],[3.93,-11.69]], [[0.8,-11.75],[0.819,-13.083],[1.076,-13.224],[1.721,-13.301],[2.365,-13.25],[3.01,-13.198],[3.396,-13.109],[3.654,-12.917],[3.783,-12.725],[3.912,-12.316],[3.935,-11.95],[3.94,-11.73]], -11.715, 0.32, 0.1),
          ...retractTailWheel(-11.216, -0.883, 0.3, 0.16, -0.55, -10.8),
        ],
        props: [{ z: 3.619, x: NX, y: 0, r: 2.03, blades: 4 }, { z: 3.619, x: -NX, y: 0, r: 2.03, blades: 4 }],
        markZ: -7.3,
        markY: -0.15,
        markR: 0.6,
        soot: [[4.27, 0.3, 1.9, 2.4], [2.97, 0.3, 1.9, 2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [15.71, 0.64, 0.15], kind: 'red' },
          { p: [-15.71, 0.64, 0.15], kind: 'green' },
          { p: [0, 0.45, -13.8], kind: 'white' },
        ],
      };
    }
    case 'me410': {
      // Messerschmitt Me 410 A-1 Hornisse: charner1963'ün yan görünüş çiziminden (Commons “Messerschmitt Me 410.svg”, CC0; boy
      // 12,48 m, ~440 px/m) ve The PIPE'ın Me 210 / Me 410 kanat planı karşılaştırmasından (Commons, CC BY-SA 3.0; açıklık
      // 16,35 m, ~61 px/m); ayrıntıların yeri için başka bir oyunun ekran görüntüleri. Kısa burun, uzun çerçeveli kapak (önde
      // pilot, arkada geriye bakan nişancı ve barbetlerin nişangâhı), sırtı düz ve uzun arka gövde. Gövdenin iki yanında
      // uzaktan kumandalı FDSL 131 barbetleri: dönen yuvarlak levha, üstünde gövdeden taşan kabarcık ve geriye bakan MG 131.
      // DB 603A (ters V12) uzun nasellerde: iki yanda altışar egzoz ağzı, dış yanda kompresör alığı, altta yağ soğutucusunun
      // çene kaportası; kanat altında naselin iki yanında soğutucu tekneleri. Ana takım (çatallı bacak, V destek) nasele
      // geriye, kuyruk tekeri gövdeye toplanır; burnun altında iki kapaklı bomba bölmesi. Kanat 3,5° dihedralli (önden
      // görüntüden tahmin): dışta kanatçık, içte flap.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const H = new JetHull([[2.5,0.06,0.26,0.0,0.13],[2.47,0.19,0.4,-0.15,0.13],[2.42,0.25,0.48,-0.24,0.13],[2.34,0.3,0.57,-0.29,0.15],[2.18,0.344,0.74,-0.32,0.2],[2.02,0.4,0.86,-0.325,0.27],[1.85,0.443,0.97,-0.325,0.36],[1.72,0.46,1.03,-0.326,0.45],[1.52,0.475,1.04,-0.327,0.56],[1.2,0.525,1.04,-0.329,0.65],[0.87,0.557,1.04,-0.331,0.7],[-0.8,0.55,1.04,-0.327,0.7],[-1.4,0.545,1.04,-0.3,0.68],[-1.62,0.543,1.12,-0.29,0.65],[-1.85,0.54,1.245,-0.28,0.62],[-2.4,0.52,1.235,-0.24,0.6],[-3.0,0.467,1.22,-0.18,0.58],[-4.0,0.426,1.2,-0.066,0.6],[-5.0,0.36,1.175,0.043,0.63],[-6.0,0.315,1.15,0.157,0.68],[-7.0,0.23,1.13,0.28,0.73],[-7.6,0.2,1.1,0.37,0.76],[-8.2,0.17,1.05,0.42,0.78],[-8.8,0.12,0.97,0.53,0.78],[-9.15,0.05,0.88,0.66,0.78],[-9.25,0.01,0.82,0.74,0.78]] as JetSec[], 2.3, true, 2.6);
      // Kanat: kökte %15,5, uca doğru %10 kalın; uç yuvarlak
      const WR = [[0.557,0.2,0.836,3.31,0.513],[1.21,0.24,0.82,3.197,0.481],[1.87,0.28,0.743,2.97,0.432],[2.51,0.32,0.669,2.756,0.388],[3.18,0.361,0.59,2.54,0.346],[3.51,0.381,0.607,2.525,0.338],[4.33,0.431,0.475,2.213,0.283],[4.82,0.461,0.426,2.016,0.25],[5.15,0.481,0.41,1.918,0.234],[5.48,0.501,0.377,1.82,0.217],[5.97,0.531,0.311,1.672,0.194],[6.46,0.561,0.279,1.525,0.171],[6.79,0.581,0.246,1.36,0.15],[7.11,0.601,0.213,1.246,0.134],[7.44,0.621,0.18,1.148,0.121],[7.61,0.632,0.18,1.098,0.114],[7.77,0.641,0.148,0.967,0.1],[7.93,0.651,0.082,0.803,0.082],[8.02,0.657,0.033,0.689,0.07],[8.1,0.662,-0.049,0.508,0.051],[8.18,0.667,-0.23,0.148,0.02]] as WingRow[];
      // Yatay kuyruk: dihedralsiz, açıklık 5,8 m, uç yuvarlak
      const TR = [[0.39,0.9,-7.443,1.475,0.16],[0.72,0.9,-7.49,1.475,0.15],[1.21,0.9,-7.574,1.344,0.14],[1.54,0.9,-7.64,1.262,0.13],[1.87,0.9,-7.689,1.164,0.12],[2.2,0.9,-7.754,1.049,0.11],[2.52,0.9,-7.803,0.951,0.1],[2.69,0.9,-7.885,0.77,0.085],[2.77,0.9,-7.951,0.623,0.07],[2.82,0.9,-8.0,0.541,0.06],[2.85,0.9,-8.082,0.377,0.045],[2.885,0.9,-8.197,0.131,0.02]] as WingRow[];
      // DB 603 naseli: göbeğin arkasından kanadın önüne kalın, arkası kanadın altında incelir
      const NR = [[2.68,0.38,0.386,-0.382,0],[2.62,0.4,0.405,-0.395,0],[2.53,0.425,0.439,-0.418,0],[2.42,0.44,0.473,-0.445,0],[2.3,0.45,0.502,-0.468,0],[2.08,0.462,0.55,-0.505,0],[1.85,0.467,0.582,-0.53,0],[1.4,0.467,0.623,-0.559,0],[0.94,0.462,0.63,-0.561,0],[0.49,0.45,0.607,-0.541,0],[0.03,0.44,0.545,-0.495,0],[-0.42,0.38,0.4,-0.418,0],[-0.88,0.22,0.214,-0.298,0],[-1.1,0.1,-0.03,-0.2,-0.12],[-1.15,0.03,-0.14,-0.175,-0.16]] as JetSec[];
      // Ayrıntılıda satırlar planWing'de dörde katlanır: sık satırların bir kısmı yeter
      const WL = WR.filter((_, i) => !(DETAIL ? [1, 8, 10, 12, 15, 18] : [1, 2, 5, 8, 10, 12, 13, 15, 17, 18]).includes(i));
      const TL = TR.filter((_, i) => !(DETAIL ? [1, 3, 7, 9] : [1, 3, 4, 6, 7, 9]).includes(i));
      const pod = new JetHull(NR, 2.2);
      // Yağ soğutucusunun çene kaportası (önünde koyu ağız) ve dış yandaki kompresör alığı
      const chin = new JetHull([[1.78,0.15,-0.46,-0.6,-0.53],[1.7,0.17,-0.45,-0.63,-0.54],[1.5,0.18,-0.45,-0.65,-0.55],[1.25,0.18,-0.45,-0.66,-0.55],[1.05,0.12,-0.45,-0.61,-0.53],[0.97,0.03,-0.45,-0.55,-0.5]], 2.4, false);
      const scoop = new JetHull([[2.39,0.065,-0.335,-0.425,-0.38],[2.3,0.08,-0.32,-0.44,-0.38],[2.1,0.08,-0.32,-0.44,-0.38],[1.96,0.06,-0.335,-0.425,-0.38],[1.89,0.02,-0.365,-0.395,-0.38]], 2.2, false);
      const podAt = (x: number): Geo[] => {
        const out = Math.sign(x);
        return [
          pod.geo(12, [false, true]).translate(x, 0, 0),
          spinnerRows([[3.21, 0], [3.18, 0.1], [3.1, 0.2], [2.98, 0.29], [2.84, 0.355], [2.68, 0.385]], 0, x),
          // Egzoz: iki yanda altışar kısa ağız, eksenin hemen altında (ters V12: silindir sıraları altta)
          ...[1, -1].flatMap((sd) => (DETAIL ? [2.05, 1.86, 1.67, 1.48, 1.29, 1.1] : [1.86, 1.29]).map((z) => {
            const p = v(...pod.pt(z, -0.15, -0.01, sd));
            p.x += x;
            return tag(rod(p, p.clone().add(v(sd * 0.075, -0.012, -0.08)), 0.03, 5), 'dark');
          })),
          chin.geo(10, [false, true]).translate(x, 0, 0),
          radFace(chin.disc(1.76, 1, 10).translate(x, 0, 0), 0.06, 0.05),
          scoop.geo(8, [false, true]).translate(x + out * 0.3, 0, 0),
          tag(scoop.disc(2.37, 1, 8).translate(x + out * 0.3, 0, 0), 'dark'),
          // Teker yuvası (kapakların arasında)
          tag(pod.patch(1, 0.6, -0.8, -Math.PI / 2 - 0.45, -Math.PI / 2 + 0.45, 0.004).translate(x, 0, 0), 'dark'),
        ];
      };
      // Kanadın alt yüzü (satırdaki profilden): soğutucu teknelerinin yeri
      const lowY = (s: number, z: number) => {
        const r = rowAt(WR, s);
        const k = Math.min(1, Math.max(0, (r[2] - z) / r[3]));
        return r[1] - r[4] * nacaT(k) + r[4] * 0.12 * Math.sin(Math.PI * k);
      };
      // Soğutucu teknesi: naselin iki yanında kanadın altında; önde koyu petek, arkası kapakla incelir
      const radiator = (s: number, hw: number): Geo[] => {
        const rows = ([[-0.5, 0.22], [-0.62, 0.26], [-1.25, 0.27], [-1.62, 0.2], [-1.8, 0.1]] as [number, number][]).map(([z, d]): JetSec => {
          const y = lowY(s, z);
          return [z, hw, y + 0.08, y - d, y - d * 0.5];
        });
        const rh = new JetHull(rows, 4, false);
        return [1, -1].flatMap((sd) => [
          underPaint(rh.geo(8, [false, true])).translate(sd * s, 0, 0),
          radFace(rh.disc(-0.6, 1, 8).translate(sd * s, 0, 0), 0.06, 0.05),
        ]);
      };
      // FDSL 131 barbetleri: gövde yanında dönen levha (kenarı ince çizgi), üstünde gövdeden ~15 cm taşan kabarcık, geriye MG 131
      const barb = new JetHull([[-2.55,0.02,0.46,0.38,0.42],[-2.62,0.1,0.55,0.29,0.42],[-2.75,0.15,0.59,0.25,0.42],[-3.0,0.16,0.6,0.24,0.42],[-3.25,0.13,0.57,0.27,0.42],[-3.45,0.06,0.5,0.34,0.42],[-3.53,0.01,0.44,0.4,0.42]] as JetSec[], 2.2);
      const RN = DETAIL ? 20 : 10;
      const barbettes = [1, -1].flatMap((sd) => {
        const xs = H.sideX(-3.0, 0.42);
        const ring = Array.from({ length: RN }, (_, i) => {
          const a = (i / RN) * Math.PI * 2;
          const z = -2.88 + Math.cos(a) * 0.34;
          const y = 0.42 + Math.sin(a) * 0.34;
          return v(sd * (H.sideX(z, y) + 0.004), y, z);
        });
        return [
          barb.geo(10).translate(sd * (xs - 0.01), 0, 0),
          polyTube(ring, 0.009, true),
          tag(rod(v(sd * (xs + 0.07), 0.42, -3.2), v(sd * (xs + 0.07), 0.42, -3.5), 0.032, 6), 'dark'),
          tag(rod(v(sd * (xs + 0.07), 0.42, -3.5), v(sd * (xs + 0.075), 0.42, -3.86), 0.016, 5), 'dark'),
        ];
      });
      // Bomba bölmesi: burnun altında; iki kapak yan kenarlarından menteşeli
      const BZ0 = 1.45;
      const BZ1 = -0.55;
      const BA = 0.5;
      const BOT = -Math.PI / 2;
      const bay: Geo[] = [
        tag(H.patch(1, BZ0, BZ1, BOT - BA, BOT + BA, 0.004), 'dark'),
        ...[1, -1].flatMap((sd) => {
          const a0 = sd > 0 ? BOT : BOT - BA;
          const a1 = sd > 0 ? BOT + BA : BOT;
          const hp = H.pt((BZ0 + BZ1) / 2, sd > 0 ? a1 : a0, 0.01, 1);
          return joint(sd > 0 ? 'bayL' : 'bayR', [hp[0], hp[1], (BZ0 + BZ1) / 2], [H.patch(1, BZ0, BZ1, a0, a1, 0.012, -0.03)], false, [0, 0, sd]);
        }),
      ];
      // Kapak camı (tepesindeki boyuna çerçeve camın yüzeyini izler)
      const GLASS: JetSec[] = [[1.17, 0.44, 1.44, 0.7, 1.0], [0.94, 0.45, 1.48, 0.7, 1.0], [0.49, 0.455, 1.516, 0.7, 1.0], [0.03, 0.455, 1.507, 0.7, 1.0], [-0.42, 0.45, 1.47, 0.7, 1.0], [-0.875, 0.44, 1.414, 0.7, 1.0], [-1.33, 0.4, 1.339, 0.75, 1.01], [-1.557, 0.36, 1.295, 0.8, 1.03], [-1.75, 0.31, 1.265, 0.85, 1.06]];
      const gh = new JetHull(GLASS, 2.6);
      // Nişancı kapağın arka yarısında geriye bakar
      canopySink.push({ z: -0.95, len: 0.8, h: 0.34, y: 1.02, w: 0.34, bubble: true, crew: true });
      return {
        solids: [
          H.geo(14, [true, true]),
          // Kokpit içi (camdan koyu görünür)
          tag(H.patch(1, 1.75, -1.7, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[1.8, 0.38, 1.035, 0.7, 0.98], [1.4, 0.43, 1.345, 0.7, 1.0], [1.17, 0.44, 1.44, 0.7, 1.0]],
            glass: GLASS,
            aft: [[-1.74, 0.31, 1.266, 0.85, 1.06], [-1.86, 0.25, 1.25, 0.9, 1.09]],
            frames: [1.15, 0.46, 0.02, -0.68, -1.55],
            posts: [[0.2, 1.05, 1.78], [0.27, 1.41, 1.2]],
            pilot: { z: 0.7, len: 1.0, h: 0.36, y: 1.02, w: 0.34 },
            p: 2.6,
            rails: [0.04, 0.74],
          }),
          // Kapağın tepesinde boyuna çerçeve
          polyTube([1.15, 0.94, 0.7, 0.46, 0.25, 0.02, -0.3, -0.68].map((z) => v(0, gh.at(z)[2] + 0.008, z)), 0.012),
          // Revi nişangâhı ve nişancının barbet nişangâhı
          tag(new THREE.BoxGeometry(0.08, 0.1, 0.1).translate(0, 1.2, 1.22), 'dark'),
          tag(rod(v(0, 1.0, -0.82), v(0, 1.2, -0.9), 0.02, 5), 'dark'),
          tag(new THREE.BoxGeometry(0.1, 0.12, 0.22).translate(0, 1.25, -0.95), 'dark'),
          // Burunda iki MG 17, altında iki MG 151/20 ağzı
          ...[1, -1].flatMap((sd) => [portAt(sd * H.sideX(2.36, 0.3), 0.3, 2.36, 0.025, 0.08), portAt(sd * H.sideX(2.2, -0.2), -0.2, 2.2, 0.03, 0.11)]),
          ...bay,
          ...barbettes,
          // Anten direği kapağın tepesinde, teli dikey kuyruğa; gövde sırtından inen ikinci tel
          tag(rod(v(0, 1.48, 0.1), v(0, 2.24, 0.06), 0.02, 5), 'dark'),
          tag(rod(v(0, 2.24, 0.06), v(0, 2.59, -7.24), 0.004, 3), 'dark'),
          tag(rod(v(0, 1.2, -4.0), v(0, 2.57, -7.15), 0.004, 3), 'dark'),
          ...podAt(2.51),
          ...podAt(-2.51),
          ...radiator(1.72, 0.3),
          ...radiator(3.35, 0.34),
          ...planWing(WL, { xh: 0.72, span: [4.6, 7.7] }),
          ...rowFlap(WR, 0.6, 4.5, 0.74),
          ...planWing(TL, { xh: 0.64, span: [0.39, 2.82], name: 'elevator' }),
          ...hingedFin(H, [[1.14,-7.05],[1.33,-7.11],[1.925,-7.34],[2.51,-7.57],[2.99,-7.8],[3.14,-8.03],[3.19,-8.2]], [[1.19,-8.25],[1.19,-9.18],[2.11,-8.97],[2.92,-8.74],[3.11,-8.51],[3.19,-8.32],[3.195,-8.24]], -8.22, 0.22, 0.07),
          ...retractTailWheel(-7.48, -0.04, 0.236, 0.11, 0.3, -7.15),
        ],
        props: [{ z: 2.78, x: 2.51, y: 0, r: 1.7, blades: 3 }, { z: 2.78, x: -2.51, y: 0, r: 1.7, blades: 3 }],
        markZ: -5.0,
        markY: 0.64,
        markR: 0.42,
        soot: [[2.96, -0.1, 1.05, 2.0], [2.06, -0.1, 1.05, 2.0]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [8.16, 0.667, -0.3], kind: 'red' },
          { p: [-8.16, 0.667, -0.3], kind: 'green' },
          { p: [0, 0.8, -9.25], kind: 'white' },
        ],
      };
    }
    case 'ki67': {
      // Mitsubishi Ki-67-I Hiryū (Tip 4 ağır bombardıman uçağı). Kamuya açık üç görünüş çizimi yok: belgelenmiş ölçüler (açıklık
      // 22,5 m, boy 18,7 m, kanat alanı 65,85 m²) ve üstten, önden, arkadan, iki yandan görüntülerin oranları (yandan görünüşler
      // perspektif düzeltmesiyle). Uzun, ince gövde: önde kafes çerçeveli kubbe cam burun ve tüfeği, sık çerçeveli kokpit, arkasında
      // anten direği, gözlem kubbesi ve telsiz yön bulma kabı; sırtta 20 mm Ho-5 tareti, yanlarda kabarcık pencereli nişancılar,
      // kuyrukta çerçeveli taret. Orta kanat: düz hücum kenarı, sivrilen firar kenarı, 4,8° dihedral. Ha-104 motorları kanadın önüne
      // uzanan yuvarlak nasellerde, dört palalı pervane; ana takım nasellere geriye toplanır (açıkken iki kapak sarkar), kuyruk tekeri
      // gövdenin altında, kuyruğun epey önünde, toplanır.
      const H = new JetHull([[4.35,0.71,0.66,-0.71,-0.02],[3.95,0.75,0.76,-0.82,-0.05],[3.4,0.78,0.86,-0.92,-0.07],[2.75,0.8,0.88,-0.98,-0.08],[2.5,0.82,1.08,-1,-0.08],[1.5,0.85,1.12,-1.02,-0.06],[0.3,0.87,1.12,-1.02,-0.05],[-1.7,0.86,0.97,-0.96,-0.05],[-2.7,0.85,0.88,-0.9,-0.05],[-5.2,0.8,0.79,-0.85,-0.04],[-6.7,0.77,0.76,-0.84,-0.04],[-8.2,0.72,0.7,-0.78,-0.04],[-10.4,0.6,0.6,-0.67,-0.03],[-11.2,0.55,0.57,-0.6,-0.02],[-11.66,0.53,0.55,-0.56,-0.01]] as JetSec[], 2.2, true, 2.1);
      // Kanat: kök gövdenin ortasında, 4,8° dihedral; hücum kenarı neredeyse düz, firar kenarı sivrilir; uç yuvarlak
      const WR = [[0.6,-0.02,1.07,4.07,0.64],[2.8,0.165,1.045,3.55,0.53],[4.2,0.282,1.03,3.23,0.46],[5.6,0.4,1.01,2.9,0.39],[6.25,0.455,1,2.74,0.36],[7.6,0.568,0.985,2.39,0.3],[9,0.686,0.97,2.02,0.23],[10.85,0.841,0.95,1.53,0.14],[11.1,0.862,0.86,1.28,0.1],[11.25,0.875,0.62,0.55,0.04]] as WingRow[];
      // Yatay kuyruk: açıklık 9,9 m, gövdenin ortasının üstünde, dihedralsiz; uç yuvarlak
      const TR = [[0.5,0.35,-9.2,2.4,0.3],[1.5,0.35,-9.45,2.05,0.26],[2.5,0.35,-9.71,1.69,0.21],[3.5,0.35,-9.97,1.33,0.16],[4.3,0.35,-10.18,1.03,0.12],[4.68,0.35,-10.29,0.88,0.1],[4.87,0.35,-10.42,0.62,0.07],[4.95,0.35,-10.58,0.26,0.03]] as WingRow[];
      // Burun kubbesi (cam): önden yuvarlak, üstten küt
      const NOSE: JetSec[] = [[5.8,0.03,-0.02,-0.08,-0.05],[5.7,0.33,0.26,-0.33,-0.04],[5.55,0.48,0.39,-0.46,-0.03],[5.3,0.6,0.5,-0.56,-0.03],[5,0.66,0.57,-0.63,-0.02],[4.6,0.7,0.63,-0.68,-0.02],[4.35,0.71,0.66,-0.71,-0.02]];
      const NZ = [5.8, 5.7, 5.55, 5.3, 5, 4.6, 4.35];
      const NR = [[2.36,0.64,0.64,-0.64,0],[2.2,0.71,0.71,-0.71,0],[1.9,0.745,0.745,-0.745,0],[1.55,0.755,0.755,-0.755,0],[0.3,0.7,0.66,-0.76,-0.02],[-0.5,0.62,0.55,-0.74,-0.05],[-1.2,0.5,0.42,-0.68,-0.08],[-2.2,0.22,0.24,-0.42,-0.1],[-2.45,0.04,0.16,-0.2,-0.05]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const NX = 2.8;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 2 && i !== 5 && i !== 8);
      const pod = new JetHull(NR, 2.2);
      const podAt = (s: number): Geo[] => {
        const x = s * NX;
        return [
          pod.geo(12, [false, true]).translate(x, 0, 0),
          // Kaporta ağzı: içte koyu boru, dipte motor yüzü ve ön sıranın dokuz silindiri (Ha-104: 18 silindir, iki sıra)
          tag(new JetHull([[2.36, 0.58, 0.58, -0.58, 0], [2.24, 0.57, 0.57, -0.57, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark'),
          tag(pod.disc(2.36, 1, 14).translate(x, 0, -0.14), 'dark'),
          ...(DETAIL ? Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2 + 0.17;
            return tag(new THREE.BoxGeometry(0.12, 0.12, 0.1).rotateZ(a).translate(x + Math.cos(a) * 0.43, Math.sin(a) * 0.43, 2.28), 'dark');
          }) : []),
          spinnerRows([[3.36, 0], [3.28, 0.11], [3.15, 0.2], [3.0, 0.26], [2.8, 0.3], [2.6, 0.31], [2.42, 0.31]], 0, x),
          // Kaportanın arka kenarı (soğutma kapakları)
          ...(DETAIL ? [tag(new JetHull([[1.57, 0.765, 0.765, -0.765, 0], [1.52, 0.766, 0.766, -0.766, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark')] : []),
          // Egzoz: soğutma kapaklarının arkasında iki yanda ikişer kısa ağız, dışa ve geriye açılır
          ...[1, -1].flatMap((sd) => (DETAIL ? [0.3, -0.3] : [0]).map((a) => {
            const p = v(...pod.pt(1.45, a, -0.01, sd));
            p.x += x;
            const q = p.clone().add(v(sd * Math.cos(a) * 0.08, Math.sin(a) * 0.08, -0.2));
            return tag(rod(p, q, 0.035, 5), 'dark');
          })),
        ];
      };
      // Burun: kubbenin her yeri cam ama sık kafes; üstte arkaya uzanan boyalı şerit, ucunda 12,7 mm tüfek
      const ng = new JetHull(NOSE, 2.2);
      const ribA = DETAIL ? [0.35, 0.85, 1.25, -0.35, -0.85, -1.25] : [0.6, -0.6];
      const noseRibs: Geo[] = ribA.flatMap((a) => [1, -1].flatMap((sd) => NZ.slice(2).map((z, i) => tag(rod(v(...ng.pt(NZ[i + 1], a, 0.006, sd)), v(...ng.pt(z, a, 0.006, sd)), 0.013, 4), 'dark'))));
      // Yanlarda çapraz kayıtlar (görüntülerde X deseni)
      const noseX: Geo[] = DETAIL ? [1, -1].flatMap((sd) => [[5.3, 5.0], [5.0, 4.6], [4.6, 4.35]].flatMap(([z0, z1]) => [
        tag(rod(v(...ng.pt(z0, 0.35, 0.006, sd)), v(...ng.pt(z1, -0.35, 0.006, sd)), 0.011, 4), 'dark'),
        tag(rod(v(...ng.pt(z0, -0.35, 0.006, sd)), v(...ng.pt(z1, 0.35, 0.006, sd)), 0.011, 4), 'dark'),
      ])) : [];
      // Kokpit: önde eğik ön cam, üstte düz tavan; sık çerçeve (üstten görüntüde ortada ve iki yanda boyuna kayıt, dört enine)
      const SCREEN: JetSec[] = [[3.95, 0.45, 0.76, 0.25, 0.66], [3.6, 0.6, 1.02, 0.25, 0.7]];
      const GLASS: JetSec[] = [[3.6, 0.6, 1.02, 0.25, 0.7], [3.2, 0.63, 1.06, 0.25, 0.72], [2.85, 0.64, 1.07, 0.25, 0.72], [2.62, 0.64, 1.07, 0.25, 0.72]];
      const cab = jetCanopy({
        screen: SCREEN,
        glass: GLASS,
        aft: [[2.63, 0.64, 1.07, 0.25, 0.72], [2.5, 0.66, 1.08, 0.25, 0.72]],
        frames: [],
        posts: [[0.42, 0.78, 3.95], [0.57, 1.0, 3.6]],
        pilot: { z: 3.1, len: 1.1, h: 0.4, y: 0.62, w: 0.55 },
        p: 3,
        rails: [],
      });
      const band = (hull: JetHull, p: number) => (z: number, half: number): Geo => {
        const q = hull.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.014, q[2] + 0.014, q[3], q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], p, false).geo(10), 'dark');
      };
      const gh = new JetHull(GLASS, 3);
      const cabBand = band(gh, 3);
      const cabFrames: Geo[] = [
        ...[3.6, 3.25, 2.92, 2.62].map((z) => cabBand(z, 0.032)),
        ...(DETAIL ? [3.42, 3.08, 2.77].map((z) => cabBand(z, 0.013)) : []),
        tag(rod(v(...gh.pt(3.6, Math.PI / 2, 0.008)), v(...gh.pt(2.62, Math.PI / 2, 0.008)), 0.022, 4), 'dark'),
        ...[0.5, 1.05].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...gh.pt(3.6, a, 0.008, sd)), v(...gh.pt(2.62, a, 0.008, sd)), 0.02, 4), 'dark'))),
        (() => {
          const sh = new JetHull(SCREEN, 3.2, false);
          return tag(rod(v(...sh.pt(3.95, Math.PI / 2, 0.008)), v(...sh.pt(3.6, Math.PI / 2, 0.008)), 0.02, 4), 'dark');
        })(),
      ];
      // Sırt tareti: alçak cam kubbe, tepede halka ve altı kaburga; 20 mm Ho-5 geriye bakar
      const TZ = -1.8, TY = 0.88, TRAD = 0.62, TSY = 0.48;
      const domePt = (th: number, ph: number) => v(TRAD * Math.sin(th) * Math.cos(ph), TY + TRAD * TSY * Math.cos(th), TZ + TRAD * Math.sin(th) * Math.sin(ph));
      const turretFrames: Geo[] = [
        tag(new THREE.TorusGeometry(TRAD + 0.01, 0.03, 4, sg(18)).rotateX(Math.PI / 2).translate(0, TY, TZ), 'dark'),
        ...(DETAIL ? [
          tag(new THREE.TorusGeometry(0.2, 0.018, 4, sg(12)).rotateX(Math.PI / 2).translate(0, TY + TRAD * TSY * Math.cos(0.33) + 0.005, TZ), 'dark'),
          ...Array.from({ length: 6 }, (_, k) => {
            const ph = (k / 6) * Math.PI * 2 + 0.26;
            const th = [1.55, 1.05, 0.55, 0.33];
            return th.slice(1).map((t, i) => tag(rod(domePt(th[i], ph), domePt(t, ph), 0.013, 4), 'dark'));
          }).flat(),
        ] : []),
      ];
      // Gövde yüzeyine oturan oval pencere: (z, halka açısı) düzleminde elips, yüzeyden off kadar dışarıda
      const oval = (s: number, zc: number, hz: number, ac: number, ha: number, off: number, n = 16): Geo => {
        const P = (k: number, t: number) => v(...H.pt(zc + hz * k * Math.cos(t), ac + ha * k * Math.sin(t), off, s));
        const out = v(s, 0, 0);
        const pos: number[] = [];
        const tri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3) => {
          const nn = b.clone().sub(a).cross(c.clone().sub(a));
          for (const p of nn.dot(out) < 0 ? [a, c, b] : [a, b, c]) pos.push(p.x, p.y, p.z);
        };
        const c = P(0, 0);
        for (let i = 0; i < n; i++) {
          const t0 = (i / n) * Math.PI * 2, t1 = ((i + 1) / n) * Math.PI * 2;
          const a0 = P(0.55, t0), a1 = P(0.55, t1), b0 = P(1, t0), b1 = P(1, t1);
          tri(c, a0, a1);
          tri(a0, b0, b1);
          tri(a0, b1, a1);
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        return toCreasedNormals(g, Math.PI / 3);
      };
      // Yan nişancılar: büyük oval pencere, iki dikme, arka yarısında kabarcık cam; tüfek pencerenin arkasından dışa ve geriye
      const beam = (s: number): Geo[] => [
        tag(oval(s, -5.1, 0.85, -0.21, 0.45, 0.006, DETAIL ? 18 : 10), 'dark'),
        tag(new THREE.SphereGeometry(1, sg(8), sg(6)).scale(0.16, 0.3, 0.45).translate(s * 0.73, -0.2, -5.42), 'glass'),
        ...[-4.75, -5.4].map((z) => tag(rod(v(...H.pt(z, -0.21 - 0.41, 0.012, s)), v(...H.pt(z, -0.21 + 0.41, 0.012, s)), 0.014, 4), 'dark')),
        tag(rod(v(s * 0.78, -0.16, -5.6), v(s * 1.32, -0.12, -6.12), 0.016, 5), 'dark'),
      ];
      // Kuyruk tareti: çerçeveli cam koni, ucunda açık halka ve çift 12,7 mm
      const TT: JetSec[] = [[-11.66, 0.53, 0.55, -0.56, -0.01], [-12.1, 0.52, 0.53, -0.53, 0], [-12.5, 0.5, 0.5, -0.5, 0], [-12.82, 0.47, 0.47, -0.47, 0]];
      const tt = new JetHull(TT, 2.2);
      const ttBand = band(tt, 2.2);
      const tailFrames: Geo[] = [
        ...[-11.68, -12.1, -12.5].map((z) => ttBand(z, 0.03)),
        tag(new THREE.TorusGeometry(0.47, 0.045, 5, sg(18)).translate(0, 0, -12.84), 'dark'),
        ...(DETAIL ? [0.45, 1.15, -0.45, -1.15] : [0.8, -0.8]).flatMap((a) => [1, -1].map((sd) => tag(rod(v(...tt.pt(-11.68, a, 0.008, sd)), v(...tt.pt(-12.82, a, 0.008, sd)), 0.016, 4), 'dark'))),
        tag(rod(v(...tt.pt(-11.68, Math.PI / 2, 0.008)), v(...tt.pt(-12.82, Math.PI / 2, 0.008)), 0.018, 4), 'dark'),
        ...[0.08, -0.08].map((x) => tag(rod(v(x, 0, -12.55), v(x, 0.01, -13.3), 0.016, 5), 'dark')),
      ];
      // Burun nişancısı, sırt ve kuyruk nişancıları
      canopySink.push({ z: 4.85, len: 0.8, h: 0.3, y: 0.05, w: 0.45, bubble: true, crew: true }, { z: -1.8, len: 0.8, h: 0.34, y: 0.62, w: 0.45, bubble: true, crew: true }, { z: -12.15, len: 0.7, h: 0.3, y: -0.05, w: 0.4, bubble: true, crew: true });
      return {
        solids: [
          H.geo(16, [false, false]),
          tag(ng.geo(14, [true, false]), 'glass'),
          // Burnun üst şeridi: camın üstünde boyalı, kubbenin ortasına dek
          ng.patch(1, 5.0, 4.35, Math.PI / 2 - 0.3, Math.PI / 2 + 0.3, 0.008),
          ...[5.55, 5.0, 4.38].map((z) => band(ng, 2.2)(z, 0.025)),
          ...(DETAIL ? [5.3, 4.6].map((z) => band(ng, 2.2)(z, 0.012)) : []),
          ...noseRibs,
          ...noseX,
          tag(rod(v(0, -0.06, 5.55), v(0, -0.12, 6.22), 0.016, 5), 'dark'),
          // Burnun altında anten ve pitot
          tag(rod(v(0, -0.62, 4.0), v(0, -0.9, 3.85), 0.012, 4), 'dark'),
          // Kokpit içi (camdan koyu görünür)
          tag(H.patch(1, 3.95, 2.6, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.006), 'dark'),
          ...cab,
          ...cabFrames,
          // Kokpitin arkasında yan pencereler, gözlem kubbesi, telsiz yön bulma kabı
          ...[1, -1].map((s) => tag(oval(s, 2.28, 0.12, 0.8, 0.13, 0.006, 10), 'dark')),
          tag(new THREE.SphereGeometry(1, sg(10), sg(5)).scale(0.15, 0.07, 0.26).translate(0, 1.12, 1.55), 'glass'),
          new THREE.CylinderGeometry(0.035, 0.05, 0.2, sg(6)).translate(0, 1.2, 0.8),
          new THREE.SphereGeometry(1, sg(10), sg(6)).scale(0.12, 0.1, 0.24).translate(0, 1.33, 0.78),
          // Sırt tareti
          ...turretDome(TY, TZ, TRAD, TSY, [0, 1.13, -2.9], 0),
          ...turretFrames,
          // Yan nişancılar
          ...beam(1),
          ...beam(-1),
          // Kuyruk tareti
          tag(tt.geo(12), 'glass'),
          ...tailFrames,
          // Anten direği kokpitin arkasında, teli dikey kuyruğun tepesine
          mastRod(1.1, 2.3, 1.85, 2.05, 0.022),
          tag(rod(v(0, 1.85, 2.05), v(0, 3.3, -10.3), 0.004, 3), 'dark'),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.77, span: [6.25, 10.85] }),
          ...rowFlap(WR, 1.0, 6.25, 0.8),
          ...planWing(TR, { xh: 0.68, span: [0.5, 4.68], name: 'elevator' }),
          ...hingedFin(H, [[0.74,-6.85],[0.82,-7.25],[1,-7.6],[1.25,-7.9],[1.6,-8.37],[2,-8.8],[2.35,-9.2],[2.75,-9.6],[3.08,-10],[3.25,-10.3],[3.32,-10.67]], [[0.6,-10.67],[0.58,-11.05],[0.56,-11.38],[1.1,-11.42],[2,-11.42],[2.7,-11.4],[3,-11.3],[3.2,-11.12],[3.3,-10.9],[3.32,-10.67]], -10.67, 0.3, 0.08),
          ...retractTailWheel(-7.75, -1.27, 0.225, 0.12, -0.76, -7.35),
        ],
        props: [{ z: 2.5, x: NX, y: 0, r: 1.75, blades: 4 }, { z: 2.5, x: -NX, y: 0, r: 1.75, blades: 4 }],
        markZ: -6.5,
        markY: -0.03,
        markR: 0.45,
        soot: [[3.4, -0.2, 1.35, 2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [11.25, 0.875, 0.35], kind: 'red' },
          { p: [-11.25, 0.875, 0.35], kind: 'green' },
          { p: [0, 0.62, -11.42], kind: 'white' },
        ],
      };
    }
    case 'ki45': {
      // Kawasaki Ki-45 Kai Ko “Toryu” (Tip 2 iki motorlu avcı), tanıma silüetinden (Commons, kamu malı; açıklık 15,02 m, boy 10,6 m,
      // motor arası 4,05 m) ve fotoğraflardan. Derin, ince gövde; burnun üstünde iki 12,7 mm, karnın sağında 20 mm Ho-3. Uzun sera
      // kapak: pilotun çerçeveli kapağı, ortada anten direkli metal bölüm (küçük yan pencereli), arkada kuyruğa alçalan nişancı serası
      // ve 7,92 mm tüfek. Ha-102 motorları kanadın önüne uzanan yuvarlak nasellerde, sivri göbekli üç palalı pervane, kaportanın altında
      // hava alığı. Ana takım nasellere geriye toplanır (açıkken iki uzun kapak nasel altında sarkar), kuyruk tekeri toplanır.
      const H = new JetHull([[2.695,0.026,0.57,0.292,0.431],[2.576,0.13,0.65,0.186,0.418],[2.47,0.184,0.703,0.09,0.396],[2.324,0.246,0.769,-0.009,0.38],[2.125,0.297,0.829,-0.106,0.361],[1.86,0.342,0.882,-0.202,0.34],[1.289,0.428,0.902,-0.305,0.298],[-0.13,0.441,0.849,-0.345,0.252],[-2.676,0.467,0.849,-0.345,0.252],[-3.445,0.453,0.851,-0.3,0.275],[-5.037,0.35,0.832,-0.143,0.344],[-6.628,0.191,0.778,0.103,0.441],[-7.292,0.118,0.731,0.235,0.483],[-7.689,0.073,0.686,0.34,0.513],[-7.928,0.013,0.584,0.504,0.544]], 2.3);
      // Kanat: orta çizgi 5° dihedralli, uç yuvarlak; kökteki ilk satır gövde yanındaki kaplama
      const WR = [[0.47,0.079,0.732,3.249,0.38],[0.875,0.116,0.719,3.001,0.362],[1.524,0.174,0.681,2.821,0.333],[2.302,0.244,0.636,2.604,0.298],[3.08,0.314,0.6,2.396,0.262],[4.377,0.431,0.525,2.036,0.203],[5.674,0.547,0.449,1.675,0.146],[6.582,0.629,0.401,1.432,0.109],[6.971,0.664,0.334,1.22,0.086],[7.166,0.682,0.281,1.034,0.071],[7.296,0.693,0.211,0.858,0.06],[7.49,0.711,0.016,0.398,0.03]] as WingRow[];
      const TR = [[0.227,0.836,-6.124,1.658,0.141],[0.642,0.836,-6.337,1.379,0.124],[1.265,0.836,-6.509,1.18,0.099],[1.887,0.836,-6.721,0.928,0.075],[2.302,0.836,-6.907,0.663,0.058],[2.51,0.836,-7.04,0.451,0.05],[2.613,0.836,-7.159,0.172,0.045],[2.68,0.836,-7.26,0.05,0.03]] as WingRow[];
      // Nasel: kaporta ağzından kanadın firar kenarına; üstü kanadın arkasında kanat sırtına iner, altı firar kenarına kapanır
      const NR = [[1.793,0.428,0.47,-0.451,0],[1.634,0.493,0.5,-0.472,0],[1.435,0.532,0.52,-0.499,0],[1.236,0.551,0.52,-0.517,0],[0.706,0.558,0.52,-0.536,-0.01],[0.175,0.519,0.48,-0.542,-0.03],[-0.355,0.486,0.42,-0.533,-0.06],[-0.886,0.402,0.36,-0.499,-0.07],[-1.416,0.246,0.3,-0.414,-0.04],[-1.814,0.091,0.24,-0.22,0.02],[-1.99,0.02,0.22,0.18,0.2]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const NX = 2.023;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 3 && i !== 7 && i !== 9);
      const pod = new JetHull(NR, 2.2);
      const scoop = new JetHull([[1.22, 0.085, -0.47, -0.62, -0.545], [1.12, 0.1, -0.46, -0.67, -0.565], [0.62, 0.1, -0.46, -0.68, -0.57], [0.3, 0.02, -0.5, -0.56, -0.53]], 2.2);
      const podAt = (s: number): Geo[] => {
        const x = s * NX;
        return [
          pod.geo(12, [false, true]).translate(x, 0, 0),
          // Kaporta ağzı: içte koyu boru, dipte motor yüzü; Ha-102'nin ön sıra silindirleri (14 silindir, iki sıra)
          tag(new JetHull([[1.793, 0.4, 0.44, -0.42, 0], [1.68, 0.39, 0.43, -0.41, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark'),
          tag(pod.disc(1.793, 1, 14).translate(x, 0, -0.12), 'dark'),
          ...(DETAIL ? Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2 + 0.2;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.09).rotateZ(a).translate(x + Math.cos(a) * 0.3, Math.sin(a) * 0.3, 1.71), 'dark');
          }) : []),
          spinnerRows([[2.231, 0], [2.19, 0.07], [2.12, 0.125], [2.04, 0.16], [1.95, 0.18], [1.82, 0.19]], 0, x),
          // Kaportanın arka kenarı (soğutma kapakları)
          ...(DETAIL ? [tag(new JetHull([[0.97, 0.566, 0.536, -0.53, 0], [0.93, 0.567, 0.537, -0.531, 0]], 2.2, false).geo(14).translate(x, 0, 0), 'dark')] : []),
          // Egzoz: soğutma kapaklarının hemen arkasında, iki yanda üçer kısa ağız; dışa ve geriye açılır (gövde boyunca uzun
          // ince boru top namlusu gibi görünüyordu)
          ...[1, -1].flatMap((sd) => (DETAIL ? [0.22, -0.08, -0.38] : [-0.08]).map((a) => {
            const p = v(...pod.pt(0.91, a, -0.01, sd));
            p.x += x;
            const q = p.clone().add(v(sd * Math.cos(a) * 0.07, Math.sin(a) * 0.07, -0.16));
            return tag(rod(p, q, 0.03, 5), 'dark');
          })),
          // Kaportanın altında hava alığı
          scoop.geo(8, [false, true]).translate(x, 0, 0),
          tag(scoop.disc(1.22, 1, 8).translate(x, 0, -0.03), 'dark'),
        ];
      };
      // Kapak: önde eğik ön cam, pilotun çerçeveli sürgülü kapağı (iki sıra pencere), ortada metal bölüm, arkada nişancı serası
      const SCREEN: JetSec[] = [[1.289, 0.27, 0.9, 0.62, 0.82], [0.97, 0.36, 1.213, 0.62, 0.88]];
      const GLASS: JetSec[] = [[0.97, 0.36, 1.213, 0.62, 0.88], [0.55, 0.365, 1.213, 0.62, 0.88], [0.17, 0.365, 1.213, 0.62, 0.88]];
      const cab = jetCanopy({
        screen: SCREEN,
        glass: GLASS,
        aft: [[0.2, 0.36, 1.205, 0.62, 0.88], [0.12, 0.355, 1.2, 0.62, 0.88]],
        frames: [],
        posts: [[0.25, 0.9, 1.289], [0.33, 1.17, 0.97]],
        pilot: { z: 0.6, len: 1.0, h: 0.34, y: 0.87, w: 0.34 },
        p: 3,
        rails: [],
      });
      const band = (hull: JetHull, p: number) => (z: number, half: number): Geo => {
        const q = hull.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.014, q[2] + 0.014, q[3], q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], p, false).geo(10), 'dark');
      };
      const gh = new JetHull(GLASS, 3);
      const cabBand = band(gh, 3);
      const MID: JetSec[] = [[0.17, 0.365, 1.205, 0.62, 0.88], [-0.25, 0.362, 1.195, 0.62, 0.88], [-1.16, 0.36, 1.19, 0.62, 0.88]];
      const mid = new JetHull(MID, 3);
      const REAR: JetSec[] = [[-1.16, 0.36, 1.19, 0.62, 0.88], [-1.45, 0.358, 1.16, 0.62, 0.88], [-1.9, 0.352, 1.11, 0.62, 0.87], [-2.35, 0.345, 1.07, 0.62, 0.86], [-2.6, 0.32, 1.04, 0.62, 0.86], [-2.68, 0.25, 0.95, 0.62, 0.85]];
      const sera = new JetHull(REAR, 3);
      const seraBand = band(sera, 3);
      const frames: Geo[] = [
        ...[0.97, 0.55, 0.17].map((z) => cabBand(z, 0.03)),
        ...(DETAIL ? [0.76, 0.36].map((z) => cabBand(z, 0.012)) : []),
        ...[0.45].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...gh.pt(0.97, a, 0.008, sd)), v(...gh.pt(0.17, a, 0.008, sd)), 0.018, 4), 'dark'))),
        ...[-1.16, -1.45, -2.0, -2.6].map((z) => seraBand(z, 0.03)),
        ...(DETAIL ? [-1.72, -2.3].map((z) => seraBand(z, 0.012)) : []),
        ...[0.4, 1.15].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...sera.pt(-1.16, a, 0.008, sd)), v(...sera.pt(-2.6, a, 0.008, sd)), 0.018, 4), 'dark'))),
        // Ön camın ortasında dikme
        (() => {
          const sh = new JetHull(SCREEN, 3.2, false);
          return tag(rod(v(...sh.pt(1.289, Math.PI / 2, 0.008)), v(...sh.pt(0.97, Math.PI / 2, 0.008)), 0.018, 4), 'dark');
        })(),
      ];
      // Arka nişancı
      canopySink.push({ z: -1.95, len: 0.9, h: 0.3, y: 0.82, w: 0.32, bubble: true, crew: true });
      return {
        solids: [
          H.geo(16, [true, true]),
          // Kokpit ve sera içi (camdan koyu görünür)
          tag(H.patch(1, 1.25, -2.65, Math.PI / 2 - 0.55, Math.PI / 2 + 0.55, 0.006), 'dark'),
          ...cab,
          mid.geo(10),
          // Orta bölümün küçük yan pencereleri
          ...[1, -1].map((sd) => tag(mid.patch(sd, 0.12, -0.16, 0.08, 0.62, 0.006), 'glass')),
          tag(sera.geo(10, [false, true]), 'glass'),
          ...frames,
          // Arka nişancının 7,92 mm tüfeği ve tamburu
          tag(rod(v(0, 0.93, -2.25), v(0, 0.97, -3.0), 0.016, 5), 'dark'),
          tag(new THREE.CylinderGeometry(0.08, 0.08, 0.05, sg(10)).translate(0, 0.995, -2.4), 'dark'),
          // Burnun üstünde iki 12,7 mm Ho-103 ağzı
          ...[1, -1].map((sd) => tag(rod(v(sd * 0.11, 0.5, 2.25), v(sd * 0.11, 0.5, 2.66), 0.014, 5), 'dark')),
          // Karnın sağında 20 mm Ho-3: kaplama ve namlu
          new JetHull([[1.3, 0.03, -0.34, -0.38, -0.36], [1.15, 0.06, -0.3, -0.42, -0.36], [0.2, 0.06, -0.3, -0.42, -0.36], [-0.35, 0.01, -0.31, -0.33, -0.32]], 2.2).geo(8, [true, true]).translate(-0.17, 0, 0),
          tag(rod(v(-0.17, -0.36, 1.1), v(-0.17, -0.36, 1.58), 0.022, 6), 'dark'),
          // Anten direği orta bölümün üstünde, teli dikey kuyruğun tepesine
          mastRod(1.19, -0.52, 1.78, -0.44, 0.02),
          tag(rod(v(0, 1.78, -0.44), v(0, 2.38, -7.06), 0.004, 3), 'dark'),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.78, span: [2.82, 6.91] }),
          ...rowFlap(WR, 0.55, 2.82, 0.8),
          ...planWing(TR, { xh: 0.68, span: [0.227, 2.51], name: 'elevator' }),
          ...hingedFin(H, [[0.849,-5.979],[1.167,-6.231],[1.485,-6.403],[1.804,-6.575],[2.122,-6.774],[2.281,-6.933],[2.361,-7.04],[2.401,-7.225]], [[0.371,-7.915],[0.531,-7.994],[0.849,-7.928],[1.326,-7.915],[1.804,-7.862],[2.122,-7.742],[2.281,-7.61],[2.361,-7.504],[2.401,-7.318]], -7.199, 0.12, 0.05),
          ...retractTailWheel(-7.0, -0.19, 0.17, 0.08, 0.15, -6.85),
        ],
        props: [{ z: 1.873, x: NX, y: 0, r: 1.45, blades: 3 }, { z: 1.873, x: -NX, y: 0, r: 1.45, blades: 3 }],
        markZ: -4.8,
        markY: 0.32,
        markR: 0.4,
        soot: [[2.5, -0.05, 0.8, 2.0]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.46, 0.71, -0.05], kind: 'red' },
          { p: [-7.46, 0.71, -0.05], kind: 'green' },
          { p: [0, 0.56, -7.93], kind: 'white' },
        ],
      };
    }
    case 'ki102': {
      // Kawasaki Ki-102b “Otsu” (Ki-96 gövdesinden iki kişilik saldırı uçağı): belgelenmiş ölçülerden (açıklık 15,57 m, boy 11,45 m, yükseklik 3,70 m,
      // kanat alanı 34 m², pervane 3,0 m) ve başka bir oyunun ekran görüntülerinden (yalnız oran ve yerleşim; kamuya açık üç
      // görünüş çizimi yok). Üstten görüntü düzeltilip ölçüldü: açıklık konumları ×1,02 ile belgeye getirildi, veter 34 m²'ye
      // ×1,08. Ki-45'ten büyük ve daha yuvarlak gövde; burnun ucunda 57 mm Ho-401 namlusu, karında iki 20 mm Ho-5'in kaplaması.
      // Uzun kapak: pilotun çerçeveli kapağı, ortada metal bölüm (üstünde yön bulucu çerçeve anteninin damla kaplaması ve anten
      // direği), arkada kuyruğa inen nişancı serası ve 12,7 mm Ho-103. Ha-112-II motorları kanadın önüne uzanan kalın nasellerde,
      // üç palalı 3 m pervane; ana takım nasellere geriye toplanır, kuyruk tekeri toplanır. Kuyruk: düz hücum kenarlı yüksek
      // dikey kuyruk, dümen gövdenin altına iner.
      const H = new JetHull([[3.2,0.03,0.04,-0.04,0],[3.075,0.07,0.19,-0.19,0],[2.95,0.12,0.29,-0.24,0.02],[2.7,0.2,0.42,-0.31,0.05],[2.2,0.33,0.5,-0.375,0.06],[1.7,0.4,0.53,-0.47,0.04],[1.2,0.47,0.55,-0.56,0],[0.2,0.53,0.57,-0.6,-0.02],[-1.3,0.47,0.58,-0.6,-0.02],[-2.3,0.42,0.5,-0.58,-0.04],[-3.2,0.4,0.34,-0.55,-0.08],[-3.8,0.38,0.28,-0.52,-0.1],[-4.3,0.37,0.26,-0.51,-0.11],[-5.3,0.31,0.22,-0.5,-0.13],[-5.8,0.25,0.19,-0.5,-0.15],[-6.8,0.17,0.12,-0.47,-0.17],[-7.3,0.12,0.09,-0.45,-0.18],[-7.6,0.05,0.07,-0.42,-0.17]] as JetSec[], 2.3);
      // Kanat: orta kanat, 3,5° dihedral; uç yuvarlak
      const WR = [[0.5,-0.15,0.738,3.078,0.44],[1.224,-0.106,0.712,3.024,0.43],[2.856,-0.006,0.594,2.527,0.33],[3.06,0.007,0.581,2.462,0.32],[4.08,0.069,0.521,2.192,0.265],[5.1,0.132,0.429,1.858,0.21],[6.12,0.194,0.368,1.566,0.165],[7.14,0.256,0.263,1.166,0.11],[7.548,0.281,0.149,0.788,0.075],[7.7,0.29,0.06,0.53,0.05],[7.785,0.296,-0.17,0.07,0.015]] as WingRow[];
      const TR = [[0.2,-0.12,-6.29,1.39,0.15],[1.02,-0.12,-6.49,1.18,0.12],[1.785,-0.12,-6.8,0.86,0.09],[2.15,-0.12,-7.0,0.6,0.07],[2.33,-0.12,-7.18,0.32,0.05],[2.4,-0.12,-7.3,0.08,0.02]] as WingRow[];
      // Nasel: Ha-112-II kaportası (çap ~1,22 m) kanadın önünde; arkası firar kenarının hemen gerisinde koniyle biter
      const NR = [[1.64,0.55,0.25,-0.85,-0.3],[1.45,0.59,0.29,-0.89,-0.3],[1.2,0.61,0.31,-0.91,-0.3],[0.9,0.61,0.31,-0.91,-0.3],[0.4,0.58,0.28,-0.9,-0.31],[0,0.52,0.22,-0.88,-0.33],[-0.6,0.45,0.14,-0.84,-0.35],[-1.2,0.36,0.06,-0.74,-0.33],[-1.8,0.24,0.02,-0.58,-0.27],[-2.2,0.12,-0.04,-0.36,-0.2],[-2.5,0.03,-0.08,-0.18,-0.13]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const NX = 1.96;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 3 && i !== 8);
      const pod = new JetHull(NR, 2.2);
      const scoop = new JetHull([[1.2, 0.09, -0.78, -0.95, -0.86], [1.1, 0.11, -0.78, -1.0, -0.88], [0.6, 0.11, -0.78, -1.0, -0.88], [0.3, 0.02, -0.8, -0.86, -0.83]], 2.2);
      const podAt = (s: number): Geo[] => {
        const x = s * NX;
        return [
          pod.geo(12, [false, true]).translate(x, 0, 0),
          // Kaporta ağzı: içte koyu boru, dipte motor yüzü ve ön sıra silindirleri (14 silindir, iki sıra)
          tag(new JetHull([[1.64, 0.5, 0.2, -0.8, -0.3], [1.52, 0.49, 0.19, -0.79, -0.3]], 2.2, false).geo(14).translate(x, 0, 0), 'dark'),
          tag(pod.disc(1.64, 1, 14).translate(x, 0, -0.14), 'dark'),
          ...(DETAIL ? Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2 + 0.2;
            return tag(new THREE.BoxGeometry(0.11, 0.11, 0.1).rotateZ(a).translate(x + Math.cos(a) * 0.36, -0.3 + Math.sin(a) * 0.36, 1.54), 'dark');
          }) : []),
          spinnerRows([[2.26, 0], [2.2, 0.09], [2.1, 0.16], [1.98, 0.22], [1.85, 0.26], [1.72, 0.28]], -0.3, x),
          // Kaportanın arka kenarı (soğutma kapakları)
          ...(DETAIL ? [tag(new JetHull([[0.44, 0.585, 0.285, -0.905, -0.31], [0.4, 0.586, 0.286, -0.906, -0.31]], 2.2, false).geo(14).translate(x, 0, 0), 'dark')] : []),
          // Egzoz: soğutma kapaklarının arkasında iki yanda dörder kısa ağız, dışa ve geriye açılır
          ...[1, -1].flatMap((sd) => (DETAIL ? [0.3, 0.0, -0.3, -0.6] : [-0.15]).map((a) => {
            const p = v(...pod.pt(0.36, a, -0.01, sd));
            p.x += x;
            const q = p.clone().add(v(sd * Math.cos(a) * 0.07, Math.sin(a) * 0.07, -0.17));
            return tag(rod(p, q, 0.032, 5), 'dark');
          })),
          // Kaportanın altında yağ soğutucu ağzı
          scoop.geo(8, [false, true]).translate(x, 0, 0),
          radFace(scoop.disc(1.2, 1, 8).translate(x, 0, -0.03), 0.04, 0.06),
        ];
      };
      // Kapak: önde eğik ön cam, pilotun çerçeveli kapağı (arkası kambur), ortada metal bölüm, arkada nişancı serası
      const SCREEN: JetSec[] = [[1.17, 0.28, 0.56, 0.35, 0.56], [0.75, 0.33, 0.85, 0.35, 0.58]];
      const GLASS: JetSec[] = [[0.75, 0.33, 0.85, 0.35, 0.58], [0.2, 0.34, 0.9, 0.35, 0.58], [-0.3, 0.34, 0.96, 0.35, 0.6], [-0.74, 0.335, 0.97, 0.35, 0.6]];
      const cab = jetCanopy({
        screen: SCREEN,
        glass: GLASS,
        aft: [[-0.72, 0.335, 0.965, 0.35, 0.6], [-0.78, 0.333, 0.96, 0.35, 0.6]],
        frames: [],
        posts: [[0.25, 0.56, 1.17], [0.31, 0.83, 0.75]],
        pilot: { z: 0.05, len: 1.0, h: 0.34, y: 0.56, w: 0.33 },
        p: 3,
        rails: [],
      });
      const band = (hull: JetHull, p: number) => (z: number, half: number): Geo => {
        const q = hull.at(z);
        const g = (zz: number): JetSec => [zz, q[1] + 0.014, q[2] + 0.014, q[3], q[4]];
        return tag(new JetHull([g(z + half), g(z - half)], p, false).geo(10), 'dark');
      };
      const gh = new JetHull(GLASS, 3);
      const cabBand = band(gh, 3);
      const MID: JetSec[] = [[-0.74, 0.335, 0.965, 0.35, 0.6], [-1.3, 0.325, 0.92, 0.35, 0.6], [-1.8, 0.315, 0.86, 0.35, 0.58]];
      const mid = new JetHull(MID, 3);
      const REAR: JetSec[] = [[-1.8, 0.315, 0.86, 0.35, 0.58], [-2.2, 0.31, 0.82, 0.33, 0.56], [-2.7, 0.28, 0.7, 0.3, 0.5], [-3.05, 0.22, 0.52, 0.25, 0.42], [-3.25, 0.12, 0.38, 0.22, 0.34]];
      const sera = new JetHull(REAR, 3);
      const seraBand = band(sera, 3);
      const frames: Geo[] = [
        ...[0.75, 0.2, -0.3, -0.74].map((z) => cabBand(z, 0.03)),
        ...(DETAIL ? [0.48, -0.05, -0.52].map((z) => cabBand(z, 0.012)) : []),
        ...[0.45].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...gh.pt(0.75, a, 0.008, sd)), v(...gh.pt(-0.74, a, 0.008, sd)), 0.018, 4), 'dark'))),
        ...[-1.8, -2.2, -2.7, -3.05].map((z) => seraBand(z, 0.03)),
        ...(DETAIL ? [-2.45, -2.88].map((z) => seraBand(z, 0.012)) : []),
        ...[0.4, 1.15].flatMap((a) => [1, -1].map((sd) => tag(rod(v(...sera.pt(-1.8, a, 0.008, sd)), v(...sera.pt(-3.05, a, 0.008, sd)), 0.018, 4), 'dark'))),
        // Ön camın ortasında dikme
        (() => {
          const sh = new JetHull(SCREEN, 3.2, false);
          return tag(rod(v(...sh.pt(1.17, Math.PI / 2, 0.008)), v(...sh.pt(0.75, Math.PI / 2, 0.008)), 0.018, 4), 'dark');
        })(),
      ];
      // Arka nişancı
      canopySink.push({ z: -2.3, len: 0.85, h: 0.3, y: 0.5, w: 0.3, bubble: true, crew: true });
      // Karındaki iki 20 mm Ho-5'in kaplaması (burnun altından kanat köküne)
      const belly = new JetHull([[2.25, 0.1, -0.34, -0.5, -0.43], [1.9, 0.19, -0.4, -0.62, -0.52], [1.1, 0.23, -0.48, -0.71, -0.6], [-0.2, 0.23, -0.52, -0.72, -0.62], [-0.9, 0.12, -0.56, -0.64, -0.6]], 2.2);
      return {
        solids: [
          H.geo(16, [true, true]),
          // Kokpit ve sera içi (camdan koyu görünür)
          tag(H.patch(1, 1.1, -3.2, Math.PI / 2 - 0.55, Math.PI / 2 + 0.55, 0.006), 'dark'),
          ...cab,
          mid.geo(10),
          tag(sera.geo(10, [false, true]), 'glass'),
          ...frames,
          // Yön bulucu çerçeve anteninin damla kaplaması, kısa ayak üstünde
          tag(rod(v(0, 0.9, -1.35), v(0, 1.08, -1.35), 0.025, 5), 'dark'),
          new THREE.SphereGeometry(0.1, sg(10), sg(7)).scale(0.75, 0.75, 1.6).translate(0, 1.12, -1.36),
          // Nişancının 12,7 mm Ho-103'ü: gövde sırtı boyunca geriye
          tag(new THREE.BoxGeometry(0.07, 0.09, 0.42).translate(0, 0.66, -2.45), 'dark'),
          tag(rod(v(0, 0.65, -2.65), v(0, 0.5, -3.75), 0.017, 5), 'dark'),
          // Burnun ucunda 57 mm Ho-401 namlusu ve ağız halkası
          tag(rod(v(0, -0.02, 2.95), v(0, -0.02, 3.42), 0.045, 8), 'dark'),
          tag(new THREE.CylinderGeometry(0.058, 0.058, 0.09, sg(10)).rotateX(Math.PI / 2).translate(0, -0.02, 3.38), 'dark'),
          // Karın topları: kaplama ve iki namlu
          belly.geo(10, [true, true]),
          ...[1, -1].map((sd) => tag(rod(v(sd * 0.085, -0.5, 1.95), v(sd * 0.085, -0.5, 2.38), 0.018, 6), 'dark')),
          // Anten direği orta bölümün arkasında, teli dikey kuyruğun tepesine
          mastRod(0.86, -1.78, 1.6, -1.72, 0.02),
          tag(rod(v(0, 1.6, -1.72), v(0, 1.6, -7.4), 0.004, 3), 'dark'),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.76, span: [4.6, 7.3] }),
          ...rowFlap(WR, 0.55, 4.55, 0.78),
          ...planWing(TR, { xh: 0.66, span: [0.2, 2.33], name: 'elevator' }),
          ...hingedFin(H, [[0.14,-6.0],[0.5,-6.36],[1.0,-6.86],[1.35,-7.2],[1.5,-7.36],[1.58,-7.47],[1.62,-7.56]], [[-0.4,-8.1],[0.0,-8.16],[0.5,-8.19],[1.0,-8.2],[1.35,-8.17],[1.5,-8.1],[1.58,-7.98],[1.62,-7.8]], -7.6, 0.13, 0.05),
          ...retractTailWheel(-7.4, -0.68, 0.17, 0.08, -0.32, -7.25),
        ],
        props: [{ z: 1.8, x: NX, y: -0.3, r: 1.5, blades: 3 }, { z: 1.8, x: -NX, y: -0.3, r: 1.5, blades: 3 }],
        markZ: -4.5,
        markY: -0.12,
        markR: 0.36,
        soot: [[2.5, -0.3, 0.25, 2.0], [1.42, -0.3, 0.25, 2.0]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.76, 0.3, -0.12], kind: 'red' },
          { p: [-7.76, 0.3, -0.12], kind: 'green' },
          { p: [0, -0.2, -8.17], kind: 'white' },
        ],
      };
    }
    case 'j2m': {
      // Mitsubishi J2M3 Raiden (Model 21). Kamu malı tanıma silüetinden (Commons "Mitsubishi J2M 3-view silhouette"; oranları
      // birbirini tutmadığı için her yön belgelenen ölçüye ayrı ölçeklendi: açıklık 10,80 m, boy 9,695 m, kanat alanı 20,05 m²) ve
      // başka bir oyunun ekran görüntülerinden (yalnız ayrıntı: kapak, egzoz, takım, toplar). Kasei 23a uzatma miliyle geride: uzun,
      // önü daralan kaporta, sivri büyük pervane başlığının arkasında dar halka ağız ve soğutma fanı, altında yağ soğutucu ağzı.
      // Kaportanın arkasında iki yanda dik sıra egzoz. Alçak, kısa kapak (kayar bölüm ve arkasında sabit cam), arkasında öne eğik
      // anten direği. Kanatta dört 20 mm top: içteki uzun namlulu Tip 99-2, dıştaki kısa Tip 99-1. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.07,0.36,0.38,-0.38,0],[1.98,0.44,0.47,-0.47,0],[1.9,0.5,0.525,-0.52,0],[1.78,0.555,0.577,-0.565,0],[1.6,0.605,0.637,-0.624,0],[1.4,0.64,0.689,-0.681,0],[1.15,0.67,0.744,-0.734,0],[0.85,0.695,0.791,-0.771,0],[0.5,0.715,0.832,-0.806,0],[0.1,0.72,0.861,-0.816,0],[-0.35,0.72,0.877,-0.82,0],[-0.85,0.718,0.9,-0.811,0.01],[-1.4,0.712,0.925,-0.78,0.02],[-2.0,0.697,0.96,-0.74,0.03],[-2.6,0.669,1.02,-0.71,0.045],[-3.2,0.625,1.035,-0.657,0.05],[-3.8,0.573,0.948,-0.57,0.047],[-4.4,0.507,0.828,-0.483,0.043],[-5.0,0.428,0.693,-0.373,0.04],[-5.5,0.343,0.568,-0.274,0.037],[-6.0,0.253,0.436,-0.163,0.034],[-6.4,0.173,0.323,-0.068,0.032],[-6.75,0.091,0.214,0.025,0.03],[-6.95,0.026,0.142,0.096,0.03]] as JetSec[], 2.3, true, 2.1);
      // Kanat: kökte hücum kenarı 0,6, veter 2,45; ön görünüşten ~6° yukarı açı, kalınlık kökte 0,35 m
      const WR = [[0.72,-0.6,0.6,2.45,0.35],[1.105,-0.56,0.591,2.408,0.335],[1.923,-0.475,0.527,2.14,0.29],[2.741,-0.39,0.454,1.912,0.245],[3.56,-0.305,0.394,1.693,0.2],[4.378,-0.22,0.313,1.447,0.155],[4.787,-0.177,0.236,1.269,0.13],[4.992,-0.156,0.163,1.014,0.105],[5.196,-0.135,0.048,0.871,0.085],[5.319,-0.122,-0.09,0.581,0.06],[5.401,-0.113,-0.306,0.089,0.015]] as WingRow[];
      const TR = [[0.164,0.3,-4.869,1.388,0.13],[0.327,0.3,-4.869,1.214,0.12],[0.655,0.3,-4.878,1.18,0.11],[0.982,0.3,-4.938,1.075,0.1],[1.309,0.3,-5.025,0.954,0.085],[1.637,0.3,-5.138,0.798,0.07],[1.964,0.3,-5.251,0.642,0.055],[2.128,0.3,-5.311,0.546,0.045],[2.209,0.3,-5.372,0.434,0.035],[2.291,0.3,-5.58,0.035,0.01]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const wy = (x: number) => -0.59 + 0.104 * (x - 0.82);
      const le = (x: number) => rowAt(WR, x)[2];
      return {
        solids: [
          H.geo(16, [false, true]),
          // Dar halka ağız: içi koyu, arkasında soğutma fanı
          tag(H.disc(2.07, 1, 16).translate(0, 0, -0.12), 'dark'),
          tag(new JetHull([[2.07, 0.33, 0.35, -0.35, 0], [1.97, 0.32, 0.34, -0.34, 0]], 2.2, false).geo(16), 'dark'),
          ...(DETAIL ? Array.from({ length: 12 }, (_, i) => {
            const a = (i / 12) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.2, 0.05, 0.015).rotateY(0.5).translate(0.2, 0, 0).rotateZ(a).translate(0, 0, 1.99), 'dark');
          }) : []),
          spinnerRows([[2.72, 0], [2.66, 0.08], [2.57, 0.15], [2.45, 0.21], [2.32, 0.255], [2.19, 0.28], [2.08, 0.29]], 0),
          // Yağ soğutucu: kaportanın altında, önü açık
          new JetHull([[1.97,0.12,-0.4,-0.6,-0.5],[1.85,0.15,-0.4,-0.66,-0.54],[1.55,0.16,-0.45,-0.72,-0.6],[1.2,0.14,-0.5,-0.77,-0.65],[0.9,0.08,-0.55,-0.79,-0.7]] as JetSec[], 2.4, true).geo(10, [false, true]),
          tag(new THREE.CylinderGeometry(0.1, 0.1, 0.02, sg(10)).rotateX(Math.PI / 2).scale(1.2, 0.8, 1).translate(0, -0.54, 1.95), 'dark'),
          // Egzoz: kaportanın arkasında iki yanda dik sıra, ağızlar dışa ve geriye
          ...[1, -1].flatMap((s) => (DETAIL ? [0.18, 0.04, -0.1, -0.24, -0.38] : [0.1, -0.24]).map((y) => {
            const p = v(s * (H.sideX(0.42, y) - 0.01), y, 0.42);
            return tag(rod(p, p.clone().add(v(s * 0.07, -0.01, -0.14)), DETAIL ? 0.036 : 0.05, 5), 'dark');
          })),
          // Kokpit içi (camdan koyu görünür)
          ...([[-0.75, -1.3, 0.32], [-1.3, -2.3, 0.42], [-2.3, -3.0, 0.3]] as [number, number, number][]).map(([z0, z1, a]) => tag(H.patch(1, z0, z1, Math.PI / 2 - a, Math.PI / 2 + a, 0.006), 'dark')),
          ...jetCanopy({
            screen: [[-0.72, 0.3, 0.9, 0.72, 0.85], [-1.25, 0.39, 1.16, 0.66, 0.92]],
            glass: [[-1.25, 0.39, 1.16, 0.66, 0.92], [-1.5, 0.405, 1.18, 0.66, 0.93], [-2.3, 0.405, 1.18, 0.66, 0.93], [-2.65, 0.385, 1.15, 0.68, 0.93], [-3.05, 0.32, 1.1, 0.76, 0.94], [-3.45, 0.18, 1.06, 0.86, 0.95]],
            aft: [[-3.42, 0.2, 1.065, 0.85, 0.95], [-3.62, 0.06, 1.035, 0.9, 0.96]],
            frames: [-1.25, -1.72, -2.2, -2.65, -3.05],
            posts: [[0.26, 0.9, -0.72], [0.37, 1.13, -1.25]],
            pilot: { z: -1.75, len: 1.1, h: 0.36, y: 0.78, w: 0.27 },
            p: 2.6,
            rails: [0.62],
          }),
          // Anten direği sabit camın önünde, öne eğik; teli dikey kuyruğun tepesine
          mastRod(1.14, -2.66, 1.92, -2.33, 0.02),
          tag(rod(v(0, 1.92, -2.33), v(0, 2.1, -5.85), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.76, span: [2.66, 4.99] }),
          ...rowFlap(WR, 0.75, 2.6, 0.75),
          // Kanat topları: içte uzun namlulu Tip 99-2, dışta kısa Tip 99-1
          ...[1, -1].flatMap((s) => ([[2.05, 0.6, 0.026], [2.65, 0.2, 0.03]] as [number, number, number][]).map(([x, out, r]) =>
            tag(rod(v(s * x, wy(x) - 0.03, le(x) - 0.3), v(s * x, wy(x) - 0.03, le(x) + out), r, 6), 'dark'))),
          // Pitot borusu: iskele kanadının hücum kenarından ileri
          tag(rod(v(4.21, wy(4.21) - 0.02, le(4.21) - 0.2), v(4.21, wy(4.21) - 0.02, le(4.21) + 0.3), 0.016, 5), 'dark'),
          ...(DETAIL ? [tag(rod(v(4.21, wy(4.21) - 0.02, le(4.21) + 0.28), v(4.21, wy(4.21) - 0.02, le(4.21) + 0.46), 0.009, 5), 'dark')] : []),
          ...planWing(TR, { xh: 0.73, span: [0.25, 2.2], name: 'elevator' }),
          ...hingedFin(H, [[0.62,-4.9],[0.711,-4.951],[0.914,-5.053],[1.118,-5.155],[1.321,-5.231],[1.524,-5.316],[1.727,-5.4],[1.931,-5.51],[2.032,-5.58],[2.1,-5.72],[2.134,-5.95]], [[0.12,-6.93],[0.305,-6.772],[0.508,-6.687],[0.711,-6.628],[0.914,-6.586],[1.118,-6.543],[1.321,-6.518],[1.524,-6.467],[1.727,-6.408],[1.931,-6.323],[2.032,-6.255],[2.1,-6.17],[2.134,-6.08]], -6.05, 0.11, 0.035),
          ...retractTailWheel(-5.75, -0.61, 0.12, 0.07, -0.22, -5.62),
        ],
        props: [{ z: 2.28, y: 0, r: 1.65, blades: 4 }],
        markZ: -3.75,
        markY: 0.12,
        markR: 0.42,
        soot: [[0.66, -0.12, 0.4, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.39, -0.115, -0.25], kind: 'red' },
          { p: [-5.39, -0.115, -0.25], kind: 'green' },
          { p: [0, 0.15, -6.97], kind: 'white' },
        ],
      };
    }
    case 'he112': {
      // Heinkel He 112 B, üç görünüş çiziminden (Commons "Heinkel He 112 Drei-Seiten-Ansicht.png", CC BY 3.0; Heinkel tip föylerinin
      // basımı, Aviatic 1989; ~107 piksel/m, açıklık 9,1 m ve boy 9,3 m ile sınandı; y = 0 pervane ekseni). Oyuncunun gönderdiği başka
      // oyun görüntüleri yalnız ayrıntı için. Jumo 210 sıra motoru ince burunda, yanlarda altışar egzoz, kaporta yanlarında iki MG 17
      // kabarcığı; burnun altında yarı içeri çekilir radyatör. Tam eliptik, tek kirişli kanat: hafif ters martı (en alçak yeri takımın
      // menteşesinde), firar kenarı kökünde gövdeye uzanan kaplama. Kapak üç parça: ortası sürgülü, arkası camlı sabit kaplama gövdeye
      // sivrilerek iner. Uzun takım dışa toplanır, teker bacağın dışında; kuyruk tekeri sabit.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const H = new JetHull([[2.48,0.31,0.31,-0.31,0],[2.4,0.36,0.345,-0.36,-0.005],[2.19,0.42,0.4,-0.42,-0.01],[1.817,0.47,0.457,-0.53,-0.03],[1.445,0.515,0.5,-0.59,-0.04],[1.2,0.52,0.53,-0.62,-0.05],[1.1,0.52,0.57,-0.64,-0.05],[0.885,0.52,0.578,-0.67,-0.06],[0.373,0.51,0.59,-0.76,-0.07],[-0.047,0.47,0.615,-0.78,-0.07],[-0.3,0.44,0.44,-0.76,-0.07],[-0.75,0.415,0.43,-0.74,-0.07],[-1.5,0.41,0.4,-0.69,-0.07],[-2.0,0.405,0.39,-0.65,-0.07],[-2.42,0.395,0.4,-0.62,-0.07],[-2.7,0.37,0.425,-0.6,-0.07],[-3.0,0.335,0.4,-0.575,-0.07],[-3.4,0.3,0.373,-0.54,-0.07],[-4.15,0.22,0.317,-0.503,-0.08],[-4.61,0.19,0.289,-0.475,-0.08],[-5.08,0.14,0.214,-0.43,-0.09],[-5.42,0.09,0.214,-0.42,-0.09],[-5.56,0.035,0.2,-0.4,-0.09]] as JetSec[], 2.3, true, 2.1);
      // Kanat: kökteki iki satır firar kenarı kaplaması (üst görünüşte gövdeye kıvrılarak ~z −2,1'de iner)
      const WR = [[0.45,-0.41,0.868,2.87,0.41],[0.55,-0.41,0.868,2.62,0.41],[0.708,-0.42,0.867,2.33,0.4],[1.081,-0.445,0.857,2.293,0.375],[1.454,-0.43,0.839,2.255,0.36],[1.827,-0.4,0.811,2.199,0.33],[2.2,-0.362,0.764,2.106,0.295],[2.572,-0.318,0.718,1.994,0.26],[2.945,-0.274,0.643,1.845,0.223],[3.318,-0.23,0.559,1.659,0.187],[3.691,-0.186,0.447,1.417,0.151],[3.989,-0.152,0.345,1.193,0.124],[4.212,-0.122,0.252,0.979,0.1],[4.362,-0.104,0.168,0.783,0.085],[4.436,-0.095,0.103,0.652,0.078],[4.511,-0.085,-0.009,0.447,0.07],[4.55,-0.08,-0.19,0.08,0.015]] as WingRow[];
      // Yatay kuyruk gövdenin üst çizgisinde (ön görünüşte +0,27; yan görünüşte kök kaplamasının üstü +0,33); kökte dümene kesik
      const TR = [[0.15,0.26,-4.65,0.95,0.1],[0.28,0.26,-4.669,1.258,0.098],[0.503,0.26,-4.725,1.193,0.093],[1.062,0.26,-4.846,1.044,0.082],[1.622,0.26,-4.949,0.923,0.07],[1.957,0.26,-5.005,0.848,0.062],[2.069,0.26,-5.051,0.764,0.056],[2.125,0.26,-5.126,0.634,0.048],[2.181,0.26,-5.238,0.438,0.035],[2.2,0.26,-5.35,0.2,0.015]] as WingRow[];
      const WL = DETAIL ? WR : WR.filter((_, i) => i % 2 === 0 || i === WR.length - 1);
      const TL = DETAIL ? TR : TR.filter((_, i) => i !== 1 && i !== 6 && i !== 7);
      // Burun altındaki radyatör: önü dar, arkası kanadın hücum kenarına iner
      const rad = new JetHull([[1.165,0.33,-0.52,-0.84,-0.66],[1.06,0.39,-0.52,-0.89,-0.7],[0.8,0.39,-0.56,-0.88,-0.71],[0.45,0.3,-0.62,-0.82,-0.72],[0.15,0.12,-0.7,-0.76,-0.73]] as JetSec[], 3, true);
      // Kaporta yanında MG 17 kabarcıkları (ön görünüşte namlu halkası pervane ekseni hizasında)
      const blister = (s: number) => {
        const zf = 2.33;
        const x = H.sideX(1.75, 0.02) + 0.01;
        return [
          new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.06, 0.065, 0.45).translate(s * (x - 0.015), 0.02, zf - 0.43),
          tag(rod(v(s * x, 0.02, zf - 0.05), v(s * x, 0.02, zf + 0.03), 0.018, 5), 'dark'),
        ];
      };
      // Kanatta MG FF: hücum kenarından kısa namlu (ön görünüşte X ±1,75)
      const ff = (s: number) => {
        const q = rowAt(WR, 1.75);
        return tag(rod(v(s * 1.75, q[1] - 0.02, q[2] - 0.15), v(s * 1.75, q[1] - 0.02, q[2] + 0.16), 0.022, 6), 'dark');
      };
      const pq = rowAt(WR, 3.12);
      // Ön cam: ortası dikmeli iki düz cam, yanları kapağın kesitinde
      const SCREEN: JetSec[] = [[-0.047, 0.2, 0.615, 0.3, 0.47], [-0.28, 0.285, 0.8, 0.3, 0.47]];
      const GLASS: JetSec[] = [[-0.28, 0.285, 0.8, 0.3, 0.47], [-0.485, 0.29, 0.8, 0.3, 0.47], [-1.18, 0.29, 0.79, 0.3, 0.47], [-1.5, 0.28, 0.772, 0.3, 0.46], [-1.72, 0.255, 0.736, 0.3, 0.45], [-1.96, 0.215, 0.68, 0.3, 0.44], [-2.19, 0.16, 0.606, 0.3, 0.43], [-2.42, 0.09, 0.52, 0.32, 0.42], [-2.55, 0.04, 0.47, 0.34, 0.42]];
      // Kapak rayı: camın alt kenarından gövdeye inen metal çerçeve (yan görünüşte cam ile pervaz arasındaki şerit)
      const SILL: JetSec[] = [[-0.05, 0.22, 0.5, 0.2, 0.43], [-0.28, 0.3, 0.5, 0.2, 0.41], [-1.18, 0.305, 0.49, 0.2, 0.41], [-1.6, 0.285, 0.48, 0.2, 0.4], [-1.96, 0.23, 0.465, 0.2, 0.39], [-2.3, 0.15, 0.445, 0.22, 0.38], [-2.6, 0.04, 0.43, 0.26, 0.37]];
      const sill = new JetHull(SILL, 2.4, false);
      const rail = (a0: number, a1: number): Geo => {
        const NZ = DETAIL ? 18 : 6;
        const NA = DETAIL ? 5 : 2;
        const z0 = SILL[0][0];
        const z1 = SILL[SILL.length - 1][0];
        const pos: number[] = [];
        const idx: number[] = [];
        for (let i = 0; i <= NZ; i++) for (let j = 0; j <= NA; j++) pos.push(...sill.pt(z0 + ((z1 - z0) * i) / NZ, a0 + ((a1 - a0) * j) / NA, 0));
        for (let i = 0; i < NZ; i++) for (let j = 0; j < NA; j++) {
          const a = i * (NA + 1) + j;
          const b = a + NA + 1;
          idx.push(a, b, a + 1, a + 1, b, b + 1);
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setIndex(idx);
        g.computeVertexNormals();
        return g;
      };
      const gh = new JetHull(GLASS, 2.4);
      const sh = new JetHull(SCREEN, 2.6, false);
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[3.0, 0], [2.98, 0.065], [2.94, 0.11], [2.9, 0.14], [2.83, 0.186], [2.72, 0.238], [2.65, 0.266], [2.57, 0.293], [2.48, 0.315]], 0),
          ...stubRow(H, 6, 2.14, 0.197, -0.13, 0.045),
          ...[1, -1].flatMap(blister),
          ...[1, -1].map(ff),
          underPaint(rad.geo(10, [false, true])),
          radFace(rad.disc(1.165, 1, 10).translate(0, 0, -0.03), 0.04, 0.06),
          // Kokpit içi
          tag(H.patch(1, -0.25, -1.4, Math.PI / 2 - 0.45, Math.PI / 2 + 0.45, 0.006), 'dark'),
          rail(-1.0, 0.9),
          rail(Math.PI - 0.9, Math.PI + 1.0),
          ...jetCanopy({
            screen: SCREEN,
            screenP: 2.6,
            glass: GLASS,
            aft: [[-2.53, 0.045, 0.48, 0.36, 0.43], [-2.68, 0.01, 0.43, 0.38, 0.42]],
            frames: [-0.485, -1.18, -1.24],
            posts: [sh.pt(-0.047, 0.62, 0.008), sh.pt(-0.28, 0.62, 0.008)],
            pilot: { z: -0.85, len: 1.1, h: 0.36, y: 0.43, w: 0.26 },
            p: 2.4,
          }),
          // Ön camın ortasındaki dikme ve üst kenarı
          tag(rod(v(...sh.pt(-0.047, Math.PI / 2, 0.008)), v(...sh.pt(-0.28, Math.PI / 2, 0.008)), 0.013, 5), 'dark'),
          ...planWing(WL, { xh: 0.75, span: [2.62, 4.2] }),
          ...rowFlap(WR, 0.92, 2.6, 0.82),
          // Pitot borusu iskele kanadının hücum kenarında
          tag(rod(v(3.12, pq[1] - 0.03, pq[2] - 0.05), v(3.12, pq[1] - 0.03, pq[2] + 0.6), 0.012, 5), 'dark'),
          // Anten direği kapağın arka camlı kaplamasında, teli dümenin tepesine
          tag(rod(v(...gh.pt(-1.24, Math.PI / 2, 0.006)), v(...gh.pt(-2.5, Math.PI / 2, 0.006)), 0.012, 4), 'dark'),
          tag(rod(v(0, gh.at(-1.89)[2] - 0.01, -1.89), v(0, 1.3, -1.89), 0.014, 5), 'dark'),
          tag(rod(v(0, 1.3, -1.89), v(0, 1.27, -5.6), 0.004, 3), 'dark'),
          ...planWing(TL, { xh: 0.62, span: [0.28, 2.069], name: 'elevator' }),
          ...hingedFin(H, [[0.22,-4.55],[0.298,-4.66],[0.466,-4.85],[0.652,-4.986],[0.839,-5.08],[0.979,-5.17],[1.118,-5.27],[1.23,-5.405],[1.286,-5.564]], [[-0.42,-5.6],[-0.3,-6.0],[-0.21,-6.31],[0.0,-6.29],[0.466,-6.226],[0.839,-6.15],[1.07,-6.06],[1.21,-5.918],[1.286,-5.73],[1.29,-5.6]], -5.56, 0.09, 0.035),
          ...fixedTailWheel(-4.89, -0.67, 0.15, 0.07, -0.42, -4.62),
        ],
        props: [{ z: 2.58, y: 0, r: 1.45, blades: 3 }],
        markZ: -3.3,
        markY: -0.06,
        markR: 0.36,
        soot: [[0.5, -0.13, 1.05, 2.4]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [4.55, -0.08, -0.2], kind: 'red' },
          { p: [-4.55, -0.08, -0.2], kind: 'green' },
          { p: [0, 0.03, -6.32], kind: 'white' },
        ],
      };
    }
    case 'fw190d': {
      // Fw 190 D-9, üç görünüş çiziminden (Commons "FW190 D9 3Seiten Wiki.JPG", B. Huber, CC BY-SA 3.0; ~106 piksel/m, boy 10,20 m ve
      // açıklık 10,50 m ile sınandı; y = 0 pervane ekseni, z = 0 kök veterinin ~%30'u). Oyuncunun gönderdiği başka oyun görüntüleri
      // yalnız ayrıntı için. Jumo 213 sıra motoru uzun burunda: önde halka radyatör (koyu petek halkası, ortada göbek), yanlarda altışar
      // egzoz, sağ yanda süperşarj hava ağzı, kaporta üstünde iki MG 131 oluğu. Uzatılmış arka gövde, Ta 152 tipi büyük dikey kuyruk;
      // şişkin (üflenmiş) sürgülü kapak, arkasında zırhlı başlık. A serisinin kanadı: kökte iki MG 151/20, üstte teker yuvası
      // şişkinlikleri; uzun bacaklı geniş izli takım öne eğik, içe toplanır, kapak bacağa bağlı. Kuyruk tekeri yarı içeri girer.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const H = new JetHull([[2.52,0.47,0.455,-0.49,-0.01],[2.48,0.515,0.505,-0.54,-0.01],[2.3,0.545,0.54,-0.575,-0.02],[1.9,0.56,0.555,-0.595,-0.02],[1.52,0.57,0.57,-0.61,-0.03],[1.0,0.57,0.6,-0.645,-0.04],[0.6,0.57,0.64,-0.66,-0.04],[0.25,0.58,0.7,-0.665,-0.05],[-0.2,0.575,0.712,-0.65,-0.05],[-0.55,0.565,0.715,-0.635,-0.05],[-0.8,0.55,0.5,-0.63,-0.05],[-1.1,0.535,0.49,-0.62,-0.05],[-1.47,0.49,0.48,-0.6,-0.05],[-1.85,0.47,0.475,-0.57,-0.05],[-2.23,0.42,0.48,-0.545,-0.05],[-2.58,0.39,0.68,-0.52,-0.04],[-3.15,0.33,0.57,-0.48,-0.04],[-3.72,0.28,0.46,-0.43,-0.03],[-4.28,0.235,0.41,-0.39,-0.03],[-4.85,0.185,0.4,-0.33,-0.02],[-5.42,0.135,0.38,-0.26,-0.01],[-5.84,0.105,0.34,-0.19,0.0],[-6.2,0.075,0.28,-0.15,0.03],[-6.45,0.04,0.24,-0.12,0.05]] as JetSec[], 2.3, true, 2.1);
      // Kanat (A serisiyle aynı): çizimin iskele yarısından satırlar, 5,5° dihedral, uçta yuvarlak kenar
      const WR = [[0.5,-0.377,0.76,2.29,0.35],[0.935,-0.336,0.67,2.14,0.315],[1.65,-0.267,0.575,1.97,0.275],[2.22,-0.212,0.519,1.85,0.245],[2.8,-0.156,0.462,1.72,0.215],[3.37,-0.101,0.406,1.6,0.185],[3.94,-0.046,0.354,1.49,0.16],[4.51,0.009,0.3,1.37,0.135],[4.8,0.037,0.274,1.31,0.12],[4.95,0.051,0.255,1.235,0.112],[5.07,0.063,0.236,1.11,0.1],[5.12,0.067,0.193,0.99,0.088],[5.18,0.073,0.099,0.76,0.068],[5.21,0.076,0.024,0.59,0.053],[5.24,0.079,-0.142,0.29,0.03],[5.255,0.08,-0.26,0.05,0.008]] as WingRow[];
      // Yatay kuyruk gövdenin üst yarısında (yan görünüşte +0,27); firar kenarı düz, uçta yuvarlak
      const TR = [[0.16,0.27,-5.3,0.89,0.1],[0.73,0.27,-5.35,0.84,0.095],[1.31,0.27,-5.4,0.79,0.085],[1.61,0.27,-5.42,0.77,0.078],[1.77,0.27,-5.45,0.67,0.068],[1.84,0.27,-5.54,0.45,0.05],[1.88,0.27,-5.63,0.2,0.025]] as WingRow[];
      const WL = DETAIL ? WR : WR.filter((_, i) => i % 2 === 0 || i === WR.length - 1);
      const TL = DETAIL ? TR : TR.filter((_, i) => i !== 3 && i !== 5);
      // Sağ yanda (−x) süperşarj hava ağzı: kaportanın üst yanında, egzozların üstünde damla biçimli kepçe
      const scoop = new JetHull([[0.98,0.095,0.27,0.12,0.19],[0.88,0.11,0.28,0.1,0.19],[0.6,0.1,0.27,0.11,0.19],[0.25,0.03,0.22,0.16,0.19]] as JetSec[], 2.4, false);
      const sx = -0.6;
      // Ön cam: zırhlı düz ön camı ve iki yan camı; sürgülü kapak şişkin, arkası gövdenin sırtına iner
      const SCREEN: JetSec[] = [[-0.55, 0.24, 0.715, 0.42, 0.52], [-1.0, 0.33, 0.93, 0.42, 0.56]];
      const GLASS: JetSec[] = [[-1.0, 0.33, 0.93, 0.42, 0.56], [-1.25, 0.34, 0.98, 0.42, 0.58], [-1.5, 0.34, 0.955, 0.42, 0.58], [-1.75, 0.325, 0.89, 0.42, 0.57], [-2.0, 0.29, 0.815, 0.43, 0.56], [-2.2, 0.24, 0.76, 0.45, 0.56], [-2.4, 0.15, 0.715, 0.47, 0.57]];
      const sh = new JetHull(SCREEN, 3.2, false);
      const pq = rowAt(WR, 4.96);
      const gq = rowAt(WR, 0.97);
      return {
        solids: [
          H.geo(16, [false, true]),
          // Halka radyatör: koyu petek yüzü, dudağın içinde açık renkli zırh halkası, göbeğin çevresinde koyu iç halka
          radFace(H.disc(2.5, 1, 16).translate(0, 0, -0.03), 0.03, 0.05),
          new THREE.TorusGeometry(0.445, 0.024, sg(4), sg(16)).translate(0, -0.015, 2.49),
          tag(new THREE.TorusGeometry(0.31, 0.02, sg(4), sg(14)).translate(0, 0, 2.47), 'dark'),
          spinnerRows([[3.217, 0], [3.19, 0.08], [3.14, 0.15], [3.075, 0.205], [2.99, 0.245], [2.9, 0.272], [2.78, 0.292], [2.62, 0.3], [2.5, 0.3]], 0),
          ...stubRow(H, 6, 1.62, 0.21, -0.19, 0.045),
          // Egzozların çevresinde ısı kalkanı (koyu sac)
          ...[1, -1].map((s) => tag(H.patch(s, 1.74, 0.46, -0.36, -0.17, 0.004), 'dark')),
          // Süperşarj hava ağzı (sağ yan)
          scoop.geo(10, [false, true]).translate(sx, 0, 0),
          tag(scoop.disc(0.98, 1, 10).translate(sx, 0, -0.04), 'dark'),
          // Kaporta üstünde iki MG 131: oluk ve namlu
          ...[1, -1].flatMap((s) => [
            tag(H.patch(s, 1.98, 0.72, 1.34, 1.48, 0.003), 'dark'),
            tag(rod(v(...H.pt(2.02, 1.41, -0.004, s)), v(...H.pt(1.25, 1.41, -0.004, s)), 0.017, 5), 'dark'),
          ]),
          // Kokpit içi ve zırhlı başlık
          tag(H.patch(1, -0.75, -2.25, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.006), 'dark'),
          tag(new THREE.BoxGeometry(0.26, 0.3, 0.025).translate(0, 0.72, -1.95), 'dark'),
          ...jetCanopy({
            screen: SCREEN,
            glass: GLASS,
            aft: [[-2.38, 0.16, 0.72, 0.47, 0.57], [-2.5, 0.08, 0.7, 0.52, 0.6], [-2.58, 0.02, 0.68, 0.58, 0.63]],
            frames: [-1.0, -2.38],
            posts: [sh.pt(-0.55, 0.8, 0.008), sh.pt(-1.0, 0.8, 0.008)],
            pilot: { z: -1.4, len: 1.2, h: 0.36, y: 0.48, w: 0.3 },
            p: 2.4,
            rails: [-0.32],
          }),
          // Anten teli kapağın arka üstünden dikey kuyruğun tepesine
          tag(rod(v(0, 0.9, -1.75), v(0, 1.55, -6.1), 0.004, 3), 'dark'),
          ...planWing(WL, { xh: 0.76, span: [2.94, 4.95] }),
          ...rowFlap(WR, 0.62, 2.85, 0.76),
          // Kanat kökünde MG 151/20 ağızları (ön görünüşte X ±0,97)
          ...[1, -1].map((s) => tag(rod(v(s * 0.97, gq[1] - 0.03, gq[2] - 0.12), v(s * 0.97, gq[1] - 0.03, gq[2] + 0.11), 0.022, 6), 'dark')),
          // Teker yuvası şişkinlikleri (üst kanat kökünde)
          ...[1, -1].map((s) => new THREE.SphereGeometry(1, sg(10), sg(5), 0, Math.PI * 2, 0, Math.PI / 2).scale(0.2, 0.05, 0.33).translate(s * 0.9, -0.235, -0.66)),
          // Pitot borusu sancak kanadının ucunda; FuG 16ZY kırbaç anteni iskele kanadının altında
          tag(rod(v(-4.96, pq[1] - 0.02, pq[2] - 0.05), v(-4.96, pq[1] - 0.02, pq[2] + 0.65), 0.012, 5), 'dark'),
          tag(rod(v(0.85, -0.47, -0.36), v(0.97, -1.4, -0.46), 0.006, 3), 'dark'),
          ...planWing(TL, { xh: 0.62, span: [0.16, 1.77], name: 'elevator' }),
          ...hingedFin(H, [[0.41,-4.6],[0.45,-4.95],[0.53,-5.23],[0.6,-5.36],[0.68,-5.42],[0.83,-5.52],[0.98,-5.62],[1.13,-5.73],[1.28,-5.82],[1.43,-5.98],[1.51,-6.1],[1.585,-6.2]], [[-0.1,-6.62],[0.0,-6.78],[0.15,-6.9],[0.3,-6.92],[0.45,-6.9],[0.68,-6.86],[0.91,-6.82],[1.13,-6.78],[1.28,-6.71],[1.36,-6.62],[1.43,-6.5],[1.5,-6.43]], -6.4, 0.11, 0.04),
          ...retractTailWheel(-6.11, -0.53, 0.16, 0.07, -0.15, -6.0),
        ],
        props: [{ z: 2.76, y: 0, r: 1.75, blades: 3 }],
        markZ: -3.7,
        markY: 0.02,
        markR: 0.34,
        tank: [tankAt(-0.98, 0.1, 0, 0.75)],
        bombs: [bombAt(0, -0.98, 0.1, 1.3)],
        soot: [[0.56, -0.19, 0.5, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.24, 0.08, -0.1], kind: 'red' },
          { p: [-5.24, 0.08, -0.1], kind: 'green' },
          { p: [0, 0.3, -6.93], kind: 'white' },
        ],
      };
    }
    case 'yak1': {
      // Yak-1, üç görünüş çiziminden (324 piksel/m) ve fotoğraflardan. Sıra motorlu ince burun, altında yağ soğutucu ağzı, yanlarda
      // altışar egzoz; kapağın arkası kambur sırt ("razorback") ve arka cam; kanat altında radyatör teknesi. Ahşap kanat, arka gövde
      // çelik boru üstüne kumaş. Göbekten 20 mm top, burun üstünde iki ShKAS. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.123,0.324,0.309,-0.346,-0.038],[1.787,0.355,0.321,-0.434,-0.076],[1.509,0.387,0.356,-0.503,-0.094],[1.231,0.404,0.378,-0.549,-0.106],[0.954,0.418,0.398,-0.577,-0.109],[0.676,0.431,0.412,-0.623,-0.126],[0.398,0.437,0.424,-0.685,-0.151],[-0.105,0.44,0.454,-0.707,-0.146],[-0.435,0.437,0.39,-0.705,-0.179],[-0.991,0.424,0.39,-0.71,-0.182],[-1.546,0.407,0.4,-0.653,-0.153],[-1.824,0.398,0.67,-0.591,0.02],[-2.38,0.381,0.622,-0.619,-0.018],[-2.935,0.35,0.582,-0.566,-0.012],[-3.491,0.307,0.532,-0.509,-0.008],[-4.046,0.258,0.474,-0.443,-0.005],[-4.602,0.191,0.426,-0.369,0.008],[-5.157,0.105,0.364,-0.273,0.025],[-5.528,0.049,0.256,-0.176,0.02],[-5.775,0.009,0.025,-0.052,-0.034]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.457,-0.49,0.676,2.562,0.371],[0.673,-0.473,0.694,2.404,0.358],[0.981,-0.448,0.63,2.27,0.338],[1.599,-0.398,0.531,2.034,0.3],[2.216,-0.348,0.454,1.819,0.261],[2.833,-0.299,0.377,1.605,0.222],[3.451,-0.249,0.299,1.39,0.183],[4.068,-0.199,0.202,1.142,0.145],[4.377,-0.174,0.134,0.978,0.125],[4.685,-0.149,0.048,0.759,0.106],[4.87,-0.134,-0.08,0.478,0.05],[4.994,-0.124,-0.256,0.111,0.02]] as WingRow[];
      const TR = [[0.148,0.179,-4.139,1.253,0.1],[0.272,0.179,-4.165,1.224,0.095],[0.519,0.179,-4.258,1.119,0.088],[1.012,0.179,-4.431,0.867,0.07],[1.506,0.179,-4.606,0.549,0.05],[1.63,0.179,-4.716,0.324,0.035],[1.685,0.179,-4.818,0.123,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 8);
      // Yağ soğutucu ağzı burun altında, radyatör teknesi kanat altında
      const chin = new JetHull([[1.756,0.12,-0.45,-0.66,-0.56],[1.65,0.16,-0.45,-0.778,-0.62],[1.1,0.16,-0.5,-0.778,-0.64],[0.89,0.12,-0.55,-0.7,-0.63]] as JetSec[], 3, true);
      const rad = new JetHull([[-0.95,0.2,-0.62,-0.8,-0.71],[-1.1,0.25,-0.62,-0.92,-0.77],[-1.75,0.25,-0.62,-0.9,-0.76],[-1.95,0.2,-0.62,-0.8,-0.71],[-2.12,0.1,-0.6,-0.68,-0.64]] as JetSec[], 3, true);
      const pq = rowAt(WR, 3.63);
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[2.657, 0], [2.62, 0.031], [2.481, 0.139], [2.343, 0.213], [2.219, 0.272], [2.123, 0.309]], 0),
          ...stubRow(H, 6, 1.6, 0.2, 0.025, 0.034),
          // Burun üstünde iki ShKAS oluğu
          ...(DETAIL ? [1, -1].map((s) => tag(rod(v(...H.pt(1.6, 1.25, -0.012, s)), v(...H.pt(0.75, 1.25, -0.012, s)), 0.02, 5), 'dark')) : []),
          underPaint(chin.geo(8, [false, true])),
          radFace(chin.disc(1.756, 1, 8).translate(0, 0, -0.03), 0.04, 0.06),
          underPaint(rad.geo(10, [false, true])),
          radFace(rad.disc(-0.95, 1, 10).translate(0, 0, -0.03), 0.04, 0.06),
          // Kokpit içi
          tag(H.patch(1, -0.2, -1.7, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[-0.105, 0.2, 0.454, 0.38, 0.41], [-0.309, 0.31, 0.7, 0.38, 0.5]],
            glass: [[-0.309, 0.31, 0.712, 0.38, 0.5], [-0.5, 0.33, 0.715, 0.38, 0.5], [-0.991, 0.333, 0.715, 0.38, 0.5], [-1.269, 0.318, 0.693, 0.38, 0.5], [-1.546, 0.3, 0.679, 0.38, 0.5], [-1.8, 0.27, 0.666, 0.4, 0.52]],
            aft: [[-1.78, 0.27, 0.667, 0.42, 0.53], [-1.86, 0.25, 0.664, 0.45, 0.55]],
            frames: [-0.309, -1.198, -1.8],
            posts: [[0.19, 0.45, -0.105], [0.3, 0.69, -0.309]],
            pilot: { z: -0.8, len: 1.1, h: 0.36, y: 0.39, w: 0.27 },
            p: 2.6,
          }),
          ...planWing(WL, { xh: 0.82, span: [2.833, 4.562] }),
          ...rowFlap(WR, 0.75, 2.8, 0.8),
          // Pitot borusu iskele kanadında
          tag(rod(v(3.63, pq[1] - 0.04, pq[2] - 0.05), v(3.63, pq[1] - 0.04, pq[2] + 0.5), 0.013, 5), 'dark'),
          ...planWing(TR, { xh: 0.624, span: [0.148, 1.506], name: 'elevator' }),
          ...hingedFin(H, [[0.435,-4.207],[0.472,-4.247],[0.596,-4.301],[0.735,-4.366],[0.873,-4.427],[1.012,-4.492],[1.151,-4.554],[1.29,-4.619],[1.392,-4.725],[1.435,-4.864]], [[-0.269,-5.219],[-0.238,-5.318],[-0.099,-5.657],[0.04,-5.752],[0.179,-5.77],[0.318,-5.761],[0.457,-5.733],[0.596,-5.693],[0.735,-5.645],[0.873,-5.59],[1.012,-5.509],[1.151,-5.395],[1.29,-5.231],[1.392,-5.1],[1.43,-5.08]], -5.06, 0.1, 0.035),
          ...retractTailWheel(-4.787, -0.485, 0.125, 0.06, -0.36, -4.7),
        ],
        props: [{ z: 2.188, y: 0, r: 1.5, blades: 3 }],
        markZ: -2.9,
        markY: 0.0,
        markR: 0.38,
        soot: [[0.44, 0.03, 1.0, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [4.99, -0.124, -0.2], kind: 'red' },
          { p: [-4.99, -0.124, -0.2], kind: 'green' },
          { p: [0, 0.03, -5.79], kind: 'white' },
        ],
      };
    }
    case 'mig3': {
      // MiG-3, üç görünüş çiziminden (299 piksel/m) ve fotoğraflardan. Uzun, ince burun (AM-35A V12), yanlarda altışar egzoz,
      // burun üstünde uzun silah kaportası ve iki oluk; kapak alçak, arkası kambur sırt. Radyatör kokpitin altında karın teknesinde,
      // burun altında yağ soğutucu kabarcığı, kanat kökünde kompresör ağızları. Orta kanat düz, dış paneller V açılı, hücum kenarında
      // otomatik slat. Ahşap dış kanat ve arka gövde. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.408,0.274,0.284,-0.284,-0.02],[2.227,0.334,0.344,-0.328,-0.012],[2.027,0.385,0.385,-0.378,-0.016],[1.826,0.428,0.421,-0.418,-0.018],[1.625,0.455,0.455,-0.458,-0.022],[1.224,0.462,0.498,-0.515,-0.029],[0.823,0.465,0.525,-0.582,-0.048],[0.421,0.468,0.535,-0.659,-0.082],[0.02,0.488,0.528,-0.679,-0.096],[-0.381,0.508,0.528,-0.686,-0.099],[-0.783,0.512,0.542,-0.692,-0.095],[-0.936,0.512,0.535,-0.692,-0.07],[-1.237,0.508,0.39,-0.696,-0.03],[-1.973,0.472,0.39,-0.682,-0.03],[-2.174,0.455,0.43,-0.662,-0.03],[-2.388,0.431,0.5,-0.629,-0.03],[-2.589,0.411,0.602,-0.569,-0.003],[-2.789,0.391,0.619,-0.545,0.017],[-3.191,0.344,0.562,-0.488,0.017],[-3.592,0.294,0.475,-0.425,0.005],[-3.993,0.247,0.455,-0.351,0.032],[-4.395,0.194,0.421,-0.271,0.055],[-4.796,0.134,0.368,-0.177,0.075],[-5.197,0.06,0.278,-0.054,0.092],[-5.418,0.01,0.154,0.094,0.104]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.488,-0.52,0.632,2.706,0.338],[0.656,-0.52,0.619,2.525,0.331],[0.823,-0.52,0.602,2.358,0.323],[1.057,-0.52,0.565,2.231,0.313],[1.592,-0.517,0.482,2.05,0.29],[2.395,-0.439,0.355,1.773,0.239],[3.197,-0.36,0.231,1.502,0.185],[4,-0.281,0.104,1.227,0.131],[4.535,-0.229,0.017,1.03,0.095],[4.803,-0.203,-0.087,0.786,0.077],[4.936,-0.19,-0.161,0.599,0.06],[5.003,-0.183,-0.217,0.458,0.045],[5.084,-0.175,-0.348,0.167,0.025]] as WingRow[];
      const TR = [[0.154,0.06,-3.612,1.405,0.1],[0.355,0.06,-3.629,1.388,0.1],[0.622,0.06,-3.736,1.281,0.093],[0.89,0.06,-3.87,1.124,0.082],[1.157,0.06,-4.003,0.933,0.07],[1.425,0.06,-4.137,0.719,0.056],[1.692,0.06,-4.274,0.441,0.04],[1.776,0.06,-4.365,0.251,0.025],[1.819,0.06,-4.448,0.087,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 2 && i !== 10);
      // Karın radyatörü (kokpitin altında), burun altında yağ soğutucu kabarcığı
      const rad = new JetHull([[-0.351,0.36,-0.6,-0.816,-0.72],[-0.418,0.39,-0.6,-0.916,-0.77],[-0.769,0.4,-0.6,-0.936,-0.786],[-1.204,0.39,-0.6,-0.91,-0.773],[-1.605,0.36,-0.6,-0.826,-0.729],[-1.94,0.3,-0.6,-0.749,-0.688],[-2.274,0.2,-0.58,-0.666,-0.633],[-2.508,0.08,-0.53,-0.602,-0.573]] as JetSec[], 3, true);
      const oil = new JetHull([[1.2,0.09,-0.48,-0.6,-0.55],[1.1,0.13,-0.48,-0.655,-0.58],[0.93,0.13,-0.5,-0.655,-0.58],[0.82,0.07,-0.52,-0.61,-0.57]] as JetSec[], 2.4, true);
      // Silah kaportası: burun üstünde, egzozların üstünde uzanan kabarık kapak
      const cover = new JetHull([[1.42,0.2,0.47,0.38,0.42],[1.3,0.27,0.53,0.38,0.45],[0.2,0.3,0.565,0.4,0.47],[-0.3,0.26,0.565,0.42,0.48],[-0.42,0.18,0.54,0.44,0.48]] as JetSec[], 2.4, true, 2);
      const pq = rowAt(WR, 4.1);
      const lead = (s: number, a: number, b: number) => [a, (a + b) / 2, b].map((x) => {
        const q = rowAt(WR, x);
        return v(s * x, q[1] + q[4] * 0.44, q[2] - 0.15);
      });
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[2.829, 0], [2.776, 0.074], [2.629, 0.157], [2.525, 0.221], [2.428, 0.264], [2.408, 0.274]], 0),
          ...(DETAIL ? stubRow(H, 6, 1.55, 0.24, 0.17, 0.034) : []),
          cover.geo(10, [true, true]),
          // Burun üstünde iki silah oluğu (BS ve ShKAS)
          ...(DETAIL ? [1, -1].map((s) => tag(rod(v(...H.pt(1.94, 1.3, -0.012, s)), v(...H.pt(1.42, 1.3, -0.012, s)), 0.02, 5), 'dark')) : []),
          // Egzoz yuvası: yanlarda koyu girinti
          ...(DETAIL ? [1, -1].map((s) => tag(H.patch(s, 1.62, 0.28, 0.12, 0.48, 0.004), 'dark')) : []),
          underPaint(rad.geo(10, [false, true])),
          radFace(rad.disc(-0.351, 1, 10).translate(0, 0, -0.03), 0.04, 0.06),
          underPaint(oil.geo(8, [false, true])),
          radFace(oil.disc(1.2, 1, 8).translate(0, 0, -0.02), 0.04, 0.06),
          // Kanat kökünde kompresör hava ağızları
          ...(DETAIL ? [1, -1].map((s) => tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.085, 0.06, 0.025).translate(s * 0.49, -0.58, 0.655), 'dark')) : []),
          // Burun altında küçük kepçe
          ...(DETAIL ? [underPaint(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.07, 0.045, 0.13).translate(0, -0.43, 1.86)), tag(new THREE.SphereGeometry(1, sg(6), sg(4)).scale(0.05, 0.03, 0.02).translate(0, -0.44, 1.99), 'dark')] : []),
          // Kokpit içi
          tag(H.patch(1, -0.95, -2.05, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[-0.936, 0.28, 0.552, 0.3, 0.46], [-1.237, 0.35, 0.759, 0.3, 0.46]],
            glass: [[-1.237, 0.355, 0.765, 0.3, 0.46], [-1.438, 0.365, 0.765, 0.3, 0.46], [-1.739, 0.362, 0.755, 0.3, 0.46], [-1.957, 0.35, 0.728, 0.3, 0.46], [-2.174, 0.32, 0.705, 0.36, 0.5], [-2.441, 0.26, 0.668, 0.47, 0.56]],
            aft: [[-2.42, 0.265, 0.67, 0.47, 0.56], [-2.709, 0.17, 0.632, 0.6, 0.615]],
            frames: [-1.237, -1.62, -1.957, -2.2],
            posts: [[0.225, 0.534, -0.936], [0.28, 0.7, -1.237]],
            pilot: { z: -1.6, len: 1.0, h: 0.36, y: 0.36, w: 0.27 },
            p: 2.6,
          }),
          ...planWing(WL, { xh: 0.8, span: [2.742, 4.629] }),
          ...rowFlap(WR, 0.62, 2.7, 0.8),
          // Hücum kenarında otomatik slat çizgisi
          ...(DETAIL ? [1, -1].flatMap((s) => { const p = lead(s, 2.66, 4.54); return [tag(rod(p[0], p[1], 0.006, 3), 'dark'), tag(rod(p[1], p[2], 0.006, 3), 'dark')]; }) : []),
          // Pitot borusu iskele kanadında
          tag(rod(v(4.1, pq[1] - 0.04, pq[2] - 0.05), v(4.1, pq[1] - 0.04, pq[2] + 0.45), 0.013, 5), 'dark'),
          // Anten direği ön camın önünde, arkaya eğik; tel dikey kuyruğa
          mastRod(0.5, -0.29, 1.25, -0.36, 0.016),
          tag(rod(v(0, 1.25, -0.36), v(0, 1.44, -4.74), 0.004, 3), 'dark'),
          ...planWing(TR, { xh: 0.567, span: [0.154, 1.692], name: 'elevator' }),
          ...hingedFin(H, [[0.455,-3.779],[0.528,-3.98],[0.662,-4.084],[0.796,-4.174],[0.93,-4.264],[1.064,-4.355],[1.197,-4.445],[1.331,-4.532],[1.431,-4.642],[1.468,-4.749]], [[-0.023,-5.251],[-0.007,-5.291],[0.127,-5.401],[0.261,-5.418],[0.395,-5.418],[0.528,-5.401],[0.662,-5.375],[0.796,-5.331],[0.93,-5.278],[1.064,-5.211],[1.197,-5.14],[1.331,-5.037],[1.425,-4.916],[1.468,-4.816]], -4.796, 0.1, 0.035),
          ...retractTailWheel(-4.45, -0.47, 0.1, 0.05, -0.25, -4.38),
        ],
        props: [{ z: 2.33, y: 0, r: 1.5, blades: 3 }],
        markZ: -3.0,
        markY: 0.0,
        markR: 0.36,
        soot: [[0.46, 0.17, 0.9, 2.6]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.08, -0.175, -0.3], kind: 'red' },
          { p: [-5.08, -0.175, -0.3], kind: 'green' },
          { p: [0, 0.12, -5.42], kind: 'white' },
        ],
      };
    }
    case 'lagg3': {
      // LaGG-3, üç görünüş çiziminden (318 piksel/m) ve fotoğraflardan. Tümüyle ahşap (reçine emdirilmiş "delta" kontrplak) gövde ve
      // kanat; M-105 sıra motor, burun altında yağ soğutucu ağzı, yanlarda altı egzozu toplayan boru. Burun üstünde üç silah oluğu
      // (UBS ve iki ShKAS), göbekten ShVAK. Kayar kapak, arkasında kapakla aynı yükseklikte sırt ve yan pencereleri; karın radyatörü
      // kanat altında. Kanat kökünde büyük hücum kenarı dolgusu, kompresör ağızları. Takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.388,0.314,0.314,-0.321,-0.024],[2.2,0.368,0.361,-0.493,-0.086],[1.886,0.431,0.412,-0.713,-0.17],[1.571,0.453,0.446,-0.761,-0.177],[1.257,0.459,0.468,-0.779,-0.175],[0.943,0.465,0.481,-0.789,-0.174],[0.629,0.465,0.487,-0.795,-0.174],[0.314,0.468,0.493,-0.798,-0.173],[0,0.468,0.493,-0.798,-0.173],[-0.314,0.459,0.497,-0.795,-0.12],[-0.566,0.456,0.39,-0.776,0.05],[-0.801,0.453,0.289,-0.77,0.1],[-1.257,0.434,0.289,-0.789,0.1],[-1.524,0.421,0.289,-0.801,0.1],[-1.618,0.415,0.72,-0.808,-0.05],[-1.886,0.399,0.726,-0.82,-0.05],[-2.2,0.377,0.717,-0.827,-0.05],[-2.514,0.355,0.704,-0.776,-0.05],[-2.828,0.327,0.691,-0.682,-0.016],[-3.143,0.299,0.679,-0.597,0.021],[-3.457,0.264,0.669,-0.519,0.055],[-3.771,0.229,0.657,-0.446,0.086],[-4.085,0.192,0.644,-0.38,0.112],[-4.4,0.157,0.632,-0.292,0.15],[-4.714,0.119,0.619,-0.248,0.166],[-5.028,0.097,0.603,-0.176,0.194],[-5.223,0.075,0.578,-0.129,0.204],[-5.343,0.044,0.437,-0.091,0.153],[-5.468,0.016,0.248,-0.06,0.074]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.456,-0.545,1.116,2.954,0.374],[0.629,-0.533,1.062,2.81,0.368],[0.707,-0.529,0.864,2.586,0.361],[0.833,-0.519,0.71,2.407,0.352],[0.959,-0.511,0.644,2.313,0.336],[1.273,-0.489,0.597,2.19,0.317],[1.901,-0.443,0.531,1.98,0.277],[2.844,-0.378,0.434,1.666,0.201],[3.787,-0.311,0.33,1.345,0.138],[4.258,-0.278,0.283,1.131,0.104],[4.573,-0.253,0.236,0.889,0.072],[4.73,-0.24,0.17,0.673,0.053],[4.793,-0.231,0.123,0.547,0.041],[4.855,-0.223,0.041,0.355,0.031],[4.887,-0.222,-0.057,0.148,0.022]] as WingRow[];
      const TR = [[0.204,0.343,-4.054,1.398,0.13],[0.267,0.343,-4.101,1.373,0.128],[0.456,0.343,-4.189,1.285,0.122],[0.801,0.343,-4.353,1.1,0.11],[1.116,0.343,-4.5,0.896,0.095],[1.43,0.343,-4.648,0.638,0.075],[1.587,0.343,-4.774,0.387,0.055],[1.65,0.343,-4.862,0.207,0.035],[1.675,0.343,-4.95,0.047,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 3 && i !== 12);
      // Karın radyatörü kanat altında, ağzı kanat kökünün ortasında
      const rad = new JetHull([[-0.786,0.3,-0.6,-0.77,-0.715],[-0.943,0.377,-0.6,-0.852,-0.756],[-1.257,0.409,-0.6,-0.902,-0.781],[-1.886,0.399,-0.6,-0.935,-0.795],[-2.2,0.339,-0.6,-0.877,-0.768],[-2.514,0.201,-0.6,-0.795,-0.728]] as JetSec[], 3, true);
      // Egzoz toplama borusu: önde gövdeye yapışık, arkaya doğru açılır; altı kısa dirsek motordan boruya
      const pipe = (s: number, z: number) => { const k = (1.98 - z) / (1.98 - 0.629); return v(s * (0.393 + 0.198 * k), 0.091 - 0.031 * k, z); };
      const pq = rowAt(WR, 3.5);
      const lq = rowAt(WR, 2.0);
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[2.885, 0.06], [2.86, 0.079], [2.828, 0.104], [2.766, 0.148], [2.671, 0.201], [2.577, 0.242], [2.483, 0.277], [2.404, 0.305], [2.388, 0.314]], 0),
          // Göbekten çıkan ShVAK namlusu
          tag(rod(v(0, 0, 2.86), v(0, 0, 3.0), 0.032, 6), 'dark'),
          ...[1, -1].map((s) => tag(rod(pipe(s, 1.98), pipe(s, 0.629), 0.041, 6), 'dark')),
          ...(DETAIL ? [1, -1].flatMap((s) => [1.728, 1.571, 1.383, 1.257, 1.131, 1.006].map((z) => tag(rod(v(s * (H.sideX(z, 0.08) - 0.01), 0.08, z + 0.02), pipe(s, z - 0.03), 0.024, 5), 'dark'))) : []),
          // Burun üstünde silah olukları: iskelede uzun UBS oluğu, iki yanda kısa ShKAS olukları
          ...(DETAIL ? [
            tag(rod(v(...H.pt(2.247, 1.08, -0.012, 1)), v(...H.pt(1.776, 1.08, -0.012, 1)), 0.022, 5), 'dark'),
            ...[1, -1].map((s) => tag(rod(v(...H.pt(1.603, 1.05, -0.012, s)), v(...H.pt(1.383, 1.05, -0.012, s)), 0.02, 5), 'dark')),
          ] : []),
          // Burun altında yağ soğutucu ağzı, yanlarda küçük D biçimli hava ağzı
          ...ellipseRad(0, -0.41, 2.27, 0.16, 0.13, 0.04),
          ...(DETAIL ? [1, -1].map((s) => tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.02, 0.085, 0.066).translate(s * H.sideX(1.8, -0.29), -0.29, 1.8), 'dark')) : []),
          underPaint(rad.geo(10, [false, true])),
          radFace(rad.disc(-0.786, 1, 10).translate(0, 0, -0.03), 0.04, 0.06),
          // Kanat kökünde kompresör hava ağızları
          ...(DETAIL ? [1, -1].map((s) => tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.08, 0.05, 0.03).translate(s * 0.56, -0.56, 1.02), 'dark')) : []),
          // Kokpit içi
          tag(H.patch(1, -0.6, -1.55, Math.PI / 2 - 0.75, Math.PI / 2 + 0.75, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[-0.36, 0.15, 0.5, 0.18, 0.38], [-0.566, 0.3, 0.688, 0.18, 0.38], [-0.801, 0.37, 0.75, 0.18, 0.38]],
            glass: [[-0.801, 0.37, 0.752, 0.18, 0.38], [-1.1, 0.372, 0.756, 0.18, 0.38], [-1.32, 0.37, 0.756, 0.18, 0.38], [-1.54, 0.362, 0.745, 0.18, 0.38]],
            aft: [[-1.52, 0.36, 0.745, 0.3, 0.42], [-1.62, 0.33, 0.728, 0.42, 0.5]],
            frames: [-0.823, -1.1, -1.515],
            posts: [[0.14, 0.48, -0.37], [0.3, 0.7, -0.8]],
            pilot: { z: -1.15, len: 1.0, h: 0.36, y: 0.3, w: 0.28 },
            p: 2.4,
            screenP: 2.4,
            rails: [0.69],
          }),
          // Sırtın yan pencereleri
          ...[1, -1].map((s) => tag(H.patch(s, -1.62, -1.98, 0.45, 1.0, 0.004), 'glass')),
          ...planWing(WL, { xh: 0.706, span: [3.017, 4.651] }),
          ...rowFlap(WR, 1.0, 2.9, 0.78),
          // Pitot borusu sancak kanadında, iniş farı iskele kanadında
          tag(rod(v(-3.5, pq[1] - 0.03, pq[2] - 0.05), v(-3.5, pq[1] - 0.03, pq[2] + 0.55), 0.013, 5), 'dark'),
          ...(DETAIL ? [tag(new THREE.BoxGeometry(0.16, 0.06, 0.02).translate(2.0, lq[1] - lq[4] * 0.2, lq[2] - 0.04), 'glass')] : []),
          // Anten direği kapağın arkasında, sırtta; tel dikey kuyruğa
          mastRod(0.7, -2.35, 1.389, -2.35, 0.016),
          tag(rod(v(0, 1.389, -2.35), v(0, 1.4, -5.17), 0.004, 3), 'dark'),
          ...planWing(TR, { xh: 0.514, span: [0.204, 1.587], name: 'elevator' }),
          ...hingedFin(H, [[0.638,-4.054],[0.651,-4.211],[0.688,-4.346],[0.845,-4.516],[1.003,-4.686],[1.128,-4.824],[1.223,-4.921],[1.317,-5.028],[1.38,-5.11],[1.411,-5.17],[1.424,-5.223]], [[-0.135,-5.223],[-0.129,-5.255],[-0.066,-5.465],[-0.003,-5.632],[0.06,-5.764],[0.123,-5.842],[0.217,-5.911],[0.374,-5.959],[0.531,-5.955],[0.688,-5.93],[0.845,-5.88],[1.003,-5.805],[1.128,-5.72],[1.223,-5.635],[1.317,-5.512],[1.38,-5.396],[1.411,-5.311],[1.424,-5.229]], -5.223, 0.1, 0.035),
          ...retractTailWheel(-4.742, -0.509, 0.141, 0.06, -0.27, -4.525),
        ],
        props: [{ z: 2.64, y: 0, r: 1.5, blades: 3 }],
        markZ: -3.2,
        markY: 0.05,
        markR: 0.38,
        soot: [[0.55, 0.06, 0.63, 2.4]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [4.89, -0.222, -0.06], kind: 'red' },
          { p: [-4.89, -0.222, -0.06], kind: 'green' },
          { p: [0, 0.4, -5.97], kind: 'white' },
        ],
      };
    }
    case 'il4': {
      // Ilyushin Il-4 (DB-3F), üç görünüş çiziminden (173,2 piksel/m; açıklık 21,44 m, boy 14,76 m) ve fotoğraflardan. Burun sivri ve
      // uzun: önde iki sıra sık çerçeveli cam bölme (nişancı-navigatör), arkasında metal burunda üç sıra küçük pencere, üstte iki
      // sıra cam ve haç çerçeveli navigatör kapağı; burun ucunda ShKAS. Pilot kokpiti burnun arkasında, tek kişilik kabarık kapak;
      // arkasında sırta inen kaplama ve sırt tareti (UBT). Karında nişancı kapağı. M-88B yıldız motorları kanadın önünde uzun
      // nasellerde, üç palalı pervane; ana takım geriye nasele toplanır, kuyruk tekeri de toplanır. Kanadın kökünde büyük kaplama.
      const PH = 2.3, PT = 2.1;
      const H = new JetHull([[5.214,0.012,0,-0.012,0],[5.196,0.11,0.087,-0.144,-0.03],[5.052,0.242,0.26,-0.271,-0.03],[4.908,0.341,0.37,-0.387,-0.03],[4.619,0.439,0.52,-0.52,-0.02],[4.33,0.491,0.624,-0.618,-0.01],[4.042,0.52,0.704,-0.693,0],[3.753,0.531,0.768,-0.745,0],[3.464,0.548,0.814,-0.791,0],[3.176,0.566,0.849,-0.837,0],[2.887,0.577,0.878,-0.855,0],[2.309,0.589,0.883,-0.872,0],[2.159,0.589,0.883,-0.878,0],[1.732,0.589,0.883,-0.883,0],[1.386,0.589,0.885,-0.889,0],[1.155,0.589,0.95,-0.889,0.1],[0.97,0.589,1.09,-0.889,0.25],[0,0.589,1.114,-0.889,0.25],[-0.577,0.589,1.085,-0.889,0.22],[-0.866,0.583,1.039,-0.889,0.17],[-1.155,0.583,0.976,-0.889,0.1],[-1.443,0.583,0.906,-0.889,0.02],[-2.887,0.583,0.895,-0.889,0],[-4.042,0.583,0.889,-0.883,0],[-4.619,0.577,0.883,-0.866,0],[-5.196,0.577,0.872,-0.831,0.01],[-5.774,0.572,0.866,-0.774,0.02],[-6.351,0.56,0.855,-0.704,0.04],[-6.928,0.502,0.779,-0.606,0.06],[-7.506,0.439,0.699,-0.479,0.08],[-8.083,0.358,0.618,-0.196,0.15],[-8.661,0.271,0.548,0,0.18],[-9.007,0.202,0.491,0.052,0.18],[-9.296,0.121,0.387,0.081,0.16],[-9.527,0.029,0.242,0.115,0.13]] as JetSec[], PH, true, PT);
      const WR = [[0.583,-0.524,1.663,5.647,0.595],[0.872,-0.52,1.663,5.075,0.576],[1.161,-0.517,1.645,4.602,0.558],[1.449,-0.509,1.628,4.278,0.545],[1.738,-0.5,1.605,4.082,0.536],[2.027,-0.49,1.611,4.013,0.527],[3.181,-0.452,1.513,3.661,0.491],[4.913,-0.368,1.351,3.199,0.434],[6.645,-0.251,1.189,2.737,0.357],[8.378,-0.136,1.028,2.275,0.278],[9.532,-0.061,0.924,1.963,0.228],[10.11,-0.028,0.86,1.64,0.182],[10.341,-0.019,0.762,1.363,0.14],[10.456,-0.014,0.681,1.143,0.114],[10.572,-0.009,0.548,0.837,0.087],[10.658,-0.006,0.404,0.52,0.061],[10.71,-0.004,0.231,0.202,0.043]] as WingRow[];
      const TR = [[0.641,0.191,-6.374,2.806,0.235],[0.727,0.191,-6.443,2.754,0.232],[1.161,0.191,-6.634,2.494,0.216],[1.594,0.191,-6.819,2.246,0.2],[2.027,0.191,-7.009,1.94,0.176],[2.46,0.191,-7.2,1.663,0.152],[2.893,0.191,-7.385,1.334,0.116],[3.181,0.191,-7.517,1.057,0.092],[3.326,0.191,-7.633,0.831,0.065],[3.412,0.191,-7.754,0.618,0.048],[3.47,0.191,-7.875,0.398,0.036],[3.493,0.191,-7.997,0.173,0.031]] as WingRow[];
      const NR = [[2.916,0.404,-0.364,-1.085,-0.733],[2.858,0.531,-0.219,-1.259,-0.733],[2.742,0.606,-0.052,-1.42,-0.733],[1.53,0.606,-0.052,-1.42,-0.733],[1.443,0.554,-0.064,-1.403,-0.722],[0.866,0.4,0.052,-1.339,-0.71],[0,0.26,-0.052,-1.27,-0.687],[-0.462,0.1,-0.306,-1.057,-0.664]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const NX = 2.448;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 3 && i !== 13 && i !== 15);
      // Çizim pikselinden model ölçüsüne (çizimdeki pencereler için)
      const Z = (X: number) => (1000 - X) / 173.2;
      const Y = (Yd: number) => (557 - Yd) / 173.2;
      // Gövde yüzeyinde verilen yüksekliğin ve üstte verilen yanal uzaklığın açısı (ring'in tersi)
      const angY = (z: number, yv: number) => {
        const [, , top, bot, wy] = H.at(z);
        const up = yv >= wy;
        const k = Math.min(0.999, Math.abs(yv - wy) / (up ? top - wy : wy - bot)) ** ((up ? PT : PH) / 2);
        return (up ? 1 : -1) * Math.asin(k);
      };
      const angX = (z: number, xv: number) => Math.acos(Math.min(0.999, Math.abs(xv) / H.at(z)[1]) ** (PT / 2));
      // Cam bölme: içi koyu, üstünde cam; aralarında kalan gövde boyası çerçevedir
      // Küçük düz pencerede seyrek ızgara (n 1), burun konisinin kavisli bölmelerinde orta (n 2)
      const pane = (s: number, z0: number, z1: number, a0: number, a1: number, n = 1): Geo[] => [
        tag(H.patch(s, z0, z1, a0, a1, 0.004, null, n), 'dark'),
        ...(DETAIL ? [tag(H.patch(s, z0, z1, a0, a1, 0.009, null, n), 'glass')] : []),
      ];
      const sidePane = (X0: number, X1: number, yTop: number, yBot: number, n = 1): Geo[] => [1, -1].flatMap((s) => {
        const zm = (Z(X0) + Z(X1)) / 2;
        return pane(s, Z(X0), Z(X1), angY(zm, Y(yBot)), angY(zm, Y(yTop)), n);
      });
      const topPane = (X0: number, X1: number, w0: number, w1: number): Geo[] => [1, -1].flatMap((s) => {
        const zm = (Z(X0) + Z(X1)) / 2;
        return pane(s, Z(X0), Z(X1), angX(zm, w1), angX(zm, w0));
      });
      // Önde camlı burun: iki sıra, sıra başına altı bölme (çizimdeki kafes); düşük ayrıntıda üç
      const BANDS: [number, number][] = DETAIL
        ? [[-1.45, -0.95], [-0.86, -0.38], [-0.29, 0.2], [0.29, 0.72], [0.81, 1.15], [1.24, 1.52]]
        : [[-1.45, -0.38], [-0.29, 0.72], [0.81, 1.52]];
      const noseCone = [[156, 209], [217, 268]].flatMap(([X0, X1]) => [1, -1].flatMap((s) => BANDS.flatMap(([a0, a1]) => pane(s, Z(X0), Z(X1), a0, a1, 2))));
      // Metal burunda üç sıra pencere (çizim: beş sütun; pervane diskinin arkasındaki sütun alt iki sırada)
      const COLS = [[282, 325], [338, 379], [392, 446], [456, 493]];
      const ROWS: [number, number][] = [[484, 502], [506, 530], [540, 570]];
      const noseWindows = DETAIL
        ? [
          ...ROWS.flatMap(([t, b]) => COLS.flatMap(([X0, X1]) => sidePane(X0, X1, t, b))),
          ...sidePane(520, 538, 484, 502), ...sidePane(520, 569, 506, 530), ...sidePane(520, 569, 540, 570),
          // Üstte iki sıra cam ve haç çerçeveli navigatör kapağı; yanlarda üstte ve altta birer uzun pencere
          ...[[282, 325], [338, 379]].flatMap(([X0, X1]) => topPane(X0, X1, 0.02, 0.16)),
          ...[[397, 447], [455, 503]].flatMap(([X0, X1]) => topPane(X0, X1, 0.02, 0.29)),
          ...sidePane(395, 490, 420, 432), ...sidePane(282, 378, 660, 686),
        ]
        : ROWS.flatMap(([t, b]) => sidePane(282, 493, t, b, 3));
      const pod = new JetHull(NR, 2.2);
      const podAt = (s: number): Geo[] => [
        pod.geo(12, [false, true]).translate(s * NX, 0, 0),
        // Kaporta ağzı: içte koyu boru, dipte motor yüzü ve silindirler (14 silindirli, çift sıra)
        tag(new JetHull([[2.916, 0.37, -0.4, -1.066, -0.733], [2.8, 0.36, -0.41, -1.056, -0.733]], 2.2, false).geo(12).translate(s * NX, 0, 0), 'dark'),
        tag(pod.disc(2.916, 1, 12).translate(s * NX, 0, -0.14), 'dark'),
        ...(DETAIL ? Array.from({ length: 14 }, (_, i) => {
          const a = (i / 14) * Math.PI * 2;
          return tag(new THREE.BoxGeometry(0.09, 0.1, 0.1).rotateZ(a).translate(s * NX + Math.cos(a) * 0.3, -0.733 + Math.sin(a) * 0.3, 2.83), 'dark');
        }) : []),
        spinnerRows([[3.36, 0], [3.32, 0.104], [3.204, 0.185], [3.06, 0.231], [2.916, 0.248]], -0.699, s * NX),
        // Kaportanın arka kenarı (soğutma kapakları)
        ...(DETAIL ? [tag(new JetHull([[1.55, 0.614, -0.044, -1.428, -0.733], [1.5, 0.6, -0.05, -1.415, -0.73]], 2.2, false).geo(12).translate(s * NX, 0, 0), 'dark')] : []),
        // Egzoz boruları kaportanın arkasında, iki yanda altta: arkaya ve aşağı kıvrılır
        ...[1, -1].map((k) => {
          const p = pod.pt(1.5, -0.45, 0.01, k);
          return tag(rod(v(p[0] + s * NX, p[1], p[2] + 0.1), v(p[0] + s * NX + k * 0.04, p[1] - 0.17, p[2] - 0.3), 0.045, 6), 'dark');
        }),
      ];
      // Navigatör (burunda) ve sırt nişancısı
      canopySink.push({ z: 3.9, len: 0.9, h: 0.36, y: 0.2, w: 0.5, bubble: true, crew: true }, { z: -3.57, len: 0.9, h: 0.34, y: 0.86, w: 0.45, bubble: true, crew: true });
      return {
        solids: [
          H.geo(16, [false, true]),
          ...noseCone,
          ...noseWindows,
          // Burun ucunda ShKAS, yuvarlak kundağında
          tag(new THREE.SphereGeometry(0.06, sg(8), sg(5)).translate(0, 0, 5.2), 'dark'),
          tag(rod(v(0, 0, 5.2), v(0, 0, 5.54), 0.014, 5), 'dark'),
          // Kokpit içi ve kapak
          tag(H.patch(1, 2.2, 0.95, Math.PI / 2 - 0.62, Math.PI / 2 + 0.62, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[2.159, 0.2, 0.9, 0.72, 0.8], [1.963, 0.38, 1.08, 0.72, 0.85], [1.732, 0.44, 1.166, 0.72, 0.88]],
            glass: [[1.732, 0.45, 1.17, 0.72, 0.9], [1.386, 0.46, 1.175, 0.72, 0.9], [0.97, 0.45, 1.165, 0.72, 0.9]],
            aft: [[0.99, 0.44, 1.16, 0.72, 0.9], [0.86, 0.36, 1.13, 0.8, 0.95]],
            frames: [1.594, 1.27],
            posts: [[0.2, 0.9, 2.159], [0.44, 1.16, 1.732]],
            pilot: { z: 1.35, len: 1.1, h: 0.38, y: 0.82, w: 0.5 },
            p: 3,
            screenP: 2.6,
            rails: [0.55],
          }),
          // Sırt tareti: camlı kubbe, tabanında halka ve iki çerçeve; arkaya bakan UBT
          ...turretDome(0.88, -3.568, 0.47, 1.0, [0, 0.953, -4.792], 0),
          tag(new THREE.TorusGeometry(0.47, 0.022, 3, sg(16)).rotateX(Math.PI / 2).translate(0, 0.9, -3.568), 'dark'),
          ...(DETAIL ? [0, Math.PI / 2].map((r) => tag(new THREE.TorusGeometry(0.475, 0.012, 3, sg(10), Math.PI).rotateY(r).translate(0, 0.88, -3.568), 'dark')) : []),
          // Karında nişancı kapağı ve tüfeği; telsizci pencereleri arka gövdenin yanlarında
          tag(H.patch(1, -2.6, -3.45, -Math.PI / 2 - 0.3, -Math.PI / 2 + 0.3, 0.006), 'dark'),
          tag(rod(v(0, -0.86, -2.99), v(0, -1.12, -3.55), 0.014, 5), 'dark'),
          ...(DETAIL ? [...sidePane(1630, 1680, 505, 525), ...sidePane(1578, 1600, 545, 556), ...sidePane(1645, 1672, 548, 558)] : []),
          // Anten direği burnun üstünde, teli dikey kuyruğun tepesine
          mastRod(0.883, 2.667, 1.703, 2.64, 0.02),
          tag(rod(v(0, 1.703, 2.64), v(0, 2.88, -8.08), 0.004, 3), 'dark'),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.77, span: [6.472, 10.11] }),
          ...rowFlap(WR, 0.7, 1.95, 0.77),
          ...rowFlap(WR, 2.95, 6.35, 0.77),
          ...planWing(TR, { xh: 0.57, span: [0.641, 3.412], name: 'elevator' }),
          ...hingedFin(H, [[0.855,-6.062],[0.935,-6.351],[1.045,-6.49],[1.484,-6.813],[2.061,-7.229],[2.639,-7.65],[2.771,-7.748],[2.858,-7.881],[2.91,-8.095]], [[0.595,-8.095],[0.595,-9.434],[0.935,-9.319],[1.484,-9.169],[2.061,-9.007],[2.367,-8.915],[2.639,-8.747],[2.812,-8.603],[2.893,-8.372],[2.91,-8.106]], -8.095, 0.22, 0.06),
          ...retractTailWheel(-8.793, -0.502, 0.231, 0.12, -0.167, -7.997),
        ],
        props: [{ z: 2.881, x: NX, y: -0.699, r: 1.62, blades: 3 }, { z: 2.881, x: -NX, y: -0.699, r: 1.62, blades: 3 }],
        markZ: -5.3,
        markY: 0.0,
        markR: 0.44,
        soot: [[3.0, -1.0, 1.3, 2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [10.71, -0.004, 0.13], kind: 'red' },
          { p: [-10.71, -0.004, 0.13], kind: 'green' },
          { p: [0, 0.13, -9.53], kind: 'white' },
        ],
      };
    }
    case 'yak9': {
      // Yak-9P, Kaboldy'nin üç görünüş çiziminden (296,5 piksel/m; açıklık 9,74 m) ve fotoğraflardan. VK-107A sıra motor: armut
      // biçimli derin burun, yanlarda girintili panelde altışar egzoz, burun üstünde iki B-20S oluğu ve aralarında alçak kabarık
      // kapak, göbekten B-20M. Yağ soğutucu ağızları kanat kökünün hücum kenarında, radyatör teknesi kanadın arkasında karında.
      // Kayar kapak, arkasında sırta inen camlı bitiş ve sırtta küçük pencere. Tümüyle metal kanat; takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.66,0.265,0.265,-0.265,0],[2.553,0.287,0.277,-0.277,0],[2.361,0.32,0.347,-0.422,-0.04],[2.226,0.347,0.354,-0.482,-0.06],[2.037,0.371,0.381,-0.546,-0.08],[1.821,0.395,0.401,-0.597,-0.1],[1.619,0.408,0.418,-0.637,-0.11],[1.349,0.425,0.425,-0.664,-0.12],[0.944,0.425,0.432,-0.681,-0.12],[0.034,0.418,0.432,-0.695,-0.12],[-0.202,0.415,0.4,-0.7,-0.12],[-0.405,0.415,0.36,-0.7,-0.12],[-1.012,0.405,0.4,-0.69,-0.12],[-1.214,0.398,0.44,-0.66,-0.11],[-1.518,0.388,0.45,-0.62,-0.09],[-1.8,0.375,0.5,-0.585,-0.05],[-1.949,0.368,0.526,-0.565,-0.02],[-2.42,0.334,0.526,-0.509,0],[-2.826,0.297,0.519,-0.459,0.01],[-3.231,0.256,0.513,-0.401,0.03],[-3.642,0.2,0.496,-0.337,0.05],[-4.047,0.145,0.45,-0.266,0.06],[-4.452,0.09,0.36,-0.192,0.07],[-4.654,0.064,0.28,-0.142,0.06],[-4.857,0.035,0.17,-0.06,0.05],[-4.98,0.008,0.07,0.0,0.035]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.449,-0.505,1.443,2.793,0.327],[0.516,-0.499,1.298,2.587,0.322],[0.6,-0.49,1.278,2.546,0.317],[0.803,-0.469,1.147,2.374,0.304],[1.207,-0.428,0.992,2.138,0.278],[1.814,-0.367,0.86,1.885,0.238],[2.422,-0.305,0.755,1.656,0.199],[3.029,-0.243,0.648,1.43,0.159],[3.636,-0.182,0.54,1.197,0.12],[4.041,-0.14,0.469,1.046,0.093],[4.243,-0.12,0.432,0.944,0.08],[4.445,-0.099,0.388,0.803,0.067],[4.597,-0.084,0.334,0.658,0.057],[4.732,-0.07,0.256,0.469,0.048],[4.799,-0.063,0.202,0.337,0.04],[4.849,-0.058,0.135,0.185,0.03],[4.87,-0.056,0.044,0.03,0.02]] as WingRow[];
      const TR = [[0.145,0.33,-3.44,0.944,0.09],[0.28,0.33,-3.508,0.978,0.088],[0.415,0.33,-3.555,0.998,0.085],[0.583,0.33,-3.609,0.965,0.08],[0.752,0.33,-3.666,0.894,0.074],[0.921,0.33,-3.723,0.813,0.068],[1.089,0.33,-3.78,0.728,0.062],[1.258,0.33,-3.834,0.641,0.055],[1.427,0.33,-3.906,0.513,0.046],[1.528,0.33,-3.953,0.415,0.038],[1.595,0.33,-4.03,0.253,0.028],[1.619,0.33,-4.131,0.05,0.015]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 3 && i !== 10 && i !== 14);
      // Gövde yüzeyinde verilen yüksekliğin ve yanal uzaklığın açısı (ring'in tersi)
      const angY = (z: number, yv: number) => {
        const [, , top, bot, wy] = H.at(z);
        const up = yv >= wy;
        const k = Math.min(0.999, Math.abs(yv - wy) / (up ? top - wy : wy - bot)) ** ((up ? 2.1 : 2.3) / 2);
        return (up ? 1 : -1) * Math.asin(k);
      };
      const angX = (z: number, xv: number) => Math.acos(Math.min(0.999, Math.abs(xv) / H.at(z)[1]) ** (2.1 / 2));
      // Radyatör teknesi kanadın arkasında karında; önünde küçük kaplama
      const rad = new JetHull([[-0.843,0.22,-0.62,-0.8,-0.72],[-0.9,0.253,-0.62,-0.874,-0.76],[-1.35,0.26,-0.62,-0.874,-0.76],[-1.686,0.25,-0.6,-0.829,-0.73],[-2.024,0.22,-0.57,-0.775,-0.69],[-2.226,0.16,-0.55,-0.732,-0.65]] as JetSec[], 3, true);
      const fair = new JetHull([[-0.03,0.07,-0.64,-0.7,-0.68],[-0.15,0.12,-0.64,-0.765,-0.7],[-0.45,0.12,-0.64,-0.772,-0.7],[-0.523,0.09,-0.64,-0.74,-0.69]] as JetSec[], 2.6, true);
      // Burun üstünde iki B-20S oluğunun arasında alçak kabarık kapak
      const cover = new JetHull([[0.894,0.03,0.44,0.38,0.41],[0.8,0.075,0.462,0.38,0.42],[0.4,0.094,0.469,0.38,0.42],[0.12,0.08,0.462,0.38,0.42],[0.04,0.035,0.445,0.38,0.41]] as JetSec[], 2.4, true, 2);
      const pq = rowAt(WR, 4.07);
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[3.093, 0.03], [3.06, 0.06], [3.0, 0.11], [2.93, 0.155], [2.85, 0.2], [2.77, 0.235], [2.712, 0.253]], 0),
          tag(H.disc(2.66, 1, 14).translate(0, 0, 0.04), 'dark'),
          // Göbekten çıkan B-20M namlusu
          tag(rod(v(0, 0, 3.06), v(0, 0, 3.17), 0.025, 6), 'dark'),
          // Egzozlar girintili panelde
          ...[1, -1].map((s) => tag(H.patch(s, 2.24, 1.02, angY(1.6, 0.02), angY(1.6, 0.121), 0.004), 'dark')),
          ...stubRow(H, 6, 2.15, 0.21, 0.07, 0.034),
          // B-20S olukları ve aralarındaki kabarık kapak
          ...[1, -1].map((s) => tag(rod(v(...H.pt(2.47, angX(2.47, 0.115), -0.012, s)), v(...H.pt(1.845, angX(1.845, 0.115), -0.012, s)), 0.022, 5), 'dark')),
          cover.geo(10, [true, true]),
          // Burun yanlarında küçük hava ağızları; altta karbüratör ağzı
          ...(DETAIL ? [1, -1].flatMap((s) => [
            tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.018, 0.03, 0.05).translate(s * H.sideX(2.41, -0.13), -0.13, 2.41), 'dark'),
            tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.018, 0.03, 0.05).translate(s * H.sideX(2.41, -0.39), -0.39, 2.41), 'dark'),
          ]) : []),
          ...[1, -1].map((s) => tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.025, 0.07, 0.06).translate(s * H.sideX(1.3, -0.6), -0.6, 1.3), 'dark')),
          // Kanat kökünde yağ soğutucu ağızları
          ...[1, -1].flatMap((s) => ellipseRad(s * 0.6, -0.58, 1.2, 0.17, 0.08, 0.04)),
          underPaint(rad.geo(10, [false, true])),
          radFace(rad.disc(-0.843, 1, 10).translate(0, 0, -0.03), 0.04, 0.06),
          underPaint(fair.geo(8, [true, true])),
          // Kokpit içi
          tag(H.patch(1, -0.3, -1.6, Math.PI / 2 - 0.75, Math.PI / 2 + 0.75, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[0.034, 0.16, 0.44, 0.25, 0.4], [-0.169, 0.24, 0.651, 0.25, 0.42], [-0.405, 0.314, 0.712, 0.25, 0.42]],
            glass: [[-0.405, 0.314, 0.715, 0.25, 0.42], [-0.7, 0.316, 0.717, 0.25, 0.42], [-1.012, 0.314, 0.705, 0.25, 0.42], [-1.214, 0.297, 0.681, 0.3, 0.44], [-1.416, 0.285, 0.648, 0.33, 0.46], [-1.619, 0.24, 0.607, 0.38, 0.48], [-1.79, 0.15, 0.565, 0.43, 0.5], [-1.9, 0.07, 0.54, 0.47, 0.51]],
            aft: [[-1.89, 0.075, 0.542, 0.46, 0.51], [-1.96, 0.02, 0.528, 0.5, 0.52]],
            frames: [-0.405, -1.012],
            posts: [[0.16, 0.44, 0.034], [0.3, 0.7, -0.4]],
            pilot: { z: -0.85, len: 1.0, h: 0.36, y: 0.33, w: 0.28 },
            p: 2.4,
            screenP: 2.6,
            rails: [0.55],
          }),
          // Sırtta küçük pencere
          ...[1, -1].flatMap((s) => [tag(H.patch(s, -2.304, -2.732, 0.95, Math.PI / 2, 0.004), 'dark'), ...(DETAIL ? [tag(H.patch(s, -2.304, -2.732, 0.95, Math.PI / 2, 0.009), 'glass')] : [])]),
          ...planWing(WL, { xh: 0.77, span: [2.55, 4.34] }),
          ...rowFlap(WR, 0.6, 2.5, 0.8),
          // Pitot borusu iskele kanadında
          tag(rod(v(4.07, pq[1] - 0.03, pq[2] - 0.05), v(4.07, pq[1] - 0.03, pq[2] + 0.6), 0.013, 5), 'dark'),
          // Anten direği kapağın arkasında, sırtta; tel dikey kuyruğa
          mastRod(0.52, -1.99, 1.08, -2.0, 0.016),
          tag(rod(v(0, 1.08, -2.0), v(0, 1.38, -4.06), 0.004, 3), 'dark'),
          ...planWing(TR, { xh: 0.5, span: [0.145, 1.595], name: 'elevator' }),
          ...hingedFin(H, [[0.506,-3.508],[0.543,-3.582],[0.617,-3.642],[0.887,-3.761],[1.157,-3.879],[1.275,-3.946],[1.376,-4.047],[1.413,-4.182],[1.41,-4.317]], [[-0.182,-4.503],[-0.159,-4.654],[-0.108,-4.823],[0.003,-4.941],[0.179,-4.991],[0.347,-4.985],[0.55,-4.951],[0.752,-4.89],[0.954,-4.789],[1.14,-4.654],[1.309,-4.503],[1.359,-4.452]], -4.4, 0.1, 0.035),
          ...retractTailWheel(-4.219, -0.469, 0.138, 0.06, -0.2, -4.12),
        ],
        props: [{ z: 2.68, y: 0, r: 1.45, blades: 3 }],
        markZ: -2.85,
        markY: 0.03,
        markR: 0.36,
        soot: [[0.43, 0.05, 1.0, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [4.87, -0.056, 0.0], kind: 'red' },
          { p: [-4.87, -0.056, 0.0], kind: 'green' },
          { p: [0, 0.1, -4.99], kind: 'white' },
        ],
      };
    }
    case 'mig9': {
      // MiG-9 (I-300, 1946), Commons'taki üç görünüş çiziminden (Mig-9.svg, Arz, kamu malı; yan ve üst görünüş) ve fotoğraflardan.
      // Ölçek açıklıktan (10 m); boy 9,68 m (belgelenen 9,75). Burunda büyük oval giriş, ortasındaki ayırıcıda N-37; girişin alt
      // köşelerinde iki NS-23 namlusu, arkalarında kabarcık kaplama. İki RD-20 (BMW 003A kopyası) gövdenin altında yan yana, lüleleri
      // kanadın firar kenarı hizasında gövdenin altından çıkar; arkadaki kuyruk kirişinin altı çelik ısı kalkanı. Düz, orta kanat,
      // kökünde gövde yanında kabarık kaplama; yatay kuyruk dikey kuyruğun ortasında. Kanopinin arkasında anten direği.
      const H = new JetHull([[2.656,0.386,0.137,-0.465,-0.16],[2.647,0.391,0.146,-0.485,-0.16],[2.629,0.399,0.164,-0.513,-0.161],[2.588,0.412,0.19,-0.528,-0.163],[2.506,0.438,0.228,-0.54,-0.167],[2.369,0.476,0.283,-0.545,-0.173],[2.187,0.531,0.348,-0.562,-0.181],[1.959,0.581,0.415,-0.615,-0.192],[1.686,0.622,0.485,-0.659,-0.203],[1.421,0.652,0.542,-0.681,-0.21],[1.048,0.683,0.574,-0.7,-0.221],[0.638,0.701,0.61,-0.711,-0.233],[0.182,0.714,0.649,-0.715,-0.24],[-0.273,0.722,0.689,-0.715,-0.24],[-0.729,0.727,0.709,-0.71,-0.24],[-1.185,0.728,0.703,-0.701,-0.24],[-1.64,0.726,0.695,-0.681,-0.234],[-1.959,0.721,0.689,-0.655,-0.225],[-2.096,0.717,0.687,-0.629,-0.221],[-2.15,0.715,0.686,-0.551,-0.22],[-2.196,0.705,0.686,-0.49,-0.146],[-2.323,0.662,0.684,-0.479,0.06],[-2.506,0.579,0.681,-0.44,0.064],[-2.779,0.575,0.676,-0.366,0.07],[-3.144,0.558,0.669,-0.246,0.078],[-3.508,0.535,0.663,-0.13,0.086],[-3.918,0.496,0.658,-0.023,0.095],[-4.374,0.442,0.651,0.03,0.11],[-4.829,0.372,0.638,0.08,0.129],[-5.285,0.276,0.615,0.131,0.149],[-5.74,0.182,0.579,0.184,0.168],[-6.105,0.117,0.528,0.224,0.184],[-6.333,0.074,0.475,0.265,0.194],[-6.478,0.046,0.433,0.296,0.2]] as JetSec[], 2.5, true, 2.1);
      const WR = [[0.6,0.09,-0.029,2.231,0.223],[0.774,0.09,-0.029,2.231,0.223],[0.897,0.095,-0.033,2.201,0.22],[1.08,0.103,-0.046,2.15,0.215],[1.33,0.114,-0.064,2.08,0.208],[1.718,0.131,-0.091,1.972,0.197],[1.968,0.142,-0.109,1.902,0.19],[2.264,0.155,-0.132,1.818,0.182],[2.697,0.174,-0.164,1.695,0.169],[3.084,0.191,-0.195,1.614,0.161],[3.435,0.206,-0.223,1.507,0.151],[3.768,0.22,-0.249,1.397,0.14],[4.082,0.234,-0.273,1.289,0.129],[4.314,0.244,-0.291,1.211,0.121],[4.551,0.255,-0.31,1.13,0.113],[4.651,0.259,-0.319,1.093,0.109],[4.738,0.263,-0.342,1.048,0.105],[4.815,0.266,-0.36,1.007,0.101],[4.875,0.269,-0.387,0.943,0.094],[4.925,0.271,-0.465,0.774,0.077],[4.952,0.272,-0.565,0.556,0.056],[4.961,0.273,-0.702,0.273,0.027]] as WingRow[];
      const TR = [[0.02,1.011,-5.185,1.563,0.141],[0.27,1.011,-5.317,1.431,0.129],[0.78,1.011,-5.622,1.125,0.101],[1,1.011,-5.754,0.957,0.086],[1.26,1.011,-5.909,0.711,0.064],[1.45,1.011,-6.018,0.551,0.05],[1.6,1.011,-6.1,0.396,0.036],[1.7,1.011,-6.182,0.228,0.021],[1.745,1.011,-6.287,0.027,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Giriş: gövdenin ön kapağının önünde koyu ağız (dudak gövde boyasında kalır)
      const lip = H.at(2.656);
      const cy = (lip[2] + lip[3]) / 2;
      const mouth = H.disc(2.656, 1, 14).translate(0, -cy, -2.656).scale(0.86, 0.84, 1).translate(0, cy, 2.66);
      const NZ = -2.15;
      const NY = -0.47;
      const wq = rowAt(WR, 4.9);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(mouth, 'dark'),
          // Ayırıcı ve N-37: namlu ayırıcının içinden uzun çıkar
          new THREE.BoxGeometry(0.03, 0.5, 0.05).translate(0, -0.16, 2.645),
          tag(rod(v(0, -0.114, 2.6), v(0, -0.114, 3.03), 0.045, 7), 'dark'),
          tag(rod(v(0, -0.114, 3.03), v(0, -0.114, 3.28), 0.026, 6), 'dark'),
          tag(rod(v(0, -0.114, 3.24), v(0, -0.114, 3.285), 0.033, 6), 'dark'),
          // İki NS-23: girişin alt köşelerinde, arkalarında gövdenin alt yanına oturan kabarcık kaplama
          ...[1, -1].flatMap((s) => [
            tag(rod(v(s * 0.33, -0.5, 2.5), v(s * 0.33, -0.5, 2.97), 0.032, 6), 'dark'),
            tag(rod(v(s * 0.33, -0.5, 2.97), v(s * 0.33, -0.5, 3.157), 0.02, 6), 'dark'),
            new THREE.SphereGeometry(1, sg(10), sg(6)).scale(0.07, 0.065, 0.32).translate(s * 0.33, -0.49, 2.3),
          ]),
          // Kanat kökünde gövde yanındaki kabarık kaplama
          ...[1, -1].map((s) => body([[0.16, 0.001], [0.1, 0.12], [-0.1, 0.2], [-0.5, 0.235], [-1.2, 0.22], [-1.8, 0.14], [-2.25, 0.001]], 10, { smooth: true }).scale(0.5, 1, 1).translate(s * 0.64, 0.16, 0)),
          // Kokpit içi
          tag(H.patch(1, 0.85, -0.45, Math.PI / 2 - 0.4, Math.PI / 2 + 0.4, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[1.42, 0.25, 0.545, 0.47, 0.5], [1.15, 0.29, 0.72, 0.47, 0.55], [0.9, 0.32, 0.85, 0.47, 0.6]],
            glass: [[0.9, 0.32, 0.85, 0.47, 0.6], [0.7, 0.33, 0.888, 0.48, 0.62], [0.49, 0.33, 0.902, 0.5, 0.64], [0.27, 0.32, 0.895, 0.5, 0.65], [0.09, 0.3, 0.872, 0.52, 0.66], [0.0, 0.29, 0.858, 0.53, 0.66]],
            aft: [[0.0, 0.29, 0.858, 0.53, 0.66], [-0.27, 0.24, 0.793, 0.56, 0.66], [-0.41, 0.17, 0.754, 0.6, 0.67], [-0.53, 0.04, 0.715, 0.66, 0.69]],
            frames: [0.88, 0.16],
            posts: [[0.25, 0.53, 1.41], [0.31, 0.83, 0.92]],
            pilot: { z: 0.3, len: 1.1, h: 0.36, y: 0.58, w: 0.3 },
            p: 2.2,
            screenP: 2.6,
          }),
          // Kanopinin arkasında anten direği, telden dikey kuyruğun tepesine
          mastRod(0.85, -0.12, 0.97, -0.18, 0.01),
          tag(rod(v(0, 0.97, -0.18), v(0, 1.94, -5.86), 0.004, 3), 'dark'),
          // Lüleler: gövdenin altında yan yana, ortalarında ayarlı koni; arkada kirişin altında ısı kalkanı
          ...[1, -1].flatMap((s) => [
            tag(rod(v(s * 0.27, NY, NZ + 0.18), v(s * 0.27, NY, NZ - 0.04), 0.15, 12), 'dark'),
            tag(new THREE.CircleGeometry(0.13, sg(12)).rotateY(Math.PI).translate(s * 0.27, NY, NZ - 0.045), 'dark'),
            tag(body([[NZ + 0.02, 0.08], [NZ - 0.08, 0.06], [NZ - 0.14, 0.001]], 8, { x: s * 0.27, y: NY, smooth: true }), 'dark'),
          ]),
          tag(H.patch(1, -2.22, -3.5, -Math.PI / 2 - 0.3, -Math.PI / 2 + 0.3, 0.004), 'dark'),
          ...planWing(WR, { xh: 0.75, span: [2.83, 4.73] }),
          ...rowFlap(WR, 0.78, 2.78, 0.78),
          // Pitot borusu sancak kanat ucunda
          tag(rod(v(-4.9, wq[1] - 0.03, wq[2] - 0.05), v(-4.9, wq[1] - 0.03, wq[2] + 0.45), 0.012, 5), 'dark'),
          ...planWing(TR, { xh: 0.68, span: [0.05, 1.745], name: 'elevator' }),
          ...hingedFin(H, [[0.706,-3.872],[0.784,-4.159],[0.815,-4.337],[0.875,-4.574],[0.948,-4.752],[1.011,-4.829],[1.134,-4.975],[1.298,-5.162],[1.476,-5.362],[1.649,-5.558],[1.8,-5.731],[1.904,-5.845],[1.945,-5.891],[2.014,-5.964],[2.091,-6.068],[2.15,-6.196],[2.159,-6.264],[2.155,-6.333],[2.141,-6.401],[2.114,-6.478]], [[0.305,-6.515],[0.323,-6.615],[0.364,-6.729],[0.442,-6.856],[0.524,-6.929],[0.642,-6.979],[0.784,-7.011],[0.948,-7.025],[1.125,-7.016],[1.308,-6.984],[1.485,-6.934],[1.654,-6.866],[1.804,-6.784],[1.918,-6.706],[2.005,-6.629],[2.073,-6.551],[2.114,-6.478]], -6.469, 0.11, 0.04),
          // Tek burun tekeri, gövdeye toplanır
          ...noseWheel(-0.5, 1.8, -0.83, 1.86, 0.24, 0.12),
        ],
        props: [],
        // Savaş sonrası Sovyet uçaklarında gövdede yıldız yok, yalnız dikey kuyrukta ve kanatlarda (fotoğraflar)
        noFuselageMark: true,
        markZ: -4.4,
        markR: 0.3,
        emitters: [[0.27, NY, NZ - 0.1], [-0.27, NY, NZ - 0.1]],
        lights: [
          { p: [4.96, 0.273, -0.5], kind: 'red' },
          { p: [-4.96, 0.273, -0.5], kind: 'green' },
          { p: [0, 0.62, -6.99], kind: 'white' },
        ],
      };
    }
    case 'su9': {
      // Su-9 (1946, "K" uçağı), Kaboldy'nin üç görünüş çiziminden (Commons, CC BY-SA 3.0) ve fotoğraflardan. Çizim boyca %4 kısa:
      // boyuna ve dikey ölçek belgelenen boydan (10,546 m), açıklık ölçeği açıklıktan (11,2 m). Oval kesitli tek parça gövde,
      // sivri burunda üç top (ortada N-37, iki yanda NS-23), kabarcık kapak; düz, hafif dihedralli alçak kanat; kanat altında
      // iki RD-10 (Jumo 004B'nin Sovyet kopyası): girişte marş göbeği, kaportanın alt yarısı lülede biter, üst yarısı sivri bir
      // kaplamayla lülenin üstünden uzar. Uzun dikey kuyruk (büyütülmüş), yatay kuyruk gövdenin biraz üstünde dikey kuyrukta.
      // Burun tekeri çift (fotoğraflar), ana takım içe, gövdeye toplanır.
      const H = new JetHull([[4.259,0.01,-0.01,-0.08,-0.046],[4.203,0.07,0.06,-0.16,-0.05],[4.065,0.156,0.171,-0.236,-0.03],[3.88,0.231,0.259,-0.314,-0.03],[3.695,0.285,0.323,-0.379,-0.03],[3.51,0.336,0.374,-0.43,-0.03],[3.141,0.396,0.453,-0.508,-0.03],[2.771,0.44,0.513,-0.564,-0.02],[2.402,0.471,0.564,-0.61,-0.02],[2.032,0.494,0.6,-0.637,-0.01],[1.478,0.516,0.647,-0.656,0],[0.924,0.534,0.67,-0.66,0],[0.757,0.538,0.66,-0.66,0],[0.554,0.542,0.62,-0.66,0],[0,0.556,0.62,-0.656,0],[-0.924,0.551,0.62,-0.647,0],[-1.316,0.536,0.637,-0.63,0],[-1.848,0.52,0.624,-0.619,0],[-2.587,0.485,0.577,-0.58,0],[-3.326,0.431,0.531,-0.508,0.01],[-4.065,0.351,0.476,-0.425,0.03],[-4.619,0.267,0.448,-0.342,0.05],[-5.173,0.17,0.42,-0.27,0.07],[-5.543,0.11,0.402,-0.215,0.09],[-5.83,0.03,0.38,-0.15,0.11]] as JetSec[], 2.2, true, 2.1);
      const WR = [[0.451,-0.081,0.697,2.545,0.28],[0.556,-0.073,0.684,2.494,0.274],[0.678,-0.064,0.665,2.453,0.27],[0.9,-0.047,0.637,2.383,0.262],[1.349,-0.013,0.591,2.268,0.249],[2.123,0.046,0.503,2.065,0.227],[2.679,0.088,0.443,1.921,0.211],[3.346,0.138,0.37,1.746,0.192],[4.013,0.189,0.296,1.575,0.173],[4.68,0.239,0.222,1.4,0.154],[5.124,0.273,0.171,1.224,0.135],[5.236,0.281,0.157,1.136,0.125],[5.347,0.29,0.125,0.998,0.11],[5.458,0.298,0.051,0.776,0.085],[5.547,0.305,-0.055,0.508,0.056],[5.596,0.309,-0.222,0.139,0.02]] as WingRow[];
      const TR = [[0.06,0.693,-4.6,1.339,0.127],[0.269,0.693,-4.624,1.312,0.125],[1,0.693,-4.827,1.044,0.099],[1.532,0.693,-4.998,0.818,0.078],[1.625,0.693,-5.025,0.758,0.072],[1.852,0.693,-5.099,0.503,0.048],[1.954,0.693,-5.219,0.277,0.026],[1.985,0.693,-5.312,0.055,0.012]] as WingRow[];
      // RD-10 kaportası: alt yarısı yuvarlak (eksen y −0,66), üstü kanadın altına kalkan kaplama; z −2,03'te lüle, üst kaplama
      // lülenin üstünden sivri uca (z −2,37) uzar
      const NR = [[1.995,0.25,-0.4,-0.895,-0.647],[1.963,0.31,-0.34,-0.955,-0.647],[1.848,0.365,-0.3,-0.985,-0.647],[1.663,0.39,-0.235,-1.03,-0.652],[1.478,0.4,-0.185,-1.067,-0.66],[1.109,0.4,-0.097,-1.076,-0.66],[0.554,0.4,-0.009,-1.076,-0.66],[0,0.4,0.06,-1.076,-0.66],[-1.109,0.4,0.06,-1.076,-0.66],[-1.293,0.395,0.018,-1.067,-0.66],[-1.478,0.39,-0.088,-1.044,-0.66],[-1.663,0.38,-0.157,-1.002,-0.66],[-1.848,0.355,-0.203,-0.947,-0.65],[-2.02,0.32,-0.25,-0.89,-0.62],[-2.06,0.29,-0.262,-0.6,-0.45],[-2.14,0.23,-0.285,-0.43,-0.37],[-2.26,0.13,-0.318,-0.37,-0.345],[-2.374,0.01,-0.346,-0.35,-0.348]] as JetSec[];
      const NX = 2.123;
      const NA = -0.66;
      const pod = new JetHull(NR, 2.2, true);
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const podAt = (x: number): Geo[] => [1, -1].flatMap((s) => {
        const o = { x: s * x, y: NA + 0.013 };
        return [
          pod.geo(14, [false, false]).translate(s * x, 0, 0),
          // Giriş: koyu ağız, marş motorunun göbeği; lülede koyu çıkış ve ayarlı "soğan" koni
          tag(pod.disc(1.995, 1, 14).translate(s * x, 0, -0.012), 'dark'),
          body([[2.03, 0.001], [1.99, 0.05], [1.9, 0.085], [1.75, 0.095]], 8, { ...o, smooth: true }),
          tag(new THREE.CircleGeometry(0.22, sg(12)).rotateY(Math.PI).translate(s * x, NA - 0.02, -2.045), 'dark'),
          tag(body([[-1.98, 0.13], [-2.06, 0.12], [-2.12, 0.06], [-2.15, 0.001]], 8, { x: s * x, y: NA - 0.02, smooth: true }), 'dark'),
          // Kaportanın dış yanında soğutma ağızları
          ...(DETAIL ? [-0.82, -1.08].flatMap((zz) => [-0.78, -0.87, -0.95].map((yy) => tag(new THREE.SphereGeometry(1, sg(6), sg(4)).scale(0.012, 0.022, 0.035).translate(s * (x + pod.sideX(zz, yy) + 0.003), yy, zz), 'dark'))) : []),
        ];
      });
      const pq = rowAt(WR, 5.156);
      return {
        solids: [
          H.geo(14, [true, true]),
          // Burun: ortada 37 mm N-37, yanlarda iki 23 mm NS-23 (namlular burundan çıkar, yanlarda kabarık namlu kılıfı)
          tag(rod(v(0, 0.051, 4.12), v(0, 0.051, 4.457), 0.03, 6), 'dark'),
          tag(rod(v(0, 0.051, 4.4), v(0, 0.051, 4.46), 0.036, 6), 'dark'),
          ...[1, -1].flatMap((s) => [
            tag(rod(v(s * 0.256, 0.051, 3.5), v(s * 0.256, 0.051, 3.98), 0.02, 6), 'dark'),
            new THREE.SphereGeometry(1, sg(10), sg(6)).scale(0.05, 0.05, 0.2).translate(s * 0.27, 0.051, 3.58),
            tag(new THREE.SphereGeometry(1, sg(6), sg(4)).scale(0.012, 0.03, 0.06).translate(s * H.sideX(3.2, -0.25), -0.25, 3.2), 'dark'),
          ]),
          // Burun üstünde küçük telsiz direği; kokpit içi
          mastRod(0.62, 1.94, 0.71, 1.9, 0.01),
          tag(H.patch(1, 0.6, -1.0, Math.PI / 2 - 0.5, Math.PI / 2 + 0.5, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[0.757, 0.17, 0.64, 0.56, 0.6], [0.554, 0.23, 0.771, 0.56, 0.64], [0.254, 0.27, 0.942, 0.56, 0.68]],
            glass: [[0.254, 0.27, 0.942, 0.56, 0.68], [0.0, 0.275, 0.961, 0.56, 0.68], [-0.37, 0.275, 0.928, 0.56, 0.68], [-0.577, 0.27, 0.887, 0.56, 0.68], [-0.924, 0.23, 0.781, 0.56, 0.66], [-1.109, 0.18, 0.71, 0.56, 0.64]],
            aft: [[-1.1, 0.185, 0.713, 0.56, 0.64], [-1.25, 0.1, 0.662, 0.56, 0.62], [-1.33, 0.02, 0.638, 0.56, 0.62]],
            frames: [0.254, -0.577],
            posts: [[0.17, 0.64, 0.757], [0.27, 0.94, 0.254]],
            pilot: { z: -0.2, len: 1.1, h: 0.36, y: 0.62, w: 0.3 },
            p: 2.3,
            screenP: 2.5,
            rails: [0.62],
          }),
          // Kanopinin arkasından dikey kuyruğun tepesine anten teli
          mastRod(0.66, -1.24, 0.76, -1.26, 0.008),
          tag(rod(v(0, 0.76, -1.26), v(0, 2.3, -5.48), 0.004, 3), 'dark'),
          ...podAt(2.123),
          ...planWing(WR, { xh: 0.75, span: [3.2, 5.24] }),
          // İç flap gövde ile nacelle arasında; dış ayrık flap (hava freni olarak da açılır) nacelle ile kanatçık arasında
          ...rowFlap(WR, 0.62, 1.68, 0.78),
          ...rowFlap(WR, 2.6, 3.15, 0.78),
          // Pitot borusu iskele kanadının ucunda
          tag(rod(v(5.156, pq[1] - 0.03, pq[2] - 0.05), v(5.156, pq[1] - 0.03, pq[2] + 0.5), 0.012, 5), 'dark'),
          ...planWing(TR, { xh: 0.7, span: [0.06, 1.954], name: 'elevator' }),
          ...hingedFin(H, [[0.531,-3.695],[0.6,-3.88],[0.684,-4.065],[0.827,-4.249],[1.058,-4.434],[1.307,-4.619],[1.561,-4.804],[1.811,-4.988],[2.065,-5.173],[2.254,-5.358],[2.323,-5.543]], [[-0.194,-5.751],[-0.125,-5.912],[-0.009,-6.097],[0.139,-6.212],[0.323,-6.282],[0.647,-6.314],[0.97,-6.291],[1.293,-6.236],[1.811,-6.097],[2.166,-5.912],[2.3,-5.727],[2.328,-5.612]], -5.73, 0.12, 0.04),
          // Çift burun tekeri geriye, gövdeye toplanır
          ...noseWheel(-0.46, 3.3, -1.45, 3.363, 0.245, 0.1, 0.075),
        ],
        props: [],
        // Savaş sonrası Sovyet uçaklarında gövdede yıldız yok, yalnız dikey kuyrukta ve kanatlarda (fotoğraflar)
        noFuselageMark: true,
        markZ: -3.0,
        markR: 0.34,
        emitters: [[NX, NA - 0.02, -2.3], [-NX, NA - 0.02, -2.3]],
        lights: [
          { p: [5.6, 0.309, -0.28], kind: 'red' },
          { p: [-5.6, 0.309, -0.28], kind: 'green' },
          { p: [0, 0.647, -6.33], kind: 'white' },
        ],
      };
    }
    case 'pe8': {
      // Petlyakov Pe-8 (AM-35A'lı), üç görünüş çiziminden (yan 24,16, üst 24,4 piksel/m; açıklık 39,13 m) ve fotoğraflardan. Derin,
      // düz sırtlı gövde; burnun tamamı çift ShKAS'lı cam kubbe taret, altında navigatörün sık çerçeveli çene camı, yanlarda iki sıra
      // pencere. Kanadın hücum kenarı hizasında uzun camlı pilot kabini (iki sıra bölme ve tavan camı), sırtta kanadın arkasında
      // ShVAK'lı taret, kuyrukta ShVAK'lı cam kubbe. Dört AM-35A sıra motor, çene radyatörlü kaportalar, üç palalı pervaneler; iç
      // naseller derin: ana takım geriye nasele toplanır, naselin arka ucunda UBT'li nişancı yeri. Kuyruk tekeri de toplanır.
      const PH = 2.6, PT = 2.4;
      const H = new JetHull([[7.466,0.01,0.05,0.03,0.04],[7.419,0.267,0.297,-0.213,0.04],[7.323,0.447,0.47,-0.384,0.04],[7.184,0.598,0.615,-0.527,0.04],[7.01,0.707,0.72,-0.631,0.04],[6.814,0.768,0.779,-0.689,0.04],[6.676,0.78,0.786,-0.704,0.04],[6.262,0.83,0.849,-0.952,-0.05],[5.849,0.9,0.869,-1.118,-0.12],[5.435,0.95,0.89,-1.242,-0.17],[5.021,0.97,0.952,-1.345,-0.22],[4.607,0.98,1.014,-1.449,-0.27],[4.193,0.99,1.055,-1.531,-0.32],[4.027,0.99,1.076,-1.556,-0.33],[3.738,1,1.387,-1.614,-0.35],[3.406,1,1.676,-1.676,-0.37],[3.158,1,1.697,-1.718,-0.38],[1.709,1.01,1.697,-1.945,-0.45],[1.502,1.01,1.656,-1.978,-0.46],[1.337,1.01,1.366,-1.999,-0.47],[1.13,1.01,1.055,-2.028,-0.48],[0.054,1.02,1.014,-2.07,-0.5],[-1.188,1.02,1.014,-1.945,-0.5],[-2.016,1,1.014,-1.738,-0.45],[-2.844,0.98,1.035,-1.531,-0.4],[-4.085,0.95,1.055,-1.407,-0.35],[-5.327,0.92,1.035,-1.325,-0.3],[-8.638,0.82,0.981,-1.118,-0.2],[-10.294,0.79,0.973,-0.993,-0.15],[-11.95,0.76,0.952,-0.869,-0.1],[-13.605,0.7,0.931,-0.786,-0.05],[-14.433,0.68,0.869,-0.704,0],[-14.93,0.66,0.786,-0.621,0.05],[-15.062,0.65,0.78,-0.599,0.1],[-15.251,0.598,0.725,-0.543,0.1],[-15.418,0.506,0.629,-0.444,0.1],[-15.552,0.379,0.496,-0.307,0.1],[-15.644,0.226,0.336,-0.143,0.1],[-15.69,0.01,0.11,0.09,0.1]] as JetSec[], PH, true, PT);
      const WR = [[1.025,0.171,2.395,7.208,0.891],[1.393,0.18,2.355,6.924,0.853],[2.008,0.196,2.274,6.722,0.823],[3.238,0.229,2.152,6.479,0.783],[4.467,0.261,2.031,6.236,0.744],[5.697,0.293,1.828,5.871,0.691],[6.311,0.329,1.707,5.628,0.658],[7.541,0.422,1.525,5.345,0.616],[8.77,0.514,1.342,5.061,0.576],[10,0.607,1.14,4.697,0.527],[11.23,0.699,0.937,4.373,0.484],[12.459,0.791,0.735,4.009,0.437],[13.689,0.884,0.553,3.705,0.398],[14.918,0.976,0.371,3.401,0.36],[16.148,1.069,0.168,3.037,0.317],[17.377,1.161,-0.034,2.713,0.279],[18.197,1.223,-0.176,2.45,0.249],[18.689,1.26,-0.277,2.227,0.225],[19.057,1.288,-0.439,1.863,0.187],[19.303,1.306,-0.642,1.417,0.142],[19.467,1.318,-0.885,0.81,0.081],[19.57,1.326,-1.168,0.162,0.03]] as WingRow[];
      const TR = [[0.779,0.37,-10.805,3.158,0.316],[1.066,0.37,-10.927,3.563,0.356],[1.393,0.37,-11.068,3.745,0.375],[1.803,0.37,-11.23,3.665,0.366],[2.623,0.37,-11.554,3.28,0.328],[3.607,0.37,-11.939,2.774,0.277],[4.262,0.37,-12.182,2.45,0.245],[4.918,0.37,-12.425,2.126,0.213],[5.246,0.37,-12.567,1.883,0.188],[5.574,0.37,-12.769,1.518,0.152],[5.779,0.37,-12.992,1.053,0.105],[5.902,0.37,-13.235,0.567,0.057],[5.963,0.37,-13.437,0.162,0.02]] as WingRow[];
      // İç nasel (x 3,4): kaportanın altında radyatör çenesi, arkada takım yuvası, kanadın altında biten nişancı yeri
      const NRI = [[4.72,0.42,0.46,-0.38,0.04],[4.5,0.5,0.58,-0.5,0.03],[4.2,0.56,0.68,-0.62,0.02],[3.97,0.61,0.74,-0.86,0],[3.6,0.63,0.8,-1.2,-0.05],[3.0,0.65,0.85,-1.45,-0.1],[2.72,0.7,0.87,-1.55,-0.12],[2.6,0.66,0.86,-1.6,-0.14],[1.4,0.66,0.82,-1.85,-0.2],[0.3,0.66,0.76,-1.95,-0.25],[-1.0,0.66,0.62,-1.88,-0.3],[-1.7,0.64,0.45,-1.76,-0.35],[-2.05,0.6,0.3,-1.66,-0.45],[-2.35,0.48,0.1,-1.56,-0.6],[-2.52,0.34,-0.15,-1.49,-0.78],[-2.67,0.1,-0.75,-1.42,-1.1]] as JetSec[];
      // Dış nasel (x 7,6): kısa, kanadın ortasında biter
      const NRO = [[3.42,0.38,0.5,-0.26,0.12],[3.24,0.45,0.6,-0.42,0.1],[3.04,0.52,0.72,-0.62,0.08],[2.84,0.58,0.8,-0.8,0.06],[2.64,0.64,0.86,-0.95,0.04],[2.36,0.67,0.9,-1.05,0.02],[2.2,0.64,0.9,-1.06,0.02],[1.5,0.64,0.92,-1.08,0],[0.0,0.64,0.9,-1.0,0],[-0.4,0.45,0.78,-0.8,0.05],[-0.64,0.36,0.68,-0.6,0.1],[-0.8,0.2,0.58,-0.35,0.15],[-0.885,0.06,0.48,0.05,0.2]] as JetSec[];
      const NI = 3.4, NO = 7.6;
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      // Dış kanat düz sivrilir: ayrıntılı modelde de ara satırların bir kısmı atlanır (üçgen bütçesi)
      const WL = DETAIL ? WR.filter((_, i) => ![3, 5, 7, 9, 10, 12, 13, 15].includes(i)) : WR.filter((_, i) => i !== 2 && i !== 4 && i !== 9 && i !== 13 && i !== 17 && i !== 19);
      // Çizim pikselinden model ölçüsüne (yan görünüş: burun sağda)
      const Z = (X: number) => (X - 468.7) / 24.16;
      const Y = (Yd: number) => (146 - Yd) / 24.16;
      // Gövde yüzeyinde verilen yüksekliğin ve üstte verilen yanal uzaklığın açısı (ring'in tersi)
      const angY = (z: number, yv: number) => {
        const [, , top, bot, wy] = H.at(z);
        const up = yv >= wy;
        const k = Math.min(0.999, Math.abs(yv - wy) / (up ? top - wy : wy - bot)) ** ((up ? PT : PH) / 2);
        return (up ? 1 : -1) * Math.asin(k);
      };
      // Cam bölme: içi koyu, üstünde cam; aralarında kalan gövde boyası çerçevedir
      const pane = (s: number, z0: number, z1: number, a0: number, a1: number, n = 1): Geo[] => [
        tag(H.patch(s, z0, z1, a0, a1, 0.004, null, n), 'dark'),
        ...(DETAIL ? [tag(H.patch(s, z0, z1, a0, a1, 0.009, null, n), 'glass')] : []),
      ];
      const sidePane = (X0: number, X1: number, yTop: number, yBot: number): Geo[] => [1, -1].flatMap((s) => {
        const zm = (Z(X0) + Z(X1)) / 2;
        return pane(s, Z(X0), Z(X1), angY(zm, Y(yBot)), angY(zm, Y(yTop)));
      });
      // Kubbe (burun ve kuyruk taretleri): z dilimleri × açı dilimleri, iki yan; sık çerçeve
      const dome = (zs: [number, number][], bands: [number, number][]): Geo[] =>
        [1, -1].flatMap((s) => zs.flatMap(([z0, z1]) => bands.flatMap(([a0, a1]) => pane(s, z0, z1, a0, a1))));
      const DOME_BANDS: [number, number][] = DETAIL
        ? [[-1.52, -1.08], [-1.02, -0.6], [-0.54, -0.1], [-0.04, 0.4], [0.46, 0.9], [0.96, 1.52]]
        : [[-1.52, -0.6], [-0.54, 0.4], [0.46, 1.52]];
      // Burun tareti: kubbenin bütünü camlı, dört halka; tepede ve altta kesintisiz çerçeve
      const noseDome = dome(DETAIL ? [[6.7, 6.86], [6.9, 7.07], [7.11, 7.27], [7.31, 7.43]] : [[6.7, 7.07], [7.11, 7.43]], DOME_BANDS);
      // Navigatörün çene camı: burnun altında, alt kenara sarılan sık kafes (dört sütun, yanda üç sıra)
      const chin = DETAIL
        ? [[5.33, 5.6], [5.64, 5.92], [5.96, 6.24], [6.28, 6.56]].flatMap(([z0, z1]) => {
          const top = angY((z0 + z1) / 2, Y(165 - (z0 - 5.3) * 3.5));
          const step = (top + Math.PI / 2 - 0.08) / 3;
          return [1, -1].flatMap((s) => [0, 1, 2].flatMap((k) => pane(s, z0, z1, -Math.PI / 2 + 0.04 + k * step, -Math.PI / 2 + 0.04 + (k + 1) * step - 0.05)));
        })
        : [1, -1].flatMap((s) => pane(s, 5.33, 6.56, -Math.PI / 2 + 0.04, angY(5.9, Y(163))));
      // Kokpit: altı sütun, iki sıra yan cam ve tavan camı; ön cam iki parça
      const COLS = [[504.5, 512], [513, 520.5], [522.5, 529], [530, 536], [537.5, 543.5], [544.5, 550.5]];
      const cockpit = [
        ...COLS.flatMap(([X0, X1]) => [1, -1].flatMap((s) => {
          const z0 = Z(X0), z1 = Z(X1), zm = (z0 + z1) / 2;
          const lo = angY(zm, Y(120.5)), mid0 = angY(zm, Y(112.6)), mid1 = angY(zm, Y(111.6)), hi = angY(zm, Y(107));
          return [...pane(s, z0, z1, lo, mid0), ...pane(s, z0, z1, mid1, hi), ...(DETAIL ? pane(s, z0, z1, hi + 0.05, Math.PI / 2 - 0.035) : [])];
        })),
        ...[1, -1].flatMap((s) => {
          const z0 = Z(551.5), z1 = Z(563), lo = angY(Z(557), Y(119)), m = (lo + Math.PI / 2) / 2;
          return [...pane(s, z0, z1, lo, m - 0.03), ...pane(s, z0, z1, m + 0.03, Math.PI / 2 - 0.035)];
        }),
      ];
      // Burun yanlarında pencereler (taret arkasında üstte iki, altta iki), navigatörün tavan penceresi, kokpit altında küçük pencereler
      const windows = [
        ...sidePane(614.5, 621, 128.5, 136.5), ...sidePane(622, 628.5, 128.5, 136.5),
        ...sidePane(595.5, 603, 140.5, 152.5), ...sidePane(605, 612.5, 140.5, 152.5),
        ...(DETAIL ? [
          ...[[578, 584.5], [585.5, 592]].flatMap(([X0, X1]) => [1, -1].flatMap((s) => pane(s, Z(X0), Z(X1), Math.PI / 2 - 0.42, Math.PI / 2 - 0.04))),
          ...[[507, 512.5], [515, 520.5], [523, 528.5], [531, 536.5], [540, 545.5], [549, 554.5]].flatMap(([X0, X1]) => sidePane(X0, X1, 127.5, 132)),
          ...sidePane(291, 299, 150, 157),
        ] : []),
      ];
      const podI = new JetHull(NRI, 2.3);
      const podO = new JetHull(NRO, 2.3);
      // Kesiti biraz büyütülmüş ince halka (soğutma kapaklarının kenarı)
      const ring = (pod: JetHull, z: number, X: number) => {
        const [, w, t, b, wy] = pod.at(z);
        return tag(new JetHull([[z + 0.04, w + 0.014, t + 0.014, b - 0.014, wy], [z - 0.04, w + 0.014, t + 0.014, b - 0.014, wy]], 2.3, false).geo(10).translate(X, 0, 0), 'dark');
      };
      // Motor: nasel, kaporta ağzı, pervane göbeği, çene radyatörü, soğutma kapakları ve iki yanda altışar egzoz borusu
      const engine = (pod: JetHull, rows: JetSec[], X: number, spin: [number, number][], yT: number, zFlap: number, zEx: number): Geo[] => [
        pod.geo(8, [false, true]).translate(X, 0, 0),
        tag(pod.disc(rows[0][0], 1, 10).translate(X, 0, -0.02), 'dark'),
        spinnerRows(spin, yT, X),
        // Çene radyatörünün ağzı: kaportanın altında öne ve aşağı bakan eğik yüzde petek
        ...[1, -1].map((s) => tag(pod.patch(s, rows[1][0], rows[3][0] + 0.02, -Math.PI / 2, -Math.PI / 2 + 0.85, 0.004, null, 2).translate(X, 0, 0), 'dark')),
        ...(DETAIL ? [ring(pod, zFlap, X)] : []),
        ...[1, -1].flatMap((k) => Array.from({ length: DETAIL ? 6 : 3 }, (_, i) => {
          const z = zEx - i * (DETAIL ? 0.17 : 0.34);
          const p = pod.pt(z, 0.5, 0.02, k);
          return tag(new THREE.CylinderGeometry(0.035, 0.05, 0.12, sg(5)).rotateZ(-k * Math.PI / 2).rotateY(k * 0.5).translate(p[0] + X, p[1], p[2]), 'dark');
        })),
      ];
      // İç naselin arkasında nişancı yeri: alt yanlarda ve arkada camlar, geriye bakan UBT
      const nacGunner = (X: number): Geo[] => [
        ...[1, -1].flatMap((s) => [[-1.78, -2.08], [-2.12, -2.42]].flatMap(([z0, z1]) => [[-1.35, -0.95], [-0.88, -0.45]].flatMap(([a0, a1]) => [
          tag(podI.patch(s, z0, z1, a0, a1, 0.004, null, 1).translate(X, 0, 0), 'dark'),
          ...(DETAIL ? [tag(podI.patch(s, z0, z1, a0, a1, 0.009, null, 1).translate(X, 0, 0), 'glass')] : []),
        ]))),
        tag(rod(v(X, -1.4, -2.55), v(X, -1.46, -3.5), 0.018, 5), 'dark'),
        tag(new THREE.SphereGeometry(0.06, sg(6), sg(4)).translate(X, -1.41, -2.6), 'dark'),
      ];
      // Mürettebat: pilot ve yardımcı pilot kabinde, burun nişancısı, sırt ve kuyruk nişancıları, nasel nişancıları
      canopySink.push(
        { z: 3.0, len: 1.2, h: 0.5, y: 1.15, w: 0.62, bubble: true },
        { z: 1.95, len: 1.0, h: 0.48, y: 1.13, w: 0.62, bubble: true, crew: true },
        { z: 6.55, len: 0.8, h: 0.42, y: -0.2, w: 0.55, bubble: true, crew: true },
        { z: -2.76, len: 0.8, h: 0.36, y: 0.98, w: 0.45, bubble: true, crew: true },
        { z: -14.95, len: 0.7, h: 0.36, y: -0.15, w: 0.42, bubble: true, crew: true },
      );
      return {
        solids: [
          H.geo(14, [true, true]),
          ...noseDome,
          ...chin,
          ...cockpit,
          ...windows,
          // Burun taretinde çift ShKAS ve kubbenin taban halkası
          ...[1, -1].map((s) => tag(rod(v(s * 0.075, 0.17, 7.38), v(s * 0.075, 0.17, 7.86), 0.013, 5), 'dark')),
          tag(new THREE.TorusGeometry(0.78, 0.018, 3, sg(18)).scale(1, 0.95, 1).translate(0, 0.04, 6.676), 'dark'),
          // Sırt tareti: camlı kubbe, tabanında halka, iki çerçeve; arkaya bakan ShVAK
          ...turretDome(1.0, -2.76, 0.5, 0.92, [0, 1.42, -4.3], 0),
          tag(new THREE.TorusGeometry(0.5, 0.024, 3, sg(16)).rotateX(Math.PI / 2).translate(0, 1.02, -2.76), 'dark'),
          ...(DETAIL ? [0, Math.PI / 2].map((r) => tag(new THREE.TorusGeometry(0.505, 0.012, 3, sg(10), Math.PI).scale(1, 0.92, 1).rotateY(r).translate(0, 1.0, -2.76), 'dark')) : []),
          // Kuyruk tareti: cam kubbe, ShVAK
          ...dome(DETAIL ? [[-14.96, -15.13], [-15.17, -15.36], [-15.4, -15.56]] : [[-14.96, -15.36], [-15.4, -15.56]], DOME_BANDS),
          tag(new THREE.TorusGeometry(0.66, 0.018, 3, sg(16)).scale(1, 1.1, 1).translate(0, 0.08, -14.93), 'dark'),
          tag(rod(v(0, 0.2, -15.5), v(0, 0.2, -16.72), 0.02, 5), 'dark'),
          // Anten direkleri burnun üstünde, telleri dikey kuyruğun tepesine
          mastRod(0.87, 6.1, 2.19, 6.06, 0.025),
          mastRod(1.07, 4.32, 1.99, 4.3, 0.02),
          tag(rod(v(0, 2.19, 6.06), v(0, 4.42, -13.3), 0.004, 3), 'dark'),
          tag(rod(v(0, 1.99, 4.3), v(0, 4.4, -13.45), 0.004, 3), 'dark'),
          ...[NI, -NI].flatMap((X) => engine(podI, NRI, X, [[5.27, 0], [5.1, 0.2], [4.92, 0.31], [4.72, 0.37]], 0.04, 2.72, 4.15)),
          ...[NO, -NO].flatMap((X) => engine(podO, NRO, X, [[3.974, 0], [3.8, 0.18], [3.6, 0.28], [3.42, 0.33]], 0.12, 2.36, 2.95)),
          ...nacGunner(NI),
          ...nacGunner(-NI),
          ...planWing(WL, { xh: 0.8, span: [12.8, 18.4] }),
          ...rowFlap(WR, 1.05, 2.65, 0.8),
          ...rowFlap(WR, 4.15, 12.6, 0.8),
          ...planWing(TR, { xh: 0.6, span: [0.779, 5.902], name: 'elevator' }),
          ...hingedFin(H, [[0.952,-10.915],[1.076,-11.08],[1.573,-11.411],[2.07,-11.743],[2.566,-12.074],[3.063,-12.363],[3.56,-12.695],[3.974,-12.943],[4.305,-13.274],[4.47,-13.605],[4.512,-13.895]], [[0.911,-13.895],[0.911,-15.261],[1.076,-15.302],[1.325,-15.468],[1.573,-15.592],[1.821,-15.675],[2.07,-15.716],[2.815,-15.633],[3.56,-15.55],[4.015,-15.426],[4.263,-15.261],[4.429,-14.93],[4.512,-14.599],[4.512,-14.267],[4.512,-13.9]], -13.895, 0.4, 0.1),
          ...retractTailWheel(-14.392, -1.242, 0.33, 0.17, -0.704, -13.812),
        ],
        props: [{ z: 4.7, x: NI, y: 0.04, r: 1.95, blades: 3 }, { z: 4.7, x: -NI, y: 0.04, r: 1.95, blades: 3 }, { z: 3.4, x: NO, y: 0.12, r: 1.95, blades: 3 }, { z: 3.4, x: -NO, y: 0.12, r: 1.95, blades: 3 }],
        markZ: -8.6,
        markR: 0.6,
        soot: [[NI + 0.62, 0.35, 3.3, 2.4], [NI - 0.62, 0.35, 3.3, 2.4], [NO + 0.6, 0.45, 2.1, 2.2], [NO - 0.6, 0.45, 2.1, 2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [19.57, 1.326, -1.0], kind: 'red' },
          { p: [-19.57, 1.326, -1.0], kind: 'green' },
          { p: [0, 0.96, -15.3], kind: 'white' },
        ],
      };
    }
    case 'blenheim': {
      // Blenheim Mk IV, üç görünüş çiziminden (48,6 piksel/m). Kısa camlı burun, kanat önünde iki Mercury motoru, sırtta küçük kubbeli taret. Düz, sivrilen kanat, yüksek oval dikey kuyruk. Takım geriye nacelleye, kuyruk tekeri sabit.
      const H = new JetHull([[4.06,0.2,0.247,-0.309,-0.053],[2.92,0.58,0.544,-0.864,-0.216],[1.48,0.62,0.926,-0.748,0.022],[-0.16,0.62,0.926,-0.617,0.093],[-3.25,0.47,0.926,-0.35,0.237],[-6.54,0.155,0.866,0.206,0.509],[-7.88,0.03,0.761,0.37,0.55]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.55,-0.162,1.75,3.67,0.64],[0.7,-0.15,1.7,3.55,0.62],[2.6,0.002,1.55,3.3,0.52],[5,0.194,1.15,2.35,0.33],[7.5,0.394,0.55,1.15,0.2],[8.3,0.458,0.25,0.6,0.1],[8.58,0.48,-0.05,0.1,0.015]] as WingRow[];
      const TR = [[0.08,0.926,-6.3,1.75,0.16],[0.1,0.926,-6.3,1.75,0.16],[1.5,0.926,-6.6,1.35,0.13],[2.6,0.926,-7,0.8,0.09],[3,0.926,-7.3,0.25,0.04]] as WingRow[];
      const NR = [[2.719,0.45,0.98,-0.2,0.4],[1.381,0.5,1,-0.38,0.4],[-0.162,0.36,0.72,-0.55,0.1],[-1.5,0.04,0.05,-0.4,-0.15]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, 0, 0),
        tag(pod.disc(2.719, 1, 12).translate(s * x, 0, -0.08), 'dark'),
        spinnerRows([[3.027,0],[2.883,0.14],[2.719,0.2]], 0.4, s * x),
        ...[new THREE.TorusGeometry(0.36, 0.035, sg(4), sg(10)).translate(s * x, 0.4, 2.699)],
        ...[],
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 3.386, 2.04, Math.PI / 2 - 0.9, Math.PI / 2 + 0.9, 0.006), 'dark'),
          ...jetCanopy({ screen: BLEN_SCREEN, glass: BLEN_GLASS, aft: [[2.04,0.48,0.844,-0.206,0.309],[1.484,0.3,0.905,0,0.412]], frames: [], posts: [[0.05, -0.1, 3.3], [0.1, -0.05, 3.1]], pilot: { z: 2.821, len: 1.3, h: 0.34, y: 0.247, w: 0.3 }, p: 2.8 }),
          // Burnun alt yarısı metal, camlar üstte çerçeveli şerit; önde iki yanda bomba nişancısının penceresi (2026-12-10,
          // fotoğraflar: RAF Museum ve Kanada'daki Bolingbroke). Eskiden burnun üçte ikisi tek parça camdı.
          ...glazedNose(BLEN_GLASS, { p: 2.8, rings: [3.747, 3.42, 3.1, 2.76, 2.41, 2.04], ribs: [0.05, 0.75, Math.PI / 2], ribZ: [3.747, 1.998], metal: [[3.76, 1.99, -Math.PI / 2, 0.05]] }),
          ...glazedNose(BLEN_SCREEN, { p: 3.2, rings: [3.9], ribs: [0.05, 0.75, Math.PI / 2], ribZ: [4.056, 3.747], metal: [[4.06, 3.74, -Math.PI / 2, 0.05]], windows: [[4.02, 3.78, -0.8, -0.08]] }),
          ...podAt(2.3),
          ...planWing(WR, { xh: 0.76, span: [4.8,7.6] }),
          ...rowFlap(WR, 0.7, 4.7, 0.76),
          // Sırt tareti, kubbe ve iki tüfek
          tag(new THREE.SphereGeometry(0.42, sg(10), sg(6)).scale(1, 0.75, 1).translate(0, 0.926, -3.002), 'glass'),
          ...[0.05, -0.05].map((x) => tag(rod(new THREE.Vector3(x, 1.132, -3.002), new THREE.Vector3(x, 1.399, -3.598), 0.012, 5), 'dark')),
          mastRod(0.926, -0.368, 1.914, -0.43, 0.014),
          tag(rod(new THREE.Vector3(0, 1.914, -0.43), new THREE.Vector3(0, 2.366, -7.57), 0.004, 3), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.1,2.7], name: 'elevator' }),
          ...hingedFin(H, [[0.7,-6.335],[1.029,-6.644],[2.305,-7.467],[2.675,-7.94]], [[0.514,-8.187],[0.617,-8.804],[1.44,-8.845],[2.058,-8.64],[2.675,-8.084]], -7.94, 0.15, 0.05),
          ...fixedTailWheel(-7.2, -0.31, 0.18, 0.09, -0.12, -7),
          
        ],
        props: [{ z: 2.883, x: 2.3, y: 0.4, r: 1.6, blades: 3 }, { z: 2.883, x: -2.3, y: 0.4, r: 1.6, blades: 3 }],
        markZ: -3.8,
        markR: 0.4,
        soot: [[2.75,0.4,2,2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [8.6, 0.48, -0.1], kind: 'red' },
          { p: [-8.6, 0.48, -0.1], kind: 'green' },
          { p: [0,1.2,-8.2], kind: 'white' },
        ],
      };
    }
    case 'p40': {
      // P-40E, üç görünüş çiziminden (70,3 piksel/m). Derin çene radyatörü ve köpek balığı ağzı, sıra motor, çok çerçeveli kapak. Üçer makineli tüfek, takım geriye ve kanada yatarak toplanır.
      const H = new JetHull([[2.25,0.313,0.313,-0.327,-0.033],[1.85,0.406,0.465,-0.99,-0.32],[1.14,0.435,0.503,-1.123,-0.375],[0.42,0.464,0.541,-1.017,-0.3],[0,0.469,0.541,-0.854,-0.212],[-0.64,0.459,0.541,-0.833,-0.201],[-1.43,0.421,0.541,-0.808,-0.187],[-3.3,0.299,0.541,-0.748,-0.155],[-3.91,0.241,0.597,-0.69,-0.098],[-5.26,0.1,0.544,-0.499,-0.019],[-6.33,0.033,0.427,-0.398,-0.018]] as JetSec[], 2.5, true, 2.1);
      const WR = [[0.5,-0.55,0.14,3.627,0.42],[0.9,-0.508,-0.102,2.603,0.38],[2,-0.392,-0.159,2.048,0.31],[4,-0.182,-0.201,1.437,0.2],[5,-0.077,-0.216,1.067,0.13],[5.4,-0.035,-0.244,0.825,0.09],[5.6,-0.014,-0.429,0.398,0.05],[5.69,-0.005,-0.614,0.043,0.012]] as WingRow[];
      const TR = [[0.08,0.327,-5.294,1.678,0.128],[0.2,0.327,-5.337,1.635,0.124],[1,0.327,-5.621,1.351,0.101],[1.5,0.327,-5.834,0.925,0.086],[1.7,0.327,-6.048,0.498,0.08],[1.78,0.327,-6.19,0.142,0.078]] as WingRow[];
      return {
        solids: [
          H.geo(14, [true, true]),
          
          spinnerRows([[2.8,0],[2.68,0.16],[2.45,0.28],[2.28,0.32]], 0),
          ...stubRow(H, 6, 1.591, 0.19, 0, 0.04),
          tag(H.patch(1, -1.304, -3.302, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.642,0.173,0.541,0.14,0.381],[-1.354,0.2784,0.882,0.14,0.602]], glass: [[-1.354,0.2784,0.882,0.14,0.602],[-1.638,0.29,0.882,0.14,0.602],[-2.207,0.3,0.882,0.14,0.602],[-3.302,0.13,0.569,0.14,0.43]], aft: [[-3.262,0.12,0.559,0.14,0.43],[-3.442,0.078,0.539,0.14,0.43]], frames: [-1.354,-1.809,-2.207,-2.492,-2.876], posts: [[0.156,0.501,-0.642],[0.256,0.852,-1.354]], pilot: { z: -1.8, len: 1.35, h: 0.36, y: 0.32, w: 0.3 }, p: 3, rails: [1.15] }),
          
          tag(rod(new THREE.Vector3(0, 0.902, -1.851), new THREE.Vector3(0, 1.536, -6.261), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.78, span: [3.5,5.3] }),
          ...rowFlap(WR, 0.6, 3.45, 0.74),
          
          ...[1, -1].flatMap((s) => [[1.91,0.2],[2.15,0.2],[2.39,0.2]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          ...ellipseRad(0, -0.72, 1.961, 0.36, 0.22, 0.07, H),
          ...planWing(TR, { xh: 0.62, span: [0.2,1.6], name: 'elevator' }),
          ...hingedFin(H, [[0.427,-5.194],[0.569,-5.408],[1.422,-6.048],[1.536,-6.332]], [[-0.398,-6.332],[-0.356,-6.617],[-0.142,-6.972],[0.427,-7.072],[1.138,-6.83],[1.536,-6.375]], -6.29, 0.13, 0.05),
          ...retractTailWheel(-5.735, -0.754, 0.14, 0.07, -0.427, -5.621),
        ],
        props: [{ z: 2.203, y: 0, r: 1.69, blades: 3 }],
        markZ: -3,
        markR: 0.36,
        soot: [[0.46,0,1.705,2.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [5.71, -0.005, -0.635], kind: 'red' },
          { p: [-5.71, -0.005, -0.635], kind: 'green' },
          { p: [0, 0.427, -7.092], kind: 'white' },
        ],
      };
    }
    case 'pe2': {
      // Pe-2, üç görünüş çiziminden (67 piksel/m). Dar, uzun gövde, öne alınmış kokpit ve arkada nişancı; Klimov motorları çene radyatörlü kalın nacellerde. Yuvarlak uçlu iki dikey kuyruk, kanat altında kafes pike frenleri. Takım geriye nacelleye.
      const H = new JetHull([[4.64,0.05,0.09,-0.09,-0.007],[4.15,0.293,0.268,-0.333,-0.056],[3.33,0.479,0.492,-0.521,-0.055],[2.88,0.532,0.448,-0.561,-0.097],[1.61,0.669,0.471,-0.672,-0.146],[1.01,0.664,0.627,-0.683,-0.081],[-2.27,0.595,0.514,-0.746,-0.166],[-3.31,0.493,0.478,-0.668,-0.141],[-4.66,0.36,0.373,-0.567,-0.134],[-6,0.147,0.269,-0.395,-0.089],[-6.82,0.05,0.119,-0.299,-0.107]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.7,-0.47,1.581,3.553,0.48],[0.9,-0.45,1.536,3.388,0.46],[2.9,-0.25,1.312,2.911,0.37],[5,-0.04,1.043,2.194,0.26],[7,0.16,0.79,1.493,0.15],[8,0.26,0.64,1.089,0.09],[8.38,0.298,0.416,0.597,0.05],[8.58,0.318,0.148,0.06,0.012]] as WingRow[];
      const TR = [[0.08,0.179,-5.599,2.343,0.13],[0.15,0.179,-5.628,2.314,0.13],[1.5,0.179,-5.852,2.015,0.13],[2.4,0.179,-6.151,1.462,0.13],[2.55,0.179,-6.599,0.82,0.13]] as WingRow[];
      const NR = [[3.222,0.38,0,-1,-0.55],[1.984,0.65,0.07,-1.22,-0.55],[0.118,0.55,-0.05,-1.22,-0.6],[-1.524,0.3,-0.3,-1.1,-0.65],[-2.419,0.04,-0.62,-0.8,-0.7]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, 0, 0),
        tag(pod.disc(3.222, 1, 12).translate(s * x, 0, 0), 'dark'),
        spinnerRows([[3.924,0],[3.625,0.18],[3.193,0.3]], -0.52, s * x),
        ...[],
        ...Array.from({ length: 6 }, (_, i) => tag(new THREE.CylinderGeometry(0.035, 0.05, 0.13, sg(5)).rotateZ(-s * Math.PI / 2).rotateY(s * 0.55).translate(s * (x + 0.38 + 0.02), -0.3, 3.028 - i * 0.17), 'dark')),
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 2.929, 1.237, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({ screen: [[3.327,0.226,0.493,0.33,0.452],[2.879,0.3648,0.94,0.33,0.72]], glass: [[2.879,0.3648,0.94,0.33,0.72],[2.655,0.38,0.97,0.33,0.736],[1.685,0.4,0.97,0.33,0.736],[1.237,0.25,0.672,0.33,0.572]], aft: [[1.277,0.23,0.662,0.33,0.572],[1.097,0.15,0.642,0.33,0.572]], frames: [2.879,2.655,2.282,1.909,1.536], posts: [[0.203,0.453,3.327],[0.336,0.91,2.879]], pilot: { z: 2.431, len: 1.35, h: 0.36, y: 0.51, w: 0.3 }, p: 3, rails: [1.2] }),
          ...podAt(2.33),
          ...planWing(WR, { xh: 0.76, span: [4.8,7.6] }),
          ...rowFlap(WR, 0.7, 4.7, 0.76),
          ...[1, -1].flatMap((s) => joint(s > 0 ? 'airbrakeL' : 'airbrakeR', [s * 5.0, -0.19, 0.5], [tag(new THREE.BoxGeometry(2.4, 0.03, 0.26).translate(s * 5.0, -0.19, 0.38), 'dark')], false, [s, 0, 0])),
          tag(rod(new THREE.Vector3(0, 0.746, 1.237), new THREE.Vector3(0, 0.776, 0.491), 0.016, 5), 'dark'),
          ...[0.1, -0.1].map((x) => tag(rod(new THREE.Vector3(x, 0.075, 4.297), new THREE.Vector3(x, 0, 4.655), 0.015, 5), 'dark')),
          mastRod(0.896, 2.879, 1.716, 2.879, 0.012),
          ...planWing(TR, { xh: 0.6, span: [0.15,2.3], name: 'elevator' }),
          ...hingedFin(H, [[-0.373,-6.599],[0.299,-6.046],[0.821,-6.225],[1.373,-6.822]], [[-0.373,-6.897],[0.149,-7.494],[0.746,-7.569],[1.194,-7.27],[1.373,-6.897]], -6.822, 0.12, 0.05, 2.55, 'rudder'),
          ...hingedFin(H, [[-0.373,-6.599],[0.299,-6.046],[0.821,-6.225],[1.373,-6.822]], [[-0.373,-6.897],[0.149,-7.494],[0.746,-7.569],[1.194,-7.27],[1.373,-6.897]], -6.822, 0.12, 0.05, -2.55, 'rudderR'),
          ...fixedTailWheel(-5.449, -0.94, 0.24, 0.11, -0.328, -5.255),
          
        ],
        props: [{ z: 3.476, x: 2.33, y: -0.52, r: 1.55, blades: 3 }, { z: 3.476, x: -2.33, y: -0.52, r: 1.55, blades: 3 }],
        markZ: -2.9,
        markR: 0.44,
        soot: [[3,-0.3,2.5,2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [8.6, 0.318, 0.118], kind: 'red' },
          { p: [-8.6, 0.318, 0.118], kind: 'green' },
          { p: [0,0.1,-6.867], kind: 'white' },
        ],
      };
    }
    case 'yak3': {
      // Yak-3, üç görünüş silüetinden (34 piksel/m; ayrıntılar fotoğraflardan bilinen düzen). Çok küçük ve temiz: ince sıra
      // motor burnu, alçak damla kapak, kanat altında tek orta radyatör, kısa uçlu ahşap kanat. Takım içe, kuyruk tekeri
      // toplanır. Göbekten top, burun üstünde iki makineli tüfek.
      const H = new JetHull([[2.39,0.265,0.257,-0.257,-0.021],[1.76,0.331,0.37,-0.513,-0.106],[0.61,0.434,0.457,-0.686,-0.16],[-0.47,0.441,0.486,-0.751,-0.182],[-0.81,0.441,0.486,-0.771,-0.193],[-1.96,0.357,0.486,-0.79,-0.203],[-2.53,0.308,0.414,-0.8,-0.241],[-3.1,0.259,0.343,-0.715,-0.228],[-3.67,0.209,0.257,-0.629,-0.221],[-4.24,0.159,0.171,-0.543,-0.215],[-4.81,0.103,0.115,-0.458,-0.194],[-5.1,0.075,0.086,-0.409,-0.181],[-5.33,0.053,0.086,-0.371,-0.161]] as JetSec[], 2.4, true, 2.1);
      const WR = [[0.45,-0.42,0.524,2.177,0.34],[0.6,-0.404,0.494,2.059,0.32],[2,-0.257,0.259,1.53,0.24],[3.5,-0.099,0.024,1.059,0.15],[4.2,-0.026,-0.153,0.823,0.1],[4.5,0.006,-0.329,0.5,0.06],[4.6,0.016,-0.535,0.089,0.02]] as WingRow[];
      const TR = [[0.08,0.229,-4.418,1.058,0.088],[0.7,0.229,-4.447,1,0.074],[1.25,0.229,-4.594,0.735,0.061],[1.5,0.229,-4.8,0.353,0.056],[1.57,0.229,-4.947,0.088,0.054]] as WingRow[];
      const rad = new JetHull([[0.15, 0.22, -0.5, -0.72, -0.6], [0.0, 0.3, -0.5, -0.84, -0.66], [-0.75, 0.3, -0.5, -0.88, -0.66], [-1.25, 0.27, -0.5, -0.76, -0.62], [-1.75, 0.12, -0.5, -0.56, -0.52]], 3, false);
      const duct = new JetHull([[0.15, 0.18, -0.54, -0.7, -0.6], [-0.15, 0.17, -0.55, -0.68, -0.6]], 2.4, false);
      return {
        solids: [
          H.geo(14, [true, true]),
          spinnerRows([[2.7, 0], [2.55, 0.11], [2.33, 0.22], [2.1, 0.26]], 0),
          ...stubRow(H, 6, 1.55, 0.14, 0.05, 0.033),
          ...[1, -1].map((s) => tag(new THREE.BoxGeometry(0.035, 0.03, 0.55).translate(s * 0.1, H.topY(1.35, 0.1) + 0.006, 1.35), 'dark')),
          tag(H.patch(1, -0.32, -1.65, Math.PI / 2 - 0.72, Math.PI / 2 + 0.72, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[-0.471, 0.16, 0.51, 0.18, 0.34], [-0.55, 0.26, 0.75, 0.18, 0.44]],
            glass: [[-0.55, 0.26, 0.75, 0.18, 0.44], [-0.9, 0.28, 0.77, 0.18, 0.44], [-1.3, 0.26, 0.74, 0.18, 0.44], [-1.75, 0.15, 0.53, 0.18, 0.38]],
            aft: [[-1.7, 0.14, 0.54, 0.2, 0.38], [-1.95, 0.04, 0.46, 0.2, 0.36]],
            frames: [-0.56, -1.27],
            posts: [[0.15, 0.42, -0.471], [0.24, 0.72, -0.55]],
            pilot: { z: -1.1, len: 1.3, h: 0.34, y: 0.33, w: 0.27 },
          }),
          ...planWing(WR, { xh: 0.76, span: [2.55, 4.2] }),
          ...rowFlap(WR, 0.55, 2.5, 0.76),
          underPaint(rad.geo(12)),
          tag(duct.geo(8), 'dark'),
          radFace(duct.disc(-0.15, 1, 8), 0, 0.07),
          ...planWing(TR, { xh: 0.6, span: [0.08, 1.35], name: 'elevator' }),
          ...hingedFin(H, [[0.229,-3.9],[0.429,-4.3],[0.914,-4.671],[1.229,-4.957]], [[-0.343,-5.186],[0,-5.643],[0.571,-5.757],[1,-5.529],[1.286,-5.1]], -5.043, 0.1, 0.04),
          ...retractTailWheel(-4.871, -0.617, 0.13, 0.07, -0.4, -4.671),
        ],
        props: [{ z: 2.3, y: 0, r: 1.42, blades: 3 }],
        markZ: -2.6,
        markR: 0.4,
        soot: [[0.38, 0.05, 1.0, 2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [4.61, 0.016182576352557265, -0.594], kind: 'red' },
          { p: [-4.61, 0.016182576352557265, -0.594], kind: 'green' },
          { p: [0, 0.429, -5.786], kind: 'white' },
        ],
      };
    }
    case 'tu2': {
      // Tupolev Tu-2S, Kaboldy'nin üç görünüş çiziminden (194 piksel/m; açıklık 18,86 m, boy 13,8 m) ve fotoğraflardan. Burun sık
      // çerçeveli camlı (navigatör-bombacı); arkasında basamaklı uzun kabin: önde pilot, arkasında geriye bakan navigatör ve kabinin
      // arkasından çıkan UBT. Sırtta telsizcinin camlı kapağı ve UBT'si, karında basamaklı nişancı yeri ve UBT; arka gövdenin yanında
      // üç yuvarlak pencere. ASh-82FN yıldız motorları uzun nasellerde: kaportanın üstünde yağ soğutucu ağzı, kanadın üstünde iniş
      // takımını alan kambur kaplama firar kenarını aşar. Üç palalı pervane. Dihedralli yatay kuyruğun uçlarında oval iki dikey
      // kuyruk. Ana takım geriye nasele, kuyruk tekeri gövdeye toplanır; bomba bölmesi kanadın altında, iki kapaklı.
      const PH = 2.3, PT = 2.1;
      const H = new JetHull([[4.598,0.012,-0.12,-0.17,-0.145],[4.577,0.09,-0.04,-0.23,-0.14],[4.536,0.144,0.005,-0.273,-0.13],[4.485,0.186,0.072,-0.33,-0.13],[4.381,0.245,0.17,-0.412,-0.12],[4.253,0.296,0.263,-0.485,-0.11],[4.124,0.34,0.345,-0.536,-0.1],[3.969,0.392,0.433,-0.588,-0.09],[3.814,0.43,0.51,-0.629,-0.08],[3.608,0.474,0.598,-0.675,-0.06],[3.454,0.505,0.655,-0.701,-0.05],[3.299,0.526,0.7,-0.727,-0.04],[2.99,0.559,0.75,-0.753,-0.02],[2.835,0.565,0.76,-0.753,0],[2.32,0.593,0.76,-0.753,0],[1.804,0.608,0.76,-0.753,0],[0.515,0.619,0.765,-0.753,0],[-1.031,0.63,0.758,-0.753,0],[-2.062,0.64,0.758,-0.753,0],[-2.423,0.63,0.758,-0.753,0],[-2.732,0.615,0.62,-0.753,-0.02],[-4.124,0.61,0.62,-0.753,-0.05],[-4.33,0.6,0.445,-0.753,-0.05],[-5.155,0.577,0.44,-0.753,-0.07],[-5.928,0.53,0.44,-0.753,-0.08],[-6.366,0.5,0.44,-0.582,-0.06],[-6.701,0.472,0.437,-0.541,-0.05],[-7.216,0.4,0.43,-0.49,-0.04],[-7.732,0.333,0.4,-0.428,-0.03],[-8.247,0.263,0.37,-0.366,-0.01],[-8.763,0.17,0.335,-0.284,0.02],[-9.021,0.15,0.304,-0.232,0.03],[-9.134,0.06,0.24,-0.17,0.035],[-9.191,0.01,0.12,-0.04,0.035]] as JetSec[], PH, true, PT);
      const WR = [[0.6,-0.02,1.093,3.67,0.52],[0.98,-0.02,1.093,3.619,0.51],[1.75,-0.02,1.093,3.505,0.49],[2.5,-0.02,1.1,3.4,0.47],[3.3,0.004,1.124,3.289,0.44],[3.53,0.022,1.07,3.199,0.43],[4.56,0.103,0.91,2.797,0.37],[5.59,0.184,0.76,2.409,0.31],[6.62,0.265,0.611,2.08,0.26],[7.66,0.347,0.461,1.693,0.21],[8.71,0.43,0.312,1.307,0.16],[8.969,0.45,0.284,1.144,0.14],[9.227,0.47,0.196,0.814,0.11],[9.33,0.478,0.103,0.588,0.08],[9.433,0.486,-0.08,0.21,0.04]] as WingRow[];
      // Yatay kuyruk 7° dihedralli; uçları dikey kuyrukların biraz ötesine
      const TR = [[0.4,0.22,-6.959,2.062,0.2],[1,0.294,-7.092,1.841,0.18],[1.8,0.392,-7.272,1.541,0.15],[2.474,0.475,-7.423,1.289,0.13],[2.66,0.497,-7.47,1.22,0.12],[2.7,0.502,-7.48,1.19,0.11]] as WingRow[];
      // Nasel: kaporta, arkasında kanadın üstünde kambur (teker yuvası), altta firar kenarını aşan koni
      const NR = [[3.015,0.56,0.38,-0.74,-0.18],[2.95,0.63,0.45,-0.81,-0.18],[2.835,0.645,0.474,-0.835,-0.18],[1.16,0.645,0.474,-0.86,-0.19],[0.773,0.65,0.55,-0.876,-0.2],[0.515,0.65,0.64,-0.876,-0.18],[0.258,0.65,0.82,-0.876,-0.12],[0,0.64,0.866,-0.876,-0.1],[-0.515,0.6,0.778,-0.876,-0.12],[-1.031,0.55,0.619,-0.876,-0.16],[-1.546,0.42,0.36,-0.876,-0.22],[-2.062,0.28,0.14,-0.87,-0.3],[-2.32,0.2,0.077,-0.79,-0.33],[-2.577,0.13,-0.02,-0.68,-0.36],[-2.835,0.06,-0.22,-0.55,-0.39],[-2.97,0.015,-0.36,-0.45,-0.41]] as JetSec[];
      const NX = 2.655;
      const NY = -0.18;
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 3 && i !== 11 && i !== 13);
      const Z = (X: number) => (1000 - X) / 194;
      const Y = (Yd: number) => (517 - Yd) / 194;
      // Gövde yüzeyinde verilen yüksekliğin açısı (ring'in tersi)
      const angY = (z: number, yv: number) => {
        const [, , top, bot, wy] = H.at(z);
        const up = yv >= wy;
        const k = Math.min(0.999, Math.abs(yv - wy) / (up ? top - wy : wy - bot)) ** ((up ? PT : PH) / 2);
        return (up ? 1 : -1) * Math.asin(k);
      };
      // Cam bölme: içi koyu, üstünde cam; aralarında kalan gövde boyası çerçevedir
      const pane = (s: number, z0: number, z1: number, a0: number, a1: number, n = 1): Geo[] => [
        tag(H.patch(s, z0, z1, a0, a1, 0.004, null, n), 'dark'),
        ...(DETAIL ? [tag(H.patch(s, z0, z1, a0, a1, 0.009, null, n), 'glass')] : []),
      ];
      const both = (f: (s: number) => Geo[]): Geo[] => [1, -1].flatMap(f);
      // Burun camı (çizimdeki kafes): uçta dört bant; ortada yatay çerçevenin üstünde iki, altında iki sıra iki sütun;
      // arkada alt sıralar ve yanda üst pencere
      const FRAME = Y(548);
      const lowRows = (z: number): [number, number][] => [[angY(z, Y(603)), angY(z, Y(553))], [-1.52, angY(z, Y(609))]];
      const noseCone = DETAIL
        ? [
          ...both((s) => [[-1.5, -0.88], [-0.74, -0.1], [0.04, 0.7], [0.84, 1.5]].flatMap(([a0, a1]) => pane(s, Z(114), Z(166), a0, a1, 2))),
          ...both((s) => [[angY(Z(240), FRAME) + 0.05, 0.7], [0.84, 1.5]].flatMap(([a0, a1]) => pane(s, Z(176), Z(304), a0, a1, 2))),
          ...both((s) => [[174, 232], [240, 306], [312, 372], [382, 415]].flatMap(([X0, X1]) => lowRows(Z((X0 + X1) / 2)).flatMap(([a0, a1]) => pane(s, Z(X0), Z(X1), a0, a1)))),
          ...both((s) => pane(s, Z(312), Z(356), angY(Z(334), FRAME) + 0.03, 1.52)),
          ...both((s) => pane(s, Z(362), Z(430), angY(Z(396), Y(432)), angY(Z(396), Y(398)))),
        ]
        : [
          ...both((s) => pane(s, Z(112), Z(168), -1.5, 1.52, 2)),
          ...both((s) => pane(s, Z(174), Z(356), angY(Z(260), FRAME) + 0.03, 1.52, 2)),
          ...both((s) => pane(s, Z(174), Z(415), -1.52, angY(Z(300), Y(553)), 2)),
        ];
      // Arka gövdenin yanında üç yuvarlak pencere; karın nişancısının yan pencereleri
      const port = (z: number, y: number, r: number): Geo[] => both((s) => {
        const x = H.sideX(z, y);
        return [
          tag(new THREE.CircleGeometry(r, sg(10)).rotateY((s * Math.PI) / 2).translate(s * (x + 0.004), y, z), 'dark'),
          ...(DETAIL ? [tag(new THREE.CircleGeometry(r, sg(10)).rotateY((s * Math.PI) / 2).translate(s * (x + 0.009), y, z), 'glass')] : []),
        ];
      });
      const sidePane = (X0: number, X1: number, yTop: number, yBot: number): Geo[] => both((s) => {
        const zm = (Z(X0) + Z(X1)) / 2;
        return pane(s, Z(X0), Z(X1), angY(zm, Y(yBot)), angY(zm, Y(yTop)));
      });
      // Telsizcinin sırt camı: tabanı düz kubbe, önü eğik, arkası yarım daire; çerçeveler halka ve iki boyuna çubuk
      const DG = new JetHull([[-2.47,0.3,0.74,0.36,0.36],[-2.6,0.38,0.758,0.36,0.36],[-3.196,0.4,0.758,0.36,0.36],[-3.608,0.4,0.732,0.36,0.36],[-3.866,0.38,0.68,0.36,0.36],[-4.072,0.3,0.6,0.38,0.38],[-4.2,0.2,0.52,0.4,0.4],[-4.278,0.05,0.46,0.43,0.43]] as JetSec[], 2.6);
      const dgBand = (z: number) => {
        const [, w, t, b, wy] = DG.at(z);
        const g = (zz: number): JetSec => [zz, w + 0.012, t + 0.012, b, wy];
        return tag(new JetHull([g(z + 0.02), g(z - 0.02)], 2.6, false).geo(10), 'dark');
      };
      const dgRails = (DETAIL ? [0.6, 1.1] : [0.8]).flatMap((a) => both((s) => [tag(rod(v(...DG.pt(-2.6, a, 0.006, s)), v(...DG.pt(-3.866, a, 0.006, s)), 0.012, 4), 'dark')]));
      // Bomba bölmesi: kanadın altında; iki kapak yan kenarlarından menteşeli, açılınca koyu bölme görünür
      const BZ0 = 1.2;
      const BZ1 = -1.9;
      const BA = 0.5;
      const BOT = -Math.PI / 2;
      const bay: Geo[] = [
        tag(H.patch(1, BZ0, BZ1, BOT - BA, BOT + BA, 0.004), 'dark'),
        ...[1, -1].flatMap((sd) => {
          const a0 = sd > 0 ? BOT : BOT - BA;
          const a1 = sd > 0 ? BOT + BA : BOT;
          const hp = H.pt((BZ0 + BZ1) / 2, sd > 0 ? a1 : a0, 0.01, 1);
          return joint(sd > 0 ? 'bayL' : 'bayR', [hp[0], hp[1], (BZ0 + BZ1) / 2], [H.patch(1, BZ0, BZ1, a0, a1, 0.012, -0.03)], false, [0, 0, sd]);
        }),
      ];
      const pod = new JetHull(NR, 2.2);
      const scoop = new JetHull([[1.9, 0.07, 0.66, 0.42, 0.55], [1.82, 0.11, 0.745, 0.42, 0.58], [1.25, 0.11, 0.745, 0.42, 0.58], [1.05, 0.05, 0.6, 0.46, 0.52]] as JetSec[], 2.4);
      const podAt = (s: number): Geo[] => [
        pod.geo(14, [false, true]).translate(s * NX, 0, 0),
        // Kaporta ağzı: içte koyu boru, dipte motor yüzü ve silindirler (14 silindirli, çift sıra)
        tag(new JetHull([[3.015, 0.53, 0.35, -0.71, NY], [2.9, 0.52, 0.34, -0.7, NY]], 2.2, false).geo(12).translate(s * NX, 0, 0), 'dark'),
        tag(pod.disc(3.015, 1, 12).translate(s * NX, 0, -0.12), 'dark'),
        ...(DETAIL ? Array.from({ length: 14 }, (_, i) => {
          const a = (i / 14) * Math.PI * 2;
          return tag(new THREE.BoxGeometry(0.09, 0.1, 0.1).rotateZ(a).translate(s * NX + Math.cos(a) * 0.32, NY + Math.sin(a) * 0.32, 2.93), 'dark');
        }) : []),
        spinnerRows([[3.64, 0], [3.6, 0.1], [3.5, 0.2], [3.33, 0.28], [3.12, 0.32], [3.015, 0.33]], NY, s * NX),
        // Kaportanın arka kenarı (soğutma kapakları)
        ...(DETAIL ? [tag(new JetHull([[1.2, 0.656, 0.485, -0.871, -0.19], [1.14, 0.65, 0.479, -0.866, -0.19]], 2.2, false).geo(14).translate(s * NX, 0, 0), 'dark')] : []),
        // Kaportanın üstünde yağ soğutucu ağzı (önü kafesli), yan üstlerinde iki karbüratör hava ağzı
        scoop.geo(8, [false, true]).translate(s * NX, 0, 0),
        radFace(scoop.disc(1.86, 1, 8).translate(s * NX, 0, 0), 0.05, 0.045),
        ...[1, -1].map((k) => {
          const p = pod.pt(2.76, 0.83, -0.02, k);
          return tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.08, 0.06, 0.13).translate(p[0] + s * NX, p[1], p[2]), 'dark');
        }),
        // Egzoz boruları kaportanın arkasında iki yanda: arkaya ve dışa
        ...[1, -1].flatMap((k) => [0.05, -0.25].map((a) => {
          const p = pod.pt(1.45, a, 0.0, k);
          return tag(rod(v(p[0] + s * NX - k * 0.05, p[1], p[2] + 0.1), v(p[0] + s * NX + k * 0.05, p[1] - 0.06, p[2] - 0.32), 0.05, 6), 'dark');
        })),
      ];
      // Navigatör pilotun arkasında geriye bakar; telsizci sırt camında
      canopySink.push({ z: 0.95, len: 0.9, h: 0.36, y: 0.58, w: 0.42, bubble: true, crew: true }, { z: -3.35, len: 0.9, h: 0.34, y: 0.4, w: 0.42, bubble: true, crew: true });
      const FIN: [number, number][] = [[-0.232,-7.68],[-0.144,-7.423],[0.036,-7.216],[0.345,-7.139],[0.758,-7.165],[1.119,-7.242],[1.376,-7.32],[1.634,-7.448],[1.892,-7.577],[2.021,-7.732],[2.062,-7.887]];
      const RUD: [number, number][] = [[-0.247,-8.04],[-0.119,-8.402],[0.139,-8.66],[0.448,-8.763],[0.706,-8.711],[1.119,-8.557],[1.376,-8.454],[1.634,-8.351],[1.943,-8.144],[2.021,-8.067]];
      return {
        solids: [
          H.geo(16, [false, true]),
          ...noseCone,
          // Kokpit içi ve basamaklı uzun kabin (pilot önde, navigatör arkada); geriye bakan UBT kabinin arkasından çıkar
          tag(H.patch(1, 3.0, 0.55, Math.PI / 2 - 0.75, Math.PI / 2 + 0.75, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[3.299, 0.22, 0.7, 0.44, 0.6], [3.015, 0.33, 0.995, 0.44, 0.72], [2.835, 0.42, 1.1, 0.44, 0.76]],
            glass: [[2.835, 0.42, 1.1, 0.44, 0.76], [2.577, 0.48, 1.12, 0.44, 0.78], [2.062, 0.5, 1.12, 0.44, 0.8], [1.546, 0.49, 1.08, 0.44, 0.8], [1.289, 0.46, 1.02, 0.44, 0.8], [1.031, 0.42, 0.965, 0.46, 0.78], [0.773, 0.36, 0.9, 0.5, 0.76]],
            aft: [[0.8, 0.37, 0.9, 0.55, 0.76], [0.515, 0.3, 0.82, 0.6, 0.72], [0.258, 0.2, 0.775, 0.62, 0.7]],
            frames: [2.706, 2.268, 1.856, 1.418, 1.03],
            posts: [[0.2, 0.69, 3.299], [0.4, 1.08, 2.835]],
            pilot: { z: 2.3, len: 1.2, h: 0.38, y: 0.62, w: 0.42 },
            p: 3,
            screenP: 2.6,
            rails: DETAIL ? [0.4, 1.15] : [0.4],
          }),
          tag(new THREE.BoxGeometry(0.12, 0.1, 0.22).translate(0, 0.9, 0.8), 'dark'),
          tag(rod(v(0, 0.887, 0.825), v(0, 1.093, -0.103), 0.016, 5), 'dark'),
          // Telsizcinin sırt camı ve UBT'si
          tag(DG.geo(10, [true, true]), 'glass'),
          ...[-2.758, -3.144, -3.866].map(dgBand),
          ...dgRails,
          tag(new THREE.BoxGeometry(0.1, 0.1, 0.2).translate(0, 0.52, -3.98), 'dark'),
          tag(rod(v(0, 0.541, -4.072), v(0, 0.56, -5.077), 0.016, 5), 'dark'),
          // Karında basamaklı nişancı yeri: camlı alt kapak, yanlarda iki pencere, arkaya bakan UBT
          ...pane(1, -5.93, -6.37, -Math.PI / 2 - 0.55, -Math.PI / 2 + 0.55, 2),
          tag(rod(v(0, -0.613, -6.38), v(0, -0.67, -7.01), 0.016, 5), 'dark'),
          ...(DETAIL ? [...sidePane(2105, 2155, 635, 652), ...sidePane(2183, 2218, 632, 648)] : []),
          ...[Z(2125), Z(2180), Z(2233)].flatMap((z) => port(z, Y(545), 0.1)),
          ...bay,
          // Kanat köklerinde iki ShVAK
          ...both((s) => [tag(rod(v(s * 0.95, -0.06, 0.95), v(s * 0.95, -0.06, 1.3), 0.02, 5), 'dark')]),
          // Anten direği kabinin önünde, telleri iki dikey kuyruğun tepesine
          mastRod(1.1, 2.835, 1.588, 2.8, 0.022),
          ...both((s) => [tag(rod(v(0, 1.588, 2.8), v(s * 2.66, 2.0, -7.9), 0.004, 3), 'dark')]),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.8, span: [5.9, 8.95] }),
          ...rowFlap(WR, 0.65, 1.95, 0.78),
          ...rowFlap(WR, 3.4, 5.85, 0.78),
          ...planWing(TR, { xh: 0.53, span: [0.45, 2.6], name: 'elevator' }),
          ...hingedFin(H, FIN, RUD, -8.015, 0.11, 0.06, 2.66, 'rudder'),
          ...hingedFin(H, FIN, RUD, -8.015, 0.11, 0.06, -2.66, 'rudderR'),
          ...retractTailWheel(-7.64, -0.737, 0.21, 0.12, -0.35, -7.25),
        ],
        props: [{ z: 3.3, x: NX, y: NY, r: 1.9, blades: 3 }, { z: 3.3, x: -NX, y: NY, r: 1.9, blades: 3 }],
        markZ: -5.0,
        markY: 0.0,
        markR: 0.42,
        soot: [[NX + 0.62, -0.3, 1.5, 2.0], [NX - 0.62, -0.3, 1.5, 2.0]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [9.43, 0.486, -0.15], kind: 'red' },
          { p: [-9.43, 0.486, -0.15], kind: 'green' },
          { p: [0, 0.12, -9.19], kind: 'white' },
        ],
      };
    }
    case 'a20': {
      // A-20G Havoc (G-20 ve sonrası), Kaboldy'nin A-20K üç görünüş çiziminden (139,2 piksel/m; açıklık 18,68 m) ve oyun
      // görüntülerinden. Derin, yanları düz gövde; camsız küt silah burnu (ucu yüksekliğin ortasında, üstü dolgun): altı 12,7 mm,
      // üstte ve ortada ikişer namlu burnun ucundan çıkar, altta yanlarda ikisi oluklarda (2-2-2). Tek pilotun çerçeveli kabini,
      // arkasında kabin yüksekliğinde sırt; sırt taretin hemen önünde alçalır, Martin 250CE elektrikli sırt tareti (düz tepeli,
      // çerçeveli cam kubbe; iki 12,7 mm kubbenin iki yanından geriye), karında tünel silahı. R-2600 Cyclone motorları uzun
      // nasellerde: kaportanın tepesinde karbüratör ağzı, iki yanında ikişer çift kısa egzoz ağzı, soğutma kapakları kanadın hücum
      // kenarının gerisinde; nasel kuyrukları firar kenarını çok aşar. Ana takım geriye nasele, tekerin içinde tek bacak; açık
      // kapaklar açık gri. Burun takımı arkaya, uzun yuvasının iki kapağı açıkken yanlarda sarkar. Yatay kuyruk ~11° dihedralli.
      // Bomba bölmesi kanadın altında, iki kapaklı.
      const PH = 3.5, PT = 3.2;
      const H = new JetHull([[5.632,0.03,-0.08,-0.16,-0.12],[5.61,0.17,0.06,-0.29,-0.15],[5.56,0.25,0.15,-0.37,-0.17],[5.48,0.32,0.22,-0.45,-0.2],[5.36,0.39,0.3,-0.52,-0.225],[5.2,0.45,0.37,-0.58,-0.25],[5,0.505,0.44,-0.64,-0.26],[4.75,0.545,0.5,-0.71,-0.29],[4.45,0.575,0.55,-0.79,-0.31],[4.15,0.597,0.59,-0.86,-0.31],[3.85,0.612,0.62,-0.915,-0.24],[3.55,0.621,0.645,-0.965,-0.13],[3.3,0.625,0.665,-1,-0.06],[3.053,0.625,0.7,-1.042,-0.02],[2.766,0.625,0.7,-1.049,0],[-1.545,0.625,0.7,-1.049,0],[-2.407,0.625,0.733,-1.049,-0.05],[-2.981,0.625,0.733,-1.02,-0.06],[-3.556,0.618,0.733,-0.963,-0.06],[-4.131,0.611,0.733,-0.884,-0.05],[-4.705,0.596,0.733,-0.79,-0.04],[-5.28,0.568,0.726,-0.69,-0.02],[-5.855,0.517,0.718,-0.589,0.02],[-6.43,0.438,0.704,-0.474,0.08],[-7.004,0.381,0.69,-0.381,0.13],[-7.579,0.33,0.668,-0.295,0.18],[-8.154,0.287,0.647,-0.151,0.24],[-8.728,0.237,0.618,0.108,0.33],[-9.016,0.136,0.539,0.251,0.37],[-9.188,0.022,0.424,0.366,0.39]] as JetSec[], PH, true, PT);
      // Sırt: kabinin arkasından tarete dek kabin yüksekliğinde ve eninde (gövdenin üçte ikisi; iki yanında gövdenin omuzları
      // görünür), taretin hemen önünde basamakla alçalır
      const HS = new JetHull([[1.86,0.41,1.04,0.45,0.62],[1.5,0.42,1.05,0.45,0.62],[-1.95,0.42,1.05,0.45,0.62],[-2.17,0.42,0.99,0.45,0.6],[-2.33,0.42,0.87,0.45,0.58],[-2.46,0.42,0.745,0.45,0.56]] as JetSec[], 2, true, 2.8);
      const WR = [[0.302,0.19,0.999,3.405,0.64],[0.618,0.211,0.999,3.369,0.627],[2.055,0.308,0.991,3.046,0.539],[3.132,0.38,0.97,2.751,0.467],[5.072,0.51,0.955,2.249,0.354],[6.796,0.625,0.941,1.81,0.265],[8.52,0.741,0.92,1.358,0.184],[8.822,0.761,0.927,1.228,0.164],[9.037,0.775,0.92,1.042,0.137],[9.21,0.787,0.848,0.726,0.095],[9.296,0.793,0.74,0.409,0.05],[9.332,0.795,0.632,0.122,0.015]] as WingRow[];
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 7 && i !== 9);
      const TR = [[0.302,0.68,-6.645,2.011,0.2],[0.618,0.68,-6.645,1.961,0.2],[1.336,0.823,-6.825,1.695,0.18],[2.055,0.967,-6.99,1.408,0.15],[2.773,1.111,-7.155,1.006,0.11],[2.953,1.147,-7.198,0.862,0.09],[3.132,1.182,-7.313,0.553,0.06],[3.211,1.198,-7.443,0.23,0.03]] as WingRow[];
      const NR = [[1.76,0.603,0.524,-0.697,-0.116],[1.616,0.668,0.589,-0.754,-0.113],[1.329,0.711,0.639,-0.819,-0.12],[1.042,0.733,0.654,-0.862,-0.134],[0.467,0.74,0.661,-0.912,-0.155],[-0.395,0.718,0.625,-0.927,-0.181],[-0.97,0.69,0.553,-0.92,-0.213],[-1.545,0.632,0.424,-0.876,-0.256],[-2.119,0.489,0.295,-0.819,-0.292],[-2.694,0.338,0.144,-0.711,-0.314],[-2.981,0.259,0.043,-0.625,-0.321],[-3.269,0.151,-0.065,-0.532,-0.329],[-3.484,0.072,-0.158,-0.445,-0.332],[-3.606,0.014,-0.28,-0.323,-0.332]] as JetSec[];
      const NX = 2.586;
      const NY = -0.086;
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const both = (f: (s: number) => Geo[]): Geo[] => [1, -1].flatMap(f);
      // Düz yüzlü küçük parça: çokgenler, her üçgen c noktasından dışa bakar
      const faces = (polys: THREE.Vector3[][], c: THREE.Vector3): Geo => {
        const pos: number[] = [];
        const tri = (a: THREE.Vector3, b: THREE.Vector3, d: THREE.Vector3) => {
          const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(d, a));
          const m = a.clone().add(b).add(d).multiplyScalar(1 / 3).sub(c);
          for (const p of n.dot(m) >= 0 ? [a, b, d] : [a, d, b]) pos.push(p.x, p.y, p.z);
        };
        for (const q of polys) for (let i = 1; i < q.length - 1; i++) tri(q[0], q[i], q[i + 1]);
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.computeVertexNormals();
        return g;
      };
      // Burun silahları: namlu ağzının gövde yüzeyindeki yeri (halka kesiti: |x/w|^p + |(y − wy)/h|^p = 1)
      const inHull = (z: number, x: number, yv: number) => {
        const [, w, t, b, wy] = H.at(z);
        const up = yv >= wy;
        const p = up ? PT : PH;
        return Math.abs(x / w) ** p + Math.abs((yv - wy) / (up ? t - wy : wy - b)) ** p <= 1;
      };
      const muzzleZ = (x: number, yv: number) => {
        let zz = 5.63;
        while (zz > 3.5 && !inHull(zz, x, yv)) zz -= 0.01;
        return zz;
      };
      // Üstte ve ortada ikişer namlu burnun ucundan ~10 cm çıkar; çevresinde koyu yuva
      const noseGuns = ([[0.124, 0.09], [0.156, -0.29]] as [number, number][]).flatMap(([x, yv]) => {
        const zz = muzzleZ(x, yv);
        return both((s) => [
          tag(rod(v(s * x, yv, zz - 0.25), v(s * x, yv, zz + 0.1), 0.02, 6), 'dark'),
          ...(DETAIL ? [
            tag(new THREE.CylinderGeometry(0.044, 0.048, 0.06, sg(8)).rotateX(Math.PI / 2).translate(s * x, yv, zz - 0.005), 'dark'),
            tag(new THREE.CylinderGeometry(0.026, 0.026, 0.04, sg(6)).rotateX(Math.PI / 2).translate(s * x, yv, zz + 0.085), 'dark'),
          ] : []),
        ]);
      });
      // Alttaki iki namlu burnun yanındaki oluklarda: namlu hizasında yüzeye yatık koyu şerit, namlu ucu oluğun ağzında
      const angAt = (z: number, yv: number) => {
        let best = -0.8;
        let err = 9;
        for (let a = -Math.PI / 2; a <= 0; a += 0.01) {
          const e = Math.abs(H.ring(H.at(z), a)[1] - yv);
          if (e < err) {
            err = e;
            best = a;
          }
        }
        return best;
      };
      const LG: [number, number] = [0.44, -0.5];
      const lowZ = muzzleZ(LG[0], LG[1]);
      const trough = (s: number): Geo => {
        const N = DETAIL ? 6 : 3;
        const row = (z: number) => {
          const a = angAt(z, LG[1]);
          return [-0.19, 0, 0.19].map((d) => v(...H.pt(z, a + d, 0.004, s)));
        };
        const quads: THREE.Vector3[][] = [];
        for (let i = 0; i < N; i++) {
          const r0 = row(lowZ + 0.02 - (0.4 * i) / N);
          const r1 = row(lowZ + 0.02 - (0.4 * (i + 1)) / N);
          for (let k = 0; k < 2; k++) quads.push([r0[k], r1[k], r1[k + 1], r0[k + 1]]);
        }
        // Dışa bakış: şeridin gövde ekseni tarafındaki nokta
        return tag(faces(quads, v(0, LG[1] + 0.1, lowZ - 0.2)), 'dark');
      };
      const lowGuns = both((s) => [
        trough(s),
        tag(rod(v(s * LG[0], LG[1], lowZ - 0.35), v(s * LG[0], LG[1], lowZ + 0.03), 0.02, 6), 'dark'),
        ...(DETAIL ? [tag(new THREE.CylinderGeometry(0.026, 0.026, 0.04, sg(6)).rotateX(Math.PI / 2).translate(s * LG[0], LG[1], lowZ + 0.015), 'dark')] : []),
      ]);
      // Bomba bölmesi: kanadın altında; iki kapak yan kenarlarından menteşeli, açılınca koyu bölme görünür
      const BZ0 = 1.05;
      const BZ1 = -1.35;
      const BA = 0.62;
      const BOT = -Math.PI / 2;
      const bay: Geo[] = [
        tag(H.patch(1, BZ0, BZ1, BOT - BA, BOT + BA, 0.004), 'dark'),
        ...[1, -1].flatMap((sd) => {
          const a0 = sd > 0 ? BOT : BOT - BA;
          const a1 = sd > 0 ? BOT + BA : BOT;
          const hp = H.pt((BZ0 + BZ1) / 2, sd > 0 ? a1 : a0, 0.01, 1);
          return joint(sd > 0 ? 'bayL' : 'bayR', [hp[0], hp[1], (BZ0 + BZ1) / 2], [H.patch(1, BZ0, BZ1, a0, a1, 0.012, -0.03)], false, [0, 0, sd]);
        }),
      ];
      const pod = new JetHull(NR, 2.3);
      // Karbüratör hava ağzı kaportanın tepesinde, dudaktan geriye
      const scoop = new JetHull([[1.79, 0.085, 0.71, 0.5, 0.6], [1.72, 0.105, 0.735, 0.5, 0.62], [1.35, 0.1, 0.725, 0.52, 0.62], [1.08, 0.04, 0.68, 0.55, 0.62]] as JetSec[], 2.6);
      // Egzoz ağızları: kaportanın iki yanında ikişer çift (üstte ve altta, öndeki önde); önü kaportaya yatık, arkası 7,5 cm dışarıda
      // ve açık; isli çıplak metal (koyu). Gerisindeki is izleri Blender boyasında (doku.py STYLES a20 exh)
      const STUBS: [number, number, number][] = [[0.06, 1.42, 1.12], [-0.14, 1.2, 0.9], [-0.52, 1.45, 1.15], [-0.7, 1.22, 0.92]];
      const stub = (s: number, k: number, yy: number, z0: number, z1: number): Geo[] => {
        const hh = 0.045;
        const d = 0.075;
        const X = (z: number, out: number) => s * NX + k * (pod.sideX(z, yy) + out);
        const fT = v(X(z0, -0.012), yy + hh, z0);
        const fB = v(X(z0, -0.012), yy - hh, z0);
        const iT = v(X(z1, -0.012), yy + hh, z1);
        const iB = v(X(z1, -0.012), yy - hh, z1);
        const oT = v(X(z1, d), yy + hh * 0.9, z1);
        const oB = v(X(z1, d), yy - hh * 0.9, z1);
        const c = v(X((z0 + z1) / 2, d * 0.25), yy, (z0 + z1) / 2);
        return [tag(faces([[fT, oT, oB, fB], [fT, iT, oT], [fB, oB, iB], [iT, oT, oB, iB]], c), 'dark')];
      };
      const podAt = (s: number): Geo[] => [
        pod.geo(12, [false, true]).translate(s * NX, 0, 0),
        // Kaporta ağzı: içte koyu boru, dipte motor yüzü (silindirler RADIAL_FACES'ten) ve redüktör kapağı
        tag(new JetHull([[1.76, 0.57, 0.49, -0.665, -0.116], [1.62, 0.56, 0.48, -0.655, -0.116]], 2.3, false).geo(14).translate(s * NX, 0, 0), 'dark'),
        tag(pod.disc(1.76, 1, 14).translate(s * NX, 0, -0.14), 'dark'),
        tag(new THREE.CylinderGeometry(0.22, 0.22, 0.12, sg(10)).rotateX(Math.PI / 2).translate(s * NX, NY, 1.66), 'dark'),
        // Pervane göbeği (Hamilton Standard)
        spinnerRows([[2.392, 0], [2.36, 0.07], [2.28, 0.13], [2.12, 0.17], [1.98, 0.18], [1.88, 0.16]], NY, s * NX),
        // Soğutma kapakları: kaportanın arkasında koyu yarık, kanadın hücum kenarının gerisinde
        tag(new JetHull([[0.88, 0.741, 0.662, -0.882, -0.14], [0.82, 0.742, 0.663, -0.886, -0.141]], 2.3, false).geo(14).translate(s * NX, 0, 0), 'dark'),
        scoop.geo(8, [false, true]).translate(s * NX, 0, 0),
        tag(scoop.disc(1.76, 1, 8).translate(s * NX, 0, 0), 'dark'),
        ...[1, -1].flatMap((k) => STUBS.flatMap(([yy, z0, z1]) => stub(s, k, yy, z0, z1))),
      ];
      // Taretli nişancı kubbede, pilot kabinde
      canopySink.push({ z: -2.98, len: 0.8, h: 0.34, y: 0.62, w: 0.4, bubble: true, crew: true });
      // Sırt tareti (Martin 250CE): düz tepeli cam kubbe (yandan kapsül gibi; süper elips, alt yarısı gövdenin içinde), tabanda gövde
      // boyalı halka, üstünde boyuna iki ve enine bir çerçeve; iki 12,7 mm kubbenin iki yanından geriye (soğutma ceketli)
      const TZ = -2.97;
      const TB = 0.733;
      const TRR = 0.5;
      const THH = 0.36;
      const TN = 2.8;
      const domeY = (h: number) => THH * Math.max(0, 1 - Math.min(1, h / TRR) ** TN) ** (1 / TN);
      const dome = (() => {
        const g = new THREE.SphereGeometry(1, sg(12), sg(8));
        const p = g.getAttribute('position');
        for (let i = 0; i < p.count; i++) {
          const x = p.getX(i);
          const y = p.getY(i);
          const z = p.getZ(i);
          const k = (Math.hypot(x, z) ** TN + Math.abs(y) ** TN) ** (-1 / TN);
          p.setXYZ(i, x * k * TRR, y * k * THH, z * k * TRR);
        }
        g.computeVertexNormals();
        return tag(g.translate(0, TB, TZ), 'glass');
      })();
      const domeLine = (pts: [number, number][]): Geo[] => pts.slice(1).map(([x, z], i) => {
        const [x0, z0] = pts[i];
        const a = v(x0, TB + domeY(Math.hypot(x0, z0)) + 0.008, TZ + z0);
        const b = v(x, TB + domeY(Math.hypot(x, z)) + 0.008, TZ + z);
        return tag(rod(a, b, 0.011, 4), 'dark');
      });
      const along = (x0: number) => {
        const zm = Math.sqrt(TRR * TRR - x0 * x0) - 0.002;
        return domeLine(Array.from({ length: 9 }, (_, i) => [x0, -zm + (2 * zm * i) / 8] as [number, number]));
      };
      const across = (z0: number) => {
        const xm = Math.sqrt(TRR * TRR - z0 * z0) - 0.002;
        return domeLine(Array.from({ length: 9 }, (_, i) => [-xm + (2 * xm * i) / 8, z0] as [number, number]));
      };
      const turret: Geo[] = [
        dome,
        // Taret halkasının kaplaması: kubbenin altı gövdenin yanlarında açıkta kalmasın (gövde üstü kenarlara doğru alçalır)
        new THREE.CylinderGeometry(TRR + 0.008, TRR + 0.02, 0.2, sg(16), 1, true).translate(0, TB - 0.095, TZ),
        ...(DETAIL ? [new THREE.TorusGeometry(TRR + 0.005, 0.03, 5, 28).rotateX(Math.PI / 2).translate(0, TB + 0.01, TZ), ...along(0.3), ...along(-0.3), ...across(0.12)] : []),
        ...both((s) => [
          tag(rod(v(s * 0.27, TB + 0.1, TZ - 0.1), v(s * 0.27, TB + 0.11, TZ - 0.62), DETAIL ? 0.026 : 0.02, 6), 'dark'),
          tag(rod(v(s * 0.27, TB + 0.11, TZ - 0.62), v(s * 0.27, TB + 0.115, TZ - 0.9), 0.014, 5), 'dark'),
        ]),
      ];
      const FIN: [number, number][] = [[0.733,-4.705],[0.769,-4.993],[0.833,-5.28],[0.92,-5.568],[1.042,-5.855],[1.3,-6.142],[2.313,-6.43],[3.233,-6.717],[3.499,-7.004],[3.549,-7.148]];
      const RUD: [number, number][] = [[0.682,-7.148],[0.697,-8.333],[0.79,-8.922],[1.078,-8.872],[1.537,-8.728],[2.701,-8.441],[3.341,-8.154],[3.499,-7.866],[3.57,-7.579],[3.578,-7.292],[3.57,-7.148]];
      // Arka gövdenin yanında nişancı penceresi
      const port = (z: number, y: number, r: number): Geo[] => both((s) => {
        const x = H.sideX(z, y);
        return [
          tag(new THREE.CircleGeometry(r, sg(10)).scale(1.4, 1, 1).rotateY((s * Math.PI) / 2).translate(s * (x + 0.004), y, z), 'dark'),
          ...(DETAIL ? [tag(new THREE.CircleGeometry(r, sg(10)).scale(1.4, 1, 1).rotateY((s * Math.PI) / 2).translate(s * (x + 0.009), y, z), 'glass')] : []),
        ];
      });
      return {
        solids: [
          H.geo(14, [true, true]),
          HS.geo(12, [false, true]),
          ...noseGuns,
          ...lowGuns,
          // Kokpit: tek pilot; ön cam, çerçeveli yan ve tavan camları, arkasında sırt. Kabin gövdeden dar (önden ve üstten gövdenin
          // ~%67'si), yan camların alt kenarı gövdenin omuz çizgisinde
          tag(H.patch(1, 3.3, 1.8, Math.PI / 2 - 0.55, Math.PI / 2 + 0.55, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[3.43, 0.27, 0.665, 0.45, 0.6], [3.15, 0.38, 0.86, 0.45, 0.62], [2.9, 0.41, 1.025, 0.45, 0.62]],
            glass: [[2.9, 0.41, 1.03, 0.45, 0.62], [2.4, 0.42, 1.05, 0.45, 0.62], [1.86, 0.42, 1.05, 0.45, 0.62]],
            aft: [[1.88, 0.42, 1.05, 0.5, 0.62], [1.8, 0.41, 1.045, 0.5, 0.62]],
            frames: [2.9, 2.36, 1.86],
            posts: [[0.0, 0.7, 3.43], [0.0, 1.02, 2.9]],
            pilot: { z: 2.35, len: 1.2, h: 0.38, y: 0.56, w: 0.34 },
            p: 3.2,
            screenP: 2.8,
            // Yan camların üst kenarında ve tavanda boyuna çerçeveler
            rails: DETAIL ? [0.7, 1.32] : [0.7],
          }),
          ...turret,
          tag(H.patch(1, -3.85, -4.2, Math.PI / 2 - 0.25, Math.PI / 2 + 0.25, 0.006), 'dark'),
          // Karın tüneli: arkaya ve aşağı bakan tek 12,7 mm
          tag(H.patch(1, -3.3, -3.95, BOT - 0.35, BOT + 0.35, 0.006), 'dark'),
          tag(rod(v(0, -0.86, -3.55), v(0, -0.98, -4.35), 0.017, 5), 'dark'),
          ...(DETAIL ? port(-4.55, -0.27, 0.11) : []),
          ...bay,
          // Anten direği kabinin arkasında, teli dikey kuyruğun tepesine; arkasında yön bulucu halkası
          mastRod(1.05, 0.4, 1.695, 0.33, 0.022),
          tag(rod(v(0, 1.68, 0.33), v(0, 3.45, -7.0), 0.004, 3), 'dark'),
          ...(DETAIL ? [tag(rod(v(0, 1.0, -0.09), v(0, 1.3, -0.09), 0.015, 4), 'dark'), tag(new THREE.TorusGeometry(0.11, 0.014, 4, 12).translate(0, 1.4, -0.09), 'dark')] : []),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.77, span: [4.6, 8.9] }),
          ...rowFlap(WR, 0.66, 2.0, 0.77),
          ...rowFlap(WR, 3.3, 4.55, 0.77),
          ...planWing(TR, { xh: 0.52, span: [0.62, 3.0], name: 'elevator' }),
          ...hingedFin(H, FIN, RUD, -7.148, 0.2, 0.07),
          ...noseWheel(-0.75, 3.85, -1.81, 3.725, 0.328, 0.16),
          // Burun takımının uzun yuvası: iki kapak açıkken yanlarda sarkar (bacağın ekleminde: takım toplanınca gizlenir; üst kenarı
          // gövdeye oturur)
          ...joint('takimN', [0, -0.75, 3.85], [1, -1].map((s) => gearDoor(s * 0.25, -1.07, -1.3, 3.12, 1.85, 0.1)), false, [-1, 0, 0]),
        ],
        props: [{ z: 1.911, x: NX, y: NY, r: 1.715, blades: 3 }, { z: 1.911, x: -NX, y: NY, r: 1.715, blades: 3 }],
        markZ: -5.2,
        markR: 0.5,
        soot: [[NX + 0.72, -0.25, 1.2, 2.2], [NX - 0.72, -0.25, 1.2, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [9.34, 0.795, 0.5], kind: 'red' },
          { p: [-9.34, 0.795, 0.5], kind: 'green' },
          { p: [0, 0.4, -9.2], kind: 'white' },
        ],
      };
    }
    case 'la5fn': {
      // La-5FN, üç görünüş çiziminden (MMK-Draw, La-5; 245,7 piksel/m), La-5FN çiziminden (kesik sırt, arka cam, kaporta üstü hava
      // girişi) ve fotoğraflardan. ASh-82FN yıldız motoru geniş kapotada: önde ince dudak ve koyu soğutma halkası, tepede dudağa
      // dek uzanan kompresör hava girişi, arkasında iki ShVAK'ın uzun kabarcıkları. Kapotanın arkasında iki yanda soğutma
      // kapakları (egzoz altlarından çıkar, arkası isli), burun altında yağ soğutucu. Kayar kapak, arkasında camlı bitiş ve alçak
      // sırt; sırtta anten direği. Ahşap kanadın dış hücum kenarında otomatik slatlar. Takım (landingGear) içe toplanır, bacakta
      // tekerleği örten yuvarlak kapak; kuyruk tekeri de toplanır.
      const H = new JetHull([[2.149,0.47,0.47,-0.448,0],[2.096,0.51,0.5,-0.48,0],[2.035,0.562,0.549,-0.537,-0.005],[1.913,0.594,0.574,-0.594,-0.01],[1.709,0.615,0.611,-0.643,-0.02],[1.506,0.619,0.623,-0.663,-0.02],[0.936,0.606,0.623,-0.672,-0.03],[0.875,0.558,0.623,-0.672,-0.05],[0.692,0.541,0.623,-0.672,-0.06],[0.081,0.513,0.623,-0.672,-0.07],[-0.448,0.48,0.623,-0.667,-0.06],[-0.529,0.476,0.6,-0.667,0.05],[-0.733,0.46,0.52,-0.663,0.22],[-1.14,0.431,0.52,-0.651,0.24],[-1.547,0.407,0.52,-0.635,0.24],[-1.872,0.383,0.55,-0.615,0.22],[-2.116,0.362,0.62,-0.598,0.18],[-2.34,0.346,0.715,-0.574,0.12],[-2.768,0.309,0.714,-0.529,0.1],[-3.175,0.277,0.713,-0.472,0.1],[-3.582,0.236,0.712,-0.399,0.11],[-3.989,0.204,0.712,-0.322,0.13],[-4.298,0.183,0.712,-0.244,0.16],[-4.599,0.163,0.66,-0.163,0.2],[-4.884,0.138,0.6,-0.114,0.24],[-5.169,0.106,0.52,-0.069,0.26]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.611,-0.5,0.989,2.776,0.361],[0.672,-0.5,0.932,2.69,0.358],[0.753,-0.5,0.838,2.576,0.35],[0.834,-0.5,0.761,2.479,0.345],[0.997,-0.485,0.684,2.361,0.335],[1.323,-0.457,0.639,2.239,0.316],[1.73,-0.421,0.602,2.104,0.295],[2.137,-0.386,0.562,1.966,0.269],[2.544,-0.35,0.521,1.827,0.245],[2.951,-0.314,0.476,1.685,0.219],[3.358,-0.279,0.44,1.563,0.197],[3.765,-0.243,0.399,1.388,0.169],[4.172,-0.208,0.358,1.205,0.142],[4.375,-0.19,0.334,1.087,0.126],[4.579,-0.172,0.293,0.891,0.103],[4.66,-0.165,0.26,0.781,0.09],[4.742,-0.158,0.208,0.639,0.073],[4.823,-0.151,0.122,0.452,0.052],[4.864,-0.147,0.053,0.317,0.038],[4.896,-0.144,-0.045,0.13,0.02]] as WingRow[];
      const TR = [[0.224,0.427,-4.098,1.372,0.117],[0.305,0.427,-4.135,1.343,0.114],[0.509,0.427,-4.229,1.245,0.106],[0.712,0.427,-4.318,1.144,0.097],[0.916,0.427,-4.408,1.034,0.088],[1.119,0.427,-4.501,0.904,0.077],[1.323,0.427,-4.591,0.749,0.064],[1.526,0.427,-4.709,0.513,0.044],[1.648,0.427,-4.856,0.204,0.017],[1.697,0.427,-4.933,0.041,0.012]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 2 && i !== 15 && i !== 18);
      // Kapağın camı: ön camın arkasından kayar kapak, arkasında daralıp sırta inen sabit cam (FN)
      const GLASS: JetSec[] = [[-0.69, 0.33, 0.852, 0.36, 0.47], [-0.9, 0.35, 0.862, 0.36, 0.48], [-1.25, 0.355, 0.865, 0.36, 0.48], [-1.53, 0.35, 0.85, 0.37, 0.49], [-1.9, 0.305, 0.8, 0.42, 0.52], [-2.11, 0.235, 0.765, 0.5, 0.58], [-2.26, 0.13, 0.73, 0.6, 0.66], [-2.32, 0.04, 0.718, 0.68, 0.7]];
      const G = new JetHull(GLASS, 2.4);
      // Kapotanın tepesinde dudağa dek uzanan kompresör hava girişi
      const duct = new JetHull([[2.17, 0.075, 0.52, 0.38, 0.46], [2.14, 0.105, 0.545, 0.37, 0.47], [2.035, 0.112, 0.6, 0.45, 0.53], [1.709, 0.112, 0.665, 0.5, 0.6], [1.3, 0.108, 0.672, 0.52, 0.61], [1.0, 0.095, 0.668, 0.52, 0.61], [0.82, 0.05, 0.64, 0.54, 0.615]] as JetSec[], 2.2, true);
      // Burun altında yağ soğutucu: önde ızgaralı ağız
      const oil = new JetHull([[1.31, 0.25, -0.55, -0.78, -0.68], [1.25, 0.285, -0.55, -0.85, -0.72], [0.85, 0.28, -0.55, -0.86, -0.72], [0.66, 0.22, -0.55, -0.82, -0.7], [0.59, 0.15, -0.55, -0.74, -0.66]] as JetSec[], 3, true);
      // Kapota bantları (parlak halkalar): kesit biraz büyütülür
      const band = (z: number) => {
        const q = H.at(z);
        const grow = (zz: number): JetSec => [zz, q[1] + 0.007, q[2] + 0.007, q[3] - 0.007, q[4]];
        return new JetHull([grow(z + 0.018), grow(z - 0.018)], 2.3, false).geo(16);
      };
      // Slat aralığı: dış hücum kenarında, veterin %13'ünde üst yüzde ince oluk
      const slatPt = (x: number, s: number) => {
        const q = rowAt(WR, x);
        return v(s * x, q[1] + q[4] * 0.474 + 0.003, q[2] - q[3] * 0.13);
      };
      const slat = (s: number) => [[2.75, 3.35], [3.35, 3.95], [3.95, 4.55]].map(([x0, x1]) => tag(rod(slatPt(x0, s), slatPt(x1, s), 0.006, 4), 'dark'));
      // Anten direği: sırtta, kapağın arkasında; öne yatık, akış biçimli
      const mastSh = new THREE.Shape();
      mastSh.moveTo(-2.58, 0.68);
      mastSh.lineTo(-2.4, 0.68);
      mastSh.lineTo(-2.33, 1.55);
      mastSh.lineTo(-2.39, 1.55);
      mastSh.closePath();
      const mast = new THREE.ExtrudeGeometry(mastSh, { depth: 0.022, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(0.011, 0, 0);
      const pq = rowAt(WR, 3.73);
      return {
        solids: [
          H.geo(16, [false, true]),
          // Soğutma halkası: dudağın içi koyu, gerisinde motor yüzü ve yedi silindir başı
          tag(new JetHull([[2.149, 0.445, 0.445, -0.43, 0], [2.03, 0.42, 0.42, -0.41, 0]], 2.2, false).geo(16), 'dark'),
          tag(H.disc(2.149, 1, 16).translate(0, 0, -0.13), 'dark'),
          tag(new THREE.CylinderGeometry(0.25, 0.25, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, 0, 2.06), 'dark'),
          ...crudeCyl(Array.from({ length: 7 }, (_, i) => {
            const a = (i / 7) * Math.PI * 2 + Math.PI / 2;
            return tag(new THREE.BoxGeometry(0.12, 0.11, 0.1).rotateZ(a).translate(Math.cos(a) * 0.34, Math.sin(a) * 0.34, 2.07), 'dark');
          })),
          spinnerRows([[2.707, 0], [2.678, 0.035], [2.605, 0.083], [2.523, 0.163], [2.401, 0.232], [2.279, 0.275], [2.16, 0.305]], 0),
          band(1.709),
          band(0.94),
          // Kompresör hava girişi ve ağzı
          duct.geo(10, [false, true]),
          tag(duct.disc(2.17, 1, 10).translate(0, 0, -0.02), 'dark'),
          // Kapota önünde top namlularının olukları, kabinin önünde uzun top kabarcıkları
          ...[1, -1].map((s) => tag(new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.035, 0.022, 0.1).translate(...H.pt(2.03, 1.3, -0.006, s)), 'dark')),
          ...[1, -1].map((s) => new THREE.SphereGeometry(1, sg(10), sg(6)).scale(0.075, 0.055, 0.36).translate(...H.pt(0.03, 1.11, -0.025, s))),
          // Yan soğutma kapakları (aralık koyu, arkasında is)
          ...[1, -1].flatMap((s) => [
            tag(H.patch(s, 0.875, 0.56, -0.55, 0.62, 0.004), 'dark'),
            H.patch(s, 0.875, 0.6, -0.55, 0.62, 0.03, 0.01),
          ]),
          // Kabin önünde üç küçük hava çıkışı
          ...(DETAIL ? [1, -1].flatMap((s) => [0.15, 0, -0.15].map((yy) => tag(new THREE.SphereGeometry(1, sg(6), sg(4)).scale(0.008, 0.03, 0.018).translate(s * H.sideX(-0.33, yy), yy, -0.33), 'dark'))) : []),
          // Yağ soğutucu
          underPaint(oil.geo(10, [false, true])),
          radFace(oil.disc(1.31, 1, 10).translate(0, 0, -0.03), 0.04, 0.06),
          // Kabin içi, ön cam, kayar kapak ve camlı arka bitiş
          tag(H.patch(1, -0.45, -2.3, Math.PI / 2 - 0.75, Math.PI / 2 + 0.75, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[-0.43, 0.22, 0.625, 0.4, 0.5], [-0.69, 0.33, 0.852, 0.36, 0.47]],
            glass: GLASS,
            aft: [[-2.3, 0.06, 0.722, 0.62, 0.69], [-2.37, 0.02, 0.717, 0.66, 0.7]],
            frames: [-0.69, -0.83, -1.51, -1.9, -2.0],
            posts: [[0.178, 0.6, -0.43], [0.25, 0.75, -0.69]],
            pilot: { z: -1.2, len: 1.2, h: 0.36, y: 0.44, w: 0.3 },
            p: 2.4,
          }),
          // Kayar kapağın ortasından geçen yatay çerçeve
          ...[1, -1].map((s) => tag(rod(v(...G.pt(-0.7, 0.45, 0.006, s)), v(...G.pt(-1.52, 0.45, 0.006, s)), 0.011, 4), 'dark')),
          mast,
          tag(rod(v(0, 1.53, -2.36), v(0, 1.52, -4.94), 0.004, 3), 'dark'),
          tag(rod(v(0, 1.3, -4.94), v(0, 1.53, -4.94), 0.012, 4), 'dark'),
          ...planWing(WL, { xh: 0.72, span: [3.13, 4.72] }),
          ...rowFlap(WR, 0.85, 3.05, 0.76),
          ...(DETAIL ? [...slat(1), ...slat(-1)] : []),
          // Pitot borusu sancak kanadında
          tag(rod(v(-3.73, pq[1] - 0.03, pq[2] - 0.05), v(-3.73, pq[1] - 0.03, pq[2] + 0.7), 0.013, 5), 'dark'),
          ...planWing(TR, { xh: 0.52, span: [0.23, 1.6], name: 'elevator' }),
          ...hingedFin(H, [[0.712,-4.298],[0.773,-4.387],[0.855,-4.473],[0.936,-4.55],[1.058,-4.668],[1.18,-4.782],[1.262,-4.86],[1.323,-4.917],[1.425,-5.006],[1.473,-5.079],[1.498,-5.149],[1.506,-5.185]], [[-0.061,-5.169],[-0.041,-5.279],[0,-5.429],[0.081,-5.674],[0.163,-5.808],[0.244,-5.873],[0.326,-5.902],[0.488,-5.942],[0.651,-5.926],[0.773,-5.906],[0.855,-5.869],[0.936,-5.836],[1.058,-5.783],[1.18,-5.71],[1.262,-5.645],[1.343,-5.564],[1.425,-5.45],[1.465,-5.372],[1.498,-5.287],[1.506,-5.21]], -5.185, 0.12, 0.05),
          ...retractTailWheel(-4.685, -0.456, 0.147, 0.07, -0.2, -4.375),
        ],
        props: [{ z: 2.218, y: 0, r: 1.55, blades: 3 }],
        markZ: -3.2,
        markY: 0.15,
        markR: 0.32,
        soot: [[0.57, 0.02, 0.58, 1.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [4.9, -0.144, -0.03], kind: 'red' },
          { p: [-4.9, -0.144, -0.03], kind: 'green' },
          { p: [0, 0.49, -5.98], kind: 'white' },
        ],
      };
    }
    case 'la7': {
      // La-7, üç görünüş çiziminden (111,7 piksel/m). ASh-82 yıldız motoru dar kaportada, kısa gövde, kabarık arka bölümlü kapak, ahşap kanat. Karında arka radyatör, takım içe, kuyruk tekeri toplanır.
      const H = new JetHull([[2.18,0.502,0.421,-0.474,-0.062],[1.73,0.627,0.618,-0.636,-0.059],[0.75,0.615,0.618,-0.636,-0.059],[-0.37,0.555,0.618,-0.636,-0.059],[-1.22,0.487,0.618,-0.636,-0.059],[-1.58,0.458,0.618,-0.615,-0.048],[-2.48,0.389,0.734,-0.563,0.034],[-4.26,0.202,0.716,-0.225,0.208],[-5.23,0.057,0.467,-0.027,0.2]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.41,-0.42,0.82,2.757,0.42],[0.73,-0.395,0.748,2.462,0.38],[0.99,-0.374,0.766,2.435,0.36],[1.71,-0.318,0.569,2.059,0.3],[3.05,-0.212,0.435,1.567,0.2],[4.13,-0.127,0.319,1.093,0.12],[4.49,-0.099,0.283,0.922,0.09],[4.75,-0.078,0.211,0.671,0.06],[4.89,-0.067,-0.057,0.135,0.015]] as WingRow[];
      const TR = [[0.08,0.421,-4.086,1.504,0.098],[0.15,0.421,-4.131,1.459,0.096],[0.7,0.421,-4.498,1.092,0.084],[1.2,0.421,-4.713,0.85,0.072],[1.55,0.421,-4.874,0.51,0.064],[1.7,0.421,-5.053,0.107,0.06]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.18, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.18, 0.452, 0.371, -0.424, -0.062], [2.08, 0.442, 0.361, -0.414, -0.062]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.261, 0.261, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, -0.026, 2.08),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.328;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, -0.026 + Math.sin(a) * r, 2.09), 'dark');
          })),
          spinnerRows([[2.7,0],[2.45,0.15],[2.2,0.24],[2.18,0.25]], 0),
          ...stubRow(H, 4, 1.554, 0.14, -0.45, 0.045),
          tag(H.patch(1, -0.661, -2.475, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.371,0.214,0.618,0.34,0.519],[-0.711,0.34559999999999996,0.904,0.34,0.704]], glass: [[-0.711,0.34559999999999996,0.904,0.34,0.704],[-0.863,0.36,0.904,0.34,0.704],[-1.49,0.37,0.904,0.34,0.704],[-2.027,0.27,0.824,0.34,0.66],[-2.475,0.08,0.734,0.34,0.611]], aft: [[-2.435,0.074,0.724,0.34,0.611],[-2.615,0.048,0.704,0.34,0.611]], frames: [-0.711,-0.908,-1.535], posts: [[0.193,0.578,-0.371],[0.318,0.874,-0.711]], pilot: { z: -1.15, len: 1.35, h: 0.36, y: 0.52, w: 0.3 }, p: 2.8, rails: [1.2] }),
          mastRod(0.75, -2.385, 1.15, -2.385, 0.012),
          
          ...planWing(WR, { xh: 0.75, span: [3.05,4.7] }),
          ...rowFlap(WR, 0.5, 3, 0.75),
          
          
          underPaint(new JetHull([[-1.382, 0.16, -0.6, -0.68, -0.64], [-1.579, 0.27, -0.6, -0.76, -0.66], [-2.116, 0.26, -0.56, -0.72, -0.62], [-2.403, 0.12, -0.52, -0.6, -0.56]], 3, false).geo(10)),
          tag(new THREE.BoxGeometry(0.34, 0.06, 0.02).translate(0, -0.67, -1.418), 'dark'),
          ...planWing(TR, { xh: 0.62, span: [0.15,1.55], name: 'elevator' }),
          ...hingedFin(H, [[0.618,-3.997],[0.716,-4.22],[1.003,-4.623],[1.316,-4.981],[1.495,-5.205]], [[-0.027,-5.232],[-0.009,-5.608],[0.242,-5.921],[0.51,-5.984],[1.047,-5.832],[1.406,-5.563],[1.54,-5.295]], -5.223, 0.11, 0.05),
          ...retractTailWheel(-4.757, -0.385, 0.15, 0.08, -0.161, -4.534),
        ],
        props: [{ z: 2.288, y: 0, r: 1.55, blades: 3 }],
        markZ: -2.75,
        markR: 0.34,
        soot: [[0.55,-0.45,1.2,2.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [4.91, -0.067, -0.124], kind: 'red' },
          { p: [-4.91, -0.067, -0.124], kind: 'green' },
          { p: [0, 0.51, -6.004], kind: 'white' },
        ],
      };
    }
    case 'p38': {
      // P-38J Lightning, üç görünüş çiziminden (64 piksel/m). Ortada silahlı kısa gövde, iki yanda Allison motorlu uzun kirişler; aralarında yatay kuyruk, uçlarda oval dikey kuyruklar. Kirişlerin yanlarında radyatör yanakları. Burun tekerlekli takım.
      const H = new JetHull([[4.49,0.1,0.186,-0.202,-0.024],[3.72,0.365,0.494,-0.509,-0.048],[2.18,0.48,0.64,-0.617,-0.038],[0.63,0.48,0.648,-0.616,-0.035],[-0.29,0.398,0.494,-0.393,0.015],[-1.47,0.03,0.062,-0.046,0.004]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.3,-0.011,1.581,3.034,0.56],[0.4,0,1.503,2.956,0.54],[2,0.176,1.392,2.405,0.48],[3,0.286,1.235,2.138,0.4],[5,0.506,1.078,1.62,0.26],[6.9,0.715,0.921,1.069,0.14],[7.4,0.77,0.764,0.677,0.09],[7.72,0.805,0.559,0.157,0.04],[7.92,0.827,0.512,0.063,0.012]] as WingRow[];
      const TR = [[0,0.386,-5.667,1.132,0.13],[3.2,0.386,-5.746,0.975,0.13],[3.35,0.386,-5.966,0.55,0.13],[3.4,0.386,-6.155,0.157,0.13]] as WingRow[];
      const NR = [[2.839,0.3,0.3,-0.3,0],[2.053,0.42,0.56,-0.58,0],[0.952,0.5,0.65,-0.8,-0.04],[-0.62,0.47,0.68,-0.72,-0.02],[-3.765,0.33,0.5,-0.34,0.06],[-5.337,0.2,0.36,-0.16,0.1],[-6.595,0.1,0.28,-0.04,0.12],[-7.035,0.02,0.2,0.04,0.12]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, 0, 0),
        tag(pod.disc(2.839, 1, 12).translate(s * x, 0, 0), 'dark'),
        spinnerRows([[3.499,0],[3.232,0.19],[2.682,0.32]], 0, s * x),
        ...[],
        ...[],
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 1.456, 0.449, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({ screen: [[2.1,0.208,0.648,0.6,0.664],[1.406,0.33599999999999997,1.08,0.6,0.918]], glass: [[1.406,0.33599999999999997,1.08,0.6,0.918],[1.174,0.35,1.111,0.6,0.935],[0.634,0.36,1.034,0.6,0.893],[0.449,0.25,0.88,0.6,0.808]], aft: [[0.489,0.23,0.87,0.6,0.808],[0.309,0.15,0.85,0.6,0.808]], frames: [1.406], posts: [[0.187,0.608,2.1],[0.309,1.05,1.406]], pilot: { z: 1.02, len: 1.35, h: 0.36, y: 0.78, w: 0.3 }, p: 2.2 }),
          ...podAt(2.48),
          ...planWing(WR, { xh: 0.78, span: [4.2,6.9] }),
          ...rowFlap(WR, 0.5, 4.15, 0.76),
          // Kiriş yanaklarında radyatörler
          ...[2.48, -2.48].flatMap((x) => [1, -1].map((s) => underPaint(body([[-3.608, 0.03], [-2.979, 0.13], [-2.35, 0.11]].reverse() as [number, number][], 8, { x: x + s * 0.38, y: 0.05, sy: 1.1, smooth: true })))),
          // Burun silahları
          ...[[0.08, 0.4], [-0.08, 0.4], [0.2, 0.34], [-0.2, 0.34], [0, 0.26]].map(([x, y]) => tag(rod(new THREE.Vector3(x, y, 3.94), new THREE.Vector3(x, y, 4.474), 0.016, 5), 'dark')),
          ...planWing(TR, { xh: 0.6, span: [0,3.2], name: 'elevator' }),
          ...hingedFin(H, [[-0.355,-6.002],[0.34,-5.462],[1.111,-5.616],[1.574,-5.925],[1.775,-6.31]], [[-0.432,-6.156],[0.185,-6.897],[0.494,-6.928],[1.111,-6.773],[1.574,-6.619],[1.775,-6.341]], -6.156, 0.12, 0.05, 2.48, 'rudder'),
          ...hingedFin(H, [[-0.355,-6.002],[0.34,-5.462],[1.111,-5.616],[1.574,-5.925],[1.775,-6.31]], [[-0.432,-6.156],[0.185,-6.897],[0.494,-6.928],[1.111,-6.773],[1.574,-6.619],[1.775,-6.341]], -6.156, 0.12, 0.05, -2.48, 'rudderR'),
          
          ...noseWheel(-0.72, 3.15, -1.56, 3.35, 0.31, 0.14),
        ],
        props: [{ z: 2.918, x: 2.48, y: 0, r: 1.6, blades: 3 }, { z: 2.918, x: -2.48, y: 0, r: 1.6, blades: 3 }],
        // Arma kirişlerin dış yanında
        markZ: -3.8,
        markY: 0,
        markR: 0.3,
        soot: [[2.9,0.1,2,2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.94, 0.827, 0.481], kind: 'red' },
          { p: [-7.94, 0.827, 0.481], kind: 'green' },
          { p: [0,0.4,-1.5], kind: 'white' },
        ],
      };
    }
    case 'f4f': {
      // F4F-4 Wildcat, üç görünüş çiziminden (Kaboldy, 225,2 piksel/m; açıklık 11,58 m), BuAer çizimlerinden ve fotoğraflardan.
      // Kısa, tıknaz gövde: önde R-1830 çift sıra yıldız motorun yuvarlak kaportası (ağzın tepesinde karbüratör ağzı, arkada
      // kaporta kapakları, altta egzozlar), karında takım yuvalarının kabarıklığı. Arka gövde yumurta kesitli, sırtı daralır.
      // Orta kanat kare uçlu; kökte kanat altında yağ soğutucu ağızları, kanatta üçer 12,7 mm ve üstte mermi kabarcıkları. Kayar
      // kapak, sırtta öne eğik anten direği; karında gözetleme pencereleri. Grumman takımı: bacaklar gövdenin yanındaki yuvalara
      // elle kurulur (f4fGear); kuyruk tekeri sabit, kuyrukta kanca.
      const HC = new JetHull([[1.932,0.533,0.577,-0.502,0.037],[1.798,0.591,0.626,-0.591,0.018],[1.621,0.644,0.662,-0.644,0.009],[1.443,0.675,0.697,-0.693,0.002],[1.266,0.697,0.728,-0.728,0],[1.088,0.71,0.755,-0.773,-0.009],[0.955,0.728,0.768,-0.786,-0.009],[0.93,0.726,0.77,-0.788,-0.012]] as JetSec[], 2.25, true, 2.1);
      // Gövde kaporta kapaklarından kuyruğa: üstü kokpitte düzce (kapak eteği çizimde 0,85 m'den 0,675 m'ye iner, gövdenin
      // kapak genişliğindeki yüzeyi oraya oturur); kapağın altında kalan orta çizgi çizimin siluetinden 2–5 cm yüksek
      const H = new JetHull([[0.975,0.728,0.768,-0.786,-0.009],[0.733,0.719,0.79,-0.808,-0.049],[0.555,0.71,0.808,-0.853,-0.062],[0.377,0.697,0.821,-0.884,-0.072],[0.2,0.684,0.839,-0.91,-0.076],[0.022,0.679,0.857,-0.937,-0.08],[-0.155,0.675,0.884,-0.928,-0.082],[-0.333,0.675,0.863,-0.826,-0.051],[-0.511,0.679,0.841,-0.786,-0.045],[-0.866,0.684,0.797,-0.768,-0.035],[-1.221,0.697,0.732,-0.746,0.03],[-1.29,0.702,0.728,-0.733,0.09],[-1.576,0.706,0.701,-0.71,0.085],[-1.932,0.702,0.662,-0.679,0.077],[-2.287,0.666,0.626,-0.639,0.074],[-2.642,0.622,0.579,-0.599,0.065],[-2.997,0.577,0.517,-0.551,0.051],[-3.353,0.528,0.452,-0.502,0.035],[-3.708,0.475,0.402,-0.444,0.033],[-4.063,0.413,0.404,-0.386,0.059],[-4.418,0.351,0.396,-0.324,0.082],[-4.774,0.284,0.369,-0.262,0.094],[-5.129,0.218,0.32,-0.2,0.093],[-5.484,0.151,0.245,-0.133,0.08],[-5.706,0.107,0.18,-0.08,0.067],[-5.848,0.053,0.116,-0.022,0.056]] as JetSec[], 2.25, true, 2.6);
      // Sırt: kapağın kesitini kuyruğa dek sürdüren dar sırt, geniş gövdenin omuzlarına oturur (arkadan armut kesit). Kapak rayları
      // çizimde x ±0,33, y 0,67'de: sırtın dibi
      const HS = new JetHull([[-1.29,0.33,1.14,0.397,0.692],[-1.576,0.332,1.097,0.381,0.666],[-1.932,0.33,1.039,0.358,0.629],[-2.287,0.313,0.981,0.339,0.594],[-2.642,0.292,0.91,0.312,0.55],[-2.997,0.271,0.817,0.275,0.49],[-3.353,0.248,0.719,0.235,0.427],[-3.708,0.223,0.639,0.21,0.381],[-4.063,0.194,0.626,0.225,0.384],[-4.418,0.165,0.599,0.233,0.379],[-4.774,0.133,0.546,0.226,0.353],[-5.129,0.102,0.466,0.202,0.307],[-5.484,0.071,0.351,0.159,0.235],[-5.706,0.05,0.253,0.121,0.174],[-5.848,0.025,0.155,0.085,0.113]] as JetSec[], 2.2, true, 2.2);
      const WR = [[0.684,0.039,0.613,2.456,0.399],[0.906,0.055,0.599,2.42,0.387],[1.35,0.088,0.568,2.327,0.362],[2.016,0.136,0.551,2.22,0.325],[2.682,0.185,0.52,2.096,0.288],[3.57,0.25,0.48,1.932,0.239],[4.458,0.315,0.44,1.772,0.19],[5.346,0.38,0.4,1.607,0.14],[5.568,0.396,0.391,1.567,0.128],[5.635,0.401,0.386,1.532,0.124],[5.679,0.404,0.351,1.27,0.11],[5.71,0.407,0.289,1.03,0.085],[5.746,0.409,0.084,0.511,0.06],[5.773,0.411,-0.084,0.115,0.025]] as WingRow[];
      const TR = [[0.284,0.568,-4.64,1.394,0.1],[0.506,0.568,-4.707,1.359,0.098],[0.773,0.568,-4.782,1.257,0.094],[1.128,0.568,-4.889,1.119,0.087],[1.483,0.568,-4.991,0.981,0.08],[1.838,0.568,-5.093,0.844,0.072],[1.972,0.568,-5.142,0.75,0.066],[2.025,0.568,-5.195,0.622,0.055],[2.06,0.568,-5.284,0.422,0.04],[2.078,0.568,-5.417,0.178,0.02]] as WingRow[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 9 && i !== 11);
      // Kanat altında kökte yağ soğutucu (çizim: ön görünüşte 1,27 m'de yarım daire, yan görünüşte ağzı veterin ortasında); arkası
      // incelerek firar kenarına uzanır
      const oil = new JetHull([[-0.28, 0.11, -0.05, -0.23, -0.14], [-0.36, 0.15, -0.02, -0.26, -0.13], [-0.9, 0.14, -0.02, -0.25, -0.12], [-1.3, 0.09, -0.02, -0.17, -0.08], [-1.75, 0.03, -0.02, -0.07, -0.04]] as JetSec[], 2.2, true);
      const gq = (x: number) => rowAt(WR, x);
      const pq = gq(5.0);
      // Gövde yüzeyinde verilen yüksekliğin açısı (ring'in tersi; ön gövde)
      const angY = (z: number, yv: number) => {
        const [, , top, bot, wy] = H.at(z);
        const up = yv >= wy;
        const k = Math.min(0.999, Math.abs(yv - wy) / (up ? top - wy : wy - bot)) ** ((up ? 2.6 : 2.25) / 2);
        return (up ? 1 : -1) * Math.asin(k);
      };
      // Teker yuvası: gövdenin yanına oturan yuvarlak ağ (çizim: merkez z 0,342, y −0,413, yarıçap 0,324)
      const wellDisc = (s: number): Geo => {
        const N = DETAIL ? 18 : 10;
        const RS = [0, 0.11, 0.22, 0.324];
        const pos: number[] = [];
        const idx: number[] = [];
        for (const r of RS) {
          for (let k = 0; k < (r ? N : 1); k++) {
            const t = (k / N) * Math.PI * 2;
            const z = 0.342 + r * Math.cos(t), y = -0.413 + r * Math.sin(t);
            pos.push(s * (H.sideX(z, y) + 0.008), y, z);
          }
        }
        for (let i = 0; i < RS.length - 1; i++) {
          for (let k = 0; k < N; k++) {
            const k1 = (k + 1) % N;
            const b0 = 1 + i * N;
            if (i === 0) idx.push(0, b0 + k, b0 + k1);
            else {
              const a0 = 1 + (i - 1) * N;
              idx.push(a0 + k, b0 + k, b0 + k1, a0 + k, b0 + k1, a0 + k1);
            }
          }
        }
        if (s < 0) for (let i = 0; i < idx.length; i += 3) [idx[i + 1], idx[i + 2]] = [idx[i + 2], idx[i + 1]];
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setIndex(idx);
        g.computeVertexNormals();
        return g;
      };
      return {
        solids: [
          HC.geo(16, [false, false]),
          H.geo(16, [false, true]),
          HS.geo(12, [true, true]),
          // Kaporta ağzı: içte koyu boru, dipte motor yüzü; tepede karbüratör ağzı
          tag(new JetHull([[1.932, 0.455, 0.492, -0.418, 0.037], [1.7, 0.45, 0.487, -0.413, 0.037]], 2.1, false).geo(16), 'dark'),
          // Dudağın ön yüzü: dış kaportadan iç boruya halka (gövde boyasında)
          new THREE.RingGeometry(0.45, 0.535, sg(16)).translate(0, 0.037, 1.931),
          tag(HC.disc(1.932, 1, 16).translate(0, 0, -0.2), 'dark'),
          new THREE.CylinderGeometry(0.2, 0.22, 0.12, sg(12)).rotateX(Math.PI / 2).translate(0, 0.02, 1.8),
          ...crudeCyl(Array.from({ length: DETAIL ? 14 : 7 }, (_, i) => {
            const back = i >= 7;
            const a = ((i % 7) / 7 + (back ? 0.5 / 7 : 0)) * Math.PI * 2 + Math.PI / 2;
            const r = back ? 0.33 : 0.36;
            return tag(new THREE.BoxGeometry(0.13, 0.11, 0.14).rotateZ(a).translate(Math.cos(a) * r, 0.02 + Math.sin(a) * r, back ? 1.66 : 1.78), 'dark');
          })),
          tag(new THREE.SphereGeometry(1, sg(10), sg(5)).scale(0.13, 0.03, 0.04).translate(0, 0.47, 1.9), 'dark'),
          spinnerRows([[2.57, 0], [2.54, 0.05], [2.47, 0.078], [2.38, 0.088], [2.24, 0.088], [2.1, 0.1], [1.98, 0.13], [1.93, 0.14]], 0),
          // Kaporta kapakları (arka kenar) ve egzozlar
          ...(DETAIL ? [tag(new JetHull([[0.975, 0.738, 0.778, -0.796, -0.009], [0.935, 0.733, 0.773, -0.792, -0.009]], 2.2, false).geo(16), 'dark')] : []),
          ...stubRow(H, 2, 0.92, 0.17, -0.47, 0.045),
          // Karında gözetleme pencereleri (kanadın altında, iki yanda)
          ...[1, -1].flatMap((s) => [
            tag(H.patch(s, -0.42, -0.78, angY(-0.6, -0.68), angY(-0.6, -0.5), 0.004), 'dark'),
            ...(DETAIL ? [tag(H.patch(s, -0.42, -0.78, angY(-0.6, -0.68), angY(-0.6, -0.5), 0.009), 'glass')] : []),
          ]),
          // Teker yuvaları gövdenin yanında, kanadın altında (takım toplanınca lastik burada durur)
          ...[1, -1].map((s) => tag(wellDisc(s), 'dark')),
          // Kokpit içi ve kapak
          tag(H.patch(1, -0.2, -1.3, Math.PI / 2 - 0.4, Math.PI / 2 + 0.4, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[-0.044, 0.29, 0.9, 0.6, 0.84], [-0.244, 0.32, 1.057, 0.6, 0.82], [-0.591, 0.337, 1.221, 0.6, 0.775]],
            glass: [[-0.591, 0.34, 1.223, 0.55, 0.775], [-0.91, 0.346, 1.196, 0.55, 0.73], [-1.132, 0.342, 1.183, 0.55, 0.7], [-1.288, 0.333, 1.161, 0.55, 0.677]],
            aft: [[-1.27, 0.33, 1.15, 0.6, 0.68], [-1.31, 0.32, 1.14, 0.6, 0.68]],
            frames: [-0.591, -0.91, -1.288],
            posts: [[0.28, 0.835, -0.05], [0.26, 1.1, -0.58]],
            pilot: { z: -0.85, len: 1.0, h: 0.36, y: 0.68, w: 0.28 },
            p: 2.6,
            screenP: 2.4,
            rails: [0.65],
          }),
          ...planWing(WL, { xh: 0.72, span: [3.68, 5.55] }),
          ...rowFlap(WR, 0.72, 3.6, 0.78),
          // Yağ soğutucular kökte kanat altında
          ...[1, -1].flatMap((s) => [
            underPaint(oil.geo(10, [false, true]).translate(s * 1.27, 0, 0)),
            radFace(oil.disc(-0.28, 1, 10).translate(s * 1.27, 0, -0.03), 0.04, 0.06),
          ]),
          // Kanatta üçer 12,7 mm: hücum kenarından az taşan namlular
          ...(DETAIL ? [1, -1].flatMap((s) => [1.99, 2.17, 3.07].map((x) => {
            const q = gq(x);
            return tag(rod(v(s * x, q[1] - 0.03, q[2] - 0.05), v(s * x, q[1] - 0.03, q[2] + 0.06), 0.016, 5), 'dark');
          })) : []),
          // Kanat üstünde katlama menteşesinin kabarcığı (Sto-Wing: kanat arkaya katlanır)
          ...(DETAIL ? [1, -1].map((s) => {
            const q = gq(1.85);
            return new THREE.SphereGeometry(1, sg(8), sg(5)).scale(0.06, 0.04, 0.13).translate(s * 1.85, q[1] + q[4] * 0.5 - 0.012, -0.2);
          }) : []),
          // Kayar kapağın sırttaki rayları
          ...(DETAIL ? [1, -1].map((s) => tag(rod(v(s * 0.336, 0.69, -1.3), v(s * 0.334, 0.625, -1.97), 0.009, 4), 'dark')) : []),
          // Pitot borusu iskele kanadında, kanat altından öne
          tag(rod(v(5.0, pq[1] - 0.06, pq[2] + 0.05), v(5.0, pq[1] - 0.06, pq[2] + 0.5), 0.012, 5), 'dark'),
          // Anten direği sırtta, öne eğik; tel dikey kuyruğun tepesindeki direğe
          mastRod(1.0, -2.13, 1.51, -1.91, 0.02),
          mastRod(1.883, -5.462, 2.251, -5.462, 0.012),
          tag(rod(v(0, 1.51, -1.91), v(0, 2.25, -5.46), 0.004, 3), 'dark'),
          ...planWing(TR, { xh: 0.58, span: [0.284, 2.0], name: 'elevator' }),
          ...hingedFin(H, [[0.626,-3.908],[0.675,-4.201],[0.808,-4.489],[1.115,-4.782],[1.39,-4.929],[1.652,-5.071],[1.767,-5.16],[1.825,-5.191],[1.869,-5.333],[1.883,-5.404]], [[0.151,-5.83],[0.253,-5.972],[0.369,-6.106],[1.008,-6.061],[1.71,-5.99],[1.772,-5.964],[1.843,-5.861],[1.878,-5.706],[1.883,-5.484]], -5.422, 0.1, 0.035),
          ...fixedTailWheel(-4.782, -0.599, 0.124, 0.07, -0.324, -4.685),
          // Kuyrukta iniş kancası (karına yatık)
          ...(DETAIL ? [tag(rod(v(0, -0.2, -5.1), v(0, -0.12, -5.72), 0.018, 5), 'dark')] : []),
        ],
        props: [{ z: 2.131, y: 0, r: 1.49, blades: 3 }],
        markZ: -3.6,
        markR: 0.45,
        soot: [[0.7, -0.47, 0.9, 2.2]],
        ownMast: true,
        ownPitot: true,
        flushGuns: true,
        lights: [
          { p: [5.773, 0.411, -0.03], kind: 'red' },
          { p: [-5.773, 0.411, -0.03], kind: 'green' },
          { p: [0, 0.25, -5.85], kind: 'white' },
        ],
      };
    }
    case 'f6f': {
      // F6F-5 Hellcat, üç görünüş çiziminden (81 piksel/m). İri gövde, yüksek kapak ve ilerisinde derin kaporta; altında yağ soğutucu. Geniş, düz kenarlı kanat, takım geriye toplanır.
      const H = new JetHull([[2.31,0.654,0.457,-0.469,-0.043],[0.95,0.802,0.889,-1.025,-0.145],[-0.35,0.72,1.012,-0.993,-0.07],[-1.71,0.651,1.013,-0.956,-0.05],[-2.26,0.623,1.111,-0.941,0.003],[-4.48,0.374,0.581,-0.745,-0.135],[-5.22,0.234,0.519,-0.677,-0.127],[-7.08,0.025,0.272,-0.469,-0.128]] as JetSec[], 2.3, true, 2);
      const WR = [[0.7,-0.62,0.702,3.086,0.58],[2,-0.458,0.579,2.654,0.46],[4,-0.208,0.394,2.099,0.3],[6,0.042,0.246,1.667,0.15],[6.3,0.08,0.209,1.605,0.11],[6.45,0.099,0.06,1.358,0.07],[6.53,0.109,-0.223,0.741,0.015]] as WingRow[];
      const TR = [[0.08,0.185,-5.322,1.778,0.148],[0.2,0.185,-5.347,1.728,0.146],[1.5,0.185,-5.656,1.321,0.119],[2.5,0.185,-5.927,1.05,0.098],[2.8,0.185,-6.088,0.679,0.092],[2.9,0.185,-6.396,0.124,0.09]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.31, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.31, 0.604, 0.407, -0.419, -0.043], [2.21, 0.594, 0.397, -0.409, -0.043]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.283, 0.283, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, -0.006, 2.21),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.356;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, -0.006 + Math.sin(a) * r, 2.22), 'dark');
          })),
          spinnerRows([[2.9,0],[2.78,0.14],[2.55,0.18],[2.32,0.19]], 0),
          ...stubRow(H, 3, 0.826, 0.2, -0.55, 0.06),
          tag(H.patch(1, -0.704, -1.705, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.347,0.202,1.012,0.76,0.926],[-0.754,0.3264,1.358,0.76,1.143]], glass: [[-0.754,0.3264,1.358,0.76,1.143],[-0.964,0.34,1.42,0.76,1.177],[-1.495,0.35,1.383,0.76,1.157],[-1.705,0.2,1.074,0.76,0.987]], aft: [[-1.665,0.184,1.064,0.76,0.987],[-1.845,0.12,1.044,0.76,0.987]], frames: [-0.754,-1.088,-1.458], posts: [[0.182,0.972,-0.347],[0.3,1.328,-0.754]], pilot: { z: -1.4, len: 1.35, h: 0.36, y: 0.94, w: 0.3 }, p: 3.2, rails: [1.2] }),
          mastRod(1.012, -2.075, 1.753, -2.112, 0.012),
          tag(rod(new THREE.Vector3(0, 1.753, -2.112), new THREE.Vector3(0, 1.877, -6.396), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.8, span: [4.3,6.2] }),
          ...rowFlap(WR, 0.7, 4.2, 0.78),
          ...[1, -1].flatMap((s) => [2.25,2.5,2.75].map((x: number) => {
            const q = rowAt(WR, x);
            return tag(new THREE.SphereGeometry(1, sg(4), sg(3)).scale(0.022, 0.022, 0.04).translate(s * x, q[1] + 0.012, q[2] - 0.005), 'dark');
          })),
          
          underPaint(new JetHull([[1.69, 0.16, -0.72, -0.86, -0.78], [1.381, 0.22, -0.72, -0.92, -0.8], [0.702, 0.2, -0.78, -0.92, -0.84]], 2.8, false).geo(10)),
          ...planWing(TR, { xh: 0.55, span: [0.2,2.6], name: 'elevator' }),
          ...hingedFin(H, [[0.086,-5.347],[0.642,-5.47],[0.704,-5.619],[1.691,-6.088],[1.852,-6.396]], [[-0.593,-6.705],[-0.469,-7.075],[-0.099,-7.174],[1.63,-6.977],[1.852,-6.767]], -6.643, 0.15, 0.06),
          ...retractTailWheel(-5.865, -0.938, 0.12, 0.07, -0.531, -5.779),
        ],
        props: [{ z: 2.431, y: 0, r: 1.98, blades: 3 }],
        markZ: -3.1,
        markR: 0.42,
        soot: [[0.62,-0.55,0.9,2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.55, 0.109, -0.594], kind: 'red' },
          { p: [-6.55, 0.109, -0.594], kind: 'green' },
          { p: [0, -0.099, -7.194], kind: 'white' },
        ],
      };
    }
    case 'lancaster': {
      // Lancaster B Mk III, üç görünüş çiziminden (28,5 piksel/m). Düz yanlı derin gövde, geniş kapak ve önünde burun tareti, sırtta orta taret, kuyrukta dört tüfekli taret. Çene radyatörlü dört Merlin motoru, oval iki dikey kuyruk. Takım geriye nacelleye, kuyruk tekeri sabit.
      const H = new JetHull([[9.43,0.75,0.772,-1.228,-0.308],[8.55,0.797,1.053,-1.283,-0.208],[6.62,0.9,1.088,-1.404,-0.258],[4.69,0.895,1.123,-1.388,-0.233],[-1.8,0.88,0.891,-1.333,-0.31],[-7.06,0.55,0.702,-0.702,-0.056],[-10.22,0.2,0.07,-0.07,-0.006]] as JetSec[], 2.7, true, 2.3);
      const WR = [[1,-0.2,6.269,5.965,1.15],[4,0.115,5.989,5.158,1],[8,0.535,5.217,3.685,0.62],[12,0.955,4.515,2.456,0.38],[14.9,1.26,3.989,1.404,0.2],[15.4,1.312,3.462,0.421,0.08],[15.55,1.328,3.287,0.105,0.02]] as WingRow[];
      const TR = [[0.3,0.772,-5.941,2.702,0.16],[2.5,0.772,-6.187,2.281,0.16],[4.2,0.772,-6.538,1.579,0.16],[5.05,0.772,-7.239,0.351,0.16]] as WingRow[];
      const NR = [[7.497,0.32,0.32,-0.45,-0.05],[6.445,0.55,0.5,-0.82,-0.12],[3.462,0.58,0.48,-0.85,-0.15],[0.48,0.25,0.25,-0.55,-0.15],[-0.397,0.04,0.05,-0.25,-0.1]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number, dy: number, dz: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, dy, dz),
        tag(pod.disc(7.497, 1, 12).translate(s * x, dy, dz + 0), 'dark'),
        spinnerRows([[8.445,0],[8.024,0.2],[7.322,0.34]], 0, s * x).translate(0, dy, dz),
        ...[],
        ...Array.from({ length: 6 }, (_, i) => tag(new THREE.CylinderGeometry(0.035, 0.05, 0.13, sg(5)).rotateZ(-s * Math.PI / 2).rotateY(s * 0.55).translate(s * (x + 0.55 + 0.02), 0.1 + dy, 6.445 + dz - i * 0.2), 'dark')),
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 8.004, 4.69, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({ screen: [[8.55,0.298,1.053,0.63,0.881],[7.954,0.48,1.404,0.63,1.11]], glass: [[7.954,0.48,1.404,0.63,1.11],[7.497,0.5,1.474,0.63,1.148],[5.568,0.5,1.404,0.63,1.11],[4.69,0.28,1.123,0.63,0.955]], aft: [[4.73,0.258,1.113,0.63,0.955],[4.55,0.168,1.093,0.63,0.955]], frames: [7.954,6.796,5.918], posts: [[0.268,1.013,8.55],[0.442,1.374,7.954]], pilot: { z: 7.146, len: 1.35, h: 0.36, y: 0.81, w: 0.3 }, p: 3, rails: [1.1] }),
          ...podAt(3.7, 0, 0),
          ...podAt(8, 0.25, 0.1),
          ...planWing(WR, { xh: 0.76, span: [8.5,14.7] }),
          ...rowFlap(WR, 1.2, 8.2, 0.76),
          // Nişancı kabarcığı: perçinli kalın dikey şeritler, altta düz pencerenin bandı, üstü ve arkası metal (fotoğraf)
          ...noseGlass(LANC_NOSE, [], []),
          ...glazedNose(LANC_NOSE, {
            rings: [9.45], ribs: [], ribZ: [0, 0], r: 0.026, w: 0.03,
            metal: [[9.8, 9.4, 0.05, Math.PI / 2]],
            front: [
              [[0.2, 0.06], [0.21, -0.5], [0.18, -0.85], [0.14, -1.08]],
              [[0, 0.07], [0.3, 0.05], [0.52, -0.04], [0.64, -0.2]],
            ],
            // Dış şerit yan yüzeyde (önden verilince kubbenin kenarında kırık çıkıyordu)
            zLines: [[[9.8, 0.05], [9.47, 0.05]], [[9.86, -0.05], [9.78, -0.55], [9.85, -1.0], [9.98, -1.4]]],
          }),
          tag(H.disc(9.43, 1, 14), 'dark'),
          ...turretDome(0.702, 9.497, 0.45, 0.85, [0, 0.772, 10.655], 0.08),
          ...turretDome(0.842, -3.029, 0.52, 0.72, [0, 1.193, -4.432], 0.08),
          ...turretDome(0.175, -9.59, 0.5, 0.95, [0, 0.175, -10.854], 0.14),
          ...[1, -1].flatMap((s) => [-0.046, -1.275, -2.503].map((z) => tag(H.patch(s, z, z - 0.3, 0.45, 0.62, 0.006), 'dark'))),
          ...planWing(TR, { xh: 0.62, span: [0.3,4.3], name: 'elevator' }),
          ...hingedFin(H, [[-1.579,-6.994],[0,-6.959],[1.404,-7.134],[2.456,-7.59],[2.632,-7.941]], [[-1.614,-7.941],[-0.351,-8.713],[1.404,-8.713],[2.351,-8.292],[2.632,-7.941]], -7.941, 0.18, 0.06, 5, 'rudder'),
          ...hingedFin(H, [[-1.579,-6.994],[0,-6.959],[1.404,-7.134],[2.456,-7.59],[2.632,-7.941]], [[-1.614,-7.941],[-0.351,-8.713],[1.404,-8.713],[2.351,-8.292],[2.632,-7.941]], -7.941, 0.18, 0.06, -5, 'rudderR'),
          ...fixedTailWheel(-7.59, -1.263, 0.26, 0.14, -0.526, -7.064),
          
        ],
        props: [{ z: 7.848, x: 3.7, y: 0, r: 1.98, blades: 3 }, { z: 7.848, x: -3.7, y: 0, r: 1.98, blades: 3 }, { z: 7.948, x: 8, y: 0.25, r: 1.98, blades: 3 }, { z: 7.948, x: -8, y: 0.25, r: 1.98, blades: 3 }],
        markZ: -3,
        markR: 0.68,
        soot: [[4.3,0.1,4.5,3.5]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [15.57, 1.328, 3.234], kind: 'red' },
          { p: [-15.57, 1.328, 3.234], kind: 'green' },
          { p: [0,0.351,-10.503], kind: 'white' },
        ],
      };
    }
    case 'mosquito': {
      // Mosquito FB, üç görünüş çiziminden (64 piksel/m). Ahşap, pürüzsüz, ince gövde; kapak iki kişilik yan yana, Merlin motorları uzun sivri nacellerde. Kanat hücum kenarının iç kısmında radyatör ağızları, burunda dört tüfek. Takım geriye nacelleye, kuyruk tekeri toplanır.
      const H = new JetHull([[4.75,0.201,0.157,-0.158,-0.013],[4.21,0.421,0.358,-0.544,-0.129],[3.11,0.663,0.5,-0.788,-0.196],[1,0.7,0.705,-0.764,-0.088],[-0.79,0.644,0.875,-0.625,0.065],[-4.7,0.336,0.834,-0.156,0.3],[-5.33,0.264,0.828,-0.054,0.351],[-6.34,0.149,0.736,0.109,0.397],[-7.04,0.051,0.672,0.312,0.478]] as JetSec[], 2.3, true, 2.1);
      const WR = [[0.6,-0.211,2.722,4.531,0.66],[0.75,-0.2,2.644,4.25,0.62],[3.1,-0.024,2.175,3.047,0.5],[6,0.194,2.05,2.063,0.27],[7.7,0.321,1.925,1.344,0.13],[8,0.344,1.784,0.859,0.08],[8.25,0.362,1.425,0.063,0.012]] as WingRow[];
      const TR = [[0.1,0.547,-5.825,1.719,0.138],[0.2,0.547,-5.872,1.641,0.136],[1.5,0.547,-6.028,1.485,0.114],[2.5,0.547,-6.341,1.093,0.096],[3,0.547,-6.653,0.625,0.087],[3.18,0.547,-6.966,0.078,0.084]] as WingRow[];
      const NR = [[3.941,0.3,0.3,-0.35,-0.03],[3.112,0.42,0.42,-0.75,-0.14],[1.55,0.43,0.55,-0.85,-0.14],[0.144,0.35,0.35,-0.78,-0.2],[-1.263,0.04,-0.1,-0.4,-0.24]] as JetSec[];
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, 0, 0),
        tag(pod.disc(3.941, 1, 12).translate(s * x, 0, 0), 'dark'),
        spinnerRows([[4.644,0],[4.362,0.17],[3.894,0.3]], 0, s * x),
        ...[],
        ...Array.from({ length: 6 }, (_, i) => tag(new THREE.CylinderGeometry(0.035, 0.05, 0.13, sg(5)).rotateZ(-s * Math.PI / 2).rotateY(s * 0.55).translate(s * (x + 0.45 + 0.02), 0, 3.503 - i * 0.19), 'dark')),
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 2.694, 1.003, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({ screen: [[3.112,0.25,0.5,0.5,0.54],[2.644,0.40319999999999995,1.016,0.5,0.838]], glass: [[2.644,0.40319999999999995,1.016,0.5,0.838],[2.409,0.42,1.047,0.5,0.855],[1.394,0.42,0.984,0.5,0.82],[1.003,0.25,0.891,0.5,0.769]], aft: [[1.043,0.23,0.881,0.5,0.769],[0.863,0.15,0.861,0.5,0.769]], frames: [2.644,2.253,1.862,1.394], posts: [[0.225,0.46,3.112],[0.371,0.986,2.644]], pilot: { z: 2.019, len: 1.35, h: 0.36, y: 0.68, w: 0.3 }, p: 2.8, rails: [1.1] }),
          ...podAt(2.45),
          ...planWing(WR, { xh: 0.8, span: [4.8,7.4] }),
          ...rowFlap(WR, 0.7, 4.7, 0.78),
          mastRod(0.891, -0.169, 1.844, -0.169, 0.014),
          ...[1, -1].map((s) => tag(new THREE.BoxGeometry(1.05, 0.14, 0.03).translate(s * 1.35, -0.125, rowAt(WR, 1.35)[2] - 0.015), 'dark')),
          ...[0.1, -0.1, 0.24, -0.24].map((x) => tag(rod(new THREE.Vector3(x, 0.234, 4.519), new THREE.Vector3(x, 0.125, 4.737), 0.014, 5), 'dark')),
          ...planWing(TR, { xh: 0.62, span: [0.2,2.8], name: 'elevator' }),
          ...hingedFin(H, [[0.625,-5.013],[0.859,-5.403],[1.953,-5.716],[2.5,-6.028],[2.922,-6.342]], [[0.672,-6.497],[0.672,-7.122],[0.781,-7.044],[1.797,-7.013],[2.422,-6.809],[2.922,-6.402]], -6.372, 0.14, 0.05),
          ...retractTailWheel(-6.653, -0.156, 0.17, 0.09, 0.156, -6.419),
          
        ],
        props: [{ z: 4.284, x: 2.45, y: 0, r: 1.75, blades: 3 }, { z: 4.284, x: -2.45, y: 0, r: 1.75, blades: 3 }],
        markZ: -3.1,
        markR: 0.42,
        soot: [[2.9,0,2.7,3]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [8.27, 0.362, 1.393], kind: 'red' },
          { p: [-8.27, 0.362, 1.393], kind: 'green' },
          { p: [0,1.5,-7.075], kind: 'white' },
          { p: [3.4,-0.10125000000000003,1.5], kind: 'landing' },
        ],
      };
    }
    case 'whirlwind': {
      // Westland Whirlwind Mk I, Greg Goebel'in üstten silüetinden (Commons, kamu malı; açıklık 13,72 m, boy 9,83 m) ve
      // fotoğraflardan (L6845, L6844, P6997, P7048). İnce uzun gövde, burnunda kümelenmiş dört 20 mm Hispano (namlular burundan
      // taşar), tek parça damla kanopi, önünde anten direği. Peregrine motorları kanadın önüne uzanan ince nasellerde, üç palalı
      // pervane; egzoz naselin dış yanında uzun boru. Radyatörler orta kanadın hücum kenarında. Yatay kuyruk dikey kuyruğun
      // ortasında, birleşim yerinde mermi biçimli kaporta; dümen gövdenin altına iner. Takım geriye nasellere, kuyruk tekeri toplanır.
      const H = new JetHull([[2.15,0.07,0.1,-0.16,-0.03],[2.08,0.18,0.2,-0.3,-0.05],[1.98,0.25,0.27,-0.39,-0.06],[1.81,0.33,0.35,-0.5,-0.08],[1.57,0.39,0.42,-0.6,-0.1],[1.11,0.415,0.48,-0.68,-0.12],[0.64,0.42,0.52,-0.72,-0.12],[0.18,0.41,0.55,-0.75,-0.12],[-0.75,0.395,0.56,-0.74,-0.1],[-1.68,0.4,0.55,-0.7,-0.08],[-2.61,0.385,0.53,-0.63,-0.05],[-3.54,0.35,0.51,-0.56,-0.02],[-4.47,0.3,0.48,-0.48,0],[-5.4,0.23,0.45,-0.4,0.03],[-6.33,0.13,0.42,-0.3,0.06],[-7.0,0.08,0.38,-0.18,0.08],[-7.45,0.035,0.3,-0.04,0.12]] as JetSec[], 2.2, true, 2.1);
      // Kanat: orta bölüm düz (naselin dışına dek), dışı 3,5° dihedralli; hücum kenarı dışta geriye kayar, firar kenarı düz
      const WR = [[0.2,-0.4,0.8,2.03,0.345],[2.4,-0.4,0.8,2.02,0.287],[2.92,-0.371,0.8,2.0,0.27],[3.5,-0.336,0.75,1.88,0.24],[4.09,-0.3,0.7,1.72,0.21],[4.67,-0.264,0.65,1.56,0.172],[5.26,-0.228,0.61,1.36,0.139],[5.84,-0.193,0.56,1.17,0.11],[6.42,-0.157,0.53,1.0,0.08],[6.66,-0.142,0.51,0.9,0.064],[6.8,-0.134,0.45,0.66,0.045],[6.88,-0.129,0.33,0.3,0.02]] as WingRow[];
      const TR = [[0.1,1.28,-6.0,1.24,0.13],[0.39,1.28,-6.0,1.22,0.125],[1.17,1.28,-6.08,1.05,0.105],[1.75,1.28,-6.16,0.9,0.09],[2.14,1.28,-6.22,0.77,0.08],[2.34,1.28,-6.28,0.58,0.07],[2.45,1.28,-6.37,0.25,0.05]] as WingRow[];
      // Nasel: kaporta ağzından kanadın firar kenarının ardına; altı toplanan tekeri alır
      const NR = [[2.05,0.43,-0.1,-0.96,-0.53],[1.75,0.48,-0.04,-1.08,-0.55],[1.25,0.5,0.0,-1.2,-0.58],[0.6,0.5,-0.02,-1.3,-0.62],[0.0,0.47,-0.07,-1.3,-0.65],[-0.6,0.42,-0.15,-1.2,-0.66],[-1.1,0.32,-0.26,-1.0,-0.63],[-1.45,0.18,-0.38,-0.8,-0.6],[-1.65,0.03,-0.52,-0.64,-0.58]] as JetSec[];
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const pod = new JetHull(NR, 2.2);
      const podAt = (x: number): Geo[] => [1, -1].flatMap((s) => [
        pod.geo(12, [false, true]).translate(s * x, 0, 0),
        tag(pod.disc(2.05, 1, 12).translate(s * x, 0, 0), 'dark'),
        // Göbek boyalı gövde parçası (koyu değil): dokuda ve kodla boyamada Sky (`liveries.ts` nose)
        body([[2.45,0],[2.36,0.2],[2.22,0.34],[2.05,0.42]], 10, { x: s * x, y: -0.53, smooth: true }),
        // Egzoz: naselin dış yanında, kaportadan kanadın firar kenarına uzanan boru; ucu açık
        body([[1.85,0],[1.82,0.07],[1.74,0.1],[-1.1,0.1]], 8, { x: s * (x + 0.44), y: -0.84, smooth: true }),
        tag(new THREE.CircleGeometry(0.085, sg(8)).rotateY(Math.PI).translate(s * (x + 0.44), -0.84, -1.105), 'dark'),
      ]);
      // Burun topları: üstte iki, altta iki (daha aralıklı); namlular burundan taşar
      const guns = ([[0.085, 0.22, 2.75], [-0.085, 0.22, 2.75], [0.155, 0.04, 2.65], [-0.155, 0.04, 2.65]] as V3[]).flatMap(([x, y, tip]) => [
        tag(rod(v(x, y, 1.9), v(x, y, tip), 0.02, 6), 'dark'),
        tag(rod(v(x, y, 1.95), v(x, y, 2.2), 0.036, 6), 'dark'),
        tag(rod(v(x, y, tip - 0.07), v(x, y, tip), 0.028, 6), 'dark'),
      ]);
      return {
        solids: [
          H.geo(14, [true, true]),
          tag(H.patch(1, 0.44, -1.63, Math.PI / 2 - 0.6, Math.PI / 2 + 0.6, 0.006), 'dark'),
          ...jetCanopy({ screen: [[0.48,0.24,0.53,0.3,0.5],[0.02,0.34,0.96,0.3,0.78]], glass: [[0.02,0.34,0.96,0.3,0.78],[-0.33,0.37,1.02,0.3,0.8],[-0.78,0.37,1.02,0.3,0.8],[-1.18,0.31,0.93,0.32,0.74],[-1.48,0.2,0.8,0.36,0.66],[-1.68,0.06,0.66,0.4,0.6]], aft: [[-1.66,0.06,0.65,0.4,0.6],[-1.78,0.02,0.6,0.42,0.58]], frames: [0.02], posts: [[0.24,0.53,0.48],[0.34,0.95,0.03]], pilot: { z: -0.63, len: 1.3, h: 0.36, y: 0.62, w: 0.3 } }),
          ...guns,
          ...podAt(1.9),
          ...planWing(WR, { xh: 0.75, span: [4.4,6.55] }),
          ...rowFlap(WR, 0.45, 1.38, 0.75, 'flapD'),
          ...rowFlap(WR, 2.42, 4.35, 0.75),
          // Radyatör ağızları: orta kanadın hücum kenarında, gövde ile nasel arasında
          ...[1, -1].map((s) => tag(new THREE.BoxGeometry(0.85, 0.12, 0.03).translate(s * 0.92, -0.4, 0.785), 'dark')),
          // Anten direği ön camın önünde, tel dikey kuyruğun tepesine
          mastRod(0.495, 0.85, 1.02, 0.78, 0.014),
          tag(rod(v(0, 1.02, 0.78), v(0, 2.16, -6.56), 0.006, 3), 'dark'),
          tag(rod(v(0, 1.96, -6.63), v(0, 2.18, -6.55), 0.012, 4), 'dark'),
          ...planWing(TR, { xh: 0.66, span: [0.18,2.35], name: 'elevator' }),
          body([[-5.7,0],[-5.78,0.06],[-5.92,0.095],[-6.15,0.11],[-6.55,0.11],[-6.85,0.085],[-7.0,0.04],[-7.06,0]], 8, { y: 1.28, smooth: true }),
          ...hingedFin(H, [[0.4,-5.45],[0.55,-5.62],[0.8,-5.78],[1.1,-5.9],[1.4,-6.0],[1.65,-6.1],[1.85,-6.25],[1.96,-6.45],[2.0,-6.7],[2.0,-6.85]], [[-0.28,-6.95],[-0.33,-7.15],[-0.32,-7.4],[-0.22,-7.6],[-0.02,-7.68],[0.5,-7.7],[1.1,-7.68],[1.5,-7.62],[1.75,-7.5],[1.92,-7.3],[2.0,-7.05]], -6.9, 0.15, 0.06),
          ...retractTailWheel(-6.05, -0.58, 0.12, 0.08, -0.28, -5.85),
        ],
        props: [{ z: 2.2, x: 1.9, y: -0.53, r: 1.525, blades: 3 }, { z: 2.2, x: -1.9, y: -0.53, r: 1.525, blades: 3 }],
        markZ: -2.3,
        markR: 0.46,
        finMarkY: 0.86,
        soot: [[2.34, -0.84, -1.15, 1.2]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.87, -0.13, 0.15], kind: 'red' },
          { p: [-6.87, -0.13, 0.15], kind: 'green' },
          { p: [0, 0.7, -7.72], kind: 'white' },
          { p: [3.9, -0.36, 0.6], kind: 'landing' },
        ],
      };
    }
    case 'beaufighter': {
      // Beaufighter Mk VIC, Emoscopes'un üç görünüş çiziminden (Commons, CC BY-SA 3.0; 408 piksel/m: yan görünüş Mk I(F), üst
      // görünüş TF Mk X, burun Mk VIF'in düz burnu; yükseklikler yan görünüşten) ve fotoğraflardan. Kısa, küt burun pervane
      // diskinin gerisinde; pilot burnun üstündeki çerçeveli kubbede, gözcü arka gövdenin üstündeki pleksiglas kabarcıkta
      // (Vickers K). Hercules VI motorları geniş kaportalarda: önde egzoz toplama halkası, tepede uzun karbüratör ağzı, dış yanda
      // alev söndürücülü egzoz borusu; naselin alt yarısı (ana teker yuvası) firar kenarına dek uzar. Orta kanat: iç kısım düz,
      // naselin dışından 6,5° dihedral; hücum kenarında naselin dışında yağ soğutucu ağzı. Yatay kuyruk 12° dihedral (VIC'nin
      // geç sürümü). Karnın önünde dört 20 mm Hispano, kanatlarda altı 7,7 mm (sağda dört, solda iki). Ana takım geriye nasele,
      // kuyruk tekeri toplanır.
      const H = new JetHull([[2.77,0.05,-0.23,-0.33,-0.28],[2.745,0.2,-0.08,-0.48,-0.28],[2.7,0.285,0,-0.545,-0.285],[2.62,0.35,0.06,-0.6,-0.29],[2.5,0.41,0.125,-0.66,-0.29],[2.32,0.46,0.185,-0.715,-0.3],[2,0.51,0.335,-0.78,-0.3],[1.8,0.55,0.43,-0.81,-0.3],[1.72,0.565,0.47,-0.82,-0.3],[1,0.68,0.55,-0.89,-0.3],[0.8,0.7,0.58,-0.91,-0.3],[0.66,0.71,0.93,-0.92,-0.3],[0.55,0.72,1.065,-0.925,-0.3],[0,0.73,1.06,-0.93,-0.3],[-2,0.735,1.03,-0.92,-0.28],[-3,0.71,0.99,-0.88,-0.25],[-3.6,0.665,0.965,-0.85,-0.22],[-4.5,0.58,0.905,-0.78,-0.18],[-5.5,0.46,0.825,-0.68,-0.12],[-6.6,0.32,0.71,-0.54,-0.04],[-7.2,0.24,0.63,-0.45,0.02],[-7.8,0.15,0.53,-0.36,0.06],[-8.15,0.08,0.45,-0.3,0.08],[-8.3,0.025,0.36,-0.24,0.08]] as JetSec[], 3.2, true, 1.7);
      // Kanat: kökte firar kenarı dolgusu, nasele dek düz, dışı 6,5° dihedral; uç yuvarlak
      const WR = [[0.6,-0.21,1.17,4.07,0.6],[0.76,-0.21,1.165,3.95,0.595],[0.9,-0.21,1.16,3.58,0.59],[1.1,-0.21,1.155,3.4,0.58],[1.35,-0.21,1.15,3.33,0.575],[2,-0.21,1.14,3.26,0.56],[2.75,-0.21,1.13,3.18,0.53],[3.58,-0.17,1.125,3.1,0.46],[5,-0.008,0.965,2.703,0.34],[6.5,0.163,0.797,2.285,0.23],[7.6,0.288,0.673,1.977,0.155],[8.16,0.352,0.61,1.82,0.12],[8.4,0.379,0.48,1.61,0.1],[8.6,0.402,0.28,1.26,0.075],[8.75,0.419,0,0.68,0.04],[8.815,0.426,-0.28,0.1,0.012]] as WingRow[];
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 3 && i !== 12 && i !== 14);
      // Yatay kuyruk: 12° dihedral, düz hücum kenarı, uçta dengeli irtifa dümeni
      const TR = [[0.3,0.52,-6.69,1.8,0.19],[0.42,0.546,-6.69,1.76,0.185],[1.5,0.775,-6.69,1.58,0.15],[2.3,0.945,-6.69,1.447,0.125],[2.6,1.009,-6.72,1.36,0.11],[2.75,1.04,-6.75,1.25,0.1],[2.9,1.072,-6.93,0.99,0.08],[3.03,1.1,-7.27,0.5,0.05],[3.08,1.11,-7.5,0.12,0.02]] as WingRow[];
      // Nasel: kaporta (egzoz halkasından soğutma kapaklarına), arkasında kanadın üstünde sönen sırt, altta teker yuvası
      const NR = [[2.83,0.6,0.33,-0.89,-0.28],[2.8,0.66,0.39,-0.95,-0.28],[2.72,0.68,0.405,-0.965,-0.28],[1.8,0.685,0.41,-0.97,-0.28],[1.55,0.695,0.42,-0.985,-0.28],[1.3,0.69,0.41,-1,-0.29],[0.9,0.675,0.38,-1.04,-0.3],[0.3,0.645,0.3,-1.09,-0.33],[-0.3,0.6,0.2,-1.11,-0.36],[-0.9,0.48,0.1,-1.05,-0.4],[-1.45,0.32,-0.05,-0.92,-0.43],[-1.9,0.16,-0.22,-0.72,-0.44],[-2.15,0.04,-0.33,-0.52,-0.44]] as JetSec[];
      const NX = 2.75;
      const NY = -0.28;
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const both = (f: (s: number) => Geo[]): Geo[] => [1, -1].flatMap(f);
      const pod = new JetHull(NR, 2.3);
      // Kaportanın tepesinde uzun karbüratör hava ağzı (tropikal süzgeçli geç VIC), ağzı kaporta dudağında
      const scoop = new JetHull([[2.74, 0.1, 0.6, 0.4, 0.52], [2.68, 0.16, 0.64, 0.38, 0.52], [2.3, 0.19, 0.645, 0.38, 0.52], [1.9, 0.18, 0.625, 0.38, 0.5], [1.5, 0.12, 0.55, 0.38, 0.46], [1.15, 0.04, 0.44, 0.37, 0.41]] as JetSec[], 2.4);
      // Hücum kenarında naselin dışında yağ soğutucu ağzı
      const CX = 4.28;
      const cooler = new JetHull([[1.21, 0.19, 0.04, -0.22, -0.09], [1.16, 0.22, 0.08, -0.26, -0.09], [0.85, 0.2, 0.07, -0.25, -0.09], [0.55, 0.1, 0.02, -0.2, -0.09]] as JetSec[], 3);
      const podAt = (s: number): Geo[] => [
        pod.geo(12, [false, true]).translate(s * NX, 0, 0),
        // Kaporta ağzı: dudakta egzoz toplama halkası, içte koyu boru, dipte motor yüzü, redüktör ve iki sıra yedişer silindir
        tag(new THREE.TorusGeometry(0.635, 0.05, sg(3), sg(12)).translate(s * NX, NY, 2.8), 'dark'),
        tag(new JetHull([[2.82, 0.58, 0.3, -0.86, -0.28], [2.66, 0.57, 0.29, -0.85, -0.28]] as JetSec[], 2.3, false).geo(12).translate(s * NX, 0, 0), 'dark'),
        tag(pod.disc(2.72, 1, 12).translate(s * NX, 0, -0.08), 'dark'),
        tag(new THREE.CylinderGeometry(0.3, 0.34, 0.3, sg(12)).rotateX(Math.PI / 2).translate(s * NX, NY, 2.8), 'dark'),
        ...(DETAIL ? Array.from({ length: 14 }, (_, i) => {
          const a = (i / 14) * Math.PI * 2;
          return tag(new THREE.BoxGeometry(0.12, 0.13, 0.13).rotateZ(a).translate(s * NX + Math.cos(a) * 0.46, NY + Math.sin(a) * 0.46, i % 2 ? 2.62 : 2.7), 'dark');
        }) : []),
        spinnerRows([[3.42, 0], [3.38, 0.1], [3.28, 0.19], [3.12, 0.24], [2.97, 0.25]], NY, s * NX),
        // Kaportanın arkasında soğutma kapakları
        tag(new JetHull([[1.6, 0.7, 0.43, -0.99, -0.28], [1.55, 0.698, 0.428, -0.988, -0.28]] as JetSec[], 2.3, false).geo(12).translate(s * NX, 0, 0), 'dark'),
        scoop.geo(8, [false, true]).translate(s * NX, 0, 0),
        tag(scoop.disc(2.74, 1, 8).translate(s * NX, 0, 0.004), 'dark'),
        // Dış yanda alev söndürücülü egzoz borusu: kaporta kapaklarının arkasından kanadın altına
        tag(rod(v(s * (NX + 0.6), -0.6, 1.62), v(s * (NX + 0.66), -0.64, 0.36), 0.075, 8), 'dark'),
        ...(DETAIL ? [0.62, 0.92, 1.22].map((z) => tag(new THREE.TorusGeometry(0.08, 0.012, 4, 10).translate(s * (NX + 0.645), -0.63, z), 'dark')) : []),
        cooler.geo(8, [false, true]).translate(s * CX, 0, 0),
        radFace(cooler.disc(1.21, 1, 8).translate(s * CX, 0, 0.004), 0.06, 0.05),
      ];
      // Kanat tüfekleri: sağ kanatta dört, sol kanatta iki; namlu ağzı hücum kenarında
      const wingGun = (x: number): Geo => {
        const q = rowAt(WR, Math.abs(x));
        return tag(rod(v(x, q[1] - 0.02, q[2] - 0.25), v(x, q[1] - 0.02, q[2] + 0.03), 0.014, 5), 'dark');
      };
      // Gözcü kabarcığı (pleksiglas), arkasında Vickers K
      const CUP = new JetHull([[-2.42, 0.05, 1.08, 1, 1.02], [-2.5, 0.25, 1.2, 0.98, 1.02], [-2.65, 0.33, 1.29, 0.97, 1.02], [-2.85, 0.35, 1.32, 0.96, 1.01], [-3.05, 0.33, 1.27, 0.95, 1], [-3.25, 0.24, 1.15, 0.94, 0.99], [-3.45, 0.1, 1.03, 0.93, 0.97], [-3.55, 0.02, 0.98, 0.93, 0.96]] as JetSec[], 2.2);
      const FIN: [number, number][] = [[0.676,-6.64],[1.03,-6.81],[1.32,-7.01],[1.59,-7.26],[1.81,-7.57],[2.01,-7.87],[2.16,-8.03]];
      const RUD: [number, number][] = [[-0.29,-8.1],[-0.25,-8.45],[-0.15,-8.79],[0.03,-9.02],[0.44,-9.14],[0.93,-9.12],[1.42,-9.04],[1.81,-8.89],[2.11,-8.63],[2.2,-8.38],[2.21,-8.1]];
      const solids: Geo[] = [
        H.geo(13, [true, true]),
        // Kokpit: çerçeveli kubbe; düz ön cam, yan ve tavan camları, arkasında gövde sırtı aynı yükseklikte
        tag(H.patch(1, 1.72, 0.72, Math.PI / 2 - 1.0, Math.PI / 2 + 1.0, 0.006), 'dark'),
        ...jetCanopy({
          screen: [[1.74, 0.4, 0.48, 0.44, 0.46], [1.22, 0.47, 0.99, 0.38, 0.4]],
          glass: [[1.22, 0.47, 0.99, 0.38, 0.4], [0.97, 0.5, 1.075, 0.38, 0.4], [0.75, 0.51, 1.08, 0.38, 0.4]],
          aft: [[0.78, 0.5, 1.075, 0.38, 0.4], [0.6, 0.4, 1.065, 0.45, 0.5]],
          frames: [1.22, 0.97, 0.75],
          posts: [[0.25, 0.49, 1.73], [0.25, 0.78, 1.43]],
          pilot: { z: 1.0, len: 1.2, h: 0.4, y: 0.55, w: 0.36 },
          p: 1.6,
          screenP: 2.6,
          rails: DETAIL ? [1.15] : [],
        }),
        tag(H.patch(1, -2.45, -3.5, Math.PI / 2 - 0.45, Math.PI / 2 + 0.45, 0.004), 'dark'),
        tag(CUP.geo(8), 'glass'),
        tag(rod(v(0, 1.18, -3.05), v(0, 1.24, -3.72), 0.012, 5), 'dark'),
        // Burnun altında dört Hispano: namlular karının yan köşelerinden çıkar (içteki çift önde)
        ...both((s) => [[0.22, -0.75, 1.7, 2.17], [0.36, -0.77, 1.4, 1.88]].map(([x, y, z0, z1]) => tag(rod(v(s * x, y, z0), v(s * x, y, z1), 0.026, 6), 'dark'))),
        // Anten direği sırtta, kanadın üstünde geriye yatık; teli dikey kuyruğun tepesine
        mastRod(1.04, -1.2, 1.62, -1.38, 0.02),
        tag(rod(v(0, 1.61, -1.37), v(0, 2.12, -8.08), 0.004, 3), 'dark'),
        ...podAt(1),
        ...podAt(-1),
        ...[4.75, 5.0, -4.6, -4.85, -5.1, -5.35].map(wingGun),
        ...planWing(WL, { xh: 0.76, span: [5.8, 8.2] }),
        ...rowFlap(WR, 1.1, 2.05, 0.78),
        ...rowFlap(WR, 3.45, 5.75, 0.78),
        ...planWing(TR, { xh: 0.48, span: [0.42, 3.0], name: 'elevator' }),
        ...hingedFin(H, FIN, RUD, -8.05, 0.17, 0.05),
        ...retractTailWheel(-7.14, -0.81, 0.25, 0.12, -0.42, -6.85),
      ];
      // Gözcü kabarcıkta (pilot jetCanopy'nin kaydında)
      canopySink.push({ z: -2.9, len: 0.8, h: 0.34, y: 0.98, w: 0.3, bubble: true, crew: true });
      return {
        solids,
        props: [{ z: 2.97, x: NX, y: NY, r: 1.9, blades: 3 }, { z: 2.97, x: -NX, y: NY, r: 1.9, blades: 3 }],
        markZ: -4.6,
        markR: 0.5,
        soot: [[NX + 0.66, -0.64, 0.36, 1.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [8.79, 0.425, -0.2], kind: 'red' },
          { p: [-8.79, 0.425, -0.2], kind: 'green' },
          { p: [0, 0.45, -9.16], kind: 'white' },
        ],
      };
    }
    case 'hornet': {
      // DH.103 Hornet F.3, airpages'in F Mk.III üç görünüş çiziminden (65,3 piksel/m; yalnız ölçü için) ve fotoğraflardan.
      // İnce, sivri burunlu gövde; tek parça damla kanopi, çerçeve yalnız ön camda. Merlin 130/131 motorları uzun ince
      // kaportalarda, dört palalı pervaneler karşılıklı döner; kaportanın iki yanında altışar egzoz. İç kanadın hücum kenarında
      // (gövde ile nasel arası) radyatör ağızları; iç kanat düz, naselin dışından 3° dihedral, uç küçük ve yuvarlak. Kaportanın
      // arkasında kanadın üstünde sivri kaplama; naselin altı (teker yuvası) firar kenarının ardına uzar. Burnun altında dört
      // 20 mm Hispano. Uzun sırt kanatçıklı dikey kuyruk, düz yatay kuyruk. Ana takım tek amortisörlü (teker bacağın dışında),
      // geriye nasele; kuyruk tekeri toplanır.
      const H = new JetHull([[3.04,0.01,-0.13,-0.21,-0.17],[3,0.07,-0.08,-0.27,-0.17],[2.94,0.12,-0.04,-0.32,-0.18],[2.82,0.21,0.03,-0.42,-0.19],[2.7,0.275,0.1,-0.5,-0.2],[2.57,0.335,0.165,-0.57,-0.2],[2.45,0.385,0.215,-0.62,-0.18],[2.33,0.415,0.27,-0.66,-0.15],[2.21,0.44,0.32,-0.69,-0.12],[2.08,0.45,0.345,-0.72,-0.08],[1.8,0.455,0.37,-0.76,-0.05],[1.4,0.46,0.39,-0.79,-0.05],[0.9,0.46,0.4,-0.8,-0.05],[0.4,0.46,0.41,-0.8,-0.05],[0.1,0.46,0.44,-0.8,-0.05],[-0.2,0.465,0.46,-0.79,-0.06],[-0.75,0.485,0.46,-0.78,-0.08],[-1.25,0.5,0.455,-0.76,-0.1],[-1.84,0.5,0.445,-0.725,-0.11],[-2.33,0.5,0.425,-0.7,-0.12],[-2.82,0.48,0.41,-0.66,-0.13],[-3.3,0.455,0.39,-0.62,-0.12],[-3.8,0.43,0.36,-0.57,-0.11],[-4.3,0.39,0.33,-0.51,-0.09],[-4.8,0.355,0.295,-0.455,-0.08],[-5.3,0.315,0.26,-0.42,-0.08],[-5.76,0.27,0.235,-0.37,-0.07],[-6.2,0.23,0.215,-0.26,-0.03],[-6.7,0.21,0.205,-0.22,-0.01],[-7.1,0.18,0.19,-0.19,0],[-7.32,0.12,0.155,-0.12,0.02],[-7.47,0.05,0.1,-0.03,0.035],[-7.55,0.01,0.05,0.02,0.035]] as JetSec[], 2.5, 1, 2.0);
      // Kanat: iç kısım (gövdeden nasele) düz ve hücum kenarı önde (radyatör ağızları); naselin içinde basamak, dışı 3° dihedral
      const WR = [[0.45,-0.25,1.93,3.69,0.47],[1,-0.25,1.93,3.53,0.46],[1.95,-0.25,1.93,3.26,0.44],[2.45,-0.25,1.58,2.77,0.38],[2.79,-0.244,1.56,2.65,0.36],[3.87,-0.187,1.444,2.225,0.28],[5,-0.128,1.323,1.785,0.21],[6,-0.075,1.217,1.392,0.15],[6.32,-0.058,1.18,1.27,0.13],[6.55,-0.046,1.155,1.19,0.12],[6.7,-0.038,1.12,1.16,0.11],[6.75,-0.036,1.09,1.13,0.1],[6.78,-0.034,1.045,1.04,0.09],[6.81,-0.032,0.96,0.84,0.07],[6.825,-0.032,0.87,0.5,0.045],[6.835,-0.031,0.75,0.15,0.015]] as WingRow[];
      // Ayrıntıda satırlar Chaikin ile yumuşar: uçtaki sık satırlar ve iç kanadın ara satırı gerekmez (üçgen)
      const WL = WR.filter((_, i) => ![1, 9, 11, 13].includes(i));
      // Yatay kuyruk: düz, hücum kenarı hafif ok açılı, uçları yuvarlak
      const TR = [[0.15,0.15,-5.6,1.66,0.15],[0.5,0.15,-5.73,1.47,0.14],[0.8,0.15,-5.82,1.35,0.13],[1.11,0.15,-5.9,1.24,0.12],[1.42,0.15,-5.97,1.14,0.11],[1.72,0.15,-6.05,1.03,0.1],[2.03,0.15,-6.13,0.93,0.09],[2.34,0.15,-6.22,0.81,0.08],[2.64,0.15,-6.31,0.66,0.065],[2.79,0.15,-6.37,0.46,0.05],[2.88,0.15,-6.47,0.22,0.03]] as WingRow[];
      // Nasel: kaporta pervane göbeğinin ardından; arkası kanadın altında teker yuvası, firar kenarının ardında sivri biter
      const NR = [[3,0.36,-0.04,-0.77,-0.4],[2.86,0.372,-0.042,-0.81,-0.41],[2.68,0.4,-0.045,-0.9,-0.43],[2.5,0.428,-0.048,-0.98,-0.45],[2.18,0.44,-0.05,-1.07,-0.5],[1.87,0.448,-0.05,-1.14,-0.54],[1.57,0.45,-0.07,-1.18,-0.57],[1.2,0.455,-0.12,-1.21,-0.6],[0.8,0.465,-0.15,-1.22,-0.62],[0.4,0.47,-0.17,-1.22,-0.63],[0,0.47,-0.19,-1.21,-0.64],[-0.42,0.46,-0.21,-1.185,-0.64],[-0.72,0.39,-0.23,-1.15,-0.64],[-1.03,0.31,-0.27,-1.08,-0.63],[-1.33,0.21,-0.32,-0.96,-0.62],[-1.49,0.14,-0.38,-0.83,-0.6],[-1.64,0.075,-0.46,-0.75,-0.6],[-1.75,0.015,-0.55,-0.63,-0.59]] as JetSec[];
      const NX = 2.2;
      const NY = -0.4;
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const both = (f: (s: number) => Geo[]): Geo[] => [1, -1].flatMap(f);
      const pod = new JetHull(NR, 2.5, 1, 2.2);
      // Kaportanın arkasında kanadın üstüne inen sivri kaplama
      const fair = new JetHull([[1.75, 0.44, -0.045, -0.3, -0.2], [1.45, 0.4, -0.022, -0.3, -0.2], [1.15, 0.31, -0.02, -0.3, -0.2], [0.85, 0.19, -0.028, -0.3, -0.2], [0.6, 0.07, -0.038, -0.3, -0.2], [0.45, 0.01, -0.045, -0.3, -0.2]] as JetSec[], 2.2, 1);
      // Egzoz: kaportanın iki yanında altışar kısa boru (dışa ve geriye bakar)
      const STUBS: [number, number][] = [[2.8, 0.381], [2.63, 0.408], [2.46, 0.43], [2.29, 0.436], [2.12, 0.441], [1.95, 0.446]];
      const podAt = (s: number): Geo[] => [
        pod.geo(12, [false, true]).translate(s * NX, 0, 0),
        tag(pod.disc(3, 1, 12).translate(s * NX, 0, -0.01), 'dark'),
        fair.geo(10, [false, true]).translate(s * NX, 0, 0),
        // Pervane göbeği gövde boyasında (gümüş)
        body([[3.72, 0], [3.66, 0.08], [3.55, 0.145], [3.4, 0.25], [3.25, 0.3], [3.09, 0.335], [3, 0.36]], 10, { x: s * NX, y: NY, smooth: true }),
        ...[1, -1].flatMap((d) => STUBS.map(([z, w]) => tag(new THREE.CylinderGeometry(0.035, 0.048, 0.13, sg(5)).rotateZ(-s * d * Math.PI / 2).rotateY(s * d * 0.6).translate(s * (NX + d * (w + 0.03)), -0.4, z), 'dark'))),
      ];
      // Burun topları: burnun altında yan yana dört namlu ağzı (içteki çift önde), ağızlar gövdeden birkaç santim çıkar
      const guns = both((s) => [[0.08, -0.58, 2.25, 2.56], [0.23, -0.61, 2.0, 2.36]].flatMap(([x, y, z0, z1]) => [
        tag(rod(v(s * x, y, z0), v(s * x, y, z1), 0.024, 6), 'dark'),
        tag(rod(v(s * x, y, z1 - 0.05), v(s * x, y, z1), 0.032, 6), 'dark'),
      ]));
      const FIN: [number, number][] = [[0.4,-3.1],[0.5,-3.47],[0.61,-4.08],[0.72,-4.69],[0.77,-5],[0.85,-5.15],[1.01,-5.32],[1.28,-5.46],[1.56,-5.61],[1.83,-5.79],[2.02,-5.93],[2.1,-6.02]];
      const RUD: [number, number][] = [[0.27,-6.08],[0.28,-6.6],[0.32,-6.75],[0.46,-6.73],[0.82,-6.69],[1.19,-6.68],[1.47,-6.65],[1.65,-6.62],[1.83,-6.57],[1.92,-6.52],[2.02,-6.46],[2.11,-6.39],[2.17,-6.29],[2.19,-6.16],[2.15,-6.07]];
      return {
        solids: [
          H.geo(14, [true, true]),
          // Kokpit: tek parça damla kanopi; ön cam üç parça, çerçeve yalnız ön camda
          tag(H.patch(1, 1.72, 0.1, Math.PI / 2 - 0.7, Math.PI / 2 + 0.7, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[2.1, 0.13, 0.355, 0.3, 0.33], [1.72, 0.37, 0.67, 0.2, 0.42]],
            glass: [[1.72, 0.37, 0.67, 0.2, 0.42], [1.55, 0.385, 0.76, 0.2, 0.44], [1.41, 0.39, 0.79, 0.2, 0.45], [1.11, 0.39, 0.79, 0.2, 0.45], [0.96, 0.385, 0.75, 0.22, 0.45], [0.8, 0.37, 0.72, 0.24, 0.45], [0.65, 0.345, 0.68, 0.27, 0.46], [0.5, 0.31, 0.635, 0.3, 0.46], [0.35, 0.26, 0.59, 0.33, 0.47], [0.19, 0.19, 0.525, 0.37, 0.47], [0.04, 0.09, 0.48, 0.42, 0.47]],
            aft: [[0.06, 0.1, 0.485, 0.4, 0.47], [-0.11, 0.02, 0.466, 0.44, 0.46]],
            frames: [1.7],
            posts: [[0.12, 0.35, 2.09], [0.27, 0.66, 1.73]],
            pilot: { z: 1.05, len: 1.2, h: 0.36, y: 0.45, w: 0.32 },
            screenP: 2.6,
          }),
          ...guns,
          ...podAt(1),
          ...podAt(-1),
          ...planWing(WL, { xh: 0.72, span: [4.1, 6.4] }),
          ...rowFlap(WR, 0.5, 1.72, 0.77),
          ...rowFlap(WR, 2.68, 4.1, 0.77),
          // Radyatör ağızları: iç kanadın hücum kenarında, gövde ile nasel arasında; üç ayraçla dört bölme
          ...[1, -1].map((s) => tag(new THREE.BoxGeometry(1.12, 0.12, 0.03).translate(s * 1.12, -0.255, 1.918), 'dark')),
          ...both((s) => [0.84, 1.12, 1.4].map((x) => new THREE.BoxGeometry(0.025, 0.125, 0.05).translate(s * x, -0.255, 1.925))),
          ...planWing(TR.filter((_, i) => i !== 3 && i !== 5), { xh: 0.6, span: [0.25, 2.75], name: 'elevator' }),
          ...hingedFin(H, FIN, RUD, -6.05, 0.15, 0.05),
          ...retractTailWheel(-6.42, -0.3, 0.14, 0.09, -0.05, -6.2),
        ],
        props: [{ z: 3.22, x: NX, y: NY, r: 1.73, blades: 4 }, { z: 3.22, x: -NX, y: NY, r: 1.73, blades: 4 }],
        markZ: -3.4,
        markR: 0.4,
        finMarkY: 0.95,
        soot: [[NX + 0.47, -0.4, 2.85, 1.8], [NX - 0.47, -0.4, 2.85, 1.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.83, -0.03, 0.6], kind: 'red' },
          { p: [-6.83, -0.03, 0.6], kind: 'green' },
          { p: [0, 0.05, -7.57], kind: 'white' },
          { p: [3.53, -0.21, 1.47], kind: 'landing' },
        ],
      };
    }
    case 'halifax': {
      // Halifax B Mk III, Emoscopes'un üç görünüş çiziminden (Commons, CC BY-SA 2.5; 262 piksel/m: yan görünüş Mk II Series IA'nın
      // pleksiglas burnu ve dikdörtgen dikey kuyrukları, üst görünüş eski burunlu Mk II; açıklık çizimde %3,5 kısa, Mk III'ün uzatılmış
      // kanat uçlarıyla 31,6 m'ye tamamlandı) ve fotoğraflardan. Düz yanlı derin gövde; kalıplanmış pleksiglas burun (ucunda Vickers K,
      // yanlarında oval pencere), basamaklı kokpit ve arkasında gözcü kubbesi, sırtta D/F halkasının damla kaportası; kanadın arkasında
      // alçak Boulton Paul A, kuyrukta Boulton Paul E tareti (dörder tüfek), karnın arkasında H2S kubbesi. Hercules XVI motorları uzun
      // kaportalarda: önde egzoz toplama halkası, tepede karbüratör ağzı, dış yanda alev söndürücülü egzoz borusu; iç naseller (ana
      // teker yuvası) firar kenarının ardına uzar. Orta kanat düz, dış kanatlar ~5,6° dihedralli. Dikdörtgen "D" dikey kuyruklar yatay
      // kuyruğun uçlarında, altına da iner. Ana takım çatallı, geriye nasele toplanır; kuyruk tekeri sabit.
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const H = new JetHull([[7.6,0.5,0.97,-1.02,-0.02],[7.1,0.545,1.046,-1.099,0],[6.33,0.6,1.16,-1.126,0.05],[5.38,0.66,1.298,-1.126,0.1],[4.4,0.72,1.34,-1.126,0.15],[3.95,0.76,1.763,-1.126,0.25],[2.4,0.765,1.763,-1.126,0.3],[-2.26,0.762,1.763,-1.126,0.3],[-4,0.742,1.763,-0.935,0.42],[-5.9,0.695,1.763,-0.698,0.53],[-7.8,0.645,1.763,-0.462,0.65],[-9.7,0.595,1.763,-0.221,0.77],[-11,0.556,1.763,-0.057,0.85],[-11.96,0.53,1.763,0.076,0.92],[-12.4,0.44,1.69,0.22,1],[-12.75,0.22,1.4,0.48,1]] as JetSec[], 3.0, 1, 2.5);
      // Pleksiglas burun: yandan çizimden, enine fotoğraftan (tabanında gövde kadar geniş, ucu küt)
      const NOSE: JetSec[] = [[8.66,0.03,0.03,-0.07,-0.02],[8.6,0.2,0.21,-0.34,-0.05],[8.49,0.3,0.42,-0.53,-0.05],[8.32,0.38,0.6,-0.66,-0.04],[8.09,0.44,0.77,-0.79,-0.03],[7.86,0.48,0.88,-0.92,-0.03],[7.6,0.5,0.97,-1.02,-0.02]];
      // Kanat: orta bölüm düz (iç naselin dışına dek), dış kanat 5,6° dihedralli; Mk III'ün uzatılmış yuvarlak ucu
      const WR = [[0.6,0,1.714,4.92,0.83],[4.39,0,1.714,4.92,0.8],[6,0.157,1.507,4.515,0.72],[14,0.941,0.474,2.499,0.32],[15.25,1.064,0.312,2.184,0.27],[15.45,1.083,0.22,2.03,0.24],[15.6,1.098,0.1,1.68,0.2],[15.72,1.11,-0.1,1.13,0.14],[15.79,1.117,-0.4,0.44,0.06]] as WingRow[];
      // Yatay kuyruk düz, uçları dikey kuyruklara dayanır; firar kenarı düz
      const TR = [[0.3,1.45,-9.34,2.42,0.34],[4.3,1.45,-9.7,2.06,0.26],[4.46,1.45,-9.72,2.04,0.25]] as WingRow[];
      // Dikdörtgen dikey kuyruk ("D" tipi): hücum kenarı dik, arka köşeler geniş yuvarlak; yatay kuyruğun altına da iner
      const FIN: [number, number][] = [[-0.153,-10.5],[-0.1,-9.75],[0.15,-9.6],[3.1,-9.6],[3.36,-9.7],[3.408,-10.5]];
      const RUD: [number, number][] = [[-0.13,-10.6],[-0.06,-11.18],[0.3,-11.6],[0.85,-11.7],[2.55,-11.7],[3.1,-11.6],[3.37,-11.18],[3.405,-10.6]];
      // Hercules kaportası (yerel: z kaporta dudağından, y motor ekseninden) ve arkasındaki nasel: içte teker yuvası firar kenarının
      // ardına uzar, dışta firar kenarında biter
      const COWL: JetSec[] = [[0,0.62,0.62,-0.62,0],[-0.05,0.69,0.69,-0.69,0],[-0.15,0.7,0.7,-0.7,0],[-1.25,0.7,0.7,-0.7,0],[-1.45,0.715,0.715,-0.72,0]];
      const IN_TAIL: JetSec[] = [[-1.65,0.7,0.62,-0.78,-0.04],[-2.6,0.66,0.46,-0.86,-0.1],[-3.8,0.6,0.36,-0.88,-0.13],[-5.4,0.48,0.26,-0.82,-0.15],[-6.6,0.3,0.16,-0.64,-0.16],[-7.4,0.06,0.06,-0.32,-0.12]];
      const OUT_TAIL: JetSec[] = [[-1.65,0.7,0.62,-0.74,-0.04],[-2.6,0.64,0.46,-0.72,-0.08],[-3.6,0.54,0.34,-0.62,-0.1],[-4.6,0.36,0.22,-0.44,-0.1],[-5.6,0.06,0.08,-0.18,-0.05]];
      // Kaportanın tepesinde karbüratör hava ağzı, ağzı dudağın hemen arkasında
      const SCOOP: JetSec[] = [[-0.06,0.1,0.86,0.66,0.78],[-0.12,0.16,0.9,0.64,0.78],[-0.5,0.19,0.905,0.64,0.78],[-0.9,0.18,0.885,0.64,0.76],[-1.3,0.12,0.81,0.64,0.72],[-1.62,0.04,0.71,0.63,0.68]];
      const shift = (rows: JetSec[], y: number, z: number): JetSec[] => rows.map(([a, w, t, b, wy]) => [a + z, w, t + y, b + y, wy + y]);
      const IN: [number, number, number] = [3.73, -0.12, 3.4];
      const OUT: [number, number, number] = [7.74, 0.26, 2.8];
      const engine = ([NX, NY, ZC]: [number, number, number], tail: JetSec[]): Geo[] => {
        const pod = new JetHull(shift([...COWL, ...tail], NY, ZC), 2.3, 1);
        const scoop = new JetHull(shift(SCOOP, NY, ZC), 2.4, 1);
        const ZP = ZC + 0.3;
        return [1, -1].flatMap((s) => [
          pod.geo(12, [false, true]).translate(s * NX, 0, 0),
          // Kaporta ağzı: dudakta egzoz toplama halkası, içte koyu boru, dipte motor yüzü, redüktör ve iki sıra yedişer silindir
          tag(new THREE.TorusGeometry(0.645, 0.05, 5, sg(9)).translate(s * NX, NY, ZC - 0.02), 'dark'),
          tag(new JetHull(shift([[-0.01,0.6,0.6,-0.6,0],[-0.17,0.59,0.59,-0.59,0]], NY, ZC), 2.3, false).geo(12).translate(s * NX, 0, 0), 'dark'),
          tag(pod.disc(ZC - 0.12, 1, 12).translate(s * NX, 0, -0.06), 'dark'),
          tag(new THREE.CylinderGeometry(0.3, 0.34, 0.3, sg(12)).rotateX(Math.PI / 2).translate(s * NX, NY, ZC), 'dark'),
          ...(DETAIL ? Array.from({ length: 14 }, (_, i) => {
            const a = (i / 14) * Math.PI * 2;
            return tag(new THREE.BoxGeometry(0.12, 0.13, 0.13).rotateZ(a).translate(s * NX + Math.cos(a) * 0.47, NY + Math.sin(a) * 0.47, ZC - (i % 2 ? 0.2 : 0.12)), 'dark');
          }) : []),
          // Pervane göbeği: küçük kubbe (de Havilland)
          tag(body([[ZP + 0.36, 0], [ZP + 0.34, 0.06], [ZP + 0.29, 0.12], [ZP + 0.21, 0.17], [ZP + 0.1, 0.2], [ZP - 0.04, 0.21]], 6, { x: s * NX, y: NY }), 'dark'),
          // Kaportanın arkasında soğutma kapakları
          tag(new JetHull(shift([[-1.47,0.724,0.724,-0.73,0],[-1.53,0.722,0.722,-0.728,0]], NY, ZC), 2.3, false).geo(12).translate(s * NX, 0, 0), 'dark'),
          scoop.geo(8, [false, true]).translate(s * NX, 0, 0),
          radFace(scoop.disc(ZC - 0.06, 1, 8).translate(s * NX, 0, 0.004), 0.06, 0.05),
          // Dış yanda alev söndürücülü egzoz borusu: soğutma kapaklarının altından kanadın altına
          tag(rod(v(s * (NX + 0.5), NY - 0.5, ZC - 1.4), v(s * (NX + 0.58), NY - 0.62, ZC - 3.1), 0.085, 8), 'dark'),
          ...(DETAIL ? [1.9, 2.25, 2.6, 2.95].map((d) => tag(new THREE.TorusGeometry(0.088, 0.012, 4, 10).translate(s * (NX + 0.5 + 0.08 * ((d - 1.4) / 1.7)), NY - 0.5 - 0.12 * ((d - 1.4) / 1.7), ZC - d), 'dark')) : []),
        ]);
      };
      // H2S kubbesi: karnın arkasında, damla biçimli (gövdenin altı gibi boyalı)
      const RADOME = new JetHull([[-3.68,0.06,-0.98,-1.04,-1],[-3.85,0.36,-0.92,-1.2,-1.06],[-4.15,0.5,-0.86,-1.42,-1.12],[-4.6,0.55,-0.8,-1.53,-1.15],[-5.15,0.53,-0.72,-1.44,-1.1],[-5.6,0.43,-0.65,-1.24,-1],[-6,0.26,-0.6,-0.98,-0.85],[-6.3,0.05,-0.58,-0.72,-0.68]] as JetSec[], 2.4, 1);
      const solids: Geo[] = [
        H.geo(14, [true, true]),
        // Kokpit: basamaklı, çerçeveli; tavanı gövdenin sırtıyla aynı yükseklikte
        tag(H.patch(1, 5.4, 4.15, Math.PI / 2 - 0.8, Math.PI / 2 + 0.8, 0.006), 'dark'),
        ...jetCanopy({
          screen: [[5.4,0.5,1.28,0.95,1.05],[4.8,0.64,1.71,0.95,1.2]],
          glass: [[4.8,0.64,1.71,0.95,1.2],[4.55,0.66,1.74,0.95,1.22],[4.25,0.67,1.75,0.95,1.24]],
          aft: [[4.28,0.665,1.75,0.95,1.24],[3.95,0.7,1.772,0.95,1.3]],
          frames: [4.8, 4.55, 4.28],
          posts: [[0.48, 1.3, 5.38], [0.62, 1.69, 4.8]],
          pilot: { z: 4.55, len: 1.2, h: 0.4, y: 1.0, w: 0.34 },
          p: 3.0,
          rails: DETAIL ? [0.9] : [],
        }),
        // Burun: kalıplanmış pleksiglas; yanda yatay çerçeve, tepede orta şerit, tabanda halka; altta iki yanda oval pencere
        ...noseGlass(NOSE, [], []),
        ...glazedNose(NOSE, {
          rings: [7.62], ribs: [0, Math.PI / 2], ribZ: [8.56, 7.62], r: 0.024, w: 0.03, p: 2.2,
          zLines: [[[8.24, -0.58], [8.2, -0.44], [8.1, -0.34], [7.96, -0.3], [7.82, -0.34], [7.72, -0.44], [7.68, -0.58], [7.72, -0.72], [7.82, -0.82], [7.96, -0.86], [8.1, -0.82], [8.2, -0.72], [8.24, -0.58]]],
        }),
        tag(H.disc(7.6, 1, 14), 'dark'),
        // Burun ucunda Vickers K: küre yuvası ve namlu
        tag(new THREE.SphereGeometry(0.075, 10, 6).translate(0, -0.03, 8.6), 'dark'),
        tag(rod(v(0, -0.03, 8.4), v(0, -0.07, 8.88), 0.014, 5), 'dark'),
        // Burnun yanlarında seyrüseferci pencereleri, kokpitin arkasında gözcü kubbesi
        ...[1, -1].flatMap((s) => [
          tag(H.patch(s, 7.3, 7.12, 0.1, 0.32, 0.006), 'dark'),
          tag(H.patch(s, 6.0, 5.55, -0.12, 0.2, 0.006), 'dark'),
          tag(H.patch(s, 5.4, 5.0, -0.12, 0.2, 0.006), 'dark'),
          ...[-6.6, -7.53, -8.48].map((z) => tag(H.patch(s, z + 0.1, z - 0.1, 0.17, 0.31, 0.006), 'dark')),
        ]),
        tag(new THREE.SphereGeometry(0.24, sg(6), 5, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.8, 1).translate(0, 1.74, 3.29), 'glass'),
        // D/F halkası damla kaportada, iki kısa ayak üstünde
        body([[1.58,0],[1.54,0.06],[1.46,0.11],[1.36,0.135],[1.1,0.14],[0.92,0.11],[0.8,0.05],[0.74,0]], 5, { y: 2.06 }),
        mastRod(1.76, 1.36, 1.97, 1.36, 0.022),
        mastRod(1.76, 0.98, 1.97, 0.98, 0.022),
        // Anten direği kanadın üstünde; telleri iki dikey kuyruğun tepesine
        mastRod(1.76, -0.72, 2.42, -0.86, 0.02),
        ...[1, -1].map((s) => tag(rod(v(0, 2.41, -0.86), v(s * 4.36, 3.38, -9.75), 0.005, 3), 'dark')),
        // Sırtta alçak Boulton Paul A (dört tüfek), kuyrukta Boulton Paul E (dört tüfek, iki yanda üst üste)
        tag(new THREE.RingGeometry(0.6, 0.74, sg(10)).rotateX(-Math.PI / 2).translate(0, 1.769, -3.37), 'dark'),
        ...turretDome(1.76, -3.37, 0.62, 0.8, [0, 2.02, -4.32], 0.08),
        ...[1, -1].map((s) => tag(rod(v(s * 0.2, 1.98, -3.6), v(s * 0.2, 2.02, -4.32), 0.016, 5), 'dark')),
        ...turretDome(1.3, -12.62, 0.53, 1.1, [0, 1.44, -13.55], 0.15, 1.06),
        ...[1, -1].map((s) => tag(rod(v(s * 0.15, 1.2, -12.7), v(s * 0.15, 1.18, -13.55), 0.016, 5), 'dark')),
        RADOME.geo(10, [true, true]),
        ...engine(IN, IN_TAIL),
        ...engine(OUT, OUT_TAIL),
        ...planWing(WR, { xh: 0.74, span: [8.45, 14.7] }),
        ...rowFlap(WR, 0.85, 2.95, 0.74),
        ...rowFlap(WR, 4.5, 6.95, 0.74, 'flapD'),
        ...planWing(TR, { xh: 0.55, span: [0.4, 4.35], name: 'elevator' }),
        ...hingedFin(H, FIN, RUD, -10.55, 0.2, 0.14, 4.36, 'rudder'),
        ...hingedFin(H, FIN, RUD, -10.55, 0.2, 0.14, -4.36, 'rudderR'),
        ...fixedTailWheel(-11.446, -0.534, 0.38, 0.17, 0.05, -11.16),
      ];
      // Burunda bombacı, sırt ve kuyruk taretlerinde nişancılar (pilot jetCanopy'nin kaydında)
      canopySink.push(
        { z: 8.0, len: 0.8, h: 0.34, y: -0.35, w: 0.4, bubble: true, crew: true },
        { z: -3.37, len: 0.7, h: 0.36, y: 1.45, w: 0.42, bubble: true, crew: true },
        { z: -12.55, len: 0.7, h: 0.34, y: 1.0, w: 0.4, bubble: true, crew: true },
      );
      return {
        solids,
        props: [{ z: IN[2] + 0.3, x: IN[0], y: IN[1], r: 1.98, blades: 3 }, { z: IN[2] + 0.3, x: -IN[0], y: IN[1], r: 1.98, blades: 3 }, { z: OUT[2] + 0.3, x: OUT[0], y: OUT[1], r: 1.98, blades: 3 }, { z: OUT[2] + 0.3, x: -OUT[0], y: OUT[1], r: 1.98, blades: 3 }],
        markZ: -5.8,
        markR: 0.62,
        soot: [[IN[0] + 0.58, IN[1] - 0.62, IN[2] - 3.1, 1.8], [OUT[0] + 0.58, OUT[1] - 0.62, OUT[2] - 3.1, 1.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [15.79, 1.117, -0.42], kind: 'red' },
          { p: [-15.79, 1.117, -0.42], kind: 'green' },
          { p: [0, 0.56, -13.05], kind: 'white' },
          { p: [10.0, 0.4, 0.98], kind: 'landing' },
        ],
      };
    }
    case 'he162': {
      // He 162 A-2, ölçüler üç görünüş çiziminden. Küçük gövde, sivri burun ve burun borusu, altında iki top ağzı, tek
      // parça damla kanopi. Sırtta BMW 003: geniş dudaklı giriş kanopinin hemen üstünde, alt çizgisi düz, üstü arkaya
      // incelir. Hücum kenarı düz kanat, firar kenarı kökte kırılır, uçları aşağı kıvrık. Yukarı açılı yatay kuyruk ve
      // uçlarında ona dik, içe yatık ikiz dikey kuyruk.
      const H = new JetHull([
        [4.2, 0.01, 0.0, -0.03, -0.01], [4.06, 0.14, 0.16, -0.19, -0.01], [3.74, 0.26, 0.29, -0.3, -0.01], [3.24, 0.41, 0.38, -0.37, 0], [1.88, 0.53, 0.45, -0.45, -0.03], [1.1, 0.53, 0.56, -0.44, -0.03],
        [0.74, 0.53, 0.66, -0.43, -0.03], [-1.1, 0.41, 0.73, -0.26, 0.04], [-2.05, 0.3, 0.73, -0.1, 0.12], [-2.4, 0.28, 0.52, -0.07, 0.13], [-3.85, 0.21, 0.36, 0.06, 0.2], [-4.5, 0.08, 0.33, 0.16, 0.24], [-4.87, 0.005, 0.25, 0.22, 0.235],
      ], 2.1);
      const W: WingOpts = { x0: 1.01, z: 0.68, root: 1.84, y: 0.47, tipX: 3.3, tip: 0.87, sweep: 0, dihedral: 5.5, t: 0.26 };
      const T: WingOpts = { x0: 0.12, z: -3.91, root: 0.84, y: 0.33, tipX: 1.66, tip: 0.84, sweep: 0, dihedral: 12.5, t: 0.09 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const up = new THREE.Vector3(0, 1, 0);
      const pod = new JetHull([
        [1.05, 0.2, 1.28, 0.88, 1.08], [1.3, 0.22, 1.3, 0.86, 1.08], [1.38, 0.27, 1.35, 0.81, 1.08], [1.34, 0.32, 1.41, 0.75, 1.08], [1.2, 0.36, 1.47, 0.69, 1.08], [0.59, 0.38, 1.54, 0.62, 1.08],
        [-0.62, 0.37, 1.45, 0.62, 1.06], [-1.26, 0.31, 1.31, 0.64, 1.0], [-1.84, 0.2, 1.14, 0.72, 0.96], [-2.05, 0.135, 1.09, 0.85, 0.97], [-2.09, 0.13, 1.09, 0.85, 0.97],
      ], 2.1);
      const duct = new JetHull([[0.6, 0.17, 1.25, 0.91, 1.08], [1.06, 0.19, 1.27, 0.89, 1.08]], 2.05, false);
      const pipe = new JetHull([[-2.08, 0.11, 1.07, 0.87, 0.97], [-1.6, 0.095, 1.06, 0.88, 0.97]], 2.05, false);
      const FIN: [number, number, number][] = [[0.06, -4.05, 0.5], [0.2, -3.89, 0.82], [0.7, -3.87, 0.87], [1.2, -3.89, 0.85], [1.33, -3.97, 0.78], [1.43, -4.12, 0.58], [1.46, -4.3, 0.3]];
      return {
        solids: [
          H.geo(12),
          tag(rod(new THREE.Vector3(0, -0.02, 4.15), new THREE.Vector3(0, -0.02, 5.05), 0.012, 4), 'dark'),
          ...[1, -1].map((sd) => portAt(sd * H.sideX(2.88, -0.29), -0.29, 2.88, 0.035, 0.3)),
          tag(H.patch(1, 2.7, 1.9, Math.PI / 2 - 0.45, Math.PI / 2 + 0.45, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[3.24, 0.12, 0.4, 0.1, 0.36], [2.72, 0.33, 0.76, 0.1, 0.44]],
            glass: [[2.72, 0.33, 0.76, 0.1, 0.44], [2.31, 0.37, 0.83, 0.1, 0.46], [1.95, 0.37, 0.82, 0.1, 0.46], [1.76, 0.35, 0.77, 0.1, 0.46]],
            aft: [[1.78, 0.36, 0.78, 0.1, 0.46], [1.65, 0.3, 0.68, 0.1, 0.44], [1.4, 0.12, 0.6, 0.1, 0.44], [1.2, 0.02, 0.55, 0.1, 0.42]],
            frames: [2.72, 1.77],
            posts: [[0.08, 0.41, 3.22], [0.22, 0.72, 2.74]],
            pilot: { z: 2.2, len: 1.4, h: 0.33, y: 0.56, w: 0.33 },
          }),
          // Sırttaki motor: giriş dudağı, koyu kanal, egzoz
          pod.geo(12),
          tag(duct.geo(11), 'dark'),
          tag(duct.disc(0.6, 1, 11), 'dark'),
          new THREE.BoxGeometry(0.34, 0.02, 0.3).translate(0, 1.08, 0.95),
          tag(pipe.geo(11), 'dark'),
          tag(pipe.disc(-1.6, -1, 11), 'dark'),
          tag(new THREE.ConeGeometry(0.06, 0.2, sg(8)).rotateX(-Math.PI / 2).translate(0, 0.97, -1.72), 'dark'),
          // Kök parça (firar kenarı kırılır), dışında flap ve kanatçık; uçta aşağı kıvrık kanatçık
          ...[1, -1].flatMap((sd) => [
            airfoilPart([
              { le: new THREE.Vector3(sd * 0.3, 0.42, W.z), c: 2.4, t: 0.32 },
              { le: new THREE.Vector3(sd * W.x0, W.y, W.z), c: W.root, t: W.t },
            ], up, 0, 1),
            airfoilPart([
              { le: new THREE.Vector3(sd * W.tipX, tipY, W.z), c: W.tip, t: W.t * 0.45 },
              { le: new THREE.Vector3(sd * (W.tipX + 0.16), tipY - 0.11, W.z - 0.04), c: W.tip * 0.82, t: W.t * 0.34 },
              { le: new THREE.Vector3(sd * (W.tipX + 0.3), tipY - 0.25, W.z - 0.14), c: W.tip * 0.5, t: W.t * 0.16 },
            ], new THREE.Vector3(sd * 0.6, 0.8, 0), 0, 1),
          ]),
          ...controlWing(W, 0.78, [[0, 0.5, 'flap'], [0.5, 0.51, null], [0.51, 0.97, 'aileron'], [0.97, 1, null]]),
          ...controlWing(T, 0.6, [[0, 1, 'elevator']]),
          ...jetFin(FIN, 0.1, 0.57, 1, 4, 1.66, 'rudder', -0.27, 0.67),
          ...jetFin(FIN, 0.1, 0.57, 1, 4, -1.66, 'rudderR', 0.27, 0.67),
        ],
        props: [],
        markZ: -2.6,
        lights: [
          { p: [W.tipX + 0.31, tipY - 0.25, W.z - 0.3], kind: 'red' },
          { p: [-W.tipX - 0.31, tipY - 0.25, W.z - 0.3], kind: 'green' },
          { p: [1.5, 1.0, -4.75], kind: 'white' },
          { p: [-1.5, 1.0, -4.75], kind: 'white' },
          { p: [0, -0.46, 3.0], kind: 'landing' },
        ],
      };
    }
    case 'p80': {
      // F-80C, ölçüler üç görünüş çiziminden. Sivri, kapalı burun (altı makineli tüfek), kanat köküne inen eğik yan hava
      // girişleri, kuyruğa doğru alçalan gövde ve uzun sırt yüzgeci, yuvarlak uçlu dikey ve yatay kuyruk. Kanat kökünde
      // hücum kenarı öne genişler. Uçlarda altta sabit tanklar (Kore'de hep tanklı uçtu). Hava frenleri ön karında.
      const H = new JetHull([
        [5.0, 0.01, 0.0, -0.04, -0.02], [4.91, 0.08, 0.09, -0.15, -0.03], [4.78, 0.16, 0.2, -0.25, -0.03], [4.23, 0.29, 0.45, -0.5, -0.02],
        [3.54, 0.48, 0.58, -0.575, -0.02], [2.48, 0.59, 0.67, -0.64, -0.02], [1.33, 0.7, 0.69, -0.66, -0.02], [-0.35, 0.71, 0.69, -0.67, -0.02],
        [-1.61, 0.725, 0.655, -0.63, -0.02], [-2.48, 0.61, 0.575, -0.585, -0.02], [-3.63, 0.48, 0.32, -0.495, -0.08], [-4.42, 0.35, 0.26, -0.41, -0.07],
        [-5.13, 0.27, 0.23, -0.29, -0.03], [-5.38, 0.215, 0.215, -0.235, -0.01], [-5.42, 0.205, 0.205, -0.225, -0.01],
      ], 2.1);
      const W: WingOpts = { x0: 1.7, z: 0.96, root: 2.33, y: -0.27, tipX: 5.73, tip: 1.08, sweep: 0.61, dihedral: 3, t: 0.3 };
      const T: WingOpts = { x0: 0.1, z: -3.77, root: 1.38, y: 0.31, tipX: 2.19, tip: 0.42, sweep: 0.66, dihedral: 0, t: 0.12 };
      const up = new THREE.Vector3(0, 1, 0);
      const tank = (sd: number) => body([[1.19, 0.001], [1.06, 0.16], [0.71, 0.29], [0, 0.365], [-0.71, 0.3], [-1.42, 0.12], [-1.93, 0.01]], 9, { x: sd * 6.05, y: -0.4, smooth: true });
      const pipe = new JetHull([[-5.41, 0.188, 0.188, -0.208, -0.01], [-4.9, 0.165, 0.165, -0.185, -0.01]], 2.05, false);
      const mid = -Math.PI / 2;
      return {
        solids: [
          H.geo(12),
          tag(pipe.geo(12), 'dark'),
          tag(pipe.disc(-4.9, -1, 12), 'dark'),
          tag(new THREE.ConeGeometry(0.09, 0.26, sg(10)).rotateX(-Math.PI / 2).translate(0, -0.01, -5.05), 'dark'),
          ...sideIntake(0.6, [
            [1.4, 0.25, -0.05, -0.56, -0.31], [1.85, 0.27, -0.03, -0.59, -0.31], [1.96, 0.29, -0.01, -0.61, -0.31], [2.02, 0.325, 0.02, -0.635, -0.31], [1.99, 0.355, 0.05, -0.655, -0.31],
            [1.8, 0.375, 0.07, -0.67, -0.31], [1.25, 0.375, 0.06, -0.66, -0.31], [0.5, 0.33, 0.0, -0.62, -0.31], [-0.2, 0.2, -0.12, -0.5, -0.31], [-0.7, 0.03, -0.27, -0.35, -0.31],
          ], [[0.85, 0.22, -0.09, -0.52, -0.31], [1.42, 0.245, -0.055, -0.555, -0.31]], 0.55, 0.2),
          ...[1, -1].flatMap((sd) => [[-0.28, 4.5], [-0.12, 4.32], [0.05, 4.2]].map(([y, z]) => portAt(sd * H.sideX(z, y), y, z, 0.026, 0.11))),
          tag(H.patch(1, 1.95, 1.0, Math.PI / 2 - 0.38, Math.PI / 2 + 0.38, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[2.48, 0.2, 0.69, 0.35, 0.66], [2.02, 0.31, 0.965, 0.35, 0.72]],
            glass: [[2.02, 0.31, 0.965, 0.35, 0.72], [1.73, 0.35, 1.01, 0.35, 0.72], [1.3, 0.35, 0.95, 0.35, 0.72], [0.9, 0.26, 0.84, 0.35, 0.72], [0.66, 0.15, 0.755, 0.35, 0.7]],
            aft: [[0.7, 0.165, 0.77, 0.35, 0.7], [0.55, 0.09, 0.72, 0.35, 0.68], [0.38, 0.02, 0.69, 0.4, 0.66]],
            frames: [2.02, 0.68],
            posts: [[0.13, 0.7, 2.46], [0.2, 0.94, 2.04]],
            pilot: { z: 1.65, len: 1.4, h: 0.34, y: 0.68, w: 0.35 },
          }),
          // Kanat: kökten (gövde içinden) flap, kanatçık; uç yuvarlak. Kökte hücum kenarının öne genişlemesi ayrı parça
          ...controlWing(W, 0.75, [[-0.3, 0.417, 'flap'], [0.417, 0.43, null], [0.43, 0.97, 'aileron'], [0.97, 1, null]], 7),
          ...[1, -1].map((sd) => airfoilPart([
            { le: new THREE.Vector3(sd * 0.6, -0.33, 1.4), c: 0.75, t: 0.26 },
            { le: new THREE.Vector3(sd * 1.72, -0.27, 0.97), c: 0.12, t: 0.15 },
          ], up, 0, 1)),
          ...joint('ucTank', [0, 0, 0], [tank(1), tank(-1)], true),
          ...controlWing(T, 0.64, [[0, 0.96, 'elevator'], [0.96, 1, null]], 8),
          ...jetFin([[0.25, -1.77, 3.57], [0.66, -2.26, 3.0], [0.72, -3.27, 1.96], [0.92, -3.76, 1.42], [1.27, -4.04, 1.07], [1.8, -4.29, 0.73], [2.04, -4.4, 0.6], [2.2, -4.53, 0.42], [2.31, -4.65, 0.2]], 0.16, 0.79, 2, 6),
          body([[-3.75, 0.01], [-4.0, 0.08], [-4.8, 0.09], [-5.2, 0.015]], 8, { y: 0.31, sy: 0.7, smooth: true }),
          // Hava frenleri: ön karında yan yana iki kapak, ön kenarından menteşeli, firar kenarı iner
          ...[1, -1].flatMap((sd) => {
            const [a0, a1, zf, zb] = [mid + 0.08, mid + 0.8, 2.1, 0.95];
            return [
              tag(H.patch(sd, zf - 0.03, zb + 0.03, a0 + 0.02, a1 - 0.02, 0.004), 'dark'),
              ...joint(sd > 0 ? 'airbrakeL' : 'airbrakeR', H.pt(zf, (a0 + a1) / 2, 0.02, sd), [H.patch(sd, zf, zb, a0, a1, 0.012, -0.012)], false, [sd, 0, 0]),
            ];
          }),
        ],
        props: [],
        markZ: -3.3,
        lights: [
          { p: [6.2, -0.03, -0.28], kind: 'red' },
          { p: [-6.2, -0.03, -0.28], kind: 'green' },
          { p: [0, 1.6, -5.07], kind: 'white' },
          { p: [0, -0.85, 3.4], kind: 'landing' },
        ],
      };
    }
    case 'vampire': {
      // Vampire FB.5, ölçüler üç görünüş çiziminden. Kısa, yumurta gövde kapsülü: kanopinin arkasında kambur, sonda kısa
      // egzoz. Kanat kökünde hücum kenarındaki hava girişleri, burnun altında dört 20 mm ağzı. Kanadın içinden çıkan
      // iki ince kuyruk kirişi yukarı eğimli; uçlarında yuvarlak ikiz dikey kuyruk, aralarında tek parça yatay kuyruk.
      const H = new JetHull([
        [3.7, 0.01, 0.0, -0.04, -0.02], [3.56, 0.22, 0.2, -0.24, -0.03], [3.08, 0.46, 0.48, -0.48, -0.05], [2.68, 0.58, 0.56, -0.54, -0.06], [1.8, 0.62, 0.64, -0.6, -0.06],
        [0.52, 0.53, 0.8, -0.56, -0.02], [-0.6, 0.53, 0.72, -0.46, 0], [-1.64, 0.5, 0.48, -0.32, -0.03], [-2.24, 0.27, 0.08, -0.25, -0.09], [-2.35, 0.26, 0.07, -0.25, -0.09],
      ], 2.1);
      const W: WingOpts = { x0: 1.42, z: 1.32, root: 2.84, y: 0.1, tipX: 5.79, tip: 0.86, sweep: 0.88, dihedral: 3.9, t: 0.3 };
      const T: WingOpts = { x0: 0, z: -4.51, root: 1.16, y: 0.8, tipX: 1.5, tip: 1.16, sweep: 0, dihedral: 0, t: 0.12 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const up = new THREE.Vector3(0, 1, 0);
      const pipe = new JetHull([[-2.34, 0.24, 0.05, -0.23, -0.09], [-1.85, 0.21, 0.03, -0.2, -0.09]], 2.05, false);
      const boom = new JetHull([[0.44, 0.01, 0.2, 0.16, 0.18], [-0.2, 0.14, 0.42, 0.04, 0.22], [-0.6, 0.16, 0.44, 0.04, 0.24], [-1.64, 0.15, 0.48, 0.03, 0.26], [-4.92, 0.11, 0.68, 0.34, 0.51], [-5.16, 0.11, 0.68, 0.36, 0.52], [-5.67, 0.02, 0.6, 0.5, 0.55]], 2.05);
      const FIN: [number, number, number][] = [[0.32, -4.96, 0.6], [0.6, -4.12, 1.54], [0.84, -4.4, 1.26], [1.16, -4.67, 0.99], [1.4, -4.86, 0.78], [1.6, -5.12, 0.5], [1.68, -5.32, 0.22]];
      return {
        solids: [
          H.geo(13),
          tag(pipe.geo(12), 'dark'),
          tag(pipe.disc(-1.85, -1, 12), 'dark'),
          tag(new THREE.ConeGeometry(0.1, 0.26, sg(8)).rotateX(-Math.PI / 2).translate(0, -0.09, -2.0), 'dark'),
          ...[1, -1].flatMap((sd) => [[-0.34, 2.85], [-0.34, 3.2]].map(([y, z]) => portAt(sd * H.sideX(z, y), y, z, 0.03, 0.19))),
          tag(H.patch(1, 2.15, 1.25, Math.PI / 2 - 0.4, Math.PI / 2 + 0.4, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[2.8, 0.12, 0.5, 0.25, 0.46], [2.2, 0.31, 0.96, 0.25, 0.68]],
            glass: [[2.2, 0.31, 0.96, 0.25, 0.68], [1.96, 0.32, 1.06, 0.25, 0.7], [1.4, 0.32, 1.02, 0.25, 0.7], [1.08, 0.26, 0.9, 0.25, 0.7]],
            aft: [[1.1, 0.27, 0.91, 0.25, 0.7], [0.9, 0.2, 0.84, 0.3, 0.68], [0.65, 0.05, 0.775, 0.4, 0.66]],
            frames: [2.2, 1.1],
            posts: [[0.08, 0.5, 2.78], [0.24, 0.93, 2.22]],
            pilot: { z: 1.75, len: 1.5, h: 0.36, y: 0.72, w: 0.31 },
          }),
          // Kök parça (gövdeden kirişe) öne doğru genişler, hücum kenarında koyu hava girişi; dışında flap ve kanatçık
          ...[1, -1].flatMap((sd) => [
            airfoilPart([
              { le: new THREE.Vector3(sd * 0.35, 0.04, 1.8), c: 3.5, t: 0.42 },
              { le: new THREE.Vector3(sd * 0.72, 0.06, 1.75), c: 3.45, t: 0.4 },
              { le: new THREE.Vector3(sd * W.x0, W.y, W.z), c: W.root, t: W.t },
            ], up, 0, 1),
            tag(airfoilPart([
              { le: new THREE.Vector3(sd * 0.68, 0.055, 1.775), c: 0.3, t: 0.15 },
              { le: new THREE.Vector3(sd * 1.36, 0.095, 1.355), c: 0.2, t: 0.05 },
            ], up, 0, 1), 'dark'),
          ]),
          ...controlWing(W, 0.8, [[0, 0.41, 'flap'], [0.41, 0.42, null], [0.42, 0.96, 'aileron'], [0.96, 1, null]], 3),
          // Dalış frenleri: dış kanat üstünde, arka kenarından menteşeli, ön kenarı kalkar
          ...[1, -1].flatMap((sd) => [
            tag(new THREE.BoxGeometry(0.5, 0.008, 0.26).translate(sd * 2.72, 0.325, -0.86), 'dark'),
            ...joint(sd > 0 ? 'airbrakeL' : 'airbrakeR', [sd * 2.72, 0.335, -1.01], [new THREE.BoxGeometry(0.55, 0.014, 0.3).translate(sd * 2.72, 0.335, -0.86)], false, [sd, 0, 0]),
          ]),
          ...[1, -1].map((sd) => boom.geo(9).translate(sd * 1.5, 0, 0)),
          ...jetFin(FIN, 0.11, 0.62, 1, 4, 1.5, 'rudder'),
          ...jetFin(FIN, 0.11, 0.62, 1, 4, -1.5, 'rudderR'),
          ...controlWing(T, 0.61, [[0, 0.96, 'elevator'], [0.96, 1.03, null]]),
          ...mirror(1.5, (x) => body([[-4.32, 0.01], [-4.5, 0.07], [-5.1, 0.07], [-5.72, 0.01]], 7, { x, y: 0.8, sy: 0.7, smooth: true })),
        ],
        props: [],
        markZ: -3.4,
        markY: 0.41,
        lights: [
          { p: [W.tipX + 0.17, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.17, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [1.5, 1.1, -5.68], kind: 'white' },
          { p: [-1.5, 1.1, -5.68], kind: 'white' },
          { p: [0.95, -0.12, 1.1], kind: 'landing' },
        ],
      };
    }
    case 'ar234': {
      // Ar 234 B-2, üç görünüş çiziminden (190 piksel/m: açıklık 14,41 m, boy 12,9 m) ve fotoğraflardan. Burunda yalnız
      // çizilen camlar: önde, burnu dolanan yatay çerçeve bandının üstünde ve altında iki büyük kapak camı; yanlarda iki üst
      // ve bandı izleyen bir alt pencere; tavanda kapak camı (arkada büyük, önde periskopun iki yanında küçük) ve iki
      // yanında ince şerit; aralar boyalı çerçeve. Tavanda sancak yanında periskop. Omuz kanat dihedralsiz, hücum kenarı
      // naselin dışında geriye kırılır; altında Jumo 004 naselleri: önde dar giriş, içinde Riedel marş motorunun göbeği,
      // arkada lülenin konisi. Dikey kuyruk yuvarlak tepeli, dümen gövdenin ucundan aşağı iner; yatay kuyruk dikey
      // kuyruğun dibinde, uçlara yakın kütle dengeleri. Arka gövdenin altında koruma kızağı.
      const PH = 2.2;
      const H = new JetHull([[5.4,0.012,-0.17,-0.2,-0.184],[5.37,0.13,-0.1,-0.41,-0.255],[5.29,0.25,0.032,-0.516,-0.242],[5.18,0.325,0.16,-0.595,-0.218],[5.03,0.385,0.279,-0.663,-0.192],[4.87,0.435,0.368,-0.7,-0.166],[4.6,0.505,0.463,-0.753,-0.145],[4.34,0.56,0.526,-0.758,-0.116],[4.08,0.6,0.574,-0.758,-0.092],[3.8,0.63,0.595,-0.758,-0.082],[3.29,0.67,0.611,-0.753,-0.071],[2.24,0.72,0.626,-0.737,-0.056],[1.71,0.74,0.637,-0.726,-0.045],[0.9,0.735,0.65,-0.69,-0.02],[-0.4,0.7,0.663,-0.632,0.016],[-1.73,0.64,0.69,-0.574,0.058],[-2.5,0.596,0.695,-0.526,0.085],[-3.04,0.56,0.705,-0.46,0.123],[-3.57,0.51,0.71,-0.389,0.16],[-4.09,0.45,0.716,-0.311,0.2],[-4.62,0.4,0.732,-0.221,0.255],[-5.15,0.335,0.737,-0.15,0.29],[-5.67,0.26,0.74,-0.07,0.335],[-6.2,0.19,0.742,0.03,0.386],[-6.76,0.11,0.742,0.147,0.445]] as JetSec[], PH);
      // Kanat: iç kanatta hücum kenarı düz, naselin dışında (4,1 m) daha çok geriye kırılır; uç yuvarlak
      const WR = [[0.74,0.46,1.089,2.514,0.31],[1.5,0.46,0.994,2.368,0.295],[2.53,0.46,0.865,2.17,0.275],[3.3,0.46,0.769,1.99,0.25],[4.11,0.46,0.668,1.8,0.225],[4.9,0.46,0.527,1.556,0.19],[5.69,0.46,0.387,1.313,0.16],[6.3,0.46,0.279,1.098,0.135],[6.74,0.46,0.2,0.942,0.115],[7.0,0.46,0.137,0.826,0.1],[7.13,0.46,-0.15,0.42,0.06],[7.21,0.46,-0.33,0.1,0.02]] as WingRow[];
      const TR = [[0.1,0.87,-5.55,1.18,0.13],[0.6,0.87,-5.66,1.04,0.12],[1.2,0.87,-5.78,0.89,0.105],[1.8,0.87,-5.9,0.73,0.09],[2.27,0.87,-6.0,0.59,0.08],[2.42,0.87,-6.07,0.47,0.065],[2.5,0.87,-6.17,0.27,0.045],[2.53,0.87,-6.27,0.06,0.015]] as WingRow[];
      // Jumo 004 naseli: dar giriş dudağı, kanadın altına dayanan sırt, arkada daralan lüle
      const NR = [[2.11,0.285,0.195,-0.375,-0.09],[2.07,0.33,0.24,-0.42,-0.09],[1.98,0.375,0.29,-0.465,-0.09],[1.85,0.405,0.33,-0.495,-0.09],[1.55,0.435,0.38,-0.525,-0.09],[1.1,0.45,0.43,-0.54,-0.09],[0.5,0.455,0.46,-0.548,-0.09],[-0.3,0.452,0.46,-0.545,-0.09],[-0.8,0.44,0.46,-0.535,-0.09],[-1.2,0.4,0.45,-0.49,-0.09],[-1.38,0.37,0.43,-0.47,-0.09],[-1.5,0.33,0.27,-0.43,-0.1],[-1.6,0.3,0.2,-0.39,-0.1],[-1.76,0.237,0.13,-0.32,-0.095]] as JetSec[];
      const NX = 1.99;
      const NY = -0.09;
      const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
      const both = (f: (s: number) => Geo[]): Geo[] => [1, -1].flatMap(f);
      const P2 = Math.PI / 2;
      const WL = DETAIL ? WR : WR.filter((_, i) => i !== 1 && i !== 3 && i !== 5 && i !== 7);
      // Gövde yüzeyinde verilen yüksekliğin ve yanal uzaklığın açısı (ring'in tersi)
      const angY = (z: number, yv: number) => {
        const [, , top, bot, wy] = H.at(z);
        const up = yv >= wy;
        const k = Math.min(0.999, Math.abs(yv - wy) / (up ? top - wy : wy - bot)) ** (PH / 2);
        return (up ? 1 : -1) * Math.asin(k);
      };
      const angX = (z: number, xv: number) => Math.acos(Math.min(1, xv / H.at(z)[1]) ** (PH / 2));
      // Kenarı z ile değişen yama (çerçeve bandını izleyen camlar): açı sınırları z'nin işlevi
      const vpatch = (s: number, z0: number, z1: number, f0: (z: number) => number, f1: (z: number) => number, off: number, nz: number, na: number): Geo => {
        const NZ = sg(nz);
        const NA = sg(na);
        const at = (i: number, j: number) => {
          const z = z0 + ((z1 - z0) * i) / NZ;
          const a0 = f0(z);
          return v(...H.pt(z, a0 + ((f1(z) - a0) * j) / NA, off, s));
        };
        const pos: number[] = [];
        for (let i = 0; i < NZ; i++) {
          for (let j = 0; j < NA; j++) {
            const [a, b, c, d] = [at(i, j), at(i + 1, j), at(i, j + 1), at(i + 1, j + 1)];
            const m = a.clone().add(d).multiplyScalar(0.5);
            const out = v(m.x, m.y - H.at(m.z)[4], 0);
            const n = b.clone().sub(a).cross(c.clone().sub(a));
            for (const p of n.dot(out) < 0 ? [a, c, b, b, c, d] : [a, b, c, c, b, d]) pos.push(p.x, p.y, p.z);
          }
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.computeVertexNormals();
        return g;
      };
      // Cam: içi koyu, üstünde cam; aralarında kalan gövde boyası çerçevedir
      const pane = (g: (off: number) => Geo): Geo[] => [tag(g(0.004), 'dark'), ...(DETAIL ? [tag(g(0.009), 'glass')] : [])];
      // Burnu dolanan çerçeve bandı: yan pencerelerin altından burun ucuna iner (8,5 cm)
      const bandTop = (z: number) => 0.016 - 0.1205 * (z - 3.71);
      const bandBot = (z: number) => bandTop(z) - 0.085;
      const TIP = 5.385;
      const glazing = both((s) => [
        // Kapak: bandın üstü ve altı
        ...pane((o) => vpatch(s, 4.66, TIP, (z) => angY(z, bandTop(z)), () => P2, o, 4, 4)),
        ...pane((o) => vpatch(s, 4.77, TIP, () => -P2, (z) => angY(z, bandBot(z)), o, 4, 4)),
        // Yan pencereler: iki üst, altta bandı izleyen bir
        ...pane((o) => H.patch(s, 4.06, 3.78, 0.19, 0.65, o)),
        ...pane((o) => H.patch(s, 4.57, 4.15, 0.13, 0.7, o)),
        ...pane((o) => vpatch(s, 4.69, 4.13, (z) => angY(z, -0.29), (z) => angY(z, bandBot(z)) - 0.04, o, 2, 1)),
        // Tavan: yanda ince şerit, ortada kapak camı (arkada büyük, önde periskopun iki yanında küçük)
        ...pane((o) => H.patch(s, 4.24, 3.44, 0.83, 0.98, o)),
        ...pane((o) => H.patch(s, 4.22, 3.47, angX(3.85, 0.31), P2, o)),
        ...pane((o) => H.patch(s, 4.55, 4.32, 0.8, P2 - 0.03, o)),
      ]);
      // Periskop (arkaya ateş eden topların nişangâhı): tavandan öne yatık çıkan boru, tepede kubbeli baş ve arkaya
      // bakan penceresi; gövde boyasında
      const scope: Geo[] = [
        new THREE.CylinderGeometry(0.045, 0.06, 0.3, sg(8)).rotateX(0.25).translate(-0.13, 0.62, 4.45),
        new THREE.CylinderGeometry(0.055, 0.055, 0.1, sg(8)).translate(-0.13, 0.8, 4.49),
        new THREE.SphereGeometry(0.055, sg(8), sg(3), 0, Math.PI * 2, 0, P2).translate(-0.13, 0.85, 4.49),
        tag(new THREE.CircleGeometry(0.032, sg(8)).rotateY(Math.PI).translate(-0.13, 0.8, 4.433), 'dark'),
      ];
      const pod = new JetHull(NR, 2.1);
      const podAt = (s: number): Geo[] => {
        const x = s * NX;
        return [
          pod.geo(14).translate(x, 0, 0),
          // Giriş: dudak, koyu kanal, dipte kompresör yüzü, ortada Riedel marş motorunun göbeği ve dört kolu
          new THREE.RingGeometry(0.245, 0.29, sg(14)).translate(x, NY, 2.11),
          tag(new JetHull([[2.11, 0.25, NY + 0.25, NY - 0.25, NY], [1.7, 0.24, NY + 0.24, NY - 0.24, NY]] as JetSec[], 2, false).geo(14).translate(x, 0, 0), 'dark'),
          tag(new THREE.CircleGeometry(0.24, sg(14)).translate(x, NY, 1.72), 'dark'),
          tag(body([[2.07, 0.001], [2.02, 0.06], [1.9, 0.1], [1.72, 0.11]], 8, { x, y: NY, smooth: true }), 'dark'),
          ...[0, 1, 2, 3].map((i) => {
            const an = Math.PI / 4 + (i * Math.PI) / 2;
            return tag(rod(v(x + Math.cos(an) * 0.09, NY + Math.sin(an) * 0.09, 1.85), v(x + Math.cos(an) * 0.245, NY + Math.sin(an) * 0.245, 1.85), 0.014, 4), 'dark');
          }),
          // Arka: lülenin içi ve ayarlı koni
          tag(pod.disc(-1.76, -1, 14).translate(x, 0, 0), 'dark'),
          tag(body([[-1.55, 0.001], [-1.62, 0.13], [-1.78, 0.14], [-1.87, 0.08], [-1.94, 0.001]], 8, { x, y: NY - 0.005, smooth: true }), 'dark'),
          // Kaportanın üstünde iki dolum kapağı
          ...[1, -1].map((k) => {
            const p = pod.pt(1.75, 1.25, 0.004, k);
            return tag(new THREE.CircleGeometry(0.035, sg(8)).rotateX(-P2).translate(x + p[0], p[1], p[2]), 'dark');
          }),
        ];
      };
      canopySink.push({ z: 3.9, len: 1.2, h: 0.48, y: 0.05, w: 0.5, bubble: false });
      return {
        solids: [
          H.geo(16, [false, true]),
          ...glazing,
          ...scope,
          // Sırtta dolum kapağı ve anten direği; teli dikey kuyruğa
          tag(new THREE.CircleGeometry(0.09, sg(10)).rotateX(-P2).translate(0, H.at(1.06)[2] + 0.004, 1.06), 'dark'),
          tag(rod(v(0, 0.62, 0.55), v(0, 0.88, 0.45), 0.012, 4), 'dark'),
          tag(rod(v(0, 0.88, 0.45), v(0, 2.45, -6.2), 0.004, 3), 'dark'),
          ...planWing(WL, { xh: 0.83, span: [4.06, 6.79] }),
          ...rowFlap(WR, 0.74, 1.52, 0.78),
          ...rowFlap(WR, 2.48, 4.06, 0.78),
          // Pitot tüpü iskele kanadın hücum kenarında
          tag(rod(v(4.92, 0.42, 0.45), v(4.92, 0.42, 1.34), 0.014, 4), 'dark'),
          ...podAt(1),
          ...podAt(-1),
          ...planWing(TR, { xh: 0.79, span: [0.2, 2.27], name: 'elevator' }),
          // Yatay kuyruğun gövdeye oturduğu kaplama ve uçlara yakın kütle dengeleri
          body([[-5.3, 0.001], [-5.45, 0.06], [-6.0, 0.075], [-6.6, 0.06], [-6.76, 0.03]], 8, { y: 0.8, sx: 2.6, sy: 0.7, smooth: true }),
          ...both((s) => [new THREE.SphereGeometry(1, sg(6), sg(5)).scale(0.025, 0.26, 0.12).translate(s * 1.95, 0.93, -6.38)]),
          ...hingedFin(H, [[0.74,-4.95],[0.8,-5.1],[0.9,-5.2],[1.016,-5.247],[1.595,-5.605],[2.305,-6.053],[2.516,-6.237],[2.658,-6.447],[2.695,-6.605]], [[0.15,-6.95],[0.2,-7.25],[0.41,-7.437],[0.61,-7.468],[0.805,-7.42],[1.33,-7.29],[1.86,-7.16],[2.38,-7.03],[2.584,-6.92],[2.69,-6.82]], -6.75, 0.17, 0.06),
          // Arka gövdenin altında koruma kızağı
          tag(body([[-5.98, 0.001], [-6.08, 0.045], [-6.75, 0.045], [-6.9, 0.001]], 6, { y: -0.03, sx: 0.8, sy: 2.4, smooth: true }), 'dark'),
        ],
        props: [],
        // Gövde armasının yüksekliği ve boyu elle: kendiliğinden ölçüm ortadan geçen anten teline çarpıyor
        markZ: -3.6,
        markY: 0.16,
        markR: 0.33,
        ownMast: true,
        emitters: [[NX, NY, -1.9], [-NX, NY, -1.9]],
        lights: [
          { p: [7.2, 0.46, -0.34], kind: 'red' },
          { p: [-7.2, 0.46, -0.34], kind: 'green' },
          { p: [0, 1.2, -7.34], kind: 'white' },
          { p: [1.2, 0.42, 1.0], kind: 'landing' },
        ],
      };
    }
    case 'ar234c': {
      // Ar 234 C-3: gövde, kanat ve kuyruk B serisinin çiziminden; değişenler kabarık, 8 camlı kokpit (B'de 13) ve
      // periskopun geriye yatık kaportası, burun altında iki MG 151/20'lik top yuvası, her kanadın altında yan yana iki
      // BMW 003A-1'li çift nasel (B'nin motor bağlantılarında). BMW 003'ün girişinde Riedel marş göbeği, arkada ayarlı
      // lülenin "soğan" konisi. Dış kanat altında Walter HWK 109-500 kalkış roketleri: kafes askı, burnunda paraşüt
      // paketi; kalkıştan sonra atılır (oyun gizler, paraşütle düşürür).
      const FRONT: JetSec[] = [[5.6, 0.01, -0.06, -0.13, -0.1], [5.57, 0.15, 0.08, -0.28, -0.1], [5.44, 0.32, 0.3, -0.46, -0.09], [5.13, 0.51, 0.53, -0.6, -0.08], [4.6, 0.65, 0.69, -0.66, -0.06], [3.95, 0.71, 0.72, -0.66, -0.05], [3.45, 0.72, 0.64, -0.66, -0.05]];
      const GL = new JetHull(FRONT, 2.3);
      const H = new JetHull([
        [3.45, 0.72, 0.64, -0.66, -0.05], [2.6, 0.71, 0.66, -0.6, 0], [0.1, 0.69, 0.66, -0.53, 0.04], [-2.36, 0.58, 0.74, -0.28, 0.2], [-4.83, 0.36, 0.82, -0.03, 0.38],
        [-6.2, 0.2, 0.66, 0.16, 0.4], [-6.8, 0.1, 0.5, 0.24, 0.38], [-7.3, 0.004, 0.42, 0.38, 0.4],
      ], 2.2);
      const W: WingOpts = { x0: 0.67, z: 1.07, root: 2.5, y: 0.52, tipX: 6.84, tip: 0.91, sweep: 0.85, dihedral: 0, t: 0.33 };
      const T: WingOpts = { x0: 0.12, z: -5.6, root: 1.14, y: 0.95, tipX: 2.32, tip: 0.66, sweep: 0.38, dihedral: 0, t: 0.12 };
      // Çift nasel: iki motor yan yana (eksenler 0,8 m arayla), üstte kanada bağlanan ortak kaporta
      const E1 = 1.6;
      const E2 = 2.4;
      const NY = -0.12;
      const engine = (x: number): Geo[] => {
        const o = { x, y: NY };
        return [
          body([[1.92, 0.3], [2.04, 0.33], [2.1, 0.37], [2.07, 0.41], [1.9, 0.43], [1.4, 0.44], [0.2, 0.44], [-0.7, 0.42], [-1.2, 0.35], [-1.52, 0.28], [-1.6, 0.27]], 12, { ...o, smooth: true }),
          tag(body([[1.3, 0.27], [1.94, 0.3]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.27, sg(12)).translate(x, NY, 1.3), 'dark'),
          // Riedel marş motoru göbeği ve dört kollu ön yatak
          body([[2.12, 0.001], [2.04, 0.07], [1.86, 0.12], [1.5, 0.13]], 8, { ...o, smooth: true }),
          ...[0, 1, 2, 3].map((i) => {
            const an = Math.PI / 4 + (i * Math.PI) / 2;
            return tag(rod(new THREE.Vector3(x + Math.cos(an) * 0.1, NY + Math.sin(an) * 0.1, 1.7), new THREE.Vector3(x + Math.cos(an) * 0.29, NY + Math.sin(an) * 0.29, 1.7), 0.016, 4), 'dark');
          }),
          tag(body([[-1.6, 0.25], [-1.25, 0.23]], 12, o), 'dark'),
          tag(new THREE.CircleGeometry(0.23, sg(12)).rotateY(Math.PI).translate(x, NY, -1.25), 'dark'),
          // Ayarlı lülenin soğan konisi (öne arkaya kayarak çıkışı daraltır)
          tag(body([[-1.18, 0.001], [-1.3, 0.12], [-1.55, 0.15], [-1.78, 0.08], [-1.86, 0.001]], 8, { ...o, smooth: true }), 'dark'),
        ];
      };
      const pair = (sd: number): Geo[] => [
        ...engine(sd * E1),
        ...engine(sd * E2),
        // İki motoru kanada bağlayan ortak üst kaporta ve aralarındaki perde
        body([[1.75, 0.001], [1.55, 0.3], [0.9, 0.42], [-0.6, 0.42], [-1.15, 0.28], [-1.35, 0.001]], 10, { x: sd * (E1 + E2) / 2, y: NY + 0.32, sx: 1.25, sy: 0.55, smooth: true }),
        new THREE.BoxGeometry(0.28, 0.5, 2.7).translate(sd * (E1 + E2) / 2, NY - 0.02, 0.15),
      ];
      // Walter 109-500 kalkış roketleri: kafes askı, gövde, paraşüt paketi, lüle (ayrı eklem: atılınca gizlenir)
      const RX = 3.85;
      const rato = joint('rato', [0, 0, 0], [1, -1].flatMap((sd) => {
        const x = sd * RX;
        const yTop = W.y - 0.14;
        return [
          body([[1.25, 0.001], [1.12, 0.17], [0.9, 0.24], [-0.7, 0.24], [-0.85, 0.19]], 10, { x, y: -0.12, smooth: true }),
          // Paraşüt paketi: bez torba, üstünde çapraz iki kayış
          new THREE.SphereGeometry(1, sg(8), sg(6)).scale(0.23, 0.23, 0.26).translate(x, -0.12, 1.25),
          ...[0.7, -0.7].map((r) => tag(new THREE.TorusGeometry(0.235, 0.012, 4, sg(10)).rotateZ(r).translate(x, -0.12, 1.25), 'dark')),
          tag(new THREE.CylinderGeometry(0.11, 0.15, 0.26, sg(8)).rotateX(Math.PI / 2).translate(x, -0.12, -0.96), 'dark'),
          // Kafes: iki yanda çaprazlı dikmeler
          ...[-0.35, 0.35].flatMap((dz) => [
            tag(rod(new THREE.Vector3(x - 0.12, yTop, dz + 0.2), new THREE.Vector3(x - 0.1, 0.08, dz), 0.014, 4), 'dark'),
            tag(rod(new THREE.Vector3(x + 0.12, yTop, dz + 0.2), new THREE.Vector3(x + 0.1, 0.08, dz), 0.014, 4), 'dark'),
            tag(rod(new THREE.Vector3(x - 0.12, yTop, dz + 0.2), new THREE.Vector3(x + 0.1, 0.08, dz), 0.01, 3), 'dark'),
          ]),
        ];
      }));
      canopySink.push({ z: 4.15, len: 1.6, h: 0.52, y: 0.16, w: 0.5, bubble: false });
      // C serisinin kabarık, sac tavanlı kokpiti (B'de bütün burun camdı, 13 cam): 8 cam: önde ortadan bölünmüş kubbe,
      // her yanda iki dikdörtgen pencere, tavanda ortadan bölünmüş dar pencere; gerisi boyalı sac. Burun yüzeyi (z, açı)
      // ızgarasında karolara bölünür (açı 0 yan, π/2 tepe); sac karolar gövde boyasını alır, camların çevresinde koyu çerçeve.
      const P2 = Math.PI / 2;
      const [ZA, ZB, ZC, ZD, ZT] = [4.35, 4.66, 4.7, 5.08, 5.6];
      const [A1, A2, A3, A4] = [-0.35, 0.15, 0.9, 1.2];
      type Tile = [number, number, number, number];
      const sheet: Tile[] = [[3.45, ZA, -P2, P2], [ZA, ZD, -P2, A2], [ZA, ZD, A3, A4], [ZB, ZC, A2, A3], [ZD, ZT, -P2, A1]];
      const panes: Tile[] = [[ZA, ZB, A2, A3], [ZC, ZD, A2, A3], [ZA, ZD, A4, P2], [ZD, ZT, A1, P2]];
      const along = (s: number, pts: [number, number][]): Geo[] => pts.slice(1).map(([z, a], i) =>
        tag(rod(new THREE.Vector3(...GL.pt(pts[i][0], pts[i][1], 0.008, s)), new THREE.Vector3(...GL.pt(z, a, 0.008, s)), 0.015, DETAIL ? 2 : 3), 'dark'));
      // Kavisli kenar kısa düz çubuklarla
      const steps = (f: (t: number) => [number, number]) => {
        const n = DETAIL ? 3 : 2;
        return Array.from({ length: n + 1 }, (_, i) => f(i / n));
      };
      const paneFrame = (s: number, [z0, z1, a0, a1]: Tile): Geo[] => [
        ...along(s, steps((t) => [z0 + (z1 - z0) * t, a0])),
        ...(a1 < P2 || s > 0 ? along(s, steps((t) => [z0 + (z1 - z0) * t, a1])) : []),
        ...along(s, steps((t) => [z0, a0 + (a1 - a0) * t])),
        ...(z1 < ZT ? along(s, steps((t) => [z1, a0 + (a1 - a0) * t])) : []),
      ];
      const nose = [1, -1].flatMap((s) => [
        ...sheet.map(([z0, z1, a0, a1]) => GL.patch(s, z0, z1, a0, a1, 0)),
        ...panes.map(([z0, z1, a0, a1]) => tag(GL.patch(s, z0, z1, a0, a1, 0), 'glass')),
        ...panes.flatMap((p) => paneFrame(s, p)),
      ]);
      return {
        solids: [
          ...nose,
          H.geo(14),
          tag(H.disc(3.45, 1, 14), 'dark'),
          // Periskop ve geriye yatık kaportası
          body([[4.3, 0.001], [4.15, 0.07], [3.8, 0.08], [3.55, 0.001]], 8, { y: 0.72, sx: 1, sy: 0.9, smooth: true }),
          tag(new THREE.CylinderGeometry(0.035, 0.05, 0.36, sg(6)).rotateX(-0.35).translate(0, 0.86, 4.06), 'dark'),
          tag(new THREE.SphereGeometry(0.05, sg(5), sg(3)).scale(1, 1.3, 1).translate(0, 1.04, 4.0), 'dark'),
          // Burun altı top yuvası: iki MG 151/20, öne bakan namlular
          body([[3.55, 0.001], [3.35, 0.16], [2.9, 0.2], [1.95, 0.2], [1.6, 0.001]], 10, { y: -0.68, sx: 1.6, sy: 0.6, smooth: true }),
          ...[1, -1].flatMap((sd) => [
            tag(rod(new THREE.Vector3(sd * 0.13, -0.7, 3.3), new THREE.Vector3(sd * 0.13, -0.7, 3.95), 0.022, 6), 'dark'),
            portAt(sd * 0.13, -0.7, 3.34, 0.04, 0.06),
          ]),
          // Kanat: gövdeden flap, sonra kanatçık, uç yuvarlak
          ...controlWing(W, 0.78, [[-0.1, 0.56, 'flap'], [0.56, 0.57, null], [0.57, 0.97, 'aileron'], [0.97, 1, null]], 6),
          ...pair(1),
          ...pair(-1),
          ...rato,
          ...controlWing(T, 0.7, [[0, 0.96, 'elevator'], [0.96, 1, null]], 4),
          ...jetFin([[0.6, -4.7, 2.8], [0.82, -4.91, 2.52], [1.3, -5.27, 2.1], [1.9, -5.72, 1.53], [2.4, -6.1, 1.02], [2.68, -6.31, 0.74], [2.78, -6.55, 0.45]], 0.16, 0.77, 1, 4),
          body([[-5.4, 0.01], [-5.6, 0.07], [-6.6, 0.07], [-6.9, 0.01]], 8, { y: 0.95, sy: 0.7, smooth: true }),
          // Anten direği ve kuyruğa tel
          tag(rod(new THREE.Vector3(0, 0.66, 0.6), new THREE.Vector3(0, 0.95, 0.45), 0.012, 4), 'dark'),
          tag(rod(new THREE.Vector3(0, 0.95, 0.45), new THREE.Vector3(0, 2.6, -6.25), 0.005, 3), 'dark'),
        ],
        props: [],
        markZ: -4.0,
        emitters: [[E1, NY, -1.65], [E2, NY, -1.65], [-E1, NY, -1.65], [-E2, NY, -1.65]],
        lights: [
          { p: [W.tipX + 0.38, W.y, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.38, W.y, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, 2.0, -7.1], kind: 'white' },
          { p: [1.2, 0.33, 0.9], kind: 'landing' },
        ],
      };
    }
    case 'b57b': {
      // Martin B-57B: Canberra'nın gövde arkası, kanadı, kuyruğu ve nasel yerleri (gerçek ölçüler: boy 19,96 m, açıklık
      // 19,51 m); önde yeni burun ve tandem kokpit. NMUSAF fotoğrafı: küt, kapalı burun; düz panelli ön cam ve iki
      // koltuğu örten savaş uçağı kanopisi (arka koltuk yüksekte). J65 (Sapphire) naselinde büyük merkez konisi ve dört
      // kol. Kanat uçlarında yakıt tankları, dış kanatta dört askı, kanatta M39 ağızları; iç kanatta parmak frenleri,
      // arka gövdenin iki yanında üçgen hava frenleri. Dönen bomba kapağı: bombalar kapağın iç yüzünde, kapak boyuna
      // ekseninde 180° döner, bombalar gövdenin altına çıkar (XB-51'den).
      const H = new JetHull([
        [8.45, 0.01, -0.06, -0.16, -0.12], [8.32, 0.3, 0.12, -0.44, -0.14], [8.0, 0.54, 0.34, -0.66, -0.14], [7.5, 0.74, 0.55, -0.83, -0.12],
        [6.9, 0.87, 0.72, -0.92, -0.09], [6.2, 0.95, 0.85, -0.97, -0.05], [5.4, 0.98, 0.93, -0.98, -0.02], [4.77, 0.99, 0.96, -0.99, 0],
        [-0.23, 1.0, 0.98, -0.98, 0], [-4.52, 0.98, 0.98, -0.79, 0.08], [-7.4, 0.5, 1.02, 0.17, 0.6], [-8.8, 0.45, 1.0, 0.4, 0.7],
        [-10.4, 0.25, 0.95, 0.55, 0.75], [-11.5, 0.06, 0.85, 0.7, 0.77],
      ], 2.05);
      const Wi: WingOpts = { x0: 0.4, z: 1.81, root: 5.75, y: 0.0, tipX: 3.5, tip: 5.55, sweep: 0.03, dihedral: 3, t: 0.75 };
      const W: WingOpts = { x0: 3.78, z: 1.76, root: 5.44, y: 0.2, tipX: 9.62, tip: 1.66, sweep: 1.43, dihedral: 4.5, t: 0.68 };
      const T: WingOpts = { x0: 0.3, z: -8.35, root: 2.3, y: 0.72, tipX: 3.78, tip: 1.27, sweep: 1.55, dihedral: 9.5, t: 0.2 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const tipZ = W.z - W.sweep - W.tip * 0.45;
      const NX = 3.17;
      const NY = 0.15;
      // J65 naseli: büyük giriş dudağı, dört kollu merkez konisi; kanadın ortasından geçer
      const nacelle = (sd: number): Geo[] => {
        const o = { x: sd * NX, y: NY };
        return [
          body([[2.25, 0.36], [2.75, 0.4], [2.95, 0.46], [2.98, 0.52], [2.88, 0.57], [2.45, 0.64], [1.5, 0.66], [0, 0.64], [-2, 0.57], [-3.6, 0.39], [-4.3, 0.31], [-4.42, 0.3]], 13, { ...o, smooth: true }),
          tag(body([[1.8, 0.33], [2.27, 0.36]], 13, o), 'dark'),
          tag(new THREE.CircleGeometry(0.33, sg(13)).translate(o.x, o.y, 1.8), 'dark'),
          body([[3.1, 0.001], [2.98, 0.1], [2.72, 0.19], [2.2, 0.22], [1.85, 0.22]], 9, { ...o, smooth: true }),
          ...[0, 1, 2, 3].map((i) => {
            const an = Math.PI / 4 + (i * Math.PI) / 2;
            return tag(rod(new THREE.Vector3(o.x + Math.cos(an) * 0.2, o.y + Math.sin(an) * 0.2, 2.35), new THREE.Vector3(o.x + Math.cos(an) * 0.38, o.y + Math.sin(an) * 0.38, 2.35), 0.024, 4), 'dark');
          }),
          tag(body([[-4.42, 0.27], [-3.95, 0.25]], 13, o), 'dark'),
          tag(new THREE.CircleGeometry(0.25, sg(13)).rotateY(Math.PI).translate(o.x, o.y, -3.95), 'dark'),
          tag(new THREE.ConeGeometry(0.13, 0.32, sg(8)).rotateX(-Math.PI / 2).translate(o.x, o.y, -4.1), 'dark'),
        ];
      };
      // Uç tankları (kanat ucuna bağlı), dış kanatta iki askı
      const tank = (sd: number): Geo[] => [
        body([[2.15, 0.001], [1.9, 0.18], [1.4, 0.33], [0.4, 0.37], [-1.6, 0.36], [-2.5, 0.25], [-2.85, 0.08], [-2.95, 0.001]], 12, { x: sd * (W.tipX + 0.18), y: tipY - 0.02, z: tipZ + 0.2, smooth: true }),
      ];
      const pylonAt = (x: number) => {
        const f = (x - W.x0) / (W.tipX - W.x0);
        const le = W.z - W.sweep * f;
        const c = W.root + (W.tip - W.root) * f;
        const y = W.y + (x - W.x0) * tanD(W.dihedral);
        return new THREE.BoxGeometry(0.1, 0.28, c * 0.55).translate(x, y - 0.24, le - c * 0.4);
      };
      // Dönen bomba kapağı: kapağın dış yüzü gövde altının parçası, iç yüzünde kiriş ve 8 × 500 lb (kapak dönünce altta)
      const BZ0 = 1.5;
      const BZ1 = -3.4;
      const BZ = (BZ0 + BZ1) / 2;
      const BA = 0.72;
      const PY = -0.84;
      const bombs: Geo[] = [];
      for (const bx of [0.22, -0.22]) for (let k = 0; k < 4; k++) bombs.push(tag(bombAt(bx, PY + 0.28, BZ0 - 0.75 - k * 1.15, 0.82), 'dark'));
      // Üçgen gövde hava frenleri (ön kenarından menteşeli, dışa açılır)
      const brake = (sd: number): Geo[] => {
        const z0 = -5.2;
        const y0 = 0.15;
        const sh = new THREE.Shape();
        sh.moveTo(0, -0.42);
        sh.lineTo(0, 0.42);
        sh.lineTo(-1.35, 0);
        sh.closePath();
        const g = new THREE.ExtrudeGeometry(sh, { depth: 0.025, bevelEnabled: false }).rotateY(-Math.PI / 2);
        const x = sd * (H.sideX(z0 - 0.5, y0) + 0.02);
        g.translate(x, y0, z0);
        return [
          tag(new THREE.ShapeGeometry(sh).rotateY(-Math.PI / 2).translate(sd * (H.sideX(z0 - 0.5, y0) + 0.004), y0, z0), 'dark'),
          ...joint(sd > 0 ? 'airbrakeL' : 'airbrakeR', [x, y0, z0], [g], false, [0, 1, 0]),
        ];
      };
      // Tandem kokpit: düz panelli ön cam, iki koltuğu örten alçak kanopi (ortada çerçeve), arkasında sırta inen kaporta.
      // Kanopi gövde sırtından ~0,45 m yükselir (yan görünüş çizimi ve NMUSAF fotoğrafı; gövde kokpitte ~1,9 m).
      const cockpit = jetCanopy({
        screen: [[6.55, 0.32, 0.84, 0.7, 0.8], [6.15, 0.5, 1.2, 0.7, 0.92]],
        glass: [[6.15, 0.5, 1.2, 0.7, 0.92], [5.6, 0.56, 1.34, 0.7, 0.96], [4.6, 0.58, 1.4, 0.7, 0.98], [3.7, 0.56, 1.41, 0.7, 0.98], [3.05, 0.48, 1.33, 0.7, 0.96]],
        aft: [[3.07, 0.48, 1.33, 0.7, 0.96], [2.4, 0.36, 1.2, 0.7, 0.97], [1.1, 0.08, 1.02, 0.7, 0.98]],
        frames: [4.3],
        posts: [[0.25, 0.86, 6.52], [0.42, 1.2, 6.17]],
        pilot: { z: 5.15, len: 1.4, h: 0.44, y: 0.9, w: 0.48 },
      });
      // Arka koltuk (navigatör) biraz yüksekte
      canopySink.push({ z: 3.75, len: 1.4, h: 0.44, y: 0.98, w: 0.48, bubble: true, crew: true });
      return {
        solids: [
          H.geo(15),
          ...cockpit,
          // Burun: radyo kaporta çizgisi ve iki yanda statik basınç ağzı
          tag(H.patch(1, 7.75, 7.73, -0.4, 1.9, 0.004), 'dark'),
          ...[1, -1].map((sd) => portAt(sd * H.sideX(7.0, 0.1), 0.1, 7.0, 0.03, 0.05)),
          // Dönen bomba kapağının yeri: koyu bölme, üstünde dönen kapak ve iç yüzündeki bombalar
          tag(H.patch(1, BZ0, BZ1, -Math.PI / 2 - BA, -Math.PI / 2 + BA, 0.004), 'dark'),
          ...joint('bayRot', [0, PY, BZ], [
            H.patch(1, BZ0, BZ1, -Math.PI / 2 - BA, -Math.PI / 2 + BA, 0.012, -0.03),
            tag(new THREE.BoxGeometry(0.95, 0.06, BZ0 - BZ1 - 0.2).translate(0, PY + 0.1, BZ), 'dark'),
            ...[0.22, -0.22].map((bx) => tag(new THREE.BoxGeometry(0.05, 0.12, BZ0 - BZ1 - 0.4).translate(bx, PY + 0.16, BZ), 'dark')),
          ], false, [0, 0, 1]),
          ...joint('bayBombs', [0, PY, BZ], bombs, false, [0, 0, 1]),
          ...brake(1),
          ...brake(-1),
          // İç kanat flaplı, dış kanat flaplı ve kanatçıklı
          ...controlWing(Wi, 0.85, [[0, 0.75, 'flap'], [0.75, 1, null]]),
          ...controlWing(W, 0.8, [[-0.15, 0, null], [0, 0.36, 'flapD'], [0.36, 0.37, null], [0.37, 0.98, 'aileron'], [0.98, 1, null]]),
          // Parmak frenleri (iç kanadın üstünde, çıkınca dik durur)
          ...[1, -1].flatMap((sd) => [
            tag(new THREE.BoxGeometry(1.4, 0.008, 0.6).translate(sd * 1.9, 0.46, -0.2), 'dark'),
            ...joint(sd > 0 ? 'fingerL' : 'fingerR', [sd * 1.9, 0.47, -0.5], Array.from({ length: 6 }, (_, i) =>
              new THREE.BoxGeometry(0.13, 0.02, 0.6).translate(sd * (1.3 + i * 0.24), 0.47, -0.2)), false, [sd, 0, 0]),
          ]),
          ...nacelle(1),
          ...nacelle(-1),
          ...tank(1),
          ...tank(-1),
          ...[4.9, 6.6, -4.9, -6.6].map((x) => pylonAt(Math.abs(x)).translate(x < 0 ? -2 * Math.abs(x) : 0, 0, 0)),
          ...controlWing(T, 0.7, [[0, 0.96, 'elevator'], [0.96, 1, null]], 3),
          ...jetFin([[0.85, -6.8, 4.6], [1.25, -7.38, 3.95], [1.7, -7.85, 3.4], [2.4, -8.6, 2.6], [3.0, -9.1, 2.05], [3.12, -9.3, 1.8], [3.19, -9.75, 1.25]], 0.24, 0.68, 2, 4),
          // Sırtta UHF anteni, karında ADF kubbesi
          tag(new THREE.BoxGeometry(0.02, 0.32, 0.22).translate(0, 1.12, -2.8), 'dark'),
          new THREE.SphereGeometry(1, sg(10), sg(5)).scale(0.3, 0.09, 0.5).translate(0, -0.6, -5.0),
        ],
        props: [],
        // Arma (yıldız ve çubuklar) arka gövdede, dikey kuyruğun önünde ve küçük (Güneydoğu Asya boyalı B-57B fotoğrafları)
        markZ: -6.2,
        markR: 0.25,
        emitters: [[NX, NY, -4.45], [-NX, NY, -4.45]],
        lights: [
          { p: [W.tipX + 0.18, tipY + 0.36, tipZ + 0.6], kind: 'red' },
          { p: [-W.tipX - 0.18, tipY + 0.36, tipZ + 0.6], kind: 'green' },
          { p: [0, 2.2, -11.28], kind: 'white' },
          { p: [1.6, -0.36, 1.6], kind: 'landing' },
        ],
      };
    }
    case 'tu14': {
      // Tu-14 (Tu-81), üç görünüş çiziminden (29,6 px/m; boy 21,95 m, açıklık 21,69 m). Daire kesitli gövde (1,8 m),
      // ucunda çerçeveli cam nişancı burnu ve yanlarında küçük pencereler, üstte çok camlı pilot kabini ve arkasına inen
      // sırt kaportası. Orta kanat: iç bölüm sabit veterli (4,16 m), dış bölüm 1,56 m'ye daralır. Derin VK-1 naselleri
      // kanadın içinden geçer: yuvarlak giriş ve marş göbeği, altta öne toplanan ana takımın bölmesi. Karında radar
      // kubbesi ve 5,8 m'lik iki kapaklı bomba bölmesi; ok açılı kuyruk, yatay kuyruk dikey kuyruğun üstünde. Kuyrukta
      // pencereli, basınçlı nişancı kabini ve KDU-81 tareti (iki NR-23, nişancının hedefine döner).
      const FRONT: JetSec[] = [[10.74, 0.01, 0.22, 0.18, 0.2], [10.62, 0.2, 0.4, 0.0, 0.18], [10.4, 0.38, 0.56, -0.2, 0.15], [10.15, 0.5, 0.66, -0.32, 0.13], [9.95, 0.58, 0.73, -0.4, 0.12]];
      const GL = new JetHull(FRONT, 2.2);
      const H = new JetHull([
        [9.95, 0.58, 0.73, -0.4, 0.12], [9.19, 0.75, 0.95, -0.54, 0.1], [8.31, 0.83, 1.06, -0.6, 0.1], [7.16, 0.89, 1.06, -0.66, 0.08],
        [5.81, 0.91, 0.99, -0.72, 0.06], [4.46, 0.9, 0.92, -0.8, 0.04], [3.45, 0.87, 0.89, -0.85, 0.02], [1.76, 0.85, 0.88, -0.87, 0],
        [0, 0.82, 0.86, -0.88, 0], [-1.62, 0.77, 0.82, -0.88, 0], [-3.65, 0.7, 0.78, -0.85, -0.02], [-5.68, 0.64, 0.75, -0.79, -0.02],
        [-7.03, 0.62, 0.8, -0.77, 0], [-8.4, 0.62, 1.04, -0.74, 0.08], [-9.7, 0.61, 1.1, -0.73, 0.1], [-10.45, 0.57, 1.02, -0.7, 0.08],
        [-10.85, 0.48, 0.62, -0.67, -0.04], [-11.12, 0.38, 0.28, -0.64, -0.18], [-11.2, 0.3, 0.16, -0.6, -0.22],
      ], 2.2);
      // Kanat: orta kanat, iç bölüm düz, dış bölüm 2° dihedral; uç yuvarlak
      const Wi: WingOpts = { x0: 0.5, z: 2.03, root: 4.16, y: 0.08, tipX: 3.6, tip: 4.0, sweep: 0.05, dihedral: 0, t: 0.62, tTaper: 0.1 };
      const W: WingOpts = { x0: 3.6, z: 1.98, root: 4.0, y: 0.08, tipX: 10.85, tip: 1.56, sweep: 0.83, dihedral: 2, t: 0.56 };
      const T: WingOpts = { x0: 0.1, z: -7.43, root: 1.69, y: 1.75, tipX: 3.09, tip: 0.91, sweep: 2.97, dihedral: 0, t: 0.17 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const NX = 3.05;
      const NY = -0.36;
      // VK-1 naseli: giriş dudağı, kanadın içinden geçen gövde, karında ana takım bölmesi, arkada egzoz borusu
      const pod = new JetHull([
        [4.38, 0.46, NY + 0.46, NY - 0.46, NY], [4.6, 0.5, NY + 0.5, NY - 0.5, NY], [4.68, 0.55, NY + 0.55, NY - 0.55, NY], [4.63, 0.6, NY + 0.6, NY - 0.6, NY],
        [4.32, 0.64, NY + 0.64, NY - 0.65, NY], [3.2, 0.66, NY + 0.66, NY - 0.68, NY], [2.15, 0.66, NY + 0.66, NY - 0.82, NY - 0.02], [0.3, 0.65, NY + 0.65, NY - 0.82, NY - 0.04],
        [-0.45, 0.63, NY + 0.63, NY - 0.7, NY - 0.02], [-1.6, 0.56, NY + 0.56, NY - 0.58, NY], [-2.65, 0.45, NY + 0.45, NY - 0.46, NY], [-3.28, 0.38, NY + 0.38, NY - 0.38, NY],
      ], 2.25);
      const duct = new JetHull([[3.85, 0.42, NY + 0.42, NY - 0.42, NY], [4.42, 0.46, NY + 0.46, NY - 0.46, NY]], 2.1, false);
      const pipe = new JetHull([[-3.27, 0.34, NY + 0.34, NY - 0.34, NY], [-2.85, 0.32, NY + 0.32, NY - 0.32, NY]], 2.05, false);
      const vk1 = (sd: number): Geo[] => {
        const x = sd * NX;
        return [
          pod.geo(14).translate(x, 0, 0),
          tag(duct.geo(13).translate(x, 0, 0), 'dark'),
          tag(duct.disc(3.85, 1, 13).translate(x, 0, 0), 'dark'),
          // Marş göbeği ve dört kollu ön destek (VK-1'in girişinde)
          body([[4.42, 0.001], [4.3, 0.1], [4.05, 0.17], [3.86, 0.18]], 8, { x, y: NY, smooth: true }),
          ...[0, 1, 2, 3].map((i) => {
            const an = Math.PI / 4 + (i * Math.PI) / 2;
            return tag(rod(new THREE.Vector3(x + Math.cos(an) * 0.12, NY + Math.sin(an) * 0.12, 4.0), new THREE.Vector3(x + Math.cos(an) * 0.42, NY + Math.sin(an) * 0.42, 4.0), 0.022, 4), 'dark');
          }),
          tag(pipe.geo(13).translate(x, 0, 0), 'dark'),
          tag(pipe.disc(-2.85, -1, 13).translate(x, 0, 0), 'dark'),
          tag(new THREE.ConeGeometry(0.14, 0.34, sg(8)).rotateX(-Math.PI / 2).translate(x, NY, -3.02), 'dark'),
          // Takım bölmesinin boyuna kapak çizgisi ve yanlarda soğutma ağızları
          tag(new THREE.BoxGeometry(0.012, 0.012, 2.4).translate(x, NY - 0.83, 0.85), 'dark'),
          ...[1, -1].map((ss) => portAt(x + ss * 0.64, NY - 0.1, 3.4, 0.07, 0.18)),
        ];
      };
      // Bomba bölmesi: iki uzun kapak, yan kenarlarından menteşeli; açılınca altta koyu bölme görünür
      const BZ0 = 3.9;
      const BZ1 = -1.9;
      const BA = 0.62;
      const BOT = -Math.PI / 2;
      const bay: Geo[] = [
        tag(H.patch(1, BZ0, BZ1, BOT - BA, BOT + BA, 0.004), 'dark'),
        ...[1, -1].flatMap((sd) => {
          const a0 = sd > 0 ? BOT : BOT - BA;
          const a1 = sd > 0 ? BOT + BA : BOT;
          const edge = sd > 0 ? a1 : a0;
          const hp = H.pt((BZ0 + BZ1) / 2, edge, 0.01, 1);
          return joint(sd > 0 ? 'bayL' : 'bayR', [hp[0], hp[1], (BZ0 + BZ1) / 2], [H.patch(1, BZ0, BZ1, a0, a1, 0.012, -0.03)], false, [0, 0, sd]);
        }),
      ];
      // KDU-81 tareti: yuvarlak gövde, iki NR-23 ve namlu kovanları; nişancının hedefine döner (oyun çevirir)
      const TZ = -11.2;
      const TY = -0.24;
      // Pilot kabini: çok çerçeveli sera, arkasında sırta inen kaporta
      const cockpit = jetCanopy({
        screen: [[8.38, 0.34, 1.04, 0.85, 0.92], [8.05, 0.46, 1.33, 0.85, 1.04]],
        glass: [[8.05, 0.46, 1.33, 0.85, 1.04], [7.6, 0.5, 1.43, 0.85, 1.08], [6.85, 0.5, 1.44, 0.85, 1.08], [6.42, 0.47, 1.38, 0.85, 1.07]],
        aft: [[6.44, 0.47, 1.38, 0.85, 1.07], [5.6, 0.38, 1.22, 0.85, 1.0], [4.4, 0.18, 1.0, 0.85, 0.92], [3.5, 0.02, 0.9, 0.85, 0.88]],
        frames: [7.75, 7.35, 6.95, 6.6],
        rails: [0.5, 1.15],
        posts: [[0.22, 1.06, 8.36], [0.36, 1.32, 8.06]],
        pilot: { z: 7.2, len: 1.6, h: 0.45, y: 1.02, w: 0.46 },
        p: 2.6,
      });
      // Mürettebat: pilot kanopide (ilk kayıt), navigatör camlı burunda, nişancı kuyruk kabininde
      canopySink.push({ z: 9.7, len: 1.0, h: 0.42, y: 0.12, w: 0.46, bubble: false, crew: true }, { z: -9.6, len: 1.0, h: 0.42, y: 0.5, w: 0.46, bubble: false, crew: true });
      const turret = joint('taret0', [0, TY, TZ], [
        new THREE.SphereGeometry(1, sg(10), sg(7)).scale(0.36, 0.34, 0.32).translate(0, TY, TZ - 0.05),
        tag(new THREE.CylinderGeometry(0.34, 0.34, 0.04, sg(10)).rotateX(Math.PI / 2).translate(0, TY, TZ + 0.1), 'dark'),
        // Namluların çıktığı yuva ve nişan kamerası penceresi
        tag(new THREE.BoxGeometry(0.42, 0.13, 0.08).translate(0, TY, TZ - 0.34), 'dark'),
        tag(new THREE.SphereGeometry(0.06, sg(6), sg(4)).translate(0, TY + 0.22, TZ - 0.24), 'glass'),
        ...[1, -1].flatMap((sd) => [
          tag(new THREE.CylinderGeometry(0.055, 0.06, 0.4, sg(7)).rotateX(Math.PI / 2).translate(sd * 0.13, TY, TZ - 0.5), 'dark'),
          tag(new THREE.CylinderGeometry(0.022, 0.026, 1.05, sg(6)).rotateX(Math.PI / 2).translate(sd * 0.13, TY, TZ - 1.12), 'dark'),
          tag(new THREE.CylinderGeometry(0.035, 0.03, 0.12, sg(6)).rotateX(Math.PI / 2).translate(sd * 0.13, TY, TZ - 1.66), 'dark'),
        ]),
      ]);
      return {
        solids: [
          tag(GL.geo(14), 'glass'),
          H.geo(15),
          tag(H.disc(9.95, 1, 14), 'dark'),
          // Nişancı burnu sık çerçeveli küçük camlar, ucu metal (2026-12-10; eskiden dört ince çubuk ve iki halka)
          ...glazedNose(FRONT, { rings: [10.68, 10.55, 10.4, 10.25, 10.1, 9.97], ribs: [-Math.PI / 2, -0.95, -0.4, 0.15, 0.7, Math.PI / 2], ribZ: [10.7, 9.95], metal: [[10.74, 10.68, -Math.PI / 2, Math.PI / 2]] }),
          // Burnun yanlarında nişancının küçük pencereleri (iki sıra, üçer)
          ...[1, -1].flatMap((sd) => [[9.75, 0.52], [9.5, 0.52], [9.25, 0.52], [9.75, 0.28], [9.5, 0.28], [9.25, 0.28]].map(([z, y]) =>
            tag(new THREE.BoxGeometry(0.02, 0.15, 0.19).translate(sd * (H.sideX(z, y) + 0.004), y, z), 'glass'))),
          // Burun altındaki iki sabit NR-23: ağız ve kısa namlu
          ...[1, -1].flatMap((sd) => [
            portAt(sd * H.sideX(9.4, -0.3), -0.3, 9.4, 0.05, 0.3),
            tag(rod(new THREE.Vector3(sd * (H.sideX(9.4, -0.3) - 0.03), -0.3, 9.6), new THREE.Vector3(sd * (H.sideX(9.4, -0.3) - 0.05), -0.3, 10.05), 0.026, 6), 'dark'),
          ]),
          ...cockpit,
          // Burun gondolu: burun takımı yuvası ve top beşiği (karında)
          body([[8.1, 0.001], [7.95, 0.2], [7.4, 0.3], [6.2, 0.3], [5.75, 0.18], [5.6, 0.001]], 10, { y: -0.68, sx: 1.6, sy: 0.75, smooth: true }),
          // Radar kubbesi (PSBN-M) bomba bölmesinin önünde
          new THREE.SphereGeometry(1, sg(12), sg(7)).scale(0.56, 0.28, 0.88).translate(0, -0.84, 4.85),
          ...bay,
          // Anten direği ve kuyruğa tel
          tag(rod(new THREE.Vector3(0, 0.92, 9.05), new THREE.Vector3(0, 1.26, 8.95), 0.016, 4), 'dark'),
          tag(rod(new THREE.Vector3(0, 1.43, 6.6), new THREE.Vector3(0, 3.78, -8.35), 0.006, 3), 'dark'),
          // Nişancı kabini: yan pencereler ve arkaya eğik cam; kuyruk tamponu
          ...[1, -1].flatMap((sd) => [[-9.15, 0.62], [-9.62, 0.62], [-10.1, 0.6]].map(([z, y]) =>
            tag(new THREE.BoxGeometry(0.02, 0.3, 0.36).translate(sd * (H.sideX(z, y) + 0.004), y, z), 'glass'))),
          tag(H.patch(1, -10.5, -10.95, Math.PI / 2 - 0.55, Math.PI / 2 + 0.55, 0.006), 'glass'),
          ...[1, -1].map((sd) => tag(rod(new THREE.Vector3(sd * 0.08, -0.78, -7.0), new THREE.Vector3(0, -1.05, -7.15), 0.02, 4), 'dark')),
          ...turret,
          // Kanat: iç bölümde naselin iki yanında flap, dış bölümde flap ve kanatçık
          ...controlWing(Wi, 0.74, [[0, 0.6, 'flap'], [0.6, 1, null]]),
          ...controlWing(W, 0.76, [[0, 0.37, 'flapD'], [0.37, 0.38, null], [0.38, 0.96, 'aileron'], [0.96, 1, null]], 1.4),
          ...vk1(1),
          ...vk1(-1),
          ...controlWing(T, 0.68, [[0, 0.96, 'elevator'], [0.96, 1, null]], 1.2),
          ...jetFin([[0.7, -3.4, 6.3], [1.0, -5.0, 4.9], [1.42, -6.35, 3.85], [1.72, -7.3, 2.85], [2.53, -7.87, 2.1], [3.0, -8.07, 1.8], [3.6, -8.2, 1.55], [3.86, -8.45, 1.12]], 0.3, 0.7, 2, 7),
        ],
        props: [],
        // Savaş sonrası Sovyet uçaklarında gövdede yıldız yok, yalnız dikey kuyrukta ve kanatlarda (fotoğraflar)
        noFuselageMark: true,
        markZ: -6.4,
        emitters: [[NX, NY, -3.3], [-NX, NY, -3.3]],
        lights: [
          { p: [W.tipX + 0.2, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.2, tipY, W.z - W.sweep - W.tip * 0.45], kind: 'green' },
          { p: [0, 1.12, -10.4], kind: 'white' },
          { p: [0, -0.62, 9.6], kind: 'landing' },
        ],
      };
    }
    case 'il28': {
      // Il-28, boyutlar gerçek ölçülerde, biçim üç görünüş çiziminden. Silindirik gövde, ucunda camlı nişancı burnu,
      // karnında radar kubbesi, önde damla kanopi ve anten direği. Kanat düz hücum kenarlı ve omuzda; altında derin
      // VK-1 naselleri: yuvarlak giriş, ortada göbek ve dikey ayırıcı, altta ana takım bölmesi. Ok açılı kuyruk, arkada
      // pencereli nişancı kabini ve iki 23 mm top.
      const FRONT: JetSec[] = [[9.0, 0.01, -0.03, -0.07, -0.05], [8.95, 0.17, 0.1, -0.2, -0.05], [8.82, 0.42, 0.31, -0.33, -0.03], [8.18, 0.6, 0.54, -0.54, 0], [7.85, 0.67, 0.62, -0.62, 0]];
      const GL = new JetHull(FRONT, 2.2);
      const H = new JetHull([
        [7.85, 0.67, 0.62, -0.62, 0], [6.42, 0.81, 0.82, -0.78, 0.02], [3.32, 0.87, 0.88, -0.88, 0], [-3.44, 0.87, 0.82, -0.88, -0.03], [-5.27, 0.8, 0.8, -0.81, -0.05], [-6.82, 0.56, 1.08, -0.78, -0.1],
        [-8.2, 0.52, 1.14, -0.8, -0.1], [-8.42, 0.48, 0.5, -0.8, -0.14], [-8.6, 0.3, 0.3, -0.56, -0.12], [-8.66, 0.04, 0.0, -0.22, -0.11],
      ], 2.2);
      const Wi: WingOpts = { x0: 0.4, z: 0.93, root: 3.85, y: 0.66, tipX: 3.4, tip: 3.2, sweep: 0, dihedral: 2, t: 0.52 };
      const W: WingOpts = { x0: 3.9, z: 0.93, root: 3.07, y: 0.77, tipX: 10.72, tip: 1.5, sweep: 0, dihedral: 2, t: 0.4 };
      const T: WingOpts = { x0: 0.26, z: -5.55, root: 2.04, y: 1.24, tipX: 3.6, tip: 0.89, sweep: 2.04, dihedral: 6, t: 0.2 };
      const tipY = W.y + (W.tipX - W.x0) * tanD(W.dihedral);
      const NX = 3.21;
      const pod = new JetHull([
        [3.7, 0.38, 0.2, -0.56, -0.18], [4.1, 0.42, 0.24, -0.6, -0.18], [4.17, 0.47, 0.3, -0.66, -0.18], [4.14, 0.52, 0.36, -0.72, -0.18], [3.9, 0.58, 0.46, -0.82, -0.18], [2.97, 0.66, 0.62, -0.92, -0.15],
        [0.93, 0.7, 0.68, -1.28, -0.1], [-0.3, 0.7, 0.64, -1.36, -0.1], [-2.03, 0.6, 0.52, -0.98, -0.1], [-3.6, 0.31, 0.17, -0.47, -0.15], [-3.69, 0.3, 0.16, -0.46, -0.15],
      ], 2.25);
      const duct = new JetHull([[3.1, 0.35, 0.16, -0.52, -0.18], [3.72, 0.375, 0.195, -0.555, -0.18]], 2.1, false);
      const pipe = new JetHull([[-3.68, 0.27, 0.13, -0.43, -0.15], [-3.2, 0.25, 0.11, -0.41, -0.15]], 2.05, false);
      const nacelle = (sd: number): Geo[] => {
        const x = sd * NX;
        return [
          pod.geo(13).translate(x, 0, 0),
          tag(duct.geo(12).translate(x, 0, 0), 'dark'),
          tag(duct.disc(3.1, 1, 12).translate(x, 0, 0), 'dark'),
          body([[4.05, 0.001], [3.9, 0.08], [3.6, 0.17], [3.1, 0.19]], 8, { x, y: -0.18, smooth: true }),
          new THREE.BoxGeometry(0.05, 0.72, 0.5).translate(x, -0.18, 3.4),
          tag(pipe.geo(12).translate(x, 0, 0), 'dark'),
          tag(pipe.disc(-3.2, -1, 12).translate(x, 0, 0), 'dark'),
          tag(new THREE.ConeGeometry(0.12, 0.3, sg(8)).rotateX(-Math.PI / 2).translate(x, -0.15, -3.35), 'dark'),
        ];
      };
      return {
        solids: [
          tag(GL.geo(14), 'glass'),
          H.geo(14),
          tag(H.disc(7.85, 1, 14), 'dark'),
          // Nişancı burnu sık çerçeveli küçük camlar, ucu metal (2026-12-10; eskiden dört ince çubuk ve iki halka)
          ...glazedNose(FRONT, { rings: [8.93, 8.78, 8.58, 8.36, 8.12, 7.88], ribs: [-Math.PI / 2, -0.95, -0.4, 0.15, 0.7, Math.PI / 2], ribZ: [8.95, 7.85], metal: [[9.0, 8.93, -Math.PI / 2, Math.PI / 2]] }),
          ...[1, -1].map((sd) => portAt(sd * H.sideX(7.5, -0.42), -0.42, 7.5, 0.035, 0.16)),
          // Karındaki radar kubbesi
          new THREE.SphereGeometry(1, sg(12), sg(7)).scale(0.56, 0.3, 1.0).translate(0, -0.84, 3.9),
          tag(H.patch(1, 5.75, 4.98, Math.PI / 2 - 0.45, Math.PI / 2 + 0.45, 0.006), 'dark'),
          ...jetCanopy({
            screen: [[6.39, 0.22, 0.85, 0.4, 0.8], [5.83, 0.5, 1.29, 0.4, 0.95]],
            glass: [[5.83, 0.5, 1.29, 0.4, 0.95], [5.44, 0.55, 1.35, 0.4, 1.0], [4.94, 0.52, 1.29, 0.4, 1.0]],
            aft: [[4.96, 0.53, 1.3, 0.4, 1.0], [4.03, 0.38, 1.16, 0.4, 0.98], [3.3, 0.02, 0.89, 0.6, 0.86]],
            frames: [5.83, 4.96],
            posts: [[0.14, 0.86, 6.36], [0.36, 1.24, 5.85]],
            pilot: { z: 5.35, len: 1.6, h: 0.45, y: 0.98, w: 0.5 },
          }),
          // Anten direği ve kuyruğa uzanan tel
          tag(rod(new THREE.Vector3(0, 1.2, 4.62), new THREE.Vector3(0, 1.65, 4.28), 0.018, 4), 'dark'),
          tag(rod(new THREE.Vector3(0, 1.65, 4.28), new THREE.Vector3(0, 2.95, -6.4), 0.006, 3), 'dark'),
          // İç kanat ve dış kanat ayrı flaplı; uç köşeleri yuvarlak
          ...controlWing(Wi, 0.72, [[0, 0.75, 'flap'], [0.75, 1, null]]),
          ...controlWing(W, 0.78, [[-0.1, 0, null], [0, 0.48, 'flapD'], [0.48, 0.49, null], [0.49, 0.97, 'aileron'], [0.97, 1, null]], 1.2),
          ...nacelle(1),
          ...nacelle(-1),
          ...controlWing(T, 0.66, [[0, 0.96, 'elevator'], [0.96, 1, null]], 1),
          ...jetFin([[0.82, -3.58, 4.64], [1.16, -4.42, 3.83], [1.86, -5.06, 3.25], [2.95, -6.35, 2.35], [3.8, -7.38, 1.64], [4.19, -7.87, 1.27], [4.26, -8.16, 0.91]], 0.3, 0.72, 2, 4),
          body([[-4.92, 0.01], [-5.4, 0.1], [-7.6, 0.1], [-8.44, 0.01]], 8, { y: 1.24, sy: 0.8, smooth: true }),
          // Arkadaki nişancı kabini pencereleri ve iki top
          ...[1, -1].flatMap((sd) => [
            tag(H.patch(sd, -7.0, -7.42, 0.55, 1.0, 0.006), 'dark'),
            tag(H.patch(sd, -7.55, -7.97, 0.55, 1.0, 0.006), 'dark'),
            tag(rod(new THREE.Vector3(sd * 0.2, -0.08, -8.4), new THREE.Vector3(sd * 0.2, -0.08, -9.6), 0.03, 6), 'dark'),
          ]),
        ],
        props: [],
        // Savaş sonrası Sovyet uçaklarında gövdede yıldız yok, yalnız dikey kuyrukta ve kanatlarda (fotoğraflar)
        noFuselageMark: true,
        markZ: -3.4,
        lights: [
          { p: [W.tipX + 0.1, tipY, W.z - W.tip * 0.45], kind: 'red' },
          { p: [-W.tipX - 0.1, tipY, W.z - W.tip * 0.45], kind: 'green' },
          { p: [0, 3.0, -8.72], kind: 'white' },
          { p: [2.0, 0.25, 0.6], kind: 'landing' },
        ],
      };
    }
    // ================================================================ Sonraki nesil jetler (yer tutucu)
    case 'jetDelta':
      return {
        solids: [
          body([[7.3, 0], [6.7, 0.22], [6.5, 0.5], [5.8, 0.62], [2.0, 0.68], [-4.0, 0.65], [-6.0, 0.56], [-6.6, 0.52]]),
          body([[4.6, 0], [4.2, 0.25], [3.4, 0.32], [0, 0.26], [-3.0, 0]], 6, { y: 0.52, sx: 0.8 }),
          ...wing({ x0: 0.5, z: 1.8, root: 5.4, y: -0.1, tipX: 3.6, tip: 0.35, sweep: 4.9, dihedral: -2, t: 0.18 }),
          ...wing({ x0: 0.3, z: -4.6, root: 1.6, y: -0.05, tipX: 1.8, tip: 0.5, sweep: 1.4, dihedral: 0, t: 0.1 }),
          ...fins({ y0: 0.5, z0: -2.4, h: 2.0, root: 3.2, tip: 0.9, sweep: 2.9, t: 0.12 }),
        ],
        props: [],
      };
    case 'jetHeavy':
      return {
        solids: [
          body([[8.8, 0], [8.0, 0.45], [6.5, 0.75], [3.0, 0.92], [-2.0, 0.92], [-6.0, 0.8], [-8.6, 0.7], [-9.0, 0.66]]),
          body([[5.6, 0], [5.0, 0.3], [3.5, 0.42], [1.8, 0.36], [1.0, 0]], 6, { y: 0.78, sx: 0.85 }),
          ...mirror(1.15, (x) => box(0.7, 1.3, 4.6, x, -0.05, 2.6)),
          ...wing({ x0: 1.0, z: 2.4, root: 5.8, y: -0.35, tipX: 4.6, tip: 3.4, sweep: 3.2, dihedral: 0, t: 0.36 }),
          ...wing({ x0: 4.6, z: -0.8, root: 3.4, y: -0.35, tipX: 6.3, tip: 1.6, sweep: 1.6, dihedral: 12, t: 0.25 }),
          ...wing({ x0: 0.6, z: -6.4, root: 2.2, y: 0.3, tipX: 3.2, tip: 1.0, sweep: 1.5, dihedral: -23, t: 0.12 }),
          ...fins({ y0: 0.7, z0: -4.4, h: 2.7, root: 3.6, tip: 1.2, sweep: 3.0, t: 0.16 }),
        ],
        props: [],
      };
    case 'jetTwinTail':
      return {
        solids: [
          body([[9.6, 0], [8.6, 0.4], [6.5, 0.72], [3.5, 0.85], [0, 0.8], [-3.0, 0.6]]),
          box(3.6, 0.7, 10.5, 0, -0.05, -2.8),
          ...mirror(0.9, (x) => body([[0, 0.62], [-8.6, 0.62], [-9.6, 0.55]], 8, { x, y: -0.1 })),
          ...mirror(1.55, (x) => box(1.1, 1.15, 4.2, x, -0.3, 1.9)),
          body([[6.6, 0], [5.9, 0.33], [4.6, 0.45], [3.3, 0.38], [2.6, 0]], 6, { y: 0.7, sx: 0.85 }),
          ...wing({ x0: 1.8, z: 1.8, root: 6.0, y: 0.05, tipX: 6.5, tip: 1.5, sweep: 4.8, dihedral: -1, t: 0.3 }),
          ...wing({ x0: 1.5, z: -6.6, root: 2.8, y: -0.05, tipX: 4.1, tip: 1.1, sweep: 1.8, dihedral: 0, t: 0.12 }),
          ...fins({ x: 1.35, y0: 0.3, z0: -4.5, h: 3.0, root: 3.4, tip: 1.3, sweep: 2.6, t: 0.14, cant: 8 }),
        ],
        props: [],
      };
    case 'jetCanard':
      return {
        solids: [
          body([[7.8, 0], [7.0, 0.34], [5.5, 0.6], [2.0, 0.8], [-3.0, 0.78], [-6.5, 0.62], [-7.4, 0.58]]),
          body([[5.0, 0], [4.4, 0.3], [3.3, 0.4], [2.2, 0.3], [1.6, 0]], 6, { y: 0.68, sx: 0.85 }),
          box(1.4, 0.75, 3.4, 0, -0.85, 1.4),
          ...wing({ x0: 0.7, z: 0.9, root: 6.8, y: -0.25, tipX: 5.4, tip: 0.9, sweep: 5.4, dihedral: -1, t: 0.22 }),
          ...wing({ x0: 0.6, z: 4.4, root: 1.5, y: 0.2, tipX: 2.3, tip: 0.6, sweep: 1.1, dihedral: 4, t: 0.1 }),
          ...fins({ y0: 0.65, z0: -2.6, h: 2.6, root: 3.6, tip: 1.1, sweep: 2.9, t: 0.13 }),
        ],
        props: [],
      };
    case 'jetStealth':
      return {
        solids: [
          // 4 dilimli torna = elmas kesit (yanlarda keskin kenar)
          body([[9.5, 0], [7.5, 0.7], [4.0, 1.1], [0, 1.2], [-5.0, 1.1], [-8.8, 0.8], [-9.4, 0.72]], 4, { sx: 1.55, sy: 0.6 }),
          body([[6.2, 0], [5.5, 0.3], [4.3, 0.4], [3.0, 0.3], [2.4, 0]], 6, { y: 0.6, sx: 0.85 }),
          ...mirror(1.7, (x) => box(1.0, 1.0, 4.2, x, -0.25, 2.6)),
          ...wing({ x0: 1.5, z: 2.6, root: 7.4, y: 0, tipX: 6.8, tip: 1.3, sweep: 5.0, dihedral: -3, t: 0.24 }),
          ...wing({ x0: 1.3, z: -5.6, root: 3.1, y: 0, tipX: 3.8, tip: 1.2, sweep: 2.0, dihedral: 0, t: 0.12 }),
          ...fins({ x: 1.5, y0: 0.3, z0: -3.8, h: 2.6, root: 3.4, tip: 1.4, sweep: 2.2, t: 0.12, cant: 27 }),
        ],
        props: [],
      };
    case 'il2m3': {
      // Il-2M3 Şturmovik, üç görünüş çiziminden (79 piksel/m). Zırhlı, sivri burun; üstünde hava girişi ve yanlarda altı egzoz. İki kişilik uzun kapak, arkada nişancının 12,7 mm tüfeği. Geniş, sivrilen kanat, altında takım kaportaları; takım geriye toplanır, tekerleğin yarısı dışarıda kalır.
      const H = new JetHull([[2.54,0.38,0.291,-0.343,-0.051],[1.81,0.519,0.466,-0.657,-0.141],[1.11,0.568,0.633,-0.736,-0.106],[0.67,0.599,0.664,-0.785,-0.119],[-0.34,0.595,0.734,-0.694,-0.037],[-1.86,0.539,0.688,-0.557,0.016],[-2.88,0.506,0.633,-0.546,-0.004],[-4.14,0.506,0.582,-0.532,-0.02],[-5.85,0.338,0.544,-0.361,0.055],[-7.31,0.126,0.353,-0.097,0.11],[-8.45,0.013,0.101,0.076,0.088]] as JetSec[], 2.4, true, 2.2);
      const WR = [[0.42,-0.56,0.858,4.114,0.56],[0.55,-0.55,0.82,3.949,0.54],[1,-0.516,0.795,3.506,0.5],[2.1,-0.434,0.732,3.165,0.42],[4,-0.291,0.263,2.544,0.27],[5.5,-0.179,-0.154,1.962,0.16],[6.4,-0.111,-0.42,1.443,0.1],[7,-0.066,-0.724,0.76,0.05],[7.3,-0.044,-1.104,0.063,0.012]] as WingRow[];
      const TR = [[0.1,0.165,-5.471,2.848,0.148],[0.4,0.165,-5.559,2.697,0.14],[1,0.165,-5.977,2.19,0.126],[1.8,0.165,-6.547,1.392,0.106],[2.3,0.165,-6.927,0.632,0.094],[2.47,0.165,-7.243,0.063,0.09]] as WingRow[];
      return {
        solids: [
          H.geo(14, [true, true]),
          
          spinnerRows([[3.2,0],[3,0.14],[2.75,0.24],[2.56,0.29]], 0),
          ...stubRow(H, 6, 1.997, 0.2, 0.165, 0.04),
          tag(H.patch(1, -0.547, -2.673, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.344,0.208,0.734,0.36,0.587],[-0.597,0.33599999999999997,1.089,0.36,0.815]], glass: [[-0.597,0.33599999999999997,1.089,0.36,0.815],[-0.787,0.35,1.089,0.36,0.815],[-1.42,0.38,1.089,0.36,0.815],[-1.99,0.34,1.025,0.36,0.78],[-2.673,0.3,0.987,0.36,0.759]], aft: [[-2.633,0.276,0.977,0.36,0.759],[-2.813,0.18,0.957,0.36,0.759]], frames: [-0.597,-0.787,-1.382,-1.99,-2.496], posts: [[0.187,0.694,-0.344],[0.309,1.059,-0.597]], pilot: { z: -1.104, len: 1.35, h: 0.36, y: 0.54, w: 0.3 }, p: 3.4, rails: [1.2] }),
          mastRod(0.987, -1.927, 1.392, -1.927, 0.012),
          tag(rod(new THREE.Vector3(0, 1.392, -1.927), new THREE.Vector3(0, 1.899, -7.053), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.74, span: [3.8,6.7] }),
          ...rowFlap(WR, 0.6, 3.75, 0.76),
          
          ...[1, -1].flatMap((s) => [[2.67,0.85],[0.82,0.55]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          underPaint(body([[-1.059, 0.05], [-0.409, 0.27], [0.591, 0.3], [0.991, 0.1]], 10, { x: 1.75, y: -0.82, sy: 0.85, smooth: true })),
          underPaint(body([[-1.059, 0.05], [-0.409, 0.27], [0.591, 0.3], [0.991, 0.1]], 10, { x: -1.75, y: -0.82, sy: 0.85, smooth: true })),
          // Burun üstü hava girişi
          tag(new THREE.BoxGeometry(0.24, 0.07, 0.03).translate(0, 0.228, 2.466), 'dark'),
          tag(rod(new THREE.Vector3(0, 0.759, -2.686), new THREE.Vector3(0, 0.709, -3.509), 0.022, 6), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.4,2.2], name: 'elevator' }),
          ...hingedFin(H, [[0.354,-5.408],[0.544,-5.851],[1.873,-6.927],[2.025,-7.243]], [[-0.025,-7.686],[0.076,-8.446],[0.228,-8.319],[1.494,-7.939],[1.937,-7.686],[2.025,-7.306]], -7.243, 0.14, 0.05),
          ...fixedTailWheel(-7.977, -0.304, 0.21, 0.1, 0, -7.876),
        ],
        props: [{ z: 2.668, y: 0, r: 1.8, blades: 3 }],
        markZ: -3.4,
        markR: 0.38,
        soot: [[0.42,0.165,2.124,2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.32, -0.044, -1.136], kind: 'red' },
          { p: [-7.32, -0.044, -1.136], kind: 'green' },
          { p: [0, 0.076, -8.466], kind: 'white' },
        ],
      };
    }
    case 'il10': {
      // Il-10, üç görünüş silüetinden (52,6 piksel/m). Il-2 çizgisinde ama temiz ve kısa: zırhlı sivri burun, altı egzoz, iki kişilik kapak, arkada nişancı. Radyatörler gövde içinde, altta ağızlar. Takım geriye dönerek kanat içine girer, kapaklar kapanır.
      const H = new JetHull([[2.59,0.32,0.342,-0.191,0.055],[1.49,0.448,0.552,-0.532,-0.033],[0.54,0.54,0.57,-0.76,-0.148],[-0.41,0.54,0.57,-0.824,-0.183],[-1.74,0.54,0.53,-0.913,-0.249],[-2.31,0.515,0.513,-0.883,-0.241],[-4.59,0.38,0.166,-0.76,-0.334],[-5.36,0.299,0.094,-0.656,-0.311],[-6.69,0.144,-0.072,-0.475,-0.289],[-7.87,0.01,-0.304,-0.342,-0.325]] as JetSec[], 2.4, true, 2.2);
      const WR = [[0.42,-0.556,1.14,3.1,0.52],[0.5,-0.55,1.1,3,0.5],[2,-0.445,0.95,2.7,0.4],[4,-0.305,0.6,2,0.25],[6,-0.165,0.25,1.25,0.12],[6.5,-0.13,0.1,0.95,0.07],[6.7,-0.116,-0.25,0.3,0.015]] as WingRow[];
      const TR = [[0.08,0.152,-4.6,1.32,0.14],[0.2,0.152,-4.6,1.3,0.14],[1.2,0.152,-4.85,1,0.12],[2,0.152,-5.2,0.6,0.09],[2.3,0.152,-5.45,0.25,0.05]] as WingRow[];
      return {
        solids: [
          H.geo(14, [true, true]),
          
          spinnerRows([[3.2,0],[3,0.14],[2.8,0.23],[2.62,0.3]], 0),
          ...stubRow(H, 6, 1.679, 0.2, 0.095, 0.04),
          tag(H.patch(1, -0.894, -2.408, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.412,0.202,0.57,0.33,0.49],[-0.944,0.3264,0.894,0.33,0.694]], glass: [[-0.944,0.3264,0.894,0.33,0.694],[-1.268,0.34,0.894,0.33,0.694],[-2.218,0.34,0.856,0.33,0.673],[-2.408,0.28,0.456,0.33,0.453]], aft: [[-2.368,0.258,0.446,0.33,0.453],[-2.548,0.168,0.426,0.33,0.453]], frames: [-0.944,-1.553,-1.933], posts: [[0.182,0.53,-0.412],[0.3,0.864,-0.944]], pilot: { z: -1.173, len: 1.35, h: 0.36, y: 0.51, w: 0.3 }, p: 3, rails: [1.2] }),
          
          
          ...planWing(WR, { xh: 0.74, span: [3.6,6.2] }),
          ...rowFlap(WR, 0.6, 3.55, 0.76),
          
          ...[1, -1].flatMap((s) => [[2.3,0.45],[2.5,0.3]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          tag(new THREE.BoxGeometry(0.5, 0.06, 0.03).translate(0, -0.92, 0.729), 'dark'),
          tag(rod(new THREE.Vector3(0, 0.437, -2.408), new THREE.Vector3(0, 0.76, -3.112), 0.022, 6), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.2,2.1], name: 'elevator' }),
          ...hingedFin(H, [[0,-4.975],[0.095,-5.355],[1.426,-6.401],[1.521,-6.971]], [[-0.418,-7.446],[-0.342,-7.865],[0.856,-7.541],[1.331,-7.256],[1.521,-7.028]], -7.009, 0.13, 0.05),
          ...retractTailWheel(-6.23, -0.703, 0.15, 0.08, -0.475, -6.021),
        ],
        props: [{ z: 2.72, y: 0, r: 1.75, blades: 3 }],
        markZ: -3.1,
        markR: 0.36,
        soot: [[0.42,0.095,2.05,2.8]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [6.72, -0.116, -0.4], kind: 'red' },
          { p: [-6.72, -0.116, -0.4], kind: 'green' },
          { p: [0, -0.342, -7.885], kind: 'white' },
        ],
      };
    }
    case 'ju87d': {
      // Ju 87 D Stuka, üç görünüş çiziminden (81 piksel/m; kanat D sürümünün 15 m açıklığına göre). Ters martı kanat, sabit takım ve teker tulumları, çene radyatörü, uzun çerçeveli kapak ve arkada nişancının tüfeği. Yatay kuyruk altından destekli. Kanat altında açılan pike frenleri.
      const H = new JetHull([[2.32,0.34,0.309,-0.31,-0.025],[1.95,0.5,0.393,-0.494,-0.086],[1.4,0.5,0.518,-0.597,-0.084],[0.96,0.5,0.577,-0.679,-0.101],[0.22,0.46,0.68,-0.765,-0.1],[-0.21,0.447,0.741,-0.781,-0.081],[-0.77,0.431,0.736,-0.802,-0.094],[-2.86,0.37,0.716,-0.642,-0.017],[-4.22,0.28,0.527,-0.432,0.009],[-5.46,0.193,0.494,-0.308,0.061],[-6.69,0.108,0.346,-0.185,0.059],[-7.99,0.02,0.123,0.062,0.09]] as JetSec[], 2.6, true, 2.3);
      const WR = [[0.6,-0.38,0.222,3.358,0.54],[1.5,-0.6,0.198,3.025,0.5],[3.13,-0.37,0.074,2.691,0.36],[5.304,-0.037,-0.049,1.951,0.22],[6.935,0.213,-0.173,1.148,0.13],[7.315,0.272,-0.272,0.74,0.08],[7.37,0.28,-0.457,0.494,0.02]] as WingRow[];
      const TR = [[0.08,0.593,-6.383,1.024,0.13],[0.15,0.593,-6.383,1.024,0.13],[2.3,0.593,-6.383,1.024,0.13],[2.42,0.593,-6.568,0.679,0.13],[2.45,0.593,-6.753,0.247,0.13]] as WingRow[];
      return {
        solids: [
          H.geo(14, [true, true]),
          
          spinnerRows([[3,0],[2.85,0.18],[2.6,0.33],[2.35,0.38]], 0),
          ...stubRow(H, 6, 2.136, 0.21, -0.16, 0.045),
          tag(H.patch(1, -0.469, -2.864, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.21,0.185,0.802,0.43,0.656],[-0.519,0.2976,1.086,0.43,0.845]], glass: [[-0.519,0.2976,1.086,0.43,0.845],[-0.765,0.31,1.086,0.43,0.845],[-2,0.33,1.086,0.43,0.845],[-2.617,0.32,1.086,0.43,0.845],[-2.864,0.18,0.704,0.43,0.635]], aft: [[-2.824,0.166,0.694,0.43,0.635],[-3.004,0.108,0.674,0.43,0.635]], frames: [-0.519,-1.074,-1.383,-1.691,-2.062,-2.617], posts: [[0.167,0.762,-0.21],[0.274,1.056,-0.519]], pilot: { z: -1.074, len: 1.35, h: 0.36, y: 0.61, w: 0.3 }, p: 3.2, rails: [1.2,0.5] }),
          mastRod(1.049, -1.84, 1.914, -1.84, 0.018),
          tag(rod(new THREE.Vector3(0, 1.914, -1.84), new THREE.Vector3(0, 1.951, -7.37), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.8, span: [4.3478260869565215,7.065217391304348] }),
          ...rowFlap(WR, 0.6, 4.293478260869565, 0.78),
          
          ...[1, -1].flatMap((s) => [[2.45,0.1]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          // Çene radyatörü
          underPaint(new JetHull([[1.951, 0.36, -0.4, -0.72, -0.56], [1.765, 0.42, -0.4, -0.92, -0.68], [0.988, 0.42, -0.5, -0.92, -0.72], [0.654, 0.3, -0.6, -0.72, -0.66]], 3.2, false).geo(10)),
          tag(new JetHull([[1.951, 0.32, -0.45, -0.68, -0.56], [1.642, 0.3, -0.46, -0.66, -0.56]], 2.6, false).geo(8), 'dark'),
          radFace(new JetHull([[1.951, 0.32, -0.45, -0.68, -0.56], [1.642, 0.3, -0.46, -0.66, -0.56]], 2.6, false).disc(1.642, 1, 8), 0, 0.08),
          // Sabit takım: üst kaporta, tulum, tekerlek; kuyruk destekleri; nişancı tüfeği
          ...[1, -1].flatMap((s) => [
            new JetHull([[0.654, 0.03, -1.92, -1.99, -1.96], [0.407, 0.16, -1.6, -2.1, -1.85], [-0.148, 0.2, -1.45, -2.1, -1.78], [-0.765, 0.12, -1.7, -1.95, -1.82], [-1.012, 0.02, -1.8, -1.86, -1.83]], 2.3, false).geo(10).translate(s * 1.46, 0, 0),
            legFairing(s * 1.46, [[0.222, -0.72], [-0.519, -0.72], [-0.765, -1.8], [0.407, -1.8]]).translate(-s * 1.46, 0, 0).scale(4, 1, 1).translate(s * 1.46, 0, 0),
            ...wheelParts(0.4, 0.18, s * 1.46, -1.91, 0.136).map((g) => tag(g, 'dark')),
            tag(rod(new THREE.Vector3(s * 0.08, -0.123, -6.321), new THREE.Vector3(s * 1.0, 0.568, -6.691), 0.016, 4), 'dark'),
            ...joint(s > 0 ? 'airbrakeL' : 'airbrakeR', [s * 3.4 * 1.0869565217391304, -0.453, 0.2], [tag(new THREE.BoxGeometry(1.5, 0.02, 0.22).translate(s * 3.4 * 1.0869565217391304, -0.453, 0.09), 'dark')], false, [s, 0, 0]),
          ]),
          tag(rod(new THREE.Vector3(0, 0.704, -2.864), new THREE.Vector3(0, 0.864, -3.481), 0.016, 5), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.15,2.3], name: 'elevator' }),
          ...hingedFin(H, [[0.247,-5.704],[0.617,-5.889],[0.716,-6.136],[1.914,-6.753],[1.951,-7.309]], [[-0.247,-6.691],[0.062,-7.988],[0.123,-8.025],[1.605,-7.988],[1.914,-7.864],[1.938,-7.432]], -7.37, 0.16, 0.08),
          ...fixedTailWheel(-7.185, -0.531, 0.14, 0.08, -0.247, -7.037),
        ],
        props: [{ z: 2.444, y: 0, r: 1.7, blades: 3 }],
        // Haç arka kabinle kuyruğun ortasında (kodlar iki yanında); eskiden kabinin hemen altındaydı
        markZ: -4.2,
        markR: 0.42,
        soot: [[0.5,-0.16,1.6,2.6]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.39, 0.28, -0.704], kind: 'red' },
          { p: [-7.39, 0.28, -0.704], kind: 'green' },
          { p: [0, 0.123, -8.045], kind: 'white' },
        ],
      };
    }
    case 'sb2c': {
      // SB2C-3 Helldiver, üç görünüş çiziminden (70 piksel/m). Kalın gövde, büyük dikey kuyruk, uzun çerçeveli kapak ve dört palalı pervane. Geniş kanat, delikli pike flapları, kanatta iki 20 mm top. Takım dışa değil içe toplanır.
      const H = new JetHull([[2.24,0.661,0.643,-0.787,-0.129],[1.31,0.74,0.786,-0.909,-0.129],[-0.11,0.67,0.929,-0.929,-0.074],[-2.26,0.647,0.929,-0.929,-0.074],[-4.11,0.548,0.929,-0.743,0.026],[-5.11,0.319,1.071,-0.566,0.187],[-5.61,0.215,1.213,-0.462,0.308],[-6.11,0.157,1.023,-0.358,0.278],[-6.54,0.106,0.858,-0.243,0.263],[-7.19,0.03,0.571,-0.071,0.224]] as JetSec[], 2.35, true, 2.1);
      const WR = [[0.6,-0.652,-0.086,3.814,0.62],[0.8,-0.62,-0.143,3.614,0.6],[2.5,-0.348,-0.186,3.071,0.46],[4.5,-0.028,-0.214,2.4,0.3],[6,0.212,-0.214,1.972,0.2],[7,0.372,-0.214,1.5,0.11],[7.35,0.428,-0.286,1.043,0.06],[7.57,0.463,-0.757,0.143,0.012]] as WingRow[];
      const TR = [[0.1,0.786,-5.329,2.385,0.138],[0.3,0.786,-5.357,2.329,0.134],[1.3,0.786,-5.857,1.786,0.115],[2.4,0.786,-6.257,1.286,0.093],[2.75,0.786,-6.571,0.686,0.087],[2.88,0.786,-6.829,0.142,0.084]] as WingRow[];
      return {
        solids: [
          H.geo(16, [false, true]),
          tag(H.disc(2.24, 1, 16).translate(0, 0, -0.1), 'dark'),
          tag(new JetHull([[2.24, 0.611, 0.593, -0.737, -0.129], [2.14, 0.601, 0.583, -0.727, -0.129]], 2.2, false).geo(16), 'dark'),
          // Motor yüzü ve silindirler
          new THREE.CylinderGeometry(0.399, 0.399, 0.1, sg(10)).rotateX(Math.PI / 2).translate(0, -0.072, 2.14),
          ...crudeCyl(Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const r = 0.502;
            return tag(new THREE.BoxGeometry(0.1, 0.1, 0.1).rotateZ(a).translate(Math.cos(a) * r, -0.072 + Math.sin(a) * r, 2.15), 'dark');
          })),
          spinnerRows([[3,0],[2.86,0.12],[2.6,0.16],[2.32,0.17]], 0),
          ...stubRow(H, 3, 0.957, 0.18, -0.25, 0.055),
          tag(H.patch(1, -0.493, -4.329, Math.PI / 2 - 0.68, Math.PI / 2 + 0.68, 0.006), 'dark'),
          ...jetCanopy({ screen: [[-0.114,0.179,0.929,0.58,0.794],[-0.543,0.288,1.214,0.58,0.983]], glass: [[-0.543,0.288,1.214,0.58,0.983],[-0.757,0.3,1.214,0.58,0.983],[-2.971,0.32,1.214,0.58,0.983],[-4.114,0.3,1.214,0.58,0.983],[-4.329,0.2,1.071,0.58,0.904]], aft: [[-4.289,0.184,1.061,0.58,0.904],[-4.469,0.12,1.041,0.58,0.904]], frames: [-0.543,-1.257,-2.614,-3.043,-3.543,-4.043], posts: [[0.161,0.889,-0.114],[0.265,1.184,-0.543]], pilot: { z: -0.971, len: 1.35, h: 0.36, y: 0.76, w: 0.3 }, p: 3.2, rails: [1.2] }),
          mastRod(0.886, 0.529, 1.743, 0.529, 0.012),
          tag(rod(new THREE.Vector3(0, 1.743, 0.529), new THREE.Vector3(0, 2.857, -7.043), 0.004, 3), 'dark'),
          ...planWing(WR, { xh: 0.78, span: [4.7,7] }),
          ...rowFlap(WR, 0.7, 2.4, 0.74),
          
          ...[1, -1].flatMap((s) => [[2.6,0.3]].map(([x, l]: number[]) => {
            const q = rowAt(WR, x);
            return tag(rod(new THREE.Vector3(s * x, q[1] + 0.01, q[2] - 0.06), new THREE.Vector3(s * x, q[1] + 0.01, q[2] + l), 0.02, 5), 'dark');
          })),
          ...rowBrake(WR, 2.45, 4.65, 0.74),
          tag(rod(new THREE.Vector3(0.05, 1.214, -4.329), new THREE.Vector3(0.05, 1.314, -5.043), 0.014, 5), 'dark'),
          tag(rod(new THREE.Vector3(-0.05, 1.214, -4.329), new THREE.Vector3(-0.05, 1.314, -5.043), 0.014, 5), 'dark'),
          ...planWing(TR, { xh: 0.6, span: [0.3,2.6], name: 'elevator' }),
          ...hingedFin(H, [[0.643,-5.043],[1.071,-5.257],[1.214,-5.614],[2.714,-6.543],[2.957,-7.114]], [[-0.071,-7.043],[0.571,-7.971],[1.571,-8.157],[2.571,-7.829],[2.957,-7.186]], -7.143, 0.15, 0.06),
          ...fixedTailWheel(-6.729, -0.571, 0.11, 0.07, -0.257, -6.543),
        ],
        props: [{ z: 2.486, y: 0, r: 1.85, blades: 4 }],
        markZ: -3.2,
        markR: 0.42,
        soot: [[0.7,-0.25,1.1,2.4]],
        ownMast: true,
        flushGuns: true,
        lights: [
          { p: [7.59, 0.463, -0.829], kind: 'red' },
          { p: [-7.59, 0.463, -0.829], kind: 'green' },
          { p: [0, 1.571, -8.177], kind: 'white' },
        ],
      };
    }
    default:
      return defineModel('spitfire');
  }
}

type Part = 'body' | 'glass' | 'dark' | 'pilot';

/** Parça türüne göre ayrı malzemeyle çizilir (cam kanopi, koyu pervane göbeği/hava alığı/egzoz, pilot). */
function partOf(g: Geo): Part {
  return (g.userData.part as Part | undefined) ?? 'body';
}

/** Pişmiş atlası olan modelde kodla kurulan boyalı parça: bütün UV'ler atlasın boş köşesinde (doku etkisiz). */
function blankUv(g: Geo): void {
  g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(g.getAttribute('position').count * 2).fill(0.001), 2));
}

/** Yalnız konum ve normal (indekssiz); uv istenirse o da (Blender'da dokulanmış model). Normali olmayan parça (düşük
 * ayrıntıda kutu kanat) yüz normali alır. */
function cleanGeo(g: Geo, uv = false): Geo {
  const n = g.index ? g.toNonIndexed() : g;
  if (!n.getAttribute('normal')) n.computeVertexNormals();
  const c = new THREE.BufferGeometry();
  c.setAttribute('position', n.getAttribute('position'));
  c.setAttribute('normal', n.getAttribute('normal'));
  if (uv) c.setAttribute('uv', n.getAttribute('uv'));
  return c;
}

/** Parçaları birleştirir; her parça kendi normalini taşır (dönel gövde ve profil pürüzsüz, kutu köşeli). Bütün
 * parçalarda uv varsa korunur. */
function merge(list: Geo[]): Geo {
  const uv = list.length > 0 && list.every((g) => !!g.getAttribute('uv'));
  const m = mergeGeometries(list.map((g) => cleanGeo(g, uv)), false);
  if (!m) throw new Error('model birleştirilemedi');
  m.computeBoundingSphere();
  return m;
}

/** Eklemin birleşmiş ağları (gövde rengi, cam, küçük parçalar). */
interface JointModel {
  name: string; pivot: THREE.Vector3; big: boolean; axis: THREE.Vector3 | null; solid: Geo | null; glass: Geo | null; detail: Geo | null;
  /** Blender modelinde uzak görünüş için seyreltilmiş boyalı geometri (aynı UV). */
  solidLod?: Geo | null;
}

interface CachedModel {
  solid: Geo;
  /** Blender modelinde uzak görünüş için seyreltilmiş gövde (aynı UV ve doku; düzlemsel seyreltme, üçgenin %20–40'ı). */
  solidLod?: Geo | null;
  glass: Geo | null;
  /** Küçük parçalar tek ağda (koyu metal, pilot, seyir lambaları). */
  detail: Geo | null;
  /** Yıldız motor yüzleri (ayrıntılı model): ayrı ağ, uçak ekranda büyükken çizilir (AircraftModel near, parkedParts yakın). */
  engines: Geo | null;
  /** Hareketli parçalar (pervaneler dahil). */
  joints: JointModel[];
  /** Bütün pervane diskleri. */
  disc: Geo | null;
  /** Pervane uç işaretinin rengi (disk dokusu; uç işaretsiz pervanede null). */
  propTip: number | null;
  /** Kaplama malzemesi (boya, doku, armalar; model başına). */
  skin: THREE.Material;
  gear: Geo | null;
  props: PropDef[];
  emitters: THREE.Vector3[];
  lights: NonNullable<ModelDef['lights']>;
  length: number;
  radius: number;
  probe: Probe;
  /** Yalnız gövde yüzeyleri (tel, cam, pilot, küçük koyu parçalar ve eklemler yok): arma yeri ölçümü. */
  bodyProbe: Probe;
  bb: THREE.Box3;
  /** İniş takımının tekerlekleri ve bacak uçları (yere oturtma). */
  gearRec: GearRec;
  /** Gövdeye uzatılan kapak köşeleri, eklem adıyla (fitDoors; pişirilmiş kapağa da uygulanır). */
  doorFix: Map<string, number[]>;
}

const geoCache = new Map<string, CachedModel>();
const _ray = new THREE.Raycaster();
const _o = new THREE.Vector3();
const _dn = new THREE.Vector3();

/**
 * Dikey yoklamanın ızgarası: xz düzleminde hücre başına, izdüşümü hücreye değen üçgenler. Eskiden her dikey ışın bütün üçgenlere
 * bakıyordu: kanat veteri ~150 ışın, roketli ya da bombalı uçağın askı yerleri model başına 0,6 sn sürüyor, uçak ilk kez
 * çizildiğinde oyun donuyordu (2026-12-13).
 */
interface ProbeGrid { x0: number; z0: number; cs: number; nx: number; nz: number; cells: number[][]; pos: THREE.BufferAttribute | THREE.InterleavedBufferAttribute; index: THREE.BufferAttribute | null }
const _pa = new THREE.Vector3();
const _pb = new THREE.Vector3();
const _pc = new THREE.Vector3();

/** Model geometrisi üzerinde ışın yoklaması (arma, iniş takımı, egzoz, askı yerleşimi için). */
export class Probe {
  private readonly mesh: THREE.Mesh;
  private grid: ProbeGrid | null = null;
  constructor(g: Geo) {
    this.mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
  }
  private vertex(G: ProbeGrid, t: number, k: number, v: THREE.Vector3): THREE.Vector3 {
    const i = G.index ? G.index.getX(t * 3 + k) : t * 3 + k;
    return v.fromBufferAttribute(G.pos, i);
  }
  private buildGrid(): ProbeGrid {
    const g = this.mesh.geometry as Geo;
    const pos = g.getAttribute('position');
    const index = g.index;
    const n = (index ? index.count : pos.count) / 3;
    const G: ProbeGrid = { x0: 0, z0: 0, cs: 1, nx: 0, nz: 0, cells: [], pos, index };
    let x0 = Infinity;
    let x1 = -Infinity;
    let z0 = Infinity;
    let z1 = -Infinity;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      x0 = Math.min(x0, x);
      x1 = Math.max(x1, x);
      z0 = Math.min(z0, z);
      z1 = Math.max(z1, z);
    }
    if (!(x1 >= x0)) return G;
    G.cs = Math.max(0.04, Math.max(x1 - x0, z1 - z0) / 96);
    G.x0 = x0;
    G.z0 = z0;
    G.nx = Math.floor((x1 - x0) / G.cs) + 1;
    G.nz = Math.floor((z1 - z0) / G.cs) + 1;
    G.cells = Array.from({ length: G.nx * G.nz }, () => []);
    for (let t = 0; t < n; t++) {
      const a = this.vertex(G, t, 0, _pa);
      const b = this.vertex(G, t, 1, _pb);
      const c = this.vertex(G, t, 2, _pc);
      // Dik üçgen (xz izdüşümü çizgi): dikey ışın ona değmez
      if ((b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z) === 0) continue;
      const i0 = Math.floor((Math.min(a.x, b.x, c.x) - x0) / G.cs);
      const i1 = Math.floor((Math.max(a.x, b.x, c.x) - x0) / G.cs);
      const j0 = Math.floor((Math.min(a.z, b.z, c.z) - z0) / G.cs);
      const j1 = Math.floor((Math.max(a.z, b.z, c.z) - z0) / G.cs);
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) G.cells[i + j * G.nx].push(t);
    }
    return G;
  }
  /** (x, z) noktasında yukarıdan / aşağıdan ilk yüzey (ışın y = ±40'tan). */
  vertical(x: number, z: number, fromTop: boolean): THREE.Intersection | null {
    const G = (this.grid ??= this.buildGrid());
    const i = Math.floor((x - G.x0) / G.cs);
    const j = Math.floor((z - G.z0) / G.cs);
    if (i < 0 || j < 0 || i >= G.nx || j >= G.nz) return null;
    let best = -1;
    let by = fromTop ? -Infinity : Infinity;
    for (const t of G.cells[i + j * G.nx]) {
      const a = this.vertex(G, t, 0, _pa);
      const b = this.vertex(G, t, 1, _pb);
      const c = this.vertex(G, t, 2, _pc);
      const d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z);
      const l1 = ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / d;
      const l2 = ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / d;
      const l3 = 1 - l1 - l2;
      if (l1 < 0 || l2 < 0 || l3 < 0) continue;
      const y = l1 * a.y + l2 * b.y + l3 * c.y;
      if (y > 40 || y < -40) continue;
      if (fromTop ? y > by : y < by) {
        by = y;
        best = t;
      }
    }
    if (best < 0) return null;
    const a = this.vertex(G, best, 0, _pa);
    const b = this.vertex(G, best, 1, _pb);
    const c = this.vertex(G, best, 2, _pc);
    const normal = THREE.Triangle.getNormal(a, b, c, new THREE.Vector3());
    return { distance: fromTop ? 40 - by : by + 40, point: new THREE.Vector3(x, by, z), face: { a: 0, b: 0, c: 0, normal, materialIndex: 0 }, faceIndex: best, object: this.mesh };
  }
  /** (x, z) dikeyindeki bütün yüzeylerin y'si, aşağıdan yukarı (takımı gövdeye oturtmak için). */
  column(x: number, z: number): number[] {
    const G = (this.grid ??= this.buildGrid());
    const i = Math.floor((x - G.x0) / G.cs);
    const j = Math.floor((z - G.z0) / G.cs);
    if (i < 0 || j < 0 || i >= G.nx || j >= G.nz) return [];
    const ys: number[] = [];
    for (const t of G.cells[i + j * G.nx]) {
      const a = this.vertex(G, t, 0, _pa);
      const b = this.vertex(G, t, 1, _pb);
      const c = this.vertex(G, t, 2, _pc);
      const d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z);
      const l1 = ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / d;
      const l2 = ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / d;
      const l3 = 1 - l1 - l2;
      if (l1 < 0 || l2 < 0 || l3 < 0) continue;
      ys.push(l1 * a.y + l2 * b.y + l3 * c.y);
    }
    return ys.sort((p, q) => p - q);
  }
  /** Izgarasız yoklama: deneme için (vertical ile aynı sonucu vermeli). */
  verticalSlow(x: number, z: number, fromTop: boolean): THREE.Intersection | null {
    _o.set(x, fromTop ? 40 : -40, z);
    _dn.set(0, fromTop ? -1 : 1, 0);
    _ray.set(_o, _dn);
    return _ray.intersectObject(this.mesh, false)[0] ?? null;
  }
  /** (y, z) noktasında sağ yandan ilk yüzey. */
  side(y: number, z: number): THREE.Intersection | null {
    _o.set(40, y, z);
    _dn.set(-1, 0, 0);
    _ray.set(_o, _dn);
    return _ray.intersectObject(this.mesh, false)[0] ?? null;
  }
  /**
   * (y, z) noktasında gövdenin sağ yan yüzü: sağdan atılan ışının eksene en yakın, x > 0,2 olan kesişimi (öndeki motor
   * naseli ya da kanat atlanır; gövdenin içine uzanan dikey kuyruk kökü gibi ince iç parçalar sayılmaz).
   */
  hull(y: number, z: number): THREE.Intersection | null {
    _o.set(40, y, z);
    _dn.set(-1, 0, 0);
    _ray.set(_o, _dn);
    let best: THREE.Intersection | null = null;
    for (const h of _ray.intersectObject(this.mesh, false)) if (h.point.x > 0.2) best = h;
    return best;
  }
  /** (x0, y, z) noktasından x yönünde (dir ±1) ilk yüzey. */
  across(x0: number, y: number, z: number, dir: number): THREE.Intersection | null {
    _o.set(x0, y, z);
    _dn.set(dir, 0, 0);
    _ray.set(_o, _dn);
    return _ray.intersectObject(this.mesh, false)[0] ?? null;
  }
  /** x açıklığında kanadın veteri: [ön kenar z, arka kenar z] (en uzun kesintisiz parça). */
  chord(x: number, zMax: number, zMin: number): [number, number] | null {
    let best: [number, number] | null = null;
    let cur: [number, number] | null = null;
    for (let z = zMax; z >= zMin; z -= 0.08) {
      const hit = this.vertical(x, z, true);
      if (hit) {
        if (!cur) cur = [z, z];
        else cur[1] = z;
      } else if (cur) {
        if (!best || cur[0] - cur[1] > best[0] - best[1]) best = cur;
        cur = null;
      }
    }
    if (cur && (!best || cur[0] - cur[1] > best[0] - best[1])) best = cur;
    return best && best[0] - best[1] > 0.4 ? best : null;
  }
}

function specOfModel(kind: string): AircraftSpec | undefined {
  return SPEC_LIST.find((s) => s.model === kind);
}

/** a'dan b'ye ince silindir (anten, tel, namlu, pitot). */
function rod(a: THREE.Vector3, b: THREE.Vector3, r: number, seg = 5): Geo {
  const d = b.clone().sub(a);
  const g = new THREE.CylinderGeometry(r, r, d.length(), sg(seg));
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()));
  const m = a.clone().add(b).multiplyScalar(0.5);
  g.translate(m.x, m.y, m.z);
  return g;
}

/** Arma yerleri: kanat üstü (alt yüzde de çizilir), gövde yanları, ortadaki dikey kuyruğun iki yüzü. */
function markSpots(probe: Probe, body: Probe, bb: THREE.Box3, fins: FinRec[], def: ModelDef): (MarkSpot & { fin?: boolean })[] {
  const { markZ, markY, markR } = def;
  const out: (MarkSpot & { fin?: boolean })[] = [];
  const half = bb.max.x;
  const x = half * 0.68;
  const ch = probe.chord(x, bb.max.z, bb.min.z);
  if (ch) {
    const z = (ch[0] + ch[1]) / 2;
    const hit = probe.vertical(x, z, true);
    if (hit && hit.face) {
      const r = Math.min((ch[0] - ch[1]) * 0.36, half * 0.11);
      // Kanat yüzeyine (dihedral eğimine) oturt; yön: armanın "üstü" buruna baksın
      const fn = hit.face.normal.clone();
      if (fn.y < 0) fn.negate();
      for (const s of [1, -1]) {
        out.push({
          p: new THREE.Vector3(hit.point.x * s, hit.point.y, hit.point.z), n: new THREE.Vector3(fn.x * s, fn.y, fn.z),
          t: new THREE.Vector3(-1, 0, 0), r, fuselage: false,
        });
      }
    }
  }
  // Gövde yanı: arka gövdede. Yükseklik ve yan yüzey yalnız gövde yüzeylerinden ölçülür: ortadan geçen anten teli, cam ya
  // da yandaki motor naseli ölçümü şaşırtmasın (eskiden yukarıdan atılan ışın tele çarpıyor, arma yukarı kayıyor ya da
  // hiç konmuyordu). Kiriş armasında (markY) kirişin dış yüzü, gövdede gövdenin kendi yüzü alınır.
  const zf = markZ ?? bb.min.z * 0.42;
  const sideAt = (y: number) => (markY !== undefined ? body.side(y, zf) : body.hull(y, zf));
  // Önce gövdenin o z'deki yüksekliği, sonra ortasında yan yüzey (arka gövdesi yukarı kalkan jette eksen gövdenin altında kalır)
  const top = body.vertical(0.02, zf, true);
  const bot = body.vertical(0.02, zf, false);
  const hgt = top && bot ? top.point.y - bot.point.y : 1;
  const yc = markY ?? (top && bot ? (top.point.y + bot.point.y) / 2 : 0.05);
  const hit = def.noFuselageMark ? null : sideAt(yc);
  if (hit && hit.face && hit.point.x > 0.2) {
    const r = markR ?? (markY !== undefined ? 0.2 : Math.min(hgt * 0.3, 0.75));
    {
      for (const s of [1, -1]) {
        out.push({
          p: new THREE.Vector3(hit.point.x * s, hit.point.y, hit.point.z), n: new THREE.Vector3(s, 0, 0),
          t: new THREE.Vector3(0, 0, -s), r, fuselage: true,
        });
      }
    }
  }
  // Dikey kuyruk (tek, ortada): yarı yükseklikte, iki yüz; yön burna doğru (kuyruk bayrağı önden başlar)
  const f = fins.find((q) => Math.abs(q.x) < 0.3);
  if (f) {
    const y = def.finMarkY ?? f.yRoot + (f.yTop - f.yRoot) * 0.5;
    const hit = probe.across(3, y, f.zMid, -1);
    if (hit && Math.abs(hit.point.x) < 0.5) {
      const r = Math.min((f.yTop - f.yRoot) * 0.3, f.chordMid * 0.3);
      for (const s of [1, -1]) {
        out.push({
          p: new THREE.Vector3(hit.point.x * s, hit.point.y, hit.point.z), n: new THREE.Vector3(s, 0, 0),
          t: new THREE.Vector3(0, 0, 1), r, fuselage: true, fin: true,
        });
      }
    }
  }
  return out;
}

/** Katlanır iniş takımı: ana bacaklar kanat altında, kuyruk ya da burun tekerleği. */
/** İniş takımı katlanarak açılıp kapanan (eklemli) modeller; diğerlerinde takım görünür ya da gizli. */
const FOLDING_GEAR = new Set(['mig15', 'mig15ddr']);

/**
 * Hava frenleri (MiG-15): arka gövdenin iki yanında, gövde yüzeyine oturan dikdörtgen kapaklar; ön kenarından
 * menteşeli (dikey eksen), dışa 55° açılır. Eklemler airbrakeL (+x) ve airbrakeR.
 */
function airbrakes(): Geo[] {
  const { zf, len, h, y } = MIG_BRAKE;
  return [1, -1].flatMap((s) => {
    const r = migRadius(zf);
    const x = s * (Math.sqrt(Math.max(r * r - ((y - 0) / MIG_SY) ** 2, 0.01)) + 0.02);
    return joint(s > 0 ? 'airbrakeL' : 'airbrakeR', [x, y, zf], [brakeShell(s, zf, zf - len, y - h / 2, y + h / 2, 0.012, 0.012 - 0.022)], false, [0, 1, 0]);
  });
}

/**
 * F4F-4'ün Grumman takımı (çizim ve fotoğraflardan): bacak tekerin iç yanından gövdenin yanına, teker yuvasının üstüne
 * çıkar; üst yarısı kalın amortisör, alt yarısı krom piston. Bacağın ortasından arkaya çapraz destek, aks ve bacağın
 * ortasından karın ortasına iki kol (önden bakınca A). Toplanınca teker yukarı ve içe, gövdenin yanındaki yuvaya döner;
 * menteşe karnın altında, ekseni boyuna.
 */
function f4fGear(): Geo[] {
  const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const out: Geo[] = [];
  for (const s of [1, -1]) {
    const RW = 0.333, TW = 0.16;
    const wheel = v(s * 1.0, -1.408, 0.533);
    const foot = v(s * 0.9, -1.408, 0.533);
    const top = v(s * 0.69, -0.26, 0.45);
    const at = (k: number) => foot.clone().lerp(top, k);
    // Destek uçları gövdeye otursun (yanda ve karında 4 cm boşluktaydı)
    const belly = seatEnd(v(s * 0.12, -0.9, 0.47), foot);
    const flank = seatEnd(v(s * 0.66, -0.47, 0.1), at(0.55));
    notePoint(top, 'leg');
    notePoint(flank, 'stay');
    notePoint(belly, 'stay');
    const parts: Geo[] = [
      gearShade(rod(top, at(0.45), 0.05, 8), 'paint'),
      gearShade(rod(at(0.5), foot, 0.034, 8), 'chrome'),
      ...(DETAIL ? [gearShade(rod(at(0.44), at(0.49), 0.057, 6), 'paint')] : []),
      rod(foot, wheel, 0.03, 6),
      // Makas bağlantısı pistonun önünde
      ...(DETAIL ? [rod(at(0.47).add(v(0, 0, 0.07)), at(0.27).add(v(0, 0, 0.1)), 0.012, 4), rod(at(0.27).add(v(0, 0, 0.1)), at(0.06).add(v(0, 0, 0.05)), 0.012, 4)].map((g) => gearShade(g, 'paint')) : []),
      gearShade(rod(at(0.55), flank, 0.022, 5), 'paint'),
      gearShade(rod(foot.clone().add(v(-s * 0.02, 0.03, 0)), belly, 0.024, 5), 'paint'),
      gearShade(rod(at(0.55), belly.clone().add(v(0, 0, 0.03)), 0.022, 5), 'paint'),
      ...wheelParts(RW, TW, wheel.x, wheel.y, wheel.z),
    ];
    out.push(...joint(s > 0 ? 'takimL' : 'takimR', [s * 0.32, -1.11, 0.47], parts.map((g) => tag(g, 'dark')), false, [0, 0, -1]));
  }
  return out;
}

function landingGear(probe: Probe, bb: THREE.Box3, spec: AircraftSpec | undefined, kind: string): Geo[] {
  if (!spec || kind === 'ju87b' || kind === 'ju87d' || kind === 'd3a' || kind === 'ki51' || kind === 'hs123') return [];
  if (kind === 'bf109e' || kind === 'bf109f' || kind === 'bf109g') return propGear({
    top: [0.52, -0.4, 0.75], axle: [1.02, -1.42, 0.92], rw: 0.33, tw: 0.15, dx: 0.08, out: true,
    door: { pts: [[0.92, -0.5], [0.62, -0.5], [0.72, -1.2], [1.16, -1.2]] },
    stays: [{ k: 0.45, to: [0.5, -0.42, 0.25] }],
  });
  if (kind === 'p51d') return propGear({
    top: [1.72, -0.72, 0.28], axle: [1.82, -1.64, 0.29], rw: 0.36, tw: 0.17, dx: 0.1,
    door: { pts: [[0.62, -0.76], [-0.04, -0.76], [0.0, -1.42], [0.6, -1.42]] },
    stays: [{ k: 0.45, to: [1.25, -0.72, 0.1] }],
  });
  if (kind === 'fw190') return propGear({
    top: [2.25, -0.62, 0.55], axle: [1.85, -1.8, 0.7], rw: 0.33, tw: 0.2, dx: 0.1,
    door: { pts: [[0.95, -0.72], [0.28, -0.72], [0.34, -1.38], [0.98, -1.5]] },
    stays: [{ k: 0.42, to: [1.65, -0.68, 0.45] }],
  });
  if (kind === 'typhoon') return propGear({
    top: [2.08, -0.72, 1.05], axle: [2.1, -2.035, 1.2], rw: 0.44, tw: 0.22, dx: 0.12,
    door: { pts: [[1.7999999999999998, -0.78], [0.8999999999999999, -0.78], [0.8799999999999999, -1.8350000000000002], [1.8199999999999998, -1.935]] },
    stays: [{ k: 0.45, to: [1.55, -0.78, 0.95] }],
  });
  // Tempest V çizimden: geniş izli takım kanat kırımında (X 2,43), öne eğik bacak; teker bacağın içinde, içe toplanır
  if (kind === 'tempest') return propGear({
    top: [2.43, -0.62, 1.07], axle: [2.46, -2.02, 1.35], rw: 0.44, tw: 0.22, dx: 0.13,
    door: { pts: [[1.95, -0.76], [1.0, -0.76], [0.98, -1.83], [1.97, -1.93]] },
    stays: [{ k: 0.45, to: [1.85, -0.72, 0.95] }],
  });
  // He 112 B çizimden: bacak ters martı kırımında (X ~1,0), teker bacağın dışında; dışa toplanır. Arkaya ve dışa çapraz destek
  if (kind === 'he112') return propGear({
    top: [1.0, -0.58, 0.6], axle: [1.0, -1.66, 0.81], rw: 0.36, tw: 0.17, dx: -0.27, out: true,
    door: { pts: [[0.86, -0.64], [0.4, -0.64], [0.5, -1.3], [0.9, -1.3]] },
    stays: [{ k: 0.5, to: [1.45, -0.6, 0.15] }],
  });
  // Fw 190 D-9 çizimden: bacak kanatta X 1,78'de, öne ve hafif dışa eğik; teker bacağın içinde, kapak bacağa bağlı ve tekerin dış
  // yüzünün üstünü örter. İçe çapraz toplama dikmesi (ön görünüş)
  if (kind === 'fw190d') return propGear({
    top: [1.78, -0.4, 0.25], axle: [1.92, -1.83, 0.81], rw: 0.35, tw: 0.18, dx: 0.14,
    door: { pts: [[0.5, -0.44], [-0.02, -0.44], [0.55, -1.8], [1.08, -1.8]] },
    stays: [{ k: 0.3, to: [1.2, -0.42, 0.3] }],
  });
  if (kind === 'yak1') return propGear({
    top: [1.4, -0.53, 0.3], axle: [1.4, -1.506, 0.173], rw: 0.293, tw: 0.15, dx: 0.1,
    door: { pts: [[0.55, -0.58], [0.05, -0.58], [0.08, -1.32], [0.52, -1.32]] },
    stays: [{ k: 0.42, to: [0.95, -0.52, 0.25] }],
  });
  // MiG-3: bacak orta kanatta, dik, öne eğik; kapak bacağa bağlı ve tekerin dışını örter. İçe toplanır.
  if (kind === 'f4f') return f4fGear();
  if (kind === 'mig3') return propGear({
    top: [1.6, -0.6, 0.5], axle: [1.6, -1.55, 0.62], rw: 0.325, tw: 0.16, dx: 0.1,
    door: { pts: [[0.78, -0.64], [0.28, -0.64], [0.36, -1.45], [0.86, -1.45]] },
    stays: [{ k: 0.42, to: [1.1, -0.62, 0.45] }],
  });
  // LaGG-3: bacak kanat altında, öne eğik; kapak bacağa bağlı. İçe toplanır.
  if (kind === 'lagg3') return propGear({
    top: [1.62, -0.6, 0.25], axle: [1.62, -1.612, 0.525], rw: 0.325, tw: 0.16, dx: 0.12,
    door: { pts: [[0.52, -0.64], [0.02, -0.64], [0.3, -1.45], [0.8, -1.45]] },
    stays: [{ k: 0.42, to: [1.1, -0.6, 0.15] }],
  });
  // Il-4: çatallı bacak naselin altında, teker kaportanın arkasında; geriye nasele toplanır. Açıkken bölmenin iki kapağı nasel altında sarkar.
  if (kind === 'il4') return [
    ...propGear({ top: [2.448, -1.25, 1.2], axle: [2.448, -2.361, 1.033], rw: 0.537, tw: 0.26, dx: 0, back: true, stays: [{ k: 0.42, to: [2.448, -1.3, 0.25] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.448 + 0.3), -1.25, 0],
      [-0.3, 0.3].map((d) => legFairing(sd * 2.448 + d, [[1.45, -1.3], [-0.4, -1.2], [-0.4, -1.35], [-0.15, -1.75], [1.45, -1.8]])), false, [0, 0, 1])),
  ];
  // Yak-9P: bacak kanat altında, öne eğik; kapak bacağa bağlı, tekerin dışını örter. İçe toplanır.
  if (kind === 'yak9') return propGear({
    top: [1.45, -0.56, 0.62], axle: [1.45, -1.383, 0.948], rw: 0.277, tw: 0.15, dx: 0.1,
    door: { pts: [[0.8, -0.62], [0.45, -0.62], [0.74, -1.32], [1.12, -1.32]] },
    stays: [{ k: 0.42, to: [0.95, -0.56, 0.4] }],
  });
  // Su-9: bacak kanat altında nacellenin içinde, gövdeden çapraz destek; tekerlek bacağın iç yanında, içe gövdeye toplanır.
  if (kind === 'su9') return propGear({
    top: [1.35, -0.15, -0.3], axle: [1.35, -1.316, -0.35], rw: 0.38, tw: 0.2, dx: 0.15,
    stays: [{ k: 0.35, to: [0.5, -0.45, -0.32] }],
  });
  // MiG-9: bacak kanat altında gövdeye yakın, tekerlek bacağın iç yanında; içe, kanat köküne toplanır.
  if (kind === 'mig9') return propGear({
    top: [1.3, 0.0, -0.78], axle: [1.3, -0.74, -0.84], rw: 0.33, tw: 0.16, dx: 0.12,
    door: { pts: [[-0.6, -0.05], [-1.06, -0.05], [-1.06, -0.6], [-0.6, -0.6]] },
    stays: [{ k: 0.4, to: [0.75, -0.1, -0.8] }],
  });
  // Tu-2: çatallı bacak naselin altında, teker hücum kenarının altında; geriye nasele toplanır. Açıkken bölmenin iki kapağı nasel altında sarkar.
  // A-20G: tek bacak tekerin içinde, geriye nasele toplanır; nasel altında iki açık gri kapak (takım inikken açık)
  if (kind === 'a20') return [
    ...propGear({ top: [2.64, -0.45, -0.35], axle: [2.64, -1.579, -0.485], rw: 0.558, tw: 0.3, dx: -0.2, back: true, stays: [{ k: 0.4, to: [2.64, -0.55, 0.45] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.586 + 0.42), -0.86, 0],
      [-0.42, 0.42].map((d) => legFairing(sd * 2.586 + d, [[0.55, -0.86], [-1.45, -0.82], [-1.45, -1.08], [-1.25, -1.18], [0.4, -1.2], [0.55, -1.06]])), false, [0, 0, 1])),
  ];
  if (kind === 'tu2') return [
    ...propGear({ top: [2.655, -0.75, 1.3], axle: [2.655, -2.294, 1.149], rw: 0.53, tw: 0.34, dx: 0, back: true, stays: [{ k: 0.42, to: [2.655, -0.8, 0.3] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.655 + 0.33), -0.85, 0],
      [-0.33, 0.33].map((d) => legFairing(sd * 2.655 + d, [[1.7, -0.85], [-0.3, -0.85], [-0.3, -0.95], [-0.1, -1.24], [1.7, -1.27]])), false, [0, 0, 1])),
  ];
  // Pe-8: çatallı bacak iç naselin altında, tekerin iki yanında; geriye nasele toplanır (teker yarı gömülü kalır).
  if (kind === 'pe8') return propGear({ top: [3.4, -1.7, 1.3], axle: [3.4, -2.98, 0.923], rw: 0.83, tw: 0.42, dx: 0, back: true, stays: [{ k: 0.42, to: [3.4, -1.75, 0.15] }] });
  if (kind === 'yak3') return propGear({
    top: [1.05, -0.5, 0.75], axle: [1.2, -1.47, 0.95], rw: 0.31, tw: 0.15, dx: 0.1,
    door: { pts: [[1.15, -0.56], [0.55, -0.56], [0.68, -1.3], [1.18, -1.32]] },
    stays: [{ k: 0.45, to: [0.85, -0.52, 0.3] }],
  });
  if (kind === 'p47') return propGear({
    top: [2.32, -0.72, 0.303], axle: [2.38, -1.794, 0.353], rw: 0.44, tw: 0.22, dx: 0.13,
    door: { pts: [[0.7729999999999999, -0.78], [-0.067, -0.78], [-0.04700000000000004, -1.544], [0.7729999999999999, -1.544]] },
    stays: [{ k: 0.42, to: [1.72, -0.8, 0.15299999999999997] }],
  });
  // La-5FN: bacak kanat altında, öne eğik; bacağa bağlı kapak tekerleğin üstünü yuvarlak örter (altı açık). İçe toplanır.
  if (kind === 'la5fn') {
    const zc = 0.558, yc = -1.439, rc = 0.371;
    const arc = (a0: number, a1: number, n: number) => Array.from({ length: n + 1 }, (_, i) => {
      const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180;
      return [zc + Math.cos(a) * rc, yc + Math.sin(a) * rc] as [number, number];
    });
    return propGear({
      top: [1.44, -0.45, 0.35], axle: [1.4, -1.457, 0.539], rw: 0.335, tw: 0.19, dx: 0.1,
      door: { pts: [[0.427, -0.48], [0.183, -0.48], [0.187, -0.904], [0.338, -0.925], ...arc(121, 197, 6), ...arc(343, 452, 7)] },
      stays: [{ k: 0.42, to: [0.95, -0.52, 0.3] }],
    });
  }
  if (kind === 'la7') return propGear({
    top: [1.42, -0.55, 0.633], axle: [1.42, -1.53, 0.533], rw: 0.31, tw: 0.15, dx: 0.08, door: { pts: [[0.983, -0.62], [0.283, -0.62], [0.333, -1.3], [0.983, -1.3]] }, stays: [{ k: 0.45, to: [0.95, -0.62, 0.433] }] 
  });
  if (kind === 'p40') return propGear({
    top: [1.07, -0.75, -0.25], axle: [1.07, -1.707, -0.287], rw: 0.4, tw: 0.17, dx: -0.24, back: true, door: { pts: [[0.02, -0.82], [-0.5, -0.82], [-0.52, -1.3], [0.0, -1.3]] }, stays: [{ k: 0.42, to: [1.07, -0.8, -0.85] }] 
  });
  if (kind === 'f6f') return propGear({
    top: [1.65, -0.85, 0.55], axle: [1.65, -1.975, 0.517], rw: 0.4, tw: 0.18, dx: 0.05, back: true, door: { pts: [[0.95, -0.92], [0.2, -0.92], [0.22, -1.5], [0.92, -1.5]] }, stays: [{ k: 0.45, to: [1.65, -0.85, -0.1] }] 
  });
  if (kind === 'f4u') return propGear({
    top: [2.2, -1.0, 0.48], axle: [2.2, -1.965, 0.594], rw: 0.41, tw: 0.19, dx: 0, back: true, door: { pts: [[0.98, -1.05], [0.15, -1.05], [0.2, -1.62], [0.95, -1.62]] }, stays: [{ k: 0.42, to: [2.2, -1.05, -0.1] }] 
  });
  if (kind === 'f8f') return propGear({
    top: [1.82, -0.75, 0.621], axle: [1.85, -1.679, 0.671], rw: 0.42, tw: 0.2, dx: 0.1, door: { pts: [[1.171, -0.82], [0.371, -0.82], [0.421, -1.45], [1.121, -1.4]] }, stays: [{ k: 0.42, to: [1.3, -0.82, 0.471] }] 
  });
  if (kind === 'i16') return propGear({
    top: [1.25, -0.55, 0.943], axle: [1.35, -1.315, 1.043], rw: 0.33, tw: 0.15, dx: 0.1, door: { pts: [[1.363, -0.62], [0.743, -0.62], [0.763, -1.18], [1.343, -1.18]] }, stays: [{ k: 0.45, to: [0.8, -0.6, 0.943] }] 
  });
  if (kind === 'a6m' || kind === 'a6m5') return propGear({
    top: [1.79, -0.58, 0.681], axle: [1.79, -1.482, 0.631], rw: 0.29, tw: 0.14, dx: 0.08, door: { pts: [[0.951, -0.65], [0.351, -0.65], [0.391, -1.3], [0.931, -1.3]] }, stays: [{ k: 0.45, to: [1.3, -0.65, 0.531] }] 
  });
  if (kind === 'ki43') return propGear({
    top: [1.72, -0.44, 0.42], axle: [1.72, -1.605, 0.489], rw: 0.293, tw: 0.15, dx: 0.1, door: { pts: [[0.62, -0.5], [0.36, -0.5], [0.385, -1.42], [0.6, -1.42]] }, stays: [{ k: 0.38, to: [1.2, -0.4, 0.4] }]
  });
  if (kind === 'ki61') return propGear({
    top: [2.04, -0.31, 0.3], axle: [2.04, -1.63, 0.166], rw: 0.296, tw: 0.16, dx: 0.1, door: { pts: [[0.43, -0.38], [0.15, -0.38], [0.04, -1.42], [0.3, -1.42]] }, stays: [{ k: 0.38, to: [1.5, -0.3, 0.27] }] 
  });
  if (kind === 'd4y') return propGear({
    top: [2.33, -0.37, 0.45], axle: [2.33, -1.765, 0.39], rw: 0.306, tw: 0.18, dx: 0.1, door: { pts: [[0.6, -0.42], [0.22, -0.42], [0.25, -1.55], [0.57, -1.55]] }, stays: [{ k: 0.38, to: [1.8, -0.36, 0.4] }] 
  });
  if (kind === 'ki44') return propGear({
    top: [1.5, -0.56, 0.4], axle: [1.46, -1.623, 0.357], rw: 0.295, tw: 0.15, dx: 0.1, door: { pts: [[0.55, -0.6], [0.24, -0.6], [0.26, -1.45], [0.52, -1.45]] }, stays: [{ k: 0.38, to: [1.0, -0.56, 0.38] }] 
  });
  if (kind === 'ki84') return propGear({
    top: [1.73, -0.4, 0.53], axle: [1.73, -1.585, 0.529], rw: 0.318, tw: 0.17, dx: 0.1, door: { pts: [[0.68, -0.46], [0.38, -0.46], [0.4, -1.4], [0.66, -1.4]] }, stays: [{ k: 0.38, to: [1.2, -0.4, 0.5] }] 
  });
  if (kind === 'j2m') return propGear({
    top: [1.75, -0.48, 0.32], axle: [1.75, -1.72, 0.38], rw: 0.32, tw: 0.17, dx: 0.1, door: { pts: [[0.55, -0.55], [0.2, -0.55], [0.22, -1.5], [0.53, -1.5]] }, stays: [{ k: 0.38, to: [1.15, -0.5, 0.32] }]
  });
  if (kind === 'n1k2') return propGear({
    top: [1.93, -0.5, 0.56], axle: [1.93, -1.72, 0.5], rw: 0.33, tw: 0.17, dx: 0.1, door: { pts: [[0.7, -0.56], [0.4, -0.56], [0.42, -1.55], [0.68, -1.55]] }, stays: [{ k: 0.4, to: [1.35, -0.52, 0.5] }]
  });
  if (kind === 'seafury') return propGear({
    top: [2.5, -0.78, 0.68], axle: [2.46, -1.9, 0.6], rw: 0.36, tw: 0.18, dx: 0.1, door: { pts: [[1.05, -0.85], [0.2, -0.85], [0.22, -1.6], [1.0, -1.6]] }, stays: [{ k: 0.42, to: [1.9, -0.82, 0.45] }] 
  });
  if (kind === 'il2') return propGear({
    top: [1.75, -0.85, 0.341], axle: [1.75, -1.696, 0.441], rw: 0.39, tw: 0.19, dx: 0, back: true, door: { pts: [[0.761, -1.0], [0.141, -1.0], [0.161, -1.5], [0.741, -1.5]] }, stays: [{ k: 0.42, to: [1.75, -0.9, -0.259] }] 
  });
  if (kind === 'il2m3') return propGear({
    top: [1.75, -0.85, 0.341], axle: [1.75, -1.696, 0.441], rw: 0.39, tw: 0.19, dx: 0, back: true, door: { pts: [[0.761, -1.0], [0.141, -1.0], [0.161, -1.5], [0.741, -1.5]] }, stays: [{ k: 0.42, to: [1.75, -0.9, -0.259] }] 
  });
  if (kind === 'il10') return propGear({
    top: [1.85, -0.72, 0.5], axle: [1.85, -1.62, 0.4], rw: 0.38, tw: 0.18, dx: 0.02, back: true, door: { pts: [[0.88, -0.78], [0.0, -0.78], [0.02, -1.35], [0.85, -1.35]] }, stays: [{ k: 0.42, to: [1.85, -0.75, -0.2] }] 
  });
  if (kind === 'sbd') return propGear({
    top: [1.55, -0.8, 0.374], axle: [1.6, -1.538, 0.474], rw: 0.355, tw: 0.17, dx: 0.1, door: { pts: [[0.854, -0.85], [0.194, -0.85], [0.224, -1.3], [0.824, -1.3]] }, stays: [{ k: 0.42, to: [1.05, -0.85, 0.274] }] 
  });
  if (kind === 'sb2c') return propGear({
    top: [2.0, -0.85, -0.5], axle: [2.02, -1.786, -0.4], rw: 0.4, tw: 0.2, dx: 0.1, door: { pts: [[0.02, -0.9], [-0.72, -0.9], [-0.7, -1.5], [0, -1.5]] }, stays: [{ k: 0.42, to: [1.45, -0.9, -0.6] }] 
  });
  if (kind === 'ad4') return propGear({
    top: [1.95, -0.95, 0.75], axle: [1.97, -2.05, 0.85], rw: 0.42, tw: 0.2, dx: 0.02, back: true, door: { pts: [[1.3, -1.0], [0.4, -1.0], [0.42, -1.7], [1.28, -1.7]] }, stays: [{ k: 0.42, to: [1.95, -0.95, 0.1] }] 
  });
  if (kind === 'bf110') return propGear({
    top: [2.34, -0.9, 1.477], axle: [2.34, -2.114, 1.557], rw: 0.44, tw: 0.22, dx: 0, back: true, door: { pts: [[1.857, -1.0], [1.257, -1.0], [1.277, -1.5], [1.857, -1.5]] }, stays: [{ k: 0.42, to: [2.34, -0.95, 0.807] }] 
  });
  if (kind === 'mosquito') return propGear({
    top: [2.45, -0.75, 1.872], axle: [2.45, -1.766, 1.972], rw: 0.53, tw: 0.22, dx: 0, back: true, rubber: true, stays: [{ k: 0.42, to: [2.45, -0.85, 1.172] }] 
  });
  if (kind === 'p38') return propGear({
    top: [2.48, -0.7, 0.3], axle: [2.48, -1.44, 0.22], rw: 0.43, tw: 0.2, dx: 0, back: true, stays: [{ k: 0.42, to: [2.48, -0.72, -0.4] }] 
  });
  if (kind === 'pe2') return propGear({
    top: [2.33, -1.05, 1.217], axle: [2.33, -2.09, 1.297], rw: 0.45, tw: 0.2, dx: 0, back: true, stays: [{ k: 0.42, to: [2.33, -1.1, 0.597] }] 
  });
  if (kind === 'blenheim') return propGear({
    top: [2.3, -0.7, 0.95], axle: [2.3, -2.0, 1.0], rw: 0.45, tw: 0.22, dx: 0, back: true, stays: [{ k: 0.42, to: [2.3, -0.75, 0.2] }] 
  });
  if (kind === 'he111') return propGear({
    top: [2.8, -0.6, 4.754], axle: [2.8, -2.22, 4.854], rw: 0.55, tw: 0.24, dx: 0.22, back: true, stays: [{ k: 0.82, to: [2.8, -1.25, 3.35] }]
  });
  if (kind === 'g4m') return propGear({
    top: [2.911, -0.55, 0.524], axle: [2.911, -1.737, 0.424], rw: 0.65, tw: 0.3, dx: 0, fore: true, stays: [{ k: 0.42, to: [2.911, -0.6, -0.5] }] 
  });
  // Ki-21: çizimde toplu tekerlek bacağın önünde, nasel içinde (öne toplanır)
  if (kind === 'ki21') return propGear({
    top: [2.65, -0.66, -0.01], axle: [2.65, -1.521, 0.393], rw: 0.534, tw: 0.24, dx: 0, fore: true, stays: [{ k: 0.42, to: [2.65, -0.7, -0.75] }]
  });
  // Ki-67: bacak naselin altında, teker kaportanın arkasında; geriye nasele toplanır. Açıkken bölmenin iki kapağı nasel altında sarkar.
  if (kind === 'ki67') return [
    ...propGear({ top: [2.8, -0.45, 1.05], axle: [2.8, -1.74, 0.95], rw: 0.46, tw: 0.24, dx: 0, back: true, stays: [{ k: 0.42, to: [2.8, -0.55, 0.1] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.8 + 0.3), -0.7, 0],
      [-0.3, 0.3].map((d) => legFairing(sd * 2.8 + d, [[1.4, -0.7], [-1.45, -0.64], [-1.45, -0.85], [-1.2, -1.32], [1.4, -1.36]])), false, [0, 0, 1])),
  ];
  // Do 217 E: çatallı bacak naselin altında, teker kaportanın arkasında, önünde çamurluk; geriye nasele toplanır. Açıkken
  // bölmenin iki uzun kapağı nasel altında sarkar.
  if (kind === 'do217') return [
    ...propGear({ top: [2.88, -0.45, 1.75], axle: [2.88, -1.75, 1.82], rw: 0.5, tw: 0.24, dx: 0, back: true, stays: [{ k: 0.42, to: [2.88, -0.55, 0.85] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'takimL' : 'takimR', [sd * 2.88, -0.45, 1.75],
      [tag(new THREE.CylinderGeometry(0.58, 0.58, 0.34, sg(12), 1, true, -0.5, 2.3).rotateZ(Math.PI / 2).translate(sd * 2.88, -1.75, 1.82), 'dark')], false, [-sd, 0, 0])),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.88 + 0.36), -0.62, 0],
      [-0.36, 0.36].map((d) => legFairing(sd * 2.88 + d, [[1.55, -0.62], [-1.0, -0.58], [-1.0, -0.75], [-0.8, -1.1], [1.55, -1.12]])), false, [0, 0, 1])),
  ];
  // He 177: nasel başına iki çatallı bacak naselin iki yanında; içteki içe, dıştaki dışa kanattaki kendi yuvasına toplanır.
  // Her bacağın yuvaya bakan yüzünde kapak (toplanınca yuvanın altını örter). Dış bacaklar kapak eklemiyle döner: eklemler ada
  // göre gruplanıp menteşeyi ilk parçadan aldığı için iki bacak aynı adı taşıyamaz.
  if (kind === 'he177') {
    const leg = (x: number): PropGearOpts => ({ top: [x, -0.42, 1.92], axle: [x, -2.127, 1.861], rw: 0.535, tw: 0.36, dx: 0, stays: [{ k: 0.42, to: [x, -0.5, 1.15] }] });
    const door: [number, number][] = [[2.25, -0.45], [1.55, -0.45], [1.55, -1.5], [2.25, -1.5]];
    const outer = [...propGear({ ...leg(4.2), out: true }), ...[1, -1].flatMap((sd) => joint('takim' + (sd > 0 ? 'L' : 'R'), [sd * 4.2, -0.42, 1.92], [legFairing(sd * 3.871, door)], false, [0, 0, -1]))];
    for (const g of outer) {
      const j = g.userData.joint as JointTag;
      g.userData.joint = { ...j, name: j.name === 'takimL' ? 'kapakL' : 'kapakR' };
    }
    return [...propGear({ ...leg(3.04), door: { pts: door } }), ...outer];
  }
  // Ki-45: bacak kanadın ön kirişinde, teker kaportanın arkasında; geriye nasele toplanır. Açıkken bölmenin iki uzun kapağı
  // nasel altında sarkar (dış kapak menteşesinde döner; iç kapak toplanırken naselin içine girer, takım kalkınca ikisi de gizlenir).
  if (kind === 'ki45') return [
    ...propGear({ top: [2.023, 0.05, 0.55], axle: [2.023, -1.22, 0.7], rw: 0.43, tw: 0.2, dx: 0, back: true, stays: [{ k: 0.4, to: [2.023, -0.3, -0.25] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.023 + 0.25), -0.495, 0],
      [-0.25, 0.25].map((d) => legFairing(sd * 2.023 + d, [[0.42, -0.49], [-0.95, -0.45], [-0.95, -0.6], [-0.8, -0.86], [0.42, -0.9]])), false, [0, 0, 1])),
  ];
  // Whirlwind: tek bacak naselin altında, teker bacağın altında (çatal); geriye nasele toplanır. Açıkken teker yuvasının iki
  // kapağı nasel altında sarkar.
  // Beaufighter: çatallı bacak naselin altında, teker kanadın hücum kenarının arkasında; geriye nasele toplanır
  if (kind === 'beaufighter') return propGear({
    top: [2.75, -0.45, 1.12], axle: [2.75, -2.03, 1.0], rw: 0.52, tw: 0.3, dx: 0, back: true, stays: [{ k: 0.42, to: [2.75, -0.62, 0.3] }],
  });
  // Hornet: tek amortisörlü bacak naselin altında hafif öne yatık, teker bacağın dışında; geriye nasele toplanır. Açıkken bacağın
  // çıktığı yerde iki küçük kapak sarkar (yuvanın arkası kapalı kalır)
  if (kind === 'hornet') return [
    ...propGear({ top: [2.06, -0.5, 1.25], axle: [2.06, -1.8, 1.45], rw: 0.38, tw: 0.22, dx: -0.14, back: true, stays: [{ k: 0.4, to: [2.06, -0.75, 0.55] }, { k: 0.45, to: [2.4, -1.05, 1.3] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.2 + 0.26), -1.15, 0],
      [-0.26, 0.26].map((d) => legFairing(sd * 2.2 + d, [[1.85, -1.13], [1.05, -1.16], [1.1, -1.38], [1.3, -1.48], [1.78, -1.44]])), false, [0, 0, 1])),
  ];
  // Halifax: çatallı Messier bacağı naselin altında, teker kanadın hücum kenarının önünde; geriye nasele toplanır
  if (kind === 'halifax') return propGear({
    top: [3.73, -0.5, 1.72], axle: [3.73, -2.155, 1.95], rw: 0.76, tw: 0.34, dx: 0, back: true, stays: [{ k: 0.42, to: [3.73, -0.62, 0.5] }],
  });
  if (kind === 'whirlwind') return [
    ...propGear({ top: [1.9, -0.75, 1.15], axle: [1.9, -1.8, 1.25], rw: 0.38, tw: 0.2, dx: 0, back: true, stays: [{ k: 0.42, to: [1.9, -0.8, 0.5] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (1.9 + 0.3), -1.24, 0],
      [-0.3, 0.3].map((d) => legFairing(sd * 1.9 + d, [[1.0, -1.24], [-0.6, -1.2], [-0.6, -1.45], [-0.45, -1.62], [1.0, -1.65]])), false, [0, 0, 1])),
  ];
  // Ki-102: bacak naselin altında, teker kaportanın arkasında; geriye nasele toplanır. Açıkken bölmenin iki kapağı nasel altında sarkar.
  if (kind === 'ki102') return [
    ...propGear({ top: [1.96, -0.35, 0.6], axle: [1.96, -1.6, 0.72], rw: 0.45, tw: 0.22, dx: 0, back: true, stays: [{ k: 0.4, to: [1.96, -0.6, -0.25] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (1.96 + 0.26), -0.86, 0],
      [-0.26, 0.26].map((d) => legFairing(sd * 1.96 + d, [[0.5, -0.86], [-1.05, -0.82], [-1.05, -0.98], [-0.9, -1.28], [0.5, -1.3]])), false, [0, 0, 1])),
  ];
  // Me 410: çatallı bacak naselin altında, V destekle naselin karnına bağlı; geriye nasele toplanır. Açıkken teker yuvasının
  // iki uzun kapağı bacağın arkasında, nasel ve kanat altında sarkar (yandan ~1,4 m boyunda, ~0,5 m derin).
  if (kind === 'me410') return [
    ...propGear({ top: [2.51, -0.25, 0.45], axle: [2.51, -1.55, 0.64], rw: 0.5, tw: 0.34, dx: 0, back: true, stays: [{ k: 0.45, to: [2.51, -0.45, 0.1] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.51 + 0.34), -0.42, 0],
      [-0.34, 0.34].map((d) => legFairing(sd * 2.51 + d, [[0.25, -0.46], [-0.6, -0.36], [-1.15, -0.08], [-1.6, 0.12], [-1.6, -0.86], [-1.45, -1.08], [0.1, -1.1], [0.25, -0.98]])), false, [0, 0, 1])),
  ];
  // B6N: uzun bacak öne yatık (teker bacağın önünde), içe toplanır; büyük kapak tekerin üst yarısını da örter
  if (kind === 'b6n') return propGear({
    top: [2.1, -0.52, 0.15], axle: [2.1, -1.8, 0.55], rw: 0.42, tw: 0.19, dx: 0.1,
    door: { pts: [[0.42, -0.6], [-0.1, -0.6], [0.2, -1.5], [0.3, -1.78], [0.55, -1.92], [0.82, -1.8], [0.9, -1.55]] },
    stays: [{ k: 0.38, to: [1.6, -0.52, 0.4] }],
  });
  // Hs 129: bacak motorun altında hafif öne yatık, geriye toplanır; teker naselin altından yarı görünür (menteşe buna göre
  // seçildi: toplanınca teker naselin kuyruğunda kanadın altında kalır)
  if (kind === 'hs129') return propGear({
    top: [1.915, 0.19, 0], axle: [1.915, -1.41, 0.44], rw: 0.41, tw: 0.15, dx: 0.08, back: true,
    stays: [{ k: 0.5, to: [1.915, -0.45, -0.75] }],
  });
  if (kind === 'b5n') return propGear({
    top: [1.95, -0.6, 0.42], axle: [1.95, -1.565, 0.347], rw: 0.39, tw: 0.18, dx: 0.1, door: { pts: [[0.62, -0.66], [0.2, -0.66], [0.22, -1.42], [0.6, -1.42]] }, stays: [{ k: 0.38, to: [1.45, -0.6, 0.4] }] 
  });
  if (kind === 'ju88') return propGear({
    top: [2.51, -1.15, 4.55], axle: [2.51, -2.536, 4.265], rw: 0.54, tw: 0.4, dx: -0.33, back: true, stays: [{ k: 0.3, to: [2.78, -1.3, 4.5] }]
  });
  // B-25J: tek bacak tekerin içinde (öne hafif eğik), geriye nasele toplanır; bölmenin iki kapağı tekerin iki yanında açık sarkar
  if (kind === 'b25') return [
    ...propGear({ top: [2.7, -0.78, 1.38], axle: [2.7, -1.675, 1.575], rw: 0.585, tw: 0.34, dx: -0.26, back: true, stays: [{ k: 0.4, to: [2.7, -0.85, 0.55] }] }),
    ...[1, -1].flatMap((sd) => joint(sd > 0 ? 'kapakL' : 'kapakR', [sd * (2.96 + 0.4), -0.8, 0],
      [-0.4, 0.4].map((d) => legFairing(sd * 2.96 + d, [[1.36, -0.79], [-0.38, -0.61], [-0.38, -0.92], [-0.2, -1.1], [1.15, -1.22], [1.36, -1.1]])), false, [0, 0, 1])),
  ];
  if (kind === 'b17') return propGear({
    top: [3.22, -1.0, 5.55], axle: [3.22, -1.85, 5.36], rw: 0.71, tw: 0.3, dx: 0, fore: true, stays: [{ k: 0.9, to: [3.22, -1.05, 4.45] }]
  });
  if (kind === 'lancaster') return propGear({
    top: [3.7, -0.75, 3.292], axle: [3.7, -2.75, 3.392], rw: 0.75, tw: 0.32, dx: 0, back: true, stays: [{ k: 0.42, to: [3.7, -0.8, 1.992] }] 
  });
  if (kind === 'a26') return propGear({
    top: [2.97, -0.75, 2.374], axle: [2.97, -1.58, 2.274], rw: 0.57, tw: 0.25, dx: 0, back: true, stays: [{ k: 0.42, to: [2.97, -0.8, 1.374] }] 
  });
  if (kind === 'b29') return propGear({
    top: [4.38, -0.85, 3.52], axle: [4.38, -2.2, 3.62], rw: 0.7, tw: 0.3, dx: 0, twin: 0.34, fore: true, stays: [{ k: 0.42, to: [4.38, -0.9, 2.12] }] 
  });
  if (kind === 'hurricane' || kind === 'seahurricane' || kind === 'hurricane4') return hurricaneGear();
  if (kind === 'spitfire' || kind === 'spitfire5' || kind === 'spitfire9' || kind === 'spitfire14') return propGear({
    top: [0.62, -0.72, 0.8], axle: [0.87, -1.56, 1.05], rw: 0.33, tw: 0.16, dx: 0.1, out: true,
    door: { pts: [[1.0, -0.82], [0.62, -0.82], [0.72, -1.5], [1.28, -1.5]] },
    stays: [{ k: 0.5, to: [0.66, -0.75, 0.3] }],
  });
  if (kind === 'mig15' || kind === 'mig15ddr') return migGear(gearHeight(spec));
  if (kind === 'sabre' || kind === 'sabre40') return sabreGear(gearHeight(spec));
  if (kind === 'f84') return thunderjetGear(gearHeight(spec));
  if (kind === 'p80') return shootingStarGear(gearHeight(spec));
  if (kind === 'me262' || kind === 'me262u4') return schwalbeGear(gearHeight(spec));
  if (kind === 'kikka') return kikkaGear(gearHeight(spec));
  if (kind === 'meteor') return meteorGear(gearHeight(spec));
  if (kind === 'meteor8') return meteorGear(gearHeight(spec), 0.45);
  // Attacker: kuyruk tekerlekli jet; ana bacaklar kanadın altında, içe (kök kaplamasına) toplanır, kapak bacağın dışında
  if (kind === 'attacker') return propGear({
    top: [2.25, -0.38, 0.62], axle: [2.33, -1.42, 0.6], rw: 0.35, tw: 0.2, dx: 0.12, door: { pts: [[0.95, -0.45], [0.27, -0.45], [0.29, -1.12], [0.92, -1.12]] }, stays: [{ k: 0.45, to: [1.7, -0.44, 0.55] }],
  });
  if (kind === 'vampire') return vampireGear(gearHeight(spec));
  if (kind === 'he162') return salamanderGear(gearHeight(spec));
  if (kind === 'ar234') return blitzGear(gearHeight(spec));
  if (kind === 'canberra') return canberraGear(gearHeight(spec));
  if (kind === 'il28') return beagleGear(gearHeight(spec));
  if (kind === 'ar234c') return blitzCGear(gearHeight(spec));
  if (kind === 'b57b') return martinGear(gearHeight(spec));
  if (kind === 'tu14') return tu14Gear(gearHeight(spec));
  const gh = spec.span > 25 ? 3.4 : spec.engines > 1 ? 2.6 : 1.9;
  const half = bb.max.x;
  const tricycle = !spec.tailDragger;
  const x = half * (spec.engines > 1 ? (spec.engines > 2 ? 0.24 : 0.3) : 0.2);
  const ch = probe.chord(x, bb.max.z, bb.min.z);
  if (!ch) return [];
  const z = ch[0] - (ch[0] - ch[1]) * (tricycle ? 0.55 : 0.3);
  const bot = probe.vertical(x, z, false);
  const yb = bot ? bot.point.y : -0.4;
  const wr = gh * 0.2;
  const out: Geo[] = [];
  const strut = (sx: number, y0: number, zz: number, w: number) => {
    const top = seatEnd(new THREE.Vector3(sx, y0, zz), new THREE.Vector3(sx, -gh + wr, zz), !sx).y;
    notePoint(new THREE.Vector3(sx, top, zz), sx ? 'leg' : tricycle ? 'nose' : 'tail');
    const len = top - (-gh + wr);
    const g = DETAIL ? new THREE.CylinderGeometry(w * 0.5, w * 0.55, len, sg(5)) : new THREE.BoxGeometry(w, len, w);
    g.translate(sx, top - len / 2, zz);
    out.push(g);
  };
  const wheel = (sx: number, zz: number, r: number, tw: number) => {
    gearSink?.wheels.push({ x: sx, y: -gh + r, z: zz, r, w: tw });
    const g = new THREE.CylinderGeometry(r, r, tw, sg(12)).rotateZ(Math.PI / 2);
    g.translate(sx, -gh + r, zz);
    out.push(g);
    if (DETAIL) {
      // Jant göbeği: lastikten biraz dışarıda
      const hub = new THREE.CylinderGeometry(r * 0.45, r * 0.5, tw * 1.08, sg(8)).rotateZ(Math.PI / 2);
      hub.translate(sx, -gh + r, zz);
      out.push(hub);
    }
  };
  // Katlanır takım (FOLDING_GEAR): her bacak kendi ekleminde, üst ucundan döner; ana bacaklar içe (Z ekseni), burun
  // bacağı öne (X ekseni) toplanır
  const fold = FOLDING_GEAR.has(kind);
  const leg = (from: number, name: string, pivot: V3, axis: V3) => {
    if (fold) for (const g of out.slice(from)) joint(name, pivot, [tag(g, 'dark')], false, axis);
  };
  for (const s of [1, -1]) {
    const n0 = out.length;
    strut(x * s, yb, z, wr * 0.35);
    wheel(x * s, z, wr, wr * 0.55);
    // Kapak
    const door = new THREE.BoxGeometry(0.05, (yb + gh) * 0.6, wr * 1.6);
    door.translate(x * s + s * wr * 0.6, yb - (yb + gh) * 0.3, z);
    out.push(door);
    leg(n0, s > 0 ? 'takimL' : 'takimR', [x * s, yb, z], [0, 0, 1]);
  }
  if (tricycle) {
    const zn = bb.max.z * 0.62;
    const nb = probe.vertical(0, zn, false);
    const yn = nb ? nb.point.y : -0.3;
    const n0 = out.length;
    strut(0, yn, zn, wr * 0.3);
    wheel(0, zn, wr * 0.75, wr * 0.45);
    leg(n0, 'takimN', [0, yn, zn], [1, 0, 0]);
  } else {
    const zt = bb.min.z * 0.86;
    const tb = probe.vertical(0, zt, false);
    const yt = tb ? tb.point.y : 0;
    strut(0, yt, zt, wr * 0.22);
    wheel(0, zt, wr * 0.45, wr * 0.35);
  }
  return out;
}

/**
 * Egzoz çıkıntıları (motor tipine göre) ve is izlerinin başladığı yerler:
 * - sıra motorlu tek motorlu: burun yanlarında altışar boru (geriye eğik ejektör);
 * - yıldız motorlu tek motorlu: kaporta arkasında iki yanda üçer çıkış;
 * - pervaneli çok motorlu: her motor naselinin dış yanında iki çıkış.
 */
function exhausts(probe: Probe, bb: THREE.Box3, spec: AircraftSpec | undefined, props: PropDef[], own?: [number, number, number, number][]): { geos: Geo[]; soot: THREE.Vector4[] } {
  const geos: Geo[] = [];
  const soot: THREE.Vector4[] = [];
  if (own) return { geos, soot: own.map(([x, y, z, l]) => new THREE.Vector4(x, y, z, l)) };
  if (!spec || spec.engine.kind === 'jet') return { geos, soot };
  /** s: yan (+1 sağ). Yüksek ayrıntıda yuvarlak boru, dışa ve geriye bakar. */
  const stub = (x: number, y: number, z: number, w: number, h: number, l: number, s: number) => {
    if (DETAIL) {
      // Isıdan kararmış çelik boru, ağzı isli (2026-12-19; eskiden düz koyu gri)
      const g = painted(new THREE.CylinderGeometry(h * 0.42, h * 0.5, w * 1.2, sg(6)), (q) => (q.y > w * 0.25 ? 0x221e1b : q.y > -w * 0.1 ? 0x3e342c : 0x5a4636), 0.3)
        .rotateZ(-s * Math.PI / 2).rotateY(s * 0.6);
      g.translate(x, y, z);
      geos.push(g);
      return;
    }
    const g = new THREE.BoxGeometry(w, h, l);
    g.translate(x, y, z);
    geos.push(g);
  };
  if (spec.engines === 1 && spec.engine.kind === 'inline') {
    const nose = bb.max.z;
    let last: THREE.Vector3 | null = null;
    for (let i = 0; i < 6; i++) {
      const z = nose - 0.95 - i * 0.26;
      const hit = probe.side(0.14, z);
      if (!hit) continue;
      for (const s of [1, -1]) stub((hit.point.x + 0.06) * s, 0.14, z, 0.18, 0.13, 0.2, s);
      last = new THREE.Vector3(hit.point.x, 0.14, z);
    }
    if (last) soot.push(new THREE.Vector4(last.x, last.y, last.z + 0.4, 2.8));
  } else if (spec.engines === 1) {
    const z = (props[0]?.z ?? bb.max.z) - 1.9;
    for (const y of [-0.3, 0, 0.3]) {
      const hit = probe.side(y, z);
      if (!hit) continue;
      for (const s of [1, -1]) stub((hit.point.x + 0.05) * s, y, z, 0.16, 0.16, 0.34, s);
      soot.push(new THREE.Vector4(hit.point.x, y, z, 2.2));
    }
  } else {
    for (const p of props) {
      if (!p.x) continue;
      const s = Math.sign(p.x);
      for (const dz of [1.4, 1.8]) {
        const z = p.z - dz;
        const hit = probe.across(p.x + s * 4, p.y ?? 0, z, -s);
        if (hit && Math.abs(hit.point.x - p.x) < 1.5) {
          stub(hit.point.x + s * 0.05, p.y ?? 0, z, 0.16, 0.14, 0.3, s);
          if (s > 0 && dz > 1.5) soot.push(new THREE.Vector4(hit.point.x, p.y ?? 0, z, 2.6));
        }
      }
    }
  }
  return { geos, soot };
}

/**
 * Yoğuşma izinin çıktığı noktalar (model ekseninde): pervaneli çok motorluda her motorun arkası, tek motorluda gövde
 * arkası; jette lüle (çift motorlu jette kanat naselleri).
 */
function contrailEmitters(bb: THREE.Box3, spec: AircraftSpec | undefined, props: PropDef[]): THREE.Vector3[] {
  if (props.length > 1) return props.map((p) => new THREE.Vector3(p.x ?? 0, p.y ?? 0, p.z - 3));
  if (spec?.engine.kind === 'jet' && spec.engine.count === 2) {
    const x = spec.span * 0.2;
    return [new THREE.Vector3(x, -0.3, bb.min.z * 0.15), new THREE.Vector3(-x, -0.3, bb.min.z * 0.15)];
  }
  return [new THREE.Vector3(0, 0, bb.min.z * (spec?.engine.kind === 'jet' ? 0.95 : 0.4))];
}

/**
 * Yüksek ayrıntının küçük parçaları: kanopinin altında pilot(lar) ve zırhlı başlık plakası; 1950 öncesi pervaneli tek
 * motorlularda anten (çerçeveli kanopide direk ve kuyruğa tel, kabarcıkta kırbaç anten); sağ kanat altında pitot
 * borusu; kanat hücum kenarından taşan top ve makineli tüfek namluları, pervane göbeğinden top.
 */
function smallParts(
  probe: Probe, bb: THREE.Box3, spec: AircraftSpec | undefined, def: ModelDef, canopies: CanopyRec[], fins: FinRec[],
): { dark: Geo[]; pilot: Geo[]; navRed: Geo[]; navGreen: Geo[] } {
  const dark: Geo[] = [];
  const pilot: Geo[] = [];
  const navRed: Geo[] = [];
  const navGreen: Geo[] = [];
  if (!spec) return { dark, pilot, navRed, navGreen };
  const half = bb.max.x;
  // Seyir lambaları: kanat uçlarında, sol kırmızı, sağ yeşil (gece ışıksız malzemeyle parlar). Işığı tanımlı uçakta
  // ışığın yerinde; yoksa kanat ucunun üstünde
  const tipX = half * 0.985;
  const lampR = def.lights?.find((l) => l.kind === 'red');
  const lampG = def.lights?.find((l) => l.kind === 'green');
  const tch = lampR ? null : probe.chord(tipX, bb.max.z, bb.min.z) ?? probe.chord(half * 0.95, bb.max.z, bb.min.z);
  if (lampR && lampG) {
    const r = Math.min(0.07, Math.max(0.035, spec.span * 0.004));
    navRed.push(new THREE.SphereGeometry(r, sg(5), sg(3)).translate(...lampR.p));
    navGreen.push(new THREE.SphereGeometry(r, sg(5), sg(3)).translate(...lampG.p));
  } else if (tch) {
    const zc = tch[0] - (tch[0] - tch[1]) * 0.3;
    const top = probe.vertical(tipX, zc, true);
    if (top) {
      const r = Math.min(0.07, Math.max(0.035, spec.span * 0.004));
      navRed.push(new THREE.SphereGeometry(r, sg(5), sg(3)).translate(top.point.x, top.point.y - r * 0.3, zc));
      navGreen.push(new THREE.SphereGeometry(r, sg(5), sg(3)).translate(-top.point.x, top.point.y - r * 0.3, zc));
    }
  }
  const c0 = canopies[0];
  // Kokpit iç boyası: RAF iç gri-yeşil, ABD iç yeşil (çinko kromat), Luftwaffe RLM 66, Sovyet gri, Japon ordusu haki, donanması
  // zeytin yeşili
  const nat = nationOf(spec.origin);
  const inner = nat === 'uk' ? 0x7a826c : nat === 'us' ? 0x66713f : nat === 'de' ? 0x3c3f41 : nat === 'su' ? 0x6e7270
    : nat === 'jp' ? (spec.model.startsWith('ki') ? 0x75694a : 0x666b42) : 0x55585a;
  for (const c0 of canopies.filter((c, i) => i === 0 || c.crew)) {
    const s = Math.min(1, c0.h / 0.45);
    const seats: [number, number][] = c0.w > 0.62
      ? [[c0.w * 0.32, c0.z], [-c0.w * 0.32, c0.z]]
      : c0.len > 3.2 ? [[0, c0.z + c0.len * 0.18], [0, c0.z - c0.len * 0.22]] : [[0, c0.z - c0.len * 0.05]];
    for (const [x, z] of seats) {
      // Pilot: omuzlu gövde (kapsül), boyun, kask; kask üstünde gözlük, önünde gösterge kaplaması ve nişangâh
      const yb = c0.y + c0.h * 0.02;
      // Kokpit içi: tekne (taban ve yan konsollar) ülkenin iç boyasında, camdan görünür (2026-12-19; eskiden koyu gri)
      dark.push(painted(new THREE.BoxGeometry(c0.w * 1.7, 0.06, c0.len * 0.8).translate(x, c0.y - 0.12, z), () => inner, 0.15));
      for (const k of [1, -1]) dark.push(painted(new THREE.BoxGeometry(0.1 * s, 0.14 * s, c0.len * 0.45).translate(x + k * c0.w * 0.62, c0.y - 0.04, z + 0.1), () => inner, 0.15));
      pilot.push(new THREE.CapsuleGeometry(0.15 * s, 0.16 * s, sg(3), sg(8)).scale(1.45, 1, 0.85).translate(x, yb, z - 0.04));
      pilot.push(new THREE.CylinderGeometry(0.05 * s, 0.06 * s, 0.1 * s, sg(6)).translate(x, yb + 0.19 * s, z - 0.03));
      pilot.push(new THREE.SphereGeometry(0.118 * s, sg(9), sg(7)).scale(1, 1.05, 1.12).translate(x, c0.y + c0.h * 0.42, z - 0.01));
      dark.push(new THREE.BoxGeometry(0.17 * s, 0.045 * s, 0.05 * s).translate(x, c0.y + c0.h * 0.42, z + 0.1 * s));
      dark.push(new THREE.BoxGeometry(0.46 * s, 0.1 * s, 0.22 * s).translate(x, c0.y + c0.h * 0.08, z + 0.52 * s));
      dark.push(new THREE.BoxGeometry(0.07 * s, 0.12 * s, 0.07 * s).translate(x, c0.y + c0.h * 0.08 + 0.1 * s, z + 0.5 * s));
      dark.push(new THREE.BoxGeometry(0.34 * s, 0.32 * s, 0.04).translate(x, c0.y + c0.h * 0.38, z - 0.2 * s));
    }
  }
  const single = spec.engines === 1 && spec.engine.kind !== 'jet';
  if (c0 && single && spec.year < 1950 && !def.ownMast) {
    const zm = c0.z - c0.len * 0.5 - 0.2;
    const top = probe.vertical(0, zm, true);
    if (top) {
      const base = top.point.clone();
      const tip = new THREE.Vector3(0, base.y + (c0.bubble ? 0.55 : 0.42), zm - (c0.bubble ? 0.25 : 0.12));
      dark.push(rod(base.clone().setY(base.y - 0.05), tip, c0.bubble ? 0.012 : 0.022));
      const f = fins.find((q) => Math.abs(q.x) < 0.3);
      if (!c0.bubble && f) dark.push(rod(tip, new THREE.Vector3(0, f.yTop - 0.08, f.zTop), 0.006, 3));
    }
  }
  if (spec.engine.kind !== 'jet' && !def.ownPitot) {
    const x = half * 0.8;
    const ch = probe.chord(x, bb.max.z, bb.min.z);
    const bot = ch ? probe.vertical(x, ch[0] - 0.2, false) : null;
    if (ch && bot) dark.push(rod(new THREE.Vector3(x, bot.point.y - 0.05, ch[0] - 0.25), new THREE.Vector3(x, bot.point.y - 0.05, ch[0] + 0.45), 0.018, 4));
  }
  for (const g of spec.guns) {
    const cannon = g.caliber === 'cannon';
    const count = Number(/^(\d+) ×/.exec(g.name)?.[1] ?? 1);
    if (g.mount === 'wing' || g.mount === 'root') {
      if (def.flushGuns) continue;
      const per = g.paired ? Math.ceil(count / 2) : count;
      for (let k = 0; k < per; k++) {
        const x = Math.abs(g.x || half * 0.4) + (k - (per - 1) / 2) * (cannon ? 0.45 : 0.22);
        const ch = probe.chord(x, bb.max.z, bb.min.z);
        if (!ch) continue;
        const t = probe.vertical(x, ch[0] - 0.25, true);
        const b = probe.vertical(x, ch[0] - 0.25, false);
        if (!t || !b) continue;
        const y = (t.point.y + b.point.y) / 2;
        for (const s of g.paired ? [1, -1] : [Math.sign(g.x) || 1]) {
          dark.push(rod(new THREE.Vector3(x * s, y, ch[0] - 0.3), new THREE.Vector3(x * s, y, ch[0] + (cannon ? 0.75 : 0.18)), cannon ? 0.042 : 0.016, 6));
        }
      }
    } else if (g.mount === 'hub' && def.props[0]) {
      const p = def.props[0];
      dark.push(rod(new THREE.Vector3(p.x ?? 0, p.y ?? 0, p.z), new THREE.Vector3(p.x ?? 0, p.y ?? 0, p.z + 0.36), 0.032, 6));
    }
  }
  return { dark, pilot, navRed, navGreen };
}

/**
 * Blender dokusu beklenen türün yordamsal kurulumu (2026-12-13): doku gelince yalnız boyalı geometri ve kaplama değişir, model
 * baştan kurulmaz. Eskiden yeni tür ilk göründüğünde iki kez kuruluyordu (kodla boyalı, sonra dokulu; her biri telefonda ~150–200 ms
 * takılma). Dokulu model türetilince silinir (kodla kurulan gövde bellekte kalmasın). MiG-15 burada değil: gövdesi Blender'da
 * kurulu, tanımı (defineModel) glb'ye bağlı.
 */
type BaseModel = { c: Omit<CachedModel, 'skin'>; info: SkinInfo };
const bases = new Map<string, BaseModel>();

/** Türün modeli kurulu mu (yoksa ilk kurulum pahalı: gameRenderer.ts yeni türleri kare başına bir kurar). */
export function modelBuilt(kind: string, detail: number): boolean {
  const key = `${kind}|${detail}`;
  return geoCache.has(key) || bases.has(key);
}

function cached(kind: string, detail: number): CachedModel {
  const key = `${kind}|${detail}`;
  let c = geoCache.get(key);
  if (c) return c;
  const base = bases.get(key) ?? baseModel(kind, detail);
  bases.delete(key);
  c = { ...base.c, skin: markSkin(bakedSkin(kind, detail, skinMaterial(base.info, detail))) };
  // Blender'da dokulanmış uçak: boyalı geometri UV'li olanla değişir (aynı şekil; yalnız yüksek ayrıntıda)
  const sk = detail ? glbSkin.get(kind) : undefined;
  if (sk) {
    c.solid = sk.geos.get('solid') ?? c.solid;
    c.solidLod = sk.geos.get('solidlod') ?? null;
    // Takım kapakları kodla olduğu gibi gövdeye uzar (fitDoors)
    const fix = c.doorFix;
    c.joints = c.joints.map((j) => ({
      ...j, solid: fitBakedDoor(sk.geos.get(`j${j.name}`), fix.get(j.name)) ?? j.solid, solidLod: fitBakedDoor(sk.geos.get(`j${j.name}lod`), fix.get(j.name)) ?? null,
    }));
  } else if (detail && SKIN_KINDS.has(kind)) bases.set(key, base);
  geoCache.set(key, c);
  return c;
}

/** Modelin yordamsal kurulumu (kaplama malzemesi ve Blender geometrisi cached()'te). */
function baseModel(kind: string, detail: number): BaseModel {
  // Yerleşim yoklamaları (arma, takım, egzoz, namlu) düşük ayrıntılı geometride: sonuç aynı, ışın testi çok daha az
  const low = detail ? cached(kind, 0) : null;
  const gearRec: GearRec = { wheels: [], points: [] };
  gearSink = gearRec;
  DETAIL = detail;
  if (detail) RAD_SPOTS.delete(kind);
  RES = detail ? HIRES[kind] ?? 1 : 1;
  // Düşük ayrıntıda ayrıntılı uçakların parça sayısı çok: profil noktaları da azalır
  setAirfoilRes(detail ? Math.round(10 * RES) : HIRES[kind] ? 7 : 10);
  frameSink = [];
  canopySink = [];
  finSink = [];
  tailLift = () => 0;
  modelKind = kind;
  const def = defineModel(kind);
  tailLift = () => 0;
  const frames = frameSink;
  const canopies = canopySink;
  const finRecs = finSink;
  frameSink = [];
  canopySink = [];
  finSink = [];
  const jointOf = (g: Geo) => g.userData.joint as JointTag | undefined;
  const split = (list: Geo[]) => {
    const out: Record<Part, Geo[]> = { body: [], glass: [], dark: [], pilot: [] };
    for (const g of list) out[partOf(g)].push(g);
    return out;
  };
  const byPart = split(def.solids.filter((g) => !jointOf(g)));
  const solid = merge(byPart.body);
  solid.computeBoundingBox();
  const bb = solid.boundingBox!;
  const all = merge(def.solids);
  const probe = low ? low.probe : new Probe(all);
  const bodyProbe = low ? low.bodyProbe : new Probe(solid);
  const spec = specOfModel(kind);
  const ex = exhausts(probe, bb, spec, def.props, def.soot);
  const extra = detail ? smallParts(probe, bb, spec, def, canopies, finRecs) : { dark: [], pilot: [], navRed: [], navGreen: [] };
  // Pervane: ülkenin boyası; geç dönem palaları geniş (tek motorlu avcıda kürek pala)
  const ppaint = propPaint(kind, MODEL_NATION[kind] ?? nationOf(spec?.origin));
  const late = spec ? THREE.MathUtils.clamp((spec.year - 1941) / 4, 0, 1) : 0;
  const pwide = 1 + (spec?.engines === 1 ? 0.32 : 0.12) * late;
  const info: SkinInfo = {
    livery: LIVERIES[kind] ?? FALLBACK_LIVERY, noseZ: bb.max.z, span: bb.max.x * 2, soot: ex.soot,
    marks: markSpots(probe, bodyProbe, bb, finRecs, def), nation: MODEL_NATION[kind] ?? nationOf(spec?.origin),
  };
  // Katlanır takımın bacakları ve hava frenleri eklem olur. Takım gövdeye oturur: bacak uçları, kuyruk ve burun tekeri, kapaklar
  gearProbe = bodyProbe;
  const gearAll = landingGear(probe, bb, spec, kind);
  refitGear(def.solids, spec, gearRec);
  byPart.dark = def.solids.filter((g) => !jointOf(g) && partOf(g) === 'dark');
  const doorFix = fitDoors([...gearAll, ...def.solids]);
  gearProbe = null;
  const gear = gearAll.filter((g) => !jointOf(g));
  const extraJoints = [...gearAll.filter((g) => jointOf(g)), ...(skinOf(kind) === 'mig15' ? airbrakes() : [])];
  // MiG-15'in Blender modelinde kodla kurulan boyalı parçalar (takım kapakları, hava frenleri) pişmiş normal ve AO atlasını
  // kendi UV'leriyle okuyordu (kapakta karışık desen): UV'leri atlasın boş köşesinde (düz normal, beyaz AO)
  if (detail && glbMig && skinOf(kind) === 'mig15') for (const g of [...gearAll, ...extraJoints]) if (partOf(g) === 'body') blankUv(g);
  const opt = (g?: Geo[]) => (g && g.length ? merge(g) : null);
  all.computeBoundingSphere();
  const dark = LOOK.dark[detail];
  // Takımın boyası: uçağın alt rengi, biraz koyu (gölgede kalan bacak gövdeden ayrılsın)
  const paint = new THREE.Color(info.livery.under).multiplyScalar(0.9 * (info.livery.tone ?? 1)).getHex();
  // Eklemler: model tanımındakiler ve pervaneler (palalar göbek çevresinde döner)
  const jointGeos = [...def.solids.filter((g) => jointOf(g)), ...extraJoints, ...def.props.flatMap((p, i) => joint(`pervane${i}`, [p.x ?? 0, p.y ?? 0, p.z], [bladeSet(p, ppaint, pwide)]))];
  const joints: JointModel[] = [...new Set(jointGeos.map((g) => jointOf(g)!.name))].map((name) => {
    const list = jointGeos.filter((g) => jointOf(g)!.name === name);
    const j = jointOf(list[0])!;
    const bp = split(list);
    return {
      name, pivot: new THREE.Vector3(...j.pivot), big: j.big, axis: j.axis ? new THREE.Vector3(...j.axis).normalize() : null, solid: opt(bp.body), glass: opt(bp.glass),
      detail: detailGeo([...gearLooks(bp.dark, dark, detail, paint), { geos: bp.pilot, ...LOOK.pilot }]),
    };
  });
  const c: Omit<CachedModel, 'skin'> = {
    solid,
    glass: opt(byPart.glass),
    detail: detailGeo([
      ...gearLooks([...byPart.dark, ...frames, ...ex.geos, ...extra.dark], dark, detail, paint),
      { geos: [...byPart.pilot, ...extra.pilot], ...LOOK.pilot },
      { geos: extra.navRed, ...LOOK.navRed },
      { geos: extra.navGreen, ...LOOK.navGreen },
    ]),
    engines: detailGeo([{ geos: radialFaces(kind, spec), ...dark }]),
    joints,
    disc: discGeo(def.props),
    propTip: ppaint.tip,
    gear: opt(gear),
    props: def.props,
    emitters: def.emitters ? def.emitters.map((e) => new THREE.Vector3(...e)) : contrailEmitters(bb, spec, def.props),
    lights: def.lights ?? [],
    length: bb.max.z - bb.min.z,
    radius: all.boundingSphere!.radius,
    probe,
    bodyProbe,
    bb,
    gearRec,
    doorFix,
  };
  gearSink = null;
  DETAIL = 1;
  RES = 1;
  setAirfoilRes(10);
  return { c, info };
}

/**
 * Kanopi camı: koyu iç, bakış açısına göre gökyüzü yansıması (Fresnel: dik bakınca içi ve pilot görünür, sıyırarak
 * bakınca gök) ve güneş parlaması (Phong). Yansıyan renk gök kubbesiyle aynı işlevden; aşağı bakan yüz yeri yansıtır.
 */
function glassMaterial(detail: number): THREE.Material {
  const m = new THREE.MeshPhongMaterial({
    color: 0x3e4e5e, specular: 0xffffff, shininess: 90, flatShading: !detail, side: THREE.DoubleSide, transparent: !!detail,
  });
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${ATMO_PARS}`)
      .replace('#include <opaque_fragment>', /* glsl */ `
        vec3 gN = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
        vec3 gV = normalize( ( vec4( - vViewPosition, 0.0 ) * viewMatrix ).xyz );
        vec3 gR = reflect( gV, gN );
        vec3 env = mix( atmoSky( gR ), vec3( 0.06, 0.08, 0.05 ), smoothstep( 0.0, -0.3, gR.y ) );
        float fres = 0.38 + 0.62 * pow( 1.0 - clamp( dot( - gV, gN ), 0.0, 1.0 ), 3.0 );
        outgoingLight = mix( outgoingLight, env, fres * 0.9 );
        diffuseColor.a = mix( 0.35, 0.97, fres );
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `canopyGlass-${detail}`;
  return m;
}
const GLASS = [glassMaterial(0), glassMaterial(1)];

/** Pervane diski dokusu (pala sayısına ve uç rengine göre): saydam göbek, soluk bulanık palalar, uç halkası (uç işareti olan ülkelerde). */
const discTex = new Map<string, THREE.Texture>();
function propDiscTexture(blades: number, tip: number | null = 0xd9b02c): THREE.Texture {
  const key = `${blades}|${tip}`;
  let t = discTex.get(key);
  if (t) return t;
  const S = 128;
  const cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const g = cv.getContext('2d')!;
  const c = S / 2;
  // Bulanık pala izi: pala sayısı kadar yumuşak dilim
  for (let i = 0; i < blades; i++) {
    const a = (i / blades) * Math.PI * 2;
    const grd = g.createRadialGradient(c, c, S * 0.08, c, c, S * 0.47);
    grd.addColorStop(0, 'rgba(40,38,44,0)');
    grd.addColorStop(0.25, 'rgba(40,38,44,0.32)');
    grd.addColorStop(1, 'rgba(40,38,44,0.17)');
    g.fillStyle = grd;
    g.beginPath();
    g.moveTo(c, c);
    g.arc(c, c, S * 0.47, a - 0.55, a + 0.55);
    g.closePath();
    g.fill();
  }
  // Genel bulanıklık ve uç halkası (uç işaretsiz pervanede yok)
  const base = g.createRadialGradient(c, c, S * 0.06, c, c, S * 0.5);
  base.addColorStop(0, 'rgba(40,38,44,0)');
  base.addColorStop(0.2, 'rgba(40,38,44,0.10)');
  base.addColorStop(0.86, 'rgba(40,38,44,0.10)');
  if (tip !== null) {
    const rgb = `${(tip >> 16) & 255},${(tip >> 8) & 255},${tip & 255}`;
    base.addColorStop(0.88, `rgba(${rgb},0.45)`);
    base.addColorStop(0.96, `rgba(${rgb},0.32)`);
    base.addColorStop(1, `rgba(${rgb},0)`);
  } else base.addColorStop(1, 'rgba(40,38,44,0.04)');
  g.fillStyle = base;
  g.fillRect(0, 0, S, S);
  t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  discTex.set(key, t);
  return t;
}
/** Pervane diskinin yavaş dönüşü (radyan; çizici her karede ilerletir, bütün disklerde ortak). navLit: seyir lambalarının camı (1 yanık; yalnız satın alma hangarında söner, reveal.ts). */
export const propU = { discSpin: { value: 0 }, navLit: { value: 1 } };

const discMats = new Map<string, THREE.Material>();
/**
 * Bir uçağın bütün pervane diskleri tek ağda (motor başına bir çizim yerine bir). Dönüş dokuda: disk başına evre
 * kayması (pdi: motor numarası; ileride motor başına söndürme de bununla yapılır).
 */
function discMaterial(blades: number, tip: number | null = 0xd9b02c): THREE.Material {
  const key = `${blades}|${tip}`;
  let m = discMats.get(key);
  if (!m) {
    // Işıklı: gece ve gölgede disk de kararır
    // Düz daire: çift yüzlü saydam malzeme tek geçişte çizilir (iki geçiş yalnız kapalı saydam cisimde gerekir)
    m = new THREE.MeshLambertMaterial({
      map: propDiscTexture(blades, tip), transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true,
    });
    m.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      Object.assign(shader.uniforms, propU);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nattribute float pdi;\nuniform float discSpin;')
        .replace('#include <uv_vertex>', /* glsl */ `#include <uv_vertex>
          float dsA = discSpin + pdi * 2.1;
          vMapUv = mat2( cos( dsA ), sin( dsA ), - sin( dsA ), cos( dsA ) ) * ( vMapUv - 0.5 ) + 0.5;`);
    };
    m.customProgramCacheKey = () => 'propDisc';
    discMats.set(key, m);
  }
  return m;
}

/** İniş takımı (yerde ve son yaklaşmada görünür): koyu metal. */
const DARK = [
  new THREE.MeshLambertMaterial({ color: 0x4a4850, flatShading: true, side: THREE.DoubleSide }),
  new THREE.MeshPhongMaterial({ color: 0x38373c, specular: 0x3a3a3a, shininess: 36, side: THREE.DoubleSide }),
];

/**
 * Küçük parçalar tek ağda (koyu metal parçalar, pervane palaları, pilot, seyir lambaları): renk ve görünüş köşede.
 * dk.x kendinden ışıklı (seyir lambası: gece de görünür, ışıksız malzemeyle aynı), dk.y parlaklık (metal 1, deri
 * başlık ve ceket 0: Lambert ile aynı). Eskiden dört malzeme, dört çizimdi.
 */
function detailMaterial(detail: number): THREE.Material {
  if (!detail) return new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide });
  const m = new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0x3a3a3a, shininess: 36, side: THREE.DoubleSide });
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    shader.uniforms.navLit = propU.navLit;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 dk;\nvarying vec2 vDk;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvDk = dk;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float navLit;\nvarying vec2 vDk;')
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= vDk.y;')
      .replace('#include <opaque_fragment>', 'outgoingLight = mix( outgoingLight, diffuseColor.rgb, vDk.x * navLit );\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'acDetail';
  return m;
}
const DETAIL_MAT = [detailMaterial(0), detailMaterial(1)];

/** Ayrıntı ağındaki görünüşler: koyu metal (ayrıntı düzeyine göre ton), pilot, seyir lambaları. */
const LOOK = {
  dark: [{ color: 0x4a4850, glow: 0, shine: 1 }, { color: 0x38373c, glow: 0, shine: 1 }],
  pilot: { color: 0x4d3d2c, glow: 0, shine: 0 },
  navRed: { color: 0xff3b2a, glow: 1, shine: 0 },
  navGreen: { color: 0x3bff6a, glow: 1, shine: 0 },
};

/**
 * Koyu parçaların görünüşleri: etiketsizler koyu metal (dark); takım parçaları gearShade etiketine göre: lastik kara ve mat, piston
 * krom (parlama dk.y ile güçlü), bacak, destek ve jant uçağın alt renginde (paint). Renk köşelere yazılır (detailGeo), malzeme aynı.
 */
function gearLooks(geos: Geo[], dark: { color: number; glow: number; shine: number }, detail: number, paint: number): { geos: Geo[]; color: number; glow: number; shine: number }[] {
  const by: Partial<Record<GearShade | 'dark', Geo[]>> = {};
  for (const g of geos) (by[(g.userData.shade as GearShade | undefined) ?? 'dark'] ??= []).push(g);
  return [
    { geos: by.dark ?? [], ...dark },
    { geos: by.tyre ?? [], color: detail ? 0x232326 : 0x2f2f32, glow: 0, shine: 0.3 },
    { geos: by.chrome ?? [], color: detail ? 0xc2c7cd : 0xa9afb5, glow: 0, shine: 3 },
    { geos: by.paint ?? [], color: paint, glow: 0, shine: 0.7 },
  ];
}

/** Ayrıntı ağı: parça kümeleri görünüşleriyle (renk ve dk köşelere yazılır), boşsa null. */
function detailGeo(sets: { geos: Geo[]; color: number; glow: number; shine: number }[]): Geo | null {
  const parts: Geo[] = [];
  for (const s of sets) {
    const col = new THREE.Color(s.color);
    for (const g of s.geos) {
      // Kendi boyası olan parça (pervane palaları: köşe rengi ve parlaklığı; indekssiz, sırası cleanGeo'dan sonra aynı)
      const own = g.userData.painted && !g.index ? g : null;
      const c = cleanGeo(g);
      const n = c.getAttribute('position').count;
      const ca = new Float32Array(n * 3);
      const dk = new Float32Array(n * 2);
      const oc = own?.getAttribute('color');
      const os = own?.getAttribute('shine');
      for (let i = 0; i < n; i++) {
        ca[i * 3] = oc ? oc.getX(i) : col.r;
        ca[i * 3 + 1] = oc ? oc.getY(i) : col.g;
        ca[i * 3 + 2] = oc ? oc.getZ(i) : col.b;
        dk[i * 2] = s.glow;
        dk[i * 2 + 1] = os ? os.getX(i) : s.shine;
      }
      c.setAttribute('color', new THREE.BufferAttribute(ca, 3));
      c.setAttribute('dk', new THREE.BufferAttribute(dk, 2));
      parts.push(c);
    }
  }
  if (!parts.length) return null;
  const m = mergeGeometries(parts, false);
  if (!m) throw new Error('ayrıntı birleştirilemedi');
  m.computeBoundingSphere();
  return m;
}

/**
 * Pervane boyası (2026-12-19; eskiden bütün palalar tek koyu gri): RAF ve ABD siyah pala, sarı uç (~10 cm); Luftwaffe RLM 70
 * (siyah-yeşil), uç işaretsiz; Sovyet siyah; Japon ordusu (Ki-) kahve pala, sarı uç; Japon donanması önde çıplak metal, arkada
 * kızıl kahve (pilotun gözünü almasın), ön yüzde uca yakın iki kırmızı şerit.
 */
interface PropPaint { front: number; back: number; tip: number | null; stripes: boolean; shineFront: number; shineBack: number }
function propPaint(kind: string, nation: Nation | null): PropPaint {
  if (nation === 'de') return { front: 0x2b3228, back: 0x262c23, tip: null, stripes: false, shineFront: 0.45, shineBack: 0.35 };
  if (nation === 'su') return { front: 0x1f1f21, back: 0x1b1b1d, tip: null, stripes: false, shineFront: 0.45, shineBack: 0.35 };
  if (nation === 'jp') {
    if (kind.startsWith('ki')) return { front: 0x5a4029, back: 0x4f3824, tip: 0xd9b02c, stripes: false, shineFront: 0.45, shineBack: 0.35 };
    return { front: 0xa3a6a8, back: 0x5c3624, tip: 0xa8291f, stripes: true, shineFront: 1, shineBack: 0.35 };
  }
  return { front: 0x1f1f21, back: 0x1b1b1d, tip: 0xd9b02c, stripes: false, shineFront: 0.45, shineBack: 0.35 };
}

const _bc = new THREE.Color();
/**
 * Profilli, burgulu pervane palası (2026-12-19; eskiden düz levha): kökte yuvarlak sap, ortada geniş, ucu yuvarlak (kürek
 * palada küt); kesitin ön yüzü kamburlu, arka yüzü düz; pala açısı kökte 50°, uçta 18° (yerdeki pervane ince adımda). Yerel
 * eksen: pala +y boyunca, disk xy düzleminde, +z ileri; hücum kenarı −x yanında (oyunda pervane +z çevresinde artı yönde döner).
 * Köşe renkleri boyadan, şerit sınırları kesit istasyonlarında.
 */
function bladeGeo(r: number, wide: number, pt: PropPaint): Geo {
  const ns = DETAIL ? 6 : 4;
  const us = Array.from({ length: ns + 1 }, (_, i) => 0.5 * (1 - Math.cos((Math.PI * i) / ns)));
  // Kesit: ön yüz (kamburlu, emme yüzü) ve arka yüz (düze yakın); kalınlık oranı bire göre
  const half = (u: number) => 5 * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4);
  const paddle = wide > 1.15;
  const shape = (t: number) => {
    if (t < 0.45) return 0.58 + 0.42 * THREE.MathUtils.smoothstep(t, 0.2, 0.45);
    if (t <= 0.8) return 1 - (0.06 * (t - 0.45)) / 0.35;
    const k = (t - 0.8) / 0.205;
    return 0.94 * Math.sqrt(Math.max(0.02, 1 - (paddle ? k ** 4 : k * k)));
  };
  const cmax = 0.155 * wide * r;
  // İstasyonlar: uç şeridinin ve donanma şeritlerinin sınırları dahil
  const base = DETAIL ? [0.2, 0.3, 0.42, 0.55, 0.68, 0.8, 0.89, 0.95, 1] : [0.2, 0.36, 0.58, 0.79, 0.93, 1];
  const cuts: number[] = [];
  const band = Math.min(0.1, r * 0.07) / r;
  if (pt.stripes) for (const d of [0.05, 0.085, 0.12, 0.155]) cuts.push(1 - d / r);
  else if (pt.tip !== null) cuts.push(1 - band);
  const ts = [...new Set([...base, ...cuts].map((t) => Math.round(t * 1e4) / 1e4))].filter((t) => t >= 0.2 && t <= 1).sort((a, b) => a - b);
  const zone = (t: number, front: boolean): number => {
    const d = (1 - t) * r;
    if (pt.stripes) return front && ((d > 0.05 && d < 0.085) || (d > 0.12 && d < 0.155)) ? pt.tip! : front ? pt.front : pt.back;
    if (pt.tip !== null && t > 1 - band) return pt.tip;
    return front ? pt.front : pt.back;
  };
  const L = 2 * ns;
  const pos: number[] = [];
  for (const t of ts) {
    const c = cmax * shape(t);
    const tr = 0.22 - (0.15 * (t - 0.2)) / 0.8;
    const beta = THREE.MathUtils.degToRad(18 + 32 * ((1 - t) / 0.8) ** 1.3);
    const D = [Math.cos(beta), -Math.sin(beta)];
    const N = [Math.sin(beta), Math.cos(beta)];
    const at = (u: number, v: number) => {
      const a = (u - 0.3) * c;
      pos.push(a * D[0] + v * N[0], t * r, a * D[1] + v * N[1]);
    };
    for (let i = 0; i <= ns; i++) at(us[i], tr * c * half(us[i]) * 1.85);
    for (let i = ns - 1; i >= 1; i--) at(us[i], -tr * c * half(us[i]) * 0.15);
  }
  const idx: number[] = [];
  for (let s = 0; s < ts.length - 1; s++) {
    for (let e = 0; e < L; e++) {
      const a = s * L + e;
      const b = s * L + ((e + 1) % L);
      idx.push(a, b, b + L, a, b + L, a + L);
    }
  }
  // Uç kapağı (son kesitin yelpazesi)
  const last = (ts.length - 1) * L;
  const cx = [0, 0, 0];
  for (let e = 0; e < L; e++) for (let q = 0; q < 3; q++) cx[q] += pos[(last + e) * 3 + q] / L;
  const centre = pos.length / 3;
  pos.push(cx[0], cx[1] + r * 0.004, cx[2]);
  for (let e = 0; e < L; e++) idx.push(last + e, centre, last + ((e + 1) % L));
  const g0 = new THREE.BufferGeometry();
  g0.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g0.setIndex(idx);
  g0.computeVertexNormals();
  const g = g0.toNonIndexed();
  // Renk üçgen başına: istasyon aralığının ortası ve yüzü (ön: kesit döngüsünün ilk ns kenarı)
  const tri = g.getAttribute('position').count / 3;
  const col = new Float32Array(tri * 9);
  const shine = new Float32Array(tri * 3);
  const seg = (ts.length - 1) * L * 2;
  for (let k = 0; k < tri; k++) {
    let hex: number;
    let front: boolean;
    if (k < seg) {
      const s = Math.floor(k / (2 * L));
      const e = Math.floor((k % (2 * L)) / 2);
      front = e < ns;
      hex = zone((ts[s] + ts[s + 1]) / 2, front);
    } else {
      front = true;
      hex = zone(1, (k - seg) < ns);
    }
    _bc.set(hex);
    for (let v = 0; v < 3; v++) {
      col[k * 9 + v * 3] = _bc.r;
      col[k * 9 + v * 3 + 1] = _bc.g;
      col[k * 9 + v * 3 + 2] = _bc.b;
      shine[k * 3 + v] = hex === pt.front ? pt.shineFront : pt.shineBack;
    }
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setAttribute('shine', new THREE.BufferAttribute(shine, 1));
  // Kök sapı: göbeğin içinden kesitin içine uzanan yuvarlak boru (arka yüz rengi)
  const shank = new THREE.CylinderGeometry(r * 0.03, r * 0.034, r * 0.2, DETAIL ? 8 : 6, 1, true).translate(0, r * 0.14, 0).toNonIndexed();
  shank.deleteAttribute('uv');
  const sn = shank.getAttribute('position').count;
  _bc.set(pt.back);
  shank.setAttribute('color', new THREE.BufferAttribute(new Float32Array(sn * 3).map((_, i) => (i % 3 === 0 ? _bc.r : i % 3 === 1 ? _bc.g : _bc.b)), 3));
  shank.setAttribute('shine', new THREE.BufferAttribute(new Float32Array(sn).fill(pt.shineBack), 1));
  const m = mergeGeometries([g, shank], false);
  if (!m) throw new Error('pala birleştirilemedi');
  return m;
}

/**
 * Radyatör ve yağ soğutucu yüzü (2026-12-19; eskiden kanalın dibinde düz koyu disk): disk dipte kalır (back kadar geriye
 * itilebilir, aradaki kanal duvarıyla), önünde petek: dikey kanatçıklar tam derinlikte (depth), yatay borular yarı derinlikte,
 * iki üç kalın ayırıcı ve dış çerçeve; kanatçıkların ön kenarı açık renk (önden bakınca ızgara seçilir). Dış hat diskin
 * kenarından (dikey ve yatay taramayla), petek hattın içinde kalır. Renk köşede (painted). Düşük ayrıntıda yalnız disk.
 * Disk yönü (facing) normalinden: ön yüzü ağza bakar.
 */
/**
 * Elips ağızlı soğutucu (çene radyatörü, kanat kökü yağ soğutucusu): ağzın koyu kabuğu (yassı küre) ve ayrıntılı modelde
 * önünde petek (radFace). Kabuk ayrıntıda sığlaşır, petek onun önünde kalsın; düşük ayrıntıda yalnız eski kabuk.
 */
function ellipseRad(cx: number, cy: number, z: number, rx: number, ry: number, rz: number, hull?: JetHull): Geo[] {
  const shell = tag(new THREE.SphereGeometry(1, sg(10), sg(6)).scale(rx, ry, DETAIL ? rz * 0.35 : rz).translate(cx, cy, z), 'dark');
  if (!DETAIL) return [shell];
  // Gövdenin içinden geçen ağızda petek gövdenin alt yüzünün altında kalır (yoksa kanatçık uçları kaportanın önünden taşıyordu)
  const zf = z + rz * 0.7;
  const pt = (a: number): [number, number] => {
    const x = cx + Math.cos(a) * rx * 0.88;
    let y = cy + Math.sin(a) * ry * 0.88;
    if (hull) y = Math.min(y, hull.botY(z, x) - 0.025, hull.botY(zf, x) - 0.025);
    return [x, y];
  };
  const n = 28;
  const ring = Array.from({ length: n }, (_, i) => pt((i / n) * Math.PI * 2));
  const ys = ring.map((p) => p[1]);
  const my = (Math.min(...ys) + Math.max(...ys)) / 2;
  const pos: number[] = [];
  for (let i = 0; i < n; i++) {
    const a = ring[i];
    const b = ring[(i + 1) % n];
    pos.push(cx, my, z, a[0], a[1], z, b[0], b[1], z);
  }
  const d = new THREE.BufferGeometry();
  d.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  d.computeVertexNormals();
  return [shell, radFace(d, 0, rz * 0.7)];
}

const RAD_SPOTS = new Map<string, { x: number; y: number; z: number; facing: number; size: number }[]>();
/** Ayrıntılı modeldeki soğutucu yüzlerinin yeri (radFace; yakın çekim aracı tools/ucak/yakin.ts okur). */
export function radiatorSpots(kind: string): { x: number; y: number; z: number; facing: number; size: number }[] {
  return RAD_SPOTS.get(kind) ?? [];
}

function radFace(disc: Geo, back = 0, depth = 0.06): Geo {
  if (!DETAIL) return tag(disc, 'dark');
  const g = disc.index ? disc.toNonIndexed() : disc;
  const pa = g.getAttribute('position');
  const na = g.getAttribute('normal');
  const s = (na ? na.getZ(0) : 1) >= 0 ? 1 : -1;
  const cx = pa.getX(0);
  const cy = pa.getY(0);
  let z0 = 0;
  for (let i = 0; i < pa.count; i++) z0 += pa.getZ(i) / pa.count;
  const ring: [number, number][] = [];
  for (let t = 0; t < pa.count; t += 3) ring.push([pa.getX(t + 1), pa.getY(t + 1)]);
  ring.sort((a, b) => Math.atan2(a[1] - cy, a[0] - cx) - Math.atan2(b[1] - cy, b[0] - cx));
  const pos: number[] = [];
  const col: number[] = [];
  const shn: number[] = [];
  const quad = (p: number[][], c: number, sh: number) => {
    _bc.set(c);
    for (const i of [0, 1, 2, 0, 2, 3]) {
      pos.push(p[i][0], p[i][1], p[i][2]);
      col.push(_bc.r, _bc.g, _bc.b);
      shn.push(sh);
    }
  };
  const zb = z0 - s * back;
  // Dip (disk geriye itilmiş) ve kanal duvarı (diskin eski yerinden dibe)
  for (let t = 0; t < pa.count; t += 3) {
    _bc.set(0x161618);
    for (let k = 0; k < 3; k++) {
      pos.push(pa.getX(t + k), pa.getY(t + k), zb);
      col.push(_bc.r, _bc.g, _bc.b);
      shn.push(0.15);
    }
  }
  if (back > 0.001) {
    for (let i = 0; i < ring.length; i++) {
      const [ax, ay] = ring[i];
      const [bx, by] = ring[(i + 1) % ring.length];
      quad([[ax, ay, z0], [bx, by, z0], [bx, by, zb], [ax, ay, zb]], 0x1e1e21, 0.2);
    }
  }
  // Tarama: dikey (x'te) ya da yatay (y'de) doğrunun dış hatla kesiştiği en alçak ve en yüksek nokta
  const span = (v: number, axis: 0 | 1): [number, number] | null => {
    let lo = Infinity;
    let hi = -Infinity;
    for (let i = 0; i < ring.length; i++) {
      const a = ring[i];
      const b = ring[(i + 1) % ring.length];
      if ((a[axis] - v) * (b[axis] - v) > 0 || a[axis] === b[axis]) continue;
      const o = a[1 - axis] + ((v - a[axis]) * (b[1 - axis] - a[1 - axis])) / (b[axis] - a[axis]);
      lo = Math.min(lo, o);
      hi = Math.max(hi, o);
    }
    return hi - lo > 0.012 ? [lo + 0.004, hi - 0.004] : null;
  };
  const xs = ring.map((p) => p[0]);
  const ys = ring.map((p) => p[1]);
  const x0 = Math.min(...xs);
  const x1 = Math.max(...xs);
  const y0 = Math.min(...ys);
  const y1 = Math.max(...ys);
  const pitch = THREE.MathUtils.clamp(Math.max(x1 - x0, y1 - y0) / 30, 0.014, 0.03);
  const zf = zb + s * depth;
  const zh = zb + s * depth * 0.6;
  let spots = RAD_SPOTS.get(modelKind);
  if (!spots) RAD_SPOTS.set(modelKind, (spots = []));
  spots.push({ x: (x0 + x1) / 2, y: (y0 + y1) / 2, z: z0, facing: s, size: Math.max(x1 - x0, y1 - y0) });
  const EDGE = 0x5a5c62;
  const FIN = 0x34353a;
  // Dikey kanatçıklar: yan yüz ve ön kenar (3 mm)
  for (let x = x0 + pitch * 0.5; x < x1; x += pitch) {
    const sp = span(x, 0);
    if (!sp) continue;
    const [lo, hi] = sp;
    quad([[x, lo, zb], [x, hi, zb], [x, hi, zf], [x, lo, zf]], FIN, 0.5);
    quad([[x - 0.0015, lo, zf], [x + 0.0015, lo, zf], [x + 0.0015, hi, zf], [x - 0.0015, hi, zf]], EDGE, 0.9);
  }
  // Yatay borular (yarı derinlikte) ve kalın ayırıcılar (tam derinlikte, 2–3 tane)
  for (let y = y0 + pitch * 0.5; y < y1; y += pitch) {
    const sp = span(y, 1);
    if (!sp) continue;
    const [lo, hi] = sp;
    quad([[lo, y, zb], [hi, y, zb], [hi, y, zh], [lo, y, zh]], FIN, 0.5);
    quad([[lo, y - 0.0012, zh], [hi, y - 0.0012, zh], [hi, y + 0.0012, zh], [lo, y + 0.0012, zh]], EDGE, 0.8);
  }
  const bars = y1 - y0 > 0.3 ? 3 : y1 - y0 > 0.14 ? 2 : 1;
  for (let k = 1; k <= bars; k++) {
    const y = y0 + ((y1 - y0) * k) / (bars + 1);
    const sp = span(y, 1);
    if (!sp) continue;
    const [lo, hi] = sp;
    quad([[lo, y - 0.006, zf], [hi, y - 0.006, zf], [hi, y + 0.006, zf], [lo, y + 0.006, zf]], 0x4a4b50, 0.7);
    quad([[lo, y, zb], [hi, y, zb], [hi, y, zf], [lo, y, zf]], 0x2c2d31, 0.5);
  }
  // Çerçeve: dış hattın 1,2 cm içine ön yüzde şerit
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i];
    const b = ring[(i + 1) % ring.length];
    const ins = (p: [number, number]) => {
      const dx = cx - p[0];
      const dy = cy - p[1];
      const l = Math.hypot(dx, dy) || 1;
      return [p[0] + (dx / l) * 0.012, p[1] + (dy / l) * 0.012];
    };
    const ai = ins(a);
    const bi = ins(b);
    quad([[a[0], a[1], zf], [b[0], b[1], zf], [bi[0], bi[1], zf], [ai[0], ai[1], zf]], 0x3e3f44, 0.7);
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  out.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  out.setAttribute('shine', new THREE.Float32BufferAttribute(shn, 1));
  out.computeVertexNormals();
  out.userData.painted = true;
  return tag(out, 'dark');
}

/** Köşe renkli (boyalı) parça: renk konuma göre, parlaklık sabit (detailGeo korur; indekssiz, uv'siz). */
function painted(g: Geo, colorOf: (p: THREE.Vector3) => number, shine: number): Geo {
  const n = g.index ? g.toNonIndexed() : g;
  if (n.getAttribute('uv')) n.deleteAttribute('uv');
  const pa = n.getAttribute('position');
  const col = new Float32Array(pa.count * 3);
  const v = new THREE.Vector3();
  for (let i = 0; i < pa.count; i++) {
    _bc.set(colorOf(v.fromBufferAttribute(pa, i)));
    col[i * 3] = _bc.r;
    col[i * 3 + 1] = _bc.g;
    col[i * 3 + 2] = _bc.b;
  }
  n.setAttribute('color', new THREE.BufferAttribute(col, 3));
  n.setAttribute('shine', new THREE.BufferAttribute(new Float32Array(pa.count).fill(shine), 1));
  n.userData.painted = true;
  return n;
}

// ---------------------------------------------------------------- yıldız motor yüzü

/**
 * Yıldız motorlu uçakta kaporta ağzının içindeki motor (2026-12-19; eskiden düz koyu disk ya da 10 cm'lik kutular): kanatlı silindir
 * gövdeleri, alüminyum silindir kapakları ve külbütör kutuları, çift itme çubukları, ateşleme halkası, dişli kutusu; çift sıralıda
 * arka sıranın kapakları ön silindirlerin arasından görünür. Düzen motor adından (radialLayout). Bristol'ün gömlek supaplı
 * motorlarında (Hercules, Centaurus) itme çubuğu ve külbütör yok, kapak yuvarlak; BMW 801'in önünde 12 kanatlı soğutma fanı;
 * ASh-82FN ve M-63'ün ağzında yarı açık kapakçık halkası. Yerleşim modelden ölçülüp tabloya yazıldı (RADIAL_FACES; ölçüm
 * tools/ucak/yakin.mjs --motor-olc). Yalnız ayrıntılı modelde, detay ağında (pişirilmez; uzakta çizilmez).
 */
let radialOn = true;
/** Ölçüm aracı için: motor yüzü kapalı modelde ölçülür. */
export function setRadialFaces(on: boolean): void {
  radialOn = on;
}
/** Kurulan modelin türü (radialFace ve crudeCyl için baseModel yazar). */
let modelKind = '';
/**
 * Pervane sırasıyla motor başına: [eksen x, eksen y, motor yüzünün z'si (koyu disk), ağzın iç yarıçapı, diskten ağzın önüne
 * derinlik, ortadaki göbek silindirinin yarıçapı, göbeğin diskten öne çıkışı].
 */
const RADIAL_FACES: Record<string, [number, number, number, number, number, number, number][]> = {
  b25: [[2.96, -0.093, 4.21, 0.575, 0.116, 0.205, 0.116], [-2.96, -0.093, 4.21, 0.575, 0.116, 0.205, 0.116]],
  b29: [[4.38, 0, 8.532, 0.6, 0.08, 0.25, 0.08], [-4.38, 0, 8.532, 0.6, 0.08, 0.25, 0.08], [9.5, 0.38, 7.892, 0.6, 0.08, 0.25, 0.08], [-9.5, 0.38, 7.892, 0.6, 0.08, 0.25, 0.08]],
  blenheim: [[2.3, 0.4, 2.639, 0.42, 0.094, 0.195, 0.094], [-2.3, 0.4, 2.639, 0.42, 0.094, 0.195, 0.094]],
  f6f: [[0, 0, 2.21, 0.565, 0.082, 0.285, 0.05]],
  f8f: [[0, 0, 2.13, 0.655, 0.086, 0.495, 0.05]],
  beaufighter: [[2.75, -0.28, 2.685, 0.585, 0.164, 0.335, 0.164], [-2.75, -0.28, 2.685, 0.585, 0.164, 0.335, 0.164]],
  ki45: [[2.023, 0, 1.673, 0.435, 0.109, 0.185, 0.109], [-2.023, 0, 1.673, 0.435, 0.109, 0.185, 0.109]],
  p47: [[0, 0, 2.26, 0.505, 0.112, 0.375, 0.04]],
  ki51: [[0, 0, 2.143, 0.475, 0.095, 0.205, 0.095]],
  ki102: [[1.96, -0.3, 1.5, 0.505, 0.124, 0.275, 0.124], [-1.96, -0.3, 1.5, 0.505, 0.124, 0.275, 0.124]],
  d3a: [[0, 0, 2.013, 0.505, 0.094, 0.215, 0.057]],
  sbd: [[0, 0, 2.23, 0.545, 0.079, 0.335, 0.05]],
  d4y: [[0, 0, 2.383, 0.455, 0.095, 0.235, 0.095]],
  sb2c: [[0, 0, 2.14, 0.635, 0.066, 0.405, 0.05]],
  g4m: [[2.911, 0, 3.399, 0.705, 0.065, 0.365, 0.065], [-2.911, 0, 3.399, 0.705, 0.065, 0.365, 0.065]],
  ki67: [[2.8, 0, 2.22, 0.645, 0.129, 0.305, 0.129], [-2.8, 0, 2.22, 0.645, 0.129, 0.305, 0.129]],
  b5n: [[0, 0, 2.397, 0.545, 0.092, 0.245, 0.053]],
  b6n: [[0, 0, 2.76, 0.605, 0.111, 0.285, 0.111]],
  hs129: [[1.915, 0, 1.513, 0.475, 0.114, 0.255, 0.114], [-1.915, 0, 1.513, 0.475, 0.114, 0.255, 0.114]],
  hs123: [[0, 0, 1.44, 0.555, 0.16, 0.415, 0.088]],
  do217: [[2.88, 0, 3, 0.605, 0.213, 0.235, 0.213], [-2.88, 0, 3, 0.605, 0.213, 0.235, 0.213]],
  ki21: [[2.65, 0, 2.742, 0.575, 0.049, 0.415, 0.049], [-2.65, 0, 2.742, 0.575, 0.049, 0.415, 0.049]],
  b17: [[3.05, -0.3, 7.96, 0.58, 0.16, 0.3, 0.1], [-3.05, -0.3, 7.96, 0.58, 0.16, 0.3, 0.1], [6.55, 0.02, 7.42, 0.58, 0.16, 0.3, 0.1], [-6.55, 0.02, 7.42, 0.58, 0.16, 0.3, 0.1]],
  i16: [[0, 0, 1.83, 0.505, 0.068, 0.315, 0.05]],
  a6m: [[0, 0, 1.97, 0.435, 0.085, 0.265, 0.085]],
  a6m5: [[0, 0, 1.97, 0.435, 0.085, 0.265, 0.085]],
  ki44: [[0, 0, 1.589, 0.435, 0.089, 0.285, 0.089]],
  ki84: [[0, 0, 1.94, 0.475, 0.092, 0.275, 0.092]],
  n1k2: [[0, 0, 1.83, 0.505, 0.096, 0.275, 0.096]],
  tu2: [[2.655, -0.18, 2.895, 0.565, 0.115, 0.365, 0.085], [-2.655, -0.18, 2.895, 0.565, 0.115, 0.365, 0.085]],
  la5fn: [[0, 0, 2.019, 0.445, 0.123, 0.305, 0.123]],
  la7: [[0, 0, 2.08, 0.465, 0.086, 0.265, 0.086]],
  f4f: [[0, 0, 1.732, 0.425, 0.199, 0.225, 0.128]],
  halifax: [[3.73, -0.12, 3.265, 0.605, 0.161, 0.335, 0.161], [-3.73, -0.12, 3.265, 0.605, 0.161, 0.335, 0.161], [7.74, 0.26, 2.665, 0.605, 0.161, 0.335, 0.161], [-7.74, 0.26, 2.665, 0.605, 0.161, 0.335, 0.161]],
  seafury: [[0, 0, 1.77, 0.595, 0.08, 0.395, 0.08]],
  f4u: [[0, 0, 2.19, 0.625, 0.069, 0.425, 0.05]],
  ad4: [[0, 0, 2.32, 0.605, 0.079, 0.365, 0.05]],
  a20: [[2.586, -0.086, 1.62, 0.605, 0.128, 0.455, 0.04], [-2.586, -0.086, 1.62, 0.605, 0.129, 0.455, 0.04]],
  a26: [[2.97, 0, 5.484, 0.525, 0.066, 0.395, 0], [-2.97, 0, 5.484, 0.525, 0.066, 0.395, 0]],
};

interface RadialLayout { n: number; rows: number; sleeve: boolean; front: 'none' | 'fan' | 'louvre' }
function radialLayout(name: string): RadialLayout {
  const s = name.toLowerCase();
  const sleeve = /hercules|centaurus/.test(s);
  // Soğutma fanı: BMW 801 ve Raiden'in uzatma milli Kasei 23'ü
  const front: RadialLayout['front'] = /bmw 801|kasei 23/.test(s) ? 'fan' : /ash-82|m-63|m-62/.test(s) ? 'louvre' : 'none';
  if (/r-2800|r-3350|homare|ha-45|nk9h|ha-104|centaurus/.test(s)) return { n: 9, rows: 2, sleeve, front };
  if (/r-1820|bmw 132|m-63|m-62|m-25|mercury/.test(s)) return { n: 9, rows: 1, sleeve, front };
  return { n: 7, rows: 2, sleeve, front };
}

/** Üçgen başına tek renk (ağırlık merkezinden): silindir kanatlarının şeritleri keskin kalsın. */
function paintedFlat(g: Geo, colorOf: (p: THREE.Vector3) => number, shine: number): Geo {
  const n = g.index ? g.toNonIndexed() : g;
  if (n.getAttribute('uv')) n.deleteAttribute('uv');
  const pa = n.getAttribute('position');
  const col = new Float32Array(pa.count * 3);
  const v = new THREE.Vector3();
  const w = new THREE.Vector3();
  for (let t = 0; t + 2 < pa.count; t += 3) {
    v.fromBufferAttribute(pa, t).add(w.fromBufferAttribute(pa, t + 1)).add(w.fromBufferAttribute(pa, t + 2)).multiplyScalar(1 / 3);
    _bc.set(colorOf(v));
    for (let k = 0; k < 3; k++) {
      col[(t + k) * 3] = _bc.r;
      col[(t + k) * 3 + 1] = _bc.g;
      col[(t + k) * 3 + 2] = _bc.b;
    }
  }
  n.setAttribute('color', new THREE.BufferAttribute(col, 3));
  n.setAttribute('shine', new THREE.BufferAttribute(new Float32Array(pa.count).fill(shine), 1));
  n.userData.painted = true;
  return n;
}

/** Eski kaba silindir kutuları: yıldız motor yüzü kurulan ayrıntılı modelde çizilmez (sade modelde kalır; ölçümde de yok). */
function crudeCyl<T>(list: T[]): T[] {
  return DETAIL && (!radialOn || RADIAL_FACES[modelKind]) ? [] : list;
}

/**
 * Bir yıldız motorun yüzü, motor ekseninde (merkez 0, 0; koyu disk z = 0'da, parçalar 0..d arasında, öne +z). R ağzın iç
 * yarıçapı, hub ortadaki göbek silindirinin yarıçapı (yoksa 0) ve öne çıkışı. Silindirler ağız derinliğine sığmazsa önden
 * görünüşleri bozulmadan yassılaşır.
 */
function radialEngineGeo(R: number, d: number, hub: number, hubH: number, L: RadialLayout): Geo {
  const parts: Geo[] = [];
  const top = Math.max(0.025, d - 0.01);
  const add = (g: Geo, c: number, shine: number) => parts.push(painted(g, () => c, shine));
  const C = { barrel: 0x262729, fin: 0x45484b, head: 0x77797c, rocker: 0x4c4f53, rod: 0x6b6e72, crank: 0x35373a, ring: 0x8e9194, fan: 0x323436, louvre: 0x4f5256 };
  const n = L.n;
  const sc = R / 0.5;
  // Dişli kutusu: göbek silindirini de içine alır
  const rc = Math.min(Math.max(hub + 0.01, 0.36 * R), 0.62 * R);
  const crankH = Math.min(top, Math.max(hubH + 0.012, top * 0.75));
  add(new THREE.CylinderGeometry(rc * 0.78, rc, crankH, 16, 1, false).rotateX(Math.PI / 2).translate(0, 0, crankH / 2), C.crank, 0.5);
  // Silindirler önde yer kaplar; fan ve kapakçıkta arkada kalır
  const cylTop = L.front === 'none' ? top : top * 0.5;
  const r0 = rc * 0.96;
  const r2 = Math.min(Math.max(0.86 * R, r0 + 0.3 * R), 0.97 * R);
  const r1 = r0 + (r2 - r0) * 0.66;
  const pitch = (2 * Math.PI * ((r0 + r1) / 2)) / n;
  const wb = Math.min(0.32 * pitch, 0.085 * sc);
  const wh = wb * 1.14;
  const s = Math.min(1, cylTop / (2 * wh));
  // Silindir bir kez kurulur (ön ve arka sıra), her konuma kopyası döner: döndürme z ekseninde, yassılaşma ve oturma z'de
  // (sıra fark etmez); her silindiri ayrı kurmak modelin kurma süresini %20–40 uzatıyordu
  const proto: (Geo | null)[] = [null, null];
  const cyl = (a: number, back: boolean) => {
    const i = back ? 1 : 0;
    proto[i] ??= cylProto(back);
    const m = proto[i]!.clone();
    m.rotateZ(a - Math.PI / 2);
    m.userData = { painted: true };
    return m;
  };
  const cylProto = (back: boolean) => {
    const out: Geo[] = [];
    const k = back ? 0.55 : 1;
    const bl = back ? r0 + (r1 - r0) * 0.35 : r0;
    // Kanatlı gövde: şerit şerit (koyu çelik, kanat uçları açık)
    const barrel = new THREE.CylinderGeometry(wb, wb, r1 - bl, 6, back ? 2 : 5, true).translate(0, (bl + r1) / 2, 0);
    const bands = back ? 2 : 5;
    out.push(paintedFlat(barrel, (p) => (Math.floor(((p.y - bl) / (r1 - bl)) * bands) % 2 ? C.fin : C.barrel), 0.45));
    // Kapak (gömlek supaplıda yuvarlak)
    out.push(painted(new THREE.CylinderGeometry(L.sleeve ? wh * 0.55 : wh * 0.9, wh, r2 - r1, 6, 1, false).translate(0, (r1 + r2) / 2, 0), () => C.head, 0.8));
    if (!L.sleeve) {
      out.push(painted(new THREE.BoxGeometry(wh * 1.15, (r2 - r1) * 0.42, wh * 0.55).translate(0, r1 + (r2 - r1) * 0.5, wh * 0.72), () => C.rocker, 0.55));
      for (const t of [-0.36, 0.36]) {
        out.push(painted(rod(new THREE.Vector3(t * wb * 1.2, rc * 0.92, wb * 1.12), new THREE.Vector3(t * wb * 0.7, r1 + (r2 - r1) * 0.3, wb * 1.12), 0.0065 * sc, 3), () => C.rod, 0.8));
      }
    }
    const m = mergeGeometries(out, false)!;
    // Yassılaşır ve diske oturur (arka sıra yarı yükseklikte); silindir ekseni +y'den a doğrultusuna cyl'de döner
    m.scale(1, 1, s * k);
    m.translate(0, 0, wh * s * k);
    m.userData.painted = true;
    return m;
  };
  for (let i = 0; i < n; i++) {
    const a = Math.PI / 2 + (i / n) * Math.PI * 2;
    parts.push(cyl(a, false));
    if (L.rows > 1) parts.push(cyl(a + Math.PI / n, true));
  }
  // Ateşleme halkası: dişli kutusunun çevresinde, itme çubuklarının dibinde
  add(new THREE.TorusGeometry(rc * 1.02, 0.011 * sc, 3, 20).translate(0, 0, Math.min(crankH * 0.8, top - 0.012)), C.ring, 0.9);
  if (L.front === 'fan') {
    // BMW 801'in soğutma fanı: 12 geniş kanat, ağzın neredeyse tamamı
    const zf = top * 0.72;
    const fr0 = rc * 0.9;
    const fr1 = R * 0.95;
    const chord = (0.62 * 2 * Math.PI * ((fr0 + fr1) / 2)) / 12;
    add(new THREE.CylinderGeometry(fr0, fr0, 0.04, 16, 1, false).rotateX(Math.PI / 2).translate(0, 0, zf), C.fan, 0.5);
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      const b = new THREE.BoxGeometry(chord, fr1 - fr0, 0.008).rotateY(0.6).translate(0, (fr0 + fr1) / 2, zf).rotateZ(a);
      add(b, C.fan, 0.5);
    }
  } else if (L.front === 'louvre') {
    // Ağızdaki ayarlı kapakçıklar: 24 kanat, yarı açık
    const zl = top * 0.82;
    const lr0 = rc * 0.95;
    const lr1 = R * 0.99;
    const chord = (1.05 * 2 * Math.PI * ((lr0 + lr1) / 2)) / 24;
    for (let i = 0; i < 24; i++) {
      const a = (i / 24) * Math.PI * 2;
      add(new THREE.BoxGeometry(chord, lr1 - lr0, 0.006).rotateY(0.95).translate(0, (lr0 + lr1) / 2, zl).rotateZ(a), C.louvre, 0.45);
    }
  }
  const g = mergeGeometries(parts, false);
  if (!g) throw new Error('motor yüzü birleştirilemedi');
  g.userData.painted = true;
  return g;
}

/** Türün yıldız motor yüzleri (tablodaki her motor için, model ekseninde): ayrıntılı modelde detay ağına girer. */
function radialFaces(kind: string, spec: AircraftSpec | undefined): Geo[] {
  const t = RADIAL_FACES[kind];
  if (!DETAIL || !radialOn || !t || !spec || spec.engine.kind !== 'radial') return [];
  const L = radialLayout(spec.engine.name);
  // Aynı ölçülü motorlar bir kez kurulur (çok motorlu uçakta hepsi aynı)
  const made = new Map<string, Geo>();
  return t.map(([x, y, z, R, d, hub, hubH]) => {
    const key = `${R}|${d}|${hub}|${hubH}`;
    let g = made.get(key);
    if (!g) made.set(key, (g = radialEngineGeo(R, d, hub, hubH, L)));
    const c = g.clone().translate(x, y, z);
    c.userData = { painted: true };
    return tag(c, 'dark');
  });
}

/** Bir pervanenin palaları tek geometride (model ekseninde, göbek pervane noktasında); köşe renkli (boya). */
function bladeSet(p: PropDef, pt: PropPaint, wide: number): Geo {
  const one = bladeGeo(p.r, wide, pt);
  const list: Geo[] = [];
  for (let i = 0; i < p.blades; i++) list.push(one.clone().rotateZ((i / p.blades) * Math.PI * 2).translate(p.x ?? 0, p.y ?? 0, p.z));
  const m = mergeGeometries(list, false);
  if (!m) throw new Error('pervane birleştirilemedi');
  m.userData.painted = true;
  return tag(m, 'dark');
}

/** Bütün pervane diskleri tek geometride; disk palaların biraz önünde (aynı düzlemde titreşmesin). */
function discGeo(props: PropDef[]): Geo | null {
  if (!props.length) return null;
  const parts = props.map((p, i) => {
    const g = new THREE.CircleGeometry(p.r, 24).translate(p.x ?? 0, p.y ?? 0, p.z + 0.05);
    g.setAttribute('pdi', new THREE.BufferAttribute(new Float32Array(g.getAttribute('position').count).fill(i), 1));
    return g;
  });
  const m = mergeGeometries(parts, false);
  if (!m) throw new Error('pervane diskleri birleştirilemedi');
  m.computeBoundingSphere();
  return m;
}

export interface AircraftModel {
  root: THREE.Group;
  /** Dönen pervane palaları (eklem grupları, Z ekseninde döndürülür; yavaş dönerken görünür). */
  props: THREE.Object3D[];
  /** Bütün pervane diskleri tek ağda (hızlı dönerken palaların yerine görünür). */
  disc: THREE.Object3D | null;
  /** Hareketli parçalar (eklemler) adlarıyla: pivot noktasında, döndürülmek için (pervaneler: pervane0, pervane1…). */
  joints: Record<string, THREE.Object3D>;
  /** Ekranda küçük kalan uçakta gizlenen küçük ayrıntılar (cam, koyu parçalar, pilot, lambalar, küçük eklemler). */
  fine: THREE.Object3D[];
  /** Yalnız yakında çizilenler (yıldız motor yüzleri): uçak seyrek kopyaya geçince (gameRenderer LOD_PX) gizlenir. */
  near: THREE.Object3D[];
  /** Blender modelinde boyalı ağlar ve seyrek geometrileri: uzaktaki uçakta seyreğe geçilir (aynı doku, az üçgen). */
  lods: { mesh: THREE.Mesh; full: THREE.BufferGeometry; lod: THREE.BufferGeometry }[];
  /** Yoğuşma izi çıkış noktaları (model ekseninde, gerçek ölçek). */
  emitters: THREE.Vector3[];
  /** Katlanır iniş takımı (yerde ve son yaklaşmada görünür). */
  gear: THREE.Object3D | null;
  /** İniş farı (ışıkları tanımlı uçaklarda; takım inikken açılır). */
  landing: THREE.Object3D | null;
  /** İniş farının yerdeki ışığı (yalnız yerde). */
  landingPool: THREE.Object3D | null;
  length: number;
  /** Sınır küresi yarıçapı (kanat açıklığı dahil). */
  radius: number;
  /** Eklem dışı ana ağlar (boyalı gövde, cam, küçük parçalar): uçak parçalanınca bölünmüş parçalarla değişir. */
  base: THREE.Mesh[];
}

/** Uçak modeli. detail: 1 yüksek çözünürlük ve küçük parçalar (varsayılan), 0 low-poly (düşük kalite). */
/** Modelin iniş takımı kaydı: tekerlekler ve bacak uçları (model ekseninde, takım inik). */
export function gearRecord(kind: string, detail = 0): GearRec {
  return cached(kind, detail).gearRec;
}

/**
 * Yerdeki modelin gövde ekseninin yerden yüksekliği (model ölçüsünde): burun açısı pitch iken (radyan, burun yukarı +) en
 * alttaki tekerlek yere değer. Tekerleği olmayan modelde null.
 */
export function groundLift(kind: string, pitch: number, detail = 0): number | null {
  const { wheels } = cached(kind, detail).gearRec;
  if (!wheels.length) return null;
  const c = Math.cos(pitch);
  const s = Math.sin(pitch);
  let h = -Infinity;
  for (const w of wheels) h = Math.max(h, w.r - (w.y * c + w.z * s));
  return h;
}

/** Takım kapakları kodda gövdeye uzatılan eklemler (fitDoors; Blender modeline yüklemede aynı kayma uygulanır). Ölçüm aracı için. */
export function doorFixOf(kind: string, detail = 0): string[] {
  return [...cached(kind, detail).doorFix.keys()];
}

export function buildAircraftModel(kind: string, opts: { gear?: boolean; detail?: number } = {}): AircraftModel {
  const detail = opts.detail ?? 1;
  const c = cached(kind, detail);
  const root = new THREE.Group();
  const body = new THREE.Mesh(c.solid, c.skin);
  root.add(body);
  const lods: AircraftModel['lods'] = [];
  if (c.solidLod) lods.push({ mesh: body, full: c.solid, lod: c.solidLod });
  const fine: THREE.Object3D[] = [];
  const add = (into: THREE.Object3D, g: Geo | null, m: THREE.Material) => {
    if (!g) return null;
    const mesh = new THREE.Mesh(g, m);
    into.add(mesh);
    return mesh;
  };
  const base: THREE.Mesh[] = [body];
  for (const m of [add(root, c.glass, GLASS[detail]), add(root, c.detail, DETAIL_MAT[detail])]) if (m) {
    fine.push(m);
    base.push(m);
  }
  // Yıldız motor yüzleri ayrı ağda: ekranda küçük uçakta (motor ağzı birkaç piksel) çizilmez; fine'da değil (near gizler)
  const near: THREE.Object3D[] = [];
  const eng = add(root, c.engines, DETAIL_MAT[detail]);
  if (eng) {
    near.push(eng);
    base.push(eng);
  }
  const gear = add(root, c.gear, DARK[detail]);
  if (gear) gear.visible = !!opts.gear;
  // Eklemler: dış grup pivotta (döndürülen), iç grup −pivotta (geometri model ekseninde kalır)
  const joints: Record<string, THREE.Object3D> = {};
  for (const j of c.joints) {
    const outer = new THREE.Group();
    outer.position.copy(j.pivot);
    const inner = new THREE.Group();
    inner.position.copy(j.pivot).negate();
    outer.add(inner);
    const jm = add(inner, j.solid, c.skin);
    if (jm && j.solid && j.solidLod) lods.push({ mesh: jm, full: j.solid, lod: j.solidLod });
    add(inner, j.glass, GLASS[detail]);
    add(inner, j.detail, DETAIL_MAT[detail]);
    if (j.axis) outer.userData.axis = j.axis;
    root.add(outer);
    joints[j.name] = outer;
    if (!j.big && !j.name.startsWith('pervane')) fine.push(outer);
  }
  // Katlanır takımın bacakları: takımsız istenirse (uçuşta) gizli; oyunda animateParts açar
  if (!opts.gear) for (const n of ['takimL', 'takimR', 'takimN', 'kapakL', 'kapakR']) if (joints[n]) joints[n].visible = false;
  const props = c.props.map((_, i) => joints[`pervane${i}`]);
  const disc = add(root, c.disc, discMaterial(c.props[0]?.blades ?? 3, c.propTip));
  if (disc) {
    disc.visible = false;
    // Saydamlar uzaklığa göre sıralanır: kanopi camları (0) ve diskler (0,5) kendi aralarında toplu çizilsin, her
    // uçakta camdan diske gölgelendirici değişmesin (ikisi de bulut ve dumandan önce, eskisi gibi)
    disc.renderOrder = 0.5;
  }
  // Işıklar (tanımlı uçaklarda): seyir lambaları sürekli, iniş farı ayrı grupta (takım inince açılır); gece yanar
  let landing: THREE.Object3D | null = null;
  let landingPool: THREE.Object3D | null = null;
  if (c.lights.length) {
    const nav = new LampSet();
    const land = new LampSet();
    const pool = new LampSet();
    for (const l of c.lights) {
      if (l.kind === 'landing') {
        land.lamp(...l.p, LAMP.white, 0.3, 3.2);
        // Farın yerde aydınlattığı yer (takım inikken gövde ekseni yerden ~1,9 m yukarıda); yalnız yerdeyken görünür
        pool.pool(l.p[0], -1.85, l.p[2] + 24, 12, LAMP.white, 0.3);
      }
      else nav.lamp(...l.p, l.kind === 'red' ? LAMP.red : l.kind === 'green' ? LAMP.green : LAMP.white, 0.035, 1.1);
    }
    nav.build(root);
    landingPool = new THREE.Group();
    pool.build(landingPool);
    landingPool.visible = false;
    root.add(landingPool);
    landing = new THREE.Group();
    land.build(landing);
    landing.visible = false;
    root.add(landing);
  }
  return { root, props, disc, joints, fine, near, lods, emitters: c.emitters, gear, landing, landingPool, length: c.length, radius: c.radius, base };
}

/** Uçağın kırılabilen parçaları: gövde (burun, kokpit, orta gövde), kuyruk (arka gövde ve kuyruk yüzeyleri), kanatlar. */
export type WreckPart = 'body' | 'tail' | 'wingL' | 'wingR';
export const WRECK_PARTS: WreckPart[] = ['body', 'tail', 'wingL', 'wingR'];

export interface WreckPiece {
  /** Parçanın ağları (model ekseninde; cam ve küçük parçalar fine). */
  meshes: { geo: Geo; mat: THREE.Material; fine: boolean; joint: boolean }[];
  /** Parçanın ağırlık merkezi ve yarıçapı (model ekseninde, m). */
  center: THREE.Vector3;
  radius: number;
}

export interface ModelFracture {
  parts: Partial<Record<WreckPart, WreckPiece>>;
  /** Eklemin ait olduğu parça (parça kopunca eklemi de gizlenir). */
  jointPart: Record<string, WreckPart>;
}

const fractureCache = new Map<string, ModelFracture>();

/**
 * Geometriyi üçgenlerinin ağırlık merkezine göre parçalara ayırır. Köşe öznitelikleri paylaşılır, yalnız dizin yeni:
 * doku, UV ve normal aynen kalır (Blender dokulu model de kendi boyasıyla kırılır).
 */
function splitGeo(geo: Geo, classify: (x: number, z: number) => WreckPart): Partial<Record<WreckPart, Geo>> {
  const pos = geo.attributes.position;
  const idx = geo.index;
  const tris = idx ? idx.count / 3 : pos.count / 3;
  const lists: Partial<Record<WreckPart, number[]>> = {};
  for (let t = 0; t < tris; t++) {
    const a = idx ? idx.getX(t * 3) : t * 3;
    const b = idx ? idx.getX(t * 3 + 1) : t * 3 + 1;
    const c = idx ? idx.getX(t * 3 + 2) : t * 3 + 2;
    const x = (pos.getX(a) + pos.getX(b) + pos.getX(c)) / 3;
    const z = (pos.getZ(a) + pos.getZ(b) + pos.getZ(c)) / 3;
    (lists[classify(x, z)] ??= []).push(a, b, c);
  }
  const out: Partial<Record<WreckPart, Geo>> = {};
  for (const part of WRECK_PARTS) {
    const list = lists[part];
    if (!list?.length) continue;
    const g = new THREE.BufferGeometry();
    for (const name of Object.keys(geo.attributes)) g.setAttribute(name, geo.attributes[name]);
    g.setIndex(pos.count > 65535 ? new THREE.Uint32BufferAttribute(list, 1) : new THREE.Uint16BufferAttribute(list, 1));
    // Sınır küresi yalnız bu parçanın köşelerinden (paylaşılan dizide öbür parçaların köşeleri de var)
    const box = new THREE.Box3();
    const p = new THREE.Vector3();
    for (const i of list) box.expandByPoint(p.fromBufferAttribute(pos, i));
    g.boundingBox = box;
    g.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
    out[part] = g;
  }
  return out;
}

/**
 * Parçalanma (2026-11-21): uçağın kendi modeli dört parçaya bölünür. Model ekseninde +x sol kanat, burun +z. Gövdenin
 * yarı genişliği kanat açıklığından kestirilir; kuyruk boyun arka %30'u (yatay kuyruk dahil). Motor naselleri kanatla
 * gider. Hareketli yüzeyler ve pervaneler eklem noktasının düştüğü parçaya katılır. Tür ve ayrıntı başına bir kez.
 */
export function fractureModel(kind: string, detail: number): ModelFracture {
  const key = `${kind}|${detail}|${skinVersion}`;
  const hit = fractureCache.get(key);
  if (hit) return hit;
  const c = cached(kind, detail);
  const bb = c.bb;
  const half = Math.max(bb.max.x, -bb.min.x, 1);
  const rf = Math.min(1.6, Math.max(0.45, half * 0.11));
  const zTail = bb.min.z + (bb.max.z - bb.min.z) * 0.3;
  const classify = (x: number, z: number): WreckPart => {
    if (z < zTail && Math.abs(x) < half * 0.45) return 'tail';
    if (x > rf) return 'wingL';
    if (x < -rf) return 'wingR';
    return 'body';
  };
  const parts: Partial<Record<WreckPart, WreckPiece>> = {};
  const add = (part: WreckPart, geo: Geo, mat: THREE.Material, fine: boolean, joint = false) => {
    (parts[part] ??= { meshes: [], center: new THREE.Vector3(), radius: 0 }).meshes.push({ geo, mat, fine, joint });
  };
  const addSplit = (geo: Geo | null, mat: THREE.Material, fine: boolean) => {
    if (!geo) return;
    const sp = splitGeo(geo, classify);
    for (const part of WRECK_PARTS) if (sp[part]) add(part, sp[part]!, mat, fine);
  };
  addSplit(c.solid, c.skin, false);
  addSplit(c.glass, GLASS[detail], true);
  addSplit(c.detail, DETAIL_MAT[detail], true);
  addSplit(c.engines, DETAIL_MAT[detail], true);
  const jointPart: Record<string, WreckPart> = {};
  for (const j of c.joints) {
    // İniş takımı uçuşta zaten içeride
    if (/^(takim|kapak)/.test(j.name)) continue;
    const part = classify(j.pivot.x, j.pivot.z);
    jointPart[j.name] = part;
    if (j.solid) add(part, j.solid, c.skin, false, true);
    if (j.glass) add(part, j.glass, GLASS[detail], true, true);
    if (j.detail) add(part, j.detail, DETAIL_MAT[detail], true, true);
  }
  for (const part of WRECK_PARTS) {
    const pc = parts[part];
    if (!pc) continue;
    const box = new THREE.Box3();
    for (const m of pc.meshes) {
      // Bölünen geometrinin kutusu kendi köşelerinden kuruldu (paylaşılan diziden yeniden hesaplanmasın)
      if (!m.geo.boundingBox) m.geo.computeBoundingBox();
      box.union(m.geo.boundingBox!);
    }
    box.getCenter(pc.center);
    pc.radius = box.getSize(new THREE.Vector3()).length() / 2;
  }
  const f = { parts, jointPart };
  fractureCache.set(key, f);
  return f;
}

/** Yılbaşı süslerinin yerleşimi için modelin biçimi (festive.ts), model ekseninde. */
export interface ModelShape {
  /** Gövde ve hareketli yüzeyler (pervane, iniş takımı ve kapakları, bomba bölmesi, taret ve frenler hariç). */
  airframe: THREE.BufferGeometry[];
  /** Cam (kabin, camlı burun, taret kubbeleri). */
  glassGeos: THREE.BufferGeometry[];
  /** Küçük parçalar (anten direği ve teli, namlular, pitot) ve pervaneler (göbek ve palalar, duruş açısında). */
  details: THREE.BufferGeometry[];
  bb: THREE.Box3;
  props: { x: number; y: number; z: number; r: number }[];
  /** (y, z)'de gövdenin sağ yan yüzünün x'i (eksene en yakın, x > 0,2; ışın yoklaması, az çağrılır). */
  side(y: number, z: number): number | null;
}

/** detail: oyunda kullanılan ayrıntı (o model zaten kurulu: ayrıca kurulmaz). */
export function modelShape(kind: string, detail = 0): ModelShape {
  const c = cached(kind, detail);
  const skip = /^(pervane|takim|kapak|bay|taret|rato|airbrake|finger)/;
  const joints = c.joints.filter((j) => !skip.test(j.name));
  const body = c.bodyProbe;
  return {
    airframe: [c.solid, ...joints.map((j) => j.solid)].filter((g): g is Geo => !!g),
    glassGeos: [c.glass, ...joints.map((j) => j.glass)].filter((g): g is Geo => !!g),
    details: [c.detail, c.engines, ...joints.map((j) => j.detail), ...c.joints.filter((j) => j.name.startsWith('pervane')).flatMap((j) => [j.solid, j.detail])].filter((g): g is Geo => !!g),
    bb: c.bb.clone(),
    props: c.props.map((p) => ({ x: p.x ?? 0, y: p.y ?? 0, z: p.z, r: p.r })),
    side: (y, z) => body.hull(y, z)?.point.x ?? null,
  };
}

/** Görünüm (kar) için kaplama malzemesi mi: uçağın boyası (kodla ya da Blender dokusuyla). */
export function isSkinMaterial(m: THREE.Material): boolean {
  return !!m.userData.acSkin;
}

const parkedCache = new Map<string, { geo: THREE.BufferGeometry; mat: THREE.Material }[]>();

/**
 * Uçakların ortak malzemeleri (uçan uçakta tek ağ, park edende örnekli ağ) ve pervane diski: yükleme ekranında önceden derlenir
 * (warm.ts).
 */
export function aircraftMaterials(detail: number): { shared: THREE.Material[]; disc: THREE.Material } {
  // Dış yükler (bomba, roket, tank) küçük parçaların malzemesiyle örnekli çizilir (ikisi de burada): roketli Il-2 ilk kalkınca
  // derlenip oyunu ~60 ms donduruyordu
  return { shared: [GLASS[detail], DETAIL_MAT[detail], DARK[detail], ...skinWarmMaterials(detail)], disc: discMaterial(3) };
}

/**
 * Yerde duran uçağın parçaları malzeme başına tek geometride (eklemler dönmemiş hâlde model ekseninde kalır): gövde ve
 * hareketli yüzeyler, cam, küçük parçalar, iniş takımı. Hava üssünde aynı türden uçaklar InstancedMesh ile tek çizimde.
 *
 * level, uçağın ekrandaki boyuna göre (structures.ts parkedLevels; uçuştaki uçağın kuralı, gameRenderer.ts LOD_PX ve
 * FINE_PX): 0 yakın, tam model; 1 orta, Blender modelinin seyrek kopyası (varsa), cam ve küçük parçalar duruyor; 2 uzak,
 * seyrek kopya, büyük eklemler, pervaneler ve takım (cam, küçük parçalar ve takım dışı küçük eklemler yok). Üs görünümünde park eden
 * uçakların çoğu uzaktadır: uçak başına ~30 bin yerine ~5–9 bin üçgen.
 */
export function parkedParts(kind: string, detail: number, level = 0): { geo: THREE.BufferGeometry; mat: THREE.Material }[] {
  const key = level ? `${kind}|${detail}|${level}` : `${kind}|${detail}`;
  const hit = parkedCache.get(key);
  if (hit) return hit;
  const full = cached(kind, detail);
  // Seyrek kopyası olmayan modelde (Düşük, Blender modeli inmemiş) orta görünüş yakınınkiyle aynı: aynı geometri, kopya yok
  if (level === 1 && !full.solidLod) return parkedParts(kind, detail);
  const thin = (g: Geo | null, lod?: Geo | null) => (level && lod) || g;
  // Uzakta takım Düşük modelinkiyle (aynı yerde, jant yüzü, krom piston ve çatal yok; ayrıntılı model kurulurken o hep kurulu)
  const low = level === 2 && detail ? cached(kind, 0) : null;
  const lowGear = (j: JointModel) => (low && j.name.startsWith('takim') ? low.joints.find((l) => l.name === j.name)?.detail ?? j.detail : j.detail);
  const c = level ? {
    ...full, solid: thin(full.solid, full.solidLod)!,
    glass: level === 2 ? null : full.glass, detail: level === 2 ? null : full.detail, gear: low ? low.gear : full.gear,
    // Uzakta da tekerler (takım eklemleri): yoksa uçak yerden havada görünür
    joints: full.joints.filter((j) => level < 2 || j.big || j.name.startsWith('pervane') || j.name.startsWith('takim')).map((j) => ({ ...j, solid: thin(j.solid, j.solidLod), detail: lowGear(j) })),
  } : full;
  const out: { geo: THREE.BufferGeometry; mat: THREE.Material }[] = [];
  const add = (list: (Geo | null)[], mat: THREE.Material) => {
    const geos = list.filter((g): g is Geo => !!g);
    if (!geos.length) return;
    const m = geos.length > 1 ? mergeGeometries(geos, false) : geos[0];
    if (m) out.push({ geo: m, mat });
    else for (const g of geos) out.push({ geo: g, mat });
  };
  // Blender'da dokulanmış uçakta boyalı parçalar indeksli ve UV'li, kodla kurulanlar (UV'siz) karışık olabilir: aynı biçime
  const skinGeos = [c.solid, ...c.joints.map((j) => j.solid)].filter((g): g is Geo => !!g);
  const anyUv = skinGeos.some((g) => !!g.getAttribute('uv'));
  add(anyUv ? skinGeos.map((g) => cleanGeo(g, skinGeos.every((x) => !!x.getAttribute('uv')))) : skinGeos, c.skin);
  add([c.glass, ...c.joints.map((j) => j.glass)], GLASS[detail]);
  add([c.detail, level ? null : full.engines, ...c.joints.map((j) => j.detail)], DETAIL_MAT[detail]);
  add([c.gear], DARK[detail]);
  for (const p of out) p.geo.computeBoundingSphere();
  parkedCache.set(key, out);
  return out;
}

// ---------------------------------------------------------------- dış yükler

/** Yükün ülkesi ve renkleri: bomba boyası ülkeden; askı, tank ve gondol uçağın alt renginde (ABD tankları çıplak metal). */
function storeColors(kind: string, spec: AircraftSpec): { nation: Nation | null; col: StoreColors } {
  const liv = LIVERIES[kind] ?? FALLBACK_LIVERY;
  const nation = MODEL_NATION[kind] ?? nationOf(spec.origin);
  const under = new THREE.Color(liv.under).multiplyScalar(liv.tone ?? 1).getHex();
  return { nation, col: { under, metalTanks: nation === 'us' || nation === 'us42' } };
}

/** Bir askıdaki her mühimmatın konumu (çift askıda sıra sol-sağ dönüşümlü: bırakılınca dengeli eksilir). */
function hardpointSlots(c: CachedModel, h: Hardpoint, n: number, len: number, rad: number, side?: 1 | -1, gap = h.kind === 'center' ? 0.12 : 0.1): THREE.Vector3[] {
  const sides = side ? [side] : [-1, 1];
  const out: THREE.Vector3[] = [];
  const half = c.bb.max.x;
  if (h.kind === 'bay') return out;
  const wingAt = (x: number) => {
    const ch = c.probe.chord(Math.abs(x), c.bb.max.z, c.bb.min.z);
    const z = ch ? ch[0] - (ch[0] - ch[1]) * 0.42 : 0;
    const bot = c.probe.vertical(Math.abs(x), z, false);
    return { z, y: bot ? bot.point.y : -0.4 };
  };
  if (h.kind === 'center') {
    const root = c.probe.chord(Math.min(1.0, half * 0.12), c.bb.max.z, c.bb.min.z);
    const z0 = root ? root[0] - (root[0] - root[1]) * 0.4 : 0;
    const bot = c.probe.vertical(0, z0, false);
    const y0 = (bot ? bot.point.y : -0.6) - rad - gap;
    const sideX = h.pylons > 1 ? Math.max(0.35, rad * 1.5) : 0;
    for (let k = 0; k < n; k++) {
      // Çoklu raf: 2'li yan yana, sonra arka arkaya
      const col = n > 1 ? (k % 2 === 0 ? -1 : 1) * rad * 1.25 : 0;
      const row = Math.floor(k / 2) - (Math.ceil(n / 2) - 1) / 2;
      for (let p = 0; p < h.pylons; p++) {
        if (side && h.pylons === 2 && (p === 0 ? -1 : 1) !== side) continue;
        const sx = h.pylons > 1 ? (p === 0 ? -sideX : sideX) : 0;
        out.push(new THREE.Vector3(sx + col, y0, z0 - row * len * 1.05));
      }
    }
    return out;
  }
  if (h.kind === 'tip') {
    const w = wingAt(half * 0.96);
    for (const sgn of sides) out.push(new THREE.Vector3(sgn * (half + rad * 0.6), w.y + rad * 0.9, w.z + len * 0.15));
    return out;
  }
  const at = h.at ?? 0.36;
  for (let k = 0; k < n; k++) {
    // Ray: roketler kanat boyunca yan yana; kanat altı: aynı askıda arka arkaya / yan yana
    const dx = h.kind === 'rail' ? (k - (n - 1) / 2) * Math.max(0.42, half * 0.06) : n > 1 ? (k % 2 === 0 ? -1 : 1) * rad * 1.2 : 0;
    const dz = h.kind === 'rail' ? 0 : n > 1 ? -Math.floor(k / 2) * len * 0.6 : 0;
    for (const sgn of sides) {
      const x = sgn * (half * at + dx);
      const w = wingAt(x);
      out.push(new THREE.Vector3(x, w.y - rad - gap, w.z + len * 0.12 + dz));
    }
  }
  return out;
}

/**
 * Uçağın askılarındaki mühimmat (storeModels.ts): askı (yuva) başına örnekli ağ; count kalan adede eşitlenir (gameRenderer).
 * Askısı (pilon, ray, ayak) ayrı örnekli ağ ve yükün çocuğu: yük atılınca askı yerinde kalır. Uzak görünüşleri userData.lod'da
 * (attachStores seyrek kopyaya geçişe kaydeder). Malzeme küçük parçalarınki (köşe renkli): ayrıca derlenmez.
 */
export function buildStoreMeshes(
  kind: string, spec: AircraftSpec, slots: { hp: string; store: StoreDef; n0: number; side?: 1 | -1 }[], detail = 1,
): (THREE.InstancedMesh | null)[] {
  const c = cached(kind, detail);
  const { nation, col } = storeColors(kind, spec);
  const mat = DETAIL_MAT[detail ? 1 : 0];
  const m = new THREE.Matrix4();
  const place = (mesh: THREE.InstancedMesh, pos: THREE.Vector3[]) => {
    pos.forEach((p, i) => mesh.setMatrixAt(i, m.makeTranslation(p.x, p.y, p.z)));
    mesh.frustumCulled = false;
  };
  return slots.map((slot) => {
    const h = spec.hardpoints.find((x) => x.id === slot.hp);
    if (!h || h.kind === 'bay') return null;
    // Uç tankları gövdenin parçası olan modelde (F-84) yük ayrıca çizilmez
    if (h.kind === 'tip' && c.joints.some((j) => j.name === 'ucTank')) return null;
    const st = slot.store;
    const perPylon = Math.max(1, Math.round(slot.n0 / (slot.side && h.pylons >= 2 ? h.pylons / 2 : h.pylons)));
    let len: number;
    let rad: number;
    if (st.kind === 'bomb') {
      const k = Math.cbrt(st.mass / 250);
      len = 1.65 * k;
      rad = 0.2 * k;
    } else if (st.kind === 'tank') {
      const k = Math.cbrt((st.fuelKg ?? 200) / 220);
      len = (h.kind === 'tip' ? 4.6 : 2.4) * k;
      rad = (h.kind === 'tip' ? 0.42 : 0.3) * k;
    } else if (st.kind === 'rocket') {
      len = 0.85 + st.mass / 70;
      rad = 0.07 + st.mass / 900;
    } else {
      // Vickers S: uzun namlulu ince kaporta
      len = st.id === 'podvs' ? 2.2 : 1.7;
      rad = st.id === 'podvs' ? 0.13 : 0.16;
    }
    // Yük yüzeyden gap kadar aşağıda (gövde altı 0,12, kanat altı 0,1 m); askı yüzeye uzanır. RS-82 ve RP-3 rayı kanadın hemen
    // altında (kısa ayaklar), HVAR'ın sıfır boylu rampası ~18 cm
    // İngiliz gövde altı tankı askısız, gövdeye yaslı (slipperTank)
    const slipper = slipperTank(st, h.kind, nation);
    const gap = slipper ? 0.015 : st.kind === 'rocket' && st.id !== 'hvar' ? 0.06 : h.kind === 'center' ? 0.12 : 0.1;
    const pos = hardpointSlots(c, h, perPylon, len, rad, slot.side, gap);
    if (!pos.length) return null;
    const mount: Mount = { kind: h.kind, gap, R: rad, L: len, slipper };
    const span = pylonSpan(st, mount);
    if (span) {
      let top = -Infinity;
      for (const p of pos) {
        for (const z of [span.z0 + 0.03, (span.z0 + span.z1) / 2, span.z1 - 0.03]) {
          const hit = c.probe.vertical(Math.abs(p.x), p.z + z, false);
          if (hit && hit.point.y > p.y) top = Math.max(top, hit.point.y - p.y);
        }
      }
      if (Number.isFinite(top)) mount.top = Math.round((top + 0.05) * 200) / 200;
    }
    const full = storeGeometry(st, mount, nation, col, detail ? 1 : 0);
    const far = storeGeometry(st, mount, nation, col, 2);
    const mesh = new THREE.InstancedMesh(full.store, mat, pos.length);
    mesh.userData.lod = far.store;
    place(mesh, pos);
    if (full.pylon) {
      const pm = new THREE.InstancedMesh(full.pylon, mat, pos.length);
      pm.userData.lod = far.pylon;
      place(pm, pos);
      mesh.add(pm);
    }
    return mesh;
  });
}

/** Yükleri modele tak: kök ağa ekle, uzak görünüşlerini (yük ve askı) seyrek kopyaya geçişe kaydet. */
export function attachStores(model: AircraftModel, stores: (THREE.InstancedMesh | null)[]): void {
  for (const sm of stores) {
    if (!sm) continue;
    model.root.add(sm);
    sm.traverse((o) => {
      const im = o as THREE.InstancedMesh;
      if (im.isInstancedMesh && im.userData.lod) model.lods.push({ mesh: im, full: im.geometry, lod: im.userData.lod as THREE.BufferGeometry });
    });
  }
}
