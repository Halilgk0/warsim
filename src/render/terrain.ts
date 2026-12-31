// 3B arazi. Simülasyonla aynı yükseklik ızgarası; bütün haritalarda tek ağ: uzaklığa göre seyrelen dörtlü ağaç (groundMesh.ts),
// en ince düzeyi simülasyonla aynı üçgenleme (köşegen 00→11). Renk, normal ve gölge piksel başına: Anakara ve Takımadalar'da
// boyanmış dokulardan (groundBake.ts), Kanyonlar'da çöl gölgelendiricisinde (desertGroundMaterial; girdileri desertGround.ts).
// Harita değişince (terrainMap.version) baştan kurulur; arazi örtüsü de önce yeniden hesaplanmalı.

import * as THREE from 'three';
import { smoothstep } from '../core/math';
import { MAP_HALF as HALF, MAP_SCALE, MAP_SIZE } from '../sim/mapData';
import { TERRAIN_CELL, TERRAIN_N, TERRAIN_W, heights, terrainEdits, terrainMap, groundLevel } from '../sim/terrain';
import { mapById } from '../sim/maps';
import { kanyonBase, monumentShare } from '../sim/mapKanyon';
import { DESERT_GLSL, NOISE_GLSL } from './desertRock';
import { DesertSurface, desertU } from './desertGround';
import { noiseU } from './noiseTex';
import { groundU } from './groundTex';
import { SNOW_PARS, snowQDefine, snowU } from './snow';
import { GroundBake, type BakeQuality, type GroundShape } from './groundBake';
import { groundMatU, groundMaterial } from './groundMaterial';
import { GROUND_ORDER, GroundMesh } from './groundMesh';
import { MeadowPainter } from './groundPaint';
import { PlainGround, barestGroundMaterial, plainGroundMaterial } from './plainGround';
import { winterOn } from '../ui/xmas';
import { glBare, glPlain } from '../glGuard';
import { linkAtmosphere } from './atmosphere';
import { linkCloudShadow } from './clouds';
import { anisoTexture } from './aniso';
import { DESERT_WET, wetLevel, wetU } from './wet';

/** Renkler doğrusal uzayda olmalı (tonlar sRGB). */
function toLinear(c: number): number {
  return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
}

/**
 * Çöl haritası (Kanyonlar) zemin tonları (sRGB 0–255); kaya katmanları gölgelendiricide (desertRock.ts). Haritanın içi aynı
 * kuralla ve aynı tonlarla gölgelendiricide boyanır (DZ_PARS dzColor), ötesindeki halka işlemcide (desertColor).
 */
const DESERT_FLAT: [number, number, number] = [196, 160, 118];
/** Anıt vadisi havzasının tabanı: sönük pas-somon kum (yalnız havzada; plato devetüyü kalır). */
/** Havza kumu (2026-12-02: biraz daha az doygun; tek düze doygun turuncu plastik görünüyordu). */
const MONUMENT_SAND: [number, number, number] = [182, 130, 98];
const DESERT_HIGH: [number, number, number] = [182, 166, 132];
const DESERT_FLOOR: [number, number, number] = [190, 140, 104];
/**
 * Nehir kıyısı: koyu, sıcak ıslak kum (2026-12-01: kıyı kızıl bantla düzlükten sert ayrışıyordu). Zeytin-gri ton gök ışığında
 * mavimsi okunuyordu (kullanıcı: "nehrin yanındaki topraklar mavileşiyor").
 */
const RIVERBANK: [number, number, number] = [158, 112, 80];
const JUNIPER: [number, number, number] = [92, 100, 66];
const RIPARIAN: [number, number, number] = [84, 116, 60];
let desertFor = -1;
let desert = false;

/**
 * Çölde zemin tonu (sRGB 0–255): kanyon dibinde kızıl kum, platoda devetüyü, yüksek platoda grimsi; kaya katmanları, moloz ve
 * doku piksel başına gölgelendiricide (desertRock.ts).
 */
function desertColor(h: number, x: number, z: number, out: number[]): void {
  const a = h < 200 ? DESERT_FLOOR : DESERT_FLAT;
  const b = h < 200 ? DESERT_FLAT : DESERT_HIGH;
  // Taban kızılından düzlüğe geniş geçiş (eskiden 60–200 m: kıyıyı suya indirince kızıl bant keskin kalıyordu)
  const t = h < 200 ? smoothstep(15, 260, h) : smoothstep(900, 1250, h);
  // Geniş ölçekte ton oynaması (tek renk düzlük olmasın)
  const v = 0.94 + 0.06 * Math.sin(x / 7300 + Math.sin(z / 5100) * 1.7) * Math.sin(z / 6100 - 0.8);
  // Anıt vadisi havzası: tabanı pas-somon kum; geçiş havzanın kenar yamacında
  const m = monumentShare(x, z, MAP_SCALE) * 0.85;
  out[0] = (a[0] + (b[0] - a[0]) * t + (MONUMENT_SAND[0] - a[0] - (b[0] - a[0]) * t) * m) * v;
  out[1] = (a[1] + (b[1] - a[1]) * t + (MONUMENT_SAND[1] - a[1] - (b[1] - a[1]) * t) * m) * v;
  out[2] = (a[2] + (b[2] - a[2]) * t + (MONUMENT_SAND[2] - a[2] - (b[2] - a[2]) * t) * m) * v;
  // Suyun kıyısı: ilk ~12 m yükseklikte kademeli ıslak kıyı tonu
  const wet = (1 - smoothstep(1, 8, h)) * 0.45;
  out[0] += (RIVERBANK[0] * v - out[0]) * wet;
  out[1] += (RIVERBANK[1] * v - out[1]) * wet;
  out[2] += (RIVERBANK[2] * v - out[2]) * wet;
}

/** Yüklü harita çöl mü (Kanyonlar). */
function isDesert(): boolean {
  if (desertFor !== terrainMap.version) {
    desertFor = terrainMap.version;
    desert = mapById(terrainMap.id).biome === 'desert';
    syncRock();
  }
  return desert;
}

/**
 * Haritanın ötesindeki halkanın rengi (doğrusal uzay; desertOuter). Su altı da çöl rengi: genel kıyı renkleri (gri-mavi deniz
 * kumu) nehir boyunca mavimsi şerit çiziyordu (2026-12-01, kullanıcı: "nehrin yanındaki topraklar mavileşiyor").
 */
function outerColor(h: number, x: number, z: number, out: number[]): void {
  desertColor(Math.max(h, 2), x, z, out);
  out[0] = toLinear(Math.min(1, out[0] / 255));
  out[1] = toLinear(Math.min(1, out[1] / 255));
  out[2] = toLinear(Math.min(1, out[2] / 255));
}

/** Süslerin parça kenarı (hücre; scenery.ts): 300 km'de 64, küçük ve orta haritada 128 (gerçek boyu ≈9–12 km kalsın). */
export function chunkCells(): number {
  return MAP_SCALE <= 0.75 ? 128 : 64;
}

