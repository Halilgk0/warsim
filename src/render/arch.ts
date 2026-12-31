// Yapı yüzeyleri: tek gölgelendiricide gerçek malzeme görünümleri. Her parça (kutu, kemer, silindir, çatı) bir yüzey
// türü taşır; desen parçanın kendi ekseninde metre ölçeğinde hesaplanır (pencereler duvara ortalanır, köşelerden
// uzak durur). Uzakta pikselden ince desenler ortalama rengine söner (kıpırtı olmaz).
//
// Yüzeyler: tuğla, sıva ve beton duvar (pencereli ya da düz), oluklu sac, kiremit, katran keçe, testere dişi çatı
// (kuzey yüzü camlı), cam cephe, çim, kaldırım taşı, asfalt, pist betonu, kum torbası, boyalı metal, ahşap kaplama,
// su, toprak; şehir binaları için panjurlu ev duvarı, tuğla ev, Fachwerk, kesme taş ve silmeli kasaba evi cephesi.
// Pencereler göğü yansıtır; gece bir kısmı sıcak ışıkla yanar. Hasar: kurum ve yanık lekeleri büyür,
// camlar kararır. Bulut gölgesi alır.
//
// ArchBatch: parçaları yüzey türü ve renkle tek ağda birleştirir (yapı başına birkaç çizim çağrısı).

import * as THREE from 'three';
import { BAKE_SUN_GLSL, bakeU } from './groundBake';
import { glBare, glPlain } from '../glGuard';
import { ATMO_PARS, linkAtmosphere } from './atmosphere';
import { linkCloudShadow } from './clouds';
import { NOISE3, noiseU } from './noiseTex';
import { SNOW_PARS, linkSnow, snowQDefine, snowU } from './snow';
import { ARCH_WET_VARS, archWet, wetBodyVs, wetBodyVsPars, wetKey, wetLevel, wetLook, wetMark, wetPars, wetSun, wetU } from './wet';

/** Yüzey türleri (gölgelendiricideki kodlar). */
export const SURF = {
  plain: 0,
  brick: 1,
  brickWin: 2,
  plaster: 3,
  plasterWin: 4,
  concrete: 5,
  officeWin: 6,
  corrugated: 7,
  tile: 8,
  felt: 9,
  sawtooth: 10,
  curtain: 11,
  grass: 12,
  paving: 13,
  asphalt: 14,
  runway: 15,
  sandbag: 16,
  metal: 17,
  wood: 18,
  water: 19,
  earth: 20,
  hangarDoor: 21,
  aptWin: 22,
  canvas: 23,
  psp: 24,
  /** Ev duvarı: sıva, panjurlu pencereler, taş kaide. */
  house: 25,
  /** Tuğla ev: ev pencereleri (beyaz çerçeve), taş kaide. */
  brickHouse: 26,
  /** Fachwerk: krem sıva dolgu, koyu ahşap dikme, kuşak ve payanda. */
  timber: 27,
  /** Kesme taş cephe: blok derzleri, zeminde rustika, yüksek pencereler. */
  stone: 28,
  /** Kasaba evi cephesi: kat silmeleri, pencere söveleri; zemin katta pencere yok (vitrin ayrı parça). */
  town: 29,
  /** Ağaç: yeşil taçta yaprak öbekleri, kahverengi gövdede kabuk (köşe rengi kırmızıya yakınsa gövde). */
  leaf: 30,
  /** Çiçek öbeği: yeşil yaprak zemininde köşe rengindeki çiçek benekleri (düz renkli küp gibi durmaz). */
  flowers: 31,
  /** Kar (snowPile.ts): çatı karı, duvar dibi yığını, küreme seti; köşe rengi tonu (beyaz temiz, gri yol kenarı). */
  snow: 32,
  /** Çiğnenmiş kar: panayır alanı, patika (ayak izleri, basılmış yer koyu). */
  packed: 33,
} as const;
export type Surf = (typeof SURF)[keyof typeof SURF];

/** Gece pencere ışıkları (0 gündüz, 1 gece): her karede atmosferden. */
export const archU = { archNight: { value: 0 } };

/**
 * Gürültü ve hasar lekesi: yapı malzemesi ve Blender'da dokulanmış parçalar (uçaksavar topları) ortak. Önce vAP (parçanın
 * konumu) ve archDamage tanımlı olmalı; gürültü noiseU ile bağlanır (noiseTex.ts).
 */
const BURN = /* glsl */ `
  float aHash( vec3 c ) { return fract( sin( dot( c, vec3( 12.9898, 78.233, 37.719 ) ) ) * 43758.5453 ); }
${NOISE3}
  /** Hasar: kurum ve yanık lekeleri, hasar arttıkça yayılır. */
  vec3 aBurn( vec3 c ) {
    if ( archDamage <= 0.01 ) return c;
    float ch = aNoise( vAP * 0.18 ) * 0.7 + aNoise( vAP * 0.9 ) * 0.3;
    float burn = smoothstep( 1.0 - archDamage * 0.85, 1.08 - archDamage * 0.85, ch );
    return mix( c, vec3( 0.06, 0.055, 0.05 ), burn * 0.88 );
  }
`;

const PARS = /* glsl */ `
  varying float vSurf;
  varying vec3 vPL;
  varying vec3 vPS;
  varying vec3 vAN;
  varying vec3 vAP;
  uniform float archNight;
  uniform float archDamage;
  uniform float archLit;
  uniform float archSnow;
  ${BURN}
  float aHash2( vec2 c ) { return fract( sin( dot( c, vec2( 41.13, 289.71 ) ) ) * 43758.5453 ); }
  /** Izgara derzi: c koordinatta sp aralıklı, w yarı kalınlıklı çizgi; piksel büyüyünce söner. */
  float aLine( float c, float sp, float w ) {
    float fw = fwidth( c );
    float d = abs( fract( c / sp + 0.5 ) - 0.5 ) * sp;
    return ( 1.0 - smoothstep( w, w + fw * 1.5, d ) ) * ( 1.0 - smoothstep( sp * 0.15, sp * 0.45, fw ) );
  }
  /** Desenin görünürlüğü (piksel izine göre): 1 yakın, 0 uzak. */
  float aFade( vec2 c, float sp ) {
    float fw = max( fwidth( c.x ), fwidth( c.y ) );
    return 1.0 - smoothstep( sp * 0.2, sp * 0.7, fw );
  }
`;

/**
 * Pencere ızgarası: yüzde (u yatay, v yükseklik) sütun aralığı sx, pencere eni ww ve boyu wh, ilk pencere altı y0,
 * kat yüksekliği fh. Dönüş: x pencere örtüsü, y çerçeve, z pencere kimliği (gece ışığı), w camın bulunduğu oran.
 */
const WINDOWS = /* glsl */ `
  vec4 aWindows( vec2 uv, float faceW, float faceH, float sx, float ww, float wh, float y0, float fh, float margin ) {
    float cols = floor( max( faceW - 2.0 * margin, 0.0 ) / sx );
    if ( cols < 1.0 ) return vec4( 0.0 );
    float start = ( faceW - cols * sx ) * 0.5;
    float cx = ( uv.x - start ) / sx;
    float ci = floor( cx );
    if ( ci < 0.0 || ci >= cols ) return vec4( 0.0 );
    float fy = uv.y - y0;
    if ( fy < 0.0 ) return vec4( 0.0 );
    float fi = floor( fy / fh );
    float top = y0 + fi * fh + wh;
    if ( top > faceH - 0.35 ) return vec4( 0.0 );
    vec2 d = vec2( abs( fract( cx ) - 0.5 ) * sx, fy - fi * fh - wh * 0.5 );
    vec2 hw = vec2( ww, wh ) * 0.5;
    float aa = max( fwidth( uv.x ), 0.01 );
    float glass = ( 1.0 - smoothstep( hw.x - aa, hw.x + aa, d.x ) ) * ( 1.0 - smoothstep( hw.y - aa, hw.y + aa, abs( d.y ) ) );
    float frame = ( 1.0 - smoothstep( hw.x + 0.09 - aa, hw.x + 0.09 + aa, d.x ) ) * ( 1.0 - smoothstep( hw.y + 0.09 - aa, hw.y + 0.09 + aa, abs( d.y ) ) );
    // Kayıt (ortadan dikey kayıt ve yatay orta kayıt)
    float bar = max( 1.0 - smoothstep( 0.03, 0.03 + aa, abs( d.x ) ), 1.0 - smoothstep( 0.03, 0.03 + aa, abs( d.y - hw.y * 0.35 ) ) );
    return vec4( glass * ( 1.0 - bar * 0.85 ), max( frame - glass, bar * glass ), ci + fi * 37.0, glass );
  }
  /** Panjur: aWindows ile aynı yerleşimde pencerenin iki yanında birer kanat (pencere eninin yarısı). Dönüş: örtü. */
  float aShutter( vec2 uv, float faceW, float faceH, float sx, float ww, float wh, float y0, float fh, float margin ) {
    float cols = floor( max( faceW - 2.0 * margin, 0.0 ) / sx );
    if ( cols < 1.0 ) return 0.0;
    float start = ( faceW - cols * sx ) * 0.5;
    float cx = ( uv.x - start ) / sx;
    float ci = floor( cx );
    if ( ci < 0.0 || ci >= cols ) return 0.0;
    float fy = uv.y - y0;
    if ( fy < 0.0 ) return 0.0;
    float fi = floor( fy / fh );
    if ( y0 + fi * fh + wh > faceH - 0.35 ) return 0.0;
    float dx = abs( fract( cx ) - 0.5 ) * sx;
    float dy = abs( fy - fi * fh - wh * 0.5 );
    float aa = max( fwidth( uv.x ), 0.01 );
    float x0 = ww * 0.5 + 0.1;
    float inX = smoothstep( x0 - aa, x0 + aa, dx ) * ( 1.0 - smoothstep( x0 + ww * 0.5 - aa, x0 + ww * 0.5 + aa, dx ) );
    return inX * ( 1.0 - smoothstep( wh * 0.5 + 0.05 - aa, wh * 0.5 + 0.05 + aa, dy ) );
  }
  /**
   * Pencereye göre konum (denizlik, perde, çiçeklik için): x yatay (pencere ortasından), y dikey (pencere ortasından),
   * z pencere kimliği (pencere yoksa −1). Hücre pencerenin 1 m altından başlar: denizlik altındaki iz aynı pencereye ait.
   */
  vec3 aWinAt( vec2 uv, float faceW, float faceH, float sx, float wh, float y0, float fh, float margin ) {
    float cols = floor( max( faceW - 2.0 * margin, 0.0 ) / sx );
    if ( cols < 1.0 ) return vec3( 0.0, 0.0, -1.0 );
    float start = ( faceW - cols * sx ) * 0.5;
    float cx = ( uv.x - start ) / sx;
    float ci = floor( cx );
    if ( ci < 0.0 || ci >= cols ) return vec3( 0.0, 0.0, -1.0 );
    float fy = uv.y - y0 + 1.0;
    if ( fy < 0.0 ) return vec3( 0.0, 0.0, -1.0 );
    float fi = floor( fy / fh );
    if ( y0 + fi * fh + wh > faceH - 0.35 ) return vec3( 0.0, 0.0, -1.0 );
    return vec3( ( fract( cx ) - 0.5 ) * sx, fy - fi * fh - 1.0 - wh * 0.5, ci + fi * 37.0 );
  }
  /**
   * Duvar yıpranması (orta mesafeden de görünür; yüzey düz boya gibi durmasın): büyük solma ve kir lekeleri, saçak
   * altı gölgesi, dipte nem ve toprak sıçraması, yukarıdan inen yağmur akıntıları, köşelerde kararma.
   */
  vec3 aWeather( vec3 c, vec2 uv, float faceW, float faceH ) {
    float big = aNoise( vAP * 0.22 + 3.0 );
    c *= 0.9 + 0.2 * big;
    c = mix( c, c * vec3( 0.84, 0.82, 0.76 ), smoothstep( 0.52, 0.8, 1.0 - big ) * 0.4 );
    c *= 1.0 - 0.24 * smoothstep( faceH - 0.9, faceH, uv.y );
    float sn = aNoise( vec3( uv.x * 2.6, 2.0, vAP.z * 0.07 + vAP.x * 0.07 ) );
    float damp = 1.0 - smoothstep( 0.0, 0.35 + 1.1 * sn, uv.y );
    c = mix( c, c * vec3( 0.6, 0.58, 0.5 ), damp * 0.6 );
    float streak = smoothstep( 0.58, 0.88, sn ) * smoothstep( faceH * 0.3, faceH, uv.y + sn * 2.5 );
    c *= 1.0 - 0.2 * streak;
    c *= 1.0 - 0.12 * ( 1.0 - smoothstep( 0.0, 0.45, min( uv.x, faceW - uv.x ) ) );
    return c;
  }
  /** Taş kaide (yapının dibinde, yapı ekseninde y < 0,55): yontma taş sıraları. */
  vec3 aPlinth( vec3 c, vec2 uv ) {
    if ( vAP.y > 0.55 ) return c;
    vec3 st = vec3( 0.52, 0.5, 0.46 ) * ( 0.88 + 0.18 * aNoise( vAP * 1.4 ) );
    st *= 1.0 - 0.25 * max( aLine( uv.x + 0.4 * floor( vAP.y / 0.28 ), 0.8, 0.02 ), aLine( vAP.y, 0.28, 0.02 ) );
    return st;
  }
`;

/**
 * Yapıların karı (2026-12-12; snow.ts derinliğiyle). Her yüzeyde aynı değil:
 * - pist: ortası kürenmiş, boyuna küreme izleri; kenara doğru dolar; yer yer rüzgârın süpürdüğü kar dilleri pisti keser;
 * - taksi yolu: ortası açık, kenarları dolu; dar yolda iki tekerlek izi, arası ve kenarı karlı;
 * - apron ve saha: kürenmiş şeritler ve kalan yamalar, kenarda dolu; delikli sacda seyrek;
 * - kaldırım ve meydan: çiğnenmiş, yarı açık; çim ve toprak: dolu, ince yerde ot görünür;
 * - çatı ve öbür yüzeyler: eğime göre (dik yüzde tutunmaz); taçta dik yüzde de;
 * - duvar: yalnız dipte rüzgârın yapıştırdığı düzensiz şerit, yakında denizlik üstünde ince kar.
 * Kalın kar, duvar dibi yığını ve küreme seti geometridir (snowPile.ts; yüzey 32).
 */
