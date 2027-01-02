/**
 * İniş takımının hareketi (2026-12-30; kullanıcı: "kapaklar kapandığında tekerlekler hâlâ dışarıda, tekerlekler bir anda kayboluyor"
 * ve "tekerlekler yerdeyken dönmüyor"). Yalnız oyunda uçan modelde (buildAircraftModel moving); park eden uçak, hangar vitrini ve
 * ansiklopedi görselleri eskisi gibi.
 *
 * - Sıra: toplanırken önce bacak ve teker yuvaya girer, ayrı kapaklar ondan sonra kapanır; açılırken önce kapaklar açılır.
 * - Toplanmış hâl (gearTuck.ts TUCK): her bacağın yuvaya tam oturduğu açı, burulma, kayma ve basıklık. Oyunun kanatları gerçekteki gibi
 *   ince, yuvaları oyuk değil: teker yuvaya girerken son anda birkaç santim kayar ve yassılaşır, böylece takım gizlenirken dışarıda
 *   bir şey kalmaz. Değerleri tools/ucak/yuva.mjs bulur ve denetler.
 * - Destekler gövdedeki ucundan bacağa her karede yeniden uzanır (bacakla birlikte savrulmaz).
 * - Tekerler yuvarlanma hızıyla döner: yavaşken jantı ve lastikteki izleri, hızlıyken bulanığı çizilir.
 */
import * as THREE from 'three';
import { TUCK } from './gearTuck';

type Geo = THREE.BufferGeometry;
type V3 = [number, number, number];

/**
 * Takımın genel eklemlere ek parçaları: [eklem, takım açısının çarpanı]. kapakY: takım açıkken görünen koyu yuva levhaları (dönmez);
 * takim?T: bacağın ucunda kendi ekseninde burulan teker; takim?D: bacağa mafsallı, katlanan destek kolu; kapak2, kapakN: tekerin
 * öndeki kapakları ve burun kapağı.
 */
export const GEAR_EXTRA: readonly (readonly [string, number])[] = [
  ['kapakY', 0], ['kapakN', -1], ['kapak2L', -1], ['kapak2R', 1], ['takimLT', -1], ['takimRT', 1], ['takimLD', -0.6], ['takimRD', -0.6], ['takimND', 0.68],
  // B-66B: alt kenarından 160° açılan yan kapaklar
  ['kapak3L', -1.776], ['kapak3R', 1.776],
  // Batı Alman F-84F: kanat uçlarının altındaki iniş farları (79° ile kapanır)
  ['kapakFL', -0.879], ['kapakFR', 0.879],
  // Il-28: naselin iki büyük alt kapağı (menteşeden 48°) ve sağ burun kapağı
  ['kapak4L', -0.53], ['kapak4R', 0.53], ['kapak5L', 0.53], ['kapak5R', -0.53], ['kapak2N', 1],
  // G.91: karındaki teker kapakları (144°)
  ['kapak6L', -1.6], ['kapak6R', 1.6],
  // MiG-19: öne eğik bacak yatık eksende 112° döner
  ['takimLC', -1.247], ['takimRC', 1.247],
  // Il-28: burun bacağının önündeki levha (bacakla döner, yuvada yüzeye kayar)
  ['takimNP', 0],
  // Yak-28: gövdenin arkasındaki çift tekerlekli takım (geriye katlanır)
  ['takimA', 1],
];
/** Yuvaları kapatan kabuk: tersine, yalnız takım toplanınca (ve uzakta küçükken) görünür. */
export const GEAR_COVER: readonly string[] = ['ortuL', 'ortuR', 'ortuN'];
const MAIN: readonly (readonly [string, number])[] = [['takimL', -1], ['takimR', 1], ['takimN', -1], ['kapakL', -1], ['kapakR', 1]];
const NAMES = new Set([...MAIN, ...GEAR_EXTRA].map(([n]) => n));
/** Takımın hareketli eklemi mi (bacak, teker, kapak, yuva levhası; yuvanın kabuğu değil). */
export const isGearJoint = (name: string): boolean => NAMES.has(name);

/** Tekerlek kaydı (takım inik, model ekseninde). Aks X ekseninde; eğikse ax (tagWheels lastikten bulur). */
export interface GearWheel { x: number; y: number; z: number; r: number; w: number; ax?: V3 }

/** Birleşik ayrıntı ağının dilimleri (models.ts detailGeo): 'w' + teker sırası, 's' + destek sırası, kurucunun koyduğu ad; '' kalanı. */
export interface GeoCut { key: string; start: number; count: number }
/** Destek: bacaktaki ucu, gövdedeki ucu, yarıçapı. */
export interface StayTag { a: V3; b: V3; r: number }

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
const ease = (v: number) => {
  const x = clamp(v, 0, 1);
  return x * x * (3 - 2 * x);
};

// ---------------------------------------------------------------- tekerin dönen parçaları

/**
 * Hangi parçalar tekerle döner (kurulumda, birleştirilmeden önce): akstan ortalı ve yuvarlak olanlar (lastik, jant, göbek, fren
 * kampanası), aksın çevresinde eşit aralıkla dizili eş parçalar (delik, cıvata, kol). Kalanı (kaliper, çatal, makas, hortum) bacakta
 * durur. Parçaya userData.cut = 'w' + teker sırası yazılır.
 */
export function tagWheels(geos: Geo[], wheels: GearWheel[]): void {
  const c = new THREE.Vector3();
  const s = new THREE.Vector3();
  for (let k = 0; k < wheels.length; k++) {
    const w = wheels[k];
    const ring = new Map<string, { g: Geo; y: number; z: number }[]>();
    for (const g of geos) {
      if (g.userData.cut || g.userData.stay) continue;
      if (!g.boundingBox) g.computeBoundingBox();
      const b = g.boundingBox!;
      if (Math.abs(b.max.x - w.x) > w.w / 2 + 0.075 || Math.abs(b.min.x - w.x) > w.w / 2 + 0.075) continue;
      const R = w.r * 1.04 + 0.012;
      if (b.max.y - w.y > R || w.y - b.min.y > R || b.max.z - w.z > R || w.z - b.min.z > R) continue;
      b.getCenter(c);
      b.getSize(s);
      const off = Math.hypot(c.y - w.y, c.z - w.z);
      if (off < 0.006 + w.r * 0.02 && Math.abs(s.y - s.z) < 0.012 + Math.max(s.y, s.z) * 0.05) {
        g.userData.cut = `w${k}`;
        continue;
      }
      if (off < 0.012) continue;
      const id = (d: number) => `${g.getAttribute('position').count}|${Math.round(off / 0.005) + d}|${Math.round((c.x - w.x) / 0.012)}`;
      // Yuvarlamada komşu haneye düşen eş parça da aynı halkada
      const at = [0, -1, 1].map(id).find((q) => ring.has(q)) ?? id(0);
      if (!ring.has(at)) ring.set(at, []);
      ring.get(at)!.push({ g, y: (c.y - w.y) / off, z: (c.z - w.z) / off });
    }
    for (const list of ring.values()) {
      if (list.length < 3) continue;
      const sum = Math.hypot(list.reduce((q, p) => q + p.y, 0), list.reduce((q, p) => q + p.z, 0)) / list.length;
      if (sum < 0.2) for (const p of list) p.g.userData.cut = `w${k}`;
    }
    // Lastiği başka eklemde olan parçalar (aks pimi) dönmez; aksı yalnız lastik gösterir
    const mine = geos.filter((g) => g.userData.cut === `w${k}`);
    const tyre = mine.filter((g) => g.boundingBox!.max.y - g.boundingBox!.min.y > w.r * 1.7);
    if (tyre.length) w.ax = axleOf(tyre);
    else for (const g of mine) delete g.userData.cut;
  }
}

/** Tekerin aksı: lastiğin köşelerinin en dar dağıldığı yön (lastik akstan bakınca yuvarlak). X ekseninden 1°'den az sapıyorsa undefined. */
function axleOf(geos: Geo[]): V3 | undefined {
  const m = [0, 0, 0];
  let n = 0;
  const each = (f: (x: number, y: number, z: number) => void) => {
    for (const g of geos) {
      const p = g.getAttribute('position');
      for (let i = 0; i < p.count; i++) f(p.getX(i), p.getY(i), p.getZ(i));
    }
  };
  each((x, y, z) => {
    m[0] += x;
    m[1] += y;
    m[2] += z;
    n++;
  });
  const c = [0, 0, 0, 0, 0, 0];
  each((x, y, z) => {
    const [a, b, d] = [x - m[0] / n, y - m[1] / n, z - m[2] / n];
    c[0] += a * a;
    c[1] += b * b;
    c[2] += d * d;
    c[3] += a * b;
    c[4] += a * d;
    c[5] += b * d;
  });
  const tr = c[0] + c[1] + c[2];
  const v = new THREE.Vector3(1, 0, 0);
  for (let k = 0; k < 60; k++) {
    v.set(tr * v.x - (c[0] * v.x + c[3] * v.y + c[4] * v.z), tr * v.y - (c[3] * v.x + c[1] * v.y + c[5] * v.z), tr * v.z - (c[4] * v.x + c[5] * v.y + c[2] * v.z)).normalize();
  }
  return Math.abs(v.x) > 0.99985 ? undefined : [v.x, v.y, v.z];
}

