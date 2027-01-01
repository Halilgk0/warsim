// Baca dumanı (2026-12-27, kullanıcı: "haritaya biraz daha iyi ambiyans"): oturulan evlerin, çiftliklerin, köylerin, üssün
// koğuş ve barakalarının, madenin ve fabrikanın bacalarından ince, soluk, yavaş duman. Yalnız görüntü; hasar dumanıyla (koyu,
// kalın, hızlı: effects.ts buildingSmoke) karışmaz.
//
// - Baca ağızlarının yeri yapıların kendi ağlarından okunur (ArchBatch parça bilgisi, userData.parts): baca külahının, soba
//   borusunun ve fabrika bacasının ağız halkasının boyu kendine özgü. Yeni bir ev modeli `chimney` ile baca koyunca kendiliğinden
//   tüter; eğimde kayan bacanın (ground.ts) dumanı da onunla kayar.
// - Duman köşe gölgelendiricisinde saatten hesaplanır (yükselir, rüzgârla yatar, açılır, söner): kare başına işlemci işi yok.
//   İşlemci yalnız kamera yer değiştirince hangi bacaların tüteceğini seçer. Hepsi tek çizim çağrısı.
// - Kışın evlerin çoğu, yazın azı (sabah ve akşam) tüter; fabrika ve maden hep. Yıkık, ağır hasarlı ve inşaattaki yapı tütmez.

import * as THREE from 'three';
import { isMine, type Structure } from '../sim/structures/structure';
import { mulberry32, smoothstep } from '../core/math';
import { SURF } from './arch';
import { WIND, linkAtmosphere } from './atmosphere';
import { puffQuad, puffTexture } from './effects';

/** Baca türleri: ev bacası, soba borusu, kazan dairesi (üs, maden), fabrika. */
const HOUSE = 0;
const PIPE = 1;
const BOILER = 2;
const PLANT = 3;

/**
 * Türün dumanı: topağın ağızdaki ve sondaki yarıçapı (m), yükselişi (m), ömrü (sn), rüzgârın payı (alçakta zayıf), koyuluğu,
 * topak sayısı (Yüksek), rengi (doğrusal). Renk tam beyaz değil: karın üstünde de seçilsin.
 */
const KINDS = [
  { r0: 0.42, r1: 3.2, rise: 12, life: 13, wind: 0.4, alpha: 0.78, n: 11, col: [0.4, 0.43, 0.48] },
  { r0: 0.26, r1: 2, rise: 7.5, life: 9, wind: 0.34, alpha: 0.62, n: 8, col: [0.4, 0.42, 0.45] },
  { r0: 1.5, r1: 10, rise: 30, life: 22, wind: 0.65, alpha: 0.62, n: 14, col: [0.41, 0.41, 0.42] },
  { r0: 3.1, r1: 23, rise: 58, life: 38, wind: 0.85, alpha: 0.66, n: 22, col: [0.39, 0.385, 0.38] },
] as const;

/** Kaliteye göre: en çok ev bacası, topak çarpanı, ev dumanının görüldüğü uzaklık (m; büyük bacalar BIG katı). */
const LEVELS = [
  { n: 10, k: 0.5, far: 650 },
  { n: 36, k: 0.75, far: 1300 },
  { n: 90, k: 1, far: 2200 },
];
const BIG = 3.2;
/** Örnek sınırı: Yüksek'te 90 ev bacası + birkaç fabrika. */
const CAP = 1100;
/** Bir ev bacasının yarısının tüttüğü sınırın yumuşaklığı (bacalar saat ilerledikçe tek tek yanar ve söner). */
const SOFT = 0.05;

interface Stack {
  x: number;
  y: number;
  z: number;
  kind: number;
  /** Bacanın sabit sayısı (0..1; yerinden): tütüp tütmediği, evresi, boyu. */
  seed: number;
  /** Kameraya uzaklık (son seçimde). */
  d: number;
  k: number;
}

/** Ağdaki baca ağızları (ağın yerel ekseninde): x, y, z, tür. */
const cache = new WeakMap<THREE.BufferGeometry, { ver: number; list: number[] }>();
const NONE: number[] = [];