const ARCH_SNOW = /* glsl */ `
      vec3 wn = normalize( vAWN ) * ( gl_FrontFacing ? 1.0 : -1.0 );
      float d = snowDepth( vAPw, wn.z );
      aFoot = max( fwidth( vAPw.x ) + fwidth( vAPw.z ), 0.004 );
      aRp = vAPw.xz;
      // Gürültü: 52 m ve 560 m'lik karolar (n1 13–4 m'lik dalga, n2 4–1 m, n3 1,3–0,8 m; big 140–35 m)
      vec4 t1 = texture2D( snowTex, vAP.xz / 52.0 + vAP.y * 0.013 ) - 0.5;
      vec4 t2 = texture2D( snowTex, vAP.zx / 560.0 + 0.31 ) - 0.5;
      float n1 = t1.r;
      float n2 = t1.g;
      float n3 = t1.b;
      float big = t2.r;
      float sk = 0.0;
      // Çamur payı (teker izi, çiğnenmiş kar): karın rengine toprak karışır
      float sDirt = 0.0;
      // Ton hafif değişir (eskiden geniş açık-koyu lekeler: uzaktan bulanık, sıkıştırılmış resim gibi duruyordu)
      float tone = 0.76 + n1 * 0.18 + n2 * 0.1 + n3 * 0.05;
      // Yaz yeşili solar (taç); iğne yapraklı (boyuna göre dar) yeşil ve koyu kalır
      bool fir = s == 30 && max( vPS.x, vPS.z ) < vPS.y * 0.68;
      if ( s == 30 && base.r <= base.g ) {
        float lum = dot( c, vec3( 0.299, 0.587, 0.114 ) );
        c = mix( c, lum * ( fir ? vec3( 0.62, 0.95, 0.66 ) : vec3( 1.0, 0.93, 0.8 ) ), fir ? 0.75 : 0.62 );
      }
      // Çim örtülü toprak set ve sığınak: alnı ve dik eteği karsız, yaz yeşili kalıyordu (2026-12-28). Rüzgârın yapıştırdığı kar
      // çoğunu örter, arasından solgun kuru ot görünür
      bool sod = s == 12 && vPS.y > 0.45 && min( vPS.x, vPS.z ) >= 1.0 && vAP.y - vPL.y + vPS.y > 1.35;
      float sodK = 0.0;
      if ( sod ) {
        c = mix( c, dot( c, vec3( 0.299, 0.587, 0.114 ) ) * vec3( 1.12, 1.0, 0.8 ), 0.85 );
        sodK = snCut( d * 0.6 + n1 * 0.5 + n2 * 0.45 + n3 * 0.2, 0.27, 0.05 );
      }
      if ( s >= 32 ) {
        // Kar parçasının kendisi (yığın, set, rüzgâr birikintisi, çatı karı): köşe rengi ton ve dipteki gölge (snowPile.ts);
        // yüzey arazideki karla aynı kabartmayla ışık alır (rüzgâr dalgaları, topaklar), renkte yalnız hafif ton
        sk = 1.0;
        // Desen yüzey boyunca açılır: yükseklik de konuma girer (yalnız yatay izdüşüm setin dik yüzünde dikey çizgilere sünüp
        // fermuar gibi duruyordu). Yatay yüzde değişmez
        aRp = vAPw.xz - wn.xz * vAP.y / ( 1.0 + max( wn.y, 0.0 ) );
        aFoot = max( fwidth( aRp.x ) + fwidth( aRp.y ), 0.004 );
        vec3 rl = snowRelief( aRp, aFoot );
        if ( s == 33 ) {
          // Çiğnenmiş kar: basılmış koyu yerler ve ayak izleri keskin kenarlı
          vec4 t3 = texture2D( snowTex, vAP.xz / 14.0 ) - 0.5;
          c = snowShade( 0.58 + n2 * 0.45 + t3.g * 0.4 + rl.z * 0.1 ) * base;
          c = mix( c, vec3( 0.36, 0.33, 0.29 ), snCut( n2 + n1 * 0.5 + t3.r * 0.3, 0.3, 0.02 ) * 0.32 );
          c *= 1.0 - 0.12 * snCut( t3.b, 0.24, 0.02 );
          aBump += vec3( - rl.x, 0.0, - rl.y ) * 0.3;
        } else {
          c = snowShade( 0.8 + rl.z * 0.16 + n1 * 0.08 + 0.08 * wn.y ) * base;
          // Kabartma yatay düzlemden okunur: dik yüzde (setin yola bakan yüzü) sünüp fermuar gibi çizgilenmesin
          vec3 rb = vec3( - rl.x, 0.0, - rl.y ) * 0.9 * smoothstep( 0.35, 0.8, wn.y );
          aBump += rb - wn * dot( rb, wn );
        }
      } else if ( s == 16 && wn.y > -0.4 ) {
        // Kum torbası halkası: yuvarlak, kar yanlarından da sarkar
        sk = smoothstep( -0.3, 0.12, wn.y + n1 * 0.3 + n2 * 0.3 );
      } else if ( wn.y > 0.1 ) {
        if ( s == 14 || s == 15 ) {
          bool alongZ = vPS.z >= vPS.x;
          float w = alongZ ? vPS.x : vPS.z;
          float len = alongZ ? vPS.z : vPS.x;
          float u = abs( ( alongZ ? vPL.x : vPL.z ) - w * 0.5 );
          float v = alongZ ? vPL.z : vPL.x;
          float uu = alongZ ? vPL.x : vPL.z;
          // Kürenmiş yerin kenarına uzaklık (m; < 0 kürenmiş, > 0 kar): kenarın karlı yanında alçak kar duvarı (aşağıda)
          float e = 9.0;
          // 2026-12-18: kürenmiş yer kar bıçağının geçişleriyle düz ve keskin kenarlı (eskiden gürültü lekeleri: apronda su
          // birikintisi, taksi yolunda leopar deseni gibi duruyordu). Kürenmiş yüzey ıslak ve koyu; üstünde rüzgârın sürüklediği
          // ince kar boyuna uzun, yumuşak, yarı saydam şeritler (eskiden kısa, keskin beyaz çizgiler: çizik gibi); kenara doğru çoğalır
          if ( s == 15 && vPS.z > 500.0 && vPS.x < 80.0 ) {
            // Pist: açılan şeridin yarı eni 17–25 m, boyunca yavaşça değişir; yer yer son geçiş bir bıçak (3,6 m) içeride biter
            // (kenarda keskin basamak). Seyrek basılmış kar yamaları, bıçak geçişleri arasında ince sırt, plaka derzlerinde kar,
            // rüzgârın pisti çapraz kesen ince kar dilleri. Ortadaki teker şeridi koyu
            vec2 lw = texture2D( snowTex, vec2( v / 1500.0, 0.37 ) ).rg - 0.5;
            float ax = uu - w * 0.5 - 6.0 * lw.y;
            float stp = texture2D( snowTex, vec2( v / 2400.0 + ( ax > 0.0 ? 0.5 : 0.0 ), 0.83 ) ).r;
            e = abs( ax ) - 17.0 - 8.0 * lw.x + 3.6 * step( 0.5, stp ) + n1 * 0.5 + n2 * 0.3 + n3 * 0.2;
            float clear = 1.0 - snCut( e, 0.0, 0.03 );
            float worn = 1.0 - smoothstep( 3.0, 11.0, u );
            float edgeK = smoothstep( -8.0, -0.5, e );
            vec4 th = texture2D( snowTex, vec2( ax / 10.0 + 0.21, v / 620.0 ) ) - 0.5;
            float haze = mix( 0.4, smoothstep( -0.1, 0.3, th.r + th.g * 0.45 + n1 * 0.15 ), aFade( vec2( ax ), 2.0 ) );
            float pass = abs( fract( ax / 3.6 + 0.5 ) - 0.5 ) * 3.6;
            float ridge = ( 1.0 - snCut( pass + n3 * 0.1, 0.07 + 0.08 * ( n2 + 0.5 ), 0.015 ) ) * snCut( n1 + th.g * 0.7, 0.0, 0.02 )
              * aFade( vec2( ax ), 1.2 );
            vec4 tf = texture2D( snowTex, vec2( ax / 20.0, v / 160.0 ) ) - 0.5;
            // Basılmış kar yamaları seyrek, çoğu kenarda (ortada çok olunca uzaktan beyaz leke yığını gibi duruyordu)
            float pack = snCut( tf.g * 0.8 + tf.b * 0.35 + th.r * 0.6 + n2 * 0.2, 0.5 - 0.22 * edgeK, 0.02 );
            // Derzdeki kar yalnız yakında (uzakta her derz bir piksel beyaz çizgi: pist karo döşeme gibi duruyordu)
            float joint = max( aLine( vPL.x, 7.5, 0.06 ), aLine( vPL.z, 5.0, 0.06 ) ) * aFade( vPL.xz, 0.9 )
              * snCut( n2 + n3 * 0.8 + tf.r * 0.5 + edgeK * 0.35, 0.18, 0.02 );
            // Rüzgârın pisti çapraz geçen kar tülü: rüzgâr yönünde uzun (600 m'lik karo), ince (34 m), soluk şeritler, yer yer.
            // Eskiden kısa ve geniş diller (uzaktan sürülmüş beyaz leke), sonra ince çizgiler (çizik gibi) denendi
            vec2 tq = mod( vec2( dot( vAPw.xz, vec2( 0.949, 0.316 ) ), dot( vAPw.xz, vec2( - 0.316, 0.949 ) ) ), 8192.0 );
            vec4 tt = texture2D( snowTex, vec2( tq.x / 600.0, tq.y / 34.0 ) ) - 0.5;
            float tongue = smoothstep( 0.12, 0.34, tt.r * 0.8 + tt.g * 0.5 + n3 * 0.08 ) * smoothstep( -0.05, 0.2, tt.b )
              * ( 0.3 + 0.12 * edgeK );
            float film = haze * ( 0.26 - 0.14 * worn + 0.3 * edgeK );
            sk = mix( 0.93 + 0.07 * n1, max( max( film, pack * ( 0.62 - 0.25 * worn ) ), max( max( joint * 0.3, ridge * 0.6 ), tongue ) ), clear );
            tone -= 0.1 * clear * ( 1.0 - tongue );
            // Islak beton: koyu, soğuk gri; ortadaki teker şeridi daha koyu
            c *= mix( vec3( 1.0 ), vec3( 0.7, 0.72, 0.77 ) * ( 1.0 - 0.1 * worn ), clear );
          } else if ( s == 15 || ( w > 30.0 && ( w < 50.0 || len < 61.0 || len > 61.4 ) ) ) {
            // Apron ve geniş saha: bıçak uzun kenar boyunca 3,6 m'lik şeritler halinde geçer; altı geçiş bir küme, kümelerin dörtte
            // biri ve geçişlerin %4'ü kürenmemiş. Kürenmiş alanın başı ve sonu enine yumuşak bir eğri: küme ortalarının tohumları
            // arasında yumuşak geçiş, üstüne 6–20 m'lik dalga. Eskiden her geçiş kendi yerinde bitiyordu, uç kare kare basamaktı
            // (kullanıcı 12-18: "park alanındaki karlar kare kare olmasa daha iyi olur"). e: kürenmiş yere uzaklık (köşeler
            // yuvarlak); kenarda (küremenin yığıldığı yer, 0–8 m) kar
            float li = floor( uu / 3.6 );
            float lf = uu - li * 3.6;
            float pk = fract( vPS.x * 0.137 + vPS.z * 0.0311 );
            float gu = uu / 21.6 - 0.5;
            float g0 = floor( gu );
            float gt = gu - g0;
            vec2 gh = vec2( aHash2( vec2( g0 + pk * 97.0, 17.3 ) ), aHash2( vec2( g0 + 1.0 + pk * 97.0, 17.3 ) ) );
            vec2 ab = mix( fract( gh.xx * vec2( 7.31, 3.17 ) ), fract( gh.yy * vec2( 7.31, 3.17 ) ), gt * gt * ( 3.0 - 2.0 * gt ) );
            vec2 wv = vec2( texture2D( snowTex, vec2( uu / 90.0 + 0.13, 0.61 + pk ) ).r,
              texture2D( snowTex, vec2( uu / 90.0 + 0.57, 0.23 + pk ) ).r ) - 0.5;
            // Uçta küremenin yığdığı kar topaklı (n2, n3: 1–4 m'lik pürüz)
            float de = max( len * ( 0.04 + 0.22 * ab.x ) + wv.x * 12.0 - v, v - len * ( 0.96 - 0.3 * ab.y ) + wv.y * 12.0 )
              + n2 * 1.0 + n3 * 0.4;
            // Sol, kendisi ve sağdaki şerit kürenmiş mi: kendi kümesinin tohumu (g0 ya da g0 + 1; üç komşu şeridin kümesi bu ikisinden
            // biri) ve kendi geçişi
            vec3 lg = floor( ( vec3( li - 1.0, li, li + 1.0 ) + 0.5 ) / 6.0 );
            vec3 hl = vec3( aHash2( vec2( li - 1.0 + pk * 89.0, 5.7 ) ), aHash2( vec2( li + pk * 89.0, 5.7 ) ),
              aHash2( vec2( li + 1.0 + pk * 89.0, 5.7 ) ) );
            vec3 pl = step( 0.25, mix( gh.xxx, gh.yyy, step( g0 + 0.5, lg ) ) ) * step( 0.04, hl );
            float dm = max( de, 0.0 );
            // 6 m'de kırpılır: sınırdaki sıçrama fwidth'i şişirip şerit sınırında 2 × 2 piksellik yarı kürenmiş kesik çizgiler çiziyordu
            e = min( 6.0, pl.y > 0.5
              ? ( de < 0.0 ? - min( - de, min( pl.x > 0.5 ? 9.0 : lf, pl.z > 0.5 ? 9.0 : 3.6 - lf ) ) : de )
              : min( pl.x > 0.5 ? length( vec2( lf, dm ) ) : 1e3, pl.z > 0.5 ? length( vec2( 3.6 - lf, dm ) ) : 1e3 ) );
            float ed = min( min( vPL.x, vPS.x - vPL.x ), min( vPL.z, vPS.z - vPL.z ) );
            e = max( e, 4.0 + n1 * 8.0 - ed ) + n2 * 0.1 + n3 * 0.12;
            // Hava üssünün apronu: ön sıradaki park yerlerinin önü (80 m arayla) taksi yoluna dek açık, taksiye çıkan uçak kenarda
            // yığılı karın üstünden geçmez (2026-12-31; sim/structures/taxi.ts)
            if ( s == 15 && vPS.x > 218.0 && vPS.x < 220.0 && vPS.z > 639.0 && vPS.z < 641.0 )
              e = min( e, max( abs( mod( vPL.z, 80.0 ) - 40.0 ) - 10.0, vPS.x - 44.0 - vPL.x ) + n1 * 4.0 + n2 * 0.6 + n3 * 0.15 );
            float clear = 1.0 - snCut( e, 0.0, 0.03 );
            float edgeK = smoothstep( -3.0, -0.3, e );
            vec4 th = texture2D( snowTex, vec2( uu / 9.0 + 0.4, v / 520.0 ) ) - 0.5;
            float haze = mix( 0.4, smoothstep( -0.1, 0.3, th.r + th.g * 0.45 + n1 * 0.15 ), aFade( vec2( uu ), 2.0 ) );
            // Yan yana iki geçişin arasında ince sırt (kesik kesik)
            float ridge = ( 1.0 - snCut( min( lf, 3.6 - lf ) + n3 * 0.08, 0.06 + 0.06 * ( n2 + 0.5 ), 0.015 ) )
              * snCut( n1 + th.g * 0.6, 0.05, 0.02 ) * aFade( vec2( uu ), 1.2 );
            // Kar tülü ve derzdeki kar pistten az: geniş kürenmiş apronda boyuna açık bantlar derzlerle birlikte ekose gibi duruyordu
            float joint = s == 15 ? max( aLine( vPL.x, 7.5, 0.06 ), aLine( vPL.z, 5.0, 0.06 ) ) * aFade( vPL.xz, 0.5 )
              * snCut( n2 + n3 * 0.8 + th.b + edgeK * 0.35, 0.18, 0.02 ) : 0.0;
            sk = mix( 0.92 + 0.08 * n1, max( haze * ( 0.12 + 0.32 * edgeK ), max( joint * 0.3, ridge * 0.4 ) ), clear );
            tone -= 0.1 * clear;
            c *= mix( vec3( 1.0 ), s == 15 ? vec3( 0.72, 0.74, 0.79 ) : vec3( 0.86, 0.87, 0.9 ), clear );
          } else if ( w < 10.0 && len > 2000.0 ) {
            // Pist omzu (küremenin döküldüğü yer): dolu kar, yer yer açık
            sk = snCut( d + n1 * 0.8 + n2 * 0.4 + n3 * 0.15, 0.4, 0.02 ) * ( 0.93 + 0.07 * n1 );
          } else if ( w < 10.0 ) {
            // Üs yolu: basılmış karda iki teker izi (ıslak, çamurlu karla), aralarında ve kenarda kar; uzakta izlerin ortalaması
            float rut = mix( 0.4, 1.0 - snCut( abs( u - 1.35 ) + n2 * 0.3 + n3 * 0.12, 0.4, 0.02 ), aFade( vec2( uu ), 1.1 ) );
            sk = snCut( d + n1 * 0.4 + 0.15 - rut * ( 0.55 + t2.g * 1.2 + n1 * 0.4 ), 0.38, 0.02 );
            sk = max( sk, rut * 0.5 * snCut( n2 + n3 * 0.6, - 0.1, 0.02 ) );
            tone -= 0.2 * rut;
            sDirt = 0.45 * rut;
            c *= 1.0 - 0.2 * rut;
          } else {
            // Taksi yolu: ortası kürenmiş (yarı eni yolun %25–35'i, boyunca değişir), kenarı düz ve keskin; ıslak asfaltta boyuna
            // ince kar şeritleri ve iki koyu teker izi; kenara doğru kar çoğalır. Pist başı bağlantısı da böyle
            vec2 lw = texture2D( snowTex, vec2( v / 1100.0, 0.71 ) ).rg - 0.5;
            float ax = uu - w * 0.5 - 2.5 * lw.y;
            e = abs( ax ) - w * ( 0.3 + 0.1 * lw.x ) + n1 * 0.4 + n2 * 0.22 + n3 * 0.14;
            // Taksideki uçağın geçtiği birleşmeler (hava üssü, structures.ts airfieldGrounds): paralel yolun apron yanı ve köşesi, çevre
            // yolunun pist başına ve köşeye bakan yanı, pist başı bağlantısının köşesi, pahlar
            float gate = 9.0;
            if ( w > 21.0 && len > 1700.0 && len < 1800.0 ) gate = max( max( abs( mod( v, 80.0 ) - 40.0 ) - 10.0, abs( v - len * 0.5 ) - 318.0 ), uu - w * 0.5 );
            else if ( w > 21.0 && len > 289.0 && len < 291.0 ) gate = max( 1138.0 - abs( vAP.z ), w * 0.5 - uu );
            else if ( len > 261.0 && len < 263.0 ) gate = max( min( abs( v - 151.0 ) - 27.0, v - 44.0 ), ( vAP.z > 0.0 ? uu : w - uu ) - w * 0.5 );
            else if ( w > 50.0 ) gate = max( uu - w * 0.5, ( vAP.z > 0.0 ? len - v : v ) + w * 0.5 - uu - 30.0 );
            else if ( w > 13.9 && len < 14.1 ) gate = -4.0;
            e = min( e, gate + n1 * 4.0 + n2 * 0.6 + n3 * 0.15 );
            float clear = 1.0 - snCut( e, 0.0, 0.03 );
            float tr = ( 1.0 - snCut( abs( abs( ax ) - 1.9 - n2 * 0.35 ) + n3 * 0.1, 0.42, 0.02 ) ) * aFade( vec2( ax ), 1.2 );
            vec4 th = texture2D( snowTex, vec2( ax / 8.0 + 0.4, v / 480.0 ) ) - 0.5;
            float haze = mix( 0.4, smoothstep( -0.1, 0.3, th.r + th.g * 0.45 + n1 * 0.15 ), aFade( vec2( ax ), 2.0 ) );
            float edgeK = smoothstep( -3.5, -0.3, e );
            sk = mix( 0.92 + 0.08 * n1, haze * ( 0.3 + 0.35 * edgeK ) * ( 1.0 - 0.75 * tr ), clear );
            tone -= 0.1 * clear;
            c *= mix( 1.0, 0.92 - 0.14 * tr, clear );
            sDirt = 0.25 * tr * clear;
          }
          tone -= 0.04;
          // Kenarın kar duvarı (10–20 cm): karlı yanda ~0,4 m'lik şeritte normal kürenmiş yere döner; güneşe bakan kenar parlak,
          // öbürü ince gölge çizgisi. Eğim ekran türevlerinden, görüş uzayında (dünya konumu uzakta kayan noktada kaba kalıyor)
          // Türevler dalın dışında (dalın içinde tanımsız); eğimin kendisi yalnız duvarın olduğu pikselde (çoğu pikselde wall 0).
          // Yüzey normali birim olmak zorunda değil: sonuç sonda birime çekiliyor
          vec3 gpx = - dFdx( vViewPosition );
          vec3 gpy = - dFdy( vViewPosition );
          vec2 gde = vec2( dFdx( e ), dFdy( e ) );
          float wall = smoothstep( -0.03, 0.05, e ) * ( 1.0 - smoothstep( 0.12, 0.42, e ) ) * aFade( vec2( e ), 1.0 );
          if ( wall > 0.0 ) {
            vec3 gnv = cross( gpx, gpy );
            vec3 ge = cross( gpy, gnv ) * gde.x + cross( gnv, gpx ) * gde.y;
            ge = ( vec4( ge, 0.0 ) * viewMatrix ).xyz;
            aBump -= ge * inversesqrt( max( dot( ge, ge ), 1e-30 ) ) * 0.85 * wall;
          }
          // Dolu kar arazideki karla aynı kabartmayı alır (kürenmiş yerde yok)
          if ( sk > 0.7 ) {
            vec3 rl = snowRelief( vAPw.xz, aFoot );
            aBump += vec3( - rl.x, 0.0, - rl.y ) * 0.6 * smoothstep( 0.7, 0.95, sk );
          }
        } else if ( s == 13 || s == 24 ) {
          // Kaldırım, meydan, delikli sac: çiğnenmiş kar, yer yer taş (kenarı keskin). Açık yer az ve iri (eskiden çok sayıda küçük
          // leke: avluda kamuflaj deseni gibi duruyordu)
          sk = snCut( d * 0.62 + big * 0.7 + n1 * 0.5 + n2 * 0.16 + n3 * 0.08, 0.26, 0.02 ) * 0.94;
          tone -= 0.12 + 0.16 * smoothstep( 0.0, 0.3, n2 );
          sDirt = 0.12;
        } else if ( s == 12 || s == 20 ) {
          sk = snCut( d * 0.8 + big * 0.4 + n1 * 0.55 + n2 * 0.22 + n3 * 0.1, 0.3, 0.02 ) * smoothstep( 0.3, 0.6, wn.y );
          sk = max( sk, sodK );
        } else if ( s == 30 ) {
          // Taç: üstü kalın karlı, yan dalları yeşil kalır; yakında öbek öbek keskin, uzakta yumuşak
          float cf = aFade( vAP.xz + vAP.y, 1.2 );
          float wd = mix( 0.2, 0.08, cf );
          sk = smoothstep( 0.6 - wd, 0.6 + wd, wn.y + n1 * 0.3 + n2 * 0.6 + n3 * 0.6 ) * 0.95;
          // Göknar: her katın dal uçları karlı (dört kat, props.ts coniferGeo), üst katın altında kalan yer yeşil
          if ( fir ) {
            float q = fract( ( vPL.y / vPS.y - 0.15 ) / 0.188 );
            sk = mix( 0.5, 1.0 - smoothstep( 0.4, 0.56, q + n2 * 0.9 + n3 * 1.3 ), cf ) * 0.95;
          }
        } else {
          // Çatı ve öbür üst yüzler: eğime göre; kenarı keskin (kar ya tutar ya kayar)
          sk = snCut( wn.y + n1 * 0.3 + n2 * 0.15, 0.52, 0.02 ) * snCut( d + n1 * 0.45 + n2 * 0.2, 0.35, 0.02 );
        }
      } else if ( side && s != 30 && s != 31 ) {
        float baseY = vAP.y - vPL.y;
        if ( sod ) {
          sk = sodK;
          aBump += ( vec3( 0.0, 1.0, 0.0 ) - wn ) * sk * 0.45;
        } else if ( s == 12 && vPS.y > 0.5 && min( vPS.x, vPS.z ) < 1.0 ) {
          // Çalı çit: kar üstünde kalın, kenarından 8–30 cm sarkar; sarkma yumuşak dalgalı (eskiden testere dişi gibi kırıktı)
          c = base * ( 1.0 + n2 * 0.4 + n3 * 0.2 );
          float lip = 0.16 + n2 * 0.32 + n3 * 0.1;
          sk = 1.0 - snCut( vPS.y - vPL.y, lip, 0.012 );
        } else if ( baseY < 0.7 && ( vPS.y < 0.32 && baseY + vPS.y < 0.75
          || baseY + vPS.y < 1.35 && max( vPS.x, vPS.z ) > 3.0 && ( vPS.y < 0.5 || min( vPS.x, vPS.z ) > 1.0 ) ) ) {
          // Yerdeki ince levhanın (pist, yol, arsa, bordür, tarh, kapı taşı) kenarı: karla dolu
          sk = smoothstep( 0.0, 0.4, d + n1 * 0.6 + n2 * 0.3 );
          // Karın kendi yüzü yukarı bakar: gölgedeki kenar koyu çizgi gibi durmasın
          aBump += ( vec3( 0.0, 1.0, 0.0 ) - wn ) * sk;
        } else if ( baseY < 0.7 && vPS.y > 1.2 ) {
          // Duvar dibi: rüzgârın yapıştırdığı kar, 0,15–0,6 m, üst kenarı yumuşak dalgalı ve belirgin
          float h = ( 0.4 + 0.6 * n2 + 0.3 * n1 ) * clamp( d, 0.4, 1.1 );
          sk = 1.0 - snCut( vPL.y + n3 * 0.06, h, 0.025 );
        }
        if ( wl.z >= 0.0 ) {
          // Denizlik üstünde kar (yakında)
          float fs = aFade( uv, 0.12 );
          float sx = 1.0 - smoothstep( wq.y * 0.5 + 0.05, wq.y * 0.5 + 0.15, abs( wl.x ) );
          float sy = smoothstep( -wq.z * 0.5 - 0.13, -wq.z * 0.5 - 0.1, wl.y ) * ( 1.0 - smoothstep( -wq.z * 0.5 + 0.02, -wq.z * 0.5 + 0.1, wl.y + n2 * 0.1 ) );
          sk = max( sk, sx * sy * fs * 0.95 );
        }
      }
      if ( s < 32 && sk > 0.0 ) c = mix( c, snowShade( tone ), sk * ( s == 12 ? 1.0 : 0.96 ) * archSnow );
      if ( sDirt > 0.0 ) c = mix( c, c * vec3( 0.86, 0.8, 0.7 ), sDirt * sk );
      // Işık aşamasında karın ışığı (gölgede mavimsi, pırıltı) ve normal yumuşaması bu payla
      aSnow = s >= 32 ? 1.0 : sk * ( s == 12 ? 1.0 : 0.96 ) * archSnow;
`;

