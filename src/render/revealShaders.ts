// Yılbaşı hangarının gölgelendiricileri (render/reveal.ts). Işık pişmiş: her yüzey dokuz kanal taşır (arkadan öne altı lamba
// sırası, ay, süsler, küçük ortam ışıkları), gölgelendirici bunları o anki ağırlıklarla toplar. Parlak yüzeylerde tavan
// lambalarının yansıması hesaplanır: yansıyan ışın lambaların düzlemini keser, en yakın lambanın sırası yanıksa orası parlar.

/** Lamba sıralarının yeri (oyun ekseni: z önde artı), lambaların x'i. hangar.py ROWS ve LAMP_X ile aynı. */
export const ROW_Z = [-34, -23, -12, -1, 10, 21];
export const LAMP_X = [-18, -6, 6, 18];
export const lampY = (x: number): number => (Math.abs(x) < 10 ? 10.2 : 9.5);

/** Pişmiş ışığın toplanması ve lamba yansıması. Kanallar karekökle yazılı (koyuda ince basamak). */
const LIGHT = /* glsl */ `
  uniform float uRow[ 6 ];
  /** Ay, süsler, küçük ortam ışıkları (kanal ölçeği içinde). */
  uniform vec3 uAmb;
  const vec3 C_ROW = vec3( 1.0, 0.94, 0.84 );
  const vec3 C_MOON = vec3( 0.36, 0.56, 1.0 );
  const vec3 C_DECO = vec3( 1.0, 0.70, 0.40 );
  const vec3 C_PRAC = vec3( 1.0, 0.72, 0.42 );
  /** Yüzeyin parlaklık payı (pozlama ayrı). */
  const float GAIN = 2.3;
  vec3 ambLight( vec3 c ) {
    c *= c;
    return C_MOON * ( c.x * uAmb.x ) + C_DECO * ( c.y * uAmb.y ) + C_PRAC * ( c.z * uAmb.z );
  }
  vec3 bakedLight( vec3 a, vec3 b, vec3 c ) {
    a *= a;
    b *= b;
    return C_ROW * ( a.x * uRow[ 0 ] + a.y * uRow[ 1 ] + a.z * uRow[ 2 ] + b.x * uRow[ 3 ] + b.y * uRow[ 4 ] + b.z * uRow[ 5 ] ) + ambLight( c );
  }
`;

const GLOSS = /* glsl */ `
  /** Ortalama ışık: tavan ve zemin tarafı. */
  uniform vec3 uEnvUp;
  uniform vec3 uEnvDn;
  /** P'den R yönüne bakınca görünen tavan lambası; g parlaklık (0 mat, 1 ayna). */
  vec3 lampGlint( vec3 P, vec3 R, float g ) {
    if ( R.y < 0.03 ) return vec3( 0.0 );
    float t = ( 10.0 - P.y ) / R.y;
    vec2 q = P.xz + R.xz * t;
    float k = clamp( floor( ( q.y + 34.0 ) / 11.0 + 0.5 ), 0.0, 5.0 );
    float m = clamp( floor( ( q.x + 18.0 ) / 12.0 + 0.5 ), 0.0, 3.0 );
    vec2 d = q - vec2( m * 12.0 - 18.0, k * 11.0 - 34.0 );
    float rough = 1.0 - g;
    float s = 0.42 + t * ( 0.015 + 0.42 * rough * rough );
    return C_ROW * ( uRow[ int( k ) ] * exp( - dot( d, d ) / ( s * s ) ) * min( 9.0, 3.2 / ( s * s ) ) );
  }
  vec3 envAt( vec3 R, float g ) {
    float w = 0.12 + 0.7 * ( 1.0 - g );
    return mix( uEnvDn, uEnvUp, smoothstep( - w, w, R.y ) );
  }
`;

// ------------------------------------------------------------------ hangarın yüzeyleri

