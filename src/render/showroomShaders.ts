// Sergi hangarının gölgelendiricileri (render/showroom.ts). Işık pişmiş, üç kanal: gün ışığı (tepe penceresi, yan pencereler, güneş),
// tavan lambaları, kemer dipleri; o anki ağırlıklarla toplanır (gündüz ↔ gece yumuşak geçer). Salon uçağın boyuna göre ölçeklenir
// (uK); pusula gülü ve boya çizgileri buna göre, betonun dokusu gerçek boydadır.

const LIGHT = /* glsl */ `
  uniform vec3 uDay;
  uniform vec3 uLamp;
  uniform vec3 uFoot;
  vec3 baked( vec3 a ) {
    a *= a;
    return uDay * a.x + uLamp * a.y + uFoot * a.z;
  }
`;

/** Salonun parlak yüzeyde görünen kaba hâli: duvarın rengi, tepe penceresi, lambalar (uK ölçekli). */
const ROOM = /* glsl */ `
  uniform float uK;
  uniform vec3 uWallUp;
  uniform vec3 uWallDn;
  uniform vec3 uSkyRef;
  uniform vec3 uLampRef;
  vec3 roomAt( vec3 P, vec3 R, float blur ) {
    vec3 c = mix( uWallDn, uWallUp, smoothstep( - 0.35, 0.45, R.y ) );
    if ( R.y < 0.02 ) return c;
    float t = ( 18.2 * uK - P.y ) / R.y;
    vec2 q = ( P.xz + R.xz * t ) / uK;
    float b = blur * ( 0.5 + t * 0.10 / uK );
    float sky = ( 1.0 - smoothstep( 3.1 - b, 3.1 + b, abs( q.x ) ) ) * ( 1.0 - smoothstep( 20.2 - b, 20.2 + b, abs( q.y ) ) );
    c += uSkyRef * sky / ( 1.0 + b * 0.35 );
    t = ( 11.4 * uK - P.y ) / R.y;
    q = ( P.xz + R.xz * t ) / uK;
    float ax = abs( q.x );
    vec2 d = vec2( min( abs( ax - 6.6 ), abs( ax - 16.4 ) ), q.y - clamp( floor( q.y / 10.125 + 0.5 ), - 2.0, 2.0 ) * 10.125 );
    float s = 0.55 + blur * t * 0.05 / uK;
    c += uLampRef * exp( - dot( d, d ) / ( s * s ) ) / ( s * s );
    return c;
  }
`;

/**
 * Kamera ile uçağın arasına giren şey noktalı desenle silinir (saydam çizim sırası gerekmez): çevredeki eşya bütünüyle (uFade), kameranın
 * burnunun dibindeki lamba ve kemer uzaklığa göre (uNear: kaybolduğu ve bütünüyle göründüğü uzaklık).
 */
const GONE = /* glsl */ `
  float bayer( vec2 a ) { a = floor( a ); return fract( a.x / 2.0 + a.y * a.y * 0.75 ); }
  bool gone( float f ) { return f < 0.996 && bayer( gl_FragCoord.xy * 0.5 ) * 0.25 + bayer( gl_FragCoord.xy ) >= f; }
  #ifdef FADE
    uniform float uFade;
  #endif
  #ifdef NEAR_FADE
    uniform vec2 uNear;
    float nearness( vec3 p ) { return smoothstep( uNear.x, uNear.y, length( p - cameraPosition ) ); }
  #endif
`;

// ------------------------------------------------------------------ salonun yüzeyleri

export const ROOM_VS = /* glsl */ `
  attribute vec4 color;
  #ifdef VERTEX_LIT
    attribute vec4 color_1;
    varying vec3 vLit;
  #else
    varying vec2 vMap;
  #endif
  varying vec4 vCol;
  varying vec3 vPos;
  varying vec3 vNor;
  ${LIGHT}
  void main() {
    vec4 w = modelMatrix * vec4( position, 1.0 );
    vPos = w.xyz;
    vNor = mat3( modelMatrix ) * normal;
    vCol = color;
    #ifdef VERTEX_LIT
      vLit = baked( color_1.rgb );
    #else
      vMap = uv;
    #endif
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`;