/** Yüzey rengi: diffuseColor.rgb (köşe rengi) üstüne malzeme; geceleyin yanan pencere ışığı aEmit'e. */
const COLOR = /* glsl */ `
  vec3 aEmit = vec3( 0.0 );
  // Yüzey pürüzü: normale eklenen sapma (dünya ekseninde; ışık kiremit sırasına, sıva pürüzüne tepki verir)
  vec3 aBump = vec3( 0.0 );
  // Kış: pikselin kar payı ve yerdeki boyu (m); ışık aşamasında okunur (ARCH_SNOW)
  float aSnow = 0.0;
  float aFoot = 1.0;
  // Karın desen konumu (dünya xz; kar parçasında yüzey boyunca açılmış, pırıltı da bunu okur)
  vec2 aRp = vec2( 0.0 );
  {
    int s = int( vSurf + 0.5 );
    // Kodun kesri: üstü kapalı parça (hangar döşemesi, sundurma altı; snowPile.ts): kar almaz
    bool roofed = vSurf - float( s ) > 0.12;
    vec3 n = normalize( vAN ) * ( gl_FrontFacing ? 1.0 : -1.0 );
    vec3 base = diffuseColor.rgb;
    vec3 c = base;
    bool side = abs( n.y ) < 0.6;
    bool xFace = abs( n.x ) > abs( n.z );
    vec2 uv = side ? vec2( xFace ? vPL.z : vPL.x, vPL.y ) : vPL.xz;
    float faceW = xFace ? vPS.z : vPS.x;
    float faceH = vPS.y;
    vec4 win = vec4( 0.0 );
    // Ev pencerelerinin ölçüleri (aralık, en, boy, ilk alt kenar; kat yüksekliği, kenar payı): denizlik ve perde için
    vec4 wq = vec4( 0.0 );
    vec2 wr = vec2( 0.0 );
    float glassOk = 1.0 - smoothstep( 0.3, 0.7, archDamage );
    // Duvar kutusunun üst yüzü düz çatıdır: katran keçe (duvar dokusu almaz)
    bool wallSurf = s >= 1 && s <= 6 || s == 22 || s >= 25 && s <= 29;
    if ( wallSurf && n.y > 0.6 ) {
      base = vec3( 0.07, 0.07, 0.075 );
      s = 9;
    }

    if ( s == 1 || s == 2 ) {
      // Tuğla: kaydırmalı sıralar, harç derzi, tuğla başına ton
      vec2 bq = vec2( uv.x / 0.23 + 0.5 * floor( uv.y / 0.077 ), uv.y / 0.077 );
      float f = aFade( bq * vec2( 0.23, 0.077 ), 0.077 );
      vec2 bf = fract( bq );
      float mortar = max( 1.0 - smoothstep( 0.0, 0.08, bf.y ), 1.0 - smoothstep( 0.0, 0.04, min( bf.x, 1.0 - bf.x ) ) );
      float tone = 0.86 + 0.26 * aHash2( floor( bq ) );
      // Uzakta tuğlalar piksel altı: düz taban rengi yerine harçla karışık, biraz soluk ortalama ton (gerçek tuğla duvar
      // uzaktan böyle görünür; 2026-11-17, doygun turuncu "oyuncak" görünümüydü). Orta mesafede sıra kuşakları
      vec3 far = mix( base * 0.93, vec3( 0.55, 0.52, 0.48 ), 0.2 );
      far *= 1.0 - 0.05 * aLine( uv.y, 0.077 * 4.0, 0.03 ) * aFade( vec2( uv.y ), 0.3 );
      c = mix( far, mix( base * tone, vec3( 0.55, 0.52, 0.48 ), mortar * 0.75 ), f );
      c *= 0.94 + 0.08 * aNoise( vAP * 0.35 ) + 0.05 * ( aNoise( vAP * 1.7 ) - 0.5 );
      if ( s == 2 && side ) win = aWindows( uv, faceW, faceH, 4.2, 2.6, min( 3.6, faceH * 0.35 ), min( 2.2, faceH * 0.22 ), max( 5.0, faceH * 0.45 ), 2.0 );
    } else if ( s == 3 || s == 4 || s == 22 ) {
      // Sıva: hafif leke ve dalga, dipte toprak sıçraması
      c = base * ( 0.93 + 0.1 * aNoise( vAP * 0.6 ) ) * ( 0.97 + 0.05 * aNoise( vAP * 3.1 ) );
      if ( side ) c *= 1.0 - 0.12 * ( 1.0 - smoothstep( 0.0, 0.7, vPL.y ) );
      if ( s == 4 && side ) { win = aWindows( uv, faceW, faceH, 3.0, 1.2, 1.35, 0.95, 2.9, 1.0 ); wq = vec4( 3.0, 1.2, 1.35, 0.95 ); wr = vec2( 2.9, 1.0 ); }
      if ( s == 22 && side ) { win = aWindows( uv, faceW, faceH, 2.7, 1.5, 1.45, 0.9, 3.1, 1.2 ); wq = vec4( 2.7, 1.5, 1.45, 0.9 ); wr = vec2( 3.1, 1.2 ); }
    } else if ( s == 5 || s == 6 ) {
      // Beton: kalıp tahtası izleri, yakında benekli yüzey, yukarıdan inen yağmur lekeleri
      float f = aFade( uv, 0.6 );
      c = base * ( 0.92 + 0.1 * aNoise( vAP * 0.5 ) );
      c *= 1.0 - 0.06 * aLine( uv.y, 0.6, 0.012 ) * f;
      float fm = aFade( uv, 0.25 );
      if ( fm > 0.01 ) c *= 1.0 + ( aNoise( vAP * 4.0 ) - 0.5 ) * 0.12 * fm;
      float streak = aNoise( vec3( uv.x * 2.2, vAP.y * 0.08, 3.0 ) );
      if ( side ) c *= 1.0 - 0.12 * smoothstep( 0.55, 0.9, streak ) * smoothstep( faceH - 3.0, faceH, vPL.y + streak * 2.0 );
      if ( s == 6 && side ) win = aWindows( uv, faceW, faceH, 1.6, 1.42, 1.9, 1.0, 3.4, 0.8 );
    } else if ( s == 7 || s == 21 ) {
      // Oluklu sac: oluklar (gölge dalgası), yatay levha birleşimleri, levha başına ton (sonradan değişen levhalar
      // daha parlak), vida sıraları ve altlarından inen pas akıntıları, dipte toprak sıçraması
      float cc = abs( n.z ) > 0.7 ? vPL.x : vPL.z;
      float f = aFade( vec2( cc ), 0.15 );
      c = base * ( 1.0 + 0.09 * cos( 6.2832 * cc / 0.15 ) * f );
      c *= 1.0 - 0.1 * aLine( vPL.y, 2.4, 0.015 ) * f;
      float fs = aFade( vec2( cc, vPL.y ), 0.9 );
      vec2 sheet = floor( vec2( cc / 0.9, vPL.y / 2.4 ) );
      float sh = aHash2( sheet + 3.0 );
      // Levha tonu hafif (2026-11-17: %14'lük fark kemerlerde iri, bloklu şeritler gibi duruyordu)
      c *= 1.0 + ( sh - 0.5 ) * 0.06 * fs + step( 0.94, sh ) * 0.05 * fs;
      float rust = smoothstep( 0.62, 0.85, aNoise( vec3( cc * 1.3, vAP.y * 0.12, 7.0 ) ) );
      // Akıntı: levha üst kenarındaki vida sırasından aşağı incelen pas izi
      float drip = smoothstep( 0.55, 0.85, aNoise( vec3( cc * 2.2, floor( vPL.y / 2.4 ), 11.0 ) ) ) * ( 1.0 - fract( vPL.y / 2.4 ) );
      rust = max( rust, drip * 0.8 * fs );
      c = mix( c, vec3( 0.36, 0.2, 0.11 ), rust * 0.35 );
      if ( side ) c *= 1.0 - 0.14 * ( 1.0 - smoothstep( 0.0, 1.2, vPL.y ) );
      if ( s == 21 && side ) {
        // Kapı panoları: dikey birleşim, yatay kuşaklar, ray altında kir
        c *= 0.82 + 0.18 * aLine( uv.x, 3.0, 0.04 );
        c *= 1.0 - 0.12 * aLine( vPL.y, 1.6, 0.05 ) * aFade( vec2( vPL.y ), 1.6 );
      }
    } else if ( s == 8 ) {
      // Kiremit: eğim boyunca sıralar, sıra altında gölge, kiremit başına ton, yer yer yosun
      vec2 tq = vec2( ( xFace ? vPL.z : vPL.x ) / 0.24 + 0.5 * floor( vPL.y / 0.3 ), vPL.y / 0.3 );
      float f = aFade( tq * vec2( 0.24, 0.3 ), 0.24 );
      float row = fract( tq.y );
      c = base * mix( 1.0, ( 0.82 + 0.28 * row ) * ( 0.9 + 0.2 * aHash2( floor( tq ) ) ), f );
      // Orta mesafe: hafif ton dalgası, seyrek açık kiremit yamaları, mahyaya doğru az koyulaşma (2026-11-13: lekeler
      // fazla bulundu, çatı bozuk renkli görünüyordu; yosun ve liken çok azaltıldı)
      float rb = aNoise( vAP * 0.3 + 5.0 );
      c *= 0.94 + 0.1 * rb;
      vec2 pc = floor( vec2( ( xFace ? vPL.z : vPL.x ) / 1.9, vPL.y / 1.3 ) );
      c *= 1.0 + 0.06 * step( 0.93, aHash2( pc + 7.0 ) );
      c *= 1.0 - 0.07 * smoothstep( vPS.y * 0.55, vPS.y, vPL.y ) + 0.04 * ( 1.0 - smoothstep( 0.0, 0.35, vPL.y ) );
      // Yosun (gölge yanlarda yeşil), liken benekleri (yakında)
      c = mix( c, c * vec3( 0.86, 0.92, 0.8 ), smoothstep( 0.72, 0.95, aNoise( vAP * 0.45 ) ) * 0.5 );
      float fl = aFade( vAP.xz, 0.3 );
      if ( fl > 0.01 ) c = mix( c, c * 1.12, step( 0.985, aHash( floor( vAP * 4.0 ) ) ) * 0.5 * fl );
      // Sıra kabartması: her kiremit sırasının üstü ışığa döner, altı gölgede kalır
      aBump.y += ( row - 0.5 ) * 0.7 * f;
    } else if ( s == 9 ) {
      // Katran keçe: koyu, şerit birleşimleri, hafif dalga
      c = base * ( 0.92 + 0.12 * aNoise( vAP * 0.4 ) );
      c *= 1.0 - 0.15 * aLine( xFace ? vPL.z : vPL.x, 0.95, 0.02 );
    } else if ( s == 10 ) {
      // Testere dişi çatı: dik yüz (kuzey) camlı, demir kayıtlı; yatık yüz ve dişin üçgen uçları keçe
      if ( abs( n.y ) < 0.7 && abs( n.x ) < 0.5 ) {
        float gq = aLine( vPL.x, 1.2, 0.04 ) + aLine( vPL.y, 1.4, 0.04 );
        win = vec4( 1.0 - clamp( gq, 0.0, 1.0 ), clamp( gq, 0.0, 1.0 ), floor( vPL.x / 6.0 ), 1.0 );
      } else {
        c = base * ( 0.92 + 0.12 * aNoise( vAP * 0.4 ) );
      }
    } else if ( s == 11 ) {
      // Cam cephe: kayıt ızgarası, cam
      float gq = max( aLine( uv.x, 1.5, 0.05 ), aLine( uv.y, 3.4, 0.12 ) );
      win = vec4( 1.0 - gq, gq, floor( uv.x / 1.5 ) + floor( uv.y / 3.4 ) * 31.0, 1.0 );
    } else if ( s == 12 ) {
      // Çim: alacalı, yer yer kuru lekeler
      c = base * ( 0.86 + 0.24 * aNoise( vAP * 0.25 ) ) * ( 0.95 + 0.08 * aNoise( vAP * 1.7 ) );
      c = mix( c, vec3( 0.42, 0.38, 0.2 ), smoothstep( 0.68, 0.9, aNoise( vAP * 0.11 + 5.0 ) ) * 0.25 );
      // Yakında: ot öbekleri ve seyrek kır çiçekleri
      float fgr = aFade( vAP.xz, 0.18 );
      if ( fgr > 0.01 ) {
        float gh = aHash( floor( vAP * vec3( 7.0, 1.0, 7.0 ) ) );
        c *= 1.0 + ( gh - 0.5 ) * 0.22 * fgr;
        c = mix( c, gh > 0.994 ? vec3( 0.85, 0.8, 0.35 ) : vec3( 0.86, 0.86, 0.8 ), step( 0.988, gh ) * 0.8 * fgr * smoothstep( 0.86, 0.95, n.y ) );
      }
    } else if ( s == 13 ) {
      // Kaldırım taşı: 0,6 m plakalar. Derzler ince ve uzakta söner (2026-11-17: koyu ve her mesafede keskin derzler
      // çizim programı ızgarası gibi duruyordu); plaka tonu, geniş aşınma ve kir lekeleri, kenarlara doğru koyulaşma
      float f = aFade( vPL.xz, 0.6 );
      vec2 pq = floor( vPL.xz / 0.6 );
      c = base * mix( 1.0, 0.9 + 0.16 * aHash2( pq ), f );
      c *= 1.0 - 0.14 * max( aLine( vPL.x, 0.6, 0.012 ), aLine( vPL.z, 0.6, 0.012 ) ) * aFade( vPL.xz, 0.25 );
      c *= 0.9 + 0.14 * aNoise( vAP * 0.12 + 4.0 );
      c = mix( c, c * vec3( 0.82, 0.8, 0.74 ), smoothstep( 0.6, 0.85, aNoise( vAP * 0.3 + 11.0 ) ) * 0.4 );
      c *= 1.0 - 0.1 * ( 1.0 - smoothstep( 0.0, 2.5, min( min( vPL.x, vPS.x - vPL.x ), min( vPL.z, vPS.z - vPL.z ) ) ) );
    } else if ( s == 14 ) {
      // Asfalt: koyu, büyük açık-koyu alanlar, dikdörtgen onarım yamaları (taze katran koyu, eski yama soluk), katranla
      // doldurulmuş çatlaklar, yakında agrega taneleri
      c = base * ( 0.88 + 0.2 * aNoise( vAP * 0.3 ) ) * ( 0.95 + 0.1 * aNoise( vAP * 2.5 ) );
      c *= 1.0 - 0.15 * smoothstep( 0.72, 0.8, aNoise( vAP * 0.07 + 2.0 ) );
      c *= 0.94 + 0.12 * aNoise( vAP * 0.015 + 9.0 );
      if ( !side ) {
        vec2 rc = vAP.xz / vec2( 7.0, 11.0 );
        vec2 rq = floor( rc );
        float rh = aHash2( rq + 41.0 );
        vec2 rf = abs( fract( rc ) - 0.5 );
        float repair = step( 0.86, rh ) * ( 1.0 - smoothstep( 0.3, 0.32, max( rf.x, rf.y ) ) );
        c *= 1.0 - repair * ( rh > 0.93 ? 0.22 : -0.08 );
        float fc = aFade( vAP.xz, 0.6 );
        if ( fc > 0.01 ) {
          float cr = abs( aNoise( vec3( vAP.xz * 0.45, 4.0 ) ) - 0.5 );
          c *= 1.0 - 0.28 * ( 1.0 - smoothstep( 0.0, 0.01 + fwidth( cr ), cr ) ) * smoothstep( 0.62, 0.78, aNoise( vAP * 0.05 + 6.0 ) ) * fc;
          float fg = aFade( vAP.xz, 0.12 );
          if ( fg > 0.01 ) c *= 1.0 + ( aHash( floor( vAP * 14.0 ) ) - 0.5 ) * 0.16 * fg;
        }
      }
    } else if ( s == 15 ) {
      // Pist betonu: 7,5 × 5 m plakalar, koyu derz dolgusu ve iki yanına taşan katran, plaka tonu, sonradan dökülmüş
      // açık ve katranla yamanmış koyu plakalar, köşeden kırık ve çatlak plakalar, yağ lekeleri, yakında benekli
      // yüzey; iniş bölgesinde lastik izleri, orta çizgi boyunca motor yağı, kenarlarda toprak
      float f = aFade( vPL.xz, 5.0 );
      vec2 pq = floor( vPL.xz / vec2( 7.5, 5.0 ) );
      float h1 = aHash2( pq );
      float h2 = aHash2( pq + 17.0 );
      c = base * ( 0.93 + 0.12 * h1 * f ) * ( 0.95 + 0.08 * aNoise( vAP * 0.2 ) );
      c *= 0.95 + 0.1 * aNoise( vAP * 0.012 + 3.0 );
      c *= mix( 1.0, h2 > 0.94 ? 1.06 : ( h2 < 0.04 ? 0.84 : 1.0 ), f );
      float joint = max( aLine( vPL.x, 7.5, 0.06 ), aLine( vPL.z, 5.0, 0.06 ) );
      float bleed = max( aLine( vPL.x, 7.5, 0.25 ), aLine( vPL.z, 5.0, 0.25 ) ) * smoothstep( 0.35, 0.75, aNoise( vAP * 1.1 ) );
      c *= 1.0 - 0.3 * joint - 0.12 * bleed * f;
      float fn = aFade( vPL.xz, 0.5 );
      if ( fn > 0.01 && !side ) {
        vec2 pf = fract( vPL.xz / vec2( 7.5, 5.0 ) ) * vec2( 7.5, 5.0 );
        // Kırık köşe: plakanın bir köşesinde üçgen koyu yama
        vec2 cq = vec2( h1 > 0.5 ? pf.x : 7.5 - pf.x, h2 > 0.5 ? pf.y : 5.0 - pf.y );
        float corner = step( 0.82, aHash2( pq + 5.0 ) ) * ( 1.0 - smoothstep( 1.1, 1.2, cq.x + cq.y ) );
        c *= 1.0 - 0.18 * corner * fn;
        // Çatlak: plaka içinde hafif kıvrımlı ince çizgi (az sayıda plakada)
        float cr = abs( aNoise( vec3( vPL.xz * 0.28, h1 * 13.0 ) ) - 0.5 );
        c *= 1.0 - 0.2 * ( 1.0 - smoothstep( 0.0, 0.006 + fwidth( cr ), cr ) ) * step( 0.9, h2 ) * fn;
        // Yağ lekesi
        float oil = smoothstep( 0.74, 0.92, aNoise( vec3( vPL.xz * vec2( 0.35, 0.6 ), 21.0 ) ) ) * step( 0.86, aHash2( pq + 9.0 ) );
        c = mix( c, c * vec3( 0.66, 0.66, 0.7 ), oil * 0.45 * fn );
        float fm = aFade( vPL.xz, 0.2 );
        if ( fm > 0.01 ) c *= 1.0 + ( aNoise( vAP * 5.0 ) - 0.5 ) * 0.1 * fm + ( aHash( floor( vAP * 16.0 ) ) - 0.5 ) * 0.08 * fm;
      }
      float mid = abs( vPL.x - vPS.x * 0.5 );
      float end = min( vPL.z, vPS.z - vPL.z );
      float tire = ( 1.0 - smoothstep( 6.0, 11.0, mid ) ) * smoothstep( 150.0, 300.0, end ) * ( 1.0 - smoothstep( 600.0, 1000.0, end ) );
      tire *= 0.5 + 0.5 * aNoise( vec3( vPL.x * 1.5, vPL.z * 0.02, 1.0 ) );
      c *= 1.0 - 0.45 * tire;
      // Uzun pistte (yalnız pistin kendisi): orta çizgi boyunca yağ izi, kenarlarda toprak ve çim lekesi
      if ( vPS.z > 500.0 ) {
        c *= 1.0 - 0.1 * ( 1.0 - smoothstep( 1.5, 5.0, mid ) ) * aNoise( vec3( vPL.x * 0.8, vPL.z * 0.05, 2.0 ) );
        float edge = 1.0 - smoothstep( 0.0, 4.0, min( vPL.x, vPS.x - vPL.x ) );
        c = mix( c, c * vec3( 0.84, 0.86, 0.74 ), edge * ( 0.4 + 0.4 * aNoise( vAP * 0.3 ) ) );
      }
    } else if ( s == 16 ) {
      // Kum torbası: kaydırmalı sıralar, şişkin torba gölgesi, çuval tonu
      vec2 sq = vec2( ( xFace ? vPL.z : vPL.x ) / 0.62 + 0.5 * floor( vPL.y / 0.17 ), vPL.y / 0.17 );
      if ( !side ) sq = vec2( vPL.x / 0.62 + 0.5 * floor( vPL.z / 0.34 ), vPL.z / 0.34 );
      float f = aFade( sq * vec2( 0.62, 0.17 ), 0.17 );
      vec2 sf = fract( sq ) - 0.5;
      float bulge = 1.0 - dot( sf * vec2( 1.2, 2.0 ), sf * vec2( 1.2, 2.0 ) );
      c = base * mix( 1.0, ( 0.7 + 0.35 * bulge ) * ( 0.9 + 0.2 * aHash2( floor( sq ) ) ), f );
    } else if ( s == 17 ) {
      // Boyalı metal: hafif dalga, kenar ve köşelerde aşınma, perçin sırası
      c = base * ( 0.93 + 0.1 * aNoise( vAP * 1.2 ) );
      float edge = 1.0 - smoothstep( 0.0, 0.08, min( min( vPL.x, vPS.x - vPL.x ), min( vPL.y, vPS.y - vPL.y ) ) );
      c = mix( c, c * 1.35 + 0.03, edge * smoothstep( 0.55, 0.8, aNoise( vAP * 6.0 ) ) * 0.5 );
    } else if ( s == 18 ) {
      // Ahşap kaplama: 0,2 m tahtalar, aralık gölgesi, damar, yıpranma
      float f = aFade( vec2( vPL.y ), 0.2 );
      float plank = floor( vPL.y / 0.2 );
      c = base * mix( 1.0, ( 0.85 + 0.25 * aHash2( vec2( plank, 3.0 ) ) ) * ( 0.94 + 0.1 * aNoise( vec3( uv.x * 4.0, plank, 1.0 ) ) ), f );
      c *= 1.0 - 0.35 * aLine( vPL.y, 0.2, 0.008 );
      // Hava almış tahta: grileşen lekeler; tahta aralarında kabartma
      c = mix( c, vec3( dot( c, vec3( 0.33 ) ) ) * 1.15, smoothstep( 0.45, 0.8, aNoise( vAP * 0.7 + 2.0 ) ) * 0.4 );
      aBump.y += ( fract( vPL.y / 0.2 ) - 0.5 ) * 0.35 * f;
    } else if ( s == 19 ) {
      // Su (çeşme, havuz): koyu, gök yansıması aşağıda
      c = base * 0.55;
      win = vec4( 0.6, 0.0, 0.0, 0.0 );
    } else if ( s == 20 ) {
      // Toprak ve pasa: taşlı, alacalı
      c = base * ( 0.8 + 0.3 * aNoise( vAP * 0.4 ) ) * ( 0.92 + 0.14 * aNoise( vAP * 3.0 ) );
    } else if ( s == 23 ) {
      // Kanvas (çadır hangar): 1,2 m'lik dikişli enler, 4 m'de bir çerçeve kemeri arasında sarkma gölgesi, yağmur
      // akıntısı, dipte çamur
      float cc = abs( n.z ) > abs( n.x ) ? vPL.x : vPL.z;
      c = base * ( 0.92 + 0.1 * aNoise( vAP * 0.5 ) ) * ( 0.96 + 0.06 * aNoise( vAP * 2.7 ) );
      float fs = aFade( vec2( cc ), 1.2 );
      c *= 1.0 - 0.05 * aLine( cc, 1.2, 0.015 ) * fs;
      c *= 0.92 + 0.08 * ( 0.5 - 0.5 * cos( 6.2832 * cc / 4.0 ) );
      float st = smoothstep( 0.6, 0.85, aNoise( vec3( cc * 1.7, vAP.y * 0.15, 5.0 ) ) );
      c *= 1.0 - 0.12 * st;
      if ( side ) c = mix( c, c * vec3( 0.7, 0.66, 0.58 ), 1.0 - smoothstep( 0.0, 1.0, vPL.y ) );
    } else if ( s == 24 ) {
      // Delikli çelik plaka (Marston): 0,38 m enli, 3 m boylu kaydırmalı planklar, plankta iki sıra delik (altından
      // toprak ve çim görünür), plank kenarı çizgisi, yer yer pas; uzakta delikler ortalama renge karışır
      float px = vPL.x / 0.38;
      vec2 q = vec2( floor( px ), floor( vPL.z / 3.05 + 0.5 * floor( px ) ) );
      c = base * ( 0.9 + 0.16 * aHash2( q ) ) * ( 0.94 + 0.1 * aNoise( vAP * 0.3 ) );
      c = mix( c, vec3( 0.34, 0.22, 0.13 ), smoothstep( 0.6, 0.85, aNoise( vAP * 0.9 + 4.0 ) ) * 0.4 );
      c *= 1.0 - 0.25 * aLine( vPL.x, 0.38, 0.012 ) * aFade( vec2( vPL.x ), 0.38 );
      vec3 soil = vec3( 0.25, 0.27, 0.15 ) * ( 0.8 + 0.4 * aNoise( vAP * 1.5 ) );
      float fh = aFade( vPL.xz, 0.15 );
      float hx = abs( fract( fract( px ) * 2.0 ) - 0.5 ) * 0.19;
      float hz = abs( fract( vPL.z / 0.15 ) - 0.5 ) * 0.15;
      float hole = 1.0 - smoothstep( 0.04, 0.05, length( vec2( hx, hz ) ) );
      c = mix( c, soil, mix( 0.22, hole * 0.9, fh ) );
    } else if ( s == 25 ) {
      // Ev: sıva, panjurlu pencereler (panjur rengi eve göre: yeşil, kahve, gri mavi ya da yok), taş kaide
      c = base * ( 0.93 + 0.1 * aNoise( vAP * 0.6 ) ) * ( 0.97 + 0.05 * aNoise( vAP * 3.1 ) );
      if ( side ) {
        c = aPlinth( c, uv );
        win = aWindows( uv, faceW, faceH, 2.6, 1.05, 1.35, 1.0, 2.9, 0.9 );
        wq = vec4( 2.6, 1.05, 1.35, 1.0 );
        wr = vec2( 2.9, 0.9 );
        float sh = aShutter( uv, faceW, faceH, 2.6, 1.05, 1.35, 1.0, 2.9, 0.9 );
        float hs = aHash( vec3( floor( vAPw.xz / 24.0 ), 3.0 ) );
        vec3 sc = hs < 0.4 ? vec3( 0.2, 0.3, 0.2 ) : hs < 0.7 ? vec3( 0.33, 0.22, 0.14 ) : vec3( 0.3, 0.36, 0.42 );
        sc *= 1.0 - 0.3 * aLine( uv.y, 0.11, 0.018 ) * aFade( vec2( uv.y ), 0.11 );
        c = mix( c, sc, sh * step( hs, 0.86 ) );
      }
    } else if ( s == 26 ) {
      // Tuğla ev: kaydırmalı sıralar, harç derzi; beyaz çerçeveli ev pencereleri, taş kaide
      vec2 bq = vec2( uv.x / 0.23 + 0.5 * floor( uv.y / 0.077 ), uv.y / 0.077 );
      float f = aFade( bq * vec2( 0.23, 0.077 ), 0.077 );
      vec2 bf = fract( bq );
      float mortar = max( 1.0 - smoothstep( 0.0, 0.08, bf.y ), 1.0 - smoothstep( 0.0, 0.04, min( bf.x, 1.0 - bf.x ) ) );
      c = mix( base, mix( base * ( 0.86 + 0.26 * aHash2( floor( bq ) ) ), vec3( 0.6, 0.57, 0.52 ), mortar * 0.7 ), f );
      c *= 0.94 + 0.08 * aNoise( vAP * 0.35 );
      if ( side ) {
        c = aPlinth( c, uv );
        win = aWindows( uv, faceW, faceH, 2.6, 1.05, 1.4, 1.0, 2.9, 0.9 );
        wq = vec4( 2.6, 1.05, 1.4, 1.0 );
        wr = vec2( 2.9, 0.9 );
      }
    } else if ( s == 27 ) {
      // Fachwerk: krem sıva dolgu; pencere kenarlarında ve aralarda koyu meşe dikmeler, kat ve denizlik kuşakları,
      // denizlik altında çapraz payandalar; uzakta ortalama renge söner
      c = base * ( 0.94 + 0.08 * aNoise( vAP * 0.7 ) );
      if ( side ) {
        vec3 wood = vec3( 0.21, 0.14, 0.09 ) * ( 0.85 + 0.25 * aNoise( vAP * 2.0 ) );
        float sx = 2.2;
        float cols = floor( max( faceW - 1.4, 0.0 ) / sx );
        float px = uv.x - ( faceW - cols * sx ) * 0.5;
        float f = aFade( uv, 0.5 );
        float awx = max( fwidth( uv.x ), 0.004 ) * 1.5;
        float awy = max( fwidth( uv.y ), 0.004 ) * 1.5;
        float post = 1.0 - smoothstep( 0.1, 0.1 + awx, abs( fract( px / 1.1 + 0.5 ) - 0.5 ) * 1.1 );
        post = max( post, 1.0 - smoothstep( 0.16, 0.16 + awx, min( uv.x, faceW - uv.x ) ) );
        float fy = mod( uv.y, 2.8 );
        float rail = max( 1.0 - smoothstep( 0.11, 0.11 + awy, min( fy, 2.8 - fy ) ), 1.0 - smoothstep( 0.06, 0.06 + awy, abs( fy - 1.0 ) ) );
        float lx = fract( px / 1.1 );
        float ly = fy / 1.0;
        float dir = mod( floor( px / 1.1 ), 2.0 ) < 1.0 ? lx : 1.0 - lx;
        float brace = ( 1.0 - smoothstep( 0.07, 0.07 + awx * 2.0, abs( ly - dir ) ) ) * step( fy, 1.0 );
        float t = clamp( max( max( post, rail ), brace ), 0.0, 1.0 );
        c = mix( mix( c, wood, 0.24 ), mix( c, wood, t ), f );
        win = aWindows( uv, faceW, faceH, sx, 0.9, 1.2, 1.2, 2.8, 0.7 );
        wq = vec4( sx, 0.9, 1.2, 1.2 );
        wr = vec2( 2.8, 0.7 );
      }
    } else if ( s == 28 ) {
      // Kesme taş: 1,2 × 0,45 m bloklar, ince derz, blok tonu, yağmur izi; zemin katta derin yatay derzler (rustika);
      // yüksek pencereler
      vec2 bq = vec2( uv.x / 1.2 + 0.5 * floor( uv.y / 0.45 ), uv.y / 0.45 );
      float f = aFade( uv, 0.45 );
      vec2 bf = fract( bq );
      float joint = max( 1.0 - smoothstep( 0.0, 0.05, min( bf.y, 1.0 - bf.y ) ), 1.0 - smoothstep( 0.0, 0.02, min( bf.x, 1.0 - bf.x ) ) );
      c = base * mix( 1.0, ( 0.93 + 0.1 * aHash2( floor( bq ) ) ) * ( 1.0 - 0.18 * joint ), f );
      c *= 0.94 + 0.09 * aNoise( vAP * 0.3 );
      if ( side ) {
        if ( vPL.y < 4.4 ) c *= 1.0 - 0.3 * aLine( vPL.y, 0.55, 0.05 ) * aFade( vec2( vPL.y ), 0.55 );
        float streak = aNoise( vec3( uv.x * 1.6, vAP.y * 0.06, 9.0 ) );
        c *= 1.0 - 0.1 * smoothstep( 0.55, 0.9, streak ) * smoothstep( faceH - 6.0, faceH, vPL.y + streak * 3.0 );
        win = aWindows( uv, faceW, faceH, 3.0, 1.4, 2.2, 1.4, 3.6, 1.5 );
        wq = vec4( 3.0, 1.4, 2.2, 1.4 );
        wr = vec2( 3.6, 1.5 );
      }
    } else if ( s == 30 ) {
      if ( base.r > base.g ) {
        // Gövde: dikey kabuk çatlakları
        c = base * ( 0.8 + 0.3 * aNoise( vec3( vAP.x * 6.0, vAP.y * 0.8, vAP.z * 6.0 ) ) );
      } else {
        // Taç: iri yaprak öbekleri (ışık ve gölge benekleri), ince yaprak dokusu, içe doğru koyulaşma; öbek kabartması
        // ışığı kırar (düz boyalı top gibi durmaz)
        float lb = aNoise( vAP * 0.9 );
        float lf = aNoise( vAP * 3.3 + 2.0 );
        c = base * ( 0.72 + 0.42 * lb ) * ( 0.88 + 0.22 * lf );
        c = mix( c, c * vec3( 0.92, 0.98, 0.78 ), smoothstep( 0.55, 0.85, aNoise( vAP * 0.35 + 9.0 ) ) * 0.5 );
        float fl = aFade( vAP.xz, 0.4 );
        vec3 q = vAP * 1.6;
        aBump += ( vec3( aNoise( q ), aNoise( q + 5.1 ), aNoise( q + 9.7 ) ) - 0.5 ) * ( 0.5 + 0.4 * fl );
        float lum = dot( c, vec3( 0.299, 0.587, 0.114 ) );
        c = mix( vec3( lum ), c, 0.85 );
      }
    } else if ( s == 31 ) {
      // Çiçek öbeği: koyu yeşil yaprak zemini, üstünde ve yanların üst yarısında köşe rengindeki çiçek benekleri
      // (8 cm'lik hücreler, renk tonu hücre başına); uzakta yaprak ve çiçeğin karışık tonu. Kabartma ışığı kırar
      vec3 green = vec3( 0.2, 0.31, 0.14 ) * ( 0.7 + 0.5 * aNoise( vAP * 4.0 ) );
      vec3 cell = floor( vAP * 12.0 );
      float hb = aHash( cell );
      float fl = aFade( vAP.xz, 0.08 );
      float bloom = step( 0.55, hb ) * ( side ? smoothstep( 0.25, 0.85, vPL.y / max( vPS.y, 0.01 ) ) : 1.0 );
      vec3 petal = base * ( 0.8 + 0.35 * aHash( cell + 3.0 ) );
      c = mix( mix( green, base, side ? 0.2 : 0.4 ), mix( green, petal, bloom ), fl );
      vec3 q = vAP * 9.0;
      aBump += ( vec3( aNoise( q ), aNoise( q + 3.3 ), aNoise( q + 7.1 ) ) - 0.5 ) * 0.6 * fl;
    } else if ( s == 29 ) {
      // Kasaba evi: sıva, her katta silme, pencerelerin çevresinde açık söve; zemin kat (vitrin katı) biraz koyu
      c = base * ( 0.93 + 0.1 * aNoise( vAP * 0.6 ) ) * ( 0.97 + 0.05 * aNoise( vAP * 3.1 ) );
      if ( side ) {
        vec3 light = base * 1.12 + 0.04;
        float fy = vPL.y - 4.2;
        if ( fy > -0.4 ) c = mix( c, light, aLine( fy + 0.1, 3.2, 0.1 ) );
        else c *= 0.9;
        win = aWindows( uv, faceW, faceH, 2.3, 1.15, 1.7, 4.9, 3.2, 0.8 );
        wq = vec4( 2.3, 1.15, 1.7, 4.9 );
        wr = vec2( 3.2, 0.8 );
        vec4 sv = aWindows( uv, faceW, faceH, 2.3, 1.5, 2.05, 4.725, 3.2, 0.8 );
        c = mix( c, light, sv.w * ( 1.0 - win.w ) );
      }
    }

    vec3 wl = vec3( 0.0, 0.0, -1.0 );
    if ( wallSurf && side && s != 5 && s != 6 ) {
      c = aWeather( c, uv, faceW, faceH );
      // Yakında: sıva ve tuğla pürüzü (ışıkla oynar), ince çatlaklar
      float fr = aFade( uv, 0.22 );
      if ( fr > 0.01 ) {
        vec3 q = vAP * 6.0;
        aBump += ( vec3( aNoise( q ), aNoise( q + 7.3 ), aNoise( q + 13.7 ) ) - 0.5 ) * 0.28 * fr;
        float cr = abs( aNoise( vec3( uv * 0.55, vAP.z * 0.3 ) ) - 0.5 );
        c *= 1.0 - 0.22 * ( 1.0 - smoothstep( 0.0, 0.006 + fwidth( cr ), cr ) ) * smoothstep( 0.6, 0.8, aNoise( vAP * 0.17 + 8.0 ) ) * fr;
      }
      if ( wq.x > 0.0 ) {
        wl = aWinAt( uv, faceW, faceH, wq.x, wq.z, wq.w, wr.x, wr.y );
        float fw2 = aFade( uv, 0.5 );
        if ( wl.z >= 0.0 && fw2 > 0.01 ) {
          float ax = abs( wl.x );
          float hx = wq.y * 0.5;
          float hy = wq.z * 0.5;
          float aa = max( fwidth( uv.x ), 0.01 );
          float inX = 1.0 - smoothstep( hx + 0.16 - aa, hx + 0.16 + aa, ax );
          // Denizlik altında yağmur izi, denizlik (açık taş), bazı ev pencerelerinde çiçeklik
          float below = inX * ( 1.0 - smoothstep( -hy - 0.22, -hy - 0.2, wl.y ) ) * smoothstep( -hy - 1.0, -hy - 0.2, wl.y );
          c *= 1.0 - 0.3 * below * below * fw2;
          float sill = inX * smoothstep( -hy - 0.2 - aa, -hy - 0.2 + aa, wl.y ) * ( 1.0 - smoothstep( -hy - 0.07 - aa, -hy - 0.07 + aa, wl.y ) );
          c = mix( c, vec3( 0.76, 0.74, 0.68 ) * ( 0.9 + 0.1 * aNoise( vAP * 2.0 ) ), sill * fw2 );
          if ( s == 25 || s == 27 || s == 26 ) {
            float hb = aHash( vec3( wl.z, 9.0, floor( vAPw.x / 20.0 ) + floor( vAPw.z / 20.0 ) ) );
            float box = ( 1.0 - smoothstep( hx - aa, hx + aa, ax ) ) * smoothstep( -hy - 0.36, -hy - 0.34, wl.y ) * ( 1.0 - smoothstep( -hy - 0.04, -hy - 0.02, wl.y ) ) * step( 0.62, hb );
            vec3 fc = hb > 0.86 ? vec3( 0.8, 0.22, 0.2 ) : hb > 0.74 ? vec3( 0.86, 0.7, 0.24 ) : vec3( 0.82, 0.42, 0.56 );
            vec3 fl = mix( vec3( 0.2, 0.34, 0.15 ), fc, step( 0.5, aHash2( floor( uv * 11.0 ) ) ) * step( -hy - 0.22, wl.y ) );
            c = mix( c, fl, box * fw2 );
          }
          // Lento: pencerenin üstünde ince gölge
          float lin = inX * smoothstep( hy + 0.08, hy + 0.1, wl.y ) * ( 1.0 - smoothstep( hy + 0.16, hy + 0.3, wl.y ) );
          c *= 1.0 - 0.14 * lin * fw2;
        }
      }
    }

    // Pencereler: çerçeve beyaz-gri, cam göğü yansıtır; gece bir kısmı yanar
    if ( win.x > 0.0 || win.y > 0.0 ) {
      // Çerçeve: sanayi pencerelerinde, testere dişi çatıda ve cam cephede koyu çelik; evde beyaz boyalı ahşap
      vec3 frameCol = s == 2 || s == 10 || s == 11 || s == 6 ? vec3( 0.06, 0.065, 0.07 ) : vec3( 0.72, 0.7, 0.66 );
      c = mix( c, frameCol, win.y );
      if ( win.x > 0.0 ) {
        vec3 vdir = normalize( vAPw - cameraPosition );
        vec3 wn = normalize( vAWN ) * ( gl_FrontFacing ? 1.0 : -1.0 );
        vec3 r = reflect( vdir, wn );
        float fres = 0.25 + 0.75 * pow( 1.0 - abs( dot( vdir, wn ) ), 3.0 );
        vec3 sky = atmoSky( normalize( vec3( r.x, abs( r.y ), r.z ) ) );
        vec3 inner = vec3( 0.05, 0.06, 0.07 ) + 0.04 * aHash( vec3( win.z, 1.0, 2.0 ) );
        if ( wl.z >= 0.0 ) {
          // Perde: pencerelerin çoğunda iki yanda toplanmış kumaş (krem ya da kiremit rengi), bir kısmında tül; üstte
          // pervaz gölgesi (cam içeride kalır)
          float hc = aHash( vec3( wl.z, 5.0, floor( vAPw.x / 30.0 ) + floor( vAPw.z / 30.0 ) ) );
          float cur = smoothstep( wq.y * 0.2, wq.y * 0.3, abs( wl.x ) ) * step( 0.3, hc );
          vec3 cc = hc > 0.8 ? vec3( 0.5, 0.36, 0.3 ) : vec3( 0.7, 0.68, 0.62 );
          inner = mix( inner, cc * ( 0.78 + 0.22 * cos( wl.x * 42.0 ) ), cur * 0.85 );
          inner = mix( inner, vec3( 0.5, 0.5, 0.48 ), step( hc, 0.3 ) * step( 0.12, hc ) * 0.45 );
          inner *= 1.0 - 0.55 * smoothstep( wq.z * 0.5 - 0.3, wq.z * 0.5, wl.y );
        }
        vec3 glass = mix( inner, sky * 0.85, fres * glassOk );
        c = mix( c, glass, win.x );
        // Gece ışığı: pencerelerin bir kısmı sıcak sarı (karartma: seyrek). Çeşme ve havuz suyu (s 19) cam gibi yansıtır ama yanmaz:
        // suyun bir kısmı gece sarı parlıyordu (2026-12-16)
        float lit = s == 19 ? 0.0 : step( 0.72, aHash( vec3( win.z, floor( vAP.x / 50.0 ), floor( vAP.z / 50.0 ) ) ) ) * glassOk;
        aEmit = vec3( 1.0, 0.72, 0.4 ) * 0.9 * lit * archNight * archLit * win.x;
      }
    }
    // Yıpranma (2026-11-17; üçgen maliyeti yok): yere değen duvarın dibinde nem ve sıçrama kiri (1,4 m'ye doğru söner),
    // duvarın üst kenarından (saçak, pencere denizliği gibi) aşağı inen düzensiz yağmur izleri, dikey köşelerde hafif
    // gölgelenme. Geniş çatılarda büyük ölçekli ton ve leke oynaması (yosun, solma): düz renkli büyük çatılar canlanır
    if ( side && ( wallSurf || s == 7 || s == 18 || s == 21 ) ) {
      float baseY = vAP.y - vPL.y;
      if ( baseY < 0.8 ) {
        float g = 1.0 - smoothstep( 0.0, 1.4, vPL.y + 0.25 * aNoise( vec3( uv.x * 1.3, 0.0, baseY ) ) );
        c *= 1.0 - 0.38 * g;
        c = mix( c, vec3( 0.32, 0.29, 0.24 ) * dot( c, vec3( 0.33 ) ) * 2.2, 0.18 * g );
      }
      float streak = pow( aNoise( vec3( uv.x * 2.1, 3.0, floor( vAP.x * 0.05 ) + floor( vAP.z * 0.05 ) ) ), 3.0 );
      float fromTop = 1.0 - smoothstep( 0.0, 3.5 + 2.0 * streak, faceH - vPL.y );
      c *= 1.0 - 0.32 * streak * fromTop;
      float edge = min( uv.x, faceW - uv.x );
      c *= mix( 0.85, 1.0, smoothstep( 0.0, 0.9, edge ) );
    } else if ( !side && ( s == 7 || s == 8 || s == 9 || s == 10 || s == 18 ) ) {
      float blot = aNoise( vAP * 0.07 ) * 0.65 + aNoise( vAP * 0.23 ) * 0.35;
      c *= 0.84 + 0.3 * blot;
      if ( s == 8 ) c = mix( c, vec3( 0.28, 0.33, 0.2 ), 0.22 * smoothstep( 0.62, 0.85, aNoise( vAP * 0.15 + 7.0 ) ) );
    }
    // Kenarlar (2026-11-17): kutu kenarı ışığı yakalar ve boyası aşınır (ince açık şerit), köşenin dibi koyulaşır; yalnız
    // yakında (piksel ölçüsüne göre söner). Kesin çizgili "oyuncak" kutu görünümünü kırar. Çim, su, ağaç ve camda yok
    bool solid = s >= 1 && s != 12 && s != 19 && s < 30 && win.x < 0.5;
    if ( solid ) {
      vec3 ed = min( vPL, vPS - vPL );
      float eh = side ? min( ed.y, xFace ? ed.z : ed.x ) : min( ed.x, ed.z );
      float fe = aFade( side ? uv : vPL.xz, 0.12 );
      float lip = 1.0 - smoothstep( 0.0, 0.05, eh );
      c *= 1.0 + 0.12 * lip * fe * ( 0.6 + 0.4 * aNoise( vAP * 5.0 ) );
      // Renk: doygunluk biraz düşük (parlak, oyuncak renkler yerine yaşlanmış malzeme)
      float lum = dot( c, vec3( 0.299, 0.587, 0.114 ) );
      c = mix( vec3( lum ), c, 0.86 );
    }
    // Kış görünümü: yüzeye göre kar (aşağıdaki ARCH_SNOW)
    if ( snowOn > 0.0 && archSnow > 0.0 && !roofed && s != 11 && s != 19 && win.x < 0.5 ) {
      ${ARCH_SNOW}
    }
    diffuseColor.rgb = aBurn( c );
  }
`;
/** COLOR'ın son satırı: ıslaklık (wet.ts) bundan önce girer. */
const ARCH_END = '    diffuseColor.rgb = aBurn( c );\n';

