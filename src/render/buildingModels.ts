// Hava üssü yapılarının Blender modelleri (2026-12-18, erken erişim). Oyunun ölçüleriyle Blender'da kurulup dokulanır (sıva,
// yağmur izi, beton, keçe, tuğla örgüsü, kiremit, bindirme tahta, sac levha, pas, perdeli camlar, ortam gölgesi). Camlar göğü
// yansıtır, gece bir kısmı yanar (arch.ts archBakedMaterial pencere kipi: _aos G ve B kanalı). Kışın her yapının ayrı kar örtüsü
// (`<ad>_kar`). Yalnız Orta ve Yüksek kalitede, üssün inşaatı bitince; Düşükte ve model inene dek kodla kurulan yapılar
// (structures.ts). İki doku takımı (public/yapi, `<takım>.glb` Draco + `_albedo/_normal/_aos.webp`):
// - kule (tools/blender/kule.py): harekât kulesi (watch office);
// - us (tools/blender/us.py, 2026-12-19): itfaiye (hortum kulesiyle), baraka (kisla, üste dört tane) ve su kulesi.
// İlk üs görününce ikisi birlikte bir kez yüklenir.
import * as THREE from 'three';
import { archBakedMaterial, archView } from './arch';
import { bakedTexture, gltf } from './models';

/** Doku takımları: her biri kendi glb'si ve dokularıyla. */
const SETS = ['kule', 'us'];

interface Maps {
  albedo: THREE.Texture;
  normal: THREE.Texture;
  ao: THREE.Texture;
}

interface Pack {
  geos: Map<string, THREE.BufferGeometry>;
  /** Ağın takımı (SETS sırası): malzemesi o takımın dokularıyla. */
  setOf: Map<string, number>;
  maps: Maps[];
}

let pack: Pack | null = null;
let loading: Promise<void> | null = null;
let version = 0;

/** Yüklenmiş yapı modellerinin sürümü: artınca üsler modellerini yeniden kurar. */
export function buildingStamp(): number {
  return version;
}

/** Yapı modelleri hazır mı; değilse yüklemeyi başlatır (hazır olana dek kodla kurulanlar çizilir). */
export function requestBuildings(): boolean {
  if (pack) return true;
  loading ??= load().catch((e) => console.warn('yapı modelleri', e));
  return false;
}

async function load(): Promise<void> {
  const loader = await gltf();
  const sets = await Promise.all(
    SETS.map((s) =>
      Promise.all([
        loader.loadAsync(`${import.meta.env.BASE_URL}yapi/${s}.glb`),
        // Dokular ekran kartına gitmiş olarak döner (models.ts bakedTexture); telefonda yarı boy
        bakedTexture(`yapi/${s}_albedo.webp`, true, true), bakedTexture(`yapi/${s}_normal.webp`, false, true), bakedTexture(`yapi/${s}_aos.webp`, false, true),
      ]),
    ),
  );
  const geos = new Map<string, THREE.BufferGeometry>();
  const setOf = new Map<string, number>();
  const maps: Maps[] = [];
  sets.forEach(([g, albedo, normal, ao], i) => {
    maps.push({ albedo, normal, ao });
    g.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      m.geometry.computeBoundingSphere();
      const name = m.name.replace(/[.]\d+$/, '');
      geos.set(name, m.geometry);
      setOf.set(name, i);
    });
  });
  pack = { geos, setOf, maps };
  version++;
}

/** Yapı malzemesi başına (hasar değeri üsse özgü) takım başına dokulu malzeme: kar dokuda (malzeme kar eklemez), camlar pencere kipinde. */
const mats = new WeakMap<THREE.Material, THREE.Material[]>();

/** Yüklü yapı ağları ve her ağın malzemesi. */
export interface BakedBuildings {
  geos: Map<string, THREE.BufferGeometry>;
  mat(name: string): THREE.Material;
}

/** Yüklüyse yapıların ağları ve üssün malzemesinden türeyen dokulu malzemeler. */
export function bakedBuildings(src: THREE.Material): BakedBuildings | null {
  const p = pack;
  if (!p) return null;
  let ms = mats.get(src);
  if (!ms) mats.set(src, (ms = p.maps.map((m) => archBakedMaterial(src, m, 0, 0, true))));
  const list = ms;
  return { geos: p.geos, mat: (name) => list[p.setOf.get(name) ?? 0] };
}

/**
 * Ekranda metre başına bundan çok CSS pikseli düşen yapı yakın görünüşle çizilir (uzak görünüşte korkuluk, kayıtlar, borular
 * yok); dönüşte %15 pay, sınırda gidip gelmesin. Panayırla aynı (winterFair.ts NEAR_PPM).
 */
const NEAR_PPM = 3;

/** Bir yapının modeli (üssün yerel ekseninde): yakın ve uzak görünüş, kışın kar örtüsü (`<ad>_kar`). */
export class BuildingModel {
  readonly group = new THREE.Group();
  private readonly near = new THREE.Group();
  private readonly far = new THREE.Group();
  private isNear = true;
  private readonly at = new THREE.Vector3();

  constructor(lib: BakedBuildings, name: string, winter: boolean, x: number, z: number, ry = 0) {
    const names = winter ? [name, `${name}_kar`] : [name];
    for (const n of names) {
      const g = lib.geos.get(n);
      if (!g) continue;
      const m = lib.mat(n);
      this.near.add(new THREE.Mesh(g, m));
      this.far.add(new THREE.Mesh(lib.geos.get(`${n}-lod`) ?? g, m));
    }
    this.far.visible = false;
    this.group.add(this.near, this.far);
    this.group.position.set(x, 0, z);
    this.group.rotation.y = ry;
  }

  /** Her kare: kameraya uzaklığa göre yakın ya da uzak görünüş. */
  update(): void {
    this.group.getWorldPosition(this.at);
    const ppm = archView.pxPerM / Math.max(1, this.at.distanceTo(archView.cam) - 12);
    const near = ppm > (this.isNear ? NEAR_PPM * 0.85 : NEAR_PPM);
    if (near === this.isNear) return;
    this.isNear = near;
    this.near.visible = near;
    this.far.visible = !near;
  }
}
