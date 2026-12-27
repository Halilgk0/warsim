// Boyanmış zeminin 3B ağaçları (2026-12-13; Anakara ve Takımadalar). Zeminin boyası (groundPaint.ts) uzakta tek tek taçları,
// çitleri ve tek ağaçları çizer; kameranın çevresindeki halkada aynı noktalarda gerçek modeller durur (yerleri groundFn.ts'ten,
// gölgelendiriciyle aynı hesap). Halkanın kenarında ağaç küçülerek boyalı tacına karışır: orman yakında sık ve hacimli, uzakta
// bedava. Eskiden ağaçlar 42 m arayla seyrekti ve 4,5–8,5 km'ye dek ayrı ayrı çiziliyordu.
//
// Ağaçlar 260 m'lik karolarda üretilir (kare başına birkaç milisaniye, yakından uzağa); karo başına biçim başına tek çizim. Taç
// uzakta düzensiz kubbe (30 üçgen), yakında öbek öbek (~120). En yakındakileri Orta ve Yüksek'te Blender modelleri çizer (leafTrees.ts).

import * as THREE from 'three';
import { mulberry32, smoothstep } from '../core/math';
import { leafMap } from './leafSurface';
import { winterOn } from '../ui/xmas';
import { MAP_HALF } from '../sim/mapData';
import { groundLevel } from '../sim/terrain';
import {
  CROWN_CELL, HEDGE_MAX, LONE_CELL, ORCHARD_CELL, ORCHARD_MIN, TRACK_MAX, WOOD_EDGE, WOOD_PAD, cell, coverLin, farmed, hedgeGap, noise, openWobble, parcel, pineSeason, pineShare, wood,
} from './groundFn';
import { clearCircles } from './landcover';
import { freeze, still } from './props';
import type { LeafTree } from './leafTrees';

/** Karo kenarı (taç hücresi ve m). */
const TC = 20;
const TILE = TC * CROWN_CELL;
/** Örnek listeleri (biçim başına): yapraklı, iğne yapraklı, çalı ve meyve ağacı. */
const LISTS = 3;
/**
 * Örneğin türü renginin kırmızısına eklenir (renk 1'in altında): orman ağacı 0, açık arazideki tek ağaç 4, çalı 8. Blender
 * modelleri ormanda ve açık arazide ayrı uzaklığa dek çizilir, çalıda hiç; ayrı listeler çizim sayısını ikiye katlıyordu.
 */
const LONE = 4;
const BUSH = 8;

interface Tile {
  x: number;
  z: number;
  /** Liste başına ağ; geometrisi uzaklığa göre seyrek ya da ince (shape). */
  parts: { mesh: THREE.InstancedMesh; shape: [THREE.BufferGeometry, THREE.BufferGeometry] }[];
  /** Blender modellerine verilecek ağaçlar (orman ve tek ağaçlar ayrı). */
  wood: LeafTree[];
  lone: LeafTree[];
  stale: boolean;
}

/** Renkler (boyacınınkiyle aynı: groundPaint.ts): yapraklı orman, çam, tek ağaç, çit, meyve bahçesi. */
interface Hues {
  broadA: THREE.Color;
  broadB: THREE.Color;
  fir: THREE.Color;
  loneA: THREE.Color;
  loneB: THREE.Color;
  hedgeA: THREE.Color;
  hedgeB: THREE.Color;
  orchard: THREE.Color;
}
const hues = (...h: number[]): Hues => {
  const [broadA, broadB, fir, loneA, loneB, hedgeA, hedgeB, orchard] = h.map((x) => new THREE.Color(x));
  return { broadA, broadB, fir, loneA, loneB, hedgeA, hedgeB, orchard };
};
const SUMMER = hues(0x527039, 0x6c8a48, 0x44644a, 0x547339, 0x6b8a47, 0x486634, 0x5c7a40, 0x5b7a3f);
/** Kış: yapraksız dal kümesi kahve-gri, çam koyu; karı gölgelendirici koyar (snow.ts linkRingSnow). */
const WINTER = hues(0x4e4843, 0x655f59, 0x2c463a, 0x544f4a, 0x6d6762, 0x544e48, 0x6d6761, 0x5e5953);

const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _s = new THREE.Vector3();
const _p = new THREE.Vector3();
const _c = new THREE.Color();
const UP = new THREE.Vector3(0, 1, 0);

/**
 * Yaprak öbeği dokusu (256², tekrarlı): iki boyda kabarık öbek. rg öbeğin eğimi (normal), b parlaklık (öbek sırtı açık, arası
 * koyu; ortalaması 0,5), a sarı-yeşil ton.
 */
