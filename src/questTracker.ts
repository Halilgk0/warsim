// Günlük görevlerin oyundaki sayacı (2026-12-14; görevler src/net/quests.ts, depo questStore.ts). Harekâta bağlanır: dünyanın
// notlarını (sim/questNotes.ts) ve saniyede bir kazancı ve onarımları okur, görevlerin sayaçlarına ekler.
//
// Sayılmaz: misafir, senaryolar (harekât kimliği boş), basic sandbox mode'daki harekât (para ve süre anahtarları görevleri bedavaya
// bitirir). Öğreticideki harekât gerçek harekâttır, sayılır.

import { SHOP } from './edition';
import { OLD_SITE } from './net/api';
import { BASE_WATCH_M } from './net/quests';
import { isNight, questGains } from './questGains';
import type { World } from './sim/world';
import { addQuest, flushQuests, refreshQuests } from './questStore';
import { currentAccount } from './persist';

/** Görevler bu sürümde açık mı (günlük mağazayla birlikte: ödülü hangar anahtarı). */
export const QUESTS_ON = SHOP && !OLD_SITE;

/** Onarım sayılması için yapının en az bu kadar hasar almış olması (canının payı). */
const REPAIR_FROM = 0.9;

export class QuestTracker {
  private world: World | null = null;
  private team = 0;
  private clock = 0;
  private earned = 0;
  private refund = 0;
  /** Hasarlı kendi yapılarımız (onarılınca sayılır). */
  private hurt = new Set<number>();

  /**
   * Harekât başladı ya da kayıt açıldı (dünya değişti). Sayılıp sayılmayacağına her notta bakılır: eski kaydın harekât kimliği
   * bağlandıktan sonra verilir, oyuncu harekâtın içinde hesaba girebilir.
   */
  attach(w: World, team: number): void {
    if (this.world && this.world !== w) this.world.quest = null;
    this.world = w;
    this.team = team;
    this.hurt.clear();
    const t = w.teams[team];
    this.earned = t?.earned ?? 0;
    this.refund = t?.flow.refund ?? 0;
    if (!QUESTS_ON) return;
    w.quest = (tm, note) => {
      if (tm !== this.team || !this.counts()) return;
      const wd = this.world!;
      const gains = questGains(
        note,
        (at) => isNight(at ?? wd.time),
        (x, z) => wd.airbasesOf(this.team).some((b) => Math.hypot(b.s.pos.x - x, b.s.pos.z - z) < BASE_WATCH_M),
      );
      for (const [id, v] of gains) addQuest(id, v);
    };
    void refreshQuests();
  }

  /** Harekâttan çıkıldı. */
  detach(): void {
    if (this.world) this.world.quest = null;
    this.world = null;
    flushQuests();
  }

  /** Bu dünyada görevler sayılıyor mu. */
  private counts(): boolean {
    const w = this.world;
    return QUESTS_ON && !!w && !!w.campaignId && !w.teams[this.team]?.sandbox && !!currentAccount();
  }

  /** Her kare (gerçek saniye): saniyede bir kazanç ve onarım. */
  update(real: number): void {
    const w = this.world;
    if (!w || !w.quest) return;
    this.clock += real;
    if (this.clock < 1) return;
    this.clock = 0;
    const t = w.teams[this.team];
    if (!t) return;
    if (!this.counts()) {
      // Sayılmayan süre (misafir, sandbox): o arada biriken kazanç ve onarım sonradan sayılmasın
      this.earned = t.earned;
      this.refund = t.flow.refund ?? 0;
      this.hurt.clear();
      return;
    }
    // Kazanç: bütün gelir (maden, kira, görev ödülü, ganimet), iadeler ve satışlar sayılmaz
    const refund = t.flow.refund ?? 0;
    const gain = t.earned - this.earned - (refund - this.refund);
    this.earned = t.earned;
    this.refund = refund;
    if (gain > 0) addQuest('maden-ocagi', Math.floor(gain));
    // Onarım: en az %10 hasar alan kendi yapımız yıkılmadan yeniden tam sağlam oldu (elle ya da itfaiyeyle)
    for (const s of w.structures) {
      if (s.team !== this.team) continue;
      if (s.destroyed) {
        this.hurt.delete(s.id);
        continue;
      }
      const f = s.hp / s.maxHp;
      if (f < REPAIR_FROM) this.hurt.add(s.id);
      else if (f >= 0.999 && this.hurt.delete(s.id)) addQuest('tamir-ekibi', 1);
    }
  }
}
