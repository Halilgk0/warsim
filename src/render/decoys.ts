// Flare ve chaff'ın görünüşü (2026-12-26; kural sim/decoys.ts).
//
//  - Flare: gözü alan beyaz çekirdek, hava akımıyla geriye uzanan yırtık alev, ışın ışın parıltı; damlayan kıvılcımlar; arkasında kalın beyaz
//    duman (füzenin duman şeridi, SmokeRibbons). Hızlıyken duman seyrek, yavaşladıkça kalındır; gece alevin yanındaki duman ışıkla dolar.
//    Yanı başındaki uçağın karnını aydınlatır (skin.ts skinFlash).
//  - Chaff: savrulup güneşte teker teker parıldayan ince lifler ve soluk gümüşi pus. Bütün bulutlar tek çizim; yerleri ekran kartında
//    hesaplanır (işlemciye yük yok).
//  - Öndeki bulut perdeler (veil). Uzaktan flare en az birkaç piksel: gece kilometrelerce öteden seçilir.

import * as THREE from 'three';
import { CHAFF_LIFE, FLARE_LIFE, type Decoy } from '../sim/decoys';
import type { Atmosphere } from './atmosphere';
import { glowTwin, glowTwinMaterial } from './bloom';
import { SmokeRibbons } from './missiles';
import { NOISE3, noiseU } from './noiseTex';
import { skinFlash } from './skin';

/** Aynı anda en çok yanan flare, chaff bulutu ve bulut başına lif. */
const FLARES = 24;
const CLOUDS = 14;
const FIBRES = 240;

const _p = new THREE.Vector3();
const _v = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _m = new THREE.Matrix4();
const _s = new THREE.Vector3();
const _col = new THREE.Color();

type Shader = { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string };

/**
 * Yanan flare'ler: kameraya dönük kareler. Alev ve çekirdek kendi derinliğinde; hale ve ışınlar ayrı karede, öne alınmış derinlikte (göz
 * kamaşması önündeki gövdeyi de örter; tek karede gövde haleyi bir çizgide kesiyordu). twin: parlama ışığı ikizi.
 */
class FlareLights {
  readonly mesh: THREE.InstancedMesh;
  readonly twin: THREE.InstancedMesh;
  private readonly a: THREE.InstancedBufferAttribute;
  private readonly b: THREE.InstancedBufferAttribute;
  private readonly u = { uT: { value: 0 } };
  private n = 0;