function clumpTexture(): THREE.DataTexture {
  const S = 256;
  const rng = mulberry32(61207);
  const layer = (n: number): Float32Array => {
    // Hücre başına bir öbek: en yüksek kubbe
    const p = Array.from({ length: n * n }, () => [rng(), rng(), rng(), rng()]);
    const out = new Float32Array(S * S);
    for (let y = 0; y < S; y++) {
      for (let x = 0; x < S; x++) {
        const fx = (x / S) * n;
        const fy = (y / S) * n;
        let best = 0;
        for (let j = -1; j <= 1; j++) {
          for (let i = -1; i <= 1; i++) {
            const cx = Math.floor(fx) + i;
            const cy = Math.floor(fy) + j;
            const q = p[((cy + n) % n) * n + ((cx + n) % n)];
            const r = 0.62 + 0.3 * q[2];
            const d = ((cx + 0.15 + 0.7 * q[0] - fx) ** 2 + (cy + 0.15 + 0.7 * q[1] - fy) ** 2) / (r * r);
            best = Math.max(best, (1 - d) * (0.6 + 0.4 * q[3]));
          }
        }
        out[y * S + x] = best;
      }
    }
    return out;
  };
  const a = layer(7);
  const b = layer(19);
  const c = layer(47);
  const h = new Float32Array(S * S);
  let mean = 0;
  for (let k = 0; k < h.length; k++) {
    h[k] = a[k] * 0.55 + b[k] * 0.3 + c[k] * 0.15;
    mean += h[k];
  }
  mean /= h.length;
  const at = (x: number, y: number) => h[((y + S) % S) * S + ((x + S) % S)];
  const u8 = (v: number) => Math.round(255 * Math.min(1, Math.max(0, v)));
  const d = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const k = y * S + x;
      d[k * 4] = u8(0.5 - (at(x + 1, y) - at(x - 1, y)) * 3.2);
      d[k * 4 + 1] = u8(0.5 - (at(x, y + 1) - at(x, y - 1)) * 3.2);
      d[k * 4 + 2] = u8(0.5 + (h[k] - mean) * 1.15);
      d[k * 4 + 3] = u8(0.5 + (a[(k * 7 + 31) % a.length] - 0.4) * 0.5);
    }
  }
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.colorSpace = THREE.NoColorSpace;
  t.needsUpdate = true;
  return t;
}

/** Köşe listesi: ağaç parçaları tek geometride toplanır. Birim: taç yarıçapı 1, boy 1. */
class Shape {
  readonly pos: number[] = [];
  readonly nor: number[] = [];
  readonly col: number[] = [];
  readonly uv: number[] = [];
  readonly idx: number[] = [];

  vert(x: number, y: number, z: number, nx: number, ny: number, nz: number, tone: number, u: number, v: number): number {
    const l = Math.hypot(nx, ny, nz) || 1;
    this.pos.push(x, y, z);
    this.nor.push(nx / l, ny / l, nz / l);
    this.col.push(tone, tone, tone);
    this.uv.push(u, v);
    return this.pos.length / 3 - 1;
  }

  /**
   * Kubbe ya da koni: halkalar (yükseklik, yarıçap, ton) ve tepe. cx, cz: öbeğin ortası. Doku konumu kutupsaldır (tepeden
   * kenara yay boyu): dikişsiz. Normal öbeğin ortasından dışa, biraz yukarı (yapraklar ışığı dağıtır).
   */
  cap(rings: [number, number, number][], top: number, seg: number, cx: number, cz: number, cy: number, up: number, wob: number, seed: number): void {
    const ids: number[][] = [];
    let arc = 0;
    let pr = 0;
    let py = top;
    const t = this.vert(cx, top, cz, cx * 0.25, 1, cz * 0.25, 1.06, cx, cz);
    for (let k = 0; k < rings.length; k++) {
      const [y, r, tone] = rings[k];
      arc += Math.hypot(r - pr, (y - py) * 1.2);
      pr = r;
      py = y;
      const row: number[] = [];
      for (let i = 0; i < seg; i++) {
        const an = ((i + (k & 1) * 0.5) / seg) * Math.PI * 2 + seed;
        const w = 1 + wob * (Math.sin(i * 2.4 + k * 1.7 + seed * 5) * 0.6 + Math.sin(i * 4.1 + k * 3.1 + seed * 9) * 0.4);
        const dx = Math.cos(an);
        const dz = Math.sin(an);
        const yy = y + wob * 0.14 * Math.sin(i * 3.3 + k * 2 + seed * 7);
        row.push(this.vert(cx + dx * r * w, yy, cz + dz * r * w, dx * r + cx * 0.35, (yy - cy) * 1.1 + up, dz * r + cz * 0.35, tone, cx + dx * arc, cz + dz * arc));
      }
      ids.push(row);
      if (!k) for (let i = 0; i < seg; i++) this.idx.push(t, row[(i + 1) % seg], row[i]);
      else {
        const p = ids[k - 1];
        for (let i = 0; i < seg; i++) {
          const j = (i + 1) % seg;
          // Halkalar yarım adım kaymış: köşegen yöne göre
          if (k & 1) this.idx.push(p[i], p[j], row[i], p[j], row[j], row[i]);
          else this.idx.push(p[i], row[j], row[i], p[i], p[j], row[j]);
        }
      }
    }
  }

