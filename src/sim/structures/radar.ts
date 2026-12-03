// Erken ihbar radarı: istasyon tek bir gerçek sistem taşır (radarSets.ts), araştırılan başka sisteme çevrilebilir.
//
// Tespit dört şarta bağlı:
//  1. Menzil: R ∝ RCS^(1/4) ≈ boyut^(1/2). Büyük bombardıman uçağı daha uzaktan görülür.
//  2. Görüş hattı: arazi (tepeler) ve dünya eğriliği (radar ufku). Vadide uçan uçak görünmez.
//  3. Alçak kapsama: yer yansıması ilk lobu kaldırır (lob açısı λ/4h). Hedef radar ufkuna yakın, ilk lobun altındaysa menzil kısalır;
//     uzun dalgalı ve alçak antenli radar alçak uçağı ancak yakından görür. Tepedeki radarın ufku alçalır, etkin anten yüksekliği büyür.
//  4. Hüzme: dönen anten hedefi yalnız hüzme üstünden geçerken görür (anten açısı ekrandakiyle aynı); sabit anten (Chain Home)
//     önündeki yelpazeyi sürekli okur.
// Temasın konumu sistemin isabetiyle saptırılır; yükseklik ölçemeyen radarın teması yükseklik taşımaz (intel.ts).

import { Vector3 } from 'three';
import type { Structure } from './structure';
import type { World } from '../world';
import type { Aircraft } from '../aircraft/aircraft';
import type { Research } from '../tech';
import type { UpgradeOption } from './airDefense';
import { groundLevel, lineOfSight } from '../terrain';
import { gauss, smoothstep } from '../../core/math';
import { L } from '../../i18n';
import { RADAR_SETS, RADAR_SET_ORDER, RADAR_REF_SIZE, elevationAboveHorizon, detectRange, radarTtl, type RadarSetDef, type RadarSetId } from './radarSets';

export { RADAR_SETS, RADAR_SET_ORDER, type RadarSetId } from './radarSets';

const TAU = Math.PI * 2;
/** Dönen antende süpürülen yay bu aralıkla işlenir (sn). */
const SWEEP_STEP = 0.25;

interface RadarJob {
  set: RadarSetId;
  label: string;
  left: number;
  total: number;
}

/** Araştırılmış sistemler içinde yeni istasyonun taşıyacağı: en iyi dönen sistem (Chain Home yönüne göre kurulur, kendiliğinden seçilmez). */
export function defaultRadarSet(research: Research): RadarSetId {
  let best: RadarSetDef = RADAR_SETS.freya;
  for (const id of RADAR_SET_ORDER) {
    const d = RADAR_SETS[id];
    if (d.rotates && research.has(d.requires) && d.rank > best.rank) best = d;
  }
  return best.id;
}

/** Yükseklik ölçümünün hatası (1σ, m) bu uzaklıkta; ölçemiyorsa null. */
export function heightError(def: RadarSetDef, d: number): number | null {
  if (!def.height) return null;
  return Math.max(def.height.m ?? 0, d * Math.tan(((def.height.deg ?? 0) * Math.PI) / 180));
}

export interface RadarFix {
  pos: Vector3;
  /** Yatay konum hatası (1σ, m). */
  err: number;
  /** Yükseklik ölçüldü mü. */
  hKnown: boolean;
  /** Temasın radar izi tazeliği (sn). */
  ttl: number;
}

const _fix: RadarFix = { pos: new Vector3(), err: 0, hKnown: false, ttl: 0 };

export class RadarSite {
  set: RadarSetId = 'freya';
  job: RadarJob | null = null;
  /** Anten yönü (radyan, pusula: 0 kuzey, saat yönü). Render bunu çizer. */
  angle = Math.random() * TAU;
  /** Sabit antende sonraki okumaya kalan süre; dönen antende işlenmemiş yayın başı. */
  private timer = Math.random() * 5;
  private sweptFrom = this.angle;
  /** Son tam turda (sabit antende son okumada) görülen temas sayısı. */
  lastCount = 0;
  private counting = 0;

  get def(): RadarSetDef {
    return RADAR_SETS[this.set];
  }

  get antennaHeight(): number {
    return this.def.antennaHeight;
  }

  /** Eski seviye (video kayıt çekimleri kullanır): 1 Freya, 2 Wassermann. */
  get level(): 1 | 2 {
    return this.set === 'wassermann' ? 2 : 1;
  }

  set level(v: 1 | 2) {
    this.set = v === 2 ? 'wassermann' : 'freya';
  }

  /** Çevirme işleri: araştırılmış öteki sistemler. */
  options(research: Research): UpgradeOption[] {
    const out: UpgradeOption[] = [];
    for (const id of RADAR_SET_ORDER) {
      if (id === this.set) continue;
      const d = RADAR_SETS[id];
      const unlocked = research.has(d.requires);
      out.push({
        key: `set:${id}`, label: L(`${d.short} kur`, `Install ${d.short}`), detail: d.name, time: d.refitTime, cost: d.cost,
        enabled: unlocked && !this.job,
        reason: !unlocked ? L('Araştırma gerekli', 'Research required') : this.job ? L('Başka iş sürüyor', 'Another job is in progress') : undefined,
      });
    }
    return out;
  }

  start(key: string, research: Research): boolean {
    const opt = this.options(research).find((o) => o.key === key);
    if (!opt || !opt.enabled) return false;
    this.job = { set: key.slice(4) as RadarSetId, label: opt.label, left: opt.time, total: opt.time };
    return true;
  }

