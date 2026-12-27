// Boyanmış zeminin malzemesi (2026-12-12; Anakara ve Takımadalar): renk, yüzey normali, dağ ve orman gölgesi, suyun
// derinliği groundBake.ts'in dokularından okunur; burada yalnız ışık, bulut gölgesi, yakın ot dokusu ve su yüzeyi hesaplanır.
// Arazi ağının köşelerinde renk ya da normal yoktur: ağ seyrekleşince görünüş değişmez.
//
// Su: dalgalar küçük, tekrarlı bir normal dokusundan üç ölçekte okunur (eskiden piksel başına on sinüs; Düşük kalitede su
// dümdüzdü). Uzakta doku kendi küçük düzeylerinden düzleşir. Gök yansıması, güneş parıltısı ve derinliği izleyen köpük.

import * as THREE from 'three';
import { mulberry32 } from '../core/math';
import { WIND, linkAtmosphere } from './atmosphere';
import { linkCloudShadow } from './clouds';
import { BAKE_GLSL, bakeU } from './groundBake';
import { noiseU } from './groundPaint';
import { nearGrass } from './groundTex';
import { SNOW_PARS, snowQDefine, snowU } from './snow';
import { anisoTexture } from './aniso';

export const groundMatU = {
  /** Dalga dokusu: rg eğim. */
  gWaves: { value: null as THREE.Texture | null },
  /** Dalga zamanı (dünya zamanı, sn) ve gücü (0: düz su). */
  waterTime: { value: 0 },
  waterQ: { value: 1 },
  /** Zeminde rüzgâr (yazın otta dalga, kışın savrulan kar; Yüksek ve Ultra): x, z esiş yönü, güç (0 kapalı). */
  gWind: { value: new THREE.Vector3(WIND.x, WIND.z, 0).normalize() },
  /** 3B ağaç halkasının yarıçapı (m; 0: ağaç çizilmiyor, scenery.ts). */
  gtRing: { value: 0 },
  /** Arazi ağının köşe yükseklikleri: düğüm başına bir satır (groundMesh.ts). */
  gTall: { value: null as THREE.Texture | null },
};

const PARS = /* glsl */ `
${BAKE_GLSL}
  uniform sampler2D terrNear;
  uniform sampler2D gNoise;
  uniform sampler2D gWaves;
  uniform float waterTime;
  uniform float waterQ;
  uniform float gtRing;
  uniform vec3 gWind;
${SNOW_PARS}
`;

