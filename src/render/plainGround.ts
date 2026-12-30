// Sade zemin (2026-12-30; oyuncu bildirimi: PowerVR GE8320'li telefonda ekran kartı zemini boyarken her seferinde çöküyordu, iş
// küçük parçalara bölünse de). glGuard.ts'in 2. düzeyinde zemin ekran kartında boyanmaz: arazi ızgarasının her köşesinin rengi ve
// normali burada, işlemcide hesaplanır, iki sıradan dokudan okunur. Gölgelendirici kısa: iki renk, bir normal, iki gürültü örneği.
// Dizi doku, dokuya çizim, köşede doku okuma yok; ağ da sıradan (groundMesh.ts simple). Uzaktan boyalı zemine yakın görünür,
// yakında ağaç gölgesi, çit ve ekin sıraları yoktur.

import * as THREE from 'three';
import { mulberry32, smoothstep } from '../core/math';
import { MAP_HALF, MAP_SIZE } from '../sim/mapData';
import { TERRAIN_CELL, TERRAIN_N, TERRAIN_W, heights } from '../sim/terrain';
import { linkAtmosphere } from './atmosphere';
import { linkCloudShadow } from './clouds';
import { coverData } from './groundFn';
import { noiseU, texRect } from './groundPaint';
import { nearGrass } from './groundTex';
import { snowMap } from './snow';

/** Çöl haritasının zemin rengi (terrain.ts desertColor; sRGB 0–255). */
export type DesertTone = (h: number, x: number, z: number, out: number[]) => void;

/** Dokuların eni (2'nin kuvveti: her sürücünün en iyi bildiği boy). Haritanın son köşe sırası (kenar) dışarıda kalır. */
const N = TERRAIN_N;

const U = {
  pgCol: { value: null as THREE.Texture | null },
  pgNrm: { value: null as THREE.Texture | null },
  /** x: haritanın boyu (m), y: dokuda yarım piksel, z: kış (0/1). */
  pgMap: { value: new THREE.Vector3(1, 0, 0) },
};

/** Döşenen yumuşak gürültü (256², 0..255): cells hücrelik kafes. Köşe başına yalnız bir dizi okuması. */
function tile(cells: number, seed: number): Uint8Array {
  const rng = mulberry32(seed);
  const l = Float32Array.from({ length: cells * cells }, () => rng());
  const out = new Uint8Array(65536);
  for (let j = 0; j < 256; j++) {
    const y = (j / 256) * cells;
    const b = Math.floor(y);
    const v = (y - b) ** 2 * (3 - 2 * (y - b));
    for (let i = 0; i < 256; i++) {
      const x = (i / 256) * cells;
      const a = Math.floor(x);
      const u = (x - a) ** 2 * (3 - 2 * (x - a));
      const p = l[b * cells + a];
      const q = l[b * cells + ((a + 1) % cells)];
      const r = l[((b + 1) % cells) * cells + a];
      const s = l[((b + 1) % cells) * cells + ((a + 1) % cells)];
      out[j * 256 + i] = 255 * (p + (q - p) * u + (r - p) * v + (p - q - r + s) * u * v);
    }
  }
  return out;
}

const toS = (v: number): number => 255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);
const mix = (a: number, b: number, k: number): number => a + (b - a) * k;

/** Suyun rengi derinliğe göre (0–120 m, yarım metrede bir; sRGB): groundPaint.ts'in deniz dibi. */
function waterTable(winter: boolean): Uint8Array {
  const t = new Uint8Array(241 * 3);
  for (let i = 0; i <= 240; i++) {
    const w = i / 2;
    let c = [0.45, 0.69, 0.61];
    const to = (d: number[], k: number) => { c = c.map((v, n) => mix(v, d[n], k)); };
    to([0.12, 0.4, 0.46], smoothstep(0.6, 9, w));
    to([0.045, 0.19, 0.31], smoothstep(9, 95, w));
    if (winter) {
      const l = c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11;
      to([l * 0.72, l * 0.98, l * 1.16], 0.62);
    }
    for (let n = 0; n < 3; n++) t[i * 3 + n] = toS(c[n]);
  }
  return t;
}

