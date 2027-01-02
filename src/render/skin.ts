// Uçak kaplaması gölgelendiricide: gerçek boya ve kamuflaj deseni, yapı malzemesine göre doku, egzoz isi ve ulusal
// armalar. Hepsi modelin kendi ekseninde (metre) hesaplanır: UV gerekmez, desen ve armalar kavisli yüzeye oturur,
// model büyütülse de (uzak görünüm) doku ölçeği doğru kalır.
//
// Doku (yüksek ayrıntıda):
//   - metal: panel çizgileri (gövdede çerçeve ve dikiş, kanatta nervür hizası), yanlarında perçin sıraları, panelden
//     panele ton ve parlaklık farkı (alüminyum levhalar aynı tonda değildir);
//   - ahşap: kontrplak üstüne boya, pürüzsüz; yalnız büyük birleşim çizgileri, hafif dolgu dalgası;
//   - kumaş: nervür bantları, aralarında hafif sarkma gölgesi, kiriş çizgileri.
// Çizgiler pikselden ince kalınca söner (uzakta kıpırtı ve hare olmaz).

import * as THREE from 'three';
import { ATMO_PARS, linkAtmosphere } from './atmosphere';
import { BAKE_GLSL, bakeU } from './groundBake';
import { NATION_ID, type Livery, type MarkSpot, type Nation } from './liveries';
import { SELF_SHADOW_PARS, selfShadowUniforms } from './selfShadow';
import { wetBodyVs, wetBodyVsPars, wetKey, wetLevel, wetMark, wetPars, wetU } from './wet';

export interface SkinInfo {
  livery: Livery;
  /** Burnun z'si (renkli burun ve parlama önleyici bant). */
  noseZ: number;
  /** Kanat açıklığı (m): kamuflaj lekelerinin ölçeği. */
  span: number;
  /** Egzoz çıkışları (x ≥ 0, karşı yan aynalı; w: is izinin boyu). */
  soot: THREE.Vector4[];
  /** Arma yerleri (en çok 6: iki kanat, iki gövde yanı, iki kuyruk yüzü). */
  marks: (MarkSpot & { fin?: boolean })[];
  nation: Nation | null;
}

const MAX_SOOT = 6;
const MAX_MARKS = 6;

const lin = (hex: number) => {
  const c = new THREE.Color(hex);
  return `vec3( ${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)} )`;
};

// Arma renkleri (doğrusal)
const MK = {
  RAF_BLUE: lin(0x2b3a64),
  RAF_RED: lin(0xa8302c),
  // 1947'den sonraki parlak rozet renkleri (D tipi)
  RAF_BLUE_D: lin(0x22427f),
  RAF_RED_D: lin(0xc42430),
  WHITE: lin(0xeeeee8),
  YELLOW: lin(0xd8b63c),
  BLACK: lin(0x1c1c1e),
  WORN_BLACK: lin(0x474649),
  US_BLUE: lin(0x223a6a),
  // FS 31136 (Insignia Red)
  US_RED: lin(0xa92b2f),
  SOV_RED: lin(0xb02a26),
  HINO_RED: lin(0xb4262a),
  FR_BLUE: lin(0x24408c),
  DDR_RED: lin(0xcc2a22),
  DDR_GOLD: lin(0xe8bc12),
};

