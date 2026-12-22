// Efsanevi yılbaşı görünümlerinin patlaması (2026-12-12, erken erişim; skins.ts): oyuncunun "Yılbaşı gecesi" görünümlü uçağı
// patlayınca olağan patlamanın içinde havai fişekler, "Noel Baba'nın kızağı" görünümlüsünde paraşütlü hediyeler ve altın toz.
// Olağan patlama (effects.ts) aynen olur; bunlar onun içine karışır. gameRenderer.ts consumeEvents çağırır.
//
// Kıvılcımlar ekran kartında hesaplanır (`Sparks`): her kıvılcım doğduğu anda bir kez yazılır (yer, hız, renk, sürükleme,
// yerçekimi), yolu gölgelendiricide kapalı biçimden: x(t) = x0 + v0·e + (g/k)(t − e), e = (1 − e^(−kt))/k. İşlemci her karede
// yalnız saati ilerletir; binlerce kıvılcım telefonda da ucuz. Kuyruk, kıvılcımın kısa süre önceki yerine uzanan çizgi.
// Hediyeler az sayıda, işlemcide (örnekli çizim): dönerek düşer, paraşütü açılır, rüzgârla süzülür, yere inince söner.

import * as THREE from 'three';
import { G, rand } from '../core/math';
import { groundLevel } from '../sim/terrain';
import { archU } from './arch';
import { linkAtmosphere, WIND } from './atmosphere';
import type { Effects } from './effects';
import { giftParts } from './festiveGeo';
import { FOG_FADE } from './lamps';
import { canopyGeometry } from './munitions';

type Shader = { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string };

const SPARK_MAX = 6000;
/** Kıvılcım renkleri (eklemeli: parlak). */
const COLORS = {
  gold: 0xffb43c,
  red: 0xff2a24,
  green: 0x2cff5c,
  silver: 0xe4ecff,
  blue: 0x4a78ff,
  magenta: 0xff40d0,
  orange: 0xff7a1c,
};
const FIREWORK = [COLORS.gold, COLORS.red, COLORS.green, COLORS.silver, COLORS.blue, COLORS.magenta, COLORS.orange];
/** Hediye kağıdı ve kurdelesi (kızaktaki hediyelerin renkleri), paraşüt kubbesi. */
const PAPER = [0xc8141e, 0x1f7a3a, 0xe0a82a, 0x2a5bd7, 0xf4f1ea, 0x7a2bb0];
const RIBBON = [0xf0c445, 0xf0c445, 0xc8141e, 0xf0c445, 0xc8141e, 0xf0c445];
const CHUTE = [0xf4f1ea, 0xc8141e, 0x2a8a4a, 0xf2c24a];

const _c = new THREE.Color();
const _v = new THREE.Vector3();
const _w = new THREE.Vector3();
const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _q2 = new THREE.Quaternion();
const _s = new THREE.Vector3();
const _p = new THREE.Vector3();
const _e = new THREE.Euler();
const UP = new THREE.Vector3(0, 1, 0);

function randDir(out = new THREE.Vector3()): THREE.Vector3 {
  const z = rand(-1, 1);
  const a = rand(0, Math.PI * 2);
  const r = Math.sqrt(1 - z * z);
  return out.set(r * Math.cos(a), z, r * Math.sin(a));
}

function pick<T>(list: readonly T[]): T {
  return list[Math.floor(Math.random() * list.length)];
}

/**
 * Kıvılcım büyüklüğü: kamera uzaklığıyla büyür (vis: efekt ya da model büyütmesinin büyüğü, en çok 12; gameRenderer.ts
 * festiveBoom), yakında da fişek uçağın iki-üç katı açılır; yoksa uzaktan bakışta büyüyen ateş topunun ve büyütülen uçağın
 * içinde kaybolur. Hız ve yerçekimi aynı katla büyür: biçim her uzaklıkta aynı.
 */
function sparkScale(vis: number): number {
  return 2 * Math.min(Math.max(vis, 1), 12) ** 0.9;
}

/** Kıvılcımın t saniyedeki yeri (gölgelendiricideki biçimin aynısı). */
function sparkAt(out: THREE.Vector3, p: THREE.Vector3, v: THREE.Vector3, k: number, g: number, t: number): THREE.Vector3 {
  const kk = Math.max(k, 1e-3);
  const e = (1 - Math.exp(-kk * t)) / kk;
  return out.copy(p).addScaledVector(v, e).add(_w.set(0, -g * ((t - e) / kk), 0));
}

/** Kıvılcımın t saniyedeki hızı. */
function sparkVel(out: THREE.Vector3, v: THREE.Vector3, k: number, g: number, t: number): THREE.Vector3 {
  const kk = Math.max(k, 1e-3);
  const f = Math.exp(-kk * t);
  return out.copy(v).multiplyScalar(f).add(_w.set(0, (-g / kk) * (1 - f), 0));
}

