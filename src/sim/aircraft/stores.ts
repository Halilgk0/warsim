// Dış yük sistemi: mühimmat katalogu, uçak başına askı noktaları (gövde altı, kanat altı, roket rayı, bomba bölmesi,
// kanat ucu) ve hazır yükler. Oyuncu her askıya katalogdan uygun bir mühimmat seçip sayısını belirleyebilir
// (ör. Ju 87 D: gövde altına 1 × 500 kg, kanatlara 2 × 250 kg). Sınırlar: askı başına kg ve adet, uçağın azami yükü,
// mühimmatın ülke ailesi (Alman SC, Sovyet FAB, İngiliz/Amerikan libre bombaları) ve araştırma.
// Jet aşamasında füze, bomba ve pod türleri aynı düzene eklenecek.
//
// Bu modül specs.ts'ten yalnız tür alır (döngüsel bağımlılık olmasın); specs.ts türetmede buradaki tabloları kullanır.

import type { AircraftSpec, BombDef, GunSpec, Loadout, MissileDef, Placement, RocketDef } from './specs';
import { L, terms } from '../../i18n';
import * as dm from '../dmath';

/** Askı, mühimmat ve hazır yük adları İngilizcede (uzun ifadeler önce). */
export const storeName = terms([
  ['Gövde altı jet tankı', 'Belly jet tank'],
  ['Kanat altı jet tankı', 'Underwing jet tank'],
  ['Gövde altı tankı', 'Belly tank'],
  ['Kanat altı tankı', 'Underwing tank'],
  ['İki gövde tankı', 'Two belly tanks'],
  ['iki gövde tankı', 'two belly tanks'],
  ['gövde altı tank', 'belly tank'],
  ['karın tankı', 'belly tank'],
  ['(füze)', '(missile)'],
  ['(orta)', '(middle)'],
  ['(küçük)', '(small)'],
  ['Gövde altı (dalış çatalı)', 'Centreline (bomb crutch)'],
  ['Kanat altı (dış, 6 askı)', 'Outer wing (6 pylons)'],
  ['Kanat altı top gondolları', 'Underwing gun pods'],
  ['Kanat altı (iç)', 'Inner wing'],
  ['Kanat altı (dış)', 'Outer wing'],
  ['Kanat altı tanklar', 'Underwing tanks'],
  ['Gövde altı tank', 'Belly tank'],
  ['Gövde altı ETC', 'Centreline ETC'],
  ['Burun altı ETC', 'Under-nose ETC'],
  ['Burun altı (tek)', 'Under-nose (single)'],
  ['Burun altı', 'Under-nose'],
  ['(N-37 sökülür)', '(N-37 removed)'],
  ['Gövde altı', 'Centreline'],
  ['Kanat altı', 'Underwing'],
  ['Roket rayları', 'Rocket rails'],
  ['roket gondolu', 'rocket pod'],
  ['Motor naseli bölmeleri', 'Nacelle bays'],
  ['Kanat bomba bölmeleri', 'Wing bomb cells'],
  ['Ön bomba bölmesi', 'Forward bomb bay'],
  ['Arka bomba bölmesi', 'Aft bomb bay'],
  ['Bomba bölmesi', 'Bomb bay'],
  ['Kanat ucu tankları', 'Wingtip tanks'],
  ['Kanat ucu tankı', 'Wingtip tank'],
  ['Kanat ucu', 'Wingtip'],
  ['Karın tankı', 'Belly tank'],
  ['İki dış tank', 'Two drop tanks'],
  ['Üç dış tank', 'Three drop tanks'],
  ['iki dış tank', 'two drop tanks'],
  ['Büyük dış tanklar', 'Large drop tanks'],
  ['İki büyük tank', 'Two large tanks'],
  ['Küçük tank', 'Small tank'],
  ['Orta tank', 'Medium tank'],
  ['Büyük tank', 'Large tank'],
  ['Jet tankı', 'Jet tank'],
  ['Büyük jet tankı', 'Large jet tank'],
  ['Gövde yanı rayları', 'Fuselage side rails'],
  ['iki tank', 'two tanks'],
  ['gövde tankı', 'belly tank'],
  ['uç tankları', 'tip tanks'],
  ['Avcı-bombardıman', 'Fighter-bomber'],
  ['top gondolu', 'gun pod'],
  ['burun topu', 'hub cannon'],
  ['Tip 2 ', 'Type 2 '],
  ['Tip 92 ', 'Type 92 '],
  ['Tip 94 ', 'Type 94 '],
  ['Tip 97 ', 'Type 97 '],
  ['Tip 99 ', 'Type 99 '],
  [' bombası', ' bomb'],
  [' roketi', ' rocket'],
  [' roket', ' rockets'],
  ['(gondol)', '(pod)'],
  [' gondol', ' pod'],
  ['(ön)', '(front)'],
  ['(arka)', '(rear)'],
  ['(sol)', '(left)'],
  ['(sağ)', '(right)'],
  ['(kanat)', '(wing)'],
  ['(alan)', '(area)'],
  ['(dış)', '(external)'],
  ['(ağır)', '(heavy)'],
  ['5 inç', '5 in'],
  ['Standart', 'Standard'],
]);

export type StoreKind = 'bomb' | 'rocket' | 'tank' | 'gunpod' | 'missile';
export type Family = 'de' | 'uk' | 'us' | 'su' | 'fr' | 'jp';
/** cheek: gövdenin iki yanında, burnun arkasındaki raylar (F-8'in Y askıları). */
export type HardpointKind = 'center' | 'wing' | 'rail' | 'bay' | 'tip' | 'cheek';

export interface StoreDef {
  id: string;
  name: string;
  /** Kısa ad (yük özetleri). */
  short: string;
  kind: StoreKind;
  /** Tek mühimmatın kütlesi (kg; tankta boş tank + yakıt). */
  mass: number;
  /** Parazit sürüklemeye katkı (bölme içinde 0). */
  drag: number;
  /** Kullanabilen ülke aileleri (yoksa hepsi). */
  families?: Family[];
  /** Yalnız bu uçaklara takılır (güdümlü füzede hep verilir: gerçekte o füzeyle uçanlar). */
  carriers?: string[];
  /** Yalnız bu askı türlerine takılır. */
  mounts?: HardpointKind[];
  requires?: string[];
  bomb?: BombDef;
  rocket?: RocketDef;
  /** Roket gondolu: içindeki roket sayısı (mass dolu gondolun). Roketler bitince boş gondol askıda kalır. */
  rounds?: number;
  missile?: MissileDef;
  /** Tank yakıtı (kg). */
  fuelKg?: number;
  gun?: GunSpec;
}

export interface Hardpoint {
  id: string;
  name: string;
  kind: HardpointKind;
  /** Aynı mühimmatı taşıyan askı sayısı (kanat çifti 2, tek gövde askısı 1, bölme hücreleri 4 …). */
  pylons: number;
  /** Askı başına en fazla adet. */
  maxN: number;
  /** Askı başına en fazla kg. */
  cap: number;
  /** Ağır bomba askısı araştırılınca askı başına kg. */
  heavyCap?: number;
  /** Tek mühimmatın en çok kg'ı (yan yana iki askı tek yer sayılınca: Su-7B'nin gövde altı); yoksa `cap`. */
  each?: number;
  accepts: StoreKind[];
  /** Görsel yerleşim: kanat açıklığı oranı (kanat, ray). */
  at?: number;
  /**
   * Güdümlü füze rayları: füzenin ortasının modeldeki yeri (+x sol, +y yukarı, +z ileri), çizim sırasıyla (sağ, sol, sağ, sol …). Sim
   * füzeyi buradan ayırır, çizim rayı ve füzeyi buraya koyar.
   */
  spots?: readonly (readonly [number, number, number])[];
  /** Ters Y çift ray (F-100D): dikey askının iki kola ayrıldığı yer (|x|, y); kollar füzelere 45° iner, füzeler artı duruşta. */
  fork?: readonly [number, number];
  /** Bu tür yüklerden askı başına yalnız bir tane (F-104G'nin gövde altı: tek bomba ama iki füzelik ray). */
  single?: readonly StoreKind[];
}

/** Bu yükten askı başına en fazla kaç tane (ağırlık sınırı hariç). */
export const maxOn = (h: Hardpoint, s: StoreDef): number => (h.single?.includes(s.kind) ? 1 : h.maxN);

/** i. füzenin raydaki yeri; ray tablosu yoksa askının açıklık oranından yaklaşık. */
export function missileSpot(s: AircraftSpec, h: Hardpoint, i: number): readonly [number, number, number] {
  if (h.spots?.length) return h.spots[Math.min(i, h.spots.length - 1)];
  const side = i % 2 ? 1 : -1;
  return [side * (h.kind === 'cheek' ? 1.05 : s.span * 0.5 * (h.at ?? 0.36)), h.kind === 'cheek' ? 0.1 : -0.6, h.kind === 'cheek' ? 1.5 : 0];
}

export interface AircraftStores {
  /** Azami dış yük (kg, yakıt tankları dahil). */
  maxLoad: number;
  hardpoints: Hardpoint[];
  /** keepGuns: bu yükte kalan ana silahlar (spec.guns sırası; ör. bombayla sökülen burun topu). */
  presets: { id: string; name: string; place: Placement[]; keepGuns?: number[] }[];
}

// ---------------------------------------------------------------- mühimmat katalogu

export const BOMBS: Record<string, BombDef> = {
  b50: { name: '50 kg', mass: 50, blastRadius: 18, damage: 35 },
  lb100: { name: '100 lb (45 kg)', mass: 45, blastRadius: 17, damage: 32 },
  b60: { name: '60 kg', mass: 60, blastRadius: 20, damage: 40 },
  b100: { name: '100 kg', mass: 100, blastRadius: 25, damage: 55 },
  lb250: { name: '250 lb (113 kg)', mass: 113, blastRadius: 26, damage: 60 },
  lb500: { name: '500 lb (227 kg)', mass: 227, blastRadius: 38, damage: 90 },
  b250: { name: '250 kg', mass: 250, blastRadius: 40, damage: 95 },
  lb750: { name: '750 lb (373 kg)', mass: 373, blastRadius: 47, damage: 128 },
  lb1000: { name: '1000 lb (454 kg)', mass: 454, blastRadius: 52, damage: 150 },
  b500: { name: '500 kg', mass: 500, blastRadius: 55, damage: 160 },
  b800: { name: '800 kg', mass: 800, blastRadius: 68, damage: 240 },
  b1000: { name: '1000 kg', mass: 1000, blastRadius: 75, damage: 290 },
  b1500: { name: '1500 kg', mass: 1500, blastRadius: 90, damage: 410 },
  b3000: { name: '3000 kg', mass: 3000, blastRadius: 122, damage: 740 },
};

// Yanma süreleri: RP-3 ~1,6 sn, RS-82 0,7 sn; HVAR, S-5 ve SNEB'inki yaklaşık. dragK çap, ağırlık ve kanatlı roketin direncinden (cd ~0,4–0,5)
export const ROCKETS: Record<string, RocketDef> = {
  r82: { id: 'rs82', name: 'RS-82', damage: 60, blastRadius: 16, speed: 360, burn: 0.7, dragK: 2.8e-4, mass: 7 },
  rp3: { id: 'rp3', name: 'RP-3 (60 lb)', damage: 110, blastRadius: 22, speed: 430, burn: 1.6, dragK: 1.3e-4, mass: 36 },
  hvar: { id: 'hvar', name: L('HVAR (5 inç)', 'HVAR (5 in)'), damage: 95, blastRadius: 20, speed: 420, burn: 1.1, dragK: 6e-5, mass: 64 },
  // Gondoldan salvo atılan küçük kanatlı roketler: 57 mm S-5 (~4 kg), 68 mm SNEB (6,8 kg)
  s5: { id: 's5', name: 'S-5', damage: 32, blastRadius: 10, speed: 450, burn: 0.9, dragK: 2.6e-4, mass: 4 },
  sneb: { id: 'sneb', name: 'SNEB', damage: 40, blastRadius: 12, speed: 450, burn: 0.8, dragK: 2.4e-4, mass: 6.8 },
  // 70 mm'lik Mk 4 (8,4 kg; en wikipedia, FFAR): 19'luk gondoldan
  ffar: { id: 'ffar', name: L('70 mm Mk 4', '70 mm Mk 4'), damage: 44, blastRadius: 12.5, speed: 460, burn: 1.1, dragK: 2.2e-4, mass: 8.4 },
};

/**
 * Havadan havaya güdümlü füzeler: bombalar gibi tek katalog. Uçağa göre değişen sayı yok; hangi uçağın hangisini taşıdığı STORES'taki
 * `carriers`. Radar güdümlünün isabeti ayrıca atan uçağın radarına bağlıdır (radars.ts).
 *
 * Kaynaklar: designation-systems.net (AIM-9), F-100D el kitabı (Sidewinder türleri), Wikipedia, hushkit.net (F-8 ve AIM-9C). Kaynağın
 * vermediği uçuş sayıları (cdA, sense, aldanma payları) füzenin belgelenen menzili ve isabetiyle tutacak biçimde seçildi.
 *
 *  - AIM-9B (1956): soğutmasız kurşun sülfür arayıcı yalnız sıcak egzozu görür. Görüş alanı 4°, takip 11°/sn, dönüş sınırı 25°. Thiokol
 *    Mk 17 motoru 17,8 kN ile 2,2 sn yanar, uçak hızının üstüne ~Mach 1,7 ekler. 4,5 kg parça tesirli başlık, atışta en çok ~2 G. 0,9–4,8 km.
 *  - AIM-9E (Hava Kuvvetleri, 1967): B'nin gövdesi, uzun konik burunda elektrikle (Peltier) soğutulan arayıcı: 16,5°/sn, 40°, 2,5° görüş; 7,33
 *    G'ye dek atılır. Motor ve başlık aynı.
 *  - AIM-9J (Hava Kuvvetleri, 1972): E'nin ardılı. Kare uçlu çift delta kanatçıklar dönüşü iki katına çıkarır, güdümün gücü 40 sn yeter, 0,3
 *    sn'de dönmeye başlar.
 *  - AIM-9D (Donanma, 1965): azotla soğutulan arayıcı (2,5°, 12°/sn), 5 sn yanan Hercules Mk 36 motoru (12,8 kN), 11 kg'lık sürekli çubuk başlık.
 *  - AIM-9C (Donanma, 1965): D'nin gövdesinde yarı etkin radar arayıcı; yalnız Crusader'da. Karşıdan da atılır: 3.000 m'de ~6 mil. Kütlesi yaklaşık.
 *  - Firestreak (1957), Red Top (1964), SRAAM (1977'de yalnız deneme atışları; Hunter F.6'dan da): en wikipedia. Boy, çap, açıklık, kütle, başlık ve
 *    menzil oradan; motorun itkisi ve yanma süresi belgelenen hıza göre (Firestreak uçağın hızının üstüne Mach 1,6, Red Top Mach 3,2).
 */
