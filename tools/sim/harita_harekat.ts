// Çalıştırma: node tools/sim/calistir.mjs harita_harekat [harita] [dakika] [bot] [tohum] [km]
// Bir haritada botlu harekât (oyuncu tarafı da bot, demo), oyundaki gibi rastgele başlangıç yerleriyle. Kanyonlar'ı herkese açmadan
// önce (2026-12-03) Anakara ile karşılaştırmak için: uçak kayıpları nedenine göre (kendi kazası, iniş kazası, düşürülen), kalkan
// uçak, görev türleri, kurulan yapılar, yer bulunamayan yerleşimler, sütuna çarpan uçak.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { loadMap, groundLevel, terrainHeight } from '../../src/sim/terrain';
import { buildStartSitePool, rollStartSites } from '../../src/sim/startSites';
import { pillarTop } from '../../src/sim/pillars';

const MAP = process.argv[2] ?? 'kanyon';
const MINS = Number(process.argv[3] ?? 180);
const BOTS = Number(process.argv[4] ?? 3);
const SEED = Number(process.argv[5] ?? 1);
const KM = Number(process.argv[6] ?? 200);
let a = SEED >>> 0;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
loadMap(MAP, KM * 1000);
buildStartSitePool();
const sites = rollStartSites(BOTS + 1, Math.random);
if (!sites) console.log('UYARI: başlangıç yeri bulunamadı, sabit yerler');
const w = new World();
setupCampaign(w, { enemies: BOTS, playerName: 'Deneme', demo: true, sites: sites ?? undefined });

const causes = new Map<string, number>();
let pillarHits = 0;
let launched = 0;
const types = new Map<string, number>();
const proto = Object.getPrototypeOf(w) as World & { crash: (ac: unknown, r: string | null) => void };
const crash = proto.crash;
proto.crash = function (this: World, ac: { pos: { x: number; y: number; z: number } }, reason: string | null) {
  const key = reason ?? 'düşürüldü / parçalandı';
  causes.set(key, (causes.get(key) ?? 0) + 1);
  // Sütun: çarpma noktasında zemin araziden belirgin yüksekse kaya sütunudur
  if (reason && groundLevel(ac.pos.x, ac.pos.z) > terrainHeight(ac.pos.x, ac.pos.z) + 20 && pillarTop(ac.pos.x, ac.pos.z) > -Infinity) {
    pillarHits++;
    const x = ac as unknown as { spec: { id: string }; vel: { length(): number }; brain: { ops: { mode: string } }; flight?: { plan: { type: string; altitude?: number; lowLevel?: boolean }; phase: string } };
    console.log(`  SÜTUN: ${Math.round(this.time / 60)}. dk ${x.spec.id} ${x.flight?.plan.type ?? '-'} evre ${x.flight?.phase ?? '-'} ops ${x.brain.ops.mode} y ${Math.round(ac.pos.y)} arazi ${Math.round(terrainHeight(ac.pos.x, ac.pos.z))} hız ${Math.round((x as unknown as { speed: number }).speed * 3.6)} km/sa, plan irtifa ${x.flight?.plan.altitude ?? '-'} alçak ${x.flight?.plan.lowLevel ?? '-'}`);
  }
  return crash.call(this, ac, reason);
};
const launch = proto.launchPackage;
proto.launchPackage = function (this: World, base, plan, groups, escorts) {
  launched += groups.reduce((s, g) => s + g.count, 0) + escorts.reduce((s, g) => s + g.count, 0);
  types.set(plan.type, (types.get(plan.type) ?? 0) + 1);
  return launch.call(this, base, plan, groups, escorts);
};
const t0 = Date.now();
for (let m = 1; m <= MINS; m++) {
  for (let i = 0; i < 3600; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
}
const kinds = new Map<string, number>();
for (const s of w.structures) if (!s.destroyed) kinds.set(s.kind, (kinds.get(s.kind) ?? 0) + 1);
const fleet = w.aircraft.filter((x) => x.status !== 'dead').length;
const alive = w.teams.filter((_, i) => w.structures.some((s) => s.team === i && s.kind === 'airbase' && !s.destroyed)).length;
const destroyed = w.structures.filter((s) => s.destroyed).length;
console.log(`${MAP} ${KM} km tohum ${SEED}, ${MINS} dk, ${BOTS + 1} taraf (${((Date.now() - t0) / 1000).toFixed(0)} sn)`);
console.log(`  kalkan uçak ${launched}, görev ${[...types].map(([k, v]) => `${k} ${v}`).join(', ')}`);
console.log(`  kayıp: ${[...causes].sort((x, y) => y[1] - x[1]).map(([k, v]) => `${k} ${v}`).join(', ')}; sütuna çarpan ${pillarHits}`);
console.log(`  sonunda filo ${fleet}, yıkılan yapı ${destroyed}, üssü kalan taraf ${alive}`);
console.log(`  yapılar: ${[...kinds].sort((x, y) => y[1] - x[1]).map(([k, v]) => `${k} ${v}`).join(', ')}`);
