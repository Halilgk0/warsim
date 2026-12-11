// Kış görünümü (2026-12-11, erken erişim; yılbaşı mevsimi): haritada mantıklı yerlerde kar. Tek gölgelendirici işlevi
// (snowCover) arazi, ağaç, kaya, çalı, kaya sütunu ve yapı malzemelerinde ortak: kar çizgisinin üstünde, dik olmayan ve yukarı
// bakan yüzlerde. Çizgi haritaya göre (SNOW_MAPS): oyunun dünyası güney yarımkürede (öğle güneşi kuzeyde, atmosphere.ts), bu
// yüzden güney (+z) soğuk: çizgi güneye doğru alçalır; güneye bakan yamaç gölgede kalır, kar orada daha aşağı iner. Çizginin
// kenarı iki ölçekte gürültüyle bozulur. Kanyonlarda yalnız yüksek platolarda ince, benekli kar (kızıl toprak arada görünür).
// Pist, asfalt ve beton saha karsız (temizlenmiş). Bedeli piksel başına gürültü örnekleri: çizginin altında (haritanın çoğu)
// iki, karda en çok dokuz; kapalıyken tek dal.

import { MAP_HALF } from '../sim/mapData';

export const snowU = {
  /** 0 kapalı, 1 açık (ayar ve mevsim; winterOn). */
  snowOn: { value: 0 },
  /** Haritanın ortasında kar çizgisi (m). */
  snowLine: { value: 600 },
  /** Çizginin geçiş genişliği (m): kenar gürültüsü de bununla ölçeklenir. */
  snowBand: { value: 200 },
  /** Çizginin z boyunca değişimi (m / m): eksi, güneye (+z) doğru alçalır. */
  snowGradZ: { value: 0 },
  /** 0 tam örtü, 1 benekli ince kar (çöl). */
  snowPatch: { value: 0 },
};

/**
 * Haritaların kar çizgisi (m): orta, kuzey ve güney kenarı. Yükseklik dağılımı tools/sim/kar_yukseklik (200 km):
 * - Anakara: kara ortancası 249 m, üs yerleri 90–510 m, kuzeyde 3.200 m'lik dağlar. Güney üçte birlikte tepelerin çoğu
 *   ve bazı üs yerleri karlı, ortada yaylalar, kuzeyde yalnız yüksekler.
 * - Takımadalar: deniz iklimi; yalnız dağlar (kara ortancası 122 m, zirveler 3.300 m). Üs yerleri karsız.
 * - Kanyonlar: plato 900–1.000 m, yüksek plato 1.140–1.420 m; kar yalnız yüksek platolarda ve kaya sütunlarının tepesinde,
 *   kanyon tabanı ve nehir karsız.
 */
export const SNOW_MAPS: Record<string, { line: number; north: number; south: number; band: number; patch: number }> = {
  anakara: { line: 560, north: 840, south: 300, band: 200, patch: 0 },
  takimada: { line: 700, north: 760, south: 640, band: 220, patch: 0 },
  kanyon: { line: 1070, north: 1110, south: 1030, band: 90, patch: 1 },
};

/** Yüklü harita değişince (ya da açılınca) kar çizgisini ayarla. */
export function setSnowMap(id: string, on: boolean): void {
  const m = SNOW_MAPS[id] ?? SNOW_MAPS.anakara;
  snowU.snowOn.value = on ? 1 : 0;
  snowU.snowLine.value = m.line;
  snowU.snowBand.value = m.band;
  // Kuzey -z, güney +z: z = +MAP_HALF'te güney kenarı
  snowU.snowGradZ.value = (m.south - m.north) / (2 * MAP_HALF);
  snowU.snowPatch.value = m.patch;
}

