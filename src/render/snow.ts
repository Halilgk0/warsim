// Kış görünümü (2026-12-11, erken erişim; yılbaşı mevsimi). 2026-12-12'den beri kar haritanın her yerinde (kullanıcı: "yalnız
// yüksek yerlere koymuşsun, her yerde olmalı"), ama her yerde aynı derinlikte değil:
// - Her haritanın alçakta bir taban derinliği var (SNOW_MAPS base); eski kar çizgisinden yukarıda derinlik artar. Örtü =
//   derinlik − yüzeyin pürüzü: ince yerde kuru ot, toprak, kızıl kaya seçilir, derin yerde kapanır. Dik yüzde tutunmaz.
// - Oyunun dünyası güney yarımkürede (öğle güneşi kuzeyde, atmosphere.ts): güneye (+z) bakan yamaç gölgede, karı derin.
// - Deniz ve nehir kıyısında dar bir şerit karsız.
// Arazinin karı terrain.ts'te (zemin dokusu örnekleriyle: ek gürültü hesabı yok), yapılarınki arch.ts'te (yüzeye göre: pist
// küremesi, yolda tekerlek izi, çatı), çatıdaki kalın kar ve duvar dibi yığınları snowPile.ts'te (geometri).
// Burada ortak parçalar: haritanın değerleri, derinlik, bitki ve kaya örtüsü, kar rengi.

import * as THREE from 'three';
import { mulberry32 } from '../core/math';
import { MAP_HALF } from '../sim/mapData';

const TEX = 128;

/**
 * Kar gürültüsü: döşenen 128 × 128 doku, bir kez (kış haritası ilk açılınca). Ortalama 0,5: uzakta küçültülmüş düzeyler
 * nötre döner, kıpırtı olmaz. R büyük dalga (karede 4–16 tepe), G orta (12–40), B ince (40–64), A boyuna çizgi (enine ~35, boyuna
 * 3; küreme ve teker izi). Rastgele yerlere serpilen yumuşak lekelerden: kafes gürültüsünün ızgarası eğik bakışta karda
 * kareli desen olarak görünüyordu. Hesaplanan gürültü hem pahalı hem de hücre sınırında sert kenar veriyordu.
 */
function snowTexture(): THREE.DataTexture {
  const rng = mulberry32(271828);
  const data = new Uint8Array(TEX * TEX * 4);
  const acc = new Float32Array(TEX * TEX);
  // Yumuşak lekeler (yarıçap sx, sy piksel; kenarda sarar): alanı beş kat örtecek sayıda, ağırlık w
  const add = (sx: number, sy: number, w: number): void => {
    const n = Math.round((TEX * TEX * 1.6) / (sx * sy));
    const rx = Math.ceil(sx * 2.2);
    const ry = Math.ceil(sy * 2.2);
    const ex = new Float32Array(rx * 2 + 1);
    const ey = new Float32Array(ry * 2 + 1);
    const amp = w / Math.sqrt(1.6);
    for (let k = 0; k < n; k++) {
      const cx = rng() * TEX;
      const cy = rng() * TEX;
      const ix = Math.floor(cx);
      const iy = Math.floor(cy);
      const a = (rng() < 0.5 ? -1 : 1) * amp;
      for (let i = -rx; i <= rx; i++) ex[i + rx] = Math.exp(-(((ix + i - cx) / sx) ** 2));
      for (let j = -ry; j <= ry; j++) ey[j + ry] = a * Math.exp(-(((iy + j - cy) / sy) ** 2));
      for (let j = -ry; j <= ry; j++) {
        const row = ((iy + j) & (TEX - 1)) * TEX;
        const q = ey[j + ry];
        for (let i = -rx; i <= rx; i++) acc[row + ((ix + i) & (TEX - 1))] += q * ex[i + rx];
      }
    }
  };
  // Ortalama 0,5, standart sapma 0,19 (uçlar kırpılır): bütün kanallar aynı güçte
  const put = (ch: number): void => {
    let m = 0;
    for (const v of acc) m += v;
    m /= acc.length;
    let d = 0;
    for (const v of acc) d += (v - m) ** 2;
    d = Math.sqrt(d / acc.length);
    for (let i = 0; i < acc.length; i++) data[i * 4 + ch] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + (0.19 * (acc[i] - m)) / d)));
    acc.fill(0);
  };
  add(12, 12, 1);
  add(5.5, 5.5, 0.5);
  add(2.8, 2.8, 0.25);
  put(0);
  add(4.2, 4.2, 1);
  add(2.1, 2.1, 0.6);
  put(1);
  add(1.35, 1.35, 1);
  put(2);
  add(1.5, 17, 1);
  add(0.9, 10, 0.5);
  put(3);
  const t = new THREE.DataTexture(data, TEX, TEX, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 4;
  t.colorSpace = THREE.NoColorSpace;
  t.needsUpdate = true;
  return t;
}