function sparkShader(shader: Shader, u: Record<string, THREE.IUniform>): void {
  linkAtmosphere(shader);
  Object.assign(shader.uniforms, u, archU);
  shader.vertexShader = shader.vertexShader
    .replace(
      '#include <common>',
      /* glsl */ `#include <common>
      attribute vec4 aO;
      attribute vec4 aV;
      attribute vec4 aC;
      attribute vec4 aP;
      uniform float sparkTime;
      uniform vec2 sparkPx;
      varying vec4 vSp;
      varying vec3 vSpC;
      vec3 sparkAt( float t ) {
        float k = max( aP.x, 1e-3 );
        float e = ( 1.0 - exp( - k * t ) ) / k;
        return aO.xyz + aV.xyz * e - vec3( 0.0, aP.y * ( t - e ) / k, 0.0 );
      }`,
    )
    .replace(
      '#include <project_vertex>',
      /* glsl */ `
      float age = sparkTime - aO.w;
      float u = age / max( aV.w, 1e-3 );
      float alive = step( 0.0, age ) * step( u, 1.0 );
      vec4 hv = viewMatrix * vec4( sparkAt( max( age, 0.0 ) ), 1.0 );
      vec4 tv = viewMatrix * vec4( sparkAt( max( age - aP.w, 0.0 ) ), 1.0 );
      float depth = max( - hv.z, 0.5 );
      // En az ~2 piksel en (uzaktaki kıvılcım kaybolmasın); inceyken biraz sönük (ekranı beyaza boyamasın)
      float w = max( aC.w, sparkPx.x * depth * 2.0 ) * sparkPx.y;
      vec3 d = hv.xyz - tv.xyz;
      float dl = length( d );
      vec3 dn = dl > 1e-4 ? d / dl : vec3( 0.0, 1.0, 0.0 );
      vec3 side = cross( dn, normalize( hv.xyz ) );
      float sl = length( side );
      side = sl > 1e-3 ? side / sl : vec3( 1.0, 0.0, 0.0 );
      vec3 a = hv.xyz + dn * w * 0.5;
      vec3 b = tv.xyz - dn * w * 0.5;
      vec3 sp = mix( a, b, position.y ) + side * w * position.x;
      // Çatırtılı kıvılcım ömrünün ikinci yarısında yanıp söner (her biri kendi evresinde)
      float tw = 1.0;
      if ( aP.z > 0.0 ) tw = mix( 1.0, step( 0.45, fract( age * aP.z + fract( aO.x * 0.1372 + aO.z * 0.0713 + aV.y * 0.31 ) ) ), smoothstep( 0.25, 0.6, u ) );
      float fade = smoothstep( 0.0, 0.03, u ) * ( 1.0 - smoothstep( 0.55, 1.0, u ) );
      float thin = clamp( aC.w * sparkPx.y / w, 0.55, 1.0 );
      vSp = vec4( position.x * 2.0, position.y, fade * tw * alive * thin, 1.0 - u );
      vSpC = aC.rgb;
      // Sönmüş kıvılcım kameranın arkasına: çizilmez
      vec4 mvPosition = vec4( alive > 0.5 ? sp : vec3( 0.0, 0.0, 1.0 ), 1.0 );
      gl_Position = projectionMatrix * mvPosition;`,
    );
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform float archNight;\nvarying vec4 vSp;\nvarying vec3 vSpC;')
    .replace(
      '#include <color_fragment>',
      /* glsl */ `#include <color_fragment>
      float sx = abs( vSp.x );
      float spEdge = 1.0 - smoothstep( 0.5, 1.0, sx );
      float spCore = exp( - sx * sx * 9.0 );
      float spTail = pow( max( 1.0 - vSp.y, 0.0 ), 1.5 );
      // Yeni kıvılcım ortası beyaza yakın sıcak, söndükçe kendi rengine ve koyuya döner. Önceden çarpılmış alfa: renk eklenir,
      // arka plan biraz örtülür: gece eklemeli gibi parlar, gündüz daha az parlak ve daha örtücü (açık gökte renk beyaza kaçmasın)
      vec3 spHot = mix( vSpC, vec3( 1.0, 0.96, 0.88 ), spCore * 0.35 * vSp.w );
      float spA = ( 0.35 * spEdge + 0.65 * spCore ) * spTail * vSp.z;
      diffuseColor.rgb = spHot * mix( 0.8 + 0.6 * vSp.w, 0.9 + 1.7 * vSp.w, archNight ) * spA;
      diffuseColor.a = spA * mix( 0.85, 0.6, archNight );`,
    )
    .replace('#include <fog_fragment>', `${FOG_FADE}
      #ifdef USE_FOG
        gl_FragColor.a *= 1.0 - fogFactor;
      #endif`);
}

/** Ekran kartında uçan kıvılcımlar: halka tampon (en eskisinin yerine yazılır). */
class Sparks {
  readonly mesh: THREE.Mesh;
  private readonly arrays: Float32Array[];
  private readonly attrs: THREE.InstancedBufferAttribute[];
  private next = 0;
  private lo = Infinity;
  private hi = -1;
  private wrapped = false;
  private lastDeath = -1;
  time = 0;
  readonly u = { sparkTime: { value: 0 }, sparkPx: { value: new THREE.Vector2(0.002, 1) } };

