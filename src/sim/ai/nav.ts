import type { Vector3 } from 'three';
import type { Aircraft } from '../aircraft/aircraft';
import { ridgeAlong } from '../aircraft/pilot';
import { climbGradient, stallSpeed } from '../aircraft/flightModel';
import { groundLevel } from '../terrain';
import { pillarList } from '../pillars';
import { PILLAR_HM_TOP } from '../pillarShapes';
import { clamp } from '../../core/math';
import * as dm from '../dmath';

// Tırmanış gücüne göre engel (2026-12-03, Kanyonlar herkese açılmadan önce; ölçüm tools/sim/harita_alcak): arazi takibi
// 1,2–2,6 km, seyir 1,5–4 km ileriye bakıyordu. Yüklü He 111 alçakta %3–4 ile tırmanır: 150 m'lik sırtı aşmak 4–5 km ister;
// geç tırmanan ağır uçak tutunma hızına düşüp yamaca çarpıyordu (Anakara'da alçak He 111 kolunda 10 uçuşta 18 kaza). İnce
// kaya sütunu ise tırmanışla hiç aşılamaz, yanından geçilmeli. Şimdi: her uzaklıkta "zemin + pay − oraya dek tırmanılabilecek"
// en büyüğü şimdi gereken irtifadır (uzaktaki sırt erken tırmanış ister); tırmanışla yetişilemeyen engelin yanından geçilir.

/** Güvenle sayılan tırmanış eğimi: tam güçtekinin %70'i (hız tutturma ve dönüş payı). */
function safeGrad(ac: Aircraft): number {
  return Math.max(0, climbGradient(ac) * 0.7);
}

/**
 * needAlong'un yan çıktıları: gereken irtifayı belirleyen (en kötü) örneğin uzaklığı; near içindeki en yüksek zemin ve çizginin
 * kendi üstündeki gereken irtifa (yanından geçilen sütun sayılmaz: hedef irtifa bunlardan, dolaşma kararı dönüş değerinden).
 */
let worstAt = 0;
let ridgeNear = 0;
let needLine = 0;

/** Kaya sütunlarına yan pay (m): kolun yanındaki kanat adamları ve dönüş yayı da geçsin; çizgi örneklemesi ince sütunu ıskalar. */
const PILLAR_SIDE = 300;

/**
 * Bu yönde önümüzdeki her engeli 0 payla aşmak için şimdi gereken irtifa (her uzaklıkta zemin − oraya dek tırmanılabilecek;
 * pay çağıranda eklenir). Kaya sütunları çizgiden PILLAR_SIDE yana dek sayılır.
 */
function needAlong(x: number, z: number, hx: number, hz: number, far: number, step: number, grad: number, near: number): number {
  let need = groundLevel(x, z);
  ridgeNear = need;
  worstAt = 0;
  for (let s = step; s <= far; s += step) {
    const g = groundLevel(x + hx * s, z + hz * s);
    if (s <= near && g > ridgeNear) ridgeNear = g;
    const n = g - s * grad;
    if (n > need) {
      need = n;
      worstAt = s;
    }
  }
  needLine = need;
  for (const p of pillarList()) {
    const e = p.r * Math.max(p.ax, 1 / p.ax);
    const dx = p.x - x;
    const dz = p.z - z;
    const along = dx * hx + dz * hz;
    if (along < -e || along > far + e) continue;
    const side = Math.abs(dx * hz - dz * hx) - e;
    if (side > PILLAR_SIDE) continue;
    const top = p.base + p.tall * PILLAR_HM_TOP;
    const s = Math.max(along - e, 0);
    const n = top - s * grad;
    if (side <= 0) {
      if (s <= near && top > ridgeNear) ridgeNear = top;
      if (n > needLine) needLine = n;
    }
    if (n > need) {
      need = n;
      worstAt = s;
    }
  }
  return need;
}

/** Dolaşma adayları: istenen yönden sapma açıları (rad). */
const AROUND = [0.3, -0.3, 0.6, -0.6, 1.0, -1.0, 1.5, -1.5, 2.2, -2.2];
let aroundX = 0;
let aroundZ = 0;

/** Bundan çok sapan dolaşma hedeften uzaklaşmaktır: dönerken engelin üstüne de tırmanılır (yoksa kapalı vadide dönüp durur). */
const AROUND_MAX = 1.0;
/** Çağıranın hedef irtifayı çekeceği gereken irtifa (pay dahil; −∞: tırmanma yok). */
let aroundNeed = -Infinity;

