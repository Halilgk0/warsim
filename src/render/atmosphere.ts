// Atmosfer: gök kubbesi (tepeden ufka renk geçişi, güneş diski ve halesi), güneş ve yarım küre ışığı, yüksekliğe bağlı
// üstel sis. Sis ile gök aynı işlevden boyanır: uzaktaki arazi ufukta göğe dikişsiz karışır.
//
// Sis three.js'in kendi sis parçalarının yerine geçer (ShaderChunk), yani sis kullanan her malzemede çalışır:
//   - yoğunluk deniz seviyesinde en yüksek, yükseldikçe üstel azalır (vadide pus, 7 km'de berrak hava);
//   - bakış ışını boyunca toplam yoğunluk analitik hesaplanır (yere bakan strateji kamerası az pus görür);
//   - güneşe doğru bakışta sis güneş rengine ısınır (gökteki haleyle aynı);
//   - THREE.Fog'un near/far değerleri güvenlik rampası: kameranın uzak düzleminden önce sis tamamen kapanır.
// Güneş yönü setSun ile değişir; gün döngüsü bu işlevin üstüne kurulabilir.

import * as THREE from 'three';
import { DAY_START, sunAt } from '../sim/daylight';

/** Gök ve sis renkleri (sRGB onaltılık; malzemelere doğrusal uzayda gider). */
export const SKY = {
  zenith: 0x7fb0e4,
  horizon: 0xd6e4ec,
  sunGlow: 0xfff0d6,
  sunDisc: 0xfffbf0,
  sunLight: 0xfff3e2,
  hemiSky: 0xcfe1f4,
  hemiGround: 0xa79a80,
};

/** Yer rüzgârı (m/s, yalnız görsel): duman sütunları ve bulutlar bu yöne sürüklenir. Batıdan hafif esinti. */
export const WIND = new THREE.Vector3(3.6, 0, -1.2);

/** Sis: deniz seviyesinde sönüm (1/m), yükseklikle azalma (1/m), güneş halesinin sise katkısı. */
const FOG_DENSITY = 4.2e-5;
const FOG_FALLOFF = 1 / 1700;
const FOG_SUN = 0.55;

/**
 * Parlama ışığının başladığı doğrusal ışık (ton eşlemesinden önce, en parlak kanal; bloom.ts). Güneşteki beyaz duvar ve kar
 * ~1,0–1,2: ışımaz; metalin parlak noktası, deniz pırıltısı ve güneş diski aşar.
 */
export const GLOW_FROM = 1.5;

/** Bütün sisli malzemelerin paylaştığı değerler (her karede bir kez güncellenir). Satın alma hangarı (reveal.ts) çizerken geçici olarak kendi ortamını koyar. */
const shared = {
  atmoSunDir: { value: new THREE.Vector3(0, 1, 0) },
  atmoSunColor: { value: new THREE.Color(SKY.sunGlow) },
  atmoZenith: { value: new THREE.Color(SKY.zenith) },
  atmoHorizon: { value: new THREE.Color(SKY.horizon) },
  /** x yoğunluk, y yükseklikle azalma, z (boş), w güneş halesi katkısı */
  atmoFog: { value: new THREE.Vector4(FOG_DENSITY, FOG_FALLOFF, 0, FOG_SUN) },
  /** Havadan bakınca yerin ortalama parlaklığı (doğrusal): uçak boyasında yere bakan yansıma (skin.ts). */
  atmoGround: { value: new THREE.Color(0.1, 0.12, 0.06) },
  /** Sabah pusu (mist.ts): x güç (0 yok), y 1 / harita boyu, zw rüzgâr kayması (m); dokuda taban, yoğunluk, desen. */
  atmoMist: { value: new THREE.Vector4(0, 1, 0, 0) },
  atmoMistMap: { value: new THREE.DataTexture(new Uint8Array(4), 1, 1) as THREE.Texture },
};
shared.atmoMistMap.value.needsUpdate = true;

export const atmoU = shared;

