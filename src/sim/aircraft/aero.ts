// Aerodinamik ve motor formülleri. Uçuş modeli, performans türetimi (azami hız, tırmanış, tavan)
// ve arayüz grafikleri aynı fonksiyonları kullanır; ekranda yazan hız uçağın gerçekten uçtuğu hızdır.
//
//  Kaldırma:  L = q·S·CL, q = ½ρV². Kullanılabilir G = q·S·CLmax / W  → yükseklerde ve ağır yükte azalır.
//  Sürükleme: D = q·S·(Cd0 + K·CL² + ΔCd_dalga),  K = 1/(π·e·AR)
//  Dalga sürüklemesi (Lock kuralı): kritik Mach üstünde ΔCd ≈ 20·(M − Mkr)⁴, kanat tipine göre tavanlı.
//  Pistonlu motor: kritik irtifaya kadar ~sabit güç, üstünde yoğunlukla düşer (σ oranının üssü, lapse); pervane
//  itkisi T = η·P / V. Jet itkisi σ^lapse ile düşer. lapse, belgelenmiş servis tavanı olan uçaklarda o tavana göre
//  ayarlanır (specs.ts): yükseklikteki pervane verimi kaybını ve eski jetlerin irtifa zaafını da içine alır.
//  Pervane verimi yüksek Mach'ta (kanat ucu sıkışması) düşer: pervaneli uçak dalışta ses hızına yaklaşamaz.
//  Jet: itki ≈ T0·σ^0.75·(1 − 0,3·M + 0,45·M²): hava girişi direnci net itkiyi orta hızlarda statik değerin altına
//  indirir, yüksek Mach'ta dinamik basınç toparlar. Motor devri gecikmeli (erken jetlerde gaz tepkisi yavaş).
//  Art yakıcılı jet (J57 sınıfı) ses üstünde uçtuğu için ayrı eğri: takılı itki (hava girişi kaybıyla) kuru 1 − 0,32·M + 0,25·M²,
//  art yakıcıyla 1 − 0,15·M + 0,19·M². 11 km'ye dek σ^lapse, sabit sıcaklıklı stratosferde σ ile doğru orantılı (yoksa azami Mach irtifayla
//  büyüyüp 15 km'de Mach 1,8'i buluyordu). Mach 1'in üstünde sabit ağızlı hava girişinin önündeki dik şok basıncı yer: 1 − 0,28·(M − 1)²
//  (Mach 1,4'te 0,96, 1,8'de 0,82, 2'de 0,72). F-100D ve F8U-2'nin belgelenen tırmanış ve azami hızları bu eğriyle tutuyor.

import type { AircraftSpec } from './specs';
import type { ModEffects } from '../mods';
import { RHO0, logSigma, sigma, soundSpeed } from '../atmosphere';
import { G, smoothstep } from '../../core/math';
import * as dm from '../dmath';

/**
 * Pervanenin alçak hız itki sınırı (m/s): T = ηP / (v⁴ + v1⁴)^¼. Durağan itki ηP/v1; v1'in üstünde itki hızla ideal
 * ηP/v'ye yaklaşır (100 m/s'de %95). Eski √(v² + v1²) geçişi fazla yumuşaktı: tırmanış hızlarında (75–100 m/s)
 * itkiyi %15–25 eksik veriyor, verim tavanda olsa da ağır avcıların (P-47, P-51, Hellcat) ve Hurricane'in
 * tırmanışı gerçeğin çok altında kalıyordu.
 */
const PROP_V1 = 70;

export function aspectRatio(s: AircraftSpec): number {
  return (s.span * s.span) / s.wingArea;
}

export function inducedK(s: AircraftSpec): number {
  return 1 / (Math.PI * s.oswald * aspectRatio(s));
}

/**
 * Kritik Mach üstü dalga sürüklemesi (ΔCd). Lock kuralı yalnız sürükleme ıraksama Mach'ına (Mdd, ΔCd ≈ 0,002) kadar
 * geçerli; ötesinde sürükleme dik yükselir ve ~0,12 Mach içinde tavana (cdWave) varır. Eskiden Lock kuralı ötesine de
 * uzatılıyordu: dalga sürüklemesi Mach 1'e yakın bile küçük kaldığı için jetler orta irtifada ses hızına yakın düz
 * uçabiliyor, en hızlı oldukları irtifa gerçekteki gibi deniz seviyesi değil 4–6 km oluyordu.
 */
