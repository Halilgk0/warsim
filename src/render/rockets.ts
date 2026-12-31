// Havadaki güdümsüz roketler (2026-12-31): her tür kendi biçiminde (storeModels.ts rocketGeometry; kanat altındakiyle aynı ölçü), gondoldan
// atılan S-5 ve SNEB'in kanatçıkları açılmış ve gövdesi dönüyor. Motor yandıkça alev ve duman; yakıt bitince ikisi de kesilir, roket süzülür.
// Eskiden hepsi tek gövdeydi (RP-3; gondoldan atılan küçültülmüşü) ve kanat altından atılan yere kadar duman bırakıyordu.

import * as THREE from 'three';
import type { Rocket } from '../sim/world';
import type { Effects } from './effects';
import { rocketGeometry, rocketSize, storeMaterial } from './storeModels';

const _p = new THREE.Vector3();
const _d = new THREE.Vector3();
const _t = new THREE.Vector3();
const _s = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _r = new THREE.Quaternion();
const _m = new THREE.Matrix4();
const _x = new THREE.Vector3(1, 0, 0);
const _z = new THREE.Vector3(0, 0, 1);

/** Alev: ağzındaki yarıçapı ve boyu (m). Yoksa SMALL. */
const FLAME: Record<string, [number, number]> = { rs82: [0.05, 2.2], rp3: [0.055, 3.2], hvar: [0.07, 4.2] };
const SMALL: [number, number] = [0.045, 2.8];
/** Kendi ekseninde dönüşü (rad/s): açılan kanatçıklar eğik; görüntüde seçilsin diye gerçeğinden yavaş. */
const SPIN: Record<string, number> = { s5: 21, sneb: 19 };
/** Bir simülasyon adımı (s). */
const STEP = 1 / 60;
/** Yakın model en çok kaç rokete çizilir. */
const NEAR_MAX = 64;

