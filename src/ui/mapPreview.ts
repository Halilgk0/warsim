// Harita önizlemesi: haritanın doğal yükseklik fonksiyonundan küçük bir resim (arazi üretmeden). Oyunun haritalarınınki hazır dosya
// (2026-12-31: telefonda ana menüyü yarım saniye geciktiriyordu).

import type { MapDef } from '../sim/maps';
import { TERRAIN_CELL, TERRAIN_N, TERRAIN_W, heights, terrainMap } from '../sim/terrain';
import { color, desertColor, mapPixels } from './mapColors';

const cache = new Map<string, string>();

let terrCache: { key: string; url: string } | null = null;

/** Yüklü haritanın gölgeli resmi hazırsa (yoksa null; üretmez). */
export function terrainImageCached(): string | null {
  return terrCache && terrCache.key.startsWith(`${terrainMap.key}:`) ? terrCache.url : null;
}

/**
 * Yüklü haritanın tepe gölgeli resmi (2026-11-25, görev planlayıcının yakınlaştırılabilen devriye haritası): oyunun kendi arazi
 * ızgarasından (önizleme işlevinden değil: yapı düzlükleri dahil), ışık kuzeybatıdan. Harita başına bir kez, JPEG data URL.
 */
export function terrainImage(desert: boolean, px = 1024): string {
  const key = `${terrainMap.key}:${px}`;
  if (terrCache?.key === key) return terrCache.url;
  const c = document.createElement('canvas');
  c.width = px;
  c.height = px;
  const ctx = c.getContext('2d')!;
  const img = ctx.createImageData(px, px);
  const N = TERRAIN_N;
  const at = (i: number, j: number) => heights[Math.min(N, Math.max(0, j)) * TERRAIN_W + Math.min(N, Math.max(0, i))];
  const step = N / px;
  const s = Math.max(1, Math.round(step));
  const run = 2 * s * TERRAIN_CELL;
  for (let j = 0; j < px; j++) {
    const gj = Math.floor((j + 0.5) * step);
    for (let i = 0; i < px; i++) {
      const gi = Math.floor((i + 0.5) * step);
      const h = at(gi, gj);
      const [r, g, b] = desert ? desertColor(h) : color(h);
      // Eğim gölgesi: yüzü batıya ve kuzeye dönük yamaç aydınlık (deniz düz)
      const k = h < 0 ? 1 : Math.min(1.2, Math.max(0.68, 0.94 + ((at(gi + s, gj) - at(gi - s, gj)) / run + (at(gi, gj + s) - at(gi, gj - s)) / run) * 1.4));
      const o = (j * px + i) * 4;
      img.data[o] = Math.min(255, r * k);
      img.data[o + 1] = Math.min(255, g * k);
      img.data[o + 2] = Math.min(255, b * k);
      img.data[o + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const url = c.toDataURL('image/jpeg', 0.88);
  terrCache = { key, url };
  return url;
}

/** Hazır resimler (240 px; tools/uretim/harita.mjs): menü onları hesaplamaz. Yeni haritada araç yeniden çalıştırılır. */
const READY = import.meta.glob<string>('./harita/*.webp', { eager: true, query: '?inline', import: 'default' });

/** Haritanın küçük resmi (data URL). Hazır resmi olmayan harita o an çizilir (birkaç ms). */
export function mapPreview(def: MapDef): string {
  const hit = READY[`./harita/${def.id}.webp`] ?? cache.get(def.id);
  if (hit) return hit;
  const c = document.createElement('canvas');
  const px = 150;
  c.width = px;
  c.height = px;
  c.getContext('2d')!.putImageData(new ImageData(mapPixels(def, px), px, px), 0, 0);
  const url = c.toDataURL();
  cache.set(def.id, url);
  return url;
}