// ---------------------------------------------------------------- hareket

/** Toplanmış hâl (sol yan; sağda ayna): açı (°), burulma (°), kayma x y z (m), basıklık x y z, sapma (°: katlanan
 *  bacak gövdenin düşey ekseni çevresinde döner; gerçekte menteşe ekseni eğiktir). Sondakiler yazılmayabilir. */
export type Tuck = readonly number[];

/** Tek eklemde birleşik kurulan kapakların ayrılması (yalnız oyundaki modelde; kurulum ve Blender dokusu aynı). */
interface Flap {
  /** Ayrıldığı eklem (yansız ad) ve yeni parçanın adı. */
  of: string;
  name: string;
  /** Üçgenin ağırlık merkezi bu parçada mı (sol yanın ekseninde: sağ yanda x ters çevrilir; key: ayrıntı ağının dilimi, boyalı ağda 'solid'). */
  test: (x: number, y: number, z: number, key: string) => boolean;
  /** Menteşe (yoksa ayrıldığı eklemin), eksen (yoksa onunki) ve kapanma açısının işareti (sol yan). */
  pivot?: V3;
  axis?: V3;
  sgn?: number;
  /** Dönmez: yuvanın koyu içi; kapaklar kapanırken [x, başı, sonu]: bu x'e doğru, kapağın yolunun bu aralığında daralır. */
  shrink?: readonly [number | null, number, number];
  /** Yuvayı bacağın kendi kapağı örtüyorsa daralma bacağın yolunda. */
  leg?: boolean;
  /** Ortadaki eklemden (kapakY) ayrılan parçanın yanı. */
  side?: 1 | -1;
  /** Verilmiş toplanma (çözücü aramaz): gövdeye çekilen iniş farı, kulak, küçük kapak. */
  tuck?: Tuck;
}

/** Naselin iki yanındaki kapaklar tek eklemde: içteki kendi kenarından ters yana kapanır. [orta x, yarı genişlik, menteşe y'si] */
const PAIR: Record<string, readonly [number, number, number]> = {
  il4: [2.448, 0.3, -1.25], a20: [2.586, 0.42, -0.86], tu2: [2.655, 0.33, -0.85], ki67: [2.8, 0.3, -0.7], do217: [2.88, 0.36, -0.62], ki45: [2.023, 0.25, -0.495],
  hornet: [2.2, 0.26, -1.15], whirlwind: [1.9, 0.3, -1.24], ki102: [1.96, 0.26, -0.86], me410: [2.51, 0.34, -0.42], b25: [2.96, 0.4, -0.8], lancaster: [3.6, 0.46, -1.12],
  he111: [2.58, 0.46, -0.68], ju88: [2.7, 0.46, -1.2],
};
/** Burun ya da kuyruk tekerinin iki kapağı bacağın ekleminde: [menteşe x'i, menteşe y'si, z]. */
const NOSE_PAIR: Record<string, readonly [number, number, number]> = {
  p38: [0.25, -1.07, 2.48], ju88: [0.17, -0.36, -4.56], seafury: [0.115, -0.33, -5.8], f4u: [0.1, -0.25, -5.6],
};

/**
 * Koyu yuva ağızları (kapakY; takım açıkken gövdenin altındaki levhalar): [x başı, x sonu, z başı, z sonu, hangi x'e doğru, başı, sonu,
 * bacağın kapağı mı]. x başı eksi olmayan satır iki yanda da var. Ağız, üstünü örten kapağın boş kenarına doğru daralır (yer verilmezse
 * daralmaz) ve kapak kapanırken gövdenin içine çekilir: kapanan kapağın arkasında koyu yer kalmaz. Ağız iki parçaya x'te bölünüyorsa
 * ağın o x'te bir satırı olmalı (yoksa kenarı testere dişi olur) ya da parçalar gearCut ile 'bacak' ve 'karin' diye adlanır.
 */
const MOUTH: Record<string, readonly (readonly [number, number, number, number, number | null, number, number, 1?])[]> = {
  sabre: [[0, 0.665, -0.6, 0.6, null, 0, 1], [0.665, 1.7, -0.6, 0.6, 0.66, 0.45, 1, 1], [-0.5, 0.5, 3.58, 4.6, 0.01, 0.45, 1, 1], [-0.5, 0.5, 2.5, 3.58, -0.2, 0, 1]],
  g91: [[0.3, 0.68, -0.6, 0.6, 0.44, 0.45, 1, 1], [0.68, 1.3, -0.6, 0.6, 0.74, 0, 1], [-0.5, 0.5, 1.7, 3.2, 0, 0, 1]],
  mig19ddr: [[-0.5, 0.5, 4.3, 5.8, 0, 0, 1], [0.8, 1.75, 0, 2.2, 1.75, 0, 1], [1.75, 2.5, 0, 2.2, 1.75, 0.45, 1, 1]],
  mig17: [[-0.5, 0.5, 2.8, 4.1, 0, 0, 1], [0.5, 1.33, -0.6, 1.2, 1.36, 0, 1], [1.33, 2.4, -0.6, 1.2, 1.36, 0.45, 1, 1]],
  mig21: [[-0.4, 0.4, 3.9, 5.8, 0, 0, 1], [0.3, 0.63, -0.3, 1.2, null, 0, 1], [0.63, 2.0, -1.0, 1.0, 0.7, 0.45, 1, 1]],
  mig19pt: [[-0.5, 0.5, 4.3, 5.8, 0, 0, 1], [0.8, 1.75, 0, 2.2, 1.75, 0, 1], [1.75, 2.5, 0, 2.2, 1.75, 0.45, 1, 1]],
  yak23: [[-0.3, 0.3, 2.1, 3.1, 0, 0, 1], [0.04, 0.42, -0.7, 0.1, 0.345, 0, 1], [0.335, 0.75, -0.7, 0.1, 0.35, 0.45, 1, 1]],
  yak28: [[-0.5, 0.5, 2.9, 5.2, 0, 0, 1], [-0.5, 0.5, -6.2, -4.3, 0, 0, 1]],
  b29: [[-0.6, 0.6, 10.5, 14, 0, 0, 1], [3.4, 5.3, 2, 5.4, 4.355, 0, 1]],
  tu4: [[-0.6, 0.6, 10.5, 14, 0, 0, 1], [3.4, 5.3, 2, 5.4, 4.355, 0, 1]],
  su7b: [[-0.5, 0.5, 4.0, 5.7, 0, 0, 1], [0.3, 1.2, -1.2, 0.7, 0.55, 0, 1], [1.2, 2.4, -0.6, 0.7, 1.42, 0.45, 1, 1]],
  lightning: [[-0.5, 0.5, 4.5, 6.6, 0, 0, 1], [1.5, 3.6, -3.1, 0, null, 0.45, 1, 1], [1.5, 3.6, -3.1, -1.5, 3.45, 0, 1]],
  a4: [[0.6, 1.5, 0.46, 1.2, 0.72, 0, 1], [0.6, 1.5, -1, 0.46, 0.9, 0, 1], [-0.2, 0.2, 1.8, 2.4, 0, 0.45, 1, 1], [-0.3, 0.3, 2.4, 4.7, -0.14, 0, 1]],
  b66: [[-0.5, 0.5, 6.8, 9.5, -0.33, 0, 1]],
  t2: [[-0.3, 0.3, 3.9, 5.1, 0, 0, 1], [0.3, 1.1, -1.3, 0, null, 0, 1]],
  il28: [[-0.4, 0.4, 5.711, 6.9, 0, 0.45, 1, 1], [2.3, 4.5, -0.1, 1.2, 3.385, 0, 1]],
};
MOUTH.cl13 = MOUTH.sabre;
MOUTH.f1 = MOUTH.t2;
MOUTH.il28ddr = MOUTH.il28;

