// Kış panayırı (2026-12-12, erken erişim, kış haritası): hava üssünde karargâhla ana yol arasındaki boş alanda (üs ekseninde
// merkez FAIR_X, FAIR_Z; yarıçap ~33 m) küçük bir yılbaşı panayırı. Çiğnenmiş kar alanı ve patikalar, ortada süslü büyük
// ağaç, dönen uçaklı atlıkarınca, küçük dönme dolap, çizgili tenteli tezgâhlar, buz pisti ve kayanlar, kardan adamlar (biri
// pilot başlıklı), şeker çubuğu direkler, ağacın tepesinden direklere inen ışık dizileri, flamalar ve ziyaretçiler.
// - Durağan parçalar tek ağ; dönenler ayrı (atlıkarınca, dolabın çemberi, kabinler, iki paten halkası): toplam 6 çizim
//   çağrısı, gece +2. Hareket simülasyon saatiyle (duraklatınca durur). Kamera uzaklaşınca (FAIR_FAR) bütünüyle gizli.
// - Renkli parçalar karsız yüzeyde (winterDecor.ts bare): üstlerindeki kar elle konan beyaz örtülerdir.
// - Yalnız görüntü: simülasyon bilmez; yer üssün kendi alanında, yapı ve uçak yok. ~17 bin üçgen (Düşük'te ~16 bin).
// - İnsanlar (2026-12-18): Orta ve Yüksek kalitede yer personeliyle aynı Blender modeli (groundCrew.ts; dört sivil kıyafet,
//   paltolar renkli): tezgâhtarlar, balon satıcısı, ziyaretçiler ve çocuklar, yürüyenler, buz pistinde kayanlar. Model inene dek
//   ve Düşük'te eski küçük figürler (ayrı ağ: kalabalık gelince gizlenir).
// - Süsler (2026-12-18): Orta ve Yüksek kalitede Blender modelleri (fairModels.ts, tools/blender/panayir.py): ağaç, hediyeler,
//   banklar, tezgâhlar ve tenteler, şeker çubuğu direkler, tak, kardan adamlar, ateş varilleri, atlıkarınca, dönme dolap, gişe.
//   Kodla kurulanlar (ayrı ağ ve lambaları) model inene dek ve Düşük'te çizilir. Zemin, buz pisti, ışık dizileri ve balonlar
//   her kalitede koddan. Durağan modeller yakın ve uzak görünüş için birer ağda (uzakta küçük parçalar yok: NEAR_PPM); atlıkarınca
//   üstü, dolabın çemberi ve kabinler kendi dönen yerlerinde; saçaklarındaki ampullerin ışıkları onlarla döner.

import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { ArchBatch, SURF, archView } from './arch';
import { BOX, CYL, DISC } from './props';
import { LAMP, LampSet } from './lamps';
import { noise2, snowBank, snowHeap, snowPatch, snowPath } from './snowPile';
import { BULB, GLOW, OCT, Paint, bare, cane, festoon, rod, star, wreath, xmasTree, type V3 } from './winterDecor';
import { mulberry32 } from '../core/math';
import { CrewGroup, crewReady, requestCrew, type CrewAnim, type Outfit } from './groundCrew';
import { bakedFair, requestFair } from './fairModels';

/** Panayırın merkezi (üssün ekseninde). */
export const FAIR_X = -278;
export const FAIR_Z = 556;
/** Kameradan bu kadar ötede çizilmez, ilk kez bu uzaklığa girince kurulur (m; structures.ts syncFair). */
export const FAIR_FAR = 5200;

const ICO = new THREE.IcosahedronGeometry(1, 0);
const BALL = new THREE.SphereGeometry(1, 8, 6);
const TUBE6 = new THREE.CylinderGeometry(1, 1, 1, 6, 1, true).translate(0, 0.5, 0);
const COAT = new THREE.CylinderGeometry(0.62, 1, 1, 6, 1, true).translate(0, 0.5, 0);
const HAT = new THREE.ConeGeometry(1, 1, 6, 1, true).translate(0, 0.5, 0);
const RED = 0xb9282a;
const CREAM = 0xf2ebdc;
const GOLD = 0xd9a53a;
const WOOD = 0x7d5c3c;

type Rng = () => number;

/** Panayırdaki insan (kalabalık modeli için): yer, yön, boy, palto rengi; tür: 0 tezgâhtar, 1 ziyaretçi, 2 çocuk, 3 satıcı. */
interface Folk { x: number; z: number; yaw: number; s: number; coat: number; kind: 0 | 1 | 2 | 3 }
const CIVIL: Outfit[] = ['sivil_a', 'kadin_b', 'sivil_b', 'kadin_a'];

/** Blender modelinin panayırdaki yeri: parça adı (panayir.py), yer (tabanı), yön, ölçek. */
interface Item { kind: string; x: number; y: number; z: number; ry: number; s: number }
/** Tezgâh renginden tentenin parçası (panayir.py sırası: kırmızı, yeşil, mavi, altın, mor). */
const AWNING = new Map([[0xb9282a, 0], [0x2f6f42, 1], [0x2c5f9e, 2], [0xd9a53a, 3], [0x8c3a72, 4]]);
/** Hediye rengi (BULB sırası: kırmızı, yeşil, sarı, mavi) → paket (0 kırmızı küp, 1 yeşil uzun, 2 mavi yassı, 3 altın kutu). */
const GIFT = [0, 1, 3, 2];
/**
 * Panayırın ortasında 1 m ekranda bu kadar pikselden büyükse yakın modeller (küçük parçalar, mallar, banklar), değilse uzak
 * görünüş (dönüşte %15 pay: sınırda gidip gelmesin). Telefonda ~150 m, masaüstünde ~300 m.
 */
const NEAR_PPM = 3;

/** Dokulu süsler (fairModels.ts): durağan yakın ve uzak ağ, atlıkarınca üstü, dolabın çemberi. */
interface Baked {
  near: THREE.Mesh;
  far: THREE.Mesh | null;
  top: THREE.Mesh | null;
  ring: THREE.Mesh | null;
  cabins: THREE.InstancedMesh | null;
  /** Kodla kurulan kabinler (gizli; ölçümde karşılaştırmak için) ve modellerin ampul ışıkları (ağaç, atlıkarınca, dolap). */
  codeCabins: THREE.InstancedMesh | null;
  lights: THREE.Group[];
  geos: Map<string, THREE.BufferGeometry>;
  isNear: boolean;
}

