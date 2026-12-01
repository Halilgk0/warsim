// Çalıştırma: node tools/sim/calistir.mjs taarruz_avci [koşu] [uçak] [görev: attack|diveBomb] [alçak: 1|0]
// Taarruzdaki avcının yer hedefine bağlılığı (2026-12-01, oyuncu bildirimi: "alçak taarruza giden P-51'ler yer hedefini bırakıp
// kalkan düşman avcılarına saldırıyor"). Kırmızı'nın 4 avcı-bombardımanı Mavi ana üssüne taarruz eder; üs alarmda, 4 Spitfire IX
// düşman görünce kalkar. Ölçülen: atılan bomba, üssün hasarı, taarruz kolunun havada düşürdüğü ve kaybettiği uçak, hedefe
// bombasını atmadan dövüşe giren uçak.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, stock, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { SPECS } from '../../src/sim/aircraft/specs';

const RUNS = Number(process.argv[2] ?? 6);
const SPEC = process.argv[3] ?? 'p51d';
const TYPE = (process.argv[4] ?? 'attack') as 'attack' | 'diveBomb';
const LOW = (process.argv[5] ?? '1') === '1';
const lo = SPECS[SPEC].loadouts.find((l) => l.bombCount > 0 && !l.rocketCount) ?? SPECS[SPEC].loadouts[0];
const tot = { bomba: 0, bomba0: 0, hasar: 0, dusurdu: 0, kayip: 0, dovusBombali: 0 };
for (let r = 0; r < RUNS; r++) {
  const w = new World();
  const t = theater(w, { forward: false });
  stock(t.blueMain, 'spitfire9', 4);
  t.blueMain.alert.enabled = true;
  t.blueMain.alert.specId = 'spitfire9';
  t.blueMain.alert.count = 4;
  const s = t.blueMain.s;
  const red = t.redMain.s.pos;
  const dir = new Vector3(red.x - s.pos.x, 0, red.z - s.pos.z).normalize();
  const g = groundLevel(s.pos.x, s.pos.z);
  const start = s.pos.clone().addScaledVector(dir, 35000).setY(g + (LOW ? 300 : 3000));
  const fl = w.spawnAirborneFlight(1, SPEC, 4, start, 0, plan(TYPE, SPEC, { targetStructureId: s.id, altitude: g + 3000, loadoutId: lo.id, ...(LOW ? { lowLevel: true, agl: 150 } : {}) }), t.redMain);
  const hp0 = s.hp;
  const b0 = fl.members.reduce((n, m) => n + m.bombCount, 0);
  tot.bomba0 += b0;
  const fought = new Set<number>();
  for (let i = 0; i < 60 * 60 * 20; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    if (i % 30 === 0) {
      for (const m of fl.members) {
        if (m.status !== 'flying' || m.bombCount <= 0) continue;
        const tg = m.brain.target;
        if (tg && tg.team !== m.team && m.brain.status && /Savaş|Saldırı|Dalaş|Kovala|Hedef:|Savunma/.test(m.brain.status) === false && tg.airborne) fought.add(m.id);
        if (tg && tg.airborne) fought.add(m.id);
      }
    }
    if (i % 600 === 0 && (fl.phase === 'rtb' || fl.phase === 'landing' || fl.phase === 'done' || !fl.leader())) break;
  }
  tot.bomba += b0 - fl.members.reduce((n, m) => n + m.bombCount, 0);
  tot.hasar += (hp0 - Math.max(0, s.hp)) / s.maxHp;
  tot.dusurdu += fl.members.reduce((n, m) => n + m.kills, 0);
  tot.kayip += fl.members.filter((m) => m.status !== 'flying' && m.status !== 'recovered').length;
  tot.dovusBombali += fought.size;
}
console.log(`${SPEC} ${TYPE}${LOW ? ' alçak' : ''} ×4 → üs (alarmda 4 Spitfire IX), ${RUNS} koşu: bomba ${tot.bomba}/${tot.bomba0}, üs hasarı %${Math.round((100 * tot.hasar) / RUNS)}, havada düşürdü ${tot.dusurdu}, kayıp ${tot.kayip}, bombası dururken hava hedefine yönelen ${tot.dovusBombali}`);
process.exit(0);