/** Köşe ışıklı küçük parçalar (VERTEX) ya da ışık haritalı gövde. */
export const HALL_VS = /* glsl */ `
  attribute vec4 color;
  #ifdef VERTEX_LIT
    attribute vec3 color_1;
    attribute vec3 color_2;
    attribute vec3 color_3;
    ${LIGHT}
    varying vec3 vLit;
  #else
    varying vec2 vMap;
  #endif
  varying vec4 vCol;
  varying vec3 vPos;
  varying vec3 vNor;
  void main() {
    vec4 w = modelMatrix * vec4( position, 1.0 );
    vPos = w.xyz;
    vNor = mat3( modelMatrix ) * normal;
    vCol = color;
    #ifdef VERTEX_LIT
      vLit = bakedLight( color_1, color_2, color_3 );
    #else
      vMap = uv;
    #endif
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`;

export const HALL_FS = /* glsl */ `
  ${LIGHT}
  ${GLOSS}
  #ifdef VERTEX_LIT
    varying vec3 vLit;
  #else
    varying vec2 vMap;
    uniform sampler2D uA;
    uniform sampler2D uB;
    uniform sampler2D uC;
  #endif
  varying vec4 vCol;
  varying vec3 vPos;
  varying vec3 vNor;
  void main() {
    #ifdef VERTEX_LIT
      vec3 lit = vLit;
    #else
      vec3 lit = bakedLight( texture2D( uA, vMap ).rgb, texture2D( uB, vMap ).rgb, texture2D( uC, vMap ).rgb );
    #endif
    vec3 col = vCol.rgb * lit * GAIN;
    float g = vCol.a;
    if ( g > 0.12 ) {
      vec3 N = normalize( vNor ) * ( gl_FrontFacing ? 1.0 : -1.0 );
      vec3 V = normalize( vPos - cameraPosition );
      vec3 R = reflect( V, N );
      float f = 0.04 + 0.5 * pow( 1.0 - max( dot( - V, N ), 0.0 ), 5.0 );
      // Boyanın cilası renksiz, cam top ve madenin yansıması yarı yarıya kendi renginde
      vec3 spec = mix( vec3( f ), vCol.rgb * 0.5 + 0.06, smoothstep( 0.45, 0.9, g ) );
      // Parlak toplarda ampullerin dağınık pırıltısı
      float spark = pow( abs( sin( R.x * 9.0 + 0.4 ) * sin( R.y * 11.0 + 1.3 ) * sin( R.z * 10.0 + 2.1 ) ), 14.0 ) * smoothstep( 0.5, 0.9, g );
      col += spec * g * ( lampGlint( vPos, R, g ) + envAt( R, g ) + C_DECO * ( spark * 5.0 * min( uAmb.y, 1.0 ) ) );
    }
    gl_FragColor = vec4( col, 1.0 );
  }
`;

/** Kendinden ışıklı parçalar: lamba diski, yıldızlar, rakamların yüzü, ofisin camları. uGain: kanalın ağırlığı × güç. */
export const GLOW_VS = /* glsl */ `
  attribute vec4 color;
  varying vec3 vCol;
  varying vec3 vPos;
  void main() {
    vCol = color.rgb;
    vec4 w = modelMatrix * vec4( position, 1.0 );
    vPos = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`;
export const GLOW_FS = /* glsl */ `
  uniform vec3 uGain;
  uniform float uOff;
  varying vec3 vCol;
  varying vec3 vPos;
  void main() {
    gl_FragColor = vec4( vCol * ( uGain + uOff ), 1.0 );
  }
`;