/**
 * Haritanın havadan görünen ortalama yansıtıcılığı (doğrusal; 2026-12-13): metal uçağın alt yüzü ve yanları yeri yansıtır.
 * Anakara tarla ve orman, Takımadalar çoğu deniz, Kanyonlar kızıl kum ve kaya.
 */
const GROUND_ALBEDO: Record<string, [number, number, number]> = {
  anakara: [0.12, 0.14, 0.085],
  takimada: [0.06, 0.09, 0.09],
  kanyon: [0.38, 0.2, 0.11],
};

// --- three.js sis parçaları --------------------------------------------------------------------------------------

THREE.ShaderChunk.fog_pars_vertex = /* glsl */ `
#ifdef USE_FOG
  varying vec3 vFogRel;
#endif
`;

// Kameradan noktaya dünya yönünde vektör (görünüş uzayındaki konum kameranın dönüşüyle dünyaya çevrilir)
THREE.ShaderChunk.fog_vertex = /* glsl */ `
#ifdef USE_FOG
  vFogRel = ( vec4( mvPosition.xyz, 0.0 ) * viewMatrix ).xyz;
#endif
`;

const FOG_FN = /* glsl */ `
  uniform vec3 atmoSunDir;
  uniform vec3 atmoSunColor;
  uniform vec3 atmoZenith;
  uniform vec3 atmoHorizon;
  uniform vec4 atmoFog;
  uniform vec3 atmoGround;
  /** Bakış ışını boyunca yükseklik sisi: 0 (berrak) .. 1 (tam sis). */
  float atmoFogAmount( float camY, vec3 dir, float dist ) {
    float b = atmoFog.y;
    float dy = dir.y * dist * b;
    float k = abs( dy ) > 1e-4 ? ( 1.0 - exp( - dy ) ) / dy : 1.0 - 0.5 * dy;
    float tau = atmoFog.x * exp( - max( camY, - 200.0 ) * b ) * dist * k;
    return 1.0 - exp( - tau );
  }
  uniform vec4 atmoMist;
  uniform sampler2D atmoMistMap;
  /** Noktanın önündeki yere yakın pus (mist.ts): vadi tabanından 130 m yukarıya dek incelir; yatık bakışta kalın. */
  float atmoMistAmount( vec3 p, vec3 dir, float dist ) {
    vec3 m = texture2D( atmoMistMap, p.xz * atmoMist.y + 0.5 ).rgb;
    float fine = texture2D( atmoMistMap, ( p.xz - atmoMist.zw ) * ( atmoMist.y * 23.0 ) ).b;
    float h = max( ( p.y - m.r ) / ( 90.0 + 90.0 * fine ), 0.0 );
    float d = m.g * smoothstep( 0.16, 0.62, fine + m.g * 0.3 ) * max( 1.0 - h, 0.0 );
    float path = min( 1.0 / max( - dir.y, 0.16 ), 5.0 ) * min( dist * 0.002, 1.0 );
    return 1.0 - exp( - atmoMist.x * d * path * 0.62 );
  }
  /** Sisin ve ufkun rengi: güneşe doğru ısınır. */
  vec3 atmoFogColor( vec3 base, vec3 dir ) {
    float s = max( dot( dir, atmoSunDir ), 0.0 );
    s *= s;
    s *= s;
    return mix( base, atmoSunColor, s * s * atmoFog.w );
  }
  /** Gökyüzünün dir yönündeki rengi (güneş diski hariç): kubbe ve yansımalar aynı işlevi kullanır. */
  vec3 atmoSky( vec3 dir ) {
    float h = max( dir.y, 0.0 );
    vec3 sky = mix( atmoHorizon, atmoZenith, pow( h, 0.5 ) );
    return mix( sky, atmoFogColor( atmoHorizon, dir ), 1.0 - smoothstep( 0.0, 0.12, dir.y ) );
  }
`;

/**
 * Gökyüzü ve sis işlevleri (atmoSky, atmoFogColor, atmoFogAmount) başka gölgelendiricilere: sisli sahnede sis
 * parçası zaten getirir; sissiz sahnede (hangar, küçük resimler) bu getirir. Değerler linkAtmosphere ile bağlanır.
 */
export const ATMO_PARS = /* glsl */ `
#ifndef USE_FOG
${FOG_FN}
#endif
`;

