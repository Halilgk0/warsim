// Radar sistemlerinin Blender dokuları (araçlar tools/blender/radar_al.mjs ve top.py): oyunun kodla kurulan modeli
// (radarModels.ts) UV açılıp dokulanır. Yalnız ayrıntılı modelde (Orta ve Yüksek kalite, inşaat bitince). Dosyalar
// public/radar: <sistem>.glb (Draco; base sabit taban, head dönen anten), _albedo/_normal/_aos.webp. Zemindeki sığınak,
// jeneratör ve çit ortak yapı yüzeyinde kalır.
import * as THREE from 'three';
import type { RadarSetId } from '../sim/structures/radarSets';
import { BakedSkins } from './bakedSkins';
import { archMaterial } from './arch';
import { radarRig, type RadarRig } from './radarModels';

const RADARS = new BakedSkins<RadarSetId>('radar', 'radar modeli');

export function radarSkinStamp(): number {
  return RADARS.stamp;
}

export function requestRadarSkin(id: RadarSetId): boolean {
  return RADARS.request(id);
}

export function ensureRadarSkin(id: RadarSetId): Promise<void> {
  return RADARS.ensure(id);
}

export function bakedRadar(id: RadarSetId, src: THREE.Material): { geos: Map<string, THREE.BufferGeometry>; mat: THREE.Material } | null {
  return RADARS.baked(id, src);
}

/**
 * Radarın taban ve dönen başı: Blender dokulu (yüklüyse ve `baked`) ya da kodla boyanmış. Baş yerel +Z'ye bakar, `head`
 * dönme ekseninde. Zemindeki binalar (rig.grounds) ayrı: yapı görünümü kendisi ekler.
 */
export function radarParts(id: RadarSetId, rig: RadarRig, mat: THREE.Material, baked: boolean): { group: THREE.Group; head: THREE.Group | null } {
  const group = new THREE.Group();
  const sk = baked ? bakedRadar(id, mat) : null;
  const base = sk?.geos.get('base');
  if (sk && base) group.add(new THREE.Mesh(base, sk.mat));
  else rig.base.build(group, mat);
  let head: THREE.Group | null = null;
  if (rig.head) {
    head = new THREE.Group();
    head.position.y = rig.headY;
    const hg = sk?.geos.get('head');
    if (sk && hg) head.add(new THREE.Mesh(hg, sk.mat));
    else rig.head.build(head, mat);
    group.add(head);
  }
  return { group, head };
}

/**
 * Sahneden bağımsız radar modeli (ansiklopedi görselleri): kendi yapı malzemesiyle, yalnız radarın kendisi. Zemindeki
 * binalar ve araçlar (rig.grounds) yok: kadrajı bozuyorlardı.
 */
export function buildRadarModel(id: RadarSetId, code = false): { group: THREE.Group; head: THREE.Group | null } {
  return radarParts(id, radarRig(id), archMaterial(), !code);
}