  /** Gövde (dört yüz, tacın içine girer) ve tacın karanlık altı. */
  stem(r: number, y1: number, under: number): void {
    const o = this.pos.length / 3;
    for (let k = 0; k < 2; k++) {
      for (let i = 0; i < 4; i++) {
        const an = (i / 4) * Math.PI * 2;
        const q = r * (k ? 0.7 : 1);
        this.vert(Math.cos(an) * q, k ? y1 : -0.04, Math.sin(an) * q, Math.cos(an), 0, Math.sin(an), 1, 0, 0);
        // Örnek rengi yeşil: gövde rengi kahverengiye kaysın diye yeşili kısılır
        this.col.splice(-3, 3, 1.05, 0.55, 0.8);
      }
    }
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4;
      this.idx.push(o + i, o + 4 + i, o + j, o + j, o + 4 + i, o + 4 + j);
    }
    if (under <= 0) return;
    const c = this.vert(0, y1 + 0.06, 0, 0, -1, 0, 0.3, 0, 0);
    const ring = [0, 1, 2, 3, 4, 5].map((i) => this.vert(Math.cos(i * 1.0472) * under, y1, Math.sin(i * 1.0472) * under, 0, -1, 0, 0.42, 0, 0));
    for (let i = 0; i < 6; i++) this.idx.push(c, ring[i], ring[(i + 1) % 6]);
  }

  geometry(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.idx);
    return g;
  }
}

/** Yapraklı ağaç. Uzakta düzensiz kubbe (30 üçgen); yakında tepe öbeği ve çevresinde beş yan öbek, gövde (~120). */
function broadGeo(near: boolean): THREE.BufferGeometry {
  const s = new Shape();
  if (!near) {
    s.cap([[0.8, 0.6, 1.0], [0.5, 0.98, 0.86], [0.2, 0.9, 0.58]], 1, 6, 0, 0, 0.42, 0.5, 0.24, 0.4);
    return s.geometry();
  }
  s.cap([[0.84, 0.44, 1.0], [0.6, 0.62, 0.84]], 1, 6, 0.04, -0.03, 0.6, 0.4, 0.18, 0.2);
  for (let i = 0; i < 5; i++) {
    const an = (i / 5) * Math.PI * 2 + 0.3 * Math.sin(i * 2.7);
    const d = 0.5 + 0.06 * Math.sin(i * 4.3);
    const y = 0.74 + 0.07 * Math.sin(i * 3.1 + 1);
    const r = 0.47 + 0.05 * Math.sin(i * 5.7);
    s.cap([[y - 0.1, r * 0.72, 0.97], [y - 0.32, r, 0.8], [y - 0.5, r * 0.78, 0.54]], y, 5, Math.cos(an) * d, Math.sin(an) * d, y - 0.34, 0.45, 0.18, i * 1.3);
  }
  s.stem(0.07, 0.3, 0.8);
  return s.geometry();
}

/** İğne yapraklı: üst üste koniler (uzakta iki, yakında dört kat). */
function firGeo(near: boolean): THREE.BufferGeometry {
  const s = new Shape();
  const n = near ? 4 : 2;
  const seg = near ? 7 : 6;
  for (let k = 0; k < n; k++) {
    // Kat: alt kenarı geniş ve koyu, üstü bir üst katın içine girer
    const y0 = 0.1 + (k / n) * 0.8;
    const y1 = Math.min(1, y0 + 1.5 / n);
    const r = (1 - (k / n) * 0.92) * (near ? 1 : 0.96);
    s.cap([[y0, r, 0.7 + (0.2 * k) / n]], y1, seg, 0, 0, y0 - 0.5 * r, 0.3, 0.14, k * 0.45);
  }
  if (near) s.stem(0.08, 0.16, 0);
  return s.geometry();
}