function flapsOf(kind: string): Flap[] {
  const out: Flap[] = [];
  (MOUTH[kind] ?? []).forEach(([x0, x1, z0, z1, to, a, b, leg], i) => {
    for (const s of x0 < 0 ? [0] : [1, -1]) {
      out.push({ of: 'kapakY', name: `agiz${i}${s}`, test: (x, _y, z, key) => { const q = s ? x * s : x; return z >= z0 && z < z1 && (key === 'bacak' ? !!leg && q > 0 : !(leg && key === 'karin') && q >= x0 && q < x1); }, shrink: [to === null ? null : (s || 1) * to, a, b], leg: !!leg });
    }
  });
  const p = PAIR[kind];
  if (p) {
    out.push({ of: 'kapak', name: 'yuva', test: (_x, _y, _z, key) => key === 'yuva', shrink: [p[0], 0.15, 0.55] });
    out.push({ of: 'kapak', name: 'kapaki', test: (x) => x < p[0], pivot: [p[0] - p[1], p[2], 0], sgn: 1 });
  }
  const n = NOSE_PAIR[kind];
  if (n) for (const s of [1, -1]) out.push({ of: 'takimN', name: s > 0 ? 'kapakNl' : 'kapakNr', test: (x, _y, _z, key) => key === 'solid' && x * s > n[0] * 0.4, pivot: [s * n[0], n[1], n[2]], axis: [0, 0, 1], sgn: -s });
  return [...out, ...(FLAPS[kind] ?? [])];
}

const both = (f: (s: 1 | -1) => Flap[]): Flap[] => [...f(1), ...f(-1)];
/** Modele özel ayrılan kapaklar. */
const FLAPS: Record<string, Flap[]> = {
  // Payandanın gövdedeki kulakları
  b66: both((s) => [{ of: 'kapakY', name: 'kulak', side: s, test: (x, y, z) => x * s > 1 && y > -0.6 && z > -1.4, tuck: [0, 0, -0.3, 0.1, 0] }]),
  // İniş farı nasele, burun yuvasının arkasındaki koyu levha gövdeye çekilir
  il28: [...both((s) => [{ of: 'kapakY', name: 'far', side: s, test: (x, _y, z) => x * s > 2 && z > 1.6, tuck: [0, 0, -0.14, 0.36, -0.12] }]), { of: 'kapakY', name: 'arka', test: (x, _y, z) => Math.abs(x) < 0.3 && z < 5, tuck: [0, 0, 0, 0.25, 0] }],
};
FLAPS.il28ddr = FLAPS.il28;
/** Koyu yuva (kurucunun ayırdığı dilim), kapaklar kapanırken x'e doğru daralır. */
const well = (name: string, key: string, x: number, from: number, to: number, test?: (x: number) => boolean): Flap => ({ of: 'kapak', name, test: (q, _y, _z, k) => k === key && (!test || test(q)), shrink: [x, from, to] });
// F-104: burnun iki kapağı kendi menteşesinden içe kapanır
FLAPS.f104 = [well('yuva', 'yuva', 0.3, 0.25, 0.95), well('burunyuva', 'burunyuva', 0, 0.15, 0.85), { of: 'kapak', name: 'burunk', test: (_x, _y, z) => z > 3, pivot: [0.212, -0.52, 4.67], axis: [0, 0.03, 1], sgn: -1 }];
FLAPS.f104g = FLAPS.f104;
FLAPS.f104j = FLAPS.f104;
// F-8: karnın büyük kapağı dışa, arkasındaki küçük kapak ve burun kapakları içe kapanır; perde gövdeye çekilir
FLAPS.f8u = [
  well('yuvai', 'yuva', 0.24, 0.1, 0.8, (x) => x < 0.24), well('yuva', 'yuva', 0.5, 0.3, 0.95), well('burunyuva', 'burunyuva', 0, 0.15, 0.85),
  { of: 'kapak', name: 'perde', test: (_x, _y, _z, k) => k === 'perde', tuck: [0, 0, 0, 0.22, 0] },
  { of: 'kapak', name: 'burunk', test: (_x, _y, z) => z > 3, pivot: [0.2, -0.68, 4.51], axis: [0, 0.056, 1], sgn: -1 },
  { of: 'kapak', name: 'arkak', test: (_x, y, z) => y < -0.9 && z < -0.7, pivot: [0.38, -0.963, -1], axis: [0, 0, 1], sgn: -1 },
  { of: 'kapak', name: 'karink', test: (x, y) => y < -0.86 && x < 0.5, pivot: [0.236, -0.95, 0.2], axis: [0, 0.0375, 1], sgn: 1 },
];
FLAPS.he162 = [well('yuva', 'yuva', 0.3, 0.2, 0.85), well('burunyuva', 'burunyuva', 0.1, 0.2, 0.85), { of: 'kapak', name: 'burunk', test: (_x, _y, z) => z > 2, pivot: [0.13, -0.37, 3.13], axis: [0, 0.149, 1], sgn: -1 }];
FLAPS.f9f = [well('yuva', 'yuva', 0, 0.15, 0.85)];

/** Bacak gibi hareket eden kapak eklemleri (He 177: nasel başına dıştaki bacak). */
const LEG_JOINTS: Record<string, readonly string[]> = { he177: ['kapakL', 'kapakR'] };

/** Toplanınca da tekerinin bir kısmı dışarıda kalan uçaklar: takım uçuşta gizlenmez. */
const HALF_OUT = new Set(['b17', 'il2', 'il2m3', 'blenheim', 'halifax', 'pe8', 'hs129', 'ki21', 'f4f']);

/** Toplanınca gövdenin yan yüzüne yatan teker (radyan; altı içeri). */
const LEAN: Record<string, number> = { f4f: 0.42 };

/** Kapakların başladığı an ve kapaklı bacağın yuvasına vardığı an (toplanma süresinin payı). */
const DOOR_FROM = 0.62;
const LEG_TILL = 0.66;
/** Yuvanın kabuğu kapakların yolunun bu payında görünmeye başlar. */
const COVER_FROM = 0.9;
/** Toplanan bacağın menteşeden yukarıda çizilen payı (m); yuvası açık görünen uçakta bacak bütün çizilir. */
const ROOT = 0.05;
const WHOLE = new Set(['f104', 'f104g', 'f104j', 'f8u']);
/** Ana bacağın menteşesi kanadın yüzünden aşağıda kalan uçaklar: menteşe bu kadar yukarı, bacağın kanada girdiği yere alınır (m). */
const LIFT: Record<string, number> = {
  ar234: 0.6, ar234c: 0.78, f8f: 0.33, ad4: 0.29, sb2c: 0.26, f6f: 0.25, p51d: 0.25, canberra: 0.23, b57b: 0.22, a6m: 0.21, a6m5: 0.21, fw190: 0.2, la7: 0.17, p40: 0.16, yak3: 0.15,
};

/** Hareketli parça: menteşesi, ekseni, toplanmış hâli ve zamanı. */
export interface GearMove {
  name: string;
  /** Yansız ad (tablo anahtarı). */
  base: string;
  /** 1 sol, −1 sağ, 0 ortada. */
  side: number;
  door: boolean;
  o: THREE.Object3D;
  p: THREE.Vector3;
  axis: THREE.Vector3;
  /** Tam toplanınca dönüş (radyan, işaretli); ang0 kurucunun açısı (tabloda satır yoksa geçerli). */
  ang: number;
  ang0: number;
  /** Bacağın kendi ekseni (burulma): menteşeden aksa. Burulan yalnız bacak ve teker (core), bacağın kapağı değil. */
  own: THREE.Vector3;
  twist: number;
  core: THREE.Group | null;
  slide: THREE.Vector3;
  size: THREE.Vector3;
  yaw: number;
  /** Yolun ne kadarında yuvasında (ayrı kapağı varsa LEG_TILL). */
  span: number;
  /** Üst parça (bacağın ucundaki teker, katlanan kol): onunla birlikte de döner. */
  parent: string | null;
  /** Toplanmış hâli FLAPS'ta verildi (çözücü aramaz). */
  given?: boolean;
  /** FLAPS parçasının ayrıldığı eklem: o koparsa parça da gider. */
  src?: THREE.Object3D;
  e: number;
}

const _m = new THREE.Matrix4();
const _q = new THREE.Matrix4();
const _a = new THREE.Vector3();
const _b = new THREE.Vector3();
const _d = new THREE.Vector3();
const _r = new THREE.Quaternion();
const _s = new THREE.Vector3();
const UP = new THREE.Vector3(0, 1, 0);