/** Gölgelendirici parçaları (common'dan sonra): sabitler, gürültü, snowCover ve kar rengi. */
export const SNOW_PARS = /* glsl */ `
  uniform float snowOn;
  uniform float snowLine;
  uniform float snowBand;
  uniform float snowGradZ;
  uniform float snowPatch;
  float snHash( vec2 c ) { return fract( sin( dot( c, vec2( 37.71, 251.17 ) ) ) * 43758.5453 ); }
  /** Dönemli değer gürültüsü (8.192 m'lik karede k hücre; kare sınırında dikiş yok). */
  float snNoise( vec2 lp, float k ) {
    vec2 p = lp * ( k / 8192.0 );
    vec2 i = floor( p );
    vec2 f = fract( p );
    f = f * f * ( 3.0 - 2.0 * f );
    vec2 i1 = mod( i + 1.0, k );
    i = mod( i, k );
    return mix( mix( snHash( i ), snHash( vec2( i1.x, i.y ) ), f.x ), mix( snHash( vec2( i.x, i1.y ) ), snHash( i1 ), f.x ), f.y );
  }
  /** Pikselin yerdeki boyu (m), kabaca: ince desen bundan küçük kalınca ortalamasına söner (uzakta kıpırtı olmasın). */
  float snPx( vec3 wp ) { return length( wp - cameraPosition ) * 0.0015; }
  /** Kar örtüsü (0–1): wp dünya konumu, n görünen yüzün dünya normali. */
  float snowCover( vec3 wp, vec3 n ) {
    if ( snowOn <= 0.0 ) return 0.0;
    vec2 lp = mod( wp.xz, 8192.0 );
    float px = snPx( wp );
    float nz = snNoise( lp, 3.0 ) * 0.6 + snNoise( lp + 31.0, 13.0 ) * 0.4;
    // Güneye bakan (+z) yamaç gölgede: kar daha aşağı iner; kuzeye bakan güneşte erir
    float line = snowLine + wp.z * snowGradZ + ( nz - 0.5 ) * snowBand * 2.2 - snowBand * 0.6 * n.z;
    float k = smoothstep( line - snowBand * 0.5, line + snowBand * 0.5, wp.y );
    // Çizginin altı (haritanın çoğu): ince gürültüler hesaplanmaz
    if ( k <= 0.0 ) return 0.0;
    // Dik yüzde tutunmaz; eşik yer yer oynar (yamaçta kaya çıkıntıları). İki oktav (60 ve 23 m): tek oktav değer gürültüsü
    // eşikte ızgara gibi kareler çiziyordu.
    float rk = mix( 0.5, snNoise( lp + 17.0, 136.0 ), 1.0 - smoothstep( 15.0, 30.0, px ) ) * 0.6
      + mix( 0.5, snNoise( lp + 41.0, 353.0 ), 1.0 - smoothstep( 4.0, 8.0, px ) ) * 0.4;
    k *= smoothstep( 0.45, 0.88, n.y + ( rk - 0.5 ) * 0.26 );
    if ( snowPatch > 0.0 ) {
      // Çöl: ince kar, kızıl toprak ve çalılar beneklerle görünür (çizgiden uzaklaştıkça örtü kapanır). Uzakta benekler
      // seçilmez: ortalama örtü (toprak %18 karışır).
      float f1 = 1.0 - smoothstep( 6.0, 12.0, px );
      float p = mix( 0.5, snNoise( lp, 180.0 ), f1 ) * 0.5
        + mix( 0.5, snNoise( lp + 7.0, 820.0 ), 1.0 - smoothstep( 1.5, 3.0, px ) ) * 0.3
        + mix( 0.5, snNoise( lp + 3.0, 3100.0 ), 1.0 - smoothstep( 0.4, 0.8, px ) ) * 0.2;
      float pk = mix( 0.82, smoothstep( 0.42, 0.6, p + k * 0.22 ), f1 );
      k *= mix( 1.0, pk, snowPatch );
    }
    return k * snowOn;
  }
  /** Kar rengi (doğrusal): hafif mavimsi beyaz, ince ton oynaması (yakında); ışığı malzeme verir. */
  vec3 snowColor( vec3 wp ) {
    vec2 lp = mod( wp.xz, 8192.0 );
    float px = snPx( wp );
    float t = mix( 0.5, snNoise( lp, 2900.0 ), 1.0 - smoothstep( 0.4, 0.8, px ) ) * 0.6
      + mix( 0.5, snNoise( lp + 5.0, 90.0 ), 1.0 - smoothstep( 20.0, 40.0, px ) ) * 0.4;
    return vec3( 0.84, 0.87, 0.92 ) * ( 0.94 + 0.09 * t );
  }
`;

/**
 * Bitki, kaya ve sütun malzemelerine kar (color_fragment'tan sonra): yalnız yukarı bakan yüz (ekran türeviyle yüz normali;
 * görünen yüz). vCloudW (bulut gölgesinin dünya konumu) malzemede tanımlı olmalı. k: örtünün en çoğu (yaprakta biraz az).
 */
export function snowOnTop(k: number): string {
  return /* glsl */ `
    if ( snowOn > 0.0 ) {
      vec3 snN = normalize( cross( dFdx( vCloudW ), dFdy( vCloudW ) ) );
      float snK = snowCover( vCloudW, vec3( 0.0, 1.0, 0.0 ) ) * smoothstep( 0.2, 0.75, snN.y );
      if ( snK > 0.0 ) diffuseColor.rgb = mix( diffuseColor.rgb, snowColor( vCloudW ), snK * ${k.toFixed(2)} );
    }
  `;
}

type Shader = { uniforms: Record<string, unknown>; fragmentShader: string };

/**
 * Bitki ve kaya malzemesine kar ekle (linkCloudShadow'dan sonra çağır). Renk işlemlerinin hepsinden sonra (ışıktan önce):
 * yaprak ve taş dokusu karın üstüne binmesin.
 */
export function linkSnow(shader: Shader, k = 0.9): void {
  Object.assign(shader.uniforms, snowU);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', `#include <common>\n${SNOW_PARS}`)
    .replace('#include <emissivemap_fragment>', `${snowOnTop(k)}\n#include <emissivemap_fragment>`);
}