/**
 * Kar parçası olan yapı ağının güneş gölgesi malzemesi: kar üçgenleri (yüzey ≥ 32: set, yığın, çatı karı, sarkıt) gölge haritasına
 * girmez. Alçak kış güneşinde setin ve yığının yere düşen uzun gölgesinin kenarı haritanın pikselleriyle 0,4 m'lik basamaklar
 * yapıyor, uzaktan sıkıştırılmış resim gibi duruyordu (2026-12-18; boyalı zeminin gölgesine de girmez: groundShadow.ts). Biçimleri
 * kendi ışıkları ve dipteki koyulukla okunur; yapıların gölgesi karın üstüne düşmeye devam eder.
 */
let snowDepth: THREE.MeshDepthMaterial | null = null;
function snowDepthMaterial(): THREE.MeshDepthMaterial {
  if (snowDepth) return snowDepth;
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  m.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float surf;')
      .replace('#include <clipping_planes_vertex>', '#include <clipping_planes_vertex>\nif ( surf > 31.5 ) gl_Position = vec4( 0.0, 0.0, 2.0, 1.0 );');
  };
  m.customProgramCacheKey = () => 'archSnowDepth';
  return (snowDepth = m);
}

/**
 * Topu ve mevzisini aydınlatan namlu alevi (effects.ts MuzzleFlashes yazar): son güçlü atışın yeri, yarıçapı ve gücü. Tek ışık:
 * gerçek nokta ışığı eklemek bütün gölgelendiricileri yeniden derletir. Işık sönükken maliyeti yok.
 */
