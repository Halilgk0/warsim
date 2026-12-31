// Zemin ve yaprak dokusu: açılışta bir kez üretilen (pixels.ts grass) küçük (256 × 256), kenarları birbirine oturan görüntü. Arazi
// gölgelendiricisi iki ölçekte (16 m ve 128 m) okur, ağaç taçları bir kez: telefonda hesaplamalı gürültüden çok daha ucuz
// (2026-10-27 ölçümü: yordamsal arazi dokusu kare süresinin %30–60'ıydı, bu yüzden yalnız Yüksek kalitede açıktı).
// Renk çarpanıdır: ortalaması 0,5 (gölgelendiricide ×2 → 1), küçültülmüş düzeyleri nötre yaklaşır; uzakta hare olmaz.
// İçerik: birkaç ölçekte benek (çim öbekleri), kısa ot sapları (açık ve koyu çizgiler), hafif sarı-yeşil ton oynaması.

import * as THREE from 'three';
import { anisoTexture } from './aniso';
import { pixelTexture } from './pixelLoad';

let texture: THREE.DataTexture | null = null;

function build(name: 'grass' | 'nearGrass'): THREE.DataTexture {
  const t = pixelTexture(name, 256);
  anisoTexture(t);
  return t;
}

/** Ortak doku (ilk çağrıda üretilir). */
export function groundTexture(): THREE.DataTexture {
  texture ??= build('grass');
  return texture;
}

/** Gölgelendiricilere bağlanan ortak değer. */
export const groundU = { terrGrass: { value: groundTexture() } };

/** Boyanmış zeminin yakın ot dokusu: aynı saplar, büyük lekesiz (16 m'de bir tekrarlanan leke uzaktan nokta deseni oluyordu). */
export const nearGrassU = { terrNear: { value: null as THREE.Texture | null } };
export function nearGrass(): typeof nearGrassU {
  nearGrassU.terrNear.value ??= build('nearGrass');
  return nearGrassU;
}
