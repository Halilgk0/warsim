// Çalıştırma: node tools/sim/calistir.mjs hedef_degistir [koşu] [uçak] [görev: attack|diveBomb|levelBomb] [an: yol|eylem|dalis|yikim|yok]
// Saldırı koluna yeni hedef (2026-12-11, oyuncu bildirimi #68: "ilk uçaklar hedefi yıkınca kalanlar başka hedefe saldırabilsin").
// Kırmızı'nın 4 uçağı savunmasız bir Mavi madene (A) gider; seçilen anda oyuncu emri gibi world.retargetStrike ile A'nın 6 km
// yanındaki ikinci madene (B) yönlendirilir:
//   yol: intikalde, A'ya 15 km kala (yatay bombardımanda 26 km) · eylem: hedef bölgesine girdikten 20 sn sonra · dalis: ilk uçak dalışa (ya da taarruzun
//   tırmanışına) geçince (emir geçiştekiler toparlanınca uygulanır) · yikim: A yıkılınca (A'nın canı %12'den başlar) · yok: emir yok.
// Ölçülen: emrin verildiği ve uygulandığı an, A ve B'nin hasarı, kendi kaybı ve nedeni (uçaksavar yok), kolun son evresi.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { midPass } from '../../src/sim/ai/flightGroup';

const RUNS = Number(process.argv[2] ?? 4);
const SPEC = process.argv[3] ?? 'il2';
const TYPE = (process.argv[4] ?? 'attack') as 'attack' | 'diveBomb' | 'levelBomb';
const WHEN = process.argv[5] ?? 'eylem';