const PARS = /* glsl */ `
  varying vec3 vSkP;
  varying vec3 vSkN;
  uniform vec3 skTop0;
  uniform vec3 skTop1;
  uniform vec3 skTop2;
  uniform vec3 skUnder;
  uniform vec3 skSides;
  uniform vec3 skNose;
  /** x desen (0 tek renk, 1 dalgalı, 2 kıymık, 3 yumuşak), y ton sayısı, z yüksek yanlar, w üç tonlu donanma */
  uniform vec4 skA;
  /** x burun z, y burun boyu (0 yok), z yalnız üstte, w desen ölçeği */
  uniform vec4 skB;
  /** x malzeme (0 metal, 1 ahşap), y arka kaplama z, z arka kaplama (0 yok, 1 kumaş, 2 ahşap), w is izi sayısı */
  uniform vec4 skC;
  uniform vec4 skSoot[ ${MAX_SOOT} ];
  uniform vec4 skMarkP[ ${MAX_MARKS} ];
  uniform vec4 skMarkN[ ${MAX_MARKS} ];
  uniform vec4 skMarkT[ ${MAX_MARKS} ];
  /** x ulus (0 yok), y arma sayısı */
  uniform vec2 skNat;
  /** x yıpranma, y ton çarpanı, z yan benek yoğunluğu */
  uniform vec4 skD;
  #ifdef SKIN_FINE
  uniform vec4 skFl;
  uniform vec3 skFc;
  uniform vec4 skAb[ 2 ];
  uniform float skAbFade;
  #endif
  #ifndef SKIN_DETAIL
  /** Sade modelde süslü boya (liveries.ts paint): 0 yok, 1 kızıl diş, 2 yaban arısı, 3 orman sisi */
  uniform float skPaint;
  // Renk (rgb) ve payı (a): tabanı skP.z = zb'de y0..y1, ucu (za, ya)'da olan üçgen diş; kenarı beyaz
  float skTooth( vec2 q, float zb, float y0, float y1, float za, float ya, float e ) {
    float t = ( q.x - za ) / ( zb - za );
    return min( t * abs( zb - za ), 0.5 * ( y1 - y0 ) * t - abs( q.y - mix( ya, 0.5 * ( y0 + y1 ), t ) ) - e );
  }
  vec3 skPainted( vec3 c, vec3 n, vec3 p ) {
    float ax = abs( p.x );
    vec3 white = vec3( 0.68, 0.66, 0.6 );
    bool fin = ax < 0.2 && n.y < 0.75;
    if ( skPaint < 1.5 ) {
      // Kızıl diş (Batı Alman F-84F'i): köpekbalığı ağzı, göz, halkalar, uçlar, flap dipleri, dümen çizgileri. Yerler ozel_f84fde.py'den
      vec3 red = vec3( 0.42, 0.024, 0.022 );
      if ( p.z > 4.05 && ax > 0.02 ) {
        float k = clamp( ( p.z - 4.1 ) / 1.36, 0.0, 1.0 );
        float top = mix( -0.31, 0.215, sqrt( k ) * 0.55 + k * 0.45 );
        float low = mix( -0.5, -0.37, k );
        if ( p.y < top && p.y > low ) {
          c = red;
          // Dişler üstten ve alttan, burna doğru iri; dudakta yok
          float tw = mix( 0.13, 0.2, k );
          float s = abs( fract( p.z / tw ) - 0.5 ) * 2.0;
          float len = ( top - low ) * 0.42;
          if ( p.z < 5.44 && ( top - p.y < len * ( 1.0 - s ) || p.y - low < len * ( 1.0 - abs( fract( p.z / tw + 0.5 ) - 0.5 ) * 2.0 ) ) ) c = white;
        }
        float eye = length( ( p.zy - vec2( 4.62, 0.36 ) ) * vec2( 0.5, 1.0 ) );
        if ( n.y < 0.9 && eye < 0.062 ) c = eye < 0.022 ? vec3( 0.03 ) : white;
      }
      if ( abs( p.z - 0.8 ) < 0.03 && ax < 0.75 && p.y > 0.088 ) c = red;
      if ( abs( p.z + 1.4 ) < 0.03 && ax < 0.75 && p.y > -0.12 && p.y < 0.59 ) c = red;
      if ( ax > 4.97 || ( p.z < -5.2 && ax > 2.03 ) ) c = red;
      if ( n.y > 0.5 && ax > 0.85 && ax < 1.46 && p.z > -1.9 && p.z < -0.36 - 0.3 * ( ax - 0.9 ) ) c = red;
      if ( fin && p.y > 0.45 && p.z < -5.5 ) {
        float s = 4.3055 - ( p.y - 0.42 * p.z );
        if ( p.z < -5.572 - 0.55 * ( p.y - 0.468 ) && s > 0.0 && s < 1.56 && mod( s, 0.142 ) < 0.0758 ) c = red;
        // Yıldızların yerine küçük üçgenler
        vec2 q = vec2( p.z + 6.35 + 0.42 * ( p.y - 1.76 ) * 1.45, mod( p.y, 0.17 ) - 0.085 );
        if ( p.y > 1.74 && p.y < 2.46 && abs( q.x ) + abs( q.y ) < 0.062 ) c = red;
      }
    } else if ( skPaint < 2.5 ) {
      // Yaban arısı (CL-13): sarı burun halkası, beyaz kenarlı kara dişler, kuyruğun önü sarı, ardında beş diş. Yerler ozel_cl13.py'den
      vec3 yellow = vec3( 0.83, 0.46, 0.012 );
      vec3 black = vec3( 0.017 );
      if ( p.z > 3.5 && ax > 0.02 ) {
        vec2 q = p.zy;
        float d = max( max( skTooth( q, 4.716, 0.0575, 0.404, 3.616, 0.2785, 0.0 ), skTooth( q, 4.716, -0.3085, 0.0805, 3.545, -0.232, 0.0 ) ),
          skTooth( q, 4.716, -0.70, -0.2995, 3.56, -0.6225, 0.0 ) );
        if ( d > 0.0 ) c = d > 0.031 ? black : white;
        if ( p.z > 4.69 ) c = p.z > 4.715 ? yellow : white;
      }
      // Kuyruk: önü ve dibindeki dolgu sarı; ardında dibi yamuk, ucu üst köşesinde beş diş, dişlerin ardı koyu metal
      if ( ax < 0.13 && p.y > 0.45 && p.y < 2.26 && p.z < -3.655 && n.y < 0.9 ) {
        float r = ( 2.24 - p.y ) / 0.348;
        float kn = -5.353 + 0.70 * ( 2.24 - p.y );
        if ( p.z > min( kn, -4.15 ) ) c = p.z > kn || p.z > -4.15 ? yellow : c;
        else {
          float t = ( kn - p.z ) / ( 0.737 + 0.13 * floor( r ) );
          float d = 0.92 * ( 1.0 - t ) - fract( r );
          c = d > 0.05 ? black : ( d > -0.05 || p.z > kn - 0.03 ? white : c * 0.42 );
        }
      }
    } else {
      // Orman sisi (CL-13): yeşil-gri örtme, altı açık gri. Sınırlar ozel_cl13.py'deki eğrilerin sadesi (a: tepeden açı / pi, sol artı)
      float a = atan( p.x, p.y + 0.05 ) / 3.14159;
      float g = 0.0;
      if ( ax < 0.2 && p.y > 0.47 && p.z < -3.6 ) {
        // Dikey kuyruk: ardı yeşil, önü ve uçtaki levha gri; bayrak ve mavi arma
        float b = p.x > 0.0
          ? ( p.y < 1.55 ? -5.37 : p.y < 1.94 ? -5.37 + 0.85 * ( p.y - 1.55 ) : -5.04 - 0.7 * ( p.y - 1.94 ) )
          : ( p.y < 0.85 ? -4.93 + 1.2 * ( 0.85 - p.y ) : p.y < 1.75 ? -4.95 + 0.1 * ( p.y - 0.85 ) : -4.86 - 0.86 * ( p.y - 1.75 ) );
        g = step( p.z, p.y > 2.37 ? -5.72 : b );
        if ( g > 0.5 ) c = vec3( 0.0887, 0.0802, 0.0409 );
        float u = p.z + 5.255 - 0.08 * ( p.y - 1.72 );
        if ( abs( u ) < 0.28 && p.y > 1.55 && p.y < 1.9 ) c = p.y > 1.79 ? vec3( 0.014 ) : p.y > 1.67 ? vec3( 0.55, 0.015, 0.014 ) : vec3( 0.79, 0.54, 0.012 );
        vec2 s = vec2( p.z + 4.84, p.y - 1.24 );
        if ( abs( s.x ) < 0.13 && s.y < 0.19 && s.y > -0.25 + abs( s.x ) * 0.9 ) {
          c = vec3( 0.62, 0.55, 0.58 );
          if ( abs( s.x ) < 0.045 || abs( s.y ) < 0.035 ) c = vec3( 0.023, 0.053, 0.39 );
          if ( abs( s.x + s.y * 0.35 ) < 0.018 && abs( s.y ) < 0.12 ) c = vec3( 0.77, 0.63, 0.023 );
        }
        return c;
      }
      if ( p.y < -0.74 ) return skUnder; // takım ve karın
      if ( p.z < -4.2 && ax > 0.55 ) g = p.x < 0.0 || ax < 1.0 ? 1.0 : 0.0; // yatay kuyruk: sağı bütün, solu dibi yeşil
      else if ( ax > 0.8 && p.z < 2.4 && p.z > -3.6 ) {
        // Kanat: sol dışta ve dipte, sağda ortada ve uçta yeşil
        float k = max( 0.0, 0.54 - p.z );
        if ( p.x > 0.0 ) g = ax > 3.9 + 0.32 * max( 0.0, - p.z - 0.85 ) || ax < min( 1.56 + ( p.z > 0.54 ? 0.85 * ( p.z - 0.54 ) : 0.78 * k ), 3.0 ) ? 1.0 : 0.0;
        else g = ax > 4.25 + 0.42 * max( 0.0, - p.z - 1.0 ) || ( ax > 1.18 + 0.95 * p.z && ax < 3.65 + 0.85 * min( p.z, 0.0 ) ) ? 1.0 : 0.0;
      } else {
        // Gövde: önde geniş, ortada eğik kuşak, arkada sağ yan
        c = abs( a ) < 0.722 ? vec3( 0.238, 0.262, 0.266 ) : skUnder;
        float ap = max( a, 0.0 );
        float an = max( - a, 0.0 );
        if ( p.z > ( a > 0.0 ? 0.52 - 0.35 * a : 0.52 + 2.7 * pow( an, 1.15 ) ) && p.z < ( a > 0.0 ? 4.05 - 3.4 * a * a : 4.05 + 0.9 * a * a ) ) g = 1.0;
        if ( p.z > ( a > 0.0 ? -2.82 - 1.6 * min( ap, 0.22 ) : -2.82 + 0.85 * an ) && p.z < ( a > 0.0 ? -1.28 - 1.5 * min( ap, 0.3 ) : -1.28 + 1.25 * an ) ) g = 1.0;
        if ( a < 0.02 && p.z < -4.34 + 0.92 * a * a && p.z > -5.05 ) g = 1.0;
        if ( abs( a ) > 0.722 ) g = 0.0;
        if ( g > 0.5 ) c = vec3( 0.0887, 0.0802, 0.0409 );
        if ( p.z > 2.93 && abs( a ) < 0.243 && n.y > 0.2 ) c = vec3( 0.045, 0.041, 0.036 );
        return c;
      }
      c = n.y > -0.05 ? ( g > 0.5 ? vec3( 0.0887, 0.0802, 0.0409 ) : vec3( 0.238, 0.262, 0.266 ) ) : skUnder;
    }
    return c;
  }
  #endif

  float skHash3( vec3 c ) { return fract( sin( dot( c, vec3( 12.9898, 78.233, 37.719 ) ) ) * 43758.5453 ); }
  float skNoise( vec3 p ) {
    vec3 i = floor( p );
    vec3 f = fract( p );
    f = f * f * ( 3.0 - 2.0 * f );
    float a = skHash3( i );
    float b = skHash3( i + vec3( 1.0, 0.0, 0.0 ) );
    float c = skHash3( i + vec3( 0.0, 1.0, 0.0 ) );
    float d = skHash3( i + vec3( 1.0, 1.0, 0.0 ) );
    float e = skHash3( i + vec3( 0.0, 0.0, 1.0 ) );
    float g = skHash3( i + vec3( 1.0, 0.0, 1.0 ) );
    float h = skHash3( i + vec3( 0.0, 1.0, 1.0 ) );
    float k = skHash3( i + vec3( 1.0, 1.0, 1.0 ) );
    return mix( mix( mix( a, b, f.x ), mix( c, d, f.x ), f.y ), mix( mix( e, g, f.x ), mix( h, k, f.x ), f.y ), f.z );
  }
  #ifdef SKIN_FINE
  /** skNoise'ın eğimi (p'ye göre). */
  vec3 skNoiseD( vec3 p ) {
    vec3 i = floor( p );
    vec3 f = fract( p );
    vec3 u = f * f * ( 3.0 - 2.0 * f );
    vec3 du = 6.0 * f * ( 1.0 - f );
    float a = skHash3( i );
    float b = skHash3( i + vec3( 1.0, 0.0, 0.0 ) );
    float c = skHash3( i + vec3( 0.0, 1.0, 0.0 ) );
    float d = skHash3( i + vec3( 1.0, 1.0, 0.0 ) );
    float e = skHash3( i + vec3( 0.0, 0.0, 1.0 ) );
    float g = skHash3( i + vec3( 1.0, 0.0, 1.0 ) );
    float h = skHash3( i + vec3( 0.0, 1.0, 1.0 ) );
    float k = skHash3( i + vec3( 1.0, 1.0, 1.0 ) );
    float k0 = b - a;
    float k1 = c - a;
    float k2 = e - a;
    float k3 = a - b - c + d;
    float k4 = a - c - e + h;
    float k5 = a - b - e + g;
    float k6 = -a + b + c - d + e - g - h + k;
    return du * vec3( k0 + k3 * u.y + k5 * u.z + k6 * u.y * u.z, k1 + k3 * u.x + k4 * u.z + k6 * u.z * u.x, k2 + k4 * u.y + k5 * u.x + k6 * u.x * u.y );
  }
  #endif
  /** sp aralıklı, w yarı kalınlıklı çizgi (kenar yumuşatmalı); piksel çizgiden çok büyüyünce söner. */
  float skLine( float c, float sp, float w ) {
    float fw = fwidth( c );
    float d = abs( fract( c / sp + 0.5 ) - 0.5 ) * sp;
    return ( 1.0 - smoothstep( w, w + fw * 1.5, d ) ) * ( 1.0 - smoothstep( 0.02, 0.06, fw ) );
  }
  /** Beş köşeli yıldızın işaretli uzaklığı (iç negatif), r dış yarıçap, rf iç oran. */
  float skStar( vec2 p, float r, float rf ) {
    const vec2 k1 = vec2( 0.809016994375, -0.587785252292 );
    const vec2 k2 = vec2( -0.809016994375, -0.587785252292 );
    p.x = abs( p.x );
    p -= 2.0 * max( dot( k1, p ), 0.0 ) * k1;
    p -= 2.0 * max( dot( k2, p ), 0.0 ) * k2;
    p.x = abs( p.x );
    p.y -= r;
    vec2 ba = rf * vec2( -k1.y, k1.x ) - vec2( 0.0, 1.0 );
    float h = clamp( dot( p, ba ) / dot( ba, ba ), 0.0, r );
    return length( p - ba * h ) * sign( p.y * ba.x - p.x * ba.y );
  }
  /** a–b doğru parçasına uzaklık. */
  float skSeg( vec2 p, vec2 a, vec2 b ) {
    vec2 pa = p - a;
    vec2 ba = b - a;
    return length( pa - ba * clamp( dot( pa, ba ) / dot( ba, ba ), 0.0, 1.0 ) );
  }
  /** Arma rengi ve örtüsü (a): q arma düzleminde yarıçap birimi, kind 0 kanat, 1 gövde, 2 kuyruk; aa kenar genişliği. */
  vec4 skInsignia( vec2 q, float kind, float aa ) {
    float d = length( q );
    vec4 c = vec4( 0.0 );
    int nat = int( skNat.x + 0.5 );
    #define SK_FILL( sd, col ) c = mix( c, vec4( col, 1.0 ), 1.0 - smoothstep( -aa, aa, sd ) );
    if ( nat == 1 ) {
      if ( kind > 1.5 ) {
        // Kuyruk bayrağı: önden kırmızı, beyaz, mavi dikey şeritler
        float box = max( abs( q.x ) - 0.75, abs( q.y ) - 1.0 );
        SK_FILL( box, ${MK.RAF_BLUE} )
        SK_FILL( max( box, -q.x - 0.25 ), ${MK.WHITE} )
        SK_FILL( max( box, -q.x + 0.25 ), ${MK.RAF_RED} )
      } else if ( kind > 0.5 ) {
        SK_FILL( d - 1.0, ${MK.YELLOW} ) SK_FILL( d - 0.84, ${MK.RAF_BLUE} ) SK_FILL( d - 0.56, ${MK.WHITE} ) SK_FILL( d - 0.3, ${MK.RAF_RED} )
      } else {
        SK_FILL( d - 1.0, ${MK.RAF_BLUE} ) SK_FILL( d - 0.45, ${MK.RAF_RED} )
      }
    } else if ( nat == 2 && kind < 1.5 ) {
      // Balkenkreuz: beyaz kenarlı siyah haç
      vec2 a = abs( q );
      float o = min( max( a.x - 1.0, a.y - 0.31 ), max( a.x - 0.31, a.y - 1.0 ) );
      float i = min( max( a.x - 0.86, a.y - 0.16 ), max( a.x - 0.16, a.y - 0.86 ) );
      SK_FILL( o, ${MK.WHITE} ) SK_FILL( i, ${MK.BLACK} )
    } else if ( nat == 3 && kind < 1.5 ) {
      // Mavi disk ve iki yanında çubuk, beyaz yıldız ve beyaz çubuk içleri
      float bar = max( abs( q.x ) - 1.75, abs( q.y ) - 0.33 );
      SK_FILL( min( bar, d - 1.0 ), ${MK.US_BLUE} )
      SK_FILL( max( abs( abs( q.x ) - 1.28 ) - 0.42, abs( q.y ) - 0.2 ), ${MK.WHITE} )
      SK_FILL( skStar( q, 0.96, 0.46 ), ${MK.WHITE} )
    } else if ( ( nat == 11 || nat == 12 ) && kind < 1.5 ) {
      // ABD, 1947'den sonra (MIL-I-6140 oranları: çubuk boyu yıldızın yarıçapı, eni yarısı; kırmızı şerit çubuğun üçte biri; mavi
      // kenar yarıçapın sekizde biri). q birimi kenarla birlikte diskin yarıçapı
      float bx = abs( q.x ) - 1.778;
      float in1 = 0.889 - d;
      if ( nat == 11 ) { SK_FILL( min( max( abs( q.x ) - 1.889, abs( q.y ) - 0.333 ), d - 1.0 ), ${MK.US_BLUE} ) }
      SK_FILL( max( max( bx, abs( q.y ) - 0.222 ), in1 ), ${MK.WHITE} )
      SK_FILL( max( max( bx, abs( q.y ) - 0.074 ), in1 ), ${MK.US_RED} )
      SK_FILL( skStar( q, 0.889, 0.4 ), ${MK.WHITE} )
    } else if ( nat == 10 && kind < 1.5 ) {
      // ABD, 1942 ortasına dek: mavi diskte beyaz yıldız, ortasında iç beşgene teğet kırmızı disk; yan çubuk yok
      SK_FILL( d - 1.0, ${MK.US_BLUE} )
      SK_FILL( skStar( q, 0.96, 0.46 ), ${MK.WHITE} )
      SK_FILL( d - 0.35, ${MK.RAF_RED} )
    } else if ( nat == 4 ) {
      // Beyaz kenarlı kırmızı yıldız (kuyrukta da)
      SK_FILL( skStar( q, 1.0, 0.46 ), ${MK.WHITE} )
      SK_FILL( skStar( q, 0.8, 0.46 ) , ${MK.SOV_RED} )
    } else if ( nat == 18 ) {
      // Savaş sonrası Sovyet yıldızı: sivri kollu; beyaz kenarın dışında ince kırmızı çizgi
      float st = skStar( q, 1.0, 0.385 );
      SK_FILL( st, ${MK.SOV_RED} )
      SK_FILL( st + 0.019, ${MK.WHITE} )
      SK_FILL( st + 0.084, ${MK.SOV_RED} )
    } else if ( nat == 5 && kind < 1.5 ) {
      if ( kind > 0.5 ) { SK_FILL( d - 1.0, ${MK.WHITE} ) SK_FILL( d - 0.8, ${MK.HINO_RED} ) }
      else { SK_FILL( d - 0.85, ${MK.HINO_RED} ) }
    } else if ( nat == 20 && kind < 1.5 ) {
      if ( kind > 0.5 ) { SK_FILL( d - 1.0, ${MK.WHITE} ) SK_FILL( d - 0.935, ${MK.HINO_RED} ) }
      else { SK_FILL( d - 0.85, ${MK.HINO_RED} ) }
    } else if ( nat == 21 && kind < 1.5 ) {
      SK_FILL( d - 1.0, ${MK.WHITE} ) SK_FILL( d - 0.9, ${MK.HINO_RED} )
    } else if ( nat == 6 ) {
      if ( kind > 1.5 ) {
        float box = max( abs( q.x ) - 0.75, abs( q.y ) - 1.0 );
        SK_FILL( box, ${MK.RAF_RED} )
        SK_FILL( max( box, -q.x - 0.25 ), ${MK.WHITE} )
        SK_FILL( max( box, -q.x + 0.25 ), ${MK.FR_BLUE} )
      } else {
        SK_FILL( d - 1.0, ${MK.RAF_RED} ) SK_FILL( d - 0.66, ${MK.WHITE} ) SK_FILL( d - 0.33, ${MK.FR_BLUE} )
      }
    } else if ( nat == 7 && abs( kind - 1.0 ) > 0.5 ) {
      // Doğu Almanya (LSK, 1956–59): armasız siyah-kırmızı-altın baklava; ince siyah kenar, beyaz çizgi, şeritler arasında beyaz
      // boşluk. Gövdede yok (kanat ve kuyruk); q.x bakanın sağına (siyah hep solda, çağıran ayarlar)
      float ax = abs( q.x ) + abs( q.y );
      float inner = ( ax - 0.82 ) * 0.7071;
      SK_FILL( ( ax - 1.0 ) * 0.7071, ${MK.BLACK} )
      SK_FILL( ( ax - 0.93 ) * 0.7071, ${MK.WHITE} )
      SK_FILL( max( inner, q.x + 0.41 ), ${MK.BLACK} )
      SK_FILL( max( inner, abs( q.x ) - 0.33 ), ${MK.DDR_RED} )
      SK_FILL( max( inner, 0.41 - q.x ), ${MK.DDR_GOLD} )
    } else if ( nat == 13 && abs( kind - 1.0 ) > 0.5 ) {
      // Doğu Almanya (1959'dan): aynı baklava, geniş kırmızı şeridin üstünde altın çelenk içinde çekiç ve pergel. Gövdede yok
      float ax = abs( q.x ) + abs( q.y );
      float inner = ( ax - 0.89 ) * 0.7071;
      SK_FILL( ( ax - 1.0 ) * 0.7071, ${MK.BLACK} )
      SK_FILL( ( ax - 0.95 ) * 0.7071, ${MK.WHITE} )
      SK_FILL( max( inner, q.x + 0.42 ), ${MK.BLACK} )
      SK_FILL( max( inner, abs( q.x ) - 0.385 ), ${MK.DDR_RED} )
      SK_FILL( max( inner, 0.42 - q.x ), ${MK.DDR_GOLD} )
      // Uzakta (kenar payı çizgisinden kalınken) amblem söner: kırmızı şerit turuncuya dönmesin
      float ek = 1.0 - smoothstep( 0.04, 0.14, aa );
      if ( ek > 0.0 ) {
        vec2 e = q + vec2( 0.0, 0.01 );
        float yay = abs( atan( e.x, e.y ) );
        // Çelenk (başakların dişleri, tepesi açık), altında kurdele, içinde pergelin iki bacağı ve çekiç
        float em = max( abs( length( e ) - 0.272 ) - 0.052 - 0.014 * cos( yay * 22.0 ), ( 0.42 - yay ) * length( e ) );
        em = min( em, max( abs( e.y + 0.315 ) - 0.035, abs( e.x ) - 0.15 ) );
        em = min( em, skSeg( vec2( abs( e.x ), e.y ), vec2( 0.012, 0.15 ), vec2( 0.115, -0.15 ) ) - 0.02 );
        em = min( em, max( abs( e.x ) - 0.017, abs( e.y + 0.02 ) - 0.16 ) );
        em = min( em, max( abs( e.x ) - 0.085, abs( e.y - 0.045 ) - 0.03 ) );
        c.rgb = mix( c.rgb, ${MK.DDR_GOLD}, ( 1.0 - smoothstep( -aa, aa, em ) ) * ek );
      }
    } else if ( nat == 14 && kind < 1.5 ) {
      // Batı Almanya (1956'dan): kolları uca doğru içe kavisle genişleyen siyah haç; beyaz yalnız kolların yanlarında, uçlar açık
      vec2 a = abs( q );
      vec2 w = 0.2 + 0.23 * a * a;
      SK_FILL( min( max( a.x - 1.0, a.y - w.x - 0.095 ), max( a.y - 1.0, a.x - w.y - 0.095 ) ), ${MK.WHITE} )
      SK_FILL( min( max( a.x - 1.0, a.y - w.x ), max( a.y - 1.0, a.x - w.y ) ), ${MK.BLACK} )
    } else if ( ( nat == 15 || nat == 16 ) && kind < 1.5 ) {
      // Batı Almanya, Sabre'larda (brd2): kolları daha dar, beyazı kolun ucundaki siyahın yarısından kalın (kullanıcının görsellerinden ölçüldü);
      // F-104G'de (brd3) kollar uca doğru biraz daha açılır
      vec2 a = abs( q );
      vec2 w = nat == 16 ? 0.175 + 0.2 * a * a : 0.16 + 0.145 * a * a;
      SK_FILL( min( max( a.x - 1.0, a.y - w.x - 0.18 ), max( a.y - 1.0, a.x - w.y - 0.18 ) ), ${MK.WHITE} )
      SK_FILL( min( max( a.x - 1.0, a.y - w.x ), max( a.y - 1.0, a.x - w.y ) ), ${MK.BLACK} )
    } else if ( nat == 17 && kind < 1.5 ) {
      // Batı Almanya, G.91'de (brd4): kollar geniş, beyaz kalın ve uca doğru hafif incelir; siyahı solmuş (görsellerden ölçüldü)
      vec2 a = abs( q );
      vec2 w = 0.2 + 0.26 * a * a;
      vec2 e = 0.17 - 0.035 * a;
      SK_FILL( min( max( a.x - 1.0, a.y - w.x - e.x ), max( a.y - 1.0, a.x - w.y - e.y ) ), ${MK.WHITE} )
      SK_FILL( min( max( a.x - 1.0, a.y - w.x ), max( a.y - 1.0, a.x - w.y ) ), ${MK.WORN_BLACK} )
    } else if ( nat == 8 || ( ( nat == 9 || nat == 19 ) && kind < 1.5 ) ) {
      // Savaş sonrası RAF (1947'den): D tipi rozet gövdede ve kanatta aynı (mavi, beyaz, kırmızı; çaplar 3 : 2 : 1, sarı halka
      // yok); kuyruk bayrağı eşit şeritli. Donanma (9): kuyruk bayrağı yok. Siyah gösteri boyasında (19) dışında ince beyaz halka
      if ( kind > 1.5 ) {
        float box = max( abs( q.x ) - 0.75, abs( q.y ) - 1.0 );
        SK_FILL( box, ${MK.RAF_BLUE_D} )
        SK_FILL( max( box, -q.x - 0.25 ), ${MK.WHITE} )
        SK_FILL( max( box, -q.x + 0.25 ), ${MK.RAF_RED_D} )
      } else {
        if ( nat == 19 ) { SK_FILL( d - 1.07, ${MK.WHITE} ) }
        SK_FILL( d - 1.0, ${MK.RAF_BLUE_D} ) SK_FILL( d - 0.667, ${MK.WHITE} ) SK_FILL( d - 0.333, ${MK.RAF_RED_D} )
      }
    }
    return c;
  }
`;