THREE.ShaderChunk.fog_pars_fragment = /* glsl */ `
#ifdef USE_FOG
  uniform vec3 fogColor;
  uniform float fogNear;
  uniform float fogFar;
  varying vec3 vFogRel;
  ${FOG_FN}
#endif
`;

THREE.ShaderChunk.fog_fragment = /* glsl */ `
#ifdef USE_FOG
  float fogDist = length( vFogRel );
  vec3 fogDir = vFogRel / max( fogDist, 1e-3 );
  float fogFactor = max( atmoFogAmount( cameraPosition.y, fogDir, fogDist ), smoothstep( fogNear, fogFar, fogDist ) );
  if ( atmoMist.x > 0.0 ) fogFactor = 1.0 - ( 1.0 - fogFactor ) * ( 1.0 - atmoMistAmount( cameraPosition + vFogRel, fogDir, fogDist ) );
  gl_FragColor.rgb = mix( gl_FragColor.rgb, atmoFogColor( fogColor, fogDir ), fogFactor );
  #if defined( TONE_MAPPING ) && defined( OPAQUE )
    gl_FragColor.a -= max( gl_FragColor.a - 1.0, 0.0 ) * fogFactor;
  #endif
#endif
`;

/**
 * Renk derecelendirmesi (ton eşlemesinden sonra, bütün sahnede): algısal uzayda hafif S eğrisi (kontrast) ve biraz
 * doygunluk. Pus ve yumuşak ışık görüntüyü soluklaştırıyordu; modeller ve arazi daha belirgin.
 */
THREE.ShaderChunk.tonemapping_pars_fragment += /* glsl */ `
  // Khronos PBR Neutral, karanlık ucu yarıya indirilmiş. Asıl eğri koyu tonlardan 0,04'e kadar çıkarıyordu (toe):
  // asfalt, koyu boyalar ve gölgedeki yüzler 3–8 kat koyulaşıp kömür karasına dönüyordu, üstüne sis mavisi binince
  // lacivert. Parlak uçtaki sıkıştırma aynı.
  vec3 softNeutral( vec3 color ) {
    const float startCompression = 0.8 - 0.04;
    const float desaturation = 0.15;
    color *= toneMappingExposure;
    float x = min( color.r, min( color.g, color.b ) );
    float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
    color -= offset * 0.5;
    float peak = max( color.r, max( color.g, color.b ) );
    if ( peak < startCompression ) return color;
    float d = 1.0 - startCompression;
    float newPeak = 1.0 - d * d / ( peak + d - startCompression );
    color *= newPeak / peak;
    float g = 1.0 - 1.0 / ( desaturation * ( peak - newPeak ) + 1.0 );
    return mix( color, vec3( newPeak ), g );
  }
  // Sonuç ekranın renk uzayındadır (sRGB; aşağıda colorspace_fragment yeniden çevirmez). sRGB( p ^ 2,2 ) yerine ona 0,4/255'ten
  // yakın bir kesir: piksel başına dokuz üs alma yerine üç (2026-12-13; bütün malzemelerde)
  vec3 sceneGrade( vec3 c ) {
    vec3 p = pow( max( c, 0.0 ), vec3( 1.0 / 2.2 ) );
    p = clamp( ( p - 0.5 ) * 1.12 + 0.5, 0.0, 1.0 );
    float l = dot( p, vec3( 0.299, 0.587, 0.114 ) );
    p = clamp( mix( vec3( l ), p, 1.03 ), 0.0, 1.0 );
    return clamp( p * ( ( 0.972154 * p + 0.102104 ) * p - 0.002004 ) / ( ( p + 0.062 ) * p + 0.008937 ), 0.0, 1.0 );
  }
`;
// Parlama ışığı (bloom.ts, 2026-12-13): opak yüzeyin ton eşlemesinden önceki fazla ışığı (en parlak kanal GLOW_FROM'u aştığı
// kadar) alfaya eklenir. Ekranın 8 bitlik alfası 1'de kırpar: parlama kapalıyken görüntü aynı. Parlamada sahne yarım kayan
// noktalı hedefe çizilir, fazla orada kalır; sis ve önündeki saydam yüzeyler onu kendiliğinden azaltır (fog_fragment, karışım).
THREE.ShaderChunk.tonemapping_fragment = /* glsl */ `
#if defined( TONE_MAPPING )
  #ifdef OPAQUE
    float glowE = max( max( gl_FragColor.r, max( gl_FragColor.g, gl_FragColor.b ) ) - ${GLOW_FROM.toFixed(2)}, 0.0 );
  #endif
  gl_FragColor.rgb = sceneGrade( softNeutral( gl_FragColor.rgb ) );
  #ifdef OPAQUE
    gl_FragColor.a += min( glowE, 24.0 );
  #endif
  #define SCENE_ENCODED
#endif
`;
// Önceden çarpılmış alfalı opak malzeme (varsa) fazla alfayla parlamasın
THREE.ShaderChunk.premultiplied_alpha_fragment = /* glsl */ `
#ifdef PREMULTIPLIED_ALPHA
  gl_FragColor.rgb *= min( gl_FragColor.a, 1.0 );
#endif
`;
THREE.ShaderChunk.colorspace_fragment = /* glsl */ `
#ifndef SCENE_ENCODED
  gl_FragColor = linearToOutputTexel( gl_FragColor );
#endif
`;

