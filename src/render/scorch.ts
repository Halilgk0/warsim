// Krater ve yanık izleri (2026-12-11): bomba düşen yerde krater (koyu çukur, açık renkli dudak, ışın gibi saçılmış toprak),
// uçağın çakıldığı yerde is lekesi. Yalnız görüntü: simülasyon ve kayıt bilmez.
//
// Her iz araziye serilen küçük bir ızgara (5×5 köşe); hepsi tek ağda, halka arabellek: yer dolunca en eskinin üstüne
// yazılır. Ömrü dolan iz gölgelendiricide söner, sonra köşeleri ekran dışına atılır (piksel maliyeti yok). Saat efekt
// saati (oyunla akar, duraklatınca durur). Sayı ve ömür kaliteye bağlı. Doku açılışta tuvalde üretilir (dosya yok).
//
// Logaritmik derinlik yazıldığı için polygonOffset işlemez: iz zeminden biraz yukarıda durur; hava üslerinde pist ve
// apron betonunun üstünde kalsın diye daha yukarıda (`lift`).

import * as THREE from 'three';
import { groundLevel, terrainHeight, terrainMap } from '../sim/terrain';
import { mapById } from '../sim/maps';
import { rand, smoothstep } from '../core/math';
import { linkAtmosphere } from './atmosphere';
import { archU } from './arch';
import { FOG_FADE } from './lamps';
import { additiveNoGlow } from './bloom';

/** Izgara: G × G köşe. */
const G = 5;
const VERTS = G * G;
const TRIS = (G - 1) * (G - 1) * 2;
/** En çok iz (kapasite; kalite bunun altında tutar). */
const MAX = 240;

export type ScorchKind = 'crater' | 'burn';

/** Basit değer gürültüsü (tohumlu; effects.ts'deki gibi). */
function valueNoise(seed: number, cells: number): (u: number, v: number) => number {
  const g: number[] = [];
  let s = seed;
  for (let i = 0; i < (cells + 1) * (cells + 1); i++) {
    s = (s * 16807) % 2147483647;
    g.push(s / 2147483647);
  }
  const at = (x: number, y: number) => g[y * (cells + 1) + x];
  return (u, v) => {
    const x = Math.min(Math.max(u, 0), 0.9999) * cells;
    const y = Math.min(Math.max(v, 0), 0.9999) * cells;
    const ix = Math.floor(x);
    const iy = Math.floor(y);
    const fx = x - ix;
    const fy = y - iy;
    const sx = fx * fx * (3 - 2 * fx);
    const sy = fy * fy * (3 - 2 * fy);
    const a = at(ix, iy) + (at(ix + 1, iy) - at(ix, iy)) * sx;
    const b = at(ix, iy + 1) + (at(ix + 1, iy + 1) - at(ix, iy + 1)) * sx;
    return a + (b - a) * sy;
  };
}

/**
 * 2×2 hücre: üçü krater (çukur, dudak, ışınsal saçılma; kenar düzensiz), dördüncüsü is lekesi (düzensiz kara leke,
 * kül benekleri). Renk gri değer (ton malzeme renginden: toprak ya da çöl), saydamlık kapsama.
 */