  constructor() {
    const geo = new THREE.PlaneGeometry(2, 2);
    // flA: parlaklık, çekirdeğin payı (karenin yarısına göre), alevin boyu (aynı ölçüde), hale payı; flB: ekranda alevin yönü, tohum, öne
    // alınma (m; sıfırdan büyükse yalnız hale çizilir)
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(FLARES * 8), 4).setUsage(THREE.DynamicDrawUsage);
    this.b = new THREE.InstancedBufferAttribute(new Float32Array(FLARES * 8), 4).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('flA', this.a);
    geo.setAttribute('flB', this.b);
    const patch = (twin: boolean) => (s: Shader) => {
      Object.assign(s.uniforms, this.u, noiseU);
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 flA;\nattribute vec4 flB;\nvarying vec4 vA;\nvarying vec4 vB;\nvarying vec2 vAt;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvA = flA;\nvB = flB;\nvAt = position.xy;')
        // Derinliği flB.w metre öne al (24 bitlik ekran kartında derinlik düz, telefonda logaritmik)
        .replace('#include <logdepthbuf_vertex>', /* glsl */ `#include <logdepthbuf_vertex>
          #ifdef USE_LOGDEPTHBUF
            vFragDepth = max( 1.0, vFragDepth - flB.w );
          #else
            if ( flB.w > 0.0 ) {
              float fd = max( gl_Position.w - flB.w, 1.0 );
              gl_Position.z = max( projectionMatrix[ 3 ][ 2 ] / fd - projectionMatrix[ 2 ][ 2 ], - 0.999 ) * gl_Position.w;
            }
          #endif`);
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', `#include <common>\n${NOISE3}\nuniform float uT;\nvarying vec4 vA;\nvarying vec4 vB;\nvarying vec2 vAt;\nfloat cov = 0.0;`)
        .replace('#include <color_fragment>', /* glsl */ `
          float r = length( vAt );
          if ( r >= 1.0 ) discard;
          vec3 c = vec3( 0.0 );
          if ( vB.w > 0.0 ) {
            // Çekirdeğin çevresindeki ışık; kenarında iz bırakmadan söner. Göz kamaştıran ışınlar ince, düzensiz ve sönük, boyları titrer
            float halo = exp( - r * r * 5.5 ) * ( 1.0 - r );
            float an = atan( vAt.y, vAt.x );
            float ray = pow( abs( cos( an * 2.0 + vB.z ) ), 130.0 ) + 0.6 * pow( abs( cos( an * 3.0 + vB.z * 1.7 ) ), 200.0 ) + 0.4 * pow( abs( cos( an * 5.0 - vB.z ) ), 240.0 );
            ray *= exp( - r * 5.0 ) * ( 1.0 - r ) * smoothstep( 0.0, vA.y * 1.6, r ) * ( 0.3 + 1.1 * aNoise( vec3( an * 1.6, vB.z, uT * 9.0 ) ) );
            c = vec3( 1.0, 0.68, 0.38 ) * vA.w * ( halo * 0.3 + ray * 0.42 );
          } else {
            // Alev: çekirdekten geriye incelir; kenarını akan gürültü yırtar
            float al = dot( vAt, vB.xy );
            float sd = dot( vAt, vec2( - vB.y, vB.x ) );
            float k = clamp( al / max( vA.z, 1e-4 ), 0.0, 1.0 );
            vec3 q = vec3( ( al / vA.y - uT * 26.0 ) * 0.45, sd / vA.y * 0.8, vB.z + uT * 2.0 );
            float n = aNoise( q ) - 0.5;
            float w = vA.y * ( 1.0 - 0.72 * k );
            float d = length( vec2( al - k * vA.z, sd + n * k * vA.y * 1.4 ) ) / w + n * 0.7 * k;
            float body = 1.0 - smoothstep( 0.45, 1.0, d );
            float core = 1.0 - smoothstep( 0.2, 0.75, r / vA.y );
            c = mix( vec3( 1.0, 0.56, 0.2 ), vec3( 1.0, 0.93, 0.78 ), clamp( body * 1.3 - 0.75 * k, 0.0, 1.0 ) ) * body * ( 1.7 - 0.9 * k );
            c += vec3( 1.0, 0.98, 0.94 ) * core * 2.4;
            float cor = exp( - r * r / ( vA.y * vA.y * 3.6 ) ) * ( 1.0 - r * r );
            c += vec3( 1.0, 0.8, 0.52 ) * cor * ${twin ? '( 0.08 + 0.27 * vA.w )' : '( 0.06 + 0.64 * vA.w )'};
            cov = clamp( max( body * 0.92, core ), 0.0, 1.0 ) * min( vA.x, 1.0 );
          }
          diffuseColor = vec4( c * vA.x, 1.0 );`);
      // Parlama ışığı yalnız alevden: haleyi zaten kendisi yapar
      if (twin) s.fragmentShader = s.fragmentShader.replace('if ( r >= 1.0 ) discard;', 'if ( r >= 1.0 || vB.w > 0.0 ) discard;');
      // Alev arkasını örter (gündüz göğünde kenarı turuncu kalır), hale ışık gibi eklenir
      if (!twin) s.fragmentShader = s.fragmentShader.replace('#include <premultiplied_alpha_fragment>', 'gl_FragColor.a = cov;');
    };
    // Resmin saydamlık kanalına dokunmaz: parlama ışığı onu kullanır
    const mat = new THREE.MeshBasicMaterial({
      transparent: true, depthWrite: false, premultipliedAlpha: true, fog: false, toneMapped: false,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    });
    mat.onBeforeCompile = patch(false);
    mat.customProgramCacheKey = () => 'flare';
    this.mesh = new THREE.InstancedMesh(geo, mat, FLARES * 2);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.count = 0;
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 4.5;
    this.twin = glowTwin(this.mesh, glowTwinMaterial({ fog: false }, patch(true), 'flare'));
  }

  begin(time: number): void {
    this.n = 0;
    this.u.uT.value = time % 97;
  }

  /** size: halenin yarıçapı (m); core, tail: çekirdek ve alev boyu (m); dx, dy: alevin ekrandaki yönü; front: halenin öne alınması (m). */
  add(p: THREE.Vector3, cam: THREE.Camera, size: number, bright: number, core: number, tail: number, halo: number, dx: number, dy: number, seed: number, front: number): void {
    if (this.n >= FLARES * 2) return;
    const near = Math.max(core * 4.5, tail + core);
    for (const [r, f] of [[near, 0], [size, front]] as const) {
      _m.compose(p, cam.quaternion, _s.setScalar(r));
      this.mesh.setMatrixAt(this.n, _m);
      this.a.setXYZW(this.n, bright, core / r, tail / r, halo);
      this.b.setXYZW(this.n, dx, dy, seed, f);
      this.n++;
    }
  }

  end(bloom: boolean): void {
    this.mesh.count = this.twin.count = this.n;
    this.twin.visible = bloom && this.n > 0;
    if (!this.n) return;
    this.mesh.instanceMatrix.needsUpdate = this.a.needsUpdate = this.b.needsUpdate = true;
  }
}