export const MISSILES = {
  aim9b: {
    id: 'aim9b', name: 'AIM-9B Sidewinder', short: 'AIM-9B', seeker: 'ir', length: 2.83, dia: 0.127, span: 0.56,
    mass: 70, propellant: 18.6, thrust: 17800, burn: 2.2, cdA: 0.0095, nMax: 10,
    fov: 4, gimbal: 25, track: 11, aspect: 45, sense: 7200, sunAngle: 6, sunRate: 0.9, groundRate: 0.16, lure: 0.5,
    rangeMin: 900, rangeMax: 4800, navGain: 3.2, guideDelay: 0.5, life: 20,
    fuse: 9, blastRadius: 11, damage: 34, launchG: 2.5, dud: 0.14, rank: 1,
  },
  aim9e: {
    id: 'aim9e', name: 'AIM-9E Sidewinder', short: 'AIM-9E', seeker: 'ir', length: 3, dia: 0.127, span: 0.56,
    mass: 74, propellant: 18.6, thrust: 17800, burn: 2.2, cdA: 0.0089, nMax: 10,
    fov: 2.5, gimbal: 40, track: 16.5, aspect: 52, sense: 10500, sunAngle: 4, sunRate: 0.6, groundRate: 0.1, lure: 0.45,
    rangeMin: 900, rangeMax: 4800, navGain: 3.3, guideDelay: 0.5, life: 20,
    fuse: 9, blastRadius: 11, damage: 34, launchG: 7.3, dud: 0.13, rank: 2,
  },
  aim9j: {
    id: 'aim9j', name: 'AIM-9J Sidewinder', short: 'AIM-9J', seeker: 'ir', length: 3.05, dia: 0.127, span: 0.58,
    mass: 77, propellant: 18.6, thrust: 17800, burn: 2.2, cdA: 0.0092, nMax: 19,
    fov: 2.5, gimbal: 40, track: 16.5, aspect: 55, sense: 11500, sunAngle: 4, sunRate: 0.5, groundRate: 0.08, lure: 0.4,
    rangeMin: 800, rangeMax: 7500, navGain: 3.6, guideDelay: 0.3, life: 40,
    fuse: 9, blastRadius: 11, damage: 34, launchG: 7.3, dud: 0.1, rank: 4,
  },
  aim9d: {
    id: 'aim9d', name: 'AIM-9D Sidewinder', short: 'AIM-9D', seeker: 'ir', length: 2.87, dia: 0.127, span: 0.63,
    mass: 88, propellant: 27.2, thrust: 12800, burn: 5, cdA: 0.0094, nMax: 15,
    fov: 2.5, gimbal: 40, track: 12, aspect: 55, sense: 15000, sunAngle: 3.5, sunRate: 0.5, groundRate: 0.08, lure: 0.4,
    rangeMin: 900, rangeMax: 11000, navGain: 3.4, guideDelay: 0.5, life: 60,
    fuse: 8, blastRadius: 9.5, damage: 62, rod: true, launchG: 4, dud: 0.12, rank: 3,
  },
  aim9c: {
    id: 'aim9c', name: 'AIM-9C Sidewinder', short: 'AIM-9C', seeker: 'sarh', length: 2.87, dia: 0.127, span: 0.63,
    mass: 95, propellant: 27.2, thrust: 12800, burn: 5, cdA: 0.0104, nMax: 15,
    fov: 12, gimbal: 40, track: 12, aspect: 180, sense: 0, sunAngle: 0, sunRate: 0, groundRate: 0, lure: 0.35,
    rangeMin: 1600, rangeMax: 17000, navGain: 3.4, guideDelay: 0.5, life: 60,
    fuse: 8, blastRadius: 9.5, damage: 62, rod: true, launchG: 4, dud: 0.14, rank: 2.5,
  },
  // R-3S (K-13; 1960): Çin'de ele geçen bir AIM-9B'nin kopyası (en wikipedia, K-13). Sayıları AIM-9B'nin aynısı; yalnız boyu, açıklığı ve ağırlığı kendisinin
  r3s: {
    id: 'r3s', name: 'R-3S (K-13)', short: 'R-3S', seeker: 'ir', length: 2.84, dia: 0.127, span: 0.53,
    mass: 75, propellant: 18.6, thrust: 17800, burn: 2.2, cdA: 0.0095, nMax: 10,
    fov: 4, gimbal: 25, track: 11, aspect: 45, sense: 7200, sunAngle: 6, sunRate: 0.9, groundRate: 0.16, lure: 0.5,
    rangeMin: 900, rangeMax: 4800, navGain: 3.2, guideDelay: 0.5, life: 20,
    fuse: 9, blastRadius: 11, damage: 34, launchG: 2.5, dud: 0.14, rank: 1,
  },
  // Firestreak: 22,7 kg'lık başlık (AIM-9B'ninkinin beş katı), ağır ve geniş gövde; yalnız arkadan (en wikipedia)
  firestreak: {
    id: 'firestreak', name: 'Firestreak', short: 'Firestreak', seeker: 'ir', length: 3.19, dia: 0.223, span: 0.75,
    mass: 136, propellant: 35, thrust: 36700, burn: 2, cdA: 0.022, nMax: 15,
    fov: 4, gimbal: 30, track: 11, aspect: 42, sense: 9500, sunAngle: 5, sunRate: 0.8, groundRate: 0.14, lure: 0.5,
    rangeMin: 1200, rangeMax: 6400, navGain: 3.2, guideDelay: 0.5, life: 20,
    fuse: 10, blastRadius: 14, damage: 80, launchG: 3, dud: 0.15, rank: 2,
  },
  // Red Top: 31 kg'lık başlık, soğutulan arayıcı; sesten hızlı uçan hedefi önden de görebilir (oyunda yandan)
  redtop: {
    id: 'redtop', name: 'Red Top', short: 'Red Top', seeker: 'ir', length: 3.32, dia: 0.23, span: 0.91,
    mass: 154, propellant: 42, thrust: 47000, burn: 2, cdA: 0.021, nMax: 18,
    fov: 3, gimbal: 40, track: 14, aspect: 80, sense: 14000, sunAngle: 4, sunRate: 0.5, groundRate: 0.08, lure: 0.4,
    rangeMin: 1000, rangeMax: 12000, navGain: 3.4, guideDelay: 0.5, life: 30,
    fuse: 10, blastRadius: 15, damage: 100, launchG: 4, dud: 0.12, rank: 3.5,
  },
  // SRAAM: borusundan atılan kısa menzilli deneme füzesi; kanadı yok, egzozu saptırılarak döner
  sraam: {
    id: 'sraam', name: 'SRAAM', short: 'SRAAM', seeker: 'ir', length: 2.75, dia: 0.165, span: 0.32,
    mass: 70, propellant: 20, thrust: 20000, burn: 2, cdA: 0.0125, nMax: 19,
    fov: 3, gimbal: 45, track: 16.5, aspect: 55, sense: 9000, sunAngle: 4, sunRate: 0.6, groundRate: 0.1, lure: 0.45,
    rangeMin: 250, rangeMax: 2000, navGain: 3.5, guideDelay: 0.25, life: 8,
    fuse: 8, blastRadius: 10, damage: 34, launchG: 7.3, dud: 0.15, rank: 3,
  },
  // Yerden atılanlar (2027-01-02; aaWeapons.ts'teki araçların füzeleri, uçağa takılmaz). Kullanıcının çizelgesi: azami hız, kütle, yük sınırı, tapa,
  // arkadan / her yönden kilit mesafesi (`front` = ikisinin oranının karesi), güdüm süresi. rangeMin ve rangeMax aracın atış sınırı.
  // MIM-72C (designation-systems.net M-72, FAS): 2,90 m, açıklık 0,63 m; Mk 50 motoru 12,2 kN ile 4,7 sn (yakıtı AIM-9D'ninki kadar); AN/DAW-1 başlık her
  // yönden görür; 12 kg'lık parça tesirli M250 başlık (AIM-9B'ninki 4,5 kg, AIM-9D'ninki 11 kg: 62). cdA azami hızı (720 m/sn) tutar
  mim72c: {
    id: 'mim72c', name: 'MIM-72C', short: 'MIM-72C', seeker: 'ir', length: 2.9, dia: 0.127, span: 0.63,
    mass: 86.3, propellant: 27.2, thrust: 12200, burn: 4.7, cdA: 0.0105, nMax: 16.5,
    fov: 2.5, gimbal: 40, track: 12, aspect: 60, front: 0.09, sense: 12000, sunAngle: 3.5, sunRate: 0.5, groundRate: 0.08, lure: 0.4,
    rangeMin: 500, rangeMax: 6000, navGain: 3.4, guideDelay: 0.5, life: 60,
    fuse: 5, blastRadius: 10, damage: 60, launchG: 20, dud: 0.12, rank: 3,
  },
  // 9M37M (ausairpower.net 9K35; kullanıcının çizelgesi): 2,19 m, açıklık 0,36 m; soğutulan iki renkli başlık her yönden görür; 3 kg'lık çubuk ve
  // parça tesirli başlık; ortalama hızı 517 m/sn. Yakıtı ve itkisi belgesiz: azami (700 m/sn) ve ortalama hızdan
  '9m37m': {
    id: '9m37m', name: '9M37M', short: '9M37M', seeker: 'ir', length: 2.19, dia: 0.12, span: 0.36,
    mass: 39.2, propellant: 11.2, thrust: 9260, burn: 2.6, cdA: 0.006, nMax: 20,
    fov: 3, gimbal: 40, track: 12, aspect: 60, front: 0.085, sense: 11000, sunAngle: 3.5, sunRate: 0.5, groundRate: 0.08, lure: 0.4,
    rangeMin: 800, rangeMax: 5000, navGain: 3.4, guideDelay: 0.5, life: 16,
    fuse: 4, blastRadius: 7.5, damage: 30, rod: true, launchG: 20, dud: 0.12, rank: 2,
  },
} as const satisfies Record<string, MissileDef>;

const bombDrag = (kg: number) => 0.006 + 0.05 * dm.pow(kg / 1000, 0.75);
const bomb = (id: string, name: string, short: string, def: BombDef, families: Family[], requires?: string[]): StoreDef => ({
  id, name, short, kind: 'bomb', mass: def.mass, drag: bombDrag(def.mass), families, bomb: def, requires,
});
/** Güdümlü füze: askıya takılan ad, ağırlık ve sürükleme tanımından; carriers: gerçekte taşıyan uçaklar. */
const missile = (def: MissileDef, carriers: string[], requires: string): StoreDef => ({
  id: def.id, name: def.name, short: def.short, kind: 'missile', mass: def.mass, drag: 0.012 * (def.span / 0.56), families: ['us'], carriers, missile: def, requires: [requires],
});
const tank = (id: string, name: string, fuel: number, empty: number, drag: number, requires: string[], mounts?: HardpointKind[]): StoreDef => ({
  id, name, short: name, kind: 'tank', mass: fuel + empty, drag, fuelKg: fuel, requires, mounts,
});

const DE: Family[] = ['de'];
const SU: Family[] = ['su'];
const UK: Family[] = ['uk'];
const LB: Family[] = ['uk', 'us', 'fr'];
const JP: Family[] = ['jp'];

export const STORES: Record<string, StoreDef> = Object.fromEntries([
  // Alman SC serisi
  bomb('sc50', 'SC 50 bombası (50 kg)', 'SC 50', BOMBS.b50, DE),
  bomb('sc250', 'SC 250 bombası (250 kg)', 'SC 250', BOMBS.b250, DE),
  bomb('sc500', 'SC 500 bombası (500 kg)', 'SC 500', BOMBS.b500, DE),
  bomb('sc1000', 'SC 1000 “Hermann” (1000 kg)', 'SC 1000', BOMBS.b1000, DE, ['w_heavybomb']),
  // Sovyet FAB serisi
  bomb('fab50', 'FAB-50 (50 kg)', 'FAB-50', BOMBS.b50, SU),
  bomb('fab100', 'FAB-100 (100 kg)', 'FAB-100', BOMBS.b100, SU),
  bomb('fab250', 'FAB-250 (250 kg)', 'FAB-250', BOMBS.b250, SU),
  bomb('fab500', 'FAB-500 (500 kg)', 'FAB-500', BOMBS.b500, SU),
  bomb('fab1000', 'FAB-1000 (1000 kg)', 'FAB-1000', BOMBS.b1000, SU, ['w_heavybomb']),
  // Büyük FAB'lar yalnız gerçekte taşıyan yeni bombardımanlarda (ötekilerin dengesi değişmesin)
  { ...bomb('fab1500', 'FAB-1500 (1500 kg)', 'FAB-1500', BOMBS.b1500, SU, ['w_heavybomb']), carriers: ['yak28b', 'tu4'] },
  { ...bomb('fab3000', 'FAB-3000 (3000 kg)', 'FAB-3000', BOMBS.b3000, SU, ['w_heavybomb']), carriers: ['yak28b', 'tu4'] },
  // İngiliz / Amerikan libre serisi
  bomb('lb100', 'AN-M30 (100 lb)', '100 lb', BOMBS.lb100, LB),
  bomb('lb250', 'GP 250 lb (113 kg)', '250 lb', BOMBS.lb250, LB),
  bomb('lb500', 'GP 500 lb (227 kg)', '500 lb', BOMBS.lb500, LB),
  bomb('lb1000', 'GP 1000 lb (454 kg)', '1000 lb', BOMBS.lb1000, LB),
  // F-1'in M117'si (adı 750 lb, dolu 373 kg)
  { ...bomb('m117', 'M117 bombası (750 lb)', 'M117', BOMBS.lb750, LB), carriers: ['f1'] },
  // Japon donanma bombaları
  bomb('jp60', 'Tip 97 No. 6 bombası (60 kg)', 'No. 6', BOMBS.b60, JP),
  bomb('jp250', 'Tip 99 No. 25 bombası (250 kg)', 'No. 25', BOMBS.b250, JP),
  bomb('jp500', 'Tip 2 No. 50 bombası (500 kg)', 'No. 50', BOMBS.b500, JP),
  bomb('jp800', 'Tip 99 No. 80 bombası (800 kg)', 'No. 80', BOMBS.b800, JP, ['w_heavybomb']),
  // Japon ordu bombaları
  bomb('jpa50', 'Tip 94 bombası (50 kg)', '50 kg', BOMBS.b50, JP),
  bomb('jpa100', 'Tip 94 bombası (100 kg)', '100 kg', BOMBS.b100, JP),
  bomb('jpa250', 'Tip 92 bombası (250 kg)', '250 kg', BOMBS.b250, JP),
  // Roketler
  { id: 'rs82', name: 'RS-82 roketi', short: 'RS-82', kind: 'rocket', mass: 7, drag: 0.003, families: SU, rocket: ROCKETS.r82, requires: ['rockets'] },
  { id: 'rp3', name: 'RP-3 roketi (60 lb)', short: 'RP-3', kind: 'rocket', mass: 36, drag: 0.006, families: ['uk'], rocket: ROCKETS.rp3, requires: ['rockets'] },
  { id: 'hvar', name: 'HVAR roketi (5 inç)', short: 'HVAR', kind: 'rocket', mass: 64, drag: 0.006, families: ['us', 'fr'], rocket: ROCKETS.hvar, requires: ['rockets'] },
  // Roket gondolları (2026-12-29): MiG-19'un 8 borulu ORO-57K'sı, G.91'in 19 borulu Matra 116M'i. Boş gondolların ağırlığı yaklaşık (~35 kg)
  { id: 'oro57k', name: 'ORO-57K roket gondolu (8 × S-5)', short: 'ORO-57K', kind: 'rocket', rounds: 8, mass: 67, drag: 0.016, carriers: ['mig19ddr', 'mig19pt', 'mig17'], mounts: ['wing'], rocket: ROCKETS.s5 },
  // 16 borulu UB-16-57U (boş 54, dolu 117 kg): MiG-21 ve Su-7
  { id: 'ub16', name: 'UB-16-57U roket gondolu (16 × S-5)', short: 'UB-16-57U', kind: 'rocket', rounds: 16, mass: 117, drag: 0.018, carriers: ['mig21', 'su7b'], mounts: ['wing'], rocket: ROCKETS.s5 },
  { id: 'matra116', name: 'Matra 116M roket gondolu (19 × SNEB)', short: 'Matra 116M', kind: 'rocket', rounds: 19, mass: 162, drag: 0.022, carriers: ['g91r3'], mounts: ['wing'], rocket: ROCKETS.sneb },
  // Hunter'ın ve Buccaneer'in 18 borulu Matra 155'i (boş ~58 kg)
  { id: 'matra155', name: 'Matra 155 roket gondolu (18 × SNEB)', short: 'Matra 155', kind: 'rocket', rounds: 18, mass: 180, drag: 0.022, carriers: ['hunterf6', 'buccaneers2'], mounts: ['wing'], rocket: ROCKETS.sneb },
  // F-1'in 19 borulu J/LAU-3'ü (LAU-3: boş ~34 kg, 19 × 70 mm roketle ~194 kg)
  { id: 'jlau3', name: 'J/LAU-3 roket gondolu (19 × 70 mm)', short: 'J/LAU-3', kind: 'rocket', rounds: 19, mass: 194, drag: 0.023, carriers: ['f1'], mounts: ['wing'], rocket: ROCKETS.ffar },
  // Havadan havaya füzeler
  { ...missile(MISSILES.aim9b, ['f104a', 'f100d', 'f8u2', 'a4b', 'cl13', 'f104g', 'scimitar', 'buccaneers2', 'f104j', 't2', 'f1'], 'j2_ir'), families: ['us', 'uk'] },
  missile(MISSILES.aim9e, ['f100d', 'f104j', 't2', 'f1'], 'us_aim9e'),
  missile(MISSILES.aim9j, ['f100d'], 'us_aim9j'),
  missile(MISSILES.aim9d, ['f8u2'], 'us_aim9d'),
  missile(MISSILES.aim9c, ['f8u2'], 'us_aim9c'),
  { ...missile(MISSILES.r3s, ['mig19pt', 'mig21'], 'su_r3s'), families: SU },
  { ...missile(MISSILES.firestreak, ['javelin9', 'lightningf6'], 'uk_firestreak'), families: UK },
  { ...missile(MISSILES.redtop, ['lightningf6'], 'uk_redtop'), families: UK },
  { ...missile(MISSILES.sraam, ['hunterf6'], 'uk_sraam'), families: UK },
  // Atılabilir yakıt tankları
  tank('tank150', 'Küçük tank (200 L)', 150, 22, 0.035, ['drop_tanks']),
  tank('tank220', 'Orta tank (300 L)', 220, 28, 0.04, ['drop_tanks']),
  tank('tank300', 'Büyük tank (410 L)', 300, 36, 0.05, ['drop_tanks', 'f_bigtank']),
  tank('tank450', 'Jet tankı (600 L)', 450, 45, 0.045, ['drop_tanks', 'f_bigtank']),
  // F-100, F-84F ve A-4'ün 275–300 galonluk kanat altı tankları
  tank('tank890', 'Büyük jet tankı (1.100 L)', 870, 90, 0.055, ['drop_tanks', 'f_bigtank'], ['center', 'wing']),
  // F-104'ün 170 galonluk kanat ucu ve 195 galonluk kanat altı tankları
  { ...tank('tip500', 'Kanat ucu tankı (645 L)', 500, 60, 0.03, ['j_tiptank'], ['tip']), carriers: ['f104a', 'f104g', 'f104j'] },
  { ...tank('tank575', 'Kanat altı jet tankı (740 L)', 575, 65, 0.05, ['drop_tanks', 'f_bigtank'], ['wing']), carriers: ['f104a', 'f104g', 'f104j'] },
  // MiG-19'un kanat altı tankı
  { ...tank('tank590', 'Kanat altı tankı (760 L)', 590, 65, 0.05, ['drop_tanks', 'f_bigtank'], ['wing']), carriers: ['mig19ddr', 'mig19pt'] },
  // MiG-21'in PTB-490'ı, Su-7'nin gövde altında yan yana duran iki tankı, Yak-23'ün kanat ucu tankları
  { ...tank('tank400', 'Gövde altı tankı (490 L)', 400, 45, 0.035, ['drop_tanks'], ['center']), carriers: ['mig21'] },
  { ...tank('tank510', 'Gövde altı jet tankı (640 L)', 515, 60, 0.03, ['drop_tanks'], ['center']), carriers: ['su7b'] },
  { ...tank('tip150', 'Kanat ucu tankı (195 L)', 155, 20, 0.018, ['drop_tanks'], ['tip']), carriers: ['yak23'] },
  // Hunter'ın 100 ve 230 (imparatorluk) galonluk kanat altı tankları
  { ...tank('tank364', 'Kanat altı tankı (455 L)', 364, 45, 0.03, ['drop_tanks'], ['wing']), carriers: ['hunterf6'] },
  // Scimitar'ın 200 galonluk tankı
  { ...tank('tank727', 'Kanat altı jet tankı (910 L)', 727, 75, 0.045, ['drop_tanks', 'f_bigtank'], ['wing']), carriers: ['scimitar'] },
  { ...tank('tank836', 'Büyük jet tankı (1.045 L)', 836, 90, 0.05, ['drop_tanks', 'f_bigtank'], ['wing']), carriers: ['hunterf6'] },
  // Buccaneer'in 250 galonluk kanat altı tankı
  { ...tank('tank909', 'Kanat altı tankı (1.136 L)', 909, 95, 0.045, ['drop_tanks', 'f_bigtank'], ['wing']), carriers: ['buccaneers2'] },
  // T-2 ve F-1'in 220 galonluk tankı (karında ve kanat altında aynısı)
  { ...tank('tank666', 'Jet tankı (833 L)', 666, 75, 0.045, ['drop_tanks', 'f_bigtank'], ['center', 'wing']), carriers: ['t2', 'f1'] },
  // Attacker'ın 250 galonluk karın tankı: geniş, yassı, gövdenin altına oturur
  tank('tank850', 'Karın tankı (1140 L)', 850, 85, 0.06, ['drop_tanks', 'f_bigtank']),
  tank('tip550', 'Kanat ucu tankı (870 L)', 550, 60, 0.025, ['j_tiptank'], ['tip']),
  // Top gondolu (askı başına bir top)
  // MK 101 (Hs 129 B-2/R2): gövde altı gondolda 30 mm top, 30 mermilik şarjör; dakikada ~250 atış, ağır ve yavaş (yaklaşık değerler)
  {
    id: 'pod101', name: 'MK 101 top gondolu', short: '30 mm gondol', kind: 'gunpod', mass: 230, drag: 0.035, families: DE,
    gun: {
      name: '30 mm MK 101 (gondol)', caliber: 'cannon', mount: 'pod', x: 0, paired: false,
      rate: 250 / 60, damage: 18, muzzleVel: 760, dispersion: 0.018, range: 750, ammo: 30, type: 'mk101', count: 1, rpm: 250,
    },
  },
  {
    id: 'pod151', name: 'MG 151/20 top gondolu', short: '20 mm gondol', kind: 'gunpod', mass: 135, drag: 0.03, families: DE,
    gun: {
      name: '20 mm MG 151/20 (gondol)', caliber: 'cannon', mount: 'pod', x: 0, paired: false,
      rate: 700 / 60, damage: 6, muzzleVel: 790, dispersion: 0.017, range: 700, ammo: 135, type: 'mg151', count: 1, rpm: 700,
    },
  },
  // Vickers S (Hurricane IID ve IV; Vickers 40 mm Class S gun, wikipedia): kanat altında 40 mm tanksavar topu, 15 mermilik
  // şarjör, dakikada ~100 atış, 1,4 kg zırh delici mermi 570 m/sn. Top 134–150 kg; kaporta ve cephaneyle ~190 kg (yaklaşık)
  {
    id: 'podvs', name: 'Vickers S top gondolu', short: '40 mm gondol', kind: 'gunpod', mass: 190, drag: 0.035, families: ['uk'],
    gun: {
      name: '40 mm Vickers S (gondol)', caliber: 'cannon', mount: 'pod', x: 0, paired: false,
      rate: 100 / 60, damage: 22, muzzleVel: 570, dispersion: 0.015, range: 800, ammo: 15, type: 'vickerss', count: 1, rpm: 100,
    },
  },
].map((s) => {
  const d = s as StoreDef;
  return [d.id, { ...d, name: storeName(d.name), short: storeName(d.short), gun: d.gun && { ...d.gun, name: storeName(d.gun.name) } }];
}));

