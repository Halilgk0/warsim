// Kuşlar (2026-12-27, kullanıcı: "haritaya biraz daha iyi ambiyans"): kameranın çevresinde gündüz uçan sürüler. Yalnız görüntü;
// simülasyon kuşu bilmez, uçağa çarpmaz.
//
// - Türler yere göre: kıyıda ve suda martı (dağınık, süzülerek döner), tarla ve orman kenarında ekin kargası (gevşek, dönen
//   sürü), kanyonda sıcak havada çember çizen iki üç yırtıcı, belediyenin çevresinde güvercin (sık, birlikte döner), arada bir
//   yüksekten geçen kaz katarı (V). Yerleri haritadan tohumlu: aynı yerde hep aynı sürü. Kışın daha az.
// - Kuşun yolu, yönü, dönüşteki yatışı ve kanadı köşe gölgelendiricisinde saatten hesaplanır; işlemci yalnız sürünün merkezini
//   taşır. Bütün kuşlar tek çizim çağrısı, kuş başına 32 üçgen.
// - Alçaktan geçen uçak ve yakındaki patlama sürüyü ürkütür: dağılıp yükselir, uzaklaşır, sonra toplanır. Ormanda patlayan bomba
//   ağaçlardaki kargaları kaldırır.
// - Yakında gerçeğinden biraz iri; uzaklaşınca birkaç piksellik benek kalacak kadar irileşir, ~2 km'de kaybolur. Strateji
//   görünümünde yok.

import * as THREE from 'three';
import type { World } from '../sim/world';
import { MAP_HALF } from '../sim/mapData';
import { groundLevel, terrainHeight, terrainMap } from '../sim/terrain';
import { mulberry32, smoothstep } from '../core/math';
import { linkAtmosphere } from './atmosphere';
import { fieldGrid, forestGrid, sampleGrid, slopeGrid } from './landcover';

const ROOK = 0;
const GULL = 1;
const GOOSE = 2;
const RAPTOR = 3;
const PIGEON = 4;
const KIND_N = 5;

/** Kanat kesitleri omuz, bilek, uç: yana uzaklık, ön kenar, arka kenar (m). Gövde halkaları burun, baş, göğüs, sağrı, kuyruk. */
interface Shape {
  wing: [number, number, number][];
  nose: number;
  head: [number, number];
  chest: [number, number];
  rump: [number, number];
  tail: [number, number];
}

/** Gerçek ölçüler (m): ekin kargası 92 cm, gümüş martı 140 cm, boz kaz 164 cm, kaya kartalı boyunda yırtıcı 236 cm, güvercin 68 cm kanat açıklığı. */
const SHAPES: Shape[] = [
  { wing: [[0.04, 0.085, -0.085], [0.21, 0.12, -0.1], [0.46, 0.045, -0.08]], nose: 0.25, head: [0.17, 0.036], chest: [0.05, 0.062], rump: [-0.1, 0.04], tail: [-0.25, 0.06] },
  { wing: [[0.045, 0.085, -0.085], [0.3, 0.14, -0.04], [0.7, -0.08, -0.12]], nose: 0.31, head: [0.22, 0.046], chest: [0.06, 0.076], rump: [-0.14, 0.045], tail: [-0.29, 0.065] },
  { wing: [[0.06, 0.13, -0.12], [0.36, 0.15, -0.1], [0.82, -0.01, -0.07]], nose: 0.56, head: [0.46, 0.036], chest: [0.1, 0.1], rump: [-0.2, 0.07], tail: [-0.36, 0.07] },
  { wing: [[0.07, 0.2, -0.24], [0.58, 0.25, -0.22], [1.18, 0.12, -0.17]], nose: 0.42, head: [0.32, 0.056], chest: [0.08, 0.11], rump: [-0.22, 0.07], tail: [-0.52, 0.17] },
  { wing: [[0.04, 0.07, -0.07], [0.16, 0.09, -0.05], [0.34, -0.01, -0.045]], nose: 0.17, head: [0.12, 0.03], chest: [0.03, 0.06], rump: [-0.08, 0.04], tail: [-0.18, 0.055] },
];

/** Uçuş: hız (m/sn), kanat çırpışı (Hz), genliği (rad), çırptığı sürenin payı (gerisi süzülür), durgun kanat açıları (omuz, bilek). */
const FLIGHT: [number, number, number, number, number, number][] = [
  [11, 3.3, 0.72, 0.72, 0.1, -0.06],
  [10, 2.6, 0.62, 0.32, 0.2, -0.16],
  [17, 3.4, 0.58, 1.0, 0.06, -0.05],
  [12.5, 1.5, 0.5, 0.05, 0.1, 0.1],
  [15, 5.2, 0.85, 0.86, 0.16, 0],
];