/** Ekin renkleri (yaz) ve karın altındaki tarlalar (kış). */
const CROPS = [[0xb8, 0xae, 0x74], [0x8f, 0xa3, 0x5e], [0xa3, 0x96, 0x6a], [0x7d, 0x96, 0x54], [0xc2, 0xb2, 0x7c], [0x96, 0x8a, 0x66]];

export class PlainGround {
  private readonly col = new Uint8Array(N * N * 4);
  private readonly nrm = new Uint8Array(N * N * 2);
  private readonly colTex: THREE.DataTexture;
  private readonly nrmTex: THREE.DataTexture;
  private readonly big = tile(24, 811);
  private readonly mid = tile(64, 1931);
  private water = waterTable(false);
  private winter = false;
  private desert: DesertTone | null = null;
  /** Çöl rengi her dördüncü köşede (513²): işlevi köşe başına çağırmak telefonda saniyeler sürerdi. */
  private tone: Uint8Array | null = null;
  private map = '';

  constructor(private readonly renderer: THREE.WebGLRenderer) {
    const make = (d: Uint8Array, f: THREE.PixelFormat): THREE.DataTexture => {
      const t = new THREE.DataTexture(d, N, N, f);
      t.magFilter = THREE.LinearFilter;
      t.minFilter = THREE.LinearMipmapLinearFilter;
      t.generateMipmaps = true;
      t.colorSpace = THREE.NoColorSpace;
      t.unpackAlignment = 1;
      return t;
    };
    U.pgCol.value = this.colTex = make(this.col, THREE.RGBAFormat);
    U.pgNrm.value = this.nrmTex = make(this.nrm, THREE.RGFormat);
  }

  /** Harita yüklendi ya da mevsim değişti: bütün köşeler. */
  load(map: string, winter: boolean, desert: DesertTone | null): void {
    this.map = map;
    this.winter = winter;
    this.desert = desert;
    this.water = waterTable(winter);
    this.tone = null;
    if (desert) {
      const n = TERRAIN_N / 4 + 1;
      this.tone = new Uint8Array(n * n * 3);
      const c = [0, 0, 0];
      for (let j = 0; j < n; j++) {
        for (let i = 0; i < n; i++) {
          desert(Math.max(2, heights[j * 4 * TERRAIN_W + i * 4]), -MAP_HALF + i * 4 * TERRAIN_CELL, -MAP_HALF + j * 4 * TERRAIN_CELL, c);
          for (let k = 0; k < 3; k++) this.tone[(j * n + i) * 3 + k] = Math.min(255, c[k]);
        }
      }
    }
    U.pgMap.value.set(MAP_SIZE, 0.5 / N, winter ? 1 : 0);
    this.fill(0, 0, N - 1, N - 1);
    this.colTex.needsUpdate = true;
    this.nrmTex.needsUpdate = true;
  }

  season(winter: boolean): void {
    if (this.map && winter !== this.winter) this.load(this.map, winter, this.desert);
  }

  /** Yapı, yol ya da arazi değişti (m): yalnız o yerin köşeleri. */
  touch(x0: number, z0: number, x1: number, z1: number): void {
    const c = (v: number) => Math.min(N - 1, Math.max(0, v));
    const i0 = c(Math.floor((x0 + MAP_HALF) / TERRAIN_CELL) - 1);
    const j0 = c(Math.floor((z0 + MAP_HALF) / TERRAIN_CELL) - 1);
    const i1 = c(Math.ceil((x1 + MAP_HALF) / TERRAIN_CELL) + 1);
    const j1 = c(Math.ceil((z1 + MAP_HALF) / TERRAIN_CELL) + 1);
    this.fill(i0, j0, i1, j1);
    this.send(this.colTex, this.col, i0, j0, i1, j1, 'rgba');
    this.send(this.nrmTex, this.nrm, i0, j0, i1, j1, 'rg');
  }

  dispose(): void {
    this.colTex.dispose();
    this.nrmTex.dispose();
    U.pgCol.value = U.pgNrm.value = null;
  }

