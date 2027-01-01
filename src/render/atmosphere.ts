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
import { mulberry32 } from '../core/math';
import { DAY_LENGTH, DAY_START, sunAt } from '../sim/daylight';
import { NOISE3, noiseU } from './noiseTex';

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

/** Bulut gölgesinin hesaplandığı ortalama yükseklik (m). */
export const CLOUD_SHADE_H = 2300;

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
  /** Yere düşen ışık (Lambert payıyla, 1/π): güneşin ya da ayın dik ışığı, göğün ışığı ve ışığın yönü (skin.ts: yansıyan arazi). */
  atmoSunE: { value: new THREE.Color(0.8, 0.8, 0.75) },
  atmoSkyE: { value: new THREE.Color(0.2, 0.22, 0.25) },
  atmoLightDir: { value: new THREE.Vector3(0, 1, 0) },
  /** Sabah pusu (mist.ts): x güç (0 yok), y 1 / harita boyu, zw rüzgâr kayması (m); dokuda taban, yoğunluk, desen. */
  atmoMist: { value: new THREE.Vector4(0, 1, 0, 0) },
  atmoMistMap: { value: new THREE.DataTexture(new Uint8Array(4), 1, 1) as THREE.Texture },
  /** Bulut gölgesi haritası (clouds.ts doldurur). cloudShadow: xy rüzgâr kayması (m), z 1 / alan, w güç (0 kapalı). */
  cloudMap: { value: null as THREE.Texture | null },
  cloudShadow: { value: new THREE.Vector4(0, 0, 1, 0) },
  cloudSun: { value: new THREE.Vector3(0, 1, 0) },
  /** Tam örtünün altında gök ışığının değişimi (clouds.ts doldurur; tam 0: hava olayları kapalı, eski görünüm). */
  cloudFill: { value: 0 },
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

/** Sisin ve göğün işlevleri; köşe gölgelendiricisi isterse kendisi ekler (parçaya sis parçası getirir). */
export const FOG_FN = /* glsl */ `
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
    return 0.74 * ( 1.0 - exp( - atmoMist.x * d * path * 0.8 ) );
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
  #ifndef CLOUD_SHADE_OWN
    uniform sampler2D cloudMap;
    uniform vec4 cloudShadow;
    uniform vec3 cloudSun;
    uniform float cloudFill;
  #endif
#endif
`;

/**
 * Bulut gölgesi her ışıklı, sisli malzemede (2026-12-31: uçak, mühimmat, personel, duman da bulutun altında kararır). Zemin, ağaç ve
 * yapılar kendi satırını taşır (clouds.ts linkCloudShadow, CLOUD_SHADE_OWN). cloudLit: güneşin geçen payı; CLOUD_SHADE_LATE tanımlı
 * malzeme onu kendi ışık hesabında kullanır (skin.ts). Bulut katından yukarıdaki uçağa gölge düşmez.
 * Yalnız hava olayları açıkken (cloudFill): kapalıyken gök ve uçaklar eskisi gibi.
 */
THREE.ShaderChunk.lights_fragment_end += /* glsl */ `
float cloudLit = 1.0;
#if defined( USE_FOG ) && !defined( CLOUD_SHADE_OWN )
  if ( cloudFill != 0.0 && cloudShadow.w > 0.0 ) {
    vec3 cwp = cameraPosition + vFogRel;
    vec2 cp = cwp.xz + cloudSun.xz * ( ( ${CLOUD_SHADE_H.toFixed(1)} - cwp.y ) / max( cloudSun.y, 0.12 ) ) - cloudShadow.xy;
    float cs = texture2D( cloudMap, cp * cloudShadow.z + 0.5 ).r * ( 1.0 - smoothstep( 1500.0, 2700.0, cwp.y ) );
    cloudLit = 1.0 - cs * cloudShadow.w;
    reflectedLight.indirectDiffuse *= 1.0 + cloudFill * cs * cs;
    #ifndef CLOUD_SHADE_LATE
      reflectedLight.directDiffuse *= cloudLit;
      reflectedLight.directSpecular *= cloudLit;
    #endif
  }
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
export const GRADE_FN = /* glsl */ `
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
THREE.ShaderChunk.tonemapping_pars_fragment += GRADE_FN;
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

