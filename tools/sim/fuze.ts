// Çalıştırma: node tools/sim/calistir.mjs fuze [uçak] [rakip] [koşu] [denk|arka|bombaci] [irtifa] [yük]
// Güdümlü füze karnesi (2026-12-25): atılan füze, patlayan (tapa), hedefi düşüren; boşa gidenlerin nedeni (güdüm kaybı); atış uzaklığı,
// en yüksek Mach, uçuş süresi; top ve füzeyle düşürme. denk: 4'e 4 karşılaşma · arka: hedefin 5 km arkasından · bombaci: 4 avcı 6 bombardıman.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { landCenter, plan, sweep, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { soundSpeed } from '../../src/sim/atmosphere';
import type { Missile } from '../../src/sim/missiles';

const A = process.argv[2] ?? 'f100d';
const B = process.argv[3] ?? 'mig15';
const RUNS = Number(process.argv[4] ?? 6);
const MODE = process.argv[5] ?? 'denk';
const ALT = Number(process.argv[6] ?? 7000);
const LOAD = process.argv[7] ?? 'aim9';
const DETAIL = process.argv.includes('ayrinti');

let fired = 0, burst = 0, killsM = 0, killsG = 0, lostA = 0, secs = 0, crash = 0;
const why = new Map<string, number>();
const rng: number[] = [];
const mach: number[] = [];
const tof: number[] = [];
const near: number[] = [];
for (let r = 0; r < RUNS; r++) {
  const w = new World();
  const t = theater(w, { forward: false });
  const c = landCenter();
  const y = groundLevel(c.x, c.z) + ALT;
  const bom = MODE === 'bombaci';
  const pa = { ...plan('sweep', A, sweep(c, y, 12000)), loadoutId: LOAD };
  const behind = MODE !== 'denk';
  w.spawnAirborneFlight(0, A, 4, new Vector3(c.x - (behind ? 9000 : 4500), y + (behind ? -100 : 0), c.z), 90, pa, t.blueMain);
  w.spawnAirborneFlight(1, B, bom ? 6 : 4, new Vector3(c.x + (behind ? -4000 : 4500), y, c.z + (behind ? 0 : 1500)), behind ? 90 : 270,
    bom ? plan('levelBomb', B, { targetStructureId: t.blueMain.s.id, altitude: y }) : plan('sweep', B, sweep(behind ? new Vector3(c.x + 40000, y, c.z) : c, y, 9000)), t.redMain);
  const live = new Map<number, { m: Missile; r0: number; top: number; min: number }>();
  let shot = new Set<number>();
  for (let i = 0; i < 360 * 60; i++) {
    const before = w.logs.length;
    w.step(1 / 60);
    const burstNow = w.events.filter((e) => e.kind === 'missileBurst').length;
    w.events.length = 0;
    for (const m of w.missiles) {
      let s = live.get(m.id);
      const tg = w.aircraftById(m.aimedId);
      if (!s) {
        fired++;
        s = { m, r0: tg ? tg.pos.distanceTo(m.pos) : 0, top: 0, min: 1e9 };
        rng.push(s.r0);
        live.set(m.id, s);
        if (DETAIL && tg) console.log(`  t=${(i / 60).toFixed(0)} atış R=${Math.round(s.r0)} kuyruk açısı ${Math.round((Math.acos(Math.min(1, tg.fwd.dot(m.axis))) * 180) / Math.PI)}° hedef ${tg.n.toFixed(1)} G, atan ${w.aircraftById(m.ownerId)?.n.toFixed(1)} G, irtifa ${Math.round(m.pos.y)}`);
      }
      s.top = Math.max(s.top, m.vel.length() / soundSpeed(m.pos.y));
      if (tg) s.min = Math.min(s.min, tg.pos.distanceTo(m.pos));
    }
    for (const [id, s] of live) {
      if (w.missiles.includes(s.m)) continue;
      live.delete(id);
      mach.push(s.top);
      tof.push(s.m.t);
      if (burstNow) { burst++; shot.add(s.m.aimedId); }
      else { why.set(s.m.loss ?? '?', (why.get(s.m.loss ?? '?') ?? 0) + 1); near.push(s.min); }
      if (DETAIL) console.log(`     sonuç ${burstNow ? 'patladı' : s.m.loss} en yakın ${Math.round(s.min)} m, ${s.m.t.toFixed(1)} sn, Mach ${s.top.toFixed(2)}`);
    }
    for (const l of w.logs.slice(before)) {
      if (l.cat !== 'kill') { if (/çakıldı|düştü/.test(l.text)) crash++; continue; }
      if (l.team === 1) { lostA++; continue; }
      const v = l.text.match(/, (\S+) \(/)?.[1];
      const ac = v && w.aircraft.find((x) => x.callsign === v);
      if (ac && shot.has(ac.id)) killsM++;
      else killsG++;
    }
    if (i % 60 === 0) secs++;
    if (w.aircraft.every((x) => x.status !== 'flying' || x.team === 0) || w.aircraft.every((x) => x.status !== 'flying' || x.team === 1)) break;
  }
}
const avg = (l: number[]) => (l.length ? l.reduce((a, b) => a + b, 0) / l.length : 0);
console.log(`${A} (${LOAD}) – ${B}, ${MODE}, ${ALT} m, ${RUNS} koşu, koşu başına ${Math.round(secs / RUNS)} sn`);
console.log(`füze: atılan ${fired}, patlayan ${burst} (%${fired ? Math.round((100 * burst) / fired) : 0}); füzeyle vurulan ${killsM}, topla ${killsG}; kayıp ${lostA}, kaza ${crash}`);
console.log(`boşa: ${[...why].sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', ')} (en yakın ort. ${Math.round(avg(near))} m)`);
console.log(`atış uzaklığı ort. ${Math.round(avg(rng))} m, en yüksek Mach ort. ${avg(mach).toFixed(2)}, uçuş ${avg(tof).toFixed(1)} sn`);