/** Renkler (sRGB): gaga, baş, gövde, kuyruk, kanat, kanat ucu. */
const COLOURS: number[][] = [
  [0x7d766c, 0x1a1b20, 0x18191e, 0x15161a, 0x1c1e25, 0x101114],
  [0xd6b04c, 0xf4f4f0, 0xf6f6f2, 0xf2f2ee, 0xb4bcc4, 0x33363b],
  [0xcf8a4e, 0x6a5f52, 0x8b7f6f, 0xd9d4c9, 0x7d7365, 0x37332e],
  [0x574730, 0x8a6b40, 0x4b3927, 0x3f3125, 0x4f3d2b, 0x221b15],
  [0x55504a, 0x5d6876, 0x8f99a6, 0x68727e, 0xadb6c0, 0x474f59],
];

/** Kaliteye göre: en çok sürü, sürüdeki kuş çarpanı, görüldüğü uzaklık (m). */
const LEVELS = [
  { flocks: 2, k: 0.35, far: 900 },
  { flocks: 5, k: 0.7, far: 1600 },
  { flocks: 8, k: 1, far: 2200 },
];
/** Gölgelendiricideki sürü yuvası (kaz katarı ve patlamanın kaldırdıkları dahil). */
const SLOTS = 11;
const CAP = 720;
/** Sürü yerlerinin ızgarası (m). */
const CELL = 1500;

interface Flock {
  kind: number;
  n: number;
  /** Yuvasının yeri; merkez çevresinde amp yarıçapında yavaşça gezer. */
  hx: number;
  hz: number;
  amp: number;
  drift: number;
  /** Sürünün yarıçapı ve yerden yüksekliği (m). */
  r: number;
  h: number;
  seed: number;
  /** Kuşların sabit sayıları (3 × n). */
  birds: Float32Array;
  /** Şu anki merkez ve hızı. */
  x: number;
  y: number;
  z: number;
  vx: number;
  vz: number;
  ground: number;
  groundAt: number;
  /** Ürküntü 0..1, kaçış yönü, yuvadan uzaklaştığı kayma, dağılma. */
  panic: number;
  fx: number;
  fz: number;
  ox: number;
  oz: number;
  spread: number;
  /** Geçici sürü (kaz katarı, patlamanın kaldırdığı kargalar): başladığı an ve ömrü (sn); yerleşikte 0. */
  born: number;
  life: number;
}

function flock(kind: number, x: number, z: number, n: number, seed: number, r: number, h: number, amp: number, drift: number): Flock {
  const rng = mulberry32(seed);
  const birds = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    if (kind === GOOSE) {
      // Katar: öncü, sonra bir sağa bir sola; bir kol biraz uzun
      const long = i > n * 0.8;
      birds[i * 3] = i === 0 ? 0 : long ? Math.ceil(n * 0.4) + (i - Math.floor(n * 0.8)) : Math.ceil(i / 2);
      birds[i * 3 + 1] = i === 0 ? 0 : long ? 1 : i % 2 ? 1 : -1;
      birds[i * 3 + 2] = rng();
    } else for (let k = 0; k < 3; k++) birds[i * 3 + k] = rng();
  }
  return {
    kind, n, hx: x, hz: z, amp, drift, r, h, seed, birds, x, y: 0, z, vx: 0, vz: 0, ground: 0, groundAt: -1e9,
    panic: 0, fx: 0, fz: 0, ox: 0, oz: 0, spread: 0, born: 0, life: 0,
  };
}

