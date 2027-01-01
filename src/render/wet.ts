// Islak yüzeyler (2026-12-31, kullanıcı isteği: "hava üssünde, uçaksavarlarda akan yağmur suyu gerçekçi olmalı"). Yağmur başlayınca
// beton koyulaşır, üstünde su birikir; birikinti göğü, uçağı ve yapıyı yansıtır, düşen damla halka açar. Uçağın, topun, sac duvarın
// üstünden su süzülür: yerde damla damla aşağı; hızlanan uçakta ince, sönük kollar hâlinde kuyruğa, hız arttıkça azalarak (2027-01-01,
// kullanıcı: "hareket eden uçakta akan su fazla büyük, fazla tane tane"). Çatının, kanadın altı kuru kalır (rainMap.ts).
//
// Ne kadar ıslak olduğunu hava alanı söyler (weather.ts wetAt): yağmurla yarım dakikada ıslanır, dinince ~4 dakikada kurur.
//
// Maliyet yalnız yağmurda: ıslak görünüm malzemelerin ayrı bir sürümüdür (derleme sabiti). Kar ayrıntısının değişme düzeni kullanılır
// (snow.ts snowQ): onlar basamağı ıslaklık düzeyi, birler basamağı kar ayrıntısı. Sürüm arka planda derlenir, yağmur yaklaşınca geçilir,
// kuruyunca geri dönülür; kuru havada gölgelendiricide tek satır fazla iş yok.
// Düzey 1 (Basit): koyulaşma ve ufuk parıltısı. 2 (Orta): birikinti, gök yansıması, süzülen su, kuru saçak altı. 3 (Yüksek): halkalar,
// uçağın ve yapının birikintideki yansıması, yüzeye çarpan damlalar.

import * as THREE from 'three';
import { RAIN_MAP_PARS, rainMapU } from './rainMap';
import { snowU } from './snow';

export const wetU = {
  /** x ıslaklık (0..1; oyun sahnesi dışında 0), y yağış (0..1), z zaman (sn; oyun durunca durur), w yağmur haritasına güven (0..1). */
  wetK: { value: new THREE.Vector4() },
  /** Güneşin ıslak zemindeki parıltısının payı: alçak güneşte bulut gölgesi haritası söner, bulutun arkasındaki güneş parlamasın. */
  wetSunK: { value: 1 },
  /** Kameraya en yakın uçaklar: dünya konumu ve hızı (m/sn): suyun yönü yerde aşağı, havada kuyruğa. */
  wetAc: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -1e6, 0, 0)) },
  ...rainMapU,
};

/** Şimdi derlenen gölgelendiricilerin ıslaklık düzeyi (0 kuru). */
export const wetLevel = (): number => Math.floor(snowU.snowQ.value / 10);

/** Malzemenin ıslak sürümü var: hava değişince gölgelendiricisi değişir (snow.ts markSnowQ, compileSnowQ). Anahtara `wetKey()` eklenmeli. */
export function wetMark(m: THREE.Material): void {
  m.userData.snowQ = true;
}
/** Program anahtarına eklenen parça (kuruyken boş). */
export const wetKey = (): string => (wetLevel() ? `~w${wetLevel()}` : '');

/**
 * Ortak işlevler (ışık parçalarından sonra: atmoSky ve vViewPosition orada tanımlı). noise: malzemenin kendi üç boyutlu gürültüsünün
 * adı (0..1; hücre cinsinden); boşsa birikinti işlevi (wtPool) yok.
 */