/** Su: dalga zamanı (dünya zamanı, s) ve kalite (0: düz su, yalnız gök yansıması). Her karede güncellenir. */
export const waterU = {
  waterTime: groundMatU.waterTime,
  waterQ: { value: 1 },
  /**
   * Yamaç dokuları (2026-11-27, Blender: tools/blender/yamac.py): dik yerde katmanlı kaya duvarı (yandan, 64 m karo), kaide ve
   * molozda köşeli taşlar (üstten, 24 m karo); RG normal, B ton × ortam gölgesi. Yalnız çöl haritasında, Orta ve Yüksek kalitede.
   */
  terrRockOn: { value: 0 },
  terrRockTex: { value: null as THREE.Texture | null },
  terrScreeTex: { value: null as THREE.Texture | null },
};

/** Yamaç dokuları istenir mi (kalite) ve yüklendi mi. */
let rockWanted = false;
let rockLoading = false;
let rockReady = false;

/** Kalite: Orta ve Yüksek'te yamaç dokuları (çöl haritası açılınca bir kez iner). */
export function setRockDetail(on: boolean): void {
  rockWanted = on;
  syncRock();
}

function syncRock(): void {
  const want = rockWanted && desert;
  if (want && !rockReady && !rockLoading) {
    rockLoading = true;
    const loader = new THREE.TextureLoader();
    const load = (f: string) => loader.loadAsync(`${import.meta.env.BASE_URL}kaya/${f}`).then((t) => {
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.colorSpace = THREE.NoColorSpace;
      anisoTexture(t);
      return t;
    });
    Promise.all([load('yamac_duvar.webp'), load('yamac_moloz.webp')]).then(([a, b]) => {
      waterU.terrRockTex.value = a;
      waterU.terrScreeTex.value = b;
      rockReady = true;
      syncRock();
    }).catch(() => { /* internetsiz: dokusuz */ }).finally(() => (rockLoading = false));
  }
  waterU.terrRockOn.value = want && rockReady ? 1 : 0;
}

/**
 * Çöl arazisinin dokusu (Kanyonlar; öteki haritaların zemini boyanmış dokulardan, groundMaterial.ts): kaya ve toprak piksel
 * başına (desertRock.ts), yakında yamaç dokuları, sütunların kaidesi. vLand: x arazinin kapalılığı, y kaidenin payı; vTN dünya
 * normali. Haritanın içinde (desertGroundMaterial) bunlar dokudan okunan yerel değişkenler, ötesindeki halkada köşeden.
 */
const LAND_UNIFORMS = /* glsl */ `
  uniform float terrRockOn;
  uniform sampler2D terrRockTex;
  uniform sampler2D terrScreeTex;
  uniform sampler2D terrGrass;
${SNOW_PARS}
${NOISE_GLSL}
${DESERT_GLSL}
`;
const LAND_PARS = /* glsl */ `
  varying vec2 vLand;
  varying vec3 vTN;
${LAND_UNIFORMS}
`;

const LAND_FS = /* glsl */ `
  // Yamaç dokusunun ve kar kabartmasının normal bükmesi (dünya ekseninde; normal_fragment_maps'ten sonra uygulanır); kar payı ve
  // pırıltısı ışık aşamasına (SNOW_LIT)
  vec3 rockNw = vec3( 0.0 );
  float sSnow = 0.0;
  float sGlint = 0.0;
  if ( vWater < 0.5 ) {
    vec3 rn = normalize( vTN );
    float rfade = terrRockOn > 0.5 ? 1.0 - smoothstep( 2.0, 14.0, length( fwidth( vCloudW ) ) ) : 0.0;
    if ( rfade > 0.0 ) {
      float rslope = 1.0 - clamp( rn.y, 0.0, 1.0 );
      float cliffK = smoothstep( 0.16, 0.36, rslope ) * rfade;
      float screeK = max( smoothstep( 0.04, 0.16, rslope ), smoothstep( 0.45, 0.7, vLand.y ) ) * ( 1.0 - cliffK / max( rfade, 1e-3 ) ) * rfade;
      vec2 rw = pow( abs( rn.xz ) + 1e-4, vec2( 4.0 ) );
      rw /= rw.x + rw.y;
      vec2 rxz = mod( vCloudW.xz, 8192.0 );
      // Yandan: x yüzünde u = dünya z, z yüzünde u = dünya x; v = yükseklik. Üstten: u = x, v = z
      vec3 tX = texture2D( terrRockTex, vec2( rxz.y, vCloudW.y ) / 64.0 ).rgb;
      vec3 tZ = texture2D( terrRockTex, vec2( rxz.x, vCloudW.y ) / 64.0 ).rgb;
      vec3 tS = texture2D( terrScreeTex, rxz / 24.0 ).rgb;
      float toneC = ( tX.b * rw.x + tZ.b * rw.y ) * 2.0;
      diffuseColor.rgb *= mix( 1.0, toneC, cliffK ) * mix( 1.0, tS.b * 2.0, screeK );
      vec2 nX = tX.rg * 2.0 - 1.0;
      vec2 nZ = tZ.rg * 2.0 - 1.0;
      vec2 nS = tS.rg * 2.0 - 1.0;
      rockNw = ( vec3( 0.0, nX.y, nX.x ) * rw.x + vec3( nZ.x, nZ.y, 0.0 ) * rw.y ) * cliffK + vec3( nS.x, 0.0, nS.y ) * screeK;
    }
    diffuseColor.rgb = dDesert( diffuseColor.rgb, vCloudW, rn, length( fwidth( vCloudW.xz ) ) );
    // Taş sütun kaidesi: kızılımsı gri şeyl, yamaçtan aşağı oyuklar, düşmüş kaya benekleri (katman bantları yok)
    if ( vLand.y > 0.01 ) {
      vec2 plp = vCloudW.xz;
      // Kızıl kum yaygısı (kaidenin çevresi, 0–0,5): zemin kızıla döner
      vec3 sand = vec3( 0.46, 0.2, 0.1 ) * ( 0.85 + 0.3 * tNoise( plp, 400.0 ) );
      diffuseColor.rgb = mix( diffuseColor.rgb, sand, smoothstep( 0.0, 0.42, vLand.y ) * 0.6 );
      // Kaide (0,5–1): kayayla aynı kızıl aile, biraz kahverengi ve sönük; yatay katmanlar, açık çıkıntılar, düşmüş kaya
      if ( vLand.y > 0.45 ) {
        float yb = vCloudW.y + ( tNoise( plp, 180.0 ) - 0.5 ) * 10.0;
        float band = 0.5 + 0.5 * sin( yb * 0.21 ) * 0.7 + 0.15 * sin( yb * 0.67 );
        vec3 pr = mix( vec3( 0.34, 0.095, 0.04 ), vec3( 0.46, 0.14, 0.058 ), band );
        pr *= 0.84 + 0.3 * tNoise( plp + 5.0, 1500.0 );
        pr = mix( pr, vec3( 0.20, 0.08, 0.045 ), smoothstep( 0.6, 0.85, tNoise( plp + 2.0, 4200.0 ) ) * 0.5 );
        // İri düşmüş kaya parçaları (10–20 m): koyu gövde, açık tepe
        float bl = tNoise( plp + 13.0, 620.0 );
        pr = mix( pr, vec3( 0.17, 0.065, 0.035 ), smoothstep( 0.74, 0.8, bl ) * 0.75 );
        pr = mix( pr, vec3( 0.46, 0.2, 0.1 ), smoothstep( 0.82, 0.88, bl ) * 0.5 );
        diffuseColor.rgb = mix( diffuseColor.rgb, pr, smoothstep( 0.45, 0.62, vLand.y ) );
      }
    }
    // Arazinin kapalılığı (köşede, terrain.ts desertOcc): kanyon dibi ve duvar dipleri koyu
    diffuseColor.rgb *= 1.0 - vLand.x;
    // Kış görünümü (snow.ts): çölde de kar; derinlik yere göre, dik yüz ve su kıyısı karsız. Büyük dalga gürültüden, ince doku
    // zemin dokusundan; açık yerlerin öbekleri kar dokusundan (rüzgâr boyunca uzayan ~960 × 320 m'lik karo ve 102 m'lik karo).
    // 2026-12-18 (groundMaterial.ts ile aynı kural): yamaların kenarı keskin (eskiden geniş geçişli, bulanık lekeler), kar dalgaları
    // renge boyanmaz, kabartmayla ışık alır (snowRelief); Yüksek'te yakında pırıltı
    if ( snowOn > 0.0 ) {
      vec2 slp = mod( vCloudW.xz, 8192.0 );
      // Pikselin yerdeki boyu (m; groundBake.ts gBakeRead'deki gibi: yatık bakışta uzun kenar dört örneğe bölünmüş sayılır)
      vec2 sdx = dFdx( vCloudW.xz );
      vec2 sdy = dFdy( vCloudW.xz );
      float sM = max( dot( sdx, sdx ), dot( sdy, sdy ) );
      float sm = max( min( dot( sdx, sdx ), dot( sdy, sdy ) ), 1e-6 );
      float sFoot = exp2( 0.3 * log2( sM / clamp( sM / sm, 1.0, 16.0 ) ) + 0.2 * log2( sm ) );
      float sNear = 1.0 - smoothstep( 0.5, 2.5, sFoot );
      vec4 snG = vec4( tNoise( slp, 9.0 ) * 0.6 + tNoise( slp + 113.0, 38.0 ) * 0.4 - 0.5, 0.0, texture2D( terrGrass, slp / 16.0 ).g - 0.5, 0.0 );
      // Açık kalan yerler öbekli, rüzgâr boyunca uzar (r: 250–60 m'lik, g: 85–25 m'lik alanlar); yakında 23 m'lik karodan girintili kenar
      vec4 sw = texture2D( snowTex, vec2( slp.x * 8.0 + slp.y * 3.0, slp.y * 24.0 - slp.x * 8.0 ) / 8192.0 ) - 0.5;
      vec4 sf = texture2D( snowTex, slp.yx / 102.4 + 0.37 ) - 0.5;
      snG.y = sf.g * 0.3 + sf.b * 0.25;
      if ( sFoot < 1.4 ) snG.w = ( texture2D( snowTex, slp / 23.0 + 0.19 ).b - 0.5 ) * ( 1.0 - smoothstep( 0.7, 1.4, sFoot ) );
      float d = snowDepth( vCloudW, rn.z ) + snG.x * 0.45 + snowBare( sw.rg, snG.x ) + snG.y * 0.75 + snG.z * 0.5 + snG.w * 0.32;
      // Yamanın kenarı keskin; ince karda (eşiğe yakın) yakında toprak ve çalı uçları karın içinden çıkar
      float cover = snCut( d, 0.6, 0.03 );
      float thin = 1.0 - smoothstep( 0.62, 0.92, d );
      cover *= 1.0 - thin * ( 0.1 + 0.45 * smoothstep( 0.0, 0.18, snG.z ) * sNear );
      float snK = cover * smoothstep( 0.5, 0.82, rn.y + snG.y * 0.6 ) * smoothstep( 0.3, 2.6, vCloudW.y + snG.y * 4.0 );
      // Karın eridiği kenarda ıslak, koyu toprak şeridi
      diffuseColor.rgb *= 1.0 - 0.3 * ( 1.0 - cover ) * smoothstep( 0.4, 0.58, d );
      // Kar dalgaları ve topaklar kabartmadır (güneşi alan sırt, gölgede mavimsi çukur); renkte yalnız hafif ton
      vec3 sRel = snowRelief( vCloudW.xz, sFoot );
      vec3 sc = snowShade( 0.76 + sRel.z * 0.22 + snG.y * 0.3 + snG.x * 0.4 );
      sSnow = snK * 0.96;
      diffuseColor.rgb = mix( diffuseColor.rgb, sc, sSnow );
      rockNw += vec3( - sRel.x, 0.0, - sRel.y ) * sSnow;
      sGlint = snowGlint( vCloudW, normalize( rn + rockNw ), sFoot );
    }
  }
`;