/** İnsan figürü (~60 üçgen): pantolon, palto, kollar, baş, bere. Ayağı yerde, yüzü ry yönünde. */
function person(p: Paint, x: number, y: number, z: number, ry: number, coat: number, hat: number, s = 1, arms = 0): void {
  p.at(x, y, z, ry);
  p.add(BOX, 0.3 * s, 0.75 * s, 0.22 * s, 0, 0, 0, 0x2e3036);
  p.add(COAT, 0.33 * s, 0.82 * s, 0.26 * s, 0, 0.62 * s, 0, coat);
  // Kollar: yanda ya da öne uzanmış (patende iki yana açık)
  if (arms) p.add(BOX, 1.25 * s, 0.11 * s, 0.12 * s, 0, 1.2 * s, 0, coat);
  else p.add(BOX, 0.62 * s, 0.5 * s, 0.14 * s, 0, 0.84 * s, 0.07 * s, coat);
  p.add(ICO, 0.145 * s, 0.17 * s, 0.15 * s, 0, 1.58 * s, 0.02 * s, 0xe0b294);
  p.add(HAT, 0.18 * s, 0.26 * s, 0.18 * s, 0, 1.62 * s, 0, hat);
  p.add(OCT, 0.06 * s, 0.06 * s, 0.06 * s, 0, 1.88 * s, 0, 0xf4efe6);
  p.at(0, 0, 0);
}

/** Küçük uçak (atlıkarınca): burnu +z'ye, askı noktası gövdenin üstü (y). */
function toyPlane(p: Paint, y: number, body: number, wing: number): void {
  const seg = (z0: number, r0: number, z1: number, r1: number, c: number): void => {
    for (let k = 0; k < 6; k++) {
      const a = (k / 6) * Math.PI * 2;
      const b = ((k + 1) / 6) * Math.PI * 2;
      const q = (t: number, z: number, r: number): V3 => [Math.sin(t) * r, y + Math.cos(t) * r, z];
      p.quad(q(a, z0, r0), q(a, z1, r1), q(b, z1, r1), q(b, z0, r0), c);
    }
  };
  seg(-1.35, 0.06, -0.2, 0.36, body);
  seg(-0.2, 0.36, 0.75, 0.4, body);
  seg(0.75, 0.4, 1.0, 0.26, GOLD);
  seg(1.0, 0.1, 1.22, 0.01, 0x33363a);
  p.add(BOX, 2.7, 0.08, 0.62, 0, y - 0.16, 0.18, wing);
  p.add(BOX, 1.0, 0.06, 0.34, 0, y + 0.04, -1.2, wing);
  p.add(BOX, 0.06, 0.5, 0.4, 0, y + 0.04, -1.2, wing);
  p.add(BOX, 1.0, 0.07, 0.04, 0, y - 0.03, 1.1, 0x5a4632, 0.6);
  // Çocuk
  p.add(ICO, 0.15, 0.17, 0.15, 0, y + 0.52, -0.05, 0xe0b294);
  p.add(HAT, 0.17, 0.22, 0.17, 0, y + 0.58, -0.05, RED);
}

/** Çizgili tezgâh tentesi ve üstündeki kar; önde y0, arkada y1 yükseklik. */
function awning(p: Paint, snow: Paint, w: number, zb: number, zf: number, y1: number, y0: number, col: number, r: Rng): void {
  const n = 8;
  const lip = 0.34;
  for (let i = 0; i < n; i++) {
    const a = -w / 2 + (w * i) / n;
    const b = a + w / n;
    const c = i % 2 ? CREAM : col;
    p.quad([a, y1, zb], [a, y0, zf], [b, y0, zf], [b, y1, zb], c, true);
    p.tri([a, y0, zf], [(a + b) / 2, y0 - lip * 1.35, zf], [b, y0, zf], c, true);
    p.quad([a, y0 - 0.02, zf], [a, y0 - lip * 0.5, zf], [b, y0 - lip * 0.5, zf], [b, y0 - 0.02, zf], c, true);
  }
  // Kar: arka yarıda kalın, öne doğru düzensiz biter
  let prev: [number, number] | null = null;
  for (let i = 0; i <= 6; i++) {
    const x = -w / 2 + (w * i) / 6;
    const t = 0.35 + 0.45 * r();
    if (prev) {
      const q = (u: number, f: number, up: number): V3 => [u, y1 + (y0 - y1) * f + up, zb + (zf - zb) * f];
      snow.quad(q(prev[0], 0, 0.16), q(prev[0], prev[1], 0.07), q(x, t, 0.07), q(x, 0, 0.16), 0xffffff);
    }
    prev = [x, t];
  }
}

export class WinterFair {
  readonly group = new THREE.Group();
  private readonly carousel = new THREE.Group();
  private readonly wheel = new THREE.Group();
  private readonly rinkA = new THREE.Group();
  private readonly rinkB = new THREE.Group();
  private cabins: THREE.InstancedMesh | null = null;
  private turn = 0;
  /** Eski küçük figürler (tezgâhtar, satıcı, ziyaretçiler): kalabalık modeli gelince gizlenir. */
  private readonly codeFolk = new THREE.Group();
  private readonly folk: Folk[] = [];
  private readonly low: boolean;
  private crowd: CrewGroup | null = null;
  private readonly at = new THREE.Vector3();
  /** Kodla kurulan süsler ve lambaları; atlıkarınca üstünün ve dolap çemberinin kodla kurulanı (Blender modelleri gelince gizlenir). */
  private readonly codeDecor = new THREE.Group();
  private readonly carouselCode = new THREE.Group();
  private readonly wheelCode = new THREE.Group();
  /** Modellerin yerleri ve gelince kurulan dokulu süsler. */
  private readonly items: Item[] = [];
  private baked: Baked | null = null;
  /** Modeller bir kez kurulur (birleştirme olmazsa kodla kurulanlar kalır, her karede yeniden denenmez). */
  private bakeTried = false;
  private readonly mat: THREE.Material;

