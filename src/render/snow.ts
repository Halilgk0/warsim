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

/**
 * Kar yüzeyinin kabartması (2026-12-18; kullanıcı: "kar çok basit duruyor, açık alanlardaki kar tepeleri ve gölgeleri jpeg gibi"):
 * eskiden tümsekler renge boyanmış mavi lekelerdi, güneşle ilgisi yoktu. Bu doku yükseklik alanıdır, gölgelendirici eğimini
 * normale katar: sırtı güneş aydınlatır, arkası gökyüzünün mavisinde kalır. 256 × 256, döşenir; u (x) rüzgâr boyunca.
 * - Rüzgâra dik sırtlar (kar dalgaları): rüzgârın geldiği yüz yatık, arkası dik; üç boyda.
 * - Rüzgâr boyunca ince oluklar (sastrugi) ve yuvarlak topaklar.
 * rg eğim (0,5 düz; standart sapma ~0,17), b yükseklik (0,5 orta). Küçültülmüş düzeyler düzleşir: uzakta kıpırtı yok.
 */
function reliefTexture(): THREE.DataTexture {
  const S = 256;
  const rng = mulberry32(161803);
  const h = new Float32Array(S * S);
  const ex = new Float32Array(S);
  const ey = new Float32Array(S);
  /** lu, lv: u ve v yarıçapı (piksel); lee: rüzgâraltı yüzün oranı (1 bakışımlı); cover: alanı kaç kat örtsün; w ağırlık. */
  const blobs = (lu: number, lv: number, lee: number, cover: number, w: number): void => {
    const n = Math.round((S * S * cover) / (Math.PI * lu * lv * (1 + lee) * 0.5));
    const ru = Math.min(S / 2 - 1, Math.ceil(lu * 2.6));
    const rv = Math.min(S / 2 - 1, Math.ceil(lv * 2.6));
    for (let k = 0; k < n; k++) {
      const cu = rng() * S;
      const cv = rng() * S;
      const iu = Math.floor(cu);
      const iv = Math.floor(cv);
      const a = w * (0.45 + 1.1 * rng()) * (rng() < 0.18 ? -0.6 : 1);
      for (let i = -ru; i <= ru; i++) {
        const du = iu + i - cu;
        ex[i + ru] = Math.exp(-((du / (du > 0 ? lu * lee : lu)) ** 2));
      }
      for (let j = -rv; j <= rv; j++) ey[j + rv] = a * Math.exp(-(((iv + j - cv) / lv) ** 2));
      for (let j = -rv; j <= rv; j++) {
        const row = ((iv + j) & (S - 1)) * S;
        const q = ey[j + rv];
        for (let i = -ru; i <= ru; i++) h[row + ((iu + i) & (S - 1))] += q * ex[i + ru];
      }
    }
  };
  // Yumuşak kar dalgaları (rüzgâra dik biraz uzun, rüzgâraltı yüzü dik) ve yuvarlak topaklar. İnce uzun sastrugi denendi:
  // uzaktan fırçalanmış metal gibi çizgi çizgi görünüyordu
  blobs(9, 15, 0.5, 2.0, 1);
  blobs(4.6, 7.5, 0.5, 2.0, 0.46);
  blobs(2.3, 3.6, 0.55, 2.0, 0.2);
  blobs(6, 6, 1, 1.2, 0.34);
  blobs(1.4, 1.4, 1, 1.2, 0.06);
  const gx = new Float32Array(S * S);
  const gy = new Float32Array(S * S);
  let m = 0;
  let r = 0;
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const o = y * S + x;
      gx[o] = (h[y * S + ((x + 1) & (S - 1))] - h[y * S + ((x - 1) & (S - 1))]) * 0.5;
      gy[o] = (h[((y + 1) & (S - 1)) * S + x] - h[((y - 1) & (S - 1)) * S + x]) * 0.5;
      m += h[o];
      r += gx[o] ** 2 + gy[o] ** 2;
    }
  }
  m /= S * S;
  let d = 0;
  for (let i = 0; i < S * S; i++) d += (h[i] - m) ** 2;
  d = Math.sqrt(d / (S * S)) || 1;
  const k = 0.17 / (Math.sqrt(r / (2 * S * S)) || 1);
  const data = new Uint8Array(S * S * 4);
  const u8 = (v: number): number => Math.round(255 * Math.min(1, Math.max(0, v)));
  for (let i = 0; i < S * S; i++) {
    data[i * 4] = u8(0.5 + gx[i] * k);
    data[i * 4 + 1] = u8(0.5 + gy[i] * k);
    data[i * 4 + 2] = u8(0.5 + (0.19 * (h[i] - m)) / d);
    data[i * 4 + 3] = 255;
  }
  const t = new THREE.DataTexture(data, S, S, THREE.RGBAFormat);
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
  /** Kabartma dokusu (reliefTexture): rg eğim, b yükseklik; kış haritası açılana dek boş. */
  snowNrm: { value: null as THREE.DataTexture | null },
  /**
   * Kalite: 0 Düşük (kabartma tek ölçek), 1 Orta (iki ölçek), 2 Yüksek (üç ölçek ve pırıltı). Gölgelendiriciye tekdüze değer olarak
   * değil, derlemede sabit olarak girer (snowQDefine); bkz. snowQRev.
   */
  snowQ: { value: 1 },
  /** Yönlü ışığın geldiği yön (dünya ekseninde, birim; gündüz güneş, gece ay): pırıltı ve yumuşak gölge sınırı. */
  snowSun: { value: new THREE.Vector3(0, 1, 0) },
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

