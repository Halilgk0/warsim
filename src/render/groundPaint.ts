// Zeminin boyası (2026-12-12; Anakara ve Takımadalar). Eskiden renk köşelerdeydi: 73–146 m'lik ızgarada tarlalar dama
// tahtası, orman bulanık leke, kıyı testere dişi, dağlar erimiş görünüyordu. Burada her nokta dünya konumundan hesaplanır:
// bölgeye göre dönük düzensiz parseller (çit, toprak yol, ekim sırası, meyve bahçesi), tek tek taçlı ve kenarı gölgeli
// orman, derinlik eğrisini izleyen kumsal ve deniz dibi, oluklu ve katmanlı kaya, zirve karı, dağların gölgesi.
//
// Hesap her karede yapılmaz: groundBake.ts sonucu dokulara bir kez boyar. Buradaki gölgelendirici o dokulara yazar; iki
// çıkışı var: renk + derinlik, yüzey normali + güneş görünürlüğü + yakın doku payı. Ayrıntı düzeyin pikseline (gTexel)
// göre söner: aynı yer uzaktan bakınca aynı ortalama tonda kalır.
//
// Girdiler: yükseklik (R16F) ve örtü (R tarla, G orman, B yapı yeri) dokuları haritanın ızgarasıyla aynı; kübik süzgeçle
// okunur, ızgaranın köşeli izi kalmaz. Gürültü ve kabartma küçük, tekrarlı iki dokudan (telefonda hesaplamaktan ucuz).

import * as THREE from 'three';
import { mulberry32, smoothstep } from '../core/math';
import { MAP_HALF, MAP_SIZE } from '../sim/mapData';
import { TERRAIN_CELL, TERRAIN_N, TERRAIN_W, heights, terrainMap } from '../sim/terrain';
import type { GroundBake, GroundPainter } from './groundBake';
import { CROWN_CELL, HEDGE_MAX, LONE_CELL, ORCHARD_CELL, ORCHARD_MIN, PINE_GLSL, TRACK_MAX, WOOD_EDGE, WOOD_PAD, coverData, noiseData, pineSeason } from './groundFn';
import { groundU } from './groundTex';
import { clearFactorIn, clearingsIn, clearingsVersion, fieldGrid, forestGrid, woodCircles } from './landcover';
import type { Circle } from './landcoverGen';

/** Hava üslerinin tel örgü dikdörtgeni (gameRenderer.updateClearings): tarla ve orman üssün dibine kadar gelir. */
export const baseRects: { x: number; z: number; hw: number; hl: number; h: number }[] = [];

/** Boyanan üs sayısı (en çok). */
const BASES = 12;
/** Bir boyama dikdörtgeninde en çok yapı açıklığı (fazlası bölünür, groundBake.ts paint) ve okundukları en kaba piksel (m). */
const OPENS = 48;
const OPEN_TEXEL = 14;
/**
 * Üssün kaplamaları (structures.ts buildAirbase, airfieldGrounds, airfieldCamp): yerel orta (x, z) ve yarı boy; w: kenarın
 * aşınma genişliği payı. Çim bunların kenarında ezilmiş toprağa döner.
 */
const PAVED: [number, number, number, number][] = [
  [0, 0, 38, 1112], [-150, 0, 11, 1170], [92, 0, 8, 1170], [-30, 1170, 131, 9], [-30, -1170, 131, 9],
  [-75, -800, 75, 11], [-75, 0, 75, 11], [-75, 800, 75, 11], [-277.5, 0, 102.5, 320], [-255.5, 1210.5, 116, 34.5],
  [-410, -300, 24, 22], [-410, 0, 24, 22], [-410, 300, 24, 22], [156, 0, 56, 58],
  [-530, 650, 190, 3.5], [-520, -250, 3.5, 900], [-605, -205, 3.5, 850], [-480, -300, 40, 3], [-480, 0, 40, 3], [-480, 300, 40, 3],
  [-498, -700, 22, 3], [-360, 485, 3.5, 165], [-575, -1150, 55, 3], [-562, 220, 42, 3], [-562, -330, 42, 3], [-562, -700, 42, 3],
  [-315, 728, 31, 17], [-330, -1246, 62, 20], [-265, -1000, 17, 17],
];

/** Kaba yükseklik dokusunun kenarı (köşe): çevrenin ortalaması (çukur koyu, sırt açık). */
const WIDE = 257;

const U = {
  gBase: { value: new THREE.Vector2() },
  gTexel: { value: 1 },
  gSun: { value: new THREE.Vector3(0, 1, 0) },
  /** Pikseli bundan ince düzeylerde orman tabanı boyanır (üstünde 3B ağaçlar durur), kabada taçlar (m). */
  gFloor: { value: 1.5 },
  /** Kış haritası (0/1): karın altındaki zemin, yapraksız orman; dördüncü kanal ot payı yerine karı tutma payı. */
  gWinter: { value: 0 },
  gHeightTex: { value: null as THREE.Texture | null },
  gWideTex: { value: null as THREE.Texture | null },
  gCoverTex: { value: null as THREE.Texture | null },
  gNoise: { value: null as THREE.Texture | null },
  gRelief: { value: null as THREE.Texture | null },
  terrGrass: groundU.terrGrass,
  /** x: ızgara köşe sayısı, y: harita boyu (m), z: haritanın en yüksek noktası (m), w: kaba dokunun köşe sayısı. */
  gGrid: { value: new THREE.Vector4(TERRAIN_W, 1, 0, WIDE) },
  /** Hava üsleri: konum (xz) ve yönün kosinüsü, sinüsü; sayısı. */
  gBases: { value: Array.from({ length: BASES }, () => new THREE.Vector4()) },
  gBaseN: { value: 0 },
  /** Boyanan yere düşen ağaçsız daireler (yapı ve yol açıklıkları): orta (xz), yarıçap; sayısı. */
  gOpens: { value: Array.from({ length: OPENS }, () => new THREE.Vector3()) },
  gOpenN: { value: 0 },
};

/** Rastgele sayı dokusu su yüzeyinin köpüğünde de okunur (groundMaterial.ts). */
export const noiseU = { gNoise: U.gNoise };

/** Sayıyı gölgelendirici metnine yaz (hep ondalıklı). */
const N = (v: number): string => v.toFixed(3);
/** sRGB onaltılık → doğrusal vec3 metni. */
const C = (hex: number): string => {
  const c = new THREE.Color(hex);
  return `vec3( ${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)} )`;
};

