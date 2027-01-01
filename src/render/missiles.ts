// Güdümlü füzelerin uçuşu (2026-12-25): gövde (storeModels.ts missileGeometry; raydakiyle aynı model), katı yakıtlı motorun alevi
// (nozzle.ts FlameJet, füze çeşidi) ve arkasında kalan duman.
//
// Duruşu (2026-12-31, yalnız görüntü; uçuşu sim/missiles.ts): uçağının yatışıyla raydan çıkar, ilk iki saniye burnu hafifçe salınarak
// oturur, ekseni çevresinde ağır ağır döner; öndeki kanatçıklar dönüşün yönüne kırılır. Motor bitince alev ve duman kesilir, süzülür.
//
// Duman topak topak değil, kameraya dönük tek şerit: motor yandığı sürece (AIM-9B 2,2 sn, ~1 km) yol boyunca nokta bırakılır. Şerit hacimli
// görünür: enine kesiti silindir gibi güneşle aydınlanır, kenarını ve içini gürültü yırtar; yaşlandıkça genişler, kıvrılır, rüzgârla
// kayar ve seyrelip kaybolur. Uzaktan da okunsun diye ekranda bir pikselden ince olmaz.

import * as THREE from 'three';
import type { Missile } from '../sim/missiles';
import { linkAtmosphere, WIND, type Atmosphere } from './atmosphere';
import { FlameJet } from './nozzle';
import { NOISE3, noiseU } from './noiseTex';
import { skinFlash } from './skin';
import { canardShaft, missileGeometry, missileSize, storeMaterial } from './storeModels';

/** Şeridin biçimi: füzenin motor dumanı ya da flare'in izi (decoys.ts). */
export interface RibbonLook {
  /** Noktalar arası (m; uzun yanan motorda açılır), dumanın ömrü (s), aynı anda en çok iz ve iz başına nokta. */
  gap: number;
  life: number;
  trails: number;
  pts: number;
  /** Yarı en (m), dumanın yaşına göre (s). */
  half: (age: number) => number;
  /** En yüksek yoğunluk; gölgeli yüzün aydınlığa çekilme payı (ince beyaz duman içinden ışık geçirir). */
  dens: number;
  soft?: number;
  /** Kaynağın arkasındaki dumana vuran ışık: rengi, metre başına sönüşü; duman kaynaktan kaç metre sonra dolgunlaşır. */
  hot: readonly [number, number, number];
  reach: number;
  root: number;
}
const ROCKET: RibbonLook = {
  gap: 11, life: 15, trails: 20, pts: 170,
  // Alevin ucunda hemen açılır (atan uçağın yanından geçen duman daha 0,1 sn'liktir ve gövdesi kadar kalındır), sonra yavaş genişler
  half: (age) => 0.18 + 0.46 * (1 - Math.exp(-age * 45)) + 0.54 * (1 - Math.exp(-age * 4)) + age * 0.155,
  // 2026-12-26 kullanıcı: "fazla opak ve fazla, azıcık kısılabilir": 0,96 → 0,78, ömür 17 → 15 sn, en %8 dar
  dens: 0.78, hot: [1.25, 0.55, 0.16], reach: 0.32, root: 5,
};

interface Trail {
  id: number;
  pos: Float32Array;
  /** Noktanın doğduğu an, baştan uzaklığı (m) ve kıvrılma yönü. */
  t: Float32Array;
  s: Float32Array;
  w: Float32Array;
  /** Noktanın yoğunluk payı (hızlı giden flare metre başına az duman bırakır). */
  k: Float32Array;
  n: number;
  /** Motor sürüyor: ucu füzenin arkasında. */
  live: boolean;
  /** Kaynağın ışığı söndü mü (0 yanıyor … 1 söndü). */
  dim: number;
  tip: THREE.Vector3;
  seed: number;
  /** Noktaları arası (m). */
  gap: number;
  /** Önündeki bulutun geçirdiği ışık, her VEIL noktada bir (−1: daha sorulmadı) ve sıradaki yenilenecek. */
  veil: Float32Array;
  turn: number;
}

/** İz boyunca bulutun sorulduğu noktaların arası. */
const VEIL = 8;

