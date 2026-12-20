// Yılbaşı sürprizi: Noel Baba (2026-12-19; yalnız yerel, git'te `noel` dalı). Yılbaşı mevsiminde arada bir, gece olunca kızağıyla
// haritanın üstünden geçer; sabah olunca gözden kaybolur. Kimsenin tarafında değildir (team −1) ve ateş etmez. Yüksekte, hızlı ve
// çevik uçar: saldırıya uğrayınca sert kaçamaklarla kurtulur. Kasabaların üstünde alçalıp hediye bırakır (yakalamak için fırsat).
//
// Yalnız uçakla vurulur: uçaksavar hedef almaz, saldırgansız isabet (flak parçası) işlemez. Oyuncunun uçakları düşürürse 4 hangar
// anahtarı (game.ts, sunucu /quests/noel). Botlar da av kolu kaldırır (commander.ts huntSanta), onlar anahtar almaz. Alarm kolu,
// hava saldırısı sireni ve uçaksavar onu görmez. Kızak ışıl ışıl: iki saniyede bir her takımın istihbaratına bildirilir, planlayıcıda
// önleme hedefi olur. Uçuşu kinematik (stepFlight değil): yön, hız ve dönüş G'si aşağıdaki ayarlardan.
// Zorluk ölçümü: tools/sim/noel_av.ts (ayarlar SANTA'da).

import { Matrix4, Quaternion, Vector3 } from 'three';
import { Aircraft } from './aircraft/aircraft';
import { SPECS, type AircraftSpec } from './aircraft/specs';
import { MAP_HALF } from './mapData';
import { groundLevel } from './terrain';
import type { World } from './world';
import type { Structure, StructureKind } from './structures/structure';
import { fmtMoney } from './economy';
import { huntSanta } from './commander';
import { G, clamp } from '../core/math';
import { L } from '../i18n';
import * as dm from './dmath';
import { rand, rnd } from './rng';
import { simNight } from './daylight';

export const SANTA_SPEC_ID = 'noel';

/** Uçuş ve olay ayarları. */
export const SANTA = {
  /** Seyir, kaçış ve hediye bırakma hızı (m/s). Kaçış hızı hızlı pervanelilerin yüksekteki azami hızının biraz altında: arkadan
   *  ancak iyi bir avcı yetişir, ötekiler önden ya da yandan keser. */
  cruise: 145,
  gift: 120,
  /** Kaçarken o anki hızına eklenen (seyirde 175, hediye turunda 150 m/s). */
  dash: 30,
  /** Seyirde ve kaçarken dönüş G'si. */
  nCruise: 2.2,
  nEvade: 6,
  /** En çok tırmanma ve alçalma hızı (m/s). */
  climb: 25,
  sink: 45,
  /** Seyir irtifası (deniz seviyesinden; yerden 2,5 km'den alçak değil). */
  altLo: 6500,
  altHi: 8500,
  /** Hediye: kasabaya giftFrom m kala alçalmaya başlar, üstünde giftAgl m'de orbitR yarıçaplı bir tur atar (orbitMin–orbitMax sn,
   *  arada bir hediye bırakır), sonra yavaşça tırmanır: erken avcıların da yetişebildiği an. */
  giftAgl: 1200,
  giftFrom: 25000,
  orbitR: 1400,
  orbitMin: 90,
  orbitMax: 150,
  /** Her pakette kasabanın sahibine verilen para (kr): bir tur 13–21 paket, ~650–1.050 kr (bir avcı düşürmenin ödülü kadar). */
  giftMoney: 50,
  /** Büyü dayanıklılığı: isabetlerin hasarı bundan düşer (gerçek mermi başına 7,7 mm 0,62, 12,7 mm 1,4, 20 mm ~4–5,5, 30 mm 22;
   *  simüle mermi birkaç gerçek mermidir, specs.ts gun()). */
  hp: 80,
  /** Kaçamak atağı: onu hedef alan uçak bu uzaklıkta (m) ya da vurulunca burst sn sert kırılır, sonra rest sn soluklanır
   *  (düz uçar: vurmak için fırsat). Bir kaçamak yönünün süresi jink sn. */
  evadeRange: 1500,
  burstMin: 4,
  burstMax: 7,
  restMin: 5,
  restMax: 9,
  jinkMin: 0.9,
  jinkMax: 2,
  /** Gece başına gelme olasılığı. */
  chance: 0.25,
  /** Sabah solma süresi (sn) ve en uzun uçuş (gün döngüsü durmuşsa). */
  fade: 3.5,
  maxLife: 1500,
  /** Bot takımının ava çıkma olasılığı ve buluşma noktasına (hediye bırakacağı kasaba ya da kendisi) en uzak üssü (m). */
  huntChance: 0.6,
  huntRange: 35000,
};

