// Kar yağışı (2026-12-20, kullanıcı isteği): kış haritasında kar ara sıra yağar, sonra diner. Yağışın ve aranın süresi,
// yağışın gücü rastgele. Yalnız görsel: simülasyon kar yağdığını bilmez.
//
// Taneler kameranın baktığı yerde, dünya eksenine oturmuş bir kutuda: yatayda kamera uzaklığının 2,8 katı (her yakınlıkta
// ekranda aynı kar; ufka bakarken yarısı, kameraya yakın), dikeyde yerden görülen en yüksek yere dek (kameranın üstü ve
// yerin altı boşa gitmesin). Kutu dünyada sarar: kamera kayınca kayma kutu biriminde birikir, taneler yerinde kalır; kutunun
// kenarına gelen tane öbür yandan girer (kenarda söner). Konumlar gölgelendiricide hesaplanır, işlemciye kare başına iş
// düşmez. Düşüş hızı tane başına değişir (1/64 adımlı, böylece döngü kesintisiz). Taneler hafifçe salınır, rüzgârla
// (WIND) sürüklenir. Renk göğün ve güneşin ışığından gelir (gece koyulaşır), uzakta sise karışır; kameraya çok yakın
// taneler söner.
//
// Takvim simülasyon saatiyle ilerler (oyun hızlanınca o da hızlanır), taneler gerçek saatle düşer (oyun durunca da
// yağar). Kendi sayı üreteci var: ortak Math.random akışına dokunmaz (video kaydı ve senaryolar aynı kalsın). Yağış
// güçlendikçe hava kapanır (atmosphere.ts overcast: güneş kısılır, gök grileşir, pus artar). Strateji uzaklığında taneler
// söner (harita okunur kalsın). Ana menüde ve video kaydında yağmaz; kayıt sahnesi force ile ister.

import * as THREE from 'three';
import { clamp, smoothstep } from '../core/math';
import { groundLevel } from '../sim/terrain';
import { WIND, type Atmosphere } from './atmosphere';
import type { GraphicsQuality } from '../ui/settings';

/** Kaliteye göre tane sayısı. Kutunun %10–25'i görüşte: tam yağışta ekranda Düşük ~1.500–3.500, Yüksek ~4.000–9.000 tane. */
const COUNT: Record<GraphicsQuality, number> = { low: 14000, medium: 24000, high: 36000, ultra: 36000 };
const MAX = 36000;
/**
 * Kutunun yatay kenarı ve merkezinin kameradan uzaklığı (kamera uzaklığının katı; ufka bakarken yarısı). Taneler kutunun uzak
 * kenarına dek çizilir; kutunun yüksekliği oraya dek görülen göğü kapsar.
 */
const SPAN = 2.8;
const AHEAD = 1.0;
/** Düşüş (kutu birimi / sn): kamera uzaklığındaki tane ekranın yüksekliğini ~20 sn'de geçer, yakındakiler daha çabuk. */
const FALL = 0.028;
/** Rüzgârla sürüklenme düşüşün bu katı (yana yatık ama yatay değil). */
const DRIFT = 0.55;
/** Tanenin kamera uzaklığındaki boyu (CSS px) ve en büyüğü (yakındakiler). */
const FLAKE_PX = 1.7;
const FLAKE_MAX = 8;
/** Strateji uzaklığında söner (m); uzaklaştıkça önce seyrelir (harita gürültülü görünmesin). */
const FADE: [number, number] = [5000, 12000];
const THIN: [number, number] = [1500, 6000];

