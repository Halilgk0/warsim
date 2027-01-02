// Uçak katalogu: gerçek uçaklardan alınmış kütle, kanat, motor ve silah verileri (yaklaşık değerler).
// Sürükleme katsayısı (Cd0) her uçağın bilinen azami hızına göre kalibre edilir; tırmanış, tavan,
// seyir hızı, menzil ve dönüş performansı aynı fizik modelinden türetilir. Tüm sayılar SI birimindedir.

import { BASE_MODS } from '../mods';
import { RHO0, sigma, soundSpeed } from '../atmosphere';
import { dragAt, fuelFlowAt, inducedK, liftLimitG, stallSpeedAt, sustainableLoad, thrustAt, waveCd, type ThrustState } from './aero';
import { G, clamp } from '../../core/math';
import { BOMBS, ROCKETS, STORE_TABLE, buildLoadouts, familyOf, type Family, type Hardpoint } from './stores';
import { RADARS, type RadarDef } from './radars';
import { DECOYS, type DecoyDef } from './dispensers';
import { EN, L, terms } from '../../i18n';
import { DESC_EN, NAME_EN, ORIGIN_EN } from './specsEn';
import { DERIVED, unpackDerived } from './derived';
import * as dm from '../dmath';

export type GenerationId = 'P1' | 'P2' | 'J1' | 'J2' | 'J3' | 'J4' | 'J45' | 'J5';
export type Role = 'fighter' | 'diveBomber' | 'bomber' | 'attacker';
/** turn: dönüş savaşına girer. energy: dal-vur-tırman (boom & zoom). */
export type Tactic = 'turn' | 'energy';
export type Caliber = 'small' | 'heavy' | 'cannon';
export type EngineKind = 'inline' | 'radial' | 'jet';

export interface GenerationInfo {
  id: GenerationId;
  label: string;
  name: string;
  era: string;
  summary: string;
  tech: string[];
  /** Bu sürümde savaşabiliyor mu (füze/radar gerektirmeyen nesiller). */
  playable: boolean;
}

export const GENERATIONS: GenerationInfo[] = [
  {
    id: 'P1', label: 'P1', name: L('Erken pervaneli', 'Early piston'), era: '1936–1941', playable: true,
    summary: L('Makineli tüfekler, ilk toplar ve gözle tespit. Dönüş savaşı, pike ve yatay bombardıman dönemi.',
      'Machine guns, the first cannon and visual spotting. The era of turn fights, dive bombing and level bombing.'),
    tech: EN ? ['Inline engine (V12)', 'Machine-gun battery', 'Dive brakes', 'Defensive turrets'] : ['Sıra motor (V12)', 'Makineli bataryası', 'Pike freni', 'Savunma taretleri'],
  },
  {
    id: 'P2', label: 'P2', name: L('Gelişmiş pervaneli', 'Late piston'), era: '1941–1945', playable: true,
    summary: L('2000 bg motorlar, iki kademeli süperşarj, acil güç, zırhlı taarruz uçakları ve roketler. Enerji taktiği öne çıkar.',
      '2000 hp engines, two-stage superchargers, emergency power, armoured attack aircraft and rockets. Energy tactics come to the fore.'),
    tech: EN ? ['Two-stage supercharger', 'Water-methanol injection', 'Armour', 'Rockets', 'Gyro gunsight'] : ['İki kademeli süperşarj', 'Su-metanol enjeksiyonu', 'Zırh', 'Roket', 'Jiroskoplu nişangâh'],
  },
  {
    id: 'J1', label: 'J1', name: L('1. nesil jet', '1st-gen jet'), era: '1944–1955', playable: true,
    summary: L('Turbojet ve ok kanat. Silah hâlâ yalnızca top; hız her şeydir. Erken jetlerde gaz tepkisi yavaştır.',
      'Turbojets and swept wings. Guns are still the only weapon; speed is everything. Early jets respond slowly to the throttle.'),
    tech: EN ? ['Turbojet', 'Swept wing', 'Radar-ranging gunsight', 'Ejection seat'] : ['Turbojet', 'Ok kanat', 'Radar telemetreli nişangâh', 'Fırlatma koltuğu'],
  },
  {
    id: 'J2', label: 'J2', name: L('2. nesil jet', '2nd-gen jet'), era: '1955–1965', playable: true,
    summary: L('Süpersonik hız, ilk ısı güdümlü füzeler (yalnız arka sektör), basit menzil radarı.',
      'Supersonic speed, the first heat-seeking missiles (rear aspect only), a simple ranging radar.'),
    tech: EN ? ['Afterburner', 'IR missile (rear aspect)', 'Ranging radar'] : ['Art yakıcı', 'IR füze (arka sektör)', 'Menzil radarı'],
  },
  {
    id: 'J3', label: 'J3', name: L('3. nesil jet', '3rd-gen jet'), era: '1965–1975', playable: false,
    summary: L('Yarı aktif radar güdümlü füzelerle görüş ötesi çatışma. Füze vurana kadar radar kilidi korunmalı.',
      'Beyond-visual-range combat with semi-active radar missiles. The radar lock must be held until the missile hits.'),
    tech: EN ? ['SARH missile', 'Pulse radar', 'Radar warning receiver'] : ['SARH füze', 'Darbeli radar', 'Radar ikaz alıcısı'],
  },
  {
    id: 'J4', label: 'J4', name: L('4. nesil jet', '4th-gen jet'), era: '1975–1990', playable: false,
    summary: L('Yüksek manevra, aşağı bakabilen darbeli-doppler radar, her açıdan IR füze, chaff ve flare.',
      'High agility, look-down pulse-Doppler radar, all-aspect IR missiles, chaff and flares.'),
    tech: EN ? ['Pulse-Doppler radar', 'All-aspect IR', 'Fly-by-wire', 'Chaff / flare'] : ['Darbeli-doppler radar', 'Her açıdan IR', 'Fly-by-wire', 'Chaff / flare'],
  },
  {
    id: 'J45', label: 'J4.5', name: L('4.5 nesil jet', '4.5-gen jet'), era: '1990–2005', playable: false,
    summary: L('Aktif radar güdümlü ateşle-unut füzeler, AESA radar, veri bağı, kanard tasarımlar.',
      'Fire-and-forget active radar missiles, AESA radar, data links, canard designs.'),
    tech: EN ? ['ARH missile', 'AESA', 'Data link'] : ['ARH füze', 'AESA', 'Veri bağı'],
  },
  {
    id: 'J5', label: 'J5', name: L('5. nesil jet', '5th-gen jet'), era: '2005+', playable: false,
    summary: L('Düşük radar izi, süper seyir ve sensör füzyonu. Önce gören, önce vurur.',
      'Low observability, supercruise and sensor fusion. Whoever sees first, shoots first.'),
    tech: EN ? ['Low observability', 'Supercruise', 'Sensor fusion'] : ['Düşük radar izi', 'Süper seyir', 'Sensör füzyonu'],
  },
];

/**
 * Silah yerleşimi. Kanat silahları yakınsama mesafesinde kesişir (önünde ve ötesinde mermiler yana dağılır);
 * gövde/burun ve göbek silahları eksen boyunca paraleldir. Pervane içinden ateşleyen senkronize silahlar
 * (motor kaputu, kanat kökü) senkronizasyon yüzünden daha yavaş atar.
 */
export type GunMount = 'wing' | 'root' | 'cowl' | 'nose' | 'hub' | 'pod';

export const MOUNT_NAMES: Record<GunMount, string> = {
  wing: L('kanat', 'wing'), root: L('kanat kökü, senkronize', 'wing root, synchronised'), cowl: L('motor kaputu, senkronize', 'cowling, synchronised'),
  nose: L('burun', 'nose'), hub: L('pervane göbeği', 'propeller hub'), pod: L('gondol', 'pod'),
};

/** Senkronize silahın atış hızı çarpanı. */
export const SYNC_RATE = 0.85;
/** Kanat silahlarının yakınsama mesafesi (m): dönemin tipik ayarı ~230–275 m. */
export const CONVERGENCE = 250;

export interface GunSpec {
  name: string;
  caliber: Caliber;
  mount: GunMount;
  /** Gövde ekseninden yanal uzaklık (m). Çift taraflıda iki kanada dönüşümlü; tek silahta işaret tarafı (− sol). */
  x: number;
  /** Silahlar iki kanatta (ya da iki yanda) mı. */
  paired: boolean;
  /** Saniyede simüle edilen mermi (her mermi birkaç gerçek mermiyi temsil eder). */
  rate: number;
  damage: number;
  muzzleVel: number;
  /** Saçılma (radyan). */
  dispersion: number;
  range: number;
  ammo: number;
  /**
   * Uzaktan ateş topu (50 mm MK 214 A): bombardıman uçağına nişancıların menzili dışından, kendi menzilinin sınırında
   * açılır (ai/combat.ts tryFire). Atışı yavaş: sesi seri döngüsü değil, mermi başına tek vuruş (audio/battle.ts).
   */
  standoff?: boolean;
  /** Burun silahında namlu ağzının uçak merkezinden uzaklığı (m; yoksa gövde boyunun 0,42'si): burundan taşan uzun namlu. */
  muzzle?: number;
  /** Ses için (audio/guns.ts): silah türü (GT anahtarı), namlu sayısı, namlu başına gerçek atış hızı (dakikada; senkronluda düşük). */
  type?: string;
  count?: number;
  rpm?: number;
}

export interface BombDef {
  name: string;
  mass: number;
  blastRadius: number;
  damage: number;
}

export interface RocketDef {
  /** Yükün kimliği (stores.ts) ya da gondolun roketi (s5, sneb): havadaki modeli bundan. */
  id: string;
  name: string;
  damage: number;
  blastRadius: number;
  /** Motorun uçağın hızına eklediği (m/s) ve yanma süresi (s). */
  speed: number;
  burn: number;
  /** Hava direnci: yavaşlama = dragK · v² (1/m; çaptan ve ağırlıktan). */
  dragK: number;
  mass: number;
}

/**
 * Güdümlü füze (havadan havaya). Bombalar gibi ortak katalogdadır (stores.ts MISSILES): uçağa göre değişmez, her uçağa yalnız gerçekte
 * taşıdıkları takılır (StoreDef.carriers). Hareketi sim/missiles.ts, atış kararı ai/missiles.ts: motor yandıkça hızlanır, sonra süzülür;
 * oransal güdümle döner, dönüş yeteneği hızının karesiyle ve hava yoğunluğuyla azalır. Radar güdümlü füzenin isabeti atan uçağın
 * radarına bağlıdır (radars.ts).
 */
export interface MissileDef {
  /** Katalogdaki kimliği (STORES; kayıtlara yazılır, değişmez) ve modelin biçimi (storeModels.ts). */
  id: string;
  name: string;
  short: string;
  /** Arayıcı: ısı (yalnız sıcak egzoz) ya da yarı etkin radar (atan uçağın radarı hedefi vuruşa dek aydınlatır). */
  seeker: 'ir' | 'sarh';
  /** Boy, çap, kanat açıklığı (m; çizim). */
  length: number;
  dia: number;
  span: number;
  /** Atış kütlesi ve içindeki yakıt (kg). */
  mass: number;
  propellant: number;
  /** İtki (N) ve yanma süresi (s). */
  thrust: number;
  burn: number;
  /** Sıfır kaldırma sürükleme alanı (m², ses üstünde). */
  cdA: number;
  /** Deniz seviyesinde Mach 2'de azami dönüş (g). */
  nMax: number;
  /** Arayıcının görüş açısı (tam, °), dönebildiği açı (°, gövdeden) ve takip hızı (°/s). */
  fov: number;
  gimbal: number;
  track: number;
  /** Hedefin arka yarı küresinde egzozu görebildiği açı (°, kuyruk ekseninden); radar güdümlüde 180. */
  aspect: number;
  /** Her yönden gören başlıkta, hedefin önden ve yandan görünen ısısının arkadan görünene oranı (yoksa yalnız arkadan görür). */
  front?: number;
  /** Isı arayıcının, tam güçteki (art yakıcısız) jeti tam arkadan gördüğü uzaklık (m); soğutulan arayıcı daha uzağı görür. */
  sense: number;
  /** Güneşe aldanma: görüş hattının güneşe yakınlığı (°) ve o açıdayken saniyedeki olasılığı; alçak hedefin altındaki sıcak zemine aldanma (1/s). */
  sunAngle: number;
  sunRate: number;
  groundRate: number;
  /** Tek bir flare'in (radar güdümlüde chaff'ın) bu füzeyi kandırma payı; tahmin (sim/decoys.ts). */
  lure: number;
  /** En yakın ve (12 km'de, arkadan) en uzak atış mesafesi (m); alçakta en uzak %42'sine düşer (missiles.ts missileRange). */
  rangeMin: number;
  rangeMax: number;
  /** Oransal güdüm katsayısı, güdümün başlama gecikmesi (s), ömrü (s). */
  navGain: number;
  guideDelay: number;
  life: number;
  /** Yakınlık tapası (m), parça yarıçapı (m) ve merkezdeki hasar. */
  fuse: number;
  blastRadius: number;
  damage: number;
  /** Harp başlığı sürekli çubuk: yakında yapıyı keser, halkanın dışında zararsız (yoksa parça tesirli). */
  rod?: boolean;
  /** Atış anında izin verilen yük katsayısı (g). */
  launchG: number;
  /** Motor, başlık ya da tapa arızasıyla boşa giden atışların payı. */
  dud: number;
  /** Otomatik yük ve pilotun seçimi: büyük olan yeğlenir. */
  rank: number;
}

/** Bir askı noktasına takılan yük: askı başına n adet (çift askıda toplam 2n). */
export interface Placement {
  hp: string;
  store: string;
  n: number;
  /** Yalnız bir yan (çift askıda; 1 = sol kanat, modelde +x; −1 = sağ). Yoksa iki yan da. */
  side?: 1 | -1;
}

/** Dış yük düzeni (hazır ya da oyuncunun serbest seçtiği) ve özetleri. */
export interface Loadout {
  id: string;
  name: string;
  place: Placement[];
  /** Silah kiti: ana silahların yerine geçen silahlar (ör. burun topu değişimi). */
  replaceGuns?: GunSpec[];
  /** Gereken araştırmalar. */
  reqs: string[];
  bombCount: number;
  bombKg: number;
  /** En ağır tek bomba (kg). */
  maxBombKg: number;
  rocketCount: number;
  missileCount: number;
  /** Takılı füzelerin değeri (MissileDef.rank toplamı): otomatik yük en iyisini seçer. */
  missileRank: number;
  /** Atılabilir tanklardaki yakıt (kg). */
  tankFuel: number;
  /** Top gondollarının silahları. */
  extraGuns?: GunSpec[];
  /** Toplam yük kütlesi (kg). */
  mass: number;
  /** Dış yüklerin parazit sürüklemeye katkısı. */
  drag: number;
}

/** Katalog tanımındaki eski biçim (yalnız silah kitlerini okumak için). */
interface LegacyLoadout {
  id: string;
  name: string;
  bombs?: { def: BombDef; count: number };
  rockets?: { def: RocketDef; count: number };
  tankKg?: number;
  extraGuns?: GunSpec[];
  replaceGuns?: GunSpec[];
  drag: number;
  mass?: number;
  requires?: string;
}

/** Savunma tareti. yaw: buruna göre merkez açı (derece, sağa pozitif, 180 = arka). */
export interface TurretSpec {
  name: string;
  offset: [number, number, number];
  yaw: number;
  yawHalf: number;
  pitchMin: number;
  pitchMax: number;
  gun: GunSpec;
  /** Motorlu taret (yansıtıcı nişangâh, sabit platform); yoksa elle tutulan, açık nişangâhlı silah. */
  power: boolean;
}

export interface DiveProfile {
  /** Dalışa geçilen bakış açısı (derece). */
  diveAngle: number;
  /** Bırakma irtifası (hedefe göre, m). */
  releaseAlt: number;
}

export interface EngineSpec {
  name: string;
  kind: EngineKind;
  count: number;
  /** Pistonlu: motor başına askerî güç (kW), kritik irtifada. */
  kw?: number;
  /** Kritik (tam gaz) irtifa (m). */
  critAlt: number;
  /** İki kademeli / turbo süperşarj: kritik irtifa zaten yüksek. */
  twoStage?: boolean;
  /** Deniz seviyesindeki gücün kritik irtifadaki güce oranı (kalkış gücü yüksek motorlarda > 1). */
  sl?: number;
  /** Acil güç çarpanı (1 = yok). */
  wep: number;
  propEff: number;
  /** Jet: motor başına kuru itki (kN). */
  kn?: number;
  /** Art yakıcılı itki (kN). */
  abKn?: number;
  /** Rölantiden tam devire süre (s). */
  spool: number;
  /** Jet özgül yakıt tüketimi (kg / N·saat). */
  tsfc: number;
  /** Ses üstünde hava girişinin itki kaybı, (Mach − 1)² başına (yoksa 0,28: şok konisiz burun girişi). Yarım konili giriş az kaybeder. */
  inletLoss?: number;
  /**
   * İrtifa düşüşü üssü: pistonluda kritik irtifanın üstünde güç (σ/σkrit)^lapse, jette itki σ^lapse. Elle yazılmaz:
   * uçağın CEILINGS'te tavanı varsa türetmede o tavana göre bulunur, yoksa varsayılan (aero.ts PISTON_LAPSE, JET_LAPSE).
   */
  lapse?: number;
  /**
   * Şamandıralı karbüratör: eksi G'de yakıt kesilir, motor bir an susar (erken Merlin, Sakae, M-63, VK-105).
   * 1 = tam etki, 0,5 = kısıtlayıcıyla hafifletilmiş (1941 "Miss Shilling" deliği). Püskürtmeli ve basınçlı
   * karbüratörlü motorlarda (DB 601/605, BMW 801, ASh-82FN, Allison, Packard Merlin) yok.
   */
  floatCarb?: number;
}

export interface PerfTable {
  alt: number[];
  vmax: number[];
  climb: number[];
  /** En iyi tırmanmanın uçuş hızı (m/sn). */
  vy: number[];
}

export interface AircraftSpec {
  id: string;
  /** Gerçek adı. */
  name: string;
  /** Kısa etiket. */
  abbr: string;
  origin: string;
  year: number;
  generation: GenerationId;
  role: Role;
  /** Model anahtarı (render/models). */
  model: string;
  description: string;
  hp: number;
  /** Kaba boyut (m): nişan konisi ve dayanıklılık için. İsabet gerçek ölçülerle sınanır (hitbox.ts). */
  size: number;
  /** Gövde uzunluğu (m). */
  length: number;
  /** Hayati bölge zırhı: 0 yok … 0.8 ağır zırh. */
  armor: number;
  crew: number;
  engines: number;
  engine: EngineSpec;
  /** Yakıt ve dış yük hariç kütle (mürettebat, mühimmat, yağ dahil), kg. */
  massEmpty: number;
  /** İç tank yakıtı (kg). */
  fuelKg: number;
  wingArea: number;
  span: number;
  clMax: number;
  oswald: number;
  /** Parazit sürükleme katsayısı (azami hıza göre kalibre). */
  cd0: number;
  /** Dalga sürüklemesi tavanı (ΔCd). */
  cdWave: number;
  /** Kritik Mach sayısı. */
  mcrit: number;
  /** Sürükleme ıraksama Mach'ı: dalga sürüklemesi bunun ötesinde dik yükselir (aero.ts waveCd). */
  mdd: number;
  /** Yüksek Mach'ta burun düşmesi / kumanda kilitlenmesi (0..1). */
  machTuck: number;
  /** Aşılmaması gereken gösterge hızı (m/s). */
  vne: number;
  /** Yapısal / pilot G sınırı. */
  nMax: number;
  /** Azami yuvarlanma hızı (rad/s), rollIas gösterge hızında. */
  rollPeak: number;
  rollIas: number;
  /** rollIas üstünde yuvarlanmanın sıfıra indiği hız payı (m/s). */
  rollFade: number;
  /** G artış hızı (G/s). */
  gOnset: number;
  /** Arka görüş (0 kör … 1 tam). */
  rearView: number;
  diveBrakes: boolean;
  /** Hava freninin eklediği sürükleme (ΔCd0, kanat alanına göre); 0 = yok ya da simde kullanılmıyor (yalnız görüntü). */
  airBrake: number;
  /** Hava savunma görevine de çıkar (devriye, önleme, eskort): bütün avcılar ve füze taşıyan A-4B. */
  airDuty: boolean;
  /** Yatay bombardımanın yanında alçaktan taarruza da çıkan bombardıman uçağı (Buccaneer S.2). Taarruzda ağır uçak gibi değil taarruz uçağı gibi uçar. */
  strikeDuty: boolean;
  /**
   * Radarla mesafe ölçen, öndeliği kendisi hesaplayan nişangâh (AN/APG-30 + A-4, AN/APS-67): pilot hedefi izlerken öndelik
   * noktasının gerisinde kalmaz, ateşi daha uzaktan açar (`combat.ts` `gunSolution`, `tryFire`).
   */
  radarSight: boolean;
  /** Burundaki radar (radars.ts): mesafe radarı nişangâhı besler, arama radarı hedefi izler ve radar güdümlü füzeyi yöneltir. */
  radar: RadarDef | null;
  /** Flare ve chaff atıcısı (dispensers.ts); araştırılınca takılır (ModEffects.decoys). */
  decoys: DecoyDef | null;
  /** Önlemede önce tırmanış hızına koşar, sonra o hızı tutarak dik tırmanır (ai/intercept.ts jetClimb); 2. nesil jetler. */
  climbRun: boolean;
  /**
   * Kanadı ağırlığına göre çok küçük avcı (boş 300 kg/m²'nin üstünde: F-104A 343, F-100D 255, MiG-15 176). Çok geniş döner: dalıp
   * geçer, uzaklaşıp yeniden gelir (ai/combat.ts); iniş paterninde geniş uçar (ai/ops.ts).
   */
  wideTurn: boolean;
  /**
   * Flap ve takım açıkken Clmax çarpanı (yoksa 1,42) ve Cd0 çarpanı (yoksa FLAP_DRAG). Küçük flaplı, sabit takımlı uçakta
   * genel çarpan fazla gelir: takımın sürüklemesi zaten Cd0'da, flap kanadın küçük bir parçası (Hs 123).
   */
  flapCl?: number;
  flapDrag?: number;
  /**
   * Kalkış flabının Clmax çarpanı: verilirse tekerler bu flaplı tutunma hızına göre kesilir, uçak temiz hıza gelene dek flabı açık uçar
   * (F-104A: gerçekte ~352 km/sa; temiz kanatla 435 çıkıyordu). Ötekilerin temiz kanatla bulunan hızı gerçeğine yakın.
   */
  takeoffCl?: number;
  tactic: Tactic;
  visualRange: number;
  /** Kuyruk tekerlekli (yerde burnu havada durur). */
  tailDragger: boolean;
  guns: GunSpec[];
  turrets: TurretSpec[];
  loadouts: Loadout[];
  /** Dış yük askı noktaları ve azami yük. */
  hardpoints: Hardpoint[];
  maxLoad: number;
  /** Mühimmat ailesi (ülke). */
  family: Family;
  dive?: DiveProfile;
  /** Fabrikada üretim süresi (s). */
  buildTime: number;
  cruiseAlt: number;
  /** Bu sürümde uçurulabilir mi. */
  playable: boolean;
  /**
   * Tutunma kaybında vrilleye girme eğilimi (1 = ortalama). Uyarısız sert "snap" yapan uçak (MiG-15, Fw 190, I-16)
   * yüksek; tutunmadan önce sarsıntıyla uyaran, uysal uçak (Spitfire, Hurricane, Hellcat) düşük.
   */
  spinProne: number;
  /** Düz uçuşta (art yakıcıyla) ses hızını aşar: pilot Mach duvarında frenlemez, dalış sınırı Mach 1,3. */
  supersonic: boolean;

  // --- Türetilmiş performans
  /** Azami hız (gerçek, m/s) ve irtifası. */
  vMax: number;
  vMaxAlt: number;
  vMaxSL: number;
  /** Deniz seviyesinde 1G tutunma hızı (tipik ağırlık). */
  vStall: number;
  vDive: number;
  /** Köşe hızında sürdürülebilir G (deniz seviyesi). */
  nSustain: number;
  /** Statik itki ivmesi (m/s²). */
  thrust: number;
  /** Deniz seviyesinde tırmanma hızı (m/s). */
  climbRate: number;
  ceiling: number;
  cruiseSpeed: number;
  cruiseThrottle: number;
  /** Seyirde yakıt akışı (kg/s). */
  cruiseFlow: number;
  fuelMinutes: number;
  /** Deniz seviyesinde en iyi sürdürülebilir 360° dönüş süresi (s) ve hızı. */
  turnTime: number;
  turnSpeed: number;
  perf: PerfTable;
  /** Art yakıcısız tam güçte başarım (art yakıcısı olmayan uçakta null). */
  perfDry: PerfTable | null;
}

const d = (deg: number) => (deg * Math.PI) / 180;
const kmh = (v: number) => v / 3.6;

// ---------------------------------------------------------------- mühimmat

export { BOMBS, ROCKETS };

interface GunType {
  name: string;
  caliber: Caliber;
  rpm: number;
  /** Gerçek mermi başına hasar. */
  dmg: number;
  mv: number;
  disp: number;
  range: number;
  standoff?: boolean;
  muzzle?: number;
}

const GT: Record<string, GunType> = {
  mg77: { name: '7,7 mm Browning', caliber: 'small', rpm: 1150, dmg: 0.62, mv: 745, disp: 0.019, range: 600 },
  mg792: { name: '7,92 mm MG 17', caliber: 'small', rpm: 1100, dmg: 0.62, mv: 755, disp: 0.019, range: 600 },
  t97: { name: L('7,7 mm Tip 97', '7.7 mm Type 97'), caliber: 'small', rpm: 900, dmg: 0.62, mv: 745, disp: 0.019, range: 600 },
  t99: { name: L('20 mm Tip 99', '20 mm Type 99'), caliber: 'cannon', rpm: 500, dmg: 3.8, mv: 600, disp: 0.02, range: 550 },
  // Tip 99 Model 2 (Oerlikon FF L türevi): aynı 20 mm mermi, uzun namlu ve 20 × 101 mm fişekle 750 m/sn; N1K2-J'de şeritli besleme (Mk 4)
  t99_2: { name: L('20 mm Tip 99 Model 2', '20 mm Type 99 Model 2'), caliber: 'cannon', rpm: 490, dmg: 3.8, mv: 750, disp: 0.018, range: 650 },
  t2: { name: L('13 mm Tip 2', '13 mm Type 2'), caliber: 'heavy', rpm: 900, dmg: 1.2, mv: 750, disp: 0.02, range: 600 },
  t92: { name: L('7,7 mm Tip 92', '7.7 mm Type 92'), caliber: 'small', rpm: 600, dmg: 0.62, mv: 745, disp: 0.022, range: 500 },
  // Ordunun 7,7 mm'likleri: sabit Tip 89 (Vickers türevi) ve arka nişancının Te-4'ü
  t89: { name: L('7,7 mm Tip 89', '7.7 mm Type 89'), caliber: 'small', rpm: 900, dmg: 0.62, mv: 745, disp: 0.019, range: 600 },
  te4: { name: '7,7 mm Te-4', caliber: 'small', rpm: 600, dmg: 0.62, mv: 745, disp: 0.022, range: 500 },
  mg15: { name: '7,92 mm MG 15', caliber: 'small', rpm: 1000, dmg: 0.62, mv: 755, disp: 0.02, range: 550 },
  mg81: { name: '7,92 mm MG 81', caliber: 'small', rpm: 1500, dmg: 0.62, mv: 755, disp: 0.02, range: 550 },
  mg762: { name: '7,62 mm ShKAS', caliber: 'small', rpm: 1800, dmg: 0.55, mv: 825, disp: 0.02, range: 600 },
  m1919: { name: '7,62 mm M1919', caliber: 'small', rpm: 1200, dmg: 0.6, mv: 850, disp: 0.02, range: 600 },
  mg127: { name: '12,7 mm M2', caliber: 'heavy', rpm: 800, dmg: 1.4, mv: 870, disp: 0.016, range: 750 },
  ubt: { name: '12,7 mm UB', caliber: 'heavy', rpm: 1000, dmg: 1.4, mv: 860, disp: 0.017, range: 700 },
  mg131: { name: '13 mm MG 131', caliber: 'heavy', rpm: 900, dmg: 1.3, mv: 750, disp: 0.017, range: 700 },
  // MG 151/15: MG 151'in ilk, 15 × 96 mm fişekli sürümü (Do 217 E'nin burnunda); 57–72 g mermi, ~850–960 m/sn, dakikada ~700 atış
  mg15115: { name: '15 mm MG 151/15', caliber: 'heavy', rpm: 700, dmg: 2.2, mv: 900, disp: 0.015, range: 750 },
  // Ho-103 (Tip 1 makineli top): Browning'in 12,7 × 81 mm fişekli hafif türevi; 36 g'lık mermi, 780 m/sn, dakikada ~900 atış
  ho103: { name: '12,7 mm Ho-103', caliber: 'heavy', rpm: 900, dmg: 1.3, mv: 780, disp: 0.017, range: 650 },
  // Ho-5: Ho-103'ün 20 × 94 mm'ye büyütülmüşü; hafif mermi (84 g), 750 m/sn, dakikada ~850 atış
  ho5: { name: '20 mm Ho-5', caliber: 'cannon', rpm: 850, dmg: 4.3, mv: 750, disp: 0.017, range: 650 },
  // Ho-3 (Tip 97 20 mm tanksavar tüfeğinden): ağır, yavaş atışlı top; 20 × 125 mm fişek, ~127 g mermi, 815 m/sn, dakikada ~400 atış,
  // 50 mermilik tambur (Ki-45 Kai Ko'nun karnında)
  ho3: { name: '20 mm Ho-3', caliber: 'cannon', rpm: 400, dmg: 5.5, mv: 815, disp: 0.018, range: 700 },
  // Tip 5 (donanmanın 30 × 122 mm topu, 1945): ~345 g mermi, 750 m/sn, dakikada 400–500 atış
  // Ho-401 (ordunun 57 mm topu, Ki-102b'nin burnunda, 16 mermi): ~1,5 kg'lık mermi, ~500 m/sn, dakikada ~80 atış (yaklaşık değerler)
  ho401: { name: '57 mm Ho-401', caliber: 'cannon', rpm: 80, dmg: 70, mv: 500, disp: 0.016, range: 900 },
  t5: { name: L('30 mm Tip 5', '30 mm Type 5'), caliber: 'cannon', rpm: 450, dmg: 15, mv: 750, disp: 0.018, range: 700 },
  // Tip 98 (MG 15'in ordu kopyası): arka nişancının 7,92 mm el tüfeği, 75 mermilik çift tambur
  t98: { name: L('7,92 mm Tip 98', '7.92 mm Type 98'), caliber: 'small', rpm: 1000, dmg: 0.62, mv: 750, disp: 0.02, range: 550 },
  ff: { name: '20 mm MG FF', caliber: 'cannon', rpm: 520, dmg: 3.8, mv: 600, disp: 0.02, range: 550 },
  // MG FF/M (1940'tan): ince cidarlı yüksek patlayıcılı "Minengeschoss" (MG 151/20'ninkiyle aynı mermi), daha hızlı
  ffm: { name: '20 mm MG FF/M', caliber: 'cannon', rpm: 540, dmg: 5.5, mv: 700, disp: 0.02, range: 600 },
  mg151: { name: '20 mm MG 151/20', caliber: 'cannon', rpm: 700, dmg: 6, mv: 790, disp: 0.016, range: 700 },
  hisp: { name: '20 mm Hispano', caliber: 'cannon', rpm: 600, dmg: 5.5, mv: 880, disp: 0.015, range: 750 },
  shvak: { name: '20 mm ShVAK', caliber: 'cannon', rpm: 750, dmg: 4.5, mv: 790, disp: 0.017, range: 700 },
  // B-20 (Berezin): ShVAK'ın 20 × 99R fişeğini atan daha hafif top, dakikada ~800 atış (Yak-9P'de göbekte ve kaportada)
  b20: { name: '20 mm B-20', caliber: 'cannon', rpm: 800, dmg: 4.5, mv: 790, disp: 0.017, range: 700 },
  vya: { name: '23 mm VYa', caliber: 'cannon', rpm: 600, dmg: 7.5, mv: 905, disp: 0.016, range: 750 },
  ns23: { name: '23 mm NS-23', caliber: 'cannon', rpm: 550, dmg: 7, mv: 690, disp: 0.017, range: 700 },
  // MiG-19'un topu: 30 × 155 mm, ~410 g mermi, 780–800 m/sn, dakikada 850–1.000 atış (en wikipedia, NR-30)
  // ADEN: Mauser MG 213C'den türetilen İngiliz revolver topu, 30 × 113 mm; dakikada 1.200–1.400 atış (en wikipedia, ADEN cannon: 1.200–1.700),
  // 741 m/sn, ~240 g'lık mermi; DEFA 552'nin kardeşi
  aden: { name: '30 mm ADEN', caliber: 'cannon', rpm: 1200, dmg: 14, mv: 740, disp: 0.016, range: 750 },
  nr30: { name: '30 mm NR-30', caliber: 'cannon', rpm: 900, dmg: 16, mv: 790, disp: 0.016, range: 800 },
  nr23: { name: '23 mm NR-23', caliber: 'cannon', rpm: 850, dmg: 6, mv: 680, disp: 0.016, range: 750 },
  // DEFA 552: Mauser MG 213C'den türetilen Fransız revolver topu, 30 × 113 mm; dakikada 1.100–1.500 atış, 765–815 m/sn, ~270 g'lık mermi (en
  // wikipedia, DEFA cannon). Hasarı MK 108'inkiyle Tip 5'inki arasında
  defa552: { name: '30 mm DEFA 552', caliber: 'cannon', rpm: 1300, dmg: 14, mv: 800, disp: 0.016, range: 750 },
  // M39: beş hazneli döner toplu (revolver) 20 mm; dakikada ~1500 mermi, namlu çıkış hızı 1030 m/s (B-57B, F-86H)
  m39: { name: '20 mm M39', caliber: 'cannon', rpm: 1500, dmg: 5.5, mv: 1030, disp: 0.014, range: 800 },
  // M61 (ilk adı T171E3): altı namlulu döner top, M39'la aynı 20 × 102 mm fişek. F-104A'daki takılışı dakikada 4.000 atış (sonraki
  // sürümler 6.000); namlu demeti döndüğü için dağılımı dar
  m61: { name: '20 mm M61 Vulcan', caliber: 'cannon', rpm: 4000, dmg: 5.5, mv: 1030, disp: 0.012, range: 800 },
  // AN/M3: Hispano'nun ABD'de hızlandırılmış türevi (20 × 110 mm), dakikada ~800 atış (F9F-2, AD-4)
  anm3: { name: '20 mm AN/M3', caliber: 'cannon', rpm: 800, dmg: 5.5, mv: 840, disp: 0.015, range: 750 },
  // M24A1: AN/M3'ün elektrikle ateşlenen sürümü; mermisi ve balistiği aynı, dakikada ~750–800 atış (B-66B'nin kuyruk tareti)
  m24: { name: '20 mm M24', caliber: 'cannon', rpm: 780, dmg: 5.5, mv: 840, disp: 0.015, range: 750 },
  // Colt Mk 12: donanmanın 20 × 110 mm USN fişekli topu; hafif mermi, ~1.010 m/sn, dakikada ~1.000 atış; titreşimle dağılımı geniş (A-4, F-8)
  mk12: { name: '20 mm Mk 12', caliber: 'cannon', rpm: 1000, dmg: 5.2, mv: 1010, disp: 0.018, range: 780 },
  // .50 AN/M3: M2'nin dakikada 1.200 atışa çıkarılmış hava sürümü (F-84F)
  m3: { name: '12,7 mm AN/M3', caliber: 'heavy', rpm: 1200, dmg: 1.4, mv: 870, disp: 0.016, range: 750 },
  // Vickers K (Vickers G.O.): gözcünün el tüfeği, 100 mermilik tavalar
  vgo: { name: '7,7 mm Vickers K', caliber: 'small', rpm: 1000, dmg: 0.62, mv: 745, disp: 0.021, range: 550 },
  mk108: { name: '30 mm MK 108', caliber: 'cannon', rpm: 650, dmg: 22, mv: 540, disp: 0.02, range: 450 },
  n37: { name: '37 mm N-37', caliber: 'cannon', rpm: 400, dmg: 18, mv: 690, disp: 0.018, range: 800 },
  // Mauser MK 214 A (5 cm Pak 38'den türetildi): dakikada 150 mermi, 920 m/sn, 1,54 kg'lık mermi. Bombardıman kollarına
  // nişancıların menzili dışından ateş için; tek isabet ağır hasar verir, yavaş atışla avcıyı vurmak zordur.
  mk214: { name: '50 mm MK 214 A', caliber: 'cannon', rpm: 150, dmg: 80, mv: 920, disp: 0.012, range: 1300, standoff: true, muzzle: 6.6 },
};

/**
 * Silah grubu: count adet, namlu başına rpg mermi, yerleşim ve (kanatta) gövde ekseninden yanal uzaklık.
 * Simüle mermi başına birkaç gerçek mermi düşer.
 */
function gun(type: keyof typeof GT, count: number, rpg: number, mount: GunMount = 'nose', x = 0): GunSpec {
  const t = GT[type];
  const sync = mount === 'cowl' || mount === 'root';
  const rps = (count * t.rpm * (sync ? SYNC_RATE : 1)) / 60;
  const k = Math.max(1, Math.ceil(rps / (t.caliber === 'cannon' ? 12 : 16)));
  return {
    // İngilizcede ondalık nokta: "7,7 mm" → "7.7 mm" (baştaki "N × " sesler için okunuyor, değişmez)
    name: `${count > 1 ? `${count} × ` : ''}${EN ? t.name.replace(/(\d),(\d)/g, '$1.$2') : t.name} (${MOUNT_NAMES[mount]})`,
    caliber: t.caliber,
    mount,
    x,
    paired: count >= 2 && (mount === 'wing' || mount === 'root'),
    rate: rps / k,
    damage: t.dmg * k,
    muzzleVel: t.mv,
    dispersion: t.disp,
    range: t.range,
    ammo: Math.max(1, Math.round((count * rpg) / k)),
    ...(t.standoff ? { standoff: true } : {}),
    ...(t.muzzle ? { muzzle: t.muzzle } : {}),
    type,
    count,
    rpm: t.rpm * (sync ? SYNC_RATE : 1),
  };
}

function turret(name: string, offset: [number, number, number], yaw: number, yawHalf: number, pitch: [number, number], g: GunSpec, power = false): TurretSpec {
  return { name: turretName(name), offset, yaw, yawHalf, pitchMin: pitch[0], pitchMax: pitch[1], gun: g, power };
}

/** Taret adları İngilizcede (uzun ifadeler önce). */
const turretName = terms([
  ['Burun altı', 'Under-nose'],
  ['Sağ nasel', 'Right nacelle'],
  ['Sol nasel', 'Left nacelle'],
  ['Arka karın', 'Rear ventral'],
  ['Arka nişancı', 'Rear gunner'],
  ['Arka sırt', 'Rear dorsal'],
  ['Karın gondolu', 'Ventral gondola'],
  ['Kokpit arkası', 'Behind cockpit'],
  ['Küre taret', 'Ball turret'],
  ['Sırt taret', 'Top turret'],
  ['Ön karın', 'Front ventral'],
  ['Ön sırt', 'Front dorsal'],
  ['Sağ barbet', 'Right barbette'],
  ['Sol barbet', 'Left barbette'],
  ['Sağ yanak', 'Right cheek'],
  ['Sol yanak', 'Left cheek'],
  ['Sağ bel', 'Right waist'],
  ['Sol bel', 'Left waist'],
  ['Sağ yan', 'Right side'],
  ['Sol yan', 'Left side'],
  ['Telsizci', 'Radio operator'],
  ['Burun', 'Nose'],
  ['Karın', 'Ventral'],
  ['Kuyruk', 'Tail'],
  ['Sırt', 'Dorsal'],
  ['Çene', 'Chin'],
  ['geriye', 'rearward'],
  ['uzaktan', 'remote'],
  ['dörtlü', 'quad'],
  ['çift', 'twin'],
]);

/** Ülke adı (ekranda). Veride Türkçe ad anahtar olarak kalır (mühimmat ailesi, işaretler). */
export const originName = (o: string): string => (EN ? ORIGIN_EN[o] ?? o : o);

const STD: LegacyLoadout = { id: 'std', name: 'Standart', drag: 0 };
const tank = (kg: number, req = 'drop_tanks', name = 'Atılabilir yakıt tankı', id = 'tank'): LegacyLoadout => ({
  id, name: `${name} (+${Math.round(kg)} kg yakıt)`, tankKg: kg, drag: 0.07, mass: kg * 0.12, requires: req,
});
const bombs = (id: string, name: string, def: BombDef, count: number, drag: number, requires?: string): LegacyLoadout => ({
  id, name, bombs: { def, count }, drag, requires,
});

// ---------------------------------------------------------------- uçaklar

interface AircraftDef {
  id: string;
  name: string;
  abbr: string;
  origin: string;
  year: number;
  generation: GenerationId;
  role: Role;
  model: string;
  description: string;
  hp: number;
  armor: number;
  crew: number;
  engine: EngineSpec;
  massEmpty: number;
  fuelKg: number;
  wingArea: number;
  span: number;
  clMax: number;
  oswald?: number;
  mcrit: number;
  /** Sürükleme ıraksama Mach'ı (yoksa mcrit + 0,1, Lock kuralının ΔCd ≈ 0,002 noktası). */
  mdd?: number;
  cdWave?: number;
  machTuck?: number;
  vneKmh: number;
  nMax: number;
  /** [tepe °/sn, tepe hızı km/sa (gösterge), sönme payı km/sa]. */
  roll: [number, number, number];
  gOnset?: number;
  rearView?: number;
  diveBrakes?: boolean;
  airBrake?: number;
  airDuty?: boolean;
  strikeDuty?: boolean;
  radarSight?: boolean;
  radar?: keyof typeof RADARS;
  decoys?: keyof typeof DECOYS;
  flapCl?: number;
  flapDrag?: number;
  takeoffCl?: number;
  tactic: Tactic;
  visualRange?: number;
  tailDragger: boolean;
  guns: GunSpec[];
  turrets?: TurretSpec[];
  loadouts: LegacyLoadout[];
  dive?: DiveProfile;
  buildTime: number;
  cruiseAlt: number;
  /**
   * Belgelenen sıfır kaldırma sürüklemesi (Loftin, NASA SP-468). Yalnız düz uçuşta ses hızını aşan uçakta verilir: Cd0 tabloda kalır,
   * azami hız (art yakıcıyla) dalga sürüklemesinin tepesiyle (cdWave) tutturulur; dalış sınırı da ses üstüne çıkar.
   */
  cd0?: number;
  /** Kalibrasyon: bilinen azami hız ve irtifası. */
  vmaxKmh: number;
  vmaxAlt: number;
  playable?: boolean;
  /** Aynı motorlu temel sürüm: kendi belgelenmiş tavanı olmayan türevde irtifa düşüşü üssü onun CEILINGS satırından. */
  lapseOf?: string;
  /** Dış yük ailesi kökeninden başkaysa (Doğu Almanya'nın MiG-15'i Sovyet bombası ve tankı taşır). */
  family?: Family;
}

const inline =(name: string, kw: number, critAlt: number, o: Partial<EngineSpec> = {}): EngineSpec => ({
  name, kind: 'inline', count: 1, kw, critAlt, wep: 1, propEff: 0.81, spool: 0.6, tsfc: 0, ...o,
});
const radial = (name: string, kw: number, critAlt: number, o: Partial<EngineSpec> = {}): EngineSpec => ({
  name, kind: 'radial', count: 1, kw, critAlt, wep: 1, propEff: 0.8, spool: 0.6, tsfc: 0, ...o,
});
const jet = (name: string, kn: number, o: Partial<EngineSpec> = {}): EngineSpec => ({
  name, kind: 'jet', count: 1, kn, critAlt: 11000, wep: 1, propEff: 0, spool: 6, tsfc: 0.12, ...o,
});

// Başarım ayarı: azami hız (vmaxKmh) Cd0 ile birebir tutturulur. massEmpty pilot, cephane ve yağ dahildir (normal kalkış
// ağırlığı − iç yakıt; belgelerdeki "boş ağırlık" değil). Avcılarda pervane verimi (propEff) deniz seviyesi
// tırmanışına, clMax sürekli dönüş süresine göre ayarlandı (savaş dönemi değerleri; clMax 1,2–1,6, verim 0,7–0,9
// aralığında tutuldu). Alçak hızda itki sınırı aero.ts PROP_V1.
const DEFS: AircraftDef[] = [
  // ============================================================ Avcı — dönüş (hafif)
  {
    id: 'hurricane1', name: 'Hawker Hurricane Mk I', abbr: 'Hurricane I', origin: 'Birleşik Krallık', year: 1937,
    generation: 'P1', role: 'fighter', model: 'hurricane',
    description: 'Kalın kanatlı, sağlam ve dönüşte iyi ilk modern İngiliz avcısı. Sekiz makineli tüfekle uzun seriler atar; hızı Bf 109’un gerisinde kalır.',
    hp: 125, armor: 0.1, crew: 1, engine: inline('Rolls-Royce Merlin III', 768, 4950, { propEff: 0.92, sl: 0.86, floatCarb: 1 }),
    massEmpty: 2670, fuelKg: 320, wingArea: 23.9, span: 12.19, clMax: 1.5, oswald: 0.82, mcrit: 0.68, vneKmh: 630, nMax: 7,
    roll: [80, 320, 420], tactic: 'turn', tailDragger: true,
    guns: [gun('mg77', 8, 334, 'wing', 2.2)], loadouts: [STD, tank(160)],
    buildTime: 90, cruiseAlt: 4500, vmaxKmh: 520, vmaxAlt: 5300,
  },
  {
    // Sea Hurricane Mk IC (historyofwar.org; Hawker Hurricane variants, wikipedia): Hurricane I gövdesine IIC'nin dört toplu
    // kanadı, A çerçeveli kanca, katapult makaraları, deniz telsizi. Normal kalkış 7.605 lb (3.450 kg). Azami hız kaynaklarda
    // çelişiyor (IC için 276 mph / 17.400 ft; aynı kaynakta IB 317 mph / 15.000 ft): top kanadı Hurricane IIB → IIC'de ~3 mph
    // aldığı için IB'nin ~10 mph altı alındı. Tavan ve irtifa düşüşü Hurricane I'inki (aynı Merlin III).
    id: 'seahurricane1c', name: 'Hawker Sea Hurricane Mk IC', abbr: 'Sea Hurricane IC', origin: 'Birleşik Krallık', year: 1942,
    generation: 'P2', role: 'fighter', model: 'seahurricane',
    description: 'Hurricane I gövdesine dört 20 mm toplu kanat, iniş kancası ve katapult makaraları: konvoyları koruyan deniz avcısı. Topları çok vurur, ama ağırlaşan uçak yavaş tırmanır ve Bf 109’un gerisinde kalır.',
    hp: 125, armor: 0.1, crew: 1, engine: inline('Rolls-Royce Merlin III', 768, 4950, { propEff: 0.92, sl: 0.86, floatCarb: 1 }),
    massEmpty: 3130, fuelKg: 320, wingArea: 23.9, span: 12.19, clMax: 1.5, oswald: 0.82, mcrit: 0.68, vneKmh: 630, nMax: 7,
    roll: [76, 320, 410], tactic: 'turn', tailDragger: true,
    guns: [gun('hisp', 4, 91, 'wing', 2.3)], loadouts: [STD],
    buildTime: 100, cruiseAlt: 4500, vmaxKmh: 500, vmaxAlt: 4600, lapseOf: 'hurricane1',
  },
  {
    id: 'spitfire1', name: 'Supermarine Spitfire Mk I', abbr: 'Spitfire I', origin: 'Birleşik Krallık', year: 1938,
    generation: 'P1', role: 'fighter', model: 'spitfire',
    description: 'Eliptik kanadıyla çok iyi dönen, hafif ve zarif avcı. Alçak hızda kanatçıkları hafif, yüksek hızda ağırlaşır. Sekiz makineli tüfek.',
    hp: 115, armor: 0.05, crew: 1, engine: inline('Rolls-Royce Merlin III', 768, 4950, { propEff: 0.87, sl: 0.86, floatCarb: 1 }),
    massEmpty: 2410, fuelKg: 278, wingArea: 22.48, span: 11.23, clMax: 1.48, oswald: 0.7, mcrit: 0.8, vneKmh: 760, nMax: 7,
    roll: [95, 320, 330], tactic: 'turn', tailDragger: true,
    guns: [gun('mg77', 8, 300, 'wing', 2.8)], loadouts: [STD, tank(100, 'drop_tanks', 'Gövde altı tank')],
    buildTime: 110, cruiseAlt: 5000, vmaxKmh: 582, vmaxAlt: 5600,
  },
  {
    id: 'spitfire5', name: 'Supermarine Spitfire Mk Vb', abbr: 'Spitfire Vb', origin: 'Birleşik Krallık', year: 1941,
    generation: 'P2', role: 'fighter', model: 'spitfire5',
    description: 'Daha güçlü Merlin 45 ve iki 20 mm Hispano topu. Alçak ve orta irtifada çok iyi; tek kademeli süperşarj yüksekte nefessiz kalır.',
    hp: 125, armor: 0.1, crew: 1, engine: inline('Rolls-Royce Merlin 45', 900, 5800, { propEff: 0.835, sl: 0.98, floatCarb: 0.5 }),
    massEmpty: 2800, fuelKg: 278, wingArea: 22.48, span: 11.23, clMax: 1.46, oswald: 0.74, mcrit: 0.8, vneKmh: 760, nMax: 7,
    roll: [100, 320, 340], tactic: 'turn', tailDragger: true,
    guns: [gun('hisp', 2, 120, 'wing', 1.9), gun('mg77', 4, 350, 'wing', 3.0)], loadouts: [STD, tank(240)],
    buildTime: 120, cruiseAlt: 5000, vmaxKmh: 595, vmaxAlt: 5900,
  },
  {
    id: 'spitfire9', name: 'Supermarine Spitfire Mk IX', abbr: 'Spitfire IX', origin: 'Birleşik Krallık', year: 1942,
    generation: 'P2', role: 'fighter', model: 'spitfire9',
    description: 'İki kademeli süperşarjlı Merlin 66 ve dört palli pervane: her irtifada Fw 190 ile boy ölçüşür. Dönüşte hâlâ çok iyi.',
    hp: 135, armor: 0.12, crew: 1, engine: inline('Rolls-Royce Merlin 66', 1180, 6400, { twoStage: true, wep: 1.1, propEff: 0.774, sl: 1.08 }),
    massEmpty: 3150, fuelKg: 278, wingArea: 22.48, span: 11.23, clMax: 1.47, oswald: 0.71, mcrit: 0.82, vneKmh: 760, nMax: 7,
    roll: [100, 340, 350], tactic: 'turn', tailDragger: true,
    guns: [gun('hisp', 2, 120, 'wing', 1.9), gun('mg127', 2, 250, 'wing', 2.3)],
    loadouts: [STD, tank(240), bombs('fb', 'Avcı-bombardıman: 1 × 500 lb', BOMBS.lb500, 1, 0.05)],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 140, cruiseAlt: 6000, vmaxKmh: 650, vmaxAlt: 6400,
  },
  {
    // Spitfire F Mk XIV (Wikipedia "Supermarine Spitfire (Griffon-powered variants)"; spitfireperformance.com Mk XIV testleri):
    // Griffon 65, 2.050 bg, iki kademeli süperşarj; FS kademesinde 8.990 m'de 710 km/sa (441 mph, 29.500 ft), MS kademesinde
    // 1.676 m'de 629 km/sa (391 mph, 5.500 ft); kalkış 7.923 lb (3.594 kg), yakıt 109,5 galon (~358 kg); tavan 43.500 ft
    // (13.260 m); beş palalı Rotol pervane (3,18 m). F Mk XIV: 2 × 20 mm Hispano (120'şer) ve 4 × .303 (350'şer).
    id: 'spitfire14', name: 'Supermarine Spitfire F Mk XIV', abbr: 'Spitfire XIV', origin: 'Birleşik Krallık', year: 1944,
    generation: 'P2', role: 'fighter', model: 'spitfire14',
    description: 'Spitfire’a Griffon motoru ve beş palalı pervane: 9.000 m’de 710 km/sa, IX’tan çok daha hızlı tırmanır, fazla gücüyle dönüşü de iyidir. V-1 avında en başarılı Spitfire.',
    hp: 140, armor: 0.12, crew: 1, engine: inline('Rolls-Royce Griffon 65', 1320, 8600, { twoStage: true, wep: 1.1, propEff: 0.75, sl: 1.3 }),
    massEmpty: 3236, fuelKg: 358, wingArea: 22.48, span: 11.23, clMax: 1.47, oswald: 0.71, mcrit: 0.82, vneKmh: 760, nMax: 7,
    roll: [100, 340, 350], tactic: 'turn', tailDragger: true,
    guns: [gun('hisp', 2, 120, 'wing', 1.9), gun('mg77', 4, 350, 'wing', 2.75)],
    loadouts: [STD, tank(240), bombs('fb', 'Avcı-bombardıman: 1 × 500 lb', BOMBS.lb500, 1, 0.05)],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 150, cruiseAlt: 7000, vmaxKmh: 710, vmaxAlt: 9000,
  },
  {
    id: 'meteor3', name: 'Gloster Meteor F.3', abbr: 'Meteor F.3', origin: 'Birleşik Krallık', year: 1945,
    generation: 'J1', role: 'fighter', model: 'meteor',
    description: 'İlk İngiliz jet avcısı. Düz kanat, iki santrifüj turbojet. Pervanelilerden çok hızlı ama yavaşta hantal; gazı yavaş açılır.',
    hp: 160, armor: 0.1, crew: 1, engine: jet('2 × Rolls-Royce Derwent I', 8.9, { count: 2, spool: 7, tsfc: 0.12 }),
    massEmpty: 4950, fuelKg: 1180, wingArea: 34.7, span: 13.11, clMax: 1.35, mcrit: 0.72, cdWave: 0.1, machTuck: 0.5, vneKmh: 830, nMax: 7,
    roll: [80, 400, 450], tactic: 'energy', tailDragger: false, rearView: 0.45,
    guns: [gun('hisp', 4, 195, 'nose')], loadouts: [STD, tank(360)],
    buildTime: 200, cruiseAlt: 8000, vmaxKmh: 793, vmaxAlt: 9100,
  },
  // Meteor F.8 (Wikipedia, Gloster Meteor): iki Derwent 8, her biri 3.600 lbf (16,0 kN); boş 4.846 kg (massEmpty pilot, cephane ve
  // yağla 5.200); açıklık 11,33 m (F.4'ün kesik kanadı), alan 32,5 m², boy 13,59 m; 10.000 ft'te (3.050 m) 600 mph = 965 km/sa
  // (Mach 0,82), tavan 13.100 m, tırmanış 7.000 ft/dk (35,6 m/s; karın tankıyla, normal kalkış ağırlığında). İç yakıt F.3 gibi
  // 325 galon; karın tankı 175 galon. Yüksekte Mach sınırı (~0,82) hızı tutar: Mdd 0,81, cdWave 0,14 (0,83'te 9 km'de M 0,845'e
  // çıkıyordu). Oswald 0,7 (kesik, kalın kanat ve naseller); belgelenen tavana irtifa düşüşü üssü 1,04 ile oturur. Simde en hızlı
  // olduğu yer deniz seviyesi (965); 3.050 m'de 953 km/sa: belgelenen hız 10.000 ft'te, fark %1,3.
  // Dört 20 mm Hispano Mk V, top başına 195 mermi; RAAF Kore'de RP-3 roketleriyle yere saldırdı.
  {
    id: 'meteor8', name: 'Gloster Meteor F.8', abbr: 'Meteor F.8', origin: 'Birleşik Krallık', year: 1950,
    generation: 'J1', role: 'fighter', model: 'meteor8',
    description: 'Meteor’un son ve en çok yapılan avcı sürümü: uzatılmış gövde, G 42 kuyruğu, damla kanopi ve iki Derwent 8. Alçak ve orta irtifada 965 km/sa, F.3’ten çok daha hızlı tırmanır; yüksekte Mach sınırına takılır. Burnunda dört 20 mm top; RP-3 roketi de taşır.',
    hp: 170, armor: 0.1, crew: 1, engine: jet('2 × Rolls-Royce Derwent 8', 16.0, { count: 2, spool: 6, tsfc: 0.105 }),
    massEmpty: 5200, fuelKg: 1180, wingArea: 32.5, span: 11.33, clMax: 1.35, oswald: 0.7, mcrit: 0.74, mdd: 0.81, cdWave: 0.14, machTuck: 0.5, vneKmh: 965, nMax: 7,
    roll: [100, 450, 560], tactic: 'energy', tailDragger: false, rearView: 0.7,
    guns: [gun('hisp', 4, 195, 'nose')],
    loadouts: [
      STD, tank(360),
      { id: 'rp3', name: '8 × RP-3 roket', rockets: { def: ROCKETS.rp3, count: 8 }, drag: 0.08, requires: 'rockets' },
      bombs('heavy', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08, 'w_heavybomb'),
    ],
    dive: { diveAngle: 40, releaseAlt: 800 },
    buildTime: 220, cruiseAlt: 9000, vmaxKmh: 965, vmaxAlt: 3050,
  },
  // Supermarine Attacker FB.1 (Wikipedia, Supermarine Attacker; historyofwar): Nene 3 (Mk 101) 5.000 lbf (22,2 kN); boş 3.826 kg,
  // yüklü 5.539 kg (massEmpty: yüklü − iç yakıt); açıklık 11,25 m, alan 21,0 m², boy 11,43 m; deniz seviyesinde 590 mph (950 km/sa),
  // 10.000 ft'te 583, 20.000 ft'te 561, 30.000 ft'te 538 mph: her yükseklikte ~M 0,78 (Mach sınırı). Tırmanış 6.350 ft/dk (32,3 m/s),
  // 30.000 ft'e 6,6 dk; tavan 45.000 ft (13.716 m). İç yakıt ~300 galon (varsayım; menzil iç yakıtla 590, karın tankıyla 1.190 mil)
  // ≈ 1.090 kg, karın tankı 250 galon. Dört 20 mm Hispano Mk V (içtekiler 167, dıştakiler 145 mermi); FB: iki 1000 lb bomba ya da
  // sekiz RP-3. Kuyruk tekerlekli tek İngiliz jeti.
  {
    id: 'attacker', name: 'Supermarine Attacker FB.1', abbr: 'Attacker', origin: 'Birleşik Krallık', year: 1952,
    generation: 'J1', role: 'fighter', model: 'attacker',
    description: 'Fleet Air Arm’ın hizmete giren ilk jet avcısı: Spiteful’un laminer kanadı, tek Nene ve kuyruk tekeri. Alçakta 950 km/sa; yüksekte Mach sınırına takılır. Kanatlarında dört 20 mm top; iki 1000 lb bomba ya da sekiz RP-3 roketi taşır.',
    hp: 160, armor: 0.1, crew: 1, engine: jet('Rolls-Royce Nene 3', 22.2, { spool: 6, tsfc: 0.106 }),
    massEmpty: 4450, fuelKg: 1090, wingArea: 21.0, span: 11.25, clMax: 1.3, oswald: 0.78, mcrit: 0.72, mdd: 0.785, cdWave: 0.14, machTuck: 0.5, vneKmh: 960, nMax: 7,
    roll: [90, 430, 520], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('hisp', 4, 156, 'wing', 2.33)],
    loadouts: [
      STD, tank(850),
      { id: 'rp3', name: '8 × RP-3 roket', rockets: { def: ROCKETS.rp3, count: 8 }, drag: 0.08, requires: 'rockets' },
      bombs('heavy', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08, 'w_heavybomb'),
    ],
    dive: { diveAngle: 40, releaseAlt: 800 },
    buildTime: 220, cruiseAlt: 9000, vmaxKmh: 950, vmaxAlt: 0,
  },
  {
    id: 'f86f', name: 'North American F-86F Sabre', abbr: 'F-86F', origin: 'ABD', year: 1952,
    generation: 'J1', role: 'fighter', model: 'sabre',
    description: '35° ok kanatlı transonik avcı. Hidrolik kumandalar yüksek hızda bile çevik yuvarlanma verir; radar telemetreli nişangâh uzaktan isabet sağlar.',
    hp: 175, armor: 0.1, crew: 1, engine: jet('General Electric J47-GE-27', 26.3, { spool: 5, tsfc: 0.1 }),
    massEmpty: 5350, fuelKg: 1310, wingArea: 28.1, span: 11.31, clMax: 1.45, oswald: 0.75, mcrit: 0.9, mdd: 0.9, cdWave: 0.06, machTuck: 0.15, vneKmh: 1150, nMax: 8,
    roll: [180, 480, 900], tactic: 'energy', tailDragger: false, rearView: 0.65, gOnset: 8,
    guns: [gun('mg127', 6, 267, 'nose')], loadouts: [STD, tank(720), bombs('fb', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08)],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 260, cruiseAlt: 10000, vmaxKmh: 1107, vmaxAlt: 0,
  },
  {
    // F-86F-40 (Japon Hava Öz Savunma Kuvvetleri; Wikipedia F-86F-40-NA veri tablosu): J47-GE-27 26,3 kN, açıklık 11,91 m, alan
    // 29,12 m²; deniz seviyesinde 1.106 km/sa, 35.000 ft'te 964; deniz seviyesinde 46 m/sn, 30.000 ft'e 5 dk 12 sn, tavan 15.100 m.
    // Kütle F-86F ile aynı (o da bu tablodan). Yarıklar tutunma hızını düşürür (iniş hızı 6-3 kanatta 233 km/sa üstü, F-40'ta
    // 200): clMax 6-3 kanadın 1,45'inden 1,7 (tutunma ~%10 yavaş). 180'i ABD'den, 300'ü Mitsubishi'de lisansla (1956–61).
    id: 'f86f40', name: 'North American F-86F-40 Sabre “Kyokkō”', abbr: 'F-86F-40', origin: 'Japonya', year: 1955,
    // JASDF Sabre'ları ABD mühimmatı taşıdı (500 ve 1000 lb GP): askılar ABD bombalarını alır
    generation: 'J1', role: 'fighter', model: 'sabre40', family: 'us',
    description: 'Japon Hava Öz Savunma Kuvvetleri’nin Sabre’ı; çoğu Mitsubishi’de lisansla yapıldı. F-40 kanadının uçları uzun, hücum kenarında yarıklar var: en yüksek hızı biraz düşer ama yavaşken ve yüksekte daha sıkı döner, daha yavaş iner. Burunda altı 12,7 mm makineli.',
    hp: 175, armor: 0.1, crew: 1, engine: jet('General Electric J47-GE-27', 26.3, { spool: 5, tsfc: 0.1 }),
    massEmpty: 5350, fuelKg: 1310, wingArea: 29.12, span: 11.91, clMax: 1.7, oswald: 0.75, mcrit: 0.9, mdd: 0.9, cdWave: 0.06, machTuck: 0.15, vneKmh: 1150, nMax: 8,
    roll: [180, 480, 900], tactic: 'energy', tailDragger: false, rearView: 0.65, gOnset: 8,
    guns: [gun('mg127', 6, 267, 'nose')], loadouts: [STD, tank(720), bombs('fb', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08)],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 260, cruiseAlt: 10000, vmaxKmh: 1106, vmaxAlt: 0,
  },
  // ============================================================ Avcı — enerji
  {
    id: 'bf109e', name: 'Messerschmitt Bf 109 E-4', abbr: 'Bf 109 E', origin: 'Almanya', year: 1939,
    generation: 'P1', role: 'fighter', model: 'bf109e',
    description: 'Küçük, hafif kanat uçlu yarıklı (slat) avcı. Tırmanış ve dalışta Hurricane’dan üstün; yüksek hızda kumandası taş gibi ağırlaşır. İki 20 mm MG FF.',
    hp: 110, armor: 0.1, crew: 1, engine: inline('Daimler-Benz DB 601Aa', 750, 4500, { propEff: 0.735, sl: 1.12 }),
    massEmpty: 2330, fuelKg: 290, wingArea: 16.17, span: 9.87, clMax: 1.56, oswald: 0.7, mcrit: 0.75, vneKmh: 750, nMax: 7,
    roll: [100, 300, 280], tactic: 'energy', tailDragger: true,
    guns: [gun('ffm', 2, 60, 'wing', 2.1), gun('mg792', 2, 1000, 'cowl')],
    loadouts: [STD, bombs('fb', 'Jabo: 1 × 250 kg', BOMBS.b250, 1, 0.06)],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 95, cruiseAlt: 5000, vmaxKmh: 565, vmaxAlt: 4500,
  },
  {
    id: 'bf109f', name: 'Messerschmitt Bf 109 F-4', abbr: 'Bf 109 F', origin: 'Almanya', year: 1941,
    generation: 'P2', role: 'fighter', model: 'bf109f',
    description: 'Yuvarlak kanat uçları, temiz gövde, burun topu: 109 ailesinin en dengelisi. Enerji savaşında çok güçlü.',
    hp: 120, armor: 0.12, crew: 1, engine: inline('Daimler-Benz DB 601E', 920, 5200, { propEff: 0.789, sl: 1.08 }),
    massEmpty: 2600, fuelKg: 290, wingArea: 16.05, span: 9.92, clMax: 1.62, oswald: 0.7, mcrit: 0.77, vneKmh: 750, nMax: 7,
    roll: [110, 310, 300], tactic: 'energy', tailDragger: true,
    guns: [gun('mg151', 1, 200, 'hub'), gun('mg792', 2, 500, 'cowl')],
    loadouts: [STD, tank(220), bombs('fb', 'Jabo: 1 × 250 kg', BOMBS.b250, 1, 0.06)],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 115, cruiseAlt: 5500, vmaxKmh: 635, vmaxAlt: 6200,
  },
  {
    id: 'bf109g', name: 'Messerschmitt Bf 109 G-6', abbr: 'Bf 109 G', origin: 'Almanya', year: 1943,
    generation: 'P2', role: 'fighter', model: 'bf109g',
    description: 'Daha ağır, daha güçlü DB 605. MW 50 enjeksiyonuyla kısa süreli acil güç. Top gondolları veya 30 mm burun topu takılabilir.',
    hp: 125, armor: 0.15, crew: 1, engine: inline('Daimler-Benz DB 605A', 1000, 5700, { wep: 1.22, propEff: 0.759, sl: 1.08 }),
    massEmpty: 2860, fuelKg: 290, wingArea: 16.05, span: 9.92, clMax: 1.55, oswald: 0.84, mcrit: 0.77, vneKmh: 750, nMax: 7,
    roll: [105, 320, 300], tactic: 'energy', tailDragger: true,
    guns: [gun('mg151', 1, 200, 'hub'), gun('mg131', 2, 300, 'cowl')],
    loadouts: [
      STD, tank(220),
      { id: 'r6', name: 'Kanat altı top gondolları (2 × 20 mm)', extraGuns: [gun('mg151', 2, 135)], drag: 0.06, mass: 215 },
      { id: 'u4', name: '30 mm MK 108 burun topu', replaceGuns: [gun('mk108', 1, 65, 'hub'), gun('mg131', 2, 300, 'cowl')], drag: 0, requires: 'w_30mm' },
      bombs('fb', 'Jabo: 1 × 250 kg', BOMBS.b250, 1, 0.06),
    ],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 130, cruiseAlt: 6000, vmaxKmh: 630, vmaxAlt: 6600,
  },
  {
    id: 'p51d', name: 'North American P-51D Mustang', abbr: 'P-51D', origin: 'ABD', year: 1944,
    generation: 'P2', role: 'fighter', model: 'p51d',
    description: 'Laminer akış kanadı, iki kademeli Merlin ve büyük iç yakıt: bombardıman uçaklarını hedefe kadar korur. Kabarcık kokpit arka görüşü açar. Yüksekte çok hızlı.',
    hp: 135, armor: 0.12, crew: 1, engine: inline('Packard V-1650-7', 1000, 7600, { twoStage: true, wep: 1.15, propEff: 0.92, sl: 1.11 }),
    massEmpty: 3850, fuelKg: 730, wingArea: 21.83, span: 11.28, clMax: 1.57, oswald: 0.86, mcrit: 0.77, vneKmh: 810, nMax: 7.5,
    roll: [100, 400, 420], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('mg127', 6, 313, 'wing', 2.6)],
    loadouts: [
      STD, tank(430), tank(590, 'f_bigtank', 'Büyük atılabilir tanklar', 'bigtank'),
      bombs('fb', '2 × 500 lb', BOMBS.lb500, 2, 0.08),
      { id: 'rk', name: '6 × HVAR roket', rockets: { def: ROCKETS.hvar, count: 6 }, drag: 0.07, requires: 'rockets' },
    ],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 160, cruiseAlt: 7000, vmaxKmh: 703, vmaxAlt: 7600,
  },
  {
    id: 'me262', name: 'Messerschmitt Me 262 A-1a', abbr: 'Me 262', origin: 'Almanya', year: 1944,
    generation: 'J1', role: 'fighter', model: 'me262',
    description: 'İlk muharip jet avcısı. Dört 30 mm MK 108 ile bombardıman uçaklarını tek geçişte parçalar. Jumo 004 motorlar çok yavaş açılır; yavaşken savunmasızdır.',
    hp: 165, armor: 0.12, crew: 1, engine: jet('2 × Junkers Jumo 004B', 8.8, { count: 2, spool: 10, tsfc: 0.14 }),
    massEmpty: 4500, fuelKg: 1950, wingArea: 21.7, span: 12.65, clMax: 1.3, mcrit: 0.8, cdWave: 0.08, machTuck: 0.45, vneKmh: 950, nMax: 7,
    roll: [80, 450, 420], tactic: 'energy', tailDragger: false, rearView: 0.45,
    guns: [gun('mk108', 4, 90, 'nose')], loadouts: [STD, bombs('fb', 'Sturmvogel: 2 × 250 kg', BOMBS.b250, 2, 0.08)],
    dive: { diveAngle: 35, releaseAlt: 900 },
    buildTime: 220, cruiseAlt: 7000, vmaxKmh: 870, vmaxAlt: 7000,
  },
  {
    id: 'mig15', name: 'Mikoyan-Gurevich MiG-15bis', abbr: 'MiG-15bis', origin: 'Sovyetler Birliği', year: 1950,
    generation: 'J1', role: 'fighter', model: 'mig15',
    description: 'Ok kanatlı, hafif ve tırmanışı çok güçlü önleyici. 37 mm ve iki 23 mm top bombardıman uçaklarına karşı tasarlandı; transonikte kumandası zorlaşır.',
    hp: 170, armor: 0.12, crew: 1, engine: jet('Klimov VK-1', 26.5, { spool: 5, tsfc: 0.11 }),
    massEmpty: 3900, fuelKg: 1170, wingArea: 20.6, span: 10.08, clMax: 1.15, oswald: 0.75, mcrit: 0.86, mdd: 0.87, cdWave: 0.06, machTuck: 0.4, vneKmh: 1050, nMax: 8,
    roll: [140, 450, 420], tactic: 'energy', tailDragger: false, rearView: 0.5, gOnset: 8,
    guns: [gun('n37', 1, 40, 'nose'), gun('nr23', 2, 80, 'nose')], loadouts: [STD, tank(480)],
    buildTime: 250, cruiseAlt: 10000, vmaxKmh: 1060, vmaxAlt: 1000,
  },
  {
    // Doğu Almanya'nın MiG-15bis'i (LSK der NVA): 1 Mart 1956'da kurulan hava kuvvetlerinin altı avcı alayı 1956 sonbaharından
    // MiG-15bis ve çoğunlukla iki kişilik MiG-15UTI ile donatıldı; Sovyetler Birliği'nden 57 MiG-15bis ve 120 MiG-15UTI (en ve de
    // wikipedia). Uçak Sovyet MiG-15bis'iyle aynı (veriler oradan, irtifa düşüşü de: lapseOf); farkı arma: Eylül 1956'dan 1959'a
    // armasız siyah-kırmızı-altın baklava (FOTW; liveries.ts MODEL_NATION). Almanya ağacında, Sovyet bombaları ve tankları (family).
    id: 'mig15ddr', name: 'Mikoyan-Gurevich MiG-15bis (Doğu Almanya)', abbr: 'MiG-15 DDR', origin: 'Almanya', year: 1956,
    generation: 'J1', role: 'fighter', model: 'mig15ddr', family: 'su',
    description: 'Doğu Alman Hava Kuvvetlerinin (LSK) ilk jet avcısı: Sovyetler Birliği’nin verdiği MiG-15bis. Hafif ve tırmanışı çok güçlü; 37 mm ve iki 23 mm top bombardıman uçaklarına karşı tasarlandı, transonikte kumandası zorlaşır. 1956–59 arasının armasız siyah-kırmızı-altın baklavasıyla.',
    hp: 170, armor: 0.12, crew: 1, engine: jet('Klimov VK-1', 26.5, { spool: 5, tsfc: 0.11 }),
    massEmpty: 3900, fuelKg: 1170, wingArea: 20.6, span: 10.08, clMax: 1.15, oswald: 0.75, mcrit: 0.86, mdd: 0.87, cdWave: 0.06, machTuck: 0.4, vneKmh: 1050, nMax: 8,
    roll: [140, 450, 420], tactic: 'energy', tailDragger: false, rearView: 0.5, gOnset: 8,
    guns: [gun('n37', 1, 40, 'nose'), gun('nr23', 2, 80, 'nose')], loadouts: [STD, tank(480)],
    buildTime: 250, cruiseAlt: 10000, vmaxKmh: 1060, vmaxAlt: 1000, lapseOf: 'mig15',
  },
  {
    // Canadair CL-13B Sabre Mk.6 (Wikipedia, Canadair Sabre): boş 4.825 kg, yüklü 6.628 kg, açıklık 11,31 m, uzunluk 11,44 m, alan 28,08 m²;
    // Orenda 14 7.275 lbf (32,4 kN), seyirde ~1,0 lb/(lbf·sa); deniz seviyesinde 1.122 km/sa, tırmanış 61 m/sn, tavan 16.490 m, tutunma
    // yüklü ağırlıkta 96 knot (clMax 1,55 bundan; 6-3 kanada yarıklar geri geldi). Altı .50 M3, AN/APG-30 mesafe radarı, yalnız Mk.6'da iki
    // AIM-9B. 655 yapıldı; Batı Almanya 225 aldı (JG 71, 72 ve 73; 1959'dan). İç yakıt F-86F ile aynı. ABD bombaları ve tankları (family).
    id: 'cl13', name: 'Canadair CL-13B Sabre Mk.6', abbr: 'CL-13 Mk.6', origin: 'Almanya', year: 1959,
    generation: 'J2', role: 'fighter', model: 'cl13', family: 'us',
    description: 'Kanada yapımı Sabre’ların sonuncusu ve en güçlüsü: Orenda 14 motoru F-86F’inkinden yaklaşık dörtte bir daha fazla iter, hücum kenarındaki yarıklar sıkı dönüşte kanadı tutundurur. Altı makineli tüfek; araştırılınca kanat altında iki Sidewinder. Batı Almanya 225 tane aldı.',
    hp: 175, armor: 0.1, crew: 1, engine: jet('Avro Canada Orenda 14', 32.4, { spool: 5, tsfc: 0.1 }),
    massEmpty: 4825, fuelKg: 1310, wingArea: 28.08, span: 11.31, clMax: 1.55, oswald: 0.75, mcrit: 0.9, mdd: 0.9, cdWave: 0.06, machTuck: 0.15, vneKmh: 1150, nMax: 8,
    roll: [180, 480, 900], tactic: 'energy', tailDragger: false, rearView: 0.65, gOnset: 8, airBrake: 0.036, radar: 'apg30',
    guns: [gun('m3', 6, 267, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 270, cruiseAlt: 10000, vmaxKmh: 1122, vmaxAlt: 0,
  },
  {
    // F-104G (Loftin, NASA SP-468; de ve en wikipedia; aerospaceweb): boş 6.350 kg, normal kalkış 9.365, azami 13.170 kg, iç yakıt 897 galon,
    // Mach 2 (11 km'de), ilk tırmanış 244 m/sn, tavan 15.240 m, Cd0 0,0172. J79-GE-11A 10.000 lbf (44,5 kN), art yakıcıyla 15.600 (69,4 kN).
    // A'dan farkı: güçlendirilmiş gövde ve kanat, dövüşte de açılan flaplar, büyük dikey kuyruk, NASARR F15A-41B radarı, beş askı (500–1.000 lb'lik
    // bombalar) ve dört Sidewinder. Almanya'da eğitim 1960, alaylar 1961–62.
    id: 'f104g', name: 'Lockheed F-104G Starfighter', abbr: 'F-104G', origin: 'Almanya', year: 1961,
    generation: 'J2', role: 'fighter', model: 'f104g', family: 'us',
    description: 'Starfighter’ın Almanya için baştan güçlendirilen sürümü: daha sağlam gövde ve kanat, büyük dümen, art yakıcıyla 7 ton iten bir J79. Mach 2’ye çıkar ve çok hızlı tırmanır; altı namlulu 20 mm Vulcan topunun yanında dört Sidewinder ya da bomba taşır. Küçük kanadı yüzünden geniş döner, hızlı iner.',
    hp: 195, armor: 0.1, crew: 1, engine: jet('General Electric J79-GE-11A', 44.5, { abKn: 69.4, spool: 4.5, tsfc: 0.086, inletLoss: 0.09 }),
    massEmpty: 6350, fuelKg: 2645, wingArea: 18.22, span: 6.68, clMax: 0.8, oswald: 0.75, mcrit: 0.92, mdd: 0.95, machTuck: 0.05, vneKmh: 1390, nMax: 7.3,
    roll: [230, 620, 1100], tactic: 'energy', tailDragger: false, rearView: 0.35, gOnset: 8, airBrake: 0.034, radar: 'nasarr', decoys: 'ale40n', flapCl: 1.75, takeoffCl: 1.53,
    guns: [gun('m61', 1, 725, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 340, cruiseAlt: 11000, cd0: 0.0172, vmaxKmh: 2125, vmaxAlt: 10700,
  },
  {
    // G.91 R/3 (Apostolo, Profile Publications 1966, en wikipedia'dan; de.wikipedia; warbirdsresourcegroup.org): boş 3.100 kg, brüt 5.440, azami
    // 5.500 kg; açıklık 8,56 m, boy 10,30 m, alan 16,42 m²; Orpheus 803 22,2 kN; yer düzeyinde 1.075 km/sa, 1.500 m'de 1.086; tavan 13.100 m. Yanda
    // birer 30 mm DEFA 552, 125'er mermi (R/1'in dört makineli tüfeği yerine), kanat altında dört askı, toplam 680 kg. NATO'nun hafif taarruz uçağı
    // yarışmasını kazandı; 344 R/3'ün 270'i Almanya'da yapıldı, Luftwaffe'de 1961'den 1980'lerin başına. Yakıt ~1.600 L (1.250 kg) yaklaşık.
    id: 'g91r3', name: 'Fiat G.91 R/3', abbr: 'G.91 R/3', origin: 'Almanya', year: 1961,
    generation: 'J2', role: 'attacker', model: 'g91', family: 'us',
    description: 'NATO’nun hafif taarruz uçağı yarışmasını kazanan küçük İtalyan jetinin Almanya için yapılan sürümü. Burnunun iki yanında birer 30 mm top, kanat altında dört askı var; küçük, çevik ve bakımı kolay, kısa ve bozuk pistlerden de kalkar. Hafif olduğu için az bomba taşır, ses hızının altında kalır.',
    hp: 150, armor: 0.12, crew: 1, engine: jet('Bristol Siddeley Orpheus 803', 22.2, { spool: 4.5, tsfc: 0.11 }),
    massEmpty: 3330, fuelKg: 1250, wingArea: 16.42, span: 8.56, clMax: 1.2, oswald: 0.75, mcrit: 0.86, mdd: 0.885, cdWave: 0.06, machTuck: 0.2, vneKmh: 1140, nMax: 8,
    roll: [200, 480, 850], tactic: 'energy', tailDragger: false, rearView: 0.45, gOnset: 8, airBrake: 0.04, airDuty: true,
    guns: [gun('defa552', 2, 125, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 230, cruiseAlt: 9500, vmaxKmh: 1086, vmaxAlt: 1500,
  },
  {
    // MiG-19S (Belyakov ve Marmain, Gunston: en wikipedia; de wikipedia; airwar.ru; aerospaceweb): boş 5.172 kg, normal 7.560, azami 8.832 kg; iç
    // yakıt 2.170 L (1.800 kg); 9,0 m açıklık, 12,54 m boy (pitotsuz), 25 m² alan. 2 × RD-9B 25,5 kN, art yakıcıyla 31,8 kN. 10 km'de 1.452 km/sa
    // (Mach 1,35), tavan 17.500 m, yük sınırı 8 G. Üç NR-30: kanat köklerinde 73'er, burnun sağ altında 55 mermi. Kanat altında 2 × 250 kg bomba
    // ya da 2 × 760 L tank. Çoğunda SRD-3M mesafe radarı. Doğu Almanya 1959'da 12 MiG-19S aldı (yanında 12 MiG-19PM), 1968–69'a dek uçurdu.
    id: 'mig19ddr', name: 'Mikoyan-Gurevich MiG-19S (Doğu Almanya)', abbr: 'MiG-19S DDR', origin: 'Almanya', year: 1959,
    generation: 'J2', role: 'fighter', model: 'mig19ddr', family: 'su',
    description: 'Sovyetler Birliği’nin düz uçuşta ses hızını aşan ilk avcısının Doğu Almanya’da uçan sürümü. İki motoru art yakıcıyla onu çok hızlı tırmandırır; 55° geri çekik kanadına rağmen iyi döner. Üç 30 mm topu tek seride ağır hasar verir ama mermisi ve yakıtı azdır, hızlı iner.',
    hp: 185, armor: 0.12, crew: 1, engine: jet('2 × Tumansky RD-9B', 25.5, { count: 2, abKn: 31.8, spool: 5, tsfc: 0.092 }),
    massEmpty: 5760, fuelKg: 1800, wingArea: 25, span: 9, clMax: 1.02, flapCl: 1.56, takeoffCl: 1.1, oswald: 0.72, mcrit: 0.91, mdd: 0.94, machTuck: 0.05, vneKmh: 1260, nMax: 8,
    roll: [190, 560, 1050], tactic: 'energy', tailDragger: false, rearView: 0.5, gOnset: 8, airBrake: 0.036, radar: 'srd3',
    guns: [gun('nr30', 1, 55, 'nose'), gun('nr30', 2, 73, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    // Belgede 1.452 km/sa 10.000 m'de; oyundaki uçağın en hızlı olduğu irtifa tropopoz (11 km), azami hız orada tutturulur
    buildTime: 310, cruiseAlt: 10500, cd0: 0.0148, vmaxKmh: 1452, vmaxAlt: 11000,
  },
  // ============================================================ Japonya'nın ses üstü jetleri (2027-01-02, kullanıcının listesi)
  {
    // F-104J (en wikipedia, F-104 sürümleri listesi; ja wikipedia, F-104): F-104G'nin önleme için ayrılmış sürümü; taarruz donanımı ve bombalama
    // bilgisayarı çıkarıldı, bomba taşıyamaz. 3'ü hazır, 29'u parçalardan, 178'i Mitsubishi'de lisansla 210 uçak; JASDF alayları 1963–66'da kuruldu,
    // 1986'da emekli. Motoru IHI'nın lisansla yaptığı J79-IHI-11A (G'ninkiyle aynı itki), radarı NASARR F15J-31; 20 mm JM61 (725 mermi), dört Sidewinder.
    // J'nin kendi ölçüm tablosu kaynaklarda yok: hız, tavan ve ölçüler F-104G'den; boş ağırlık (13.900 lb) bir maket kataloğundan, yaklaşık.
    // Flare ve chaff atıcısı kaynaklarda yok: eklenmedi
    id: 'f104j', name: 'Lockheed F-104J Starfighter “Eikō”', abbr: 'F-104J', origin: 'Japonya', year: 1963,
    generation: 'J2', role: 'fighter', model: 'f104j', family: 'us',
    description: 'Starfighter’ın Japonya için yalnız önlemeye ayrılan sürümü; çoğu Mitsubishi’de lisansla yapıldı, adı “Eikō” (şan). Art yakıcıyla 7 ton iten motoruyla çok hızlı tırmanır ve Mach 2’ye çıkar; altı namlulu 20 mm topu ve dört Sidewinder’ı vardır. Bomba taşımaz. Küçük kanadı yüzünden geniş döner, hızlı iner.',
    hp: 195, armor: 0.1, crew: 1, engine: jet('IHI J79-IHI-11A', 44.5, { abKn: 69.4, spool: 4.5, tsfc: 0.086, inletLoss: 0.09 }),
    massEmpty: 6300, fuelKg: 2645, wingArea: 18.22, span: 6.68, clMax: 0.8, oswald: 0.75, mcrit: 0.92, mdd: 0.95, machTuck: 0.05, vneKmh: 1390, nMax: 7.3,
    roll: [230, 620, 1100], tactic: 'energy', tailDragger: false, rearView: 0.35, gOnset: 8, airBrake: 0.034, radar: 'nasarrj', flapCl: 1.75, takeoffCl: 1.53,
    guns: [gun('m61', 1, 725, 'nose')], loadouts: [STD],
    buildTime: 330, cruiseAlt: 11000, cd0: 0.0172, vmaxKmh: 2125, vmaxAlt: 10700,
  },
  {
    // T-2 (en ve ja wikipedia): Japonya'nın ilk ses üstü uçağı; iki koltuklu ileri eğitim uçağı. 96 uçağın 62'si silahlı son sürüm (T-2(K)):
    // 20 mm JM61A1, J/AWG-11 radarı, kanat uçlarında iki Sidewinder, karında ve kanat altında üç askı; burada o sürüm. İlk uçuş 20 Temmuz 1971,
    // 1975'te hizmette, 2006'da emekli. Boş 6.197 kg, iç yakıt 3.823 L, Mach 1,6 (11.000 m), ilk tırmanış 178 m/sn, tavan 15.240 m, flaplı tutunma
    // hızı 231,5 km/sa. Topun mermi sayısını kaynak vermiyor: aynı gövdedeki F-1'inki (750). Flare ve chaff atıcısı yok
    id: 't2', name: 'Mitsubishi T-2', abbr: 'T-2', origin: 'Japonya', year: 1975,
    generation: 'J2', role: 'fighter', model: 't2', family: 'us',
    description: 'Japonya’nın kendi yaptığı ilk ses üstü uçak: iki koltuklu, çift motorlu ileri eğitim jeti, silahlı sürümüyle hafif avcı. Burnunun solunda altı namlulu 20 mm top, kanat uçlarında birer Sidewinder taşır. Art yakıcıyla Mach 1,6’ya çıkar; çevik ve dengelidir ama küçük kanadı yüzünden hızlı iner.',
    hp: 190, armor: 0.1, crew: 2, engine: jet('2 × IHI TF40-IHI-801A', 22.75, { count: 2, abKn: 32.49, spool: 4.5, tsfc: 0.077, inletLoss: 0.07 }),
    massEmpty: 6197, fuelKg: 3050, wingArea: 21.17, span: 7.88, clMax: 0.95, flapCl: 1.5, oswald: 0.72, mcrit: 0.91, mdd: 0.94, machTuck: 0.06, vneKmh: 1300, nMax: 7.3,
    roll: [200, 600, 1050], tactic: 'energy', tailDragger: false, rearView: 0.4, gOnset: 8, airBrake: 0.034, radar: 'jawg11',
    guns: [gun('m61', 1, 750, 'nose')], loadouts: [STD],
    buildTime: 290, cruiseAlt: 11000, cd0: 0.0195, vmaxKmh: 1700, vmaxAlt: 11000,
  },
  {
    // F-1 (en ve ja wikipedia, FAS): T-2'nin tek koltuklu taarruz sürümü; arka kokpitin yeri aviyonikle dolu. Boş 6.358 kg, en çok 13.674 kg, yakıt
    // 3.891 L, yük 2.720 kg: 5 × 750 lb ya da 12 × 500 lb bomba, dört J/LAU-3 roket gondolu, üç 833 L tank; yedi askı (ortada, kanat altlarında
    // ikişer, uçlarda birer). JM61A1 750 mermi, AIM-9B/E. İlk uçuş 3 Haziran 1975, 1977–78'de hizmette, 2006'da emekli; 77 uçak. Gemisavar füzesi
    // oyunda yok. Flare ve chaff atıcısı kaynaklarda yok: eklenmedi
    id: 'f1', name: 'Mitsubishi F-1', abbr: 'F-1', origin: 'Japonya', year: 1977,
    generation: 'J2', role: 'attacker', model: 'f1', family: 'us',
    description: 'T-2’den türeyen tek koltuklu taarruz jeti; Japonya’nın kendi yaptığı ilk ses üstü savaş uçağı. Kanat altında ve karnında 750 ve 500 librelik bombalar ya da roket gondolları, kanat uçlarında Sidewinder taşır; burnunda 20 mm Vulcan topu vardır. Yüksüzken Mach 1,6’ya çıkar, tam yükte ağırlaşır.',
    hp: 195, armor: 0.12, crew: 1, engine: jet('2 × IHI TF40-IHI-801A', 22.75, { count: 2, abKn: 32.49, spool: 4.5, tsfc: 0.077, inletLoss: 0.07 }),
    massEmpty: 6358, fuelKg: 3054, wingArea: 21.17, span: 7.88, clMax: 0.95, flapCl: 1.5, oswald: 0.72, mcrit: 0.91, mdd: 0.94, machTuck: 0.06, vneKmh: 1300, nMax: 7.3,
    roll: [200, 600, 1050], tactic: 'energy', tailDragger: false, rearView: 0.35, gOnset: 8, airBrake: 0.034, radar: 'jawg12',
    guns: [gun('m61', 1, 750, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 310, cruiseAlt: 10000, cd0: 0.0195, vmaxKmh: 1700, vmaxAlt: 11000,
  },
  // ============================================================ Sovyetler Birliği'nin 1950'ler jetleri (2026-12-30, kullanıcının listesi)
  {
    // Yak-23 (en wikipedia; airwar.ru): boş 1.980, normal 3.384 kg; iç yakıt 910 L; 8,73 m açıklık, 8,13 m boy, 13,5 m² alan. RD-500 (Derwent
    // V'in Sovyet üretimi) 15,6 kN. Deniz seviyesinde 925 km/sa, tırmanış 47 m/sn, tavan 14.800 m. İki NR-23, 90'ar mermi; kanat uçlarında iki
    // 195 L tank ya da kanat altında iki 60 kg bomba. Birliklere 1949'un sonunda girdi, 310 yapıldı.
    id: 'yak23', name: 'Yakovlev Yak-23', abbr: 'Yak-23', origin: 'Sovyetler Birliği', year: 1949,
    generation: 'J1', role: 'fighter', model: 'yak23',
    description: 'Motoru burnunun altında, egzozu kanadın hemen arkasında olan küçücük bir jet avcısı. Yalnız iki ton ağırlığıyla döneminin en hızlı tırmanan uçaklarındandır ve çevik döner. Düz kanadı ses hızına yaklaşınca sarsılır, iki 23 mm topunun mermisi azdır.',
    hp: 135, armor: 0.1, crew: 1, engine: jet('Klimov RD-500', 15.6, { spool: 5.5, tsfc: 0.108 }),
    massEmpty: 1980, fuelKg: 750, wingArea: 13.5, span: 8.73, clMax: 1.3, oswald: 0.78, mcrit: 0.7, mdd: 0.75, cdWave: 0.09, machTuck: 0.4, vneKmh: 960, nMax: 8,
    roll: [150, 450, 650], tactic: 'energy', tailDragger: false, rearView: 0.6, gOnset: 8, airBrake: 0.02,
    guns: [gun('nr23', 2, 90, 'nose')], loadouts: [STD],
    buildTime: 190, cruiseAlt: 9000, vmaxKmh: 925, vmaxAlt: 0,
  },
  {
    // MiG-17F (en wikipedia; airwar.ru): boş 3.919, normal 5.340, azami 6.069 kg; iç yakıt ~1.170 kg; 9,63 m açıklık, 11,26 m boy, 22,6 m² alan,
    // içte 45°, dışta 42° geri çekik kanat. VK-1F 26,5 kN, art yakıcıyla 33,8 kN. 3.000 m'de 1.145, deniz seviyesinde 1.100 km/sa; tavan 16.600 m;
    // tırmanış 65 m/sn; 8 G. Bir N-37 (40 mermi) ve iki NR-23 (80'er). Kanat altında iki 400 L tank ya da iki 250 kg bomba. 1953 başında üretimde.
    id: 'mig17', name: 'Mikoyan-Gurevich MiG-17F', abbr: 'MiG-17F', origin: 'Sovyetler Birliği', year: 1953,
    generation: 'J2', role: 'fighter', model: 'mig17',
    description: 'MiG-15’in daha geri çekik ve ince kanatla yeniden çizilmiş ardılı: ses hızının hemen altında MiG-15 gibi savrulmaz, daha sıkı döner. F sürümünün motoruna Sovyetler’in ilk seri art yakıcısı eklendi; onunla çok hızlı tırmanır. Üç topu ağır vurur ama yavaş atar.',
    hp: 172, armor: 0.12, crew: 1, engine: jet('Klimov VK-1F', 26.5, { abKn: 33.8, spool: 5, tsfc: 0.11 }),
    massEmpty: 3919, fuelKg: 1170, wingArea: 22.6, span: 9.63, clMax: 1.17, oswald: 0.75, mcrit: 0.9, mdd: 0.95, cdWave: 0.05, machTuck: 0.2, vneKmh: 1160, nMax: 8,
    roll: [150, 480, 560], tactic: 'energy', tailDragger: false, rearView: 0.5, gOnset: 8, airBrake: 0.034,
    guns: [gun('n37', 1, 40, 'nose'), gun('nr23', 2, 80, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 265, cruiseAlt: 10500, vmaxKmh: 1145, vmaxAlt: 3000,
  },
  {
    // MiG-19PT (en wikipedia; War Thunder wiki; airwar.ru MiG-19P): tek bir MiG-19P'nin R-3S (K-13) füzesi taşıyacak biçimde değiştirilmiş deneme
    // uçağı; seriye girmedi. MiG-19P: 13,02 m boy, 9,0 m açıklık, 25 m² alan, boş 5.673 kg (füze rayları ve donanımıyla ~5.850 kg), iç yakıt
    // 1.800 kg. 2 × RD-9B 25,5 kN, art yakıcıyla 31,8 kN. 1.432 km/sa, tavan 17.250 m, 8 G. Burun topu yok: kanat köklerinde iki NR-30, toplam 140
    // mermi. RP-5 Izumrud radarı. Yıl R-3S'inki (yaklaşık).
    id: 'mig19pt', name: 'Mikoyan-Gurevich MiG-19PT', abbr: 'MiG-19PT', origin: 'Sovyetler Birliği', year: 1960,
    generation: 'J2', role: 'fighter', model: 'mig19pt',
    description: 'Radarlı MiG-19P’nin ısı güdümlü R-3S füzesi taşıyacak biçimde değiştirilmiş deneme uçağı; gerçekte yalnız bir tane yapıldı. Burnundaki radar için burun topundan vazgeçildi, kanat köklerindeki iki 30 mm top kaldı. İki motoru art yakıcıyla onu çok hızlı tırmandırır; yakıtı azdır, hızlı iner.',
    hp: 185, armor: 0.12, crew: 1, engine: jet('2 × Tumansky RD-9B', 25.5, { count: 2, abKn: 31.8, spool: 5, tsfc: 0.092 }),
    massEmpty: 5850, fuelKg: 1800, wingArea: 25, span: 9, clMax: 1.02, flapCl: 1.56, takeoffCl: 1.1, oswald: 0.72, mcrit: 0.91, mdd: 0.94, machTuck: 0.05, vneKmh: 1260, nMax: 8,
    roll: [190, 560, 1050], tactic: 'energy', tailDragger: false, rearView: 0.5, gOnset: 8, airBrake: 0.036, radar: 'izumrud',
    guns: [gun('nr30', 2, 70, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    // Belgede azami hız 10.000 m'de; oyundaki uçağın en hızlı olduğu irtifa tropopoz (11 km), azami hız orada tutturulur
    buildTime: 315, cruiseAlt: 10500, cd0: 0.0151, vmaxKmh: 1432, vmaxAlt: 11000,
  },
  // ============================================================ Ağır avcı / avcı-bombardıman
  {
    id: 'bf110c', name: 'Messerschmitt Bf 110 C-4', abbr: 'Bf 110 C', origin: 'Almanya', year: 1939,
    generation: 'P1', role: 'fighter', model: 'bf110',
    description: 'Çift motorlu “Zerstörer”. Burnunda güçlü topçu, arkada nişancı. Tek motorlu avcılarla dönüşe girerse kaybeder; dal-vur ve bombardıman avında etkili.',
    hp: 240, armor: 0.15, crew: 2, engine: inline('2 × Daimler-Benz DB 601A', 750, 4500, { count: 2, propEff: 0.7, sl: 1.12 }),
    massEmpty: 5830, fuelKg: 920, wingArea: 38.4, span: 16.27, clMax: 1.32, oswald: 0.7, mcrit: 0.63, vneKmh: 700, nMax: 6,
    roll: [55, 320, 350], tactic: 'energy', tailDragger: true, gOnset: 4,
    guns: [gun('ffm', 2, 180, 'nose'), gun('mg792', 4, 1000, 'nose')],
    turrets: [turret('Arka nişancı', [0, 0.55, -0.7], 180, 55, [-10, 55], gun('mg15', 1, 750))],
    loadouts: [STD, bombs('fb', 'Jabo: 2 × 250 kg', BOMBS.b250, 2, 0.07), tank(430)],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 170, cruiseAlt: 5000, vmaxKmh: 545, vmaxAlt: 6000,
  },
  {
    // Westland Whirlwind Mk I (Wikipedia "Westland Whirlwind (fighter)", veriler "Westland's Double Trouble"; Rolls-Royce
    // Peregrine): iki Peregrine I, 100 oktanla 3.000 m'de 885 bg (660 kW), kalkışta 765 bg; açıklık 13,72 m, boy 9,83 m,
    // alan 23,2 m² (250 ft²); boş 3.769, brüt 4.697, azami 5.191 kg; 4.600 m'de 580 km/sa (360 mph); 4.600 m'ye 5 dk 54 sn,
    // 9.100 m'ye 20 dk 30 sn; tavan 9.200 m; flaplı tutunma 153 km/sa. Burunda 4 × 20 mm Hispano, 60'ar mermi; 1942 yazından
    // iki 250 ya da 500 lb bomba ("Whirlibomber"). İç yakıt kaynakta yok: 138 galon (~450 kg) varsayıldı. Kritik irtifa
    // hücum havasıyla 4.400 m (azami hız 4.600 m'de); kalkış gücü oranı 765/885.
    id: 'whirlwind1', name: 'Westland Whirlwind Mk I', abbr: 'Whirlwind', origin: 'Birleşik Krallık', year: 1940,
    generation: 'P1', role: 'fighter', model: 'whirlwind',
    description: 'Westland’in tek kişilik, çift motorlu avcısı: burnundaki dört 20 mm topla döneminin en ağır silahlı avcısı. Alçak ve orta irtifada hızlıdır; ağır ve kanat yükü yüksek olduğu için dönüşte tek motorlu avcıların gerisinde kalır, yükseklerde Peregrine motorlarının gücü düşer. İki 250 ya da 500 lb bomba taşıyabilir.',
    hp: 190, armor: 0.12, crew: 1, engine: inline('2 × Rolls-Royce Peregrine I', 660, 4400, { count: 2, propEff: 0.79, sl: 0.86 }),
    massEmpty: 4250, fuelKg: 450, wingArea: 23.2, span: 13.72, clMax: 1.35, flapCl: 1.33, oswald: 0.8, mcrit: 0.68, vneKmh: 700, nMax: 7,
    roll: [70, 330, 380], tactic: 'energy', tailDragger: true, rearView: 0.7, gOnset: 4.5,
    guns: [gun('hisp', 4, 60, 'nose')],
    loadouts: [STD],
    dive: { diveAngle: 40, releaseAlt: 900 },
    buildTime: 150, cruiseAlt: 4500, vmaxKmh: 580, vmaxAlt: 4600,
  },
  {
    // Bristol Beaufighter Mk VIC (historyofwar "Bristol Beaufighter – variants"; BAE Systems Heritage "Bristol Beaufighter";
    // Wikipedia "Bristol Beaufighter"): iki Bristol Hercules VI (kalkışta ~1.670 bg, çift hızlı kompresör); açıklık 17,63 m,
    // boy 12,60 m, yükseklik 4,83 m, alan 46,73 m² (503 ft²); Mk VI 4.755 m'de 536 km/sa (333 mph / 15.600 ft); 1.830 Mk VI
    // yapıldı. Burnun altında 4 × 20 mm Hispano, kanatlarda 6 × 7,7 mm Browning (sağda dört, solda iki), gözcüde Vickers K;
    // iki 250 lb bomba, 1943'ten sekiz RP-3. Varsayımlar: tavan 8.080 m (Mk VIF değeri), normal kalkış ağırlığı 9.525 kg
    // (21.000 lb), iç yakıt 550 galon (~1.800 kg), kritik irtifa 4.750 m ve deniz seviyesi gücü (kalkış gücü) oranı 1,12,
    // top başına 240 mermi (şeritli besleme).
    id: 'beaufighter6c', name: 'Bristol Beaufighter Mk VIC', abbr: 'Beaufighter', origin: 'Birleşik Krallık', year: 1942,
    generation: 'P2', role: 'fighter', model: 'beaufighter',
    description: 'Bristol’ün çift motorlu ağır avcısı: burnunun altında dört 20 mm top, kanatlarında altı makineli tüfek, arkada gözcünün el tüfeği. Sağlam ve uzun menzillidir; ağır olduğu için dönüşte yavaştır, alçakta hızlıdır. Kıyı Komutanlığında ve Akdeniz’de gemi ve kol avına çıktı; iki 250 lb bomba ya da sekiz RP-3 roketi taşır.',
    hp: 280, armor: 0.18, crew: 2, engine: radial('2 × Bristol Hercules VI', 1080, 4750, { count: 2, propEff: 0.75, sl: 1.12 }),
    massEmpty: 7725, fuelKg: 1800, wingArea: 46.73, span: 17.63, clMax: 1.35, flapCl: 1.38, oswald: 0.75, mcrit: 0.62, vneKmh: 640, nMax: 6,
    roll: [55, 310, 340], tactic: 'energy', tailDragger: true, rearView: 0.75, gOnset: 4,
    guns: [gun('hisp', 4, 240, 'nose'), gun('mg77', 6, 1000, 'wing', 4.9)],
    turrets: [turret('Arka nişancı', [0, 1.2, -3.0], 180, 50, [-5, 50], gun('vgo', 1, 300))],
    loadouts: [STD],
    dive: { diveAngle: 30, releaseAlt: 700 },
    buildTime: 190, cruiseAlt: 4000, vmaxKmh: 536, vmaxAlt: 4750,
  },
  {
    // Ki-45 Kai Ko “Toryu” (Tip 2 iki motorlu avcı; Francillon ve Japonca kaynaklar): iki Mitsubishi Ha-102, kalkışta 1.080 bg,
    // 2.800 m'de 1.055, 5.800 m'de 950 bg; açıklık 15,02 m, boy 10,6 m, alan 32,0 m²; boş ~4.000 kg, yüklü 5.276 kg; 7.000 m'de
    // 547 km/sa, 5.000 m'ye 7 dk, tavan 10.000 m (kimi kaynakta 10.730). Burunda iki 12,7 mm Ho-103, karnın sağında 20 mm Ho-3
    // (50 mermi), arkada 7,92 mm Tip 98 el tüfeği; iç kanat altında 2 × 250 kg bomba ya da iki tank. İç yakıt belgede bulunamadı:
    // ~850 kg varsayıldı, kütle yüklü ağırlıktan. Şubat 1942'de kabul edildi, ~1.700 yapıldı.
    id: 'ki45', name: 'Kawasaki Ki-45 Kai Ko “Toryu”', abbr: 'Ki-45', origin: 'Japonya', year: 1942,
    generation: 'P1', role: 'fighter', model: 'ki45',
    description: 'Ordunun çift motorlu ağır avcısı “Toryu” (ejderha öldüren). Burnunda iki 12,7 mm, karnında ağır mermili 20 mm top, arkada bir nişancı. Tek motorlu avcılarla dönüşe girmemeli; bombardıman uçaklarına ve dal-vur saldırısına uygun, kanat altında iki 250 kg bomba taşır.',
    hp: 230, armor: 0.1, crew: 2, engine: radial('2 × Mitsubishi Ha-102', 708, 5800, { count: 2, propEff: 0.7, sl: 1.12 }),
    massEmpty: 4420, fuelKg: 850, wingArea: 32.0, span: 15.02, clMax: 1.35, oswald: 0.75, mcrit: 0.63, vneKmh: 680, nMax: 6,
    roll: [60, 320, 360], tactic: 'energy', tailDragger: true, gOnset: 4,
    guns: [gun('ho103', 2, 200, 'nose'), gun('ho3', 1, 50, 'nose')],
    turrets: [turret('Arka nişancı', [0, 0.95, -2.3], 180, 55, [-10, 55], gun('t98', 1, 450))],
    loadouts: [STD, bombs('fb', '2 × 250 kg', BOMBS.b250, 2, 0.07), tank(300)],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 170, cruiseAlt: 5000, vmaxKmh: 547, vmaxAlt: 7000,
  },
  {
    // Nakajima Kikka (Mikesh, Kikka, Monogram Close-Up 19; Francillon s. 445; ja.wikipedia): iki Ishikawajima Ne-20 (475 kgf,
    // 4,66 kN), boş 2.300 kg, yüklü 3.550 kg, 800 kg bombayla azami 4.312 kg; 10.000 m'de 696 km/sa, tavan 12.000 m, 10.000 m'ye
    // 26 dk (Ne-20'li), bombayla 6.000 m'ye 12 dk. İç yakıt belgede yok: ağırlıklardan (azami − 800 kg bomba − boş − pilot)
    // ~1.100 kg. Gövde altında yarı gömülü tek 500 ya da 800 kg bomba. Uçan ilk örnek silahsızdı; burundaki iki 30 mm Tip 5
    // (namlu başına 50 mermi) planlanan avcı sürümünden. Ne-20 BMW 003'ün Japon kopyası: yavaş açılır.
    id: 'kikka', name: 'Nakajima Kikka', abbr: 'Kikka', origin: 'Japonya', year: 1945,
    generation: 'J1', role: 'fighter', model: 'kikka',
    description: 'Japonya’nın ilk jet uçağı “Kikka” (portakal çiçeği): Me 262’den esinlenen küçük, çift motorlu taarruz uçağı. Gövde altında 500 ya da 800 kg bomba, burunda planlanan avcı sürümünün iki 30 mm topu. Ne-20 motorları zayıf ve yavaş açılır: hızlıdır ama tırmanışı ve ivmesi kıttır.',
    hp: 140, armor: 0.08, crew: 1, engine: jet('2 × Ishikawajima Ne-20', 4.66, { count: 2, spool: 10, tsfc: 0.14 }),
    massEmpty: 2300, fuelKg: 1100, wingArea: 13.2, span: 10.0, clMax: 1.3, mcrit: 0.74, cdWave: 0.08, machTuck: 0.45, vneKmh: 830, nMax: 7,
    roll: [95, 420, 440], tactic: 'energy', tailDragger: false, rearView: 0.45,
    guns: [gun('t5', 2, 50, 'nose')],
    loadouts: [STD, bombs('b500', '1 × 500 kg', BOMBS.b500, 1, 0.04), bombs('jp800', '1 × 800 kg', BOMBS.b800, 1, 0.05, 'w_heavybomb')],
    dive: { diveAngle: 35, releaseAlt: 900 },
    buildTime: 200, cruiseAlt: 6000, vmaxKmh: 696, vmaxAlt: 10000,
  },
  {
    id: 'fw190a5', name: 'Focke-Wulf Fw 190 A-5', abbr: 'Fw 190 A', origin: 'Almanya', year: 1943,
    generation: 'P2', role: 'fighter', model: 'fw190',
    description: 'Radyal motorlu, geniş iniş takımlı, sağlam avcı. Dönemin en iyi yuvarlanma hızı ve dört 20 mm top; yüksek irtifada gücü düşer.',
    hp: 150, armor: 0.2, crew: 1, engine: radial('BMW 801D-2', 1060, 5700, { propEff: 0.722, wep: 1.12, sl: 1.15 }),
    massEmpty: 3720, fuelKg: 380, wingArea: 18.3, span: 10.51, clMax: 1.68, oswald: 0.95, mcrit: 0.75, vneKmh: 850, nMax: 7,
    roll: [160, 400, 480], tactic: 'energy', tailDragger: true, rearView: 0.5,
    guns: [gun('mg151', 2, 250, 'root', 1.1), gun('ffm', 2, 90, 'wing', 2.6), gun('mg792', 2, 900, 'cowl')],
    loadouts: [
      STD, bombs('fb', 'Jabo: 1 × 500 kg', BOMBS.b500, 1, 0.06),
      bombs('fb2', '1 × 250 kg', BOMBS.b250, 1, 0.05), tank(220),
    ],
    dive: { diveAngle: 45, releaseAlt: 800 },
    buildTime: 140, cruiseAlt: 5500, vmaxKmh: 656, vmaxAlt: 6300,
  },
  {
    id: 'p47d', name: 'Republic P-47D Thunderbolt', abbr: 'P-47D', origin: 'ABD', year: 1944,
    generation: 'P2', role: 'fighter', model: 'p47',
    description: 'Dev turbo süperşarjlı radyal motor, sekiz 12,7 mm makineli. Yüksekte çok hızlı, dalışta yakalanamaz, çok dayanıklı; alçakta ağır. Bomba ve roket taşır.',
    hp: 210, armor: 0.25, crew: 1, engine: radial('Pratt & Whitney R-2800-59', 1490, 8500, { twoStage: true, wep: 1.15, propEff: 0.858, sl: 1.0 }),
    massEmpty: 5100, fuelKg: 1010, wingArea: 27.87, span: 12.42, clMax: 1.51, oswald: 0.92, mcrit: 0.7, vneKmh: 800, nMax: 7.5,
    roll: [110, 450, 500], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('mg127', 8, 425, 'wing', 3.0)],
    loadouts: [
      STD, bombs('fb', '2 × 500 lb', BOMBS.lb500, 2, 0.07),
      bombs('heavy', '2 × 1000 lb', BOMBS.lb1000, 2, 0.09, 'w_heavybomb'),
      { id: 'rk', name: '10 × HVAR roket + 2 × 500 lb', rockets: { def: ROCKETS.hvar, count: 10 }, bombs: { def: BOMBS.lb500, count: 2 }, drag: 0.12, requires: 'rockets' },
      tank(420),
    ],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 170, cruiseAlt: 7500, vmaxKmh: 697, vmaxAlt: 9100,
  },
  {
    id: 'f84g', name: 'Republic F-84G Thunderjet', abbr: 'F-84G', origin: 'ABD', year: 1951,
    generation: 'J1', role: 'fighter', model: 'f84',
    description: 'Düz kanatlı jet avcı-bombardıman. Kanat ucu tanklarıyla uzun menzil; bomba ve roketle yer hedeflerine dalar.',
    hp: 185, armor: 0.15, crew: 1, engine: jet('Allison J35-A-29', 25, { spool: 6, tsfc: 0.11 }),
    massEmpty: 6000, fuelKg: 1350, wingArea: 24.2, span: 11.1, clMax: 1.25, mcrit: 0.72, mdd: 0.84, cdWave: 0.09, machTuck: 0.45, vneKmh: 1000, nMax: 7.3,
    roll: [110, 450, 600], tactic: 'energy', tailDragger: false, rearView: 0.6,
    guns: [gun('mg127', 6, 300, 'nose')],
    loadouts: [
      STD, tank(1100, 'j_tiptank', 'Kanat ucu tankları'),
      bombs('fb', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08),
      { id: 'rk', name: '8 × HVAR roket', rockets: { def: ROCKETS.hvar, count: 8 }, drag: 0.08, requires: 'rockets' },
    ],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 240, cruiseAlt: 9000, vmaxKmh: 1000, vmaxAlt: 1200,
  },
  // ============================================================ Taarruz
  {
    id: 'il2', name: 'Ilyushin Il-2 (tek kişilik)', abbr: 'Il-2', origin: 'Sovyetler Birliği', year: 1941,
    generation: 'P2', role: 'attacker', model: 'il2',
    description: '“Uçan tank”: motor ve kokpit tek parça zırhlı küvet içinde. Alçaktan roket, top ve bombayla saldırır; arkası korumasızdır.',
    hp: 250, armor: 0.8, crew: 1, engine: inline('Mikulin AM-38', 1160, 1650, { propEff: 0.813, sl: 1.0 }),
    massEmpty: 4840, fuelKg: 470, wingArea: 38.5, span: 14.6, clMax: 1.4, oswald: 0.8, mcrit: 0.6, vneKmh: 600, nMax: 5.5,
    roll: [50, 300, 330], tactic: 'turn', tailDragger: true, gOnset: 4,
    guns: [gun('shvak', 2, 210, 'wing', 2.4), gun('mg762', 2, 750, 'wing', 2.6)],
    loadouts: [
      { id: 'mix', name: '8 × RS-82 + 4 × 100 kg', rockets: { def: ROCKETS.r82, count: 8 }, bombs: { def: BOMBS.b100, count: 4 }, drag: 0.08, requires: 'rockets' },
      bombs('bombs', '6 × 100 kg', BOMBS.b100, 6, 0.06),
      bombs('heavy', '2 × 250 kg', BOMBS.b250, 2, 0.07),
    ],
    buildTime: 140, cruiseAlt: 1200, vmaxKmh: 426, vmaxAlt: 2500,
  },
  {
    id: 'il2m3', name: 'Ilyushin Il-2M3 (iki kişilik)', abbr: 'Il-2M3', origin: 'Sovyetler Birliği', year: 1943,
    generation: 'P2', role: 'attacker', model: 'il2m3',
    description: 'Arka nişancılı ve ok açılı kanatlı geliştirilmiş Il-2. 23 mm VYa topları, 12,7 mm arka savunma.',
    hp: 270, armor: 0.8, crew: 2, engine: inline('Mikulin AM-38F', 1120, 800, { propEff: 0.807, sl: 1.05 }),
    massEmpty: 5500, fuelKg: 535, wingArea: 38.5, span: 14.6, clMax: 1.4, oswald: 0.8, mcrit: 0.6, vneKmh: 600, nMax: 5.5,
    roll: [48, 300, 330], tactic: 'turn', tailDragger: true, gOnset: 4,
    guns: [gun('vya', 2, 150, 'wing', 2.4), gun('mg762', 2, 750, 'wing', 2.6)],
    turrets: [turret('Arka nişancı', [0, 0.71, -2.69], 180, 60, [-10, 50], gun('ubt', 1, 150))],
    loadouts: [
      { id: 'mix', name: '8 × RS-82 + 4 × 100 kg', rockets: { def: ROCKETS.r82, count: 8 }, bombs: { def: BOMBS.b100, count: 4 }, drag: 0.08, requires: 'rockets' },
      bombs('bombs', '6 × 100 kg', BOMBS.b100, 6, 0.06),
      bombs('heavy', '2 × 250 kg', BOMBS.b250, 2, 0.07),
    ],
    buildTime: 150, cruiseAlt: 1200, vmaxKmh: 410, vmaxAlt: 1500,
  },
  {
    // Hurricane Mk IV ("rasyonel" evrensel kanat; Hawker Hurricane variants, wikipedia; historyofwar.org; warbirdsresourcegroup.org
    // BARC): RAF kayıtlarına göre Merlin XX (bazı kaynaklar Merlin 24/27 der). Motor, radyatör ve kokpit çevresinde 350 lb fazladan
    // zırh, iki .303 nişan tüfeği; kanadın altında iki 40 mm Vickers S, sekiz RP-3, iki 250/500 lb bomba ya da iki tank. Yüksüz
    // azami hız 330 mph (BARC; irtifası yazmıyor, Merlin XX'in FS kademesine göre ~6.100 m alındı); sekiz RP-3 ve zırhla
    // 13.500 ft'te 284 mph (historyofwar). Yüklü ağırlık 8.450 lb (3.832 kg; boşu ve yükü çıkarılınca ~3.150 kg).
    // Merlin XX tek eğriyle: 1.175 hp FS kademesinde (~6.100 m), kalkışta 1.280 hp (sl 1,09).
    id: 'hurricane4', name: 'Hawker Hurricane Mk IV', abbr: 'Hurricane IV', origin: 'Birleşik Krallık', year: 1943,
    generation: 'P2', role: 'attacker', model: 'hurricane4',
    description: 'Son Hurricane: tek tip “evrensel” kanadına iki 40 mm Vickers S tanksavar topu, sekiz RP-3 roketi ya da iki bomba takılır. Motor, radyatör ve kokpit fazladan zırhla korunur; yavaştır, avcı eskortu ister.',
    hp: 135, armor: 0.3, crew: 1, engine: inline('Rolls-Royce Merlin XX', 876, 6100, { propEff: 0.85, sl: 1.09, floatCarb: 0.5 }),
    massEmpty: 3150, fuelKg: 320, wingArea: 23.9, span: 12.19, clMax: 1.48, oswald: 0.8, mcrit: 0.68, vneKmh: 630, nMax: 7,
    roll: [74, 320, 400], tactic: 'turn', tailDragger: true,
    guns: [gun('mg77', 2, 334, 'wing', 2.47)], loadouts: [STD],
    dive: { diveAngle: 35, releaseAlt: 700 },
    buildTime: 110, cruiseAlt: 1500, vmaxKmh: 531, vmaxAlt: 6100,
  },
  {
    id: 'typhoon', name: 'Hawker Typhoon Mk Ib', abbr: 'Typhoon', origin: 'Birleşik Krallık', year: 1943,
    generation: 'P2', role: 'attacker', model: 'typhoon',
    description: 'Napier Sabre motorlu hızlı taarruz uçağı. Sekiz RP-3 roketi ve dört 20 mm topla alçakta çok öldürücü; kalın kanadı yüksek hızda sıkışır.',
    hp: 175, armor: 0.25, crew: 1, engine: inline('Napier Sabre IIA', 1500, 3500, { propEff: 0.7, sl: 1.05 }),
    massEmpty: 4660, fuelKg: 510, wingArea: 25.9, span: 12.67, clMax: 1.48, oswald: 0.79, mcrit: 0.7, vneKmh: 830, nMax: 7,
    roll: [80, 400, 380], tactic: 'energy', tailDragger: true, rearView: 0.5,
    guns: [gun('hisp', 4, 140, 'wing', 2.5)],
    loadouts: [
      { id: 'rp3', name: '8 × RP-3 roket', rockets: { def: ROCKETS.rp3, count: 8 }, drag: 0.08, requires: 'rockets' },
      bombs('bombs', '2 × 500 lb', BOMBS.lb500, 2, 0.06),
      bombs('heavy', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08, 'w_heavybomb'),
    ],
    dive: { diveAngle: 40, releaseAlt: 700 },
    buildTime: 160, cruiseAlt: 1500, vmaxKmh: 660, vmaxAlt: 5500,
  },
  // Tempest Mk V Seri 2 (Wikipedia): Sabre IIB, deniz seviyesinde 2.420 hp (+11 lb, 5 dk); 5.180 m'de (17.000 ft) 700 km/sa,
  // deniz seviyesinde 628; tırmanış 24 m/s, 6.100 m'ye 6 dk (savaş gücüyle); tavan 11.125 m; dört Hispano Mk V, top başına 200
  // mermi; iki 45 galonluk tank ya da 2 × 500 / 1000 lb. Kalkış ağırlığı 5.171 kg, iç yakıt 160 galon ≈ 524 kg (boş ağırlık
  // kalkış eksi yakıt). Kritik irtifa 5.100 m: sim hava girişinin dinamik basıncını (ram) saymaz, en hızlı irtifa belgelenen
  // 5.180 m'ye gelsin diye yükseltildi. propEff deniz seviyesi tırmanışını tutturur (21,6 m/s). Oswald 0,70: AFDU karşılaştırma
  // uçuşlarında dönüşte Spitfire ve Mustang III'ten geri, Fw 190 A'dan çok az, Bf 109 G'den biraz iyiydi; 0,82 ile güçlü motoru
  // onu Spitfire IX'a yakın döndürüyordu (19,1 sn → 20,3 sn; Bf 109 G 20,6).
  {
    id: 'tempest5', name: 'Hawker Tempest Mk V', abbr: 'Tempest V', origin: 'Birleşik Krallık', year: 1944,
    generation: 'P2', role: 'fighter', model: 'tempest',
    description: 'Typhoon’un ince kanatlı ardılı: Sabre motoruyla alçak ve orta irtifada çok hızlı, 5.200 m’de 700 km/sa; dört 20 mm topu var. Tempest’ler 1944 yazında 638 V-1 uçan bombası düşürdü. Ağır ama güçlüdür; dönüşte Fw 190 ve Bf 109’dan biraz iyidir.',
    hp: 175, armor: 0.2, crew: 1, engine: inline('Napier Sabre IIB', 1525, 5100, { propEff: 0.86, sl: 1.18 }),
    massEmpty: 4647, fuelKg: 524, wingArea: 28.06, span: 12.5, clMax: 1.48, oswald: 0.7, mcrit: 0.77, vneKmh: 870, nMax: 7,
    roll: [95, 420, 450], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('hisp', 4, 200, 'wing', 2.71)],
    loadouts: [
      STD, tank(300),
      bombs('bombs', '2 × 500 lb', BOMBS.lb500, 2, 0.06),
      bombs('heavy', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08, 'w_heavybomb'),
    ],
    dive: { diveAngle: 40, releaseAlt: 700 },
    buildTime: 160, cruiseAlt: 4000, vmaxKmh: 700, vmaxAlt: 5180,
  },
  {
    id: 'il10', name: 'Ilyushin Il-10', abbr: 'Il-10', origin: 'Sovyetler Birliği', year: 1944,
    generation: 'P2', role: 'attacker', model: 'il10',
    description: 'Il-2’nin daha temiz, daha hızlı halefi. Zırhlı küvet, katlanır iniş takımı ve güçlü AM-42 motor.',
    hp: 260, armor: 0.75, crew: 2, engine: inline('Mikulin AM-42', 1300, 1600, { propEff: 0.846, sl: 1.02 }),
    massEmpty: 5800, fuelKg: 560, wingArea: 30, span: 13.4, clMax: 1.38, oswald: 0.8, mcrit: 0.64, vneKmh: 700, nMax: 6,
    roll: [70, 350, 350], tactic: 'turn', tailDragger: true, gOnset: 4.5,
    guns: [gun('ns23', 2, 150, 'wing', 2.3), gun('mg762', 2, 750, 'wing', 2.5)],
    turrets: [turret('Arka nişancı', [0, 0.76, -2.4], 180, 60, [-10, 50], gun('ubt', 1, 190))],
    loadouts: [
      { id: 'mix', name: '8 × RS-82 + 4 × 100 kg', rockets: { def: ROCKETS.r82, count: 8 }, bombs: { def: BOMBS.b100, count: 4 }, drag: 0.07, requires: 'rockets' },
      bombs('heavy', '2 × 250 kg', BOMBS.b250, 2, 0.06),
    ],
    buildTime: 160, cruiseAlt: 1200, vmaxKmh: 551, vmaxAlt: 2300,
  },
  {
    // Ki-51 (Tip 99 saldırı uçağı; Francillon): Ha-26-II 950 bg; kanat alanı 24 m², boş 1.873 kg, normal 2.798 kg (200 kg bombayla), en çok
    // 2.920 kg; 3.000 m'de 424 km/sa, 5.000 m'ye 9 dk 55 sn, tavan 8.270 m, menzil 1.060 km. Kanatta iki 7,7 mm Tip 89, arkada 7,7 mm Te-4.
    // Motorun altı ve mürettebat zırh levhalı. Normal bomba yükü 200 kg, en çok 250 kg.
    id: 'ki51', name: 'Mitsubishi Ki-51 “Sonia”', abbr: 'Ki-51', origin: 'Japonya', year: 1940,
    generation: 'P1', role: 'attacker', model: 'ki51',
    description: 'Ordunun iki kişilik saldırı uçağı: sabit tekerlekli, sağlam ve kısa pistten kalkabilen. Alçaktan bomba ve makineli tüfekle saldırır, sığ açıyla dalabilir; yavaştır, avcıya karşı arka nişancısına güvenir.',
    hp: 160, armor: 0.25, crew: 2, engine: radial('Mitsubishi Ha-26-II', 708, 2800, { propEff: 0.7, sl: 0.99 }),
    massEmpty: 2178, fuelKg: 420, wingArea: 24.02, span: 12.1, clMax: 1.45, oswald: 0.8, mcrit: 0.58, vneKmh: 600, nMax: 7,
    roll: [70, 300, 290], tactic: 'turn', tailDragger: true, gOnset: 4.5,
    guns: [gun('t89', 2, 500, 'wing', 2.0)],
    turrets: [turret('Arka nişancı', [0, 0.85, -1.6], 180, 60, [-10, 50], gun('te4', 1, 600))],
    loadouts: [
      bombs('b50x4', '4 × 50 kg', BOMBS.b50, 4, 0.05),
      bombs('b100x2', '2 × 100 kg', BOMBS.b100, 2, 0.05),
      bombs('b250', '1 × 250 kg', BOMBS.b250, 1, 0.05),
    ],
    dive: { diveAngle: 50, releaseAlt: 700 },
    buildTime: 110, cruiseAlt: 1500, vmaxKmh: 424, vmaxAlt: 3000,
  },
  {
    // Ki-102b “Otsu” (Ki-96 gövdesinden iki kişilik saldırı uçağı; Francillon, ja.wikipedia): iki Mitsubishi Ha-112-II, kalkışta 1.500 bg (ja: 1.400),
    // 5.800 m'de 1.250 bg; açıklık 15,57 m, boy 11,45 m, alan 34 m²; boş 4.950 kg, yüklü 7.300 kg; 6.000 m'de 580 km/sa, 5.000 m'ye
    // 6 dk 54 sn, tavan 10.000 m, menzil 2.000 km. Burunda 57 mm Ho-401 (16 mermi), karında iki 20 mm Ho-5 (200'er), arkada 12,7 mm
    // Ho-103 (200). 4 × 50 ya da 2 × 250 kg bomba, ya da iki 200 L tank. İç yakıt belgede yok: ~1.200 kg varsayıldı, kütle yüklü
    // ağırlıktan. İlk uçuş Mart 1944, üretim Temmuz 1944'ten; ~215 Otsu yapıldı, çoğu anayurt savunması için saklandı.
    id: 'ki102', name: 'Kawasaki Ki-102b “Randy”', abbr: 'Ki-102', origin: 'Japonya', year: 1944,
    generation: 'P2', role: 'attacker', model: 'ki102',
    description: 'Ordunun çift motorlu saldırı uçağı. Burnunda tek atışta ağır hasar veren 57 mm top, karnında iki 20 mm top, arkada bir nişancı. Ki-45’ten hızlı ve güçlüdür; alçaktan yer hedeflerine ve bombardıman uçaklarına saldırır, kanat altında iki 250 kg bomba taşır. Tek motorlu avcılarla dönüşe girmemeli.',
    hp: 260, armor: 0.15, crew: 2, engine: radial('2 × Mitsubishi Ha-112-II', 932, 5800, { count: 2, propEff: 0.725, sl: 1.15 }),
    massEmpty: 6100, fuelKg: 1200, wingArea: 34.0, span: 15.57, clMax: 1.35, oswald: 0.75, mcrit: 0.64, vneKmh: 680, nMax: 6,
    roll: [60, 320, 360], tactic: 'energy', tailDragger: true, gOnset: 4,
    guns: [gun('ho401', 1, 16, 'nose'), gun('ho5', 2, 200, 'nose')],
    turrets: [turret('Arka nişancı', [0, 0.65, -2.4], 180, 55, [-10, 55], gun('ho103', 1, 200))],
    loadouts: [
      bombs('b250x2', '2 × 250 kg', BOMBS.b250, 2, 0.07),
      bombs('b50x4', '4 × 50 kg', BOMBS.b50, 4, 0.05),
      tank(290),
    ],
    buildTime: 200, cruiseAlt: 3000, vmaxKmh: 580, vmaxAlt: 6000,
  },
  // ============================================================ Pike bombardıman
  {
    id: 'ju87b', name: 'Junkers Ju 87 B-2 Stuka', abbr: 'Ju 87 B', origin: 'Almanya', year: 1938,
    generation: 'P1', role: 'diveBomber', model: 'ju87b',
    description: 'Ters martı kanat, sabit tekerlek kaportaları ve hava frenleri. Neredeyse dik dalar, isabeti çok yüksektir; yavaş ve avcılara karşı savunmasızdır.',
    hp: 185, armor: 0.15, crew: 2, engine: inline('Junkers Jumo 211Da', 810, 1500, { propEff: 0.706, sl: 1.05 }),
    massEmpty: 3400, fuelKg: 345, wingArea: 31.9, span: 13.8, clMax: 1.45, oswald: 0.8, mcrit: 0.56, vneKmh: 600, nMax: 7,
    roll: [45, 280, 300], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 4,
    guns: [gun('mg792', 2, 500, 'wing', 2.4)],
    turrets: [turret('Arka nişancı', [0, 0.86, -2.86], 180, 60, [-15, 55], gun('mg15', 1, 900))],
    loadouts: [bombs('b500', '1 × 500 kg', BOMBS.b500, 1, 0.05), bombs('b250', '2 × 250 kg', BOMBS.b250, 2, 0.07)],
    dive: { diveAngle: 75, releaseAlt: 650 },
    buildTime: 120, cruiseAlt: 4000, vmaxKmh: 390, vmaxAlt: 4000,
  },
  {
    // D3A1 Model 11 (Tip 99 gemi bombardıman uçağı): Kinsei 43 kalkışta 1.000 bg, 2.800 m'de 990 bg; kanat alanı 34,9 m², boş 2.408 kg,
    // 250 kg bombayla 3.650 kg; 3.000 m'de 389 km/sa, 3.000 m'ye 6 dk 27 sn, tavan 9.300 m. Zırh ve sızdırmaz depo yok; hafif ve
    // çeviktir (bombasını bıraktıktan sonra avcı gibi dövüştüğü oldu). Dalış ~55–65°, pike freniyle hız ~440 km/sa'te tutulur.
    id: 'd3a1', name: 'Aichi D3A1 “Val”', abbr: 'D3A1', origin: 'Japonya', year: 1940,
    generation: 'P1', role: 'diveBomber', model: 'd3a',
    description: 'Eliptik kanatlı, sabit tekerlekli gemi pike bombardıman uçağı. Kanat altındaki frenlerle dik ve isabetli dalar, hafif ve çeviktir; zırhı ve sızdırmaz deposu yoktur.',
    hp: 150, armor: 0.02, crew: 2, engine: radial('Mitsubishi Kinsei 43', 738, 2800, { propEff: 0.8, sl: 1.01 }),
    massEmpty: 2680, fuelKg: 720, wingArea: 34.9, span: 14.37, clMax: 1.45, oswald: 0.82, mcrit: 0.58, vneKmh: 560, nMax: 7,
    roll: [70, 290, 280], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 4.5,
    guns: [gun('t97', 2, 500, 'cowl')],
    turrets: [turret('Arka nişancı', [0, 0.78, -2.25], 180, 60, [-10, 55], gun('t92', 1, 582))],
    loadouts: [bombs('b250', '1 × 250 kg', BOMBS.b250, 1, 0.05), bombs('mix', '1 × 250 kg + 2 × 60 kg', BOMBS.b250, 1, 0.07)],
    dive: { diveAngle: 65, releaseAlt: 600 },
    buildTime: 120, cruiseAlt: 3500, vmaxKmh: 389, vmaxAlt: 3000,
  },
  {
    id: 'sbd3', name: 'Douglas SBD-3 Dauntless', abbr: 'SBD-3', origin: 'ABD', year: 1941,
    generation: 'P2', role: 'diveBomber', model: 'sbd',
    description: 'Delikli pike flaplarıyla kararlı, isabetli dalış. Katlanır iniş takımı Stuka’dan temiz; iki 12,7 mm ve arka çift makineli.',
    hp: 200, armor: 0.15, crew: 2, engine: radial('Wright R-1820-52 Cyclone', 640, 4300, { propEff: 0.82, sl: 1.18 }),
    massEmpty: 3550, fuelKg: 710, wingArea: 30.19, span: 12.66, clMax: 1.45, oswald: 0.8, mcrit: 0.58, vneKmh: 560, nMax: 7.5,
    roll: [60, 320, 330], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 4.5,
    guns: [gun('mg127', 2, 360, 'cowl')],
    turrets: [turret('Arka nişancı (çift)', [0, 1.03, -2.43], 180, 65, [-15, 55], gun('m1919', 2, 1000))],
    loadouts: [bombs('lb1000', '1 × 1000 lb', BOMBS.lb1000, 1, 0.05), bombs('lb500', '2 × 500 lb', BOMBS.lb500, 2, 0.06)],
    dive: { diveAngle: 70, releaseAlt: 700 },
    buildTime: 130, cruiseAlt: 4000, vmaxKmh: 410, vmaxAlt: 4250,
  },
  {
    id: 'ju87d', name: 'Junkers Ju 87 D-5 Stuka', abbr: 'Ju 87 D', origin: 'Almanya', year: 1943,
    generation: 'P2', role: 'diveBomber', model: 'ju87d',
    description: 'Güçlendirilmiş Stuka: 1000 kg bomba, kanatlarda 20 mm top, arkada çift MG 81Z. Daha ağır ama daha zırhlı.',
    hp: 215, armor: 0.25, crew: 2, engine: inline('Junkers Jumo 211J', 880, 4000, { propEff: 0.774, sl: 1.15 }),
    massEmpty: 4400, fuelKg: 520, wingArea: 33.7, span: 15, clMax: 1.45, oswald: 0.8, mcrit: 0.57, vneKmh: 600, nMax: 7,
    roll: [45, 300, 300], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 4,
    guns: [gun('mg151', 2, 180, 'wing', 2.4)],
    turrets: [turret('Arka nişancı (MG 81Z)', [0, 0.86, -2.86], 180, 60, [-15, 55], gun('mg81', 2, 1000))],
    loadouts: [
      bombs('b1000', '1 × 1000 kg', BOMBS.b1000, 1, 0.07, 'w_heavybomb'),
      bombs('b500', '1 × 500 kg', BOMBS.b500, 1, 0.06),
      bombs('b250', '3 × 250 kg', BOMBS.b250, 3, 0.07),
    ],
    dive: { diveAngle: 75, releaseAlt: 650 },
    buildTime: 140, cruiseAlt: 4000, vmaxKmh: 410, vmaxAlt: 4100,
  },
  {
    // D4Y3 Model 33 (Suisei): Kinsei 62 kalkışta 1.560 bg, 5.800 m'de 1.190 bg; kanat alanı 23,6 m², boş 2.501 kg, yüklü ~3.750 kg;
    // 6.050 m'de 575 km/sa, 3.000 m'ye 4 dk 35 sn, tavan 10.500 m. Bomba gövde içindeki bölmede (500 kg). Zırh ve depo koruması yok.
    id: 'd4y3', name: 'Yokosuka D4Y3 Suisei', abbr: 'D4Y3', origin: 'Japonya', year: 1944,
    generation: 'P2', role: 'diveBomber', model: 'd4y',
    description: 'Avcı kadar hızlı gemi pike bombardıman uçağı. 500 kg’lık bombasını gövde içinde taşır, toplanır takımı ve küçük kanadıyla çok temizdir; zırhı ve depo koruması yoktur.',
    hp: 160, armor: 0.05, crew: 2, engine: radial('Mitsubishi Kinsei 62', 887, 5800, { propEff: 0.72, sl: 1.12 }),
    massEmpty: 2800, fuelKg: 700, wingArea: 23.6, span: 11.5, clMax: 1.45, oswald: 0.8, mcrit: 0.66, vneKmh: 740, nMax: 7,
    roll: [75, 320, 320], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 4.5,
    guns: [gun('t97', 2, 400, 'cowl')],
    turrets: [turret('Arka nişancı', [0, 0.7, -3.0], 180, 60, [-10, 55], gun('t2', 1, 300))],
    loadouts: [bombs('b500', '1 × 500 kg', BOMBS.b500, 1, 0), bombs('mix', '1 × 500 kg + 2 × 60 kg', BOMBS.b500, 1, 0.03)],
    dive: { diveAngle: 65, releaseAlt: 650 },
    buildTime: 140, cruiseAlt: 5000, vmaxKmh: 575, vmaxAlt: 6050,
  },
  {
    id: 'sb2c', name: 'Curtiss SB2C-4 Helldiver', abbr: 'SB2C-4', origin: 'ABD', year: 1944,
    generation: 'P2', role: 'diveBomber', model: 'sb2c',
    description: 'Büyük, güçlü ve ağır pike bombardıman uçağı. İç bomba bölmesinde 1000 lb, kanat altında ek bombalar; iki 20 mm top.',
    hp: 240, armor: 0.2, crew: 2, engine: radial('Wright R-2600-20', 1150, 3800, { propEff: 0.788, sl: 1.15 }),
    massEmpty: 5500, fuelKg: 870, wingArea: 39.2, span: 15.17, clMax: 1.5, oswald: 0.8, mcrit: 0.58, vneKmh: 560, nMax: 7,
    roll: [55, 340, 330], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 4,
    guns: [gun('hisp', 2, 400, 'wing', 2.6)],
    turrets: [turret('Arka nişancı (çift)', [0, 1.31, -4.33], 180, 65, [-15, 55], gun('m1919', 2, 1000))],
    loadouts: [
      bombs('mix', '1 × 1000 lb', BOMBS.lb1000, 1, 0.04),
      bombs('heavy', '2 × 1000 lb', BOMBS.lb1000, 2, 0.08, 'w_heavybomb'),
    ],
    dive: { diveAngle: 70, releaseAlt: 700 },
    buildTime: 160, cruiseAlt: 4500, vmaxKmh: 475, vmaxAlt: 5000,
  },
  // ============================================================ Bombardıman
  {
    id: 'he111', name: 'Heinkel He 111 H-3', abbr: 'He 111 H', origin: 'Almanya', year: 1939,
    generation: 'P1', role: 'bomber', model: 'he111',
    description: 'Camlı “sera” burunlu orta bombardıman uçağı. 2 ton bomba; burun, sırt, karın ve yan pencerelerde tek makineliler. Yavaş ve hafif savunmalı.',
    hp: 460, armor: 0.12, crew: 5, engine: inline('2 × Junkers Jumo 211D', 780, 4500, { count: 2, propEff: 0.712, sl: 1.1 }),
    massEmpty: 7900, fuelKg: 2200, wingArea: 87.6, span: 22.6, clMax: 1.4, oswald: 0.8, mcrit: 0.56, vneKmh: 520, nMax: 4,
    roll: [25, 280, 280], tactic: 'turn', tailDragger: true, gOnset: 2.5, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [-0.11, 0.34, 7.8], 0, 45, [-40, 30], gun('mg15', 1, 750)),
      turret('Sırt', [0, 1.45, 1.99], 180, 140, [5, 75], gun('mg15', 1, 900)),
      turret('Karın gondolu', [0, -1.1, -0.82], 180, 50, [-70, -3], gun('mg15', 1, 900)),
      turret('Sol yan', [0.7, 0.2, 0.21], -90, 50, [-30, 30], gun('mg15', 1, 600)),
      turret('Sağ yan', [-0.7, 0.2, 0.21], 90, 50, [-30, 30], gun('mg15', 1, 600)),
    ],
    loadouts: [
      bombs('b250x8', '8 × 250 kg', BOMBS.b250, 8, 0),
      bombs('b50x32', '32 × 50 kg (alan)', BOMBS.b50, 32, 0),
      bombs('b500x4', '4 × 500 kg (dış askı)', BOMBS.b500, 4, 0.08),
    ],
    buildTime: 260, cruiseAlt: 5000, vmaxKmh: 415, vmaxAlt: 5000,
  },
  {
    id: 'ju88a4', name: 'Junkers Ju 88 A-4', abbr: 'Ju 88 A', origin: 'Almanya', year: 1940,
    generation: 'P2', role: 'bomber', model: 'ju88',
    description: 'Hızlı “Schnellbomber”: hava frenleriyle 60° dalış yapabilen çok yönlü orta bombardıman. Pike bombardımanına da gönderilebilir.',
    hp: 420, armor: 0.15, crew: 4, engine: inline('2 × Junkers Jumo 211J', 880, 4000, { count: 2, propEff: 0.772, sl: 1.15 }),
    massEmpty: 9300, fuelKg: 1700, wingArea: 54.7, span: 20.08, clMax: 1.4, oswald: 0.8, mcrit: 0.6, vneKmh: 650, nMax: 5,
    roll: [40, 320, 320], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 3, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [-0.16, 0.78, 6.31], 0, 40, [-35, 25], gun('mg81', 1, 750)),
      turret('Kokpit arkası (çift)', [0, 0.76, 4.04], 180, 50, [5, 60], gun('mg81', 2, 1000)),
      turret('Karın (Bola, çift)', [-0.21, -0.78, 3.53], 180, 40, [-60, -5], gun('mg81', 2, 1000)),
    ],
    loadouts: [
      bombs('b250x4', '4 × 250 kg', BOMBS.b250, 4, 0.05),
      bombs('b500x2', '2 × 500 kg', BOMBS.b500, 2, 0.06),
      bombs('b500x4', '4 × 500 kg', BOMBS.b500, 4, 0.08, 'w_heavybomb'),
    ],
    dive: { diveAngle: 60, releaseAlt: 1000 },
    buildTime: 280, cruiseAlt: 5000, vmaxKmh: 470, vmaxAlt: 5300,
  },
  {
    id: 'b25j', name: 'North American B-25J Mitchell', abbr: 'B-25J', origin: 'ABD', year: 1943,
    generation: 'P2', role: 'bomber', model: 'b25',
    description: 'Çift dikey kuyruklu orta bombardıman. Hidrolik sırt ve kuyruk taretleri, yan makineliler; tamamı 12,7 mm.',
    hp: 520, armor: 0.15, crew: 6, engine: radial('2 × Wright R-2600-92', 1080, 3700, { count: 2, propEff: 0.777, sl: 1.17 }),
    massEmpty: 12600, fuelKg: 1830, wingArea: 56.7, span: 20.6, clMax: 1.5, oswald: 0.8, mcrit: 0.58, vneKmh: 560, nMax: 4.5,
    roll: [30, 300, 300], tactic: 'turn', tailDragger: false, gOnset: 2.5, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [0, -0.014, 8.07], 0, 35, [-35, 25], gun('mg127', 1, 300)),
      turret('Sırt (çift)', [0, 1.36, 3.12], 0, 180, [3, 85], gun('mg127', 2, 400), true),
      turret('Sol yan', [0.72, 0.12, -1.87], -90, 55, [-35, 35], gun('mg127', 1, 200)),
      turret('Sağ yan', [-0.72, 0.12, -1.08], 90, 55, [-35, 35], gun('mg127', 1, 200)),
      turret('Kuyruk (çift)', [0, 0.36, -8.1], 180, 40, [-35, 35], gun('mg127', 2, 400)),
    ],
    loadouts: [bombs('lb500x6', '6 × 500 lb', BOMBS.lb500, 6, 0), bombs('lb1000x3', '3 × 1000 lb', BOMBS.lb1000, 3, 0, 'w_heavybomb')],
    buildTime: 300, cruiseAlt: 4500, vmaxKmh: 438, vmaxAlt: 3900,
  },
  {
    // G4M2 Model 22 (Tip 1 kara taarruz uçağı): 2 × Kasei 21, kalkışta 1.800 bg, 4.800 m'de 1.410 bg; kanat alanı 78,125 m², boş 8.160 kg,
    // yüklü 12.500 kg; 4.600 m'de 437 km/sa, 8.000 m'ye 30 dk 24 sn, tavan 8.950 m, azami menzil ~6.000 km. Büyük kanat depoları
    // korumasızdır (tek isabetle tutuşmasıyla ünlü); zırh yok denecek kadar az.
    id: 'g4m2', name: 'Mitsubishi G4M2 “Betty”', abbr: 'G4M2', origin: 'Japonya', year: 1943,
    generation: 'P2', role: 'bomber', model: 'g4m',
    description: 'Çift motorlu donanma bombardıman uçağı. Sırtta ve kuyrukta 20 mm top, burunda ve yanlarda tüfekler taşır; menzili çok uzundur ama zırhı ve depo koruması yoktur: dayanıksızdır.',
    hp: 420, armor: 0.03, crew: 7, engine: radial('2 × Mitsubishi Kasei 21', 1051, 4800, { count: 2, propEff: 0.68, sl: 1.05 }),
    massEmpty: 9100, fuelKg: 2600, wingArea: 78.125, span: 24.89, clMax: 1.4, oswald: 0.8, mcrit: 0.58, vneKmh: 520, nMax: 4,
    roll: [28, 300, 300], tactic: 'turn', tailDragger: true, gOnset: 2.5, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [0, 0.26, 6.45], 0, 35, [-35, 25], gun('t92', 1, 500)),
      turret('Sırt', [0, 1.75, -2.4], 0, 180, [3, 85], gun('t99', 1, 240), true),
      turret('Sol yan', [0.97, 0.12, -5.15], -90, 55, [-35, 35], gun('t92', 1, 500)),
      turret('Sağ yan', [-0.97, 0.12, -5.15], 90, 55, [-35, 35], gun('t92', 1, 500)),
      turret('Kuyruk', [0, 0.04, -13.2], 180, 40, [-35, 35], gun('t99', 1, 240)),
    ],
    loadouts: [bombs('jp250x4', '4 × 250 kg', BOMBS.b250, 4, 0), bombs('jp800', '1 × 800 kg', BOMBS.b800, 1, 0, 'w_heavybomb')],
    buildTime: 280, cruiseAlt: 4500, vmaxKmh: 437, vmaxAlt: 4600,
  },
  {
    // Ki-67-I Hiryū (Tip 4 ağır bombardıman uçağı; Francillon): iki Mitsubishi Ha-104, kalkışta 1.400 kW (1.900 bg), 2.200 m'de 1.350,
    // 6.100 m'de 1.200 kW; kanat alanı 65,85 m², boş 8.649 kg, yüklü 13.765 kg; 6.090 m'de 537 km/sa, 6.000 m'ye 14 dk 30 sn, tavan
    // 9.470 m. Bölmede 800 kg bomba (torpido oyunda yok). Burunda ve yanlarda 12,7 mm Ho-103, sırt taretinde 20 mm Ho-5, kuyrukta
    // çift 12,7 mm (geç üretim). Sızdırmaz depolar ve zırh; pike saldırısı ve alçaktan kaçış için çevik istenmişti.
    id: 'ki67', name: 'Mitsubishi Ki-67-I Hiryū', abbr: 'Ki-67', origin: 'Japonya', year: 1944,
    generation: 'P2', role: 'bomber', model: 'ki67',
    description: 'Ordunun savaş sonundaki hızlı ağır bombardıman uçağı. Bölmede 800 kg’a kadar bomba taşır; sırt taretinde 20 mm top, burunda, yanlarda ve kuyrukta 12,7 mm makineliler vardır. Zırhı ve sızdırmaz depoları vardır; boyuna göre hızlı ve çeviktir.',
    hp: 520, armor: 0.12, crew: 8, engine: radial('2 × Mitsubishi Ha-104', 1200, 6100, { count: 2, propEff: 0.71, sl: 1.17 }),
    massEmpty: 10465, fuelKg: 2500, wingArea: 65.85, span: 22.5, clMax: 1.45, oswald: 0.8, mcrit: 0.6, vneKmh: 640, nMax: 4.5,
    roll: [34, 300, 300], tactic: 'turn', tailDragger: true, gOnset: 2.8, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [0, -0.06, 5.6], 0, 40, [-40, 25], gun('ho103', 1, 500)),
      turret('Sırt', [0, 1.1, -1.8], 0, 180, [3, 85], gun('ho5', 1, 250), true),
      turret('Sol yan', [0.8, -0.15, -5.6], -90, 55, [-35, 35], gun('ho103', 1, 500)),
      turret('Sağ yan', [-0.8, -0.15, -5.6], 90, 55, [-35, 35], gun('ho103', 1, 500)),
      turret('Kuyruk', [0, 0, -12.6], 180, 40, [-35, 35], gun('ho103', 2, 500), true),
    ],
    loadouts: [
      bombs('jpa100x8', '8 × 100 kg', BOMBS.b100, 8, 0),
      bombs('jpa250x2', '2 × 250 kg', BOMBS.b250, 2, 0),
      bombs('jp800', '1 × 800 kg', BOMBS.b800, 1, 0, 'w_heavybomb'),
    ],
    buildTime: 300, cruiseAlt: 5000, vmaxKmh: 537, vmaxAlt: 6090,
  },
  {
    // B5N2 Model 12 (Tip 97 gemi taarruz uçağı): Sakae 11 kalkışta 1.000 bg, 2.800 m'de 970 bg; kanat alanı 37,7 m², boş 2.279 kg,
    // yüklü 3.800 kg; 3.600 m'de 378 km/sa, 3.000 m'ye 7 dk 40 sn, tavan 8.260 m. Torpido ya da 800 kg bomba; oyunda torpido yok,
    // yatay bombardıman uçağı olarak. Zırh ve depo koruması yok.
    id: 'b5n2', name: 'Nakajima B5N2 “Kate”', abbr: 'B5N2', origin: 'Japonya', year: 1940,
    generation: 'P1', role: 'bomber', model: 'b5n',
    description: 'Üç kişilik tek motorlu gemi taarruz uçağı. Gövde altında 800 kg’a kadar bomba taşır; yavaştır, arkada tek bir tüfekle kendini savunur, zırhı ve depo koruması yoktur.',
    hp: 170, armor: 0.02, crew: 3, engine: radial('Nakajima Sakae 11', 723, 2800, { propEff: 0.8, sl: 1.03 }),
    massEmpty: 2650, fuelKg: 560, wingArea: 37.7, span: 15.52, clMax: 1.5, oswald: 0.8, mcrit: 0.58, vneKmh: 460, nMax: 5.5,
    roll: [45, 260, 260], tactic: 'turn', tailDragger: true, gOnset: 3.5,
    guns: [],
    turrets: [turret('Arka nişancı', [0, 0.86, -2.35], 180, 60, [-10, 50], gun('t92', 1, 582))],
    loadouts: [bombs('jp250x2', '2 × 250 kg', BOMBS.b250, 2, 0.05), bombs('jp800', '1 × 800 kg', BOMBS.b800, 1, 0.06, 'w_heavybomb')],
    buildTime: 150, cruiseAlt: 3000, vmaxKmh: 378, vmaxAlt: 3600,
  },
  {
    // B6N2 Tenzan Model 12 (Francillon): Mitsubishi Kasei 25, kalkışta 1.850 bg (1.380 kW), 2.100 m'de 1.680 bg, 5.500 m'de 1.540 bg;
    // kanat alanı 37,2 m², boş 3.010 kg, yüklü 5.200 kg; 4.900 m'de 482 km/sa, 5.000 m'ye 10 dk 24 sn, tavan 9.040 m. Arkada ve
    // karın tünelinde birer 7,7 mm Tip 92. Torpido ya da 800 kg bomba; oyunda torpido yok, yatay bombardıman uçağı olarak.
    id: 'b6n2', name: 'Nakajima B6N2 Tenzan “Jill”', abbr: 'B6N2', origin: 'Japonya', year: 1943,
    generation: 'P2', role: 'bomber', model: 'b6n',
    description: 'B5N’in yerine gelen üç kişilik gemi taarruz uçağı. Güçlü Kasei motoruyla B5N’den çok daha hızlıdır; 800 kg’a kadar bomba taşır, arkada ve karında birer tüfekle kendini savunur. Zırhı ve depo koruması yok denecek kadar azdır.',
    hp: 190, armor: 0.02, crew: 3, engine: radial('Mitsubishi Kasei 25', 1180, 4800, { propEff: 0.65, sl: 1.09 }),
    massEmpty: 3400, fuelKg: 1000, wingArea: 37.2, span: 14.89, clMax: 1.5, oswald: 0.8, mcrit: 0.6, vneKmh: 560, nMax: 5.5,
    roll: [48, 250, 250], tactic: 'turn', tailDragger: true, gOnset: 3.5,
    guns: [],
    turrets: [
      turret('Arka nişancı', [0, 0.8, -2.55], 180, 60, [-10, 55], gun('t92', 1, 582)),
      turret('Karın', [0, -0.62, -3.3], 180, 35, [-60, -5], gun('t92', 1, 485)),
    ],
    loadouts: [bombs('jp250x2', '2 × 250 kg', BOMBS.b250, 2, 0.05), bombs('jp800', '1 × 800 kg', BOMBS.b800, 1, 0.06, 'w_heavybomb')],
    buildTime: 200, cruiseAlt: 4000, vmaxKmh: 482, vmaxAlt: 4900,
  },
  {
    // Hs 129 B-2: iki Gnome-Rhône 14M-4/-5 (14 silindirli, kalkışta 700 PS / 515 kW; işgal altındaki Fransa'da üretilen motorlar),
    // kanat alanı 29 m², boş 4.020 kg, azami 5.250 kg; 3.830 m'de 407 km/sa, ilk tırmanış ~8 m/sn, tavan 9.000 m. Pilot zırhlı
    // küvette (taban 12 mm, yanlar 6 mm, ön cam 75 mm). Gövdede iki MG 151/20 (125'er mermi) ve iki MG 17 (500'er); R2 kitiyle
    // karında 30 mm MK 101. Gövde altına bir SC 250 ya da dört SC 50, kanat altına iki SC 50.
    id: 'hs129b2', name: 'Henschel Hs 129 B-2', abbr: 'Hs 129', origin: 'Almanya', year: 1942,
    generation: 'P2', role: 'attacker', model: 'hs129',
    description: 'Zırhlı küvette tek pilotlu, çift motorlu saldırı uçağı. Burnunda iki 20 mm top ve iki makineli tüfek; karnına 30 mm top gondolu ya da bomba alır. Kokpiti dar, motorları zayıftır: yavaş tırmanır, avcılardan kaçamaz.',
    hp: 230, armor: 0.5, crew: 1, engine: radial('2 × Gnome-Rhône 14M-4/5', 480, 3800, { count: 2, propEff: 0.75, sl: 1.05 }),
    massEmpty: 4020, fuelKg: 440, wingArea: 29.0, span: 14.2, clMax: 1.4, oswald: 0.75, mcrit: 0.6, vneKmh: 620, nMax: 6,
    roll: [45, 260, 280], tactic: 'turn', tailDragger: true, gOnset: 4,
    guns: [gun('mg151', 2, 125, 'nose'), gun('mg792', 2, 500, 'nose')],
    loadouts: [
      bombs('sc50x6', '6 × SC 50', BOMBS.b50, 6, 0.06),
      bombs('sc250', '1 × SC 250', BOMBS.b250, 1, 0.04),
    ],
    buildTime: 160, cruiseAlt: 1500, vmaxKmh: 407, vmaxAlt: 3830,
  },
  {
    // Me 410 A-1 Hornisse (1943; Me 210'un DB 603'lü, uzatılmış gövdeli ve otomatik hücum kenarı yarıklı ardılı): iki DB 603A
    // (ters V12, kalkışta 1.750 PS; 2.100 m'de 1.850 PS, 5.700 m'de 1.625 PS / 1.195 kW); açıklık 16,35 m, kanat alanı 36,2 m²,
    // boy 12,48 m; boş 7.518 kg, yüklü 9.651 kg; deniz seviyesinde 507, 6.700 m'de 624 km/sa; 6.000 m'ye 10 dk 42 sn, tavan
    // 10.000 m. Burunda iki MG 17 (1.000'er) ve iki MG 151/20 (350'şer); gövdenin iki yanında uzaktan kumandalı FDSL 131/1B
    // barbetlerinde birer MG 131 (500'er; arka kokpitteki nişancı yönetir). 1.000 kg'a kadar bomba: burnun altındaki bölmede,
    // kanat altında dört SC 50. Oyunda boş ağırlığa mürettebat, mermi ve yağ eklendi (7.900 kg); yakıt (yüklü ağırlıktan) ve
    // bölme ile kanat altı arasındaki bomba dağılımı varsayım. Güç eğrisi ve pervane verimi deniz seviyesi hızına ve 6.000 m
    // tırmanışına göre: kritik irtifa ram etkisiyle 6.300 m, deniz seviyesinde aynı güç (kalkış gücü fazlası yok sayıldı).
    id: 'me410a1', name: 'Messerschmitt Me 410 A-1 Hornisse', abbr: 'Me 410', origin: 'Almanya', year: 1943,
    generation: 'P2', role: 'attacker', model: 'me410',
    description: 'İki kişilik hızlı bombardıman ve ağır avcı. Burnunda iki 20 mm top ve iki makineli tüfek, gövdenin iki yanında arka kokpitteki nişancının uzaktan yönettiği 13 mm barbetler vardır. Bölmesinde bir tona kadar bomba taşır; Hs 129’dan çok daha hızlıdır ama tek motorlu avcılarla dönüşe girmemelidir.',
    hp: 290, armor: 0.15, crew: 2, engine: inline('2 × Daimler-Benz DB 603A', 1195, 6300, { count: 2, propEff: 0.67, sl: 1.0 }),
    massEmpty: 7900, fuelKg: 1750, wingArea: 36.2, span: 16.35, clMax: 1.4, oswald: 0.78, mcrit: 0.64, vneKmh: 750, nMax: 6,
    roll: [55, 320, 340], tactic: 'energy', tailDragger: true, gOnset: 4,
    guns: [gun('mg151', 2, 350, 'nose'), gun('mg792', 2, 1000, 'nose')],
    turrets: [
      turret('Sol barbet', [0.62, 0.42, -3.2], 180, 45, [-20, 65], gun('mg131', 1, 500), true),
      turret('Sağ barbet', [-0.62, 0.42, -3.2], 180, 45, [-20, 65], gun('mg131', 1, 500), true),
    ],
    loadouts: [
      bombs('b500x2', '2 × SC 500', BOMBS.b500, 2, 0),
      bombs('b50x12', '12 × SC 50', BOMBS.b50, 12, 0.03),
    ],
    buildTime: 230, cruiseAlt: 4000, vmaxKmh: 624, vmaxAlt: 6700,
  },
  {
    // Hs 123 A-1: BMW 132 Dc (9 silindirli yıldız, kalkışta 880 PS / 647 kW); kanat alanı 24,85 m², açıklık 10,5 m, boy 8,33 m;
    // boş 1.500 kg, yüklü 2.215 kg; 1.200 m'de 341 km/sa, tırmanış ~15 m/sn (oyunda bombasız 12,5: daha yükseği için pervane
    // verimi gerçekçi olmaz), tavan 9.000 m, menzil 860 km. Burunda iki MG 17; alt kanatların altına dört SC 50, gövde altına bir
    // SC 250 (en çok 450 kg). Pike bombardıman uçağı olarak tasarlandı, Polonya ve Fransa'da yakın destekte kullanıldı. Yakıt
    // (~340 l) ve mermi sayısı belgelenmedi, varsayım.
    id: 'hs123a1', name: 'Henschel Hs 123 A-1', abbr: 'Hs 123', origin: 'Almanya', year: 1936,
    generation: 'P1', role: 'attacker', model: 'hs123',
    description: 'Tek kişilik çift kanatlı pike ve saldırı uçağı. Sağlam metal yapısı ve alçakta iyi manevrasıyla cephenin hemen arkasından kalkıp yakın destek verir; alt kanatlarının altında dört SC 50 ya da gövdesinin altında bir SC 250 taşır. Yavaştır, avcılara karşı yalnız iki makineli tüfeği vardır.',
    hp: 170, armor: 0.08, crew: 1, engine: radial('BMW 132 Dc', 620, 1200, { propEff: 0.8, sl: 1.04 }),
    massEmpty: 1700, fuelKg: 250, wingArea: 24.85, span: 10.5, clMax: 1.5, oswald: 0.8, mcrit: 0.55, vneKmh: 580, nMax: 7,
    roll: [70, 290, 280], tactic: 'turn', tailDragger: true, gOnset: 4.5,
    // Ayrık iniş flapı yalnız alt kanadın iç firar kenarında (de.wikipedia "Spreiz-Landeklappen", çizimde taralı şerit), takım
    // sabit: genel flap çarpanı Cd0'ı 0,04'ten 0,12'ye çıkarıyor, uçak düzleştirmede pist başına düşüyordu (16 inişte 6 kaza).
    // Küçük flap Clmax'ı ~%10 artırır, Cd0'a ~0,01 ekler: 16/16 iniş.
    flapCl: 1.1, flapDrag: 1.3,
    guns: [gun('mg792', 2, 500, 'cowl')],
    loadouts: [
      bombs('sc50x4', '4 × SC 50', BOMBS.b50, 4, 0.05),
      bombs('sc250', '1 × SC 250', BOMBS.b250, 1, 0.04),
    ],
    dive: { diveAngle: 60, releaseAlt: 800 },
    buildTime: 90, cruiseAlt: 1500, vmaxKmh: 341, vmaxAlt: 1200,
  },
  {
    // Do 217 E-2 (1941): iki BMW 801 ML (14 silindirli çift sıra yıldız; kalkışta 1.560 PS / 1.147 kW, 4.600 m'de 1.380 PS /
    // 1.015 kW); açıklık 19 m, kanat alanı 57 m², boy (dalış freni kuyruğu olmadan) ~17,3 m; boş 8.850 kg, azami 15.000 kg;
    // azami hız 515 km/sa (irtifası belgelenmedi; E-1/E-2 için yaygın verilen 5.300 m alındı), tavan 7.500 m. Silahlar: burunda
    // sabit 15 mm MG 151/15, elektrikli sırt taretinde 13 mm MG 131, karın basamağında elle 13 mm MG 131, burunda ve yan
    // pencerelerde üç 7,92 mm MG 15. Bomba 4.000 kg'a dek (1.500 kg'ı dışarıda). Oyunda boş ağırlığa mürettebat, mermi ve yağ
    // eklendi (10.000 kg); yakıt (~2.900 l) ve mermi sayıları varsayım.
    id: 'do217e2', name: 'Dornier Do 217 E-2', abbr: 'Do 217 E', origin: 'Almanya', year: 1941,
    generation: 'P2', role: 'bomber', model: 'do217',
    description: 'Çift motorlu, çift dikey kuyruklu ağır bombardıman. Dört kişilik mürettebat camlı burunda bir arada oturur; burun altında sabit 15 mm top, sırtta elektrikli 13 mm taret, karın basamağında 13 mm ve burunla yan pencerelerde 7,92 mm makineliler vardır. Uzun bomba bölmesinde ve kanat altında 4 tona kadar bomba taşır, döneminin bombardıman uçaklarına göre hızlıdır.',
    hp: 480, armor: 0.15, crew: 4, engine: radial('2 × BMW 801 ML', 1015, 4600, { count: 2, propEff: 0.75, sl: 1.14 }),
    massEmpty: 10000, fuelKg: 2100, wingArea: 57, span: 19.0, clMax: 1.4, oswald: 0.8, mcrit: 0.58, vneKmh: 620, nMax: 4.5,
    roll: [30, 300, 300], tactic: 'turn', tailDragger: true, gOnset: 2.5, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [-0.08, -0.22, 5.9], 0, 35, [-35, 25], gun('mg15', 1, 750)),
      // MG 151/15 karın gondolunun burnunda sabit (pilot ateşler): dar yay, uçağın kendisi nişan alır
      turret('Burun altı', [-0.2, -1.0, 5.45], 0, 6, [-8, 4], gun('mg15115', 1, 250)),
      turret('Sırt', [0, 1.15, 2.14], 0, 180, [3, 85], gun('mg131', 1, 500), true),
      turret('Karın gondolu', [0, -1.05, 1.86], 180, 40, [-60, -3], gun('mg131', 1, 1000)),
      turret('Sol yan', [0.62, 0.8, 3.7], -90, 50, [-30, 30], gun('mg15', 1, 600)),
      turret('Sağ yan', [-0.62, 0.8, 3.7], 90, 50, [-30, 30], gun('mg15', 1, 600)),
    ],
    loadouts: [
      bombs('b250x8', '8 × 250 kg', BOMBS.b250, 8, 0),
      bombs('b500x4', '4 × 500 kg', BOMBS.b500, 4, 0.04),
      bombs('b1000x2', '2 × 1000 kg', BOMBS.b1000, 2, 0, 'w_heavybomb'),
    ],
    buildTime: 300, cruiseAlt: 5000, vmaxKmh: 515, vmaxAlt: 5300,
  },
  {
    // He 177 A-5 Greif (1943): iki DB 610 A-1/B-1 (her biri tek pervaneyi döndüren iki DB 605; kalkışta 2.950 PS / 2.170 kW);
    // açıklık 31,44 m, kanat alanı 100 m², boy 22,0 m (A-3'ten beri arka gövde 1,6 m uzun); boş 16.800 kg, azami ~31.000 kg;
    // 6.000 m'de 488 km/sa, tavan 8.000 m. Savunma: burunda MG 81, Bola gondolunun önünde MG 151/20, arkasında MG 131; sırtta
    // önde uzaktan kumandalı FDL 131Z (çift MG 131), arkada HDL 131 (MG 131); kuyrukta MG 151/20. Oyunda boş ağırlığa
    // mürettebat, mermi ve yağ eklendi (18.000 kg); motor gücünün irtifa eğrisi, yakıt ve mermi sayıları varsayım.
    id: 'he177a5', name: 'Heinkel He 177 A-5 Greif', abbr: 'He 177 A', origin: 'Almanya', year: 1943,
    generation: 'P2', role: 'bomber', model: 'he177',
    description: 'Dört motorun gücünü iki pervaneye veren ağır bombardıman: her naselde yan yana iki DB 605’ten oluşan bir DB 610 vardır. Uzun bomba bölmesinde 4 tona kadar bomba taşır; burunda, Bola gondolunda, iki sırt taretinde ve kuyrukta 7,92–20 mm silahlar vardır. Büyük ve ağırdır ama orta bombardıman uçaklarından hızlıdır.',
    hp: 850, armor: 0.2, crew: 6, engine: inline('2 × Daimler-Benz DB 610 A-1/B-1', 1986, 5700, { count: 2, propEff: 0.75, sl: 1.09 }),
    massEmpty: 18000, fuelKg: 5000, wingArea: 100, span: 31.44, clMax: 1.5, oswald: 0.8, mcrit: 0.6, vneKmh: 620, nMax: 4,
    roll: [18, 280, 280], tactic: 'turn', tailDragger: true, gOnset: 2, visualRange: 6000,
    guns: [],
    turrets: [
      turret('Burun', [-0.27, 0.13, 8.0], 0, 40, [-35, 25], gun('mg81', 1, 1000)),
      turret('Burun altı (Bola)', [0, -1.42, 7.1], 0, 30, [-45, 10], gun('mg151', 1, 300)),
      turret('Karın gondolu', [0, -1.42, 4.8], 180, 40, [-60, -3], gun('mg131', 1, 1000)),
      turret('Ön sırt (uzaktan, çift)', [0, 0.85, 2.0], 0, 180, [3, 85], gun('mg131', 2, 500), true),
      turret('Arka sırt', [0, 1.0, -3.8], 180, 180, [3, 85], gun('mg131', 1, 750), true),
      turret('Kuyruk', [0, 0.15, -13.9], 180, 35, [-30, 35], gun('mg151', 1, 300)),
    ],
    loadouts: [
      bombs('b250x12', '12 × 250 kg', BOMBS.b250, 12, 0),
      bombs('b500x6', '6 × 500 kg', BOMBS.b500, 6, 0),
      bombs('b50x48', '48 × 50 kg (alan)', BOMBS.b50, 48, 0),
      bombs('b1000x4', '4 × 1000 kg', BOMBS.b1000, 4, 0, 'w_heavybomb'),
    ],
    buildTime: 420, cruiseAlt: 6000, vmaxKmh: 488, vmaxAlt: 6000,
  },
  {
    // Ki-21-Ic (Tip 97 ağır bombardıman uçağı; Francillon): iki Nakajima Ha-5 Kai, kalkışta 950 bg; kanat alanı 69,6 m², boş 4.691 kg,
    // yüklü ~7.500 kg; 4.000 m'de 432 km/sa, 5.000 m'ye 13 dk 55 sn, tavan 8.600 m. Normal bomba yükü 750 kg, en çok 1.000 kg (bölmede).
    // Burunda, sırtta, karında ve iki yanda 7,7 mm el tüfeği, kuyrukta uzaktan kumandalı tüfek (Ic). Mürettebat zırhı hafif, depolar
    // kısmen korumalı.
    id: 'ki21', name: 'Mitsubishi Ki-21-Ic “Sally”', abbr: 'Ki-21', origin: 'Japonya', year: 1940,
    generation: 'P1', role: 'bomber', model: 'ki21',
    description: 'Ordunun çift motorlu ağır bombardıman uçağı. Gövdedeki bölmede 1 tona kadar bomba taşır; burunda, sırtta, karında ve yanlarda 7,7 mm tüfekler, kuyrukta uzaktan kumandalı bir tüfek vardır. Hızlı sayılır ama zırhı hafiftir.',
    hp: 400, armor: 0.06, crew: 7, engine: radial('2 × Nakajima Ha-5 Kai', 672, 4000, { count: 2, propEff: 0.7, sl: 0.95 }),
    massEmpty: 5450, fuelKg: 1300, wingArea: 69.6, span: 22.5, clMax: 1.4, oswald: 0.8, mcrit: 0.58, vneKmh: 500, nMax: 4,
    roll: [26, 290, 290], tactic: 'turn', tailDragger: true, gOnset: 2.5, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [0, 0.05, 5.0], 0, 45, [-40, 30], gun('te4', 1, 500)),
      turret('Sırt', [0, 1.55, -3.95], 180, 140, [5, 75], gun('te4', 1, 600)),
      turret('Karın', [0, -0.62, -5.3], 180, 50, [-70, -3], gun('te4', 1, 500)),
      turret('Sol yan', [0.74, 0.35, -5.85], -90, 50, [-30, 30], gun('te4', 1, 400)),
      turret('Sağ yan', [-0.74, 0.35, -5.85], 90, 50, [-30, 30], gun('te4', 1, 400)),
      turret('Kuyruk (uzaktan)', [0, 0.4, -10.95], 180, 25, [-15, 15], gun('te4', 1, 300)),
    ],
    loadouts: [
      bombs('jpa50x16', '16 × 50 kg', BOMBS.b50, 16, 0),
      bombs('jpa100x8', '8 × 100 kg', BOMBS.b100, 8, 0),
      bombs('jpa250x2', '2 × 250 kg', BOMBS.b250, 2, 0),
      bombs('jpa250x4', '4 × 250 kg', BOMBS.b250, 4, 0, 'w_heavybomb'),
    ],
    buildTime: 240, cruiseAlt: 4000, vmaxKmh: 432, vmaxAlt: 4000,
  },
  {
    // B-17E (1941): büyük sırt yüzgeci, kuyruk nişancı yeri, Sperry sırt ve küre taretleri gelen ilk savaş sürümü; çene tareti yok
    // (G'de geldi), burunda yuvadan yuvaya taşınan tek 7,62 mm. Boş 14.670 kg (mürettebat, cephane ve yağla ~16.500), 7.600 m'de
    // 510 km/sa (317 mph), tavan 11.150 m. Kimlik b17g kalır: kayıtlarda yazılı.
    id: 'b17g', name: 'Boeing B-17E Flying Fortress', abbr: 'B-17E', origin: 'ABD', year: 1941,
    generation: 'P2', role: 'bomber', model: 'b17',
    description: 'Dört motorlu ağır bombardıman: “uçan kale”. Turbo süperşarjlı motorlarla yüksekten, kutu formasyonunda gelir; sırtta, karında ve kuyrukta çift 12,7 mm, bellerde birer 12,7 mm. Burnunda çene tareti yok: öne ateşi zayıf. Çok dayanıklı.',
    hp: 900, armor: 0.2, crew: 10, engine: radial('4 × Wright R-1820-65', 895, 7600, { count: 4, twoStage: true, propEff: 0.795, sl: 1.0 }),
    massEmpty: 16500, fuelKg: 4600, wingArea: 131.9, span: 31.62, clMax: 1.5, oswald: 0.8, mcrit: 0.58, vneKmh: 480, nMax: 3.5,
    roll: [20, 280, 280], tactic: 'turn', tailDragger: true, gOnset: 2, visualRange: 6000,
    guns: [],
    turrets: [
      turret('Burun', [0, 0.1, 10.9], 0, 50, [-40, 30], gun('m1919', 1, 500)),
      turret('Sırt (çift)', [0, 1.72, 6.14], 0, 180, [3, 85], gun('mg127', 2, 375), true),
      turret('Telsizci', [0, 1.45, 1.55], 180, 40, [15, 70], gun('m1919', 1, 500)),
      turret('Küre taret (çift)', [0, -1.2, 0.05], 0, 180, [-88, -5], gun('mg127', 2, 500), true),
      turret('Sol bel', [0.95, 0.5, -2.6], -90, 60, [-35, 35], gun('mg127', 1, 600)),
      turret('Sağ bel', [-0.95, 0.5, -2.6], 90, 60, [-35, 35], gun('mg127', 1, 600)),
      turret('Kuyruk (çift)', [0, 0.45, -11.3], 180, 40, [-35, 35], gun('mg127', 2, 500)),
    ],
    loadouts: [
      bombs('lb500x8', '8 × 500 lb', BOMBS.lb500, 8, 0),
      bombs('lb1000x4', '4 × 1000 lb', BOMBS.lb1000, 4, 0, 'w_heavybomb'),
      bombs('lb100x20', '20 × 100 lb (alan)', BOMBS.lb100, 20, 0),
    ],
    buildTime: 400, cruiseAlt: 7000, vmaxKmh: 510, vmaxAlt: 7600,
  },
  {
    id: 'canberra', name: 'English Electric Canberra B.2', abbr: 'Canberra', origin: 'Birleşik Krallık', year: 1951,
    generation: 'J1', role: 'bomber', model: 'canberra',
    description: 'İlk jet bombardıman uçaklarından. Savunma silahı yok: 12 km’nin üstünde, pervanelilerin ve uçaksavarın ulaşamayacağı yükseklikte ve hızda uçar.',
    hp: 420, armor: 0.1, crew: 3, engine: jet('2 × Rolls-Royce Avon RA.3', 28.9, { count: 2, spool: 6, tsfc: 0.1 }),
    massEmpty: 10700, fuelKg: 5500, wingArea: 89.2, span: 19.51, clMax: 1.25, mcrit: 0.73, mdd: 0.88, cdWave: 0.09, machTuck: 0.4, vneKmh: 830, nMax: 3.5,
    roll: [60, 450, 500], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [],
    loadouts: [bombs('lb1000x6', '6 × 1000 lb', BOMBS.lb1000, 6, 0), bombs('lb500x8', '8 × 500 lb', BOMBS.lb500, 8, 0)],
    buildTime: 360, cruiseAlt: 11000, vmaxKmh: 917, vmaxAlt: 12000,
  },
  // ============================================================ İngiltere'nin 1950'ler ve 60'lar jetleri (2027-01-01)
  {
    // Hunter F.6 (en wikipedia, Hawker Hunter): boş 14.122 lb (6.406 kg), dolu 17.750 lb (8.051 kg), açıklık 10,26 m, boy 13,98 m, alan 32,4 m², %8,5
    // kalınlık. Avon 207 10.145 lbf (45,1 kN). Deniz seviyesinde 715 mph (1.150 km/sa), 36.000 ft'te 623 mph (M 0,94); tırmanış 17.200 ft/dk (87,4
    // m/sn), tavan 50.000 ft. İç yakıt ~390 galon (~1.400 kg). Dört 30 mm ADEN, top başına 150 mermi, tek kutuda. Mesafe radarı.
    id: 'hunterf6', name: 'Hawker Hunter F.6', abbr: 'Hunter F.6', origin: 'Birleşik Krallık', year: 1956,
    generation: 'J2', role: 'fighter', model: 'hunter',
    description: 'Ok kanatlı İngiliz avcılarının en sevileni: çizgileri temiz, kumandaları dengeli, motoru güçlü. Burnunun altındaki dört 30 mm top bir saniyede 80 mermi atar; kısa bir seri çoğu uçağa yeter. Deniz seviyesinde ses hızına çok yaklaşır, art yakıcısı olmadan hızla tırmanır. Kanat altında bomba, roket ve tank taşır.',
    hp: 190, armor: 0.12, crew: 1, engine: jet('Rolls-Royce Avon 207', 45.1, { spool: 5, tsfc: 0.09 }),
    massEmpty: 6650, fuelKg: 1400, wingArea: 32.4, span: 10.26, clMax: 1.2, oswald: 0.75, mcrit: 0.89, mdd: 0.93, cdWave: 0.05, machTuck: 0.12, vneKmh: 1200, nMax: 7.5,
    roll: [190, 520, 950], tactic: 'energy', tailDragger: false, rearView: 0.55, gOnset: 8, airBrake: 0.03, radar: 'ari5820',
    guns: [gun('aden', 4, 150, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 300, cruiseAlt: 11000, vmaxKmh: 1150, vmaxAlt: 0,
  },
  {
    // Venom FB.4 (en wikipedia, de Havilland Venom): boş 9.202 lb (4.174 kg), dolu 15.400 lb (6.985 kg), açıklık 12,70 m, boy 9,70 m, alan 25,9 m², %10
    // kalınlık. Ghost 103 4.850 lbf (21,6 kN). 640 mph (1.030 km/sa), tırmanış 9.000 ft/dk (45,7 m/sn), tavan kaynağa göre 39.400–48.000 ft (45.000 alındı), menzil 1.080 mil. Dört 20 mm
    // Hispano Mk V, top başına 150 mermi. Kanat ucu tankları (2 × 75 galon) hep takılı: yakıtı içte sayılır (toplam ~1.500 kg, dolu ağırlıktan tahmin).
    id: 'venomfb4', name: 'de Havilland Venom FB.4', abbr: 'Venom FB.4', origin: 'Birleşik Krallık', year: 1954,
    generation: 'J1', role: 'fighter', model: 'venom',
    description: 'Vampire’ın güçlü kardeşi: aynı çift kirişli biçim, yarı yarıya daha güçlü motor ve daha ince kanat. Hafif olduğu için hızla tırmanır, dar döner; dört 20 mm topu var, kanat altında sekiz roket ya da iki 1000 lb bomba taşır. Kanadı düz olduğundan ok kanatlı rakiplerine hızda yetişemez.',
    hp: 160, armor: 0.1, crew: 1, engine: jet('de Havilland Ghost 103', 21.6, { spool: 6, tsfc: 0.108 }),
    massEmpty: 4450, fuelKg: 1500, wingArea: 25.9, span: 12.7, clMax: 1.3, oswald: 0.8, mcrit: 0.78, mdd: 0.855, cdWave: 0.085, machTuck: 0.35, vneKmh: 1080, nMax: 7.5,
    roll: [120, 450, 620], tactic: 'turn', tailDragger: false, rearView: 0.5, gOnset: 7.5, airBrake: 0.03,
    guns: [gun('hisp', 4, 150, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 240, cruiseAlt: 10000, vmaxKmh: 1030, vmaxAlt: 0,
  },
  {
    // Javelin FAW.9 (en wikipedia, Gloster Javelin): boş 24.000 lb (10.886 kg), dolu 31.580 lb (14.325 kg), en çok 43.165 lb; açıklık 15,85 m, boy
    // 17,30 m, alan 86,1 m² (927 ft²), kalınlık %10 (uçta %8,9). 2 × Sapphire 7R: kuru 11.000 lbf (48,9 kN), art yakıcıyla 12.300 (54,7) ama yalnız
    // 20.000 ft'in üstünde (oyunda her yükseklikte). 710 mph, M 0,93 (ikisi ancak deniz seviyesinde tutar: 1.141 km/sa); tavan 52.800 ft; tırmanış
    // 5.400 ft/dk (ortalama: itki/ağırlık oranı başlangıçta çok daha fazlasını verir). Menzil 954 mil; iç yakıt ağırlıklardan (~2.900 kg, yaklaşık).
    // Kanatta dört 30 mm ADEN (mermi sayısı yaklaşık), kanat altında dört Firestreak. AI.17 radarı, iki kişi.
    id: 'javelin9', name: 'Gloster Javelin FAW.9', abbr: 'Javelin', origin: 'Birleşik Krallık', year: 1959,
    generation: 'J2', role: 'fighter', model: 'javelin',
    description: 'Gecede ve kötü havada bombardıman uçağı avlamak için yapılmış iki kişilik, iki motorlu, delta kanatlı büyük avcı. Radarı geceyi ve bulutu aşar; kanadının altında dört Firestreak, içinde dört 30 mm top taşır. Geniş kanadı yüksekte iyi tutunur ama uçak ağırdır ve sesi aşamaz: avcılarla dönmek yerine bombardıman kollarına saldırmalı.',
    hp: 290, armor: 0.12, crew: 2, engine: jet('2 × Armstrong Siddeley Sapphire 7R', 48.9, { count: 2, abKn: 54.7, spool: 5.5, tsfc: 0.092 }),
    massEmpty: 11500, fuelKg: 2900, wingArea: 86.1, span: 15.85, clMax: 1.0, oswald: 0.8, mcrit: 0.86, mdd: 0.915, cdWave: 0.06, machTuck: 0.2, vneKmh: 1190, nMax: 6,
    roll: [110, 480, 760], tactic: 'energy', tailDragger: false, rearView: 0.45, gOnset: 6, airBrake: 0.05, radar: 'ai17',
    guns: [gun('aden', 4, 150, 'wing', 4.18)], loadouts: [STD],
    buildTime: 390, cruiseAlt: 12000, vmaxKmh: 1141, vmaxAlt: 0,
  },
  {
    // Scimitar F.1 (en wikipedia, Supermarine Scimitar): boş 23.962 lb (10.869 kg), dolu 34.200 lb (15.513 kg), açıklık 11,33 m, boy 16,84 m, alan
    // 45,06 m². 2 × Avon 202, 11.250 lbf (50 kN), art yakıcısız. Deniz seviyesinde 640 knot (1.185 km/sa), tavan 46.000 ft, menzil 1.237 deniz mili; tırmanış
    // 6.751 ft/dk (ortalama: itki/ağırlık oranı başlangıçta çok daha fazlasını verir). İç yakıt ağırlıklardan (~1.060 galon, yaklaşık). Dört 30 mm
    // ADEN, top başına 160 mermi (Buttler, 2001); dört askıda 1.000 lb bomba, en çok 16 roket, Sidewinder ya da tank. Üflemeli flap iniş hızını düşürür; clMax Hunter'ınki (o da köpek dişli hücum kenarı), yaklaşık
    id: 'scimitar', name: 'Supermarine Scimitar F.1', abbr: 'Scimitar', origin: 'Birleşik Krallık', year: 1958,
    generation: 'J2', role: 'fighter', model: 'scimitar',
    description: 'Kraliyet Donanması’nın gemiden kalkan ağır avcı-bombardıman jeti. İki Avon motoruyla alçakta ses hızına çok yaklaşır, dik tırmanır. Dört 30 mm topu var; kanat altındaki dört askıda 1000 lb bomba, 16 roket, Sidewinder ya da yakıt tankı taşır. Büyük ve ağırdır: küçük avcılarla dönüşe girmek yerine hızını kullanıp yer hedeflerine ve bombardıman uçaklarına dalmalı.',
    hp: 250, armor: 0.12, crew: 1, engine: jet('2 × Rolls-Royce Avon 202', 50, { count: 2, spool: 5, tsfc: 0.09 }),
    massEmpty: 11300, fuelKg: 3850, wingArea: 45.06, span: 11.33, clMax: 1.2, oswald: 0.75, mcrit: 0.9, mdd: 0.95, cdWave: 0.05, machTuck: 0.12, vneKmh: 1260, nMax: 7,
    roll: [150, 530, 900], tactic: 'energy', tailDragger: false, rearView: 0.45, gOnset: 7, airBrake: 0.04, radar: 'ari5820',
    guns: [gun('aden', 4, 160, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 380, cruiseAlt: 10500, vmaxKmh: 1185, vmaxAlt: 0,
  },
  {
    // Buccaneer S.2 (1965; en wikipedia, Blackburn Buccaneer): boş 30.000 lb (13.608 kg), dolu 62.000 lb (28.123 kg); açıklık 13,41 m, boy 19,33 m,
    // alan 47,75 m² (514 ft²). Hücum kenarına, flaplara ve kuyruğa motordan hava üfler (flapCl). 2 × Spey 101, her biri 11.000 lbf (48,9 kN), art
    // yakıcısız; özgül yakıt tüketimi turbofanınki, yaklaşık 0,64 lb/lbf·sa. 200 ft'te 580 kt (1.074 km/sa), en çok M 0,95; tavan 40.000 ft. İç yakıt
    // 1.560 galon (~5.670 kg, yaklaşık). G sınırı M 0,83'e dek 44.200 lb'de +6, 51.000 lb'de +5,45
    // (AP.4744B-AN mürettebat notları, 1965). Topu yok: dönen bölmede 4.000 lb, dört kanat askısında 12.000 lb'ye kadar. Blue Parrot radarı yalnız
    // deniz yüzeyini arar. mcrit ve mdd belgelenen hızdan seçildi.
    id: 'buccaneers2', name: 'Blackburn Buccaneer S.2', abbr: 'Buccaneer', origin: 'Birleşik Krallık', year: 1965,
    generation: 'J2', role: 'bomber', model: 'buccaneer',
    description: 'Denizin üstünde alçaktan, ses hızına yakın uçmak için yapılmış iki kişilik saldırı uçağı. Bombalarını gövdesinin altındaki dönen kapağın içinde taşır: kapak yarım tur döner, bombalar dışarı çıkar, uçak yavaşlamaz. Kuyruk konisi ikiye ayrılıp büyük bir hava freni olur. Yatay bombardımandan başka taarruza da çıkar. Topu ve tareti yok; savunması hızı ve alçak uçuşudur.',
    hp: 480, armor: 0.14, crew: 2, engine: jet('2 × Rolls-Royce Spey 101', 48.9, { count: 2, spool: 5.5, tsfc: 0.065 }),
    massEmpty: 13608, fuelKg: 5670, wingArea: 47.75, span: 13.41, clMax: 1.3, flapCl: 1.7, oswald: 0.75, mcrit: 0.84, mdd: 0.9, cdWave: 0.07, machTuck: 0.1, vneKmh: 1170, nMax: 5.5, strikeDuty: true,
    roll: [85, 560, 850], tactic: 'energy', tailDragger: false, gOnset: 4, visualRange: 5500, airBrake: 0.07, decoys: 'ale40',
    guns: [],
    loadouts: [STD],
    buildTime: 450, cruiseAlt: 9000, vmaxKmh: 1074, vmaxAlt: 0,
  },
  {
    // Lightning F.6 (en wikipedia, English Electric Lightning; değerler Pilot's Notes ve ODM'den): boş 27.759 lb (12.591 kg, pilotsuz ve silahsız), silahlı
    // ve yakıtsız 31.068 lb, dolu 41.076 lb: iç yakıt 10.008 lb (4.540 kg; top takılı karın tankıyla). Açıklık 10,62 m, boy 16,84 m (pitotla), alan 44,08 m².
    // 2 × Avon 301R: kuru 12.690 lbf (56,4 kN), art yakıcıyla 16.360 (72,8). Red Top'larla 36.000 ft'te Mach 2,0; tavan 60.000 ft; 30.000 ft'e dek dakikada
    // 20.000 ft, 36.000 ft'e 2,8 dakikada. Karın tankının önünde iki 30 mm ADEN (mermi sayısı yaklaşık), gövde yanlarında iki Red Top ya da Firestreak; AI.23.
    id: 'lightningf6', name: 'English Electric Lightning F.6', abbr: 'Lightning', origin: 'Birleşik Krallık', year: 1966,
    generation: 'J2', role: 'fighter', model: 'lightning',
    description: 'Üst üste duran iki güçlü motoruyla neredeyse dik tırmanan önleyici: birkaç dakikada 11 kilometreye varır, ses hızının iki katına çıkar. Radarı hedefi uzaktan bulur; gövdesinin iki yanında birer Red Top ya da Firestreak füzesi, karnında iki 30 mm top taşır. Yakıtını çok çabuk bitirir: uzun devriyeye değil, yaklaşan bombardıman uçağını karşılamaya uygundur.',
    hp: 235, armor: 0.11, crew: 1, engine: jet('2 × Rolls-Royce Avon 301R', 56.4, { count: 2, abKn: 72.8, spool: 5, tsfc: 0.09, inletLoss: 0.09 }),
    massEmpty: 12900, fuelKg: 4540, wingArea: 44.08, span: 10.62, clMax: 1.0, flapCl: 1.15, oswald: 0.7, mcrit: 0.92, mdd: 0.95, machTuck: 0.05, vneKmh: 1300, nMax: 6.5,
    roll: [200, 580, 1050], tactic: 'energy', tailDragger: false, rearView: 0.35, gOnset: 7, airBrake: 0.034, radar: 'ai23',
    guns: [gun('aden', 2, 120, 'nose')], loadouts: [STD],
    buildTime: 400, cruiseAlt: 11000, cd0: 0.0155, vmaxKmh: 2125, vmaxAlt: 11000,
  },
  // ============================================================ Çeşitlilik: diğer pervaneliler
  {
    // I-16 tip 27 (1939; M. Maslov, "Istrebitel' I-16", 1997, sürümler tablosu): kanatta iki ShVAK'lı tip 17, tip 18'in M-62'siyle
    // (kalkışta 1.000 bg, 4.200 m'de 800 bg). Kalkış ağırlığı 1.807,9 kg (boş 1.335,5 kg); kaportada 2 ShKAS (1.300 mermi), kanatta
    // 2 ShVAK (300 mermi); dönüş 17–18 sn, iniş hızı 131 km/sa. Hız ve tavan tabloda yok: aynı motorlu, ağırlığı denk tip 18'inkiler
    // alındı (4.400 m'de 461 km/sa, tavan 9.300 m). Pervane verimi ve clMax tip 24'ünkü (türetilen: 5.000 m'ye 6,6 dk, dönüş 16 sn).
    id: 'i16', name: 'Polikarpov I-16 Tip 27', abbr: 'I-16', origin: 'Sovyetler Birliği', year: 1939,
    generation: 'P1', role: 'fighter', model: 'i16',
    description: 'Fıçı gövdeli, kısa kanatlı ilk modern tek kanatlı avcılardan; bu sürümün kanatlarında iki 20 mm ShVAK topu var. Çok çabuk yuvarlanır ve döner ama dengesizdir; hızı yeni avcıların gerisinde.',
    hp: 110, armor: 0.12, crew: 1, engine: radial('Shvetsov M-62', 588, 4200, { propEff: 0.61, sl: 1.25, floatCarb: 1 }),
    massEmpty: 1618, fuelKg: 190, wingArea: 14.54, span: 9.0, clMax: 1.48, oswald: 0.95, mcrit: 0.65, vneKmh: 620, nMax: 8,
    roll: [150, 300, 300], tactic: 'turn', tailDragger: true,
    guns: [gun('mg762', 2, 650, 'cowl'), gun('shvak', 2, 150, 'wing', 1.45)],
    loadouts: [STD],
    buildTime: 100, cruiseAlt: 3500, vmaxKmh: 461, vmaxAlt: 4400,
  },
  {
    id: 'a6m2', name: 'Mitsubishi A6M2 Sıfır (Model 21)', abbr: 'A6M2', origin: 'Japonya', year: 1940,
    generation: 'P1', role: 'fighter', model: 'a6m',
    description: 'Son derece hafif, çok uzun menzilli ve yavaş hızda inanılmaz çevik deniz avcısı. Zırhı ve sızdırmaz deposu yok: birkaç isabet yeter. Yüksek hızda kanatçıkları ağırlaşır.',
    hp: 95, armor: 0.03, crew: 1, engine: radial('Nakajima Sakae 12', 700, 4200, { propEff: 0.805, sl: 1.0, floatCarb: 1 }),
    massEmpty: 2020, fuelKg: 390, wingArea: 22.44, span: 12.0, clMax: 1.46, oswald: 0.7, mcrit: 0.66, vneKmh: 630, nMax: 7,
    roll: [90, 280, 220], tactic: 'turn', tailDragger: true, rearView: 0.6,
    guns: [gun('ff', 2, 60, 'wing', 2.3), gun('mg77', 2, 500, 'cowl')],
    loadouts: [STD],
    buildTime: 120, cruiseAlt: 4500, vmaxKmh: 533, vmaxAlt: 4550,
  },
  {
    // A6M5 Sıfır Model 52 (Tip 0 Model 52, 1943): Sakae 21 (kalkışta 1.130 bg; 2.850 m'de 1.100, 6.000 m'de 980 bg) ve tek tek
    // egzoz boruları (itki payı); kanat 11 m'ye kısaltılıp ucu yuvarlatıldı (21,3 m²), kaplama kalınlaştı (dalış sınırı 360 knot).
    // Boş 1.876 kg, normal 2.607 kg; 6.000 m'de 565 km/sa, 6.000 m'ye 7 dk 1 sn, tavan 11.740 m. Yakıt gövdede 60 L, kanatta 520 L.
    // Silah: kanatta 2 × 20 mm Tip 99 Model 2 (100'er, tambur), burunda 2 × 7,7 mm (700'er). Zırh ve sızdırmaz depo yok (1943 sonu
    // üretiminde yalnız kanat depolarına söndürücü). Kaynak: Japonca Vikipedi 諸元 tablosu (五二型); tavan Francillon'dan.
    id: 'a6m5', name: 'Mitsubishi A6M5 Sıfır (Model 52)', abbr: 'A6M5', origin: 'Japonya', year: 1943,
    generation: 'P2', role: 'fighter', model: 'a6m5',
    description: 'Sıfır’ın en çok üretilen sürümü: daha güçlü Sakae 21 motoru, kısaltılmış yuvarlak uçlu kanat ve egzoz itkisi. A6M2’den hızlıdır, daha iyi dalar ve yüksek hızda daha çabuk yuvarlanır; yavaş hızda hâlâ çok çeviktir. Zırhı ve sızdırmaz deposu yine yok: Hellcat ve Corsair karşısında savunmasız kaldı.',
    hp: 100, armor: 0.03, crew: 1, engine: radial('Nakajima Sakae 21', 731, 6000, { propEff: 0.75, sl: 1.15, floatCarb: 1 }),
    massEmpty: 2187, fuelKg: 420, wingArea: 21.3, span: 11.0, clMax: 1.46, oswald: 0.7, mcrit: 0.66, vneKmh: 667, nMax: 7,
    roll: [95, 300, 260], tactic: 'turn', tailDragger: true, rearView: 0.6,
    guns: [gun('t99_2', 2, 100, 'wing', 2.3), gun('t97', 2, 700, 'cowl')],
    loadouts: [STD],
    buildTime: 130, cruiseAlt: 5000, vmaxKmh: 565, vmaxAlt: 6000,
  },
  {
    // Ki-44-II Otsu (Tip 2 tek kişilik avcı, Shoki): Ha-109 kalkışta 1.520 bg, 5.200 m'de 1.260 bg; kanat alanı 15 m², normal
    // ağırlık 2.764 kg; 5.200 m'de 605 km/sa, 5.000 m'ye 4 dk 17 sn, tavan 11.200 m. Önleme avcısı: küçük kanat, yüksek kanat
    // yüklemesi; tırmanış ve dalış iyi, dönüş Ki-43'ten çok geniş. Pilot zırhı ve sızdırmaz depo var.
    // clMax 1,5: dönüşte açılan kelebek savaş flapları (Ki-84 gibi). 1,4 ile P-40E'ye karşı %35, 1,5 ile %42 (96 koşu); 1,55 fark etmedi.
    id: 'ki44', name: 'Nakajima Ki-44-II Shoki', abbr: 'Ki-44-II', origin: 'Japonya', year: 1942,
    generation: 'P1', role: 'fighter', model: 'ki44',
    description: 'Ordunun önleme avcısı: küçük kanatlı, güçlü motorlu; çok iyi tırmanır ve dalar, ama Japon avcılarına alışık pilotlar geniş dönüşünü sevmedi. Burunda ve kanatta ikişer 12,7 mm makineli taşır.',
    hp: 115, armor: 0.12, crew: 1, engine: radial('Nakajima Ha-109', 940, 5200, { propEff: 0.8, sl: 1.15 }),
    massEmpty: 2440, fuelKg: 330, wingArea: 15.0, span: 9.45, clMax: 1.5, oswald: 0.78, mcrit: 0.72, vneKmh: 850, nMax: 8,
    roll: [100, 330, 320], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('ho103', 2, 250, 'cowl'), gun('ho103', 2, 250, 'wing', 1.83)],
    loadouts: [STD],
    buildTime: 125, cruiseAlt: 5000, vmaxKmh: 605, vmaxAlt: 5200,
  },
  {
    // Ki-43-I Hei (Tip 1 avcı, 1. model C): Ha-25 (Sakae'nin ordu sürümü) 950 bg kalkış, 3.400 m'de 970 bg; normal ağırlık
    // 2.048 kg, kanat alanı 22 m²; 4.000 m'de 495 km/sa, 5.000 m'ye 5 dk 30 sn, tavan 11.750 m. Zırh ve sızdırmaz depo yok;
    // ilk üretimde kanat dalış çıkışlarında zayıftı (hız ve G sınırı düşük).
    id: 'ki43', name: 'Nakajima Ki-43-I Hayabusa', abbr: 'Ki-43-I', origin: 'Japonya', year: 1941,
    generation: 'P1', role: 'fighter', model: 'ki43',
    description: 'Ordunun hafif ve son derece çevik avcısı: yavaş hızda Sıfır’dan bile sıkı döner, çabuk tırmanır. Silahı yalnız iki 12,7 mm makineli tüfek; zırhı ve sızdırmaz deposu yok, yavaştır ve dalışta hız sınırı düşüktür.',
    hp: 85, armor: 0.02, crew: 1, engine: radial('Nakajima Ha-25', 720, 3400, { propEff: 0.765, sl: 0.97, floatCarb: 1 }),
    massEmpty: 1680, fuelKg: 400, wingArea: 22.0, span: 11.44, clMax: 1.44, oswald: 0.72, mcrit: 0.64, vneKmh: 600, nMax: 6.5,
    roll: [100, 270, 230], tactic: 'turn', tailDragger: true, rearView: 0.6,
    guns: [gun('ho103', 2, 250, 'cowl')],
    loadouts: [STD],
    buildTime: 105, cruiseAlt: 4000, vmaxKmh: 495, vmaxAlt: 4000,
  },
  {
    // Ki-61-I Otsu (Tip 3 avcı, 1. model B): Ha-40 (DB 601A lisansı) kalkışta 1.175 bg, 4.200 m'de 1.100 bg; normal ağırlık
    // 2.950 kg, kanat alanı 20 m²; 4.860 m'de 592 km/sa, 5.000 m'ye 5 dk 31 sn, tavan 11.600 m. Hei: kanat silahlarının yerine
    // Almanya'dan gelen iki MG 151/20 (silah kiti).
    id: 'ki61', name: 'Kawasaki Ki-61-I Hien', abbr: 'Ki-61-I', origin: 'Japonya', year: 1943,
    generation: 'P2', role: 'fighter', model: 'ki61',
    description: 'Japonya’nın sıra motorlu tek avcısı: hızlı dalar, sağlamdır, pilot zırhı ve sızdırmaz deposu vardır. Öteki Japon avcıları kadar sıkı dönmez. Standart silahı dört 12,7 mm makineli; kanada iki 20 mm top takılabilir.',
    hp: 120, armor: 0.12, crew: 1, engine: inline('Kawasaki Ha-40', 810, 4200, { propEff: 0.78, sl: 1.07 }),
    massEmpty: 2550, fuelKg: 400, wingArea: 20.0, span: 12.0, clMax: 1.4, oswald: 0.78, mcrit: 0.72, vneKmh: 850, nMax: 7.5,
    roll: [95, 320, 300], tactic: 'energy', tailDragger: true,
    guns: [gun('ho103', 2, 250, 'cowl'), gun('ho103', 2, 250, 'wing', 2.25)],
    loadouts: [STD, { id: 'hei', name: 'Kanatta 2 × 20 mm MG 151/20 (Hei)', replaceGuns: [gun('mg151', 2, 120, 'wing', 2.25), gun('ho103', 2, 250, 'cowl')], drag: 0, requires: 'w_20mm' }],
    buildTime: 125, cruiseAlt: 5000, vmaxKmh: 592, vmaxAlt: 4860,
  },
  {
    // Ki-84-Ia (Tip 4 avcı): Ha-45-21 (Homare) kalkışta 1.990 bg, 6.100 m'de 1.620 bg; normal ağırlık 3.613 kg, kanat alanı 21 m²;
    // 6.120 m'de 631 km/sa (Japon yakıtıyla), 5.000 m'ye 5 dk 54 sn, tavan 10.500 m. Pilot zırhı ve sızdırmaz depo var.
    // Homare cephede düşük oktanlı yakıt ve işçilik yüzünden tam gücünü veremedi: deniz seviyesi gücü ~1.800 bg alındı (sl 1,1).
    id: 'ki84', name: 'Nakajima Ki-84-Ia Hayate', abbr: 'Ki-84', origin: 'Japonya', year: 1944,
    generation: 'P2', role: 'fighter', model: 'ki84',
    description: 'Ordunun savaştaki en iyi avcısı: hem hızlı hem çevik, iyi tırmanır, zırhlıdır. Kanatta iki 20 mm top, burunda iki 12,7 mm makineli taşır.',
    hp: 140, armor: 0.15, crew: 1, engine: radial('Nakajima Ha-45-21 Homare', 1208, 6100, { propEff: 0.68, sl: 1.1 }),
    massEmpty: 3080, fuelKg: 530, wingArea: 21.0, span: 11.24, clMax: 1.48, oswald: 0.8, mcrit: 0.74, vneKmh: 800, nMax: 8,
    roll: [110, 330, 320], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('ho5', 2, 150, 'wing', 2.0), gun('ho103', 2, 350, 'cowl')],
    loadouts: [STD],
    buildTime: 150, cruiseAlt: 6000, vmaxKmh: 631, vmaxAlt: 6120,
  },
  {
    // Kawanishi N1K2-J Shiden-Kai (donanmanın kara üslü önleme avcısı): N1K1-J'nin alçak kanatlı, sadeleştirilmiş yeniden tasarımı.
    // 5.600 m'de 594 km/sa, 6.000 m'ye 7 dk 22 sn, tavan 10.760 m; normal kalkış ağırlığı 4.000 kg, kanat 23,5 m². Homare 21 (NK9H)
    // Ki-84'tekiyle aynı motor: cephedeki yakıtla tam gücünü veremedi, deniz seviyesi gücü düşük alındı (sl 1,1). Kanatta dört 20 mm
    // top (içte 200, dışta 250 mermi; tek grupta ortalama 225); kendiliğinden açılan muharebe flapları sürekli dönüşe yardım eder (clMax). Zırhlı koltuk, sızdırmaz depo.
    id: 'n1k2', name: 'Kawanishi N1K2-J Shiden-Kai', abbr: 'N1K2-J', origin: 'Japonya', year: 1944,
    generation: 'P2', role: 'fighter', model: 'n1k2',
    description: 'Donanmanın savaşın sonundaki en iyi avcısı: deniz uçağından türeyen Shiden\'in alçak kanatlı yeniden tasarımı. Kanatta dört 20 mm top taşır; kendiliğinden açılan muharebe flaplarıyla iyi döner.',
    hp: 145, armor: 0.15, crew: 1, engine: radial('Nakajima NK9H Homare 21', 1215, 5600, { propEff: 0.68, sl: 1.1 }),
    massEmpty: 3485, fuelKg: 515, wingArea: 23.5, span: 11.99, clMax: 1.58, oswald: 0.8, mcrit: 0.72, vneKmh: 790, nMax: 8,
    roll: [95, 330, 320], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('t99_2', 4, 225, 'wing', 2.45)],
    loadouts: [STD],
    buildTime: 155, cruiseAlt: 6000, vmaxKmh: 594, vmaxAlt: 5600,
  },
  {
    // Mitsubishi J2M3 Raiden (Model 21; Francillon, en/ja.wikipedia): Kasei 23a (su-metanol) kalkışta 1.820 bg, 4.150 m'de 1.510 bg;
    // açıklık 10,80 m, boy 9,695 m, kanat alanı 20,05 m²; normal ağırlık 3.435 kg, iç yakıt 570 L (390 + 2 × 90) ≈ 410 kg.
    // 5.300 m'de 587 km/sa, 6.000 m'ye 6 dk 14 sn, tavan 11.700 m (ja.wikipedia 5.450 m'de 596 km/sa ve 5:38 veriyor; sütun eşlemesi
    // belirsiz, Francillon'un değerleri alındı). Dalış sınırı 740 km/sa. Kanatta 2 × 20 mm Tip 99-2 (içte, 210'ar) ve 2 × Tip 99-1
    // (dışta, 190'ar). Kanat yüklemesi yüksek: tırmanış ve dalış güçlü, dönüş Sıfır'ın çok gerisinde.
    id: 'j2m3', name: 'Mitsubishi J2M3 Raiden', abbr: 'J2M3', origin: 'Japonya', year: 1944,
    generation: 'P2', role: 'fighter', model: 'j2m',
    description: 'Donanmanın bombardıman önleme avcısı: Sıfır’ı tasarlayan Jiro Horikoshi’nin eseri, küçük kanatlı gövdede büyük bir Kasei motoru. Kanatta dört 20 mm top taşır; çok hızlı tırmanır ve iyi dalar, ama dönüşte Sıfır’ın çok gerisindedir. Kalın gövdesi pilotun görüşünü kısıtlar.',
    hp: 140, armor: 0.15, crew: 1, engine: radial('Mitsubishi Kasei 23a', 1090, 5300, { propEff: 0.725, sl: 1.2 }),
    massEmpty: 3025, fuelKg: 410, wingArea: 20.05, span: 10.8, clMax: 1.5, oswald: 0.78, mcrit: 0.7, vneKmh: 740, nMax: 8,
    roll: [90, 320, 300], tactic: 'energy', tailDragger: true, rearView: 0.45,
    guns: [gun('t99_2', 2, 210, 'wing', 2.05), gun('t99', 2, 190, 'wing', 2.65)],
    loadouts: [STD],
    buildTime: 150, cruiseAlt: 6000, vmaxKmh: 587, vmaxAlt: 5300,
  },
  {
    id: 'blenheim', name: 'Bristol Blenheim Mk IV', abbr: 'Blenheim IV', origin: 'Birleşik Krallık', year: 1939,
    generation: 'P1', role: 'bomber', model: 'blenheim',
    description: 'Savaşın başında hızlı sayılan hafif bombardıman: yalnızca 450 kg bomba, zayıf savunma. Ucuz ve çabuk üretilir; avcılara karşı çok kırılgan.',
    hp: 330, armor: 0.1, crew: 3, engine: radial('2 × Bristol Mercury XV', 690, 2800, { count: 2, propEff: 0.7, sl: 1.0 }),
    massEmpty: 4450, fuelKg: 1300, wingArea: 43.6, span: 17.17, clMax: 1.35, oswald: 0.8, mcrit: 0.56, vneKmh: 520, nMax: 4.5,
    roll: [45, 300, 300], tactic: 'turn', tailDragger: true, gOnset: 3, visualRange: 5500,
    guns: [gun('mg77', 1, 500, 'wing', 1.0)],
    turrets: [
      turret('Sırt taret (çift)', [0, 1.135, -3.2], 180, 150, [3, 75], gun('mg77', 2, 600), true),
      turret('Burun altı (geriye, çift)', [-0.26, -0.98, 2.78], 180, 30, [-60, -5], gun('mg77', 2, 600)),
    ],
    loadouts: [bombs('lb250x4', '4 × 250 lb', BOMBS.lb250, 4, 0)],
    buildTime: 200, cruiseAlt: 4000, vmaxKmh: 428, vmaxAlt: 3600,
  },
  {
    id: 'p40e', name: 'Curtiss P-40E Warhawk', abbr: 'P-40E', origin: 'ABD', year: 1941,
    generation: 'P2', role: 'fighter', model: 'p40',
    description: 'Sağlam, dalışta hızlı ve iyi silahlı ama yüksekte güçsüz Allison motorlu avcı. Altı 12,7 mm makineli; Kuzey Afrika’dan Pasifik’e avcı-bombardıman olarak her yerde.',
    hp: 165, armor: 0.2, crew: 1, engine: inline('Allison V-1710-39', 860, 3600, { propEff: 0.715, sl: 1.05 }),
    massEmpty: 3355, fuelKg: 400, wingArea: 21.92, span: 11.38, clMax: 1.69, oswald: 0.95, mcrit: 0.72, vneKmh: 780, nMax: 7.5,
    roll: [110, 380, 400], tactic: 'energy', tailDragger: true, rearView: 0.5,
    guns: [gun('mg127', 6, 281, 'wing', 2.3)],
    loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 800 },
    buildTime: 150, cruiseAlt: 4000, vmaxKmh: 580, vmaxAlt: 4600,
  },
  {
    id: 'pe2', name: 'Petlyakov Pe-2', abbr: 'Pe-2', origin: 'Sovyetler Birliği', year: 1941,
    generation: 'P2', role: 'diveBomber', model: 'pe2',
    description: 'İki motorlu, hızlı pike bombardıman uçağı: hava frenleriyle 70° dalar, avcı kadar hızlıdır. Kızıl Ordu’nun en çok üretilen bombardıman uçağı; savunması zayıf.',
    hp: 380, armor: 0.18, crew: 3, engine: inline('2 × Klimov M-105R', 820, 4000, { count: 2, propEff: 0.7, sl: 1.08 }),
    massEmpty: 5870, fuelKg: 1100, wingArea: 40.5, span: 17.16, clMax: 1.35, oswald: 0.8, mcrit: 0.62, vneKmh: 720, nMax: 5,
    roll: [50, 320, 330], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 3.5, visualRange: 5500,
    guns: [gun('ubt', 1, 150, 'nose'), gun('mg762', 1, 450, 'nose')],
    turrets: [
      turret('Sırt', [0, 0.75, 1.2], 180, 120, [3, 70], gun('ubt', 1, 250)),
      turret('Karın', [0, -1.0, -2.6], 180, 40, [-60, -5], gun('mg762', 1, 750)),
    ],
    loadouts: [bombs('b100x6', '6 × FAB-100', BOMBS.b100, 6, 0.02)],
    dive: { diveAngle: 70, releaseAlt: 800 },
    buildTime: 240, cruiseAlt: 4000, vmaxKmh: 540, vmaxAlt: 5000,
  },
  {
    // He 112 B-1 (1938): Junkers Jumo 210Ea (680 PS / 500 kW, iki hızlı kompresör); kanat alanı 17,0 m², açıklık 9,1 m, boy 9,3 m;
    // boş 1.617 kg, yüklü ~2.250 kg; 4.000 m'de 485 km/sa, deniz seviyesinde ~430; tırmanış 770 m/dk (oyunda 10,8 m/sn: daha
    // yükseği için pervane verimi gerçekçi olmaz), tavan 8.300 m. Kanatlarda iki 20 mm MG FF (60'lık tambur), kaporta yanlarında
    // iki MG 17 (500'er). Yakıt belgelenmedi (~300 l, varsayım). Tam eliptik tek kirişli kanat, ters martı kırımı; takım kırımın
    // en alçak yerinden dışa katlanır (geniş iz). Kabarcık biçimli kapak. sl: birinci vitesteki ~700 PS.
    id: 'he112b1', name: 'Heinkel He 112 B-1', abbr: 'He 112 B', origin: 'Almanya', year: 1938,
    generation: 'P1', role: 'fighter', model: 'he112',
    description: 'Bf 109 ile yarışı kaybeden zarif Heinkel avcısı: eliptik kanatlı, geniş izli takımlı, görüşü geniş kapaklı. Kanatlarda iki 20 mm MG FF, burunda iki MG 17 taşır. Jumo 210 motoru yüzünden Bf 109 E’den yavaştır ama hafif kanat yüküyle iyi döner.',
    hp: 105, armor: 0.05, crew: 1, engine: inline('Junkers Jumo 210Ea', 500, 4000, { propEff: 0.85, sl: 1.03 }),
    massEmpty: 2030, fuelKg: 220, wingArea: 17.0, span: 9.1, clMax: 1.48, oswald: 0.9, mcrit: 0.72, vneKmh: 700, nMax: 7,
    roll: [100, 320, 300], tactic: 'turn', tailDragger: true, rearView: 0.65,
    guns: [gun('ff', 2, 60, 'wing', 1.75), gun('mg792', 2, 500, 'cowl')],
    loadouts: [STD],
    buildTime: 95, cruiseAlt: 4000, vmaxKmh: 485, vmaxAlt: 4000,
  },
  {
    // Fw 190 D-9 (1944): Jumo 213 A-1 (kalkış 1.750 PS, MW 50 ile ~2.100 PS); boy 10,20 m, açıklık 10,50 m, kanat 18,3 m²; boş ~3.490 kg,
    // normal kalkış ~4.300 kg; 6.600 m'de 686 km/sa, deniz seviyesinde ~575 (MW 50); 6.000 m'ye 7,1 dk; tavan 12.000 m. Kanat köklerinde
    // 2 × MG 151/20, kaportada 2 × MG 131 (cephane sayıları varsayım: 250 ve 475); ETC 504'te SC 500 ya da 300 l tank.
    id: 'fw190d9', name: 'Focke-Wulf Fw 190 D-9', abbr: 'Fw 190 D', origin: 'Almanya', year: 1944,
    generation: 'P2', role: 'fighter', model: 'fw190d',
    description: 'Fw 190’ın Jumo 213 sıra motorlu geç savaş sürümü: uzun burun, önünde halka biçimli radyatör, uzatılmış arka gövde ve büyütülmüş dikey kuyruk. MW 50 su-metanol enjeksiyonuyla alçak ve orta irtifada Fw 190 A’dan belirgin hızlıdır, daha iyi tırmanır. Kanat köklerinde iki 20 mm MG 151, burnunda iki 13 mm MG 131 taşır.',
    hp: 150, armor: 0.2, crew: 1, engine: inline('Junkers Jumo 213 A-1', 1150, 6600, { wep: 1.18, propEff: 0.76, sl: 1.12 }),
    massEmpty: 3910, fuelKg: 390, wingArea: 18.3, span: 10.5, clMax: 1.65, oswald: 0.95, mcrit: 0.75, vneKmh: 850, nMax: 7,
    roll: [150, 400, 460], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('mg151', 2, 250, 'root', 0.97), gun('mg131', 2, 475, 'cowl')],
    loadouts: [
      STD, bombs('fb', 'Jabo: 1 × 500 kg', BOMBS.b500, 1, 0.06),
      bombs('fb2', '1 × 250 kg', BOMBS.b250, 1, 0.05), tank(220),
    ],
    dive: { diveAngle: 45, releaseAlt: 800 },
    buildTime: 160, cruiseAlt: 6000, vmaxKmh: 686, vmaxAlt: 6600,
  },
  {
    // Il-4 (DB-3F, 1942 serisi): boş ~5.800 kg, normal kalkış ~10.000 kg; kanat alanı 66,7 m², açıklık 21,44 m, boy 14,76 m. İki
    // Tumanski M-88B (kalkışta 1.100 bg): 6.400 m'de 410 km/sa, deniz seviyesinde ~330; tavan 8.700 m. Bölmede 10 × FAB-100, dış
    // askılarla en çok 2.500 kg. Burunda ShKAS (camlı burunda navigatör kullanır), sırt taretinde UBT, karın kapağında ShKAS.
    // Pilot ve nişancılar zırhlı, depolar kendinden kapanır (1942'den).
    id: 'il4', name: 'Ilyushin Il-4', abbr: 'Il-4', origin: 'Sovyetler Birliği', year: 1941,
    generation: 'P1', role: 'bomber', model: 'il4',
    description: 'DB-3 ailesinden uzun menzilli çift motorlu bombardıman uçağı; bu ailenin uçakları 1941 yazında Berlin’e gece saldırıları yaptı. Bölmesinde 1 ton, dış askılarla 2,5 tona kadar bomba taşır. Burnunda ve karnında birer ShKAS, sırt taretinde ağır bir UBT vardır; yavaştır, savunması hafiftir.',
    hp: 420, armor: 0.08, crew: 4, engine: radial('2 × Tumanski M-88B', 750, 6400, { count: 2, propEff: 0.72, sl: 1.0 }),
    massEmpty: 6200, fuelKg: 1800, wingArea: 66.7, span: 21.44, clMax: 1.4, oswald: 0.8, mcrit: 0.58, vneKmh: 500, nMax: 4,
    roll: [26, 280, 280], tactic: 'turn', tailDragger: true, gOnset: 2.5, visualRange: 5500,
    guns: [],
    turrets: [
      turret('Burun', [0, 0, 5.3], 0, 40, [-40, 25], gun('mg762', 1, 1000)),
      turret('Sırt', [0, 0.95, -3.57], 180, 140, [5, 75], gun('ubt', 1, 400)),
      turret('Karın', [0, -0.95, -3.2], 180, 40, [-60, -3], gun('mg762', 1, 750)),
    ],
    loadouts: [bombs('b100x10', '10 × FAB-100', BOMBS.b100, 10, 0)],
    buildTime: 280, cruiseAlt: 4500, vmaxKmh: 410, vmaxAlt: 6400,
  },
  {
    // Pe-8 (AM-35A'lı seri, 1941): açıklık 39,13 m, kanat alanı 188,66 m², boş 18.571 kg, normal kalkış 27.000 kg (en çok 35.000);
    // dört Mikulin AM-35A (kalkışta 1.350 bg, 6.000 m'de 1.200 bg); 6.360 m'de 443 km/sa, tavan 9.300 m. Bomba normal 2.000, en çok
    // 4.000 kg. Burun taretinde çift ShKAS, sırt ve kuyruk taretlerinde ShVAK, iç motor nasellerinin arkasında birer UBT; 11 kişi.
    // (airpages.ru çizimi ve tablosu, en/ru.wikipedia; airpages'teki 553 km/sa dizgi hatası sayıldı.)
    id: 'pe8', name: 'Petlyakov Pe-8', abbr: 'Pe-8', origin: 'Sovyetler Birliği', year: 1941,
    generation: 'P1', role: 'bomber', model: 'pe8',
    description: 'Petlyakov’un dört motorlu ağır bombardıman uçağı; az sayıda (93) yapıldı. Ağustos 1941’de Berlin’i bombaladı, 1942’de biri Molotov’u Britanya’ya ve Washington’a taşıdı. Bölmesinde 4 tona kadar bomba alır; burun taretinde çift ShKAS, sırt ve kuyruk taretlerinde 20 mm ShVAK, iç motor nasellerinin arkasında birer UBT vardır. Yüksekte uçmak için yapılmıştır ama yavaştır.',
    hp: 900, armor: 0.15, crew: 11, engine: inline('4 × Mikulin AM-35A', 883, 6200, { count: 4, propEff: 0.72, sl: 1.06 }),
    massEmpty: 19000, fuelKg: 5000, wingArea: 188.66, span: 39.13, clMax: 1.45, oswald: 0.78, mcrit: 0.58, vneKmh: 520, nMax: 3,
    roll: [16, 280, 280], tactic: 'turn', tailDragger: true, gOnset: 2, visualRange: 6000,
    guns: [],
    turrets: [
      turret('Burun (çift)', [0, 0.17, 7.2], 0, 50, [-40, 40], gun('mg762', 2, 1000)),
      turret('Sırt', [0, 1.3, -2.76], 180, 175, [3, 80], gun('shvak', 1, 200)),
      turret('Kuyruk', [0, 0.2, -15.4], 180, 40, [-35, 35], gun('shvak', 1, 200)),
      turret('Sol nasel', [3.4, -1.4, -2.6], 180, 35, [-40, 10], gun('ubt', 1, 400)),
      turret('Sağ nasel', [-3.4, -1.4, -2.6], 180, 35, [-40, 10], gun('ubt', 1, 400)),
    ],
    loadouts: [
      bombs('b100x20', '20 × FAB-100', BOMBS.b100, 20, 0),
      bombs('b250x8', '8 × FAB-250', BOMBS.b250, 8, 0),
      bombs('b500x6', '6 × FAB-500', BOMBS.b500, 6, 0),
      bombs('b1000x4', '4 × FAB-1000', BOMBS.b1000, 4, 0, 'w_heavybomb'),
    ],
    buildTime: 440, cruiseAlt: 6000, vmaxKmh: 443, vmaxAlt: 6360,
  },
  {
    // Tu-2S (1944): açıklık 18,86 m, boy 13,8 m, kanat alanı 48,8 m²; boş 7.474 kg, normal kalkış ~10.540 kg; iki Shvetsov ASh-82FN
    // (kalkışta 1.850 bg); 5.400 m'de 547 km/sa, deniz seviyesinde 482 km/sa; tavan ~9.500 m. Bomba normal 1.000, en çok 3.000 kg
    // (bölmede 1.500 kg'a kadar, orta kanadın altındaki iki dış askıyla). Kanat köklerinde iki ShVAK; navigatör, telsizci ve karın
    // nişancısında birer UBT; 4 kişi. (Kaboldy çizimi, en/ru.wikipedia, airpages.ru.)
    id: 'tu2', name: 'Tupolev Tu-2', abbr: 'Tu-2', origin: 'Sovyetler Birliği', year: 1944,
    generation: 'P2', role: 'bomber', model: 'tu2',
    description: 'Tupolev’in hızlı orta bombardıman uçağı; ilk uçaklar 1942’de cepheye çıktı, 1944’ten sonra çok sayıda kullanıldı ve savaştan sonra da uzun süre hizmette kaldı. Bölmesinde 1,5 tona, dış askılarla 3 tona kadar bomba taşır. Kanat köklerinde iki 20 mm ShVAK, navigatörün, telsizcinin ve karın nişancısının elinde birer UBT vardır; hızlı ve sağlamdır.',
    hp: 460, armor: 0.15, crew: 4, engine: radial('2 × Shvetsov ASh-82FN', 1150, 4600, { count: 2, propEff: 0.68, sl: 1.1 }),
    massEmpty: 7474, fuelKg: 1700, wingArea: 48.8, span: 18.86, clMax: 1.45, oswald: 0.8, mcrit: 0.62, vneKmh: 620, nMax: 5,
    roll: [38, 320, 320], tactic: 'turn', tailDragger: true, gOnset: 3, visualRange: 5500,
    guns: [gun('shvak', 2, 150, 'wing')],
    turrets: [
      turret('Kokpit arkası', [0, 0.95, 0.75], 180, 50, [0, 60], gun('ubt', 1, 250)),
      turret('Sırt', [0, 0.55, -4.0], 180, 50, [0, 60], gun('ubt', 1, 250)),
      turret('Karın', [0, -0.62, -6.4], 180, 40, [-60, -3], gun('ubt', 1, 250)),
    ],
    loadouts: [bombs('b100x9', '9 × FAB-100', BOMBS.b100, 9, 0), bombs('b250x4', '4 × FAB-250', BOMBS.b250, 4, 0)],
    buildTime: 300, cruiseAlt: 5000, vmaxKmh: 547, vmaxAlt: 5400,
  },
  {
    // Yak-1 (M-105PF'li, 1942): boş 2.394 kg, yüklü ~2.850 kg; kanat alanı 17,15 m²; ~5.000 m'de yaklaşık 580 km/sa; tavan 10.000 m.
    // Ahşap kanat, kumaş kaplı çelik boru arka gövde; arka cam yüzünden geri görüş kısıtlı. Göbekten ShVAK, burunda iki ShKAS.
    id: 'yak1', name: 'Yakovlev Yak-1', abbr: 'Yak-1', origin: 'Sovyetler Birliği', year: 1941,
    generation: 'P1', role: 'fighter', model: 'yak1',
    description: 'Sovyet hava kuvvetlerinin savaşın ilk yıllarındaki en iyi avcısı: hafif, iyi döner, sağlamdır. Göbekten ateş eden 20 mm top ve burunda iki hızlı ShKAS taşır; hız ve tırmanışta Bf 109’un gerisindedir.',
    hp: 115, armor: 0.1, crew: 1, engine: inline('Klimov M-105PF', 790, 4600, { propEff: 0.78, sl: 1.12 }),
    massEmpty: 2560, fuelKg: 290, wingArea: 17.15, span: 10.0, clMax: 1.48, oswald: 0.85, mcrit: 0.72, vneKmh: 650, nMax: 8,
    roll: [100, 330, 330], tactic: 'turn', tailDragger: true, rearView: 0.5,
    guns: [gun('shvak', 1, 120, 'hub'), gun('mg762', 2, 375, 'cowl')],
    loadouts: [STD],
    buildTime: 115, cruiseAlt: 3500, vmaxKmh: 580, vmaxAlt: 4950,
  },
  {
    // MiG-3 (1941): normal kalkış ağırlığı ~3.350 kg, kanat alanı 17,44 m², açıklık 10,2 m. Yüksek irtifa için yapılmış AM-35A
    // (kalkışta 1.350 bg, 6.000 m'de 1.200 bg): 7.800 m'de 640 km/sa, deniz seviyesinde ancak ~505 km/sa; 5.000 m'ye 5,7 dk; tavan 12.000 m.
    // Burunda bir 12,7 mm BS ve iki ShKAS. Uzun burun ve arkaya alınmış kokpit: ağır, dönüşte ve alçakta Yak-1'in gerisinde, viril eğilimli.
    id: 'mig3', name: 'Mikoyan-Gurevich MiG-3', abbr: 'MiG-3', origin: 'Sovyetler Birliği', year: 1941,
    generation: 'P1', role: 'fighter', model: 'mig3',
    description: 'Yüksek irtifa önleme avcısı: 7–8 km’de savaşın başındaki en hızlı avcılardan, alçakta ise ağır ve yavaştır. Burnunda bir 12,7 mm ve iki ShKAS taşır; dönüşte Yak-1’in gerisindedir.',
    hp: 120, armor: 0.1, crew: 1, engine: inline('Mikulin AM-35A', 883, 7600, { propEff: 0.86, sl: 1.06 }),
    massEmpty: 3000, fuelKg: 350, wingArea: 17.44, span: 10.2, clMax: 1.45, oswald: 0.85, mcrit: 0.72, vneKmh: 720, nMax: 8,
    roll: [85, 300, 320], tactic: 'energy', tailDragger: true, rearView: 0.45,
    guns: [gun('ubt', 1, 300, 'cowl'), gun('mg762', 2, 375, 'cowl')],
    loadouts: [STD],
    buildTime: 125, cruiseAlt: 5000, vmaxKmh: 640, vmaxAlt: 7800,
  },
  {
    // LaGG-3 (1941–42): boş ~2.620 kg, yüklü ~3.100 kg; kanat alanı 17,4 m², açıklık 9,8 m. Gövde ve kanat reçine emdirilmiş "delta"
    // kontrplak; motor Yak-1'inki (M-105PF). ~5.000 m'de ~575 km/sa, 5.000 m'ye ~6 dk, tavan ~9.700 m. Göbekten ShVAK, burunda bir
    // UBS ve iki ShKAS (çizimdeki üç oluk). Yak-1'den ağır: tırmanışta ve dönüşte geride, dalışta sağlam. La-5 bu gövdeden doğdu.
    id: 'lagg3', name: 'Lavochkin-Gorbunov-Gudkov LaGG-3', abbr: 'LaGG-3', origin: 'Sovyetler Birliği', year: 1941,
    generation: 'P1', role: 'fighter', model: 'lagg3',
    description: 'Tümüyle ahşap, sağlam bir avcı: motoru Yak-1’inkidir ama ondan ağırdır, tırmanışta ve dönüşte geride kalır, dalışta hızlanır. Göbekten 20 mm top, burnunda bir 12,7 mm ve iki ShKAS taşır. La-5 bu gövdeden doğdu.',
    hp: 125, armor: 0.1, crew: 1, engine: inline('Klimov M-105PF', 790, 4800, { propEff: 0.81, sl: 1.12 }),
    massEmpty: 2780, fuelKg: 300, wingArea: 17.4, span: 9.8, clMax: 1.45, oswald: 0.84, mcrit: 0.72, vneKmh: 700, nMax: 8,
    roll: [90, 300, 310], tactic: 'turn', tailDragger: true, rearView: 0.5,
    guns: [gun('shvak', 1, 120, 'hub'), gun('ubt', 1, 220, 'cowl'), gun('mg762', 2, 325, 'cowl')],
    loadouts: [STD],
    buildTime: 120, cruiseAlt: 3500, vmaxKmh: 575, vmaxAlt: 5000,
  },
  {
    // La-5FN (1943): LaGG-3 gövdesine Şvetsov ASh-82FN (doğrudan püskürtmeli, kalkışta ~1.850 bg) yıldız motoru; kesik sırtlı arka
    // gövde ve camlı kapak bitişi, kaportanın tepesinde uzun kompresör ağzı. Açıklık 9,8 m, boy 8,67 m, kanat alanı 17,5 m²; boş
    // ~2.600 kg, yüklü ~3.270 kg (oyunun boş ağırlığı kalkış eksi yakıt, La-7 gibi). Deniz seviyesinde ~580 km/sa (zorlamayla),
    // 6.250 m'de ~648 km/sa; 5.000 m'ye ~4,7 dk; tavan ~9.500 m. Kaportada iki ShVAK (170'er mermi). Ahşap kanatta otomatik slatlar.
    // Kanat alanı, Oswald ve yuvarlanma La-7'den biraz geride (varsayım: La-7 aerodinamik olarak temizlenmiş sürüm).
    id: 'la5fn', name: 'Lavochkin La-5FN', abbr: 'La-5FN', origin: 'Sovyetler Birliği', year: 1943,
    generation: 'P2', role: 'fighter', model: 'la5fn',
    description: 'LaGG-3’ün ahşap gövdesine güçlü bir yıldız motor takılarak doğan Sovyet avcısı: alçakta hızlı ve çabuk tırmanır, dalışta sağlamdır. Kaportasında iki 20 mm ShVAK topu vardır.',
    hp: 150, armor: 0.15, crew: 1, engine: radial('Shvetsov ASh-82FN', 1150, 4600, { propEff: 0.7, sl: 1.2, wep: 1.06 }),
    massEmpty: 2930, fuelKg: 340, wingArea: 17.5, span: 9.8, clMax: 1.38, oswald: 0.92, mcrit: 0.72, vneKmh: 720, nMax: 8,
    roll: [110, 360, 400], tactic: 'energy', tailDragger: true, rearView: 0.55,
    guns: [gun('shvak', 2, 170, 'cowl')],
    loadouts: [STD],
    buildTime: 140, cruiseAlt: 4000, vmaxKmh: 648, vmaxAlt: 6250,
  },
  {
    // Yak-9P (1946): Yak-9U'nun tümüyle metal kanatlı, üç toplu sürümü. Klimov VK-107A (kalkışta 1.650 bg, ~4.500 m'de ~1.500);
    // kanat alanı 17,15 m², açıklık 9,74 m, boy 8,55 m; boş ~2.700 kg, yüklü ~3.300 kg; 5.000 m'de ~660 km/sa, deniz seviyesinde
    // ~575; tavan ~10.600 m. Göbekte B-20M, kaportada iki B-20S. Mermi sayıları ve yakıt varsayım; boş ağırlık 2.950 kg (donanımla), belgelenen tırmanışa (5.000 m'ye ~4,5 dk) göre.
    id: 'yak9p', name: 'Yakovlev Yak-9P', abbr: 'Yak-9P', origin: 'Sovyetler Birliği', year: 1946,
    generation: 'P2', role: 'fighter', model: 'yak9',
    description: 'Yak-9 ailesinin son ve en güçlü üyesi: VK-107A motoru ve tümüyle metal kanadıyla alçakta ve orta irtifada çok hızlıdır. Üç 20 mm topu vardır; göbekte bir, kaportada iki.',
    hp: 140, armor: 0.15, crew: 1, engine: inline('Klimov VK-107A', 1100, 5000, { propEff: 0.74, sl: 1.1 }),
    massEmpty: 2950, fuelKg: 320, wingArea: 17.15, span: 9.74, clMax: 1.45, oswald: 0.92, mcrit: 0.74, vneKmh: 750, nMax: 8,
    roll: [110, 360, 380], tactic: 'turn', tailDragger: true, rearView: 0.6,
    guns: [gun('b20', 1, 120, 'hub'), gun('b20', 2, 150, 'cowl')],
    loadouts: [STD],
    buildTime: 150, cruiseAlt: 4000, vmaxKmh: 660, vmaxAlt: 5000,
  },
  {
    // Su-9 ("K" uçağı, 1946; Gordon, Early Soviet Jet Fighters s. 115–120; Shavrov): Suhoy'un ilk jet avcısı, yalnız deneme uçağı
    // (kaynaklar bir ya da iki örnek der), seriye girmedi. 5.000 m'ye 4,2 dk (ru.wikipedia; oyunda 4,6). İki RD-10 (Jumo 004B kopyası, 8,8 kN); açıklık 11,2 m, boy 10,546 m, kanat alanı 20,2 m²; boş 4.060 kg,
    // normal kalkış 5.890 kg, yakıt 1.350 kg (oyunun boş ağırlığı kalkış eksi yakıt); 885 km/sa (Gordon: 8.000 m'de; ru.wikipedia:
    // 5.000 m'de, yerde 847; oyunda yerde 866, 5–6 km'de 885), tavan 12.800 m,
    // menzil 1.200 km. Burunda N-37 (40 mermi) ve iki NS-23 (100'er). Hidrolik destekli kanatçıklar, fırlatma koltuğu.
    // Burun altına 2 × FAB-250 ya da 1 × FAB-500 asılabilir; o zaman N-37 sökülür.
    id: 'su9', name: 'Sukhoi Su-9 (1946)', abbr: 'Su-9', origin: 'Sovyetler Birliği', year: 1946,
    generation: 'J1', role: 'fighter', model: 'su9',
    description: 'Suhoy’un ilk jet avcısı: 1946’da uçan çift motorlu prototip; yalnız deneme uçağı olarak yapıldı, seriye girmedi. Me 262’ye benzer ama düz kanatlıdır. Burnunda bir 37 mm ve iki 23 mm top; RD-10 motorları yavaş açılır.',
    hp: 165, armor: 0.14, crew: 1, engine: jet('2 × RD-10', 8.8, { count: 2, spool: 10, tsfc: 0.14 }),
    massEmpty: 4540, fuelKg: 1350, wingArea: 20.2, span: 11.2, clMax: 1.3, mcrit: 0.72, mdd: 0.805, cdWave: 0.08, machTuck: 0.45, vneKmh: 940, nMax: 7,
    roll: [85, 470, 460], tactic: 'energy', tailDragger: false, rearView: 0.65,
    guns: [gun('n37', 1, 40, 'nose'), gun('ns23', 2, 100, 'nose')],
    loadouts: [STD],
    dive: { diveAngle: 35, releaseAlt: 900 },
    buildTime: 220, cruiseAlt: 7000, vmaxKmh: 885, vmaxAlt: 5000,
  },
  {
    // MiG-9 (I-300, 1946; Gordon, Early Soviet Jet Fighters; en.wikipedia "Mikoyan-Gurevich MiG-9"): MiG'in ilk jet avcısı,
    // 24 Nisan 1946'da Yak-15 ile aynı gün uçtu (anlatılana göre önce kimin kalkacağı yazı turayla seçildi). 1946–48 arası 610 yapıldı, 1948'de hizmete girdi.
    // İki RD-20 (BMW 003A kopyası, 7,8 kN); açıklık 10 m, boy 9,75 m, kanat alanı 18,2 m²; boş 3.283 kg, kalkış 4.860 kg, yakıt
    // 1.625 l (~1.300 kg; oyunun boş ağırlığı kalkış eksi yakıt). 864 km/sa yerde, 910 km/sa 4.500 m'de; tavan 13.000 m;
    // menzil 800 km; +6 g. Burunda N-37 (40 mermi) ve iki NS-23 (80'er). Yüksekte topların gazı motorlara girip söndürüyordu.
    id: 'mig9', name: 'Mikoyan-Gurevich MiG-9', abbr: 'MiG-9', origin: 'Sovyetler Birliği', year: 1946,
    generation: 'J1', role: 'fighter', model: 'mig9',
    description: 'MiG’in ilk jet avcısı: 1946’da Yak-15 ile aynı gün uçtu, 610 tane yapıldı. İki RD-20 motoru gövdenin altında yan yana; burnunda bir 37 mm ve iki 23 mm top. Hızlıdır ama motorları yavaş açılır.',
    hp: 150, armor: 0.12, crew: 1, engine: jet('2 × RD-20', 7.8, { count: 2, spool: 11, tsfc: 0.14 }),
    massEmpty: 3560, fuelKg: 1300, wingArea: 18.2, span: 10, clMax: 1.3, mcrit: 0.73, mdd: 0.81, cdWave: 0.08, machTuck: 0.45, vneKmh: 950, nMax: 6,
    roll: [80, 440, 430], tactic: 'energy', tailDragger: false, rearView: 0.6,
    guns: [gun('n37', 1, 40, 'nose'), gun('ns23', 2, 80, 'nose')],
    loadouts: [STD],
    buildTime: 210, cruiseAlt: 7000, vmaxKmh: 910, vmaxAlt: 4500,
  },
  {
    id: 'yak3', name: 'Yakovlev Yak-3', abbr: 'Yak-3', origin: 'Sovyetler Birliği', year: 1944,
    generation: 'P2', role: 'fighter', model: 'yak3',
    description: 'Savaşın en hafif ve en çevik avcılarından: alçak ve orta irtifada Bf 109 G ile Fw 190’ı geride bırakır. Tek 20 mm top ve iki 12,7 mm; menzili kısa.',
    hp: 125, armor: 0.15, crew: 1, engine: inline('Klimov VK-105PF2', 900, 2200, { propEff: 0.766, sl: 1.07, floatCarb: 1 }),
    massEmpty: 2400, fuelKg: 290, wingArea: 14.85, span: 9.2, clMax: 1.55, oswald: 0.95, mcrit: 0.74, vneKmh: 750, nMax: 8,
    roll: [130, 380, 400], tactic: 'turn', tailDragger: true, rearView: 0.6,
    guns: [gun('shvak', 1, 120, 'hub'), gun('ubt', 2, 150, 'cowl')],
    loadouts: [STD],
    buildTime: 140, cruiseAlt: 3500, vmaxKmh: 646, vmaxAlt: 4100,
  },
  {
    id: 'la7', name: 'Lavochkin La-7', abbr: 'La-7', origin: 'Sovyetler Birliği', year: 1944,
    generation: 'P2', role: 'fighter', model: 'la7',
    description: 'Güçlü radyal motorlu, alçakta çok hızlı ve çabuk tırmanan Sovyet avcısı. İki 20 mm top; en başarılı Sovyet asları bu uçakla uçtu.',
    hp: 150, armor: 0.15, crew: 1, engine: radial('Shvetsov ASh-82FN', 1150, 4600, { propEff: 0.7, sl: 1.2, wep: 1.06 }),
    massEmpty: 2925, fuelKg: 340, wingArea: 17.59, span: 9.8, clMax: 1.33, oswald: 0.95, mcrit: 0.73, vneKmh: 760, nMax: 8,
    roll: [120, 380, 420], tactic: 'energy', tailDragger: true, rearView: 0.55,
    guns: [gun('shvak', 2, 200, 'cowl')],
    loadouts: [STD],
    buildTime: 150, cruiseAlt: 4000, vmaxKmh: 661, vmaxAlt: 6000,
  },
  {
    id: 'p38j', name: 'Lockheed P-38J Lightning', abbr: 'P-38J', origin: 'ABD', year: 1943,
    generation: 'P2', role: 'fighter', model: 'p38',
    description: 'Çift kuyruk kirişli, turbo süperşarjlı iki motorlu avcı: burunda toplanmış ateş, çok uzun menzil, yüksekte hızlı. Ağır yuvarlanır; hızlı dalışta sıkıştırılabilirlik kumandayı kilitler.',
    hp: 230, armor: 0.2, crew: 1, engine: inline('2 × Allison V-1710-89/91', 1060, 8000, { count: 2, twoStage: true, wep: 1.1, propEff: 0.92, sl: 1.0 }),
    massEmpty: 6820, fuelKg: 1120, wingArea: 30.4, span: 15.85, clMax: 1.75, oswald: 0.95, mcrit: 0.65, machTuck: 0.6, vneKmh: 760, nMax: 6.5,
    roll: [70, 360, 380], tactic: 'energy', tailDragger: false, rearView: 0.5, gOnset: 5,
    guns: [gun('hisp', 1, 150, 'nose'), gun('mg127', 4, 500, 'nose')],
    loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 230, cruiseAlt: 7000, vmaxKmh: 667, vmaxAlt: 7600,
  },
  {
    // F4F-4 Wildcat (1942): Grumman'ın katlanır kanatlı (Sto-Wing) deniz avcısı. R-1830-86 çift sıra yıldız motor, iki kademeli iki
    // hızlı kompresör (kalkışta 1.200 bg). Açıklık 11,58 m, boy 8,76 m, kanat alanı 24,15 m²; normal avcı ağırlığı 3.368 kg
    // (7.426 lb), iç yakıt 110 gal (~300 kg). Deniz seviyesinde 443 km/sa, 5.900 m'de 512 km/sa; deniz seviyesinde 1.920 ft/dk,
    // 6.100 m'ye 12,7 dk; tavan 10.600 m (Grumman raporu 1471C). Oyunda: 445 km/sa deniz seviyesinde, 511 km/sa 5.900 m'de, 9,6 m/s,
    // 3.000 m'ye 5,5 dk, 6.100 m'ye 11,7 dk (motor gücü yüksekte ~1.050 bg; pervane verimi tırmanışa göre). Kanatta altı 12,7 mm, 240'ar mermi. Pilot zırhı ve kendinden
    // sızdırmaz depolar. Yuvarlanma ve tutunma varsayım (F6F'e yakın, ağır kanatçıklar).
    id: 'f4f4', name: 'Grumman F4F-4 Wildcat', abbr: 'F4F-4', origin: 'ABD', year: 1942,
    generation: 'P2', role: 'fighter', model: 'f4f',
    description: 'Tıknaz, çok sağlam Grumman deniz avcısı: Sıfır’dan yavaş döner ve yavaş tırmanır, ama zırhı ve kendinden sızdırmaz depolarıyla ağır hasarı atlatır. Katlanır kanadında altı 12,7 mm makineli vardır.',
    hp: 190, armor: 0.26, crew: 1, engine: radial('Pratt & Whitney R-1830-86', 780, 5900, { twoStage: true, propEff: 0.64, sl: 1.15 }),
    massEmpty: 3070, fuelKg: 300, wingArea: 24.15, span: 11.58, clMax: 1.55, oswald: 0.85, mcrit: 0.68, vneKmh: 740, nMax: 7.5,
    roll: [85, 330, 380], tactic: 'energy', tailDragger: true, rearView: 0.45,
    guns: [gun('mg127', 6, 240, 'wing', 2.15)],
    loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 800 },
    buildTime: 130, cruiseAlt: 4500, vmaxKmh: 512, vmaxAlt: 5900,
  },
  {
    id: 'f6f5', name: 'Grumman F6F-5 Hellcat', abbr: 'F6F-5', origin: 'ABD', year: 1944,
    generation: 'P2', role: 'fighter', model: 'f6f',
    description: 'Büyük kanatlı, çok sağlam deniz avcısı: Pasifik’te en çok düşürme yapan Amerikan uçağı. İyi döner, pilotunu korur; altı 12,7 mm, bomba ve roket taşır.',
    hp: 220, armor: 0.28, crew: 1, engine: radial('Pratt & Whitney R-2800-10W', 1490, 6000, { twoStage: true, wep: 1.12, propEff: 0.856, sl: 1.0 }),
    massEmpty: 5030, fuelKg: 680, wingArea: 31.0, span: 13.06, clMax: 1.7, oswald: 0.91, mcrit: 0.7, vneKmh: 760, nMax: 7.5,
    roll: [90, 380, 400], tactic: 'turn', tailDragger: true, rearView: 0.55,
    guns: [gun('mg127', 6, 400, 'wing', 2.7)],
    loadouts: [STD],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 180, cruiseAlt: 6000, vmaxKmh: 629, vmaxAlt: 7100,
  },
  {
    id: 'lancaster', name: 'Avro Lancaster B.I', abbr: 'Lancaster', origin: 'Birleşik Krallık', year: 1942,
    generation: 'P2', role: 'bomber', model: 'lancaster',
    description: 'Dört Merlin motorlu ağır gece bombardıman uçağı: 6 tonu aşan bomba bölmesiyle çağının en büyük yükü. Savunması yalnız 7,7 mm makinelilerden; altı korumasız.',
    hp: 900, armor: 0.15, crew: 7, engine: inline('4 × Rolls-Royce Merlin XX', 900, 3800, { count: 4, propEff: 0.7, sl: 1.05 }),
    massEmpty: 16900, fuelKg: 7000, wingArea: 120.5, span: 31.09, clMax: 1.45, oswald: 0.8, mcrit: 0.58, vneKmh: 580, nMax: 3,
    roll: [18, 280, 280], tactic: 'turn', tailDragger: true, gOnset: 2, visualRange: 6000,
    guns: [],
    turrets: [
      turret('Burun (FN5, çift)', [0, 0.4, 10.75], 0, 60, [-40, 40], gun('mg77', 2, 1000), true),
      turret('Sırt (FN50, çift)', [0, 1.5, -3.3], 180, 175, [3, 80], gun('mg77', 2, 1000), true),
      turret('Kuyruk (FN20, dörtlü)', [0, 0.55, -10.9], 180, 45, [-45, 45], gun('mg77', 4, 2500), true),
    ],
    loadouts: [bombs('lb1000x14', '14 × 1000 lb', BOMBS.lb1000, 14, 0)],
    buildTime: 420, cruiseAlt: 6000, vmaxKmh: 454, vmaxAlt: 5600,
  },
  {
    id: 'mosquito', name: 'de Havilland Mosquito FB Mk VI', abbr: 'Mosquito', origin: 'Birleşik Krallık', year: 1943,
    generation: 'P2', role: 'attacker', model: 'mosquito',
    description: '“Ahşap mucize”: iki Merlinli, çok hızlı avcı-bombardıman. Burnunda dört 20 mm top ve dört makineli; bomba bölmesi ve kanat altında bomba ya da roket. Savunma silahı yok, hızına güvenir.',
    hp: 320, armor: 0.1, crew: 2, engine: inline('2 × Rolls-Royce Merlin 25', 1100, 2800, { count: 2, propEff: 0.7, sl: 1.1 }),
    massEmpty: 6490, fuelKg: 1500, wingArea: 42.18, span: 16.52, clMax: 1.4, oswald: 0.8, mcrit: 0.65, vneKmh: 680, nMax: 6,
    roll: [70, 360, 380], tactic: 'energy', tailDragger: true, gOnset: 4.5,
    guns: [gun('hisp', 4, 150, 'nose'), gun('mg77', 4, 750, 'nose')],
    loadouts: [STD],
    buildTime: 250, cruiseAlt: 4500, vmaxKmh: 608, vmaxAlt: 4300,
  },
  {
    // de Havilland DH.103 Hornet F.3 (Wikipedia "de Havilland Hornet"; military.cz "Hornet"; BAE Systems Heritage "de Havilland
    // DH.103 Hornet"; airpages "DH.103 Hornet"): iki Rolls-Royce Merlin 130/131 (karşılıklı döner; kalkışta 1.670 bg, irtifada
    // en çok 2.030 bg, kimi kaynakta 2.070 bg), iki kademeli süperşarj; açıklık 13,72 m, boy 11,18 m, yükseklik 4,32 m, alan
    // 33,54 m² (361 ft²); boş 5.842 kg, en çok 9.480 kg (20.900 lb, dış yüklerle); 6.700 m'de 760 km/sa (472 mph / 22.000 ft),
    // tavan 11.430 m (37.500 ft), tırmanış 20 m/sn (4.000 ft/dk). Burnun altında 4 × 20 mm Hispano Mk V; F.3: kanat altında
    // 2 × 1000 lb bomba ya da iki 200 galonluk tank, sekiz RP-3 roketi. Varsayımlar: iç yakıt 432 galon (~1.430 kg), normal kalkış
    // ~7.680 kg (boş + pilot, cephane, yağ + iç yakıt), top başına 190 mermi, kritik irtifa 6.700 m (en hızlı olduğu irtifa),
    // deniz seviyesi gücü oranı 0,96 (kalkış gücü 1.670 bg); yatış tepe hızı P-51D ve Spitfire XIV'ünki kadar (BAE: "yüksek yatış hızı").
    id: 'hornet3', name: 'de Havilland Hornet F.3', abbr: 'Hornet', origin: 'Birleşik Krallık', year: 1947,
    generation: 'P2', role: 'fighter', model: 'hornet',
    description: 'Mosquito’nun ardından gelen tek kişilik, çift motorlu uzun menzilli avcı: en hızlı pervaneli avcılardan biri, 6.700 m’de 760 km/sa. Karşılıklı dönen Merlin’ler sayesinde kalkışta yana çekmez; çift motora göre çevik, ama tek motorlu avcılarla uzun dönüşe girmemeli. Burnunun altında dört 20 mm top; kanat altında iki 1000 lb bomba ya da sekiz RP-3 roketi taşır.',
    hp: 220, armor: 0.12, crew: 1, engine: inline('2 × Rolls-Royce Merlin 130/131', 1300, 6700, { count: 2, twoStage: true, wep: 1.1, propEff: 0.83, sl: 0.96 }),
    massEmpty: 6250, fuelKg: 1430, wingArea: 33.54, span: 13.72, clMax: 1.4, oswald: 0.8, mcrit: 0.74, vneKmh: 800, nMax: 7,
    roll: [100, 400, 430], tactic: 'energy', tailDragger: true, rearView: 0.7,
    guns: [gun('hisp', 4, 190, 'nose')],
    loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 800 },
    buildTime: 210, cruiseAlt: 6000, vmaxKmh: 760, vmaxAlt: 6700,
  },
  {
    // Handley Page Halifax B Mk III (Wikipedia "Handley Page Halifax"; military.cz "Handley Page Halifax"): dört Bristol Hercules
    // XVI (kalkışta 1.615 bg), açıklık 31,6 m (uzun, yuvarlak kanat uçlarıyla), boy 21,82 m, alan 118,45 m²; boş 17.345 kg, en çok
    // 29.484 kg; 4.115 m'de 454 km/sa (282 mph / 13.500 ft), tavan 7.315 m. Burunda Vickers K, sırtta Boulton Paul A, kuyrukta
    // Boulton Paul E taretleri (dörder .303 Browning). Bölme: gövdede altı hücre, iç kanatlarda üçer hücre (en büyük bomba 2.000 lb).
    // Varsayımlar: iç yakıt 1.882 galon (~6.100 kg; Mk II'nin değeri), kritik irtifa 4.115 m (en hızlı olduğu irtifa) ve kalkış
    // gücü oranı 1,1, taret mermileri Lancaster'ınki gibi, Vickers K'ya 400 mermi (dört şarjör).
    id: 'halifax3', name: 'Handley Page Halifax B Mk III', abbr: 'Halifax III', origin: 'Birleşik Krallık', year: 1943,
    generation: 'P2', role: 'bomber', model: 'halifax',
    description: 'Handley Page’in dört motorlu ağır gece bombardıman uçağı. B Mk III’te Merlin’lerin yerine Hercules yıldız motorları geldi; dikdörtgen dikey kuyrukları, pleksiglas burnu ve uzun kanat uçlarıyla başarımı Lancaster’a yetişti, ama daha az bomba taşır: gövdede altı, kanat köklerinde altı bomba hücresi. Burnunda tek Vickers K, sırt ve kuyruk taretlerinde dörder 7,7 mm makineli; altı korumasız.',
    hp: 900, armor: 0.15, crew: 7, engine: radial('4 × Bristol Hercules XVI', 1090, 4115, { count: 4, propEff: 0.7, sl: 1.1 }),
    massEmpty: 17800, fuelKg: 6100, wingArea: 118.45, span: 31.6, clMax: 1.45, oswald: 0.8, mcrit: 0.58, vneKmh: 580, nMax: 3,
    roll: [18, 280, 280], tactic: 'turn', tailDragger: true, gOnset: 2, visualRange: 6000,
    guns: [],
    turrets: [
      turret('Burun (Vickers K)', [0, -0.12, 8.6], 0, 45, [-45, 25], gun('vgo', 1, 400)),
      turret('Sırt (Boulton Paul A, dörtlü)', [0, 1.95, -3.37], 180, 175, [3, 80], gun('mg77', 4, 1000), true),
      turret('Kuyruk (Boulton Paul E, dörtlü)', [0, 1.3, -12.62], 180, 45, [-45, 45], gun('mg77', 4, 2500), true),
    ],
    loadouts: [bombs('gp', '6 × 1000 lb + 6 × 500 lb', BOMBS.lb1000, 6, 0)],
    buildTime: 400, cruiseAlt: 6000, vmaxKmh: 454, vmaxAlt: 4115,
  },
  // ============================================================ Son pervaneliler (jet dönemiyle aynı yıllar)
  {
    id: 'seafury', name: 'Hawker Sea Fury FB.11', abbr: 'Sea Fury', origin: 'Birleşik Krallık', year: 1947,
    generation: 'P2', role: 'fighter', model: 'seafury',
    description: 'Pervaneli avcıların son ve en hızlılarından: 2480 bg Centaurus radyal motor, dört 20 mm top. Kore’de bir MiG-15 bile düşürdü. Bomba ve 12 roketle avcı-bombardıman.',
    hp: 190, armor: 0.2, crew: 1, engine: radial('Bristol Centaurus XVIII', 1850, 5500, { twoStage: true, wep: 1.08, propEff: 0.841, sl: 1.0 }),
    massEmpty: 5000, fuelKg: 520, wingArea: 26.0, span: 11.7, clMax: 1.67, oswald: 0.95, mcrit: 0.76, vneKmh: 850, nMax: 8,
    roll: [120, 420, 470], tactic: 'turn', tailDragger: true, rearView: 0.65,
    guns: [gun('hisp', 4, 145, 'wing', 2.3)],
    loadouts: [STD],
    dive: { diveAngle: 50, releaseAlt: 800 },
    buildTime: 190, cruiseAlt: 6000, vmaxKmh: 740, vmaxAlt: 5500,
  },
  {
    id: 'f8f', name: 'Grumman F8F-1 Bearcat', abbr: 'F8F-1', origin: 'ABD', year: 1945,
    generation: 'P2', role: 'fighter', model: 'f8f',
    description: 'Mümkün olan en küçük gövdeye en büyük motor: tırmanışı ilk jetlerle yarışır. Çok çevik ama menzili kısa; dört 12,7 mm makineli.',
    hp: 150, armor: 0.15, crew: 1, engine: radial('Pratt & Whitney R-2800-34W', 1566, 5300, { twoStage: true, wep: 1.2, propEff: 0.825, sl: 1.05 }),
    massEmpty: 3700, fuelKg: 505, wingArea: 22.67, span: 10.92, clMax: 1.41, oswald: 0.95, mcrit: 0.74, vneKmh: 800, nMax: 7.5,
    roll: [130, 420, 450], tactic: 'energy', tailDragger: true, rearView: 0.7,
    guns: [gun('mg127', 4, 300, 'wing', 2.4)],
    loadouts: [STD],
    buildTime: 160, cruiseAlt: 6000, vmaxKmh: 678, vmaxAlt: 6000,
  },
  {
    id: 'f4u4', name: 'Vought F4U-4 Corsair', abbr: 'F4U-4', origin: 'ABD', year: 1945,
    generation: 'P2', role: 'fighter', model: 'f4u',
    description: 'Ters martı kanatlı, uzun burunlu avcı-bombardıman. Hızlı, dayanıklı, çok yük taşır: Kore’de yakın hava desteğinin bel kemiği. Altı 12,7 mm makineli.',
    hp: 210, armor: 0.25, crew: 1, engine: radial('Pratt & Whitney R-2800-18W', 1566, 7000, { twoStage: true, wep: 1.17, propEff: 0.92, sl: 1.0 }),
    massEmpty: 4900, fuelKg: 640, wingArea: 29.17, span: 12.5, clMax: 1.48, oswald: 0.8, mcrit: 0.73, vneKmh: 830, nMax: 7.5,
    roll: [100, 420, 470], tactic: 'energy', tailDragger: true, rearView: 0.6,
    guns: [gun('mg127', 6, 400, 'wing', 2.9)],
    loadouts: [STD],
    dive: { diveAngle: 55, releaseAlt: 800 },
    buildTime: 190, cruiseAlt: 6500, vmaxKmh: 718, vmaxAlt: 7900,
  },
  {
    id: 'ad4', name: 'Douglas AD-4 Skyraider', abbr: 'AD-4', origin: 'ABD', year: 1949,
    generation: 'P2', role: 'diveBomber', model: 'ad4',
    description: 'Jet çağında yapılmış pervaneli pike ve taarruz uçağı: 15 askıda 3600 kg yük, dört 20 mm top, saatlerce hedef üstünde kalır. Yavaş ama çok dayanıklı.',
    hp: 320, armor: 0.35, crew: 1, engine: radial('Wright R-3350-26WA', 2013, 2500, { propEff: 0.7, sl: 1.05 }),
    massEmpty: 5430, fuelKg: 1035, wingArea: 37.2, span: 15.25, clMax: 1.55, oswald: 0.8, mcrit: 0.6, vneKmh: 650, nMax: 7,
    roll: [70, 350, 350], tactic: 'turn', tailDragger: true, diveBrakes: true, gOnset: 4.5,
    guns: [gun('hisp', 4, 200, 'wing', 2.9)],
    loadouts: [STD],
    dive: { diveAngle: 65, releaseAlt: 700 },
    buildTime: 210, cruiseAlt: 3500, vmaxKmh: 518, vmaxAlt: 5500,
  },
  {
    // A-20G Havoc (G-20 ve sonrası, 1943–44): Douglas'ın taarruz bombardıman uçağı; camsız silah burnunda altı 12,7 mm, elektrikli
    // sırt taretinde iki 12,7 mm, karın tünelinde bir 12,7 mm. 2 × Wright R-2600-23 Twin Cyclone (kalkışta 1.600 bg). Açıklık 18,68 m,
    // boy 14,63 m, kanat alanı 43,1 m²; boş 7.272 kg, yüklü 10.944 kg; iç yakıt 400 gal (~1.090 kg). 3.300 m'de 510 km/sa, 4.400 m'de
    // 523 km/sa; 2.000 ft/dk, 3.000 m'ye 8 dk 48 sn (yüklü); tavan 7.200 m (Wikipedia, A-20G-20-DO). Bomba: bölmede 2.000 lb, kanat
    // altında 4 × 500 lb (toplam 4.000 lb). Varsayım: zırh ve dayanıklılık A-26B'ye yakın (pilot zırhı, sızdırmaz depolar), yuvarlanma
    // ve tutunma iki motorlu taarruz uçaklarından (pilotlar çevikliğini avcıya benzetir); burun silahı başına 350 mermi. Pervane
    // verimi (0,6) tırmanış verisine göre ayarlandı (bombasız 8,4 m/sn); tavan öteki bombardıman uçaklarında olduğu gibi ayarlanmadı.
    id: 'a20g', name: 'Douglas A-20G Havoc', abbr: 'A-20G', origin: 'ABD', year: 1943,
    generation: 'P2', role: 'attacker', model: 'a20',
    description: 'Hızlı ve çevik iki motorlu taarruz uçağı: camsız burnundaki altı 12,7 mm makineliyle alçaktan tarar, bölmesinde ve kanat altında bomba taşır; arkayı elektrikli sırt tareti ve karın tüneli korur.',
    hp: 460, armor: 0.25, crew: 3, engine: radial('2 × Wright R-2600-23', 1100, 4300, { count: 2, propEff: 0.55, sl: 1.05 }),
    massEmpty: 7272, fuelKg: 1090, wingArea: 43.1, span: 18.68, clMax: 1.45, oswald: 0.8, mcrit: 0.62, vneKmh: 640, nMax: 5,
    roll: [55, 330, 330], tactic: 'turn', tailDragger: false, gOnset: 3,
    guns: [gun('mg127', 6, 350, 'nose')],
    turrets: [
      turret('Sırt taret (çift)', [0, 0.95, -2.98], 0, 180, [3, 85], gun('mg127', 2, 400), true),
      turret('Karın (geriye)', [0, -0.9, -3.6], 180, 35, [-60, -5], gun('mg127', 1, 400)),
    ],
    loadouts: [STD],
    buildTime: 250, cruiseAlt: 3000, vmaxKmh: 523, vmaxAlt: 4400,
  },
  {
    id: 'a26b', name: 'Douglas A-26B Invader', abbr: 'A-26B', origin: 'ABD', year: 1944,
    generation: 'P2', role: 'attacker', model: 'a26',
    description: 'Hızlı iki motorlu taarruz bombardıman uçağı: burnunda sekiz 12,7 mm makineli, iç bölmede 1800 kg bomba, kanat altında roket; uzaktan kumandalı sırt ve karın taretleri.',
    hp: 520, armor: 0.25, crew: 3, engine: radial('2 × Pratt & Whitney R-2800-79', 1491, 3500, { count: 2, wep: 1.1, propEff: 0.7, sl: 1.0 }),
    massEmpty: 10365, fuelKg: 2100, wingArea: 50.17, span: 21.34, clMax: 1.45, oswald: 0.8, mcrit: 0.62, vneKmh: 680, nMax: 4.5,
    roll: [45, 320, 330], tactic: 'turn', tailDragger: false, gOnset: 3,
    guns: [gun('mg127', 8, 350, 'nose')],
    turrets: [
      turret('Sırt (uzaktan, çift)', [0, 0.95, -0.6], 0, 180, [3, 85], gun('mg127', 2, 500), true),
      turret('Karın (uzaktan, çift)', [0, -0.69, -2.88], 180, 70, [-80, -3], gun('mg127', 2, 500), true),
    ],
    loadouts: [STD],
    buildTime: 280, cruiseAlt: 3000, vmaxKmh: 571, vmaxAlt: 4600,
  },
  {
    id: 'b29', name: 'Boeing B-29A Superfortress', abbr: 'B-29', origin: 'ABD', year: 1945,
    generation: 'P2', role: 'bomber', model: 'b29',
    description: 'Basınçlı kabinli dev stratejik bombardıman uçağı: 9 km’nin üstünden 9 tona kadar bomba, merkezi atış kontrollü uzaktan kumandalı taretler. Pervaneli dönemin zirvesi.',
    hp: 1300, armor: 0.2, crew: 11, engine: radial('4 × Wright R-3350-23', 1640, 9000, { count: 4, twoStage: true, propEff: 0.7, sl: 1.0 }),
    massEmpty: 33800, fuelKg: 9000, wingArea: 161.3, span: 43.05, clMax: 1.6, oswald: 0.8, mcrit: 0.6, vneKmh: 520, nMax: 3,
    roll: [15, 280, 280], tactic: 'turn', tailDragger: false, gOnset: 1.8, visualRange: 6500,
    guns: [],
    turrets: [
      // Yerler yeni modelden (2026-12-31); B-29A'nın ön sırt taretinde dört makineli
      turret('Ön sırt (dörtlü)', [0, 1.6, 10.45], 0, 180, [3, 85], gun('mg127', 4, 500), true),
      turret('Arka sırt (çift)', [0, 1.55, -3.72], 180, 180, [3, 85], gun('mg127', 2, 500), true),
      turret('Ön karın (çift)', [0, -1.6, 9.67], 0, 180, [-85, -3], gun('mg127', 2, 500), true),
      turret('Arka karın (çift)', [0, -0.4, -9.07], 180, 180, [-85, -3], gun('mg127', 2, 500), true),
      turret('Kuyruk (çift)', [0, 1.09, -14.86], 180, 40, [-35, 35], gun('mg127', 2, 500), true),
    ],
    loadouts: [STD],
    buildTime: 600, cruiseAlt: 8500, vmaxKmh: 574, vmaxAlt: 7600,
  },
  {
    // Tu-4 (en wikipedia): B-29'un Sovyet kopyası; ilk uçuş 19 Mayıs 1947, 1949'da hizmette. Boş 36.850, normal 47.850, azami 63.600 kg; açıklık
    // 43,05, boy 30,18 m, kanat 161,7 m². Dört Shvetsov ASh-73TK (kalkışta 2.400 bg, 1.790 kW). 10.250 m'de 558 km/sa, tavan 11.200 m, menzil
    // 5.400 km; 1.000 m'de 4,6 m/sn, 5.000 m'ye 18,2 dk. Beş tarette on NR-23 (ru wikipedia: 32. seriden sonra PV-23 düzeni), 6 × 1.000 kg'a dek bomba. İç yakıt B-29'unki gibi (menzile göre eksiltilmiş yük).
    id: 'tu4', name: 'Tupolev Tu-4', abbr: 'Tu-4', origin: 'Sovyetler Birliği', year: 1949,
    generation: 'P2', role: 'bomber', model: 'tu4',
    description: 'Uzak Doğu’ya zorunlu iniş yapan B-29’ların incelenip birebir kopyalanmasıyla doğan Sovyet stratejik bombardıman uçağı. Basınçlı kabini, uzaktan kumandalı taretleri ve turbo beslemeli dört yıldız motoru vardır; taretlerinde ikişer 23 mm top taşır. İki bölmesinde 6 tona kadar bomba.',
    hp: 1300, armor: 0.2, crew: 11, engine: radial('4 × Shvetsov ASh-73TK', 1790, 9000, { count: 4, twoStage: true, propEff: 0.7, sl: 1.0 }),
    massEmpty: 36850, fuelKg: 9000, wingArea: 161.7, span: 43.05, clMax: 1.6, oswald: 0.8, mcrit: 0.6, vneKmh: 520, nMax: 3,
    roll: [15, 280, 280], tactic: 'turn', tailDragger: false, gOnset: 1.8, visualRange: 6500,
    guns: [],
    turrets: [
      turret('Ön sırt (çift)', [0, 1.6, 10.45], 0, 180, [3, 85], gun('nr23', 2, 300), true),
      turret('Arka sırt (çift)', [0, 1.55, -3.72], 180, 180, [3, 85], gun('nr23', 2, 300), true),
      turret('Ön karın (çift)', [0, -1.6, 9.67], 0, 180, [-85, -3], gun('nr23', 2, 300), true),
      turret('Arka karın (çift)', [0, -0.4, -9.07], 180, 180, [-85, -3], gun('nr23', 2, 300), true),
      turret('Kuyruk (çift)', [0, 1.09, -14.86], 180, 40, [-35, 35], gun('nr23', 2, 300), true),
    ],
    loadouts: [STD],
    buildTime: 600, cruiseAlt: 8500, vmaxKmh: 558, vmaxAlt: 10250,
  },
  // ============================================================ Çeşitlilik: diğer ilk nesil jetler
  {
    // Me 262 A-1a/U4 "Pulkzerstörer": 1945 baharında iki uçak (W.Nr. 111899 ve 170083) burnuna tek 50 mm MK 214 A
    // takılarak denendi, üretime alınmadı. Gövde, kanat ve motorlar A-1a ile aynı. Top ve mermisi dört MK 108'den
    // ~250 kg ağır (MK 214 A 490 kg; kaynaklar 30 mermi verir). Bu sürümün belgelenmiş hızı ve tavanı yok: hız A-1a'nın
    // değeri, tavan aynı motorun irtifa düşüşüyle ve artan ağırlıkla kendiliğinden biraz alçalır.
    id: 'me262u4', name: 'Messerschmitt Me 262 A-1a/U4', abbr: 'Me 262/U4', origin: 'Almanya', year: 1945,
    generation: 'J1', role: 'fighter', model: 'me262u4',
    description: 'Bombardıman avcısı denemesi: burundaki dört topun yerine tek 50 mm MK 214 A. Dakikada 150 mermi atar, 30 mermi taşır; bombardıman kollarına nişancıların menzili dışından ateş açar. Avcıya isabet ettirmesi zordur.',
    hp: 165, armor: 0.12, crew: 1, engine: jet('2 × Junkers Jumo 004B', 8.8, { count: 2, spool: 10, tsfc: 0.14 }),
    massEmpty: 4750, fuelKg: 1950, wingArea: 21.7, span: 12.65, clMax: 1.3, mcrit: 0.8, cdWave: 0.08, machTuck: 0.45, vneKmh: 950, nMax: 7,
    roll: [80, 450, 420], tactic: 'energy', tailDragger: false, rearView: 0.45,
    guns: [gun('mk214', 1, 30, 'nose')], loadouts: [STD],
    buildTime: 240, cruiseAlt: 7000, vmaxKmh: 870, vmaxAlt: 7000, lapseOf: 'me262',
  },
  {
    id: 'he162', name: 'Heinkel He 162 A-2 Salamander', abbr: 'He 162', origin: 'Almanya', year: 1945,
    generation: 'J1', role: 'fighter', model: 'he162',
    description: '“Halk avcısı”: 90 günde tasarlanıp üretilen, sırtında tek motorlu, küçük ahşap kanatlı jet. Hızlı ve çevik ama yakıtı yarım saat yeter; motoru hassas, uçuşu affetmez.',
    hp: 110, armor: 0.08, crew: 1, engine: jet('BMW 003E-1', 7.8, { spool: 9, tsfc: 0.14 }),
    massEmpty: 2245, fuelKg: 555, wingArea: 14.5, span: 7.2, clMax: 1.2, mcrit: 0.76, cdWave: 0.08, machTuck: 0.4, vneKmh: 900, nMax: 6.5,
    roll: [110, 450, 450], tactic: 'energy', tailDragger: false, rearView: 0.4,
    guns: [gun('mg151', 2, 120, 'nose')],
    loadouts: [STD],
    buildTime: 150, cruiseAlt: 6000, vmaxKmh: 790, vmaxAlt: 6000,
  },
  {
    id: 'f80c', name: 'Lockheed F-80C Shooting Star', abbr: 'F-80C', origin: 'ABD', year: 1948,
    generation: 'J1', role: 'fighter', model: 'p80',
    description: 'Amerika’nın ilk hizmete giren jet avcısı. Kore’de MiG-15’le karşılaşınca yerini F-86’ya bırakıp avcı-bombardıman oldu: uç tankları, bomba ve roketle yakın hava desteği.',
    hp: 175, armor: 0.15, crew: 1, engine: jet('Allison J33-A-35', 20.5, { spool: 6, tsfc: 0.12 }),
    massEmpty: 4200, fuelKg: 1300, wingArea: 22.07, span: 11.81, clMax: 1.2, mcrit: 0.78, cdWave: 0.07, machTuck: 0.35, vneKmh: 980, nMax: 7.33,
    roll: [120, 450, 450], tactic: 'energy', tailDragger: false, rearView: 0.6,
    guns: [gun('mg127', 6, 300, 'nose')],
    loadouts: [STD],
    buildTime: 230, cruiseAlt: 8000, vmaxKmh: 965, vmaxAlt: 600,
  },
  {
    id: 'vampire', name: 'de Havilland Vampire FB.5', abbr: 'Vampire', origin: 'Birleşik Krallık', year: 1949,
    generation: 'J1', role: 'fighter', model: 'vampire',
    description: 'Çift kuyruk kirişli, tek motorlu küçük jet: kısa egzoz borusu motorun gücünü az kayıpla kullanır. Çok çevik, dört 20 mm top; yüksek hızda Mach sınırına erken varır.',
    hp: 150, armor: 0.1, crew: 1, engine: jet('de Havilland Goblin 2', 13.8, { spool: 6, tsfc: 0.12 }),
    massEmpty: 3600, fuelKg: 740, wingArea: 24.3, span: 11.58, clMax: 1.3, mcrit: 0.76, cdWave: 0.08, machTuck: 0.45, vneKmh: 880, nMax: 7,
    roll: [110, 420, 420], tactic: 'turn', tailDragger: false, rearView: 0.5,
    guns: [gun('hisp', 4, 150, 'nose')],
    loadouts: [STD],
    buildTime: 190, cruiseAlt: 8000, vmaxKmh: 861, vmaxAlt: 5000,
  },
  {
    id: 'ar234', name: 'Arado Ar 234 B-2 Blitz', abbr: 'Ar 234', origin: 'Almanya', year: 1944,
    generation: 'J1', role: 'bomber', model: 'ar234',
    description: 'İlk jet bombardıman ve keşif uçağı: tek pilotlu, savunma silahsız; hızıyla pervanelilerin yetişemeyeceği yükseklikte ve süratte kaçar. 1500 kg’a kadar bomba.',
    hp: 260, armor: 0.1, crew: 1, engine: jet('2 × Junkers Jumo 004B', 8.8, { count: 2, spool: 10, tsfc: 0.14 }),
    massEmpty: 5200, fuelKg: 3000, wingArea: 26.4, span: 14.41, clMax: 1.3, mcrit: 0.7, cdWave: 0.08, machTuck: 0.4, vneKmh: 850, nMax: 4,
    roll: [55, 400, 420], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [],
    loadouts: [bombs('b500x3', '3 × SC 500', BOMBS.b500, 3, 0.06)],
    buildTime: 320, cruiseAlt: 8000, vmaxKmh: 742, vmaxAlt: 6000,
  },
  {
    id: 'il28', name: 'Ilyushin Il-28', abbr: 'Il-28', origin: 'Sovyetler Birliği', year: 1950,
    generation: 'J1', role: 'bomber', model: 'il28',
    description: 'Düz kanatlı, ok kuyruklu üç kişilik jet bombardıman: sağlam, basit ve hızlı. Kuyruk taretinde iki 23 mm top, burunda iki sabit 23 mm. 3 tona kadar bomba.',
    hp: 520, armor: 0.12, crew: 3, engine: jet('2 × Klimov VK-1A', 26.5, { count: 2, spool: 5, tsfc: 0.11 }),
    massEmpty: 12890, fuelKg: 6300, wingArea: 60.8, span: 21.45, clMax: 1.3, mcrit: 0.76, cdWave: 0.08, machTuck: 0.35, vneKmh: 950, nMax: 4,
    roll: [55, 450, 480], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [gun('nr23', 2, 100, 'nose')],
    turrets: [turret('Kuyruk (Il-K6, çift)', [0, -0.1, -10], 180, 70, [-40, 40], gun('nr23', 2, 225), true)],
    loadouts: [bombs('fab250x12', '12 × FAB-250', BOMBS.b250, 12, 0)],
    buildTime: 380, cruiseAlt: 10000, vmaxKmh: 902, vmaxAlt: 4500,
  },
  {
    // Doğu Almanya'nın Il-28'i: 10–13 uçak. İlk ikisi (1958 baharı ve 1959) "152" yolcu uçağının Pirna 014 motorunun uçan deneme tezgâhıydı,
    // sonra ordunun ötekileriyle birlikte 1982'ye dek hedef çekti; hiçbiri bomba atmadı (Wikipedia; de.wikipedia "Iljuschin Il-28"). Uçak
    // Sovyet Il-28'iyle aynı, farkı arma: 1959'dan sonraki amblemli baklava (liveries.ts MODEL_NATION).
    id: 'il28ddr', name: 'Ilyushin Il-28 (Doğu Almanya)', abbr: 'Il-28 DDR', origin: 'Almanya', year: 1959,
    generation: 'J1', role: 'bomber', model: 'il28ddr', family: 'su',
    description: 'Doğu Almanya’nın Il-28’i: düz kanatlı, ok kuyruklu, üç kişilik jet bombardıman. Kuyruk taretinde iki 23 mm top, burunda iki sabit 23 mm, 3 tona kadar bomba. Gerçekte işi başkaydı: ikisi Doğu Alman yapımı bir jet motorunu havada denedi, ordununkiler atış talimlerinde hedef çekti.',
    hp: 520, armor: 0.12, crew: 3, engine: jet('2 × Klimov VK-1A', 26.5, { count: 2, spool: 5, tsfc: 0.11 }),
    massEmpty: 12890, fuelKg: 6300, wingArea: 60.8, span: 21.45, clMax: 1.3, mcrit: 0.76, cdWave: 0.08, machTuck: 0.35, vneKmh: 950, nMax: 4,
    roll: [55, 450, 480], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [gun('nr23', 2, 100, 'nose')],
    turrets: [turret('Kuyruk (Il-K6, çift)', [0, -0.1, -10], 180, 70, [-40, 40], gun('nr23', 2, 225), true)],
    loadouts: [bombs('fab250x12', '12 × FAB-250', BOMBS.b250, 12, 0)],
    buildTime: 380, cruiseAlt: 10000, vmaxKmh: 902, vmaxAlt: 4500,
  },
  {
    // Ar 234 C-3 (1945; ~19 adet): dört BMW 003A-1 (800 kp) iki çift naselde, B serisinin motor bağlantılarında. Boş
    // 6530 kg, yüklü 11.050 kg, 6000 m'de 873 km/h, 10.000 m'ye 10,3 dk; burun altında iki MG 151/20 (airpages.ru
    // tablosu; Wikipedia). Kanat ve gövde B-2'ninki, kokpit kabarık ve 8 camlı.
    id: 'ar234c3', name: 'Arado Ar 234 C-3 Blitz', abbr: 'Ar 234 C', origin: 'Almanya', year: 1945,
    generation: 'J1', role: 'bomber', model: 'ar234c',
    description: 'Blitz’in dört motorlu son sürümü: her kanadın altında yan yana iki BMW 003, B-2’den belirgin hızlı ve çevik tırmanır. Kabarık kokpit daha iyi görür, burun altında iki 20 mm top. Savaş bitmeden ancak birkaç düzine yapıldı. 1500 kg’a kadar bomba.',
    hp: 290, armor: 0.1, crew: 1, engine: jet('4 × BMW 003A-1', 7.85, { count: 4, spool: 9, tsfc: 0.14 }),
    massEmpty: 6530, fuelKg: 3000, wingArea: 27.0, span: 14.41, clMax: 1.3, mcrit: 0.7, cdWave: 0.08, machTuck: 0.4, vneKmh: 900, nMax: 4,
    roll: [55, 400, 420], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [gun('mg151', 2, 250, 'nose')],
    loadouts: [bombs('b500x3', '3 × SC 500', BOMBS.b500, 3, 0.06)],
    buildTime: 340, cruiseAlt: 8000, vmaxKmh: 873, vmaxAlt: 6000,
  },
  {
    // Martin B-57B (1954): Canberra'nın ABD'de taarruza göre yeniden düzenlenmiş sürümü. 2 × Wright J65-W-5 (7220 lbf),
    // boş 12.285 kg, 760 m'de 960 km/h, tavan 13.745 m, tırmanış 31 m/s; ilk 90 uçakta sekiz 12,7 mm, sonra dört 20 mm
    // M39 (290 mermi); dönen bomba kapağı (XB-51'den), dış kanatta dört askı, arka gövdede üçgen hava frenleri ve
    // kanatta parmak frenleri (Wikipedia, NMUSAF).
    id: 'b57b', name: 'Martin B-57B Canberra', abbr: 'B-57B', origin: 'ABD', year: 1954,
    generation: 'J1', role: 'bomber', model: 'b57b', diveBrakes: true,
    description: 'Canberra’nın Amerikan taarruz sürümü: pilot ve navigatör savaş uçağı kanopisi altında arka arkaya. Kanatta dört 20 mm M39 top, dış kanatta dört askı ve dönen bomba kapağı: bombalar kapağın iç yüzünde durur, kapak döndükçe açığa çıkar. Hava frenleriyle dalarak da bombalar.',
    hp: 440, armor: 0.14, crew: 2, engine: jet('2 × Wright J65-W-5', 32.1, { count: 2, spool: 7, tsfc: 0.1 }),
    massEmpty: 12285, fuelKg: 6500, wingArea: 89.0, span: 19.51, clMax: 1.25, mcrit: 0.74, mdd: 0.86, cdWave: 0.09, machTuck: 0.4, vneKmh: 900, nMax: 4,
    roll: [70, 450, 500], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [gun('m39', 4, 290, 'wing', 5.2)],
    loadouts: [bombs('lb1000x6', '6 × 1000 lb', BOMBS.lb1000, 6, 0), bombs('lb500x8', '8 × 500 lb', BOMBS.lb500, 8, 0)],
    buildTime: 380, cruiseAlt: 9000, vmaxKmh: 960, vmaxAlt: 760,
  },
  {
    // B-66B (1956; Wikipedia, Francillon'dan; aero-web.org; all-aero.com): boş 42.549 lb (19.300 kg), normal 57.800 lb, en çok 83.000 lb
    // (37.648 kg), iç yakıt 3.738 galon (JP-4 ile ~11 t); 1.800 m'de 631 mph (1.015 km/h), seyir 528 mph, tırmanış 5.000 ft/dk, tavan 39.400 ft.
    // 2 × J71-A-11 (sonra A-13) 10.200 lbf; özgül yakıt tüketimi tahmin (J65 ile aynı). Bölmede 15.000 lb'ye kadar bomba; radarla ve uzaktan
    // yönetilen kuyruk taretinde iki M24 (toplam 1.000 mermi). Mürettebat üç kişi, hepsi önde. mdd en yüksek hız belgelenen 1.800 m
    // dolayında çıkacak biçimde seçildi; irtifa düşüşü CEILINGS'te.
    id: 'b66b', name: 'Douglas B-66B Destroyer', abbr: 'B-66B', origin: 'ABD', year: 1956,
    generation: 'J2', role: 'bomber', model: 'b66',
    description: 'Donanmanın Skywarrior’ından Hava Kuvvetleri için yeniden çizilen ok kanatlı jet bombardıman uçağı: üç kişilik mürettebatı öndeki yüksek camlı kokpitte, iki J71 motoru kanat altındaki nasellerde. Bölmesinde 6,8 tona kadar bomba taşır, alçakta 1.000 km/sa’i aşar. Kuyruğunda nişancı oturmaz: iki 20 mm topu mürettebat önden, radarla yönetir.',
    hp: 660, armor: 0.14, crew: 3, engine: jet('2 × Allison J71-A-13', 45.4, { count: 2, spool: 6, tsfc: 0.094 }),
    massEmpty: 19300, fuelKg: 11000, wingArea: 72.5, span: 22.1, clMax: 1.35, oswald: 0.78, mcrit: 0.78, mdd: 0.85, cdWave: 0.08, machTuck: 0.3, vneKmh: 1050, nMax: 4,
    roll: [65, 460, 560], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [],
    turrets: [turret('Kuyruk (uzaktan, çift)', [0, -0.39, -10.4], 180, 60, [-40, 40], gun('m24', 2, 500), true)],
    loadouts: [STD],
    buildTime: 440, cruiseAlt: 10000, vmaxKmh: 1015, vmaxAlt: 1800,
  },
  {
    // Yak-28B (ru ve en wikipedia): boş 9.970, normal 14.600, azami 16.500 kg; 11,78 m açıklık, 20,02 m boy, 35,25 m² alan, 45° geri çekik kanat.
    // İki R-11AF2-300, her biri 46,0 kN, art yakıcıyla 59,8 kN. En çok 1.830 km/sa, tavan 15.300 m, menzil 2.070 km. Sağda tek NR-23 (50 mermi),
    // bölmede 3.000 kg'a dek bomba. İç yakıt tahmin (normal kalkış ağırlığından boş uçak, iki kişi ve 1.000 kg bomba düşülerek); özgül yakıt
    // tüketimi MiG-21F-13'ün aynı aileden motoruyla aynı.
    id: 'yak28b', name: 'Yakovlev Yak-28B', abbr: 'Yak-28B', origin: 'Sovyetler Birliği', year: 1960,
    generation: 'J2', role: 'bomber', model: 'yak28',
    description: 'Ses hızını aşan ilk Sovyet cephe bombardıman uçağı: navigatör camlı burunda, pilot kabarcık kanopinin altında oturur. Kanat altındaki art yakıcılı iki motoruyla yüksekte saatte 1.800 km’yi geçer. Gövdesinin altında önde ve arkada birer takım, kanat uçlarında küçük destek tekerleri vardır. 3 tona kadar bomba taşır; tareti yok, tek 23 mm topu ileri bakar.',
    hp: 430, armor: 0.12, crew: 2, engine: jet('2 × Tumansky R-11AF2-300', 46.0, { count: 2, abKn: 59.8, spool: 4.5, tsfc: 0.095, inletLoss: 0.09 }),
    massEmpty: 9970, fuelKg: 3400, wingArea: 35.25, span: 11.78, clMax: 1.1, flapCl: 1.35, oswald: 0.7, mcrit: 0.88, mdd: 0.92, machTuck: 0.05, vneKmh: 1150, nMax: 4,
    roll: [85, 560, 850], tactic: 'energy', tailDragger: false, gOnset: 3.5, visualRange: 5500,
    guns: [gun('nr23', 1, 50, 'nose')],
    loadouts: [STD],
    buildTime: 410, cruiseAlt: 10500, cd0: 0.019, vmaxKmh: 1830, vmaxAlt: 11000,
  },
  {
    // Tu-14 (ilk uçuş 1949, hizmette 1952–1959): Deniz Havacılığının jet torpido bombardıman uçağı. 2 × VK-1 (26,48 kN), boş 14.930 kg, kalkış
    // 21.000 kg (en çok 25.350), deniz seviyesinde 800, 5000 m'de 845 km/h, 5000 m'ye 9,5 dk; burunda iki, KDU-81 kuyruk
    // taretinde iki NR-23; 3000 kg bomba, mayın ya da torpido (Gunston 1995; Wikipedia). Nişancı ayrı basınçlı kabinde.
    id: 'tu14', name: 'Tupolev Tu-14', abbr: 'Tu-14', origin: 'Sovyetler Birliği', year: 1952,
    generation: 'J1', role: 'bomber', model: 'tu14',
    description: 'Deniz Havacılığının jet torpido bombardıman uçağı: düz kanatlı, üç kişilik. Navigatör camlı burunda, nişancı kuyruktaki ayrı basınçlı kabinde KDU-81 taretinin iki 23 mm topunu yönetir; burunda iki sabit 23 mm. 3 tona kadar bomba.',
    hp: 560, armor: 0.14, crew: 3, engine: jet('2 × Klimov VK-1', 26.48, { count: 2, spool: 5, tsfc: 0.11 }),
    massEmpty: 14930, fuelKg: 5800, wingArea: 67.4, span: 21.69, clMax: 1.35, mcrit: 0.74, cdWave: 0.08, machTuck: 0.35, vneKmh: 900, nMax: 4,
    roll: [50, 420, 450], tactic: 'energy', tailDragger: false, gOnset: 3, visualRange: 5500,
    guns: [gun('nr23', 2, 85, 'nose')],
    turrets: [turret('Kuyruk (KDU-81, çift)', [0, -0.24, -11.2], 180, 70, [-40, 40], gun('nr23', 2, 225), true)],
    loadouts: [bombs('fab250x12', '12 × FAB-250', BOMBS.b250, 12, 0)],
    buildTime: 400, cruiseAlt: 9000, vmaxKmh: 845, vmaxAlt: 5000,
  },
  // ============================================================ ABD: Kore'den ses üstüne (2026-12-25)
  {
    // F9F-2 (NHHC; weaponsandwarfare): boş 9.303 lb, kalkış 14.235 lb (gövde yakıtıyla 683 galon), kanat uçlarında atılamayan 2 × 120 galon;
    // deniz seviyesinde 575 mph, tırmanış 5.140 ft/dk, tavan 44.600 ft. J42 (lisanslı Nene) 5.000 lbf kuru; su püskürtmesi yalnız kalkışta.
    id: 'f9f2', name: 'Grumman F9F-2 Panther', abbr: 'F9F-2', origin: 'ABD', year: 1949,
    generation: 'J1', role: 'fighter', model: 'f9f',
    description: 'ABD Donanması’nın Kore’deki asıl jeti: düz kanatlı ve sağlam, kanat uçlarında sabit yakıt tankları var. Burnundaki dört 20 mm top ağır vurur, bomba ve roketle de işini görür; ok kanatlı rakiplerine hızda ve tırmanışta yetişemez.',
    hp: 190, armor: 0.12, crew: 1, engine: jet('Pratt & Whitney J42-P-8', 22.2, { spool: 6, tsfc: 0.106 }),
    massEmpty: 4600, fuelKg: 2510, wingArea: 23.2, span: 11.58, clMax: 1.55, oswald: 0.78, mcrit: 0.72, mdd: 0.77, cdWave: 0.1, machTuck: 0.4, vneKmh: 980, nMax: 7.5,
    roll: [130, 480, 700], tactic: 'turn', tailDragger: false, rearView: 0.6, gOnset: 7, airBrake: 0.038,
    guns: [gun('anm3', 4, 190, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 230, cruiseAlt: 9000, vmaxKmh: 925, vmaxAlt: 0,
  },
  {
    // F-84F (Wikipedia; Planes of Fame): boş 13.830 lb, iç yakıt ~847 galon, deniz seviyesinde 695 mph, 20.000 ft'te 658 mph, tırmanış 8.200 ft/dk,
    // tavan 46.000 ft. J65-W-3 (lisanslı Sapphire) 7.220 lbf. Dört makineli burunda, ikisi kanat köklerinde (1.800 mermi).
    id: 'f84f', name: 'Republic F-84F Thunderstreak', abbr: 'F-84F', origin: 'ABD', year: 1954,
    generation: 'J1', role: 'fighter', model: 'f84f',
    description: 'Thunderjet’in ok kanatlı halefi: altı makineli tüfek ve kanat altında 2.700 kg’a kadar yük. Alçakta ve dalışta çok hızlıdır; ağır olduğu için geniş döner ve uzun kalkar.',
    hp: 200, armor: 0.12, crew: 1, engine: jet('Wright J65-W-3', 32.1, { spool: 5, tsfc: 0.094 }),
    massEmpty: 6650, fuelKg: 2520, wingArea: 30.2, span: 10.25, clMax: 1.25, oswald: 0.75, mcrit: 0.88, mdd: 0.905, cdWave: 0.055, machTuck: 0.12, vneKmh: 1200, nMax: 8,
    roll: [170, 480, 880], tactic: 'energy', tailDragger: false, rearView: 0.45, gOnset: 7.5, airBrake: 0.044, radar: 'apg30',
    guns: [gun('m3', 4, 300, 'nose'), gun('m3', 2, 300, 'wing', 0.71)], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 270, cruiseAlt: 10000, vmaxKmh: 1118, vmaxAlt: 0,
  },
  {
    // Batı Almanya'nın F-84F'i: 450 uçak (108 RF-84F keşif uçağından ayrı), 1957'den 1966'ya avcı-bombardıman alaylarında (Wikipedia; de.wikipedia
    // "Republic F-84"). Veriler ABD'nin F-84F'inden; farkı arma ve boya. Füze taşıdığına dair kaynak yok.
    id: 'f84fde', name: 'Republic F-84F Thunderstreak (Batı Almanya)', abbr: 'F-84F BRD', origin: 'Almanya', year: 1957,
    generation: 'J1', role: 'fighter', model: 'f84fde', family: 'us',
    description: 'Batı Almanya’nın yeni hava kuvvetlerinin ilk avcı-bombardıman jeti; 450 Thunderstreak uçurdu. Altı makineli tüfek ve kanat altında 2.700 kg’a kadar yük: alçakta ve dalışta çok hızlıdır, ağır olduğu için geniş döner ve uzun kalkar.',
    hp: 200, armor: 0.12, crew: 1, engine: jet('Wright J65-W-3', 32.1, { spool: 5, tsfc: 0.094 }),
    massEmpty: 6650, fuelKg: 2520, wingArea: 30.2, span: 10.25, clMax: 1.25, oswald: 0.75, mcrit: 0.88, mdd: 0.905, cdWave: 0.055, machTuck: 0.12, vneKmh: 1200, nMax: 8,
    roll: [170, 480, 880], tactic: 'energy', tailDragger: false, rearView: 0.45, gOnset: 7.5, airBrake: 0.044, radar: 'apg30',
    guns: [gun('m3', 4, 300, 'nose'), gun('m3', 2, 300, 'wing', 0.71)], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 270, cruiseAlt: 10000, vmaxKmh: 1118, vmaxAlt: 0, lapseOf: 'f84f',
  },
  {
    // A-4B (aero-web; skyhawk.org; Pima): boş 9.853 lb, iç yakıt 810 galon, 664 mph, tırmanış ~8.440 ft/dk, tavan 47.900 ft. J65-W-16A 7.700 lbf.
    // Kanat köklerinde iki Mk 12, namlu başına 100 mermi. 1956'dan başlayarak Sidewinder'la da uçtu (VA-42 tarihçesi; Wikipedia).
    id: 'a4b', name: 'Douglas A-4B Skyhawk', abbr: 'A-4B', origin: 'ABD', year: 1957,
    generation: 'J2', role: 'attacker', model: 'a4',
    description: 'Ed Heinemann’ın küçük, hafif taarruz jeti: boş ağırlığının yarısı kadar bomba taşır ve çok çabuk yuvarlanır. İki 20 mm topu var, gerekince iki Sidewinder da alır; art yakıcısı yoktur, ses hızının altında uçar.',
    hp: 165, armor: 0.12, crew: 1, engine: jet('Wright J65-W-16A', 34.3, { spool: 5, tsfc: 0.094 }),
    massEmpty: 4720, fuelKg: 2400, wingArea: 24.2, span: 8.38, clMax: 1.35, oswald: 0.75, mcrit: 0.85, mdd: 0.875, cdWave: 0.07, machTuck: 0.2, vneKmh: 1150, nMax: 7,
    roll: [260, 520, 850], tactic: 'energy', tailDragger: false, rearView: 0.45, gOnset: 8, airBrake: 0.04, airDuty: true,
    guns: [gun('mk12', 2, 100, 'wing', 0.56)], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 900 },
    buildTime: 250, cruiseAlt: 9500, vmaxKmh: 1069, vmaxAlt: 0,
  },
  {
    // F-104A (NASA TN D-6398 ve D-6943; Baugher; Knaack, USAF; Flight, 30 Mayıs 1958): boş 13.184 lb, temiz kalkış ~19.600 lb, iç yakıt 897 galon,
    // Mach 2, tırmanış 36.000–48.000 ft/dk, tavan 59.600 ft (Swopes; NASA ölçümü de 60.000 ft'te tırmanışı sıfıra yakın verir). J79-GE-3B 9.600 lbf,
    // art yakıcıyla 14.800. Hücum kenarı da inen, sıcak havayla üflenen flaplar tutunma hızını 12–17 knot düşürür. Cd0 0,0172 (Loftin, F-104G).
    id: 'f104a', name: 'Lockheed F-104A Starfighter', abbr: 'F-104A', origin: 'ABD', year: 1958,
    generation: 'J2', role: 'fighter', model: 'f104',
    description: 'Kelly Johnson’ın “insanlı füzesi”: sivri gövdeye takılmış kısa, jilet gibi ince kanatlar ve bir J79 motoru. Mach 2’ye çıkar ve çok hızlı tırmanır. Dakikada 4.000 mermi atan altı namlulu 20 mm Vulcan topu ve kanat uçlarında iki Sidewinder taşır; küçük kanadı yüzünden geniş döner, hızlı iner.',
    hp: 185, armor: 0.1, crew: 1, engine: jet('General Electric J79-GE-3B', 42.7, { abKn: 65.8, spool: 4.5, tsfc: 0.086, inletLoss: 0.09 }),
    massEmpty: 6250, fuelKg: 2645, wingArea: 18.2, span: 6.69, clMax: 0.78, oswald: 0.75, mcrit: 0.92, mdd: 0.95, machTuck: 0.05, vneKmh: 1390, nMax: 7.3,
    roll: [230, 620, 1100], tactic: 'energy', tailDragger: false, rearView: 0.35, gOnset: 8, airBrake: 0.034, radar: 'asg14', flapCl: 1.75, takeoffCl: 1.53,
    guns: [gun('m61', 1, 725, 'nose')], loadouts: [STD],
    buildTime: 340, cruiseAlt: 11000, cd0: 0.0172, vmaxKmh: 2125, vmaxAlt: 10700,
  },
  {
    // F-100D (Wikipedia, Loftin NASA SP-468; NMUSAF; Planes of Fame): boş 21.000 lb, iç yakıt 1.190 galon, azami 924 mph (Mach 1,4), tırmanış 21.500 ft/dk,
    // tavan 50.000 ft, Cd0 0,0130. J57-P-21A 10.200 lbf, art yakıcıyla 16.000. Dört M39, namlu başına 200 mermi.
    id: 'f100d', name: 'North American F-100D Super Sabre', abbr: 'F-100D', origin: 'ABD', year: 1956,
    generation: 'J2', role: 'fighter', model: 'f100',
    description: 'Düz uçuşta ses hızını aşan ilk ABD avcısının avcı-bombardıman sürümü. Art yakıcısı itkiyi yarıdan fazla artırır ama yakıtı hızla bitirir. Dört 20 mm M39 topu ve dört Sidewinder ısı güdümlü füzesi var; alçak hızda ağır ve affetmezdir.',
    hp: 215, armor: 0.12, crew: 1, engine: jet('Pratt & Whitney J57-P-21A', 45.4, { abKn: 71.2, spool: 5, tsfc: 0.08 }),
    massEmpty: 9900, fuelKg: 3530, wingArea: 37.2, span: 11.81, clMax: 1.12, oswald: 0.72, mcrit: 0.89, mdd: 0.92, machTuck: 0.05, vneKmh: 1300, nMax: 7.3,
    roll: [200, 560, 1050], tactic: 'energy', tailDragger: false, rearView: 0.45, gOnset: 8, airBrake: 0.036, radar: 'apg30',
    guns: [gun('m39', 4, 200, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 1000 },
    buildTime: 320, cruiseAlt: 10500, cd0: 0.013, vmaxKmh: 1487, vmaxAlt: 10700,
  },
  {
    // F8U-2 / F-8C (vought.org; Loftin): boş 18.950 lb, iç yakıt 1.348 galon, azami 960 knot (1.105 mph), tırmanış ~27.200 ft/dk, tavan 58.000 ft, Cd0 0,0133.
    // J57-P-16 10.700 lbf, art yakıcıyla 16.900. Dört Mk 12, namlu başına 144 mermi; gövde yanlarında Y askılarla dört Sidewinder.
    id: 'f8u2', name: 'Vought F8U-2 Crusader', abbr: 'F8U-2', origin: 'ABD', year: 1959,
    generation: 'J2', role: 'fighter', model: 'f8u',
    description: 'Uçak gemilerinin ses üstü avcısı: iniş ve kalkışta bütün kanadı yukarı kalkar. Art yakıcıyla saatte 1.770 km’yi aşar, çok hızlı tırmanır. Dört 20 mm topu ve gövde yanlarında dört Sidewinder ısı güdümlü füzesi taşır.',
    hp: 205, armor: 0.1, crew: 1, engine: jet('Pratt & Whitney J57-P-16', 47.6, { abKn: 75.2, spool: 5, tsfc: 0.08 }),
    massEmpty: 8950, fuelKg: 4000, wingArea: 34.8, span: 10.72, clMax: 1.2, oswald: 0.8, mcrit: 0.9, mdd: 0.93, machTuck: 0.05, vneKmh: 1300, nMax: 7,
    roll: [190, 560, 1050], tactic: 'energy', tailDragger: false, rearView: 0.35, gOnset: 8, airBrake: 0.036, radar: 'apq83', decoys: 'ale29',
    guns: [gun('mk12', 4, 144, 'nose')], loadouts: [STD],
    buildTime: 330, cruiseAlt: 11000, cd0: 0.0133, vmaxKmh: 1778, vmaxAlt: 10700,
  },
  // ============================================================ Sonraki aşama (radar ve füze)
  {
    // MiG-21F-13 (en wikipedia; airwar.ru): boş 4.871, kalkış ~7.100 kg; iç yakıt 2.280 L (~1.900 kg, yaklaşık); 7,15 m açıklık, 13,46 m boy
    // (pitotsuz), 23 m² delta kanat. R-11F-300 38,3 kN, art yakıcıyla 56,4 kN. Yüksekte 2.125, deniz seviyesinde 1.100 km/sa; tavan 19.000 m;
    // 7 G. Gövdenin sağında bir NR-30, 60 mermi. Kanat altında iki R-3S, iki UB-16-57U roket gondolu ya da iki bomba (500 kg'a dek); gövde
    // altında 490 L tank. SRD-5 mesafe radarı. 1960'ta üretimde.
    id: 'mig21', name: 'Mikoyan-Gurevich MiG-21F-13', abbr: 'MiG-21F', origin: 'Sovyetler Birliği', year: 1960,
    generation: 'J2', role: 'fighter', model: 'mig21',
    description: 'Küçük, hafif ve ses hızının iki katına çıkan üçgen kanatlı önleyici. Art yakıcıyla dakikalar içinde 11 kilometreye tırmanır; arkadan iki ısı güdümlü füze atar. Tek topunun mermisi ve yakıtı azdır, sert dönüşte üçgen kanadı hızını çabuk yer.',
    hp: 165, armor: 0.1, crew: 1, engine: jet('Tumansky R-11F-300', 38.3, { abKn: 56.4, spool: 4.5, tsfc: 0.095, inletLoss: 0.09 }),
    massEmpty: 4871, fuelKg: 1900, wingArea: 23, span: 7.15, clMax: 1.0, flapCl: 1.25, oswald: 0.62, mcrit: 0.92, mdd: 0.95, machTuck: 0.05, vneKmh: 1300, nMax: 7,
    roll: [210, 580, 1050], tactic: 'energy', tailDragger: false, rearView: 0.4, gOnset: 9, airBrake: 0.032, radar: 'srd5',
    guns: [gun('nr30', 1, 60, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 1000 },
    buildTime: 330, cruiseAlt: 11000, cd0: 0.0152, vmaxKmh: 2125, vmaxAlt: 11000,
  },
  {
    // Su-7B (ru ve en wikipedia): boş 8.370, normal 11.983, azami 13.043 kg; iç yakıt 3.415 L (~2.760 kg); 9,31 m açıklık, 16,8 m boy, 34 m² alan,
    // 60° geri çekik kanat. AL-7F-1 66,7 kN, art yakıcıyla 94,1 kN. Yüksekte 2.120, deniz seviyesinde 1.150 km/sa. Kanat köklerinde iki NR-30,
    // 70'er mermi; 2.000 kg'a dek bomba ya da S-5 gondolu, gövde altında yan yana iki 640 L tank. İlk alay Haziran 1960'ta aldı.
    id: 'su7b', name: 'Sukhoi Su-7B', abbr: 'Su-7B', origin: 'Sovyetler Birliği', year: 1961,
    generation: 'J2', role: 'attacker', model: 'su7b',
    description: 'Dev bir motorun çevresine kurulmuş avcı-bombardıman: alçakta ses hızını aşar, yüksekte bu hızın iki katına çıkar. İki tona dek bomba ya da roket taşır, kanat köklerinde iki 30 mm topu vardır. Çok yakıt yakar, uzun pist ister ve ağır döner; vurup hızla uzaklaşmak için yapıldı.',
    hp: 225, armor: 0.15, crew: 1, engine: jet('Lyulka AL-7F-1', 66.7, { abKn: 94.1, spool: 5.5, tsfc: 0.092, inletLoss: 0.09 }),
    massEmpty: 8370, fuelKg: 2760, wingArea: 34, span: 9.31, clMax: 0.95, flapCl: 1.2, oswald: 0.68, mcrit: 0.92, mdd: 0.95, machTuck: 0.05, vneKmh: 1300, nMax: 7.5,
    roll: [180, 600, 1100], tactic: 'energy', tailDragger: false, rearView: 0.35, gOnset: 7, airBrake: 0.034, airDuty: true, radar: 'srd5',
    guns: [gun('nr30', 2, 70, 'nose')], loadouts: [STD],
    dive: { diveAngle: 45, releaseAlt: 1000 },
    buildTime: 350, cruiseAlt: 10500, cd0: 0.0175, vmaxKmh: 2120, vmaxAlt: 11000,
  },
  {
    id: 'f4e', name: 'McDonnell Douglas F-4E Phantom II', abbr: 'F-4E', origin: 'ABD', year: 1967,
    generation: 'J3', role: 'fighter', model: 'jetHeavy', playable: false,
    description: 'Ağır, çift motorlu çok amaçlı uçak. Güçlü radar ve yarı aktif radar güdümlü füzeler.',
    hp: 200, armor: 0.1, crew: 2, engine: jet('2 × General Electric J79', 52.8, { count: 2, abKn: 79.6, spool: 4, tsfc: 0.085 }),
    massEmpty: 14500, fuelKg: 6000, wingArea: 49.2, span: 11.7, clMax: 1.1, oswald: 0.65, mcrit: 0.92, cdWave: 0.05, machTuck: 0.1, vneKmh: 1400, nMax: 7.3,
    roll: [150, 600, 900], tactic: 'energy', tailDragger: false, rearView: 0.5, gOnset: 9,
    guns: [gun('mg127', 1, 1)], loadouts: [STD],
    buildTime: 320, cruiseAlt: 10000, vmaxKmh: 2370, vmaxAlt: 12000,
  },
  {
    id: 'f15a', name: 'McDonnell Douglas F-15A Eagle', abbr: 'F-15A', origin: 'ABD', year: 1976,
    generation: 'J4', role: 'fighter', model: 'jetTwinTail', playable: false,
    description: 'Çift dikey kuyruklu hava üstünlük avcısı. İtki/ağırlık 1’in üzerinde; darbeli-doppler radar ve her açıdan IR füze.',
    hp: 210, armor: 0.1, crew: 1, engine: jet('2 × Pratt & Whitney F100', 65, { count: 2, abKn: 106, spool: 3, tsfc: 0.07 }),
    massEmpty: 13000, fuelKg: 6100, wingArea: 56.5, span: 13.05, clMax: 1.3, oswald: 0.7, mcrit: 0.92, cdWave: 0.045, machTuck: 0.05, vneKmh: 1500, nMax: 9,
    roll: [240, 600, 1200], tactic: 'energy', tailDragger: false, rearView: 0.85, gOnset: 12,
    guns: [gun('hisp', 1, 1)], loadouts: [STD],
    buildTime: 340, cruiseAlt: 10000, vmaxKmh: 2650, vmaxAlt: 12000,
  },
  {
    id: 'rafale', name: 'Dassault Rafale C', abbr: 'Rafale', origin: 'Fransa', year: 2001,
    generation: 'J45', role: 'fighter', model: 'jetCanard', playable: false,
    description: 'Kanard-delta çok rollü avcı. AESA radar, aktif radar güdümlü füzeler, gelişmiş karşı tedbirler.',
    hp: 190, armor: 0.1, crew: 1, engine: jet('2 × Snecma M88', 50, { count: 2, abKn: 75, spool: 3, tsfc: 0.07 }),
    massEmpty: 10000, fuelKg: 4700, wingArea: 45.7, span: 10.9, clMax: 1.4, oswald: 0.65, mcrit: 0.92, cdWave: 0.04, machTuck: 0.05, vneKmh: 1450, nMax: 9,
    roll: [260, 600, 1200], tactic: 'energy', tailDragger: false, rearView: 0.85, gOnset: 13,
    guns: [gun('mk108', 1, 1)], loadouts: [STD],
    buildTime: 340, cruiseAlt: 10000, vmaxKmh: 1900, vmaxAlt: 11000,
  },
  {
    id: 'f22a', name: 'Lockheed Martin F-22A Raptor', abbr: 'F-22A', origin: 'ABD', year: 2005,
    generation: 'J5', role: 'fighter', model: 'jetStealth', playable: false,
    description: 'Düşük radar izli hava üstünlük avcısı. Düşmanı o fark etmeden görür; art yakıcısız süper seyir yapabilir.',
    hp: 200, armor: 0.1, crew: 1, engine: jet('2 × Pratt & Whitney F119', 116, { count: 2, abKn: 156, spool: 3, tsfc: 0.065 }),
    massEmpty: 20000, fuelKg: 8200, wingArea: 78, span: 13.56, clMax: 1.4, oswald: 0.65, mcrit: 0.95, cdWave: 0.035, machTuck: 0.05, vneKmh: 1500, nMax: 9,
    roll: [240, 600, 1200], tactic: 'energy', tailDragger: false, rearView: 0.85, gOnset: 13,
    guns: [gun('hisp', 1, 1)], loadouts: [STD],
    buildTime: 360, cruiseAlt: 12000, vmaxKmh: 2410, vmaxAlt: 12000,
  },
];

// ---------------------------------------------------------------- performans türetimi

const FULL: ThrustState = { throttle: 1, spool: 1, wep: false, afterburner: false };

function state(throttle: number, ab: boolean): ThrustState {
  return { throttle, spool: throttle, wep: false, afterburner: ab };
}

/** Bu irtifa, ağırlık ve gazda düz uçuşta ulaşılabilecek en yüksek hız (m/s). Yoksa 0. */
export function levelSpeed(s: AircraftSpec, h: number, mass: number, st: ThrustState = FULL): number {
  const vs = stallSpeedAt(s, h, mass, false);
  const f = (v: number) => thrustAt(s, v, h, st, BASE_MODS) - dragAt(s, v, h, 1, mass, 1);
  let hi = 900;
  let v = hi;
  while (v > vs * 1.05 && f(v) < 0) v -= 4;
  if (v <= vs * 1.05) return 0;
  let lo = v;
  hi = v + 4;
  for (let k = 0; k < 30; k++) {
    const mid = (lo + hi) / 2;
    if (f(mid) > 0) lo = mid;
    else hi = mid;
  }
  return lo;
}

/**
 * levelSpeed'in hızlısı, yaklaşık değer bilinirken (türetmedeki tepe hız denetimi): kökü beklenenin çevresinde ikiye
 * bölerek arar; aralıkta kök yoksa tam aramaya döner.
 */
function levelSpeedNear(s: AircraftSpec, h: number, mass: number, st: ThrustState, guess: number): number {
  const f = (v: number) => thrustAt(s, v, h, st, BASE_MODS) - dragAt(s, v, h, 1, mass, 1);
  let lo = guess * 0.75;
  let hi = guess * 1.25;
  if (lo < stallSpeedAt(s, h, mass, false) * 1.05 || f(lo) <= 0 || f(hi) >= 0) return levelSpeed(s, h, mass, st);
  for (let k = 0; k < 22; k++) {
    const mid = (lo + hi) / 2;
    if (f(mid) > 0) lo = mid;
    else hi = mid;
  }
  return lo;
}

/** climbRateAt'in bulduğu en iyi tırmanmanın uçuş hızı (m/sn; son çağrı). */
let climbV = 0;

/** En iyi tırmanma hızı (m/s) bu irtifada. */
export function climbRateAt(s: AircraftSpec, h: number, mass: number, st: ThrustState = FULL): number {
  const vs = stallSpeedAt(s, h, mass, false);
  let best = -Infinity;
  for (let v = vs * 1.15; v < vs * 6; v += 3) {
    const rc = ((thrustAt(s, v, h, st, BASE_MODS) - dragAt(s, v, h, 1, mass, 1)) * v) / (mass * G);
    if (rc > best) {
      best = rc;
      climbV = v;
    }
  }
  return best;
}

/**
 * Tutunma/vrille karakteri (pilot el kitapları ve test raporları): MiG-15 uyarısız vrilleye girer ve zor çıkar (çok
 * sayıda kayıp), Fw 190 sert dönüşte uyarısız yuvarlanır, I-16 affetmezdi; Spitfire ve Hurricane tutunmadan önce
 * belirgin sarsıntıyla uyarır, Hellcat ve Sıfır uysaldı. Bf 109'un kanat ucu çıtaları tutunmayı yumuşatır.
 */
const SPIN_PRONE: Record<string, number> = {
  mig15: 2.4, mig15ddr: 2.4, i16: 1.8, mig3: 1.5, lagg3: 1.4, yak9p: 1.1, su9: 1.2, fw190a5: 1.6, fw190d9: 1.4, p51d: 1.2, p38j: 0.8, yak3: 1.1, la7: 1.1, me262: 1.2, me262u4: 1.2, he162: 1.6,
  spitfire1: 0.6, spitfire5: 0.6, spitfire9: 0.6, spitfire14: 0.6, hurricane1: 0.6, seahurricane1c: 0.6, f6f5: 0.6, a6m2: 0.7, f4f4: 0.6, a6m5: 0.7, ki43: 0.7, bf109e: 0.8, bf109f: 0.8,
  bf109g: 0.9, p47d: 0.8, f86f: 0.8, f86f40: 0.7, meteor3: 0.8, meteor8: 0.8, attacker: 0.8, vampire: 0.8, f80c: 0.9,
  // F-100: "adverse yaw" ve Sabre dansı (alçak hızda affetmez); Panther ve Skyhawk uysal
  // F-104: T kuyruk yüksek hücum açısında kanadın izine girer, burnu kaldırıp savrulur
  f104a: 1.7, f104g: 1.7, f104j: 1.7, t2: 1.2, f1: 1.2,
  f9f2: 0.7, f84f: 1.1, a4b: 0.8, f100d: 1.6, f8u2: 1.3,
  cl13: 0.7, f84fde: 1.1, g91r3: 0.8, mig19ddr: 1.4,
  // MiG-17 MiG-15'ten uysal; delta kanatlı MiG-21 dik hücum açısında geç, ama birden bırakır; Su-7 alçak hızda affetmez
  yak23: 0.9, mig17: 1.5, mig19pt: 1.4, mig21: 1.2, su7b: 1.6,
  // Hunter vrilleden kolay çıkar
  hunterf6: 0.8, venomfb4: 0.8, javelin9: 1.3, scimitar: 1.2, buccaneers2: 1.2, lightningf6: 1.2,
};

/** Gerçek gövde uzunlukları (m). Me 262 A-1a/U4: burundan taşan ~2 m'lik namlu sayılmaz (isabet kutusu gövdedir). */
const LENGTHS: Record<string, number> = {
  me262u4: 10.6,
  hurricane1: 9.58, seahurricane1c: 9.55, hurricane4: 9.83, spitfire1: 9.12, spitfire5: 9.12, spitfire9: 9.47, spitfire14: 9.96, meteor3: 12.57, meteor8: 13.59, attacker: 11.43, f86f: 11.4, f86f40: 11.4, bf109e: 8.64, bf109f: 8.94,
  bf109g: 9.02, p51d: 9.83, me262: 10.6, mig15: 10.1, mig15ddr: 10.1, bf110c: 12.1, whirlwind1: 9.83, beaufighter6c: 12.6, fw190a5: 8.95, fw190d9: 10.2, p47d: 11.0, f84g: 11.6, il2: 11.6, il2m3: 11.6,
  typhoon: 9.73, tempest5: 10.26, il10: 11.12, ki51: 9.21, ju87b: 11.0, d3a1: 10.2, d4y3: 10.22, sbd3: 10.09, ju87d: 11.5, sb2c: 11.18, he111: 16.4, ju88a4: 14.36, b25j: 16.13,
  b17g: 22.5, canberra: 19.96, i16: 6.13, he112b1: 9.3, yak1: 8.48, mig3: 8.25, lagg3: 8.81, la5fn: 8.67, il4: 14.76, pe8: 23.2, tu2: 13.8, yak9p: 8.55, su9: 10.546, mig9: 9.75, a6m2: 9.06, a6m5: 9.121, ki43: 8.83, ki44: 8.84, ki61: 8.75, ki84: 9.92, n1k2: 9.346, ki45: 10.6, ki102: 11.45, j2m3: 9.695, g4m2: 19.97, ki67: 18.7, b5n2: 10.3, b6n2: 10.865, hs129b2: 9.75, hs123a1: 8.33, do217e2: 17.2, he177a5: 22.0, me410a1: 12.48, blenheim: 12.98, p40e: 9.66, pe2: 12.66, yak3: 8.5, la7: 8.6, p38j: 11.53,
  f6f5: 10.24, f4f4: 8.76, lancaster: 21.11, halifax3: 21.82, mosquito: 12.47, hornet3: 11.18, seafury: 10.57, f8f: 8.61, f4u4: 10.27, ad4: 11.84, a26b: 15.24, a20g: 14.63, b29: 30.18, tu4: 30.18,
  he162: 9.05, kikka: 9.25, f80c: 10.49, vampire: 9.37, ar234: 12.64, il28: 17.65, ar234c3: 12.84, b57b: 19.96, tu14: 21.95, mig21: 13.46, f4e: 19.2, f15a: 19.43, rafale: 15.27, f22a: 18.92,
  b66b: 22.91, yak28b: 20.02,
  f9f2: 11.41, f84f: 13.23, a4b: 12.01, f100d: 15.24, f8u2: 16.84,
  f104a: 16.69,
  il28ddr: 17.65, f84fde: 13.23, cl13: 11.44, f104g: 16.66, g91r3: 10.3, mig19ddr: 12.54,
  f104j: 16.66, t2: 17.85, f1: 17.85,
  yak23: 8.13, mig17: 11.26, mig19pt: 13.02, su7b: 16.8,
  hunterf6: 13.98, venomfb4: 9.7, javelin9: 17.3, scimitar: 16.84, buccaneers2: 19.33, lightningf6: 16.84,
};

/**
 * Bilinen servis tavanları (m; tırmanışın 0,5 m/s'ye, 100 ft/dk'ya düştüğü irtifa, normal ağırlıkta), yaygın
 * kaynaklardan, ve bu tavanı veren irtifa düşüşü üssü (EngineSpec.lapse). Genel formül tek kademeli kompresörlü
 * avcıları ve erken jetleri 1–3 km fazla yükseltiyordu. Üsler `npm run sim:ceiling` ile bulunur (açılışta her seferinde
 * aramak telefonda yavaş); motor, ağırlık, sürükleme ya da azami hız değişirse yeniden çalıştırıp tabloyu güncelle.
 * Yalnız avcılar: bombardıman ve taarruz uçaklarının tavanı kaynaklarda yüklü ağırlıkta verilir, türetme ise yüksüz
 * ağırlıkla yapılır (karşılaştırılamaz). B-66B ayrık: 39.400 ft'lik tavanı 26,2 t'luk normal ağırlıkta, türetmeninki 27,5 t.
 * Üssü elle: 0,95'te tavan 12,7 km, yüklü seyir 850 km/h (belgeli), azami hız 2.000 m'de; tavanı tam tutturan 1,02'de tam
 * bomba yüklü uçak 9 km'ye çıkamıyor, 600 km/h ile sürünüyordu.
 */
export const CEILINGS: Record<string, [ceiling: number, lapse: number]> = {
  hurricane1: [10400, 1.74], spitfire1: [10000, 1.92], spitfire5: [11100, 1.58], spitfire9: [12800, 1.09], spitfire14: [13260, 1.37], tempest5: [11125, 1.33],
  bf109e: [10500, 1.2], bf109f: [11600, 1.17], bf109g: [11600, 1.26], p51d: [12770, 1.03], bf110c: [10000, 1.04], whirlwind1: [9200, 1.89], beaufighter6c: [8080, 1.92], hornet3: [11430, 1.75],
  fw190a5: [10600, 1.41], fw190d9: [12000, 1.11], p47d: [12800, 1.16], i16: [9300, 1.66], he112b1: [8300, 1.82], yak1: [10000, 1.57], a6m2: [10000, 1.79], a6m5: [11740, 1.24], ki43: [11750, 1.23], ki44: [11200, 1.37], ki61: [11600, 1.22], ki84: [10500, 1.9], n1k2: [10760, 1.46], p40e: [8840, 1.57],
  mig3: [12000, 1.4], lagg3: [9700, 1.53], la5fn: [9500, 1.99], yak9p: [10600, 1.63], yak3: [10700, 1.27], la7: [10450, 1.63], p38j: [13400, 1.13], f6f5: [11370, 1.38], f4f4: [10600, 1.13], seafury: [10900, 1.8],
  f8f: [11800, 1.46], f4u4: [12650, 1.19], ki45: [10000, 1.72], j2m3: [11700, 1.08], ki102: [10000, 1.46],
  meteor3: [13400, 0.83], meteor8: [13100, 1.04], attacker: [13716, 0.98], me262: [11450, 1.08], su9: [12800, 0.91], mig9: [13000, 0.93], kikka: [12000, 0.92], he162: [12000, 0.81], f80c: [14200, 0.96], vampire: [13000, 1],
  mig15: [15500, 0.93], f84g: [12350, 1.03], f86f: [15100, 0.91], f86f40: [15100, 0.93],
  f9f2: [13600, 0.87], f84f: [14000, 0.86], a4b: [14600, 0.83], g91r3: [13100, 1.07],
  cl13: [16490, 0.95],
  b66b: [12010, 0.95],
  // Art yakıcılı: üs deniz seviyesi hızına ve tırmanışa göre seçildi (11 km'nin üstünde itki yoğunlukla orantılı, tavanı üs belirlemiyor)
  f104a: [18170, 0.65], f104g: [15240, 0.65], f104j: [15240, 0.65], t2: [15240, 0.65], f1: [15240, 0.65],
  f100d: [15240, 0.85], f8u2: [17680, 0.6], mig19ddr: [17500, 0.75],
  yak23: [14800, 1.03], mig17: [16600, 0.87], mig19pt: [17250, 0.75], mig21: [19000, 0.55], su7b: [17600, 0.55],
  hunterf6: [15240, 0.92], venomfb4: [13716, 1.06], javelin9: [16093, 1.06], scimitar: [14021, 0.98], buccaneers2: [12192, 1.01],
  lightningf6: [18288, 0.55],
};

/**
 * 500 m arayla azami hız, tırmanma ve tırmanma hızı (tam gaz ya da kuru itki). Eğri 16 km'de biter; orada hâlâ tırmanan uçakta
 * (F-104A, F8U-2, MiG-21, Su-7B, Lightning…) tavanına dek sürer: eskiden hepsinin tavanı "16.000 m" görünüyordu (2027-01-01).
 */
function perfCurve(s: AircraftSpec, m: number, st: ThrustState): PerfTable {
  const p: PerfTable = { alt: [], vmax: [], climb: [], vy: [] };
  for (let h = 0; h <= 16000 || (h <= 22000 && p.climb[p.climb.length - 1] >= 0.5); h += 500) {
    p.alt.push(h);
    p.vmax.push(levelSpeed(s, h, m, st));
    p.climb.push(Math.max(0, climbRateAt(s, h, m, st)));
    p.vy.push(climbV);
  }
  return p;
}

function derive(dd: AircraftDef): AircraftSpec {
  const ab = !!dd.engine.abKn;
  const s: AircraftSpec = {
    id: dd.id, name: EN ? NAME_EN[dd.id] ?? dd.name : dd.name, abbr: dd.abbr, origin: dd.origin, year: dd.year, generation: dd.generation, role: dd.role,
    model: dd.model, description: EN ? DESC_EN[dd.id] ?? dd.description : dd.description, hp: dd.hp, size: Math.max(4.5, dd.span * 0.48), length: LENGTHS[dd.id] ?? dd.span * 0.85, armor: dd.armor,
    crew: dd.crew, engines: dd.engine.count, engine: dd.engine, massEmpty: dd.massEmpty, fuelKg: dd.fuelKg,
    wingArea: dd.wingArea, span: dd.span, clMax: dd.clMax, oswald: dd.oswald ?? 0.8, cd0: 0.02,
    cdWave: dd.cdWave ?? (dd.cd0 ? 0.02 : 0.12), mcrit: dd.mcrit, mdd: dd.mdd ?? dd.mcrit + 0.1, machTuck: dd.machTuck ?? 0.6, vne: kmh(dd.vneKmh), nMax: dd.nMax,
    rollPeak: d(dd.roll[0]), rollIas: kmh(dd.roll[1]), rollFade: kmh(dd.roll[2]),
    gOnset: dd.gOnset ?? (dd.role === 'bomber' ? 2.5 : 6),
    rearView: dd.rearView ?? 0.35, diveBrakes: !!dd.diveBrakes, airBrake: dd.airBrake ?? 0, airDuty: dd.role === 'fighter' || !!dd.airDuty, strikeDuty: !!dd.strikeDuty, radarSight: !!dd.radarSight || !!dd.radar, radar: dd.radar ? RADARS[dd.radar] : null, decoys: dd.decoys ? DECOYS[dd.decoys] : null, climbRun: !!dd.airBrake, wideTurn: dd.nMax > 4 && dd.massEmpty / dd.wingArea > 300, flapCl: dd.flapCl, flapDrag: dd.flapDrag, takeoffCl: dd.takeoffCl, tactic: dd.tactic,
    visualRange: dd.visualRange ?? 5000, tailDragger: dd.tailDragger, guns: dd.guns, turrets: dd.turrets ?? [],
    loadouts: [], hardpoints: STORE_TABLE[dd.id]?.hardpoints ?? [], maxLoad: STORE_TABLE[dd.id]?.maxLoad ?? 0,
    family: dd.family ?? familyOf(dd.origin), dive: dd.dive, buildTime: dd.buildTime, cruiseAlt: dd.cruiseAlt, playable: dd.playable ?? true, spinProne: SPIN_PRONE[dd.id] ?? 1, supersonic: !!dd.cd0,
    vMax: 0, vMaxAlt: dd.vmaxAlt, vMaxSL: 0, vStall: 0, vDive: 0, nSustain: 0, thrust: 0, climbRate: 0, ceiling: 0,
    cruiseSpeed: 0, cruiseThrottle: 0, cruiseFlow: 0, fuelMinutes: 0, turnTime: 0, turnSpeed: 0,
    perf: { alt: [], vmax: [], climb: [], vy: [] }, perfDry: null,
  };
  // Dış yükler: askı tablosundaki hazır yükler + katalogdaki silah kitleri
  const kits = dd.loadouts.filter((l) => l.replaceGuns).map((l) => ({ id: l.id, name: l.name, replaceGuns: l.replaceGuns!, requires: l.requires }));
  s.loadouts = buildLoadouts(s, kits);
  // Saldırı rolündeki uçaklarda varsayılan (ilk) yük boş değil, ilk hazır yük olsun
  if (s.role !== 'fighter' && s.loadouts.length > 1) s.loadouts.push(s.loadouts.shift()!);
  const m = s.massEmpty + s.fuelKg * 0.75;
  const st = state(1, ab);
  // İrtifa düşüşü: bilinen servis tavanına göre bulunmuş üs (Cd0'dan önce: azami hız düşüş bölgesinde olabilir)
  const ceil = CEILINGS[dd.lapseOf ?? dd.id];
  s.engine.lapse = ceil ? ceil[1] : undefined;
  // Derlemede hesaplanmış tablo (derived.ts): açılışta yeniden hesaplanmaz
  const row = DERIVED[dd.id];
  if (row) {
    unpackDerived(s, row);
    // İrtifa eğrileri tabloda yok (paketi 60 KB büyütüyordu): o uçağın eğrisine ilk bakılınca hesaplanır (~1 ms)
    const lazy = (key: 'perf' | 'perfDry', at: ThrustState): void => {
      let curve: PerfTable | undefined;
      Object.defineProperty(s, key, { enumerable: true, configurable: true, get: () => (curve ??= perfCurve(s, m, at)) });
    };
    lazy('perf', st);
    if (s.engine.abKn) lazy('perfDry', state(1, false));
    return s;
  }
  // Cd0: bilinen azami hızda itki = sürükleme
  {
    const h = dd.vmaxAlt;
    const v = kmh(dd.vmaxKmh);
    const T = thrustAt(s, v, h, st, BASE_MODS);
    const q = 0.5 * RHO0 * sigma(h) * v * v;
    const CL = (m * G) / (q * s.wingArea);
    const cd0 = T / (q * s.wingArea) - inducedK(s) * CL * CL - waveCd(s, v / soundSpeed(h));
    s.cd0 = dd.cd0 ?? clamp(cd0, 0.007, 0.09);
    // Belgelenen azami hız, uçağın en hızlı olduğu irtifadaki hızdır. Belgelenen irtifa kritik irtifanın biraz
    // üstündeyse (hücum havası etkisi) ya da jet itkisi irtifayla dik düşüyorsa tepe başka irtifaya kayıp belgeleneni
    // aşabilir: çevredeki irtifalarda tepe hız belgelenene eşitlenene dek Cd0 düzeltilir (pervanelide güç sınırlı,
    // v ∝ Cd0^−1/3; jette itki sınırlı, v ∝ Cd0^−1/2).
    const crit = s.engine.kind === 'jet' ? 0 : Math.min(s.engine.critAlt, h);
    const top = Math.max(s.engine.kind === 'jet' ? 10000 : s.engine.critAlt, h) + 500;
    const alts = [0];
    for (let a = Math.max(500, crit - 1000); a <= top; a += 500) alts.push(a);
    const k = s.engine.kind === 'jet' ? 2 : 3;
    const peakOf = (): number => {
      let peak = 0;
      for (const a of alts) peak = Math.max(peak, levelSpeedNear(s, a, m, st, v));
      return peak;
    };
    if (dd.cd0) {
      // Ses üstü uçakta Cd0 belgeden: tepe hızı belgelenene eşitleyen dalga sürüklemesi tepesi (cdWave) ikiye bölerek bulunur
      let lo = 0.004;
      let hi = 0.08;
      for (let i = 0; i < 14; i++) {
        s.cdWave = (lo + hi) / 2;
        if (peakOf() > v) lo = s.cdWave;
        else hi = s.cdWave;
      }
    } else {
      for (let i = 0; i < 6; i++) {
        const peak = peakOf();
        if (Math.abs(peak / v - 1) < 0.002) break;
        s.cd0 = clamp(s.cd0 * dm.pow(peak / v, k), 0.007, 0.09);
      }
    }
  }
  s.perf = perfCurve(s, m, st);
  if (s.engine.abKn) s.perfDry = perfCurve(s, m, state(1, false));
  let best = 0;
  for (let i = 0; i < s.perf.alt.length; i++) {
    if (s.perf.vmax[i] > best) {
      best = s.perf.vmax[i];
      s.vMaxAlt = s.perf.alt[i];
    }
  }
  s.vMax = best;
  s.vMaxSL = s.perf.vmax[0];
  s.vStall = stallSpeedAt(s, 0, m, false);
  s.climbRate = s.perf.climb[0];
  s.ceiling = 0;
  for (let i = 0; i < s.perf.alt.length; i++) if (s.perf.climb[i] >= 0.5) s.ceiling = s.perf.alt[i];
  s.thrust = thrustAt(s, 0, 0, st, BASE_MODS) / m;
  // Köşe hızında sürdürülebilir G
  {
    const vc = s.vStall * Math.sqrt(s.nMax);
    const T = thrustAt(s, vc, 0, st, BASE_MODS);
    s.nSustain = clamp(sustainableLoad(s, vc, 0, m, T, 1, s.nMax), 1, s.nMax);
  }
  // Sürdürülebilir dönüş: tutunma ve itki sınırının küçüğü
  {
    let bestW = 0;
    for (let v = s.vStall * 1.05; v < s.vMaxSL; v += 2) {
      const T = thrustAt(s, v, 0, st, BASE_MODS);
      const n = Math.min(s.nMax, liftLimitG(s, v, 0, m, false), sustainableLoad(s, v, 0, m, T, 1, s.nMax));
      if (n <= 1) continue;
      const w = (G * Math.sqrt(n * n - 1)) / v;
      if (w > bestW) {
        bestW = w;
        s.turnSpeed = v;
      }
    }
    s.turnTime = bestW > 0 ? (2 * Math.PI) / bestW : 99;
  }
  // Seyir: pervanelide ~%60 güç, jette ~%85 devir
  const cruiseAlt = Math.min(s.cruiseAlt, Math.max(s.ceiling - 500, 1000));
  s.cruiseAlt = cruiseAlt;
  let thr = s.engine.kind === 'jet' ? 0.85 : 0.6;
  let vc = 0;
  for (; thr <= 1.0001; thr += 0.05) {
    vc = levelSpeed(s, cruiseAlt, m, state(thr, false));
    if (vc > stallSpeedAt(s, cruiseAlt, m, false) * 1.45) break;
  }
  s.cruiseThrottle = Math.min(thr, 1);
  s.cruiseSpeed = vc > 0 ? vc : s.vMax * 0.75;
  s.cruiseFlow = fuelFlowAt(s, cruiseAlt, state(s.cruiseThrottle, false), BASE_MODS);
  s.fuelMinutes = s.fuelKg / Math.max(s.cruiseFlow, 1e-4) / 60;
  // Dalış sınırı: Vne (3000 m'de gerçek hız) ya da sıkışma (düz uçuşta ses hızını aşan uçakta Mach 1,3)
  s.vDive = Math.min(s.vne / Math.sqrt(sigma(3000)), (dd.cd0 ? 1.3 : s.mcrit + 0.12) * soundSpeed(3000));
  return s;
}

const LIST: AircraftSpec[] = DEFS.map(derive);

/** Ayar araçları için (başarım kalibrasyonu): ham tanımlar ve türetme. */
export const AIRCRAFT_DEFS: readonly AircraftDef[] = DEFS;
export { derive as deriveSpec };
export type { AircraftDef };

export const SPEC_LIST: readonly AircraftSpec[] = LIST;

/** İrtifa eğrilerini oyun açıldıktan sonra tek tek hazırla: ilk dalaşta ya da planlamada beklenmesin (perfCurve). */
export function readyCurves(): void {
  const list = [...LIST];
  const next = (): void => {
    const s = list.pop();
    void s?.perf;
    void s?.perfDry;
    if (list.length) setTimeout(next, 50);
  };
  setTimeout(next, 2500);
}
export const SPECS: Record<string, AircraftSpec> = Object.fromEntries(LIST.map((s) => [s.id, s]));

export const ROLE_NAMES: Record<Role, string> = {
  fighter: L('Avcı', 'Fighter'),
  diveBomber: L('Pike bombardıman', 'Dive bomber'),
  bomber: L('Bombardıman', 'Bomber'),
  attacker: L('Taarruz', 'Attacker'),
};

export const ENGINE_NAMES: Record<EngineKind, string> = {
  inline: L('Sıra motor (sıvı soğutmalı)', 'Inline engine (liquid-cooled)'),
  radial: L('Radyal motor (hava soğutmalı)', 'Radial engine (air-cooled)'),
  jet: L('Turbojet', 'Turbojet'),
};

export function generationInfo(id: GenerationId): GenerationInfo {
  return GENERATIONS.find((g) => g.id === id)!;
}

/** Bu irtifada düz uçuş azami hızı (performans tablosundan). */
export function vMaxAt(s: AircraftSpec, h: number): number {
  const p = s.perf;
  const x = clamp(h / 500, 0, p.alt.length - 1.001);
  const i = Math.floor(x);
  const f = x - i;
  return p.vmax[i] + (p.vmax[i + 1] - p.vmax[i]) * f;
}

/** Ana silah grubu (nişan balistiği için). */
export function primaryGun(s: AircraftSpec): GunSpec | null {
  return s.guns[0] ?? null;
}

/** Bombanın kütlesi dahil yük kütlesi (kg). */
export function loadoutMass(l: Loadout): number {
  return l.mass;
}
