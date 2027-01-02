// Stratejik yapay zekâ (rakip ülke) ve iki taraf için ortak alarm (otomatik önleme) mantığı.

import type { World } from './world';
import type { Airbase } from './structures/airbase';
import { TAXI_TIME } from './structures/taxi';
import type { Aircraft } from './aircraft/aircraft';
import { KEEP_KINDS, STRUCTURE_DEFS, isMine, type Structure } from './structures/structure';
import { SPECS, SPEC_LIST, type AircraftSpec, type Role } from './aircraft/specs';
import { defaultPlan, type MissionPlan } from './ai/missions';
import type { LaunchGroup } from './world';
import { flakTarget } from './ai/strike';
import { TECH, TECH_BY_ID, aaStarterNode, requiresOf, techVisible, type Research, type TechNode } from './tech';
import { NATION_NODES } from './nationTech';
import { inNation, nationOf, type NationId } from './nations';
import { AA_WEAPONS, AA_WEAPON_ORDER, type AAWeaponId } from './structures/airDefense';
import { AA_NATION_GUNS, AA_STARTER, aaStarter, type AAClass } from './structures/aaWeapons';
import { mulberry32 } from '../core/math';
import { groundLevel } from './terrain';
import { BASE_UPGRADE_COST, MAINT_CREW, aircraftPrice, researchCost } from './economy';
import { FIRE_STAFF, FIRE_UPGRADE_COST, roadLinked } from './structures/fireStation';
import { ROAD_MAX, ROAD_MIN, nearestRoad } from './roads';
import { L } from '../i18n';
import * as dm from './dmath';
import { rand, rnd } from './rng';

/**
 * Botun bataryaları: hafif, orta ve ağır, iki grupta; sınıfta açık olan ilk top. A grubu Alman, İsveç ve ABD topları; B grubu
 * 2026-11-18'de eklenen toplar (M45, 61-K, 52-K, 3,7 inç, 10,5 cm). B, kendi topu açılana dek aradaki topu atlar: botlar bir topu
 * kurup sonra benzer güçteki ötekine çevirmekle para harcamasın (61-K Bofors'tan sonra açılır, B'nin orta bataryası 37 mm'de bekler).
 */
const BOT_GUNS: AAWeaponId[][] = [
  ['aa20q', 'oerlikon', 'aa20', 'mg'],
  ['aa40', 'aa37', 'aa20', 'mg'],
  ['aa128', 'aa41', 'aa90', 'aa88', 'aa85', 'aa40', 'aa37', 'aa20', 'mg'],
  ['mg4', 'oerlikon', 'aa20', 'mg'],
  ['aa61k', 'aa37', 'aa20', 'mg'],
  ['aa105', 'aa94', 'aa85', 'aa88', 'aa40', 'aa37', 'aa20', 'mg'],
];

/**
 * Yıkılan batarya ve radar (2026-12-16, oyuncu bildirimi: "üssün yanında yıkılan bataryanın tam üstüne hemen yenisini kuruyor"): bot
 * yerine yenisini REBUILD_WAIT sn sonra, yıkıntıdan en az RUIN_GAP m uzağa kurar. Eskiden yıkılan batarya ilk turda (3 sn) eksik
 * sayılıyor, yer araması aynı noktadan başladığı için yenisi yıkıntının tam üstüne geliyordu: baskının açtığı gedik 1–2 dakikada
 * kapanıyordu (tools/sim/bot_savunma).
 */
const REBUILD_WAIT = 600;
const RUIN_GAP = 250;
/** Bataryanın koruduğu çevre (m): bu kadar yakınında batarya olan nokta yenisini istemez, oradaki eski yıkıntı kalkar. */
const GUARD_R = 1500;
/**
 * Yıkılalı REBUILD_WAIT geçti mi. O zamana dek yapı yerinde sayılır: hem sayıda hem koruduğu noktada (bot çoğu zaman bir batarya eksiktir;
 * yalnız sayıda beklenince sıradaki bataryasını 2 sn sonra boşalan noktaya kuruyordu).
 */
const longGone = (world: World, s: Structure): boolean => s.destroyed && world.time - s.lastHit >= REBUILD_WAIT;

/**
 * Ülke seçen botun sınıf listeleri (hava savunmasının ülke ağaçları, 2026-12-23): ülkenin topları sınıflarına göre en güçlüden; orta topu
 * olmayan ülkede (Japonya) orta yuvaya hafif top, ağır sınıfın ardından orta ve hafif toplar. A ve B grubu aynı (ülkenin topu az). Araç yok:
 * botlar araçlı uçaksavar araştırmaz.
 */
const NATION_BOT_GUNS: Partial<Record<NationId, AAWeaponId[][]>> = {};
function botGuns(nation?: NationId): AAWeaponId[][] {
  if (!nation) return BOT_GUNS;
  const known = NATION_BOT_GUNS[nation];
  if (known) return known;
  const own = AA_NATION_GUNS[nation].filter((id) => !AA_WEAPONS[id].vehicle);
  const desc = (cls: AAClass) => own.filter((id) => AA_WEAPONS[id].cls === cls).sort((a, b) => AA_WEAPONS[b].rank - AA_WEAPONS[a].rank);
  const light = desc('hafif');
  const medium = [...desc('orta'), ...light];
  const heavy = [...desc('agir'), ...medium];
  return (NATION_BOT_GUNS[nation] = [light, medium, heavy, light, medium, heavy]);
}

/** Sınıfta açık olan ilk top (yoksa ülkenin başlangıç topu). */
const classGun = (cls: number, r: Research): AAWeaponId =>
  botGuns(r.nation)[cls].find((g) => r.has(AA_WEAPONS[g].requires ?? undefined)) ?? aaStarter(r.nation);

/**
 * Hava savunma hattının sırası. Radar toplardan önce: yoksa yüksek akın ancak 20 km kala görülür, avcılar 6,5 km'ye tırmanamaz (120. dakikada
 * çoğu botta radar yoktu). Botlar 150 dakikada ancak altı yedi iş bitiriyor.
 */
const DEFENSE_PRIORITY = [
  'hd_20', 'observer', 'hd_rangefinder', 'radar_ew1', 'radio', 'hd_37', 'hd_52k', 'hd_88', 'hd_fort1', 'gci', 'hd_20q', 'hd_37in', 'hd_oerlikon',
  'hd_m45', 'hd_fort2', 'hd_predictor', 'hd_40', 'hd_61k', 'hd_90', 'hd_crew', 'hd_ammo', 'radar_ew2', 'hd_camo', 'hd_gunradar', 'hd_vt',
  'hd_flak41', 'hd_105', 'hd_128', 'hd_fort3',
];

/**
 * Botun kendi savunma sırası (2026-11-18): ağır top (52-K ya da 8,8 cm, hangisinin önce geleceği rastgele) eskisinden erken, ama her
 * bot başka türlü: kimi 37 mm ve ağır topu radardan önce alır (topçu), kimi radardan hemen sonra (dengeli), kimi telsiz ve radarı bitirip
 * (radarcı); öteki işler de birkaç sıra kayar. Önkoşulu açılmamış iş sırasını bekler (`nextDefense` açık olan ilkini seçer). Ana üssün
 * yerinden tohumlanır: başlangıç yerleri rastgele olduğu için her harekâtta farklı, kayıt yüklenince aynı. Ortak Math.random akışına dokunmaz.
 */
function defenseOrder(seed: number, nation?: NationId): string[] {
  const r = mulberry32(seed);
  const pick = r() < 0.5 ? 'hd_52k' : 'hd_88';
  const nat = nation ? nationDefense(nation) : undefined;
  const list = nat?.list ?? DEFENSE_PRIORITY;
  // Ülkede 37 mm'nin yerinde ilk orta top, ağır topun yerinde ilk ağır top; ikinci ağır top sıradaki yerinde kalır (bir üst kuşak)
  const medium = nat ? nat.medium : 'hd_37';
  const heavy = nat ? nat.heavy : pick;
  const other = nat ? undefined : pick === 'hd_52k' ? 'hd_88' : 'hd_52k';
  const roll = r();
  const key = new Map<string, number>();
  // 2 cm hep ilk (her şey ona bağlı); ötekiler ±1 sıra kayar. Ağır top telemetreyi de ister: topçu onu telemetre ve 37 mm biter bitmez alır
  list.forEach((id, i) => key.set(id, i === 0 ? 0 : i + (r() - 0.5) * 2));
  const [k37, kHeavy] = roll < 0.4 ? [1.6, 2.1] : roll < 0.75 ? [2.6, 3.1] : [3.6, 4.1];
  const j37 = r();
  const jHeavy = r();
  const jOther = r();
  if (medium) key.set(medium, k37 + (j37 - 0.5) * 0.3);
  if (heavy) key.set(heavy, kHeavy + (jHeavy - 0.5) * 0.3);
  if (other) key.set(other, kHeavy + 2 + jOther * 4);
  return [...list].sort((a, b) => key.get(a)! - key.get(b)!);
}

/**
 * Ortak sıradaki topların kuşak yerleri: ülke sırasında ülkenin o sınıftaki topları güç sırasıyla bu yerlere girer. Ağırda ilk kuşak
 * (52-K, 8,8 cm) ilk ağır topa, 90 mm ikinciye, Flak 41, 10,5 cm ve 12,8 cm üçüncü ve sonrakilere; 8,8 cm ve 3,7 inçin yeri boş kalır.
 */
const DEF_SLOTS: Record<AAClass, string[]> = {
  hafif: ['hd_20q', 'hd_oerlikon', 'hd_m45'],
  orta: ['hd_37', 'hd_40', 'hd_61k'],
  agir: ['hd_52k', 'hd_90', 'hd_flak41', 'hd_105', 'hd_128'],
  fuze: [],
};

/**
 * Ülke seçen botun savunma sırası: ortak sıradaki topların yerlerine (`DEF_SLOTS`) ülkenin aynı sınıftaki topları girer (2 cm'nin yerinde
 * ülkenin başlangıç topu, araştırması zaten açık); yer kalmazsa sonuna eklenir. Top dışı işler yerinde.
 */
function nationDefense(nation: NationId): { list: string[]; medium?: string; heavy?: string } {
  const own = AA_NATION_GUNS[nation].filter((id) => !AA_WEAPONS[id].vehicle && id !== AA_STARTER[nation]);
  const nodes = (cls: AAClass) =>
    own.filter((id) => AA_WEAPONS[id].cls === cls).sort((a, b) => AA_WEAPONS[a].rank - AA_WEAPONS[b].rank).map((id) => AA_WEAPONS[id].requires!);
  const own3: Record<AAClass, string[]> = { hafif: nodes('hafif'), orta: nodes('orta'), agir: nodes('agir'), fuze: [] };
  const gunOf = new Map(AA_WEAPON_ORDER.filter((id) => AA_WEAPONS[id].requires).map((id) => [AA_WEAPONS[id].requires!, id]));
  const starter = aaStarterNode(nation);
  const list: string[] = [];
  for (const id of DEFENSE_PRIORITY) {
    const g = gunOf.get(id);
    if (!g) list.push(id);
    else if (id === 'hd_20') {
      if (starter) list.push(starter);
    } else {
      const cls = AA_WEAPONS[g].cls;
      const at = DEF_SLOTS[cls].indexOf(id);
      if (at >= 0 && own3[cls][at]) list.push(own3[cls][at]);
    }
  }
  for (const cls of ['hafif', 'orta', 'agir'] as AAClass[]) list.push(...own3[cls].slice(DEF_SLOTS[cls].length));
  return { list, medium: own3.orta[0], heavy: own3.agir[0] };
}

const TECH_PRIORITY = [
  'hd_20', 'observer', 'radio', 'self_sealing', 'm_vp_prop', 'n_reflector', 'hd_fort1', 'pilot_armor', 'w_mg8', 'm_v12',
  'a_metal', 'hd_rangefinder', 'radar_ew1', 'w_20mm', 'drop_tanks', 'm_100oct', 'hd_37', 'hd_20q', 'bombsight2', 'n_recon', 'm_radial1', 'gci',
  'w_turret', 'n_divesight', 'a_diveflap', 'hd_fort2', 'hd_40', 'a_tub', 'rockets', 'n_rocketsight', 'm_wep', 'm_2stage', 'eco_deepmine', 'hd_88', 'w_hispano',
  'hd_ammo', 'hd_crew', 'm_radial2', 'n_gyro', 'p_gsuit', 'radar_ew2', 'w_heavybomb', 'a_bubble', 'a_laminar', 'w_power_turret', 'hd_predictor',
  'hd_camo', 'f_bigtank', 'm_turbo', 'w_30mm', 'hd_gunradar', 'f_internal', 'hd_vt', 'hd_128', 'hd_fort3', 'j_centrifugal', 'j_axial', 'j_eject', 'j_swept', 'j_nene',
  'j_tiptank', 'j_37mm', 'j_radarsight', 'j_hydraulic',
];

// Me 262 A-1a/U4 (ac_me262u4) listede yok: tek 50 mm toplu bombardıman avcısı avcıya karşı zayıf, bot ise en yeni avcıyı
// her işe gönderir (bestUnlocked). Araştırmazsa hiç üretmez; eklemek bot dengesini değiştirir (240 dk'lık ölçüm ister).
const VEHICLE_PRIORITY = [
  'ac_spitfire1', 'ac_bf109f', 'ac_sbd3', 'ac_ju88a4', 'ac_bf110c', 'ac_p40e', 'ac_il2', 'ac_a6m2', 'ac_spitfire5', 'ac_bf109g',
  'ac_fw190a5', 'ac_pe2', 'ac_il2m3', 'ac_ju87d', 'ac_b25j', 'ac_yak3', 'ac_la7', 'ac_spitfire9', 'ac_p51d', 'ac_p47d', 'ac_p38j',
  'ac_f6f5', 'ac_typhoon', 'ac_mosquito', 'ac_b17g', 'ac_lancaster', 'ac_sb2c', 'ac_il10',
  'ac_me262', 'ac_meteor3', 'ac_he162', 'ac_ar234', 'ac_f8f', 'ac_f4u4', 'ac_seafury', 'ac_ad4', 'ac_a26b', 'ac_b29', 'ac_vampire',
  'ac_f80c', 'ac_mig15', 'ac_f86f', 'ac_f84g', 'ac_il28', 'ac_canberra',
];

