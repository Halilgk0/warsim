// Zemin bir kez boyanır, sonra dokudan okunur (2026-12-13). Ayrıntılı zemini (groundPaint.ts) her karede her piksel için
// hesaplamak telefonda çok pahalıydı; onun yerine kameranın çevresinde iç içe kare dokulara boyanır:
//
// - Düzeyler: en kaba düzey bütün haritayı kaplar, her ince düzey onun yarısı kadar yeri iki kat keskin gösterir (en ince
//   ~0,8 m). Hepsi aynı boyda (N × N) tek dizi dokunun katmanları; bellek sabit, harita büyüklüğünden bağımsız.
// - Hangi düzey nereye gerekiyor: ekrandan seyrek ışınlar araziye atılır, her düzeyin göründüğü yerin dikdörtgeni bulunur
//   (survey; gölgelendiricinin düzey hesabıyla aynı formül). Yalnız o kadarı, küçük bir payla boyanır.
// - Doku sarmalıdır (dünya konumu → katman): kamera kayınca yalnız yeni giren şerit boyanır, eskisi yerinde kalır. Düzeyin
//   geçerli alanı hep bir dikdörtgendir (gBakeRect); gölgelendirici o noktada geçerli en ince uygun düzeyi okur, hazır
//   değilse bir kabası görünür (bulanık, hiç boş kalmaz), alan kenarında ikisi karışır (çizgi olmaz).
// - Kare başına boyanan piksel sınırlıdır (bütçe): kaba düzeyler önce. Yükleme ekranında ve video kaydında hepsi birden.
// - İki hedef birden: renk (rgb; a: suyun derinliği, kıyı çizgisi) ve yardımcı (rg yüzey normali, b güneş görünürlüğü:
//   dağ, orman ve çit gölgesi, a yakın doku payı). Işık, bulut gölgesi, su ve sis her karede gerçek zamanlı kalır.
// - Güneş yön değiştirdikçe gölgeler arka planda şerit şerit yenilenir. Yapı, yol ya da arazi değişince o alan yeniden boyanır.

import * as THREE from 'three';
import { GroundShadows } from './groundShadow';

/** En çok düzey sayısı (gölgelendiricideki dizinin boyu). */
export const BAKE_LEVELS = 11;
/** Boyanan alan bu kadar pikselin katlarında büyür (her karede birkaç piksellik şerit boyanmasın). */
const SNAP = 16;
/** Geçerli alanın kenarında okunmayan pay (piksel): sarmal dokunun öbür ucu süzgece karışmasın. */
const MARGIN = 2;
/** Güneş bu kadar dönünce (radyan) gölgeler yenilenir: alçak güneşte gölge hızlı kayar. */
const SUN_STEP = 0.06;
/** Tek çizimde verilecek iş (ms, ölçülen hıza göre): zayıf telefonun sürücüsü uzun süren işi çökmüş sayıp keser (glGuard.ts). */
const CHUNK_MS = 80;
/** Bu hızın altındaki (piksel / ms) ekran kartı zayıf sayılır: ölçüm geçişi yapılmaz, parçalardan bulunan hız kullanılır. */
export const SLOW_RATE = 4000;
/** Ekrana atılan ışınlar: sütun ve sıra. */
const COLS = 9;
const ROWS = 12;

export const bakeU = {
  gBakeCol: { value: null as THREE.Texture | null },
  gBakeAux: { value: null as THREE.Texture | null },
  /** Düzey başına geçerli alan: ortası (xz) ve yarı boyu (xz), metre. */
  gBakeRect: { value: Array.from({ length: BAKE_LEVELS }, () => new THREE.Vector4(0, 0, -1, -1)) },
  /** x: en ince düzeyin pikseli (m), y: 1 / (N × x), z: en kaba düzeyin sırası, w: haritanın yarı boyu (m). */
  gBakeP: { value: new THREE.Vector4(1, 1, 0, 1) },
  /**
   * x: yatık bakışta en çok örnek sayısı, y: düzey payı (büyüdükçe bulanık ve ucuz) − log2(en ince düzeyin pikseli), z: alan
   * kenarındaki karışım (piksel), w: boyalı zemin açık (1) ya da çöl haritası (0).
   */
  gBakeQ: { value: new THREE.Vector4(1, 0.5, 96, 0) },
  /** İki düzeyin karışmaya başladığı yer (0..1): büyüdükçe daha az pikselde iki düzey birden okunur. */
  gBakeMix: { value: 0.4 },
};

/**
 * Gölgelendiricide okuma: dx, dy dünya konumunun (xz) piksel başına değişimi. c renk + derinlik kodu, x normal + güneş + doku
 * payı, f pikselin yerdeki izi (m).
 */
