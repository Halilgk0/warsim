// Araç resimlerinin duruşu ve kadrajı (üretim listesi ile ansiklopedi ortak kullanır): uzun namlusu ya da kamçı anteni yüzünden çerçevede küçük
// kalan araçta namlu daha az kalkar, `top` metrenin üstü (yalnız anten) kadraj ölçülürken sayılmaz ve üst kenardan taşar.
import * as THREE from 'three';
import type { AAWeaponId } from '../../src/sim/structures/aaWeapons';

const POSE: Partial<Record<AAWeaponId, { el: number; top: number }>> = {
  xm246: { el: 0.35, top: 4.1 },
  gepard: { el: 0.35, top: 4.1 },
};

/** Resimdeki namlu yükselişi (rad). */
export const poseEl = (id: AAWeaponId): number => POSE[id]?.el ?? 0.6;

/** Kadraj ölçülürken `draw` bu kırpmayla çizer: antenin yüksekliği sayılmaz. */
export function measured(r: THREE.WebGLRenderer, id: AAWeaponId | undefined, draw: () => void): void {
  const top = id ? POSE[id]?.top : undefined;
  if (top !== undefined) r.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, -1, 0), top)];
  draw();
  r.clippingPlanes = [];
}
