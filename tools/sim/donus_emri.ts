// Çalıştırma: node tools/sim/calistir.mjs donus_emri [koşu] [bizim] [düşman]
// Dönüşteki avcı koluna yeni hava hedefi (2026-12-12, oyuncu bildirimi #89; world.redirectFlight). İki bölüm:
//  1. Denetimler: bekleme paterninden çevirme, azalan yakıt ve mermi, bombalı avcı, geri çağrılan önleme, ödülün bir kez verilmesi.
//  2. Etki: 4'e 4 dövüş sürerken 25 km öteden dönen 4 avcı çevrilince ve çevrilmeyince düşürme, kayıp, dönenlerin yakıtı.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { SPECS } from '../../src/sim/aircraft/specs';
import { GUIDED_RESERVE, type FlightGroup } from '../../src/sim/ai/flightGroup';

const RUNS = Number(process.argv[2] ?? 8);
const OURS = process.argv[3] ?? 'spitfire9';
const THEIRS = process.argv[4] ?? 'p51d';
let ok = 0;
let bad = 0;
const t = (name: string, c: boolean, x: unknown = '') => { if (c) ok++; else bad++; console.log(c ? '  ✓' : '  ✗ KALDI', name, x); };

function setup(fight = true) {
  const w = new World();
  const th = theater(w, { forward: false });
  const base = th.blueMain.s.pos;
  const red = th.redMain.s.pos;
  const dir = new Vector3(red.x - base.x, 0, red.z - base.z).normalize();
  const at = (km: number, alt: number) => { const p = base.clone().addScaledVector(dir, km * 1000); return p.setY(groundLevel(p.x, p.z) + alt); };
  const hdg = (Math.atan2(dir.x, -dir.z) * 180) / Math.PI;
  const mid = at(35, 0);
  const enemy = w.spawnAirborneFlight(1, THEIRS, 4, at(40, 4300), hdg + 180, plan('sweep', THEIRS, { targetPos: mid.clone(), altitude: 4300 }), th.redMain);
  const ally = fight ? w.spawnAirborneFlight(0, OURS, 4, at(30, 4000), hdg, plan('sweep', OURS, { targetPos: mid.clone(), altitude: 4000 }), th.blueMain) : null;
  return { w, th, at, hdg, enemy, ally, base };
}
const run = (w: World, s: number, each?: () => boolean | void) => { for (let i = 0; i < s * 60; i++) { w.step(1 / 60); w.events.length = 0; if (i % 30 === 0 && each?.()) return; } };
const patrol = (s: ReturnType<typeof setup>, km: number, fuel = 0.6, kind = OURS): FlightGroup =>
  s.w.spawnAirborneFlight(0, kind, 4, s.at(km, 3500), s.hdg + 180, plan('cap', kind, { targetPos: s.at(km, 0), altitude: 3500, fuelFrac: fuel }), s.th.blueMain);

