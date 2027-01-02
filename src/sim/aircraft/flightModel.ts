// Fiziğe dayalı uçuş modeli (nokta kütle + yönelim), standart atmosferde.
//
// - Kaldırma gövde üst ekseni boyunca n·g ivme üretir; yerçekimi uçuş yolunu ayrıca büker.
// - Kullanılabilir G = q·S·CLmax / W: hız, irtifa (yoğunluk) ve ağırlıkla değişir. Yüksekte uçak daha geniş döner,
//   bombasını atan uçak hafifler ve çevikleşir.
// - Sürükleme = parazit + indüklenmiş + dalga (Mach). Sert dönüş enerji yakar, ses hızına yaklaşmak duvara çarpmaktır.
// - İtki: pistonlu motorda güç / hız (pervane), irtifayla kritik irtifanın üstünde düşer; jette yoğunlukla azalır
//   ve motor devri gecikmeyle oturur. Acil güç (WEP) kısa süre fazladan güç verir.
// - Hız değişimi = (itki − sürükleme) / kütle − g·sin(γ): tırmanış hız yer, dalış hız kazandırır.
// - Hasar: motor hasarı itkiyi, kumanda hasarı yuvarlanmayı, kanat hasarı G sınırını düşürür.

import { Vector3 } from 'three';
import type { Aircraft } from './aircraft';
import type { AircraftSpec } from './specs';
import { damageEffects, enginesDead } from './damage';
import { groundLevel } from '../terrain';
import { sigma, soundSpeed } from '../atmosphere';
import { dragAt, fuelFlowAt, liftLimitG, pitchAuthority, rollRateAt, stallSpeedAt, sustainableLoad, thrustAt, wepFactor } from './aero';
import { DEG, G, clamp, moveToward, rotateByAngularVelocity } from '../../core/math';
import * as dm from '../dmath';

/** Flap + iniş takımı açıkken parazit sürükleme çarpanı (takım ≈ +0,02, tam flap ≈ +0,03 Cd0). */
export const FLAP_DRAG = 3.2;
/** Yan kayışın sürükleme çarpanı: gövde yana dönük uçar, temiz uçak fazla hızını böyle atar. */
export const SIDESLIP_DRAG = 1.6;
/** Pike freni sürükleme çarpanı. */
export const DIVE_BRAKE_DRAG = 4;
/** Acil güç azami süresi (s). */
export const WEP_LIMIT = 300;

/** Şu anki ağırlık ve irtifada tutunma kaybı olmadan (ve yapısal sınır içinde) çekilebilecek G. */
export function availableG(ac: Aircraft, v = ac.speed, nMaxMul = 1, flaps = false): number {
  const s = ac.spec;
  const h = ac.pos.y;
  const M = v / soundSpeed(h);
  return Math.min(s.nMax * nMaxMul * pitchAuthority(s, M), liftLimitG(s, v, h, ac.mass, flaps));
}

/** 1G tutunma hızı (gerçek hız) — şu anki irtifa ve ağırlıkta. */
export function stallSpeed(ac: Aircraft, flaps = false): number {
  return stallSpeedAt(ac.spec, Math.max(ac.pos.y, 0), ac.mass, flaps);
}

/** Köşe hızı: tutunma sınırının yapısal sınıra eşit olduğu hız (en hızlı anlık dönüş). */
export function cornerSpeed(ac: Aircraft): number {
  return stallSpeed(ac) * Math.sqrt(ac.spec.nMax);
}

const FULL_POWER = { throttle: 1, spool: 1, wep: true, afterburner: false };
/** Art yakıcılı uçakta tam güç (pilotun yakıtı yetiyorsa; ai/burner.ts). */
const FULL_BURNER = { throttle: 1, spool: 1, wep: true, afterburner: true };
/**
 * Art yakıcının açılışı (J57): yakıt gelince egzoz ağzının kapakları açılır, ağız açılınca alev tutuşur ve büyür. F-100D'nin
 * kullanım kitabı: "olağan çalışmada art yakıcı 2–5 saniyede tutuşur"; burada istekten tam aleve ~3 sn. Kesilince alev bir saniyede
 * söner, kapaklar sonra kapanır. Ağız kapalıyken yanan alev kompresöre geri basardı.
 */
const AB_OPEN = 1.5;
const AB_LIGHT_AT = 0.8;
const AB_LIGHT = 1.8;
const AB_OUT = 1.1;
const AB_CLOSE = 1.8;

