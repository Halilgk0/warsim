// Hava üssü: hangar envanteri, kalkış sırası, iniş sırası (bekleme paterni), bakım ve pist hasarı.

import { Vector3 } from 'three';
import type { Structure } from './structure';
import type { World } from '../world';
import type { FlightGroup } from '../ai/flightGroup';
import { SPECS, type Loadout } from '../aircraft/specs';
import type { BeltId } from '../aircraft/ammo';
import { footprintStats, groundLevel, terrainEdits } from '../terrain';
import { pillarList } from '../pillars';
import { PILLAR_HM_TOP } from '../pillarShapes';
import { L } from '../../i18n';
import * as dm from '../dmath';
import { nextSimId, reserveSimId, rnd } from '../rng';
import type { Aircraft } from '../aircraft/aircraft';
import { BAY_COLS, bayU, newTaxiRun, offApron, taxiPose, taxiSpeed, toGo, type TaxiRun } from './taxi';

export type AirframeStatus = 'ready' | 'servicing' | 'airborne';

/** Üs tesisleri (inşa edilen geliştirmeler). */
export type BaseUpgrade = 'workshop' | 'hangars' | 'revetments';

export const BASE_UPGRADES: Record<BaseUpgrade, { name: string; desc: string; time: number }> = {
  workshop: { name: L('Bakım atölyesi', 'Maintenance workshop'), desc: L('Onarım ve bakım süresi %40 kısalır.', 'Repair and servicing take 40% less time.'), time: 90 },
  hangars: { name: L('Ek hangarlar', 'Extra hangars'), desc: L('Hangar kapasitesi +12 uçak.', 'Hangar capacity +12 aircraft.'), time: 120 },
  revetments: { name: L('Toprak siperler', 'Earth revetments'), desc: L('Apronda bekleyen uçaklar bombardımanda çok daha az zarar görür.', 'Aircraft parked on the apron take far less damage from bombing.'), time: 80 },
};

/** Hangardaki tek bir uçak gövdesi ve pilotu. Görevden göreve tecrübe ve aşınma taşır. */
export interface Airframe {
  id: number;
  specId: string;
  team: number;
  status: AirframeStatus;
  readyAt: number;
  /** Son görevden kalan hasar (onarım süresini uzatır). */
  wear: number;
  skill: number;
  kills: number;
  sorties: number;
  aircraftId: number | null;
  /** Bakım personeli kuralından (2026-11-13) önceki kayıttan: bakımcı istemez (world.maintOf). */
  noMaint?: boolean;
}

export interface TakeoffRequest {
  airframe: Airframe;
  flight: FlightGroup;
  slot: number;
  loadoutId: string;
  /** Serbest yük düzeni. */
  loadout?: Loadout;
  fuelFrac: number;
  belt?: BeltId;
  /** Personel havuzundan ayrılan mürettebat. */
  crew?: number;
  /** Aciliyeti yok: apronun park yerinden taksiyle gelir (taxi.ts); yoksa pist başında belirir. */
  taxi?: boolean;
  /** Ayrılan park yeri (apron doluyken yok). */
  bay?: number;
}

/** Arazi taramasıyla seçilmiş iniş yaklaşması. */
export interface ApproachPlan {
  /** +1: pist yönünde in, -1: ters yönde in. */
  sign: 1 | -1;
  finalDist: number;
  glideTan: number;
  /** Seçilen koridorda araziye en kötü pay (m, negatif = çarpışma riski). */
  margin: number;
}

/** Kayıttan yüklenen uçak gövdelerinin kimlikleriyle çakışmasın (etkin dünyanın sayacı). */
export function reserveAirframeIds(maxId: number): void {
  reserveSimId('airframe', maxId);
}

export function newAirframe(specId: string, team: number, skill?: number): Airframe {
  return {
    id: nextSimId('airframe'), specId, team, status: 'ready', readyAt: 0, wear: 0,
    skill: skill ?? 0.6 + rnd() * 0.5, kills: 0, sorties: 0, aircraftId: null,
  };
}

