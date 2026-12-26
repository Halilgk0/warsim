// Çalıştırma: node tools/sim/calistir.mjs fuze_atis [hedef] [atan] [atış başına deneme] [füze]
// Güdümlü füzenin atış alanı (2026-12-25): pilot kararı yok, füze belirli uzaklık ve açıdan doğrudan atılır; hedef düz uçar, 3 G döner,
// füzeyi görüp azami G ile kırar ya da gazı keser. Tablo: patlayan (tapa) ve düşen/ağır hasarlı oranı, irtifaya göre.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { landCenter, plan, sweep, theater } from '../../src/sim/scenarios';
import { launchMissile, missileRange } from '../../src/sim/missiles';
import { MISSILES } from '../../src/sim/aircraft/stores';
import { rnd } from '../../src/sim/rng';

const [TG = 'mig15', SH = 'f100d', NTRY = '16', FUZE = 'aim9b'] = process.argv.slice(2);
const DEF = MISSILES[FUZE as keyof typeof MISSILES];
const DEG = Math.PI / 180;
function shot(alt: number, R: number, aspect: number, mode: string): { burst: boolean; dead: boolean; why: string; mach: number; t: number } {
  const w = new World();
  const t = theater(w, { forward: false });
  const c = landCenter();
  const f = w.spawnAirborneFlight(1, TG, 1, new Vector3(c.x, alt, c.z), 90, plan('sweep', TG, sweep(new Vector3(c.x + 30000, alt, c.z), alt, 9000)), t.redMain);
  const tg = f.members[0];
  for (let i = 0; i < 60; i++) w.step(1 / 60);
  // Atan: hedefin arkasında, istenen açıyla, burnu hedefte, hedeften ~80 m/sn hızlı
  const back = tg.fwd.clone().negate().applyAxisAngle(new Vector3(0, 1, 0), aspect * DEG * (rnd() < 0.5 ? -1 : 1));
  const sp = tg.pos.clone().addScaledVector(back, R);
  sp.y -= R * 0.03;
  const g = w.spawnAirborneFlight(0, SH, 1, sp, 90, { ...plan('sweep', SH, sweep(c, alt, 9000)), loadoutId: 'aim9' }, t.blueMain);
  const me = g.members[0];
  me.pos.copy(sp);
  me.fwd.copy(tg.pos).sub(sp).normalize();
  me.speed = tg.speed + 80;
  const m = launchMissile(w, me, DEF, tg, sp);
  let top = 0;
  // Hedefin manevrası: hız vektörü doğrudan çevrilir (pilotun yapay zekâsı değil), motor gücü istenen değerde tutulur
  const axis = new Vector3(0, 1, 0);
  const side = rnd() < 0.5 ? -1 : 1;
  const v0 = tg.speed;
  const dir = tg.fwd.clone();
  let burst = false;
  for (let i = 0; i < 40 * 60; i++) {
    const time = i / 60;
    let G = 1;
    if (mode === '3G') G = 3;
    if (mode === 'kırar' && time > 1) G = Math.min(6.5, tg.spec.nMax);
    const om = (9.81 * Math.sqrt(Math.max(0, G * G - 1))) / Math.max(tg.speed, 80);
    dir.applyAxisAngle(axis, side * om / 60);
    w.step(1 / 60);
    if (tg.status === 'flying') {
      tg.fwd.copy(dir);
      tg.speed = v0;
      tg.n = G;
      tg.engine.spool = mode === 'gaz' && time > 1 ? 0.15 : 0.95;
    }
    if (w.missiles.includes(m)) top = Math.max(top, m.vel.length() / 310);
    for (const e of w.events) if (e.kind === 'missileBurst') burst = true;
    w.events.length = 0;
    if (!w.missiles.length) break;
  }
  const t1 = m.t;
  for (let i = 0; i < 20 * 60 && tg.status === 'flying'; i++) w.step(1 / 60);
  return { burst, dead: tg.status !== 'flying' || tg.damage.engine > 0.5, why: burst ? 'patladı' : (m.loss ?? '?'), mach: top, t: t1 };
}
const N = Number(NTRY);
console.log(`${SH} → ${TG}, atış başına ${N} deneme: patlayan% / düşen%`);
for (const alt of [2000, 6000, 11000]) {
  const far = missileRange(DEF, alt);
  for (const mode of ['düz', '3G', 'kırar', 'gaz']) {
    const cells: string[] = [];
    for (const [R, a] of [[1100, 5], [1800, 5], [Math.round(far * 0.75), 5], [Math.round(far), 5], [1800, 35], [1800, 60]] as const) {
      let b = 0, k = 0;
      const why = new Map<string, number>();
      for (let i = 0; i < N; i++) {
        const r = shot(alt, R, a, mode);
        if (r.burst) b++;
        else why.set(r.why, (why.get(r.why) ?? 0) + 1);
        if (r.dead) k++;
      }
      const main = [...why].sort((x, y) => y[1] - x[1])[0];
      cells.push(`${R}m/${a}°: ${Math.round((100 * b) / N)}/${Math.round((100 * k) / N)}${main ? ' ' + main[0] : ''}`);
    }
    console.log(`${alt} m ${mode.padEnd(6)} ${cells.join('  |  ')}`);
  }
}