/**
 * Şu anki hız ve irtifada tam güçle hız kaybetmeden sürdürülebilen G (itki = parazit + indüklenmiş sürükleme).
 * Azami hızın üstünde (dalış sonrası) 1'in altına düşer: her dönüş hız yakar.
 */
export function sustainedG(ac: Aircraft): number {
  const s = ac.spec;
  const v = Math.max(ac.speed, 20);
  const h = Math.max(ac.pos.y, 0);
  const fx = damageEffects(ac.damage);
  const T = thrustAt(s, v, h, ac.burner.ok ? FULL_BURNER : FULL_POWER, ac.mods, fx.thrustMul);
  const cd0Mul = (1 + storesDrag(ac)) * fx.dragMul;
  return sustainableLoad(s, v, h, ac.mass, T, cd0Mul, s.nMax);
}

const CLIMB_POWER = { throttle: 1, spool: 1, wep: false, afterburner: false };

/**
 * Şu anki hız, irtifa, ağırlık, dış yük ve hasarla tam güçte (acil güçsüz) hız kaybetmeden sürdürülebilen tırmanış
 * eğimi (sin γ = (T − D) / W). Arazi takibi engeli bununla aşabilir mi diye bakar: yüklü He 111 alçakta ~%3–4.
 */
export function climbGradient(ac: Aircraft): number {
  const s = ac.spec;
  const v = Math.max(ac.speed, 20);
  const h = Math.max(ac.pos.y, 0);
  const fx = damageEffects(ac.damage);
  const T = thrustAt(s, v, h, CLIMB_POWER, ac.mods, fx.thrustMul);
  const D = dragAt(s, v, h, 1, ac.mass, (1 + storesDrag(ac)) * fx.dragMul);
  return (T - D) / (ac.mass * G);
}

/** Kalkışta tekerleklerin yerden kesildiği hız. */
export function rotateSpeed(ac: Aircraft): number {
  return (stallSpeed(ac) * 1.15) / Math.sqrt(ac.spec.takeoffCl ?? 1);
}

/** Yaklaşma (iniş) hızı: flaplı tutunma hızının 1,3 katı. */
export function approachSpeed(ac: Aircraft): number {
  return stallSpeed(ac, true) * 1.3;
}

/** Model merkezinin tekerleklere yüksekliği. */
/** Kuyruk üstü yer açısı (derece): çizimde ana teker ile kuyruk tekerinin altından geçen doğru. Yoksa 11. */
const TAIL_ANGLE: Record<string, number> = { f4f4: 10.8, lancaster: 9.2, b17g: 6.5, g4m2: 5.6, ki21: 8.7, ki67: 4.6, do217e2: 6, he177a5: 6.5, me410a1: 12.3, ki45: 9.5, whirlwind1: 11.5, beaufighter6c: 10.4, hornet3: 12.5, halifax3: 8.5, ki102: 8.5, j2m3: 12, b5n2: 12.3, b6n2: 9.5, hs129b2: 10.1, hs123a1: 13.9, he112b1: 11.9, fw190d9: 12.2, yak1: 12.5, mig3: 14.4, lagg3: 13.7, la5fn: 12.6, il4: 12.4, pe8: 8.3, tu2: 12, yak9p: 11.9, ki51: 12.2, ju88a4: 12, he111: 9.4, blenheim: 6.4, pe2: 11.4, mosquito: 12.9, bf110c: 11.7, ad4: 13.8, sb2c: 13.3, sbd3: 11.4, d3a1: 11.7, d4y3: 10.9, ju87d: 12.6, ju87b: 12.6, il10: 9.8, il2m3: 10.6, il2: 10.6, seafury: 14.0, a6m2: 11.5, a6m5: 11.5, ki43: 10.6, ki61: 14, ki84: 10.5, n1k2: 11.2, ki44: 12.1, i16: 17.3, f8f: 13.3, f4u4: 12.7, f6f5: 11.6, p40e: 12.5, la7: 13.8, yak3: 10, p47d: 12.5, typhoon: 12.8, tempest5: 11.7, attacker: 8.6, fw190a5: 14.5, p51d: 12, bf109g: 14.5, bf109f: 14.5, bf109e: 14.5, };

/** Kuyruk tekerlekli uçağın yerde durduğu burun açısı (derece). */
export function groundAngle(spec: AircraftSpec): number {
  return TAIL_ANGLE[spec.id] ?? 11;
}

