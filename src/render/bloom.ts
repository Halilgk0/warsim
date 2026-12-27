// Parlama ışığı (bloom; 2026-12-13). Yalnız Yüksek ve Ultra kalitede, ışık ayarı Sade ya da Tam iken (Ayarlar → Grafik → Işık
// efektleri; telefon ve tablette kapalı başlar). Tam'da ışık huzmeleri de bu yoldan geçer (shafts.ts). Video kaydında yok.
//
// Sahne ekrana değil, ekranla aynı boyda, yarım kayan noktalı ve ekran gibi 4 örnekli bir hedefe çizilir. Hedef three.js'e
// XR hedefi diye tanıtılır: malzemeler ton eşlemesini ve renk uzayını ekrandaki gibi kendileri yapar, gölgelendiriciler
// aynıdır (yeniden derleme yok, görüntü aynı). Işığın kaynağı:
//   - opak yüzeylerin ton eşlemesinden önceki fazlası (atmosphere.ts tonemapping_fragment: alfa = 1 + fazla, GLOW_FROM'dan
//     sonrası): metalin parlak noktası, deniz pırıltısı, güneş diski. Sis ve önündeki saydam yüzeyler (bulut, duman) fazlayı
//     karışımla kendiliğinden azaltır;
//   - toplanarak 1'i aşan saydam ışıklar (lamba; ekranda 1'de kırpılırdı);
//   - ışık kaynağı olan saydam katmanlar (ateş, patlama, iz mermisi): ışıklarının bir payını ikiz çizimle alfaya ekler (glowTwin;
//     gece daha çok).
// Kaynak yarım çözünürlükte süzülür (tek piksellik pırıltı kareden kareye yanıp sönmesin diye parlaklıkla ters ağırlık),
// 1/32'ye dek küçültülüp yeniden büyütülerek yayılır; ekrana yazılırken karanlık yere yumuşakça eklenir, beyaz yer değişmez.

import * as THREE from 'three';
import { SHAFT_PARS, Shafts, type CloudU } from './shafts';

/**
 * Küçültme basamakları: yarım çözünürlükten 1/32'ye (en geniş hale ekranın ~1/32'si; her basamak yarıya indiği için oran
 * çözünürlükten bağımsız). Çok küçük pencerede en küçük basamak 2 pikselin altına inmez.
 */
const LEVELS = 5;
/** Her büyük basamağın bir öncekine göre ağırlığı: yakın hale güçlü, geniş hale soluk. */
const SPREAD = 0.72;
/** Ekrana eklenen parlamanın gücü (basamak ağırlıklarının toplamına bölünür). */
const STRENGTH = 2.4;
/** Tek pikselin ağırlığını parlaklığıyla düşürme oranı (ateş böceği bastırma). */
const FIREFLY = 0.15;
/**
 * Işık kaynağı olan saydam katmanların (ateş, patlama, iz mermisi; glowTwin) ışığının parlamaya geçen payı, gündüz ve gece.
 * Bunlar eşiksiz ışır: ekranda soluk turuncu görünen ateş gerçekte çevresindeki her şeyden kat kat parlaktır. Gece göz
 * karanlığa alışmıştır, ışık kaynağının halesi büyür.
 */
const FX_DAY = 0.2;
const FX_NIGHT = 0.6;

/** İkizlerin ışık payı (her kare setFxNight ile; malzemeler ortak kullanır). */
const fxGlow: THREE.IUniform<number> = { value: FX_DAY };

/** Gecenin oranı (atmosphere.night: 0 gündüz, 1 gece): ışık kaynaklarının halesi buna göre. */
export function setFxNight(night: number): void {
  fxGlow.value = FX_DAY + (FX_NIGHT - FX_DAY) * night;
}

const VS = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = position.xy * 0.5 + 0.5;
    gl_Position = vec4( position.xy, 0.0, 1.0 );
  }
