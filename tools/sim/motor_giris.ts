// motorlar.mjs'in tarayıcıya ve Node'a yüklediği giriş: dmath denetimi ve başsız simülasyonun özet dizisi.
import { dmathCompare } from './dmath_ortak';
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { loadMap } from '../../src/sim/terrain';
import { rollStartSites } from '../../src/sim/startSites';
import { setSimGuard, simGuardCount } from '../../src/sim/rng';
import { stateHash } from '../../src/sim/stateHash';
import { mulberry32 } from '../../src/core/math';
import { LANG } from '../../src/i18n';

export interface SimRun {
  minutes: number;
  bots: number;
  seed: number;
  map: string;
  size: number;
}

/** Bot harekâtı (oyuncu da bot): başta ve her oyun dakikasında dünya özeti. */
function sim(o: SimRun) {
  setSimGuard('throw');
  const t0 = performance.now();
  loadMap(o.map, o.size);
  const mapMs = performance.now() - t0;
  const sites = rollStartSites(o.bots + 1, mulberry32(o.seed)) ?? undefined;
  const w = new World(o.seed);
  setupCampaign(w, { enemies: o.bots, playerName: '', demo: true, sites });
  w.santa.enabled = true;
  const hashes = [stateHash(w)];
  const t1 = performance.now();
  for (let m = 0; m < o.minutes; m++) {
    for (let i = 0; i < 3600; i++) {
      w.step(1 / 60);
      w.events.length = 0;
    }
    hashes.push(stateHash(w));
  }
  const stepMs = performance.now() - t1;
  return { lang: LANG, mapMs, stepMs, hashes, guard: simGuardCount(), aircraft: w.aircraft.length, structures: w.structures.length };
}

const api = {
  dmath: (n: number) => dmathCompare(n),
  sim,
};
(globalThis as unknown as { __motor: typeof api }).__motor = api;