export const wetPars = (noise = '', lv = wetLevel()): string => /* glsl */ `
  uniform vec4 wetK;
  uniform float wetSunK;
  ${lv >= 2 ? RAIN_MAP_PARS : ''}
  ${lv >= 3 ? 'uniform sampler2D rmShade;' : ''}
  float wtHash( vec2 p ) {
    vec3 q = fract( p.xyx * vec3( 0.1031, 0.1030, 0.0973 ) );
    q += dot( q, q.yzx + 33.33 );
    return fract( ( q.x + q.y ) * q.z );
  }
  vec2 wtHash2( vec2 p ) {
    vec3 q = fract( p.xyx * vec3( 0.1031, 0.1030, 0.0973 ) );
    q += dot( q, q.yzx + 33.33 );
    return fract( ( q.xx + q.yz ) * q.zy );
  }
  float wtNoise( vec2 p ) {
    vec2 i = floor( p );
    vec2 f = p - i;
    f = f * f * ( 3.0 - 2.0 * f );
    return mix( mix( wtHash( i ), wtHash( i + vec2( 1.0, 0.0 ) ), f.x ), mix( wtHash( i + vec2( 0.0, 1.0 ) ), wtHash( i + 1.0 ), f.x ), f.y );
  }
  /** Kenarı bozan iki bağımsız gürültü (0..1): gürültü dokusu bağlı malzemede tek okuma. */
  vec2 wtNoise2( vec2 p ) {
    ${noise ? /* glsl */ `
    vec2 i = floor( p );
    vec2 f = p - i;
    f = f * f * ( 3.0 - 2.0 * f );
    return textureLod( noiseTex, ( mod( i, 256.0 ) + f + 0.5 ) / 256.0, 0.0 ).rg;` : 'return vec2( wtNoise( p ), wtNoise( p + 37.0 ) );'}
  }
  float wtFres( float c ) {
    float f = 1.0 - clamp( c, 0.0, 1.0 );
    float g = f * f;
    return 0.02 + 0.98 * g * g * f;
  }
  ${lv >= 2 ? /* glsl */ `
  float wtRoof( vec2 p, float y, float lo, float hi ) {
    vec2 uv = ( rmSet( p ) - rmAt.xy ) * vec2( rmAt.z, - rmAt.z ) + 0.5;
    if ( any( lessThan( uv, vec2( 0.004 ) ) ) || any( greaterThan( uv, vec2( 0.996 ) ) ) ) return 0.0;
    vec2 q = uv * ( rmDim.w / rmDim.z ) - 0.5;
    vec2 f = fract( q );
    ivec2 a = ivec2( floor( q ) );
    vec4 d = vec4( texelFetch( rmTex, a, 0 ).r, texelFetch( rmTex, a + ivec2( 1, 0 ), 0 ).r, texelFetch( rmTex, a + ivec2( 0, 1 ), 0 ).r,
      texelFetch( rmTex, a + ivec2( 1, 1 ), 0 ).r );
    vec4 c = smoothstep( vec4( lo ), vec4( hi ), rmAt.w - d * rmDim.x - y );
    return mix( mix( c.x, c.y, f.x ), mix( c.z, c.w, f.x ), f.y );
  }` : ''}
  /**
   * Üstü kapalı mı: p kameraya göre konum; yukarıdaki yüzey lo..hi metreden yüksekteyse kuru (1). Yağmur rüzgârla yatık gelir: örtü
   * yukarıda değil, yağmurun geldiği yönde aranır. Alçak örtünün (kanat) altına serpinti ve sıçrayan su girer: hiç bütünüyle kurumaz,
   * kenarı da düz çizgi değildir. Hangarın içi kuru: tam üstünde ov metreden yüksek örtü varsa yan ışına bakılmaz (yağmurun geldiği
   * yanda ışın ince duvarın dışına düşer).
   */
  float wtCover( vec3 p, float lo, float hi, float ov ) {
    ${lv >= 2 ? /* glsl */ `
    if ( wetK.w <= 0.0 ) return 0.0;
    const vec2 UP = vec2( - 0.43, 0.14 );
    float h = rmTop( p.xz + UP * 3.0 ).x - p.y;
    h = h > lo ? min( h, 18.0 ) : 3.0;
    vec2 q = p.xz + UP * h + ( wtNoise2( ( p.xz + cameraPosition.xz ) * 1.1 ) - 0.5 ) * ( 0.35 + 0.16 * h );
    // Işın oraya varınca h kadar yükselmiştir: ondan alçak yüzey (dik çatının kendi yukarısı) yağmuru kesmez
    lo = max( lo, h * 0.72 );
    hi = max( hi, h );
    float c = ${lv >= 3 ? '0.5 * ( wtRoof( q + UP * h * 0.16, p.y, lo, hi ) + wtRoof( q - UP * h * 0.16, p.y, lo, hi ) )' : 'wtRoof( q, p.y, lo, hi )'};
    return max( c * mix( 0.68, 1.0, smoothstep( 6.0, 10.0, h ) ), smoothstep( ov, ov * 1.3, rmTop( p.xz ).x - p.y ) ) * wetK.w;` : 'return 0.0;'}
  }
  /** Nokta yağmur haritasının içinde mi. */
  bool wtIn( vec3 p ) {
    ${lv >= 2 ? /* glsl */ `
    vec2 uv = ( p.xz - rmAt.xy ) * vec2( rmAt.z, - rmAt.z ) + 0.5;
    return rmDim.y > 0.5 && all( greaterThan( uv, vec2( 0.004 ) ) ) && all( lessThan( uv, vec2( 0.996 ) ) );` : 'return false;'}
  }
  /** Zemin noktasının gördüğü gök (x, 1 açık) ve yağmurdan korunan payı (y). */
  vec2 wtGround( vec3 p ) {
    ${lv >= 3 ? /* glsl */ `
    vec2 q = p.xz + ( wtNoise2( ( p.xz + cameraPosition.xz ) * 1.1 ) - 0.5 ) * 0.7;
    // Hücreye oturtulan uçağın gölgesi (rmOff): kayma uçaktan uzaklaştıkça söner
    vec2 fix = rmFix * ( 1.0 - smoothstep( 1.0, 2.4, length( p.xz - rmOff.xy ) / sqrt( max( rmOff.z, 1e-6 ) ) ) );
    vec4 uv = ( vec4( p.xz, q ) + fix.xyxy - rmAt.xyxy ) * vec2( rmAt.z, - rmAt.z ).xyxy + 0.5;
    if ( wetK.w <= 0.0 || any( lessThan( uv, vec4( 0.004 ) ) ) || any( greaterThan( uv, vec4( 0.996 ) ) ) ) return vec2( 1.0, 0.0 );
    vec2 a = textureLod( rmShade, uv.xy, 0.0 ).rg;
    return vec2( mix( 1.0, a.r, wetK.w * wetK.x ), max( a.g, textureLod( rmShade, uv.zw, 0.0 ).g ) * wetK.w );` : 'return vec2( 1.0, wtCover( p, 0.4, 0.85, 5.0 ) );'}
  }
  ${lv >= 3 ? /* glsl */ `
  /**
   * Birikintiden yansıyan ışın bir uçağa ya da yapıya çarpıyor mu: yağmur haritasında nesnenin alt ve üst yüzeyi arasından geçerse.
   * Dönüş: x yansımanın payı (0 gök), y gövdenin açıklığı (altı koyu, üstü açık). Nesnenin yerini gösteren
   * katmanlarda (rmShade B) hücre hücre yürür: boş iri hücre tek adımda geçilir, dolu olanda ince katmana inilir; hiçbir hücre atlanmaz
   * (eşit adımlarla ince gövde atlanıyor, yansıma şerit şerit çıkıyordu). Hücreye giriş ve çıkış yüksekliği birlikte sayılır: ince kanat
   * arada kaçmaz.
   */
  vec2 wtHit( vec3 p, vec3 r ) {
    if ( wetK.w <= 0.0 ) return vec2( 0.0 );
    float j = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
    // Hücre hücre (rmShade 256²): o ışının başı, d metre başına ilerleme (hücre); tm haritadan, 24 m yükseklikten ya da 46 m'den çıkış
    // Işın hücreye oturtulan uçağın üstünden geçiyorsa (rmOff) başlangıcı da onunla kayar
    vec2 oc = p.xz - rmOff.xy;
    oc += r.xz * clamp( - dot( oc, r.xz ) / max( dot( r.xz, r.xz ), 1e-4 ), 0.0, 46.0 );
    vec2 o = ( ( p.xz + ( dot( oc, oc ) < rmOff.z ? rmFix : vec2( 0.0 ) ) - rmAt.xy ) * vec2( rmAt.z, - rmAt.z ) + 0.5 ) * 256.0;
    vec2 d = r.xz * vec2( rmAt.z, - rmAt.z ) * 256.0;
    d = mix( d, vec2( 1e-5 ), lessThan( abs( d ), vec2( 1e-5 ) ) );
    vec2 di = 1.0 / d;
    vec2 st = step( 0.0, d );
    vec2 ex = ( st * 254.0 + 1.0 - o ) * di;
    float tm = min( min( 46.0, 24.0 / max( r.y, 0.02 ) ), min( ex.x, ex.y ) );
    float s0 = 1.0 / ( 256.0 * rmAt.z );
    float t = s0 * 0.3;
    int l = 4;
    for ( int i = 0; i < 32; i ++ ) {
      if ( t > tm ) break;
      ivec2 c = ivec2( o + d * t ) >> l;
      vec2 e = ( vec2( ( c + ivec2( st ) ) << l ) - o ) * di;
      float n = min( e.x, e.y ) + s0 * 0.002;
      if ( texelFetch( rmShade, c, l ).b <= 0.0 ) {
        t = n;
        // Üst hücrenin dışına çıkınca iri katmana dönülür
        if ( l < 4 && any( notEqual( ivec2( o + d * t ) >> ( l + 1 ), c >> 1 ) ) ) l ++;
        continue;
      }
      if ( l > 0 ) {
        l --;
        continue;
      }
      vec2 uv = ( o + d * mix( t, n, j ) ) / 256.0;
      vec4 k = textureLod( rmKind, uv, 0.0 );
      if ( k.g > 0.0 ) {
        // Yapı içi dolu sayılır (B ≥ 2): hangarın ince duvarını atlayan ışın çatının altından geçip göğü göstermesin
        bool full = k.b >= 2.0;
        float low = full ? p.y - 0.1 : rmAt.w - k.g * rmDim.x - 0.06;
        float y1 = p.y + r.y * n;
        if ( y1 > low ) {
          float top = rmAt.w - textureLod( rmTex, uv, 0.0 ).r * rmDim.x;
          if ( p.y + r.y * t < top )
            return vec2( wetK.w * ( 1.0 - smoothstep( 24.0, 46.0, t ) ), ( full ? k.b - 2.0 : k.b ) * mix( 0.3, 0.75, clamp( ( y1 - low ) / max( top - low, 0.4 ), 0.0, 1.0 ) ) + 0.02 );
        }
      }
      t = n;
    }
    return vec2( 0.0 );
  }
  /** Suya düşen damlaların halkaları: yüzey eğimi (p metre). */
  vec2 wtRipple( vec2 p ) {
    vec2 g = vec2( 0.0 );
    for ( int k = 0; k < 2; k ++ ) {
      vec2 q = k == 0 ? p / 0.3 : vec2( p.x * 0.8 - p.y * 0.6, p.x * 0.6 + p.y * 0.8 ) / 0.42 + 7.3;
      vec2 c = floor( q );
      float h = wtHash( c + float( k ) * 31.7 );
      float tt = wetK.z * ( 1.3 + 0.7 * h ) + h * 17.0;
      float n = floor( tt );
      float a = tt - n;
      vec2 o = 0.3 + 0.4 * wtHash2( c + mod( n, 997.0 ) * 0.73 );
      vec2 d = q - c - o;
      float r = max( length( d ), 1e-3 );
      float w = ( r - a * 0.42 ) / 0.055;
      // Her hücrede her an damla yok: yağış azaldıkça seyrekleşir
      float on = step( fract( h * 7.7 + n * 0.618 ), 0.25 + 0.75 * wetK.y );
      g += d / r * w * exp( - w * w ) * ( 1.0 - a ) * ( 1.0 - smoothstep( 0.3, 0.5, max( abs( d.x ), abs( d.y ) ) ) ) * on;
    }
    return g * min( wetK.y * 2.0, 1.0 );
  }` : ''}
  ${noise ? /* glsl */ `
  /**
   * Düz yüzeyde su. q: yapıyla birlikte duran konum (m), w: ıslaklık, hold: su tutma payı, foot: pikselin yerdeki boyu (m).
   * Dönüş: x ıslanma (önce benek benek, sonra bütünüyle), y birikinti.
   */
  vec2 wtPool( vec2 q, float w, float hold, float foot ) {
    ${lv >= 2 ? /* glsl */ `
    float n = ${noise}( vec3( q / 9.0, 2.3 ) ) * 0.58 + ${noise}( vec3( q / 2.3 + 11.0, 5.7 ) ) * 0.28;
    n += 0.14 * ( foot < 0.4 ? mix( ${noise}( vec3( q / 0.55, 8.1 ) ), 0.5, smoothstep( 0.15, 0.4, foot ) ) : 0.5 );
    // Kururken önce yüksekte kalan yerler açılır, birikinti küçülerek en sona kalır
    float damp = smoothstep( 0.0, 0.2, w - 0.6 * ( 1.0 - n ) );
    float th = mix( 0.8, 0.585, smoothstep( 0.02, 0.6, w ) );
    float pud = hold * smoothstep( th, th + 0.035 + foot * 0.05, n ) * smoothstep( 0.02, 0.1, w );
    return vec2( damp, mix( pud, hold * 0.16 * smoothstep( 0.1, 0.7, w ), smoothstep( 0.9, 3.5, foot ) ) );` : /* glsl */ `
    return vec2( smoothstep( 0.05, 0.6, w ), 0.0 );`}
  }` : ''}
  /**
   * Süzülen su: p.x yola dik, p.y suyun gittiği yöne artan konum (m); lane şeritlerin aralığı, sp hızı. Her şeritte yer yer bir damla
   * iner, arkasında incelen iz bırakır. Dönüş: x yana eğim, y boyuna eğim, z su payı.
   */
  vec3 wtRun( vec2 p, float lane, float sp, float len, float foot ) {
    float id = floor( p.x / lane );
    vec2 h = wtHash2( vec2( id, 3.7 ) );
    float by = p.y * 3.1;
    float bi = floor( by );
    float bf = by - bi;
    float bend = ( mix( wtHash( vec2( id, bi ) ), wtHash( vec2( id, bi + 1.0 ) ), bf * bf * ( 3.0 - 2.0 * bf ) ) - 0.5 ) * 0.5 + ( h.x - 0.5 ) * 0.3;
    float dx = fract( p.x / lane ) - 0.5 - bend * 0.7;
    float L = len * ( 0.6 + 0.9 * h.y );
    float s = fract( ( p.y - sp * ( 0.55 + 0.9 * h.x ) * wetK.z ) / L + h.x * 7.0 );
    float head = smoothstep( 0.84, 0.92, s ) * ( 1.0 - smoothstep( 0.95, 1.0, s ) );
    float tail = s * s * ( 1.0 - smoothstep( 0.88, 0.96, s ) );
    // Pikselden ince şerit genişler ve solar: uzakta kıpırdamasın
    float w0 = mix( 0.08, 0.16, head );
    float w = max( w0, 0.8 * foot / lane );
    float a = exp( - dx * dx / ( w * w ) ) * max( head, tail * 0.65 ) * w0 / w;
    a *= ( 1.0 - smoothstep( lane * 0.3, lane * 0.8, foot ) ) * smoothstep( 0.05, 0.5, wetK.y * 0.7 + wetK.x * 0.3 );
    return vec3( - 1.5 * dx / w * a, ( tail - head ) * a * 0.35, a );
  }
  /**
   * Uçağın, topun, aracın üstündeki su. p, n cismin kendi ekseninde (m; burun +z, üst +y), g: xyz aynı eksende aşağısı, w hız (m/sn).
   * Dururken ve ağır ağır giderken damla damla aşağı süzülür. Hızlanınca hava, suyu 2–3 cm eninde uzun kollara yayıp kuyruğa sürer;
   * hız arttıkça koparıp alır, hızlı uçakta neredeyse yalnız ıslak parıltı kalır.
   * gr: su yüksekliğinin cisim eksenindeki eğimi. Dönüş: x süzülen su, y çarpan damla.
   */
  vec2 wtBody( vec3 p, vec3 n, vec4 g, float w, float foot, out vec3 gr ) {
    gr = vec3( 0.0 );
    vec2 o = vec2( 0.0 );
    ${lv >= 2 ? /* glsl */ `
    vec3 an = abs( n );
    float down = dot( n, g.xyz );
    float air = smoothstep( 7.0, 30.0, g.w );
    if ( air < 1.0 ) {
      // Yan yüzden aşağı süzülür: şerit boyuna eksende
      bool ax = an.x < an.z;
      float k = smoothstep( 0.45, 0.8, sqrt( max( 1.0 - down * down, 0.0 ) ) ) * ( 1.0 - smoothstep( 0.35, 0.75, down ) ) * ( 1.0 - air );
      vec3 r = wtRun( vec2( ax ? p.x : p.z, - p.y ), 0.13, 0.38, 0.95, foot ) * ( 0.85 * k * w );
      gr = ( ax ? vec3( 1.0, 0.0, 0.0 ) : vec3( 0.0, 0.0, 1.0 ) ) * r.x + vec3( 0.0, - 1.0, 0.0 ) * r.y;
      o.x = r.z;
    }
    if ( air > 0.0 ) {
      // Akışla kuyruğa: şerit enine (üst yüz) ya da dikey (yan yüz) eksende
      bool ax = an.x < an.y;
      float k = air * mix( 1.0, 0.1, smoothstep( 25.0, 180.0, g.w ) ) * ( 1.0 - smoothstep( 0.7, 0.97, an.z ) ) * w * wetK.y;
      float s = ax ? p.x : p.y;
      float f = - p.z - 4.2 * wetK.z;
      // Uzaktan: enli, belli belirsiz akan parıltı
      float wide = smoothstep( 0.5, 0.95, wtNoise( vec2( s / 0.15, f / 3.4 ) ) ) * ( 1.0 - smoothstep( 0.06, 0.16, foot ) );
      // Yakından: ince kollar. Piksel kolun enine yaklaşınca söner, uzakta kıpırdamaz
      float near = 1.0 - smoothstep( 0.006, 0.02, foot );
      float m = 0.0;
      if ( near > 0.0 ) {
        vec2 u = vec2( s / 0.026 + 1.6 * wtNoise( vec2( s * 2.7, f * 0.7 ) ), f / 1.3 );
        float a = wtNoise( u - vec2( 0.4, 0.0 ) );
        float b = wtNoise( u + vec2( 0.4, 0.0 ) );
        m = smoothstep( 0.45, 0.9, 0.5 * ( a + b ) ) * near;
        gr += ( ax ? vec3( 1.0, 0.0, 0.0 ) : vec3( 0.0, 1.0, 0.0 ) ) * ( ( b - a ) * near * k * 0.2 );
      }
      o.x += k * ( 0.3 * m + 0.22 * wide );
    }` : ''}
    ${lv >= 3 ? /* glsl */ `
    // Çarpan damla: üst yüzde küçük leke açılıp halkayla söner. Giden uçakta yok: hava damlayı yayıp sürükler
    float hit = smoothstep( 0.35, 0.75, - down ) * ( 1.0 - smoothstep( 3.0, 14.0, g.w ) ) * ( 1.0 - smoothstep( 0.012, 0.045, foot ) ) * wetK.y;
    if ( hit > 0.0 ) {
      vec2 q = ( an.z > an.y && an.z > an.x ? p.xy : an.x > an.y ? p.zy : p.xz ) / 0.17;
      vec2 c = floor( q );
      float h = wtHash( c + 5.3 );
      float tt = wetK.z * ( 1.6 + 1.2 * h ) + h * 23.0;
      float m = floor( tt );
      float a = ( tt - m ) * 3.2;
      vec2 e = q - c - ( 0.2 + 0.6 * wtHash2( c + mod( m, 997.0 ) * 0.61 ) );
      float rr = length( e );
      float ring = exp( - pow( ( rr - 0.24 * sqrt( a ) ) / 0.05, 2.0 ) ) * ( 1.0 - a );
      float dot0 = exp( - rr * rr / 0.006 ) * ( 1.0 - smoothstep( 0.0, 0.3, a ) );
      o.y = a < 1.0 ? hit * clamp( ring * 0.55 + dot0, 0.0, 1.0 ) * step( fract( h * 9.1 + m * 0.618 ), 0.4 + 0.6 * wetK.y ) : 0.0;
    }` : ''}
    return o;
  }
  /** Yüksekliğin cisim eksenindeki eğimiyle görüş uzayındaki normali eğ (dp: konumun ekran türevleri). */
  vec3 wtBend( vec3 nrm, vec3 gr, vec3 dpx, vec3 dpy, float face ) {
    vec2 dh = vec2( dot( gr, dpx ), dot( gr, dpy ) );
    vec3 sx = - dFdx( vViewPosition );
    vec3 sy = - dFdy( vViewPosition );
    vec3 r1 = cross( sy, nrm );
    vec3 r2 = cross( nrm, sx );
    float det = dot( sx, r1 ) * face;
    return normalize( abs( det ) * nrm - sign( det ) * ( dh.x * r1 + dh.y * r2 ) );
  }
`;

