// Kol (uçuş grubu): lider + kanat adamları. Görev aşamalarını yönetir, temasları paylaşır,
// avcı kollarında hedef dağıtır. Uçakların kendisi (beyin) bu aşamaya göre davranır.

import { Vector3 } from 'three';
import { flightValue, newMissionStats, type MissionStats } from '../missionResult';
import { aircraftPrice } from '../economy';
import type { Aircraft } from '../aircraft/aircraft';
import type { World } from '../world';
import type { Airbase } from '../structures/airbase';
import type { Sortie } from '../questNotes';
import { MISSION_NAMES, fightsAir, type FlightTask, type MissionPlan } from './missions';
import { formationSpacing, slotOffset, slotWorld } from './formation';
import { isCrippled } from '../aircraft/damage';
import { shotLooksGood } from './missiles';
import { L, lower } from '../../i18n';
import * as dm from '../dmath';
import { nextSimId, rnd } from '../rng';

export type FlightPhase = 'ground' | 'formup' | 'enroute' | 'action' | 'egress' | 'rtb' | 'landing' | 'done';

export const PHASE_NAMES: Record<FlightPhase, string> = {
  ground: L('Kalkış sırasında', 'Taking off'),
  formup: L('Toplanıyor', 'Forming up'),
  enroute: L('İntikal', 'En route'),
  action: L('Görevde', 'On task'),
  egress: L('Hedeften çıkış', 'Egress'),
  rtb: L('Üsse dönüş', 'Returning'),
  landing: L('İniş', 'Landing'),
  done: L('Tamamlandı', 'Done'),
};

/** Kolun ekrandaki aşaması: henüz kimse kalkış koşusuna başlamadıysa "Taksi yapıyor". */
export function phaseName(f: FlightGroup): string {
  const a = f.phase === 'ground' ? f.alive : [];
  return a.length > 0 && a.every((m) => m.brain.ops.mode === 'taxi') ? L('Taksi yapıyor', 'Taxiing') : PHASE_NAMES[f.phase];
}

export interface FlightContact {
  id: number;
  lastSeen: number;
}

const _slot = new Vector3();
const _est = new Vector3();
const _to = new Vector3();
/** Bağlılık uzaklığı: bu kadar yakındaki hedef düşürülmeden bırakılmaz (yukarıdaki sebepler dışında). */
const COMMIT_RANGE = 2500;
/** Önleme bitince bölgede devriye süresi (s) ve devriye için kendi bölgesine en çok uzaklık (m; tasma yoksa). */
const LOITER_S = 180;
const LOITER_RANGE = 30000;
/**
 * Dönüşten dövüşe çevrilen kolun ek yakıt yedeği (seyirle sn): dört uçak aynı anda en az yakıtla dönünce sonuncusu iniş sırasında
 * beklerken yakıtsız kalıyordu.
 */
export const GUIDED_RESERVE = 150;

/** Uçak saldırı geçişinin ortasında (dalışta, dalıştan çıkışta ya da taarruzun tırmanışında): yarıda kesilmez. */
export function midPass(ac: Aircraft): boolean {
  const st = ac.brain.attack;
  return st.started && !st.done && (st.phase === 'dive' || st.phase === 'pullout' || st.phase === 'popup');
}

export class FlightGroup {
  readonly id = nextSimId('flight');
  readonly members: Aircraft[] = [];
  phase: FlightPhase = 'ground';
  phaseStart = 0;
  route: Vector3[] = [];
  routeIndex = 0;
  readonly contacts = new Map<number, FlightContact>();
  engaged = false;
  lastEngage = -1e9;
  stationStart = -1;
  actionStart = -1;
  readonly bomb = { started: false, released: false, releaseTime: -1, aimOffset: new Vector3() };
  readonly rendezvous = new Vector3();
  rendezvousAlt = 1000;
  /** Hedefe yaklaşma yönü (yatay birim vektör). */
  readonly approachDir = new Vector3(1, 0, 0);
  /** Görevden dönüp inen uçak sayısı. */
  landed = 0;
  rtbReason: string | null = null;
  /** Önleme bittikten sonra devriyeye geçti (bir kez). */
  private loitered = false;
  /** Üye → atanan hedef. */
  readonly assigned = new Map<number, number>();
  private assignTimer = 0;
  /** Saldırı geçişlerine başlama sırası (dalış/taarruz). */
  nextAttacker = 0;
  nextAttackTime = 0;
  /** Aynı görev paketindeki kollar ortak kimliği paylaşır (0 = paket yok). */
  packageId = 0;
  /** Toplanma tamamlandı (paket kolları birbirini bekler). */
  formedUp = false;
  /** Önleme izi: hedefin bilinen son konumu ve hızı (radar, gözcü ya da kendi gözü). */
  readonly track = { pos: new Vector3(), vel: new Vector3(), time: -1e9, role: 'fighter' as string };
  /**
   * Dönüşten dövüşe çevrilen kol (beginIntercept): hedefi gören dost kollar yerini telsizle bildirir. Yoksa iz yalnız radar ve
   * gözcüden geliyordu: kol, dostunun o sırada dövüştüğü düşmanın iki dakika önceki yerine gidip boşuna arıyordu.
   */
  guided = false;
  /** İz eskiyip tahmini konuma varıldığında aramaya başlanan zaman (-1: aramıyor). */
  searchStart = -1;
  /** Önlenen düşman kolu (hedef düşerse kolun diğer uçaklarına geçilir). */
  interceptFlightId: number | null = null;
  /** Savunma (alarm) kalkışı: hedef kendi yapılarımızdan bu kadar uzaklaşınca bırakılır (m); null = sınırsız. */
  leash: number | null = null;
  /**
   * Oyuncunun alarm kolu: kovalama sınırı kalktığı üsten ölçülür (yoksa en yakın yapımızdan). En yakın yapı çoğu zaman cepheye
   * yakın bir maden ya da radardı, kol hedefi düşman üssüne kadar kovalıyordu (2026-12-08, oyuncu bildirimi #71).
   */
  leashFrom: Vector3 | null = null;
  /** Görev sonucu için toplanan sonuçlar (dönüşteki kol yeni göreve çevrilince baştan; world.redirectFlight). */
  stats: MissionStats = newMissionStats();
  /** Eskortsa eşlik edilen kol (o önce bitse de sonucu okunur). */
  escortOf: FlightGroup | null = null;
  /** Eşlik edilen kol dönüşte başka göreve çevrildiyse koruduğumuz görevin sonuçları (world.redirectFlight). */
  escortStats: MissionStats | null = null;
  /** Günlük görevler (questNotes.ts; kayda yazılmaz): kalkışta eskortu vardı, ilk bombanın bırakıldığı an, birlikte kalktığı paket. */
  escorted = false;
  struckAt: number | null = null;
  sortie: Sortie | null = null;
  /** Eskort zikzakının yönü (+1 sağa, -1 sola). */
  weave = { sign: 1 };
  /** Kolun herhangi bir üyesine son yakın flak patlaması (kol birlikte zikzak çizer). */
  flakTime = -1e9;
  /** Oyuncunun bekleyen yeni hedef emri (yapı kimliği): dalıştaki uçaklar toparlanınca uygulanır (world.retargetStrike). */
  retargetTo: number | null = null;