function scorchAtlas(): THREE.Texture {
  const N = 256;
  const cv = document.createElement('canvas');
  cv.width = N * 2;
  cv.height = N * 2;
  const g = cv.getContext('2d')!;
  const img = g.createImageData(N * 2, N * 2);
  for (let cell = 0; cell < 4; cell++) {
    const ox = (cell % 2) * N;
    const oy = (1 - Math.floor(cell / 2)) * N;
    const n1 = valueNoise(13 + cell * 71, 5);
    const n2 = valueNoise(57 + cell * 29, 16);
    // Açıya bağlı gürültü: ışınlar (0–1 açı ekseni, 28 hücre: krater başına ~10 belirgin ışın)
    const n3 = valueNoise(101 + cell * 43, 28);
    const n4 = valueNoise(211 + cell * 17, 40);
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) {
        const u = ((x + 0.5) / N) * 2 - 1;
        const v = ((y + 0.5) / N) * 2 - 1;
        const r = Math.hypot(u, v);
        const ang = Math.atan2(v, u) / (Math.PI * 2) + 0.5;
        const m1 = n1((u + 1) / 2, (v + 1) / 2);
        const m2 = n2((u + 1) / 2, (v + 1) / 2);
        let a: number;
        let val: number;
        if (cell < 3) {
          // Işın: açı gürültüsünün tepeleri; uzakta incelir
          const ray = Math.pow(n3(ang, 0.5), 3) * 1.6;
          const edge = 0.42 + 0.18 * m1 + 0.42 * Math.min(ray, 1);
          a = 1 - smoothstep(edge * 0.55, edge, r);
          // Çukur koyu, dudak açık (yeni atılmış toprak), saçılan toprak orta; çukurun çevresi isli
          const pit = 1 - smoothstep(0.02, 0.24, r);
          const rim = Math.exp(-(((r - 0.27) / 0.1) ** 2)) * (0.75 + 0.5 * m1);
          const soot = 1 - smoothstep(0.12, 0.55, r);
          val = (0.6 + 0.24 * rim) * (1 - 0.8 * pit) * (1 - 0.3 * soot * (1 - rim));
          val *= 0.8 + 0.3 * m2;
          // Saçılmış topaklar: dış kenarda seyrek koyu benekler
          if (n4((u + 1) / 2, (v + 1) / 2) > 0.72 && r > 0.3) {
            val *= 0.7;
            a = Math.max(a, 0.55 * (1 - smoothstep(0.75, 0.95, r)));
          }
          a *= 0.92;
        } else {
          // Is lekesi: düzensiz kara leke, ortası daha koyu, kül benekleri
          const d = r + 0.38 * (m1 - 0.5);
          a = (1 - smoothstep(0.35, 0.85, d)) * (0.75 + 0.25 * m2);
          val = 0.16 + 0.22 * smoothstep(0.1, 0.7, d) + 0.12 * m2;
          if (n4((u + 1) / 2, (v + 1) / 2) > 0.78) val += 0.25;
        }
        a *= 1 - smoothstep(0.9, 1, r);
        const i = ((oy + y) * N * 2 + ox + x) * 4;
        const c = Math.round(255 * Math.min(1, Math.max(0, val)));
        img.data[i] = c;
        img.data[i + 1] = c;
        img.data[i + 2] = c;
        img.data[i + 3] = Math.round(255 * Math.min(1, Math.max(0, a)));
      }
    }
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

export class Scorch {
  readonly mesh: THREE.Mesh;
  /** Zeminden yükseklik (m): renderer verir (hava üslerinde pist ve apron betonunun üstü). */
  lift: (x: number, z: number) => number = () => 0.45;
  private readonly geo = new THREE.BufferGeometry();
  private readonly pos = new Float32Array(MAX * VERTS * 3);
  private readonly uv = new Float32Array(MAX * VERTS * 2);
  /** Köşe başına: doğuş saati, ömür (0: boş yer). */
  private readonly life = new Float32Array(MAX * VERTS * 2);
  private readonly uTime = { value: 0 };
  private readonly mat: THREE.MeshLambertMaterial;
  private next = 0;
  private used = 0;
  private cap = MAX;
  private ttl = 480;
  private desert: boolean | null = null;