/**
 * Ülkeli bot (2026-12-10). Uçak araştırması sabit sırayla değil: üç sınıfın (avcı, saldırı ve pike, bombardıman) en iyi uçağının yılı
 * karşılaştırılır (saldırıya +0,5, bombardımana +1 yıl pay), en geride kalan sınıf için ülke ağacında bedel başına en çok kazandıran
 * yükseltme seçilir (avcıda azami hız, ötekilerde yıl; bedel kendisi ve araştırılmamış bütün önkoşulları, ülke yolu ve motor düğümleri
 * dahil). Yalnız yıl ölçülünce İngiliz botu Spitfire yerine Sea Hurricane'a gidip orada kaldı. Ortak sıranın ülkeye süzülmüşü denendi:
 * ABD botu ilk iş pahalı B-25J'ye gidip 240 dakika P-40E ile, Sovyet botu Pe-2'yi bekleyip I-16 ile kaldı (tools/sim/bot_ulke).
 * Yakın ufuk: zinciri NATION_REACH'ten (12.000 kr) ucuz yükseltme varsa yalnız onlar arasından seçilir, yoksa en ucuzu. Ufuksuz
 * kuralda Alman botu Bf 109 F'ten sonra 19 bin kr'lik Me 262 ve 21 bin kr'lik Ar 234 zincirine gidip harekâtın sonuna dek Bf 109 F ve
 * Ju 87 D ile kaldı (10 koşunun 5'inde elendi).
 * Sınıfında hiç uçağı olmayan ülke (İngiltere'de pike ya da taarruz yok) o sınıfı başlangıç avcısının yılından sayar. Mühendislikte
 * ortak sıra, ardından ülkenin kendi düğümleri (gizli ortak düğümler zaten açılamaz). Ülkesiz bot eskisi gibi.
 */
const NATION_REACH = 12000;
/**
 * Ufuk zamanla genişler (2026-12-14, oyuncu bildirimi #88: "botlar jete geçmiyor"): 2. saatten sonra saatte 12.000 kr. Sabit ufukta jet
 * avcısının zinciri (Me 262 ~36 bin, Meteor ~43 bin, MiG-9 ~53 bin, F-80C ~57 bin kr) hiç ufka girmiyordu: 10 tohum × 600 dk'da 50 bottan
 * 7. saatte 4'ü (Japon), 10. saatte 14'ü jet araştırmıştı; şimdi 15 ve 31 (`tools/sim/bot_jet`).
 */
const REACH_FROM = 7200;
const REACH_GROW = 12000 / 3600;
const nationReach = (t: number): number => NATION_REACH + Math.max(0, t - REACH_FROM) * REACH_GROW;
/**
 * Ülkeli bot ilk 30 dakikada uçak araştırmaz (2026-12-10). Alman botu 11. dakikada 9.850 kr'lik Ju 87 D'yi araştırıyordu: ilk yarım
 * saatte araştırmaya 20 bin kr (ötekiler 7–11 bin), sonra Bf 109 F iki saat para bekledi, araştırma beklerken üs tesisleri ve
 * uçaksavar kurulmadı. 10 tohum × 240 dk (tools/sim/bot_ulke): Alman botu 6/10 → 3/10 elendi, kazancı 212 → 309 bin kr (ötekiler
 * 300–363 bin); bütün botlarda elenme 12/50 → 9/50. Bu sınır ve aşağıdaki avcı önceliği birlikte ölçüldü.
 */
const NATION_RESEARCH_AT = 1800;
const NATION_TREE = new Map<NationId, { planes: TechNode[]; tech: string[] }>();
function nationTree(nation: NationId): { planes: TechNode[]; tech: string[] } {
  let o = NATION_TREE.get(nation);
  if (!o) {
    const planes = TECH.filter((t) => t.kind === 'aircraft' && t.id !== 'ac_me262u4' && !t.future && !!t.specId && SPECS[t.specId]?.playable
      && inNation(nation, t.specId) && techVisible(t, nation));
    const own = NATION_NODES.filter((x) => x.nation === nation).sort((a, b) => a.era - b.era).map((x) => x.id);
    o = { planes, tech: [...TECH_PRIORITY, ...own] };
    NATION_TREE.set(nation, o);
  }
  return o;
}

/**
 * Düğümün ve araştırılmamış bütün önkoşullarının bedeli: uçakta fiyat payı sayılmaz (yalnız süreden gelen kısım). Gerçek bedel
 * (fiyatla) denendi (2026-12-10): seçimler pahalı uçaklardan kaçtı, 10 tohumda kazanç 318 → 289 bin kr, elenme 9 → 10.
 */
function chainCost(id: string, r: Research, nation: NationId, seen: Set<string>): number {
  if (r.done.has(id) || seen.has(id)) return 0;
  seen.add(id);
  const t = TECH_BY_ID[id];
  if (!t) return 0;
  return researchCost(t) + requiresOf(t, nation).reduce((n, q) => n + chainCost(q, r, nation, seen), 0);
}

function nextNationVehicle(r: Research, nation: NationId, reach = NATION_REACH): string | undefined {
  const cls = (sp: AircraftSpec) => (sp.role === 'fighter' ? 0 : sp.role === 'bomber' ? 2 : 1);
  // Avcıda ölçüt azami hız (yıl yanıltıyor: 1942'nin Sea Hurricane'ı Spitfire I'den yavaş), ötekilerde yıl
  const metric = (sp: AircraftSpec, c: number) => (c === 0 ? sp.vMax : sp.year);
  const start = SPECS[nationOf(nation)!.fighter].year;
  const best: (AircraftSpec | null)[] = [null, null, null];
  const open: TechNode[] = [];
  for (const t of nationTree(nation).planes) {
    const sp = SPECS[t.specId!];
    const c = cls(sp);
    if (r.done.has(t.id)) {
      if (!best[c] || metric(sp, c) > metric(best[c]!, c)) best[c] = sp;
    } else open.push(t);
  }
  if (!open.length) return undefined;
  // Jet önce (2026-12-14, #88): ufka giren, en iyi avcıdan hızlı jet avcısı sınıf sırasını beklemez; zinciri en ucuz olan seçilir.
  // Yalnız biraz hızlı ama ağırlığına göre itkisi en az dörtte bir fazla olan da (2026-12-27): F-84F ile CL-13'ün azami hızı 4 km/sa
  // ayrı; Alman botu iyi dövüşen avcısına (eskiden MiG-15) 116 yerine 176 bin kr'lik araştırmada varıyordu. Öteki ülkelerin sırası aynı
  const push = (sp: AircraftSpec) => ((sp.engine.abKn ?? sp.engine.kn ?? 0) * sp.engines) / sp.massEmpty;
  const better = (sp: AircraftSpec, b: AircraftSpec | null) =>
    sp.vMax > (b?.vMax ?? 0) * 1.02 || (!!b && b.engine.kind === 'jet' && sp.vMax > b.vMax && push(sp) > push(b) * 1.25);
  const jets = open
    .filter((t) => SPECS[t.specId!].role === 'fighter' && SPECS[t.specId!].engine.kind === 'jet' && better(SPECS[t.specId!], best[0]))
    .map((t) => ({ t, cost: Math.max(1, chainCost(t.id, r, nation, new Set())) }))
    .filter((x) => x.cost <= reach);
  if (jets.length) return jets.sort((a, b) => a.cost - b.cost)[0].t.id;
  const PAD = [0, 0.5, 1];
  const age = (c: number) => (best[c]?.year ?? start) + PAD[c];
  for (const c of [0, 1, 2].sort((x, y) => age(x) - age(y))) {
    const from = best[c] ? metric(best[c]!, c) : c === 0 ? 0 : start - 1;
    const need = c === 0 ? from * 1.02 : from;
    const cand = open.filter((t) => cls(SPECS[t.specId!]) === c && metric(SPECS[t.specId!], c) > need)
      .map((t) => ({ t, cost: Math.max(1, chainCost(t.id, r, nation, new Set())) }));
    if (!cand.length) continue;
    const near = cand.filter((x) => x.cost <= reach);
    if (!near.length) return cand.sort((a, b) => a.cost - b.cost)[0].t.id;
    // Bedel başına kazanç: ufuktaki iyi uçak, yolundaki ara uçaklarla birlikte seçilebilir
    let pick = near[0];
    let score = 0;
    for (const x of near) {
      const k = (metric(SPECS[x.t.specId!], c) - from) / x.cost;
      if (k > score) {
        score = k;
        pick = x;
      }
    }
    return pick.t.id;
  }
  return open.sort((x, y) => SPECS[x.specId!].year - SPECS[y.specId!].year)[0].id;
}

export interface CommanderState {
  /** Eski kayıtlarda yok. */
  defenseFund?: number;
  timer: number;
  raidTimer: number;
  capCooldown: number;
  homeSeed: number;
  /** Yatırım fonu (eski kayıtlarda yalnız maden fonuydu). */
  mineFund?: number;
  investFund?: number;
  forceFund?: number;
  ferryTimer?: number;
  foe?: number | null;
  stage?: RaidStage;
  stageRaids?: number;
  stageStart?: number;
  focusId?: number | null;
  /** Büyük akın: sıradakinin zamanı, toplanma başladıysa başlangıcı (eski kayıtlarda yok). */
  massAt?: number;
  massStart?: number | null;
  /** Şehrin ulaştığı en büyük konut kapasitesi (yıkılınca bu boyuta kadar yeniden kurulur). */
  peakHousing?: number;
}

/**
 * Büyük akın (2026-11-25, oyuncu bildirimi: "botlar yoğun, kalabalık akın pek yapmıyor, ağır bombardıman uçağını neredeyse hiç
 * kullanmıyor"): bot zaman zaman küçük baskınları keser, saldırı uçaklarını biriktirir, sonra bütün hazır saldırı uçakları eskortla
 * aynı hedefe kalkar (bombardıman, pike ve taarruz ayrı paketler). İlk akın MASS_FIRST'ten sonra, sonra MASS_GAP aralıkla.
 */
const MASS_FIRST = 2700;
const MASS_GAP: [number, number] = [1200, 1800];
/** Toplanma bu kadar sürer; eşik dolmasa da en az MASS_MIN uçakla kalkılır, o da yoksa vazgeçilir. */
const MASS_GATHER = 900;
const MASS_MIN = 5;
/** Akının istenen saldırı uçağı sayısı: 8'den başlar, her yarım saatte 2 artar (en çok 16). */
const massWant = (t: number): number => Math.min(16, 8 + 2 * Math.floor(Math.max(0, t - MASS_FIRST) / 1800));
/** Asgari filodaki bombardıman uçağı: 30. dakikadan sonra 2, her yarım saatte 1 artar (en çok 6). */
const bomberWant = (t: number): number => (t < 1800 ? 0 : Math.min(6, 2 + Math.floor((t - 1800) / 1800)));

/** Hedef ülkeye karşı baskın evresi: önce çevresi (savunma, radar, fabrika, madenler), sonra ana üssü. */
type RaidStage = 'outer' | 'base';
/** Çevre evresi en çok bu kadar baskın ya da süre sürer (botlar oyalanmasın). */
const OUTER_RAIDS = 2;
const OUTER_TIME = 1500;

/**
 * Botun bu kadar ocağı olunca derin maden (2027-01-02): araştırdıysa önce sıradan ocaklarını birer birer derinleştirir, sonrakileri derin
 * kurar; araştırana dek sıradan ocak kurmayı sürdürür.
 */
const DEEP_AFTER = 3;

/** Yatırım fonunun sıradaki hedefi. */
type Invest = { kind: 'mine' | 'deepmine' | 'airbase'; cost: number } | { kind: 'deepen'; cost: number; mine: Structure } | { kind: 'factory'; cost: number; base: Airbase };

/** Askeri fonun sıradaki alımı. */
type Need =
  | { kind: 'aircraft'; specId: string; price: number }
  | { kind: 'aa' | 'radar'; price: number };

/**
 * Gelir payları: yatırım fonu (maden, yeni hava üssü, fabrika) ve askeri ihtiyaç varken askeri fon; kalanı ve dolan
 * fonların taşanı araştırmaya, yükseltmelere ve fazla uçağa gider.
 */
const INVEST_SHARE = 0.2;
/** Botun itfaiye kurduğu ve yükselttiği ev sayıları (seviye 1, 2, 3). */
const FIRE_HOMES = [0, 6, 12, 20];
/** İtfaiye harcamasından sonra kasada kalması gereken (askerî fon dışında) para. */
const FIRE_SPARE = 3000;
/** Botun dükkânları: kaç eve bir tane ve en çok kaç tane; müşterisi bu paydan az olacak yere kurulmaz. */
const BOT_SHOPS = [{ kind: 'cornershop', homes: 10, max: 4 }, { kind: 'store', homes: 24, max: 2 }] as const;
const BOT_SHOP_MIN = 0.2;
/** İkinci üs kurulana kadar: son üs yıkılınca kasada yenisinin parası yoksa taraf elenir. */
const INVEST_SHARE_ONE_BASE = 0.35;
const DEFENSE_SHARE_ONE_BASE = 0.05;
const FORCE_SHARE = 0.3;
/**
 * Gelirin topa ayrılan payı. Filo ve yatırım fonları parayı hep önce aldığı için botlar 90 dakikada 12,7 mm'de kalıyordu: 1,8 km'nin
 * üstünde uçan bombardıman uçağına hiçbir batarya ateş edemiyordu. Pay yatırımdan gelir (0,35 → 0,20 + 0,15): toplam ayrılan para aynı
 * kalsın, araştırmanın parası azalmasın (ayrı rezerv yapınca uçak araştırması geriledi). Tek üslü botta yatırım payına dokunulmaz: payı her
 * zaman kısınca ikinci üsler azaldı ve botlar 170–230. dakikalarda elenmeye başladı (0/16 → 7/16).
 */
const DEFENSE_SHARE = 0.15;
/** Savunma fonu tavanı (2026-11-11 hava savunması fiyatları ×1,5: 9.000 → 13.500). */
const DEFENSE_MAX = 13500;
/** Fon dolmadan da yatırım yapılır: kasada maliyetinin üstünde bu kadar para varsa (yapılar ×3: 6.000 → 18.000). */
const INVEST_SPARE = 18000;

interface Fleet {
  fighters: number;
  strikers: number;
  /** Saldırı uçaklarından bombardıman rolündekiler. */
  bombers: number;
  /** Hangarda ve fabrika kuyruğunda yer (uçak sayısı). */
  room: number;
}

export interface CommanderOptions {
  research: boolean;
  upgrades: boolean;
  production: boolean;
  cap: boolean;
  raids: boolean;
  /** İlk baskına kadar süre (s). */
  firstRaid: number;
  /** Sandbox davranışı (yoksa normal; eski kayıtlar ve sandbox dışı harekât). */
  behavior?: Behavior;
}

/**
 * Botun davranışı (basic sandbox mode, 2026-12-14). Barışçıl hiç uçak kaldırmaz (baskın, devriye, alarm kolu, üsler arası nakil yok)
 * ve üretmez; bataryaları yine ateş eder, iki batarya fazla kurar. Savunmacı baskın yapmaz, devriye ve alarm kolu kaldırır; saldırı
 * uçağı yerine avcı üretir, iki batarya fazla kurar. Saldırgan erken saldırır, daha çok saldırı uçağı üretir, büyük akınları sık
 * (minFleet, produce, defenses, TEMPO_AGGRESSIVE).
 */