/**
 * Renk ve doku: diffuseColor yerine geçer (color_fragment'tan sonra). skPanel: panel başına 0..1. Işık hesabına (LIGHT, REFL)
 * metal oranı (skMetal) ve pürüzlülük (skRough: 0 ayna, 1 tam mat) çıkar. Sonundaki işaretten sonra kar örtüsü eklenir (festive.ts).
 */
const COLOR = /* glsl */ `
  // Blender'da pişirilmiş boya (SKIN_BAKED_COLOR): doku rengi (map_fragment) burada saklanır, desen hesabının yerine geçer
  vec3 skBase = diffuseColor.rgb;
  float skAoK = 0.65;
  #if defined( SKIN_FINE ) && defined( SKIN_BAKED_COLOR )
    // Oyunun olağan uzaklığında (30 m ve ötesi: piksel başına 1–12 cm) dikiş ve perçin küçültmede eriyordu, yeni boya eskisinden ayırt
    // edilmiyordu. Boya bir kat keskin okunur, çizgilerin zeminden farkı artar. Ölçüldü (kamera sabit, uçak dönerken): kenar gücü +%25,
    // titreşim aynı; daha fazlası titretiyor
    vec3 skSoft = texture2D( map, vMapUv, 3.0 ).rgb;
    {
      float fp = length( fwidth( vSkP ) );
      float uz = smoothstep( 0.008, 0.02, fp );
      vec3 shp = texture2D( map, vMapUv, - 0.8 ).rgb;
      #ifdef SKIN_GLOSS
        // Açık boyada çizgiler zaten koyu okunur: metaldeki güçte uçak uzaktan kalemle çizilmiş gibi duruyordu
        const float kes = 0.25;
      #else
        // (0,8'di: yansıma kısılınca çizgiler öne çıkmasın diye onlar da kısıldı; ölçüldü, çizgi gücü eskisinin biraz altında)
        const float kes = 0.58;
      #endif
      // skFr (isteğe bağlı, models.ts TRIM_SKIN): doygun bezemenin kıyısında keskinleştirme söner; kanal kanal çıkarma kırmızının
      // çevresindeki metalde camgöbeği hale bırakıyordu. 0 iken sonuç eskisiyle aynı
      vec3 dk = shp - skSoft;
      float renk = ( max( max( dk.r, dk.g ), dk.b ) - min( min( dk.r, dk.g ), dk.b ) ) / ( abs( dk.r + dk.g + dk.b ) / 3.0 + 0.02 );
      skBase = max( shp + dk * ( kes * uz * ( 1.0 - skFr * smoothstep( 0.25, 0.7, renk ) ) ), 0.3 * shp );
      skAoK = mix( 0.65, 0.9, uz );
    }
  #endif
  vec3 skP = vSkP;
  // Dönel gövdelerde köşe sarımı ve normali içe dönük (çift yüzlü çizimde ışık yine doğru): görünen yüze göre düzelt
  vec3 skN = normalize( vSkN ) * ( gl_FrontFacing ? 1.0 : -1.0 );
  float skPanel = 0.5;
  // Parlama çarpanı (yıpranmış boyada yüzeyden yüzeye değişir; pürüzlülüğe çevrilir)
  float skSpec = 1.0;
  // Çıplak alüminyum metaldir (rengi yansımadan gelir); boya, arma, is ve kumaş değil. Boyada dökük yerin altı metal
  float skMetal = 0.0;
  float skNoseHit = 0.0;
  #if defined( SKIN_METAL )
    float skRough = 0.4;
  #elif defined( SKIN_GLOSS )
    float skRough = 0.3;
  #else
    float skRough = 0.66;
  #endif
  {
    // Kamuflaj: üstten yanlara sarılan desen (gövde yanında y de katılır), ölçek açıklığa göre
    vec2 q = vec2( skP.x + skP.y * 0.9, skP.z ) * 1.45 / skB.w;
    float v = 0.0;
    float camo = 0.0;
    float camo2 = 0.0;
    if ( skA.x > 0.5 && skA.x < 1.5 ) {
      v = sin( q.x * 0.85 + q.y * 0.45 + 0.7 ) + 0.8 * sin( q.y * 0.6 - q.x * 0.5 + 2.1 ) + 0.5 * sin( ( q.x + q.y ) * 1.3 );
      float w = fwidth( v ) * 0.8;
      camo = smoothstep( -w, w, v );
      camo2 = smoothstep( 0.9 - w, 0.9 + w, v );
    } else if ( skA.x > 1.5 && skA.x < 2.5 ) {
      // Kıymık: iki eğik ızgaranın hücreleri, keskin düz kenarlar
      vec2 a = vec2( dot( q, vec2( 0.83, 0.55 ) ), dot( q, vec2( -0.42, 0.91 ) ) );
      vec2 cell = floor( a / vec2( 1.7, 1.3 ) );
      camo = step( 0.5, skHash3( vec3( cell, 3.0 ) ) );
    } else if ( skA.x > 2.5 ) {
      v = skNoise( vec3( q * 0.85, 1.7 ) ) + 0.5 * skNoise( vec3( q * 2.2, 5.3 ) );
      camo = smoothstep( 0.66, 0.84, v );
    }
    vec3 c = mix( skTop0, skTop1, camo );
    if ( skA.y > 2.5 ) c = mix( c, skTop2, camo2 );
    if ( skA.w > 0.5 ) c = mix( skSides, skTop0, smoothstep( 0.35, 0.55, skN.y ) );
    if ( skD.z > 0.0 ) {
      // Sık yan benekleri: alt renk üstünde iki üst rengin 20–40 cm'lik püskürtme lekeleri; üst yüzden yanlara yumuşak geçiş.
      // Uzakta (leke pikselden küçülünce) ortalama renge söner
      float side = 1.0 - smoothstep( 0.3, 0.68, skN.y );
      float far = smoothstep( 0.15, 0.45, length( fwidth( skP ) ) * 6.0 );
      float th = 0.6 - 0.1 * skD.z;
      // Benek: küçük ve yumuşak kenarlı, kenarında ikinci bir ince gürültü (elle püskürtme düzensizliği)
      float n1 = skNoise( skP * 6.0 + 3.1 ) * 0.8 + skNoise( skP * 15.0 + 1.3 ) * 0.2;
      float n2 = skNoise( skP * 6.0 + 17.3 ) * 0.8 + skNoise( skP * 15.0 + 8.9 ) * 0.2;
      float m1 = mix( smoothstep( th - 0.06, th + 0.08, n1 ), 0.42, far );
      float m2 = mix( smoothstep( th - 0.04, th + 0.1, n2 ), 0.3, far );
      vec3 sc = mix( mix( skUnder, skTop1, m1 ), skTop0, m2 * ( 1.0 - 0.5 * m1 ) );
      c = mix( c, sc, side );
    }
    if ( skA.z > 0.5 ) {
      // Yüksek yanlar: alt renk üstünde seyrek püskürtme benekler
      float side = 1.0 - smoothstep( 0.2, 0.42, skN.y );
      float mot = smoothstep( 0.58, 0.78, skNoise( skP * 1.7 ) ) * 0.85;
      c = mix( c, mix( skUnder, skTop1, mot ), side );
    }
    c = mix( c, skUnder, smoothstep( -0.16, -0.36, skN.y ) );
    if ( skB.y > 0.0 && skP.z > skB.x - skB.y && ( skB.z < 0.5 || ( skN.y > 0.35 && abs( skP.x ) < 0.5 ) ) ) {
      c = skNose;
      skNoseHit = 1.0;
    }
    #ifndef SKIN_DETAIL
    if ( skPaint > 0.5 ) c = skPainted( c, skN, skP );
    #endif

    // Malzeme: arka gövde ayrı kaplama olabilir (Hurricane kumaş, Il-2 ahşap)
    float mat = skC.x;
    if ( skC.z > 0.5 && skP.z < skC.y && ( abs( skP.x ) < 1.0 || skP.z < skC.y - 1.8 ) ) mat = skC.z > 1.5 ? 1.0 : 2.0;
    #ifdef SKIN_DETAIL
      if ( mat < 0.5 ) {
        // Metal: panel çizgileri ve perçin sıraları; çizgi yüzeyin içinde kalan eksenlerde görünür
        float lz = skLine( skP.z, 0.74, 0.006 ) * ( 1.0 - abs( skN.z ) );
        float lx = skLine( skP.x, 0.58, 0.006 ) * ( 1.0 - abs( skN.x ) ) * step( 0.95, abs( skP.x ) );
        float ly = skLine( skP.y + 0.27 * floor( skP.z / 0.74 ), 0.52, 0.005 ) * abs( skN.x ) * ( 1.0 - abs( skN.z ) );
        float rv = ( skLine( skP.z - 0.05, 0.74, 0.0025 ) + skLine( skP.z + 0.05, 0.74, 0.0025 ) ) * ( 1.0 - abs( skN.z ) ) * 0.25;
        float line = clamp( max( max( lz, lx ), ly ) + rv, 0.0, 1.0 );
        vec3 cell = floor( vec3( skP.x / 0.58, ( skP.y + 0.27 * floor( skP.z / 0.74 ) ) / 0.52, skP.z / 0.74 ) );
        skPanel = skHash3( cell );
        #ifdef SKIN_BAKED
          // Blender'da pişirilmiş model (deneme): panel çizgileri ve perçinler normal haritasında, dikiş kiri ve ortam gölgesi
          // AO haritasında; genel ızgara ve ızgaraya bağlı levha tonu kapalı
          line = 0.0;
          skPanel = 0.5;
          cell = vec3( 0.0 );
        #endif
        #ifdef SKIN_METAL
          // Çıplak alüminyum: levhalar farklı ton ve hafif renk sapmasında, parlaklıkları da farklı (cilalı, donuk); metre
          // ölçeğinde donuk lekeler (Blender dokusu olmayan MiG-15'te tek ayrım bu)
          c *= ( 1.0 + ( skPanel - 0.5 ) * 0.12 ) * vec3( 1.0 + ( skHash3( cell + 9.1 ) - 0.5 ) * 0.02, 1.0, 1.0 - ( skHash3( cell + 9.1 ) - 0.5 ) * 0.02 );
          skRough = 0.4 + ( skHash3( cell + 4.7 ) - 0.5 ) * 0.22 + ( skNoise( skP * 0.55 + 4.0 ) - 0.5 ) * 0.16;
        #else
          // Boya: levhalar farklı solmuş ve rötuşlanmış; tek tonlu yüzey plastik gibi duruyordu
          // (Yıpranmış boyada levha farkı az: kare kare ton farkı fayans gibi duruyordu; yerine sürekli lekeler ve izler)
          c *= 1.0 + ( skPanel - 0.5 ) * 0.1 * ( 1.0 - 0.6 * skD.x );
          // Kir ve yağ izi: hava akışı yönünde (z) uzayan silik koyu çizgiler; alt yüzde ve arka gövdede daha çok
          // Uzakta (desen pikselden küçülünce) söner: kıpırdamasın
          float grime = smoothstep( 0.45, 0.85, skNoise( vec3( skP.x * 3.4, skP.y * 3.4, skP.z * 0.32 ) ) )
            * ( 1.0 - smoothstep( 0.3, 0.8, length( fwidth( skP ) ) * 3.4 ) );
          c *= 1.0 - grime * ( 0.08 + 0.08 * smoothstep( 0.2, -0.5, skN.y ) + 0.04 * smoothstep( 0.0, -4.0, skP.z ) ) * ( 1.0 + 0.8 * skD.x );
          if ( skD.x > 0.0 ) {
            float near = 1.0 - smoothstep( 0.004, 0.02, length( fwidth( skP ) ) );
            // Solmuş ve rötuşlanmış lekeler: püskürtmenin üstünde metre ölçeğinde açık-koyu bölgeler
            c *= 1.0 + ( skNoise( skP * 0.9 + 31.0 ) - 0.5 ) * 0.14 * skD.x;
            // Boya dökülmesi: panel dikişlerinin ve hücum kenarlarının yanında küçük aşınmalar, altından alüminyum
            float seam = max( skLine( skP.z, 0.74, 0.03 ), skLine( skP.x, 0.58, 0.03 ) * step( 0.95, abs( skP.x ) ) );
            #ifdef SKIN_BAKED
              seam = 0.0;
            #endif
            float lead = smoothstep( 0.78, 0.95, skN.z );
            float chip = smoothstep( 0.76, 0.8, skNoise( skP * 16.0 ) ) * max( seam, lead ) * near * skD.x;
            c = mix( c, vec3( 0.34, 0.35, 0.36 ), chip );
            skMetal = chip;
            // Taneli püskürtme yüzeyi ve değişen parlama: kirli yer mat, dökük yer parlak
            float grain = skNoise( skP * 45.0 );
            c *= 1.0 - 0.06 * skD.x * grain * near;
            skSpec = ( 0.55 + 0.9 * grain ) * ( 1.0 - 0.6 * grime ) + chip * 4.0;
          }
        #endif
        // Panel çizgisi gerçekte ince bir gölge: birkaç metreden belli belirsiz (boyada biraz daha koyu: dolgu ve kir)
        #ifdef SKIN_METAL
          c *= 1.0 - line * 0.16;
        #else
          c *= 1.0 - line * 0.22;
        #endif
      } else if ( mat < 1.5 ) {
        // Ahşap: pürüzsüz, yalnız büyük birleşim çizgileri ve dolgu dalgası
        c *= 0.985 + 0.03 * skNoise( skP * 0.7 );
        c *= 1.0 - skLine( skP.z, 2.3, 0.006 ) * ( 1.0 - abs( skN.z ) ) * 0.25;
      } else {
        // Kumaş: nervür bantları, aralarında sarkma gölgesi, kiriş çizgileri
        float rib = skLine( skP.z, 0.32, 0.012 ) * ( 1.0 - abs( skN.z ) );
        float sag = 0.5 + 0.5 * cos( 6.2832 * skP.z / 0.32 );
        c *= ( 0.955 + 0.045 * sag ) * ( 1.0 + 0.05 * rib );
        c *= 1.0 - skLine( skP.y, 0.16, 0.005 ) * abs( skN.x ) * 0.15;
      }
      // Boyada püskürtme dalgası (boyada daha belirgin: el ile püskürtülmüş, yer yer kalın yer yer ince)
      #ifdef SKIN_METAL
        c *= 0.975 + 0.05 * skNoise( skP * 1.3 + 7.0 );
      #else
        c *= 0.95 + 0.1 * skNoise( skP * 1.3 + 7.0 );
      #endif
    #endif
    #ifndef SKIN_METAL
      // Servis boyası: güneşte solmuş, tozlu (fabrika rengi kadar doygun değil); üst yüzler biraz daha soluk
      float skL = dot( c, vec3( 0.299, 0.587, 0.114 ) );
      float fade = 0.2 + 0.08 * smoothstep( 0.2, 0.8, skN.y );
      c = mix( c, vec3( skL ) * vec3( 1.0, 1.0, 0.98 ) + 0.012, fade );
    #endif
    // Boyanın pürüzlülüğü parlama çarpanından: kirli yer mat, dökük yer parlak; kumaş kaplama mat
    #if defined( SKIN_GLOSS )
      skRough = clamp( 0.3 - 0.1 * ( skSpec - 1.0 ), 0.15, 0.6 );
    #elif !defined( SKIN_METAL )
      skRough = clamp( 0.66 - 0.16 * ( skSpec - 1.0 ), 0.28, 0.9 );
    #endif
    if ( mat > 1.5 ) skRough = max( skRough, 0.78 );
    #ifdef SKIN_BAKED_COLOR
      // Kamuflaj, solma, kir, dökülme ve levha tonu dokuda; parlaklık AO dokusunun yeşilinde (0,5 = olağan; kumaş 0,12,
      // dökük boya ve yağ izi 0,7'ye dek)
      c = skBase;
      float skG = texture2D( aoMap, vAoMapUv ).g;
      #if defined( SKIN_METAL )
        skRough = clamp( 0.78 - 0.7 * skG, 0.18, 0.75 );
        #ifdef SKIN_FINE
          // Servisteki alüminyum ayna değildir (2026-12-27, kullanıcı: "çok iyiler ama biraz ayna gibiler"): en cilalı levha matlaşır,
          // mat yer aynı kalır, levhalar arası fark korunur
          skRough = mix( skRough, 0.54, 0.42 );
        #endif
      #elif defined( SKIN_GLOSS )
        skRough = clamp( 0.55 - 0.5 * skG, 0.12, 0.6 );
        // Cilalı boyalı uçakta çıplak metal (F9F-2'nin hücum kenarları, dökülmüş boya): AO dokusunun mavisinde (öbür uçaklarda 0)
        skMetal = smoothstep( 0.45, 0.75, texture2D( aoMap, vAoMapUv ).b );
      #else
        skRough = clamp( 0.9 - 0.85 * skG, 0.25, 0.92 );
      #endif
    #endif
    c *= skD.y;
    #if defined( SKIN_BAKED ) && defined( USE_AOMAP )
      // Dikiş kiri ve oyuklardaki gölge doğrudan renge de (AO yalnız dolaylı ışığı karartır)
      c *= mix( 1.0, texture2D( aoMap, vAoMapUv ).r, skAoK );
    #endif
    #ifdef SKIN_METAL
      // Metal yalnız boyasız yerde: renkli burun ve parlama önleyici (dokuda koyu boya) boyadır; gümüş vernikli kumaş yarı metal
      skMetal = 1.0 - skNoseHit;
      #ifdef SKIN_BAKED_COLOR
        skMetal *= smoothstep( 0.06, 0.13, dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ) );
        // Açık renkli boya (F-100'ün kırmızı-beyaz kuşakları) koyuluğundan anlaşılmaz: AO dokusunun mavisi onu işaretler (öbür uçaklarda 0)
        skMetal *= 1.0 - smoothstep( 0.45, 0.75, texture2D( aoMap, vAoMapUv ).b );
      #endif
      if ( mat > 1.5 ) skMetal *= 0.7;
      skRough = mix( 0.7, skRough, skMetal );
    #endif

    // Egzoz isi: çıkışın gerisinde, gövde ya da nasel yanında koyulaşan iz
    float soot = 0.0;
    vec3 ap = vec3( abs( skP.x ), skP.yz );
    for ( int i = 0; i < ${MAX_SOOT}; i++ ) {
      if ( float( i ) >= skC.w ) break;
      vec4 s = skSoot[ i ];
      vec3 dd = ap - s.xyz;
      float along = -dd.z;
      float perp = length( dd.xy );
      soot = max( soot, smoothstep( -0.05, 0.3, along ) * ( 1.0 - smoothstep( 0.3, s.w, along ) ) * ( 1.0 - smoothstep( 0.06, 0.28 + along * 0.06, perp ) ) );
    }
    c = mix( c, vec3( 0.035, 0.032, 0.03 ), soot * 0.6 );
    skMetal *= 1.0 - soot;
    skRough = mix( skRough, 0.9, soot );

    // Arma da levhanın üstündedir: dikişler, perçinler ve kir üzerinden okunur (eskiden dümdüz çıkartma gibi duruyordu)
    float skWear = 1.0;
    float skWorn = 0.0;
    #if defined( SKIN_FINE ) && defined( SKIN_BAKED_COLOR )
      const vec3 LW = vec3( 0.2126, 0.7152, 0.0722 );
      float rt = ( dot( skBase, LW ) + 0.03 ) / ( dot( skSoft, LW ) + 0.03 );
      skWear = clamp( rt, 0.4, 1.12 ) * mix( 1.0, texture2D( aoMap, vAoMapUv ).r, 0.65 );
      // Perçin başlarında armanın boyası aşınmıştır, metal görünür
      skWorn = 0.85 * smoothstep( 1.12, 1.4, rt );
      // Uzakta perçin zaten seçilmez; bulanık okuma dokuda yandaki kara dişleri de katıp haçın kolunu aşınmış gösteriyordu (skFr 0 iken aynı)
      skWorn *= 1.0 - skFr * smoothstep( 0.008, 0.02, length( fwidth( vSkP ) ) );
    #endif
    // Ulusal armalar: arma düzlemine izdüşüm; kanat armaları alt yüzde de
    for ( int i = 0; i < ${MAX_MARKS}; i++ ) {
      if ( float( i ) >= skNat.y ) break;
      vec4 mp = skMarkP[ i ];
      vec4 mn = skMarkN[ i ];
      vec3 dd = skP - mp.xyz;
      float h = dot( dd, mn.xyz );
      float facing = dot( skN, mn.xyz );
      bool wingMark = mn.w < 0.5;
      // Yalnız kanat altında (savaş sonrasının ilk Sovyet jetleri: gövde, kuyruk ve kanat altı)
      if ( mn.w < -0.5 && facing > 0.0 ) continue;
      if ( abs( h ) > mp.w * ( wingMark ? 0.9 : 0.5 ) || ( wingMark ? abs( facing ) : facing ) < 0.35 ) continue;
      // ABD (us, us42): kanatta yıldız üstte yalnız sol (+x), altta yalnız sağ kanatta. Ordu Hava Kuvvetleri savaş boyunca böyle;
      // donanma 1942'de dört yüze koydu, 1 Şubat 1943'te tek kanada döndü (oyunun yıldız-çubuk arması 1943 ortasından sonra)
      int skNk = int( skNat.x + 0.5 );
      if ( wingMark && ( skNk == 10 || skNk == 3 || skNk == 11 || skNk == 12 || skNk == 17 ) && ( mp.x > 0.0 ) != ( facing > 0.0 ) ) continue;
      // Bombardıman Komutanlığının gece düzeni (skD.w): siyah alt kanatta rozet yok
      if ( wingMark && skD.w > 0.5 && facing < 0.0 ) continue;
      vec3 t = skMarkT[ i ].xyz;
      vec3 b = cross( mn.xyz, t );
      // Armanın "yukarısı" hep yukarı baksın (kuyruğun iki yüzünde de yıldız dik)
      if ( b.y < -0.3 ) b = -b;
      vec2 mq = vec2( dot( dd, t ), dot( dd, b ) ) / mp.w;
      // Doğu Alman baklavası yönlü (siyah bakanın solunda): kanatta burun yukarıda üstten, kuyrukta yandan bakış
      if ( skNk == 7 || skNk == 13 ) {
        vec3 up = wingMark ? vec3( 0.0, 0.0, 1.0 ) : vec3( 0.0, 1.0, 0.0 );
        vec3 rt = normalize( cross( up, mn.xyz ) );
        mq = vec2( dot( dd, rt ), dot( dd, normalize( cross( mn.xyz, rt ) ) ) ) / mp.w;
      }
      float aa = max( fwidth( mq.x ), 0.002 ) * 1.2;
      vec4 ins = skInsignia( mq, mn.w, aa );
      #if defined( SKIN_FINE ) && defined( SKIN_GLOSS )
        // Donanmanın eskimiş parlak boyasında mavi neredeyse lacivert, beyaz hafif krem (kullanıcının görsellerinden)
        float mavi = smoothstep( 1.5, 3.0, ins.b / ( ins.r + 0.002 ) );
        ins.rgb *= mix( vec3( 0.93, 0.92, 0.87 ), vec3( 1.05, 0.66, 0.6 ), mavi );
      #endif
      ins.rgb *= skWear;
      ins.a *= 1.0 - skWorn;
      c = mix( c, ins.rgb, ins.a );
      // Arma boyadır (metal uçakta da)
      skMetal *= 1.0 - ins.a;
      #if defined( SKIN_FINE ) && defined( SKIN_GLOSS )
        // Beyazı ve kırmızısı çevredeki boya kadar parlak; mavisi donuk: koyu boya akşam göğünün turuncusunu yansıtıp kahverengi duruyordu
        skRough = mix( skRough, min( skRough + 0.05 + 0.25 * mavi, 0.62 ), ins.a );
      #else
        skRough = mix( skRough, 0.6, ins.a );
      #endif
    }
    diffuseColor.rgb = c;
  }
  /* sk:renk */
`;

