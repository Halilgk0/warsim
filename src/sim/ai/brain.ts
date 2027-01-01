// Uçak beyni: kol görevi (strateji) → davranış (taktik) → otopilot (pilotaj).
// Öncelik sırası: yer operasyonu > ilk tırmanış > acil durum > iniş > tehditten kaçış > avcı çatışması > kol görevi.

import { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import type { MissileDef } from '../aircraft/specs';
import type { World } from '../world';
import type { Airbase } from '../structures/airbase';
import type { TaxiRun } from '../structures/taxi';
import { fly, newCommand, resetCommand, type FlyCommand } from '../aircraft/pilot';
import { engineRunning, glideRatio, stallSpeed } from '../aircraft/flightModel';
import { groundLevel } from '../terrain';
import { enginesDead, isCrippled } from '../aircraft/damage';
import { combatCommand, coverCommand } from './combat';
import { diveBombCommand } from './strike';
import { attackCommand } from './attack';
import { bombRunLeader, stickDrop, straggle } from './levelBomb';
import { perceive, findThreat } from './perception';
import { climbout, groundUpdate, landing, newOps, type OpsState } from './ops';
import { burnerControl } from './burner';
import { missileBreak, missileSnap, newIrState, watchMissiles } from './missiles';
import { groupClimb, jetClimb, newSternState, patrolCircle, sternTurn } from './intercept';
import { FORMATION_NAMES, escortWeave, holdFormation, slotOffset } from './formation';
import { headingWithAlt, orbitDir, routeTo, terrainFollow } from './nav';
import { avoidAA, flakWeave } from './aaEvade';
import { fightsAir, speedFor } from './missions';
import type { FlightContact, FlightGroup } from './flightGroup';
import { clamp } from '../../core/math';
import { habitOf, stationDrift } from './habit';
import { L } from '../../i18n';
import * as dm from '../dmath';
import { rnd } from '../rng';

export type AttackPhase =
  | 'wait' | 'ingress' | 'dive' | 'pullout' | 'reposition' | 'approach' | 'popup' | 'extend' | 'turn' | 'rally';

export interface CombatState {
  /** attack: saldırı · extend: uzaklaş · climb: avantaj için tırman (enerji avcısı). */
  phase: 'attack' | 'extend' | 'climb';
  phaseTime: number;
  jinkTime: number;
  jinkDir: Vector3;
  /** Pilotun takip hatası: nişan yönüne eklenen, yavaşça değişen sapma. */
  aimNoise: Vector3;
  aimNoiseGoal: Vector3;
  aimNoiseTime: number;
  /** Kafa kafaya geçişte ateş kararı (geçiş başına bir kez verilir). null = karar yok. */
  headOnShoot: boolean | null;
  /** Öne dönüş (lead turn) için seçilen yan (+1 sağ, -1 sol). */
  leadSide: number;
  /** Uzaklaşırken hızı irtifaya çeviriyor (dikine kopuş; başlayınca hız düşene kadar sürer). */
  zoom: boolean;
  /** Bombardıman kutusuna önden saldırı: 0 öne geçiyor, 1 karşıdan saldırıyor, 2 geçişten sonra aşağı kopuyor. */
  boxRun: 0 | 1 | 2;
  boxTime: number;
  /** Geçiş sonrası kopuş yönü (kutudaki uçaklardan en uzak boşluk). */
  boxDir: Vector3;
  /** Kanat adamı: liderin son görülen önden saldırı adımı (lider yeni geçişe başlayınca o da katılır) */
  boxLead: number;
}

export interface AttackState {
  phase: AttackPhase;
  started: boolean;
  done: boolean;
  passes: number;
  aimOffset: Vector3;
  impact: Vector3;
  aimPoint: Vector3;
  phaseTime: number;
  rocketsPass: number;
  bombsPass: number;
  lastShot: number;
  lastBomb: number;
  targetId: number | null;
}

const _p = new Vector3();
const _lf = new Vector3();

/** Paketin bütün uçakları tırmanış çizelgesiyle uçan jet mi (yavaş tiplerle giden jet onların temposunda tırmanır). */
function jetsOnly(flights: FlightGroup[]): boolean {
  for (const f of flights) for (const m of f.formed) if (!m.spec.climbRun) return false;
  return true;
}

/** Koldaki en geride kalan uçağın liderden uzaklığı (m). */
function lagBehind(ac: Aircraft, fl: FlightGroup): number {
  let far = 0;
  for (const m of fl.formed) if (m !== ac) far = Math.max(far, m.pos.distanceTo(ac.pos));
  return far;
}

export class Brain {
  /** Arayüzde gösterilen anlık davranış. */
  status = L('Hazır', 'Ready');
  target: Aircraft | null = null;
  threat: Aircraft | null = null;
  /**
   * Oyuncunun verdiği hava hedefi (düşman uçağın kimliği; null = kol kendisi seçer). Kol bu avcıya o hedefi atar;
   * hedef düşünce, inince, uçak koptuğunda ya da kol dönüşe geçince kalkar (flightGroup.ts assignTargets).
   */
  order: number | null = null;
  fireGuns = false;
  /** Hava hedefine ateşte hedef uzaklığı (m; 0 = hava hedefi yok): kısa cephaneli top yakına saklanır. */
  aimRange = 0;
  releaseBomb = false;
  /** Pike bombardımanında tüm bombaları tek seferde bırak. */
  releaseAll = false;
  fireRocket = false;
  /** Bu adımda güdümlü füze atılacak hedef (−1: yok) ve atılacak tür (null: sıradaki). */
  fireMissile = -1;
  fireWith: MissileDef | null = null;
  /** Güdümlü füze: ton, yoldaki füzem, bana gelen füze (ai/missiles.ts). */
  readonly ir = newIrState();
  /** Karşıdan gelen hedefin arkasına dolanma (ai/intercept.ts). */
  readonly stern = newSternState();
  /** Koldan koptu (hasar, yakıt): tek başına üsse dönüyor. */
  detached = false;
  /** Vurulduysa mürettebatın paraşütle atlayacağı zaman. */
  bailAt = Infinity;
  detachReason = '';
  readonly combat: CombatState = {
    phase: 'attack', phaseTime: 0, jinkTime: 0, jinkDir: new Vector3(),
    aimNoise: new Vector3(), aimNoiseGoal: new Vector3(), aimNoiseTime: 0, headOnShoot: null, leadSide: 1, zoom: false, boxRun: 0, boxTime: 0, boxLead: 0, boxDir: new Vector3(),
  };
  readonly attack: AttackState = {
    phase: 'wait', started: false, done: false, passes: 0, aimOffset: new Vector3(), impact: new Vector3(),
    aimPoint: new Vector3(), phaseTime: 0, rocketsPass: 0, bombsPass: 0, lastShot: -1e9, lastBomb: -1e9, targetId: null,
  };
  readonly ops: OpsState = newOps();
  readonly cmd = newCommand();
  /** Kolu olmayan uçağın kendi temasları. */
  readonly contacts = new Map<number, FlightContact>();
  private perceiveTimer = rnd() * 0.5;
  private emergencyTimer = rnd();
  private lastTarget: Aircraft | null = null;
  /** Hedef atanınca formasyondan kopma zamanı (pilotun tepki süresi; habit.ts). */
  private engageAt = 0;
  /** Son çatışma anı (hedef ya da tehdit vardı). */
  private lastFight = -1e9;
  /** Kanat adamının algıladığı lider yönü (dönüşe gecikmeyle uyar) ve son formasyon tutuşu. */
  private readonly lagFwd = new Vector3();
  private lagLeader = -1;
  private lagTime = -1e9;
  /** Gecikme karışımı 1 − e^(−dt/gecikme): adım ve gecikme değişmedikçe aynı (her adımda exp edilmesin). */
  private lagDt = NaN;
  private lagMix = 0;

  beginTaxi(base: Airbase, run: TaxiRun): void {
    this.ops.mode = 'taxi';
    this.ops.baseId = base.s.id;
    this.ops.taxi = run;
  }

  beginTakeoff(base: Airbase): void {
    this.ops.mode = 'takeoff';
    this.ops.baseId = base.s.id;
  }

  beginLanding(base: Airbase): void {
    const ops = this.ops;
    if (ops.mode === 'landing' && ops.baseId === base.s.id) return;
    ops.mode = 'landing';
    ops.baseId = base.s.id;
    ops.stage = 'hold';
    ops.queue = 99;
    ops.requestTimer = 0;
    ops.goArounds = 0;
    ops.iafTime = 0;
    ops.style = null;
  }

  detach(ac: Aircraft, world: World, reason: string): void {
    if (this.detached) return;
    this.detached = true;
    this.order = null;
    this.detachReason = reason;
    world.log(L(`${ac.callsign}: ${reason}, koldan ayrılıp üsse dönüyor`, `${ac.callsign}: ${reason}, leaving the flight for base`), ac.team, 'combat');
  }

  groundUpdate(ac: Aircraft, world: World, dt: number): void {
    this.fireGuns = this.releaseBomb = this.releaseAll = this.fireRocket = false;
    this.fireMissile = -1;
    this.aimRange = 0;
    groundUpdate(ac, this, world, dt);
  }

  update(ac: Aircraft, world: World, dt: number): void {
    this.fireGuns = this.releaseBomb = this.releaseAll = this.fireRocket = false;
    this.fireMissile = -1;
    this.aimRange = 0;
    const fl = ac.flight;
    const contacts = fl ? fl.contacts : this.contacts;

    this.perceiveTimer -= dt;
    if (this.perceiveTimer <= 0) {
      this.perceiveTimer = 0.45 + rnd() * 0.15;
      perceive(ac, world, this.contacts);
      this.threat = findThreat(ac, world, contacts);
      watchMissiles(ac, world, this.ir);
    }
    if (this.threat && !this.threat.airborne) this.threat = null;

    this.emergencyTimer -= dt;
    if (this.emergencyTimer <= 0) {
      this.emergencyTimer = 1;
      this.checkEmergency(ac, world);
    }

    const cmd = this.cmd;
    resetCommand(cmd, ac);
    const s = ac.spec;
    const isFighter = fightsAir(s, fl?.plan.type);
    const armed = ac.armed;

    // Kolun atadığı hedef
    if (fl && isFighter && !this.detached && fl.engaged) {
      const tid = fl.assigned.get(ac.id);
      if (tid !== undefined) this.target = world.aircraftById(tid) ?? null;
      // Kapak doktrininde hedef verilmeyen kanat adamı liderin dövüşünü sürdürür; oyuncu kolu geri çağırdıysa sürdürmez
      else if (!fl.wingLeaderOf(ac) || fl.plan.doctrine !== 'cover' || fl.stats.recalled) this.target = null;
    } else this.target = null;
    if (this.target && !this.target.airborne) this.target = null;
    if (this.target !== this.lastTarget) {
      this.combat.phase = 'attack';
      this.combat.phaseTime = 0;
      if (this.target && !this.lastTarget) {
        world.logEngagement(ac, this.target);
        // Tepki süresi yalnız çatışmanın başında, formasyondan kopuşta: dövüşün içinde her yeni hedefte beklemek dal-vur
        // avcısını zayıflatıyordu
        if (world.time - this.lastFight > 20) this.engageAt = world.time + habitOf(ac).react / Math.max(0.6, ac.skill);
      }
      this.lastTarget = this.target;
    }
    if (this.target || this.threat) this.lastFight = world.time;

    if (ac.hasTank && (this.threat || (fl?.engaged && isFighter))) {
      ac.jettisonTanks();
      world.log(L(`${ac.callsign} dış yakıt tanklarını attı`, `${ac.callsign} dropped its external tanks`), ac.team, 'combat');
    }

    if (this.ops.mode === 'climbout') {
      climbout(ac, this, cmd);
      burnerControl(ac, world, cmd);
      fly(ac, cmd, dt);
      return;
    }

    const committedAttack = this.attack.phase === 'dive' || this.attack.phase === 'pullout';
    const canEvade = !ac.heavy && !committedAttack;
    const threatened = !!this.threat && canEvade && (isFighter || this.threat.pos.distanceTo(ac.pos) < 1000);

    if (this.ops.mode === 'landing') {
      const committed = this.ops.stage === 'final' || this.ops.stage === 'flare';
      if (!(threatened && armed && isFighter && !committed)) {
        landing(ac, this, world, dt, cmd);
        burnerControl(ac, world, cmd);
        fly(ac, cmd, dt);
        return;
      }
    }

    // Hedef atanan pilot formasyondan kendi tepki süresiyle kopar (kolun hepsi aynı anda kırılmasın)
    const ready = world.time >= this.engageAt;
    if (this.ir.threat >= 0 && missileBreak(ac, this, world, cmd)) {
      // Füzeden kaçış her şeyden önce gelir
    } else if (threatened) {
      combatCommand(ac, this, world, dt, cmd);
    } else if (ready && isFighter && armed && fl && fl.engaged && !this.detached && fl.plan.doctrine === 'cover' && fl.wingLeaderOf(ac) && !fl.assigned.has(ac.id)) {
      coverCommand(ac, this, fl.wingLeaderOf(ac)!, world, dt, cmd);
    } else if (ready && isFighter && armed && this.target && !this.detached) {
      combatCommand(ac, this, world, dt, cmd);
    } else if (s.strikeDuty && ac.missileCount > 0 && !ac.heavy && !committedAttack && missileSnap(ac, this, world, dt, cmd)) {
      // Taarruza çıkan Buccaneer'ın savunma füzesi: yalnız önünden geçen düşmana fırsat atışı, peşine düşmez
    } else if (this.detached || !fl) {
      this.soloRtb(ac, world, cmd);
    } else {
      this.flightBehavior(ac, fl, world, dt, cmd);
    }
    burnerControl(ac, world, cmd);
    fly(ac, cmd, dt);
  }

  private checkEmergency(ac: Aircraft, world: World): void {
    if (enginesDead(ac.damage) || ac.totalFuel <= 0) this.engineOut(ac, world);
    // Hasarlı, irtifa tutamayan uçak (güç kaybı, delik kanat): alçakta tutunma hızına yaklaşınca pilot uygun araziye
    // gövde üstü iner (üsse sürünürken yere değip "çakılıyordu")
    else if (ac.status === 'flying' && this.detached && isCrippled(ac) && this.ops.mode !== 'landing') {
      const agl = ac.pos.y - groundLevel(ac.pos.x, ac.pos.z);
      if (agl < 120 && ac.speed < stallSpeed(ac) * 1.35 && ac.fwd.y < 0.03) world.abandon(ac, 'forced');
    }
    if (ac.status !== 'flying' || this.detached || this.ops.mode === 'landing') return;
    if (enginesDead(ac.damage)) this.detach(ac, world, L('motor durdu', 'engine out'));
    else if (ac.totalFuel <= 0) this.detach(ac, world, L('yakıt bitti', 'out of fuel'));
    else if (isCrippled(ac)) this.detach(ac, world, L('ağır hasarlı', 'badly damaged'));
    else if (!ac.flight && world.isBingo(ac)) this.detach(ac, world, L('yakıt azaldı', 'low on fuel'));
  }

  /**
   * Motor durdu: süzülme menzili üsse yetmiyorsa pilot atlar (yeterince yüksekse) ya da uygun araziye zorunlu
   * iniş yapar. Üsse yetişirse motorsuz iner.
   */
  private engineOut(ac: Aircraft, world: World): void {
    const base = world.nearestAirbase(ac.team, ac.pos, (b) => b.usable);
    const agl = ac.pos.y - groundLevel(ac.pos.x, ac.pos.z);
    const reach = agl * glideRatio(ac.spec) * 0.75;
    const d = base ? dm.hypot2(base.s.pos.x - ac.pos.x, base.s.pos.z - ac.pos.z) : Infinity;
    if (base && d < 3500 && agl < 350) {
      world.deadStickLanding(ac, base);
      return;
    }
    if (d > reach + 2000) world.abandon(ac, agl > 450 ? 'bail' : 'forced');
  }

  /** Tek başına en yakın kullanılabilir üsse dönüş. */
  private soloRtb(ac: Aircraft, world: World, cmd: FlyCommand): void {
    const home = world.airbaseById(ac.flight?.returnBaseId ?? ac.homeBaseId);
    const base = home && home.usable ? home : world.nearestAirbase(ac.team, ac.pos, (b) => b.usable);
    if (!base) {
      orbitDir(cmd.dir, ac, ac.pos, 2000, ac.pos.y);
      this.status = L('İnecek üs yok!', 'No base to land at!');
      return;
    }
    const dx = base.s.pos.x - ac.pos.x;
    const dz = base.s.pos.z - ac.pos.z;
    const d = dm.hypot2(dx, dz);
    if (d < 6500) {
      this.beginLanding(base);
      return;
    }
    if (!engineRunning(ac) || enginesDead(ac.damage)) {
      // Süzülüş: hız kaybetmemek için hafif burun aşağı
      const l = d || 1;
      cmd.dir.set(dx / l, -0.09, dz / l);
      cmd.maxG = 2;
      this.status = `${L('Motor durdu: üsse süzülüyor', 'Engine out: gliding to base')} (${(d / 1000).toFixed(1)} km)`;
      return;
    }
    // Önce düşman bombardıman kutusunun nişancı menzilinden yana ve aşağı çık: üs çoğu zaman bombardıman rotasının
    // ilerisinde, kutunun önünde aynı yöne sürünen hasarlı avcı dakikalarca dövülüyordu
    let gun: Aircraft | null = null;
    let gd = 1400;
    for (const e of world.aircraft) {
      if (e.team === ac.team || !e.airborne || e.spec.role !== 'bomber' || !e.turrets.length) continue;
      const de = e.pos.distanceTo(ac.pos);
      if (de < gd) {
        gd = de;
        gun = e;
      }
    }
    if (gun) {
      let px = -gun.fwd.z;
      let pz = gun.fwd.x;
      const pl = dm.hypot2(px, pz) || 1;
      const side = (ac.pos.x - gun.pos.x) * px + (ac.pos.z - gun.pos.z) * pz >= 0 ? 1 : -1;
      px = (px / pl) * side;
      pz = (pz / pl) * side;
      cmd.dir.set(px, ac.pos.y - groundLevel(ac.pos.x, ac.pos.z) > 600 ? -0.35 : 0, pz);
      cmd.maxG = 3;
      this.status = `${this.detachReason ? this.detachReason[0].toUpperCase() + this.detachReason.slice(1) : L('Dönüş', 'Returning')}: ${L('nişancı menzilinden çıkıyor', 'leaving gunner range')}`;
      return;
    }
    routeTo(cmd.dir, ac, dx, dz, Math.max(base.s.pos.y + 900, Math.min(ac.pos.y, 2500)));
    avoidAA(ac, world, cmd.dir, null, base.s.pos);
    flakWeave(ac, world, cmd.dir);
    cmd.speed = ac.spec.cruiseSpeed;
    cmd.maxG = 2.5;
    this.status = `${this.detachReason ? this.detachReason[0].toUpperCase() + this.detachReason.slice(1) : L('Dönüş', 'Returning')}: ${base.s.name} (${(d / 1000).toFixed(1)} km)`;
  }

  /**
   * Formasyonda yer tutma. İstasyon yavaşça salınır (savaş kutusunda az) ve kanat adamı liderin dönüşüne kendi
   * gecikmesiyle uyar (habit.ts): kol liderin her hareketini aynı anda, milimetrik kopyalamaz.
   */
  private follow(ac: Aircraft, fl: FlightGroup, leader: Aircraft | null, cmd: FlyCommand, world: World, dt: number): boolean {
    if (!leader || leader === ac) return false;
    const idx = Math.max(fl.formationIndex(ac), 1);
    const off = slotOffset(fl.plan.formation, idx, fl.spacing(ac));
    stationDrift(ac, world.time, fl.spacing(ac), fl.plan.formation === 'box' ? 0.45 : 1, off);
    _lf.set(leader.fwd.x, 0, leader.fwd.z);
    if (_lf.lengthSq() < 1e-6) _lf.set(0, 0, -1);
    _lf.normalize();
    if (this.lagLeader !== leader.id || world.time - this.lagTime > 0.5) this.lagFwd.copy(_lf);
    else {
      // Gecikme uçağın kendi sabiti (habitOf, kimlikten): yalnız adım boyu değişince yeniden hesaplanır
      if (dt !== this.lagDt) {
        this.lagDt = dt;
        this.lagMix = 1 - dm.exp(-dt / habitOf(ac).lag);
      }
      this.lagFwd.lerp(_lf, this.lagMix).normalize();
    }
    this.lagLeader = leader.id;
    this.lagTime = world.time;
    const cruise = fl.phase === 'enroute' || fl.phase === 'action' || fl.phase === 'egress' || fl.phase === 'rtb';
    holdFormation(ac, leader, off, cmd, undefined, this.lagFwd, cruise && !fl.engaged && ac.spec.climbRun && leader.spec.climbRun);
    if (fl.plan.lowLevel && (fl.phase === 'enroute' || fl.phase === 'action')) cmd.minAlt = fl.plan.agl * 0.6;
    this.status = `${L('Formasyonda', 'In formation')}: ${FORMATION_NAMES[fl.plan.formation]} (${leader.callsign})`;
    return true;
  }

  private flightBehavior(ac: Aircraft, fl: FlightGroup, world: World, dt: number, cmd: FlyCommand): void {
    const leader = fl.leader();
    const isLeader = leader === ac;
    const s = ac.spec;
    switch (fl.phase) {
      case 'ground':
      case 'formup':
        if (isLeader || !leader) {
          orbitDir(cmd.dir, ac, fl.rendezvous, 1800, fl.rendezvousAlt);
          cmd.speed = s.cruiseSpeed * 0.85;
          cmd.maxG = 2.2;
          this.status = L('Toplanma noktasında kolu bekliyor', 'Waiting for the flight at the rally point');
        } else {
          this.follow(ac, fl, leader, cmd, world, dt);
          this.status = `${L('Kola katılıyor', 'Joining up')} (${leader.callsign})`;
        }
        break;
      case 'enroute':
        if (isLeader) this.navRoute(ac, fl, cmd, world);
        else this.follow(ac, fl, leader, cmd, world, dt);
        break;
      case 'action':
        this.missionAction(ac, fl, leader, isLeader, world, dt, cmd);
        break;
      case 'egress':
      case 'rtb':
        if (isLeader) this.navHome(ac, fl, world, cmd);
        else this.follow(ac, fl, leader, cmd, world, dt);
        break;
      case 'landing':
      case 'done': {
        const base = world.airbaseById(fl.returnBaseId);
        if (base) this.beginLanding(base);
        else this.soloRtb(ac, world, cmd);
        break;
      }
    }
  }

  private navRoute(ac: Aircraft, fl: FlightGroup, cmd: FlyCommand, world: World): void {
    const p = fl.plan;
    // Paketteki izleyen kol: öndeki kolun arkasında kademeli uçar
    const lead = fl.packageLead(world);
    const ll = lead && lead !== fl ? lead.leader() : null;
    if (ll) {
      const k = Math.max(1, lead!.packageFlights(world).indexOf(fl));
      const row = Math.ceil(k / 2);
      const side = k % 2 === 1 ? 1 : -1;
      holdFormation(ac, ll, { right: side * 700 * row, back: 650 * row, up: p.lowLevel ? 0 : 60 * row }, cmd, p.lowLevel ? p.agl * 0.6 : undefined, undefined,
        ac.spec.climbRun && ll.spec.climbRun);
      this.status = L(`Paket: ${lead!.name} kolunu izliyor`, `Package: following ${lead!.name} flight`);
      return;
    }
    const wp = fl.route[fl.routeIndex];
    if (!wp) return;
    const dx = wp.x - ac.pos.x;
    const dz = wp.z - ac.pos.z;
    if (p.lowLevel) {
      terrainFollow(cmd.dir, ac, dx, dz, p.agl);
      cmd.minAlt = p.agl * 0.6;
    } else routeTo(cmd.dir, ac, dx, dz, p.altitude);
    // Yatay bombardımanda koşu çizgisini (son rota noktası IP → hedef) kapsayan bataryalar dolanılmaz (aaEvade.ts)
    avoidAA(ac, world, cmd.dir, world.planTargetPos(p), wp, undefined, p.type === 'levelBomb' ? fl.route[fl.route.length - 1] ?? null : null);
    // Yatay bombardıman hedefe 25 km kala zikzakı bırakır: bomba koşusu düz ve oturmuş başlasın (2026-12-01, oyuncu bildirimi:
    // "B-29'lar sağa sola savruluyor, bombalar ıskalıyor"; gerçekte de koşuda kaçamak yapılmazdı)
    const tp = world.planTargetPos(p);
    const nearRun = p.type === 'levelBomb' && tp && dm.hypot2(tp.x - ac.pos.x, tp.z - ac.pos.z) < 25000;
    if (!nearRun) flakWeave(ac, world, cmd.dir);
    cmd.speed = this.flightSpeed(ac, fl, world);
    cmd.maxG = 2.5;
    if (!p.lowLevel && ac.spec.climbRun && jetsOnly(fl.packageFlights(world))) groupClimb(ac, cmd, p.altitude, lagBehind(ac, fl));
    const km = (dm.hypot2(dx, dz) / 1000).toFixed(1);
    this.status = `${L('İntikal: nokta', 'En route: waypoint')} ${fl.routeIndex + 1}/${fl.route.length} — ${km} km${p.lowLevel ? L(' (alçak uçuş)', ' (low level)') : ''}`;
  }

  /** Kol hızı: en yavaş üyenin (pakette en yavaş tipin) yetişebileceği hız. */
  private flightSpeed(ac: Aircraft, fl: FlightGroup, world?: World): number {
    let v = speedFor(ac.spec, fl.plan.speed);
    const flights = world && fl.phase === 'enroute' ? fl.packageFlights(world) : [fl];
    for (const f of flights) {
      for (const m of f.formed) v = Math.min(v, m.spec.vMax * 0.88, f === fl ? Infinity : speedFor(m.spec, fl.plan.speed));
    }
    return v;
  }

  private navHome(ac: Aircraft, fl: FlightGroup, world: World, cmd: FlyCommand): void {
    const base = world.airbaseById(fl.returnBaseId) ?? world.nearestAirbase(ac.team, ac.pos, (b) => b.usable);
    if (!base) return;
    const dx = base.s.pos.x - ac.pos.x;
    const dz = base.s.pos.z - ac.pos.z;
    const p = fl.plan;
    let climbTo = -1;
    if (p.lowLevel && fl.phase === 'egress') {
      terrainFollow(cmd.dir, ac, dx, dz, p.agl);
      cmd.minAlt = p.agl * 0.6;
    } else {
      const bomber = ac.spec.role === 'bomber';
      // Dönüş irtifası en çok 3.500 m. Bombardıman ise bulunduğu irtifada (görev irtifasına dek) kalır, yalnız aşağıdaki süzülmeyle
      // alçalır: hedefin üstünden hemen 3.500 m'ye inip düşman uçaksavarının içine dalıyordu (2026-12-04, oyuncu bildirimi #54). Şimdiki
      // irtifayla sınırlı: alçalan kol yeniden tırmanmaz.
      const top = bomber ? Math.min(p.altitude, Math.max(ac.pos.y, 3500)) : Math.min(p.altitude, 3500);
      let alt = Math.max(base.s.pos.y + 1200, top);
      // Bombardıman dönüşte erkenden, ~6° ile alçalır: iniş kolu üsse 7 km kala başlar, kol bekleme irtifasına orada varmalı. Kol
      // bekleme yığınının üstüne iner (sıradakiler kendi katlarına alçalır, tırmanmaz)
      if (bomber) {
        const stack = base.holdAltitude(base.landingQueue.length + fl.members.length - 1);
        alt = Math.min(alt, Math.max(base.s.pos.y + 1200, stack + Math.max(0, dm.hypot2(dx, dz) - 7000) * 0.1));
      }
      routeTo(cmd.dir, ac, dx, dz, alt);
      climbTo = alt;
    }
    avoidAA(ac, world, cmd.dir, null, base.s.pos);
    flakWeave(ac, world, cmd.dir);
    cmd.speed = this.flightSpeed(ac, fl);
    cmd.maxG = 2.5;
    if (climbTo > 0 && ac.spec.climbRun) groupClimb(ac, cmd, climbTo, lagBehind(ac, fl));
    const reason = fl.rtbReason ? ` (${fl.rtbReason})` : '';
    this.status = `${fl.phase === 'egress' ? L('Hedeften çıkış', 'Egress') : L('Üsse dönüş', 'Returning to base')}${reason}: ${(dm.hypot2(dx, dz) / 1000).toFixed(1)} km`;
  }

  private missionAction(
    ac: Aircraft, fl: FlightGroup, leader: Aircraft | null, isLeader: boolean, world: World, dt: number, cmd: FlyCommand,
  ): void {
    const p = fl.plan;
    const s = ac.spec;
    switch (p.type) {
      case 'cap':
      case 'sweep': {
        if (!isLeader) {
          this.follow(ac, fl, leader, cmd, world, dt);
          break;
        }
        const center = p.targetPos ?? ac.pos;
        const gci = this.gciVector(ac, fl, world, center, p.patrolRadius * 2.5);
        if (gci) {
          headingWithAlt(cmd.dir, ac, gci.x - ac.pos.x, gci.z - ac.pos.z, Math.max(gci.y + 300, ac.pos.y - 300));
          if (s.climbRun) jetClimb(cmd.dir, ac, gci.y + 300);
          cmd.speed = s.vMax * 0.9;
          // Art yakıcılı önleyici temasa koşar (6 km'den uzakken)
          cmd.afterburner = cmd.burnerDash = gci.distanceToSquared(ac.pos) > 6000 * 6000;
          this.status = L('Yer kontrolü radar temasına yönlendiriyor', 'Ground control vectoring to a radar contact');
        } else {
          cmd.speed = speedFor(s, 'eco');
          orbitDir(cmd.dir, ac, center, s.climbRun ? patrolCircle(ac, p.patrolRadius, cmd.speed) : p.patrolRadius, p.altitude);
          if (s.climbRun) groupClimb(ac, cmd, p.altitude, lagBehind(ac, fl));
          const left = Math.max(0, p.stationTime - (world.time - fl.stationStart));
          const laps = p.laps && p.stationTime > 0 ? Math.ceil((left / p.stationTime) * p.laps - 1e-6) : 0;
          this.status = laps
            ? `${L('Devriye', 'Patrol')}: ${L(`${laps} tur kaldı`, `${laps} ${laps === 1 ? 'lap' : 'laps'} left`)}`
            : `${p.type === 'cap' ? L('Devriye', 'Patrol') : L('Tarama', 'Sweep')}: ${Math.ceil(left / 60)} ${L('dk kaldı', 'min left')}`;
        }
        break;
      }
      case 'intercept': {
        if (!isLeader) {
          this.follow(ac, fl, leader, cmd, world, dt);
          break;
        }
        const tgt = p.targetAircraftId !== null ? world.aircraftById(p.targetAircraftId) : undefined;
        const age = world.time - fl.track.time;
        fl.trackEstimate(world.time, _p);
        const R = ac.pos.distanceTo(_p);
        const horiz = dm.hypot2(_p.x - ac.pos.x, _p.z - ac.pos.z);
        const name = tgt ? tgt.callsign : 'hedef';
        if (age > 8 && (horiz < 3500 || fl.searchStart >= 0)) {
          // İz eskidi ve tahmini konuma varıldı: çevrede ara
          orbitDir(cmd.dir, ac, _p, 4500, clamp(Math.max(_p.y, ac.pos.y - 300), groundLevel(ac.pos.x, ac.pos.z) + 600, 9000));
          cmd.speed = speedFor(s, 'cruise');
          cmd.maxG = 2.5;
          this.status = L(`Arama: ${name} ${Math.round(age)} sn'dir görülmedi`, `Searching: ${name} not seen for ${Math.round(age)} s`);
          break;
        }
        // Dönüşten çevrilen kol geriye dönerken irtifasını korur: hedef biraz alçaktaysa burnunu altından geçirip (split-S)
        // 2,5 km kaybediyor, düşmanın altına düşüyordu
        const src = age < 3 ? '' : age < 20 ? L(' · radar/gözcü izi', ' · radar/observer track') : L(` · son iz ${Math.round(age)} sn önce`, ` · last track ${Math.round(age)} s ago`);
        // 2. nesil ya da füzeli jet, karşıdan gelen bombardıman uçağının yanından açılıp arkasına dolanır (ai/intercept.ts)
        if ((s.climbRun || ac.missileCount > 0) && fl.track.role !== 'fighter' && !fl.guided && R < 34000 && R > 1500 &&
          sternTurn(ac, p.targetAircraftId ?? -1, _p, fl.track.vel, 2600, this.stern, cmd)) {
          cmd.afterburner = cmd.burnerDash = true;
          this.status = `${L('Önleme: hedefin arkasına dolanıyor', 'Intercept: swinging in behind the target')} ${name} (${(R / 1000).toFixed(1)} km)${src}`;
          break;
        }
        // Kesişme: hedefin ileride olacağı yere (iz tazeyse)
        const tgo = Math.min(R / Math.max(ac.speed + 40, 60), age < 8 ? 60 : 20);
        _p.addScaledVector(fl.track.vel, tgo);
        const turning = fl.guided && (_p.x - ac.pos.x) * ac.fwd.x + (_p.z - ac.pos.z) * ac.fwd.z < horiz * 0.5;
        headingWithAlt(cmd.dir, ac, _p.x - ac.pos.x, _p.z - ac.pos.z, turning ? Math.max(_p.y + 300, ac.pos.y + 100) : _p.y + 300);
        if (s.climbRun && !turning) jetClimb(cmd.dir, ac, _p.y + 300);
        cmd.throttle = 1;
        cmd.speed = null;
        cmd.maxG = 3;
        cmd.afterburner = cmd.burnerDash = R > 6000 && !turning;
        this.status = `${L('Önleme', 'Intercept')}: ${name} (${(R / 1000).toFixed(1)} km)${src}`;
        break;
      }
      case 'escort': {
        const esc = p.targetFlightId !== null ? world.flightById(p.targetFlightId) : undefined;
        const el = esc?.leader();
        if (!el) {
          if (isLeader) orbitDir(cmd.dir, ac, ac.pos, 2000, ac.pos.y);
          else this.follow(ac, fl, leader, cmd, world, dt);
          break;
        }
        // Her üye kendi formasyon yerini korunan kola göre tutar ve kolla birlikte zikzak çizer
        const idx = fl.formationIndex(ac);
        const so = idx > 0 ? slotOffset(fl.plan.formation, idx, fl.spacing(ac)) : { right: 0, back: 0, up: 0 };
        escortWeave(ac, el, { right: 650 + so.right, back: 250 + so.back, up: 450 + so.up }, fl.weave, isLeader, cmd);
        this.status = L(`Eskort: ${esc!.name} kolu`, `Escort: ${esc!.name} flight`);
        break;
      }
      case 'levelBomb': {
        // Bombası duran, liderin gerisinde kalmış kol uçağı kendi bırakma noktasına düz uçar (levelBomb.ts stickDrop)
        const st = !isLeader && fl.bomb.released && ac.bombCount > 0 ? straggle(ac, world) : null;
        if (isLeader) bombRunLeader(ac, this, world, cmd);
        else if (st && st.lag > 600 && st.toGo > 0 && world.time - fl.bomb.releaseTime < 120) {
          headingWithAlt(cmd.dir, ac, ac.fwd.x, ac.fwd.z, fl.plan.altitude);
          cmd.speed = ac.spec.cruiseSpeed;
          this.status = L('Bombardıman koşusu: kendi nişanıyla', 'Bomb run: on its own sight');
        } else this.follow(ac, fl, leader, cmd, world, dt);
        stickDrop(ac, this, world);
        break;
      }
      case 'diveBomb':
        diveBombCommand(ac, this, world, dt, cmd);
        break;
      case 'attack':
        attackCommand(ac, this, world, dt, cmd);
        break;
      case 'ferry':
        if (isLeader) this.navRoute(ac, fl, cmd, world);
        else this.follow(ac, fl, leader, cmd, world, dt);
        break;
    }
  }

  /** Yer kontrollü önleme: radar temasını devriye bölgesinde bulursa yön verir. */
  private gciVector(ac: Aircraft, fl: FlightGroup, world: World, center: Vector3, radius: number): Vector3 | null {
    const team = world.teams[ac.team];
    if (!team.research.has('gci') || fl.engaged) return null;
    let best: Vector3 | null = null;
    let bestD = Infinity;
    for (const c of team.intel.contacts.values()) {
      if (world.time - c.lastRadar > 12) continue;
      team.intel.estimate(c, world.time, _p);
      const dc = dm.hypot2(_p.x - center.x, _p.z - center.z);
      if (dc > radius) continue;
      const d = _p.distanceTo(ac.pos);
      if (d < bestD) {
        bestD = d;
        best = _p.clone();
      }
    }
    if (best) best.y = clamp(best.y, 300, 9000);
    return best;
  }
}