export function waveCd(s: AircraftSpec, M: number): number {
  const mc = s.mcrit;
  if (M <= mc) return 0;
  const at = (m: number) => {
    const lock = 20 * dm.pow(Math.max(0, Math.min(m, s.mdd) - mc), 4);
    return Math.min(s.cdWave, lock + (s.cdWave - lock) * smoothstep(s.mdd, s.mdd + 0.12, m));
  };
  if (M < 1.05) return at(M);
  // Ses üstünde dalga sürüklemesi tepe yaptıktan sonra yavaşça azalır (ses üstü için çizilen uçakta yarısına dek)
  const k = s.supersonic ? 0.5 : 0.4;
  return at(1.05) * (1 - k + k * dm.exp(-(M - 1.05) * 3));
}

/** Mach'a bağlı azami kaldırma katsayısı (buffet). */
export function clMaxAt(s: AircraftSpec, M: number, flaps: boolean): number {
  const buffet = 1 - 0.35 * smoothstep(s.mcrit - 0.12, s.mcrit + 0.15, M);
  return s.clMax * (flaps ? s.flapCl ?? 1.42 : 1) * buffet;
}

/** Yüksek Mach'ta yunuslama kumandasının etkisi (Mach tuck): 1 = tam, 0 = kumanda kilitli. */
export function pitchAuthority(s: AircraftSpec, M: number): number {
  return 1 - s.machTuck * smoothstep(s.mcrit + 0.03, s.mcrit + 0.16, M);
}

/** Kritik irtifa (m): motor tipine ve araştırmaya göre. */
export function critAltitude(s: AircraftSpec, mods: ModEffects): number {
  const e = s.engine;
  if (e.kind === 'inline') return e.critAlt + (e.twoStage ? 0 : mods.inlineCritAdd);
  return e.critAlt;
}

/**
 * Acil güç çarpanı (1 = yok): motorun kendi acil gücü araştırmayla (m_wep) açılır; acil gücü olmayan motora ülke geliştirmesi
 * pay ekleyebilir (Japon su-metanolü, mods.ts `wepAdd`).
 */
export function wepFactor(s: AircraftSpec, mods: ModEffects): number {
  const e = s.engine;
  return e.wep > 1 ? (mods.wep ? e.wep : 1) : 1 + mods.wepAdd;
}

/** Tek motorun bu irtifada vereceği azami güç (kW, askerî güç, acil güç hariç). */
export function enginePowerKW(s: AircraftSpec, h: number, mods: ModEffects): number {
  const e = s.engine;
  let p = (e.kw ?? 0) * mods.pistonPowerMul * (e.kind === 'inline' ? mods.inlinePowerMul : mods.radialPowerMul);
  const crit = critAltitude(s, mods);
  if (h <= crit) {
    const k = Math.max(0, h) / crit;
    // Alçaktaki güç motordan motora değişir (kalkış gücü); yüksek oktan yakıt alçakta fazladan basınç (boost) verir
    const sl = e.sl ?? (e.twoStage ? 1.08 : 0.92);
    p *= (sl + (1 - sl) * k) * (1 + mods.lowAltBoost * (1 - k));
  } else {
    p *= lapseMul(h, crit, e.lapse ?? PISTON_LAPSE);
  }
  return p;
}

// Son irtifa düşüşü çarpanı: aynı uçağın itkisi ve yakıt akışı bir adımda aynı irtifayla art arda istenir. Saf işlevin
// önbelleği, sonucu değiştirmez (h, kritik irtifa, üs, değer).
const LAPSE_MEMO = new Float64Array([NaN, NaN, NaN, 1]);

/** exp((ln σ(h) − ln σ(crit)) · k). */
function lapseMul(h: number, crit: number, k: number): number {
  const m = LAPSE_MEMO;
  if (h !== m[0] || crit !== m[1] || k !== m[2]) {
    m[0] = h;
    m[1] = crit;
    m[2] = k;
    m[3] = dm.exp((logSigma(h) - logSigma(crit)) * k);
  }
  return m[3];
}

/** Varsayılan irtifa düşüşü üssü (servis tavanı ayarı olmayan uçaklar). */
export const PISTON_LAPSE = 1.15;
export const JET_LAPSE = 0.75;

const JET_MEMO = new Float64Array([NaN, NaN, 1]);

/** Stratosferin başladığı irtifa (m): üstünde sıcaklık sabit, itki yoğunlukla doğru orantılı düşer. */
const TROPOPAUSE = 11000;