export type Behavior = 'peaceful' | 'defensive' | 'normal' | 'aggressive';
export const BEHAVIORS: Behavior[] = ['peaceful', 'defensive', 'normal', 'aggressive'];

/** Davranışa göre akın takvimi: ilk büyük akın, akın aralığı, toplanma süresi, istenen uçaktan eksik, küçük baskın aralığı çarpanı. */
interface Tempo { massFirst: number; massGap: [number, number]; gather: number; wantLess: number; raidMul: number }
const TEMPO_NORMAL: Tempo = { massFirst: MASS_FIRST, massGap: MASS_GAP, gather: MASS_GATHER, wantLess: 0, raidMul: 1 };
const TEMPO_AGGRESSIVE: Tempo = { massFirst: 1500, massGap: [660, 1000], gather: 600, wantLess: 2, raidMul: 0.5 };
const tempoOf = (b: Behavior | undefined): Tempo => (b === 'aggressive' ? TEMPO_AGGRESSIVE : TEMPO_NORMAL);

/**
 * Açılmış uçaklar arasından role göre en yenileri (yıl, sonra hız). Ülkeli botta avcılar hıza göre: ülke ağacında yeni ama yavaş yan
 * dal uçakları var (İngiliz botu Spitfire varken 1942'nin Sea Hurricane'ını üretiyordu).
 */
export function bestUnlocked(research: Research, role: Role, n = 2): AircraftSpec[] {
  const bySpeed = !!research.nation && role === 'fighter';
  return SPEC_LIST.filter((s) => s.role === role && s.playable && research.hasAircraft(s.id))
    .sort((a, b) => (bySpeed ? b.vMax - a.vMax || b.year - a.year : b.year - a.year || b.vMax - a.vMax))
    .slice(0, n);
}

/** Bu üste hazır bekleyen avcı tipleri, en iyisi önce. */
/**
 * Önleyicinin kalkıp verilen irtifaya tırmanma süresi (sn): kalkış ~75 sn + tam güçle tırmanış (yükle biraz yavaş).
 * Fw 190 A-5 ~7 km'ye ~11 dk; 1943'te Alman kontrolü bu yüzden kolları radarla 150 km'den izleyip erken kaldırırdı.
 */
function timeToAltitude(spec: AircraftSpec, from: number, to: number): number {
  let t = 75;
  const { alt, climb } = spec.perf;
  for (let h = Math.max(0, from); h < to; h += 250) {
    const i = Math.min(Math.floor(h / 500), alt.length - 1);
    t += Math.min(250, to - h) / Math.max(climb[i] * 0.85, 2);
  }
  return t;
}

function readyFighters(b: Airbase): string[] {
  const ids = [...new Set(b.inventory.filter((a) => a.status === 'ready').map((a) => a.specId))];
  return ids.filter((id) => SPECS[id].role === 'fighter').sort((x, y) => SPECS[y].year - SPECS[x].year || SPECS[y].vMax - SPECS[x].vMax);
}

export class Commander {
  private timer = 2;
  private raidTimer: number;
  private capCooldown = 20;
  private homeSeed = 3;
  /** Kasabada arsa bulunamayan deneme sayısı (üçten sonra yolsuz ev). */
  private noLot = 0;
  /** Dükkâna uygun arsa bulunamayınca bir sonraki deneme. */
  private shopRetry = 0;
  /** Sıradaki yatırım (maden, hava üssü, fabrika) için ayrılan para (gelirin INVEST_SHARE'i). */
  private investFund = 0;
  /** Üs yeri art arda bulunamadı: bu zamana dek yatırım sırası üssü atlar (kaydedilmez). */
  private baseFails = 0;
  /** Ev yeri bulunamadı: bu zamana dek ev aranmaz (kaydedilmez). */
  private housingRetry = 0;
  /** Yola bağlama denemeleri (yapı → zaman). */
  private readonly linkTried = new Map<number, number>();
  private baseBlockedUntil = 0;
  /** Bu turun yatırım hedefi. */
  private invest: Invest | null = null;
  /** Üsler arası uçak dengelemesine kalan süre (s). */
  private ferryTimer = 300;
  /** Askeri fon: asgari filonun sıradaki uçağı, uçaksavar ya da radar için ayrılan para (gelirin FORCE_SHARE'i). */
  private forceFund = 0;
  /** Topa ayrılmış para (kr). */
  private defenseFund = 0;
  private lastEarned = -1;
  /** Bu turun askeri ihtiyacı. */
  private need: Need | null = null;
  /** Hedef ülke ve baskın evresi; yarım kalan hedef (odak). */
  private foe: number | null = null;
  private stage: RaidStage = 'outer';
  private stageRaids = 0;
  private stageStart = 0;
  private focusId: number | null = null;
  private massAt = MASS_FIRST;
  private massStart: number | null = null;
  private peakHousing = 0;

  constructor(
    readonly team: number,
    readonly opts: CommanderOptions,
  ) {
    this.raidTimer = opts.firstRaid;
    this.massAt = tempoOf(opts.behavior).massFirst;
  }

  /** Baskın ve akın yapar mı (barışçıl ve savunmacı yapmaz). */
  private get attacks(): boolean {
    const b = this.opts.behavior;
    return this.opts.raids && b !== 'peaceful' && b !== 'defensive';
  }

  /** Kayıt için zamanlayıcılar. */
  saveState(): CommanderState {
    return {
      defenseFund: this.defenseFund, timer: this.timer, raidTimer: this.raidTimer, capCooldown: this.capCooldown, homeSeed: this.homeSeed, investFund: this.investFund, ferryTimer: this.ferryTimer,
      forceFund: this.forceFund, foe: this.foe, stage: this.stage, stageRaids: this.stageRaids, stageStart: this.stageStart, focusId: this.focusId,
      massAt: this.massAt, massStart: this.massStart, peakHousing: this.peakHousing,
    };
  }

  loadState(st: CommanderState): void {
    this.defenseFund = st.defenseFund ?? 0;
    this.timer = st.timer;
    this.raidTimer = st.raidTimer;
    this.capCooldown = st.capCooldown;
    this.homeSeed = st.homeSeed;
    this.investFund = st.investFund ?? st.mineFund ?? 0;
    this.ferryTimer = st.ferryTimer ?? 300;
    this.forceFund = st.forceFund ?? 0;
    this.foe = st.foe ?? null;
    this.stage = st.stage ?? 'outer';
    this.stageRaids = st.stageRaids ?? 0;
    this.stageStart = st.stageStart ?? 0;
    this.focusId = st.focusId ?? null;
    this.massAt = st.massAt ?? MASS_FIRST;
    this.massStart = st.massStart ?? null;
    this.peakHousing = st.peakHousing ?? 0;
  }

  update(world: World, dt: number): void {
    if (world.teams[this.team]?.eliminated) return;
    this.timer -= dt;
    this.raidTimer -= dt;
    this.capCooldown -= dt;
    this.ferryTimer -= dt;
    if (this.timer > 0) return;
    this.timer = 3;
    const r = world.teams[this.team].research;
    if (this.opts.research) {
      // Uçak hattı para beklerken mühendislik hattına yeni iş verilmez: ucuz araştırmalar parayı hep önce kapıyor,
      // 6.200 kr'lik Spitfire'a hiç para birikmiyordu (90 dakikada hiçbir bot yeni uçağa geçemedi)
      if (!r.slots.tech.current && r.slots.tech.queue.length === 0 && !r.waiting.vehicle) {
        const next = (r.nation ? nationTree(r.nation).tech : TECH_PRIORITY).find((id) => TECH_BY_ID[id] && r.slotOf(TECH_BY_ID[id]) === 'tech' && r.available(TECH_BY_ID[id]));
        if (next) r.enqueue(next);
      }
      if (!r.slots.defense.current) {
        // Sıradaki iş ya da para bekleyen iş. Savunma fonu yetiyorsa filo ve uçak araştırması beklerken de başlar: bir bot 1.750 kr'lik
        // 37 mm'yi 100 dakikadan fazla bekliyordu. Fon rezervden düşer, araştırma adımı ödemeyi kendisi yapar.
        const queued = r.slots.defense.queue[0];
        const next = queued ?? this.nextDefense(world, r);
        if (next) {
          const tm = world.teams[this.team];
          const cost = researchCost(TECH_BY_ID[next]);
          // Açık topa çevrilecek batarya varken fon araştırmaya gitmez: ucuz işler 8,8 cm'in ~5.700 kr'sini hiç biriktirmiyordu
          if (world.economyEnabled && this.defenseFund >= cost && tm.money >= tm.reserve && !this.gunsPending(world, r)) {
            this.defenseFund -= cost;
            tm.reserve = Math.max(0, tm.reserve - cost);
            if (!queued) r.enqueue(next);
          } else if (!queued && !r.waiting.vehicle) r.enqueue(next);
        }
      }
      if (!r.slots.vehicle.current && r.slots.vehicle.queue.length === 0) {
        // Hedefe yönelik: sıradaki uçak önkoşullarıyla birlikte sıraya girer (mühendislik hattı önce onları araştırır).
        // Yalnız açık olanlar seçilince uçak hattı çoğu zaman boş kalıyordu
        const next = r.nation ? (world.time < NATION_RESEARCH_AT ? undefined : nextNationVehicle(r, r.nation, nationReach(world.time))) : VEHICLE_PRIORITY.find((id) => TECH_BY_ID[id] && !TECH_BY_ID[id].future && !r.done.has(id));
        if (next) r.enqueue(next);
      }
    }
    // Bütçe: önce asgari filo, sonra araştırma ve geri kalanı; gelirin bir payı sıradaki madene ayrılır. Eskiden
    // madenin bütün parası yedekte tutuluyordu: botlar oyunun çoğunu maden parası biriktirerek geçiriyor, araştırma
    // ve üretim duruyordu (90 dakikada hâlâ ilk uçaklar, filo 9'dan 5–7'ye inmiş)
    const tm = world.teams[this.team];
    const income = this.lastEarned < 0 ? 0 : Math.max(0, tm.earned - this.lastEarned);
    this.lastEarned = tm.earned;
    const fleet = this.fleet(world);
    this.need = this.opts.production ? this.nextNeed(world, fleet) : null;
    this.invest = this.opts.production && world.economyEnabled ? this.nextInvest(world) : null;
    tm.reserve = this.opts.production ? this.budget(world, income, fleet) : 0;
    // Son hava üssü yıkıldı: bütün para yenisine (kurulamazsa taraf elenir)
    if (this.opts.production && this.rebuildBase(world)) return;
    // Son fabrika yıkıldı: para yenisine ayrılır, o arada yalnız hava üssü onarılır (son üssü düşen taraf elenir); devriye ve
    // akınlar sürer
    const saving = this.opts.production && this.rebuildFactory(world);
    if (this.opts.production && !saving) {
      this.ensureHousing(world);
      this.produce(world, fleet);
      this.ensureInvest(world);
      this.upgradeFire(world);
      this.buildShops(world);
    }
    if (this.opts.production) this.autoRepair(world, saving);
    const peaceful = this.opts.behavior === 'peaceful';
    if (this.opts.production && this.ferryTimer <= 0) {
      this.ferryTimer = 300;
      if (!peaceful) this.rebalance(world);
    }
    if (this.opts.upgrades && !saving) this.upgradeDefenses(world);
    if (this.opts.production && !saving) {
      this.ensureDefenses(world);
      this.clearRuins(world);
    }
    if (this.opts.cap && !peaceful && this.capCooldown <= 0) this.maintainCap(world);
    const attacks = this.attacks;
    const tempo = tempoOf(this.opts.behavior);
    if (attacks && this.massStart === null && world.time >= this.massAt) this.massStart = world.time;
    if (attacks && this.massStart !== null) {
      // Büyük akın için toplanma: küçük baskın yok, hazır saldırı uçakları birikir
      const ready = this.readyStrikers(world);
      const waited = world.time - this.massStart;
      const want = Math.max(MASS_MIN, massWant(world.time) - tempo.wantLess);
      if ((ready >= want || (waited > tempo.gather && ready >= MASS_MIN)) && this.launchMass(world)) {
        this.massStart = null;
        this.massAt = world.time + rand(tempo.massGap[0], tempo.massGap[1]);
        this.raidTimer = 300 + rand(0, 180);
      } else if (waited > tempo.gather * 1.5) {
        this.massStart = null;
        this.massAt = world.time + 600 * tempo.raidMul;
      }
    } else if (attacks && this.raidTimer <= 0 && world.time < tempo.massFirst) {
      // Küçük baskınlar yalnız ilk büyük akına kadar: sonra saldırı uçakları akınlar arasında birikir (2–3 uçaklık baskınlar
      // filoyu eritiyor, 240 dakikada en büyük akın 5–7 uçakta kalıyordu)
      // Hazır saldırı uçağı yoksa kısa süre sonra yeniden dene (eskiden 7–12 dk erteleniyordu)
      // Ana üsse yüklenirken hazır uçak birikmeden yeniden kalkılır
      this.raidTimer = this.launchRaid(world) ? (this.stage === 'base' ? 180 + rand(0, 120) : 420 + rand(0, 300)) * tempo.raidMul : 60 + rand(0, 30);
    }
  }

  /** Kullanılabilir üslerde hazır bekleyen saldırı uçağı (avcı dışı). */
  private readyStrikers(world: World): number {
    let n = 0;
    for (const b of world.airbasesOf(this.team)) {
      if (!b.usable) continue;
      for (const af of b.inventory) if (af.status === 'ready' && SPECS[af.specId].role !== 'fighter' && SPECS[af.specId].playable) n++;
    }
    return n;
  }

  /** Hava üssü kalmadıysa yenisini kur; üs yoksa true (o tur başka harcama yapılmaz). */
  private rebuildBase(world: World): boolean {
    if (world.structures.some((s) => s.team === this.team && s.kind === 'airbase' && !s.destroyed)) return false;
    const tm = world.teams[this.team];
    const cost = world.structureCost(this.team, 'airbase');
    tm.reserve = cost;
    if (!world.canAfford(this.team, cost)) return true;
    const anchors = world.structures.filter((s) => s.team === this.team && !s.destroyed);
    tm.reserve = 0;
    if (!this.placeAirbase(world, anchors, null, 2500, 14500)) tm.reserve = cost;
    return true;
  }