/** Parça bir baca ağzı mı: türü, değilse -1. dx, dy, dz parçanın boyu, y0 altı (yapının tabanından). */
function mouthOf(surf: number, dx: number, dy: number, dz: number, y0: number): number {
  const near = (v: number, a: number, b: number) => v > a && v < b;
  if (surf === SURF.plain) {
    // Pişmiş toprak külah (cityModels.ts chimney); madenin yüksek bacasının ağzı
    if (near(dy, 0.49, 0.51) && near(dx, 0.29, 0.35) && near(dz, 0.29, 0.35) && y0 > 2.5) return HOUSE;
    if (near(dy, 1.19, 1.21) && near(dx, 2.7, 2.95) && near(dz, 2.7, 2.95) && y0 > 25) return BOILER;
  } else if (surf === SURF.metal) {
    // Barakanın soba borusu; kampın kazan dairesi; fabrika bacaları (structures.ts)
    if (near(dy, 0.19, 0.21) && near(dx, 0.35, 0.41) && near(dz, 0.35, 0.41) && near(y0, 5.4, 5.8)) return PIPE;
    if (near(dy, 1.19, 1.21) && near(dx, 3.3, 3.65) && near(dz, 3.3, 3.65) && y0 > 20) return BOILER;
    if (near(dy, 1.55, 1.65) && near(dx, 5.5, 8) && near(dz, 5.5, 8) && y0 > 40) return PLANT;
  } else if (surf === SURF.brick) {
    // Nissen yatakhanesinin alın duvarına gömülü bacası (yerden başlar)
    if (near(dy, 4.55, 4.65) && near(dx, 0.68, 0.72) && near(dz, 0.68, 0.72)) return HOUSE;
  }
  return -1;
}

function mouths(mesh: THREE.Mesh): number[] {
  const meta = mesh.userData.parts as Float32Array | undefined;
  const surfs = mesh.userData.surfs as Uint8Array | undefined;
  if (!meta || !surfs) return NONE;
  const pos = mesh.geometry.getAttribute('position') as THREE.BufferAttribute;
  const had = cache.get(mesh.geometry);
  if (had && had.ver === pos.version) return had.list;
  const list: number[] = [];
  const arr = pos.array;
  let v = 0;
  for (let p = 0; p < surfs.length; p++) {
    const k = p * 7;
    const n = meta[k];
    const kind = mouthOf(surfs[p], meta[k + 4] - meta[k + 1], meta[k + 5] - meta[k + 2], meta[k + 6] - meta[k + 3], meta[k + 2]);
    if (kind >= 0) {
      // Üst yüz köşelerden: eğimli arazide baca gövdesiyle kaymış olabilir (parça bilgisi ilk yerini taşır)
      let top = -Infinity;
      for (let i = v; i < v + n; i++) top = Math.max(top, arr[i * 3 + 1]);
      list.push((meta[k + 1] + meta[k + 4]) / 2, top, (meta[k + 3] + meta[k + 6]) / 2, kind);
    }
    v += n;
  }
  cache.set(mesh.geometry, { ver: pos.version, list });
  return list;
}

/** Yerden sabit sayı (0..1): aynı baca her açılışta aynı davranır. */
function seedAt(x: number, z: number): number {
  return mulberry32((Math.round(x * 4) * 73856093) ^ (Math.round(z * 4) * 19349663))();
}

/** Evlerin tüten payı: kışın çoğu; yazın sabah kahvaltısı ve akşam yemeği, gece ocaklar söner. */
function hearthLevel(hour: number, winter: boolean): number {
  const bump = (a: number, b: number, soft: number) => smoothstep(a - soft, a, hour) * (1 - smoothstep(b, b + soft, hour));
  const morning = bump(6, 8.3, 0.8);
  const evening = bump(17.2, 21, 1);
  const night = Math.max(1 - smoothstep(4, 5.5, hour), smoothstep(22, 23.5, hour));
  return winter ? 0.72 + 0.22 * Math.max(morning, evening) - 0.22 * night : 0.1 + 0.34 * Math.max(morning, evening) + 0.06 * bump(11.5, 13, 0.6) - 0.06 * night;
}