/**
 * Işık (2026-12-14): boya ve metal fiziksel tabanlı. Boya (yalıtkan) dik bakınca ışığın %4'ünü aynasal yansıtır, sıyırarak
 * bakınca çok daha fazlasını; metalin rengi tümüyle yansımadan gelir, yayılan ışığı yoktur. Güneşin parlaması pürüzlülükle
 * genişler ve söner (Blinn-Phong, GGX'e denk üs). Eskiden her yüzeye aynı beyaz parlama ve gök rengine karışım vardı: gümüş
 * uçak gri boya, boyalı uçak plastik gibi duruyordu.
 */
const LIGHT = /* glsl */ `
  {
    float skA = skRough * skRough;
    // Uçak alüminyumu ayna değil: oksit ve ince çizikler ışığın bir kısmını yayar (donuk gümüş)
    #if defined( SKIN_FINE ) && !defined( SKIN_METAL )
      material.diffuseColor = diffuseColor.rgb * ( 1.0 - 0.9 * skMetal );
    #else
      material.diffuseColor = diffuseColor.rgb * ( 1.0 - 0.8 * skMetal );
    #endif
    // Alüminyum dokudaki gümüş griden parlak yansıtır (renk yayılan ışıklı eski görünüşe göre seçilmişti)
    material.specularColor = mix( vec3( 0.04 ), min( diffuseColor.rgb * 1.45, vec3( 0.95 ) ), skMetal );
    material.specularShininess = clamp( 2.0 / ( skA * skA ) - 2.0, 1.0, 4096.0 );
    material.specularStrength = 1.0;
  }
`;

