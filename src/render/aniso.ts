// Zemin dokularının yönlü süzmesi (anisotropy) kaliteye göre (2026-12-23): Ultra 16, öbürleri 4. Dokular kurulurken kaydolur;
// kalite değişince (gameRenderer.ts applyGraphics) yeni değerle yeniden yüklenir. Ayarlara bağlanmaz (harita işçisi de yükleyebilir).
import * as THREE from 'three';

const list: THREE.Texture[] = [];
let level = 4;

/** Dokuyu kaydeder ve şimdiki değeri verir. */
export function anisoTexture<T extends THREE.Texture>(t: T): T {
  t.anisotropy = level;
  list.push(t);
  return t;
}

/** Kayıtlı dokulara yeni değer (ekran kartının sınırını three.js kırpar). */
export function applyAniso(n: number): void {
  level = n;
  for (const t of list) {
    if (t.anisotropy === n) continue;
    t.anisotropy = n;
    t.needsUpdate = true;
  }
}