const LAND = /* glsl */ `
  float gFoot;
  vec4 gC;
  vec4 gX;
  gBakeRead( clamp( vCloudW.xz, - gBakeP.w, gBakeP.w ), dFdx( vCloudW.xz ), dFdy( vCloudW.xz ), gC, gX, gFoot );
  float gW = gBakeDepth( gC.a );
  if ( max( abs( vCloudW.x ), abs( vCloudW.z ) ) >= gBakeP.w ) {
    // Haritanın ötesi: açık deniz (kenardaki derin suyla aynı)
    gC = vec4( 0.045, 0.19, 0.31, 1.0 );
    gX = vec4( 0.50196, 0.50196, 1.0, 0.0 );
    gW = 300.0;
  }
  diffuseColor.rgb = gC.rgb;
  // Yakın ot dokusunun örneği (kar da ince dokusunu bundan alır; uzakta nötr)
  float gNt = 0.5;
  if ( gW <= 0.0 ) {
    // Yakında ot ve toprak dokusu (13 m'lik karo, dönük: karo sıraları pistle ve yollarla hizalanmasın; 19,7 = 256 / 13)
    if ( gFoot < 2.5 ) {
      gNt = textureLod( terrNear, vec2( vCloudW.x * 0.8 - vCloudW.z * 0.6, vCloudW.x * 0.6 + vCloudW.z * 0.8 ) / 13.0, log2( gFoot * 19.7 ) ).g;
      diffuseColor.rgb *= mix( 1.0, gNt * 2.0, 0.85 * gX.a * ( 1.0 - smoothstep( 0.5, 2.5, gFoot ) ) );
    }
    // 3B ağaçların durduğu yerde (halkanın içi) uzak için boyanan taçlar görünüyorsa (yatık bakışta kaba düzey) yer gölgeli
    // tabana döner: ağaçların dibinde açık yeşil diskler kalmasın
    if ( gX.a < 0.2 && gtRing > 0.0 ) {
      float gCrown = ( 1.0 - smoothstep( 0.03, 0.2, gX.a ) ) * ( 1.0 - smoothstep( 0.62, 0.9, distance( vCloudW, cameraPosition ) / gtRing ) );
      diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 0.5, 0.46, 0.42 ), gCrown );
      gX.rg = mix( gX.rg, vec2( 0.50196 ), gCrown * 0.8 );
    }
  }
  vec3 gNw = vec3( gX.r * 2.0 - 1.00392, 0.0, gX.g * 2.0 - 1.00392 );
  gNw.y = sqrt( max( 0.04, 1.0 - dot( gNw.xz, gNw.xz ) ) );
  // Kış görünümü (snow.ts): karanın her yerinde kar; derinlik yere göre. gX.a: boyacının karı tutma payı (groundPaint.ts hold;
  // 2026-12-27): taç ve çit 0 (karı boyanmış renginde: orman koyu, tepesi karlı), sürülmüş tarla ve toprak yol arada, çayır 1.
  // İnce yerde kuru ot ve toprak görünür; dik yüz ve su kıyısı karsız. Büyük dalga gürültü dokusundan (~900 ve ~215 m), ince
  // doku yakın ot dokusundan; kar dokusundan iki örnek (rüzgâr boyunca uzayan ~960 × 320 m'lik karo: snowBare; 102 m'lik karo). 2026-12-18: yamaların kenarı keskin (snCut; eskiden geniş geçişli, bulanık lekeler), kar dalgaları renge boyanmıyor,
  // kabartmayla ışık alıyor (snowRelief; gSnow ve gRel ışık ve normal aşamasında da okunur)
  float gSnow = 0.0;
  vec3 gRel = vec3( 0.0 );
  if ( snowOn > 0.0 && gW < 0.5 ) {
    vec2 slp = mod( vCloudW.xz, 8192.0 );
    float gNear = 1.0 - smoothstep( 0.5, 2.5, gFoot );
    vec4 snG = vec4( textureLod( gNoise, vCloudW.xz / 233000.0 + 0.11, 0.0 ).r * 0.6 + textureLod( gNoise, vCloudW.xz / 55000.0 + 0.6, 0.0 ).g * 0.4 - 0.5,
      0.0, ( gNt - 0.5 ) * gNear, 0.0 );
    // Açık kalan yerler öbekli, rüzgâr boyunca uzar (r: 250–60 m'lik, g: 85–25 m'lik alanlar); yakında 23 m'lik karodan girintili kenar
    vec4 sw = texture2D( snowTex, vec2( slp.x * 8.0 + slp.y * 3.0, slp.y * 24.0 - slp.x * 8.0 ) / 8192.0 ) - 0.5;
    vec4 sf = texture2D( snowTex, slp.yx / 102.4 + 0.37 ) - 0.5;
    snG.y = sf.g * 0.3 + sf.b * 0.25;
    if ( gFoot < 1.4 ) snG.w = ( texture2D( snowTex, slp / 23.0 + 0.19 ).b - 0.5 ) * ( 1.0 - smoothstep( 0.7, 1.4, gFoot ) );
    // Taç payı ve açıkta karı tutma payı
    float crownPx = 1.0 - smoothstep( 0.04, 0.34, gX.a );
    float hold = smoothstep( 0.02, 0.98, gX.a );
    vec3 sN = normalize( vec3( gNw.x * ( 1.0 - 0.8 * crownPx ), gNw.y, gNw.z * ( 1.0 - 0.8 * crownPx ) ) );
    float d = snowDepth( vCloudW, sN.z ) + snG.x * 0.45 + snowBare( sw.rg, snG.x ) + snG.y * 0.75 + snG.z * 0.5 + snG.w * 0.32 - ( 1.0 - hold ) * 0.15;
    // Yamanın kenarı keskin; ince karda (eşiğe yakın) yakında ot uçları karın içinden çıkar
    float cover = snCut( d, 0.6, 0.03 );
    float thin = 1.0 - smoothstep( 0.62, 0.92, d );
    cover *= 1.0 - thin * ( 0.1 + 0.45 * smoothstep( 0.5, 0.68, gNt ) * gNear );
    // Kıyı: boyanmış kıyı çizgisiyle aynı yerde (karada −gW yükseklik, kıyıda kıvrımlı)
    float snK = cover * smoothstep( 0.5, 0.82, sN.y + snG.y * 0.6 ) * smoothstep( 0.3, 2.6, - gW + snG.y * 4.0 );
    // Karın altından görünen zemin: solmuş, bej kış otu (doygun sarı lekeler yapıştırma gibi duruyordu); karın eridiği kenarda ıslak,
    // koyu toprak şeridi
    float sl = dot( diffuseColor.rgb, vec3( 0.299, 0.587, 0.114 ) );
    diffuseColor.rgb = mix( diffuseColor.rgb, sl * vec3( 1.06, 0.97, 0.84 ), 0.8 * ( 1.0 - crownPx ) );
    diffuseColor.rgb *= 1.0 - 0.3 * ( 1.0 - cover ) * smoothstep( 0.4, 0.58, d ) * ( 1.0 - crownPx );
    // Kar dalgaları ve topaklar kabartmadır (güneşi alan sırt, gölgede mavimsi çukur); renkte yalnız hafif ton
    gRel = snowRelief( vCloudW.xz, gFoot );
    vec3 sc = snowShade( 0.76 + gRel.z * 0.22 + snG.y * 0.3 + snG.x * 0.4 );
    gSnow = snK * hold * 0.97;
    diffuseColor.rgb = mix( diffuseColor.rgb, sc, gSnow );
    gNw = normalize( vec3( gNw.x - gRel.x * gSnow, gNw.y, gNw.z - gRel.y * gSnow ) );
    // Tacın boyanmış karı da kar gibi ışık alır (gölgede mavimsi)
    gSnow = max( gSnow, crownPx * smoothstep( 0.1, 0.45, sl ) * 0.8 );
  }
  // Rüzgâr (2026-12-27): yazın ot ve ekinde esintiyle yürüyen açık dalgalar, kışın karın üstünde akan ince kar tülleri. Esinti öbekleri
  // (~1 km) alanda gezer: her yer aynı anda dalgalanmaz. Yalnız yakında (uzakta dalga pikselden küçük)
  if ( gWind.z > 0.0 && gW < - 0.6 && gFoot < 5.0 ) {
    vec2 wq = vec2( dot( vCloudW.xz, gWind.xy ), dot( vCloudW.xz, vec2( - gWind.y, gWind.x ) ) );
    float wGust = smoothstep( 0.36, 0.66, textureLod( gNoise, ( wq - vec2( 5.0 * waterTime, 0.0 ) ) / vec2( 163840.0, 102400.0 ), 0.0 ).g );
    if ( wGust > 0.0 ) {
      if ( snowOn > 0.0 ) {
        // Tül, rüzgâr boyunca uzun; hafifçe kıvrılarak akar
        float wBend = textureLod( gNoise, wq / 25600.0 + 0.4, 0.0 ).r * 26.0;
        float v1 = textureLod( gNoise, vec2( wq.x - 15.0 * waterTime, wq.y + wBend ) / vec2( 15360.0, 1792.0 ), 0.0 ).r;
        float v2 = textureLod( gNoise, vec2( wq.x - 19.0 * waterTime, wq.y + wBend * 0.7 ) / vec2( 6144.0, 768.0 ) + 0.3, 0.0 ).g;
        float veil = smoothstep( 0.42, 0.86, v1 * 0.6 + v2 * 0.4 ) * wGust * gWind.z * ( 1.0 - smoothstep( 1.6, 4.0, gFoot ) ) * smoothstep( 0.03, 0.4, gX.a );
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.93, 0.96, 1.0 ), veil * mix( 0.42, 0.3, gSnow ) );
        diffuseColor.rgb *= 1.0 - 0.05 * wGust * gSnow * ( 1.0 - veil );
      } else {
        // Dalganın önü rüzgâra dik; ot yatınca açık yüzü görünür
        float v1 = textureLod( gNoise, vec2( wq.x - 9.0 * waterTime, wq.y ) / vec2( 6656.0, 14336.0 ), 0.0 ).r;
        float v2 = textureLod( gNoise, vec2( wq.x - 11.0 * waterTime, wq.y ) / vec2( 2816.0, 5632.0 ) + 0.3, 0.0 ).g;
        float grass = smoothstep( 0.35, 0.8, gX.a ) * smoothstep( - 0.03, 0.01, diffuseColor.g - diffuseColor.r * 0.95 );
        float wave = ( smoothstep( 0.35, 0.8, v1 * 0.62 + v2 * 0.38 ) - 0.3 ) * wGust * gWind.z * grass * ( 1.0 - smoothstep( 2.0, 5.0, gFoot ) );
        diffuseColor.rgb *= 1.0 + wave * vec3( 0.52, 0.46, 0.5 );
      }
    }
  }
`;

