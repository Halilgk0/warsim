// Uçaksavar toplarının Blender dokuları (2026-11-20; araçlar tools/blender/top_al.mjs ve top.py): oyunun kendi geometrisi
// UV açılıp dokulanır (boya aşınması, kir, yuvarlanmış kenar normali, ortam gölgesi). Yalnız ayrıntılı modelde (Orta ve
// Yüksek kalite, hangar vitrini); Düşükte kodla boyanmış model. Dosyalar public/top: <top>.glb (Draco; base, yaw, pitch,
// recoil parçaları kendi grup ekseninde), _albedo/_normal/_aos.webp. Silah ilk kez çizilince yüklenir (uçaklar gibi).
// 2026-12-19 yeni hat (tools/blender/toplar.py: Blender'da sıfırdan kurulan ayrıntılı model): dosyada 'muzzle' düğümü var. Beşik
// ekseni 'pitch' düğümünün yerinden, namlu ucu 'muzzle'dan okunur (kodla kurulan modelden farklı olabilir); her parçanın orta
// (-orta) ve uzak (-lod) görünüşü de dosyadadır (structures.ts ekrandaki boyuna göre seçer); _aos G kanalı parlaklık (metal kipi).
import type * as THREE from 'three';
import { AA_WEAPONS, type AAWeaponId } from '../sim/structures/aaWeapons';
import { AA_VEHICLE_GEO } from '../sim/structures/aaVehicleGeo';
import { archBakedMaterial } from './arch';
import { bakedTexture, gltf } from './models';

interface GunSkin {
  geos: Map<string, THREE.BufferGeometry>;
  maps: { albedo: THREE.Texture; normal: THREE.Texture; ao: THREE.Texture };
  /** Yeni hat: beşik ekseni (topun kökünde) ve namlu ucu (beşik ekseninde); eski dosyada yok. */
  pivot: THREE.Vector3 | null;
  tip: THREE.Vector3 | null;
  /** Yeni hat: _aos G kanalı parlaklık. */
  metal: boolean;
  /** Yeni hat: iki uçlu bağlantılar (denge silindirleri): A dönen kısımda, B beşikte (dinlenme duruşunda; parçalar la<i>, lb<i>). */
  links: { A: THREE.Vector3; B: THREE.Vector3 }[];
  /** Yeni hat: beşikle aynı açıyla dönen parçaların eksenleri (dönen kısımda; parçalar lp<i>). */
  pars: THREE.Vector3[];
  /** Çok namlulu araç: bütün namlu uçları (beşik eksenine göre; düğümler muzzle0…; yoksa boş, tek uç tip). */
  tips: THREE.Vector3[];
  /** Dönen kısımda kendi başına dönen antenlerin eksenleri (parçalar sp<i>) ve raydaki füzelerin sayısı (ms<i>, beşik ekseninde). */
  spins: THREE.Vector3[];
  stores: number;
}

/** Dokulu topun parçaları: yakın (anahtar parça adı), orta (+'orta') ve uzak (+'lod') görünüşler; yoksa yalnız yakın. */
export type BakedGun = {
  geos: Map<string, THREE.BufferGeometry>;
  mat: THREE.Material;
  pivot: THREE.Vector3 | null;
  tip: THREE.Vector3 | null;
  links: { A: THREE.Vector3; B: THREE.Vector3 }[];
  pars: THREE.Vector3[];
  tips: THREE.Vector3[];
  spins: THREE.Vector3[];
  stores: number;
};

/**
 * Başka bir aracın modelini kendi boyasıyla kullananlar (2026-12-25): Japon ordusunun ABD'den aldığı M16, M19A1 ve M42A1. Geometri,
 * normal haritası ve ortam gölgesi asıl aracın dosyasından gelir, yalnız boya (_albedo) kendi dosyası (tools/blender/toplar/_jgsdf.py).
 */
const SHARED_MODEL: Partial<Record<AAWeaponId, AAWeaponId>> = { m16j: 'm16', m19a1j: 'm19a1', m42j: 'm42' };

const skins = new Map<AAWeaponId, GunSkin>();
const loads = new Map<AAWeaponId, Promise<void>>();
let version = 0;

/** Yüklenmiş top dokularının sürümü: artınca bataryalar toplarını yeniden kurar. */
export function gunSkinStamp(): number {
  return version;
}

/** Topun Blender modeli hazır mı; değilse yüklemeyi başlatır (hazır olana dek kodla boyanmış model çizilir). */
export function requestGunSkin(w: AAWeaponId): boolean {
  if (skins.has(w)) return true;
  // Blender modeli henüz olmayan araç (ölçüsü aaVehicleGeo.ts'te yok) hep kodla kurulan modelle çizilir: dosya istenmez
  if (AA_WEAPONS[w].vehicle && !AA_VEHICLE_GEO[w]) return false;
  if (!loads.has(w)) loads.set(w, load(w).catch((e) => console.warn('top modeli', w, e)));
  return false;
}