/** Pist yarı uzunluğu ve yarı genişliği (m). */
export const RUNWAY_HALF = 1100;
export const RUNWAY_HALF_W = 30;
/** Teker koyma noktası pist başından bu kadar içeride (m). */
export const TOUCHDOWN_IN = 250;
/** Aynı anda yaklaşmada olabilecek uçak sayısı. */
const MAX_APPROACHING = 2;
/** Kalkışlar arası (sn): çok motorlu uçağın ardından, tek motorlunun ardından. */
const TAKEOFF_GAP = [9, 4.5];
/** Son yaklaşmada bundan yakın uçak varken (m) kalkış yok; bekleme noktasından piste girip hızlanmak ~12 sn daha uzun sürer. */
const FINAL_CLEAR = 2500;
const FINAL_CLEAR_TAXI = 3300;
/** İnen uçak teker koyma noktasını bu kadar geçince (m) taksideki uçak arkasından piste girebilir. */
const ROLL_PAST = 350;
/** Park yerlerinde uçaklar bu arayla belirir (sn; hepsi aynı karede kurulmasın). */
const BAY_SPAWN = 0.35;
/** Bundan geniş uçak apronun iki ucundaki projektör direğinin yanından ancak başka yer yoksa çıkar (kanat açıklığı, m). */
const WIDE_SPAN = 36;

/** Bir yaklaşma koridorunda süzülüş yolunun araziyi aşma payı (m). Negatif: tepeye çarpar. */
export function corridorMargin(
  cx: number, cz: number, elev: number, heading: number, sign: 1 | -1, glideTan: number, dist: number,
): number {
  const fx = dm.sin(heading);
  const fz = -dm.cos(heading);
  const dx = fx * sign;
  const dz = fz * sign;
  const tdU = -sign * (RUNWAY_HALF - TOUCHDOWN_IN);
  const tx = cx + fx * tdU;
  const tz = cz + fz * tdU;
  let margin = Infinity;
  for (let x = 400; x <= dist + 2500; x += 150) {
    const g = groundLevel(tx - dx * x, tz - dz * x);
    margin = Math.min(margin, elev + Math.min(x, dist) * glideTan - g - 70);
  }
  return margin;
}

/** Kalkış koridorunda %6 tırmanışın araziyi aşma payı. */
export function departureMargin(cx: number, cz: number, elev: number, heading: number, sign: 1 | -1): number {
  const dx = dm.sin(heading) * sign;
  const dz = -dm.cos(heading) * sign;
  const ex = cx + dx * RUNWAY_HALF;
  const ez = cz + dz * RUNWAY_HALF;
  let margin = Infinity;
  for (let x = 0; x <= 7000; x += 150) margin = Math.min(margin, elev + 30 + x * 0.06 - groundLevel(ex + dx * x, ez + dz * x));
  return margin;
}

/** Pist yönünün uygunluğu: en iyi iniş koridoru ile en iyi kalkış koridorunun zayıf olanı. */
export function runwayScore(cx: number, cz: number, elev: number, heading: number): number {
  let land = -Infinity;
  for (const sign of [1, -1] as const) {
    for (const deg of [4, 5.5, 7]) {
      land = Math.max(land, corridorMargin(cx, cz, elev, heading, sign, dm.tan((deg * Math.PI) / 180), 4200) - (deg - 4) * 15);
    }
  }
  const dep = Math.max(departureMargin(cx, cz, elev, heading, 1), departureMargin(cx, cz, elev, heading, -1));
  return Math.min(land, dep + 100);
}

/**
 * Kaya sütunları (Kanyonlar, 2026-12-03): üssün çevresinde (ring m) ve pistin iki ucundaki iniş-kalkış koridorlarında
 * (eksenden 900 m, 10 km'ye dek) yüksek sütun var mı. Koridor denetimleri yalnız eksen çizgisini örnekliyor; sütun ince
 * olduğu için ekseni ıskalayıp paterne, pas geçme dönüşüne ya da yavaş tırmanan ağır uçağın yoluna düşüyordu.
 * Koridorda izin verilen tepe pist sonundan %4 eğimli çizginin 120 m altı; çevrede pistten 30 m yüksek kaya yok.
 */
export function pillarsBlockBase(cx: number, cz: number, elev: number, heading: number, ring = 3000): boolean {
  const ps = pillarList();
  if (!ps.length) return false;
  const fx = dm.sin(heading);
  const fz = -dm.cos(heading);
  for (const p of ps) {
    const e = p.r * Math.max(p.ax, 1 / p.ax);
    const dx = p.x - cx;
    const dz = p.z - cz;
    const d = dm.hypot2(dx, dz) - e;
    if (d > 10000) continue;
    const top = p.base + p.tall * PILLAR_HM_TOP - elev;
    if (top < 30) continue;
    if (d < ring) return true;
    if (Math.abs(dx * fz - dz * fx) - e > 900) continue;
    const beyond = Math.max(0, Math.abs(dx * fx + dz * fz) - e - RUNWAY_HALF);
    if (top > beyond * 0.04 - 90) return true;
  }
  return false;
}