export interface SantaState {
  /** Gidilen nokta (y kullanılmaz) ve orası kasaba mı (alçalıp hediye bırakır). */
  readonly wp: Vector3;
  gift: boolean;
  /** Hediye bırakılan kasabanın evi (parayı sahibi alır) ve bu turda ödenen paket sayısı. */
  home: Structure | null;
  paid: number;
  cruiseAlt: number;
  /** Kaçamak atağının ve ardından soluklanmanın bittiği an (sn). */
  evadeUntil: number;
  restUntil: number;
  jinkAt: number;
  readonly jink: Vector3;
  /** Hediye turu: bitiş anı (−1 yok), yönü (±1) ve sıradaki hediye. */
  orbitUntil: number;
  orbitDir: number;
  giftAt: number;
  /** Görünür üst yön (yatış; yumuşatılmış) ve önceki adımın hızı (ivme için). */
  readonly up: Vector3;
  readonly vel: Vector3;
  /** Solma başladı (sn; −1 yok). */
  fadeAt: number;
  born: number;
  reportAt: number;
  sparkAt: number;
  gifts: number;
}

export interface SantaDown {
  team: number;
  callsign: string;
  time: number;
}

const HOMES = new Set<StructureKind>(['townhall', 'smallhouse', 'midhouse', 'house', 'apartment']);

let spec: AircraftSpec | null = null;

/** Noel Baba'nın "uçağı": isabet gövdesi kafileyi kaba bir kutuyla kaplar (hitbox.ts: 14,5 m boy, 1,9 m en, 12 m veter). */
export function santaSpec(): AircraftSpec {
  const b = SPECS.spitfire9;
  spec ??= {
    ...b,
    id: SANTA_SPEC_ID, model: SANTA_SPEC_ID, origin: 'Kuzey Kutbu', description: '', year: 1823,
    hp: SANTA.hp, armor: 0, crew: 1, engines: 1, size: 9, length: 14.5, span: 1.9, wingArea: 1.9 * 12,
    guns: [], turrets: [], hardpoints: [], loadouts: [{ ...b.loadouts[0], place: [] }], maxLoad: 0,
    playable: false, cruiseAlt: 7500,
  };
  // Ad o anki dilde (kızak her gelişinde yeniden adlanır)
  spec.name = L("Noel Baba'nın kızağı", "Santa's sleigh");
  spec.abbr = L('Kızak', 'Sleigh');
  SPECS[SANTA_SPEC_ID] = spec;
  return spec;
}

/** Yılbaşı gecesinin gökyüzü: gelişi, bot avları, sabah gidişi. Kayda yazılmaz. */
export class SantaSky {
  /** Oyun açar: harekât ve yılbaşı mevsimi (game.ts; cihazın takvimi). Başsız ölçümde elle; çok oyunculuda kapalı. */
  enabled = false;
  /**
   * Gece mi (güneş ufkun 6° altında): dünya zamanının tam saniyesinden, varsayılan gün döngüsüyle (daylight.ts simNight;
   * görüntü ayarından bağımsız, her cihazda aynı an).
   */
  night = false;
  /** Deneme: hep gece (game.noel(), kayıt kipi, başsız ölçüm). */
  forceNight = false;
  current: Aircraft | null = null;
  /** Son düşürülüş: oyun bir kez işler (anahtar, bildirim) ve siler. */
  down: SantaDown | null = null;
  private wasNight = false;
  /** simNight'ın son sonucu, saniyede bir hesaplanır (her adımda güneşin yeri adımı yavaşlatıyordu); saniyenin ve saatin saf işlevi. */
  private nightSec = NaN;
  private nightStart = NaN;
  private nightRate = NaN;
  private nightVal = false;
  private comeAt = -1;
  private hunts = new Map<number, { at: number; tries: number }>();