const VS_PARS = /* glsl */ `
  attribute vec4 hSrc;
  attribute vec4 hShape;
  attribute vec4 hRnd;
  attribute vec4 hCol;
  uniform float hTime;
  uniform vec2 hWind;
  uniform float hPx;
  varying vec4 vHC;
`;

const _frustum = new THREE.Frustum();
const _m = new THREE.Matrix4();
const _v = new THREE.Vector3();
const _ball = new THREE.Sphere();

/** Yapı görünümünün bu dosyaya gereken yanı (structures.ts StructureView). */
interface View {
  readonly s: Structure;
  readonly group: THREE.Group;
}

export class Hearth {
  readonly mesh: THREE.Mesh;
  private readonly geo: THREE.InstancedBufferGeometry;
  /** Baca ağzı (dünya) ve evre; yarıçaplar, yükseliş, ömür; tohum, doku hücresi, rüzgâr payı, söndüğü uzaklık; renk ve koyuluk. */
  private readonly src: THREE.InstancedBufferAttribute;
  private readonly shape: THREE.InstancedBufferAttribute;
  private readonly rnd: THREE.InstancedBufferAttribute;
  private readonly col: THREE.InstancedBufferAttribute;
  private readonly u = {
    hTime: { value: 0 },
    hWind: { value: new THREE.Vector2(WIND.x, WIND.z) },
    hPx: { value: 0.001 },
  };
  private level = LEVELS[2];
  private readonly selCam = new THREE.Vector3(0, -1e9, 0);
  private readonly selDir = new THREE.Vector3();
  private selAt = -1e9;
  private stacks: Stack[] = [];

