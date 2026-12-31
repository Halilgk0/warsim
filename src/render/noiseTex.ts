// Gürültü dokusu (2026-12-13): gölgelendiricilerin rastgele değerleri hazır bir görüntüde (256 × 256, iki kanal). Değer gürültüsü
// piksel başına 4–8 sinüslü karma yerine tek doku okuması: ekran kartı komşu hücreleri kendi süzgeciyle karıştırır. Yapılarda
// piksel başına 7–12, çölde 15–40 gürültü var; telefonda karenin en pahalı işi buydu (üs görünüşünde yapıların yükü dörtte
// birine indi).
//
// İkinci kanal bir üst katmandır: üç boyutlu gürültüde katman z'nin hücresi (x, y) + z · (37, 17) konumundadır; aynı noktadan
// iki katman birden okunur. Desen 256 hücrede bir yinelenir.

import * as THREE from 'three';
import { mulberry32 } from '../core/math';

const S = 256;

/** Dokunun birinci kanalı (noiseAt aynı deseni işlemcide okur). */
const cells = (() => {
  const rng = mulberry32(4711);
  return Uint8Array.from({ length: S * S }, () => Math.floor(rng() * 256));
})();

function build(): THREE.DataTexture {
  const v = cells;
  const d = new Uint8Array(S * S * 2);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      d[(y * S + x) * 2] = v[y * S + x];
      d[(y * S + x) * 2 + 1] = v[((y + 17) % S) * S + ((x + 37) % S)];
    }
  }
  const t = new THREE.DataTexture(d, S, S, THREE.RGFormat, THREE.UnsignedByteType, THREE.UVMapping, THREE.RepeatWrapping, THREE.RepeatWrapping, THREE.LinearFilter, THREE.LinearFilter);
  t.needsUpdate = true;
  return t;
}

/** Malzemenin değerlerine eklenir (NOISE2 ve NOISE3 bunu okur). */
export const noiseU = { noiseTex: { value: build() } };

/** Aynı desenin işlemcideki değeri (0..1): x, y hücre cinsinden; gölgelendiricideki iki boyutlu okumayla aynı sonuç. */
export function noiseAt(x: number, y: number): number {
  const i = Math.floor(x);
  const j = Math.floor(y);
  const fx = x - i;
  const fy = y - j;
  const u = fx * fx * (3 - 2 * fx);
  const w = fy * fy * (3 - 2 * fy);
  const at = (a: number, b: number) => cells[(((b % S) + S) % S) * S + (((a % S) + S) % S)];
  const p = at(i, j);
  const q = at(i, j + 1);
  const a = p + (at(i + 1, j) - p) * u;
  const b = q + (at(i + 1, j + 1) - q) * u;
  return (a + (b - a) * w) / 255;
}

/** aNoise: üç boyutlu değer gürültüsü (0..1); p hücre cinsinden. */
export const NOISE3 = /* glsl */ `
  uniform sampler2D noiseTex;
  float aNoise( vec3 p ) {
    vec3 i = floor( p );
    vec3 f = p - i;
    f = f * f * ( 3.0 - 2.0 * f );
    i = mod( i, 256.0 );
    vec2 v = textureLod( noiseTex, ( i.xy + vec2( 37.0, 17.0 ) * i.z + f.xy + 0.5 ) / 256.0, 0.0 ).rg;
    return mix( v.x, v.y, f.z );
  }
`;

/**
 * tNoise: yerdeki değer gürültüsü (0..1). wp dünya konumu (m), k: 8.192 m'de kaç hücre. tNoise2 aynı yerde birbirinden
 * bağımsız iki değer verir (bükme için).
 */
export const NOISE2 = /* glsl */ `
  uniform sampler2D noiseTex;
  vec2 tNoise2( vec2 wp, float k ) {
    vec2 p = wp * ( k / 8192.0 );
    vec2 i = floor( p );
    vec2 f = p - i;
    f = f * f * ( 3.0 - 2.0 * f );
    return textureLod( noiseTex, ( mod( i, 256.0 ) + f + 0.5 ) / 256.0, 0.0 ).rg;
  }
  float tNoise( vec2 wp, float k ) { return tNoise2( wp, k ).x; }
`;
