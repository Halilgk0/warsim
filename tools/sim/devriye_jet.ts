// Çalıştırma: node tools/sim/calistir.mjs devriye_jet [uçak] [koşu] [uzaklık km] [düşman|-] [iz] [irtifa=m] [yuk=kimlik]
// Devriyeye giden jet kolunun tırmanışı (2026-12-25): dört uçak üsten kalkar, bölgeye gider. Ölçülen: irtifaya varış süresi, yoldaki hız,
// kolun dağınıklığı (liderden en uzak kanat adamı), harcanan yakıt; düşman verilirse 150. saniyede karşıdan gelen dörtlü kolla sonuç.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { inSim } from '../../src/sim/rng';
import { plan, theater } from '../../src/sim/scenarios';
import { defaultLoadout, defaultPlan } from '../../src/sim/ai/missions';
import { newAirframe } from '../../src/sim/structures/airbase';
import { SPECS } from '../../src/sim/aircraft/specs';
import { machOf } from '../../src/sim/aircraft/flightModel';
import { TECH_BY_ID } from '../../src/sim/tech';

const [A = 'f100d', RUNS_ = '4', KM_ = '25', B = '-'] = process.argv.slice(2);
const opt = (k: string) => process.argv.find((a) => a.startsWith(k + '='))?.slice(k.length + 1);
const IZ = process.argv.includes('iz');
const RUNS = Number(RUNS_);
const KM = Number(KM_);
const s = SPECS[A];
const ALT = Number(opt('irtifa') ?? Math.min(11000, s.serviceCeiling ? s.serviceCeiling * 0.7 : 9000));
const med = (a: number[]) => (a.length ? [...a].sort((x, y) => x - y)[a.length >> 1] : NaN);
const upT: number[] = [];
const vClimb: number[] = [];
const spread: number[] = [];
const fuel: number[] = [];
let kills = 0;
let losses = 0;
let shots = 0;
let crash = 0;
const eng: number[] = [];
for (let r = 0; r < RUNS; r++) {
  const w = new World(300 + r);
  inSim(w, () => {
    const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
    const b0 = t.blueMain.s.pos.clone();
    for (const id of [...Object.keys(TECH_BY_ID)]) w.teams[0].research.done.add(id);
    for (let i = 0; i < 4; i++) t.blueMain.addAirframe(newAirframe(A, i));
    const dir = new Vector3(t.redMain.s.pos.x - b0.x, 0, t.redMain.s.pos.z - b0.z).normalize();
    const p = plan('cap', A);
    p.altitude = ALT;
    p.targetPos = b0.clone().addScaledVector(dir, KM * 1000).setY(0);
    p.stationTime = 1200;
    const yuk = opt('yuk') ?? defaultLoadout(s, 'cap', () => true, KM * 1000);
    const f = w.launchPackage(t.blueMain, p, [{ specId: A, count: 4, loadoutId: yuk }])[0];
    let start = -1;
    let up = -1;
    let sv = 0;
    let nv = 0;
    let red: ReturnType<World['spawnAirborneFlight']> | null = null;
    let engaged = -1;
    let ms = 0;
    let sp = 0;
    let ns = 0;
    let f0 = 0;
    for (let i = 0; i < 12 * 3600; i++) {
      w.step(1 / 60);
      w.events.length = 0;
      for (const m of w.missiles) if (m.id > ms) { ms = m.id; shots++; }
      if (i % 60) continue;
      const T = i / 60;
      const lead = f.leader();
      if (!lead) { if (T > 200) break; continue; }
      if (start < 0 && f.phase === 'enroute') { start = T; f0 = f.members.reduce((a, m) => a + m.fuel, 0); }
      const far = Math.max(...f.members.filter((m) => m.status === 'flying' && m.airborne).map((m) => m.pos.distanceTo(lead.pos)), 0);
      if (start >= 0 && up < 0 && !f.engaged) {
        sv += lead.speed; nv++;
        sp += far; ns++;
        if (lead.pos.y > ALT - 400) { up = T - start; fuel.push((f0 - f.members.reduce((a, m) => a + m.fuel, 0)) / 4); }
      }
      if (B !== '-' && !red && T >= 150) {
        const bp = defaultPlan(SPECS[B].role === 'bomber' ? 'levelBomb' : 'sweep', SPECS[B]);
        const from = b0.clone().addScaledVector(dir, 75000).setY(SPECS[B].role === 'bomber' ? 6500 : 7500);
        bp.altitude = from.y;
        bp.targetStructureId = t.blueMain.s.id;
        bp.targetPos = b0.clone();
        red = w.spawnAirborneFlight(1, B, 4, from, (Math.atan2(-dir.x, dir.z) * 180) / Math.PI, bp, t.redMain);
      }
      if (engaged < 0 && f.members.some((m) => m.brain.target)) engaged = T;
      if (IZ && r === 0 && i % 1200 === 0) {
        const e = red?.members.find((x) => x.status === 'flying');
        console.log(`${String(T).padStart(4)} sn ${f.phase.padEnd(8)} ` + f.members.map((m) => (m.status === 'flying' ? `${(m.pos.y / 1000).toFixed(1)}km ${Math.round(m.speed * 3.6)}km/sa M${machOf(m).toFixed(2)}${m.brain.target ? '*' : ''}` : m.status)).join(' | ') + ` dağınık ${(far / 1000).toFixed(1)} yakıt %${Math.round((lead.fuel / lead.fuelCap) * 100)}` + (e ? ` düşman ${(e.pos.distanceTo(lead.pos) / 1000).toFixed(0)} km` : '') + ` füze ${shots}`);
      }
      if (up >= 0 && B === '-') break;
      if (red && !red.members.some((m) => m.status === 'flying')) break;
      if (f.phase === 'landing' || f.phase === 'done') break;
    }
    if (up >= 0) upT.push(up);
    if (nv) vClimb.push((sv / nv) * 3.6);
    if (ns) spread.push(sp / ns / 1000);
    if (engaged >= 0) eng.push(engaged);
    if (red) kills += red.members.filter((m) => m.status !== 'flying' && m.status !== 'landed').length;
    losses += f.members.filter((m) => m.status !== 'flying' && m.status !== 'landed' && !m.alive).length;
    crash += f.members.filter((m) => !m.alive && /çakıl|yere|dağ|çarp/i.test(String((m as unknown as { cause?: string }).cause ?? ''))).length;
  });
}
console.log(`${A}, ${KM} km, ${ALT} m: irtifaya ${upT.length}/${RUNS} koşuda, ortanca ${Math.round(med(upT))} sn; tırmanışta hız ${Math.round(med(vClimb))} km/sa; dağınıklık ${med(spread).toFixed(1)} km; yakıt ${Math.round(med(fuel))} kg/uçak` + (B !== '-' ? `; ${B}: ilk hedef ${Math.round(med(eng))}. sn, düşen ${kills}/${RUNS * 4}, füze ${shots}, kayıp ${losses}` : `; kayıp ${losses}`));
