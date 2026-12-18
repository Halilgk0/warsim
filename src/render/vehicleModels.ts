// Hava üssü araçlarının Blender modelleri (2026-12-18; tools/blender/arac.py): yakıt tankeri, uçak çekicisi, ambulans, kamyon,
// kar küreme kamyonu, akü arabası. Oyunun ölçüleriyle Blender'da kurulup dokulanır (boya aşınması, pas, kir, aks çevresinde
// çamur, panjur ve dikişler normal haritasında, ortam gölgesi); bütün araçlar tek atlasta. Yalnız Orta ve Yüksek kalitede, üssün
// inşaatı bitince; Düşükte ve model inene dek kodla kurulan araçlar (airfieldVehicles.ts). Dosyalar public/arac: arac.glb (Draco;
// <tür> ve uzak görünüşü <tür>-lod), arac_albedo/_normal/_aos.webp. İlk üs görününce bir kez yüklenir.
import * as THREE from 'three';
import type { VehicleKind, VehicleSpot } from './airfieldVehicles';
import { archBakedMaterial, archView } from './arch';
import { bakedTexture, gltf } from './models';

interface Pack {
  geos: Map<string, THREE.BufferGeometry>;
  maps: { albedo: THREE.Texture; normal: THREE.Texture; ao: THREE.Texture };
}

let pack: Pack | null = null;
let loading: Promise<void> | null = null;
let version = 0;

/** Yüklenmiş araç modellerinin sürümü: artınca üsler araçlarını yeniden kurar. */
export function vehicleStamp(): number {
  return version;
}

/** Araç modelleri hazır mı; değilse yüklemeyi başlatır (hazır olana dek kodla kurulanlar çizilir). */
export function requestVehicles(): boolean {
  if (pack) return true;
  loading ??= load().catch((e) => console.warn('araç modelleri', e));
  return false;
}

async function load(): Promise<void> {
  const loader = await gltf();
  const [g, albedo, normal, ao] = await Promise.all([
    loader.loadAsync(`${import.meta.env.BASE_URL}arac/arac.glb`),
    // Dokular ekran kartına gitmiş olarak döner (models.ts bakedTexture); telefonda yarı boy
    bakedTexture('arac/arac_albedo.webp', true, true), bakedTexture('arac/arac_normal.webp', false, true), bakedTexture('arac/arac_aos.webp', false, true),
  ]);
  const geos = new Map<string, THREE.BufferGeometry>();
  g.scene.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.geometry.computeBoundingSphere();
    geos.set(m.name.replace(/[._]\d+$/, ''), m.geometry);
  });
  pack = { geos, maps: { albedo, normal, ao } };
  version++;
}

/**
 * Kışın açıktaki aracın üst yüzlerindeki karın en çoğu (toplar 0,5: nöbette temizlenir). Araç hangarındakiler kar tutmaz.
 */
export const VEHICLE_SNOW = 0.85;

/** Yapı malzemesi başına (hasar değeri üsse özgü) açıktaki ve hangardaki araçların malzemesi. */
const mats = new WeakMap<THREE.Material, { mat: THREE.Material; dry: THREE.Material }>();

/** Yüklüyse araçların ağları ve üssün malzemesinden türeyen dokulu malzemeler (dry: kar tutmaz, araç hangarında). */
export function bakedVehicles(src: THREE.Material): { geos: Map<string, THREE.BufferGeometry>; mat: THREE.Material; dry: THREE.Material } | null {
  if (!pack) return null;
  let m = mats.get(src);
  if (!m) mats.set(src, (m = { mat: archBakedMaterial(src, pack.maps, VEHICLE_SNOW), dry: archBakedMaterial(src, pack.maps, 0) }));
  return { geos: pack.geos, ...m };
}

/**
 * Ekrandaki yarıçapı bundan büyük araç yakın modelle çizilir (CSS px; uçaklar 45: aracın küçük parçaları uzak görünüşte de
 * duruyor), bundan küçüğü hiç çizilmez. Dönüşte %15 pay: sınırda gidip gelmesin.
 */
const NEAR_PX = 30;
const HIDE_PX = 0.6;
/** Yakın/uzak seçimi bu kadar saniyede bir (araçlar yerinden oynamaz; kamera kayarken yetişir). */
const EVERY = 0.25;

