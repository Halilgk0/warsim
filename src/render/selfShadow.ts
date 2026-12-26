import * as THREE from 'three';

/**
 * Uçağın kendi üstüne düşen güneş gölgesi (2026-12-26): kanat, kuyruk, takım ve askılar gövdeyi gölgeler. Genel gölge haritası
 * (shadows.ts) buna yetmez: hücresi ~10 cm ve her karede çizilmez, uçan uçağın üstünde kayardı. Burada ekranda en büyük duran birkaç
 * uçağın her birine kendi gövdesini saran, her karede çizilen küçük bir derinlik haritası verilir (hücre ~2 cm); boya malzemesi
 * (skin.ts) onu okur. Yalnız güneş gölgesi açıkken (Yüksek ve üstü); öbür sahnelerde (hangar, küçük resim) kapalı.
 *
 * Aynı harita uçağın yerdeki gölgesini de verir: pistte, kalkışta, inişte ve alçak uçuşta altına araziye oturan ince bir ağ serilir,
 * ağın pikseli karoya bakıp zemini karartır (ağ düz değil, köşeleri zeminin yüksekliğinde). Gölge güneşin yönünde kayar, uçak
 * yükseldikçe kenarı yumuşar, 600 m'de söner.
 */
export const SLOTS = 4;
/** Bir uçağın karosu (piksel); harita 2 × 2 karo. Masaüstü uygulamasının Ultra'sında iki katı (setTile). */
const TILE = 1024;

/**
 * Gölge çizilmezken bağlı duran boş harita: gölge örnekleyicisine karşılaştırmalı derinlik dokusu bağlı değilse WebGL uçağı hiç çizmez
 * (Düşük ve Orta kalite, hangar, küçük resimler). Her çizici kendi kopyasını yükler.
 */
const EMPTY = new THREE.DepthTexture(1, 1, THREE.UnsignedIntType);
EMPTY.compareFunction = THREE.LessEqualCompare;
EMPTY.needsUpdate = true;

/** Boya malzemelerinin ortak değişkenleri (skin.ts bağlar). skShI: x çizilen uçak sayısı, y karonun hücresi (0..1). */
export const selfShadowUniforms = {
  skShMap: { value: EMPTY as THREE.Texture },
  skShM: { value: Array.from({ length: SLOTS }, () => new THREE.Matrix4()) },
  skShW: { value: Array.from({ length: SLOTS }, () => 0) },
  skShI: { value: new THREE.Vector2(0, 1 / TILE) },
};

/** skSunLit( n ): görünen noktanın güneş alma oranı (0 gölge, 1 ışık). n: görüş uzayında yüzey normali. */
export const SELF_SHADOW_PARS = /* glsl */ `
  uniform highp sampler2DShadow skShMap;
  uniform mat4 skShM[ ${SLOTS} ];
  uniform float skShW[ ${SLOTS} ];
  uniform vec2 skShI;
  float skTap( vec2 uv, vec2 tile, float z ) {
    return texture( skShMap, vec3( ( tile + clamp( uv, 0.002, 0.998 ) ) * 0.5, z ) );
  }
  float skSunLit( vec3 n ) {
    if ( skShI.x < 0.5 ) return 1.0;
    // Önce noktanın karosu bulunur, örnekleme döngünün dışında: döngüde örnekleme Windows'ta (D3D) türev uyarısı veriyor, uzun derleniyor
    vec3 c = vec3( 0.5 );
    float hit = -1.0;
    for ( int i = 0; i < ${SLOTS}; i ++ ) {
      // Yüzeyden dışarı bir hücre: kendi kendini gölgeleyen benekler olmasın
      vec3 q = ( skShM[ i ] * vec4( n * skShW[ i ] * 1.6 - vViewPosition, 1.0 ) ).xyz;
      if ( hit < 0.0 && float( i ) < skShI.x && all( greaterThan( q, vec3( 0.0 ) ) ) && all( lessThan( q, vec3( 1.0 ) ) ) ) {
        c = q;
        hit = float( i );
      }
    }
    vec2 tile = vec2( mod( max( hit, 0.0 ), 2.0 ), floor( max( hit, 0.0 ) * 0.5 ) );
    float t = skShI.y;
    float lit = 0.28 * skTap( c.xy, tile, c.z )
      + 0.18 * ( skTap( c.xy + vec2( 1.3, 0.5 ) * t, tile, c.z ) + skTap( c.xy + vec2( -0.5, 1.3 ) * t, tile, c.z )
      + skTap( c.xy + vec2( -1.3, -0.5 ) * t, tile, c.z ) + skTap( c.xy + vec2( 0.5, -1.3 ) * t, tile, c.z ) );
    return hit < 0.0 ? 1.0 : lit;
  }
`;