/** Topun Blender modeli yüklenene dek bekle (hangar vitrini, görsel araçları). */
export async function ensureGunSkin(w: AAWeaponId): Promise<void> {
  if (!requestGunSkin(w)) await loads.get(w);
}

/** Bütün topların Blender modelleri (ansiklopedi ve üretim görselleri). */
export async function loadAllGunSkins(): Promise<void> {
  const { AA_WEAPONS } = await import('../sim/structures/aaWeapons');
  await Promise.all((Object.keys(AA_WEAPONS) as AAWeaponId[]).map(ensureGunSkin));
}

/** Geometri, normal haritası ve ortam gölgesi: dosya başına bir kez yüklenir (aynı modeli paylaşan araçlar ekran kartında da paylaşır). */
type GunBody = Omit<GunSkin, 'maps'> & { normal: THREE.Texture; ao: THREE.Texture };
const bodies = new Map<AAWeaponId, Promise<GunBody>>();

async function load(w: AAWeaponId): Promise<void> {
  const src = SHARED_MODEL[w] ?? w;
  let body = bodies.get(src);
  if (!body) bodies.set(src, (body = loadBody(src)));
  // Dokular ekran kartına gitmiş olarak döner (models.ts bakedTexture); telefonda yarı boy
  const [{ normal, ao, ...rest }, albedo] = await Promise.all([body, bakedTexture(`top/${w}_albedo.webp`, true, true)]);
  skins.set(w, { ...rest, maps: { albedo, normal, ao } });
  version++;
}

async function loadBody(src: AAWeaponId): Promise<GunBody> {
  const loader = await gltf();
  const [g, normal, ao] = await Promise.all([
    loader.loadAsync(`${import.meta.env.BASE_URL}top/${src}.glb`),
    bakedTexture(`top/${src}_normal.webp`, false, true), bakedTexture(`top/${src}_aos.webp`, false, true),
  ]);
  const geos = new Map<string, THREE.BufferGeometry>();
  g.scene.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    // Ad: parça (base, yaw, pitch, recoil, la0, lb0…) + görünüş ('orta', 'lod'); yükleyicinin eklediği _1 gibi ekler atılır
    geos.set((m.name || m.parent?.name || '').replace(/_\d+$/, '').replace(/[^A-Za-z0-9]/g, ''), m.geometry);
  });
  const muzzle = g.scene.getObjectByName('muzzle');
  const pitch = g.scene.getObjectByName('pitch');
  const pivot = muzzle && pitch ? pitch.position.clone() : null;
  const tip = muzzle && pivot ? muzzle.position.clone().sub(pivot) : null;
  const links: { A: THREE.Vector3; B: THREE.Vector3 }[] = [];
  for (let i = 0; ; i++) {
    const a = g.scene.getObjectByName(`la${i}`);
    const b = g.scene.getObjectByName(`lb${i}`);
    if (!a || !b) break;
    links.push({ A: a.position.clone(), B: b.position.clone() });
  }
  const pars: THREE.Vector3[] = [];
  for (let i = 0; ; i++) {
    const p = g.scene.getObjectByName(`lp${i}`);
    if (!p) break;
    pars.push(p.position.clone());
  }
  const tips: THREE.Vector3[] = [];
  for (let i = 0; pivot; i++) {
    const t = g.scene.getObjectByName(`muzzle${i}`);
    if (!t) break;
    tips.push(t.position.clone().sub(pivot));
  }
  const spins: THREE.Vector3[] = [];
  for (let i = 0; ; i++) {
    const p = g.scene.getObjectByName(`sp${i}`);
    if (!p) break;
    spins.push(p.position.clone());
  }
  let stores = 0;
  while (geos.has(`ms${stores}`)) stores++;
  return { geos, normal, ao, pivot, tip, metal: !!muzzle, links, pars, tips, spins, stores };
}

/** Yapı malzemesi başına (hasar değeri yapıya özgü) top başına bir dokulu malzeme. */
const mats = new WeakMap<THREE.Material, Map<AAWeaponId, THREE.Material>>();

/** Yüklüyse topun dokulu parçaları ve yapının malzemesinden türeyen dokulu malzeme. */
export function bakedGun(w: AAWeaponId, src: THREE.Material): BakedGun | null {
  const sk = skins.get(w);
  if (!sk) return null;
  let per = mats.get(src);
  if (!per) mats.set(src, (per = new Map()));
  let mat = per.get(w);
  if (!mat) per.set(w, (mat = archBakedMaterial(src, sk.maps, 0.5, 0, false, sk.metal)));
  return { geos: sk.geos, mat, pivot: sk.pivot, tip: sk.tip, links: sk.links, pars: sk.pars, tips: sk.tips, spins: sk.spins, stores: sk.stores };
}