/** Motor alevi: ağız z = 0, geriye 1 boy; yarıçap ağızda 1. Ucunda sönen dar dil. */
function flameGeometry(): THREE.BufferGeometry {
  const rows = [
    [0, 1, 2.0, 1.75, 1.2, 1],
    [-0.135, 2.7, 1.9, 1.25, 0.6, 0.95],
    [-0.44, 2.15, 1.6, 0.75, 0.24, 0.75],
    [-1, 0.43, 1.1, 0.4, 0.12, 0],
  ];
  const N = 6;
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  rows.forEach(([z, r, cr, cg, cb, a], i) => {
    for (let j = 0; j < N; j++) {
      const t = (j / N) * Math.PI * 2;
      pos.push(Math.cos(t) * r, Math.sin(t) * r, z);
      col.push(cr, cg, cb, a);
      if (i === 0) continue;
      const p = (i - 1) * N + j, q = (i - 1) * N + ((j + 1) % N);
      idx.push(p, p + N, q, q, p + N, q + N);
    }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  g.setIndex(idx);
  return g;
}

/** Türün üç ayrıntı düzeyi: yakın, orta, uzak. */
interface Kind { mesh: THREE.InstancedMesh[]; n: number[]; L: number }

export class RocketViews {
  readonly group = new THREE.Group();
  private readonly kinds = new Map<string, Kind>();
  private readonly flame: THREE.InstancedMesh;
  private readonly near = storeMaterial();
  private readonly far = new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.15, roughness: 0.5, side: THREE.DoubleSide });
  /** Roketin görüldüğü ilk an ve rastgele evresi (yalnız görüntü). */
  private readonly seen = new WeakMap<Rocket, { t: number; k: number }>();
  private count = 0;

  constructor(private readonly max = 400) {
    this.flame = new THREE.InstancedMesh(flameGeometry(), new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide }), max);
    this.flame.count = 0;
    this.flame.frustumCulled = false;
    this.flame.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.group.add(this.flame);
  }

  private kindOf(id: string): Kind {
    let k = this.kinds.get(id);
    if (!k) {
      const mesh = [1, 0, 2].map((q, i) => {
        const m = new THREE.InstancedMesh(rocketGeometry(id, q), i === 0 ? this.near : this.far, i === 0 ? NEAR_MAX : this.max);
        m.count = 0;
        m.frustumCulled = false;
        m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        this.group.add(m);
        return m;
      });
      this.kinds.set(id, (k = { mesh, n: [0, 0, 0], L: rocketSize(id)[0] }));
    }
    return k;
  }

  /** alpha: simülasyon adımının ara değeri; pxAngle: bir pikselin açısı (radyan); vis: uzaklığa bağlı büyütme. */
  update(rockets: readonly Rocket[], cam: THREE.Camera, time: number, alpha: number, pxAngle: number, vis: number, effects: Effects, emit: boolean): void {
    for (const k of this.kinds.values()) k.n.fill(0);
    let fl = 0;
    const n = Math.min(rockets.length, this.max);
    const sc = Math.min(Math.max(vis, 1), 12);
    for (let i = 0; i < n; i++) {
      const r = rockets[i];
      let o = this.seen.get(r);
      if (!o) this.seen.set(r, (o = { t: time, k: (this.count++ * 2.4) % (Math.PI * 2) }));
      const age = Math.max(0, time - o.t);
      const kind = this.kindOf(r.def.id);
      _d.copy(r.vel).normalize();
      _p.copy(r.pos).addScaledVector(r.vel, (alpha - 1) * STEP);
      _q.setFromUnitVectors(_z, _d);
      // Raydan ya da borudan çıkınca burun birkaç kez salınır; kanatçıklar tutunca söner
      const a = 0.035 * Math.min(1, age * 8) * Math.exp(-age * 2.4);
      if (a > 5e-4) _q.multiply(_r.setFromAxisAngle(_z, o.k)).multiply(_r.setFromAxisAngle(_x, a * Math.sin(age * 19 + o.k)));
      _q.multiply(_r.setFromAxisAngle(_z, o.k + age * (SPIN[r.def.id] ?? 0.9)));
      const px = (kind.L * sc) / Math.max(_p.distanceTo(cam.position) * pxAngle, 1e-6);
      const lod = px > 48 && kind.n[0] < NEAR_MAX ? 0 : px > 14 ? 1 : 2;
      kind.mesh[lod].setMatrixAt(kind.n[lod]++, _m.compose(_p, _q, _s.setScalar(sc)));
      if (r.burn <= 0) continue;
      const [fr, len] = FLAME[r.def.id] ?? SMALL;
      const f = Math.min(1, r.burn * 7 + 0.25) * Math.min(1, age * 20 + 0.4);
      _t.copy(_p).addScaledVector(_d, (-kind.L / 2) * sc);
      _s.set(fr * sc, fr * sc, len * sc * f * (1 + 0.09 * Math.sin(time * 71 + o.k * 3) + 0.06 * Math.sin(time * 113 + o.k)));
      this.flame.setMatrixAt(fl++, _m.compose(_t, _q, _s));
      if (!emit) continue;
      if (r.pod) effects.streak(r, r.pos, Math.min(vis, 4));
      else effects.trail(r, 0, _t, Math.min(vis, 5), 'rocket', r.vel);
    }
    for (const k of this.kinds.values()) k.mesh.forEach((m, i) => {
      m.count = k.n[i];
      m.visible = m.count > 0;
      if (!m.count) return;
      m.instanceMatrix.clearUpdateRanges();
      m.instanceMatrix.addUpdateRange(0, m.count * 16);
      m.instanceMatrix.needsUpdate = true;
    });
    this.flame.count = fl;
    this.flame.visible = fl > 0;
    if (!fl) return;
    this.flame.instanceMatrix.clearUpdateRanges();
    this.flame.instanceMatrix.addUpdateRange(0, fl * 16);
    this.flame.instanceMatrix.needsUpdate = true;
  }
}