/** Yer gölgesi ağının bölmesi: enine × güneşin yönünde. */
const GX = 10;
const GZ = 16;
/** Zeminden yükseklik: pist betonu araziden 1,2 m yüksek çizilir. */
const GROUND_LIFT = 1.25;
/** Gölgenin sönmeye başladığı ve bittiği uzaklık (ışın boyunca, m). */
const FAR0 = 250;
const FAR1 = 600;

/** Uçağın yerdeki gölgesi: karodaki siluet ışığın yönünde yere iner. Dört karonun gölgelendiricisi aynıdır (bir kez derlenir). */
function groundMaterial(slot: number): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: {
      skShMap: selfShadowUniforms.skShMap, skShI: selfShadowUniforms.skShI, uM: { value: selfShadowUniforms.skShM.value[slot] }, uTile: { value: new THREE.Vector2(slot % 2, Math.floor(slot / 2)) },
      uDark: { value: new THREE.Color(0.5, 0.5, 0.5) }, uSize: { value: 20 }, uFade: { value: 1 }, uBias: { value: 0.25 },
    },
    vertexShader: /* glsl */ `
      #include <common>
      #include <logdepthbuf_pars_vertex>
      varying vec3 vView;
      void main() {
        vec4 mv = modelViewMatrix * vec4( position, 1.0 );
        vView = mv.xyz;
        gl_Position = projectionMatrix * mv;
        #include <logdepthbuf_vertex>
      }`,
    fragmentShader: /* glsl */ `
      #include <common>
      #include <logdepthbuf_pars_fragment>
      uniform highp sampler2DShadow skShMap;
      uniform vec2 skShI;
      uniform mat4 uM;
      uniform vec2 uTile;
      uniform vec3 uDark;
      uniform float uSize;
      uniform float uFade;
      uniform float uBias;
      varying vec3 vView;
      void main() {
        #ifdef USE_LOGDEPTHBUF
          // Çizilen arazi benzetim yüksekliğinden biraz sapabilir: ağ kameraya doğru uBias kadar önde sayılır
          gl_FragDepth = log2( max( vFragDepth - uBias, 1.0 ) ) * logDepthBufFC * 0.5;
        #endif
        vec3 c = ( uM * vec4( vView, 1.0 ) ).xyz;
        // Güneşin görünen eni (0,53°): gölgenin kenarı uçağın yere uzaklığıyla yumuşar
        float far = max( ( c.z - 0.5 ) * uSize, 0.0 );
        float rad = max( far * 0.0047 / uSize, 1.1 * skShI.y );
        float z = min( c.z, 0.99999 );
        float lit = 0.0;
        for ( int i = 0; i < 16; i ++ ) {
          float a = float( i ) * 2.39996;
          vec2 uv = c.xy + vec2( cos( a ), sin( a ) ) * sqrt( ( float( i ) + 0.5 ) / 16.0 ) * rad;
          lit += texture( skShMap, vec3( ( uTile + clamp( uv, 0.002, 0.998 ) ) * 0.5, z ) );
        }
        float s = ( 1.0 - lit / 16.0 ) * uFade * ( 1.0 - smoothstep( ${FAR0.toFixed(1)}, ${FAR1.toFixed(1)}, far ) );
        if ( s < 0.004 || any( lessThan( c.xy, vec2( 0.0 ) ) ) || any( greaterThan( c.xy, vec2( 1.0 ) ) ) ) discard;
        gl_FragColor = vec4( mix( vec3( 1.0 ), uDark, s ), 1.0 );
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, blending: THREE.MultiplyBlending, toneMapped: false, side: THREE.DoubleSide,
  });
}

export interface SelfShadowCaster {
  root: THREE.Object3D;
  /** Gölge kutusunun ortası (dünya) ve yarıçapı (m; çizim ölçeği dahil). */
  center: THREE.Vector3;
  radius: number;
  /** begin doldurur: yere de gölgesi düştü (altındaki yuvarlak işaret çizilmesin). */
  grounded?: boolean;
}

export class SelfShadows {
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private readonly mat = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide });
  private rt: THREE.WebGLRenderTarget | null = null;
  private tile = TILE;
  /** Gölge düşüren ağların kopyaları: geometri ortak, yalnız dünya konumu taşınır. */
  private readonly pool: THREE.Mesh[] = [];
  private readonly inst = new WeakMap<THREE.InstancedMesh, THREE.InstancedMesh>();
  private readonly toUv = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  private readonly up = new THREE.Vector3();
  /** Yer gölgeleri (karo başına bir ağ). */
  private readonly ground: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>[] = [];

  /** heightAt: zeminin yüksekliği (su dahil). */
  constructor(private readonly renderer: THREE.WebGLRenderer, scene: THREE.Scene, private readonly heightAt: (x: number, z: number) => number) {
    this.scene.matrixWorldAutoUpdate = false;
    const idx: number[] = [];
    for (let j = 0; j < GZ; j++) {
      for (let i = 0; i < GX; i++) {
        const a = j * (GX + 1) + i;
        idx.push(a, a + GX + 1, a + 1, a + 1, a + GX + 1, a + GX + 2);
      }
    }
    for (let k = 0; k < SLOTS; k++) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((GX + 1) * (GZ + 1) * 3), 3).setUsage(THREE.DynamicDrawUsage));
      g.setIndex(idx);
      const m = new THREE.Mesh(g, groundMaterial(k));
      m.frustumCulled = false;
      m.visible = false;
      m.renderOrder = 0.45;
      scene.add(m);
      this.ground.push(m);
    }
  }

  /** Karonun boyu (piksel); değişince harita sonraki karede yeniden kurulur. */
  setTile(n: number): void {
    if (n === this.tile) return;
    this.release();
    this.tile = n;
    selfShadowUniforms.skShI.value.y = 1 / n;
  }

  /** Karodaki uçağın gölgesi yere düşüyor mu; düşüyorsa ağı altına ser. */
  private lay(k: number, c: SelfShadowCaster, L: THREE.Vector3, dark: THREE.Color): boolean {
    const m = this.ground[k];
    m.visible = false;
    if (L.y < 0.07) return false;
    const { x, y, z } = c.center;
    // Işının yere değdiği yer
    let t = 0;
    for (let i = 0; i < 4; i++) t = Math.max(0, (y - this.heightAt(x - L.x * t, z - L.z * t) - GROUND_LIFT) / L.y);
    if (t > FAR1 + c.radius) return false;
    const cx = x - L.x * t;
    const cz = z - L.z * t;
    const h = Math.hypot(L.x, L.z);
    const dx = h > 1e-3 ? L.x / h : 1;
    const dz = h > 1e-3 ? L.z / h : 0;
    const across = c.radius;
    const along = Math.min(c.radius / L.y, c.radius * 9);
    const pos = m.geometry.getAttribute('position') as THREE.BufferAttribute;
    const a = pos.array as Float32Array;
    let n = 0;
    for (let j = 0; j <= GZ; j++) {
      const v = ((j / GZ) * 2 - 1) * along;
      for (let i = 0; i <= GX; i++) {
        const u = ((i / GX) * 2 - 1) * across;
        const px = dx * v - dz * u;
        const pz = dz * v + dx * u;
        a[n++] = px;
        a[n++] = this.heightAt(cx + px, cz + pz) + GROUND_LIFT - y;
        a[n++] = pz;
      }
    }
    pos.needsUpdate = true;
    m.position.set(cx, y, cz);
    m.updateMatrixWorld();
    const s = m.material.uniforms;
    s.uDark.value.copy(dark);
    s.uSize.value = 2 * c.radius;
    s.uFade.value = Math.min(1, (L.y - 0.07) / 0.07);
    s.uBias.value = Math.min(4, Math.max(0.2, (t - 8) * 0.1));
    m.visible = true;
    c.grounded = true;
    return true;
  }

  /** Bu karenin gölgelerini çiz ve boya malzemelerine bağla. list: en büyükten küçüğe, en çok SLOTS uçak. dark: gölgedeki zeminin ışık payı. */
  begin(list: SelfShadowCaster[], lightDir: THREE.Vector3, camera: THREE.Camera, dark: THREE.Color): void {
    const u = selfShadowUniforms;
    const n = Math.min(SLOTS, list.length);
    u.skShI.value.x = 0;
    for (let i = 0; i < SLOTS; i++) {
      if (i < n) this.lay(i, list[i], lightDir, dark);
      else this.ground[i].visible = false;
    }
    if (!n) return;
    const r = this.renderer;
    const { tile } = this;
    const rt = (this.rt ??= this.target());
    const was = r.getRenderTarget();
    const clear = r.autoClear;
    r.autoClear = false;
    rt.viewport.set(0, 0, tile * 2, tile * 2);
    rt.scissorTest = false;
    r.setRenderTarget(rt);
    r.clear(true, true, false);
    this.up.set(0, 1, 0);
    if (Math.abs(lightDir.y) > 0.98) this.up.set(1, 0, 0);
    const cam = this.cam;
    cam.up.copy(this.up);
    for (let i = 0; i < n; i++) {
      const c = list[i];
      const R = c.radius;
      cam.left = cam.bottom = -R;
      cam.right = cam.top = R;
      cam.near = 0;
      cam.far = 2 * R;
      cam.position.copy(c.center).addScaledVector(lightDir, R);
      cam.lookAt(c.center);
      cam.updateMatrixWorld();
      cam.updateProjectionMatrix();
      this.collect(c.root);
      rt.viewport.set((i % 2) * tile, Math.floor(i / 2) * tile, tile, tile);
      r.setRenderTarget(rt);
      r.render(this.scene, cam);
      // Görüş uzayından karoya: sayılar küçük kalır (dünya koordinatı ekran kartının tek duyarlıklı sayısında santim kaybeder)
      u.skShM.value[i].copy(this.toUv).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse).multiply(camera.matrixWorld);
      u.skShW.value[i] = (2 * R) / tile;
    }
    r.setRenderTarget(was);
    r.autoClear = clear;
    u.skShMap.value = rt.depthTexture!;
    u.skShI.value.x = n;
  }

  /** Oyun sahnesi çizildi: öbür çiziciler (hangar, küçük resimler) bu haritayı okumasın. */
  end(): void {
    for (const m of this.ground) m.visible = false;
    selfShadowUniforms.skShI.value.x = 0;
    selfShadowUniforms.skShMap.value = EMPTY;
  }

  /** Kapatılınca haritanın belleğini bırak. */
  release(): void {
    this.end();
    if (!this.rt) return;
    this.rt.depthTexture?.dispose();
    this.rt.dispose();
    this.rt = null;
  }

  private target(): THREE.WebGLRenderTarget {
    const N = this.tile * 2;
    const depth = new THREE.DepthTexture(N, N, THREE.UnsignedIntType);
    depth.compareFunction = THREE.LessEqualCompare;
    depth.minFilter = depth.magFilter = THREE.LinearFilter;
    return new THREE.WebGLRenderTarget(N, N, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthTexture: depth, generateMipmaps: false });
  }

  /** Uçağın görünen opak ağlarını gölge sahnesine diz (cam, alev ve pervane diski gölge düşürmez). */
  private collect(root: THREE.Object3D): void {
    this.scene.children.length = 0;
    let k = 0;
    root.updateMatrixWorld();
    root.traverseVisible((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      const mat = (Array.isArray(m.material) ? m.material[0] : m.material) as THREE.Material;
      if (!mat || mat.transparent || !mat.visible || !mat.depthWrite || (mat as THREE.ShaderMaterial).isShaderMaterial) return;
      let p: THREE.Mesh;
      const im = m as THREE.InstancedMesh;
      if (im.isInstancedMesh) {
        if (!im.count) return;
        let q = this.inst.get(im);
        if (!q) {
          q = new THREE.InstancedMesh(im.geometry, this.mat, 1);
          this.still(q);
          this.inst.set(im, q);
        }
        q.instanceMatrix = im.instanceMatrix;
        q.count = im.count;
        p = q;
      } else {
        p = this.pool[k] ??= this.still(new THREE.Mesh(undefined, this.mat));
        k++;
      }
      p.geometry = m.geometry;
      p.matrixWorld.copy(m.matrixWorld);
      this.scene.children.push(p);
    });
  }

  private still(m: THREE.Mesh): THREE.Mesh {
    m.frustumCulled = false;
    m.matrixAutoUpdate = false;
    m.matrixWorldAutoUpdate = false;
    return m;
  }
}