  /**
   * Son fabrika yıkıldı (2026-12-11, oyuncu bildirimleri #76, #81: "fabrikalarını hemen bombaladım, iki saat sonra bile yenisini
   * kuramadılar"): yeni fabrika yatırım sırasında 90. dakikayı ve madenleri bekliyordu, yıkık yapı onarılmıyor; bot saatlerce uçak
   * üretemiyordu. Artık son hava üssü gibi: para ayrılır, yetince çalışan ilk üssün fabrika yerine kurulur. Yer yoksa (fabrika
   * yeri kapalı) eski sıra sürer, bot takılıp kalmaz. true: para biriktiriliyor (o tur başka harcama yapılmaz).
   */
  private rebuildFactory(world: World): boolean {
    if (world.structures.some((s) => s.team === this.team && s.kind === 'factory' && !s.destroyed)) return false;
    const base = world.airbasesOf(this.team).find((b) => b.s.active && world.checkBaseFactory(b, true).ok);
    if (!base) return false;
    const tm = world.teams[this.team];
    const cost = world.structureCost(this.team, 'factory');
    tm.reserve = cost;
    if (!world.canAfford(this.team, cost)) return true;
    tm.reserve = 0;
    // Kurulamadıysa (denetimden geçtiği hâlde) bu tur olağan harcama: biriktirme kipinde takılıp kalmasın
    if (!world.placeBaseFactory(base)) return false;
    world.log(L(`${tm.name} komuta: yeni uçak fabrikası kuruluyor`, `${tm.name} command: building a new aircraft factory`), this.team, 'build');
    return true;
  }

  /**
   * Hava üssü kur: pist uzun ve düz yer ister, her tur verilen yapıların çevresinde rastgele yer ve yön denenir.
   * dir verilirse o yönün ±60°'si.
   */
  private placeAirbase(world: World, anchors: Structure[], dir: number | null, rMin: number, rMax: number): boolean {
    for (let k = 0; k < 40 && anchors.length; k++) {
      const a = anchors[Math.floor(rnd() * anchors.length)];
      const ang = dir === null ? rnd() * Math.PI * 2 : dir + (rnd() - 0.5) * 2 * (Math.PI / 3);
      const r = rMin + rnd() * (rMax - rMin);
      const x = a.pos.x + dm.cos(ang) * r;
      const z = a.pos.z + dm.sin(ang) * r;
      const h = Math.floor(rnd() * 12) * (Math.PI / 12);
      if (!world.checkPlacement(this.team, 'airbase', x, z, h).ok) continue;
      if (world.placeStructure(this.team, 'airbase', x, z, h)) {
        world.log(L(`${world.teams[this.team].name} komuta: yeni hava üssü kuruluyor`, `${world.teams[this.team].name} command: building a new airbase`), this.team, 'build');
        return true;
      }
    }
    return false;
  }

  /** İstenen hava üssü sayısı: 45. dakikadan ikinci, 150. dakikadan üçüncü üs. */
  private basesWanted(world: World): number {
    return world.time >= 9000 ? 3 : world.time >= 2700 ? 2 : 1;
  }

  /**
   * Yatırım fonunun sıradaki hedefi: 2 maden, yeni hava üssü, kalan madenler, 90. dakikadan sonra fabrikası olmayan
   * üsse bağlı fabrika. Genişleme: botlar tek üsle kalıyor, üssü yıkılınca parası yoksa hemen eleniyor, baskın
   * yolları uzun kalıyordu.
   */
  private nextInvest(world: World): Invest | null {
    const own = world.structures.filter((s) => s.team === this.team && !s.destroyed);
    const mines = own.filter((s) => isMine(s.kind));
    const bases = own.filter((s) => s.kind === 'airbase');
    // Ağır hasarlı maden önce onarılır (onarım parası yeni madene gitmesin), sonra yenisi
    const mineHurt = mines.some((m) => m.hp < m.maxHp * 0.6);
    const mineOk = mines.length < this.minesWanted(world, bases.length) && !mines.some((m) => m.build < 1) && !mineHurt;
    // İlk üçü sıradan ocak (ucuz ve çabuk), sonrakiler derin maden: her yeni ocak %30 pahalandığı için az sayıda verimli ocak daha iyi
    const deep = mines.length >= DEEP_AFTER && world.teams[this.team].research.has(STRUCTURE_DEFS.deepmine.requires);
    const pit = deep ? 'deepmine' : 'mine';
    const mine: Invest = { kind: pit, cost: world.structureCost(this.team, pit) };
    // İlk 3 maden üsten önce (2026-11-13; 4 botları fazla güçlendirdi): üs birikimi beklerken madenler 240 dakika 2'de kalıyordu; bir maden kendini
    // birkaç dakikada öder. Üs yeri art arda bulunamazsa sıra bir süre madene ve fabrikaya geçer
    if (mineOk && mines.length < 3) return mine;
    const baseOk = world.time >= this.baseBlockedUntil;
    if (baseOk && bases.length < this.basesWanted(world) && !bases.some((b) => b.build < 1)) {
      return { kind: 'airbase', cost: world.structureCost(this.team, 'airbase') };
    }
    // Derinleştirme yeni ocaktan ucuz ve çabuk döner; biri bitmeden ötekine geçilmez
    if (deep && !mineHurt && !mines.some((m) => m.deepen)) {
      const old = mines.find((m) => m.kind === 'mine' && m.active && !('reason' in world.deepenPlace(m)));
      if (old) return { kind: 'deepen', cost: world.deepenCost(this.team), mine: old };
    }
    if (mineOk) return mine;
    if (world.time >= 5400 && !own.some((s) => s.kind === 'factory' && s.build < 1)) {
      const bare = world.airbasesOf(this.team).find((b) => b.s.active && !own.some((s) => s.kind === 'factory' && s.attachedTo === b.s.id));
      if (bare) return { kind: 'factory', cost: world.structureCost(this.team, 'factory'), base: bare };
    }
    return null;
  }

  /**
   * İtfaiye (2026-11-13): kasaba 6 eve ulaşınca bir merkez, 12 ve 20 evde yükseltme. Yatırım sırasının dışında (orada
   * ikinci hava üssünü bekleyip hiç kurulmuyordu, 3×240 dk ölçümü): askerî fona dokunmadan, kasada FIRE_SPARE fazlası
   * varsa. Kadrosu boşta olmalı (ensureHousing kadroyu da sayar).
   */
  private upgradeFire(world: World): void {
    if (!world.roadRules || !world.personnelEnabled) return;
    const own = world.structures.filter((s) => s.team === this.team && !s.destroyed);
    const homes = own.filter((s) => (s.def.population ?? 0) > 0).length;
    const free = world.teams[this.team].money - this.forceFund;
    const st = own.find((s) => s.kind === 'firestation');
    if (!st) {
      const cost = world.structureCost(this.team, 'firestation');
      if (homes < FIRE_HOMES[1] || free < cost + FIRE_SPARE || world.crewFree(this.team) < FIRE_STAFF[1] + 2) return;
      let lot = world.findLot(this.team, 'firestation');
      if (!lot && world.growRoads(this.team)) lot = world.findLot(this.team, 'firestation');
      if (lot) world.placeStructure(this.team, 'firestation', lot.x, lot.z, lot.heading);
      return;
    }
    const f = st.fire;
    if (!f || !st.active || f.level >= 3 || f.job) return;
    this.linkToRoads(world, st, free);
    if (homes < FIRE_HOMES[f.level + 1] || world.fireUpgradeBlock(st)) return;
    if (free < FIRE_UPGRADE_COST[f.level + 1] + FIRE_SPARE) return;
    world.startFireUpgrade(st);
  }

  /**
   * Dükkânlar (2026-12-17): kasaba büyüdükçe 10 evde bir bakkal, 24 evde bir mağaza. İtfaiye gibi yatırım sırasının dışında, kasada
   * FIRE_SPARE fazlası varken; yolların ilk boş arsasına, çevresinde yeterince ev varsa. Yer uymazsa 10 dakika sonra yeniden bakılır.
   */
  private buildShops(world: World): void {
    if (!world.roadRules || !world.economyEnabled || world.time < this.shopRetry) return;
    const own = world.structures.filter((s) => s.team === this.team && !s.destroyed);
    const homes = own.filter((s) => s.active && (s.def.population ?? 0) > 0).length;
    const free = world.teams[this.team].money - this.forceFund;
    for (const b of BOT_SHOPS) {
      if (own.filter((s) => s.kind === b.kind).length >= Math.min(b.max, Math.floor(homes / b.homes))) continue;
      if (free < world.structureCost(this.team, b.kind) + FIRE_SPARE) return;
      const lot = world.findLot(this.team, b.kind);
      if (lot && world.shopTrade(this.team, b.kind, lot.x, lot.z).bonus >= BOT_SHOP_MIN && world.placeStructure(this.team, b.kind, lot.x, lot.z, lot.heading)) return;
      this.shopRetry = world.time + 600;
      return;
    }
  }

  /**
   * İtfaiyenin alanındaki maden, batarya ve radar yola bağlı değilse en yakın yoldan yapının kenarına kısa bir yol (en
   * çok ROAD_MAX) çek: itfaiye ancak yola bağlı yapıyı onarır, bedeli elle onarımın yarısı. Yapı başına 10 dakikada bir
   * deneme.
   */
  private linkToRoads(world: World, st: Structure, free: number): void {
    const f = st.fire;
    if (!f || free < FIRE_SPARE * 2) return;
    for (const s of world.structures) {
      if (s.team !== this.team || s.destroyed || (!isMine(s.kind) && s.kind !== 'aa' && s.kind !== 'radar')) continue;
      if (dm.hypot2(s.pos.x - st.pos.x, s.pos.z - st.pos.z) > f.radius || roadLinked(world, s)) continue;
      if ((this.linkTried.get(s.id) ?? -1e9) > world.time - 600) continue;
      this.linkTried.set(s.id, world.time);
      const hit = nearestRoad(world.roads, this.team, s.pos.x, s.pos.z, ROAD_MAX + dm.hypot2(s.def.halfW, s.def.halfL));
      if (!hit) continue;
      // Yapının yola bakan kenarı: taban dikdörtgeninin o yöndeki sınırı + 8 m
      let ux = hit.x - s.pos.x;
      let uz = hit.z - s.pos.z;
      const d = dm.hypot2(ux, uz) || 1;
      ux /= d;
      uz /= d;
      const a = Math.abs(ux * dm.cos(s.heading) + uz * dm.sin(s.heading));
      const b = Math.abs(ux * dm.sin(s.heading) - uz * dm.cos(s.heading));
      const edge = Math.min(a > 1e-3 ? s.def.halfW / a : Infinity, b > 1e-3 ? s.def.halfL / b : Infinity);
      const ex = s.pos.x + ux * (edge + 8);
      const ez = s.pos.z + uz * (edge + 8);
      const len = dm.hypot2(ex - hit.x, ez - hit.z);
      if (len < ROAD_MIN || len > ROAD_MAX) continue;
      if (world.placeRoad(this.team, hit.x, hit.z, ex, ez)) return;
    }
  }

  /** Hasarı %10'u geçen yapıları onar (onarım yavaş ve vurulunca bekler; bedeli adım adım ödenir). */
  private autoRepair(world: World, basesOnly = false): void {
    for (const s of world.structures) {
      if (s.team === this.team && !s.repairing && s.active && s.hp < s.maxHp * 0.9 && (!basesOnly || s.kind === 'airbase')) world.setRepair(s, true);
    }
  }

  /**
   * Asgari filo (zamanla büyür): avcı ve saldırı uçağı. Sandbox davranışı: barışçıl uçak istemez (parası bataryaya ve kasabaya),
   * savunmacı saldırı uçağı yerine daha çok avcı, saldırgan daha çok ve daha erken saldırı uçağı ister (ilk baskına giden
   * kol 100 km'lik gidiş-dönüşte ~45 dk yoktur: başlangıcın iki pike uçağıyla ilk saatte tek baskın oluyordu).
   */
  private minFleet(world: World): { fighters: number; strikers: number } {
    const t = world.time;
    const b = this.opts.behavior;
    if (b === 'peaceful') return { fighters: 0, strikers: 0 };
    if (b === 'defensive') return { fighters: Math.min(14, 8 + Math.floor(t / 900)), strikers: 0 };
    if (b === 'aggressive') return { fighters: Math.min(12, 6 + Math.floor(t / 1200)), strikers: Math.min(16, 4 + Math.floor(t / 400)) };
    // Saldırı uçağı 10 → 14 (2026-11-25): büyük akınlar için
    return { fighters: Math.min(12, 6 + Math.floor(t / 1200)), strikers: Math.min(14, 2 + Math.floor(t / 600)) };
  }

  /** Hangarlardaki ve fabrika kuyruklarındaki uçaklar. */
  private fleet(world: World): Fleet {
    let fighters = 0;
    let strikers = 0;
    let bombers = 0;
    let room = 0;
    const count = (specId: string) => {
      if (SPECS[specId].role === 'fighter') fighters++;
      else strikers++;
      if (SPECS[specId].role === 'bomber') bombers++;
    };
    for (const b of world.airbasesOf(this.team)) {
      if (b.s.active) room += b.freeSlots;
      for (const af of b.inventory) count(af.specId);
    }
    for (const s of world.structures) {
      if (s.team !== this.team || !s.factory || s.destroyed) continue;
      for (const q of s.factory.queue) count(q.specId);
      room -= s.factory.queue.length;
    }
    return { fighters, strikers, bombers, room };
  }

  /** İstenen ve var olan (inşaattakiler dahil) uçaksavar bataryası ve radar sayısı (zamanla artar). */
  private defenses(world: World): { aa: number; aaWant: number; radar: number; radarWant: number } {
    const t = world.time;
    let aa = 0;
    let radar = 0;
    for (const s of world.structures) {
      // Yeni yıkılan sayıma girer: yerine yenisi istenmez, askerî fon da onun parasını tutmaz
      if (s.team !== this.team || longGone(world, s)) continue;
      if (s.kind === 'aa') aa++;
      else if (s.kind === 'radar') radar++;
    }
    // Radar ancak araştırılmışsa istenir (yoksa askeri fon onun parasını tutup her şeyi bekletiyordu); her yeni üsse iki
    // batarya daha
    const radarOk = world.teams[this.team].research.has(STRUCTURE_DEFS.radar.requires);
    // Sandbox: barışçıl ve savunmacı bot iki batarya fazla ister (uçak yerine savunma)
    const calm = this.opts.behavior === 'peaceful' || this.opts.behavior === 'defensive';
    const extra = 2 * Math.max(0, world.airbasesOf(this.team).filter((b) => b.s.active).length - 1) + (calm && t >= 360 ? 2 : 0);
    return { aa, aaWant: (t < 360 ? 0 : t < 1200 ? 1 : t < 2400 ? 2 : t < 4800 ? 3 : 4) + extra, radar, radarWant: t > 1500 && radarOk ? 1 : 0 };
  }