/**
 * İlk tırmanışta gövdenin burun açısı (derece). Ok kanatlı jet büyük hücum açısıyla kalkar; F-8'in kanadı kendisi kalktığı için gövdesi az
 * döner. Kuyruk tekerlekli uçak kuyruğu kalkmış koşudan burnunu biraz çekerek ayrılır. Tekerler pistteyken burun buraya dek kalkmaz: wheelsOffAngle.
 */
const LIFTOFF_ANGLE: Record<string, number> = { f86f: 10, f86f40: 10, mig15: 10, mig15ddr: 10, f84f: 10, f84fde: 10, cl13: 10, f100d: 9.2, a4b: 11, f8u2: 5.5, tu14: 5.5, b66b: 6.5, b29: 6.8, tu4: 6.8, yak28b: 5, buccaneers2: 7, lightningf6: 7.5, t2: 8, f1: 8 };
export function liftoffAngle(spec: AircraftSpec): number {
  return LIFTOFF_ANGLE[spec.id] ?? (spec.tailDragger ? clamp(groundAngle(spec) * 0.5, 2.6, 6.5) : spec.role === 'bomber' ? 7.5 : 8.5);
}

/**
 * Tekerler pistten kesilirken (ve inişte değerken) burun açısı: kuyruk ve egzoz pistten ~40 cm ya da daha yukarıda kalır (2026-12-28,
 * kullanıcı: "burunlarını hemen kaldırıyorlar, motor çıkış yerleri yerin altına giriyor"; eskiden F-100'de 17, F-86'da 30 cm kalıyordu).
 * Kalanı uçak yükseldikçe (ops.ts). Tablodakiler alçak duran ya da uzun kuyruklu jetler: tools/ucak/takim.mjs --kuyruk ve --pay ile ölçülür.
 */
const WHEELS_OFF: Record<string, number> = { f100d: 5.7, f8u2: 4.2, b66b: 4.3, he162: 6.2, f9f2: 6.3, yak28b: 3, buccaneers2: 4.5 };
export function wheelsOffAngle(spec: AircraftSpec): number {
  return WHEELS_OFF[spec.id] ?? liftoffAngle(spec) * (spec.tailDragger ? 1 : 0.76);
}