  constructor(
    readonly team: number,
    readonly name: string,
    public plan: MissionPlan,
    readonly baseId: number,
    public returnBaseId: number,
    public expected: number,
  ) {}

  get alive(): Aircraft[] {
    return this.members.filter((m) => m.status === 'flying');
  }

  /** Formasyonda uçan (kopmamış, havadaki) üyeler. */
  get formed(): Aircraft[] {
    return this.members.filter((m) => m.status === 'flying' && m.airborne && !m.brain.detached);
  }

  leader(): Aircraft | null {
    for (const m of this.members) if (m.status === 'flying' && m.airborne && !m.brain.detached) return m;
    return null;
  }

  isFighterFlight(): boolean {
    const l = this.members[0];
    return !!l && fightsAir(l.spec, this.plan.type);
  }

  /** Kol içindeki sırasına göre (liderler hariç), kanat adamının eleman lideri. */
  wingLeaderOf(ac: Aircraft): Aircraft | null {
    if (ac.slot % 2 === 0) return null;
    const lead = this.members.find((m) => m.slot === ac.slot - 1);
    return lead && lead.status === 'flying' && lead.airborne && !lead.brain.detached ? lead : null;
  }

  spacing(ac: Aircraft): number {
    return formationSpacing(ac, this.plan.lowLevel && (this.phase === 'enroute' || this.phase === 'action'));
  }

  slotDistance(ac: Aircraft, leader: Aircraft): number {
    const order = this.formed.indexOf(ac);
    slotWorld(leader, slotOffset(this.plan.formation, order, this.spacing(ac)), _slot);
    return _slot.distanceTo(ac.pos);
  }

  /** Formasyondaki sıra (ölen/kopan üyeler boşluk bırakmaz). */
  formationIndex(ac: Aircraft): number {
    return this.formed.indexOf(ac);
  }

  /** Önleme izini hedefin şu anki durumuyla başlat (emri veren onu görüyor). */
  initTrack(world: World): void {
    const tgt = this.plan.targetAircraftId !== null ? world.aircraftById(this.plan.targetAircraftId) : undefined;
    if (!tgt) return;
    const c = world.teams[this.team].intel.contacts.get(tgt.id);
    if (c) {
      this.track.pos.copy(c.pos);
      this.track.vel.copy(c.vel);
      this.track.time = c.lastSeen;
    } else {
      this.track.pos.copy(tgt.pos);
      tgt.velocity(this.track.vel);
      this.track.time = world.time;
    }
    this.track.role = tgt.spec.role;
    this.interceptFlightId = tgt.flight?.id ?? null;
    this.stats.targetFlightId = this.interceptFlightId;
    this.stats.targetFlightValue = tgt.flight ? flightValue(tgt.flight) : aircraftPrice(tgt.spec);
  }

  /** İzi tazele: kolun kendi gözü kesin konum verir, takım istihbaratı (radar/gözcü) gecikmeli konum. */
  private updateTrack(world: World): void {
    const id = this.plan.targetAircraftId;
    const tgt = id !== null ? world.aircraftById(id) : undefined;
    if (!tgt || !tgt.airborne) return;
    const seen = (f: FlightGroup) => world.time - (f.contacts.get(tgt.id)?.lastSeen ?? -1e9) < 2;
    if (seen(this) || (this.guided && world.flights.some((f) => f !== this && f.team === this.team && seen(f)))) {
      this.track.pos.copy(tgt.pos);
      tgt.velocity(this.track.vel);
      this.track.time = world.time;
      return;
    }
    const c = world.teams[this.team].intel.contacts.get(tgt.id);
    if (c && c.lastSeen > this.track.time) {
      this.track.pos.copy(c.pos);
      this.track.vel.copy(c.vel);
      this.track.time = c.lastSeen;
    }
  }