export const BAKE_GLSL = /* glsl */ `
  uniform highp sampler2DArray gBakeCol;
  uniform highp sampler2DArray gBakeAux;
  uniform vec4 gBakeRect[ ${BAKE_LEVELS} ];
  uniform vec4 gBakeP;
  uniform vec4 gBakeQ;
  uniform float gBakeMix;
  float gBakeIn( int l, vec2 wp ) {
    vec2 q = gBakeRect[ l ].zw - abs( wp - gBakeRect[ l ].xy );
    return min( q.x, q.y );
  }
  void gBakeRead( vec2 wp, vec2 dx, vec2 dy, out vec4 c, out vec4 x, out float f ) {
    float a2 = dot( dx, dx );
    float b2 = dot( dy, dy );
    float M2 = max( a2, b2 );
    float m2 = max( min( a2, b2 ), 1e-6 );
    // Yatık bakışta piksel yerde uzun bir şerittir: o yönde birkaç örnek alınır. f = ( M / T )^0,6 · m^0,4 (groundBake.ts foot
    // ile aynı formül; M, m izin uzun ve kısa kenarı, T örnek sayısı), karelerin logaritmasından
    float T2 = clamp( M2 / m2, 1.0, gBakeQ.x * gBakeQ.x );
    float lf = 0.3 * log2( M2 / T2 ) + 0.2 * log2( m2 );
    f = exp2( lf );
    float lod = clamp( lf + gBakeQ.y, 0.0, gBakeP.z );
    int top = int( gBakeP.z );
    int a = int( lod );
    float k = smoothstep( gBakeMix, 1.0, lod - float( a ) );
    for ( int i = 0; i < ${BAKE_LEVELS}; i ++ ) {
      if ( a >= top ) { a = top; k = 0.0; break; }
      float e = gBakeIn( a, wp );
      if ( e > 0.0 ) {
        // Alanın kenarına yaklaşınca bir kabasına karışır (düzey sınırında çizgi olmasın)
        k = max( k, 1.0 - smoothstep( 0.0, gBakeQ.z * gBakeP.x * exp2( float( a ) ), e ) );
        break;
      }
      a ++;
      k = 0.0;
    }
    float ka = gBakeP.y * exp2( - float( a ) );
    int n = gBakeQ.x > 1.5 ? int( ceil( sqrt( T2 ) - 0.35 ) ) : 1;
    vec2 ax = a2 > b2 ? dx : dy;
    c = vec4( 0.0 );
    x = vec4( 0.0 );
    for ( int i = 0; i < 4; i ++ ) {
      if ( i >= n ) break;
      vec3 p = vec3( ( n > 1 ? wp + ax * ( ( float( i ) + 0.5 ) / float( n ) - 0.5 ) : wp ) * ka, float( a ) );
      c += textureLod( gBakeCol, p, 0.0 );
      x += textureLod( gBakeAux, p, 0.0 );
    }
    if ( n > 1 ) {
      c /= float( n );
      x /= float( n );
    }
    if ( k > 0.004 ) {
      // Bir kaba düzey iki kat geniştir: yarısı kadar örnek yeter
      int b = min( a + 1, top );
      for ( int i = 0; i < ${BAKE_LEVELS}; i ++ ) {
        if ( b >= top || gBakeIn( b, wp ) > 0.0 ) break;
        b ++;
      }
      float kb = gBakeP.y * exp2( - float( b ) );
      if ( n > 1 ) {
        vec3 p = vec3( ( wp - ax * 0.25 ) * kb, float( b ) );
        vec3 q = vec3( ( wp + ax * 0.25 ) * kb, float( b ) );
        c = mix( c, ( textureLod( gBakeCol, p, 0.0 ) + textureLod( gBakeCol, q, 0.0 ) ) * 0.5, k );
        x = mix( x, ( textureLod( gBakeAux, p, 0.0 ) + textureLod( gBakeAux, q, 0.0 ) ) * 0.5, k );
      } else {
        vec3 p = vec3( wp * kb, float( b ) );
        c = mix( c, textureLod( gBakeCol, p, 0.0 ), k );
        x = mix( x, textureLod( gBakeAux, p, 0.0 ), k );
      }
    }
  }
  /** Derinlik kodu → metre (su artı, kara eksi): kıyıda ~5 cm duyarlı, derinde kaba. */
  float gBakeDepth( float a ) {
    float s = a * 2.0 - 1.0;
    return 6.0 * s / max( 1.0 - abs( s ), 0.004 );
  }
`;

/**
 * Yalnız güneş görünürlüğü (yapıların yere yatan zeminleri ve yollar): altındaki boyalı zeminin gölgesi. dw dünya konumunun
 * (xz) piksel başına değişimi (fwidth; dallanmanın dışında hesaplanmalı).
 */
export const BAKE_SUN_GLSL = /* glsl */ `
  uniform highp sampler2DArray gBakeAux;
  uniform vec4 gBakeRect[ ${BAKE_LEVELS} ];
  uniform vec4 gBakeP;
  uniform vec4 gBakeQ;
  float gBakeSun( vec2 wp, vec2 dw ) {
    if ( gBakeQ.w < 0.5 ) return 1.0;
    int top = int( gBakeP.z );
    int a = int( clamp( log2( max( dw.x, dw.y ) ) + gBakeQ.y, 0.0, gBakeP.z ) );
    for ( int i = 0; i < ${BAKE_LEVELS}; i ++ ) {
      if ( a >= top ) { a = top; break; }
      vec2 q = gBakeRect[ a ].zw - abs( wp - gBakeRect[ a ].xy );
      if ( min( q.x, q.y ) > 0.0 ) break;
      a ++;
    }
    return textureLod( gBakeAux, vec3( wp * gBakeP.y * exp2( - float( a ) ), float( a ) ), 0.0 ).b;
  }
`;

/** Boyayıcı: malzeme (iki çıkışlı) ve güneş, düzey bilgisi için değerler. */
export interface GroundPainter {
  material: THREE.ShaderMaterial;
  uniforms: {
    /** Dokunun (0,0) pikselinin dünya piksel sırası. */
    gBase: { value: THREE.Vector2 };
    /** Düzeyin pikseli (m). */
    gTexel: { value: number };
    gSun: { value: THREE.Vector3 };
  };
  /**
   * Boyanacak dikdörtgen (m) ve pikseli: boyayıcı o yere özgü girdilerini hazırlar (yapı açıklıkları). false: oraya düşen
   * girdi sığmadı, dikdörtgen bölünerek boyanır.
   */
  area?(x0: number, z0: number, x1: number, z1: number, texel: number): boolean;
}