export function gearHeight(spec: AircraftSpec): number {
  // MiG-15 alçak durur (kısa takım; gövde ekseni yerden ~1,55 m)
  if (spec.id === 'mig15' || spec.id === 'mig15ddr') return 1.55;
  // Hurricane çizimden: ana teker pervane ekseninin 2,15 m altında; 11° kuyruk üstü duruşta 1,97 (ikisinin ortası)
  if (spec.id === 'bf109e') return 1.61;
  if (spec.id === 'bf109f') return 1.61;
  if (spec.id === 'bf109g') return 1.61;
  if (spec.id === 'p51d') return 1.95;
  if (spec.id === 'fw190a5') return 2;
  // Fw 190 D-9 çizimden: ana teker pervane ekseninin 2,18 m altında; 12,2° kuyruk üstü duruşta 1,96 (ikisinin ortası)
  if (spec.id === 'fw190d9') return 2.07;
  if (spec.id === 'typhoon') return 2.31;
  // Tempest V çizimden: ana teker düz duruşta pervane ekseninin 2,46 m altında, 11,7° kuyruk üstü duruşta 2,14 (ikisinin ortası)
  if (spec.id === 'tempest5') return 2.3;
  if (spec.id === 'p47d') return 2.17;
  if (spec.id === 'yak3') return 1.68;
  if (spec.id === 'yak1') return 1.76;
  if (spec.id === 'mig3') return 1.77;
  // LaGG-3 çizimden: ana teker pervane ekseninin 1,94 m altında; 13,7° kuyruk üstü duruşta 1,76 (ikisinin ortası)
  if (spec.id === 'lagg3') return 1.85;
  // Yak-9P: ana teker düz duruşta itme ekseninin 1,66 m altında, 11,9° kuyruk üstü duruşta 1,46
  if (spec.id === 'yak9p') return 1.56;
  // La-5FN çizimden: ana teker düz duruşta pervane ekseninin 1,79 m altında, 12,6° kuyruk üstü duruşta 1,63 (ikisinin ortası)
  if (spec.id === 'la5fn') return 1.71;
  // Su-9: düz duruşta ana tekerin altı model ekseninin 1,70 m altında (burun tekeri aynı hizada)
  if (spec.id === 'su9') return 1.7;
  // MiG-9: düz duruşta tekerlerin altı model ekseninin 1,07 m altında (yükseklik 3,225 m, dikey kuyruğun tepesi eksenin 2,16 m üstünde)
  if (spec.id === 'mig9') return 1.07;
  // He 112 B çizimden: ana teker pervane ekseninin 2,02 m altında; 11,9° kuyruk üstü duruşta 1,81 (ikisinin ortası)
  if (spec.id === 'he112b1') return 1.92;
  if (spec.id === 'la7') return 1.75;
  if (spec.id === 'p40e') return 2.11;
  if (spec.id === 'f6f5') return 2.29;
  if (spec.id === 'f4u4') return 2.28;
  if (spec.id === 'f8f') return 1.99;
  if (spec.id === 'i16') return 1.46;
  if (spec.id === 'a6m2' || spec.id === 'a6m5') return 1.69;
  // Ki-43-I çizimden: ana teker pervane ekseninin 1,90 m altında; 10,6° kuyruk üstü duruşta 1,78 (ikisinin ortası)
  if (spec.id === 'ki43') return 1.84;
  // Ki-61-I çizimden: ana teker pervane ekseninin 1,93 m altında; 14° kuyruk üstü duruşta 1,84
  if (spec.id === 'ki61') return 1.88;
  // Ki-84 çizimden: ana teker pervane ekseninin 1,90 m altında; 10,5° kuyruk üstü duruşta 1,78
  if (spec.id === 'ki84') return 1.84;
  // N1K2-J: ana teker ekseni pervane ekseninin 1,72 m altında (lastik 0,33); düz 2,05, kuyruk üstü 1,91
  if (spec.id === 'n1k2') return 1.98;
  // J2M3: ana teker ekseni pervane ekseninin 1,72 m altında (lastik 0,32); düz 2,04, kuyruk üstü ~1,9
  if (spec.id === 'j2m3') return 1.97;
  if (spec.id === 'ki44') return 1.86;
  if (spec.id === 'seafury') return 2.15;
  if (spec.id === 'il2') return 2.03;
  if (spec.id === 'il2m3') return 2.03;
  if (spec.id === 'il10') return 1.95;
  if (spec.id === 'ju87b') return 2.27;
  if (spec.id === 'ju87d') return 2.27;
  if (spec.id === 'sbd3') return 1.83;
  if (spec.id === 'd3a1') return 2.04;
  // Ki-51 çizimden: ana teker pervane ekseninin 2,00 m altında; 12,2° kuyruk üstü duruşta 1,87
  if (spec.id === 'ki51') return 1.93;
  if (spec.id === 'd4y3') return 2.02;
  if (spec.id === 'sb2c') return 2.2;
  if (spec.id === 'ad4') return 2.33;
  if (spec.id === 'bf110c') return 2.37;
  // Ki-45: ana teker nasel ekseninin 1,65 m altında; 9,5° kuyruk üstü duruşta 1,51 (ikisinin ortası)
  if (spec.id === 'ki45') return 1.58;
  if (spec.id === 'ki102') return 1.99;
  if (spec.id === 'mosquito') return 2.05;
  if (spec.id === 'p38j') return 1.87;
  // Il-4: ana teker düz duruşta gövde ekseninin 2,94 m altında; 12,4° kuyruk üstü duruşta 2,65
  if (spec.id === 'il4') return 2.79;
  // Pe-8: ana teker düz duruşta gövde ekseninin 3,81 m altında; 8,3° kuyruk üstü duruşta 3,64
  if (spec.id === 'pe8') return 3.72;
  // Tu-2 çizimden: ana teker düz duruşta model ekseninin 2,82 m altında, 12° kuyruk üstü duruşta 2,52 (ikisinin ortası)
  // F4F-4 çizimden: ana teker düz duruşta model ekseninin 1,74 m altında, 10,8° kuyruk üstü duruşta 1,61
  if (spec.id === 'f4f4') return 1.68;
  if (spec.id === 'tu2') return 2.67;
  if (spec.id === 'pe2') return 2.38;
  // Blenheim IV (2026-12-22 modeli): ana teker düz duruşta model ekseninin 1,72 m altında, 6,4° kuyruk üstü duruşta 1,59
  if (spec.id === 'blenheim') return 1.66;
  if (spec.id === 'he111') return 2.37;
  if (spec.id === 'ju88a4') return 2.6;
  if (spec.id === 'b25j') return 2.26;
  if (spec.id === 'g4m2') return 2.38;
  // Ki-21: ana teker pervane ekseninin 2,06 m altında; 8,7° kuyruk üstü duruşta 1,97 (ikisinin ortası)
  if (spec.id === 'ki21') return 2.01;
  // Ki-67: ana teker pervane ekseninin 2,2 m altında; kuyruk tekeri öne yakın ve uzun bacaklı: 4,6° duruşta 2,12 (ortası)
  if (spec.id === 'ki67') return 2.16;
  // Do 217 E-2: ana teker pervane ekseninin 2,25 m altında; uzun bacaklı kuyruk tekeriyle 6° duruşta 2,05 (ortası)
  if (spec.id === 'do217e2') return 2.15;
  // He 177 A-5 çizimden: ana teker pervane ekseninin 2,66 m altında; 6,5° kuyruk üstü duruşta 2,44 (ortası)
  if (spec.id === 'he177a5') return 2.55;
  if (spec.id === 'b5n2') return 1.97;
  // B6N2: ana teker pervane ekseninin 2,22 m altında; 9,5° kuyruk üstü duruşta 2,10 (ortası)
  if (spec.id === 'b6n2') return 2.16;
  // Hs 129 B-2: ana teker motor ekseninin 1,82 m altında; 10,1° kuyruk üstü duruşta 1,72 (ortası)
  if (spec.id === 'hs129b2') return 1.77;
  // Me 410 A-1 çizimden: ana teker pervane ekseninin 2,05 m altında; 12,3° kuyruk üstü duruşta 1,87 (ortası)
  if (spec.id === 'me410a1') return 1.96;
  // Hs 123 çizimden: ana teker pervane ekseninin 2,00 m altında; 13,9° kuyruk üstü duruşta 1,86
  if (spec.id === 'hs123a1') return 1.93;
  if (spec.id === 'b17g') return 2.25;
  // Lancaster çizimden: ana teker düz duruşta model ekseninin 3,78 m, 9,2° kuyruk üstü duruşta 3,05 m altında (ikisinin ortası)
  if (spec.id === 'lancaster') return 3.41;
  // A-20G çizimden: düz duruşta tekerlerin altı model ekseninin 2,14 m altında
  if (spec.id === 'a20g') return 2.14;
  if (spec.id === 'a26b') return 2.16;
  if (spec.id === 'b29' || spec.id === 'tu4') return 2.95;
  if (spec.id === 'hurricane1' || spec.id === 'seahurricane1c' || spec.id === 'hurricane4') return 2.06;
  // Whirlwind çizimden: ana teker düz duruşta model ekseninin 2,18 m, 11,5° kuyruk üstü duruşta 1,89 m altında (ikisinin ortası)
  if (spec.id === 'whirlwind1') return 2.03;
  // Beaufighter çizimden: ana teker düz duruşta model ekseninin 2,55 m, 10,4° kuyruk üstü duruşta 2,33 m altında (ikisinin ortası)
  if (spec.id === 'beaufighter6c') return 2.44;
  // Hornet fotoğraflardan: ana teker düz duruşta model ekseninin 2,18 m, 12,5° kuyruk üstü duruşta 1,82 m altında (ikisinin ortası)
  if (spec.id === 'hornet3') return 2.0;
  // Halifax çizimden: ana teker düz duruşta model ekseninin 2,92 m, 8,5° kuyruk üstü duruşta 2,60 m altında (ikisinin ortası)
  if (spec.id === 'halifax3') return 2.76;
  // Spitfire: ana teker pervane ekseninin 1,89 m altında, 11° duruşta 1,65
  if (spec.id === 'spitfire1' || spec.id === 'spitfire5' || spec.id === 'spitfire9' || spec.id === 'spitfire14') return 1.77;
  // Çizimden: F-86 ve F-84 de kısa takımlı (karın yerden ~0,85 m)
  if (spec.id === 'f86f' || spec.id === 'f86f40') return 1.72;
  if (spec.id === 'cl13') return 1.72;
  if (spec.id === 'f84g') return 1.62;
  if (spec.id === 'f80c') return 1.45;
  // ABD, 1949–1959 (2026-12-25): model ekseninden tekerlerin altına
  if (spec.id === 'f9f2') return 1.5;
  // F-84F: düz duruşta tekerlerin altı model ekseninin (hava girişinin ortası) 1,72 m altında
  if (spec.id === 'f84f' || spec.id === 'f84fde') return 1.72;
  // A-4B: uzun bacaklı takım (gövde altı bomba yeri)
  if (spec.id === 'a4b') return 2.42;
  // F-104A: kısa takım; gövde ekseninden (WL 100) tekerlerin altına
  if (spec.id === 'f104a' || spec.id === 'f104g' || spec.id === 'f104j') return 1.46;
  // F-100D
  if (spec.id === 'f100d') return 1.85;
  // MiG-19S: görsellerden
  if (spec.id === 'mig19ddr' || spec.id === 'mig19pt') return 1.46;
  // MiG-17F: görsellerden
  if (spec.id === 'mig17') return 1.27;
  if (spec.id === 'mig21') return 1.53;
  if (spec.id === 'su7b') return 1.955;
  if (spec.id === 'yak23') return 1.26;
  if (spec.id === 'yak28b') return 1.56;
  if (spec.id === 'hunterf6') return 1.49;
  if (spec.id === 'venomfb4') return 1.007;
  if (spec.id === 'javelin9') return 2.21;
  if (spec.id === 'scimitar') return 1.85;
  if (spec.id === 'buccaneers2') return 2;
  if (spec.id === 'lightningf6') return 2.155;
  if (spec.id === 't2' || spec.id === 'f1') return 1.77;
  // G.91 R/3: görsellerden, iki takımın tekeri de gövde ortasının 1,505 m altında
  if (spec.id === 'g91r3') return 1.505;
  // F8U-2
  if (spec.id === 'f8u2') return 1.82;
  if (spec.id === 'me262' || spec.id === 'me262u4') return 1.88;
  // Kikka: yan görüntülerde gövde ekseni yerden 1,48 m (burun tekeri 0,4 m)
  if (spec.id === 'kikka') return 1.48;
  if (spec.id === 'meteor3' || spec.id === 'meteor8') return 1.62;
  // Attacker çizimden: ana teker düz duruşta gövde ekseninin 1,77 m altında, 8,6° kuyruk üstü duruşta 1,66 (ikisinin ortası)
  if (spec.id === 'attacker') return 1.71;
  if (spec.id === 'vampire') return 1.2;
  if (spec.id === 'he162') return 1.13;
  // Ar 234 B: yerde yükseklik 4,29 m, dikey kuyruğun tepesi model ekseninin 2,7 m üstünde
  if (spec.id === 'ar234') return 1.6;
  if (spec.id === 'ar234c3') return 1.45;
  if (spec.id === 'b57b') return 1.6;
  // B-66B: çizimde gövdenin en kalın yerinin ekseni yerden 2,2 m
  if (spec.id === 'b66b') return 2.2;
  // Tu-14: çizimde gövde ekseni yerden 2,16 m (tekerlek 1150 mm)
  if (spec.id === 'tu14') return 2.16;
  if (spec.id === 'canberra') return 1.6;
  // Il-28: ana teker 1150 mm, gövdenin ekseni yerden 2,2 m; yerde düz durur
  if (spec.id === 'il28' || spec.id === 'il28ddr') return 2.3;
  return spec.span > 25 ? 3.4 : spec.engines > 1 ? 2.6 : 1.9;
}