/**
 * Cismin ekseninde aşağısı ve hızı (vWtG) köşe gölgelendiricisinde: ortak satırlar ve atama. Hız yalnız uçakta (craft): park eden
 * (örneklenmiş) uçak durur; ötekilerin hızı en yakındaki kayıttan (wetAc), kaydı olmayan uzaktaki uçak hızlı sayılır: damla çizilmez.
 */
export const wetBodyVsPars = (craft: boolean): string => `
  varying vec4 vWtG;
  ${craft ? 'uniform vec4 wetAc[ 6 ];' : ''}
`;
export const wetBodyVs = (craft: boolean): string => /* glsl */ `
  {
    mat4 wtM = modelMatrix;
    #ifdef USE_INSTANCING
      wtM = modelMatrix * instanceMatrix;
    #endif
    vWtG = vec4( - normalize( vec3( wtM[ 0 ].y, wtM[ 1 ].y, wtM[ 2 ].y ) ), 0.0 );
    ${craft ? `#ifndef USE_INSTANCING
      vWtG.w = 250.0;
      float wtD = 900.0;
      for ( int i = 0; i < 6; i ++ ) {
        vec3 wd = wtM[ 3 ].xyz - wetAc[ i ].xyz;
        float wq = dot( wd, wd );
        if ( wq < wtD ) {
          wtD = wq;
          vWtG.w = wetAc[ i ].w;
        }
      }
    #endif` : ''}
  }