  /**
   * İzden tahmini şimdiki konum. Düz uçan bombardıman/taarruz kolu 5 dk ileri kestirilebilir;
   * avcı manevra yaptığından en fazla 1 dk.
   */
  trackEstimate(time: number, out: Vector3): Vector3 {
    const cap = this.track.role === 'fighter' ? 60 : 300;
    out.copy(this.track.pos).addScaledVector(this.track.vel, Math.min(time - this.track.time, cap));
    // Oyuncunun dönüşten çevirdiği kol düşmanı gördüğü irtifada arar: dalarken görülen hedefin bir dakika sonraki tahmini
    // yere iniyor, kol da peşinden alçalıyordu
    if (this.guided) out.y = this.track.pos.y;
    return out;
  }

  /** Hedef düştü/indi: aynı kolun diğer uçaklarına ya da iz bölgesindeki bilinen düşmana geç. */
  private retarget(world: World): Aircraft | null {
    const est = this.trackEstimate(world.time, _est);
    const intel = world.teams[this.team].intel;
    let best: Aircraft | null = null;
    let bestD = Infinity;
    const consider = (e: Aircraft | undefined, maxD: number) => {
      if (!e || !e.airborne || e.team === this.team) return;
      const d = dm.hypot2(e.pos.x - est.x, e.pos.z - est.z);
      if (d < maxD && d < bestD) {
        bestD = d;
        best = e;
      }
    };
    // Kolun diğer uçakları hedefin yanında uçuyordu: görülmüş sayılır
    const ef = this.interceptFlightId !== null ? world.flightById(this.interceptFlightId) : undefined;
    for (const m of ef?.members ?? []) consider(m, 6000);
    for (const c of this.contacts.values()) consider(world.aircraftById(c.id), 15000);
    for (const c of intel.contacts.values()) if (world.time - c.lastSeen < 14) consider(world.aircraftById(c.id), 15000);
    const found = best as Aircraft | null;
    if (!found) return null;
    this.plan.targetAircraftId = found.id;
    this.track.pos.copy(found.pos);
    found.velocity(this.track.vel);
    this.track.time = world.time;
    this.track.role = found.spec.role;
    this.searchStart = -1;
    this.interceptFlightId = found.flight?.id ?? this.interceptFlightId;
    return found;
  }

  /** Paketin öndeki kolu (aynı görev türündeki ilk canlı kol). */
  packageLead(world: World): FlightGroup | null {
    if (!this.packageId) return null;
    for (const f of world.flights) {
      if (f.packageId !== this.packageId || f.plan.type !== this.plan.type) continue;
      if (f.phase === 'done' || f.alive.length === 0) continue;
      return f;
    }
    return null;
  }

  /** Paketteki aynı görev türündeki kollar. */
  packageFlights(world: World): FlightGroup[] {
    if (!this.packageId) return [this];
    return world.flights.filter((f) => f.packageId === this.packageId && f.plan.type === this.plan.type && f.phase !== 'done');
  }

  setPhase(p: FlightPhase, world: World, note?: string): void {
    if (this.phase === p) return;
    this.phase = p;
    // Dönüşün nedeni panelde görünür (brain.ts durum satırı); oyuncuya ayrıca kısa bildirim (game.ts watchFlights)
    if (p === 'egress' && note) this.rtbReason = note;
    this.phaseStart = world.time;
    if (p === 'action') {
      this.actionStart = world.time;
      this.stats.reachedAction = true;
    }
    const msg: Partial<Record<FlightPhase, string>> = {
      enroute: L(`${this.name} kolu toplandı, ${lower(MISSION_NAMES[this.plan.type])} görevine intikal ediyor`, `${this.name} flight formed up, heading out on ${lower(MISSION_NAMES[this.plan.type])}`),
      action: L(`${this.name} kolu görev bölgesinde`, `${this.name} flight is on station`),
      egress: L(`${this.name} kolu hedeften ayrılıyor`, `${this.name} flight is leaving the target`) + (note ? ` (${note})` : ''),
      landing: L(`${this.name} kolu iniş için üs üzerinde`, `${this.name} flight is over base to land`),
    };
    if (msg[p]) world.log(msg[p]!, this.team, 'ops');
  }