/** En iyi süzülme oranı (motor durmuş, pervane yel değirmeni). */
export function glideRatio(spec: AircraftSpec): number {
  const AR = (spec.span * spec.span) / spec.wingArea;
  return 0.5 * Math.sqrt((Math.PI * spec.oswald * AR) / (spec.cd0 * 1.35));
}

/** Gösterge hızı (m/s). */
export function iasOf(ac: Aircraft): number {
  return ac.speed * Math.sqrt(sigma(Math.max(ac.pos.y, 0)));
}

export function machOf(ac: Aircraft): number {
  return ac.speed / soundSpeed(Math.max(ac.pos.y, 0));
}

/** Dış yüklerin parazit sürüklemeye etkisi. */
export function storesDrag(ac: Aircraft): number {
  return ac.storesDrag;
}

const _gPerp = new Vector3();
const _aPerp = new Vector3();
const _w = new Vector3();

export function engineRunning(ac: Aircraft): boolean {
  return ac.totalFuel > 0;
}

/** Gaz kolu → motor devri; acil güç süresi. */
function updateEngine(ac: Aircraft, dt: number): void {
  const e = ac.spec.engine;
  const st = ac.engine;
  const ctl = ac.controls;
  st.throttle = ctl.throttle;
  if (e.kind === 'jet') {
    // Erken turbojet: düşük devirde çok yavaş hızlanır
    const rate = (dt / Math.max(e.spool, 0.5)) * (0.35 + st.spool * 1.3);
    st.spool = moveToward(st.spool, ctl.throttle, ctl.throttle > st.spool ? rate : rate * 1.6);
    if (e.abKn) {
      const nz = st.nozzle ?? 0;
      const fl = st.flame ?? 0;
      const want = ctl.afterburner && st.spool > 0.95 && engineRunning(ac) && !enginesDead(ac.damage);
      const open = moveToward(nz, want || fl > 0.05 ? 1 : 0, dt / (want ? AB_OPEN : AB_CLOSE));
      st.nozzle = open;
      st.flame = moveToward(fl, want && open >= AB_LIGHT_AT ? 1 : 0, dt / (want ? AB_LIGHT : AB_OUT));
      st.afterburner = st.flame > 0;
    }
  } else {
    st.spool = moveToward(st.spool, ctl.throttle, dt / Math.max(e.spool, 0.2));
  }
  const canWep = wepFactor(ac.spec, ac.mods) > 1 && e.kind !== 'jet' && ac.wepTime < WEP_LIMIT;
  st.wep = ctl.wep && canWep && ctl.throttle > 0.95;
  if (st.wep) ac.wepTime += dt;
  else ac.wepTime = Math.max(0, ac.wepTime - dt * 0.25);
}