export const muzzleGlow = {
  muzzlePos: { value: new THREE.Vector4(0, -1e4, 0, 1) },
  muzzleLight: { value: 0 },
};
/** Alevin dünya noktasına (p, normal n) düşen ışığı; güneşin yanında hafif, gece belirgin. */
const MUZZLE_GLSL = `uniform vec4 muzzlePos;
uniform float muzzleLight;
vec3 muzzleLit( vec3 p, vec3 n ) {
  vec3 d = muzzlePos.xyz - p;
  float r = dot( d, d ) / ( muzzlePos.w * muzzlePos.w );
  return vec3( 1.0, 0.42, 0.12 ) * ( muzzleLight * 2.2 * ( 0.12 + 0.88 * max( dot( n, normalize( d ) ), 0.0 ) ) / ( 1.0 + 4.0 * r ) * ( 1.0 - smoothstep( 1.5, 6.0, r ) ) );
}`;

/**
 * Yapı malzemesi (yapı başına bir tane: hasar ve inşaat saydamlığı yapıya özgü). Köşe rengi temel ton; yüzey türü,
 * parça içi konum ve parça boyu köşe özniteliklerinde (ArchBatch). snow: kış haritasında kar payı (gezen araçta az; hangar
 * vitrininde 0: kapalı yer).
 */
