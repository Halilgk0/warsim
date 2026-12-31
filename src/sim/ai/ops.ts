// Pist operasyonları: kalkış koşusu, ilk tırmanış, bekleme paterni, yaklaşma, son yaklaşma (süzülüş yolu),
// düzleştirme (flare), teker koyma ve iniş koşusu. Pas geçme (go-around) dahil.
// Pist iki yönlüdür: üs, arazi taramasıyla en temiz yaklaşma koridorunu seçer (Airbase.approach).
// Her iniş denemesinin kendi tarzı var (LandingStyle): uçaklar aynı rotayı aynı hızla izlemez, aynı noktada durmaz.
// Gövdenin burun açısı (stepTilt, 2026-12-26): simülasyonda hız hep burun yönündedir; kalkışta burnun yavaşça kalkması, pistten yumuşak
// ayrılış, burnu yukarıda yaklaşma, düzleştirme ve teker koyduktan sonra burnun inmesi ayrı bir açıyla (ac.tiltDeg) gösterilir.

import { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import type { Brain } from './brain';
import type { World } from '../world';
import { speedHoldGrad, type FlyCommand } from '../aircraft/pilot';
import { approachSpeed, availableG, climbGradient, gearHeight, groundAngle, liftoffAngle, rotateSpeed, stallSpeed, stepGround, stepTaxi, wheelsOffAngle } from '../aircraft/flightModel';
import { RUNWAY_HALF, TOUCHDOWN_IN, type Airbase } from '../structures/airbase';
import { toGo, type TaxiRun } from '../structures/taxi';
import { groundLevel } from '../terrain';
import { DEG, clamp, mulberry32, smoothstep } from '../../core/math';
import { headingWithAlt, orbitDir, routeTo } from './nav';
import { L } from '../../i18n';
import * as dm from '../dmath';

export type OpsMode = 'none' | 'taxi' | 'takeoff' | 'climbout' | 'landing';
export type LandingStage = 'hold' | 'toIaf' | 'final' | 'flare' | 'rollout' | 'missed';

/** Bir iniş denemesinin tarzı: pilotların aynı işi biraz farklı yapması. */
export interface LandingStyle {
  /** Son yaklaşma uzunluğu çarpanı (yalnız kısalır: koridor bu uzunluk için tarandı). */
  finalK: number;
  /** Süzülüş açısı çarpanı. */
  glideK: number;
  /** Eksene giriş noktasının yanal kayması (m). */
  lane: number;
  /** Teker koyma noktası: pist boyunca ve yana kayma (m). */
  tdShift: number;
  tdLat: number;
  /** Yaklaşma hızı çarpanı. */
  speedK: number;
  /** Düzleştirme yüksekliği (m) ve bu sıradaki alçalma. */
  flareH: number;
  flareSink: number;
  /** Bekleme: yarıçap, merkez kayması, irtifa kayması, hız çarpanı. */
  holdR: number;
  holdDx: number;
  holdDz: number;
  holdAlt: number;
  holdSpeedK: number;
  /** İniş koşusu: frenin başladığı hız (m/s), fren dozu (0–1), ufak yalpa (rad) ve evresi. */
  brakeAt: number;
  brakeDuty: number;
  /** Pist bitmeden durmak için tam fren başladı (bırakılmaz). */
  hardBrake: boolean;
  weave: number;
  weaveW: number;
  phase: number;
  /** Pas geçme: yana dönüş yüksekliği ve eksenden uzaklık (m). */
  missAgl: number;
  missDist: number;
  /** Pas geçmede dönüş başladı (düz tırmanışa geri dönülmez; yalnız 60 m altında kanatlar düzelir). */
  missTurn: boolean;
  /** Pas geçmede flaplar toplandı (yeniden açılmaz). */
  missFlapsUp: boolean;
  /** İlk yaklaşma noktasına piste ters yönden geldi: eksene koşut dışa uçuyor (yanı: 1 ya da −1; 0 değil). */
  outbound: number;
  /** Uzun son yaklaşma (Airbase.farFinal): 0 eksenin gerisine uçuyor, 1 eksene dönüyor. */
  farLeg: number;
  /** Teker koyduktan sonra burnu havada tutma süresi (sn) ve kuyruk tekerleklide üç nokta inişi (yoksa ana tekerlere). */
  noseHold: number;
  threePoint: boolean;
}

/** Kalkışın tarzı: tekerler kesilirken burnun açısı ve ilk tırmanıştaki açısı (derece); burnun pistte kalkma süresi (sn). */
export interface TakeoffStyle {
  angle: number;
  climb: number;
  time: number;
}

/** Burnun ortalama kalkış hızı (derece/sn; hafif, orta, ağır uçak) ve en kısa süre (sn). */
const NOSE_RATE = [2.5, 2.2, 1.9];
const NOSE_MIN_S = 2;
/** Burun ilk tırmanıştaki açısına bu yüksekliğe (m) dek kalkar: tekerler pistteyken kuyruk ve egzoz betona yaklaşmasın. */
const NOSE_UP_BY = 4;
/** Kuyruğu kalkmış koşuda gövde açısı (derece). */
const TAIL_UP = 1.4;

function takeoffStyle(ac: Aircraft, ops: OpsState): TakeoffStyle {
  if (ops.takeoff) return ops.takeoff;
  const r = mulberry32((ac.id * 2654435761 + 777) >>> 0);
  const s = ac.spec;
  const k = 0.94 + 0.12 * r();
  const angle = wheelsOffAngle(s) * k;
  const rate = NOSE_RATE[ac.mass < 9000 ? 0 : ac.mass < 22000 ? 1 : 2];
  const time = Math.max((angle - (s.tailDragger ? TAIL_UP : 0)) / rate, NOSE_MIN_S) * (0.88 + 0.3 * r());
  return (ops.takeoff = { angle, climb: liftoffAngle(s) * k, time });
}

/** Uçak kimliği ve deneme sayısından: kayıt kipinde tekrarlanabilir, ortak rastgele akışı bozmaz. */
function newStyle(ac: Aircraft, attempt: number): LandingStyle {
  const r = mulberry32((ac.id * 2654435761 + attempt * 40503 + 12345) >>> 0);
  const between = (a: number, b: number) => a + (b - a) * r();
  const side = () => (r() < 0.5 ? -1 : 1);
  return {
    finalK: between(0.68, 1),
    glideK: between(0.94, 1.1),
    lane: side() * between(30, 240),
    tdShift: between(-110, 260),
    tdLat: between(-9, 9),
    speedK: between(1, 1.1),
    flareH: between(10, 22),
    flareSink: between(0.02, 0.05),
    holdR: between(1400, 2300),
    holdDx: between(-450, 450),
    holdDz: between(-450, 450),
    holdAlt: between(-35, 35),
    holdSpeedK: between(0.72, 0.88),
    brakeAt: between(26, 60),
    brakeDuty: between(0.45, 1),
    hardBrake: false,
    weave: between(0.002, 0.01),
    weaveW: between(0.35, 0.8),
    phase: between(0, 6.28),
    missAgl: between(130, 260),
    missDist: between(1500, 2600),
    missTurn: false,
    missFlapsUp: false,
    outbound: 0,
    farLeg: 0,
    noseHold: between(0.5, 2.6),
    threePoint: r() < 0.55 && ac.spec.engines === 1,
  };
}

function styleOf(ac: Aircraft, ops: OpsState): LandingStyle {
  return (ops.style ??= newStyle(ac, ops.goArounds));
}

export interface OpsState {
  mode: OpsMode;
  baseId: number;
  stage: LandingStage;
  /** 0 = iniş izni, >0 = bekleme sırası. */
  queue: number;
  requestTimer: number;
  goArounds: number;
  /** Bu inişte ilk yaklaşma noktasının çevresinde (IAF_NEAR) geçen toplam süre (sn). */
  iafTime: number;
  /** Bu denemenin tarzı (ilk kullanımda seçilir). */
  style: LandingStyle | null;
  /** Kalkış: tarz (ilk kullanımda seçilir), burnun kalkışındaki ilerleme (0 başlamadı … 1 bitti) ve tekerlerin kesildiği kot (m). */
  takeoff: TakeoffStyle | null;
  rot: number;
  liftY: number;
  /** Tekerin değdiği an (dünya saati). */
  downAt: number;
  /** Uçuş yolunun önceki adımdaki eğimi (derece): düzleştirmede yol ile gövde birlikte dönmesin (stepTilt). */
  pathWas: number;
  /** Taksi yolu (yalnız kalkıştan önce; structures/taxi.ts). */
  taxi: TaxiRun | null;
}

export function newOps(): OpsState {
  return { mode: 'none', baseId: -1, stage: 'hold', queue: 99, requestTimer: 0, goArounds: 0, iafTime: 0, style: null, takeoff: null, rot: 0, liftY: 0, downAt: -1e9, pathWas: 0, taxi: null };
}

const _t = new Vector3();
const _iaf = new Vector3();
const _carrot = new Vector3();
const _hold = new Vector3();
/** Yaklaşma noktasının bu kadar yakınında (m) bu süreden (sn) uzun kalan uçak takılmış sayılır (ölçüm tools/sim/inis_yer). */
const IAF_NEAR = 4000;
const IAF_STUCK_S = 120;
/** Frenle yavaşlama (m/s²), durma mesafesi denetimi için. */
const BRAKE_DECEL = 3.5;

/** Piste girerken motor yarı güce çıkar (geç hızlanan jet koşunun başında beklemesin): kalan yol bundan azken (m). */
const RUN_UP = 45;

/** Taksi: park yerinden pist başına (structures/taxi.ts). Yolun sonunda durmadan kalkış koşusuna geçer. */
function taxiUpdate(ac: Aircraft, brain: Brain, world: World, dt: number): void {
  const ops = brain.ops;
  const run = ops.taxi;
  const base = world.airbaseById(ops.baseId);
  if (!run || !base) return;
  const c = ac.controls;
  const t = world.time;
  const want = base.taxiSpeedOf(run, world);
  c.brake = want < ac.speed - 0.15 || (want === 0 && ac.speed < 0.2);
  c.throttle = run.cleared && toGo(run) < RUN_UP ? 0.5 : want === 0 ? 0.1 : want > ac.speed + 0.3 ? 0.34 : 0.18;
  c.afterburner = false;
  stepTaxi(ac, dt, want);
  run.v = ac.speed;
  run.s = Math.min(run.len, run.s + ac.speed * dt);
  const was = ac.groundHeading;
  ac.groundHeading = base.placeTaxi(run, ac.pos);
  let turn = ac.groundHeading - was;
  if (turn > Math.PI) turn -= 2 * Math.PI;
  else if (turn < -Math.PI) turn += 2 * Math.PI;
  run.yaw = turn / dt;
  ac.pos.y = groundLevel(ac.pos.x, ac.pos.z) + gearHeight(ac.spec);
  ac.setAttitude(ac.groundHeading / DEG, 0);
  brain.status = t < run.startAt ? L('Motor çalıştırıyor', 'Starting engines')
    : ac.speed < 0.3 ? (toGo(run) < run.hold + 5 ? L('Pist başında sırasını bekliyor', 'Holding short of the runway') : L('Takside sırasını bekliyor', 'Waiting in the taxi queue'))
      : `${L('Taksi yapıyor', 'Taxiing')}: ${Math.round(ac.speed * 3.6)} km/${L('sa', 'h')}`;
  if (run.s >= run.len) {
    ac.groundHeading = base.endTaxi(run, ac.spec.engines > 1, t);
    ops.taxi = null;
    brain.beginTakeoff(base);
  }
}

/** Yerdeki uçak: taksi, kalkış koşusu ya da iniş sonrası frenleme. */
export function groundUpdate(ac: Aircraft, brain: Brain, world: World, dt: number): void {
  const ops = brain.ops;
  const c = ac.controls;
  if (ops.mode === 'taxi') {
    taxiUpdate(ac, brain, world, dt);
    return;
  }
  if (ops.mode === 'takeoff') {
    c.throttle = 1;
    c.brake = false;
    // Art yakıcılı jet yüklü kalkışı alevle yapar (F-100 ve F8U'nun olağan kalkışı)
    c.afterburner = true;
    const vr = rotateSpeed(ac);
    const acc = stepGround(ac, dt);
    // Pilot burnu, tekerler kesileceği hıza birkaç saniye kala yavaşça kaldırmaya başlar: o hıza gelince burun kalkmış olur
    const st = takeoffStyle(ac, ops);
    // Pist yetmiyorsa (yüklü B-29, Lancaster, Ar 234 B, B-66B pistin sonunu geçip 100–440 m tarlada koşuyordu) uçak pist biterken kalkış
    // flabıyla ayrılır: temiz tutunma hızının 1,15 katı yerine en az 1,03 katında. Pisti yeten uçakta hiçbir şey değişmez
    const base = world.airbaseById(ops.baseId);
    const way = base && dm.sin(ac.groundHeading) * base.dirX - dm.cos(ac.groundHeading) * base.dirZ < 0 ? -1 : 1;
    const left = base ? RUNWAY_HALF - 40 - base.toRunway(ac.pos.x, ac.pos.z).u * way : Infinity;
    const early = vr * SHORT_FIELD;
    if (ops.rot > 0 || ac.speed >= vr - Math.max(acc, 0) * st.time * 0.92 || (left < ac.speed * st.time && ac.speed > early * 0.9)) {
      ops.rot = Math.min(1, ops.rot + dt / st.time);
    }
    brain.status = `${L('Kalkış koşusu', 'Takeoff roll')}: ${Math.round(ac.speed * 3.6)} km/${L('sa', 'h')}`;
    if (ac.speed >= vr || (left <= 0 && ac.speed >= early)) {
      // Tekerler kesilir: yol hâlâ yatay, tırmanış birkaç saniyede kendiliğinden artar (climbout)
      ac.onGround = false;
      ac.n = 1;
      ops.liftY = ac.pos.y;
      ops.mode = 'climbout';
      brain.status = L('Kalkış: ilk tırmanış', 'Takeoff: initial climb');
    }
    return;
  }
  // İniş koşusu: kimi pilot erken ve sert, kimi geç ve hafif frenler; pist bitecekse tam fren
  const st = styleOf(ac, ops);
  const rb = world.airbaseById(ops.baseId);
  c.throttle = 0;
  c.afterburner = false;
  c.brake = ac.speed < st.brakeAt && ((world.time * 0.8 + st.phase) % 1) < st.brakeDuty;
  if (rb) {
    const left = 2 * RUNWAY_HALF - TOUCHDOWN_IN - rb.alongApproach(ac.pos.x, ac.pos.z) - 80;
    if ((ac.speed * ac.speed) / (2 * BRAKE_DECEL) > left * 0.8) st.hardBrake = true;
    if (st.hardBrake) c.brake = true;
    // Burun tam eksende kalmaz, hızla azalan ufak bir yalpa; eksenden fazla kaçarsa düzeltir
    rb.touchdownPoint(_t);
    const pl = rb.approach();
    const lx = rb.dirX * pl.sign;
    const lz = rb.dirZ * pl.sign;
    const cross = -(ac.pos.x - _t.x) * lz + (ac.pos.z - _t.z) * lx;
    const fix = Math.abs(cross) > 16 ? -clamp(cross / 400, -0.04, 0.04) : 0;
    const want = rb.landingHeading() + fix + st.weave * dm.sin(world.time * st.weaveW + st.phase) * clamp(ac.speed / 30, 0, 1);
    // Teker koyduğu yönden pist yönüne bir saniyede döner (bir anda değil)
    let d = want - ac.groundHeading;
    while (d > Math.PI) d -= 2 * Math.PI;
    while (d < -Math.PI) d += 2 * Math.PI;
    ac.groundHeading += d * Math.min(1, dt * 3);
  }
  stepGround(ac, dt);
  brain.status = `${L('İniş koşusu', 'Landing roll')}: ${Math.round(ac.speed * 3.6)} km/${L('sa', 'h')}`;
  if (ac.speed < 2.5) {
    const base = world.airbaseById(ops.baseId);
    if (base) world.recover(ac, base);
    else world.destroyQuietly(ac);
  }
}

/** Pisti yetmeyen uçağın ayrılma hızı, olağan ayrılma hızına oranı (1,15 × 0,9 = 1,03 tutunma hızı). */
const SHORT_FIELD = 0.9;

/** Tekerler kesildiği andaki tırmanış eğimi ve eğimin kazanılan yükseklikle artış hızı (1/sn). */
const LIFT_GRAD = 0.018;
const LIFT_RATE = 0.36;

export function climbout(ac: Aircraft, brain: Brain, cmd: FlyCommand): void {
  const h = ac.groundHeading;
  // Hız için burun (2026-12-14): sabit %20 eğim yerine hızı koruyan eğim (pilot.ts speedHoldGrad), en çok %20; yavaşken de
  // sürdürülebilen eğimin üçte biriyle tırmanır (takım toplanır, yerden uzaklaşır). Hafif avcı eskisi gibi %20 ile çıkar, yüklü
  // bombardıman ve jet önce hızlanır. Eskiden yüklü bombardıman tutunma hızına düşüp alçakta asılı kalıyor, yere iniyordu.
  const grad = climbGradient(ac);
  // Pistten yumuşak ayrılış (2026-12-26, kullanıcı: "sanki piste vakumlanmışlar, birden açı değiştirip kalkıyorlar"): tekerler kesilince
  // yol yatay, eğim kazanılan yükseklikle artar (her saniye ~%40; %20'ye ~7 sn'de). Eskiden burun bir adımda 7° atlıyor, uçak 0,6 m
  // sıçrıyor, arazi koruması da (minAlt 40) azami G ile çekiyordu. Koruma payı da yükseklikle büyür: önünde yükselen arazi varsa çalışır.
  const up = Math.max(ac.pos.y - brain.ops.liftY, 0);
  const ease = LIFT_GRAD + (up * LIFT_RATE) / Math.max(ac.speed, 30);
  // Kalkış flabı (yalnız AircraftSpec.takeoffCl verilen uçak): temiz kanadın taşıyacağı hıza gelince toplanır
  cmd.flaps = !!ac.spec.takeoffCl && ac.speed < stallSpeed(ac) * 1.15;
  cmd.dir.set(dm.sin(h), Math.min(clamp(speedHoldGrad(ac, cmd.flaps), Math.max(grad, 0) / 3, 0.2), ease), -dm.cos(h));
  cmd.throttle = 1;
  cmd.speed = null;
  cmd.maxG = up < 25 ? 1.3 : up < 90 ? 1.6 : 2;
  cmd.minAlt = Math.min(up * 1.2, 40);
  cmd.afterburner = true;
  brain.status = L('Kalkış: ilk tırmanış', 'Takeoff: initial climb');
  const agl = ac.pos.y - groundLevel(ac.pos.x, ac.pos.z);
  if (agl > 220) brain.ops.mode = 'none';
}

/** İniş: bekleme → yaklaşma → son yaklaşma → düzleştirme. Teker koyma world içinde algılanır. */
export function landing(ac: Aircraft, brain: Brain, world: World, dt: number, cmd: FlyCommand): void {
  cmd.circuit = true;
  const ops = brain.ops;
  const base = world.airbaseById(ops.baseId);
  if (!base || !base.usable) {
    const alt = world.nearestAirbase(ac.team, ac.pos, (b) => b.usable);
    if (alt && alt !== base) {
      base?.cancelLanding(ac.id);
      brain.beginLanding(alt);
      world.log(L(`${ac.callsign}: üs kullanılamıyor, ${alt.s.name} üssüne yöneliyor`, `${ac.callsign}: base unusable, diverting to ${alt.s.name}`), ac.team, 'ops');
      return;
    }
    if (!base) {
      ops.mode = 'none';
      return;
    }
  }
  // Pas geçen uçak sırasını bırakmıştır: turu bitene kadar yeniden istemez, arkadakiler inmeye devam eder
  if (ops.stage !== 'missed') {
    ops.requestTimer -= dt;
    if (ops.requestTimer <= 0) {
      ops.requestTimer = 1;
      ops.queue = base.requestLanding(ac.id);
    }
  }
  const s = ac.spec;
  const st = styleOf(ac, ops);
  const plan = base.approach();
  const dx = base.dirX * plan.sign;
  const dz = base.dirZ * plan.sign;
  base.touchdownPoint(_t);
  _t.x += dx * st.tdShift - dz * st.tdLat;
  _t.z += dz * st.tdShift + dx * st.tdLat;
  const rx = ac.pos.x - _t.x;
  const rz = ac.pos.z - _t.z;
  /** Teker koyma noktasına göre pist ekseni boyunca konum (yaklaşmada negatif). */
  const along = rx * dx + rz * dz;
  const cross = -rx * dz + rz * dx;
  const vBase = approachSpeed(ac);
  const vApp = vBase * st.speedK;
  // Kanadı çok küçük jet (F-104A: 340 kg/m²) ~360 km/sa ile yaklaşır; dönüşleri geniştir
  const hot = s.wideTurn;
  const rwyY = _t.y + gearHeight(s);
  // Arazi payı azsa sığ süzülüş yok
  const glide = plan.glideTan * (plan.margin < 40 ? Math.max(st.glideK, 1) : st.glideK);
  // Motoru duran uçak (tek motorlu çift motorlu bombardıman) tırmanamaz, flapla irtifa tutamaz: paternde tırmanmaz, ilk yaklaşma noktası
  // bulunduğu irtifadan süzülüş yoluna girecek kadar yakına alınır, flaplar son yaklaşmada açılır. Eskiden He 111 ve Ju 88 her denemede
  // yaklaşmada yere iniyordu.
  const weak = ac.damage.engines.some((e) => e >= 0.7);
  const finalLen = weak ? clamp((ac.pos.y - rwyY) / glide, 1500, plan.finalDist * st.finalK) : plan.finalDist * st.finalK;

  const iafAlt = rwyY + finalLen * glide;
  // İniş izni çıksa da önce bekleme paterninde uygun irtifaya alçalınır, alçaktaysa tırmanılır: flap ve takım açıkken ağır uçak
  // ilk yaklaşma noktasına tırmanamıyordu (pas geçen B-17 arazi yüzünden 700 m'deki noktanın 500 m altında inişsiz dönüp durdu)
  // Yamaçların arasındaki üste (Airbase.farFinal) uçak uzaktan düz gelir, bekleme çemberi de o yolun başındaki yüksekliğe çıkar: yamaç
  // ilk yaklaşma noktasından yüksekse baştan, değilse noktanın çevresinden çıkamayan ilk uçaktan sonra
  // Küçük kanatlı jet (F-104A) yakın paternden sorunsuz iner, uzaktaki dönüşte yüksekliğini tutamayıp yamaca giriyordu: ancak kendisi
  // noktaya giremezse uzaktan gelir, öteki uçakların öğrendiğine uymaz
  const farL = weak || !(ops.iafTime > IAF_STUCK_S || (!hot && (base.longFinal || base.hillOver() > 0))) ? 0 : base.farFinal();
  if (farL > 0) base.longFinal = true;
  const entryAlt = farL > 0 ? rwyY + farL * plan.glideTan : iafAlt;
  /** Bekleme katları da bu kadar yükselir: jetin geniş dairesi alçak katta platoya değiyordu. */
  const lift = farL > 0 ? Math.max(0, entryAlt + 20 - base.holdAltitude(0)) : 0;
  if (ops.stage === 'hold' && ops.queue === 0 && ac.pos.y < base.holdAltitude(0) + lift + 350 && (weak || ac.pos.y > entryAlt - 60)) ops.stage = 'toIaf';
  if (ops.stage === 'toIaf' && !weak && ac.pos.y < entryAlt - 200 && !(farL > 0 && st.farLeg)) ops.stage = 'hold';
  if (ops.stage !== 'hold' && ops.stage !== 'missed' && ops.queue > 0) {
    // Sırasını yaklaşmada kaybeden uçak alçaktan doğrudan bekleme paternine atılmaz, pas geçer
    if (ops.stage === 'final' || ops.stage === 'flare') goAround(ac, brain, world, L('iniş izni düştü', 'clearance lost'));
    else ops.stage = 'hold';
  }
  // Yaklaşmada flap ve iniş takımı açık. Pas geçerken flapsız tutunma hızının üstüne çıkınca toplanır ve bir daha açılmaz: tam
  // flapın sürüklemesiyle ağır uçak ne hızlanır ne tırmanır (hız eşiğin altına inince flaplar yeniden açılıyordu, Lancaster ve He 111
  // tam gazda hız kaybederek yere iniyordu)
  if (ops.stage === 'missed' && ac.speed > stallSpeed(ac) * 1.15) st.missFlapsUp = true;
  cmd.flaps = ops.stage !== 'hold' && !(ops.stage === 'missed' && st.missFlapsUp) && !(weak && ops.stage === 'toIaf');

  switch (ops.stage) {
    case 'hold': {
      base.holdCenter(_hold);
      _hold.x += st.holdDx;
      _hold.z += st.holdDz;
      // İniş izni çıkınca (sıra 0) ilk yaklaşma noktasının üstünde dönülür: oradan alçalarak yaklaşmaya girilir
      cmd.speed = s.cruiseSpeed * st.holdSpeedK;
      // Çember uçağın hızında 2,2 g ile uçulabilir olmalı: yarıçap v²/(g·√(n²−1)) en az; jet bekleme hızında pervanelinin 1,4–2,3 km'lik
      // çemberini tutamayıp alçalmak yerine tırmanıyordu (Canberra, yüksekten dönüşte)
      const holdR = Math.max(st.holdR, (cmd.speed * cmd.speed) / (9.81 * Math.sqrt(2.2 * 2.2 - 1)) * 1.5);
      orbitDir(cmd.dir, ac, _hold, holdR, Math.max(base.holdAltitude(ops.queue - 1) + lift + st.holdAlt, ops.queue === 0 ? entryAlt + 20 : -Infinity));
      cmd.maxG = 2.2;
      brain.status = `${L('Bekleme paterni: iniş sırası', 'Holding pattern: landing order')} ${ops.queue}`;
      break;
    }
    case 'toIaf': {
      if (dm.hypot2(along + finalLen, cross) < IAF_NEAR) ops.iafTime += dt;
      if (farL > 0) {
        longApproach(ac, ops, st, cmd, farL, along, cross, dx, dz, rwyY, plan.glideTan, vApp);
        break;
      }
      // Eksene herkes aynı noktadan girmez; kısa son yaklaşmada kayma az (eksene oturacak yer kalsın)
      const lane = st.lane * clamp((finalLen - 1500) / 3000, 0, 1);
      _iaf.set(_t.x - dx * finalLen - dz * lane, iafAlt, _t.z - dz * finalLen + dx * lane);
      cmd.dir.subVectors(_iaf, ac.pos);
      // Yüksekteyse alçal ama IAF'a varmadan tırmanma
      if (ac.pos.y > iafAlt + 50) cmd.dir.y = Math.min(cmd.dir.y, -dm.hypot2(cmd.dir.x, cmd.dir.z) * 0.12);
      cmd.speed = vApp * 1.25;
      cmd.maxG = 2.5;
      cmd.pushTheta = 1.2;
      // Hızlıysa erkenden yavaşla: gaz kapalı, flaplar açık; çok hızlıysa alçalmayı da kes, pike freni ve yan kayış
      if (ac.speed > cmd.speed * 1.05) cmd.throttle = 0;
      if (ac.speed > vApp * 1.5) {
        cmd.dir.y = Math.max(cmd.dir.y, 0);
        cmd.diveBrake = true;
        cmd.sideslip = true;
      }
      const facing = ac.fwd.x * dx + ac.fwd.z * dz;
      const aligned = facing > 0.92;
      const dIaf = dm.hypot2(_iaf.x - ac.pos.x, _iaf.z - ac.pos.z);
      brain.status = L(`Yaklaşma: ilk yaklaşma noktasına ${(dIaf / 1000).toFixed(1)} km`, `Approach: ${(dIaf / 1000).toFixed(1)} km to the initial approach fix`);
      const onLine = aligned && along < -1800 && along > -finalLen - 2500 && Math.abs(cross) < 300;
      // Son yaklaşmaya yüksekte ya da hızlı girilmez: yetişmek için pike yapmak temiz uçağı hızlandırır, inemez
      const altOk = Math.abs(ac.pos.y - iafAlt) < 110;
      const slowOk = ac.speed < vApp * 1.4;
      // Yatışı sınırlı hızlı uçak (jet bombardıman) noktaya piste ters yönden varırsa kalan yola dönüşünü sığdıramayıp pas geçiyordu
      // (B-66B'nin inişlerinin onda biri; Tu-14, Il-28, Ar 234 C daha seyrek): önce eksene koşut dışa uçar, dönüp noktaya önünden gelir
      const turnR = (ac.speed * ac.speed) / 14;
      const far = finalLen + 600 + 2.2 * turnR;
      if (st.outbound && along < -far + 400) st.outbound = 0;
      const wide = (hot || s.nMax <= 4) && !weak && finalLen - 1200 < 7.4 * turnR;
      if (st.outbound) {
        const lat = st.outbound * (lane + turnR * 1.2);
        _hold.set(_t.x - dx * far - dz * lat, iafAlt, _t.z - dz * far + dx * lat);
        cmd.dir.subVectors(_hold, ac.pos);
        brain.status = L('Yaklaşma: dışa uçuyor, dönüp eksene girecek', 'Approach: flying outbound, will turn back onto the centreline');
      } else if (dIaf < 1000 && wide && facing < -0.2 && altOk && slowOk) st.outbound = cross < 0 ? -1 : 1;
      else if ((dIaf < 1000 || onLine) && altOk && slowOk) ops.stage = 'final';
      else if (dIaf < 2500 && !(altOk && slowOk)) {
        // İlk yaklaşma noktasının gerisinde helezonla irtifa ve hız ayarla
        _hold.set(_iaf.x - dx * 2500, iafAlt, _iaf.z - dz * 2500);
        orbitDir(cmd.dir, ac, _hold, 1500, iafAlt);
        brain.status = `${L('Yaklaşma: irtifa ayarlıyor', 'Approach: adjusting altitude')} (${Math.round(ac.pos.y - rwyY)} m)`;
      }
      break;
    }
    case 'final': {
      // Öndeki uçak: fazla yaklaştıysa yavaşla, pist hâlâ doluysa pas geç
      const gap = gapAhead(ac, base, world);
      const carrotA = Math.min(along + 1300, 300);
      _carrot.set(_t.x + dx * carrotA, rwyY + Math.max(0, -carrotA) * glide, _t.z + dz * carrotA);
      // Koridorda tepe varsa hedef noktası arazinin altına inmesin
      if (carrotA < -800) _carrot.y = Math.max(_carrot.y, groundLevel(_carrot.x, _carrot.z) + 70);
      cmd.dir.subVectors(_carrot, ac.pos);
      // Uzak kısımda hızlı, son 2,5 km'de yaklaşma hızına yavaşla
      cmd.speed = along < -2500 ? vApp * 1.25 : vApp;
      if (gap < 1500) cmd.speed = Math.min(cmd.speed, vBase * 1.02);
      cmd.maxG = 2;
      cmd.allowPush = true;
      cmd.pushTheta = 1.2;
      cmd.terrainAvoid = along < -1100;
      cmd.minAlt = 30;
      const hgt = ac.pos.y - rwyY;
      const gpErr = hgt - Math.max(0, -along) * glide;
      // Süzülüş yolunun çok üstündeyse yavaşla (hız tutma gazı keser)
      if (gpErr > 40) cmd.speed = Math.min(cmd.speed, vApp * 0.95);
      brain.status = `${L('Son yaklaşma', 'Final approach')}: ${Math.round(-along)} m, ${Math.round(hgt)} m`;
      const offCourse = along > -1200 && Math.abs(cross) > 110;
      // Hız fazlaysa önce onu at: gaz kapalı, yan kayış, süzülüş yolundan dik inilmez (hız alır)
      if (ac.speed > cmd.speed * 1.04) cmd.throttle = 0;
      if (ac.speed > vApp * 1.1) {
        cmd.sideslip = true;
        cmd.dir.y = Math.max(cmd.dir.y, -dm.hypot2(cmd.dir.x, cmd.dir.z) * glide);
      }
      if (ac.speed > vApp * 1.25) cmd.diveBrake = true;
      // Pas geçme kararı son düzlükte; her denemede biraz daha hoşgörülü, sonsuza dek dönülmez
      const tooHigh = (along > -700 && gpErr > 60 + 25 * ops.goArounds) || gpErr > 260;
      const tooFast = along > -700 && ac.speed > vBase * Math.min(1.6 + 0.05 * ops.goArounds, 1.8);
      const blocked = along > -500 && gap < 450;
      if (offCourse || tooHigh || tooFast || blocked || along > RUNWAY_HALF) {
        goAround(ac, brain, world, blocked ? L('pist dolu', 'runway busy') : offCourse ? L('eksenden saptı', 'off the centreline') : tooFast ? L('çok hızlı', 'too fast') : L('yüksek kaldı', 'too high'));
        break;
      }
      if (hgt < st.flareH && along > -450) ops.stage = 'flare';
      break;
    }
    case 'flare': {
      // Gazı kapalı süzülürken tutunma hızına yaklaşan uçak burnunu biraz indirir, tekeri erken koyar: kanat yükü düşük, yavaş
      // uçak (Ki-43-I, tutunma ~100 km/sa) sığ alçalmayla pistin üstünde hızını yitirip düşüyordu (32 inişte 6 kaza, 2026-12-06)
      const vs = stallSpeed(ac, true);
      const slow = clamp((vs * 1.15 - ac.speed) / (vs * 0.1), 0, 1);
      cmd.dir.set(dx, -(st.flareSink + slow * 0.06), dz);
      cmd.throttle = 0;
      cmd.speed = null;
      cmd.maxG = 1.6;
      cmd.terrainAvoid = false;
      cmd.pushTheta = 1.2;
      brain.status = L('Düzleştirme', 'Flare');
      if (along > RUNWAY_HALF * 1.3 || ac.pos.y - rwyY > 40) goAround(ac, brain, world, L('uzun indi', 'landed long'));
      break;
    }
    case 'missed': {
      // Pas geçme: önce düz ve tam gazla tırman, sonra yana dön ve eksenden uzakta geri uç. Yaklaşma hattına karşıdan girmez,
      // arkadan gelenler kendi yaklaşmasına devam eder. Yan, bekleme paterninin olduğu yan.
      cmd.throttle = 1;
      cmd.speed = null;
      cmd.maxG = 2.2;
      const agl = ac.pos.y - rwyY;
      // Önce hız: düz uçarak hızlan, hız varsa tırman. Zayıf tırmanan uçak fazla uzaklaşmadan döner. Dönüş başlayınca
      // düz tırmanışa dönülmez: dönüşte biraz alçalan uçak eşiğin altına inince yeniden düzelip dönüyor, S çiziyordu.
      if (st.missTurn ? agl < 60 : agl < st.missAgl && (along < 3500 || agl < 60)) {
        cmd.dir.set(dx, ac.speed < vBase * 1.15 ? 0.01 : ac.speed < vBase * 1.3 ? 0.05 : 0.11, dz);
        brain.status = L('Pas geçiyor: tırmanış', 'Going around: climbing');
        break;
      }
      st.missTurn = true;
      // Pas geçme dönüşü sığ yatışla ve ona uygun çekişle (alçakta ve yavaşken dik yatış irtifa yer: A-26 70° yatıp 100 m
      // alçalıyordu; yalnız yatış sınırlanınca fazla çekiş uçağı yukarı itip hızını tutunma hızının altına düşürüyordu)
      cmd.maxBank = Math.min(cmd.maxBank, (30 * Math.PI) / 180);
      cmd.maxG = 1.15;
      const hx = -dz * st.missDist - rx - dx * 500;
      const hz = dx * st.missDist - rz - dz * 500;
      const l = dm.hypot2(hx, hz) || 1;
      headingWithAlt(cmd.dir, ac, hx / l, hz / l, Math.max(base.holdAltitude(0), rwyY + 250));
      brain.status = L('Pas geçiyor: pistin yanından dönüyor', 'Going around: flying back beside the runway');
      if (cross > st.missDist * 0.75) {
        ops.stage = 'hold';
        ops.queue = 99;
        ops.requestTimer = 0;
        ops.style = null;
      }
      break;
    }
    case 'rollout':
      break;
  }
  // Tutunma hızına yakın uçak düz uçuşta hızlanamaz (indüklenmiş sürükleme itkiyi aşar): burun hafif iner, hız kazanılır. He 111
  // pas geçtikten sonra bekleme paterninde tam gazla dakikalarca 40 m/s'de (tutunma hızı) kalıp yere iniyordu.
  if ((ops.stage === 'hold' || ops.stage === 'toIaf' || (ops.stage === 'missed' && st.missTurn)) && ac.speed < stallSpeed(ac, cmd.flaps) * 1.2
    && ac.pos.y - groundLevel(ac.pos.x, ac.pos.z) > 60) {
    cmd.dir.y = Math.min(cmd.dir.y, -0.05 * dm.hypot2(cmd.dir.x, cmd.dir.z));
  }
  // Küçük kanatlı jet paternde kaldırma sınırına dayanmaz: 2,5 G isteyip 70° yatınca seviyeyi tutamıyor, her dönüşte 300 m kaybedip
  // yaklaşmayı baştan alıyordu (F-104A 15 dakika inemedi, 2026-12-27)
  if (hot && ops.stage !== 'flare') cmd.maxG = Math.min(cmd.maxG, Math.max(availableG(ac, ac.speed, 1, cmd.flaps) * 0.88, 1.05));
}

/** Aynı piste inen, önümüzdeki en yakın uçağa eksen boyunca uzaklık (m). */
function gapAhead(ac: Aircraft, base: Airbase, world: World): number {
  const me = base.alongApproach(ac.pos.x, ac.pos.z);
  let gap = Infinity;
  for (const id of base.approaching) {
    if (id === ac.id) continue;
    const o = world.aircraftById(id);
    if (!o || (!o.onGround && o.brain.ops.stage !== 'final' && o.brain.ops.stage !== 'flare')) continue;
    const d = base.alongApproach(o.pos.x, o.pos.z) - me;
    if (d > 0 && d < gap) gap = d;
  }
  return gap;
}

/**
 * Uzun son yaklaşma (Airbase.farFinal): uçak süzülüş yolunun len m gerideki yüksekliğinde eksenin gerisine uçar, dönüp eksene oturur, düz
 * giderken süzülüş yolu ona inince son yaklaşmaya geçer. İlk yaklaşma noktasının gerisinde helezonla alçalmaz.
 */
function longApproach(
  ac: Aircraft, ops: OpsState, st: LandingStyle, cmd: FlyCommand, len: number, along: number, cross: number,
  dx: number, dz: number, rwyY: number, glide: number, vApp: number,
): void {
  const alt = rwyY + len * glide;
  const turnR = (ac.speed * ac.speed) / 14;
  const far = len + 700 + 1.6 * turnR;
  const side = (cross < 0 ? -1 : 1) * turnR * 1.2;
  cmd.speed = vApp * 1.25;
  cmd.maxG = 2.5;
  cmd.pushTheta = 1.2;
  const facing = ac.fwd.x * dx + ac.fwd.z * dz;
  const err = ac.pos.y - (rwyY + Math.max(0, -along) * glide);
  // Alçaktaysa flapsız tırmanır: flap açıkken ağır uçak bu yüksekliğe çıkamıyor, yamaca giriyordu (Lancaster)
  if (ac.pos.y < alt - 60 && err < 0 && ac.speed > stallSpeed(ac) * 1.15) {
    cmd.flaps = false;
    cmd.speed = Math.max(cmd.speed, stallSpeed(ac) * 1.45);
  }
  if (!st.farLeg) {
    // Eksenin gerisindeki dönüş noktası; geriden gelen uçak doğrudan eksene döner
    const ax = -far - along;
    const cx = side - cross;
    if (along < -far + 500 || (along < -len && Math.abs(cross) < 700 && facing > 0.5)) st.farLeg = 1;
    routeTo(cmd.dir, ac, dx * ax - dz * cx, dz * ax + dx * cx, alt);
  } else {
    const ahead = clamp(Math.abs(cross) * 1.5, 900, 2500);
    // Süzülüş yolunun altında düz uçar, yol ona inince birlikte alçalır
    const line = Math.min(alt, rwyY + Math.max(0, -along) * glide);
    headingWithAlt(cmd.dir, ac, dx * ahead + dz * cross, dz * ahead - dx * cross, line, 0.0025, 80);
    if (facing > 0.92 && Math.abs(cross) < 300 && ac.speed < vApp * 1.4 && err > -70 && err < 130) ops.stage = 'final';
    // Yüksek, hızlı ya da yolun çok altında kaldı: bir tur daha
    else if (along > -len + 2000 || (along > -len && err < -100)) st.farLeg = 0;
  }
  if (ac.speed > cmd.speed * 1.05) cmd.throttle = 0;
  if (ac.speed > vApp * 1.5) {
    cmd.diveBrake = true;
    cmd.sideslip = true;
  }
  ac.brain.status = L(`Yaklaşma: uzaktan düz geliyor, piste ${(-along / 1000).toFixed(1)} km`, `Approach: long straight-in, ${(-along / 1000).toFixed(1)} km to the runway`);
}

function goAround(ac: Aircraft, brain: Brain, world: World, why: string): void {
  brain.ops.stage = 'missed';
  brain.ops.goArounds++;
  // Sıra bırakılır: arkadaki uçak beklemez, pas geçen en sona döner
  world.airbaseById(brain.ops.baseId)?.cancelLanding(ac.id);
  brain.ops.queue = 99;
  if (brain.ops.goArounds <= 3) world.log(L(`${ac.callsign} pas geçti (${why}), yeniden yaklaşıyor`, `${ac.callsign} went around (${why}), approaching again`), ac.team, 'ops');
}

/**
 * Gövdenin burun açısı (ac.tiltDeg: uçuş yolunun üstünde; yerde pist düzleminin). Yalnız görünüş, uçuşu etkilemez. Kalkışta kuyruk
 * tekerlekli önce kuyruğunu kaldırır, sonra herkes burnunu S eğrisiyle birkaç saniyede kaldırır (kuyruk pistten uzak kalacak kadar);
 * tekerler kesilince burun yükseklikle biraz daha kalkar, yol yükseldikçe fark kapanır, hız arttıkça hücum açısı azalır. İnişte flaplar açıkken burun biraz yukarıda, düzleştirmede kalkar;
 * teker koyunca burun tekerlekli uçak burnunu bir süre tutup indirir, kuyruk tekerlekli kuyruğunu hız düştükçe bırakır.
 */
export function stepTilt(ac: Aircraft, now: number, dt: number): void {
  const ops = ac.brain.ops;
  const s = ac.spec;
  let want = 0;
  /** En hızlı değişim (derece/sn). */
  let rate = 2.6;
  const path = ac.pitchDeg;
  const rise = (path - ops.pathWas) / dt;
  ops.pathWas = path;
  if (ops.mode === 'taxi') {
    want = s.tailDragger ? groundAngle(s) : 0;
  } else if (ops.mode === 'takeoff') {
    const st = takeoffStyle(ac, ops);
    const rest = s.tailDragger ? groundAngle(s) + (TAIL_UP - groundAngle(s)) * smoothstep(0.32, 0.68, ac.speed / stallSpeed(ac)) : 0;
    want = rest + (st.angle - rest) * smoothstep(0, 1, ops.rot);
    rate = 9;
  } else if (ops.mode === 'climbout') {
    const st = takeoffStyle(ac, ops);
    ops.rot = Math.min(1, ops.rot + dt / st.time);
    const a = (st.angle + (st.climb - st.angle) * smoothstep(0, NOSE_UP_BY, ac.pos.y - ops.liftY)) * smoothstep(0, 1, ops.rot);
    // Hücum açısı hızın karesiyle azalır (kaldırma sabit): tekerlerin kesildiği hızın iki katında 0
    const x = ac.speed / rotateSpeed(ac);
    const aoa = a * clamp((1 / (x * x) - 0.25) / 0.75, 0, 1);
    want = Math.max(aoa, a - Math.max(ac.pitchDeg, 0));
    rate = 9;
  } else if (ops.mode === 'landing') {
    const lift = liftoffAngle(s);
    if (ac.onGround) {
      const x = ac.speed / stallSpeed(ac);
      if (s.tailDragger) {
        want = styleOf(ac, ops).threePoint ? groundAngle(s) : Math.max(TAIL_UP, groundAngle(s) * (1 - x / 0.75));
        rate = 4;
      } else if (now - ops.downAt < styleOf(ac, ops).noseHold && x > 0.7) want = ac.tiltDeg;
    } else if (ops.stage === 'flare') {
      const st = styleOf(ac, ops);
      want = s.tailDragger && st.threePoint ? groundAngle(s) * 0.92 : Math.min(lift * 0.92, wheelsOffAngle(s));
      // Süzülüşten düzelirken yolun kendisi de kalkar: görünen burun ikisinin toplamıyla ~4°/sn'yi geçmez
      rate = clamp(4 - rise, 0.3, 3.2);
    } else if (ac.controls.flaps) want = lift * 0.5;
  }
  const d = want - ac.tiltDeg;
  ac.tiltDeg += clamp(d * Math.min(1, dt * 5), -rate * dt, rate * dt);
  if (want === 0 && Math.abs(ac.tiltDeg) < 0.01) ac.tiltDeg = 0;
}

/** Teker koyma uygun mu (world, zemin temasında çağırır). */
export function canTouchDown(ac: Aircraft, brain: Brain, world: World): boolean {
  const ops = brain.ops;
  if (ops.mode !== 'landing' || (ops.stage !== 'flare' && ops.stage !== 'final')) return false;
  const base = world.airbaseById(ops.baseId);
  if (!base || !base.onRunway(ac.pos.x, ac.pos.z)) return false;
  const runwayAligned = Math.abs(ac.fwd.x * base.dirX + ac.fwd.z * base.dirZ) > 0.94;
  // Birkaç denemeden sonra pilot biraz hızlı da olsa koyar
  return runwayAligned && ac.fwd.y > -0.14 && ac.speed < stallSpeed(ac, true) * (2.2 + 0.2 * Math.min(ops.goArounds, 3)) && Math.abs(ac.bankDeg) < 15;
}

export function touchDown(ac: Aircraft, brain: Brain, world: World): void {
  ac.onGround = true;
  // Yön pist yönüne koşuda döner; yolun eğimi (alçalma) gövde açısına geçer: görünen burun bir anda atlamaz
  ac.groundHeading = dm.atan2(ac.fwd.x, -ac.fwd.z);
  ac.tiltDeg += ac.pitchDeg;
  ac.setAttitude(ac.groundHeading / DEG);
  brain.ops.downAt = world.time;
  ac.pos.y = groundLevel(ac.pos.x, ac.pos.z) + gearHeight(ac.spec);
  ac.speed = clamp(ac.speed, 0, stallSpeed(ac, true) * 1.7);
  brain.ops.stage = 'rollout';
}