/**
 * Mat boya pürüzlüdür: ışığı geldiği yöne de saçar (Oren-Nayar, Fujii'nin biçimi; güneşin doğrudan ışığına). Güneş
 * arkadayken yan yüzler sönmez, karşı ışıkta gölgeye dönen yüz biraz koyulaşır: plastiğin yuvarlak, yumuşak ışığı yerine
 * boyanın düz, tozlu görünüşü. Dik bakışta değişmez (renkler aynı kalır); metal ve parlak boyada etkisi küçük.
 */
const DIFFUSE = /* glsl */ `
  #if NUM_DIR_LIGHTS > 0
  {
    vec3 skL = directionalLights[ 0 ].direction;
    float nl = max( dot( geometryNormal, skL ), 0.0 );
    float nv = max( dot( geometryNormal, geometryViewDir ), 1e-3 );
    float s = dot( skL, geometryViewDir ) - nl * nv;
    float t = s > 0.0 ? max( nl, nv ) : 1.0;
    float sig = 0.5 * skRough * ( 1.0 - skMetal );
    reflectedLight.directDiffuse *= clamp( 1.0 + sig * s / t, 0.0, 2.0 );
    #ifdef SKIN_FINE
      // Fırçalanmış sacın geniş parıltısı: keskin güneş yansımasının çevresinde yumuşak, açık bir kuşak
      float nh = max( dot( geometryNormal, normalize( skL + geometryViewDir ) ), 0.0 );
      reflectedLight.directSpecular += directionalLights[ 0 ].color * nl * skMetal * material.specularColor * ( 0.19 * pow( nh, 14.0 ) );
      // Yakında parlamanın üst sınırı var: bembeyaz patlayan yerde dikiş, perçin ve yazı kayboluyordu. Sınır yüzeyin kendi renginden önce
      // uygulanır, koyu çizgi parlamanın içinde de koyu kalır. Uzakta sınır kalkar: uçak güneşte çakıp söner
      vec3 sf = max( material.specularColor, vec3( 0.04 ) );
      vec3 sq = reflectedLight.directSpecular / sf;
      #ifdef SKIN_GLOSS
        // Boya ışığın yalnız %4'ünü yansıtır: aynı sınır parlak boyanın güneş çakmasını bütünüyle siliyordu. Eskimiş cilanın çevresinde
        // geniş, yumuşak bir ağarma da vardır
        reflectedLight.directSpecular += directionalLights[ 0 ].color * nl * ( 1.0 - skMetal ) * ( 1.0 - skRough ) * ( 0.045 * pow( nh, 10.0 ) );
        float sl = mix( mix( 12.0, 0.95, skMetal ), 30.0, smoothstep( 0.03, 0.14, length( fwidth( skP ) ) ) );
      #else
        float sl = mix( 0.95, 30.0, smoothstep( 0.03, 0.14, length( fwidth( skP ) ) ) );
      #endif
      reflectedLight.directSpecular /= 1.0 + max( sq.r, max( sq.g, sq.b ) ) / sl;
    #endif
    // Kanadın, kuyruğun ve askıların gölgesi (selfShadow.ts)
    float sun = skSunLit( nonPerturbedNormal ) * cloudLit;
    reflectedLight.directDiffuse *= sun;
    reflectedLight.directSpecular *= sun;
    #ifdef SKIN_FINE
      if ( skFl.w > 0.0 ) {
        vec3 fd = skFl.xyz - cameraPosition + ( vec4( vViewPosition, 0.0 ) * viewMatrix ).xyz;
        float f2 = dot( fd, fd );
        fd /= sqrt( f2 );
        vec3 fn = inverseTransformDirection( geometryNormal, viewMatrix );
        float fk = max( dot( fn, fd ) * 0.85 + 0.15, 0.0 );
        float fh = max( dot( fn, normalize( fd + inverseTransformDirection( geometryViewDir, viewMatrix ) ) ), 0.0 );
        vec3 fl = skFc * ( skFl.w * fk / ( 0.7 + f2 ) );
        reflectedLight.directDiffuse += fl * diffuseColor.rgb * ( 1.0 - 0.5 * skMetal );
        reflectedLight.directSpecular += fl * material.specularColor * ( 0.25 + 2.2 * pow( fh, 22.0 ) );
      }
      // Plazma alevinin (MiG-19) dümene ve kuyruğa vuran gül rengi ışığı
      for ( int i = 0; i < 2; i ++ ) {
        if ( skAb[ i ].w <= 0.0 ) continue;
        vec3 fd = skAb[ i ].xyz - cameraPosition + ( vec4( vViewPosition, 0.0 ) * viewMatrix ).xyz;
        float f2 = dot( fd, fd );
        float fk = max( dot( inverseTransformDirection( geometryNormal, viewMatrix ), fd / sqrt( f2 ) ) * 0.88 + 0.12, 0.0 );
        // Yalnız kuyruk: gövdenin önüne ve kanatlara varmadan söner
        reflectedLight.directDiffuse += vec3( 1.0, 0.52, 0.51 ) * ( skAb[ i ].w * fk * exp( - skAbFade * f2 ) / ( 0.35 + f2 ) ) * diffuseColor.rgb;
      }
    #endif
  }
  #endif
`;