/**
 * Sade çizim (glGuard.ts 2. düzey): yalnız köşe rengi, üst yüzlerde kar, hasarda karartma. Asıl gölgelendirici (pencere, tuğla,
 * leke, boyalı gölge) en uzun olanı; ekran kartı çöken telefonda derlenmez.
 */
function plainArch(shader: THREE.WebGLProgramParametersWithUniforms, rising: boolean): void {
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nattribute float surf;\nvarying vec4 vAS;\nvarying float vAY;')
    .replace('#include <begin_vertex>', `#include <begin_vertex>
      vAS = vec4( ( modelMatrix * vec4( objectNormal, 0.0 ) ).xyz, surf );
      vAY = position.y;`);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying vec4 vAS;\nvarying float vAY;\nuniform float archDamage;\nuniform float archSnow;\nuniform float archCut;\nuniform float snowOn;')
    .replace('#include <clipping_planes_fragment>', rising ? 'if ( vCloudW.y > archCut ) discard;' : '')
    .replace('#include <color_fragment>', `#include <color_fragment>
      diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.045, 0.04, 0.036 ), archDamage * 0.6 );
      if ( snowOn > 0.0 && archSnow > 0.0 ) {
        // Yerde yalnız çimler ve tarhlar karlı (yollar ve pistler açık), yüksekte bütün üst yüzler
        float low = smoothstep( 1.02, 1.2, diffuseColor.g / max( max( diffuseColor.r, diffuseColor.b ), 0.001 ) );
        float k = vAS.w > 31.5 ? 1.0 : smoothstep( 0.55, 0.85, normalize( vAS.xyz ).y ) * max( smoothstep( 1.6, 2.6, vAY ), low ) * 0.92 * archSnow;
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.66, 0.69, 0.75 ), k );
      }`);
}

export function archMaterial(snow = 1): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: false });
  const own = { archDamage: { value: 0 }, archLit: { value: 1 }, archSnow: { value: snow }, archCut: { value: 0 } };
  m.userData.arch = own;
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    // En yalını: three.js'in kendi gölgelendiricisi
    if (glBare('structGroup')) return;
    linkCloudShadow(shader);
    if (glPlain()) {
      Object.assign(shader.uniforms, own, snowU);
      return plainArch(shader, !!m.userData.archRising);
    }
    Object.assign(shader.uniforms, archU, noiseU, own, snowU, muzzleGlow, { gBakeAux: bakeU.gBakeAux, gBakeRect: bakeU.gBakeRect, gBakeP: bakeU.gBakeP, gBakeQ: bakeU.gBakeQ });
    // Yağmurda ıslak sürüm (wet.ts)
    const wet = wetLevel();
    if (wet) Object.assign(shader.uniforms, wetU);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float surf;\nattribute vec3 pl;\nattribute vec3 ps;\nattribute vec3 pn;\nvarying float vSurf;\nvarying vec3 vPL;\nvarying vec3 vPS;\nvarying vec3 vAN;\nvarying vec3 vAP;\nvarying vec3 vAPw;\nvarying vec3 vAWN;\nuniform float snowOn;\nuniform float archSnow;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vSurf = surf; vPL = pl; vPS = ps; vAN = pn; vAP = position;
        #ifdef USE_INSTANCING
          vAPw = ( modelMatrix * instanceMatrix * vec4( position, 1.0 ) ).xyz;
          vAWN = ( modelMatrix * instanceMatrix * vec4( objectNormal, 0.0 ) ).xyz;
        #else
          vAPw = ( modelMatrix * vec4( position, 1.0 ) ).xyz;
          vAWN = ( modelMatrix * vec4( objectNormal, 0.0 ) ).xyz;
        #endif`)
      // Kışın yerdeki levhanın (pist, taksi yolu, apron: 1 m kalın) yan yüzü karla dolu düz yer gibi çizilir (ARCH_SNOW): güneş
      // gölgesini de üst kenarından sorar. Dik yüz kendi levhasının gölgesinde kalıp gölge haritasının pikselleriyle testere dişi
      // gibi kırık düşüyordu (setin önünde tırtıklı şerit)
      .replace('#include <shadowmap_vertex>', `#include <shadowmap_vertex>
        #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
          float sBy = position.y - pl.y;
          if ( snowOn > 0.0 && archSnow > 0.0 && surf < 29.5 && abs( objectNormal.y ) < 0.5 && sBy < 0.7
            && ( ps.y < 0.32 && sBy + ps.y < 0.75 || sBy + ps.y < 1.35 && max( ps.x, ps.z ) > 3.0 && ( ps.y < 0.5 || min( ps.x, ps.z ) > 1.0 ) ) )
            vDirectionalShadowCoord[ 0 ] = directionalShadowMatrix[ 0 ] * ( worldPosition + vec4( 0.0, ps.y - pl.y + 0.02, 0.0, 0.0 )
              + vec4( shadowWorldNormal * directionalLightShadows[ 0 ].shadowNormalBias, 0.0 ) );
        #endif`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${snowQDefine(m)}\n${PARS}\n${WINDOWS}\nvarying vec3 vAPw;\nvarying vec3 vAWN;\nuniform float archCut;\n${MUZZLE_GLSL}\n${SNOW_PARS}\n${BAKE_SUN_GLSL}`)
      // İnşaat: kesme yüksekliğinin üstü çizilmez (setArchCut)
      .replace('#include <clipping_planes_fragment>', m.userData.archRising ? 'if ( vAPw.y > archCut ) discard;' : '')
      .replace('#include <color_fragment>', `#include <color_fragment>\n${wet ? ARCH_WET_VARS + COLOR.replace(ARCH_END, () => archWet() + ARCH_END) : COLOR}`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += aEmit;\nif ( muzzleLight > 0.0 ) totalEmissiveRadiance += diffuseColor.rgb * muzzleLit( vAPw, normalize( vAWN ) );')
      // Pist, apron, avlu: yapıların ve ağaçların gölgesi altındaki boyalı zeminden okunur (groundShadow.ts). Yerdeki kar
      // parçası (yığın, set) her yüzüyle okur; yüksekteki noktası gölgenin yerde düştüğü yerden (güneşin karşı yanı)
      .replace('#include <lights_fragment_end>', [
        '#include <lights_fragment_end>',
        'vec2 aDw = fwidth( vAPw.xz );',
        'bool aPile = vSurf > 31.5;',
        wet ? wetSun('vAPw - cameraPosition', 'wtNn', 'wtA') : '',
        'if ( vPS.y < 1.6 && ( vAWN.y > 0.9 || aPile ) && abs( vAP.y ) < 1.8 )',
        '  reflectedLight.directDiffuse *= gBakeSun( aPile ? vAPw.xz - snowSun.xz * ( max( vAP.y, 0.0 ) / max( snowSun.y, 0.25 ) ) : vAPw.xz, aDw );',
        // Kar parçası gökyüzünü yönüne göre görür (dik yüz yarısını): setin ve yığının biçimi gölgesiz kalitede de seçilsin
        'if ( aPile ) reflectedLight.indirectDiffuse *= 0.6 + 0.4 * max( normalize( vAWN ).y * ( gl_FrontFacing ? 1.0 : -1.0 ), 0.0 );',
        // Kar: gölgedeki kar gökyüzünün mavisini alır, güneşte hafif sıcak; Yüksek'te yakında pırıltı
        'if ( aSnow > 0.0 ) snowLight( reflectedLight, aSnow, snowGlint( vec3( aRp.x, vAPw.y, aRp.y ), normalize( vAWN * ( gl_FrontFacing ? 1.0 : -1.0 ) + aBump ), aFoot ) );',
      ].join('\n'))
      // Karın ışığı içinde saçılır: gölge sınırı yumuşak (kar parçasında daha çok)
      .replace('#include <normal_fragment_maps>', [
        '#include <normal_fragment_maps>',
        'normal = normalize( normal + ( viewMatrix * vec4( aBump, 0.0 ) ).xyz );',
        'if ( aSnow > 0.0 ) normal = snowWrap( normal, 0.14 * aSnow );',
        wet ? 'vec3 wtNn = normalize( wtN + ( wtN.y > 0.45 ? vec3( - wtS.x, 0.0, - wtS.y ) : aBump ) );' : '',
      ].join('\n'));
    if (wet) {
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>\n${wetPars('aNoise')}`)
        .replace('#include <aomap_fragment>', `#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= wtV;\nif ( wtA.x + wtA.y > 0.0 ) ${wetLook('( vAPw - cameraPosition )', 'wtNn', 'wtA', 'wtLow > 0.5')}`);
    }
  };
  wetMark(m);
  m.customProgramCacheKey = () => (m.userData.archRising ? 'archRising' : 'arch') + (glBare('structGroup') ? 'B' : glPlain() ? 'P' : snowU.snowQ.value);
  return m;
}

/**
 * Blender'da dokulanmış yapı parçası (uçaksavar topları, gunSkins.ts): boya, normal ve ortam gölgesi dokudan; sis, bulut
 * gölgesi ve hasar lekesi yapı malzemesiyle aynı. src: yapının malzemesi (hasar değerini paylaşır: setArchDamage ikisine de
 * işler). snow: kışın üst yüzlerdeki karın en çoğu (toplar 0,5: nöbette temizlenir; açıktaki araçlar daha çok, hangardakiler 0:
 * vehicleModels.ts). glow > 0: ortam gölgesi dokusunun B kanalı parlayan yer (ampul, fener camı, ateş: panayır, fairModels.ts);
 * gece glow kadar, gündüz üçte biri, karartmada sönük (archLit). 0 ise B kanalına bakılmaz (araçlarda B de ortam gölgesi).
 * windows: binanın camları (harekât kulesi, buildingModels.ts): G kanalı camın yansıtıcılığı (göğü kodla kurulan pencerelerle
 * aynı Fresnel'le yansıtır), B kanalı gece yanan pencere (kodla kurulanlarla aynı sıcak ışık, yalnız gece; karartmada sönük).
 * Hasar arttıkça camlar kırılır: ikisi de söner.
 * metal: G kanalı parlaklık (2026-12-19 top hattı, tools/blender/toplar.py: boya mat, aşınmış çelik ve pirinç parlak): güneşin
 * parıltısı (normalize Blinn-Phong, gölgeyle; parlaklık arttıkça Fresnel tabanı metale yaklaşır) ve sıyırma açısında göğün yansıması.
 */
