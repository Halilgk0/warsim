// Tür tür: taksi süresi, yoldan çıkma, uçaklar arası pay, kalkışın pistteki yeri. node tools/sim/calistir.mjs taksi_tur [uçaklar|hepsi] [adet] [taksi 0/1] [yön 0/1/-1]
import { World } from '../../src/sim/world';
import { plan, sweep, theater } from '../../src/sim/scenarios';
import { newAirframe } from '../../src/sim/structures/airbase';
import { SPECS } from '../../src/sim/aircraft/specs';
import { stallSpeed } from '../../src/sim/aircraft/flightModel';

const flyable = Object.keys(SPECS).filter((k) => !(SPECS[k] as any).future && (SPECS[k] as any).playable !== false);
const pick = process.argv[2] ?? 'hepsi';
const ids = pick === 'hepsi' ? flyable : pick.split(',');
const N = Number(process.argv[3] ?? 4);
const TAXI = process.argv[4] !== '0';
const SIGN = Number(process.argv[5] ?? 0);
const part = process.argv[6]?.split('/').map(Number);

type P = [number, number];
const segD = (p1: P, p2: P, q1: P, q2: P): number => {
  const cross = (a: P, b: P, c: P) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  if (cross(p1, p2, q1) * cross(p1, p2, q2) < 0 && cross(q1, q2, p1) * cross(q1, q2, p2) < 0) return 0;
  const pd = (p: P, a: P, b: P) => {
    const dx = b[0] - a[0], dz = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)));
    return Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t);
  };
  return Math.min(pd(p1, q1, q2), pd(p2, q1, q2), pd(q1, p1, p2), pd(q2, p1, p2));
};
// Çizimdeki sert zemin (|u|, v): apron taksi yoluna dek, taksi yolu, çevre yolu, pist, giriş, köşe dolguları
const paved = (a: number, v: number): boolean => {
  const A = Math.abs(a);
  if (v >= 161 - 0.5 && v <= 380 && A <= 320) return true;
  if (v >= 139 && v <= 161 && A <= 1179) return true;
  if (A >= 1161 && A <= 1179 && v >= -101 && v <= 161) return true;
  if (Math.abs(v) <= 38 && A <= 1112) return true;
  if (Math.abs(v) <= 26 && A >= 1111 && A <= 1162) return true;
  return false;
};
let toplamDus = 0;
ids.forEach((id, k) => {
  if (part && k % part[1] !== part[0]) return;
  const s = SPECS[id];
  const w = new World(7);
  const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
  (w as any).taxi = TAXI;
  const base = t.blueMain;
  if (SIGN) (base as any).departureSign = () => SIGN;
  const target = t.redRadar!;
  for (let i = 0; i < N; i++) base.addAirframe(newAirframe(id, 0, 1));
  const type: any = s.role === 'bomber' ? 'levelBomb' : s.role === 'diveBomber' ? 'diveBomb' : s.role === 'attacker' ? 'attack' : 'cap';
  const p = type === 'cap' ? plan('cap', id, sweep(base.s.pos.clone().lerp(target.pos, 0.3), 3000)) : plan(type, id, { targetStructureId: target.id });
  const fl = w.launchPackage(base, p, [{ specId: id, count: N }]);
  const roll = new Map<number, number>();
  const lift = new Map<number, { t: number; u: number; v: number }>();
  const out = new Map<number, number>();
  let gapMin = Infinity;
  let dead = 0;
  const half = s.span / 2, L = s.length;
  const members = () => fl.flatMap((f) => f.members);
  const prev = new Map<number, number>();
  let spin = 0;
  let sec = 0;
  for (let i = 0; i < 60 * 60 * 9; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    const g = members().filter((m) => m.status === 'flying' && m.onGround);
    for (const m of members()) {
      const mode = m.brain.ops.mode;
      if (mode === 'takeoff' && !roll.has(m.id)) roll.set(m.id, w.time);
      if (!m.onGround && !lift.has(m.id) && m.status === 'flying') {
        const r = base.toRunway(m.pos.x, m.pos.z);
        lift.set(m.id, { t: w.time, u: r.u, v: r.v });
      }
      if (mode === 'taxi') {
        const was = prev.get(m.id);
        if (was !== undefined) spin = Math.max(spin, Math.abs(((m.groundHeading - was + 9 * Math.PI) % (2 * Math.PI)) - Math.PI) * 60);
        prev.set(m.id, m.groundHeading);
      }
    }
    if (i % 6 === 0) {
      const seg = g.map((m) => {
        const r = base.toRunway(m.pos.x, m.pos.z);
        const h = m.groundHeading - base.s.heading;
        const c = Math.cos(h), q = Math.sin(h);
        // gövde yönü (u, v) = (cos, sin)
        return { m, r, f1: [r.u + c * L / 2, r.v + q * L / 2] as P, f2: [r.u - c * L / 2, r.v - q * L / 2] as P, w1: [r.u - q * half, r.v + c * half] as P, w2: [r.u + q * half, r.v - c * half] as P, c, q };
      });
      for (let a = 0; a < seg.length; a++) for (let b = a + 1; b < seg.length; b++) {
        if (seg[a].m.brain.ops.mode !== 'taxi' && seg[b].m.brain.ops.mode !== 'taxi') continue;
        const A = seg[a], B = seg[b];
        gapMin = Math.min(gapMin, segD(A.f1, A.f2, B.f1, B.f2), segD(A.f1, A.f2, B.w1, B.w2), segD(A.w1, A.w2, B.f1, B.f2), segD(A.w1, A.w2, B.w1, B.w2));
      }
      for (const x of seg) {
        if (x.m.brain.ops.mode !== 'taxi') continue;
        const ch = Math.max(7, Math.min(18, L * 0.7)) / 2;
        const tr = Math.max(1.5, s.span * 0.13);
        // Burun tekeri ve iki ana teker
        const pts: P[] = [[x.r.u + x.c * ch, x.r.v + x.q * ch], [x.r.u - x.c * ch - x.q * tr, x.r.v - x.q * ch + x.c * tr], [x.r.u - x.c * ch + x.q * tr, x.r.v - x.q * ch - x.c * tr]];
        if (pts.some((q) => !paved(q[0], q[1]))) out.set(x.m.id, (out.get(x.m.id) ?? 0) + 0.1);
      }
    }
    if (i % 60 === 0) sec++;
    if (lift.size >= N && i % 60 === 0 && w.time > Math.max(...[...lift.values()].map((x) => x.t)) + 60) break;
  }
  dead = members().filter((m) => m.status !== 'flying' && m.status !== 'recovered').length;
  toplamDus += dead;
  const lv = [...lift.values()];
  const un = (x: number) => String(Math.round(x)).padStart(5);
  const dir = base.departureSign();
  const f = members().sort((a, b) => a.id - b.id);
  console.log(`${id.padEnd(11)} ${String(Math.round(s.length)).padStart(2)}×${String(Math.round(s.span)).padStart(2)} m  koşu ${f.map((m) => Math.round(roll.get(m.id) ?? -1)).join('/')} sn · ayrılış ${f.map((m) => (lift.has(m.id) ? Math.round(lift.get(m.id)!.t) : -1)).join('/')} sn · yer u ${f.map((m) => (lift.has(m.id) ? un(lift.get(m.id)!.u * dir) : '-')).join('/')} · pay ${gapMin === Infinity ? '-' : gapMin.toFixed(1)} m · yol dışı ${[...out.values()].map((x) => x.toFixed(1)).join('/') || 0} sn · dönüş ${(spin * 57.3).toFixed(0)}°/sn · düşen ${dead}`);
});
console.log('toplam düşen', toplamDus);