`;

/**
 * Yapı yüzeyleri (arch.ts COLOR'ın sonunda, hasar lekesinden önce; oradaki değişkenlerle). Yatay yüz: koyulaşma, su tabakası, birikinti;
 * dik yüz: duvar ıslanır, sacdan su süzülür. wtA: x su tabakası, y birikinti; wtN dünya normali, wtS eğim.
 */
export const archWet = (lv = wetLevel()): string => /* glsl */ `
    if ( wetK.x > 0.0 && archSnow > 0.0 ${lv >= 2 ? '' : '&& ! roofed '}&& s != 19 && s < 30 ) {
      vec3 wn = normalize( vAWN ) * ( gl_FrontFacing ? 1.0 : -1.0 );
      vec3 rp = vAPw - cameraPosition;
      wtN = wn;
      // Yüzey kodunun kendisi: beton parçanın üst yüzü yukarıda çatı keçesine çevrilir (s 9), hangarın tabanı levha sayılmazdı
      int sp = int( vSurf + 0.5 );
      bool paved = sp == 5 || sp == 12 || sp == 20 || sp == 24 || sp >= 13 && sp <= 15;
      bool low = paved || vPS.y < 0.35;
      if ( wn.y > 0.45 ) {
        // Yerdeki levha (pist, apron, yol ve üstündeki boyalar): su tutar. x ıslakken renk çarpanı, y su tabakası, z birikinti payı
        low = low && vAP.y < 1.8 && vPS.y < 1.6;
        wtLow = low ? 1.0 : 0.0;
        vec2 sh = low ? wtGround( rp ) : vec2( 1.0, wtCover( rp + wn * 0.5, 0.4, 0.85, 5.0 ) );
        // Üstü kapalı parça (structures.ts markShelter): haritanın dışında bütünüyle kuru
        if ( roofed ) sh.y = wtIn( rp ) ? min( sh.y + 1.0 - wetK.w, 1.0 ) : 1.0;
        wtV = sh.x;
        float w = wetK.x * ( 1.0 - sh.y );
        vec3 k = s >= 13 && s <= 15 || s == 5 ? vec3( 0.64, 0.44, 1.0 )
          : s == 9 || s == 10 ? vec3( 0.7, 0.45, 0.8 )
          : s == 12 ? vec3( 0.78, 0.05, 0.0 )
          : s == 20 ? vec3( 0.86, 0.42, 1.0 )
          : s == 24 ? vec3( 0.7, 0.35, 0.45 )
          : s == 8 ? vec3( 0.66, 0.4, 0.0 )
          : s == 7 || s == 17 || s == 21 ? vec3( 0.85, 0.55, 0.0 )
          : s == 16 || s == 18 || s == 23 ? vec3( 0.74, 0.2, 0.0 )
          : vec3( low ? 0.66 : 0.78, 0.35, low ? 1.0 : 0.0 );
        vec2 pl2 = wtPool( vAP.xz, w, k.z * smoothstep( 0.975, 0.995, wn.y ), wtFoot );
        float dk = mix( 1.0, k.x, pl2.x ) * ( 1.0 - 0.28 * pl2.y );
        float lum = dot( c, vec3( 0.299, 0.587, 0.114 ) );
        // Islak beton ve toprağın rengi biraz doyar; ot kapalı havada solgunlaşır
        c = max( mix( vec3( lum ), c, 1.0 + ( s == 12 ? - 0.2 : 0.15 ) * pl2.x ), vec3( 0.0 ) ) * dk;
        wtA = vec2( k.y * pl2.x, pl2.y );
        ${lv >= 3 ? /* glsl */ `
        float near = 1.0 - smoothstep( 0.02, 0.075, wtFoot );
        if ( near > 0.0 ) {
          // Pürüzlü ıslak beton yansımayı kırar, birikinti düzdür; ikisinde de damla halkaları
          vec2 rough = vec2( aNoise( vAP * 7.0 ), aNoise( vAP * 7.0 + 19.0 ) ) - 0.5;
          wtS = rough * ( 0.16 * ( 1.0 - pl2.y ) * near );
          if ( wetK.y > 0.01 && wtFoot < 0.06 ) wtS += wtRipple( vAP.xz ) * ( ( 0.05 + 0.2 * pl2.y ) * ( 1.0 - smoothstep( 0.02, 0.06, wtFoot ) ) * near );
        }` : ''}
      } else if ( paved && vAP.y - vPL.y < 0.7 && ( vPS.y < 0.32 && vAP.y - vPL.y + vPS.y < 0.75
        || vAP.y - vPL.y + vPS.y < 1.35 && max( vPS.x, vPS.z ) > 3.0 && ( vPS.y < 0.5 || min( vPS.x, vPS.z ) > 1.0 ) ) ) {
        // Yerdeki levhanın (pist, apron) kenarı: ıslak toprak banket; dik ve gölgede kalınca açık yansımanın yanında kara şerit gibi duruyordu
        c = mix( c, vec3( 0.1, 0.105, 0.062 ), 0.85 * wetK.x );
        aBump += vec3( 0.0, 1.8 * wetK.x, 0.0 );
      } else {
        // Rüzgâra bakan duvar daha çok ıslanır; saçağın altı kuru
        float w = wetK.x * ( 1.0 - wtCover( rp + wn * 0.6, 0.5, 1.2, 1.3 ) ) * clamp( 0.72 - 0.35 * dot( wn, vec3( 0.949, 0.0, 0.316 ) ), 0.0, 1.0 );
        if ( roofed ) w *= wtIn( rp ) ? wetK.w : 0.0;
        bool sheet = s == 7 || s == 17 || s == 21 || s == 11 || s == 0;
        float edge = ${lv >= 2 ? 'aNoise( vec3( ( xFace ? vAP.z : vAP.x ) * 1.1, vAP.y * 0.45, 6.0 ) )' : '0.5'};
        float dm = smoothstep( 0.1, 0.4, w - 0.25 * edge );
        c *= mix( 1.0, win.x > 0.5 ? 1.0 : sheet ? 0.88 : 0.74, dm );
        wtA.x = ( sheet || win.x > 0.5 ? 0.5 : 0.1 ) * dm;
        ${lv >= 2 ? /* glsl */ `
        if ( sheet || win.x > 0.5 ) {
          vec3 r = wtRun( vec2( xFace ? vAP.z : vAP.x, - vAP.y ), 0.16, 0.5, 1.1, wtFoot ) * dm;
          wtR = r.z;
          vec3 la = normalize( cross( wn, vec3( 0.0, 1.0, 0.0 ) ) );
          aBump += - la * r.x * 0.5 * ( dot( la, xFace ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 ) ) < 0.0 ? -1.0 : 1.0 );
          c *= 1.0 - 0.12 * r.z;
        }` : ''}
      }
    }
