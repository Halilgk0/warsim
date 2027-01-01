// Çalıştırma: node tools/sim/calistir.mjs derin_maden [damar|kural|itfaiye]   (bölüm yazılmazsa hepsi)
// Derin maden ocağı (2027-01-02): damar dağılımı (sıradan ocakla aynı noktalarda, üç harita), fiyat ve gelir kuralları, kayıt, itfaiye onarımı.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { DEEP_MINE_GAIN, MINE_RATE, STRUCTURE_COST, mineRichness, richnessTier } from '../../src/sim/economy';
import { STRUCTURE_DEFS, isMine } from '../../src/sim/structures/structure';
import { fireCrewFor, roadLinked, stationReaches } from '../../src/sim/structures/fireStation';
import { deserializeWorld, serializeWorld } from '../../src/sim/save';
import { stateHash } from '../../src/sim/stateHash';
import { applyTerrainEdits, captureTerrainEdits, footprintStats, loadMap } from '../../src/sim/terrain';
import { MAP_SIZE } from '../../src/sim/mapData';

const bolum = process.argv[2] ?? '';
let a = 12345;
const rnd = (): number => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
let hata = 0;
const check = (n: string, ok: boolean, i?: unknown): void => { if (!ok) hata++; console.log(`${ok ? 'TAMAM' : 'HATA '} ${n}${i !== undefined ? ` — ${typeof i === 'string' ? i : JSON.stringify(i)}` : ''}`); };
const sur = (w: World, sn: number): void => { for (let i = 0; i < sn * 60; i++) { w.step(1 / 60); w.events.length = 0; } };

if (!bolum || bolum === 'damar') {
  for (const map of ['anakara', 'takimada', 'kanyon']) {
    loadMap(map, 200000);
    const say = { mine: [0, 0, 0, 0, 0], deepmine: [0, 0, 0, 0, 0] };
    const top = { mine: 0, deepmine: 0 };
    let n = 0;
    for (let i = 0; i < 60000 && n < 6000; i++) {
      const x = (rnd() - 0.5) * MAP_SIZE * 0.94, z = (rnd() - 0.5) * MAP_SIZE * 0.94;
      const s = footprintStats(x, z, STRUCTURE_DEFS.deepmine.halfW, STRUCTURE_DEFS.deepmine.halfL, 0, 3);
      if (s.water > 0.02 || s.max - s.min > STRUCTURE_DEFS.deepmine.maxRelief!) continue;
      n++;
      for (const k of ['mine', 'deepmine'] as const) { const r = mineRichness(k, x, z); say[k][richnessTier(r)]++; top[k] += r; }
    }
    console.log(`${map}: ${n} uygun yer (çok zayıf, zayıf, orta, verimli, zengin; %)`);
    for (const k of ['mine', 'deepmine'] as const) {
      const gelir = (top[k] / n) * MINE_RATE * 60 * (k === 'deepmine' ? DEEP_MINE_GAIN : 1);
      console.log(`  ${k.padEnd(9)}${say[k].map((q) => ((q / n) * 100).toFixed(1).padStart(6)).join('')}   ortalama verim ${(top[k] / n).toFixed(2)}, gelir ${gelir.toFixed(0)} kr/dk, geri ödeme ${(STRUCTURE_COST[k] / gelir).toFixed(0)} dk`);
    }
    check(`${map}: derin ocak zengin damara daha sık rastlar`, say.deepmine[4] > say.mine[4] * 1.5 && top.deepmine > top.mine);
  }
}