/**
 * Ayrıntılı gece göğü (2026-12-27; Orta ve üstü, NIGHT_DETAIL 1 ve 2; Düşük'te eski yıldızlar ve ay). Yalnız gök piksellerinde ve
 * yalnız geceleyin hesaplanır.
 * - Yıldızlar küpün yüzlerinde hücre hücre: hücrede en çok bir yıldız, yeri rastgele, yuvarlaklığı gerçek açıdan. Boyları,
 *   parlaklıkları ve renkleri farklı; hafifçe kırpışır (ufka yakında daha çok). Alacakaranlıkta önce parlaklar çıkar.
 * - Samanyolu: yumuşak bir kuşak, ortası parlak ve toz şeritli. Gök geceyle birlikte döner (starTurn).
 * - Ayın yüzünde soluk denizler, çevresinde hale. Arada bir kayan yıldız. Kışın bazı geceler kuzeyde alçakta kutup ışığı.
 */
const NIGHT_PARS = /* glsl */ `
#if NIGHT_DETAIL > 0
  uniform float skyTime;
  uniform mat3 starTurn;
  uniform vec4 aurora;
  uniform vec4 meteorHead;
  uniform vec3 meteorTail;
  ${NOISE3}
  vec4 skyHash( vec3 p ) {
    vec4 q = fract( p.xyzx * vec4( 0.1031, 0.1030, 0.0973, 0.1099 ) );
    q += dot( q, q.wzxy + 33.33 );
    return fract( ( q.xxyz + q.yzzw ) * q.zywx );
  }
  /** Bir yıldız katı: yüz başına n × n hücre, doluluk, en sönük ve en parlak, en parlağın yarıçapı (piksel). low: ufka yakınlık. */
  vec3 starLayer( vec3 d, float n, float fill, float lo, float hi, float wide, float px, float nv, float low ) {
    vec3 a = abs( d );
    vec3 f = a.x >= a.y && a.x >= a.z ? vec3( d.yz / a.x, d.x > 0.0 ? 0.0 : 1.0 )
      : a.y >= a.z ? vec3( d.xz / a.y, d.y > 0.0 ? 2.0 : 3.0 ) : vec3( d.xy / a.z, d.z > 0.0 ? 4.0 : 5.0 );
    vec2 c = floor( ( f.xy * 0.5 + 0.5 ) * n );
    vec4 h = skyHash( vec3( c + 0.5, f.z * 17.0 + n ) );
    // Yüzün köşesinde hücre gökte daha küçük: yıldız o oranda seyrek, yoksa küpün köşeleri kalabalık görünür
    float area = 1.0 + dot( f.xy, f.xy );
    if ( h.x * area * sqrt( area ) > fill ) return vec3( 0.0 );
    vec4 k = skyHash( vec3( c.yx + 3.5, f.z * 29.0 + n ) );
    vec2 o = ( c + 0.12 + 0.76 * h.yz ) / n * 2.0 - 1.0;
    vec3 s = f.z < 1.5 ? vec3( sign( d.x ), o ) : f.z < 3.5 ? vec3( o.x, sign( d.y ), o.y ) : vec3( o, sign( d.z ) );
    vec3 e = d - normalize( s );
    // Çoğu sönük, azı parlak
    float mag = k.x * k.x * k.x;
    float r = max( px, 7.5e-4 ) * mix( 0.8, wide, mag );
    float b = mix( lo, hi, mag ) * exp( - dot( e, e ) / ( r * r ) );
    b *= smoothstep( 0.72 * ( 1.0 - mag ), 0.72 * ( 1.0 - mag ) + 0.28, nv );
    b *= 1.0 + mix( 0.1, 0.5, low ) * sin( skyTime * ( 2.0 + 5.0 * k.y ) + k.z * 60.0 );
    vec3 tint = k.w < 0.62 ? mix( vec3( 0.74, 0.85, 1.0 ), vec3( 1.0 ), k.w / 0.62 ) : mix( vec3( 1.0, 0.95, 0.84 ), vec3( 1.0, 0.7, 0.46 ), ( k.w - 0.62 ) / 0.38 );
    return mix( vec3( 1.0 ), tint, 0.4 + 0.6 * mag ) * b;
  }
  /** Ayın bir denizi: merkez, yarıçap (ayın yarıçapına göre). */
  float moonSea( vec2 p, vec2 c, float r ) {
    return 1.0 - smoothstep( r * 0.45, r * 1.15, length( p - c ) );
  }
  /** Kutup ışığı: ufka yakın, birbirinin ardında perdeler. Alt kenarı keskin ve kıvrımlı, yukarı doğru ışın ışın söner. */
  vec3 auroraLight( vec3 d ) {
    float az = atan( d.x, - d.z ) - aurora.z;
    az -= 6.2832 * floor( az / 6.2832 + 0.5 );
    float env = 1.0 - smoothstep( 0.5, 1.4, abs( az ) );
    if ( env <= 0.0 || d.y > 0.7 ) return vec3( 0.0 );
    float t = aurora.y;
    vec3 sum = vec3( 0.03, 0.2, 0.1 ) * exp( - d.y * 6.0 );
    #if NIGHT_DETAIL > 1
      const int CURTAINS = 3;
    #else
      const int CURTAINS = 2;
    #endif
    for ( int i = 0; i < CURTAINS; i ++ ) {
      float k = float( i );
      float x = az * ( 1.5 + 0.45 * k ) + k * 5.3;
      float n0 = aNoise( vec3( x * 1.3 + t * 0.018, k * 7.0, t * 0.02 ) );
      float n1 = aNoise( vec3( x * 4.1 - t * 0.03, k * 3.0 + 40.0, t * 0.05 ) );
      float foot = 0.05 + 0.055 * k + 0.16 * ( n0 - 0.5 ) + 0.05 * ( n1 - 0.5 );
      float u = ( d.y - foot ) / ( aurora.w * ( 0.5 + 0.9 * n1 ) );
      if ( u < -0.1 || u > 4.0 ) continue;
      float ray = aNoise( vec3( az * 34.0 + n1 * 5.0 + u * 0.35, k * 11.0, t * 0.22 ) );
      ray = 0.35 + 0.95 * ray * ( 0.65 + 0.7 * aNoise( vec3( az * 95.0 + n1 * 9.0, k * 13.0, t * 0.4 ) ) );
      // Parlak kümeler perde boyunca yavaşça yer değiştirir
      float lit = smoothstep( 0.28, 0.78, aNoise( vec3( x * 2.2 + t * 0.04, 60.0 + k, t * 0.03 ) ) );
      float body = smoothstep( -0.07, 0.1, u ) * exp( -1.7 * max( u, 0.0 ) );
      sum += mix( vec3( 0.1, 0.85, 0.38 ), vec3( 0.44, 0.16, 0.74 ), smoothstep( 0.3, 1.7, u ) ) * ( body * ray * lit * ( 1.0 - 0.22 * k ) );
    }
    return sum * env * aurora.x;
  }
#endif
`;