/**
 * Metalin yansıttığı arazi (SKIN_FINE; 2026-12-26): yansıyan ışın yere iner, orada oyunun boyanmış zemini okunur (groundBake.ts). Tarla,
 * orman, nehir ve kar uçağın altında akar; pürüzlü yüzey daha geniş bir alanın ortalamasını görür. Ek çizim yok, piksel başına birkaç
 * doku okuması. Yalnız oyun sahnesi çizilirken açık (setSkinGround): hangarda, küçük resimlerde ve Kanyonlar'da ortalama yer rengi.
 * skGr: x açık, y kar, zw yükseklik ızgarasının köşe sayısı ve boyu (m).
 */
const skinGround = { skGr: { value: new THREE.Vector4() }, skHt: { value: null as THREE.Texture | null } };

/** Oyun sahnesinden önce arazinin yükseklik dokusuyla, sonra null ile çağrılır. */
export function setSkinGround(height: THREE.Texture | null, corners = 0, size = 1, snow = false): void {
  skinGround.skHt.value = height;
  skinGround.skGr.value.set(height ? 1 : 0, snow ? 1 : 0, corners, size);
}

/** Raydan çıkan füzenin alevi ya da atılan flare (dünya konumu, güç; renk): yanındaki sacı bir an aydınlatır (missiles.ts, decoys.ts doldurur). */
export const skinFlash = { skFl: { value: new THREE.Vector4() }, skFc: { value: new THREE.Color(1, 0.5, 0.18) } };

/** Gece art yakıcısı açık, ekrandaki en büyük plazma alevli uçağın iki lülesi (dünya konumu, güç): kuyruğunu aydınlatır (NozzleRig.lightTail). */
export const skinBurn = { skAb: { value: [new THREE.Vector4(), new THREE.Vector4()] }, skAbFade: { value: 0.13 } };

