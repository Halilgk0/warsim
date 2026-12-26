// Çalıştırma: node tools/sim/calistir.mjs kalkis_boyu [hepsi|bombaci|uçak,uçak] [yakıt oranı]
// Kalkış koşusunun boyu: tam depoyla (ya da verilen oranla) her hazır yükte tekerlerin kesildiği yer; uçak başına en uzunu, pistin
// sonuna kalan yolla (eksi: pisti aşmış) ve ayrılma hızının tutunma hızına oranıyla. 2026-12-27.
import { World } from '../../src/sim/world';
import { plan, sweep, theater } from '../../src/sim/scenarios';
import { newAirframe, RUNWAY_HALF } from '../../src/sim/structures/airbase';
import { SPECS } from '../../src/sim/aircraft/specs';
import { stallSpeed } from '../../src/sim/aircraft/flightModel';
import type { MissionType } from '../../src/sim/ai/missions';
import { TECH } from '../../src/sim/tech';

const pick = process.argv[2] ?? 'hepsi';
const fuel = Number(process.argv[3] ?? 1);
const flyable = Object.keys(SPECS).filter((k) => !(SPECS[k] as { future?: boolean }).future && (SPECS[k] as { playable?: boolean }).playable !== false);
const ids = pick === 'hepsi' ? flyable : pick === 'bombaci' ? flyable.filter((k) => SPECS[k].role === 'bomber') : pick.split(',');
const rows: { left: number; text: string }[] = [];
for (const id of ids) {
  const s = SPECS[id];
  const w = new World();
  const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
  const ab = t.blueMain;
  // Araştırma açık: izinsiz yükü launchPackage sessizce standartla değiştirir, ağır yükler denenmeden geçerdi
  const R = w.teams[0].research;
  for (const x of TECH) R.done.add(x.id);
  R.version++;
  const type: MissionType = s.role === 'bomber' ? 'levelBomb' : s.role === 'diveBomber' ? 'diveBomb' : s.role === 'attacker' ? 'attack' : 'cap';
  const target = t.redRadar!;
  let worst = { left: Infinity, text: `${id}: kalkmadı` };
  for (const lo of s.loadouts) {
    ab.addAirframe(newAirframe(id, 0));
    const before = new Set(w.aircraft.map((a) => a.id));
    const p = type === 'cap' ? plan('cap', id, sweep(ab.s.pos.clone().lerp(target.pos, 0.3), 3000)) : plan(type, id, { targetStructureId: target.id, targetPos: target.pos.clone(), altitude: 5000 });
    (p as { loadoutId?: string }).loadoutId = lo.id;
    w.launchPackage(ab, p, [{ specId: id, count: 1, fuelFrac: fuel, loadoutId: lo.id }]);
    for (let i = 0; i < 60 * 300; i++) {
      w.step(1 / 60);
      w.events.length = 0;
      const a = w.aircraft.find((x) => !before.has(x.id) && x.team === 0 && x.status === 'flying');
      if (!a || a.onGround || a.brain.ops.mode !== 'climbout') continue;
      const u = ab.toRunway(a.pos.x, a.pos.z).u * ab.departureSign();
      const left = RUNWAY_HALF - u;
      if (left < worst.left) worst = { left, text: `${id.padEnd(12)} koşu ${Math.round(u + RUNWAY_HALF - 70).toString().padStart(5)} m, pist sonuna ${Math.round(left).toString().padStart(5)} m | ${Math.round(a.speed * 3.6)} km/sa = ${(a.speed / stallSpeed(a)).toFixed(2)} Vs, ${(a.mass / 1000).toFixed(1)} t, ${lo.name}` };
      a.status = 'recovered';
      break;
    }
  }
  rows.push(worst);
}
rows.sort((a, b) => a.left - b.left);
for (const r of rows) console.log(r.text);
process.exit(0);