type CompiledShader = { uniforms: Record<string, THREE.IUniform>; fragmentShader: string; vertexShader: string };

/**
 * Paylaşılan sis değerlerini gölgelendiriciye bağla (aynı nesne: tek güncelleme hepsine yeter). Bütün malzemelerde
 * varsayılan olarak çalışır; kendi onBeforeCompile'ı olan malzeme bunu ayrıca çağırmalı, yoksa sisi bozulur.
 */
export function linkAtmosphere(shader: CompiledShader): void {
  Object.assign(shader.uniforms, shared);
}

/**
 * Ağaç taçlarında alçak güneş (2026-12-27): dik yüzler ufuktaki güneşi tam karşıdan alıp fosforlu sarı-yeşil parlıyor, yatık
 * güneşi süpüren zemin yanında koyu kalıyordu. Yaprağın yarısı öbürünü gölgeler: güneş ufka yaklaştıkça doğrudan ışık azalır.
 */
export function softSun(shader: CompiledShader): void {
  shader.fragmentShader = shader.fragmentShader.replace(
    '#include <lights_fragment_end>',
    '#include <lights_fragment_end>\nreflectedLight.directDiffuse *= 1.0 - 0.5 * smoothstep( -0.05, 0.05, atmoSunDir.y ) * ( 1.0 - smoothstep( 0.1, 0.5, atmoSunDir.y ) );',
  );
}

THREE.Material.prototype.onBeforeCompile = function onBeforeCompile(shader: CompiledShader): void {
  linkAtmosphere(shader);
};

// --- gök kubbesi -------------------------------------------------------------------------------------------------

const DOME_VS = /* glsl */ `
  varying vec3 vDir;
  void main() {
    vDir = ( modelMatrix * vec4( position, 0.0 ) ).xyz;
    // En uzak derinlik: yalnız önünde bir şey olmayan pikseller boyanır
    gl_Position = ( projectionMatrix * modelViewMatrix * vec4( position, 1.0 ) ).xyww;
  }
`;