const GROUND_REFL = /* glsl */ `
  #ifdef SKIN_FINE
  ${BAKE_GLSL}
  uniform vec4 skGr;
  uniform highp sampler2D skHt;
  uniform vec3 atmoSunE;
  uniform vec3 atmoSkyE;
  uniform vec3 atmoLightDir;
  float skHat( vec2 wp ) {
    return max( textureLod( skHt, ( ( clamp( wp, - gBakeP.w, gBakeP.w ) / skGr.w + 0.5 ) * ( skGr.z - 1.0 ) + 0.5 ) / skGr.z, 0.0 ).r, 0.0 );
  }
  /** R yönünde (aşağı) görünen arazi: a pürüzlülüğün karesi, dR yansımanın piksel başına değişimi. */
  vec3 skGround( vec3 R, float a, float dR ) {
    vec3 P = cameraPosition - ( vec4( vViewPosition, 0.0 ) * viewMatrix ).xyz;
    float dn = max( - R.y, 0.012 );
    float h0 = max( P.y - skHat( P.xz ), 1.0 );
    // Önce altındaki düzleme, sonra vardığı yerin kendi yüksekliğine
    float t = min( h0 / dn, 60000.0 );
    t = min( max( P.y - skHat( P.xz + R.xz * t ), 1.0 ) / dn, 60000.0 );
    vec2 wp = P.xz + R.xz * t;
    float foot = t * max( 0.015 + 0.75 * a, 0.7 * dR );
    vec4 c;
    vec4 x;
    float f;
    gBakeRead( clamp( wp, - gBakeP.w, gBakeP.w ), vec2( foot, 0.0 ), vec2( 0.0, foot ), c, x, f );
    // Kıyı, yansımanın gördüğü alan kadar geniş bir geçiştir: ince su çizgisi yatan kanadın altında sert kenarlı leke bırakıyordu (2026-12-27)
    float sw = mix( 0.04, 0.5, smoothstep( 40.0, 500.0, foot ) );
    float sea = smoothstep( 0.5 - sw, 0.5 + sw, c.a );
    vec3 n = vec3( x.r * 2.0 - 1.00392, 0.0, x.g * 2.0 - 1.00392 );
    n.y = sqrt( max( 0.04, 1.0 - dot( n.xz, n.xz ) ) );
    // Kış: orman koyu, açık yer karlı (groundMaterial.ts'in sadesi)
    float crown = 1.0 - smoothstep( 0.03, 0.2, x.a );
    vec3 alb = mix( c.rgb, vec3( 0.66, 0.7, 0.76 ), skGr.y * ( 0.8 - 0.5 * crown ) * ( 1.0 - sea ) );
    // Pistte ve apronda altı betondur, uçağın kendi gölgesi de orada
    float low = 1.0 - smoothstep( 5.0, 22.0, h0 );
    alb = mix( alb, vec3( 0.3, 0.295, 0.28 ), low * ( 1.0 - sea ) );
    vec3 g = alb * ( atmoSunE * ( max( dot( n, atmoLightDir ), 0.0 ) * x.b ) + atmoSkyE );
    g *= 1.0 - 0.55 * low * ( 1.0 - smoothstep( 3.0, 12.0, t ) );
    float f1 = 1.0 - dn;
    g = mix( g, atmoSky( vec3( R.x, - R.y, R.z ) ), sea * ( 0.02 + 0.98 * f1 * f1 * f1 * f1 * f1 ) );
    // Pürüzlü sac yerin geniş bir parçasını birden yansıtır: tek ormanın koyu yeşili karnı yeşil boyamasın, rengi ortalamaya ve griye çekilir;
    // uzağı (ufka yakını) yansıtan yüzeyde alan kilometreyi bulur, desen bütünüyle ortalamaya karışır
    g = mix( g, atmoGround, max( 0.2 + 0.45 * smoothstep( 0.02, 0.25, a ), smoothstep( 120.0, 900.0, foot ) ) );
    g = mix( g, vec3( dot( g, vec3( 0.3, 0.59, 0.11 ) ) ), 0.3 );
    return mix( g, atmoFogColor( atmoHorizon, R ), atmoFogAmount( P.y, R, t ) );
  }
  #endif
`;

/** Gök ve yer yansımasının işlevleri (sis parçalarından sonra: atmoSky orada tanımlı). */
const REFL_FN = /* glsl */ `
  ${GROUND_REFL}
  // r pürüzlülükte ortamın R yönündeki rengi: ufuk çizgisi pürüzlülükle yumuşar, pürüzlü yüzey göğün ortalamasını görür;
  // aşağısı havadan görünen yer (ufka doğru pus). Güneş burada yok: onun parlaması doğrudan ışıkta
  vec3 skEnv( vec3 R, float r ) {
    float a = r * r;
    float w = 0.015 + 0.5 * a;
    vec3 sky = atmoSky( normalize( vec3( R.x, max( R.y, 0.0 ) + 0.002, R.z ) ) );
    sky = mix( sky, 0.5 * ( atmoHorizon + atmoZenith ), min( a * 1.4, 0.75 ) );
    // Pus ve bulutlar yansımayı soluklaştırır: tepenin koyu mavisi gümüşü mavi boyaya çeviriyordu
    sky = mix( sky, vec3( dot( sky, vec3( 0.3, 0.59, 0.11 ) ) ), 0.3 );
    vec3 ground = mix( atmoGround, atmoFogColor( atmoHorizon, R ), exp( 7.0 * min( R.y, 0.0 ) ) * 0.8 );
    #ifdef SKIN_FINE
      // Cilalı metalde yansıyan bulut kümeleri ve yerin lekeleri: tek düze geçiş metali boya gibi gösteriyordu
      float ck = 1.0 - smoothstep( 0.06, 0.3, a );
      float cl = skNoise( vec3( R.xz / ( abs( R.y ) + 0.35 ) * 2.3, 4.0 ) );
      float dR = length( fwidth( R ) );
      #ifdef SKIN_METAL
        const float skCl = 0.4;
      #else
        const float skCl = 0.6;
      #endif
      sky = mix( sky, atmoHorizon * 1.3 + 0.05, smoothstep( 0.45, 0.8, cl ) * skCl * ck );
      if ( skGr.x < 0.5 ) ground *= 1.0 + ( cl - 0.5 ) * 0.5 * ck;
      else if ( R.y < w ) ground = skGround( R, a, dR );
    #endif
    vec3 e = mix( ground, sky, smoothstep( -w, w, R.y ) );
    #ifdef SKIN_FINE
      // Metal çevresini kırarak gösterir: göğün o anki parlaklığına göre açık yer daha açık, koyu yer daha koyu (gece ve akşam aynı oran)
      const vec3 EW = vec3( 0.3, 0.59, 0.11 );
      float ep = 0.39 * dot( atmoHorizon + atmoZenith, EW );
      #ifdef SKIN_METAL
        // Kırılma ve payı biraz kısık (2026-12-27): çevre okunur ama ayna gibi durmaz; eksilen ışık yayılan payla döner (LIGHT)
        e *= 1.03 * clamp( pow( dot( e, EW ) / ep + 0.04, 0.36 ), 0.6, 1.45 );
      #else
        e *= clamp( 1.05 * sqrt( dot( e, EW ) / ep + 0.04 ), 0.6, 1.45 );
      #endif
    #endif
    return e;
  }
  // Yansımanın bakış açısına göre payı (Karis'in mobil yaklaşımı: Fresnel ve pürüzlülük)
  vec3 skEnvBRDF( vec3 f0, float r, float nv ) {
    const vec4 c0 = vec4( -1.0, -0.0275, -0.572, 0.022 );
    const vec4 c1 = vec4( 1.0, 0.0425, 1.04, -0.04 );
    vec4 q = r * c0 + c1;
    float a004 = min( q.x * q.x, exp2( -9.28 * nv ) ) * q.x + q.y;
    vec2 ab = vec2( -1.04, 1.04 ) * a004 + q.zw;
    return f0 * ab.x + ab.y;
  }
`;

/**
 * Sac dalgası (SKIN_FINE; 2026-12-26): çerçevelerin arasında sac birkaç milimetre içe ya da dışa çöker, levhalar hiç dümdüz değildir.
 * Metalin yansıması bununla kırılır; dümdüz yüzeyde uçak resim giydirilmiş karton gibi duruyordu. Normal, yükseklik işlevinin ekran
 * türevinden eğilir (doku yok, basamak yok); piksel 7 cm'yi geçince söner. skF: çerçeve aralığı ve ilk çerçevenin yeri (m), güç.
 * Eğim modelin ekseninde işlevin kendisinden hesaplanır: yüksekliğin ekran türevi hücre sınırlarında siyah nokta ve beyaz çizgi bırakıyordu.
 */
const WAVE = /* glsl */ `
  #ifdef SKIN_FINE
  {
    float px = length( fwidth( skP ) );
    float fade = skF.z * ( 1.0 - smoothstep( 0.02, 0.07, px ) );
    // Gövdenin dışındaki dik levha (kanat çiti, askı) küçük ve serttir: dalgalanmaz, perçininin çukuru da silik kalır; yoksa ufuk
    // çizgisi üstünde kıvrım kıvrım, boncuk dizisi gibi yansır
    float cit = smoothstep( 0.75, 0.92, abs( skN.x ) ) * step( 1.2, abs( skP.x ) );
    normal = normalize( mix( normal, nonPerturbedNormal, 0.88 * cit ) );
    fade *= 1.0 - cit;
    if ( fade > 0.0 ) {
      float f = ( skP.z - skF.y ) / skF.x;
      float cell = floor( f );
      float an = atan( skP.y, skP.x ) * 1.27;
      float side = floor( an );
      an -= side;
      // Levhanın içi çöker, kenarları (çerçeve ve boyuna dikiş) yerinde kalır
      float am = 0.0021 * ( skHash3( vec3( cell, side, 2.0 ) ) * 1.3 - 0.35 ) * ( 1.0 - abs( skN.z ) ) * smoothstep( 0.0, 0.25, an ) * smoothstep( 1.0, 0.75, an );
      vec3 gr = vec3( 0.0, 0.0, am * sin( 6.28318 * ( f - cell ) ) * 3.14159 / skF.x );
      gr += 0.0042 * vec3( 4.4, 4.4, 3.2 ) * skNoiseD( skP * vec3( 4.4, 4.4, 3.2 ) + 3.0 ) + 0.011 * 1.25 * skNoiseD( skP * 1.25 + 11.0 );
      vec2 dh = vec2( dot( gr, dFdx( skP ) ), dot( gr, dFdy( skP ) ) ) * fade;
      vec3 sx = -dFdx( vViewPosition );
      vec3 sy = -dFdy( vViewPosition );
      vec3 r1 = cross( sy, normal );
      vec3 r2 = cross( normal, sx );
      float det = dot( sx, r1 ) * faceDirection;
      normal = normalize( abs( det ) * normal - sign( det ) * ( dh.x * r1 + dh.y * r2 ) );
    }
  }
  #endif
`;

