// Çalıştırma: node tools/sim/calistir.mjs bot_fabrika [dakika] [bot] [tohum] [yıkım dakikası] [yeniden yıkım aralığı, dk; 0 = bir kez]
// Fabrikası yıkılan bot (2026-12-11, oyuncu bildirimleri #76, #81: "fabrikalarını hemen bombaladım, iki saat sonra bile yenisini
// kuramadılar"). Oyuncu tarafı da bot oynar (demo). Belirtilen dakikada 1. botun bütün fabrikaları yıkılır; ölçülen: yeni fabrikanın
// kurulduğu ve bittiği dakika, yıkımdan sonra verilen uçak siparişi, hangarlardaki uçak sayısı (60/120/180/240. dk), elenen taraf.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';

const MINS = Number(process.argv[2] ?? 240);
const BOTS = Number(process.argv[3] ?? 2);
const SEED = Number(process.argv[4] ?? 0);
const AT = Number(process.argv[5] ?? 20);
const AGAIN = Number(process.argv[6] ?? 0);
const VICTIM = 1;
if (SEED) {
  // Tohumlu rastgele (mulberry32): eski ve yeni kod aynı oyunu oynasın
  let a = SEED >>> 0;
  Math.random = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const w = new World();
setupCampaign(w, { enemies: BOTS, playerName: 'Deneme', demo: true });

const orders = new Map<number, number>();
const proto = Object.getPrototypeOf(w) as World;
const order = proto.orderAircraft;
proto.orderAircraft = function (this: World, s, id) {
  const ok = order.call(this, s, id);
  if (ok && this.time >= AT * 60) orders.set(s.team, (orders.get(s.team) ?? 0) + 1);
  return ok;
};
const factories = (t: number) => w.structures.filter((s) => s.team === t && s.kind === 'factory' && !s.destroyed);
const hangar = (t: number) => w.airbasesOf(t).reduce((a, b) => a + b.inventory.length, 0);
let placed = -1;
let done = -1;
let razes = 0;
const fleet: string[] = [];
const ruins = () => w.structures.filter((s) => s.team === VICTIM && s.kind === 'factory' && s.destroyed).length;
// IZ=1: kurbanın kaybettiği yapılar, parası ve elenme anı
const TRACE = !!process.env.IZ;
const lost = new Set<number>();
for (let m = 1; m <= MINS; m++) {
  for (let i = 0; i < 3600; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
  if (TRACE) {
    const tm = w.teams[VICTIM];
    for (const s of w.structures) {
      if (s.team !== VICTIM || !s.destroyed || lost.has(s.id)) continue;
      lost.add(s.id);
      console.log(`  ${m}. dk: ${s.kind} yıkıldı (para ${Math.round(tm.money)}, üs ${w.airbasesOf(VICTIM).length}, fabrika ${factories(VICTIM).length})`);
    }
    if (m % 10 === 0) console.log(`  ${m}. dk: para ${Math.round(tm.money)}, hangar ${hangar(VICTIM)}, üs ${w.airbasesOf(VICTIM).length}, fabrika ${factories(VICTIM).map((s) => Math.round(s.build * 100) + '%').join(',') || '-'}${tm.eliminated ? ' ELENDİ' : ''}`);
  }
  if (m === AT || (AGAIN > 0 && m > AT && (m - AT) % AGAIN === 0)) {
    for (const s of factories(VICTIM)) w.damageStructure(s, 1e9, 'Deneme', 0);
    razes++;
    placed = -1;
    done = -1;
  }
  if (m > AT) {
    const f = factories(VICTIM);
    if (placed < 0 && f.length) placed = m;
    if (done < 0 && f.some((s) => s.build >= 1)) done = m;
  }
  if (m % 60 === 0) fleet.push(Array.from({ length: BOTS + 1 }, (_, t) => (w.teams[t].eliminated ? 'x' : hangar(t))).join('/'));
}
const out = (v: number) => (v < 0 ? 'yok' : `${v}. dk`);
const elim = w.teams.map((t, i) => (t.eliminated ? i : -1)).filter((i) => i >= 0);
console.log(
  `FABRIKA tohum ${SEED}: ${razes} yıkım (${AT}. dk${AGAIN ? `, ${AGAIN} dk arayla` : ''}) | son yıkımdan sonra fabrika kuruldu ${out(placed)}, bitti ${out(done)} | ` +
    `yıkıntı ${ruins()} | sipariş (yıkımdan sonra, takım 0..${BOTS}) ${Array.from({ length: BOTS + 1 }, (_, t) => orders.get(t) ?? 0).join('/')} | ` +
    `hangar (saat başı, takım 0/1/…) ${fleet.join('  ')} | para (kurban) ${Math.round(w.teams[VICTIM].money)} | elenen ${elim.length ? elim.join(',') : 'yok'}`,
);
