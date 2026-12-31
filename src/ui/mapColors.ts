// Haritanın küçük resminin renkleri (saf hesap): önizleme (mapPreview.ts) ve hazır resimlerin üretimi (tools/uretim/harita.mjs).

import { MAP_BASE } from '../sim/mapData';
import type { MapDef } from '../sim/maps';

/** Pastel harita renkleri (deniz, kumsal, ova, tepe, dağ, zirve). */
export function color(h: number): [number, number, number] {
  if (h < 0) {
    const k = Math.min(1, -h / 250);
    return [186 - 40 * k, 221 - 29 * k, 229 - 18 * k];
  }
  if (h < 25) return [238, 229, 203];
  if (h < 350) return [214 - (h / 350) * 18, 231 - (h / 350) * 11, 186 - (h / 350) * 20];
  if (h < 1100) {
    const k = (h - 350) / 750;
    return [196 + 4 * k, 220 - 24 * k, 166 + 2 * k];
  }
  const k = Math.min(1, (h - 1100) / 1500);
  return [200 + 41 * k, 196 + 43 * k, 168 + 66 * k];
}

/** Çöl haritası (Kanyonlar): kanyon dibi kızıl, plato devetüyü, yüksek plato açık. */
export function desertColor(h: number): [number, number, number] {
  if (h < 0) return [150, 196, 210];
  if (h < 300) return [176 + h * 0.06, 104 + h * 0.08, 72 + h * 0.06];
  const k = Math.min(1, (h - 300) / 900);
  return [214 - 6 * k, 168 + 8 * k, 120 + 18 * k];
}

/** Haritanın doğal yükseklik fonksiyonundan px × px resim (RGBA; arazi üretmeden). */
export function mapPixels(def: MapDef, px: number): Uint8ClampedArray {
  const out = new Uint8ClampedArray(px * px * 4);
  // Biçim her büyüklükte aynı: taban ölçekte çizilir
  const half = MAP_BASE / 2;
  for (let j = 0; j < px; j++) {
    for (let i = 0; i < px; i++) {
      const x = -half + ((i + 0.5) / px) * MAP_BASE;
      const z = -half + ((j + 0.5) / px) * MAP_BASE;
      const h = def.preview ? def.preview(x, z) : def.natural(x, z);
      const [r, g, b] = def.biome === 'desert' ? desertColor(h) : color(h);
      out.set([r, g, b, 255], (j * px + i) * 4);
    }
  }
  return out;
}
