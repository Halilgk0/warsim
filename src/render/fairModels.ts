// Kış panayırının Blender modelleri (2026-12-18; tools/blender/panayir.py): yılbaşı ağacı, tezgâhlar ve tenteleri, şeker çubuğu
// direkler, giriş takı, kardan adamlar, hediyeler, banklar, ateş varilleri, atlıkarınca, dönme dolap ve gişe. Oyunun ölçüleriyle
// Blender'da kurulup tek atlasta dokulanır (ahşap damarı, boya aşınması, kumaş, iğne yaprak, üst yüzlerde kar, ortam gölgesi);
// ampuller, fener camları ve ateş dokunun _aos B kanalında: gece parlar (arch.ts archBakedMaterial glow). Yalnız Orta ve Yüksek
// kalitede; Düşükte ve model inene dek kodla kurulan süsler (winterFair.ts). Dosyalar public/panayir: panayir.glb (Draco; <parça>
// ve uzak görünüşü <parça>-lod), panayir_albedo/_normal/_aos.webp, panayir.json (ağacın ampul yerleri). Panayır ilk kez
// yaklaşınca bir kez yüklenir.
import * as THREE from 'three';
import { archBakedMaterial } from './arch';
import { bakedTexture, gltf } from './models';

/** Ağacın ampulü: ağacın tabanına göre yer ve renk sırası (0 kırmızı, 1 yeşil, 2 sarı, 3 mavi). */
export type FairBulb = [number, number, number, number];

interface Pack {
  geos: Map<string, THREE.BufferGeometry>;
  maps: { albedo: THREE.Texture; normal: THREE.Texture; ao: THREE.Texture };
  bulbs: FairBulb[];
}

let pack: Pack | null = null;
let loading: Promise<void> | null = null;

/** Panayır modelleri hazır mı; değilse yüklemeyi başlatır (hazır olana dek kodla kurulanlar çizilir). */
export function requestFair(): boolean {
  if (pack) return true;
  loading ??= load().catch((e) => console.warn('panayır modelleri', e));
  return false;
}

async function load(): Promise<void> {
  const loader = await gltf();
  const base = import.meta.env.BASE_URL;
  const [g, albedo, normal, ao, extra] = await Promise.all([
    loader.loadAsync(`${base}panayir/panayir.glb`),
    // Dokular ekran kartına gitmiş olarak döner (models.ts bakedTexture); telefonda yarı boy
    bakedTexture('panayir/panayir_albedo.webp', true, true), bakedTexture('panayir/panayir_normal.webp', false, true),
    bakedTexture('panayir/panayir_aos.webp', false, true),
    fetch(`${base}panayir/panayir.json`).then((r) => r.json() as Promise<{ agac_isik?: FairBulb[] }>),
  ]);
  const geos = new Map<string, THREE.BufferGeometry>();
  g.scene.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.geometry.computeBoundingSphere();
    geos.set(m.name.replace(/[.]\d+$/, ''), m.geometry);
  });
  pack = { geos, maps: { albedo, normal, ao }, bulbs: extra.agac_isik ?? [] };
}

/** Ampul, fener camı ve ateşin gece parlaklığı (dokunun B kanalıyla; gündüz de biraz). */
const GLOW = 1.4;

/** Yapı malzemesi başına (hasar değeri üsse özgü) dokulu malzeme. */
const mats = new WeakMap<THREE.Material, THREE.Material>();

/** Yüklüyse panayırın ağları, ağacın ampulleri ve üssün malzemesinden türeyen dokulu malzeme (kar dokuda: malzeme kar eklemez). */
export function bakedFair(src: THREE.Material): { geos: Map<string, THREE.BufferGeometry>; mat: THREE.Material; bulbs: FairBulb[] } | null {
  if (!pack) return null;
  let m = mats.get(src);
  if (!m) mats.set(src, (m = archBakedMaterial(src, pack.maps, 0, GLOW)));
  return { geos: pack.geos, mat: m, bulbs: pack.bulbs };
}