/** Camların ardındaki gece: koyu gök, yıldızlar, karlı ağaç dizisi, üç katman kar. Bakış yönünden çizilir (sonsuz uzak). */
export const NIGHT_FS = /* glsl */ `
  uniform float uTime;
  uniform float uNight;
  varying vec3 vCol;
  varying vec3 vPos;
  float h1( vec2 p ) { return fract( sin( dot( p, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
  float flakes( vec2 p, float n ) {
    vec2 i = floor( p );
    vec2 f = fract( p ) - 0.5;
    float a = h1( i + n );
    float b = h1( i + n + 7.7 );
    float d = length( f - vec2( ( a - 0.5 ) * 0.7 + 0.12 * sin( uTime * ( 0.6 + b ) + a * 20.0 ), ( b - 0.5 ) * 0.6 ) );
    return step( 0.35, a ) * ( 1.0 - smoothstep( 0.05, 0.13, d ) );
  }
  void main() {
    vec3 dir = normalize( vPos - cameraPosition );
    float az = atan( dir.x, - dir.z );
    float el = dir.y / max( length( dir.xz ), 1e-3 );
    vec3 sky = mix( vec3( 0.030, 0.052, 0.098 ), vec3( 0.010, 0.018, 0.042 ), clamp( el * 1.6, 0.0, 1.0 ) );
    vec2 sc = vec2( az, el ) * 42.0;
    vec2 si = floor( sc );
    float st = h1( si );
    sky += step( 0.93, st ) * ( 1.0 - smoothstep( 0.03, 0.10, length( fract( sc ) - 0.5 ) ) ) * ( 0.25 + 0.75 * h1( si + 3.0 ) ) * vec3( 0.5, 0.6, 0.8 );
    float tr = 0.0;
    for ( int i = 0; i < 2; i ++ ) {
      float fi = float( i );
      float q = az * ( 30.0 + 16.0 * fi );
      float c = floor( q );
      float top = 0.045 + 0.02 * fi + 0.07 * h1( vec2( c, fi ) );
      tr = max( tr, step( el, top * ( 1.0 - abs( fract( q ) - 0.5 ) * 1.5 ) ) );
    }
    sky = mix( sky, vec3( 0.010, 0.017, 0.030 ), tr );
    float s = 0.0;
    for ( int i = 0; i < 3; i ++ ) {
      float fi = float( i );
      float k = 15.0 + 11.0 * fi;
      s += flakes( vec2( az * k + uTime * ( 0.10 - 0.05 * fi ), el * k + uTime * ( 1.25 - 0.2 * fi ) ), fi * 13.0 ) * ( 0.65 - 0.17 * fi );
    }
    sky += s * vec3( 0.22, 0.28, 0.38 );
    gl_FragColor = vec4( sky * uNight, 1.0 );
  }
`;

// ------------------------------------------------------------------ zemin

export const FLOOR_VS = /* glsl */ `
  varying vec2 vMap;
  varying vec3 vPos;
  void main() {
    vMap = uv;
    vec4 w = modelMatrix * vec4( position, 1.0 );
    vPos = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`;

/**
 * Cilalı beton: plakalar ve derzler, aşınmış boya çizgileri, uçağın altında döner tabla (baklavalı sac, ikaz halkası), çevresinde
 * nadirlik renginde ışıklı halka. Uçağın gölgesi dört lambadan ayrı düşer (uShadow: arka sol, arka sağ, ön, tepe) ve yalnız o
 * lambanın sırasını keser. MIRROR: hangarın yansıması (bulanıklığı cilaya göre), yoksa yalnız lambaların parıltısı.
 */