  update(world: World, dt: number): void {
    const t = world.time;
    // Hedef alınmış temas daha uzun hatırlanır (pilot gözünü ayırmaz)
    const targeted = new Set(this.assigned.values());
    for (const [id, c] of this.contacts) {
      const e = world.aircraftById(id);
      if (t - c.lastSeen > (targeted.has(id) ? 25 : 7) || !e || !e.airborne) this.contacts.delete(id);
    }
    const alive = this.alive;
    const pending = world.pendingTakeoffs(this);
    if (pending === 0 && alive.length === 0) {
      this.setPhase('done', world);
      return;
    }
    const leader = this.leader();
    const p = this.plan;

    if (this.phase === 'enroute' || this.phase === 'action') {
      // Yakıtı azalan uçak koldan ayrılıp tek başına döner; kolun kalanı görevde kalır (2026-11-21, oyuncu bildirimi: eskiden
      // tek uçağın yakıtı azalınca bütün kol dönüyordu, hasarsız kol "nedensiz" eve gidiyor görünüyordu). Formda kimse
      // kalmazsa kol döner.
      for (const m of alive) if (!m.brain.detached && world.isBingo(m, this.guided ? GUIDED_RESERVE : 0)) m.brain.detach(m, world, L('yakıt azaldı', 'low on fuel'));
      if (alive.length > 0 && alive.every((m) => m.brain.detached)) {
        this.rtbReason = L('yakıt azaldı', 'low on fuel');
        this.setPhase('egress', world, this.rtbReason);
      } else if (this.isFighterFlight() && p.type !== 'ferry') {
        const inFormation = alive.filter((m) => !m.brain.detached);
        const armed = inFormation.filter((m) => m.ammoFrac > 0.15 || m.missileCount > 0);
        if (armed.length === 0 && inFormation.length > 0) {
          this.rtbReason = L('mühimmat bitti', 'out of ammo');
          this.setPhase('egress', world, this.rtbReason);
        }
      }
    }

    // Oyuncunun bekleyen yeni hedef emri: geçişteki uçaklar toparlanınca (kol bu arada döndüyse ya da mühimmatı bittiyse düşer)
    if (this.retargetTo !== null && !alive.some(midPass)) {
      const s = world.structureById(this.retargetTo);
      this.retargetTo = null;
      if (s && world.canRetargetStrike(this)) world.applyRetarget(this, s);
    }

    switch (this.phase) {
      case 'ground':
        // Kalkarken geri çağrılan kol toplanmaz, iner (world.recallFlight)
        if (alive.some((m) => m.airborne)) this.setPhase(this.stats.recalled ? 'rtb' : 'formup', world);
        break;
      case 'formup': {
        const inFormation = alive.filter((m) => !m.brain.detached);
        const allUp = pending === 0 && inFormation.every((m) => m.airborne);
        const formed = allUp && !!leader && inFormation.every((m) => m === leader || this.slotDistance(m, leader) < 900);
        const waited = t - this.phaseStart;
        if (p.type === 'intercept') {
          // Alarm kalkışı: toplanma beklenmez, kanat adamları yolda yetişir
          if (leader && ((allUp && waited > 4) || waited > 30)) {
            this.setPhase('action', world);
            world.log(L(`${this.name} kolu havada, hedefe yöneliyor`, `${this.name} flight is airborne, heading for the target`), this.team, 'ops');
          }
          break;
        }
        if ((formed && waited > 8) || (allUp && waited > 120)) this.formedUp = true;
        // Paket kolları birbirini bekler (en fazla 2,5 dk)
        const pkgReady = this.packageFlights(world).every((f) => f.formedUp || f.alive.length === 0);
        if (this.formedUp && (pkgReady || waited > 150)) {
          this.setPhase(p.type === 'escort' ? 'action' : 'enroute', world);
          if (p.type === 'escort') {
            world.log(L(`${this.name} kolu toplandı, ${lower(MISSION_NAMES[p.type])} görevine başlıyor`, `${this.name} flight formed up, starting ${lower(MISSION_NAMES[p.type])}`), this.team, 'ops');
          }
        }
        break;
      }
      case 'enroute': {
        if (!leader) break;
        const lead = this.packageLead(world);
        if (lead && lead !== this) {
          this.routeIndex = Math.max(this.routeIndex, lead.routeIndex);
          if (lead.phase !== 'enroute' && lead.phase !== 'formup' && lead.phase !== 'ground') this.endRoute(world);
          break;
        }
        const wp = this.route[this.routeIndex];
        if (!wp) {
          this.endRoute(world);
          break;
        }
        const d = dm.hypot2(wp.x - leader.pos.x, wp.z - leader.pos.z);
        if (d < (p.lowLevel ? 900 : 1500)) {
          this.routeIndex++;
          if (this.routeIndex >= this.route.length) this.endRoute(world);
        }
        break;
      }
      case 'action':
        this.updateAction(world, alive);
        break;
      case 'egress': {
        const tp = world.missionTargetPos(this);
        const far = !leader || !tp || dm.hypot2(tp.x - leader.pos.x, tp.z - leader.pos.z) > 7000;
        if (far || t - this.phaseStart > 60) this.setPhase('rtb', world);
        break;
      }
      case 'rtb': {
        let base = world.airbaseById(this.returnBaseId);
        if (!base || !base.usable) {
          const alt = leader ? world.nearestAirbase(this.team, leader.pos, (b) => b.usable) : null;
          if (alt && alt !== base) {
            world.log(L(`${this.name}: ${base?.s.name ?? 'üs'} kullanılamıyor, ${alt.s.name} üssüne yöneliyor`, `${this.name}: ${base?.s.name ?? 'base'} unusable, diverting to ${alt.s.name}`), this.team, 'ops');
            this.returnBaseId = alt.s.id;
            base = alt;
          }
        }
        if (base && leader && dm.hypot2(base.s.pos.x - leader.pos.x, base.s.pos.z - leader.pos.z) < 7000) {
          this.beginLanding(world, base);
        }
        break;
      }
      case 'landing':
      case 'done':
        break;
    }

    this.assignTimer -= dt;
    if (this.assignTimer <= 0) {
      this.assignTimer = 0.8 + rnd() * 0.3;
      this.assignTargets(world);
    }
  }