/** Kuşun köşeleri: tür başına aynı üçgenler, farklı yerler. */
function birdGeometry(): THREE.InstancedBufferGeometry {
  const at: number[][] = SHAPES.map((s) => {
    const p: number[] = [0, 0, s.nose];
    for (const [z, r] of [s.head, s.chest, s.rump]) p.push(0, r, z, r, 0, z, 0, -r, z, -r, 0, z);
    const [tz, tw] = s.tail;
    p.push(tw, 0.004, tz + tw * 0.25, 0, 0.004, tz, -tw, 0.004, tz + tw * 0.25);
    for (const side of [1, -1]) for (const [x, f, b] of s.wing) p.push(side * x, s.chest[1] * 0.45, f, side * x, s.chest[1] * 0.45, b);
    return p;
  });
  const tris: number[] = [];
  for (let i = 0; i < 4; i++) {
    const j = (i + 1) % 4;
    tris.push(0, 1 + i, 1 + j);
    for (const a of [1, 5]) tris.push(a + i, a + 4 + i, a + 4 + j, a + i, a + 4 + j, a + j);
  }
  // Kuyruk yelpazesi: sağrı halkasının üstü, yanları
  tris.push(9, 13, 14, 9, 14, 15, 10, 13, 9, 12, 9, 15);
  for (const w of [16, 22]) tris.push(w, w + 1, w + 3, w, w + 3, w + 2, w + 2, w + 3, w + 5, w + 2, w + 5, w + 4);
  // Renk sırası ve kanat mı: gaga, baş, gövde, sağrı, kuyruk, kanat, kanat ucu
  const tint = [0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 4, 4, 4, 4, 5, 5];
  const part = new Float32Array(28 * 2);
  const nor = new Float32Array(28 * 3);
  for (let i = 0; i < 28; i++) {
    part[i * 2] = tint[i];
    part[i * 2 + 1] = i >= 16 ? 1 : 0;
    // Gövdede dışa, kanat ve kuyrukta yukarı
    if (i >= 1 && i <= 12) {
      const q = (i - 1) % 4;
      nor.set([[0, 1, 0], [1, 0, 0], [0, -1, 0], [-1, 0, 0]][q], i * 3);
    } else nor.set(i === 0 ? [0, 0, 1] : [0, 1, 0], i * 3);
  }
  const g = new THREE.InstancedBufferGeometry();
  g.setIndex(tris);
  at.forEach((p, i) => g.setAttribute(i ? `bAt${i}` : 'position', new THREE.Float32BufferAttribute(p, 3)));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('bPart', new THREE.BufferAttribute(part, 2));
  return g;
}

const F = (v: number): string => v.toFixed(4);

const VS_PARS = /* glsl */ `
  attribute vec3 bAt1;
  attribute vec3 bAt2;
  attribute vec3 bAt3;
  attribute vec3 bAt4;
  attribute vec2 bPart;
  attribute vec4 bird;
  uniform vec4 bCen[ ${SLOTS} ];
  uniform vec4 bWay[ ${SLOTS} ];
  uniform vec4 bNow[ ${SLOTS} ];
  uniform vec3 bTint[ ${KIND_N * 6} ];
  uniform vec2 bSee;
  varying vec3 vBird;
  // Hız, çırpış (Hz), genlik, çırpma payı; omuz ve bilek açısı, omuzun ve bileğin yeri
  const vec4 B_FLY[ ${KIND_N} ] = vec4[ ${KIND_N} ]( ${FLIGHT.map((f) => `vec4( ${f.slice(0, 4).map(F).join(', ')} )`).join(', ')} );
  const vec4 B_WING[ ${KIND_N} ] = vec4[ ${KIND_N} ]( ${FLIGHT.map((f, i) => `vec4( ${F(f[4])}, ${F(f[5])}, ${F(SHAPES[i].wing[0][0])}, ${F(SHAPES[i].wing[1][0])} )`).join(', ')} );

  /** Kuşun sürü merkezine göre yeri (m), t anında. */
  vec3 birdAt( float t, int kind, vec4 way, vec4 now, vec3 s ) {
    if ( kind == ${GOOSE} ) {
      // Katar: herkes öndekinin gerisinde ve yanında; aralıklar yavaşça oynar
      vec2 f = normalize( now.xy );
      float back = -1.9 * s.x + 0.45 * sin( t * 0.5 + s.z * 40.0 ) - now.w * s.x * 1.2;
      float side = s.y * ( 1.7 * s.x + 0.35 * sin( t * 0.37 + s.z * 60.0 ) );
      return vec3( f.x * back - f.y * side, 0.5 * sin( t * 0.43 + s.z * 50.0 ) + now.w * 9.0 * s.z, f.y * back + f.x * side );
    }
    float v = B_FLY[ kind ].x;
    // Güvercin sürüsü sıkıdır: hepsi aynı çemberi birlikte döner. Ötekiler kendi çemberinde
    float tight = kind == ${PIGEON} ? 1.0 : 0.0;
    float own = way.x * ( 0.32 + 0.68 * sqrt( s.x ) );
    float r0 = mix( own, way.x, tight );
    float turn = kind == ${GULL} && s.z > 0.55 ? -1.0 : 1.0;
    float a = turn * v / r0 * t + mix( s.y * 6.2832, s.y * 0.5, tight );
    float r = r0 * ( 1.0 + 0.2 * sin( t * 0.23 + s.z * 9.0 ) );
    vec2 c = 0.42 * way.x * ( 1.0 - tight ) * vec2( sin( t * 0.071 + s.z * 31.0 ), cos( t * 0.057 + s.x * 23.0 ) );
    c += tight * vec2( s.x - 0.5, s.z - 0.5 ) * 0.42 * way.x;
    // Ürken sürü açılır ve yükselir
    r *= 1.0 + now.w * ( 0.5 + 1.3 * s.z );
    float y = way.y * ( s.z - 0.5 + 0.3 * sin( t * 0.29 + s.y * 19.0 ) ) + now.w * ( 8.0 + 30.0 * s.x );
    return vec3( c.x + r * cos( a ), y, c.y + r * sin( a ) );
  }
`;

