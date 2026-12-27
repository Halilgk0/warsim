// Çalıştırma: node tools/sim/calistir.mjs inis_yon [uçaklar virgülle] [adet] [yön sayısı] [uzaklık km] [irtifa m]
// Üsse her yönden dönen kollar: iniş denemelerinde pas geçme (nedenleriyle), kaza, inemeyen ve son inişe dek süre. Hızlı jet ilk
// yaklaşma noktasına piste ters yönden varınca son yaklaşmada toparlayamıyordu (2026-12-26, B-66B ve F-104A denemeleri).
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, sweep, theater } from '../../src/sim/scenarios';
import { SPECS } from '../../src/sim/aircraft/specs';
import { groundLevel } from '../../src/sim/terrain';

const ids = (process.argv[2] ?? 'b66b,tu14,b57b,canberra,il28,f104a,f100d,f8u2').split(',');
const count = Number(process.argv[3] ?? 4);
const dirs = Number(process.argv[4] ?? 8);
const km = Number(process.argv[5] ?? 30);
const alt = Number(process.argv[6] ?? 4000);
for (const id of ids) {
  let landed = 0, stuck = 0, crash = 0, total = 0;
  const why = new Map<string, number>();
  const times: number[] = [];
  const notes: string[] = [];
  for (let r = 0; r < dirs; r++) {
    const w = new World();
    const t = theater(w, { forward: false });
    const base = t.blueMain;
    const c = base.s.pos;
    const ang = (r / dirs) * Math.PI * 2 + 0.2;
    const p = new Vector3(c.x + Math.cos(ang) * km * 1000, 0, c.z + Math.sin(ang) * km * 1000);
    p.y = groundLevel(p.x, p.z) + alt;
    const hdg = (Math.atan2(c.x - p.x, -(c.z - p.z)) * 180) / Math.PI;
    const bomber = SPECS[id].role === 'bomber';
    const fl = w.spawnAirborneFlight(0, id, count, p, hdg, bomber ? plan('levelBomb', id, { targetPos: c.clone().setY(0), altitude: alt }) : plan('sweep', id, sweep(c.clone(), alt, 9000)), base);
    for (const m of fl.members) { m.fuel *= 0.45; m.jettisonOrdnance(); }
    fl.setPhase('rtb', w, 'deneme');
    let end = 0;
    for (let i = 0; i < 60 * 1800; i++) {
      w.step(1 / 60);
      w.events.length = 0;
      if (i % 30) continue;
      if (fl.members.every((m) => m.status !== 'flying')) break;
      end = w.time;
    }
    times.push(end / 60);
    for (const l of w.logs) {
      const m = /pas geçti \(([^)]*)\)/.exec(l.text);
      if (m) why.set(m[1], (why.get(m[1]) ?? 0) + 1);
    }
    for (const m of fl.members) {
      total++;
      if (m.status === 'recovered') landed++;
      else if (m.status === 'flying') { stuck++; notes.push(`${m.callsign} inemedi: ${m.brain.ops.stage}`); }
      else { crash++; notes.push(`${m.callsign}: ${w.logs.filter((l) => l.text.includes(m.callsign)).slice(-1).map((l) => l.text).join('')}`); }
    }
  }
  times.sort((a, b) => a - b);
  const n = [...why.values()].reduce((a, b) => a + b, 0);
  console.log(`${id.padEnd(12)} ${total} uçak: indi ${landed}, kaza ${crash}, inemedi ${stuck} | pas ${n}${n ? ` (${[...why].map(([k, v]) => `${k} ${v}`).join(', ')})` : ''} | son iniş ortanca ${times[times.length >> 1].toFixed(1)}, en geç ${times[times.length - 1].toFixed(1)} dk`);
  for (const x of notes.slice(0, 4)) console.log('   ' + x);
}
process.exit(0);