/**
 * LAND_FS'in normal bükmesi (yamaç dokusu, kar kabartması) ve karın ışığı (snow.ts snowWrap, snowLight; groundMaterial.ts ile aynı).
 * Kar kabartması Düşük'te de (yamaç dokusu yalnız Orta ve Yüksek'te).
 */
const ROCK_NORMAL = /* glsl */ `
  if ( terrRockOn > 0.5 || sSnow > 0.0 ) normal = normalize( normal + ( viewMatrix * vec4( rockNw, 0.0 ) ).xyz );
  if ( sSnow > 0.0 ) normal = snowWrap( normal, 0.14 * sSnow );
`;
const SNOW_LIT = /* glsl */ `
  if ( sSnow > 0.0 ) snowLight( reflectedLight, sSnow, sGlint );
`;

/**
 * Kanyonlar'ın suyu (derinliği 0'dan büyük yerler): dalgaların eğimi, gökyüzünü yansıtan Fresnel, güneş (gece ay)
 * parıltısı, kıyıda köpük. Dalga sayıları 2.048 m'lik karenin tam katı: konum bu kareye
 * indirgenir, 150 km'lik koordinatta da gölgelendiricide hassasiyet kaybı olmaz. Hız derin su dağılımından
 * (ω = √(g·k)). Kısa dalgalar uzakta söner (strateji haritasında hare olmasın); uzakta parıltı genişler.
 *
 * Kıyı (2026-12-16): çizgisi 0,2 m derinlikte (yapı da oraya dek kurulabilir: world.ts BUILD_WET). shD o çizgiye uzaklık (m; karada
 * eksi): dibin eğiminden ilk kestirim, orada dibe yeniden bakıp düzeltme. Sığlıktaki tümsek ve çukurların yanında kıyı yoktur:
 * düzeltilen uzaklık büyür, köpük çıkmaz. Köpük kıyı çizgisinde kırık, ince bir çizgi; düz kıyıda kıyıya yürüyen bir iki soluk
 * çizgi daha. Eskisi sabit yönlü 61 m'lik şeritlerdi ve 0,05–2,6 m derinliğin bütününe yayılıyordu: çok düz göl kıyısında yüzlerce
 * metrelik kalın beyaz çizgiler. Çizgi ekranda bir pikselden incelince genişler ve aynı oranda solar (uzakta kırpışmasın).
 *
 * Arazi bölümünden (LAND_FS) buraya değer taşıma: o bölüm boyunca saklanan tek bir değişken bile su olmayan manzarayı %13
 * yavaşlatıyor (2026-12-16 ölçümü). Dokunun yeri (shUv) bu yüzden burada başka bir yazımla yeniden hesaplanır, dibin rengi sabittir.
 */
