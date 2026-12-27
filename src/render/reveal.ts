// Görünüm açılışı (2026-12-18, kullanıcı tasarımı): günlük mağazada bir görünüm alınınca uçak gece, geniş, yılbaşı için süslenmiş bir
// hangarda karanlıkta durur. Tavan projektörleri arkadan öne sıra sıra yanar (her sırada şalter sesi: ui/reveal.ts), uçak önce
// siluettir; sonra süs ampulleri, en son görünümün kendi ışıkları yanar. Kamera bu sırada yavaşça yaklaşır.
//
// Hangar Blender'da kurulur ve pişirilir (tools/blender/hangar.py → public/hangar): her lamba sırasının, ayın, süslerin ve küçük
// ortam ışıklarının payı ayrı kanaldadır, gölgelendirici (revealShaders.ts) o anki ağırlıklarla toplar. Böylece yüzlerce ışık
// telefonda da bedavaya gelir; canlı hesaplanan yalnız uçağın ışığı, gölgesi, lambaların parıltısı ve cilalı zemindeki yansımadır.
//
// Görüntü yarım kayan noktalı hedefe çizilir, parlama ve ton eşlemesi son geçişte (Film). Açılıştan sonra uçak oyuncu sürükleyince
// döner (kendiliğinden dönmez); hangar ışıkları kapatılınca süsler, ofis ve ay ışığı kalır.

import * as THREE from 'three';
import { BITMAPS, buildAircraftModel, gltf, groundLift, propU, type AircraftModel } from './models';
import { applyFestive, festU, festiveTick } from './festive';
import { archU } from './arch';
import { atmoU } from './atmosphere';
import { lampU, updateLamps } from './lamps';
import { gearHeight, groundAngle } from '../sim/aircraft/flightModel';
import type { AircraftSpec } from '../sim/aircraft/specs';
import type { SkinDef } from '../skins';
import { mulberry32 } from '../core/math';
import * as GL from './revealShaders';

const { ROW_Z, LAMP_X, lampY } = GL;

// ---------------------------------------------------------------- dosyalar

interface Hall {
  geos: Map<string, THREE.BufferGeometry>;
  tex: Record<'govde' | 'zemin', THREE.Texture[]>;
  /** Kanal ölçekleri: ay, süs, ortam (sıralarınki 1). */
  amb: [number, number, number];
  /** Pişirmedeki uçak yarıçapı ve uçağın çevresindeki kümeler: açı (derece), uçağın ucundan uzaklık (m). */
  r: number;
  kume: [number, number][];
  /** x, y, z, renk, küme (−1 sabit, 27 tabela), yarıçap. */
  ampul: [number, number, number, number, number, number][];
}

let hall: Promise<Hall> | null = null;

/** Hangar dosyalarını indirip çöz (bir kez; bölmeye girilince önceden çağrılır). Telefonda yarı boy dokular. */
export function loadHall(small: boolean): Promise<Hall> {
  hall ??= fetchHall(small).catch((e: unknown) => {
    hall = null;
    throw e;
  });
  return hall;
}

/** Mağaza kapanınca bırakılır (çözülmüş ağ ~14 MB). */
export function dropHall(): void {
  void hall?.then((h) => {
    for (const g of h.geos.values()) g.dispose();
    for (const t of [...h.tex.govde, ...h.tex.zemin]) t.dispose();
  }, () => undefined);
  hall = null;
}

async function texture(url: string): Promise<THREE.Texture> {
  let t: THREE.Texture;
  if (BITMAPS) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`hangar ${res.status}: ${url}`);
    t = new THREE.Texture(await createImageBitmap(await res.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
    t.needsUpdate = true;
  } else t = await new THREE.TextureLoader().loadAsync(url);
  t.flipY = false;
  t.colorSpace = THREE.NoColorSpace;
  t.anisotropy = 4;
  return t;
}

/** Köşe renkleri 16 bitten 8 bite, normaller 8 bite (köşe başına 60 → 32 bayt). */
function compact(g: THREE.BufferGeometry): THREE.BufferGeometry {
  for (const name of ['color', 'color_1', 'color_2', 'color_3']) {
    const a = g.getAttribute(name) as THREE.BufferAttribute | undefined;
    if (!a || a.array instanceof Uint8Array) continue;
    const out = new Uint8Array(a.count * 4);
    if (a.itemSize === 4 && a.array instanceof Uint16Array) for (let i = 0; i < out.length; i++) out[i] = (a.array[i] + 128) / 257;
    else for (let i = 0; i < a.count; i++) out.set([a.getX(i) * 255, a.getY(i) * 255, a.getZ(i) * 255, a.itemSize > 3 ? a.getW(i) * 255 : 255], i * 4);
    g.setAttribute(name, new THREE.BufferAttribute(out, 4, true));
  }
  const n = g.getAttribute('normal') as THREE.BufferAttribute | undefined;
  if (n && !(n.array instanceof Int8Array)) {
    const out = new Int8Array(n.count * 4);
    for (let i = 0; i < n.count; i++) {
      out[i * 4] = Math.round(n.getX(i) * 127);
      out[i * 4 + 1] = Math.round(n.getY(i) * 127);
      out[i * 4 + 2] = Math.round(n.getZ(i) * 127);
    }
    g.setAttribute('normal', new THREE.BufferAttribute(out, 4, true));
  }
  return g;
}