const VS_NORMAL = /* glsl */ `
  int bSlot = int( bird.x + 0.5 );
  vec4 bC = bCen[ bSlot ];
  vec4 bW = bWay[ bSlot ];
  vec4 bN = bNow[ bSlot ];
  int bK = int( bW.w + 0.5 );
  vec3 bS = bird.yzw;
  float bT = bW.z;
  vec3 bP = birdAt( bT, bK, bW, bN, bS );
  vec3 bP0 = birdAt( bT - 0.22, bK, bW, bN, bS );
  vec3 bP1 = birdAt( bT + 0.22, bK, bW, bN, bS );
  // Yön ve dönüşteki yatış yoldan: hız ile ivmenin yanal payı
  vec3 bV = ( bP1 - bP0 ) / 0.44 + vec3( bN.x, 0.0, bN.y );
  vec3 bA = ( bP1 - 2.0 * bP + bP0 ) / 0.0484;
  bV.y *= 0.6;
  vec3 bFwd = normalize( bV );
  vec3 bSide = normalize( vec3( bFwd.z, 0.0, - bFwd.x ) );
  float bBank = clamp( atan( dot( bA, bSide ), 9.81 ), -1.0, 1.0 );
  vec3 bUp0 = cross( bFwd, bSide );
  vec3 bUp = bUp0 * cos( bBank ) + bSide * sin( bBank );
  bSide = cross( bUp, bFwd );
  // Kanat: birkaç çırpış, sonra süzülüş; ürkünce hep çırpar. Bilek omuzun gerisinden gelir
  vec4 bF = B_FLY[ bK ];
  vec4 bG = B_WING[ bK ];
  float bBeat = smoothstep( 1.0 - bF.w - 0.12, 1.0 - bF.w + 0.12, 0.5 + 0.5 * sin( bT * ( 0.55 + 0.3 * bS.z ) + bS.z * 47.0 ) );
  bBeat = max( bBeat, clamp( bN.w * 2.0, 0.0, 1.0 ) );
  if ( bF.w > 0.99 ) bBeat = 1.0;
  float bPh = 6.2832 * bF.y * ( 0.92 + 0.16 * bS.z ) * bT + bS.z * 71.0;
  float bInner = bG.x + bF.z * bBeat * ( sin( bPh ) + 0.12 );
  float bOuter = bInner + bG.y + bF.z * 0.75 * bBeat * sin( bPh - 1.0 );
  vec3 bQ = bK == 0 ? position : bK == 1 ? bAt1 : bK == 2 ? bAt2 : bK == 3 ? bAt3 : bAt4;
  vec3 bNr = objectNormal;
  // Uzaklık: yakında gerçeğin 1,3 katı, uzakta ~12 piksel genişlikte kalana dek (en çok 4 kat) irileşir; görüş sınırında küçülüp kaybolur
  float bDist = length( bC.xyz + bP );
  // Göze gelen boy (m): martı ve güvercin açık renk ve ince, biraz daha iri tutulur
  float bSpan = bK == 0 ? 0.92 : bK == 1 ? 0.95 : bK == 2 ? 1.5 : bK == 3 ? 2.2 : 0.56;
  float bGrow = clamp( bDist * bSee.x * 12.0 / bSpan, 1.3, 2.0 + 2.2 * smoothstep( 120.0, 900.0, bDist ) );
  if ( bPart.y > 0.5 ) {
    float bs = sign( bQ.x );
    float bx = abs( bQ.x );
    float bi = min( bx, bG.w ) - bG.z;
    // Yukarı kalkarken el içeri toplanır
    float bo = max( bx - bG.w, 0.0 ) * ( 1.0 - 0.28 * bBeat * smoothstep( 0.0, 1.0, cos( bPh ) ) );
    float bAng = bx > bG.w + 1e-4 ? bOuter : bInner;
    bQ.y += bi * sin( bInner ) + bo * sin( bOuter );
    bQ.x = bs * ( bG.z + bi * cos( bInner ) + bo * cos( bOuter ) );
    // Benek hâlinde kanat bir pikselden ince kalmasın
    bQ.z *= 1.0 + 0.2 * ( bGrow - 1.3 );
    bNr = vec3( - bs * sin( bAng ), cos( bAng ), 0.0 );
  }
  bQ.y -= 0.05 * bSpan * bBeat * sin( bPh );
  float bShow = smoothstep( bS.z * 0.75, bS.z * 0.75 + 0.25, bN.z ) * ( 1.0 - smoothstep( bSee.y * 0.8, bSee.y, bDist ) );
  bQ *= bGrow * bShow;
  vec3 bAll = bC.xyz + bP + bSide * bQ.x + bUp * bQ.y + bFwd * bQ.z;
  vec3 transformedNormal = mat3( viewMatrix ) * ( bSide * bNr.x + bUp * bNr.y + bFwd * bNr.z );
  vBird = bTint[ bK * 6 + int( bPart.x + 0.5 ) ];
`;