console.log('1) denetimler');
{
  const s = setup();
  const fl = patrol(s, 8);
  fl.setPhase('egress', s.w, 'devriye süresi doldu');
  run(s.w, 120, () => fl.phase === 'landing' && fl.alive.filter((m) => m.brain.ops.mode === 'landing').length === 4);
  const st = fl.alive.map((m) => m.brain.ops.stage);
  const tgt = s.enemy.alive[0];
  const can = fl.alive.filter((m) => !s.w.redirectBlockOf(m, tgt)).length;
  const n = s.w.redirectFlight(fl, tgt);
  const base = s.th.blueMain;
  t('bekleme paterninden çevrildi', n === can && n > 0, `${n}/4 (${st.join(', ')})`);
  t('iniş sırasından çıktılar', fl.alive.filter((m) => !m.brain.detached).every((m) => m.brain.ops.mode === 'none' && !base.landingQueue.includes(m.id) && !base.approaching.includes(m.id)));
  const d = (m: { pos: Vector3 }) => Math.hypot(m.pos.x - s.base.x, m.pos.z - s.base.z) / 1000;
  const d0 = fl.alive.map(d);
  run(s.w, 100);
  t('düşmana gidiyorlar', fl.phase === 'action' && fl.alive.every((m, i) => d(m) > d0[i] + 5), fl.alive.map((m, i) => `${d0[i].toFixed(0)} → ${d(m).toFixed(0)} km`).join(', '));
  run(s.w, 60 * 40, () => fl.phase === 'done');
  t('kol işini bitirip indi', fl.phase === 'done', `${fl.phase}, inen ${fl.landed}, kayıp ${fl.stats.losses}, düşürme ${fl.stats.kills}`);
}
{
  // Alçalırken görülüp gözden kaybolan hedef: kol geriye dönerken ve ararken irtifasını korur
  const s = setup(false);
  const fl = patrol(s, 12);
  fl.setPhase('egress', s.w, 'devriye süresi doldu');
  run(s.w, 1);
  s.w.redirectFlight(fl, s.enemy.alive[0]);
  fl.track.vel.y = -10;
  for (const m of s.enemy.members) m.pos.addScaledVector(new Vector3(s.enemy.alive[0].pos.x - s.base.x, 0, s.enemy.alive[0].pos.z - s.base.z).normalize(), 70000);
  const y0 = fl.leader()!.pos.y;
  let low = Infinity;
  run(s.w, 120, () => { low = Math.min(low, fl.leader()?.pos.y ?? Infinity); });
  t('dönerken ve ararken alçalmıyor', low > y0 - 400, `${Math.round(y0)} → en az ${Math.round(low)} m`);
}
{
  const s = setup();
  const fl = patrol(s, 14);
  const [a, b] = fl.members;
  a.fuel = s.w.fuelToReturn(a.spec, 14000) + 5;
  b.gunAmmo.fill(0);
  fl.setPhase('egress', s.w, 'devriye süresi doldu');
  run(s.w, 2);
  const tgt = s.enemy.alive[0];
  const n = s.w.redirectFlight(fl, tgt);
  t('yakıtı ve mermisi yetmeyen iki uçak gitmez', n === 2 && a.brain.detached && b.brain.detached, `${n}; ${a.brain.detachReason}, ${b.brain.detachReason}`);
  t('lider giden uçaklardan', fl.leader() === fl.members[2]);
  run(s.w, 60 * 12, () => a.status !== 'flying' && b.status !== 'flying');
  t('ikisi indi', a.status === 'recovered' && b.status === 'recovered', `${a.status}, ${b.status}`);
}
{
  const s = setup();
  const fl = patrol(s, 14, 0.12);
  fl.setPhase('egress', s.w, 'yakıt azaldı');
  for (const m of fl.members) m.fuel = s.w.fuelToReturn(m.spec, 14000) * 1.15 + m.spec.cruiseFlow * GUIDED_RESERVE;
  run(s.w, 1);
  t('uzak hedefe yakıt yetmez', s.w.redirectBlock(fl) === null && s.w.redirectFlight(fl, s.enemy.alive[0]) === 0, `${s.w.redirectBlock(fl)} / ${s.w.redirectBlock(fl, s.enemy.alive[0])}`);
  t('kol dönüşte kaldı', fl.phase !== 'action' && fl.members.every((m) => !m.brain.detached));
  for (const m of fl.members) m.gunAmmo.fill(0);
  t('mermisiz kol: neden', /mermisi/.test(s.w.redirectBlock(fl) ?? ''), s.w.redirectBlock(fl));
}
{
  const s = setup(false);
  const fl = s.w.spawnAirborneFlight(0, 'p47d', 4, s.at(15, 1500), s.hdg, plan('attack', 'p47d', { targetPos: s.at(45, 0), altitude: 1500, loadoutId: SPECS.p47d.loadouts.find((l) => l.bombCount > 0)!.id }), s.th.blueMain);
  const had = fl.members.reduce((q, m) => q + m.bombCount + m.rocketCount, 0);
  fl.stats.recalled = true;
  fl.setPhase('egress', s.w, 'komuta emri');
  run(s.w, 2);
  const n = s.w.redirectFlight(fl, s.enemy.alive[0]);
  t('bombalı avcılar bombasını bırakıp gider', n > 0 && had > 0 && fl.members.every((m) => !m.hasOrdnance), `${n} uçak, önce ${had} bomba/roket; görev ${fl.plan.type}`);
  t('geri çağrılmış sayılmaz', !fl.stats.recalled && s.w.missionReports.length === 0);
  let fought = false;
  run(s.w, 400, () => { fought ||= fl.alive.some((m) => m.brain.target); return fought; });
  t('dövüşe girdi', fought);
}
{
  const s = setup(false);
  const fl = patrol(s, 30);
  s.w.economyEnabled = true;
  fl.stats.kills = 2;
  fl.stats.killValue = 20000;
  const m0 = s.w.teams[0].money;
  fl.setPhase('egress', s.w, 'devriye süresi doldu');
  s.w.redirectFlight(fl, s.enemy.alive[0]);
  const rep = s.w.missionReports.filter((r) => r.team === 0);
  t('biten devriyenin ödülü çevrilirken verildi', rep.length === 1 && rep[0].type === 'cap' && rep[0].outcome === 'success' && s.w.teams[0].money > m0, `${rep[0]?.reward} kr`);
  t('yeni görevin sayacı baştan', fl.stats.kills === 0 && fl.stats.targetFlightId === s.enemy.id);
  fl.stats.targetKills = 1;
  fl.stats.kills = 1;
  fl.stats.recalled = true;
  fl.setPhase('egress', s.w, 'komuta emri');
  s.w.redirectFlight(fl, s.enemy.alive[1]);
  t('aynı düşman koluna dönüşte ikinci ödül yok', s.w.missionReports.filter((r) => r.team === 0).length === 1 && fl.stats.targetKills === 1);
}
{
  const s = setup(false);
  const fl = s.w.spawnAirborneFlight(0, 'he111', 3, s.at(15, 3000), s.hdg, plan('levelBomb', 'he111', { targetPos: s.at(45, 0), altitude: 3000 }), s.th.blueMain);
  fl.setPhase('egress', s.w, 'x');
  t('bombardıman kolu çevrilmez', s.w.redirectFlight(fl, s.enemy.alive[0]) === 0 && fl.plan.type === 'levelBomb');
}