/** Grafik kalitesinden kar ayrıntısı (snowQ). */
export const SNOW_Q: Record<string, number> = { low: 0, medium: 1, high: 2, ultra: 2 };

/**
 * Kar kalitesi gölgelendiriciye derleme sabiti olarak girer (SNOW_Q; kabartma ve pırıltı kullanan zemin, yapı ve çöl malzemeleri):
 * Düşük'te pırıltı ve ince kabartma ölçekleri gölgelendiricide hiç yoktur. Tekdüze değerle dallanınca masaüstünde (ANGLE, D3D)
 * derleyici dalı düzleştiriyor, Düşük'te kapalı pırıltı yine hesaplanıyordu (yapılarda ekran kartı süresinin ~%5'i; 2026-12-18
 * ölçümü). Programın önbellek anahtarında kalite var (`groundBaked0`…); kalite değişince (qRev artar) GameRenderer sahnedeki kar
 * malzemelerini yeniden değerlendirtir (markSnowQ): o kalitenin programı önceden derlendiyse three.js onu önbellekten alır,
 * onBeforeCompile çağrılmaz (bu yüzden malzemede "derlendiği kalite" tutulmaz: önbellekten dönüşte eskir, bir sonraki değişimde
 * malzeme atlanıyordu).
 */
let qRev = 0;
/** Kar kalitesini ayarla: bundan sonra derlenen gölgelendiriciler bu kaliteyle. */
export function setSnowQ(q: number): void {
  if (snowU.snowQ.value === q) return;
  snowU.snowQ.value = q;
  qRev++;
}
/** Kar kalitesinin değişim sayacı. */
export const snowQRev = (): number => qRev;
/** Derlenen gölgelendiricinin kar kalitesi (common'dan önce, SNOW_PARS'tan önce). Malzemeyi kar malzemesi diye işaretler. */
export function snowQDefine(m: THREE.Material): string {
  m.userData.snowQ = true;
  return `#define SNOW_Q ${snowU.snowQ.value}`;
}
/**
 * Kar malzemelerinin q kalitesindeki programlarını derlemeye başla; ekrandaki malzemelere dokunulmaz, eski programlarıyla çizilirler
 * (2026-12-25: kalite oyun içinde değişince yapı gölgelendiricisi o karede derleniyor, bilgisayarda oyun ilk seferinde ~10–30 sn
 * donuyordu). Malzemenin yerine ondan türeyen bir gölge nesne derletilir: three.js onu ayrı malzeme sayar, özellikleri aynıdır.
 */
export function compileSnowQ(root: THREE.Object3D, q: number, compile: (list: THREE.Object3D) => void): void {
  const old = snowU.snowQ.value;
  const seen = new Set<string>();
  const list: THREE.Object3D[] = [];
  snowU.snowQ.value = q;
  root.traverse((o) => {
    const mesh = o as THREE.InstancedMesh;
    if (!mesh.material) return;
    for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) {
      if (!m.userData.snowQ) continue;
      const c = mesh.geometry.attributes.color as THREE.BufferAttribute | undefined;
      const key = `${m.type}|${m.customProgramCacheKey()}|${m.side}|${m.transparent}|${m.vertexColors}|${!!mesh.isInstancedMesh}|${!!mesh.instanceColor}|${c?.itemSize ?? 0}`;
      if (seen.has(key)) continue;
      seen.add(key);
      list.push(Object.create(mesh, { material: { value: Object.create(m) } }) as THREE.Object3D);
    }
  });
  if (list.length) compile({ traverse: (cb: (o: THREE.Object3D) => void) => list.forEach(cb), traverseVisible: () => undefined } as unknown as THREE.Object3D);
  snowU.snowQ.value = old;
}
/** Kalite değişince sahnedeki kar malzemelerinin programı yeni kaliteye göre yeniden seçilir. */
export function markSnowQ(root: THREE.Object3D): void {
  root.traverse((o) => {
    const mat = (o as THREE.Mesh).material;
    if (!mat) return;
    for (const m of Array.isArray(mat) ? mat : [mat]) if (m.userData.snowQ) m.needsUpdate = true;
  });
}