export const STORE_KIND_NAMES: Record<StoreKind, string> = {
  bomb: L('Bomba', 'Bomb'), rocket: L('Roket', 'Rocket'), tank: L('Yakıt tankı', 'Fuel tank'), gunpod: L('Top gondolu', 'Gun pod'),
  missile: L('Havadan havaya füze', 'Air-to-air missile'),
};

export function familyOf(origin: string): Family {
  if (origin === 'Almanya') return 'de';
  if (origin === 'Sovyetler Birliği') return 'su';
  if (origin === 'ABD') return 'us';
  if (origin === 'Fransa') return 'fr';
  if (origin === 'Japonya') return 'jp';
  return 'uk';
}

// ---------------------------------------------------------------- askı noktaları

const hp = (id: string, name: string, kind: HardpointKind, pylons: number, maxN: number, cap: number, accepts: StoreKind[], o: Partial<Hardpoint> = {}): Hardpoint => ({
  id, kind, pylons, maxN, cap, accepts, ...o, name: storeName(o.name ?? name),
});
const C = (cap: number, accepts: StoreKind[], maxN = 1, o: Partial<Hardpoint> = {}) => hp('c', 'Gövde altı', 'center', 1, maxN, cap, accepts, o);
const W = (cap: number, accepts: StoreKind[], maxN = 1, o: Partial<Hardpoint> = {}) => hp('w', 'Kanat altı', 'wing', 2, maxN, cap, accepts, { at: 0.36, ...o });
const R = (maxN: number, o: Partial<Hardpoint> = {}) => hp('r', 'Roket rayları', 'rail', 2, maxN, 400, ['rocket'], { at: 0.62, ...o });
const P = (h: string, store: string, n = 1, side?: 1 | -1): Placement => (side ? { hp: h, store, n, side } : { hp: h, store, n });