console.log(`2) etki: 4 ${OURS} – 4 ${THEIRS} dövüşü, 25 km öteden dönen 4 ${OURS}`);
for (const turn of [false, true]) {
  let kills = 0, lossAlly = 0, lossTurn = 0, landed = 0, sent = 0, dry = 0, low = 1, sumT = 0, nT = 0;
  for (let r = 0; r < RUNS; r++) {
    const s = setup();
    const fl = patrol(s, 10, 0.6);
    fl.setPhase('egress', s.w, 'devriye süresi doldu');
    const seen = new Set<unknown>();
    let started = false, arrive = -1, t0 = 0;
    run(s.w, 60 * 30, () => {
      if (!started && s.ally!.alive.some((m) => m.brain.target) && s.w.time > 5) {
        started = true;
        t0 = s.w.time;
        if (turn) sent += s.w.redirectFlight(fl, s.enemy.alive[0]);
      }
      if (turn && arrive < 0 && fl.alive.some((m) => m.brain.target)) arrive = s.w.time - t0;
      for (const m of fl.alive) if (m.airborne) { low = Math.min(low, m.totalFuel / m.fuelCap); if (m.totalFuel <= 0) { dry++; if (!seen.has(m)) { seen.add(m); console.log(`    yakıtı bitti: ${m.callsign} üsse ${(Math.hypot(m.pos.x - s.base.x, m.pos.z - s.base.z) / 1000).toFixed(0)} km, sızıntı ${m.damage.fuelLeak.toFixed(2)}, hasar ${Math.round((1 - m.hp / m.hpMax) * 100)}%, ${m.brain.detachReason}, ${m.brain.status}`); } } }
      return s.w.flights.every((f) => f.phase === 'done');
    });
    if (arrive >= 0) { sumT += arrive; nT++; }
    kills += s.enemy.members.filter((m) => m.status !== 'recovered' && m.status !== 'flying').length;
    lossAlly += s.ally!.members.filter((m) => m.status !== 'recovered' && m.status !== 'flying').length;
    lossTurn += fl.members.filter((m) => m.status !== 'recovered' && m.status !== 'flying').length;
    landed += fl.members.filter((m) => m.status === 'recovered').length;
  }
  console.log(`  ${turn ? 'çevrildi ' : 'çevrilmedi'}: düşman kaybı ${(kills / RUNS).toFixed(2)}/4, dövüşen kolun kaybı ${(lossAlly / RUNS).toFixed(2)}, dönen kolun kaybı ${(lossTurn / RUNS).toFixed(2)}, inen ${(landed / RUNS).toFixed(2)}${turn ? `, gönderilen ${(sent / RUNS).toFixed(2)}, dövüşe varış ${(sumT / Math.max(nT, 1)).toFixed(0)} sn (${nT}/${RUNS})` : ''}, en az yakıt %${Math.round(low * 100)}, yakıtı biten ${dry}`);
}
console.log(`\n${ok} geçti, ${bad} kaldı`);