const WATER = /* glsl */ `
  if ( gW > 0.0 ) {
    float wm = smoothstep( 0.0, 0.22, gW );
    vec3 toP = vCloudW - cameraPosition;
    float wd = length( toP );
    vec3 V = toP / max( wd, 1e-3 );
    vec2 wp = vCloudW.xz;
    vec2 wg = vec2( 0.0 );
    vec4 gAir = textureLod( gNoise, wp / 163840.0 + 0.2, 0.0 );
    if ( waterQ > 0.0 ) {
      // Üç ölçekte, ayrı yönlere yürüyen dalgalar; esinti lekeleri kısa dalgaları yer yer sakinleştirir
      vec2 a = wp / 512.0 + vec2( 0.011, 0.006 ) * waterTime;
      vec2 b = vec2( wp.x * 0.8 - wp.y * 0.6, wp.x * 0.6 + wp.y * 0.8 ) / 163.84 + vec2( -0.021, 0.013 ) * waterTime;
      vec2 d = vec2( wp.x * 0.28 + wp.y * 0.96, - wp.x * 0.96 + wp.y * 0.28 ) / 43.0 + vec2( 0.03, 0.041 ) * waterTime;
      vec2 ta = texture2D( gWaves, a ).rg - 0.5;
      vec2 tb = texture2D( gWaves, b ).rg - 0.5;
      vec2 td = texture2D( gWaves, d ).rg - 0.5;
      float gust = 0.55 + 0.9 * gAir.g;
      // Karosu ekranda küçülen ölçek söner: uzakta tekrarı örgü gibi görünmesin
      vec3 wf = 1.0 - smoothstep( vec3( 8.0, 2.6, 0.8 ), vec3( 28.0, 9.5, 3.2 ), vec3( gFoot ) );
      wg = ta * 0.2 * wf.x + ( vec2( tb.x * 0.8 + tb.y * 0.6, - tb.x * 0.6 + tb.y * 0.8 ) * 0.2 * wf.y + vec2( td.x * 0.28 - td.y * 0.96, td.x * 0.96 + td.y * 0.28 ) * 0.17 * wf.z ) * gust;
      wg *= waterQ * smoothstep( 0.1, 2.5, gW );
    }
    vec3 wn = normalize( vec3( - wg.x, 1.0, - wg.y ) );
    vec3 R = reflect( V, wn );
    R.y = abs( R.y );
    float cosT = clamp( dot( - V, wn ), 0.0, 1.0 );
    float f1 = 1.0 - cosT;
    float f2 = f1 * f1;
    float fres = 0.02 + 0.98 * f2 * f2 * f1;
    // Işık katsayısı (güneş + gök, gölgeler dahil): köpük ve su gövdesi aynı ışıkta
    vec3 lightK = ( reflectedLight.directDiffuse + reflectedLight.indirectDiffuse ) / max( diffuseColor.rgb, vec3( 0.02 ) );
    vec3 body = outgoingLight * 0.82;
    // Kış: soğuk, çelik mavisi (karın içinde turkuaz su yaz gibi duruyordu)
    if ( snowOn > 0.0 ) body = mix( body, vec3( 0.085, 0.15, 0.2 ) * lightK, 0.6 * smoothstep( 0.2, 3.0, gW ) );
    vec3 wcol = mix( body, atmoSky( normalize( R ) ), fres );
    #if NUM_DIR_LIGHTS > 0
      vec3 Lw = normalize( ( vec4( directionalLights[ 0 ].direction, 0.0 ) * viewMatrix ).xyz );
      // Uzakta pürüzlü (geniş, soluk parıltı), yakında dalga eğimleriyle keskin pırıltı
      float far = smoothstep( 800.0, 25000.0, wd );
      float sh = mix( 700.0, 60.0, far );
      float spec = pow( max( dot( R, Lw ), 0.0 ), sh ) * sqrt( sh ) * mix( 0.06, 0.015, far );
      wcol += directionalLights[ 0 ].color * spec * smoothstep( - 0.02, 0.06, Lw.y ) * gX.b;
    #endif
    // Uzaktan rüzgâr lekeleri: deniz tek renk durmasın
    float airN = gAir.r * 0.62 + textureLod( gNoise, vec2( wp.x * 0.8 - wp.y * 0.6, wp.x * 0.6 + wp.y * 0.8 ) / 47000.0, 0.0 ).r * 0.38;
    wcol *= 1.0 + ( airN - 0.5 ) * 0.2 * smoothstep( 5.0, 40.0, gFoot ) * smoothstep( 6.0, 40.0, gW );
    // Kıyı köpüğü: derinlik eğrilerini izleyen ince, kırık çizgiler kıyıya yürür
    float foamK = ( 1.0 - smoothstep( 2.0, 2.6, gW ) ) * ( 1.0 - smoothstep( 12.0, 40.0, gFoot ) ) * gX.a;
    if ( foamK > 0.0 ) {
      float fn = textureLod( gNoise, wp / 8192.0, 0.0 ).r * 0.6 + textureLod( gNoise, wp.yx / 2048.0, 0.0 ).g * 0.4;
      float ph = gW * 1.25 + waterTime * 0.16 + fn * 0.55;
      float foam = smoothstep( 0.8, 0.97, 1.0 - abs( fract( ph ) * 2.0 - 1.0 ) ) * smoothstep( 0.35, 0.7, fn + 0.12 ) * ( 1.0 - smoothstep( 0.9, 2.4, gW ) );
      foam = max( foam, ( 1.0 - smoothstep( 0.05, 0.34 + 0.2 * sin( waterTime * 0.6 + fn * 5.0 ), gW ) ) * smoothstep( 0.2, 0.55, fn + 0.15 ) );
      wcol = mix( wcol, lightK * 0.85, foam * foamK * 0.75 );
    }
    outgoingLight = mix( outgoingLight, wcol, wm );
  }
`;

