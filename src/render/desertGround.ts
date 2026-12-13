// Kanyonlar zemininin piksel başına girdileri (2026-12-13). Eskiden 128 hücrelik parçaların köşeleri renk, normal, arazinin
// kapalılığı, su derinliği ve kaide payı taşıyordu; tam çözünürlük 43 km'ye dek çiziliyordu (telefon ekranında 270–600 bin üçgen,
// ekran kartının karedeki işinin %70–90'ı arazi). Şimdi ağ öteki haritalardaki dörtlü ağaç (groundMesh.ts), bunlar dokulardan
// okunur (terrain.ts desertGroundMaterial); ağ seyrekleşince görünüş değişmez, uzaktaki yar ve kanyon da tam çözünürlükte gölgeli.
//
// - Yükseklik: boyacının yükseklik dokusu (groundPaint.ts gHeightTex, yarım duyarlık): su derinliği.
// - dzSurf (ekran kartında hesaplanır: harita açılınca bütünü, arazi düzleşince o yer): normal (xz), arazinin kapalılığı (sekiz
//   yönde ~2 km'ye dek ufuk; eski köşe hesabıyla aynı adımlar), anıt vadisi payı.
// - dzAux (işlemcide): ardıç örtüsü (orman × yapı açıklıkları; açıklık değişince o yer) ve taş sütun kaidesinin payı.

import * as THREE from 'three';
import { MAP_HALF, MAP_SCALE, MAP_SIZE } from '../sim/mapData';
import { TERRAIN_CELL, TERRAIN_N, TERRAIN_W } from '../sim/terrain';
import { kanyonPillars, monumentShare, pedestalShare } from '../sim/mapKanyon';
import { merge } from './groundPaint';
import { clearFactorIn, clearingsIn, clearingsVersion, forestGrid } from './landcover';
import type { Circle } from './landcoverGen';

/** Çöl zemininin dokuları (terrain.ts desertGroundMaterial). dzGrid: ızgaranın köşe sayısı, harita boyu (m). */
export const desertU = {
  dzSurf: { value: null as THREE.Texture | null },
  dzAux: { value: null as THREE.Texture | null },
  dzGrid: { value: new THREE.Vector4(TERRAIN_W, 1, 0, 0) },
};

/** Arazinin kapalılığı: sekiz yönde bu adımlarda (hücre) ufkun yüksekliği. */
const AO_STEPS = [1, 2, 4, 7, 11, 16];
const AO_REACH = 16;
/** Anıt vadisi payı bu kadar seyrek ızgarada hesaplanır (pahalı işlev; havzanın kenarı kilometrelerce yumuşak). */
const MON_STEP = 4;

/**
 * Yönlerin adımları sabit sayı olarak yazılır: kayma eski köşe hesabındaki gibi Math.round(cos · s) (yarım değere düşen adım
 * yok). Haritanın dışına taşan adım sayılmaz (dışa doğru sonrakiler de taşar).
 */
function occGlsl(): string {
  const out: string[] = [];
  for (let d = 0; d < 8; d++) {
    const dx = Math.cos((d * Math.PI) / 4);
    const dz = Math.sin((d * Math.PI) / 4);
    out.push('  best = 0.0;');
    for (const s of AO_STEPS) {
      out.push(`  q = c + ivec2( ${Math.round(dx * s)}, ${Math.round(dz * s)} );`);
      out.push(`  if ( q.x >= 0 && q.y >= 0 && q.x <= N && q.y <= N ) best = max( best, ( texelFetch( hTex, q, 0 ).r - h0 ) * ${(1 / s).toFixed(7)} );`);
    }
    out.push('  best /= cell;');
    out.push('  occ += best * inversesqrt( 1.0 + best * best );');
  }
  return out.join('\n');
}

const VS = /* glsl */ `
precision highp float;
in vec3 position;
void main() { gl_Position = vec4( position.xy, 0.0, 1.0 ); }
`;

