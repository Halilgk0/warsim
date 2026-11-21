// Blender'da dokulanmış oyun geometrisi kümeleri (toplar: gunSkins.ts, radarlar: radarSkins.ts). Bir küme bir klasördür:
// <klasör>/<kimlik>.glb (Draco; parçalar ada göre), _albedo/_normal/_aos.webp. Kimlik ilk kez çizilince yüklenir; o zamana
// dek kodla boyanmış model çizilir. Malzeme yapının malzemesinden türer (hasar değeri yapıya özgü: arch.ts archBakedMaterial).
import type * as THREE from 'three';
import { archBakedMaterial } from './arch';
import { bakedTexture, gltf } from './models';

interface Skin {
  geos: Map<string, THREE.BufferGeometry>;
  maps: { albedo: THREE.Texture; normal: THREE.Texture; ao: THREE.Texture };
}

export class BakedSkins<K extends string> {
  private readonly skins = new Map<K, Skin>();
  private readonly loads = new Map<K, Promise<void>>();
  private version = 0;
  /** Yapı malzemesi başına (hasar değeri yapıya özgü) kimlik başına bir dokulu malzeme. */
  private readonly mats = new WeakMap<THREE.Material, Map<K, THREE.Material>>();

  constructor(private readonly dir: string, private readonly label: string) {}

  /** Yüklenmiş dokuların sürümü: artınca kullanan yapılar modelini yeniden kurar. */
  get stamp(): number {
    return this.version;
  }

  /** Model hazır mı; değilse yüklemeyi başlatır. */
  request(k: K): boolean {
    if (this.skins.has(k)) return true;
    if (!this.loads.has(k)) this.loads.set(k, this.load(k).catch((e) => console.warn(this.label, k, e)));
    return false;
  }

  /** Yüklenene dek bekle (vitrin, görsel araçları). */
  async ensure(k: K): Promise<void> {
    if (!this.request(k)) await this.loads.get(k);
  }

  private async load(k: K): Promise<void> {
    const loader = await gltf();
    const d = this.dir;
    const [g, albedo, normal, ao] = await Promise.all([
      loader.loadAsync(`${import.meta.env.BASE_URL}${d}/${k}.glb`),
      bakedTexture(`${d}/${k}_albedo.webp`, true), bakedTexture(`${d}/${k}_normal.webp`, false), bakedTexture(`${d}/${k}_aos.webp`, false),
    ]);
    const geos = new Map<string, THREE.BufferGeometry>();
    g.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      geos.set((m.name || m.parent?.name || '').replace(/[^A-Za-z]/g, ''), m.geometry);
    });
    this.skins.set(k, { geos, maps: { albedo, normal, ao } });
    this.version++;
  }

  /** Yüklüyse dokulu parçalar ve yapının malzemesinden türeyen dokulu malzeme. */
  baked(k: K, src: THREE.Material): { geos: Map<string, THREE.BufferGeometry>; mat: THREE.Material } | null {
    const sk = this.skins.get(k);
    if (!sk) return null;
    let per = this.mats.get(src);
    if (!per) this.mats.set(src, (per = new Map()));
    let mat = per.get(k);
    if (!mat) per.set(k, (mat = archBakedMaterial(src, sk.maps)));
    return { geos: sk.geos, mat };
  }
}