/** Zeminin biçimi: hangi düzeyin nerede göründüğünü bulmak için. */
export interface GroundShape {
  /** Yükseklik (m, deniz 0). */
  at(x: number, z: number): number;
  /** Haritanın en yüksek noktası (m). */
  top: number;
}

/** Boyut ve netlik (kaliteye göre). */
export interface BakeQuality {
  /** Doku kenarı (piksel). */
  n: number;
  /** İstenen en ince piksel (m). */
  finest: number;
  taps: number;
  bias: number;
  /** Düzeylerin karışmaya başladığı yer (bakeU.gBakeMix). */
  mix: number;
}

interface Rect {
  x0: number;
  z0: number;
  x1: number;
  z1: number;
}

interface Level {
  /** Piksel boyu (m). */
  t: number;
  rt: THREE.WebGLRenderTarget;
  /** Geçerli alan (dünya piksel sıraları, üst sınır hariç). */
  x0: number;
  z0: number;
  x1: number;
  z1: number;
  /** Yeniden boyanacak yerler (yapı, yol, arazi değişikliği). */
  dirty: [number, number, number, number][];
  /** Boyandığı güneş yönü ve yenileme imleci (yenilenmiyorsa -1). */
  sun: THREE.Vector3;
  cursor: number;
  /** Ekranda göründüğü yer (m): dikdörtgen, ağırlıklı orta; w 0 ise görünmüyor. */
  need: Rect & { sx: number; sz: number; w: number };
  /** Boyanması istenen yer (piksel sırası). */
  goal: Rect;
}

const mod = (a: number, n: number) => ((a % n) + n) % n;
const _t = new THREE.Vector3();

export class GroundBake {
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private readonly quad: THREE.Mesh;
  private levels: Level[] = [];
  private col: THREE.WebGLArrayRenderTarget | null = null;
  private aux: THREE.WebGLArrayRenderTarget | null = null;
  private fbos: WebGLFramebuffer[] = [];
  private painter: GroundPainter | null = null;
  private q: BakeQuality = { n: 0, finest: 1, taps: 1, bias: 0.5, mix: 0.4 };
  private mapSize = 0;
  /** Son ışın atışındaki bakış (kamera kıpırdamadıysa yeniden atılmaz). */
  private readonly look = new Float64Array(12);
  private stale = true;
  /** Bir sütunun isabetleri: konum, uzaklık, düzey. */
  private readonly hit = new Float64Array((ROWS + 1) * 4);
  /** Yapı gölgeleri: boyanan her dikdörtgenin üstüne işlenir. */
  readonly shadows = new GroundShadows();
  /** Boyanan piksel sayısı (ölçüm). */
  painted = 0;
  /** Boyama hızı (piksel / ms, measure); 0: daha ölçülmedi. */
  rate = 0;
  /** Kare sayacı: kamera kayarken ışınlar iki karede bir atılır. */
  private tick = 0;
  /** Görünen her yer istenen düzeyde boyalı mı (ölçüm, kayıt kipi). */
  ready = false;