export function stepFlight(ac: Aircraft, dt: number): void {
  const s = ac.spec;
  const ctl = ac.controls;
  const fx = damageEffects(ac.damage);
  const v = Math.max(ac.speed, 3);
  const h = Math.max(ac.pos.y, 0);
  const mass = ac.mass;
  const M = v / soundSpeed(h);

  // G: tutunma sınırı, yapısal sınır, yüksek Mach'ta kumanda kaybı + G artış hızı
  const nLift = liftLimitG(s, v, h, mass, ctl.flaps);
  const nAvail = Math.min(nLift, s.nMax * fx.nMaxMul * pitchAuthority(s, M));
  const nMin = -Math.min(nLift, s.nMax * 0.4);
  // Vrille: kumandalar etkisiz, uçak dönerek burnunu düşürür
  if (ac.departure > 0) {
    ac.departure -= dt;
    ctl.rollRate = ac.departSpin;
    ctl.nCmd = 0.3;
    ctl.throttle = 0;
  }
  ac.n = clamp(moveToward(ac.n, clamp(ctl.nCmd, nMin, nAvail), s.gOnset * fx.gOnsetMul * dt), nMin, nAvail);
  ac.stallRatio = Math.abs(ac.n) / Math.max(nLift, 0.01);
  // Şamandıralı karbüratör: eksi G'de yakıt kesilir; motor bir an susar, sonra toparlanır
  const fc = s.engine.floatCarb ?? 0;
  if (fc > 0 && ac.n < (fc >= 1 ? -0.1 : -0.6)) ac.carbCut = Math.max(ac.carbCut, 0.5 + 0.7 * fc);
  else if (ac.carbCut > 0) ac.carbCut = Math.max(0, ac.carbCut - dt);
  const rollMax = rollRateAt(s, v * Math.sqrt(sigma(h)), ac.mods) * fx.rollMul;
  ac.rollRate = moveToward(ac.rollRate, clamp(ctl.rollRate, -rollMax, rollMax), rollMax * 8 * dt);

  // Uçuş yolunu büken ivme: kaldırma + yerçekiminin yola dik bileşeni
  const f = ac.fwd;
  _gPerp.set(0, -G, 0).addScaledVector(f, G * f.y);
  _aPerp.copy(ac.upv).multiplyScalar(ac.n * G).add(_gPerp);
  _w.crossVectors(f, _aPerp).divideScalar(v).addScaledVector(f, ac.rollRate);
  rotateByAngularVelocity(ac.quat, _w, dt);
  ac.syncAxes();

  // Hız
  updateEngine(ac, dt);
  const thrust = engineRunning(ac) ? thrustAt(s, v, h, ac.engine, ac.mods, fx.thrustMul) * (ac.carbCut > 0 ? 0.05 : 1) : 0;
  let cd0Mul = (1 + storesDrag(ac)) * fx.dragMul;
  if (ctl.diveBrake && s.diveBrakes) cd0Mul *= DIVE_BRAKE_DRAG;
  if (ctl.airBrake) cd0Mul += s.airBrake / s.cd0;
  if (ctl.flaps) cd0Mul *= s.flapDrag ?? FLAP_DRAG;
  if (ctl.sideslip) cd0Mul *= SIDESLIP_DRAG;
  // Motoru duran ya da rölantideki pervane yel değirmeni gibi frenler
  if (s.engine.kind !== 'jet') {
    if (fx.thrustMul < 0.05 || !engineRunning(ac)) cd0Mul *= 1.35;
    else if (ac.engine.spool < 0.25) cd0Mul += (0.012 / s.cd0) * (1 - ac.engine.spool / 0.25);
  }
  const drag = dragAt(s, v, h, ac.n, mass, cd0Mul, ctl.flaps);
  ac.speed = Math.max(3, ac.speed + ((thrust - drag) / mass - G * f.y) * dt);
  ac.pos.addScaledVector(ac.fwd, ac.speed * dt);
}

