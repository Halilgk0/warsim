// Kanyonlar çöl bitkileri (2026-12-01): Blender'da geometriden kurulmuş türler (tools/blender/bitki.py → public/bitki/bitki.glb;
// köşe rengi ve köşe AO'su pişmiş, doku yok). Yalnız Orta ve Yüksek kalitede ve çöl haritasında; Düşük'te scenery.ts'in basit
// ağaçları kalır. Her tür üç uzaklıkta: tam model, seyrek kopya ('<tür>lod'), uzun bitkilerde çok sade kopya ('<tür>far').
// Bölgeler (sonoranShare): haritanın çoğu Sonora düzlüğü (saguaro, palo verde, kreozot, brittlebush, oyuncak ayı cholla);
// yüksek platolar ardıç-pinyon ve adaçayı; aralarda kademeli geçiş. Kullanıcı isteği (2026-12-01, fotoğraflarla): gerçekte
// saguaro anıt vadisinde yetişmez, harita bilerek böyle.
// - Ağaç ve çalılar: scenery.ts'in yakın halkasındaki konumlar (uzak görünüşle aynı yerler).
// - Uzun bitkiler (saguaro, palo verde): kendi ızgarası, kilometrelerce görünür (TALL_R × ayar).
// - Küçük bitkiler: yalnız kamera yere yakınken, çevresinde hücre hücre (konumdan türeyen, her seferinde aynı).
import * as THREE from 'three';
import { gltf } from './models';
import { linkAtmosphere } from './atmosphere';
import { linkCloudShadow } from './clouds';
import { wetPlant } from './wet';
import { linkSnow } from './snow';
import { groundLevel, terrainHeight } from '../sim/terrain';
import { MAP_SCALE } from '../sim/mapData';
import { monumentShare } from '../sim/mapKanyon';
import { cleared, forestGrid, sampleGrid, slopeGrid } from './landcover';
import { makeFbm } from '../core/noise';
import { FLORA_DIST, settings } from '../ui/settings';
import { ShadowProxies, plantShadow } from './plantShadow';

const fbmPatch = makeFbm(9203, 3);
const fbmRegion = makeFbm(4417, 3);
/**
 * Bitki öbeklenmesi (0..1): yer yer sık öbekler, aralarda seyrek; yumuşak gürültüden, geçiş kademeli (birden kesilmez).
 * scenery.ts çalıların yerinde de aynı alanı kullanır (uzak görünüşle aynı öbekler).
 */
export function floraPatch(x: number, z: number): number {
  const n = fbmPatch(x / 700, z / 700);
  const t = Math.min(1, Math.max(0, (n - 0.3) / 0.45));
  return t * t * (3 - 2 * t);
}