const WATER_UNIFORMS = /* glsl */ `
  uniform float waterTime;
  uniform float waterQ;
  /**
   * Bir dalganın yüzey eğimi: mn dalga sayısı (2.048 m'de devir), s en büyük eğim, fp pikselin sudaki izi (m).
   * Dalga boyu birkaç pikselin altına inince söner (uzakta ve yatık bakışta hare yerine düz yansıma).
   */
  vec2 waveSlope( vec2 mn, float s, vec2 wp, float fp ) {
    vec2 k = mn * 0.00306796;
    float kl = length( k );
    float lam = 6.2832 / kl;
    float ph = dot( k, wp ) - sqrt( 9.81 * kl ) * waterTime;
    return k / kl * ( s * ( 1.0 - smoothstep( 0.12, 0.35, fp / lam ) ) * cos( ph ) );
  }
`;

/** Suyun altındaki zemin (dzColor'ın oradaki rengi, lekesiz; doğrusal). */
const BED = `vec3( ${[0, 1, 2].map((i) => toLinear(((DESERT_FLOOR[i] * 0.575 + RIVERBANK[i] * 0.425) * 0.94) / 255).toFixed(4)).join(', ')} )`;

const WATER_FS = /* glsl */ `
  // Pikselin yerdeki izi (m)
  float fp = length( fwidth( vCloudW.xz ) );
  if ( vWater > 0.0 ) {
    // Kıyıda su ile karanın karıştığı pay dar (en çok 0,4 m derinlik, düz kıyıda ~12 m): 1,5 m derinlikte seyrek ızgaralı kanyon
    // nehrinde karaya 15–40 m'lik mavimsi şerit taşıyordu (2026-12-01, kullanıcı: "nehrin yanındaki topraklar mavileşiyor")
    float wm = smoothstep( 0.0, 0.4, vWater );
    float foam = 0.0;
    if ( vWater < 2.4 && fp < 30.0 ) {
      float dzE = 0.5 / dzGrid.x;
      float dzM = dzGrid.y / ( dzGrid.x - 1.0 );
      vec2 shUv = ( vCloudW.xz + 0.5 * dzGrid.y ) / ( dzM * dzGrid.x ) + dzE;
      vec2 dg = vec2(
        textureLod( dzHeight, shUv + vec2( dzE, 0.0 ), 0.0 ).r - textureLod( dzHeight, shUv - vec2( dzE, 0.0 ), 0.0 ).r,
        textureLod( dzHeight, shUv + vec2( 0.0, dzE ), 0.0 ).r - textureLod( dzHeight, shUv - vec2( 0.0, dzE ), 0.0 ).r
      ) / dzM;
      float slope = max( length( dg ), 0.0015 );
      float q0 = - dzExact( shUv ) - 0.2;
      if ( abs( q0 ) < 1e-4 ) q0 = 1e-4;
      float d1 = clamp( q0 / slope, - 0.7 * dzM, 0.7 * dzM );
      float q1 = - dzExact( shUv + dg / slope * ( d1 / ( dzM * dzGrid.x ) ) ) - 0.2;
      float shD = d1 / max( mix( 1.0, 1.0 - q1 / q0, smoothstep( 2.0, 6.0, abs( d1 ) ) ), 0.05 );
      float ws = clamp( slope * 6.0, 0.02, 0.2 );
      wm = smoothstep( - ws, ws, q0 );
      if ( shD < 40.0 && shD > - 12.0 ) {
        float n1 = tNoise( vCloudW.xz, 170.0 );
        float n2 = tNoise( vCloudW.zx + 31.0, 640.0 );
        float n3 = tNoise( vCloudW.xz + 57.0, 2300.0 );
        float wob = ( n1 - 0.5 ) * 7.0 + ( n2 - 0.5 ) * 3.5 + ( n3 - 0.5 ) * 1.4;
        float w0 = 0.6 + 1.7 * n2;
        float a0 = max( w0, fp * 0.7 );
        float x0 = shD - 1.5 - wob - 1.1 * sin( waterTime * 0.5 + n1 * 9.0 );
        foam = ( 1.0 - smoothstep( 0.4, 1.4, abs( x0 ) / a0 ) ) * ( w0 / a0 ) * smoothstep( 0.3, 0.58, n1 * 0.4 + n2 * 0.35 + n3 * 0.25 ) * 0.62;
        float calm = 1.0 - smoothstep( 0.02, 0.07, slope );
        if ( calm > 0.0 && shD > 3.0 ) {
          float ph = ( shD + wob * 1.3 ) / 13.0 + waterTime * 0.09;
          float w1 = 0.35 + 0.8 * n3;
          float a1 = max( w1, fp * 0.7 );
          float gap = tNoise( vCloudW.xz + floor( ph ) * 137.0, 260.0 );
          foam = max( foam, ( 1.0 - smoothstep( 0.4, 1.4, abs( fract( ph ) - 0.5 ) * 13.0 / a1 ) ) * ( w1 / a1 ) * smoothstep( 0.5, 0.72, gap )
            * smoothstep( 3.0, 9.0, shD ) * ( 1.0 - smoothstep( 14.0, 38.0, shD ) ) * calm * 0.4 );
        }
        foam *= ( 1.0 - smoothstep( 8.0, 26.0, fp ) ) * waterQ;
      }
    }
    vec3 toP = vCloudW - cameraPosition;
    float wd = length( toP );
    vec3 V = toP / max( wd, 1e-3 );
    vec2 wp = mod( vCloudW.xz, 2048.0 );
    vec2 wg = vec2( 0.0 );
    if ( waterQ > 0.0 && wd < 20000.0 ) {
      // Rüzgâr esintisi lekeleri: kısa dalgalar yer yer güçlü, yer yer sakin (düzenli kafes görünmesin)
      float gust = 0.55 + 0.45 * sin( dot( wp, vec2( 3.0, 2.0 ) ) * 0.00306796 + sin( dot( wp, vec2( -2.0, 5.0 ) ) * 0.00306796 ) * 2.0 - waterTime * 0.05 );
      // Uzay bükmesi: dalga tepeleri düz sıralar yerine kıvrılır (bükme de 2.048 m'de devirli)
      vec2 ww = wp + 28.0 * vec2( sin( dot( wp, vec2( 7.0, -4.0 ) ) * 0.00306796 ), sin( dot( wp, vec2( 5.0, 9.0 ) ) * 0.00306796 ) );
      wg += waveSlope( vec2( 13.0, 6.0 ), 0.045, wp, fp );
      wg += waveSlope( vec2( -9.0, 17.0 ), 0.04, ww, fp );
      wg += waveSlope( vec2( 23.0, -11.0 ), 0.035, wp, fp );
      wg += gust * waveSlope( vec2( 8.0, 37.0 ), 0.035, ww, fp );
      wg += gust * waveSlope( vec2( -47.0, -19.0 ), 0.03, ww, fp );
      wg += gust * waveSlope( vec2( 61.0, 29.0 ), 0.028, wp, fp );
      wg += gust * waveSlope( vec2( -29.0, 71.0 ), 0.025, ww, fp );
      wg += gust * waveSlope( vec2( 97.0, -43.0 ), 0.022, ww, fp );
      // Kısa dalgacıklar (≈12 ve 9 m): yalnız yakında; güneş parıltısını küçük pırıltılara böler
      wg += gust * waveSlope( vec2( 151.0, 72.0 ), 0.022, ww, fp );
      wg += gust * waveSlope( vec2( -113.0, 187.0 ), 0.02, wp, fp );
      wg *= waterQ;
    }
    vec3 wn = normalize( vec3( -wg.x, 1.0, -wg.y ) );
    vec3 R = reflect( V, wn );
    R.y = abs( R.y );
    float cosT = clamp( dot( -V, wn ), 0.0, 1.0 );
    float fres = 0.02 + 0.98 * pow( 1.0 - cosT, 5.0 );
    // Işık katsayısı (güneş + gök, bulut gölgesi dahil): köpük ve su gövdesi aynı ışıkta
    vec3 lightK = ( reflectedLight.directDiffuse + reflectedLight.indirectDiffuse ) / max( diffuseColor.rgb, vec3( 0.02 ) );
    // Su gövdesi: zemin rengi kara gibi çöl rengidir (kıyıya mavi sızmasın): nehrin kendi rengi burada, sığda kumlu dip
    // görünür, derinde yeşilimsi mavi (2026-12-01). Dipte çalı ve leke yarım metrede söner (0,5 m'de birden kesilince düz göl
    // kıyısında keskin bir çizgi oluyordu); ilk metrede de hafif su rengi var (yüzlerce metrelik sığlık çamur gibi duruyordu)
    vec3 bed = mix( outgoingLight, ${BED} * lightK, smoothstep( 0.2, 0.48, vWater ) );
    vec3 tone = mix( vec3( 0.13, 0.22, 0.18 ), vec3( 0.075, 0.2, 0.19 ), smoothstep( 0.4, 3.0, vWater ) );
    float deep = 0.3 * smoothstep( 0.16, 0.4, vWater ) + 0.25 * smoothstep( 0.3, 1.5, vWater ) + 0.45 * smoothstep( 0.6, 4.2, vWater );
    vec3 body = mix( bed * 0.75, tone * lightK, deep );
    // Kış: soğuk, çelik mavisi (karın içinde turkuaz su yaz gibi duruyordu)
    if ( snowOn > 0.0 ) body = mix( body, vec3( 0.085, 0.15, 0.2 ) * lightK, 0.6 * smoothstep( 0.2, 3.0, vWater ) );
    vec3 wcol = mix( body, atmoSky( normalize( R ) ), fres );
    #if NUM_DIR_LIGHTS > 0
      vec3 Lw = normalize( ( vec4( directionalLights[ 0 ].direction, 0.0 ) * viewMatrix ).xyz );
      // Uzakta pürüzlü (geniş, soluk parıltı), yakında dalga eğimleriyle keskin pırıltı
      float far = smoothstep( 800.0, 25000.0, wd );
      float sh = mix( 700.0, 60.0, far );
      float spec = pow( max( dot( R, Lw ), 0.0 ), sh ) * sqrt( sh ) * mix( 0.06, 0.015, far );
      wcol += directionalLights[ 0 ].color * spec * smoothstep( -0.02, 0.06, Lw.y );
    #endif
    outgoingLight = mix( mix( outgoingLight, wcol, wm ), lightK * 0.85, foam );
  }
`;