  /**
   * Askeri fonun sıradaki alımı, önem sırasıyla: dört avcı, ilk uçaksavar bataryası, iki saldırı uçağı, radar, kalan
   * bataryalar, kalan saldırı uçakları ve avcılar. Avcı eksiği hep önce gelince bazı botlar hiç pike uçağı üretmiyordu;
   * bataryalar ve radar araştırmanın arkasında kalınca 2 saatte tek batarya kuruluyor, radar hiç kurulmuyordu.
   */
  private nextNeed(world: World, fleet: Fleet): Need | null {
    const min = this.minFleet(world);
    const d = this.defenses(world);
    const plane = (role: Role): Need | null => {
      if (fleet.room <= 0) return null;
      const id = this.pickProduct(world, role);
      return id ? { kind: 'aircraft', specId: id, price: aircraftPrice(SPECS[id]) } : null;
    };
    // Ağır bombardıman: asgari filonun bir payı (büyük akınların omurgası); açılmamışsa atlanır. Saldırmayan bot (sandbox) almaz
    const heavy = (): Need | null => {
      if (!this.attacks || fleet.room <= 0 || fleet.bombers >= bomberWant(world.time)) return null;
      const rs = world.teams[this.team].research;
      // Ülkeli botta önce asgari avcı: Alman (He 111) ve Japon (Ki-21) botu ağır bombardımanla başlıyor; 30. dakikadan sonra
      // avcı eksiğini kapatmadan ona para biriktiriyor, Japon filosu 6–8 uçakta kalıyordu (ülkesiz bot bombardımanı geç açar)
      if (rs.nation && fleet.fighters < min.fighters) return null;
      const sp = bestUnlocked(rs, 'bomber', 1)[0];
      return sp ? { kind: 'aircraft', specId: sp.id, price: aircraftPrice(sp) } : null;
    };
    const site = (kind: 'aa' | 'radar'): Need => ({ kind, price: world.structureCost(this.team, kind) });
    // Yakın zamanda bombardıman akını yedi: bombardıman uçağından önce avcı (filo büyümez, bileşim değişir)
    const raided = world.time - memoryOf(world, this.team).lastBomberRaid < RAID_ALERT_TIME;
    return (
      (fleet.fighters < Math.min(4, min.fighters) ? plane('fighter') : null) ??
      (raided && fleet.fighters < min.fighters ? plane('fighter') : null) ??
      (d.aa < Math.min(1, d.aaWant) ? site('aa') : null) ??
      (fleet.strikers < Math.min(2, min.strikers) ? plane('bomber') : null) ??
      (d.radar < d.radarWant ? site('radar') : null) ??
      (d.aa < d.aaWant ? site('aa') : null) ??
      // Saldırı uçağı açığı, bombardıman payı dolana kadar ağır bombardımanla kapanır (eskiden kayıplar yüzünden açık hep
      // sürüyor, hep ucuz pike uçağı alınıyordu: 240 dakikada takım başına 0–1 bombardıman)
      (fleet.strikers < min.strikers ? heavy() ?? plane('bomber') : null) ??
      heavy() ??
      (fleet.fighters < min.fighters ? plane('fighter') : null)
    );
  }

  /** Açık olan en iyi topa çevrilmeyi bekleyen batarya var mı. */
  private gunsPending(world: World, r: Research): boolean {
    return world.structures.some((s) => s.team === this.team && s.active && !!s.aa && s.aa.uniformGun !== this.botGun(world, s, r));
  }

  /** Bu botun savunma sırası ve batarya grubu (ilk kullanımda ana üssün yerinden kurulur). */
  private defOrder: string[] | null = null;
  private gunFlip = 0;

  private nextDefense(world: World, r: Research): string | undefined {
    this.ensureDoctrine(world);
    return this.defOrder!.find((id) => TECH_BY_ID[id] && r.available(TECH_BY_ID[id]));
  }

  private ensureDoctrine(world: World): void {
    if (this.defOrder) return;
    const home = world.structures.find((s) => s.team === this.team && s.kind === 'airbase');
    const seed = (home ? (Math.round(home.pos.x) * 73856093) ^ (Math.round(home.pos.z) * 19349663) ^ (this.team * 83492791) : this.team * 2654435761) >>> 0;
    this.defOrder = defenseOrder(seed, world.teams[this.team].nation);
    this.gunFlip = mulberry32(seed ^ 0x5bd1e995)() < 0.5 ? 0 : 1;
  }

  /**
   * Bataryanın istediği top. Sınıf, bataryanın takımın kendi bataryaları arasındaki sırasından: her üçünden biri hafif, orta, ağır; üçlüler
   * A ve B grubu arasında değişir, botun hangi grupla başlayacağı rastgele. Eskiden yapının genel kimliğinden (kimlik % 6) seçiliyordu: kimlikler
   * bütün takımlarda ortak olduğu için kimi botun hiçbir bataryası ağır sınıfa düşmüyor, 8,8 cm'i araştırsa da takmıyordu (12 botun 4'ü).
   */
  private botGun(world: World, s: Structure, r: Research): AAWeaponId {
    this.ensureDoctrine(world);
    let rank = 0;
    for (const o of world.structures) if (o.team === this.team && o.aa && !o.destroyed && o.id < s.id) rank++;
    return classGun((rank % 3) + 3 * ((Math.floor(rank / 3) + this.gunFlip) % 2), r);
  }

  /** Yedek (araştırma ve yükseltmelerin dokunmadığı para): maden fonu + filo fonu. */
  private budget(world: World, income: number, fleet: Fleet): number {
    if (!world.economyEnabled) return 0;
    const tm = world.teams[this.team];
    const inv = this.invest;
    const oneBase = world.airbasesOf(this.team).length < 2;
    // Tehdit (2026-11-13): yakın zamanda bombalanan ya da yapısı vurulan bot savunmaya daha çok, uzun süredir sakin olan
    // yatırıma (maden, üs) daha çok ayırır; kalan para araştırmaya gider
    const threat = this.threat(world);
    const investK = threat === 'calm' ? 1.3 : 1;
    const defenseK = threat === 'hot' ? 1.6 : threat === 'calm' ? 0.6 : 1;
    this.investFund = inv ? Math.min(this.investFund + income * (oneBase ? INVEST_SHARE_ONE_BASE : INVEST_SHARE) * investK, inv.cost) : 0;
    const need = this.need;
    // Filo yarının altına indiyse acil: sıradaki uçağın bütün parası hemen ayrılır (10 uçak kaybeden bot filo fonuyla
    // saatlerce 2 uçakla kalıyordu)
    const critical = need?.kind === 'aircraft' && fleet.fighters + fleet.strikers < (this.minFleet(world).fighters + this.minFleet(world).strikers) / 2;
    this.forceFund = !need ? 0 : critical ? need.price : Math.min(this.forceFund + income * FORCE_SHARE, need.price);
    // Kasada olmayan para ayrılamaz (önce filo)
    this.forceFund = Math.min(this.forceFund, tm.money);
    // Savunma fonu filodan sonra, yatırımdan önce
    this.defenseFund = Math.max(0, Math.min(this.defenseFund + income * (oneBase ? DEFENSE_SHARE_ONE_BASE : DEFENSE_SHARE) * defenseK, DEFENSE_MAX, tm.money - this.forceFund));
    this.investFund = Math.max(0, Math.min(this.investFund, tm.money - this.forceFund - this.defenseFund));
    return this.investFund + this.forceFund + this.defenseFund;
  }

  /**
   * Tehdit düzeyi: son 30 dakikada bombardıman akını yedi ya da bir yapısı vuruldu (hot); son 60 dakikada hiçbiri
   * olmadı (calm); arası normal.
   */
  private threat(world: World): 'hot' | 'normal' | 'calm' {
    let last = memoryOf(world, this.team).lastBomberRaid;
    for (const s of world.structures) if (s.team === this.team && Number.isFinite(s.lastHit) && s.lastHit > last) last = s.lastHit;
    const ago = world.time - last;
    return ago < 1800 ? 'hot' : ago > 3600 ? 'calm' : 'normal';
  }

  /** Araştırma para bekliyor mu (yükseltmeler, ek bataryalar ve fazla uçak önce onu bekler). */
  private researchWaiting(world: World): boolean {
    const r = world.teams[this.team].research;
    return world.economyEnabled && (!!r.waiting.tech || !!r.waiting.vehicle);
  }

  private upgradeDefenses(world: World): void {
    // Araştırma önce: boştaki para bataryalara ve üs tesislerine gidiyor, uçak araştırmasına hiç birikmiyordu. Savunma fonu ayrıdır,
    // araştırma beklerken de yalnız kendi parasıyla top alabilir
    const waiting = this.researchWaiting(world);
    const research = world.teams[this.team].research;
    const nextDef = this.nextDefense(world, research);
    // Açık bir topa çevrilmeyi bekleyen batarya ya da sıradaki top araştırması varsa fon ona birikir: 8,8 cm araştırıldıktan sonra para seviye
    // ve aletlere gidiyor, iki topun ~5.700 kr'si hiç birikmiyordu
    const saveForGun = (!!nextDef && AA_WEAPON_ORDER.some((id) => AA_WEAPONS[id].requires === nextDef)) || this.gunsPending(world, research);
    for (const s of world.structures) {
      if (s.team !== this.team || !s.active) continue;
      if (!waiting && s.airbase && !s.airbase.job) {
        for (const k of ['revetments', 'workshop', 'hangars'] as const) {
          if (!s.airbase.upgrades.has(k) && this.spare(world) >= BASE_UPGRADE_COST[k] && world.startBaseUpgrade(s.airbase, k)) break;
        }
      }
      if (!s.aa || s.aa.job) continue;
      const free = waiting ? 0 : Math.max(0, this.spare(world));
      // Sıradaki araştırma yeni bir topsa fon ona birikir: açık topa çevirmek dışında harcanmaz
      const saving = saveForGun;
      const opts = s.aa.options(research).filter((o) => o.enabled && o.cost <= free + (saving && !o.key.startsWith('all:') ? 0 : this.defenseFund));
      // Tek tip batarya: her batarya kimliğine göre bir sınıfa bakar, açık olan en iyi topa çevrilir; parası yoksa bekler, karıştırmaz
      const want = this.botGun(world, s, research);
      // Önce top: 12,7 mm'lik bataryanın seviyesi ya da telemetresi yüksek uçağa bir şey yapmaz
      const pick =
        opts.find((o) => o.key === `all:${want}`) ??
        opts.find((o) => o.key === 'lvl') ??
        opts.find((o) => o.key.startsWith('sen:')) ??
        (s.aa.uniformGun === want ? opts.find((o) => o.key === `add:${want}`) : undefined);
      if (pick && world.startAAJob(s, pick.key)) this.defenseFund = Math.max(0, this.defenseFund - Math.max(0, pick.cost - free));
    }
  }

  /** İstenen maden sayısı (zamanla artar; her yeni üs bölgeyi genişletir, iki maden daha). */
  private minesWanted(world: World, bases: number): number {
    return Math.min(6 + 2 * Math.max(0, bases - 1), 2 + Math.floor(world.time / 1200));
  }

  /** Yedeğin üstündeki harcanabilir para (para kuralları kapalıysa sınırsız). */
  private spare(world: World): number {
    if (!world.economyEnabled) return Infinity;
    const t = world.teams[this.team];
    return t.money - t.reserve;
  }

  /** Yatırım: maden ocağı, yeni hava üssü ya da üsse bağlı fabrika (fon dolunca ya da kasa bolsa). */
  private ensureInvest(world: World): void {
    const inv = this.invest;
    if (!inv) return;
    // Üs fon dolar dolmaz kurulur (27.000 kr'nin üstüne 6.000 kr daha beklenince ikinci üs 3 saati buluyordu)
    const money = world.teams[this.team].money - this.forceFund;
    if (money < inv.cost || (this.investFund < inv.cost && money - inv.cost < (inv.kind === 'airbase' ? 0 : INVEST_SPARE))) return;
    const bases = world.airbasesOf(this.team).filter((b) => b.s.active);
    const main = bases[0];
    if (!main) return;
    let placed = false;
    if (inv.kind === 'mine' || inv.kind === 'deepmine') {
      // Damar verimi görünmez: yapay zekâ da rastgele yer dener, ama düşmana bakan yöne değil (madenler arkada kalsın)
      const base = bases[Math.floor(rnd() * bases.length)];
      const a = this.awayAngle(world, base) + (rnd() - 0.5) * 2 * 1.9;
      const r = 4000 + rnd() * 14000;
      const spot = world.findSpot(this.team, inv.kind, base.s.pos.x + dm.cos(a) * r, base.s.pos.z + dm.sin(a) * r, 0, 2400, this.homeSeed++);
      placed = !!spot && !!world.placeStructure(this.team, inv.kind, spot.x, spot.z, 0);
    } else if (inv.kind === 'deepen') placed = world.startDeepen(inv.mine);
    else if (inv.kind === 'factory') placed = !!world.placeBaseFactory(inv.base);
    else {
      // Yeni üs hedef ülkeye doğru, ana üssün 20–35 km ötesine: baskın yolu kısalır, tek üse bağlı kalınmaz
      const foe = this.pickFoe(world);
      const fs = foe !== null ? world.structures.find((s) => s.team === foe && s.kind === 'airbase' && !s.destroyed) : undefined;
      const dir = fs ? dm.atan2(fs.pos.z - main.s.pos.z, fs.pos.x - main.s.pos.x) : null;
      placed = this.placeAirbase(world, [main.s], dir, 20000, 35000);
      // Üç denemede yer yoksa 30 dakika üs aranmaz (fon madene ve fabrikaya akar)
      if (placed) this.baseFails = 0;
      else if (++this.baseFails >= 3) {
        this.baseFails = 0;
        this.baseBlockedUntil = world.time + 1800;
      }
    }
    if (placed) this.investFund = Math.max(0, this.investFund - inv.cost);
  }

  /**
   * Uçakları üsler arasında dengele: en kalabalık üsten en boşuna, en çok hazır bekleyen tipten intikal kolu (yeni üs
   * boş kalmasın; ön üsten kalkan baskınların yolu kısa).
   */
  private rebalance(world: World): void {
    const bases = world.airbasesOf(this.team).filter((b) => b.usable);
    if (bases.length < 2) return;
    bases.sort((a, b) => b.inventory.length - a.inventory.length);
    const src = bases[0];
    const dst = bases[bases.length - 1];
    const gap = src.inventory.length - dst.inventory.length;
    if (gap < 4 || dst.freeSlots < 2) return;
    const ready = new Map<string, number>();
    for (const af of src.inventory) if (af.status === 'ready') ready.set(af.specId, (ready.get(af.specId) ?? 0) + 1);
    const pick = [...ready].filter(([, n]) => n >= 2).sort((a, b) => b[1] - a[1])[0];
    if (!pick) return;
    const spec = SPECS[pick[0]];
    const plan = defaultPlan('ferry', spec);
    plan.targetBaseId = dst.s.id;
    plan.altitude = dst.s.pos.y + Math.min(spec.cruiseAlt, 4000);
    const n = Math.min(pick[1], Math.floor(gap / 2), dst.freeSlots, 4);
    if (n >= 2 && world.launch(src, pick[0], n, plan).length) {
      world.log(L(`${world.teams[this.team].name} komuta: ${n} × ${spec.abbr} ${dst.s.name} üssüne intikal ediyor`, `${world.teams[this.team].name} command: ${n} × ${spec.abbr} transferring to ${dst.s.name}`), this.team, 'ops');
    }
  }

