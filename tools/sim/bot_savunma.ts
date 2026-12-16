// Çalıştırma: node tools/sim/calistir.mjs bot_savunma [dakika] [bot] [tohum] [yıkım dk] [yıkım aralığı dk]
// Yıkılan batarya ve radarın yerine yenisi (2026-12-16, oyuncu bildirimi: "üssün yanında yıkılan bataryanın tam üstüne hemen yenisini
// kuruyor"). Bütün taraflar bot oynar (demo), rastgele başlangıç yerleri, 200 km, tohumlu: eski ve yeni kod aynı maçı oynar. Sayılan:
// yıkılanın yerine (bataryada 1,5 km, radarda 4 km içine) kurulan yenisi kaç saniye sonra ve en yakın kendi yıkıntısından kaç metre ötede
// başlıyor, sonda kaç yıkıntı duruyor, ayakta kalan batarya; denge için taraf ortalamaları (kazanç, filo, kaybedilen yapı, elenen).
// [yıkım dk] verilirse o dakikadan sonra aralıkla bir batarya ya da radar elle yıkılır (verilmezse yalnız akınların yıktıkları).
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { loadMap } from '../../src/sim/terrain';
import { buildStartSitePool, rollStartSites } from '../../src/sim/startSites';
import { STRUCTURE_DEFS, type Structure } from '../../src/sim/structures/structure';

const MINS = Number(process.argv[2] ?? 240);
const BOTS = Number(process.argv[3] ?? 3);
const SEED = Number(process.argv[4] ?? 1);
const KILL_AT = Number(process.argv[5] ?? 0);
const KILL_EVERY = Number(process.argv[6] ?? 15);
let a = SEED >>> 0;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
loadMap('anakara', 200000);
buildStartSitePool();
const w = new World();
setupCampaign(w, { enemies: BOTS, playerName: 'Deneme', demo: true, sites: rollStartSites(BOTS + 1) ?? undefined });

type Kind = 'aa' | 'radar';
const isDef = (s: Structure): s is Structure & { kind: Kind } => s.kind === 'aa' || s.kind === 'radar';
const gap = (p: { pos: { x: number; z: number } }, q: { pos: { x: number; z: number } }) => Math.hypot(p.pos.x - q.pos.x, p.pos.z - q.pos.z);
/** Aynı noktanın bataryası sayılan uzaklık (m): bot koruduğu noktanın 700 m'si içine kurar; radar yeri 3 km'lik halkada aranır. */
const SAME: Record<Kind, number> = { aa: 1500, radar: 4000 };

const known = new Set(w.structures.map((s) => s.id));
/** Yıkılan batarya ve radarlar; standing: yıkıntısı duruyor. */
const losses: { id: number; team: number; kind: Kind; pos: { x: number; z: number }; t: number; standing: boolean }[] = [];
const dead = new Set<number>();
const lost = new Map<string, number>();
const again: { wait: number; ruin: number; size: number }[] = [];
let elsewhere = 0;
let liveSum = 0;
let liveN = 0;

for (let sec = 1; sec <= MINS * 60; sec++) {
  for (let i = 0; i < 60; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
  if (KILL_AT && sec >= KILL_AT * 60 && (sec - KILL_AT * 60) % (KILL_EVERY * 60) === 0) {
    const live = w.structures.filter((s) => isDef(s) && s.active && !w.teams[s.team].eliminated);
    const s = live[Math.floor(Math.random() * live.length)];
    if (s) w.damageStructure(s, 1e9, 'Deneme', (s.team + 1) % w.teams.length);
  }
  for (const s of w.structures) {
    if (known.has(s.id)) continue;
    known.add(s.id);
    if (!isDef(s)) continue;
    const mine = losses.filter((x) => x.team === s.team);
    const before = mine.filter((x) => x.kind === s.kind && gap(x, s) < SAME[s.kind]);
    if (!before.length) {
      elsewhere++;
      continue;
    }
    // Yıkıntı, yenisi kurulduğu turda kalkabilir: uzaklık o ana dek duranlara
    again.push({ wait: w.time - Math.max(...before.map((x) => x.t)), ruin: Math.min(...mine.filter((x) => x.standing).map((x) => gap(x, s))), size: STRUCTURE_DEFS[s.kind].halfW * 2 });
  }
  const here = new Set(w.structures.map((s) => s.id));
  for (const x of losses) if (x.standing && !here.has(x.id)) x.standing = false;
  for (const s of w.structures) {
    if (!s.destroyed || dead.has(s.id)) continue;
    dead.add(s.id);
    lost.set(s.kind, (lost.get(s.kind) ?? 0) + 1);
    if (isDef(s)) losses.push({ id: s.id, team: s.team, kind: s.kind, pos: { x: s.pos.x, z: s.pos.z }, t: w.time, standing: true });
  }
  if (sec % 60 === 0 && sec > 3600) {
    const alive = w.teams.filter((t) => !t.eliminated).length;
    if (alive) {
      liveSum += w.structures.filter((s) => s.kind === 'aa' && s.active && !w.teams[s.team].eliminated).length / alive;
      liveN++;
    }
  }
}

const med = (v: number[]) => (v.length ? Math.round([...v].sort((x, y) => x - y)[Math.floor(v.length / 2)]) : null);
const least = (v: number[]) => (v.length ? Math.round(Math.min(...v)) : null);
const ruins = w.structures.filter((s) => isDef(s) && s.destroyed);
const n = w.teams.length;
const fleet = w.teams.reduce((sum, t) => sum + w.airbasesOf(t.id).reduce((m, b) => m + b.inventory.length, 0), 0);
console.log(JSON.stringify({
  tohum: SEED, yıkılanSavunma: losses.length, yerineKurulan: again.length, başkaNoktaya: elsewhere,
  enKısaBekleme: least(again.map((x) => x.wait)), ortancaBekleme: med(again.map((x) => x.wait)), onDkdanErken: again.filter((x) => x.wait < 600).length,
  üstÜste: again.filter((x) => x.ruin < x.size).length, enYakınYıkıntı: least(again.map((x) => x.ruin)),
  sondaYıkıntı: ruins.length, ayaktaBatarya: +(liveSum / Math.max(1, liveN)).toFixed(2),
  kazanç: Math.round(w.teams.reduce((s, t) => s + t.earned, 0) / n), düşürme: w.teams.reduce((s, t) => s + t.kills, 0), filo: +(fleet / n).toFixed(1),
  kayıpYapı: [...lost.values()].reduce((x, y) => x + y, 0), kayıpÜs: lost.get('airbase') ?? 0, kayıpFabrika: lost.get('factory') ?? 0, kayıpMaden: lost.get('mine') ?? 0,
  elenen: w.teams.filter((t) => t.eliminated).length,
}));
process.exit(0);
