// Anket sahnesinin kulesi, ara vermeden döner (2026-12-25, kullanıcı: "tık tık yapar gibi hareket ediyor"). Hazır kareler 5° arayla;
// aradaki açı, kulenin gerçek geometrisi (public/anket/kule.bin: kameranın gördüğü üçgenler) o açıya döndürülüp her noktanın rengi iki
// komşu kareden okunarak çizilir. Nokta karelerden birinde bir parçanın arkasındaysa (o açının derinliğinden bilinir) rengi ötekinden
// gelir. Böylece ışık, gölge ve boya çekimin aynısı kalır, hareket ekran hızındadır; bellekte daha çok kare gerekmez.
//
// Kendi küçük WebGL2 çizicisi: oyunun çizicisi ana menünün haritasında kalır. Kurulamazsa sahne 2B kareleri çizer (pollScene.ts).

import { glLevel } from '../glGuard';

/** Hazır karelerin sayfası ve kutusu (1280×720'lik çekimde), arka planın yan payı. */
export interface TurretSheet { x: number; y: number; w: number; h: number; cols: number; keys: number; side: number }
/** Çekimin tuvaldeki yeri: çekim pikseli × k + (ox, oy), CSS px; tuvalin boyu da CSS px. */
export interface TurretView { k: number; ox: number; oy: number; w: number; h: number }

const FRAME_W = 1280;
const FRAME_H = 720;
/** Dönüşün iki ucu (derece) ve namlunun yükselişi: ortada 54°, uçlarda 34° (çekimdeki gibi). */
const AZ = 50;
const elevation = (az: number): number => 54 - 20 * (az / AZ) ** 2;
/** Kare derinliğinin çözünürlüğü (kutuya göre). */
const DEPTH_SCALE = 1.5;

const MESH_VS = `#version 300 es
precision highp float;
layout(location = 0) in vec3 p;
uniform mat4 vp;
uniform vec3 pv, lo, st;
uniform int turret; // ilk köşeler kule, gerisi beşik ve namlular
uniform vec4 a, a0, a1; // cos/sin dönüş, cos/sin yükseliş: çizilen açı ve iki komşu kare
uniform vec4 to; // çekim → hedef: ölçek, kayma (ndc)
out vec4 k0, k1;
vec4 clip(vec3 q, vec4 t) {
  if (gl_VertexID >= turret) q = pv + vec3(q.x, q.y * t.z + q.z * t.w, -q.y * t.w + q.z * t.z);
  q = vec3(q.x * t.x - q.z * t.y, q.y, q.x * t.y + q.z * t.x);
  return vp * vec4(q, 1.0);
}
void main() {
  vec3 q = lo + p * st;
  k0 = clip(q, a0);
  k1 = clip(q, a1);
  vec4 c = clip(q, a);
  gl_Position = vec4(c.x * to.x + c.w * to.z, c.y * to.y + c.w * to.w, c.z, c.w);
}`;

const COMMON = `#version 300 es
precision highp float;
uniform sampler2D plate, sheet, d0, d1, m0, m1;
uniform vec4 box; // x, y, w, h
uniform vec4 at; // iki karenin sayfadaki köşesi
uniform vec2 sheetSize, plateSize;
uniform float side, f;
out vec4 o;
vec3 ground(vec2 q) { return texture(plate, (q + vec2(side, 0.0)) / plateSize).rgb; }
vec3 frame(vec2 q, vec2 org) {
  vec4 c = texture(sheet, (org + clamp(q - box.xy, vec2(0.5), box.zw - 0.5)) / sheetSize);
  return c.rgb + ground(q) * (1.0 - c.a);
}`;

