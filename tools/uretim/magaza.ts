// Günlük mağazanın bölme resimleri: hangar bölmesi (src/render/bay.ts) içinde uçak ve görünümü. magaza.mjs bu modülü sayfaya yükler.

import * as THREE from 'three';
import { BAY_SHOT, BAY_TINT, BAY_YAW, HangarBay } from '../../src/render/bay';
import { ensurePaint, ensureSkin } from '../../src/render/models';
import { SPECS } from '../../src/sim/aircraft/specs';
import { SKINS } from '../../src/skins';
import { LOOK_TABLE } from '../../src/net/looks';

/** 4:5 resim: tabla resmin enini doldurur, altta az zemin, üstte duvar ve gece penceresi. Geniş bölme üstten, dar bölme yanlardan kırpar
 *  (object-fit: cover). İki kat çizilip küçültülür. */
const W = 1280;
const H = W * BAY_SHOT.aspect;

let renderer: THREE.WebGLRenderer | null = null;
let bay: HangarBay | null = null;

export const names = (): string[] => Object.entries(LOOK_TABLE).flatMap(([s, [, ...k]]) => k.map((x) => `${s}:${x}`));

/** w, h, fit, dx: yalnız deneme (canlı vitrinin kadrajı gibi geniş çekim). */
export async function shot(name: string, w = W, h = H, fit = W, dx = 0): Promise<string> {
  const [spec, skin] = name.split(':');
  if (!renderer) {
    renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    bay = new HangarBay({ shadows: true, shadowSize: 4096 });
  }
  renderer.setSize(w, h, false);
  const look = SKINS[skin];
  await Promise.all([ensureSkin(SPECS[spec].model), look.paint ? ensurePaint(SPECS[spec].model, look.paint) : null]);
  bay!.show(SPECS[spec], look, BAY_TINT[look.rarity]);
  bay!.frame(w, h, fit, dx, w > h ? h * 0.04 : w * BAY_SHOT.down);
  // Ampuller: hepsinin yandığı bir an
  bay!.render(renderer, BAY_YAW, 0.4, h / 2);
  return renderer.domElement.toDataURL('image/png');
}