  constructor(private readonly renderer: THREE.WebGLRenderer) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    this.quad = new THREE.Mesh(g);
    this.quad.frustumCulled = false;
    this.scene.add(this.quad);
    this.scene.matrixWorldAutoUpdate = false;
    // Telefon arka plana atılınca ekran kartı bağlamı kaybolabilir: boyananlar gider, baştan boyanır
    renderer.domElement.addEventListener('webglcontextrestored', () => this.drop(true));
  }

  /** Harita ve kalite. Doku boyu ve harita aynı kaldıysa boyananlar geçerli kalır. */
  configure(painter: GroundPainter, mapSize: number, q: BakeQuality): void {
    this.painter = painter;
    this.quad.material = painter.material;
    bakeU.gBakeQ.value.set(q.taps, q.bias - Math.log2(this.levels[0]?.t ?? 1), Math.round(q.n * 0.09), 1);
    bakeU.gBakeMix.value = q.mix;
    this.stale = true;
    const same = this.col && this.q.n === q.n && this.mapSize === mapSize && this.q.finest === q.finest;
    this.q = { ...q };
    this.mapSize = mapSize;
    if (!same) this.drop();
  }

  /**
   * Dokuları bırak (harita büyüklüğü, kalite ya da bağlam değişti); sonraki karede yeniden kurulur. lost: bağlam yeniden kuruldu,
   * eski çerçeve ve dokular eski bağlamla gitti (silmeye çalışmak konsola WebGL uyarısı yazıyordu).
   */
  drop(lost = false): void {
    if (!lost) {
      const gl = this.renderer.getContext();
      for (const f of this.fbos) gl.deleteFramebuffer(f);
      this.col?.dispose();
      this.aux?.dispose();
    }
    this.fbos = [];
    this.col = this.aux = null;
    this.levels = [];
    this.stale = true;
    for (const r of bakeU.gBakeRect.value) r.set(0, 0, -1, -1);
  }

  /** Boyalı zemin bu haritada yok (çöl): dokular ve gölgeler bırakılır. */
  off(): void {
    this.drop();
    this.shadows.clear();
    bakeU.gBakeQ.value.w = 0;
  }

  /** Boyananların hepsi eskidi (harita değişti). */
  invalidate(): void {
    for (const l of this.levels) this.clear(l);
    this.stale = true;
    this.rects();
  }

  private clear(l: Level): void {
    l.x1 = l.x0;
    l.z1 = l.z0;
    l.dirty.length = 0;
    l.cursor = -1;
  }

  /** Dünya dikdörtgeni değişti (yapı, yol, arazi): o yer yeniden boyanır. */
  touch(x0: number, z0: number, x1: number, z1: number): void {
    for (const l of this.levels) {
      const a = Math.max(l.x0, Math.floor(x0 / l.t) - 1);
      const b = Math.max(l.z0, Math.floor(z0 / l.t) - 1);
      const c = Math.min(l.x1, Math.ceil(x1 / l.t) + 1);
      const d = Math.min(l.z1, Math.ceil(z1 / l.t) + 1);
      if (c > a && d > b) l.dirty.push([a, b, c, d]);
    }
  }

  /** Yeni gelen yapının gölgesi: boyalı yerlerin üstüne işlenir (groundShadow.ts sync; kare çiziminden önce). */
  stamp(x0: number, z0: number, x1: number, z1: number): void {
    const { renderer } = this;
    const auto = renderer.autoClear;
    renderer.autoClear = false;
    this.levels.forEach((l, k) => {
      const a = Math.max(l.x0, Math.floor(x0 / l.t) - 1);
      const b = Math.max(l.z0, Math.floor(z0 / l.t) - 1);
      const c = Math.min(l.x1, Math.ceil(x1 / l.t) + 1);
      const d = Math.min(l.z1, Math.ceil(z1 / l.t) + 1);
      if (c > a && d > b) this.paint(k, a, b, c, d, true);
    });
    renderer.setRenderTarget(null);
    renderer.autoClear = auto;
  }

  private build(): void {
    const { mapSize, renderer } = this;
    const { n, finest } = this.q;
    const top = mapSize / (n - 12);
    const count = Math.min(BAKE_LEVELS, 1 + Math.max(1, Math.ceil(Math.log2(top / finest) - 0.02)));
    const make = (srgb: boolean) => {
      const rt = new THREE.WebGLArrayRenderTarget(n, n, count, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false });
      rt.texture.format = THREE.RGBAFormat;
      rt.texture.type = THREE.UnsignedByteType;
      rt.texture.minFilter = rt.texture.magFilter = THREE.LinearFilter;
      rt.texture.wrapS = rt.texture.wrapT = THREE.RepeatWrapping;
      // Renk sRGB saklanır (koyu tonlarda bant olmasın); kart yazarken ve okurken kendisi çevirir
      rt.texture.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      renderer.initRenderTarget(rt);
      return rt;
    };
    this.col = make(true);
    this.aux = make(false);
    const gl = renderer.getContext() as WebGL2RenderingContext;
    const tex = (t: THREE.Texture) => (renderer.properties.get(t) as { __webglTexture: WebGLTexture }).__webglTexture;
    for (let k = 0; k < count; k++) {
      const fbo = gl.createFramebuffer()!;
      renderer.state.bindFramebuffer(gl.FRAMEBUFFER, fbo);
      gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, tex(this.col.texture), 0, k);
      gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, tex(this.aux.texture), 0, k);
      gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]);
      this.fbos.push(fbo);
      // three.js kendi çerçeve tamponu yerine bunu bağlar: iki katmana birden yazılır
      const rt = new THREE.WebGLRenderTarget(n, n, { depthBuffer: false, stencilBuffer: false });
      rt.scissorTest = true;
      (renderer as unknown as { setRenderTargetFramebuffer(rt: THREE.WebGLRenderTarget, f: WebGLFramebuffer): void }).setRenderTargetFramebuffer(rt, fbo);
      this.levels.push({
        t: top / 2 ** (count - 1 - k), rt, x0: 0, z0: 0, x1: 0, z1: 0, dirty: [], sun: new THREE.Vector3(0, 1, 0), cursor: -1,
        need: { x0: 0, z0: 0, x1: 0, z1: 0, sx: 0, sz: 0, w: 0 }, goal: { x0: 0, z0: 0, x1: 0, z1: 0 },
      });
    }
    renderer.state.bindFramebuffer(gl.FRAMEBUFFER, null);
    bakeU.gBakeCol.value = this.col.texture;
    bakeU.gBakeAux.value = this.aux.texture;
    bakeU.gBakeP.value.set(this.levels[0].t, 1 / (n * this.levels[0].t), count - 1, mapSize / 2);
    bakeU.gBakeQ.value.y = this.q.bias - Math.log2(this.levels[0].t);
    this.stale = true;
    this.rects();
  }

  /** Geçerli alanları gölgelendiriciye yaz. */
  private rects(): void {
    this.levels.forEach((l, k) => {
      const w = (l.x1 - l.x0) / 2 - MARGIN;
      const h = (l.z1 - l.z0) / 2 - MARGIN;
      bakeU.gBakeRect.value[k].set(((l.x0 + l.x1) / 2) * l.t, ((l.z0 + l.z1) / 2) * l.t, w * l.t, h * l.t);
    });
  }

  /** Dikdörtgeni boya (dünya piksel sıraları); sarmal dokuda en çok dört parça. */
  private paint(k: number, x0: number, z0: number, x1: number, z1: number, onlyShadow = false): void {
    const { renderer } = this;
    const n = this.q.n;
    const l = this.levels[k];
    const wide = x1 - x0 >= z1 - z0;
    if (!onlyShadow && this.painter!.area?.(x0 * l.t, z0 * l.t, x1 * l.t, z1 * l.t, l.t) === false && (wide ? x1 - x0 : z1 - z0) > 32) {
      const m = wide ? (x0 + x1) >> 1 : (z0 + z1) >> 1;
      this.paint(k, x0, z0, wide ? m : x1, wide ? z1 : m);
      this.paint(k, wide ? m : x0, wide ? z0 : m, x1, z1);
      return;
    }
    const u = this.painter!.uniforms;
    u.gTexel.value = l.t;
    u.gSun.value.copy(l.sun);
    for (let z = z0; z < z1;) {
      const tz = mod(z, n);
      const hz = Math.min(z1 - z, n - tz);
      for (let x = x0; x < x1;) {
        const tx = mod(x, n);
        const wx = Math.min(x1 - x, n - tx);
        u.gBase.value.set(x - tx, z - tz);
        l.rt.viewport.set(0, 0, n, n);
        l.rt.scissor.set(tx, tz, wx, hz);
        renderer.setRenderTarget(l.rt);
        if (!onlyShadow) {
          renderer.render(this.scene, this.cam);
          this.painted += wx * hz;
        }
        this.shadows.draw(renderer, this.cam, x * l.t, z * l.t, (x + wx) * l.t, (z + hz) * l.t, u.gBase.value, l.t, n, l.sun);
        x += wx;
      }
      z += hz;
    }
  }

  /** Boyayıcının gölgelendiricisi arka planda derlensin (yükleme ekranı). */
  async compile(): Promise<void> {
    if (!this.painter) return;
    if (!this.col) this.build();
    const r = this.renderer;
    // Program çıkış hedefine göre seçilir: derlerken de aynı hedef bağlı olmalı
    r.setRenderTarget(this.levels[0].rt);
    const p = [r.compileAsync(this.scene, this.cam), r.compileAsync(this.shadows.root, this.cam)];
    r.setRenderTarget(null);
    await Promise.all(p);
  }

  /**
   * Ekran kartının boyama hızı (yükleme ekranında, her şey bir kez boyandıktan sonra): en kaba düzeyin bir bölümü yeniden
   * boyanır, bitmesi tek piksel okuyarak beklenir. Boyanan aynı zemin: görüntü değişmez.
   */
  measure(): void {
    const k = this.levels.length - 1;
    const l = this.levels[k];
    if (!this.painter || !l || l.x1 - l.x0 < 512 || l.z1 - l.z0 < 512) return;
    if (this.rate && this.rate < SLOW_RATE) return;
    const r = this.renderer;
    const gl = r.getContext() as WebGL2RenderingContext;
    const one = new Uint8Array(4);
    const wait = (): number => {
      r.state.bindFramebuffer(gl.FRAMEBUFFER, this.fbos[k]);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, one);
      return performance.now();
    };
    const auto = r.autoClear;
    r.autoClear = false;
    const x = Math.round((l.x0 + l.x1) / 2) - 256;
    const z = Math.round((l.z0 + l.z1) / 2) - 256;
    // İlk çizim sürücünün bekleyen işini de taşır: sayılmaz
    this.paint(k, x, z, x + 64, z + 64);
    // Boş gidiş dönüşün süresi (sıradaki başka işe denk gelmesin: üçün en kısası)
    let idle = Infinity;
    for (let i = 0, t = wait(); i < 3; i++) {
      const u = wait();
      idle = Math.min(idle, u - t);
      t = u;
    }
    const time = (times: number): number => {
      const t = performance.now();
      for (let i = 0; i < times; i++) this.paint(k, x, z, x + 512, z + 512);
      return Math.max(0.2, wait() - t - idle);
    };
    let px = 262144;
    let ms = time(1);
    // Hızlı kartta tek geçiş saatin duyarlığına yakın sürer: sekiz geçişle yeniden
    if (ms < 3) {
      ms = time(8);
      px *= 8;
    }
    r.setRenderTarget(null);
    r.autoClear = auto;
    this.rate = Math.max(this.rate, px / ms);
  }

  /** Işının araziye değdiği uzaklık (m); değmiyorsa -1. Boşluğun büyüklüğüne göre adımlar. */
  private cast(g: GroundShape, ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, max: number): number {
    let t = 0;
    if (oy > g.top) {
      if (dy >= -1e-4) return -1;
      t = (g.top - oy) / dy;
    }
    for (let i = 0; i < 48 && t < max; i++) {
      const c = oy + dy * t - g.at(ox + dx * t, oz + dz * t);
      if (c <= 0.5 + t * 0.001) return Math.max(t, 1);
      t += Math.max(c * 0.9, t * 0.015 + 6);
    }
    return -1;
  }

  /**
   * Hangi düzey yerin neresinde görünüyor: ekranın sütunları boyunca ışın atılır, komşu isabetlerin arası düzeylere bölünür.
   * Düzey hesabı gölgelendiricininkiyle aynıdır (BAKE_GLSL).
   */
  private survey(camera: THREE.PerspectiveCamera, g: GroundShape, height: number): void {
    const e = camera.matrixWorld.elements;
    const tan = Math.tan((camera.fov * Math.PI) / 360);
    const look = this.look;
    let moved = this.stale;
    const scale = Math.max(1, e[13]);
    const now = [e[0], e[1], e[2], e[4], e[5], e[6], e[12] / scale, e[13] / scale, e[14] / scale, tan, camera.aspect, height / 1000];
    for (let i = 0; i < 12; i++) if (Math.abs(now[i] - look[i]) > 0.0015) moved = true;
    if (!moved) return;
    this.stale = false;
    for (let i = 0; i < 12; i++) look[i] = now[i];
    const { levels, hit } = this;
    const L = levels.length;
    const half = this.mapSize / 2;
    const px = (2 * tan) / Math.max(1, height);
    const { taps, bias } = this.q;
    const t0 = levels[0].t;
    for (const l of levels) {
      const n = l.need;
      n.x0 = n.z0 = 1e9;
      n.x1 = n.z1 = -1e9;
      n.sx = n.sz = n.w = 0;
    }
    const ox = e[12];
    const oy = e[13];
    const oz = e[14];
    // Ufkun ekrandaki yeri: sıralar oraya doğru sıklaşır (uzakta düzeyler hızla kabalaşır)
    const fy = -e[9];
    const uy = e[5];
    const horizon = uy > 0.05 ? -fy / (uy * tan) : 1;
    const hiY = Math.min(1, horizon - 0.004);
    for (let c = 0; c < COLS; c++) {
      const nx = ((c / (COLS - 1)) * 2 - 1) * tan * camera.aspect;
      let m = 0;
      for (let r = 0; r < ROWS; r++) {
        const u = 1 - (1 - r / (ROWS - 1)) ** 1.7;
        const ny = (-1 + (hiY + 1) * u) * tan;
        // Işın (boyu 1 değil: derinliği 1): ileri + sağ · nx + yukarı · ny
        const vx = -e[8] + e[0] * nx + e[4] * ny;
        const vy = -e[9] + e[1] * nx + e[5] * ny;
        const vz = -e[10] + e[2] * nx + e[6] * ny;
        const len = Math.hypot(vx, vy, vz);
        const d = this.cast(g, ox, oy, oz, vx / len, vy / len, vz / len, this.mapSize * 1.5);
        if (d < 0) {
          // Son isabetin ötesi: ufka dek uzanıyor say
          if (m > 0) {
            const q = (m - 1) * 4;
            const f = Math.hypot(vx, vz);
            const far = hit[q + 2] * 3;
            hit[m * 4] = ox + (vx / f) * far;
            hit[m * 4 + 1] = oz + (vz / f) * far;
            hit[m * 4 + 2] = far;
            hit[m * 4 + 3] = hit[q + 3] + 3;
            m++;
          }
          break;
        }
        const x = ox + (vx / len) * d;
        const z = oz + (vz / len) * d;
        // Yüzey normali ve pikselin yerdeki izi (dFdx, dFdy'nin karşılığı)
        const s = 40 + d * 0.01;
        const hx = (g.at(x + s, z) - g.at(x - s, z)) / (2 * s);
        const hz = (g.at(x, z + s) - g.at(x, z - s)) / (2 * s);
        const vn = -hx * vx + vy - hz * vz;
        const inv = 1 / Math.min(vn, -0.02 * len);
        const k = (px * d) / len;
        const rn = (-hx * e[0] + e[1] - hz * e[2]) * inv;
        const un = (-hx * e[4] + e[5] - hz * e[6]) * inv;
        const a = Math.hypot(e[0] - vx * rn, e[2] - vz * rn) * k;
        const b = Math.hypot(e[4] - vx * un, e[6] - vz * un) * k;
        const M = Math.max(a, b);
        const mi = Math.max(Math.min(a, b), 1e-3);
        const T = Math.min(taps, Math.max(1, M / mi));
        hit[m * 4] = x;
        hit[m * 4 + 1] = z;
        hit[m * 4 + 2] = d;
        hit[m * 4 + 3] = Math.log2(((M / T) ** 0.6 * mi ** 0.4) / t0) + bias;
        m++;
      }
      for (let i = 1; i < m; i++) this.span((i - 1) * 4, i * 4, L, half);
      if (m === 1) this.span(0, 0, L, half);
    }
  }

  /** İki komşu isabetin arasında görünen düzeylerin dikdörtgenlerini büyüt. */
  private span(a: number, b: number, L: number, half: number): void {
    const { hit, levels } = this;
    const la = Math.min(L - 1, Math.max(0, hit[a + 3]));
    const lb = Math.min(L - 1, Math.max(0, hit[b + 3]));
    const lo = Math.min(la, lb);
    const hi = Math.max(la, lb);
    const da = hit[a + 2];
    const db = hit[b + 2];
    for (let k = Math.max(0, Math.ceil(lo - 1.15)); k <= Math.min(L - 1, Math.floor(hi + 0.62)); k++) {
      // Düzey k şu aralıkta okunur: altındaki düzeyden karışmaya başladığı yerden kendisinin bittiği yere (küçük payla)
      const k0 = k - 0.62;
      const k1 = k + 1.15;
      let s0 = 0;
      let s1 = 1;
      if (hi - lo > 1e-6) {
        const f0 = (k0 - la) / (lb - la);
        const f1 = (k1 - la) / (lb - la);
        s0 = Math.min(1, Math.max(0, Math.min(f0, f1)));
        s1 = Math.min(1, Math.max(0, Math.max(f0, f1)));
        if (s1 <= s0) continue;
      }
      const n = levels[k].need;
      const sharp = 1 - Math.min(1, Math.abs((la + (lb - la) * (s0 + s1) * 0.5) - k - 0.1));
      for (let j = 0; j < 3; j++) {
        const f = j === 0 ? s0 : j === 1 ? s1 : (s0 + s1) / 2;
        // Düzey uzaklığın logaritmasıyla değişir
        const d = da * Math.pow(db / da, f);
        const u = Math.abs(db - da) > 1 ? (d - da) / (db - da) : f;
        const x = Math.min(half, Math.max(-half, hit[a] + (hit[b] - hit[a]) * u));
        const z = Math.min(half, Math.max(-half, hit[a + 1] + (hit[b + 1] - hit[a + 1]) * u));
        if (x < n.x0) n.x0 = x;
        if (x > n.x1) n.x1 = x;
        if (z < n.z0) n.z0 = z;
        if (z > n.z1) n.z1 = z;
        if (j === 2) {
          const w = (s1 - s0) * (0.05 + sharp);
          n.sx += x * w;
          n.sz += z * w;
          n.w += w;
        }
      }
    }
  }

  /** Düzeyin boyanacak yeri (piksel sırası): görünen dikdörtgen + pad (piksel), en çok N × N. Görünmüyorsa false. */
  private aim(k: number, pad: number): boolean {
    const l = this.levels[k];
    const n = this.q.n;
    const g = l.goal;
    const limit = Math.ceil(this.mapSize / 2 / l.t) + 8;
    if (k === this.levels.length - 1) {
      // En kaba düzey haritanın tamamı: yerinden oynamaz
      g.x0 = g.z0 = -n / 2;
      g.x1 = g.z1 = n / 2;
      return true;
    }
    const d = l.need;
    if (!d.w) return false;
    const axis = (lo: number, hi: number, mid: number): [number, number] => {
      let a = Math.max(-limit, Math.floor((lo / l.t - 4) / SNAP) * SNAP);
      let b = Math.min(limit, Math.ceil((hi / l.t + 4) / SNAP) * SNAP);
      // Pay yalnız dokuda boş yer kadar: sığmayınca pencere paya göre kaymasın (her kare ileri geri boyanıyordu)
      const p = Math.floor(Math.max(0, Math.min(pad, (n - (b - a)) / 2)) / SNAP) * SNAP;
      a = Math.max(a - p, -limit);
      b = Math.min(b + p, limit);
      if (b - a > n) {
        // Sığmıyor: ortası, görünen yerin ağırlıklı ortasına yakın
        const c = Math.round(mid / l.t / SNAP) * SNAP;
        const q = Math.min(b - n, Math.max(a, c - n / 2));
        a = q;
        b = q + n;
      }
      return [a, b];
    };
    [g.x0, g.x1] = axis(d.x0, d.x1, d.sx / d.w);
    [g.z0, g.z1] = axis(d.z0, d.z1, d.sz / d.w);
    return g.x1 > g.x0 && g.z1 > g.z0;
  }

  /**
   * Her kare (çizimden hemen önce): görünen düzeyleri bul, bütçe kadar boya. camera güncel olmalı; height çizim yüksekliği
   * (piksel); budget kare başına piksel (Infinity: hepsi, yükleme ekranı ve video kaydı).
   */
  update(camera: THREE.PerspectiveCamera, ground: GroundShape, height: number, sun: THREE.Vector3, budget: number): void {
    if (!this.painter) return;
    if (!this.col) this.build();
    const { levels } = this;
    const L = levels.length;
    const n = this.q.n;
    const r = this.renderer;
    if (this.stale || budget === Infinity || (this.tick++ & 1) === 0) this.survey(camera, ground, height);
    const auto = r.autoClear;
    r.autoClear = false;
    let left = budget;
    this.ready = true;
    // Önce değişen yerler (yeni yapı hemen görünsün); görünmeyen düzey gerekince baştan boyanır
    for (let k = L - 1; k >= 0; k--) {
      const l = levels[k];
      if (!l.dirty.length) continue;
      if (k < L - 1 && !l.need.w) {
        this.clear(l);
        continue;
      }
      while (l.dirty.length && left > 0) {
        const [a, b, c, d] = l.dirty.pop()!;
        const x0 = Math.max(a, l.x0);
        const x1 = Math.min(c, l.x1);
        const z0 = Math.max(b, l.z0);
        const z1 = Math.min(d, l.z1);
        if (x1 <= x0 || z1 <= z0) continue;
        const rows = Math.max(16, Math.min(z1 - z0, Math.floor(left / (x1 - x0))));
        const zm = Math.min(z1, z0 + rows);
        this.paint(k, x0, z0, x1, zm);
        left -= (x1 - x0) * (zm - z0);
        if (zm < z1) l.dirty.push([x0, zm, x1, z1]);
      }
    }
    // Görünen yerler, kabadan inceye. En kaba düzey (haritanın tamamı) boşsa bütçeye bakılmaz: kalite değişince zemin bir an kara
    // görünmesin. Yine de ekran kartına parça parça gider; hız daha ölçülmediyse (yükleme ekranı) bütçe kadar
    for (let k = L - 1; k >= 0; k--) {
      if (!this.aim(k, 0)) continue;
      if (k === L - 1 && levels[k].x1 <= levels[k].x0 && budget !== Infinity && this.rate > 0) {
        const chunk = Math.max(16384, this.rate * CHUNK_MS);
        for (let i = 0; i < 8 && !this.covers(k); i++) {
          left -= this.grow(k, sun, chunk);
          r.getContext().flush();
        }
      } else if (left > 0) left -= this.grow(k, sun, left);
      if (!this.covers(k)) this.ready = false;
    }
    // Kalan bütçeyle: güneş döndükçe gölgeler (şerit şerit), sonra çevredeki pay (kaydırınca hazır olsun)
    if (left > 0 && this.ready) {
      let some = budget === Infinity ? Infinity : Math.min(left, budget * 0.5);
      for (let k = L - 1; k >= 0 && some > 0; k--) some -= this.resun(k, sun, some);
      if (budget !== Infinity) {
        for (let k = L - 2; k >= 0 && some > 0; k--) if (this.aim(k, Math.round(n * 0.1))) some -= this.grow(k, sun, some);
      }
    }
    r.setRenderTarget(null);
    r.autoClear = auto;
    this.rects();
  }

  private covers(k: number): boolean {
    const l = this.levels[k];
    const g = l.goal;
    return l.x0 <= g.x0 && l.x1 >= g.x1 && l.z0 <= g.z0 && l.z1 >= g.z1;
  }

  /** Geçerli alanı hedefe (goal) doğru büyüt; boyanan piksel sayısını döndürür. */
  private grow(k: number, sun: THREE.Vector3, budget: number): number {
    if (this.covers(k)) return 0;
    const n = this.q.n;
    const l = this.levels[k];
    const g = l.goal;
    const gw = g.x1 - g.x0;
    const gh = g.z1 - g.z0;
    let used = 0;
    const ox = Math.max(0, Math.min(l.x1, g.x1) - Math.max(l.x0, g.x0));
    const oz = Math.max(0, Math.min(l.z1, g.z1) - Math.max(l.z0, g.z0));
    const keep = ox * oz;
    // Elde bir şey yoksa ya da çoğu işe yaramıyorsa hedefin ortasından baştan başla
    if (!keep || (keep < gw * gh * 0.25 && keep < (l.x1 - l.x0) * (l.z1 - l.z0) * 0.25)) {
      this.clear(l);
      l.sun.copy(sun);
      if (budget === Infinity) {
        l.x0 = g.x0;
        l.x1 = g.x1;
        l.z0 = g.z0;
        l.z1 = g.z1;
      } else {
        const s = Math.sqrt(Math.min(budget, 65536));
        const w = Math.min(gw, Math.max(SNAP, Math.round(Math.min(s, gw) / SNAP) * SNAP));
        const h = Math.min(gh, Math.max(SNAP, Math.floor(Math.min(budget / w, gh) / SNAP) * SNAP));
        l.x0 = g.x0 + Math.round((gw - w) / 2 / SNAP) * SNAP;
        l.z0 = g.z0 + Math.round((gh - h) / 2 / SNAP) * SNAP;
        l.x1 = l.x0 + w;
        l.z1 = l.z0 + h;
      }
      this.paint(k, l.x0, l.z0, l.x1, l.z1);
      used += (l.x1 - l.x0) * (l.z1 - l.z0);
    }
    // Kalan dört yandan en eksiği, bütçe bitene dek
    while (used < budget) {
      const a = l.x0 - g.x0;
      const b = g.x1 - l.x1;
      const c = l.z0 - g.z0;
      const d = g.z1 - l.z1;
      const m = Math.max(a, b, c, d);
      if (m <= 0) break;
      const onX = m === a || m === b;
      // Yeni şerit, hedefin dışında kalan eski alan boyunca da boyanmasın: çok uzunsa eskisi kısaltılır
      if (onX) {
        const extra = Math.max(0, g.z0 - l.z0) + Math.max(0, l.z1 - g.z1);
        if (extra > 0 && m * 2 > l.x1 - l.x0) {
          l.z0 = Math.max(l.z0, g.z0);
          l.z1 = Math.min(l.z1, g.z1);
          l.cursor = -1;
        }
      } else {
        const extra = Math.max(0, g.x0 - l.x0) + Math.max(0, l.x1 - g.x1);
        if (extra > 0 && m * 2 > l.z1 - l.z0) {
          l.x0 = Math.max(l.x0, g.x0);
          l.x1 = Math.min(l.x1, g.x1);
        }
      }
      const len = onX ? l.z1 - l.z0 : l.x1 - l.x0;
      const step = Math.min(m, Math.max(8, Math.min(budget === Infinity ? n : 64, Math.floor((budget - used) / len))));
      // Yeni şerit sarmal dokuda en eski kenarın üstüne yazılır: geçerli alan önce o kadar kısalır
      if (m === a) {
        l.x1 = Math.min(l.x1, l.x0 - step + n);
        this.paint(k, l.x0 - step, l.z0, l.x0, l.z1);
        l.x0 -= step;
      } else if (m === b) {
        l.x0 = Math.max(l.x0, l.x1 + step - n);
        this.paint(k, l.x1, l.z0, l.x1 + step, l.z1);
        l.x1 += step;
      } else if (m === c) {
        l.z1 = Math.min(l.z1, l.z0 - step + n);
        this.paint(k, l.x0, l.z0 - step, l.x1, l.z0);
        l.z0 -= step;
        if (l.cursor >= 0) l.cursor += step;
      } else {
        const z0 = Math.max(l.z0, l.z1 + step - n);
        if (l.cursor >= 0) l.cursor = Math.max(0, l.cursor - (z0 - l.z0));
        l.z0 = z0;
        this.paint(k, l.x0, l.z1, l.x1, l.z1 + step);
        l.z1 += step;
      }
      used += step * len;
    }
    return used;
  }

  /** Güneş döndüyse düzeyi yeni yönle yukarıdan aşağı yeniden boya; boyanan piksel sayısını döndürür. */
  private resun(k: number, sun: THREE.Vector3, budget: number): number {
    const l = this.levels[k];
    if (l.x1 <= l.x0) return 0;
    if (l.cursor < 0) {
      // Alçak güneşte gölge boyu açıyla hızlı değişir: eşik yükseklikle büyür
      const lim = SUN_STEP * (0.35 + 1.3 * Math.max(0, sun.y));
      if (_t.copy(l.sun).sub(sun).lengthSq() < lim * lim) return 0;
      // Görünmeyen düzey yenilenmez, gerekince baştan boyanır
      if (k < this.levels.length - 1 && !l.need.w) {
        this.clear(l);
        return 0;
      }
      l.cursor = 0;
      l.sun.copy(sun);
    }
    const w = l.x1 - l.x0;
    const h = l.z1 - l.z0;
    const rows = Math.min(h - l.cursor, Math.max(8, Math.floor(budget / w)));
    if (rows > 0) this.paint(k, l.x0, l.z0 + l.cursor, l.x1, l.z0 + l.cursor + rows);
    l.cursor += Math.max(0, rows);
    if (l.cursor >= h) l.cursor = -1;
    return Math.max(0, rows) * w;
  }
}