  /** Düşmandan uzağa bakan yön (en yakın düşman üssünün tersi; düşman yoksa rastgele). */
  private awayAngle(world: World, base: Airbase): number {
    let best: Structure | null = null;
    let bestD = Infinity;
    for (const s of world.structures) {
      if (s.team === this.team || s.kind !== 'airbase' || s.destroyed || world.teams[s.team]?.eliminated) continue;
      const d = dm.hypot2(s.pos.x - base.s.pos.x, s.pos.z - base.s.pos.z);
      if (d < bestD) {
        bestD = d;
        best = s;
      }
    }
    return best ? dm.atan2(base.s.pos.z - best.pos.z, base.s.pos.x - best.pos.x) : rnd() * Math.PI * 2;
  }

  /** Uçaksavar ve radar askeri fondan (araştırma beklemiyorsa boştaki paradan da) kurulur. */
  private ensureDefenses(world: World): void {
    const need = this.need;
    if (!need || need.kind === 'aircraft') return;
    const tm = world.teams[this.team];
    const budget = !world.economyEnabled ? Infinity : this.researchWaiting(world) ? this.forceFund : tm.money - this.investFund;
    if (need.price > budget) return;
    const base = world.airbasesOf(this.team)[0];
    if (!base) return;
    // Yıkıntıdan uzağa (dar adada başka yer yoksa yanına ya da üstüne: altında kalan yıkıntı kalkar)
    const ruins = world.structures.filter((s) => s.team === this.team && s.destroyed && (s.kind === 'aa' || s.kind === 'radar'));
    const avoid = (x: number, z: number) => ruins.some((s) => dm.hypot2(s.pos.x - x, s.pos.z - z) < RUIN_GAP);
    let spot: { x: number; z: number } | null;
    if (need.kind === 'aa') spot = this.aaSpot(world, world.airbasesOf(this.team).filter((b) => b.s.active), avoid);
    else {
      // Radar üssün arkasına, 3–7 km
      const a = this.awayAngle(world, base);
      spot = world.findSpot(this.team, 'radar', base.s.pos.x + dm.cos(a) * 4500, base.s.pos.z + dm.sin(a) * 4500, 0, 3000, this.homeSeed++, 0, false, false, avoid);
    }
    if (spot && world.placeStructure(this.team, need.kind, spot.x, spot.z, 0)) {
      this.forceFund = Math.max(0, this.forceFund - need.price);
      this.need = null;
    }
  }

  /**
   * Yerini yenisi alan yıkıntı kalkar: çevresinde sağlam batarya olan eski batarya, sağlam radar varken eski radar. Onu hedef alan kol
   * görevdeyken bekler (bomba koşusu ve görevin sonucu hedefin kendisine bakar).
   */
  private clearRuins(world: World): void {
    const own = world.structures.filter((s) => s.team === this.team && (s.kind === 'aa' || s.kind === 'radar'));
    for (const r of own) {
      if (!longGone(world, r)) continue;
      if (!own.some((s) => s.kind === r.kind && !s.destroyed && (s.kind === 'radar' || dm.hypot2(s.pos.x - r.pos.x, s.pos.z - r.pos.z) < GUARD_R))) continue;
      if (!world.flights.some((f) => f.plan.targetStructureId === r.id)) world.demolishStructure(r);
    }
  }

  /**
   * Batarya yeri: korunacak noktalar önem sırasıyla her üssün pistinin açık yanı (tel örgünün dışı; 20 mm buradan bütün
   * pisti kapsar) ve hangar/fabrika yanı, en verimli madenler, radar ve pistlerin uçları; henüz bir bataryanın 1,5 km
   * yakınında olmayan ilk noktanın dibi. Eskiden ilk batarya üssün merkezinden 2,1 km uzağa (evlerin yanına)
   * kuruluyor, pisti korumuyordu.
   */
  private aaSpot(world: World, bases: Airbase[], avoid: (x: number, z: number) => boolean): { x: number; z: number } | null {
    const own = world.structures.filter((s) => s.team === this.team && !s.destroyed);
    const aa = world.structures.filter((s) => s.team === this.team && s.kind === 'aa' && !longGone(world, s));
    const mines = own.filter((s) => isMine(s.kind) && s.build >= 1).sort((a, b) => world.mineOutput(b) - world.mineOutput(a));
    const want = [
      ...bases.flatMap((b) => [b.runwayPoint(500, -450), b.runwayPoint(-900, 850)]),
      ...mines.slice(0, 2).map((s) => s.pos),
      ...own.filter((s) => s.kind === 'radar').map((s) => s.pos),
      ...bases.flatMap((b) => [b.runwayPoint(-1300, -450), b.runwayPoint(1300, 850)]),
      ...mines.slice(2).map((s) => s.pos),
    ];
    for (const p of want) {
      if (aa.some((a) => dm.hypot2(a.pos.x - p.x, a.pos.z - p.z) < GUARD_R)) continue;
      const spot = world.findSpot(this.team, 'aa', p.x, p.z, 0, 700, this.homeSeed++, 0, false, false, avoid);
      if (spot) return spot;
    }
    return null;
  }

  /** Personel kuralları açıkken uçakların mürettebatına yetecek kadar konut kur. */
  private ensureHousing(world: World): void {
    if (!world.personnelEnabled || world.time < this.housingRetry) return;
    const p = world.teams[this.team].personnel;
    // Yıkıntılar 5 dk sonra kaldırılır: yeni ev yıkıntının üstüne kurulmasın (2026-12-01, oyuncu bildirimi: yeniden kurulan bina
    // yıkıntının içinde kalıyor, tıklanamıyordu)
    let cleared = 0;
    for (const s of [...world.structures]) {
      if (cleared >= 3) break;
      if (s.team !== this.team || !s.destroyed || s.def.category !== 'city' || KEEP_KINDS.has(s.kind) || world.time - s.lastHit < 300) continue;
      if (world.demolishStructure(s)) cleared++;
    }
    this.peakHousing = Math.max(this.peakHousing, p.capacity);
    // Uçuş mürettebatı + her uçağın bakımcısı (fabrika bandındakiler dahil) + itfaiye kadrosu
    let need = p.staff;
    for (const b of world.airbasesOf(this.team)) for (const af of b.inventory) need += SPECS[af.specId].crew + (af.noMaint ? 0 : MAINT_CREW);
    for (const s of world.structures) {
      if (s.team === this.team && s.factory) for (const q of s.factory.queue) need += SPECS[q.specId].crew + (q.noMaint ? 0 : MAINT_CREW);
    }
    const pending = world.structures
      .filter((s) => s.team === this.team && s.build < 1 && !s.destroyed && s.def.category === 'city')
      .reduce((a, s) => a + (s.def.population ?? 0), 0);
    // Şehir yıkılınca filo küçülmüş olsa da en büyük boyutuna kadar yeniden kurulur (2026-12-01, oyuncu bildirimi: "şehri
    // yıkınca bot yalnız yollarını kuruyor"); eskiden yalnız mürettebat ihtiyacı kadar ev vardı
    const target = Math.min(Math.max(need + 4, this.peakHousing), 180);
    if (p.capacity + pending >= target) return;
    const base = world.airbasesOf(this.team)[0];
    if (!base) return;
    // Ev boyu karışık (kasaba tek tip görünmesin); büyük açıkta apartman
    let kind: 'apartment' | 'house' | 'midhouse' | 'smallhouse' = target - p.capacity - pending >= 16 ? 'apartment' : (['house', 'midhouse', 'house', 'smallhouse'] as const)[this.homeSeed % 4];
    // Para yetmiyorsa beklenir: eskiden arsa bulunamadı sanılıp sokak açılıyor, yıkılan şehri kurmak isteyen bot bütün parasını
    // yola harcıyordu (2026-12-01, oyuncu bildirimi; tools/sim/bot_sehir: 40 dk'da 67 yol, 0 ev). Apartmana yetmezse ev.
    if (kind === 'apartment' && !world.canAfford(this.team, world.structureCost(this.team, kind))) kind = 'house';
    if (!world.canAfford(this.team, world.structureCost(this.team, kind))) return;
    if (!world.roadRules) {
      const spot = world.findSpot(this.team, kind, base.s.pos.x, base.s.pos.z, 2300, 6500, this.homeSeed++);
      if (spot) world.placeStructure(this.team, kind, spot.x, spot.z, 0);
      return;
    }
    // Yol kuralı: evler kasabanın yollarına dizilir. Yol yoksa (belediye hiç kurulamadı ya da eski kayıt) önce belediye;
    // arsa kalmadıysa kasaba bir sokak büyür. Üst üste olmuyorsa son çare yolsuz ev (personelsiz kalmasın)
    if (!world.roads.some((r) => r.team === this.team)) {
      for (let k = 0; k < 4; k++) {
        const h = (((this.homeSeed + k) % 8) * Math.PI) / 4;
        const spot = world.findSpot(this.team, 'townhall', base.s.pos.x, base.s.pos.z, 2300, 6500, this.homeSeed + k, h);
        if (spot && world.placeStructure(this.team, 'townhall', spot.x, spot.z, h)) break;
      }
      this.homeSeed++;
      if (!world.roads.some((r) => r.team === this.team) && ++this.noLot <= 3) return;
    }
    let lot = world.findLot(this.team, kind);
    if (!lot && world.growRoads(this.team)) lot = world.findLot(this.team, kind);
    if (lot && world.placeStructure(this.team, kind, lot.x, lot.z, lot.heading)) {
      this.noLot = 0;
      this.homeSeed++;
      return;
    }
    if (++this.noLot <= 3) return;
    const spot = world.findSpot(this.team, kind, base.s.pos.x, base.s.pos.z, 2300, 6500, this.homeSeed++, 0, false, true);
    if (spot && world.placeStructure(this.team, kind, spot.x, spot.z, 0, null, true)) return;
    // Yer yok: 2 dakika ev aranmaz (2026-11-13: her turda yeniden aranıp başarısız olunca 240. dakikada simülasyonun
    // %70'ini yiyordu); sonra yoldan yeniden denenir
    this.noLot = 0;
    this.housingRetry = world.time + 120;
  }

  /** Bu rolde üretilecek tip (avcı dışında pike, taarruz ya da bombardıman uçağı). */
  private pickProduct(world: World, role: Role): string | null {
    const tm = world.teams[this.team];
    const seed = Math.floor(world.time / 600) * 7 + this.team;
    if (role === 'fighter') {
      const l = bestUnlocked(tm.research, 'fighter');
      return l.length ? l[seed % 3 === 2 ? l.length - 1 : 0].id : null;
    }
    // Ağır bombardıman ancak kasa bolsa: He 111 bir Ju 87'nin 2,5 katı, asgari filo onu beklerken araştırma duruyordu
    // Uçaklar ×1,4 (2026-11-11): eşik 30.000 → 42.000
    const rich = !world.economyEnabled || tm.money > 42000;
    const l = [...bestUnlocked(tm.research, 'diveBomber', 1), ...bestUnlocked(tm.research, 'attacker', 1), ...(rich ? bestUnlocked(tm.research, 'bomber', 1) : [])];
    if (!l.length) l.push(...bestUnlocked(tm.research, 'bomber', 1));
    return l.length ? l[seed % l.length].id : null;
  }

  private produce(world: World, fleet: Fleet): void {
    const tm = world.teams[this.team];
    // Barışçıl bot (sandbox) uçak üretmez: uçakları hiç kalkmaz
    if (this.opts.behavior === 'peaceful') return;
    let { fighters, strikers, bombers, room } = fleet;
    for (const s of world.structures) {
      if (room <= 0) break;
      if (s.team !== this.team || !s.factory || !s.active || s.factory.queue.length >= 2) continue;
      const need = this.need?.kind === 'aircraft' ? this.need : null;
      // Fazla parayla üretimde saldırı uçaklarının en az %40'ı bombardıman olsun (büyük akınlar)
      const heavy = bestUnlocked(tm.research, 'bomber', 1)[0];
      // Avcı payı (2026-11-25): saldırı uçağının 1,5 katı + 4 → eşit + 4 (büyük akınlar için saldırı uçağı birikebilsin). Sandbox:
      // savunmacı yalnız avcı, saldırgan saldırı uçağına daha çok pay ayırır (+1)
      const role: Role = !this.attacks ? 'fighter' : fighters < strikers + (this.opts.behavior === 'aggressive' ? 1 : 4) ? 'fighter' : 'bomber';
      const id = need ? need.specId : role === 'bomber' && heavy && bombers < strikers * 0.4 ? heavy.id : this.pickProduct(world, role);
      if (!id) continue;
      // Araştırma para bekliyorsa asgari filo yalnız askeri fondan alır; fazla uçak ancak askeri ihtiyaç yoksa ve araştırma
      // beklemiyorsa (kayıplar yüzünden filo hep eksik kalıyor, üretim boştaki bütün parayı yiyip araştırmayı durduruyordu)
      const waiting = this.researchWaiting(world);
      const budget = !world.economyEnabled ? Infinity : need ? (waiting ? this.forceFund : tm.money - this.investFund) : waiting || this.need ? -1 : this.spare(world);
      const price = aircraftPrice(SPECS[id]);
      if (price > budget || !world.orderAircraft(s, id)) continue;
      if (need) {
        this.forceFund = Math.max(0, this.forceFund - price);
        this.need = null;
      }
      if (SPECS[id].role === 'fighter') fighters++;
      else strikers++;
      if (SPECS[id].role === 'bomber') bombers++;
      room--;
    }
  }

  private maintainCap(world: World): void {
    // Nöbeti devralacak kol, havadakinin süresi dolmadan taksi süresi kadar önce çağrılır: yoksa iki devriyenin arası taksi kadar açılıyor,
    // bot devriyesi %17 seyreliyordu (13 tohum × 240 dk)
    const due = (f: World['flights'][number]) => world.taxi && f.stationStart >= 0 && world.time - f.stationStart > f.plan.stationTime - TAXI_TIME;
    const hasCap = world.flights.some(
      (f) => f.team === this.team && f.plan.type === 'cap' && f.phase !== 'done' && f.phase !== 'landing' && f.phase !== 'rtb' && !due(f),
    );
    if (hasCap) return;
    const factory = world.structures.find((s) => s.team === this.team && s.kind === 'factory' && !s.destroyed);
    if (!factory) return;
    const pick = this.pickFighters(world, 4);
    if (!pick || pick.count < 2) return;
    const spec = SPECS[pick.specId];
    const plan = defaultPlan('cap', spec);
    plan.targetPos = factory.pos.clone();
    plan.patrolRadius = 5000;
    // Yeni kol taksi süresi kadar önce çağrıldığı için nöbet o kadar uzun: yoksa devriyeler %9 sıklaşıyor, avcılar eskort uçuşlarından
    // eksiliyordu (%15). 900 sn denendi: kalkışlar %25 seyreliyor (tools/sim/bot_taksi)
    plan.stationTime = 600 + (world.taxi ? TAXI_TIME : 0);
    plan.altitude = factory.pos.y + Math.min(spec.cruiseAlt, 5000);
    world.launch(pick.base, pick.specId, 2, plan);
    this.capCooldown = 90;
  }