/**
 * Pistte koşu: itki, yuvarlanma sürtünmesi ve fren. Yön pist yönüne kilitli; gövdenin burun açısı ayrı tutulur (ac.tiltDeg, ops.ts
 * stepTilt). Hızlanmayı (m/s²) döndürür: pilot burnu ne zaman kaldıracağını ondan bilir.
 */
export function stepGround(ac: Aircraft, dt: number): number {
  const s = ac.spec;
  const ctl = ac.controls;
  const fx = damageEffects(ac.damage);
  updateEngine(ac, dt);
  const h = Math.max(ac.pos.y, 0);
  const mass = ac.mass;
  const thrust = engineRunning(ac) ? thrustAt(s, ac.speed, h, ac.engine, ac.mods, fx.thrustMul) : 0;
  const friction = (ctl.brake ? 0.42 : 0.03) * G * mass;
  // Ağırlığı tekerlekler taşır: indüklenmiş sürükleme yok
  const drag = dragAt(s, Math.max(ac.speed, 0.1), h, 0, mass, ctl.flaps ? s.flapDrag ?? FLAP_DRAG : 1);
  const acc = (thrust - friction - drag) / mass;
  ac.speed = Math.max(0, ac.speed + acc * dt);
  const hd = ac.groundHeading;
  ac.pos.x += dm.sin(hd) * ac.speed * dt;
  ac.pos.z -= dm.cos(hd) * ac.speed * dt;
  ac.pos.y = groundLevel(ac.pos.x, ac.pos.z) + gearHeight(s);
  ac.setAttitude(hd / DEG, 0);
  ac.n = 1;
  ac.rollRate = 0;
  return acc;
}