export const STORE_TABLE: Record<string, AircraftStores> = {
  // ---------------------------------------------------------- avcılar
  // Hurricane I ve Spitfire I: 200 L'lik tank (172 kg, dolu) askıya sığar
  hurricane1: { maxLoad: 350, hardpoints: [W(180, ['tank'])], presets: [{ id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] }] },
  // Sea Hurricane IC: IIC kanadının askıları (iki 250 lb, sonra iki 500 lb bomba ya da iki 44 galonluk tank; historyofwar.org)
  seahurricane1c: {
    maxLoad: 460, hardpoints: [W(230, ['bomb', 'tank'], 1, { at: 0.36 })],
    presets: [
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] },
      { id: 'fb', name: '2 × 250 lb', place: [P('w', 'lb250')] },
    ],
  },
  spitfire1: { maxLoad: 180, hardpoints: [C(180, ['tank'])], presets: [{ id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank150')] }] },
  spitfire5: {
    maxLoad: 480, hardpoints: [C(250, ['bomb', 'tank']), W(120, ['bomb'])],
    presets: [
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
      { id: 'fb', name: 'Avcı-bombardıman: 1 × 500 lb', place: [P('c', 'lb500')] },
      { id: 'fb3', name: '1 × 500 lb + 2 × 250 lb', place: [P('c', 'lb500'), P('w', 'lb250')] },
    ],
  },
  spitfire9: {
    maxLoad: 480, hardpoints: [C(250, ['bomb', 'tank']), W(120, ['bomb'])],
    presets: [
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
      { id: 'fb', name: 'Avcı-bombardıman: 1 × 500 lb', place: [P('c', 'lb500')] },
      { id: 'fb3', name: '1 × 500 lb + 2 × 250 lb', place: [P('c', 'lb500'), P('w', 'lb250')] },
    ],
  },
  spitfire14: {
    maxLoad: 480, hardpoints: [C(250, ['bomb', 'tank']), W(120, ['bomb'])],
    presets: [
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
      { id: 'fb', name: 'Avcı-bombardıman: 1 × 500 lb', place: [P('c', 'lb500')] },
      { id: 'fb3', name: '1 × 500 lb + 2 × 250 lb', place: [P('c', 'lb500'), P('w', 'lb250')] },
    ],
  },
  meteor3: { maxLoad: 600, hardpoints: [C(500, ['tank'])], presets: [{ id: 'tank', name: 'Karın tankı', place: [P('c', 'tank450')] }] },
  // Meteor F.8: karın tankı; nasellerin dışında birer bomba askısı (2 × 1000 lb), dış kanatta dörder RP-3 rayı
  meteor8: {
    maxLoad: 1000, hardpoints: [C(500, ['tank']), W(454, ['bomb'], 1, { at: 0.62 }), R(4, { at: 0.78 })],
    presets: [
      { id: 'tank', name: 'Karın tankı', place: [P('c', 'tank450')] },
      { id: 'rp3', name: '8 × RP-3 roket', place: [P('r', 'rp3', 4)] },
      { id: 'rp3t', name: '8 × RP-3 + karın tankı', place: [P('r', 'rp3', 4), P('c', 'tank450')] },
      { id: 'heavy', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
    ],
  },
  // Attacker FB.1: büyük karın tankı (250 galon), kanat altında birer bomba askısı (2 × 1000 lb), dış kanatta dörder RP-3 rayı
  attacker: {
    maxLoad: 1250, hardpoints: [C(950, ['tank']), W(454, ['bomb'], 1, { at: 0.52 }), R(4, { at: 0.72 })],
    presets: [
      { id: 'tank', name: 'Karın tankı', place: [P('c', 'tank850')] },
      { id: 'rp3', name: '8 × RP-3 roket', place: [P('r', 'rp3', 4)] },
      { id: 'rp3t', name: '8 × RP-3 + karın tankı', place: [P('r', 'rp3', 4), P('c', 'tank850')] },
      { id: 'heavy', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
    ],
  },
  f86f: {
    // Askılar ana bacağın dışında (CL-13'teki gibi): 0,3'te tank bacağın içinden geçiyordu
    maxLoad: 1600, hardpoints: [W(500, ['bomb', 'tank'], 1, { name: 'Kanat altı (iç)', at: 0.4 }), hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 240, ['bomb'], { at: 0.57 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank450')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fb4', name: '2 × 1000 lb + 2 × 500 lb', place: [P('w', 'lb1000'), P('o', 'lb500')] },
    ],
  },
  // F-86F-40: F-86F'nin dört askısı
  f86f40: {
    maxLoad: 1600, hardpoints: [W(500, ['bomb', 'tank'], 1, { name: 'Kanat altı (iç)', at: 0.3 }), hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 240, ['bomb'], { at: 0.55 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank450')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fb4', name: '2 × 1000 lb + 2 × 500 lb', place: [P('w', 'lb1000'), P('o', 'lb500')] },
    ],
  },
  // CL-13 Mk.6: F-86F'nin dört askısı; takımla iç askı arasında iki kısa Sidewinder rayı (füzenin burnu hücum kenarının önünde)
  cl13: {
    maxLoad: 1600,
    hardpoints: [
      hp('m', 'Kanat altı (füze)', 'wing', 2, 1, 120, ['missile'], { at: 0.304, spots: [[-1.72, -0.97, 1.35], [1.72, -0.97, 1.35]] }),
      W(500, ['bomb', 'tank'], 1, { name: 'Kanat altı (iç)', at: 0.4 }), hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 240, ['bomb'], { at: 0.57 }),
    ],
    presets: [
      { id: 'aim9', name: '2 × AIM-9B', place: [P('m', 'aim9b')] },
      { id: 'aim9t', name: '2 × AIM-9B + iki dış tank', place: [P('m', 'aim9b'), P('w', 'tank450')] },
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank450')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fb4', name: '2 × 1000 lb + 2 × 500 lb', place: [P('w', 'lb1000'), P('o', 'lb500')] },
    ],
  },
  // F9F-2B: iç askılarda birer 1.000 lb, dışta üçer HVAR ya da küçük bomba (yakıt tankları kanat ucunda sabit)
  f9f2: {
    maxLoad: 1360, hardpoints: [W(454, ['bomb'], 1, { name: 'Kanat altı (iç)', at: 0.355 }), R(3, { at: 0.52 })],
    presets: [
      { id: 'rk', name: '6 × HVAR roket', place: [P('r', 'hvar', 3)] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'mix', name: '2 × 500 lb + 6 × HVAR', place: [P('w', 'lb500'), P('r', 'hvar', 3)] },
    ],
  },
  // F-84F: içte 450 galonluk tank ya da 2.000 lb'ye dek bomba, dışta 1.000 lb; roketler dış kanatta
  f84f: {
    maxLoad: 2720,
    hardpoints: [W(960, ['bomb', 'tank'], 1, { name: 'Kanat altı (iç)', at: 0.37 }), hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 454, ['bomb'], { at: 0.72 }), R(4, { at: 0.8 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank890')] },
      { id: 'fb4', name: '4 × 1000 lb', place: [P('w', 'lb1000'), P('o', 'lb1000')] },
      { id: 'rk', name: '8 × HVAR + iki dış tank', place: [P('r', 'hvar', 4), P('w', 'tank890')] },
    ],
  },
  // Batı Almanya'nın F-84F'i: aynı askılar (roket düğümü Almanya'nın ağacında yok)
  f84fde: {
    maxLoad: 2720,
    hardpoints: [W(960, ['bomb', 'tank'], 1, { name: 'Kanat altı (iç)', at: 0.37 }), hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 454, ['bomb'], { at: 0.72 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank890')] },
      { id: 'fb4', name: '4 × 1000 lb', place: [P('w', 'lb1000'), P('o', 'lb1000')] },
    ],
  },
  // F-104A: kanat uçlarında birer Sidewinder rayı ya da 170 galonluk tank, kanat altında 195 galonluk tank (A hizmette bomba taşımadı)
  f104a: {
    maxLoad: 2400,
    hardpoints: [
      hp('t', 'Kanat ucu', 'tip', 2, 1, 570, ['missile', 'tank'], { at: 1, spots: [[-3.5, -0.33, -1.1], [3.5, -0.33, -1.1]] }),
      W(660, ['tank'], 1, { at: 0.6 }),
    ],
    presets: [
      { id: 'aim9', name: '2 × AIM-9B', place: [P('t', 'aim9b')] },
      { id: 'aim9t', name: '2 × AIM-9B + iki dış tank', place: [P('t', 'aim9b'), P('w', 'tank575')] },
      { id: 'tank', name: 'Kanat ucu tankları', place: [P('t', 'tip500')] },
      { id: 'tank4', name: 'Kanat ucu tankları + iki dış tank', place: [P('t', 'tip500'), P('w', 'tank575')] },
    ],
  },
  // G.91 R/3: kanat altında dört askı, toplam 680 kg (1.500 lb; en wikipedia). İçte 500 lb'lik bomba, tank ya da 19'lu roket gondolu, dışta 250 lb'lik bomba
  g91r3: {
    maxLoad: 680,
    hardpoints: [W(250, ['bomb', 'tank', 'rocket'], 1, { name: 'Kanat altı (iç)', at: 0.47 }), hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 120, ['bomb'], { at: 0.654 })],
    presets: [
      { id: 'fb4', name: '2 × 500 lb + 2 × 250 lb', place: [P('w', 'lb500'), P('o', 'lb250')] },
      { id: 'rk', name: '2 × Matra 116M (38 roket) + 2 × 250 lb', place: [P('w', 'matra116'), P('o', 'lb250')] },
      { id: 'rkt', name: '2 × Matra 116M (38 roket)', place: [P('w', 'matra116')] },
      { id: 'fbt', name: '2 × 250 lb + iki dış tank', place: [P('o', 'lb250'), P('w', 'tank150')] },
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank220')] },
    ],
  },
  // MiG-19S: kanat altında, ana takımın dışında birer askı: 250 kg'lık bomba ya da 760 L tank. Onun iç yanında 8'li ORO-57K roket gondolu
  mig19ddr: {
    maxLoad: 1320,
    hardpoints: [W(660, ['bomb', 'tank'], 1, { at: 0.62 }), hp('r', 'Kanat altı (iç)', 'wing', 2, 1, 100, ['rocket'], { at: 0.52 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank590')] },
      { id: 'fb', name: '2 × FAB-250', place: [P('w', 'fab250')] },
      { id: 'rk', name: '2 × ORO-57K (16 roket) + 2 × FAB-250', place: [P('r', 'oro57k'), P('w', 'fab250')] },
      { id: 'rkt', name: '2 × ORO-57K (16 roket)', place: [P('r', 'oro57k')] },
    ],
  },
  // MiG-19PT: MiG-19S'in askıları; içteki askıda R-3S rayı
  mig19pt: {
    maxLoad: 1500,
    hardpoints: [W(660, ['bomb', 'tank'], 1, { at: 0.62 }), hp('r', 'Kanat altı (iç)', 'wing', 2, 1, 110, ['missile', 'rocket'], { at: 0.52 })],
    presets: [
      { id: 'r3', name: '2 × R-3S', place: [P('r', 'r3s')] },
      { id: 'r3t', name: '2 × R-3S + iki dış tank', place: [P('r', 'r3s'), P('w', 'tank590')] },
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank590')] },
      { id: 'fb', name: '2 × FAB-250', place: [P('w', 'fab250')] },
      { id: 'rkt', name: '2 × ORO-57K (16 roket)', place: [P('r', 'oro57k')] },
    ],
  },
  // MiG-17F: ana takımın dışında birer askı: 400 L tank, 250 kg'lık bomba ya da ORO-57K
  mig17: {
    maxLoad: 720,
    hardpoints: [W(360, ['bomb', 'tank', 'rocket'], 1, { at: 0.44 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank300')] },
      { id: 'fb', name: '2 × FAB-250', place: [P('w', 'fab250')] },
      { id: 'rkt', name: '2 × ORO-57K (16 roket)', place: [P('w', 'oro57k')] },
    ],
  },
  // MiG-21F-13: kanat altında birer askı (R-3S, roket gondolu ya da bomba), gövde altında tank
  mig21: {
    maxLoad: 1450,
    hardpoints: [W(500, ['missile', 'rocket', 'bomb'], 1, { at: 0.55 }), C(450, ['tank'])],
    presets: [
      { id: 'r3', name: '2 × R-3S', place: [P('w', 'r3s')] },
      { id: 'r3t', name: '2 × R-3S + gövde altı tank', place: [P('w', 'r3s'), P('c', 'tank400')] },
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank400')] },
      { id: 'fb', name: '2 × FAB-250', place: [P('w', 'fab250')] },
      { id: 'fb5', name: '2 × FAB-500', place: [P('w', 'fab500')] },
      { id: 'rkt', name: '2 × UB-16-57U (32 roket)', place: [P('w', 'ub16')] },
    ],
  },
  // Su-7B: kanat altında iki, gövde altında yan yana iki askı; toplam 2.000 kg (ru ve en wikipedia)
  // (2 × FAB-500 ile iki dolu gövde tankı 2.150 kg: sınır buna göre)
  su7b: {
    maxLoad: 2150,
    hardpoints: [W(500, ['bomb', 'rocket'], 1, { at: 0.56 }), C(1160, ['bomb', 'tank'], 2, { each: 580 })],
    presets: [
      { id: 'fbt', name: '2 × FAB-500 + iki gövde tankı', place: [P('w', 'fab500'), P('c', 'tank510', 2)] },
      { id: 'fb4', name: '4 × FAB-500', place: [P('w', 'fab500'), P('c', 'fab500', 2)] },
      { id: 'fb2', name: '4 × FAB-250', place: [P('w', 'fab250'), P('c', 'fab250', 2)] },
      { id: 'rk', name: '2 × UB-16-57U (32 roket) + 2 × FAB-500', place: [P('w', 'ub16'), P('c', 'fab500', 2)] },
      { id: 'rkt', name: '2 × UB-16-57U + iki gövde tankı', place: [P('w', 'ub16'), P('c', 'tank510', 2)] },
      { id: 'tank', name: 'İki gövde tankı', place: [P('c', 'tank510', 2)] },
    ],
  },
  // Yak-23: kanat uçlarında birer 195 L tank; kanat altında birer küçük bomba (60 kg; oyunda FAB-50)
  yak23: {
    maxLoad: 460,
    hardpoints: [hp('t', 'Kanat ucu', 'tip', 2, 1, 180, ['tank'], { at: 1 }), W(60, ['bomb'], 1, { at: 0.5 })],
    presets: [
      { id: 'tank', name: 'Kanat ucu tankları', place: [P('t', 'tip150')] },
      { id: 'fb', name: '2 × FAB-50', place: [P('w', 'fab50')] },
    ],
  },
  // Venom FB.4: iki 1.000 lb bomba ya da sekiz RP-3 (wikipedia); kanat ucu tankları hep takılı
  venomfb4: {
    maxLoad: 910, hardpoints: [W(454, ['bomb'], 1, { at: 0.455 }), R(4, { at: 0.5 })],
    presets: [
      { id: 'rk', name: '8 × RP-3 roket', place: [P('r', 'rp3', 4)] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fb5', name: '2 × 500 lb', place: [P('w', 'lb500')] },
    ],
  },
  // Javelin FAW.9: kanat altında öne uzanan dört büyük askıda birer Firestreak; yerleri görselden ölçüldü
  javelin9: {
    maxLoad: 560,
    hardpoints: [
      W(140, ['missile'], 1, { name: 'Kanat altı (iç)', at: 0.52, spots: [[-4.154, -1.251, 0.492], [4.154, -1.251, 0.492]] }),
      hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 140, ['missile'], { at: 0.65, spots: [[-5.135, -1.301, -0.442], [5.135, -1.301, -0.442]] }),
    ],
    presets: [
      { id: 'fs', name: '4 × Firestreak', place: [P('w', 'firestreak'), P('o', 'firestreak')] },
      { id: 'fs2', name: '2 × Firestreak', place: [P('w', 'firestreak')] },
    ],
  },
  // Scimitar F.1: dört kanat altı askısı (wikipedia): 4 × 1.000 lb bomba, 200 galonluk tank ya da Sidewinder; 16 roket. Dış askının füzesi görselden
  // ölçüldü; iç askının yeri yaklaşık. Gerçekte roketler askı başına dörder; oyunda raylarda yan yana
  scimitar: {
    maxLoad: 3700,
    hardpoints: [
      W(950, ['bomb', 'tank', 'missile'], 1, { name: 'Kanat altı (iç)', at: 0.459, spots: [[-2.6, -0.93, 0.42], [2.6, -0.93, 0.42]] }),
      hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 950, ['bomb', 'tank', 'missile'], { at: 0.657, spots: [[-3.74, -0.937, -0.69], [3.74, -0.937, -0.69]] }),
      R(8, { at: 0.66 }),
    ],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank727')] },
      { id: 'tank4', name: 'Dört dış tank', place: [P('w', 'tank727'), P('o', 'tank727')] },
      { id: 'aim9', name: '4 × AIM-9B', place: [P('w', 'aim9b'), P('o', 'aim9b')] },
      { id: 'aim9t', name: '2 × AIM-9B + iki dış tank', place: [P('w', 'tank727'), P('o', 'aim9b')] },
      { id: 'fb', name: '4 × 1000 lb', place: [P('w', 'lb1000'), P('o', 'lb1000')] },
      { id: 'fbt', name: '2 × 1000 lb + iki dış tank', place: [P('w', 'tank727'), P('o', 'lb1000')] },
      { id: 'rk', name: '16 × RP-3 roket', place: [P('r', 'rp3', 8)] },
    ],
  },
  // Lightning F.6: gövdenin iki yanındaki yatay kollarda birer Red Top ya da Firestreak; yerleri görsellerden ölçüldü
  lightningf6: {
    maxLoad: 320,
    hardpoints: [hp('k', 'Gövde yanı kolları', 'cheek', 2, 1, 160, ['missile'], { at: 0.2, spots: [[-1.046, -0.72, 3.02], [1.046, -0.72, 3.02]] })],
    presets: [
      { id: 'rt', name: '2 × Red Top', place: [P('k', 'redtop')] },
      { id: 'fs', name: '2 × Firestreak', place: [P('k', 'firestreak')] },
    ],
  },
  // Hunter F.6: dört kanat altı askısı, toplam 7.400 lb (wikipedia). İçte 1.000 lb bomba, tank, Matra 155 ya da (1977 denemeleri) iki SRAAM borusu;
  // dışta bomba, 100 galonluk tank ya da Matra 155. Boruların yeri fotoğraftan ölçüldü
  hunterf6: {
    maxLoad: 3350,
    hardpoints: [
      W(950, ['bomb', 'tank', 'rocket', 'missile'], 2, {
        name: 'Kanat altı (iç)', at: 0.565, single: ['bomb', 'tank', 'rocket'],
        spots: [[-2.805, -0.665, -0.315], [2.805, -0.665, -0.315], [-3.095, -0.665, -0.315], [3.095, -0.665, -0.315]],
      }),
      hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 454, ['bomb', 'tank', 'rocket'], { at: 0.75 }),
    ],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank364')] },
      { id: 'tankb', name: 'Büyük dış tanklar', place: [P('w', 'tank836')] },
      { id: 'tank4', name: 'Büyük dış tanklar + iki tank', place: [P('w', 'tank836'), P('o', 'tank364')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fb4', name: '4 × 1000 lb', place: [P('w', 'lb1000'), P('o', 'lb1000')] },
      { id: 'rk', name: '4 × Matra 155 (72 roket)', place: [P('w', 'matra155'), P('o', 'matra155')] },
      { id: 'rkb', name: '2 × Matra 155 + 2 × 1000 lb', place: [P('w', 'lb1000'), P('o', 'matra155')] },
      { id: 'sraam', name: '4 × SRAAM', place: [P('w', 'sraam', 2)] },
      { id: 'sraamt', name: '4 × SRAAM + iki dış tank', place: [P('w', 'sraam', 2), P('o', 'tank364')] },
    ],
  },
  // F-104G: beş askı (de.wikipedia: 5 × 500 lb ya da 2 × 1.000 lb, dört Sidewinder rayı, dört 645–740 L tank). Kanat uçlarında füze ya da tank, gövde
  // altında tek bomba ya da "katamaran" denen iki füzelik ray, kanat altında bomba ya da tank
  f104g: {
    maxLoad: 2400,
    hardpoints: [
      hp('t', 'Kanat ucu', 'tip', 2, 1, 570, ['missile', 'tank'], { at: 1, spots: [[-3.5, -0.33, -1.1], [3.5, -0.33, -1.1]] }),
      W(660, ['bomb', 'tank'], 1, { at: 0.6 }),
      C(910, ['bomb', 'missile'], 2, { single: ['bomb'], spots: [[-0.37, -0.93, 2.15], [0.37, -0.93, 2.15]] }),
    ],
    presets: [
      { id: 'aim9', name: '4 × AIM-9B', place: [P('t', 'aim9b'), P('c', 'aim9b', 2)] },
      { id: 'aim9t', name: '4 × AIM-9B + iki dış tank', place: [P('t', 'aim9b'), P('c', 'aim9b', 2), P('w', 'tank575')] },
      { id: 'tank', name: 'Kanat ucu tankları', place: [P('t', 'tip500')] },
      { id: 'tank4', name: 'Kanat ucu tankları + iki dış tank', place: [P('t', 'tip500'), P('w', 'tank575')] },
      { id: 'fb', name: '3 × 1000 lb', place: [P('w', 'lb1000'), P('c', 'lb1000')] },
      { id: 'fbt', name: '3 × 500 lb + uç tankları', place: [P('w', 'lb500'), P('c', 'lb500'), P('t', 'tip500')] },
    ],
  },
  // F-104J: G'nin askıları; yalnız füze ve tank (bomba donanımı yok)
  f104j: {
    maxLoad: 2000,
    hardpoints: [
      hp('t', 'Kanat ucu', 'tip', 2, 1, 570, ['missile', 'tank'], { at: 1, spots: [[-3.5, -0.33, -1.1], [3.5, -0.33, -1.1]] }),
      W(660, ['tank'], 1, { at: 0.6 }),
      C(200, ['missile'], 2, { spots: [[-0.37, -0.93, 2.15], [0.37, -0.93, 2.15]] }),
    ],
    presets: [
      { id: 'aim9', name: '4 × AIM-9B', place: [P('t', 'aim9b'), P('c', 'aim9b', 2)] },
      { id: 'aim9t', name: '4 × AIM-9B + iki dış tank', place: [P('t', 'aim9b'), P('c', 'aim9b', 2), P('w', 'tank575')] },
      { id: 'aim9e', name: '4 × AIM-9E', place: [P('t', 'aim9e'), P('c', 'aim9e', 2)] },
      { id: 'tank', name: 'Kanat ucu tankları', place: [P('t', 'tip500')] },
      { id: 'tank4', name: 'Kanat ucu tankları + iki dış tank', place: [P('t', 'tip500'), P('w', 'tank575')] },
    ],
  },
  // T-2: kanat uçlarında birer Sidewinder rayı, karında ve kanat altında tank askısı (en wikipedia)
  t2: {
    maxLoad: 2400,
    hardpoints: [
      hp('t', 'Kanat ucu', 'tip', 2, 1, 120, ['missile'], { at: 1, spots: [[-4.075, 0.09, -1.5], [4.075, 0.09, -1.5]] }),
      C(760, ['tank']), W(760, ['tank'], 1, { at: 0.44 }),
    ],
    presets: [
      { id: 'aim9', name: '2 × AIM-9B', place: [P('t', 'aim9b')] },
      { id: 'aim9t', name: '2 × AIM-9B + gövde altı tank', place: [P('t', 'aim9b'), P('c', 'tank666')] },
      { id: 'aim9e', name: '2 × AIM-9E', place: [P('t', 'aim9e')] },
      { id: 'aim9et', name: '2 × AIM-9E + gövde altı tank', place: [P('t', 'aim9e'), P('c', 'tank666')] },
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank666')] },
      { id: 'tank3', name: 'Üç dış tank', place: [P('w', 'tank666'), P('c', 'tank666')] },
    ],
  },
  // F-1: yedi askı, en çok 2.720 kg (en wikipedia, FAS); dış kanat askısında ve uçta Sidewinder, kanat altında roket gondolu, üç tank
  f1: {
    maxLoad: 2730,
    hardpoints: [
      hp('t', 'Kanat ucu', 'tip', 2, 1, 120, ['missile'], { at: 1, spots: [[-4.075, 0.09, -1.5], [4.075, 0.09, -1.5]] }),
      C(960, ['bomb', 'tank'], 2), W(960, ['bomb', 'tank', 'rocket'], 2, { name: 'Kanat altı (iç)', at: 0.44, single: ['tank', 'rocket'] }),
      hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 480, ['bomb', 'rocket', 'missile'], { at: 0.685, spots: [[-2.7, 0.13, -0.8], [2.7, 0.13, -0.8]] }),
    ],
    presets: [
      { id: 'fb5', name: '5 × M117 (750 lb)', place: [P('c', 'm117'), P('w', 'm117'), P('o', 'm117')] },
      { id: 'fb8', name: '8 × 500 lb', place: [P('c', 'lb500', 2), P('w', 'lb500', 2), P('o', 'lb500')] },
      { id: 'fbt', name: '4 × 500 lb + gövde altı tank', place: [P('c', 'tank666'), P('w', 'lb500'), P('o', 'lb500')] },
      { id: 'rk', name: '4 × J/LAU-3 (76 roket)', place: [P('w', 'jlau3'), P('o', 'jlau3')] },
      { id: 'rkt', name: '4 × J/LAU-3 + gövde altı tank', place: [P('c', 'tank666'), P('w', 'jlau3'), P('o', 'jlau3')] },
      { id: 'aim9', name: '4 × AIM-9B + gövde altı tank', place: [P('t', 'aim9b'), P('o', 'aim9b'), P('c', 'tank666')] },
      { id: 'aim9e', name: '4 × AIM-9E + gövde altı tank', place: [P('t', 'aim9e'), P('o', 'aim9e'), P('c', 'tank666')] },
      { id: 'tank', name: 'Üç dış tank', place: [P('w', 'tank666'), P('c', 'tank666')] },
    ],
  },
  // F-100D: iç askılarda ikişer Sidewinder (Type IX çift ray; B, E ve J), ortada tank ya da bomba, dışta bomba (7.040 lb). Rayların yeri
  // fotoğraftan: iki füze 41 cm arayla, dıştaki 7 cm yukarıda (yan yana kanatçıklar üst üste geçer, değmez); önce dıştakiler ateşlenir
  f100d: {
    maxLoad: 3190,
    hardpoints: [
      hp('i', 'Kanat altı (iç)', 'wing', 2, 2, 454, ['bomb', 'missile'], { at: 0.237, fork: [1.4, -0.6], spots: [[-1.158, -0.825, 1.26], [1.158, -0.825, 1.26], [-1.572, -0.755, 1.26], [1.572, -0.755, 1.26]] }),
      W(960, ['bomb', 'tank'], 1, { name: 'Kanat altı (orta)', at: 0.455 }),
      hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 454, ['bomb'], { at: 0.667 }),
    ],
    presets: [
      { id: 'aim9', name: '4 × AIM-9B', place: [P('i', 'aim9b', 2)] },
      { id: 'aim9t', name: '4 × AIM-9B + iki dış tank', place: [P('i', 'aim9b', 2), P('w', 'tank890')] },
      { id: 'aim9e', name: '4 × AIM-9E', place: [P('i', 'aim9e', 2)] },
      { id: 'aim9et', name: '4 × AIM-9E + iki dış tank', place: [P('i', 'aim9e', 2), P('w', 'tank890')] },
      { id: 'aim9j', name: '4 × AIM-9J', place: [P('i', 'aim9j', 2)] },
      { id: 'aim9jt', name: '4 × AIM-9J + iki dış tank', place: [P('i', 'aim9j', 2), P('w', 'tank890')] },
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank890')] },
      { id: 'fb4', name: '4 × 500 lb + iki dış tank', place: [P('i', 'lb500'), P('o', 'lb500'), P('w', 'tank890')] },
    ],
  },
  // F8U-2: gövde yanlarında Y askılar, yanda iki ray (F-8C'nin kanat altı askısı yoktu); B, D ve radar güdümlü C
  f8u2: {
    maxLoad: 400,
    hardpoints: [hp('k', 'Gövde yanı rayları', 'cheek', 2, 2, 200, ['missile'], { at: 0.2, spots: [[-1.06, 0.39, 3.22], [1.06, 0.39, 3.22], [-1.06, -0.25, 2.78], [1.06, -0.25, 2.78]] })],
    presets: [
      { id: 'aim9', name: '4 × AIM-9B', place: [P('k', 'aim9b', 2)] },
      { id: 'aim9x2', name: '2 × AIM-9B', place: [P('k', 'aim9b')] },
      { id: 'aim9d', name: '4 × AIM-9D', place: [P('k', 'aim9d', 2)] },
      { id: 'aim9dc', name: '2 × AIM-9D + 2 × AIM-9C', place: [P('k', 'aim9d', 2, 1), P('k', 'aim9c', 2, -1)] },
    ],
  },
  // A-4B: gövde altı 3.500 lb, kanat altları 1.200 lb (dolu 300 galonluk tank da taşırdı); Sidewinder kanat askılarında
  a4b: {
    maxLoad: 2270, hardpoints: [C(960, ['bomb', 'tank'], 2), W(960, ['bomb', 'tank', 'missile'], 1, { at: 0.455 })],
    presets: [
      { id: 'lb1000x3', name: '3 × 1000 lb', place: [P('c', 'lb1000'), P('w', 'lb1000')] },
      { id: 'lb1000t', name: '2 × 1000 lb + Büyük jet tankı', place: [P('w', 'lb1000'), P('c', 'tank890')] },
      { id: 'lb500x4', name: '4 × 500 lb', place: [P('c', 'lb500', 2), P('w', 'lb500')] },
      { id: 'aim9', name: '2 × AIM-9B + Büyük jet tankı', place: [P('w', 'aim9b'), P('c', 'tank890')] },
    ],
  },
  bf109e: {
    maxLoad: 300, hardpoints: [C(250, ['bomb', 'tank'], 4)],
    presets: [
      { id: 'fb', name: 'Jabo: 1 × SC 250', place: [P('c', 'sc250')] },
      { id: 'fb4', name: 'Jabo: 4 × SC 50', place: [P('c', 'sc50', 4)] },
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
    ],
  },
  bf109f: {
    maxLoad: 350, hardpoints: [C(250, ['bomb', 'tank'], 4)],
    presets: [
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
      { id: 'fb', name: 'Jabo: 1 × SC 250', place: [P('c', 'sc250')] },
      { id: 'fb4', name: 'Jabo: 4 × SC 50', place: [P('c', 'sc50', 4)] },
    ],
  },
  bf109g: {
    maxLoad: 600, hardpoints: [C(500, ['bomb', 'tank'], 4), W(140, ['gunpod'], 1, { at: 0.42 })],
    presets: [
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
      { id: 'r6', name: 'Kanat altı top gondolları (2 × 20 mm)', place: [P('w', 'pod151')] },
      { id: 'fb', name: 'Jabo: 1 × SC 250', place: [P('c', 'sc250')] },
      { id: 'fb500', name: 'Jabo: 1 × SC 500', place: [P('c', 'sc500')] },
    ],
  },
  p51d: {
    maxLoad: 1000, hardpoints: [W(454, ['bomb', 'tank'], 1, { at: 0.3 }), R(3, { at: 0.6 })],
    presets: [
      { id: 'tank', name: 'İki dış tank (75 gal)', place: [P('w', 'tank220')] },
      { id: 'bigtank', name: 'Büyük dış tanklar (108 gal)', place: [P('w', 'tank300')] },
      { id: 'fb', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'fb1000', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'rk', name: '6 × HVAR roket', place: [P('r', 'hvar', 3)] },
      { id: 'rkfb', name: '6 × HVAR + 2 × 500 lb', place: [P('r', 'hvar', 3), P('w', 'lb500')] },
    ],
  },
  me262: {
    maxLoad: 600, hardpoints: [hp('c', 'Burun altı ETC', 'center', 2, 1, 250, ['bomb'])],
    presets: [{ id: 'fb', name: 'Sturmvogel: 2 × SC 250', place: [P('c', 'sc250')] }],
  },
  // Su-9: burun altında sökülebilir askı, 2 × FAB-250 ya da 1 × FAB-500; bombayla N-37 sökülür
  su9: {
    maxLoad: 500, hardpoints: [hp('c', 'Burun altı', 'center', 2, 1, 250, ['bomb']), hp('c5', 'Burun altı (tek)', 'center', 1, 1, 500, ['bomb'])],
    presets: [
      { id: 'fb', name: '2 × FAB-250 (N-37 sökülür)', place: [P('c', 'fab250')], keepGuns: [1] },
      { id: 'fb500', name: '1 × FAB-500 (N-37 sökülür)', place: [P('c5', 'fab500')], keepGuns: [1] },
    ],
  },
  // Kikka: gövde altında yarı gömülü tek bomba (500 kg; 800 kg ağır bomba askısıyla)
  kikka: {
    maxLoad: 800, hardpoints: [hp('c', 'Gövde altı', 'center', 1, 1, 500, ['bomb'], { heavyCap: 800 })],
    presets: [
      { id: 'b500', name: '1 × No. 50', place: [P('c', 'jp500')] },
      { id: 'jp800', name: '1 × No. 80', place: [P('c', 'jp800')] },
    ],
  },
  mig15: {
    maxLoad: 700, hardpoints: [W(480, ['bomb', 'tank'], 1, { at: 0.42 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank220')] },
      { id: 'fb', name: '2 × FAB-250', place: [P('w', 'fab250')] },
    ],
  },
  // Doğu Almanya'nın MiG-15bis'i: Sovyet uçağıyla aynı askılar
  mig15ddr: {
    maxLoad: 700, hardpoints: [W(480, ['bomb', 'tank'], 1, { at: 0.42 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank220')] },
      { id: 'fb', name: '2 × FAB-250', place: [P('w', 'fab250')] },
    ],
  },
  bf110c: {
    maxLoad: 1200, hardpoints: [hp('c', 'Gövde altı ETC', 'center', 2, 1, 500, ['bomb']), W(300, ['bomb', 'tank'], 2, { at: 0.45 })],
    presets: [
      { id: 'fb', name: 'Jabo: 2 × SC 250', place: [P('c', 'sc250')] },
      { id: 'fb500', name: 'Jabo: 2 × SC 500', place: [P('c', 'sc500')] },
      { id: 'mix', name: '2 × SC 250 + 4 × SC 50', place: [P('c', 'sc250'), P('w', 'sc50', 2)] },
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank220')] },
    ],
  },
  // Whirlwind Mk I "Whirlibomber" (1942 yazı): nasellerin dışında, kanat altında birer bomba askısı (2 × 250 ya da 500 lb)
  whirlwind1: {
    maxLoad: 460, hardpoints: [W(230, ['bomb'], 1, { at: 0.42 })],
    presets: [
      { id: 'fb', name: '2 × 250 lb', place: [P('w', 'lb250')] },
      { id: 'fb500', name: '2 × 500 lb', place: [P('w', 'lb500')] },
    ],
  },
  // Beaufighter Mk VIC: naselin dışında, kanat altında birer bomba askısı (2 × 250 lb); 1943'ten dış kanatta dörder RP-3 rayı.
  // Roket ve bomba birlikte taşınmadı
  beaufighter6c: {
    maxLoad: 300, hardpoints: [W(120, ['bomb'], 1, { at: 0.47 }), R(4, { at: 0.64 })],
    presets: [
      { id: 'fb', name: '2 × 250 lb', place: [P('w', 'lb250')] },
      { id: 'rp3', name: '8 × RP-3 roket', place: [P('r', 'rp3', 4)] },
    ],
  },
  // Hornet F.3: naselin dışında kanat altında birer askı (2 × 1000 lb bomba ya da iki tank), dış kanatta dörder RP-3 rayı
  // (BAE Systems Heritage: sekiz roket; Wikipedia: kanat başına iki ila dört RP-3)
  hornet3: {
    maxLoad: 910, hardpoints: [W(454, ['bomb', 'tank'], 1, { at: 0.45 }), R(4, { at: 0.66 })],
    presets: [
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank220')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fb500', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'rk', name: '8 × RP-3 roket', place: [P('r', 'rp3', 4)] },
    ],
  },
  fw190a5: {
    maxLoad: 750, hardpoints: [C(500, ['bomb', 'tank'], 4), W(120, ['bomb'], 2, { at: 0.4 })],
    presets: [
      { id: 'fb', name: 'Jabo: 1 × SC 500', place: [P('c', 'sc500')] },
      { id: 'fb2', name: '1 × SC 250', place: [P('c', 'sc250')] },
      { id: 'mix', name: '1 × SC 250 + 4 × SC 50', place: [P('c', 'sc250'), P('w', 'sc50', 2)] },
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
    ],
  },
  // Fw 190 D-9: yalnız gövde altında ETC 504 (kanat askısı yok)
  fw190d9: {
    maxLoad: 500, hardpoints: [C(500, ['bomb', 'tank'])],
    presets: [
      { id: 'fb', name: 'Jabo: 1 × SC 500', place: [P('c', 'sc500')] },
      { id: 'fb2', name: '1 × SC 250', place: [P('c', 'sc250')] },
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
    ],
  },
  p47d: {
    maxLoad: 1150, hardpoints: [C(454, ['bomb', 'tank']), W(227, ['bomb', 'tank'], 1, { heavyCap: 454, at: 0.36 }), R(5, { at: 0.62 })],
    presets: [
      { id: 'fb', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'fb3', name: '3 × 500 lb', place: [P('c', 'lb500'), P('w', 'lb500')] },
      { id: 'heavy', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'rk', name: '10 × HVAR roket + 2 × 500 lb', place: [P('r', 'hvar', 5), P('w', 'lb500')] },
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank220')] },
    ],
  },
  // F-84G ve F-80C: Kore'nin olağan yükü iki 1000 lb bomba ve dolu uç tankları (2.128 kg); azami yük uç tanklarıyla
  f84g: {
    maxLoad: 2200, hardpoints: [W(454, ['bomb'], 1, { at: 0.32 }), R(4, { at: 0.6 }), hp('t', 'Kanat ucu', 'tip', 2, 1, 620, ['tank'])],
    presets: [
      { id: 'tank', name: 'Kanat ucu tankları', place: [P('t', 'tip550')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'rk', name: '8 × HVAR roket', place: [P('r', 'hvar', 4)] },
      { id: 'fbt', name: '2 × 1000 lb + uç tankları', place: [P('w', 'lb1000'), P('t', 'tip550')] },
    ],
  },
  // ---------------------------------------------------------- çeşitlilik (yeni uçaklar)
  yak1: {
    maxLoad: 200, hardpoints: [W(100, ['bomb'], 1, { at: 0.4 }), R(3, { at: 0.6 })],
    presets: [
      { id: 'fb', name: '2 × FAB-100', place: [P('w', 'fab100')] },
      { id: 'rk', name: '6 × RS-82 roket', place: [P('r', 'rs82', 3)] },
    ],
  },
  // Pe-8: uzun bomba bölmesi, en çok 4.000 kg (FAB-1000'e kadar; FAB-1000 ağır bomba askısı ister)
  pe8: {
    maxLoad: 4000,
    hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 20, 4000, ['bomb'])],
    presets: [
      { id: 'b100x20', name: '20 × FAB-100', place: [P('b', 'fab100', 20)] },
      { id: 'b250x8', name: '8 × FAB-250', place: [P('b', 'fab250', 8)] },
      { id: 'b500x6', name: '6 × FAB-500', place: [P('b', 'fab500', 6)] },
      { id: 'b1000x4', name: '4 × FAB-1000', place: [P('b', 'fab1000', 4)] },
    ],
  },
  // Il-4: bölmede 10 × FAB-100; orta kanadın altındaki iki dış askı (DER-19) ve gövde altı FAB-500'e kadar (en çok 2.500 kg)
  il4: {
    maxLoad: 2500,
    hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 10, 1000, ['bomb']), W(500, ['bomb'], 1, { at: 0.14 }), C(500, ['bomb'])],
    presets: [
      { id: 'b100x10', name: '10 × FAB-100', place: [P('b', 'fab100', 10)] },
      { id: 'mix', name: '10 × FAB-100 + 2 × FAB-250 (dış)', place: [P('b', 'fab100', 10), P('w', 'fab250')] },
      { id: 'b500x2', name: '2 × FAB-500 (dış)', place: [P('w', 'fab500')] },
      { id: 'b500x3', name: '3 × FAB-500 (dış)', place: [P('w', 'fab500'), P('c', 'fab500')] },
    ],
  },
  // Tu-2: bölmede 1.500 kg'a kadar (FAB-500'e kadar), orta kanadın altındaki iki dış askı FAB-1000'e kadar; en çok 3.000 kg
  tu2: {
    maxLoad: 3000,
    hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 9, 1500, ['bomb']), W(1000, ['bomb'], 1, { at: 0.13 })],
    presets: [
      { id: 'b100x9', name: '9 × FAB-100', place: [P('b', 'fab100', 9)] },
      { id: 'b250x4', name: '4 × FAB-250', place: [P('b', 'fab250', 4)] },
      { id: 'b500x3', name: '3 × FAB-500', place: [P('b', 'fab500', 3)] },
      { id: 'heavy', name: '3 × FAB-500 + 2 × FAB-500 (dış)', place: [P('b', 'fab500', 3), P('w', 'fab500')] },
      { id: 'b1000x2', name: '2 × FAB-1000 (dış)', place: [P('w', 'fab1000')] },
    ],
  },
  lagg3: {
    maxLoad: 200, hardpoints: [W(100, ['bomb'], 1, { at: 0.4 }), R(3, { at: 0.6 })],
    presets: [
      { id: 'fb', name: '2 × FAB-100', place: [P('w', 'fab100')] },
      { id: 'rk', name: '6 × RS-82 roket', place: [P('r', 'rs82', 3)] },
    ],
  },
  mig3: {
    maxLoad: 200, hardpoints: [W(100, ['bomb'], 1, { at: 0.42 }), R(3, { at: 0.62 })],
    presets: [
      { id: 'fb', name: '2 × FAB-100', place: [P('w', 'fab100')] },
      { id: 'rk', name: '6 × RS-82 roket', place: [P('r', 'rs82', 3)] },
    ],
  },
  i16: {
    maxLoad: 200, hardpoints: [W(100, ['bomb'], 1, { at: 0.42 }), R(3, { at: 0.62 })],
    presets: [
      { id: 'fb', name: '2 × FAB-100', place: [P('w', 'fab100')] },
      { id: 'rk', name: '6 × RS-82 roket', place: [P('r', 'rs82', 3)] },
    ],
  },
  j2m3: {
    maxLoad: 340, hardpoints: [C(250, ['tank']), W(60, ['bomb'], 1, { at: 0.42 })],
    presets: [
      { id: 'fb', name: '2 × No. 6', place: [P('w', 'jp60')] },
      { id: 'tank', name: 'Gövde altı tank (300 L)', place: [P('c', 'tank220')] },
    ],
  },
  n1k2: {
    maxLoad: 560, hardpoints: [C(400, ['tank']), W(250, ['bomb'], 1, { at: 0.4 })],
    presets: [
      { id: 'fb', name: '2 × No. 25', place: [P('w', 'jp250')] },
      { id: 'tank', name: 'Gövde altı tank (400 L)', place: [P('c', 'tank300')] },
    ],
  },
  ki84: { maxLoad: 360, hardpoints: [W(180, ['tank'], 1, { at: 0.3 })], presets: [{ id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] }] },
  ki61: { maxLoad: 360, hardpoints: [W(180, ['tank'], 1, { at: 0.3 })], presets: [{ id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] }] },
  ki44: { maxLoad: 360, hardpoints: [W(180, ['tank'], 1, { at: 0.36 })], presets: [{ id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] }] },
  ki43: { maxLoad: 360, hardpoints: [W(180, ['tank'], 1, { at: 0.3 })], presets: [{ id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] }] },
  a6m2: { maxLoad: 320, hardpoints: [C(330, ['tank'])], presets: [{ id: 'tank', name: 'Gövde altı tank (330 L)', place: [P('c', 'tank220')] }] },
  a6m5: { maxLoad: 320, hardpoints: [C(330, ['tank'])], presets: [{ id: 'tank', name: 'Gövde altı tank (320 L)', place: [P('c', 'tank220')] }] },
  blenheim: {
    maxLoad: 700, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 4, 460, ['bomb']), W(113, ['bomb'], 1, { at: 0.55 })],
    presets: [
      { id: 'lb250x4', name: '4 × 250 lb', place: [P('b', 'lb250', 4)] },
      { id: 'lb500x2', name: '2 × 500 lb', place: [P('b', 'lb500', 2)] },
      { id: 'mix', name: '4 × 250 lb + 2 × 250 lb (kanat)', place: [P('b', 'lb250', 4), P('w', 'lb250')] },
    ],
  },
  p40e: {
    maxLoad: 700, hardpoints: [C(454, ['bomb', 'tank']), W(45, ['bomb'], 1, { at: 0.4 })],
    presets: [
      { id: 'fb', name: '1 × 500 lb', place: [P('c', 'lb500')] },
      { id: 'mix', name: '1 × 500 lb + 2 × 100 lb', place: [P('c', 'lb500'), P('w', 'lb100')] },
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank220')] },
    ],
  },
  pe2: {
    maxLoad: 1200,
    hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 4, 400, ['bomb']), hp('n', 'Motor naseli bölmeleri', 'bay', 2, 1, 100, ['bomb']), W(250, ['bomb'], 1, { at: 0.3 })],
    presets: [
      { id: 'b100x6', name: '6 × FAB-100', place: [P('b', 'fab100', 4), P('n', 'fab100')] },
      { id: 'heavy', name: '4 × FAB-100 + 2 × FAB-250', place: [P('b', 'fab100', 4), P('w', 'fab250')] },
      { id: 'b250', name: '2 × FAB-250 (dış)', place: [P('w', 'fab250')] },
    ],
  },
  la5fn: { maxLoad: 200, hardpoints: [W(100, ['bomb'], 1, { at: 0.36 })], presets: [{ id: 'fb', name: '2 × FAB-100', place: [P('w', 'fab100')] }] },
  // F4F-4: kanat altında birer askı (100 lb bomba ya da 58 galonluk tank)
  f4f4: {
    maxLoad: 360, hardpoints: [W(180, ['bomb', 'tank'], 1, { at: 0.3 })],
    presets: [
      { id: 'fb', name: '2 × 100 lb', place: [P('w', 'lb100')] },
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] },
    ],
  },
  la7: { maxLoad: 200, hardpoints: [W(100, ['bomb'], 1, { at: 0.36 })], presets: [{ id: 'fb', name: '2 × FAB-100', place: [P('w', 'fab100')] }] },
  p38j: {
    maxLoad: 1800, hardpoints: [W(908, ['bomb', 'tank'], 1, { at: 0.3, heavyCap: 908 })],
    presets: [
      { id: 'tank', name: 'İki büyük tank', place: [P('w', 'tank300')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fb500', name: '2 × 500 lb', place: [P('w', 'lb500')] },
    ],
  },
  f6f5: {
    maxLoad: 1800, hardpoints: [C(454, ['bomb', 'tank']), W(454, ['bomb'], 1, { at: 0.28 }), R(3, { at: 0.6 })],
    presets: [
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'rk', name: '6 × HVAR + gövde tankı', place: [P('r', 'hvar', 3), P('c', 'tank220')] },
      { id: 'mix', name: '2 × 500 lb + 6 × HVAR', place: [P('w', 'lb500'), P('r', 'hvar', 3)] },
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank300')] },
    ],
  },
  lancaster: {
    maxLoad: 6400, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 14, 6400, ['bomb'])],
    presets: [
      { id: 'lb1000x14', name: '14 × 1000 lb', place: [P('b', 'lb1000', 14)] },
      { id: 'lb500x14', name: '14 × 500 lb', place: [P('b', 'lb500', 14)] },
      { id: 'area', name: '14 × 250 lb (alan)', place: [P('b', 'lb250', 14)] },
    ],
  },
  // Halifax B Mk III: gövdedeki bölme altı hücreye, iç kanatlar üçer hücreye ayrılır (en büyük bomba 2.000 lb, en çok 13.000 lb).
  // Oyunda 2.000 lb bomba yok: gövde hücresine bir 1000 lb ya da iki 500/250 lb, kanat hücresine bir 500 lb
  halifax3: {
    maxLoad: 5900,
    hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 6, 2, 700, ['bomb']), hp('k', 'Kanat bomba bölmeleri', 'bay', 6, 1, 227, ['bomb'])],
    presets: [
      { id: 'gp', name: '6 × 1000 lb + 6 × 500 lb', place: [P('b', 'lb1000'), P('k', 'lb500')] },
      { id: 'lb500x18', name: '18 × 500 lb', place: [P('b', 'lb500', 2), P('k', 'lb500')] },
      { id: 'area', name: '18 × 250 lb (alan)', place: [P('b', 'lb250', 2), P('k', 'lb250')] },
    ],
  },
  mosquito: {
    maxLoad: 1100, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 2, 454, ['bomb']), W(227, ['bomb', 'tank'], 1, { at: 0.42 }), R(4, { at: 0.56 })],
    presets: [
      { id: 'bombs', name: '4 × 500 lb', place: [P('b', 'lb500', 2), P('w', 'lb500')] },
      { id: 'rk', name: '8 × RP-3 + 2 × 500 lb', place: [P('r', 'rp3', 4), P('b', 'lb500', 2)] },
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] },
    ],
  },
  f80c: {
    maxLoad: 2200, hardpoints: [W(454, ['bomb'], 1, { at: 0.4 }), R(4, { at: 0.62 }), hp('t', 'Kanat ucu', 'tip', 2, 1, 620, ['tank'])],
    presets: [
      { id: 'tank', name: 'Kanat ucu tankları', place: [P('t', 'tip550')] },
      { id: 'fb', name: '2 × 1000 lb + uç tankları', place: [P('w', 'lb1000'), P('t', 'tip550')] },
      { id: 'rk', name: '8 × HVAR + uç tankları', place: [P('r', 'hvar', 4), P('t', 'tip550')] },
    ],
  },
  vampire: {
    maxLoad: 1000, hardpoints: [W(454, ['bomb', 'tank'], 1, { at: 0.45 }), R(4, { at: 0.64 })],
    presets: [
      { id: 'fb', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'rk', name: '8 × RP-3', place: [P('r', 'rp3', 4)] },
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank220')] },
    ],
  },
  ar234: {
    maxLoad: 1500, hardpoints: [C(500, ['bomb']), W(500, ['bomb'], 1, { at: 0.4 })],
    presets: [
      { id: 'b500x3', name: '3 × SC 500', place: [P('c', 'sc500'), P('w', 'sc500')] },
      { id: 'b250x3', name: '3 × SC 250', place: [P('c', 'sc250'), P('w', 'sc250')] },
    ],
  },
  il28: {
    maxLoad: 3000, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 12, 3000, ['bomb'])],
    presets: [
      { id: 'fab250x12', name: '12 × FAB-250', place: [P('b', 'fab250', 12)] },
      { id: 'fab500x4', name: '4 × FAB-500', place: [P('b', 'fab500', 4)] },
      { id: 'fab100x12', name: '12 × FAB-100', place: [P('b', 'fab100', 12)] },
    ],
  },
  // Doğu Almanya'nın Il-28'i: Sovyet uçağıyla aynı bölme
  il28ddr: {
    maxLoad: 3000, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 12, 3000, ['bomb'])],
    presets: [
      { id: 'fab250x12', name: '12 × FAB-250', place: [P('b', 'fab250', 12)] },
      { id: 'fab500x4', name: '4 × FAB-500', place: [P('b', 'fab500', 4)] },
      { id: 'fab100x12', name: '12 × FAB-100', place: [P('b', 'fab100', 12)] },
    ],
  },
  ar234c3: {
    maxLoad: 1500, hardpoints: [C(500, ['bomb']), W(500, ['bomb'], 1, { at: 0.4 })],
    presets: [
      { id: 'b500x3', name: '3 × SC 500', place: [P('c', 'sc500'), P('w', 'sc500')] },
      { id: 'b250x3', name: '3 × SC 250', place: [P('c', 'sc250'), P('w', 'sc250')] },
    ],
  },
  tu14: {
    maxLoad: 3000, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 12, 3000, ['bomb'])],
    presets: [
      { id: 'fab250x12', name: '12 × FAB-250', place: [P('b', 'fab250', 12)] },
      { id: 'fab500x6', name: '6 × FAB-500', place: [P('b', 'fab500', 6)] },
      { id: 'fab100x12', name: '12 × FAB-100', place: [P('b', 'fab100', 12)] },
    ],
  },
  // ---------------------------------------------------------- taarruz
  il2: ilTable(),
  il2m3: ilTable(),
  il10: ilTable(),
  // Hurricane IV: "evrensel" kanat, tekerlerin dışında birer askı (bomba, tank ya da Vickers S), dış kanatta dörder RP-3 rayı.
  // Roket ve bomba birlikte taşınmadı: azami yük (500 kg) ikisine birden yetmez.
  hurricane4: {
    maxLoad: 500, hardpoints: [W(250, ['bomb', 'tank', 'gunpod'], 1, { at: 0.36 }), R(4, { at: 0.56 })],
    presets: [
      { id: 'vs', name: '2 × 40 mm Vickers S', place: [P('w', 'podvs')] },
      { id: 'rp3', name: '8 × RP-3 roket', place: [P('r', 'rp3', 4)] },
      { id: 'bombs', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] },
    ],
  },
  typhoon: {
    maxLoad: 1000, hardpoints: [W(227, ['bomb', 'tank'], 1, { heavyCap: 454, at: 0.4 }), R(4, { at: 0.62 })],
    presets: [
      { id: 'rp3', name: '8 × RP-3 roket', place: [P('r', 'rp3', 4)] },
      { id: 'bombs', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'heavy', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
    ],
  },
  // Tempest V: kanat altında birer askı (iki 45 galonluk tank ya da 500 / 1000 lb bomba); roket savaş sonrası
  tempest5: {
    maxLoad: 1000, hardpoints: [W(227, ['bomb', 'tank'], 1, { heavyCap: 454, at: 0.35 })],
    presets: [
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] },
      { id: 'bombs', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'heavy', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
    ],
  },
  // ---------------------------------------------------------- pike
  ju87b: {
    maxLoad: 700, hardpoints: [hp('c', 'Gövde altı (dalış çatalı)', 'center', 1, 1, 500, ['bomb']), W(120, ['bomb'], 2, { at: 0.5 })],
    presets: [
      { id: 'b500', name: '1 × SC 500', place: [P('c', 'sc500')] },
      { id: 'mix', name: '1 × SC 250 + 4 × SC 50', place: [P('c', 'sc250'), P('w', 'sc50', 2)] },
      { id: 'b500mix', name: '1 × SC 500 + 4 × SC 50', place: [P('c', 'sc500'), P('w', 'sc50', 2)] },
    ],
  },
  ki51: {
    maxLoad: 250, hardpoints: [C(250, ['bomb']), W(100, ['bomb'], 2, { at: 0.3 })],
    presets: [
      { id: 'b50x4', name: '4 × 50 kg', place: [P('w', 'jpa50', 2)] },
      { id: 'b100x2', name: '2 × 100 kg', place: [P('w', 'jpa100')] },
      { id: 'b250', name: '1 × 250 kg', place: [P('c', 'jpa250')] },
    ],
  },
  d3a1: {
    maxLoad: 370, hardpoints: [hp('c', 'Gövde altı (dalış çatalı)', 'center', 1, 1, 250, ['bomb']), W(60, ['bomb'], 1, { at: 0.64 })],
    presets: [
      { id: 'b250', name: '1 × No. 25', place: [P('c', 'jp250')] },
      { id: 'mix', name: '1 × No. 25 + 2 × No. 6', place: [P('c', 'jp250'), P('w', 'jp60')] },
    ],
  },
  sbd3: {
    maxLoad: 560, hardpoints: [hp('c', 'Gövde altı (dalış çatalı)', 'center', 1, 1, 454, ['bomb']), W(50, ['bomb'], 1, { at: 0.45 })],
    presets: [
      { id: 'lb1000', name: '1 × 1000 lb', place: [P('c', 'lb1000')] },
      { id: 'lb500', name: '1 × 500 lb + 2 × 100 lb', place: [P('c', 'lb500'), P('w', 'lb100')] },
    ],
  },
  ju87d: {
    maxLoad: 1800, hardpoints: [hp('c', 'Gövde altı (dalış çatalı)', 'center', 1, 1, 500, ['bomb'], { heavyCap: 1000 }), W(250, ['bomb'], 2, { at: 0.45 })],
    presets: [
      { id: 'b500', name: '1 × SC 500', place: [P('c', 'sc500')] },
      { id: 'mix', name: '1 × SC 500 + 2 × SC 250', place: [P('c', 'sc500'), P('w', 'sc250')] },
      { id: 'b250', name: '3 × SC 250', place: [P('c', 'sc250'), P('w', 'sc250')] },
      { id: 'b1000', name: '1 × SC 1000', place: [P('c', 'sc1000')] },
    ],
  },
  d4y3: {
    maxLoad: 620, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 1, 500, ['bomb']), W(60, ['bomb'], 1, { at: 0.5 })],
    presets: [
      { id: 'b500', name: '1 × No. 50', place: [P('b', 'jp500')] },
      { id: 'mix', name: '1 × No. 50 + 2 × No. 6', place: [P('b', 'jp500'), P('w', 'jp60')] },
      { id: 'b250', name: '1 × No. 25', place: [P('b', 'jp250')] },
    ],
  },
  sb2c: {
    maxLoad: 1300, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 2, 454, ['bomb'], { heavyCap: 908 }), W(227, ['bomb'], 1, { at: 0.42 })],
    presets: [
      { id: 'mix', name: '1 × 1000 lb', place: [P('b', 'lb1000')] },
      { id: 'mix2', name: '1 × 1000 lb + 2 × 500 lb', place: [P('b', 'lb1000'), P('w', 'lb500')] },
      { id: 'heavy', name: '2 × 1000 lb', place: [P('b', 'lb1000', 2)] },
    ],
  },
  // ---------------------------------------------------------- bombardıman
  he111: {
    maxLoad: 2500,
    hardpoints: [
      hp('a', 'Bomba bölmesi (ön)', 'bay', 4, 4, 250, ['bomb']), hp('b', 'Bomba bölmesi (arka)', 'bay', 4, 4, 250, ['bomb']),
      hp('e', 'Gövde altı ETC', 'center', 2, 1, 500, ['bomb'], { heavyCap: 1000 }),
    ],
    presets: [
      { id: 'b250x8', name: '8 × SC 250', place: [P('a', 'sc250'), P('b', 'sc250')] },
      { id: 'b50x32', name: '32 × SC 50 (alan)', place: [P('a', 'sc50', 4), P('b', 'sc50', 4)] },
      { id: 'mix', name: '2 × SC 500 (dış) + 4 × SC 250', place: [P('e', 'sc500'), P('a', 'sc250')] },
      { id: 'b1000x2', name: '2 × SC 1000 (dış)', place: [P('e', 'sc1000')] },
    ],
  },
  ju88a4: {
    maxLoad: 2500,
    hardpoints: [
      hp('b', 'Bomba bölmesi', 'bay', 2, 5, 250, ['bomb']),
      W(500, ['bomb'], 1, { name: 'Kanat altı (iç)', heavyCap: 1000, at: 0.22 }), hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 250, ['bomb'], { at: 0.42 }),
    ],
    presets: [
      { id: 'b250x4', name: '4 × SC 250', place: [P('w', 'sc250'), P('o', 'sc250')] },
      { id: 'b500x2', name: '2 × SC 500', place: [P('w', 'sc500')] },
      { id: 'mix', name: '10 × SC 50 + 2 × SC 500', place: [P('b', 'sc50', 5), P('w', 'sc500')] },
      { id: 'b500x4', name: '2 × SC 500 + 2 × SC 250', place: [P('w', 'sc500'), P('o', 'sc250')] },
      { id: 'b1000', name: '2 × SC 1000', place: [P('w', 'sc1000')] },
    ],
  },
  // Do 217 E-2: uzun bölmede 8 × SC 250 ya da 2 × SC 500 / SC 1000 (ağır bomba araştırmasıyla), kanat altında (motorla gövde
  // arası) 2 × SC 500; toplam 4.000 kg
  do217e2: {
    maxLoad: 4000,
    hardpoints: [
      hp('a', 'Bomba bölmesi', 'bay', 2, 4, 1000, ['bomb']), hp('c', 'Bomba bölmesi (ağır)', 'bay', 2, 1, 500, ['bomb'], { heavyCap: 1000 }),
      W(500, ['bomb'], 1, { name: 'Kanat altı (iç)', at: 0.2 }),
    ],
    presets: [
      { id: 'b250x8', name: '8 × SC 250', place: [P('a', 'sc250', 4)] },
      { id: 'b500x4', name: '2 × SC 500 + 2 × SC 500 (dış)', place: [P('c', 'sc500'), P('w', 'sc500')] },
      { id: 'mix', name: '8 × SC 250 + 2 × SC 500 (dış)', place: [P('a', 'sc250', 4), P('w', 'sc500')] },
      { id: 'b1000x2', name: '2 × SC 1000', place: [P('c', 'sc1000')] },
    ],
  },
  // He 177 A-5: uzun bölmede 12 × SC 250, 6 × SC 500 (ağır bomba araştırmasıyla SC 1000) ya da 48 × SC 50; kanat kökünün altında
  // (motorla gövde arası) birer askı; toplam 6.000 kg
  he177a5: {
    maxLoad: 6000,
    hardpoints: [
      hp('a', 'Bomba bölmesi', 'bay', 4, 3, 750, ['bomb']), hp('c', 'Bomba bölmesi (ağır)', 'bay', 2, 3, 1500, ['bomb'], { heavyCap: 2000 }),
      hp('k', 'Bomba bölmesi (küçük)', 'bay', 4, 12, 600, ['bomb']),
      W(1000, ['bomb'], 1, { name: 'Kanat altı (iç)', at: 0.15 }),
    ],
    presets: [
      { id: 'b250x12', name: '12 × SC 250', place: [P('a', 'sc250', 3)] },
      { id: 'b500x6', name: '6 × SC 500', place: [P('c', 'sc500', 3)] },
      { id: 'b50x48', name: '48 × SC 50 (alan)', place: [P('k', 'sc50', 12)] },
      { id: 'mix', name: '4 × SC 500 + 2 × SC 1000 (dış)', place: [P('c', 'sc500', 2), P('w', 'sc1000')] },
      { id: 'b1000x4', name: '4 × SC 1000', place: [P('c', 'sc1000', 2)] },
    ],
  },
  b25j: {
    maxLoad: 1900, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 3, 2, 454, ['bomb']), R(4, { at: 0.55 })],
    presets: [
      { id: 'lb500x6', name: '6 × 500 lb', place: [P('b', 'lb500', 2)] },
      { id: 'lb1000x3', name: '3 × 1000 lb', place: [P('b', 'lb1000')] },
      { id: 'rk', name: '6 × 500 lb + 8 × HVAR', place: [P('b', 'lb500', 2), P('r', 'hvar', 4)] },
    ],
  },
  b5n2: {
    maxLoad: 800, hardpoints: [hp('c', 'Gövde altı', 'center', 1, 6, 800, ['bomb'])],
    presets: [
      { id: 'jp250x2', name: '2 × No. 25', place: [P('c', 'jp250', 2)] },
      { id: 'jp60x6', name: '6 × No. 6', place: [P('c', 'jp60', 6)] },
      { id: 'jp800', name: '1 × No. 80', place: [P('c', 'jp800')] },
    ],
  },
  // Hs 129 B-2: gövde altında ETC (bir SC 250, dört SC 50 ya da R2 kitinin MK 101 gondolu), kanat altında birer SC 50
  hs129b2: {
    maxLoad: 450, hardpoints: [C(250, ['bomb', 'gunpod'], 4), W(50, ['bomb'], 1, { at: 0.38 })],
    presets: [
      { id: 'sc50x6', name: '6 × SC 50', place: [P('c', 'sc50', 4), P('w', 'sc50')] },
      { id: 'sc250', name: '1 × SC 250 + 2 × SC 50', place: [P('c', 'sc250'), P('w', 'sc50')] },
      { id: 'r2', name: 'MK 101 top gondolu (30 mm) + 2 × SC 50', place: [P('c', 'pod101'), P('w', 'sc50')] },
    ],
  },
  // Me 410 A-1: burnun altındaki bölmede 2 × SC 500 (ya da SC 250, ya da 8 × SC 50), dış kanatların altında ikişer SC 50
  me410a1: {
    maxLoad: 1200,
    hardpoints: [
      hp('b', 'Bomba bölmesi', 'bay', 2, 1, 500, ['bomb']), hp('k', 'Bomba bölmesi (küçük)', 'bay', 2, 4, 200, ['bomb']),
      W(100, ['bomb'], 2, { at: 0.5 }),
    ],
    presets: [
      { id: 'b500x2', name: '2 × SC 500', place: [P('b', 'sc500')] },
      { id: 'b250x2', name: '2 × SC 250 + 4 × SC 50', place: [P('b', 'sc250'), P('w', 'sc50', 2)] },
      { id: 'b50x12', name: '12 × SC 50', place: [P('k', 'sc50', 4), P('w', 'sc50', 2)] },
    ],
  },
  // Hs 123 A-1: gövde altında ETC (bir SC 250), alt kanatların altında ikişer SC 50; en çok 450 kg
  hs123a1: {
    maxLoad: 450, hardpoints: [C(250, ['bomb']), W(100, ['bomb'], 2, { at: 0.45 })],
    presets: [
      { id: 'sc50x4', name: '4 × SC 50', place: [P('w', 'sc50', 2)] },
      { id: 'sc250', name: '1 × SC 250', place: [P('c', 'sc250')] },
      { id: 'mix', name: '1 × SC 250 + 4 × SC 50', place: [P('c', 'sc250'), P('w', 'sc50', 2)] },
    ],
  },
  // B6N2: gövde altında tek askı (B5N gibi): 800 kg, 2 × 250 kg ya da 6 × 60 kg
  b6n2: {
    maxLoad: 800, hardpoints: [hp('c', 'Gövde altı', 'center', 1, 6, 800, ['bomb'])],
    presets: [
      { id: 'jp250x2', name: '2 × No. 25', place: [P('c', 'jp250', 2)] },
      { id: 'jp60x6', name: '6 × No. 6', place: [P('c', 'jp60', 6)] },
      { id: 'jp800', name: '1 × No. 80', place: [P('c', 'jp800')] },
    ],
  },
  // Ki-45 Kai: iç kanat altında (gövde ile nasel arasında) iki askı; 250 kg bomba ya da 200 L tank
  ki45: {
    maxLoad: 500, hardpoints: [W(250, ['bomb', 'tank'], 1, { at: 0.13 })],
    presets: [
      { id: 'fb', name: '2 × 250 kg', place: [P('w', 'jpa250')] },
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] },
    ],
  },
  // Ki-102b: iç kanat altında (gövde ile nasel arasında) iki askı; 250 kg bomba, ikişer 50 kg ya da 200 L tank
  ki102: {
    maxLoad: 500, hardpoints: [W(250, ['bomb', 'tank'], 2, { at: 0.12 })],
    presets: [
      { id: 'b250x2', name: '2 × 250 kg', place: [P('w', 'jpa250')] },
      { id: 'b50x4', name: '4 × 50 kg', place: [P('w', 'jpa50', 2)] },
      { id: 'tank', name: 'Kanat altı tanklar', place: [P('w', 'tank150')] },
    ],
  },
  ki21: {
    maxLoad: 1000,
    hardpoints: [hp('a', 'Bomba bölmesi (ön)', 'bay', 2, 4, 250, ['bomb']), hp('b', 'Bomba bölmesi (arka)', 'bay', 2, 4, 250, ['bomb'])],
    presets: [
      { id: 'jpa50x16', name: '16 × 50 kg', place: [P('a', 'jpa50', 4), P('b', 'jpa50', 4)] },
      { id: 'jpa100x8', name: '8 × 100 kg', place: [P('a', 'jpa100', 2), P('b', 'jpa100', 2)] },
      { id: 'jpa250x2', name: '2 × 250 kg', place: [P('a', 'jpa250')] },
      { id: 'jpa250x4', name: '4 × 250 kg', place: [P('a', 'jpa250'), P('b', 'jpa250')] },
    ],
  },
  // Ki-67: bölmede 800 kg'a kadar; 800 kg'lık tek bomba ağır bomba araştırmasıyla
  ki67: {
    maxLoad: 800,
    hardpoints: [hp('a', 'Bomba bölmesi', 'bay', 2, 4, 400, ['bomb']), hp('c', 'Bomba bölmesi (ağır)', 'bay', 1, 1, 800, ['bomb'])],
    presets: [
      { id: 'jpa100x8', name: '8 × 100 kg', place: [P('a', 'jpa100', 4)] },
      { id: 'jpa250x2', name: '2 × 250 kg', place: [P('a', 'jpa250')] },
      { id: 'jp800', name: '1 × 800 kg', place: [P('c', 'jp800')] },
    ],
  },
  g4m2: {
    maxLoad: 1000, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 2, 6, 500, ['bomb']), hp('c', 'Gövde altı', 'center', 1, 1, 800, ['bomb'])],
    presets: [
      { id: 'jp250x4', name: '4 × No. 25', place: [P('b', 'jp250', 2)] },
      { id: 'jp60x12', name: '12 × No. 6', place: [P('b', 'jp60', 6)] },
      { id: 'jp800', name: '1 × No. 80', place: [P('c', 'jp800')] },
    ],
  },
  // B-17E: normal yük 4.200 lb (1.905 kg); bölmenin iki yanındaki raflar
  b17g: {
    maxLoad: 1905,
    hardpoints: [hp('a', 'Bomba bölmesi (sol)', 'bay', 1, 10, 910, ['bomb']), hp('b', 'Bomba bölmesi (sağ)', 'bay', 1, 10, 910, ['bomb'])],
    presets: [
      { id: 'lb500x8', name: '8 × 500 lb', place: [P('a', 'lb500', 4), P('b', 'lb500', 4)] },
      { id: 'lb1000x4', name: '4 × 1000 lb', place: [P('a', 'lb1000', 2), P('b', 'lb1000', 2)] },
      { id: 'lb100x20', name: '20 × 100 lb (alan)', place: [P('a', 'lb100', 10), P('b', 'lb100', 10)] },
      { id: 'mix', name: '2 × 1000 lb + 4 × 500 lb', place: [P('a', 'lb1000', 2), P('b', 'lb500', 4)] },
    ],
  },
  canberra: {
    maxLoad: 3700, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 2, 4, 1362, ['bomb']), W(454, ['bomb'], 1, { at: 0.5 })],
    presets: [
      { id: 'lb1000x6', name: '6 × 1000 lb', place: [P('b', 'lb1000', 3)] },
      { id: 'lb500x8', name: '8 × 500 lb', place: [P('b', 'lb500', 4)] },
      { id: 'mix', name: '6 × 1000 lb + 2 × 1000 lb (kanat)', place: [P('b', 'lb1000', 3), P('w', 'lb1000')] },
    ],
  },
  // Buccaneer S.2: dönen kapağın içinde 4 × 1.000 lb, kanat altında dört askı (toplam 12.000 lb'ye kadar; burada askı başına bir bomba). Yerleri görsellerden
  buccaneers2: {
    maxLoad: 7257,
    hardpoints: [
      hp('b', 'Bomba bölmesi', 'bay', 1, 4, 1820, ['bomb']),
      hp('w', 'Kanat altı (iç)', 'wing', 2, 1, 1361, ['bomb', 'rocket', 'tank'], { at: 0.428 }),
      // Sidewinder'ın kendi askısı bombanınkinden içeride (fotoğraftan: eksenden 3,49 m)
      hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 1361, ['bomb', 'rocket', 'missile'], { at: 0.638, spots: [[-3.49, -0.715, -0.856], [3.49, -0.715, -0.856]] }),
    ],
    presets: [
      { id: 'lb1000x4', name: '4 × 1000 lb', place: [P('b', 'lb1000', 4)] },
      { id: 'lb1000x8', name: '4 × 1000 lb + 4 × 1000 lb (kanat)', place: [P('b', 'lb1000', 4), P('w', 'lb1000'), P('o', 'lb1000')] },
      { id: 'rk', name: '4 × 1000 lb + 4 × Matra 155', place: [P('b', 'lb1000', 4), P('w', 'matra155'), P('o', 'matra155')] },
      { id: 'tank', name: '4 × 1000 lb + iki dış tank', place: [P('b', 'lb1000', 4), P('w', 'tank909')] },
      { id: 'ir', name: '4 × 1000 lb + 2 × Sidewinder', place: [P('b', 'lb1000', 4), P('o', 'aim9b')] },
    ],
  },
  // B-57B: dönen kapakta 4500 lb (iç), dış kanadın dört askısında 2800 lb (bomba ya da roket)
  b57b: {
    maxLoad: 3400,
    hardpoints: [
      hp('b', 'Bomba bölmesi', 'bay', 1, 8, 2040, ['bomb']),
      hp('w', 'Kanat altı (iç)', 'wing', 2, 1, 340, ['bomb'], { at: 0.5 }),
      hp('o', 'Kanat altı (dış)', 'wing', 2, 1, 340, ['bomb'], { at: 0.68 }),
    ],
    presets: [
      { id: 'lb500x8', name: '8 × 500 lb', place: [P('b', 'lb500', 8)] },
      { id: 'lb1000x4', name: '4 × 1000 lb', place: [P('b', 'lb1000', 4)] },
      { id: 'mix', name: '8 × 500 lb + 4 × 500 lb (kanat)', place: [P('b', 'lb500', 8), P('w', 'lb500'), P('o', 'lb500')] },
    ],
  },
  // B-66B: bütün bombalar gövdedeki bölmede, en çok 15.000 lb (yük bileşimleri bu sınırın içinde seçildi)
  b66b: {
    maxLoad: 6810, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 28, 6810, ['bomb'])],
    presets: [
      { id: 'lb1000x12', name: '12 × 1000 lb', place: [P('b', 'lb1000', 12)] },
      { id: 'lb500x24', name: '24 × 500 lb', place: [P('b', 'lb500', 24)] },
      { id: 'lb1000x15', name: '15 × 1000 lb', place: [P('b', 'lb1000', 15)] },
      { id: 'lb250x28', name: '28 × 250 lb (alan)', place: [P('b', 'lb250', 28)] },
    ],
  },
  // Tu-4: iki bölme; en çok 6 × 1.000 kg
  tu4: {
    maxLoad: 6000,
    hardpoints: [hp('a', 'Ön bomba bölmesi', 'bay', 1, 20, 3000, ['bomb']), hp('b', 'Arka bomba bölmesi', 'bay', 1, 20, 3000, ['bomb'])],
    presets: [
      { id: 'fab100x40', name: '40 × FAB-100 (alan)', place: [P('a', 'fab100', 20), P('b', 'fab100', 20)] },
      { id: 'fab250x24', name: '24 × FAB-250', place: [P('a', 'fab250', 12), P('b', 'fab250', 12)] },
      { id: 'fab500x12', name: '12 × FAB-500', place: [P('a', 'fab500', 6), P('b', 'fab500', 6)] },
      { id: 'fab1000x6', name: '6 × FAB-1000', place: [P('a', 'fab1000', 3), P('b', 'fab1000', 3)] },
      { id: 'fab1500x4', name: '4 × FAB-1500', place: [P('a', 'fab1500', 2), P('b', 'fab1500', 2)] },
      { id: 'fab3000x2', name: '2 × FAB-3000', place: [P('a', 'fab3000', 1), P('b', 'fab3000', 1)] },
    ],
  },
  // Yak-28B: gövdedeki bölmede en çok 3.000 kg
  yak28b: {
    maxLoad: 3000, hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 1, 8, 3000, ['bomb'])],
    presets: [
      { id: 'fab250x8', name: '8 × FAB-250', place: [P('b', 'fab250', 8)] },
      { id: 'fab500x4', name: '4 × FAB-500', place: [P('b', 'fab500', 4)] },
      { id: 'fab500x6', name: '6 × FAB-500', place: [P('b', 'fab500', 6)] },
      { id: 'fab100x8', name: '8 × FAB-100', place: [P('b', 'fab100', 8)] },
      { id: 'fab1500', name: '2 × FAB-1500', place: [P('b', 'fab1500', 2)] },
      { id: 'fab3000', name: 'FAB-3000', place: [P('b', 'fab3000', 1)] },
    ],
  },
  // ---------------------------------------------------------- son pervaneliler
  seafury: {
    maxLoad: 1000, hardpoints: [W(454, ['bomb', 'tank'], 1, { at: 0.42 }), R(6, { at: 0.6 })],
    presets: [
      { id: 'tank', name: 'İki dış tank', place: [P('w', 'tank220')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'rk', name: '12 × RP-3 roket', place: [P('r', 'rp3', 6)] },
      { id: 'fbrk', name: '2 × 500 lb + 8 × RP-3', place: [P('w', 'lb500'), P('r', 'rp3', 4)] },
    ],
  },
  // F8F: kanat altında iki 1000 lb bomba (908 kg)
  f8f: {
    maxLoad: 910, hardpoints: [C(454, ['bomb', 'tank']), W(454, ['bomb', 'tank'], 1, { at: 0.34 }), R(2, { at: 0.62 })],
    presets: [
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank300')] },
      { id: 'fb', name: '2 × 500 lb', place: [P('w', 'lb500')] },
      { id: 'fb1000', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'rk', name: '4 × HVAR + gövde tankı', place: [P('r', 'hvar', 2), P('c', 'tank220')] },
    ],
  },
  f4u4: {
    maxLoad: 1800, hardpoints: [C(454, ['bomb', 'tank']), W(454, ['bomb', 'tank'], 1, { at: 0.18 }), R(4, { at: 0.6 })],
    presets: [
      { id: 'tank', name: 'Gövde altı tank', place: [P('c', 'tank300')] },
      { id: 'fb', name: '2 × 1000 lb', place: [P('w', 'lb1000')] },
      { id: 'fbrk', name: '2 × 1000 lb + 8 × HVAR', place: [P('w', 'lb1000'), P('r', 'hvar', 4)] },
      { id: 'heavy', name: '3 × 1000 lb', place: [P('c', 'lb1000'), P('w', 'lb1000')] },
    ],
  },
  ad4: {
    maxLoad: 3600,
    hardpoints: [
      hp('c', 'Gövde altı', 'center', 1, 2, 908, ['bomb', 'tank']),
      W(908, ['bomb', 'tank'], 2, { name: 'Kanat altı (iç)', at: 0.2 }),
      hp('o', 'Kanat altı (dış, 6 askı)', 'rail', 2, 6, 700, ['bomb', 'rocket'], { at: 0.55 }),
    ],
    presets: [
      { id: 'bombs', name: '3 × 1000 lb + 12 × 250 lb', place: [P('c', 'lb1000'), P('w', 'lb1000'), P('o', 'lb250', 6)] },
      { id: 'rk', name: '1 × 1000 lb + 12 × HVAR', place: [P('c', 'lb1000'), P('o', 'hvar', 6)] },
      { id: 'heavy', name: '6 × 1000 lb', place: [P('c', 'lb1000', 2), P('w', 'lb1000', 2)] },
      { id: 'mix', name: '4 × 500 lb + 8 × HVAR', place: [P('w', 'lb500', 2), P('o', 'hvar', 4)] },
    ],
  },
  // A-20G: bölmede 2.000 lb (iki askı, ikişer 500 lb ya da dörder 250 lb), kanat altında iki yanda ikişer 500 lb
  a20g: {
    maxLoad: 1820,
    hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 2, 4, 454, ['bomb']), W(454, ['bomb'], 2, { at: 0.38 })],
    presets: [
      { id: 'lb500x4', name: '4 × 500 lb', place: [P('b', 'lb500', 2)] },
      { id: 'lb250x8', name: '8 × 250 lb', place: [P('b', 'lb250', 4)] },
      { id: 'heavy', name: '4 × 500 lb + 4 × 500 lb (kanat)', place: [P('b', 'lb500', 2), P('w', 'lb500', 2)] },
    ],
  },
  a26b: {
    maxLoad: 2800,
    // Kanat başına yedi HVAR (448 kg): roket rayının sınırı yüksek
    hardpoints: [hp('b', 'Bomba bölmesi', 'bay', 2, 4, 908, ['bomb']), W(454, ['bomb'], 2, { at: 0.42 }), R(7, { at: 0.68, cap: 450 })],
    presets: [
      { id: 'lb500x8', name: '8 × 500 lb', place: [P('b', 'lb500', 4)] },
      { id: 'mix', name: '8 × 500 lb + 14 × HVAR', place: [P('b', 'lb500', 4), P('r', 'hvar', 7)] },
      { id: 'lb1000x4', name: '4 × 1000 lb', place: [P('b', 'lb1000', 2)] },
      { id: 'heavy', name: '8 × 500 lb + 4 × 500 lb (kanat)', place: [P('b', 'lb500', 4), P('w', 'lb500', 2)] },
    ],
  },
  b29: {
    maxLoad: 9100,
    hardpoints: [hp('a', 'Ön bomba bölmesi', 'bay', 1, 40, 4540, ['bomb']), hp('b', 'Arka bomba bölmesi', 'bay', 1, 40, 4540, ['bomb'])],
    presets: [
      { id: 'lb500x36', name: '36 × 500 lb', place: [P('a', 'lb500', 18), P('b', 'lb500', 18)] },
      { id: 'lb1000x18', name: '18 × 1000 lb', place: [P('a', 'lb1000', 9), P('b', 'lb1000', 9)] },
      { id: 'lb100x80', name: '80 × 100 lb (alan)', place: [P('a', 'lb100', 40), P('b', 'lb100', 40)] },
      { id: 'mix', name: '9 × 1000 lb + 18 × 500 lb', place: [P('a', 'lb1000', 9), P('b', 'lb500', 18)] },
    ],
  },
};

