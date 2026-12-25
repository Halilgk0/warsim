// Çalıştırma: node tools/sim/calistir.mjs onleme_jet [önleyici] [hedef] [koşu] [uzaklık km] [iz|-] [top] [kos]   (top: füzesiz, kos: tırmanış çizelgesi zorla açık)
// Önleme (2026-12-25): dört önleyici üsten kalkıp üsse gelen dört bombardıman uçağına gider. Hedeflerin üsse kaç km kala düştüğü, ilk
// atış anı, füze ve kayıplar. "iz" verilirse ilk koşunun 10 sn'lik çizelgesi.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { inSim } from '../../src/sim/rng';
import { plan, theater } from '../../src/sim/scenarios';
import { defaultPlan } from '../../src/sim/ai/missions';
import { newAirframe } from '../../src/sim/structures/airbase';
import { SPECS } from '../../src/sim/aircraft/specs';
import { machOf } from '../../src/sim/aircraft/flightModel';
import { TECH_BY_ID } from '../../src/sim/tech';

const [A = 'f100d', B = 'il28', RUNS_ = '4', KM_ = '100', IZ = ''] = process.argv.slice(2);
const TOP = process.argv.includes('top');
// ince=<sn>: o andan sonraki 80 sn'nin 2 sn'lik çizelgesi
const INCE = Number(process.argv.find((a) => a.startsWith('ince='))?.slice(5) ?? 0);
const RUNS = Number(RUNS_);
const KM = Number(KM_);
let kills = 0;
let losses = 0;
let bombed = 0;
let fired = 0;
const at: number[] = [];
const when: number[] = [];
const first: number[] = [];
for (let r = 0; r < RUNS; r++) {
  const w = new World(100 + r);
  inSim(w, () => {
    const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
    const b0 = t.blueMain.s.pos.clone();
    for (const id of [...Object.keys(TECH_BY_ID), 'j2_ir']) w.teams[0].research.done.add(id);
    for (let i = 0; i < 4; i++) t.blueMain.addAirframe(newAirframe(A, i));
    const dir = new Vector3(t.redMain.s.pos.x - b0.x, 0, t.redMain.s.pos.z - b0.z).normalize();
    const from = b0.clone().addScaledVector(dir, KM * 1000).setY(SPECS[B].cruiseAlt > 7000 ? 8000 : 5500);
    const bp = defaultPlan('levelBomb', SPECS[B]);
    bp.altitude = from.y;
    bp.targetStructureId = t.blueMain.s.id;
    const hdg = (Math.atan2(-dir.x, dir.z) * 180) / Math.PI;
    const red = w.spawnAirborneFlight(1, B, 4, from, hdg, bp, t.redMain);
    const p = plan('intercept', A);
    p.targetAircraftId = red.members[0].id;
    const yuk = TOP ? 'std' : SPECS[A].loadouts.find((l) => l.missileCount > 0)?.id;
    if (process.argv.includes('kos')) SPECS[A].climbRun = true;
    const f = w.launchPackage(t.blueMain, p, [{ specId: A, count: 4, loadoutId: yuk }])[0];
    let seen = 0;
    let gone = 0;
    let hp0 = -1;
    const alive = new Set(red.members.map((m) => m.id));
    let ms = 0;
    for (let i = 0; i < 15 * 3600; i++) {
      w.step(1 / 60);
      w.events.length = 0;
      if (i === 0) hp0 = t.blueMain.s.hp;
      for (const m of w.missiles) if (m.id > ms) { ms = m.id; fired++; if (!seen) { seen = i / 60; first.push(seen); } }
      if (i % 30) continue;
      for (const m of red.members) if (alive.has(m.id) && m.status !== 'flying') {
        alive.delete(m.id);
        kills++;
        at.push(Math.hypot(m.pos.x - b0.x, m.pos.z - b0.z) / 1000);
        when.push(i / 60);
        gone++;
      }
      if (IZ === 'iz' && r === 0 && i % (INCE ? 120 : 600) === 0 && (!INCE || (i / 60 >= INCE && i / 60 <= INCE + 80))) {
        const m = f.members.find((x) => x.airborne);
        const e = red.members.find((x) => alive.has(x.id));
        if (m && e) {
          const rel = e.pos.clone().sub(m.pos);
          const R = rel.length();
          rel.divideScalar(R);
          console.log(`${String(i / 60).padStart(4)} sn  R ${(R / 1000).toFixed(1).padStart(5)} km  üsse ${(Math.hypot(e.pos.x - b0.x, e.pos.z - b0.z) / 1000).toFixed(0).padStart(3)}  M ${machOf(m).toFixed(2)} h ${Math.round(m.pos.y)} | hedef M ${machOf(e).toFixed(2)} h ${Math.round(e.pos.y)} | burun ${Math.round(Math.acos(Math.min(1, m.fwd.dot(rel))) * 57.3)}° kuyruk ${Math.round(Math.acos(Math.min(1, Math.max(-1, e.fwd.dot(rel)))) * 57.3)}° ${m.engine.afterburner ? 'AY' : '  '} n ${m.n.toFixed(1)} ${m.brain.status.slice(0, 80)}`);
        }
      }
      if (gone >= 4) break;
      if (!alive.size) break;
    }
    if (t.blueMain.s.hp < hp0 * 0.98) bombed++;
    losses += f.members.filter((m) => m.status !== 'flying' && m.status !== 'landed' && !m.alive).length;
  });
}
const med = (a: number[]) => (a.length ? [...a].sort((x, y) => x - y)[a.length >> 1] : NaN);
console.log(`${A} – ${B}, ${KM} km, ${RUNS} koşu: düşen ${kills}/${RUNS * 4} (üsse ortanca ${med(at).toFixed(0)} km kala/geçe, ${Math.round(med(when))}. sn), ilk füze ${Math.round(med(first))}. sn, füze ${fired}, kayıp ${losses}, üs vuruldu ${bombed}/${RUNS}`);