  private pickFighters(world: World, want: number): { base: Airbase; specId: string; count: number } | null {
    let best: { base: Airbase; specId: string; count: number } | null = null;
    for (const b of world.airbasesOf(this.team)) {
      if (!b.usable) continue;
      for (const id of readyFighters(b)) {
        const n = b.readyOf(id).length;
        if (n >= 2 && (!best || n > best.count)) best = { base: b, specId: id, count: Math.min(n, want) };
      }
    }
    return best;
  }

  /** Ağırlıklı rastgele seçim. */
  private static pick<T>(items: T[], weights: number[]): T | null {
    let r = rnd() * weights.reduce((a, b) => a + b, 0);
    for (let i = 0; i < items.length; i++) {
      r -= weights[i];
      if (r <= 0) return items[i];
    }
    return items[items.length - 1] ?? null;
  }

  /** Hedef alınan ülke (yoksa null). */
  get target(): number | null {
    return this.foe;
  }

  /** Hedef ülke: yakın ve az savunmalı düşman; elenene kadar değişmez. */
  private pickFoe(world: World): number | null {
    // Korumadaki taraf (oyundan ayrılan oyuncu) hedef olmaz: döndüğünde yeniden seçilebilir
    const live = (t: number) => !world.teams[t]?.eliminated && !world.teams[t]?.shield && world.structures.some((s) => s.team === t && !s.destroyed);
    if (this.foe !== null && live(this.foe)) return this.foe;
    const home = world.airbasesOf(this.team)[0]?.s.pos;
    if (!home) return null;
    let best: number | null = null;
    let bestScore = Infinity;
    for (const t of world.teams) {
      if (t.id === this.team || !live(t.id)) continue;
      const own = world.structures.filter((s) => s.team === t.id && !s.destroyed);
      const anchor = own.find((s) => s.kind === 'airbase') ?? own[0];
      const aa = own.filter((s) => s.kind === 'aa').length;
      // Başka botların hedefindeki taraf daha az seçilir (herkes oyuncuya ya da aynı ülkeye yüklenmesin)
      const hunted = world.commanders.filter((c) => c !== this && c.target === t.id).length;
      const score = dm.hypot2(anchor.pos.x - home.x, anchor.pos.z - home.z) * (1 + 0.15 * aa) * (1 + 0.6 * hunted) * (0.8 + 0.4 * rnd());
      if (score < bestScore) {
        bestScore = score;
        best = t.id;
      }
    }
    this.foe = best;
    this.stage = 'outer';
    this.stageRaids = 0;
    this.stageStart = world.time;
    this.focusId = null;
    return best;
  }

  /**
   * Baskın hedefi: hedef ülkenin önce çevresi (üssü koruyan bataryalar, radar, fabrika, madenler; yıpranmış olan önce),
   * en çok OUTER_RAIDS baskın ya da OUTER_TIME sonra ana üssü, yıkılana kadar. Yarım kalan hedefe dönülür. Eskiden her
   * baskın rastgele başka bir yapıya gidiyordu: 3 saatte tek yapı yıkılmıyor, kimse elenmiyordu.
   */
  private raidTarget(world: World): Structure | null {
    const foe = this.pickFoe(world);
    if (foe === null) return null;
    const own = world.structures.filter((s) => s.team === foe && !s.destroyed);
    const bases = own.filter((s) => s.kind === 'airbase');
    if (this.stage === 'outer' && bases.length && (this.stageRaids >= OUTER_RAIDS || world.time - this.stageStart > OUTER_TIME)) {
      this.stage = 'base';
      this.stageRaids = 0;
      this.stageStart = world.time;
      world.log(L(`${world.teams[this.team].name} komuta: ${world.teams[foe].name} ana üssüne yükleniyor`, `${world.teams[this.team].name} command: pressing the ${world.teams[foe].name} main base`), this.team, 'info');
    }
    const focus = this.focusId !== null ? world.structureById(this.focusId) : undefined;
    const home = world.airbasesOf(this.team)[0]?.s.pos;
    if (this.stage === 'base' && bases.length) {
      if (focus && !focus.destroyed && focus.kind === 'airbase' && focus.team === foe) return focus;
      if (!home) return bases[0];
      return bases.reduce((a, b) => (dm.hypot2(a.pos.x - home.x, a.pos.z - home.z) <= dm.hypot2(b.pos.x - home.x, b.pos.z - home.z) ? a : b));
    }
    const outer = own.filter((s) => s.kind !== 'airbase' && s.build >= 1);
    if (!outer.length) return bases[0] ?? null;
    // Yarım kalan çevre hedefi çoğu zaman bitirilir
    if (focus && !focus.destroyed && focus.team === foe && focus.kind !== 'airbase' && focus.hp < focus.maxHp * 0.85 && rnd() < 0.6) return focus;
    const anchor = bases[0];
    const weights = outer.map((s) => {
      const guard = s.kind === 'aa' && !!anchor && dm.hypot2(s.pos.x - anchor.pos.x, s.pos.z - anchor.pos.z) < 4000;
      const w = guard ? 4 : s.kind === 'radar' || s.kind === 'factory' ? 3 : isMine(s.kind) ? 2 : s.def.category === 'city' ? 0.3 : 1.5;
      return w * (1 + 2 * (1 - s.hp / s.maxHp));
    });
    return Commander.pick(outer, weights);
  }

  /** Baskın hedefi: hedef ülkenin sırası, yoksa yakındaki düşman yapılarından ağırlıklı seçim. */
  private strikeTarget(world: World): Structure | null {
    const target = this.raidTarget(world);
    if (target) return target;
    const targets = world.structures.filter((s) => s.team !== this.team && !s.destroyed && s.build >= 1 && !world.teams[s.team]?.eliminated && !world.teams[s.team]?.shield);
    // Yakındaki düşmanlar öncelikli (çok taraflı oyunda haritanın öbür ucuna gidilmesin: 190 km ötedeki fabrikaya giden
    // Ju 87 kolu tek yönde 50 dk uçuyor, eskortun yakıtı dönüşe zor yetiyordu)
    const home = world.airbasesOf(this.team)[0]?.s.pos;
    const near = (s: Structure) => (home ? 1 / (1 + dm.pow(dm.hypot2(s.pos.x - home.x, s.pos.z - home.z) / 45000, 4)) : 1);
    return Commander.pick(targets, targets.map((s) => near(s) * (s.kind === 'factory' ? 4 : s.kind === 'airbase' ? 3 : s.kind === 'radar' ? 2.5 : isMine(s.kind) ? 2 : s.def.category === 'city' ? 0.3 : 1.5)));
  }

  /**
   * Büyük akın: her üs bütün hazır saldırı uçaklarını aynı hedefe kaldırır; görev türü başına bir paket (bombardıman, pike, taarruz).
   * Eskort: üste 2 avcı savunmaya kalır, kalanı (en çok 8) paketlere, ağır bombardıman paketi önce. En az 2 uçaklı paket kalkar.
   */
  private launchMass(world: World): boolean {
    const tgt = this.strikeTarget(world);
    if (!tgt) return false;
    let total = 0;
    const kindOf = (role: Role): MissionPlan['type'] | null => (role === 'bomber' ? 'levelBomb' : role === 'diveBomber' ? 'diveBomb' : role === 'attacker' ? 'attack' : null);
    for (const b of world.airbasesOf(this.team)) {
      if (!b.usable) continue;
      const ready = [...new Set(b.inventory.filter((a) => a.status === 'ready' && SPECS[a.specId].playable).map((a) => a.specId))];
      const families = new Map<MissionPlan['type'], string[]>();
      for (const id of ready) {
        const type = kindOf(SPECS[id].role);
        if (type) families.set(type, [...(families.get(type) ?? []), id]);
      }
      const order = (['levelBomb', 'diveBomb', 'attack'] as const).filter((t) => (families.get(t) ?? []).reduce((a, id) => a + b.readyOf(id).length, 0) >= 2);
      if (!order.length) continue;
      // Eskort havuzu: bütün hazır avcı tipleri (en iyisi önce), üste 2 avcı kalır, en çok 10
      const pool: { specId: string; n: number }[] = [];
      let keep = 2;
      for (const id of readyFighters(b)) {
        let n = b.readyOf(id).length;
        const k = Math.min(keep, n);
        keep -= k;
        n -= k;
        if (n > 0) pool.push({ specId: id, n });
      }
      let escortLeft = Math.min(10, pool.reduce((a, p) => a + p.n, 0));
      const takeEscort = (want: number): LaunchGroup[] => {
        const out: LaunchGroup[] = [];
        for (const p of pool) {
          if (want <= 0) break;
          const c = Math.min(p.n, want);
          if (c <= 0) continue;
          p.n -= c;
          want -= c;
          out.push({ specId: p.specId, count: c, split: c >= 4 ? Math.floor(c / 2) : 0 });
        }
        return out;
      };
      order.forEach((type, i) => {
        const ids = families.get(type)!.sort((x, y) => SPECS[y].year - SPECS[x].year);
        const lead = SPECS[ids[0]];
        const plan = defaultPlan(type, lead);
        plan.targetStructureId = tgt.id;
        plan.altitude = type === 'attack' ? 1200 : Math.min(lead.cruiseAlt, 6000) + tgt.pos.y;
        const groups: LaunchGroup[] = ids.map((id) => {
          const op = defaultPlan(type, SPECS[id]);
          return { specId: id, count: Math.min(12, b.readyOf(id).length), loadoutId: op.loadoutId, belt: op.belt, split: 0 };
        });
        const count = groups.reduce((a, g) => a + g.count, 0);
        // Korunan hedefte pike ve taarruz kolunun üçte biri önce uçaksavarı bastırır
        if ((type === 'attack' || type === 'diveBomb') && groups[0].count >= 3 && tgt.kind !== 'aa' && flakTarget(world, this.team, tgt.pos)) groups[0].split = Math.round(groups[0].count / 3);
        // Eskort: ilk paket (ağır bombardıman varsa o) üçte ikisini alır
        const ec = i === order.length - 1 ? escortLeft : Math.min(escortLeft, Math.ceil(escortLeft * 0.66));
        escortLeft -= ec;
        const escorts = ec >= 2 ? takeEscort(ec) : [];
        if (world.launchPackage(b, plan, groups, escorts).length) total += count;
      });
    }
    if (!total) return false;
    world.log(L(`${world.teams[this.team].name} komuta: ${tgt.name} hedefine büyük akın (${total} uçak)`, `${world.teams[this.team].name} command: mass raid on ${tgt.name} (${total} aircraft)`), this.team, 'info');
    if (tgt.team === this.foe) {
      this.focusId = tgt.id;
      this.stageRaids++;
    }
    return true;
  }

  /** Baskın emri ver; hazır saldırı uçağı yoksa false. */
  private launchRaid(world: World): boolean {
    const target = this.strikeTarget(world);
    if (!target) return false;
    const tgt = target;
    const big = this.stage === 'base' && tgt.kind === 'airbase';
    // Hedefe en yakın kullanılabilir üs
    const bases = world.airbasesOf(this.team).filter((b) => b.usable)
      .sort((a, b) => dm.hypot2(a.s.pos.x - tgt.pos.x, a.s.pos.z - tgt.pos.z) - dm.hypot2(b.s.pos.x - tgt.pos.x, b.s.pos.z - tgt.pos.z));
    for (const b of bases) {
      const ready = [...new Set(b.inventory.filter((a) => a.status === 'ready').map((a) => a.specId))];
      const options: [string, MissionPlan['type'], number][] = [];
      for (const id of ready) {
        const sp = SPECS[id];
        if (sp.role === 'bomber') options.push([id, 'levelBomb', 6]);
        else if (sp.role === 'diveBomber') options.push([id, 'diveBomb', 4]);
        else if (sp.role === 'attacker') options.push([id, 'attack', 4]);
      }
      options.sort((x, y) => SPECS[y[0]].year - SPECS[x[0]].year);
      for (const [id, type, max] of options) {
        const n = b.readyOf(id).length;
        if (n < 2) continue;
        const spec: AircraftSpec = SPECS[id];
        const plan = defaultPlan(type, spec);
        plan.targetStructureId = tgt.id;
        plan.altitude = type === 'attack' ? 1200 : Math.min(spec.cruiseAlt, 6000) + tgt.pos.y;
        const escortId = readyFighters(b).find((f) => b.readyOf(f).length >= 2);
        // Görev dağılımı: dörtlü eskortun bir çifti yakın eskort, öbürü serbest avcı; korunan hedefe taarruz ve pikede
        // uçakların üçte biri önce hedefin çevresindeki uçaksavarı bastırır
        const ec = escortId ? Math.min(b.readyOf(escortId).length, 4) : 0;
        const escort = escortId ? { specId: escortId, count: ec, split: ec >= 4 ? 2 : 0 } : undefined;
        // Ana üsse yüklenirken kol büyür ve aynı görevi yapabilen bütün hazır tipler tek pakette kalkar (3.000 canlı üs
        // 2–4 Ju 87'yle saatlerce dayanıyordu)
        const count = Math.min(n, big ? Math.round(max * 1.5) : max);
        const flak = (type === 'attack' || type === 'diveBomb') && count >= 3 && tgt.kind !== 'aa' && flakTarget(world, this.team, tgt.pos);
        const groups: LaunchGroup[] = [{ specId: id, count, loadoutId: plan.loadoutId, belt: plan.belt, split: flak ? Math.round(count / 3) : 0 }];
        if (big) {
          for (const [oid, otype, omax] of options) {
            const on = b.readyOf(oid).length;
            if (oid === id || otype !== type || on < 1) continue;
            const op = defaultPlan(otype, SPECS[oid]);
            groups.push({ specId: oid, count: Math.min(on, omax), loadoutId: op.loadoutId, belt: op.belt, split: 0 });
          }
        }
        world.launchPackage(b, plan, groups, escort ? [{ specId: escort.specId, count: escort.count, split: escort.split }] : []);
        world.log(L(`${world.teams[this.team].name} komuta: ${tgt.name} hedefine baskın emri`, `${world.teams[this.team].name} command: raid ordered on ${tgt.name}`), this.team, 'info');
        if (tgt.team === this.foe) {
          this.focusId = tgt.id;
          this.stageRaids++;
        }
        return true;
      }
    }
    return false;
  }
}

/** Botun bir akına verdiği tepki: bir kez karar verilir, akın bitene kadar geçerli. */
interface RaidResponse {
  /** Havaya kaldırılmak istenen avcı. */
  want: number;
  /** Bundan önce kalkış yok: hazırlık süresi. */
  readyAt: number;
  seen: number;
}

export interface RaidMemory {
  responses: Map<number, RaidResponse>;
  lastBomberRaid: number;
}

/** Takım başına: akınlara tepkiler ve son büyük bombardıman akınının zamanı. Kayda girmez: yüklemede yeniden karar verilir. */
const raidMemory = new WeakMap<object, RaidMemory>();

