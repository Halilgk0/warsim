// Çalıştırma: node tools/sim/calistir.mjs bot_denge [dakika] [bot] [tohum]
// Bot dengesi karnesi (2026-12-01): bütün taraflar bot oynar (demo), tohumlu rastgele (eski ve yeni kod aynı oyunu oynar).
// Sonunda taraf başına: kazanç, düşürme, filo (hangar), en büyük filo, konut kapasitesi, sağlam şehir binası, yol, kaybedilen
// yapı, elenme. Bot değişikliği eski kodla aynı tohumlarda karşılaştırılır (CLAUDE.md: en az 240 dk).
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';

const MINS = Number(process.argv[2] ?? 240);
const BOTS = Number(process.argv[3] ?? 2);
const SEED = Number(process.argv[4] ?? 1);
let a = SEED >>> 0;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const w = new World();
setupCampaign(w, { enemies: BOTS, playerName: 'Deneme', demo: true });
const lost = new Map<number, number>();
const dead = new Set<number>();
for (let m = 1; m <= MINS; m++) {
  for (let i = 0; i < 3600; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
  for (const s of w.structures) {
    if (s.destroyed && !dead.has(s.id)) {
      dead.add(s.id);
      lost.set(s.team, (lost.get(s.team) ?? 0) + 1);
    }
  }
}
const rows = w.teams.map((t) => {
  const fleet = w.airbasesOf(t.id).reduce((n, b) => n + b.inventory.length, 0);
  const city = w.structures.filter((s) => s.team === t.id && s.def.category === 'city' && !s.destroyed).length;
  const roads = w.roads.filter((r) => r.team === t.id).length;
  return { kazanç: Math.round(t.earned), düşürme: t.kills, filo: fleet, enBüyükFilo: t.peakFleet, kapasite: t.personnel.capacity, şehir: city, yol: roads, kaybedilenYapı: lost.get(t.id) ?? 0, elendi: t.eliminated };
});
console.log(JSON.stringify({ tohum: SEED, takımlar: rows }));
process.exit(0);
