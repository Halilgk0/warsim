// Yağmur (2026-12-31, kullanıcı isteği: "ince ince yağacak… çarpan damlalar gerçekçi, fizikli olmalı"). Yalnız görsel; nerede ve ne
// kadar yağdığını hava alanı söyler (weather.ts). Dört parça, hepsi gölgelendiricide hesaplanır (işlemciye kare başına iş düşmez):
//
// 1. Yağan damlalar: kameranın önünde, dünyaya oturmuş iki kutuda ince çizgiler (yakın 34 m, uzak 110 m). Damla gerçek hızıyla düşer
//    (7–9,5 m/sn, rüzgârla yatık); çizginin yönü ve boyu damlanın kameraya göre hızından (1/40 sn'lik poz): uçağı izlerken yağmur
//    karşıdan gelir. Kameranın yakınında damlanın çarpacağı bir şey yoksa çizgiler çok soluk (kullanıcı kuralı); bulutun üstünde yok.
// 2. Çarpan damlalar: yağmur haritasındaki (rainMap.ts) yüzeyin üstünde sıçrayan damlacıklar (yukarı 1–2,2 m/sn atılır, yerçekimiyle
//    düşer) ve yüzeye yatan halkalar. Beton, kanat, çatı, namlu sert sıçratır; çimende zayıf, suda halka büyük.
// 3. Saçaktan akan su: haritada yüksekliğin birden düştüğü yer (kanat ucu, çatı kenarı, namlu) bulunur, damla oradan serbest düşer.
//    Yağmur dinince yüzey kuruyana dek seyrek sürer.
// 4. Uzaktaki yağmur (yalnız Yüksek): yağan yerin üstünde buluttan yere inen soluk perdeler. Yerleri dünyaya oturmuş 3 km'lik ızgara;
//    her köşenin yağışını ekran kartı hava alanından kendisi okur. Kamera bulutların üstüne çıkınca söner.
//
// Çizgi ve damlaların eni gerçek (birkaç mm), ekranda en az ~1 piksel; o zaman saydamlık artar. Renk göğün ışığından: gece koyu.
// Zaman gerçek saatle akar (hızlandırınca hızlanmaz), oyun durunca durur.

import * as THREE from 'three';
import { clamp, smoothstep } from '../core/math';
import { groundLevel } from '../sim/terrain';
import { WIND, type Atmosphere } from './atmosphere';
import { RAIN_MAP_PARS, rainMapU } from './rainMap';
import { WX_PARS, wxU, type WxHere } from './weather';

/** Hava olayları ayarına göre (0 yok, 1 basit, 2 orta, 3 yüksek): çizgi, sıçrama takımı (üç damlacık + halka), saçak damlası. */
const COUNT = [
  { line: 0, hit: 0, drip: 0 },
  { line: 1800, hit: 0, drip: 0 },
  { line: 3400, hit: 700, drip: 700 },
  { line: 6200, hit: 1800, drip: 1800 },
];
const MAX = COUNT[3];
/** Yakın ve uzak kutunun kenarları (m; x, y, z) ve ortalarının kameradan uzaklığı. */
const BOX = [new THREE.Vector3(34, 26, 34), new THREE.Vector3(110, 70, 110)];
const AHEAD = [13, 48];
/** Damlanın düşüş hızı (m/sn, ortalama) ve çizgiyi uzatan poz süresi (sn). */
const FALL = 8.4;
const SHUTTER = 1 / 40;
/** Kameranın damlaya göre hızı en çok (m/sn): serbest gezerken ve uçağı izlerken; üstünde kutu kamerayla gider. */
const FREE_V = 9;
const CHASE_V = 58;