`;

/** Sahneden kaynak (yarım çözünürlük): 4 × 4 piksel, dört 2 × 2 öbek; öbekler parlaklıklarıyla ters orantılı ağırlıkla birleşir. */
const PREFILTER_FS = /* glsl */ `
  uniform sampler2D src;
  ivec2 lim;
  vec3 glowAt( ivec2 p ) {
    vec4 c = texelFetch( src, clamp( p, ivec2( 0 ), lim ), 0 );
    return max( c.rgb - 1.0, 0.0 ) + min( c.rgb, 1.0 ) * max( c.a - 1.0, 0.0 );
  }
  vec3 block( ivec2 p ) {
    return ( glowAt( p ) + glowAt( p + ivec2( 1, 0 ) ) + glowAt( p + ivec2( 0, 1 ) ) + glowAt( p + ivec2( 1, 1 ) ) ) * 0.25;
  }
  float weight( vec3 c ) {
    return 1.0 / ( 1.0 + ${FIREFLY.toFixed(2)} * dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ) );
  }
  void main() {
    lim = textureSize( src, 0 ) - 1;
    ivec2 p = ivec2( gl_FragCoord.xy ) * 2 - 1;
    vec3 a = block( p );
    vec3 b = block( p + ivec2( 2, 0 ) );
    vec3 c = block( p + ivec2( 0, 2 ) );
    vec3 d = block( p + ivec2( 2, 2 ) );
    float wa = weight( a ), wb = weight( b ), wc = weight( c ), wd = weight( d );
    gl_FragColor = vec4( ( a * wa + b * wb + c * wc + d * wd ) / ( wa + wb + wc + wd ), 1.0 );
  }
`;

/** Yarıya küçültme: ortası 4, çaprazları 1 (4 × 4 piksellik alan). */
const DOWN_FS = /* glsl */ `
  uniform sampler2D src;
  uniform vec2 texel;
  varying vec2 vUv;
  void main() {
    vec3 c = texture2D( src, vUv ).rgb * 4.0
      + texture2D( src, vUv - texel ).rgb + texture2D( src, vUv + texel ).rgb
      + texture2D( src, vUv + vec2( texel.x, -texel.y ) ).rgb + texture2D( src, vUv - vec2( texel.x, -texel.y ) ).rgb;
    gl_FragColor = vec4( c * 0.125, 1.0 );
  }
`;

/** Bir küçükten büyütüp ağırlığıyla üstüne ekleme (3 × 3 çadır süzgeci). */
const UP_FS = /* glsl */ `
  uniform sampler2D src;
  uniform vec2 texel;
  uniform float gain;
  varying vec2 vUv;
  void main() {
    vec3 c = texture2D( src, vUv ).rgb * 4.0
      + ( texture2D( src, vUv + vec2( texel.x, 0.0 ) ).rgb + texture2D( src, vUv - vec2( texel.x, 0.0 ) ).rgb
        + texture2D( src, vUv + vec2( 0.0, texel.y ) ).rgb + texture2D( src, vUv - vec2( 0.0, texel.y ) ).rgb ) * 2.0
      + texture2D( src, vUv + texel ).rgb + texture2D( src, vUv - texel ).rgb
      + texture2D( src, vUv + vec2( texel.x, -texel.y ) ).rgb + texture2D( src, vUv - vec2( texel.x, -texel.y ) ).rgb;
    gl_FragColor = vec4( c * ( 0.0625 * gain ), 1.0 );
  }
