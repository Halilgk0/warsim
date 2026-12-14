// Çalıştırma: node tools/sim/calistir.mjs bot_jet [dakika] [tohum] [ülkeler]
// Botların jet çağına geçişi (2026-12-14, oyuncu bildirimi #88): bütün taraflar bot (demo), `ülkeler` virgüllü (ilk taraf 0, sonra
// botlar; varsayılan de,uk,su,us,jp). Saatte bir: yaşayan taraf, toplam filo, jet avcısı araştırmış ve filosunda jet olan taraf, filodaki
// jet, hava üssü, üç üslü taraf, avcıların ortalama azami hızı. Sonda taraf başına ilk jetin araştırıldığı ve filoya girdiği dakika,
// uçak araştırma sırası. Karşılaştırma için tohum başına ülke sırasını kaydırarak 6–10 tohum × 420–600 dk koşulur (tek koşu çok oynak).
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { SPECS } from '../../src/sim/aircraft/specs';
import type { NationId } from '../../src/sim/nations';

const MINS = Number(process.argv[2] ?? 420);
const SEED = Number(process.argv[3] ?? 1);
const list = (process.argv[4] ?? 'de,uk,su,us,jp').split(',') as NationId[];
let a = SEED >>> 0;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const w = new World();
setupCampaign(w, { enemies: list.length - 1, playerName: 'Deneme', demo: true, nation: list[0], bots: list.slice(1) });

const jetFighter = (specId: string | undefined) => {
  const sp = specId ? SPECS[specId] : undefined;
  return !!sp && sp.role === 'fighter' && sp.engine.kind === 'jet';
};
const firstJet = new Map<number, number>();
const firstFlown = new Map<number, number>();
const order = new Map<number, string[]>();
const seen = new Map<number, Set<string>>();
const startDone = new Map<number, Set<string>>(w.teams.map((t) => [t.id, new Set(t.research.done)]));

for (let m = 1; m <= MINS; m++) {
  for (let i = 0; i < 3600; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
  for (const t of w.teams) {
    const done = t.research.done;
    const sn = seen.get(t.id) ?? new Set<string>();
    seen.set(t.id, sn);
    for (const id of done) {
      if (!id.startsWith('ac_') || sn.has(id)) continue;
      sn.add(id);
      if (startDone.get(t.id)!.has(id)) continue;
      const sp = SPECS[id.slice(3)];
      order.set(t.id, [...(order.get(t.id) ?? []), `${m}:${sp?.abbr ?? id}`]);
      if (jetFighter(id.slice(3)) && !firstJet.has(t.id)) firstJet.set(t.id, m);
    }
    if (!firstFlown.has(t.id) && w.airbasesOf(t.id).some((b) => b.inventory.some((af) => SPECS[af.specId].engine.kind === 'jet'))) firstFlown.set(t.id, m);
  }
  if (m % 60 !== 0) continue;
  const alive = w.teams.filter((t) => !t.eliminated);
  let fleet = 0, jets = 0, vSum = 0, nF = 0, bases = 0, three = 0, flying = 0;
  for (const t of alive) {
    const bs = w.airbasesOf(t.id);
    bases += bs.length;
    if (bs.length >= 3) three++;
    let own = 0;
    for (const b of bs) for (const af of b.inventory) {
      const sp = SPECS[af.specId];
      fleet++;
      if (sp.engine.kind === 'jet') own++;
      if (sp.role === 'fighter') {
        vSum += sp.vMax * 3.6;
        nF++;
      }
    }
    jets += own;
    if (own) flying++;
  }
  const researched = alive.filter((t) => firstJet.has(t.id)).length;
  console.log(`${m} dk: yaşayan ${alive.length}/${w.teams.length}, filo ${fleet}, jet avcısı araştıran ${researched}, jet uçuran ${flying} (filoda ${jets} jet), üs ${bases} (3 üslü ${three}), avcı ort. ${nF ? Math.round(vSum / nF) : 0} km/sa`);
}
console.log('\ntaraf\tülke\telendi\tilk jet\tfiloda\tüs\tsıra');
for (const t of w.teams) {
  console.log([t.id, t.nation ?? '-', t.eliminated ? 'evet' : '-', firstJet.get(t.id) ?? '-', firstFlown.get(t.id) ?? '-', w.airbasesOf(t.id).length, (order.get(t.id) ?? []).join(' ')].join('\t'));
}
process.exit(0);