  constructor() {
    const normal = new Float32Array(MAX * VERTS * 3);
    for (let i = 0; i < MAX * VERTS; i++) normal[i * 3 + 1] = 1;
    const index = new Uint16Array(MAX * TRIS * 3);
    let k = 0;
    for (let m = 0; m < MAX; m++) {
      const b = m * VERTS;
      for (let j = 0; j < G - 1; j++) {
        for (let i = 0; i < G - 1; i++) {
          const a = b + j * G + i;
          index.set([a, a + G, a + 1, a + 1, a + G, a + G + 1], k);
          k += 6;
        }
      }
    }
    const dyn = (arr: Float32Array, n: number) => new THREE.BufferAttribute(arr, n).setUsage(THREE.DynamicDrawUsage);
    this.geo.setAttribute('position', dyn(this.pos, 3));
    this.geo.setAttribute('normal', new THREE.BufferAttribute(normal, 3));
    this.geo.setAttribute('uv', dyn(this.uv, 2));
    this.geo.setAttribute('aLife', dyn(this.life, 2));
    this.geo.setIndex(new THREE.BufferAttribute(index, 1));
    this.geo.setDrawRange(0, 0);
    this.mat = new THREE.MeshLambertMaterial({ map: scorchAtlas(), color: 0x56483b, transparent: true, depthWrite: false });
    this.mat.onBeforeCompile = (s) => {
      linkAtmosphere(s);
      s.uniforms.uScT = this.uTime;
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec2 aLife;\nuniform float uScT;\nvarying float vScA;')
        .replace(
          '#include <project_vertex>',
          `#include <project_vertex>
          float scK = ( uScT - aLife.x ) / max( aLife.y, 1e-3 );
          // Son %25'inde söner; ömrü dolan ya da boş yer ekran dışına (parça çizilmez)
          vScA = 1.0 - smoothstep( 0.75, 1.0, scK );
          if ( aLife.y <= 0.0 || scK >= 1.0 ) gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 );`,
        );
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying float vScA;')
        .replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.a *= vScA;');
    };
    this.mat.customProgramCacheKey = () => 'scorch';
    this.mesh = new THREE.Mesh(this.geo, this.mat);
    this.mesh.frustumCulled = false;
    // Saydamlar arasında ilk: duman ve ateş üstünden geçer
    this.mesh.renderOrder = 0.5;
  }

  /** Kalite (efektlerin `persist`'i): iz sayısı ve ömrü (oyun saati, sn). */
  setQuality(persist: number): void {
    this.cap = persist >= 1 ? MAX : persist >= 0.7 ? 140 : 70;
    this.ttl = persist >= 1 ? 480 : persist >= 0.7 ? 300 : 180;
    if (this.next >= this.cap) this.next = 0;
  }

  clear(): void {
    this.life.fill(0);
    this.next = 0;
    this.used = 0;
    this.geo.setDrawRange(0, 0);
    this.upload(0, MAX);
  }

  /** İz bırak (suda ve dik yamaçta bırakmaz). radius: dış yarıçap (m). */
  add(p: THREE.Vector3, radius: number, kind: ScorchKind, time: number): void {
    if (terrainHeight(p.x, p.z) < 1) return;
    const desert = mapById(terrainMap.id).biome === 'desert';
    if (desert !== this.desert) {
      this.desert = desert;
      this.mat.color.set(desert ? 0x86604a : 0x56483b);
    }
    // Köşeler araziye: kayalık kenarda ya da dik yamaçta (yükseklik farkı yarıçapın yarısını aşarsa) iz yok
    const rot = rand(0, Math.PI * 2);
    const c = Math.cos(rot);
    const s = Math.sin(rot);
    const lift = this.lift(p.x, p.z);
    const slot = this.next;
    const b = slot * VERTS;
    let lo = Infinity;
    let hi = -Infinity;
    // Doku hücresi: üç krater çeşidi, dördüncüsü is lekesi
    const cell = kind === 'burn' ? 3 : Math.min(2, Math.floor(rand(0, 3)));
    const cellU = cell % 2;
    const cellV = Math.floor(cell / 2);
    for (let j = 0; j < G; j++) {
      for (let i = 0; i < G; i++) {
        const lu = (i / (G - 1)) * 2 - 1;
        const lv = (j / (G - 1)) * 2 - 1;
        const x = p.x + (lu * c - lv * s) * radius;
        const z = p.z + (lu * s + lv * c) * radius;
        const h = groundLevel(x, z);
        lo = Math.min(lo, h);
        hi = Math.max(hi, h);
        const k = b + j * G + i;
        this.pos[k * 3] = x;
        this.pos[k * 3 + 1] = h + lift;
        this.pos[k * 3 + 2] = z;
        this.uv[k * 2] = (cellU + i / (G - 1)) * 0.5;
        this.uv[k * 2 + 1] = (cellV + j / (G - 1)) * 0.5;
        this.life[k * 2] = time;
        this.life[k * 2 + 1] = this.ttl * rand(0.85, 1.15);
      }
    }
    if (hi - lo > radius * 0.5) {
      for (let k = b; k < b + VERTS; k++) this.life[k * 2 + 1] = 0;
      this.upload(slot, 1);
      return;
    }
    this.next = (slot + 1) % this.cap;
    this.used = Math.max(this.used, slot + 1);
    this.geo.setDrawRange(0, this.used * TRIS * 3);
    this.upload(slot, 1);
  }

