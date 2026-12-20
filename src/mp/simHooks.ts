// Çok oyunculu oturumun simülasyona dokunduğu yerler (2026-12-20; mp/session.ts): tohumlu dünya, simülasyon bağlamı (rastgelelik ve
// kimlikler o dünyanın) ve dünyanın özeti. Belirlenimci simülasyon (det dalı) birleşince gerçekleri gelir:
// new World(seed >>> 0), w.run(fn), sim/stateHash.ts stateHash(w). O zamana dek akışı (tur, emir, eşitleme) denemek için yer tutucular.

import { World } from '../sim/world';

/** Odanın tohumuyla dünya (her cihazda aynı rastgelelik). */
export function seededWorld(seed: number): World {
  void seed;
  return new World();
}

/** Simülasyon bağlamında çalıştır: emirler ve oyuncu olayları turun başında bunun içinde işlenir. */
export function inSim<T>(w: World, fn: () => T): T {
  void w;
  return fn();
}

/** Dünyanın özeti (roomProto.ts HASH_EVERY). Yer tutucu kaba: saat ve sayılar. */
export function worldHash(w: World): string {
  return `${w.time.toFixed(3)}|${w.aircraft.length}|${w.structures.length}|${w.teams.map((t) => Math.round(t.money)).join(',')}`;
}
