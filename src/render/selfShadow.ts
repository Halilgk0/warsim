import * as THREE from 'three';

/**
 * Uçağın kendi üstüne düşen güneş gölgesi (2026-12-26): kanat, kuyruk, takım ve askılar gövdeyi gölgeler. Genel gölge haritası
 * (shadows.ts) buna yetmez: hücresi ~10 cm ve her karede çizilmez, uçan uçağın üstünde kayardı. Burada ekranda en büyük duran birkaç
 * uçağın her birine kendi gövdesini saran, her karede çizilen küçük bir derinlik haritası verilir (hücre ~2 cm); boya malzemesi
 * (skin.ts) onu okur. Yalnız güneş gölgesi açıkken (Yüksek ve üstü); öbür sahnelerde (hangar, küçük resim) kapalı.
 */
export const SLOTS = 4;
/** Bir uçağın karosu (piksel); harita 2 × 2 karo. */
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
    for ( int i = 0; i < ${SLOTS}; i ++ ) {
      if ( float( i ) >= skShI.x ) break;
      // Yüzeyden dışarı bir hücre: kendi kendini gölgeleyen benekler olmasın
      vec3 c = ( skShM[ i ] * vec4( n * skShW[ i ] * 1.6 - vViewPosition, 1.0 ) ).xyz;
      if ( any( lessThan( c, vec3( 0.0 ) ) ) || any( greaterThan( c, vec3( 1.0 ) ) ) ) continue;
      vec2 tile = vec2( mod( float( i ), 2.0 ), floor( float( i ) * 0.5 ) );
      float t = skShI.y;
      return 0.28 * skTap( c.xy, tile, c.z )
        + 0.18 * ( skTap( c.xy + vec2( 1.3, 0.5 ) * t, tile, c.z ) + skTap( c.xy + vec2( -0.5, 1.3 ) * t, tile, c.z )
        + skTap( c.xy + vec2( -1.3, -0.5 ) * t, tile, c.z ) + skTap( c.xy + vec2( 0.5, -1.3 ) * t, tile, c.z ) );
    }
    return 1.0;
  }
`;

export interface SelfShadowCaster {
  root: THREE.Object3D;
  /** Gölge kutusunun ortası (dünya) ve yarıçapı (m; çizim ölçeği dahil). */
  center: THREE.Vector3;
  radius: number;
}

export class SelfShadows {
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private readonly mat = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide });
  private rt: THREE.WebGLRenderTarget | null = null;
  /** Gölge düşüren ağların kopyaları: geometri ortak, yalnız dünya konumu taşınır. */
  private readonly pool: THREE.Mesh[] = [];
  private readonly inst = new WeakMap<THREE.InstancedMesh, THREE.InstancedMesh>();
  private readonly toUv = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  private readonly up = new THREE.Vector3();

  constructor(private readonly renderer: THREE.WebGLRenderer) {
    this.scene.matrixWorldAutoUpdate = false;
  }

  /** Bu karenin gölgelerini çiz ve boya malzemelerine bağla. list: en büyükten küçüğe, en çok SLOTS uçak. */
  begin(list: SelfShadowCaster[], lightDir: THREE.Vector3, camera: THREE.Camera): void {
    const u = selfShadowUniforms;
    const n = Math.min(SLOTS, list.length);
    u.skShI.value.x = 0;
    if (!n) return;
    const r = this.renderer;
    const rt = (this.rt ??= this.target());
    const was = r.getRenderTarget();
    const clear = r.autoClear;
    r.autoClear = false;
    rt.viewport.set(0, 0, TILE * 2, TILE * 2);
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
      rt.viewport.set((i % 2) * TILE, Math.floor(i / 2) * TILE, TILE, TILE);
      r.setRenderTarget(rt);
      r.render(this.scene, cam);
      // Görüş uzayından karoya: sayılar küçük kalır (dünya koordinatı ekran kartının tek duyarlıklı sayısında santim kaybeder)
      u.skShM.value[i].copy(this.toUv).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse).multiply(camera.matrixWorld);
      u.skShW.value[i] = (2 * R) / TILE;
    }
    r.setRenderTarget(was);
    r.autoClear = clear;
    u.skShMap.value = rt.depthTexture!;
    u.skShI.value.x = n;
  }

  /** Oyun sahnesi çizildi: öbür çiziciler (hangar, küçük resimler) bu haritayı okumasın. */
  end(): void {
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
    const N = TILE * 2;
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
