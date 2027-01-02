// Çalıştırma: node tools/sim/calistir.mjs derin_maden [damar|kural|cevir|itfaiye]   (bölüm yazılmazsa hepsi)
// Derin maden ocağı (2027-01-02): damar dağılımı (sıradan ocakla aynı noktalarda, üç harita), fiyat ve gelir kuralları, araştırma, maden
// ocağını derin ocağa çevirme, kayıt, itfaiye onarımı.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { DEEPEN_TIME, DEEP_MINE_GAIN, DEEP_MIN, MINE_RATE, STRUCTURE_COST, mineRichness, richnessTier } from '../../src/sim/economy';
import { STRUCTURE_DEFS, isMine } from '../../src/sim/structures/structure';
import { fireCrewFor, roadLinked, stationReaches } from '../../src/sim/structures/fireStation';
import { deserializeWorld, serializeWorld } from '../../src/sim/save';
import { stateHash } from '../../src/sim/stateHash';
import { runCommand as issue } from '../../src/sim/commands';
import { roadInRect } from '../../src/sim/roads';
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
    check(`${map}: derin ocakta damar en az orta`, say.deepmine[0] + say.deepmine[1] === 0);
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
  w.teams[0].research.done.add('eco_deepmine');
  const p = yer(-6200, -5200);
  w.teams[0].research.done.delete('eco_deepmine');
  const izin = w.checkPlacement(0, 'deepmine', p.x, p.z, 0.4);
  check('araştırılmadan kurulmaz', !izin.ok && !w.placeStructure(0, 'deepmine', p.x, p.z, 0.4) && w.placeStructure(1, 'deepmine', p.x, p.z, 0.4) === null, izin.reason);
  w.teams[0].research.done.add('eco_deepmine');
  const once = w.teams[0].money;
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

