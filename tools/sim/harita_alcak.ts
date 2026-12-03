// Çalıştırma: node tools/sim/calistir.mjs harita_alcak [harita] [uçak] [görev] [koşu] [alçak 1|0] [km]
// Kanyonlar'ı herkese açmadan önce (2026-12-03): oyuncunun planlayıcıdan seçebildiği alçak uçuşlu kol (taarruz, pike, yatay
// bombardıman) haritanın rastgele iki kara noktası arasında (35–60 km) uçar. Sayılan: kendi kazası (yere/sütuna çarpma, iniş
// hariç), hedefe varan kol, ortalama yerden yükseklik ve süre. Düşman yok; anakara ile karşılaştırmak için aynı betik.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan } from '../../src/sim/scenarios';
import { loadMap, groundLevel, terrainHeight, isWater } from '../../src/sim/terrain';
import { MAP_HALF } from '../../src/sim/mapData';
import type { MissionType } from '../../src/sim/ai/missions';

const MAP = process.argv[2] ?? 'kanyon';
const KIND = process.argv[3] ?? 'il2';
const TYPE = (process.argv[4] ?? 'attack') as MissionType;
const RUNS = Number(process.argv[5] ?? 12);
const LOW = (process.argv[6] ?? '1') === '1';
const KM = Number(process.argv[7] ?? 200);
let seed = 7;
const rnd = () => {
  seed = (seed + 0x6d2b79f5) >>> 0;
  let t = seed;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
Math.random = rnd;
loadMap(MAP, KM * 1000);

function landPoint(): Vector3 {
  for (;;) {
    const x = (rnd() * 2 - 1) * (MAP_HALF - 20000);
    const z = (rnd() * 2 - 1) * (MAP_HALF - 20000);
    if (!isWater(x, z)) return new Vector3(x, 0, z);
  }
}

let crashes = 0;
const why = new Map<string, number>();
let pillar = 0;
let reached = 0;
let flights = 0;
const lines: string[] = [];
for (let r = 0; r < RUNS; r++) {
  const w = new World();
  w.addTeam('Mavi', '#5b7ec9', []);
  w.addTeam('Kırmızı', '#d9725f', []);
  const a = landPoint();
  let b = landPoint();
  for (let k = 0; k < 200 && (a.distanceTo(b) < 35000 || a.distanceTo(b) > 60000); k++) b = landPoint();
  const home = w.addStructure(0, 'airbase', 'Mavi üs', a.x, a.z, 0).airbase!;
  // Hedef: düşmanın boş bir madeni (yalnız hedef olsun diye)
  const tgt = w.addStructure(1, 'mine', 'Hedef', b.x, b.z, 0);
  const hdg = (Math.atan2(b.x - a.x, -(b.z - a.z)) * 180) / Math.PI;
  const pl = plan(TYPE, KIND, { targetId: tgt.id, targetPos: b.clone(), lowLevel: LOW });
  const g0 = groundLevel(a.x, a.z);
  const fl = w.spawnAirborneFlight(0, KIND, 4, a.clone().setY(g0 + (LOW ? 300 : pl.altitude - g0 > 0 ? pl.altitude : g0 + 2000)), hdg, pl, home);
  flights++;
  const proto = Object.getPrototypeOf(w) as World & { crash: (ac: unknown, r: string | null) => void };
  const own = proto.crash;
  let runCrash = 0;
  let runPillar = 0;
  w.crash = function (this: World, ac: { pos: Vector3 }, reason: string | null) {
    if (reason) {
      runCrash++;
      const k = `${reason} | ${fl.phase} | yerden ${Math.round(ac.pos.y - terrainHeight(ac.pos.x, ac.pos.z))} m`;
      const kk = k.replace(/yerden -?\d+ m/, (m) => (Number(m.split(" ")[1]) > 60 ? "yerden 60+ m" : "yerden <60 m"));
      why.set(kk, (why.get(kk) ?? 0) + 1);
      if (groundLevel(ac.pos.x, ac.pos.z) > terrainHeight(ac.pos.x, ac.pos.z) + 20) runPillar++;
      if (process.env.AYRINTI) { const q = ac as unknown as { speed: number; fwd: Vector3; spec: { id: string }; groundAvoid: boolean }; console.log(`    ${q.spec.id} ${fl.phase} ${reason} hız ${Math.round(q.speed * 3.6)} burun ${q.fwd.y.toFixed(2)} kaçış ${q.groundAvoid} y ${Math.round(ac.pos.y)} arazi ${Math.round(terrainHeight(ac.pos.x, ac.pos.z))} zemin ${Math.round(groundLevel(ac.pos.x, ac.pos.z))}`); }
    }
    return own.call(this, ac, reason);
  } as never;
  let aglSum = 0;
  let aglN = 0;
  let got = -1;
  for (let i = 0; i < 60 * 60 * 25; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    if (i % 60) continue;
    if (process.env.TAKIP && Number(process.env.TAKIP) === r + 1 && i % 1800 === 0) { const m = fl.members.find((x) => x.status === 'flying'); if (m) console.log(`    t ${Math.round(w.time)} ${m.spec.id} (${Math.round(m.pos.x)}, ${Math.round(m.pos.z)}) y ${Math.round(m.pos.y)} zemin ${Math.round(groundLevel(m.pos.x, m.pos.z))} hız ${Math.round(m.speed * 3.6)} hedefe ${Math.round(Math.hypot(b.x - m.pos.x, b.z - m.pos.z))} yön ${Math.round((Math.atan2(m.fwd.x, -m.fwd.z) * 180) / Math.PI)} canlı ${fl.members.filter((x) => x.status === 'flying').length} ${m.brain.status}`); }
    if (got < 0 && (fl.phase === 'action' || fl.phase === 'egress' || fl.phase === 'rtb')) got = w.time;
    if (fl.phase === 'enroute') for (const m of fl.members) if (m.status === 'flying') { aglSum += m.pos.y - groundLevel(m.pos.x, m.pos.z); aglN++; }
    if (fl.phase === 'egress' || fl.phase === 'rtb') break;
  }
  if (got >= 0) reached++;
  crashes += runCrash;
  pillar += runPillar;
  lines.push(`  ${r + 1}: ${(a.distanceTo(b) / 1000).toFixed(0)} km, hedefe ${got < 0 ? 'varmadı (' + fl.phase + ' ' + Math.round(w.time) + ' sn: ' + (fl as unknown as { rtbReason?: string }).rtbReason + ')' : Math.round(got / 60) + ' dk'}, yol boyu yerden ${aglN ? Math.round(aglSum / aglN) : '-'} m, kaza ${runCrash}${runPillar ? ` (sütun ${runPillar})` : ''}`);
}
console.log(`${MAP} ${KIND} ${TYPE} ${LOW ? 'alçak' : 'normal'}: ${flights} kol × 4, hedefe varan ${reached}, kendi kazası ${crashes} (sütun ${pillar})`);
console.log(lines.join('\n'));
for (const [k, v] of why) console.log(`  KAZA ${v}× ${k}`);
