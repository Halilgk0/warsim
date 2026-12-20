// Çok oyunculu oturumun simülasyona dokunduğu yerler (2026-12-20; mp/session.ts): tohumlu dünya, simülasyon bağlamı (rastgelelik ve
// kimlikler o dünyanın) ve dünyanın özeti. Belirlenimci simülasyonun (sim/rng.ts, sim/dmath.ts, sim/stateHash.ts) üstüne ince kat.

import { World } from '../sim/world';
import { stateHash } from '../sim/stateHash';

/** Odanın tohumuyla dünya (her cihazda aynı rastgelelik). */
export function seededWorld(seed: number): World {
  return new World(seed >>> 0);
}

/** Simülasyon bağlamında çalıştır: emirler ve oyuncu olayları turun başında bunun içinde işlenir. */
export function inSim<T>(w: World, fn: () => T): T {
  return w.run(fn);
}

/** Dünyanın özeti (roomProto.ts HASH_EVERY): her cihazda aynı adımda aynı olmalı. */
export function worldHash(w: World): string {
  return stateHash(w);
}