/** Tercih edilen yön uygunsa onu, değilse koridorları en iyi açan yönü seçer. */
export function bestRunwayHeading(cx: number, cz: number, elev: number, preferred: number): number {
  // Koridorunda kaya sütunu olan yön ancak başka çare yoksa (yalnız koridor: çevredeki sütun yönle değişmez)
  const score = (h: number) => runwayScore(cx, cz, elev, h) - (pillarsBlockBase(cx, cz, elev, h, 0) ? 400 : 0);
  if (score(preferred) >= 0) return preferred;
  let best = preferred;
  let bestScore = -Infinity;
  for (let d = 0; d < 180; d += 10) {
    const h = (d * Math.PI) / 180;
    const sc = score(h);
    if (sc > bestScore) {
      bestScore = sc;
      best = h;
    }
  }
  return best;
}

const _pose = { a: 0, v: 0, da: 0, dv: 0 };

export class Airbase {
  readonly inventory: Airframe[] = [];
  readonly upgrades = new Set<BaseUpgrade>();
  /** Süren tesis inşaatı. */
  job: { key: BaseUpgrade; left: number; total: number } | null = null;
  readonly takeoffQueue: TakeoffRequest[] = [];
  /** İniş izni bekleyenler (sıra). */
  readonly landingQueue: number[] = [];
  /** İniş izni almış, yaklaşmadaki uçaklar. */
  readonly approaching: number[] = [];
  runwayDamage = 0;
  /** Pistteki krater konumları (u: pist boyunca, v: enine). */
  readonly craters: { u: number; v: number }[] = [];
  /** Otomatik önleme (alarm) kolu. */
  readonly alert = { enabled: false, specId: 'hurricane1', count: 2, radius: 40000, cooldown: 0 };
  lostCount = 0;
  /** Taksi yapan uçaklar, kalkış sırasıyla. */
  readonly taxiing: TaxiRun[] = [];
  /**
   * Taksi için boşaltılan park yerleri (yer başına bir bit): çizim oraya bekleyen uçak koymaz (render/structures.ts). Aprondan son uçak
   * çıkınca birlikte boşalır.
   */
  taxiBays = 0;
  private nextTakeoff = 0;
  private nextLineUp = 0;
  private nextBay = 0;
  private side = 1;
  private clearedAt = new Map<number, number>();
  private lastTakeoffAt = -1e9;
  private approachCache: { version: number; plan: ApproachPlan } | null = null;
  private holdCache: { version: number; floor: number } | null = null;
  private departureCache: { version: number; sign: 1 | -1 } | null = null;
  private hemCache: { version: number; far: number; over: number } | null = null;
  /** Yaklaşmaya giremeyen uçak oldu: bundan sonra herkes uzaktan düz gelir (farFinal). Kayda yazılmaz, gerekince yeniden öğrenilir. */
  longFinal = false;
  private rendezvousCache: { version: number; pos: Vector3; floor: number } | null = null;

  constructor(readonly s: Structure) {}

  // Pist doğrultusu: üssün yönü değişmedikçe aynı (adımda pek çok kez okunuyor)
  private dirHeading = NaN;
  private dirSin = 0;
  private dirCos = 1;

  private syncDir(): void {
    const h = this.s.heading;
    if (h === this.dirHeading) return;
    this.dirHeading = h;
    this.dirSin = dm.sin(h);
    this.dirCos = dm.cos(h);
  }

  get dirX(): number {
    this.syncDir();
    return this.dirSin;
  }

  get dirZ(): number {
    this.syncDir();
    return -this.dirCos;
  }

  /** Pist koordinatından dünya noktası. u: merkezden pist boyunca, v: sağa. */
  runwayPoint(u: number, v = 0, out = new Vector3()): Vector3 {
    const dx = this.dirX;
    const dz = this.dirZ;
    return out.set(this.s.pos.x + dx * u - dz * v, this.s.pos.y, this.s.pos.z + dz * u + dx * v);
  }

  /** Dünya noktasının pist koordinatları. */
  toRunway(x: number, z: number): { u: number; v: number } {
    const rx = x - this.s.pos.x;
    const rz = z - this.s.pos.z;
    return { u: rx * this.dirX + rz * this.dirZ, v: -rx * this.dirZ + rz * this.dirX };
  }

  onRunway(x: number, z: number, margin = 0): boolean {
    const { u, v } = this.toRunway(x, z);
    return Math.abs(u) <= RUNWAY_HALF + margin && Math.abs(v) <= RUNWAY_HALF_W + 25 + margin;
  }