  /**
   * Dönüşteki kol yeni hava hedefine yönelir: önleme görevi bulunduğu yerden başlar (kimin gittiği, yakıt ve eski görevin sonucu
   * world.redirectFlight'ta). setPhase değil: "görev bölgesinde" günlüğü yanıltır.
   */
  beginIntercept(world: World, e: Aircraft): void {
    const p = this.plan;
    const strike = p.type === 'attack' || p.type === 'diveBomb';
    p.type = 'intercept';
    p.targetAircraftId = e.id;
    p.targetStructureId = p.targetFlightId = p.targetBaseId = null;
    p.targetPos = null;
    p.waypoints = [];
    p.laps = undefined;
    p.speed = 'max';
    p.roe = 'free';
    p.task = 'auto';
    if (strike) {
      p.lowLevel = false;
      p.altitude = this.members[0].spec.cruiseAlt;
      p.formation = 'finger4';
    }
    this.route = [];
    this.routeIndex = 0;
    this.packageId = 0;
    this.escortOf = null;
    // Kaçan düşman yakıt bitene dek kovalanmaz: dönüş üssüne uzaklığı emir anındakini 10 km aşarsa (dövüşteyse 20) bırakılır. Üsse
    // doğru gelen hedefte sınır etkisizdir. Sınırsız hâlde dört Spitfire kaçan P-51D'leri 90 km kovalayıp dönüşte yakıtsız kalıyordu
    const home = world.airbaseById(this.returnBaseId);
    this.leashFrom = home ? home.s.pos.clone() : null;
    this.leash = Math.max(LOITER_RANGE, this.leashDist(world, e.pos)) + 10000;
    this.loitered = false;
    this.guided = true;
    this.searchStart = -1;
    this.stationStart = -1;
    this.retargetTo = null;
    this.rtbReason = null;
    this.stats.recalled = false;
    this.stats.reachedAction = true;
    this.phase = 'action';
    this.phaseStart = this.actionStart = world.time;
    this.assignTimer = 0;
    this.initTrack(world);
  }

  beginLanding(world: World, base: Airbase): void {
    this.setPhase('landing', world);
    for (const m of this.alive) if (m.airborne) m.brain.beginLanding(base);
  }

  /**
   * Önleme bitti (hedef düştü ya da kayboldu, yakında başka düşman yok): kol hemen dönmez, olduğu yerde LOITER_S devriye gezer
   * (görev devriyeye döner; radar yeni temasa yönlendirebilir). Kendi savunma bölgesinin dışındaysa (kovalamaca düşman
   * tarafına uzadıysa) devriye yok. Bir kez. Devriyeye geçtiyse true.
   */
  /** Kovalama sınırının ölçüldüğü uzaklık: alarm kolunda kalktığı üsten, yoksa en yakın yapımızdan. */
  private leashDist(world: World, pos: Vector3): number {
    return this.leashFrom ? dm.hypot2(pos.x - this.leashFrom.x, pos.z - this.leashFrom.z) : world.distToTeam(this.team, pos);
  }

  private loiter(world: World, prev: string): boolean {
    const lead = this.leader();
    if (this.loitered || !lead || this.leashDist(world, lead.pos) > (this.leash ?? LOITER_RANGE)) return false;
    this.loitered = true;
    const p = this.plan;
    p.type = 'cap';
    p.targetPos = lead.pos.clone();
    p.stationTime = LOITER_S;
    p.patrolRadius = Math.max(p.patrolRadius, 4000);
    this.stationStart = world.time;
    world.log(L(`${this.name}: ${prev}, bölgede ${LOITER_S / 60} dk devriye geziyor`, `${this.name}: ${prev}, patrolling the area for ${LOITER_S / 60} min`), this.team, 'ops');
    return true;
  }

  private endRoute(world: World): void {
    if (this.plan.type === 'ferry') {
      const base = world.airbaseById(this.plan.targetBaseId ?? -1);
      if (base) {
        this.returnBaseId = base.s.id;
        this.beginLanding(world, base);
        return;
      }
    }
    this.setPhase('action', world);
  }

