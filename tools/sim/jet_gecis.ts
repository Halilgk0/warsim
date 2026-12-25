// Çalıştırma: node tools/sim/calistir.mjs jet_gecis [koşu] [A] [B] [yük]
// Hızlı jetin toplu saldırı geçişleri: hedefin arkasından 1.500 m içine girilen her yaklaşmada yaklaşma hızı, en küçük
// uzaklık, en küçük nişan hatası, hedefin G'si ve atılan mermi. Neden ateş edemediğini gösterir.
import { World } from '../../src/sim/world';
import { dogfight } from '../../src/sim/scenarios';
import { inSim } from '../../src/sim/rng';
import { angleBetween, DEG } from '../../src/core/math';
import { Vector3 } from 'three';

const RUNS = Number(process.argv[2] ?? 4);
const A = process.argv[3] ?? 'f100d';
const B = process.argv[4] ?? 'mig15';
const LOAD = process.argv[5];
type P = { r: number; c8: number; err: number; errR: number; n: number; own: number; tv: number; shots: number; t: number; why: string; g: number };
const passes: P[] = [];
let kills = 0;
let lost = 0;
let secs = 0;
let rounds = 0;
let hits = 0;
const fireR: number[] = [];
const fireErr: number[] = [];
const fireClose: number[] = [];
const fireG: number[] = [];
const aim = new Vector3();
const los = new Vector3();
const va = new Vector3();
const vb = new Vector3();
for (let run = 0; run < RUNS; run++) {
  const w = new World(1000 + run);
  inSim(w, () => dogfight(w, [A, 4], [B, 4], { sep: 5000, blueAlt: 4500, redAlt: 4500 }));
  for (const a of w.aircraft) if (a.team === 0 && LOAD === undefined) a.stores.slots.length = 0;
  const open = new Map<number, P>();
  const ammo0 = w.aircraft.filter((a) => a.team === 0).map((a) => a.gunAmmo.reduce((x, y) => x + y, 0));
  const mine = w.aircraft.filter((a) => a.team === 0);
  const foes = w.aircraft.filter((a) => a.team === 1);
  for (let i = 0; i < 600 * 60; i++) {
    w.step(1 / 60);
    for (const e of w.events) if (e.kind === 'hit' && foes.some((x) => x.pos.distanceToSquared(e.pos) < 400)) hits++;
    w.events.length = 0;
    if (i % 6) continue;
    const alive = [0, 1].map((t) => w.aircraft.filter((a) => a.team === t && a.status === 'flying').length);
    if (!alive[0] || !alive[1]) break;
    secs += 0.1;
    for (const a of w.aircraft) {
      if (a.team !== 0 || a.status !== 'flying') continue;
      const t = a.brain.target;
      const cur = open.get(a.id);
      if (!t || t.status !== 'flying') { if (cur) { passes.push(cur); open.delete(a.id); } continue; }
      los.subVectors(t.pos, a.pos);
      const R = los.length();
      los.divideScalar(R);
      const ata = angleBetween(a.fwd, los);
      const tail = t.fwd.dot(los);
      const closure = a.velocity(va).dot(los) - t.velocity(vb).dot(los);
      const inPass = R < 1500 && ata < 60 * DEG && tail > 0;
      if (inPass) {
        const p = cur ?? { r: 9e9, c8: NaN, err: 9, errR: 0, n: 0, own: 0, tv: 0, shots: 0, t: 0, why: '', g: 0 };
        if (!cur) open.set(a.id, p);
        p.t += 0.1;
        if (R < 800 && Number.isNaN(p.c8)) { p.c8 = closure; p.own = a.speed; p.tv = t.speed; p.g = a.n; }
        if (R < p.r) { p.r = R; }
        if (R < 600) {
          const e = angleBetween(a.fwd, los);
          if (e < p.err) { p.err = e; p.errR = R; p.n = t.n; }
        }
        if (a.brain.fireGuns) {
          p.shots += 0.1;
          // Gerçek öndelik (gürültüsüz): namlu doğrultusuyla arasındaki açı
          const mv = (a.aimGun?.muzzleVel ?? 900) + a.speed;
          t.velocity(vb);
          let tof = R / mv;
          aim.copy(t.pos).addScaledVector(vb, tof);
          tof = aim.distanceTo(a.pos) / mv;
          aim.copy(t.pos).addScaledVector(vb, tof);
          aim.y += 4.9 * tof * tof;
          aim.sub(a.pos).normalize();
          fireR.push(R); fireErr.push(angleBetween(a.fwd, aim) * R); fireClose.push(closure); fireG.push(t.n);
        }
        p.why = a.brain.status;
      } else if (cur) { passes.push(cur); open.delete(a.id); }
    }
  }
  mine.forEach((a, k) => { rounds += ammo0[k] - a.gunAmmo.reduce((x, y) => x + y, 0); });
  kills += w.logs.filter((l) => l.cat === 'kill' && foes.some((x) => l.text.includes(`${x.callsign} (`) && !l.text.startsWith(x.callsign))).length;
  lost += mine.filter((a) => a.status !== 'flying').length;
}
const near = passes.filter((p) => p.r < 800);
const med = (a: number[]) => { const s = a.filter((x) => !Number.isNaN(x)).sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : NaN; };
const q = (a: number[], f: number) => { const s = a.filter((x) => !Number.isNaN(x)).sort((x, y) => x - y); return s.length ? s[Math.floor(s.length * f)] : NaN; };
console.log(`${A} – ${B}: ${RUNS} koşu, ${(secs / 60).toFixed(0)} dk; düşürme ${kills}, kayıp ${lost}`);
console.log(`yaklaşma ${passes.length}, 800 m içine giren ${near.length}, 400 m içine ${passes.filter((p) => p.r < 400).length}, ateş edilen ${passes.filter((p) => p.shots > 0).length}, ateş süresi toplam ${passes.reduce((s, p) => s + p.shots, 0).toFixed(1)} sn`);
console.log(`800 m'de yaklaşma hızı ortanca ${med(near.map((p) => p.c8)).toFixed(0)} m/sn (%25 ${q(near.map((p) => p.c8), 0.25).toFixed(0)}, %75 ${q(near.map((p) => p.c8), 0.75).toFixed(0)}); kendi hızı ${med(near.map((p) => p.own)).toFixed(0)}, hedef ${med(near.map((p) => p.tv)).toFixed(0)}`);
console.log(`600 m içinde burun-hedef açısı ortanca ${(med(near.filter((p) => p.err < 9).map((p) => p.err)) / DEG).toFixed(1)}° (%25 ${(q(near.filter((p) => p.err < 9).map((p) => p.err), 0.25) / DEG).toFixed(1)}°), o an hedefin G'si ${med(near.filter((p) => p.err < 9).map((p) => p.n)).toFixed(1)}, uzaklık ${med(near.filter((p) => p.err < 9).map((p) => p.errR)).toFixed(0)}`);
const why = new Map<string, number>();
for (const p of near) { const k = p.why.split(':')[0].split(' (')[0].slice(0, 44); why.set(k, (why.get(k) ?? 0) + 1); }
console.log('yaklaşmanın son durumu:', [...why].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, n]) => `${k} ${n}`).join(' | '));
console.log(`atılan mermi ${rounds}, isabet ${hits} (%${((100 * hits) / Math.max(rounds, 1)).toFixed(1)}); ateş ederken: uzaklık ortanca ${med(fireR).toFixed(0)} m, namlunun gerçek noktadan sapması ${med(fireErr).toFixed(1)} m (%25 ${q(fireErr, 0.25).toFixed(1)}, %75 ${q(fireErr, 0.75).toFixed(1)}), yaklaşma ${med(fireClose).toFixed(0)} m/sn, hedefin G'si ${med(fireG).toFixed(1)}`);
