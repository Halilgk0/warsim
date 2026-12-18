// Çalıştırma: node tools/sim/calistir.mjs gorev_olcum [dakika] [tohum] [taraf]
// Günlük görevlerin zorluğu (2026-12-14; görevler src/net/quests.ts, sayım src/questGains.ts): bütün taraflar bot (demo). Her taraf
// için görevlerin sayaçları saatlik dilimlerde tutulur (oyuncunun bir oturumu kabaca bir saat); sonda her dilimde görevi bitiren taraf
// sayısı ve dilim başına ortalama ilerleme. Ayrıca her not türünün en az bir kez geldiği denetlenir (kancalar yerinde mi).
// Botlar oyuncu gibi oynamaz (eskortlu bombardıman, alçak taarruz, gece seçimi yok): sayılar yalnız kaba bir ölçüdür.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { BASE_WATCH_M, QUESTS } from '../../src/net/quests';
import { isNight, questGains } from '../../src/questGains';
import type { QuestNote } from '../../src/sim/questNotes';

const MINS = Number(process.argv[2] ?? 240);
const SEED = Number(process.argv[3] ?? 1);
const SIDES = Number(process.argv[4] ?? 5);
const SLICE = 60;
let a = SEED >>> 0;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const w = new World();
setupCampaign(w, { enemies: SIDES - 1, playerName: 'Deneme', demo: true });
w.campaignId = 'olcum';

/** Taraf → dilim → görev → sayaç. */
const slices = new Map<number, Record<string, number>[]>();
const kinds = new Map<string, number>();
let slice = 0;
const add = (team: number, id: string, n: number) => {
  const per = slices.get(team) ?? [];
  slices.set(team, per);
  const s = (per[slice] ??= {});
  s[id] = (s[id] ?? 0) + n;
};
w.quest = (team: number, note: QuestNote) => {
  const key = note.k === 'mission' ? `mission:${note.type}:${note.outcome}${note.escorted ? ':eskortlu' : ''}${note.lowLevel ? ':alcak' : ''}` : note.k === 'wreck' && note.mission ? `wreck:${note.mission}` : note.k;
  kinds.set(key, (kinds.get(key) ?? 0) + 1);
  const gains = questGains(note, (at) => isNight(at ?? w.time), (x, z) => w.airbasesOf(team).some((b) => Math.hypot(b.s.pos.x - x, b.s.pos.z - z) < BASE_WATCH_M));
  for (const [id, n] of gains) add(team, id, n);
};

// Kazanç ve onarım: oyundaki gibi saniyede bir (questTracker.ts)
const earned = new Map(w.teams.map((t) => [t.id, t.earned - (t.flow.refund ?? 0)]));
const hurt = new Map(w.teams.map((t) => [t.id, new Set<number>()]));
let night = 0;
for (let m = 1; m <= MINS; m++) {
  for (let sec = 0; sec < 60; sec++) {
    for (let i = 0; i < 60; i++) {
      w.step(1 / 60);
      w.events.length = 0;
    }
    if (isNight(w.time)) night++;
    for (const t of w.teams) {
      const e = t.earned - (t.flow.refund ?? 0);
      const d = e - earned.get(t.id)!;
      earned.set(t.id, e);
      if (d > 0) add(t.id, 'maden-ocagi', d);
      const h = hurt.get(t.id)!;
      for (const s of w.structures) {
        if (s.team !== t.id) continue;
        if (s.destroyed) {
          h.delete(s.id);
          continue;
        }
        const f = s.hp / s.maxHp;
        if (f < 0.9) h.add(s.id);
        else if (f >= 0.999 && h.delete(s.id)) add(t.id, 'tamir-ekibi', 1);
      }
    }
  }
  if (m % SLICE === 0) slice++;
}

const nSlices = Math.ceil(MINS / SLICE);
console.log(`tohum ${SEED}, ${SIDES} taraf, ${MINS} dk; gece payı %${Math.round((night / (MINS * 60)) * 100)}`);
console.log('\nnot türleri: ' + [...kinds].sort((x, y) => x[0].localeCompare(y[0])).map(([k, n]) => `${k} ${n}`).join(', '));
console.log(`\ngörev\thedef\t${Array.from({ length: nSlices }, (_, i) => `${i * SLICE}-${(i + 1) * SLICE} dk (biten/ort.)`).join('\t')}`);
for (const q of QUESTS) {
  const cols: string[] = [];
  for (let s = 0; s < nSlices; s++) {
    let done = 0, sum = 0, n = 0;
    for (const t of w.teams) {
      const v = Math.min(q.target, slices.get(t.id)?.[s]?.[q.id] ?? 0);
      if (v >= q.target) done++;
      sum += v;
      n++;
    }
    cols.push(`${done}/${n} ${q.target >= 1000 ? Math.round(sum / n) : (sum / n).toFixed(1)}`);
  }
  console.log(`${q.id}\t${q.target}\t${cols.join('\t')}`);
}