interface Slot {
  near: THREE.InstancedMesh;
  far: THREE.InstancedMesh;
  /** Araçların yerel konum matrisleri, dünya konumları ve son seçim (0 gizli, 1 uzak, 2 yakın). */
  mats: THREE.Matrix4[];
  world: THREE.Vector3[];
  state: Uint8Array;
  radius: number;
}

/** Bir üssün araçları: tür ve yer (açık / hangar) başına yakın ve uzak görünüş için birer örnekli ağ. */
export class VehicleFleet {
  readonly group = new THREE.Group();
  private readonly slots: Slot[] = [];
  private placed = false;
  private last = -Infinity;

  constructor(spots: VehicleSpot[], geos: Map<string, THREE.BufferGeometry>, mat: THREE.Material, dry: THREE.Material) {
    const by = new Map<string, VehicleSpot[]>();
    for (const s of spots) {
      if (!geos.has(s.kind)) continue;
      const k = `${s.kind}${s.covered ? '+' : ''}`;
      const list = by.get(k);
      if (list) list.push(s);
      else by.set(k, [s]);
    }
    for (const list of by.values()) {
      const kind: VehicleKind = list[0].kind;
      const full = geos.get(kind)!;
      const lod = geos.get(`${kind}-lod`) ?? full;
      const m = list[0].covered ? dry : mat;
      const ms = list.map((s) => new THREE.Matrix4().makeRotationY(s.ry).setPosition(s.x, s.y, s.z));
      // Görüş kesimi için bütün araçları kapsayan küre (örnek sayısı değişse de geçerli)
      const sphere = new THREE.Box3().setFromPoints(list.map((s) => new THREE.Vector3(s.x, s.y, s.z))).getBoundingSphere(new THREE.Sphere());
      sphere.radius += full.boundingSphere!.radius + full.boundingSphere!.center.length();
      const make = (geo: THREE.BufferGeometry): THREE.InstancedMesh => {
        const im = new THREE.InstancedMesh(geo, m, list.length);
        im.count = 0;
        im.visible = false;
        im.boundingSphere = sphere.clone();
        im.name = `arac-${kind}`;
        this.group.add(im);
        return im;
      };
      this.slots.push({
        near: make(full), far: make(lod), mats: ms, world: list.map(() => new THREE.Vector3()),
        state: new Uint8Array(list.length).fill(255), radius: full.boundingSphere!.radius,
      });
    }
  }

  /** Her kare (StructureView.sync): çeyrek saniyede bir her araç için yakın, uzak ya da hiç. root: üssün grubu. */
  update(root: THREE.Object3D): void {
    const now = performance.now() / 1000;
    if (now - this.last < EVERY && this.placed) return;
    this.last = now;
    if (!this.placed) {
      this.placed = true;
      root.updateWorldMatrix(true, false);
      const v = new THREE.Vector3();
      for (const sl of this.slots) sl.mats.forEach((m, i) => sl.world[i].copy(v.setFromMatrixPosition(m).applyMatrix4(root.matrixWorld)));
    }
    const ppm = archView.pxPerM;
    for (const sl of this.slots) {
      let changed = false;
      for (let i = 0; i < sl.mats.length; i++) {
        const px = (sl.radius * ppm) / Math.max(1, sl.world[i].distanceTo(archView.cam));
        const was = sl.state[i];
        const st = px > (was === 2 ? NEAR_PX * 0.85 : NEAR_PX) ? 2 : px > (was === 0 ? HIDE_PX * 1.15 : HIDE_PX) ? 1 : 0;
        if (st !== was) {
          sl.state[i] = st;
          changed = true;
        }
      }
      if (!changed) continue;
      let n = 0;
      let f = 0;
      for (let i = 0; i < sl.mats.length; i++) {
        if (sl.state[i] === 2) sl.near.setMatrixAt(n++, sl.mats[i]);
        else if (sl.state[i] === 1) sl.far.setMatrixAt(f++, sl.mats[i]);
      }
      for (const [im, c] of [[sl.near, n], [sl.far, f]] as const) {
        im.count = c;
        im.visible = c > 0;
        im.instanceMatrix.needsUpdate = true;
      }
    }
  }

  dispose(): void {
    for (const sl of this.slots) {
      sl.near.dispose();
      sl.far.dispose();
    }
  }
}