const _frustum = new THREE.Frustum();
const _m = new THREE.Matrix4();
const _ball = new THREE.Sphere();

/** Yer bir sürüye uygun mu: türü, değilse -1. Kıyı ve su martı, tarla ve orman kenarı karga, kanyonda dik yamaç yırtıcı. */
function kindAt(x: number, z: number): number {
  if (Math.abs(x) > MAP_HALF - 500 || Math.abs(z) > MAP_HALF - 500) return -1;
  const h = terrainHeight(x, z);
  if (terrainMap.id === 'kanyon') return h > 0 && sampleGrid(slopeGrid, x, z) > 0.28 ? RAPTOR : -1;
  let wet = h < 0.5 ? 1 : 0;
  let dry = 1 - wet;
  for (let i = 0; i < 4; i++) {
    const a = (i * Math.PI) / 2 + 0.6;
    if (terrainHeight(x + Math.cos(a) * 420, z + Math.sin(a) * 420) < 0.5) wet++;
    else dry++;
  }
  // Martı suyun ve kumsalın üstünde; karada, içeride değil
  if (wet && dry && h < 6) return GULL;
  if (h < 0.5) return -1;
  const wood = sampleGrid(forestGrid, x, z);
  return h < 900 && ((wood > 0.08 && wood < 0.5) || sampleGrid(fieldGrid, x, z) > 0.3) ? ROOK : -1;
}

export class Birds {
  readonly mesh: THREE.Mesh;
  private readonly geo: THREE.InstancedBufferGeometry;
  private readonly inst: THREE.InstancedBufferAttribute;
  private readonly u = {
    /** Merkez (kameraya göre: uzak haritada küçük sayılar titremez). */
    bCen: { value: Array.from({ length: SLOTS }, () => new THREE.Vector4()) },
    /** Sürü yarıçapı, dikey yayılım, sürünün saati, tür. */
    bWay: { value: Array.from({ length: SLOTS }, () => new THREE.Vector4(1, 1, 0, 0)) },
    /** Merkezin hızı (x, z), görünen payı (alacakaranlıkta azalır), dağılma. */
    bNow: { value: Array.from({ length: SLOTS }, () => new THREE.Vector4()) },
    bTint: { value: COLOURS.flat().map((c) => new THREE.Color(c)) },
    /** 1 m uzakta bir pikselin boyu; görüş sınırı (m). */
    bSee: { value: new THREE.Vector2(0.001, 2000) },
  };
  private level = LEVELS[2];
  /** Izgara hücresinin sürüsü (yoksa null); harita değişince boşalır. */
  private readonly spots = new Map<number, { f: Flock; p: number } | null>();
  private spotKey = '';
  /** Uçan sürüler: yerleşikler ve geçiciler. */
  private live: Flock[] = [];
  private readonly passing: Flock[] = [];
  private pickAt = -1e9;
  private scareAt = -1e9;
  private gooseAt = 40;
  private flushAt = -1e9;
  private packed: Flock[] = [];
  private t = 0;
  private winter = false;