const DOME_FS = /* glsl */ `
  uniform vec3 sunDisc;
  uniform vec3 moonDir;
  uniform float night;
  uniform float veil;
  ${FOG_FN}
  varying vec3 vDir;
  void main() {
    vec3 d = normalize( vDir );
    // Tepeden ufka renk geçişi; ufukta ve altında sis rengi (arazinin uzak sisiyle aynı)
    vec3 sky = atmoSky( d );
    float c = dot( d, atmoSunDir );
    // Güneşin çevresindeki parlaklık ve disk (güneş ufkun altına inince söner)
    // Kar yağarken (veil) güneş, alacakaranlık, yıldızlar ve ay bulutun arkasında kalır
    float up = smoothstep( -0.04, 0.03, atmoSunDir.y ) * ( 1.0 - veil );
    sky += atmoSunColor * ( pow( max( c, 0.0 ), 64.0 ) * 0.35 + pow( max( c, 0.0 ), 600.0 ) * 0.8 ) * up;
    // Gün batımı ve alacakaranlık: güneşin olduğu yanda geniş sıcak ışıma (ufka yakın), karşı ufukta pembe Venüs
    // kuşağı ve altında yerin koyu mavi gölgesi
    float dusk = smoothstep( -0.16, -0.01, atmoSunDir.y ) * ( 1.0 - smoothstep( 0.04, 0.3, atmoSunDir.y ) ) * ( 1.0 - veil );
    float low = 1.0 - smoothstep( 0.0, 0.45, d.y );
    sky += atmoSunColor * pow( max( c, 0.0 ), 3.0 ) * low * dusk * 0.55;
    float anti = pow( max( -c, 0.0 ), 1.5 );
    float twi = smoothstep( -0.12, -0.02, atmoSunDir.y ) * ( 1.0 - smoothstep( 0.02, 0.12, atmoSunDir.y ) ) * ( 1.0 - veil );
    float belt = smoothstep( 0.02, 0.09, d.y ) * ( 1.0 - smoothstep( 0.12, 0.32, d.y ) );
    sky = mix( sky, vec3( 0.62, 0.36, 0.44 ), belt * anti * twi * 0.55 );
    sky = mix( sky, vec3( 0.1, 0.13, 0.26 ), ( 1.0 - smoothstep( 0.0, 0.05, d.y ) ) * anti * twi * 0.45 );
    // Alçalan güneşin diski turuncuya döner
    vec3 disc = mix( sunDisc * 1.6, atmoSunColor * 2.2, dusk );
    sky = mix( sky, disc, smoothstep( 0.99955, 0.99975, c ) * up );
    // Gece: yıldızlar (yön ızgarasında rastgele hücreler) ve ay
    float nv = night * ( 1.0 - veil );
    if ( nv > 0.0 && d.y > 0.0 ) {
      vec3 q = d * 320.0;
      vec3 cell = floor( q );
      float h = fract( sin( dot( cell, vec3( 12.9898, 78.233, 37.719 ) ) ) * 43758.5453 );
      float s = step( 0.992, h ) * smoothstep( 0.32, 0.0, length( fract( q ) - 0.5 ) );
      sky += vec3( 0.85, 0.88, 1.0 ) * s * nv * smoothstep( 0.0, 0.25, d.y ) * ( 0.4 + 0.6 * fract( h * 91.7 ) );
      float m = dot( d, moonDir );
      sky += vec3( 0.20, 0.24, 0.34 ) * pow( max( m, 0.0 ), 180.0 ) * nv;
      sky = mix( sky, vec3( 0.86, 0.88, 0.94 ), smoothstep( 0.99968, 0.99982, m ) * nv );
    }
    gl_FragColor = vec4( sky, 1.0 );
    #include <tonemapping_fragment>
    #if defined( TONE_MAPPING ) && defined( OPAQUE )
      // Parlama ışığı (bloom.ts): güneş diski ve hemen çevresi ışır, gece ay hafifçe (ekranda 1'de kırpılır)
      gl_FragColor.a += ( smoothstep( 0.9993, 0.99975, c ) * 2.2 + pow( max( c, 0.0 ), 2000.0 ) * 0.6 ) * up
        + smoothstep( 0.99968, 0.99982, dot( d, moonDir ) ) * nv * step( 0.0, d.y ) * 0.8;
    #endif
    #include <colorspace_fragment>
  }
`;

// --- gün döngüsü -------------------------------------------------------------------------------------------------

// Gün döngüsü simülasyonla ortak (sim/daylight.ts: Noel Babanın gecesi aynı hesapla)
export { DAY_LENGTH, DAY_START, FIXED_HOUR, dayHour, sunAt, worldHour, type WorldClock } from '../sim/daylight';
const DEG = Math.PI / 180;

