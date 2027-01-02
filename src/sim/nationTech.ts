// Ülkeye özel mühendislik (erken erişim, 2026-12-10; kullanıcı isteği: "her ülkenin geliştirmeleri kendi uçaklarına uysun;
// gelişmiş motor geliştirmesi araştırılınca her uçağı güçlendirmesin, daha spesifik olsun. Aşırı fazla olmasın").
//
//  - Ortak düğümler kimliğiyle kalır (kayıtlar, uçak önkoşulları, botlar). Ülke seçen oyuncuda o ülkenin gerçek geliştirmesinin
//    adını ve açıklamasını taşır (tech.ts `setTechNation`), etkisi ülkenin ilgili motor ailesine ya da uçaklarına daralır: İngiliz
//    "Merlin XX ve Griffon" yalnız Merlin ve Griffon'lu uçakları güçlendirir; Sabre'nin, Hercules'in kendi düğümü var.
//  - Uçak başına toplam kazanç ortak sürüme yakın kalır (ülkesiz botlar ortak etkilerle uçar): sıra motor +%6 ve +600 m, yıldız motor
//    +%12, yakıtla alçakta +%14. Daralan yalnız hangi düğümün hangi uçağa yaradığı. Bir yıldız motor ailesini tek düğüm
//    kapsıyorsa o düğüm +%12 verir (ortakta iki düğüm × %6). Gerçekte olmayan yerde kazanç yok: B4 yakıtlı Alman motorlarına C3
//    yakıtı, Peregrine'e (üretimi durdu) güç düğümü.
//  - Her ülkeye 2–3 ek düğüm (`NATION_NODES`): ülkenin kendine özgü geliştirmesi (Sabre, Oboe, R-3350, Jumo, GM-1, Mikulin,
//    Homare…). Savaşta jiroskoplu nişangâh ve G elbisesi olmayan ülkelerin (Sovyet, Japon pervanelileri; Alman pilotları) bu
//    düğümleri yalnız savaş sonrası jetlerine uygulanır ya da gizlenir; karşılığında kendi öğretileri var (Pokrışkin, donanma eğitimi).
//  - Ülkenin hiçbir uçağına yaramayan ve görünen hiçbir düğümün önkoşulu olmayan düğümler gizlenir (`NATION_HIDE`: turbo
//    süperşarj yalnız ABD'de, roket Almanya ve Japonya'da yok…).
//  - Birkaç uçağın motor önkoşulu ülkede kendi motorunun düğümüne geçer (`NATION_REQ`: MiG-3 ve Pe-8 Mikulin'den açılır).
//
// Etkiler mods.ts alanlarıyla kurulur (yeni hasar ya da uçuş kuralı yok; yalnız `wepAdd`: acil gücü olmayan motora su-metanol).
// Ülkeli bot (2026-12-10, nations.ts `botNations`) da kendi ülkesinin etkileriyle uçar; ülkesiz bot ortak ağaç ve etkilerle. Kaynaklar düğümlerin açıklamalarında anılan gerçek geliştirmeler.

import type { AircraftSpec } from './aircraft/specs';
import type { ModCategory, Era } from './tech';
import type { ModEffects } from './mods';
import type { NationId } from './nations';
import { STORES } from './aircraft/stores';
import { L } from '../i18n';

type Apply = (m: ModEffects) => void;
type Applies = (s: AircraftSpec) => boolean;
export interface NationFx { apply: Apply; applies?: Applies }

interface Variant {
  name: string;
  desc: string;
  effect?: string;
  /** Yoksa ortak etki (mods.ts EFFECTS). */
  fx?: NationFx;
}

export interface NationNode {
  id: string;
  nation: NationId;
  name: string;
  era: Era;
  cat: ModCategory;
  time: number;
  requires: string[];
  desc: string;
  effect: string;
  fx: NationFx;
}

// ------------------------------------------------------------------ motor aileleri

const eng = (re: RegExp): Applies => (s) => s.engine.kind !== 'jet' && re.test(s.engine.name);
const jetEng = (re: RegExp): Applies => (s) => s.engine.kind === 'jet' && re.test(s.engine.name);
const jet: Applies = (s) => s.engine.kind === 'jet';
const fighter: Applies = (s) => s.role === 'fighter';
const fixedGuns: Applies = (s) => s.guns.length > 0;
/** Bu füzeyi taşıyabilen uçaklar. */
const carries = (id: string): Applies => (s) => !!STORES[id]?.carriers?.includes(s.id);
const and = (...f: Applies[]): Applies => (s) => f.every((g) => g(s));
const single: Applies = (s) => !s.engine.twoStage;

const inlineP = (k: number): Apply => (m) => { m.inlinePowerMul *= k; };
const radialP = (k: number): Apply => (m) => { m.radialPowerMul *= k; };
const lowBoost = (k: number): Apply => (m) => { m.lowAltBoost += k; };
const critAdd = (h: number): Apply => (m) => { m.inlineCritAdd += h; };
const jetT = (k: number): Apply => (m) => { m.jetThrustMul *= k; };

const MERLIN = eng(/Merlin/);
const DB = eng(/Daimler-Benz/);

/** Uçak ve jet avcısı yaygın etkileri (ortak tanımla aynı). */
const GYRO: Apply = (m) => { m.aimMul *= 0.78; m.fireRangeMul *= 1.2; };
const RADAR_SIGHT: Apply = (m) => { m.aimMul *= 0.72; m.fireRangeMul *= 1.15; };
const STATIC = L('Pervaneli uçaklar +%18 statik itki', 'Piston aircraft +18% static thrust');
const LOW14 = L('Alçakta +%14 güç', '+14% power down low');
const JET_AGE = L('Jet çağı', 'Jet age');
const SWEPT_PRE = L('Ok kanat araştırmasının önkoşulu', 'Prerequisite for swept-wing research');

// ------------------------------------------------------------------ ortak düğümlerin ülke sürümleri