/** Çalı: yere oturan alçak kubbe. */
function bushGeo(near: boolean): THREE.BufferGeometry {
  const s = new Shape();
  if (!near) s.cap([[0.62, 0.72, 0.9], [0, 0.95, 0.6]], 1, 6, 0, 0, 0.2, 0.35, 0.18, 0.7);
  else {
    s.cap([[0.72, 0.5, 0.95], [0, 0.72, 0.6]], 1, 6, -0.2, 0.1, 0.2, 0.3, 0.16, 0.2);
    s.cap([[0.5, 0.48, 0.9], [0, 0.66, 0.56]], 0.76, 5, 0.42, 0.22, 0.1, 0.3, 0.16, 1.4);
    s.cap([[0.44, 0.44, 0.88], [0, 0.62, 0.56]], 0.68, 5, 0.1, -0.46, 0.1, 0.3, 0.16, 2.9);
  }
  return s.geometry();
}

/** Halkadaki ağaç malzemesi: scenery.ts kurar (yaprak dokusu, bulut gölgesi, sis, kar ve aşağıdaki küçülme). */
export interface RingUniforms {
  /** Kameradan bu uzaklıkta boyalı taca dönüşür (m). */
  gtRing: { value: number };
  /** Blender modellerinin çizdiği yer: merkez (xz), ormandaki ve açık arazideki yarıçap; içindeki kubbeler atılır. */
  gtLeaf: { value: THREE.Vector4 };
}

/** Yaprak öbeği dokusu (ilk kullanımda üretilir). */
const clumpU = { gtClump: { value: null as THREE.Texture | null } };
let leafyClump: THREE.Texture | null = null;

/**
 * Kışın yaprak öbeği yerine ince dallar (2026-12-27): karlı taçta öbek dokusu yuvarlak beneklere dönüşüyor, tepeden bakınca
 * ağaçlar benekli top gibi duruyordu. Yapraklı ağaçta dal araları boştur (vBare).
 */
function clumpFor(winter: boolean): THREE.Texture {
  return winter ? leafMap('twig') : (leafyClump ??= clumpTexture());
}

/** Halkadaki taçların gölgelendiricisi: küçülme ve yaprak öbekleri. scenery.ts'in malzemesine eklenir. */
export function ringShader(shader: { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string }, u: RingUniforms): void {
  clumpU.gtClump.value ??= clumpFor(winterOn());
  Object.assign(shader.uniforms, u, clumpU);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nuniform float gtRing;\nuniform vec4 gtLeaf;\nuniform float snowOn;\nvarying vec2 vClump;\nvarying vec2 vClumpX;\nvarying float vBare;')
    .replace('#include <begin_vertex>', `#include <begin_vertex>\n${RING_VERTEX}`);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform sampler2D gtClump;\nvarying vec2 vClump;\nvarying vec2 vClumpX;\nvarying float vBare;')
    .replace('#include <color_fragment>', /* glsl */ `#include <color_fragment>
      // Biraz keskin düzeyden (bias): orta uzaklıkta kubbe çakıl gibi düz durmasın
      vec4 clump = texture2D( gtClump, vClump, - 0.9 );
      if ( clump.a < 0.24 * vBare ) discard;
      diffuseColor.rgb *= ( 0.3 + 1.4 * clump.b ) * mix( vec3( 1.0 ), vec3( 1.2, 1.0, 0.62 ), ( clump.a - 0.5 ) * ( 0.5 - 0.35 * snowOn ) );`)
    .replace('#include <normal_fragment_begin>', /* glsl */ `#include <normal_fragment_begin>
      // Öbeklerin kabarıklığı: kutupsal doku ekseni tepede dünya x/z'siyle, yanlarda yukarı-aşağı ile örtüşür
      vec2 cs = ( clump.rg - 0.5 ) * 1.5;
      vec2 cw = vec2( cs.x * vClumpX.x - cs.y * vClumpX.y, cs.x * vClumpX.y + cs.y * vClumpX.x );
      normal = normalize( normal + ( viewMatrix * vec4( cw.x, 0.0, cw.y, 0.0 ) ).xyz );`);
}