  private updateAction(world: World, alive: Aircraft[]): void {
    const t = world.time;
    const p = this.plan;
    switch (p.type) {
      case 'cap':
      case 'sweep':
        if (this.stationStart < 0) this.stationStart = t;
        if (t - this.stationStart > p.stationTime && !this.engaged) this.setPhase('egress', world, L('devriye süresi doldu', 'patrol time is up'));
        break;
      case 'intercept': {
        const id = p.targetAircraftId;
        const tgt = id !== null ? world.aircraftById(id) : undefined;
        if (!tgt || !tgt.airborne) {
          const prev = tgt ? `${tgt.callsign} ${tgt.status === 'flying' ? L('indi', 'landed') : L('düştü', 'went down')}` : L('hedef kayboldu', 'target lost');
          const next = this.retarget(world);
          if (next) world.log(L(`${this.name}: ${prev}, ${next.callsign} (${next.spec.abbr}) uçağına yöneliyor`, `${this.name}: ${prev}, turning onto ${next.callsign} (${next.spec.abbr})`), this.team, 'ops');
          else if (!this.loiter(world, prev)) this.setPhase('egress', world, L(`${prev}, bölgede başka düşman yok`, `${prev}, no other enemies in the area`));
          break;
        }
        this.updateTrack(world);
        const age = t - this.track.time;
        const leader = this.leader();
        if (this.leash !== null && leader) {
          // Kaçan hedefi düşman bölgesine kadar kovalama (alarm çifti eskortu 74 km öteye kadar izliyordu); dalaştaysa
          // bir süre daha
          const est = this.trackEstimate(t, _est);
          const d = Math.min(this.leashDist(world, est), this.leashDist(world, leader.pos));
          if (d > this.leash + (this.engaged ? (this.leashFrom ? 10000 : 20000) : 0)) {
            this.setPhase('egress', world, this.guided ? L('düşman kaçtı', 'the enemy got away') : L('hedef savunma bölgesinden çıktı', 'target left the defended zone'));
            break;
          }
        }
        // Arama: iz eskidi ve kol tahmini konuma vardı
        if (age > 8 && leader) {
          const est = this.trackEstimate(t, _est);
          if (this.searchStart < 0 && dm.hypot2(est.x - leader.pos.x, est.z - leader.pos.z) < 3500) this.searchStart = t;
        } else this.searchStart = -1;
        if (!this.engaged && ((this.searchStart >= 0 && t - this.searchStart > 180) || age > 900)) {
          this.setPhase('egress', world, L('hedef bulunamadı', 'target not found'));
        }
        break;
      }
      case 'escort': {
        const esc = p.targetFlightId !== null ? world.flightById(p.targetFlightId) : undefined;
        const gone = (f: FlightGroup | undefined) => !f || f.phase === 'done' || f.phase === 'landing' || f.alive.length === 0;
        if (gone(esc) && this.packageId) {
          // Korunan kol düştü ya da döndü: paketteki başka bir saldırı kolunu korumaya geç (eve dönüp onu yalnız bırakıyordu)
          const next = world.flights.find((f) => f !== this && f.packageId === this.packageId && f.plan.type !== 'escort' &&
            !gone(f) && f.phase !== 'rtb');
          if (next) {
            p.targetFlightId = next.id;
            this.escortOf = next;
            world.log(L(`${this.name}: korunan kol kayıp, ${next.name} kolunu korumaya geçiyor`, `${this.name}: escorted flight lost, now covering ${next.name} flight`), this.team, 'ops');
            break;
          }
        }
        if (gone(esc)) {
          this.setPhase('rtb', world);
          world.log(L(`${this.name}: eskort görevi bitti, üsse dönüyor`, `${this.name}: escort complete, returning to base`), this.team, 'ops');
        }
        break;
      }
      case 'levelBomb': {
        const loaded = alive.some((m) => m.bombCount > 0);
        if (this.bomb.released && (!loaded || t - this.bomb.releaseTime > 14)) this.setPhase('egress', world, L('bombalar atıldı', 'bombs away'));
        if (t - this.actionStart > 360) this.setPhase('egress', world, L('süre aşıldı', 'time limit reached'));
        break;
      }
      case 'diveBomb':
      case 'attack': {
        const busy = alive.some((m) => !m.brain.detached && !m.brain.attack.done);
        if (!busy) this.setPhase('egress', world, L('saldırı tamamlandı', 'attack complete'));
        else if (t - this.actionStart > 320) this.setPhase('egress', world, L('süre aşıldı', 'time limit reached'));
        break;
      }
      case 'ferry':
        break;
    }
  }

