// Çalıştırma: node tools/sim/calistir.mjs kalkis [bombaci|hepsi|uçak,uçak] [yakıt oranı] [adet]
// Kalkış ve ilk tırmanış (2026-12-14): uçaklar varsayılan yükle, tam depoyla (ya da verilen oranla) ana üsten kalkar; bombardıman
// 124 km'deki radara yatay bombardımana, pike ve taarruz uçağı kendi görevine, avcı devriyeye. Her uçak için yerden kesildikten sonra
// 220 m (ilk tırmanışın sonu) ve 1.000 m yerden yüksekliğe kaç saniyede çıkıldığı, havada en düşük hız / tutunma hızı, ilk 12 dk'da
// düşen. Eskiden yüklü He 111, Do 217, B-17, Il-4, Pe-8, Lancaster ve B-29 tutunma hızına düşüp alçakta asılı kalıyor, dördü de
// yere iniyordu (ops.ts climbout, pilot.ts speedHoldGrad). Varsayılan: bütün bombardıman uçakları, tam depo, 4'lü kol.
import { World } from '../../src/sim/world';
import { plan, sweep, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { newAirframe } from '../../src/sim/structures/airbase';
import { SPECS } from '../../src/sim/aircraft/specs';
import { stallSpeed } from '../../src/sim/aircraft/flightModel';
import type { MissionType } from '../../src/sim/ai/missions';

const pick = process.argv[2] ?? 'bombaci';
const fuel = process.argv[3] ? Number(process.argv[3]) : undefined;
const N = Number(process.argv[4] ?? 4);
const flyable = Object.keys(SPECS).filter((k) => !(SPECS[k] as { future?: boolean }).future && (SPECS[k] as { playable?: boolean }).playable !== false);
const ids = pick === 'hepsi' ? flyable : pick === 'bombaci' ? flyable.filter((k) => SPECS[k].role === 'bomber') : pick.split(',');

let totalCrash = 0;
for (const id of ids) {
  const s = SPECS[id];
  const w = new World();
  const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
  const target = t.redRadar!;
  for (let i = 0; i < N; i++) t.blueMain.addAirframe(newAirframe(id, 0));
  const type: MissionType = s.role === 'bomber' ? 'levelBomb' : s.role === 'diveBomber' ? 'diveBomb' : s.role === 'attacker' ? 'attack' : 'cap';
  const p = type === 'cap'
    ? plan('cap', id, sweep(t.blueMain.s.pos.clone().lerp(target.pos, 0.3), 3000))
    : plan(type, id, { targetStructureId: target.id });
  const f = w.launchPackage(t.blueMain, p, [{ specId: id, count: N, fuelFrac: fuel }])[0];
  const rec = new Map<number, { lift: number; t220: number; t1000: number; minR: number }>();
  for (let sec = 0; sec < 12 * 60 && w.flights.includes(f); sec++) {
    for (let i = 0; i < 60; i++) w.step(1 / 60);
    w.events.length = 0;
    for (const m of f.members) {
      if (m.onGround) continue;
      let r = rec.get(m.id);
      if (!r) rec.set(m.id, (r = { lift: sec, t220: -1, t1000: -1, minR: 9 }));
      const agl = m.pos.y - groundLevel(m.pos.x, m.pos.z);
      if (r.t220 < 0 && agl > 220) r.t220 = sec - r.lift;
      if (r.t1000 < 0 && agl > 1000) r.t1000 = sec - r.lift;
      if (sec - r.lift > 3 && r.t1000 < 0) r.minR = Math.min(r.minR, m.speed / stallSpeed(m));
    }
  }
  const crash = w.logs.filter((l) => /çakıldı|düştü|terk/.test(l.text)).length;
  totalCrash += crash;
  const rs = [...rec.values()];
  const avg = (k: 't220' | 't1000') => {
    const ok = rs.filter((r) => r[k] >= 0);
    return ok.length === rs.length && rs.length ? String(Math.round(ok.reduce((a, r) => a + r[k], 0) / ok.length)) : '-';
  };
  const minR = rs.length ? Math.min(...rs.map((r) => r.minR)) : 0;
  console.log(`${id.padEnd(12)} ${s.role.padEnd(10)} yük ${String(f.plan.loadoutId ?? '-').padEnd(11)} 220 m ${avg('t220').padStart(4)} sn  1000 m ${avg('t1000').padStart(4)} sn  havada en düşük ${minR.toFixed(2)} Vs  düşen ${crash}/${N}`);
}
console.log(`toplam düşen: ${totalCrash}`);