/**
 * İstenen yön (hx, hz; gereken irtifası direct, needAlong'dan) tırmanışla pay kadar aşılabiliyor mu. 0: evet. 1: hayır,
 * aşılabilen yönlerden uçağın burnuna en yakınına dön (aroundX/Z); AROUND_MAX'tan çok sapıyorsa dönerken istenen yönün
 * engeline de tırman (aroundNeed). 2: hiçbiri aşamıyor, aroundX/Z yönünde aroundNeed'e tırman: engel yakınsa (imminent m) en
 * alçak yön, uzaksa istenen yön. Kaya kümesinin ortasındaki hedefe böyle varılır (tırmanmadan dönen sürümde Ju 87 kolu
 * hedefin 3–6 km çevresinde 20 dk döndü). worstAt'i direct'in çağrısından okur.
 */
function avoidAround(
  ac: Aircraft, hx: number, hz: number, far: number, step: number, grad: number, margin: number, imminent: number, direct: number,
): 0 | 1 | 2 {
  const y = ac.pos.y;
  if (direct + margin <= y) return 0;
  const blockedAt = worstAt;
  let fx = ac.fwd.x;
  let fz = ac.fwd.z;
  const fl = dm.hypot2(fx, fz) || 1;
  fx /= fl;
  fz /= fl;
  let best = -Infinity;
  let bestAng = 0;
  let lowest = direct + margin;
  let lx = hx;
  let lz = hz;
  for (const ang of AROUND) {
    const c = dm.cos(ang);
    const s = dm.sin(ang);
    const ax = hx * c - hz * s;
    const az = hx * s + hz * c;
    const need = needAlong(ac.pos.x, ac.pos.z, ax, az, far, step, grad, 0) + margin;
    if (need <= y) {
      // Burna yakın olan (dönüşü az, aynı yöne sürer: iki yan arasında gidip gelmez); istenen yöne yakınlık küçük pay
      const score = ax * fx + az * fz - Math.abs(ang) * 0.15;
      if (score > best) {
        best = score;
        bestAng = ang;
        aroundX = ax;
        aroundZ = az;
      }
    } else if (need < lowest) {
      lowest = need;
      lx = ax;
      lz = az;
    }
  }
  if (best > -Infinity) {
    aroundNeed = Math.abs(bestAng) > AROUND_MAX ? direct + margin : -Infinity;
    return 1;
  }
  if (blockedAt > imminent) {
    lx = hx;
    lz = hz;
    lowest = direct + margin;
  }
  aroundX = lx;
  aroundZ = lz;
  aroundNeed = lowest;
  return 2;
}

/**
 * Yatay yön + hedef irtifadan (deniz seviyesi) uçuş yönü üretir.
 * Tırmanış açısı hıza göre sınırlanır; yavaş uçak tırmanmaya zorlanıp tutunma kaybına girmez.
 * terrainMargin > 0 ise hedef irtifa, önümüzdeki sırtın en az bu kadar üstüne çekilir. ahead: tırmanış gücüne göre uzağa
 * bakar, aşılamayan engelin yanından geçer (intikal ve dönüş yolları; bkz. routeTo). İniş paterni ve bekleme çemberi
 * kullanmaz: pistin ötesindeki tepe son yaklaşmadaki uçağı yoldan çıkarmasın.
 */
export function headingWithAlt(
  out: Vector3, ac: Aircraft, hx: number, hz: number, alt: number, gain = 0.0012, terrainMargin = 250, ahead = false,
): Vector3 {
  if (dm.hypot2(hx, hz) < 1e-3) {
    hx = ac.fwd.x;
    hz = ac.fwd.z;
  }
  const l = dm.hypot2(hx, hz) || 1;
  hx /= l;
  hz /= l;
  if (terrainMargin > 0 && ahead) {
    const look = clamp(ac.speed * 25, 1500, 4000);
    const grad = safeGrad(ac);
    // Varış noktasının (l: verilen yön vektörünün boyu) ötesindeki tepe sayılmaz: üsse dönen bombardıman pistin arkasındaki
    // sırt yüzünden yüksekte kalmasın
    const far = Math.max(look, Math.min(ac.speed * 60, l + 1500, 7000));
    const need = needAlong(ac.pos.x, ac.pos.z, hx, hz, far, 250, grad, look);
    let ridge = ridgeNear;
    let line = needLine;
    const mode = avoidAround(ac, hx, hz, far, 250, grad, 60, 2500, need);
    if (mode) {
      hx = aroundX;
      hz = aroundZ;
      needAlong(ac.pos.x, ac.pos.z, hx, hz, far, 250, grad, look);
      ridge = ridgeNear;
      line = Math.max(needLine, aroundNeed - 60);
    }
    alt = Math.max(alt, ridge + terrainMargin, line + terrainMargin);
  } else if (terrainMargin > 0) {
    const look = clamp(ac.speed * 25, 1500, 4000);
    alt = Math.max(alt, ridgeAlong(ac.pos.x, ac.pos.z, hx, hz, look, 250) + terrainMargin);
  }
  const vs = stallSpeed(ac);
  const energy = clamp((ac.speed - vs * 1.3) / (vs * 0.9), 0, 1);
  // Bombardıman uçağı en çok ~7° ile alçalır: 18° ile dalan ağır uçak hızlanıp hedef irtifanın yüzlerce metre altına taşıyor,
  // sonra yeniden tırmanıyordu (2026-11-24, oyuncu bildirimi: Lancaster 1.200 m'lik bekleme irtifasına 5 km'den inerken 355 m'ye düştü)
  const slope = clamp((alt - ac.pos.y) * gain, ac.spec.role === 'bomber' ? -0.12 : -0.32, 0.36 * energy);
  return out.set(hx, slope, hz).normalize();
}

