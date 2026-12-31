// Yağmur haritası (2026-12-31): kameranın baktığı yerin yukarıdan görünüşü. Dikey bir bakışla zemin, yapılar, toplar, araçlar ve yerdeki
// uçaklar küçük bir derinlik haritasına çizilir; yağmur (rain.ts) her damlanın neye, hangi yükseklikte çarpacağını buradan okur:
// - damla çatıda, kanatta, namluda, betonda kendi yüksekliğinde sıçrar,
// - çatının, sığınağın, kanadın altı kuru kalır,
// - yüksekliğin birden düştüğü yer saçaktır (kanat ucu, çatı kenarı, namlu): su oradan damlar, altındaki yüzeye düşer.
//
// Harita her karede çizilmez: baktığı yer kayınca, yakınlaşınca, yerde uçak yürürken saniyede birkaç kez, yoksa 3 saniyede bir.
// Yalnız yağarken ve kamera yere yakınken (Orta ve üstü). Zemin, sim yüksekliğinden kurulan küçük bir ağ: her haritada aynı.

import * as THREE from 'three';
import { groundLevel, isWater } from '../sim/terrain';

/** Haritanın kenarı kamera uzaklığının katı; sınırları (m). */
const SIDE_K = 2.3;
const SIDE: [number, number] = [70, 300];
/** Zemin ağının bölmesi. */
const GRID = 40;
/** Haritanın kapsadığı yükseklik: baktığı yerin üstü ve altı (m). */
const ABOVE = 90;
const BELOW = 60;

/**
 * Zemin sayılan yapı parçaları (arch.ts SURF; yerdeki levha, üstündeki boya ve patika): altlarında boşluk yok, yansımaya girmez. ps parçanın
 * boyu. wet.ts archWet'teki `flat0` ile aynı.
 */
const PAVED = /* glsl */ `position.y < 2.0 && ps.y < 1.6 && ( ps.y < 0.35 || s == 5 || s == 12 || s == 20 || s == 24 || s >= 13 && s <= 15 )`;

const empty = new THREE.DepthTexture(1, 1, THREE.UnsignedIntType);
empty.needsUpdate = true;
const emptyKind = new THREE.DataTexture(new Uint8Array([0]), 1, 1, THREE.RedFormat);
emptyKind.needsUpdate = true;
const emptyShade = new THREE.DataTexture(new Uint8Array([255, 0, 0, 255]), 1, 1, THREE.RGBAFormat);
emptyShade.needsUpdate = true;

/**
 * Gölgelendiricilerin okuduğu değerler. rmAt: xy haritanın ortası (kameraya göre x, z), z 1 / kenar, w üst yükseklik (kameraya göre).
 * rmDim: x yükseklik aralığı (m), y harita açık mı, z bir hücre (m), w kenar (m).
 * rmKind: R tür; Yüksek'te G nesnenin en alt yüzeyinin derinliği (0: nesne yok, yalnız zemin), B gövdenin açıklığı (yansıma, wet.ts;
 * yapıda + 2: içi dolu sayılır), A zeminin (arazi ve levhalar) 1 − derinliği.
 * rmShade (Yüksek): R zeminin gördüğü gök (1 açık; uçağın altında azalır), G yağmurdan korunan pay, B nesnenin yeri (kaba katmanlarıyla:
 * yakında hiç nesne yoksa yansıma ışını yürümez).
 */
export const rainMapU = {
  rmTex: { value: empty as THREE.Texture },
  rmKind: { value: emptyKind as THREE.Texture },
  rmShade: { value: emptyShade as THREE.Texture },
  rmAt: { value: new THREE.Vector4(0, 0, 1, 0) },
  rmDim: { value: new THREE.Vector4(1, 0, 1, 1) },
};

