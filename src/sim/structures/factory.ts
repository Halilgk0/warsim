import type { Structure } from './structure';
import type { World } from '../world';
import { SPECS } from '../aircraft/specs';
import { AA_WEAPONS, gunBuildTime, type AAWeaponId } from './airDefense';
import { newAirframe, type Airbase } from './airbase';
import { L } from '../../i18n';

export interface ProductionItem {
  specId: string;
  progress: number;
  /** Siparişte ödenen tutar (iptalde iade için). */
  paid: number;
  /** Bakım personeli kuralından önceki kayıttan: bakımcı istemez, teslim edilen uçak da istemez. */
  noMaint?: boolean;
}

/** Teslim edilemeyen uçağın nedeni ve çaresi (günlük, bildirim ve üretim penceresi). */
export function stallText(why: 'full' | 'nobase', name: string): string {
  return why === 'full'
    ? L(`${name} bitti ama teslim edilemiyor: bütün hangarlar dolu. Uçak sat, yeni üs kur ya da üsse "Ek hangarlar" yükseltmesini yap.`,
      `${name} is finished but cannot be delivered: every hangar is full. Sell aircraft, build a new base or give a base the "Extra hangars" upgrade.`)
    : L(`${name} bitti ama teslim edilemiyor: sağlam hava üssü yok. Bir üs kur ya da onar.`,
      `${name} is finished but cannot be delivered: there is no working airbase. Build or repair one.`);
}

/** Bantta en çok bu kadar sipariş (uçak ve top ayrı ayrı). */
export const QUEUE_MAX = 30;

export interface GunItem {
  gun: AAWeaponId;
  progress: number;
  paid: number;
}

/**
 * Fabrika: uçakları sırayla üretir, bitince teslim üssüne verir: oyuncunun seçtiği (deliverTo), yoksa bağlı olduğu üs,
 * yoksa en yakın üs; seçilen üs çalışmıyorsa ya da hangarı doluysa en yakın uygun üsse. Uçaksavar topları ayrı bantta, aynı anda üretilir
 * ve takım deposuna girer.
 */
export class Factory {
  readonly queue: ProductionItem[] = [];
  readonly gunQueue: GunItem[] = [];
  /** Kuyruk boşalınca kendiliğinden tekrar et. */
  repeat = false;
  /** Oyuncunun seçtiği teslim üssü (yapı kimliği; null: bağlı olduğu üs, yoksa en yakın üs). */
  deliverTo: number | null = null;
  /**
   * Süresi dolan uçak teslim edilemiyor: 'full' bütün hangarlar dolu, 'nobase' sağlam üs yok (null: bekleyen yok). Kayda
   * yazılmaz, her adımda yeniden bulunur. Eskiden uçak sessizce "0 sn kaldı"da bekliyordu (2026-12-08, oyuncu bildirimi #73).
   */
  stalled: 'full' | 'nobase' | null = null;

  /** Bitecek uçağın gideceği üs (hangarında yer olan); yoksa null. */
  target(world: World, s: Structure): Airbase | null {
    const pref = this.deliverTo ?? s.attachedTo;
    const own = pref !== null ? world.airbaseById(pref) : undefined;
    if (own && own.s.team === s.team && !own.s.destroyed && own.s.active && own.freeSlots > 0) return own;
    return world.nearestAirbase(s.team, s.pos, (b) => b.s.active && b.freeSlots > 0);
  }

  /** Oyuncunun seçebileceği ya da varsayılan teslim üssü (doluluğa bakmaz; arayüz için). */
  chosenBase(world: World, s: Structure): Airbase | null {
    const pref = this.deliverTo ?? s.attachedTo;
    const own = pref !== null ? world.airbaseById(pref) : undefined;
    if (own && own.s.team === s.team && !own.s.destroyed) return own;
    return world.nearestAirbase(s.team, s.pos);
  }

  private updateGuns(world: World, s: Structure, dt: number): void {
    const item = this.gunQueue[0];
    if (!item) return;
    const w = AA_WEAPONS[item.gun];
    item.progress += world.instant(s.team, 'produce') ? 1 : (dt / gunBuildTime(w)) * (0.4 + 0.6 * (s.hp / s.maxHp));
    if (item.progress < 1) return;
    this.gunQueue.shift();
    const stock = world.teams[s.team].gunStock;
    stock[item.gun] = (stock[item.gun] ?? 0) + 1;
    world.log(L(`${s.name}: ${w.name} üretildi, depoya girdi`, `${s.name}: ${w.name} built, added to stock`), s.team, 'build');
  }

  enqueue(specId: string, paid = 0): boolean {
    if (this.queue.length >= QUEUE_MAX) return false;
    this.queue.push({ specId, progress: 0, paid });
    return true;
  }

  update(world: World, s: Structure, dt: number): void {
    if (!s.active) {
      this.stalled = null;
      return;
    }
    this.updateGuns(world, s, dt);
    if (this.queue.length === 0) {
      this.stalled = null;
      return;
    }
    const item = this.queue[0];
    const spec = SPECS[item.specId];
    // Hasarlı fabrika yavaş üretir
    item.progress += world.instant(s.team, 'produce') ? 1 : (dt / spec.buildTime) * (0.4 + 0.6 * (s.hp / s.maxHp));
    if (item.progress < 1) {
      this.stalled = null;
      return;
    }
    const base = this.target(world, s);
    if (!base) {
      item.progress = 1;
      if (!this.stalled) {
        // Bekleme başlayınca bir kez günlüğe (oyuncuya ayrıca kısa bildirim: game.ts watchFactories)
        this.stalled = world.airbasesOf(s.team).some((b) => b.s.active) ? 'full' : 'nobase';
        world.log(`${s.name}: ${stallText(this.stalled, spec.name)}`, s.team, 'build');
      }
      return;
    }
    this.stalled = null;
    this.queue.shift();
    const af = newAirframe(item.specId, s.team);
    if (item.noMaint) af.noMaint = true;
    base.addAirframe(af);
    world.log(L(`${s.name}: ${spec.name} üretildi, ${base.s.name} hangarına teslim edildi`, `${s.name}: ${spec.name} built, delivered to the ${base.s.name} hangar`), s.team, 'build');
    world.noteQuest(s.team, { k: 'built' });
    // Tekrar: yeni sipariş yeniden ödenir; para ya da bakım personeli yetmezse tekrar durur
    if (this.repeat) {
      const why = world.orderBlock(s, item.specId);
      if (why || !world.orderAircraft(s, item.specId)) {
        this.repeat = false;
        world.log(L(`${s.name}: tekrarlı üretim durdu (${why ?? 'para yetmiyor'})`, `${s.name}: repeat production stopped (${why ?? 'not enough money'})`), s.team, 'build');
      }
    }
  }
}