const FS = /* glsl */ `
precision highp float;
precision highp int;
precision highp sampler2D;
uniform sampler2D hTex;
uniform sampler2D monTex;
uniform float cell;
const int N = ${TERRAIN_N};
const float MON_N = ${TERRAIN_N / MON_STEP}.0;
out vec4 oSurf;
float hc( ivec2 p ) { return max( texelFetch( hTex, clamp( p, ivec2( 0 ), ivec2( N ) ), 0 ).r, 0.0 ); }
void main() {
  ivec2 c = ivec2( gl_FragCoord.xy );
  float h0 = texelFetch( hTex, c, 0 ).r;
  // Normal: kuru yüksekliklerden merkezi fark (eski köşe normaliyle aynı)
  vec3 n = normalize( vec3( hc( c - ivec2( 1, 0 ) ) - hc( c + ivec2( 1, 0 ) ), 2.0 * cell, hc( c - ivec2( 0, 1 ) ) - hc( c + ivec2( 0, 1 ) ) ) );
  float occ = 0.0;
  float best;
  ivec2 q;
${occGlsl()}
  occ = min( 0.62, occ * 0.15625 );
  float mon = texture( monTex, ( vec2( c ) * ( MON_N / float( N ) ) + 0.5 ) / ( MON_N + 1.0 ) ).r;
  // Normal 128 ± 127 ile (düz yer tam 128): yarım değerin yuvarlanması kartlar arasında farklı
  oSurf = vec4( n.xz * ( 127.0 / 255.0 ) + 128.0 / 255.0, occ / 0.62, mon );
}
`;

function dataTexture(data: Uint8Array, w: number, format: THREE.PixelFormat, mips: boolean): THREE.DataTexture {
  const t = new THREE.DataTexture(data, w, w, format, THREE.UnsignedByteType);
  t.magFilter = THREE.LinearFilter;
  t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
  t.generateMipmaps = mips;
  // Satırlar dörder bayta denk gelmiyor (2.049 ve 513 köşe)
  t.unpackAlignment = 1;
  t.colorSpace = THREE.NoColorSpace;
  t.needsUpdate = true;
  return t;
}

/** İki kanallı dokunun bir dikdörtgenini yükle. Doku daha yüklenmediyse yapılacak bir şey yok (ilk kullanımda tamamı gider). */
function uploadRG(renderer: THREE.WebGLRenderer, tex: THREE.Texture, data: Uint8Array, x: number, y: number, w: number, h: number): boolean {
  const gl = renderer.getContext() as WebGL2RenderingContext;
  const id = (renderer.properties.get(tex) as { __webglTexture?: WebGLTexture }).__webglTexture;
  if (!id) return false;
  renderer.state.bindTexture(gl.TEXTURE_2D, id);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.pixelStorei(gl.UNPACK_ROW_LENGTH, TERRAIN_W);
  gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, x);
  gl.pixelStorei(gl.UNPACK_SKIP_ROWS, y);
  gl.texSubImage2D(gl.TEXTURE_2D, 0, x, y, w, h, gl.RG, gl.UNSIGNED_BYTE, data);
  gl.pixelStorei(gl.UNPACK_ROW_LENGTH, 0);
  gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, 0);
  gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0);
  return true;
}

export class DesertSurface {
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private readonly pass: THREE.RawShaderMaterial;
  private rt: THREE.WebGLRenderTarget | null = null;
  private aux: THREE.DataTexture | null = null;
  private auxData: Uint8Array | null = null;
  private mon: THREE.DataTexture | null = null;
  /** Yeniden hesaplanacak yerler (doku pikseli: x, y, en, boy); full: bütünü (harita açıldı, bağlam yeniden kuruldu). */
  private rects: [number, number, number, number][] = [];
  private full = false;
  private active = false;
  private clearVersion = -1;
  private circles = new Map<string, Circle>();