  /** mat: üssün yapı malzemesi (hasar ve inşaat kırpması ortak). low: Düşük kalite (ziyaretçilerin yarısı yok, kodla süsler). */
  constructor(mat: THREE.Material, seed: number, low: boolean) {
    const g = this.group;
    this.low = low;
    this.mat = mat;
    if (!low) {
      requestCrew();
      requestFair();
    }
    g.position.set(FAIR_X, 0, FAIR_Z);
    const r = mulberry32(seed * 271 + 5);
    const lamps = new LampSet(); // her sürümde: tezgâh, fener, varil, tak ve ışık dizilerinin lambaları, ışık havuzları
    const dl = new LampSet(); // kodla kurulan süslerin lambaları (ağaç, atlıkarınca ve dolabın saçağı)
    const b = new ArchBatch(); // her sürümde: zemin, buz pisti, ışık dizileri, balonlar
    const db = new ArchBatch(); // kodla kurulan süsler
    const p = new Paint(); // boyalı (karsız) parçalar
    const dp = new Paint(); // boyalı süsler
    const pp = new Paint(); // eski küçük figürler (ayrı ağ)
    const w = new Paint(); // ahşap (süs)
    const sn = new Paint(); // elle konan kar (süs)
    const put = (kind: string, x: number, y: number, z: number, ry = 0, s = 1): void => void this.items.push({ kind, x, y, z, ry, s });

    // Çiğnenmiş alan, patikalar (ana yola, hangar arkası yola, karargâha), kenarda küreme kümeleri
    const disc: [number, number][] = [];
    for (let i = 0; i < 30; i++) {
      const a = (i / 30) * Math.PI * 2;
      const q = 31 + 5.5 * noise2(Math.cos(a) * 2.2 + 9, Math.sin(a) * 2.2 + 9, seed % 91);
      disc.push([Math.cos(a) * q, Math.sin(a) * q]);
    }
    snowPatch(b.raw, disc, 0.14);
    snowPath(b.raw, [[-30, 0], [-55, 2], [-78, 0]], 5, 0.12, seed);
    snowPath(b.raw, [[0, 30], [2, 58], [0, 90]], 6, 0.12, seed + 3);
    snowPath(b.raw, [[4, -30], [8, -48], [4, -62]], 4, 0.12, seed + 5);
    for (const [x, z, q, h] of [[31, 24, 4.2, 1.5], [-33, -19, 3.8, 1.3], [35, -12, 3.4, 1.1], [-27, 27, 4.4, 1.6]]) snowHeap(b.raw, x, z, q, h, seed + x, 0.2);

    // Ortada büyük ağaç, çevresinde hediye paketleri ve banklar
    xmasTree(db, dl, 0, 0.14, 0, 14, r);
    put('agac', 0, 0.14, 0);
    lamps.pool(0, 0.2, 0, 30, 0xffb870, 0.22);
    for (let i = 0; i < 9; i++) {
      const a = (i / 9) * Math.PI * 2 + r() * 0.3;
      const s = 0.55 + r() * 0.6;
      const [x, z] = [Math.sin(a) * (2.5 + r() * 0.7), Math.cos(a) * (2.5 + r() * 0.7)];
      dp.add(BOX, s, s * 0.8, s, x, 0.14, z, BULB[i % 4], a);
      dp.add(BOX, s * 1.03, s * 0.82, s * 0.16, x, 0.14, z, CREAM, a);
      dp.add(BOX, s * 0.16, s * 0.82, s * 1.03, x, 0.14, z, CREAM, a);
      put(`hediye_${GIFT[i % 4]}`, x, 0.14, z, a, s);
    }
    for (let i = 0; i < 6; i++) {
      const a = ((i + 0.5) / 6) * Math.PI * 2;
      w.at(Math.sin(a) * 6.4, 0.14, Math.cos(a) * 6.4, a);
      w.add(BOX, 1.9, 0.09, 0.5, 0, 0.42, 0, WOOD);
      w.add(BOX, 1.9, 0.45, 0.07, 0, 0.55, -0.24, WOOD);
      for (const s of [-0.75, 0.75]) w.add(BOX, 0.1, 0.42, 0.45, s, 0, 0, 0x3a3d3a);
      sn.at(Math.sin(a) * 6.4, 0.14, Math.cos(a) * 6.4, a).add(BOX, 1.5, 0.07, 0.4, 0.1, 0.5, 0.03, 0xffffff);
      put('bank', Math.sin(a) * 6.4, 0.14, Math.cos(a) * 6.4, a);
    }
    w.at(0, 0, 0);
    sn.at(0, 0, 0);

    this.buildCarousel(mat, dp, dl, lamps, 18, 11.5);
    put('atli_taban', 18, 0.14, 11.5);
    this.buildWheel(mat, db, dp, w, sn, dl, lamps, -21.5, 6);
    put('dolap_ayak', -21.5, 0.14, 6);
    put('gise', -21.5 + 6.6, 0.14, 6 + 5.2);
    this.buildRink(mat, b, p, lamps, -11, 21.5, seed, r);

    // Tezgâhlar: kuzey yarıda, yüzleri ağaca dönük
    const cols = [RED, 0x2f6f42, 0x2c5f9e, GOLD, RED, 0x2f6f42, 0x8c3a72, 0x2c5f9e];
    const N = cols.length;
    for (let i = 0; i < N; i++) {
      const a = Math.PI + (-1.36 + (2.72 * i) / (N - 1));
      const x = Math.sin(a) * 24;
      const z = Math.cos(a) * 24;
      const ry = a + Math.PI;
      w.at(x, 0.14, z, ry);
      w.add(BOX, 3.5, 1.0, 0.75, 0, 0, 1.0, WOOD);
      w.add(BOX, 3.5, 2.5, 0.1, 0, 0, -1.1, 0x6b4d31);
      for (const s of [-1, 1]) {
        w.add(BOX, 0.1, 2.3, 1.2, s * 1.72, 0, -0.5, 0x6b4d31);
        w.add(BOX, 0.12, 2.35, 0.12, s * 1.72, 0, 1.5, CREAM);
      }
      dp.at(x, 0.14, z, ry);
      sn.at(x, 0.14, z, ry);
      awning(dp, sn, 4.0, -1.3, 2.1, 3.05, 2.4, cols[i], r);
      // Mallar: oyuncak, çörek, fener
      for (let k = 0; k < 5; k++) dp.add(k % 2 ? OCT : BOX, 0.2 + r() * 0.12, 0.24 + r() * 0.16, 0.2 + r() * 0.1, -1.35 + k * 0.66, k % 2 ? 1.25 : 1.0, 0.95 + r() * 0.2, BULB[(i + k) % 5], r());
      // Tezgâhın yanında çuval ya da fıçı
      w.add(CYL, 0.34, 0.8, 0.34, i % 2 ? 2.25 : -2.25, 0, 0.6, 0x5d4630);
      // Model: iki gövde dönüşümlü (fıçılı oyuncakçı, çuvallı yiyecekçi; fıçı ve çuval koddakiyle aynı yanda), tente tezgâhın renginde
      put(`tezgah_${i % 2}`, x, 0.14, z, ry);
      put(`tente_${AWNING.get(cols[i]) ?? 0}`, x, 0.14, z, ry);
      const c = Math.cos(ry);
      const s = Math.sin(ry);
      // Lamba modeldeki sarkık lambanın ampulünde
      lamps.lamp(x + s * 1.7, 2.47, z + c * 1.7, LAMP.warm, 0.17, 1.0);
      lamps.pool(x + s * 2.6, 0.2, z + c * 2.6, 4.6, LAMP.warm, 0.4);
      person(pp, x - s * 0.1 + c * 0.3, 0.14, z - c * 0.1 - s * 0.3, ry, CREAM, cols[(i + 3) % N]);
      this.folk.push({ x: x - s * 0.1 + c * 0.3, z: z - c * 0.1 - s * 0.3, yaw: ry, s: 1, coat: cols[(i + 3) % N], kind: 0 });
    }
    w.at(0, 0, 0);
    sn.at(0, 0, 0);

    // Şeker çubuğu direkler: aralarında flama, ağacın tepesinden ışık dizileri
    const tops: V3[] = [];
    const K = 10;
    for (let i = 0; i < K; i++) {
      const a = ((i + 0.5) / K) * Math.PI * 2;
      const x = Math.sin(a) * 29;
      const z = Math.cos(a) * 29;
      const e = cane(dp, x, z, 5.6, 0.16, 0.75, a + Math.PI);
      tops.push([x, 5.4, z]);
      dp.add(OCT, 0.22, 0.3, 0.22, e[0], e[1] - 0.2, e[2], 0xf6e2a8);
      // Lamba modeldeki fenerin camının ortasında
      lamps.lamp(e[0], e[1] - 0.29, e[2], LAMP.warm, 0.24, 1.1);
      lamps.pool(e[0], 0.2, e[2], 6, LAMP.warm, 0.24);
      put('seker', x, 0, z, a + Math.PI);
    }
    tops.forEach((q, i) => {
      festoon(p, lamps, [0, 12.6, 0], q, 2.2, 11, 0, 0.8, i % 2 ? 1.9 : 0);
      // Girişin üstü (i = K−1 ile 0 arası) takın kendisi
      if (i < K - 1) festoon(p, lamps, q, tops[i + 1], 1.0, 8, 9, 0.75);
    });

    // Giriş takı (+z, ana yol yönü): iki iri şeker çubuğu, çelenkli kırmızı tabela, yıldız
    const e0 = cane(dp, -4.4, 31.5, 6.6, 0.27, 1.9, Math.PI / 2, 8);
    const e1 = cane(dp, 4.4, 31.5, 6.6, 0.27, 1.9, -Math.PI / 2, 8);
    dp.add(BOX, 5.0, 1.0, 0.16, 0, 4.5, 31.5, 0xa32024);
    dp.add(BOX, 4.6, 0.12, 0.2, 0, 4.64, 31.5, GOLD);
    dp.add(BOX, 4.6, 0.12, 0.2, 0, 5.26, 31.5, GOLD);
    for (let i = -2; i <= 2; i++) dp.add(OCT, 0.22, 0.26, 0.14, i * 0.95, 5.0, 31.5, CREAM);
    rod(db, e0[0], e0[1], 31.5, e1[0], e1[1], 31.5, 0.12, 0x5a4632, SURF.metal);
    star(dp, 0, 6.5, 31.5, 1.15, 0);
    lamps.lamp(0, 6.6, 31.5, 0xffe6a0, 0.45, 1.3);
    // Tabelanın altındaki ampuller (modelde göknar dizisinden sarkar)
    for (let i = -3; i <= 3; i++) lamps.lamp(i * 0.8, 4.47, 31.7, 0xffe8c0, 0.11, 0.7, 1.6, (i & 1) * 0.5, true);
    for (const s of [-1, 1]) wreath(db, s * 4.4, 3.2, 31.8, 0, 1.7);
    put('tak', 0, 0, 31.5);

    // Kardan adamlar: biri pilot başlıklı ve gözlüklü
    this.snowman(dp, sn, 9.5, 24.5, -0.6, 1.25, true);
    this.snowman(dp, sn, 12.4, 25.4, -0.8, 0.85, false);
    this.snowman(dp, sn, -6.4, 32.8, 0.3, 1.0, false);
    this.snowman(dp, sn, 7.0, -13.5, 2.6, 1.0, false);
    // Ateş varilleri
    for (const [x, z] of [[8.5, -8], [-7.5, 9.5]]) {
      dp.add(TUBE6, 0.42, 0.95, 0.42, x, 0.14, z, 0x4a3a30);
      dp.add(OCT, 0.34, 0.55, 0.34, x, 1.2, z, 0xf08a28);
      dp.add(OCT, 0.2, 0.45, 0.2, x + 0.1, 1.45, z, 0xffd060);
      lamps.lamp(x, 1.4, z, 0xff9a40, 0.4, 1.2);
      lamps.pool(x, 0.2, z, 6.5, 0xff9040, 0.5);
      put('varil', x, 0.14, z, x * 0.37);
    }
    // Balon satıcısı
    person(pp, 5.2, 0.14, 19.5, 0.4, 0x3a4a6a, RED);
    this.folk.push({ x: 5.2, z: 19.5, yaw: 0.4, s: 1, coat: 0x3a4a6a, kind: 3 });
    for (let i = 0; i < 6; i++) {
      const [x, y, z] = [5.5 + (r() - 0.5) * 1.1, 3.2 + r() * 0.9, 19.7 + (r() - 0.5) * 1.1];
      p.add(ICO, 0.34, 0.42, 0.34, x, y, z, BULB[i % 4]);
      p.rope([5.4, 1.2, 19.7], [x, y - 0.4, z], 0.02, 0xd8d4c8);
    }

    // Ziyaretçiler: havacılar (kahverengi mont, haki) ve aileler; tezgâh önlerinde, ağacın çevresinde, girişte
    const coats = [0x5a3d28, 0x4a4e38, 0x8a2c2c, 0x2c4a6e, 0x3c6a4a, 0xa8742c, 0x6a3a5e, 0x5a3d28, 0x44505c];
    const spots: [number, number, number][] = [];
    for (let i = 0; i < N; i++) {
      const a = Math.PI + (-1.36 + (2.72 * i) / (N - 1));
      const q = 20.6 + r() * 0.6;
      const t = a + (r() - 0.5) * 0.05;
      spots.push([Math.sin(t) * q, Math.cos(t) * q, a]);
    }
    for (const [x, z, a] of [[3.6, 8.6, 3.5], [4.6, 8.9, 3.6], [-3.5, 8.4, 2.7], [-8.6, 2.2, 1.6], [8.4, -3.4, 5.0], [1.6, 26.5, 3.1], [0.6, 27.2, 3.1], [-1.8, 35.5, 3.0], [-2.7, 35.2, 3.1], [1.2, 47, 3.2], [10.5, 10.8, 1.7], [10.9, 8.0, 1.5], [-13.6, 9.6, 4.2], [-12.9, 8.4, 4.4], [7.6, 22.6, 0.5], [8.3, 22.2, 0.7]] as const) spots.push([x, z, a]);
    spots.forEach(([x, z, a], i) => {
      const yaw = a + (r() - 0.5) * 0.5;
      const sc = 0.94 + r() * 0.12;
      this.folk.push({ x, z, yaw, s: sc, coat: coats[i % coats.length], kind: 1 });
      // Her üç ziyaretçiden birinin yanında çocuk
      if (i % 3 === 1) this.folk.push({ x: x + Math.cos(a) * 0.62, z: z - Math.sin(a) * 0.62, yaw: a, s: 0.62, coat: BULB[(i + 1) % 4], kind: 2 });
      if (low && i % 2) return;
      person(pp, x, 0.14, z, yaw, coats[i % coats.length], i % 3 ? BULB[i % 5] : 0x3a2c22, sc);
      if (i % 3 === 1) person(pp, x + Math.cos(a) * 0.62, 0.14, z - Math.sin(a) * 0.62, a, BULB[(i + 1) % 4], CREAM, 0.62);
    });

    p.flush(b, bare(SURF.plain));
    b.build(g, mat);
    lamps.build(g);
    dp.flush(db, bare(SURF.plain));
    w.flush(db, bare(SURF.wood));
    sn.flush(db, SURF.snow);
    db.build(this.codeDecor, mat);
    dl.build(this.codeDecor);
    g.add(this.codeDecor);
    const fb = new ArchBatch();
    pp.flush(fb, bare(SURF.plain));
    fb.build(this.codeFolk, mat);
    g.add(this.codeFolk);
  }