export const ROOM_FS = /* glsl */ `
  ${LIGHT}
  ${ROOM}
  uniform sampler2D uTile;
  #ifdef VERTEX_LIT
    varying vec3 vLit;
  #else
    varying vec2 vMap;
    uniform sampler2D uMap;
  #endif
  varying vec4 vCol;
  varying vec3 vPos;
  varying vec3 vNor;
  ${GONE}
  void main() {
    #ifdef FADE
      if ( gone( uFade ) ) discard;
    #endif
    #ifdef NEAR_FADE
      if ( gone( nearness( vPos ) ) ) discard;
    #endif
    #ifdef VERTEX_LIT
      vec3 lit = vLit;
    #else
      vec3 lit = baked( texture2D( uMap, vMap ).rgb );
    #endif
    vec3 N = normalize( vNor );
    if ( ! gl_FrontFacing ) N = - N;
    vec3 a = abs( N );
    // Boyanın ve ahşabın ince lekesi: yüzeyin düzlemine göre tek doku okuması
    vec2 u = a.x > max( a.y, a.z ) ? vPos.zy : a.z > a.y ? vPos.xy : vPos.xz;
    vec3 alb = vCol.rgb * ( 0.93 + 0.13 * texture2D( uTile, u / ( 5.0 * uK ) ).r );
    vec3 col = alb * lit;
    float g = vCol.a;
    if ( g > 0.12 ) {
      vec3 V = normalize( vPos - cameraPosition );
      vec3 R = reflect( V, N );
      float f = 0.04 + 0.45 * pow( 1.0 - max( dot( - V, N ), 0.0 ), 5.0 );
      vec3 spec = mix( vec3( f ), vCol.rgb * 0.6 + 0.05, smoothstep( 0.45, 0.9, g ) );
      col += spec * g * roomAt( vPos, R, 1.6 - g );
    }
    gl_FragColor = vec4( col, 1.0 );
  }
`;

/** Lamba diskleri ve kemer diplerindeki ışıklar. */
export const GLOW_FS = /* glsl */ `
  uniform vec3 uGain;
  varying vec3 vPos;
  ${GONE}
  void main() {
    if ( gone( nearness( vPos ) ) ) discard;
    gl_FragColor = vec4( uGain, 1.0 );
  }
`;

/** Pencerelerin dışı: gündüz ince bulutlu açık gök, gece koyu mavi gök ve yıldızlar. Bakış yönünden (sonsuz uzak). */
export const GLASS_FS = /* glsl */ `
  uniform sampler2D uTile;
  uniform float uNight;
  varying vec3 vPos;
  float h1( vec2 p ) { return fract( sin( dot( p, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
  void main() {
    vec3 dir = normalize( vPos - cameraPosition );
    float el = clamp( dir.y, - 0.2, 1.0 );
    vec2 c = dir.xz / ( max( el, 0.0 ) + 0.35 );
    float cl = texture2D( uTile, c * 0.16 ).r * 0.65 + texture2D( uTile, c.yx * 0.43 + 0.2 ).r * 0.35;
    vec3 day = mix( vec3( 0.86, 0.95, 1.00 ), vec3( 0.34, 0.56, 0.88 ), smoothstep( - 0.05, 0.70, el ) );
    day = mix( day, vec3( 1.02, 1.03, 1.03 ), smoothstep( 0.44, 0.68, cl ) * 0.75 );
    vec3 night = mix( vec3( 0.030, 0.052, 0.105 ), vec3( 0.010, 0.020, 0.052 ), smoothstep( - 0.05, 0.6, el ) );
    vec2 s = vec2( atan( dir.x, - dir.z ), el ) * 46.0;
    vec2 i = floor( s );
    float st = h1( i );
    night += step( 0.90, st ) * ( 1.0 - smoothstep( 0.03, 0.11, length( fract( s ) - 0.5 ) ) ) * ( 0.25 + 0.75 * h1( i + 3.0 ) ) * vec3( 0.45, 0.55, 0.75 );
    gl_FragColor = vec4( mix( day, night, uNight ), 1.0 );
  }
`;

export const PLAIN_VS = /* glsl */ `
  varying vec2 vMap;
  varying vec3 vPos;
  void main() {
    vMap = uv;
    vec4 w = modelMatrix * vec4( position, 1.0 );
    vPos = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`;

// ------------------------------------------------------------------ zemin