export const FLOOR_FS = /* glsl */ `
  ${LIGHT}
  ${GLOSS}
  varying vec2 vMap;
  varying vec3 vPos;
  uniform sampler2D uA;
  uniform sampler2D uB;
  uniform sampler2D uC;
  uniform sampler2D uTile;
  uniform sampler2D uShadow;
  uniform float uShadowExt;
  uniform float uR;
  uniform float uYaw;
  uniform vec3 uTint;
  uniform float uRing;
  uniform vec3 uBlob[ 6 ];
  #ifdef MIRROR
    uniform sampler2D uMirror;
    uniform mat4 uMirrorM;
  #endif
  const vec3 YELLOW = vec3( 0.50, 0.27, 0.035 );
  const vec3 WHITE = vec3( 0.56, 0.55, 0.51 );

  /** Kenarı piksele göre yumuşak çizgi: d merkezden uzaklık, w yarı en. */
  float line( float d, float w ) {
    float a = fwidth( d ) * 0.75;
    return ( 1.0 - smoothstep( w - a, w + a, abs( d ) ) ) * min( 1.0, w * 2.0 / max( a, 1e-5 ) );
  }
  float tread( vec2 p ) {
    vec2 i = floor( p );
    vec2 f = fract( p ) - 0.5;
    float s = mod( i.x + i.y, 2.0 ) * 2.0 - 1.0;
    vec2 q = vec2( f.x + s * f.y, f.y - s * f.x ) * 0.7071;
    return 1.0 - smoothstep( 0.34, 0.46, length( q * vec2( 1.0, 3.4 ) ) );
  }
  vec4 shadeAt( vec2 p, float lod ) {
    vec2 u = vec2( p.x, - p.y ) / ( 2.0 * uShadowExt ) + 0.5;
    return textureLod( uShadow, clamp( u, 0.002, 0.998 ), lod );
  }
  void main() {
    vec2 p = vPos.xz;
    vec3 V = normalize( vPos - cameraPosition );
    float dist = length( vPos - cameraPosition );
    float r = length( p );

    // ---- beton
    vec4 t1 = texture2D( uTile, p / 8.0 );
    vec4 t2 = texture2D( uTile, vec2( p.y, - p.x ) / 27.0 + 0.31 );
    float tone = 0.62 + 0.55 * t1.r * ( 0.55 + 0.9 * t2.r );
    vec3 alb = vec3( 0.205, 0.207, 0.200 ) * tone;
    float gl = clamp( 0.30 + 0.55 * t2.g + 0.35 * ( t1.g - 0.5 ), 0.0, 1.0 );
    vec2 cell = floor( p / 5.5 );
    alb *= 0.94 + 0.12 * fract( sin( dot( cell, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
    vec2 jp = ( abs( fract( p / 5.5 + 0.5 ) - 0.5 ) ) * 5.5;
    float joint = max( line( jp.x, 0.012 ), line( jp.y, 0.012 ) );
    // ---- boya: kılavuz çizgisi, bölme kenarları
    float wear = smoothstep( 0.30, 0.62, t1.r * 0.6 + t2.r * 0.5 + 0.12 * t1.b );
    float clear = smoothstep( uR + 0.75, uR + 0.8, r );
    float guide = line( p.x, 0.075 ) * clear;
    alb = mix( alb, YELLOW, guide * wear );
    float side = line( abs( p.x ) - 15.6, 0.06 );
    alb = mix( alb, WHITE, side * wear );
    // Sol ve sağ kenarda eğik ikaz taraması
    float hz = step( 16.0, abs( p.x ) ) * step( abs( p.x ), 16.55 );
    alb = mix( alb, mix( vec3( 0.03 ), YELLOW, smoothstep( 0.46, 0.54, abs( fract( ( p.x + p.y ) / 1.1 ) - 0.5 ) * 2.0 ) ), hz * wear * 0.9 );
    alb *= 1.0 - 0.72 * joint;
    gl *= 1.0 - 0.8 * joint;

    // ---- döner tabla
    float onT = 1.0 - smoothstep( uR - fwidth( r ), uR + fwidth( r ), r );
    if ( onT > 0.0 ) {
      float cs = cos( uYaw );
      float sn = sin( uYaw );
      vec2 q = vec2( p.x * cs - p.y * sn, p.x * sn + p.y * cs );
      float ang = atan( q.x, q.y );
      float tr = tread( q / 0.17 );
      float far = smoothstep( 0.06, 0.02, fwidth( q.x ) );
      vec3 steel = vec3( 0.125, 0.135, 0.132 ) * ( 0.72 + 0.5 * t1.r ) * mix( 1.06, 0.82 + 0.55 * tr, far );
      float sg = clamp( 0.45 + 0.35 * t2.g + 0.18 * tr * far, 0.0, 1.0 );
      // Sekiz dilim ve göbek
      float sec = abs( fract( ang / 0.785398 + 0.5 ) - 0.5 ) * 0.785398 * r;
      float seam = max( line( sec, 0.014 ) * step( 0.9, r ), max( line( r - 0.9, 0.016 ), line( r - uR * 0.62, 0.014 ) ) );
      steel *= 1.0 - 0.7 * seam;
      float band = smoothstep( uR - 0.40, uR - 0.39, r );
      float stripe = smoothstep( 0.47, 0.53, abs( fract( ang * floor( uR * 5.0 ) / 3.14159265 + ( uR - r ) * 0.9 ) - 0.5 ) * 2.0 );
      steel = mix( steel, mix( vec3( 0.022 ), YELLOW * 1.12, stripe ) * ( 0.75 + 0.4 * t1.r ), band );
      alb = mix( alb, steel, onT );
      gl = mix( gl, mix( sg, 0.5, band ), onT );
    }
    float gap = line( r - uR - 0.035, 0.03 );
    alb *= 1.0 - 0.9 * gap;
    gl *= 1.0 - gap;

    // ---- ışık: pişmiş kanallar, uçağın gölgesi yalnız kendi sırasını keser
    vec3 a = texture2D( uA, vMap ).rgb;
    vec3 b = texture2D( uB, vMap ).rgb;
    vec3 c = texture2D( uC, vMap ).rgb;
    a *= a;
    b *= b;
    float e = 0.16;
    vec4 sh = ( shadeAt( p + vec2( e, e ), 1.6 ) + shadeAt( p + vec2( - e, e ), 1.6 ) + shadeAt( p + vec2( e, - e ), 1.6 ) + shadeAt( p - vec2( e, e ), 1.6 ) ) * 0.25;
    vec4 wide = shadeAt( p, 5.0 );
    float ao = mix( 0.30, 1.0, smoothstep( 0.0, 1.0, wide.a ) );
    for ( int i = 0; i < 6; i ++ ) {
      vec2 d = ( p - uBlob[ i ].xy ) / uBlob[ i ].z;
      ao *= 1.0 - 0.5 * exp( - dot( d, d ) * 1.5 );
    }
    float back = a.z * uRow[ 2 ] * mix( 0.16, 1.0, ( sh.r + sh.g ) * 0.5 ) + a.y * uRow[ 1 ] * mix( 0.45, 1.0, ( sh.r + sh.g ) * 0.5 ) + a.x * uRow[ 0 ];
    float top = b.x * uRow[ 3 ] * mix( 0.14, 1.0, sh.a );
    float front = b.y * uRow[ 4 ] * mix( 0.16, 1.0, sh.b ) + b.z * uRow[ 5 ] * mix( 0.5, 1.0, sh.b );
    vec3 lit = C_ROW * ( back + top + front ) + ambLight( c );
    vec3 col = alb * lit * ( GAIN * ao );

    // ---- cila: yansıma sıyırarak bakınca güçlenir
    vec3 N = normalize( vec3( ( t1.b - 0.5 ) * 0.028, 1.0, ( t2.b - 0.5 ) * 0.028 ) );
    vec3 R = reflect( V, N );
    float nv = max( - V.y, 0.0 );
    float f = ( 0.035 + 0.75 * pow( 1.0 - nv, 4.0 ) ) * mix( 0.25, 1.0, gl );
    #ifdef MIRROR
      vec4 mp = uMirrorM * vec4( vPos, 1.0 );
      vec2 mu = mp.xy / mp.w + ( vec2( t1.b, t2.b ) - 0.5 ) * 0.010;
      float lod = mix( 4.2, 1.3, gl ) + smoothstep( 8.0, 40.0, dist );
      // Yansıyan ışık uzadıkça dikey dağılır (cilalı betonun ışık sütunları)
      vec3 m = ( textureLod( uMirror, mu, lod ).rgb * 2.0 + textureLod( uMirror, mu + vec2( 0.0, 0.016 ), lod + 0.6 ).rgb + textureLod( uMirror, mu - vec2( 0.0, 0.016 ), lod + 0.6 ).rgb ) * 0.25;
      col += m * f;
    #else
      col += ( lampGlint( vPos, R, gl * 0.75 ) * 0.5 + envAt( R, gl ) ) * f * mix( 0.5, 1.0, wide.a );
    #endif

    // ---- nadirlik halkası: en son yanar, çevresine ışık verir
    float rr = r - uR - 0.2;
    float ring = line( rr, 0.032 );
    float halo = exp( - abs( rr ) * 2.6 ) * 0.5 + exp( - abs( rr ) * 0.8 ) * 0.06;
    col += uTint * uRing * ( ring * 2.6 + alb * halo * 4.0 * ( r < uR ? 0.8 : 1.0 ) );
    gl_FragColor = vec4( col, 1.0 );
  }
`;