  constructor(private readonly renderer: THREE.WebGLRenderer, height: { value: THREE.Texture | null }) {
    this.pass = new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3,
      uniforms: { hTex: height, monTex: { value: null }, cell: { value: 1 } },
      vertexShader: VS,
      fragmentShader: FS,
      depthTest: false,
      depthWrite: false,
      blending: THREE.NoBlending,
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const quad = new THREE.Mesh(g, this.pass);
    quad.frustumCulled = false;
    this.scene.add(quad);
    this.scene.matrixWorldAutoUpdate = false;
    // Telefon arka plana atılınca ekran kartı bağlamı kaybolabilir: hesaplanan doku gider (öbürleri dizilerinden yeniden yüklenir)
    renderer.domElement.addEventListener('webglcontextrestored', () => {
      if (this.active) this.full = true;
    });
  }

  /** Harita açıldı (çöl): girdiler baştan kurulur; ekran kartındaki hesap ilk güncellemede (sync). */
  load(): void {
    this.active = true;
    const W = TERRAIN_W;
    const N = TERRAIN_N;
    const cell = TERRAIN_CELL;
    const half = MAP_HALF;
    const k = MAP_SCALE;
    desertU.dzGrid.value.set(W, MAP_SIZE, 0, 0);
    (this.pass.uniforms.cell as THREE.IUniform<number>).value = cell;
    const M = N / MON_STEP + 1;
    const md = new Uint8Array(M * M);
    for (let j = 0, o = 0; j < M; j++) {
      for (let i = 0; i < M; i++, o++) md[o] = Math.round(255 * monumentShare(-half + i * MON_STEP * cell, -half + j * MON_STEP * cell, k));
    }
    this.mon?.dispose();
    this.mon = dataTexture(md, M, THREE.RedFormat, false);
    (this.pass.uniforms.monTex as THREE.IUniform<THREE.Texture | null>).value = this.mon;
    // Ardıç örtüsü (açıklıklar ilk güncellemede) ve kaide payı: yalnız sütunların çevresinde hesaplanır
    const ad = new Uint8Array(W * W * 2);
    for (let i = 0; i < W * W; i++) ad[i * 2] = forestGrid[i];
    for (const p of kanyonPillars(MAP_SIZE)) {
      const e = p.r * p.ped * 1.9 * Math.max(p.ax, 1 / p.ax);
      const i0 = Math.max(0, Math.floor((p.x - e + half) / cell));
      const i1 = Math.min(N, Math.ceil((p.x + e + half) / cell));
      const j0 = Math.max(0, Math.floor((p.z - e + half) / cell));
      const j1 = Math.min(N, Math.ceil((p.z + e + half) / cell));
      for (let j = j0; j <= j1; j++) {
        for (let i = i0; i <= i1; i++) {
          const o = (j * W + i) * 2 + 1;
          if (!ad[o]) ad[o] = Math.round(255 * pedestalShare(-half + i * cell, -half + j * cell, k));
        }
      }
    }
    this.aux?.dispose();
    this.auxData = ad;
    this.aux = dataTexture(ad, W, THREE.RGFormat, true);
    desertU.dzAux.value = this.aux;
    this.circles.clear();
    this.clearVersion = -1;
    this.rects.length = 0;
    this.full = true;
  }

  /** Haritada çöl yok: dokular bırakılır. */
  off(): void {
    if (!this.active) return;
    this.active = false;
    this.rt?.dispose();
    this.rt = null;
    this.aux?.dispose();
    this.aux = null;
    this.auxData = null;
    this.mon?.dispose();
    this.mon = null;
    desertU.dzSurf.value = desertU.dzAux.value = null;
    (this.pass.uniforms.monTex as THREE.IUniform<THREE.Texture | null>).value = null;
    this.circles.clear();
    this.rects.length = 0;
    this.full = false;
  }

  /** Arazi düzleşti (ızgara köşe sıraları, dahil): o yerin ve kapalılığına değen çevresinin hesabı yenilenir. */
  region(i0: number, j0: number, i1: number, j1: number): void {
    if (!this.active || this.full) return;
    const a = Math.max(0, i0 - AO_REACH - 1);
    const b = Math.max(0, j0 - AO_REACH - 1);
    const c = Math.min(TERRAIN_N, i1 + AO_REACH + 1);
    const d = Math.min(TERRAIN_N, j1 + AO_REACH + 1);
    if (c >= a && d >= b) this.rects.push([a, b, c - a + 1, d - b + 1]);
  }