/** rmTop( p ): kameraya göre (x, z) noktasındaki en üst yüzey: x yüksekliği (kameraya göre), y türü (0 toprak, 0,5 su, 1 yapı). */
export const RAIN_MAP_PARS = /* glsl */ `
  uniform highp sampler2D rmTex;
  uniform highp sampler2D rmKind;
  uniform highp vec4 rmAt;
  uniform highp vec4 rmDim;
  vec2 rmTop( vec2 p ) {
    vec2 uv = ( p - rmAt.xy ) * vec2( rmAt.z, - rmAt.z ) + 0.5;
    if ( rmDim.y < 0.5 || any( lessThan( uv, vec2( 0.003 ) ) ) || any( greaterThan( uv, vec2( 0.997 ) ) ) ) return vec2( - 1e5, 0.0 );
    return vec2( rmAt.w - textureLod( rmTex, uv, 0.0 ).r * rmDim.x, textureLod( rmKind, uv, 0.0 ).r );
  }
`;

/** Gövdenin ortalama açıklığı (doğrusal): uçağın karnı ya da yanı, dokulu araç ve top koyu; yapı parçası köşe renginden (-1). */
function toneOf(mat: THREE.Material, geo: THREE.BufferGeometry): number {
  if (geo.getAttribute('surf')) return -1;
  if (mat.userData.arch) return 0.08;
  const sk = mat.userData.skin as { skSides?: THREE.IUniform<THREE.Color> } | undefined;
  const c = sk?.skSides?.value ?? (mat as THREE.MeshPhongMaterial).color;
  return c ? Math.min(0.5, Math.max(0.04, c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722)) : 0.2;
}