// ------------------------------------------------------------------ ampuller, ışık konileri, toz

/**
 * Ampul: kameraya dönük dörtgen (örnek: yer, renk, yarıçap/evre/sıra). Uzakta bir pikselin altına inmez, yerine söner. uWave: yanma
 * dalgası (0 hiçbiri, 1 hepsi); dalga ampulün sırasına (iPar.z) gelince yanar.
 */
export const BULB_VS = /* glsl */ `
  attribute vec3 iPos;
  attribute vec3 iCol;
  attribute vec4 iPar;
  uniform vec3 uShift[ 6 ];
  uniform float uPx;
  uniform float uWave;
  uniform float uTime;
  varying vec3 vCol;
  varying vec2 vQ;
  varying float vOn;
  void main() {
    vec3 p = iPos;
    if ( iPar.w >= 0.0 ) p += uShift[ int( iPar.w + 0.5 ) ];
    vec4 hv = viewMatrix * vec4( p, 1.0 );
    float depth = max( - hv.z, 0.2 );
    float px = uPx * depth;
    float r = max( iPar.x * 0.75, px * 0.85 );
    float k = iPar.x * 0.75 / r;
    float on = smoothstep( 0.0, 0.05, uWave * 1.05 - iPar.z );
    // Yavaş nefes, arada kısa bir göz kırpma
    float tw = 0.84 + 0.16 * sin( uTime * ( 0.9 + iPar.y * 1.4 ) + iPar.y * 40.0 );
    tw *= 1.0 - 0.55 * step( 0.965, fract( uTime * ( 0.07 + iPar.y * 0.09 ) + iPar.y * 7.0 ) );
    // Yanarken bir an parlar
    tw += 1.6 * on * ( 1.0 - smoothstep( 0.0, 0.16, uWave * 1.05 - iPar.z ) );
    vOn = on * tw * mix( 0.25, 1.0, clamp( k * k * 1.3, 0.0, 1.0 ) );
    vCol = iCol;
    vQ = position.xy * 2.0;
    hv.xyz *= max( depth - 0.12, 0.1 ) / depth;
    hv.xy += position.xy * 2.0 * r * 4.6 * step( 0.001, on );
    gl_Position = projectionMatrix * hv;
  }
`;
export const BULB_FS = /* glsl */ `
  varying vec3 vCol;
  varying vec2 vQ;
  varying float vOn;
  void main() {
    float d = length( vQ ) * 4.6;
    float core = 1.0 - smoothstep( 0.55, 1.15, d );
    float halo = exp( - d * d * 0.34 ) * 0.20 * ( 1.0 - smoothstep( 3.4, 4.6, d ) );
    vec3 c = mix( vCol, vec3( 1.0, 0.94, 0.84 ), core * 0.45 ) * core * 5.0 + vCol * halo * 2.4;
    gl_FragColor = vec4( c * vOn, 1.0 );
  }
`;