const MESH_FS = `${COMMON}
in vec4 k0, k1;
vec2 px(vec4 c) { return vec2(0.5 + 0.5 * c.x / c.w, 0.5 - 0.5 * c.y / c.w) * vec2(${FRAME_W}.0, ${FRAME_H}.0); }
float dist(sampler2D d, vec2 t) { float z = texture(d, vec2(t.x, 1.0 - t.y)).r; return 100.0 / (1000.0 - z * 999.9); }
float seen(sampler2D d, vec2 q, float w) {
  vec2 t = (q - box.xy) / box.zw, e = 0.9 / box.zw;
  float n = min(min(dist(d, t + vec2(e.x, 0.0)), dist(d, t - vec2(e.x, 0.0))), min(dist(d, t + vec2(0.0, e.y)), dist(d, t - vec2(0.0, e.y))));
  return 1.0 - smoothstep(0.05, 0.12, w - min(n, dist(d, t)));
}
void main() {
  vec2 q0 = px(k0), q1 = px(k1);
  float w0 = (1.0 - f) * max(0.02, seen(d0, q0, k0.w)), w1 = f * max(0.02, seen(d1, q1, k1.w));
  o = vec4((frame(q0, at.xy) * w0 + frame(q1, at.zw) * w1) / (w0 + w1), 1.0);
}`;

/** Kare derinliği çizilirken kulenin örttüğü yerler 1. */
const MASK_FS = `#version 300 es
precision highp float;
in vec4 k0, k1;
out vec4 o;
void main() { o = vec4(1.0); }`;

const BACK_VS = `#version 300 es
precision highp float;
uniform vec4 to;
out vec2 q;
void main() {
  vec2 n = vec2(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0);
  gl_Position = vec4(n, 0.0, 1.0);
  vec2 c = (n - to.zw) / to.xy;
  q = vec2(0.5 + 0.5 * c.x, 0.5 - 0.5 * c.y) * vec2(${FRAME_W}.0, ${FRAME_H}.0);
}`;

// Kulenin dışı: gövde ve pist iki karenin karışımı (kulenin gölgesi döner); karede kulenin örttüğü yer ötekinden, ikisi de örtüyorsa arka plandan
const BACK_FS = `${COMMON}
in vec2 q;
float hid(sampler2D m, vec2 t) {
  vec2 e = 1.6 / box.zw;
  float v = 0.0;
  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) v = max(v, texture(m, vec2(t.x + e.x * float(i), 1.0 - t.y - e.y * float(j))).r);
  return v;
}
void main() {
  vec2 t = (q - box.xy) / box.zw;
  vec3 c = ground(q);
  if (t.x > 0.0 && t.y > 0.0 && t.x < 1.0 && t.y < 1.0) {
    float w0 = (1.0 - f) * (1.0 - hid(m0, t)), w1 = f * (1.0 - hid(m1, t));
    if (w0 + w1 > 0.0005) c = (frame(q, at.xy) * w0 + frame(q, at.zw) * w1) / (w0 + w1);
  }
  o = vec4(c, 1.0);
}`;

type Prog = { p: WebGLProgram; u: Record<string, WebGLUniformLocation> };
type Key = { i: number; fb: WebGLFramebuffer; depth: WebGLTexture; mask: WebGLTexture };
type Mesh = { turret: number; tris: number; vp: Float32Array; pv: Float32Array; lo: Float32Array; st: Float32Array; pos: Uint16Array; idx: Uint16Array };

function readMesh(b: ArrayBuffer): Mesh {
  const [turret, verts, tris] = new Uint32Array(b, 0, 3);
  const f = new Float32Array(b, 12, 25);
  return {
    turret, tris, vp: f.slice(0, 16), pv: f.slice(16, 19), lo: f.slice(19, 22), st: f.slice(22, 25).map((v) => v * 65535),
    pos: new Uint16Array(b, 112, verts * 3), idx: new Uint16Array(b, 112 + verts * 6, tris * 3),
  };
}

export class PollTurret {
  private back!: Prog;
  private mesh!: Prog;
  private mask!: Prog;
  private vao!: WebGLVertexArrayObject;
  private none!: WebGLVertexArrayObject;
  private keys: Key[] = [];
  private tex: WebGLTexture[] = [];
  private lost = false;
  private last: { az: number; v: TurretView } | null = null;

  private constructor(private readonly gl: WebGL2RenderingContext, private readonly data: Mesh, private readonly plate: HTMLImageElement,
    private readonly sheet: HTMLImageElement, private readonly s: TurretSheet) {
    this.build();
    gl.canvas.addEventListener('webglcontextlost', this.onLost);
    gl.canvas.addEventListener('webglcontextrestored', this.onBack);
  }