`;

/** archWet'ten önce, dalların dışında: ışık aşamasında da okunan değerler ve pikselin boyu. */
export const ARCH_WET_VARS = /* glsl */ `
  vec2 wtA = vec2( 0.0 );
  vec2 wtS = vec2( 0.0 );
  vec3 wtN = vec3( 0.0, 1.0, 0.0 );
  float wtR = 0.0;
  float wtV = 1.0;
  float wtLow = 0.0;
  float wtFoot = max( length( fwidth( vAP ) ) * 0.7, 1e-4 );
`;

/**
 * Islak yüzeyin yansıması. P: dünya konumu (kameraya göre), N: dünya normali (eğimli), A: su tabakası ve birikinti. Dönen renk dolaylı
 * ışığa eklenir. Güneşin parıltısı ayrı (wetSun): gölge ve bulut onu keser. G: yerdeki yüzey (yansıma ışını yalnız yerden atılır; kemer
 * çatı kendi kendini görüp kar gibi beneklenirdi).
 */
export const wetLook = (P: string, N: string, A: string, G = 'true', lv = wetLevel()): string => /* glsl */ `
  {
    vec3 wV = normalize( ${P} );
    vec3 wNn = ${N};
    vec3 wRr = reflect( wV, wNn );
    float wF = wtFres( - dot( wV, wNn ) ) * mix( ${A}.x, 1.0, ${A}.y );
    vec3 wUp = atmoZenith;
    vec3 wSky = mix( wUp * 0.16, ${lv >= 2 ? 'atmoSky( normalize( vec3( wRr.x, abs( wRr.y ) + 0.02, wRr.z ) ) )' : 'wUp'}, smoothstep( - 0.12, 0.08, wRr.y ) );
    ${lv >= 3 ? `if ( wF > 0.012 && wNn.y > 0.7 && ${G} ) {
      vec2 wH = wtHit( ${P} + vec3( 0.0, 0.03, 0.0 ), wRr );
      wSky = mix( wSky, wUp * wH.y, wH.x * mix( 0.8, 1.0, ${A}.y ) );
    }` : ''}
    reflectedLight.indirectDiffuse += wSky * wF;
  }