const _d = new THREE.Vector3();
const _c = new THREE.Vector3();
const _a = new THREE.Vector3();
const _b = new THREE.Vector3();
const _s = new THREE.Vector3();
const _p = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _m = new THREE.Matrix4();
const _z = new THREE.Vector3(0, 0, 1);
const _one = new THREE.Vector3();
/** Füzenin kuyruğu ve dumanın başladığı yer (şeridin içindeki geçici vektörlerle karışmasın). */
const _tail = new THREE.Vector3();
const _puff = new THREE.Vector3();
const _x = new THREE.Vector3(1, 0, 0);
const _y = new THREE.Vector3(0, 1, 0);
const _v = new THREE.Vector3();
const _r = new THREE.Quaternion();
const _f = new THREE.Matrix4();
const _g = new THREE.Matrix4();

/** Havadaki füzenin duruşu (yalnız görüntü). */
interface Pose {
  /** Salınımsız duruş ve son karedeki eksen. */
  q: THREE.Quaternion;
  axis: THREE.Vector3;
  time: number;
  /** Burnun yana dönüş hızı (rad/s; gövde eksenlerinde), yumuşatılmış. */
  wx: number;
  wy: number;
  seen: number;
}
/** Kanatçığın dönüş hızına göre kırılması (rad / (rad/s)) ve sınırı. */
const FIN_GAIN = 1.5;
const FIN_MAX = 0.36;
/** Dört kanatçığın gövde çevresindeki yeri (X düzeni). */
const FIN_AT = [0, 1, 2, 3].map((k) => Math.PI / 4 + (k * Math.PI) / 2);

export class SmokeRibbons {
  readonly mesh: THREE.Mesh;
  readonly trails: Trail[] = [];
  private readonly cap: number;
  private readonly posA: Float32Array;
  private readonly sideA: Float32Array;
  private readonly rbA: Float32Array;
  private readonly idx: Uint16Array;
  private readonly geo = new THREE.BufferGeometry();
  private readonly u: Record<string, THREE.IUniform>;
  /** Işık renkleri (her karede): güneşli ve gölgeli yüz. */
  readonly lit = new THREE.Color();
  readonly shade = new THREE.Color();
  private readonly sun = new THREE.Vector3(0, 1, 0);
  /** Kalite: dumanın ömür payı. */
  persist = 1;
  private readonly hot: THREE.Vector4;

