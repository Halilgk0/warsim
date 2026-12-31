// Yapraklı ağaçlar (2026-12-01, kullanıcı: "normal ağaçlar basit şekillerin birleşimi"): Blender'da dallanmadan kurulan üç tür
// (tools/blender/bitki.py `agac` → public/bitki/agac.glb): meşe (geniş yayılan), ıhlamur (tek gövdeli, yumurta taçlı), karaağaç
// (kubbe); çöl dışı haritalarda iğne yapraklılar için ladin (kat kat sarkık dal halkaları, iğne demetleri). Gövde, kök ayakları, kollar ve dallar; yaprak dal uçlarında öbekler hâlinde, üstüne binlerce yaprak serpilir. Köşe rengi
// ve AO pişmiş; ağaçtan ağaca ton örnek rengiyle (scenery.ts'in taç rengi). Bütün haritalarda, Orta ve Yüksek kalitede;
// Düşük'te ve bu halkanın ötesinde scenery.ts'in basit ağaçları kalır.
// Konumlar scenery.ts'in yakın halkasından (uzak görünüşle aynı yerler). Uzaklık katmanları: tam model, seyrek kopya ('<tür>lod'),
// çok sade kopya ('<tür>far'); hepsi Ayarlar → Bitki uzaklığı ile büyür.
import * as THREE from 'three';
import { gltf } from './models';
import { linkAtmosphere, softSun } from './atmosphere';
import { linkCloudShadow } from './clouds';
import { wetPlant } from './wet';
import { leafSeason, leafSurface } from './leafSurface';
import { linkSnow } from './snow';
import { groundLevel } from '../sim/terrain';
import { FLORA_DIST, settings } from '../ui/settings';
import { winterOn } from '../ui/xmas';
import { ShadowProxies, plantShadow } from './plantShadow';

const KINDS = ['mese', 'ihlamur', 'karaagac', 'ladin'] as const;
type Kind = (typeof KINDS)[number];
/** Kalite başına (1 Orta, 2 Yüksek): tam model ve seyrek kopya (m; × ayarın karekökü), bütün katman (m; × ayar). */
// Sık ormanda (Yüksek, Uzak ayarı) ~30 tam, ~200 seyrek, ~1.300 sade ağaç: ~1 milyon üçgen (eski basit ağaçlar ~0,1 milyon)
const FULL_R = [0, 60, 90];
const LOD_R = [0, 160, 240];
const TREE_R = [0, 300, 400];
/** Boyalı zeminin sık ormanında (groundTrees.ts, hektarda ~60 ağaç) modellerin çizildiği en büyük uzaklık (m). */
const WOOD_R = [0, 75, 105];
/** Tam model ve seyrek kopya en çok bu kadar ağaçta (sık ormanda uzaklıklar buna göre kısalır). */
const FULL_N = [0, 14, 30];
const LOD_N = [0, 110, 220];
/** Katman başına örnek sınırı: tam model az, sade kopya çok (Çok uzak ayarında binlerce ağaç). */
const TIER_CAP = [1024, 4096, 16384];
/** scenery.ts'in yapraklı ağaç renklerinin ortalaması: örnek rengi buna bölünür (ton farkı kalır, model rengi korunur). */
const REF = new THREE.Color(0x5e8c44);
const REF_C = new THREE.Color(0x3f6a46);
/** Boyalı zeminin taçlarıyla (groundTrees.ts) aynı parlaklık: modelin pişmiş köşe renkleri daha koyu. */
const GROUND_TONE = 1.35;
/** Model başına boy düzeltmesi: meşe geniş yayılır (aynı boyda daha alçak, eni basit ağacınkini çok aşmasın). */
const HEIGHT_K: Record<Kind, number> = { mese: 0.78, ihlamur: 1, karaagac: 0.92, ladin: 0.9 };

function hash(x: number, z: number, k: number): number {
  const h = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453;
  return h - Math.floor(h);
}

export interface LeafTree {
  x: number;
  z: number;
  yaw: number;
  /** İstenen boy (m). */
  height: number;
  /** Taç yarıçapı (m; boyalı zeminin ağaçları): model enine de ona uyar. Yoksa modelin kendi oranı. */
  radius?: number;
  /** İğne yapraklı (ladin). */
  conifer: boolean;
  /** Taç rengi (scenery.ts örnek rengi, 0..1). */
  r: number;
  g: number;
  b: number;
}