const FS = /* glsl */ `
  layout( location = 0 ) out vec4 oCol;
  layout( location = 1 ) out vec4 oAux;
  uniform vec2 gBase;
  uniform float gTexel;
  uniform vec3 gSun;
  uniform float gFloor;
  uniform float gWinter;
  uniform highp sampler2D gHeightTex;
  uniform highp sampler2D gWideTex;
  uniform sampler2D gCoverTex;
  uniform sampler2D gNoise;
  uniform sampler2D gRelief;
  uniform sampler2D terrGrass;
  uniform vec4 gGrid;
  uniform vec4 gBases[ ${BASES} ];
  uniform int gBaseN;
  uniform vec3 gOpens[ ${OPENS} ];
  uniform int gOpenN;
  const vec4 PAVED[ ${PAVED.length} ] = vec4[]( ${PAVED.map((p) => `vec4( ${p.map((v) => v.toFixed(1)).join(', ')} )`).join(', ')} );

  /** Hücre başına dört rastgele sayı. */
  vec4 gH( ivec2 c ) { return texelFetch( gNoise, c & 255, 0 ); }
  /** Değer gürültüsü (dört bağımsız kanal): karışım yumuşatılmış koordinatla, süzgeci kart yapar. */
  vec4 gN( vec2 p ) {
    vec2 i = floor( p );
    vec2 f = p - i;
    f = f * f * ( 3.0 - 2.0 * f );
    return textureLod( gNoise, ( i + f + 0.5 ) / 256.0, 0.0 );
  }
  /** L metrelik gürültü; düzeyin pikseli kabalaşınca ortalamasına söner (uzakta karınca gibi ince desen olmasın). */
  vec4 gNs( vec2 wp, float L, vec2 o ) { return mix( vec4( 0.5 ), gN( wp / L + o ), 1.0 - smoothstep( 0.2, 0.5, gTexel / L ) ); }
  /** Dünya konumu → ızgara dokusunun koordinatı (köşeler doku pikselinin ortasında). */
  vec2 gUv( vec2 wp ) { return ( ( wp / gGrid.y + 0.5 ) * ( gGrid.x - 1.0 ) + 0.5 ) / gGrid.x; }
  float gHat( vec2 wp ) { return textureLod( gHeightTex, gUv( wp ), 0.0 ).r; }
  /** Yükseklik (x) ve eğimi (yz, m/m): kübik B-spline, 16 köşe. */
  vec3 gHeight( vec2 wp ) {
    vec2 q = ( wp / gGrid.y + 0.5 ) * ( gGrid.x - 1.0 );
    vec2 i = floor( q );
    vec2 f = q - i;
    vec2 f2 = f * f;
    vec2 f3 = f2 * f;
    vec2 g = 1.0 - f;
    vec2 w0 = g * g * g / 6.0;
    vec2 w1 = ( 4.0 - 6.0 * f2 + 3.0 * f3 ) / 6.0;
    vec2 w3 = f3 / 6.0;
    vec2 w2 = 1.0 - w0 - w1 - w3;
    vec2 d0 = - 0.5 * g * g;
    vec2 d1 = 1.5 * f2 - 2.0 * f;
    vec2 d3 = 0.5 * f2;
    vec2 d2 = - d0 - d1 - d3;
    ivec2 c = ivec2( i ) - 1;
    ivec2 m = ivec2( int( gGrid.x ) - 1 );
    vec3 s = vec3( 0.0 );
    vec4 wx = vec4( w0.x, w1.x, w2.x, w3.x );
    vec4 dx = vec4( d0.x, d1.x, d2.x, d3.x );
    vec4 wy = vec4( w0.y, w1.y, w2.y, w3.y );
    vec4 dy = vec4( d0.y, d1.y, d2.y, d3.y );
    for ( int j = 0; j < 4; j ++ ) {
      vec4 r = vec4(
        texelFetch( gHeightTex, clamp( c + ivec2( 0, j ), ivec2( 0 ), m ), 0 ).r, texelFetch( gHeightTex, clamp( c + ivec2( 1, j ), ivec2( 0 ), m ), 0 ).r,
        texelFetch( gHeightTex, clamp( c + ivec2( 2, j ), ivec2( 0 ), m ), 0 ).r, texelFetch( gHeightTex, clamp( c + ivec2( 3, j ), ivec2( 0 ), m ), 0 ).r );
      float v = dot( r, wx );
      s += vec3( v * wy[ j ], dot( r, dx ) * wy[ j ], v * dy[ j ] );
    }
    float cell = gGrid.y / ( gGrid.x - 1.0 );
    return vec3( s.x, s.yz / cell );
  }
  /** Kübik süzgeç, dört çift doğrusal örnekle. n: dokunun kenarı (köşe). */
  vec4 gCubic( highp sampler2D t, vec2 wp, float n ) {
    vec2 q = ( wp / gGrid.y + 0.5 ) * ( n - 1.0 );
    vec2 i = floor( q );
    vec2 f = q - i;
    vec2 f2 = f * f;
    vec2 f3 = f2 * f;
    vec2 w0 = ( 1.0 - f ) * ( 1.0 - f ) * ( 1.0 - f ) / 6.0;
    vec2 w1 = ( 4.0 - 6.0 * f2 + 3.0 * f3 ) / 6.0;
    vec2 w3 = f3 / 6.0;
    vec2 w2 = 1.0 - w0 - w1 - w3;
    vec2 g0 = w0 + w1;
    vec2 g1 = w2 + w3;
    vec2 h0 = ( i - 0.5 + w1 / g0 ) / n;
    vec2 h1 = ( i + 1.5 + w3 / g1 ) / n;
    return ( textureLod( t, h0, 0.0 ) * g0.x + textureLod( t, vec2( h1.x, h0.y ), 0.0 ) * g1.x ) * g0.y
         + ( textureLod( t, vec2( h0.x, h1.y ), 0.0 ) * g0.x + textureLod( t, h1, 0.0 ) * g1.x ) * g1.y;
  }

${PINE_GLSL}
  /**
   * Kışın tarla (karın altından görünen): rgb renk, a karı tutma payı (1: tam örtülü). Filizlenmiş güz ekini, anız, sürülmüş
   * toprak, mera; sürülmüş toprakta kar karıklara oturur, sırtlar görünür.
   */
  vec4 gCropW( float t ) {
    if ( t < 0.24 ) return vec4( ${C(0x76834f)}, 0.9 );
    if ( t < 0.5 ) return vec4( ${C(0xa8946a)}, 0.84 );
    if ( t < 0.74 ) return vec4( ${C(0x6b5643)}, 0.86 );
    if ( t < 0.86 ) return vec4( ${C(0x574639)}, 0.8 );
    return vec4( ${C(0x8f8d63)}, 0.97 );
  }
  // Ürün renkleri: yumuşak, birbirine yakın tonlar (olgun ekin ve sürülmüş toprak azınlıkta)
  vec3 gCrop( float t ) {
    if ( t < 0.2 ) return ${C(0x92a768)};
    if ( t < 0.36 ) return ${C(0x849a5c)};
    if ( t < 0.52 ) return ${C(0xa4b37c)};
    if ( t < 0.63 ) return ${C(0x778f56)};
    if ( t < 0.76 ) return ${C(0xc6b988)};
    if ( t < 0.86 ) return ${C(0xb7aa7c)};
    if ( t < 0.93 ) return ${C(0xa18c6c)};
    if ( t < 0.965 ) return ${C(0x8f7b5d)};
    return ${C(0xcec377)};
  }

  struct Parcel {
    /** Parselin sayıları: x ürün, y ton, z tarla eşiği, w tür. */
    vec4 id;
    /** En yakın şerit sınırına ve dış kenara uzaklık (m). */
    float dIn;
    float dOut;
    /** Dış kenarın türü (yol, çit, ot) ve dışa yönü. */
    float eid;
    vec2 en;
    /** Şeritlerin yönü, parselin ortası. */
    vec2 dir;
    vec2 mid;
    /** Bölgenin ürün karışımı. */
    float reg;
  };
  /** Parseller: bölgeye göre dönük, sıraları ve sütunları kaydırılmış dikdörtgenler; her biri 1–4 şeride bölünür. */
  Parcel gParcel( vec2 wp ) {
    Parcel p;
    vec4 rn = gN( wp / 1400.0 );
    vec2 rp = wp / 4300.0 + rn.xy * 0.35;
    ivec2 rc = ivec2( floor( rp ) );
    float bd = 1e9;
    ivec2 bc = rc;
    for ( int j = -1; j <= 1; j ++ ) for ( int i = -1; i <= 1; i ++ ) {
      ivec2 c = rc + ivec2( i, j );
      vec2 o = vec2( c ) + 0.15 + 0.7 * gH( c ).xy - rp;
      float d = dot( o, o );
      if ( d < bd ) { bd = d; bc = c; }
    }
    vec4 rh = gH( bc + ivec2( 53, 17 ) );
    p.reg = rh.y;
    float a = ( rh.x - 0.5 ) * 2.6;
    float ca = cos( a );
    float sa = sin( a );
    // Hafif kıvrım: sınırlar cetvelle çizilmiş gibi durmasın
    vec2 q = wp + ( gN( wp / 620.0 + 11.0 ).xy - 0.5 ) * 130.0;
    q = vec2( ca * q.x + sa * q.y, - sa * q.x + ca * q.y );
    float H = mix( 270.0, 430.0, rh.z );
    float L = H * 1.5;
    int salt = bc.x * 73 + bc.y * 179;
    float r = floor( q.y / H );
    float fy = q.y / H - r;
    vec4 s0 = gH( ivec2( int( r ), salt ) );
    vec4 s1 = gH( ivec2( int( r ) + 1, salt ) );
    float b0 = ( s0.x - 0.5 ) * 0.55;
    float b1 = ( s1.x - 0.5 ) * 0.55;
    if ( fy < b0 ) { r -= 1.0; fy += 1.0; s1 = s0; b1 = b0; s0 = gH( ivec2( int( r ), salt ) ); b0 = ( s0.x - 0.5 ) * 0.55; }
    else if ( fy > 1.0 + b1 ) { r += 1.0; fy -= 1.0; s0 = s1; b0 = b1; s1 = gH( ivec2( int( r ) + 1, salt ) ); b1 = ( s1.x - 0.5 ) * 0.55; }
    float y0 = ( fy - b0 ) * H;
    float y1 = ( 1.0 + b1 - fy ) * H;
    int ri = int( r ) * 131 + salt;
    float qx = q.x / L + s0.y;
    float cc = floor( qx );
    float fx = qx - cc;
    vec4 t0 = gH( ivec2( int( cc ), ri ) );
    vec4 t1 = gH( ivec2( int( cc ) + 1, ri ) );
    float e0 = ( t0.x - 0.5 ) * 0.6;
    float e1 = ( t1.x - 0.5 ) * 0.6;
    if ( fx < e0 ) { cc -= 1.0; fx += 1.0; t1 = t0; e1 = e0; t0 = gH( ivec2( int( cc ), ri ) ); e0 = ( t0.x - 0.5 ) * 0.6; }
    else if ( fx > 1.0 + e1 ) { cc += 1.0; fx -= 1.0; t0 = t1; e0 = e1; t1 = gH( ivec2( int( cc ) + 1, ri ) ); e1 = ( t1.x - 0.5 ) * 0.6; }
    float x0 = ( fx - e0 ) * L;
    float x1 = ( 1.0 + e1 - fx ) * L;
    float n = 1.0 + floor( t0.z * 3.3 );
    bool alongX = t0.w < 0.5;
    float w = alongX ? y0 + y1 : x0 + x1;
    float s = ( alongX ? y0 : x0 ) / w * n;
    float si = floor( s );
    float sf = s - si;
    p.dIn = min( sf, 1.0 - sf ) * w / n;
    p.id = gH( ivec2( int( cc ), ri ) * 7 + ivec2( int( si ), 3 ) );
    vec2 ax = vec2( ca, sa );
    vec2 ay = vec2( - sa, ca );
    p.dir = alongX ? ax : ay;
    // Örtü parselin ortasından okunur: tarla bölgesinin sınırı bütün parsellerden oluşur
    float ds = ( 0.5 - sf ) * w / n;
    p.mid = wp + ( alongX ? ax * ( x1 - x0 ) * 0.5 + ay * ds : ax * ds + ay * ( y1 - y0 ) * 0.5 );
    // En yakın dış kenar: sıra sınırı bütün sıra boyunca aynı tür (uzun yol ya da çit)
    p.dOut = y0; p.en = - ay; p.eid = s0.z;
    if ( y1 < p.dOut ) { p.dOut = y1; p.en = ay; p.eid = s1.z; }
    if ( x0 < p.dOut ) { p.dOut = x0; p.en = - ax; p.eid = t0.y; }
    if ( x1 < p.dOut ) { p.dOut = x1; p.en = ax; p.eid = t1.y; }
    return p;
  }

  /** Orman değeri: ${N(WOOD_EDGE)} üstü orman (örtü + kenarı bozan gürültü; groundFn.ts wood ile aynı). */
  float gWood( vec2 wp ) {
    float e = gCubic( gCoverTex, wp, gGrid.x ).g;
    if ( e < 0.06 ) return -1.0;
    return e + ( gN( wp / 210.0 ).x - 0.5 ) * 0.34 + ( gN( wp / 52.0 ).y - 0.5 ) * 0.2;
  }
  /**
   * En yakın ağaçsız dairenin kenarına uzaklık (m; içeride eksi). Örtünün ızgarası (73–146 m) evin çevresini tutturamaz: 3B
   * ağaçlar (groundTrees.ts free) ve boya aynı daireleri okur, ağacı kalkmış yerde orman tabanı ve gölge kalmaz.
   */
  float gOpen( vec2 wp ) {
    float d = 1e4;
    if ( gOpenN == 0 ) return d;
    // Kenarı pergelle çizilmiş gibi durmasın (groundFn.ts openWobble ile aynı)
    float wob = gN( wp / 38.0 + 7.0 ).z - 0.5;
    for ( int i = 0; i < gOpenN; i ++ ) d = min( d, distance( wp, gOpens[ i ].xy ) - gOpens[ i ].z + wob * min( 22.0, gOpens[ i ].z * 0.24 ) );
    return d - ${N(WOOD_PAD)};
  }
  /** Orman değeri, açıklıkta kesilmiş: kenardan 10 m'de kendi değerine ulaşır. */
  float gWoodCut( vec2 wp ) {
    float w = gWood( wp );
    return gOpenN > 0 && w > 0.0 ? min( w, ${N(WOOD_EDGE)} + gOpen( wp ) * 0.02 ) : w;
  }
  float gForest( vec2 wp ) {
    float k = 0.02 + gTexel * 0.0014;
    return smoothstep( ${N(WOOD_EDGE)} - k, ${N(WOOD_EDGE)} + k, gWoodCut( wp ) );
  }
  /**
   * Taçlar: kaydırmalı ızgarada en yüksek kubbe. Dönen: tacın o noktadaki yüksekliği (0…1; eksi: taçların arası). edge: kenara
   * yakın mı (ağaç bütün olarak var ya da yok: ortası ormandaysa). pine: iğne yapraklı payı. g kubbenin eğimi, r ağacın
   * sayıları (xy: ton), con: iğne yapraklı.
   */
  float gCrowns( vec2 wp, bool edge, float pine, out vec2 g, out vec2 r, out float con ) {
    vec2 p = wp / ${N(CROWN_CELL)};
    ivec2 b = ivec2( floor( p - 0.5 ) );
    float best = -1.0;
    g = vec2( 0.0 );
    r = vec2( 0.5 );
    con = 0.0;
    for ( int i = 0; i < 4; i ++ ) {
      ivec2 c = b + ivec2( i & 1, i >> 1 );
      vec4 h = gH( c );
      vec2 o = vec2( c ) + 0.5 + ( h.xy - 0.5 ) * 0.62;
      vec2 d = p - o;
      float dd = dot( d, d );
      if ( dd > 0.85 ) continue;
      vec4 h2 = gH( c + ivec2( 37, 11 ) );
      float cn = step( h2.x, pine );
      float R = mix( 0.44 + 0.4 * h.z * h.z, 0.34 + 0.2 * h.z, cn );
      float top = 0.65 + 0.35 * h.w;
      float q = dd / ( R * R );
      float v = top * ( 1.0 - mix( q, sqrt( q ), cn ) );
      if ( v <= best || ( edge && ( gWood( o * ${N(CROWN_CELL)} ) < ${N(WOOD_EDGE)} || gOpen( o * ${N(CROWN_CELL)} ) < 0.0 ) ) ) continue;
      best = v;
      g = - 2.0 * top * d / ( R * R ) * mix( 1.0, 0.5 / max( sqrt( q ), 0.15 ), cn );
      r = h2.zw;
      con = cn;
    }
    return best;
  }
  /** Açık arazideki tek ağaç: q'nun hücresindeki ağacın ortasına göre konum (m; ağaç yoksa çok uzak), R taç yarıçapı. */
  vec2 gLone( vec2 q, out float R, out vec2 id ) {
    ivec2 c = ivec2( floor( q / ${N(LONE_CELL)} ) );
    vec4 th = gH( c + ivec2( 9, 1 ) );
    vec4 ts = gH( c + ivec2( 21, 5 ) );
    vec2 o = ( vec2( c ) + 0.28 + 0.44 * th.xy ) * ${N(LONE_CELL)};
    R = ${N(LONE_CELL)} * ( 0.11 + 0.07 * ts.y );
    id = ts.zw;
    vec4 k = textureLod( gCoverTex, gUv( o ), 0.0 );
    if ( ts.x > k.g * 0.8 || k.b > 0.3 || gWood( o ) > ${N(WOOD_EDGE)} || gOpen( o ) < 0.0 ) return vec2( 1e4 );
    return q - o;
  }
  /** Dağların gölgesi: güneşe doğru 14 adım (0 gölge … 1 güneş), yarı gölge uzaklıkla açılır. */
  float gSunSeen( vec2 wp, float h ) {
    float hl = length( gSun.xz );
    float te = gSun.y / max( hl, 1e-3 );
    if ( te > 1.3 ) return 1.0;
    vec2 sd = gSun.xz / max( hl, 1e-3 );
    float o = 0.0;
    float d = max( 60.0, gTexel * 1.5 );
    for ( int i = 0; i < 14; i ++ ) {
      float line = h + d * te;
      if ( line > gGrid.z ) break;
      o = max( o, ( gHat( wp + sd * d ) - line - 3.0 ) / ( 6.0 + d * 0.035 ) );
      d *= 1.45;
    }
    return 1.0 - smoothstep( 0.0, 1.0, o );
  }

  void main() {
    vec2 wp = ( gBase + gl_FragCoord.xy ) * gTexel;
    float t = gTexel;
    vec4 dith = gH( ivec2( gl_FragCoord.xy ) );
    float hm = gGrid.y * 0.5;
    if ( abs( wp.x ) > hm || abs( wp.y ) > hm ) {
      oCol = vec4( 0.045, 0.19, 0.31, 0.99 );
      oAux = vec4( 0.5, 0.5, 1.0, 0.0 );
      return;
    }
    vec3 hg = gHeight( wp );
    float h = hg.x;
    vec2 g = hg.yz;
    vec4 cov = gCubic( gCoverTex, wp, gGrid.x );
    // Kıyı çizgisi: küçük koylar ve burunlar (en çok ~1 m derinlik oynar; yapı yerinde ve limanda oynamaz)
    vec4 n260 = gNs( wp, 260.0, vec2( 0.0 ) );
    vec4 n70 = gNs( wp, 70.0, vec2( 0.0 ) );
    vec4 n18 = gNs( wp, 18.0, vec2( 0.0 ) );
    float wob = ( n260.x - 0.5 ) * 1.5 + ( n70.x - 0.5 ) * 0.7 + ( n18.x - 0.5 ) * 0.25 * ( 1.0 - smoothstep( 4.0, 16.0, t ) );
    float w = - h + wob * ( 1.0 - smoothstep( 2.0, 7.0, abs( h ) ) ) * ( 1.0 - cov.b );
    float seen = gSunSeen( wp, max( h, 0.0 ) );
    // Kıyı çizgisine yaklaşık uzaklık (m): köpük ve kumsal sığ düzlüklere yayılmasın
    float shore = abs( w ) / max( length( g ), 0.008 );
    float foam = 1.0 - smoothstep( 22.0, 60.0, shore );

    vec3 bed = vec3( 0.0 );
    if ( w > - 0.5 ) {
      // Deniz dibi: sığda açık turkuaz ve kum lekeleri, derine doğru koyulaşır
      float sb = gN( wp / 170.0 + 3.0 ).x * 0.6 + gN( wp / 44.0 ).y * 0.4;
      vec3 shal = mix( vec3( 0.36, 0.66, 0.62 ), vec3( 0.55, 0.72, 0.6 ), sb );
      bed = mix( shal, vec3( 0.12, 0.40, 0.46 ), smoothstep( 0.6, 9.0, w + ( sb - 0.5 ) * 4.0 ) );
      bed = mix( bed, vec3( 0.045, 0.19, 0.31 ), smoothstep( 9.0, 95.0, w + ( sb - 0.5 ) * 14.0 ) );
      // Karaya değen ilk karışta dibin kumu görünür
      bed = mix( vec3( 0.62, 0.55, 0.36 ), bed, smoothstep( 0.0, 0.9, w ) );
      // Kış: soğuk su, donuk kum
      if ( gWinter > 0.5 ) bed = mix( bed, dot( bed, vec3( 0.3, 0.59, 0.11 ) ) * vec3( 0.72, 0.98, 1.16 ), 0.62 );
      if ( w > 1.0 ) {
        oCol = vec4( bed, 0.5 + 0.5 * w / ( w + 6.0 ) );
        oAux = vec4( 0.5, 0.5, seen, foam );
        return;
      }
    }
    h = max( h, 0.0 );
    vec2 s2 = normalize( gSun.xz + 1e-4 );
    // Gölge boyunun yüksekliğe oranı (alçak güneşte uzun, en çok 3 kat)
    float cot = min( 3.0, length( gSun.xz ) / max( gSun.y, 0.1 ) );
    float sv = 1.0;
    // Yakın düzeyler (1): ağaçların yerini 3B modeller alır, yere taban ve gölge boyanır; uzakta (0) taçlar boyanır
    float nearK = step( t, gFloor );

    // --- çayır ---
    float m1 = gN( wp / 2300.0 ).x;
    vec4 n470 = gNs( wp, 470.0, vec2( 9.0 ) );
    float m2 = n470.x;
    vec4 n96 = gNs( wp, 96.0, vec2( 5.0 ) );
    float m3 = n96.x;
    float m4 = gNs( wp, 21.0, vec2( 0.0 ) ).x;
    float fine = 1.0 - smoothstep( 4.0, 16.0, t );
    // Çevresine göre alçak (vadi, dere yatağı) ya da yüksek (sırt)
    float wide = gCubic( gWideTex, wp, gGrid.w ).r;
    float rel = clamp( ( h - max( wide, 0.0 ) ) / 95.0, -1.0, 1.0 );
    vec3 lush = ${C(0x7f975a)};
    vec3 dry = ${C(0xa5a67a)};
    vec3 c = mix( lush, dry, smoothstep( 0.3, 0.8, m1 * 0.5 + m2 * 0.35 + m3 * 0.15 + rel * 0.25 ) );
    c = mix( c, ${C(0x6f8850)}, smoothstep( 0.55, 0.8, m2 * 0.6 + m3 * 0.4 - rel * 0.2 ) * 0.6 );
    // Yüksek yayla: zeytinimsi, funda tonlu
    float hj = h + ( m2 - 0.5 ) * 260.0 + ( n96.x - 0.5 ) * 90.0;
    c = mix( c, mix( ${C(0x8c9163)}, ${C(0x9b8f6d)}, m3 ), smoothstep( 520.0, 1050.0, hj ) );
    c *= 1.0 + ( m3 - 0.5 ) * 0.16 + ( m4 - 0.5 ) * 0.16 * fine;
    c *= mix( vec3( 1.0 ), textureLod( terrGrass, wp.yx / 128.0 + 0.37, log2( max( t * 2.0, 1.0 ) ) ).rgb * 2.0, 0.45 * ( 1.0 - smoothstep( 9.0, 26.0, t ) ) );
    // Çalı ve öbek ot: boş çayırda öbek öbek; yakın düzeylerde tek tek yuvarlak çalı ve gölgesi, uzakta soluk leke
    vec2 bushG = vec2( 0.0 );
    float bushK = 0.0;
    float bushS = 0.0;
    if ( t < 9.0 ) {
      float one = 1.0 - smoothstep( 0.9, 2.0, t );
      vec4 bu = gN( wp / 6.5 );
      float tuft = smoothstep( 0.72, 0.86, bu.x * 0.75 + n70.y * 0.35 ) * ( 1.0 - smoothstep( 3.0, 9.0, t ) ) * ( 1.0 - one );
      c = mix( c, ${C(0x5f7a45)}, tuft * 0.5 * ( 1.0 - cov.b ) );
      float dens = smoothstep( 0.46, 0.78, n70.y * 0.62 + n260.y * 0.38 );
      if ( one * dens > 0.0 ) {
        vec2 q = wp / 5.5;
        ivec2 b4 = ivec2( floor( q - 0.5 ) );
        float hi = 0.35 * min( cot, 1.6 );
        for ( int i = 0; i < 4; i ++ ) {
          ivec2 bc = b4 + ivec2( i & 1, i >> 1 );
          vec4 bh = gH( bc + ivec2( 5, 91 ) );
          if ( bh.w > dens * 0.62 ) continue;
          float R = 0.11 + 0.17 * bh.z * bh.z;
          vec2 d = q - ( vec2( bc ) + 0.5 + ( bh.xy - 0.5 ) * 0.6 );
          float e = t / 5.5;
          float k = 1.0 - smoothstep( R - e * 0.5, R + e * 0.5, length( d ) );
          // Gölge güneşin karşı yanına düşer
          bushS = max( bushS, 1.0 - smoothstep( R - e * 0.5, R + e * 0.5, length( d + s2 * R * hi * 2.0 ) ) );
          if ( k > bushK ) { bushK = k; bushG = - d / R; }
        }
        float open = one * ( 1.0 - cov.b );
        bushK *= open;
        bushS *= open * ( 1.0 - bushK );
        c = mix( c, mix( ${C(0x5c7740)}, ${C(0x78904f)}, m4 ), bushK * 0.9 );
      }
    }
    // Hafif engebe: alçak güneşte çayır dümdüz durmasın
    vec4 re1 = textureLod( gRelief, wp / 1900.0, log2( max( t * 256.0 / 1900.0, 1.0 ) ) );
    vec4 re2 = textureLod( gRelief, wp / 610.0 + 0.31, log2( max( t * 256.0 / 610.0, 1.0 ) ) );
    vec2 soft = ( re1.rg - 0.5 ) * 0.10 + ( re2.rg - 0.5 ) * 0.05;
    soft += bushG * bushK * 0.8;
    sv *= 1.0 - 0.6 * bushS;
    float grassK = 1.0;
    // Kışın karı tutma payı: 1 örtülü, 0 kar tutmaz (taç; onun karı kendi renginde). Rüzgâra açık sırtlarda ve çalıda az
    float hold = 1.0 - 0.55 * bushK;

    // Kış: karın altındaki çayır solgun saman rengi (orman kenarında ve ince karda yeşil sızmasın)
    if ( gWinter > 0.5 ) c = mix( c, dot( c, vec3( 0.3, 0.59, 0.11 ) ) * vec3( 1.22, 1.08, 0.88 ), 0.88 );

    // --- tarlalar ---
    float hedge = 0.0;
    float fk = 0.0;
    if ( cov.r > 0.012 && t < 60.0 ) {
      Parcel p = gParcel( wp );
      float thr = mix( 0.12, 0.42, p.id.z );
      float inF = smoothstep( 0.0, 0.05, cov.r ) * ( 1.0 - smoothstep( 0.35, 0.6, cov.b ) );
      fk = step( thr, textureLod( gCoverTex, gUv( p.mid ), 0.0 ).r ) * inF;
      float aa = max( t * 0.8, 0.6 );
      // Kenarın öbür yanındaki parsel de ekili mi: çit ve yol iki yandan birer yarım çizilir, boş arazide yarım kalmasın
      float ek = fk;
      if ( fk < 0.5 && p.dOut < 14.0 + aa ) {
        Parcel q = gParcel( wp + p.en * ( p.dOut + 3.0 ) );
        ek = step( mix( 0.12, 0.42, q.id.z ), textureLod( gCoverTex, gUv( q.mid ), 0.0 ).r ) * inF;
      }
      if ( fk > 0.0 ) {
        // Bölgeden bölgeye ürün karışımı değişir: kimi yer otlak, kimi yer ekin
        float id = pow( p.id.x, mix( 0.75, 1.7, p.reg ) );
        vec4 fw = gWinter > 0.5 ? gCropW( id ) : vec4( gCrop( id ), 1.0 );
        vec3 f = fw.rgb * ( 0.92 + 0.16 * p.id.y );
        float fh = fw.a + ( p.id.y - 0.5 ) * 0.12;
        f *= 1.0 + ( m3 - 0.5 ) * 0.14 + ( m4 - 0.5 ) * 0.08 * fine;
        float u = dot( wp, vec2( - p.dir.y, p.dir.x ) );
        float v = dot( wp, p.dir );
        if ( p.id.w > ${N(ORCHARD_MIN)} && t < 14.0 ) {
          // Meyve bahçesi: 9 m aralıklı küçük ağaç sıraları (yakında 3B; groundTrees.ts)
          vec2 o = vec2( u, v ) / ${N(ORCHARD_CELL)};
          vec2 oc = fract( o ) - 0.5;
          vec4 oh = gH( ivec2( floor( o ) ) );
          float rr = 0.26 + 0.1 * oh.x;
          float od = length( oc + ( oh.yz - 0.5 ) * 0.12 );
          float on = 1.0 - smoothstep( 2.5, 8.0, t );
          float tr = ( 1.0 - smoothstep( rr - t / 18.0, rr + t / 18.0, od ) );
          vec2 so = fract( o + vec2( dot( s2, vec2( - p.dir.y, p.dir.x ) ), dot( s2, p.dir ) ) * 0.36 * cot ) - 0.5;
          f = mix( lush, ${C(0x8b9d63)}, 0.4 );
          sv *= 1.0 - 0.7 * on * ( 1.0 - tr ) * ( 1.0 - smoothstep( rr, rr + 0.12, length( so ) ) );
          f = mix( f, ( gWinter > 0.5 ? ${C(0x6d5f52)} : ${C(0x5b7a3f)} ) * ( 0.85 + 0.3 * oh.w ), mix( 0.42, tr, on ) );
          fh = mix( 0.72, 1.0 - 0.8 * tr, on );
          g += ( vec2( - p.dir.y, p.dir.x ) * oc.x + p.dir * oc.y ) * -3.0 * tr * on;
        } else {
          // Ekim sıraları ve traktör izleri (şeridin yönünde)
          f *= 1.0 - 0.13 * ( 0.5 + 0.5 * cos( u * 2.4544 ) ) * ( 1.0 - smoothstep( 0.5, 1.4, t ) );
          float tl = abs( fract( u / 22.0 ) - 0.5 ) * 22.0;
          f *= 1.0 - 0.12 * ( 1.0 - smoothstep( 0.6, 0.6 + max( t, 0.5 ), tl ) ) * ( 1.0 - smoothstep( 1.5, 5.0, t ) );
          if ( gWinter > 0.5 ) {
            // Karıkların sırtı karın içinden çıkar; daha uzaktan sıra boyunca uzayan ince ve kalın şeritler
            fh -= ( 1.0 - fw.a ) * 1.6 * cos( u * 2.4544 ) * ( 1.0 - smoothstep( 0.5, 1.4, t ) );
            fh += ( gN( vec2( u / 5.0, v / 130.0 ) ).z - 0.5 ) * 0.34 * ( 1.0 - smoothstep( 1.5, 4.5, t ) );
            fh += ( gN( vec2( u / 24.0, v / 260.0 ) ).x - 0.5 ) * 0.26 * ( 1.0 - smoothstep( 8.0, 20.0, t ) );
          }
          // Toprak farkı: şeride çapraz soluk lekeler
          f *= 1.0 + ( gN( vec2( u / 60.0, v / 140.0 ) ).w - 0.5 ) * 0.12;
        }
        // Şerit sınırı: ince ot çizgisi
        float rim = ( 1.0 - smoothstep( 1.2, 1.2 + aa, p.dIn ) ) * min( 1.0, 2.6 / aa );
        f = mix( f, lush * 0.82, rim * 0.8 );
        fh -= 0.3 * rim;
        // Uzakta tonlar bölgenin ortalamasına yaklaşır (konfeti gibi durmasın)
        if ( gWinter < 0.5 ) f = mix( f, mix( ${C(0x9aa870)}, ${C(0xb0a877)}, 1.0 - p.reg ), 0.5 * smoothstep( 5.0, 34.0, t ) );
        c = mix( c, f, fk * ( 1.0 - smoothstep( 40.0, 60.0, t ) * 0.6 ) );
        soft = ( soft - bushG * bushK * 0.8 ) * 0.6;
        sv /= 1.0 - 0.6 * bushS;
        grassK = 0.45;
        hold = mix( hold, fh, fk * ( 1.0 - smoothstep( 40.0, 60.0, t ) * 0.6 ) );
      }
      if ( ek > 0.0 ) {
        float hw = 3.2 + 3.6 * gN( wp / 26.0 ).x;
        if ( p.eid < ${N(TRACK_MAX)} ) {
          // Toprak yol, iki yanı ot
          float tr = ( 1.0 - smoothstep( 2.6, 2.6 + aa, p.dOut ) ) * min( 1.0, 4.4 / aa ) * ek;
          c = mix( c, lush * 0.8, smoothstep( 2.6, 3.2 + aa, p.dOut ) * ( 1.0 - smoothstep( 5.0, 5.0 + aa, p.dOut ) ) * 0.6 * ek );
          c = mix( c, gWinter > 0.5 ? ${C(0x7a6a58)} : ${C(0xc8b893)}, tr * 0.9 );
          // Karlı yolda iki teker izi
          float rut = 1.0 - smoothstep( 0.4, 0.4 + max( t, 0.35 ), abs( p.dOut - 1.15 ) );
          hold = mix( hold, mix( 0.62, 0.86 - 0.62 * rut, 1.0 - smoothstep( 0.6, 1.6, t ) ), tr );
        } else if ( p.eid < ${N(HEDGE_MAX)} ) {
          float gap = smoothstep( 0.28, 0.42, gN( wp / 44.0 + 19.0 ).x ) * ek;
          hedge = ( 1.0 - smoothstep( hw, hw + aa, p.dOut ) ) * min( 1.0, 2.0 * hw / aa ) * gap;
          // Çitin gölgesi güneşin karşı yanında; yamacı güneşe göre aydınlanır
          float sh = max( 0.0, dot( p.en, s2 ) ) * 5.0 * cot;
          sv *= 1.0 - 0.85 * ( 1.0 - smoothstep( hw + sh * 0.7, hw + sh + aa, p.dOut ) ) * step( 0.01, sh ) * gap * min( 1.0, ( hw + sh ) / aa ) * ( 1.0 - hedge );
          c = mix( c, gWinter > 0.5 ? mix( ${C(0x645950)}, ${C(0x9a928c)}, m4 * 0.7 ) : mix( ${C(0x486634)}, ${C(0x5c7a40)}, m4 ), hedge );
          hold = mix( hold, 0.12 + 0.2 * smoothstep( 2.0, 9.0, t ), hedge );
          g += p.en * hedge * 0.75 * ( 1.0 - smoothstep( 2.0, 7.0, t ) );
        }
      }
    } else if ( cov.r > 0.012 ) {
      c = mix( c, ${C(0xa5a873)}, smoothstep( 0.1, 0.5, cov.r ) * 0.75 );
      hold = mix( hold, 0.78, smoothstep( 0.1, 0.5, cov.r ) );
    }

    // --- hava üssü: biçilmiş çim, kaplama kenarlarında aşınmış toprak ---
    if ( t < 40.0 ) for ( int i = 0; i < gBaseN; i ++ ) {
      vec2 bd = wp - gBases[ i ].xy;
      if ( dot( bd, bd ) > 2.6e6 ) continue;
      vec2 bl = vec2( - bd.x * gBases[ i ].z - bd.y * gBases[ i ].w, bd.x * gBases[ i ].w - bd.y * gBases[ i ].z );
      float in1 = 1.0 - smoothstep( 0.0, 60.0, max( max( -690.0 - bl.x, bl.x - 240.0 ), abs( bl.y ) - 1370.0 ) );
      if ( in1 <= 0.0 ) continue;
      float pd = 1e4;
      for ( int k = 0; k < ${PAVED.length}; k ++ ) {
        vec2 q = abs( bl - PAVED[ k ].xy ) - PAVED[ k ].zw;
        pd = min( pd, length( max( q, 0.0 ) ) + min( max( q.x, q.y ), 0.0 ) );
      }
      // Uçuş sahası (pistin iki yanı): pist boyunca biçilmiş 24 m'lik şeritler; yerleşim yanında yol yol ezilmiş çim
      float fly = smoothstep( -440.0, -380.0, bl.x ) * in1;
      vec3 mown = mix( ${C(0x8d9f5f)}, ${C(0x9aa86b)}, m3 * 0.6 + n18.z * 0.4 );
      mown *= 1.0 + 0.055 * smoothstep( -0.25, 0.25, sin( bl.x * 0.1309 ) * ( 1.0 - smoothstep( 8.0, 26.0, t ) ) ) - 0.0275;
      c = mix( c, mown * ( 1.0 + ( m4 - 0.5 ) * 0.1 * fine ), 0.62 * fly );
      // Çıplak toprak: kaplama kenarında dar ve kırık bir şerit, yerleşimde daha geniş
      float nz = n18.x * 0.55 + gN( wp / 6.0 ).z * 0.45;
      float wr = mix( 15.0, 8.0, fly );
      float wear = ( 1.0 - smoothstep( wr * 0.15, wr * ( 0.35 + 1.1 * nz ) + t, pd ) ) * min( 1.0, wr / t );
      wear = max( wear, smoothstep( 0.62, 0.8, n70.w * 0.5 + nz * 0.5 ) * ( 1.0 - smoothstep( 20.0, 95.0, pd ) ) * ( 1.0 - fly ) * 0.7 );
      c = mix( c, mix( ${C(0xa39770)}, ${C(0xb5a67f)}, n18.y ) * ( 0.92 + 0.16 * m4 ), wear * 0.72 * in1 );
      grassK = mix( grassK, 0.8, in1 );
      // Kışın üs: kaplamaların çevresinde ezilmiş, çamurlu kar
      hold = mix( hold, 1.0 - 0.42 * wear, in1 );
      soft *= 1.0 - 0.8 * in1;
    }

    // --- orman ---
    float wd = gWoodCut( wp );
    float ks = 0.02 + t * 0.0014;
    float fo = smoothstep( ${N(WOOD_EDGE)} - ks, ${N(WOOD_EDGE)} + ks, wd );
    float pine = gPine( gNs( wp, 420.0, vec2( 3.0 ) ).y * 0.66 + gNs( wp, 130.0, vec2( 7.0 ) ).y * 0.34, smoothstep( 420.0, 950.0, hj ) );
    // Ağaçların yere düşen gölgesi: güneşe doğru taç yüksekliği kadar kaydırılan noktada taç var mı
    // Boyanan taç (malzeme 3B ağaçların altında bunu gölgeye çevirir: groundMaterial.ts)
    float crown = 0.0;
    if ( cov.g > 0.02 && t < 30.0 ) {
      float th = 7.5 * cot;
      if ( t < 5.0 ) {
        float w2 = gWoodCut( wp + s2 * th );
        if ( w2 > ${N(WOOD_EDGE)} - 0.2 ) {
          vec2 sg; vec2 sr; float sc;
          float v = gCrowns( wp + s2 * th, w2 < ${N(WOOD_EDGE)} + 0.2, pine, sg, sr, sc );
          sv *= 1.0 - 0.8 * smoothstep( -0.12 - t * 0.05, 0.16 + t * 0.05, v ) * mix( 1.0 - fo, 1.0, nearK );
        }
      } else {
        float fs = max( gForest( wp + s2 * th * 0.6 ), gForest( wp + s2 * th * 1.3 ) );
        sv *= 1.0 - 0.8 * fs * ( 1.0 - fo ) * ( 1.0 - smoothstep( 12.0, 30.0, t ) );
      }
      // Tek ağaçlar: tacın gölgesi boyuna uzun bir elips, gövdenin dibinden başlayan ince çizgiyle bağlı
      float LR; vec2 li;
      float lc = min( cot, 1.9 );
      float lt = ${N(LONE_CELL * 0.145 * 1.45)} * lc;
      vec2 ld = gLone( wp + s2 * lt, LR, li );
      ld += s2 * ( 1.45 * LR * lc - lt );
      vec2 lq = vec2( dot( ld, s2 ) / sqrt( 1.0 + 0.9 * lc * lc ), ld.x * s2.y - ld.y * s2.x );
      float la = LR / ( LR + t * 0.5 );
      sv *= 1.0 - 0.72 * la * la * ( 1.0 - smoothstep( LR * 0.8 - t * 0.5, LR * 1.1 + t * 0.5, length( lq ) ) ) * ( 1.0 - fk );
      ld = gLone( wp, LR, li );
      if ( t < 1.6 ) {
        float run = - dot( ld, s2 );
        sv *= 1.0 - 0.6 * step( 0.0, run ) * step( run, 1.45 * LR * lc ) * ( 1.0 - smoothstep( 0.3, 0.45 + t * 0.6, abs( ld.x * s2.y - ld.y * s2.x ) ) ) * ( 1.0 - fk );
      }
      float lr = length( ld );
      float lm = ( 1.0 - smoothstep( LR - t * 0.5, LR + t * 0.5, lr ) ) * la * la * ( 1.0 - fk );
      // Yakında ağacın dibi: gölgeli, seyrek ot
      float foot = nearK * ( 1.0 - smoothstep( LR * 0.3, LR * 1.1, lr ) ) * ( 1.0 - fk );
      c = mix( c, ${C(0x5d6e42)}, 0.4 * foot );
      hold -= 0.35 * foot;
      float far = lm * ( 1.0 - nearK );
      c = mix( c, gWinter > 0.5 ? mix( ${C(0x5e5046)}, ${C(0x9a928c)}, li.x * 0.8 ) : mix( ${C(0x547339)}, ${C(0x6b8a47)}, li.x ), far );
      crown = far;
      soft = mix( soft, ld / LR * -0.75, far );
      sv = mix( sv, 1.0, far );
    }
    if ( fo > 0.0 || wd > ${N(WOOD_EDGE)} - 0.2 ) {
      float mix1 = gNs( wp, 340.0, vec2( 3.0 ) ).x;
      vec3 broad = mix( ${C(0x527039)}, ${C(0x6c8a48)}, smoothstep( 0.25, 0.8, mix1 * 0.55 + n70.z * 0.45 ) );
      vec3 fir = ${C(0x44644a)};
      // Orman tabanı: gölgeli toprak, yaprak döküntüsü, çalılar
      vec3 ground = mix( ${C(0x4a5430)}, ${C(0x667040)}, smoothstep( 0.25, 0.75, n18.w * 0.5 + m4 * 0.5 ) );
      ground = mix( ground, ${C(0x6d6444)}, smoothstep( 0.55, 0.8, gN( wp / 5.0 ).y * 0.6 + n18.y * 0.4 ) * 0.5 );
      // Ağaçların altına az ışık iner
      ground *= mix( 1.0, 0.62, smoothstep( 0.0, 0.2, wd - ${N(WOOD_EDGE)} ) );
      // Kış: yapraksız dallar kahve-gri, çam koyu; kar taçların tepesinde (renkte), tabanda gölgeli
      vec3 snowC = vec3( 0.62, 0.65, 0.71 );
      if ( gWinter > 0.5 ) {
        broad = mix( ${C(0x625c56)}, ${C(0x7c756e)}, smoothstep( 0.25, 0.8, mix1 * 0.55 + n70.z * 0.45 ) );
        fir = ${C(0x2c463a)};
        ground = vec3( 0.2, 0.235, 0.3 ) * ( 0.8 + 0.4 * n18.w );
      }
      // Uzak görünüş: tek tek taçlar (k1), daha uzakta öbekler (k2), en uzakta düz ton
      float k1 = 1.0 - smoothstep( 3.6 + 1.6 * gWinter, 7.0 + 3.0 * gWinter, t );
      float k2 = smoothstep( 2.6, 5.0, t ) * ( 1.0 - smoothstep( 11.0, 22.0, t ) );
      // Düz ton tek tek taçların ortalaması (arası karanlık; ton.cjs ile ölçüldü): iğne yapraklıda boşluk daha çok
      float pk = smoothstep( 0.1, 0.9, pine );
      vec3 f = mix( broad, fir * vec3( 1.2, 1.0, 0.86 ), pk * 0.9 ) * mix( 0.66, 0.53, pk );
      if ( gWinter > 0.5 ) f = mix( mix( broad * 0.66, fir * vec3( 1.25, 1.05, 1.0 ), pk ), snowC, mix( 0.23, 0.26, pk ) );
      vec2 fg = vec2( 0.0 );
      float on = fo;
      float fsv = 1.0;
      if ( k1 > 0.0 ) {
        vec2 cg; vec2 cr; float cn;
        float v = gCrowns( wp, abs( wd - ${N(WOOD_EDGE)} ) < 0.2, pine, cg, cr, cn );
        float w1 = 0.1 + t * 0.06;
        float c1 = smoothstep( - w1, w1, v );
        vec3 tc = mix( broad, fir, cn ) * ( 0.74 + 0.36 * cr.y );
        tc = mix( tc, tc * vec3( 1.14, 1.03, 0.8 ), step( 0.78, cr.x ) * ( 1.0 - cn ) );
        tc *= mix( 0.7, 1.06, smoothstep( 0.0, 0.55, v ) );
        // Tacın karı: güneşe ve göğe bakan tepede, ağaçtan ağaca farklı
        // (halka halka durmasın diye benekli ve güneşe bakan yana kayık)
        if ( gWinter > 0.5 ) tc = mix( tc, snowC, smoothstep( 0.2, 0.8, v + ( cr.x - 0.5 ) * 0.4 + ( gN( wp / 4.7 ).x - 0.5 ) * 0.9 + clamp( dot( - cg, s2 ), -1.0, 1.0 ) * 0.16 ) * mix( 0.56, 0.66, cn ) );
        // Taçların arası: orman içinde karanlık, kenarda çayır
        tc = mix( ground * 0.9, tc, c1 );
        f = mix( f, tc, k1 );
        fg = cg * 0.36 * k1 * c1;
        fsv = mix( 1.0, mix( 0.5, 1.0, smoothstep( -0.1, 0.4, v ) ), k1 );
        on = mix( on, max( c1, smoothstep( 0.0, 0.14, wd - ${N(WOOD_EDGE)} ) ), k1 );
      }
      if ( k2 > 0.0 ) {
        vec2 p2 = ( wp + 7.0 ) / 31.0;
        vec2 cg = vec2( 0.0 );
        float v = -1.0;
        float tone = 0.5;
        ivec2 b2 = ivec2( floor( p2 - 0.5 ) );
        for ( int i = 0; i < 4; i ++ ) {
          ivec2 c2 = b2 + ivec2( i & 1, i >> 1 );
          vec4 h2 = gH( c2 );
          vec2 d2 = p2 - ( vec2( c2 ) + 0.5 + ( h2.xy - 0.5 ) * 0.62 );
          float v2 = 1.0 - dot( d2, d2 ) / ( 0.4 + 0.4 * h2.z );
          if ( v2 > v ) { v = v2; cg = - 2.0 * d2; tone = h2.w; }
        }
        f *= mix( 1.0, ( 0.88 + 0.24 * tone ) * mix( 0.8, 1.05, smoothstep( -0.3, 0.6, v ) ), k2 * 0.8 );
        // Kışın uzak orman da benekli: öbekten öbeğe karlı ve koyu
        if ( gWinter > 0.5 ) f = mix( f, snowC, max( 0.0, ( tone - 0.45 ) * 0.42 * smoothstep( 0.0, 0.7, v ) ) * k2 );
        fg += cg * 0.16 * k2;
      }
      // Büyük ölçekte dalgalı tepe örtüsü
      fg += ( re2.rg - 0.5 ) * 0.45 + ( textureLod( gRelief, wp / 260.0 + 0.7, log2( max( t * 256.0 / 260.0, 1.0 ) ) ).rg - 0.5 ) * 0.35;
      f *= 0.92 + 0.16 * re2.b;
      float cn = on * ( 1.0 - nearK );
      c = mix( mix( c, ground, fo * nearK ), f, cn );
      soft = mix( soft * ( 1.0 - 0.5 * fo ), fg, cn );
      sv = mix( sv, sv * fsv, cn );
      grassK = mix( grassK, 0.5, max( fo * nearK, cn ) );
      hold = mix( hold, 0.8, fo * nearK );
      crown = max( crown, cn );
    }
    // Uzakta seyrek ağaçların ortalama tonu
    float thinW = smoothstep( 9.0, 17.0, t ) * ( 1.0 - fo ) * smoothstep( 0.05, 0.4, cov.g ) * 0.4;
    c = mix( c, gWinter > 0.5 ? ${C(0x5e5046)} : ${C(0x64803f)}, thinW );
    hold -= 0.6 * thinW;

    // --- kaya, moloz, kar ---
    float s1 = length( hg.yz );
    float slope = 1.0 - 1.0 / sqrt( 1.0 + s1 * s1 );
    float jit = ( m3 - 0.5 ) * 0.1 + ( m4 - 0.5 ) * 0.06 + ( re2.b - 0.5 ) * 0.12;
    float rockK = smoothstep( 0.15, 0.27, slope + jit ) * smoothstep( 260.0, 700.0, h );
    rockK = max( rockK, smoothstep( 0.30, 0.42, slope + jit ) );
    rockK = max( rockK, smoothstep( 1250.0, 1750.0, hj ) * 0.9 );
    if ( rockK > 0.0 ) {
      // Kabartma: oluklar ve sırtlar (yüzey normaline girer, güneş döndükçe canlı kalır)
      vec4 r3 = textureLod( gRelief, wp / 210.0 + 0.13, log2( max( t * 256.0 / 210.0, 1.0 ) ) );
      vec2 rg = ( re1.rg - 0.5 ) * 0.95 + ( re2.rg - 0.5 ) * 0.85 + ( r3.rg - 0.5 ) * 0.5;
      // Yamaç boyunca inen oluklar: eğimin dik yönünde dar, aşağı doğru uzun
      vec2 fall = hg.yz / max( s1, 1e-3 );
      vec2 side = vec2( - fall.y, fall.x );
      float gx = gN( vec2( wp.y / 58.0, h / 330.0 ) ).x;
      float gz = gN( vec2( wp.x / 58.0, h / 330.0 ) ).x;
      float gx1 = gN( vec2( ( wp.y + 9.0 ) / 58.0, h / 330.0 ) ).x;
      float gz1 = gN( vec2( ( wp.x + 9.0 ) / 58.0, h / 330.0 ) ).x;
      vec2 an = pow( abs( fall ) + 1e-3, vec2( 3.0 ) );
      an /= an.x + an.y;
      float gul = gx * an.x + gz * an.y;
      float steep = smoothstep( 0.35, 0.9, s1 );
      rg += vec2( ( gz1 - gz ) * an.y, ( gx1 - gx ) * an.x ) * 2.6 * steep * ( 1.0 - smoothstep( 12.0, 40.0, t ) );
      // Katmanlar: yumuşak, bükülmüş, yalnız dik yüzde
      float yb = h + ( m2 - 0.5 ) * 190.0 + ( m3 - 0.5 ) * 50.0 + ( re2.b - 0.5 ) * 60.0;
      float band = gN( vec2( yb / 46.0, 4.0 ) ).x * 0.65 + gN( vec2( yb / 13.0, 8.0 ) ).x * 0.35;
      vec3 rk = mix( ${C(0x8a8274)}, ${C(0xa89f8d)}, smoothstep( 0.2, 0.8, m1 * 0.5 + n260.z * 0.5 ) );
      rk = mix( rk, ${C(0x7d7a76)}, smoothstep( 0.45, 0.8, n470.y ) * 0.55 );
      rk *= 1.0 + ( band - 0.5 ) * 0.34 * steep;
      // Çatlaklar ve oluk dipleri koyu, sırtlar açık
      rk *= 0.76 + 0.22 * re2.b + 0.2 * r3.b + ( gul - 0.5 ) * 0.3 * steep;
      vec3 scree = mix( ${C(0xa39b8b)}, ${C(0x93927a)}, m3 ) * ( 0.88 + 0.24 * m4 );
      rk = mix( scree, rk, smoothstep( 0.1, 0.3, slope + jit * 0.8 ) );
      float k = rockK * ( 1.0 - fo * 0.8 );
      c = mix( c, rk, k );
      soft = mix( soft, rg, k );
      grassK = mix( grassK, 0.3, k );
      // Kar kayanın çıkıntılarında ve oluklarında kalır, sırtlar çıplak
      hold = mix( hold, clamp( 0.72 - ( r3.b - 0.5 ) * 0.9 - ( gul - 0.5 ) * 0.7 * steep, 0.12, 1.0 ), k );
      // Zirve karı: düz yerde kalır, dik yüzde ve sırtlarda kaya görünür
      float bare = slope * 900.0 + ( gul - 0.5 ) * 300.0 * steep + ( re2.b - 0.5 ) * 420.0 + ( r3.b - 0.5 ) * 160.0;
      float sk = smoothstep( 1980.0, 2240.0, h + ( m2 - 0.5 ) * 420.0 - bare );
      c = mix( c, ${C(0xeef1f5)}, sk * 0.96 );
      soft = mix( soft, soft * 0.6, sk );
      grassK = mix( grassK, 0.25, sk );
      hold = mix( hold, 1.0, sk );
      crown *= 1.0 - k;
    }

    // --- kumsal ---
    float bj = h + ( m3 - 0.5 ) * 5.0 + ( m4 - 0.5 ) * 2.0;
    float beach = ( 1.0 - smoothstep( 5.0, 9.5, bj ) ) * ( 1.0 - smoothstep( 0.28, 0.4, slope ) ) * ( 1.0 - cov.b ) * ( 1.0 - smoothstep( 40.0, 105.0, shore + ( m3 - 0.5 ) * 50.0 + ( m4 - 0.5 ) * 16.0 ) );
    if ( beach > 0.0 ) {
      vec3 sand = mix( ${C(0xdccda2)}, ${C(0xcdbb8d)}, m3 ) * ( 0.95 + 0.1 * m4 );
      if ( gWinter > 0.5 ) sand *= vec3( 0.62, 0.66, 0.78 );
      // Suyun kıyısında ıslak koyu kum
      sand = mix( sand, ${C(0xa8946a)}, ( 1.0 - smoothstep( 0.2, 1.6, - w ) ) * 0.75 );
      c = mix( c, sand, beach * ( 1.0 - fo * 0.5 ) );
      grassK = mix( grassK, 0.2, beach );
      soft *= 1.0 - 0.7 * beach;
    }
    // Çukur koyu, sırt açık
    c *= 1.0 + ( rel < 0.0 ? 0.26 : 0.14 ) * rel;

    // Su ile karanın buluştuğu ince şerit
    if ( w > - 0.5 ) c = mix( c, bed, smoothstep( 0.0, 0.25, w ) );
    g += soft;
    vec3 n = normalize( vec3( - g.x, 1.0, - g.y ) );
    n = mix( n, vec3( 0.0, 1.0, 0.0 ), smoothstep( -0.2, 0.2, w ) );
    oCol = vec4( c, 0.5 + 0.5 * w / ( abs( w ) + 6.0 ) );
    oAux = vec4( clamp( n.xz * 0.5 + 0.5 + ( dith.xy - 0.5 ) / 255.0, 0.0, 1.0 ), seen * sv, w > 0.0 ? foam : mix( gWinter > 0.5 ? clamp( hold, 0.0, 1.0 ) : grassK, 0.0, crown ) );
  }
`;