  /** WebGL2 yoksa ya da dosya açılamazsa null: sahne 2B karelerle sürer (tuval o zaman henüz bağlanmamıştır). */
  static async create(el: HTMLCanvasElement, url: string, plate: HTMLImageElement, sheet: HTMLImageElement, s: TurretSheet): Promise<PollTurret | null> {
    if (glLevel() > 0) return null;
    try {
      const r = await fetch(url);
      if (!r.ok || !r.body) return null;
      const data = readMesh(await new Response(r.body.pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
      const gl = el.getContext('webgl2', { alpha: false, antialias: true, depth: true, powerPreference: 'high-performance' });
      if (!gl) return null;
      if (gl.getParameter(gl.MAX_TEXTURE_SIZE) < Math.max(sheet.naturalWidth, plate.naturalWidth)) return null;
      return new PollTurret(gl, data, plate, sheet, s);
    } catch {
      return null;
    }
  }

  dispose(): void {
    const { gl } = this;
    gl.canvas.removeEventListener('webglcontextlost', this.onLost);
    gl.canvas.removeEventListener('webglcontextrestored', this.onBack);
    gl.getExtension('WEBGL_lose_context')?.loseContext();
  }

  private readonly onLost = (e: Event): void => {
    e.preventDefault();
    this.lost = true;
  };

  private readonly onBack = (): void => {
    this.lost = false;
    this.build();
    if (this.last) this.draw(this.last.az, this.last.v);
  };

  /** az: −50 (sol) … +50 (sağ) derece. */
  draw(az: number, v: TurretView): void {
    this.last = { az, v };
    if (this.lost) return;
    const { gl, s } = this;
    const at = Math.max(0, Math.min(s.keys - 1, ((az + AZ) / (2 * AZ)) * (s.keys - 1)));
    const i = Math.min(s.keys - 2, Math.floor(at));
    const f = at - i;
    // Sıra önemli: komşu kareye geçince ortak karenin derinliği yeniden çizilmez
    const [a, b] = [this.key(i, i + 1), this.key(i + 1, i)];
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    const to = [(FRAME_W * v.k) / v.w, (FRAME_H * v.k) / v.h, (2 * (v.ox + (FRAME_W / 2) * v.k)) / v.w - 1, 1 - (2 * (v.oy + (FRAME_H / 2) * v.k)) / v.h];
    [this.tex[0], this.tex[1], a.depth, b.depth, a.mask, b.mask].forEach((t, n) => {
      gl.activeTexture(gl.TEXTURE0 + n);
      gl.bindTexture(gl.TEXTURE_2D, t);
    });
    const org = (n: number): number[] => [(n % s.cols) * s.w, Math.floor(n / s.cols) * s.h];
    for (const q of [this.back, this.mesh]) {
      gl.useProgram(q.p);
      gl.uniform4f(q.u.to, to[0], to[1], to[2], to[3]);
      gl.uniform4f(q.u.at, org(i)[0], org(i)[1], org(i + 1)[0], org(i + 1)[1]);
      gl.uniform1f(q.u.f, f);
    }
    gl.disable(gl.DEPTH_TEST);
    gl.useProgram(this.back.p);
    gl.bindVertexArray(this.none);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.DEPTH_TEST);
    gl.useProgram(this.mesh.p);
    this.angle(this.mesh, 'a', az);
    this.angle(this.mesh, 'a0', this.azOf(i));
    this.angle(this.mesh, 'a1', this.azOf(i + 1));
    gl.bindVertexArray(this.vao);
    gl.drawElements(gl.TRIANGLES, this.data.tris * 3, gl.UNSIGNED_SHORT, 0);
  }

  private azOf(i: number): number {
    return -AZ + (2 * AZ * i) / (this.s.keys - 1);
  }

  private angle(q: Prog, name: string, az: number): void {
    const a = (az * Math.PI) / 180;
    const e = (elevation(az) * Math.PI) / 180;
    this.gl.uniform4f(q.u[name], Math.cos(a), Math.sin(a), Math.cos(e), Math.sin(e));
  }

  /** i karesinin derinliği ve örtüsü; bellekte yalnız iki kare (keep: bu çizimde gereken öteki). */
  private key(i: number, keep: number): Key {
    const had = this.keys.find((k) => k.i === i);
    if (had) return had;
    const k = this.keys.find((q) => q.i !== keep) ?? this.keys[0];
    k.i = i;
    const { gl, s, data } = this;
    gl.bindFramebuffer(gl.FRAMEBUFFER, k.fb);
    gl.viewport(0, 0, Math.round(s.w * DEPTH_SCALE), Math.round(s.h * DEPTH_SCALE));
    gl.enable(gl.DEPTH_TEST);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.useProgram(this.mask.p);
    gl.uniform4f(this.mask.u.to, FRAME_W / s.w, FRAME_H / s.h, (FRAME_W - 2 * s.x) / s.w - 1, 1 - (FRAME_H - 2 * s.y) / s.h);
    for (const n of ['a', 'a0', 'a1']) this.angle(this.mask, n, this.azOf(i));
    gl.bindVertexArray(this.vao);
    gl.drawElements(gl.TRIANGLES, data.tris * 3, gl.UNSIGNED_SHORT, 0);
    return k;
  }

  private build(): void {
    const { gl, data, s } = this;
    this.back = this.program(BACK_VS, BACK_FS);
    this.mesh = this.program(MESH_VS, MESH_FS);
    this.mask = this.program(MESH_VS, MASK_FS);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    this.tex = [this.plate, this.sheet].map((img) => {
      const t = this.texture(gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img);
      return t;
    });
    const dw = Math.round(s.w * DEPTH_SCALE);
    const dh = Math.round(s.h * DEPTH_SCALE);
    this.keys = [-1, -2].map((i) => {
      const depth = this.texture(gl.NEAREST);
      gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, dw, dh);
      const mask = this.texture(gl.NEAREST);
      gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, dw, dh);
      const fb = gl.createFramebuffer()!;
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, mask, 0);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, depth, 0);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('fb');
      return { i, fb, depth, mask };
    });
    this.none = gl.createVertexArray()!;
    this.vao = gl.createVertexArray()!;
    gl.bindVertexArray(this.vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, data.pos, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, true, 6, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, data.idx, gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    for (const q of [this.back, this.mesh, this.mask]) {
      gl.useProgram(q.p);
      gl.uniformMatrix4fv(q.u.vp, false, data.vp);
      gl.uniform3fv(q.u.pv, data.pv);
      gl.uniform3fv(q.u.lo, data.lo);
      gl.uniform3fv(q.u.st, data.st);
      gl.uniform1i(q.u.turret, data.turret);
      ['plate', 'sheet', 'd0', 'd1', 'm0', 'm1'].forEach((n, i) => gl.uniform1i(q.u[n], i));
      gl.uniform4f(q.u.box, s.x, s.y, s.w, s.h);
      gl.uniform2f(q.u.sheetSize, this.sheet.naturalWidth, this.sheet.naturalHeight);
      gl.uniform2f(q.u.plateSize, FRAME_W + 2 * s.side, FRAME_H);
      gl.uniform1f(q.u.side, s.side);
    }
  }

  private texture(filter: number): WebGLTexture {
    const { gl } = this;
    const t = gl.createTexture()!;
    gl.bindTexture(gl.TEXTURE_2D, t);
    for (const n of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, n, filter);
    for (const n of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, n, gl.CLAMP_TO_EDGE);
    return t;
  }

  private program(vs: string, fs: string): Prog {
    const { gl } = this;
    const p = gl.createProgram()!;
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]] as const) {
      const h = gl.createShader(type)!;
      gl.shaderSource(h, src);
      gl.compileShader(h);
      gl.attachShader(p, h);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error((gl.getAttachedShaders(p) ?? []).map((h) => gl.getShaderInfoLog(h)).join('\n') || gl.getProgramInfoLog(p) || 'link');
    const u: Record<string, WebGLUniformLocation> = {};
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) as number;
    for (let i = 0; i < n; i++) {
      const name = gl.getActiveUniform(p, i)!.name;
      u[name] = gl.getUniformLocation(p, name)!;
    }
    return { p, u };
  }
}