`;

/**
 * Ekrana: sahne (1'de kırpılır: ekrana çizilseydi de öyle olurdu) ve parlama. Parlama ekranın rengine yumuşak doyumla eklenir
 * (beyaz yer değişmez); doyum en parlak kanala göre: güçlü hale beyaza değil kendi rengine (ateşte turuncuya) doyar. 8 bitte
 * halenin basamaklanmaması için yalnız parlayan yerde ince gürültü.
 */
const COMPOSITE_FS = /* glsl */ `
  uniform sampler2D scene;
  uniform sampler2D glow;
  uniform float strength;
  varying vec2 vUv;
  #ifdef RAYS
    ${SHAFT_PARS}
  #endif
  void main() {
    vec3 base = min( texelFetch( scene, ivec2( gl_FragCoord.xy ), 0 ).rgb, 1.0 );
    #ifdef RAYS
      // Işık huzmesi doğrusal uzayda eklenir (ekran rengi ≈ karekök); aydınlık yer az değişir
      vec2 sh = shaftAt( vUv );
      float ray = max( sh.x, 0.0 );
      vec3 lin = base * base * ( 1.0 + rayDark * ( 0.5 * sh.y + max( min( sh.x, 0.0 ), -0.12 ) * 1.5 ) );
      base = sqrt( lin + rayColor * ray * ( 1.0 - lin ) );
    #endif
    vec3 g = texture2D( glow, vUv ).rgb * strength;
    float m = max( g.r, max( g.g, g.b ) );
    vec3 c = base + ( 1.0 - base ) * g * ( m > 1e-4 ? ( 1.0 - exp( -m ) ) / m : 1.0 );
    float n = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
    #ifdef RAYS
      c += ( n - 0.5 ) * ( 1.0 / 255.0 ) * step( 0.002, g.r + g.g + g.b + ray * rayColor.r );
    #else
      c += ( n - 0.5 ) * ( 1.0 / 255.0 ) * step( 0.004, g.r + g.g + g.b );
    #endif
    gl_FragColor = vec4( c, 1.0 );
  }
`;

/**
 * Toplamalı ama kendisi ışımayan malzeme (yere düşen ışık lekesi: ateşin yerdeki aydınlığı, lamba havuzu). Toplamalı karışım alfaya
 * da kaynak alfasının karesini ekler; parlama hedefinde alfa fazlası ışık sayıldığı için leke bütün dörtgeniyle ışırdı. Renk aynı
 * eklenir (kaynak alfasıyla), alfa olduğu gibi kalır.
 */
export function additiveNoGlow<M extends THREE.Material>(m: M): M {
  m.blending = THREE.CustomBlending;
  m.blendEquation = THREE.AddEquation;
  m.blendSrc = THREE.SrcAlphaFactor;
  m.blendDst = THREE.OneFactor;
  m.blendEquationAlpha = THREE.AddEquation;
  m.blendSrcAlpha = THREE.ZeroFactor;
  m.blendDstAlpha = THREE.OneFactor;
  return m;
}

type Shader = { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string };

/**
 * Parlama ikizinin malzemesi: saydam ışık katmanının (ateş, patlama parlaması, iz mermisi) gölgelendiricisini (patch) aynen
 * kullanır, rengi değiştirmez; ton eşlemesinden önceki ışığın bir payını (fxGlow, eşiksiz) kaplamasıyla alfaya yazar, sisin
 * içinde söner. Alfa toplanmaz, en büyüğü kalır: patlamada üst üste binen onlarca parçacık parlamayı katlayıp beyaz bir topa
 * çeviriyordu. Karışımı saydam çizimlerde yapılamazdı: aynı alfa hem rengin karışımını hem ışığı taşıyamaz.
 */
export function glowTwinMaterial(params: THREE.MeshBasicMaterialParameters, patch: (s: Shader) => void, key: string): THREE.MeshBasicMaterial {
  const m = new THREE.MeshBasicMaterial({ ...params, transparent: true, depthWrite: false, premultipliedAlpha: false });
  m.blending = THREE.CustomBlending;
  m.blendEquation = THREE.AddEquation;
  m.blendSrc = THREE.ZeroFactor;
  m.blendDst = THREE.OneFactor;
  m.blendEquationAlpha = THREE.MaxEquation;
  m.blendSrcAlpha = THREE.OneFactor;
  m.blendDstAlpha = THREE.OneFactor;
  m.onBeforeCompile = (s) => {
    patch(s);
    s.uniforms.fxGlow = fxGlow;
    s.fragmentShader = 'uniform float fxGlow;\n' + s.fragmentShader
      .replace(
        '#include <tonemapping_fragment>',
        `float bloomE = max( gl_FragColor.r, max( gl_FragColor.g, gl_FragColor.b ) ) * gl_FragColor.a * fxGlow;
        #include <tonemapping_fragment>`,
      )
      .replace(
        '#include <dithering_fragment>',
        `#include <dithering_fragment>
        #ifdef USE_FOG
          bloomE *= 1.0 - fogFactor;
        #endif
        gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 + bloomE );`,
      );
  };
  m.customProgramCacheKey = () => `${key}-parlama`;
  return m;
}