/** Rastgele sayı dokusu (256²): gürültü ve hücre sayıları. */
function noiseTexture(): THREE.DataTexture {
  const t = new THREE.DataTexture(noiseData, 256, 256, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = t.minFilter = THREE.LinearFilter;
  t.colorSpace = THREE.NoColorSpace;
  t.needsUpdate = true;
  return t;
}

/**
 * Kabartma dokusu (256², kenarları birbirine oturur): sivri sırtlı, aşınmış yamaç. rg eğim, b yükseklik. Kaya, orman tepesi ve
 * çayırın engebesi bunu üç ölçekte okur.
 */
function reliefTexture(): THREE.DataTexture {
  const S = 256;
  const rng = mulberry32(7723);
  const lat = (k: number) => Float32Array.from({ length: k * k }, () => rng());
  const at = (l: Float32Array, k: number, x: number, y: number): number => {
    const fx = ((x / S) * k + k * 4) % k;
    const fy = ((y / S) * k + k * 4) % k;
    const ix = Math.floor(fx);
    const iy = Math.floor(fy);
    let tx = fx - ix;
    let ty = fy - iy;
    tx = tx * tx * tx * (tx * (tx * 6 - 15) + 10);
    ty = ty * ty * ty * (ty * (ty * 6 - 15) + 10);
    const jx = (ix + 1) % k;
    const jy = (iy + 1) % k;
    const a = l[iy * k + ix];
    const b = l[iy * k + jx];
    const c = l[jy * k + ix];
    const d = l[jy * k + jx];
    return a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty;
  };
  const wx = lat(5);
  const wy = lat(5);
  const oct = [5, 10, 21, 43, 85].map((k) => ({ k, l: lat(k) }));
  const h = new Float32Array(S * S);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      // Bükülmüş koordinat: sırtlar kıvrılır
      const qx = x + (at(wx, 5, x, y) - 0.5) * 60;
      const qy = y + (at(wy, 5, x, y) - 0.5) * 60;
      let sum = 0;
      let amp = 1;
      let w = 1;
      for (const o of oct) {
        const r = 1 - Math.abs(2 * at(o.l, o.k, qx, qy) - 1);
        const v = r * r * w;
        sum += v * amp;
        w = Math.min(1, Math.max(0, v * 1.7));
        amp *= 0.52;
      }
      h[y * S + x] = sum;
    }
  }
  let lo = 1e9;
  let hi = -1e9;
  for (const v of h) {
    lo = Math.min(lo, v);
    hi = Math.max(hi, v);
  }
  const d = new Uint8Array(S * S * 4);
  const hAt = (x: number, y: number) => (h[((y + S) % S) * S + ((x + S) % S)] - lo) / (hi - lo);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const gx = (hAt(x + 1, y) - hAt(x - 1, y)) * 4.5;
      const gy = (hAt(x, y + 1) - hAt(x, y - 1)) * 4.5;
      const k = (y * S + x) * 4;
      d[k] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gx * 0.5)));
      d[k + 1] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gy * 0.5)));
      d[k + 2] = Math.round(255 * hAt(x, y));
      d[k + 3] = 255;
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