export class RainMap {
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, ABOVE + BELOW);
  /** Yapı, araç, uçak: tür 1. Yalnız R yazılır (saydamlık 0, karıştırma yok): öteki kanallar ikinci geçişin. */
  private readonly solid = new THREE.MeshBasicMaterial({ color: 0xff0000, side: THREE.DoubleSide, fog: false, transparent: true, opacity: 0, blending: THREE.NoBlending });
  private readonly ground: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  /**
   * İkinci geçiş (Yüksek): her noktada nesnenin en alttaki yüzeyi kalır (en derin olan kazanır). Yansıyan ışın kanadın altından
   * geçebilsin: yalnız üst yüzey bilinince kanat yere kadar dolu bir duvar gibi yansıyordu. tone < 0: açıklık köşe renginden.
   */
  private readonly under = new THREE.ShaderMaterial({
    uniforms: { tone: { value: 0.2 }, half0: { value: 0 } },
    vertexShader: /* glsl */ `
      attribute float surf;
      attribute vec3 color;
      attribute vec3 ps;
      uniform float tone;
      uniform float half0;
      varying vec2 vU;
      #include <common>
      void main() {
        #include <begin_vertex>
        #include <project_vertex>
        // Yarım hücre dışa: ince duvar (hangarın sacı) hücre aralarına düşüp kaybolmasın
        vec3 wn = normal;
        #ifdef USE_INSTANCING
          wn = mat3( instanceMatrix ) * wn;
        #endif
        wn = mat3( modelMatrix ) * wn;
        gl_Position.xy += vec2( wn.x, - wn.z ) / max( length( wn ), 1e-4 ) * half0;
        int s = int( surf );
        // tone -1: yapı parçası, -2: arazi. Yapının içi dolu sayılır (açıklığa 2 eklenir; ağaç tacı hariç)
        vU = vec2( tone < - 1.5 || tone < 0.0 && ( ${PAVED} ) ? 1.0 : 0.0, tone < 0.0 ? dot( color, vec3( 0.2126, 0.7152, 0.0722 ) ) + ( s == 30 ? 0.0 : 2.0 ) : tone );
      }`,
    fragmentShader: /* glsl */ `
      varying vec2 vU;
      void main() {
        gl_FragColor = vU.x > 0.5 ? vec4( 0.0, 0.0, 0.0, 1.0 - gl_FragCoord.z ) : vec4( 0.0, gl_FragCoord.z, vU.y, 0.0 );
      }`,
    side: THREE.DoubleSide, depthTest: false, depthWrite: false, fog: false,
    blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
  });
  /**
   * Üçüncü geçiş (Yüksek): zeminin her noktası için, üstündeki nesnelerin kapattığı gök payı (altta yumuşak gölge: kapalı havada güneş
   * gölgesi yok, uçak bu olmadan havada duruyor gibi görünür) ve yatık gelen yağmurdan korunan pay (esintiyle yönü oynar, kenarı yumuşak).
   */
  private readonly shade = new THREE.ShaderMaterial({
    uniforms: { kind: { value: null as THREE.Texture | null }, top: { value: null as THREE.Texture | null }, dim: { value: new THREE.Vector3(1, 1, 1) } },
    vertexShader: 'varying vec2 vUv;\nvoid main() { vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      uniform highp sampler2D kind;
      uniform highp sampler2D top;
      uniform highp vec3 dim;
      void main() {
        // dim: x yükseklik aralığı (m), y haritanın kenarı (m), z bir hücre (m)
        float base = 1.0 - textureLod( kind, vUv, 0.0 ).a;
        vec2 m = vec2( 1.0, - 1.0 ) / dim.y;
        float occ = 0.0;
        for ( int i = 0; i < 40; i ++ ) {
          float r = ( float( i ) + 0.5 ) * 0.175;
          float a = float( i ) * 2.39996;
          float g = textureLod( kind, vUv + r * vec2( cos( a ), sin( a ) ) * m, 0.0 ).g;
          if ( g <= 0.0 ) continue;
          float h = max( ( base - g ) * dim.x, 0.2 );
          float q = h * h + r * r;
          occ += 2.0 * r * 0.175 * h * h / ( q * q );
        }
        float dry = 0.0;
        for ( int k = 0; k < 4; k ++ ) {
          // Yağmurun geldiği yön; esintiyle eğimi ve yönü değişir
          vec2 up = vec2( - 0.43, 0.14 ) * ( 0.7 + 0.2 * float( k ) ) + vec2( 0.14, 0.43 ) * ( k == 1 ? 0.22 : k == 2 ? - 0.22 : 0.0 );
          // Işın hücre hücre: ince duvar atlanmaz. Alçak örtü (kanat) serpintiyi kesmez; yapının duvarı ve çatısı keser
          float dy = max( dim.z / length( up ), 0.5 );
          float y0 = 0.15;
          float d = 0.0;
          for ( int i = 0; i < 30; i ++ ) {
            float y1 = y0 + dy;
            vec2 q = vUv + up * ( y0 + y1 ) * 0.5 * m;
            vec2 g = textureLod( kind, q, 0.0 ).gb;
            if ( g.x > 0.0 && ( base - g.x ) * dim.x < y1 && ( base - textureLod( top, q, 0.0 ).r ) * dim.x > y0 ) {
              d = max( d, g.y >= 2.0 ? 1.0 : mix( 0.72, 1.0, smoothstep( 5.0, 8.0, ( base - textureLod( top, q, 0.0 ).r ) * dim.x ) ) );
              if ( d > 0.99 ) break;
            }
            y0 = y1;
          }
          dry += 0.25 * d;
        }
        // Duvarın dibi: üstünde çatı, yanında yere inen duvar varsa içerisi kuru (duvarın öbür yanındaki ıslaklık haritanın iri
        // hücresinden hangarın tabanına sızıyor, dipte parlak bir çizgi kalıyordu)
        float wall = 0.0;
        float roof = 0.0;
        float rad = max( 1.4, dim.y / 180.0 );
        for ( int i = 0; i < 16; i ++ ) {
          float a = ( float( i ) + ( i < 8 ? 0.0 : 0.5 ) ) * 0.7854;
          vec2 q = vUv + ( i < 8 ? rad : rad * 0.5 ) * vec2( cos( a ), sin( a ) ) * m;
          vec4 k = textureLod( kind, q, 0.0 );
          if ( k.b < 2.0 ) continue;
          if ( ( base - k.g ) * dim.x > 2.0 ) roof ++;
          else if ( ( base - textureLod( top, q, 0.0 ).r ) * dim.x > 0.7 ) wall = 1.0;
        }
        dry = max( dry, wall * step( 2.5, roof ) );
        gl_FragColor = vec4( 1.0 - min( occ, 1.0 ), dry, step( 1e-6, textureLod( kind, vUv, 0.0 ).g ), 1.0 );
      }`,
    depthTest: false, depthWrite: false, fog: false,
  });
  private readonly quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.shade);
  private rt: THREE.WebGLRenderTarget | null = null;
  private srt: THREE.WebGLRenderTarget | null = null;
  private n = 512;
  private deep = false;
  private readonly pool: THREE.Mesh[] = [];
  private readonly inst = new WeakMap<THREE.InstancedMesh, THREE.InstancedMesh>();
  /** Haritanın ortası (dünya) ve kenarı. */
  private readonly at = new THREE.Vector3(0, -1e9, 0);
  private side = 0;
  private age = 0;
  private readonly sphere = new THREE.Sphere();
  /** Harita okunabilir (kamera yakın, yağıyor). */
  ready = false;

  constructor(private readonly renderer: THREE.WebGLRenderer) {
    this.scene.matrixWorldAutoUpdate = false;
    const idx: number[] = [];
    for (let j = 0; j < GRID; j++) {
      for (let i = 0; i < GRID; i++) {
        const a = j * (GRID + 1) + i;
        idx.push(a, a + GRID + 1, a + 1, a + 1, a + GRID + 1, a + GRID + 2);
      }
    }
    const g = new THREE.BufferGeometry();
    const N = (GRID + 1) ** 2;
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(N * 3), 3).setUsage(THREE.DynamicDrawUsage));
    g.setIndex(idx);
    this.ground = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, fog: false, transparent: true, opacity: 0, blending: THREE.NoBlending }));
    this.ground.frustumCulled = false;
    this.ground.onBeforeRender = (r, s, c, h, q) => {
      this.toneNow = -2;
      this.before(r, s, c, h, q);
    };
    this.quad.frustumCulled = false;
    this.cam.up.set(0, 0, -1);
  }

  /** Hava olayları ayarına göre (0 yok, 1 basit: harita yok; 2 orta; 3 yüksek: yansıma için ikinci geçiş). */
  setLevel(level: number): void {
    const n = level >= 3 ? 512 : level === 2 ? 320 : 0;
    const x = this.renderer.extensions;
    const deep = level >= 3 && (x.has('EXT_color_buffer_float') || x.has('EXT_color_buffer_half_float'));
    if (n === this.n && deep === this.deep) return;
    this.release();
    this.n = n;
    this.deep = deep;
  }

  /** Haritanın gölgelendiricilerini arka planda derle (ilk yağmurda kare takılmasın). */
  warm(): void {
    if (!this.n) return;
    const s = new THREE.Scene();
    const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3));
    for (const m of this.deep ? [this.solid, this.under] : [this.solid]) s.add(new THREE.Mesh(g, m), new THREE.InstancedMesh(g, m, 1));
    s.add(new THREE.Mesh(this.ground.geometry, this.ground.material));
    if (this.deep) s.add(new THREE.Mesh(this.quad.geometry, this.shade));
    const was = this.renderer.getRenderTarget();
    this.rt ??= this.target();
    this.renderer.setRenderTarget(this.rt);
    this.renderer.compile(s, this.cam);
    this.renderer.setRenderTarget(was);
  }

  /**
   * Her kare: harita gerekiyorsa yeniden çizilir, değerler kameraya göre güncellenir. focus: kameranın baktığı yer (yerde), dist: kamera
   * uzaklığı, moving: haritadaki uçaklar yürüyor. roots: (merkez, yarıçap) içindeki nesnelerin kökleri.
   */
  update(on: boolean, focus: THREE.Vector3, dist: number, camera: THREE.Camera, dt: number, moving: boolean, roots: (at: THREE.Vector3, r: number) => THREE.Object3D[]): void {
    const u = rainMapU;
    if (!on || !this.n) {
      this.ready = false;
      u.rmDim.value.y = 0;
      return;
    }
    const side = Math.min(SIDE[1], Math.max(SIDE[0], dist * SIDE_K));
    this.age += dt;
    const far = Math.hypot(focus.x - this.at.x, focus.z - this.at.z) > this.side * 0.07 || Math.abs(focus.y - this.at.y) > 20;
    const zoomed = Math.abs(side - this.side) > this.side * 0.12;
    // Orta kalitede (telefon) daha seyrek
    const slow = this.deep ? 1 : 1.8;
    if (!this.ready || far || zoomed ? this.age > 0.12 * slow || !this.ready : this.age > (moving ? 0.16 * slow : 3)) this.draw(focus, side, roots);
    const e = camera.position;
    u.rmAt.value.set(this.at.x - e.x, this.at.z - e.z, 1 / this.side, this.at.y + ABOVE - e.y);
    u.rmDim.value.set(ABOVE + BELOW, 1, this.side / this.n, this.side);
  }

  private draw(focus: THREE.Vector3, side: number, roots: (at: THREE.Vector3, r: number) => THREE.Object3D[]): void {
    this.age = 0;
    this.side = side;
    // Hücreye oturt: yeniden çizimde kenarlar kıpırdamasın
    const cell = side / this.n;
    this.at.set(Math.round(focus.x / cell) * cell, focus.y, Math.round(focus.z / cell) * cell);
    this.layGround();
    this.scene.children.length = 0;
    this.scene.children.push(this.ground);
    this.used = 0;
    for (const r of roots(this.at, side * 0.75)) this.collect(r, side * 0.72);
    const c = this.cam;
    c.left = c.bottom = -side / 2;
    c.right = c.top = side / 2;
    c.position.set(this.at.x, this.at.y + ABOVE, this.at.z);
    c.rotation.set(-Math.PI / 2, 0, 0);
    c.updateMatrixWorld();
    c.updateProjectionMatrix();
    const r = this.renderer;
    const rt = (this.rt ??= this.target());
    const was = r.getRenderTarget();
    const shadow = r.shadowMap.needsUpdate;
    r.shadowMap.needsUpdate = false;
    r.setRenderTarget(rt);
    r.render(this.scene, c);
    if (this.deep) {
      const auto = r.autoClear;
      r.autoClear = false;
      this.under.uniforms.half0.value = 1 / this.n;
      this.scene.overrideMaterial = this.under;
      r.render(this.scene, c);
      this.scene.overrideMaterial = null;
      const su = this.shade.uniforms;
      su.kind.value = rt.texture;
      su.top.value = rt.depthTexture;
      su.dim.value.set(ABOVE + BELOW, side, side / this.n);
      this.srt ??= new THREE.WebGLRenderTarget(256, 256, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
      r.setRenderTarget(this.srt);
      r.render(this.quad, c);
      r.autoClear = auto;
      rainMapU.rmShade.value = this.srt.texture;
    }
    r.setRenderTarget(was);
    r.shadowMap.needsUpdate = shadow;
    rainMapU.rmTex.value = rt.depthTexture!;
    rainMapU.rmKind.value = rt.texture;
    this.ready = true;
  }

  /** Zemin ağı: araziden (su dahil); suyun türü ayrı. */
  private layGround(): void {
    const g = this.ground.geometry;
    const p = g.getAttribute('position') as THREE.BufferAttribute;
    const c = g.getAttribute('color') as THREE.BufferAttribute;
    const { at, side } = this;
    let k = 0;
    for (let j = 0; j <= GRID; j++) {
      for (let i = 0; i <= GRID; i++) {
        const x = (i / GRID - 0.5) * side;
        const z = (j / GRID - 0.5) * side;
        p.setXYZ(k, x, groundLevel(at.x + x, at.z + z) - at.y, z);
        // Doğrusal renk: hedef sRGB değil
        const w = isWater(at.x + x, at.z + z) ? 0.5 : 0;
        c.setXYZ(k, w, 0, 0);
        k++;
      }
    }
    p.needsUpdate = c.needsUpdate = true;
    this.ground.matrixWorld.makeTranslation(at.x, at.y, at.z);
  }

  private used = 0;

  /** İkinci geçişte nesnenin açıklığı. */
  private readonly before = (_r: unknown, _s: unknown, _c: unknown, _g: unknown, m: THREE.Material): void => {
    if (m !== this.under) return;
    this.under.uniforms.tone.value = this.toneNow;
    this.under.uniformsNeedUpdate = true;
  };
  private toneNow = 0.2;
  private toned(m: THREE.Mesh, src: THREE.Mesh, mat: THREE.Material): void {
    const t = this.deep ? toneOf(mat, src.geometry) : 0;
    m.onBeforeRender = (r, s, c, g, q) => {
      this.toneNow = t;
      this.before(r, s, c, g, q);
    };
  }

  /** Kökün haritaya düşen opak ağları (cam, alev, halka ve etiket sayılmaz). */
  private collect(root: THREE.Object3D, reach: number): void {
    root.updateMatrixWorld();
    root.traverseVisible((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      const mat = (Array.isArray(m.material) ? m.material[0] : m.material) as THREE.Material;
      if (!mat || mat.transparent || !mat.visible || !mat.depthWrite || (mat as THREE.ShaderMaterial).isShaderMaterial) return;
      const im = m as THREE.InstancedMesh;
      if (im.isInstancedMesh) {
        if (!im.count) return;
        let q = this.inst.get(im);
        if (!q) {
          q = new THREE.InstancedMesh(im.geometry, this.solid, 1);
          q.matrixAutoUpdate = q.matrixWorldAutoUpdate = false;
          q.frustumCulled = false;
          this.toned(q, im, mat);
          this.inst.set(im, q);
        }
        q.geometry = im.geometry;
        q.instanceMatrix = im.instanceMatrix;
        q.count = im.count;
        q.matrixWorld.copy(m.matrixWorld);
        this.scene.children.push(q);
        return;
      }
      if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();
      this.sphere.copy(m.geometry.boundingSphere!).applyMatrix4(m.matrixWorld);
      if (Math.hypot(this.sphere.center.x - this.at.x, this.sphere.center.z - this.at.z) > reach + this.sphere.radius) return;
      let p = this.pool[this.used];
      if (!p) {
        p = this.pool[this.used] = new THREE.Mesh(undefined, this.solid);
        p.matrixAutoUpdate = p.matrixWorldAutoUpdate = false;
        p.frustumCulled = false;
      }
      this.used++;
      this.toned(p, m, mat);
      p.geometry = m.geometry;
      p.matrixWorld.copy(m.matrixWorld);
      this.scene.children.push(p);
    });
  }

  private target(): THREE.WebGLRenderTarget {
    const depth = new THREE.DepthTexture(this.n, this.n, THREE.UnsignedIntType);
    depth.minFilter = depth.magFilter = THREE.NearestFilter;
    return new THREE.WebGLRenderTarget(this.n, this.n, {
      ...(this.deep ? { format: THREE.RGBAFormat, type: THREE.HalfFloatType } : { format: THREE.RedFormat, type: THREE.UnsignedByteType }), depthTexture: depth, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter,
    });
  }

  /** Kapatılınca belleği bırak. */
  release(): void {
    this.ready = false;
    rainMapU.rmDim.value.y = 0;
    rainMapU.rmTex.value = empty;
    rainMapU.rmKind.value = emptyKind;
    rainMapU.rmShade.value = emptyShade;
    this.srt?.dispose();
    this.srt = null;
    if (!this.rt) return;
    this.rt.depthTexture?.dispose();
    this.rt.dispose();
    this.rt = null;
  }
}
