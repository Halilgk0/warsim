// Sabah pusu (2026-12-27): şafakta vadilerde, düzlüklerin alçak yerlerinde ve su üstünde yere yakın pus; güneş yükselince dağılır,
// akşam ve gece incecik kalır. Sis parçasının içinde (atmosphere.ts atmoMistAmount) hesaplanır: arazi, ağaç, yapı ve uçak kendi
// yüksekliğine göre pusun içinde ya da üstünde kalır, haritadaki simgeler etkilenmez.
//
// Yalnız ışık ayarı "Tam" iken ve kalitede varsa (gameRenderer.ts airOn). Gücü her karede oyunun kendi çiziminden önce verilir,
// sonra sıfırlanır: hangar sahneleri aynı malzemeleri kullanır, orada pus olmaz.
//
// Doku (harita başına bir kez, ~10 ms): r vadi tabanı (çevredeki en alçak zemin, m), g pusun yoğunluğu (çukurlar, su kıyıları;
// kilometrelerce süren öbekler), b döşenebilir ince desen.

import * as THREE from 'three';
import { MAP_SIZE } from '../sim/mapData';
import { TERRAIN_W, heights, terrainMap } from '../sim/terrain';
import { smoothstep } from '../core/math';
import { WIND, atmoU } from './atmosphere';

/** Doku boyu (haritanın kenarı kadar; 200 km'de ~780 m'lik hücre). */
const N = 256;

/** Kutu süzgeci (r hücre yarıçap), kenarda kırpılır; en küçük (min) ya da ortalama. */
function box(src: Float32Array, r: number, min: boolean): Float32Array {
  const pass = (a: Float32Array, dx: number, dz: number): Float32Array => {
    const o = new Float32Array(N * N);
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        let v = min ? Infinity : 0;
        for (let k = -r; k <= r; k++) {
          const q = a[Math.min(N - 1, Math.max(0, j + k * dz)) * N + Math.min(N - 1, Math.max(0, i + k * dx))];
          v = min ? Math.min(v, q) : v + q;
        }
        o[j * N + i] = min ? v : v / (2 * r + 1);
      }
    }
    return o;
  };
  return pass(pass(src, 1, 0), 0, 1);
}

/** Döşenebilir değer gürültüsü (0..1): P kafes sayısı. */
function tile(P: number, seed: number): (x: number, y: number) => number {
  let s = seed;
  const g = Float32Array.from({ length: P * P }, () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  });
  return (x, y) => {
    const i = Math.floor(x * P);
    const j = Math.floor(y * P);
    const fx = x * P - i;
    const fy = y * P - j;
    const u = fx * fx * (3 - 2 * fx);
    const v = fy * fy * (3 - 2 * fy);
    const at = (p: number, q: number) => g[(q % P) * P + (p % P)];
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v;
  };
}

/** Yüklü haritanın pus dokusu. */
function build(): THREE.DataTexture {
  const low = new Float32Array(N * N);
  const wet = new Float32Array(N * N);
  const step = (TERRAIN_W - 1) / N;
  for (let j = 0; j < N; j++) {
    for (let i = 0; i < N; i++) {
      let m = Infinity;
      let w = 0;
      for (let q = 0; q < 4; q++) {
        for (let p = 0; p < 4; p++) {
          const h = heights[Math.floor((j + q / 4) * step) * TERRAIN_W + Math.floor((i + p / 4) * step)];
          m = Math.min(m, h);
          if (h < 0) w++;
        }
      }
      low[j * N + i] = Math.max(0, m);
      wet[j * N + i] = w / 16;
    }
  }
  const floor = box(box(low, 2, true), 2, false);
  const wide = box(box(low, 7, false), 7, false);
  const shore = box(wet, 2, false);
  const big = tile(Math.round(MAP_SIZE / 11000), 71);
  const mid = tile(Math.round(MAP_SIZE / 4200), 72);
  const f1 = tile(16, 73);
  const f2 = tile(40, 74);
  const img = new Float32Array(N * N * 4);
  for (let j = 0; j < N; j++) {
    for (let i = 0; i < N; i++) {
      const k = j * N + i;
      const x = i / N;
      const y = j / N;
      const n = 0.62 * big(x, y) + 0.38 * mid(x, y);
      // Çukur yer (çevresinin ortalamasından alçak) ve kıyı daha puslu; düz ova öbek öbek
      const hollow = smoothstep(4, 90, wide[k] - floor[k]);
      const sea = smoothstep(0.02, 0.5, shore[k]);
      img[k * 4] = floor[k];
      img[k * 4 + 1] = Math.min(1, 0.45 + 0.6 * hollow + 0.3 * sea * (1 - sea * 0.6)) * smoothstep(0.52 - 0.22 * hollow - 0.08 * sea, 0.74, n);
      img[k * 4 + 2] = 0.6 * f1(x, y) + 0.4 * f2(x, y);
      img[k * 4 + 3] = 1;
    }
  }
  const half = Uint16Array.from(img, (v) => THREE.DataUtils.toHalfFloat(v));
  const t = new THREE.DataTexture(half, N, N, THREE.RGBAFormat, THREE.HalfFloatType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = t.minFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  return t;
}

export class Mist {
  private key = '';
  private tex: THREE.DataTexture | null = null;

  /**
   * Pusun gücü bu kare için (0: yok, dokusu da kurulmaz). hour: günün saati; dist: kameranın bakış uzaklığı (uzaktan bakınca
   * harita okunur kalsın); time: dünya zamanı (rüzgârla çok yavaş kayar).
   */
  aim(on: boolean, hour: number, dist: number, time: number, overcast: number): void {
    const dawn = smoothstep(3, 4.8, hour) * (1 - smoothstep(6.3, 8.4, hour));
    const dusk = 0.34 * Math.max(smoothstep(18.4, 20, hour), 1 - smoothstep(3, 4.8, hour));
    const k = on ? Math.max(dawn, dusk) * (1 - 0.55 * smoothstep(3500, 16000, dist)) * (1 - smoothstep(22000, 45000, dist)) * (1 - 0.7 * overcast) : 0;
    this.strength = k < 0.01 ? 0 : k;
    if (!this.strength) return;
    if (this.key !== terrainMap.key || !this.tex) {
      this.key = terrainMap.key;
      this.tex?.dispose();
      this.tex = build();
      atmoU.atmoMistMap.value = this.tex;
    }
    atmoU.atmoMist.value.set(0, 1 / MAP_SIZE, WIND.x * 0.25 * time, WIND.z * 0.25 * time);
  }

  private strength = 0;

  /** Oyunun çiziminden hemen önce aç, sonra kapat. */
  show(on: boolean): void {
    atmoU.atmoMist.value.x = on ? this.strength : 0;
  }
}
