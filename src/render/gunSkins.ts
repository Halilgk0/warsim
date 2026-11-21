// Uçaksavar toplarının Blender dokuları (2026-11-20; araçlar tools/blender/top_al.mjs ve top.py): oyunun kendi geometrisi
// UV açılıp dokulanır (boya aşınması, kir, yuvarlanmış kenar normali, ortam gölgesi). Yalnız ayrıntılı modelde (Orta ve
// Yüksek kalite, hangar vitrini); Düşükte kodla boyanmış model. Dosyalar public/top: <top>.glb (Draco; base, yaw, pitch,
// recoil parçaları kendi grup ekseninde), _albedo/_normal/_aos.webp. Silah ilk kez çizilince yüklenir (uçaklar gibi).
import type * as THREE from 'three';
import type { AAWeaponId } from '../sim/structures/aaWeapons';
import { BakedSkins } from './bakedSkins';

const GUNS = new BakedSkins<AAWeaponId>('top', 'top modeli');

/** Yüklenmiş top dokularının sürümü: artınca bataryalar toplarını yeniden kurar. */
export function gunSkinStamp(): number {
  return GUNS.stamp;
}

/** Topun Blender modeli hazır mı; değilse yüklemeyi başlatır (hazır olana dek kodla boyanmış model çizilir). */
export function requestGunSkin(w: AAWeaponId): boolean {
  return GUNS.request(w);
}

/** Topun Blender modeli yüklenene dek bekle (hangar vitrini, görsel araçları). */
export function ensureGunSkin(w: AAWeaponId): Promise<void> {
  return GUNS.ensure(w);
}

/** Bütün topların Blender modelleri (ansiklopedi ve üretim görselleri). */
export async function loadAllGunSkins(): Promise<void> {
  const { AA_WEAPONS } = await import('../sim/structures/aaWeapons');
  await Promise.all((Object.keys(AA_WEAPONS) as AAWeaponId[]).map(ensureGunSkin));
}

/** Yüklüyse topun dokulu parçaları ve yapının malzemesinden türeyen dokulu malzeme. */
export function bakedGun(w: AAWeaponId, src: THREE.Material): { geos: Map<string, THREE.BufferGeometry>; mat: THREE.Material } | null {
  return GUNS.baked(w, src);
}