/** Parçanın e ilerlemesindeki (0 inik, 1 toplanmış) dönüşümü: dış grubun matrisi (iç grup −menteşede). */
export function moveMatrix(m: GearMove, e: number, out: THREE.Matrix4): THREE.Matrix4 {
  // Açısı 0 olan bacak dönmez, yuvasına kayarak girer (F4F'nin elle toplanan takımı)
  const w = ease(m.ang ? (e - 0.5) / 0.5 : e);
  out.makeTranslation(m.p.x + m.slide.x * w, m.p.y + m.slide.y * w, m.p.z + m.slide.z * w);
  out.multiply(_q.makeScale(1 + (m.size.x - 1) * w, 1 + (m.size.y - 1) * w, 1 + (m.size.z - 1) * w));
  if (m.yaw) out.multiply(_q.makeRotationY(m.yaw * ease(e)));
  if (m.ang) out.multiply(_q.makeRotationAxis(m.axis, m.ang * e));
  return out;
}

/** Bacağın kendi ekseninde burulması (model ekseninde: core grubunun matrisi). */
export function twistMatrix(m: GearMove, e: number, out: THREE.Matrix4): THREE.Matrix4 {
  out.makeTranslation(m.p.x, m.p.y, m.p.z).multiply(_q.makeRotationAxis(m.own, m.twist * ease((e - 0.08) / 0.8)));
  return out.multiply(_q.makeTranslation(-m.p.x, -m.p.y, -m.p.z));
}

/** Tablodaki toplanmış hâli parçaya yazar (sağ yanda ayna). base: tabloda yoksa kurucunun açısı (radyan, işaretli). */
export function setTuck(m: GearMove, t: Tuck | undefined, base: number): void {
  const s = m.side < 0 ? -1 : 1;
  m.ang = t && t[0] !== undefined ? (Math.sign(base) || 1) * t[0] * (Math.PI / 180) : base;
  m.twist = (((t?.[1] ?? 0) * Math.PI) / 180) * s;
  m.slide.set((t?.[2] ?? 0) * s, t?.[3] ?? 0, t?.[4] ?? 0);
  m.size.set(t?.[5] ?? 1, t?.[6] ?? 1, t?.[7] ?? 1);
  m.yaw = (((t?.[8] ?? 0) * Math.PI) / 180) * s;
}

// ---------------------------------------------------------------- geometri dilimleri

const cutsOf = (g: Geo): GeoCut[] => (g.userData.cuts as GeoCut[] | undefined) ?? [{ key: '', start: 0, count: g.getAttribute('position').count }];

const rangeCache = new WeakMap<Geo, Map<string, Geo>>();
/** Aynı köşeleri paylaşan, yalnız [from, to) köşelerini çizen geometri (hepsi ise kendisi). */
const cutCache = new WeakMap<Geo, Map<string, Geo>>();
/**
 * Bacağın menteşeden yukarıda, inikken gövdenin ya da kanadın içinde kalan kökü katlanınca öbür yandan dışarı çıkıyordu: toplanırken
 * çizilen bacak `top` yüksekliğinden kesilir.
 */
function cutTop(g: Geo, from: number, to: number, top: number): Geo {
  let by = cutCache.get(g);
  if (!by) cutCache.set(g, (by = new Map()));
  const key = `${from}-${to}-${top.toFixed(3)}`;
  const hit = by.get(key);
  if (hit) return hit;
  const names = Object.keys(g.attributes);
  const src = names.map((n) => g.attributes[n]);
  const y = g.getAttribute('position').array;
  // Önce sayım: bütün kalan üçgen 3, ikisi altta olan dörtgen (6), biri altta olan 3 köşe
  let whole = true;
  let count = 0;
  for (let i = from; i < to; i += 3) {
    const under = (y[i * 3 + 1] <= top ? 1 : 0) + (y[i * 3 + 4] <= top ? 1 : 0) + (y[i * 3 + 7] <= top ? 1 : 0);
    if (under !== 3) whole = false;
    count += under === 2 ? 6 : under ? 3 : 0;
  }
  let o: Geo;
  if (whole) o = range(g, from, to);
  else {
    const out = src.map((s) => new Float32Array(count * s.itemSize));
    let at = 0;
    // Köşe: iki uç ve aradaki yer (k 0: a)
    const put = (a: number, b: number, k: number) => {
      for (let j = 0; j < src.length; j++) {
        const s = src[j].itemSize;
        const from = src[j].array;
        const to = out[j];
        for (let c = 0; c < s; c++) to[at * s + c] = k ? from[a * s + c] * (1 - k) + from[b * s + c] * k : from[a * s + c];
      }
      at++;
    };
    const A = [0, 0, 0, 0];
    const B = [0, 0, 0, 0];
    const K = [0, 0, 0, 0];
    for (let i = from; i < to; i += 3) {
      let n = 0;
      for (let k = 0; k < 3; k++) {
        const a = i + k, b = i + ((k + 1) % 3), ya = y[a * 3 + 1], yb = y[b * 3 + 1];
        if (ya <= top) {
          A[n] = B[n] = a;
          K[n++] = 0;
        }
        if (ya <= top !== yb <= top) {
          A[n] = a;
          B[n] = b;
          K[n++] = (top - ya) / (yb - ya);
        }
      }
      for (let k = 1; k + 1 < n; k++) {
        put(A[0], B[0], K[0]);
        put(A[k], B[k], K[k]);
        put(A[k + 1], B[k + 1], K[k + 1]);
      }
    }
    o = new THREE.BufferGeometry();
    names.forEach((n, j) => o.setAttribute(n, new THREE.BufferAttribute(out[j], src[j].itemSize)));
    o.computeBoundingSphere();
  }
  by.set(key, o);
  return o;
}

function range(g: Geo, from: number, to: number): Geo {
  if (from === 0 && to === g.getAttribute('position').count) return g;
  let by = rangeCache.get(g);
  if (!by) rangeCache.set(g, (by = new Map()));
  const key = `${from}-${to}`;
  let o = by.get(key);
  if (o) return o;
  o = new THREE.BufferGeometry();
  for (const n of Object.keys(g.attributes)) o.setAttribute(n, g.attributes[n]);
  o.setDrawRange(from, to - from);
  if (!g.boundingSphere) g.computeBoundingSphere();
  o.boundingSphere = g.boundingSphere;
  by.set(key, o);
  return o;
}

const pickCache = new WeakMap<Geo, Map<string, [Geo | null, Geo | null]>>();
/** Üçgenleri ikiye ayırır: [teste uyan, kalan]; köşeler paylaşılır, yalnız dizin yeni. */
function pick(g: Geo, id: string, test: Flap['test'], solid: boolean): [Geo | null, Geo | null] {
  let by = pickCache.get(g);
  if (!by) pickCache.set(g, (by = new Map()));
  const hit = by.get(id);
  if (hit) return hit;
  const pos = g.getAttribute('position');
  const idx = g.index;
  const n = idx ? idx.count : pos.count;
  const cuts = cutsOf(g);
  const lists: [number[], number[]] = [[], []];
  for (let i = 0; i < n; i += 3) {
    const t = [0, 1, 2].map((k) => (idx ? idx.getX(i + k) : i + k));
    const at = (f: (k: number) => number) => (f(t[0]) + f(t[1]) + f(t[2])) / 3;
    const key = solid ? 'solid' : cuts.find((c) => t[0] >= c.start && t[0] < c.start + c.count)?.key ?? '';
    lists[test(at((k) => pos.getX(k)), at((k) => pos.getY(k)), at((k) => pos.getZ(k)), key) ? 0 : 1].push(...t);
  }
  const make = (list: number[]): Geo | null => {
    if (!list.length) return null;
    const o = new THREE.BufferGeometry();
    for (const k of Object.keys(g.attributes)) o.setAttribute(k, g.attributes[k]);
    o.setIndex(pos.count > 65535 ? new THREE.Uint32BufferAttribute(list, 1) : new THREE.Uint16BufferAttribute(list, 1));
    const box = new THREE.Box3();
    for (const k of list) box.expandByPoint(_a.fromBufferAttribute(pos, k));
    o.boundingBox = box;
    o.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
    // Dilimler köşe sırasına göre: ikinci ayırma da aynı adları görür
    if (g.userData.cuts) o.userData.cuts = g.userData.cuts;
    return o;
  };
  const res: [Geo | null, Geo | null] = [make(lists[0]), lists[0].length ? make(lists[1]) : g];
  by.set(id, res);
  return res;
}

// ---------------------------------------------------------------- teker geometrisi

interface WheelGeo { slow: Geo; fast: Geo }