/** Chaff bulutları: lifler tek nokta kümesi, yerleri ve parıltıları gölgelendiricide. */
class ChaffClouds {
  readonly points: THREE.Points;
  private readonly geo = new THREE.BufferGeometry();
  private readonly u = {
    // xyz merkez, w yaş (s; −1 boş); xyz atıldığı andaki yön, w görünme payı
    uC: { value: Array.from({ length: CLOUDS }, () => new THREE.Vector4(0, 0, 0, -1)) },
    uV: { value: Array.from({ length: CLOUDS }, () => new THREE.Vector4(0, 0, 1, 0)) },
    uSunC: { value: new THREE.Color() },
    uSkyC: { value: new THREE.Color() },
    uPx: { value: new THREE.Vector4() },
  };

  constructor() {
    const N = FIBRES * CLOUDS;
    const pos = new Float32Array(N * 3);
    const fib = new Float32Array(N * 2);
    // Lif lif sıralı (bulut bulut değil): kalite düşünce her buluttan az lif çizilir
    for (let f = 0; f < FIBRES; f++) for (let c = 0; c < CLOUDS; c++) {
      const i = f * CLOUDS + c;
      let x = 0, y = 0, z = 0, l = 2;
      while (l > 1) {
        x = Math.random() * 2 - 1; y = Math.random() * 2 - 1; z = Math.random() * 2 - 1;
        l = Math.hypot(x, y, z);
      }
      // Ortası sık
      const k = 0.35 + 0.65 * l;
      pos.set([x * k, y * k, z * k], i * 3);
      fib.set([Math.random(), c], i * 2);
    }
    this.geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.geo.setAttribute('fib', new THREE.BufferAttribute(fib, 2));
    const mat = new THREE.PointsMaterial({ transparent: true, depthWrite: false, sizeAttenuation: false, fog: false, toneMapped: false });
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.u);
      s.vertexShader = s.vertexShader
        .replace('#include <common>', `#include <common>
          attribute vec2 fib;
          uniform vec4 uC[ ${CLOUDS} ];
          uniform vec4 uV[ ${CLOUDS} ];
          uniform vec4 uPx;
          varying vec2 vFib;`)
        .replace('#include <begin_vertex>', /* glsl */ `
          int ci = int( fib.y + 0.5 );
          vec4 C = uC[ ci ];
          vec4 V = uV[ ci ];
          float age = max( C.w, 0.0 );
          float w = fib.x;
          // Demet açılır: önce uçuş yönünde uzar (lifler ayrı ayrı durur), sonra girdaplarda ağır ağır yayılır
          float wide = 0.25 + 2.3 * ( 1.0 - exp( - age * 3.2 ) ) + 0.5 * age;
          float len = 19.0 * ( 1.0 - exp( - age * 6.0 ) ) + 0.7 * age;
          vec3 transformed = C.xyz + position * wide + V.xyz * ( w - 0.62 ) * len;
          transformed += 0.28 * wide * sin( vec3( 1.7, 2.3, 1.9 ) * ( w * 21.0 + position.zxy * 3.0 ) + age * vec3( 0.9, 0.7, 1.1 ) );
          // Lif takla atar: yüzü güneşi yakaladığı an çakar
          float spin = mix( 4.0, 15.0, fract( w * 13.7 ) );
          float fl = pow( max( 0.0, sin( w * 91.0 + uPx.z * spin ) ), 22.0 );
          float fade = V.w * ( 1.0 - smoothstep( 0.45, 1.0, age / uPx.w ) );
          vFib = vec2( fl, fade );`)
        .replace('gl_PointSize = size;', /* glsl */ `
          float dd = max( - mvPosition.z, 0.5 );
          gl_PointSize = C.w < 0.0 || fade < 0.01 ? 0.0 : clamp( ( 0.035 + 0.09 * fl ) / ( dd * uPx.x ), 1.0 + 1.0 * fl, 8.0 ) * uPx.y;
          if ( C.w < 0.0 || fade < 0.01 ) gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 );`);
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec3 uSunC;\nuniform vec3 uSkyC;\nvarying vec2 vFib;')
        .replace('#include <color_fragment>', /* glsl */ `
          vec2 pc = ( gl_PointCoord - 0.5 ) * 2.0;
          float gr = dot( pc, pc );
          float ga = max( 0.0, 1.0 - gr );
          diffuseColor = vec4( mix( uSkyC * 0.62, uSunC * 1.7, vFib.x ), ga * vFib.y * ( 0.42 + 0.58 * vFib.x ) );`);
    };
    mat.customProgramCacheKey = () => 'chaff';
    this.points = new THREE.Points(this.geo, mat);
    this.points.frustumCulled = false;
    this.points.renderOrder = 4.4;
  }

  /** İlk çizimde gölgelendirici derlensin (yükleme ekranında); sonra yalnız bulut varken çizilir. */
  update(list: readonly Decoy[], cam: THREE.Camera, time: number, alpha: number, keep: number, o: DecoyFrame): void {
    let n = 0;
    for (const d of list) {
      if (d.flare || n >= CLOUDS) continue;
      const dist = _p.lerpVectors(d.prev, d.pos, alpha).distanceTo(cam.position);
      if (dist > 7000) continue;
      this.u.uC.value[n].set(_p.x, _p.y, _p.z, d.t);
      _v.copy(d.dir);
      this.u.uV.value[n].set(_v.x, _v.y, _v.z, Math.exp(-dist / 2600) * o.veil(_p));
      n++;
    }
    for (let i = n; i < CLOUDS; i++) this.u.uC.value[i].w = -1;
    this.points.visible = n > 0;
    if (!n) return;
    this.geo.setDrawRange(0, Math.round(FIBRES * keep) * CLOUDS);
    this.u.uPx.value.set(o.pxAngle, o.pxRatio, time % 600, CHAFF_LIFE);
    // Güneşin rengi: gündüz beyaz, akşam kızıl, gece ayın soluk mavisi
    const sky = o.atmo.skyLight ** 2;
    const nt = o.atmo.night;
    this.u.uSunC.value.setRGB(1, 0.98, 0.93).multiplyScalar(sky * (1 - 0.4 * o.atmo.glow)).add(_col.copy(o.atmo.cloudGlow).multiplyScalar(1 - nt)).add(_col.setRGB(0.16, 0.2, 0.27).multiplyScalar(nt));
    this.u.uSkyC.value.setRGB(0.62, 0.68, 0.76).multiplyScalar(sky);
  }

  clear(): void {
    this.points.visible = false;
  }
}