/** Köşe gölgelendiricisi: halka kenarında küçülme, Blender modellerinin yerinde atma. */
const RING_VERTEX = /* glsl */ `
  vec3 iPos = instanceMatrix[ 3 ].xyz;
  float gtD = distance( iPos, cameraPosition );
  // Örneğin türü renginde taşınır (LONE, BUSH)
  float gtKind = floor( instanceColor.r * 0.25 );
  vColor.r -= color.r * gtKind * 4.0;
  // Gövdenin köşe rengi yeşil tacı kahveye çevirir (stem); kışın dal rengi örnekte kızıla kaçıyordu
  if ( snowOn > 0.0 && color.g < color.r * 0.7 ) vColor.rgb = vec3( 0.07, 0.058, 0.05 );
  // Kışın yaprağını dökmüş ağaç: örnek rengi yeşil değil
  vBare = snowOn > 0.0 && instanceColor.g < instanceColor.r - gtKind * 4.0 ? 1.0 : 0.0;
  // Halkanın dış dörtte birinde her ağaç kendi uzaklığında, kısa yolda küçülüp boyalı tacına karışır
  float gtE = gtRing * ( 0.76 + 0.24 * fract( iPos.x * 0.731 + iPos.z * 0.417 ) );
  float gtK = 1.0 - smoothstep( gtE - gtRing * 0.06, gtE, gtD );
  gtK *= step( gtKind < 0.5 ? gtLeaf.z : gtKind < 1.5 ? gtLeaf.w : - 1.0, distance( iPos.xz, gtLeaf.xy ) );
  transformed *= gtK;
  // Yaprak öbekleri gerçek boyda (9 m'lik karo) ve her ağaçta başka yerden
  vec2 gtS = vec2( length( instanceMatrix[ 0 ].xyz ), length( instanceMatrix[ 2 ].xyz ) );
  vClump = uv * gtS / 9.0 + fract( iPos.xz * 0.0137 );
  vClumpX = normalize( instanceMatrix[ 0 ].xz );
`;

export class GroundTrees {
  readonly group = new THREE.Group();
  private readonly tiles = new Map<string, Tile>();
  private readonly geoFar: THREE.BufferGeometry[];
  private readonly geoNear: THREE.BufferGeometry[];
  private ring = 1100;
  private nearR = 300;
  private keep: (x: number, z: number) => boolean = () => false;
  /** Karo eklendi, yenilendi: Blender ağaçları yeniden toplanmalı. */
  version = 0;

  constructor(private readonly mat: THREE.Material) {
    this.geoFar = [broadGeo(false), firGeo(false), bushGeo(false)];
    this.geoNear = [broadGeo(true), firGeo(true), bushGeo(true)];
    still(this.group);
  }

  /** Halka yarıçapı ve ince modellerin uzaklığı (m); keep: ağaç konmayacak yer (çiftlik). */
  configure(ring: number, nearR: number, keep: (x: number, z: number) => boolean): void {
    this.ring = ring;
    this.nearR = nearR;
    this.keep = keep;
  }

  clear(): void {
    for (const t of this.tiles.values()) this.drop(t);
    this.tiles.clear();
    this.version++;
  }

  private drop(t: Tile): void {
    for (const p of t.parts) {
      this.group.remove(p.mesh);
      p.mesh.dispose();
      for (const g of p.shape) unshare(g);
    }
  }

  /** Örtü ya da arazi değişti: o karolar yeniden kurulur (eskisi yenisi hazır olana dek kalır). */
  touch(x0: number, z0: number, x1: number, z1: number): void {
    for (const t of this.tiles.values()) if (t.x < x1 && t.x + TILE > x0 && t.z < z1 && t.z + TILE > z0) t.stale = true;
  }

  /** Karoları kameraya göre üret, göster, bırak. ms: bu karede üretime ayrılan süre (Infinity: hepsi). */
  update(cam: THREE.Vector3, show: boolean, ms: number): void {
    if (clumpU.gtClump.value) clumpU.gtClump.value = clumpFor(winterOn());
    this.group.visible = show;
    if (!show) return;
    const R = this.ring;
    const agl = Math.max(0, cam.y - groundLevel(cam.x, cam.z));
    const flat = agl < R ? Math.sqrt(R * R - agl * agl) : 0;
    const want: [number, number, number][] = [];
    if (flat > 0) {
      const i0 = Math.floor((cam.x - flat) / TILE);
      const i1 = Math.floor((cam.x + flat) / TILE);
      const j0 = Math.floor((cam.z - flat) / TILE);
      const j1 = Math.floor((cam.z + flat) / TILE);
      for (let j = j0; j <= j1; j++) {
        for (let i = i0; i <= i1; i++) {
          const d = rect(cam.x, cam.z, i * TILE, j * TILE);
          if (d > flat) continue;
          const t = this.tiles.get(`${i}|${j}`);
          if (!t || t.stale) want.push([d + (t ? R * 0.5 : 0), i, j]);
        }
      }
    }
    if (want.length) {
      want.sort((a, b) => a[0] - b[0]);
      const t0 = performance.now();
      for (const [, i, j] of want) {
        const key = `${i}|${j}`;
        const old = this.tiles.get(key);
        if (old) this.drop(old);
        this.tiles.set(key, this.build(i, j));
        this.version++;
        if (performance.now() - t0 > ms) break;
      }
    }
    for (const [key, t] of this.tiles) {
      const d = Math.hypot(rect(cam.x, cam.z, t.x, t.z), agl);
      if (d > R + TILE * 2) {
        this.drop(t);
        this.tiles.delete(key);
        this.version++;
        continue;
      }
      for (const p of t.parts) {
        p.mesh.visible = d < R;
        p.mesh.geometry = p.shape[d < this.nearR ? 1 : 0];
      }
    }
  }