/** Projektörün havadaki ışığı: aşağı açılan koni, kenarına sıyırarak bakınca söner. */
export const CONE_VS = /* glsl */ `
  attribute vec3 iAt;
  uniform float uRow[ 6 ];
  varying vec3 vN;
  varying vec3 vP;
  varying float vH;
  varying float vW;
  void main() {
    vec3 p = position;
    vH = - position.y / 9.6;
    vN = normal;
    int k = int( floor( ( iAt.z + 34.0 ) / 11.0 + 0.5 ) );
    vW = uRow[ k ];
    p += iAt;
    vP = p;
    gl_Position = projectionMatrix * viewMatrix * vec4( p, 1.0 );
  }
`;
export const CONE_FS = /* glsl */ `
  uniform float uTime;
  uniform float uHaze;
  uniform sampler2D uTile;
  varying vec3 vN;
  varying vec3 vP;
  varying float vH;
  varying float vW;
  void main() {
    vec3 V = vP - cameraPosition;
    float dist = length( V );
    V /= dist;
    float e = abs( dot( normalize( vN ), V ) );
    float n = texture2D( uTile, vec2( vP.x * 0.06 + uTime * 0.006, vP.y * 0.05 - uTime * 0.01 + vP.z * 0.03 ) ).g;
    float a = e * e * pow( clamp( 1.0 - vH, 0.0, 1.0 ), 1.7 ) * ( 0.55 + 0.75 * n ) * smoothstep( 2.0, 9.0, dist );
    gl_FragColor = vec4( vec3( 1.0, 0.93, 0.80 ) * ( a * vW * uHaze * 0.15 ), 1.0 );
  }
`;