  /** Her kare, çizimden önce: yapı açıklıkları ve bekleyen hesaplar. */
  sync(): void {
    if (!this.active) return;
    if (this.clearVersion !== clearingsVersion()) {
      this.clearVersion = clearingsVersion();
      this.reclear();
    }
    if (this.full) {
      this.full = false;
      this.rects = [[0, 0, TERRAIN_W, TERRAIN_W]];
    }
    if (this.rects.length) this.draw();
  }

  private draw(): void {
    const r = this.renderer;
    if (!this.rt) {
      this.rt = new THREE.WebGLRenderTarget(TERRAIN_W, TERRAIN_W, {
        depthBuffer: false,
        stencilBuffer: false,
        generateMipmaps: true,
        minFilter: THREE.LinearMipmapLinearFilter,
        magFilter: THREE.LinearFilter,
        colorSpace: THREE.NoColorSpace,
      });
      this.rt.scissorTest = true;
    }
    const rt = this.rt;
    desertU.dzSurf.value = rt.texture;
    const prev = r.getRenderTarget();
    const auto = r.autoClear;
    r.autoClear = false;
    const list = this.rects;
    this.rects = [];
    list.forEach((q, n) => {
      // Küçük düzeyler bir kez, en son dikdörtgenden sonra
      rt.texture.generateMipmaps = n === list.length - 1;
      rt.scissor.set(q[0], q[1], q[2], q[3]);
      r.setRenderTarget(rt);
      r.render(this.scene, this.cam);
    });
    rt.texture.generateMipmaps = true;
    r.setRenderTarget(prev);
    r.autoClear = auto;
  }

  /** Yapı ve yol açıklıkları (bütün daireler, üssünki de: eski köşe rengiyle aynı): yalnız eklenen ve kalkanların çevresi. */
  private reclear(): void {
    const data = this.auxData;
    const tex = this.aux;
    if (!data || !tex) return;
    const half = MAP_HALF;
    const next = new Map<string, Circle>();
    for (const o of clearingsIn(-half, -half, half, half)) next.set(`${o.x.toFixed(1)}|${o.z.toFixed(1)}|${o.r.toFixed(1)}`, o);
    const areas: [number, number, number, number][] = [];
    const ring = (o: Circle) => areas.push([o.x - o.r * 1.4, o.z - o.r * 1.4, o.x + o.r * 1.4, o.z + o.r * 1.4]);
    for (const [key, o] of next) if (!this.circles.has(key)) ring(o);
    for (const [key, o] of this.circles) if (!next.has(key)) ring(o);
    this.circles = next;
    if (!areas.length) return;
    const W = TERRAIN_W;
    const N = TERRAIN_N;
    const cell = TERRAIN_CELL;
    let sent = false;
    for (const [x0, z0, x1, z1] of merge(areas)) {
      const i0 = Math.max(0, Math.floor((x0 + half) / cell));
      const i1 = Math.min(N, Math.ceil((x1 + half) / cell));
      const j0 = Math.max(0, Math.floor((z0 + half) / cell));
      const j1 = Math.min(N, Math.ceil((z1 + half) / cell));
      if (i1 < i0 || j1 < j0) continue;
      const near = clearingsIn(x0 - 50, z0 - 50, x1 + 50, z1 + 50);
      for (let j = j0; j <= j1; j++) {
        for (let i = i0; i <= i1; i++) {
          const k = j * W + i;
          const f = forestGrid[k];
          data[k * 2] = f ? Math.round(f * clearFactorIn(near, -half + i * cell, -half + j * cell)) : 0;
        }
      }
      if (uploadRG(this.renderer, tex, data, i0, j0, i1 - i0 + 1, j1 - j0 + 1)) sent = true;
    }
    if (sent) {
      // Küçük düzeyler (uzakta ardıç lekeleri kıpırdamasın) baştan
      const gl = this.renderer.getContext() as WebGL2RenderingContext;
      gl.generateMipmap(gl.TEXTURE_2D);
    }
  }
}