  /**
   * İniş koridoru: iki pist yönü × farklı son yaklaşma uzunlukları × süzülüş açıları denenir;
   * süzülüş yolunun araziyi en iyi aştığı seçilir (önce sığ açı ve uzun yaklaşma tercih edilir).
   */
  approach(): ApproachPlan {
    if (this.approachCache && this.approachCache.version === terrainEdits.version) return this.approachCache.plan;
    let best: ApproachPlan | null = null;
    const { x: cx, y: elev, z: cz } = this.s.pos;
    outer: for (const deg of [4, 5.5, 7]) {
      for (const dist of [5500, 4200, 3200]) {
        for (const sign of [1, -1] as const) {
          const glideTan = dm.tan((deg * Math.PI) / 180);
          const margin = corridorMargin(cx, cz, elev, this.s.heading, sign, glideTan, dist);
          const plan: ApproachPlan = { sign, finalDist: dist, glideTan, margin };
          if (!best || (best.margin < 0 && margin > best.margin)) best = plan;
          if (best.margin >= 0) break outer;
        }
      }
    }
    this.approachCache = { version: terrainEdits.version, plan: best! };
    return best!;
  }

  /** Kalkış yönü: pist sonundaki tırmanış koridoru araziyi en iyi aşan yön (+1 pist yönü, -1 ters). */
  departureSign(): 1 | -1 {
    if (this.departureCache && this.departureCache.version === terrainEdits.version) return this.departureCache.sign;
    let best: 1 | -1 = 1;
    let bestMargin = -Infinity;
    for (const sign of [1, -1] as const) {
      const margin = departureMargin(this.s.pos.x, this.s.pos.z, this.s.pos.y, this.s.heading, sign);
      if (margin > bestMargin) {
        bestMargin = margin;
        best = sign;
      }
    }
    this.departureCache = { version: terrainEdits.version, sign: best };
    return best;
  }

  takeoffHeading(): number {
    return this.departureSign() === 1 ? this.s.heading : this.s.heading + Math.PI;
  }

  /** Kalkış koşusunun başladığı nokta. */
  takeoffStart(lateral: number, out = new Vector3()): Vector3 {
    const sign = this.departureSign();
    return this.runwayPoint(-sign * (RUNWAY_HALF - 70), lateral * sign, out);
  }

  /** Toplanma noktası: üssün çevresinde arazisi en alçak bölge. */
  rendezvousPoint(out = new Vector3()): { pos: Vector3; floor: number } {
    if (!this.rendezvousCache || this.rendezvousCache.version !== terrainEdits.version) {
      let bestP = this.runwayPoint(RUNWAY_HALF + 3200);
      let bestMax = Infinity;
      for (let k = 0; k < 8; k++) {
        const a = (k / 8) * Math.PI * 2;
        const x = this.s.pos.x + dm.cos(a) * 3800;
        const z = this.s.pos.z + dm.sin(a) * 3800;
        const st = footprintStats(x, z, 2200, 2200, 0);
        if (st.outside) continue;
        if (st.max < bestMax) {
          bestMax = st.max;
          bestP = new Vector3(x, 0, z);
        }
      }
      this.rendezvousCache = { version: terrainEdits.version, pos: bestP, floor: bestMax + 400 };
    }
    out.copy(this.rendezvousCache.pos);
    return { pos: out, floor: this.rendezvousCache.floor };
  }

  /** İniş yönündeki teker koyma noktası. */
  touchdownPoint(out = new Vector3()): Vector3 {
    const sign = this.approach().sign;
    return this.runwayPoint(-sign * (RUNWAY_HALF - TOUCHDOWN_IN), 0, out);
  }

  /** İniş yönü (pusula, radyan). */
  landingHeading(): number {
    return this.approach().sign === 1 ? this.s.heading : this.s.heading + Math.PI;
  }

  /** Uçağın iniş eksenine göre konumu (teker koyma noktasından, yaklaşmada negatif). */
  alongApproach(x: number, z: number): number {
    const p = this.approach();
    return (this.toRunway(x, z).u + p.sign * (RUNWAY_HALF - TOUCHDOWN_IN)) * p.sign;
  }

  get usable(): boolean {
    return this.s.active && this.runwayDamage < 0.4;
  }

  get capacity(): number {
    return 24 + (this.upgrades.has('hangars') ? 12 : 0);
  }

