// Çalıştırma: node tools/sim/calistir.mjs roket_isabet [koşu] [uçak …]
// Güdümsüz roketlerin yer hedefine isabeti ve uçuşu (2026-12-31): 2 uçaklık kol savunmasız bir madene taarruz eder; ölçülen, roketlerin
// hedefe uzaklığı (ortanca, %80), 30 m içine düşen pay, atıştan yere uçuş süresi ve en yüksek hız.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { SPECS } from '../../src/sim/aircraft/specs';

const RUNS = Number(process.argv[2] ?? 4);
const KINDS = process.argv.length > 3 ? process.argv.slice(3) : ['typhoon', 'p47d', 'il2'];
for (const SPEC of KINDS) {
  const lo = SPECS[SPEC].loadouts.find((l) => l.rocketCount > 0);
  if (!lo) { console.log(SPEC, 'roket yükü yok'); continue; }
  const miss: number[] = [];
  const air: number[] = [];
  let top = 0;
  for (let r = 0; r < RUNS; r++) {
    const w = new World();
    const t = theater(w, { forward: false });
    const base = t.blueMain.s.pos;
    const red = t.redMain.s.pos;
    const dir = new Vector3(red.x - base.x, 0, red.z - base.z).normalize();
    const spot = w.findSpot(0, 'mine', base.x + dir.x * 9000, base.z + dir.z * 9000, 0, 6000, 3, 0, true)!;
    const s = w.addStructure(0, 'mine', w.structureName(0, 'mine'), spot.x, spot.z, 0, true);
    const g = groundLevel(s.pos.x, s.pos.z);
    const start = s.pos.clone().addScaledVector(dir, 14000).setY(g + 1500);
    w.spawnAirborneFlight(1, SPEC, 2, start, 0, plan('attack', SPEC, { targetStructureId: s.id, altitude: g + 1500, loadoutId: lo.id }), t.redMain.s.airbase!);
    const born = new Map<object, number>();
    for (let i = 0; i < 60 * 420; i++) {
      const before = w.rockets.slice();
      w.step(1 / 60);
      for (const k of w.rockets) {
        if (!born.has(k)) born.set(k, w.time);
        top = Math.max(top, k.vel.length());
      }
      const live = new Set(w.rockets);
      for (const k of before) if (!live.has(k)) {
        miss.push(Math.hypot(k.pos.x - s.pos.x, k.pos.z - s.pos.z));
        air.push(w.time - born.get(k)!);
      }
      if (born.size && !w.rockets.length && !w.aircraft.some((a) => a.team === 1 && a.rocketCount > 0)) break;
      s.hp = s.def.hp;
    }
  }
  miss.sort((a, b) => a - b);
  air.sort((a, b) => a - b);
  const q = (a: number[], k: number) => (a.length ? a[Math.min(a.length - 1, Math.floor(a.length * k))] : NaN);
  console.log(`${SPEC.padEnd(9)} ${lo.name.padEnd(30)} roket ${String(miss.length).padStart(3)} | hedefe ortanca ${q(miss, 0.5).toFixed(0)} m, %80 ${q(miss, 0.8).toFixed(0)} m, 30 m içinde %${((100 * miss.filter((m) => m < 30).length) / Math.max(1, miss.length)).toFixed(0)} | uçuş ${q(air, 0.5).toFixed(2)} sn, en hızlı ${top.toFixed(0)} m/sn`);
}