/** Jet itkisinin irtifa çarpanı (son değer saklanır, bkz. lapseMul). Art yakıcılı motorda 11 km'nin üstünde üs 1. */
function jetAlt(s: AircraftSpec, h: number): number {
  const k0 = s.engine.lapse ?? JET_LAPSE;
  // Önbellek anahtarında art yakıcılı motor eksi üsle ayrılır (aynı üslü iki motor tipi karışmasın)
  const k = s.engine.abKn ? -k0 : k0;
  const m = JET_MEMO;
  if (h !== m[0] || k !== m[1]) {
    m[0] = h;
    m[1] = k;
    m[2] = k < 0 && h > TROPOPAUSE ? dm.exp(logSigma(TROPOPAUSE) * (k0 - 1) + logSigma(h)) : dm.exp(logSigma(h) * k0);
  }
  return m[2];
}

export interface ThrustState {
  /** Gaz kolu (0..1). */
  throttle: number;
  /** Jet motor devri (0..1). Pistonlu motorda gaz kolunu doğrudan izler. */
  spool: number;
  /** Acil güç (su-metanol / WEP). */
  wep: boolean;
  /** Art yakıcı yanıyor (ışık, ses, ısı izi, yakıt). */
  afterburner: boolean;
  /** Art yakıcı alevinin gücü (0..1): yanınca itki ~0,4 sn'de oturur, kesilince sönerken düşer. Yoksa afterburner'dan (türetme). */
  flame?: number;
  /** Egzoz ağzının açıklığı (0 dar, 1 art yakıcı konumu): alev yanmadan önce açılır, alev sönünce kapanır (flightModel.ts updateEngine). */
  nozzle?: number;
}

/** Art yakıcının eklediği her N itkinin yakıtı, kuru itkininkinin katı (J57: kuru 0,78, art yakıcıyla toplam 2,1 lb/lbf/sa → ek itkide ~4,4). */
const AB_SFC = 5.6;
/** Egzoz ağzı açılmış ama alev daha tutuşmamışken kuru itkinin düşen payı (geniş ağızda basınç düşer). */
const AB_OPEN_LOSS = 0.12;

/** Toplam itki (N). engineMul: hasarlı motorların payı (0..1). */
export function thrustAt(s: AircraftSpec, v: number, h: number, st: ThrustState, mods: ModEffects, engineMul = 1): number {
  const e = s.engine;
  const M = v / soundSpeed(h);
  if (e.kind === 'jet') {
    const sg = jetAlt(s, h);
    const kn = e.kn ?? 0;
    if (e.abKn) {
      const f = st.flame ?? (st.afterburner ? 1 : 0);
      const dry = kn * (1 - 0.32 * M + 0.25 * M * M) * st.spool * (st.nozzle ? 1 - AB_OPEN_LOSS * st.nozzle * (1 - f) : 1);
      const T = f > 0 ? dry + (e.abKn * (1 - 0.15 * M + 0.19 * M * M) - dry) * f : dry;
      const shock = M > 1 ? Math.max(0.3, 1 - (e.inletLoss ?? 0.28) * (M - 1) * (M - 1)) : 1;
      return T * shock * 1000 * e.count * sg * mods.jetThrustMul * engineMul;
    }
    return kn * 1000 * e.count * sg * (1 - 0.3 * M + 0.45 * M * M) * st.spool * mods.jetThrustMul * engineMul;
  }
  const wep = st.wep ? wepFactor(s, mods) : 1;
  const P = enginePowerKW(s, h, mods) * 1000 * e.count * st.throttle * wep;
  const eta = e.propEff * (1 - 0.6 * smoothstep(0.6, 0.92, M));
  const v1 = PROP_V1 / mods.staticThrustMul;
  const v2 = v * v;
  const w2 = v1 * v1;
  return ((eta * P) / Math.sqrt(Math.sqrt(v2 * v2 + w2 * w2))) * engineMul;
}

/**
 * Yüksek kaldırmada profil sürüklemesi artışı: kanat tutunmaya yaklaşırken akım ayrılmaya başlar, sürükleme
 * parabolden sapar (CL/CLmax ≈ 0,55'ten sonra; tutunmada ≈ +0,05). Sürekli dönüşü sınırlayan asıl etkenlerden biri:
 * eksikken hafif avcılar gerçekçi tutunma hızıyla (clMax) gerçeğinden dar dönüyordu.
 */
const STALL_DRAG = 0.25;