`;

/** Güneşin ıslak yüzeydeki parıltısı: doğrudan ışığa eklenir (gölgeden önce). */
export const wetSun = (P: string, N: string, A: string): string => /* glsl */ `
  #if NUM_DIR_LIGHTS > 0
    if ( ${A}.x + ${A}.y > 0.0 ) {
      vec3 wV = normalize( ${P} );
      vec3 wL = normalize( ( vec4( directionalLights[ 0 ].direction, 0.0 ) * viewMatrix ).xyz );
      vec3 wNn = ${N};
      float wSh = mix( 40.0, 420.0, ${A}.y );
      reflectedLight.directDiffuse += directionalLights[ 0 ].color * wetSunK * ( pow( max( dot( reflect( wV, wNn ), wL ), 0.0 ), wSh ) * wSh * 0.02
        * wtFres( - dot( wV, wNn ) ) * mix( ${A}.x, 1.0, ${A}.y ) );
    }
  #endif
`;

/** Zemin (groundMaterial.ts LAND'in sonunda): ıslak ot koyulaşır ve solar, çıplak toprak ve sürülmüş tarla belirgin koyu. */
export const GROUND_WET = /* glsl */ `
  float wtV = 1.0;
  if ( wetK.x > 0.0 && gW < 0.5 ) {
    wtV = wtGround( vCloudW - cameraPosition ).x;
    float wl = dot( diffuseColor.rgb, vec3( 0.299, 0.587, 0.114 ) );
    float bare = smoothstep( - 0.01, 0.04, diffuseColor.r - diffuseColor.g );
    diffuseColor.rgb = max( mix( vec3( wl ), diffuseColor.rgb, 1.0 + wetK.x * mix( - 0.16, 0.1, bare ) ), vec3( 0.0 ) ) * ( 1.0 - wetK.x * mix( 0.31, 0.36, bare ) );
  }