async function fetchHall(small: boolean): Promise<Hall> {
  const base = `${import.meta.env.BASE_URL}hangar/`;
  const k = small ? '-k' : '';
  const set = (n: string) => Promise.all(['a', 'b', 'c'].map((c) => texture(`${base}${n}-${c}${k}.jpg`)));
  const [glb, meta, govde, zemin] = await Promise.all([
    gltf().then((l) => l.loadAsync(`${base}hangar.glb`)),
    fetch(`${base}hangar.json`).then((r) => {
      if (!r.ok) throw new Error(`hangar.json ${r.status}`);
      return r.json() as Promise<{ olcek: number[]; r: number; kume: [number, number][]; ampul: Hall['ampul'] }>;
    }),
    set('govde'), set('zemin'),
  ]);
  const geos = new Map<string, THREE.BufferGeometry>();
  glb.scene.traverse((o) => {
    const m = o as THREE.Mesh;
    if (m.isMesh) geos.set(m.name || m.parent?.name || '', compact(m.geometry));
  });
  return { geos, tex: { govde, zemin }, amb: [meta.olcek[6], meta.olcek[7], meta.olcek[8]], r: meta.r, kume: meta.kume, ampul: meta.ampul };
}

// ---------------------------------------------------------------- yardımcılar

/** Beton karosu (8 m, yinelenir): r ton, g cila, b ince pürüz. */
function concreteTile(S: number): THREE.DataTexture {
  const rnd = mulberry32(77);
  const octave = (n: number) => {
    const v = Float32Array.from({ length: n * n }, () => rnd());
    return (x: number, y: number) => {
      const fx = (x / S) * n;
      const fy = (y / S) * n;
      const i = Math.floor(fx);
      const j = Math.floor(fy);
      let u = fx - i;
      let w = fy - j;
      u = u * u * (3 - 2 * u);
      w = w * w * (3 - 2 * w);
      const i1 = (i + 1) % n;
      const j1 = ((j + 1) % n) * n;
      const j0 = j * n;
      return (v[j0 + i] * (1 - u) + v[j0 + i1] * u) * (1 - w) + (v[j1 + i] * (1 - u) + v[j1 + i1] * u) * w;
    };
  };
  const [a, b, c, d, e] = [5, 11, 27, 61, 128].map(octave);
  const [f, g] = [4, 13].map(octave);
  const out = new Uint8Array(S * S * 4);
  for (let y = 0, o = 0; y < S; y++) {
    for (let x = 0; x < S; x++, o += 4) {
      const lo = a(x, y) * 0.5 + b(x, y) * 0.3 + c(x, y) * 0.2;
      const hi = d(x, y) * 0.55 + e(x, y) * 0.45;
      out[o] = Math.min(255, (lo * 0.72 + hi * 0.28) * 255);
      out[o + 1] = Math.min(255, Math.max(0, (f(x, y) * 0.6 + g(x, y) * 0.4 - 0.5) * 1.5 + 0.5) * 255);
      out[o + 2] = (hi * 0.6 + rnd() * 0.4) * 255;
      out[o + 3] = 255;
    }
  }
  // Lastik izleri, çizikler, yağ damlaları
  const dot = (x: number, y: number, k: number, gl: number) => {
    const o = ((((Math.round(y) % S) + S) % S) * S + (((Math.round(x) % S) + S) % S)) * 4;
    out[o] *= k;
    out[o + 1] = Math.min(255, out[o + 1] * gl);
  };
  for (let i = 0; i < 70; i++) {
    let x = rnd() * S;
    let y = rnd() * S;
    let h = rnd() * 6.28;
    const n = S * (0.03 + rnd() * 0.22);
    for (let j = 0; j < n; j++) {
      dot(x, y, 0.8 + rnd() * 0.14, 0.8);
      x += Math.cos(h);
      y += Math.sin(h);
      h += (rnd() - 0.5) * 0.05;
    }
  }
  for (let i = 0; i < 34; i++) {
    const x = rnd() * S;
    const y = rnd() * S;
    const r = S * (0.003 + rnd() * 0.012);
    for (let q = -r; q <= r; q++) for (let p = -r; p <= r; p++) if (p * p + q * q < r * r * (0.7 + rnd() * 0.3)) dot(x + p, y + q, 0.55, 1.5);
  }
  const t = new THREE.DataTexture(out, S, S, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

const additive = (p: THREE.ShaderMaterialParameters) => new THREE.ShaderMaterial({ ...p, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });

/** Işığı y = 0 düzlemine düşüren izdüşüm (nokta kaynak L). */
function planar(L: THREE.Vector3, out: THREE.Matrix4): THREE.Matrix4 {
  return out.set(
    L.y, -L.x, 0, 0,
    0, 0, 0, 0,
    0, -L.z, L.y, 0,
    0, -1, 0, L.y,
  );
}

// ---------------------------------------------------------------- son geçişler

/** Sahnenin yarım kayan noktalı hedefi, parlama basamakları ve ekrana yazan son geçiş. */
class Film {
  private target: THREE.WebGLRenderTarget | null = null;
  private mips: THREE.WebGLRenderTarget[] = [];
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.Camera();
  private readonly quad: THREE.Mesh;
  private readonly size = new THREE.Vector2();
  private readonly bright = this.pass(GL.BRIGHT_FS, { src: { value: null }, exposure: { value: 1 } });
  private readonly down = this.pass(GL.DOWN_FS, { src: { value: null }, texel: { value: new THREE.Vector2() } });
  private readonly up = this.pass(GL.UP_FS, { src: { value: null }, texel: { value: new THREE.Vector2() }, gain: { value: 0.82 } }, true);
  private readonly final = this.pass(GL.FINAL_FS, { src: { value: null }, glow: { value: null }, exposure: { value: 1 }, strength: { value: 0.1 }, aspect: { value: 1 } });

  constructor(private readonly levels: number) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.quad = new THREE.Mesh(g, this.final);
    this.quad.frustumCulled = false;
    this.scene.add(this.quad);
  }

  private pass(fragmentShader: string, uniforms: Record<string, THREE.IUniform>, add = false): THREE.ShaderMaterial {
    const p: THREE.ShaderMaterialParameters = { vertexShader: GL.SCREEN_VS, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false };
    return add ? additive(p) : new THREE.ShaderMaterial({ ...p, blending: THREE.NoBlending });
  }

  /** Gölgelendiricinin çeşidi çizildiği hedefe bağlı: her şey kendi hedefiyle derlenir, yoksa ilk karede baştan derlenirdi. */
  compile(r: THREE.WebGLRenderer, w: number, h: number): THREE.WebGLRenderTarget {
    this.fit(r, w, h);
    for (const m of [this.bright, this.down, this.up, this.final]) {
      this.quad.material = m;
      r.setRenderTarget(m === this.final ? null : this.mips[0]);
      r.compile(this.scene, this.cam);
    }
    return this.target!;
  }

  private run(r: THREE.WebGLRenderer, m: THREE.ShaderMaterial, out: THREE.WebGLRenderTarget | null, clear: boolean): void {
    this.quad.material = m;
    r.setRenderTarget(out);
    r.autoClear = clear;
    r.render(this.scene, this.cam);
    r.autoClear = true;
  }

  render(r: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, exposure: number): void {
    r.getDrawingBufferSize(this.size);
    const w = Math.max(2, Math.floor(this.size.x));
    const h = Math.max(2, Math.floor(this.size.y));
    this.fit(r, w, h);
    const t = this.target!;
    r.setRenderTarget(t);
    r.render(scene, camera);
    const m = this.mips;
    this.bright.uniforms.src.value = t.texture;
    this.bright.uniforms.exposure.value = exposure;
    this.run(r, this.bright, m[0], true);
    for (let i = 1; i < m.length; i++) {
      this.down.uniforms.src.value = m[i - 1].texture;
      (this.down.uniforms.texel.value as THREE.Vector2).set(1 / m[i - 1].width, 1 / m[i - 1].height);
      this.run(r, this.down, m[i], true);
    }
    for (let i = m.length - 2; i >= 0; i--) {
      this.up.uniforms.src.value = m[i + 1].texture;
      (this.up.uniforms.texel.value as THREE.Vector2).set(1 / m[i + 1].width, 1 / m[i + 1].height);
      this.run(r, this.up, m[i], false);
    }
    const f = this.final.uniforms;
    f.src.value = t.texture;
    f.glow.value = m[0].texture;
    f.exposure.value = exposure;
    f.aspect.value = w / h;
    this.run(r, this.final, null, true);
  }

  private fit(r: THREE.WebGLRenderer, w: number, h: number): void {
    if (this.target && this.target.width === w && this.target.height === h) return;
    if (!this.target) {
      this.target = new THREE.WebGLRenderTarget(w, h, {
        type: THREE.HalfFloatType, samples: Math.min(4, r.capabilities.maxSamples), minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, stencilBuffer: false,
      });
      this.mips = Array.from({ length: this.levels }, () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
    } else this.target.setSize(w, h);
    for (const m of this.mips) {
      w = Math.max(1, w >> 1);
      h = Math.max(1, h >> 1);
      m.setSize(w, h);
    }
  }

  dispose(): void {
    this.target?.dispose();
    for (const m of this.mips) m.dispose();
    this.target = null;
    this.mips = [];
  }
}

// ---------------------------------------------------------------- açılışın akışı

/** Lamba sıralarının yandığı anlar (s, arkadan öne): aralık giderek kısalır. Sesler aynı anlarda (ui/reveal.ts). */
export const ROW_AT = [0.95, 1.75, 2.5, 3.2, 3.85, 4.45];
/** Süslerin yanma dalgası, sonra görünümün kendi ışıkları. */
export const DECO_AT = 5.0;
const DECO_LEN = 0.95;
export const OWN_AT = 5.75;
/** Kameranın durduğu ve düğmelerin çıktığı an. */
export const REVEAL_END = 6.9;

const ramp = (t: number, a: number, b: number): number => Math.min(1, Math.max(0, (t - a) / (b - a)));
const smooth = (x: number): number => x * x * (3 - 2 * x);

/** Projektörün tutuşması (şalter indikten t saniye sonra): çakar, çöker, yeniden dener, oturur. */
export function strike(t: number): number {
  if (t <= 0) return 0;
  if (t < 0.04) return (t / 0.04) * 0.85;
  if (t < 0.1) return 0.85 - 0.73 * ramp(t, 0.04, 0.1);
  if (t < 0.18) return 0.12;
  if (t < 0.22) return 0.12 + 0.6 * ramp(t, 0.18, 0.22);
  if (t < 0.29) return 0.72 - 0.3 * ramp(t, 0.22, 0.29);
  return 0.42 + 0.58 * (1 - (1 - ramp(t, 0.29, 0.95)) ** 2.4);
}

// ---------------------------------------------------------------- sahne

/** Yeni yıl tabelası (2027) yalnız aralık ve ocakta asılı. */
const NEW_YEAR = Date.UTC(2026, 11, 1) <= Date.now() && Date.now() < Date.UTC(2027, 1, 1);

/** Kameranın dikey görüşü (derece). */
const FOV = 34;
/** Süs ışığı (kırmızı burun, fener) sayısı sabit: değişse gölgelendiriciler yeniden derlenirdi. */
const GLOWS = 4;
/** Bundan geniş uçak küçültülür (yarıçap, m): hangar ona göre kuruldu, B-29 duvara değmesin. */
const FULL_R = 11;
const AIR = 1;

export class RevealScene {
  readonly scene = new THREE.Scene();
  readonly camera = new THREE.PerspectiveCamera(FOV, 1, 0.3, 190);
  /** Lamba sıralarının parlaklığı (arkadan öne; 1 tam). */
  readonly row = new Float32Array(6);
  /** Süsler (0–1), yanma dalgası (0–1), ofis ve masa lambaları, ay. */
  deco = 0;
  wave = 0;
  prac = 0;
  moon = 1;
  /** Görünümün kendi ışıkları ve tablanın halkası. */
  own = 0;
  exposure = 1;
  /** Uçağın yarıçapı (m, küçültülmüş). */
  R = 8;

  private readonly film: Film;
  private readonly table = new THREE.Group();
  private readonly holder = new THREE.Group();
  private readonly hidden: THREE.Object3D[] = [];
  private readonly near: THREE.Mesh[] = [];
  private readonly hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, 1);
  private readonly key = new THREE.SpotLight(0xfff2dc, 0, 0, 0.6, 0.6, 0);
  private readonly top = new THREE.DirectionalLight(0xfff4e2, 0);
  private readonly rimL = new THREE.DirectionalLight(0xf2f5ff, 0);
  private readonly rimR = new THREE.DirectionalLight(0xfff0dc, 0);
  private readonly moonL = new THREE.DirectionalLight(0x8fb4ff, 0);
  private readonly warm = new THREE.DirectionalLight(0xffb46a, 0);
  private readonly glow: THREE.PointLight[] = [];
  private glowK: number[] = [];
  private model: AircraftModel | null = null;
  /** Hafif kendinden ışıklı süsler (altın, buz): karanlıkta parlamasınlar. */
  private readonly lit: { m: THREE.MeshPhongMaterial; k: number }[] = [];
  private readonly U;
  private readonly glowU: { u: THREE.Vector3; of: (s: RevealScene) => [number, number, number] }[] = [];
  private readonly shadowRT: THREE.WebGLRenderTarget;
  private readonly shadowCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 40);
  private readonly masks: { mat: THREE.MeshBasicMaterial; at: THREE.Vector3 }[];
  private shadowYaw = NaN;
  private readonly mirror: THREE.WebGLRenderTarget | null;
  private readonly mirrorCam = new THREE.PerspectiveCamera();
  private readonly size = new THREE.Vector2();
  private tint = new THREE.Color();

  /** fine: 0 Düşük (yansıma yok), 1 Orta, 2 Yüksek. */
  constructor(private readonly hall: Hall, private readonly fine: 0 | 1 | 2) {
    const s = this.scene;
    s.background = new THREE.Color(0x000000);
    this.film = new Film(fine ? 6 : 5);
    const tile = concreteTile(fine ? 512 : 256);
    this.shadowRT = new THREE.WebGLRenderTarget(fine ? 512 : 256, fine ? 512 : 256, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
    this.mirror = fine ? new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }) : null;
    const U = {
      uRow: { value: this.row },
      uAmb: { value: new THREE.Vector3() },
      uEnvUp: { value: new THREE.Vector3() },
      uEnvDn: { value: new THREE.Vector3() },
      uTime: { value: 0 },
      uNight: { value: 1 },
      uPx: { value: 0.001 },
      uWave: { value: 0 },
      uDust: { value: 0 },
      uHaze: { value: 1 },
      uBox: { value: new THREE.Vector3(34, 9, 40) },
      uShift: { value: hall.kume.map(() => new THREE.Vector3()) },
      uBlob: { value: hall.kume.map(() => new THREE.Vector3(0, 0, 1)) },
      uR: { value: 8 },
      uYaw: { value: 0 },
      uTint: { value: new THREE.Color() },
      uRing: { value: 0 },
      uTile: { value: tile },
      uShadow: { value: this.shadowRT.texture },
      uShadowExt: { value: 14 },
      uMirror: { value: this.mirror?.texture ?? null },
      uMirrorM: { value: new THREE.Matrix4() },
    };
    this.U = U;
    const side = THREE.DoubleSide;
    const maps = (t: THREE.Texture[]) => ({ uA: { value: t[0] }, uB: { value: t[1] }, uC: { value: t[2] } });
    const vertex = new THREE.ShaderMaterial({ vertexShader: GL.HALL_VS, fragmentShader: GL.HALL_FS, uniforms: U, defines: { VERTEX_LIT: '' }, side });
    const body = new THREE.ShaderMaterial({ vertexShader: GL.HALL_VS, fragmentShader: GL.HALL_FS, uniforms: { ...U, ...maps(hall.tex.govde) }, side });
    const floor = new THREE.ShaderMaterial({ vertexShader: GL.FLOOR_VS, fragmentShader: GL.FLOOR_FS, uniforms: { ...U, ...maps(hall.tex.zemin) }, defines: this.mirror ? { MIRROR: '' } : {}, side });
    const night = new THREE.ShaderMaterial({ vertexShader: GL.GLOW_VS, fragmentShader: GL.NIGHT_FS, uniforms: U, side });
    const glowMat = (off: number, of: (s: RevealScene) => [number, number, number]) => {
      const u = new THREE.Vector3();
      this.glowU.push({ u, of });
      return new THREE.ShaderMaterial({ vertexShader: GL.GLOW_VS, fragmentShader: GL.GLOW_FS, uniforms: { uGain: { value: u }, uOff: { value: off } }, side });
    };
    const put = (name: string, m: THREE.Material): THREE.Mesh | null => {
      const g = hall.geos.get(name);
      if (!g) return null;
      const o = new THREE.Mesh(g, m);
      o.name = name;
      o.frustumCulled = name.startsWith('yakin');
      s.add(o);
      return o;
    };
    put('govde', body);
    put('ince', vertex);
    put('gece', night);
    put('ofis', glowMat(0.004, (q) => [2.1 * q.prac, 1.75 * q.prac, 1.2 * q.prac]));
    const deco = glowMat(0.02, (q) => [5.2 * q.deco, 4.4 * q.deco, 3.2 * q.deco]);
    put('isik', deco);
    if (NEW_YEAR) {
      put('yil27', vertex);
      put('isik27', deco);
    }
    for (let i = 0; i < 6; i++) put(`lamba${i + 1}`, glowMat(0.01, (q) => [15 * q.row[i], 14 * q.row[i], 12.4 * q.row[i]]));
    hall.kume.forEach((_, i) => {
      const o = put(`yakin${i}`, vertex);
      if (o) this.near[i] = o;
    });
    const f = put('zemin', floor)!;
    this.hidden.push(f);

    s.add(this.bulbs());
    const cones = this.cones();
    s.add(cones);
    this.hidden.push(cones);
    if (fine) {
      const d = this.dust(fine > 1 ? 320 : 180);
      s.add(d);
      this.hidden.push(d);
    }

    // ---- uçak
    this.holder.add(this.table);
    s.add(this.holder, this.hemi, this.key, this.key.target, this.top, this.rimL, this.rimR, this.moonL, this.warm);
    for (let i = 0; i < GLOWS; i++) this.glow.push(new THREE.PointLight(0xffffff, 0, 3, 1.6));
    if (fine) {
      this.key.castShadow = true;
      this.key.shadow.mapSize.setScalar(fine > 1 ? 2048 : 1024);
      this.key.shadow.bias = -0.0005;
      this.key.shadow.normalBias = 0.02;
      this.key.shadow.radius = 4;
    }
    // Gölge izdüşümü: her lamba kendi kanalına yazar (en küçük değer kalır)
    const mask = (r: number, g: number, b: number, a: number) => new THREE.MeshBasicMaterial({
      color: new THREE.Color(r, g, b), opacity: a, transparent: true, depthTest: false, depthWrite: false, side, toneMapped: false, fog: false,
      blending: THREE.CustomBlending, blendEquation: THREE.MinEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    });
    this.masks = [
      { mat: mask(0, 1, 1, 1), at: new THREE.Vector3(-6, 10.2, -12) },
      { mat: mask(1, 0, 1, 1), at: new THREE.Vector3(6, 10.2, -12) },
      { mat: mask(1, 1, 0, 1), at: new THREE.Vector3(1.5, 10.2, 11) },
      { mat: mask(1, 1, 1, 0), at: new THREE.Vector3(0, 13, -1) },
    ];
    this.shadowCam.position.set(0, 20, 0);
    this.shadowCam.up.set(0, 0, -1);
    this.shadowCam.lookAt(0, 0, 0);
    this.shadowCam.layers.set(AIR);
  }

  /** Bütün süs ampulleri tek ağda; uzaktan yakına dalga hâlinde yanarlar. */
  private bulbs(): THREE.Mesh {
    const list = this.hall.ampul.filter((b) => b[4] !== 27 || NEW_YEAR);
    const n = list.length;
    const pos = new Float32Array(n * 3);
    const col = new Float32Array(n * 3);
    const par = new Float32Array(n * 4);
    const rnd = mulberry32(12);
    const c = new THREE.Color();
    list.forEach((b, i) => {
      pos.set([b[0], b[1], b[2]], i * 3);
      c.setHex(b[3]).toArray(col, i * 3);
      // Arkadan öne, yukarıdan aşağı
      const wait = Math.min(0.95, Math.max(0, (b[2] + 40) / 76) * 0.72 + Math.max(0, 1 - b[1] / 14) * 0.16 + rnd() * 0.06);
      par.set([b[5], rnd(), wait, b[4] >= 0 && b[4] < 6 ? b[4] : -1], i * 4);
    });
    const g = new THREE.InstancedBufferGeometry();
    const q = new THREE.PlaneGeometry(1, 1);
    g.index = q.index;
    g.setAttribute('position', q.getAttribute('position'));
    g.setAttribute('iPos', new THREE.InstancedBufferAttribute(pos, 3));
    g.setAttribute('iCol', new THREE.InstancedBufferAttribute(col, 3));
    g.setAttribute('iPar', new THREE.InstancedBufferAttribute(par, 4));
    g.instanceCount = n;
    const m = new THREE.Mesh(g, additive({ vertexShader: GL.BULB_VS, fragmentShader: GL.BULB_FS, uniforms: this.U }));
    m.frustumCulled = false;
    m.renderOrder = 5;
    return m;
  }

  private cones(): THREE.Mesh {
    const g = new THREE.InstancedBufferGeometry();
    const c = new THREE.CylinderGeometry(0.46, 3.9, 9.6, this.fine ? 36 : 22, 1, true).translate(0, -4.8, 0);
    g.index = c.index;
    g.setAttribute('position', c.getAttribute('position'));
    g.setAttribute('normal', c.getAttribute('normal'));
    const at = ROW_Z.flatMap((z) => LAMP_X.map((x) => [x, lampY(x), z]));
    g.setAttribute('iAt', new THREE.InstancedBufferAttribute(new Float32Array(at.flat()), 3));
    g.instanceCount = at.length;
    const m = new THREE.Mesh(g, additive({ vertexShader: GL.CONE_VS, fragmentShader: GL.CONE_FS, uniforms: this.U, side: THREE.FrontSide }));
    m.frustumCulled = false;
    m.renderOrder = 6;
    return m;
  }

  private dust(n: number): THREE.Points {
    const rnd = mulberry32(5);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute('iSeed', new THREE.BufferAttribute(Float32Array.from({ length: n * 4 }, () => rnd()), 4));
    const p = new THREE.Points(g, additive({ vertexShader: GL.DUST_VS, fragmentShader: GL.DUST_FS, uniforms: this.U }));
    p.frustumCulled = false;
    p.renderOrder = 7;
    return p;
  }

  // ---------------------------------------------------------------- uçak

  /** Uçağı görünümüyle tablaya koy. tint: nadirlik rengi (tablanın halkası). */
  show(spec: AircraftSpec, skin: SkinDef | null, tint: number): void {
    if (this.model) this.table.remove(this.model.root);
    const model = buildAircraftModel(spec.model, { gear: true });
    const view = skin ? applyFestive(model, spec.model, skin, true, 1) : null;
    for (const p of model.props) p.rotation.z = 0.5;
    this.model = model;
    const root = model.root;
    root.rotation.order = 'YXZ';
    root.rotation.set(spec.tailDragger ? -(groundAngle(spec) * Math.PI) / 180 : 0, 0, 0);
    // Uçak tablada ortalanır (modelin merkezi burun ile kuyruğun ortasında değil)
    const ends = new THREE.Box3();
    for (const m of model.base) {
      m.geometry.computeBoundingBox();
      ends.union(m.geometry.boundingBox!);
    }
    // Tekerlekler tablada: yükseklik modelin tekerleklerinden (gearHeight sim'in iki duruşunun ortası)
    root.position.set(0, groundLift(spec.model, -root.rotation.x, 1) ?? gearHeight(spec), -((ends.min.z + ends.max.z) / 2) * Math.cos(root.rotation.x));
    this.table.add(root);
    const R = this.reach();
    const k = R > FULL_R ? (FULL_R + (R - FULL_R) * 0.28) / R : 1;
    this.table.scale.setScalar(k);
    this.R = R * k;

    this.lit.length = 0;
    const seen = new Set<THREE.Material>();
    root.traverse((o) => {
      o.frustumCulled = false;
      const m = o as THREE.Mesh;
      if (!m.isMesh || Array.isArray(m.material)) return;
      const mat = m.material as THREE.MeshPhongMaterial;
      if (!mat.transparent) {
        m.castShadow = m.receiveShadow = true;
        o.layers.enable(AIR);
      }
      if (!seen.has(mat) && mat.emissive && mat.emissive.getHex() && mat.customProgramCacheKey() !== 'festNose') this.lit.push({ m: mat, k: mat.emissiveIntensity });
      seen.add(mat);
    });

    const spots = view?.glow ?? [];
    this.glowK = this.glow.map((l, i) => {
      const g = spots[i];
      if (g) {
        l.color.setHex(g.color);
        l.position.copy(g.p);
      }
      l.distance = Math.max(2.5, R * 0.45) * k;
      root.add(l);
      return g ? g.k : 0;
    });
    this.tint.set(tint);
    this.arrange();
    this.shadowYaw = NaN;
  }

  /** Tablanın yarıçapı: uçak dönerken en uzak ucu. */
  private reach(): number {
    const v = new THREE.Vector3();
    const root = this.model!.root;
    root.updateMatrix();
    let r = 0;
    for (const m of this.model!.base) {
      const p = m.geometry.getAttribute('position') as THREE.BufferAttribute;
      const step = Math.max(1, Math.floor(p.count / 6000));
      for (let i = 0; i < p.count; i += step) {
        v.fromBufferAttribute(p, i).applyMatrix4(root.matrix);
        r = Math.max(r, Math.hypot(v.x, v.z));
      }
    }
    return r * 1.02;
  }

  /** Uçağın boyuna göre: yakındaki eşya kümeleri, ışıklar, gölge alanı. */
  private arrange(): void {
    const { R, U, hall } = this;
    hall.kume.forEach(([deg, m], i) => {
      const a = (deg * Math.PI) / 180;
      const at = (d: number) => new THREE.Vector3(Math.cos(a) * d, 0, -Math.sin(a) * d);
      const p = at(R + m);
      this.near[i]?.position.copy(p);
      U.uShift.value[i].copy(p).sub(at(hall.r + m));
      U.uBlob.value[i].set(p.x, p.z, i === 0 ? 3.1 : 2.2);
    });
    U.uR.value = R;
    U.uShadowExt.value = R * 1.45 + 4;
    const e = U.uShadowExt.value;
    Object.assign(this.shadowCam, { left: -e, right: e, top: e, bottom: -e });
    this.shadowCam.updateProjectionMatrix();
    this.key.position.set(-0.85 * R, 5.5 + 0.55 * R, 1.45 * R);
    this.key.target.position.set(0, 1, 0);
    const d = this.key.position.length();
    this.key.angle = Math.min(1.1, Math.atan((R * 1.25) / d) + 0.1);
    const c = this.key.shadow.camera;
    c.near = Math.max(0.5, d - R * 1.4);
    c.far = d + R * 1.6;
    c.updateProjectionMatrix();
    this.top.position.set(1.5, 10, -1);
    this.rimL.position.set(-7, 6.2, -12);
    this.rimR.position.set(8, 5.2, -11);
    this.moonL.position.set(-3.6, 5, -8.4);
    this.warm.position.set(6, 3.6, 8);
  }

  /** Açılışın t anı: ışıklar ve kameranın yolu (0–1). */
  stage(t: number): number {
    ROW_AT.forEach((at, i) => (this.row[i] = strike((t - at) * (1 + 0.12 * Math.sin(i * 2.4)))));
    this.wave = ramp(t, DECO_AT, DECO_AT + DECO_LEN);
    this.deco = smooth(ramp(t, DECO_AT + 0.05, DECO_AT + DECO_LEN));
    this.prac = smooth(ramp(t, DECO_AT - 0.1, DECO_AT + 0.3));
    this.moon = smooth(ramp(t, 0, 0.6));
    const x = ramp(t, OWN_AT, OWN_AT + 0.55);
    this.own = x < 1 ? smooth(x) * (1 + 0.5 * Math.sin(x * Math.PI)) : 1;
    this.exposure = 1.3 - 0.3 * smooth(ramp(t, ROW_AT[0], ROW_AT[4]));
    const k = ramp(t, 0.1, REVEAL_END);
    return 1 - (1 - smooth(k)) ** 1.35;
  }

  // ---------------------------------------------------------------- kadraj ve çizim

  /**
   * k: kameranın yolu (0 uzakta, 1 uçağın önünde). zoom ve tilt oyuncunun elinden (sonra). up: görüntünün yukarı kayması
   * (alttaki yazının payı, görüntü yüksekliğinin oranı).
   */
  frame(w: number, h: number, k: number, zoom = 1, tilt = 0, up = 0): void {
    const { camera: cam, R } = this;
    const aspect = w / h;
    const th = Math.tan((FOV * Math.PI) / 360);
    // Yatayda uçak ekranın ~%70'ini, dikeyde yarısını kaplar
    const d1 = Math.max(1.95 * R, (0.86 * R) / (0.7 * th * aspect)) + 1.2;
    const d0 = Math.min(d1 * 1.9, 33);
    const near = Math.sqrt(zoom);
    const d = (d0 + (d1 - d0) * k) / near;
    cam.fov = (Math.atan(th / near) * 360) / Math.PI;
    const el = 0.1 + 0.055 * (1 - k) + tilt;
    const az = 0.1 * (1 - k);
    const aim = new THREE.Vector3(0, 0.12 * R + 0.65, 0);
    cam.position.set(Math.sin(az) * Math.cos(el) * d, aim.y + Math.sin(el) * d, Math.cos(az) * Math.cos(el) * d);
    cam.position.y = Math.min(9.4, Math.max(0.5, cam.position.y));
    cam.position.z = Math.min(34.5, cam.position.z);
    cam.lookAt(aim);
    cam.aspect = aspect;
    if (up) cam.setViewOffset(w, h, 0, up * h, w, h);
    else cam.clearViewOffset();
    cam.updateProjectionMatrix();
  }

  /** Bütün gölgelendiriciler ilk kareden önce, arka planda derlenir; dokular ekran kartına gider. */
  async compile(r: THREE.WebGLRenderer): Promise<void> {
    for (const t of [...this.hall.tex.govde, ...this.hall.tex.zemin, this.U.uTile.value]) r.initTexture(t);
    r.getDrawingBufferSize(this.size);
    r.setRenderTarget(this.film.compile(r, Math.max(2, Math.floor(this.size.x)), Math.max(2, Math.floor(this.size.y))));
    const done = r.compileAsync(this.scene, this.camera);
    r.setRenderTarget(null);
    await done.catch(() => undefined);
  }

  /** Uçağın ışığı: sıraların, ayın ve süslerin o anki payından. */
  private lights(): void {
    const [a, b, c, d, e, f] = this.row;
    const { deco, prac, moon, own } = this;
    const sum = a + b + c + d + e + f;
    // Projektörler sönükken uçağı süslerin sıcak ışığı ve tablanın halkası doldurur: gövdenin bize bakan yüzü kaybolmasın
    const dim = deco * Math.max(0, 1 - sum / 2);
    this.rimL.intensity = 0.28 * a + 0.45 * b + 0.8 * c + 0.4 * dim;
    this.rimR.intensity = 0.2 * a + 0.35 * b + 0.65 * c + 0.75 * dim;
    this.top.intensity = 0.12 * c + 0.8 * d + 0.2 * e;
    this.key.intensity = 1.15 * e + 0.55 * f;
    this.moonL.intensity = 0.16 * moon;
    this.warm.intensity = 0.42 * deco + 0.04 * prac + 0.5 * dim;
    // Arkadaki üç sıra uçağı yalnız kenarından yakalar: önden bakışta siluet
    const all = 0.012 * a + 0.028 * b + 0.085 * c + 0.3 * d + 0.36 * e + 0.31 * f;
    const ring = 0.16 * own * dim;
    const t = this.tint;
    const up = deco * (1 + 0.45 * dim);
    this.hemi.color.setRGB(1.1 * all + 0.25 * up + 0.014 * moon, 1.05 * all + 0.19 * up + 0.021 * moon, all + 0.125 * up + 0.04 * moon);
    this.hemi.groundColor.setRGB(1.25 * all + 0.17 * up + ring * t.r + 0.007 * moon, 1.2 * all + 0.125 * up + ring * t.g + 0.01 * moon, 1.08 * all + 0.08 * up + ring * t.b + 0.018 * moon);
    this.hemi.intensity = Math.PI * 0.46;
    this.glow.forEach((l, i) => (l.intensity = this.glowK[i] * own * (2.9 - 0.28 * sum)));
    for (const x of this.lit) x.m.emissiveIntensity = x.k * Math.min(1, 0.03 + 0.9 * all + 0.25 * own);

    const U = this.U;
    const amb = this.hall.amb;
    U.uAmb.value.set(amb[0] * moon * 0.85, amb[1] * deco * 1.25, amb[2] * prac * 1.1);
    U.uEnvUp.value.set(0.042 * sum + 0.05 * deco + 0.004 * moon, 0.041 * sum + 0.034 * deco + 0.006 * moon, 0.037 * sum + 0.02 * deco + 0.012 * moon);
    U.uEnvDn.value.set(0.075 * sum + 0.045 * deco, 0.074 * sum + 0.031 * deco, 0.067 * sum + 0.019 * deco);
    U.uWave.value = this.wave;
    U.uRing.value = own * (0.5 + 0.083 * sum);
    U.uTint.value.copy(this.tint);
    U.uDust.value = 0.05 * sum + 0.02 * deco;
    // Karanlıkta tek sıranın ışığı havada belirgin; hepsi yanınca göz alışır
    U.uHaze.value = 1 - 0.1 * sum;
  }

  /** Tek kare. yaw: uçağın dönüşü, t: saniye, viewH: çizim alanının CSS yüksekliği. */
  render(r: THREE.WebGLRenderer, yaw: number, t: number, viewH: number): void {
    const U = this.U;
    this.table.rotation.y = yaw;
    U.uYaw.value = yaw;
    U.uTime.value = t;
    this.lights();
    for (const g of this.glowU) g.u.fromArray(g.of(this));
    festiveTick(t);
    updateLamps(this.camera, viewH, t);
    r.getDrawingBufferSize(this.size);
    U.uPx.value = (2 * Math.tan((this.camera.fov * Math.PI) / 360)) / Math.max(1, this.size.y);

    // Ortak değerler (ana sahne de okur): çizimden sonra geri konur
    const was = { night: archU.archNight.value, lit: festU.festLit.value, scaled: lampU.lampScaled.value, halo: lampU.lampHalo.value, nav: propU.navLit.value };
    const sky = (['atmoZenith', 'atmoHorizon', 'atmoGround', 'atmoSunColor'] as const).map((k) => [atmoU[k].value, atmoU[k].value.clone()] as const);
    const sun = atmoU.atmoSunDir.value.clone();
    archU.archNight.value = this.own;
    festU.festLit.value = this.own;
    propU.navLit.value = this.own;
    lampU.lampScaled.value = 1;
    lampU.lampHalo.value = 0.34;
    this.surroundings();
    const tone = r.toneMapping;
    r.toneMapping = THREE.NoToneMapping;

    const turned = Math.abs(yaw - this.shadowYaw) > 4e-4 || Number.isNaN(this.shadowYaw);
    r.shadowMap.autoUpdate = false;
    if (turned) {
      this.shadowYaw = yaw;
      this.castShadow(r);
    }
    r.shadowMap.needsUpdate = turned;
    if (this.mirror) this.reflect(r);
    this.film.render(r, this.scene, this.camera, this.exposure);

    r.toneMapping = tone;
    r.shadowMap.autoUpdate = true;
    archU.archNight.value = was.night;
    festU.festLit.value = was.lit;
    propU.navLit.value = was.nav;
    lampU.lampScaled.value = was.scaled;
    lampU.lampHalo.value = was.halo;
    for (const [v, old] of sky) v.copy(old);
    atmoU.atmoSunDir.value.copy(sun);
    for (const x of this.lit) x.m.emissiveIntensity = x.k;
  }

  /** Uçağın boyası göğü değil hangarı yansıtır: tavan, duvarlar, zemin; arka duvar sıralarla birlikte aydınlanır. */
  private surroundings(): void {
    const [a, b, c, d, e, f] = this.row;
    const { deco, moon } = this;
    const w = 0.05 * a + 0.08 * b + 0.09 * c + 0.08 * d + 0.08 * e + 0.06 * f;
    atmoU.atmoHorizon.value.setRGB(0.95 * w + 0.075 * deco + 0.003 * moon, w + 0.055 * deco + 0.006 * moon, 0.92 * w + 0.035 * deco + 0.013 * moon);
    atmoU.atmoZenith.value.setRGB(0.5 * w + 0.07 * deco, 0.54 * w + 0.048 * deco, 0.52 * w + 0.03 * deco + 0.003 * moon);
    const g = 0.02 * b + 0.07 * c + 0.1 * d + 0.1 * e + 0.05 * f;
    atmoU.atmoGround.value.setRGB(g + 0.02 * deco, 0.97 * g + 0.014 * deco, 0.9 * g + 0.009 * deco);
    atmoU.atmoSunDir.value.set(0, 0.16, -1).normalize();
    const back = 0.2 * a + 0.3 * b + 0.2 * c;
    atmoU.atmoSunColor.value.setRGB(back + 0.22 * deco, back + 0.15 * deco, 0.9 * back + 0.09 * deco);
  }

  /** Uçağın zemindeki gölgesi: dört lambadan düzleme izdüşüm, her biri ayrı kanalda. */
  private castShadow(r: THREE.WebGLRenderer): void {
    const s = this.scene;
    const bg = s.background;
    s.background = null;
    const clear = new THREE.Color();
    r.getClearColor(clear);
    const alpha = r.getClearAlpha();
    r.setClearColor(0xffffff, 1);
    r.setRenderTarget(this.shadowRT);
    r.clear();
    r.autoClear = false;
    r.shadowMap.needsUpdate = false;
    this.holder.matrixAutoUpdate = false;
    this.masks.forEach((m, i) => {
      planar(m.at, this.holder.matrix);
      this.holder.matrixWorldNeedsUpdate = true;
      s.overrideMaterial = m.mat;
      // Basamaklar son çizimden sonra bir kez
      this.shadowRT.texture.generateMipmaps = i === this.masks.length - 1;
      r.render(s, this.shadowCam);
    });
    s.overrideMaterial = null;
    s.background = bg;
    this.holder.matrix.identity();
    this.holder.matrixWorldNeedsUpdate = true;
    this.holder.matrixAutoUpdate = true;
    r.autoClear = true;
    r.setClearColor(clear, alpha);
    r.setRenderTarget(null);
  }

  /** Cilalı zemindeki yansıma: kameranın y = 0'a göre eşi, yarı çözünürlükte; bulanıklığı basamaklardan. */
  private reflect(r: THREE.WebGLRenderer): void {
    const rt = this.mirror!;
    const k = this.fine > 1 ? 0.5 : 0.4;
    const w = Math.max(2, Math.round(this.size.x * k));
    const h = Math.max(2, Math.round(this.size.y * k));
    if (rt.width !== w || rt.height !== h) rt.setSize(w, h);
    const c = this.camera;
    const v = this.mirrorCam;
    c.updateMatrixWorld();
    const dir = c.getWorldDirection(new THREE.Vector3());
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(c.quaternion);
    v.position.set(c.position.x, -c.position.y, c.position.z);
    v.up.set(up.x, -up.y, up.z);
    v.lookAt(v.position.x + dir.x, v.position.y - dir.y, v.position.z + dir.z);
    v.updateMatrixWorld();
    v.projectionMatrix.copy(c.projectionMatrix);
    v.projectionMatrix.elements[8] *= -1;
    v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    this.U.uMirrorM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    for (const o of this.hidden) o.visible = false;
    r.setRenderTarget(rt);
    r.render(this.scene, v);
    r.setRenderTarget(null);
    r.shadowMap.needsUpdate = false;
    for (const o of this.hidden) o.visible = true;
  }

  dispose(): void {
    this.film.dispose();
    this.shadowRT.dispose();
    this.mirror?.dispose();
    this.U.uTile.value.dispose();
  }
}

/** Sergi hangarı (render/showroom.ts) da aynı yardımcıları kullanır. */
export { texture as plainTexture, compact as compactGeo, concreteTile, planar, Film };

/** Hangar sahnesi çizilebilir mi (yarım kayan noktalı hedef; çok eski telefonlarda yok). */
export function canReveal(r: THREE.WebGLRenderer): boolean {
  return r.extensions.has('EXT_color_buffer_float') || r.extensions.has('EXT_color_buffer_half_float');
}
