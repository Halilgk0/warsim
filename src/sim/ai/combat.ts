// İt dalaşı (BFM — temel savaş manevraları), toplu nesiller için.
//
// Saldırı:
//   - Uzakta: saf takip (pure pursuit) ile yaklaş.
//   - Yakında: önden takip (lead pursuit) — merminin uçuş süresine göre hedefin önüne nişan al,
//     mermi düşüşünü telafi et. Pilot becerisine göre takip hatası.
//   - Aşırı yaklaşma riski: gecikmeli takip + yüksek yo-yo (düzlem dışına tırmanıp kapanmayı azalt), gaz kes.
//   - Hedef sert dönüyor ve menzil dışındaysak: alçak yo-yo (dönüşün içine dalıp mesafeyi kapat).
//   - Kafa kafaya: kısa pencerede ateş, çarpışmamak için sağa kır (sol sola geçiş).
//   - Enerji avcısı (dal-vur-tırman): tek geçişte ateş et, dönüş savaşına girme; uzaklaş, tırman, tekrar dal.
// Savunma:
//   - Kırılma dönüşü: saldırgana doğru azami G ile dön (açıyı kapat, aşırı yaklaştır).
//   - Saldırgan nişan aldığında kaçamak manevra (jink): rastgele yönlerde ani G değişimi.
//   - Hız avantajı varsa dönmek yerine uzaklaş; enerji bittiyse dalışla hız kazan.
// Kanat adamı (koruma doktrini): liderin arkasında kalır, lidere saldırana saldırır, fırsat bulursa ateş eder.

import { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import { CONVERGENCE, type GunSpec } from '../aircraft/specs';
import type { Brain } from './brain';
import type { FlyCommand } from '../aircraft/pilot';
import type { World } from '../world';
import { availableG, cornerSpeed, machOf, stallSpeed, sustainedG } from '../aircraft/flightModel';
import { missileRun, missileSnap } from './missiles';
import { jetClimb, sternTurn } from './intercept';
import { isCrippled } from '../aircraft/damage';
import { groundLevel } from '../terrain';
import { DEG, G, UP, angleBetween, clamp } from '../../core/math';
import { L } from '../../i18n';
import * as dm from '../dmath';
import { rnd } from '../rng';

const _rel = new Vector3();
const _los = new Vector3();
const _tv = new Vector3();
const _av = new Vector3();
const _aim = new Vector3();
const _aimDir = new Vector3();
const _tmp = new Vector3();
const _home = new Vector3();
const _ffL = new Vector3();
const _ffV = new Vector3();
const _ffA = new Vector3();

/** Dalaşta araziden güvenli yükseklik. */
const COMBAT_AGL = 220;

export function combatCommand(ac: Aircraft, brain: Brain, world: World, dt: number, cmd: FlyCommand): void {
  if (brain.threat) defensive(ac, brain, brain.threat, world, dt, cmd);
  else if (brain.target) offensive(ac, brain, brain.target, world, dt, cmd);
}

/**
 * Rakibe göre taktik. Rakip açıkça daha iyi dönüyorsa (%12'den fazla) dönüş savaşına girilmez: dal-vur-tırman
 * (Bf 109 E'nin I-16'ya, Hellcat'in Sıfır'a karşı). Biz daha iyi dönüyorsak dönüş savaşı. Dönüşler yakınsa alçak ve
 * orta irtifada pervaneli uçak döner (109 pilotları dönüş farkı küçük rakiple döner, hızlarıyla kurtulurdu); jetler ve
 * 5,5 km üstü (ince havada herkesin dönüşü yarım dakikayı bulur; Almanya semalarında P-51 ve P-47) kendi doktrinine
 * göre, enerji doktrinliyse dal-vur.
 */
export function tacticVs(ac: Aircraft, opp: Aircraft): 'turn' | 'energy' {
  const s = ac.spec;
  const o = opp.spec;
  if (o.turnTime < s.turnTime * 0.88) return 'energy';
  if (s.turnTime < o.turnTime * 0.92) return 'turn';
  // İki jet: dal-vur ancak hız ya da tırmanış üstünlüğüyle ayrılık yaratır. Denk iki jetin ikisi de aynı hızla kaçıp
  // aynı hızla dalınca çatışma uzaklaşma ve tırmanışlarla geçiyordu (4'e 4'te koşuların yarısı düşürmesiz; zamanın
  // üçte biri ayrılmada; 2026-11-21, oyuncu bildirimi; ölçüm `tools/sim/jet_dalas`). Rakibi hem belirgin hızlı hem en az
  // onun kadar iyi dönen jet çatışmanın zamanını seçemez, dönüşe girmez, kendi doktrinini sürer: F-80 MiG-15'e dönüşte
  // karnenin dışına çıkıyordu (MiG payı %87 → %60, beklenen %70–90). Ölçüm (168 koşu): F-86–MiG-15 koşu başına düşürme
  // 0,79 → 1,62, sonuçsuz %32 → %7, F-86 payı %44 → %63 (beklenen %50–65). İkisini de dönüşe sokmak düşürmeyi üçe
  // katlıyor ama karneyi iki eşleşmede de bozuyordu.
  if (s.engine.kind === 'jet' && o.engine.kind === 'jet') {
    const edge = s.vMax > o.vMax * 1.08 || perfHere(ac, 'climb') > perfHere(opp, 'climb') * 1.25;
    const outclassed = o.vMax > s.vMax * 1.08 && o.turnTime <= s.turnTime;
    return edge || outclassed ? s.tactic : 'turn';
  }
  // Dönüşler yakın: jette ve 5,5 km üstünde uçağın kendi doktrini (hız ve tırmanış belirleyici), alçak ve orta
  // irtifada pervaneli dönüş savaşı
  return s.engine.kind === 'jet' || ac.pos.y > 5500 ? s.tactic : 'turn';
}

/** Başarım tablosundan bu irtifadaki değer (azami hız ya da tırmanış, m/s). */
function perfHere(ac: Aircraft, key: 'vmax' | 'climb'): number {
  // Yakıtı art yakıcıya yetmeyen pilot kuru güçteki başarımıyla hesap yapar
  const p = ac.spec.perfDry && !ac.burner.ok ? ac.spec.perfDry : ac.spec.perf;
  const col = p[key];
  const h = ac.pos.y;
  if (!p.alt.length) return key === 'vmax' ? ac.spec.vMax : ac.spec.climbRate;
  if (h <= p.alt[0]) return col[0];
  for (let i = 1; i < p.alt.length; i++) {
    if (h <= p.alt[i]) {
      const f = (h - p.alt[i - 1]) / (p.alt[i] - p.alt[i - 1]);
      return col[i - 1] + (col[i] - col[i - 1]) * f;
    }
  }
  return col[col.length - 1];
}

/** Bu irtifadaki azami hız (m/s). */
function vmaxHere(ac: Aircraft): number {
  return perfHere(ac, 'vmax');
}

/**
 * Bulunulan irtifalarda daha iyi tırmanıyor mu: deniz seviyesi değeri yanıltır (P-47 alçakta Fw 190'dan kötü,
 * 7 km'de turbo kompresörüyle belirgin iyi tırmanır).
 */
function outclimbsHere(ac: Aircraft, opp: Aircraft): boolean {
  return perfHere(ac, 'climb') > perfHere(opp, 'climb') * 1.1;
}

/**
 * Enerji koruyan manevrada çekilecek G. Dönülen her derecenin indüklenmiş sürükleme bedeli n²/√(n²−1) ile artar
 * (hızdan bağımsız): 1,4 G'de en az, 3 G'de ~%60 fazla, 7 G'de ~3,5 katı. Pilot azami G yerine ~3 G ile döner
 * (yüksekte sürdürülebilir G 1,5–2'ye düşünce onunla dönmek 180° için yarım dakikayı aşıyordu); itkisi bol uçak
 * hız kaybetmeden çekebildiği kadar.
 */
function energyG(ac: Aircraft): number {
  return clamp(Math.max(sustainedG(ac) * 1.15, 3), 1.5, Math.min(ac.spec.nMax, 4.5));
}

/**
 * Önden geçişin sonunda kopuş yönü: kutunun içinden geçen avcıya tüm nişancılar ateş eder, kademeli kutuda düz aşağı
 * dalan avcı alçak filonun burnuna giriyordu. ~540 km/sa'te avcı saniyede ancak ~18° döner; bu yüzden kopuş ~380 m'de
 * başlar ve burun 35–60° saptırılır (hedefin altına bas, üstünden aş ya da yana kay). Pilot bu yönlerden, gerçek
 * dönüş hızıyla önümüzdeki dört saniyede kutudaki uçaklara en uzak kalanı seçer (eşitlikte aşağı: hız kazandırır).
 */
function breakGap(ac: Aircraft, tgt: Aircraft, out: Vector3): void {
  const members = tgt.flight ? tgt.flight.members : [tgt];
  const v = Math.max(ac.speed, 100);
  const n = Math.min(ac.spec.nMax * 0.8, 5);
  const omega = (G * Math.sqrt(n * n - 1)) / v;
  // Uçağın yatay sağı ve buna dik "yukarısı"
  _r.crossVectors(ac.fwd, UP);
  if (_r.lengthSq() < 1e-4) _r.set(1, 0, 0);
  _r.normalize();
  _u.crossVectors(_r, ac.fwd).normalize();
  // Kendi tarafımız: hedefin yanında bulunduğumuz taraf (kutunun üstünden karşıya geçmeyiz)
  _p.subVectors(ac.pos, tgt.pos);
  const side = _p.dot(_r) >= 0 ? 1 : -1;
  let best = -Infinity;
  for (const [yawD, pitchD] of BREAK_DIRS) {
    const yaw = yawD * side * DEG;
    const pitch = pitchD * DEG;
    _d.copy(ac.fwd).multiplyScalar(dm.cos(yaw)).addScaledVector(_r, dm.sin(yaw)).multiplyScalar(dm.cos(pitch)).addScaledVector(_u, dm.sin(pitch)).normalize();
    const theta = Math.max(angleBetween(ac.fwd, _d), 1e-3);
    _p.copy(ac.pos);
    let minD = Infinity;
    for (let k = 1; k <= 16; k++) {
      const t = k * 0.25;
      const f = Math.min(1, (omega * t) / theta);
      _h.copy(ac.fwd).lerp(_d, f).normalize();
      _p.addScaledVector(_h, v * 0.25);
      for (const b of members) {
        if (!b.airborne) continue;
        b.velocity(_av);
        const d = dm.hypot3(b.pos.x + _av.x * t - _p.x, b.pos.y + _av.y * t - _p.y, b.pos.z + _av.z * t - _p.z);
        if (d < minD) minD = d;
      }
    }
    const score = Math.min(minD, 300) + (pitchD < 0 ? 12 : 0) + (yawD >= 0 ? 6 : 0);
    if (score > best) {
      best = score;
      out.copy(_d);
    }
  }
}

/** Kopuş adayları: [sapma (kendi tarafına +), yunuslama] derece. */
const BREAK_DIRS: [number, number][] = [
  [0, -35], [0, -60], [0, 25], [35, 0], [-35, 0], [30, -30], [-30, -30], [30, 20], [-30, 20], [50, -15], [-50, -15],
];
const _r = new Vector3();
const _u = new Vector3();
const _d = new Vector3();
const _h = new Vector3();
const _p = new Vector3();

/** Savunma taretlerinin toplam atış hızı (mermi/sn): B-17 ~120, B-25 ve B-29 ~67, He 111 ~42. */
function defensiveFire(spec: Aircraft['spec']): number {
  return spec.turrets.reduce((t, x) => t + x.gun.rate, 0);
}

/**
 * Jet savunmalı bombardıman uçağına dalıp geçer (hızını kesmeden yakından geçip uzaklaşır). 2026-11-21'e kadar yalnız ağır
 * savunmalı kutuya (saniyede ≥60 mermi: B-17, B-29) yapılıyordu; He 111 ve Ju 88'in arkasında jet hızını hedefinkine
 * indirip kuyruk nişancısının önünde oturuyordu: 4 Me 262 6 He 111'e saldırınca dördü de iki dakikada ağır hasar alıyordu.
 */
function jetSlashes(ac: Aircraft, tgt: Aircraft): boolean {
  return ac.spec.engine.kind === 'jet' && tgt.spec.role === 'bomber' && defensiveFire(tgt.spec) > 0 && !isCrippled(tgt);
}

/** Kafa kafaya üstünlük: rakibi düşürme hızımızın (ateş gücü / onun dayanıklılığı) onunkine oranı. */
function headOnEdge(ac: Aircraft, opp: Aircraft): number {
  const fp = (x: Aircraft) => x.guns.reduce((t, g) => t + g.rate * g.damage, 0);
  return Math.max(0.05, (fp(ac) / Math.max(opp.hpMax, 1)) / Math.max(fp(opp) / Math.max(ac.hpMax, 1), 1e-3));
}

/**
 * Dövüşte art yakıcı: kopuşta ve tırmanışta hep; dönerken ve yaklaşırken hız dövüş hızının (köşe hızının ~1,25 katı, rakipten 90 m/sn
 * fazlası) altındayken. Fazlası yalnız dönüş yarıçapını büyütür: Mach 1,3'te 5 G ile dönüş çapı 7 km'yi geçer.
 */
function fightBurner(ac: Aircraft, opp: Aircraft, cmd: FlyCommand, free: boolean): void {
  if (!ac.spec.engine.abKn) return;
  // Yanan alev sınırın biraz üstüne dek açık kalır: eşikte açılıp kapanmaz
  cmd.afterburner = free || ac.speed < Math.max(cornerSpeed(ac) * 1.25, opp.speed + 90) + (ac.burner.on ? 25 : 0);
}

/** Çok geniş dönen avcının (AircraftSpec.wideTurn) hedefe dönerken çektiği G ve bu dönüşün yarıçapı (m). */
const SLASH_G = 5.5;
function slashRadius(ac: Aircraft): number {
  const n = clamp(availableG(ac) * 0.85, 1.5, SLASH_G);
  return (ac.speed * ac.speed) / (G * Math.sqrt(n * n - 1));
}

function setPhase(brain: Brain, phase: 'attack' | 'extend' | 'climb'): void {
  brain.combat.phase = phase;
  brain.combat.phaseTime = 0;
  brain.combat.zoom = false;
}

/**
 * Uzaklaşma (enerji avcısı): G bırak, tam güç; rakip arkadaysa düz, değilse yumuşak dönüşle ondan uzaklaş. Hız azami
 * hızın altındaysa (irtifa varsa) sığ dalışla hızlan; takipçiden belirgin hızlıysa hızı irtifaya çevir (dikine
 * kopuş) ve hız düşene kadar sürdür (her saniye karar değiştiren tırmanış hız kazanmayı da önlüyordu).
 */
function extendFrom(ac: Aircraft, brain: Brain, opp: Aircraft, R: number, cmd: FlyCommand): void {
  const s = ac.spec;
  const cs = brain.combat;
  _tmp.subVectors(opp.pos, ac.pos).divideScalar(Math.max(R, 1));
  const behind = ac.fwd.dot(_tmp) < -0.2;
  let hx = behind ? ac.fwd.x : ac.fwd.x - _tmp.x * 0.5;
  let hz = behind ? ac.fwd.z : ac.fwd.z - _tmp.z * 0.5;
  const l = dm.hypot2(hx, hz) || 1;
  hx /= l;
  hz /= l;
  const vf = ac.speed / vmaxHere(ac);
  const agl = ac.pos.y - groundLevel(ac.pos.x, ac.pos.z);
  // Tepede kullanılabilir hız kalmalı (~azami hızın %70'i): çok yavaşlayan avcı takipçiyle aynı yavaşlıkta kalıyordu
  if (cs.zoom) cs.zoom = ac.speed > Math.max(opp.speed * 0.95, stallSpeed(ac) * 2) && vf > 0.7;
  else cs.zoom = behind && R > 900 && ac.speed > opp.speed * 1.1 && vf > 0.85;
  if (cs.zoom) {
    cmd.dir.set(hx * 0.75, 0.66, hz * 0.75);
    cmd.maxG = Math.min(3.5, s.nMax);
    brain.status = L('Enerji taktiği: hızını irtifaya çeviriyor', 'Energy tactics: trading speed for height');
  } else {
    // İrtifa enerji avcısının sermayesidir: takipçi atış menzilinin dışındayken alçalarak uzaklaşılmaz (savaşı
    // alçağa, ağır avcının zayıf, rakibin güçlü olduğu irtifaya taşıyordu); burada daha iyi tırmanıyorsa hızı
    // koruyarak tırmanır. Takipçi yaklaşıyorsa sığ dalışla hızlanır (ağır uçak dalışta daha çabuk hızlanır).
    let y = 0;
    if (R < 800 && opp.speed > ac.speed * 0.95 && agl > 1000) y = -0.2;
    else if (outclimbsHere(ac, opp) && vf > 0.8) y = vf > 0.92 ? 0.25 : 0.1;
    else if (vf < 0.8 && agl > 1500 && R < 1500) y = -0.08;
    cmd.dir.set(hx, y, hz);
    cmd.maxG = Math.min(2.5, energyG(ac));
    brain.status = L('Enerji taktiği: hızlanıp uzaklaşıyor', 'Energy tactics: extending away');
  }
}

/** Hedefe top nişanı (ön nişan + mermi düşüşü + takip hatası). Nişan hatasını döndürür. */
/** Nişanın hesaplanacağı silah: uzakta (300 m ötesi) yakına saklanan kısa cephaneli top değil, ateş eden silah. */
function aimGunAt(ac: Aircraft, R: number): GunSpec | null {
  if (R > 300) {
    for (let i = 0; i < ac.guns.length; i++) {
      const g = ac.guns[i];
      if (ac.gunAmmo[i] > 0 && !(g.caliber === 'cannon' && g.ammo / g.rate < 10)) return g;
    }
  }
  return ac.aimGun;
}

export function gunSolution(ac: Aircraft, brain: Brain, tgt: Aircraft, dt: number, out: Vector3): number {
  const R = Math.max(tgt.pos.distanceTo(ac.pos), 1);
  const gun = aimGunAt(ac, R)!;
  const cs = brain.combat;
  tgt.velocity(_tv);
  const bulletSpeed = gun.muzzleVel + ac.speed;
  let tof = R / bulletSpeed;
  _aim.copy(tgt.pos).addScaledVector(_tv, tof);
  tof = _aim.distanceTo(ac.pos) / bulletSpeed;
  _aim.copy(tgt.pos).addScaledVector(_tv, tof);
  _aim.y += 0.5 * G * tof * tof;
  out.subVectors(_aim, ac.pos).normalize();
  cs.aimNoiseTime -= dt;
  if (cs.aimNoiseTime <= 0) {
    cs.aimNoiseTime = 0.4 + rnd() * 0.6;
    const wounded = ac.damage.pilot === 1 ? 1.6 : 1;
    // Kafa kafaya: saniyede ~250 m kapanan hedefe nişan onda birkaç saniyelik, pilot çarpışma korkusuyla erken kırar
    _tmp.subVectors(ac.pos, tgt.pos).normalize();
    const facing = tgt.fwd.dot(_tmp) > 0.6 ? 1.8 : 1;
    // Kritik Mach üstünde gövde yalpalar (MiG-15 Mach 0,86'dan sonra burnunu sağa sola salar): nişan bozulur
    const buffet = ac.spec.supersonic ? 1 : 1 + 8 * Math.max(0, machOf(ac) - ac.spec.mcrit);
    const k = (wounded * facing * buffet * ac.mods.aimMul * ac.belt.aim) / ac.skill;
    // Takip titremesi (arkadan atışta küçük) + öndelik tahmini hatası (sapmalı atışta büyür): savaşta pilotların
    // çoğu öndeliği yanlış kestirdi; jiroskoplu nişangâh (aimMul) ikisini de azaltır
    const mag = 0.6 * DEG * k * rnd();
    cs.aimNoiseGoal.set(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).setLength(mag);
    _tmp.subVectors(tgt.pos, ac.pos).normalize();
    const lead = angleBetween(_tmp, out);
    if (lead > 1e-3) {
      _tmp.subVectors(out, _tmp).normalize().multiplyScalar(lead * (rnd() - 0.5) * 0.5 * k);
      cs.aimNoiseGoal.add(_tmp);
    }
  }
  cs.aimNoise.lerp(cs.aimNoiseGoal, 1 - dm.exp(-dt * 3));
  out.add(cs.aimNoise).normalize();
  const err = angleBetween(ac.fwd, out);
  // Radarlı nişangâh: pilot burnu öndelik noktasının dönüş hızıyla birlikte taşır. Yalnız açı hatasına göre dönen pilot, görüş
  // çizgisi hızlı kayarken noktanın hep birkaç derece gerisinde kalır (F-100D hedefe 1° tutuyor, öndelikten 3–4° sapıyordu)
  if (ac.spec.radarSight && R < 1800) {
    _ffL.subVectors(tgt.pos, ac.pos).divideScalar(R);
    tgt.velocity(_ffV).sub(ac.velocity(_ffA));
    _ffV.addScaledVector(_ffL, -_ffV.dot(_ffL)).divideScalar(R * (2.4 + 0.6 * ac.skill));
    out.add(_ffV.clampLength(0, 0.14)).normalize();
  }
  return err;
}

/** Nişan konisi içindeyse ateş. */
function tryFire(ac: Aircraft, brain: Brain, tgt: Aircraft, aimErr: number, R: number, headOn: boolean): boolean {
  const gun = ac.aimGun;
  if (!gun || !ac.gunArmed) return false;
  if (headOn && brain.combat.headOnShoot === false) return false;
  // Ateş açma mesafesi pilota bağlı: acemi uzaktan (çoğu ıskalar), usta yakına sokulup açar (savaşta tipik 200–400 m)
  // Uzaktan ateş topu (50 mm MK 214 A): bombardıman uçağına nişancıların menzili (~750 m) dışından, topun menzil sınırında açılır
  const standoff = !!gun.standoff && tgt.spec.role === 'bomber';
  const open = standoff ? gun.range : Math.min(gun.range, (200 + 250 / ac.skill) * (ac.spec.radarSight ? 1.35 : 1));
  // Kafa kafaya avcıya pencere kısa. Büyük bombardıman uçağına önden saldırıda atış ~700 m'de açılır: ~250 m/sn
  // yaklaşmada ateş penceresi zaten iki saniyeyi bulmaz
  const fireRange = headOn ? (tgt.spec.role === 'bomber' ? Math.min(gun.range, Math.max(open, 700)) : open * (ac.spec.wideTurn ? 1.25 : 0.65)) : open;
  const cone = Math.max(2.5 * DEG, dm.atan2(tgt.spec.size * 1.2, R));
  if (R < fireRange && !(headOn && R < 150) && aimErr < cone) {
    brain.fireGuns = true;
    brain.aimRange = headOn ? 0 : R;
    return true;
  }
  return false;
}

/**
 * Uzaktan ateş saldırısı (50 mm MK 214 A, Me 262 A-1a/U4): bombardıman uçağına nişancıların menzili dışından ateş edilir,
 * kutunun içine girilmez. Avcı hedefin arkasına, kutunun yanından dolanarak geçer; arkadan yaklaşırken gazı kısıp
 * yaklaşma hızını ~45 m/sn'ye indirir (ateş penceresi uzasın: saniyede 2,5 mermi), topun menzilinde ateş açar ve
 * nişancı menziline girmeden kopar (dönüş sırasında ~100 m daha yaklaşılır, pay ona göre). Kopuş kutudan yana doğru
 * sert dönüştür; uzaklaşınca yeniden arkaya geçilir. Gaz ayarını döndürür.
 */
function standoffAttack(ac: Aircraft, brain: Brain, tgt: Aircraft, R: number, closure: number, ata: number, tailAspect: number, cmd: FlyCommand): number {
  const cs = brain.combat;
  if (cs.phase === 'climb') setPhase(brain, 'attack');
  if (cs.phase === 'extend') {
    // İlk saniyelerde seçilen yöne kır, sonra yatayda uzaklaş (uzun alçalış irtifayı boşa harcar)
    if (cs.phaseTime < 6) cmd.dir.copy(cs.boxDir);
    else cmd.dir.set(cs.boxDir.x, 0, cs.boxDir.z).normalize();
    cmd.maxG = Math.min(cmd.maxG, ac.spec.nMax * 0.8);
    brain.status = L('Uzaktan atış: nişancı menzilinin dışına kopuyor', 'Stand-off attack: breaking away outside the gunners’ range');
    if ((R > 2400 && cs.phaseTime > 5) || cs.phaseTime > 30) setPhase(brain, 'attack');
    return 1;
  }
  _tmp.set(tgt.fwd.x, 0, tgt.fwd.z);
  if (_tmp.lengthSq() < 1e-4) _tmp.set(0, 0, 1);
  _tmp.normalize();
  const reach = tgt.spec.turrets.reduce((m, t) => Math.max(m, t.gun.range), 0) * 1.1;
  if (R < reach + 150 && cs.phaseTime > 1) {
    // Kopuş: bombardıman rotasına dik ve biraz geriye, kutunun ortasına göre bulunduğumuz yana sert dönüş, hafif alçalarak.
    // (Önden geçişin 35–60°'lik kopuşu burada yetmez: arkadan gelen avcı kutuya çapraz girip yan uçakların dibinden geçiyordu)
    let cx = tgt.pos.x;
    let cz = tgt.pos.z;
    if (tgt.flight) {
      let n = 0;
      cx = 0;
      cz = 0;
      for (const m of tgt.flight.members) {
        if (!m.airborne) continue;
        cx += m.pos.x;
        cz += m.pos.z;
        n++;
      }
      cx = n ? cx / n : tgt.pos.x;
      cz = n ? cz / n : tgt.pos.z;
    }
    const lat = (ac.pos.x - cx) * -_tmp.z + (ac.pos.z - cz) * _tmp.x;
    const side = Math.abs(lat) > 60 ? Math.sign(lat) : ac.id % 2 ? 1 : -1;
    cs.boxDir.set(-_tmp.z * side - _tmp.x * 0.35, -0.12, _tmp.x * side - _tmp.z * 0.35).normalize();
    setPhase(brain, 'extend');
    cmd.dir.copy(cs.boxDir);
    return 1;
  }
  if (tailAspect < 0.5) {
    // Hedefin 2,2 km arkasına: önde ya da yandayken kutunun 2,5 km yanından dolan, arkaya geçtikçe yanal pay sıfırlanır
    const along = (ac.pos.x - tgt.pos.x) * _tmp.x + (ac.pos.z - tgt.pos.z) * _tmp.z;
    const lat = (ac.pos.x - tgt.pos.x) * -_tmp.z + (ac.pos.z - tgt.pos.z) * _tmp.x;
    const off = (lat >= 0 ? 1 : -1) * 2500 * clamp((along + 2200) / 1500, 0, 1);
    _aim.set(tgt.pos.x - _tmp.x * 2200 - _tmp.z * off, tgt.pos.y + 50, tgt.pos.z - _tmp.z * 2200 + _tmp.x * off);
    cmd.dir.subVectors(_aim, ac.pos).normalize();
    cmd.maxG = Math.min(cmd.maxG, energyG(ac));
    cmd.liftUse = 0.85;
    brain.status = `${L('Uzaktan atış: arkasına geçiyor', 'Stand-off attack: getting behind')} (${tgt.callsign})`;
    return 1;
  }
  cmd.dir.copy(ata < 30 * DEG ? _aimDir : _los);
  cmd.liftUse = 0.85;
  brain.status = `${L('Uzaktan atış: arkadan yaklaşıyor', 'Stand-off attack: closing from astern')} (${tgt.callsign})`;
  return R < 4000 ? clamp(0.75 - (closure - 45) * 0.02, 0.35, 1) : 1;
}

function offensive(ac: Aircraft, brain: Brain, tgt: Aircraft, world: World, dt: number, cmd: FlyCommand): void {
  const s = ac.spec;
  // Uzaktan ateş topu kutunun en yakın uçağına ateş eder: menzil ve kopuş, kutunun bize bakan kenarına göre ölçülür
  // (asıl hedef kutunun önündeyken arkadaki uçakların nişancı menziline giriliyordu)
  if (ac.aimGun?.standoff && tgt.spec.role === 'bomber' && tgt.flight) {
    let best = tgt.pos.distanceToSquared(ac.pos);
    for (const m of tgt.flight.members) {
      if (!m.airborne || m.status !== 'flying') continue;
      const d2 = m.pos.distanceToSquared(ac.pos);
      if (d2 < best) {
        best = d2;
        tgt = m;
      }
    }
  }
  if (!ac.guns.length) return;
  const cs = brain.combat;
  cs.phaseTime += dt;
  // Güdümlü füzesi olan avcı uygun hedefe önce füzeyle saldırır (geçişten sonra uzaklaşırken değil; yoldaki füzesini hep izler)
  if ((cs.phase === 'attack' || brain.ir.shotId >= 0) && missileRun(ac, brain, tgt, world, dt, cmd)) {
    cs.phaseTime = Math.min(cs.phaseTime, 2);
    return;
  }

  // Hedefi füzeye uygun değilken önünde kuyruğunu gösteren başka bir düşman varsa önce ona atar
  if (tgt.pos.distanceToSquared(ac.pos) > 1100 * 1100 && missileSnap(ac, brain, world, dt, cmd)) return;

  // Karşıdan gelen, düz uçan bombardıman uçağı: 2. nesil ya da füzeli jet yanından açılıp arkasına dolanır (ai/intercept.ts). Önünden
  // geçip dönen, uzaklaşan hedefi yüz saniye kovalıyordu
  if (cs.phase === 'attack' && (s.climbRun || ac.missileCount > 0) && tgt.spec.role !== 'fighter' && !tgt.santa && Math.abs(tgt.n) < 1.8) {
    _rel.subVectors(tgt.pos, ac.pos);
    const d = _rel.length();
    if (d > 1800 && d < 30000 && tgt.fwd.dot(_rel) < 0.4 * d && sternTurn(ac, tgt.id, tgt.pos, tgt.velocity(_tv), ac.missileCount > 0 ? 2600 : 3200, brain.stern, cmd)) {
      cs.phaseTime = Math.min(cs.phaseTime, 2);
      cmd.afterburner = cmd.burnerDash = d > 5000;
      cmd.minAlt = 220;
      brain.status = `${L('Hedefin yanından arkasına dolanıyor', 'Swinging around behind the target')}: ${tgt.callsign} (${(d / 1000).toFixed(1)} km)`;
      return;
    }
  }

  _rel.subVectors(tgt.pos, ac.pos);
  const R = Math.max(_rel.length(), 1);
  // Saldırı süresi yaklaşma sırasında işlemez (süre sınırı uzayan dönüş savaşından kopmak içindir; uzaktan gelen
  // hedefe yaklaşırken saldırı atış menziline girmeden kesiliyordu)
  if (cs.phase === 'attack' && R > 1500) cs.phaseTime = Math.min(cs.phaseTime, 2);
  _los.copy(_rel).divideScalar(R);
  tgt.velocity(_tv);
  ac.velocity(_av);
  const closure = _av.dot(_los) - _tv.dot(_los);
  const ata = angleBetween(ac.fwd, _los);
  // Hedefin kuyruğuna göre konumumuz: >0 arkasındayız, <0 bize doğru geliyor
  const tailAspect = tgt.fwd.dot(_los);
  const headOn = tailAspect < -0.6;
  const aimErr = gunSolution(ac, brain, tgt, dt, _aimDir);

  // Dal-vur-tırman ancak enerji üstünlüğüyle işe yarar (irtifa + hız). Eşit enerjide dönüş savaşı.
  const eAdv = ac.pos.y - tgt.pos.y + (ac.speed * ac.speed - tgt.speed * tgt.speed) / (2 * G);
  // Savunmasız hedefe (hasarlı, mermisiz, toplam enerjisi düşük ve yavaş) enerji taktiği gerekmez: doğrudan bitir.
  // Tırmanışın tepesinde yavaşlamış ama üstte olan hedef savunmasız değildir.
  const tactic = tacticVs(ac, tgt);
  // Enerji avcısı için de: dalışlara kırılarak hızını tüketmiş, aşağıda kalmış hedef artık kaçamaz
  // Taretleri ateş eden ağır savunmalı bombardıman uçağı jet için savunmasız değildir (2026-11-18): avcı silahı yok diye
  // savunmasız sayılınca Me 262 dalıp geçme saldırısını hiç yapmıyor, kutunun arkasında yavaşlayıp kuyruk nişancılarının
  // önünde oturuyordu (4 jet 9 B-17'ye koşu başına 19 mermi atıp 2,4 jet kaybediyordu)
  const slashTarget = jetSlashes(ac, tgt) && tgt.turrets.some((t) => t.ammo > 0);
  const helpless = !slashTarget && (isCrippled(tgt) || !tgt.armed || (tactic !== 'energy' && tgt.speed < ac.speed * 0.6 && eAdv > 300) ||
    (tgt.speed < stallSpeed(tgt) * 1.5 && eAdv > 600));
  const prefersEnergy = tactic === 'energy' || s.vMax > tgt.spec.vMax * 1.15;
  const outturned = tgt.spec.turnTime < s.turnTime * 0.92;
  // Ağır savunmalı bombardıman kutusuna önden saldırı (Luftwaffe, 1943 sonrası): arkadan giren avcıyı kutunun onlarca
  // makinelisi ~15 sn'de düşürüyordu. Avcı kutunun yanından, etkili menzil dışında öne geçer ve karşıdan gelir: önden
  // daha az silah bakar, yaklaşma hızı nişancıya zaman bırakmaz, mermiler kokpite ve motorlara gelir. Koldan kopmuş
  // hasarlı bombardıman uçağı arkadan bitirilir. (Yavaşlık burada savunmasızlık değildir: bombardıman uçağı hep yavaştır)
  // (Jet önden dolanmaz: Me 262 kutuya arkadan, 250 km/sa fazla hızla dalıp geçerdi — nişancıya yine zaman kalmaz)
  const fortress = tgt.spec.role === 'bomber' && defensiveFire(tgt.spec) >= 60 && s.vMax > tgt.spec.vMax * 1.12 && s.engine.kind !== 'jet' &&
    tgt.turrets.some((t) => t.ammo > 0) && !isCrippled(tgt) && !tgt.brain.detached;
  const energyFighter = !fortress && !helpless && prefersEnergy && (eAdv > 250 || cs.phase === 'extend' || cs.phase === 'climb' || (outturned && ac.speed > tgt.speed * 1.05));
  // Enerji avcısı eşit irtifada dönüş savaşına girmez: daha iyi tırmanıyorsa önce irtifa kazanır, sonra dalar
  const outclimbs = outclimbsHere(ac, tgt);
  const goodShot = tailAspect > 0.5 && R < 1000 && ata < 25 * DEG;
  // Enerji avcısı saldırısını yapar, hedefi geçince dönüşe girmez: dikine çekip irtifaya çevirir (daha iyi
  // tırmanıyorsa) ya da hızla uzaklaşır. Eşit irtifada, uzaktayken önce irtifa kazanır.
  // Geçiş: hedefi aştık (yakında burun hedeften saptı ya da ara açılıyor). Arkasında yakın durmak geçiş değildir:
  // yakın atış mesafesi tam orasıdır (kısa cephaneli top ~300 m'de açar)
  const passedNow = (R < 350 && (closure < -5 || ata > 50 * DEG)) || (closure < -5 && R < 900 && ata > 60 * DEG);
  // Dal-vur'un ön koşulu irtifa üstünlüğüdür: hedefin belirgin üstünde değilken (ve yakın atış fırsatı yokken) saldırıya
  // girilmez, önce irtifa kazanılır (daha iyi tırmanıyorsa tırmanış, değilse hızlanıp hızı irtifaya çevirme). Aynı
  // irtifadan yatay yaklaşan enerji avcısını dönüş avcısı burnunu çevirip kafa kafaya karşılıyordu.
  const dh = ac.pos.y - tgt.pos.y;
  if (prefersEnergy && !helpless && cs.phase === 'attack' && !goodShot && cs.phaseTime > 1) {
    // 2. nesil jet bombardıman uçağından uzaklaşarak tırmanmaz: hedef dönmüyor, yoluna gidiyor; ondan 90 sn uzaklaşan avcı bir daha
    // yetişemiyordu. Peşinde tırmanır
    const chase = s.climbRun && tgt.spec.role !== 'fighter';
    if (passedNow && eAdv < 400) setPhase(brain, outclimbs && !chase ? 'climb' : 'extend');
    else if (eAdv < 150 && outclimbs && R > 1800 && closure < 5 && !chase) setPhase(brain, 'climb');
  }
  // Kafa kafaya geçiş kararı: çoğu avcı pilotu karşılıklı ateş yerine yana açılıp kuyruğa dönmeye çalışır
  if (headOn && R < 2600) {
    if (cs.headOnShoot === null) {
      // Avcıya karşı kafa kafaya atış kumardır: çoğu pilot kaçındı. Ateş gücü (rakibi düşürme hızı) ve sağlamlık
      // üstünlüğü olan daha istekliydi (P-47'nin sekiz 12,7 mm'si ve önündeki büyük radyal motor).
      // Geniş dönen avcı (F-104) arkaya sığmaz: önünden ya da yanından geçerken eldeki tek atışı kullanır
      const bold = fortress ? 1 : tgt.spec.role !== 'fighter' || s.wideTurn ? 0.85 : clamp(0.1 + 0.12 * ac.skill + 0.15 * dm.log(headOnEdge(ac, tgt)), 0.05, 0.6);
      cs.headOnShoot = rnd() < bold;
      cs.leadSide = rnd() < 0.5 ? -1 : 1;
    }
  } else if (!headOn) cs.headOnShoot = null;
  // Usta pilot G sınırına ve tutunma kaybının eşiğine daha çok yaklaşır
  cmd.maxG = s.nMax * clamp(0.8 + 0.15 * ac.skill, 0.85, 1);
  // Saldıran pilot sarsıntı eşiğinin hemen altında döner (kaldırmanın ~%95'i); tutunmanın kıyısına yalnız savunmada
  // (kırılma dönüşü) gidilir
  cmd.liftUse = 0.95;
  cmd.turnGain = 2.4 + 0.6 * ac.skill;
  cmd.minAlt = COMBAT_AGL;
  cmd.speed = null;
  cmd.wep = true;
  fightBurner(ac, tgt, cmd, cs.phase !== 'attack' || R > 4000);
  // Rakibin arkasında top menziline giren pilot yaklaşıyorsa birazdan gaz kısacaktır: alevi hiç yakmaz
  if (!ac.burner.on && R < 1300 && closure > (R < 700 ? 0 : 20) && tailAspect > 0) cmd.afterburner = false;
  let throttle = 1;

  // Uzaktan ateş topu, nişancıları ateş edebilen bombardıman uçağına: kendi düzeniyle saldırır (savunmasız hedefe olağan saldırı)
  if (ac.aimGun?.standoff && ac.gunArmed && tgt.spec.role === 'bomber' && tgt.turrets.some((t) => t.ammo > 0)) {
    throttle = standoffAttack(ac, brain, tgt, R, closure, ata, tailAspect, cmd);
  } else if (energyFighter && cs.phase === 'climb') {
    // Hızı koruyarak tırman: azami hıza yakınken tırmanış açısı, hız düştükçe yataya geç (en iyi tırmanma hızına
    // kadar yavaşlayan avcı, peşindeki dönüş avcısına kolay hedef oluyordu). Hedef arkadaysa düz git, değilse
    // yumuşakça uzaklaş: sert dönüş enerji yakar.
    const vf = ac.speed / vmaxHere(ac);
    const behind = ac.fwd.dot(_los) < -0.2;
    let hx = behind ? ac.fwd.x : ac.fwd.x - _los.x * 0.4;
    let hz = behind ? ac.fwd.z : ac.fwd.z - _los.z * 0.4;
    const l = dm.hypot2(hx, hz) || 1;
    hx /= l;
    hz /= l;
    _tmp.subVectors(ac.pos, tgt.pos).normalize();
    const tgtPointing = angleBetween(tgt.fwd, _tmp) < 45 * DEG;
    const zoom = vf > 0.92;
    cmd.dir.set(hx, zoom ? 0.45 : vf > 0.82 ? 0.22 : vf > 0.72 ? 0.08 : -0.03, hz);
    cmd.maxG = Math.min(2.5, s.nMax);
    brain.status = L('Enerji taktiği: hızını koruyarak tırmanıyor', 'Energy tactics: climbing, keeping speed');
    if (dh > 800 || eAdv > 1100 || cs.phaseTime > 70) setPhase(brain, 'attack');
    else if (!zoom && R < 2000 && tgtPointing) setPhase(brain, 'extend');
  } else if (energyFighter && cs.phase === 'extend') {
    const wasZoom = cs.zoom;
    extendFrom(ac, brain, tgt, R, cmd);
    // Takipçi arkada ve burnu bize dönükken geri dönülmez (dönüş uzun sürer, takipçi köşeyi keser): hız üstünlüğüyle
    // ara açılır. Takipçi vazgeçince ya da ara yeterince açılınca saldırıya dön; dikine kopuş bitince aşağıdakine dal.
    const behind = ac.fwd.dot(_los) < -0.2;
    _tmp.subVectors(ac.pos, tgt.pos).normalize();
    const pursued = behind && angleBetween(tgt.fwd, _tmp) < 45 * DEG && R < 3500;
    const zoomDone = wasZoom && !cs.zoom && eAdv > 300;
    const back = s.wideTurn ? Math.max(2400, 1.9 * slashRadius(ac)) : 2400;
    if ((R > back && cs.phaseTime > 5 && !pursued) || cs.phaseTime > 60 || (zoomDone && (!s.wideTurn || R > back * 0.6))) setPhase(brain, 'attack');
  } else {
    const tgtTurning = tgt.n > 3;
    // Önden saldırı üç adımda: (0) kutunun yanından, nişancı menzili dışında 6 km öne geç (yandaki mesafe bir dönüş
    // çapı: geri dönüş avcıyı tam bombardıman rotasına getirir); (1) dönüp karşıdan gel, ~450 m'de ateş; (2) geçişte
    // dönmeden aşağı dalarak kop (dönen avcı kutunun tüm nişancılarına yan verir), sonra yeniden öne geç
    let along = 0;
    let lat = 0;
    let bhx = 0;
    let bhz = 1;
    let side = 1;
    if (!fortress) cs.boxRun = 0;
    else {
      _tmp.set(tgt.fwd.x, 0, tgt.fwd.z);
      if (_tmp.lengthSq() < 1e-4) _tmp.set(0, 0, 1);
      _tmp.normalize();
      bhx = _tmp.x;
      bhz = _tmp.z;
      along = (ac.pos.x - tgt.pos.x) * bhx + (ac.pos.z - tgt.pos.z) * bhz;
      lat = (ac.pos.x - tgt.pos.x) * -bhz + (ac.pos.z - tgt.pos.z) * bhx;
      side = lat >= 0 ? 1 : -1;
      // Yandaki mesafe kutunun bizim taraftaki kenarından ölçülür (hedef kutunun öbür kanadında olabilir)
      let edge = 0;
      if (tgt.flight) {
        for (const m of tgt.flight.members) {
          if (!m.airborne) continue;
          const lm = (m.pos.x - tgt.pos.x) * -bhz + (m.pos.z - tgt.pos.z) * bhx;
          if (lm * side > edge * side) edge = lm;
        }
      }
      const latE = lat - edge;
      const v = Math.max(ac.speed, 110);
      const nT = energyG(ac);
      const span = clamp((2 * v * v) / (G * Math.sqrt(nT * nT - 1)) + 400, 1600, 3200);
      const parallel = (ac.fwd.x * bhx + ac.fwd.z * bhz) / (dm.hypot2(ac.fwd.x, ac.fwd.z) || 1);
      cs.boxTime += dt;
      // Geçiş biter: hedefi aştı, ~380 m'ye geldi (çarpışmamak ve kutunun içinden geçmemek için kopuş, bkz. breakGap)
      // ya da karşıdan çıktı (yandan geçen avcı kutunun tüm yan silahlarına hedef olur)
      if (cs.boxRun === 1 && (along < -150 || R < 380 || (tailAspect > -0.3 && R < 900) || cs.boxTime > 45)) {
        cs.boxRun = 2;
        cs.boxTime = 0;
        breakGap(ac, tgt, cs.boxDir);
      } else if (cs.boxRun === 2 && cs.boxTime > 8) {
        cs.boxRun = 0;
        cs.boxTime = 0;
      } else if (cs.boxRun === 0 && ((along > 4500 && latE * side > span * 0.5 && latE * side < span * 1.7 && parallel > 0.3) ||
        (along > 3000 && parallel < -0.6 && Math.abs(lat) < 1500) || (cs.boxTime > 240 && along > 1500))) {
        // (Kutunun önünden ona doğru gelen avcı doğrudan saldırır; uzun süre yanda uygun yeri tutturamayan, önde olduğu
        // yerden saldırır. Arkadaki avcı için geçiş "hedefi aştı" sayılıp hemen bitiyordu)
        cs.boxRun = 1;
        cs.boxTime = 0;
      }
      if (cs.boxRun === 0) {
        const ahead = Math.min(along + 3000, 6000);
        const off = edge + span * side;
        _aim.set(tgt.pos.x + bhx * ahead - bhz * off, tgt.pos.y + 100, tgt.pos.z + bhz * ahead + bhx * off);
      }
    }
    if (fortress && cs.boxRun === 0) {
      cmd.dir.subVectors(_aim, ac.pos).normalize();
      cmd.maxG = Math.min(cmd.maxG, energyG(ac));
      cmd.liftUse = 0.85;
      brain.status = `${L('Bombardıman kutusu: önden saldırı için öne geçiyor', 'Bomber box: moving ahead for a head-on pass')} (${tgt.callsign})`;
    } else if (fortress && cs.boxRun === 2) {
      cmd.dir.copy(cs.boxDir);
      cmd.maxG = Math.min(cmd.maxG, s.nMax * 0.8);
      brain.status = L('Bombardıman kutusu: geçişten sonra aşağı kopuyor', 'Bomber box: diving away after the pass');
    } else if (fortress && R > 1300 && ata > 30 * DEG) {
      // Karşıya dönüş: hız kaybetmeden (dönüş çapı yandaki mesafeye göre hesaplandı)
      cmd.dir.copy(_los);
      cmd.maxG = Math.min(cmd.maxG, energyG(ac));
      cmd.liftUse = 0.85;
      brain.status = `${L('Bombardıman kutusu: karşıdan saldırıya dönüyor', 'Bomber box: turning in for a head-on attack')} (${tgt.callsign})`;
    } else if (energyFighter && eAdv > 250 && R > (slashTarget ? 2800 : 1500) && tailAspect < 0.35 && !(s.wideTurn && tgt.spec.role === 'fighter')) {
      // Dal-vur için arkaya dönüş: hedefin 1,5 km arkasına, irtifayı koruyarak. Jet bombardıman kutusuna 3,2 km arkadan
      // girer: 1,5 km'de dönerken kutunun arka uçaklarının nişancı menzilindeydi, ateş edemeden ağır
      // hasar alıp dönüyordu
      _tmp.set(tgt.fwd.x, 0, tgt.fwd.z);
      if (_tmp.lengthSq() < 1e-4) _tmp.set(0, 0, 1);
      _tmp.normalize();
      _aim.copy(tgt.pos).addScaledVector(_tmp, slashTarget ? -3200 : ac.missileCount > 0 ? -2400 : -1500);
      cmd.dir.set(_aim.x - ac.pos.x, 0, _aim.z - ac.pos.z).normalize();
      // İrtifa üstünlüğü yetmiyorsa giderken hızı koruyarak tırman (dalış için yükseklik)
      if (dh < 800) {
        const vf = ac.speed / vmaxHere(ac);
        cmd.dir.y = vf > 0.85 ? 0.25 : vf > 0.75 ? 0.12 : 0;
      }
      cmd.maxG = Math.min(3, s.nMax, energyG(ac));
      cmd.liftUse = 0.85;
      brain.status = L(`Dal-vur: ${tgt.callsign} arkasına dönüyor`, `Boom and zoom: turning onto ${tgt.callsign}'s tail`);
    } else if (R > 1300) {
      cmd.dir.copy(ata < 30 * DEG ? _aimDir : _los);
      // Uzaktaki hedefe dönerken acele yok: tutunma eşiğinde çekilmez (vrille riski). Üstteki hedefe tırmanış açısı
      // hız payıyla sınırlı: tutunma hızının kıyısında asılı kalan takipçi (yüksekte Fw 190) hem vrilleye giriyor
      // hem de üstteki rakibe kolay hedef oluyordu.
      cmd.liftUse = 0.85;
      const vs = stallSpeed(ac);
      cmd.dir.normalize();
      cmd.dir.y = Math.min(cmd.dir.y, clamp((ac.speed / vs - 1.45) * 0.8, 0, 0.7));
      // Uzaktaki, belirgin üstteki hedefe tırmanış hızını koruyarak çıkar (ai/intercept.ts)
      if (s.climbRun && R > 2500) jetClimb(cmd.dir, ac, tgt.pos.y);
      if (energyFighter) {
        // Enerji avcısı uzaktaki hedefe dönerken hız yakmaz (azami G'li 180° dönüş ~700 m enerji yüksekliği
        // yakıyordu): ~3 G ile döner; hızlıysa tırmanarak döner, irtifada saklanan hız dalışta geri gelir
        cmd.maxG = Math.min(cmd.maxG, s.wideTurn ? SLASH_G : energyG(ac));
        if (ata > 60 * DEG && ac.speed > vmaxHere(ac) * 0.85) cmd.dir.y = Math.max(cmd.dir.y, 0.3);
      }
      // Hedef dönüş çemberimizin içinde kaldı: burun hiçbir zaman ona gelmez, çevresinde boşuna daire çizilir. Uzaklaşıp yeniden gelir
      if (s.wideTurn && tgt.spec.role === 'fighter' && ata > 75 * DEG && R < 1.7 * slashRadius(ac)) setPhase(brain, 'extend');
      brain.status = `${L('Hedefe yaklaşıyor', 'Closing on target')}: ${tgt.callsign}`;
    } else if (!energyFighter && R < 450 && closure > 35 && ata > 12 * DEG && tailAspect > 0.3) {
      // (Enerji avcısı hızlı geçişte ateş eder, geçince dikine uzaklaşır; yo-yo dönüş savaşçısının işidir)
      // Aşırı yaklaşma: hedefin arkasına (gecikmeli) nişan al ve düzlem dışına tırman
      _tmp.copy(tgt.pos).addScaledVector(_tv, -1.0);
      cmd.dir.subVectors(_tmp, ac.pos).normalize();
      cmd.dir.y += 0.4;
      // Enerji avcısı (özellikle jet: motoru yavaş toparlanır) gaz kesmez, hızını yukarı çevirir
      throttle = energyFighter ? 1 : 0.25;
      brain.status = L('Aşırı yaklaşma riski: yüksek yo-yo', 'Overshoot risk: high yo-yo');
    } else if (headOn && R < 230 && closure > 60) {
      // Çarpışmadan kaçın: sağa kır (iki taraf da sağa kırınca "sol sola" geçerler)
      _tmp.crossVectors(ac.fwd, ac.upv);
      cmd.dir.copy(ac.fwd).addScaledVector(_tmp, 0.9).addScaledVector(ac.upv, 0.25);
      brain.status = L('Kafa kafaya: çarpışmamak için kır', 'Head-on: breaking to avoid a collision');
    } else if (headOn && cs.headOnShoot === false && R > 350 && energyFighter) {
      // Enerji avcısı öne dönüşe girmez (dönüş savaşını başlatır, hız yakar): hafif yukarıdan geçer, geçişte uzaklaşır
      cmd.dir.copy(_los);
      cmd.dir.y += 0.2;
      cmd.maxG = Math.min(cmd.maxG, energyG(ac));
      brain.status = L('Kafa kafaya: yukarıdan geçiş', 'Head-on: passing above');
    } else if (headOn && cs.headOnShoot === false && R > 350) {
      // Öne dönüş: yana açıl, geçişte karşının arkasına dönebilecek yer bırak
      _tmp.crossVectors(_los, UP).normalize().multiplyScalar(cs.leadSide);
      cmd.dir.copy(_los).addScaledVector(_tmp, 0.55);
      cmd.dir.y += 0.12;
      cmd.liftUse = 0.85;
      brain.status = L('Kafa kafaya: yana açılıp öne dönüş', 'Head-on: offsetting, then turning in');
    } else if (headOn) {
      cmd.dir.copy(_aimDir);
      brain.status = L('Kafa kafaya geçiş', 'Head-on pass');
    } else if (tgtTurning && R > 650 && closure < 15 && ata < 70 * DEG && ac.pos.y > tgt.pos.y - 200) {
      // Alçak yo-yo: dönüşün içine ve biraz aşağı dalarak hız kazan, mesafeyi kapat
      cmd.dir.copy(_aimDir);
      cmd.dir.y -= 0.35;
      brain.status = L('Alçak yo-yo: dönüşün içine dal', 'Low yo-yo: diving inside the turn');
    } else if (ata > 60 * DEG) {
      cmd.dir.copy(_los);
      brain.status = L('Dönüş savaşı: burnu hedefe çevir', 'Turn fight: pulling the nose onto the target');
    } else {
      cmd.dir.copy(_aimDir);
      brain.status = L('Önden takip (lead pursuit)', 'Lead pursuit');
    }
    // Atış mesafesini koru: kanat silahları yakınsama mesafesi civarında (~200 m) en etkili; çok yakına sokulan
    // avcının kanat mermileri hedefin iki yanından geçer
    const wingGuns = ac.guns.some((g) => g.mount === 'wing' || g.mount === 'root');
    const keep = wingGuns ? CONVERGENCE * 0.8 : 150;
    // Jet ağır savunmalı bombardıman kutusuna hızını kesmeden dalar, yakından geçip uzaklaşır (Me 262: nişancının
    // izleyemeyeceği yaklaşma hızı; kuyruk nişancısının önünde yavaşlayıp oturmak ölümdü)
    const slashing = jetSlashes(ac, tgt);
    // Art yakıcılı jet rakibin yanından karşılıklı geçerken gazı kısmaz (geçiş hızı işe yarar, alev iki saniyede sönüp yeniden yanıyordu)
    if (R < 800 && !energyFighter && !(headOn && fortress) && !(s.engine.abKn && tailAspect < 0.2)) throttle = Math.min(throttle, clamp(0.55 + (R - keep) / 600 - closure * 0.008, 0.15, 1));
    else if (energyFighter && !slashing && R < keep * 2 && tailAspect > 0.3) throttle = Math.min(throttle, clamp(0.55 + (R - keep) / 400 - closure * 0.01, 0.2, 1));
    // Enerji avcısı arkadan saldırıda yaklaşma hızını sınırlar (≈150 km/sa): çok hızlı gelen ateş edecek zaman bulamaz.
    // Jetin motoru yavaş toparlandığı için gazı daha erken ve az keser.
    else if (energyFighter && !slashing && tailAspect > 0.3 && R < 1800 && closure > 45) throttle = s.engine.kind === 'jet' ? 0.65 : 0.5;
    // Hava frenli jet kuyruğa gelirken fazla hızını frenle atar, motorun devrini düşürmez (gaz verince 5 sn beklemesin). Yakınlaştıkça
    // istenen fark azalır: 1 km'de ~90, 500 m'de ~35 m/sn. Fren yokken F-100D 160 m/sn farkla gelip iki saniyede geçiyordu.
    if (s.airBrake > 0 && !slashing && tailAspect > 0.25 && R < 2200 && R > keep && ata < 50 * DEG) {
      const want = clamp((R - 180) * 0.11, 20, 160);
      // Art yakıcı burada ancak yetişemezken gerekir: hedefe zaten yaklaşan pilot yakmaz, yakmışsa istenen farka gelince bırakır (yoksa
      // alev ve fren sırayla açılıp kapanıyordu)
      if (closure > want * (ac.burner.on ? 0.9 : 0.25)) cmd.afterburner = false;
      if (closure > want) {
        throttle = Math.min(Math.max(throttle, 0.6), 0.8);
        cmd.airBrake = closure > want * 1.15 && ac.speed > stallSpeed(ac) * 1.5;
      }
    }
    if (energyFighter) {
      const passed = R < 90 || (R < 200 && ata > 40 * DEG) || (closure < -5 && R < 700 && ata > 80 * DEG) || (slashing && R < 220);
      // Süre sınırı (uzayan dönüş savaşından kopmak için) arkadan yaklaşırken işlemez: 3 km'den yaklaşma ~20 sn
      // sürüyor ve saldırı tam atış menziline girmeden kesiliyordu
      const chasing = tailAspect > 0.3 && closure > 0 && ata < 45 * DEG;
      if ((passed && cs.phaseTime > 2) || (cs.phaseTime > 20 && !chasing)) setPhase(brain, 'extend');
    }
  }
  // Tırmanışın tepesinde dönüş (wingover): burun ufkun altına düşürülerek dönülür; tırmanış açısını koruyarak dönen
  // uçak tutunma hızına kadar yavaşlıyordu
  if (energyFighter && cs.phase === 'attack' && ac.fwd.y > 0.3 && ac.speed < vmaxHere(ac) * 0.75) {
    cmd.dir.y = Math.min(cmd.dir.y, -0.25);
  }
  // Enerji yönetimi: tutunma hızına yaklaşınca burun aşağı, G bırak, hız kazan
  if (ac.speed < stallSpeed(ac) * 1.25 && ac.pos.y - groundLevel(ac.pos.x, ac.pos.z) > COMBAT_AGL + 100) {
    cmd.maxG = Math.min(cmd.maxG, 1.4);
    cmd.dir.y = Math.min(cmd.dir.y, -0.2);
    throttle = 1;
    brain.status = L('Hız çok düştü: burun aşağı, hız kazanıyor', 'Too slow: nose down, regaining speed');
  }
  cmd.throttle = throttle;
  // Önden geçişte liderin yanından gelen kanat adamı bombardıman uçağını tam karşıdan değil ~50° açıyla görür: bu da
  // önden saldırıdır, ateş erken açılır (yoksa 450 m'de açıp 380 m'de kopuyor, hiç ateş edemiyordu)
  const frontal = headOn || (fortress && cs.boxRun === 1 && tailAspect < -0.3);
  if (tryFire(ac, brain, tgt, aimErr, R, frontal)) brain.status = `${L('Ateş!', 'Firing!')} ${tgt.callsign} — ${Math.round(R)} m`;
}

function defensive(ac: Aircraft, brain: Brain, threat: Aircraft, world: World, dt: number, cmd: FlyCommand): void {
  const s = ac.spec;
  const cs = brain.combat;
  _rel.subVectors(threat.pos, ac.pos);
  const R = Math.max(_rel.length(), 1);
  _los.copy(_rel).divideScalar(R);
  cmd.maxG = s.nMax * clamp(0.82 + 0.15 * ac.skill, 0.85, 1);
  cmd.turnGain = 4;
  cmd.throttle = 1;
  cmd.speed = null;
  cmd.wep = true;
  cmd.minAlt = COMBAT_AGL;
  fightBurner(ac, threat, cmd, cs.phase !== 'attack');

  const vCorner = cornerSpeed(ac);
  const tactic = tacticVs(ac, threat);
  // Düz kaçış ancak ara açılabiliyorsa: takipçi atış menzilindeyken (≈600 m) hız farkı arayı onlarca saniyede açar,
  // o sürede vurulur (Bf 109'lar en çok "hız avantajıyla kopma" sırasında düşürülüyordu)
  const canOutrun = R > 600 || ac.speed > threat.speed * 1.12;
  const faster = canOutrun && ((s.vMax > threat.spec.vMax * (tactic === 'energy' ? 1.05 : 1.15) && ac.speed > threat.speed * 0.9) ||
    (ac.speed > threat.speed * 1.2 && R > 500));
  const crippled = isCrippled(ac);
  const agl = ac.pos.y - groundLevel(ac.pos.x, ac.pos.z);
  // Eksi G kaçışı: takipçinin motoru eksi G'de susar (şamandıralı karbüratör), bizimki susmaz
  const negG = (threat.spec.engine.floatCarb ?? 0) >= 1 && !(s.engine.floatCarb ?? 0) && agl > 1300 && R < 1100 && s.role === 'fighter';
  // Yakındaki takipçiden ilk kaçış eksi G dalışıdır (Bf 109'un Spitfire I, Hurricane ve I-16'ya karşı klasik kaçışı);
  // eskiden "hızlıysan kaç" kuralı önce geldiği için hiç kullanılmıyordu
  const negGFirst = negG && R < 800;
  // Tırmanarak kopma: belirgin tırmanma üstünlüğü ve yeterli hız
  threat.velocity(_tv);
  const threatClosure = _tv.dot(_los) * -1 - ac.fwd.dot(_los) * -ac.speed;
  const climbAway = tactic === 'energy' && perfHere(ac, 'climb') > perfHere(threat, 'climb') * 1.15 && R > 450 && ac.speed > s.vStall * 1.7 &&
    threatClosure < 12 && threat.pos.y < ac.pos.y + 150;
  // Dönüşte yenik enerji avcısı dönüşe girmez, tam güçle dalarak uzaklaşır (gerekirse sonra avantajla döner)
  const diveAway = tactic === 'energy' && agl > 900 && R > 350 && threat.spec.turnTime < s.turnTime * 1.02;
  // Zikzakla kaçış: dalacak irtifası kalmamış, bu irtifada belirgin hızlı uçak dönüş avcısıyla dönmez, kırılmaz (ikisi
  // de hızını eritir, daha iyi dönen takipçi eşit hızda arkasına yerleşir): tam güç ve düşük G'yle hız farkını açar,
  // nişanı bozmak için küçük yön değişimleri yapar. 109 E alçakta Hurricane'e 1'e 1'de 24'e 8 yeniliyordu. Yalnız
  // takipçi çok daha iyi dönüyorsa (dönüşleri yakınsa eski manevralar daha iyi: Fw 190 P-38'den böyle kaçamıyordu) ve
  // tek motorluda (ağır Bf 110 Hurricane'den kaçamaz, savunma çemberine girerdi)
  const runWeave = !negG && !diveAway && R < 1000 && s.engines === 1 && threat.spec.turnTime < s.turnTime * 0.9 &&
    vmaxHere(ac) > vmaxHere(threat) * 1.06 && ac.speed > threat.speed * 0.85;
  if (crippled) {
    // Hasarlı: eve doğru dalışla kaç
    const base = world.nearestAirbase(ac.team, ac.pos, (b) => b.usable);
    if (base) _home.copy(base.s.pos);
    else _home.copy(ac.pos).addScaledVector(_los, -5000);
    const hx = _home.x - ac.pos.x;
    const hz = _home.z - ac.pos.z;
    const l = dm.hypot2(hx, hz) || 1;
    cmd.dir.set(hx / l - _los.x * 0.6, -0.15, hz / l - _los.z * 0.6);
    brain.status = L('Hasarlı: savaştan kopuyor', 'Damaged: disengaging');
  } else if (runWeave) {
    let hx = ac.fwd.x;
    let hz = ac.fwd.z;
    // Takipçi arkada değilse ondan uzaklaşan yöne dön
    if (ac.fwd.dot(_los) > -0.3) {
      hx -= _los.x;
      hz -= _los.z;
    }
    const l = dm.hypot2(hx, hz) || 1;
    hx /= l;
    hz /= l;
    cs.jinkTime -= dt;
    if (cs.jinkTime <= 0) {
      cs.jinkTime = 1 + rnd() * 0.8;
      cs.leadSide = -cs.leadSide;
    }
    // ±15° zikzak; yere yakın değilse hafif alçalarak hızlan
    const a = 0.27 * cs.leadSide;
    const c = dm.cos(a);
    const sn = dm.sin(a);
    cmd.dir.set(hx * c - hz * sn, agl > 400 ? -0.06 : 0.02, hx * sn + hz * c);
    cmd.maxG = Math.min(2.5, s.nMax);
    cmd.liftUse = 0.8;
    brain.status = L('Savunma: zikzakla kaçış (hız farkını açıyor)', 'Defensive: weaving away (using its speed edge)');
    if (tactic === 'energy' && cs.phase === 'attack') setPhase(brain, 'extend');
  } else if (negGFirst) {
    cmd.dir.set(ac.fwd.x * 0.35, -0.94, ac.fwd.z * 0.35);
    cmd.allowPush = true;
    cmd.forcePush = true;
    cmd.maxG = s.nMax * 0.8;
    brain.status = L('Savunma: eksi G ile dalış (karbüratörlü takipçi izleyemez)', 'Defensive: negative-G dive (a carbureted chaser cannot follow)');
    if (tactic === 'energy' && cs.phase === 'attack') setPhase(brain, 'extend');
  } else if (faster) {
    // Takipçi şu an daha hızlıysa yatay kaçış işe yaramaz: irtifa varsa dik dalışla hızlan (ağır, az sürüklemeli
    // uçak dalışta daha çabuk hızlanır — Fw 190, P-47, Bf 109'un klasik kaçışı; pilot Vne'de dalışı yataylaştırır,
    // dalış sınırı düşük takipçi izleyemez). Değilse taarruzdaki uzaklaşmanın aynısı: hızlan, ara açılınca dikine kop.
    const steep = threat.speed > ac.speed * 0.97 && agl > 2000 && R < 700 && !cs.zoom;
    if (steep) {
      const hx = -_los.x;
      const hz = -_los.z;
      const l = dm.hypot2(hx, hz) || 1;
      cmd.dir.set(hx / l, -0.55, hz / l);
      cmd.maxG = s.nMax * 0.75;
      brain.status = L('Savunma: dik dalışla kopma', 'Defensive: steep dive to break away');
    } else {
      extendFrom(ac, brain, threat, R, cmd);
      brain.status = cs.zoom ? L('Savunma: hızını irtifaya çeviriyor', 'Defensive: zoom climbing') : L('Savunma: hız avantajıyla kopma', 'Defensive: escaping on speed');
    }
    // Tehdit geçince taarruz uzaklaşmayla sürer (hemen geri dönüp takipçinin önüne girmez)
    if (tactic === 'energy' && cs.phase === 'attack') {
      const z = cs.zoom;
      setPhase(brain, 'extend');
      cs.zoom = z;
    }
  } else if (negG) {
    // Burnu itip dik dalış: takipçi ancak yarım tonozla izleyebilir, o arada mesafe açılır
    cmd.dir.set(ac.fwd.x * 0.35, -0.94, ac.fwd.z * 0.35);
    cmd.allowPush = true;
    cmd.forcePush = true;
    cmd.maxG = s.nMax * 0.8;
    brain.status = L('Savunma: eksi G ile dalış (karbüratörlü takipçi izleyemez)', 'Defensive: negative-G dive (a carbureted chaser cannot follow)');
  } else if (diveAway && !climbAway) {
    const hx = -_los.x;
    const hz = -_los.z;
    const l = dm.hypot2(hx, hz) || 1;
    cmd.dir.set(hx / l, agl > 1800 ? -0.6 : -0.3, hz / l);
    cmd.maxG = s.nMax * 0.7;
    brain.status = L('Savunma: dalarak uzaklaşıyor', 'Defensive: diving away');
    if (cs.phase === 'attack') setPhase(brain, 'extend');
  } else if (climbAway) {
    // Hafif sarmal tırmanış: daha kötü tırmanan takipçi nişanı tutamaz
    _tmp.crossVectors(_los, UP).normalize();
    cmd.dir.copy(ac.fwd).addScaledVector(_tmp, 0.25);
    cmd.dir.y = ac.speed > s.vStall * 2.2 ? 0.75 : 0.45;
    cmd.maxG = s.nMax * 0.7;
    brain.status = L('Savunma: tırmanarak kopma', 'Defensive: climbing away');
  } else if (ac.speed < vCorner * 0.7 && ac.pos.y - groundLevel(ac.pos.x, ac.pos.z) > 1200) {
    cmd.dir.set(ac.fwd.x, -0.9, ac.fwd.z);
    brain.status = L('Savunma: dalışla hız kazan', 'Defensive: diving for speed');
  } else if (s.role === 'bomber') {
    // Bombardıman uçağı manevra yapmaz, nişancılar savunur
    return;
  } else {
    cmd.dir.copy(_los);
    cmd.dir.y = clamp(cmd.dir.y, -0.3, 0.25);
    brain.status = L('Savunma: kırılma dönüşü', 'Defensive: break turn');
  }

  // Saldırgan nişan aldıysa kaçamak manevra
  _tmp.copy(_los).negate();
  const threatAta = angleBetween(threat.fwd, _tmp);
  cs.jinkTime -= dt;
  if (R < 900 && threatAta < 8 * DEG && !runWeave && !(negG && R > 250) && !(climbAway && R > 600) && !(diveAway && R > 500) && !(faster && R > 400)) {
    if (cs.jinkTime <= 0) {
      cs.jinkTime = 0.6 + rnd() * 0.9;
      cs.jinkDir.set(rnd() - 0.5, (rnd() - 0.5) * 0.7, rnd() - 0.5);
      cs.jinkDir.addScaledVector(ac.fwd, -cs.jinkDir.dot(ac.fwd));
      if (cs.jinkDir.lengthSq() < 1e-6) cs.jinkDir.copy(ac.upv);
      cs.jinkDir.normalize();
    }
    cmd.dir.copy(ac.fwd).addScaledVector(cs.jinkDir, 2);
    brain.status = L('Savunma: kaçamak manevra (jink)', 'Defensive: jinking');
  }
}

/**
 * Kanat adamı koruma doktrini: lidere saldıran varsa ona saldır; yoksa liderin arkasında
 * savaş açılımında kal ve liderin hedefine fırsat atışı yap.
 */
export function coverCommand(ac: Aircraft, brain: Brain, lead: Aircraft, world: World, dt: number, cmd: FlyCommand): void {
  // Lideri tehdit eden düşman
  let attacker: Aircraft | null = null;
  let bestD = 2500;
  for (const e of world.aircraft) {
    if (e.team === ac.team || !e.airborne || e.brain.target !== lead) continue;
    const d = e.pos.distanceTo(lead.pos);
    if (d < bestD) {
      bestD = d;
      attacker = e;
    }
  }
  if (!attacker && missileSnap(ac, brain, world, dt, cmd)) return;
  if (attacker && ac.armed) {
    brain.target = attacker;
    offensive(ac, brain, attacker, world, dt, cmd);
    if (!brain.fireGuns) brain.status = `${L('Lideri koruyor', 'Covering the leader')}: ${attacker.callsign}`;
    return;
  }
  // Bombardıman kutusuna önden saldırıda çift (ve dörtlü) yan yana girer: lider karşıya dönünce kanat adamı da kendi
  // geçişini yapar, kopuştan sonra yeniden liderin yanına döner
  const cs = brain.combat;
  const lb = lead.brain.combat.boxRun;
  if (lb !== cs.boxLead) {
    cs.boxLead = lb;
    // Kanat adamı ancak kendisi de kutunun önündeyse katılır (gerideyse geçişi anında bitiyordu)
    const lt1 = lead.brain.target;
    const ahead = lt1 ? (ac.pos.x - lt1.pos.x) * lt1.fwd.x + (ac.pos.z - lt1.pos.z) * lt1.fwd.z : 0;
    if (lb === 1 && cs.boxRun === 0 && ahead > 1500) {
      cs.boxRun = 1;
      cs.boxTime = 0;
    }
  }
  const lt0 = lead.brain.target;
  if (cs.boxRun > 0 && lt0 && lt0.airborne && ac.armed) {
    brain.target = lt0;
    offensive(ac, brain, lt0, world, dt, cmd);
    if (cs.boxRun > 0) return;
  }
  // Savaş açılımı: liderin arka-yan-üstü
  _tmp.set(lead.fwd.x, 0, lead.fwd.z);
  if (_tmp.lengthSq() < 1e-4) _tmp.set(0, 0, -1);
  _tmp.normalize();
  const side = ac.slot % 4 === 1 ? -1 : 1;
  _aim.copy(lead.pos).addScaledVector(_tmp, -260).add(_av.set(-_tmp.z * side * 180, 80, _tmp.x * side * 180));
  _aim.addScaledVector(_tmp, 320);
  cmd.dir.subVectors(_aim, ac.pos);
  cmd.speed = null;
  // Art yakıcılı jet yerini bulunca alevi beklemeden kesmez (ai/burner.ts: 0,45'in altı hemen keser)
  cmd.throttle = clamp(0.75 + (_aim.distanceTo(ac.pos) - 300) / 800, ac.spec.engine.abKn ? 0.5 : 0.3, 1);
  // Lideri art yakıcıyla uzaklaşan kanat adamı da yakar
  cmd.afterburner = lead.engine.afterburner || cmd.throttle >= 1;
  cmd.maxG = ac.spec.nMax * 0.85;
  cmd.turnGain = 2.5;
  cmd.minAlt = COMBAT_AGL;
  brain.status = `${L('Lideri koruyor', 'Covering the leader')} (${lead.callsign})`;
  const lt = lead.brain.target;
  if (lt && lt.airborne && ac.armed) {
    const R = lt.pos.distanceTo(ac.pos);
    const err = gunSolution(ac, brain, lt, dt, _aimDir);
    if (tryFire(ac, brain, lt, err, R, lt.fwd.dot(_los.subVectors(lt.pos, ac.pos).normalize()) < -0.6)) {
      brain.status = `${L('Fırsat atışı', 'Snap shot')}: ${lt.callsign}`;
    }
  }
}