  update(world: World, s: Structure, dt: number): void {
    if (!s.active) return;
    if (this.job) {
      // Çevirme sırasında radar susar
      this.job.left -= world.instant(s.team, 'build') ? this.job.left : dt;
      if (this.job.left <= 0) {
        const job = this.job;
        this.job = null;
        this.set = job.set;
        this.lastCount = 0;
        const name = RADAR_SETS[job.set].name;
        world.log(L(`${s.name}: ${name} kuruldu`, `${s.name}: ${name} installed`), s.team, 'defense');
      }
      return;
    }
    const def = this.def;
    if (!def.rotates) {
      this.angle = s.heading;
      this.timer -= dt;
      if (this.timer > 0) return;
      this.timer += def.period;
      this.lastCount = this.scan(world, s, def, -1, 0);
      return;
    }
    this.angle = (this.angle + (dt * TAU) / def.period) % TAU;
    this.timer -= dt;
    if (this.timer > 0) return;
    this.timer += SWEEP_STEP;
    // Son işlenen açıdan bu yana süpürülen yay
    const arc = (this.angle - this.sweptFrom + TAU) % TAU;
    const from = this.sweptFrom;
    this.sweptFrom = this.angle;
    // Yeni tur başladıysa önceki turun sayısı
    if (from > this.angle) {
      this.lastCount = this.counting;
      this.counting = 0;
    }
    this.counting += this.scan(world, s, def, from, arc);
  }

  /** Yaydaki (from, from+arc) düşman uçaklarını tarar; arc 0: yelpazenin hepsi. Görülen sayısı. */
  private scan(world: World, s: Structure, def: RadarSetDef, from: number, arc: number): number {
    const intel = world.teams[s.team].intel;
    let count = 0;
    for (const ac of world.aircraft) {
      if (ac.team === s.team || !ac.airborne) continue;
      if (arc > 0) {
        const b = Math.atan2(ac.pos.x - s.pos.x, -(ac.pos.z - s.pos.z));
        if ((b - from + TAU * 2) % TAU >= arc) continue;
      }
      if (Math.random() >= this.detectProbability(s, ac)) continue;
      intel.report(ac, 'radar', world.time, this.measure(s, def, ac));
      count++;
    }
    return count;
  }

  /** Bu tarama turunda uçağın görülme ihtimali (0..1). */
  detectProbability(s: Structure, ac: Aircraft): number {
    return detectProbabilityAt(s, this, ac.pos.x, ac.pos.y, ac.pos.z, ac.spec.size);
  }

  /** Ölçülen konum: menzil, kerteriz ve (ölçebiliyorsa) yükseklik hatasıyla. */
  private measure(s: Structure, def: RadarSetDef, ac: Aircraft): RadarFix {
    const dx = ac.pos.x - s.pos.x;
    const dz = ac.pos.z - s.pos.z;
    const d = Math.max(Math.hypot(dx, dz), 1);
    const r = d + gauss() * def.rangeErr;
    const b = Math.atan2(dx, -dz) + (gauss() * def.bearingErr * Math.PI) / 180;
    const he = heightError(def, d);
    _fix.pos.set(s.pos.x + Math.sin(b) * r, he === null ? ac.pos.y : ac.pos.y + gauss() * he, s.pos.z - Math.cos(b) * r);
    _fix.err = Math.hypot(def.rangeErr, (d * def.bearingErr * Math.PI) / 180);
    _fix.hKnown = he !== null;
    _fix.ttl = radarTtl(def);
    return _fix;
  }
}

/** Antenin çevre araziye göre etkin yüksekliği (m): hedefe doğru 1,5 ve 4 km'deki zeminden yüksekse ufku alçalır. */
function effectiveHeight(s: Structure, def: RadarSetDef, ux: number, uz: number, horiz: number): number {
  const a = Math.min(1500, horiz * 0.5);
  const b = Math.min(4000, horiz * 0.7);
  const ahead = (groundLevel(s.pos.x + ux * a, s.pos.z + uz * a) + groundLevel(s.pos.x + ux * b, s.pos.z + uz * b)) / 2;
  return def.antennaHeight + Math.max(0, s.pos.y - Math.max(ahead, 0));
}

export function detectProbabilityAt(
  s: Structure, r: RadarSite, x: number, y: number, z: number, size: number,
): number {
  const def = r.def;
  const ry = s.pos.y + def.antennaHeight;
  const dx = x - s.pos.x;
  const dz = z - s.pos.z;
  const horiz = Math.hypot(dx, dz);
  if (horiz < (def.minRange ?? 0)) return 0;
  let sectorFade = 1;
  if (def.sector) {
    // Sabit yelpaze yapının önüne bakar; kenarı yumuşak
    const off = Math.abs(Math.atan2(Math.sin(Math.atan2(dx, -dz) - s.heading), Math.cos(Math.atan2(dx, -dz) - s.heading))) * (180 / Math.PI);
    const half = def.sector / 2;
    if (off > half + 10) return 0;
    sectorFade = 1 - smoothstep(half - 10, half + 10, off);
  }
  const d = Math.hypot(horiz, y - ry);
  if (d > def.rangeBomber * Math.sqrt(size / RADAR_REF_SIZE)) return 0;
  const hEff = horiz > 1 ? effectiveHeight(s, def, dx / horiz, dz / horiz, horiz) : def.antennaHeight;
  const theta = elevationAboveHorizon(y - ry, horiz, hEff);
  const rDet = detectRange(def, size, hEff, theta);
  if (d > rDet) return 0;
  if (!lineOfSight(s.pos.x, ry, s.pos.z, x, y, z)) return 0;
  const rangeFade = 1 - 0.6 * smoothstep(rDet * 0.8, rDet, d);
  return 0.95 * rangeFade * sectorFade;
}