function smooth(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

/**
 * Sonora payı (0..1): haritanın çoğu Sonora düzlüğü; yüksek platolar (≈1.150 m üstü) ve geniş gürültü lekeleri ardıç-pinyon
 * bölgesi. Geçiş kademeli. scenery.ts ardıçları bu payla seyreltir.
 */
export function sonoranShare(x: number, z: number): number {
  const n = fbmRegion(x / 9000, z / 9000);
  const h = terrainHeight(x, z);
  return smooth(0.32, 0.5, n) * (1 - smooth(1100, 1250, h));
}

const KINDS = [
  'juniper', 'pinyon', 'sagebrush', 'rabbitbrush', 'opuntia', 'claretcup', 'yucca', 'ricegrass', 'cholla', 'chollab',
  'teddybear', 'saguaro', 'creosote', 'paloverde', 'brittlebush',
] as const;
type Kind = (typeof KINDS)[number];
/** Kalite başına (1 Orta, 2 Yüksek): tam model, ağaçların seyrek kopyası, küçük bitki ve uzun bitki halkası (m; × ayar). */
// 2026-12-02 (kullanıcı: "Anakara dolu, Kanyonlar boş"): küçük ve uzun bitki halkaları genişledi, yakın halkanın dışında hücreler iki
// kat iri (kaba halka: aynı yoğunluğa yakın, döngü dörtte bir; Çok uzak ayarında işlemci yükü patlamasın)
const FULL_R = [0, 60, 75];
const TREE_R = [0, 220, 320];
const SMALL_R = [0, 110, 150];
const TALL_R = [0, 900, 1300];
/** İnce hücreli iç halka (m; ötesi kaba hücreli). */
const SMALL_FINE = 110;
const TALL_FINE = 1200;
/** Seyrek kopyanın bittiği, çok sade kopyanın başladığı uzaklık (m; × ayarın karekökü). */
const LOD_R = [0, 260, 380];
/** Küçük bitkiler yalnız kamera yere bu kadar yakınken (m). */
const SMALL_AGL = 600;
const CELL = 4.5;
const TALL_CELL = 24;
/** Katman başına örnek sınırı: tam model az, sade kopya çok (Çok uzak ayarında binlerce uzak bitki; bellek de az kalsın). */
const TIER_CAP = [1024, 4096, 16384];
/**
 * Küçük bitkinin görünme uzaklığı (boyunun katı). Sade kopyası iyi seyrelmeyen türler (ince yaprak, yassı dilim: 400–700 üçgen) erken
 * biter: 0,7 m'lik öbek otu Orta'da tek başına 0,5 M üçgen ediyordu (2026-12-02).
 */
const CUT: Partial<Record<string, number>> = { ricegrass: 60, yucca: 100, opuntia: 100, claretcup: 90 };

/**
 * Video kayıt kipinin çarpanı (src/rec; oyunda hep 1): küçük bitki yoğunluğu ve görünme uzaklığı. Tanıtım klipleri zemini dolu
 * göstersin diye (2026-12-02, kullanıcı: "zeminde bitkiler gerçekten dolu dolu sık olmalı").
 */
export const floraCinema = {
  density: 1, reach: 1, prob: 1,
  /** Kamera yolu (a → b, m): bu doğru parçasına yakın bitki çizilmez (kamera bitkinin içinden geçmesin). */
  path: null as null | { ax: number; az: number; bx: number; bz: number },
};

/** Noktanın kamera yoluna uzaklığı (yol yoksa sonsuz). */
function pathDist(x: number, z: number): number {
  const p = floraCinema.path;
  if (!p) return Infinity;
  const dx = p.bx - p.ax;
  const dz = p.bz - p.az;
  const t = Math.max(0, Math.min(1, ((x - p.ax) * dx + (z - p.az) * dz) / (dx * dx + dz * dz || 1)));
  return Math.hypot(x - p.ax - dx * t, z - p.az - dz * t);
}

/** Bitkinin oturacağı yükseklik: merkez ve r yarıçaptaki dört noktanın en yükseği (eğimde gövde toprağa gömülmesin). */
function seat(x: number, z: number, r: number): number {
  let y = groundLevel(x, z);
  for (let a = 0; a < 4; a++) y = Math.max(y, groundLevel(x + Math.cos(a * 1.571) * r, z + Math.sin(a * 1.571) * r));
  return y;
}

function hash(x: number, z: number, k: number): number {
  const h = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453;
  return h - Math.floor(h);
}

/** Bitebilir yer mi (su, dik yamaç, yerleşim, yapı açıklığı değil). */
function plantable(x: number, z: number, slope: number, clear: number): boolean {
  return terrainHeight(x, z) >= 6 && sampleGrid(slopeGrid, x, z) <= slope && !cleared(x, z, clear);
}

/**
 * Halka halka hücre gezintisi: iç halkada hücre `cell`, dışında 2 × cell (kabul olasılığı 4 katına çıkar: alan başına yoğunluk aynı
 * kalsın, en çok bir bitki). visit(hücre x, hücre z, hücre boyu, olasılık çarpanı).
 */
function rings(cx: number, cz: number, R: number, cell: number, fine: number, visit: (x: number, z: number, size: number, boost: number) => void): void {
  for (const [size, r0, r1, boost] of [[cell, 0, Math.min(fine, R), 1], [cell * 2, Math.min(fine, R), R, 4]] as const) {
    if (r1 <= r0) continue;
    const gx = Math.floor(cx / size);
    const gz = Math.floor(cz / size);
    const n = Math.ceil(r1 / size);
    for (let j = -n; j <= n; j++) {
      for (let i = -n; i <= n; i++) {
        const x = (gx + i + 0.5) * size;
        const z = (gz + j + 0.5) * size;
        const d2 = (x - cx) ** 2 + (z - cz) ** 2;
        if (d2 >= r1 * r1 || d2 < r0 * r0) continue;
        visit((gx + i) * size, (gz + j) * size, size, boost);
      }
    }
  }
}

interface Plant {
  kind: Kind;
  x: number;
  y: number;
  z: number;
  yaw: number;
  scale: number;
  /** Boy (m; küçük bitkilerde görünme uzaklığı için). */
  size?: number;
}

const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _p = new THREE.Vector3();
const _s = new THREE.Vector3();
const UP = new THREE.Vector3(0, 1, 0);

export class DesertFlora {
  readonly group = new THREE.Group();
  private level = 0;
  private loading: Promise<void> | null = null;
  private heights = new Map<Kind, number>();
  private full = new Map<Kind, THREE.InstancedMesh>();
  private lod = new Map<Kind, THREE.InstancedMesh>();
  private far = new Map<Kind, THREE.InstancedMesh>();
  private trees: Plant[] = [];
  private small: Plant[] = [];
  private tall: Plant[] = [];
  private readonly at = new THREE.Vector3(Infinity, 0, 0);
  private readonly smallAt = new THREE.Vector3(Infinity, 0, 0);
  private readonly tallAt = new THREE.Vector3(Infinity, 0, 0);
  private dirty = true;
  private lastMul = 0;
  private lastShadowR = 0;
  /** Gölge vekilleri (plantShadow.ts). */
  private readonly shadow = new ShadowProxies();
  private readonly mat = ((): THREE.MeshLambertMaterial => {
    const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    m.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      linkCloudShadow(shader);
      linkSnow(shader, 0.75);
      wetPlant(shader);
    };
    m.customProgramCacheKey = () => 'desertFlora';
    return m;
  })();

  constructor() {
    this.group.name = 'desertFlora';
    this.group.add(this.shadow.group);
  }

  /** Modeller yüklendi ve kalite izin veriyor mu (scenery.ts yakın ağaçları buraya verir). */
  get active(): boolean {
    return this.level > 0 && this.full.size > 0;
  }

  /** Ayardaki bitki uzaklığı çarpanı (Yakın 1, Uzak 2, Çok uzak 3,5). */
  private get mul(): number {
    return FLORA_DIST[settings.graphics.floraDist]?.mul ?? 2;
  }

  /** Ağaçların bu katmana geçtiği uzaklık (m; scenery'nin yakın halkası bunun içindekileri çizmez). */
  get treeRadius(): number {
    return TREE_R[this.level] * this.mul;
  }

  /** Kalite: 0 kapalı (Düşük ya da çöl dışı), 1 Orta, 2 Yüksek. Modeller ilk açılışta bir kez iner. */
  setLevel(level: number): void {
    this.level = level;
    this.group.visible = level > 0;
    this.dirty = true;
    this.smallAt.set(Infinity, 0, 0);
    this.tallAt.set(Infinity, 0, 0);
    if (level > 0) void this.load();
  }

  private load(): Promise<void> {
    this.loading ??= (async () => {
      try {
        const g = await (await gltf()).loadAsync(`${import.meta.env.BASE_URL}bitki/bitki.glb`);
        const geos = new Map<string, THREE.BufferGeometry>();
        g.scene.updateMatrixWorld(true);
        g.scene.traverse((o) => {
          const mesh = o as THREE.Mesh;
          if (mesh.isMesh) geos.set(mesh.name.replace(/[^A-Za-z]/g, ''), (mesh.geometry as THREE.BufferGeometry).clone().applyMatrix4(mesh.matrixWorld));
        });
        for (const k of KINDS) {
          const f = geos.get(k);
          const l = geos.get(`${k}lod`) ?? f;
          if (!f || !l) continue;
          f.computeBoundingBox();
          this.heights.set(k, Math.max(0.05, f.boundingBox!.max.y));
          const tiers: [Map<Kind, THREE.InstancedMesh>, THREE.BufferGeometry][] = [[this.full, f], [this.lod, l]];
          const fa = geos.get(`${k}far`);
          if (fa) tiers.push([this.far, fa]);
          this.shadow.add(k, fa ?? l);
          for (const [ti, [map, geo]] of tiers.entries()) {
            const m = new THREE.InstancedMesh(geo, this.mat, TIER_CAP[ti]);
            m.count = 0;
            m.visible = false;
            m.frustumCulled = false;
            m.castShadow = false;
            map.set(k, m);
            this.group.add(m);
          }
        }
        this.dirty = true;
      } catch (e) {
        console.warn('çöl bitkileri', e);
      }
    })();
    return this.loading;
  }

  /**
   * scenery.ts yakın halkasından: TREE_R içindeki ağaç ve çalılar. conifer: ardıç ya da pinyon (konumdan); değilse adaçayı ya
   * da tavşan otu, Sonora bölgesinde kreozot ya da brittlebush. height: istenen boy (m).
   */
  setTrees(list: { conifer: boolean; x: number; z: number; yaw: number; height: number }[]): void {
    this.trees = [];
    for (const t of list) {
      const r = hash(t.x, t.z, 1);
      // Çalıların ~%45'i alınmaz: yakını küçük bitki serpintisi de dolduruyor; ardıç ormanında çalılar Yüksek'te ~1 M üçgendi (2026-12-02)
      if (!t.conifer && hash(t.x, t.z, 23) < 0.45) continue;
      const son = sonoranShare(t.x, t.z) > hash(t.x, t.z, 9);
      const kind: Kind = t.conifer ? (r < 0.4 ? 'pinyon' : 'juniper') : son ? (r < 0.75 ? 'creosote' : 'brittlebush') : r < 0.3 ? 'rabbitbrush' : 'sagebrush';
      const h = this.heights.get(kind) ?? 1;
      // Çalılar boylarının üst sınırına yakın (2026-12-02): 1 m'lik çalı oyunun kamerasından görünmüyordu
      const height = t.conifer ? t.height : son ? (kind === 'creosote' ? 2.2 : 1.05) * (0.8 + r * 0.5) : t.height * 1.3;
      this.trees.push({ kind, x: t.x, y: seat(t.x, t.z, t.conifer ? 0.5 : height * 0.3) - height * 0.02, z: t.z, yaw: t.yaw, scale: height / h });
    }
    this.dirty = true;
  }

  /** Küçük bitkiler: kameranın çevresinde hücre başına en çok bir bitki (konumdan türer). */
  private scatter(cam: THREE.Vector3): void {
    this.small = [];
    // Kayıt kipinde halka da büyür (yüksekten bakan kamera sütun dibini ~300 m ötede görür)
    const R = SMALL_R[this.level] * this.mul * floraCinema.reach;
    // Kayıt kipinde hücre küçülür (hücre başına en çok bir bitki: yoğunluk çarpanı olasılıkla yetmiyordu)
    rings(cam.x, cam.z, R, CELL / Math.sqrt(floraCinema.density), SMALL_FINE * Math.sqrt(this.mul), (cx, cz, cs, boost) => {
        const r = hash(cx, cz, 2);
        const x = cx + hash(cx, cz, 3) * cs;
        const z = cz + hash(cx, cz, 4) * cs;
        const basin = monumentShare(x, z, MAP_SCALE) > 0.5;
        // Öbek yoğunluğu: sık öbeklerde ~3 kat (floraPatch, yumuşak geçiş); öbek otu her yerde bol (zemin örtüsü). Sonora
        // düzlüğünde ~1,8 kat (2026-12-02, kullanıcı: "zemin çok daha fazla çalıyla kaplı olsun")
        const patch = floraPatch(x, z);
        const sonF = sonoranShare(x, z);
        // Nehir kıyısında (suyun 5–26 m üstü) ~2 kat
        const th = terrainHeight(x, z);
        const river = th >= 5 && th < 26 ? 2 : 1;
        if (r > Math.min(0.95, (basin ? 0.38 : 0.32) * (0.6 + 2.4 * patch) * (1 + 0.8 * sonF) * river * boost * floraCinema.prob)) return;
        if (!plantable(x, z, 0.35, 12)) return;
        const k = hash(cx, cz, 5);
        const son = sonF > hash(cx, cz, 8);
        let kind: Kind;
        if (son) {
          // Görünen çalılar ağırlıkta (öbek otu 1 m'nin altında, uzaktan görünmüyor)
          kind = k < 0.24 ? 'ricegrass' : k < 0.56 ? 'creosote' : k < 0.74 ? 'brittlebush' : k < 0.84 ? 'teddybear' : k < 0.91 ? 'opuntia' : k < 0.96 ? 'chollab' : 'yucca';
        } else {
          kind = k < 0.42 ? 'ricegrass' : k < 0.6 ? 'sagebrush' : k < 0.7 ? 'rabbitbrush' : k < 0.78 ? 'opuntia' : k < 0.85 ? 'yucca' : k < 0.92 ? 'claretcup' : k < 0.96 ? 'chollab' : 'cholla';
        }
        const h = this.heights.get(kind) ?? 1;
        const base: Record<string, number> = {
          ricegrass: 0.7, claretcup: 0.32, yucca: 0.7, cholla: 2.6, chollab: 1.3, sagebrush: 1.3, rabbitbrush: 1.0, opuntia: 0.62,
          creosote: 1.7, brittlebush: 0.85, teddybear: 1.2,
        };
        const size = (base[kind] ?? 0.6) * (0.75 + hash(cx, cz, 6) * 0.6);
        this.small.push({ kind, x, y: seat(x, z, size * 0.5), z, yaw: hash(cx, cz, 7) * 6.283, scale: size / h, size });
    });
    this.dirty = true;
  }

  /** Uzun bitkiler (saguaro, palo verde): Sonora bölgesinde kendi ızgarası, kilometrelerce görünür. */
  private scatterTall(cam: THREE.Vector3): void {
    this.tall = [];
    const R = TALL_R[this.level] * this.mul;
    rings(cam.x, cam.z, R, TALL_CELL, TALL_FINE, (cx, cz, cs, boost) => {
        const x = cx + hash(cx, cz, 13) * cs;
        const z = cz + hash(cx, cz, 14) * cs;
        const son = sonoranShare(x, z);
        const patch = floraPatch(x, z);
        const r = hash(cx, cz, 12);
        // Saguaro ormanı: Sonora bölgesinde sık, öbeklerde daha sık; palo verde aralarda
        const p = son < 0.05 ? 0 : Math.min(0.95, son * (0.16 + 0.26 * patch) * boost);
        if (r > p) {
          // Plato ve havza: seyrek ardıç ve pinyon (2026-12-02, kullanıcı: "Kanyonlar boş"; uzaktan görünen uzun öğe yalnız
          // Sonora'daydı, öbür yerler kilometrelerce çıplaktı)
          const pj = Math.min(0.95, (1 - son) * (0.05 + 0.13 * patch) * boost);
          // Ardıç ormanının içine değil (orada scenery.ts'in ağaçları var; iki katına çıkıp Yüksek'te 6 M üçgen ediyordu)
          if (hash(cx, cz, 18) > pj || sampleGrid(forestGrid, x, z) > 0.06 || !plantable(x, z, 0.3, 20)) return;
          const kind: Kind = hash(cx, cz, 19) < 0.4 ? 'pinyon' : 'juniper';
          const h = this.heights.get(kind) ?? 1;
          const size = (kind === 'pinyon' ? 5.5 : 4.5) * (0.65 + hash(cx, cz, 16) * 0.6);
          this.tall.push({ kind, x, y: seat(x, z, 0.5) - size * 0.02, z, yaw: hash(cx, cz, 17) * 6.283, scale: size / h });
          return;
        }
        if (!plantable(x, z, 0.3, 20)) return;
        const pv = hash(cx, cz, 15) < 0.22;
        const kind: Kind = pv ? 'paloverde' : 'saguaro';
        const h = this.heights.get(kind) ?? 1;
        const size = (pv ? 4.8 : 8.5) * (0.65 + hash(cx, cz, 16) * 0.65);
        this.tall.push({ kind, x, y: seat(x, z, pv ? 0.3 : 0.35) - 0.05, z, yaw: hash(cx, cz, 17) * 6.283, scale: size / h });
    });
    this.dirty = true;
  }

  /** Her kare: kamera yeterince kayınca bitkiler yeniden serpilir, örnekler tam/seyrek/sade olarak yeniden dağıtılır. */
  update(cam: THREE.Vector3): void {
    if (!this.active) return;
    const mul = this.mul;
    if (mul !== this.lastMul) {
      this.lastMul = mul;
      this.smallAt.set(Infinity, 0, 0);
      this.tallAt.set(Infinity, 0, 0);
      this.dirty = true;
    }
    const agl = cam.y - groundLevel(cam.x, cam.z);
    const wantSmall = agl < SMALL_AGL * mul;
    // Yeniden serpme halka boyuyla seyrekleşir (Çok uzak ayarında her 12/40 m'de binlerce hücre gezilmesin)
    if (wantSmall && Math.hypot(cam.x - this.smallAt.x, cam.z - this.smallAt.z) > Math.max(12, SMALL_R[this.level] * mul * 0.05)) {
      this.smallAt.copy(cam);
      this.scatter(cam);
    } else if (!wantSmall && this.small.length) {
      this.small = [];
      this.smallAt.set(Infinity, 0, 0);
      this.dirty = true;
    }
    const wantTall = agl < TALL_R[this.level] * mul * 1.6;
    if (wantTall && Math.hypot(cam.x - this.tallAt.x, cam.z - this.tallAt.z) > Math.max(40, TALL_R[this.level] * mul * 0.04)) {
      this.tallAt.copy(cam);
      this.scatterTall(cam);
    } else if (!wantTall && this.tall.length) {
      this.tall = [];
      this.tallAt.set(Infinity, 0, 0);
      this.dirty = true;
    }
    const sr = plantShadow.radius;
    if (Math.abs(sr - this.lastShadowR) > Math.max(20, this.lastShadowR * 0.1)) {
      this.lastShadowR = sr;
      this.dirty = true;
    }
    if (!this.dirty && Math.hypot(cam.x - this.at.x, cam.z - this.at.z, cam.y - this.at.y) < 8) return;
    this.dirty = false;
    this.at.copy(cam);
    const counts = new Map<THREE.InstancedMesh, number>();
    this.shadow.begin();
    const shadowR = this.lastShadowR;
    const full = FULL_R[this.level] * Math.sqrt(mul);
    const lodR = LOD_R[this.level] * Math.sqrt(mul);
    const put = (t: Plant, fullR: number, midR: number) => {
      const d = Math.hypot(t.x - cam.x, t.y - cam.y, t.z - cam.z);
      // Küçük bitki boyunun ~140 katından uzakta çizilmez (birkaç pikselin altı; uzağı zemindeki çalı benekleri doldurur). Öbek otu,
      // dikenli armut ve yucca'nın sade kopyası 400–700 üçgen: 1.600 öbek otu yalnız başına 0,9 M üçgen ediyordu (2026-12-02)
      if (t.size !== undefined && d > t.size * (CUT[t.kind] ?? 140) * Math.sqrt(mul) * floraCinema.reach) return;
      if (floraCinema.path && pathDist(t.x, t.z) < (t.size !== undefined ? 3 + t.size * 2 : 32)) return;
      const mesh = d < fullR ? this.full.get(t.kind) : d < midR || !this.far.has(t.kind) ? this.lod.get(t.kind) : this.far.get(t.kind);
      if (!mesh) return;
      const c = counts.get(mesh) ?? 0;
      if (c >= mesh.instanceMatrix.count) return;
      _p.set(t.x, t.y, t.z);
      _q.setFromAxisAngle(UP, t.yaw);
      _s.setScalar(t.scale);
      mesh.setMatrixAt(c, _m.compose(_p, _q, _s));
      counts.set(mesh, c + 1);
      // Gölge: 1 m'den küçük bitki düşürmez (gölgesi gölge haritasının bir iki hücresi)
      if (d < shadowR && (t.size === undefined || t.size >= 1)) this.shadow.put(t.kind, _m);
    };
    for (const t of this.trees) put(t, t.kind === 'juniper' || t.kind === 'pinyon' ? full : full * 0.5, lodR * 0.75);
    // Tam model yakında: kreozot 14 bin, palo verde 16 bin üçgen; sıklık artınca (2026-12-02) Yüksek'te 8 M üçgene çıkıyordu
    for (const t of this.tall) put(t, full * 0.9, lodR * 0.8);
    // Küçük bitkiler çok sayıda: orta uzaklıktan itibaren çok sade kopya (yüzlerce kreozot telefonda milyonlarca üçgen ediyordu)
    // Orta kopya ~75 m'ye kadar (kreozot 2.100, brittlebush 1.750 üçgen; ötesinde 100–120 üçgenlik sade kopya ayırt edilmiyor)
    for (const t of this.small) put(t, full * 0.35, lodR * 0.15);
    for (const m of [...this.full.values(), ...this.lod.values(), ...this.far.values()]) {
      m.count = counts.get(m) ?? 0;
      m.visible = m.count > 0;
      if (m.count) m.instanceMatrix.needsUpdate = true;
    }
    this.shadow.end();
  }

  /** Gölge vekilleri yalnız gölge haritası yeniden çizilecek karede görünür (gameRenderer.ts). */
  setShadowDraw(on: boolean): void {
    this.shadow.group.visible = on && this.lastShadowR > 0;
  }

  dispose(): void {
    for (const m of [...this.full.values(), ...this.lod.values(), ...this.far.values()]) {
      m.geometry.dispose();
      m.dispose();
    }
    this.mat.dispose();
    this.shadow.dispose();
  }
}