export function archBakedMaterial(src: THREE.Material, maps: { albedo: THREE.Texture; normal: THREE.Texture; ao: THREE.Texture }, snowK = 0.5, glow = 0, windows = false, metal = false): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({ map: maps.albedo, normalMap: maps.normal, aoMap: maps.ao });
  const own = src.userData.arch as { archDamage: THREE.IUniform<number>; archLit: THREE.IUniform<number>; archSnow: THREE.IUniform<number> };
  m.userData.arch = own;
  const snow = snowK > 0 && own.archSnow.value > 0;
  const night = glow > 0 || windows;
  // Vitrindeki top (archSnow 0) hep kuru
  const outdoors = own.archSnow.value > 0;
  if (outdoors) wetMark(m);
  m.onBeforeCompile = (shader) => {
    const wet = outdoors ? wetLevel() : 0;
    linkAtmosphere(shader);
    linkCloudShadow(shader);
    Object.assign(shader.uniforms, noiseU, own);
    if (night) Object.assign(shader.uniforms, archU);
    if (metal) Object.assign(shader.uniforms, muzzleGlow);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vAP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvAP = position;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vAP;\nuniform float archDamage;\n${BURN}${night ? '\nuniform float archNight;\nuniform float archLit;' : ''}${windows || metal ? `\n${ATMO_PARS}` : ''}${metal ? `\n${MUZZLE_GLSL}` : ''}`)
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = aBurn( diffuseColor.rgb );');
    if (metal) {
      // Parıltı her yönlü ışıkta (güneş, ay) RE_Direct'e eklenir: gölge ve bulut gölgesi ışığın renginde zaten var
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>
float aGloss;
vec3 aSpec;
void RE_Direct_Metal( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
  RE_Direct_Lambert( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
  float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
  vec3 H = normalize( directLight.direction + geometryViewDir );
  float sh = exp2( 2.0 + 7.5 * aGloss );
  vec3 F = aSpec + ( 1.0 - aSpec ) * pow( 1.0 - saturate( dot( geometryViewDir, H ) ), 5.0 );
  reflectedLight.directDiffuse += directLight.color * F * ( dotNL * ( 0.3 + 0.7 * aGloss ) * ( sh + 2.0 ) / ( 8.0 * PI ) * pow( saturate( dot( geometryNormal, H ) ), sh ) );
}
#undef RE_Direct
#define RE_Direct RE_Direct_Metal`)
        .replace('#include <lights_lambert_fragment>', `vec3 aEnv;
        {
          // aos: R ortam gölgesi, G parlaklık, B metal. Metal yüzey ışığı ve gökyüzünü kendi renginde yansıtır, dağınık ışığı az
          // alır; boya, toz ve pas yalnız yalayan açıda soluk yansıtır. Pürüzlü yüzeyin yansıması normale doğru bulanır.
          vec4 aos_ = texture2D( aoMap, vAoMapUv );
          float dmg = 1.0 - 0.8 * smoothstep( 0.2, 0.7, archDamage );
          aGloss = aos_.g * dmg;
          float aMet = aos_.b * dmg;
          aSpec = mix( vec3( 0.04 ), diffuseColor.rgb, aMet );
          vec3 wN = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
          vec3 wV = normalize( ( vec4( normalize( vViewPosition ), 0.0 ) * viewMatrix ).xyz );
          vec3 wR = reflect( - wV, wN );
          vec3 rd = normalize( mix( wR, wN, ( 1.0 - aGloss ) * 0.7 ) );
          float nv = saturate( abs( dot( wV, wN ) ) );
          vec3 Fe = aSpec + ( max( vec3( aGloss ), aSpec ) - aSpec ) * pow( 1.0 - nv, 5.0 );
          // Gök ışığı dağınık olarak yarımküre ışığında zaten var: boyanın yansıması zayıf, metalinki tam
          vec3 sky_ = atmoSky( normalize( vec3( rd.x, abs( rd.y ), rd.z ) ) );
          sky_ = mix( vec3( dot( sky_, vec3( 0.2126, 0.7152, 0.0722 ) ) ), sky_, 0.55 );
          aEnv = sky_ * Fe * ( 0.15 + 0.95 * aGloss ) * mix( 0.35, 1.0, aMet ) * aos_.r;
          diffuseColor.rgb *= 1.0 - 0.75 * aMet;
        }
        #include <lights_lambert_fragment>`)
        .replace('#include <aomap_fragment>', `#include <aomap_fragment>
        reflectedLight.indirectDiffuse += aEnv;`)
        // Atışın ışığı: namlu alevine bakan yüzler bir an turuncu parlar (gece belirgin, gündüz güneşin yanında hafif)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        if ( muzzleLight > 0.0 ) totalEmissiveRadiance += ( diffuseColor.rgb + 0.03 ) * muzzleLit(
          cameraPosition - ( vec4( vViewPosition, 0.0 ) * viewMatrix ).xyz, normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz ) );`);
    }
    if (glow > 0) {
      shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += diffuseColor.rgb * texture2D( aoMap, vAoMapUv ).b * ( 0.33 + 0.67 * archNight ) * archLit * ${glow.toFixed(3)};`);
    }
    if (windows) {
      shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        {
          vec4 aw = texture2D( aoMap, vAoMapUv );
          float glassOk = 1.0 - smoothstep( 0.3, 0.7, archDamage );
          vec3 wN = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
          vec3 wV = normalize( ( vec4( normalize( vViewPosition ), 0.0 ) * viewMatrix ).xyz );
          vec3 wR = reflect( - wV, wN );
          float fres = 0.25 + 0.75 * pow( 1.0 - abs( dot( wV, wN ) ), 3.0 );
          vec3 sky = atmoSky( normalize( vec3( wR.x, abs( wR.y ), wR.z ) ) );
          diffuseColor.rgb = mix( diffuseColor.rgb, sky * 0.85, fres * aw.g * glassOk );
          totalEmissiveRadiance += vec3( 1.0, 0.72, 0.4 ) * 0.9 * aw.b * archNight * archLit * glassOk;
        }`);
    }
    if (wet) {
      Object.assign(shader.uniforms, wetU);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\nvarying vec3 vWtN;\n${wetBodyVsPars(false)}`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>\nvWtN = objectNormal;\n${wetBodyVs(false)}`);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>\nvarying vec3 vWtN;\nvarying vec4 vWtG;${windows || metal ? '' : `\n${ATMO_PARS}`}`)
        .replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>\n${wetPars()}`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${bakedWet()}`)
        .replace('aGloss = aos_.g * dmg;', 'aGloss = mix( aos_.g * dmg, 0.82, 0.6 * wtF );')
        .replace('#include <aomap_fragment>', metal ? '#include <aomap_fragment>' : `#include <aomap_fragment>\nif ( wtF > 0.0 ) {\n  vec3 wtNn = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );\n  vec2 wtA = vec2( 0.45 * wtF, 0.0 );\n  ${wetLook('( vCloudW - cameraPosition )', 'wtNn', 'wtA')}\n}`);
    }
    // Kış: yalnız üst yüzlerde kar (snowK kadar); yüzün yönü modelin köşe normalinden (ekran türevi uzak üste benek yapıyordu)
    if (snow) linkSnow(shader, snowK, false, true);
  };
  m.customProgramCacheKey = () => (snow ? `archBaked${snowK}` : 'archBakedDry') + (glow > 0 ? `G${glow}` : '') + (windows ? 'W' : '') + (metal ? 'M3' : '') + (outdoors ? wetKey() : '');
  return m;
}

/** Dokulu parçada su: üst yüz parlar, yanlardan süzülür (wet.ts wtBody). Boyayı normal haritasından sonra ıslatır; gölgedeki alt yüz az. */
const bakedWet = (): string => /* glsl */ `
  float wtF = 0.0;
  {
    vec3 dpx = dFdx( vAP );
    vec3 dpy = dFdy( vAP );
    float foot = length( abs( dpx ) + abs( dpy ) );
    if ( wetK.x > 0.0 ) {
      vec3 wn = normalize( vWtN ) * ( gl_FrontFacing ? 1.0 : - 1.0 );
      wtF = wetK.x * ( 1.0 - wtCover( vCloudW - cameraPosition, 1.8, 2.6, 5.0 ) ) * mix( 1.0, 0.3, smoothstep( 0.2, 0.9, dot( wn, vWtG.xyz ) ) );
      vec3 gr;
      vec2 o = wtBody( vAP, wn, vWtG, wtF, foot, gr );
      if ( wtF > 0.0 ) normal = wtBend( normal, gr * 0.5, dpx, dpy, faceDirection );
      diffuseColor.rgb *= 1.0 - 0.22 * wtF - 0.1 * o.x;
      diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.5 ), o.y * 0.5 );
    }
  }
`;

/**
 * İnşaattaki bina: y'nin (dünya kotu) üstü çizilmez, null: bina bitti. three.js'in kırpma düzlemi yerine kendi sürümümüz:
 * gölgelendiricisi yükleme ekranında önceden derlenir (gameRenderer.ts warm), ilk inşaatta oyun donmaz.
 */
export function setArchCut(m: THREE.Material, y: number | null): void {
  if (y !== null) (m.userData.arch as { archCut: THREE.IUniform<number> }).archCut.value = y;
  const on = y !== null;
  if (!!m.userData.archRising === on) return;
  m.userData.archRising = on;
  m.needsUpdate = true;
}

/** Gece pencere ışığı (1 yanar, 0 karartma: süs köylerinin bir kısmı, decor.ts). */
export function setArchLit(m: THREE.Material, v: number): void {
  (m.userData.arch as { archLit: THREE.IUniform<number> }).archLit.value = v;
}

/** Hasar oranı (0 sağlam, 1 yıkık): yanık lekeleri ve kararmış camlar. */
export function setArchDamage(m: THREE.Material, d: number): void {
  (m.userData.arch as { archDamage: THREE.IUniform<number> }).archDamage.value = d;
}

/** ground.ts ile aynı eşikler: yere değen (alt yüzü bu kadar alçak) ve ince (bu kadar yüksek) parça. */
const GROUND_TOUCH = 0.6;
const GROUND_THIN_H = 1.6;
/**
 * Bundan geniş ince parçalar bölünür; bölünen üçgenin yatay kenarı en çok bu kadar (m). Arazinin kendi ızgarası 70–150 m
 * aralıklı (aralarında düz): 35 m yeter. Ölçüm (2026-11-13): 12 m'de yapıların üçgeni 308 → 808 bin, 28 m'de 435 bin (ekranda
 * +%22), 35 m'de 378 bin (ekranda +%9); gömülme önce en çok 8,4 m, 35 m'de birkaç noktada 1 m'nin altında.
 */
const DRAPE_MIN = 40;
const DRAPE_EDGE = 35;

/**
 * Üçgenleri (yalnız üst yüzü) en uzun yatay kenarından ikiye bölerek kenarları maxLen'in altına indir. Konum, normal ve köşe
 * rengi ara değerlenir; sonuç dizinli. Yan yüzler (ince kenar) olduğu gibi kalır.
 */
function drape(g: THREE.BufferGeometry, maxLen: number): THREE.BufferGeometry {
  const names = ['position', 'normal', ...(g.getAttribute('color') ? ['color'] : [])];
  const src = names.map((nm) => g.getAttribute(nm).array as Float32Array);
  const out: number[][] = src.map((a) => Array.from(a.length ? a : []));
  const pos = out[0];
  const N = src[1];
  const idx: number[] = [];
  const mid = (a: number, b: number): number => {
    const m = pos.length / 3;
    for (const o of out) for (let k = 0; k < 3; k++) o.push((o[a * 3 + k] + o[b * 3 + k]) / 2);
    return m;
  };
  const hl = (a: number, b: number): number => Math.hypot(pos[a * 3] - pos[b * 3], pos[a * 3 + 2] - pos[b * 3 + 2]);
  const split = (a: number, b: number, c: number, d: number): void => {
    const ab = hl(a, b);
    const bc = hl(b, c);
    const ca = hl(c, a);
    const m = Math.max(ab, bc, ca);
    if (m <= maxLen || d > 14) idx.push(a, b, c);
    else if (m === ab) {
      const p = mid(a, b);
      split(a, p, c, d + 1);
      split(p, b, c, d + 1);
    } else if (m === bc) {
      const p = mid(b, c);
      split(a, b, p, d + 1);
      split(a, p, c, d + 1);
    } else {
      const p = mid(c, a);
      split(a, b, p, d + 1);
      split(p, b, c, d + 1);
    }
  };
  const n = src[0].length / 3;
  for (let i = 0; i + 2 < n; i += 3) {
    // Yalnız üst yüz (normali yukarı): yan yüzler ince, alt yüz yukarıdan görünmez
    if (N[i * 3 + 1] < 0.5) idx.push(i, i + 1, i + 2);
    else split(i, i + 1, i + 2, 0);
  }
  const res = new THREE.BufferGeometry();
  names.forEach((nm, j) => res.setAttribute(nm, new THREE.BufferAttribute(Float32Array.from(out[j]), 3)));
  res.setIndex(new THREE.BufferAttribute(Uint32Array.from(idx), 1));
  return res;
}

/**
 * Kökün altındaki kendi geometrileri (userData.owned: ArchBatch.build ve LampSet.build her çağrıda yeni kurar) ve örnek
 * tamponlarını bırakır; önbellekten gelen paylaşılan geometriye (park eden uçaklar, Blender dokulu toplar) dokunmaz.
 * 2026-12-11, oyuncu bildirimi #83: kaldırılan yapı görünümü bırakılmıyordu; harekât her kapanıp açılınca üssün ve fabrikanın
 * ağı (~30 MB) bellekte ve ekran kartında kalıyordu.
 */
export function disposeOwned(root: THREE.Object3D): void {
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    if (m.geometry.userData.owned) m.geometry.dispose();
    if ((o as THREE.InstancedMesh).isInstancedMesh) (o as THREE.InstancedMesh).dispose();
  });
}

/**
 * ArchBatch'in birleştirme öncesi parçaları (b.raw; kar geometrisi bunlara bakar ve kendi parçalarını ekler: snowPile.ts).
 * meta: parça başına köşe sayısı ve son konumdaki sınır kutusu (7 sayı), surfs: yüzey türü, rects: döndürülmüş taban
 * dikdörtgeni (5 sayı: cx, cz, yarı en, yarı boy, ry).
 */
export interface RawParts {
  /** Parça sayısı (eklendikçe artar). */
  count(): number;
  /** Parçanın son konumdaki köşeleri (x, y, z art arda; indekssiz üçgenler). build'e dek geçerli. */
  pos(p: number): Float32Array;
  readonly meta: number[];
  readonly surfs: number[];
  readonly rects: number[];
  /** Üstü örtülü parça (hangar döşemesi, sundurma altı): çizimde kar almaz (yüzey kodunun kesri; surfs değişmez). */
  shelter(p: number): void;
  /** Son konumunda hazır parça (indekssiz üçgenler: konum, normal, doğrusal köşe rengi); desen ekseni yok. */
  add(pos: Float32Array, nor: Float32Array, col: Float32Array, surf: number): void;
}

/**
 * Uzaktan bakış (gameRenderer.ts her kare yazar): kamera ve bir metre uzaklıkta çizilmeye değer en küçük parça (m; uzaklıkla
 * çarpılır). 0: hiçbir şey kısılmaz (video kaydı). pxPerM: bir metre uzaklıktaki bir metrenin ekrandaki boyu (CSS px; video
 * kaydında sonsuz): araç modelleri bununla uzak görünüşe geçer (vehicleModels.ts).
 */
export const archView = { cam: new THREE.Vector3(), min: 0, pxPerM: 1000 };

/** Büyükten küçüğe sıralı parçaların boyu (m) ve her parçanın sonundaki köşe sayısı. */
interface Cuts {
  size: Float32Array;
  end: Uint32Array;
  shown: number;
}

const _cut = new THREE.Vector3();

/** Kökün altındaki, parçaları sıralı yapı ağları (cutParts'a verilecek liste). */
export function cutList(root: THREE.Object3D): THREE.Mesh[] {
  const out: THREE.Mesh[] = [];
  root.traverse((o) => {
    if (o.userData.cuts) out.push(o as THREE.Mesh);
  });
  return out;
}

/**
 * Ekranda bir pikselden küçük kalan parçalar (direk, boru, tekerlek, korkuluk) çizilmez: parçalar büyükten küçüğe sıralı, yalnız
 * çizim aralığı kısalır. Üs ~96 bin üçgenin tamamıyla haritanın öbür ucundan bile çiziliyordu (2026-12-13).
 */
export function cutParts(list: THREE.Mesh[]): void {
  for (const m of list) {
    const c = m.userData.cuts as Cuts;
    const s = m.geometry.boundingSphere!;
    const d = Math.max(1, _cut.copy(s.center).applyMatrix4(m.matrixWorld).distanceTo(archView.cam) - s.radius);
    const min = d * archView.min;
    // İlk küçük parçanın sırası (ikili arama)
    let a = 0;
    let b = c.size.length;
    while (a < b) {
      const q = (a + b) >> 1;
      if (c.size[q] >= min) a = q + 1;
      else b = q;
    }
    if (a === c.shown) continue;
    c.shown = a;
    m.geometry.setDrawRange(0, a ? c.end[a - 1] : 0);
    m.layers.mask = a ? 1 : 0;
  }
}

/**
 * ArchBatch'in köşeleri sayfalarda toplanır; bir parça tek sayfadadır. Kurulum bitince sayfalar havuza döner, sonraki yapı
 * yeniden kullanır (2026-12-13: parça başına ayrı geometri kurup birleştirmek çiftlik başına 15 ms, üste 130 ms sürüyor,
 * telefonda harita gezerken takılma yapıyordu).
 */
const PAGE = 32768;
class Page {
  pos: Float32Array;
  nrm: Float32Array;
  /** Parçanın içindeki konum ve dönmemiş normal (desenin ekseni). */
  pl: Float32Array;
  pn: Float32Array;
  /** Köşe renkleri: yalnız kendi rengini taşıyan parçalarda (push, color null). */
  col: Float32Array | null = null;
  used = 0;

  constructor(readonly cap: number) {
    this.pos = new Float32Array(cap * 3);
    this.nrm = new Float32Array(cap * 3);
    this.pl = new Float32Array(cap * 3);
    this.pn = new Float32Array(cap * 3);
  }
}
/** Boş sayfalar (1,5 MB'lik; fazlası bırakılır). */
const pagePool: Page[] = [];
const POOL_MAX = 3;

/** Sabit renk (sRGB onaltılık) → doğrusal; kurulumda aynı birkaç renk binlerce kez sorulur. */
const linear = new Map<number, [number, number, number]>();
const _color = new THREE.Color();
function linearOf(hex: number): [number, number, number] {
  let c = linear.get(hex);
  if (!c) {
    _color.set(hex);
    linear.set(hex, (c = [_color.r, _color.g, _color.b]));
  }
  return c;
}