if (!bolum || bolum === 'cevir') {
  const w = new World(21);
  setupCampaign(w, { enemies: 1, playerName: 'Deneme' });
  const T = w.teams[0];
  T.money = 1e6;
  const m = w.structures.find((s) => s.team === 0 && s.kind === 'mine')!;
  const kimlik = m.id, ad = m.name, eskiVerim = m.richness, eskiGelir = w.mineOutput(m);
  check('araştırılmadan çevrilmez', !!w.deepenBlock(m) && !issue(w, 0, { op: 'deepenMine', id: m.id }).ok && !m.deepen, w.deepenBlock(m));
  T.research.done.add('eco_deepmine');
  check('ilk ocağın bedeli iki fiyatın farkı', w.deepenCost(0) === STRUCTURE_COST.deepmine - STRUCTURE_COST.mine, w.deepenCost(0));
  T.money = 6000;
  check('parasız başlamaz', !!w.deepenBlock(m) && !w.startDeepen(m), w.deepenBlock(m));
  T.money = 1e6;
  check('düşmanın ocağı çevrilmez', !issue(w, 1, { op: 'deepenMine', id: m.id }).ok);
  m.hp = m.maxHp * 0.5;
  const yarim = w.mineOutput(m);
  m.hp = m.maxHp;
  const once = T.money;
  check('başladı, bedeli alındı', issue(w, 0, { op: 'deepenMine', id: m.id }).ok && !!m.deepen && Math.round(once - T.money) === 7000, Math.round(once - T.money));
  check('ikinci kez başlamaz', !!w.deepenBlock(m) && !issue(w, 0, { op: 'deepenMine', id: m.id }).ok);
  const kazanc = m.earned;
  sur(w, 90);
  check('ocak o sırada çalışır', Math.abs((m.earned - kazanc) / 90 - eskiGelir) < eskiGelir * 0.02 && m.kind === 'mine', `${((m.earned - kazanc) / 1.5).toFixed(0)} kr/dk`);
  // Kayıt: yarım iş sürer, iki açılış birebir aynı
  const kayit = JSON.stringify(serializeWorld(w, 'campaign')), arazi = captureTerrainEdits();
  const ac = (): [World, number] => {
    applyTerrainEdits(arazi);
    const q = deserializeWorld(JSON.parse(kayit));
    sur(q, 120);
    return [q, stateHash(q)];
  };
  const [B, h1] = ac();
  const [, h2] = ac();
  const b = B.structures.find((s) => s.id === kimlik)!;
  check('kayıttan açılınca iş biter', b.kind === 'deepmine' && !b.deepen && h1 === h2, `${b.name}, verim ${eskiVerim.toFixed(2)} → ${b.richness.toFixed(2)}`);
  applyTerrainEdits(arazi);
  m.hp = m.maxHp * 0.5;
  sur(w, DEEPEN_TIME - 90 + 1);
  check('süresinde derin ocak oldu', m.kind === 'deepmine' && m.id === kimlik && !m.deepen && m.name !== ad, `${ad} → ${m.name}`);
  check('can oranı kalır', m.maxHp === STRUCTURE_DEFS.deepmine.hp && Math.abs(m.hp / m.maxHp - 0.5) < 0.02, `${Math.round(m.hp)} / ${m.maxHp}`);
  check('damar en az orta, eskisinden kötü değil', m.richness >= DEEP_MIN && m.richness >= eskiVerim && m.richness >= mineRichness('deepmine', m.pos.x, m.pos.z) - 0.01);
  check('aynı hasarda gelir arttı', w.mineOutput(m) >= yarim * DEEP_MINE_GAIN * 0.999, `${(yarim * 60).toFixed(0)} → ${(w.mineOutput(m) * 60).toFixed(0)} kr/dk`);
  // Yanındaki yapılar: bitişik kurulmuş batarya ve ocak engel olmaz, iç içe duran olur
  const W2 = new World(22);
  setupCampaign(W2, { enemies: 1, playerName: 'Deneme' });
  W2.teams[0].money = 1e7;
  W2.teams[0].research.done.add('eco_deepmine');
  const n = W2.structures.find((s) => s.team === 0 && s.kind === 'mine')!;
  const yan: string[] = [];
  for (const kind of ['aa', 'mine'] as const) {
    let q = null;
    for (let r = 120; r < 260 && !q; r += 1) for (let k = 0; k < 24 && !q; k++) {
      const c = (k / 24) * Math.PI * 2;
      q = W2.placeStructure(0, kind, n.pos.x + Math.cos(c) * r, n.pos.z + Math.sin(c) * r, n.heading);
      if (q) yan.push(`${kind} ${r} m`);
    }
    sur(W2, 1);
  }
  check('en yakına kurulmuş batarya ve ocak engel değil', yan.length === 2 && !W2.deepenBlock(n), `${yan.join(', ')}; ${W2.deepenBlock(n) ?? 'sığar'}`);
  const d = W2.structures.find((s) => s.kind === 'aa' && s.team === 0 && Math.hypot(s.pos.x - n.pos.x, s.pos.z - n.pos.z) < 300)!;
  d.pos.x = n.pos.x + 90;
  d.pos.z = n.pos.z;
  const neden = (q: ReturnType<World['deepenPlace']>) => ('reason' in q ? q.reason : '');
  check('iç içe duran yapı engeller', !!neden(W2.deepenPlace(n)), neden(W2.deepenPlace(n)));
  // Yanından geçen ve kapısına gelen yol: kuralın izin verdiği en yakın yere çekilir; tesis yoldan kayar, iki yanı da yolsa çevrilmez
  const W3 = new World(23);
  setupCampaign(W3, { enemies: 1, playerName: 'Deneme' });
  W3.teams[0].money = 1e7;
  W3.teams[0].research.done.add('eco_deepmine');
  const y = W3.structures.find((s) => s.team === 0 && s.kind === 'mine')!;
  const ileri = [Math.sin(y.heading), -Math.cos(y.heading)];
  const nokta = (u: number, v: number): [number, number] => [y.pos.x + ileri[0] * u - ileri[1] * v, y.pos.z + ileri[1] * u + ileri[0] * v];
  const yol = (a: [number, number], b: [number, number]) => W3.checkRoad(0, ...a, ...b, true).ok && !!W3.addRoad(0, ...a, ...b);
  const enYakin = (ac: (r: number) => boolean) => { for (let r = 45; r < 140; r++) if (ac(r)) return r; return 0; };
  const r1 = enYakin((r) => yol(nokta(-150, r), nokta(150, r)));
  const r2 = enYakin((r) => yol(nokta(260, 0), nokta(r, 0)));
  const yer = W3.deepenPlace(y);
  const { halfW, halfL } = STRUCTURE_DEFS.deepmine;
  const ic = W3.roads.slice(-2).map((r) => ('reason' in yer ? -1 : roadInRect(r, yer.x, yer.z, halfW, halfL, y.heading, 0).length));
  check('yanındaki yoldan kayar', r1 > 0 && r2 > 0 && !('reason' in yer) && ic[0] === 0 && ic[1] >= 0 && ic[1] <= 16, `yan yol ${r1} m, gelen yol ${r2} m, kayma ${'reason' in yer ? '-' : Math.hypot(yer.x - y.pos.x, yer.z - y.pos.z).toFixed(1)} m, içeride ${ic.map((q) => q.toFixed(0)).join(' ve ')} m`);
  const bagli = roadLinked(W3, y);
  W3.startDeepen(y);
  sur(W3, DEEPEN_TIME + 1);
  check('kayan ocak yola bağlı kalır', bagli && y.kind === 'deepmine' && roadLinked(W3, y));
  const z = W3.structures.find((s) => s.team === 1 && s.kind === 'mine')!;
  W3.teams[1].research.done.add('eco_deepmine');
  const nz = (u: number, v: number): [number, number] => [z.pos.x + Math.sin(z.heading) * u + Math.cos(z.heading) * v, z.pos.z - Math.cos(z.heading) * u + Math.sin(z.heading) * v];
  const iki = [1, -1].map((yan) => enYakin((r) => W3.checkRoad(1, ...nz(-150, r * yan), ...nz(150, r * yan), true).ok && !!W3.addRoad(1, ...nz(-150, r * yan), ...nz(150, r * yan))));
  check('iki yanından yol geçen ocak çevrilmez', iki.every((r) => r > 0) && !!neden(W3.deepenPlace(z)), `${iki.join(' ve ')} m: ${neden(W3.deepenPlace(z))}`);
  // Kuraldan önceki kayıt: zayıf damarlı derin ocak tabana çıkar, yeniden açınca değişmez
  const eski = JSON.parse(kayit);
  const o = eski.structures.find((s: { id: number }) => s.id === kimlik);
  Object.assign(o, { kind: 'deepmine', richness: 0.2, deepen: undefined, maxHp: 1200, hp: 1200 });
  applyTerrainEdits(arazi);
  const E = deserializeWorld(eski);
  const e1 = E.structures.find((s) => s.id === kimlik)!.richness;
  const e2 = deserializeWorld(JSON.parse(JSON.stringify(serializeWorld(E, 'campaign')))).structures.find((s) => s.id === kimlik)!.richness;
  check('eski kayıttaki zayıf derin ocak ortaya çıkar', e1 >= DEEP_MIN && e1 < 0.9 && e1 === e2, `0.20 → ${e1.toFixed(2)}`);
}

if (!bolum || bolum === 'itfaiye') {
  const w = new World(11);
  setupCampaign(w, { enemies: 1, playerName: 'Deneme' });
  w.teams[0].money = 1e6;
  w.teams[0].research.done.add('eco_deepmine');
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
