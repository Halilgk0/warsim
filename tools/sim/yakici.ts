// Çalıştırma: node tools/sim/calistir.mjs yakici [uçak] [rakip] [koşu]
// Art yakıcı (2026-12-25): 1) kalkış ve ilk tırmanışta ağız, alev, hız çizelgesi; 2) 11 km'de Mach 0,85'ten hızlanma; 3) 4'e 4 dalaşta
// alevin yandığı süre payı, en yüksek Mach, yakılan yakıt ve sonuç.
import { World } from '../../src/sim/world';
import { dogfight, plan, sweep, theater } from '../../src/sim/scenarios';
import { newAirframe } from '../../src/sim/structures/airbase';
import { groundLevel } from '../../src/sim/terrain';
import { machOf } from '../../src/sim/aircraft/flightModel';

const A = process.argv[2] ?? 'f100d';
const B = process.argv[3] ?? 'mig15';
const RUNS = Number(process.argv[4] ?? 6);

{
  const w = new World();
  const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
  t.blueMain.addAirframe(newAirframe(A, 0));
  const p = plan('cap', A, sweep(t.blueMain.s.pos.clone().lerp(t.redRadar!.pos, 0.3), 3000));
  const f = w.launchPackage(t.blueMain, p, [{ specId: A, count: 1 }])[0];
  let started = -1;
  let next = 0;
  for (let i = 0; i < 240 * 60; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    const m = f.members[0];
    if (!m) continue;
    if (started < 0) started = i;
    const s = (i - started) / 60;
    if (s < next) continue;
    next = s < 6 ? next + 0.5 : next + 5;
    if (s > 110) break;
    console.log(`${s.toFixed(1).padStart(6)} sn  hız ${Math.round(m.speed * 3.6)}  yer ${Math.round(m.pos.y - groundLevel(m.pos.x, m.pos.z))} m  devir ${m.engine.spool.toFixed(2)} ağız ${(m.engine.nozzle ?? 0).toFixed(2)} alev ${(m.engine.flame ?? 0).toFixed(2)}  yakıt ${Math.round(m.fuel)} kg  ${m.brain.status}`);
  }
}
{
  let secs = 0;
  let ab = 0;
  let sup = 0;
  let top = 0;
  let burnt = 0;
  let kills = [0, 0];
  let lights = 0;
  const status = new Map<string, number>();
  for (let r = 0; r < RUNS; r++) {
    const w = new World();
    dogfight(w, [A, 4], [B, 4], { sep: 5000, blueAlt: 6000, redAlt: 6000 });
    const mine = w.aircraft.filter((x) => x.team === 0);
    const f0 = mine.map((x) => x.totalFuel);
    const was = mine.map(() => false);
    for (let i = 0; i < 420 * 60; i++) {
      w.step(1 / 60);
      w.events.length = 0;
      mine.forEach((m, k) => {
        if (!m.airborne) return;
        const on = m.engine.afterburner;
        if (on && !was[k]) lights++;
        was[k] = on;
        if (i % 6) return;
        secs += 0.1;
        if (on) ab += 0.1;
        const M = machOf(m);
        if (M > 1) sup += 0.1;
        top = Math.max(top, M);
        const st = (m.brain.status || '-').split(':')[0];
        status.set(st, (status.get(st) ?? 0) + 0.1);
      });
      if (w.aircraft.every((x) => x.status !== 'flying' || x.team === 0) || w.aircraft.every((x) => x.status !== 'flying' || x.team === 1)) break;
    }
    mine.forEach((m, k) => (burnt += f0[k] - m.totalFuel));
    for (const l of w.logs) if (l.cat === 'kill') kills[l.team ?? 0]++;
  }
  console.log(`\n${A} – ${B}, 4'e 4, ${RUNS} koşu: düşürme ${kills[0]} – ${kills[1]}; alev payı %${((100 * ab) / secs).toFixed(0)}, ses üstü %${((100 * sup) / secs).toFixed(0)}, en yüksek Mach ${top.toFixed(2)}, uçak başına yakıt ${Math.round(burnt / RUNS / 4)} kg, yakış/uçak ${(lights / RUNS / 4).toFixed(1)}`);
  console.log([...status].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => `${k} %${((100 * v) / secs).toFixed(0)}`).join(' | '));
}
