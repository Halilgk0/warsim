// Füzenin kilit alanı (2026-12-31, yalnız görüntü): oyuncunun seçili uçağının önünde, raydaki füzenin başlığının hedefi yakaladığı saydam koni
// (en yakın atıştan o irtifadaki en uzak atışa) ve baktığı hedefin çevresinde kapanan dört köşe. Ararken su yeşili (karda, gökte ve ormanda seçilir), kilitlenince turuncu.
// Durum simülasyondan okunur (sim/ai/missiles.ts lockState); burası hiçbir şeyi değiştirmez. Ayarlar → Harita → Füze kilit alanı.

import * as THREE from 'three';
import type { Aircraft } from '../sim/aircraft/aircraft';
import { lockState } from '../sim/ai/missiles';
import { missileRange } from '../sim/missiles';
import type { World } from '../sim/world';

const DEG = Math.PI / 180;
/** Koninin yarı açısı (°): pilotun tonu duyduğu ve radar kilidini tuttuğu açı (missiles.ts). */
const HALF = { ir: 4, sarh: 12 } as const;
const SEEK = new THREE.Color(0x3fb79a);
const LOCK = new THREE.Color(0xff8f1f);
const SEG = 40;

/** Uçağın çizildiği yer (GameRenderer görünümünden); görünmüyorsa null. */
export interface Spot { pos: THREE.Vector3; q: THREE.Quaternion; r: number }

const _c = new THREE.Color();
const _v = new THREE.Vector3();