`;

/**
 * Ağaç, çalı ve kaya: ıslanınca altındaki otla birlikte koyulaşır, rengi biraz solar (yoksa yağmurda orman parlıyordu). Ayrı sürümü yok,
 * tek çarpım: kuruyken etkisiz. linkSnow gibi renk işlemlerinden sonra çağrılır.
 */
export function wetPlant(shader: { uniforms: Record<string, THREE.IUniform>; fragmentShader: string }, dark = 0.26): void {
  shader.uniforms.wetK = wetU.wetK;
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform vec4 wetK;')
    .replace('#include <alphamap_fragment>', /* glsl */ `
      diffuseColor.rgb = mix( diffuseColor.rgb, vec3( dot( diffuseColor.rgb, vec3( 0.299, 0.587, 0.114 ) ) ), 0.16 * wetK.x ) * ( 1.0 - ${dark.toFixed(2)} * wetK.x );
      #include <alphamap_fragment>`);
}

/** Çöl zemini: kum ve kaya ıslanınca koyulaşır, rengi doyar. */
export const DESERT_WET = /* glsl */ `
  if ( wetK.x > 0.0 ) {
    float wl = dot( diffuseColor.rgb, vec3( 0.299, 0.587, 0.114 ) );
    diffuseColor.rgb = max( mix( vec3( wl ), diffuseColor.rgb, 1.0 + 0.15 * wetK.x ), vec3( 0.0 ) ) * ( 1.0 - 0.32 * wetK.x );
  }
`;