function ilTable(): AircraftStores {
  return {
    maxLoad: 650,
    hardpoints: [
      hp('b', 'Kanat bomba bölmeleri', 'bay', 4, 2, 100, ['bomb']), W(250, ['bomb'], 1, { at: 0.3 }), R(4, { at: 0.58 }),
    ],
    presets: [
      { id: 'mix', name: '8 × RS-82 + 4 × FAB-100', place: [P('r', 'rs82', 4), P('b', 'fab100')] },
      { id: 'bombs', name: '6 × FAB-100', place: [P('b', 'fab100'), P('w', 'fab100')] },
      { id: 'heavy', name: '2 × FAB-250', place: [P('w', 'fab250')] },
      { id: 'area', name: '8 × FAB-50 + 8 × RS-82', place: [P('b', 'fab50', 2), P('r', 'rs82', 4)] },
    ],
  };
}

// ---------------------------------------------------------------- doğrulama ve yük özetleri

/** Yerleşimin kapladığı askı sayısı: tek yana takılan yük çift askının yarısında. */
export function pylonsOf(h: Hardpoint, p: Placement): number {
  return p.side && h.kind !== 'bay' && h.pylons >= 2 ? h.pylons / 2 : h.pylons;
}

/** Askı başına izinli kg (ağır bomba askısı araştırılmışsa yüksek sınır). */
export function capOf(h: Hardpoint, has: (id?: string) => boolean): number {
  return h.heavyCap && has('w_heavybomb') ? h.heavyCap : h.cap;
}