/** Dalga normalleri (256², tekrarlı): rastgele yönlü 36 dalga; boyu büyük olan yüksek. rg eğim (0,5 düz). */
function waveTexture(): THREE.DataTexture {
  const S = 256;
  const rng = mulberry32(3391);
  const gx = new Float32Array(S * S);
  const gy = new Float32Array(S * S);
  // Tam sayı dalga sayıları: doku kenarları birbirine oturur. Rüzgâr yönünde (+x) yoğun
  const tab = new Float32Array(S);
  for (let i = 0; i < 36; i++) {
    const m = 3 + Math.floor(rng() ** 1.6 * 26);
    const a = (rng() - 0.5) * 2.4;
    const kx = Math.round(Math.cos(a) * m);
    const ky = Math.round(Math.sin(a) * m);
    const kl = Math.hypot(kx, ky);
    if (!kl) continue;
    const ph = rng() * Math.PI * 2;
    const s = 1 / Math.sqrt(kl);
    // Dalga dokuda tam sayıda döner: değerleri S girişli tablodan. Sivri tepe: ikinci uyum biraz eklenir
    for (let q = 0; q < S; q++) {
      const p = (q / S) * Math.PI * 2 + ph;
      tab[q] = (Math.cos(p) + 0.35 * Math.cos(2 * p)) * s;
    }
    const ux = kx / kl;
    const uy = ky / kl;
    for (let y = 0, o = 0; y < S; y++) {
      let q = (ky * y) & (S - 1);
      for (let x = 0; x < S; x++, o++) {
        gx[o] += ux * tab[q];
        gy[o] += uy * tab[q];
        q = (q + kx) & (S - 1);
      }
    }
  }
  let r = 0;
  for (let i = 0; i < S * S; i++) r += gx[i] ** 2 + gy[i] ** 2;
  const k = 0.19 / Math.sqrt(r / (S * S));
  const d = new Uint8Array(S * S * 4);
  for (let i = 0; i < S * S; i++) {
    d[i * 4] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gx[i] * k)));
    d[i * 4 + 1] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gy[i] * k)));
    d[i * 4 + 2] = 128;
    d[i * 4 + 3] = 255;
  }
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  anisoTexture(t);
  t.colorSpace = THREE.NoColorSpace;
  t.needsUpdate = true;
  return t;
}