  constructor(scene: THREE.Scene) {
    this.geo = birdGeometry();
    this.inst = new THREE.InstancedBufferAttribute(new Float32Array(CAP * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.geo.setAttribute('bird', this.inst);
    this.geo.instanceCount = 0;
    const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide });
    mat.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      Object.assign(shader.uniforms, this.u);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\n${VS_PARS}`)
        .replace('#include <defaultnormal_vertex>', VS_NORMAL)
        .replace('#include <project_vertex>', /* glsl */ `
          vec4 mvPosition = vec4( mat3( viewMatrix ) * bAll, 1.0 );
          gl_Position = projectionMatrix * mvPosition;`);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vBird;')
        .replace('#include <map_fragment>', 'diffuseColor.rgb = vBird;')
        // İnce kanat iki yüzlü: ışık bakılan yüzün normaline göre (üçgenin sarımına göre değil)
        .replace('#include <normal_fragment_begin>', /* glsl */ `
          vec3 normal = normalize( vNormal );
          if ( dot( normal, vViewPosition ) < 0.0 ) normal = - normal;
          vec3 nonPerturbedNormal = normal;`);
    };
    mat.customProgramCacheKey = () => 'birds5';
    this.mesh = new THREE.Mesh(this.geo, mat);
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
    scene.add(this.mesh);
  }

  /** Kalite (QUALITY.life): 0 yakında birkaç kuş, 1, 2 uzağa ve kalabalık. */
  setQuality(life: number): void {
    const l = LEVELS[life] ?? LEVELS[2];
    if (l === this.level) return;
    this.level = l;
    this.spots.clear();
    this.live = [];
    this.passing.length = 0;
    this.pickAt = -1e9;
  }

  /**
   * Her kare. t: görüntünün saati (sn; oyun durunca durur), dt: bu karede geçen. dist: kameranın baktığı yere uzaklığı. px: 1 m
   * uzakta bir pikselin boyu. sun: güneşin yüksekliği (sinüs). on: harita ayrıntıları açık.
   */
  update(t: number, dt: number, camera: THREE.PerspectiveCamera, dist: number, px: number, sun: number, winter: boolean, w: World, on: boolean): void {
    this.t = t;
    const cam = camera.position;
    const day = smoothstep(-0.07, 0.05, sun);
    const far = this.level.far;
    if (!on || day <= 0 || dist > far * 1.4 || cam.y - groundLevel(cam.x, cam.z) > far * 1.2) {
      this.mesh.visible = false;
      return;
    }
    const key = terrainMap.key;
    if (key !== this.spotKey || winter !== this.winter) {
      this.spotKey = key;
      this.winter = winter;
      this.spots.clear();
      this.live = [];
      this.passing.length = 0;
      this.pickAt = -1e9;
    }
    if (Math.abs(t - this.pickAt) > 0.7) {
      this.pickAt = t;
      this.pick(cam, w);
    }
    if (t > this.gooseAt) this.geese(cam, dist);
    if (Math.abs(t - this.scareAt) > 0.25) {
      this.scareAt = t;
      this.lowFlyers(w);
    }
    this.u.bSee.value.set(px, far);
    camera.updateMatrixWorld();
    _frustum.setFromProjectionMatrix(_m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    const shown: Flock[] = [];
    for (let i = this.passing.length - 1; i >= 0; i--) {
      const f = this.passing[i];
      if (t - f.born > f.life || t < f.born) this.passing.splice(i, 1);
    }
    for (const list of [this.passing, this.live]) {
      for (const f of list) {
        this.move(f, t, dt);
        _ball.center.set(f.x, f.y, f.z);
        _ball.radius = f.kind === GOOSE ? 60 : f.r * 1.8 + 40;
        if (shown.length < SLOTS && _ball.center.distanceTo(cam) < far + _ball.radius && _frustum.intersectsSphere(_ball)) shown.push(f);
      }
    }
    if (shown.length !== this.packed.length || shown.some((f, i) => f !== this.packed[i])) this.pack(shown);
    for (let i = 0; i < this.packed.length; i++) {
      const f = this.packed[i];
      // Geçici sürü (patlamanın kaldırdığı) sonunda dağılıp gider
      const gone = f.life ? 1 - smoothstep(f.life - 7, f.life, t - f.born) : 1;
      this.u.bCen.value[i].set(f.x - cam.x, f.y - cam.y, f.z - cam.z, 0);
      const rise = f.life && f.kind !== GOOSE ? smoothstep(0, 7, t - f.born) : 1;
      this.u.bWay.value[i].set(f.r * (0.15 + 0.85 * rise), f.kind === RAPTOR ? f.h * 0.35 : f.r * 0.5, t + (f.seed % 512), f.kind);
      this.u.bNow.value[i].set(f.vx, f.vz, Math.min(day, gone) * 1.02, f.spread);
    }
    this.mesh.visible = this.geo.instanceCount > 0;
  }

  /** Yerde patlama: yakındaki sürüler dağılır; ormanda ağaçlardaki kargalar kalkar. */
  boom(p: THREE.Vector3): void {
    if (!this.mesh.visible && !this.live.length) return;
    let near = false;
    for (const f of [...this.live, ...this.passing]) {
      const d = Math.hypot(f.x - p.x, f.y - p.y, f.z - p.z);
      if (d < 420) this.scare(f, p.x, p.z);
      if (d < 500) near = true;
    }
    if (near || this.t - this.flushAt < 6 || this.passing.length > 1 || terrainMap.id === 'kanyon') return;
    const rng = Math.random;
    for (let i = 0; i < 5; i++) {
      const a = rng() * Math.PI * 2;
      const x = p.x + Math.cos(a) * (60 + i * 25);
      const z = p.z + Math.sin(a) * (60 + i * 25);
      if (sampleGrid(forestGrid, x, z) < 0.3) continue;
      this.flushAt = this.t;
      const f = flock(ROOK, x, z, Math.round((26 + rng() * 18) * this.level.k), Math.floor(rng() * 1e9), 62, 58, 0, 0);
      f.born = this.t;
      f.life = 42;
      this.passing.push(f);
      this.scare(f, p.x, p.z);
      return;
    }
  }

  private scare(f: Flock, x: number, z: number): void {
    const dx = f.x - x;
    const dz = f.z - z;
    const d = Math.hypot(dx, dz) || 1;
    f.fx = dx / d;
    f.fz = dz / d;
    f.panic = 1;
  }

  /** Alçaktan ve yakından geçen uçak sürüyü ürkütür. */
  private lowFlyers(w: World): void {
    for (const f of this.packed) {
      if (f.panic > 0.6) continue;
      for (const ac of w.aircraft) {
        const dx = ac.pos.x - f.x;
        const dz = ac.pos.z - f.z;
        if (dx * dx + dz * dz < 330 * 330 && Math.abs(ac.pos.y - f.y) < 160) {
          this.scare(f, ac.pos.x, ac.pos.z);
          break;
        }
      }
    }
  }

  /** Sürünün merkezi: yuvasının çevresinde yavaşça gezer (saatten; hep aynı yol), ürkünce uzaklaşır, arazinin üstünde kalır. */
  private move(f: Flock, t: number, dt: number): void {
    const fresh = f.groundAt < -1e8;
    if (f.kind === GOOSE) {
      f.x = f.hx + f.vx * (t - f.born);
      f.z = f.hz + f.vz * (t - f.born);
      f.y = f.h;
      f.groundAt = t;
    } else {
      f.panic *= Math.exp(-dt / 7);
      if (f.panic < 0.01) f.panic = 0;
      f.spread += (Math.min(1, f.panic * 1.5) - f.spread) * (1 - Math.exp(-dt / (f.panic > 0.3 ? 1.5 : 6)));
      const run = 9 * f.panic;
      f.ox = (f.ox + f.fx * run * dt) * Math.exp(-dt / 60);
      f.oz = (f.oz + f.fz * run * dt) * Math.exp(-dt / 60);
      const w1 = f.amp ? f.drift / f.amp : 0;
      const p = f.seed % 97;
      f.x = f.hx + f.ox + f.amp * Math.sin(w1 * t + p);
      f.z = f.hz + f.oz + f.amp * Math.sin(0.83 * w1 * t + p * 1.7);
      f.vx = f.amp * w1 * Math.cos(w1 * t + p) + f.fx * run;
      f.vz = f.amp * 0.83 * w1 * Math.cos(0.83 * w1 * t + p * 1.7) + f.fz * run;
      if (Math.abs(t - f.groundAt) > 0.3) {
        f.groundAt = t;
        let g = groundLevel(f.x, f.z);
        for (let i = 0; i < 4; i++) {
          const a = (i * Math.PI) / 2;
          g = Math.max(g, groundLevel(f.x + Math.cos(a) * f.r, f.z + Math.sin(a) * f.r));
        }
        f.ground = g;
      }
      // Patlamanın ağaçlardan kaldırdığı sürü ağaç tepesinden başlar
      const up = f.life ? 8 + (f.h - 8) * smoothstep(0, 12, t - f.born) : f.h;
      const y = f.ground + up;
      f.y = fresh || !dt ? (fresh ? y : f.y) : f.y + (y - f.y) * (1 - Math.exp(-dt / 2.5));
    }
  }

  /** Yakındaki hücrelerin sürüleri ve belediyelerin güvercinleri; en yakın birkaçı uçar. */
  private pick(cam: THREE.Vector3, w: World): void {
    const far = this.level.far;
    const found: { f: Flock; d: number }[] = [];
    const add = (f: Flock): void => {
      const d = Math.hypot(f.hx - cam.x, f.hz - cam.z);
      if (d < far + 500) found.push({ f, d });
    };
    const i0 = Math.floor((cam.x - far) / CELL);
    const i1 = Math.floor((cam.x + far) / CELL);
    const j0 = Math.floor((cam.z - far) / CELL);
    const j1 = Math.floor((cam.z + far) / CELL);
    for (let i = i0; i <= i1; i++) {
      for (let j = j0; j <= j1; j++) {
        const s = this.spot(i, j);
        if (s) add(s.f);
      }
    }
    for (const s of w.structures) {
      if (s.kind !== 'townhall' || s.hp <= 0 || s.build < 1) continue;
      const k = -1 - s.id;
      let e = this.spots.get(k);
      if (!e || e.f.hx !== s.pos.x || e.f.hz !== s.pos.z) {
        e = { p: 0, f: flock(PIGEON, s.pos.x, s.pos.z, Math.round(30 * this.level.k), 7919 + s.id * 131, 34, 33, 28, 2) };
        this.spots.set(k, e);
      }
      add(e.f);
    }
    found.sort((a, b) => a.d - b.d);
    this.live = found.slice(0, this.level.flocks).map((e) => e.f);
  }

  /** Izgara hücresinin sürüsü: yer ve tür haritadan tohumlu. */
  private spot(i: number, j: number): { f: Flock; p: number } | null {
    const key = (i + 2000) * 4096 + (j + 2000);
    const had = this.spots.get(key);
    if (had !== undefined) return had;
    let seed = Math.imul(i, 374761393) ^ Math.imul(j, 668265263);
    for (const c of terrainMap.id) seed = Math.imul(seed ^ c.charCodeAt(0), 16777619);
    const rng = mulberry32(seed);
    const p = rng();
    let out: { f: Flock; p: number } | null = null;
    for (let k = 0; k < 7 && !out; k++) {
      const x = (i + rng()) * CELL;
      const z = (j + rng()) * CELL;
      const kind = kindAt(x, z);
      if (kind < 0) continue;
      // Hücrelerin bir kısmı boş; kışın daha seyrek
      const share = kind === GULL ? 0.75 : kind === ROOK ? 0.5 : 0.4;
      if (p > share * (this.winter ? 0.6 : 1)) break;
      const s = Math.floor(rng() * 1e9);
      const q = this.level.k * (this.winter ? 0.75 : 1);
      const u = rng();
      const v = rng();
      const f = kind === GULL ? flock(GULL, x, z, Math.round((18 + u * 20) * q), s, 32 + v * 30, 16 + u * 24, 180, 3.2)
        : kind === ROOK ? flock(ROOK, x, z, Math.round((28 + u * u * 34) * q), s, 30 + v * 24, 24 + v * 30, 210, 3.4)
          : flock(RAPTOR, x, z, 2 + Math.floor(u * 2.2), s, 48 + v * 30, 110 + u * 120, 260, 2.2);
      out = { f, p };
    }
    this.spots.set(key, out);
    return out;
  }

  /** Kaz katarı: birkaç dakikada bir kameranın yakınından yüksekten geçer. */
  private geese(cam: THREE.Vector3, dist: number): void {
    const rng = Math.random;
    this.gooseAt = this.t + 150 + rng() * 210;
    if (this.level.k < 0.5 || dist > 1800 || terrainMap.id === 'kanyon' || this.passing.some((f) => f.kind === GOOSE) || rng() < (this.winter ? 0.6 : 0.3)) return;
    // Kuzey-güney göçü, biraz sapmalı; kameranın ~300–700 m yanından
    const a = (rng() < 0.5 ? 0 : Math.PI) + (rng() - 0.5) * 1.1;
    const dx = Math.sin(a);
    const dz = Math.cos(a);
    const side = (rng() < 0.5 ? -1 : 1) * (150 + rng() * 420);
    const run = this.level.far + 200;
    const x = cam.x - dx * run + dz * side;
    const z = cam.z - dz * run - dx * side;
    let g = 0;
    for (let i = 0; i <= 16; i++) g = Math.max(g, groundLevel(x + (dx * run * i) / 8, z + (dz * run * i) / 8));
    const f = flock(GOOSE, x, z, Math.round((15 + rng() * 16) * this.level.k), Math.floor(rng() * 1e9), 40, g + 140 + rng() * 120, 0, 0);
    f.vx = dx * 17;
    f.vz = dz * 17;
    f.born = this.t;
    f.life = (run * 2) / 17;
    this.passing.push(f);
  }

  /** Görünen sürülerin kuşları örnek tamponuna: yalnız görünen sürüler değişince. */
  private pack(shown: Flock[]): void {
    const a = this.inst.array as Float32Array;
    let w = 0;
    this.packed = [];
    for (const f of shown) {
      if (w + f.n > CAP) break;
      for (let i = 0; i < f.n; i++, w++) {
        a[w * 4] = this.packed.length;
        a[w * 4 + 1] = f.birds[i * 3];
        a[w * 4 + 2] = f.birds[i * 3 + 1];
        a[w * 4 + 3] = f.birds[i * 3 + 2];
      }
      this.packed.push(f);
    }
    this.geo.instanceCount = w;
    if (!w) return;
    this.inst.clearUpdateRanges();
    this.inst.addUpdateRange(0, w * 4);
    this.inst.needsUpdate = true;
  }
}