  constructor() {
    // x: −0,5..0,5 en, y: 0 (baş) .. 1 (kuyruk)
    const base = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
    const geo = new THREE.InstancedBufferGeometry();
    geo.index = base.index;
    geo.setAttribute('position', base.getAttribute('position'));
    this.arrays = [];
    this.attrs = [];
    for (const name of ['aO', 'aV', 'aC', 'aP']) {
      const a = new Float32Array(SPARK_MAX * 4);
      const attr = new THREE.InstancedBufferAttribute(a, 4).setUsage(THREE.DynamicDrawUsage);
      geo.setAttribute(name, attr);
      this.arrays.push(a);
      this.attrs.push(attr);
    }
    this.kill();
    geo.instanceCount = SPARK_MAX;
    const mat = new THREE.MeshBasicMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    });
    mat.onBeforeCompile = (s) => sparkShader(s, this.u);
    mat.customProgramCacheKey = () => 'festSpark';
    this.mesh = new THREE.Mesh(geo, mat);
    this.mesh.frustumCulled = false;
    // Dumandan ve iz mermilerinden sonra: patlamanın dumanının içinden parlar
    this.mesh.renderOrder = 6;
    this.mesh.visible = false;
  }

  /** Bütün kıvılcımlar sönük (doğuş zamanı çok eskide). */
  private kill(): void {
    const o = this.arrays[0];
    for (let i = 0; i < SPARK_MAX; i++) o[i * 4 + 3] = -1e9;
    this.wrapped = true;
  }

  clear(): void {
    this.kill();
    this.time = 0;
    this.lastDeath = -1;
    this.mesh.visible = false;
  }

  /**
   * Kıvılcım: yer, hız (m/sn), renk, en (m), ömür (sn), sürükleme (1/sn), yerçekimi (m/sn²), yanıp sönme sıklığı (Hz; 0 yok),
   * kuyruk (sn), gecikme (sn).
   */
  add(p: THREE.Vector3, v: THREE.Vector3, color: number | THREE.Color, size: number, life: number, drag: number, grav: number, twinkle = 0, trail = 0.15, delay = 0): void {
    const i = this.next;
    this.next = (i + 1) % SPARK_MAX;
    const t0 = this.time + delay;
    const [o, vv, c, pp] = this.arrays;
    const j = i * 4;
    o[j] = p.x;
    o[j + 1] = p.y;
    o[j + 2] = p.z;
    o[j + 3] = t0;
    vv[j] = v.x;
    vv[j + 1] = v.y;
    vv[j + 2] = v.z;
    vv[j + 3] = life;
    _c.set(color);
    c[j] = _c.r;
    c[j + 1] = _c.g;
    c[j + 2] = _c.b;
    c[j + 3] = size;
    pp[j] = drag;
    pp[j + 1] = grav;
    pp[j + 2] = twinkle;
    pp[j + 3] = trail;
    if (i < this.lo) this.lo = i;
    if (i > this.hi) this.hi = i;
    if (this.next === 0) this.wrapped = true;
    this.lastDeath = Math.max(this.lastDeath, t0 + life);
    this.mesh.visible = true;
  }

  update(dt: number, cam: THREE.PerspectiveCamera, viewH: number): void {
    this.time += dt;
    this.u.sparkTime.value = this.time;
    this.u.sparkPx.value.set((2 * Math.tan((cam.fov * Math.PI) / 360)) / Math.max(viewH, 1), 1);
    if (this.wrapped || this.hi >= 0) {
      const all = this.wrapped;
      for (const a of this.attrs) {
        a.clearUpdateRanges();
        if (all) a.addUpdateRange(0, SPARK_MAX * 4);
        else a.addUpdateRange(this.lo * 4, (this.hi - this.lo + 1) * 4);
        a.needsUpdate = true;
      }
      this.lo = Infinity;
      this.hi = -1;
      this.wrapped = false;
    }
    if (this.idle) this.mesh.visible = false;
  }

  /** Yanan kıvılcım yok. */
  get idle(): boolean {
    return this.time > this.lastDeath;
  }
}

/** Sıradaki iş: havai fişek fişeğinin patlaması, fıskiyenin yeni demeti. */
interface Pending {
  t: number;
  run: () => void;
}

interface Gift {
  pos: THREE.Vector3;
  vel: THREE.Vector3;
  rot: THREE.Quaternion;
  spin: THREE.Vector3;
  size: THREE.Vector3;
  paper: number;
  ribbon: number;
  chute: number;
  age: number;
  /** Paraşütün açıldığı an (sn); açılınca 0 → 1. */
  chuteAt: number;
  open: number;
  /** Yere indiği an (−1 havada). */
  landed: number;
  /** İndiği yerin yüksekliği. */
  floor: number;
  /** Altın toz serpme sayacı. */
  dust: number;
  sway: number;
  /** Hareket ölçeği (doğduğu andaki büyütme): uzaktan bakışta hediyeler büyük çizildiği için hız, yerçekimi ve rüzgâr da büyür. */
  k: number;
}

const GIFT_MAX = 64;

export class FestiveFx {
  readonly group = new THREE.Group();
  private readonly sparks = new Sparks();
  private pending: Pending[] = [];
  private gifts: Gift[] = [];
  private readonly paper: THREE.InstancedMesh;
  private readonly ribbon: THREE.InstancedMesh;
  private readonly canopy: THREE.InstancedMesh;
  /** Kaliteye göre kıvılcım sayısı katı (Düşük 0,5, Orta 0,75, Yüksek 1). */
  private q = 1;