  private send(t: THREE.DataTexture, d: Uint8Array, i0: number, j0: number, i1: number, j1: number, kind: 'rgba' | 'rg'): void {
    if (!(this.renderer.properties.get(t) as { __webglTexture?: WebGLTexture }).__webglTexture) return;
    texRect(this.renderer, t, d, N, i0, j0, i1 - i0 + 1, j1 - j0 + 1, kind);
    const gl = this.renderer.getContext();
    gl.generateMipmap(gl.TEXTURE_2D);
  }

  private fill(i0: number, j0: number, i1: number, j1: number): void {
    const { col, nrm, big, mid, water, winter, tone } = this;
    const W = TERRAIN_W;
    const inv = 1 / (2 * TERRAIN_CELL);
    const s = snowMap(this.map);
    const tn = N / 4 + 1;
    for (let j = j0; j <= j1; j++) {
      const up = Math.max(0, j - 1) * W;
      const dn = Math.min(N, j + 1) * W;
      const line = s.line + ((-MAP_HALF + j * TERRAIN_CELL) * (s.south - s.north)) / (2 * MAP_HALF);
      for (let i = i0; i <= i1; i++) {
        const h = heights[j * W + i];
        const v4 = (j * W + i) * 4;
        const k = j * N + i;
        const o = k * 4;
        col[o + 3] = 255 * (0.5 - (0.5 * h) / (Math.abs(h) + 6));
        if (h < -0.5) {
          const w = Math.min(240, Math.round(-h * 2)) * 3;
          col[o] = water[w];
          col[o + 1] = water[w + 1];
          col[o + 2] = water[w + 2];
          nrm[k * 2] = nrm[k * 2 + 1] = 128;
          continue;
        }
        const q = Math.max(0, h);
        const gx = (Math.max(0, heights[j * W + Math.min(N, i + 1)]) - Math.max(0, heights[j * W + Math.max(0, i - 1)])) * inv;
        const gz = (Math.max(0, heights[dn + i]) - Math.max(0, heights[up + i])) * inv;
        const ny = 1 / Math.sqrt(1 + gx * gx + gz * gz);
        nrm[k * 2] = 128 - 127 * gx * ny;
        nrm[k * 2 + 1] = 128 - 127 * gz * ny;
        const t = ((j & 255) << 8) + (i & 255);
        const a = big[t] / 255;
        const b = mid[t] / 255;
        // Kaba desen 256 köşede bir döşenir: ikinci okuma başka adımla, tekrar göze çarpmasın
        const c = big[(((j * 3) & 255) << 8) + ((i * 3 + 77) & 255)] / 255;
        const field = coverData[v4] / 255;
        const wood = coverData[v4 + 1] / 255;
        const built = coverData[v4 + 2] / 255;
        const slope = 1 - ny;
        let r: number;
        let g: number;
        let l: number;
        // --- çayır ya da çöl ---
        if (tone) {
          const ti = ((j >> 2) * tn + (i >> 2)) * 3;
          const v = 0.96 + 0.08 * b;
          r = tone[ti] * v;
          g = tone[ti + 1] * v;
          l = tone[ti + 2] * v;
        } else {
          const dry = smoothstep(0.3, 0.8, a * 0.6 + c * 0.4);
          r = mix(0x7f, 0xa5, dry);
          g = mix(0x97, 0xa6, dry);
          l = mix(0x5a, 0x7a, dry);
          const hi = smoothstep(520, 1050, q + (a - 0.5) * 260);
          if (hi > 0) {
            r = mix(r, mix(0x8c, 0x9b, b), hi);
            g = mix(g, mix(0x91, 0x8f, b), hi);
            l = mix(l, mix(0x63, 0x6d, b), hi);
          }
          // --- tarla: 300 × 400 m'lik parseller ---
          if (field > 0.05 && built < 0.5) {
            const pi = Math.floor((i + (j >> 2)) / 3);
            const pj = j >> 2;
            const id = Math.imul(pi * 73856093 ^ pj * 19349663, 2654435761) >>> 16;
            const f = CROPS[id % CROPS.length];
            const fk = smoothstep(0.1, 0.45, field) * 0.85;
            r = mix(r, f[0], fk);
            g = mix(g, f[1], fk);
            l = mix(l, f[2], fk);
          }
        }
        // --- kaya ---
        let rock = Math.max(smoothstep(0.15, 0.27, slope + (b - 0.5) * 0.1) * smoothstep(260, 700, q), smoothstep(0.3, 0.42, slope));
        if (!tone) rock = Math.max(rock, smoothstep(1250, 1750, q + (a - 0.5) * 260) * 0.9);
        if (rock > 0) {
          r = mix(r, tone ? r * 0.8 : mix(0x8a, 0xa8, b), rock);
          g = mix(g, tone ? g * 0.74 : mix(0x82, 0x9f, b), rock);
          l = mix(l, tone ? l * 0.7 : mix(0x74, 0x8d, b), rock);
        }
        // --- kumsal ---
        if (!tone && q < 9) {
          const bk = (1 - smoothstep(3, 9, q + (b - 0.5) * 5)) * (1 - built);
          r = mix(r, 0xd4, bk);
          g = mix(g, 0xc4, bk);
          l = mix(l, 0x98, bk);
        }
        const fo = smoothstep(0.34, 0.5, wood + (b - 0.5) * 0.3) * (1 - rock * 0.8);
        // --- kar ---
        if (winter) {
          const gray = (r * 0.3 + g * 0.59 + l * 0.11) * 0.92;
          const old = tone ? 0.35 : 0.8;
          r = mix(r, gray * 1.1, old);
          g = mix(g, gray * 1.03, old);
          l = mix(l, gray * 0.92, old);
          const d = mix(s.base, 1.25, smoothstep(line - s.band, line + s.band, q)) - 0.18 * gz * ny + (a - 0.5) * 0.5 + (b - 0.5) * 0.35 - field * 0.12;
          const sk = smoothstep(0.5, 0.78, d) * smoothstep(0.5, 0.82, ny) * smoothstep(0.3, 2.6, q) * (1 - 0.35 * built) * 0.96;
          const v = 0.97 + 0.06 * (c - 0.5) + 0.05 * (b - 0.5);
          r = mix(r, 216 * v, sk);
          g = mix(g, 220 * v, sk);
          l = mix(l, 228 * v, sk);
        } else if (!tone) {
          const sk = smoothstep(1980, 2240, q + (a - 0.5) * 420 - slope * 900) * 0.96;
          r = mix(r, 0xee, sk);
          g = mix(g, 0xf1, sk);
          l = mix(l, 0xf5, sk);
        }
        // --- orman: uzaktan bakılan taçların tonu ---
        if (fo > 0) {
          const pine = Math.max(smoothstep(0.46, 0.78, a) * 0.8, smoothstep(420, 950, q));
          const v = 0.92 + 0.16 * b;
          if (tone) {
            r = mix(r, (winter ? 118 : 96) * v, fo * 0.55);
            g = mix(g, (winter ? 122 : 104) * v, fo * 0.55);
            l = mix(l, (winter ? 116 : 66) * v, fo * 0.55);
          } else if (winter) {
            r = mix(r, mix(112, 78, pine) * v, fo);
            g = mix(g, mix(110, 90, pine) * v, fo);
            l = mix(l, mix(108, 88, pine) * v, fo);
          } else {
            r = mix(r, mix(78, 56, pine) * v, fo);
            g = mix(g, mix(102, 80, pine) * v, fo);
            l = mix(l, mix(54, 56, pine) * v, fo);
          }
        }
        col[o] = r > 255 ? 255 : r;
        col[o + 1] = g > 255 ? 255 : g;
        col[o + 2] = l > 255 ? 255 : l;
      }
    }
  }
}

