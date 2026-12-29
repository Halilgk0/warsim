// Art yakıcı alevinin yere vuran ışığı (2026-12-25): alacakaranlıkta ve gece kalkışta, alçak geçişte pist alevin altında turuncu parlar.
//
// Alev boyunca uzanan ışık çizgisinin altındaki düz yüzeye verdiği aydınlık kapalı formülle, piksel başına hesaplanır: uçak yükseldikçe
// havuz kendiliğinden genişler ve söner. Uçak başına bir dörtgen, hepsi tek çizim; gündüz hiç çizilmez.

import * as THREE from 'three';
import { linkAtmosphere } from './atmosphere';
import { additiveNoGlow } from './bloom';
import { nearerWide } from './depthShift';
import { FOG_FADE } from './lamps';
import type { NozzleRig } from './nozzle';

const MAX = 12;
const _p = new THREE.Vector3();
const _d = new THREE.Vector3();
const _s = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _m = new THREE.Matrix4();
const _y = new THREE.Vector3(0, 1, 0);

export class BurnerGlow {
  readonly mesh: THREE.InstancedMesh;
  private readonly attr: THREE.InstancedBufferAttribute;
  /** 1: plazma sütununun gül rengi ışığı (MiG-19), 0: turuncu. */
  private readonly rose: THREE.InstancedBufferAttribute;
  private n = 0;

  constructor() {
    const geo = new THREE.PlaneGeometry(2, 2, 6, 1).rotateX(-Math.PI / 2);
    // glowP: alevin yerden yüksekliği, alevin yarı boyu, parlaklık, havuzun yarıçapı (m)
    this.attr = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('glowP', this.attr);
    this.rose = new THREE.InstancedBufferAttribute(new Float32Array(MAX), 1).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('glowR', this.rose);
    const mat = additiveNoGlow(new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }));
    mat.onBeforeCompile = (shader) => {
      linkAtmosphere(shader);
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 glowP;\nattribute float glowR;\nvarying vec4 vGlow;\nvarying vec2 vAt;\nvarying float vRose;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = glowP;\nvRose = glowR;\nvAt = position.xz * vec2( glowP.w, glowP.w + glowP.y );')
        // Derinlikte biraz öne alınır, uçaktan yana uzaklaştıkça daha çok: pistin kenarındaki yüksek kar da aydınlanır, tekerlekler örtülmez
        .replace(...nearerWide('1.3 + 5.0 * smoothstep( 0.25, 0.7, abs( position.x ) )', '( projectionMatrix * modelViewMatrix * instanceMatrix * vec4( 0.0, 0.0, 0.0, 1.0 ) ).w'));
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec4 vGlow;\nvarying vec2 vAt;\nvarying float vRose;')
        .replace('#include <color_fragment>', /* glsl */ `
          float d2 = vGlow.x * vGlow.x + vAt.x * vAt.x;
          float a = vGlow.y - vAt.y;
          float b = vGlow.y + vAt.y;
          float e = vGlow.x / d2 * ( a / sqrt( d2 + a * a ) + b / sqrt( d2 + b * b ) );
          float edge = 1.0 - smoothstep( 0.45, 1.0, length( vec2( vAt.x / vGlow.w, vAt.y / ( vGlow.w + vGlow.y ) ) ) );
          e *= vGlow.z * edge;
          // Alevin tam altı daha sarı, kenarlar koyu turuncu
          vec3 tint = mix( vec3( 1.0, 0.33, 0.075 ), vec3( 0.95, 0.27, 0.15 ), vRose ) + vec3( 0.0, 0.16, 0.1 ) * min( e, 1.0 );
          diffuseColor = vec4( tint * e, 1.0 );`)
        .replace('#include <fog_fragment>', FOG_FADE);
    };
    mat.customProgramCacheKey = () => 'burnerGlow';
    this.mesh = new THREE.InstancedMesh(geo, mat, MAX);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 2;
    this.mesh.count = 0;
    this.mesh.visible = false;
  }

  begin(): void {
    this.n = 0;
  }

  /** root: uçağın kökü (yer, duruş, büyütme); ground: altındaki yüzeyin kotu; night: 0 gündüz, 1 gece (atmosphere.ts dim). */
  add(rig: NozzleRig, root: THREE.Object3D, ground: number, night: number): void {
    const { at, len, k, rose } = rig.light;
    if (this.n >= MAX || k < 0.02) return;
    const s = root.scale.x;
    _d.set(0, 0, -1).applyQuaternion(root.quaternion);
    // Alevin ortası
    _p.set(at[0], at[1], at[2] - len / 2).multiplyScalar(s).applyQuaternion(root.quaternion).add(root.position);
    const h = Math.max(_p.y - ground, 0.7);
    if (h > 45) return;
    const half = Math.max(0.5, (len / 2) * s * Math.hypot(_d.x, _d.z));
    const r = 7 + h * 4.5;
    _q.setFromAxisAngle(_y, Math.atan2(_d.x, _d.z));
    this.mesh.setMatrixAt(this.n, _m.compose(_s.set(_p.x, ground + 0.06, _p.z), _q, _d.set(r, 1, r + half)));
    this.attr.setXYZW(this.n, h, half, k * 0.62 * THREE.MathUtils.smoothstep(night, 0.05, 0.75), r);
    this.rose.setX(this.n, rose ? 1 : 0);
    this.n++;
  }

  end(): void {
    this.mesh.count = this.n;
    this.mesh.visible = this.n > 0;
    if (!this.n) return;
    this.mesh.instanceMatrix.needsUpdate = true;
    this.attr.needsUpdate = true;
    this.rose.needsUpdate = true;
  }
}