  update(world: World, _dt: number): void {
    const t = world.time;
    const sec = Math.floor(t);
    const clock = world.rules?.clock;
    const cs = clock ? clock.start : NaN;
    const cr = clock ? clock.rate : NaN;
    if (sec !== this.nightSec || !Object.is(cs, this.nightStart) || !Object.is(cr, this.nightRate)) {
      this.nightSec = sec;
      this.nightStart = cs;
      this.nightRate = cr;
      this.nightVal = simNight(sec, clock);
    }
    this.night = this.forceNight || this.nightVal;
    if (this.night && !this.wasNight && this.enabled && !this.current && rnd() < SANTA.chance) {
      // Gecenin ilk yarısında bir an (gece ~1.080 sn sürer)
      this.comeAt = t + rand(20, 300);
    }
    if (!this.night) this.comeAt = -1;
    this.wasNight = this.night;
    if (this.comeAt >= 0 && t >= this.comeAt && this.enabled) {
      this.comeAt = -1;
      this.summon(world);
    }
    const ac = this.current;
    if (!ac) return;
    if (ac.status !== 'flying') {
      this.current = null;
      this.hunts.clear();
      return;
    }
    const s = ac.santa!;
    if (s.fadeAt < 0 && (!this.night || t - s.born > SANTA.maxLife)) {
      s.fadeAt = t;
      world.events.push({ kind: 'santaFade', pos: ac.pos.clone(), vel: ac.velocity(new Vector3()) });
      world.log(L('Sabah oluyor: Noel Baba gözden kayboldu', 'Dawn is breaking: Santa has vanished'), null, 'info');
    }
    if (s.fadeAt >= 0 && t - s.fadeAt > SANTA.fade) {
      ac.status = 'recovered';
      return;
    }
    if (t >= s.reportAt) {
      s.reportAt = t + 2;
      for (const team of world.teams) team.intel.report(ac, 'visual', t);
    }
    if (s.fadeAt >= 0) return;
    // Botların avı: her bot takımı gelişte bir kez zar atar. Ava çıkan takım Noel Baba bir üssüne yaklaşınca (ya da
    // yakınındaki bir kasabaya hediye götürürken) kalkar; ilk koldan 4 dk sonra bir kol daha kaldırabilir
    for (const team of world.teams) {
      if (!team.ai || world.behaviorOf(team.id) === 'peaceful') continue;
      let h = this.hunts.get(team.id);
      if (!h) {
        h = { at: rnd() < SANTA.huntChance ? t + rand(30, 120) : Infinity, tries: 0 };
        this.hunts.set(team.id, h);
      }
      if (t < h.at) continue;
      const mx = s.gift ? s.wp.x : ac.pos.x;
      const mz = s.gift ? s.wp.z : ac.pos.z;
      const alt = s.gift ? groundLevel(mx, mz) + SANTA.giftAgl + 400 : clamp(ac.pos.y - 300, 3000, 7500);
      if (huntSanta(world, team.id, ac, mx, mz, alt, SANTA.huntRange)) {
        h.tries++;
        h.at = h.tries >= 2 ? Infinity : t + 240;
      } else h.at = t + 15;
    }
  }

