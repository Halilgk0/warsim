// Çalıştırma: node tools/sim/calistir.mjs akin_savunma [koşu] [akın,…] [batarya,…]   (ör. akin_savunma 6 a4b abd_eski,abd_fuze)
// Akın karşılaştırması (2027-01-02, ikinci nesil hava savunma araçları): aynı akın fabrikayı koruyan dört yuvalı bataryaya gelir; bataryadaki araçlar
// değişince kaç uçak kaybediliyor, kaç koşuda bombalar bırakılıyor. Oyun dengesi için: kayıp çok artarsa araçların sayısı ve fiyatı ayarlanır.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import { AA_WEAPONS, type AAWeaponId } from '../../src/sim/structures/airDefense';
import type { MissionType } from '../../src/sim/ai/missions';

interface Raid { spec: string; n: number; type: MissionType; alt: number; low?: boolean; secs: number }
const RAIDS: Record<string, Raid> = {
  il2: { spec: 'il2m3', n: 8, type: 'attack', alt: 110, low: true, secs: 300 },
  ju87: { spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  f84: { spec: 'f84g', n: 8, type: 'attack', alt: 110, low: true, secs: 240 },
  a4b: { spec: 'a4b', n: 8, type: 'attack', alt: 110, low: true, secs: 240 },
  su7: { spec: 'su7b', n: 8, type: 'attack', alt: 110, low: true, secs: 240 },
  canberra: { spec: 'canberra', n: 6, type: 'levelBomb', alt: 8000, secs: 300 },
  b17: { spec: 'b17g', n: 8, type: 'levelBomb', alt: 6500, secs: 420 },
};
const SITES: Record<string, AAWeaponId[]> = {
  abd_eski: ['m163', 'm163', 'm42', 'm42'],
  abd_radar: ['xm246', 'xm246', 'm163', 'm42'],
  abd_fuze: ['chaparral', 'chaparral', 'm163', 'm42'],
  abd_hepsi: ['chaparral', 'chaparral', 'xm246', 'xm246'],
  alman_eski: ['kugelblitz', 'kugelblitz', 'ostwind2', 'ostwind2'],
  alman_radar: ['gepard', 'gepard', 'kugelblitz', 'ostwind2'],
  alman_fuze: ['strela10', 'strela10', 'kugelblitz', 'ostwind2'],
  alman_hepsi: ['strela10', 'strela10', 'gepard', 'gepard'],
};

const runs = Number(process.argv[2] ?? 4);
const raids = process.argv[3]?.split(',') ?? Object.keys(RAIDS);
const sites = process.argv[4]?.split(',') ?? Object.keys(SITES);

console.log('akın      batarya       bedeli     koşu  gelen  düşen/koşu  bombayı bırakan');
for (const r of raids) {
  const c = RAIDS[r];
  for (const k of sites) {
    let lost = 0;
    let struck = 0;
    for (let i = 0; i < runs; i++) {
      const w = new World();
      const t = theater(w, { forward: false, redFactoryAA: SITES[k], redFactorySensors: ['rangefinder'], redFactoryLevel: 3 });
      const f = t.redFactory.pos;
      const g = groundLevel(f.x, f.z);
      const start = f.clone().add(new Vector3(-24000, 0, -2000));
      start.y = c.low ? groundLevel(start.x, start.z) + 150 : g + c.alt;
      const edit = c.low
        ? { targetStructureId: t.redFactory.id, lowLevel: true, agl: c.alt, passes: 2 }
        : { targetStructureId: t.redFactory.id, altitude: g + c.alt };
      const fl = w.spawnAirborneFlight(0, c.spec, c.n, start, c.low && c.spec !== 'il2m3' ? 170 : 85, plan(c.type, c.spec, edit), t.blueMain);
      for (let n = 0; n < c.secs * 60; n++) {
        w.step(1 / 60);
        w.events.length = 0;
      }
      lost += fl.stats.losses;
      if (fl.stats.struck) struck++;
    }
    const cost = SITES[k].reduce((a, id) => a + AA_WEAPONS[id].cost, 0);
    console.log(`${r.padEnd(9)} ${k.padEnd(12)} ${String(cost).padStart(7)} kr  ${String(runs).padStart(4)}  ${String(c.n).padStart(5)}  ${(lost / runs).toFixed(2).padStart(10)}  ${struck}/${runs}`);
  }
}
process.exit(0);
