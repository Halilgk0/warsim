// Bulutlar: dört tür, gerçek gökteki gibi karışık.
//   - kümülüs: taban 1,5–2,3 km (dağda tepenin en az 500 m üstünde), kubbeli, tabanı düz ve koyu;
//   - stratokümülüs: geniş, alçak ve ince tabaka parçaları, yer yer içi görünür;
//   - sirrüs: 8–9,5 km'de tül gibi uzun çizgiler (gün batımında en son onlar kızarır);
//   - yağmur bulutu (2026-12-31): tabanı 1–1,4 km, geniş, kalın ve koyu; yan yana gelince göğü kapatır.
// Hangi bulutun nerede görüneceğini, ne kadar büyüdüğünü ve koyulaştığını hava alanı söyler (weather.ts): güneşli yerde birkaç küçük
// parlak küme, havanın kapandığı yerde iri ve gri kümülüs, sağanakta koyu örtü. Hava kapalıysa (ayar "Yok") eski sabit gök.
// Bulut, yüzlerce yumuşak parçacıktan oluşur; kenarları dünya ekseninde sabit 3B gürültüyle aşınır: üst üste binen
// parçacıklar aynı deseni paylaştığı için tek bir hacim gibi görünür, kenarlarda tüy tüy uzantılar ve içinde boşluklar
// kalır (yuvarlak, içi dolu toplar değil). Gürültü zamanla çok yavaş akar (bulut biçim değiştirir). Rüzgârla
// sürüklenir (WIND), araziye ve ağaçlara gölge düşürür (gölge haritası, güneş yönünde kaydırılmış). Gün batımında
// alt yüzleri güneşin son ışığıyla turuncu-pembe ışır.
//
// Parçacıkların kameraya dönmesi gölgelendiricide: kare başına işlemci işi yok. Kamera ~1 km kayınca yakındaki
// bulutlar seçilir ve parçacıklar uzaktan yakına sıralanır (saydamlar doğru sırayla karışsın).
// Oynanış: strateji uzaklığında bulut ve gölgesi söner (harita okunur kalsın); oyuncu kamerasında baktığı hedefle
// arasındaki bulut açılır; kamera bulutun içine girince yakın parçacıklar söner.
// Simülasyon bulutu bilmez (yalnız görsel); dağılım haritaya göre sabit (tohumlu), her açılışta aynı.

import * as THREE from 'three';
import { MAP_SIZE } from '../sim/mapData';
import { groundLevel, terrainMap } from '../sim/terrain';
import { smoothstep } from '../core/math';
import { CLOUD_SHADE_H, FOG_FN, GRADE_FN, WIND, atmoU, linkAtmosphere } from './atmosphere';
import { puffQuad, puffTexture } from './effects';
import { CLOUD_STATE, WX_PARS, cloudState, stormOf, wxU, type Weather } from './weather';
import { CloudShade, deckAt } from './cloudShade';

/** Bulut alanının kenarı (m): harita ve çevresi; bulutlar bu karede sarar (rüzgârla çıkan öbür yandan girer). Harita büyüklüğüyle değişir (build). */
let SPAN = MAP_SIZE * 1.3;
/** Kameradan bu uzaklığa kadar bulutlar çizilir (m; ötesi sisin içinde). */
const VIEW = 55000;
/** Aday ızgarası (m). */
const CELL = 3000;
/** Parçacığın çizilen yarıçapı (boyunun katı; effects.ts puffQuad). */
const PUFF_R = 1.3;
/** Kamera bu kadar kayınca seçim ve sıralama yenilenir (m). */
const RESELECT = 900;
/** Yağmur pusunda bu kalınlığın (optik) ötesindeki bulut seçilmez: ufkun renginden ayırt edilemiyor, işin üçte biriydi. */
const HAZE_MAX = 3.4;
/** Bulut gölgesi haritasının çözünürlüğü (Yüksek; Orta'da 1536): gölge parçacıklardan çizilir, bulutun biçimini alır. */
const SHADOW_RES = 2048;
/** Hava açıkken gölge haritası en çok bu aralıkla yenilenir (dünya sn; ve gerçek sn). */
const SHADE_EVERY = 2.5;
const SHADE_REAL = 0.6;
/** Yağmur bulutlarının aday ızgarası (m) ve kalıpları (her biri STORM_N parçacık; Orta'da ilk STORM_MED'i, irileştirilmiş). */
const STORM_CELL = 3200;
const STORM_SHAPES = 10;
const STORM_N = 30;
const STORM_MED = 17;
/** Kalıp kaydı: x, y, z (birim), boy, dönüş, ton, doku hücresi, opaklık. */
const STORM_STRIDE = 8;
/**
 * Parçacık kaydı: dx, y, dz, boy, dönüş, ton, doku hücresi, taban, en-boy oranı, opaklık, bulutun yatay ve dikey yarıçapı
 * (öz gölge için; 0 gölgesiz). dx, dz bulutun merkezine göre.
 */
const STRIDE = 12;

/** Tohumlu sayı üreteci. */
function prng(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hashStr(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
}

/** Kafes gürültüsü (0..1), ölçek m. */
function lattice(seed: number, scale: number): (x: number, z: number) => number {
  const at = (i: number, j: number) => {
    let h = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ seed;
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  };
  return (x, z) => {
    const u = x / scale;
    const v = z / scale;
    const i = Math.floor(u);
    const j = Math.floor(v);
    const fx = u - i;
    const fy = v - j;
    const sx = fx * fx * (3 - 2 * fx);
    const sy = fy * fy * (3 - 2 * fy);
    const a = at(i, j) + (at(i + 1, j) - at(i, j)) * sx;
    const b = at(i, j + 1) + (at(i + 1, j + 1) - at(i, j + 1)) * sx;
    return a + (b - a) * sy;
  };
}

const wrap = (v: number) => v - SPAN * Math.floor(v / SPAN + 0.5);

/** Bulut türü: 0 kümülüs, 1 stratokümülüs, 2 sirrüs, 3 yağmur bulutu. */
interface Cloud {
  x: number;
  z: number;
  r: number;
  kind: number;
  /** Parçacık dizisindeki ilk parçacık ve sayısı (yağmur bulutunda kalıbın yeri). */
  first: number;
  n: number;
  /** Belirme sırası 0..1 (weather.ts CLOUD_STATE). */
  rank: number;
  /** Yalnız yağmur bulutunda: taban (m), yükseklik (m), dönüş (cos, sin). */
  base: number;
  h: number;
  c: number;
  s: number;
}

/** Yağmur bulutunun birim kalıpları: koyu düz taban, dolgun gövde, birkaç aydınlık kule. */
function stormShapes(): Float32Array {
  const rnd = prng(0x57012);
  const out = new Float32Array(STORM_SHAPES * STORM_N * STORM_STRIDE);
  let o = 0;
  for (let s = 0; s < STORM_SHAPES; s++) {
    for (let k = 0; k < STORM_N; k++) {
      // Sıra karışık: Orta kalite yalnız ilk parçaları çizer, taban, gövde ve kule her dilimde olsun
      const part = k === 0 ? 0 : k % 4 === 3 ? 2 : k % 4 === 2 ? 1 : 0;
      const a = rnd() * Math.PI * 2;
      const q = k === 0 ? 0 : Math.sqrt(rnd()) * [0.86, 0.62, 0.55][part];
      const y = part === 0 ? 0.02 + rnd() * 0.14 : part === 1 ? 0.25 + rnd() * 0.35 : (0.55 + rnd() * 0.45) * (1 - 0.6 * q * q);
      const size = part === 0 ? 0.32 + rnd() * 0.12 : part === 1 ? 0.3 + rnd() * 0.12 : 0.2 + rnd() * 0.12;
      out[o++] = Math.cos(a) * q;
      out[o++] = y;
      out[o++] = Math.sin(a) * q;
      out[o++] = k === 0 ? 0.5 : size;
      out[o++] = rnd() * Math.PI * 2;
      out[o++] = [0.8, 0.88, 0.97][part] + (rnd() - 0.5) * 0.05;
      out[o++] = Math.floor(rnd() * 3);
      out[o++] = part === 0 ? 0.85 + rnd() * 0.15 : 0.7 + rnd() * 0.25;
    }
  }
  return out;
}

/**
 * Döşenebilir 3B değer gürültüsü (32³, iki oktav): bulut kenarlarını aşındırır. Dönemli kafes: doku tekrar ederken
 * dikiş vermez.
 */
function noiseVolume(): THREE.Data3DTexture {
  const N = 32;
  const data = new Uint8Array(N * N * N);
  const rnd = prng(977);
  const octave = (period: number) => {
    const g = new Float32Array(period * period * period).map(() => rnd());
    const at = (i: number, j: number, k: number) => g[((k % period) * period + (j % period)) * period + (i % period)];
    const cell = N / period;
    return (x: number, y: number, z: number) => {
      const u = x / cell;
      const v = y / cell;
      const w = z / cell;
      const i = Math.floor(u);
      const j = Math.floor(v);
      const k = Math.floor(w);
      const s = (t: number) => t * t * (3 - 2 * t);
      const fx = s(u - i);
      const fy = s(v - j);
      const fz = s(w - k);
      const l = (a: number, b: number, t: number) => a + (b - a) * t;
      return l(
        l(l(at(i, j, k), at(i + 1, j, k), fx), l(at(i, j + 1, k), at(i + 1, j + 1, k), fx), fy),
        l(l(at(i, j, k + 1), at(i + 1, j, k + 1), fx), l(at(i, j + 1, k + 1), at(i + 1, j + 1, k + 1), fx), fy),
        fz,
      );
    };
  };
  const o1 = octave(8);
  const o2 = octave(16);
  for (let z = 0; z < N; z++) {
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) data[(z * N + y) * N + x] = Math.round(255 * (0.65 * o1(x, y, z) + 0.35 * o2(x, y, z)));
    }
  }
  const t = new THREE.Data3DTexture(data, N, N, N);
  t.format = THREE.RedFormat;
  t.type = THREE.UnsignedByteType;
  t.minFilter = THREE.LinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}

