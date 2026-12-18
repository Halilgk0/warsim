// Günlük görevlerin simülasyondaki izleri (2026-12-14; görevler src/net/quests.ts, sayan src/questTracker.ts). Dünya, oyun bir
// dinleyici bağladıysa (world.quest) olduğu anda kısa bir not bırakır; başsız simülasyonda ve senaryolarda dinleyici yoktur.
// Notlar kayda yazılmaz, simülasyonun gidişini değiştirmez.

import type { Role } from './aircraft/specs';
import type { MissionOutcome } from './missionResult';
import type { MissionType } from './ai/missions';

export type QuestNote =
  /**
   * Bu taraf bir düşman uçağı düşürdü (uçakla, nişancıyla ya da uçaksavarla). aa: son isabet yerden geldi (uçaksavar; vurulup sonra
   * yere düşen de).
   */
  | { k: 'kill'; role: Role; explode: boolean; intercept: boolean; aa: boolean; x: number; z: number }
  /** Bu taraf bir düşman yapısını yıktı; mission: yıkan bombanın kolunun görevi. */
  | { k: 'wreck'; aa: boolean; mission: MissionType | null }
  /** Bomba bırakıldı (kg). */
  | { k: 'bomb'; kg: number }
  /**
   * Kol görevini bitirdi. destroyed: planın hedef yapısı yıkıldı. escorted: kalkışta eskortu vardı. struckAt: ilk bombanın
   * bırakıldığı dünya zamanı (bırakmadıysa null).
   */
  | { k: 'mission'; type: MissionType; outcome: MissionOutcome; lowLevel: boolean; escorted: boolean; destroyed: boolean; struckAt: number | null }
  /** Birlikte kalkan paket (eskortlar dahil) bitti: büyüklük, kayıp, ana görev başarılı mı. */
  | { k: 'sortie'; type: MissionType; size: number; lost: number; success: boolean }
  /** Araştırma bitti. */
  | { k: 'research' }
  /** Fabrika bir uçak teslim etti. */
  | { k: 'built' };

export type QuestSink = (team: number, note: QuestNote) => void;

/** Birlikte kalkan paketin izi (kollar bunu paylaşır; kayda yazılmaz, kayıt açılınca yoktur). */
export interface Sortie {
  type: MissionType;
  size: number;
  lost: number;
  /** Henüz bitmemiş kol sayısı. */
  open: number;
  success: boolean;
}