/**
 * Çöl haritasının ötesindeki halka (desertOuter): renk, normal ve kapalılık köşeden; su yok (vWater 0). Normal çift yüzlü
 * çizimde ters çevrilmez.
 */
function desertMaterial(): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    linkCloudShadow(shader);
    Object.assign(shader.uniforms, waterU, snowU, noiseU, groundU, wetLevel() ? wetU : {});
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float water;\nvarying float vWater;\nattribute vec2 land;\nvarying vec2 vLand;\nvarying vec3 vTN;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWater = water;\nvLand = land;\nvTN = normal;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${snowQDefine(m)}\n${wetLevel() ? 'uniform vec4 wetK;' : ''}\nvarying float vWater;\n${LAND_PARS}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${LAND_FS}${wetLevel() ? DESERT_WET : ''}`)
      .replace('#include <normal_fragment_begin>', /* glsl */ `
        float faceDirection = 1.0;
        vec3 normal = normalize( vNormal );
        vec3 nonPerturbedNormal = normal;
      `)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${ROCK_NORMAL}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${SNOW_LIT}`);
  };
  m.customProgramCacheKey = () => `desert${snowU.snowQ.value}`;
  return m;
}

const rgb = (c: [number, number, number]) => `vec3( ${c[0].toFixed(1)}, ${c[1].toFixed(1)}, ${c[2].toFixed(1)} )`;

/**
 * Kanyonlar zemininin girdileri (desertGround.ts) ve rengi. dzColor eski köşe renginin aynısı (desertColor ve ardıç kuralı;
 * tonlar sRGB 0–255, sonuç doğrusal), yalnız 200 m'deki ve 110 m'deki eşikler birkaç metrede yumuşar: köşede üçgen boyunca
 * karışıyordu, piksel başına keskin çizgi olurdu.
 */
const DZ_PARS = /* glsl */ `
  uniform highp sampler2D dzHeight;
  uniform sampler2D dzSurf;
  uniform sampler2D dzAux;
  uniform vec4 dzGrid;
  // Yükseklik dört köşeden: dokunun süzgeci hücreyi 256 basamağa böler (yarım metre), yakında kıyı çizgisinin kenarı tırtıklı olurdu
  float dzExact( vec2 uv ) {
    vec2 p = clamp( uv * dzGrid.x - 0.5, vec2( 0.0 ), vec2( dzGrid.x - 1.001 ) );
    ivec2 i = ivec2( p );
    vec2 f = p - vec2( i );
    return mix(
      mix( texelFetch( dzHeight, i, 0 ).r, texelFetch( dzHeight, i + ivec2( 1, 0 ), 0 ).r, f.x ),
      mix( texelFetch( dzHeight, i + ivec2( 0, 1 ), 0 ).r, texelFetch( dzHeight, i + ivec2( 1, 1 ), 0 ).r, f.x ), f.y );
  }
  vec3 dzColor( float h0, vec2 p, float mon, float forest ) {
    float h = max( h0, 2.0 );
    vec3 c = mix(
      mix( ${rgb(DESERT_FLOOR)}, ${rgb(DESERT_FLAT)}, smoothstep( 15.0, 260.0, h ) ),
      mix( ${rgb(DESERT_FLAT)}, ${rgb(DESERT_HIGH)}, smoothstep( 900.0, 1250.0, h ) ),
      smoothstep( 194.0, 206.0, h ) );
    float v = 0.94 + 0.06 * sin( p.x / 7300.0 + sin( p.y / 5100.0 ) * 1.7 ) * sin( p.y / 6100.0 - 0.8 );
    c = mix( c, ${rgb(MONUMENT_SAND)}, mon * 0.85 ) * v;
    c = mix( c, ${rgb(RIVERBANK)} * v, ( 1.0 - smoothstep( 1.0, 8.0, h ) ) * 0.45 );
    // Ardıç ve kıyıda ağaçlık; anıt vadisi havzasında yok (zemin kızıl kum, çalılar ayrı model)
    float fo = forest * ( 1.0 - mon );
    float low = 1.0 - smoothstep( 104.0, 116.0, h0 );
    c = mix( c, mix( ${rgb(JUNIPER)}, ${rgb(RIPARIAN)}, low ), min( 1.0, fo * 1.2 ) * mix( 0.55, 0.85, low ) * smoothstep( 0.01, 0.03, fo ) );
    // sRGB → doğrusal, üçüncü derece yaklaşım: tonlarımızda (≥ 50) 8 bitte en çok 0,8 basamak; üç pow'dan ucuz (telefon)
    vec3 s = min( c / 255.0, 1.0 );
    return s * ( s * ( s * 0.305306011 + 0.682171111 ) + 0.012522878 );
  }
`;