/** Renk ve parlaklıkla küçük levha (lastikteki kayma işareti, jant deliği): teker ekseninde, x yanı sd. */
function decal(pts: [number, number][], x: number, sd: number, col: number, shine: number): { pos: number[]; nor: number[]; col: number[]; dk: number[] } {
  const o = { pos: [] as number[], nor: [] as number[], col: [] as number[], dk: [] as number[] };
  const c = new THREE.Color(col);
  const m = pts.reduce((q, p) => [q[0] + p[0] / pts.length, q[1] + p[1] / pts.length], [0, 0]);
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i];
    const b = pts[(i + 1) % pts.length];
    for (const p of sd > 0 ? [m, a, b] : [m, b, a]) {
      o.pos.push(x, p[0], p[1]);
      o.nor.push(sd, 0, 0);
      o.col.push(c.r, c.g, c.b);
      o.dk.push(0, shine);
    }
  }
  return o;
}

const len = (y: number, z: number) => Math.sqrt(y * y + z * z);
/** Tekerin duruşu: X ekseninden aksa dönüş (aks düzse birim). */
const poseOf = (w: GearWheel, out: THREE.Quaternion): THREE.Quaternion => (w.ax ? out.setFromUnitVectors(_s.set(1, 0, 0), _b.set(...w.ax)) : out.identity());

/**
 * Tekerin kendi geometrisi, aks başlangıçta ve X ekseninde. slow: lastikte dönüşü gösteren izler (tozlu dilim, dilim dilim ton, yanakta
 * beyaz kayma işareti) ve düz jantta hafifletme delikleri; fast: aynı tekerin döndüğünde görünen bulanığı (renk ve normal aksın
 * çevresinde ortalanır, üstünde çok soluk iki dilim). Ayrıntı ağının yanında saklanır (userData.rolls): model arka planda kurulduysa
 * onunla birlikte gelir.
 */
function wheelGeo(g: Geo, cut: GeoCut, w: GearWheel): WheelGeo {
  const by = (g.userData.rolls ??= new Map<string, WheelGeo>()) as Map<string, WheelGeo>;
  const hit = by.get(cut.key);
  if (hit) return hit;
  const take = (name: string) => {
    const a = g.getAttribute(name) as THREE.BufferAttribute;
    return Float32Array.from((a.array as Float32Array).subarray(cut.start * a.itemSize, (cut.start + cut.count) * a.itemSize));
  };
  const pos = take('position');
  const nor = take('normal');
  const col = take('color');
  const dk = take('dk');
  const n = cut.count;
  const back = poseOf(w, new THREE.Quaternion()).invert();
  const lum = (i: number) => col[i * 3] * 0.3 + col[i * 3 + 1] * 0.59 + col[i * 3 + 2] * 0.11;
  let face = 0;
  for (let i = 0; i < n * 3; i += 3) {
    if (w.ax) {
      _a.set(pos[i] - w.x, pos[i + 1] - w.y, pos[i + 2] - w.z).applyQuaternion(back).toArray(pos, i);
      _a.fromArray(nor, i).applyQuaternion(back).toArray(nor, i);
    } else {
      pos[i] -= w.x;
      pos[i + 1] -= w.y;
      pos[i + 2] -= w.z;
    }
    if (len(pos[i + 1], pos[i + 2]) < w.r * 0.5) face = Math.max(face, Math.abs(pos[i]));
  }
  // Bulanık: yarıçap halkası ve yan başına ortalama (üçgenin alanıyla)
  const NB = 26;
  const bin = (r: number, x: number) => Math.min(NB - 1, Math.floor(r * (NB - 1))) * 2 + (x > 0 ? 1 : 0);
  const sum = new Float64Array(NB * 2 * 7);
  // Üçgen başına dört örnek (ağırlık merkezi koordinatları U, V); i köşenin üç sayısının başı
  const U = [0.6, 0.2, 0.2, 0.34];
  const V = [0.2, 0.6, 0.2, 0.33];
  for (let i = 0; i < n * 3; i += 9) {
    const ax = pos[i], ay = pos[i + 1], az = pos[i + 2];
    const px = pos[i + 3] - ax, py = pos[i + 4] - ay, pz = pos[i + 5] - az;
    const qx = pos[i + 6] - ax, qy = pos[i + 7] - ay, qz = pos[i + 8] - az;
    const cx = py * qz - pz * qy, cy = pz * qx - px * qz, cz = px * qy - py * qx;
    const area = Math.sqrt(cx * cx + cy * cy + cz * cz) + 1e-9;
    const d = (i / 3) * 2 + 1;
    for (let k = 0; k < 4; k++) {
      const u = U[k], v = V[k], t = 1 - u - v;
      const x = ax * t + pos[i + 3] * u + pos[i + 6] * v;
      const y = ay * t + pos[i + 4] * u + pos[i + 7] * v;
      const z = az * t + pos[i + 5] * u + pos[i + 8] * v;
      const r = len(y, z);
      const b = bin(r / w.r, x) * 7;
      const ny = nor[i + 1] * t + nor[i + 4] * u + nor[i + 7] * v;
      const nz = nor[i + 2] * t + nor[i + 5] * u + nor[i + 8] * v;
      sum[b] += (col[i] * t + col[i + 3] * u + col[i + 6] * v) * area;
      sum[b + 1] += (col[i + 1] * t + col[i + 4] * u + col[i + 7] * v) * area;
      sum[b + 2] += (col[i + 2] * t + col[i + 5] * u + col[i + 8] * v) * area;
      sum[b + 3] += (nor[i] * t + nor[i + 3] * u + nor[i + 6] * v) * area;
      sum[b + 4] += (r > 1e-4 ? (ny * y + nz * z) / r : 0) * area;
      sum[b + 5] += (dk[d] * t + dk[d + 2] * u + dk[d + 4] * v) * area;
      sum[b + 6] += area;
    }
  }
  const fcol = new Float32Array(n * 3);
  const fnor = new Float32Array(n * 3);
  const fdk = Float32Array.from(dk);
  for (let i = 0; i < n; i++) {
    const j = i * 3;
    const y = pos[j + 1], z = pos[j + 2];
    const r = len(y, z);
    const b = bin(r / w.r, pos[j]) * 7;
    const full = sum[b + 6];
    const q = full || 1;
    // Soluk iki dilim: hızlı tekerde ışığın kaydığı görülsün (açının iki katının kosinüsü)
    const k = 1 + 0.1 * (r ? (y * y - z * z) / (r * r) : 1);
    fcol[j] = (full ? sum[b] / q : col[j]) * k;
    fcol[j + 1] = (full ? sum[b + 1] / q : col[j + 1]) * k;
    fcol[j + 2] = (full ? sum[b + 2] / q : col[j + 2]) * k;
    const nx = sum[b + 3] / q;
    const nr = sum[b + 4] / q;
    const l = len(nx, nr) || 1;
    if (full && l > 0.2) {
      fnor[j] = nx / l;
      fnor[j + 1] = r > 1e-4 ? (nr / l) * (y / r) : 0;
      fnor[j + 2] = r > 1e-4 ? (nr / l) * (z / r) : 0;
    } else {
      fnor[j] = nor[j];
      fnor[j + 1] = nor[j + 1];
      fnor[j + 2] = nor[j + 2];
    }
    if (full) fdk[i * 2 + 1] = sum[b + 5] / q;
  }
  const make = (p: Float32Array, m: Float32Array, c: Float32Array, d: Float32Array): Geo => {
    const o = new THREE.BufferGeometry();
    o.setAttribute('position', new THREE.BufferAttribute(p, 3));
    o.setAttribute('normal', new THREE.BufferAttribute(m, 3));
    o.setAttribute('color', new THREE.BufferAttribute(c, 3));
    o.setAttribute('dk', new THREE.BufferAttribute(d, 2));
    o.boundingSphere = new THREE.Sphere(new THREE.Vector3(), Math.hypot(w.r, w.w) * 1.1);
    return o;
  };
  const fast = make(pos, fnor, fcol, fdk);
  // Lastik (koyu ve dış halkada): dilim dilim ton, bir yanı tozlu
  const dust = new THREE.Color(0x8a7f6a);
  for (let i = 0; i < n; i++) {
    if (len(pos[i * 3 + 1], pos[i * 3 + 2]) < 0.62 * w.r || lum(i) > 0.12) continue;
    const u = (Math.atan2(pos[i * 3 + 2], pos[i * 3 + 1]) / (Math.PI * 2) + 1) % 1;
    const tone = 1 + 0.42 * Math.sin(u * Math.PI * 2 * 3 + 0.7) * Math.cos(u * Math.PI * 2 * 5);
    const d = 0.34 * ease(1 - Math.abs(((u - 0.18 + 1.5) % 1) - 0.5) / 0.14) + 0.2 * ease(1 - Math.abs(((u - 0.64 + 1.5) % 1) - 0.5) / 0.07);
    col[i * 3] = col[i * 3] * tone * (1 - d) + dust.r * d;
    col[i * 3 + 1] = col[i * 3 + 1] * tone * (1 - d) + dust.g * d;
    col[i * 3 + 2] = col[i * 3 + 2] * tone * (1 - d) + dust.b * d;
  }
  // Kayma işareti (lastik ile janttaki boya çizgisi) iki yanakta; düz jantta altı delik
  const add: ReturnType<typeof decal>[] = [];
  const arc = (r0: number, r1: number, a: number, h: number): [number, number][] => [[r0, -h], [r1, -h], [r1, h], [r0, h]].map(([r, d]) => {
    const t = a + d / r;
    return [Math.cos(t) * r * w.r, Math.sin(t) * r * w.r] as [number, number];
  });
  for (const sd of [1, -1]) {
    const x = sd * (w.w / 2 + 0.003);
    add.push(decal(arc(0.62, 0.83, 0.4, 0.035), x, sd, 0xd9d6cb, 0.3), decal(arc(0.62, 0.83, 0.4 + Math.PI, 0.035), x, sd, 0xb8492f, 0.3));
    // Yalnız sade jant yüzünde (kurucusu delik, cıvata ya da kol koymuş tekerde gerek yok): köşe sayısından
    if (n > 1400) continue;
    for (let k = 0; k < 6; k++) {
      const a = (k / 6) * Math.PI * 2 + 0.25;
      const q = Array.from({ length: 6 }, (_, i) => {
        const t = (i / 6) * Math.PI * 2;
        return [Math.cos(a) * 0.405 * w.r + Math.cos(t) * 0.075 * w.r, Math.sin(a) * 0.405 * w.r + Math.sin(t) * 0.075 * w.r] as [number, number];
      });
      add.push(decal(q, sd * (Math.min(face, w.w * 0.44) + 0.004), sd, 0x1b1b1d, 0.1));
    }
  }
  const cat = (a: Float32Array, k: 'pos' | 'nor' | 'col' | 'dk') => {
    const more = add.flatMap((d) => d[k]);
    const o = new Float32Array(a.length + more.length);
    o.set(a);
    o.set(more, a.length);
    return o;
  };
  const res = { slow: make(cat(pos, 'pos'), cat(nor, 'nor'), cat(col, 'col'), cat(dk, 'dk')), fast };
  by.set(cut.key, res);
  return res;
}