/**
 * Cilalı açık beton: derzler kemerlerin hizasında; uçağın altında boyalı pusula gülü (hava alanlarındaki pusula ayar dairesi: 5°, 10° ve
 * 30°'lik çentikler, sekiz kollu yıldız). Uçağın gölgesi dört tavan noktasından düşer (uShadow) ve yalnız tepeden gelen ışığı keser.
 */
export const GROUND_FS = /* glsl */ `
  ${LIGHT}
  ${ROOM}
  varying vec2 vMap;
  varying vec3 vPos;
  uniform sampler2D uMap;
  uniform sampler2D uTile;
  uniform sampler2D uShadow;
  uniform float uShadowExt;
  uniform float uR;
  uniform vec3 uBlob[ 5 ];
  #ifdef MIRROR
    uniform sampler2D uMirror;
    uniform mat4 uMirrorM;
  #endif
  const vec3 CREAM = vec3( 0.70, 0.66, 0.55 );
  const vec3 SAGE = vec3( 0.170, 0.300, 0.250 );
  const vec3 SLATE = vec3( 0.105, 0.150, 0.150 );

  /** Kenarı piksele göre yumuşak çizgi: d merkezden uzaklık, w yarı en. */
  float line( float d, float w ) {
    float a = fwidth( d ) * 0.75;
    return ( 1.0 - smoothstep( w - a, w + a, abs( d ) ) ) * min( 1.0, w * 2.0 / max( a, 1e-5 ) );
  }
  float inside( float d ) {
    float a = max( fwidth( d ), 1e-5 );
    return clamp( 0.5 - d / a, 0.0, 1.0 );
  }
  vec4 shadeAt( vec2 p, float lod ) {
    vec2 u = vec2( p.x, - p.y ) / ( 2.0 * uShadowExt ) + 0.5;
    return textureLod( uShadow, clamp( u, 0.002, 0.998 ), lod );
  }
  void main() {
    vec2 p = vPos.xz;
    vec2 h = p / uK;
    vec3 V = normalize( vPos - cameraPosition );
    float dist = length( vPos - cameraPosition );
    float r = length( p );

    // ---- beton
    vec4 t1 = texture2D( uTile, p / 7.0 );
    vec4 t2 = texture2D( uTile, vec2( p.y, - p.x ) / ( 24.0 * uK ) + 0.31 );
    vec3 alb = vec3( 0.475, 0.462, 0.428 ) * ( 0.80 + 0.36 * t1.r * ( 0.55 + 0.9 * t2.r ) );
    float gl = clamp( 0.52 + 0.45 * t2.g + 0.25 * ( t1.g - 0.5 ), 0.0, 1.0 );
    vec2 cell = floor( h / 6.75 );
    alb *= 0.95 + 0.09 * fract( sin( dot( cell, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
    vec2 jp = abs( fract( h / 6.75 + 0.5 ) - 0.5 ) * 6.75;
    float joint = max( line( jp.x, 0.017 ), line( jp.y, 0.017 ) );

    // ---- boya
    float wear = smoothstep( 0.16, 0.44, t1.r * 0.6 + t2.r * 0.5 + 0.1 * t1.b );
    float R1 = uR * 1.10;
    float R2 = uR * 1.23;
    float ang = degrees( atan( p.x, - p.y ) );
    // Yıldızın kolları: her kolun bir yarısı açık, öteki koyu
    float k8 = floor( ang / 45.0 + 0.5 );
    float da = radians( ang - k8 * 45.0 );
    float main8 = mod( k8, 2.0 );
    float tip = uR * mix( 1.04, 0.74, main8 );
    float hw = uR * mix( 0.105, 0.075, main8 ) * ( 1.0 - r / tip );
    float side = sin( da ) * r;
    float arm = inside( abs( side ) - hw ) * step( r, tip );
    alb = mix( alb, side > 0.0 ? CREAM : SAGE, arm * wear * 0.78 );
    // Derece bandı
    float band = inside( abs( r - ( R1 + R2 ) * 0.5 ) - ( R2 - R1 ) * 0.5 );
    alb = mix( alb, SAGE, band * wear );
    float a5 = abs( fract( ang / 5.0 + 0.5 ) - 0.5 ) * 0.0872665 * r;
    float a10 = abs( fract( ang / 10.0 + 0.5 ) - 0.5 ) * 0.174533 * r;
    float a30 = abs( fract( ang / 30.0 + 0.5 ) - 0.5 ) * 0.523599 * r;
    float w = uR * 0.0045;
    float e = R2 - R1;
    float tick = line( a5, w ) * step( R2 - e * 0.34, r );
    tick = max( tick, line( a10, w * 1.3 ) * step( R2 - e * 0.56, r ) );
    tick = max( tick, line( a30, w * 2.6 ) * step( R1 + e * 0.12, r ) );
    alb = mix( alb, CREAM, tick * step( r, R2 - e * 0.06 ) * band * wear );
    alb = mix( alb, CREAM, max( line( r - R2 - uR * 0.018, uR * 0.0055 ), line( r - R1 + uR * 0.018, uR * 0.0035 ) ) * wear );
    // Kapıya ve ön duvara giden kılavuz çizgisi, duvar diplerinde yürüme yolu
    float guide = line( p.x, 0.0095 * uR ) * step( R2 + uR * 0.10, r );
    alb = mix( alb, CREAM, guide * wear );
    float walk = max( line( abs( h.x ) - 21.4, 0.07 ) * step( abs( h.y ), 23.0 ), line( abs( h.y ) - 23.0, 0.07 ) * step( abs( h.x ), 21.4 ) );
    alb = mix( alb, SAGE, walk * wear );
    alb *= 1.0 - 0.42 * joint;
    gl *= 1.0 - 0.7 * joint;

    // ---- ışık
    vec3 a = texture2D( uMap, vMap ).rgb;
    a *= a;
    float q = uShadowExt * 0.012;
    vec4 sh = ( shadeAt( p + vec2( q, q ), 2.0 ) + shadeAt( p + vec2( - q, q ), 2.0 ) + shadeAt( p + vec2( q, - q ), 2.0 ) + shadeAt( p - vec2( q, q ), 2.0 ) ) * 0.25;
    vec4 wide = shadeAt( p, 4.6 );
    float soft = dot( sh, vec4( 0.22, 0.22, 0.20, 0.36 ) );
    float ao = mix( 0.42, 1.0, smoothstep( 0.0, 1.0, wide.a ) );
    for ( int i = 0; i < 5; i ++ ) {
      vec2 d = ( p - uBlob[ i ].xy ) / uBlob[ i ].z;
      ao *= 1.0 - 0.5 * exp( - dot( d, d ) * 1.5 );
    }
    float cut = mix( 0.16, 1.0, soft );
    vec3 lit = ( uDay * a.x + uLamp * a.y ) * cut + uFoot * a.z;
    vec3 col = alb * lit * ao;

    // ---- cila
    vec3 N = normalize( vec3( ( t1.b - 0.5 ) * 0.022, 1.0, ( t2.b - 0.5 ) * 0.022 ) );
    vec3 R = reflect( V, N );
    float nv = max( - V.y, 0.0 );
    float f = ( 0.045 + 0.62 * pow( 1.0 - nv, 4.0 ) ) * mix( 0.35, 1.0, gl );
    #ifdef MIRROR
      vec4 mp = uMirrorM * vec4( vPos, 1.0 );
      // Cila pürüzlü: yansıma düşey uzar (lambalar benek değil şerit)
      vec2 mu = mp.xy / mp.w + vec2( t1.b - 0.5, 0.0 ) * 0.004;
      float lod = mix( 3.6, 2.3, gl ) + smoothstep( 1.5, 6.0, dist / uR );
      vec2 up = vec2( 0.0, mix( 0.021, 0.012, gl ) );
      vec3 m = textureLod( uMirror, mu, lod ).rgb * 0.30
        + ( textureLod( uMirror, mu + up, lod ).rgb + textureLod( uMirror, mu - up, lod ).rgb ) * 0.22
        + ( textureLod( uMirror, mu + up * 2.1, lod + 0.7 ).rgb + textureLod( uMirror, mu - up * 2.1, lod + 0.7 ).rgb ) * 0.13;
      col += m * f;
    #else
      col += roomAt( vPos, R, 1.4 - 0.7 * gl ) * f * mix( 0.35, 1.0, wide.a );
    #endif
    gl_FragColor = vec4( col, 1.0 );
  }
`;