/** Canlı anlık kayıt (mp/liveSnap.ts): izleyicinin dünyası oynayanlarınkiyle aynı yürüsün diye akın belleği de taşınır. */
export function raidMemoryOf(team: object): RaidMemory | undefined {
  return raidMemory.get(team);
}

export function setRaidMemory(team: object, m: RaidMemory): void {
  raidMemory.set(team, m);
}

function memoryOf(world: World, team: number): RaidMemory {
  const key = world.teams[team];
  let m = raidMemory.get(key);
  if (!m) {
    m = { responses: new Map(), lastBomberRaid: -1e9 };
    raidMemory.set(key, m);
  }
  return m;
}

/** Yeni büyük akından sonra bu süre botun avcı üretimi öne geçer ve hazırlığı yüksektir (sn). */
const RAID_ALERT_TIME = 900;

/**
 * Tepki kararı. Bombardıman akınına akının büyüklüğünün rastgele bir oranı, avcı süpürmesine daha azı. Hep aynı sayı kalkmasın diye her akında
 * yeniden çekilir. Hazırlıksız yakalanma: radarı yoksa daha sık, yer kontrolü varsa ya da yakın zamanda baskın yediyse daha seyrek; o zaman
 * geç ve az kalkar. Alçak akın geç görülür ve avcılar yüksekte düzenlenir: daha sık hazırlıksız yakalar, ona daha az avcı ayrılır. Hile yok: yalnız
 * hangardaki hazır avcılar, sınırı RESERVE_SHARE.
 */
function raidResponse(world: World, team: number, key: number, size: number, bomberRaid: boolean, low: boolean): RaidResponse {
  const mem = memoryOf(world, team);
  const known = mem.responses.get(key);
  if (known) {
    known.seen = world.time;
    return known;
  }
  const research = world.teams[team].research;
  const radar = world.structures.some((s) => s.team === team && s.active && !!s.radar);
  const alerted = world.time - mem.lastBomberRaid < RAID_ALERT_TIME;
  let surprise = 0.25;
  if (!radar) surprise += 0.1;
  if (research.has('gci')) surprise -= 0.1;
  if (alerted) surprise -= 0.15;
  if (low) surprise += 0.2;
  const caught = rnd() < surprise;
  const ratio = (bomberRaid ? rand(0.35, 0.8) : rand(0.25, 0.6)) * (low ? 0.6 : 1);
  let want = Math.round(size * ratio);
  if (caught) want = Math.ceil(want * 0.5);
  const r: RaidResponse = {
    want: Math.max(2, Math.min(want, bomberRaid ? 8 : 4)),
    readyAt: world.time + (caught ? rand(120, 300) : rand(0, 45)),
    seen: world.time,
  };
  mem.responses.set(key, r);
  if (bomberRaid && size >= 3) mem.lastBomberRaid = world.time;
  // Bitmiş akınların kaydı birikmesin
  for (const [k, v] of mem.responses) if (world.time - v.seen > 1800) mem.responses.delete(k);
  return r;
}

const BOT_LEASH = 25000;
/** Oyuncunun alarmı: düşman uçağı kendi üssünün bu kadar yakınındaysa (kalkış, iniş, bekleme) önlemeye kalkılmaz... */
const ALERT_ENEMY_HOME = 12000;
/** ...ama bizim üssümüze bundan yakınsa yine kalkılır (iki üs birbirine çok yakınsa). */
const ALERT_HOME_NEAR = 25000;

/** Temas bir düşman hava üssünün üstünde mi (ALERT_ENEMY_HOME içinde). */
function overEnemyBase(world: World, team: number, pos: { x: number; z: number }): boolean {
  for (const s of world.structures) {
    if (s.team === team || !s.airbase || s.destroyed) continue;
    if (dm.hypot2(s.pos.x - pos.x, s.pos.z - pos.z) < ALERT_ENEMY_HOME) return true;
  }
  return false;
}

/** Hazır avcıların en çok bu kadarı kalkar; kalanı üsse yeni gelecek akın için. Tehdit üssün dibindeyse sınır yok. */
const RESERVE_SHARE = 0.6;

/** Önleme tipi: o irtifaya çıkabilenler arasından, çabuk tırmananı öne alan rastgele seçim (hep en yeni uçak kalkmasın). */
function pickInterceptor(b: Airbase, ids: string[], alt: number, needPair: boolean): string | null {
  const paired = needPair ? ids.filter((id) => b.readyOf(id).length >= 2) : ids;
  if (!paired.length) return null;
  const able = paired.filter((id) => SPECS[id].ceiling > alt + 200);
  const pool = able.length ? able : paired;
  if (!pool.length) return null;
  const weight = (id: string) => 1 / Math.max(timeToAltitude(SPECS[id], b.s.pos.y, alt), 60);
  let sum = 0;
  for (const id of pool) sum += weight(id);
  let roll = rnd() * sum;
  for (const id of pool) {
    roll -= weight(id);
    if (roll <= 0) return id;
  }
  return pool[0];
}

/**
 * Yılbaşı sürprizi (santa.ts): bot takımı Noel Baba'yı buluşma noktasına (mx, mz; santa.ts seçer: hediye bırakacağı kasaba ya
 * da kendisi) en yakın üssünden (range içinde) 2–4 avcıyla, alt irtifasında önler. Kol hedefi kalkış üssünden iki kat alarm
 * sınırına kadar kovalar. Kalktıysa true.
 */
export function huntSanta(world: World, team: number, santa: Aircraft, mx: number, mz: number, alt: number, range: number): boolean {
  let best: Airbase | null = null;
  let bestD = range;
  for (const b of world.airbasesOf(team)) {
    if (!b.usable || !readyFighters(b).some((id) => b.readyOf(id).length >= 2)) continue;
    const d = dm.hypot2(b.s.pos.x - mx, b.s.pos.z - mz);
    if (d < bestD) {
      bestD = d;
      best = b;
    }
  }
  if (!best) return false;
  const base = best;
  const id = pickInterceptor(base, readyFighters(base).filter((x) => base.readyOf(x).length > 0), alt, true);
  if (!id) return false;
  const count = Math.min(base.readyOf(id).length, 2 + Math.floor(rnd() * 3));
  if (count < 2) return false;
  const spec = SPECS[id];
  const plan = defaultPlan('intercept', spec);
  plan.targetAircraftId = santa.id;
  plan.formation = 'finger4';
  plan.fuelFrac = 0.85;
  plan.speed = 'max';
  plan.altitude = Math.min(alt, 7500);
  const fl = world.launch(base, id, count, plan);
  for (const f of fl) {
    f.leash = BOT_LEASH * 2;
    f.leashFrom = base.s.pos.clone();
  }
  const went = fl.reduce((a, f) => a + f.expected, 0);
  if (went > 0) world.log(L(`${base.s.name}: ${went} × ${spec.abbr} Noel Baba'nın peşine düştü`, `${base.s.name}: ${went} × ${spec.abbr} took off after Santa`), team, 'ops');
  return went > 0;
}

/** Alarm kolu: radar ya da gözcüler düşman uçağı bildirince en yakın üsten önleyici kaldırır. */
export function alertScramble(world: World, team: number, alwaysOn: boolean, dt: number): void {
  const intel = world.teams[team].intel;
  for (const b of world.airbasesOf(team)) {
    if (!b.usable || (!alwaysOn && !b.alert.enabled)) continue;
    b.alert.cooldown -= dt;
    if (b.alert.cooldown > 0) continue;
    const fighters = readyFighters(b);
    const prefer = alwaysOn ? fighters : [b.alert.specId, ...fighters];
    const specId = prefer.find((id) => b.readyOf(id).length > 0);
    if (!specId) continue;
    const spec = SPECS[specId];
    let threat: number | null = null;
    let threatNear = Infinity;
    let threatWant = 0;
    let wantLeft = 0;
    let bestD = b.alert.radius;
    for (const c of intel.contacts.values()) {
      if (world.time - c.lastSeen > 8) continue;
      const enemy = world.aircraftById(c.id);
      // Noel Baba alarm kolu kaldırmaz (botların avı ayrı: huntSanta)
      if (!enemy || !enemy.airborne || enemy.santa) continue;
      // Bu temasın paketine (yoksa koluna) yetecek kadar önleyici kalktı mı? Paketin eskortları ayrı ayrı önlenmez:
      // tek tek kalkan çiftler eskort avcılarını üslerine kadar kovalıyordu
      const group = enemy.flight ? world.flights.filter((f) => f === enemy.flight || (!!enemy.flight!.packageId && f.packageId === enemy.flight!.packageId)) : [];
      const size = Math.max(1, group.reduce((a, f) => a + f.alive.length, 0));
      let committed = 0;
      for (const f of world.flights) {
        if (f.team !== team || f.plan.type !== 'intercept' || f.phase === 'done' || f.phase === 'landing' || f.phase === 'rtb' || f.plan.targetAircraftId === null) continue;
        const tf = f.plan.targetAircraftId === c.id ? enemy.flight : world.aircraftById(f.plan.targetAircraftId)?.flight;
        if (f.plan.targetAircraftId === c.id || (tf && group.includes(tf))) committed += f.alive.length + world.pendingTakeoffs(f);
      }
      const isBomber = group.length ? group.some((f) => f.alive.some((m) => m.spec.role !== 'fighter')) : enemy.spec.role !== 'fighter';
      const response = alwaysOn ? raidResponse(world, team, enemy.flight?.packageId ? -enemy.flight.packageId : enemy.flight?.id ?? c.id, size, isBomber, enemy.pos.y - groundLevel(enemy.pos.x, enemy.pos.z) < 800) : null;
      if (response && world.time < response.readyAt) continue;
      if (committed >= (response ? response.want : Math.min(size, 6))) continue;
      threatWant = response ? response.want - committed : 0;
      let near = Infinity;
      let nx = 0;
      let nz = 0;
      if (alwaysOn) {
        for (const s of world.structures) {
          if (s.team !== team) continue;
          const dd = dm.hypot2(s.pos.x - c.pos.x, s.pos.z - c.pos.z);
          if (dd < near) {
            near = dd;
            nx = s.pos.x;
            nz = s.pos.z;
          }
        }
      } else {
        // Oyuncunun alarmı (2026-12-08, oyuncu bildirimi #71): uzaklık bu üsten ölçülür ("yakına düşman gelince bu üsten kalkar");
        // eskiden haritadaki herhangi bir yapımızdan ölçülüyordu, cepheye yakın bir maden düşman üssünün üstündeki uçağı da
        // tehdit sayıyordu. Kendi üssünün üstünde kalkan, inen ya da dönen düşmana (üssümüzün dibinde değilse) kalkılmaz.
        near = dm.hypot2(b.s.pos.x - c.pos.x, b.s.pos.z - c.pos.z);
        nx = b.s.pos.x;
        nz = b.s.pos.z;
        if (near > ALERT_HOME_NEAR && overEnemyBase(world, team, c.pos)) continue;
      }
      let d = near;
      if (enemy.spec.role === 'fighter') d += 6000;
      else {
        // Bombardıman kolu: önleyici onun irtifasına çıkana kadar kolun yaklaşacağı mesafe kadar erken kalk (yüksekten
        // gelen kolu yakından fark eden savunma ancak bombalamadan sonra yetişiyordu). Oyuncunun alarmında pay en çok 15 km:
        // düşman üssünde tırmanan bombardıman uçağı payla 40 km'nin içine giriyordu
        const close = Math.max(0, (c.vel.x * (nx - c.pos.x) + c.vel.z * (nz - c.pos.z)) / Math.max(near, 1));
        const lead = close * Math.min(timeToAltitude(spec, b.s.pos.y, c.pos.y), 600);
        d -= 8000 + (alwaysOn ? lead : Math.min(lead, 15000));
      }
      if (d < bestD) {
        bestD = d;
        threat = c.id;
        threatNear = near;
        wantLeft = threatWant;
      }
    }
    if (threat === null) continue;
    const target = world.aircraftById(threat)!;
    let launchId = specId;
    let count = Math.min(b.readyOf(specId).length, b.alert.count);
    if (alwaysOn) {
      // Avcı çift uçar: tek uçak ancak tehdit yapılarımızın dibindeyken kalkar
      const picked = pickInterceptor(b, fighters.filter((id) => b.readyOf(id).length > 0), target.pos.y, threatNear > 15000);
      if (!picked) continue;
      launchId = picked;
      const inAir = world.flights.reduce((a, f) => (f.team === team && f.plan.type === 'intercept' && f.phase !== 'done' && f.phase !== 'landing' && f.phase !== 'rtb' ? a + f.alive.length + world.pendingTakeoffs(f) : a), 0);
      const hangar = world.airbasesOf(team).reduce((a, x) => a + (x.usable ? readyFighters(x).reduce((n, id) => n + x.readyOf(id).length, 0) : 0), 0);
      // Tehdit yapıların dibindeyse yedek de kalkar
      const limit = threatNear < 15000 ? hangar : Math.ceil((hangar + inAir) * RESERVE_SHARE) - inAir;
      // Bir kerede en çok dörtlü: büyük tepki birkaç dalgaya ve tipe bölünür
      count = Math.min(b.readyOf(launchId).length, Math.max(wantLeft, 2), limit, 4);
      if (count < 1 || (count < 2 && threatNear > 15000)) continue;
    }
    const launchSpec = SPECS[launchId];
    const plan = defaultPlan('intercept', launchSpec);
    plan.targetAircraftId = threat;
    plan.formation = 'finger4';
    plan.fuelFrac = 0.8;
    plan.speed = 'max';
    plan.altitude = Math.min(launchSpec.cruiseAlt, 6000);
    const fl = world.launch(b, launchId, count, plan);
    // Savunma kalkışı: hedef savunma bölgesinden çıkınca bırakılır
    // Bot kolu kendi yapılarından BOT_LEASH'ten uzağa kovalamaz: dönen taarruz uçaklarının kaybının çoğu 10 km'den uzakta, avcıdandı
    // Oyuncunun kolu kalktığı üsten ölçer (yarıçap + 10 km; dalaştaysa +10 km daha): düşman üssüne kadar kovalamaz
    for (const f of fl) {
      f.leash = alwaysOn ? BOT_LEASH : b.alert.radius + 10000;
      if (!alwaysOn) f.leashFrom = b.s.pos.clone();
    }
    // Personel yetmezse istenenden az kalkar: günlükte kalkan sayı
    const went = fl.reduce((a, f) => a + f.expected, 0);
    if (went > 0) world.log(L(`${b.s.name}: alarm! ${went} × ${launchSpec.abbr} önlemeye kalkıyor (${target.callsign})`, `${b.s.name}: scramble! ${went} × ${launchSpec.abbr} taking off to intercept (${target.callsign})`), team, 'defense');
    b.alert.cooldown = alwaysOn ? rand(20, 60) : 40;
  }
}