/** Ağlardaki bütün tekerleri önceden kur (models.ts packModel). */
export function rollWheels(geos: (Geo | null)[], wheels: GearWheel[]): void {
  for (const g of geos) if (g && !g.index && g.userData.cuts) for (const c of cutsOf(g)) if (/^w\d/.test(c.key)) wheelGeo(g, c, wheels[Number(c.key.slice(1))]);
}

const rodGeos = new Map<string, Geo>();
let rodBase: Geo | null = null;
/** Birim destek (y boyunca 0–1, yarıçap 1), bacağın boyasında. */
function unitRod(color: number, shine: number): Geo {
  const key = `${color}|${shine}`;
  let g = rodGeos.get(key);
  if (g) return g;
  rodBase ??= new THREE.CylinderGeometry(1, 1, 1, 7, 1, true).toNonIndexed().translate(0, 0.5, 0);
  const n = rodBase.getAttribute('position').count;
  const c = new THREE.Color(color);
  g = new THREE.BufferGeometry();
  g.setAttribute('position', rodBase.getAttribute('position'));
  g.setAttribute('normal', rodBase.getAttribute('normal'));
  g.setAttribute('color', new THREE.BufferAttribute(Float32Array.from({ length: n * 3 }, (_, i) => [c.r, c.g, c.b][i % 3]), 3));
  g.setAttribute('dk', new THREE.BufferAttribute(Float32Array.from({ length: n * 2 }, (_, i) => (i % 2 ? shine : 0)), 2));
  rodGeos.set(key, g);
  return g;
}

// ---------------------------------------------------------------- takım

/** Eklemin ağları (buildAircraftModel). */
export interface GearMeshes { solid: THREE.Mesh | null; detail: THREE.Mesh | null; glass: THREE.Mesh | null }

export interface GearSource {
  kind: string;
  root: THREE.Object3D;
  joints: Record<string, THREE.Object3D>;
  inners: Record<string, THREE.Object3D>;
  meshes: Record<string, GearMeshes>;
  parents: Record<string, string | undefined>;
  lods: { mesh: THREE.Mesh; full: Geo; lod: Geo }[];
  wheels: GearWheel[];
  /** Eklem dışı ayrıntı ağı (sabit tekerler burada). */
  detail: THREE.Mesh | null;
}

interface Wheel { hub: THREE.Object3D; mesh: THREE.Mesh; geo: WheelGeo; r: number; a: number; fast: boolean; fixed: boolean; leg: GearMove | null }
interface Stay { mesh: THREE.Mesh; leg: GearMove; a: THREE.Vector3; b: THREE.Vector3; r: number }
/** Bacağın ağı: yakında inik (destekler içinde) ve toplanırken (destekler ayrı), uzakta aynıları tekerleriyle. */
interface Leg { mesh: THREE.Mesh; rest: Geo; near: Geo; down: Geo; far: Geo }

export class GearRig {
  readonly moves: GearMove[] = [];
  readonly halfOut: boolean;
  /** Toplanma süresinin çarpanı: ayrı kapağı olan uçakta kapaklar tekerden sonra kapanır. */
  readonly pace: number;
  private readonly lean: number;
  private readonly legs: Leg[] = [];
  private readonly stays: Stay[] = [];
  readonly wheels: Wheel[] = [];
  /** Yuvaları kapatan kabuklar: kapaklar kapanırken gövdenin içinden yerine iner (at: yeri, from: içeri kayması). */
  private readonly covers: { o: THREE.Object3D; at: THREE.Vector3; from: THREE.Vector3 }[] = [];
  /** Koyu yuva ağızları. */
  readonly wells: { o: THREE.Object3D; x: number | null; from: number; to: number; leg: boolean; k: number; src?: THREE.Object3D }[] = [];
  /** Kanadıyla birlikte kopan parçalar: bir daha çizilmez. */
  private readonly lost = new Set<THREE.Object3D>();
  private rods = false;
  private shown: boolean | null = null;
  private lod = false;
  private t = -1;
  private side = 0;
  private roll = 0;
  /** Takside dönen bacak (burun, kuyruk üstü duranda arka teker), ana tekerlerden uzaklığı (m; arkadaysa eksi) ve o anki açısı. */
  private helm: GearMove | null = null;
  private helmArm = 0;
  private helmAt = 0;