if (!bolum || bolum === 'kural') {
  const w = new World(7);
  setupCampaign(w, { enemies: 1, playerName: 'Deneme' });
  w.teams[0].money = 1e6;
  const us = w.structures.find((q) => q.airbase && q.team === 0)!;
  const yer = (kx: number, kz: number) => w.findSpot(0, 'deepmine', us.pos.x + kx, us.pos.z + kz, 300, 8000, 0, 0, true)!;
  check('başlangıçta bir sıradan ocak', w.structures.filter((s) => s.team === 0 && isMine(s.kind)).length === 1 && !w.structures.some((s) => s.kind === 'deepmine'));
  check('fiyat iki tür birlikte artar', w.structureCost(0, 'mine') === 14300 && w.structureCost(0, 'deepmine') === 23400, [w.structureCost(0, 'mine'), w.structureCost(0, 'deepmine')]);
  const p = yer(-6200, -5200), once = w.teams[0].money;
  const d = w.placeStructure(0, 'deepmine', p.x, p.z, 0.4)!;
  check('kuruldu, bedeli alındı', !!d && Math.round(once - w.teams[0].money) === 23400);
  check('inşaatta gelir yok', w.mineRate(0) < w.mineOutput(d) * 60 + w.mineRate(0) && !d.active);
  sur(w, STRUCTURE_DEFS.deepmine.buildTime + 5);
  check('süresinde bitti', d.build >= 1 && d.active, `${STRUCTURE_DEFS.deepmine.buildTime} sn`);
  check('verim sıradan ocaktan az değil', d.richness >= mineRichness('mine', d.pos.x, d.pos.z), [mineRichness('mine', d.pos.x, d.pos.z).toFixed(2), d.richness.toFixed(2)]);
  const m = w.structures.find((s) => s.team === 0 && s.kind === 'mine')!;
  check('aynı damardan %20 fazla', Math.abs(w.mineOutput(d) / d.richness / (w.mineOutput(m) / m.richness) - DEEP_MINE_GAIN) < 1e-9);
  const p2 = yer(6200, 5200), e = w.placeStructure(0, 'deepmine', p2.x, p2.z, 0)!;
  sur(w, 60);
  d.hp = d.maxHp * 0.6;
  const kayit = JSON.stringify(serializeWorld(w, 'campaign')), arazi = captureTerrainEdits();
  const B = deserializeWorld(JSON.parse(kayit));
  const bd = B.structures.find((s) => s.id === d.id)!, be = B.structures.find((s) => s.id === e.id)!;
  check('kayıt: tür, ad, damar, sağlık, inşaat', bd.kind === 'deepmine' && bd.name === d.name && bd.richness === d.richness && bd.hp === d.hp && be.build === e.build, `${bd.name} ${bd.richness.toFixed(3)}`);
  check('kayıt: gelir ve sıradaki fiyat', B.mineRate(0) === w.mineRate(0) && B.structureCost(0, 'deepmine') === w.structureCost(0, 'deepmine'));
  sur(B, 200);
  const h = stateHash(B);
  applyTerrainEdits(arazi);
  const C = deserializeWorld(JSON.parse(kayit));
  sur(C, 200);
  check('kayıt: iki açılış birebir aynı sürer', h === stateHash(C) && be.build >= 1);
}

if (!bolum || bolum === 'itfaiye') {
  const w = new World(11);
  setupCampaign(w, { enemies: 1, playerName: 'Deneme' });
  w.teams[0].money = 1e6;
  w.personnelEnabled = false;
  let lot = w.findLot(0, 'firestation');
  for (let k = 0; k < 8 && !lot && w.growRoads(0); k++) lot = w.findLot(0, 'firestation');
  const st = w.placeStructure(0, 'firestation', lot!.x, lot!.z, lot!.heading)!;
  const y = w.findSpot(0, 'deepmine', st.pos.x, st.pos.z, 150, 480, 0, 0, true)!;
  const m = w.placeStructure(0, 'deepmine', y.x, y.z, 0)!;
  sur(w, 250);
  check('yolsuz ocağa itfaiye gitmez', m.build >= 1 && fireCrewFor(w, m) === 0);
  const pts = w.roads.filter((r) => r.team === 0).flatMap((r) => Array.from({ length: 21 }, (_, i) => [r.ax + ((r.bx - r.ax) * i) / 20, r.az + ((r.bz - r.az) * i) / 20]))
    .map(([x, z]) => [Math.hypot(x - m.pos.x, z - m.pos.z), x, z]).sort((p, q) => p[0] - q[0]);
  bagla: for (const [d, x, z] of pts) for (const pay of [60, 70, 80, 90, 100]) {
    if (d <= pay) continue;
    const t = (d - pay) / d;
    if (w.placeRoad(0, x, z, x + (m.pos.x - x) * t, z + (m.pos.z - z) * t) && roadLinked(w, m)) break bagla;
  }
  check('yola bağlanınca alanına girer', stationReaches(w, st, m) && fireCrewFor(w, m) === 2);
  m.hp = m.maxHp * 0.5;
  m.lastHit = w.time;
  sur(w, 420);
  check('itfaiye onardı', m.hp > m.maxHp * 0.95 && w.fireCovers(m), `%50 → %${Math.round((m.hp / m.maxHp) * 100)}`);
}
console.log(hata ? `${hata} HATA` : 'hepsi tamam');
process.exit(hata ? 1 : 0);
