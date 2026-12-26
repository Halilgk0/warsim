// Ses duvarı (2026-12-25): uçak ses hızına yaklaşırken çevresinde bir an beliren buhar konisi.
//
// Ses hızı dolayında kanat ve gövde üstünde hava aniden genişler ve soğur; nemli havada su buharı yoğuşup kanopinin arkasından
// kanat hizasına açılan bir koni çizer. Arkası şok dalgasıyla bıçak gibi biter: şokun gerisinde hava yeniden ısınır, buhar kaybolur.
// Hızlandıkça koni büyür ve geriye kayar, ses hızı aşılınca incelip söner. Kuyrukta ikinci, küçük bir koni daha olur.
//
// Çizim: uçağı saran silindirin içinde ışın yürütme. Koni ikiye bölünür: uçağın arkasında kalan yarı silindirin arka yüzüyle çizilir
// (uçak onu örter), öndeki yarı ön yüzle (uçağın üstüne biner); saydam hacim böylece uçağın çevresini gerçekten sarar.

import * as THREE from 'three';
import { linkAtmosphere, type Atmosphere } from './atmosphere';
import { NOISE3, noiseU } from './noiseTex';

/** Aynı anda en çok kaç uçağın konisi çizilir. */
const MAX = 4;
/** Silindirin sınırları (kanat yarı açıklığı 1). */
const Z0 = -1.35;
const Z1 = 1.05;

interface ConeU {
  uK: { value: THREE.Vector4 };
  uCamL: { value: THREE.Vector3 };
  uSunL: { value: THREE.Vector3 };
  uLit: { value: THREE.Color };
  uShade: { value: THREE.Color };
  uSteps: { value: number };
  uVeil: { value: number };
}

const CONE_GLSL = /* glsl */ `
  uniform vec4 uK; // x yoğunluk, y büyüme (0..1), z zaman, w tohum
  uniform vec3 uCamL;
  uniform vec3 uSunL;
  uniform vec3 uLit;
  uniform vec3 uShade;
  uniform float uSteps;
  uniform float uVeil;
  varying vec3 vLoc;
  ${NOISE3}
  // Tek koni: r dıştan içe, z burundan geriye. apex koninin ucu, rear arkadaki şok düzlemi, rim en geniş yarıçap
  float cone( float r, float z, float apex, float rear, float rim, float wob ) {
    float q = clamp( ( r - 0.15 ) / ( rim - 0.15 ), 0.0, 1.0 );
    float zr = rear - 0.13 * r * r + wob * 0.05;
    float zf = mix( apex, zr, pow( q, 0.72 ) );
    float d = ( zf - z ) / max( zf - zr, 0.02 );
    float back = smoothstep( - 0.012, 0.03, z - zr );
    return pow( clamp( d, 0.0, 1.0 ), 1.5 ) * back * ( 1.0 - smoothstep( rim * 0.9, rim, r + wob * 0.06 ) );
  }
  float vapor( vec3 p ) {
    float r = length( p.xy );
    float g = uK.y;
    float a = atan( p.y, p.x );
    vec2 dir = p.xy / max( r, 0.001 );
    // Akış yönünde çekik lifler, hızla geriye akan küçük girdaplar
    float n1 = aNoise( vec3( dir * 4.5 + 9.0, p.z * 1.6 + uK.z * 5.0 + uK.w ) );
    float n2 = aNoise( vec3( dir * 13.0 + 21.0, p.z * 3.5 + uK.z * 11.0 + r * 5.0 ) );
    float n = n1 * 0.6 + n2 * 0.4 - 0.5;
    float d = cone( r, p.z, mix( 0.62, 0.9, g ), mix( 0.3, - 0.2, g ), mix( 0.42, 1.0, g ), n );
    // Kuyruk konisi: ana koni iyice açılınca
    float g2 = smoothstep( 0.45, 1.0, g );
    if ( g2 > 0.0 ) d += 0.7 * g2 * cone( r, p.z, - 0.55, mix( - 0.8, - 1.12, g2 ), mix( 0.25, 0.5, g2 ), n );
    return d * clamp( 0.75 + 1.5 * n, 0.12, 1.6 );
  }
`;