/**
 * Parlama ikizi: kaynağın örneklerini (geometri, konum ve renk tamponları ortak; yeniden yüklenmez) ikiz malzemeyle bir kez
 * daha çizen ağ. Kaynaktan hemen sonra çizilir; yalnız parlama açıkken görünür (sayısı ve görünürlüğü sahibi her karede verir).
 */
export function glowTwin(src: THREE.InstancedMesh, mat: THREE.Material): THREE.InstancedMesh {
  const t = new THREE.InstancedMesh(src.geometry, mat, src.instanceMatrix.count);
  t.instanceMatrix = src.instanceMatrix;
  t.instanceColor = src.instanceColor;
  t.count = 0;
  t.frustumCulled = false;
  t.visible = false;
  t.renderOrder = src.renderOrder + 0.5;
  return t;
}

function passMaterial(fragmentShader: string, uniforms: Record<string, THREE.IUniform>, blending: THREE.Blending = THREE.NoBlending): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, blending });
}

export class Bloom {
  /** Yarım kayan noktalı hedefe çizilebiliyor mu (EXT_color_buffer_float; yoksa ayar kilitli). */
  readonly supported: boolean;
  /** Işık huzmeleri (ışık ayarı Tam): sahnenin derinliği de çözülür, huzmeler birleştirmede eklenir. */
  readonly shafts: Shafts;
  air = false;
  private readonly compositeRays: THREE.ShaderMaterial;
  private target: THREE.WebGLRenderTarget | null = null;
  private mips: THREE.WebGLRenderTarget[] = [];
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.Camera();
  private readonly quad: THREE.Mesh;
  private readonly size = new THREE.Vector2();
  private readonly prefilter = passMaterial(PREFILTER_FS, { src: { value: null } });
  private readonly down = passMaterial(DOWN_FS, { src: { value: null }, texel: { value: new THREE.Vector2() } });
  private readonly up = passMaterial(UP_FS, { src: { value: null }, texel: { value: new THREE.Vector2() }, gain: { value: SPREAD } }, THREE.AdditiveBlending);
  private readonly composite = passMaterial(COMPOSITE_FS, { scene: { value: null }, glow: { value: null }, strength: { value: STRENGTH } });

  constructor(private readonly renderer: THREE.WebGLRenderer, clouds: CloudU) {
    this.supported = renderer.extensions.has('EXT_color_buffer_float');
    const logz = renderer.capabilities.logarithmicDepthBuffer;
    this.shafts = new Shafts(passMaterial, clouds, logz);
    this.compositeRays = passMaterial(COMPOSITE_FS, { ...this.composite.uniforms, ...this.shafts.out });
    this.compositeRays.defines = { RAYS: 1, ...(logz ? { LOGZ: 1 } : {}) };
    const geo = new THREE.BufferGeometry();
    // Ekranı kaplayan tek üçgen
    geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.quad = new THREE.Mesh(geo, this.composite);
    this.quad.frustumCulled = false;
    this.scene.add(this.quad);
  }

  /** Geçişlerin gölgelendiricilerini derlemeye başla (yükleme ekranında; ilk parlamalı kare beklemesin). */
  prepare(): void {
    for (const m of [this.prefilter, this.down, this.up, this.composite, ...(this.air ? [this.compositeRays, ...this.shafts.materials] : [])]) {
      this.quad.material = m;
      this.renderer.compile(this.scene, this.cam);
    }
  }

  /** Parlama açıkken hedefler var mı (kapatınca bırakılır). */
  get active(): boolean {
    return this.target !== null;
  }