const PARS = /* glsl */ `
  uniform sampler2D pgCol;
  uniform sampler2D pgNrm;
  uniform sampler2D gNoise;
  uniform sampler2D terrNear;
  uniform vec3 pgMap;
`;

const LAND = /* glsl */ `
  vec2 pgUv = clamp( vCloudW.xz / pgMap.x, -0.5, 0.5 ) + 0.5 + pgMap.y;
  float pgFoot = length( fwidth( vCloudW.xz ) );
  vec4 pgC = texture2D( pgCol, pgUv );
  vec2 pgT = texture2D( pgNrm, pgUv ).rg * 2.0 - 1.00392;
  // Köşeler 98 m arayla: sınırlar gürültüyle bükülür (bulanık dörtgenler yerine girintili kenar), uzakta kendiliğinden söner
  float pgK = 1.0 - smoothstep( 14.0, 60.0, pgFoot );
  if ( pgK > 0.0 ) {
    vec4 na = texture2D( gNoise, vCloudW.xz / 17920.0 ) - 0.5;
    vec4 nb = texture2D( gNoise, vCloudW.zx / 4608.0 + 0.3 ) - 0.5;
    vec2 j = ( na.rg * 190.0 + nb.rg * 70.0 ) * pgK * ( 1.0 - smoothstep( 0.3, 0.46, pgC.a ) );
    pgC.rgb = texture2D( pgCol, pgUv + j / pgMap.x ).rgb;
    pgC.rgb *= 1.0 + ( na.b * 0.12 + nb.b * 0.12 ) * pgK;
  }
  if ( max( abs( vCloudW.x ), abs( vCloudW.z ) ) >= pgMap.x * 0.5 ) {
    pgC = vec4( mix( vec3( 0.235, 0.474, 0.594 ), vec3( 0.33, 0.448, 0.519 ), pgMap.z ), 1.0 );
    pgT = vec2( 0.0 );
  }
  // sRGB → doğrusal (üçüncü derece yaklaşım)
  diffuseColor.rgb = pgC.rgb * ( pgC.rgb * ( pgC.rgb * 0.305306011 + 0.682171111 ) + 0.012522878 );
  float pgE = max( fwidth( pgC.a ), 0.012 );
  float pgW = smoothstep( 0.5 - pgE, 0.5 + pgE, pgC.a );
  if ( pgFoot < 2.5 ) {
    float tn = texture2D( terrNear, vec2( vCloudW.x * 0.8 - vCloudW.z * 0.6, vCloudW.x * 0.6 + vCloudW.z * 0.8 ) / 13.0 ).g;
    diffuseColor.rgb *= mix( 1.0, tn * 2.0, mix( 0.7, 0.25, pgMap.z ) * ( 1.0 - pgW ) * ( 1.0 - smoothstep( 0.5, 2.5, pgFoot ) ) );
  }
`;