  /** Bakım süresi çarpanı. */
  get serviceMul(): number {
    return this.upgrades.has('workshop') ? 0.6 : 1;
  }

  startUpgrade(key: BaseUpgrade): boolean {
    if (this.job || this.upgrades.has(key) || !this.s.active) return false;
    const t = BASE_UPGRADES[key].time;
    this.job = { key, left: t, total: t };
    return true;
  }

  /** Üsse bağlı fabrikanın yeri: hangar sırasının arkası. */
  factoryPad(out = new Vector3()): Vector3 {
    // Üssün tesisleri ve tel örgüsü pistin bu yanında 720 m'ye uzanır, fabrika merkezinden 300 m yayılır: 700'de iç içe
    // giriyordu (2026-11-11); 1.080'de arada ~60 m boşluk kalır
    return this.runwayPoint(0, 1080, out);
  }

  readyOf(specId: string): Airframe[] {
    return this.inventory.filter((a) => a.specId === specId && a.status === 'ready');
  }

  get freeSlots(): number {
    return this.capacity - this.inventory.length;
  }

  addAirframe(af: Airframe): boolean {
    if (this.inventory.length >= this.capacity) return false;
    this.inventory.push(af);
    return true;
  }

  removeAirframe(af: Airframe): void {
    const i = this.inventory.indexOf(af);
    if (i >= 0) this.inventory.splice(i, 1);
  }

  requestTakeoff(req: TakeoffRequest): void {
    req.airframe.status = 'airborne';
    this.takeoffQueue.push(req);
    if (req.taxi) this.assignBays();
  }

  // ------------------------------------------------------------------ taksi (taxi.ts)

  /** Yer bekleyen kalkışlara sırayla park yeri: kalkış başına en yakın sütun, önce ön sıra. */
  private assignBays(): void {
    for (const q of this.takeoffQueue) {
      if (!q.taxi || q.bay !== undefined) continue;
      const bay = this.freeBay(SPECS[q.airframe.specId].span);
      // Sonrakiler öne geçmesin
      if (bay < 0) return;
      q.bay = bay;
      this.taxiBays |= (1 << bay) | (1 << (bay % BAY_COLS));
    }
  }

  private freeBay(span: number): number {
    let used = 0;
    for (const q of this.takeoffQueue) if (q.bay !== undefined) used |= 1 << q.bay;
    for (const r of this.taxiing) if (!offApron(r)) used |= 1 << r.bay;
    const busy = (b: number) => ((used >> b) & 1) === 1;
    const sign = this.departureSign();
    let spare = -1;
    // Toprak siperler ön sıranın arkasını kapatır: arka sıradan çıkılmaz
    for (let row = 0; row < (this.upgrades.has('revetments') ? 1 : 2); row++) {
      for (let k = 0; k < BAY_COLS; k++) {
        const col = sign === 1 ? k : BAY_COLS - 1 - k;
        // Ön sıradaki yer, arkasında henüz çıkmamış uçak varken verilmez (yolunu kapatır)
        if (busy(row * BAY_COLS + col) || (row === 0 && busy(BAY_COLS + col))) continue;
        if (span <= WIDE_SPAN || Math.abs(bayU(col)) < bayU(BAY_COLS - 1)) return row * BAY_COLS + col;
        if (spare < 0) spare = row * BAY_COLS + col;
      }
    }
    return spare;
  }

  /** Uçak park yerinden taksiye başlar (world.spawnFromAirframe). */
  beginTaxi(ac: Aircraft, bay: number, lateral: number, now: number): TaxiRun {
    const sign = this.departureSign();
    const run = newTaxiRun(ac.spec, ac.id, bay, sign, lateral * sign, now);
    this.taxiing.push(run);
    return run;
  }

  /** Taksideki uçağın yeri (pos) ve yönü (radyan, pusula). */
  placeTaxi(run: TaxiRun, pos: Vector3): number {
    taxiPose(run, _pose);
    this.runwayPoint(-run.sign * _pose.a, _pose.v, pos);
    const du = -run.sign * _pose.da;
    const dx = this.dirX;
    const dz = this.dirZ;
    return dm.atan2(dx * du - dz * _pose.dv, -(dz * du + dx * _pose.dv));
  }

  taxiSpeedOf(run: TaxiRun, world: World): number {
    // Pist başında: önceki kalkışa pay ve pistte yavaşlayan uçağın çıkması beklenir
    const held = run.cleared && (world.time < this.nextTakeoff || this.approaching.some((id) => world.aircraftById(id)?.onGround));
    return taxiSpeed(this.taxiing, this.taxiing.indexOf(run), world.time, held);
  }