/** Bu mühimmat bu askıya uyar mı (araştırma hariç). */
export function fits(spec: AircraftSpec, h: Hardpoint, s: StoreDef): boolean {
  if (!h.accepts.includes(s.kind)) return false;
  if (s.mounts && !s.mounts.includes(h.kind)) return false;
  // Kanat ucuna yalnız ucuna göre tank ya da ray füzesi
  if (!s.mounts && h.kind === 'tip' && s.kind !== 'missile') return false;
  if (s.families && !s.families.includes(spec.family)) return false;
  if (s.carriers && !s.carriers.includes(spec.id)) return false;
  return (h.each ?? h.heavyCap ?? h.cap) >= s.mass;
}

export interface LoadCheck {
  ok: boolean;
  /** Toplam yük (kg). */
  kg: number;
  /** Eksik araştırmalar. */
  missing: string[];
  errors: string[];
}

/** Aynı mühimmatın düğümü ülkenin ağacında başkaysa (Almanya'nın lisansla yaptığı AIM-9B): menşe → { ortak düğüm: ülkenin düğümü }. */
const ORIGIN_REQ: Record<string, Record<string, string>> = { Almanya: { j2_ir: 'de_aim9b' }, 'Birleşik Krallık': { j2_ir: 'uk_aim9b' }, Japonya: { j2_ir: 'jp_aim9b', us_aim9e: 'jp_aim9e' } };
/** Mühimmatın bu uçakta istediği araştırma düğümleri. */
export function storeReqs(spec: AircraftSpec, s: StoreDef): string[] {
  const own = ORIGIN_REQ[spec.origin];
  return (s.requires ?? []).map((r) => own?.[r] ?? r);
}