/**
 * İntikal ve dönüş yolu: headingWithAlt, tırmanış gücüne göre uzağa bakar ve aşılamayan engelin yanından geçer. (hx, hz)
 * varış noktasına giden vektör (boyu uzaklık: ötesindeki engel sayılmaz).
 */
export function routeTo(out: Vector3, ac: Aircraft, hx: number, hz: number, alt: number): Vector3 {
  return headingWithAlt(out, ac, hx, hz, alt, 0.0012, 250, true);
}

/**
 * Arazi takibi: önümüzdeki sırtların üzerinden agl kadar yüksekte uç.
 * Kontur uçuşu: doğrudan rota yüksek bir sırta çıkıyorsa, rotadan fazla sapmadan daha alçak vadiye kay.
 */
export function terrainFollow(out: Vector3, ac: Aircraft, hx: number, hz: number, agl: number, contour = true): Vector3 {
  const dist = dm.hypot2(hx, hz);
  let l = dist || 1;
  hx /= l;
  hz /= l;
  const look = clamp(ac.speed * 14, 1200, 2600);
  let ridge = ridgeAlong(ac.pos.x, ac.pos.z, hx, hz, look, 200);
  if (contour) {
    for (const ang of [-0.45, 0.45, -0.25, 0.25]) {
      const c = dm.cos(ang);
      const s = dm.sin(ang);
      const ax = hx * c - hz * s;
      const az = hx * s + hz * c;
      const r = ridgeAlong(ac.pos.x, ac.pos.z, ax, az, look, 200);
      // Daha alçak bir koridor anlamlı fark yaratıyorsa ona yönel
      if (r < ridge - 90 - Math.abs(ang) * 200) {
        ridge = r;
        hx = hx * 0.35 + ax * 0.65;
        hz = hz * 0.35 + az * 0.65;
        l = dm.hypot2(hx, hz) || 1;
        hx /= l;
        hz /= l;
      }
    }
  }
  // Tırmanış gücüne göre uzak engel (ağır uçak erken tırmanır); tırmanışla aşılamayanın (sütun, dik yamaç) yanından geç
  const grad = safeGrad(ac);
  const far = Math.max(look, Math.min(ac.speed * 60, dist + 1500, 7000));
  const need = needAlong(ac.pos.x, ac.pos.z, hx, hz, far, 200, grad, look);
  let line = needLine;
  const mode = avoidAround(ac, hx, hz, far, 200, grad, agl * 0.4, 2000, need);
  if (mode) {
    hx = aroundX;
    hz = aroundZ;
    needAlong(ac.pos.x, ac.pos.z, hx, hz, far, 200, grad, look);
    ridge = ridgeNear;
    line = Math.max(needLine, aroundNeed - agl * 0.4);
  }
  const near = ridgeAlong(ac.pos.x, ac.pos.z, hx, hz, Math.min(look, ac.speed * 6), 200);
  const target = Math.max(ridge + agl * 0.9, near + agl, line + agl * 0.9);
  return headingWithAlt(out, ac, hx, hz, target, 0.004, 0);
}

/** Bir merkez etrafında saat yönünde daire çizme yönü. */
export function orbitDir(out: Vector3, ac: Aircraft, center: Vector3, radius: number, alt: number): Vector3 {
  const rx = ac.pos.x - center.x;
  const rz = ac.pos.z - center.z;
  const d = dm.hypot2(rx, rz) || 1;
  const nx = rx / d;
  const nz = rz / d;
  const k = clamp((radius - d) / radius, -1, 1) * 1.5;
  return headingWithAlt(out, ac, -nz + nx * k, nx + nz * k, alt);
}

/** Yatay mesafe. */
export function dist2(a: { x: number; z: number }, b: { x: number; z: number }): number {
  return dm.hypot2(a.x - b.x, a.z - b.z);
}