  constructor(src: GearSource) {
    const { kind, joints, inners, meshes } = src;
    this.halfOut = HALF_OUT.has(kind);
    this.lean = LEAN[kind] ?? 0;
    const table = TUCK[kind] ?? {};
    const legJoints = LEG_JOINTS[kind] ?? [];
    const add = (name: string, base: string, o: THREE.Object3D, p: THREE.Vector3, axis: THREE.Vector3, ang: number, door: boolean, side: number, parent: string | null) => {
      const m: GearMove = {
        name, base, side, door, o, p, axis, ang, ang0: ang, own: new THREE.Vector3(0, -1, 0), twist: 0, core: null, slide: new THREE.Vector3(), size: new THREE.Vector3(1, 1, 1), yaw: 0, span: 1, parent, e: -1,
      };
      setTuck(m, table[base], ang);
      o.matrixAutoUpdate = false;
      o.visible = !!parent;
      this.moves.push(m);
      return m;
    };
    for (const [n, k] of [...MAIN, ...GEAR_EXTRA]) {
      const o = joints[n];
      if (!o) continue;
      const side = /L[TDC]?$/.test(n) ? 1 : /R[TDC]?$/.test(n) ? -1 : 0;
      if (LIFT[kind] && (n === 'takimL' || n === 'takimR')) {
        o.position.y += LIFT[kind];
        inners[n].position.y -= LIFT[kind];
      }
      add(n, side ? n.replace(/[LR](?=[TDC]?$)/, '') : n, o, o.position.clone(), (o.userData.axis as THREE.Vector3 | undefined) ?? new THREE.Vector3(1, 0, 0), k * (Math.PI / 2),
        n.startsWith('kapak') && !legJoints.includes(n), side, src.parents[n] ?? null);
    }
    for (const n of GEAR_COVER) if (joints[n]) this.covers.push({ o: joints[n], at: joints[n].position.clone(), from: inward(inners[n]) });
    for (const f of flapsOf(kind)) for (const m of this.moves.filter((q) => q.base === f.of)) this.split(src, kind, f, m, add);
    // Gövdenin sabit ağındaki koyu yuva (Me 410): uçuşta görünmez
    if (src.detail && cutsOf(src.detail.geometry).some((c) => c.key === 'yuva')) for (const side of [1, -1]) {
      const name = side > 0 ? 'govdeL' : 'govdeR';
      meshes[name] = { solid: null, detail: src.detail, glass: null };
      this.split(src, kind, { of: '', name: 'yuva', test: (x, _y, _z, key) => x > 0 && key === 'yuva', shrink: [PAIR[kind]?.[0] ?? null, 0.15, 0.55] }, { name, side, p: new THREE.Vector3(), axis: UP } as GearMove, add);
    }
    // Bacağın kendi ekseni: menteşeden kendi tekerine
    const mains = src.wheels.filter((w) => Math.abs(w.x) > 0.45);
    const mids = src.wheels.filter((w) => Math.abs(w.x) <= 0.45);
    const away = (m: GearMove, w: GearWheel) => Math.hypot(w.x - m.p.x, w.z - m.p.z);
    for (const m of this.moves) {
      if (m.door || m.parent) continue;
      const w = (m.side ? mains.filter((q) => q.x * m.side > 0) : mids).sort((a, b) => away(m, a) - away(m, b))[0];
      if (w) m.own.set(0, w.y - m.p.y, w.z - m.p.z).normalize();
      const ms = meshes[m.name];
      if (m.twist && ms?.detail) {
        m.core = new THREE.Group();
        m.core.matrixAutoUpdate = false;
        inners[m.name].add(m.core);
        m.core.add(ms.detail);
      }
    }
    const helm = this.moves.find((m) => m.name === 'takimN');
    const tip = helm && [...mids].sort((a, b) => away(helm, a) - away(helm, b))[0];
    const rest = tip ? src.wheels.filter((w) => Math.abs(w.z - tip.z) > 0.8) : [];
    if (helm && tip && rest.length) {
      this.helm = helm;
      this.helmArm = tip.z - rest.reduce((a, w) => a + w.z, 0) / rest.length;
    }
    for (const m of [...this.moves]) {
      const d = meshes[m.name]?.detail;
      if (d) this.place(src, d, m.core ?? inners[m.name], m);
    }
    if (src.detail) this.place(src, src.detail, src.root, null);
    // Kapağı olan bacak yolun üçte ikisinde yuvasındadır, kapaklar ondan sonra kapanır. Kapak hangi bacağın: yakın olanın
    const nose = joints.takimN?.position.z;
    const main = (joints.takimL ?? joints.takimLC)?.position.z;
    const ofNose = (m: GearMove) => {
      const z = midZ(m.o);
      return nose !== undefined && z !== null && (main === undefined || Math.abs(z - nose) < Math.abs(z - main));
    };
    const doors = this.moves.filter((m) => m.door && m.ang);
    const [nd, md] = [doors.some(ofNose), doors.some((m) => !ofNose(m))];
    for (const m of this.moves) if (!m.door && (m.side ? md : nd)) m.span = LEG_TILL;
    this.pace = doors.length ? 1.45 : 1.1;
  }

  /** Birleşik kapaktan bir parçayı kendi menteşesine ayırır. */
  private split(src: GearSource, kind: string, f: Flap, m: GearMove, add: (name: string, base: string, o: THREE.Object3D, p: THREE.Vector3, axis: THREE.Vector3, ang: number, door: boolean, side: number, parent: string | null) => GearMove): void {
    const s = m.side < 0 ? -1 : 1;
    const got: [THREE.Mesh, Geo, Geo | null][] = [];
    const id = `${f.name}|${m.name}`;
    const test: Flap['test'] = (x, y, z, key) => f.test(x * s, y, z, key);
    const ms = src.meshes[m.name];
    for (const [mesh, solid] of [[ms.solid, true], [ms.detail, false]] as const) {
      if (!mesh || !mesh.visible) continue;
      const [inn, rest] = pick(mesh.geometry, id, test, solid);
      if (!inn) continue;
      const l = src.lods.find((q) => q.mesh === mesh);
      const [li, lr] = l ? pick(l.lod, id, test, solid) : [null, null];
      got.push([mesh, inn, li]);
      if (rest) mesh.geometry = rest;
      else mesh.visible = false;
      if (l) {
        l.full = mesh.geometry;
        l.lod = lr ?? mesh.geometry;
      }
    }
    if (!got.length) return;
    const pv = f.pivot ? new THREE.Vector3(f.pivot[0] * s, f.pivot[1], f.pivot[2]) : m.p.clone();
    // fitDoors menteşeyi kaldırdıysa eş kapağınki de aynı yükseklikte
    if (PAIR[kind] && f.of === 'kapak') pv.y = m.p.y;
    const outer = new THREE.Group();
    outer.position.copy(pv);
    const inner = new THREE.Group();
    inner.position.copy(pv).negate();
    outer.add(inner);
    for (const [mesh, g, l] of got) {
      const c = new THREE.Mesh(g, mesh.material);
      inner.add(c);
      if (l) src.lods.push({ mesh: c, full: g, lod: l });
    }
    (src.parents[m.name] ? src.inners[src.parents[m.name]!] : src.root).add(outer);
    if (f.shrink) {
      outer.visible = false;
      outer.matrixAutoUpdate = false;
      this.wells.push({ o: outer, x: f.shrink[0] === null ? null : f.shrink[0] * s, from: f.shrink[1], to: f.shrink[2], leg: !!f.leg, k: 1, src: m.o });
      return;
    }
    if (f.tuck) {
      const side = f.side ?? 0;
      const q = add(f.name + (side > 0 ? 'L' : side < 0 ? 'R' : ''), f.name, outer, pv, new THREE.Vector3(1, 0, 0), 0, true, side, null);
      setTuck(q, f.tuck, 1);
      q.given = true;
      q.src = m.o;
      return;
    }
    const ax = f.axis ? new THREE.Vector3(f.axis[0] * s, f.axis[1], f.axis[2]).normalize() : m.axis;
    add(f.name + (m.side > 0 ? 'L' : m.side < 0 ? 'R' : ''), f.name, outer, pv, ax, (f.sgn ?? 1) * s * (Math.PI / 2), true, m.side, null).src = m.o;
  }

  /** Ayrıntı ağından tekerleri (ve bacaktaki destekleri) ayırır. leg: bacağı; yoksa sabit teker. */
  private place(src: GearSource, mesh: THREE.Mesh, into: THREE.Object3D, leg: GearMove | null): void {
    const g = mesh.geometry;
    if (g.index || !g.userData.cuts) return;
    const cuts = cutsOf(g);
    const ws = cuts.filter((c) => /^w\d/.test(c.key));
    const ss = leg ? cuts.filter((c) => /^s\d/.test(c.key)) : [];
    if (!ws.length && !ss.length) return;
    // Sıra (detailGeo): destekler, bacak, tekerler
    const n = g.getAttribute('position').count;
    const s1 = ss.length ? ss[ss.length - 1].start + ss[ss.length - 1].count : 0;
    const w0 = ws.length ? ws[0].start : n;
    const top = leg && leg.ang && !WHOLE.has(src.kind) ? leg.p.y + ROOT : null;
    const part = (a: number, b: number) => (top === null ? range(g, a, b) : cutTop(g, a, b, top));
    const l: Leg = { mesh, rest: range(g, 0, w0), near: part(s1, w0), down: g, far: part(s1, n) };
    this.legs.push(l);
    mesh.geometry = l.rest;
    for (const c of ws) {
      const w = src.wheels[Number(c.key.slice(1))];
      const hub = new THREE.Group();
      hub.position.set(w.x, w.y, w.z);
      poseOf(w, hub.quaternion);
      const geo = wheelGeo(g, c, w);
      const m = new THREE.Mesh(geo.slow, mesh.material);
      hub.add(m);
      into.add(hub);
      this.wheels.push({ hub, mesh: m, geo, r: w.r, a: (w.x * 7.3 + w.z * 3.1) % 6.28, fast: false, fixed: !leg, leg });
    }
    const tags = (g.userData.stays as (StayTag & { color: number; shine: number })[] | undefined) ?? [];
    if (leg) for (const c of ss) {
      const st = tags[Number(c.key.slice(1))];
      const m = new THREE.Mesh(unitRod(st.color, st.shine), mesh.material);
      m.matrixAutoUpdate = false;
      m.visible = false;
      src.root.add(m);
      this.stays.push({ mesh: m, leg, a: new THREE.Vector3(...st.a), b: new THREE.Vector3(...st.b), r: st.r });
    }
  }