/**
 * Açık renkli boyada yerden gelen ışığın rengi (SKIN_FINE, parlak boya; 2026-12-26): beyaz karın toprağın kahverengisini olduğu gibi alıp
 * hardal rengine dönüyordu. Havada aşağıdan gelen ışığın çoğu puslu ufuktan: rengi griye yaklaşır, parlaklığı aynı kalır. Gece kapalı:
 * ortam ışığı baştan sona mavidir, gri uçak yanında kahverengi duruyordu.
 */
const HAZE = /* glsl */ `
  #if defined( SKIN_FINE ) && defined( SKIN_GLOSS )
  {
    vec3 al = max( material.diffuseColor, vec3( 0.004 ) );
    vec3 ir = reflectedLight.indirectDiffuse / al;
    reflectedLight.indirectDiffuse = al * mix( ir, vec3( dot( ir, vec3( 0.2126, 0.7152, 0.0722 ) ) ), 0.85 * smoothstep( 0.04, 0.22, dot( atmoHorizon, vec3( 0.2126, 0.7152, 0.0722 ) ) ) );
  }
  #endif
`;

/** Gök ve yer yansıması (yalıtkanda zayıf, sıyırarak bakınca güçlenir; metalde tek renk kaynağı). */
const REFL = /* glsl */ `
  {
    vec3 wN = normalize( ( vec4( geometryNormal, 0.0 ) * viewMatrix ).xyz );
    vec3 wV = normalize( ( vec4( geometryViewDir, 0.0 ) * viewMatrix ).xyz );
    vec3 wR = reflect( - wV, wN );
    float nv = clamp( dot( wN, wV ), 1e-3, 1.0 );
    vec3 spec = skEnv( wR, skRough ) * skEnvBRDF( material.specularColor, skRough, nv );
    // Normal haritası yansımayı yüzeyin içine çevirmesin (kenarda koyu halka olurdu)
    #ifdef FLAT_SHADED
      vec3 wG = wN;
    #else
      vec3 wG = normalize( ( vec4( normalize( vNormal ) * faceDirection, 0.0 ) * viewMatrix ).xyz );
    #endif
    float ho = clamp( 1.0 + 1.3 * dot( wR, wG ), 0.0, 1.0 );
    spec *= ho * ho;
    #ifdef USE_AOMAP
      spec *= mix( 1.0, ambientOcclusion, 0.85 );
    #endif
    reflectedLight.indirectSpecular += spec;
  }
`;

/**
 * Islak boya (wet.ts; COLOR'ın sonunda): su tabakası yüzeyi parlatır, mat boya koyulaşır; süzülen su ve çarpan damla normali eğer.
 * Yalnız üstü 3 m'den yüksek bir çatıyla örtülüyse kuru (hangardaki uçak; kendi kanadının altı sayılmaz).
 */
const WET_SKIN = /* glsl */ `
  float wtF = 0.0;
  vec3 wtGr = vec3( 0.0 );
  vec3 wtDx = dFdx( vSkP );
  vec3 wtDy = dFdy( vSkP );
  if ( wetK.x > 0.0 ) {
    float open = 1.0;
    #ifdef USE_FOG
      if ( vWtG.w < 1.0 ) open = 1.0 - wtCover( vFogRel, 3.4, 4.2, 5.0 );
    #endif
    // Hızlı uçakta hava su tabakasını inceltir
    wtF = wetK.x * open * mix( 1.0, 0.35, smoothstep( 0.2, 0.9, dot( skN, vWtG.xyz ) ) ) * mix( 1.0, 0.75, smoothstep( 40.0, 200.0, vWtG.w ) );
    vec2 wo = wtBody( skP, skN, vWtG, wtF, length( abs( wtDx ) + abs( wtDy ) ), wtGr );
    wtGr *= mix( 0.9, 0.7, skMetal );
    diffuseColor.rgb *= 1.0 - ( mix( 0.24, 0.1, skMetal ) * smoothstep( 0.2, 0.7, skRough ) + 0.04 ) * wtF - mix( 0.26, 0.2, skMetal ) * wo.x;
    skRough = mix( skRough, mix( 0.22, max( 0.24, skRough * 0.66 ), skMetal ), 0.8 * wtF );
    skRough = mix( skRough, 0.1, wo.x * 0.7 );
    // Çarpan damlanın sıçrattığı ince su: bir an beyazlar
    diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.55 ), wo.y * 0.45 );
    skMetal *= 1.0 - wo.y * 0.4;
  }
`;

const CAMO_ID = { wavy: 1, splinter: 2, soft: 3 } as const;

/** Modelin kaplama malzemesi (model başına bir tane; gölgelendirici programı boya türü ve ayrıntıya göre paylaşılır). */
export function skinMaterial(info: SkinInfo, detail: number): THREE.MeshPhongMaterial {
  const lv = info.livery;
  const f = lv.finish;
  // Parlama ve yansıma boyanın türünden ve pürüzlülüğünden (gölgelendiricide); Phong'un kendi değerleri kullanılmaz
  const m = new THREE.MeshPhongMaterial({ color: 0xffffff, flatShading: !detail, side: THREE.DoubleSide });
  const top = lv.top.map((h) => new THREE.Color(h));
  const camo = lv.top.length > 1 ? CAMO_ID[lv.camo ?? 'wavy'] : 0;
  const vec4s = (list: THREE.Vector4[], n: number) => Array.from({ length: n }, (_, i) => list[i] ?? new THREE.Vector4());
  const marks = info.nation ? info.marks.slice(0, MAX_MARKS) : [];
  const u = {
    skTop0: { value: top[0] },
    skTop1: { value: top[1] ?? top[0] },
    skTop2: { value: top[2] ?? top[1] ?? top[0] },
    skUnder: { value: new THREE.Color(lv.under) },
    skSides: { value: new THREE.Color(lv.sides ?? lv.under) },
    skNose: { value: new THREE.Color(lv.nose?.color ?? 0) },
    skA: { value: new THREE.Vector4(camo, lv.top.length, lv.highSides ? 1 : 0, lv.sides !== undefined ? 1 : 0) },
    skB: { value: new THREE.Vector4(info.noseZ, lv.nose?.len ?? 0, lv.nose?.top ? 1 : 0, Math.min(3, Math.max(1, info.span / 11))) },
    skC: {
      value: new THREE.Vector4(lv.skin === 'wood' ? 1 : 0, lv.aft?.z ?? -1e4, lv.aft ? (lv.aft.skin === 'fabric' ? 1 : 2) : 0, Math.min(MAX_SOOT, info.soot.length)),
    },
    skSoot: { value: vec4s(info.soot, MAX_SOOT) },
    skMarkP: { value: vec4s(marks.map((s) => new THREE.Vector4(s.p.x, s.p.y, s.p.z, s.r)), MAX_MARKS) },
    skMarkN: { value: vec4s(marks.map((s) => new THREE.Vector4(s.n.x, s.n.y, s.n.z, s.fin ? 2 : s.fuselage ? 1 : s.low ? -1 : 0)), MAX_MARKS) },
    skMarkT: { value: vec4s(marks.map((s) => new THREE.Vector4(s.t.x, s.t.y, s.t.z, 0)), MAX_MARKS) },
    skNat: { value: new THREE.Vector2(info.nation ? NATION_ID[info.nation] : 0, marks.length) },
    skD: { value: new THREE.Vector4(lv.worn ?? 0, lv.tone ?? 1, lv.mottle ?? 0, lv.noUnderMarks ? 1 : 0) },
    skPaint: { value: lv.paint ?? 0 },
  };
  const fine = { skF: { value: new THREE.Vector3(0.25, 0, 1) }, skFr: { value: 0 } };
  m.userData.skin = u;
  m.userData.skinFine = fine.skF.value;
  m.userData.skinTrim = fine.skFr;
  if (lv.nose?.low) m.userData.noseLow = true;
  wetMark(m);
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, u, fine, selfShadowUniforms, bakeU, skinGround, skinFlash, skinBurn);
    const wet = wetLevel();
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSkP;\nvarying vec3 vSkN;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvSkP = position;\nvSkN = objectNormal;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n#ifdef SKIN_FINE\nuniform vec3 skF;\nuniform float skFr;\n#endif\n${ATMO_PARS}\n${PARS}`)
      .replace('#include <lights_phong_pars_fragment>', `#include <lights_phong_pars_fragment>\n${REFL_FN}\n${SELF_SHADOW_PARS}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${WAVE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${COLOR}`)
      .replace('#include <lights_phong_fragment>', `#include <lights_phong_fragment>\n${LIGHT}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${DIFFUSE}`)
      // Havadaki uçağı gök her yandan aydınlatır: gölgedeki yüz kömür gibi kararmasın
      .replace('#include <aomap_fragment>', `reflectedLight.indirectDiffuse *= 1.3;\n${HAZE}\n#include <aomap_fragment>\n${REFL}`);
    // Yağmurda ıslak sürüm (wet.ts): su üst yüzden yanlara, havada kuyruğa süzülür
    if (wet) {
      Object.assign(shader.uniforms, wetU);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\n${wetBodyVsPars(true)}`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>\n${wetBodyVs(true)}`);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec4 vWtG;')
        .replace('#include <lights_phong_pars_fragment>', `#include <lights_phong_pars_fragment>\n${wetPars()}`)
        .replace('/* sk:renk */', `${WET_SKIN}\n/* sk:renk */`)
        // Altındaki beton ıslak ve koyu: karnına vuran yansıma da
        .replace('alb = mix( alb, vec3( 0.3, 0.295, 0.28 ),', 'alb = mix( alb, vec3( 0.3, 0.295, 0.28 ) * ( 1.0 - 0.5 * wetK.x ),')
        .replace('g = mix( g, vec3( dot( g, vec3( 0.3, 0.59, 0.11 ) ) ), 0.3 );', 'g = mix( g, vec3( dot( g, vec3( 0.3, 0.59, 0.11 ) ) ), 0.3 + 0.45 * wetK.x ) * ( 1.0 - 0.22 * wetK.x );')
        .replace('#include <lights_phong_fragment>', 'if ( wtF > 0.0 ) normal = wtBend( normal, wtGr, wtDx, wtDy, faceDirection );\n#include <lights_phong_fragment>');
    }
  };
  // Bulut gölgesi DIFFUSE'da (güneşin bütün parlamalarıyla birlikte)
  m.defines = { CLOUD_SHADE_LATE: '' };
  if (detail) m.defines.SKIN_DETAIL = '';
  if (f === 'metal') m.defines.SKIN_METAL = '';
  if (f === 'gloss') m.defines.SKIN_GLOSS = '';
  m.customProgramCacheKey = () => `skin-${f}-${detail}${wetKey()}`;
  return m;
}