/**
 * Güneş yüksekliğine göre renk durakları (derece): gece, alacakaranlık, gün batımı, altın saat, öğle.
 * zen/hor gök, glow güneş halesi ve ufuktaki sıcak sis, light/li güneş ışığı, hs/hg/hi yarım küre ışığı.
 * Alçak güneşte ışık güçlü (2026-12-27; göz akşam ışığına alışır): yatık ışık düz yere az düşer, eski değerlerde (1,0 / 1,9 / 2,6)
 * gök altın rengiyken yer donuk ve koyu kalıyor, yamaç ve duvarlarda altın saat hiç okunmuyordu.
 */
export const KEYS = [
  { e: -14, zen: 0x15244c, hor: 0x2c3c5e, glow: 0x2c3c60, light: 0xffa070, li: 0, hs: 0x6276a6, hg: 0x2a3446, hi: 0.85 },
  // Mavi saat: tepe lacivert, ufuk mor-pembe
  { e: -7, zen: 0x1f2f5c, hor: 0x7a5682, glow: 0xb0607a, light: 0xffa070, li: 0, hs: 0x6f74a2, hg: 0x34323e, hi: 0.8 },
  // Güneş ufkun hemen altında: ufuk kızıl, ışıma pembe-turuncu
  { e: -2.5, zen: 0x304d8a, hor: 0xd8705a, glow: 0xff6a44, light: 0xff7a48, li: 0, hs: 0x9a86aa, hg: 0x4a3a40, hi: 0.72 },
  // Gün batımı: koyu turuncu ufuk, derin mavi tepe
  { e: 0.5, zen: 0x3f62a2, hor: 0xff9a5e, glow: 0xff7a36, light: 0xff8a48, li: 1.9, hs: 0xb49ab0, hg: 0x5e4840, hi: 0.84 },
  { e: 6, zen: 0x5c8ac6, hor: 0xf8c592, glow: 0xffb468, light: 0xffc07e, li: 3.7, hs: 0xc8c4d6, hg: 0xa08a68, hi: 1.14 },
  { e: 15, zen: 0x77a7de, hor: 0xe0dcd6, glow: 0xffe2b8, light: 0xffe2be, li: 3.8, hs: 0xcbd9ef, hg: 0xb09c78, hi: 1.18 },
  { e: 25, zen: SKY.zenith, hor: SKY.horizon, glow: SKY.sunGlow, light: SKY.sunLight, li: 3.05, hs: SKY.hemiSky, hg: SKY.hemiGround, hi: 1.05 },
];
const _ca = new THREE.Color();
const _cb = new THREE.Color();
const _cc = new THREE.Color();
const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

export class Atmosphere {
  /** Gök ışığı çarpanı (video kayıt kipi: karşı ışıkta gölgede kalan yüzler aydınlansın; oyunda hep 1). */
  fill = 1;
  /** Yer karlı (kış haritası): alttan gelen ışık ottan değil kardan yansır, gölgedeki duvarlar ve uçakların altı aydınlanır. */
  snow = false;
  /**
   * Kar yağışının kapattığı gök 0..1 (snowfall.ts; 2026-12-20): güneş ve ay kısılır, gök ve ufuk grileşir; güneş diski,
   * alacakaranlık ışıması, yıldızlar ve ay söner. haze: pusun yoğunluk çarpanı (yağışta artar, uzaktan bakınca azalır).
   */
  overcast = 0;
  haze = 1;
  readonly sun: THREE.DirectionalLight;
  readonly hemi: THREE.HemisphereLight;
  readonly fog: THREE.Fog;
  private readonly dome: THREE.Mesh;
  private readonly domeMat: THREE.ShaderMaterial;
  /** Güneşe doğru birim vektör. */
  readonly sunDir = new THREE.Vector3();
  /** Ayın yönü (gece ışığı buradan). */
  readonly moonDir = new THREE.Vector3();
  /** Yönlü ışığın geldiği yön (gündüz güneş, gece ay); ışığın konumu gölge alanına göre bundan kurulur (shadows.ts). */
  readonly lightDir = new THREE.Vector3(0, 1, 0);
  /** Gece oranı (0 gündüz, 1 tam gece). */
  night = 0;
  /** Gökyüzü aydınlığı 0..1 (ışıktan etkilenmeyen beyaz şeyler, ör. yoğuşma izi, buna göre kararır). */
  skyLight = 1;
  /** Gün batımı ışıması (bulutların alt yüzü güneşin son ışığıyla); gündüz ve gece siyah. */
  readonly cloudGlow = new THREE.Color(0, 0, 0);
  /** Işımanın gücü 0..1 (cloudGlow = güneş rengi × glow). */
  glow = 0;
  /** Günün saati (son setTime). */
  hour = DAY_START;

