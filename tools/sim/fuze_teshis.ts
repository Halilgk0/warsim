// Çalıştırma: node tools/sim/calistir.mjs fuze_teshis [uçak] [rakip] [koşu] [saniye] [yük]
// Füze taşıyan avcının dalaşta nerede vakit geçirdiği: evre, hedefe uzaklık × hedefin kuyruğuna göre konum, hız ve irtifa.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { landCenter, plan, sweep, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';

const [A = 'f8u2', B = 'mig15', RUNS = '3', SECS = '300', LOAD = 'aim9'] = process.argv.slice(2);
const phase = new Map<string, number>();
const grid = new Map<string, number>();
const st = new Map<string, number>();
let n = 0, v = 0, y0 = 0, vb = 0, yb = 0, gA = 0, gB = 0, fired = 0, kills = 0, lost = 0, hard = 0;
for (let r = 0; r < Number(RUNS); r++) {
  const w = new World();
  const t = theater(w, { forward: false });
  const c = landCenter();
  const y = groundLevel(c.x, c.z) + 7000;
  w.spawnAirborneFlight(0, A, 4, new Vector3(c.x - 4500, y, c.z), 90, { ...plan('sweep', A, sweep(c, y, 12000)), loadoutId: LOAD }, t.blueMain);
  w.spawnAirborneFlight(1, B, 4, new Vector3(c.x + 4500, y, c.z + 1500), 270, plan('sweep', B, sweep(c, y, 9000)), t.redMain);
  const seen = new Set<number>();
  let li = 0;
  for (let i = 0; i < Number(SECS) * 60; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    for (const m of w.missiles) if (!seen.has(m.id)) { seen.add(m.id); fired++; }
    for (; li < w.logs.length; li++) if (w.logs[li].cat === 'kill') { if (w.logs[li].team === 0) kills++; else lost++; }
    if (i % 30) continue;
    for (const a of w.aircraft) {
      if (a.team !== 0 || a.status !== 'flying') continue;
      const b = a.brain;
      n++;
      v += a.speed; y0 += a.pos.y; gA += Math.abs(a.n);
      const key = b.threat ? 'tehdit' : b.cover ? 'kapak' : b.target ? b.combat.phase : 'yok';
      phase.set(key, (phase.get(key) ?? 0) + 1);
      const s = (b.status ?? '').replace(/\(.*/, '').replace(/[0-9.,]+/g, '').trim().slice(0, 46);
      st.set(s, (st.get(s) ?? 0) + 1);
      const tg = b.target;
      if (!tg) continue;
      const rel = tg.pos.clone().sub(a.pos);
      const R = rel.length();
      const tail = tg.fwd.dot(rel) / Math.max(R, 1);
      vb += tg.speed; yb += tg.pos.y; gB += Math.abs(tg.n);
      if (Math.abs(tg.n) > 3.4) hard++;
      const k = `${R < 900 ? '<0,9' : R < 2000 ? '0,9–2' : R < 4000 ? '2–4' : '>4'} km | ${tail > 0.7 ? 'arka' : tail > 0.3 ? 'arka yan' : tail > -0.5 ? 'yan' : 'ön'}`;
      grid.set(k, (grid.get(k) ?? 0) + 1);
    }
  }
}
const top = (m: Map<string, number>, k = 14) => [...m].sort((a, b) => b[1] - a[1]).slice(0, k).map(([x, c]) => `${x}: %${Math.round((100 * c) / n)}`).join('\n  ');
console.log(`${A} (${LOAD}) – ${B}: ${RUNS} × ${SECS} sn; atılan ${fired}, düşürülen ${kills}, kayıp ${lost}`);
console.log(`hız ${Math.round((v / n) * 3.6)} / hedef ${Math.round((vb / n) * 3.6)} km/sa, irtifa ${Math.round(y0 / n)} / ${Math.round(yb / n)} m, G ${(gA / n).toFixed(1)} / ${(gB / n).toFixed(1)}, hedef sert dönüyor %${Math.round((100 * hard) / n)}`);
console.log('evre\n  ' + top(phase));
console.log('konum\n  ' + top(grid, 16));
console.log('durum\n  ' + top(st, 16));
