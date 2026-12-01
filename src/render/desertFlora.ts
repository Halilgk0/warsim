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
import { groundLevel, terrainHeight } from '../sim/terrain';
import { MAP_SCALE } from '../sim/mapData';
import { monumentShare } from '../sim/mapKanyon';
import { cleared, sampleGrid, slopeGrid, urbanGrid } from './landcover';
import { makeFbm } from '../core/noise';
import { FLORA_DIST, settings } from '../ui/settings';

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
const FULL_R = [0, 60, 90];
const TREE_R = [0, 220, 320];
const SMALL_R = [0, 90, 140];
const TALL_R = [0, 700, 1000];
/** Seyrek kopyanın bittiği, çok sade kopyanın başladığı uzaklık (m; × ayarın karekökü). */
const LOD_R = [0, 260, 380];
/** Küçük bitkiler yalnız kamera yere bu kadar yakınken (m). */
const SMALL_AGL = 600;
const CELL = 4.5;
const TALL_CELL = 24;
const CAP = 8192;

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
  return terrainHeight(x, z) >= 6 && sampleGrid(slopeGrid, x, z) <= slope && sampleGrid(urbanGrid, x, z) <= 0.05 && !cleared(x, z, clear);
}

interface Plant {
  kind: Kind;
  x: number;
  y: number;
  z: number;
  yaw: number;
  scale: number;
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
  private readonly mat = ((): THREE.MeshLambertMaterial => {
    const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    m.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      linkCloudShadow(shader);
    };
    m.customProgramCacheKey = () => 'desertFlora';
    return m;
  })();

  constructor() {
    this.group.name = 'desertFlora';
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
          for (const [map, geo] of tiers) {
            const m = new THREE.InstancedMesh(geo, this.mat, CAP);
            m.count = 0;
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
      const son = sonoranShare(t.x, t.z) > hash(t.x, t.z, 9);
      const kind: Kind = t.conifer ? (r < 0.4 ? 'pinyon' : 'juniper') : son ? (r < 0.75 ? 'creosote' : 'brittlebush') : r < 0.3 ? 'rabbitbrush' : 'sagebrush';
      const h = this.heights.get(kind) ?? 1;
      const height = t.conifer ? t.height : son ? (kind === 'creosote' ? 1.7 : 0.85) * (0.8 + r * 0.5) : t.height;
      this.trees.push({ kind, x: t.x, y: seat(t.x, t.z, t.conifer ? 0.5 : height * 0.3) - height * 0.02, z: t.z, yaw: t.yaw, scale: height / h });
    }
    this.dirty = true;
  }

  /** Küçük bitkiler: kameranın çevresinde hücre başına en çok bir bitki (konumdan türer). */
  private scatter(cam: THREE.Vector3): void {
    this.small = [];
    const R = SMALL_R[this.level] * this.mul;
    const gx = Math.floor(cam.x / CELL);
    const gz = Math.floor(cam.z / CELL);
    const n = Math.ceil(R / CELL);
    for (let j = -n; j <= n; j++) {
      for (let i = -n; i <= n; i++) {
        const cx = (gx + i) * CELL;
        const cz = (gz + j) * CELL;
        const r = hash(cx, cz, 2);
        const x = cx + hash(cx, cz, 3) * CELL;
        const z = cz + hash(cx, cz, 4) * CELL;
        if ((x - cam.x) ** 2 + (z - cam.z) ** 2 > R * R) continue;
        const basin = monumentShare(x, z, MAP_SCALE) > 0.5;
        // Öbek yoğunluğu: sık öbeklerde ~3 kat (floraPatch, yumuşak geçiş); öbek otu her yerde bol (zemin örtüsü)
        const patch = floraPatch(x, z);
        if (r > (basin ? 0.3 : 0.24) * (0.55 + 2.2 * patch)) continue;
        if (!plantable(x, z, 0.35, 12)) continue;
        const k = hash(cx, cz, 5);
        const son = sonoranShare(x, z) > hash(cx, cz, 8);
        let kind: Kind;
        if (son) {
          kind = k < 0.42 ? 'ricegrass' : k < 0.66 ? 'creosote' : k < 0.78 ? 'brittlebush' : k < 0.86 ? 'teddybear' : k < 0.92 ? 'opuntia' : k < 0.96 ? 'chollab' : 'yucca';
        } else {
          kind = k < 0.42 ? 'ricegrass' : k < 0.6 ? 'sagebrush' : k < 0.7 ? 'rabbitbrush' : k < 0.78 ? 'opuntia' : k < 0.85 ? 'yucca' : k < 0.92 ? 'claretcup' : k < 0.96 ? 'chollab' : 'cholla';
        }
        const h = this.heights.get(kind) ?? 1;
        const base: Record<string, number> = {
          ricegrass: 0.7, claretcup: 0.32, yucca: 0.7, cholla: 2.6, chollab: 1.3, sagebrush: 1.3, rabbitbrush: 1.0, opuntia: 0.62,
          creosote: 1.7, brittlebush: 0.85, teddybear: 1.2,
        };
        const size = (base[kind] ?? 0.6) * (0.75 + hash(cx, cz, 6) * 0.6);
        this.small.push({ kind, x, y: seat(x, z, size * 0.5), z, yaw: hash(cx, cz, 7) * 6.283, scale: size / h });
      }
    }
    this.dirty = true;
  }

  /** Uzun bitkiler (saguaro, palo verde): Sonora bölgesinde kendi ızgarası, kilometrelerce görünür. */
  private scatterTall(cam: THREE.Vector3): void {
    this.tall = [];
    const R = TALL_R[this.level] * this.mul;
    const gx = Math.floor(cam.x / TALL_CELL);
    const gz = Math.floor(cam.z / TALL_CELL);
    const n = Math.ceil(R / TALL_CELL);
    for (let j = -n; j <= n; j++) {
      for (let i = -n; i <= n; i++) {
        const cx = (gx + i) * TALL_CELL;
        const cz = (gz + j) * TALL_CELL;
        const x = cx + hash(cx, cz, 13) * TALL_CELL;
        const z = cz + hash(cx, cz, 14) * TALL_CELL;
        if ((x - cam.x) ** 2 + (z - cam.z) ** 2 > R * R) continue;
        const son = sonoranShare(x, z);
        if (son < 0.05) continue;
        const r = hash(cx, cz, 12);
        // Saguaro ormanı: Sonora bölgesinde sık, öbeklerde daha sık; palo verde aralarda
        const p = son * (0.16 + 0.22 * floraPatch(x, z));
        if (r > p) continue;
        if (!plantable(x, z, 0.3, 20)) continue;
        const pv = hash(cx, cz, 15) < 0.22;
        const kind: Kind = pv ? 'paloverde' : 'saguaro';
        const h = this.heights.get(kind) ?? 1;
        const size = (pv ? 4.8 : 8.5) * (0.65 + hash(cx, cz, 16) * 0.65);
        this.tall.push({ kind, x, y: seat(x, z, pv ? 0.3 : 0.35) - 0.05, z, yaw: hash(cx, cz, 17) * 6.283, scale: size / h });
      }
    }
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
    if (wantSmall && Math.hypot(cam.x - this.smallAt.x, cam.z - this.smallAt.z) > 12) {
      this.smallAt.copy(cam);
      this.scatter(cam);
    } else if (!wantSmall && this.small.length) {
      this.small = [];
      this.smallAt.set(Infinity, 0, 0);
      this.dirty = true;
    }
    const wantTall = agl < TALL_R[this.level] * mul * 1.6;
    if (wantTall && Math.hypot(cam.x - this.tallAt.x, cam.z - this.tallAt.z) > 40) {
      this.tallAt.copy(cam);
      this.scatterTall(cam);
    } else if (!wantTall && this.tall.length) {
      this.tall = [];
      this.tallAt.set(Infinity, 0, 0);
      this.dirty = true;
    }
    if (!this.dirty && Math.hypot(cam.x - this.at.x, cam.z - this.at.z, cam.y - this.at.y) < 8) return;
    this.dirty = false;
    this.at.copy(cam);
    const counts = new Map<THREE.InstancedMesh, number>();
    const full = FULL_R[this.level] * Math.sqrt(mul);
    const lodR = LOD_R[this.level] * Math.sqrt(mul);
    const put = (t: Plant, fullR: number, midR: number) => {
      const d = Math.hypot(t.x - cam.x, t.y - cam.y, t.z - cam.z);
      const mesh = d < fullR ? this.full.get(t.kind) : d < midR || !this.far.has(t.kind) ? this.lod.get(t.kind) : this.far.get(t.kind);
      if (!mesh) return;
      const c = counts.get(mesh) ?? 0;
      if (c >= CAP) return;
      _p.set(t.x, t.y, t.z);
      _q.setFromAxisAngle(UP, t.yaw);
      _s.setScalar(t.scale);
      mesh.setMatrixAt(c, _m.compose(_p, _q, _s));
      counts.set(mesh, c + 1);
    };
    for (const t of this.trees) put(t, full, lodR);
    for (const t of this.tall) put(t, full * 1.3, lodR);
    // Küçük bitkiler çok sayıda: orta uzaklıktan itibaren çok sade kopya (yüzlerce kreozot telefonda milyonlarca üçgen ediyordu)
    for (const t of this.small) put(t, full * 0.6, lodR * 0.3);
    for (const m of [...this.full.values(), ...this.lod.values(), ...this.far.values()]) {
      m.count = counts.get(m) ?? 0;
      m.instanceMatrix.needsUpdate = true;
    }
  }

  dispose(): void {
    for (const m of [...this.full.values(), ...this.lod.values(), ...this.far.values()]) {
      m.geometry.dispose();
      m.dispose();
    }
    this.mat.dispose();
  }
}