function conePatch(u: ConeU, back: boolean): (s: { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string }) => void {
  return (shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, u, noiseU);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vLoc;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvLoc = position;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${CONE_GLSL}`)
      .replace('#include <color_fragment>', /* glsl */ `
        vec3 o = uCamL;
        vec3 dv = normalize( vLoc - o );
        // Silindirle kesişim
        float A = max( dot( dv.xy, dv.xy ), 1e-6 );
        float B = dot( o.xy, dv.xy );
        // Işın yalnız koninin dolu olabileceği dilimde yürür: adımlar boşa gitmesin
        float gr = uK.y;
        float g2 = smoothstep( 0.45, 1.0, gr );
        float rimMax = mix( 0.42, 1.0, gr ) + 0.03;
        float C = dot( o.xy, o.xy ) - rimMax * rimMax;
        float disc = B * B - A * C;
        if ( disc <= 0.0 ) discard;
        float sq = sqrt( disc );
        float t0 = ( - B - sq ) / A;
        float t1 = ( - B + sq ) / A;
        float iz = 1.0 / ( abs( dv.z ) < 1e-5 ? 1e-5 : dv.z );
        float za = ( ( g2 > 0.02 ? mix( - 0.8, - 1.12, g2 ) - 0.08 : mix( 0.3, - 0.2, gr ) - 0.2 ) - o.z ) * iz;
        float zb = ( mix( 0.62, 0.9, gr ) - o.z ) * iz;
        t0 = max( max( t0, min( za, zb ) ), 0.0 );
        t1 = min( t1, max( za, zb ) );
        // Uçağın gövdesine en yakın geçiş: iki yarının sınırı
        float tm = clamp( - ( B + 0.1 * o.z * dv.z ) / ( A + 0.1 * dv.z * dv.z ), t0, t1 );
        ${back ? 't0 = tm;' : 't1 = tm;'}
        float len = t1 - t0;
        if ( len <= 0.0 ) discard;
        float N = uSteps;
        float ds = len / N;
        float tj = t0 + ds * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
        float tr = 1.0;
        vec3 acc = vec3( 0.0 );
        for ( int i = 0; i < 40; i ++ ) {
          if ( float( i ) >= N ) break;
          vec3 p = o + dv * tj;
          tj += ds;
          float den = vapor( p );
          if ( den < 0.003 ) continue;
          vec3 nr = normalize( vec3( p.xy / max( length( p.xy ), 0.001 ), 0.45 ) );
          float l = 0.5 + 0.5 * dot( nr, uSunL );
          float a = 1.0 - exp( - den * ds * 10.0 * uK.x );
          acc += tr * a * mix( uShade, uLit, clamp( l * 1.1 + 0.1, 0.0, 1.0 ) );
          tr *= 1.0 - a;
          if ( tr < 0.03 ) break;
        }
        float al = 1.0 - tr;
        if ( al * uVeil < 0.004 ) discard;
        diffuseColor = vec4( acc / al, al * 0.92 * uVeil );`);
  };
}

class Cone {
  readonly group = new THREE.Group();
  readonly u: ConeU = {
    uK: { value: new THREE.Vector4() }, uCamL: { value: new THREE.Vector3() }, uSunL: { value: new THREE.Vector3() },
    uLit: { value: new THREE.Color() }, uShade: { value: new THREE.Color() }, uSteps: { value: 16 }, uVeil: { value: 1 },
  };

  constructor(geo: THREE.BufferGeometry) {
    for (const back of [true, false]) {
      const mat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: back ? THREE.BackSide : THREE.FrontSide });
      mat.onBeforeCompile = conePatch(this.u, back);
      mat.customProgramCacheKey = () => `vaporCone${back ? 'B' : 'F'}`;
      const m = new THREE.Mesh(geo, mat);
      m.frustumCulled = false;
      // Bulutlardan sonra, alevin (2,6) iki yanında; öndeki bulutu perde hesaba katar (clouds.ts veil)
      m.renderOrder = back ? 2.55 : 2.8;
      m.onBeforeRender = (_r, _s, camera) => {
        _inv.copy(m.matrixWorld).invert();
        this.u.uCamL.value.setFromMatrixPosition(camera.matrixWorld).applyMatrix4(_inv);
      };
      this.group.add(m);
    }
    this.group.visible = false;
  }
}

const _inv = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _c = new THREE.Color();

/**
 * Koninin gücü ve büyüklüğü: Mach 0,955'te belirir, 0,995'te en geniş, 1,04'te söner. Nem irtifayla azalır (yüksekte soluk) ve
 * yer yer değişir: aynı hızda uçan uçağın konisi gerçekteki gibi gelir gider.
 */
export function vaporAmount(mach: number, alt: number, x: number, z: number): { k: number; g: number } {
  if (mach < 0.95 || mach > 1.045) return { k: 0, g: 0 };
  const s = THREE.MathUtils.smoothstep;
  const g = s(mach, 0.955, 0.998);
  const wet = 1 - 0.6 * s(alt, 3500, 11000);
  const patch = s(Math.sin(x * 0.0019 + z * 0.0011) + 0.5 * Math.sin(z * 0.0043 - x * 0.0027), -1.1, -0.35);
  return { k: s(mach, 0.952, 0.975) * (1 - s(mach, 1.008, 1.042)) * wet * patch, g };
}

export class VaporCones {
  readonly group = new THREE.Group();
  private readonly cones: Cone[] = [];
  private readonly geo: THREE.BufferGeometry;
  private n = 0;

  constructor() {
    this.geo = new THREE.CylinderGeometry(1.05, 1.05, Z1 - Z0, 20, 1).rotateX(Math.PI / 2).translate(0, 0, (Z0 + Z1) / 2);
  }

  /** İlk koni önceden kurulur: gölgelendiricisi ses hızına varınca değil, arka planda derlensin (gameRenderer.ts prepareJets). */
  warm(): THREE.Object3D {
    if (!this.cones.length) {
      this.cones.push(new Cone(this.geo));
      this.group.add(this.cones[0].group);
    }
    return this.cones[0].group;
  }

  begin(): void {
    this.n = 0;
  }

  /** half: kanat yarı açıklığı (m, büyütmeyle). steps: kalitenin ışın adımı. veil: öndeki bulutun geçirdiği pay. */
  add(pos: THREE.Vector3, quat: THREE.Quaternion, half: number, k: number, g: number, seed: number, time: number, atmo: Atmosphere, steps: number, veil: number): void {
    if (this.n >= MAX || k <= 0.01) return;
    let c = this.cones[this.n];
    if (!c) {
      c = this.cones[this.n] = new Cone(this.geo);
      this.group.add(c.group);
    }
    this.n++;
    c.group.visible = true;
    c.group.position.copy(pos);
    c.group.quaternion.copy(quat);
    c.group.scale.setScalar(half);
    // Gece ay ışığında buğu soluk ve mavimsi: beyaz bırakılınca lacivert göğün önünde sarı bir perde gibi duruyordu
    const nt = atmo.night;
    c.u.uK.value.set(k * (1 - 0.45 * nt), g, time % 300, (seed * 7.31) % 50);
    c.u.uSteps.value = steps;
    c.u.uVeil.value = veil;
    c.u.uSunL.value.copy(atmo.lightDir).applyQuaternion(_q.copy(quat).invert());
    const sky = atmo.skyLight ** 2;
    c.u.uLit.value.setRGB(1 - 0.56 * nt, 1 - 0.4 * nt, 0.995).multiplyScalar(sky * (1 - 0.4 * atmo.glow)).add(_c.copy(atmo.cloudGlow).multiplyScalar(1.15 * (1 - nt)));
    c.u.uShade.value.setRGB(0.62 - 0.36 * nt, 0.68 - 0.28 * nt, 0.78).multiplyScalar(sky).add(_c.copy(atmo.cloudGlow).multiplyScalar(0.3 * (1 - nt)));
  }

  end(): void {
    for (let i = this.n; i < this.cones.length; i++) this.cones[i].group.visible = false;
    this.group.visible = this.n > 0;
  }
}