  /**
   * Kalabalık (model inince bir kez): tezgâhtarlar konuşur ya da bekler, ziyaretçilerin üçte biri sohbet eder, çocuklar
   * yanlarında; üç yürüyen (girişten ağaca, tezgâhların önünde, atlıkarıncadan buz pistine) ve pistte kayanlar (eski iki halkanın
   * yerinde ve hızında). Kıyafetler dört sivil arasında döner, paltolar eski figürlerin renginde.
   */
  private buildCrowd(): void {
    const c = (this.crowd = new CrewGroup());
    this.folk.forEach((f, i) => {
      const outfit = f.kind === 2 ? (i % 2 ? 'kadin_b' : 'sivil_a') : f.kind === 3 ? 'sivil_b' : CIVIL[i % CIVIL.length];
      const anim: CrewAnim = f.kind === 0 ? (i % 2 ? 'sohbet' : 'bekle') : f.kind === 1 && i % 3 === 0 ? 'sohbet' : 'bekle';
      c.add(f.x, 0.14, f.z, f.yaw, anim, outfit, [], (i * 0.37) % 1, { tint: f.coat, scale: f.s });
    });
    const V = (x: number, z: number): THREE.Vector3 => new THREE.Vector3(x, 0.14, z);
    c.walker(V(0.6, 50), V(0.4, 33), 'sivil_b', 0.2, false, { tint: 0x5a3d28 });
    c.walker(V(-14, -11), V(14, -11), 'kadin_a', 0.6, false, { tint: 0x2c4a6e });
    c.walker(V(13, 18), V(-2, 25), 'kadin_b', 0.4, false, { tint: 0x8a2c2c });
    // Buz pisti (merkez −11, 21,5): iç halka 0,5, dış halka 0,34 rad/sn; her ikinci kayan çocuk
    const rinks = [[0.5, [[2.6, 0.2], [3.3, 2.5]]], [0.34, [[4.9, 0.9], [5.2, 2.4], [4.6, 3.7], [5.3, 5.3]]]] as const;
    rinks.forEach(([w, list], k) => list.forEach(([d, a], i) => {
      c.circler(-11, 0.25, 21.5, d, a, w, CIVIL[(i + k * 2) % CIVIL.length], 'paten', (i * 0.29 + k * 0.5) % 1,
        { tint: BULB[(i * 2 + (k ? 0 : 1)) % 4], scale: i % 2 ? 0.7 : 1 });
    }));
    this.group.add(c.group);
    this.codeFolk.visible = false;
    this.rinkA.visible = false;
    this.rinkB.visible = false;
  }