/** Yerleşimi doğrula: askı sınırları, azami yük, araştırma. */
export function checkPlacement(spec: AircraftSpec, place: Placement[], has: (id?: string) => boolean): LoadCheck {
  const errors: string[] = [];
  const missing = new Set<string>();
  let kg = 0;
  const seen = new Set<string>();
  for (const p of place) {
    if (p.n <= 0) continue;
    const h = spec.hardpoints.find((x) => x.id === p.hp);
    const s = STORES[p.store];
    if (!h || !s) {
      errors.push(L('Bilinmeyen askı ya da mühimmat', 'Unknown hardpoint or store'));
      continue;
    }
    const key = `${h.id}:${p.side ?? 0}`;
    if (seen.has(key) || (p.side ? seen.has(`${h.id}:0`) : seen.has(`${h.id}:1`) || seen.has(`${h.id}:-1`))) errors.push(`${h.name}: ${L('iki ayrı yük', 'two different stores')}`);
    seen.add(key);
    if (!fits(spec, h, s)) errors.push(`${h.name}: ${L(`${s.short} takılamaz`, `${s.short} cannot be fitted`)}`);
    if (p.n > maxOn(h, s)) errors.push(`${h.name}: ${L('askı başına en fazla', 'at most per pylon:')} ${maxOn(h, s)}`);
    if (s.mass * p.n > capOf(h, has)) {
      if (h.heavyCap && s.mass * p.n <= h.heavyCap) missing.add('w_heavybomb');
      else errors.push(`${h.name}: ${L('askı başına en fazla', 'at most per pylon:')} ${capOf(h, has)} kg`);
    }
    for (const r of storeReqs(spec, s)) if (!has(r)) missing.add(r);
    kg += s.mass * p.n * pylonsOf(h, p);
  }
  if (kg > spec.maxLoad) errors.push(`${L('Azami yük aşıldı', 'Maximum load exceeded')} (${Math.round(kg)} / ${spec.maxLoad} kg)`);
  return { ok: errors.length === 0 && missing.size === 0, kg, missing: [...missing], errors };
}