export const snowU = {
  /** Kar gürültüsü (snowTexture); kış haritası açılana dek boş. */
  snowTex: { value: null as THREE.DataTexture | null },
  /** 0 kapalı, 1 açık (ayar ve mevsim; winterOn). */
  snowOn: { value: 0 },
  /** Alçakta kar derinliği (0–1; örtünün ne kadar kapalı olduğu). */
  snowBase: { value: 0.8 },
  /** Haritanın ortasında derin kar çizgisi (m): üstünde derinlik dolar. */
  snowLine: { value: 600 },
  /** Çizginin geçiş genişliği (m). */
  snowBand: { value: 200 },
  /** Çizginin z boyunca değişimi (m / m): eksi, güneye (+z) doğru alçalır. */
  snowGradZ: { value: 0 },
};

/**
 * Haritaların karı. base: alçaktaki derinlik; line, north, south: derin karın başladığı yükseklik (m; orta, kuzey, güney kenarı).
 * - Anakara: ovalar karlı, seyrek ince yerlerde kuru ot görünür; kuzeyde dağlar derin.
 * - Takımadalar: deniz iklimi, biraz daha ince; kumsal karsız.
 * - Kanyonlar: ince kar, kızıl toprak arada görünür; kanyon duvarları dik olduğu için karsız kalır, platolar derin.
 */
export const SNOW_MAPS: Record<string, { base: number; line: number; north: number; south: number; band: number }> = {
  anakara: { base: 1.02, line: 560, north: 840, south: 300, band: 260 },
  takimada: { base: 0.98, line: 700, north: 760, south: 640, band: 300 },
  kanyon: { base: 0.82, line: 1070, north: 1110, south: 1030, band: 120 },
};

/** Yüklü haritanın kar değerleri (yok: Anakara). */
export const snowMap = (id: string) => SNOW_MAPS[id] ?? SNOW_MAPS.anakara;

/** Yüklü harita değişince (ya da açılınca) kar değerlerini ayarla. */
export function setSnowMap(id: string, on: boolean): void {
  const m = snowMap(id);
  snowU.snowOn.value = on ? 1 : 0;
  if (on) snowU.snowTex.value ??= snowTexture();
  snowU.snowBase.value = m.base;
  snowU.snowLine.value = m.line;
  snowU.snowBand.value = m.band;
  // Kuzey -z, güney +z: z = +MAP_HALF'te güney kenarı
  snowU.snowGradZ.value = (m.south - m.north) / (2 * MAP_HALF);
}

