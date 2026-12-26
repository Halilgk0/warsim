// Çalıştırma: node tools/sim/calistir.mjs yakici_sik [uçak] [rakip] [koşu] [--neden]
// Art yakıcının açılıp kapanma sıklığı (2026-12-26, kullanıcı: "çok hızlı açılıp kapanıyor"): 4'e 4 dalaşta ve füzeli önlemede her yanışın
// ve her aranın süresi, dakikadaki yakış sayısı.
import { World } from '../../src/sim/world';
import { dogfight } from '../../src/sim/scenarios';

const A = process.argv[2] ?? 'f100d';
const B = process.argv[3] ?? 'mig15';
const RUNS = Number(process.argv[4] ?? 6);

const pct = (a: number[], q: number) => (a.length ? [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(q * a.length))] : 0);
const on: number[] = [];
const off: number[] = [];
let secs = 0;
let lit = 0;
const kills = [0, 0];
/** Kısa yanışların (5 sn'den az) başında ve sonunda pilotun ne yaptığı (--neden). */
const WHY = process.argv.includes('--neden');
const why = new Map<string, number>();
const clean = (t: string) => t.replace(/[:(].*$/, '').replace(/[0-9.,]+/g, '#').trim();
for (let r = 0; r < RUNS; r++) {
  const w = new World();
  dogfight(w, [A, 4], [B, 4], { sep: 5000, blueAlt: 6000, redAlt: 6000 });
  const mine = w.aircraft.filter((x) => x.team === 0);
  const st = mine.map(() => ({ on: false, t: -1, b: false, bt: 0, why: '' }));
  for (let i = 0; i < 420 * 60; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    mine.forEach((m, k) => {
      if (!m.airborne || m.status !== 'flying') return;
      secs += 1 / 60;
      if (WHY && m.burner.on !== st[k].b) {
        const now = `${clean(m.brain.status)}${m.controls.airBrake ? ' [fren]' : ''} gaz ${m.controls.throttle.toFixed(1)}`;
        if (st[k].b && w.time - st[k].bt < 6.5) why.set(`${st[k].why} → ${now}`, (why.get(`${st[k].why} → ${now}`) ?? 0) + 1);
        st[k].b = m.burner.on;
        st[k].bt = w.time;
        st[k].why = now;
      }
      const f = (m.engine.flame ?? 0) > 0.05;
      if (f) lit += 1 / 60;
      if (f !== st[k].on) {
        if (st[k].t >= 0) (st[k].on ? on : off).push(w.time - st[k].t);
        st[k].on = f;
        st[k].t = w.time;
      }
    });
    if (w.aircraft.every((x) => x.status !== 'flying' || x.team === 0) || w.aircraft.every((x) => x.status !== 'flying' || x.team === 1)) break;
  }
  for (const l of w.logs) if (l.cat === 'kill') kills[l.team ?? 0]++;
}
const f = (a: number[]) => `n ${a.length}, %10 ${pct(a, 0.1).toFixed(1)}, ortanca ${pct(a, 0.5).toFixed(1)}, %90 ${pct(a, 0.9).toFixed(1)} sn; 5 sn'den kısa %${a.length ? Math.round((100 * a.filter((x) => x < 5).length) / a.length) : 0}`;
console.log(`${A} – ${B}, ${RUNS} koşu: düşürme ${kills[0]}–${kills[1]}; uçak başına dakikada ${((60 * on.length) / secs).toFixed(2)} yakış, alev payı %${Math.round((100 * lit) / secs)}`);
console.log(`  yanış: ${f(on)}`);
console.log(`  ara:   ${f(off)}`);
for (const [t, n] of [...why].sort((a, b) => b[1] - a[1]).slice(0, 14)) console.log(String(n).padStart(4), t);