  constructor() {
    const gp = giftParts(1, 1, 1, false);
    const make = (geo: THREE.BufferGeometry, side: THREE.Side = THREE.FrontSide) => {
      const m = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, side }), GIFT_MAX);
      m.count = 0;
      m.frustumCulled = false;
      m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      m.setColorAt(0, new THREE.Color(1, 1, 1));
      m.instanceColor!.setUsage(THREE.DynamicDrawUsage);
      return m;
    };
    // Kutu ortası başlangıçta (dönerken kendi ortasında döner)
    this.paper = make(gp.paper.translate(0, -0.5, 0));
    this.ribbon = make(gp.ribbon.translate(0, -0.5, 0));
    // Kubbe: askı ipleri kubbe biriminde 1,5 aşağı (hediyenin tepesi)
    this.canopy = make(canopyGeometry(1.5), THREE.DoubleSide);
    this.group.add(this.sparks.mesh, this.paper, this.ribbon, this.canopy);
  }

  /** Grafik kalitesi: aynı anda en çok kaç duman parçacığı (Effects.setLimit ile aynı sayı). */
  setQuality(puffs: number): void {
    this.q = puffs >= 4000 ? 1 : puffs >= 2000 ? 0.75 : 0.5;
  }

  clear(): void {
    this.sparks.clear();
    this.pending.length = 0;
    this.gifts.length = 0;
    this.paper.count = this.ribbon.count = this.canopy.count = 0;
  }

  private n(base: number): number {
    return Math.max(4, Math.round(base * this.q));
  }

  // ------------------------------------------------------------------ havai fişek

  /**
   * Fişeğin patlaması: şakayık (küre), halka, söğüt (uzun sarkan altın kuyruklar), çatırtı (yanıp sönen beyaz-altın kıvılcımlar),
   * iki renkli şakayık. s: büyüklük (sparkScale). carry: fişeğin o anki hızının payı.
   */
  private shellBurst(p: THREE.Vector3, carry: THREE.Vector3, s: number, fx: Effects | null): void {
    const kind = pick(['peony', 'peony', 'ring', 'willow', 'crackle', 'duo'] as const);
    const c1 = pick(FIREWORK);
    let c2 = pick(FIREWORK);
    if (c2 === c1) c2 = COLORS.silver;
    const size = 0.42 * Math.sqrt(s);
    const d = new THREE.Vector3();
    if (kind === 'ring') {
      // Halka: rastgele eğik düzlemde, ortasında az sayıda kıvılcım
      const nrm = randDir(new THREE.Vector3());
      const a = new THREE.Vector3().crossVectors(nrm, Math.abs(nrm.y) < 0.9 ? UP : new THREE.Vector3(1, 0, 0)).normalize();
      const b = new THREE.Vector3().crossVectors(nrm, a);
      const n = this.n(56);
      for (let i = 0; i < n; i++) {
        const t = (i / n) * Math.PI * 2;
        d.copy(a).multiplyScalar(Math.cos(t)).addScaledVector(b, Math.sin(t)).multiplyScalar(rand(25, 28) * s).add(carry);
        this.sparks.add(p, d, c1, size, rand(1.5, 1.9), 1.3, 3.5 * s, 0, 0.2);
      }
      for (let i = 0, m = this.n(16); i < m; i++) this.sparks.add(p, randDir(d).multiplyScalar(rand(6, 10) * s).add(carry), c2, size, rand(1.2, 1.6), 1.3, 3.5 * s, 0, 0.15);
    } else if (kind === 'willow') {
      for (let i = 0, n = this.n(70); i < n; i++) {
        this.sparks.add(p, randDir(d).multiplyScalar(rand(17, 23) * s).add(carry), COLORS.gold, size * 0.8, rand(3.0, 3.8), 2.2, 7 * s, 0, 0.7);
      }
    } else if (kind === 'crackle') {
      for (let i = 0, n = this.n(80); i < n; i++) {
        this.sparks.add(p, randDir(d).multiplyScalar(rand(10, 30) * s).add(carry), i % 3 ? 0xfff2cc : COLORS.gold, size * 0.6, rand(1.1, 1.7), 1.6, 3 * s, rand(16, 26), 0.08);
      }
    } else {
      const two = kind === 'duo';
      for (let i = 0, n = this.n(90); i < n; i++) {
        randDir(d);
        const col = two ? (d.y > 0 ? c1 : c2) : c1;
        this.sparks.add(p, d.multiplyScalar(rand(22, 28) * s).add(carry), col, size, rand(1.6, 2.2), 1.4, 3.5 * s, Math.random() < 0.15 ? 9 : 0, 0.2);
      }
    }
    if (fx) {
      // Patlama anı: kısa beyaz parlama, sonra soluk gri barut dumanı
      fx.spawn(p, { size: 4.5 * s, life: 0.12, color: 0xfff0d8, bright: 1.2, glow: true, opaque: 0, soft: true, grow: 0.6, fadeIn: 0, fadeOut: 0.06 });
      fx.spawn(p, { size: 5 * s, life: 7, color: 0x8e8e94, alpha: 0.32, grow: 2.4, rise: 0.4, drag: 1, fadeIn: 0.05, fadeOut: 0.5, vel: carry.clone().multiplyScalar(0.3) });
    }
  }

  /** Yükselen fişek: altın kıvılcım kuyruğu bırakır, fitili bitince patlar. */
  private shell(p: THREE.Vector3, v: THREE.Vector3, fuse: number, s: number, delay: number, fx: Effects | null): void {
    const drag = 0.35;
    const g = G * s;
    this.sparks.add(p, v, 0xffe2a0, 0.5 * Math.sqrt(s), fuse, drag, g, 0, 0.35, delay);
    // Fişeğin yolunda serpilen küçük kıvılcımlar
    const n = this.n(14);
    const q = new THREE.Vector3();
    const dv = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      const t = ((i + 0.5) / n) * fuse;
      sparkAt(q, p, v, drag, g, t);
      sparkVel(dv, v, drag, g, t).multiplyScalar(0.15).add(randDir(_v).multiplyScalar(rand(1, 3) * s));
      this.sparks.add(q, dv, COLORS.gold, 0.16 * Math.sqrt(s), rand(0.5, 0.9), 1.5, 5 * s, 0, 0.1, delay + t);
    }
    const at = sparkAt(new THREE.Vector3(), p, v, drag, g, fuse);
    const carry = sparkVel(new THREE.Vector3(), v, drag, g, fuse).multiplyScalar(0.4);
    this.pending.push({ t: this.sparks.time + delay + fuse, run: () => this.shellBurst(at, carry, s, fx) });
  }

  /**
   * "Yılbaşı gecesi" görünümlü uçak patladı: havada (ground = false) çekirdekte çok renkli şakayık ve çatırtı, dört-altı fişek
   * her yöne (çoğu yukarı) fırlayıp patlar; yerde (çakılma) enkazdan altın fıskiye ve art arda yükselen fişekler.
   * vis: efekt büyütmesi (kamera uzaklığı, fxScale): uzaktan bakışta fişekler patlamayla birlikte büyür (sparkScale).
   */
  fireworks(pos: THREE.Vector3, vel: THREE.Vector3 | undefined, ground: boolean, vis: number, fx: Effects | null): void {
    const s = sparkScale(vis);
    const d = new THREE.Vector3();
    if (!ground) {
      const carry = vel ? vel.clone().multiplyScalar(0.3) : new THREE.Vector3();
      for (let i = 0, n = this.n(110); i < n; i++) {
        this.sparks.add(pos, randDir(d).multiplyScalar(rand(18, 32) * s).add(carry), pick(FIREWORK), 0.42 * Math.sqrt(s), rand(1.4, 2.2), 1.5, 3.5 * s, 0, 0.2);
      }
      for (let i = 0, n = this.n(40); i < n; i++) {
        this.sparks.add(pos, randDir(d).multiplyScalar(rand(6, 16) * s).add(carry), 0xfff2cc, 0.26 * Math.sqrt(s), rand(1.0, 1.6), 1.6, 2 * s, rand(16, 26), 0.06, 0.05);
      }
      const shells = 4 + Math.floor(Math.random() * 3);
      const half = vel ? vel.clone().multiplyScalar(0.5) : new THREE.Vector3();
      for (let i = 0; i < shells; i++) {
        d.set(rand(-1, 1), rand(0.25, 1.2), rand(-1, 1)).normalize();
        this.shell(pos, d.multiplyScalar(rand(32, 46) * s).add(half), rand(0.7, 1.3), s, rand(0, 0.25), fx);
      }
    } else {
      // Fıskiye: yerden yukarı altın kıvılcım demetleri (2,4 sn)
      const base = pos.clone();
      base.y = Math.max(base.y, groundLevel(base.x, base.z)) + 1;
      for (let b = 0; b < 8; b++) {
        this.pending.push({
          t: this.sparks.time + b * 0.3,
          run: () => {
            for (let i = 0, n = this.n(18); i < n; i++) {
              const a = rand(0, Math.PI * 2);
              const r = rand(0, 0.45);
              d.set(Math.cos(a) * r, 1, Math.sin(a) * r).normalize().multiplyScalar(rand(18, 30) * s);
              this.sparks.add(base, d, i % 4 ? COLORS.gold : 0xfff2cc, 0.3 * Math.sqrt(s), rand(1.2, 1.8), 0.6, G * s, i % 5 ? 0 : 14, 0.2);
            }
          },
        });
      }
      const shells = 5 + Math.floor(Math.random() * 3);
      for (let i = 0; i < shells; i++) {
        d.set(rand(-0.25, 0.25), 1, rand(-0.25, 0.25)).normalize().multiplyScalar(rand(48, 60) * s);
        this.shell(base, d, rand(1.3, 1.8), s, i * rand(0.3, 0.5), fx);
      }
    }
  }

  // ------------------------------------------------------------------ hediyeler

  /** Altın yıldız tozu: yavaş açılan, yanıp sönen altın ve beyaz kıvılcımlar ve bir halka. */
  private stardust(pos: THREE.Vector3, carry: THREE.Vector3, s: number, fx: Effects | null): void {
    const d = new THREE.Vector3();
    for (let i = 0, n = this.n(150); i < n; i++) {
      this.sparks.add(pos, randDir(d).multiplyScalar(rand(8, 22) * s).add(carry), i % 3 ? COLORS.gold : 0xfff6dc, 0.22 * Math.sqrt(s), rand(2.4, 3.8), 1.1, 1.2 * s, rand(10, 20), 0.12);
    }
    const nrm = randDir(new THREE.Vector3());
    nrm.y = Math.abs(nrm.y) + 1.5;
    nrm.normalize();
    const a = new THREE.Vector3().crossVectors(nrm, new THREE.Vector3(1, 0, 0)).normalize();
    const b = new THREE.Vector3().crossVectors(nrm, a);
    for (let i = 0, n = this.n(48); i < n; i++) {
      const t = (i / n) * Math.PI * 2;
      d.copy(a).multiplyScalar(Math.cos(t)).addScaledVector(b, Math.sin(t)).multiplyScalar(30 * s).add(carry);
      this.sparks.add(pos, d, 0xffd77a, 0.34 * Math.sqrt(s), rand(1.0, 1.3), 1.8, s, 0, 0.18);
    }
    if (fx) fx.spawn(pos, { size: 5 * s, life: 0.45, color: 0xffd27a, bright: 1.1, glow: true, opaque: 0, soft: true, grow: 1.2, fadeIn: 0, fadeOut: 0.4 });
  }

  /**
   * Noel yıldızı: kameraya dönük düzlemde beş köşeli yıldız biçiminde açılan altın kıvılcımlar (hepsinin sürüklemesi aynı: biçim
   * açılırken korunur, yalnız büyür). eye: kamera (yoksa yıldız dik düzlemde, kuzeye bakar).
   */
  private starBurst(p: THREE.Vector3, carry: THREE.Vector3, s: number, eye: THREE.Vector3 | null): void {
    const f = eye ? new THREE.Vector3().subVectors(eye, p).normalize() : new THREE.Vector3(0, 0, 1);
    const right = new THREE.Vector3().crossVectors(UP, f);
    if (right.lengthSq() < 1e-4) right.set(1, 0, 0);
    right.normalize();
    const up = new THREE.Vector3().crossVectors(f, right).normalize();
    const d = new THREE.Vector3();
    const R = 44 * s;
    const life = rand(1.8, 2.0);
    for (let i = 0, n = this.n(130); i < n; i++) {
      // Çevre boyunca eşit aralık: on köşe, dışta 1, içte 0,4; ilk köşe tepede
      const u = (i / n) * 10;
      const j = Math.floor(u);
      const fr = u - j;
      const a0 = (j / 10) * Math.PI * 2 + Math.PI / 2;
      const a1 = ((j + 1) / 10) * Math.PI * 2 + Math.PI / 2;
      const r0 = j % 2 ? 0.4 : 1;
      const r1 = (j + 1) % 2 ? 0.4 : 1;
      const x = Math.cos(a0) * r0 * (1 - fr) + Math.cos(a1) * r1 * fr;
      const y = Math.sin(a0) * r0 * (1 - fr) + Math.sin(a1) * r1 * fr;
      d.copy(right).multiplyScalar(x * R).addScaledVector(up, y * R).add(carry);
      this.sparks.add(p, d, i % 5 ? COLORS.gold : 0xfff6dc, 0.4 * Math.sqrt(s), life, 1.4, 0.5 * s, 0, 0.1);
    }
  }

  /**
   * Hediye: gerçekte kucak dolusu kutudan iri (0,9–1,4 m; uzaktan da seçilsin), çizimde uçaklar gibi model büyütmesiyle
   * büyür (updateGifts).
   */
  private addGift(pos: THREE.Vector3, vel: THREE.Vector3, chuteAt: number, k: number): void {
    if (this.gifts.length >= GIFT_MAX) return;
    const i = Math.floor(Math.random() * PAPER.length);
    const w = rand(0.9, 1.4);
    this.gifts.push({
      pos: pos.clone(), vel: vel.clone(), rot: new THREE.Quaternion().setFromEuler(_e.set(rand(0, 6), rand(0, 6), rand(0, 6))),
      spin: new THREE.Vector3(rand(-5, 5), rand(-5, 5), rand(-5, 5)),
      size: new THREE.Vector3(w, w * rand(0.7, 1.2), w * rand(0.8, 1.1)),
      paper: PAPER[i], ribbon: RIBBON[i], chute: pick(CHUTE), age: 0, chuteAt, open: 0, landed: -1, floor: 0, dust: 0, sway: rand(0, 6), k,
    });
  }

  /**
   * "Noel Baba'nın kızağı" görünümlü uçak patladı: altın yıldız tozu ve halkası; hediyeler dönerek saçılır, paraşütleri açılır,
   * rüzgârla süzülerek iner, yolda altın toz serper. Yerde (çakılma) hediyeler enkazdan yukarı fırlar, paraşütle geri iner.
   * vis: efekt büyütmesi (fxScale): altın toz patlamayla birlikte büyür; hediyeler ve kubbeler çizimde model büyütmesiyle.
   * eye: kamera (Noel yıldızı ona döner).
   */
  presents(pos: THREE.Vector3, vel: THREE.Vector3 | undefined, ground: boolean, vis: number, fx: Effects | null, eye: THREE.Vector3 | null = null): void {
    const s = sparkScale(vis);
    // Hediyelerin hareket ölçeği: çizim büyütmesiyle (model büyütmesi en çok 6) aynı; yakında gerçek fizik
    const km = Math.min(Math.max(vis, 1), 6);
    const d = new THREE.Vector3();
    if (!ground) {
      const carry = vel ? vel.clone().multiplyScalar(0.3) : new THREE.Vector3();
      this.stardust(pos, carry, s, fx);
      this.starBurst(pos, carry, s, eye);
      const n = 7 + Math.floor(Math.random() * 4);
      const half = vel ? vel.clone().multiplyScalar(0.55) : new THREE.Vector3();
      for (let i = 0; i < n; i++) {
        randDir(d).multiplyScalar(rand(8, 20) * km).add(half);
        this.addGift(_v.copy(pos).addScaledVector(randDir(_w), rand(0, 2) * km), d, rand(1.2, 2.2), km);
      }
    } else {
      const base = pos.clone();
      base.y = Math.max(base.y, groundLevel(base.x, base.z)) + 1.5;
      this.stardust(base, new THREE.Vector3(0, 5 * s, 0), s, fx);
      // Yıldız enkazın üstünde açılır (yerin içinde kalmasın)
      this.starBurst(_p.copy(base).setY(base.y + 40 * s), new THREE.Vector3(), s, eye);
      for (let i = 0, n = 8; i < n; i++) {
        const a = rand(0, Math.PI * 2);
        // Enkazın dumanının dışına saçılsın
        d.set(Math.cos(a) * rand(5, 12), rand(22, 32), Math.sin(a) * rand(5, 12)).multiplyScalar(km);
        this.addGift(base, d, rand(1.3, 1.9), km);
      }
    }
  }

  // ------------------------------------------------------------------ Noel Baba (sim/santa.ts, render/santa.ts)

  /** Kıvılcım sayısı katı (kaliteye göre: Düşük 0,5, Orta 0,75, Yüksek 1). */
  get quality(): number {
    return this.q;
  }

  /**
   * Kızağın sim tozu: bir kıvılcım (her karede birkaçı; gameRenderer.ts). Çoğu beyaz, biraz gümüş ve altın; yavaşça süzülür,
   * yanıp söner. carry: kızağın hızının payı; vis: büyütme (kamera uzaklığı); white: beyazın payı (solarken artar).
   */
  glitter(p: THREE.Vector3, carry: THREE.Vector3, vis: number, white = 0.7): void {
    const s = sparkScale(vis);
    // Nokta gibi (iz yok): yavaşça yayılır ve süzülerek düşer, çoğu yanıp söner
    const d = randDir(_v).multiplyScalar(rand(0.6, 3.2) * Math.sqrt(s)).add(carry);
    const r = Math.random();
    const col = r < white ? 0xffffff : r < white + 0.2 ? 0xdbe6ff : COLORS.gold;
    this.sparks.add(p, d, col, rand(0.025, 0.06) * Math.sqrt(s), rand(1.4, 3.2), 1.1, 0.22 * s, Math.random() < 0.8 ? rand(9, 20) : 0, 0.012);
  }

  /**
   * Kızağın ve geyiklerin çevresindeki pırıltı (hale gibi): kızakla birlikte gider (vel), kısa ömürlü, yanıp söner. Çoğu beyaz.
   */
  aura(p: THREE.Vector3, vel: THREE.Vector3, vis: number, white = 0.8): void {
    const s = sparkScale(vis);
    const d = randDir(_v).multiplyScalar(rand(0.2, 1.1) * Math.sqrt(s)).add(vel);
    const col = Math.random() < white ? 0xffffff : Math.random() < 0.6 ? 0xe4ecff : COLORS.gold;
    // İz yok: kızağın hızıyla gittiği için en kısa iz bile uzun çizgi olur
    this.sparks.add(p, d, col, rand(0.02, 0.045) * Math.sqrt(s), rand(0.35, 0.8), 0, 0, rand(14, 26), 0);
  }

  /** Noel Baba vuruldu: küçük altın-beyaz kıvılcım saçağı (büyü dökülüyor). */
  santaSpark(p: THREE.Vector3, vis: number): void {
    const s = sparkScale(vis);
    const d = new THREE.Vector3();
    for (let i = 0, n = this.n(16); i < n; i++) {
      this.sparks.add(p, randDir(d).multiplyScalar(rand(4, 12) * s), i % 3 ? COLORS.gold : 0xffffff, 0.2 * Math.sqrt(s), rand(0.5, 0.9), 2, 2 * s, 0, 0.1);
    }
  }

  /**
   * Noel Baba düşürüldü: kızak bir yıldız patlamasıyla dağılır, hediyeler gökten yağar (presents), beyaz parıltı yavaşça açılır.
   * eye: kamera (Noel yıldızı ona döner).
   */
  santaDown(p: THREE.Vector3, vel: THREE.Vector3, vis: number, fx: Effects | null, eye: THREE.Vector3 | null): void {
    this.presents(p, vel, false, vis, fx, eye);
    const s = sparkScale(vis);
    const carry = vel.clone().multiplyScalar(0.25);
    const d = new THREE.Vector3();
    for (let i = 0, n = this.n(140); i < n; i++) {
      this.sparks.add(p, randDir(d).multiplyScalar(rand(3, 14) * s).add(carry), i % 4 ? 0xffffff : 0xdbe6ff, 0.2 * Math.sqrt(s), rand(2.5, 4.2), 0.9, 0.5 * s, rand(8, 16), 0.1, rand(0, 0.6));
    }
    // Hediyeler kızağın yolu boyunca da dökülür
    const km = Math.min(Math.max(vis, 1), 6);
    for (let i = 0; i < 5; i++) {
      d.copy(vel).multiplyScalar(-rand(0.2, 1.2)).setY(0);
      this.addGift(_p.copy(p).addScaledVector(d, rand(0.5, 1.5)), randDir(_w).multiplyScalar(rand(4, 10) * km).addScaledVector(vel, 0.3), rand(1.4, 2.4), km);
    }
  }

  /**
   * Sabah: kızak solarken beyaz bir aura gibi dağılır (sim tozu; santa.ts solma süresi boyunca, art arda üç dalga). Model aynı
   * sürede saydamlaşır (render/santa.ts).
   */
  santaFade(p: THREE.Vector3, vel: THREE.Vector3, vis: number): void {
    const s = sparkScale(vis);
    const d = new THREE.Vector3();
    for (let wave = 0; wave < 3; wave++) {
      const at = this.sparks.time + wave * 1.1;
      const origin = p.clone().addScaledVector(vel, wave * 1.1);
      this.pending.push({
        t: at,
        run: () => {
          // Yumuşak pırıltı bulutu: nokta gibi (iz yok; kızağın hızını taşıyan uzun iz çizgi demeti oluyordu), yavaşça açılıp söner
          for (let i = 0, n = this.n(130); i < n; i++) {
            const col = i % 7 === 0 ? COLORS.gold : i % 3 === 0 ? 0xdbe6ff : 0xffffff;
            _p.copy(origin).add(randDir(_w).multiplyScalar(rand(0, 6) * Math.sqrt(s)));
            this.sparks.add(_p, randDir(d).multiplyScalar(rand(0.8, 4.5) * Math.sqrt(s)).addScaledVector(vel, 0.25), col, rand(0.03, 0.07) * Math.sqrt(s), rand(2.2, 4.2), 0.9, 0.12 * s, rand(8, 18), 0.006);
          }
        },
      });
    }
  }

  /** Kasabanın üstünde bırakılan hediye: tek kutu paraşütle iner, çevresinde biraz altın toz. */
  dropGift(p: THREE.Vector3, vel: THREE.Vector3, vis: number): void {
    const km = Math.min(Math.max(vis, 1), 6);
    const d = new THREE.Vector3();
    this.addGift(p, d.copy(vel).multiplyScalar(0.5).add(randDir(_w).multiplyScalar(2 * km)), rand(1.0, 1.6), km);
    const s = sparkScale(vis);
    for (let i = 0, n = this.n(28); i < n; i++) {
      this.sparks.add(p, randDir(d).multiplyScalar(rand(2, 7) * s).addScaledVector(vel, 0.4), i % 3 ? COLORS.gold : 0xffffff, 0.16 * Math.sqrt(s), rand(1.2, 2), 1.4, 1.2 * s, rand(10, 18), 0.08);
    }
  }

  private updateGifts(dt: number, k: number): void {
    let w = 0;
    for (const g of this.gifts) {
      g.age += dt;
      const ground = groundLevel(g.pos.x, g.pos.z);
      if (g.landed < 0) {
        if (g.age >= g.chuteAt) g.open = Math.min(1, g.open + dt / 0.8);
        // Kapalıyken serbest düşüş (az sürükleme); kubbe açılınca iniş hızı ~7 m/sn, yatay hız rüzgâra döner
        const drag = 0.15 + g.open * 2.2;
        g.vel.y -= G * g.k * dt;
        _v.copy(WIND).multiplyScalar(g.open * g.k);
        g.vel.x += (_v.x - g.vel.x) * (1 - Math.exp(-drag * dt));
        g.vel.z += (_v.z - g.vel.z) * (1 - Math.exp(-drag * dt));
        const vt = -7 * g.k;
        if (g.open > 0 && g.vel.y < vt) g.vel.y += (vt - g.vel.y) * (1 - Math.exp(-2.6 * g.open * dt));
        g.pos.addScaledVector(g.vel, dt);
        if (g.open < 0.05) {
          _q2.setFromEuler(_e.set(g.spin.x * dt, g.spin.y * dt, g.spin.z * dt));
          g.rot.multiply(_q2);
        } else {
          // Kubbenin altında dik durur, hafifçe sallanır
          g.sway += dt;
          _q2.setFromEuler(_e.set(Math.sin(g.sway * 1.3) * 0.12, g.sway * 0.4, Math.cos(g.sway * 1.1) * 0.12));
          g.rot.slerp(_q2, 1 - Math.exp(-3 * dt));
        }
        const half = g.size.y * 0.5 * k;
        if (g.pos.y - half <= ground) {
          g.pos.y = ground + half;
          g.floor = ground;
          g.landed = g.age;
          g.vel.set(0, 0, 0);
        }
        // Yolda altın toz (ilk 25 sn)
        g.dust -= dt;
        if (g.dust <= 0 && g.age < 25) {
          g.dust = 0.12 / this.q;
          this.sparks.add(g.pos, randDir(_v).multiplyScalar(rand(0.5, 2)), Math.random() < 0.7 ? COLORS.gold : 0xfff6dc, 0.14 * Math.sqrt(k), rand(0.8, 1.3), 1.5, 1.5, rand(12, 20), 0.05);
        }
        // Çok yüksekten iniş uzun sürer: 90 sn'den sonra havada söner
        if (g.age > 90) {
          g.landed = g.age;
          g.floor = g.pos.y - half;
        }
      }
      const gone = g.landed >= 0 ? g.age - g.landed : 0;
      if (gone > 5) continue;
      this.gifts[w++] = g;
    }
    this.gifts.length = w;
    let n = 0;
    let nc = 0;
    for (let i = 0; i < w; i++) {
      const g = this.gifts[i];
      const gone = g.landed >= 0 ? g.age - g.landed : 0;
      // Yere inen hediye 4 sn durur, sonra küçülerek kaybolur; kubbesi iner inmez söner
      const fade = gone > 4 ? Math.max(0, 1 - (gone - 4)) : 1;
      // Uçaklar gibi uzaktan bakışta büyür (model büyütmesi k); yerdeki hediye zemine oturur (yakınlaşınca da)
      _s.copy(g.size).multiplyScalar(k * fade);
      _p.copy(g.pos);
      if (g.landed >= 0) _p.y = g.floor + _s.y * 0.5;
      _m.compose(_p, g.rot, _s);
      this.paper.setMatrixAt(n, _m);
      this.ribbon.setMatrixAt(n, _m);
      this.paper.setColorAt(n, _c.set(g.paper));
      this.ribbon.setColorAt(n, _c.set(g.ribbon));
      n++;
      const cf = g.open * (g.landed >= 0 ? Math.max(0, 1 - gone / 1.2) : 1);
      if (cf > 0.02) {
        const r = Math.max(g.size.x, g.size.z) * k * 1.6 * cf;
        _q.identity().slerp(g.rot, 0.5);
        _v.set(0, g.size.y * k * 0.5 + 1.5 * r, 0).applyQuaternion(_q).add(_p);
        _s.setScalar(r);
        _m.compose(_v, _q, _s);
        this.canopy.setMatrixAt(nc, _m);
        this.canopy.setColorAt(nc, _c.set(g.chute));
        nc++;
      }
    }
    this.paper.count = this.ribbon.count = n;
    this.canopy.count = nc;
    for (const [m, c] of [[this.paper, n], [this.ribbon, n], [this.canopy, nc]] as const) {
      if (!c) continue;
      m.instanceMatrix.clearUpdateRanges();
      m.instanceMatrix.addUpdateRange(0, c * 16);
      m.instanceMatrix.needsUpdate = true;
      m.instanceColor!.clearUpdateRanges();
      m.instanceColor!.addUpdateRange(0, c * 3);
      m.instanceColor!.needsUpdate = true;
    }
  }

  /** Her karede: dt oyun saatiyle (duraklatınca durur), viewH ekran yüksekliği (CSS piksel), k model büyütmesi. */
  update(dt: number, cam: THREE.PerspectiveCamera, viewH: number, k = 1): void {
    if (dt > 0) {
      const t = this.sparks.time;
      const now = t + dt;
      if (this.pending.length) {
        const due = this.pending.filter((p) => p.t <= now).sort((a, b) => a.t - b.t);
        if (due.length) {
          this.pending = this.pending.filter((p) => p.t > now);
          // İşin kıvılcımları kendi anında doğar (kare arasında kalan patlama gecikmesin)
          for (const p of due) {
            this.sparks.time = Math.max(t, p.t);
            p.run();
          }
          this.sparks.time = t;
        }
      }
      if (this.gifts.length) this.updateGifts(dt, k);
    }
    this.sparks.update(dt, cam, viewH);
    // Uzun oyunda saat büyüyüp duyarlılığı düşmesin: boşken sıfırlanır
    if (this.sparks.idle && !this.pending.length && this.sparks.time > 900) this.sparks.clear();
    this.group.visible = this.sparks.mesh.visible || this.gifts.length > 0;
  }
}