  /** Noel Baba'yı şimdi getirir (gece zarı tuttu ya da deneme: game.noel()). */
  summon(world: World): Aircraft {
    if (this.current && this.current.status === 'flying') return this.current;
    const ac = new Aircraft(santaSpec(), -1, L('Noel Baba', 'Santa'), { skill: 1.5 });
    const half = MAP_HALF - 3000;
    const side = Math.floor(rnd() * 4);
    const u = rand(-0.7, 0.7) * half;
    const x = side === 0 ? -half : side === 1 ? half : u;
    const z = side === 2 ? -half : side === 3 ? half : u;
    const s: SantaState = {
      wp: new Vector3(), gift: false, home: null, paid: 0, cruiseAlt: rand(SANTA.altLo, SANTA.altHi), evadeUntil: -1, restUntil: -1, jinkAt: 0, jink: new Vector3(),
      orbitUntil: -1, orbitDir: 1, giftAt: 0,
      up: new Vector3(0, 1, 0), vel: new Vector3(), fadeAt: -1, born: world.time, reportAt: world.time, sparkAt: -1, gifts: 0,
    };
    ac.santa = s;
    ac.pos.set(x, Math.max(s.cruiseAlt, groundLevel(x, z) + 2500), z);
    // İlk nokta haritanın ortasına doğru
    ac.fwd.set(-x, 0, -z).normalize();
    pickWaypoint(world, ac, s);
    ac.fwd.set(s.wp.x - x, 0, s.wp.z - z).normalize();
    ac.speed = SANTA.cruise;
    s.vel.copy(ac.fwd).multiplyScalar(ac.speed);
    orient(ac, s.up);
    ac.prevPos.copy(ac.pos);
    ac.prevQuat.copy(ac.quat);
    ac.prevValid = true;
    world.addFree(ac);
    this.current = ac;
    this.hunts.clear();
    world.events.push({ kind: 'santaArrive', pos: ac.pos.clone() });
    world.log(L('Gökte çan sesleri: Noel Baba kızağıyla haritanın üstünde!', 'Sleigh bells in the sky: Santa is flying over the map!'), null, 'info');
    return ac;
  }
}

/** Sıradaki nokta: çoğu kez bir kasaba (alçalır, hediye bırakır), arada önünde bir geçiş noktası. */
function pickWaypoint(world: World, ac: Aircraft, s: SantaState): void {
  const half = MAP_HALF - 6000;
  if (!s.gift && rnd() < 0.6) {
    const homes = world.structures.filter((st) => !st.destroyed && HOMES.has(st.kind));
    const far = homes.filter((st) => {
      const d = dm.hypot2(st.pos.x - ac.pos.x, st.pos.z - ac.pos.z);
      return d > 12000 && d < 80000;
    });
    const pool = far.length ? far : homes;
    if (pool.length) {
      const st = pool[Math.floor(rnd() * pool.length)];
      s.wp.set(st.pos.x + rand(-250, 250), 0, st.pos.z + rand(-250, 250));
      s.gift = true;
      s.home = st;
      return;
    }
  }
  const hdg = dm.atan2(ac.fwd.x, ac.fwd.z) + rand(-1.2, 1.2);
  const d = rand(25000, 55000);
  s.wp.set(clamp(ac.pos.x + dm.sin(hdg) * d, -half, half), 0, clamp(ac.pos.z + dm.cos(hdg) * d, -half, half));
  s.gift = false;
  s.home = null;
  s.cruiseAlt = rand(SANTA.altLo, SANTA.altHi);
}

/** Hediye parası: paket başına kasabanın sahibine giftMoney (defterde turun tek satırı); turun ilk paketinde sahibine bildirim. */
function payGift(world: World, s: SantaState): void {
  const home = s.home;
  if (!s.gift || !home || home.destroyed || !world.structures.includes(home)) return;
  const team = world.teams[home.team];
  if (!team || team.eliminated) return;
  const reason = L("Noel Baba'nın hediyeleri", "Santa's presents");
  world.earn(home.team, SANTA.giftMoney, reason, 'gift', true);
  if (s.paid++ > 0) return;
  const each = fmtMoney(SANTA.giftMoney);
  const text = L(`Noel Baba kasabanın üstünde hediye bırakıyor: her paket +${each}`, `Santa is dropping presents over your town: +${each} each`);
  world.log(text, home.team, 'info');
}

const UP = new Vector3(0, 1, 0);
const _want = new Vector3();
const _acc = new Vector3();
const _upT = new Vector3();
const _x = new Vector3();
const _y = new Vector3();
const _r = new Vector3();
const _q = new Quaternion();
const _qi = new Quaternion();
const _m = new Matrix4();

/** Yönelim: burun fwd, üst up (fwd'ye dik yapılır). */
function orient(ac: Aircraft, up: Vector3): void {
  _x.crossVectors(up, ac.fwd);
  if (_x.lengthSq() < 1e-8) _x.crossVectors(UP, ac.fwd);
  if (_x.lengthSq() < 1e-8) _x.set(1, 0, 0);
  _x.normalize();
  _y.crossVectors(ac.fwd, _x).normalize();
  ac.quat.setFromRotationMatrix(_m.makeBasis(_x, _y, ac.fwd));
  ac.upv.copy(_y);
}