  /** Blender modellerinin çizeceği ağaçlar: ormandakiler woodR, tek ağaçlar loneR içinde (yatay, m). */
  collect(cam: THREE.Vector3, woodR: number, loneR: number): LeafTree[] {
    const out: LeafTree[] = [];
    for (const t of this.tiles.values()) {
      const d = rect(cam.x, cam.z, t.x, t.z);
      if (d < woodR) for (const w of t.wood) if ((w.x - cam.x) ** 2 + (w.z - cam.z) ** 2 < woodR * woodR) out.push(w);
      if (d < loneR) for (const w of t.lone) if ((w.x - cam.x) ** 2 + (w.z - cam.z) ** 2 < loneR * loneR) out.push(w);
    }
    return out;
  }

  private build(ti: number, tj: number): Tile {
    const x0 = ti * TILE;
    const z0 = tj * TILE;
    const tile: Tile = { x: x0, z: z0, parts: [], wood: [], lone: [], stale: false };
    const mats: number[][] = Array.from({ length: LISTS }, () => []);
    const cols: number[][] = Array.from({ length: LISTS }, () => []);
    const put = (k: number, kind: number, x: number, z: number, r: number, h: number, yaw: number, c: THREE.Color, sink = 0.4) => {
      _p.set(x, groundLevel(x, z) - sink, z);
      _q.setFromAxisAngle(UP, yaw);
      // En ve boy ağaçtan ağaca biraz değişir
      const e = (yaw * 7.3) % 1;
      _s.set(r * (0.92 + 0.16 * e), h, r * (1.08 - 0.16 * e));
      _m.compose(_p, _q, _s);
      mats[k].push(..._m.elements);
      cols[k].push(Math.min(c.r, 0.99) + kind, c.g, c.b);
    };
    const done = (): Tile => {
      for (let k = 0; k < LISTS; k++) {
        const n = cols[k].length / 3;
        if (!n) continue;
        const shape: [THREE.BufferGeometry, THREE.BufferGeometry] = [share(this.geoFar[k]), share(this.geoNear[k])];
        const mesh = new THREE.InstancedMesh(shape[0], this.mat, n);
        (mesh.instanceMatrix.array as Float32Array).set(mats[k]);
        mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cols[k]), 3);
        mesh.computeBoundingSphere();
        mesh.visible = false;
        this.group.add(mesh);
        freeze(mesh);
        tile.parts.push({ mesh, shape });
      }
      return tile;
    };
    const hue = pineSeason.winter ? WINTER : SUMMER;
    const lim = MAP_HALF - 20;
    if (x0 > lim || z0 > lim || x0 + TILE < -lim || z0 + TILE < -lim) return done();
    const circles = clearCircles(x0 - 20, z0 - 20, x0 + TILE + 20, z0 + TILE + 20);
    // Ağaçlar yapının ağaçsız dairesinin (wood), çalı ve meyve bahçesi yalnız tabanının (r) dışında
    const free = (x: number, z: number, pad: number, tree = false): boolean => {
      for (const c of circles) {
        const r = tree ? c.wood ?? c.r : c.r;
        if ((x - c.x) ** 2 + (z - c.z) ** 2 < (r + pad - (tree ? openWobble(x, z, r) : 0)) ** 2) return false;
      }
      return !this.keep(x, z);
    };
    // Karo ormansız ve tarlasızsa yalnız tek ağaçlar
    let anyWood = false;
    let anyField = false;
    for (let a = 0; a <= 4; a++) {
      for (let b = 0; b <= 4; b++) {
        const x = x0 + (a / 4) * TILE;
        const z = z0 + (b / 4) * TILE;
        if (coverLin(x, z, 1) > 0.1) anyWood = true;
        if (coverLin(x, z, 0) > 0.01) anyField = true;
      }
    }
    if (anyWood) {
      for (let j = tj * TC; j < (tj + 1) * TC; j++) {
        for (let i = ti * TC; i < (ti + 1) * TC; i++) {
          const x = (i + 0.5 + (cell(i, j, 0) - 0.5) * 0.62) * CROWN_CELL;
          const z = (j + 0.5 + (cell(i, j, 1) - 0.5) * 0.62) * CROWN_CELL;
          if (wood(x, z) < WOOD_EDGE) continue;
          const h = groundLevel(x, z);
          if (h < 4 || !free(x, z, WOOD_PAD, true)) continue;
          const con = cell(i + 37, j + 11, 0) < pineShare(h, x, z);
          const hz = cell(i, j, 2);
          const top = 0.65 + 0.35 * cell(i, j, 3);
          const tx = cell(i + 37, j + 11, 2);
          const ty = cell(i + 37, j + 11, 3);
          if (con) _c.copy(hue.fir);
          else _c.copy(hue.broadA).lerp(hue.broadB, smoothstep(0.25, 0.8, noise(x / 340 + 3, z / 340 + 3, 0) * 0.55 + noise(x / 70, z / 70, 2) * 0.45));
          // Boyacının tonu; kubbenin yan yüzleri karanlıkta kaldığı için açılır (ton.cjs ile ölçüldü)
          _c.multiplyScalar((0.74 + 0.36 * ty) * (con ? 1.2 : 1.35));
          if (!con && tx > 0.78) {
            // Kışın: yaprağını dökmemiş meşe, biraz sıcak
            const k = hue === WINTER ? 0.6 : 1;
            _c.r *= 1 + 0.14 * k;
            _c.g *= 1 + 0.03 * k;
            _c.b *= 1 - 0.2 * k;
          }
          const R = (con ? 0.34 + 0.2 * hz : 0.44 + 0.4 * hz * hz) * CROWN_CELL;
          const H = (con ? 23 : 19) * top;
          put(con ? 1 : 0, 0, x, z, R, H, ty * 6.283, _c);
          tile.wood.push({ x, z, yaw: ty * 6.283, height: H, radius: R, conifer: con, r: _c.r, g: _c.g, b: _c.b });
        }
      }
    }
    // Açık arazide tek ağaçlar
    for (let j = Math.floor(z0 / LONE_CELL); j * LONE_CELL < z0 + TILE; j++) {
      for (let i = Math.floor(x0 / LONE_CELL); i * LONE_CELL < x0 + TILE; i++) {
        const x = (i + 0.28 + 0.44 * cell(i + 9, j + 1, 0)) * LONE_CELL;
        const z = (j + 0.28 + 0.44 * cell(i + 9, j + 1, 1)) * LONE_CELL;
        if (x < x0 || x >= x0 + TILE || z < z0 || z >= z0 + TILE) continue;
        if (cell(i + 21, j + 5, 0) > coverLin(x, z, 1) * 0.8 || coverLin(x, z, 2) > 0.3 || wood(x, z) > WOOD_EDGE) continue;
        const h = groundLevel(x, z);
        if (h < 7 || h > 1750 || !free(x, z, WOOD_PAD, true)) continue;
        if (anyField && coverLin(x, z, 0) > 0.012 && farmed(parcel(x, z))) continue;
        const R = LONE_CELL * (0.11 + 0.07 * cell(i + 21, j + 5, 1));
        const con = cell(i + 9, j + 1, 2) < pineShare(h, x, z);
        const ton = cell(i + 21, j + 5, 2);
        if (con) _c.copy(hue.fir).multiplyScalar(1.1 + 0.3 * ton);
        else _c.copy(hue.loneA).lerp(hue.loneB, ton).multiplyScalar(1.3);
        const H = (con ? 3.4 : 2.5) * R * (0.9 + 0.25 * cell(i + 9, j + 1, 3));
        const yaw = ton * 6.283;
        put(con ? 1 : 0, LONE, x, z, con ? R * 0.75 : R, H, yaw, _c, 0.2);
        tile.lone.push({ x, z, yaw, height: H, radius: con ? R * 0.75 : R, conifer: con, r: _c.r, g: _c.g, b: _c.b });
      }
    }
    if (anyField) this.farmland(x0, z0, put, free, tile, hue);
    return done();
  }

  /** Tarlalar: çit boyunca çalılar ve ağaçlar, meyve bahçeleri. */
  private farmland(
    x0: number, z0: number, put: (k: number, kind: number, x: number, z: number, r: number, h: number, yaw: number, c: THREE.Color, sink?: number) => void,
    free: (x: number, z: number, pad: number) => boolean, tile: Tile, hue: Hues,
  ): void {
    const S = 6.5;
    const trees = new Set<number>();
    for (let j = Math.floor(z0 / S); j * S < z0 + TILE; j++) {
      for (let i = Math.floor(x0 / S); i * S < x0 + TILE; i++) {
        const u = cell(i + 3, j + 71, 0);
        const v = cell(i + 3, j + 71, 1);
        const x = (i + u) * S;
        const z = (j + v) * S;
        if (x < x0 || x >= x0 + TILE || z < z0 || z >= z0 + TILE || coverLin(x, z, 0) < 0.03 || coverLin(x, z, 2) > 0.45) continue;
        const p = parcel(x, z);
        if (p.id[3] > ORCHARD_MIN && p.dOut > 5 && farmed(p)) {
          // Meyve bahçesi: boyacının sıraları (şerit yönünde 9 m aralık)
          const a = Math.floor((-p.dz * x + p.dx * z) / ORCHARD_CELL);
          const b = Math.floor((p.dx * x + p.dz * z) / ORCHARD_CELL);
          const key = a * 65536 + b;
          if (trees.has(key)) continue;
          trees.add(key);
          const h = 0.5 + (cell(a, b, 1) - 0.5) * 0.12;
          const g = 0.5 + (cell(a, b, 2) - 0.5) * 0.12;
          const ou = (a + h) * ORCHARD_CELL;
          const ov = (b + g) * ORCHARD_CELL;
          const ox = -p.dz * ou + p.dx * ov;
          const oz = p.dx * ou + p.dz * ov;
          if (!free(ox, oz, 2)) continue;
          const R = (0.26 + 0.1 * cell(a, b, 0)) * ORCHARD_CELL;
          put(2, BUSH, ox, oz, R, 4.2 + 1.6 * cell(a, b, 3), u * 6.283, _c.copy(hue.orchard).multiplyScalar(1.15 + 0.35 * cell(a, b, 3)), 0.1);
          continue;
        }
        if (p.dOut > 4.5 || p.eid < TRACK_MAX || p.eid > HEDGE_MAX || hedgeGap(x, z) < 0.36) continue;
        const bx = x + p.ex * (p.dOut - 1.5 + 3 * v);
        const bz = z + p.ez * (p.dOut - 1.5 + 3 * v);
        const ex = p.ex;
        const ez = p.ez;
        const own = farmed(p);
        if (!own && !farmed(parcel(bx + ex * 6, bz + ez * 6))) continue;
        if (groundLevel(bx, bz) < 7 || !free(bx, bz, 3)) continue;
        const w = cell(i + 91, j + 7, 0);
        const ton = cell(i + 91, j + 7, 1);
        if (w < 0.07) {
          // Çitin içinden yükselen ağaç
          const R = 3.6 + 2.2 * ton;
          const H = R * (2.4 + 0.4 * v);
          _c.copy(hue.loneA).lerp(hue.loneB, ton).multiplyScalar(1.3);
          put(0, LONE, bx, bz, R, H, u * 6.283, _c, 0.2);
          tile.lone.push({ x: bx, z: bz, yaw: u * 6.283, height: H, radius: R, conifer: false, r: _c.r, g: _c.g, b: _c.b });
        } else if (w < 0.8) {
          const R = 2 + 1.5 * ton;
          put(2, BUSH, bx, bz, R, R * (0.95 + 0.5 * v), u * 6.283, _c.copy(hue.hedgeA).lerp(hue.hedgeB, ton).multiplyScalar(1.3), 0.2);
        }
      }
    }
  }
}

/**
 * Aynı köşeleri kullanan ayrı geometri: ekran kartındaki köşe düzeni (VAO) karoya özel kalır, her çizimde baştan kurulmaz. Tek
 * geometriyi paylaşan onlarca örnekli ağda three.js bütün öznitelikleri çizim başına yeniden bağlıyordu.
 */
function share(g: THREE.BufferGeometry): THREE.BufferGeometry {
  const o = new THREE.BufferGeometry();
  o.attributes = g.attributes;
  o.index = g.index;
  return o;
}

/** Paylaşılan köşeler silinmeden bırak. */
function unshare(g: THREE.BufferGeometry): void {
  g.attributes = {};
  g.index = null;
  g.dispose();
}

/** Noktanın karoya yatay uzaklığı. */
function rect(x: number, z: number, x0: number, z0: number): number {
  return Math.hypot(Math.max(x0 - x, 0, x - x0 - TILE), Math.max(z0 - z, 0, z - z0 - TILE));
}