const DOME_FS = /* glsl */ `
  uniform vec3 sunDisc;
  uniform vec3 moonDir;
  uniform float night;
  uniform float veil;
  ${FOG_FN}
  ${NIGHT_PARS}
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
    // Gece: yıldızlar ve ay
    float nv = night * ( 1.0 - veil );
    #if NIGHT_DETAIL > 0
      float px = 0.7071 * length( vec2( length( dFdx( d ) ), length( dFdy( d ) ) ) );
      if ( nv > 0.0 && d.y > -0.02 ) {
        // Ufukta hava kalın: yıldız ve Samanyolu söner; ayın çevresinde ışığında kaybolur
        float air = smoothstep( 0.0, 0.11, d.y );
        vec3 md = d - moonDir;
        float mr = length( md );
        float dark = air * ( 1.0 - 0.8 * exp( - mr * 5.5 ) );
        vec3 q = starTurn * d;
        // Samanyolu: kuşağın düzlemine uzaklık, parlak ortası, bulut bulut dokusu, ortasından geçen toz şeridi
        float band = dot( q, vec3( 0.3853, -0.4504, -0.8054 ) );
        float heart = pow( max( dot( q, vec3( -0.7790, 0.3090, -0.5455 ) ), 0.0 ), 4.0 );
        float n1 = aNoise( q * 4.3 + 11.0 );
        float n2 = aNoise( q * 10.7 + 5.0 );
        #if NIGHT_DETAIL > 1
          float n3 = 0.62 * aNoise( q * 25.0 ) + 0.38 * aNoise( q * 57.0 + 3.0 );
        #else
          float n3 = aNoise( q * 25.0 );
        #endif
        float mwW = mix( 0.1, 0.17, heart );
        float mw = exp( - band * band / ( mwW * mwW ) ) * ( 0.3 + 0.9 * heart );
        float rift = smoothstep( 0.0, 0.055, abs( band + ( n2 - 0.5 ) * 0.09 + ( n3 - 0.5 ) * 0.05 + 0.012 ) );
        mw *= smoothstep( 0.3, 0.72, n1 * 0.34 + n2 * 0.33 + n3 * 0.33 ) * mix( 1.0, 0.25 + 0.75 * rift, 0.35 + 0.65 * heart );
        sky += mix( vec3( 0.52, 0.64, 0.95 ), vec3( 0.86, 0.82, 0.86 ), heart * 0.55 ) * ( mw * 0.09 * nv * nv * dark );
        if ( aurora.x > 0.0 ) sky += auroraLight( d ) * ( nv * smoothstep( -0.01, 0.05, d.y ) );
        if ( dark > 0.0 ) {
          float low = 1.0 - smoothstep( 0.05, 0.6, d.y );
          vec3 st = starLayer( q, 13.0, 0.6, 0.22, 1.35, 2.1, px, nv, low ) + starLayer( q, 44.0, 0.55, 0.07, 0.4, 1.35, px, nv, low );
          #if NIGHT_DETAIL > 1
            st += starLayer( q, 112.0, 0.2 + 1.3 * mw, 0.04, 0.17, 1.0, px, nv, low );
          #endif
          sky += st * ( dark * nv );
        }
        // Kayan yıldız: parlak baş, incelip sönen kuyruk
        if ( meteorHead.w > 0.0 ) {
          vec3 ab = meteorTail - meteorHead.xyz;
          float s = clamp( dot( d - meteorHead.xyz, ab ) / dot( ab, ab ), 0.0, 1.0 );
          vec3 e = d - meteorHead.xyz - ab * s;
          float w = max( px, 5.0e-4 ) * ( 1.35 - 0.85 * s );
          sky += vec3( 0.85, 0.94, 1.0 ) * ( exp( - dot( e, e ) / ( w * w ) ) * ( 1.0 - s ) * ( 1.0 - s ) * meteorHead.w * air * nv );
        }
        // Ay: yüzünde soluk denizler (dolunay: güneşin karşısında), kenarında dar ve geniş hale
        const float MOON_R = 0.0224;
        float mh = max( mr - MOON_R, 0.0 );
        sky += vec3( 0.20, 0.24, 0.34 ) * ( 0.75 * exp( - mh * 38.0 ) + 0.42 * exp( - mh * 13.0 ) + 0.1 * exp( - mh * 4.5 ) ) * nv;
        if ( mr < MOON_R + 2.0 * px ) {
          vec3 mx = normalize( vec3( moonDir.z, 0.0, - moonDir.x ) );
          vec2 p0 = vec2( dot( md, mx ), dot( md, cross( moonDir, mx ) ) ) / MOON_R;
          // Denizlerin kıyısı girintili çıkıntılı, komşular birbirine karışır
          vec2 p = p0 + 0.42 * ( vec2( aNoise( vec3( p0 * 2.6, 31.0 ) ), aNoise( vec3( p0 * 2.6, 57.0 ) ) ) - 0.5 );
          float sea = max( max( moonSea( p, vec2( -0.28, 0.46 ), 0.44 ), moonSea( p, vec2( 0.26, 0.42 ), 0.3 ) ), max( moonSea( p, vec2( 0.42, 0.12 ), 0.34 ), moonSea( p, vec2( -0.62, 0.1 ), 0.42 ) ) );
          sea = max( sea, max( max( moonSea( p, vec2( 0.7, -0.1 ), 0.18 ), moonSea( p, vec2( 0.8, 0.27 ), 0.11 ) ), max( moonSea( p, vec2( -0.26, -0.3 ), 0.3 ), moonSea( p, vec2( -0.56, -0.34 ), 0.2 ) ) ) );
          sea *= 0.75 + 0.5 * aNoise( vec3( p * 5.0 + 20.0, 3.0 ) );
          float ground = 1.0 - 0.46 * sea + 0.16 * ( aNoise( vec3( p * 9.0 + 50.0, 9.0 ) ) - 0.5 );
          // Güneydeki genç kraterin ışınları
          ground += 0.14 * ( 1.0 - smoothstep( 0.03, 0.4, length( p0 - vec2( -0.12, -0.66 ) ) ) );
          vec3 face = vec3( 0.68, 0.685, 0.68 ) * ground * ( 1.0 - 0.14 * dot( p0, p0 ) );
          sky = mix( sky, face, ( 1.0 - smoothstep( MOON_R - px, MOON_R + px, mr ) ) * nv );
        }
      }
    #else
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
    #endif
    gl_FragColor = vec4( sky, 1.0 );
    #include <tonemapping_fragment>
    #if NIGHT_DETAIL > 0
      // Karanlık gökte renk geçişi 8 bitte basamak basamak görünüyordu: yarım basamaklık kum
      gl_FragColor.rgb += ( skyHash( vec3( gl_FragCoord.xy, 7.0 ) ).xyz - 0.5 ) * ( nv / 255.0 );
    #endif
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
/**
 * Tam bulutun altında gök ışığı, açık göğe göre (gündüz; sağanakta 0,45 az): güneşli > kapalı > ince yağmur > sağanak sırası
 * bozulmasın, gölgeyle güneşli yer arasındaki fark hava olaylarından önceki gibi (~2 kat) kalsın. 1'in altındayken kapalı havada
 * toprak simsiyahtı.
 */
const SHADE_FILL = 1.9;

const _ca = new THREE.Color();
/** Göğün döndüğü kutup: güneyde, enlem kadar yüksekte. */
const _pole = new THREE.Vector3(0, Math.sin(40 * DEG), Math.cos(40 * DEG));
const _turn = new THREE.Matrix4();
const _ms = new THREE.Vector3();
const _mt = new THREE.Vector3();
const _md = new THREE.Vector3();
const _cb = new THREE.Color();
const _cc = new THREE.Color();
/** Karın yansıttığı ışık (doğrusal renk). */
const SNOW_ALBEDO = new THREE.Color(0.66, 0.7, 0.76);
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
  /**
   * Yağmur bulutunun altındaki karanlık 0..1 (weather.ts; 2026-12-31): gök kar yağışındakinden koyu, yerden ışık yansımaz. Güneş
   * ışığı burada az kısılır: bulutun gölgesi (clouds.ts) onu zaten yer yer keser, uzaktaki güneşli yama güneşli kalır.
   */
  gloom = 0;
  /** Yağışın şiddeti 0..1: karanlığın ne kadarı (ince yağmurda gök açık gri, sağanakta koyu). */
  pour = 0;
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
  /** Işığın azlığı (0 gündüz, gün batımında ~0,5, karanlıkta 1): art yakıcı alevi güneş alçalırken belirginleşir, gece beklemez. */
  dim = 0;
  /** Gökyüzü aydınlığı 0..1 (ışıktan etkilenmeyen beyaz şeyler, ör. yoğuşma izi, buna göre kararır). */
  skyLight = 1;
  /** Gün batımı ışıması (bulutların alt yüzü güneşin son ışığıyla); gündüz ve gece siyah. */
  readonly cloudGlow = new THREE.Color(0, 0, 0);
  /**
   * Bulutun tam altında gökten gelen ışık, açık göğe göre (clouds.ts): bulut güneşi keserken kendisi dağınık ışık verir, göz de karanlığa
   * alışır. Yarım küre ışığı yağmur bulutunun altında zaten artmıştır, kalan burada; gece artış az.
   */
  shadeFill = 1;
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
        ...this.nightU,
        ...noiseU,
        ...shared,
      },
      defines: { NIGHT_DETAIL: 0 },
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
    const g = this.gloom;
    // Yağmur bulutunun altındaki karanlık: yağmıyorken ve ince yağarken az, sağanakta tam
    const d = g * (0.45 + 0.55 * this.pour);
    // Sağanak (yağışın üst yarısı): gök, pus ve ışık belirgin koyulaşır (2027-01-01, kullanıcı isteği; yoğun pus göğü ince yağmurdakinden
    // açık gösteriyordu)
    const s = g * smooth(0.55, 1, this.pour);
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
      const lum = (h.r * 0.3 + h.g * 0.59 + h.b * 0.11) * (1 - 0.14 * o - 0.3 * d) * (1 - 0.32 * s);
      _cc.setRGB(lum * 0.96, lum * 0.99, lum * 1.04);
      shared.atmoZenith.value.lerp(_cc, 0.75 * o);
      h.lerp(_cc, (0.5 + 0.3 * s) * o);
      shared.atmoSunColor.value.lerp(_cc, 0.6 * o);
    }
    shared.atmoFog.value.x = FOG_DENSITY * this.haze;
    this.glare = FOG_SUN * (1 - 0.7 * o);
    shared.atmoFog.value.w = this.glare;
    this.fog.color.copy(shared.atmoHorizon.value);
    (this.scene.background as THREE.Color).copy(shared.atmoHorizon.value);
    mix(this.hemi.color, a.hs, b.hs);
    mix(this.hemi.groundColor, a.hg, b.hg);
    if (this.snow) {
      const g = this.hemi.groundColor;
      const l = (g.r * 0.3 + g.g * 0.59 + g.b * 0.11) * 1.8;
      g.lerp(_ca.setRGB(l * 0.96, l, l * 1.07), 0.85);
    }
    // Kapalı gök her yandan eşit, renksiz ışık verir: güneş gidince ortalık kararır ama gölgeler dolar (yoksa öğlen yağmurunda beton ve
    // hangarlar simsiyahtı)
    if (g > 0) {
      const c = this.hemi.color;
      const l = c.r * 0.3 + c.g * 0.59 + c.b * 0.11;
      c.lerp(_cc.setRGB(l * 0.97, l, l * 1.04), 0.7 * g);
    }
    const up = 1 + 0.1 * o + 0.45 * g;
    this.hemi.intensity = (a.hi + (b.hi - a.hi) * t) * this.fill * up * (1 - 0.16 * s);
    this.shadeFill = (SHADE_FILL - 0.45 * d - 0.5 * smooth(0, -10, e)) / up;
    // Ay: güneşin karşısında, ufkun en az 25° üstünde
    this.moonDir.set(-this.sunDir.x, 0, -this.sunDir.z);
    if (this.moonDir.lengthSq() < 1e-6) this.moonDir.set(0, 0, 1);
    this.moonDir.normalize().multiplyScalar(Math.cos(Math.max(25, -e) * DEG)).setY(Math.sin(Math.max(25, -e) * DEG));
    const sunI = (a.li + (b.li - a.li) * t) * smooth(-3, 1, e) * (1 - 0.45 * o + 0.27 * g);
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
    this.dim = smooth(8, -8, e);
    (this.domeMat.uniforms.night as THREE.IUniform<number>).value = this.night;
    (this.domeMat.uniforms.veil as THREE.IUniform<number>).value = 0.9 * o;
    this.skyLight = (0.4 + 0.6 * smooth(-10, 4, e)) * (1 - 0.12 * o);
    // Bulut ışıması: güneş ufka yaklaşırken başlar, battıktan sonra (yüksek bulutta) bir süre daha sürer
    const gk = smooth(-9, -1.5, e) * (1 - smooth(3, 12, e)) * (1 - 0.75 * o);
    this.glow = gk;
    this.cloudGlow.copy(shared.atmoSunColor.value).multiplyScalar(gk * 1.0);
    this.syncGround();
  }

  private glare = FOG_SUN;

  /**
   * Güneş bulutun arkasındayken (her kare, setTime'dan sonra): pusta güneşin halesi söner, uçağın metalinde yansıyan yer kararır.
   * sun: güneşin kamera çevresinde görünen payı 0..1.
   */
  setSunSeen(sun: number): void {
    shared.atmoFog.value.w = this.glare * (0.4 + 0.6 * sun);
    if (sun === this.sunSeen) return;
    this.sunSeen = sun;
    this.syncGround();
  }

  private sunSeen = 1;

  /** Ayrıntılı gece göğü (NIGHT_PARS). aurora: güç, evre (sn), yön (radyan; 0 kuzey), perdenin boyu. */
  private readonly nightU = {
    skyTime: { value: 0 },
    starTurn: { value: new THREE.Matrix3() },
    aurora: { value: new THREE.Vector4(0, 0, 0, 0.16) },
    meteorHead: { value: new THREE.Vector4() },
    meteorTail: { value: new THREE.Vector3() },
  };

  /** Gece göğünün ayrıntısı (QUALITY.life): 0 eski yıldızlar ve ay, 1 Orta, 2 Yüksek ve Ultra. */
  setNightDetail(n: number): void {
    if (this.domeMat.defines.NIGHT_DETAIL === n) return;
    this.domeMat.defines.NIGHT_DETAIL = n;
    this.domeMat.needsUpdate = true;
  }

  /**
   * Her kare: gökyüzünün dönüşü, kırpışma, kayan yıldız, kutup ışığı. t: görüntünün saati (sn), dt: bu karede geçen. worldTime
   * dünya zamanı: kutup ışığının hangi gece, hangi saatlerde görüneceği ondan (her cihazda aynı gece).
   */
  setNight(t: number, dt: number, worldTime: number, winter: boolean): void {
    if (!this.night || !this.domeMat.defines.NIGHT_DETAIL) {
      this.nightU.aurora.value.x = 0;
      return;
    }
    const u = this.nightU;
    u.skyTime.value = t % 3600;
    // Gök, güneş gibi güneydeki kutbun çevresinde döner (haritaların enlemi: sim/daylight.ts)
    u.starTurn.value.setFromMatrix4(_turn.makeRotationAxis(_pole, (-this.hour / 24) * Math.PI * 2));
    // Kutup ışığı: kışın gecelerin yarıya yakınında, birkaç saat; yavaşça belirir ve söner
    let want = 0;
    if (winter) {
      const rng = mulberry32(Math.floor(worldTime / DAY_LENGTH + DAY_START / 24 + 0.5) * 7919 + 101);
      if (rng() < 0.45) {
        const h = this.hour < 12 ? this.hour + 24 : this.hour;
        const from = 20.4 + rng() * 2.2;
        const to = from + 2.6 + rng() * 3;
        want = smooth(from, from + 0.7, h) * (1 - smooth(to - 0.9, to, h)) * (0.7 + 0.3 * rng());
        u.aurora.value.z = (rng() - 0.5) * 0.7;
        u.aurora.value.w = 0.12 + rng() * 0.08;
      }
    }
    u.aurora.value.x += (want * 0.2 - u.aurora.value.x) * (1 - Math.exp(-dt / 10));
    if (u.aurora.value.x < 0.002 && !want) u.aurora.value.x = 0;
    u.aurora.value.y = t % 20000;
    // Kayan yıldız: 17 saniyelik dilimlerin yarısında bir tane, bir saniyeden kısa; saatten bulunur (durum tutulmaz)
    const slot = Math.floor(t / 17);
    const m = mulberry32(slot * 104729 + 13);
    u.meteorHead.value.w = 0;
    if (m() < 0.55) {
      const len = 0.45 + m() * 0.6;
      const p = (t - slot * 17 - m() * 15.5) / len;
      const az = m() * Math.PI * 2;
      const el = (10 + m() * 42) * DEG;
      const lean = (m() - 0.5) * 2.2;
      const arc = 0.2 + m() * 0.24;
      if (p > 0 && p < 1) {
        _ms.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
        // Teğet: çoğunlukla aşağı doğru, yana yatık
        _mt.set(Math.cos(az), 0, Math.sin(az)).multiplyScalar(Math.sin(lean));
        _md.set(Math.sin(az) * Math.sin(el), -Math.cos(el), -Math.cos(az) * Math.sin(el)).multiplyScalar(Math.cos(lean)).add(_mt);
        const at = (s: number, out: { x: number; y: number; z: number }) => {
          _mt.copy(_ms).addScaledVector(_md, s * arc).normalize();
          out.x = _mt.x;
          out.y = _mt.y;
          out.z = _mt.z;
        };
        at(p, u.meteorHead.value);
        at(Math.max(0, p - 0.45), u.meteorTail.value);
        u.meteorHead.value.w = Math.sin(Math.PI * Math.min(1, p * 1.05)) * (0.6 + 0.6 * m());
      }
    }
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

  /** Yerin parlaklığı: güneşin (gece ayın) ve göğün aydınlattığı arazi, Lambert. Karlı haritada çıplak metalin altı otu değil karı yansıtır. */
  private syncGround(): void {
    const seen = 0.1 + 0.9 * this.sunSeen;
    const sunUp = Math.max(this.lightDir.y, 0) * this.sun.intensity * seen;
    shared.atmoSunE.value.copy(this.sun.color).multiplyScalar((this.sun.intensity * seen) / Math.PI);
    shared.atmoSkyE.value.copy(this.hemi.color).multiplyScalar((this.hemi.intensity * 0.6) / Math.PI);
    shared.atmoLightDir.value.copy(this.lightDir);
    _ca.copy(this.sun.color).multiplyScalar(sunUp).add(_cb.copy(this.hemi.color).multiplyScalar(this.hemi.intensity * 0.6));
    _cc.copy(this.groundAlbedo);
    if (this.snow) _cc.lerp(SNOW_ALBEDO, 0.75);
    shared.atmoGround.value.copy(_ca).multiply(_cc).multiplyScalar(1 / Math.PI);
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