/** Yüklü haritanın kar değerleri (yok: Anakara). */
export const snowMap = (id: string) => SNOW_MAPS[id] ?? SNOW_MAPS.anakara;

/**
 * Yüklü harita değişince (ya da açılınca) kar değerlerini ayarla (her kare çağrılabilir). q: grafik kalitesi (0 Düşük, 1 Orta,
 * 2 Yüksek); sun: yönlü ışığın geldiği yön.
 */
export function setSnowMap(id: string, on: boolean, q = 1, sun?: THREE.Vector3): void {
  const m = snowMap(id);
  snowU.snowOn.value = on ? 1 : 0;
  setSnowQ(q);
  // Işık yönünün kendisi (atmosphere.lightDir yerinde güncellenir: gün döngüsünü kendiliğinden izler)
  if (sun) snowU.snowSun.value = sun;
  if (on) {
    snowU.snowTex.value ??= snowTexture();
    snowU.snowNrm.value ??= reliefTexture();
  }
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
  uniform sampler2D snowNrm;
  uniform vec3 snowSun;
  // Kar kalitesi (snowQDefine; tanımlamayan malzeme kabartma ve pırıltı kullanmaz)
  #ifndef SNOW_Q
  #define SNOW_Q 0
  #endif
  float snHash( vec2 c ) { return fract( sin( dot( c, vec2( 37.71, 251.17 ) ) ) * 43758.5453 ); }
  /**
   * Kenarı keskin, kenar yumuşatmalı eşik: x'in t'yi aştığı yer (0–1). Genişlik pikselin izine göre (uzakta kendiliğinden
   * yumuşar, kıpırtı olmaz), en az soft. Karın yamaları bulanık leke değil, belirgin kenarlı.
   */
  float snCut( float x, float t, float soft ) {
    float w = max( fwidth( x ) * 0.85, soft );
    return smoothstep( t - w, t + w, x );
  }
  /**
   * Kar yüzeyinin kabartması (reliefTexture): dünya ekseninde yükseklik eğimi (x: dh/dx, y: dh/dz) ve sırt payı (z, −0,5..0,5;
   * sırt açık, çukur koyu). foot: pikselin yerdeki boyu (m). Ölçekler: 150 m'lik karoda kar tepeleri (her kalitede), 36 m'de
   * dalgalar (Orta ve Yüksek), 6 m'de dalgacıklar (Yüksek, yakında). Desen rüzgâr yönüne döner (snowPile.ts WIND).
   */
  vec3 snowRelief( vec2 wp, float foot ) {
    vec2 lp = mod( wp, 8192.0 );
    vec2 q = vec2( dot( lp, vec2( 0.949, 0.316 ) ), dot( lp, vec2( -0.316, 0.949 ) ) );
    vec3 a = texture2D( snowNrm, q / 150.0 ).rgb - 0.5;
    vec3 r = vec3( a.rg * 0.42, a.b );
    #if SNOW_Q >= 1
    if ( foot < 1.1 ) {
      vec3 b = texture2D( snowNrm, q / 36.0 + 0.37 ).rgb - 0.5;
      r += vec3( b.rg * 0.5, b.b * 0.5 ) * ( 1.0 - smoothstep( 0.55, 1.1, foot ) );
    }
    #endif
    #if SNOW_Q >= 2
    if ( foot < 0.16 ) {
      vec3 c = texture2D( snowNrm, q / 6.0 + 0.71 ).rgb - 0.5;
      r += vec3( c.rg * 0.5, c.b * 0.3 ) * ( 1.0 - smoothstep( 0.08, 0.16, foot ) );
    }
    #endif
    return vec3( r.x * 0.949 - r.y * 0.316, r.x * 0.316 + r.y * 0.949, r.z );
  }
  /**
   * Kar pırıltısı (Yüksek kalite): her hücrede bir buz kristali; rastgele yönlü yüzü güneşi göze yansıtırsa parlar. Hücre pikselin
   * 1,6 katı (en az 3 cm), ikinin katlarıyla büyür (kristal ekranda hep ~bir piksel); 1,3 m'yi aşınca pırıltı yok. n yüzün dünya
   * normali. Sonuç ışığa (güneşin vurduğu yer, gölge dahil) çarpılır.
   */
  float snowGlint( vec3 wp, vec3 n, float foot ) {
    #if SNOW_Q < 2
    return 0.0;
    #else
    // Yalnız yakında (hücre ≤ 12 cm): uzakta pırıltı noktaları toz ya da yağan kar gibi duruyordu
    float cs = 0.03 * exp2( max( 0.0, ceil( log2( foot * 1.6 / 0.03 ) ) ) );
    if ( cs > 0.13 ) return 0.0;
    vec3 V = normalize( cameraPosition - wp );
    vec3 H = normalize( snowSun + V );
    vec2 q = mod( wp.xz, 64.0 ) / cs;
    vec2 ci = floor( q );
    float h1 = fract( sin( dot( ci, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
    // Kristal hücrelerin üçte birinde (hepsinde olunca yakın kar kumlu, gürültülü duruyordu)
    if ( h1 > 0.34 ) return 0.0;
    vec3 hr = fract( h1 * vec3( 113.71, 271.37, 57.13 ) );
    float dd = length( fract( q ) - ( hr.xy * 0.7 + 0.15 ) );
    vec3 fn = normalize( n + ( hr - 0.5 ) * 1.7 );
    return smoothstep( 0.9935, 0.999, dot( fn, H ) ) * ( 1.0 - smoothstep( 0.1, 0.26, dd ) ) * smoothstep( 0.02, 0.12, snowSun.y )
      * ( 1.0 - smoothstep( 0.065, 0.13, cs ) );
    #endif
  }
  /**
   * Karın ışığı (ışık hesabından sonra; k kar payı): gölgedeki kar gökyüzünün mavisini alır ve içinde saçılan ışıkla biraz açık
   * kalır (eskiden gölgedeki küreme seti ve kar yığını kurşuni griydi); güneşteki kar hafif sıcak. g: pırıltı.
   */
  void snowLight( inout ReflectedLight rl, float k, float g ) {
    rl.indirectDiffuse *= mix( vec3( 1.0 ), vec3( 0.86, 1.0, 1.3 ), k );
    rl.directDiffuse *= mix( vec3( 1.0 ), vec3( 1.03, 1.0, 0.96 ), k ) * ( 1.0 + g * 12.0 * k );
  }
  /** Gölge sınırının yumuşaması (kar ışığı içinde saçar): görünen normal ışığa doğru eğilir. nv görüş ekseninde normal. */
  vec3 snowWrap( vec3 nv, float k ) {
    return normalize( nv + ( viewMatrix * vec4( snowSun, 0.0 ) ).xyz * k );
  }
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
  /**
   * Kar rengi (doğrusal): t 0 çukur ve gölge (mavimsi), 1 rüzgârın parlattığı sırt; ışığı malzeme verir. Düz karın (t ~0,75) güneşteki
   * hâli beyazın altında kalır (2026-12-27; eskiden 0,8: öğlen bütün ova tek düze beyaza yanıyor, tepe ve dalga seçilmiyordu):
   * güneşe bakan yamaç parlar, düzlük ve sırt altı ayrılır.
   */
  vec3 snowShade( float t ) {
    return mix( vec3( 0.36, 0.44, 0.59 ), vec3( 0.78, 0.79, 0.81 ), clamp( t, 0.0, 1.0 ) );
  }
  /**
   * Rüzgârın süpürdüğü, karın ince kaldığı açık yerler. w: ~960 × 320 m'lik karo (rüzgâr boyunca uzar), big: haritanın büyük
   * dalgası (−0,5..0,5). Yalnız büyük dalganın karı incelttiği bölgelerde (2026-12-27; eskiden her karoda aynı yerde: strateji
   * yüksekliğinden duvar kâğıdı gibi ızgara okunuyordu).
   */
  float snowBare( vec2 w, float big ) {
    return ( w.x * 0.75 + w.y * 0.35 ) * mix( 1.5, 0.3, smoothstep( - 0.2, 0.06, big ) );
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
 * tutar, yaz yeşili solar (yaprağını dökmüş ya da donmuş ağaç: parlak yeşil taç karın içinde yabancı duruyordu; fade, rengi
 * zaten kış rengi olan ağaçlarda az).
 * geo: yüz normali yerine modelin kendi köşe normali (ışıklı malzemede nonPerturbedNormal). Dünya konumu float'ta üssün
 * uzaklığında ~4 mm adımlı: yakından bakınca ekran türeviyle bulunan normal pürüzlenir, dik yüzde beyaz benek deseni çıkıyordu
 * (araç ve top, 2026-12-18). Keskin kenarı ayrık, eğrisi yumuşak modellerde (Blender dokulu) doğru yüzü verir. Boyalı sacda
 * kar yalnız yataya yakın yüzde tutar (n.y 0,62–0,9; kayanınki 0,3–0,74: çamurluğun yuvarlak önü bütünüyle beyazdı).
 */
export function snowOnTop(k: number, leaf = false, lit = false, geo = false, fade = 0.62): string {
  return /* glsl */ `
    float snAmt = 0.0;
    if ( snowOn > 0.0 ) {
      vec3 snN = ${geo ? 'normalize( ( vec4( nonPerturbedNormal, 0.0 ) * viewMatrix ).xyz )' : leaf && lit ? 'normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz )' : 'normalize( cross( dFdx( vCloudW ), dFdy( vCloudW ) ) )'};
      ${leaf ? `float snL = dot( diffuseColor.rgb, vec3( 0.299, 0.587, 0.114 ) );
      diffuseColor.rgb = mix( diffuseColor.rgb, snL * vec3( 1.0, 0.93, 0.8 ), ${fade.toFixed(2)} );` : ''}
      vec4 snC = snowTop( vCloudW, snN, ${leaf ? (lit ? '0.22, 0.8' : '0.05, 0.62') : geo ? '0.62, 0.9' : '0.3, 0.74'} );
      snAmt = snC.a * ${k.toFixed(2)};
      diffuseColor.rgb = mix( diffuseColor.rgb, snC.rgb, snAmt );
      ${lit && !leaf ? `// Karla örtülen kayanın köşeleri yumuşar (kar köşeli taşı yuvarlar; eskiden karlı kaya beyaz kristal gibi duruyordu)
      normal = normalize( mix( normal, ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz, snAmt * 0.45 ) );` : ''}
    }
  `;
}

/**
 * Boyalı zeminin 3B ağaçlarında kar (groundTrees.ts; renkleri kışın dal ve çam rengi). Kar yapıştırma örtü değil: tacın göğe
 * bakan tepesine ve yaprak öbeklerinin sırtına konar, öbek araları ve yanlar dal rengi kalır (2026-12-27; eskiden kubbenin hepsi
 * beyazdı, orman pamuk yığını gibi duruyordu). normal: öbeklerle bükülmüş görünür normal (ringShader); clump: öbek dokusu.
 */
const RING_SNOW = /* glsl */ `
    float snAmt = 0.0;
    if ( snowOn > 0.0 ) {
      float snUp = ( vec4( normal, 0.0 ) * viewMatrix ).y;
      float snR = clump.b - 0.5;
      snAmt = smoothstep( 0.4, 0.86, snUp + snR * 1.3 ) * smoothstep( 0.2, 0.52, snowDepth( vCloudW, 0.0 ) ) * ( 0.86 - 0.3 * vBare );
      diffuseColor.rgb = mix( diffuseColor.rgb, snowShade( 0.62 + snR * 0.8 ), snAmt );
    }
`;

type Shader = { uniforms: Record<string, unknown>; fragmentShader: string };

/** Halka ağaçlarına kar (linkCloudShadow ve ringShader'dan sonra). */
export function linkRingSnow(shader: Shader): void {
  Object.assign(shader.uniforms, snowU);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', `#include <common>\n${SNOW_PARS}`)
    .replace('#include <emissivemap_fragment>', `${RING_SNOW}\n#include <emissivemap_fragment>`)
    .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nsnowLight( reflectedLight, snAmt, 0.0 );');
}

/**
 * Bitki ve kaya malzemesine kar ekle (linkCloudShadow'dan sonra çağır). Renk işlemlerinin hepsinden sonra (ışıktan önce):
 * yaprak ve taş dokusu karın üstüne binmesin. Işıklı malzemede gölgedeki kar mavimsi (snowLight). geo: snowOnTop (yalnız ışıklı
 * malzemede geçerli).
 */
export function linkSnow(shader: Shader, k = 0.9, leaf = false, geo = false, fade?: number): void {
  Object.assign(shader.uniforms, snowU);
  const lit = shader.fragmentShader.includes('#include <normal_fragment_begin>') && shader.fragmentShader.includes('#include <lights_fragment_end>');
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', `#include <common>\n${SNOW_PARS}`)
    .replace('#include <emissivemap_fragment>', `${snowOnTop(k, leaf, lit, geo && lit, fade)}\n#include <emissivemap_fragment>`);
  if (lit) shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nsnowLight( reflectedLight, snAmt, 0.0 );');
}