/**
 * Haritanın girdi dokuları ve boyayıcı malzeme. Harita değişince sync hepsini yeniden kurar; yapı, yol ya da arazi değişince
 * yalnız o yerin pikselleri yüklenir ve boyacıya bildirilir.
 */
export class MeadowPainter implements GroundPainter {
  readonly uniforms = U;
  readonly material = new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3,
    uniforms: U as unknown as Record<string, THREE.IUniform>,
    vertexShader: 'void main() { gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
    fragmentShader: FS,
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
    fog: false,
  });
  /** Tarla, orman ve yapı yeri (RGBA: kart üç kanallı dokuyu dört gibi saklar). */
  private readonly cover = coverData;
  /** Örtünün (tarla, orman, yapı yeri) ya da yüksekliğin değiştiği yerler: 3B ağaçlar oralarda yeniden kurulur. */
  changed: [number, number, number, number][] = [];
  private mapVersion = -1;
  private clearVersion = -1;
  private circles = new Map<string, Circle>();
  private rects = new Map<string, (typeof baseRects)[number]>();
  /** Ağaçsız daireler (landcover.ts woodCircles). */
  private opens: Circle[] = [];
  /** Haritanın en yüksek noktası (m). */
  top = 0;

  constructor(private readonly renderer: THREE.WebGLRenderer) {}

  /** Yüklü haritaya ve yapılara uydur; değişen yeri boyacıya bildirir. Harita değiştiyse true. */
  sync(bake: GroundBake): boolean {
    let fresh = false;
    if (this.mapVersion !== terrainMap.version) {
      this.mapVersion = terrainMap.version;
      this.load();
      bake.invalidate();
      fresh = true;
    }
    if (this.clearVersion !== clearingsVersion()) {
      this.clearVersion = clearingsVersion();
      this.reclear(bake, fresh);
    }
    return fresh;
  }

  /** Arazi düzleştirildi (ızgara köşe sıraları, dahil): yükseklikler yüklenir, o yer yeniden boyanır. */
  edited(bake: GroundBake, i0: number, j0: number, i1: number, j1: number): void {
    const a = Math.max(0, i0);
    const b = Math.max(0, j0);
    const c = Math.min(TERRAIN_N, i1);
    const d = Math.min(TERRAIN_N, j1);
    if (c < a || d < b) return;
    texRect(this.renderer, U.gHeightTex.value!, heights, TERRAIN_W, a, b, c - a + 1, d - b + 1, 'r');
    const pad = 3;
    this.repaint(bake, -MAP_HALF + (a - pad) * TERRAIN_CELL, -MAP_HALF + (b - pad) * TERRAIN_CELL, -MAP_HALF + (c + pad) * TERRAIN_CELL, -MAP_HALF + (d + pad) * TERRAIN_CELL);
  }

  /** groundBake.ts: bu dikdörtgene düşen ağaçsız daireler (ağaç gölgesi ve taç kadar payla). Kaba düzeyde örtünün ızgarası yeter. */
  area(x0: number, z0: number, x1: number, z1: number, texel: number): boolean {
    U.gOpenN.value = 0;
    if (texel > OPEN_TEXEL) return true;
    const pad = 45;
    let n = 0;
    for (const c of this.opens) {
      const r = (c.wood ?? c.r) + pad;
      if (c.x + r < x0 || c.x - r > x1 || c.z + r < z0 || c.z - r > z1) continue;
      if (n === OPENS) {
        U.gOpenN.value = n;
        return false;
      }
      U.gOpens.value[n++].set(c.x, c.z, r - pad);
    }
    U.gOpenN.value = n;
    return true;
  }

  private repaint(bake: GroundBake, x0: number, z0: number, x1: number, z1: number): void {
    bake.touch(x0, z0, x1, z1);
    this.changed.push([x0, z0, x1, z1]);
  }

  /** Mevsim: kışın zemin karın altındaki hâliyle, orman yapraksız boyanır. Değiştiyse true (yeniden boyanmalı). */
  setWinter(on: boolean): boolean {
    if (U.gWinter.value === (on ? 1 : 0)) return false;
    U.gWinter.value = on ? 1 : 0;
    pineSeason.winter = on;
    return true;
  }

  /** Orman tabanının boyandığı en kaba piksel (m): 3B ağaç halkasının yarıçapına göre. Değiştiyse true (yeniden boyanmalı). */
  setFloor(texel: number): boolean {
    if (Math.abs(U.gFloor.value - texel) < 1e-3) return false;
    U.gFloor.value = texel;
    return true;
  }

  private load(): void {
    U.gNoise.value ??= noiseTexture();
    U.gRelief.value ??= reliefTexture();
    const W = TERRAIN_W;
    // Yükseklikler kopyalanmadan yüklenir; kart yarım duyarlığa kendisi çevirir
    U.gHeightTex.value?.dispose();
    U.gHeightTex.value = floatTexture(heights, W);
    // Kaba yükseklik: sekizer köşelik ortalama (ortalanmış)
    const wide = new Float32Array(WIDE * WIDE);
    const s = TERRAIN_N / (WIDE - 1);
    let top = 0;
    for (let j = 0; j < WIDE; j++) {
      const j0 = Math.max(0, j * s - s / 2);
      const j1 = Math.min(TERRAIN_N, j * s + s / 2);
      for (let i = 0; i < WIDE; i++) {
        const i0 = Math.max(0, i * s - s / 2);
        const i1 = Math.min(TERRAIN_N, i * s + s / 2);
        let sum = 0;
        let n = 0;
        for (let b = j0; b <= j1; b += 2) {
          for (let a = i0; a <= i1; a += 2) {
            const h = heights[b * W + a];
            sum += h > 0 ? h : 0;
            if (h > top) top = h;
            n++;
          }
        }
        wide[j * WIDE + i] = sum / n;
      }
    }
    U.gWideTex.value?.dispose();
    U.gWideTex.value = floatTexture(wide, WIDE);
    U.gGrid.value.set(W, MAP_SIZE, top + 60, WIDE);
    this.top = top + 1;
    const c = this.cover;
    for (let k = 0, o = 0; k < W * W; k++, o += 4) {
      c[o] = fieldGrid[k];
      c[o + 1] = forestGrid[k];
      c[o + 2] = 0;
      c[o + 3] = 255;
    }
    this.circles.clear();
    this.rects.clear();
    U.gCoverTex.value?.dispose();
    const t = new THREE.DataTexture(c, W, W, THREE.RGBAFormat);
    t.magFilter = t.minFilter = THREE.LinearFilter;
    t.colorSpace = THREE.NoColorSpace;
    t.needsUpdate = true;
    U.gCoverTex.value = t;
  }

  /** Yapı ve yol açıklıkları: yalnız eklenen ve kalkanların çevresi yeniden hesaplanır. */
  private reclear(bake: GroundBake, fresh: boolean): void {
    const next = new Map<string, Circle>();
    // Üssün açıklığı daire değil tel örgünün dikdörtgeni (baseRects)
    for (const o of clearingsIn(-MAP_HALF, -MAP_HALF, MAP_HALF, MAP_HALF)) if (o.r < 1000) next.set(`${o.x.toFixed(1)}|${o.z.toFixed(1)}|${o.r.toFixed(1)}`, o);
    const rects = new Map(baseRects.map((r) => [`${r.x.toFixed(1)}|${r.z.toFixed(1)}|${r.h.toFixed(3)}`, r]));
    const areas: [number, number, number, number][] = [];
    const ring = (x: number, z: number, r: number) => areas.push([x - r, z - r, x + r, z + r]);
    // Örtünün yumuşak geçişi ya da ağaçsız daire (kenarındaki taçlarla): hangisi genişse
    const span = (o: Circle) => Math.max(o.r * 1.4, (o.wood ?? 0) + 20);
    this.opens = woodCircles();
    for (const [k, o] of next) if (!this.circles.has(k)) ring(o.x, o.z, span(o));
    for (const [k, o] of this.circles) if (!next.has(k)) ring(o.x, o.z, span(o));
    for (const [k, o] of rects) if (!this.rects.has(k)) ring(o.x, o.z, Math.hypot(o.hw, o.hl) + 120);
    for (const [k, o] of this.rects) if (!rects.has(k)) ring(o.x, o.z, Math.hypot(o.hw, o.hl) + 120);
    this.circles = next;
    this.rects = rects;
    U.gBaseN.value = Math.min(BASES, baseRects.length);
    for (let i = 0; i < U.gBaseN.value; i++) {
      const r = baseRects[i];
      U.gBases.value[i].set(r.x - Math.cos(r.h) * 244, r.z - Math.sin(r.h) * 244, Math.cos(r.h), Math.sin(r.h));
    }
    if (!areas.length) return;
    const W = TERRAIN_W;
    const c = this.cover;
    let n = 0;
    for (const [x0, z0, x1, z1] of merge(areas)) {
      const i0 = Math.max(0, Math.floor((x0 + MAP_HALF) / TERRAIN_CELL));
      const i1 = Math.min(TERRAIN_N, Math.ceil((x1 + MAP_HALF) / TERRAIN_CELL));
      const j0 = Math.max(0, Math.floor((z0 + MAP_HALF) / TERRAIN_CELL));
      const j1 = Math.min(TERRAIN_N, Math.ceil((z1 + MAP_HALF) / TERRAIN_CELL));
      if (i1 < i0 || j1 < j0) continue;
      const near = clearingsIn(x0 - 50, z0 - 50, x1 + 50, z1 + 50).filter((o) => o.r < 1000);
      for (let j = j0; j <= j1; j++) {
        for (let i = i0; i <= i1; i++) {
          const k = j * W + i;
          const x = -MAP_HALF + i * TERRAIN_CELL;
          const z = -MAP_HALF + j * TERRAIN_CELL;
          const v0 = clearFactorIn(near, x, z);
          let b = 1;
          for (const o of baseRects) {
            const fx = Math.sin(o.h);
            const fz = -Math.cos(o.h);
            const u = Math.abs((x - o.x) * fx + (z - o.z) * fz) - o.hl;
            const s = Math.abs(-(x - o.x) * fz + (z - o.z) * fx) - o.hw;
            b = Math.min(b, smoothstep(0, 90, Math.max(u, s)));
          }
          const v = Math.min(v0, b);
          // Tarla yapının altında kesilir (2. kanal) ama silinmez: parsel ortasından okunur, ortasına ev kurulunca bütünü
          // kayboluyordu. Yalnız üssün dikdörtgeni siler
          c[k * 4] = fieldGrid[k] * b;
          c[k * 4 + 1] = forestGrid[k] * v;
          c[k * 4 + 2] = 255 * (1 - v);
        }
      }
      if (!fresh) {
        texRect(this.renderer, U.gCoverTex.value!, c, TERRAIN_W, i0, j0, i1 - i0 + 1, j1 - j0 + 1, 'rgba');
        this.repaint(bake, x0 - 3 * TERRAIN_CELL, z0 - 3 * TERRAIN_CELL, x1 + 3 * TERRAIN_CELL, z1 + 3 * TERRAIN_CELL);
      }
      n++;
    }
    if (fresh && n) U.gCoverTex.value!.needsUpdate = true;
  }
}