/**
 * Pikselin girdileri (renk eklemesinden önce): LAND_FS ve WATER_FS eskiden köşeden gelen vWater, vLand ve vTN'yi burada yerel
 * değişken olarak bulur. Normal 128 ± 127 ile saklı (desertGround.ts).
 */
const DZ_FS = /* glsl */ `
  vec2 dzUv = ( ( clamp( vCloudW.xz / dzGrid.y, -0.5, 0.5 ) + 0.5 ) * ( dzGrid.x - 1.0 ) + 0.5 ) / dzGrid.x;
  float dzH = texture2D( dzHeight, dzUv ).r;
  vec4 dzS = texture2D( dzSurf, dzUv );
  vec2 dzA = texture2D( dzAux, dzUv ).rg;
  float vWater = - dzH;
  vec2 dzN = ( dzS.rg * 255.0 - 128.0 ) / 127.0;
  vec3 vTN = vec3( dzN.x, sqrt( max( 0.0016, 1.0 - dot( dzN, dzN ) ) ), dzN.y );
  vec2 vLand = vec2( dzS.b * 0.62, dzA.g );
  diffuseColor.rgb = dzColor( dzH, vCloudW.xz, dzS.a, dzA.r );
`;

/**
 * Kanyonlar zemini (2026-12-13): arazi ağı öteki haritalarınki (groundMesh.ts, köşe yüksekliği dokudan), renk ve gölge piksel
 * başına. Etekler iki yandan görünür.
 */