interface Placed {
  kind: Kind;
  x: number;
  y: number;
  z: number;
  yaw: number;
  /** Boy ve en ölçeği. */
  scale: number;
  wide: number;
  color: THREE.Color;
}

const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _p = new THREE.Vector3();
const _s = new THREE.Vector3();
const UP = new THREE.Vector3(0, 1, 0);

export class LeafTrees {
  readonly group = new THREE.Group();
  private level = 0;
  private loading: Promise<void> | null = null;
  private heights = new Map<Kind, number>();
  /** Taç yarıçapı (modelin eni ve boyunun ortalamasının yarısı). */
  private radii = new Map<Kind, number>();
  private full = new Map<Kind, THREE.InstancedMesh>();
  private lod = new Map<Kind, THREE.InstancedMesh>();
  private far = new Map<Kind, THREE.InstancedMesh>();
  private trees: Placed[] = [];
  private readonly at = new THREE.Vector3(Infinity, 0, 0);
  private dirty = true;
  private lastMul = 0;
  private lastShadowR = 0;
  /** Gölge vekilleri (plantShadow.ts). */
  private readonly shadow = new ShadowProxies();
  /** Yapraklılar ve ladin: aynı gölgelendirici, başka yüzey dokusu (leafSurface.ts). */
  private readonly mats = [false, true].map((needle) => {
    const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    m.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      linkCloudShadow(shader);
      leafSurface(shader, needle);
      // Renk kışın zaten dal ve çam rengi (groundTrees.ts)
      linkSnow(shader, 0.92, true, false, 0.15);
      wetPlant(shader);
      softSun(shader);
    };
    m.customProgramCacheKey = () => (needle ? 'leafTreesNeedle' : 'leafTrees');
    return m;
  });

  /** Önden derlemek için (gameRenderer.ts warm): yapraklıların malzemesi. */
  get mat(): THREE.Material {
    return this.mats[0];
  }

  constructor() {
    this.group.name = 'leafTrees';
    this.group.add(this.shadow.group);
  }

  /** Modeller yüklendi ve kalite izin veriyor mu (scenery.ts yakın yapraklı ağaçları buraya verir). */
  get active(): boolean {
    return this.level > 0 && this.full.size > 0;
  }

  private get mul(): number {
    return FLORA_DIST[settings.graphics.floraDist]?.mul ?? 2;
  }

  /** Ağaçların bu katmana geçtiği uzaklık (m). */
  get treeRadius(): number {
    return TREE_R[this.level] * this.mul;
  }

  /** Sık ormanda bu katmana geçilen uzaklık (m). */
  get woodRadius(): number {
    return WOOD_R[this.level];
  }

  /** Açık arazideki tek ağaçlarda (boyalı zemin): seyrek kopyanın uzaklığı; ötesinde groundTrees.ts'in öbekli taçları. */
  get loneRadius(): number {
    return LOD_R[this.level] * Math.sqrt(this.mul);
  }

  /** Kalite: 0 kapalı (Düşük), 1 Orta, 2 Yüksek. Modeller ilk açılışta bir kez iner. */
  setLevel(level: number): void {
    this.level = level;
    this.group.visible = level > 0;
    this.dirty = true;
    if (level > 0) void this.load();
  }

  private load(): Promise<void> {
    this.loading ??= (async () => {
      try {
        const g = await (await gltf()).loadAsync(`${import.meta.env.BASE_URL}bitki/agac.glb`);
        const geos = new Map<string, THREE.BufferGeometry>();
        g.scene.updateMatrixWorld(true);
        g.scene.traverse((o) => {
          const mesh = o as THREE.Mesh;
          if (mesh.isMesh) geos.set(mesh.name.replace(/[^A-Za-z]/g, ''), (mesh.geometry as THREE.BufferGeometry).clone().applyMatrix4(mesh.matrixWorld));
        });
        for (const k of KINDS) {
          const f = geos.get(k);
          const l = geos.get(`${k}lod`) ?? f;
          const fa = geos.get(`${k}far`) ?? l;
          if (!f || !l || !fa) continue;
          f.computeBoundingBox();
          const bb = f.boundingBox!;
          this.heights.set(k, Math.max(0.05, bb.max.y));
          this.radii.set(k, Math.max(0.02, (bb.max.x - bb.min.x + bb.max.z - bb.min.z) / 4));
          this.shadow.add(k, fa);
          for (const [ti, [map, geo]] of ([[this.full, f], [this.lod, l], [this.far, fa]] as const).entries()) {
            const m = new THREE.InstancedMesh(geo, this.mats[k === 'ladin' ? 1 : 0], TIER_CAP[ti]);
            m.count = 0;
            m.visible = false;
            m.frustumCulled = false;
            m.castShadow = false;
            m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(TIER_CAP[ti] * 3), 3);
            map.set(k, m);
            this.group.add(m);
          }
        }
        this.dirty = true;
      } catch (e) {
        console.warn('yapraklı ağaçlar', e);
      }
    })();
    return this.loading;
  }

  /** scenery.ts yakın halkasından: treeRadius içindeki yapraklı ağaçlar. Tür konumdan türer (her seferinde aynı). */
  setTrees(list: LeafTree[]): void {
    this.trees = [];
    for (const t of list) {
      const r = hash(t.x, t.z, 21);
      const kind: Kind = t.conifer ? 'ladin' : r < 0.4 ? 'mese' : r < 0.75 ? 'ihlamur' : 'karaagac';
      const h = this.heights.get(kind) ?? 1;
      const ref = t.conifer ? REF_C : REF;
      const color = new THREE.Color(t.r / ref.r, t.g / ref.g, t.b / ref.b);
      const scale = (t.height * HEIGHT_K[kind]) / h;
      let wide = scale;
      if (t.radius !== undefined) {
        wide = Math.min(scale * 1.6, t.radius / (this.radii.get(kind) ?? 1));
        color.multiplyScalar(t.conifer ? GROUND_TONE * 1.7 : GROUND_TONE);
      }
      this.trees.push({ kind, x: t.x, y: groundLevel(t.x, t.z) - 0.1, z: t.z, yaw: t.yaw, scale, wide, color });
    }
    this.dirty = true;
  }

  /** Her kare: kamera yeterince kayınca örnekler tam/seyrek/sade olarak yeniden dağıtılır. */
  update(cam: THREE.Vector3): void {
    if (!this.active) return;
    leafSeason(winterOn());
    const mul = this.mul;
    if (mul !== this.lastMul) {
      this.lastMul = mul;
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
    // Tam model en çok ~1,6 kat uzağa (Çok uzak ayarında yüzlerce 20 bin üçgenlik ağaç olmasın)
    let fullR = FULL_R[this.level] * Math.sqrt(Math.min(mul, 2.5));
    let lodR = LOD_R[this.level] * Math.sqrt(mul);
    const dist = this.trees.map((t) => Math.hypot(t.x - cam.x, t.y - cam.y, t.z - cam.z));
    if (dist.length > FULL_N[this.level]) {
      const near = dist.filter((d) => d < lodR).sort((a, b) => a - b);
      fullR = Math.min(fullR, near[FULL_N[this.level]] ?? Infinity);
      lodR = Math.min(lodR, near[LOD_N[this.level]] ?? Infinity);
    }
    for (const [i, t] of this.trees.entries()) {
      const d = dist[i];
      const mesh = (d < fullR ? this.full : d < lodR ? this.lod : this.far).get(t.kind);
      if (!mesh) continue;
      const c = counts.get(mesh) ?? 0;
      if (c >= mesh.instanceMatrix.count) continue;
      _p.set(t.x, t.y, t.z);
      _q.setFromAxisAngle(UP, t.yaw);
      _s.set(t.wide, t.scale, t.wide);
      mesh.setMatrixAt(c, _m.compose(_p, _q, _s));
      mesh.setColorAt(c, t.color);
      counts.set(mesh, c + 1);
      if (d < this.lastShadowR) this.shadow.put(t.kind, _m);
    }
    for (const m of [...this.full.values(), ...this.lod.values(), ...this.far.values()]) {
      m.count = counts.get(m) ?? 0;
      m.visible = m.count > 0;
      if (!m.count) continue;
      m.instanceMatrix.needsUpdate = true;
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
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
    for (const m of this.mats) m.dispose();
    this.shadow.dispose();
  }
}