/**
 * Dokunun yalnız bir dikdörtgenini yükle (bütün doku 8–16 MB: her yapıda telefonda takılma olurdu). data: dokunun tamamı
 * (satır boyu stride); kind: tek kanallı kesirli, iki ya da dört kanallı bayt.
 */
export function texRect(
  renderer: THREE.WebGLRenderer, tex: THREE.Texture, data: Float32Array | Uint8Array, stride: number, x: number, y: number, w: number, h: number, kind: 'r' | 'rg' | 'rgba',
): void {
  const gl = renderer.getContext() as WebGL2RenderingContext;
  const id = (renderer.properties.get(tex) as { __webglTexture?: WebGLTexture }).__webglTexture;
  // Doku daha hiç yüklenmedi: ilk kullanımda güncel dizinin tamamı gider
  if (!id) return;
  renderer.state.bindTexture(gl.TEXTURE_2D, id);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.pixelStorei(gl.UNPACK_ROW_LENGTH, stride);
  gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, x);
  gl.pixelStorei(gl.UNPACK_SKIP_ROWS, y);
  if (kind === 'r') gl.texSubImage2D(gl.TEXTURE_2D, 0, x, y, w, h, gl.RED, gl.FLOAT, data as Float32Array);
  else gl.texSubImage2D(gl.TEXTURE_2D, 0, x, y, w, h, kind === 'rg' ? gl.RG : gl.RGBA, gl.UNSIGNED_BYTE, data as Uint8Array);
  gl.pixelStorei(gl.UNPACK_ROW_LENGTH, 0);
  gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, 0);
  gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0);
}

function floatTexture(data: Float32Array, w: number): THREE.DataTexture {
  const t = new THREE.DataTexture(data, w, w, THREE.RedFormat, THREE.FloatType);
  t.internalFormat = 'R16F';
  t.magFilter = t.minFilter = THREE.LinearFilter;
  t.colorSpace = THREE.NoColorSpace;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}

/**
 * Küçük alanları 1,5 km'lik karolarda topla: yol boyunca yüzlerce küçük daire birkaç parçada yüklensin, uzak yapılar ayrı
 * kalsın.
 */
export function merge(list: [number, number, number, number][]): [number, number, number, number][] {
  const tiles = new Map<string, [number, number, number, number]>();
  for (const r of list) {
    const key = `${Math.floor((r[0] + r[2]) / 3000)}|${Math.floor((r[1] + r[3]) / 3000)}`;
    const t = tiles.get(key);
    if (!t) tiles.set(key, [...r]);
    else {
      t[0] = Math.min(t[0], r[0]);
      t[1] = Math.min(t[1], r[1]);
      t[2] = Math.max(t[2], r[2]);
      t[3] = Math.max(t[3], r[3]);
    }
  }
  return [...tiles.values()];
}