  constructor(scene: THREE.Scene) {
    this.fog = new THREE.Fog(SKY.horizon, 1e9, 2e9);
    scene.fog = this.fog;
    scene.background = new THREE.Color(SKY.horizon);
    this.hemi = new THREE.HemisphereLight(SKY.hemiSky, SKY.hemiGround, 1.05);
    this.sun = new THREE.DirectionalLight(SKY.sunLight, 2.9);
    scene.add(this.hemi, this.sun);

    this.domeMat = new THREE.ShaderMaterial({
      uniforms: {
        sunDisc: { value: new THREE.Color(SKY.sunDisc) },
        moonDir: { value: this.moonDir },
        night: { value: 0 },
        veil: { value: 0 },
        ...shared,
      },
      vertexShader: DOME_VS,
      fragmentShader: DOME_FS,
      side: THREE.BackSide,
      depthWrite: false,
      fog: false,
    });
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), this.domeMat);
    this.dome.frustumCulled = false;
    // Opak ağların sonuncusu: yere bakan kamerada gök hiç hesaplanmaz (eskiden ilk çizilip bütün ekranı boyuyordu; 2026-12-13)
    this.dome.renderOrder = 1000;
    scene.add(this.dome);
    this.scene = scene;
    this.setTime(DAY_START);
  }

  private readonly scene: THREE.Scene;

  /**
   * Günün saati: güneşin yeri, gök ve sis renkleri, güneş ve yarım küre ışığı. Güneş ufkun 3° altına inince ışık ayın
   * yönüne geçer (soluk mavi; gece oynanabilir kalsın diye yarım küre ışığı da tamamen sönmez).
   */
  setTime(hour: number): void {
    this.hour = hour;
    const o = this.overcast;
    const { elevation: e, azimuth } = sunAt(hour);
    this.setSun(e, azimuth);
    let i = 0;
    while (i < KEYS.length - 2 && e > KEYS[i + 1].e) i++;
    const a = KEYS[i];
    const b = KEYS[i + 1];
    const t = smooth(a.e, b.e, e);
    const mix = (out: THREE.Color, x: number, y: number) => out.copy(_ca.setHex(x)).lerp(_cb.setHex(y), t);
    mix(shared.atmoZenith.value, a.zen, b.zen);
    mix(shared.atmoHorizon.value, a.hor, b.hor);
    mix(shared.atmoSunColor.value, a.glow, b.glow);
    // Kar yağışı: gök ve ufuk ufkun parlaklığında soğuk griye döner, güneşin sisteki halesi söner; pus koyulaşır
    if (o > 0) {
      const h = shared.atmoHorizon.value;
      const lum = (h.r * 0.3 + h.g * 0.59 + h.b * 0.11) * (1 - 0.14 * o);
      _cc.setRGB(lum * 0.96, lum * 0.99, lum * 1.04);
      shared.atmoZenith.value.lerp(_cc, 0.75 * o);
      h.lerp(_cc, 0.5 * o);
      shared.atmoSunColor.value.lerp(_cc, 0.6 * o);
    }
    shared.atmoFog.value.x = FOG_DENSITY * this.haze;
    shared.atmoFog.value.w = FOG_SUN * (1 - 0.7 * o);
    this.fog.color.copy(shared.atmoHorizon.value);
    (this.scene.background as THREE.Color).copy(shared.atmoHorizon.value);
    mix(this.hemi.color, a.hs, b.hs);
    mix(this.hemi.groundColor, a.hg, b.hg);
    if (this.snow) {
      const g = this.hemi.groundColor;
      const l = (g.r * 0.3 + g.g * 0.59 + g.b * 0.11) * 1.8;
      g.lerp(_ca.setRGB(l * 0.96, l, l * 1.07), 0.85);
    }
    this.hemi.intensity = (a.hi + (b.hi - a.hi) * t) * this.fill * (1 + 0.1 * o);
    // Ay: güneşin karşısında, ufkun en az 25° üstünde
    this.moonDir.set(-this.sunDir.x, 0, -this.sunDir.z);
    if (this.moonDir.lengthSq() < 1e-6) this.moonDir.set(0, 0, 1);
    this.moonDir.normalize().multiplyScalar(Math.cos(Math.max(25, -e) * DEG)).setY(Math.sin(Math.max(25, -e) * DEG));
    const sunI = (a.li + (b.li - a.li) * t) * smooth(-3, 1, e) * (1 - 0.45 * o);
    const moonI = 0.65 * smooth(-3, -10, e) * (1 - 0.55 * o);
    if (sunI >= moonI) {
      mix(this.sun.color, a.light, b.light);
      this.sun.intensity = sunI;
      this.sun.position.copy(this.sunDir);
      this.lightDir.copy(this.sunDir);
    } else {
      this.sun.color.setHex(0xa8bbea);
      this.sun.intensity = moonI;
      this.sun.position.copy(this.moonDir);
      this.lightDir.copy(this.moonDir);
    }
    this.night = smooth(-4, -12, e);
    (this.domeMat.uniforms.night as THREE.IUniform<number>).value = this.night;
    (this.domeMat.uniforms.veil as THREE.IUniform<number>).value = 0.9 * o;
    this.skyLight = (0.4 + 0.6 * smooth(-10, 4, e)) * (1 - 0.12 * o);
    // Bulut ışıması: güneş ufka yaklaşırken başlar, battıktan sonra (yüksek bulutta) bir süre daha sürer
    const gk = smooth(-9, -1.5, e) * (1 - smooth(3, 12, e)) * (1 - 0.75 * o);
    this.glow = gk;
    this.cloudGlow.copy(shared.atmoSunColor.value).multiplyScalar(gk * 1.0);
    this.syncGround();
  }

  private groundMap = '';
  private readonly groundAlbedo = new THREE.Color(...GROUND_ALBEDO.anakara);

  /** Yüklü haritanın yer rengi (her kare çağrılabilir; harita değişince yeniden hesaplar). */
  setGroundFor(map: string): void {
    if (map === this.groundMap) return;
    this.groundMap = map;
    this.groundAlbedo.setRGB(...(GROUND_ALBEDO[map] ?? GROUND_ALBEDO.anakara));
    this.syncGround();
  }

  /** Yerin parlaklığı: güneşin (gece ayın) ve göğün aydınlattığı arazi, Lambert. */
  private syncGround(): void {
    const sunUp = Math.max(this.lightDir.y, 0) * this.sun.intensity;
    _ca.copy(this.sun.color).multiplyScalar(sunUp).add(_cb.copy(this.hemi.color).multiplyScalar(this.hemi.intensity * 0.6));
    shared.atmoGround.value.copy(_ca).multiply(this.groundAlbedo).multiplyScalar(1 / Math.PI);
  }

  /** Güneşin yüksekliği ve pusulası (derece; 0 kuzey, 90 doğu). Harita kuzeyi -Z. */
  setSun(elevation: number, azimuth: number): void {
    const e = (elevation * Math.PI) / 180;
    const a = (azimuth * Math.PI) / 180;
    this.sunDir.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)).normalize();
    shared.atmoSunDir.value.copy(this.sunDir);
    this.sun.position.copy(this.sunDir);
    this.lightDir.copy(this.sunDir);
  }

  /** Her kare: kubbe kameranın merkezinde; sis güvenlik rampası kameranın uzak düzleminden önce kapanır. */
  update(camera: THREE.PerspectiveCamera): void {
    this.dome.position.copy(camera.position);
    this.dome.scale.setScalar(camera.far * 0.9);
    this.fog.near = camera.far * 0.55;
    this.fog.far = camera.far * 0.85;
  }
}