  constructor(private readonly look: RibbonLook = ROCKET) {
    this.hot = new THREE.Vector4(...look.hot, look.reach);
    this.cap = look.trails * look.pts * 2;
    this.posA = new Float32Array(this.cap * 3);
    this.sideA = new Float32Array(this.cap * 4);
    this.rbA = new Float32Array(this.cap * 4);
    this.idx = new Uint16Array((this.cap / 2) * 6);
    this.u = {
      uSun: { value: this.sun }, uLit: { value: this.lit }, uShade: { value: this.shade },
      uHot: { value: this.hot }, uRoot: { value: look.root },
    };
    const add = (name: string, a: Float32Array, n: number) => this.geo.setAttribute(name, new THREE.BufferAttribute(a, n).setUsage(THREE.DynamicDrawUsage));
    add('position', this.posA, 3);
    add('rSide', this.sideA, 4);
    add('rb', this.rbA, 4);
    this.geo.setIndex(new THREE.BufferAttribute(this.idx, 1).setUsage(THREE.DynamicDrawUsage));
    this.geo.setDrawRange(0, 0);
    const mat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
    mat.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      Object.assign(shader.uniforms, this.u, noiseU);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 rSide;\nattribute vec4 rb;\nvarying vec4 vRb;\nvarying vec4 vSide;\nvarying vec3 vTo;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvRb = rb;\nvSide = rSide;\nvTo = cameraPosition - position;');
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', /* glsl */ `#include <common>
          ${NOISE3}
          uniform vec3 uSun;
          uniform vec3 uLit;
          uniform vec3 uShade;
          uniform vec4 uHot;
          uniform float uRoot;
          varying vec4 vRb;
          varying vec4 vSide;
          varying vec3 vTo;`)
        .replace('#include <color_fragment>', /* glsl */ `
          // rb: x enine yer (−1..1), y boyuna uzaklık (m, tohumlu), z yaş (s), w yoğunluk; vSide: xyz enine vektör (boyu yarı en, m), w motordan uzaklık (m)
          float hw = max( length( vSide.xyz ), 0.01 );
          float v = vRb.x;
          float age = vRb.z;
          vec3 q = vec3( vRb.y, v * hw, age * 0.4 );
          // Taze duman ince: küçük, hızlı ve boyuna çekik girdaplar; açıldıkça iri topaklara döner
          float wide = smoothstep( 0.3, 1.05, hw );
          float n = 0.0;
          if ( wide > 0.01 ) n = ( aNoise( q * vec3( 0.42, 0.62, 1.0 ) + 3.7 ) * 0.62 + aNoise( q * vec3( 1.25, 1.7, 1.6 ) + 11.3 ) * 0.38 - 0.5 ) * wide;
          if ( wide < 0.99 ) n += ( aNoise( q * vec3( 1.5, 3.2, 14.0 ) + 7.1 ) * 0.55 + aNoise( q * vec3( 4.2, 7.0, 22.0 ) + 1.9 ) * 0.45 - 0.5 ) * 1.5 * ( 1.0 - wide );
          float old = clamp( age / 5.0, 0.0, 1.0 );
          float near = exp( - vSide.w * uHot.w );
          float body = 1.0 - v * v;
          float a = smoothstep( 0.02, mix( 0.62, 0.95, old ), body + n * mix( 0.95, 1.5, old ) - 0.5 * near );
          // Alevin ucunda duman daha oluşuyor: seyrek başlar
          a *= vRb.w * smoothstep( 0.0, uRoot, vSide.w + 0.12 * uRoot );
          if ( a < 0.004 ) discard;
          // Silindir gibi aydınlanma: enine yerden yüzey yönü; gürültü yüzeyi kabartır
          float vv = clamp( v + n * 0.5, -0.98, 0.98 );
          vec3 N = normalize( vSide.xyz / hw * vv + normalize( vTo ) * sqrt( 1.0 - vv * vv ) );
          float l = 0.5 + 0.5 * dot( N, uSun );
          l = l * l * ( 1.0 + 0.5 * n );
          vec3 c = mix( uShade, uLit, clamp( l * 1.15 + 0.12, 0.0, 1.0 ) );
          // Motorun hemen arkası alevle aydınlanır (içi daha sıcak)
          c += uHot.rgb * near * ( 0.35 + 0.65 * body ) * ( 1.0 + n );
          diffuseColor = vec4( c, a );`);
    };
    mat.customProgramCacheKey = () => 'missileSmoke';
    this.mesh = new THREE.Mesh(this.geo, mat);
    this.mesh.frustumCulled = false;
    // Bulutlardan sonra; öndeki bulutu noktaların perdesi hesaba katar (clouds.ts veil)
    this.mesh.renderOrder = 2.7;
  }

  /** Kaynağın ışığının dumanda metre başına sönüşü. */
  set reach(k: number) {
    this.hot.w = k;
  }

  clear(): void {
    this.trails.length = 0;
    this.geo.setDrawRange(0, 0);
  }

  /**
   * Motoru yanan füzenin arkası (ya da yanan flare) bu karede burada; burn: motorun yanma süresi (s; iz yetsin diye noktaların arası ona
   * göre), dens: burada bıraktığı dumanın yoğunluk payı, dim: ışığı söndü mü (0–1).
   */
  feed(id: number, p: THREE.Vector3, time: number, burn: number, dens = 1, dim = 0): void {
    let t = this.trails.find((x) => x.id === id);
    if (!t) {
      const { trails, pts, gap } = this.look;
      if (this.trails.length >= trails) this.trails.shift();
      t = { id, pos: new Float32Array(pts * 3), t: new Float32Array(pts), s: new Float32Array(pts), w: new Float32Array(pts * 3), k: new Float32Array(pts), n: 0, live: true, dim, tip: p.clone(), seed: (id * 37.31) % 97, gap: Math.max(gap, burn * 4.6), veil: new Float32Array(Math.ceil(pts / VEIL) + 2).fill(-1), turn: 0 };
      this.trails.push(t);
      this.push(t, p, time, dens);
    }
    t.live = true;
    t.dim = dim;
    // Hızlı füze bir karede birkaç aralık gidebilir: ara noktalar da konur (doğuş anı orantılı)
    const j = t.n - 1;
    _a.set(t.pos[j * 3], t.pos[j * 3 + 1], t.pos[j * 3 + 2]);
    const d = _a.distanceTo(p);
    const k = Math.floor(d / t.gap);
    const t0 = t.t[j];
    for (let i = 1; i <= Math.min(k, 40); i++) this.push(t, _c.lerpVectors(_a, p, (i * t.gap) / d), t0 + ((time - t0) * i * t.gap) / d, dens);
    t.tip.copy(p);
  }

  private push(t: Trail, p: THREE.Vector3, time: number, dens: number): void {
    if (t.n >= this.look.pts) return;
    const i = t.n++;
    t.k[i] = dens;
    t.pos.set([p.x, p.y, p.z], i * 3);
    t.t[i] = time;
    t.s[i] = i ? t.s[i - 1] + t.gap : t.seed;
    // Görsel rastgelelik: noktadan (iz her cihazda aynı kalsın diye değil, her karede aynı kalsın diye)
    const h = (k: number) => {
      const x = Math.sin((t.seed + i * 7.13 + k * 3.1) * 12.9898) * 43758.5453;
      return (x - Math.floor(x)) * 2 - 1;
    };
    t.w.set([h(1), h(2), h(3)], i * 3);
  }

  update(cam: THREE.Camera, time: number, atmo: Atmosphere, pxAngle: number, vis: number, veil: (p: THREE.Vector3) => number): void {
    let v = 0;
    let q = 0;
    const life = this.look.life * this.persist;
    const cp = cam.position;
    const fat = Math.min(Math.max(Math.sqrt(vis), 1), 2.2);
    for (let i = this.trails.length - 1; i >= 0; i--) {
      const t = this.trails[i];
      if (time < t.t[0] - 1 || time - t.t[t.n - 1] > life) {
        this.trails.splice(i, 1);
        continue;
      }
      const count = t.n + (t.live ? 1 : 0);
      if (count < 2 || v + count * 2 > this.cap) continue;
      const at = (j: number, out: THREE.Vector3): number => {
        if (j >= t.n) {
          out.copy(t.tip);
          return 0;
        }
        const age = Math.max(0, time - t.t[j]);
        // Rüzgârla kayar, kendi türbülansıyla kıvrılır
        const bend = Math.min(age * 0.42, 3.4);
        out.set(t.pos[j * 3] + WIND.x * age * 0.8 + t.w[j * 3] * bend, t.pos[j * 3 + 1] + t.w[j * 3 + 1] * bend + age * 0.12, t.pos[j * 3 + 2] + WIND.z * age * 0.8 + t.w[j * 3 + 2] * bend);
        return age;
      };
      const tipD = t.tip.distanceTo(_p.set(t.pos[(t.n - 1) * 3], t.pos[(t.n - 1) * 3 + 1], t.pos[(t.n - 1) * 3 + 2]));
      const end = t.live ? t.s[t.n - 1] + tipD + t.dim * 40 : 1e4;
      const base = v;
      // Önündeki bulut her birkaç noktada bir, sırayla sorulur (karede onda biri), arası doğrusal: hepsi her karede sorulunca birkaç
      // iz telefonda milisaniyeler tutuyordu
      const nodes = Math.ceil((count - 1) / VEIL) + 1;
      const due = Math.ceil(nodes / 10);
      for (let k = 0; k < nodes; k++) {
        if (t.veil[k] >= 0 && (k - t.turn + nodes) % nodes >= due) continue;
        at(Math.min(count - 1, k * VEIL), _c);
        t.veil[k] = veil(_c);
      }
      t.turn = (t.turn + due) % nodes;
      for (let j = 0; j < count; j++) {
        const a = Math.min((j / VEIL) | 0, nodes - 2);
        const seen = t.veil[a] + ((t.veil[a + 1] - t.veil[a]) * (j - a * VEIL)) / Math.min(VEIL, count - 1 - a * VEIL);
        const age = at(j, _c);
        at(Math.max(0, j - 1), _a);
        at(Math.min(count - 1, j + 1), _b);
        _d.subVectors(_b, _a);
        if (_d.lengthSq() < 1e-6) _d.set(0, 0, 1);
        _s.subVectors(cp, _c);
        const dist = _s.length();
        _s.cross(_d).normalize();
        let hw = this.look.half(age) * fat;
        let k = this.look.dens * t.k[Math.min(j, t.n - 1)] * (1 - THREE.MathUtils.smoothstep(age, life * 0.25, life)) * (1 / (1 + age * 0.07)) * seen;
        // Rayın arkasında birden başlamaz
        if (j === 0) k = 0;
        const min = dist * pxAngle * 0.8;
        if (hw < min) {
          k *= Math.max(0.35, hw / min);
          hw = min;
        }
        const s = j < t.n ? t.s[j] : t.s[t.n - 1] + tipD;
        for (const side of [1, -1]) {
          this.posA.set([_c.x + _s.x * hw * side, _c.y + _s.y * hw * side, _c.z + _s.z * hw * side], v * 3);
          this.sideA.set([_s.x * hw, _s.y * hw, _s.z * hw, end - s], v * 4);
          this.rbA.set([side, s, age, k], v * 4);
          v++;
        }
      }
      for (let j = 0; j < count - 1; j++) {
        const a = base + j * 2;
        this.idx.set([a, a + 1, a + 2, a + 1, a + 3, a + 2], q);
        q += 6;
      }
      t.live = false;
    }
    this.geo.setDrawRange(0, q);
    this.mesh.visible = q > 0;
    if (!q) return;
    for (const [name, n] of [['position', v * 3], ['rSide', v * 4], ['rb', v * 4]] as const) {
      const a = this.geo.getAttribute(name) as THREE.BufferAttribute;
      a.clearUpdateRanges();
      a.addUpdateRange(0, n);
      a.needsUpdate = true;
    }
    const ix = this.geo.index!;
    ix.clearUpdateRanges();
    ix.addUpdateRange(0, q);
    ix.needsUpdate = true;
    // Işık: gündüz beyaz, gölgesi gök mavisi; gün batımında bulutlar gibi kızarır, gece söner
    const sky = atmo.skyLight ** 2;
    const nt = atmo.night;
    // Akşam kızıllığı bulutlardaki kadar (clouds.ts): alçakta az, yüksekte çok; duman beyaz bulutların arasında pembe kalıyordu
    const red = (0.45 + 0.7 * THREE.MathUtils.smoothstep(cp.y, 1500, 9000)) * (1 - nt);
    this.sun.copy(atmo.lightDir);
    this.lit.setRGB(0.97, 0.965, 0.95).multiplyScalar(sky * (1 - 0.45 * atmo.glow)).add(_col.copy(atmo.cloudGlow).multiplyScalar(red));
    this.shade.setRGB(0.43, 0.47, 0.54).multiplyScalar(sky).add(_col.copy(atmo.cloudGlow).multiplyScalar(0.22 * red));
    if (this.look.soft) this.shade.lerp(this.lit, this.look.soft);
    // Ay ışığı mavi: gece duman gri-mavi
    for (const c of [this.lit, this.shade]) c.multiply(_col.setRGB(1 - 0.5 * nt, 1 - 0.3 * nt, 1 + 0.15 * nt));
  }
}

const _col = new THREE.Color();

/** Aynı anda en çok kaç füzenin alevi çizilir (motor 2,2 sn yanar). */
const FLAMES = 8;
const GLINTS = 24;

/**
 * Motorun göz alan parıltısı: yakında alevin çevresinde yumuşak ışık, uzakta ve gece ilk seçilen şey (parlak nokta). Ekranda en az
 * birkaç piksel; parlama ışığının (bloom) olmadığı kalitelerde de var.
 */
class Glints {
  readonly points: THREE.Points;
  private readonly pos = new Float32Array(GLINTS * 3);
  private readonly col = new Float32Array(GLINTS * 4);
  private readonly geo = new THREE.BufferGeometry();
  private n = 0;

  constructor() {
    this.geo.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage));
    this.geo.setAttribute('glint', new THREE.BufferAttribute(this.col, 4).setUsage(THREE.DynamicDrawUsage));
    this.geo.setDrawRange(0, 0);
    const mat = new THREE.PointsMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, sizeAttenuation: false, fog: false, toneMapped: false });
    mat.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 glint;\nvarying vec3 vGl;')
        .replace('gl_PointSize = size;', 'gl_PointSize = glint.w;\nvGl = glint.rgb;');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vGl;')
        .replace('#include <color_fragment>', /* glsl */ `
          float gr = length( gl_PointCoord - 0.5 ) * 2.0;
          float ga = max( 0.0, 1.0 - gr );
          // Ortada sıkı çekirdek, çevresinde geniş ve sönük hale
          diffuseColor = vec4( vGl * ( ga * ga * ga * 0.34 + pow( ga, 8.0 ) * 1.1 ), 1.0 );`)
        // Işık gibi eklenir: saydamlık yazılmaz (parlama ışığı o kanalı kullanır)
        .replace('#include <premultiplied_alpha_fragment>', 'gl_FragColor.a = 0.0;');
    };
    mat.customProgramCacheKey = () => 'missileGlint';
    this.points = new THREE.Points(this.geo, mat);
    this.points.frustumCulled = false;
    this.points.renderOrder = 4.5;
  }

  begin(): void {
    this.n = 0;
  }

  add(p: THREE.Vector3, px: number, k: number): void {
    if (this.n >= GLINTS) return;
    this.pos.set([p.x, p.y, p.z], this.n * 3);
    this.col.set([k, k * 0.6, k * 0.24, Math.min(px, 420)], this.n * 4);
    this.n++;
  }

  end(): void {
    this.geo.setDrawRange(0, this.n);
    this.points.visible = this.n > 0;
    if (!this.n) return;
    for (const a of ['position', 'glint']) (this.geo.getAttribute(a) as THREE.BufferAttribute).needsUpdate = true;
  }
}

/** Havadaki füzeler. */
export class MissileViews {
  readonly group = new THREE.Group();
  /** Tür başına yakın ve uzak gövdeler (ilk atışta kurulur). */
  private readonly bodies = new Map<string, { near: THREE.InstancedMesh; far: THREE.InstancedMesh; fins: THREE.InstancedMesh; shaft: number; n: number; f: number }>();
  private readonly poses = new Map<number, Pose>();
  private frame = 0;
  private readonly mat = new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.15, roughness: 0.5, side: THREE.DoubleSide });
  /** Yakın gövde raydakiyle aynı malzemede (yazıları dokudan). */
  private readonly nearMat = storeMaterial();
  private readonly jets: FlameJet[] = [];
  private readonly smoke = new SmokeRibbons();
  private readonly glints = new Glints();

  constructor(private readonly max = 64) {
    // İlk tür baştan: gölgelendirici açılışta derlenir (GameRenderer.warm)
    this.bodyOf('aim9b');
    this.group.add(this.smoke.mesh, this.glints.points);
  }

  private bodyOf(id: string) {
    let b = this.bodies.get(id);
    if (!b) {
      const make = (q: number, part: 'all' | 'body' | 'canard' = 'all') => {
        const m = new THREE.InstancedMesh(missileGeometry(id, q, part), q === 1 ? this.nearMat : this.mat, part === 'canard' ? this.max * 4 : this.max);
        m.count = 0;
        m.frustumCulled = false;
        m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        this.group.add(m);
        return m;
      };
      this.bodies.set(id, (b = { near: make(1, 'body'), far: make(2), fins: make(1, 'canard'), shaft: canardShaft(id), n: 0, f: 0 }));
    }
    return b;
  }

  /** Füzenin bu karedeki duruşu (_q'ya yazar): ilk karede atan uçağın yatışında, sonra ekseniyle birlikte döner. */
  private poseOf(m: Missile, time: number, up: THREE.Vector3 | null): Pose {
    let p = this.poses.get(m.id);
    if (!p) {
      // Üst yönü: uçağınki (yoksa göğe); eksene dik bileşeni
      const y = _v.copy(up ?? _y);
      y.addScaledVector(m.axis, -y.dot(m.axis));
      if (y.lengthSq() < 1e-4) y.set(0, 0, 1).addScaledVector(m.axis, -m.axis.z);
      y.normalize();
      p = { q: new THREE.Quaternion().setFromRotationMatrix(_f.makeBasis(_a.crossVectors(y, m.axis), y, m.axis)), axis: m.axis.clone(), time, wx: 0, wy: 0, seen: 0 };
      this.poses.set(m.id, p);
    }
    const dt = time - p.time;
    if (dt > 0) {
      // Eksenin bu karedeki dönüşü gövde eksenlerinde: burun ne yana gidiyor
      _v.subVectors(m.axis, p.axis).applyQuaternion(_r.copy(p.q).invert()).divideScalar(dt);
      const k = 1 - Math.exp(-dt * 14);
      p.wx += (_v.x - p.wx) * k;
      p.wy += (_v.y - p.wy) * k;
      p.q.premultiply(_r.setFromUnitVectors(p.axis, m.axis));
      // Kanat uçlarındaki dümencikler dönüşü yavaşlatır, bitirmez
      p.q.multiply(_r.setFromAxisAngle(_z, Math.min(dt, 0.1) * 0.55 * Math.sin(m.id * 2.4 + m.t * 0.7))).normalize();
      p.axis.copy(m.axis);
      p.time = time;
    }
    p.seen = this.frame;
    _q.copy(p.q);
    // Raydan çıkınca burun birkaç kez hafifçe salınır
    const a = 0.03 * Math.min(1, m.t * 6) * Math.exp(-m.t * 1.5);
    if (a > 5e-4) {
      const w = m.t * 13 + m.id * 1.7;
      _q.multiply(_r.setFromAxisAngle(_x, a * Math.sin(w))).multiply(_r.setFromAxisAngle(_y, a * 0.8 * Math.cos(w * 0.87)));
    }
    return p;
  }

  /** Yakındaki füzenin dört kumanda kanatçığı: hücum kenarı burnun gittiği yana kırılır; güdüm sürerken ince ince çalışır. */
  private setFins(b: { fins: THREE.InstancedMesh; shaft: number; n: number }, m: Missile, p: Pose): void {
    for (let k = 0; k < 4; k++) {
      const a = FIN_AT[k];
      let d = m.t > 0.3 ? FIN_GAIN * (p.wx * Math.cos(a) - p.wy * Math.sin(a)) : 0;
      if (m.targetId >= 0 && m.t > 0.3) d += 0.022 * Math.sin(m.t * 38 + k * 1.9 + m.id);
      d = THREE.MathUtils.clamp(d, -FIN_MAX, FIN_MAX);
      _f.makeRotationZ(-a).multiply(_g.makeRotationY(d));
      _f.elements[14] = b.shaft;
      b.fins.setMatrixAt(b.n * 4 + k, _f.premultiply(_m));
    }
  }

  clear(): void {
    this.smoke.clear();
    this.glints.begin();
    this.glints.end();
    skinFlash.skFl.value.w = 0;
    for (const b of this.bodies.values()) b.near.count = b.far.count = b.fins.count = 0;
    this.poses.clear();
    for (const j of this.jets) j.hide();
  }

  /** persist: kalitenin duman ömrü payı; steps: alevin adım sınırı; alpha: simülasyon adımının ara değeri; pxAngle: bir pikselin açısı (radyan). */
  update(list: readonly Missile[], cam: THREE.Camera, time: number, alpha: number, o: { ms: number; vis: number; atmo: Atmosphere; pxAngle: number; pxRatio: number; steps: number; bloom: boolean; persist: number; effects: boolean; veil: (p: THREE.Vector3) => number; upOf: (id: number) => THREE.Vector3 | null }): void {
    let drawn = 0;
    let jet = 0;
    this.frame++;
    for (const b of this.bodies.values()) b.n = b.f = 0;
    this.glints.begin();
    // Gövde uçaklarla aynı büyütmede: uçağının yanında oyuncak ya da kütük gibi durmasın
    const sc = Math.max(o.ms, 1);
    this.smoke.persist = o.persist;
    const fl = skinFlash.skFl.value.set(0, 0, 0, 0);
    skinFlash.skFc.value.setRGB(1, 0.5, 0.18);
    let young = 1.2;
    for (const m of list) {
      if (drawn++ >= this.max) break;
      _p.lerpVectors(m.prev, m.pos, alpha);
      const pose = this.poseOf(m, time, this.poses.has(m.id) ? null : o.upOf(m.ownerId));
      _m.compose(_p, _q, _one.setScalar(sc));
      const dist = _p.distanceTo(cam.position);
      const len = missileSize(m.def.id).L;
      const px = (len * sc) / Math.max(dist * o.pxAngle, 1e-6);
      const b = this.bodyOf(m.def.id);
      if (px > 60) {
        b.near.setMatrixAt(b.n, _m);
        this.setFins(b, m, pose);
        b.n++;
      } else b.far.setMatrixAt(b.f++, _m);
      if (m.burn <= 0) continue;
      const tail = _tail.copy(_p).addScaledVector(m.axis, (-len / 2) * sc);
      // Duman alevin içinden değil, ucuna yakın yerden başlar
      if (o.effects) this.smoke.feed(m.id, _puff.copy(tail).addScaledVector(m.axis, -0.9 * sc), time, m.def.burn);
      const f = Math.min(1, m.t * 14) * Math.min(1, m.burn * 5 + 0.15);
      // Öndeki bulut alevi ve parıltıyı örter, arkadaki örtmez
      const veil = o.veil(tail);
      // En son atılanın alevi yanından geçtiği gövdeyi aydınlatır; ilk anda rayın dibinde patlar gibi parlak
      if (m.t < young && dist < 900) {
        young = m.t;
        _puff.copy(tail).addScaledVector(m.axis, -0.8 * sc);
        fl.set(_puff.x, _puff.y, _puff.z, (12 + 30 * Math.exp(-m.t * 13)) * Math.min(1, m.t * 40 + 0.2) * sc * sc);
      }
      // Parıltı: gündüz küçük ve soluk, gece alevin çevresini aydınlatır; pusta söner
      const nt = o.atmo.night;
      // Alevin kendisi seçiliyorsa parıltı geri çekilir (gündüz alevi örtüyordu)
      const seen = THREE.MathUtils.smoothstep(px, 45, 200) * (0.8 - 0.55 * nt);
      // Tutuşma: ilk onda bir saniye alev iri ve göz alıcı
      const birth = Math.exp(-m.t * 13) * Math.min(1, m.t * 40 + 0.3);
      const size = Math.max(((1.5 + 1.6 * nt + 4.5 * birth) * sc) / Math.max(dist * o.pxAngle, 1e-6), 7 + 6 * nt + 7 * birth);
      this.glints.add(_puff.copy(tail).addScaledVector(m.axis, (-0.45 - 1.1 * birth) * sc), size * o.pxRatio * (0.94 + 0.1 * Math.sin(time * 61 + m.id)), (f * (0.42 + 0.3 * nt) * (1 - seen) + 0.95 * birth) * Math.exp(-dist / 16000) * veil);
      if (jet >= FLAMES || veil < 0.02) continue;
      const j = (this.jets[jet] ??= this.newJet());
      jet++;
      j.mesh.position.copy(tail);
      j.mesh.quaternion.copy(_q);
      // Alev birimi 15 cm: ağız 4 cm yarıçap, alev ~1,9 m; tutuşurken büyür, yakıt biterken kısalır
      j.mesh.scale.setScalar(0.15 * sc * (1 + 0.75 * birth));
      const t = time % 500;
      j.set({
        flame: f, len: 12.4 * (0.35 + 0.65 * f) * (1 + 0.3 * birth) * (1 + 0.05 * Math.sin(t * 57 + m.id) + 0.04 * Math.sin(t * 91)), cell: 2, exitZ: 0.1, exitR: 0.27,
        gain: (1.15 + 0.5 * o.atmo.night) * (0.94 + 0.08 * Math.sin(t * 77 + m.id * 2)), night: o.atmo.night, time: t, steps: Math.max(6, Math.min(o.steps, px * 0.4)), bloom: o.bloom, veil,
      });
    }
    this.glints.end();
    for (let i = jet; i < this.jets.length; i++) this.jets[i].hide();
    if (this.poses.size) for (const [id, p] of this.poses) if (p.seen !== this.frame) this.poses.delete(id);
    for (const b of this.bodies.values()) for (const [mesh, n] of [[b.near, b.n], [b.far, b.f], [b.fins, b.n * 4]] as const) {
      mesh.count = n;
      if (n) mesh.instanceMatrix.needsUpdate = true;
    }
    this.smoke.update(cam, time, o.atmo, o.pxAngle, o.vis, o.veil);
  }

  private newJet(): FlameJet {
    const j = new FlameJet(0.15, this.jets.length * 0.43 + 0.2, 'rocket');
    this.group.add(j.mesh);
    return j;
  }
}