/** Parçaları yüzey türü ve renkle birleştiren yığın: build() tek ağ ekler. */
export class ArchBatch {
  private readonly pages: Page[] = [];
  /** Parça başına sayfası ve sayfadaki ilk köşesi. */
  private readonly page: Page[] = [];
  private readonly start: number[] = [];
  /** Parça başına köşe sayısı ve son konumdaki sınır kutusu (n, x0, y0, z0, x1, y1, z1): araziye oturtma için (ground.ts). */
  private readonly meta: number[] = [];
  /** Parça başına yüzey türü (inşaat iskelesi bina gövdesini bundan bulur: construction.ts). */
  private readonly surfs: number[] = [];
  /** Parça başına ölçü (3) ve doğrusal renk (3; kendi köşe rengini taşıyan parçada ilki NaN). */
  private readonly look: number[] = [];
  /** Parça başına döndürülmüş taban dikdörtgeni (cx, cz, yarı en, yarı boy, ry): duvar dibi karı buna dizilir (snowPile.ts). */
  private readonly rects: number[] = [];
  /** Üstü örtülü parçalar (snowPile.ts; RawParts.shelter): kar almaz. */
  private readonly sheltered = new Set<number>();
  /** Sonraki parçaların yerleşimi (setOrigin): Y dönüşü ve yatay kayma. Birkaç yapı tek ağa toplanır (süs köyleri). */
  private oyaw = 0;
  private ox = 0;
  private oz = 0;

  /**
   * Sonra eklenen parçalar önce kendi yerine konur, sonra bu kadar döndürülüp (Y, radyan) (x, z)'ye kaydırılır: tek tek
   * yapı modelleri (buildCityModel) bir köyün içinde yerine oturur. Desen parçanın kendi ekseninde kalır.
   */
  setOrigin(x: number, z: number, yaw: number): void {
    this.ox = x;
    this.oz = z;
    this.oyaw = yaw;
  }

  /**
   * Birim geometriyi ölçekle, Y etrafında döndür, konumla. surf: yüzey türü, color: temel renk (sRGB onaltılık).
   * Parça içi konum (pl) ve boy (ps) ölçekli, dönmemiş geometriden: desen parçaya oturur.
   */
  add(geo: THREE.BufferGeometry, sx: number, sy: number, sz: number, x: number, y: number, z: number, ry: number, color: number, surf: Surf): void {
    this.put(geo, sx, sy, sz, color, surf, ry, x, y, z);
  }

  /** Hazır (ölçülü) geometri: kendi sınır kutusuyla parça içi konum. color null: geometrinin köşe renkleri kalır. */
  push(geo: THREE.BufferGeometry, color: number | null, surf: Surf, ry = 0, x = 0, y = 0, z = 0): void {
    this.put(geo, 1, 1, 1, color, surf, ry, x, y, z);
  }

  /**
   * Ağaç: taç köşeleri ton taşır (0,7–1,12; gövde bunun altında), taç rengi tonla çarpılır. geo köşe renkli birim ağaç.
   */
  tree(geo: THREE.BufferGeometry, sx: number, sy: number, sz: number, x: number, z: number, ry: number, color: number, surf: Surf): void {
    this.put(geo, sx, sy, sz, null, surf, ry, x, 0, z, linearOf(color));
  }

  private put(
    geo: THREE.BufferGeometry, sx: number, sy: number, sz: number, color: number | null, surf: Surf, ry: number, x: number, y: number, z: number,
    crown: readonly [number, number, number] | null = null,
  ): void {
    if (!geo.getAttribute('normal')) {
      // Normali olmayan geometri: yüz normalleriyle
      const g = geo.index ? geo.toNonIndexed() : geo.clone();
      g.computeVertexNormals();
      geo = g;
    }
    const P = geo.getAttribute('position').array as Float32Array;
    const idx = geo.index?.array ?? null;
    const n = idx ? idx.length : P.length / 3;
    // Ölçekli, dönmemiş sınır kutusu
    let x0 = Infinity;
    let y0 = Infinity;
    let z0 = Infinity;
    let x1 = -Infinity;
    let y1 = -Infinity;
    let z1 = -Infinity;
    for (let i = 0; i < n; i++) {
      const k = (idx ? idx[i] : i) * 3;
      const px = P[k] * sx;
      const py = P[k + 1] * sy;
      const pz = P[k + 2] * sz;
      if (px < x0) x0 = px;
      if (px > x1) x1 = px;
      if (py < y0) y0 = py;
      if (py > y1) y1 = py;
      if (pz < z0) z0 = pz;
      if (pz > z1) z1 = pz;
    }
    // Yere yatan geniş ince parça (asfalt, beton, arsa, toprak saha, pist): üst ve alt yüzü sık üçgenlere bölünür, araziye
    // oturtulurken (ground.ts) her köşe araziyi izler; eğimde ya da tümsekte ortası toprağa gömülmez (2026-11-13, üssün
    // eğimli kenarındaki park alanı). Gövdeler (bina, hangar) bölünmez, bütün olarak kayar.
    if (y1 - y0 < GROUND_THIN_H && Math.max(x1 - x0, z1 - z0) > DRAPE_MIN && y + y0 < GROUND_TOUCH && !geo.userData.draped) {
      const g = drape((geo.index ? geo.toNonIndexed() : geo.clone()).scale(sx, sy, sz), DRAPE_EDGE);
      g.userData.draped = true;
      this.put(g, 1, 1, 1, color, surf, ry, x, y, z, crown);
      return;
    }
    const st = this.room(n);
    const first = st.used;
    st.used += n;
    const { pos, nrm, pl, pn } = st;
    const N = geo.getAttribute('normal').array as Float32Array;
    // Desen ekseni döndürme öncesi normalden (parça kendi ekseninde). Ölçek normali ters oranda eğer
    const ux = 1 / sx;
    const uy = 1 / sy;
    const uz = 1 / sz;
    // Kendi dönüşü, sonra yerleşimin dönüşü
    const c1 = Math.cos(ry);
    const s1 = Math.sin(ry);
    const yaw = this.oyaw;
    const c2 = Math.cos(yaw);
    const s2 = Math.sin(yaw);
    const c = c1 * c2 - s1 * s2;
    const d = s1 * c2 + c1 * s2;
    const tx = x * c2 + z * s2 + this.ox;
    const tz = -x * s2 + z * c2 + this.oz;
    let a0 = Infinity;
    let b0 = Infinity;
    let e0 = Infinity;
    let a1 = -Infinity;
    let b1 = -Infinity;
    let e1 = -Infinity;
    for (let i = 0, o = first * 3; i < n; i++, o += 3) {
      const k = (idx ? idx[i] : i) * 3;
      const px = P[k] * sx;
      const py = P[k + 1] * sy;
      const pz = P[k + 2] * sz;
      pl[o] = px - x0;
      pl[o + 1] = py - y0;
      pl[o + 2] = pz - z0;
      pos[o] = px * c + pz * d + tx;
      pos[o + 1] = py + y;
      pos[o + 2] = -px * d + pz * c + tz;
      const wx = pos[o];
      const wy = pos[o + 1];
      const wz = pos[o + 2];
      if (wx < a0) a0 = wx;
      if (wx > a1) a1 = wx;
      if (wy < b0) b0 = wy;
      if (wy > b1) b1 = wy;
      if (wz < e0) e0 = wz;
      if (wz > e1) e1 = wz;
      const nx = N[k] * ux;
      const ny = N[k + 1] * uy;
      const nz = N[k + 2] * uz;
      const q = 1 / (Math.sqrt(nx * nx + ny * ny + nz * nz) || 1);
      const vx = (pn[o] = nx * q);
      const vz = (pn[o + 2] = nz * q);
      nrm[o + 1] = pn[o + 1] = ny * q;
      nrm[o] = vx * c + vz * d;
      nrm[o + 2] = -vx * d + vz * c;
    }
    this.page.push(st);
    this.start.push(first);
    this.meta.push(n, a0, b0, e0, a1, b1, e1);
    this.surfs.push(surf);
    const mx = (x0 + x1) / 2;
    const mz = (z0 + z1) / 2;
    this.rects.push(mx * c + mz * d + tx, -mx * d + mz * c + tz, (x1 - x0) / 2, (z1 - z0) / 2, ry + yaw);
    const own = color === null ? (geo.getAttribute('color') as THREE.BufferAttribute | undefined) : undefined;
    if (own) {
      const C = own.array as Float32Array;
      const m = own.itemSize;
      const col = (st.col ??= new Float32Array(st.cap * 3));
      for (let i = 0, o = first * 3; i < n; i++, o += 3) {
        const k = (idx ? idx[i] : i) * m;
        const v = C[k];
        const t = crown && v > 0.6;
        col[o] = t ? crown[0] * v : v;
        col[o + 1] = t ? crown[1] * v : C[k + 1];
        col[o + 2] = t ? crown[2] * v : C[k + 2];
      }
      this.look.push(x1 - x0, y1 - y0, z1 - z0, NaN, 0, 0);
    } else {
      const l = linearOf(color ?? 0xffffff);
      this.look.push(x1 - x0, y1 - y0, z1 - z0, l[0], l[1], l[2]);
    }
  }

  /** n köşelik yer: son sayfada yer yoksa havuzdan (ya da yeni) sayfa. */
  private room(n: number): Page {
    let st = this.pages[this.pages.length - 1];
    if (!st || st.used + n > st.cap) {
      st = n > PAGE ? new Page(n) : pagePool.pop() ?? new Page(PAGE);
      this.pages.push(st);
    }
    return st;
  }

  /** Son konumunda hazır parça (RawParts.add): konum, normal ve renk olduğu gibi; parça içi konum ve boy sıfır. */
  private addRaw(P: Float32Array, N: Float32Array, C: Float32Array, surf: number): void {
    const n = P.length / 3;
    if (!n) return;
    const st = this.room(n);
    const first = st.used;
    st.used += n;
    const o = first * 3;
    st.pos.set(P, o);
    st.nrm.set(N, o);
    st.pn.set(N, o);
    st.pl.fill(0, o, o + n * 3);
    (st.col ??= new Float32Array(st.cap * 3)).set(C, o);
    let x0 = Infinity;
    let y0 = Infinity;
    let z0 = Infinity;
    let x1 = -Infinity;
    let y1 = -Infinity;
    let z1 = -Infinity;
    for (let i = 0; i < P.length; i += 3) {
      if (P[i] < x0) x0 = P[i];
      if (P[i] > x1) x1 = P[i];
      if (P[i + 1] < y0) y0 = P[i + 1];
      if (P[i + 1] > y1) y1 = P[i + 1];
      if (P[i + 2] < z0) z0 = P[i + 2];
      if (P[i + 2] > z1) z1 = P[i + 2];
    }
    this.page.push(st);
    this.start.push(first);
    this.meta.push(n, x0, y0, z0, x1, y1, z1);
    this.surfs.push(surf);
    this.rects.push((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, 0);
    this.look.push(0, 0, 0, NaN, 0, 0);
  }

  get empty(): boolean {
    return this.start.length === 0;
  }

  /** Henüz birleştirilmemiş parçalar (kar geometrisi bunlara bakar ve kendi parçalarını ekler: snowPile.ts). */
  get raw(): RawParts {
    return {
      count: () => this.start.length,
      pos: (p) => this.page[p].pos.subarray(this.start[p] * 3, (this.start[p] + this.meta[p * 7]) * 3),
      meta: this.meta,
      surfs: this.surfs,
      rects: this.rects,
      shelter: (p) => void this.sheltered.add(p),
      add: (pos, nor, col, surf) => this.addRaw(pos, nor, col, surf),
    };
  }

  /**
   * Birleştirilmiş ağı gruba ekler (boşsa bir şey eklemez); ağı döndürür. Ağ çağırana aittir (disposeOwned). Parçalar büyükten
   * küçüğe sıralanır (cutParts). cell: kilometrelere yayılan yapı (üs) bu boyda (m) karelere bölünür: her kare ayrı ağdır,
   * görüş dışındaki ve uzaktaki kareler ayrı kısılır; bir kareden büyük parçalar (pist, apron) ortak ağda.
   */
  build(into: THREE.Object3D, mat: THREE.Material, cell = 0): THREE.Mesh | null {
    const meta = this.meta;
    const size = new Float32Array(this.start.length);
    const bins = new Map<number, number[]>();
    for (let p = 0; p < size.length; p++) {
      const k = p * 7;
      const dx = meta[k + 4] - meta[k + 1];
      const dy = meta[k + 5] - meta[k + 2];
      const dz = meta[k + 6] - meta[k + 3];
      // Görünen boy: en uzun iki kenarın geometrik ortalaması (uzun ama incecik tel küçük sayılır)
      const a = Math.max(dx, dy, dz);
      size[p] = Math.sqrt(a * (dx + dy + dz - a - Math.min(dx, dy, dz)));
      const at = (lo: number, hi: number) => Math.floor((lo + hi) / 2 / cell) + 64;
      const key = cell && Math.max(dx, dz) < cell ? 1 + at(meta[k + 1], meta[k + 4]) * 128 + at(meta[k + 3], meta[k + 6]) : 0;
      const bin = bins.get(key);
      if (bin) bin.push(p);
      else bins.set(key, [p]);
    }
    let first: THREE.Mesh | null = null;
    for (const list of bins.values()) first = this.merge(list.sort((a, b) => size[b] - size[a]), size, into, mat) ?? first;
    this.start.length = this.page.length = this.meta.length = this.surfs.length = this.look.length = this.rects.length = 0;
    this.sheltered.clear();
    for (const g of this.pages) {
      g.used = 0;
      if (g.cap === PAGE && pagePool.length < POOL_MAX) pagePool.push(g);
    }
    this.pages.length = 0;
    return first;
  }

  private merge(list: number[], size: Float32Array, into: THREE.Object3D, mat: THREE.Material): THREE.Mesh | null {
    let total = 0;
    for (const p of list) total += this.meta[p * 7];
    const pos = new Float32Array(total * 3);
    const nrm = new Float32Array(total * 3);
    const col = new Float32Array(total * 3);
    const surf = new Float32Array(total);
    const pl = new Float32Array(total * 3);
    const ps = new Float32Array(total * 3);
    const pn = new Float32Array(total * 3);
    const meta = new Float32Array(list.length * 7);
    const surfs = new Uint8Array(list.length);
    const cuts: Cuts = { size: new Float32Array(list.length), end: new Uint32Array(list.length), shown: list.length };
    const box = new THREE.Box3();
    let n = 0;
    for (let q = 0; q < list.length; q++) {
      const p = list[q];
      for (let k = 0; k < 7; k++) meta[q * 7 + k] = this.meta[p * 7 + k];
      box.min.min(_cut.set(meta[q * 7 + 1], meta[q * 7 + 2], meta[q * 7 + 3]));
      box.max.max(_cut.set(meta[q * 7 + 4], meta[q * 7 + 5], meta[q * 7 + 6]));
      surfs[q] = this.surfs[p];
      cuts.size[q] = size[p];
      const m = this.meta[p * 7];
      const st = this.page[p];
      const a = this.start[p] * 3;
      const o = n * 3;
      pos.set(st.pos.subarray(a, a + m * 3), o);
      nrm.set(st.nrm.subarray(a, a + m * 3), o);
      pl.set(st.pl.subarray(a, a + m * 3), o);
      pn.set(st.pn.subarray(a, a + m * 3), o);
      // Kesir 0,25: üstü örtülü parça (kar almaz; COLOR roofed)
      surf.fill(this.sheltered.has(p) ? this.surfs[p] + 0.25 : this.surfs[p], n, n + m);
      const [sx, sy, sz, r, g, b] = this.look.slice(p * 6, p * 6 + 6);
      const own = r !== r;
      if (own) col.set(st.col!.subarray(a, a + m * 3), o);
      for (let i = o; i < o + m * 3; i += 3) {
        ps[i] = sx;
        ps[i + 1] = sy;
        ps[i + 2] = sz;
        if (own) continue;
        col[i] = r;
        col[i + 1] = g;
        col[i + 2] = b;
      }
      cuts.end[q] = n += m;
    }
    const geo = new THREE.BufferGeometry();
    const attr = (name: string, data: Float32Array, k: number) => geo.setAttribute(name, new THREE.BufferAttribute(data, k));
    attr('position', pos, 3);
    attr('normal', nrm, 3);
    attr('color', col, 3);
    attr('surf', surf, 1);
    attr('pl', pl, 3);
    attr('ps', ps, 3);
    attr('pn', pn, 3);
    const ball = (geo.boundingSphere = new THREE.Sphere());
    box.getCenter(ball.center);
    let far = 0;
    for (let i = 0; i < pos.length; i += 3) {
      const dx = pos[i] - ball.center.x;
      const dy = pos[i + 1] - ball.center.y;
      const dz = pos[i + 2] - ball.center.z;
      const d = dx * dx + dy * dy + dz * dz;
      if (d > far) far = d;
    }
    ball.radius = Math.sqrt(far);
    geo.userData.owned = true;
    const mesh = new THREE.Mesh(geo, mat);
    if (surfs.some((q) => q >= SURF.snow)) mesh.customDepthMaterial = snowDepthMaterial();
    mesh.userData.parts = meta;
    mesh.userData.surfs = surfs;
    mesh.userData.cuts = cuts;
    into.add(mesh);
    return mesh;
  }
}
