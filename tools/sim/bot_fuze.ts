// Çalıştırma: node tools/sim/calistir.mjs bot_fuze [dakika=60] [tohum=1] [bot=3] [isabet: her füze isabetinin dökümü]
// Botların füze kullanımı (2026-12-25): her tarafın üssü yeni ABD jetleriyle dolu, araştırma tamam. Kalkan kolların türü, görevi ve
// füze sayısı; atılan ve isabet eden füzeler; düşürmelerin kaçı füzeyle.
import { World } from '../../src/sim/world';
import type { Aircraft } from '../../src/sim/aircraft/aircraft';
import { setupCampaign } from '../../src/sim/campaign';
import { loadMap } from '../../src/sim/terrain';
import { rollStartSites } from '../../src/sim/startSites';
import { TECH_BY_ID } from '../../src/sim/tech';
import { inSim } from '../../src/sim/rng';
import { newAirframe } from '../../src/sim/structures/airbase';
import { mulberry32 } from '../../src/core/math';

const MINS = Number(process.argv[2] ?? 60);
const SEED = Number(process.argv[3] ?? 1) >>> 0;
const BOTS = Number(process.argv[4] ?? 3);
loadMap('anakara', 200_000);
const sites = rollStartSites(BOTS + 1, mulberry32(SEED)) ?? undefined;
const w = new World(SEED);
setupCampaign(w, { enemies: BOTS, playerName: '', demo: true, sites, sandbox: { money: 60000, era: 4 }, nation: 'us', bots: ['us', 'us', 'us', 'us'].slice(0, BOTS) as never });
inSim(w, () => {
  for (const t of w.teams) {
    for (const id of Object.keys(TECH_BY_ID)) t.research.done.add(id);
    const ab = w.structures.find((x) => x.team === t.id && x.airbase)!.airbase!;
    ab.inventory.length = 0;
    for (const id of ['f100d', 'f8u2', 'a4b', 'f84f', 'b57b', 'f9f2']) for (let i = 0; i < 4; i++) ab.addAirframe(newAirframe(id, i));
  }
});
// Her isabet: hedef, tapadaki uzaklık, verilen hasar, hedefin sonu (60 sn içinde düştü mü)
interface Hit { ac: Aircraft; t: number; dmg: number; n: number; hp0: number; near: number; end: string; owner: string; aimed: boolean }
const hits: Hit[] = [];
const oh = w.hitAircraft.bind(w);
w.hitAircraft = (tgt, amt, cal, dir, att, sn, st, belt, zone, eng, weapon) => {
  if (weapon) {
    let h = hits.find((x) => x.ac === tgt && x.t === w.time);
    if (!h) {
      const ms = w.missiles.reduce<number>((b, m) => Math.min(b, m.pos.distanceTo(tgt.pos)), 1e9);
      hits.push(h = { ac: tgt, t: w.time, dmg: 0, n: 0, hp0: tgt.hp, near: ms, end: '', owner: `${att?.spec.id ?? '?'}`, aimed: tgt.team !== st });
    }
    h.dmg += amt;
    h.n++;
  }
  oh(tgt, amt, cal, dir, att, sn, st, belt, zone, eng, weapon);
};
// Günlük eski satırları atar: düşürmeler yazılırken toplanır
const kills: string[] = [];
const ol = w.log.bind(w);
w.log = (...a: Parameters<World['log']>) => {
  if (a[2] === 'kill') kills.push(a[0]);
  ol(...a);
};
const seen = new Set<number>();
const sorties = new Map<string, number>();
let fired = 0;
let burst = 0;
let hit = 0;
const shooters = new Map<number, number>();
for (let s = 0; s < MINS * 3600; s++) {
  w.step(1 / 60);
  for (const e of w.events) {
    if (e.kind === 'missileLaunch') {
      fired++;
      shooters.set(e.id, w.time);
    } else if (e.kind === 'missileBurst') {
      burst++;
      if (e.hit) hit++;
    }
  }
  w.events.length = 0;
  if (s % 30) continue;
  for (const h of hits) if (!h.end && (h.ac.status !== 'flying' || w.time - h.t > 90)) h.end = h.ac.status !== 'flying' ? `düştü ${Math.round(w.time - h.t)} sn` : 'uçuyor';
  for (const a of w.aircraft) {
    if (seen.has(a.id)) continue;
    seen.add(a.id);
    const k = `${a.spec.id} ${a.flight?.plan.type ?? '-'} ${a.missileCount} füze`;
    sorties.set(k, (sorties.get(k) ?? 0) + 1);
  }
}
console.log(JSON.stringify({ dk: MINS, tohum: SEED, atilan: fired, patlayan: burst, isabet: hit, dusurme: kills.length, fuzeyle: kills.filter((t) => t.includes('AIM-9')).length }));
console.log([...sorties].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${n}× ${k}`).join(' | '));
if (process.argv[5] === 'isabet') {
  for (const h of hits) console.log(`  ${h.owner} → ${h.ac.spec.id}${h.aimed ? '' : ' (DOST)'} uzaklık ${h.near.toFixed(1)} m, hasar ${h.dmg.toFixed(0)} (${h.n} parça) / can ${h.hp0.toFixed(0)} → ${h.end || 'bitmedi'}`);
} else for (const t of kills.slice(0, 12)) console.log('  ' + t);