  /** Taksi bitti, kalkış koşusu başlıyor: dönen değer koşunun yönü. */
  endTaxi(run: TaxiRun, big: boolean, now: number): number {
    this.dropTaxi(run.id);
    this.lastTakeoffAt = now;
    this.nextTakeoff = now + TAKEOFF_GAP[big ? 0 : 1];
    return run.sign === 1 ? this.s.heading : this.s.heading + Math.PI;
  }

  dropTaxi(acId: number): void {
    const i = this.taxiing.findIndex((r) => r.id === acId);
    if (i >= 0) this.taxiing.splice(i, 1);
  }

  /** Taksinin adımı: aprona yeni uçak, pist izni, boşalan park yerleri. */
  private stepTaxiing(world: World, t: number): void {
    for (let i = this.taxiing.length - 1; i >= 0; i--) {
      const a = world.aircraftById(this.taxiing[i].id);
      if (!a || a.status !== 'flying' || a.brain.ops.mode !== 'taxi') this.taxiing.splice(i, 1);
    }
    if (t >= this.nextBay) {
      this.assignBays();
      const k = this.takeoffQueue.findIndex((q) => q.bay !== undefined);
      if (k >= 0) {
        const req = this.takeoffQueue.splice(k, 1)[0];
        const lateral = SPECS[req.airframe.specId].engines > 1 ? 0 : this.side * 11;
        this.side = -this.side;
        world.spawnFromAirframe(req, this, lateral);
        this.nextBay = t + BAY_SPAWN;
      }
    }
    // Pist izni: sıradaki uçak bekleme noktasına yaklaşınca. Acil kalkış bekliyorsa önce o
    const next = this.taxiing.find((r) => !r.cleared);
    if (next && toGo(next) - next.hold < 50 && t >= this.nextLineUp && this.usable
      && !this.takeoffQueue.some((q) => !q.taxi) && this.mayEnter(world)) {
      next.cleared = true;
      this.nextLineUp = t + TAKEOFF_GAP[world.aircraftById(next.id)!.spec.engines > 1 ? 0 : 1];
    }
    this.clearBays();
  }

  /** Taksiye çıkacak ve aprondan henüz çıkmamış uçak kalmadıysa ayrılan park yerleri birlikte boşalır. */
  clearBays(): void {
    if (this.taxiBays && !this.takeoffQueue.some((q) => q.taxi) && this.taxiing.every(offApron)) this.taxiBays = 0;
  }

  /** İniş talebi. 0 = iniş izni var, >0 = beklemede (sıra). */
  requestLanding(acId: number): number {
    if (this.approaching.includes(acId)) return 0;
    let i = this.landingQueue.indexOf(acId);
    if (i < 0) {
      this.landingQueue.push(acId);
      i = this.landingQueue.length - 1;
    }
    return i + 1;
  }

  cancelLanding(acId: number): void {
    const i = this.landingQueue.indexOf(acId);
    if (i >= 0) this.landingQueue.splice(i, 1);
    const j = this.approaching.indexOf(acId);
    if (j >= 0) this.approaching.splice(j, 1);
  }

  /**
   * Yamaçların arasındaki üs (2026-12-28, oyuncu bildirimi #117: P-40 ve P-51 tepenin çevresinde yakıtı bitene dek dönüyordu): ilk
   * yaklaşma noktasının gerisindeki yamaç, arazi payı yüzünden uçağı noktanın üstünde tutuyorsa iniş ekseninde uzaktan başlayan düz
   * yaklaşmanın uzunluğu (m; süzülüş yolu ve dönüş alanı araziyi aşar), değilse 0.
   */
  farFinal(): number {
    if (this.hemCache && this.hemCache.version === terrainEdits.version) return this.hemCache.far;
    const p = this.approach();
    const td = this.touchdownPoint();
    const dx = this.dirX * p.sign;
    const dz = this.dirZ * p.sign;
    const elev = this.s.pos.y;
    /** Eksende a m geride, v m yanda zemin kotu. */
    const at = (a: number, v: number) => groundLevel(td.x - dx * a - dz * v, td.z - dz * a + dx * v);
    let far = 0;
    let top = -Infinity;
    const iaf = elev + p.finalDist * p.glideTan;
    for (let a = p.finalDist; a <= p.finalDist + 4000; a += 250) for (let v = -2000; v <= 2000; v += 250) top = Math.max(top, at(a, v));
    if (top + 140 > iaf) {
      let best = -Infinity;
      /** Süzülüş yolunun şimdiye dek taranan en küçük payı. */
      let path = Infinity;
      for (let l = p.finalDist + 500; l <= 13000; l += 500) {
        for (const a of [l - 250, l]) for (const v of [-250, 0, 250]) path = Math.min(path, elev + a * p.glideTan - at(a, v) - 90);
        if (l < p.finalDist + 1500) continue;
        let turn = Infinity;
        for (let a = l; a <= l + 2400; a += 300) for (let v = -1200; v <= 1200; v += 300) turn = Math.min(turn, elev + l * p.glideTan - at(a, v) - 150);
        const m = Math.min(path, turn);
        if (m > best) {
          best = m;
          far = l;
        }
        if (m >= 0) break;
      }
    }
    this.hemCache = { version: terrainEdits.version, far, over: top - iaf };
    return far;
  }