  /** Görünüm kalkarken: kalabalığın iskeletli kopyaları ve uzak figürlerin ağı. */
  dispose(): void {
    this.crowd?.dispose();
    this.crowd = null;
  }

  /**
   * Atlıkarınca: çizgili külah, aynalı orta kule, çubuklara asılı sekiz uçak; merkezi (x, z). p: kaide (süs), dl: saçak
   * ampulleri (süs lambaları), lamps: ışık havuzu.
   */
  private buildCarousel(mat: THREE.Material, p: Paint, dl: LampSet, lamps: LampSet, x: number, z: number): void {
    p.add(DISC, 6.0, 0.42, 6.0, x, 0.14, z, RED);
    p.add(DISC, 6.5, 0.2, 6.5, x, 0.14, z, WOOD);
    const c = this.carousel;
    c.position.set(x, 0.56, z);
    c.add(this.carouselCode);
    const b = new ArchBatch();
    const q = new Paint();
    const s = new Paint();
    q.add(DISC, 5.8, 0.1, 5.8, 0, 0, 0, 0xc9a878);
    const n = 16;
    const R = 6.2;
    const at = (i: number, r: number, y: number): V3 => [Math.cos((i / n) * Math.PI * 2) * r, y, -Math.sin((i / n) * Math.PI * 2) * r];
    for (let i = 0; i < n; i++) {
      const col = i % 2 ? CREAM : RED;
      // Külah, saçak bandı ve dişli etek; orta kule panoları
      q.quad(at(i, 1.4, 6.3), at(i, R, 4.5), at(i + 1, R, 4.5), at(i + 1, 1.4, 6.3), col);
      q.quad(at(i, 0.12, 7.3), at(i, 1.4, 6.3), at(i + 1, 1.4, 6.3), at(i + 1, 0.12, 7.3), i % 2 ? GOLD : RED);
      q.quad(at(i, R, 4.5), at(i, R, 3.95), at(i + 1, R, 3.95), at(i + 1, R, 4.5), i % 2 ? RED : GOLD, true);
      q.tri(at(i, R, 3.95), at(i + 0.5, R, 3.55), at(i + 1, R, 3.95), i % 2 ? RED : GOLD, true);
      q.quad(at(i, 1.25, 4.3), at(i, 1.25, 0.1), at(i + 1, 1.25, 0.1), at(i + 1, 1.25, 4.3), i % 4 === 0 ? GOLD : i % 2 ? CREAM : 0x2c5f9e);
      // Külahta kar: tepeye yakın, kenarı düzensiz
      const k0 = 2.4 + 1.7 * noise2(i * 0.9, 2, 5);
      const k1 = 2.4 + 1.7 * noise2(((i + 1) % n) * 0.9, 2, 5);
      const yy = (r: number): number => 6.3 - ((r - 1.4) * 1.8) / (R - 1.4) + 0.1;
      s.quad(at(i, 1.35, 6.42), at(i, k0, yy(k0)), at(i + 1, k1, yy(k1)), at(i + 1, 1.35, 6.42), 0xffffff);
    }
    q.add(OCT, 0.4, 0.5, 0.4, 0, 7.6, 0, GOLD);
    const body = [RED, 0x2c5f9e, GOLD, 0x2f6f42, CREAM, 0x8c3a72, 0xc9702c, 0x44505c];
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      const [px, pz] = [Math.cos(a) * 4.3, -Math.sin(a) * 4.3];
      q.at(0, 0, 0).add(TUBE6, 0.055, 4.2, 0.055, px, 0.1, pz, GOLD);
      // Burnu dönüş yönünde (artı Y dönüşü: +x'ten −z'ye), yarısı alçakta
      q.at(px, 0, pz, a + Math.PI);
      toyPlane(q, i % 2 ? 1.75 : 1.15, body[i], i % 2 ? CREAM : RED);
    }
    q.at(0, 0, 0);
    q.flush(b, bare(SURF.plain));
    s.flush(b, SURF.snow);
    b.build(this.carouselCode, mat);
    this.group.add(c);
    for (let i = 0; i < 20; i++) {
      const a = (i / 20) * Math.PI * 2;
      dl.lamp(x + Math.cos(a) * 6.35, 4.5, z + Math.sin(a) * 6.35, i % 2 ? 0xffe8c0 : 0xffc848, 0.13, 0.85, 1.2, (i % 3) / 3, true);
    }
    lamps.pool(x, 0.62, z, 9, 0xffc070, 0.45);
  }

  /**
   * Küçük dönme dolap: çember düzlemi x-y, göbek 8,4 m'de, sekiz kabin; yanında bilet kulübesi. b, p, w, sn: ayak ve gişe
   * (süs), dl: çemberin ampulleri (süs lambaları), lamps: göbek yıldızının lambası ve ışık havuzu.
   */
  private buildWheel(mat: THREE.Material, b: ArchBatch, p: Paint, w: Paint, sn: Paint, dl: LampSet, lamps: LampSet, x: number, z: number): void {
    const H = 8.4;
    const R = 6.8;
    w.add(BOX, 9.4, 0.35, 5.4, x, 0.14, z, WOOD);
    for (const s of [-1, 1]) {
      for (const d of [-1, 1]) rod(b, x, H, z + s * 1.35, x + d * 3.7, 0.4, z + s * 2.1, 0.26, d > 0 ? 0xb9282a : 0xe8e0d0, SURF.metal);
      rod(b, x - 2.0, 4.1, z + s * 1.72, x + 2.0, 4.1, z + s * 1.72, 0.16, 0xb9282a, SURF.metal);
    }
    rod(b, x, H, z - 1.6, x, H, z + 1.6, 0.34, 0x44484c, SURF.metal);
    // Bilet kulübesi
    const [kx, kz] = [x + 6.6, z + 5.2];
    w.add(BOX, 1.8, 2.2, 1.6, kx, 0.14, kz, RED);
    w.add(BOX, 1.1, 0.7, 0.1, kx, 1.3, kz + 0.8, 0x2a2c30);
    p.at(kx, 0.14, kz);
    sn.at(kx, 0.14, kz);
    for (const [i, u, v] of [[0, -1, -1], [1, 1, -1], [2, 1, 1], [3, -1, 1]]) {
      const [u2, v2] = [[1, -1], [1, 1], [-1, 1], [-1, -1]][i];
      p.tri([0, 3.2, 0], [u2 * 1.2, 2.2, v2 * 1.1], [u * 1.2, 2.2, v * 1.1], i % 2 ? CREAM : 0x2f6f42);
      sn.tri([0, 3.3, 0], [u2 * 0.75, 2.68, v2 * 0.7], [u * 0.7, 2.72, v * 0.64], 0xffffff);
    }
    p.at(0, 0, 0);
    sn.at(0, 0, 0);
    // Dönen çember: iki halka, parmaklıklar, kabin milleri, renkli ampuller
    const g = this.wheel;
    g.position.set(x, H, z);
    g.add(this.wheelCode);
    const rb = new ArchBatch();
    const q = new Paint();
    const n = 24;
    const at = (a: number, r: number, zz: number): V3 => [Math.cos(a) * r, Math.sin(a) * r, zz];
    for (const s of [-1, 1]) {
      const zz = s * 0.95;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2;
        const e = ((i + 1) / n) * Math.PI * 2;
        for (const rr of [R, R * 0.62]) {
          const t = rr === R ? 0.11 : 0.07;
          q.quad(at(a, rr - t, zz), at(e, rr - t, zz), at(e, rr + t, zz), at(a, rr + t, zz), rr === R ? (i % 2 ? CREAM : RED) : 0xe8e0d0, true);
        }
        q.quad(at(a, R + 0.11, zz - 0.09), at(a, R + 0.11, zz + 0.09), at(e, R + 0.11, zz + 0.09), at(e, R + 0.11, zz - 0.09), i % 2 ? CREAM : RED, true);
      }
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        const o = 0.07;
        const [c, d] = [Math.cos(a + Math.PI / 2) * o, Math.sin(a + Math.PI / 2) * o];
        q.quad([c, d, zz], [-c, -d, zz], [Math.cos(a) * R - c, Math.sin(a) * R - d, zz], [Math.cos(a) * R + c, Math.sin(a) * R + d, zz], 0xe8e0d0, true);
      }
    }
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      q.add(BOX, 0.12, 0.12, 1.9, Math.cos(a) * R, Math.sin(a) * R - 0.06, 0, 0x44484c);
    }
    for (let i = 0; i < n; i++) q.add(OCT, 0.15, 0.15, 0.15, ...at(((i + 0.5) / n) * Math.PI * 2, R, 1.12), BULB[i % 5]);
    star(q, 0, 0, 1.15, 1.4, 0);
    q.flush(rb, bare(SURF.plain));
    rb.build(this.wheelCode, mat);
    this.group.add(g);
    // Kabinler: hep dik durur (örnek matrisleri her karede)
    const cb = new ArchBatch();
    const cq = new Paint();
    const m = 8;
    const ring = (i: number, r: number, y: number): V3 => [Math.cos((i / m) * Math.PI * 2) * r, y, -Math.sin((i / m) * Math.PI * 2) * r];
    for (let i = 0; i < m; i++) {
      cq.quad(ring(i, 0.82, -0.95), ring(i, 0.6, -1.75), ring(i + 1, 0.6, -1.75), ring(i + 1, 0.82, -0.95), i % 2 ? CREAM : RED, true);
      cq.tri([0, 0.28, 0], ring(i, 0.95, -0.12), ring(i + 1, 0.95, -0.12), i % 2 ? CREAM : 0x2f6f42, true);
    }
    cq.add(DISC, 0.62, 0.06, 0.62, 0, -1.75, 0, WOOD);
    for (const s of [-0.7, 0.7]) cq.rope([s, -0.95, 0], [s, -0.1, 0], 0.07, 0x44484c);
    for (const [u, c, h] of [[-0.28, 0x2c4a6e, RED], [0.28, 0x8a2c2c, CREAM]]) {
      cq.add(COAT, 0.24, 0.6, 0.22, u, -1.35, 0, c);
      cq.add(ICO, 0.14, 0.16, 0.14, u, -0.64, 0, 0xe0b294);
      cq.add(HAT, 0.17, 0.22, 0.17, u, -0.58, 0, h);
    }
    cq.flush(cb, bare(SURF.plain));
    const tmp = new THREE.Group();
    const mesh = cb.build(tmp, mat);
    if (mesh) {
      this.cabins = new THREE.InstancedMesh(mesh.geometry, mat, 8);
      this.cabins.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      this.group.add(this.cabins);
      this.place();
      this.cabinSphere(this.cabins);
    }
    for (let i = 0; i < 24; i++) {
      const a = (i / 24) * Math.PI * 2;
      dl.lamp(x + Math.cos(a) * R, H + Math.sin(a) * R, z + 1.15, [0xff4a38, 0xffc848, 0x4cff7a, 0x5a8cff][i % 4], 0.14, 0.9, 1.6, (i % 4) / 4, true);
    }
    lamps.lamp(x, H, z + 1.3, 0xffe6a0, 0.4, 1.2);
    lamps.pool(x, 0.5, z + 2, 9, 0xffc070, 0.35);
  }

  /** Buz pisti: açık mavi buz, alçak kar seti, iki halkada kayanlar (saat yönünün tersine). */
  private buildRink(mat: THREE.Material, b: ArchBatch, p: Paint, lamps: LampSet, x: number, z: number, seed: number, r: Rng): void {
    const R = 6.6;
    const n = 22;
    const at = (i: number, q: number, y: number): V3 => [x + Math.cos((i / n) * Math.PI * 2) * q * 1.12, y, z - Math.sin((i / n) * Math.PI * 2) * q];
    for (let i = 0; i < n; i++) {
      p.tri([x, 0.24, z], at(i, R * 0.6, 0.24), at(i + 1, R * 0.6, 0.24), 0xbcd9e6);
      p.quad(at(i, R * 0.6, 0.24), at(i, R, 0.24), at(i + 1, R, 0.24), at(i + 1, R * 0.6, 0.24), 0xa9ccdd);
    }
    const ring: [number, number][] = [];
    // Giriş aralığı ağaca bakan yanda (kuzeydoğu)
    for (let i = 0; i <= 14; i++) {
      const a = 1.35 + (i / 14) * (Math.PI * 2 - 0.75);
      ring.push([x + Math.cos(a) * (R + 0.7) * 1.12, z - Math.sin(a) * (R + 0.7)]);
    }
    snowBank(b.raw, ring, 0.75, 1.9, seed + 41, 2.6, 0.08);
    for (const [g, q, list] of [[this.rinkA, 0.48, [[2.6, 0.2], [3.3, 2.5]]], [this.rinkB, 0.82, [[4.9, 0.9], [5.2, 2.4], [4.6, 3.7], [5.3, 5.3]]]] as const) {
      void q;
      g.position.set(x, 0.25, z);
      const gb = new ArchBatch();
      const gp = new Paint();
      list.forEach(([d, a], i) => person(gp, Math.cos(a) * d, 0, -Math.sin(a) * d, a + Math.PI, BULB[(i * 2 + (g === this.rinkA ? 1 : 0)) % 4], CREAM, i % 2 ? 0.7 : 1, 1));
      gp.flush(gb, bare(SURF.plain));
      gb.build(g, mat);
      this.group.add(g);
    }
    void r;
    lamps.pool(x, 0.3, z, 9, 0xbfe0ff, 0.3);
  }

  /** Kardan adam: üç yuvar, havuç, düğmeler, dal kollar, atkı; pilot: deri başlık ve gözlük, öbürü silindir şapka. */
  private snowman(p: Paint, sn: Paint, x: number, z: number, ry: number, s: number, pilot: boolean): void {
    sn.at(x, 0.1, z, ry);
    sn.add(BALL, 0.75 * s, 0.68 * s, 0.75 * s, 0, 0.55 * s, 0, 0xffffff);
    sn.add(BALL, 0.54 * s, 0.5 * s, 0.54 * s, 0, 1.4 * s, 0, 0xffffff);
    sn.add(BALL, 0.36 * s, 0.35 * s, 0.36 * s, 0, 2.06 * s, 0, 0xffffff);
    sn.at(0, 0, 0);
    p.at(x, 0.1, z, ry);
    p.tri([0.06 * s, 2.0 * s, 0.33 * s], [0, 2.04 * s, 0.72 * s], [-0.06 * s, 2.0 * s, 0.33 * s], 0xe07a28, true);
    p.tri([0, 2.12 * s, 0.33 * s], [0, 2.04 * s, 0.72 * s], [0, 1.96 * s, 0.33 * s], 0xe07a28, true);
    for (const e of [-1, 1]) p.add(OCT, 0.045 * s, 0.05 * s, 0.03 * s, e * 0.13 * s, 2.16 * s, 0.33 * s, 0x1c1d1f);
    for (let i = 0; i < 3; i++) p.add(OCT, 0.05 * s, 0.05 * s, 0.04 * s, 0, (1.2 + i * 0.2) * s, (0.53 - Math.abs(i - 1) * 0.03) * s, 0x1c1d1f);
    for (const e of [-1, 1]) p.rope([e * 0.5 * s, 1.5 * s, 0], [e * 1.15 * s, 1.9 * s, 0.1 * s], 0.05 * s, 0x4a3624);
    p.add(TUBE6, 0.4 * s, 0.16 * s, 0.4 * s, 0, 1.72 * s, 0, RED);
    p.add(BOX, 0.16 * s, 0.5 * s, 0.07 * s, 0.2 * s, 1.28 * s, 0.46 * s, RED);
    if (pilot) {
      p.add(HAT, 0.44 * s, 0.42 * s, 0.44 * s, 0, 2.14 * s, -0.04 * s, 0x5a3d28);
      for (const e of [-1, 1]) {
        p.add(BOX, 0.1 * s, 0.34 * s, 0.22 * s, e * 0.36 * s, 1.9 * s, -0.02 * s, 0x5a3d28);
        p.add(OCT, 0.12 * s, 0.1 * s, 0.05 * s, e * 0.13 * s, 2.32 * s, 0.31 * s, 0x9ec4d6);
      }
    } else {
      p.add(CYL, 0.46 * s, 0.05 * s, 0.46 * s, 0, 2.3 * s, 0, 0x22242a);
      p.add(CYL, 0.29 * s, 0.42 * s, 0.29 * s, 0, 2.34 * s, 0, 0x22242a);
      p.add(CYL, 0.3 * s, 0.1 * s, 0.3 * s, 0, 2.36 * s, 0, RED);
    }
    p.at(0, 0, 0);
    this.items.push({ kind: pilot ? 'kardan_pilot' : 'kardan', x, y: 0.1, z, ry, s });
  }

  /** Kabinlerin yeri (çemberin açısına göre, dik). */
  private place(): void {
    if (!this.cabins) return;
    const m4 = new THREE.Matrix4();
    const c = this.wheel.position;
    for (let i = 0; i < 8; i++) {
      const a = this.wheel.rotation.z + (i / 8) * Math.PI * 2;
      this.cabins.setMatrixAt(i, m4.makeTranslation(c.x + Math.cos(a) * 6.8, c.y + Math.sin(a) * 6.8, c.z));
    }
    this.cabins.instanceMatrix.needsUpdate = true;
  }

  /** Kabinlerin görüş kesimi küresi: çemberin bütün turu (kabinler döndükçe ilk yerlerinin küresinden çıkıyordu). */
  private cabinSphere(im: THREE.InstancedMesh): void {
    im.geometry.computeBoundingSphere();
    const g = im.geometry.boundingSphere!;
    im.boundingSphere = new THREE.Sphere(this.wheel.position.clone(), 6.8 + g.center.length() + g.radius);
  }

  /**
   * Blender modelleri inince (bir kez): durağan süsler yakın ve uzak görünüş için birer ağda (yerleri items), atlıkarınca üstü
   * ve dolap çemberi dönen gruplarında, kabinler yeni örnekli ağda; ağacın, atlıkarıncanın ve dolabın ampul ışıkları modelin
   * ampullerinde (atlıkarınca ve dolabınkiler onlarla döner). Kodla kurulan süsler gizlenir.
   */
  private buildBaked(): void {
    const pack = bakedFair(this.mat);
    if (!pack) return;
    const { geos, mat } = pack;
    const m4 = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const Y = new THREE.Vector3(0, 1, 0);
    const pos = new THREE.Vector3();
    const sc = new THREE.Vector3();
    const merge = (lod: boolean): THREE.BufferGeometry | null => {
      const list: THREE.BufferGeometry[] = [];
      for (const it of this.items) {
        const src = geos.get(lod ? `${it.kind}-lod` : it.kind);
        if (!src) continue;
        m4.compose(pos.set(it.x, it.y, it.z), q.setFromAxisAngle(Y, it.ry), sc.setScalar(it.s));
        list.push(src.clone().applyMatrix4(m4));
      }
      const out = list.length ? mergeGeometries(list, false) : null;
      for (const x of list) x.dispose();
      if (!out) return null;
      out.computeBoundingSphere();
      out.userData.owned = true;
      return out;
    };
    const nearGeo = merge(false);
    if (!nearGeo) return;
    const farGeo = merge(true);
    const near = new THREE.Mesh(nearGeo, mat);
    near.name = 'panayir-yakin';
    this.group.add(near);
    const far = farGeo ? new THREE.Mesh(farGeo, mat) : null;
    if (far) {
      far.name = 'panayir-uzak';
      far.visible = false;
      this.group.add(far);
    }
    const part = (name: string, into: THREE.Object3D): THREE.Mesh | null => {
      const geo = geos.get(name);
      if (!geo) return null;
      const m = new THREE.Mesh(geo, mat);
      into.add(m);
      return m;
    };
    const top = part('atli_ust', this.carousel);
    const ring = part('dolap_cember', this.wheel);
    const cab = geos.get('dolap_kabin');
    const codeCabins = this.cabins;
    let cabins: THREE.InstancedMesh | null = null;
    if (cab) {
      cabins = new THREE.InstancedMesh(cab, mat, 8);
      cabins.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      this.group.add(cabins);
      if (this.cabins) this.cabins.visible = false;
      this.cabins = cabins;
      this.place();
      this.cabinSphere(cabins);
    }
    // Ampul ışıkları: ağaç (yerleri panayir.json'dan, ağacın tabanı 0,14), atlıkarınca saçağı (40, dönen grupta), dolabın iki yüzü
    // (24'er, çemberle döner)
    const lights: THREE.Group[] = [];
    const lit = (set: LampSet, into: THREE.Object3D): void => {
      const lg = new THREE.Group();
      set.build(lg);
      into.add(lg);
      lights.push(lg);
    };
    const tl = new LampSet();
    pack.bulbs.forEach(([x, y, z, c], i) => tl.lamp(x, y + 0.14, z, GLOW[c], 0.15, 0.6, i % 3 === 0 ? 1.7 : 0, (i % 2) * 0.5, true));
    lit(tl, this.group);
    const cl = new LampSet();
    for (let k = 0; k < 40; k++) {
      const a = ((k + 0.5) / 40) * Math.PI * 2;
      cl.lamp(Math.cos(a) * 6.23, 3.91, -Math.sin(a) * 6.23, k % 2 ? 0xffc848 : 0xffe8c0, 0.12, 0.85, 1.2, (k % 3) / 3, true);
    }
    lit(cl, this.carousel);
    const wl = new LampSet();
    for (const s of [-1, 1]) {
      for (let k = 0; k < 24; k++) {
        const a = ((k + 0.5) / 24) * Math.PI * 2;
        wl.lamp(Math.cos(a) * 6.8, Math.sin(a) * 6.8, s * 1.1, GLOW[k % 4], 0.13, 0.9, 1.6, (k % 4) / 4, true);
      }
    }
    lit(wl, this.wheel);
    this.codeDecor.visible = false;
    this.carouselCode.visible = false;
    this.wheelCode.visible = false;
    this.baked = { near, far, top, ring, cabins, codeCabins, lights, geos, isNear: true };
  }

  /** Yakın ya da uzak görünüş (panayırın ortasında 1 m'nin ekrandaki boyuna göre). */
  private lod(): void {
    const bk = this.baked!;
    const d = this.at.distanceTo(archView.cam);
    const ppm = archView.pxPerM / Math.max(1, d - 25);
    const near = ppm > (bk.isNear ? NEAR_PPM * 0.85 : NEAR_PPM) || !bk.far;
    if (near === bk.isNear) return;
    bk.isNear = near;
    bk.near.visible = near;
    if (bk.far) bk.far.visible = !near;
    const pick = (name: string): THREE.BufferGeometry | undefined => (near ? bk.geos.get(name) : bk.geos.get(`${name}-lod`) ?? bk.geos.get(name));
    const set = (m: THREE.Mesh | null, name: string): void => {
      const geo = pick(name);
      if (m && geo) m.geometry = geo;
    };
    set(bk.top, 'atli_ust');
    set(bk.ring, 'dolap_cember');
    set(bk.cabins, 'dolap_kabin');
  }

  /** Her kare: uzaktaysa ya da on false ise gizle, değilse döndür. dt: simülasyon süresi; d2: kameraya uzaklığın karesi. */
  update(dt: number, d2: number, on: boolean): void {
    const near = on && d2 < FAIR_FAR * FAIR_FAR;
    if (this.group.visible !== near) this.group.visible = near;
    if (!near) return;
    this.group.getWorldPosition(this.at);
    if (!this.low && !this.crowd && crewReady()) this.buildCrowd();
    if (this.crowd) this.crowd.update(Math.min(dt, 0.04), this.at);
    if (!this.low && !this.bakeTried && requestFair()) {
      this.bakeTried = true;
      this.buildBaked();
    }
    if (this.baked) this.lod();
    if (dt <= 0) return;
    // Hızlandırılmış oyunda (4×) baş döndürmesin
    this.turn += Math.min(dt, 0.04);
    this.carousel.rotation.y = this.turn * 0.42;
    this.wheel.rotation.z = -this.turn * 0.2;
    this.rinkA.rotation.y = this.turn * 0.5;
    this.rinkB.rotation.y = this.turn * 0.34;
    this.place();
  }
}