/** Işıkta uçuşan toz. */
export const DUST_VS = /* glsl */ `
  attribute vec4 iSeed;
  uniform float uTime;
  uniform float uPx;
  uniform float uDust;
  uniform vec3 uBox;
  varying float vA;
  void main() {
    vec3 p = fract( iSeed.xyz + vec3( uTime * 0.004 * ( iSeed.w - 0.5 ), - uTime * 0.0035 * ( 0.4 + iSeed.w ), uTime * 0.003 * ( iSeed.x - 0.5 ) ) );
    p = ( p - vec3( 0.5, 0.0, 0.5 ) ) * uBox;
    p.x += sin( uTime * 0.25 + iSeed.w * 30.0 ) * 0.25;
    vec4 mv = viewMatrix * vec4( p, 1.0 );
    float depth = max( - mv.z, 0.2 );
    float px = 0.0075 / ( uPx * depth );
    gl_PointSize = clamp( px * 2.0, 1.6, 7.0 );
    vA = uDust * ( 0.35 + 0.65 * iSeed.w ) * clamp( px, 0.15, 1.0 ) * smoothstep( 1.5, 4.0, depth ) * ( 0.6 + 0.4 * sin( uTime * 0.7 + iSeed.y * 50.0 ) );
    gl_Position = projectionMatrix * mv;
  }
`;
export const DUST_FS = /* glsl */ `
  varying float vA;
  void main() {
    float d = length( gl_PointCoord - 0.5 ) * 2.0;
    gl_FragColor = vec4( vec3( 1.0, 0.92, 0.78 ) * vA * ( 1.0 - smoothstep( 0.2, 1.0, d ) ), 1.0 );
  }
`;

// ------------------------------------------------------------------ son geçişler

export const SCREEN_VS = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = position.xy * 0.5 + 0.5;
    gl_Position = vec4( position.xy, 0.0, 1.0 );
  }
`;

/** Parlayan kısım, yarım çözünürlükte (tek piksellik pırıltı titremesin diye parlaklıkla ters ağırlık). */
export const BRIGHT_FS = /* glsl */ `
  uniform sampler2D src;
  uniform float exposure;
  ivec2 lim;
  vec3 at( ivec2 p ) {
    vec3 c = min( texelFetch( src, clamp( p, ivec2( 0 ), lim ), 0 ).rgb, 40.0 ) * exposure;
    float m = max( c.r, max( c.g, c.b ) );
    return c * smoothstep( 0.9, 2.4, m );
  }
  vec4 block( ivec2 p ) {
    vec3 c = ( at( p ) + at( p + ivec2( 1, 0 ) ) + at( p + ivec2( 0, 1 ) ) + at( p + ivec2( 1, 1 ) ) ) * 0.25;
    float w = 1.0 / ( 1.0 + 0.16 * max( c.r, max( c.g, c.b ) ) );
    return vec4( c * w, w );
  }
  void main() {
    lim = textureSize( src, 0 ) - 1;
    ivec2 p = ivec2( gl_FragCoord.xy ) * 2 - 1;
    vec4 s = block( p ) + block( p + ivec2( 2, 0 ) ) + block( p + ivec2( 0, 2 ) ) + block( p + ivec2( 2, 2 ) );
    gl_FragColor = vec4( s.rgb / s.a, 1.0 );
  }