function prng(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Kameraya dönük ince şerit: a başı, dv yönü (birim, görüş uzayı), len boyu, wide gerçek eni. cover: gerçek en / çizilen en. */
const STRIP = /* glsl */ `
  uniform vec2 rnPx;
  vec4 rnStrip( vec3 a, vec3 dv, float len, float wide, out float cover ) {
    float w = max( wide, rnPx.x * max( - a.z, 0.1 ) * rnPx.y );
    cover = wide / w;
    vec3 side = cross( dv, normalize( a ) );
    float sl = length( side );
    side = sl > 1e-3 ? side / sl : vec3( 1.0, 0.0, 0.0 );
    return vec4( a - dv * len * position.y + side * w * position.x, 1.0 );
  }
`;

const LINE_VS = /* glsl */ `
  attribute vec4 rnA;
  attribute vec2 rnB;
  uniform vec3 rnBox[ 2 ];
  uniform vec3 rnCtr[ 2 ];
  uniform vec3 rnShift[ 2 ];
  uniform vec2 rnFall;
  uniform vec4 rnDir;
  uniform vec3 rnShow;
  varying vec3 vRn;
  ${STRIP}
  ${RAIN_MAP_PARS}
`;

// rnA: xyz kutudaki yer, w hız çarpanı (n / 64); rnB: x kutu, y sıra. Kutu dünyada sarar: kamera gezince damla yerinde kalır
const LINE_POS = /* glsl */ `
  int rk = rnB.x > 0.5 ? 1 : 0;
  vec3 rq = rnA.xyz + rnShift[ rk ];
  rq.y -= ( rk == 1 ? rnFall.y : rnFall.x ) * rnA.w;
  vec3 rl = fract( rq ) - 0.5;
  vec3 rp = rl * rnBox[ rk ] + rnCtr[ rk ];
  // Damlalar biraz değişik yönlere: hepsi birebir paralel olunca cetvelle çizilmiş gibi durur
  vec3 rd = normalize( rnDir.xyz + ( fract( rnA.zxy * 97.3 ) - 0.5 ) * 0.07 );
  vec3 ra = mat3( viewMatrix ) * rp;
  float cover;
  vec4 mvPosition = rnStrip( ra, mat3( viewMatrix ) * rd, rnDir.w * ( 0.75 + 0.5 * fract( rnA.x * 31.7 ) ), rk == 1 ? 0.006 : 0.0045, cover );
  vec2 re = abs( rl.xz );
  float rA = ( 1.0 - smoothstep( 0.38, 0.5, max( re.x, re.y ) ) ) * clamp( ( rnShow.x - rnB.y ) * 12.0, 0.0, 1.0 ) * rnShow.y;
  // Gözün önündeki damla odak dışı: iri leke olmasın
  rA *= smoothstep( 1.2, 4.0, - ra.z ) * sqrt( cover );
  // Çatının, kanadın altında yağmur yok
  if ( rp.y < rmTop( rp.xz ).x - 0.4 ) rA = 0.0;
  vRn = vec3( position.x * 2.0, position.y, rA );
  gl_Position = rA < 0.004 ? vec4( 0.0, 0.0, 2.0, 1.0 ) : projectionMatrix * mvPosition;
`;

const LINE_FS = /* glsl */ `
  float rx = 1.0 - smoothstep( 0.3, 1.0, abs( vRn.x ) );
  diffuseColor.a = vRn.z * rx * smoothstep( 0.0, 0.18, vRn.y ) * ( 1.0 - smoothstep( 0.45, 1.0, vRn.y ) );
`;

const HIT_VS = /* glsl */ `
  attribute vec4 rsA;
  attribute vec2 rsB;
  uniform vec4 rsAt;
  uniform vec2 rsOrg;
  uniform vec3 rsShow;
  uniform vec3 rsWind;
  varying vec4 vRs;
  ${STRIP}
  ${RAIN_MAP_PARS}
  vec3 rnHash( vec3 p ) {
    p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) );
    p += dot( p, p.yxz + 33.33 );
    return fract( ( p.xxy + p.yxx ) * p.zyx );
  }
`;

// rsA: xy yer tohumu, z evre, w damlacığın kendi sayısı; rsB: x tür (0 sıçrayan damlacık, 1 halka, 2 saçak damlası), y sıra
const HIT_POS = /* glsl */ `
  float sA = 0.0;
  float cover = 1.0;
  vec4 mvPosition = vec4( 0.0, 0.0, -1.0, 1.0 );
  if ( rsB.x < 1.5 ) {
    // Çarpma: takımın süresi dolunca başka yere düşer
    float per = 0.42 + 0.3 * rsA.z;
    float tt = rsAt.w / per + rsA.z * 13.0;
    float tn = floor( tt );
    float t = ( tt - tn ) * per;
    vec3 h = rnHash( vec3( rsA.xy * 311.0, mod( tn, 4096.0 ) ) );
    vec2 q = ( fract( h.xy + rsA.xy - rsOrg ) - 0.5 ) * rsAt.z;
    float edge = 1.0 - smoothstep( 0.4, 0.5, max( abs( q.x ), abs( q.y ) ) / rsAt.z );
    q += rsAt.xy;
    vec2 top = rmTop( q );
    if ( rsB.y < rsShow.x && top.x > - 9e4 ) {
      float hard = top.y > 0.75 ? 1.0 : top.y > 0.25 ? 0.75 : 0.16;
      if ( rsB.x < 0.5 ) {
        float a = 6.2832 * ( rsA.w + h.z );
        float up = mix( 0.9, 2.2, fract( rsA.w * 7.13 + h.z * 3.1 ) );
        float r = mix( 0.25, 0.95, fract( rsA.w * 3.71 + h.x * 5.3 ) );
        float life = up / 4.905;
        vec3 v = vec3( cos( a ) * r, up - 9.81 * t, sin( a ) * r ) + rsWind * 0.25;
        vec3 p = vec3( q.x, top.x + 0.015, q.y ) + vec3( v.x, up - 4.905 * t, v.z ) * t;
        vec3 vv = mat3( viewMatrix ) * v;
        float sp = length( vv );
        mvPosition = rnStrip( mat3( viewMatrix ) * p, vv / max( sp, 1e-3 ), max( sp * 0.022, 0.014 ), 0.011, cover );
        sA = t < life ? hard * edge * ( 1.0 - 0.5 * t / life ) : 0.0;
      } else {
        // Halka yüzeye yatar: eğim haritanın komşu hücrelerinden
        float c = rmDim.z * 1.5;
        float gx = rmTop( q + vec2( c, 0.0 ) ).x - rmTop( q - vec2( c, 0.0 ) ).x;
        float gz = rmTop( q + vec2( 0.0, c ) ).x - rmTop( q - vec2( 0.0, c ) ).x;
        vec2 g = vec2( gx, gz ) / ( 2.0 * c );
        float life = 0.3;
        float k = t / life;
        float R = mix( 0.02, top.y > 0.25 && top.y < 0.75 ? 0.2 : mix( 0.07, 0.12, h.z ), sqrt( k ) );
        vec2 e = vec2( position.x * 2.0, position.y * 2.0 - 1.0 ) * R;
        vec3 p = vec3( q.x + e.x, top.x + 0.03 + dot( g, e ), q.y + e.y );
        mvPosition = vec4( mat3( viewMatrix ) * p, 1.0 );
        float px = rnPx.x * max( - mvPosition.z, 0.1 );
        cover = clamp( R / ( px * 2.0 ), 0.0, 1.0 );
        sA = k < 1.0 && dot( g, g ) < 0.8 && top.y > 0.25 ? 0.5 * hard * edge * ( 1.0 - k ) * ( 1.0 - k ) * cover : 0.0;
        cover = 1.0;
      }
    }
  } else {
    // Saçak: rastgele bir noktadan rastgele yöne yürünür; yüksekliğin birden düştüğü yer saçaktır. Yer ~10 sn'de bir değişir
    float tn = floor( rsAt.w / 11.0 + rsA.z * 17.0 );
    vec3 h = rnHash( vec3( rsA.xy * 173.0, mod( tn, 4096.0 ) ) );
    vec2 q = ( fract( h.xy + rsA.xy - rsOrg ) - 0.5 ) * rsAt.z + rsAt.xy;
    if ( rsB.y < rsShow.y ) {
      vec2 dir = vec2( cos( 6.2832 * h.z ), sin( 6.2832 * h.z ) ) * rmDim.z * 1.25;
      vec2 a0 = rmTop( q );
      vec3 at = vec3( 0.0 );
      float lo = 0.0;
      for ( int i = 0; i < 12; i ++ ) {
        vec2 a1 = rmTop( q + dir );
        float d = a1.x - a0.x;
        if ( at.y == 0.0 && abs( d ) > 0.45 && min( a0.x, a1.x ) > - 9e4 && max( a0.y * step( d, 0.0 ), a1.y * step( 0.0, d ) ) > 0.75 ) {
          vec2 e = q + dir * ( d > 0.0 ? 0.35 : 0.65 );
          at = vec3( e.x, max( a0.x, a1.x ), e.y );
          lo = min( a0.x, a1.x );
        }
        q += dir;
        a0 = a1;
      }
      if ( at.y != 0.0 ) {
        // Serbest düşüş; damlalar aynı yerden art arda
        float drop = at.y - 0.05 - lo;
        float tf = sqrt( max( drop, 0.01 ) / 4.905 );
        float per = max( tf, 0.45 ) + 0.1 + 0.5 * fract( h.x * 9.7 );
        float t = mod( rsAt.w + rsA.w * per, per );
        vec3 v = vec3( rsWind.x * 0.12, - 9.81 * t, rsWind.z * 0.12 );
        vec3 p = vec3( at.x, at.y - 0.05, at.z ) + vec3( v.x, - 4.905 * t, v.z ) * t;
        vec3 vv = mat3( viewMatrix ) * v;
        float sp = max( length( vv ), 0.05 );
        mvPosition = rnStrip( mat3( viewMatrix ) * p, vv / sp, clamp( sp * 0.022, 0.02, 0.22 ), 0.012, cover );
        sA = t < tf ? 1.0 : 0.0;
      }
    }
  }
  sA *= rsShow.z * sqrt( cover );
  vRs = vec4( position.x * 2.0, position.y, rsB.x, sA );
  gl_Position = sA < 0.004 ? vec4( 0.0, 0.0, 2.0, 1.0 ) : projectionMatrix * mvPosition;
`;

const HIT_FS = /* glsl */ `
  float sx = abs( vRs.x );
  float sh = ( 1.0 - smoothstep( 0.4, 1.0, sx ) ) * smoothstep( 0.0, 0.15, vRs.y ) * ( 1.0 - smoothstep( 0.6, 1.0, vRs.y ) );
  if ( vRs.z > 0.5 && vRs.z < 1.5 ) {
    float rr = length( vec2( vRs.x, vRs.y * 2.0 - 1.0 ) );
    float w = max( fwidth( rr ) * 0.9, 0.12 );
    sh = smoothstep( 1.0 - 2.0 * w, 1.0 - w, rr ) * ( 1.0 - smoothstep( 1.0 - w, 1.0, rr ) );
  }
  diffuseColor.a = vRs.w * sh;
`;

/** Uzak perde: ızgara aralığı (m), bir yandaki hücre sayısı, perdenin tepesi (m; yağmur bulutunun tabanı). */
const VEIL = { cell: 3000, n: 26, top: 1330 };

const VEIL_VS = /* glsl */ `
  attribute vec2 rvC;
  uniform vec2 rvOrg;
  uniform vec3 rvSlant;
  uniform float rvShow;
  varying vec4 vRv;
  ${WX_PARS}
  vec2 rvHash( vec2 p ) {
    vec3 q = fract( p.xyx * vec3( 0.1031, 0.1030, 0.0973 ) );
    q += dot( q, q.yzx + 33.33 );
    return fract( ( q.xx + q.yz ) * q.zy );
  }
`;

// Perde kameraya döner (yalnız yana), rüzgârla yatık iner. Yakında damlalar ve pus var: 4 km'den yakındaki perde söner
const VEIL_POS = /* glsl */ `
  vec2 rc = rvOrg + rvC;
  vec2 rh = rvHash( mod( rc, 1024.0 ) );
  vec2 rp = ( rc + 0.5 + ( rh - 0.5 ) * 0.8 ) * ${VEIL.cell.toFixed(1)};
  vec2 rd = rp - cameraPosition.xz;
  float rl = max( length( rd ), 1.0 );
  float rA = rvShow * wxRain( wxAt( rp ) ) * smoothstep( 3500.0, 7000.0, rl ) * ( 1.0 - smoothstep( 27000.0, 37000.0, rl ) );
  vec2 rs = vec2( - rd.y, rd.x ) / rl;
  float rw = ${(VEIL.cell * 0.95).toFixed(1)} * ( 0.75 + 0.6 * rh.y );
  vec3 rq = vec3( rp.x + rs.x * position.x * rw, position.y * ${VEIL.top.toFixed(1)}, rp.y + rs.y * position.x * rw ) - rvSlant * ( position.y - 0.5 );
  vRv = vec4( position.x * 2.0, position.y, rA, position.x * rw + rh.x * 9000.0 );
  vec4 mvPosition = viewMatrix * vec4( rq, 1.0 );
  gl_Position = rA < 0.004 ? vec4( 0.0, 0.0, 2.0, 1.0 ) : projectionMatrix * mvPosition;
`;

const VEIL_FS = /* glsl */ `
  // Buluttan inen kollar: ince ve kalın iki boy, aşağı doğru yavaşça akar; uzakta ince olan söner
  float ry = vRv.y * 2.2 + rvT;
  float ra = texture2D( noiseTex, vec2( vRv.w / 420.0, ry * 0.55 ) / 256.0 ).r;
  float rb = texture2D( noiseTex, vec2( vRv.w / 95.0 + 31.0, ry * 1.4 ) / 256.0 ).g;
  float rk = 0.42 + 0.8 * ra + 0.4 * ( rb - 0.5 ) * ( 1.0 - smoothstep( 20.0, 60.0, fwidth( vRv.w ) ) );
  float re = 1.0 - vRv.x * vRv.x;
  diffuseColor.a = clamp( vRv.z * rk * re * re * ( 1.0 - smoothstep( 0.72, 1.0, vRv.y ) ), 0.0, 1.0 );
`;

const _dir = new THREE.Vector3();
const _v = new THREE.Vector3();
const _c = new THREE.Color();
const _d = new THREE.Color();

/** Yağmurun bir karesi için gerekenler. */
export interface RainFrame {
  cam: THREE.PerspectiveCamera;
  /** Kameranın baktığı yer ve uzaklığı (m); bir uçağı izliyor mu. */
  target: THREE.Vector3;
  dist: number;
  following: boolean;
  /** Geçen gerçek süre (sn; oyun duruyorsa 0) ve son kareden bu yana geçen süre (kamera hızı için). */
  dt: number;
  realDt: number;
  wx: WxHere;
  /** Hava olayları ayarı (0..3), baktığı yerdeki yağış ve ıslaklık (0..1). */
  level: number;
  rain: number;
  wet: number;
  /** Yağmur haritası çizili (rainMap.ts). */
  mapped: boolean;
  atmo: Atmosphere;
  /** Çizim tamponunun yüksekliği (piksel). */
  bufferH: number;
}

export class Rain {
  readonly group = new THREE.Group();
  private readonly line: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.MeshBasicMaterial>;
  private readonly hit: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.MeshBasicMaterial>;
  private readonly veil: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.MeshBasicMaterial>;
  private readonly u = {
    rnPx: { value: new THREE.Vector2(0.001, 1.1) },
    rnBox: { value: BOX },
    rnCtr: { value: [new THREE.Vector3(), new THREE.Vector3()] },
    rnShift: { value: [new THREE.Vector3(), new THREE.Vector3()] },
    rnFall: { value: new THREE.Vector2() },
    rnDir: { value: new THREE.Vector4(0, -1, 0, 0.2) },
    rnShow: { value: new THREE.Vector3() },
    rsAt: { value: new THREE.Vector4(0, 0, 60, 0) },
    rsOrg: { value: new THREE.Vector2() },
    rsShow: { value: new THREE.Vector3() },
    rsWind: { value: new THREE.Vector3() },
    rvOrg: { value: new THREE.Vector2() },
    rvSlant: { value: new THREE.Vector3() },
    rvShow: { value: 0 },
    rvT: { value: 0 },
    ...rainMapU,
    ...wxU,
  };
  private readonly was = new THREE.Vector3();
  private readonly ctrWas = [new THREE.Vector3(), new THREE.Vector3()];
  private placed = false;
  /** Damlanın kameraya göre yumuşatılmış hızı (m/sn). */
  private readonly rel = new THREE.Vector3(0, -FALL, 0);
  private time = 0;

  constructor(scene: THREE.Scene) {
    const rnd = prng(0x7a61a);
    const quad = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
    const geo = (n: number, a: string, b: string, fill: (i: number, A: Float32Array, B: Float32Array) => void): THREE.InstancedBufferGeometry => {
      const g = new THREE.InstancedBufferGeometry();
      g.setIndex(quad.index);
      g.setAttribute('position', quad.getAttribute('position'));
      const A = new Float32Array(n * 4);
      const B = new Float32Array(n * 2);
      for (let i = 0; i < n; i++) fill(i, A, B);
      g.setAttribute(a, new THREE.InstancedBufferAttribute(A, 4));
      g.setAttribute(b, new THREE.InstancedBufferAttribute(B, 2));
      g.instanceCount = 0;
      return g;
    };
    // Sıra dizide karışık: yağış azaldıkça baştan daha az damla çizilir. Üçte biri yakın kutuda
    const line = geo(MAX.line, 'rnA', 'rnB', (i, A, B) => {
      A.set([rnd(), rnd(), rnd(), (54 + Math.floor(rnd() * 19)) / 64], i * 4);
      B.set([i % 3 ? 1 : 0, rnd()], i * 2);
    });
    // Takım: üç damlacık ve bir halka aynı yere aynı anda; sonra saçak damlaları (üçü aynı yerden)
    let s = [0, 0, 0];
    const hit = geo(MAX.hit * 4 + MAX.drip, 'rsA', 'rsB', (i, A, B) => {
      const drip = i >= MAX.hit * 4;
      const k = drip ? i - MAX.hit * 4 : i;
      const m = k % (drip ? 3 : 4);
      if (!m) s = [rnd(), rnd(), rnd()];
      A.set([s[0], s[1], s[2], drip ? (m + rnd() * 0.5) / 3 : (m + rnd()) / 3], i * 4);
      // Sıra takım başına: yağış azaldıkça takımın hepsi birden kesilir
      B.set([drip ? 2 : m === 3 ? 1 : 0, (k - m) / (drip ? MAX.drip : MAX.hit * 4)], i * 2);
    });
    const mat = (key: string, vs: string, pos: string, fs: string, varying: string): THREE.MeshBasicMaterial => {
      const m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
      m.onBeforeCompile = (shader) => {
        THREE.Material.prototype.onBeforeCompile.call(m, shader, undefined as unknown as THREE.WebGLRenderer);
        Object.assign(shader.uniforms, this.u);
        shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\n${vs}`).replace('#include <project_vertex>', pos);
        shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\nvarying ${varying};`).replace('#include <color_fragment>', `#include <color_fragment>\n${fs}`);
      };
      m.customProgramCacheKey = () => key;
      return m;
    };
    this.line = new THREE.Mesh(line, mat('yagmur-cizgi', LINE_VS, LINE_POS, LINE_FS, 'vec3 vRn'));
    this.hit = new THREE.Mesh(hit, mat('yagmur-carpma', HIT_VS, HIT_POS, HIT_FS, 'vec4 vRs'));
    const veil = new THREE.InstancedBufferGeometry();
    veil.setIndex(quad.index);
    veil.setAttribute('position', quad.getAttribute('position'));
    const at = new Float32Array(VEIL.n * VEIL.n * 2);
    for (let i = 0; i < VEIL.n * VEIL.n; i++) at.set([(i % VEIL.n) - VEIL.n / 2, Math.floor(i / VEIL.n) - VEIL.n / 2], i * 2);
    veil.setAttribute('rvC', new THREE.InstancedBufferAttribute(at, 2));
    veil.instanceCount = VEIL.n * VEIL.n;
    this.veil = new THREE.Mesh(veil, mat('yagmur-perde', VEIL_VS, VEIL_POS, VEIL_FS, 'vec4 vRv;\nuniform sampler2D noiseTex;\nuniform float rvT'));
    for (const m of [this.line, this.hit, this.veil]) {
      m.frustumCulled = false;
      m.visible = false;
      this.group.add(m);
    }
    // Duman ve patlamaların önünde, simgelerin (8) arkasında (kar yağışı gibi)
    this.line.renderOrder = 7;
    this.hit.renderOrder = 6;
    // Bulutların hemen ardından: perde hep bulut tabanının altında, önünde bulut olmaz (kamera yukarıdayken çizilmez)
    this.veil.renderOrder = 2.55;
    this.group.name = 'yağmur';
    scene.add(this.group);
  }

  /** Bir şey çiziliyor mu (duran oyunda kareler seyrekleşebilsin). */
  get shown(): boolean {
    return this.line.visible || this.hit.visible || this.veil.visible;
  }

  place(f: RainFrame): void {
    const { cam, dist, wx, dt } = f;
    const n = COUNT[f.level] ?? COUNT[0];
    const e = cam.position;
    // Damlanın çarpacağı en yakın yüzey: izlenen uçak, kameranın baktığı yer ya da altındaki zemin
    const agl = Math.max(0, e.y - groundLevel(e.x, e.z));
    const near = f.following ? dist : Math.min(dist, agl * 1.3);
    const close = 1 - smoothstep(110, 700, near);
    const rain = wx.rain;
    const show = n.line > 0 && rain > 0.01;
    this.line.visible = show;
    const u = this.u;
    if (!show) this.placed = false;
    this.time = (this.time + dt) % 4096;
    u.rnPx.value.x = (2 * Math.tan((cam.fov * Math.PI) / 360)) / Math.max(1, f.bufferH);
    if (show) {
      const wind = _v.copy(WIND).multiplyScalar(0.85 + 0.35 * Math.sin(this.time * 0.35) + 0.2 * Math.sin(this.time * 1.13));
      cam.getWorldDirection(_dir);
      if (!this.placed) {
        this.was.copy(e);
        for (let k = 0; k < 2; k++) this.ctrWas[k].copy(_dir).multiplyScalar(AHEAD[k]);
        this.rel.set(wind.x, -FALL, wind.z);
        this.placed = true;
      }
      // Kameranın yer değiştirmesi, sınırlı hızla
      this.was.subVectors(e, this.was);
      const max = (f.following ? CHASE_V : FREE_V) * Math.max(f.realDt, 1e-3);
      const len = this.was.length();
      if (len > max) this.was.multiplyScalar(max / len);
      for (let k = 0; k < 2; k++) {
        const c = u.rnCtr.value[k].copy(_dir).multiplyScalar(AHEAD[k]);
        const s = u.rnShift.value[k];
        const b = BOX[k];
        s.x += (this.ctrWas[k].x - c.x - this.was.x + wind.x * dt) / b.x;
        s.y += (this.ctrWas[k].y - c.y - this.was.y) / b.y;
        s.z += (this.ctrWas[k].z - c.z - this.was.z + wind.z * dt) / b.z;
        s.set(s.x - Math.floor(s.x), s.y - Math.floor(s.y), s.z - Math.floor(s.z));
        this.ctrWas[k].copy(c);
      }
      u.rnFall.value.set((u.rnFall.value.x + (FALL * dt) / BOX[0].y) % 64, (u.rnFall.value.y + (FALL * dt) / BOX[1].y) % 64);
      // Çizginin yönü: damla hızı − kamera hızı
      if (f.realDt > 0) this.was.divideScalar(f.realDt);
      this.was.set(wind.x - this.was.x, -FALL - this.was.y, wind.z - this.was.z);
      this.rel.lerp(this.was, 1 - Math.exp(-f.realDt / 0.12));
      const v = Math.max(1, this.rel.length());
      u.rnDir.value.set(this.rel.x / v, this.rel.y / v, this.rel.z / v, clamp(v * SHUTTER, 0.16, 1.3));
      this.was.copy(e);
      const far = 1 - 0.65 * smoothstep(1500, 9000, near);
      u.rnShow.value.set(0.25 + 0.75 * rain, (0.16 + 0.42 * close) * far * smoothstep(0, 0.12, rain), 0);
      this.line.geometry.instanceCount = n.line;
      this.tint(this.line.material.color, f.atmo, wx, 1.15);
    }

    const veil = f.level >= 3 && wx.on ? wx.under : 0;
    this.veil.visible = veil > 0.01;
    if (this.veil.visible) {
      u.rvOrg.value.set(Math.floor(e.x / VEIL.cell + 0.5), Math.floor(e.z / VEIL.cell + 0.5));
      u.rvSlant.value.copy(WIND).multiplyScalar((VEIL.top / FALL) * 0.5).setY(0);
      u.rvShow.value = 0.62 * veil;
      u.rvT.value = (this.time * 0.02) % 256;
      this.tint(this.veil.material.color, f.atmo, wx, 0.62);
    }

    // Çarpma ve saçak: harita çiziliyken, kamera yakınken
    const hitK = f.mapped && n.hit > 0 ? 1 - smoothstep(130, 220, dist) : 0;
    const splash = hitK * f.rain;
    const drip = hitK * smoothstep(0.25, 0.9, f.wet) * (0.25 + 0.75 * f.rain);
    this.hit.visible = splash > 0.02 || drip > 0.02;
    if (!this.hit.visible) return;
    const side = clamp(dist * 1.7, 44, 260);
    cam.getWorldDirection(_dir).setY(0);
    if (_dir.lengthSq() > 1e-4) _dir.normalize();
    const cx = f.target.x + _dir.x * side * 0.12;
    const cz = f.target.z + _dir.z * side * 0.12;
    u.rsAt.value.set(cx - e.x, cz - e.z, side, this.time);
    const gx = cx / side;
    const gz = cz / side;
    u.rsOrg.value.set(gx - Math.floor(gx), gz - Math.floor(gz));
    u.rsWind.value.copy(WIND);
    u.rsShow.value.set((splash * n.hit) / MAX.hit, (drip * n.drip) / MAX.drip, hitK * 0.62);
    this.hit.geometry.instanceCount = MAX.hit * 4 + MAX.drip;
    this.tint(this.hit.material.color, f.atmo, wx, 1.35);
  }

  /** Damlanın rengi: arkasındaki göğü ve ufku toplar; gece koyu, güneş görünürken biraz parlak. */
  private tint(out: THREE.Color, atmo: Atmosphere, wx: WxHere, k: number): void {
    _c.copy(atmo.hemi.color).multiplyScalar(atmo.hemi.intensity)
      .add(_d.copy(atmo.sun.color).multiplyScalar(atmo.sun.intensity * 0.3 * wx.sun))
      .multiplyScalar(k / Math.PI);
    const l = _c.r * 0.3 + _c.g * 0.59 + _c.b * 0.11;
    out.copy(_c).lerp(_d.setRGB(l * 0.98, l, l * 1.04), 0.6);
  }
}