  /** İlk yaklaşma noktasının gerisindeki en yüksek yamacın noktadan yüksekliği (m; negatif: altında). */
  hillOver(): number {
    this.farFinal();
    return this.hemCache!.over;
  }

  /** Bekleme paterni: ilk yaklaşma noktasının ötesinde, iniş ekseninin yanında. */
  holdCenter(out = new Vector3()): Vector3 {
    const p = this.approach();
    const td = this.touchdownPoint(out);
    const dx = this.dirX * p.sign;
    const dz = this.dirZ * p.sign;
    const back = p.finalDist + 1200;
    return out.set(td.x - dx * back - dz * 1400, td.y, td.z - dz * back + dx * 1400);
  }

  holdAltitude(index: number): number {
    if (!this.holdCache || this.holdCache.version !== terrainEdits.version) {
      const c = this.holdCenter();
      const st = footprintStats(c.x, c.z, 2400, 2400, 0);
      const p = this.approach();
      const iafAlt = this.s.pos.y + p.finalDist * p.glideTan;
      this.holdCache = { version: terrainEdits.version, floor: Math.max(st.max + 300, iafAlt + 150) };
    }
    return this.holdCache.floor + Math.min(index, 8) * 160;
  }

  update(world: World, dt: number): void {
    const t = world.time;
    if (this.job && this.s.active) {
      this.job.left -= world.instant(this.s.team, 'build') ? this.job.left : dt;
      if (this.job.left <= 0) {
        this.upgrades.add(this.job.key);
        world.log(L(`${this.s.name}: ${BASE_UPGRADES[this.job.key].name} tamamlandı`, `${this.s.name}: ${BASE_UPGRADES[this.job.key].name} complete`), this.s.team, 'build');
        this.job = null;
      }
    }
    // Sandbox anında onarım: bakımdaki uçak hemen hazır, pist hemen onarılır (anahtar oyunda açılırsa bekleyenler de)
    const fast = world.instant(this.s.team, 'repair');
    for (const af of this.inventory) {
      if (af.status === 'servicing' && (t >= af.readyAt || fast)) af.status = 'ready';
    }
    if (this.runwayDamage > 0) {
      this.runwayDamage = fast ? 0 : Math.max(0, this.runwayDamage - dt * 0.0035);
      const keep = Math.ceil(this.runwayDamage * 30);
      if (this.craters.length > keep) this.craters.splice(0, this.craters.length - keep);
    }
    // Yıkılan üste kalkış yok: taksidekiler ve sıradakiler hangar kaydına döner
    if (this.s.destroyed && (this.taxiing.length || this.takeoffQueue.some((q) => q.taxi))) world.cancelTakeoffs(this);
    if (!this.s.active) return;

    // İniş sırası: yaklaşmadakiler temizlenir, önceki son yaklaşmanın yarısını geçince sıradaki izin alır. İzin 300 sn'de düşer
    // (yaklaşamayan uçak sırayı tutmasın); son yaklaşmadaki ve yerdeki uçağınki düşmez: yavaş tırmanan Lancaster pistin 350 m
    // önünde, 63 m'de iznini kaybedip bekleme paternine atılıyor, yere çakılıyordu. Süre, izin anında ilk yaklaşma noktasının
    // üstündeki her 8 m için 1 sn uzar: yüksekten yavaşça alçalan bombardıman iznini kaybedip sıranın sonuna düşüyor, kendi
    // katına yeniden tırmanıyordu (2026-11-24, oyuncu bildirimi)
    for (let i = this.approaching.length - 1; i >= 0; i--) {
      const id = this.approaching[i];
      const a = world.aircraftById(id);
      const st = a?.brain.ops.stage;
      const late = t - (this.clearedAt.get(id) ?? t) > 300 && !a?.onGround && st !== 'final' && st !== 'flare' && st !== 'rollout';
      if (!a || a.status !== 'flying' || a.brain.ops.mode !== 'landing' || late) {
        this.approaching.splice(i, 1);
        this.clearedAt.delete(id);
      }
    }
    for (let i = this.landingQueue.length - 1; i >= 0; i--) {
      const a = world.aircraftById(this.landingQueue[i]);
      if (!a || a.status !== 'flying') this.landingQueue.splice(i, 1);
    }
    if (this.landingQueue.length > 0 && this.usable && t - this.lastTakeoffAt > 6 && this.canClearNext(world)) {
      const id = this.landingQueue.shift()!;
      this.approaching.push(id);
      const a = world.aircraftById(id);
      const iafAlt = this.s.pos.y + this.approach().finalDist * this.approach().glideTan;
      this.clearedAt.set(id, t + Math.max(0, (a?.pos.y ?? 0) - iafAlt) / 8);
    }

    // Kalkış sırası: acil kalkışlar pist başında belirir (taksiden gelip piste girmekte olan yoksa); ötekiler taksiyle gelir
    const urgent = this.takeoffQueue.findIndex((q) => !q.taxi);
    if (urgent >= 0 && t >= this.nextTakeoff && this.usable && !this.taxiing.some((r) => r.cleared) && !this.runwayBusyForTakeoff(world)) {
      const req = this.takeoffQueue.splice(urgent, 1)[0];
      const spec = SPECS[req.airframe.specId];
      const big = spec.engines > 1;
      const lateral = big ? 0 : this.side * 11;
      this.side = -this.side;
      world.spawnFromAirframe(req, this, lateral);
      this.lastTakeoffAt = t;
      this.nextTakeoff = t + TAKEOFF_GAP[big ? 0 : 1];
    }
    if (this.taxiing.length || this.taxiBays || this.takeoffQueue.length) this.stepTaxiing(world, t);
  }

