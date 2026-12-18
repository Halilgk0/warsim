// Günlük görevler: simülasyon notunun görevlere katkısı (2026-12-14; saf: oyun ve başsız ölçüm aynısını kullanır, questTracker.ts,
// tools/sim/gorev_olcum.ts). Görevlerin tanımı src/net/quests.ts, notlar src/sim/questNotes.ts.

import { NIGHT_FROM, NIGHT_TO, NO_LOSS_MIN } from './net/quests';
import { dayHour } from './render/atmosphere';
import type { QuestNote } from './sim/questNotes';

/** Oyunun saatine göre gece mi (quests.ts NIGHT_FROM–NIGHT_TO). */
export function isNight(time: number): boolean {
  const h = dayHour(time);
  return h >= NIGHT_FROM || h < NIGHT_TO;
}

const BOMB_MISSIONS = new Set(['levelBomb', 'diveBomb']);

/**
 * Bir notun görevlere katkısı: [görev, miktar]. night: o an (ya da verilen anda) gece mi; nearBase: nokta kendi hava üssümüzün
 * yakınında mı. Saf (sınama için dışa açık).
 */
export function questGains(n: QuestNote, night: (t?: number) => boolean, nearBase: (x: number, z: number) => boolean): [string, number][] {
  const out: [string, number][] = [];
  switch (n.k) {
    case 'kill':
      out.push(['kis-devriyesi', 1]);
      if (n.role === 'bomber' || n.role === 'diveBomber') out.push(['bombaci-avi', 1]);
      if (n.explode) out.push(['havai-fisek', 1]);
      if (n.intercept) out.push(['kapida-karsila', 1]);
      if (nearBase(n.x, n.z)) out.push(['panayir-nobeti', 1]);
      if (night()) out.push(['gece-kusu', 1]);
      if (n.aa) out.push(['kale-duvari', 1]);
      break;
    case 'wreck':
      out.push(['hediye-paketi', 1]);
      if (n.mission === 'diveBomb') out.push(['bacadan-inis', 1]);
      if (n.aa) out.push(['sessiz-gece', 1]);
      break;
    case 'bomb':
      out.push(['agir-yuk', n.kg]);
      break;
    case 'mission': {
      const ok = n.outcome === 'success';
      if (ok && n.type === 'attack' && n.lowLevel) out.push(['alcaktan-surpriz', 1]);
      if (BOMB_MISSIONS.has(n.type) && n.escorted && n.destroyed) out.push(['eskortlu-teslimat', 1]);
      if (ok && BOMB_MISSIONS.has(n.type) && night(n.struckAt ?? undefined)) out.push(['gece-baskini', 1]);
      break;
    }
    case 'sortie':
      if (n.type !== 'ferry' && n.size >= NO_LOSS_MIN && n.lost === 0 && n.success) out.push(['kayipsiz-donus', 1]);
      break;
    case 'research':
      out.push(['atolye', 1]);
      break;
    case 'built':
      out.push(['uretim-bandi', 1]);
      break;
  }
  return out;
}