  constructor(scene: THREE.Scene) {
    const quad = puffQuad();
    this.geo = new THREE.InstancedBufferGeometry();
    this.geo.index = quad.index;
    for (const k of ['position', 'normal', 'uv']) this.geo.setAttribute(k, quad.getAttribute(k));
    const attr = (name: string): THREE.InstancedBufferAttribute => {
      const a = new THREE.InstancedBufferAttribute(new Float32Array(CAP * 4), 4).setUsage(THREE.DynamicDrawUsage);
      this.geo.setAttribute(name, a);
      return a;
    };
    this.src = attr('hSrc');
    this.shape = attr('hShape');
    this.rnd = attr('hRnd');
    this.col = attr('hCol');
    this.geo.instanceCount = 0;
    const mat = new THREE.MeshLambertMaterial({ map: puffTexture(), transparent: true, depthWrite: false });
    mat.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      Object.assign(shader.uniforms, this.u);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\n${VS_PARS}`)
        .replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = vMapUv * 0.5 + vec2( mod( hRnd.y, 2.0 ), floor( hRnd.y * 0.5 ) ) * 0.5;')
        .replace('#include <defaultnormal_vertex>', /* glsl */ `
          // Topağın yaşı (0 ağızda .. 1 sönerken) ve bacadan çıktığı an: aynı anda çıkan topaklar aynı yoldan gider, duman kıvrılır
          float hLife = hShape.w;
          float hU = fract( hTime / hLife + hSrc.w );
          float hBorn = hTime - hU * hLife;
          float hS = hRnd.x * 41.0;
          // Ağızda yavaş (topaklar sık: ince bir tel), yükseldikçe rüzgâra girip hızlanır
          float hA = hU * ( 0.5 + 0.5 * hU );
          float hDrift = hLife * hRnd.z * hA * ( 0.45 + 0.55 * hA );
          float hUp = 1.0 - exp( -2.3 * hA );
          float hSway = 0.6 * sin( hBorn * 0.8 + hS ) + 0.7 * sin( hBorn * 0.31 + hS * 1.7 );
          vec2 hN = normalize( vec2( -hWind.y, hWind.x ) );
          vec3 hOff = vec3(
            hWind.x * hDrift + hN.x * hSway * hA * hShape.y,
            hShape.z * hUp * ( 1.1 + 0.12 * sin( hBorn * 0.47 + hS * 2.3 ) ),
            hWind.y * hDrift + hN.y * hSway * hA * hShape.y );
          // Doğrultu (yolun türevi): ağızda uzun, ince topak dumanı tek bir tel gibi gösterir
          vec3 hDir = vec3( hWind.x * hLife * hRnd.z * ( 0.45 + 1.1 * hA ), hShape.z * 2.5 * exp( -2.3 * hA ), hWind.y * hLife * hRnd.z * ( 0.45 + 1.1 * hA ) );
          vec2 hD = ( mat3( viewMatrix ) * normalize( hDir ) ).xy;
          float hL = length( hD );
          float hAng = ( hL > 1e-3 ? atan( hD.y, hD.x ) : 0.0 ) + 0.35 * sin( hS + hRnd.y * 3.0 ) * hA;
          float hLong = 1.0 + 1.5 * hL * ( 1.0 - smoothstep( 0.0, 0.55, hA ) );
          mat2 hR = mat2( cos( hAng ), sin( hAng ), - sin( hAng ), cos( hAng ) );
          vec3 transformedNormal = vec3( hR * objectNormal.xy, objectNormal.z );`)
        .replace('#include <project_vertex>', /* glsl */ `
          vec4 mvPosition = vec4( mat3( viewMatrix ) * ( ( hSrc.xyz - cameraPosition ) + hOff ), 1.0 );
          float hDist = length( mvPosition.xyz );
          // Uzakta bir pikselden ince kalmasın: biraz irileşir, o oranda soluklaşır
          float hSize = mix( hShape.x, hShape.y, pow( hA, 0.75 ) );
          float hBig = max( hSize, hDist * hPx * 1.1 );
          mvPosition.xy += hR * ( position.xy * vec2( hLong, 1.0 ) ) * hBig;
          gl_Position = projectionMatrix * mvPosition;
          float hF = smoothstep( 0.0, 0.07, hU ) * pow( 1.0 - hU, 1.25 ) * hSize / hBig;
          hF *= ( 1.0 - smoothstep( hRnd.w * 0.7, hRnd.w, hDist ) ) * smoothstep( hSize * 0.6, hSize * 2.5, hDist );
          vHC = vec4( hCol.rgb, hCol.a * hF );
          if ( vHC.a < 0.004 ) gl_Position = vec4( 0.0, 0.0, 2.0, 1.0 );`);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec4 vHC;')
        .replace('#include <map_fragment>', /* glsl */ `#include <map_fragment>
          diffuseColor.rgb = vHC.rgb * mix( 1.0, sampledDiffuseColor.r, 0.6 );
          diffuseColor.a *= vHC.a;
          if ( diffuseColor.a < 0.004 ) discard;`)
        // Gök ışığı ince dumanın içinden geçer (effects.ts ile aynı kat); güneş topağın yalnız bir yüzünü değil bütününü aydınlatır
        .replace('#include <aomap_fragment>', /* glsl */ `
          #if NUM_DIR_LIGHTS > 0
            reflectedLight.directDiffuse = mix( directionalLights[ 0 ].color * diffuseColor.rgb * ( RECIPROCAL_PI * 0.62 ), reflectedLight.directDiffuse, 0.45 );
          #endif
          reflectedLight.indirectDiffuse *= 2.2;
          #include <aomap_fragment>`);
    };
    mat.customProgramCacheKey = () => 'hearth3';
    this.mesh = new THREE.Mesh(this.geo, mat);
    this.mesh.frustumCulled = false;
    // Bulut ve çatışma dumanının altında (effects.ts 3)
    this.mesh.renderOrder = 2.8;
    this.mesh.visible = false;
    scene.add(this.mesh);
  }

  /** Kalite (QUALITY.life): 0 yakında birkaç baca, 1, 2 uzağa ve çok baca. */
  setQuality(life: number): void {
    this.level = LEVELS[life] ?? LEVELS[2];
    this.selAt = -1e9;
  }

  /**
   * Her kare. t: görüntünün saati (sn; oyun durunca durur), px: 1 m uzakta bir pikselin boyu. views: kurulmuş yapı görünümleri,
   * roots: çiftlik ve köy modelleri. on: efektler açık.
   */
  update(t: number, camera: THREE.PerspectiveCamera, px: number, hour: number, winter: boolean, views: Iterable<View>, roots: readonly THREE.Object3D[], on: boolean): void {
    const far = this.level.far * BIG;
    if (!on || camera.position.y > far + 2500) {
      this.mesh.visible = false;
      this.selAt = -1e9;
      return;
    }
    this.u.hTime.value = t;
    this.u.hPx.value = px;
    camera.getWorldDirection(_v);
    const moved = this.selCam.distanceTo(camera.position) > 12 + this.selCam.y * 0.03 || _v.dot(this.selDir) < 0.9985;
    const now = performance.now() / 1000;
    // Kamera dönerken ya da kayarken saniyede en çok sekiz, dururken bir seçim (saat ilerler, yapılar yanar ve yıkılır)
    if (now - this.selAt > (moved ? 0.12 : 1)) {
      this.selAt = now;
      this.selCam.copy(camera.position);
      this.selDir.copy(_v);
      this.select(camera, hour, winter, views, roots);
    }
    this.mesh.visible = this.geo.instanceCount > 0;
  }

  /** Tütecek bacalar: görüşteki (ve hemen dışındaki) en yakınlar. */
  private select(camera: THREE.PerspectiveCamera, hour: number, winter: boolean, views: Iterable<View>, roots: readonly THREE.Object3D[]): void {
    camera.updateMatrixWorld();
    _frustum.setFromProjectionMatrix(_m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    const L = this.level;
    const cam = camera.position;
    const homes = hearthLevel(hour, winter);
    const out: Stack[] = (this.stacks = []);
    const seen = (o: THREE.Object3D, r: number, far: number): boolean => {
      _ball.center.setFromMatrixPosition(o.matrixWorld);
      _ball.radius = r + 60;
      return _ball.center.distanceTo(cam) < far + r && _frustum.intersectsSphere(_ball);
    };
    const add = (o: THREE.Object3D, k: number): void => {
      const mesh = o as THREE.Mesh;
      if (!mesh.isMesh || !mesh.userData.parts) return;
      const list = mouths(mesh);
      const e = mesh.matrixWorld.elements;
      for (let i = 0; i < list.length; i += 4) {
        const x = e[0] * list[i] + e[4] * list[i + 1] + e[8] * list[i + 2] + e[12];
        const y = e[1] * list[i] + e[5] * list[i + 1] + e[9] * list[i + 2] + e[13];
        const z = e[2] * list[i] + e[6] * list[i + 1] + e[10] * list[i + 2] + e[14];
        const kind = list[i + 3];
        const d = Math.hypot(x - cam.x, y - cam.y, z - cam.z);
        if (d > (kind >= BOILER ? L.far * BIG : L.far)) continue;
        const seed = seedAt(x, z);
        // Kazan daireleri kışın hep, yazın yarı güçte; evler saate göre tek tek
        const burn = kind === PLANT ? 1 : kind === BOILER ? (winter ? 1 : 0.7) : smoothstep(seed - SOFT, seed + SOFT, homes);
        if (burn * k > 0.02) out.push({ x, y, z, kind, seed: (seed * 97.31) % 1, d, k: burn * k });
      }
    };
    for (const v of views) {
      const s = v.s;
      const big = s.kind === 'factory' || s.kind === 'airbase' || isMine(s.kind);
      if (s.hp <= 0 || s.build < 1 || !seen(v.group, s.kind === 'airbase' ? 1500 : s.def.radius, big ? L.far * BIG : L.far)) continue;
      // Ağır hasarda ocak söner (yapı zaten kendi dumanıyla tüter)
      const k = smoothstep(0.35, 0.6, s.hp / s.maxHp);
      if (k <= 0) continue;
      for (const o of v.group.children) {
        add(o, k);
        // Barakalar kendi yığınında (structures.ts modelCode; Blender modeli gelince gizli ama yeri aynı)
        if ((o as THREE.Group).isGroup) for (const c of o.children) if (c.userData.parts) add(c, k);
      }
    }
    for (const g of roots) {
      if (!g.visible || !seen(g, 120, L.far)) continue;
      for (const o of g.children) {
        // Yıkık evin ve terk edilmiş madenin parçaları hasarlı malzemede (decor.ts ruinMat): orada kimse oturmuyor
        const own = ((o as THREE.Mesh).material as THREE.Material | undefined)?.userData?.arch as { archDamage: { value: number } } | undefined;
        if (own && own.archDamage.value > 0) continue;
        add(o, 1);
      }
    }
    out.sort((a, b) => a.d - b.d);
    // Ev bacaları sayıyla sınırlı: sınırın dışında kalan en yakın bacanın uzaklığında sönerler (seçim değişince belirip kaybolmasın)
    let n = 0;
    let edge: number = L.far;
    for (const c of out) {
      if (c.kind >= BOILER) continue;
      if (n === L.n) {
        edge = c.d;
        break;
      }
      n++;
    }
    // Dumanın açıklığı, arkasındakinden ayrılsın diye: karın üstünde hep koyuca, yazın soluk (karanlıkta daha soluk); yüksek
    // bacaların arkası karanlıkta koyu gök ve uzak arazi
    const dark = 1 - smoothstep(5.2, 7, hour) * (1 - smoothstep(17.3, 18.8, hour));
    this.write(edge, winter ? 1 - 0.15 * dark : 1.45 + 0.3 * dark, winter ? 1 + 0.6 * dark : 1.45 + 0.3 * dark);
  }

  private write(edge: number, pale: number, paleBig: number): void {
    const src = this.src.array as Float32Array;
    const shape = this.shape.array as Float32Array;
    const rnd = this.rnd.array as Float32Array;
    const col = this.col.array as Float32Array;
    let w = 0;
    for (const c of this.stacks) {
      const K = KINDS[c.kind];
      const far = c.kind >= BOILER ? this.level.far * BIG : edge;
      if (c.d > far) continue;
      const n = Math.max(3, Math.round(K.n * this.level.k));
      if (w + n > CAP) break;
      // Az topakta her biri daha koyu ve uzun: duman kopuk görünmesin
      const fill = Math.pow(K.n / n, 0.7);
      const s = c.seed;
      const tone = c.kind >= BOILER ? paleBig : pale;
      const vary = 0.8 + 0.45 * ((s * 13.7) % 1);
      for (let i = 0; i < n; i++, w++) {
        const o = w * 4;
        src[o] = c.x;
        src[o + 1] = c.y;
        src[o + 2] = c.z;
        src[o + 3] = i / n + s;
        shape[o] = K.r0 * (0.9 + 0.2 * fill);
        shape[o + 1] = K.r1 * vary * (0.85 + 0.15 * fill);
        shape[o + 2] = K.rise * (0.75 + 0.5 * ((s * 7.3) % 1));
        shape[o + 3] = K.life * (0.85 + 0.35 * ((s * 5.9) % 1));
        rnd[o] = s;
        rnd[o + 1] = i % 3;
        rnd[o + 2] = K.wind * (0.85 + 0.3 * ((s * 3.1) % 1));
        rnd[o + 3] = far;
        col[o] = K.col[0] * tone;
        col[o + 1] = K.col[1] * tone;
        col[o + 2] = K.col[2] * tone;
        col[o + 3] = Math.min(0.9, K.alpha * fill * c.k * (0.75 + 0.5 * ((s * 11.9) % 1)));
      }
    }
    this.geo.instanceCount = w;
    if (!w) return;
    for (const a of [this.src, this.shape, this.rnd, this.col]) {
      a.clearUpdateRanges();
      a.addUpdateRange(0, w * 4);
      a.needsUpdate = true;
    }
  }
}