/** Kaçamak yönü: çoğu kez yana sert kırılır, biraz yukarı ya da aşağı (gittiği irtifadan uzaklaşmadan). */
function newJink(ac: Aircraft, s: SantaState, ground: number, altGoal: number): void {
  _r.crossVectors(ac.fwd, UP);
  if (_r.lengthSq() < 1e-6) _r.set(1, 0, 0);
  _r.normalize();
  const side = rnd() < 0.5 ? -1 : 1;
  let vert = clamp((altGoal - ac.pos.y) / 2000, -0.45, 0.45) + rand(-0.3, 0.3);
  if (ac.pos.y < ground + 1000) vert = Math.max(vert, 0.3);
  s.jink.copy(ac.fwd).multiplyScalar(rand(-0.15, 0.45)).addScaledVector(_r, side * rand(0.7, 1)).addScaledVector(UP, vert).normalize();
}

/** Bir simülasyon adımı (world.step uçak döngüsü; beyin ve uçuş modeli yerine). */
export function stepSanta(ac: Aircraft, world: World, dt: number): void {
  const s = ac.santa!;
  const t = world.time;
  const half = MAP_HALF - 4000;
  const ground = groundLevel(ac.pos.x, ac.pos.z);
  // Saldırı altında mı: onu hedef almış ve yakındaki uçak ya da son isabet
  let threat = false;
  for (const e of world.aircraft) {
    if (e === ac || e.status !== 'flying' || e.onGround || e.brain.target !== ac) continue;
    if (e.pos.distanceToSquared(ac.pos) < SANTA.evadeRange * SANTA.evadeRange) {
      threat = true;
      break;
    }
  }
  // Kaçamak atağı ancak soluklanma bitince yeniden başlar
  if ((threat || t - ac.lastHitTime < 2) && t >= s.restUntil && s.fadeAt < 0) {
    s.evadeUntil = t + rand(SANTA.burstMin, SANTA.burstMax);
    s.restUntil = s.evadeUntil + rand(SANTA.restMin, SANTA.restMax);
    s.jinkAt = t;
  }
  const evading = t < s.evadeUntil && s.fadeAt < 0;
  let hd = dm.hypot2(s.wp.x - ac.pos.x, s.wp.z - ac.pos.z);
  // Hediye turu bitti ya da noktaya varıldı
  if (s.orbitUntil >= 0 && t >= s.orbitUntil) {
    s.orbitUntil = -1;
    pickWaypoint(world, ac, s);
    hd = dm.hypot2(s.wp.x - ac.pos.x, s.wp.z - ac.pos.z);
  } else if (s.orbitUntil < 0 && hd < (s.gift ? 1600 : 2500)) {
    if (s.gift) {
      s.orbitUntil = t + rand(SANTA.orbitMin, SANTA.orbitMax);
      s.orbitDir = rnd() < 0.5 ? -1 : 1;
      s.giftAt = t;
      s.paid = 0;
    } else {
      pickWaypoint(world, ac, s);
      hd = dm.hypot2(s.wp.x - ac.pos.x, s.wp.z - ac.pos.z);
    }
  }
  const orbiting = s.orbitUntil >= 0;
  if (orbiting && t >= s.giftAt) {
    s.giftAt = t + rand(5, 9);
    s.gifts++;
    world.events.push({ kind: 'santaGift', pos: ac.pos.clone(), vel: s.vel.clone() });
    payGift(world, s);
  }
  // İstenen yön
  let altGoal = s.cruiseAlt;
  if (s.gift && (orbiting || hd < SANTA.giftFrom)) altGoal = groundLevel(s.wp.x, s.wp.z) + SANTA.giftAgl;
  altGoal = Math.max(altGoal, ground + 1000);
  if (evading) {
    if (t >= s.jinkAt) {
      newJink(ac, s, ground, altGoal);
      s.jinkAt = t + rand(SANTA.jinkMin, SANTA.jinkMax);
    }
    _want.copy(s.jink);
  } else {
    const vz = clamp((altGoal - ac.pos.y) * 0.04, -SANTA.sink, SANTA.climb) / Math.max(ac.speed, 60);
    if (orbiting) {
      // Kasabanın çevresinde daire: teğet yön, yarıçapa doğru düzeltme
      _r.set(ac.pos.x - s.wp.x, 0, ac.pos.z - s.wp.z);
      const d = Math.max(_r.length(), 1);
      _r.divideScalar(d);
      _want.set(_r.z * s.orbitDir, 0, -_r.x * s.orbitDir).addScaledVector(_r, clamp(((SANTA.orbitR - d) / SANTA.orbitR) * 1.5, -1, 1));
    } else _want.set(s.wp.x - ac.pos.x, 0, s.wp.z - ac.pos.z);
    _want.normalize().multiplyScalar(Math.sqrt(1 - vz * vz)).setY(vz);
  }
  // Harita kenarı, yer ve tavan
  if (Math.abs(ac.pos.x) > half || Math.abs(ac.pos.z) > half) {
    _r.set(-ac.pos.x, 0, -ac.pos.z).normalize();
    if (_want.dot(_r) < 0.3) _want.addScaledVector(_r, 1.2).normalize();
  }
  if (ac.pos.y < ground + 700 && _want.y < 0.35) _want.setY(0.35).normalize();
  if (ac.pos.y > 10500 && _want.y > -0.1) _want.setY(-0.1).normalize();
  // Hız
  const vGoal = (orbiting || (s.gift && hd < 8000) ? SANTA.gift : SANTA.cruise) + (evading ? SANTA.dash : 0);
  ac.speed += clamp(vGoal - ac.speed, -14 * dt, 14 * dt);
  // Dönüş: burun istenen yöne en çok ω·dt döner (koordineli dönüş, n G)
  const n = evading ? SANTA.nEvade : SANTA.nCruise;
  const omega = (G * Math.sqrt(n * n - 1)) / Math.max(ac.speed, 60);
  const ang = dm.acos(clamp(ac.fwd.dot(_want), -1, 1));
  if (ang > 1e-5) {
    _q.setFromUnitVectors(ac.fwd, _want);
    dm.quatSlerp(_qi.identity(), _q, Math.min(1, (omega * dt) / ang));
    ac.fwd.applyQuaternion(_qi).normalize();
  }
  // Konum ve ivme
  _acc.copy(ac.fwd).multiplyScalar(ac.speed).sub(s.vel).divideScalar(Math.max(dt, 1e-4));
  s.vel.copy(ac.fwd).multiplyScalar(ac.speed);
  ac.pos.addScaledVector(s.vel, dt);
  // Üst yön kaldırma kuvvetinden (ivme + yerçekimi): dönüşte kızak dönüşün içine yatar
  _upT.copy(_acc).addScaledVector(UP, G);
  ac.n = _upT.length() / G;
  _upT.addScaledVector(ac.fwd, -_upT.dot(ac.fwd));
  if (_upT.lengthSq() > 1) s.up.lerp(_upT.normalize(), Math.min(1, dt * 5));
  s.up.addScaledVector(ac.fwd, -s.up.dot(ac.fwd)).normalize();
  orient(ac, s.up);
}

/** İsabet (world.hitAircraft): yalnız uçağın mermisi işler; büyü dayanıklılığı biterse kızak düşer. */
export function santaHit(world: World, ac: Aircraft, amount: number, attacker: Aircraft | null, team: number): void {
  const s = ac.santa!;
  if (!attacker || s.fadeAt >= 0 || ac.status !== 'flying') return;
  ac.hp -= amount;
  ac.lastHitTime = world.time;
  ac.lastHitFrom = attacker.id;
  ac.lastHitTeam = team;
  if (world.time - s.sparkAt > 0.2) {
    s.sparkAt = world.time;
    world.events.push({ kind: 'santaHit', pos: ac.pos.clone() });
  }
  if (ac.hp > 0) return;
  ac.status = 'dead';
  world.events.push({ kind: 'santaDown', pos: ac.pos.clone(), vel: s.vel.clone() });
  world.santa.down = { team, callsign: attacker.callsign, time: world.time };
  world.log(
    L(`${attacker.callsign} Noel Baba'nın kızağını düşürdü! Hediyeler gökten yağıyor`, `${attacker.callsign} brought down Santa's sleigh! Presents are raining from the sky`),
    null, 'kill',
  );
}