  private canClearNext(world: World): boolean {
    if (this.approaching.length === 0) return true;
    if (this.approaching.length >= MAX_APPROACHING) return false;
    const last = world.aircraftById(this.approaching[this.approaching.length - 1]);
    if (!last) return true;
    if (last.onGround) return true;
    const st = last.brain.ops.stage;
    return (st === 'final' || st === 'flare') && this.alongApproach(last.pos.x, last.pos.z) > -this.approach().finalDist * 0.75;
  }

  private runwayBusyForTakeoff(world: World): boolean {
    for (const id of this.approaching) {
      const c = world.aircraftById(id);
      if (!c) continue;
      if (c.onGround) return true;
      if (c.brain.ops.stage === 'final' || c.brain.ops.stage === 'flare') {
        if (this.alongApproach(c.pos.x, c.pos.z) > -FINAL_CLEAR) return true;
      }
    }
    return false;
  }

  /**
   * Taksideki uçak piste girebilir mi. İnen uçak teker koyup önünden uzaklaşınca arkasından girer, pist boşalınca kalkar
   * (taxiSpeedOf): bütün iniş koşusunu dışarıda bekleyince üst üste inişlerin arasına tek kalkış sığıyordu (dördüncü uçak 440. sn'de
   * kalkıyordu; pist başında belirince 42). İniş kalkışa karşı yöndeyse pistin boşalması beklenir.
   */
  private mayEnter(world: World): boolean {
    const same = this.approach().sign === this.departureSign();
    for (const id of this.approaching) {
      const c = world.aircraftById(id);
      if (!c) continue;
      const a = this.alongApproach(c.pos.x, c.pos.z);
      if (c.onGround) {
        if (!same || a < ROLL_PAST) return false;
      } else if ((c.brain.ops.stage === 'final' || c.brain.ops.stage === 'flare') && a > -FINAL_CLEAR_TAXI) return false;
    }
    return true;
  }

  /** Bomba isabeti: pist hasarı ve krater. */
  bombHit(x: number, z: number, blast: number, damage: number): boolean {
    const { u, v } = this.toRunway(x, z);
    if (Math.abs(u) > RUNWAY_HALF + blast || Math.abs(v) > RUNWAY_HALF_W + blast) return false;
    this.runwayDamage = Math.min(1, this.runwayDamage + damage / 900);
    if (Math.abs(v) < RUNWAY_HALF_W + 10) this.craters.push({ u, v });
    if (this.craters.length > 40) this.craters.shift();
    return true;
  }
}