  /** Sahneyi parlamayla çiz (kare başına bir kez; ana çizimin yerine). */
  render(scene: THREE.Scene, camera: THREE.Camera): void {
    const r = this.renderer;
    r.getDrawingBufferSize(this.size);
    const target = this.fit(Math.max(1, Math.floor(this.size.x)), Math.max(1, Math.floor(this.size.y)));
    r.setRenderTarget(target);
    r.render(scene, camera);
    // Kare bilgisi (tanı satırı: üçgen, çağrı) sahnenin çiziminden; geçişler üstüne eklenir
    const info = r.info;
    info.autoReset = false;
    const mips = this.mips;
    const n = mips.length;
    (this.prefilter.uniforms.src as THREE.IUniform<THREE.Texture>).value = target.texture;
    this.pass(this.prefilter, mips[0], true);
    const down = this.down.uniforms;
    for (let i = 1; i < n; i++) {
      down.src.value = mips[i - 1].texture;
      (down.texel.value as THREE.Vector2).set(1 / mips[i - 1].width, 1 / mips[i - 1].height);
      this.pass(this.down, mips[i], true);
    }
    const up = this.up.uniforms;
    for (let i = n - 2; i >= 0; i--) {
      up.src.value = mips[i + 1].texture;
      (up.texel.value as THREE.Vector2).set(1 / mips[i + 1].width, 1 / mips[i + 1].height);
      this.pass(this.up, mips[i], false);
    }
    this.composite.uniforms.scene.value = target.texture;
    this.composite.uniforms.glow.value = mips[0].texture;
    // Ağırlıklar 1, SPREAD, SPREAD², …: toplamına bölünür (basamak sayısı değişse de güç aynı)
    this.composite.uniforms.strength.value = (STRENGTH * (1 - SPREAD)) / (1 - SPREAD ** n);
    const rays = this.air && this.shafts.strength > 0;
    if (rays) this.shafts.draw((m, out, clear) => this.pass(m, out, clear), target.depthTexture!, target.width, target.height);
    this.pass(rays ? this.compositeRays : this.composite, null, true);
    info.autoReset = true;
  }

  /** Hedefleri bırak (parlama kapanınca; ekran kartı belleği). */
  release(): void {
    if (!this.target) return;
    this.shafts.release();
    this.target.depthTexture?.dispose();
    this.target.dispose();
    for (const m of this.mips) m.dispose();
    this.target = null;
    this.mips = [];
  }

  private pass(mat: THREE.ShaderMaterial, out: THREE.WebGLRenderTarget | null, clear: boolean): void {
    const r = this.renderer;
    this.quad.material = mat;
    r.setRenderTarget(out);
    const auto = r.autoClear;
    r.autoClear = clear;
    r.render(this.scene, this.cam);
    r.autoClear = auto;
  }

  /** Ekran boyunda sahne hedefi ve küçültme basamakları (boy değişince yeniden). */
  private fit(w: number, h: number): THREE.WebGLRenderTarget {
    // Derinlik dokusu yalnız huzmeler için: ayar değişince hedef baştan kurulur
    if (this.target && !!this.target.depthTexture !== this.air) this.release();
    let t = this.target;
    if (t && t.width === w && t.height === h) return t;
    if (!t) {
      t = new THREE.WebGLRenderTarget(w, h, {
        type: THREE.HalfFloatType,
        samples: Math.min(4, this.renderer.capabilities.maxSamples),
        depthBuffer: true,
        stencilBuffer: false,
        minFilter: THREE.NearestFilter,
        magFilter: THREE.NearestFilter,
        colorSpace: THREE.SRGBColorSpace,
        resolveDepthBuffer: this.air,
      });
      if (this.air) t.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
      // Malzemeler ekrana çizer gibi ton eşler ve sRGB'ye çevirir (three.js yalnız ekranda ve XR hedefinde yapar)
      (t as unknown as { isXRRenderTarget: boolean }).isXRRenderTarget = true;
      this.target = t;
    } else t.setSize(w, h);
    const short = Math.min(w, h);
    let n = LEVELS;
    while (n > 2 && short >> n < 2) n--;
    while (this.mips.length > n) this.mips.pop()!.dispose();
    while (this.mips.length < n) {
      this.mips.push(new THREE.WebGLRenderTarget(1, 1, {
        type: THREE.HalfFloatType, depthBuffer: false, stencilBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter,
      }));
    }
    let mw = w;
    let mh = h;
    for (const m of this.mips) {
      mw = Math.max(1, mw >> 1);
      mh = Math.max(1, mh >> 1);
      m.setSize(mw, mh);
    }
    return t;
  }
}
