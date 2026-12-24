// Çalıştırma: node tools/sim/calistir.mjs jp_top [dakika] [tohum]
// Japon botu hava savunması: her taraf Japon; araştırılan toplar, bataryalarda takılı toplar. Ayrıca Type 98'den önceki kayıt (başlangıç
// topu Type 96) yüklenince Type 98'in açık, Type 96'nın açık kaldığını ve bataryaların toplarını koruduğunu denetler.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { serializeWorld, deserializeWorld } from '../../src/sim/save';
const MINS = Number(process.argv[2] ?? 240);
let a = Number(process.argv[3] ?? 1) >>> 0;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const w = new World();
setupCampaign(w, { enemies: 2, playerName: 'Deneme', demo: true, nation: 'jp', bots: ['jp', 'jp'] });
const guns = (id: number) => {
  const c: Record<string, number> = {};
  for (const s of w.structures) if (s.team === id && s.aa) for (const m of s.aa.mounts) c[m.weapon] = (c[m.weapon] ?? 0) + 1;
  return Object.entries(c).map(([k, v]) => `${k}×${v}`).join(' ');
};
console.log('başta', w.teams.map((t) => guns(t.id)).join(' | '));
// Eski kayıt: Type 98 yok, bataryalar ve araştırma Type 96 ile başlar
const old = JSON.parse(JSON.stringify(serializeWorld(w, 'campaign')).replaceAll('"aa20j"', '"aa25j"').replaceAll('"hd_20j"', '"hd_25j"'));
const w2 = deserializeWorld(old);
console.log('eski kayıt', w2.teams.map((t) => `${t.research.has('hd_20j')} ${t.research.has('hd_25j')}`).join(' | '), '|', Object.entries(w2.structures.flatMap((s) => s.aa?.mounts ?? []).reduce((c, m) => ({ ...c, [m.weapon]: (c[m.weapon] ?? 0) + 1 }), {} as Record<string, number>)).join(' '));
const n = MINS * 60 * 60;
for (let i = 1; i <= n; i++) {
  w.step(1 / 60);
  w.events.length = 0;
  if (i % (60 * 60 * 80) === 0) for (const t of w.teams) console.log(Math.round(i / 3600), 'dk', t.id, guns(t.id), '| açık:', [...t.research.done].filter((d) => /^hd_\d/.test(d)).join(' '));
}