/** Sürükleme kuvveti (N). cd0Mul: dış yük, pike freni, flap, hasar. */
export function dragAt(s: AircraftSpec, v: number, h: number, n: number, mass: number, cd0Mul: number, flaps = false): number {
  const q = 0.5 * RHO0 * sigma(h) * Math.max(v * v, 4);
  const S = s.wingArea;
  const CL = (n * mass * G) / (q * S);
  const M = v / soundSpeed(h);
  const x = Math.max(0, Math.min(Math.abs(CL) / clMaxAt(s, M, flaps), 1.2) - 0.55);
  // Ok kanatta kaldırmaya bağlı sürükleme ses üstünde Mach ile büyür (Mach 1,3'te ~1,5, 1,6'da ~2 kat)
  const ind = s.supersonic && M > 1 ? 1 + 1.7 * (M - 1) : 1;
  return q * S * (s.cd0 * cd0Mul + inducedK(s) * ind * CL * CL + STALL_DRAG * x * x + waveCd(s, M));
}

/** Verilen itkiyle hız kaybetmeden çekilebilecek en büyük yük (G); itki 1 G'ye bile yetmiyorsa 0. */
export function sustainableLoad(s: AircraftSpec, v: number, h: number, mass: number, thrust: number, cd0Mul: number, nMax: number): number {
  if (dragAt(s, v, h, 1, mass, cd0Mul) > thrust) {
    // 1 G altı: kabaca parabolik
    const d0 = dragAt(s, v, h, 0, mass, cd0Mul);
    const d1 = dragAt(s, v, h, 1, mass, cd0Mul) - d0;
    return Math.sqrt(Math.max(0, (thrust - d0) / Math.max(d1, 1)));
  }
  let lo = 1;
  let hi = nMax;
  if (dragAt(s, v, h, hi, mass, cd0Mul) <= thrust) return hi;
  for (let i = 0; i < 18; i++) {
    const m = (lo + hi) / 2;
    if (dragAt(s, v, h, m, mass, cd0Mul) <= thrust) lo = m;
    else hi = m;
  }
  return lo;
}

/** Bu hız, irtifa ve ağırlıkta tutunma kaybı olmadan çekilebilecek G. */
export function liftLimitG(s: AircraftSpec, v: number, h: number, mass: number, flaps: boolean): number {
  const q = 0.5 * RHO0 * sigma(h) * v * v;
  return (q * s.wingArea * clMaxAt(s, v / soundSpeed(h), flaps)) / (mass * G);
}

/** 1G tutunma hızı (gerçek hız, m/s). */
export function stallSpeedAt(s: AircraftSpec, h: number, mass: number, flaps: boolean): number {
  return Math.sqrt((2 * mass * G) / (RHO0 * sigma(h) * s.wingArea * s.clMax * (flaps ? s.flapCl ?? 1.42 : 1)));
}

/** Gösterge hızına göre yuvarlanma hızı (rad/s): yavaşta kumanda etkisiz, çok hızlıda kanatçıklar ağırlaşır. */
export function rollRateAt(s: AircraftSpec, iasV: number, mods: ModEffects): number {
  const fade = s.rollFade * (s.engine.kind === 'jet' ? mods.jetRollMul : 1);
  const f = iasV < s.rollIas ? 0.3 + (0.7 * iasV) / s.rollIas : Math.max(0.2, 1 - (iasV - s.rollIas) / fade);
  return s.rollPeak * f;
}

/** Yakıt akışı (kg/s). */
export function fuelFlowAt(s: AircraftSpec, h: number, st: ThrustState, mods: ModEffects): number {
  const e = s.engine;
  if (e.kind === 'jet') {
    const sg = jetAlt(s, h);
    let f = (e.kn ?? 0) * 1000 * e.count * sg * Math.max(st.spool, 0.08) * e.tsfc;
    if (st.afterburner && e.abKn) f += (e.abKn - (e.kn ?? 0)) * 1000 * e.count * sg * e.tsfc * AB_SFC * (st.flame ?? 1);
    return f / 3600;
  }
  const wep = st.wep ? wepFactor(s, mods) : 1;
  const P = enginePowerKW(s, h, mods) * e.count * Math.max(st.throttle, 0.06) * wep;
  // Zengin karışım yüksek güçte daha çok yakar (kg/kWh)
  const sfc = 0.28 + 0.12 * st.throttle * st.throttle + (wep > 1 ? 0.06 : 0);
  return (P * sfc) / 3600;
}