/** Tohumlu sayı üreteci (mulberry32). */
function prng(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Yağış takvimi (simülasyon saniyesi): yağış 80–380 sn, ara 110–620 sn. Yağış 18–45 sn'de güçlenir, 25–60 sn'de diner;
 * en güçlü anı hafif serpintiden yoğun kara (0,25–1), arada rüzgârla dalgalanır. Oyun açılınca %40 yağışın ortasında,
 * yoksa ilk yağış 45–300 sn sonra.
 */
class Showers {
  private readonly rnd: () => number;
  private t = 0;
  private s0 = 0;
  private s1 = 0;
  private peak = 0;
  private rin = 30;
  private rout = 40;
  private readonly gust: number;

  constructor(seed: number) {
    this.rnd = prng(seed);
    this.gust = this.rnd() * 100;
    if (this.rnd() < 0.4) {
      this.plan(0);
      const into = this.rin + this.rnd() * Math.max(0, this.s1 - this.s0 - this.rin - this.rout);
      this.s0 -= into;
      this.s1 -= into;
    } else this.plan(45 + this.rnd() * 255);
  }

  /** Sıradaki yağış wait sn sonra başlar. */
  private plan(wait: number): void {
    const r = this.rnd;
    this.s0 = this.t + wait;
    this.s1 = this.s0 + 80 + r() * 300;
    // Hafif ve orta yağış sık, yoğun kar arada bir
    this.peak = 0.25 + 0.75 * r() ** 1.4;
    this.rin = 18 + r() * 27;
    this.rout = 25 + r() * 35;
  }

  advance(dt: number): void {
    this.t += dt;
    if (this.t >= this.s1) this.plan(110 + this.rnd() * 510);
  }

  /** Deneme: yağış hemen başlar (güçlü). */
  startNow(): void {
    this.plan(0);
    this.peak = 0.85;
    this.rin = 8;
  }

  /** Yağışın şu anki gücü 0..1. */
  level(): number {
    const t = this.t;
    if (t <= this.s0 || t >= this.s1) return 0;
    const k = smoothstep(this.s0, this.s0 + this.rin, t) * (1 - smoothstep(this.s1 - this.rout, this.s1, t));
    const gust = 1 + 0.12 * Math.sin(t / 23 + this.gust) + 0.08 * Math.sin(t / 9.7 + this.gust * 1.7);
    return Math.min(1, this.peak * k * gust);
  }
}

const VS_HEAD = /* glsl */ `
uniform vec3 sfSpan;
uniform vec3 sfPhase;
uniform float sfFall;
uniform float sfTime;
uniform float sfSize;
uniform float sfPx;
uniform float sfMaxPx;
uniform float sfShow;
uniform float sfSoft;
uniform float sfNear;
uniform float sfFar;
attribute vec4 sfRand;
varying float vSfA;
`;

// Kutudaki yer: taban konum + ortak kayma (kamera, rüzgâr) + tanenin kendi düşüşü + salınım; kenarda söner. sfRand: x boy,
// y salınım evresi, z düşüş hızı (n/64), w sıra (yağış gücü sıradan küçük tanelere yeter)
const VS_POS = /* glsl */ `
  vec3 sp = position + sfPhase;
  sp.y -= sfFall * sfRand.z;
  float sw = sfTime * ( 0.6 + 0.8 * sfRand.y ) + sfRand.y * 47.0;
  sp.xz += vec2( sin( sw ), cos( sw * 0.77 ) ) * 0.0022;
  vec3 sl = fract( sp ) - 0.5;
  vec3 transformed = sl * sfSpan;
  vec3 ea = abs( sl );
  vSfA = ( 1.0 - smoothstep( 0.38, 0.5, max( max( ea.x, ea.y ), ea.z ) ) ) * clamp( ( sfShow - sfRand.w ) / sfSoft, 0.0, 1.0 );
`;

// Ekrandaki boy uzaklıkla küçülür; çok yakın ve çok uzak taneler söner, piksel altına inen küçülmez, solar
const VS_SIZE = /* glsl */ `
  float sfD = max( - mvPosition.z, 1e-3 );
  float sfP = sfSize * ( 0.55 + 0.9 * sfRand.x ) * sfPx / sfD;
  vSfA *= smoothstep( sfNear * 0.5, sfNear, sfD ) * ( 1.0 - smoothstep( sfFar * 0.75, sfFar, sfD ) ) * clamp( sfP / 1.5, 0.0, 1.0 );
  // İri (yakın) taneler odak dışı gibi yarı saydam
  vSfA *= 1.0 - 0.45 * smoothstep( sfMaxPx * 0.35, sfMaxPx, sfP );
  gl_PointSize = clamp( sfP, 1.5, sfMaxPx );
  if ( vSfA < 0.003 ) gl_Position = vec4( 0.0, 0.0, 2.0, 1.0 );
`;

// Yumuşak yuvarlak tane
const FS_SHAPE = /* glsl */ `
  vec2 sfC = gl_PointCoord - 0.5;
  float sfR = dot( sfC, sfC ) * 4.0;
  diffuseColor.a *= vSfA * ( 1.0 - smoothstep( 0.2, 1.0, sfR ) );
  if ( diffuseColor.a < 0.004 ) discard;
`;

const _dir = new THREE.Vector3();
const _ctr = new THREE.Vector3();
const _c = new THREE.Color();
const _d = new THREE.Color();

export class Snowfall {
  readonly points: THREE.Points;
  private readonly mat: THREE.PointsMaterial;
  private readonly u = {
    sfSpan: { value: new THREE.Vector3(1, 1, 1) },
    sfPhase: { value: new THREE.Vector3() },
    sfFall: { value: 0 },
    sfTime: { value: 0 },
    sfSize: { value: 1 },
    sfPx: { value: 1 },
    sfMaxPx: { value: 24 },
    sfShow: { value: 0 },
    sfSoft: { value: 1 },
    sfNear: { value: 1 },
    sfFar: { value: 1 },
  };
  private readonly showers = new Showers((Date.now() ^ Math.floor(performance.now() * 1000)) >>> 0);
  private count = COUNT.low;
  /** Video kaydı: yağışın gücü (0..1) elle; null takvime göre. */
  force: number | null = null;
  /** Video kaydı: kutunun ölçüsü bu uzaklıktan (m; kamera uzaklığı yerine). */
  distance: number | null = null;
  /** Oyunda mı (ana menüde yağmaz; game.ts her karede koyar). */
  allowed = false;
  /** Yağışın şu anki gücü 0..1 (takvim, ayar ve kış haritası; kamera uzaklığına bağlı değil): hava bununla kapanır. */
  level = 0;
  private readonly prev = new THREE.Vector3();
  private placed = false;
  private fall = 0;
  private time = 0;
  /** Kutunun yüksekliği ve tabanı (m; yumuşak değişir). */
  private height = 0;
  private floor = 0;

  constructor(scene: THREE.Scene) {
    const rnd = prng(0x5a0f1a11);
    const pos = new Float32Array(MAX * 3);
    const ran = new Float32Array(MAX * 4);
    for (let i = 0; i < MAX; i++) {
      pos[i * 3] = rnd();
      pos[i * 3 + 1] = rnd();
      pos[i * 3 + 2] = rnd();
      ran[i * 4] = rnd();
      ran[i * 4 + 1] = rnd();
      ran[i * 4 + 2] = (45 + Math.floor(rnd() * 39)) / 64;
      ran[i * 4 + 3] = i;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('sfRand', new THREE.BufferAttribute(ran, 4));
    g.setDrawRange(0, 0);
    this.mat = new THREE.PointsMaterial({ size: 1, sizeAttenuation: false, transparent: true, depthWrite: false, opacity: 0.9 });
    this.mat.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, this.u);
      shader.vertexShader = shader.vertexShader
        .replace('void main() {', `${VS_HEAD}\nvoid main() {`)
        .replace('#include <begin_vertex>', VS_POS)
        .replace('gl_PointSize = size;', VS_SIZE);
      shader.fragmentShader = shader.fragmentShader
        .replace('void main() {', 'varying float vSfA;\nvoid main() {')
        .replace('#include <alphatest_fragment>', `${FS_SHAPE}\n#include <alphatest_fragment>`);
    };
    this.mat.customProgramCacheKey = () => 'kar-yagisi';
    this.points = new THREE.Points(g, this.mat);
    this.points.frustumCulled = false;
    this.points.visible = false;
    // Yakındaki taneler duman ve yılbaşı patlamalarının önünde, simgelerin (8) arkasında
    this.points.renderOrder = 7;
    this.points.name = 'kar yağışı';
    scene.add(this.points);
  }

  setQuality(q: GraphicsQuality): void {
    this.count = COUNT[q] ?? COUNT.low;
  }

  /** Deneme (?kar): yağış hemen başlar. */
  startNow(): void {
    this.showers.startNow();
  }

  /** Takvim ve yağışın gücü; atmosfer bundan sonra kurulur. on: kış haritası ve ayar açık; recording: video kaydı. */
  tick(simDt: number, on: boolean, recording: boolean): number {
    this.showers.advance(clamp(simDt, 0, 2));
    this.level = this.force ?? (on && this.allowed && !recording ? this.showers.level() : 0);
    return this.level;
  }

  /**
   * Her kare: kutunun yeri, kayma, tanelerin boyu ve rengi. dist: kamera uzaklığı (m), viewH: ekran yüksekliği (CSS px),
   * bufferH: çizim tamponunun yüksekliği (piksel).
   */
  place(cam: THREE.PerspectiveCamera, dist: number, realDt: number, atmo: Atmosphere, viewH: number, bufferH: number): void {
    const d0 = this.distance ?? dist;
    const amount = this.level * (1 - smoothstep(FADE[0], FADE[1], d0)) * (1 - 0.5 * smoothstep(THIN[0], THIN[1], d0));
    const show = amount > 0.002;
    this.points.visible = show;
    if (!show) {
      this.placed = false;
      this.points.geometry.setDrawRange(0, 0);
      return;
    }
    const D = clamp(d0, 40, FADE[1]);
    const dt = clamp(realDt, 0, 0.25);
    // Kutu kameranın önünde. Altı yerde (denizde su yüzünde), tepesi kameranın ve en uzak tanelere dek görülen göğün üstünde.
    // Yere bakarken büyük ve ileride (strateji görünüşü); ufka bakarken yarı boyda ve yakında: alçak bakışta yakındaki taneler
    // sıklaşır (uzaktakiler zaten pusta kaybolur)
    cam.getWorldDirection(_dir);
    const look = 0.5 + 0.5 * smoothstep(0.1, 0.45, -_dir.y);
    const S = SPAN * look * D;
    const far = (AHEAD + SPAN / 2) * look;
    _ctr.copy(cam.position).addScaledVector(_dir, AHEAD * look * D);
    // Taban ve yükseklik yumuşak değişir: uçurum kenarında (Kanyonlar) ya da kamera eğilince yerin üstündeki taneler sıçramasın
    const ease = 1 - Math.exp(-dt / 0.6);
    const ground = Math.max(groundLevel(_ctr.x, _ctr.z), 0);
    this.floor = this.placed ? this.floor + (ground - this.floor) * ease : ground;
    const gy = this.floor;
    const half = (cam.fov * Math.PI) / 360;
    const rise = Math.tan(clamp(half + 0.05 + Math.asin(clamp(_dir.y, -1, 1)), 0, 1.2));
    const top = Math.max(cam.position.y, gy) + 0.08 * D + far * D * rise;
    const want = clamp(top - gy + 0.05 * D, 0.35 * D, S);
    this.height = this.placed ? this.height + (want - this.height) * ease : want;
    const H = this.height;
    _ctr.y = gy - 0.05 * D + H / 2;
    const u = this.u;
    const ph = u.sfPhase.value;
    if (this.placed) {
      this.prev.sub(_ctr);
      ph.x += this.prev.x / S;
      ph.y += this.prev.y / H;
      ph.z += this.prev.z / S;
    }
    this.prev.copy(_ctr);
    this.placed = true;
    const wl = Math.hypot(WIND.x, WIND.z) || 1;
    ph.x += (WIND.x / wl) * FALL * DRIFT * dt;
    ph.z += (WIND.z / wl) * FALL * DRIFT * dt;
    ph.set(ph.x - Math.floor(ph.x), ph.y - Math.floor(ph.y), ph.z - Math.floor(ph.z));
    // Düşüş kutunun yüksekliği biriminde: dünyada hızı yatay kenarla orantılı kalsın
    this.fall = (this.fall + (FALL * S * dt) / H) % 64;
    this.time = (this.time + dt) % 6283.185;
    this.points.position.copy(_ctr);

    // Görüşün yüksekliği 1 m uzakta (m); ekran pikseli = boy / uzaklık / bu × ekran yüksekliği
    const view1 = Math.tan(half) * 2;
    const ratio = bufferH / Math.max(1, viewH);
    u.sfSpan.value.set(S, H, S);
    u.sfFall.value = this.fall;
    u.sfTime.value = this.time;
    // Yoğun yağışta taneler biraz iri (kar tutamları)
    u.sfSize.value = (FLAKE_PX * D * view1) / Math.max(1, viewH) * (0.85 + 0.3 * amount);
    u.sfPx.value = bufferH / view1;
    u.sfMaxPx.value = FLAKE_MAX * ratio;
    // Yakındaki taneler söner (yere bakarken kameranın önünde iri lekeler olmasın); ufka bakarken daha yakına dek görünür
    u.sfNear.value = 0.16 * D * (1.7 * look - 0.7);
    u.sfFar.value = far * D;
    const n = this.count;
    u.sfShow.value = amount * n;
    u.sfSoft.value = 0.08 * n;
    this.points.geometry.setDrawRange(0, Math.min(n, Math.ceil(amount * n) + 1));

    // Renk: her yandan aydınlanan beyaz tane (güneş ya da ay, gök ve kardan yansıyan ışık); yerdeki kar kadar parlak. Kar
    // tanesi ışığı dağıtır: güneşin sarısı yarı yarıya griye döner
    const sunUp = 0.35 + 0.65 * Math.max(atmo.lightDir.y, 0);
    _c.copy(atmo.sun.color).multiplyScalar(atmo.sun.intensity * (0.5 + 0.4 * sunUp))
      .add(_d.copy(atmo.hemi.color).multiplyScalar(atmo.hemi.intensity))
      .add(_d.copy(atmo.hemi.groundColor).multiplyScalar(atmo.hemi.intensity * 0.35))
      .multiplyScalar(0.95 / Math.PI);
    const lum = _c.r * 0.3 + _c.g * 0.59 + _c.b * 0.11;
    _c.lerp(_d.setRGB(lum * 0.97, lum, lum * 1.05), 0.5);
    this.mat.color.copy(_c);
  }
}