  update(time: number): void {
    this.uTime.value = time;
  }

  /** Değişen yerleri yükle. */
  private upload(slot: number, n: number): void {
    const pa = this.geo.getAttribute('position') as THREE.BufferAttribute;
    const ua = this.geo.getAttribute('uv') as THREE.BufferAttribute;
    const la = this.geo.getAttribute('aLife') as THREE.BufferAttribute;
    pa.addUpdateRange(slot * VERTS * 3, n * VERTS * 3);
    ua.addUpdateRange(slot * VERTS * 2, n * VERTS * 2);
    la.addUpdateRange(slot * VERTS * 2, n * VERTS * 2);
    pa.needsUpdate = true;
    ua.needsUpdate = true;
    la.needsUpdate = true;
  }
}

/** En çok aynı anda kaç ateş ışığı. */
const GLOW_MAX = 64;

export type GlowKind = 'flash' | 'burn';

/**
 * Ateşin yeri aydınlatması (2026-12-11): patlamada bir an parlayan, enkaz yangınında titreyen turuncu ışık; araziye serilen
 * ızgara (kraterle aynı), eklemeli. Gece belirgin, gündüz soluk (`archNight`). Yalnız zemin aydınlanır (yapı ve ağaç değil).
 * Halka arabellek; ömrü dolan ışık ekran dışına atılır.
 */
export class GroundGlow {
  readonly mesh: THREE.Mesh;
  lift: (x: number, z: number) => number = () => 0.5;
  private readonly geo = new THREE.BufferGeometry();
  private readonly pos = new Float32Array(GLOW_MAX * VERTS * 3);
  private readonly uv = new Float32Array(GLOW_MAX * VERTS * 2);
  /** Köşe başına: doğuş, ömür, tür (0 flaş, 1 yangın), evre. */
  private readonly life = new Float32Array(GLOW_MAX * VERTS * 4);
  private readonly uTime = { value: 0 };
  /** Yuvadaki yangın ışığının bitiş saati (flaş yanan yangının yuvasına yazılmasın). */
  private readonly burnUntil = new Float32Array(GLOW_MAX);
  private next = 0;
  private used = 0;