/** Yerleşimden yük nesnesi (özet alanlarıyla). */
export function makeLoadout(spec: AircraftSpec, id: string, name: string, place: Placement[], replaceGuns?: GunSpec[], kitReq?: string): Loadout {
  let bombCount = 0;
  let bombKg = 0;
  let maxBombKg = 0;
  let rocketCount = 0;
  let missileCount = 0;
  let missileRank = 0;
  let tankFuel = 0;
  let mass = 0;
  let drag = 0;
  const extraGuns: GunSpec[] = [];
  const reqs = new Set<string>();
  if (kitReq) reqs.add(kitReq);
  const clean: Placement[] = [];
  for (const p of place) {
    const h = spec.hardpoints.find((x) => x.id === p.hp);
    const s = STORES[p.store];
    if (!h || !s || p.n <= 0) continue;
    clean.push(p.side ? { hp: p.hp, store: p.store, n: p.n, side: p.side } : { hp: p.hp, store: p.store, n: p.n });
    const total = p.n * pylonsOf(h, p);
    mass += s.mass * total;
    if (h.kind !== 'bay') drag += s.drag * total;
    for (const r of storeReqs(spec, s)) reqs.add(r);
    if (h.heavyCap && s.mass * p.n > h.cap) reqs.add('w_heavybomb');
    if (s.kind === 'bomb') {
      bombCount += total;
      bombKg += s.mass * total;
      maxBombKg = Math.max(maxBombKg, s.mass);
    } else if (s.kind === 'rocket') rocketCount += total * (s.rounds ?? 1);
    else if (s.kind === 'missile') {
      missileCount += total;
      missileRank += total * (s.missile?.rank ?? 0);
    }
    else if (s.kind === 'tank') tankFuel += (s.fuelKg ?? 0) * total;
    else if (s.kind === 'gunpod' && s.gun) {
      // Her gondol kendi askısında: iki yana dönüşümlü
      for (let i = 0; i < total; i++) extraGuns.push({ ...s.gun, x: (p.side ?? (i % 2 ? -1 : 1)) * (h.at ?? 0.36) * (spec.span / 2) });
    }
  }
  return {
    id, name: storeName(name), place: clean, replaceGuns, reqs: [...reqs], bombCount, bombKg, maxBombKg, rocketCount, missileCount, missileRank, tankFuel,
    extraGuns: extraGuns.length ? extraGuns : undefined, mass, drag,
  };
}

/** Yük özeti metni (ör. "1 × SC 500 · 2 × SC 250"). */
export function loadoutSummary(spec: AircraftSpec, lo: Loadout): string {
  // Aynı mühimmat (iki yana ayrı takılmış olsa da) tek kalem
  const byStore = new Map<string, number>();
  for (const p of lo.place) {
    const h = spec.hardpoints.find((x) => x.id === p.hp);
    const s = STORES[p.store];
    if (h && s && p.n > 0) byStore.set(s.short, (byStore.get(s.short) ?? 0) + p.n * pylonsOf(h, p));
  }
  const parts = [...byStore].map(([s, n]) => `${n} × ${s}`);
  if (lo.replaceGuns) parts.unshift(lo.replaceGuns.map((g) => g.name).join(', '));
  return parts.join(' · ');
}

/** Hazır yükler + standart (boş) yük + silah kitleri. */
export function buildLoadouts(spec: AircraftSpec, kits: { id: string; name: string; replaceGuns: GunSpec[]; requires?: string }[]): Loadout[] {
  const t = STORE_TABLE[spec.id];
  const out: Loadout[] = [makeLoadout(spec, 'std', 'Standart', [])];
  for (const k of kits) out.push(makeLoadout(spec, k.id, k.name, [], k.replaceGuns, k.requires));
  for (const p of t?.presets ?? []) out.push(makeLoadout(spec, p.id, p.name, p.place, p.keepGuns?.map((i) => spec.guns[i])));
  return out;
}

/** Bu yük için gereken araştırmalar tamam mı. */
export function loadoutAllowed(l: Loadout, has: (id?: string) => boolean): boolean {
  return l.reqs.every((r) => has(r));
}