// Tekrarlanabilir: Math.random tohumlu (mulberry32)
let seed = 12345;
Math.random = () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = seed;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const sum = { a: 0, b: 0, bKill: 0, lost: 0, applied: 0, ordered: 0, wait: 0 };
for (let r = 0; r < RUNS; r++) {
  seed = 1000 + r * 7919;
  const w = new World();
  const t = theater(w, { forward: false });
  const base = t.blueMain.s.pos;
  const red = t.redMain.s.pos;
  const dir = new Vector3(red.x - base.x, 0, red.z - base.z).normalize();
  const side = new Vector3(-dir.z, 0, dir.x);
  // Mavi üssün uçaksavar menzilinin dışında (14 km)
  const pa = w.findSpot(0, 'mine', base.x + dir.x * 14000, base.z + dir.z * 14000, 0, 5000, 3, 0, true)!;
  const A = w.addStructure(0, 'mine', w.structureName(0, 'mine'), pa.x, pa.z, 0, true);
  const pb = w.findSpot(0, 'mine', A.pos.x + side.x * 6000, A.pos.z + side.z * 6000, 0, 2500, 5, 0, true)!;
  const B = w.addStructure(0, 'mine', w.structureName(0, 'mine'), pb.x, pb.z, 0, true);
  for (const s of w.structures) if (s.aa) s.aa.mounts.length = 0;
  if (WHEN === 'yikim') A.hp = A.maxHp * 0.12;
  const g = groundLevel(A.pos.x, A.pos.z);
  const alt = TYPE === 'levelBomb' ? g + 3500 : g + 2500;
  const start = A.pos.clone().addScaledVector(dir, 35000).setY(alt);
  const fl = w.spawnAirborneFlight(1, SPEC, 4, start, 0, plan(TYPE, SPEC, { targetStructureId: A.id, altitude: alt }), t.redMain);
  const names = new Set(fl.members.map((m) => m.callsign));
  const notes: string[] = [];
  const log0 = w.log.bind(w);
  w.log = (text: string, team?: number | null, cat?: Parameters<typeof w.log>[2]) => {
    if ([...names].some((n) => text.includes(n)) && /düştü|çakıl|kaza|yere|parçalan|infilak|kayıp|kaybetti/i.test(text)) notes.push(`${(w.time / 60).toFixed(1)} dk: ${text}`);
    log0(text, team ?? null, cat);
  };
  const a0 = A.hp;
  const b0 = B.hp;
  let orderAt = -1;
  let appliedAt = -1;
  let midAtOrder = 0;
  const phases: string[] = [];
  let lastPhase = '';
  for (let i = 0; i < 60 * 60 * 40; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    if (process.env.IZ && orderAt >= 0 && w.time - orderAt < 40 && i % 60 === 0) {
      console.log(`  +${(w.time - orderAt).toFixed(1)} sn evre ${fl.phase} rota ${fl.routeIndex}/${fl.route.length} bekleyen ${fl.retargetTo ?? '-'} | ${fl.alive.map((m) => `${m.brain.attack.phase}${m.brain.attack.started ? '+' : ''}${m.brain.attack.done ? '✓' : ''} b${m.bombCount}`).join(' ')}`);
    }
    if (fl.phase !== lastPhase) {
      lastPhase = fl.phase;
      phases.push(`${fl.phase}@${(w.time / 60).toFixed(1)}`);
    }
    const lead = fl.leader();
    if (orderAt < 0 && lead && WHEN !== 'yok') {
      const dA = Math.hypot(lead.pos.x - A.pos.x, lead.pos.z - A.pos.z);
      // Yatay bombardımanın intikali hedefin 20 km önünde biter
      const go = WHEN === 'yol' ? fl.phase === 'enroute' && dA < (TYPE === 'levelBomb' ? 26000 : 15000)
        : WHEN === 'eylem' ? fl.phase === 'action' && w.time - fl.actionStart > 20
          : WHEN === 'dalis' ? fl.alive.some(midPass)
            : WHEN === 'yikim' ? A.destroyed : false;
      if (go) {
        midAtOrder = fl.alive.filter(midPass).length;
        const ok = w.retargetStrike(fl, B);
        orderAt = w.time;
        if (process.env.IZ) {
          const wp = fl.route[fl.routeIndex];
          console.log(`  emir: evre ${fl.phase} rota ${fl.route.length} (${fl.routeIndex}) ilk nokta ${wp ? Math.round(Math.hypot(wp.x - lead.pos.x, wp.z - lead.pos.z)) : '-'} m, B'ye ${Math.round(Math.hypot(B.pos.x - lead.pos.x, B.pos.z - lead.pos.z))} m`);
        }
        if (!ok) notes.push(`emir reddedildi (evre ${fl.phase}, mühimmat ${fl.alive.map((m) => `${m.bombCount}b/${m.rocketCount}r/${Math.round(m.ammoFrac * 100)}%`).join(' ')})`);
      }
    }
    if (orderAt >= 0 && appliedAt < 0 && fl.plan.targetStructureId === B.id) appliedAt = w.time;
    if (i % 600 === 0 && (fl.phase === 'rtb' || fl.phase === 'landing' || fl.phase === 'done' || !lead)) break;
  }
  const dA = (a0 - Math.max(0, A.hp)) / A.maxHp;
  const dB = (b0 - Math.max(0, B.hp)) / B.maxHp;
  const lost = fl.members.filter((m) => m.status !== 'flying' && m.status !== 'recovered');
  sum.a += dA;
  sum.b += dB;
  if (B.destroyed) sum.bKill++;
  sum.lost += lost.length;
  if (orderAt >= 0) sum.ordered++;
  if (appliedAt >= 0) {
    sum.applied++;
    sum.wait += appliedAt - orderAt;
  }
  console.log(`#${r + 1} emir ${orderAt >= 0 ? `${(orderAt / 60).toFixed(1)} dk (geçişte ${midAtOrder})` : '-'} uygulandı ${appliedAt >= 0 ? `+${Math.round(appliedAt - orderAt)} sn` : '-'} | A %${Math.round(dA * 100)}${A.destroyed ? ' yıkıldı' : ''} B %${Math.round(dB * 100)}${B.destroyed ? ' yıkıldı' : ''} | kayıp ${lost.length} | ${phases.join(' ')}`);
  for (const n of notes) console.log(`    ${n}`);
}
console.log(`${SPEC} ${TYPE} ${WHEN}: emir ${sum.ordered}/${RUNS}, uygulandı ${sum.applied} (ort. bekleme ${sum.applied ? Math.round(sum.wait / sum.applied) : '-'} sn) | A ort. %${Math.round((100 * sum.a) / RUNS)} B ort. %${Math.round((100 * sum.b) / RUNS)} (B yıkıldı ${sum.bKill}) | kayıp ${sum.lost}`);
process.exit(0);