/** Karede değişmeyen çizim bilgisi (missiles.ts ile aynı). */
export interface DecoyFrame {
  ms: number;
  vis: number;
  atmo: Atmosphere;
  pxAngle: number;
  pxRatio: number;
  bloom: boolean;
  persist: number;
  effects: boolean;
  veil: (p: THREE.Vector3) => number;
  /** Flare'den damlayan kıvılcımlar (effects.ts flareSparks). */
  sparks: (p: THREE.Vector3, vel: THREE.Vector3, k: number) => void;
}

/** Havadaki flare'ler ve chaff bulutları. */
export class DecoyViews {
  readonly group = new THREE.Group();
  private readonly lights = new FlareLights();
  private readonly chaff = new ChaffClouds();
  private readonly smoke = new SmokeRibbons({
    gap: 3.4, life: 10, trails: 18, pts: 130,
    half: (age) => 0.2 + 0.85 * (1 - Math.exp(-age * 5)) + age * 0.34,
    dens: 0.95, soft: 0.5, hot: [2.1, 1.45, 0.8], reach: 0.17, root: 0.8,
  });

  constructor() {
    this.group.add(this.smoke.mesh, this.lights.mesh, this.lights.twin, this.chaff.points);
  }

  clear(): void {
    this.smoke.clear();
    this.lights.begin(0);
    this.lights.end(false);
    this.chaff.clear();
  }