/** Taksi: hızı pilot gaz ve frenle tutar (itki hesabı yok); uçağın yeri ve yönü taksi yolundan (ops.ts taxiUpdate). */
export function stepTaxi(ac: Aircraft, dt: number, want: number): void {
  updateEngine(ac, dt);
  ac.speed = Math.max(0, ac.speed + clamp(want - ac.speed, -1.7 * dt, 1.15 * dt));
  ac.n = 1;
  ac.rollRate = 0;
}

/** Şu anki yakıt akışı (kg/s), sızıntı hariç. */
export function currentFuelFlow(ac: Aircraft): number {
  const fx = damageEffects(ac.damage);
  const alive = ac.damage.engines.filter((e) => e < 1).length / ac.damage.engines.length;
  return fuelFlowAt(ac.spec, Math.max(ac.pos.y, 0), ac.engine, ac.mods) * Math.max(alive, fx.thrustMul > 0 ? 0.2 : 0);
}

/** Yakıt tüketimi; önce atılabilir tank. */
export function burnFuel(ac: Aircraft, dt: number): void {
  if (ac.totalFuel <= 0) return;
  let burn = currentFuelFlow(ac) * dt * (ac.onGround ? 0.5 : 1);
  if (ac.tankFuel > 0) {
    const t = Math.min(ac.tankFuel, burn);
    ac.tankFuel -= t;
    burn -= t;
  }
  ac.fuel = Math.max(0, ac.fuel - burn - ac.damage.fuelLeak * ac.spec.cruiseFlow * dt);
}