/** Şehir yolu: asfalt koyulaşır, su tekerlek izlerinde ve kenarda birikir. */
export const ROAD_WET = /* glsl */ `
  vec2 wtA = vec2( 0.0 );
  float wtV = 1.0;
  float wtFoot = max( length( fwidth( vRW.xz ) ) * 0.7, 1e-4 );
  if ( wetK.x > 0.0 ) {
    vec2 sh = wtGround( vCloudW - cameraPosition );
    wtV = sh.x;
    float u = abs( vRoad.x );
    float tar = 1.0 - smoothstep( 3.5, 3.7, u );
    float rut = max( 1.0 - smoothstep( 0.3, 0.9, abs( u - 1.5 ) ), smoothstep( 2.7, 3.4, u ) );
    vec2 pl = wtPool( vRW.xz, wetK.x * ( 1.0 - sh.y ), tar * ( 0.35 + 0.65 * rut ), wtFoot );
    float wl = dot( diffuseColor.rgb, vec3( 0.299, 0.587, 0.114 ) );
    diffuseColor.rgb = max( mix( vec3( wl ), diffuseColor.rgb, 1.0 + 0.15 * pl.x ), vec3( 0.0 ) ) * mix( 1.0, 0.6, pl.x ) * ( 1.0 - 0.25 * pl.y );
    wtA = vec2( 0.4 * tar * pl.x, pl.y );
  }
`;
