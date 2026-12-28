// Çalıştırma: node tools/sim/calistir.mjs govde_acisi [uçak,uçak|hepsi] [seri=dosya.json]
// seri: yere yakın karelerin gövde açısı ve teker yüksekliği; kuyruğun piste değip değmediğini tools/ucak/takim.mjs --pay ölçer.
// Kalkış ve inişte görünen gövde açısı (2026-12-26, kullanıcı: "sanki piste vakumlanmışlar, birden açı değiştirip kalkıyorlar"): uçuş
// yolunun eğimi + ac.tiltDeg (ops.ts stepTilt). Uçak ana üsten kalkar; ayrıca havadan gelip iner. Her uçak için en büyük tek adımlık
// atlama (derece), 0,1 sn'lik en hızlı değişim (derece/sn), tekerler kesildiği andaki burun açısı, ilk 5 sn'deki en çok G ve teker
// koyduktan sonra burnun inme süresi. Tek adımda 0,3° üstü atlama "!" ile işaretlenir.
import { writeFileSync } from 'node:fs';
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, sweep, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { newAirframe } from '../../src/sim/structures/airbase';
import { SPECS } from '../../src/sim/aircraft/specs';
import { gearHeight } from '../../src/sim/aircraft/flightModel';
import type { Aircraft } from '../../src/sim/aircraft/aircraft';
import type { MissionType } from '../../src/sim/ai/missions';

const flyable = Object.keys(SPECS).filter((k) => !(SPECS[k] as { future?: boolean }).future && (SPECS[k] as { playable?: boolean }).playable !== false);
const arg = process.argv[2] ?? 'f100d,f8u2,a4b,f86f,me262,b57b,tu14,b29,b17g,lancaster,spitfire9,p51d,ju87b,il2';
const ids = arg === 'hepsi' ? flyable : arg.split(',');

const body = (a: Aircraft): number => a.pitchDeg + a.tiltDeg;
const seriOut = process.argv.find((x) => x.startsWith('seri='))?.slice(5);
/** Uçak başına [an (sn, tekerler kesilince ya da değince 0), gövde açısı, teker yüksekliği (m)]; kalkış ve iniş ayrı. */
const seri: Record<string, { up: [number, number, number][]; dn: [number, number, number][] }> = {};

class Track {
  prev = NaN;
  hist: number[] = [];
  jump = 0;
  rate = 0;
  add(v: number): void {
    if (!Number.isNaN(this.prev)) this.jump = Math.max(this.jump, Math.abs(v - this.prev));
    this.prev = v;
    this.hist.push(v);
    if (this.hist.length > 7) this.hist.shift();
    if (this.hist.length === 7) this.rate = Math.max(this.rate, Math.abs(this.hist[6] - this.hist[0]) * 10);
  }
}

let bad = 0;
for (const id of ids) {
  const s = SPECS[id];
  seri[id] = { up: [], dn: [] };
  // Kalkış
  const w = new World();
  const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
  t.blueMain.addAirframe(newAirframe(id, 0));
  const type: MissionType = s.role === 'bomber' ? 'levelBomb' : s.role === 'diveBomber' ? 'diveBomb' : s.role === 'attacker' ? 'attack' : 'cap';
  const p = type === 'cap' ? plan('cap', id, sweep(t.blueMain.s.pos.clone().lerp(t.redRadar!.pos, 0.3), 3000)) : plan(type, id, { targetStructureId: t.redRadar!.id });
  const f = w.launchPackage(t.blueMain, p, [{ specId: id, count: 1 }])[0];
  const up = new Track();
  let off = 0, g = 0, run = 0, since = 0;
  for (let i = 0; i < 60 * 240; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    const a = f.members[0];
    if (!a) continue;
    if (a.brain.ops.mode === 'none') break;
    up.add(body(a));
    const wh = a.pos.y - groundLevel(a.pos.x, a.pos.z) - gearHeight(s);
    if (i % 3 === 0 && wh < 8) seri[id].up.push([since, body(a), Math.max(wh, 0)]);
    if (a.onGround) run += a.speed / 60;
    else {
      if (!since) off = body(a);
      since += 1 / 60;
      if (since < 5) g = Math.max(g, a.n);
    }
  }
  // İniş
  const w2 = new World();
  const b = theater(w2, { forward: false }).blueMain;
  const c = b.s.pos;
  const hold = b.holdAltitude(0);
  const fl = w2.spawnAirborneFlight(0, id, 1, new Vector3(c.x + 9000, hold, c.z + 3000), 270, plan('cap', id, { targetPos: c.clone(), altitude: hold }), b);
  const a = fl.members[0];
  a.brain.beginLanding(b);
  const dn = new Track();
  let touch = NaN, down = NaN, t0 = 0;
  for (let i = 0; i < 60 * 1200 && a.status === 'flying'; i++) {
    w2.step(1 / 60);
    w2.events.length = 0;
    const low = a.pos.y - groundLevel(a.pos.x, a.pos.z) - gearHeight(s) < 60;
    if (low && (a.brain.ops.stage === 'flare' || a.onGround)) dn.add(body(a));
    const wl = a.pos.y - groundLevel(a.pos.x, a.pos.z) - gearHeight(s);
    if (i % 3 === 0 && wl < 8) seri[id].dn.push([Number.isNaN(t0 || NaN) ? -1 : w2.time - t0, body(a), Math.max(wl, 0)]);
    if (a.onGround && Number.isNaN(touch)) { touch = body(a); t0 = w2.time; }
    if (a.onGround && Number.isNaN(down) && (s.tailDragger ? body(a) > 5 : body(a) < 0.5)) down = w2.time - t0;
  }
  const flag = up.jump > 0.3 || dn.jump > 0.3 || a.status !== 'recovered';
  if (flag) bad++;
  console.log(`${flag ? '!' : ' '} ${id.padEnd(14)} kalkış: koşu ${run.toFixed(0).padStart(5)} m, ayrılırken ${off.toFixed(1).padStart(5)}°, en hızlı ${up.rate.toFixed(1).padStart(4)}°/sn, atlama ${up.jump.toFixed(2)}°, ${g.toFixed(2)} G`
    + `   iniş (${a.status}): değerken ${touch.toFixed(1).padStart(5)}°, en hızlı ${dn.rate.toFixed(1).padStart(4)}°/sn, atlama ${dn.jump.toFixed(2)}°, burun/kuyruk indi ${Number.isNaN(down) ? '-' : down.toFixed(1)} sn`);
}
if (seriOut) writeFileSync(seriOut, JSON.stringify(seri));
console.log(bad ? `sorunlu: ${bad}` : 'hepsi yumuşak');