/** Bulut gölgesi değerleri (atmosphere.ts): bütün ışıklı malzemeler, linkCloudShadow ve ışık huzmeleri (shafts.ts cloudU) paylaşır. */
const shadowU = { cloudMap: atmoU.cloudMap, cloudShadow: atmoU.cloudShadow, cloudSun: atmoU.cloudSun, cloudFill: atmoU.cloudFill };
/** Aynı değerler ve bulut katının yüksekliği (shafts.ts CloudU). */
export const cloudU = { ...shadowU, cloudH: { value: CLOUD_SHADE_H } };

/**
 * Bulut gölgesini bir Lambert gölgelendiricisine ekle: yalnız doğrudan güneş ışığı azalır (gökten gelen ışık kalır).
 * Örnekli ve örneksiz ağlarda çalışır. Kendi onBeforeCompile'ı içinde, linkAtmosphere ile birlikte çağrılır. Dünya konumunu
 * (vCloudW) kullanan malzemeler içindir; öbür ışıklı malzemeler gölgeyi kendiliğinden alır (atmosphere.ts lights_fragment_end).
 */
export function linkCloudShadow(shader: { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string }): void {
  Object.assign(shader.uniforms, shadowU);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vCloudW;')
    .replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
        vCloudW = ( modelMatrix * instanceMatrix * vec4( transformed, 1.0 ) ).xyz;
      #else
        vCloudW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;
      #endif`);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\n#define CLOUD_SHADE_OWN\nvarying vec3 vCloudW;\nuniform sampler2D cloudMap;\nuniform vec4 cloudShadow;\nuniform vec3 cloudSun;\nuniform float cloudFill;')
    .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      if ( cloudShadow.w > 0.0 ) {
        // Güneşe doğru bulut yüksekliğine çıkılan noktanın bulut örtüsü
        vec2 cp = vCloudW.xz + cloudSun.xz * ( ( ${CLOUD_SHADE_H.toFixed(1)} - vCloudW.y ) / max( cloudSun.y, 0.12 ) ) - cloudShadow.xy;
        float cs = texture2D( cloudMap, cp * cloudShadow.z + 0.5 ).r;
        reflectedLight.directDiffuse *= 1.0 - cs * cloudShadow.w;
        // Bulut güneşi keserken kendisi dağınık ışık verir (Atmosphere.shadeFill)
        reflectedLight.indirectDiffuse *= 1.0 + cloudFill * cs * cs;
      }`);
}

const VS_PARS = /* glsl */ `
  attribute vec4 cCenter;
  attribute vec4 cData;
  attribute vec4 cExt;
  attribute vec4 cShape;
  uniform vec2 cloudDrift;
  uniform float cloudFade;
  uniform vec3 cloudFocus;
  uniform float cloudClear;
  uniform vec3 cloudSunDir;
  uniform float cloudTop;
  uniform vec3 cloudSunCol;
  uniform vec3 cloudGlow;
  uniform float cloudAmb;
  uniform float toneMappingExposure;
  uniform vec3 fogColor;
  varying vec4 vCloudCol;
  varying float vCloudDk;
  varying float vCloudA;
  varying float vCloudShade;
  varying float vCloudBase;
  varying vec3 vCloudE;
  varying vec3 vCloudSun;
  varying vec3 vCW;
  ${WX_PARS}
  ${CLOUD_STATE}
  ${FOG_FN}
  ${GRADE_FN}
`;

const FS_PARS = /* glsl */ `
  varying float vCloudDk;
  varying float vCloudA;
  varying float vCloudShade;
  varying float vCloudBase;
  varying vec3 vCloudE;
  varying vec3 vCloudSun;
  varying vec3 vCW;
  varying vec4 vCloudCol;
  uniform float cloudAmb;
  uniform float cloudTime;
  uniform vec2 cloudDrift;
  uniform vec3 cloudGlow;
  uniform highp sampler3D cloudNoise;
  uniform vec3 cloudSunDir;
`;

const _st = { p: 1, g: 1 };

export class Clouds {
  readonly mesh: THREE.Mesh;
  private readonly geo: THREE.InstancedBufferGeometry;
  private readonly center: THREE.InstancedBufferAttribute;
  private readonly data: THREE.InstancedBufferAttribute;
  private readonly ext: THREE.InstancedBufferAttribute;
  private readonly shape: THREE.InstancedBufferAttribute;
  private readonly u = {
    cloudDrift: { value: new THREE.Vector2() },
    cloudFade: { value: 1 },
    cloudFocus: { value: new THREE.Vector3() },
    cloudClear: { value: 0 },
    cloudAmb: { value: 4 },
    cloudTime: { value: 0 },
    cloudGlow: { value: new THREE.Color(0, 0, 0) },
    cloudNoise: { value: noiseVolume() },
    cloudSunDir: { value: new THREE.Vector3(0, 1, 0) },
    cloudSunCol: { value: new THREE.Color(0, 0, 0) },
    /** Yağmur bulutlarının görünen payı: kamera bulutların üstündeyken seyrelir. */
    cloudTop: { value: 1 },
    ...wxU,
  };
  private readonly shade = new CloudShade();
  private readonly storms = stormShapes();
  private stormN = STORM_N;
  private stormBig = 1;
  /** Gölge haritasının son çizimi: dünya zamanı, gerçek zaman (ms), hava açık mıydı. */
  private shadeAt = -1e9;
  private shadeReal = -1e9;
  private shadeOn = false;
  /** Seçilen parçacıkların seçimdeki doluluğu (veil). */
  private readonly pres: Float32Array;
  private clouds: Cloud[] = [];
  /** Bütün parçacıklar (bulut merkezine göre), STRIDE sayı. */
  private puffs = new Float32Array(0);
  private density = -1;
  private mapId = '';
  private readonly selCam = new THREE.Vector3(0, -1e9, 0);
  private selTime = -1e9;
  private readonly capacity = 24000;
  private camera: THREE.Camera | null = null;
  /** Bulutların bu karedeki görünürlüğü 0..1 (kapalıysa ya da uzaktan sönmüşse 0; ışık huzmeleri buna uyar). */
  shown = 0;

  constructor(scene: THREE.Scene, private readonly renderer: THREE.WebGLRenderer) {
    this.pres = new Float32Array(this.capacity);
    // Sekizgenin ortasına bir köşe: köşede hesaplanan renk (yağmur bulutunun altı) ortada da doğru olsun
    const quad = puffQuad();
    this.geo = new THREE.InstancedBufferGeometry();
    const mid = { position: [0, 0, 0], normal: [0, 0, quad.getAttribute('normal').getZ(0)], uv: [0.5, 0.5] };
    for (const k of ['position', 'normal', 'uv'] as const) {
      const a = quad.getAttribute(k);
      this.geo.setAttribute(k, new THREE.Float32BufferAttribute([...a.array, ...mid[k]], a.itemSize));
    }
    this.geo.setIndex(Array.from({ length: 8 }, (_, i) => [8, i, (i + 1) % 8]).flat());
    this.center = new THREE.InstancedBufferAttribute(new Float32Array(this.capacity * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.data = new THREE.InstancedBufferAttribute(new Float32Array(this.capacity * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.ext = new THREE.InstancedBufferAttribute(new Float32Array(this.capacity * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.shape = new THREE.InstancedBufferAttribute(new Float32Array(this.capacity * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.geo.setAttribute('cCenter', this.center);
    this.geo.setAttribute('cData', this.data);
    this.geo.setAttribute('cExt', this.ext);
    this.geo.setAttribute('cShape', this.shape);
    this.geo.instanceCount = 0;
    const mat = new THREE.MeshLambertMaterial({ map: puffTexture(), transparent: true, depthWrite: false });
    // Bulut kendi gölgesini almaz
    mat.defines = { CLOUD_SHADE_OWN: '' };
    mat.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      Object.assign(shader.uniforms, this.u);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\n${VS_PARS}`)
        .replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = vMapUv * 0.5 + vec2( mod( cData.w, 2.0 ), floor( cData.w * 0.5 ) ) * 0.5;')
        .replace('#include <defaultnormal_vertex>', /* glsl */ `
          // Dönüş: yuvarlak kümülüs parçası rastgele; yassı stratokümülüs ekranda yatay; sirrüs çizgileri yüksek irtifa
          // rüzgârı yönünde (ekrana izdüşümü), rüzgâr boyunca bakınca kısalır. Rastgele açılı uzun kareler birbirini
          // kesip yıldız/çarpı biçimi veriyordu.
          float cAng = cData.y;
          float cAsp = cExt.x;
          if ( cExt.x > 2.5 ) {
            vec2 cd = ( mat3( viewMatrix ) * vec3( 0.95, 0.0, -0.32 ) ).xy;
            float cl = length( cd );
            cAng = atan( cd.y, cd.x ) + 0.12 * sin( cData.y * 7.0 );
            cAsp = mix( 1.3, cExt.x, smoothstep( 0.15, 0.8, cl ) );
          } else if ( cExt.x > 1.05 ) {
            cAng = 0.1 * sin( cData.y * 5.0 );
          }
          float cS = sin( cAng );
          float cC = cos( cAng );
          mat2 cR = mat2( cC, cS, -cS, cC );
          vec3 transformedNormal = vec3( cR * objectNormal.xy, objectNormal.z );`)
        // Köşe normallerinin boyu eşit (0,8055): ortadaki köşeyle birlikte doğrusal kalsın diye birim yapılmaz
        .replace('#include <normal_vertex>', 'vNormal = transformedNormal * 1.24146;')
        .replace('#include <project_vertex>', /* glsl */ `
          // Bulutun o andaki hâli havadan: doldukça büyür, seyrelince küçülüp dağılır; kapalı havada koyulaşır
          vec2 cMid = cCenter.xz - cShape.xy;
          vec3 cSt = wxCloud( wxAt( cMid + cloudDrift ), cExt.z, cExt.w, cloudTop );
          float cGrow = cSt.y * mix( 0.6, 1.0, cSt.x );
          float cSize = cData.x * cGrow;
          vec3 cAt = vec3( cMid.x + cShape.x * cGrow, cCenter.w + ( cCenter.y - cCenter.w ) * cGrow, cMid.y + cShape.y * cGrow );
          vec3 cW = cAt + vec3( cloudDrift.x, 0.0, cloudDrift.y );
          vCloudDk = cSt.z;
          vec4 mvPosition = viewMatrix * vec4( cW, 1.0 );
          // Sirrüs çizgileri yatayda uzun (en-boy oranı)
          vec2 cOff = cR * ( position.xy * vec2( cAsp, 1.0 ) ) * cSize;
          // Düz tabanın altı görünmez: kare taban çizgisinden kırpılır, boşuna boyanmaz (bulut yükünün dörtte biriydi; kamera yana yatık
          // değilken). Doku ve normal, kırpılan köşenin yeni yerine göre (puffQuad'daki doğrusal kural)
          float cUp = viewMatrix[ 1 ][ 1 ];
          if ( cAsp < 1.01 && cUp > 0.15 && abs( viewMatrix[ 1 ][ 0 ] ) < 0.02 ) {
            float cRr = ${PUFF_R.toFixed(2)} * cSize;
            float cY = min( ( cCenter.w - cAt.y ) / cUp, cRr );
            if ( cY > cOff.y ) {
              float cX = sqrt( max( cRr * cRr - cY * cY, 0.0 ) );
              cOff = vec2( clamp( cOff.x, - cX, cX ), cY );
              vec2 cP = ( cOff * cR ) / cSize;
              vMapUv = cP * ${(0.25 / PUFF_R).toFixed(6)} + 0.25 + vec2( mod( cData.w, 2.0 ), floor( cData.w * 0.5 ) ) * 0.5;
              vNormal = vec3( cR * ( cP * 0.62163 ), 0.48488 );
            }
          }
          mvPosition.xy += cOff;
          gl_Position = projectionMatrix * mvPosition;
          // İçinden geçerken yakın parçacık söner; kamera ile hedef arasındaki bulut açılır
          float cDist = distance( cW, cameraPosition );
          float cA = cloudFade * cExt.y * cSt.x * smoothstep( cSize * 0.5, cSize * 1.8, cDist );
          vec3 seg = cloudFocus - cameraPosition;
          float st = clamp( dot( cW - cameraPosition, seg ) / max( dot( seg, seg ), 1.0 ), 0.0, 1.0 );
          float sd = distance( cW, cameraPosition + seg * st );
          if ( cloudClear > 0.0 ) cA *= smoothstep( cloudClear * 0.6, cloudClear + cSize, sd );
          vCloudA = cA;
          // Sönmüş parçacık (kamera ile hedef arasında açılan, içinden geçilen) hiç boyanmaz
          if ( cA < 0.004 ) gl_Position = vec4( 0.0, 0.0, 2.0, 1.0 );
          vCloudShade = cData.z;
          // Köşenin dünya konumu: taban düz ve yumuşak kesilir; aşındırma gürültüsü dünya ekseninde
          vec3 wOff = ( vec4( cOff, 0.0, 0.0 ) * viewMatrix ).xyz;
          vCW = cW + wOff;
          vCloudBase = ( vCW.y - cCenter.w ) / ( 0.3 * cSize );
          // Öz gölge ve çekirdek: köşenin bulut elipsoidindeki yeri (tabanda oturan yarım elipsoit, yarıçaplara bölünmüş).
          // Kare düz olduğu için doğrusal: piksel başına tam değer. vCloudSun: güneş yönüyle iç çarpım (doğrusal), güneş
          // yönünün boyu, kümülüs mü (stratokümülüste yarıçap eksi). Gölgesiz (sirrüs) parça tepede ve dışarıda sayılır.
          vCloudE = vec3( 0.0, 9.0, 0.0 );
          vCloudSun = vec3( 0.0, 1.0, 0.0 );
          if ( cShape.z != 0.0 ) {
            vec3 cRad = vec3( abs( cShape.z ), cShape.w, abs( cShape.z ) ) * cGrow;
            vCloudE = ( vec3( cShape.x, cCenter.y - cCenter.w, cShape.y ) * cGrow + wOff ) / cRad;
            vec3 cd = cloudSunDir / cRad;
            vCloudSun = vec3( dot( vCloudE, cd ), dot( cd, cd ), step( 0.0, cShape.z ) );
          }
          // Yağmur bulutunun altından bakış: renk (ışık, ton eşlemesi, pus) köşede; piksele doku ve gürültü kalır. Hesap parça
          // gölgelendiricisindekiyle aynı (aomap_fragment); üst üste onlarca parçacıkta yükün yarısı buydu. w: 1 + pus payı
          vCloudCol = vec4( 0.0 );
          if ( cExt.w > 2.5 && cameraPosition.y < cCenter.w - 40.0 ) {
            float cc = dot( vCloudE, vCloudE ) - 1.0;
            float cq = vCloudSun.x * vCloudSun.x - vCloudSun.y * cc;
            float cIn = cq > 0.0 ? max( ( sqrt( cq ) - vCloudSun.x ) / vCloudSun.y, 0.0 ) : 0.0;
            float cLit = exp( - cIn / mix( 900.0, 380.0, smoothstep( 0.0, 0.35, abs( cloudSunDir.y ) ) ) );
            float cNl = max( dot( vNormal, ( viewMatrix * vec4( cloudSunDir, 0.0 ) ).xyz ), 0.0 );
            vec3 cSky = mix( atmoHorizon, atmoZenith, 0.55 );
            cSky = mix( cSky, vec3( dot( cSky, vec3( 0.3, 0.59, 0.11 ) ) ), 0.4 );
            float cDk = vCloudDk * ( 1.0 - 0.8 * smoothstep( 0.05, 0.75, vCloudE.y ) );
            vec3 cRel = vCW - cameraPosition;
            float cLen = length( cRel );
            vec3 cDir = cRel / max( cLen, 1.0 );
            float cFwd = pow( max( dot( cDir, cloudSunDir ), 0.0 ), 14.0 );
            vec3 cCol = cloudSunCol * ( RECIPROCAL_PI * ( 0.35 + 0.5 * cNl ) * mix( 0.2, 1.25, cLit ) + cFwd * 0.1 * mix( 0.3, 1.0, cLit ) )
              + cloudGlow * ( 0.55 + 0.9 * smoothstep( 1500.0, 9000.0, vCW.y ) ) * mix( 0.6, 1.0, cLit );
            cCol = ( cCol * max( 1.0 - 0.9 * cDk, 0.0 ) + cSky * cloudAmb * 0.33 * mix( 0.72, 0.9, cLit ) * ( 1.0 - 0.52 * cDk ) ) * cData.z;
            float cFog = atmoFogAmount( cameraPosition.y, cDir, cLen );
            vCloudCol = vec4( mix( sceneGrade( softNeutral( cCol ) ), atmoFogColor( fogColor, cDir ), cFog ), 1.0 + cFog );
          }`);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>\n${FS_PARS}`)
        // Yoğunluk: parçacık dokusu × dünya ekseninde iki ölçekli gürültü; eşik kenarları aşındırır (tüy, delik)
        .replace('#include <map_fragment>', /* glsl */ `#include <map_fragment>
          // Saydam kalacak piksel (kenar, düz tabanın altı) gürültü, ışık ve sis hesabına girmez
          if ( diffuseColor.a < 0.012 || vCloudBase <= 0.0 ) discard;
          diffuseColor.rgb = mix( vec3( 1.0 ), diffuseColor.rgb, 0.55 ) * vCloudShade;
          vec3 nw = vCW - vec3( cloudDrift.x, 0.0, cloudDrift.y );
          float n1 = textureLod( cloudNoise, nw * 0.0009 + vec3( 0.0, cloudTime * 0.0012, 0.0 ), 0.0 ).r;
          float n2 = textureLod( cloudNoise, nw * 0.0041 + vec3( cloudTime * 0.002, 0.0, 0.0 ), 0.0 ).r;
          // İnce gürültü (15–30 m) uzakta pikselden küçük kalır: kenarlar toz gibi benekleniyordu, uzaklıkla söner
          float cFine = 1.0 - smoothstep( 2500.0, 8000.0, length( vViewPosition ) );
          // Kümülüsün çekirdeği iri gürültüyle delinmez (yalnız kenarı aşınır): küçük bulutun ortası açılıp halka kalıyordu
          float cCore = vCloudSun.z * ( 1.0 - smoothstep( 0.3, 0.75, length( vCloudE.xz ) ) );
          float dens = diffuseColor.a * mix( 0.55 + 0.9 * ( n1 - 0.5 ), 0.78, cCore ) + ( n2 - 0.5 ) * 0.32 * mix( 0.3, 1.0, cFine );
          diffuseColor.a = smoothstep( 0.12, 0.56, dens ) * vCloudA * smoothstep( 0.0, 1.0, vCloudBase );
          if ( diffuseColor.a < 0.004 ) discard;
          #ifdef TONE_MAPPING
            if ( vCloudCol.w > 0.5 ) {
              // Ton eşlemesinden sonraki uzayda doku lekesi (karekök ≈ 1 / 2,2 kuvveti), pusla söner
              float cTint = dot( diffuseColor.rgb, vec3( 0.333333 ) ) / vCloudShade * ( 0.9 + 0.1 * ( 1.0 - smoothstep( 0.35, 0.9, dens ) ) );
              gl_FragColor = vec4( vCloudCol.rgb * mix( sqrt( cTint ), 1.0, vCloudCol.w - 1.0 ), diffuseColor.a );
              return;
            }
          #endif
          // Yoğun çekirdek biraz daha gölgede (içinden ışık az geçer)
          diffuseColor.rgb *= 0.9 + 0.1 * ( 1.0 - smoothstep( 0.35, 0.9, dens ) );`)
        // Çoklu saçılma: bulutun gölgede kalan yanı da aydınlık (katı bir yüzey gibi kararmaz). Gök ışığının katı:
        // gün batımında gökle birlikte renklenir, gece kararır
        // Ortam ışığı gökten (tepe ve ufuk rengi): yarım küre ışığının toprak rengi bulut altını kahverengiye boyuyordu
        // Öz gölge (cLit): güneş ışığı bulutun içinden geçerken azalır, gölgedeki yanı yalnız gök aydınlatır (mavimsi gri).
        // Piksel başına: parçacık başına tek değer alttan bakınca her parçacığı ayrı bir daire gibi gösteriyordu
        .replace('#include <aomap_fragment>', /* glsl */ `float cc = dot( vCloudE, vCloudE ) - 1.0;
          float cq = vCloudSun.x * vCloudSun.x - vCloudSun.y * cc;
          float cIn = cq > 0.0 ? max( ( sqrt( cq ) - vCloudSun.x ) / vCloudSun.y, 0.0 ) : 0.0;
          // Alçak güneşte ışık bulutun içine daha derin işler: gün batımında yalnız ince bir kenar değil, kubbe kızarır
          float cLit = exp( - cIn / mix( 900.0, 380.0, smoothstep( 0.0, 0.35, abs( cloudSunDir.y ) ) ) );
          #if NUM_DIR_LIGHTS > 0
            // Parçacığın küre normali yalnız ince kabartı verir; ışığın asıl değişimi bulutun içindeki yoldan. Tam küre
            // ışığında alttan bakınca her parçacığın güneşe bakan kenarı kabarcık gibi parlıyordu
            reflectedLight.directDiffuse = mix( directionalLights[ 0 ].color * diffuseColor.rgb * ( RECIPROCAL_PI * 0.7 ), reflectedLight.directDiffuse, 0.5 );
          #endif
          reflectedLight.directDiffuse *= mix( 0.2, 1.25, cLit );
          // Gök ışığı bulutun içinde saçılır: gölgedeki yan gökten soluk (göğün mavisi kadar doygun değil)
          vec3 cSky = mix( atmoHorizon, atmoZenith, 0.55 );
          cSky = mix( cSky, vec3( dot( cSky, vec3( 0.3, 0.59, 0.11 ) ) ), 0.4 );
          reflectedLight.indirectDiffuse = diffuseColor.rgb * cSky * cloudAmb * 0.33 * mix( 0.72, 0.9, cLit );
          // İleri saçılma: güneşe karşı bakınca bulutun ince kenarları güneş renginde parlar (gümüş astar)
          #if NUM_DIR_LIGHTS > 0
            float cFwd = pow( max( dot( - normalize( vViewPosition ), directionalLights[ 0 ].direction ), 0.0 ), 14.0 );
            reflectedLight.directDiffuse += directionalLights[ 0 ].color * diffuseColor.rgb * cFwd * ( 1.1 - diffuseColor.a ) * 0.35 * mix( 0.3, 1.0, cLit );
          #endif
          // Gün batımı ışıması: alçalan güneşin son ışığı; yüksek bulut (sirrüs) daha uzun süre ve daha güçlü
          reflectedLight.directDiffuse += cloudGlow * diffuseColor.rgb * ( 0.55 + 0.9 * smoothstep( 1500.0, 9000.0, vCW.y ) ) * mix( 0.6, 1.0, cLit );
          // Kapalı hava: bulutun tabanı koyu gri, tepesi yine aydınlık
          if ( vCloudDk > 0.0 ) {
            float cDk = vCloudDk * ( 1.0 - 0.8 * smoothstep( 0.05, 0.75, vCloudE.y ) );
            reflectedLight.directDiffuse *= max( 1.0 - 0.9 * cDk, 0.0 );
            reflectedLight.indirectDiffuse *= 1.0 - 0.52 * cDk;
          }
          #include <aomap_fragment>`);
    };
    mat.customProgramCacheKey = () => 'clouds10';
    this.mesh = new THREE.Mesh(this.geo, mat);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 1;
    scene.add(this.mesh);
  }

  /** Yerin üstündeki yağmur bulutlarının tabanı (m, ortalama; addStorms ile aynı kural): altında yağmur, üstünde açık gök. */
  ceiling(x: number, z: number): number {
    return Math.max(1175, groundLevel(x, z) + 480);
  }

  /** Bulut çarpanı (kalite × ayar; 0 bulut yok). Değişince alan yeniden kurulur. */
  setDensity(d: number): void {
    if (d === this.density) return;
    this.density = d;
    this.mapId = '';
  }

  /** Haritanın bulut alanı: büyük ölçekli örtü gürültüsüne göre kümeler, açık alanlar; üstte seyrek sirrüs. */
  private build(): void {
    this.mapId = terrainMap.key;
    SPAN = MAP_SIZE * 1.3;
    this.selTime = -1e9;
    const rnd = prng(hashStr(`bulut:${terrainMap.id}`));
    const cover = lattice(hashStr(`örtü:${terrainMap.id}`), 42000);
    const fine = lattice(hashStr(`küme:${terrainMap.id}`), 11000);
    const high = lattice(hashStr(`sirrüs:${terrainMap.id}`), 60000);
    const clouds: Cloud[] = [];
    const puffs: number[] = [];
    const half = MAP_SIZE / 2;
    // rx, ry: bulutun öz gölge elipsoidi (tabanda oturur; 0 gölgesiz; stratokümülüste rx eksi: çekirdeği de aşınır)
    const push = (dx: number, y: number, dz: number, size: number, shade: number, base: number, asp: number, alpha: number, rx = 0, ry = 0) =>
      puffs.push(dx, y, dz, size, rnd() * Math.PI * 2, shade, Math.floor(rnd() * 3), base, asp, alpha, rx, ry);
    // Sıra buluttan buluta altın oranla dağılır (sayı üretecine dokunmaz: yerler eskisi gibi)
    const plain = (x: number, z: number, r: number, kind: number, n: number): Cloud =>
      ({ x, z, r, kind, first: puffs.length / STRIDE, n, rank: (clouds.length * 0.618034 + 0.31) % 1, base: 0, h: 0, c: 1, s: 0 });
    for (let gx = -SPAN / 2; gx < SPAN / 2; gx += CELL) {
      for (let gz = -SPAN / 2; gz < SPAN / 2; gz += CELL) {
        const x = gx + rnd() * CELL;
        const z = gz + rnd() * CELL;
        const c = 0.6 * cover(x, z) + 0.4 * fine(x, z);
        const keep = rnd();
        if (this.density <= 0 || keep > smoothstep(0.42, 0.75, c) * 0.85 * this.density) continue;
        const g = groundLevel(Math.max(-half, Math.min(half, x)), Math.max(-half, Math.min(half, z)));
        if (rnd() < 0.22) {
          // Stratokümülüs: geniş, alçak, ince; parçacıklar yassı bir elips içinde, opaklık düşük
          const r = 1300 + rnd() * 2200;
          const base = Math.max(1300 + rnd() * 600, g + 450);
          const n = Math.round(10 + r / 170);
          const stretch = 0.5 + rnd() * 0.4;
          const ang = rnd() * Math.PI;
          clouds.push(plain(x, z, r, 1, n));
          for (let k = 0; k < n; k++) {
            const a = rnd() * Math.PI * 2;
            const q = Math.sqrt(rnd());
            const ex = Math.cos(a) * q * r;
            const ez = Math.sin(a) * q * r * stretch;
            const size = r * (0.16 + rnd() * 0.14);
            push(ex * Math.cos(ang) - ez * Math.sin(ang), base + size * 0.3 + rnd() * 120, ex * Math.sin(ang) + ez * Math.cos(ang),
              size, 0.86 + rnd() * 0.08, base, 1.3 + rnd() * 0.6, 0.55 + rnd() * 0.25, -r * (0.6 + 0.4 * stretch), 200 + r * 0.08);
          }
          continue;
        }
        // Kümülüs: çekirdekte büyük yoğun parçacıklar, kenarda ve tepede küçük tüy parçacıklar
        const r = 450 + Math.pow(rnd(), 2) * 1150;
        const base = Math.max(1500 + rnd() * 500 + c * 300, g + 500);
        const h = r * (0.6 + rnd() * 0.6);
        const n = Math.round(Math.min(30, Math.max(12, 10 + r / 60)));
        clouds.push(plain(x, z, r, 0, n + 1));
        // Çekirdek: ortada, kubbenin alt yarısında iri bir parçacık. Rastgele dizilişte ortanın alçak kısmı boş kalabiliyordu:
        // tepedeki parçacıklar yana kayınca küçük bulutun ortasından yer görünüyor, bulut halka gibi duruyordu. Sayı
        // üretecine dokunmaz (öbür bulutların yeri değişmesin)
        const core = r * 0.62;
        puffs.push(0, base + core * 0.35 + h * 0.28, 0, core, (clouds.length * 2.399) % (Math.PI * 2), 0.86, clouds.length % 3, base, 1, 0.95, r * 0.95, h + r * 0.2);
        // Küçük bulutta parçacıklar iri ve sık: ayrı ayrı küçük toplar (patlamış mısır gibi) değil, tek bir kubbe
        const small = 1 - smoothstep(450, 900, r);
        for (let k = 0; k < n; k++) {
          const a = rnd() * Math.PI * 2;
          const edge = k > n * 0.6;
          const q = edge ? (0.55 + rnd() * 0.45) * (1 - 0.2 * small) : Math.sqrt(rnd()) * 0.75;
          const rr = q * r * 0.9;
          // Kubbe: ortada yüksek, kenarda alçak; taban düz
          const dy = (1 - q * q) * h * (0.2 + 0.8 * rnd());
          const size = r * (edge ? 0.18 + rnd() * 0.16 : 0.3 + rnd() * 0.22) * (1 - 0.25 * q) * (1 + 0.35 * small);
          const shade = 0.82 + 0.18 * Math.min(1, dy / h) + (rnd() - 0.5) * 0.05;
          push(Math.cos(a) * rr, base + size * 0.35 + dy, Math.sin(a) * rr, size, shade, base, 1, edge ? 0.6 + rnd() * 0.3 : 0.85 + rnd() * 0.15,
            r * 0.95, h + r * 0.2);
        }
      }
    }
    // Sirrüs: 8–9,5 km'de seyrek, rüzgâr yönünde uzun tül çizgiler (gölge düşürmez)
    const CC = CELL * 4;
    for (let gx = -SPAN / 2; gx < SPAN / 2; gx += CC) {
      for (let gz = -SPAN / 2; gz < SPAN / 2; gz += CC) {
        const x = gx + rnd() * CC;
        const z = gz + rnd() * CC;
        if (this.density <= 0 || rnd() > smoothstep(0.45, 0.8, high(x, z)) * 0.7 * this.density) continue;
        const y = 8000 + rnd() * 1500;
        const len = 3000 + rnd() * 5000;
        const dir = Math.atan2(WIND.z, WIND.x) + (rnd() - 0.5) * 0.5;
        const n = Math.round(6 + len / 700);
        clouds.push(plain(x, z, len / 2, 2, n));
        for (let k = 0; k < n; k++) {
          const t = (k / (n - 1) - 0.5) * len;
          const off = (rnd() - 0.5) * 500;
          push(Math.cos(dir) * t - Math.sin(dir) * off, y + (rnd() - 0.5) * 200, Math.sin(dir) * t + Math.cos(dir) * off,
            500 + rnd() * 600, 1.0, y - 1e4, 3 + rnd() * 3, 0.22 + rnd() * 0.16);
        }
      }
    }
    this.addStorms(clouds, half);
    this.clouds = clouds;
    this.puffs = Float32Array.from(puffs);
    this.buildShadow();
  }

  /** Yağmur bulutları: haritanın her yerinde bekler, hava kapandığı yerde belirir. Parçacıkları ortak kalıplardan (bellek). */
  private addStorms(clouds: Cloud[], half: number): void {
    if (this.density <= 0) return;
    this.stormN = this.density >= 1 ? STORM_N : STORM_MED;
    this.stormBig = this.density >= 1 ? 1 : 1.22;
    const rnd = prng(hashStr(`yağmur bulutu:${terrainMap.id}`));
    for (let gx = -SPAN / 2; gx < SPAN / 2; gx += STORM_CELL) {
      for (let gz = -SPAN / 2; gz < SPAN / 2; gz += STORM_CELL) {
        const x = gx + rnd() * STORM_CELL;
        const z = gz + rnd() * STORM_CELL;
        const r = 1500 + rnd() * 1500;
        const g = groundLevel(Math.max(-half, Math.min(half, x)), Math.max(-half, Math.min(half, z)));
        const yaw = rnd() * Math.PI * 2;
        clouds.push({
          x, z, r, kind: 3, first: Math.floor(rnd() * STORM_SHAPES), n: this.stormN, rank: rnd(),
          base: Math.max(1000 + rnd() * 350, g + 480), h: r * (0.45 + rnd() * 0.35), c: Math.cos(yaw), s: Math.sin(yaw),
        });
      }
    }
  }

  /**
   * Bulut örtüsünün lekeleri (gölge için): her parçacık kendi boyunda yumuşak bir leke bırakır, üst üste binenler koyulaşır: gölge
   * bulutun biçimini alır, yoğun çekirdek koyu, kenar soluk (eskiden bulut başına bulanık bir daire: yukarıdan bakınca gölge
   * seçilmiyordu). Stratokümülüs soluk; sirrüs gölge düşürmez; yağmur bulutu tek geniş leke. Haritayı ekran kartı çizer
   * (cloudShade.ts); Orta kalitede çözünürlük düşük (bellek).
   */
  private buildShadow(): void {
    const pos: number[] = [];
    const dat: number[] = [];
    const P = this.puffs;
    for (const c of this.clouds) {
      if (c.kind === 2) continue;
      if (c.kind === 3) {
        pos.push(c.x, c.z, 0, 0);
        dat.push(c.r * 1.12, 0.97, c.rank, 3);
        continue;
      }
      const k0 = c.kind === 1 ? 0.45 : 0.8;
      for (let k = 0; k < c.n; k++) {
        const p = (c.first + k) * STRIDE;
        // Parçacığın görünen yarıçapı: kare boyun 1,3 katı, doku dairesinin yoğun içi ~%65'i
        pos.push(c.x, c.z, P[p], P[p + 2]);
        dat.push(P[p + 3] * 0.85, k0 * P[p + 9], c.rank, c.kind);
      }
    }
    // Bulut çizilmiyorsa (Düşük, bulutlar kapalı) haritada yalnız kapalı göğün örtüsü: küçük doku yeter
    this.shade.set(pos, dat, SPAN, this.density <= 0 ? 512 : this.density >= 1 ? SHADOW_RES : 1536);
    shadowU.cloudMap.value = this.shade.texture;
    this.shadeAt = -1e9;
  }

  /**
   * p noktasına inen güneşin payı (0 tam gölge .. 1 açık): gölge haritasının işlemcideki karşılığı, yalnız yakındaki bulutlardan.
   * Kameranın bulunduğu yerin göğü ve güneş diski buna göre kısılır.
   */
  lightAt(p: THREE.Vector3, sunDir: THREE.Vector3, wx: Weather, time: number): number {
    const on = wxU.wxOn.value > 0.5;
    if ((!on && (this.density <= 0 || !this.clouds.length)) || sunDir.y < 0.08) return 1;
    const k = (CLOUD_SHADE_H - p.y) / Math.max(sunDir.y, 0.12);
    const ox = WIND.x * time;
    const oz = WIND.z * time;
    const cx = p.x + sunDir.x * k - ox;
    const cz = p.z + sunDir.z * k - oz;
    const fair = on ? 0.85 : 1;
    const P = this.puffs;
    let t = on ? 1 - deckAt(stormOf(wx.at(cx + ox, cz + oz, time)), cx, cz) : 1;
    for (const c of this.clouds) {
      if (c.kind === 2) continue;
      const dx = wrap(cx - c.x);
      const dz = wrap(cz - c.z);
      const reach = c.r * 1.7;
      if (dx > reach || dx < -reach || dz > reach || dz < -reach) continue;
      cloudState(on ? wx.at(wrap(c.x + ox), wrap(c.z + oz), time) : 0, c.rank, c.kind, 1, on, _st);
      if (_st.p < 0.01) continue;
      if (c.kind === 3) {
        t *= 1 - 0.97 * _st.p * (1 - smoothstep(0.5, 1, Math.hypot(dx, dz) / (c.r * 1.12)));
        continue;
      }
      const g = _st.g * (0.6 + 0.4 * _st.p);
      const k0 = (c.kind === 1 ? 0.45 : 0.8) * _st.p * fair;
      for (let i = 0; i < c.n; i++) {
        const q = (c.first + i) * STRIDE;
        const d = Math.hypot(dx - P[q] * g, dz - P[q + 2] * g) / (P[q + 3] * 0.85 * g);
        if (d < 1) t *= 1 - k0 * P[q + 9] * (1 - smoothstep(0.35, 1, d));
      }
    }
    return 1 - (1 - t) * (1 - smoothstep(1500, 2700, p.y));
  }

  /** Seçim için önceden ayrılmış diziler (her seçimde yeni dizi kurulmasın): bulutun sırası, parçacık, konum; sıralama anahtarı. */
  private selBuf = new Float32Array(32768 * 5);
  private orderBuf = new Float64Array(32768);
  /** Bulut başına seçimdeki doluluk. */
  private stNow = new Float32Array(0);

  /** Yakındaki bulutları seç, parçacıkları uzaktan yakına sırala ve yükle. O an görünmeyecek bulut hiç alınmaz. */
  private select(cam: THREE.Vector3, ox: number, oz: number, wx: Weather, time: number, top: number): void {
    const sel = this.selBuf;
    const order = this.orderBuf;
    const P = this.puffs;
    const T = this.storms;
    const on = wxU.wxOn.value > 0.5;
    // Pusun örttüğü uzaklık (ışın buluta dek yükselir, pus yükseldikçe incelir: ortalama yoğunluk ~0,7)
    const reach = on ? Math.min(VIEW, HAZE_MAX / (0.7 * this.thick(cam.y))) : VIEW;
    if (this.stNow.length < this.clouds.length) this.stNow = new Float32Array(this.clouds.length);
    const now = this.stNow;
    let m = 0;
    for (let ci = 0; ci < this.clouds.length; ci++) {
      const c = this.clouds[ci];
      if (c.kind === 3 && !on) break;
      const x = wrap(c.x + ox);
      const z = wrap(c.z + oz);
      const dx = x - cam.x;
      const dz = z - cam.z;
      const view = reach + c.r;
      if (dx * dx + dz * dz > view * view) continue;
      now[ci] = 1;
      if (on && c.kind !== 2) {
        // Sonraki seçime dek belirebilecek bulut da alınır (hava 30 sn'de en çok ~0,03 değişir)
        const w = wx.at(x, z, time);
        cloudState(w + 0.03, c.rank, c.kind, top, true, _st);
        let p = _st.p;
        if (c.kind !== 3) {
          cloudState(w - 0.03, c.rank, c.kind, top, true, _st);
          p = Math.max(p, _st.p);
        }
        if (p < 0.01) continue;
        cloudState(w, c.rank, c.kind, top, true, _st);
        now[ci] = _st.p;
      }
      for (let k = 0; k < c.n && m < 32768; k++) {
        const o = m * 5;
        let px: number;
        let py: number;
        let pz: number;
        if (c.kind === 3) {
          const q = (c.first * STORM_N + k) * STORM_STRIDE;
          px = x + (T[q] * c.c - T[q + 2] * c.s) * c.r;
          py = c.base + T[q + 1] * c.h + T[q + 3] * c.r * 0.35;
          pz = z + (T[q] * c.s + T[q + 2] * c.c) * c.r;
        } else {
          const i = (c.first + k) * STRIDE;
          px = x + P[i];
          py = P[i + 1];
          pz = z + P[i + 2];
        }
        sel[o] = ci;
        sel[o + 1] = k;
        sel[o + 2] = px;
        sel[o + 3] = py;
        sel[o + 4] = pz;
        // Anahtar = uzaklık (dm) × 2^15 + sıra: yerel sayısal sıralama yeter
        const d = Math.sqrt((px - cam.x) ** 2 + (py - cam.y) ** 2 + (pz - cam.z) ** 2);
        order[m] = Math.floor(d * 10) * 32768 + m;
        m++;
      }
    }
    const sorted = order.subarray(0, m).sort();
    // Sığmazsa en yakınlar alınır; uzaktan yakına yüklenir
    const n = Math.min(m, this.capacity);
    const ca = this.center.array as Float32Array;
    const da = this.data.array as Float32Array;
    const ea = this.ext.array as Float32Array;
    const sa = this.shape.array as Float32Array;
    const big = this.stormBig;
    for (let j = 0; j < n; j++) {
      const s = (sorted[n - 1 - j] % 32768) * 5;
      const c = this.clouds[sel[s]];
      const k = sel[s + 1];
      const a = j * 4;
      ca[a] = sel[s + 2];
      ca[a + 1] = sel[s + 3];
      ca[a + 2] = sel[s + 4];
      ea[a + 2] = c.rank;
      ea[a + 3] = c.kind;
      if (c.kind === 3) {
        const q = (c.first * STORM_N + k) * STORM_STRIDE;
        ca[a + 3] = c.base;
        da[a] = T[q + 3] * c.r * big;
        da[a + 1] = T[q + 4];
        da[a + 2] = T[q + 5];
        da[a + 3] = T[q + 6];
        ea[a] = 1;
        ea[a + 1] = T[q + 7];
        sa[a] = (T[q] * c.c - T[q + 2] * c.s) * c.r;
        sa[a + 1] = (T[q] * c.s + T[q + 2] * c.c) * c.r;
        sa[a + 2] = c.r * 1.05;
        sa[a + 3] = c.h + c.r * 0.25;
      } else {
        const i = (c.first + k) * STRIDE;
        ca[a + 3] = P[i + 7];
        da[a] = P[i + 3];
        da[a + 1] = P[i + 4];
        da[a + 2] = P[i + 5];
        da[a + 3] = P[i + 6];
        ea[a] = P[i + 8];
        ea[a + 1] = P[i + 9];
        sa[a] = P[i];
        sa[a + 1] = P[i + 2];
        sa[a + 2] = P[i + 10];
        sa[a + 3] = P[i + 11];
      }
      this.pres[j] = now[sel[s]];
    }
    this.geo.instanceCount = n;
    if (n > 0) {
      for (const a of [this.center, this.data, this.shape, this.ext]) {
        a.clearUpdateRanges();
        a.addUpdateRange(0, n * 4);
        a.needsUpdate = true;
      }
    }
  }

  /**
   * Her kare: rüzgâr kayması, sönme ve açılma değerleri; kamera kaydıysa yeniden seçim. camDist: strateji
   * kamerasının uzaklığı; target: kameranın baktığı nokta; glow: gün batımı ışıması rengi (siyah: yok); clear: arada
   * kalan bulut açılsın mı (oyuncu kamerası evet, sinematik çekim hayır). wx: hava alanı; above: kamera bulutların üstünde mi
   * (0..1): yağmur bulutları seyrelir, harita okunur kalır. sun: sahnenin güneş (gece ay) ışığı. fill: tam bulutun altında gök
   * ışığının çarpanı (Atmosphere.shadeFill).
   */
  update(
    camera: THREE.Camera, time: number, camDist: number, target: THREE.Vector3, sunDir: THREE.Vector3, skyLight: number,
    glow: THREE.Color, clear: boolean, wx: Weather, above: number, sun: THREE.DirectionalLight, fill: number,
  ): void {
    const live = wxU.wxOn.value > 0.5;
    if ((this.density > 0 || live) && this.mapId !== terrainMap.key) this.build();
    const on = this.density > 0 && this.clouds.length > 0;
    const ox = WIND.x * time;
    const oz = WIND.z * time;
    // Strateji uzaklığında bulut ve gölgesi birlikte söner (harita ölçeğinde gölge tek başına leke gibi duruyor);
    // gölge güneş alçaldıkça da (uzun, dağınık gölge) söner
    const fade = 1 - smoothstep(18000, 40000, camDist);
    shadowU.cloudShadow.value.set(wrap(ox), wrap(oz), 1 / SPAN, on || live ? (live ? 0.95 : 0.72) * fade * smoothstep(0.08, 0.35, sunDir.y) : 0);
    // Tam 0 yalnız hava olayları kapalıyken: uçakların bulut gölgesi buna bakar
    shadowU.cloudFill.value = live ? (fill - 1) * fade || 1e-4 : 0;
    shadowU.cloudSun.value.copy(sunDir);
    if ((on || live) && fade > 0) this.drawShade(time, live, ox, oz);
    this.u.cloudSunDir.value.copy(sunDir);
    this.mesh.visible = on && fade > 0.01;
    this.shown = this.mesh.visible ? fade : 0;
    if (!this.mesh.visible) return;
    const cam = camera.position;
    this.camera = camera;
    const top = 1 - 0.42 * above;
    this.u.cloudTop.value = top;
    const thick = this.thick(cam.y);
    if (cam.distanceToSquared(this.selCam) > RESELECT * RESELECT || Math.abs(time - this.selTime) > 30 || live !== this.selLive
      || (live && Math.abs(thick - this.selThick) > 0.25 * this.selThick)) {
      this.selLive = live;
      this.selThick = thick;
      this.select(cam, ox, oz, wx, time, top);
      this.selCam.copy(cam);
      this.selTime = time;
    }
    // Seçimden bu yana rüzgâr kayması (seçimde konumlar sarılmış olarak yüklendi)
    this.u.cloudDrift.value.set(WIND.x * (time - this.selTime), WIND.z * (time - this.selTime));
    this.u.cloudFade.value = fade;
    this.u.cloudFocus.value.copy(target);
    this.u.cloudTime.value = time;
    this.u.cloudGlow.value.copy(glow);
    this.u.cloudSunCol.value.copy(sun.color).multiplyScalar(sun.intensity);
    // Hedefin çevresi açık: bulutlar ekranın kenarında kalır, savaş alanı görünür
    this.u.cloudClear.value = clear ? 250 + camDist * 0.3 : 0;
    // Gece saçılma azalır (ay ışığındaki bulut gri bir gölge gibi görünür)
    this.u.cloudAmb.value = 2.2 + 1.8 * smoothstep(0.4, 1, skyLight);
    // Bulut altındayken yoğuşma izinden sonra çizilir (izin üstünü örtsün), üstündeyken önce
    this.mesh.renderOrder = cam.y < 2600 ? 2.5 : 1;
  }

  private selLive = false;
  private selThick = 0;

  /** Pusun kameranın yüksekliğindeki yoğunluğu (1/m; atmosphere.ts, yağmurda artar). */
  private thick(y: number): number {
    const f = atmoU.atmoFog.value;
    return f.x * Math.exp(-Math.max(y, 0) * f.y);
  }

  /** Hava birden değişti (deneme): seçim ve gölge haritası hemen yenilensin. */
  refresh(): void {
    this.selTime = -1e9;
    this.shadeAt = -1e9;
  }

  /** Gölge haritası: hava kapalıyken bir kez, açıkken havayla birlikte birkaç saniyede bir. */
  private drawShade(time: number, live: boolean, ox: number, oz: number): void {
    const now = performance.now();
    const fresh = this.shadeAt < -1e8 || live !== this.shadeOn;
    if (!fresh && (!live || (Math.abs(time - this.shadeAt) < SHADE_EVERY || now - this.shadeReal < SHADE_REAL * 1000) && Math.abs(time - this.shadeAt) < 60)) return;
    this.shade.draw(this.renderer, wrap(ox), wrap(oz), ox, oz, live ? 0.85 : 1);
    this.shadeAt = time;
    this.shadeReal = now;
    this.shadeOn = live;
  }

  /**
   * Kameradan p noktasına giden yolda bulutların geçirdiği ışık payı (1: arada bulut yok, 0: arkasında kaldı). Art yakıcı ve füze alevi,
   * füzenin dumanı ve ses duvarının buğusu saydamdır, derinliğe yazmaz. Bulutlardan önce çizildikleri için kilometrelerce arkadaki
   * bulut da üstlerine biniyor, bulut arada gibi duruyordu (2026-12-26, kullanıcı bildirimi). Şimdi bulutlardan sonra çizilir, yalnız
   * gerçekten önlerinde kalan bulut kadar sönerler. Parçacık gölgelendiricisinin kuralları (sönme, açılma, düz taban) burada da geçerli.
   * Parçacıklar uzaktan yakına sıralı: sondan başlanır, noktanın uzaklığı geçilince biter (izlenen uçakta birkaç düzine parçacık).
   */
  veil(p: THREE.Vector3): number {
    const n = this.geo.instanceCount;
    if (!this.camera || !this.mesh.visible || !n) return 1;
    const e = this.camera.matrixWorld.elements;
    const u = this.u;
    const px = p.x - e[12];
    const py = p.y - e[13];
    const pz = p.z - e[14];
    const zp = -(px * e[8] + py * e[9] + pz * e[10]);
    if (zp <= 1) return 1;
    // Seçimden beri kamera ve rüzgâr kaymış olabilir: sıra o kadar şaşar
    const far = Math.sqrt(px * px + py * py + pz * pz) + RESELECT * 2 + 600;
    const ca = this.center.array;
    const da = this.data.array;
    const ea = this.ext.array;
    const { x: wx, y: wz } = u.cloudDrift.value;
    const f = u.cloudFocus.value;
    const sx = f.x - e[12];
    const sy = f.y - e[13];
    const sz = f.z - e[14];
    const s2 = Math.max(sx * sx + sy * sy + sz * sz, 1);
    const clear = u.cloudClear.value;
    let t = 1;
    for (let j = n - 1; j >= 0; j--) {
      const x = ca[j * 4] + wx - e[12];
      const y = ca[j * 4 + 1] - e[13];
      const z = ca[j * 4 + 2] + wz - e[14];
      const d = Math.sqrt(x * x + y * y + z * z);
      if (d > far) break;
      const zc = -(x * e[8] + y * e[9] + z * e[10]);
      if (zc <= 1 || zc >= zp) continue;
      const pr = this.pres[j];
      if (pr < 0.02) continue;
      const size = da[j * 4] * (0.6 + 0.4 * pr);
      const asp = Math.min(ea[j * 4], 3);
      // Işının parçacığın düzlemini kestiği yer (merkezine göre)
      const k = zc / zp;
      const ox = px * k - x;
      const oy = py * k - y;
      const oz = pz * k - z;
      const h = (ox * e[0] + oy * e[1] + oz * e[2]) / (size * PUFF_R * asp);
      const v = (ox * e[4] + oy * e[5] + oz * e[6]) / (size * PUFF_R);
      const r = Math.sqrt(h * h + v * v);
      if (r > 0.75) continue;
      const base = (ca[j * 4 + 1] + oy - ca[j * 4 + 3]) / (0.3 * size);
      if (base <= 0) continue;
      let a = (1 - smoothstep(0.3, 0.75, r)) * smoothstep(0, 1, base) * u.cloudFade.value * pr * ea[j * 4 + 1] * smoothstep(size * 0.5, size * 1.8, d);
      if (clear > 0) {
        const q = Math.min(1, Math.max(0, (x * sx + y * sy + z * sz) / s2));
        a *= smoothstep(clear * 0.6, clear + size, Math.hypot(x - sx * q, y - sy * q, z - sz * q));
      }
      // Bulutun içine giren uçakta perde birden inmez
      t *= 1 - a * smoothstep(0, size * 0.8, zp - zc);
      if (t < 0.02) return 0;
    }
    return t;
  }
}