/** Açık koni: ucu sıfırda, z = 1'de yarıçapı 1; saydamlık boyunca değişir (uçta ve sonda söner). */
function coneGeometry(): THREE.BufferGeometry {
  const rows: [number, number][] = [[0.02, 0], [0.12, 1], [0.45, 0.62], [1, 0.2]];
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  rows.forEach(([z, a], i) => {
    for (let j = 0; j <= SEG; j++) {
      const t = (j / SEG) * Math.PI * 2;
      pos.push(Math.cos(t) * z, Math.sin(t) * z, z);
      col.push(1, 1, 1, a);
      if (!i || j === SEG) continue;
      const p = (i - 1) * (SEG + 1) + j, q = i * (SEG + 1) + j;
      idx.push(p, q, p + 1, p + 1, q, q + 1);
    }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  g.setIndex(idx);
  return g;
}

/** Birim karenin dört köşesi (kalın çizgi). */
function cornerGeometry(): THREE.BufferGeometry {
  const pos: number[] = [];
  const quad = (x0: number, y0: number, x1: number, y1: number) => pos.push(x0, y0, 0, x1, y0, 0, x1, y1, 0, x0, y0, 0, x1, y1, 0, x0, y1, 0);
  const [L, W] = [0.46, 0.13];
  for (const sx of [1, -1]) for (const sy of [1, -1]) {
    quad(sx, sy, sx * (1 - L), sy * (1 - W));
    quad(sx, sy * (1 - W), sx * (1 - W), sy * (1 - L));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return g;
}

export class LockCone {
  readonly group = new THREE.Group();
  private readonly cone = new THREE.Group();
  private readonly skin = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false });
  private readonly line = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false });
  private readonly pulseMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false });
  private readonly near: THREE.Mesh;
  private readonly pulse: THREE.Mesh;
  private readonly mark: THREE.Mesh;
  private readonly markMat = new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false });
  /** Ekrandaki yumuşatılmış doluluk ve görünürlük. */
  private fill = 0;
  private show = 0;
  private last = 0;

  constructor() {
    // Halkalar ince boru: çizgi telefonda tek piksel kalıyordu
    const ring = new THREE.TorusGeometry(1, 0.009, 4, SEG).translate(0, 0, 1);
    const end = new THREE.Mesh(ring, this.line);
    this.near = new THREE.Mesh(ring, this.line);
    this.pulse = new THREE.Mesh(ring, this.pulseMat);
    this.cone.add(new THREE.Mesh(coneGeometry(), this.skin), end, this.near, this.pulse);
    this.mark = new THREE.Mesh(cornerGeometry(), this.markMat);
    this.mark.renderOrder = 9;
    for (const o of this.cone.children) o.frustumCulled = false;
    for (const o of this.cone.children) o.renderOrder = 3;
    this.mark.frustumCulled = false;
    this.cone.visible = this.mark.visible = false;
    this.group.add(this.cone, this.mark);
  }

  /** ac: oyuncunun seçili uçağı (yoksa null); spot: bir uçağın çizildiği yer; pxAngle: bir pikselin açısı (radyan); now: gerçek saat (s). */
  update(w: World, ac: Aircraft | null, spot: (a: Aircraft) => Spot | null, cam: THREE.Camera, pxAngle: number, now: number): void {
    const dt = Math.min(0.1, Math.max(0, now - this.last));
    this.last = now;
    const fly = ac && ac.airborne && ac.status === 'flying' ? ac : null;
    const own = fly ? spot(fly) : null;
    const st = fly && own ? lockState(fly) : null;
    const goal = st ? st.fill : 0;
    // Dolarken hemen, sönerken yavaşça
    this.fill += (goal - this.fill) * (1 - Math.exp(-dt * (goal > this.fill ? 14 : 5)));
    this.show = st && fly!.brain.ops.mode === 'none' ? Math.min(1, this.show + dt * 3) : 0;
    this.cone.visible = this.show > 0;
    if (this.cone.visible) {
      const far = missileRange(st!.def, fly!.pos.y);
      const r = far * Math.tan(HALF[st!.def.seeker] * DEG);
      this.cone.position.copy(own!.pos);
      this.cone.quaternion.copy(own!.q);
      this.cone.scale.set(r, r, far);
      this.near.scale.setScalar(st!.def.rangeMin / far);
      const lock = THREE.MathUtils.smoothstep(this.fill, 0.55, 1);
      _c.copy(SEEK).lerp(LOCK, lock);
      this.skin.color.copy(_c);
      this.skin.opacity = (0.2 + 0.1 * this.fill) * this.show;
      this.line.color.copy(_c);
      this.line.opacity = (0.6 + 0.3 * lock) * this.show;
      // Ararken konide ilerleyen halka; kilitlenince durur
      const t = (now * 0.55) % 1;
      this.pulse.scale.setScalar(0.06 + 0.94 * t);
      this.pulseMat.color.copy(_c);
      this.pulseMat.opacity = Math.sin(Math.PI * t) * 0.5 * (1 - lock) * this.show;
    }
    // Hedefin işareti: ton dolarken köşeler kapanır; füzesi yoldayken hedefinin üstünde kalır
    const shot = fly && fly.brain.ir.shotId >= 0 ? w.missileById(fly.brain.ir.shotId) : undefined;
    const chased = shot && shot.targetId >= 0;
    const id = chased ? shot.targetId : st && this.fill > 0.04 ? st.targetId : -1;
    const tgt = id >= 0 ? w.aircraftById(id) : undefined;
    const at = tgt && tgt.status === 'flying' ? spot(tgt) : null;
    this.mark.visible = !!at;
    if (!at) return;
    const k = chased ? 1 : this.fill;
    const dist = Math.max(1, _v.subVectors(at.pos, cam.position).length());
    const px = Math.max((at.r * 1.15) / (dist * pxAngle), 13) + 26 * (1 - k) + (k > 0.98 ? 1.4 * Math.sin(now * 9) : 0);
    this.mark.position.copy(at.pos);
    this.mark.quaternion.copy(cam.quaternion);
    this.mark.scale.setScalar(px * dist * pxAngle);
    this.markMat.color.copy(SEEK).lerp(LOCK, THREE.MathUtils.smoothstep(k, 0.55, 1));
    this.markMat.opacity = Math.min(1, 0.25 + k * 1.1);
  }
}