  /** list: simülasyonun aldatıcıları; alpha: simülasyon adımının ara değeri. missiles.ts'ten sonra çağrılır (sacı aydınlatan ışık ortak). */
  update(list: readonly Decoy[], cam: THREE.Camera, time: number, alpha: number, o: DecoyFrame): void {
    this.smoke.persist = o.persist;
    this.lights.begin(time);
    const nt = o.atmo.night;
    // Gece alevin ışığı dumanın içinde uzağa yürür
    this.smoke.reach = 0.17 - 0.125 * nt;
    const flash = skinFlash.skFl.value;
    let young = 1.4;
    _q.copy(cam.quaternion).invert();
    for (const d of list) {
      if (!d.flare) continue;
      _p.lerpVectors(d.prev, d.pos, alpha);
      const dist = Math.max(_p.distanceTo(cam.position), 1);
      const px = dist * o.pxAngle;
      const left = FLARE_LIFE - d.t;
      // Kutudan çıkınca tutuşur, sonuna doğru çırpınarak söner
      const flick = 0.9 + 0.1 * Math.sin(d.t * 71 + d.id) + 0.08 * Math.sin(d.t * 113 + d.id * 3);
      const burn = Math.min(1, d.t * 9 + 0.15) * Math.min(1, left * 0.9) * flick;
      const birth = Math.exp(-d.t * 9);
      const speed = d.vel.length();
      if (o.effects) this.smoke.feed(d.id, _p, time, 0, Math.min(1, 0.42 + 65 / Math.max(speed, 40)), 1 - Math.min(1, left));
      const veil = o.veil(_p);
      if (veil < 0.02 || burn < 0.02) continue;
      // Çekirdek gündüz ~0,2 m, gece göz kamaşmasıyla ~0,3 m; alev hızla uzar. Uzakta çekirdek en az bir, parıltı en az sekiz piksel
      const core = Math.max((0.2 + 0.1 * nt + (0.05 + 0.11 * nt) * birth) * (0.75 + 0.25 * burn), 1.15 * px);
      const size = Math.max(3 + 5.5 * nt + 2 * birth, core * 5, (8 + 12 * nt) * px);
      _v.copy(d.vel).multiplyScalar(-1 / Math.max(speed, 1)).applyQuaternion(_q);
      const across = Math.hypot(_v.x, _v.y);
      const tail = (0.5 + speed * 0.0085) * across * (0.9 + 0.1 * flick);
      this.lights.add(_p, cam, size, burn * (0.72 + 0.28 * Math.exp(-dist / 5000)) * veil * Math.exp(-dist / 22000), core, tail, 0.14 + 0.86 * nt, across > 1e-3 ? _v.x / across : 1, across > 1e-3 ? _v.y / across : 0, (d.id * 2.399) % 6.28, 16 * o.ms);
      if (o.effects && dist < 1600) o.sparks(_p, d.vel, burn);
      if (d.t < young && dist < 1200) {
        young = d.t;
        // Füzenin alevi yoksa uçağın karnını en son atılan flare aydınlatır
        if (flash.w < 1) {
          // Uzaklaştıkça güç artar (ışık uzaklığın karesiyle azalır): karnı yarım saniye boyunca sönerek aydınlatır
          flash.set(_p.x, _p.y, _p.z, (12 + 30 * nt) * (1 + (d.t * 15) ** 1.55) * burn * o.ms * o.ms);
          skinFlash.skFc.value.setRGB(1, 0.86, 0.62);
        }
      }
    }
    this.lights.end(o.bloom);
    this.chaff.update(list, cam, time, alpha, o.persist >= 1 ? 1 : o.persist >= 0.7 ? 0.7 : 0.45, o);
    this.smoke.update(cam, time, o.atmo, o.pxAngle, o.vis, o.veil);
  }
}