  /** Avcı kolları için angajman kararı ve hedef dağıtımı. */
  private assignTargets(world: World): void {
    this.assigned.clear();
    // Oyuncunun "Üsse dön" emri (stats.recalled): kol dövüşten kopar, kimseyi kovalamaz; saldırana karşı yalnız savunma
    // manevrası (Brain.threat). Eskiden kendisine saldıran düşman aday kalıyordu: dövüşen iki kol birbirini "tehdit" sayıp
    // dövüşü bitirmiyordu, geri çağrılan Spitfire'lar Mustang'leri dakikalarca, üsten 30 km uzağa kovalıyordu (2026-11-24,
    // oyuncu bildirimi; tools/sim/geri_cagir). Yakıt ya da mühimmat bittiği için dönen kol ve eskort eskisi gibi kendini savunur.
    // Dönüşten dövüşe çevrilip işi biten kol da (guided) böyle döner: yakıtı zaten az, kovalaşırken 150 km uzakta yakıtsız kalıyordu
    const ending = this.phase === 'egress' || this.phase === 'rtb' || this.phase === 'landing' || this.phase === 'done';
    if (!this.isFighterFlight() || this.stats.recalled || (this.guided && ending)) {
      this.engaged = false;
      return;
    }
    const p = this.plan;
    const t = world.time;
    const alive = this.alive.filter((m) => m.airborne && !m.brain.detached);
    const offensivePhase = this.phase === 'action' || this.phase === 'enroute' || this.phase === 'formup';
    const escortees = p.type === 'escort' && p.targetFlightId !== null ? world.flightById(p.targetFlightId)?.alive ?? [] : [];
    // Paketteki dost kollar da korunur (eskort avcılarıyla uğraşan kol, bombardımana giden kolu kollar)
    const pkg = this.packageId ? world.flights.filter((f) => f !== this && f.packageId === this.packageId && f.phase !== 'done') : [];
    const protect = [...alive, ...escortees, ...pkg.flatMap((f) => f.alive)];
    const strike = p.type === 'attack' || p.type === 'diveBomb';
    const carrying = alive.some((m) => m.bombCount > 0 || m.rocketCount > 0);

    // Hızlı ya da füzeli jet kolu (2026-12-25): devriye bölgesine 8 km daha yakın olanı da alır, kovaladığı düşmanı 9 km açılana dek
    // (bölgenin ortasından en çok 45 km uzağa) bırakmaz. Pervanelinin 2,5 km'siyle devriyedeki Crusader'lar yanlarından geçen Il-28
    // kolunu dönüşlerini bitirmeden bırakıyor, kol üssü bombalıyordu (tools/sim/devriye_jet)
    const swift = alive.some((m) => m.spec.climbRun || m.missileCount > 0);
    const chase = swift ? 9000 : COMMIT_RANGE;

    const candidates: Aircraft[] = [];
    for (const c of this.contacts.values()) {
      const e = world.aircraftById(c.id);
      if (!e || !e.airborne) continue;
      if (this.guided && this.leash !== null && this.leashDist(world, e.pos) > this.leash + 10000) continue;
      const threatening = !!e.brain.target && protect.includes(e.brain.target) && distToAny(e, protect) < 2500;
      let ok = false;
      if (p.roe === 'avoid') ok = false;
      else if (p.roe === 'defensive' || !offensivePhase) ok = threatening;
      else {
        switch (p.type) {
          case 'cap': {
            const c0 = p.targetPos;
            ok = threatening || (!!c0 && dm.hypot2(e.pos.x - c0.x, e.pos.z - c0.z) < p.patrolRadius * 1.8 + (swift ? 8000 : 0));
            break;
          }
          case 'sweep':
            ok = true;
            break;
          case 'intercept': {
            const est = this.trackEstimate(t, _est);
            ok = e.id === p.targetAircraftId || threatening || (e.flight !== null && e.flight.id === this.interceptFlightId) ||
              dm.hypot2(e.pos.x - est.x, e.pos.z - est.z) < 8000;
            break;
          }
          case 'escort':
            ok = threatening || (escortees.length > 0 && distToAny(e, escortees) < 4500);
            break;
          default:
            // Taarruz ve pike: yükü (bomba, roket) duran kol düşman uçağını hedef seçmez, yer hedefine gider; saldırıya uğrayan
            // uçak yalnız savunma manevrası yapar (Brain.threat). Yükünü atınca dövüşebilir. Hedef üssün kalkan avcıları kola
            // yönelince eskiden hepsi bombasıyla dalaşa giriyordu: 4 P-51D / alarmdaki 4 Spitfire IX'te 48 bombadan 0'ı atıldı
            // (2026-12-01, oyuncu bildirimi; tools/sim/taarruz_avci)
            ok = threatening && !(strike && carrying);
        }
      }
      // Kovalanan düşman bölgeden çıkıyor diye yarıda bırakılmaz: avcılarımızdan biri 2,5 km içinde onunla dövüşüyorsa
      // aday kalır (eskortta korunan kol 7 km içindeyken). Devriye bölgesinin dışına dönüp kaçan düşmanı bırakıp
      // bölgedeki uzak düşmana gidiyordu
      if (!ok && offensivePhase && p.roe !== 'avoid' && p.roe !== 'defensive' && !(strike && carrying) &&
        alive.some((m) => m.brain.target === e && m.pos.distanceTo(e.pos) < chase) &&
        (!swift || p.type !== 'cap' || !p.targetPos || dm.hypot2(e.pos.x - p.targetPos.x, e.pos.z - p.targetPos.z) < 45000 || distToAny(e, alive) < COMMIT_RANGE) &&
        (p.type !== 'escort' || escortees.length === 0 || distToAny(e, escortees) < 7000)) ok = true;
      if (ok) candidates.push(e);
    }
    // Oyuncunun emri: hedef havadaysa kol angajmana girer, emirli avcı o hedefe gider. Kol dönüşe geçince (yakıt,
    // mühimmat, geri çağırma) ya da mühimmat azalınca emir kalkar
    const ordered = new Map<Aircraft, Aircraft>();
    for (const m of this.members) {
      const oid = m.brain.order;
      if (oid === null) continue;
      const e = world.aircraftById(oid);
      if (!e || !e.airborne || e.team === this.team || ending || m.status !== 'flying' || m.brain.detached || (m.ammoFrac <= 0.05 && m.missileCount === 0)) {
        m.brain.order = null;
        continue;
      }
      if (m.airborne) ordered.set(m, e);
    }
    this.engaged = candidates.length > 0 || ordered.size > 0;
    if (this.engaged) this.lastEngage = t;
    if (!this.engaged) return;

    // Görev dağılımı. Otomatikte bombardıman ve eskort birlikte görülürse ilk çift (lider ve kanat adamı) eskort
    // avcılarını bağlar, diğerleri bombardımana gider: hepsi eskortlarla uğraşınca bombardıman uçaklarına kimse
    // kalmıyordu (Britanya Muharebesi'nde RAF da böyle bölünürdü).
    const hasBombers = candidates.some((e) => e.spec.role !== 'fighter');
    const hasFighters = candidates.some((e) => e.spec.role === 'fighter');
    const autoSplit = hasBombers && hasFighters && alive.length >= 3 && (p.type === 'cap' || p.type === 'sweep' || p.type === 'intercept');
    const taskOf = (m: Aircraft): FlightTask => {
      const t = p.task ?? 'auto';
      if (t !== 'auto') return t;
      return autoSplit ? (Math.floor(m.slot / 2) === 0 ? 'fighters' : 'bombers') : 'auto';
    };
    const counts = new Map<number, number>();
    const give = (m: Aircraft, e: Aircraft) => {
      this.assigned.set(m.id, e.id);
      counts.set(e.id, (counts.get(e.id) ?? 0) + 1);
    };
    // Kapak doktrinindeki kanat adamı liderini kollar; oyuncunun emri onu da hedefe gönderir (eskiden emir yok sayılıyordu)
    // Ateş etmeyen hedefte (yalnız Noel Baba, santa.ts) kollanacak bir şey yok: kanat adamı da saldırır
    const harmless = candidates.length > 0 && candidates.every((e) => !!e.santa);
    const coverWing = (m: Aircraft) => !harmless && p.doctrine === 'cover' && !!this.wingLeaderOf(m);
    const shooters = alive.filter((m) => fightsAir(m.spec, p.type) && m.armed && (!coverWing(m) || ordered.has(m)));
    // 1. Oyuncunun emri
    for (const [m, e] of ordered) if (shooters.includes(m)) give(m, e);
    // 2. Bağlılık (2026-11-18): yakın dövüşteki avcı hedefini düşürmeden bırakmaz. Eskiden her saniye baştan seçiliyor,
    // mevcut hedefe yalnız 900 m öncelik veriliyordu: düşman dönüp açılınca ya da ikinci bir dost aynı hedefe yönelince
    // pilot yarım bıraktığı düşmanı bırakıp uzaktakine gidiyordu. Bırakmanın sebepleri: hedef 2,5 km'den uzaklaştı,
    // aynı hedefte zaten iki dost var, ya da kurtarma (aşağıda). Atış mesafesindeki hedef (700 m içi) hiç bırakılmaz:
    // eskiden 225–600 m'de, tam ateş edecekken bırakılıyordu
    const attacking = (e: Aircraft) => !!e.brain.target && protect.includes(e.brain.target) && e.pos.distanceTo(e.brain.target.pos) < 1200;
    for (const m of shooters) {
      if (this.assigned.has(m.id)) continue;
      const cur = m.brain.target;
      if (!cur || !candidates.includes(cur)) continue;
      const d = m.pos.distanceTo(cur.pos);
      // Dal-vur avcısı geçişten sonra uzaklaşırken ya da tırmanırken bağlı değildir: sıradaki dalışı için hedefini
      // serbestçe seçer (bağlılık onu uyanmış aynı hedefe döndürüyordu; Bf 109 E – Hurricane 4'e 4 payı %58 → %46)
      if (d > 700 && m.brain.combat.phase !== 'attack') continue;
      if (d > COMMIT_RANGE || (counts.get(cur.id) ?? 0) >= 2) continue;
      // Güdümlü füzesi olan avcı, hedefi yüzünü dönmüşken kuyruğunu gösteren başka düşmana geçer
      if (d > 900 && m.missileCount > 0 && !shotLooksGood(m, cur) && candidates.some((e) => e !== cur && shotLooksGood(m, e))) continue;
      // Kurtarma: kendi hedefi atış mesafesinde değil (700 m ötesi) ve kimseye saldırmıyorken, bir dosta saldıran düşman
      // çok yakında (1,2 km içi) ve kendi hedefinden belirgin yakınsa
      if (d > 700 && !attacking(cur) && candidates.some((e) => e !== cur && attacking(e) && e.pos.distanceTo(m.pos) < Math.min(1200, d - 300))) continue;
      give(m, cur);
    }
    // 3. Diğerleri: uzaklık, önceliklerle orantılı kısalır (sabit metre indirimi uzaktaki bombardıman ya da görev
    // hedefini yanı başındaki düşmanın önüne geçiriyordu); arkada kalan düşmana dönmenin bedeli eklenir
    for (const m of shooters) {
      if (this.assigned.has(m.id)) continue;
      const task = taskOf(m);
      let best: Aircraft | null = null;
      let bestScore = Infinity;
      for (const e of candidates) {
        const d = m.pos.distanceTo(e.pos);
        let k = 1;
        let add = 0;
        // Hasarlı düşmanı bitir
        if (isCrippled(e)) k *= 0.8;
        const bomber = e.spec.role !== 'fighter';
        if (task === 'bombers') {
          // Bombardımana giden: avcıyla yalnız kendisine saldıranla çatışır
          if (bomber) k *= 0.5;
          else if (!(e.brain.target === m && d < 1500)) add += 4000;
        } else if (task === 'fighters') {
          // Eskortlarla uğraşan: önce avcılar; bombardımana ancak avcı kalmayınca
          if (bomber) add += 3000;
          else k *= 0.7;
        } else if (bomber) k *= p.type === 'escort' ? 0.9 : 0.65;
        if (e.brain.target && protect.includes(e.brain.target)) k *= attacking(e) ? 0.55 : 0.75;
        if (e.id === p.targetAircraftId) k *= 0.55;
        if (m.brain.target === e) k *= 0.75;
        if (m.missileCount > 0 && shotLooksGood(m, e)) k *= 0.45;
        _to.subVectors(e.pos, m.pos).divideScalar(Math.max(d, 1));
        add += (1 - m.fwd.dot(_to)) * 350;
        add += (counts.get(e.id) ?? 0) * 1300;
        const score = d * k + add;
        if (score < bestScore) {
          bestScore = score;
          best = e;
        }
      }
      if (best) give(m, best);
    }
    // Kanat adamını kendiliğinden serbest bırakmak denendi (2026-12-04, oyuncu bildirimi #54: "kanat adamları dövüşte
    // ayrılmıyor"): kimsenin almadığı düşmana, ya da yalnız bir dosta saldırana gitmesi. İkisi de dal-vur avcılarının
    // karnesini 8–13 puan düşürdü, aralıktaki eşleşme 11 → 9 (sim:bench 4'e 4, 192 koşu): ikili uçuş onların asıl gücü.
    // Kapak doktrini kaldı; kanat adamı oyuncunun emriyle ayrılır
  }
}

function distToAny(e: Aircraft, list: Aircraft[]): number {
  let d = Infinity;
  for (const a of list) d = Math.min(d, a.pos.distanceTo(e.pos));
  return d;
}