/** Zemin malzemesi (tek: bütün ayrıntı düzeyleri ve haritanın ötesindeki deniz). */
export function groundMaterial(): THREE.MeshLambertMaterial {
  groundMatU.gWaves.value ??= waveTexture();
  // Etekler iki yandan görünür
  const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide });
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    linkCloudShadow(shader);
    Object.assign(shader.uniforms, bakeU, groundMatU, nearGrass(), noiseU, snowU);
    // node: düğümün köşesi (xz), kare boyu, dokudaki satırı; kare boyu 0 ise köşe olduğu gibi (haritanın ötesindeki deniz)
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
      .replace('#include <common>', `#include <common>\n${snowQDefine(m)}\n${PARS}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${LAND}`)
      .replace('#include <normal_fragment_begin>', /* glsl */ `
        float faceDirection = 1.0;
        vec3 normal = normalize( ( viewMatrix * vec4( gNw, 0.0 ) ).xyz );
        vec3 nonPerturbedNormal = normal;
        if ( gSnow > 0.0 ) normal = snowWrap( normal, 0.14 * gSnow );
      `)
      .replace('#include <lights_fragment_end>', /* glsl */ `#include <lights_fragment_end>
        reflectedLight.directDiffuse *= gX.b;
        if ( gSnow > 0.0 ) snowLight( reflectedLight, gSnow, snowGlint( vCloudW, gNw, gFoot ) );`)
      .replace('#include <opaque_fragment>', `${WATER}\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `groundBaked${snowU.snowQ.value}`;
  return m;
}