const VARIANTS: Record<NationId, Record<string, Variant>> = {
  uk: {
    m_vp_prop: {
      name: L('de Havilland ve Rotol sabit devirli pervaneler', 'de Havilland and Rotol constant-speed propellers'),
      desc: L('1940 yazında de Havilland ekipleri Fighter Command’ın Spitfire ve Hurricane’lerindeki iki adımlı pervaneleri sahada sabit devirliye çevirdi; Rotol’ün pervanesi de üretime girdi. Kalkış, tırmanış ve alçak hızda çok daha fazla itki.',
        'In summer 1940 de Havilland teams converted the two-pitch propellers of Fighter Command’s Spitfires and Hurricanes to constant-speed units in the field, and Rotol’s propeller went into production. Much more thrust at take-off, in the climb and at low speed.'),
      effect: STATIC,
    },
    m_v12: {
      name: L('Merlin XX ve Griffon: iki hızlı süperşarj', 'Merlin XX and Griffon: two-speed superchargers'),
      desc: L('Merlin’e iki hızlı süperşarj (1940; Hurricane II ve Lancaster’ın motoru) ve yine iki hızlı süperşarjlı, 37 litrelik Griffon (Spitfire XIV): alçakta da yüksekte de daha çok güç. Yalnız Merlin ve Griffon taşıyan uçakları güçlendirir.',
        'A two-speed supercharger for the Merlin (1940; the engine of the Hurricane II and the Lancaster) and the 37-litre Griffon, also with a two-speed supercharger (Spitfire XIV): more power both low and high. It only improves Merlin- and Griffon-powered aircraft.'),
      effect: L('Merlin ve Griffon motorları +%6 güç', 'Merlin and Griffon engines +6% power'),
      fx: { apply: inlineP(1.06), applies: eng(/Merlin|Griffon/) },
    },
    m_100oct: {
      name: L('100 oktan yakıt', '100-octane fuel'),
      desc: L('1940 baharında Fighter Command 87 oktandan 100 oktana geçti: Merlin acil durumda +12 lb takviyeyle çok daha fazla güç verir. Hercules, Centaurus ve Sabre da 100 oktanla çalıştı: bütün İngiliz pervanelilerinde alçakta fazladan güç.',
        'In spring 1940 Fighter Command switched from 87 to 100-octane fuel: in an emergency the Merlin gives much more power at +12 lb boost. The Hercules, Centaurus and Sabre ran on it too: extra low-level power for every British piston aircraft.'),
      effect: LOW14,
    },
    m_radial1: {
      name: L('Bristol kovan supaplı motorlar', 'Bristol sleeve-valve engines'),
      desc: L('Roy Fedden’in Bristol’de geliştirdiği kovan supap: silindirde dönen kovan; supap, yay ve külbütör yok. Çift sıra Hercules ve 18 silindirli Centaurus bu yapıda: yüksek devir, düzgün yanma.',
        'Roy Fedden’s sleeve valve, developed at Bristol: a rotating sleeve in the cylinder, with no poppet valves, springs or rockers. The two-row Hercules and the 18-cylinder Centaurus are built this way: high revs and smooth combustion.'),
      effect: L('Hercules ve Centaurus +%6 güç', 'Hercules and Centaurus +6% power'),
      fx: { apply: radialP(1.06), applies: eng(/Hercules|Centaurus/) },
    },
    m_2stage: {
      name: L('Merlin 61: iki kademeli süperşarj', 'Merlin 61: two-stage supercharger'),
      desc: L('Stanley Hooker’ın iki kademeli, ara soğutuculu süperşarjı (1942): Merlin yüksekte de gücünü korur, Spitfire IX Fw 190’a yetişir. Tek kademeli Merlin taşıyan uçaklarda kritik irtifa yükselir.',
        'Stanley Hooker’s two-stage, intercooled supercharger (1942): the Merlin keeps its power at altitude and the Spitfire IX can catch the Fw 190. Raises the rated altitude of aircraft with single-stage Merlins.'),
      effect: L('Tek kademeli Merlin: +600 m kritik irtifa', 'Single-stage Merlin: +600 m rated altitude'),
      fx: { apply: critAdd(600), applies: and(MERLIN, single) },
    },
    m_wep: {
      name: L('150 grade yakıt ve acil güç', '150-grade fuel and emergency power'),
      desc: L('1944 yazında V-1’leri yakalamak için Britanya hava savunmasının Spitfire IX ve Mustang III’leri 150 grade yakıtla +25 lb takviyeye çıktı. Acil güç ayarı olan İngiliz motorlarında kısa süre fazladan güç.',
        'In summer 1944, to catch the V-1s, Britain’s air-defence Spitfire IXs and Mustang IIIs went to +25 lb boost on 150-grade fuel. Extra power for short periods on British engines with an emergency rating.'),
      effect: L('Acil güç (Spitfire IX ve XIV, Hornet, Sea Fury)', 'Emergency power (Spitfire IX and XIV, Hornet, Sea Fury)'),
    },
    m_radial2: {
      name: L('Hercules XVI ve Centaurus', 'Hercules XVI and Centaurus'),
      desc: L('İki hızlı süperşarjlı Hercules VI ve XVI (1.615 bg; Beaufighter VIC ve Halifax III) ve 2.500 bg sınıfındaki 18 silindirli Centaurus (Sea Fury).',
        'The two-speed supercharged Hercules VI and XVI (1,615 hp; Beaufighter VIC and Halifax III) and the 18-cylinder Centaurus of the 2,500 hp class (Sea Fury).'),
      effect: L('Hercules ve Centaurus +%6 güç', 'Hercules and Centaurus +6% power'),
      fx: { apply: radialP(1.06), applies: eng(/Hercules|Centaurus/) },
    },
    a_laminar: {
      name: L('İnce kanat profili', 'Thin-section wing'),
      desc: L('Hawker’ın Typhoon’dan çok daha ince, yarı eliptik kanadı (Tempest V, 1944): yüksek hızda sıkıştırılabilirlik etkisi gecikir, sürükleme azalır.',
        'Hawker’s semi-elliptical wing, much thinner than the Typhoon’s (Tempest V, 1944): compressibility sets in later and drag falls at high speed.'),
      effect: L('Tempest hattı', 'Tempest line'),
    },
    p_gsuit: {
      name: L('Franks uçuş elbisesi', 'Franks flying suit'),
      desc: L('Wilbur Franks’in su dolgulu G elbisesi: savaşın ilk operasyonel G elbisesi, 1942 sonunda Kuzey Afrika çıkarmasında Fleet Air Arm pilotları giydi. Pilot yüksek G’ye daha uzun dayanır.',
        'Wilbur Franks’s water-filled anti-g suit: the first operational g-suit of the war, worn by Fleet Air Arm pilots during the North African landings in late 1942. The pilot endures high g for longer.'),
    },
    a_tub: {
      name: L('Taarruz uçaklarına ek zırh', 'Extra armour for attack aircraft'),
      desc: L('Taarruz uçaklarının motorunu, radyatörünü ve pilotunu koruyan ek zırh plakaları (Hurricane IV’te 350 libre).',
        'Extra armour plate protecting the engine, radiator and pilot of attack aircraft (350 lb on the Hurricane IV).'),
    },
    w_20mm: {
      name: L('Hispano Mk I 20 mm', 'Hispano Mk I 20 mm'),
      desc: L('Fransız Hispano-Suiza HS.404’ün İngiliz yapımı (1940): 60’lık tamburlarla beslenir; daha büyük şarjörler topların ateş süresini uzatır.',
        'The British-built Hispano-Suiza HS.404 (1940): fed from 60-round drums; bigger magazines lengthen the firing time of the cannon.'),
    },
    w_hispano: {
      name: L('Hispano Mk II: kayışlı besleme', 'Hispano Mk II: belt feed'),
      desc: L('Châtellerault tipi kayışlı besleme (1942, Spitfire VC ve Typhoon): tambur değişmez, seriler uzun ve kesintisiz.',
        'Châtellerault-type belt feed (1942, Spitfire VC and Typhoon): no drums to change, long unbroken bursts.'),
    },
    rockets: {
      name: L('RP-3 60 lb roket', 'RP-3 60 lb rocket'),
      desc: L('Kanat altı raylardan atılan 3 inçlik roket ve 60 librelik harp başlığı (1943): Typhoon’ların tank ve tren avının silahı.',
        'A 3-inch rocket with a 60 lb warhead fired from underwing rails (1943): the Typhoon’s weapon for hunting tanks and trains.'),
    },
    w_power_turret: {
      name: L('Frazer-Nash ve Boulton Paul taretleri', 'Frazer-Nash and Boulton Paul turrets'),
      desc: L('Lancaster’ın hidrolik Frazer-Nash taretleri ve Halifax’ın elektrikli Boulton Paul taretleri: nişancı hedefi çok daha iyi izler.',
        'The Lancaster’s hydraulic Frazer-Nash turrets and the Halifax’s electric Boulton Paul turrets: the gunner tracks the target far better.'),
    },
    n_reflector: {
      name: L('Barr & Stroud GM 2 nişangâhı', 'Barr & Stroud GM 2 sight'),
      desc: L('1938’den RAF avcılarının ışıklı refleks nişangâhı: pilot hedefe daha isabetli nişan alır.',
        'The RAF fighters’ illuminated reflector sight from 1938: the pilot aims more accurately.'),
    },
    n_gyro: {
      name: L('Ferranti GGS Mk II', 'Ferranti GGS Mk II'),
      desc: L('Jiroskoplu nişangâh (1944): dönüş hızından ön nişanı hesaplar. ABD bunu K-14 adıyla lisansla üretti.',
        'Gyro gunsight (1944): it computes the lead from the rate of turn. The US built it under licence as the K-14.'),
    },
    bombsight2: {
      name: L('Mk XIV bomba nişangâhı', 'Mk XIV bombsight'),
      desc: L('Bomber Command’ın hesaplayıcılı nişangâhı (1942): uçak dönerken ve tırmanırken de nişan tutar, rüzgârı ve sürüklenmeyi hesaplar.',
        'Bomber Command’s computing sight (1942): it keeps its aim while the aircraft turns or climbs and works out wind and drift.'),
    },
    n_divesight: {
      name: L('Pike bombardımanı nişanı ve eğitimi', 'Dive-bombing sight and training'),
      desc: L('Avcı-bombardıman pilotlarına dik pike, nişan işaretleri ve bırakma yüksekliği eğitimi (2nd TAF, 1944).',
        'Steep-dive, aiming-mark and release-height training for fighter-bomber pilots (2nd TAF, 1944).'),
    },
    w_heavybomb: {
      name: L('1.000 lb bombalar', '1,000 lb bombs'),
      desc: L('1.000 librelik genel amaçlı bombalar için güçlendirilmiş askı ve bomba bölmesi.', 'Strengthened racks and bomb bays for 1,000 lb general-purpose bombs.'),
    },
    f_bigtank: {
      name: L('90 galonluk terlik tankı', '90-gallon slipper tank'),
      desc: L('Spitfire’ın gövdesinin altına oturan 90 galonluk tank: Malta’ya uçuşlar ve uzun eskortlar.',
        'The 90-gallon tank that sits under the Spitfire’s fuselage: ferry flights to Malta and long escorts.'),
    },
    j_centrifugal: {
      name: L('Whittle santrifüj jet motoru', 'Whittle centrifugal jet engine'),
      desc: L('Frank Whittle’ın santrifüj kompresörlü motoru (Gloster E.28/39, 1941); Rolls-Royce’ta Welland ve Derwent olarak üretildi, Meteor’u uçurdu. Sağlam ve basit.',
        'Frank Whittle’s centrifugal-compressor engine (Gloster E.28/39, 1941); built by Rolls-Royce as the Welland and Derwent, it powered the Meteor. Rugged and simple.'),
      effect: JET_AGE,
    },
    j_nene: {
      name: L('Rolls-Royce Nene ve Derwent V', 'Rolls-Royce Nene and Derwent V'),
      desc: L('2,3 ton itkili Nene (1944) ve onun küçültülmüşü Derwent V: Meteor 1945’te dünya hız rekorunu kırdı. Rolls-Royce jetlerinin itkisi artar.',
        'The 5,000 lb-thrust Nene (1944) and its scaled-down Derwent V, with which the Meteor broke the world speed record in 1945. More thrust for Rolls-Royce jets.'),
      effect: L('Rolls-Royce jetleri +%5 itki', 'Rolls-Royce jets +5% thrust'),
      fx: { apply: jetT(1.05), applies: jetEng(/Rolls-Royce/) },
    },
    j_swept: {
      name: L('Ok kanat araştırması (Hawker P.1052)', 'Swept-wing research (Hawker P.1052)'),
      desc: L('1948’de uçan Hawker P.1052 ve Supermarine Type 510 ile 35° ok kanat denendi: geriye yatık kanat ses hızına yaklaşırken şok dalgasını geciktirir. Hunter ve Scimitar bu deneylerden doğdu. Hidrolik kumandaların da önkoşulu.',
        'The Hawker P.1052 and Supermarine Type 510, flown in 1948, tried out a 35° swept wing: sweeping the wing back delays the shock wave near the speed of sound. The Hunter and Scimitar grew out of them. Also the prerequisite for powered controls.'),
      effect: L('Hunter, Scimitar, Lightning, Buccaneer', 'Hunter, Scimitar, Lightning, Buccaneer'),
    },
    j_radarsight: {
      name: L('ARI 5820 mesafe radarı', 'ARI 5820 ranging radar'),
      desc: L('Hunter’ın burnundaki küçük mesafe radarı hedefin uzaklığını ölçüp jiroskoplu nişangâha verir: pilot uzaklığı göz kararı ayarlamaz, ön nişan tam çıkar. Javelin ve Lightning’in önleme radarları da nişangâha bağlıdır.',
        'The small ranging radar in the Hunter’s nose measures the distance to the target and feeds it to the gyro gunsight: the pilot no longer sets the range by eye and the lead comes out exact. The interception radars of the Javelin and Lightning feed the sight too.'),
      effect: L('Radarlı İngiliz avcıları: nişan hatası −%28', 'British fighters with radar: aiming error −28%'),
      fx: { apply: RADAR_SIGHT, applies: (s) => fighter(s) && !!s.radar },
    },
    j_eject: {
      name: L('Martin-Baker fırlatma koltuğu', 'Martin-Baker ejection seat'),
      desc: L('James Martin’in fırlatma koltuğu (ilk canlı deneme 1946): Meteor F.8’den itibaren İngiliz jetlerinde. Yalnız jetlere takılır.',
        'James Martin’s ejection seat (first live test 1946): in British jets from the Meteor F.8 on. Fitted to jets only.'),
    },
  },

  us: {
    m_vp_prop: {
      name: L('Hamilton Standard Hydromatic pervane', 'Hamilton Standard Hydromatic propeller'),
      desc: L('Hidrolik sabit devirli, tam tüylenebilir pervane (1938): duran motorun pervanesi rüzgâra paralel getirilir. Kalkış, tırmanış ve alçak hızda çok daha fazla itki.',
        'A hydraulic constant-speed, fully feathering propeller (1938): a dead engine’s blades can be turned edge-on to the wind. Much more thrust at take-off, in the climb and at low speed.'),
      effect: STATIC,
    },
    m_v12: {
      name: L('Allison V-1710 ve Packard V-1650', 'Allison V-1710 and Packard V-1650'),
      desc: L('Ordunun iki büyük sıvı soğutmalı motoru: Allison (P-40, P-38) ve Packard’ın lisansla ürettiği Merlin (P-51D). Daha yüksek devir ve takviye izni; yalnız bu motorları taşıyan uçaklarda.',
        'The Army’s two big liquid-cooled engines: the Allison (P-40, P-38) and the Merlin built under licence by Packard (P-51D). Higher rpm and boost limits; only for aircraft with these engines.'),
      effect: L('Allison ve Packard motorları +%6 güç', 'Allison and Packard engines +6% power'),
      fx: { apply: inlineP(1.06), applies: eng(/Allison|Packard/) },
    },
    m_100oct: {
      name: L('100/130 grade yakıt', '100/130-grade fuel'),
      desc: L('ABD’nin standart savaş yakıtı: zengin karışımda 130 performans sayısı, takviye basıncı yükseltilir. Bütün pervaneli ABD uçaklarında alçakta fazladan güç.',
        'The standard US wartime fuel: a performance number of 130 in rich mixture allows higher boost. Extra low-level power for every US piston aircraft.'),
      effect: LOW14,
    },
    m_radial1: {
      name: L('Cyclone ve Twin Wasp', 'Cyclone and Twin Wasp'),
      desc: L('Wright R-1820 Cyclone (SBD, B-17) ve Pratt & Whitney R-1830 Twin Wasp (F4F): 1930’ların sağlam yıldız motorlarına daha yüksek takviye.',
        'The Wright R-1820 Cyclone (SBD, B-17) and the Pratt & Whitney R-1830 Twin Wasp (F4F): higher boost for the rugged radials of the 1930s.'),
      effect: L('R-1820 ve R-1830 +%12 güç', 'R-1820 and R-1830 +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/R-1820|R-1830/) },
    },
    m_2stage: {
      name: L('İki kademeli süperşarj: Packard Merlin', 'Two-stage supercharger: Packard Merlin'),
      desc: L('Packard’ın lisansla ürettiği iki kademeli Merlin (V-1650) Mustang’i uzun menzilli yüksek irtifa eskortu yaptı (1943); Allison da yardımcı bir kademe aldı (V-1710-93). Tek kademeli Allison’da kritik irtifa yükselir.',
        'Packard’s licence-built two-stage Merlin (V-1650) turned the Mustang into a long-range high-altitude escort (1943); the Allison also got an auxiliary stage (V-1710-93). Raises the rated altitude of single-stage Allisons.'),
      effect: L('Tek kademeli Allison: +600 m kritik irtifa', 'Single-stage Allison: +600 m rated altitude'),
      fx: { apply: critAdd(600), applies: and(eng(/Allison/), single) },
    },
    m_wep: {
      name: L('Su enjeksiyonu (ADI)', 'Water injection (ADI)'),
      desc: L('R-2800’lerin W sürümleri silindirlere su-alkol püskürterek kısa süre fazladan güç verir (P-47D, F6F-5, F4U-4); Packard Merlin acil güçte 67 inç takviyeye çıkar.',
        'The W versions of the R-2800 spray a water-alcohol mix into the cylinders for short bursts of extra power (P-47D, F6F-5, F4U-4); the Packard Merlin goes to 67 inches of boost in emergency power.'),
      effect: L('Acil güç açılır', 'Emergency power available'),
    },
    m_radial2: {
      name: L('Double Wasp ve Twin Cyclone (2.000 bg)', 'Double Wasp and Twin Cyclone (2,000 hp)'),
      desc: L('18 silindirli Pratt & Whitney R-2800 (P-47, F6F, F4U, F8F, A-26) ve 14 silindirli Wright R-2600 (SB2C, B-25, A-20): ABD’nin savaş yıllarının beygirleri.',
        'The 18-cylinder Pratt & Whitney R-2800 (P-47, F6F, F4U, F8F, A-26) and the 14-cylinder Wright R-2600 (SB2C, B-25, A-20): the workhorses of America’s war years.'),
      effect: L('R-2800 ve R-2600 +%12 güç', 'R-2800 and R-2600 +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/R-2800|R-2600/) },
    },
    m_turbo: {
      name: L('General Electric turbo süperşarj', 'General Electric turbosupercharger'),
      desc: L('Sanford Moss’un egzozla dönen türbini motoru 9 km’ye kadar deniz seviyesi gücünde tutar: P-47D, P-38J ve B-17E’nin yüksek irtifa gücü.',
        'Sanford Moss’s exhaust-driven turbine keeps the engine at sea-level power up to 9 km: the high-altitude power of the P-47D, P-38J and B-17E.'),
    },
    a_laminar: {
      name: L('NACA laminer akış kanadı', 'NACA laminar-flow wing'),
      desc: L('NACA’nın laminer akış profilinden türetilen Mustang kanadı (1940): akış yüzeyde uzun süre düzgün kalır, yüksek hızda düşük sürükleme.',
        'The Mustang’s wing, derived from NACA’s laminar-flow sections (1940): the flow stays smooth over the surface for longer, giving low drag at high speed.'),
    },
    p_gsuit: {
      name: L('Berger G-3 G elbisesi', 'Berger G-3 anti-g suit'),
      desc: L('Şişen kesecikler sert dönüşte bacak ve karnı sıkar (1944): ABD avcı pilotları yüksek G’ye daha uzun dayandı; Kore’de F-86 pilotlarında da vardı.',
        'Inflating bladders squeeze the legs and abdomen in hard turns (1944): US fighter pilots endured high g for longer, and F-86 pilots wore them in Korea too.'),
    },
    a_tub: {
      name: L('Taarruz uçaklarına ek zırh', 'Extra armour for attack aircraft'),
      desc: L('A-20 ve A-26’da pilotu, motorları ve depoları koruyan çelik plakalar ve zırhlı cam.', 'Steel plate and armoured glass protecting the pilot, engines and tanks of the A-20 and A-26.'),
    },
    a_diveflap: {
      name: L('SBD’nin delikli pike flapları', 'The SBD’s perforated dive flaps'),
      desc: L('Douglas’ın "İsviçre peyniri" denen delikli ayrık flapları: dalış hızı sınırlanır, uçak sarsılmadan kararlı dalar (SBD, SB2C).',
        'Douglas’s perforated split flaps, nicknamed "Swiss cheese": they limit the dive speed so the aircraft dives steadily without buffeting (SBD, SB2C).'),
      effect: L('SBD', 'SBD'),
    },
    w_20mm: {
      name: L('20 mm AN/M2 top', '20 mm AN/M2 cannon'),
      desc: L('Hispano’nun ABD yapımı: P-38’in burnunda ve SB2C’nin kanadında. Daha büyük şarjörler.', 'The US-built Hispano: in the P-38’s nose and the SB2C’s wings. Larger magazines.'),
    },
    w_hispano: {
      name: L('M3 20 mm: hızlı ateş', 'M3 20 mm: faster fire'),
      desc: L('AN/M2’nin geliştirilmiş hali M3 (1945): dakikada yaklaşık 800 atım; savaştan sonra AD Skyraider’ın topu.', 'The improved M3 version of the AN/M2 (1945): about 800 rounds a minute; the cannon of the post-war AD Skyraider.'),
    },
    rockets: {
      name: L('HVAR 5 inç roket', 'HVAR 5-inch rocket'),
      desc: L('Yüksek hızlı uçak roketi ("Holy Moses", 1944): sıfır boylu raylardan atılır; P-47, F4U ve AD’lerin tank avcısı.',
        'The High Velocity Aircraft Rocket ("Holy Moses", 1944), fired from zero-length launchers: the tank killer of the P-47, F4U and AD.'),
    },
    w_power_turret: {
      name: L('Sperry ve Martin elektrikli taretleri', 'Sperry and Martin electric turrets'),
      desc: L('B-17’nin Sperry küre ve sırt taretleri, A-20G’nin Martin tareti, B-25’in Bendix tareti, B-29’un uzaktan kumandalı General Electric taretleri: nişancı hedefi çok daha iyi izler.',
        'The B-17’s Sperry ball and top turrets, the A-20G’s Martin turret, the B-25’s Bendix turret and the B-29’s remotely controlled General Electric turrets: the gunner tracks the target far better.'),
    },
    n_reflector: {
      name: L('N-3B ve Mk 8 refleks nişangâhları', 'N-3B and Mk 8 reflector sights'),
      desc: L('Ordu avcılarının N-3B’si ve donanmanın Mk 8’i: ön camdaki ışıklı nişan halkası, pilot daha isabetli nişan alır.',
        'The Army fighters’ N-3B and the Navy’s Mk 8: an illuminated aiming ring on the windscreen, so the pilot aims more accurately.'),
    },
    n_gyro: {
      name: L('K-14 jiroskoplu nişangâh', 'K-14 gyro gunsight'),
      desc: L('İngiliz GGS Mk II’nin ABD yapımı (1944; donanmada Mk 18): dönüş hızından ön nişanı hesaplar, P-51D pilotlarının sapma atışını kolaylaştırdı.',
        'The US-built British GGS Mk II (1944; Mk 18 in the Navy): it computes the lead from the rate of turn and made deflection shooting easier for P-51D pilots.'),
    },
    bombsight2: {
      name: L('Norden M-9 ve C-1 otomatik pilotu', 'Norden M-9 and C-1 autopilot'),
      desc: L('Jiroskoplu Norden nişangâhı bomba koşusunda otomatik pilotla uçağı kendisi yönetir; rüzgârı ve sürüklenmeyi hesaplar.',
        'On the bomb run the gyro-stabilised Norden steers the aircraft itself through the autopilot, working out wind and drift.'),
    },
    j_centrifugal: {
      name: L('General Electric I-40 (J33)', 'General Electric I-40 (J33)'),
      desc: L('Whittle’ın motorundan geliştirilen santrifüj I-40 (J33, 1944): F-80 Shooting Star’ı uçurdu.', 'The centrifugal I-40 (J33, 1944), developed from Whittle’s engine: it powered the F-80 Shooting Star.'),
      effect: JET_AGE,
    },
    j_axial: {
      name: L('General Electric J35 (eksenel)', 'General Electric J35 (axial)'),
      desc: L('ABD’nin ilk eksenel akışlı turbojeti (TG-180, 1944); Allison üretimiyle F-84’ü uçurdu.', 'America’s first axial-flow turbojet (TG-180, 1944); built by Allison, it powered the F-84.'),
      effect: JET_AGE,
    },
    j_nene: {
      name: L('General Electric J47', 'General Electric J47'),
      desc: L('J35’ten türetilen J47 (1948): F-86 Sabre’ın motoru, ABD’de en çok üretilen jet motoru.', 'The J47, derived from the J35 (1948): the engine of the F-86 Sabre and the most-produced US jet engine.'),
      effect: L('ABD jetleri +%5 itki', 'US jets +5% thrust'),
    },
    j_swept: {
      name: L('Ok kanat (35°)', 'Swept wing (35°)'),
      desc: L('Alman savaş araştırmalarından yararlanan North American, XP-86’yı 35° ok kanatla yeniden çizdi (1945): ses hızına yaklaşan avcı.',
        'Drawing on German wartime research, North American redesigned the XP-86 with a 35° swept wing (1945): a fighter approaching the speed of sound.'),
      effect: L('F-86', 'F-86'),
    },
    j_radarsight: {
      name: L('A-1CM nişangâhı ve APG-30', 'A-1CM sight and APG-30'),
      desc: L('F-86’nın burnundaki APG-30 mesafe radarı A-1CM nişangâhına bağlanır: ön nişan tam verilir. Yalnız F-86’ya sığar.',
        'The APG-30 ranging radar in the F-86’s nose feeds the A-1CM gunsight, giving the exact lead. It only fits the F-86.'),
      effect: L('F-86 nişan hatası −%28', 'F-86 aiming error −28%'),
      fx: { apply: RADAR_SIGHT, applies: and(jetEng(/J47/), fighter) },
    },
  },

  de: {
    m_vp_prop: {
      name: L('VDM otomatik adımlı pervane', 'VDM automatic-pitch propeller'),
      desc: L('VDM’nin elektrikli adım ayarlı pervanesi: Bf 109 F’ten itibaren pervane adımını motor devrine göre kendisi ayarlar. Kalkış, tırmanış ve alçak hızda çok daha fazla itki.',
        'VDM’s electrically adjusted propeller: from the Bf 109 F on it sets its own pitch to the engine rpm. Much more thrust at take-off, in the climb and at low speed.'),
      effect: STATIC,
    },
    m_v12: {
      name: L('Daimler-Benz DB 601 ve 605', 'Daimler-Benz DB 601 and 605'),
      desc: L('Doğrudan yakıt püskürtmeli ters V12: eksi G’de susmaz. DB 601E’den DB 605’e devir ve sıkıştırma arttı; Bf 109, Bf 110, Me 410 ve He 177’nin motorları güçlenir.',
        'An inverted V12 with direct fuel injection that does not cut out under negative g. From the DB 601E to the DB 605 rpm and compression rose; more power for the Bf 109, Bf 110, Me 410 and He 177.'),
      effect: L('Daimler-Benz motorları +%6 güç', 'Daimler-Benz engines +6% power'),
      fx: { apply: inlineP(1.06), applies: DB },
    },
    m_100oct: {
      name: L('C3 yakıt (~96 oktan)', 'C3 fuel (~96 octane)'),
      desc: L('Sentetik yüksek oktanlı C3 benzini (B4’ün 87 oktanına karşı): BMW 801 ve Daimler-Benz motorlarında daha yüksek takviye basıncı.',
        'Synthetic high-octane C3 petrol (against the 87 octane of B4): higher boost for the BMW 801 and Daimler-Benz engines.'),
      effect: L('Daimler-Benz ve BMW 801: alçakta +%14 güç', 'Daimler-Benz and BMW 801: +14% power down low'),
      fx: { apply: lowBoost(0.14), applies: eng(/Daimler-Benz|BMW 801/) },
    },
    m_radial1: {
      name: L('BMW 132 ve Gnome-Rhône 14M', 'BMW 132 and Gnome-Rhône 14M'),
      desc: L('Lisanslı Pratt & Whitney Hornet’ten gelen BMW 132 (Hs 123) ve Fransa’dan alınan Gnome-Rhône 14M (Hs 129 B): bakım ve takviye iyileştirmeleri.',
        'The BMW 132 (Hs 123), descended from the licence-built Pratt & Whitney Hornet, and the Gnome-Rhône 14M taken from France (Hs 129 B): maintenance and boost improvements.'),
      effect: L('BMW 132 ve Gnome-Rhône +%12 güç', 'BMW 132 and Gnome-Rhône +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/BMW 132|Gnome/) },
    },
    m_2stage: {
      name: L('DB 605AS: büyük süperşarj', 'DB 605AS: larger supercharger'),
      desc: L('DB 603’ün daha büyük süperşarjı DB 605’e takıldı (1944, Bf 109 G-6/AS ve G-14/AS): motor daha yüksekte tam gücünü verir. Daimler-Benz motorlarında kritik irtifa yükselir.',
        'The DB 603’s larger supercharger fitted to the DB 605 (1944, Bf 109 G-6/AS and G-14/AS): the engine gives full power higher up. Raises the rated altitude of Daimler-Benz engines.'),
      effect: L('Daimler-Benz: +600 m kritik irtifa', 'Daimler-Benz: +600 m rated altitude'),
      fx: { apply: critAdd(600), applies: and(DB, single) },
    },
    m_wep: {
      name: L('MW 50 ve C3 püskürtme', 'MW 50 and C3 injection'),
      desc: L('Su-metanol (MW 50) DB 605 ve Jumo 213’te, emme manifolduna C3 yakıtı püskürtme BMW 801’de kısa süre fazladan güç verir (1944).',
        'Water-methanol (MW 50) on the DB 605 and Jumo 213, and C3 fuel sprayed into the BMW 801’s supercharger intake, give extra power for short periods (1944).'),
      effect: L('Acil güç: Bf 109 G, Fw 190 A ve D', 'Emergency power: Bf 109 G, Fw 190 A and D'),
    },
    m_radial2: {
      name: L('BMW 801 ve Kommandogerät', 'BMW 801 and the Kommandogerät'),
      desc: L('14 silindirli BMW 801 ve tek kollu motor yönetimi Kommandogerät: pilot yalnız gaz kolunu oynatır; pervane adımı, karışım, ateşleme ve süperşarj kademesi kendiliğinden ayarlanır. Fw 190 A ve Do 217 E.',
        'The 14-cylinder BMW 801 and its single-lever engine manager, the Kommandogerät: the pilot moves only the throttle, and pitch, mixture, ignition and supercharger gear are set automatically. Fw 190 A and Do 217 E.'),
      effect: L('BMW 801 +%12 güç', 'BMW 801 +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/BMW 801/) },
    },
    a_laminar: {
      name: L('Yüksek hız profilleri', 'High-speed aerofoils'),
      desc: L('Göttingen ve Braunschweig’in yüksek hız rüzgâr tünellerinde ince kanat profilleri: ok kanat araştırmasının önkoşulu.',
        'Thin wing sections from the high-speed wind tunnels at Göttingen and Braunschweig: a prerequisite for swept-wing research.'),
      effect: SWEPT_PRE,
    },
    a_tub: {
      name: L('Hs 129’un zırhlı kokpiti', 'The Hs 129’s armoured cockpit'),
      desc: L('Hs 129 B’nin kaynaklı çelik kokpit küveti ve 75 mm’lik zırhlı ön camı: alçaktan gelen hafif uçaksavar ateşine dayanır.',
        'The Hs 129 B’s welded steel cockpit tub and 75 mm armoured windscreen: it stands up to light flak at low level.'),
    },
    a_diveflap: {
      name: L('Ju 88’in pike frenleri', 'The Ju 88’s dive brakes'),
      desc: L('Kanat altındaki ızgara pike frenleri ve otomatik toparlanma: Ju 88 A pike bombardımanı da yapar.', 'Slatted dive brakes under the wings and automatic pull-out: the Ju 88 A can dive-bomb too.'),
      effect: L('Ju 88', 'Ju 88'),
    },
    w_20mm: {
      name: L('MG FF/M 20 mm', 'MG FF/M 20 mm'),
      desc: L('Oerlikon kökenli MG FF’nin mayın mermili sürümü (1940): Bf 109 E ve Bf 110’un topları; daha büyük tamburlar.', 'The mine-shell version of the Oerlikon-derived MG FF (1940): the cannon of the Bf 109 E and Bf 110; larger drums.'),
    },
    w_hispano: {
      name: L('MG 151/20 ve mayın mermisi', 'MG 151/20 and the mine shell'),
      desc: L('Kayışlı, yüksek namlu hızlı MG 151/20 ve ince cidarlı, bol patlayıcılı mayın mermisi (Minengeschoss): her isabet daha ağır hasar verir.',
        'The belt-fed, high-velocity MG 151/20 and the thin-walled, heavily filled mine shell (Minengeschoss): every hit does more damage.'),
    },
    w_30mm: {
      name: L('MK 108 30 mm', 'MK 108 30 mm'),
      desc: L('Rheinmetall-Borsig’in kısa namlulu, mayın mermili topu: üç isabet bir ağır bombardıman uçağını düşürür. Bf 109 G’ye burun topu seçeneği.',
        'Rheinmetall-Borsig’s short-barrelled mine-shell cannon: three hits bring down a heavy bomber. A hub-cannon option for the Bf 109 G.'),
    },
    w_power_turret: {
      name: L('Elektrikli ve uzaktan kumandalı taretler', 'Electric and remote-controlled turrets'),
      desc: L('Do 217’nin elektrikli EDL 131 tareti ve He 177’nin uzaktan kumandalı FDL 131 taretleri: nişancı hedefi çok daha iyi izler.',
        'The Do 217’s electric EDL 131 turret and the He 177’s remote-controlled FDL 131 barbettes: the gunner tracks the target far better.'),
    },
    n_reflector: {
      name: L('Revi C/12D nişangâhı', 'Revi C/12D sight'),
      desc: L('Carl Zeiss yapımı Revi C/12D refleks nişangâhı: Bf 109 E’den Fw 190 A’ya Alman avcılarının nişangâhı.', 'The Revi C/12D reflector sight by Carl Zeiss: the gunsight of German fighters from the Bf 109 E to the Fw 190 A.'),
    },
    n_gyro: {
      name: L('EZ 42 Adler jiroskoplu nişangâh', 'EZ 42 Adler gyro sight'),
      desc: L('Askania’nın jiroskoplu nişangâhı (1944): ön nişanı hesaplar; savaşın sonunda Fw 190’ların ve Me 262’lerin bir kısmına takıldı.',
        'Askania’s gyro gunsight (1944): it computes the lead; late in the war it was fitted to some Fw 190s and Me 262s.'),
    },
    bombsight2: {
      name: L('Lotfe 7D bomba nişangâhı', 'Lotfe 7D bombsight'),
      desc: L('Zeiss’in jiroskopla dengelenen Lotfernrohr 7’si: otomatik pilota bağlanır, rüzgârı ve sürüklenmeyi hesaplar. He 111, Ju 88, Do 217 ve He 177’de.',
        'Zeiss’s gyro-stabilised Lotfernrohr 7: linked to the autopilot, it works out wind and drift. On the He 111, Ju 88, Do 217 and He 177.'),
    },
    n_divesight: {
      name: L('Stuvi nişangâhı ve otomatik toparlanma', 'Stuvi sight and automatic pull-out'),
      desc: L('Ju 87’nin pike nişangâhı (Sturzkampfvisier) ve bombayı bırakınca uçağı kendiliğinden toparlayan Abfangautomatik.',
        'The Ju 87’s dive sight (Sturzkampfvisier) and the Abfangautomatik, which pulls the aircraft out by itself after release.'),
    },
    w_heavybomb: {
      name: L('SC 1000 "Hermann"', 'SC 1000 "Hermann"'),
      desc: L('1.000 kg’lık genel amaçlı SC 1000 ve 500 kg’lık bombalar için güçlendirilmiş askılar.', 'Strengthened racks for the 1,000 kg SC 1000 general-purpose bomb and 500 kg bombs.'),
    },
    f_bigtank: {
      name: L('300 litrelik atılabilir tank', '300-litre drop tank'),
      desc: L('Bf 109 ve Fw 190’ın gövde altı 300 litrelik tankı: daha uzun önleme ve eskort uçuşları.', 'The 300-litre belly tank of the Bf 109 and Fw 190: longer interception and escort flights.'),
    },
    f_internal: {
      name: L('Kokpit arkası ek depo', 'Rear-fuselage auxiliary tank'),
      desc: L('Fw 190 A-8’in kokpit arkasındaki 115 litrelik ek deposu gibi: dolu iken ağırlık merkezi arkaya kayar.', 'Like the 115-litre auxiliary tank behind the Fw 190 A-8’s cockpit: when full it moves the centre of gravity aft.'),
    },
    j_centrifugal: {
      name: L('Heinkel HeS 3: ilk jet uçuşu', 'Heinkel HeS 3: the first jet flight'),
      desc: L('Hans von Ohain’in santrifüj kompresörlü motoru 27 Ağustos 1939’da He 178’i uçurdu: dünyanın ilk turbojetli uçuşu.',
        'Hans von Ohain’s centrifugal-compressor engine flew the He 178 on 27 August 1939: the world’s first turbojet flight.'),
      effect: JET_AGE,
    },
    j_axial: {
      name: L('Junkers Jumo 004 (eksenel)', 'Junkers Jumo 004 (axial)'),
      desc: L('Anselm Franz’ın eksenel akışlı motoru, seri üretime giren ilk turbojet (1944): Me 262 ve Ar 234’ü uçurur. Kıt nikel yüzünden ömrü 10–25 saat.',
        'Anselm Franz’s axial-flow engine, the first turbojet in series production (1944): it powers the Me 262 and Ar 234. Scarce nickel limited its life to 10–25 hours.'),
      effect: JET_AGE,
    },
    j_nene: {
      name: L('Klimov VK-1 (Doğu Almanya)', 'Klimov VK-1 (East Germany)'),
      desc: L('Nene’den türetilen Sovyet VK-1: Doğu Almanya’nın MiG-15 ve Il-28’lerinin motoru.', 'The Soviet VK-1, derived from the Nene: the engine of East Germany’s MiG-15s and Il-28s.'),
      effect: L('VK-1 +%5 itki', 'VK-1 +5% thrust'),
      fx: { apply: jetT(1.05), applies: jetEng(/VK-1/) },
    },
    j_swept: {
      name: L('Ok kanat (Busemann)', 'Swept wing (Busemann)'),
      desc: L('Adolf Busemann’ın 1935 Volta kongresinde sunduğu ok kanat kuramı; Alman savaş araştırmaları savaştan sonra MiG-15’e ve Sabre’a da yol açtı.',
        'The swept-wing theory Adolf Busemann presented at the 1935 Volta conference; German wartime research later fed into the MiG-15 and the Sabre too.'),
      effect: L('MiG-15, F-84F ve Sabre', 'MiG-15, F-84F and Sabre'),
    },
    j_eject: {
      name: L('Heinkel fırlatma koltuğu', 'Heinkel ejection seat'),
      desc: L('Heinkel’in fırlatma koltuğu He 162’de standarttı; ilk gerçek fırlatma kurtuluşu Ocak 1942’de He 280 deneme uçağından. Yalnız jetlere takılır.',
        'Heinkel’s ejection seat was standard in the He 162; the first real ejection escape was from the He 280 test aircraft in January 1942. Fitted to jets only.'),
    },
    j_radarsight: {
      name: L('SRD-1M radar telemetresi', 'SRD-1M ranging radar'),
      desc: L('MiG-15bis’in burnundaki SRD-1M mesafe radarı nişangâha bağlanır: ön nişan tam verilir. Doğu Almanya’nın MiG-15’lerine.',
        'The MiG-15bis’s SRD-1M ranging radar in the nose feeds the gunsight, giving the exact lead. For East Germany’s MiG-15s.'),
      effect: L('MiG-15 nişan hatası −%28', 'MiG-15 aiming error −28%'),
      fx: { apply: RADAR_SIGHT, applies: and(jetEng(/VK-1/), fighter) },
    },
  },

  su: {
    m_vp_prop: {
      name: L('VISh-61 sabit devirli pervane', 'VISh-61 constant-speed propeller'),
      desc: L('VISh serisi hidrolik sabit devirli pervaneler (VISh-61P): Yak ve LaGG avcılarında kalkış, tırmanış ve alçak hızda daha fazla itki.',
        'The VISh series of hydraulic constant-speed propellers (VISh-61P): more thrust at take-off, in the climb and at low speed for the Yak and LaGG fighters.'),
      effect: STATIC,
    },
    m_v12: {
      name: L('Klimov M-105PF', 'Klimov M-105PF'),
      desc: L('Hispano-Suiza 12Y’den gelen Klimov motoru, zorlanmış alçak irtifa ayarıyla (PF, 1942) daha çok güç verir: Yak, LaGG ve Pe-2’nin motoru. Yalnız Klimov motorlarında.',
        'The Klimov engine, descended from the Hispano-Suiza 12Y, gives more power with its uprated low-altitude setting (PF, 1942): the engine of the Yaks, LaGG and Pe-2. Klimov engines only.'),
      effect: L('Klimov motorları +%6 güç', 'Klimov engines +6% power'),
      fx: { apply: inlineP(1.06), applies: eng(/Klimov/) },
    },
    m_100oct: {
      name: L('Ödünç Verme yüksek oktan katkısı', 'Lend-Lease high-octane blending'),
      desc: L('ABD’den gelen yüksek oktanlı benzin ve katkılarla Sovyet uçak yakıtı iyileşti (1942’den): takviye basıncı yükseltilir, alçakta fazladan güç.',
        'High-octane petrol and blending agents shipped from the US improved Soviet aviation fuel (from 1942): higher boost and extra power down low.'),
      effect: LOW14,
    },
    m_radial1: {
      name: L('M-88B ve M-62', 'M-88B and M-62'),
      desc: L('Gnome-Rhône 14K soyundan çift sıra M-88B (Il-4) ve Wright Cyclone soyundan M-62 (I-16): takviye ve soğutma iyileştirmeleri.',
        'The two-row M-88B (Il-4), descended from the Gnome-Rhône 14K, and the M-62 (I-16), descended from the Wright Cyclone: boost and cooling improvements.'),
      effect: L('M-88B ve M-62 +%12 güç', 'M-88B and M-62 +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/M-88|M-62/) },
    },
    m_2stage: {
      name: L('Yüksek irtifa süperşarjı (M-105PD)', 'High-altitude supercharger (M-105PD)'),
      desc: L('Dollezhal’in iki kademeli süperşarjlı M-105PD’si (Yak-9PD, 1943) ve yüksek irtifa denemeleri: Klimov ve Mikulin motorlarında kritik irtifa yükselir.',
        'Dollezhal’s two-stage supercharged M-105PD (Yak-9PD, 1943) and the high-altitude trials: raises the rated altitude of Klimov and Mikulin engines.'),
      effect: L('Sovyet V12’ler: +600 m kritik irtifa', 'Soviet V12s: +600 m rated altitude'),
    },
    m_wep: {
      name: L('Forsaj: ASh-82FN', 'Forsazh: ASh-82FN'),
      desc: L('Doğrudan yakıt püskürtmeli ASh-82FN’nin zorlanmış (forsaj) rejimi: La-5FN ve La-7’de kısa süre fazladan güç (1943).',
        'The boosted (forsazh) rating of the direct-injection ASh-82FN: extra power for short periods on the La-5FN and La-7 (1943).'),
      effect: L('Acil güç: La-5FN ve La-7', 'Emergency power: La-5FN and La-7'),
    },
    m_radial2: {
      name: L('Shvetsov ASh-82FN', 'Shvetsov ASh-82FN'),
      desc: L('14 silindirli, 1.850 bg’lik ASh-82FN (1943): yakıt püskürtmeli, eksi G’de susmaz. La-5FN, La-7 ve Tu-2’nin motoru.',
        'The 14-cylinder, 1,850 hp ASh-82FN (1943): fuel-injected, so it does not cut out under negative g. The engine of the La-5FN, La-7 and Tu-2.'),
      effect: L('ASh-82 +%12 güç', 'ASh-82 +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/ASh-82/) },
    },
    self_sealing: {
      name: L('Korumalı depo ve egzoz gazı dolgusu', 'Protected tanks and exhaust-gas inerting'),
      desc: L('Kendini sızdırmaz depolar ve boşalan depoya soğutulmuş egzoz gazı dolduran sistem (Yak, La): sızıntı, yangın ve infilak ihtimali azalır.',
        'Self-sealing tanks and a system that fills the emptying tanks with cooled exhaust gas (Yak, La): leaks, fires and explosions become much less likely.'),
    },
    a_laminar: {
      name: L('TsAGI yüksek hız profilleri', 'TsAGI high-speed aerofoils'),
      desc: L('TsAGI’nin ince, yüksek hız kanat profilleri ve rüzgâr tüneli çalışmaları: ok kanatlı MiG-15’in önkoşulu.', 'TsAGI’s thin high-speed wing sections and wind-tunnel work: a prerequisite for the swept-wing MiG-15.'),
      effect: SWEPT_PRE,
    },
    a_tub: {
      name: L('Il-2’nin zırhlı gövdesi', 'The Il-2’s armoured hull'),
      desc: L('Motoru, pilotu ve depoları saran, yük taşıyan çelik zırh gövde (bronekorpus): Il-2 hattını açar.', 'A load-bearing steel armoured shell (bronekorpus) around the engine, pilot and tanks: opens the Il-2 line.'),
    },
    a_diveflap: {
      name: L('Pe-2’nin pike frenleri', 'The Pe-2’s dive brakes'),
      desc: L('Kanat altındaki ızgara pike frenleri: Pe-2 dik dalışla bomba atabilir.', 'Slatted dive brakes under the wings: the Pe-2 can bomb in a steep dive.'),
      effect: L('Pe-2', 'Pe-2'),
    },
    w_20mm: {
      name: L('ShVAK 20 mm', 'ShVAK 20 mm'),
      desc: L('Kayışlı ShVAK topu: Yak ve La avcılarının pervane göbeğinden ateş eden topu; daha büyük mühimmat kutuları.', 'The belt-fed ShVAK: the cannon firing through the propeller hub of the Yak and La fighters; bigger ammunition boxes.'),
    },
    w_hispano: {
      name: L('Berezin B-20', 'Berezin B-20'),
      desc: L('ShVAK’tan çok hafif, aynı mermiyi atan B-20 (1944): La-7 ve Yak-3’ün topu; daha uzun seriler.', 'The B-20 (1944), far lighter than the ShVAK and firing the same round: the cannon of the La-7 and Yak-3; longer bursts.'),
    },
    rockets: {
      name: L('RS-82 ve RS-132 roketleri', 'RS-82 and RS-132 rockets'),
      desc: L('Kanat altı raylardan atılan 82 ve 132 mm roketler: Halhin Gol’de I-16’lardan (1939) Il-2’nin taarruzlarına.', 'The 82 and 132 mm rockets fired from underwing rails: from the I-16s at Khalkhin Gol (1939) to the Il-2’s ground attacks.'),
    },
    n_reflector: {
      name: L('PBP-1 refleks nişangâhı', 'PBP-1 reflector sight'),
      desc: L('Sovyet avcılarının ışıklı nişangâhı (I-16’dan Yak-3’e): pilot hedefe daha isabetli nişan alır.', 'The Soviet fighters’ illuminated gunsight (from the I-16 to the Yak-3): the pilot aims more accurately.'),
    },
    n_gyro: {
      name: L('ASP jiroskoplu nişangâh (jetler)', 'ASP gyro gunsight (jets)'),
      desc: L('Sovyet avcıları savaşı PBP-1 ile bitirdi; jiroskoplu ASP nişangâhları savaştan sonra jetlere geldi (MiG-15). Yalnız jet avcılarına.',
        'Soviet fighters ended the war with the PBP-1; the ASP gyro sights came after the war, with the jets (MiG-15). Jet fighters only.'),
      effect: L('Jet avcıları: nişan hatası −%22, menzil +%20', 'Jet fighters: aiming error −22%, range +20%'),
      fx: { apply: GYRO, applies: and(jet, fixedGuns) },
    },
    w_heavybomb: {
      name: L('FAB-1000 bombası', 'FAB-1000 bomb'),
      desc: L('1.000 kg’lık FAB-1000 ve 500 kg’lık FAB-500 için güçlendirilmiş askılar; en büyük bombardımanlarda FAB-1500 ve FAB-3000 de.', 'Strengthened racks for the 1,000 kg FAB-1000 and the 500 kg FAB-500; the biggest bombers can also take the FAB-1500 and FAB-3000.'),
    },
    f_bigtank: {
      name: L('Büyük atılabilir tanklar', 'Larger drop tanks'),
      desc: L('Daha büyük kanat altı tankları: eskort ve uzun önleme uçuşları.', 'Bigger underwing tanks: escort and long interception flights.'),
    },
    j_centrifugal: {
      name: L('Nene ve Derwent satın alımı', 'The Nene and Derwent purchase'),
      desc: L('1946’da İngiltere’den satın alınan Nene ve Derwent motorları kopyalanıp RD-45 ve RD-500 oldu: Sovyet santrifüj jetlerinin başlangıcı.',
        'The Nene and Derwent engines bought from Britain in 1946 were copied as the RD-45 and RD-500: the start of Soviet centrifugal jets.'),
      effect: JET_AGE,
    },
    j_axial: {
      name: L('RD-10 ve RD-20 (ele geçirilen motorlar)', 'RD-10 and RD-20 (captured engines)'),
      desc: L('Ele geçirilen Jumo 004 ve BMW 003, Sovyetlerde RD-10 ve RD-20 adıyla üretildi (1946): Su-9 ve MiG-9’u uçurur.',
        'Captured Jumo 004s and BMW 003s were built in the USSR as the RD-10 and RD-20 (1946): they power the Su-9 and MiG-9.'),
      effect: JET_AGE,
    },
    j_nene: {
      name: L('Klimov VK-1', 'Klimov VK-1'),
      desc: L('Klimov’un RD-45’i (Nene) büyüterek geliştirdiği VK-1 (1949): MiG-15bis, Il-28 ve Tu-14’ün motoru.', 'The VK-1 (1949), Klimov’s enlarged development of the RD-45 (Nene): the engine of the MiG-15bis, Il-28 and Tu-14.'),
      effect: L('VK-1 +%5 itki', 'VK-1 +5% thrust'),
      fx: { apply: jetT(1.05), applies: jetEng(/VK-1/) },
    },
    j_swept: {
      name: L('Ok kanat (TsAGI, 35°)', 'Swept wing (TsAGI, 35°)'),
      desc: L('TsAGI’nin ok kanat çalışmaları ve ele geçirilen Alman verileri: MiG-15’in 35°’lik kanadı (1947).', 'TsAGI’s swept-wing work and captured German data: the MiG-15’s 35° wing (1947).'),
      effect: L('MiG-15', 'MiG-15'),
    },
    j_radarsight: {
      name: L('ASP-3N ve SRD-1M radar telemetresi', 'ASP-3N and SRD-1M ranging radar'),
      desc: L('MiG-15bis’in burnundaki SRD-1M mesafe radarı nişangâha bağlanır: ön nişan tam verilir.', 'The MiG-15bis’s SRD-1M ranging radar in the nose feeds the gunsight, giving the exact lead.'),
      effect: L('MiG-15 nişan hatası −%28', 'MiG-15 aiming error −28%'),
      fx: { apply: RADAR_SIGHT, applies: and(jetEng(/VK-1/), fighter) },
    },
  },

  jp: {
    m_vp_prop: {
      name: L('Sumitomo sabit devirli pervane', 'Sumitomo constant-speed propeller'),
      desc: L('Hamilton Standard lisansıyla Sumitomo’nun ürettiği sabit devirli pervaneler: kalkış, tırmanış ve alçak hızda çok daha fazla itki.',
        'Constant-speed propellers built by Sumitomo under Hamilton Standard licence: much more thrust at take-off, in the climb and at low speed.'),
      effect: STATIC,
    },
    m_v12: {
      name: L('Kawasaki Ha-40 (DB 601 lisansı)', 'Kawasaki Ha-40 (DB 601 licence)'),
      desc: L('Kawasaki’nin lisansla ürettiği DB 601A: Japonya’nın tek önemli sıvı soğutmalı avcı motoru, Ki-61 Hien’in motoru. Üretim ve bakım iyileştirmeleri.',
        'Kawasaki’s licence-built DB 601A: Japan’s only significant liquid-cooled fighter engine, powering the Ki-61 Hien. Production and maintenance improvements.'),
      effect: L('Ha-40 +%6 güç', 'Ha-40 +6% power'),
      fx: { apply: inlineP(1.06), applies: eng(/Ha-40/) },
    },
    m_100oct: {
      name: L('91 oktan yakıt', '91-octane fuel'),
      desc: L('Ordunun ve donanmanın 87 oktandan 91 oktana geçişi: takviye basıncı yükseltilir. 100 oktan Japonya’da hep kıt kaldı.',
        'The Army and Navy moved from 87 to 91-octane fuel, allowing higher boost. 100-octane fuel stayed scarce in Japan throughout.'),
      effect: LOW14,
    },
    m_radial1: {
      name: L('Nakajima Sakae ve Ha-109', 'Nakajima Sakae and Ha-109'),
      desc: L('Nakajima’nın 14 silindirli çift sıra motorları: hafif Sakae (A6M, Ki-43, B5N), daha büyük Ha-109 (Ki-44) ve Ki-21’in Ha-5’i.',
        'Nakajima’s 14-cylinder two-row engines: the light Sakae (A6M, Ki-43, B5N), the bigger Ha-109 (Ki-44) and the Ki-21’s Ha-5.'),
      effect: L('Nakajima 14 silindirli motorlar +%12 güç', 'Nakajima 14-cylinder engines +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/Sakae|Ha-25|Ha-109|Ha-5\b/) },
    },
    m_2stage: {
      name: L('Yüksek irtifa süperşarj ayarları', 'High-altitude supercharger settings'),
      desc: L('B-29’lara karşı yüksekte güç kaybını azaltan süperşarj ayarları (1944): Ha-40’ın kritik irtifası yükselir.', 'Supercharger settings that cut the power loss at height, against the B-29s (1944): raises the Ha-40’s rated altitude.'),
      effect: L('Ha-40: +600 m kritik irtifa', 'Ha-40: +600 m rated altitude'),
    },
    m_wep: {
      name: L('Su-metanol püskürtme', 'Water-methanol injection'),
      desc: L('Homare 21 ve Kasei 23’e su-metanol püskürtülür (1944): kalkışta ve dövüşte kısa süre fazladan güç. Ki-84, N1K2 ve J2M3’te.',
        'Water-methanol is injected into the Homare 21 and Kasei 23 (1944): extra power for short periods at take-off and in combat. On the Ki-84, N1K2 and J2M3.'),
      effect: L('Acil güç: Ki-84, N1K2, J2M3', 'Emergency power: Ki-84, N1K2, J2M3'),
      fx: { apply: (m) => { m.wepAdd = Math.max(m.wepAdd, 0.1); }, applies: eng(/Homare|Ha-45|Kasei 23/) },
    },
    m_radial2: {
      name: L('Mitsubishi Kasei, Ha-104 ve Kinsei 62', 'Mitsubishi Kasei, Ha-104 and Kinsei 62'),
      desc: L('Mitsubishi’nin büyük motorları: 14 silindirli Kasei (G4M, B6N, J2M), 18 silindirli Ha-104 (Ki-67) ve yakıt püskürtmeli Kinsei 62 (D4Y3; ordunun Ha-112-II’si, Ki-102).',
        'Mitsubishi’s big engines: the 14-cylinder Kasei (G4M, B6N, J2M), the 18-cylinder Ha-104 (Ki-67) and the fuel-injected Kinsei 62 (D4Y3; the Army’s Ha-112-II, Ki-102).'),
      effect: L('Kasei, Ha-104, Kinsei 62 +%12 güç', 'Kasei, Ha-104, Kinsei 62 +12% power'),
      fx: { apply: radialP(1.12), applies: eng(/Kasei|Ha-104|Ha-112|Kinsei 6/) },
    },
    self_sealing: {
      name: L('Korumalı depolar ve CO2 söndürücü', 'Protected tanks and CO2 extinguishers'),
      desc: L('Savaşın ikinci yarısında Japon uçaklarına kauçuk kaplı depolar ve karbondioksitli yangın söndürücüler geldi (A6M5c, Ki-84): sızıntı ve yangın azalır.',
        'In the second half of the war Japanese aircraft received rubber-lined tanks and carbon-dioxide fire extinguishers (A6M5c, Ki-84): fewer leaks and fires.'),
    },
    a_laminar: {
      name: L('İnce kanat profilleri', 'Thin wing sections'),
      desc: L('Akışın kanat yüzeyinde uzun süre düzgün kaldığı ince profiller: ok kanat araştırmasının önkoşulu.', 'Thin sections over which the flow stays smooth for longer: a prerequisite for swept-wing research.'),
      effect: SWEPT_PRE,
    },
    a_tub: {
      name: L('Taarruz uçaklarına zırh', 'Armour for attack aircraft'),
      desc: L('Ki-51 ve Ki-102’nin motorunu ve mürettebatını alttan koruyan zırh plakaları.', 'Armour plate protecting the engine and crew of the Ki-51 and Ki-102 from below.'),
    },
    a_diveflap: {
      name: L('D3A’nın pike frenleri', 'The D3A’s dive brakes'),
      desc: L('Kanat altındaki pike frenleri dalış hızını sınırlar: D3A ve D4Y kararlı ve isabetli dalar.', 'Dive brakes under the wings limit the diving speed: the D3A and D4Y dive steadily and accurately.'),
      effect: L('Pike uçakları', 'Dive bombers'),
    },
    w_20mm: {
      name: L('Type 99 20 mm: 100’lük tambur', 'Type 99 20 mm: 100-round drum'),
      desc: L('Oerlikon lisanslı Type 99-1 topu 60’lık tamburdan 100’lük tambura geçti (A6M3, 1942); sonra kayışlı besleme geldi.',
        'The Oerlikon-licensed Type 99-1 cannon went from a 60-round to a 100-round drum (A6M3, 1942); belt feed came later.'),
    },
    w_hispano: {
      name: L('Type 99-2 ve Ho-5', 'Type 99-2 and Ho-5'),
      desc: L('Donanmanın uzun namlulu, yüksek namlu hızlı Type 99-2 topu ve ordunun Browning tipi Ho-5’i (1943): daha uzun, öldürücü seriler.',
        'The Navy’s long-barrelled, high-velocity Type 99-2 and the Army’s Browning-type Ho-5 (1943): longer, deadlier bursts.'),
    },
    n_reflector: {
      name: L('Type 98 refleks nişangâhı', 'Type 98 reflector sight'),
      desc: L('Donanmanın A6M2’den itibaren kullandığı ışıklı nişangâh: pilot hedefe daha isabetli nişan alır.', 'The illuminated sight used by the Navy from the A6M2 on: the pilot aims more accurately.'),
    },
    n_gyro: {
      name: L('Jiroskoplu nişangâh (jetler)', 'Gyro gunsight (jets)'),
      desc: L('Japon avcılarında savaş boyunca jiroskoplu nişangâh olmadı; Hava Öz Savunma Kuvvetleri’nin F-86F’leriyle geldi. Yalnız jet avcılarına.',
        'Japanese fighters never had gyro sights during the war; they came with the Air Self-Defense Force’s F-86Fs. Jet fighters only.'),
      effect: L('Jet avcıları: nişan hatası −%22, menzil +%20', 'Jet fighters: aiming error −22%, range +20%'),
      fx: { apply: GYRO, applies: and(jet, fixedGuns) },
    },
    p_gsuit: {
      name: L('G elbisesi (jet pilotları)', 'Anti-g suit (jet pilots)'),
      desc: L('Savaşta Japon pilotlarında G elbisesi yoktu; Hava Öz Savunma Kuvvetleri’nin F-86F pilotları ABD tipi G elbisesiyle uçtu. Yalnız jet avcısı pilotlarına.',
        'Japanese pilots had no g-suits in the war; the Air Self-Defense Force’s F-86F pilots flew in US-type suits. Jet fighter pilots only.'),
      effect: L('Jet avcısı pilotları: G yorgunluğu eşiği +1 G, birikim yarıya', 'Jet fighter pilots: g-fatigue threshold +1 g, build-up halved'),
      fx: { apply: (m) => { m.gSuit = true; }, applies: and(jet, fighter) },
    },
    w_heavybomb: {
      name: L('800 kg’lık bomba', '800 kg bomb'),
      desc: L('Donanmanın 800 kg’lık bombası ve ağır yükler için güçlendirilmiş askılar.', 'Strengthened racks for the Navy’s 800 kg bomb and other heavy loads.'),
    },
    f_bigtank: {
      name: L('330 litrelik atılabilir tank', '330-litre drop tank'),
      desc: L('Sıfır’ın 330 litrelik gövde altı tankı: Rabaul’dan Guadalcanal’a 1.000 km’yi aşan uçuşlar.', 'The Zero’s 330-litre belly tank: flights of more than 1,000 km from Rabaul to Guadalcanal.'),
    },
    j_centrifugal: {
      name: L('Santrifüj jet denemeleri (Ne-12)', 'Centrifugal jet trials (Ne-12)'),
      desc: L('Donanmanın santrifüj kompresörlü Ne-10 ve Ne-12 denemeleri (1944): yetersiz kaldı, ama Japon jet motorculuğunun başlangıcı oldu.',
        'The Navy’s centrifugal-compressor Ne-10 and Ne-12 trials (1944): not powerful enough, but the start of Japanese jet engines.'),
      effect: JET_AGE,
    },
    j_axial: {
      name: L('Ishikawajima Ne-20 (eksenel)', 'Ishikawajima Ne-20 (axial)'),
      desc: L('Denizaltıyla gelen BMW 003 belgelerinden yola çıkan Ne-20 (1945): Kikka’yı uçurdu, Japonya’nın ilk jet uçuşu.',
        'The Ne-20 (1945), based on BMW 003 documents brought by submarine: it flew the Kikka, Japan’s first jet flight.'),
      effect: JET_AGE,
    },
    j_nene: {
      name: L('J47 bakım ve revizyonu', 'J47 maintenance and overhaul'),
      desc: L('F-86F-40’ın J47-GE-27 motoru: Hava Öz Savunma Kuvvetleri’nin bakım ve revizyon iyileştirmeleri.', 'The F-86F-40’s J47-GE-27: maintenance and overhaul improvements in the Air Self-Defense Force.'),
      effect: L('J47 +%5 itki', 'J47 +5% thrust'),
      fx: { apply: jetT(1.05), applies: jetEng(/J47/) },
    },
    j_swept: {
      name: L('Ok kanat (35°)', 'Swept wing (35°)'),
      desc: L('Ok kanatlı F-86F-40 (Hava Öz Savunma Kuvvetleri, 1956).', 'The swept-wing F-86F-40 (Air Self-Defense Force, 1956).'),
      effect: L('F-86F-40', 'F-86F-40'),
    },
    j_radarsight: {
      name: L('A-4 nişangâhı ve APG-30', 'A-4 sight and APG-30'),
      desc: L('F-86F-40’ın A-4 nişangâhı ve burnundaki APG-30 mesafe radarı: ön nişan tam verilir.', 'The F-86F-40’s A-4 gunsight and APG-30 ranging radar in the nose: the exact lead is given.'),
      effect: L('F-86F-40 nişan hatası −%28', 'F-86F-40 aiming error −28%'),
      fx: { apply: RADAR_SIGHT, applies: and(jetEng(/J47/), fighter) },
    },
  },
};

// ------------------------------------------------------------------ ülkeye özel düğümler

const node = (n: NationNode): NationNode => n;

export const NATION_NODES: NationNode[] = [
  node({
    id: 'uk_sabre', nation: 'uk', era: 2, cat: 'motor', time: 130, requires: ['m_100oct'],
    name: L('Napier Sabre: güvenilir kovanlar', 'Napier Sabre: reliable sleeves'),
    desc: L('24 silindirli, kovan supaplı H motoru ilk yıllarında arızalarla boğuştu; 1943–44’te Bristol’ün kovan üretim yöntemiyle sorunlar çözüldü, takviye basıncı yükseltildi. Typhoon’u açar; Typhoon ve Tempest’i güçlendirir.',
      'The 24-cylinder sleeve-valve H engine was plagued by failures in its early years; in 1943–44 Bristol’s sleeve manufacturing methods cured them and boost was raised. Opens the Typhoon and improves the Typhoon and Tempest.'),
    effect: L('Sabre motorları +%7 güç', 'Sabre engines +7% power'),
    fx: { apply: inlineP(1.07), applies: eng(/Sabre/) },
  }),
  node({
    id: 'uk_oboe', nation: 'uk', era: 2, cat: 'nisan', time: 130, requires: ['bombsight2'],
    name: L('Oboe ve GH radyo bombalama', 'Oboe and GH radio bombing'),
    desc: L('Yer istasyonlarının radyo işaretleriyle uçağın konumu birkaç yüz metre isabetle bulunur (Oboe 1942, GH 1943): bulutların üstünden bile isabetli bombalama.',
      'Radio signals from ground stations fix the aircraft’s position to within a few hundred metres (Oboe 1942, GH 1943): accurate bombing even above the clouds.'),
    effect: L('Bombardıman uçakları: yatay bombardıman hatası −%20', 'Bombers: level-bombing error −20%'),
    fx: { apply: (m) => { m.bombsightMul *= 0.8; }, applies: (s) => s.role === 'bomber' },
  }),
  // İngiltere'nin 1950'ler ve 60'lar jetleri (2027-01-01; en wikipedia: Ghost, Avon, ADEN, Sapphire, Spey, Firestreak, Red Top, SRAAM). SRAAM yalnız denendi
  node({
    id: 'uk_ghost', nation: 'uk', era: 3, cat: 'motor', time: 220, requires: ['j_centrifugal'],
    name: L('de Havilland Ghost', 'de Havilland Ghost'),
    desc: L('Goblin’in büyüğü: Frank Halford’un tek yüzlü santrifüj kompresörlü motoru 2,2 ton iter. 1948’de Ghost takılmış bir Vampire 18.119 metreye çıkıp irtifa rekoru kırdı; dünyanın ilk jet yolcu uçağı Comet de dört Ghost’la uçtu. Venom’un motoru.',
      'The Goblin’s big brother: Frank Halford’s engine with a single-sided centrifugal compressor pushes with 2.2 tonnes. In 1948 a Vampire fitted with a Ghost climbed to 18,119 metres, an altitude record; the Comet, the world’s first jet airliner, flew on four Ghosts. The engine of the Venom.'),
    effect: L('Venom FB.4', 'Venom FB.4'),
    fx: { apply: () => {}, applies: jetEng(/Ghost/) },
  }),
  node({
    id: 'uk_avon', nation: 'uk', era: 4, cat: 'motor', time: 280, requires: ['j_nene'],
    name: L('Rolls-Royce Avon 200', 'Rolls-Royce Avon 200'),
    desc: L('Rolls-Royce’un seri üretime giren ilk eksenel jet motoru. İlk Hunter’ların Avon’u yüksekte toplar ateşlenince duman yutup boğuluyordu; kompresörü baştan tasarlanan 200 serisi bunu çözdü ve itkiyi 4,6 tona çıkardı.',
      'Rolls-Royce’s first axial-flow jet engine to enter production. The Avons of the first Hunters choked on gun smoke when the cannon were fired up high; the 200 series, with a completely redesigned compressor, cured that and raised thrust to 4.6 tonnes.'),
    effect: L('Hunter F.6, Scimitar F.1', 'Hunter F.6, Scimitar F.1'),
    fx: { apply: () => {}, applies: jetEng(/Avon 20/) },
  }),
  node({
    id: 'uk_aden', nation: 'uk', era: 4, cat: 'silah', time: 260, requires: ['w_hispano'],
    name: L('30 mm ADEN topu', '30 mm ADEN cannon'),
    desc: L('Alman MG 213’ten yola çıkan döner yataklı top: beş fişek yatağı namlunun arkasında döner, dakikada 1.200–1.400 mermi atar. Hunter’ın dört topu mermileriyle birlikte tek pakettir; inen uçağın altından indirilir, dolusu takılır ve uçak birkaç dakikada yeniden kalkar.',
      'A revolver cannon derived from the German MG 213: five chambers turn behind the barrel and it fires 1,200–1,400 rounds a minute. The Hunter’s four guns and their ammunition form a single pack: it is lowered out of a landed aircraft, a full one is winched in, and the Hunter is off again within minutes.'),
    effect: L('Hunter F.6, Javelin FAW.9, Scimitar F.1, Lightning F.6', 'Hunter F.6, Javelin FAW.9, Scimitar F.1, Lightning F.6'),
    fx: { apply: () => {}, applies: (s) => s.guns.some((g) => g.type === 'aden') },
  }),
  node({
    id: 'uk_avonrb', nation: 'uk', era: 4, cat: 'motor', time: 320, requires: ['uk_avon'],
    name: L('Avon 301R ve art yakıcı', 'Avon 301R and reheat'),
    desc: L('Lightning’de iki Avon yan yana değil üst üste durur: gövde dar kalır, bir motor dursa da uçak yana sapmaz. Art yakıcı türbinden çıkan sıcak gaza yeniden yakıt püskürtür; motor başına itki 5,8 tondan 7,4 tona çıkar. Lightning bununla neredeyse dik tırmanır, yakıtı da birkaç dakikada biter.',
      'In the Lightning two Avons sit one above the other, not side by side: the fuselage stays narrow and the aircraft does not swing if one engine stops. Reheat sprays fuel into the hot gas behind the turbine once more; thrust per engine rises from 5.8 to 7.4 tonnes. With it the Lightning climbs almost straight up and drains its fuel in minutes.'),
    effect: L('Lightning F.6', 'Lightning F.6'),
    fx: { apply: () => {}, applies: jetEng(/Avon 301/) },
  }),
  node({
    id: 'uk_sapphire', nation: 'uk', era: 4, cat: 'motor', time: 300, requires: ['j_nene'],
    name: L('Armstrong Siddeley Sapphire', 'Armstrong Siddeley Sapphire'),
    desc: L('Metropolitan-Vickers’in ilk eksenel motorlarından gelen Sapphire ABD’de J65 adıyla da üretildi; F-84F ve A-4 onunla uçtu. Javelin FAW.9’un Sapphire 7R’sinde küçük bir art yakıcı var: ince havada motor başına itkiyi 5 tondan 5,6 tona çıkarır.',
      'Descended from Metropolitan-Vickers’ first axial engines, the Sapphire was also built in America as the J65 and flew the F-84F and the A-4. The Sapphire 7R of the Javelin FAW.9 has a small reheat system: in thin air it raises thrust per engine from 5 to 5.6 tonnes.'),
    effect: L('Javelin FAW.9', 'Javelin FAW.9'),
    fx: { apply: () => {}, applies: jetEng(/Sapphire/) },
  }),
  node({
    id: 'uk_spey', nation: 'uk', era: 4, cat: 'motor', time: 320, requires: ['uk_avon'],
    name: L('Rolls-Royce Spey ve üflemeli kanat', 'Rolls-Royce Spey and blown wing'),
    desc: L('Yolcu uçağı için tasarlanan çift akışlı motor: havanın bir bölümü yanma odasının dışından dolaşır, 5 ton itki çok daha az yakıtla gelir. Buccaneer S.2’de kompresörden alınan hava kanadın, flapların ve yatay kuyruğun üstüne üflenir; ağır uçak uçak gemisine yavaşça inebilir.',
      'A bypass engine designed for an airliner: part of the air flows around the combustion chambers, so 5 tonnes of thrust come for much less fuel. In the Buccaneer S.2 air bled from the compressor is blown over the wing, flaps and tailplane, letting the heavy aircraft land slowly enough for a carrier.'),
    effect: L('Buccaneer S.2', 'Buccaneer S.2'),
    fx: { apply: () => {}, applies: jetEng(/Spey/) },
  }),
  node({
    id: 'uk_firestreak', nation: 'uk', era: 4, cat: 'silah', time: 300, requires: ['j_radarsight'],
    name: L('Firestreak', 'Firestreak'),
    desc: L('Britanya’nın ilk ısı güdümlü füzesi (1958). Sekizgen cam burnunun ardındaki arayıcı amonyakla soğutulur ve sıcak egzozu izler: hedefin arkasından, 1–6 km’den atılır. 136 kilo gelir, başlığı Sidewinder’ınkinin beş katı ağırdır: yakınından geçmesi bile yeter.',
      'Britain’s first heat-seeking missile (1958). Behind its faceted glass nose the seeker is cooled with ammonia and follows hot exhaust: it is fired from behind the target, from 1–6 km. It weighs 136 kg and its warhead is five times as heavy as a Sidewinder’s: even a near miss is enough.'),
    effect: L('Firestreak: Javelin FAW.9, Lightning F.6', 'Firestreak: Javelin FAW.9, Lightning F.6'),
    fx: { apply: () => {}, applies: carries('firestreak') },
  }),
  node({
    id: 'uk_redtop', nation: 'uk', era: 4, cat: 'silah', time: 380, requires: ['uk_firestreak'],
    name: L('Red Top', 'Red Top'),
    desc: L('Firestreak’in ardılı (1964): yuvarlak cam burun, daha geniş kanat, daha güçlü motor ve 31 kiloluk başlık. Daha duyarlı arayıcısı hızla ısınan uçağı yandan da görür, 12 km’ye kadar uçar. Lightning gövdesinin iki yanında birer tane taşır.',
      'The Firestreak’s successor (1964): a rounded glass nose, wider wings, a stronger motor and a 31 kg warhead. Its more sensitive seeker sees an aircraft heated by its own speed from the side as well, and it flies as far as 12 km. The Lightning carries one on each side of its fuselage.'),
    effect: L('Red Top: Lightning F.6', 'Red Top: Lightning F.6'),
    fx: { apply: () => {}, applies: carries('redtop') },
  }),
  node({
    id: 'uk_aim9b', nation: 'uk', era: 4, cat: 'silah', time: 300, requires: ['j_radarsight'],
    name: L('AIM-9B Sidewinder', 'AIM-9B Sidewinder'),
    desc: L('Kraliyet Donanması kendi uçaklarına Amerikan Sidewinder’ını aldı. Arayıcısı yalnız sıcak egzozu görür: hedefin arkasından, düz uçarken ve 1–4 km’den atılır. Sert dönen hedefi ve güneşe kaçanı kaybeder. Buccaneer onu kendini korumak için taşır.',
      'The Royal Navy bought the American Sidewinder for its own aircraft. Its seeker sees only hot exhaust: it is fired from behind the target, in steady flight, from 1–4 km. It loses targets that turn hard or run towards the sun. The Buccaneer carries it for self-defence.'),
    effect: L('AIM-9B: Scimitar F.1, Buccaneer S.2', 'AIM-9B: Scimitar F.1, Buccaneer S.2'),
    fx: { apply: () => {}, applies: carries('aim9b') },
  }),
  node({
    id: 'uk_sraam', nation: 'uk', era: 4, cat: 'silah', time: 400, requires: ['uk_aden', 'uk_firestreak'],
    name: L('SRAAM (deneme füzesi)', 'SRAAM (trial missile)'),
    desc: L('Hawker Siddeley’in yakın dövüş için tasarladığı kanatsız füze. Borusundan fırlar fırlamaz egzozunu yana saptırıp döner; 250 metreden 2 km’ye dek atılır. 1977’de bir Hunter F.6’dan ve yerden sekiz deneme atışı yapıldı, füze hizmete girmedi.',
      'A wingless missile designed by Hawker Siddeley for close combat. The moment it leaves its tube it swings its exhaust sideways and turns; it is fired from 250 metres out to 2 km. In 1977 eight trial rounds were fired from the ground and from a Hunter F.6; the missile never entered service.'),
    effect: L('SRAAM: Hunter F.6', 'SRAAM: Hunter F.6'),
    fx: { apply: () => {}, applies: carries('sraam') },
  }),
  node({
    id: 'uk_ale40', nation: 'uk', era: 4, cat: 'nisan', time: 260, requires: ['uk_aim9b'],
    name: L('AN/ALE-40 flare ve chaff atıcısı', 'AN/ALE-40 flare and chaff dispenser'),
    desc: L('RAF, 1986–89’daki yenilemede 42 Buccaneer’ın jet borularının altına taktı. Pilot üzerine gelen füzeyi görünce kaçarken yarım saniyede bir atar: jet egzozundan parlak yanan flare ısı güdümlü füzeyi, radar dalgasını yansıtan ince liflerden chaff bulutu radar güdümlüyü kendine çeker.',
      'Fitted beneath the jet pipes of 42 Buccaneers in the RAF’s upgrade of 1986–89. When the pilot sees a missile coming, they break and fire one every half second: a flare burning brighter than the jet’s exhaust draws off a heat-seeker, a cloud of thin radar-reflecting chaff draws off a radar-guided missile.'),
    effect: L('Buccaneer S.2: 30 flare + 60 chaff', 'Buccaneer S.2: 30 flares + 60 chaff'),
    fx: { apply: (m) => { m.decoys = true; }, applies: (s) => s.id === 'buccaneers2' },
  }),
  node({
    id: 'us_r3350', nation: 'us', era: 2, cat: 'motor', time: 150, requires: ['m_radial2'],
    name: L('Wright R-3350 Duplex Cyclone', 'Wright R-3350 Duplex Cyclone'),
    desc: L('18 silindirli, 2.200 bg’lik motor B-29 için aceleyle üretime girdi ve aşırı ısınmasıyla ün saldı; soğutma ve yakıt püskürtmeyle düzeldi, savaştan sonra Skyraider’a güç verdi.',
      'The 18-cylinder, 2,200 hp engine was rushed into production for the B-29 and became notorious for overheating; better cooling and fuel injection cured it, and after the war it powered the Skyraider.'),
    effect: L('R-3350 +%12 güç (B-29, AD-4)', 'R-3350 +12% power (B-29, AD-4)'),
    fx: { apply: radialP(1.12), applies: eng(/R-3350/) },
  }),
  // Ses üstü dönem (2026-12-25). Kimlikler ülkesiz (j2_*): öteki ülkelerin ses üstü uçakları gelince ortak düğüme çevrilebilir
  node({
    id: 'j2_ab', nation: 'us', era: 4, cat: 'motor', time: 280, requires: ['j_axial', 'j_nene'],
    name: L('Art yakıcı (Pratt & Whitney J57)', 'Afterburner (Pratt & Whitney J57)'),
    desc: L('Türbinden çıkan sıcak gaza yeniden yakıt püskürtülür ve yanar: J57’nin itkisi 4,6 tondan 7,3 tona çıkar, yakıt ise birkaç kat hızlı biter. Yanarken egzoz lülesi genişler. İki milli J57 ile YF-100A 25 Mayıs 1953’te daha ilk uçuşunda ses hızını aştı.',
      'Fuel is sprayed into the hot gas behind the turbine and burned again: the J57’s thrust rises from 4.6 to 7.3 tonnes, but fuel drains several times faster. The exhaust nozzle opens wider while it burns. With the twin-spool J57 the YF-100A broke the sound barrier on its very first flight, on 25 May 1953.'),
    effect: L('Ses üstü avcılar: F-100D, F-104A, F8U-2', 'Supersonic fighters: F-100D, F-104A, F8U-2'),
    fx: { apply: () => {}, applies: (s) => !!s.engine.abKn },
  }),
  node({
    id: 'j2_arearule', nation: 'us', era: 4, cat: 'govde', time: 240, requires: ['j_swept'],
    name: L('Alan kuralı', 'Area rule'),
    desc: L('NACA’dan Richard Whitcomb’un 1952’de bulduğu kural: uçağın kesit alanı burundan kuyruğa yumuşak değişirse ses hızı yakınındaki sürükleme çok azalır. Gövde kanadın geldiği yerde daraltılır; Crusader böyle çizildi.',
      'The rule found by NACA’s Richard Whitcomb in 1952: when an aircraft’s cross-section changes smoothly from nose to tail, drag near the speed of sound falls sharply. The fuselage is pinched in where the wing joins it; the Crusader was drawn this way.'),
    effect: L('F8U-2', 'F8U-2'),
    fx: { apply: () => {}, applies: (s) => s.supersonic },
  }),
  // F-104A'nın iki yeniliği (2026-12-26)
  node({
    id: 'us_j79', nation: 'us', era: 4, cat: 'motor', time: 320, requires: ['j2_ab'],
    name: L('General Electric J79', 'General Electric J79'),
    desc: L('Gerhard Neumann’ın ekibi kompresörün ilk sıralarındaki sabit kanatları oynar yaptı: motor her devirde boğulmadan çalışır, havayı tek milde on iki kat sıkıştırır. J57’den hafif ama ona yakın güçlü J79, art yakıcıyla 6,7 ton iter ve uçağı Mach 2’ye taşır. Küçük yapraklı lülesi yakıcıyla birlikte açılır.',
      'Gerhard Neumann’s team made the first rows of stator vanes in the compressor movable: the engine runs without stalling at any speed and squeezes the air twelve-fold on a single shaft. Lighter than the J57 but nearly as strong, the J79 gives 6.7 tonnes with afterburner and takes an aircraft to Mach 2. Its many-leaved nozzle opens with the burner.'),
    effect: L('F-104A', 'F-104A'),
    fx: { apply: () => {}, applies: jetEng(/J79/) },
  }),
  node({
    id: 'us_m61', nation: 'us', era: 4, cat: 'silah', time: 280, requires: ['w_hispano'],
    name: L('M61 Vulcan', 'M61 Vulcan'),
    desc: L('General Electric, 1860’ların elle çevrilen Gatling topunu elektrik motoruyla yeniden kurdu: altı 20 mm namlu birlikte döner, her turda sırayla ateş eder. Hiçbir namlu fazla ısınmaz; F-104A’da dakikada 4.000 mermi atar. Hedefin üstünde bir saniye, tek namlulu bir topun dört saniyesine bedeldir.',
      'General Electric rebuilt the hand-cranked Gatling gun of the 1860s with an electric drive: six 20 mm barrels turn together, each firing once per turn. No barrel overheats, and in the F-104A it fires 4,000 rounds a minute. One second on target is worth four from a single-barrel cannon.'),
    effect: L('F-104A: dakikada 4.000 mermi', 'F-104A: 4,000 rounds a minute'),
    fx: { apply: () => {}, applies: (s) => s.guns.some((g) => g.type === 'm61') },
  }),
  node({
    id: 'j2_ir', nation: 'us', era: 4, cat: 'silah', time: 300, requires: ['j_radarsight'],
    name: L('AIM-9B Sidewinder', 'AIM-9B Sidewinder'),
    desc: L('Donanmanın China Lake merkezinde geliştirilen ısı güdümlü füze (1956). Arayıcısı yalnız sıcak egzozu görür: hedefin arkasından, düz uçarken ve 1–4 km’den atılır. Sert dönen hedefi ve güneşe kaçanı kaybeder.',
      'The heat-seeking missile developed at the Navy’s China Lake centre (1956). Its seeker sees only hot exhaust: it is fired from behind the target, in steady flight, from 1–4 km. It loses targets that turn hard or run towards the sun.'),
    effect: L('AIM-9B: F-100D, F-104A, F8U-2, A-4B', 'AIM-9B: F-100D, F-104A, F8U-2, A-4B'),
    fx: { apply: () => {}, applies: (s) => s.hardpoints.some((h) => h.accepts.includes('missile')) },
  }),
  // Sidewinder'ın iki kolu (2026-12-26): Hava Kuvvetleri E ve J, Donanma D ve radar güdümlü C. Sayıları stores.ts MISSILES'ta
  node({
    id: 'us_aim9e', nation: 'us', era: 4, cat: 'silah', time: 280, requires: ['j2_ir'],
    name: L('AIM-9E Sidewinder', 'AIM-9E Sidewinder'),
    desc: L('Hava Kuvvetleri’nin 1967’de elindeki AIM-9B’lerden geliştirdiği füze: uzun konik burnundaki arayıcı elektrikle soğutulur. Egzozu daha uzaktan ve daha geniş açıdan görür, güneşe daha az aldanır. En önemlisi, dönüşün ortasında 7 G’de bile atılabilir; AIM-9B’de sınır 2,5 G’ydi.',
      'The missile the Air Force developed from its AIM-9Bs in 1967: the seeker in its long conical nose is cooled electrically. It sees the exhaust from farther away and from wider angles, and the sun fools it less often. Above all it can be fired in the middle of a 7 G turn; the AIM-9B was limited to 2.5 G.'),
    effect: L('AIM-9E: F-100D', 'AIM-9E: F-100D'),
    fx: { apply: () => {}, applies: (s) => s.id === 'f100d' },
  }),
  node({
    id: 'us_aim9j', nation: 'us', era: 4, cat: 'silah', time: 380, requires: ['us_aim9e'],
    name: L('AIM-9J Sidewinder', 'AIM-9J Sidewinder'),
    desc: L('1972’de Vietnam’a yetişen dalaş füzesi: kare uçlu, çift delta kanatçıkları füzenin dönüşünü neredeyse iki katına çıkarır, güdümü 40 saniye çalışır. Sert dönen hedefi de izler.',
      'The dogfight missile that reached Vietnam in 1972: its square-tipped double-delta canards nearly double how hard the missile can turn, and its guidance runs for 40 seconds. It can follow targets that turn hard.'),
    effect: L('AIM-9J: F-100D', 'AIM-9J: F-100D'),
    fx: { apply: () => {}, applies: (s) => s.id === 'f100d' },
  }),
  node({
    id: 'us_aim9d', nation: 'us', era: 4, cat: 'silah', time: 320, requires: ['j2_ir'],
    name: L('AIM-9D Sidewinder', 'AIM-9D Sidewinder'),
    desc: L('Donanmanın 1965’te Crusader’a taktığı Sidewinder: arayıcısı azot gazıyla soğutulur, motoru 5 saniye yanar ve menzili AIM-9B’nin iki katını aşar. 11 kiloluk sürekli çubuk başlığı patlayınca açılan çelik bir halkayla uçağı keser.',
      'The Sidewinder the Navy hung on the Crusader in 1965: nitrogen gas cools its seeker, its motor burns for 5 seconds and its range is more than twice the AIM-9B’s. The 11 kg continuous-rod warhead bursts into an expanding steel ring that cuts through the aircraft.'),
    effect: L('AIM-9D: F8U-2', 'AIM-9D: F8U-2'),
    fx: { apply: () => {}, applies: (s) => s.id === 'f8u2' },
  }),
  node({
    id: 'us_aim9c', nation: 'us', era: 4, cat: 'silah', time: 340, requires: ['us_aim9d'],
    name: L('AIM-9C Sidewinder ve AN/APQ-83', 'AIM-9C Sidewinder and AN/APQ-83'),
    desc: L('Radar güdümlü tek Sidewinder; yalnız Crusader taşıdı. Karşıdan da atılır, ama füze vurana dek uçağın AN/APQ-83 radarı hedefi aydınlatmalıdır: pilot burnunu çevirirse füze kör kalır. İsabeti radara bağlıdır; hedef uzaksa ya da yere yakın uçuyorsa düşer.',
      'The only radar-guided Sidewinder, carried by the Crusader alone. It can be fired head-on, but the aircraft’s AN/APQ-83 radar must light up the target until the missile hits: if the pilot turns away, the missile goes blind. Its accuracy depends on the radar and falls when the target is far away or close to the ground.'),
    effect: L('AIM-9C: F8U-2', 'AIM-9C: F8U-2'),
    fx: { apply: () => {}, applies: (s) => s.id === 'f8u2' },
  }),
  node({
    id: 'us_ale29', nation: 'us', era: 4, cat: 'nisan', time: 260, requires: ['j2_ir'],
    name: L('AN/ALE-29 flare ve chaff atıcısı', 'AN/ALE-29 flare and chaff dispenser'),
    desc: L('1966’da Vietnam’a giden Crusader’lara takıldı: karnında 30’ar fişeklik iki kutu. Pilot üzerine gelen füzeyi görünce kaçarken yarım saniyede bir atar: jet egzozundan parlak yanan flare ısı güdümlü füzeyi, radar dalgasını yansıtan ince liflerden chaff bulutu radar güdümlüyü kendine çeker.',
      'Fitted in 1966 to the Crusaders bound for Vietnam: two boxes of 30 cartridges in the belly. When the pilot sees a missile coming, they break and fire one every half second: a flare burning brighter than the jet’s exhaust draws off a heat-seeker, a cloud of thin radar-reflecting chaff draws off a radar-guided missile.'),
    effect: L('F8U-2: 30 flare + 30 chaff', 'F8U-2: 30 flares + 30 chaff'),
    fx: { apply: (m) => { m.decoys = true; }, applies: (s) => s.id === 'f8u2' },
  }),
  node({
    id: 'us_aps13', nation: 'us', era: 2, cat: 'nisan', time: 110, requires: ['n_reflector'],
    name: L('AN/APS-13 kuyruk uyarı radarı', 'AN/APS-13 tail-warning radar'),
    desc: L('Kuyruktaki küçük radar arkadan yaklaşan uçağı ışık ve zille pilota bildirir (1944; P-38, P-47, P-51): sürpriz saldırılar daha erken fark edilir.',
      'A small radar in the tail warns the pilot with a light and a bell when an aircraft closes from behind (1944; P-38, P-47, P-51): surprise attacks are spotted sooner.'),
    effect: L('ABD avcıları: arka görüş +%10', 'US fighters: rear awareness +10%'),
    fx: { apply: (m) => { m.rearViewAdd += 0.1; }, applies: fighter },
  }),
  // B-66B'nin bombalama radarı (2026-12-26): Oboe düğümü gibi yalnız yatay bombardıman hatası
  node({
    id: 'us_k5', nation: 'us', era: 4, cat: 'nisan', time: 260, requires: ['bombsight2', 'j_axial'],
    name: L('K-5 radarlı bombalama sistemi', 'K-5 radar bombing system'),
    desc: L('B-66B’nin siyah burnunun içindeki radar ile bombalama bilgisayarı birlikte çalışır: hedef bulutun altında kalsa da, gece görünmese de radar ekranında seçilir; bilgisayar hızı ve rüzgârı hesaba katıp bırakma anını bulur.',
      'The radar inside the B-66B’s black nose works together with a bombing computer: the target is picked out on the radar scope even under cloud or in the dark, and the computer allows for speed and wind to find the moment of release.'),
    effect: L('B-66B: yatay bombardıman hatası −%20', 'B-66B: level-bombing error −20%'),
    fx: { apply: (m) => { m.bombsightMul *= 0.8; }, applies: (s) => s.id === 'b66b' },
  }),
  node({
    id: 'de_jumo', nation: 'de', era: 2, cat: 'motor', time: 120, requires: ['m_v12'],
    name: L('Junkers Jumo 211J ve 213', 'Junkers Jumo 211J and 213'),
    desc: L('Junkers’in ters V12’leri: basınçlı soğutmalı, takviyesi yükseltilmiş Jumo 211J (1941; Ju 87 D, Ju 88) ve 1944’ün Jumo 213’ü (Fw 190 D-9). C3 değil B4 yakıtıyla çalışan Junkers motorlu uçakları güçlendirir.',
      'Junkers’ inverted V12s: the pressure-cooled, higher-boost Jumo 211J (1941; Ju 87 D, Ju 88) and the Jumo 213 of 1944 (Fw 190 D-9). Improves the Junkers-powered aircraft, which ran on B4 rather than C3 fuel.'),
    effect: L('Jumo motorları +%6 güç, alçakta +%14', 'Jumo engines +6% power, +14% down low'),
    fx: { apply: (m) => { m.inlinePowerMul *= 1.06; m.lowAltBoost += 0.14; }, applies: eng(/Jumo 2/) },
  }),
  node({
    id: 'de_gm1', nation: 'de', era: 2, cat: 'motor', time: 140, requires: ['m_wep'],
    name: L('GM-1 azot oksit püskürtme', 'GM-1 nitrous-oxide boost'),
    desc: L('Süperşarja diazot monoksit püskürtülür, motor yüksekte fazladan oksijen alır (Bf 109 G-6/U2, Ju 88 S). Daimler-Benz motorlarında kritik irtifa daha da yükselir.',
      'Nitrous oxide is sprayed into the supercharger so the engine gets extra oxygen at height (Bf 109 G-6/U2, Ju 88 S). Raises the rated altitude of Daimler-Benz engines further.'),
    effect: L('Daimler-Benz: +500 m kritik irtifa', 'Daimler-Benz: +500 m rated altitude'),
    fx: { apply: critAdd(500), applies: and(DB, single) },
  }),
  // Sabre Mk.6'nın füzesi (2026-12-27): NATO'nun AIM-9B'si Almanya'da lisansla yapıldı (en ve de wikipedia, AIM-9 Sidewinder)
  node({
    id: 'de_aim9b', nation: 'de', era: 4, cat: 'silah', time: 300, requires: ['w_30mm', 'j_swept'],
    name: L('AIM-9B Sidewinder', 'AIM-9B Sidewinder'),
    desc: L('Isı güdümlü Sidewinder’ın Avrupa üretimi: Bodenseewerk, NATO ülkeleri için binlercesini Bodensee kıyısında lisansla yaptı. Arayıcısı yalnız sıcak egzozu görür: hedefin arkasından, düz uçarken ve 1–4 km’den atılır. Sert dönen hedefi ve güneşe kaçanı kaybeder.',
      'The heat-seeking Sidewinder as built in Europe: Bodenseewerk made thousands of them under licence on the shore of Lake Constance for the NATO countries. Its seeker sees only hot exhaust: it is fired from behind the target, in steady flight, from 1–4 km. It loses targets that turn hard or run towards the sun.'),
    effect: L('AIM-9B: Sabre Mk.6, F-104G', 'AIM-9B: Sabre Mk.6, F-104G'),
    fx: { apply: () => {}, applies: (s) => s.hardpoints.some((h) => h.accepts.includes('missile')) },
  }),
  node({
    id: 'de_ale40', nation: 'de', era: 4, cat: 'nisan', time: 260, requires: ['de_aim9b'],
    name: L('AN/ALE-40 flare ve chaff atıcısı', 'AN/ALE-40 flare and chaff dispenser'),
    desc: L('1982–84’te Alman deniz havacılığının 48 Starfighter’ına takıldı: gövdenin arka ucunda solda 15 flare’lik, sağda 30 chaff’lık birer kutu. Pilot üzerine gelen füzeyi görünce kaçarken yarım saniyede bir atar: jet egzozundan parlak yanan flare ısı güdümlü füzeyi, radar dalgasını yansıtan ince liflerden chaff bulutu radar güdümlüyü kendine çeker.',
      'Fitted in 1982–84 to 48 Starfighters of the German naval air arm: a box of 15 flares on the left and one of 30 chaff cartridges on the right of the rear fuselage. When the pilot sees a missile coming, they break and fire one every half second: a flare burning brighter than the jet’s exhaust draws off a heat-seeker, a cloud of thin radar-reflecting chaff draws off a radar-guided missile.'),
    effect: L('F-104G: 15 flare + 30 chaff', 'F-104G: 15 flares + 30 chaff'),
    fx: { apply: (m) => { m.decoys = true; }, applies: (s) => s.id === 'f104g' },
  }),
  // F-104G'nin motoru (2026-12-29): Avrupa üretimi (de.wikipedia, F-104: Almanya'da BMW/MAN Turbo, Belçika'da FN)
  node({
    id: 'de_j79', nation: 'de', era: 4, cat: 'motor', time: 320, requires: ['j_axial', 'j_nene'],
    name: L('J79-GE-11A ve art yakıcı', 'J79-GE-11A and afterburner'),
    desc: L('General Electric’in J79’u: kompresörünün oynar kanatları sayesinde her devirde boğulmadan çalışır. Art yakıcıda türbinden çıkan sıcak gaza yeniden yakıt püskürtülür: itki 4,5 tondan 7 tona çıkar, yakıt birkaç kat hızlı biter. F-104G’nin motorlarını Avrupa’da BMW/MAN Turbo ve Belçika’nın FN’si lisansla yaptı.',
      'General Electric’s J79: movable vanes in its compressor keep it from stalling at any speed. In the afterburner fuel is sprayed into the hot gas behind the turbine once more: thrust rises from 4.5 to 7 tonnes, but fuel drains several times faster. The F-104G’s engines were built under licence in Europe by BMW/MAN Turbo and by FN in Belgium.'),
    effect: L('F-104G', 'F-104G'),
    fx: { apply: () => {}, applies: jetEng(/J79/) },
  }),
  // MiG-19S'in motoru (2026-12-29; en ve de wikipedia, Tumansky RD-9)
  node({
    id: 'de_rd9', nation: 'de', era: 4, cat: 'motor', time: 300, requires: ['j_axial', 'j_nene'],
    name: L('RD-9B ve art yakıcı', 'RD-9B and afterburner'),
    desc: L('Mikulin bürosunun ince eksenel motoru: çapı küçük olduğu için iki tanesi MiG-19’un gövdesine yan yana sığar. Art yakıcı türbinden çıkan sıcak gaza yeniden yakıt püskürtür; motor başına itki 2,6 tondan 3,25 tona çıkar, yakıt birkaç kat hızlı biter. Doğu Almanya’nın ilk ses üstü avcısı bu motorlarla uçtu.',
      'The Mikulin bureau’s slim axial engine: narrow enough for two to sit side by side in the MiG-19’s fuselage. The afterburner sprays fuel into the hot gas behind the turbine once more; thrust per engine rises from 2.6 to 3.25 tonnes, but fuel drains several times faster. East Germany’s first supersonic fighter flew on these engines.'),
    effect: L('MiG-19S', 'MiG-19S'),
    fx: { apply: () => {}, applies: jetEng(/RD-9/) },
  }),
  // Sovyet jetlerinin motorları ve füzesi (2026-12-30; en ve ru wikipedia: Klimov VK-1, Tumansky RD-9, Tumansky R-11, Lyulka AL-7, K-13)
  node({
    id: 'su_vk1f', nation: 'su', era: 4, cat: 'motor', time: 280, requires: ['j_centrifugal', 'j_nene'],
    name: L('VK-1F ve art yakıcı', 'VK-1F and afterburner'),
    desc: L('MiG-15’in motoruna eklenen ilk Sovyet seri art yakıcısı: türbinden çıkan sıcak gaza yeniden yakıt püskürtülür, uzun egzoz borusunda yanar, ağzındaki iki parçalı lüle açılır. İtki 2,7 tondan 3,45 tona çıkar; tırmanış hızı neredeyse iki katı olur, yakıt çabuk biter.',
      'The first Soviet production afterburner, added to the MiG-15’s engine: fuel is sprayed into the hot gas behind the turbine and burns in the long jet pipe while the two-piece nozzle opens. Thrust rises from 2.7 to 3.45 tonnes; the rate of climb almost doubles, but fuel runs out quickly.'),
    effect: L('MiG-17F', 'MiG-17F'),
    fx: { apply: () => {}, applies: jetEng(/VK-1F/) },
  }),
  node({
    id: 'su_rd9', nation: 'su', era: 4, cat: 'motor', time: 300, requires: ['j_axial', 'j_nene'],
    name: L('RD-9B ve art yakıcı', 'RD-9B and afterburner'),
    desc: L('Mikulin bürosunun ince eksenel motoru: çapı küçük olduğu için iki tanesi MiG-19’un gövdesine yan yana sığar. Art yakıcı türbinden çıkan sıcak gaza yeniden yakıt püskürtür; motor başına itki 2,6 tondan 3,25 tona çıkar, yakıt birkaç kat hızlı biter.',
      'The Mikulin bureau’s slim axial engine: narrow enough for two to sit side by side in the MiG-19’s fuselage. The afterburner sprays fuel into the hot gas behind the turbine once more; thrust per engine rises from 2.6 to 3.25 tonnes, but fuel drains several times faster.'),
    effect: L('MiG-19PT', 'MiG-19PT'),
    fx: { apply: () => {}, applies: jetEng(/RD-9/) },
  }),
  node({
    id: 'su_r11', nation: 'su', era: 4, cat: 'motor', time: 320, requires: ['su_rd9'],
    name: L('R-11F-300 ve art yakıcı', 'R-11F-300 and afterburner'),
    desc: L('Tumansky’nin iki milli motoru: alçak ve yüksek basınç kompresörleri ayrı hızda döner, az kademeyle hafif ve kısa kalır. Art yakıcıda itki 3,9 tondan 5,75 tona çıkar. Hava girişinin ortasındaki koni öne arkaya kayarak ses üstünde havayı motora uygun hıza düşürür.',
      'Tumansky’s twin-spool engine: its low- and high-pressure compressors turn at different speeds, so it needs few stages and stays short and light. The afterburner raises thrust from 3.9 to 5.75 tonnes. The cone in the middle of the air intake slides back and forth to slow supersonic air down for the engine.'),
    effect: L('MiG-21F-13', 'MiG-21F-13'),
    fx: { apply: () => {}, applies: jetEng(/R-11F/) },
  }),
  node({
    id: 'su_al7', nation: 'su', era: 4, cat: 'motor', time: 320, requires: ['su_rd9'],
    name: L('AL-7F-1 ve art yakıcı', 'AL-7F-1 and afterburner'),
    desc: L('Lyulka’nın dev tek milli motoru: art yakıcıyla 9,6 ton iter, neredeyse Su-7’nin kendi ağırlığı kadar. Kompresörünün ilk kademelerinde hava ses hızını aşar. Çok yakıt yakar: Su-7B’nin deposunu tam alevde birkaç dakikada boşaltır.',
      'Lyulka’s giant single-spool engine: on afterburner it pushes with 9.6 tonnes, nearly the weight of the Su-7 itself. Air passes the speed of sound inside the first stages of its compressor. It is thirsty: at full afterburner it empties the Su-7B’s tanks in a few minutes.'),
    effect: L('Su-7B', 'Su-7B'),
    fx: { apply: () => {}, applies: jetEng(/AL-7/) },
  }),
  node({
    id: 'su_r3s', nation: 'su', era: 4, cat: 'silah', time: 300, requires: ['j_radarsight', 'j_swept'],
    name: L('R-3S (K-13)', 'R-3S (K-13)'),
    desc: L('İlk Sovyet ısı güdümlü füzesi. 1958’de Tayvan Boğazı üstünde bir Sidewinder patlamadan bir MiG-17’ye saplandı; uçak indi, füze sökülüp incelendi ve kopyalandı. Arayıcısı yalnız sıcak egzozu görür: hedefin arkasından, düz uçarken ve 1–4 km’den atılır. Sert dönen hedefi ve güneşe kaçanı kaybeder.',
      'The first Soviet heat-seeking missile. In 1958 a Sidewinder stuck in a MiG-17 over the Taiwan Strait without exploding; the aircraft landed, and the missile was taken apart, studied and copied. Its seeker sees only hot exhaust: it is fired from behind the target, in steady flight, from 1–4 km. It loses targets that turn hard or run towards the sun.'),
    effect: L('R-3S: MiG-19PT, MiG-21F-13', 'R-3S: MiG-19PT, MiG-21F-13'),
    fx: { apply: () => {}, applies: (s) => s.hardpoints.some((h) => h.accepts.includes('missile')) },
  }),
  node({
    id: 'su_mikulin', nation: 'su', era: 1, cat: 'motor', time: 110, requires: ['m_vp_prop'],
    name: L('Mikulin AM-35A ve AM-38', 'Mikulin AM-35A and AM-38'),
    desc: L('Mikulin’in büyük V12’leri: yüksek irtifa için AM-35A (MiG-3, Pe-8), alçak irtifa için AM-38 (Il-2) ve sonra AM-42 (Il-10). MiG-3 ve Pe-8’i açar; Mikulin motorlu uçakları güçlendirir.',
      'Mikulin’s big V12s: the AM-35A for high altitude (MiG-3, Pe-8), the AM-38 for low altitude (Il-2) and later the AM-42 (Il-10). Opens the MiG-3 and Pe-8 and improves Mikulin-powered aircraft.'),
    effect: L('Mikulin motorları +%6 güç', 'Mikulin engines +6% power'),
    fx: { apply: inlineP(1.06), applies: eng(/Mikulin/) },
  }),
  node({
    id: 'su_vk107', nation: 'su', era: 2, cat: 'motor', time: 130, requires: ['m_v12'],
    name: L('VK-105PF2 ve VK-107A', 'VK-105PF2 and VK-107A'),
    desc: L('Klimov’un takviye basıncını daha da yükselten VK-105PF2’si (1943, Yak-3) ve 1.650 bg’lik VK-107A’sı (Yak-9U, Yak-9P): alçakta fazladan güç.',
      'Klimov’s VK-105PF2 (1943, Yak-3), with boost raised again, and the 1,650 hp VK-107A (Yak-9U, Yak-9P): extra power down low.'),
    effect: L('Klimov motorları: alçakta +%7 güç', 'Klimov engines: +7% power down low'),
    fx: { apply: lowBoost(0.07), applies: eng(/Klimov/) },
  }),
  node({
    id: 'su_pokryshkin', nation: 'su', era: 2, cat: 'nisan', time: 110, requires: ['n_reflector'],
    name: L('Pokrışkin öğretisi: yakından ateş', 'Pokryshkin’s doctrine: fire from close range'),
    desc: L('Aleksandr Pokrışkin’in "yükseklik, hız, manevra, ateş" formülü ve yakından ateş öğretisi (1943): Sovyet avcı pilotları daha isabetli atar.',
      'Alexander Pokryshkin’s formula of "altitude, speed, manoeuvre, fire" and his teaching to open fire from close range (1943): Soviet fighter pilots shoot more accurately.'),
    effect: L('Sovyet avcıları: nişan hatası −%10', 'Soviet fighters: aiming error −10%'),
    fx: { apply: (m) => { m.aimMul *= 0.9; }, applies: and(fighter, fixedGuns) },
  }),
  // F-104J'nin motoru ve füzeleri (2027-01-02; en ve ja wikipedia, F-104 ve F-1): JASDF'nin Sidewinder'ları B ve E
  node({
    id: 'jp_j79', nation: 'jp', era: 4, cat: 'motor', time: 320, requires: ['j_axial', 'j_nene'],
    name: L('J79-IHI-11A ve art yakıcı', 'J79-IHI-11A and afterburner'),
    desc: L('General Electric’in J79’unu Ishikawajima-Harima (IHI) lisansla yaptı. Kompresörünün oynar kanatları motoru her devirde boğulmaktan korur. Art yakıcıda türbinden çıkan sıcak gaza yeniden yakıt püskürtülür: itki 4,5 tondan 7 tona çıkar, yakıt birkaç kat hızlı biter.',
      'General Electric’s J79, built under licence by Ishikawajima-Harima (IHI). Movable vanes in its compressor keep the engine from stalling at any speed. In the afterburner fuel is sprayed into the hot gas behind the turbine once more: thrust rises from 4.5 to 7 tonnes, but fuel drains several times faster.'),
    effect: L('F-104J', 'F-104J'),
    fx: { apply: () => {}, applies: jetEng(/J79/) },
  }),
  // T-2 ve F-1'in motoru (en ve ja wikipedia): Rolls-Royce/Turbomeca Adour'un IHI'da lisansla yapılan hâli
  node({
    id: 'jp_tf40', nation: 'jp', era: 4, cat: 'motor', time: 300, requires: ['j_axial', 'j_nene'],
    name: L('TF40-IHI-801A ve art yakıcı', 'TF40-IHI-801A and afterburner'),
    desc: L('İngiliz ve Fransız Adour motorunun IHI’da lisansla yapılan hâli: küçük, hafif bir turbofan. Öndeki fanın havasının bir bölümü çekirdeğin çevresinden geçer; yakıtı turbojetten az yakar. Art yakıcı her motorun itkisini 2,3 tondan 3,3 tona çıkarır; T-2 ve F-1 ikişer tane taşır.',
      'The Anglo-French Adour engine, built under licence by IHI: a small, light turbofan. Part of the air from the front fan flows around the core, so it burns less fuel than a turbojet. The afterburner raises the thrust of each engine from 2.3 to 3.3 tonnes; the T-2 and F-1 carry two of them.'),
    effect: L('T-2, F-1', 'T-2, F-1'),
    fx: { apply: () => {}, applies: jetEng(/TF40/) },
  }),
  node({
    id: 'jp_aim9b', nation: 'jp', era: 4, cat: 'silah', time: 300, requires: ['j_radarsight', 'j_swept'],
    name: L('AIM-9B Sidewinder', 'AIM-9B Sidewinder'),
    desc: L('ABD’nin ısı güdümlü füzesi, Japon Hava Öz Savunma Kuvvetleri’nin ilk güdümlü silahlarından. Arayıcısı yalnız sıcak egzozu görür: hedefin arkasından, düz uçarken ve 1–4 km’den atılır. Sert dönen hedefi ve güneşe kaçanı kaybeder.',
      'The American heat-seeking missile, one of the first guided weapons of the Japan Air Self-Defense Force. Its seeker sees only hot exhaust: it is fired from behind the target, in steady flight, from 1–4 km. It loses targets that turn hard or run towards the sun.'),
    effect: L('AIM-9B: F-104J, T-2, F-1', 'AIM-9B: F-104J, T-2, F-1'),
    fx: { apply: () => {}, applies: (s) => s.hardpoints.some((h) => h.accepts.includes('missile')) },
  }),
  node({
    id: 'jp_aim9e', nation: 'jp', era: 4, cat: 'silah', time: 280, requires: ['jp_aim9b'],
    name: L('AIM-9E Sidewinder', 'AIM-9E Sidewinder'),
    desc: L('AIM-9B’nin geliştirilmiş sürümü: uzun konik burnundaki arayıcı elektrikle soğutulur. Egzozu daha uzaktan ve daha geniş açıdan görür, güneşe daha az aldanır ve sert dönüşün ortasında da atılabilir.',
      'An improved AIM-9B: the seeker in its long conical nose is cooled electrically. It sees the exhaust from farther away and from wider angles, the sun fools it less often, and it can be fired in the middle of a hard turn.'),
    effect: L('AIM-9E: F-104J, T-2, F-1', 'AIM-9E: F-104J, T-2, F-1'),
    fx: { apply: () => {}, applies: (s) => s.hardpoints.some((h) => h.accepts.includes('missile')) },
  }),
  node({
    id: 'jp_kinsei', nation: 'jp', era: 1, cat: 'motor', time: 110, requires: ['m_vp_prop'],
    name: L('Mitsubishi Kinsei ve Zuisei', 'Mitsubishi Kinsei and Zuisei'),
    desc: L('Mitsubishi’nin 14 silindirli motorları: Kinsei (D3A) ve Zuisei soyundan Ha-102 (Ki-45) ile Ha-26 (Ki-51). D3A, Ki-45 ve Ki-51’i açar; bu motorları güçlendirir.',
      'Mitsubishi’s 14-cylinder engines: the Kinsei (D3A) and, from the Zuisei line, the Ha-102 (Ki-45) and Ha-26 (Ki-51). Opens the D3A, Ki-45 and Ki-51 and improves these engines.'),
    effect: L('Kinsei ve Zuisei soyu +%12 güç', 'Kinsei and Zuisei line +12% power'),
    fx: { apply: radialP(1.12), applies: eng(/Kinsei 4|Ha-102|Ha-26/) },
  }),
  node({
    id: 'jp_homare', nation: 'jp', era: 2, cat: 'motor', time: 150, requires: ['m_radial1'],
    name: L('Nakajima Homare (Ha-45)', 'Nakajima Homare (Ha-45)'),
    desc: L('Sakae’nin çapında 18 silindirli, 2.000 bg sınıfı motor (1942): kötü yakıt ve bakımla bu güce zor ulaştı. Ki-84 ve N1K2’yi açar ve güçlendirir.',
      'An 18-cylinder engine of the 2,000 hp class with the Sakae’s diameter (1942): with poor fuel and maintenance it seldom reached that power. Opens and improves the Ki-84 and N1K2.'),
    effect: L('Homare +%12 güç (Ki-84, N1K2)', 'Homare +12% power (Ki-84, N1K2)'),
    fx: { apply: radialP(1.12), applies: eng(/Homare|Ha-45/) },
  }),
  node({
    id: 'jp_naval', nation: 'jp', era: 1, cat: 'nisan', time: 100, requires: ['n_reflector'],
    name: L('Donanma havacılığı eğitimi', 'Naval aviator training'),
    desc: L('Savaş öncesi Japon donanma pilotları dünyanın en uzun ve seçici eğitimlerinden geçti; savaşın başında topçulukta çok ustaydılar.',
      'Pre-war Japanese naval pilots went through some of the longest and most selective training in the world; early in the war they were superb marksmen.'),
    effect: L('Japon avcıları: nişan hatası −%10', 'Japanese fighters: aiming error −10%'),
    fx: { apply: (m) => { m.aimMul *= 0.9; }, applies: and(fighter, fixedGuns) },
  }),
];

/** Ülkede gizlenen ortak düğümler: ülkenin hiçbir uçağına yaramaz, görünen hiçbir düğümün önkoşulu değil. */
export const NATION_HIDE: Record<NationId, readonly string[]> = {
  // 30 mm'lik top kendi düğümünde (uk_aden), eksenel motor uk_avon'da
  uk: ['m_turbo', 'j_axial', 'a_diveflap', 'w_30mm', 'j_37mm', 'j_tiptank'],
  us: ['w_30mm', 'j_37mm'],
  // Luftwaffe pilotlarında G elbisesi yoktu. Kanat ucu tankı (j_tiptank) Almanya ve Japonya'da F-104'ün tankını açar: gizlenmez
  de: ['m_turbo', 'rockets', 'n_rocketsight', 'j_37mm', 'p_gsuit'],
  // Sovyet pilotlarında savaşta ve Kore'de G elbisesi yoktu (ortak açıklama da böyle der)
  su: ['m_turbo', 'w_30mm', 'j_37mm', 'j_tiptank', 'p_gsuit'],
  jp: ['m_turbo', 'rockets', 'n_rocketsight', 'w_30mm', 'j_37mm'],
};

/** Ülkede uçağın motor önkoşulu kendi motorunun düğümüne geçer: uçak kimliği → { ortak önkoşul: ülke düğümü }. */
export const NATION_REQ: Record<NationId, Record<string, Record<string, string>>> = {
  uk: { ac_typhoon: { m_100oct: 'uk_sabre' } },
  us: {},
  de: {},
  su: { ac_mig3: { m_v12: 'su_mikulin' }, ac_pe8: { m_v12: 'su_mikulin' } },
  jp: {
    ac_ki84: { m_radial2: 'jp_homare' }, ac_n1k2: { m_radial2: 'jp_homare' },
    ac_d3a1: { m_radial1: 'jp_kinsei' }, ac_ki45: { m_radial1: 'jp_kinsei' }, ac_ki51: { m_radial1: 'jp_kinsei' },
  },
};

/** Ülke sürümlerinin metinleri: düğüm kimliği → [ad, açıklama, etki]. */
export const NATION_TEXT: Record<NationId, Record<string, [string, string, string | undefined]>> = Object.fromEntries(
  (Object.keys(VARIANTS) as NationId[]).map((n) => [n, Object.fromEntries(Object.entries(VARIANTS[n]).map(([id, v]) => [id, [v.name, v.desc, v.effect]]))]),
) as Record<NationId, Record<string, [string, string, string | undefined]>>;

/** Ülkenin etkileri: ortak düğümün ülke sürümü (varsa) ve ülkeye özel düğümler. */
export const NATION_FX: Record<NationId, Record<string, NationFx>> = Object.fromEntries(
  (Object.keys(VARIANTS) as NationId[]).map((n) => [n, {
    ...Object.fromEntries(Object.entries(VARIANTS[n]).filter(([, v]) => v.fx).map(([id, v]) => [id, v.fx!])),
    ...Object.fromEntries(NATION_NODES.filter((x) => x.nation === n).map((x) => [x.id, x.fx])),
  }]),
) as Record<NationId, Record<string, NationFx>>;
