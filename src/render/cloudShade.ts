// Bulut gölgesi haritası (2026-12-31; eskiden işlemcide bir kez kurulan sabit harita). Bütün bulutların yere düşen örtüsü ekran
// kartında tek bir dokuya çizilir: bulutlarla birlikte sürüklenen eksende, haritanın 1,3 katı alan. Zemin, ağaçlar, yapılar, uçaklar
// ve ışık huzmeleri yine tek doku okur; hava (weather.ts) değiştikçe harita birkaç saniyede bir yeniden çizilir. Çizim başına
// ekran kartında 1–3 ms, kareler arasında bedava: havayı her pikselde hesaplamak bütün malzemeleri ağırlaştırırdı.
//
// Bulutun o andaki hâli (doluluk, büyüklük) köşe gölgelendiricisinde, parçacıklarla aynı işlevden (CLOUD_STATE): gölge hep üstündeki
// bulutunki.

import * as THREE from 'three';
import { CLOUD_STATE, WX_PARS, wxU } from './weather';

const VS = /* glsl */ `
  attribute vec4 sPos;
  attribute vec4 sDat;
  attribute vec2 sTile;
  uniform vec2 drift;
  uniform float span;
  uniform float px;
  uniform float fairK;
  varying vec2 vQ;
  varying float vA;
  varying vec2 vN;
  varying float vStorm;
  ${WX_PARS}
  ${CLOUD_STATE}
  void main() {
    vec2 wp = sPos.xy + drift;
    wp -= span * floor( wp / span + 0.5 );
    vec3 c = wxCloud( wxAt( wp ), sDat.z, sDat.w, 1.0 );
    float g = c.y * mix( 0.6, 1.0, c.x );
    vStorm = step( 2.5, sDat.w );
    vA = sDat.y * c.x * mix( fairK, 1.0, vStorm );
    vQ = position.xy;
    vec2 o = position.xy * max( sDat.x * g, px * 1.2 );
    vN = ( sPos.xy + o ) / 5200.0;
    gl_Position = vA < 0.004 ? vec4( 0.0, 0.0, 2.0, 1.0 ) : vec4( ( ( sPos.xy + sPos.zw * g + o ) / span + sTile ) * 2.0, 0.0, 1.0 );
  }
`;

// Kümülüs parçacığı yuvarlak yumuşak leke; yağmur bulutu tek parça, kenarı gürültüyle girintili. Üst üste binenler çarpılarak
// koyulaşır (geçirgenlikler çarpılır: karışım 1 − (1 − a)(1 − b))
const FS = /* glsl */ `
  uniform sampler2D noiseTex;
  varying vec2 vQ;
  varying float vA;
  varying vec2 vN;
  varying float vStorm;
  void main() {
    float d = length( vQ );
    if ( vStorm > 0.5 ) d += ( texture2D( noiseTex, vN / 256.0 * 8.0 ).r * 0.6 + texture2D( noiseTex, vN / 256.0 * 21.0 ).r * 0.4 - 0.5 ) * 0.5 * smoothstep( 0.2, 0.7, d );
    if ( d >= 1.0 ) discard;
    float a = vA * ( 1.0 - smoothstep( mix( 0.35, 0.5, vStorm ), 1.0, d ) );
    gl_FragColor = vec4( a, a, a, a );
  }
`;

const _clear = new THREE.Color();

export class CloudShade {
  private rt: THREE.WebGLRenderTarget | null = null;
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.Camera();
  private mesh: THREE.Mesh | null = null;
  private readonly u = {
    ...wxU,
    drift: { value: new THREE.Vector2() },
    span: { value: 1 },
    px: { value: 1 },
    /** Açık hava bulutlarının koyuluk payı (hava kapalıyken 1: eski gölge). */
    fairK: { value: 1 },
  };
  private readonly mat = new THREE.ShaderMaterial({
    uniforms: this.u, vertexShader: VS, fragmentShader: FS, transparent: true, depthTest: false, depthWrite: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcColorFactor,
    blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
  });

  get texture(): THREE.Texture | null {
    return this.rt?.texture ?? null;
  }

  /**
   * Lekeler. pos: bulutun merkezi (x, z) ve lekenin merkezden farkı (dx, dz); dat: yarıçap, koyuluk, sıra, tür. Alanın kenarını aşan
   * leke öbür kenarda da çizilir (doku sarar).
   */
  set(pos: number[], dat: number[], span: number, res: number): void {
    const n = pos.length / 4;
    const p: number[] = [];
    const d: number[] = [];
    const e: number[] = [];
    const h = span / 2;
    const add = (i: number, tx: number, tz: number) => {
      p.push(pos[i * 4], pos[i * 4 + 1], pos[i * 4 + 2], pos[i * 4 + 3]);
      d.push(dat[i * 4], dat[i * 4 + 1], dat[i * 4 + 2], dat[i * 4 + 3]);
      e.push(tx, tz);
    };
    for (let i = 0; i < n; i++) {
      add(i, 0, 0);
      const x = pos[i * 4] + pos[i * 4 + 2];
      const z = pos[i * 4 + 1] + pos[i * 4 + 3];
      const r = dat[i * 4] * 1.3;
      const ex = x - r < -h ? 1 : x + r > h ? -1 : 0;
      const ez = z - r < -h ? 1 : z + r > h ? -1 : 0;
      if (ex) add(i, ex, 0);
      if (ez) add(i, 0, ez);
      if (ex && ez) add(i, ex, ez);
    }
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
    g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('sPos', new THREE.InstancedBufferAttribute(Float32Array.from(p), 4));
    g.setAttribute('sDat', new THREE.InstancedBufferAttribute(Float32Array.from(d), 4));
    g.setAttribute('sTile', new THREE.InstancedBufferAttribute(Float32Array.from(e), 2));
    g.instanceCount = p.length / 4;
    if (this.mesh) {
      this.scene.remove(this.mesh);
      this.mesh.geometry.dispose();
    }
    this.mesh = new THREE.Mesh(g, this.mat);
    this.mesh.frustumCulled = false;
    this.scene.add(this.mesh);
    this.u.span.value = span;
    this.u.px.value = span / res;
    if (this.rt && this.rt.width !== res) {
      this.rt.dispose();
      this.rt = null;
    }
    this.rt ??= new THREE.WebGLRenderTarget(res, res, {
      format: THREE.RedFormat, type: THREE.UnsignedByteType, depthBuffer: false, stencilBuffer: false, generateMipmaps: true,
      minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping,
    });
  }

  /** Haritayı o anki havayla çiz. fairK: açık hava bulutlarının payı. */
  draw(renderer: THREE.WebGLRenderer, driftX: number, driftZ: number, fairK: number): void {
    if (!this.rt || !this.mesh) return;
    this.u.drift.value.set(driftX, driftZ);
    this.u.fairK.value = fairK;
    const was = renderer.getRenderTarget();
    const alpha = renderer.getClearAlpha();
    renderer.getClearColor(_clear);
    const { autoClear } = renderer;
    renderer.setClearColor(0x000000, 0);
    renderer.autoClear = true;
    renderer.setRenderTarget(this.rt);
    renderer.render(this.scene, this.cam);
    renderer.setRenderTarget(was);
    renderer.setClearColor(_clear, alpha);
    renderer.autoClear = autoClear;
  }

  dispose(): void {
    this.rt?.dispose();
    this.rt = null;
    this.mesh?.geometry.dispose();
    this.mesh = null;
    this.scene.clear();
  }
}