/** Gölgelendirici parçaları (common'dan sonra): sabitler, gürültü, derinlik, örtü ve kar rengi. */
export const SNOW_PARS = /* glsl */ `
  uniform sampler2D snowTex;
  uniform float snowOn;
  uniform float snowBase;
  uniform float snowLine;
  uniform float snowBand;
  uniform float snowGradZ;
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
  /** Kar derinliği (gürültüsüz): alçakta taban, çizginin üstünde dolar; güneye bakan (nz > 0) yüz gölgede, biraz derin. */
  float snowDepth( vec3 wp, float nz ) {
    float line = snowLine + wp.z * snowGradZ;
    return mix( snowBase, 1.25, smoothstep( line - snowBand, line + snowBand, wp.y ) ) + 0.18 * nz;
  }
  /** Kar rengi (doğrusal): t 0 çukur ve gölge (mavimsi), 1 rüzgârın parlattığı sırt; ışığı malzeme verir. */
  vec3 snowShade( float t ) {
    return mix( vec3( 0.5, 0.58, 0.72 ), vec3( 0.83, 0.85, 0.885 ), clamp( t, 0.0, 1.0 ) );
  }
  /**
   * Bitki, kaya ve sütunda kar: rgb renk, a örtü (0–1). n görünen yüzün dünya normali; lo, hi: karın tutunduğu eğim aralığı
   * (n.y; göknar dalı dik yüzde de tutar). İki gürültü (7 m ve 1,6 m), ince olanı yalnız yakında.
   */
  vec4 snowTop( vec3 wp, vec3 n, float lo, float hi ) {
    if ( n.y <= lo - 0.2 ) return vec4( 0.0 );
    vec2 lp = mod( wp.xz, 8192.0 );
    float px = snPx( wp );
    float a = mix( 0.5, snNoise( lp, 1180.0 ), 1.0 - smoothstep( 2.0, 4.5, px ) );
    float b = px < 0.8 ? mix( 0.5, snNoise( lp + 7.0, 5200.0 ), 1.0 - smoothstep( 0.4, 0.8, px ) ) : 0.5;
    float r = a * 0.6 + b * 0.4 - 0.5;
    float k = smoothstep( lo, hi, n.y + r * 0.4 ) * smoothstep( 0.2, 0.52, snowDepth( wp, n.z ) + r * 0.5 );
    return vec4( snowShade( 0.62 + r * 0.9 + 0.2 * n.y ), k );
  }
`;

/**
 * Bitki, kaya ve sütun malzemelerine kar (renk işlemlerinden sonra): yukarı bakan yüz (ekran türeviyle yüz normali; görünen
 * yüz). vCloudW (bulut gölgesinin dünya konumu) malzemede tanımlı olmalı. k: örtünün en çoğu. leaf: taç; dik yüzde de kar
 * tutar, yaz yeşili solar (yaprağını dökmüş ya da donmuş ağaç: parlak yeşil taç karın içinde yabancı duruyordu).
 */
export function snowOnTop(k: number, leaf = false): string {
  return /* glsl */ `
    if ( snowOn > 0.0 ) {
      vec3 snN = normalize( cross( dFdx( vCloudW ), dFdy( vCloudW ) ) );
      ${leaf ? `float snL = dot( diffuseColor.rgb, vec3( 0.299, 0.587, 0.114 ) );
      diffuseColor.rgb = mix( diffuseColor.rgb, snL * vec3( 1.0, 0.93, 0.8 ), 0.62 );` : ''}
      vec4 snC = snowTop( vCloudW, snN, ${leaf ? '0.05, 0.62' : '0.3, 0.74'} );
      diffuseColor.rgb = mix( diffuseColor.rgb, snC.rgb, snC.a * ${k.toFixed(2)} );
    }
  `;
}

type Shader = { uniforms: Record<string, unknown>; fragmentShader: string };

/**
 * Bitki ve kaya malzemesine kar ekle (linkCloudShadow'dan sonra çağır). Renk işlemlerinin hepsinden sonra (ışıktan önce):
 * yaprak ve taş dokusu karın üstüne binmesin.
 */
export function linkSnow(shader: Shader, k = 0.9, leaf = false): void {
  Object.assign(shader.uniforms, snowU);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', `#include <common>\n${SNOW_PARS}`)
    .replace('#include <emissivemap_fragment>', `${snowOnTop(k, leaf)}\n#include <emissivemap_fragment>`);
}