`;
export const DOWN_FS = /* glsl */ `
  uniform sampler2D src;
  uniform vec2 texel;
  varying vec2 vUv;
  void main() {
    vec3 c = texture2D( src, vUv ).rgb * 4.0
      + texture2D( src, vUv - texel ).rgb + texture2D( src, vUv + texel ).rgb
      + texture2D( src, vUv + vec2( texel.x, - texel.y ) ).rgb + texture2D( src, vUv - vec2( texel.x, - texel.y ) ).rgb;
    gl_FragColor = vec4( c * 0.125, 1.0 );
  }
`;
export const UP_FS = /* glsl */ `
  uniform sampler2D src;
  uniform vec2 texel;
  uniform float gain;
  varying vec2 vUv;
  void main() {
    vec3 c = texture2D( src, vUv ).rgb * 4.0
      + ( texture2D( src, vUv + vec2( texel.x, 0.0 ) ).rgb + texture2D( src, vUv - vec2( texel.x, 0.0 ) ).rgb
        + texture2D( src, vUv + vec2( 0.0, texel.y ) ).rgb + texture2D( src, vUv - vec2( 0.0, texel.y ) ).rgb ) * 2.0
      + texture2D( src, vUv + texel ).rgb + texture2D( src, vUv - texel ).rgb
      + texture2D( src, vUv + vec2( texel.x, - texel.y ) ).rgb + texture2D( src, vUv - vec2( texel.x, - texel.y ) ).rgb;
    gl_FragColor = vec4( c * ( 0.0625 * gain ), 1.0 );
  }
`;

/** Ekrana: pozlama, parlama, ton eşlemesi (Khronos Neutral: boyanın rengi korunur), hafif film tonu, köşe kararması, ince gürültü. */
export const FINAL_FS = /* glsl */ `
  uniform sampler2D src;
  uniform sampler2D glow;
  uniform float exposure;
  uniform float strength;
  uniform float aspect;
  varying vec2 vUv;
  vec3 neutral( vec3 c ) {
    const float from = 0.76;
    float x = min( c.r, min( c.g, c.b ) );
    c -= ( x < 0.08 ? x - 6.25 * x * x : 0.04 ) * 0.55;
    float peak = max( c.r, max( c.g, c.b ) );
    if ( peak < from ) return c;
    float d = 1.0 - from;
    float np = 1.0 - d * d / ( peak + d - from );
    c *= np / peak;
    return mix( c, vec3( np ), 1.0 - 1.0 / ( 0.15 * ( peak - np ) + 1.0 ) );
  }
  void main() {
    vec3 c = texelFetch( src, ivec2( gl_FragCoord.xy ), 0 ).rgb * exposure;
    c += texture2D( glow, vUv ).rgb * strength;
    vec2 q = ( vUv - 0.5 ) * vec2( min( aspect, 1.9 ), 1.0 );
    c *= 1.0 - 0.42 * smoothstep( 0.30, 1.15, length( q ) );
    c = neutral( max( c, 0.0 ) );
    vec3 p = pow( max( c, 0.0 ), vec3( 1.0 / 2.2 ) );
    // Gölgeler soğuk, parlak uç sıcak; hafif kontrast
    float l = dot( p, vec3( 0.299, 0.587, 0.114 ) );
    p += mix( vec3( -0.006, 0.0, 0.011 ), vec3( 0.010, 0.002, -0.010 ), smoothstep( 0.05, 0.75, l ) ) * smoothstep( 0.0, 0.08, l );
    p = clamp( ( p - 0.5 ) * 1.05 + 0.5, 0.0, 1.0 );
    float n = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
    float n2 = fract( 52.9829189 * fract( dot( gl_FragCoord.yx + 17.0, vec2( 0.06711056, 0.00583715 ) ) ) );
    gl_FragColor = vec4( p + ( n + n2 - 1.0 ) * ( 1.0 / 255.0 ), 1.0 );
  }
`;
