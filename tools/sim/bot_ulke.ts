// Çalıştırma: node tools/sim/calistir.mjs bot_ulke [dakika] [bot] [tohum] [ülkeler]
// Ülkeli botlar (2026-12-10): bütün taraflar bot (demo); `ülkeler` virgüllü (ilk taraf 0, sonra botlar; ör. de,uk,su,us,jp),
// "-" verilirse herkes ülkesiz (eski davranış, karşılaştırma için). Taraf başına: ülke, kazanç, düşürme, filo, en büyük filo,
// araştırılan uçak sayısı, en yeni avcı ve bombardıman/saldırı uçağı, kaybedilen yapı, elenme; ayrıca 60 dakikada bir en yeni avcı.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { SPECS } from '../../src/sim/aircraft/specs';
import { bestUnlocked } from '../../src/sim/commander';
import type { NationId } from '../../src/sim/nations';

const MINS = Number(process.argv[2] ?? 240);
const BOTS = Number(process.argv[3] ?? 4);
const SEED = Number(process.argv[4] ?? 1);
const NATS = process.argv[5] ?? '-';
let a = SEED >>> 0;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const list = NATS === '-' ? [] : (NATS.split(',') as NationId[]);
const w = new World();
setupCampaign(w, { enemies: BOTS, playerName: 'Deneme', demo: true, nation: list[0], bots: list.slice(1) });
const lost = new Map<number, number>();
const dead = new Set<number>();
const best = (id: number) => {
  const r = w.teams[id].research;
  const f = bestUnlocked(r, 'fighter', 1)[0];
  const s = [...bestUnlocked(r, 'bomber', 1), ...bestUnlocked(r, 'diveBomber', 1), ...bestUnlocked(r, 'attacker', 1)].sort((x, y) => y.year - x.year)[0];
  return `${f?.abbr ?? '-'} / ${s?.abbr ?? '-'}`;
};
const timeline: Record<number, string[]> = {};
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
  if (m % 60 === 0) for (const t of w.teams) (timeline[t.id] ??= []).push(`${m}:${best(t.id)}`);
}
const rows = w.teams.map((t) => {
  const fleet = w.airbasesOf(t.id).reduce((n, b) => n + b.inventory.length, 0);
  const acs = [...t.research.done].filter((id) => id.startsWith('ac_') && SPECS[id.slice(3)]).length;
  return { ülke: t.nation ?? '-', kazanç: Math.round(t.earned), düşürme: t.kills, filo: fleet, enBüyükFilo: t.peakFleet, uçak: acs, araştırma: t.research.done.size, kaybedilenYapı: lost.get(t.id) ?? 0, elendi: t.eliminated, seyir: timeline[t.id]?.join(' | ') };
});
console.log(JSON.stringify({ tohum: SEED, takımlar: rows }));
process.exit(0);