  /** Teker ve destek ağları yakındaki uçakta çizilir, uzakta bacak ağı bütün. */
  private fit(): void {
    const up = this.t > 0;
    for (const l of this.legs) l.mesh.geometry = this.lod ? (up ? l.far : l.down) : up ? l.near : l.rest;
    for (const w of this.wheels) w.hub.visible = !this.lod;
    this.rods = !!this.shown && !this.lod && up;
    for (const s of this.stays) s.mesh.visible = this.rods && !this.lost.has(s.leg.o);
  }

  /** Parçanın t anındaki (0 inik, 1 toplanmış) ilerlemesi. Ana bacaklar aynı anda kilitlenmez: hangisi önde, uçağa göre. */
  private at(m: GearMove, t: number): number {
    if (m.door) return ease((t - DOOR_FROM) / (1 - DOOR_FROM));
    const late = m.side ? (m.side * this.side > 0 ? 0 : 0.06) : 0.03;
    return ease((t / m.span - late) / 0.94);
  }

  /**
   * Her karede: gear 1 inik, 0 toplanmış; own uçağa özgü sayı (hangi bacak önce); fine küçük parçalar çiziliyor mu; lod uzak görünüş.
   */
  update(gear: number, own: number, fine: boolean, lod: boolean): void {
    const t = 1 - gear;
    const show = fine && (gear > 0 || this.halfOut);
    const shut = ease((t - DOOR_FROM) / (1 - DOOR_FROM));
    for (const c of this.covers) {
      const open = fine && gear > 0;
      c.o.visible = (!open || shut > COVER_FROM) && !this.lost.has(c.o);
      c.o.position.copy(c.at).addScaledVector(c.from, open ? 1 - ease((shut - COVER_FROM) / (1 - COVER_FROM)) : 0);
    }
    const side = own < 0.5 ? 1 : -1;
    const fit = show !== this.shown || lod !== this.lod || t > 0 !== this.t > 0;
    if (show !== this.shown) {
      this.shown = show;
      for (const m of this.moves) if (!m.parent) m.o.visible = show && !this.lost.has(m.o);
      for (const w of this.wells) w.o.visible = show && w.k > 0.02 && !this.lost.has(w.o);
    }
    if (t !== this.t || side !== this.side) {
      this.t = t;
      this.side = side;
      for (const m of this.moves) {
        const e = this.at(m, t);
        if (e === m.e) continue;
        m.e = e;
        moveMatrix(m, e, m.o.matrix);
        m.o.matrixWorldNeedsUpdate = true;
        if (m.core) {
          twistMatrix(m, e, m.core.matrix);
          m.core.matrixWorldNeedsUpdate = true;
        }
      }
      if (this.lean) for (const w of this.wheels) if (w.leg?.side) w.hub.rotation.z = -w.leg.side * this.lean * ease(w.leg.e);
      for (const w of this.wells) {
        const e = clamp(w.leg ? t / LEG_TILL : (t - DOOR_FROM) / (1 - DOOR_FROM), 0, 1);
        const k = w.x === null ? 1 : 1 - ease((ease(e) - w.from) / (w.to - w.from));
        w.k = k;
        w.o.visible = show && k > 0.02 && !this.lost.has(w.o);
        const p = w.o.position;
        const x = w.x ?? p.x;
        w.o.matrix.makeTranslation(x, p.y + 0.035 * ease((ease(e) - 0.55) / 0.4), p.z).multiply(_m.makeScale(Math.max(k, 1e-3), 1, 1)).multiply(_q.makeTranslation(p.x - x, 0, 0));
        w.o.matrixWorldNeedsUpdate = true;
      }
    }
    if (fit) {
      this.lod = lod;
      this.fit();
    }
    // Destekler: gövdedeki uçtan bacağın şu anki yerine
    if (this.rods) for (const s of this.stays) {
      _a.copy(s.a).sub(s.leg.p).applyMatrix4(s.leg.o.matrix);
      _d.copy(_a).sub(s.b);
      const len = Math.max(0.02, _d.length());
      s.mesh.matrix.compose(s.b, _r.setFromUnitVectors(UP, _d.divideScalar(len)), _s.set(s.r, len, s.r));
      s.mesh.matrixWorldNeedsUpdate = true;
    }
  }

  /** Taksi: burun (ya da kuyruk) tekeri, gittiği yaya göre bacağının ekseninde döner. bend: yolun eğriliği (1/m; sağa dönüşte artı). */
  steer(bend: number): void {
    const m = this.helm;
    const a = Math.atan(bend * this.helmArm);
    if (!m || Math.abs(a - this.helmAt) < 0.003) return;
    this.helmAt = a;
    moveMatrix(m, Math.max(m.e, 0), m.o.matrix).multiply(_q.makeRotationAxis(m.own, a));
    m.o.matrixWorldNeedsUpdate = true;
  }

  /** Tekerlerin dönüşü. speed: yerdeki hız (m/sn), havada null; dt simülasyon süresi. */
  spin(dt: number, speed: number | null, gear: number): void {
    if (!this.wheels.length || dt <= 0) return;
    if (speed !== null) this.roll += (speed - this.roll) * (1 - Math.exp(-dt / 0.07));
    // Havada yavaşça durur; takım toplanırken frenlenir
    else this.roll *= Math.exp(-dt / (gear < 1 ? 0.45 : 7));
    if (this.lod || Math.abs(this.roll) < 0.01) return;
    for (const w of this.wheels) {
      if (!w.fixed && !this.shown) continue;
      const step = (this.roll / w.r) * dt;
      const fast = Math.abs(step) > (w.fast ? 0.32 : 0.42);
      if (fast !== w.fast) {
        w.fast = fast;
        w.mesh.geometry = fast ? w.geo.fast : w.geo.slow;
      }
      w.a = (w.a + clamp(step, -0.8, 0.8)) % (Math.PI * 2);
      w.mesh.rotation.x = w.a;
    }
  }

  /** Uçak kırılınca: sabit tekerler gövdenin kırık parçalarında kendi yerinde çizilir. */
  release(): void {
    for (const w of this.wheels) if (w.fixed) w.hub.removeFromParent();
  }

  /** Kopan parçanın eklemleri: bacağı, kapakları, yuvası ve destekleri kanatla birlikte gider. */
  lose(gone: ReadonlySet<THREE.Object3D>): void {
    for (const m of [...this.moves, ...this.wells, ...this.covers.map((c) => ({ o: c.o, src: undefined }))]) {
      if (!gone.has(m.o) && !(m.src && gone.has(m.src))) continue;
      this.lost.add(m.o);
      m.o.visible = false;
    }
    for (const s of this.stays) if (this.lost.has(s.leg.o)) s.mesh.visible = false;
  }
}

/** Kabuğun içeri kayması (m): ortalama yüzey yönünün tersine, kendi derinliği kadar (en çok 30 cm). */
function inward(o: THREE.Object3D): THREE.Vector3 {
  const dir = new THREE.Vector3();
  const pts: THREE.Vector3[] = [];
  o.traverse((c) => {
    const g = (c as THREE.Mesh).geometry as Geo | undefined;
    const p = g?.attributes?.position;
    if (!g || !p) return;
    const nor = g.attributes.normal;
    const n = g.index ? g.index.count : p.count;
    for (let i = 0; i < n; i += 3) {
      const [a, b, d] = [0, 1, 2].map((k) => (g.index ? g.index.getX(i + k) : i + k));
      _a.fromBufferAttribute(p, a);
      const area = _b.fromBufferAttribute(p, b).sub(_a).cross(_d.fromBufferAttribute(p, d).sub(_a)).length();
      dir.addScaledVector(_b.fromBufferAttribute(nor, a), -area);
      pts.push(_a.clone());
    }
  });
  if (!pts.length || dir.lengthSq() < 1e-12) return dir.set(0, 0, 0);
  dir.normalize();
  const q = pts.map((v) => v.dot(dir));
  return dir.multiplyScalar(Math.min(0.3, q.reduce((a, b) => Math.max(a, b), -Infinity) - q.reduce((a, b) => Math.min(a, b), Infinity) + 0.01));
}

/** Parçanın çizilen ağlarının z ortası (model ekseninde: geometri menteşeye taşınmaz). */
function midZ(o: THREE.Object3D): number | null {
  const box = new THREE.Box3();
  o.traverse((c) => {
    const g = (c as THREE.Mesh).geometry as Geo | undefined;
    if (!g?.attributes?.position || !c.visible) return;
    if (!g.boundingBox) g.computeBoundingBox();
    box.union(g.boundingBox!);
  });
  return box.isEmpty() ? null : (box.min.z + box.max.z) / 2;
}