const WATER = /* glsl */ `
  if ( pgW > 0.0 ) {
    vec3 pgV = normalize( vCloudW - cameraPosition );
    float f1 = 1.0 - clamp( - pgV.y, 0.0, 1.0 );
    float f2 = f1 * f1;
    vec3 sky = atmoSky( vec3( pgV.x, abs( pgV.y ), pgV.z ) );
    outgoingLight = mix( outgoingLight, mix( outgoingLight * 0.82, sky, 0.02 + 0.9 * f2 * f2 * f1 ), pgW );
  }
`;

/** Sade zeminin malzemesi (Lambert; ağın köşesinde normal yok). */
export function plainGroundMaterial(): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide });
  m.name = 'sadeZemin';
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    linkCloudShadow(shader);
    Object.assign(shader.uniforms, U, nearGrass(), noiseU);
    shader.vertexShader = shader.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( 0.0, 1.0, 0.0 );');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${PARS}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${LAND}`)
      .replace('#include <normal_fragment_begin>', /* glsl */ `
        float faceDirection = 1.0;
        vec3 normal = normalize( ( viewMatrix * vec4( pgT.x, sqrt( max( 0.04, 1.0 - dot( pgT, pgT ) ) ), pgT.y, 0.0 ) ).xyz );
        vec3 nonPerturbedNormal = normal;
      `)
      .replace('#include <opaque_fragment>', `${WATER}\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'groundPlain';
  return m;
}

/** Son çare (sade zemin de çökertti): yalnız renk dokusu, ışıksız; ağın uv'siyle okunur (groundMesh.ts). */
export function barestGroundMaterial(): THREE.MeshBasicMaterial {
  const m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, map: U.pgCol.value });
  m.name = 'enSadeZemin';
  return m;
}