function desertGroundMaterial(height: { value: THREE.Texture | null }): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide });
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    linkCloudShadow(shader);
    Object.assign(shader.uniforms, waterU, snowU, noiseU, groundU, desertU, wetLevel() ? wetU : {}, { gTall: groundMatU.gTall, dzHeight: height });
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 node;\nuniform sampler2D gTall;')
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( 0.0, 1.0, 0.0 );')
      .replace('#include <begin_vertex>', /* glsl */ `
        vec3 transformed = position;
        if ( node.z > 0.0 ) {
          transformed.xz = node.xy + position.xz * node.z;
          transformed.y = texelFetch( gTall, ivec2( int( position.y + 0.5 ), int( node.w + 0.5 ) ), 0 ).r;
        }`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${snowQDefine(m)}\n${wetLevel() ? 'uniform vec4 wetK;' : ''}\n${WATER_UNIFORMS}\n${LAND_UNIFORMS}\n${DZ_PARS}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${DZ_FS}\n${LAND_FS}${wetLevel() ? DESERT_WET : ''}`)
      .replace('#include <opaque_fragment>', `${WATER_FS}\n#include <opaque_fragment>`)
      .replace('#include <normal_fragment_begin>', /* glsl */ `
        float faceDirection = 1.0;
        vec3 normal = normalize( ( viewMatrix * vec4( vTN, 0.0 ) ).xyz );
        vec3 nonPerturbedNormal = normal;
      `)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${ROCK_NORMAL}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${SNOW_LIT}`);
  };
  m.customProgramCacheKey = () => `desertGround${snowU.snowQ.value}`;
  return m;
}

/**
 * Çöl haritasının (Kanyonlar) ötesi: haritanın devamı gibi görünen kaba arazi halkası (2026-11-25; deniz düzlemi plato 800 m
 * yukarıdayken boşluk gibi duruyordu). İç kenar, kenar profilinin komşu iki hücre boyunca en alçak noktasında: iki köşe arasındaki
 * doğru hiçbir yerde haritanın kenarının üstüne çıkmaz (kanyon ağzında boşluk kalmıyordu). Dışa doğru haritanın şekil işlevi
 * (sütunsuz) kaba ızgarayla devam eder; hücreler dışa doğru büyür, renk uzakta düzleşir (iri hücrede çizgi olmasın), sise karışır.
 * ~14 bin üçgen, tek çizim. Kamera ve uçaklar harita içinde kalır (camera.ts, pilot.ts).
 */
function desertOuter(): THREE.BufferGeometry {
  const k = MAP_SCALE;
  const IN = 128;
  const RINGS = 12;
  // Eksen koordinatları: içeride eşit, dışarıda büyüyen adımlar (3 harita boyuna kadar)
  const inner = Array.from({ length: IN + 1 }, (_, i) => -HALF + (i / IN) * MAP_SIZE);
  const outer: number[] = [];
  let step = MAP_SIZE / IN;
  let p = HALF;
  for (let r = 0; r < RINGS; r++) {
    step *= 1.3;
    p += step;
    outer.push(p);
  }
  const axis = [...outer.map((v) => -v).reverse(), ...inner, ...outer];
  const n = axis.length;
  const lo = RINGS;
  const hi = RINGS + IN;
  const pos: number[] = [];
  const col: number[] = [];
  const c = [0, 0, 0];
  const flat = [0, 0, 0];
  outerColor(900, HALF * 3, HALF * 3, flat);
  const cell = MAP_SIZE / IN;
  const sample = TERRAIN_CELL * 0.5;
  const edgeMemo = new Map<string, number>();
  // Kenar profilinin en alçağı: köşenin iki yanındaki hücre boyunca (kenarda) ya da köşede
  const edgeLow = (ex: number, ez: number): number => {
    const key = `${ex}|${ez}`;
    const got = edgeMemo.get(key);
    if (got !== undefined) return got;
    let lo = groundLevel(ex, ez);
    const onX = Math.abs(ex) >= HALF - 2; // doğu ya da batı kenarı: kenar boyunca z değişir
    const onZ = Math.abs(ez) >= HALF - 2;
    for (let u = -cell; u <= cell; u += sample) {
      if (onX) lo = Math.min(lo, groundLevel(ex, clampR(ez + u, -HALF + 1, HALF - 1)));
      if (onZ) lo = Math.min(lo, groundLevel(clampR(ex + u, -HALF + 1, HALF - 1), ez));
    }
    edgeMemo.set(key, lo - 15);
    return lo - 15;
  };
  const at = (i: number, j: number): number => {
    const x = axis[i];
    const z = axis[j];
    // Kenardaki zemin (haritanın içinden, kenara en yakın nokta)
    const ex = clampR(x, -HALF + 1, HALF - 1);
    const ez = clampR(z, -HALF + 1, HALF - 1);
    const edgeH = edgeLow(ex, ez);
    const d = Math.max(Math.abs(x) - HALF, Math.abs(z) - HALF, 0);
    // Haritanın şekil işlevi (sütunsuz, ucuz) kenarın ötesinde de tanımlı
    const far = Math.max(30, kanyonBase(x, z, k));
    const t = smoothstep(0, MAP_SIZE * 0.12, d);
    const h = edgeH + (far - edgeH) * t;
    pos.push(x, h, z);
    outerColor(h, x, z, c);
    const f = smoothstep(MAP_SIZE * 0.08, MAP_SIZE * 0.45, d) * 0.85;
    col.push(c[0] + (flat[0] - c[0]) * f, c[1] + (flat[1] - c[1]) * f, c[2] + (flat[2] - c[2]) * f);
    return pos.length / 3 - 1;
  };
  const idx: number[] = [];
  const vid = new Int32Array(n * n).fill(-1);
  const v = (i: number, j: number) => {
    const q = j * n + i;
    if (vid[q] < 0) vid[q] = at(i, j);
    return vid[q];
  };
  for (let j = 0; j < n - 1; j++) {
    for (let i = 0; i < n - 1; i++) {
      // Haritanın içi (deliğin hücreleri) atlanır
      if (i >= lo && i < hi && j >= lo && j < hi) continue;
      const a = v(i, j);
      const b = v(i + 1, j);
      const cc = v(i + 1, j + 1);
      const d = v(i, j + 1);
      idx.push(a, d, cc, a, cc, b);
    }
  }
  // Kenar perdesi: haritanın kenar profilinden halkanın iç kenarına inen dikey yüz (dışarıdan alçak bakışta boşluk görünmesin)
  const ring = (u: number, side: number): number => {
    // side 0: x = -HALF, 1: x = +HALF, 2: z = -HALF, 3: z = +HALF; u kenar boyunca
    const f = (u + HALF) / cell;
    const i0 = Math.min(IN - 1, Math.max(0, Math.floor(f)));
    const a = inner[i0];
    const b = inner[i0 + 1];
    const e = side < 2 ? (side === 0 ? -HALF + 1 : HALF - 1) : 0;
    const la = side < 2 ? edgeLow(e, clampR(a, -HALF + 1, HALF - 1)) : edgeLow(clampR(a, -HALF + 1, HALF - 1), side === 2 ? -HALF + 1 : HALF - 1);
    const lb = side < 2 ? edgeLow(e, clampR(b, -HALF + 1, HALF - 1)) : edgeLow(clampR(b, -HALF + 1, HALF - 1), side === 2 ? -HALF + 1 : HALF - 1);
    const t = Math.min(1, Math.max(0, f - i0));
    return la + (lb - la) * t - 5;
  };
  const CSTEP = TERRAIN_CELL * 2;
  const _a = new THREE.Vector3();
  const _b = new THREE.Vector3();
  for (let side = 0; side < 4; side++) {
    const out = side === 0 ? [-1, 0] : side === 1 ? [1, 0] : side === 2 ? [0, -1] : [0, 1];
    const point = (u: number): [number, number] => {
      const w = clampR(u, -HALF + 1, HALF - 1);
      return side === 0 ? [-HALF + 1, w] : side === 1 ? [HALF - 1, w] : side === 2 ? [w, -HALF + 1] : [w, HALF - 1];
    };
    let prev = -1;
    for (let u = -HALF; u <= HALF + 0.5; u += CSTEP) {
      const [x, z] = point(u);
      const top = groundLevel(x, z);
      const bot = Math.min(top - 1, ring(u, side));
      const ex = x + out[0];
      const ez = z + out[1];
      outerColor(top, x, z, c);
      pos.push(ex, top, ez, ex, bot, ez);
      col.push(c[0] * 0.94, c[1] * 0.94, c[2] * 0.94, c[0] * 0.86, c[1] * 0.86, c[2] * 0.86);
      const cur = pos.length / 3 - 2;
      if (prev >= 0) {
        // Sarım: yüz normali dışa baksın
        _a.set(pos[cur * 3] - pos[prev * 3], 0, pos[cur * 3 + 2] - pos[prev * 3 + 2]);
        _b.set(0, -1, 0);
        const nx = _a.y * _b.z - _a.z * _b.y;
        const nz = _a.x * _b.y - _a.y * _b.x;
        if (nx * out[0] + nz * out[1] > 0) idx.push(prev, cur, cur + 1, prev, cur + 1, prev + 1);
        else idx.push(prev, cur + 1, cur, prev, prev + 1, cur + 1);
      }
      prev = cur;
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  const nv = pos.length / 3;
  g.setAttribute('water', new THREE.BufferAttribute(new Float32Array(nv), 1));
  g.setAttribute('land', new THREE.BufferAttribute(new Float32Array(nv * 2), 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  g.computeBoundingSphere();
  return g;
}

const clampR = (v: number, a: number, b: number): number => Math.min(b, Math.max(a, v));

/** Zeminin kotu, en yakın ızgara köşesinden (boyanacak yeri bulmaya yeter). */
const shape: GroundShape = {
  top: 0,
  at(x, z) {
    const i = Math.round((x + HALF) / TERRAIN_CELL);
    const j = Math.round((z + HALF) / TERRAIN_CELL);
    if (i < 0 || j < 0 || i > TERRAIN_N || j > TERRAIN_N) return 0;
    const h = heights[j * TERRAIN_W + i];
    return h > 0 ? h : 0;
  },
};

/**
 * Kanyonlar'da ağın sıklığı öteki haritalarınkine göre (yar ve kaya kaidesi gibi keskin biçimler uzakta da seçilsin diye
 * ayarlanabilir; 1: aynı).
 */
const DESERT_DETAIL = 1;

export class TerrainView {
  /** Çöl haritasının ötesindeki halka (köşe renkli). */
  private readonly material = desertMaterial();
  /** Boyanmış zemin (Anakara ve Takımadalar; groundBake.ts): tek malzeme, renk ve normal dokudan. */
  private readonly ground = groundMaterial();
  /** Kanyonlar zemini: renk ve gölge piksel başına, girdileri dokulardan (desertGround.ts). */
  private readonly desertGround: THREE.MeshLambertMaterial;
  readonly bake: GroundBake;
  readonly painter: MeadowPainter;
  private readonly mesh: GroundMesh;
  private readonly surface: DesertSurface;
  private baked = false;
  /** Sade zemin (plainGround.ts): ekran kartı çöken telefonda zemin ekran kartında boyanmaz. Yoksa null. */
  private plain: PlainGround | null = null;
  private plainMat: THREE.Material | null = null;
  /** Zemin dokulara boyanıyor (çöl dışındaki haritalar). */
  get painted(): boolean {
    return this.baked;
  }
  /** Sahnedeki ağları (gameRenderer.ts warmPlain). */
  get roots(): THREE.Object3D[] {
    return this.outer ? [this.mesh.group, this.outer] : [this.mesh.group];
  }
  private groundQ: BakeQuality = { n: 1024, finest: 0.8, taps: 1, bias: 0.5, mix: 0.4 };
  /** Kalitenin istediği ağ sıklığı (setDetail). */
  private detail = 2;
  private mapVersion = -1;
  private readonly scene: THREE.Scene;
  private outer: THREE.Mesh | null = null;
  private outerKey = '';

  constructor(scene: THREE.Scene, private readonly renderer: THREE.WebGLRenderer) {
    this.scene = scene;
    this.bake = new GroundBake(renderer);
    this.painter = new MeadowPainter(renderer);
    // Yükseklik dokusu boyacınınki: harita değişince boyacı yenisini kurar, çöl de onu okur
    this.surface = new DesertSurface(renderer, this.painter.uniforms.gHeightTex);
    this.desertGround = desertGroundMaterial(this.painter.uniforms.gHeightTex);
    this.mesh = new GroundMesh(this.ground, renderer);
    scene.add(this.mesh.group);
    this.rebuild();
  }

  /** Zemin dokularının boyu ve netliği (kaliteye ve ekrana göre); değişince dokular yeniden kurulur. */
  setGround(q: BakeQuality): void {
    const o = this.groundQ;
    if (o.n === q.n && o.finest === q.finest && o.taps === q.taps && o.bias === q.bias) return;
    this.groundQ = q;
    if (this.baked) this.bake.configure(this.painter, MAP_SIZE, q);
  }

  /** Orman tabanının boyandığı en kaba piksel (m): 3B ağaç halkasının yarıçapına ve ekranın netliğine göre. */
  setFloor(texel: number): void {
    if (this.painter.setFloor(texel) && this.baked) this.bake.invalidate();
  }

  /** Mevsim (her kare): kış haritasının zemini ayrı boyanır (groundPaint.ts gWinter). Değiştiyse true. */
  setWinter(on: boolean): boolean {
    if (!this.painter.setWinter(on)) return false;
    this.plain?.season(on);
    if (this.baked) this.bake.invalidate();
    return true;
  }

  /** Arazi ağının sıklığı (düğüm boyunun katı; kaliteye göre). */
  setDetail(k: number): void {
    this.detail = k;
    this.mesh.k = this.baked ? k : k * DESERT_DETAIL;
  }

  /**
   * Zemin dokularını boya (her kare, çizimden hemen önce): budget kare başına piksel, Infinity hepsi (yükleme ekranı, video
   * kaydı).
   */
  paint(camera: THREE.PerspectiveCamera, height: number, light: THREE.Vector3, budget: number): void {
    if (!this.baked) return;
    shape.top = this.painter.top;
    this.bake.update(camera, shape, height, light, budget);
  }

  /** Harita dışı açık deniz: harita kadar delikli büyük düzlem (harita büyüklüğü değişince yeniden kurulur). */
  private buildOuter(): void {
    const key = `${MAP_SIZE}|${terrainMap.version}|${this.plain ? 1 : 0}`;
    if (this.outerKey === key) return;
    this.outerKey = key;
    if (this.outer) {
      this.scene.remove(this.outer);
      this.outer.geometry.dispose();
    }
    if (isDesert()) {
      this.outer = new THREE.Mesh(desertOuter(), this.material);
      this.outer.renderOrder = GROUND_ORDER;
      this.scene.add(this.outer);
      return;
    }
    // Haritanın sudan farksız açık denizi: zeminin malzemesi harita dışını derin su çizer
    const big = MAP_SIZE * 8;
    const shape = new THREE.Shape();
    shape.moveTo(-big, -big);
    shape.lineTo(big, -big);
    shape.lineTo(big, big);
    shape.lineTo(-big, big);
    shape.lineTo(-big, -big);
    // Delik haritadan biraz küçük ve deniz 2 m aşağıda: iki ağın kenarında tek tük parlak piksel kalmasın
    const hole = new THREE.Path();
    const hh = HALF - 60;
    hole.moveTo(-hh, -hh);
    hole.lineTo(-hh, hh);
    hole.lineTo(hh, hh);
    hole.lineTo(hh, -hh);
    hole.lineTo(-hh, -hh);
    shape.holes.push(hole);
    const flat = new THREE.ShapeGeometry(shape).rotateX(Math.PI / 2).translate(0, -2, 0);
    // Zeminin gölgelendiricisi ağın düğümünü bekler: burada köşeler olduğu gibi
    flat.setAttribute('node', new THREE.Float32BufferAttribute(new Float32Array(flat.getAttribute('position').count * 4), 4));
    this.outer = new THREE.Mesh(flat, this.plainMat ?? this.ground);
    this.outer.renderOrder = GROUND_ORDER;
    this.scene.add(this.outer);
  }

  /** Yüklü harita değiştiyse baştan kur: malzeme, dokular, ağın süzülmüş düzeyleri. */
  private rebuild(): void {
    const plain = glPlain();
    if (this.mapVersion === terrainMap.version && plain === !!this.plain) return;
    this.mapVersion = terrainMap.version;
    if (plain && !this.plain) {
      this.plain = new PlainGround(this.renderer);
      this.plainMat = glBare('terrain') ? barestGroundMaterial() : plainGroundMaterial();
    } else if (!plain && this.plain) {
      this.plain.dispose();
      this.plainMat?.dispose();
      this.plain = null;
      this.plainMat = null;
    }
    terrainEdits.dirty.length = 0;
    const desert = isDesert();
    this.baked = !desert && !plain;
    if (this.baked) this.bake.configure(this.painter, MAP_SIZE, this.groundQ);
    else this.bake.off();
    this.buildOuter();
    this.mesh.clear();
    this.mesh.style(this.plainMat ?? (desert ? this.desertGround : this.ground), desert, plain);
    this.setDetail(this.detail);
    // Yapı yerleri de yüklensin: kaba düzeyler pist ve yolların altına iner
    this.painter.sync(this.bake);
    this.painter.changed.length = 0;
    if (this.plain) this.plain.load(terrainMap.id, winterOn(), desert ? desertColor : null);
    if (desert && !plain) this.surface.load();
    else this.surface.off();
    this.mesh.load();
  }

  /**
   * Her kare: harita, inşaat düzleştirmesi ve yapı açıklıkları; kameraya göre ağın düğümleri. all: eksik düğümler beklemeden
   * üretilir (yükleme ekranı, video kaydı).
   */
  update(camera: THREE.Camera, all = false): void {
    this.rebuild();
    this.painter.sync(this.bake);
    for (const d of terrainEdits.dirty) {
      this.painter.edited(this.bake, d.i0, d.j0, d.i1, d.j1);
      this.surface.region(d.i0, d.j0, d.i1, d.j1);
    }
    terrainEdits.dirty.length = 0;
    this.surface.sync();
    for (const c of this.painter.changed) {
      this.mesh.touch(c[0], c[1], c[2], c[3]);
      this.plain?.touch(c[0], c[1], c[2], c[3]);
    }
    this.mesh.update(camera, all);
  }
}

/** Ekran ışınının araziyle kesişimi (kaba adım + ikiye bölme). */
export function rayTerrain(ray: THREE.Ray, out: THREE.Vector3, maxDist = 900000): boolean {
  const o = ray.origin;
  const d = ray.direction;
  let t = 0;
  let step = Math.max(20, Math.abs(o.y) * 0.01);
  let prevT = 0;
  let above = o.y - groundLevel(o.x, o.z) > 0;
  if (!above) return false;
  while (t < maxDist) {
    t += step;
    const x = o.x + d.x * t;
    const y = o.y + d.y * t;
    const z = o.z + d.z * t;
    if (y - groundLevel(x, z) <= 0) {
      let lo = prevT;
      let hi = t;
      for (let k = 0; k < 24; k++) {
        const mid = (lo + hi) / 2;
        const my = o.y + d.y * mid;
        if (my - groundLevel(o.x + d.x * mid, o.z + d.z * mid) > 0) lo = mid;
        else hi = mid;
      }
      out.set(o.x + d.x * hi, 0, o.z + d.z * hi);
      out.y = groundLevel(out.x, out.z);
      return true;
    }
    if (d.y > 0 && y > 20000) return false;
    prevT = t;
    step = Math.min(step * 1.08, 400);
    above = true;
  }
  return false;
}