  constructor() {
    const index = new Uint16Array(GLOW_MAX * TRIS * 3);
    let k = 0;
    for (let m = 0; m < GLOW_MAX; m++) {
      const b = m * VERTS;
      for (let j = 0; j < G - 1; j++) {
        for (let i = 0; i < G - 1; i++) {
          const a = b + j * G + i;
          index.set([a, a + G, a + 1, a + 1, a + G, a + G + 1], k);
          k += 6;
        }
      }
    }
    const dyn = (arr: Float32Array, n: number) => new THREE.BufferAttribute(arr, n).setUsage(THREE.DynamicDrawUsage);
    this.geo.setAttribute('position', dyn(this.pos, 3));
    this.geo.setAttribute('uv', dyn(this.uv, 2));
    this.geo.setAttribute('aGlow', dyn(this.life, 4));
    this.geo.setIndex(new THREE.BufferAttribute(index, 1));
    this.geo.setDrawRange(0, 0);
    // Yerdeki ateş aydınlığı ışımaz (parlama ışığı; bloom.ts): ateşin kendisi ışır
    const mat = additiveNoGlow(new THREE.MeshBasicMaterial({ color: 0xff8a3c, transparent: true, depthWrite: false }));
    mat.onBeforeCompile = (s) => {
      linkAtmosphere(s);
      Object.assign(s.uniforms, archU);
      s.uniforms.uGlT = this.uTime;
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 aGlow;\nuniform float uGlT;\nuniform float archNight;\nvarying vec3 vGl;')
        .replace(
          '#include <project_vertex>',
          `#include <project_vertex>
          float glA = uGlT - aGlow.x;
          float glK = glA / max( aGlow.y, 1e-3 );
          float glE;
          if ( aGlow.z < 0.5 ) glE = exp( - glA * 6.0 ) * smoothstep( 0.0, 0.03, glA );
          else glE = ( 0.75 + 0.25 * sin( glA * 13.0 + aGlow.w ) * sin( glA * 7.3 + aGlow.w * 2.0 ) ) * smoothstep( 0.0, 0.4, glA )
            * ( 1.0 - smoothstep( 0.55, 1.0, glK ) );
          // Gece belirgin, gündüz soluk
          vGl = vec3( uv * 2.0 - 1.0, glE * mix( 0.18, 1.0, smoothstep( 0.05, 0.5, archNight ) ) );
          if ( aGlow.y <= 0.0 || glK >= 1.0 || glA < 0.0 ) gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 );`,
        );
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vGl;')
        .replace(
          '#include <color_fragment>',
          `#include <color_fragment>
          float glR = length( vGl.xy );
          float glF = 1.0 - smoothstep( 0.0, 1.0, glR );
          diffuseColor.rgb *= glF * glF * vGl.z;`,
        )
        .replace('#include <fog_fragment>', FOG_FADE);
    };
    mat.customProgramCacheKey = () => 'groundGlow';
    this.mesh = new THREE.Mesh(this.geo, mat);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 0.6;
  }

  clear(): void {
    this.life.fill(0);
    this.burnUntil.fill(0);
    this.next = 0;
    this.used = 0;
    this.geo.setDrawRange(0, 0);
    this.upload(0, GLOW_MAX);
  }

  /** Işık (suda yok). radius: aydınlanan yarıçap (m), life: sn. */
  add(p: THREE.Vector3, radius: number, kind: GlowKind, time: number, life: number): void {
    if (terrainHeight(p.x, p.z) < 1) return;
    const lift = this.lift(p.x, p.z) + 0.1;
    let slot = this.next;
    for (let n = 0; n < GLOW_MAX && this.burnUntil[slot] > time; n++) slot = (slot + 1) % GLOW_MAX;
    if (this.burnUntil[slot] > time) return;
    this.burnUntil[slot] = kind === 'burn' ? time + life : 0;
    const b = slot * VERTS;
    const phase = rand(0, 6.28);
    for (let j = 0; j < G; j++) {
      for (let i = 0; i < G; i++) {
        const x = p.x + ((i / (G - 1)) * 2 - 1) * radius;
        const z = p.z + ((j / (G - 1)) * 2 - 1) * radius;
        const k = b + j * G + i;
        this.pos[k * 3] = x;
        this.pos[k * 3 + 1] = groundLevel(x, z) + lift;
        this.pos[k * 3 + 2] = z;
        this.uv[k * 2] = i / (G - 1);
        this.uv[k * 2 + 1] = j / (G - 1);
        this.life.set([time, life, kind === 'burn' ? 1 : 0, phase], k * 4);
      }
    }
    this.next = (slot + 1) % GLOW_MAX;
    this.used = Math.max(this.used, slot + 1);
    this.geo.setDrawRange(0, this.used * TRIS * 3);
    this.upload(slot, 1);
  }

  update(time: number): void {
    this.uTime.value = time;
  }

  private upload(slot: number, n: number): void {
    const pa = this.geo.getAttribute('position') as THREE.BufferAttribute;
    const ua = this.geo.getAttribute('uv') as THREE.BufferAttribute;
    const la = this.geo.getAttribute('aGlow') as THREE.BufferAttribute;
    pa.addUpdateRange(slot * VERTS * 3, n * VERTS * 3);
    ua.addUpdateRange(slot * VERTS * 2, n * VERTS * 2);
    la.addUpdateRange(slot * VERTS * 4, n * VERTS * 4);
    pa.needsUpdate = true;
    ua.needsUpdate = true;
    la.needsUpdate = true;
  }
}
