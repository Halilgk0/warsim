import { type Quaternion, Vector3 } from 'three';
import { QUEUE_MAX } from './structures/factory';
import { AASite, AA_WEAPONS, MISSILE_VEHICLES_PER_BASE, type AAWeaponId } from './structures/airDefense';
import { aaInNation, aaStarter } from './structures/aaWeapons';
import { Aircraft, type AircraftOptions } from './aircraft/aircraft';
import { CONVERGENCE, SPECS, SPEC_LIST, type AircraftSpec, type Caliber, type GunSpec, type Loadout, type RocketDef } from './aircraft/specs';
import { hitBoxOf, segmentHitsAircraft, type HitZone } from './aircraft/hitbox';
import { launchMissile, stepMissiles, type Missile } from './missiles';
import { ROCKET_KICK, rocketStep } from './rocketFlight';
import { stepDecoys, type Decoy } from './decoys';
import { loadoutAllowed } from './aircraft/stores';
import { fuelFlowAt } from './aircraft/aero';
import { burnFuel, gearHeight, groundAngle, iasOf, stallSpeed, stepFlight } from './aircraft/flightModel';
import { applyHit, hasSealedTanks, isCrippled } from './aircraft/damage';
import type { BeltDef } from './aircraft/ammo';
import { updateTurrets } from './ai/gunner';
import { canTouchDown, stepTilt, touchDown } from './ai/ops';
import { FlightGroup, midPass, GUIDED_RESERVE } from './ai/flightGroup';
import { MISSION_NAMES, TASK_NAMES, TASK_SPLIT, defaultLoadout, fightsAir, filletPath, type FlightTask, type MissionPlan, type MissionType, type Roe } from './ai/missions';
import { calledOff, updateStanding, type HistoryEntry, type StandingOrder } from './standing';
import type { FormationType } from './ai/formation';
import type { BeltId } from './aircraft/ammo';
import { KEEP_KINDS, MOVABLE_KINDS, ROAD_KINDS, Structure, STRUCTURE_DEFS, flattenStructure, footprintOverlap, footprintsOverlap, isMine, type StructureKind } from './structures/structure';
import {
  GRID, LOT_LINE, ROAD_MAX, ROAD_MIN, ROAD_REACH, ROAD_SLOPE, ROAD_VERGE, TOWN_ROAD, lotAt, nearestRoad, projectOnRoad, roadComponents, roadHitsRect, roadInRect, type Road,
} from './roads';
import { BASE_UPGRADES, bestRunwayHeading, newAirframe, pillarsBlockBase, runwayScore, type Airbase, type Airframe, type BaseUpgrade, type TakeoffRequest } from './structures/airbase';
import { FIRE_STAFF, FIRE_UPGRADE_COST, FIRE_UPGRADE_STAFF, FIRE_UPGRADE_TIME, fireCrewFor, stationReaches } from './structures/fireStation';
import { Research, TECH_BY_ID, techVisible } from './tech';
import { inNation, type NationId } from './nations';
import { TeamIntel } from './intel';
import { type Behavior, Commander, alertScramble } from './commander';
import { SantaSky, santaHit, stepSanta } from './santa';
import type { MaintGift } from './campaign';
import {
  APARTMENT_HOMES, BASE_UPGRADE_COST, DEEP_MINE_GAIN, HOUSE_INCOME, KILL_REWARD, MAINT_CREW, MARKET_ON, MINE_RATE, PARK_BONUS, PARK_RANGE, ROAD_COST, SELLERS, SELL_RATE, SHOPS, SHOP_CAP, START_MONEY, STRUCTURE_COST, STRUCTURE_REWARD, aircraftPrice, disposeRefund, fmtMoney, gunRefund,
  DEEPEN_TIME, deepRichness, mineRichness, researchCost, richnessName, type LedgerEntry, type MarketOffer, type MoneyCat,
  passiveIncomeName,
} from './economy';
import { footprintStats, groundLevel, lineOfSight, resetTerrainEdits, terrainHeight } from './terrain';
import { MAP_HALF, MAP_ID, MAP_SIZE } from './mapData';
import { evaluateMission, newMissionStats, type MissionReport } from './missionResult';
import type { QuestNote, QuestSink, Sortie } from './questNotes';
import { G, clamp } from '../core/math';
import { EN, L, lower } from '../i18n';
import * as dm from './dmath';
import { Rng, gauss, inSim, newSimIds, noteWorld, rand, rnd, type SimCtx, type SimIds } from './rng';

/** Düşürme nedenleri: Türkçe metin düşüş biçimini seçen anahtardır (kill), günlükte İngilizcesi yazılır. */
const CAUSE_EN: Record<string, string> = {
  'havada infilak etti': 'exploded in mid-air',
  'pilot öldü': 'pilot killed',
  'kumanda kaybı': 'controls shot away',
  'kanat koptu': 'wing torn off',
  'havada parçalandı': 'broke up in mid-air',
  'parçalandı': 'shot to pieces',
  'motoru durdu, pilot uçağı terk etti': 'engine dead, pilot bailed out',
  'yangın': 'fire',
  'yangın depoya ulaştı, infilak etti': 'fire reached the fuel tank, it exploded',
};
const causeText = (c: string): string => (EN ? CAUSE_EN[c] ?? c : c);

/** Kendi yapılarından en fazla bu uzaklıkta inşa edilebilir (m). */
export const TERRITORY = 30000;
/**
 * İnşaatta ve yolda su sınırı (m): bundan alçak zemin su sayılır. Ekranda suyun göründüğü kotun ortalaması: boyalı zeminde kıyı çizgisi
 * ±1 m oynar (groundPaint.ts wob) ve suyun ilk 10–35 cm'si kum gibi görünür. 2026-12-16'ya dek 2 m'ydi (oyuncu bildirimi): alçak
 * kıyılarda sudan yüzlerce metre içerideki kuru çayıra da kurulamıyordu. Kuru görünüp yasak olan yer 200 km'lik Anakara'da 169 → 14 km².
 * Kurulan yapının zemini en az 6 m'ye dolar, yol su düzeyinden aşağı çizilmez (groundLevel).
 */
export const BUILD_WET = -0.25;
/** Son hava üssünü kaybeden tarafın yenisini kurmaya başlaması için süre (s); kuramazsa elenir. */
export const LAST_STAND = 300;
/**
 * Onarım: tam onarım inşaat bedelinin REPAIR_COST katı, REPAIR_TIME saniye sürer (hasarla orantılı); vurulan yapının
 * onarımı REPAIR_DELAY bekler. Baskınlar arasındaki hasarı geri getirir ama süren bir kuşatmayı silmez.
 */
export const REPAIR_COST = 0.8;
/** 2026-11-13: 6 saatten 3 saate (oyun zamanı; kullanıcı kararı: itfaiyenin gidemediği üs ve fabrika çok uzun bekliyordu). */
export const REPAIR_TIME = 10800;
export const REPAIR_DELAY = 600;

export type LogCategory = 'combat' | 'kill' | 'strike' | 'ops' | 'defense' | 'build' | 'research' | 'info';

export interface Team {
  id: number;
  name: string;
  color: string;
  research: Research;
  intel: TeamIntel;
  flightCounter: number;
  /** Bu taraf yapay zekâ ile mi yönetiliyor. */
  ai: boolean;
  personnel: Personnel;
  /** Kasa (kr) ve son hareketler. */
  money: number;
  ledger: LedgerEntry[];
  /** Toplam kazanç / harcama (istatistik). */
  earned: number;
  spent: number;
  /** Düşürülen düşman uçağı ve harekât boyunca en büyük filo (skor tablosu). */
  kills: number;
  peakFleet: number;
  /**
   * Uçak türü başına kalkış ve düşürme: kimlik → [kalkış, düşürme] (2026-12-10; Profil'in ülke ve uçak istatistiği, skor bildirimi
   * harekâtın toplamlarını gönderir). Eski kayıtlarda boş başlar.
   */
  typeStats: Record<string, [number, number]>;
  /** Araştırmanın dokunmayacağı birikim (yapay zekâ maden ve asgari filo için para ayırırken). */
  reserve: number;
  /** Harekâttan elendi (hava üssü kalmadı). */
  eliminated: boolean;
  /**
   * Koruma (çok oyunculu oda, 2026-12-20; oda ayarı): oyundan ayrılan oyuncunun tarafı. Kimse yönetmez (bot yok); yapıları hasar
   * almaz, uçaksavarı ateş etmez, alarm kolu kalkmaz, tekrarlanan görevleri bekler, botlar ve planlayıcı hedef almaz. Oyuncu
   * dönünce kalkar (mp/session.ts). Kayda yazılır. En çok 24 saat sürer (net/social.ts ROOM_SHIELD_MS).
   */
  shield?: boolean;
  /** Çok oyunculu: insan tarafın oyundan ayrıldığı an (sunucunun tur saati, ms); oyundaysa yok. Kayda yazılır. */
  awayAt?: number;
  /** Deftere yazılmamış onarım gideri. */
  repairAcc: number;
  /** Üretilmiş, bataryaya takılmamış uçaksavar topları. */
  gunStock: Partial<Record<AAWeaponId, number>>;
  /** Depodaki, mühimmatı eksik araçlar: dolacağı an (world.time) ve boşalmış mıydı. Listede olmayan doludur. */
  gunLoading: { gun: AAWeaponId; full: number; empty: boolean }[];
  /** Hava üssü kalmadıysa elenmeye kadar kalan süre (s); null = üssü var. */
  lastStand: number | null;
  /** Gelir ölçümü: bu saniyenin geliri, son 60 saniyelik kovalar ve deftere yazılmamış maden geliri. */
  incomeAcc: number;
  incomeHist: number[];
  mineAcc: number;
  /** Ev gelirinin deftere yazılmamış kısmı (30 sn'de bir tek satır). */
  houseAcc: number;
  /** Dükkân gelirinin deftere yazılmamış kısmı. */
  shopAcc: number;
  /** Kalem kalem toplam gelir ve gider (belediye ekranı). Eski kayıtlarda boş başlar. */
  flow: Partial<Record<MoneyCat, number>>;
  /** Basic sandbox mode (2026-12-03): yalnız oyuncu tarafında; açık anahtar o işin süresini kaldırır. */
  sandbox?: Sandbox;
  /**
   * Seçilen ülke (erken erişim, 2026-12-08; nations.ts): araştırma panosu ve üretim listesi yalnız onun uçaklarını gösterir.
   * Yalnız oyuncu tarafında; botlar ve eski kayıtlar ülkesiz (bütün ağaç).
   */
  nation?: NationId;
}

/**
 * Basic sandbox mode anahtarları (yalnız oyuncu): inşaat (yapı ve yükseltme), araştırma, üretim (uçak ve top) ve onarım (yapı
 * onarımı, itfaiye ve inen uçağın bakımı) anında biter; `supply` açıkken uçakların yakıtı ve makineli/top mermisi bitmez (bomba
 * ve roket yükü aynı). Onarım ve ikmal 2026-12-14'te eklendi; eski kayıtlarda yok (kapalı).
 * 2026-12-15: `noCrew` personel kuralını kaldırır (uçak üretmek, kaldırmak ve itfaiye için boşta kişi aranmaz; yol kuralı kalır);
 * `money` harekâtın başında girilen para (kasa maç içinde buna yenilenir: refillMoney).
 */
export interface Sandbox { build: boolean; research: boolean; produce: boolean; repair?: boolean; supply?: boolean; noCrew?: boolean; money?: number }
/** Açılıp kapanan anahtarlar. */
export type SandboxKey = Exclude<keyof Sandbox, 'money'>;

/**
 * Sandbox maç kuralları (2026-12-14 kullanıcı kararı; bütün dünya için, kayda yazılır). endless: kimse elenmez,
 * kazanan yok; maxSpeed: en yüksek oyun hızı (8 = 8× düğmesi); clock: başlangıç saati ve günün akış hızı (1 normal, 0,25 yavaş,
 * 0 durur; yalnız görüntü); season: takvimden bağımsız kış ya da yaz (görüntü). "Her şey bedava" `economyEnabled` ile.
 */
export interface WorldRules { endless?: boolean; maxSpeed?: number; clock?: { start: number; rate: number }; season?: 'winter' | 'summer' }

/** Birbirinin yanına (yalnız taban payıyla) kurulabilen yapılar. */
const SIDE_BY_SIDE: ReadonlySet<StructureKind> = new Set<StructureKind>(['mine', 'deepmine', 'aa', 'radar']);

/** Botların kasabasında sokak açılacak yerler: yol boyunca her bu kadar metrede bir arsa boş bırakılır (m). */
const JUNCTION = 100;

/**
 * Personel (pilot ve mürettebat): evler barındırır (boyuna göre 2–4 kişi). Her uçak mürettebatı kadar kişiyle kalkar;
 * yeterli kişi yoksa uçak hangarda kalır. Düşen uçağın mürettebatı kaybedilir, paraşütle kendi bölgesine inen
 * ya da kendi bölgesine zorunlu inen geri döner. Kayıplar konut kapasitesine kadar yavaşça yerine konur.
 */
export interface Personnel {
  /** Yaşayan personel (uçanlar dahil). */
  people: number;
  /** Uçuşta ya da kalkış sırasındaki mürettebat. */
  reserved: number;
  /** Konut kapasitesi. */
  capacity: number;
  /** Kayıpların yerine gelen personel birikimi. */
  recruit: number;
  /** İtfaiye merkezlerinin kadrosu (uçuşa çıkamaz; saniyede bir sayılır). */
  staff: number;
}

/** Kayıplar konut kapasitesine kadar bu hızla yerine konur (kişi/sn). */
const RECRUIT_RATE = 1 / 30;

export interface Bullet {
  pos: Vector3;
  prev: Vector3;
  vel: Vector3;
  life: number;
  team: number;
  /** Uçak kimliği; yapıdan atıldıysa -yapı kimliği. */
  ownerId: number;
  damage: number;
  caliber: Caliber;
  /** > 0: ömrü bitince patlar (kendini imha) — parçacık yarıçapı. */
  burstRadius: number;
  /** Yavaşlama sabiti k (1/m), uçaksavar mermisi; yoksa yavaşlamaz. */
  drag?: number;
  /** Yakınlık tapası: hedefin yanından geçerken patlar. */
  proximity: boolean;
  tracer: boolean;
  sourceName: string;
  /** Uçak sabit silahlarının mermi kuşağı (taret ve yer silahlarında yok). */
  belt?: BeltDef;
  /**
   * Uçaksavar mermisi (yalnız çizim için): bataryanın hangi yuvasından, yuvanın kaçıncı atışı (çok namlulu silahta hangi
   * namlu: structures.ts muzzleAt) ve atıldığı an (iz mermisi namlu ucundan çıkıp sim yoluna oturur).
   */
  mount?: number;
  shot?: number;
  born?: number;
}

export interface Rocket {
  def: RocketDef;
  pos: Vector3;
  vel: Vector3;
  burn: number;
  life: number;
  team: number;
  damage: number;
  blastRadius: number;
  sourceName: string;
  /** Atan kol (görev sonucu için; 0 = yok). */
  flightId: number;
  /** Gondoldan atılan küçük roket (ince iz; yalnız görüntü). */
  pod?: boolean;
}

export interface Bomb {
  id: number;
  pos: Vector3;
  vel: Vector3;
  team: number;
  ownerName: string;
  /** Atan kol (görev sonucu için; 0 = yok). */
  flightId: number;
  blastRadius: number;
  damage: number;
  mass: number;
}

export interface FlakShell {
  pos: Vector3;
  t: number;
  team: number;
  damage: number;
  radius: number;
  sourceName: string;
  /** Atan batarya (isabet ve düşürme sayacı). */
  structId: number | null;
}

/** Paraşütle atlayan mürettebat. */
export interface Parachute {
  id: number;
  pos: Vector3;
  vel: Vector3;
  team: number;
  name: string;
  /** Atladıktan sonra geçen süre (önce serbest düşüş, sonra paraşüt açılır). */
  t: number;
  /** Bu paraşütün temsil ettiği kişi sayısı (personel hesabı). */
  people: number;
}

export type SimEvent =
  /** spec ve team: patlayan uçağın türü ve tarafı (yılbaşı görünümünün özel patlaması, render/festiveFx.ts). */
  | { kind: 'airExplosion'; pos: Vector3; size: number; vel?: Vector3; spec?: string; team?: number }
  /**
   * Uçak parçalanması (çizim kendi modelini böler; 2026-11-21): havada infilakta bütün parçalar ayrılır, kanat koptuğunda
   * o kanat, gövde dağıldığında kuyruk. side: kopan kanat (+1 sol, −1 sağ; model ekseni +x sol kanat).
   */
  | { kind: 'breakup'; id: number; model: string; pos: Vector3; quat: Quaternion; vel: Vector3; mode: 'explode' | 'wing' | 'tail'; side: number; fire: boolean }
  | { kind: 'debris'; pos: Vector3; vel: Vector3; count: number; size: number; burning: boolean }
  | { kind: 'groundExplosion'; pos: Vector3; size: number }
  | { kind: 'crash'; pos: Vector3; spec?: string; team?: number }
  | { kind: 'flak'; pos: Vector3; size: number }
  | { kind: 'hit'; pos: Vector3 }
  | { kind: 'groundHit'; pos: Vector3; water: boolean }
  | { kind: 'rocket'; pos: Vector3; pod?: boolean }
  /** Güdümlü füze raydan ayrıldı; harp başlığı patladı (hit: bir uçağın yakınında). */
  | { kind: 'missileLaunch'; id: number; pos: Vector3; vel: Vector3 }
  | { kind: 'missileBurst'; pos: Vector3; vel: Vector3; hit: boolean }
  /** Uçak flare ya da chaff attı (decoys.ts). */
  | { kind: 'decoy'; flare: boolean; pos: Vector3; vel: Vector3 }
  | { kind: 'structureDestroyed'; id: number }
  /** Yılbaşı sürprizi (santa.ts): Noel Baba geldi, vuruldu (kıvılcım), hediye bıraktı, düşürüldü, sabah soluyor. */
  | { kind: 'santaArrive'; pos: Vector3 }
  | { kind: 'santaHit'; pos: Vector3 }
  | { kind: 'santaGift'; pos: Vector3; vel: Vector3 }
  | { kind: 'santaDown'; pos: Vector3; vel: Vector3 }
  | { kind: 'santaFade'; pos: Vector3; vel: Vector3 };

export interface LogEntry {
  time: number;
  /** Ekranda gösterilen an: gerçek oynanma süresi. Eski kayıtlarda yok. */
  played?: number;
  text: string;
  team: number | null;
  cat: LogCategory;
}

/** Görev paketindeki bir tip: kaç uçak, hangi yük ve mermi kuşağı. */
export interface LaunchGroup {
  specId: string;
  count: number;
  loadoutId?: string;
  belt?: BeltId;
  formation?: FormationType;
  roe?: Roe;
  /** Serbest yük düzeni (verilirse hazır yük yerine). */
  custom?: Loadout;
  /** Bu tipin kalkış yakıtı (iç deponun payı; planlayıcı tip başına en azı hesaplar). Yoksa planınki. */
  fuelFrac?: number;
  /**
   * Görev dağılımı: bu sayıda uçak görevin ikincil işine (önlemede bombardıman uçaklarına, eskortta yakın eskort,
   * taarruzda uçaksavar bastırma), kalanı birincil işine ayrı kollar olarak kalkar. Yoksa kol kendiliğinden dağıtır.
   */
  split?: number | null;
}

export interface PlacementCheck {
  ok: boolean;
  reason?: string;
  elevation: number;
}

const _d = new Vector3();
const _f = new Vector3();
const _v = new Vector3();
const _dir = new Vector3();
const _rt = new Vector3();
const _rs = new Vector3();
const _re = new Vector3();
const _gd = new Vector3();

function segmentHitsSphere(a: Vector3, b: Vector3, c: Vector3, r: number): boolean {
  _d.subVectors(b, a);
  _f.subVectors(a, c);
  const A = _d.lengthSq();
  const B = 2 * _f.dot(_d);
  const C = _f.lengthSq() - r * r;
  if (C <= 0) return true;
  if (A < 1e-9) return false;
  const disc = B * B - 4 * A * C;
  if (disc < 0) return false;
  const sq = Math.sqrt(disc);
  const t1 = (-B - sq) / (2 * A);
  const t2 = (-B + sq) / (2 * A);
  return (t1 >= 0 && t1 <= 1) || (t2 >= 0 && t2 <= 1);
}

export class World implements SimCtx {
  /**
   * @param seed harekâtın tohumu (çok oyunculu oyunda herkeste aynı). Verilmezse Math.random'dan: Math.random'ı tohumlayan
   *   başsız araçlar tekrarlanabilir kalır; oyun yeni harekâta kriptografik tohum verir (rng.ts freshSeed).
   */
  constructor(seed = Math.floor(Math.random() * 4294967296)) {
    this.seed = seed >>> 0;
    this.rng = new Rng(this.seed);
    noteWorld(this);
    // Her yeni dünya (yeni oyun, kayıt yükleme, senaryo) temiz araziyle başlar
    resetTerrainEdits();
  }

  /** Harekâtın tohumu (kayda yazılır). */
  readonly seed: number;
  /** Simülasyonun rastgele sayı üreteci (rng.ts): yalnız adımda ve komutta (run) çekilir; durumu kayda yazılır. */
  readonly rng: Rng;
  /** Kimlik sayaçları (uçak, kol, yapı, gövde, ekip; rng.ts SimIds; kayda yazılır). */
  ids: SimIds = newSimIds();

  /**
   * fn'i bu dünyanın simülasyon bağlamında çalıştırır: oyuncu komutu, harekât ve senaryo kurulumu, kayıt yükleme. İçinde
   * rastgelelik ve yeni kimlikler bu dünyadan gelir (rng.ts); adım (step) kendisi girer.
   */
  run<T>(fn: () => T): T {
    return inSim(this, fn);
  }

  /** Dönemli işlerin sayaçları ve mermi kimlikleri (kayıt: yüklenen dünya aynı anlarda çalışsın; save.ts). */
  timerState(): number[] {
    return [this.personnelTimer, this.slowTimer, this.observeTimer, this.nextBombId, this.nextPackageId, this.nextChuteId];
  }

  setTimerState(t: readonly number[]): void {
    if (t.length < 6 || t.some((x) => typeof x !== 'number' || !Number.isFinite(x))) return;
    [this.personnelTimer, this.slowTimer, this.observeTimer] = [t[0], t[1], t[2]];
    this.nextBombId = Math.max(this.nextBombId, t[3]);
    this.nextPackageId = Math.max(this.nextPackageId, t[4]);
    this.nextChuteId = Math.max(this.nextChuteId, t[5]);
  }

  time = 0;
  /** Oyunun gerçek oynanma süresi (sn). Hızlandırmadan etkilenmez, duraklatınca durur; simülasyon adımı dokunmaz, Game sayar. */
  playTime = 0;
  readonly teams: Team[] = [];
  readonly aircraft: Aircraft[] = [];
  readonly flights: FlightGroup[] = [];
  readonly structures: Structure[] = [];
  bullets: Bullet[] = [];
  rockets: Rocket[] = [];
  /** Havadaki güdümlü füzeler (missiles.ts). */
  missiles: Missile[] = [];
  /** Havadaki flare'ler ve chaff bulutları (decoys.ts). */
  decoys: Decoy[] = [];
  bombs: Bomb[] = [];
  parachutes: Parachute[] = [];
  /** Render katmanının tükettiği görsel olaylar. */
  events: SimEvent[] = [];
  readonly logs: LogEntry[] = [];
  readonly commanders: Commander[] = [];
  /** Oyuncunun tarafı. */
  playerTeam = 0;
  /** Personel kuralları (harekâtta açık; it dalaşı senaryolarında kapalı). */
  personnelEnabled = false;
  /** Bakım kuralından önceki kayıt yüklenince oyuncuya verilen bedava konut (kaydedilmez; game.ts bir kez söyler). */
  maintGift: MaintGift | null = null;
  /** Para kuralları (harekâtta açık). */
  economyEnabled = false;
  /** Oyuncunun adı (komutan) ve kampanya kurulumu (kayıt ve arayüz için). */
  playerName = '';
  /** Dünyanın kurulduğu harita (kurulmadan önce terrain.loadMap ile yüklenmiş olmalı). */
  mapId = MAP_ID;
  /** Haritanın büyüklüğü (kenar, m). */
  mapSize = MAP_SIZE;
  /** `mixed`: ülkesiz eski harekâtta oyuncu "Karışık devam et" dedi, ülkeye geçiş kayıt açılınca yeniden sorulmaz (nationSwitch.ts). */
  setup: { enemies: number; mixed?: boolean } | null = null;
  /** Harekâtın kazananı (haritada son kalan taraf); sürüyorsa null. */
  winner: number | null = null;
  /** Sandbox maç kuralları (yalnız sandbox harekâtında; yoksa null). */
  rules: WorldRules | null = null;
  /** Harekâtın kimliği (skor tablosu: aynı harekât yeniden yüklenince istatistik iki kez sayılmasın); senaryoda boş. */
  campaignId = '';
  /** Günlük görevlerin dinleyicisi (oyun bağlar, questTracker.ts; kayda yazılmaz). */
  quest: QuestSink | null = null;
  /** Yılbaşı sürprizi: gece gökte Noel Baba (santa.ts; kayda yazılmaz). */
  readonly santa = new SantaSky();
  private personnelTimer = 0;
  private flak: FlakShell[] = [];
  /** Havadaki flak mermileri (yalnız okumak için: durum özeti, stateHash.ts). */
  get flakShells(): readonly FlakShell[] {
    return this.flak;
  }
  private acById = new Map<number, Aircraft>();
  private nextBombId = 1;
  private missileSeq = 1;
  private nextPackageId = 1;
  /** Tekrarlanan görevler (standing.ts; kayda yazılır). */
  readonly standing: StandingOrder[] = [];
  nextStandingId = 1;
  /** Oyuncunun görev geçmişi (standing.ts; kayda yazılır). */
  readonly missionHistory: HistoryEntry[] = [];
  private nextChuteId = 1;
  private engageLogTimes = new Map<string, number>();
  private hitLogTimes = new Map<number, number>();
  private observeTimer = 0;
  private slowTimer = 0;
  /** Yapı adı sayaçları (kayıtla birlikte saklanır). */
  readonly nameCounters = new Map<string, number>();
  /** Şehir yolları (roads.ts) ve değişim sayacı (çizim bunu izler). */
  readonly roads: Road[] = [];
  roadVersion = 0;
  private nextRoadId = 1;
  /** Yol kümeleri önbelleği (roadVersion değişince yeniden). */
  private roadComp = { ver: -1, map: new Map<number, number>() };

  /** Yolun bağlı olduğu küme (roads.ts roadComponents). */
  roadComponent(id: number): number {
    if (this.roadComp.ver !== this.roadVersion) this.roadComp = { ver: this.roadVersion, map: roadComponents(this.roads) };
    return this.roadComp.map.get(id) ?? -1;
  }

  /** Yol kuralı (harekât): evler ancak bir yolun yanına kurulur. Senaryolarda kapalı. */
  roadRules = false;
  /**
   * Aciliyeti olmayan görevde uçak park yerinden taksiyle gelir (structures/taxi.ts). Harekâtta açık (campaign.ts, save.ts); menü arka
   * planında, senaryolarda, ölçümlerde ve video çekimlerinde kapalı: uçak eskisi gibi pist başında belirir. Kaydedilmez.
   */
  taxi = false;

  addTeam(name: string, color: string, initialTech: string[] = [], ai = false): Team {
    const t: Team = {
      id: this.teams.length, name, color, research: new Research(initialTech), intel: new TeamIntel(), flightCounter: 0, ai,
      personnel: { people: 0, reserved: 0, capacity: 0, recruit: 0, staff: 0 },
      money: 0, ledger: [], earned: 0, spent: 0, reserve: 0, eliminated: false, repairAcc: 0, lastStand: null, incomeAcc: 0, incomeHist: [], mineAcc: 0, houseAcc: 0, shopAcc: 0,
      kills: 0, peakFleet: 0, typeStats: {}, gunStock: {}, gunLoading: [], flow: {},
    };
    this.teams.push(t);
    this.bindTeam(t);
    return t;
  }

  /** Araştırmanın ödeme ve iade bağları (kurulumda; canlı anlık kayıttan kurulan dünyada yeniden: mp/liveSnap.ts). */
  bindTeam(t: Team): void {
    // Araştırma başlarken ödenir; iptalde kısmi iade
    t.research.payer = (node) => {
      const price = node.specId && SPECS[node.specId] ? aircraftPrice(SPECS[node.specId]) : undefined;
      const cost = researchCost(node, price);
      if (this.economyEnabled && cost > 0 && t.money - cost < t.reserve) return null;
      return this.pay(t.id, cost, `${L('Araştırma', 'Research')}: ${node.specId ? SPECS[node.specId]?.abbr ?? node.name : node.name}`, 'research') ? (this.economyEnabled ? cost : 0) : null;
    };
    t.research.refunder = (amount) => this.earn(t.id, amount, L('Araştırma iptali (iade)', 'Research cancelled (refund)'), 'refund');
  }

  // ------------------------------------------------------------------ ekonomi

  /** Para kuralları açık mı (harekât). Kapalıyken her şey ücretsizdir. */
  canAfford(team: number, cost: number): boolean {
    return !this.economyEnabled || (this.teams[team]?.money ?? 0) >= cost;
  }

  /** Öde: yetmezse false (hiçbir şey düşülmez). */
  pay(team: number, cost: number, reason: string, cat: MoneyCat): boolean {
    if (!this.economyEnabled || cost <= 0) return true;
    const t = this.teams[team];
    if (!t || t.money < cost) return false;
    t.money -= cost;
    t.spent += cost;
    t.flow[cat] = (t.flow[cat] ?? 0) + cost;
    this.record(t, -cost, reason);
    return true;
  }

  /**
   * merge: son 60 sn'de aynı nedenle yazılmış gelir satırı varsa ona eklenir ve satır en üste taşınır (art arda gelen küçük
   * ödemeler, araya giren maden geliri satırlarına rağmen tek satır kalsın).
   */
  earn(team: number, amount: number, reason: string, cat: MoneyCat, merge = false): void {
    if (!this.economyEnabled || amount <= 0) return;
    const t = this.teams[team];
    if (!t) return;
    this.credit(t, amount, cat);
    let row: LedgerEntry | undefined;
    for (let i = t.ledger.length - 1; merge && i >= 0 && this.time - t.ledger[i].time <= 60; i--) {
      const e = t.ledger[i];
      if (e.reason === reason && e.amount > 0) {
        row = t.ledger.splice(i, 1)[0];
        break;
      }
    }
    if (!row) {
      this.record(t, amount, reason);
      return;
    }
    row.amount += amount;
    row.time = this.time;
    row.played = this.playTime;
    t.ledger.push(row);
  }

  /**
   * Kasanın yenileneceği tutar (basic sandbox mode): harekâtın başında girilen para. 0 girildiyse oyunun olağan başlangıç parası,
   * tutarı bilinmeyen eski sandbox kaydında 100.000 kr (pencerenin varsayılanı). Yenilenemiyorsa null (sandbox değil, para kuralı
   * kapalı ya da taraf elendi).
   */
  refillTo(team: number): number | null {
    const t = this.teams[team];
    if (!t?.sandbox || !this.economyEnabled || t.eliminated) return null;
    return t.sandbox.money === undefined ? 100000 : t.sandbox.money || START_MONEY;
  }

  /**
   * Kasayı başlangıç tutarına tamamla; eklenen para döner (kasa zaten o kadarsa 0). Kazanç değildir: gelir tablosuna, son dakika
   * gelirine ve skorlara girmez, yalnız hesap hareketlerine tek satır yazılır.
   */
  refillMoney(team: number): number {
    const to = this.refillTo(team);
    const t = this.teams[team];
    if (to === null || t.money >= to) return 0;
    const add = to - t.money;
    t.money = to;
    this.record(t, add, L('Kasa yenilendi', 'Treasury refilled'));
    this.log(L(`Sandbox: kasa ${fmtMoney(to)} oldu.`, `Sandbox: treasury back to ${fmtMoney(to)}.`), team, 'info');
    return add;
  }

  /** Deftere yazmadan kasaya ekle (maden geliri her adımda akar; deftere toplu yazılır). */
  private credit(t: Team, amount: number, cat: MoneyCat): void {
    t.money += amount;
    t.earned += amount;
    t.incomeAcc += amount;
    t.flow[cat] = (t.flow[cat] ?? 0) + amount;
  }

  private record(t: Team, amount: number, reason: string): void {
    t.ledger.push({ time: this.time, played: this.playTime, amount, reason });
    if (t.ledger.length > 60) t.ledger.shift();
  }

  /** Saniyede bir: gelir kovası; maden geliri 30 sn'de bir tek satır olarak deftere; en büyük filo. */
  private tickIncome(): void {
    for (const t of this.teams) {
      const fleet = this.airbasesOf(t.id).reduce((n, b) => n + b.inventory.length, 0);
      if (fleet > t.peakFleet) t.peakFleet = fleet;
      t.incomeHist.push(t.incomeAcc);
      if (t.incomeHist.length > 60) t.incomeHist.shift();
      t.incomeAcc = 0;
      // Maden, ev ve dükkân geliri tek satır (defter üç satırla dolmasın)
      if (t.mineAcc + t.houseAcc + t.shopAcc >= 1 && Math.floor(this.time) % 30 === 0) {
        this.record(t, t.mineAcc + t.houseAcc + t.shopAcc, passiveIncomeName(t.mineAcc > 0, t.houseAcc > 0, t.shopAcc > 0));
        t.mineAcc = 0;
        t.houseAcc = 0;
        t.shopAcc = 0;
      }
      if (t.repairAcc >= 1 && Math.floor(this.time) % 30 === 0) {
        this.record(t, -Math.round(t.repairAcc), L('Onarım', 'Repairs'));
        t.repairAcc = 0;
      }
    }
  }

  /**
   * Harekât sonu: hava üssü kalmayan taraf LAST_STAND içinde yenisinin inşaatına başlamazsa (ya da hiç yapısı
   * kalmadıysa) elenir; haritada son kalan taraf kazanır.
   */
  private updateCampaign(): void {
    // Sandbox "sonsuz oyun": kimse elenmez, kazanan yok (üssünü kaybeden yenisini kurabilir)
    if (this.winner !== null || this.rules?.endless) return;
    for (const t of this.teams) {
      if (t.eliminated) continue;
      let base = false;
      let any = false;
      for (const s of this.structures) {
        if (s.team !== t.id || s.destroyed) continue;
        any = true;
        if (s.kind === 'airbase') {
          base = true;
          break;
        }
      }
      if (base) {
        if (t.lastStand !== null) {
          t.lastStand = null;
          this.log(L(`${t.name}: yeni hava üssü kuruluyor, harekâtta kalıyor`, `${t.name}: a new airbase is being built, still in the campaign`), null, 'info');
        }
        continue;
      }
      if (!any) {
        this.eliminate(t);
        continue;
      }
      if (t.lastStand === null) {
        t.lastStand = LAST_STAND;
        this.log(L(`${t.name}: son hava üssü yıkıldı! ${LAST_STAND / 60} dk içinde yeni üs kurulmazsa elenecek`, `${t.name}: last airbase destroyed! Out of the campaign unless a new base is built within ${LAST_STAND / 60} min`), null, 'defense');
      }
      t.lastStand -= 1;
      if (t.lastStand <= 0) this.eliminate(t);
    }
    const left = this.teams.filter((t) => !t.eliminated);
    if (left.length === 1 && this.teams.length > 1) {
      this.winner = left[0].id;
      this.log(L(`Harekât bitti: haritada son kalan ${left[0].name} kazandı!`, `Campaign over: ${left[0].name}, the last side standing, wins!`), null, 'info');
    }
  }

  /** Taraf elenir: kalan yapıları terk edilir, havadaki uçakları tarafsız ülkelere iner (gözaltı). */
  private eliminate(t: Team): void {
    t.eliminated = true;
    t.lastStand = null;
    t.reserve = 0;
    for (const s of this.structures) {
      if (s.team !== t.id || s.destroyed) continue;
      s.hp = 0;
      if (s.factory) {
        s.factory.queue.length = 0;
        s.factory.gunQueue.length = 0;
      }
    }
    let interned = 0;
    for (const ac of this.aircraft) {
      if (ac.team !== t.id || ac.status === 'dead' || ac.status === 'recovered') continue;
      this.destroyQuietly(ac);
      interned++;
    }
    this.log(L(`${t.name} harekâttan elendi`, `${t.name} is out of the campaign`) + (interned ? L(` (havadaki ${interned} uçağı tarafsız ülkelere indi)`, ` (its ${interned} airborne aircraft landed in neutral countries)`) : ''), null, 'info');
  }

  /** Son bir dakikadaki toplam gelir (kr/dk). */
  incomeRate(team: number): number {
    const t = this.teams[team];
    if (!t) return 0;
    let sum = 0;
    for (const v of t.incomeHist) sum += v;
    return sum;
  }

  /** Madenlerin şu anki toplam üretimi (kr/dk). */
  mineRate(team: number): number {
    let sum = 0;
    for (const s of this.structures) if (s.team === team && isMine(s.kind) && s.active) sum += this.mineOutput(s);
    return sum * 60;
  }

  /** Evlerin şu anki toplam geliri (kr/dk). */
  houseRate(team: number): number {
    let sum = 0;
    for (const s of this.structures) if (s.team === team && s.active) sum += this.houseOutput(s);
    return sum * 60;
  }

  /** Bir evin saniyelik geliri (ev değilse 0; hasar düşürür, yakındaki her park %10 artırır). */
  houseOutput(s: Structure): number {
    const r = HOUSE_INCOME[s.kind];
    return r ? (r / 60) * (0.3 + 0.7 * (s.hp / s.maxHp)) * (1 + PARK_BONUS * this.parksNear(s)) : 0;
  }

  /** Evin yakınındaki (PARK_RANGE) aynı tarafa ait bitmiş park sayısı. */
  parksNear(s: Structure): number {
    let n = 0;
    for (const p of this.structures) {
      if (p.kind === 'park' && p.team === s.team && p.active && dm.hypot2(p.pos.x - s.pos.x, p.pos.z - s.pos.z) <= PARK_RANGE) n++;
    }
    return n;
  }

  /**
   * Dükkânın müşterileri ve getirdikleri pay (SHOPS; 2026-12-17): menzildeki bitmiş evler, apartman APARTMENT_HOMES ev sayılır. Ev
   * aynı türden yalnız en yakın dükkâna sayılır; başkasına gidenler `taken`. `self` yoksa (x, z)'ye kurulacak dükkânın önizlemesi.
   */
  shopTrade(team: number, kind: StructureKind, x: number, z: number, self?: Structure): { homes: number; taken: number; bonus: number } {
    const { homes, taken } = this.shopHomes(team, kind, x, z, self);
    let units = 0;
    for (const h of homes) units += h.kind === 'apartment' ? APARTMENT_HOMES : 1;
    return { homes: homes.length, taken, bonus: Math.min(SHOP_CAP, units * (SHOPS[kind]?.perHome ?? 0)) };
  }

  /** shopTrade'in saydığı evler tek tek (yer seçerken haritada payları yazılır); `taken`: başka dükkâna gidenlerin sayısı. */
  shopHomes(team: number, kind: StructureKind, x: number, z: number, self?: Structure): { homes: Structure[]; taken: number } {
    const r = SHOPS[kind];
    const homes: Structure[] = [];
    let taken = 0;
    if (!r) return { homes, taken };
    const rivals = this.structures.filter((s) => s !== self && s.kind === kind && s.team === team && s.active);
    for (const h of this.structures) {
      if (h.team !== team || !h.def.population || !h.active) continue;
      const d = dm.hypot2(h.pos.x - x, h.pos.z - z);
      if (d > r.range) continue;
      const other = rivals.some((o) => {
        const e = dm.hypot2(h.pos.x - o.pos.x, h.pos.z - o.pos.z);
        return e < d || (e === d && !!self && o.id < self.id);
      });
      if (other) taken++;
      else homes.push(h);
    }
    return { homes, taken };
  }

  /** Bir dükkânın saniyelik geliri (dükkân değilse 0; hasar düşürür, çevresindeki evler artırır). */
  shopOutput(s: Structure, bonus = this.shopTrade(s.team, s.kind, s.pos.x, s.pos.z, s).bonus): number {
    const r = SHOPS[s.kind];
    return r ? (r.income / 60) * (0.3 + 0.7 * (s.hp / s.maxHp)) * (1 + bonus) : 0;
  }

  /** Dükkânların şu anki toplam geliri (kr/dk). */
  shopRate(team: number): number {
    let sum = 0;
    for (const s of this.structures) if (s.team === team && s.active && SHOPS[s.kind]) sum += this.shopOutput(s);
    return sum * 60;
  }

  /** Bir madenin saniyelik geliri (hasar üretimi düşürür). */
  mineOutput(s: Structure): number {
    return MINE_RATE * (s.kind === 'deepmine' ? DEEP_MINE_GAIN : 1) * s.richness * (0.3 + 0.7 * (s.hp / s.maxHp));
  }

  /**
   * İnşaat maliyeti: her yeni maden öncekilerden %30 pahalı (sınırsız kartopu olmasın; iki tür birlikte sayılır). Hava üssü kalmamış taraf yenisini
   * yarı fiyatına kurar: üs başlangıç parasından pahalı, son üssünü kaybeden yoksa toparlanamıyordu.
   */
  structureCost(team: number, kind: StructureKind): number {
    const base = STRUCTURE_COST[kind];
    if (kind === 'airbase') {
      const has = this.structures.some((s) => s.team === team && s.kind === 'airbase' && !s.destroyed);
      return has ? base : Math.round(base / 2 / 50) * 50;
    }
    if (!isMine(kind)) return base;
    const n = this.structures.filter((s) => s.team === team && isMine(s.kind) && !s.destroyed).length;
    return Math.round((base * (1 + 0.3 * n)) / 50) * 50;
  }

  /** Fabrikaya uçak siparişi: fiyatı peşin ödenir. */
  orderAircraft(s: Structure, specId: string): boolean {
    const f = s.factory;
    const spec = SPECS[specId];
    if (!f || !spec || f.queue.length >= QUEUE_MAX || !this.canProduce(s.team, specId)) return false;
    // Her uçak bir bakım personeli ister: boşta kimse yoksa sipariş alınmaz
    if (this.crewFree(s.team) < MAINT_CREW) return false;
    const price = aircraftPrice(spec);
    if (!this.pay(s.team, price, `${L('Üretim', 'Production')}: ${spec.abbr}`, 'aircraft')) return false;
    f.enqueue(specId, this.economyEnabled ? price : 0);
    return true;
  }

  /**
   * Top tarafın üretim listesinde mi: ülkesinin ağacında (hava savunmasının ülke ağaçları, 2026-12-23) ya da ağaçlardan önceki kayıtta
   * araştırılmış başka ülkenin topu (araştırılan alınmaz). Ülkesiz tarafta hepsi.
   */
  gunListed(team: number, gun: AAWeaponId): boolean {
    const t = this.teams[team];
    if (!t) return false;
    if (aaInNation(t.nation, gun)) return true;
    const node = AA_WEAPONS[gun].requires;
    return !!node && t.research.has(node);
  }

  /**
   * Füzeli araçların sayısı ve sınırı (2027-01-02, kullanıcıyla kararlaştırıldı): bataryalarda, depoda ve bantlarda olanlar; sağlam her hava
   * üssü için `MISSILE_VEHICLES_PER_BASE`. Yalnız sipariş anında bakılır: üs kaybeden elindekini kullanır. Sandbox'ta sınır yok.
   */
  missileVehicles(team: number): { n: number; max: number } {
    let n = 0;
    let bases = 0;
    for (const s of this.structures) {
      if (s.team !== team || s.destroyed) continue;
      if (s.airbase) bases++;
      if (s.aa) for (const m of s.aa.mounts) if (AA_WEAPONS[m.weapon].missile) n++;
      if (s.factory) for (const q of s.factory.gunQueue) if (AA_WEAPONS[q.gun].missile) n++;
    }
    const stock = this.teams[team].gunStock;
    for (const id of Object.keys(stock) as AAWeaponId[]) if (AA_WEAPONS[id]?.missile) n += stock[id] ?? 0;
    return { n, max: this.teams[team].sandbox ? Infinity : bases * MISSILE_VEHICLES_PER_BASE };
  }

  /** Fabrikaya top siparişi: fiyatı peşin ödenir, top ayrı bantta üretilip depoya girer. */
  orderGun(s: Structure, gun: AAWeaponId): boolean {
    const f = s.factory;
    if (AA_WEAPONS[gun].missile) {
      const c = this.missileVehicles(s.team);
      if (c.n >= c.max) return false;
    }
    if (!f || f.gunQueue.length >= QUEUE_MAX || !this.gunListed(s.team, gun) || !this.teams[s.team].research.has(AA_WEAPONS[gun].requires ?? undefined)) return false;
    const price = AA_WEAPONS[gun].cost;
    if (!this.pay(s.team, price, `${L('Üretim', 'Production')}: ${AA_WEAPONS[gun].name}`, 'gun')) return false;
    f.gunQueue.push({ gun, progress: 0, paid: this.economyEnabled ? price : 0 });
    return true;
  }

  /** Bu topun en son siparişini iptal et; kalan kısmı iade edilir. */
  cancelGun(s: Structure, gun: AAWeaponId): void {
    const f = s.factory;
    if (!f) return;
    for (let i = f.gunQueue.length - 1; i >= 0; i--) {
      if (f.gunQueue[i].gun !== gun) continue;
      const it = f.gunQueue[i];
      f.gunQueue.splice(i, 1);
      if (it.paid > 0) this.earn(s.team, Math.round(it.paid * (1 - it.progress)), `${L('Sipariş iptali', 'Order cancelled')}: ${AA_WEAPONS[gun].name}`, 'refund');
      return;
    }
  }

  /** Depodaki topu bataryanın yuvasına tak; çıkan top depoya döner. */
  installGun(s: Structure, slot: number, gun: AAWeaponId): boolean {
    const aa = s.aa;
    const stock = this.teams[s.team].gunStock;
    if (!aa || !s.active || (stock[gun] ?? 0) <= 0 || slot < 0 || slot >= aa.maxMounts) return false;
    const out = aa.mountAt(slot);
    if (out?.weapon === gun) return false;
    // Mühimmatı sınırlı araç depoya eksiğiyle döner ve orada dolar: söküp takmak rampayı doldurmaz
    const t = this.teams[s.team];
    const short = out ? AASite.refillTime(out) : 0;
    const empty = !!out?.empty;
    const load = this.nextLoad(s.team, gun);
    t.gunLoading = t.gunLoading.filter((e) => e !== load && e.full > this.time);
    stock[gun] = (stock[gun] ?? 0) - 1;
    const old = aa.placeGun(slot, gun);
    if (load) AASite.setLoad(aa.mountAt(slot)!, load.full - this.time, load.empty);
    if (old) {
      stock[old] = (stock[old] ?? 0) + 1;
      if (short > 0) t.gunLoading.push({ gun: old, full: this.time + short, empty });
    }
    return true;
  }

  /** Depodan takılacak araç: dolu bir tane varsa null (dolu takılır), yoksa en çok dolmuş olanın kaydı. */
  private nextLoad(team: number, gun: AAWeaponId): Team['gunLoading'][number] | null {
    const t = this.teams[team];
    let n = 0;
    let best: Team['gunLoading'][number] | null = null;
    for (const e of t.gunLoading) {
      if (e.gun !== gun || e.full <= this.time) continue;
      n++;
      if (!best || e.full < best.full) best = e;
    }
    return n < (t.gunStock[gun] ?? 0) ? null : best;
  }

  /** Depodan takılacak aracın mühimmatının dolmasına kalan süre (sn; dolu bir tane varsa ve sınırsız mühimmatlı topta 0). */
  gunLoadLeft(team: number, gun: AAWeaponId): number {
    const e = this.nextLoad(team, gun);
    return e ? e.full - this.time : 0;
  }

  /** Fabrika kuyruğundan çıkar: başlamamış sipariş tam, başlamış olan kalan kısmı kadar iade edilir. */
  cancelOrder(s: Structure, index: number): void {
    const f = s.factory;
    const item = f?.queue[index];
    if (!f || !item) return;
    f.queue.splice(index, 1);
    if (item.paid > 0) this.earn(s.team, Math.round(item.paid * (1 - item.progress)), `${L('Sipariş iptali', 'Order cancelled')}: ${SPECS[item.specId]?.abbr ?? ''}`, 'refund');
  }

  /** Üs tesisi inşaatı (ücretli). */
  startBaseUpgrade(base: Airbase, key: BaseUpgrade): boolean {
    if (base.job || base.upgrades.has(key) || !base.s.active) return false;
    if (!this.pay(base.s.team, BASE_UPGRADE_COST[key], `${L('Üs tesisi', 'Base facility')}: ${BASE_UPGRADES[key].name}`, 'facility')) return false;
    return base.startUpgrade(key);
  }

  /** Uçaksavar bataryasında kurulum/yükseltme (ücretli). */
  startAAJob(s: Structure, key: string): boolean {
    const aa = s.aa;
    if (!aa) return false;
    const research = this.teams[s.team].research;
    const opt = aa.options(research).find((o) => o.key === key);
    if (!opt || !opt.enabled) return false;
    if (!this.pay(s.team, opt.cost, `${s.name}: ${opt.label}`, 'facility')) return false;
    return aa.start(key, research);
  }

  // ------------------------------------------------------------------ pazar

  /** Uluslararası pazar: tarafsız ülkelerin uçak teklifleri (oyuncu alır ve satar). */
  readonly market = { offers: [] as MarketOffer[], nextRefresh: 0, nextId: 1 };

  private updateMarket(): void {
    const m = this.market;
    if (!MARKET_ON || !this.economyEnabled || this.time < m.nextRefresh) return;
    m.nextRefresh = this.time + 240;
    m.offers = m.offers.filter((o) => o.count > 0 && o.expires > this.time);
    // Pazar herkese ortak: dönemi ilk insan tarafın araştırmasından (tek oyunculuda oyuncu). world.playerTeam değil: çok oyunculuda
    // her istemcide başka taraftır, teklifler istemciden istemciye ayrılırdı
    const me = this.teams.find((t) => !t.ai) ?? this.teams[this.playerTeam];
    if (!me) return;
    // Oyuncunun dönemine yakın uçaklar: açtığı en yeni uçağın yılı + 2'ye kadar
    let era = 1938;
    for (const s of SPEC_LIST) if (me.research.hasAircraft(s.id)) era = Math.max(era, s.year);
    // Yalnız araştırma ağacındaki uçaklar; ülkesiz (karışık) tarafa ülke ağaçlarının yeni uçakları gelmez (pazar canlıdaki gibi)
    const pool = SPEC_LIST.filter((s) => {
      const n = TECH_BY_ID[`ac_${s.id}`];
      return s.playable && s.year <= era + 2 && !!n && (!!me.nation || !n.fresh);
    });
    while (m.offers.length < 5 && pool.length) {
      const spec = pool[Math.floor(rnd() * pool.length)];
      if (m.offers.some((o) => o.specId === spec.id)) {
        if (pool.length <= m.offers.length) break;
        continue;
      }
      const own = me.research.hasAircraft(spec.id);
      const price = aircraftPrice(spec) * (own ? 1.15 : 1.55) * rand(0.9, 1.12);
      m.offers.push({
        id: m.nextId++, specId: spec.id, count: spec.role === 'bomber' ? 1 + Math.floor(rnd() * 2) : 1 + Math.floor(rnd() * 4),
        unitPrice: Math.round(price / 50) * 50, seller: SELLERS[Math.floor(rnd() * SELLERS.length)],
        expires: this.time + 480 + rnd() * 480,
      });
    }
  }

  /** Pazardan satın al: uçak seçilen üssün hangarına teslim edilir. */
  buyOffer(team: number, offerId: number, base: Airbase, n = 1): string | null {
    const o = this.market.offers.find((x) => x.id === offerId);
    if (!o || o.count <= 0) return L('Teklif kalmadı', 'Offer no longer available');
    n = Math.min(n, o.count, base.freeSlots);
    if (n <= 0) return L('Üssün hangarında yer yok', 'No room in the base hangar');
    // Her uçak bir bakım personeli ister: boştakiler kadar alınır
    const crew = Math.floor(this.crewFree(team) / MAINT_CREW);
    if (crew <= 0) return L('Bakım personeli yetmiyor: her uçak 1 kişi ister (ev kur)', 'Not enough ground crew: each aircraft needs 1 person (build houses)');
    n = Math.min(n, crew);
    const spec = SPECS[o.specId];
    if (!this.pay(team, o.unitPrice * n, `${L('Pazardan alım', 'Market purchase')}: ${n} × ${spec.abbr} (${o.seller})`, 'market')) return L('Para yetmiyor', 'Not enough money');
    o.count -= n;
    for (let i = 0; i < n; i++) base.addAirframe(newAirframe(o.specId, team));
    this.log(L(`${o.seller}: ${n} × ${spec.name} satın alındı, ${base.s.name} hangarına teslim edildi`, `${o.seller}: ${n} × ${spec.name} bought, delivered to the ${base.s.name} hangar`), team, 'build');
    return null;
  }

  /** Hangardaki hazır bir uçağı pazara sat. */
  sellAirframe(base: Airbase, af: Airframe): boolean {
    if (af.status !== 'ready' || !base.inventory.includes(af)) return false;
    const spec = SPECS[af.specId];
    base.removeAirframe(af);
    this.earn(base.s.team, Math.round(aircraftPrice(spec) * SELL_RATE * (1 - af.wear * 0.3)), `${L('Satış', 'Sale')}: ${spec.abbr}`, 'refund');
    this.log(L(`${base.s.name}: ${spec.name} pazarda satıldı`, `${base.s.name}: ${spec.name} sold on the market`), base.s.team, 'build');
    return true;
  }

  /**
   * Üretim menüsünden satış ya da parçalama (2026-11-27): türün hangarda hazır duran bir uçağı (o türden en çok hazır uçağı olan
   * üsten, en yıpranmışı) elden çıkar, üretim maliyetinin üçte biri döner. Havadaki, kalkıştaki ve bandaki uçaklara dokunulmaz;
   * bakım personeli kendiliğinden boşa çıkar. Hasar ve yıpranma fiyatı değiştirmez.
   */
  disposeAircraft(team: number, specId: string): boolean {
    let base: Airbase | null = null;
    let most = 0;
    for (const b of this.airbasesOf(team)) {
      const n = b.inventory.filter((x) => x.specId === specId && x.status === 'ready').length;
      if (n > most) [base, most] = [b, n];
    }
    if (!base) return false;
    let af: Airframe | null = null;
    for (const x of base.inventory) if (x.specId === specId && x.status === 'ready' && (!af || x.wear > af.wear)) af = x;
    if (!af) return false;
    const spec = SPECS[specId];
    base.removeAirframe(af);
    this.earn(team, disposeRefund(spec), `${L('Satış', 'Sale')}: ${spec.abbr}`, 'refund');
    this.log(L(`${base.s.name}: ${spec.name} satıldı`, `${base.s.name}: ${spec.name} sold`), team, 'build');
    return true;
  }

  /**
   * Depodaki bir uçaksavar topunu sat (2026-12-01, oyuncu önerisi: "30 M2 Browning depoda boşta duruyor"). Yalnız depodaki
   * toplar: bataryaya takılı olanlara dokunulmaz. Üretim bedelinin üçte biri döner.
   */
  disposeGun(team: number, gun: AAWeaponId): boolean {
    const stock = this.teams[team].gunStock;
    if ((stock[gun] ?? 0) <= 0) return false;
    stock[gun] = (stock[gun] ?? 0) - 1;
    // Mühimmatı en eksik olan satılır
    const t = this.teams[team];
    t.gunLoading = t.gunLoading.filter((e) => e.full > this.time);
    let dry = -1;
    t.gunLoading.forEach((e, i) => {
      if (e.gun === gun && (dry < 0 || e.full > t.gunLoading[dry].full)) dry = i;
    });
    if (dry >= 0) t.gunLoading.splice(dry, 1);
    const w = AA_WEAPONS[gun];
    this.earn(team, gunRefund(w.cost), `${L('Satış', 'Sale')}: ${w.short}`, 'refund');
    return true;
  }

  // ------------------------------------------------------------------ personel

  /** Bu tarafta personel kuralı işliyor mu (harekâtta açık; sandbox anahtarı yalnız oyuncunun tarafında kaldırır, botlarda hep açık). */
  personnelOn(team: number): boolean {
    return this.personnelEnabled && !this.teams[team]?.sandbox?.noCrew;
  }

  /** Kalkabilecek boş mürettebat (personel kuralları kapalıysa sınırsız): uçanlar, itfaiye kadrosu ve bakımcılar düşer. */
  crewFree(team: number): number {
    if (!this.personnelOn(team)) return Infinity;
    const p = this.teams[team].personnel;
    return Math.max(0, Math.floor(p.people - p.reserved - p.staff - this.maintOf(team)));
  }

  /**
   * Bakım personeli: tarafın hangarlarındaki (havadakiler dahil) ve fabrika bantlarındaki her uçak için MAINT_CREW kişi.
   * Her seferinde sayılır: uçak düşünce, satılınca ya da sipariş iptal edilince kişi hemen boşa çıkar. Kuraldan önceki
   * kayıtların uçakları (noMaint) saymaz.
   */
  maintOf(team: number): number {
    if (!this.personnelOn(team)) return 0;
    let n = 0;
    for (const s of this.structures) {
      if (s.team !== team) continue;
      if (s.airbase) for (const af of s.airbase.inventory) if (!af.noMaint) n++;
      if (s.factory) for (const q of s.factory.queue) if (!q.noMaint) n++;
    }
    return n * MAINT_CREW;
  }

  /** Bu fabrikaya uçak siparişi verilemiyorsa nedeni (bant dolu, bakım personeli ya da para yetmiyor). */
  orderBlock(s: Structure, specId: string): string | null {
    const f = s.factory;
    const spec = SPECS[specId];
    if (!f || !spec) return L('Fabrika yok', 'No factory');
    if (!this.canProduce(s.team, specId)) return L('Bu uçak artık ülkenin ağacında değil', 'This aircraft is no longer in your nation’s tree');
    if (f.queue.length >= QUEUE_MAX) return L('Bantta yer yok', 'The line is full');
    if (this.crewFree(s.team) < MAINT_CREW) {
      return L(`Bakım personeli yetmiyor: her uçak ${MAINT_CREW} kişi ister, boşta kimse yok (ev kur)`, `Not enough ground crew: each aircraft needs ${MAINT_CREW}, nobody is free (build houses)`);
    }
    if (!this.canAfford(s.team, aircraftPrice(spec))) return L('Para yetmiyor', 'Not enough money');
    return null;
  }

  /**
   * Taraf bu uçağı üretebilir mi: ülkeli tarafta yalnız kendi ülkesinin uçağı (ülkeye geçen eski harekâtın yabancı uçakları uçar
   * ama üretilmez; nationSwitch.ts), ülkesiz tarafta ülke ağaçlarının yeni uçakları değil.
   */
  canProduce(team: number, specId: string): boolean {
    const t = this.teams[team];
    const node = TECH_BY_ID[`ac_${specId}`];
    return !!t && (!node || techVisible(node, t.nation)) && inNation(t.nation, specId);
  }

  /** İtfaiye kadrosunu yeniden say (kuruluş, yükseltme ve yıkımdan hemen sonra da çağrılır). */
  countStaff(team: number): void {
    let n = 0;
    for (const s of this.structures) if (s.team === team && s.fire && !s.destroyed) n += s.fire.reserved;
    this.teams[team].personnel.staff = n;
  }

  /**
   * Bu yapıyı itfaiye mi onarır: ekip giden bir tür, yola bağlı ve kendi tarafının çalışan bir merkezinin alanında, o
   * merkezle aynı yol kümesinde. Merkezin kendisini kendi ekibi onarır.
   */
  fireCovers(s: Structure): boolean {
    if (s.fire) return true;
    if (fireCrewFor(this, s) <= 0) return false;
    for (const o of this.structures) if (o.fire && stationReaches(this, o, s)) return true;
    return false;
  }

  /**
   * Kadronun nüfusla karşılanan oranı (0–1): evler yıkılıp uçmayan kişi sayısı itfaiye kadrosunun altına düşerse merkezler
   * o oranda az ekip çıkarır.
   */
  staffRatio(team: number): number {
    if (!this.personnelOn(team)) return 1;
    const p = this.teams[team]?.personnel;
    if (!p || p.staff <= 0) return 1;
    return Math.max(0, Math.min(1, (p.people - p.reserved) / p.staff));
  }

  /** İtfaiye merkezini bir seviye yükselt: bedeli peşin, 2 boşta personel ister. Olmuyorsa nedeni döner. */
  fireUpgradeBlock(s: Structure): string | null {
    const f = s.fire;
    if (!f || !s.active) return L('Merkez hazır değil', 'The station is not ready');
    if (f.job) return L('Yükseltme sürüyor', 'Upgrade under way');
    if (f.level >= 3) return L('En yüksek seviyede', 'Already at the top level');
    if (this.personnelEnabled && this.crewFree(s.team) < FIRE_UPGRADE_STAFF) return L(`${FIRE_UPGRADE_STAFF} boşta personel gerekir (ev kur)`, `Needs ${FIRE_UPGRADE_STAFF} free personnel (build houses)`);
    const cost = FIRE_UPGRADE_COST[f.level + 1];
    if (!this.canAfford(s.team, cost)) return `${L('Para yetmiyor', 'Not enough money')} (${fmtMoney(cost)})`;
    return null;
  }

  /**
   * Maden ocağını derin ocağa çevirmenin bedeli (2027-01-02): iki ocağın fiyat farkı; kuruluş fiyatı gibi, öteki ocakların her biri için
   * %30 artar.
   */
  deepenCost(team: number): number {
    if (!this.economyEnabled) return 0;
    const others = this.structures.filter((s) => s.team === team && isMine(s.kind) && !s.destroyed).length - 1;
    return Math.round(((STRUCTURE_COST.deepmine - STRUCTURE_COST.mine) * (1 + 0.3 * Math.max(0, others))) / 50) * 50;
  }

  /**
   * Maden ocağı derin ocağa çevrilebilir mi (2027-01-02, kullanıcı: "ya sıfırdan kuruyoruz ya da olan bir maden ocağını seviye
   * atlatıyoruz"). Olmuyorsa nedeni döner; yeri deepenPlace bulur.
   */
  deepenBlock(s: Structure): string | null {
    const def = STRUCTURE_DEFS.deepmine;
    if (s.kind !== 'mine' || !s.active) return L('Ocak hazır değil', 'The mine is not ready');
    if (s.deepen) return L('Çalışma sürüyor', 'Work is under way');
    if (def.requires && !this.teams[s.team].research.has(def.requires)) return `${L('Araştırma gerekli', 'Research required')}: ${TECH_BY_ID[def.requires].name}`;
    const place = this.deepenPlace(s);
    if ('reason' in place) return place.reason;
    const cost = this.deepenCost(s.team);
    if (!this.canAfford(s.team, cost)) return `${L('Para yetmiyor', 'Not enough money')} (${fmtMoney(cost)})`;
    return null;
  }

  /**
   * Derin ocağın bu ocağın yerinde oturacağı nokta; sığmıyorsa nedeni. Derin ocak daha geniş (160 × 124 m): bitişik yapıdan ve yanından
   * geçen yoldan en çok 12 m öteye kayar. Yine de bitişik yapıyla kenarları biraz örtüşebilir (yan yana kurulan iki ocakta olduğu gibi);
   * ocağa gelen yolun ucu kapısının içinde kalabilir, içinden geçen yol kalamaz.
   */
  deepenPlace(s: Structure): { x: number; z: number } | { reason: string } {
    const def = STRUCTURE_DEFS.deepmine;
    const SHIFT = 12;
    const wide = `${Math.round(def.halfW * 2)} × ${Math.round(def.halfL * 2)} m`;
    const reach = { ...def, halfW: def.halfW + SHIFT, halfL: def.halfL + SHIFT };
    const near = this.structures.filter((o) => o !== s && !o.destroyed && footprintOverlap(s, o, reach) > 0);
    const roads = this.roads.filter((r) => roadHitsRect(r, s.pos.x, s.pos.z, reach.halfW, reach.halfL, s.heading, ROAD_VERGE));
    const fits = (x: number, z: number) => {
      const st = footprintStats(x, z, def.halfW, def.halfL, s.heading, BUILD_WET);
      return st.max - st.min <= def.maxRelief;
    };
    const fx = dm.sin(s.heading);
    const fz = -dm.cos(s.heading);
    const spots: { x: number; z: number; score: number }[] = [];
    let reason = L('Çevresi çok engebeli', 'The ground around it is too uneven');
    const free = !near.length && !roads.length;
    for (let u = -SHIFT; u <= SHIFT; u += 4) {
      for (let v = -SHIFT; v <= SHIFT; v += 4) {
        if (free && (u || v)) continue;
        const x = s.pos.x + fx * u - fz * v;
        const z = s.pos.z + fz * u + fx * v;
        let score = dm.hypot2(u, v) * 0.25;
        let block = '';
        for (const o of near) {
          const over = footprintOverlap(s, o, def, x, z);
          if (over > (o.def.category === 'city' ? 12 : 24)) block = L(`${o.name} çok yakın: derin ocak ${wide} yer ister`, `${o.name} is too close: a deep mine needs ${wide}`);
          score += over;
        }
        for (const r of roads) {
          const run = roadInRect(r, x, z, def.halfW, def.halfL, s.heading, ROAD_VERGE - 0.5);
          if (run.length > (run.end ? 16 : 0)) block ||= L(`Yanından geçen yol engelliyor: derin ocak ${wide} yer ister`, `The road beside it is in the way: a deep mine needs ${wide}`);
          score += run.length * 3;
        }
        if (block) {
          if (!u && !v) reason = block;
        } else spots.push({ x, z, score });
      }
    }
    spots.sort((a, b) => a.score - b.score);
    const spot = spots.find((p) => fits(p.x, p.z));
    return spot ? { x: spot.x, z: spot.z } : { reason };
  }

  /** Derinleştirmeyi başlat: bedeli peşin, ocak o sırada çalışmayı sürdürür. */
  startDeepen(s: Structure): boolean {
    if (this.deepenBlock(s)) return false;
    if (!this.pay(s.team, this.deepenCost(s.team), `${s.name}: ${L('derin ocağa çevirme', 'conversion to a deep mine')}`, 'build')) return false;
    s.deepen = { left: DEEPEN_TIME, total: DEEPEN_TIME };
    this.log(L(`${s.name}: derin ocağa çevriliyor (${DEEPEN_TIME} sn)`, `${s.name}: being turned into a deep mine (${DEEPEN_TIME} s)`), s.team, 'build');
    return true;
  }

  /** Derinleştirme bitti: aynı yapı derin ocak olur. Damarı o yerde kurulacak derin ocağınki, eskisinden kötü çıkmaz. */
  private finishDeepen(s: Structure): void {
    const old = s.name;
    s.deepen = null;
    s.richness = Math.max(s.richness, deepRichness(s.pos.x, s.pos.z));
    const place = this.deepenPlace(s);
    if (!('reason' in place)) s.pos.set(place.x, s.pos.y, place.z);
    s.turnInto('deepmine');
    s.name = this.structureName(s.team, 'deepmine');
    flattenStructure(s.kind, s.pos.x, s.pos.z, s.heading, s.pos.y);
    this.clearRuinsUnder(s);
    this.log(L(`${old} derin ocak oldu: ${s.name}, damar ${lower(richnessName(s.richness))}`, `${old} is now a deep mine: ${s.name}, vein ${lower(richnessName(s.richness))}`), s.team, 'build');
  }

  startFireUpgrade(s: Structure): boolean {
    const f = s.fire;
    if (!f || this.fireUpgradeBlock(s)) return false;
    if (!this.pay(s.team, FIRE_UPGRADE_COST[f.level + 1], `${s.name}: ${L(`${f.level + 1}. seviye`, `level ${f.level + 1}`)}`, 'facility')) return false;
    f.job = { left: FIRE_UPGRADE_TIME, total: FIRE_UPGRADE_TIME };
    this.countStaff(s.team);
    return true;
  }

  /** Konut kapasitesi ve kayıp yerine gelenler (saniyede bir). */
  private updatePersonnel(dt: number): void {
    for (const t of this.teams) {
      const p = t.personnel;
      let cap = 0;
      for (const s of this.structures) if (s.team === t.id && s.active) cap += s.def.population ?? 0;
      this.countStaff(t.id);
      // Yeni konut tamamlanınca sakinleri hemen gelir; yıkılınca uçmayanlar ayrılır
      if (cap > p.capacity) p.people += cap - p.capacity;
      p.capacity = cap;
      if (p.people < cap) {
        p.recruit += dt * RECRUIT_RATE;
        while (p.recruit >= 1 && p.people < cap) {
          p.people++;
          p.recruit--;
        }
      } else p.recruit = 0;
      if (p.people > Math.max(cap, p.reserved)) p.people = Math.max(cap, p.reserved);
    }
  }

  /** Uçağın mürettebatını havuza bırak; kaybedildiyse kişiler düşer (kurtulanlar sonra geri eklenir). */
  private releaseCrew(ac: Aircraft, lost: boolean): void {
    if (ac.crew <= 0 || ac.crewReleased) return;
    ac.crewReleased = true;
    const p = this.teams[ac.team]?.personnel;
    if (!p) return;
    p.reserved = Math.max(0, p.reserved - ac.crew);
    if (lost) {
      p.people = Math.max(0, p.people - ac.crew);
      ac.crewLost = ac.crew;
    }
  }

  /** Kurtulan mürettebat kendi bölgesindeyse personele döner. */
  private crewSurvives(team: number, x: number, z: number, n: number): boolean {
    const home = this.structures.some((s) => s.team === team && !s.destroyed && dm.hypot2(s.pos.x - x, s.pos.z - z) < TERRITORY);
    if (home && n > 0 && this.personnelEnabled) this.teams[team].personnel.people += n;
    return home;
  }

  // ------------------------------------------------------------------ görev sonuçları

  /** Günlük görevlere not (dinleyici yoksa hiçbir şey yapmaz). */
  noteQuest(team: number, note: QuestNote): void {
    this.quest?.(team, note);
  }

  /** Biten görevlerin raporları (en yeni sonda). */
  readonly missionReports: MissionReport[] = [];
  /** Taraf ve görev türüne göre sonuç sayıları. */
  readonly missionTally = new Map<string, { success: number; fail: number; none: number }>();

  /** Kol görevini bitirdi: sonucu değerlendir, başarıdaysa ödülü öde, raporla. */
  finishMission(fl: FlightGroup): void {
    if (fl.stats.result) return;
    const r = evaluateMission(this, fl);
    fl.stats.result = r.outcome;
    const key = `${fl.team}:${fl.plan.type}`;
    const tally = this.missionTally.get(key) ?? { success: 0, fail: 0, none: 0 };
    tally[r.outcome]++;
    this.missionTally.set(key, tally);
    if (this.quest) {
      const p = fl.plan;
      const t = p.targetStructureId !== null ? this.structureById(p.targetStructureId) : undefined;
      const escorted = fl.escorted || this.flights.some((f) => f.escortOf === fl);
      this.noteQuest(fl.team, {
        k: 'mission', type: p.type, outcome: r.outcome, lowLevel: p.lowLevel, escorted, destroyed: !!t && t.destroyed && fl.stats.targetDamage > 0, struckAt: fl.struckAt,
      });
    }
    if (r.outcome === 'success' && fl.sortie && fl.plan.type !== 'escort') fl.sortie.success = true;
    if (r.outcome === 'success' && r.reward > 0) this.earn(fl.team, r.reward, `${L('Görev başarılı', 'Mission success')}: ${MISSION_NAMES[fl.plan.type]} (${fl.name})`, 'mission');
    const icon = r.outcome === 'success' ? '✓' : r.outcome === 'fail' ? '✗' : '–';
    const word = r.outcome === 'success' ? L('başarılı', 'succeeded') : r.outcome === 'fail' ? L('başarısız', 'failed') : L('sonuçsuz', 'inconclusive');
    const money = r.outcome === 'success' && r.reward > 0 && this.economyEnabled ? ` (+${fmtMoney(r.reward)})` : '';
    this.log(`${icon} ${fl.name} · ${MISSION_NAMES[fl.plan.type]} ${word}: ${r.reason}${money}`, fl.team, 'ops');
    const types = [...new Set(fl.members.map((m) => m.spec.abbr))].join(', ');
    this.missionReports.push({
      id: (this.missionReports[this.missionReports.length - 1]?.id ?? 0) + 1, team: fl.team, flight: fl.name, type: fl.plan.type, outcome: r.outcome, reason: r.reason,
      reward: this.economyEnabled ? r.reward : 0, time: this.time, played: this.playTime, aircraft: `${fl.expected} × ${types}`,
    });
    if (this.missionReports.length > 60) this.missionReports.shift();
  }

  /** Bir yapı için verilen halkada uygun yer (senaryo kurulumu ve yapay zekâ inşaatı). */
  /**
   * Uygun yer ara (free: para ve inşaat sırası sorulmaz; harekât başlangıç yapıları için). avoid: istenmeyen nokta, ancak başka uygun
   * yer yoksa alınır (botun yeni bataryası yıkıntıdan uzak dursun).
   */
  findSpot(
    team: number, kind: StructureKind, cx: number, cz: number, rMin: number, rMax: number, seed = 0, heading = 0, free = false, noRoad = false,
    avoid?: (x: number, z: number) => boolean,
  ): { x: number; z: number } | null {
    let spare: { x: number; z: number } | null = null;
    for (let r = rMin; r <= rMax; r += 120) {
      const n = r < 1 ? 1 : Math.max(8, Math.round((2 * Math.PI * r) / 90));
      for (let i = 0; i < n; i++) {
        const a = ((i + seed * 0.37) / n) * Math.PI * 2;
        const x = cx + dm.cos(a) * r;
        const z = cz + dm.sin(a) * r;
        const bad = avoid?.(x, z);
        if ((bad && spare) || !this.checkPlacement(team, kind, x, z, heading, null, free, noRoad).ok) continue;
        if (!bad) return { x, z };
        spare = { x, z };
      }
    }
    return spare;
  }

  // ------------------------------------------------------------------ sorgular

  aircraftById(id: number): Aircraft | undefined {
    return this.acById.get(id);
  }

  structureById(id: number): Structure | undefined {
    return this.structures.find((s) => s.id === id);
  }

  flightById(id: number): FlightGroup | undefined {
    return this.flights.find((f) => f.id === id);
  }

  airbaseById(id: number): Airbase | undefined {
    return this.structureById(id)?.airbase ?? undefined;
  }

  airbasesOf(team: number): Airbase[] {
    const out: Airbase[] = [];
    for (const s of this.structures) if (s.team === team && s.airbase && !s.destroyed) out.push(s.airbase);
    return out;
  }

  /** Takımın en yakın yapısına yatay uzaklık (m). */
  distToTeam(team: number, pos: Vector3): number {
    let d = Infinity;
    for (const s of this.structures) {
      if (s.team !== team || s.destroyed) continue;
      const dd = dm.hypot2(s.pos.x - pos.x, s.pos.z - pos.z);
      if (dd < d) d = dd;
    }
    return d;
  }

  nearestAirbase(team: number, pos: Vector3, filter: (b: Airbase) => boolean = () => true): Airbase | null {
    let best: Airbase | null = null;
    let bestD = Infinity;
    for (const b of this.airbasesOf(team)) {
      if (!filter(b)) continue;
      const d = dm.hypot2(b.s.pos.x - pos.x, b.s.pos.z - pos.z);
      if (d < bestD) {
        bestD = d;
        best = b;
      }
    }
    return best;
  }

  /** Kalkış sırasında bekleyen üye sayısı. */
  pendingTakeoffs(fl: FlightGroup): number {
    let n = 0;
    for (const s of this.structures) if (s.airbase) for (const r of s.airbase.takeoffQueue) if (r.flight === fl) n++;
    return n;
  }

  /** Eve dönüş yakıtı + yedek (extra: ek yedek, seyirle sn). Sandbox'ta yakıtı bitmeyen taraf hiç "yakıt azaldı" demez. */
  isBingo(ac: Aircraft, extra = 0): boolean {
    if (this.instant(ac.team, 'supply')) return false;
    const home = this.airbaseById(ac.flight?.returnBaseId ?? ac.homeBaseId) ?? this.nearestAirbase(ac.team, ac.pos);
    if (!home) return false;
    const dist = dm.hypot2(home.s.pos.x - ac.pos.x, home.s.pos.z - ac.pos.z);
    return ac.totalFuel < this.fuelToReturn(ac.spec, dist) + ac.spec.cruiseFlow * extra;
  }

  /** Bu mesafeden üsse dönmek için gereken yakıt (kg): seyir + %25 pay + 4 dk yedek. */
  fuelToReturn(spec: AircraftSpec, dist: number): number {
    return (dist / spec.cruiseSpeed) * spec.cruiseFlow * 1.25 + spec.cruiseFlow * 240;
  }

  missionTargetPos(fl: FlightGroup): Vector3 | null {
    return this.planTargetPos(fl.plan);
  }

  // ------------------------------------------------------------------ günlük

  log(text: string, team: number | null = null, cat: LogCategory = 'info'): void {
    this.logs.push({ time: this.time, played: this.playTime, text, team, cat });
    if (this.logs.length > 300) this.logs.shift();
  }

  logEngagement(attacker: Aircraft, target: Aircraft): void {
    const key = `${attacker.team}:${target.flight?.id ?? target.id}`;
    const last = this.engageLogTimes.get(key);
    if (last !== undefined && this.time - last < 30) return;
    this.engageLogTimes.set(key, this.time);
    const who = attacker.flight ? L(`${attacker.flight.name} kolu`, `${attacker.flight.name} flight`) : attacker.callsign;
    const whom = target.flight ? `${target.flight.name} (${target.spec.abbr})` : target.callsign;
    this.log(L(`${who}, ${whom} ile çatışmaya giriyor`, `${who} engages ${whom}`), attacker.team, 'combat');
  }

  // ------------------------------------------------------------------ yapılar

  addStructure(team: number, kind: StructureKind, name: string, x: number, z: number, headingDeg = 0, built = true): Structure {
    const def = STRUCTURE_DEFS[kind];
    let h = (headingDeg * Math.PI) / 180;
    let stats = footprintStats(x, z, def.halfW, def.halfL, h);
    const elev = Math.max(stats.mean, 6);
    if (kind === 'airbase') {
      // Pist yönü: iniş ve kalkış koridorlarını en iyi açan yön
      h = bestRunwayHeading(x, z, elev, h);
      stats = footprintStats(x, z, def.halfW, def.halfL, h);
    }
    // Damar verimi doğal araziye göre (düzleştirmeden önce)
    const rich = mineRichness(kind, x, z);
    flattenStructure(kind, x, z, h, elev);
    const s = new Structure(team, kind, name, new Vector3(x, elev, z), h, built);
    s.richness = rich;
    if (s.aa) s.aa.starterGuns(aaStarter(this.teams[team]?.nation));
    this.structures.push(s);
    if (kind === 'townhall') this.addRoad(team, ...World.townRoad(x, z, h));
    return s;
  }

  // ------------------------------------------------------------------ yollar

  /** Belediye binasının önünden çıkan ana caddenin uçları (bina tabanının 5 m önünden başlar). */
  static townRoad(x: number, z: number, headingRad: number): [number, number, number, number] {
    const fx = dm.sin(headingRad);
    const fz = -dm.cos(headingRad);
    const d = STRUCTURE_DEFS.townhall.halfL + ROAD_VERGE;
    return [x + fx * d, z + fz * d, x + fx * (d + TOWN_ROAD), z + fz * (d + TOWN_ROAD)];
  }

  /**
   * Yol parçası kaldırılabilir mi (2026-11-20, oyuncu isteği): kendi yolu olmalı; belediye binasının ana caddesi kalkmaz
   * (kasabanın çıkış yolu). İade: yolun bedelinin yarısı. Yolun yanındaki evler yerinde kalır.
   */
  roadRemoval(team: number, id: number): { ok: boolean; reason?: string; refund: number; road?: Road } {
    const r = this.roads.find((x) => x.id === id);
    if (!r || r.team !== team) return { ok: false, reason: L('Kendi yolun değil', 'Not your road'), refund: 0 };
    for (const s of this.structures) {
      if (s.team !== team || s.kind !== 'townhall' || s.destroyed) continue;
      const [ax, az, bx, bz] = World.townRoad(s.pos.x, s.pos.z, s.heading);
      if (dm.hypot2(r.ax - ax, r.az - az) < 1 && dm.hypot2(r.bx - bx, r.bz - bz) < 1) {
        return { ok: false, reason: L('Belediyenin ana caddesi kaldırılamaz', "The town hall's main street cannot be removed"), refund: 0, road: r };
      }
    }
    const len = dm.hypot2(r.bx - r.ax, r.bz - r.az);
    return { ok: true, refund: Math.round((len * ROAD_COST * 0.5) / 10) * 10, road: r };
  }

  /** Yol parçasını kaldır; bedelinin yarısı iade edilir. */
  removeRoad(team: number, id: number): boolean {
    const chk = this.roadRemoval(team, id);
    if (!chk.ok || !chk.road) return false;
    const len = Math.round(dm.hypot2(chk.road.bx - chk.road.ax, chk.road.bz - chk.road.az));
    this.roads.splice(this.roads.indexOf(chk.road), 1);
    this.roadVersion++;
    this.earn(team, chk.refund, L('Yol kaldırıldı', 'Road removed'), 'refund');
    this.log(L(`Yol kaldırıldı (${len} m)`, `Road removed (${len} m)`), team, 'build');
    return true;
  }

  /** Yolu doğrudan ekle (kural sorulmaz: belediyenin caddesi, kayıt yükleme). */
  addRoad(team: number, ax: number, az: number, bx: number, bz: number, id?: number): Road {
    const r: Road = { id: id ?? this.nextRoadId, team, ax, az, bx, bz };
    this.nextRoadId = Math.max(this.nextRoadId, r.id + 1);
    this.roads.push(r);
    this.roadVersion++;
    return r;
  }

  /**
   * Yol parçası kurulabilir mi. Mevcut bir yoldan başlamalı (free: belediyenin caddesi, sorulmaz), suya girmemeli, çok dik
   * olmamalı, bir yapının içinden geçmemeli, mevcut bir yolun üstüne binmemeli.
   */
  checkRoad(team: number, ax: number, az: number, bx: number, bz: number, free = false): PlacementCheck & { cost: number; length: number } {
    const len = dm.hypot2(bx - ax, bz - az);
    const cost = Math.ceil((len * ROAD_COST) / 10) * 10;
    const fail = (reason: string) => ({ ok: false, reason, elevation: 0, cost, length: len });
    if (len < ROAD_MIN) return fail(L(`Yol çok kısa (en az ${ROAD_MIN} m)`, `Road too short (at least ${ROAD_MIN} m)`));
    if (len > ROAD_MAX) return fail(L(`Yol çok uzun (tek parça en çok ${ROAD_MAX} m)`, `Road too long (at most ${ROAD_MAX} m per piece)`));
    if (!free && !nearestRoad(this.roads, team, ax, az, 1.5)) return fail(L('Yol mevcut bir yoldan başlamalı', 'A road must start from an existing road'));
    const dx = (bx - ax) / len;
    const dz = (bz - az) / len;
    const n = Math.ceil(len / 5);
    const step = len / n;
    let prev = terrainHeight(ax, az);
    for (let i = 0; i <= n; i++) {
      const x = ax + dx * step * i;
      const z = az + dz * step * i;
      if (Math.abs(x) > MAP_HALF * 0.97 || Math.abs(z) > MAP_HALF * 0.97) return fail(L('Harita dışında', 'Outside the map'));
      const h = terrainHeight(x, z);
      if (h < BUILD_WET) return fail(L('Yol suya giremez', 'A road cannot cross water'));
      if (Math.abs(h - prev) / step > ROAD_SLOPE) return fail(L('Yol için çok dik', 'Too steep for a road'));
      prev = h;
      // Mevcut bir yolun üstüne binme (kesişmek serbest: yalnız aynı doğrultuda üst üste gelen yol)
      const s = step * i;
      if (s > 8 && s < len - 8) {
        const o = nearestRoad(this.roads, -1, x, z, 4);
        if (o && Math.abs(o.dx * dx + o.dz * dz) > 0.9) return fail(L('Burada zaten yol var', 'There is already a road here'));
      }
      for (const st of this.structures) {
        if (!st.airbase || st.destroyed) continue;
        const { u, v } = st.airbase.toRunway(x, z);
        if (Math.abs(u) < 1430 && v > -270 && v < 710) return fail(L('Yol hava üssünün içinden geçemez', 'A road cannot cross an airbase'));
      }
    }
    const probe: Road = { id: 0, team, ax, az, bx, bz };
    for (const st of this.structures) {
      if (st.destroyed || st.airbase) continue;
      if (roadHitsRect(probe, st.pos.x, st.pos.z, st.def.halfW, st.def.halfL, st.heading, ROAD_VERGE - 0.5)) {
        return fail(L('Yol bir yapının içinden geçemez', 'A road cannot cross a structure'));
      }
    }
    if (!free && !this.canAfford(team, cost)) return fail(`${L('Para yetmiyor', 'Not enough money')} (${fmtMoney(cost)})`);
    return { ok: true, elevation: 0, cost, length: len };
  }

  /** Yol parçası kur: bedeli peşin (`free`: bedava; eski kayda verilen konutun sokağı), hemen biter. */
  placeRoad(team: number, ax: number, az: number, bx: number, bz: number, free = false): Road | null {
    const chk = this.checkRoad(team, ax, az, bx, bz, free);
    if (!chk.ok) return null;
    if (!free && !this.pay(team, chk.cost, `${L('Yol', 'Road')}: ${Math.round(chk.length)} m`, 'road')) return null;
    return this.addRoad(team, ax, az, bx, bz);
  }

  /**
   * Yol kenarında boş arsa (botlar ve başlangıç evleri): evin merkezi ve yola bakan yönü. Yol boyunca her JUNCTION
   * metrede bir yer boş bırakılır; kasaba büyürken yan sokak oradan açılır (growRoads).
   */
  findLot(team: number, kind: StructureKind, free = false): { x: number; z: number; heading: number } | null {
    const def = STRUCTURE_DEFS[kind];
    for (const r of this.roads) {
      if (r.team !== team) continue;
      const h = projectOnRoad(r, r.ax, r.az);
      for (let s = def.halfW + 4; s <= h.len - def.halfW; s += GRID) {
        const m = s % JUNCTION;
        if (Math.min(m, JUNCTION - m) < def.halfW + ROAD_VERGE + 3) continue;
        for (const side of [1, -1] as const) {
          const p = lotAt(h, s, side, def.halfL);
          if (this.checkPlacement(team, kind, p.x, p.z, p.heading, null, free).ok) return p;
        }
      }
    }
    return null;
  }

  /** Kasabayı büyüt (botlar): boş bırakılan kavşak yerlerinden yan sokak aç, olmazsa yolu uzat. Yol kurulduysa true. */
  growRoads(team: number, free = false): boolean {
    const cands: [number, number, number, number][] = [];
    for (const r of this.roads) {
      if (r.team !== team) continue;
      const h = projectOnRoad(r, r.ax, r.az);
      for (let s = JUNCTION; s <= h.len + 1; s += JUNCTION) {
        const x = r.ax + h.dx * Math.min(s, h.len);
        const z = r.az + h.dz * Math.min(s, h.len);
        for (const side of [1, -1]) cands.push([x, z, x - h.dz * side * JUNCTION, z + h.dx * side * JUNCTION]);
      }
      cands.push([r.bx, r.bz, r.bx + h.dx * JUNCTION, r.bz + h.dz * JUNCTION]);
    }
    for (const c of cands) if (this.placeRoad(team, ...c, free)) return true;
    return false;
  }

  structureName(team: number, kind: StructureKind): string {
    const key = `${team}:${kind}`;
    const n = (this.nameCounters.get(key) ?? 0) + 1;
    this.nameCounters.set(key, n);
    return `${this.teams[team].name} ${lower(STRUCTURE_DEFS[kind].name)} ${n}`;
  }

  /** Yerleşim kontrolü. free: para ve inşaat sırası sorulmaz (başlangıç yapıları bedava; fabrika başlangıç parasından pahalı). */
  checkPlacement(team: number, kind: StructureKind, x: number, z: number, headingRad: number, attachTo: number | null = null, free = false, noRoad = false): PlacementCheck {
    const def = STRUCTURE_DEFS[kind];
    const research = this.teams[team].research;
    const stats = footprintStats(x, z, def.halfW, def.halfL, headingRad, BUILD_WET);
    const elevation = Math.max(stats.mean, 6);
    const fail = (reason: string) => ({ ok: false, reason, elevation });
    if (def.requires && !research.has(def.requires)) return fail(`${L('Araştırma gerekli', 'Research required')}: ${TECH_BY_ID[def.requires].name}`);
    if (stats.outside) return fail(L('Harita dışında', 'Outside the map'));
    if (stats.water > 0.02) return fail(L('Su üzerine inşa edilemez', 'Cannot build on water'));
    if (stats.max - stats.min > def.maxRelief) return fail(L(`Arazi çok engebeli (${Math.round(stats.max - stats.min)} m fark)`, `Ground too uneven (${Math.round(stats.max - stats.min)} m difference)`));
    if (kind === 'airbase' && runwayScore(x, z, elevation, headingRad) < -40) {
      return fail(L('Bu pist yönünde iniş/kalkış koridoru dağlarla kapalı (R ile döndür)', 'Mountains block the approach corridor for this runway heading (rotate with R)'));
    }
    if (kind === 'airbase' && pillarsBlockBase(x, z, elevation, headingRad, 1500)) {
      return fail(L('Kaya sütunları pistin dibinde ya da iniş/kalkış koridorunda (R ile döndür)', 'Rock towers stand next to the runway or in its approach corridor (rotate with R)'));
    }
    const city = def.category === 'city';
    const myR = kind === 'airbase' ? 1400 : def.radius * 1.6 + 60;
    let nearOwn = Infinity;
    for (const s of this.structures) {
      if (s.destroyed) continue;
      const d = dm.hypot2(s.pos.x - x, s.pos.z - z);
      if (s.id === attachTo) {
        nearOwn = Math.min(nearOwn, d);
        continue;
      }
      if (city && s.def.category === 'city') {
        // Şehir yapıları yan yana dizilebilir: yalnız tabanlar çakışmasın
        if (d < (Math.max(def.halfW, def.halfL) + Math.max(s.def.halfW, s.def.halfL)) * 0.92) return fail(L('Başka bir binaya çok yakın', 'Too close to another building'));
      } else if (kind === 'aa' && s.airbase) {
        // Uçaksavar tel örgünün hemen dışına kurulabilir: üssün 1,4 km'lik dairesi pistin yanını da kapatıyordu, 2 km
        // menzilli 20 mm pisti koruyamıyordu. Tel örgü pistin 120 m bir yanından 560 m öbür yanına; pist uzantısındaki
        // yaklaşma koridoru boş kalır
        const { u, v } = s.airbase.toRunway(x, z);
        if ((Math.abs(u) < 1430 && v > -270 && v < 710) || (Math.abs(u) < 3800 && Math.abs(v) < 300)) {
          return fail(L('Hava üssüne ya da yaklaşma koridoruna çok yakın', 'Too close to an airbase or its approach corridor'));
        }
      } else if (SIDE_BY_SIDE.has(kind) && SIDE_BY_SIDE.has(s.kind)) {
        // Maden, batarya ve radar yan yana kurulabilir (2026-11-13): yalnız tabanlar çakışmasın
        if (d < (Math.max(def.halfW, def.halfL) + Math.max(s.def.halfW, s.def.halfL)) * 0.92) return fail(L('Başka bir yapıya çok yakın', 'Too close to another structure'));
      } else {
        const otherR = s.kind === 'airbase' ? 1400 : s.def.radius * 1.6 + 60;
        if (d < myR + otherR - 200) return fail(L('Başka bir yapıya çok yakın', 'Too close to another structure'));
      }
      if (s.team !== team && d < 12000) return fail(L('Düşman yapısına çok yakın', 'Too close to an enemy structure'));
      if (s.team === team) nearOwn = Math.min(nearOwn, d);
    }
    if (nearOwn > TERRITORY) return fail(L(`Kendi bölgenizden çok uzak (en fazla ${TERRITORY / 1000} km)`, `Too far from your territory (at most ${TERRITORY / 1000} km)`));
    // Yollar: hiçbir yapı yolun üstüne kurulmaz; evler (yol kuralı açıkken) ancak kendi yolunun yanına
    for (const r of this.roads) {
      if (roadHitsRect(r, x, z, def.halfW, def.halfL, headingRad, ROAD_VERGE - 0.5)) return fail(L('Yolun üstüne inşa edilemez', 'Cannot build on a road'));
    }
    if (this.roadRules && !noRoad && ROAD_KINDS.has(kind) && !nearestRoad(this.roads, team, x, z, LOT_LINE + Math.max(def.halfW, def.halfL) + ROAD_REACH)) {
      return fail(this.roads.some((r) => r.team === team)
        ? L('Bu yapı yolun yanına kurulur: bir yola yaklaştır ya da yol ekle', 'This goes beside a road: move next to one or add a road')
        : L('Önce belediye binası kur: evler, dükkânlar ve itfaiye onun yoluna dizilir', 'Build a town hall first: houses, shops and the fire station line its road'));
    }
    if (kind === 'firestation' && !free && this.personnelEnabled && this.crewFree(team) < FIRE_STAFF[1]) {
      return fail(L(`${FIRE_STAFF[1]} boşta personel gerekir (ev kur)`, `Needs ${FIRE_STAFF[1]} free personnel (build houses)`));
    }
    if (kind === 'townhall') {
      const rc = this.checkRoad(team, ...World.townRoad(x, z, headingRad), true);
      if (!rc.ok) return fail(`${L('Önündeki cadde için yer yok', 'No room for the street in front')}: ${lower(rc.reason ?? '')}`);
    }
    if (free) return { ok: true, elevation };
    const cost = this.structureCost(team, kind);
    if (!this.canAfford(team, cost)) return fail(`${L('Para yetmiyor', 'Not enough money')} (${fmtMoney(cost)})`);
    // Askerî: aynı anda 3 inşaat. Şehir: 12'ye kadar sıraya alınır, 4'ü aynı anda ilerler
    const limit = city ? 12 : def.category === 'economy' ? 2 : 3;
    const building = this.structures.filter((s) => s.team === team && s.build < 1 && !s.destroyed && s.def.category === def.category).length;
    if (building >= limit) return fail(city ? L('Şehir inşaat sırası dolu (12)', 'City build queue is full (12)') : L(`Aynı anda en fazla ${limit} inşaat (bu tür)`, `At most ${limit} at a time (this type)`));
    return { ok: true, elevation };
  }

  /** Taşıma bedeli: yapının kuruluş bedelinin beşte biri. */
  moveCost(s: Structure): number {
    return this.economyEnabled ? Math.round((STRUCTURE_COST[s.kind] * 0.2) / 10) * 10 : 0;
  }

  /** Yapı yeni yerine (ve yönüne) taşınabilir mi: kendisiyle çakışma sayılmaz; yol ve arazi kuralları aynı. */
  checkMove(s: Structure, x: number, z: number, headingRad: number): PlacementCheck {
    if (!MOVABLE_KINDS.has(s.kind) || s.destroyed) return { ok: false, reason: L('Bu yapı taşınamaz', 'This structure cannot be moved'), elevation: 0 };
    const chk = this.checkPlacement(s.team, s.kind, x, z, headingRad, s.id, true);
    if (!chk.ok) return chk;
    const cost = this.moveCost(s);
    if (!this.canAfford(s.team, cost)) return { ok: false, reason: `${L('Para yetmiyor', 'Not enough money')} (${fmtMoney(cost)})`, elevation: chk.elevation };
    return chk;
  }

  /**
   * Şehir binasını taşı ya da döndür (2026-11-20): durumu (hasar, inşaat, itfaiye seviyesi, kadro) aynen kalır; yeni yer
   * düzleşir, eski yerin arazisi olduğu gibi kalır.
   */
  moveStructure(s: Structure, x: number, z: number, headingRad: number): boolean {
    const chk = this.checkMove(s, x, z, headingRad);
    if (!chk.ok) return false;
    if (!this.pay(s.team, this.moveCost(s), `${L('Taşıma', 'Relocation')}: ${s.def.name}`, 'build')) return false;
    flattenStructure(s.kind, x, z, headingRad, chk.elevation);
    s.pos.set(x, chk.elevation, z);
    s.heading = headingRad;
    this.clearRuinsUnder(s);
    this.log(L(`${s.name} taşındı`, `${s.name} moved`), s.team, 'build');
    return true;
  }

  /** Yıkımda geri dönen para: kuruluş bedelinin dörtte biri, inşaat oranı ve sağlamlıkla; yıkıntıda yok. */
  demolishRefund(s: Structure): number {
    if (!this.economyEnabled || s.destroyed) return 0;
    return Math.round((STRUCTURE_COST[s.kind] * 0.25 * s.build * (s.hp / s.maxHp)) / 10) * 10;
  }

  canDemolish(s: Structure): boolean {
    return (s.destroyed || !KEEP_KINDS.has(s.kind)) && this.structures.includes(s);
  }

  /** Yıkıntıyla birlikte gidecek uçaklar: yıkık üssün hangarında ve kalkış sırasında kalanlar (havadakiler başka üsse iner). */
  ruinLosses(s: Structure): number {
    return s.airbase ? s.airbase.inventory.filter((a) => a.status !== 'airborne').length + s.airbase.takeoffQueue.length : 0;
  }

  /**
   * Kaldırılan yıkık üsten geriye kalanlar: havadaki uçakların hangar kaydı en yakın öteki üsse geçer (kayıt havadaki uçağı üssünün
   * hangarından yazıyor: üs gidince uçaklar kayıtta kayboluyordu); kalkış sırasında bekleyenlerin ayrılmış mürettebatı boşa çıkar.
   */
  private clearBase(s: Structure): void {
    const ab = s.airbase;
    if (!ab) return;
    const p = this.teams[s.team]?.personnel;
    for (const r of ab.takeoffQueue) if (p && r.crew) p.reserved = Math.max(0, p.reserved - r.crew);
    ab.takeoffQueue.length = 0;
    for (const af of [...ab.inventory]) {
      const ac = af.aircraftId !== null ? this.aircraftById(af.aircraftId) : undefined;
      if (af.status !== 'airborne' || !ac) continue;
      const to = this.nearestAirbase(s.team, ac.pos, (b) => b !== ab && b.usable) ?? this.nearestAirbase(s.team, ac.pos, (b) => b !== ab && !b.s.destroyed);
      if (!to) continue;
      ab.removeAirframe(af);
      to.inventory.push(af);
      ac.homeBaseId = to.s.id;
    }
  }

  /**
   * Yapıyı yık ve kaldır (2026-11-23; hava üssü, fabrika ve belediye yalnız yıkıntıyken): listeden çıkar, yeri boşalır (arazi düz
   * kalır). Kimlikle tutulan bağlar (görev hedefi, itfaiye ekibi) yapıyı bulamayınca kendiliğinden bırakır; ev kapasitesi
   * ve kadro her adımda yapılardan sayılır.
   */
  demolishStructure(s: Structure): boolean {
    if (!this.canDemolish(s)) return false;
    const back = this.demolishRefund(s);
    const ruin = s.destroyed;
    // Yıkıntıyı vuran kolun sonucu önce yazılır: yapı listeden çıkınca "imha edildi" diyemiyordu
    if (ruin) for (const fl of this.flights) if (fl.plan.targetStructureId === s.id && fl.stats.targetDamage > 0) this.finishMission(fl);
    if (ruin) this.clearBase(s);
    this.structures.splice(this.structures.indexOf(s), 1);
    if (back > 0) this.earn(s.team, back, `${L('Yıkım', 'Demolition')}: ${s.def.name}`, 'refund');
    this.log(ruin ? L(`${s.name}: yıkıntı kaldırıldı`, `${s.name}: ruins cleared`) : L(`${s.name} yıkıldı`, `${s.name} demolished`), s.team, 'build');
    return true;
  }

  /**
   * Yeni kurulan ya da taşınan yapının tabanına giren yıkıntılar kalkar (2026-12-16, her tür ve her taraf): yapı enkazın içinden
   * yükseliyor, yıkıntı dokunuşu da kapıyordu. Yıkıntıyı vuran kolun görev sonucu önce yazılır (inince "imha edildi" yerine bölge
   * sonucu çıkardı); ona giden düşman kolu aynı yerdeki yeni yapıyı hedef alır.
   */
  private clearRuinsUnder(s: Structure): void {
    for (let i = this.structures.length - 1; i >= 0; i--) {
      const o = this.structures[i];
      if (o === s || !o.destroyed || !footprintsOverlap(o, s)) continue;
      for (const fl of this.flights) {
        if (fl.plan.targetStructureId !== o.id) continue;
        if (fl.stats.targetDamage > 0) this.finishMission(fl);
        if (fl.team !== s.team) fl.plan.targetStructureId = s.id;
      }
      this.clearBase(o);
      this.structures.splice(i, 1);
    }
  }

  /** Hava üssünün yanına bağlı uçak fabrikası. */
  placeBaseFactory(base: Airbase): Structure | null {
    const chk = this.checkBaseFactory(base);
    if (!chk.ok) return null;
    const p = base.factoryPad();
    const s = this.placeStructure(base.s.team, 'factory', p.x, p.z, base.s.heading, base.s.id);
    if (s) {
      s.name = L(`${base.s.name} fabrikası`, `${base.s.name} factory`);
      // Aynı yerdeki eski fabrikanın yıkıntısı kalkar (2026-12-11): yenisi yıkıntının içinden yükseliyordu
      for (let i = this.structures.length - 1; i >= 0; i--) {
        const o = this.structures[i];
        if (o !== s && o.destroyed && o.kind === 'factory' && o.attachedTo === base.s.id) this.structures.splice(i, 1);
      }
    }
    return s;
  }

  checkBaseFactory(base: Airbase, free = false): PlacementCheck {
    const p = base.factoryPad();
    if (this.structures.some((s) => s.attachedTo === base.s.id && !s.destroyed)) return { ok: false, reason: L('Bu üssün fabrikası zaten var', 'This base already has a factory'), elevation: 0 };
    if (!base.s.active) return { ok: false, reason: L('Üs inşaatı bitmeli', 'The base must be finished first'), elevation: 0 };
    return this.checkPlacement(base.s.team, 'factory', p.x, p.z, base.s.heading, base.s.id, free);
  }

  /** noRoad: yol kuralı sorulmaz (botun son çaresi: kasabası büyüyemiyorsa personelsiz kalmasın). */
  placeStructure(team: number, kind: StructureKind, x: number, z: number, headingRad: number, attachTo: number | null = null, noRoad = false): Structure | null {
    const chk = this.checkPlacement(team, kind, x, z, headingRad, attachTo, false, noRoad);
    if (!chk.ok) return null;
    const def = STRUCTURE_DEFS[kind];
    if (!this.pay(team, this.structureCost(team, kind), `${L('İnşaat', 'Construction')}: ${def.name}`, 'build')) return null;
    const rich = mineRichness(kind, x, z);
    flattenStructure(kind, x, z, headingRad, chk.elevation);
    const s = new Structure(team, kind, this.structureName(team, kind), new Vector3(x, chk.elevation, z), headingRad, false);
    s.richness = rich;
    if (s.aa) s.aa.starterGuns(aaStarter(this.teams[team]?.nation));
    s.attachedTo = attachTo;
    this.structures.push(s);
    this.clearRuinsUnder(s);
    if (kind === 'townhall') this.addRoad(team, ...World.townRoad(x, z, headingRad));
    if (kind === 'firestation') this.countStaff(team);
    this.log(L(`${s.name}: inşaat başladı (${def.buildTime} sn)`, `${s.name}: construction started (${def.buildTime} s)`), team, 'build');
    return s;
  }

  // ------------------------------------------------------------------ uçaklar

  private register(ac: Aircraft): void {
    this.aircraft.push(ac);
    this.acById.set(ac.id, ac);
  }

  /** Kolsuz, üssüz uçak (Noel Baba, santa.ts). */
  addFree(ac: Aircraft): void {
    this.register(ac);
  }

  nextFlightName(team: number): string {
    const t = this.teams[team];
    t.flightCounter++;
    // Takım adının öbür takımlardan ayrılan en kısa başı (Mavi ve Mor ikisi de "M1" oluyordu: günlükte kimin
    // uçağı düştü ayırt edilemiyordu → "Ma1", "Mo1")
    // Türkçe küçük harf (I → ı, İ → i) yerel ayar verisine bakmadan: her motorda aynı (toLocaleLowerCase ICU'ya bağlı)
    const low = (s: string, k: number) => s.slice(0, k).replace(/İ/g, 'i').replace(/I/g, 'ı').toLowerCase();
    let k = 1;
    while (k < t.name.length && this.teams.some((o) => o !== t && low(o.name, k) === low(t.name, k))) k++;
    return `${t.name.slice(0, k)}${t.flightCounter}`;
  }

  /** Senaryolar için havada başlayan kol. */
  spawnAirborneFlight(
    team: number, specId: string, count: number, origin: Vector3, headingDeg: number, plan: MissionPlan,
    homeBase: Airbase | null, opts: AircraftOptions = {},
  ): FlightGroup {
    const spec = SPECS[specId];
    const name = this.nextFlightName(team);
    const fl = new FlightGroup(team, name, plan, homeBase?.s.id ?? -1, homeBase?.s.id ?? -1, count);
    this.prepareFlight(fl, origin);
    const hr = (headingDeg * Math.PI) / 180;
    const fx = dm.sin(hr);
    const fz = -dm.cos(hr);
    for (let i = 0; i < count; i++) {
      const row = Math.ceil(i / 2);
      const side = i === 0 ? 0 : i % 2 === 1 ? 1 : -1;
      const sp = spec.engines > 1 ? 150 : 120;
      const ac = new Aircraft(spec, team, `${name}-${i + 1}`, {
        loadoutId: plan.loadoutId, fuelFrac: plan.fuelFrac, mods: this.teams[team].research.modsFor(spec), belt: plan.belt, ...opts,
      });
      ac.pos.set(origin.x - fx * row * sp - fz * side * row * sp, origin.y + i * 10, origin.z - fz * row * sp + fx * side * row * sp);
      ac.setAttitude(headingDeg);
      ac.flight = fl;
      ac.slot = i;
      ac.homeBaseId = homeBase?.s.id ?? -1;
      fl.members.push(ac);
      this.register(ac);
    }
    fl.phase = plan.type === 'escort' || plan.type === 'intercept' ? 'action' : 'enroute';
    fl.phaseStart = this.time;
    fl.actionStart = this.time;
    this.flights.push(fl);
    return fl;
  }

  /** Hangardan görev (tek tip): hazır uçakları kollara böler, kalkış sırasına koyar. */
  launch(
    base: Airbase, specId: string, count: number, plan: MissionPlan,
    escort?: { specId: string; count: number; plan?: MissionPlan; split?: number | null }, split?: number | null,
  ): FlightGroup[] {
    const escorts = escort ? [{ specId: escort.specId, count: escort.count, split: escort.split }] : [];
    return this.launchPackage(base, plan, [{ specId, count, loadoutId: plan.loadoutId, belt: plan.belt, split }], escorts, escort?.plan);
  }

  /**
   * Görev paketi: farklı tiplerden kollar aynı görevle kalkar. Her tip kendi kolunu (en fazla 4, bombardıman 6) kurar;
   * paket kolları toplanmayı birbirine bekler, intikalde öndeki kolu izler ve en yavaş tipin hızında uçar.
   * Eskort kolları saldırı kollarına sırayla dağıtılır.
   */
  launchPackage(base: Airbase, plan: MissionPlan, groups: LaunchGroup[], escorts: LaunchGroup[] = [], escortPlan?: MissionPlan): FlightGroup[] {
    if (!base.usable) return [];
    const research = this.teams[base.s.team].research;
    const tp = this.planTargetPos(plan);
    const dist = tp ? dm.hypot2(tp.x - base.s.pos.x, tp.z - base.s.pos.z) : 0;
    const targetIsAA = plan.targetStructureId !== null && this.structureById(plan.targetStructureId)?.kind === 'aa';
    // Görev dağılımı: bir tipin uçakları iki işe bölünür (her parça ayrı kol, aynı pakette)
    const splitGroups = (list: LaunchGroup[], type: MissionType): { g: LaunchGroup; task: FlightTask }[] => {
      const out: { g: LaunchGroup; task: FlightTask }[] = [];
      for (const g of list) {
        if (g.count <= 0) continue;
        const sp = TASK_SPLIT[type];
        if (!sp || g.split === null || g.split === undefined) {
          out.push({ g, task: 'auto' });
          continue;
        }
        const side = Math.max(0, Math.min(g.count, Math.round(g.split)));
        if (g.count - side > 0) out.push({ g: { ...g, count: g.count - side }, task: sp.main });
        if (side > 0) out.push({ g: { ...g, count: side }, task: sp.side });
      }
      return out;
    };
    const mainParts = splitGroups(groups, plan.type);
    const escortParts = splitGroups(escorts, 'escort');
    const multi = mainParts.length + escortParts.length > 1;
    const packageId = multi ? this.nextPackageId++ : 0;
    const shortages: string[] = [];
    const make = (g: LaunchGroup, p0: MissionPlan, task: FlightTask = 'auto'): FlightGroup[] => {
      const spec = SPECS[g.specId];
      let ready = base.readyOf(g.specId).slice(0, g.count);
      if (!spec || ready.length === 0) return [];
      // Mürettebat: yetecek kadar uçak kalkar, kalanı hangarda bekler
      const free = this.crewFree(base.s.team);
      const can = Math.min(ready.length, Math.floor(free / spec.crew));
      if (can < ready.length) {
        shortages.push(`${ready.length - can} × ${spec.abbr}`);
        ready = ready.slice(0, can);
      }
      if (ready.length === 0) return [];
      const crew = this.personnelOn(base.s.team) ? spec.crew : 0;
      this.teams[base.s.team].personnel.reserved += crew * ready.length;
      const p = clonePlan(p0);
      const has = (id?: string) => research.has(id);
      const custom = g.custom && loadoutAllowed(g.custom, has) ? g.custom : undefined;
      const lo = g.loadoutId && spec.loadouts.some((l) => l.id === g.loadoutId && loadoutAllowed(l, has)) ? g.loadoutId : null;
      p.loadoutId = custom ? custom.id : lo ?? defaultLoadout(spec, p.type, has, dist, targetIsAA);
      p.belt = g.belt ?? p.belt;
      if (g.fuelFrac !== undefined) p.fuelFrac = g.fuelFrac;
      if (g.formation) p.formation = g.formation;
      if (g.roe) p.roe = g.roe;
      if (p.type === 'intercept') p.roe = 'free';
      p.task = task;
      if (task === 'close') p.roe = 'defensive';
      else if (task === 'free') p.roe = 'free';
      const groupSize = spec.role === 'bomber' ? 6 : 4;
      const out: FlightGroup[] = [];
      for (let i = 0; i < ready.length; i += groupSize) {
        const chunk = ready.slice(i, i + groupSize);
        const fl = new FlightGroup(base.s.team, this.nextFlightName(base.s.team), clonePlan(p), base.s.id, base.s.id, chunk.length);
        fl.packageId = packageId;
        this.prepareFlight(fl, base.s.pos, base);
        if (p.type === 'intercept') fl.initTrack(this);
        chunk.forEach((af, slot) =>
          base.requestTakeoff({
            airframe: af, flight: fl, slot, loadoutId: p.loadoutId, loadout: custom, fuelFrac: p.fuelFrac, belt: p.belt, crew,
            // Önleme acildir: eskortuyla birlikte pist başından kalkar
            ...(this.taxi && plan.type !== 'intercept' ? { taxi: true } : {}),
          }),
        );
        this.flights.push(fl);
        out.push(fl);
      }
      return out;
    };
    const flights: FlightGroup[] = [];
    const parts: string[] = [];
    const logShortage = () => {
      if (shortages.length) {
        this.log(L(`${base.s.name}: mürettebat yok — ${shortages.join(', ')} hangarda kaldı (personel için ev kur)`, `${base.s.name}: no crews — ${shortages.join(', ')} stayed in the hangar (build houses for personnel)`), base.s.team, 'ops');
        shortages.length = 0;
      }
    };
    const taskNote = (task: FlightTask) => (task === 'auto' ? '' : ` (${TASK_NAMES[task]})`);
    for (const { g, task } of mainParts) {
      const f = make(g, plan, task);
      if (f.length) parts.push(`${f.reduce((a, x) => a + x.expected, 0)} × ${SPECS[g.specId].abbr}${taskNote(task)}`);
      flights.push(...f);
    }
    if (flights.length === 0) {
      logShortage();
      return [];
    }
    const escortFlights: FlightGroup[] = [];
    for (const { g, task } of escortParts) {
      const ep = escortPlan ? clonePlan(escortPlan) : clonePlan(plan);
      ep.type = 'escort';
      ep.targetStructureId = null;
      ep.targetAircraftId = null;
      ep.targetFlightId = flights[0].id;
      ep.roe = escortPlan?.roe ?? 'free';
      ep.formation = 'finger4';
      ep.lowLevel = plan.lowLevel;
      ep.loadoutId = '';
      ep.belt = escortPlan?.belt ?? 'std';
      const f = make(g, ep, task);
      if (f.length) parts.push(`${L('eskort', 'escort')} ${f.reduce((a, x) => a + x.expected, 0)} × ${SPECS[g.specId].abbr}${taskNote(task)}`);
      escortFlights.push(...f);
    }
    // Eskortlar saldırı kollarına sırayla
    escortFlights.forEach((ef, i) => {
      ef.plan.targetFlightId = flights[i % flights.length].id;
      ef.escortOf = flights[i % flights.length];
      ef.packageId = packageId;
    });
    // Planlayıcıdan doğrudan eskort görevi: eşlik edilen kola bağla
    for (const f of flights) if (f.plan.type === 'escort' && !f.escortOf) f.escortOf = this.flightById(f.plan.targetFlightId ?? -1) ?? null;
    for (const f of [...flights, ...escortFlights]) if (f.escortOf) f.escortOf.escorted = true;
    logShortage();
    const all = [...flights, ...escortFlights];
    // Günlük görevler: birlikte kalkan paket (questNotes.ts)
    if (all.length) {
      const sortie: Sortie = { type: plan.type, size: all.reduce((a, f) => a + f.expected, 0), lost: 0, open: all.length, success: false };
      for (const f of all) f.sortie = sortie;
    }
    this.log(
      L(`${base.s.name}: ${parts.join(', ')} — ${lower(MISSION_NAMES[plan.type])} görevine kalkıyor`, `${base.s.name}: ${parts.join(', ')} — taking off for ${lower(MISSION_NAMES[plan.type])}`)
        + ` (${all.map((f) => f.name).join(', ')})`,
      base.s.team, 'ops',
    );
    return all;
  }

  /** Planın hedef konumu (kol kurulmadan önce). */
  planTargetPos(p: MissionPlan): Vector3 | null {
    if (p.targetStructureId !== null) return this.structureById(p.targetStructureId)?.pos ?? null;
    if (p.targetAircraftId !== null) return this.aircraftById(p.targetAircraftId)?.pos ?? null;
    if (p.targetBaseId !== null) return this.structureById(p.targetBaseId)?.pos ?? null;
    if (p.targetFlightId !== null) return this.flightById(p.targetFlightId)?.leader()?.pos ?? null;
    return p.targetPos;
  }

  /**
   * Saldırı koluna yeni hedef verilebilir mi (yatay bombardıman, pike, taarruz): kol havada ve görevde, formda mühimmatı kalan
   * uçağı var (taarruzda makineli tüfek mermisi de sayılır).
   */
  canRetargetStrike(fl: FlightGroup): boolean {
    const t = fl.plan.type;
    if (t !== 'levelBomb' && t !== 'diveBomb' && t !== 'attack') return false;
    if (fl.phase !== 'formup' && fl.phase !== 'enroute' && fl.phase !== 'action') return false;
    // Yatay bombardımanda kol bombalarını birlikte bırakır: bırakıştan sonra yeni koşu yok
    if (t === 'levelBomb' && fl.bomb.released) return false;
    return fl.alive.some((m) => m.airborne && !m.brain.detached && (m.hasOrdnance || (t === 'attack' && m.guns.length > 0 && m.ammoFrac > 0.15)));
  }

  /**
   * Saldırı koluna yeni hedef (2026-12-11, oyuncu bildirimi #68: "ilk uçaklar hedefi yıkınca kalanlar başka hedefe saldırabilsin"):
   * kol bulunduğu yerden yeni yapıya yönelir. Yaklaşma yönü ve başlangıç noktası yeniden kurulur (planın ara noktaları eski hedefin
   * yolu olduğu için düşer), mühimmatı kalan uçaklar saldırıya baştan girer, boşalanlar kolla birlikte toplanma noktasında bekler.
   * Dalıştaki uçak varsa emir o uçaklar toparlanana dek bekler.
   * Kol paketten ayrılır (paketin öndeki kolunu izleyip eski hedefe gitmesin); eskortu onu korumayı sürdürür. Toplanıyorsa toplanma
   * sürer, intikalde ya da hedef bölgesindeyse yeni yolun başından intikale geçer.
   */
  retargetStrike(fl: FlightGroup, s: Structure): boolean {
    if (!this.canRetargetStrike(fl) || s.team === fl.team || s.destroyed || !this.structures.includes(s) || !fl.leader()) return false;
    // Dalıştaki ya da toparlanan uçak önce bu geçişini bitirir (alçakta yarıda kesilen dalıştan çıkış payı kalmıyor): emir
    // bekler, FlightGroup.update kimse geçişte değilken uygular. Öbürleri o arada toplanma noktasında bekler: sıradaki dalışa
    // girerlerse emir son bomba atılana dek bekliyor, sonra mühimmat kalmadığı için düşüyordu (Ju 87, Pe-2: tools/sim/hedef_degistir)
    if (fl.alive.some(midPass)) {
      fl.retargetTo = s.id;
      for (const m of fl.alive) {
        if (midPass(m)) continue;
        m.brain.attack.phase = 'rally';
        m.brain.attack.done = true;
      }
      this.log(L(`${fl.name} kolu: emir alındı, dalıştaki uçaklar toparlanınca ${s.name} hedefine yönelecek`, `${fl.name} flight: order received, turning onto ${s.name} once the diving aircraft pull out`), fl.team, 'ops');
      return true;
    }
    this.applyRetarget(fl, s);
    return true;
  }

  /**
   * Dönüşteki avcı kolunun uçağı neden yeni hava hedefine gidemez (null = gidebilir). Hedef verilmişse yakıtı oraya gidip dövüşüp
   * dönmeye de yetmeli: yol (%20 paylı) ve 75 sn dövüş tam gazla, dönüş `fuelToReturn` + çevrilen kolun ek yedeği (`GUIDED_RESERVE`;
   * dövüşte yakıtı o sınıra inen uçak kendiliğinden döner).
   */
  redirectBlockOf(ac: Aircraft, e?: Aircraft): 'landing' | 'damage' | 'ammo' | 'fuel' | null {
    const ops = ac.brain.ops;
    if (!ac.airborne || (ops.mode === 'landing' && ops.stage !== 'hold' && ops.stage !== 'toIaf')) return 'landing';
    if (isCrippled(ac)) return 'damage';
    if (ac.brain.detached) return 'fuel';
    if (ac.ammoFrac <= 0.15 && ac.missileCount === 0) return 'ammo';
    if (this.isBingo(ac, GUIDED_RESERVE)) return 'fuel';
    if (!e || this.instant(ac.team, 'supply')) return null;
    const home = this.airbaseById(ac.flight?.returnBaseId ?? ac.homeBaseId) ?? this.nearestAirbase(ac.team, ac.pos);
    const back = home ? dm.hypot2(home.s.pos.x - e.pos.x, home.s.pos.z - e.pos.z) : 0;
    const full = fuelFlowAt(ac.spec, Math.max(ac.pos.y, e.pos.y), { throttle: 1, spool: 1, wep: false, afterburner: false }, ac.mods);
    const trip = ac.pos.distanceTo(e.pos) / (ac.spec.cruiseSpeed * 1.1);
    // Dış tank dövüşe girerken atılır: dövüş ve dönüş iç depodan
    const left = Math.min(ac.totalFuel - full * trip * 1.2, ac.fuel);
    return left < full * 75 + this.fuelToReturn(ac.spec, back) + ac.spec.cruiseFlow * GUIDED_RESERVE ? 'fuel' : null;
  }

  /** Avcı kolu üsse dönüyor ya da iniş sırasında (bütün kola yeni hava hedefi verilebilir). */
  returningFighters(fl: FlightGroup): boolean {
    return fl.isFighterFlight() && fl.plan.type !== 'ferry' && (fl.phase === 'egress' || fl.phase === 'rtb' || fl.phase === 'landing') && fl.alive.some((m) => m.airborne);
  }

  /** Dönüşteki kola neden hava hedefi verilemez (null = verilebilir): hiçbir uçağı gidemiyorsa en sık neden. */
  redirectBlock(fl: FlightGroup, e?: Aircraft): string | null {
    const n = new Map<string, number>();
    for (const m of fl.alive) {
      const b = this.redirectBlockOf(m, e);
      if (!b) return null;
      n.set(b, (n.get(b) ?? 0) + 1);
    }
    const why = [...n].sort((a, b) => b[1] - a[1])[0]?.[0] ?? 'landing';
    return why === 'fuel' ? (e ? L('yakıtı bu hedefe yetmez', 'not enough fuel for this target') : L('yakıtı ancak dönüşe yetiyor', 'only enough fuel to get home'))
      : why === 'ammo' ? L('mermisi bitti', 'out of ammo') : why === 'damage' ? L('ağır hasarlı', 'badly damaged') : L('inişe başladı', 'already landing');
  }

  /**
   * Dönüşteki avcı koluna yeni hava hedefi (2026-12-12, oyuncu bildirimi #89: "dönen kola, yakındaki dövüşe yardım et diyemiyorum"):
   * kol bulunduğu yerden önlemeye geçer. Yakıtı ve mermisi yeten uçaklar gider (bekleme paternindekiler dahil), kalanı koldan ayrılıp
   * inmeyi sürdürür. Biten görevin sonucu şimdi yazılır, yeni hedef ayrı görev sayılır; aynı düşman koluna dönülüyorsa (önlemeden geri
   * çağrılıp yeniden gönderilen kol) görev sürer, ödül iki kez verilmez. Giden uçak sayısını döndürür (0 = gidemiyor).
   */
  redirectFlight(fl: FlightGroup, e: Aircraft): number {
    if (!this.returningFighters(fl) || e.team === fl.team || !e.airborne) return 0;
    const blocks = fl.alive.map((m) => ({ m, b: this.redirectBlockOf(m, e) }));
    const go = blocks.filter((x) => !x.b).map((x) => x.m);
    if (!go.length) return 0;
    const same = fl.plan.type !== 'escort' && fl.stats.targetFlightId !== null && fl.stats.targetFlightId === (e.flight?.id ?? null);
    if (!same) {
      // Sonuçsuz görev (temas olmadı, geri çağrıldı) rapora yazılmaz: kol aynı uçuşta yeni işe geçiyor
      if (!fl.stats.result && evaluateMission(this, fl).outcome !== 'none') this.finishMission(fl);
      // Bu kolu koruyan eskort, koruduğu saldırının sonucuna göre değerlendirilir
      for (const f of this.flights) if (f.escortOf === fl) f.escortStats ??= fl.stats;
      fl.stats = newMissionStats();
      fl.struckAt = null;
    }
    for (const { m, b } of blocks) {
      if (!b || m.brain.detached) continue;
      m.brain.detached = true;
      m.brain.order = null;
      m.brain.detachReason = b === 'fuel' ? L('yakıt azaldı', 'low on fuel') : b === 'ammo' ? L('mühimmat bitti', 'out of ammo') : b === 'damage' ? L('ağır hasarlı', 'badly damaged') : L('inişte', 'landing');
    }
    let dropped = false;
    for (const m of go) {
      const ops = m.brain.ops;
      if (ops.mode === 'landing') {
        this.airbaseById(ops.baseId)?.cancelLanding(m.id);
        ops.mode = 'none';
        ops.stage = 'hold';
        ops.style = null;
      }
      if (m.jettisonOrdnance()) dropped = true;
    }
    fl.beginIntercept(this, e);
    this.log(
      L(`${fl.name} kolu dönüşten çevrildi: ${go.length} uçak ${e.callsign} (${e.spec.abbr}) hedefine yöneliyor`, `${fl.name} flight turned around: ${go.length} aircraft going after ${e.callsign} (${e.spec.abbr})`)
        + (dropped ? L(', kalan bombalarını bıraktı', ', dropping their remaining bombs') : ''),
      fl.team, 'ops',
    );
    return go.length;
  }

  /**
   * Henüz kalkmamış uçakları geri al (fl: geri çağrılan kol; yoksa üs yıkıldı, taksiyle kalkacakların hepsi): sırada bekleyen ve
   * taksideki uçak hangar kaydına döner, mürettebatı boşa çıkar, kalkış sayılmaz. Kalkış koşusuna başlayan uçak kalkar.
   */
  cancelTakeoffs(ab: Airbase, fl?: FlightGroup): void {
    const p = this.teams[ab.s.team]?.personnel;
    const drop = (f: FlightGroup) => {
      f.expected--;
      if (f.sortie) f.sortie.size--;
    };
    for (let i = ab.takeoffQueue.length - 1; i >= 0; i--) {
      const r = ab.takeoffQueue[i];
      if (fl ? r.flight !== fl : !r.taxi) continue;
      ab.takeoffQueue.splice(i, 1);
      r.airframe.status = 'ready';
      if (p && r.crew) p.reserved = Math.max(0, p.reserved - r.crew);
      drop(r.flight);
    }
    for (const run of ab.taxiing.slice()) {
      const ac = this.aircraftById(run.id);
      if (!ac?.flight || (fl && ac.flight !== fl)) continue;
      ab.dropTaxi(ac.id);
      const af = ac.airframe;
      if (af) {
        af.status = 'ready';
        af.aircraftId = null;
        af.sorties--;
        const n = this.teams[ac.team]?.typeStats[af.specId];
        if (n) n[0]--;
      }
      this.releaseCrew(ac, false);
      ac.status = 'recovered';
      drop(ac.flight);
    }
    ab.clearBays();
  }

  /** Kolu üsse geri çağır (oyuncu emri, commands.ts): görevdeki kol dönüşe, dönüşteki eve yönelir; avcı kolu kimseyi hedef almaz (stats.recalled). */
  recallFlight(fl: FlightGroup): void {
    fl.rtbReason = L('komuta emri', 'ordered back');
    fl.stats.recalled = true;
    for (const s of this.structures) if (s.airbase) this.cancelTakeoffs(s.airbase, fl);
    if (fl.phase === 'enroute' || fl.phase === 'action' || fl.phase === 'formup') fl.setPhase('egress', this, L('komuta emri', 'ordered back'));
    else if (fl.phase === 'egress') fl.setPhase('rtb', this);
  }

  /** Avcı kendi kolunda hava hedefi emri alabilir mi: havada, silahlı, kopmamış, kolu görevde. */
  canOrder(ac: Aircraft): boolean {
    const fl = ac.flight;
    return fightsAir(ac.spec, fl?.plan.type) && ac.status === 'flying' && ac.airborne && ac.armed && !ac.brain.detached && !!fl
      && (fl.phase === 'formup' || fl.phase === 'enroute' || fl.phase === 'action');
  }

  /** Avcıya hava hedefi ver (kol o avcıya bu hedefi atar; hedef düşünce kol yeniden seçer). Bildirim metnini döndürür. */
  orderAirTarget(ac: Aircraft, e: Aircraft): string {
    ac.brain.order = e.id;
    const msg = L(`${ac.callsign}: emir alındı, ${e.callsign} (${e.spec.abbr}) hedefine yöneliyor`, `${ac.callsign}: order received, going after ${e.callsign} (${e.spec.abbr})`);
    this.log(msg, ac.team, 'combat');
    return msg;
  }

  /** Avcının emrini kaldır (hedefini yeniden kol seçer); emir yoksa false. */
  clearAirOrder(ac: Aircraft): boolean {
    if (ac.brain.order === null) return false;
    ac.brain.order = null;
    this.log(L(`${ac.callsign}: emir kaldırıldı, hedefini kol seçecek`, `${ac.callsign}: order cancelled, the flight picks targets again`), ac.team, 'combat');
    return true;
  }

  /** Yeni hedefi uygula (retargetStrike; bekleyen emir FlightGroup.update'ten). */
  applyRetarget(fl: FlightGroup, s: Structure): void {
    const lead = fl.leader();
    fl.retargetTo = null;
    if (!lead || s.destroyed || !this.structures.includes(s)) return;
    const p = fl.plan;
    p.targetStructureId = s.id;
    p.targetPos = s.pos.clone();
    p.waypoints = [];
    fl.packageId = 0;
    const rv = fl.rendezvous.clone();
    const rvAlt = fl.rendezvousAlt;
    this.prepareFlight(fl, lead.pos.clone());
    fl.rendezvous.copy(rv);
    fl.rendezvousAlt = rvAlt;
    fl.bomb.started = false;
    fl.bomb.released = false;
    fl.bomb.releaseTime = -1;
    fl.bomb.aimOffset.set(0, 0, 0);
    // Görev sonucu yeni hedefe göre (eski hedefe verilen hasar yenisinin oranına katılmasın)
    fl.stats.targetDamage = 0;
    for (const m of fl.alive) {
      const st = m.brain.attack;
      // Mühimmatı bitmiş uçak saldırmış sayılır: dalış sırasını tutmasın (mayStartAttack sıradakini onu bekletiyordu, kol
      // süre dolana dek yeni hedefin üstünde dönüyordu)
      const armed = p.type === 'diveBomb' ? m.bombCount > 0 : m.hasOrdnance || (p.type === 'attack' && m.guns.length > 0 && m.ammoFrac > 0.15);
      st.phase = armed ? 'wait' : 'rally';
      st.started = !armed;
      st.done = !armed;
      st.passes = 0;
      st.phaseTime = 0;
      st.rocketsPass = 0;
      st.bombsPass = 0;
      st.targetId = null;
      st.aimOffset.set(0, 0, 0);
    }
    if (fl.phase !== 'formup') {
      // setPhase değil: "kol toplandı, intikal ediyor" günlüğü yanıltır
      fl.phase = 'enroute';
      fl.phaseStart = this.time;
    }
    this.log(L(`${fl.name} kolu yeni hedefe yöneliyor: ${s.name}`, `${fl.name} flight is turning onto a new target: ${s.name}`), fl.team, 'ops');
  }

  /** Rota, toplanma noktası ve yaklaşma yönü. */
  prepareFlight(fl: FlightGroup, origin: Vector3, base?: Airbase): void {
    const p = fl.plan;
    if (base) {
      const rv = base.rendezvousPoint(fl.rendezvous);
      fl.rendezvousAlt = Math.max(rv.floor, base.s.pos.y + (p.lowLevel ? 450 : clamp(p.altitude * 0.6, 700, 2500)));
    } else {
      fl.rendezvous.copy(origin);
      fl.rendezvousAlt = origin.y;
    }
    const tp = this.missionTargetPos(fl) ?? origin;
    const from = p.waypoints.length ? p.waypoints[p.waypoints.length - 1] : origin;
    fl.approachDir.set(tp.x - from.x, 0, tp.z - from.z);
    if (fl.approachDir.lengthSq() < 1) fl.approachDir.set(1, 0, 0);
    fl.approachDir.normalize();
    const back = (d: number) => new Vector3(tp.x - fl.approachDir.x * d, 0, tp.z - fl.approachDir.z * d);
    const wps = p.waypoints.map((w) => w.clone());
    switch (p.type) {
      case 'cap':
      case 'sweep':
      case 'ferry':
        fl.route = [...wps, tp.clone()];
        break;
      case 'levelBomb':
        fl.route = [...wps, back(20000)];
        break;
      case 'diveBomb':
        fl.route = [...wps, back(9000)];
        break;
      case 'attack':
        fl.route = [...wps, back(12000)];
        break;
      default:
        fl.route = [];
    }
    // Ara noktalı rotanın köşeleri yay: kol kırılma noktasında keskin dönüp taşmasın (planlayıcının çizdiği yol)
    if (wps.length && fl.route.length >= 2) fl.route = filletPath([origin, ...fl.route]).slice(1).map((q) => new Vector3(q.x, 0, q.z));
    fl.routeIndex = 0;
  }

  spawnFromAirframe(req: TakeoffRequest, base: Airbase, lateral: number): Aircraft {
    const af = req.airframe;
    const spec = SPECS[af.specId];
    const fl = req.flight;
    const ac = new Aircraft(spec, base.s.team, `${fl.name}-${req.slot + 1}`, {
      loadoutId: req.loadoutId, loadout: req.loadout, fuelFrac: req.fuelFrac, skill: af.skill, mods: this.teams[base.s.team].research.modsFor(spec), belt: req.belt,
    });
    ac.airframe = af;
    ac.crew = req.crew ?? 0;
    af.aircraftId = ac.id;
    af.sorties++;
    const ts = this.teams[base.s.team];
    if (ts) (ts.typeStats[af.specId] ??= [0, 0])[0]++;
    ac.onGround = true;
    ac.speed = 0;
    // Taksiyle gelecek uçak park yerinde, motoru duruyor; acil kalkış pist başında
    const run = req.bay !== undefined ? base.beginTaxi(ac, req.bay, lateral, this.time) : null;
    if (run) {
      ac.engine.throttle = ac.engine.spool = 0;
      ac.groundHeading = base.placeTaxi(run, ac.pos);
    } else {
      ac.groundHeading = base.takeoffHeading();
      base.takeoffStart(lateral, ac.pos);
    }
    ac.pos.y = groundLevel(ac.pos.x, ac.pos.z) + gearHeight(spec);
    ac.setAttitude((ac.groundHeading * 180) / Math.PI);
    ac.tiltDeg = ac.prevTiltDeg = spec.tailDragger ? groundAngle(spec) : 0;
    ac.flight = fl;
    ac.slot = req.slot;
    ac.homeBaseId = base.s.id;
    if (run) ac.brain.beginTaxi(base, run);
    else ac.brain.beginTakeoff(base);
    fl.members.push(ac);
    fl.members.sort((a, b) => a.slot - b.slot);
    this.register(ac);
    return ac;
  }

  /** İnen uçak hangara alınır: bakım süresi hasara ve harcanan mühimmata bağlı. */
  recover(ac: Aircraft, base: Airbase): void {
    const af = ac.airframe;
    if (af) {
      const origin = this.airbaseById(ac.homeBaseId);
      if (origin && origin !== base) origin.removeAirframe(af);
      if (!base.inventory.includes(af)) base.inventory.push(af);
      const d = ac.damage;
      af.wear = clamp(1 - ac.hp / ac.hpMax + Math.max(...d.engines) * 0.5 + d.wings * 0.5 + d.controls * 0.3, 0, 1.5);
      const rearm = ac.stores.loadout.bombCount || ac.stores.loadout.rocketCount || ac.stores.loadout.missileCount ? 30 + ac.stores.loadout.mass * 0.02 : 0;
      af.status = 'servicing';
      // Sandbox anında onarım: bakım, onarım ve yeniden silahlanma beklemez
      af.readyAt = this.instant(ac.team, 'repair') ? this.time : this.time + (50 + af.wear * 220 + rearm) * base.serviceMul;
      af.kills += ac.kills;
      af.skill = Math.min(1.5, af.skill + 0.015 + ac.kills * 0.03);
      af.aircraftId = null;
    }
    base.cancelLanding(ac.id);
    this.releaseCrew(ac, false);
    ac.status = 'recovered';
    if (ac.flight) ac.flight.landed++;
    // Görevden sağ dönen uçak küçük bir savaş puanı getirir
    if (ac.flight && ac.flight.plan.type !== 'ferry') this.teams[ac.team].research.award(8);
  }

  destroyQuietly(ac: Aircraft): void {
    this.loseAirframe(ac);
    ac.status = 'dead';
  }

  private loseAirframe(ac: Aircraft): void {
    this.releaseCrew(ac, true);
    if (ac.flight) ac.flight.stats.losses++;
    if (ac.flight?.sortie) ac.flight.sortie.lost++;
    const af = ac.airframe;
    if (!af) return;
    const origin = this.airbaseById(ac.homeBaseId);
    if (origin) {
      origin.removeAirframe(af);
      origin.lostCount++;
    }
    ac.airframe = null;
  }

  // ------------------------------------------------------------------ silahlar

  /** Uçak silahı veya taret mermisi. */
  spawnGunRound(ac: Aircraft, gun: GunSpec, pos: Vector3, dir: Vector3, belt?: BeltDef): void {
    // Saçılma: sabit uçak silahında ~3–5 mil (gerçek desen); esnek taret silahı daha geniş saçar
    const flex = ac.turrets.some((t) => t.gun === gun || t.spec.gun === gun);
    const vel = new Vector3(gauss(), gauss(), gauss()).multiplyScalar(gun.dispersion * gun.muzzleVel * (flex ? 0.6 : 0.25));
    vel.addScaledVector(dir, gun.muzzleVel).addScaledVector(ac.fwd, ac.speed);
    this.bullets.push({
      pos: pos.clone(), prev: pos.clone(), vel,
      life: (gun.range * 1.4) / (gun.muzzleVel + ac.speed),
      team: ac.team, ownerId: ac.id, damage: gun.damage, caliber: gun.caliber,
      burstRadius: 0, proximity: false, tracer: true, sourceName: ac.callsign, belt,
    });
  }

  spawnShot(b: Omit<Bullet, 'prev'>): void {
    this.bullets.push({ ...b, prev: b.pos.clone() });
  }

  scheduleFlak(pos: Vector3, t: number, team: number, damage: number, radius: number, sourceName: string, structId: number | null = null): void {
    this.flak.push({ pos, t, team, damage, radius, sourceName, structId });
  }

  /** Uçaksavar karnesi: bataryanın isabet ettirdiği ve düşürdüğü uçaklar (panelde; oyuncu uçaksavarın etkisini görsün). */
  creditAA(structId: number | null, ac: Aircraft): void {
    const aa = structId !== null ? this.structureById(structId)?.aa : undefined;
    if (!aa) return;
    aa.hits++;
    if (ac.status !== 'flying') aa.kills++;
  }

  /**
   * Patlama parçacığının uçakta görünür izi: kıvılcım ve (büyük isabette) kopan küçük parçalar. Eskiden flak hasarı
   * uçakta hiç iz bırakmıyordu; oyuncu uçaksavarın hiçbir şeyi vurmadığını sanıyordu (2026-11-21).
   */
  markSplash(ac: Aircraft, dir: Vector3, heavy: boolean): void {
    const at = dir.clone().normalize().multiplyScalar(-ac.spec.span * 0.15).add(ac.pos);
    this.events.push({ kind: 'hit', pos: at });
    if (heavy || rnd() < 0.35) {
      const vel = ac.velocity(new Vector3()).multiplyScalar(0.85);
      this.events.push({ kind: 'debris', pos: ac.pos.clone(), vel, count: heavy ? 3 : 2, size: Math.max(0.25, ac.spec.size * 0.05), burning: false });
    }
  }

  /**
   * Silahın namlu konumu ve atış yönü. Kanat ve gondol silahları gövde ekseninden yanda durur ve
   * yakınsama mesafesinde eksenle kesişecek biçimde içe ayarlıdır; çiftse mermiler iki yana dönüşümlü çıkar.
   * Burun, kaput ve göbek silahları eksene paraleldir.
   */
  private gunMuzzle(ac: Aircraft, gun: GunSpec, round: number, pos: Vector3, dir: Vector3): void {
    const L = ac.spec.length;
    _rt.crossVectors(ac.fwd, ac.upv);
    switch (gun.mount) {
      case 'wing':
      case 'root':
      case 'pod': {
        const x = gun.paired ? (round % 2 ? gun.x : -gun.x) : gun.x;
        const y = gun.mount === 'pod' ? -0.7 : -0.3;
        pos.copy(ac.pos).addScaledVector(_rt, x).addScaledVector(ac.upv, y).addScaledVector(ac.fwd, L * 0.12);
        // Yakınsama noktası: burun ekseninde CONVERGENCE metre ileride
        dir.copy(ac.pos).addScaledVector(ac.fwd, CONVERGENCE).sub(pos).normalize();
        return;
      }
      case 'hub':
        pos.copy(ac.pos).addScaledVector(ac.fwd, L * 0.5);
        break;
      case 'cowl':
        pos.copy(ac.pos).addScaledVector(ac.fwd, L * 0.36).addScaledVector(ac.upv, 0.35);
        break;
      default:
        pos.copy(ac.pos).addScaledVector(ac.fwd, gun.muzzle ?? L * 0.42);
    }
    dir.copy(ac.fwd);
  }

  private fireWeapons(ac: Aircraft, dt: number): void {
    const b = ac.brain;
    // Sandbox ikmali: mermi bitmez
    const spend = !this.instant(ac.team, 'supply');
    ac.firing = false;
    for (let i = 0; i < ac.guns.length; i++) {
      const gun = ac.guns[i];
      // Atış disiplini: cephanesi kısa top (~10 sn'den az ateş: MG FF, N-37, MK 108) uzaktan makinelilerle
      // açılan ateşte boşa harcanmaz, ~300 m içine saklanır (kafa kafaya geçişte ve yer hedefinde serbest)
      const reserved = gun.caliber === 'cannon' && gun.ammo / gun.rate < 10 && b.aimRange > 300;
      if (b.fireGuns && ac.gunAmmo[i] > 0 && !reserved) {
        ac.firing = true;
        ac.gunCooldown[i] -= dt;
        while (ac.gunCooldown[i] <= 0 && ac.gunAmmo[i] > 0) {
          ac.gunCooldown[i] += 1 / gun.rate;
          if (spend) ac.gunAmmo[i]--;
          this.gunMuzzle(ac, gun, ac.gunAmmo[i], _v, _gd);
          this.spawnGunRound(ac, gun, _v, _gd, ac.belt);
        }
      } else ac.gunCooldown[i] = Math.max(0, ac.gunCooldown[i] - dt);
    }

    if (b.releaseBomb && ac.bombCount > 0) {
      const n = b.releaseAll ? ac.bombCount : 1;
      for (let i = 0; i < n; i++) {
        const def = ac.takeBomb();
        if (!def) break;
        const vel = ac.velocity(new Vector3());
        vel.x += rand(-1.2, 1.2);
        vel.y += rand(-0.8, 0.8);
        vel.z += rand(-1.2, 1.2);
        const pos = ac.pos.clone().addScaledVector(ac.upv, -1.5);
        this.bombs.push({
          id: this.nextBombId++, pos, vel, team: ac.team, ownerName: ac.callsign, flightId: ac.flight?.id ?? 0,
          blastRadius: def.blastRadius, damage: def.damage, mass: def.mass,
        });
        this.noteQuest(ac.team, { k: 'bomb', kg: def.mass });
      }
      if (ac.flight) {
        ac.flight.stats.struck = true;
        ac.flight.struckAt ??= this.time;
      }
      if (b.releaseAll) this.log(`${ac.callsign} ${L('bombasını bıraktı', 'released its bombs')} (${Math.round(ac.pos.y - groundLevel(ac.pos.x, ac.pos.z))} m)`, ac.team, 'strike');
    }
    if (b.fireRocket && ac.rocketCount > 0) {
      // Roket gondolu kendi askısından salvo atar
      const from = ac.rocketSlot;
      const pod = !!from?.store.rounds;
      const lat = pod ? (ac.spec.hardpoints.find((x) => x.id === from!.hp)?.at ?? 0.36) * ac.spec.span * 0.5 : 3;
      for (const side of [-1, 1]) {
        const rdef = ac.takeRocket();
        if (!rdef) break;
        _dir.crossVectors(ac.fwd, ac.upv);
        const pos = ac.pos.clone().addScaledVector(_dir, side * lat).addScaledVector(ac.upv, -0.8);
        const vel = ac.velocity(new Vector3()).addScaledVector(ac.fwd, ROCKET_KICK);
        const spread = 4 * ac.mods.rocketSpreadMul;
        vel.x += gauss() * spread;
        vel.y += gauss() * spread;
        vel.z += gauss() * spread;
        this.rockets.push({
          def: rdef, pos, vel, burn: rdef.burn, life: 10, team: ac.team, damage: rdef.damage,
          blastRadius: rdef.blastRadius, sourceName: ac.callsign, flightId: ac.flight?.id ?? 0, ...(pod ? { pod } : {}),
        });
        if (ac.flight) ac.flight.stats.struck = true;
        this.events.push({ kind: 'rocket', pos: pos.clone(), pod });
      }
    }
    if (b.fireMissile >= 0) this.fireMissile(ac, b.fireMissile);
  }

  /** Güdümlü füze atışı: pilotun seçtiği türden sıradaki raydan, hedefe kilitli başlıkla. */
  private fireMissile(ac: Aircraft, targetId: number): void {
    const tgt = this.aircraftById(targetId);
    const shot = tgt ? ac.takeMissile(ac.brain.fireWith) : null;
    if (!tgt || !shot) return;
    const [x, y, z] = shot.at;
    // Modelde +x sol kanat: sağ = ileri × yukarı
    _rt.crossVectors(ac.fwd, ac.upv);
    const pos = ac.pos.clone().addScaledVector(_rt, -x).addScaledVector(ac.upv, y).addScaledVector(ac.fwd, z);
    const m = launchMissile(this, ac, shot.def, tgt, pos);
    ac.brain.ir.shotId = m.id;
    ac.brain.ir.shotAt = this.time;
    const km = (ac.pos.distanceTo(tgt.pos) / 1000).toFixed(1);
    this.log(L(`${ac.callsign}: ${shot.def.short} ateşledi, hedef ${tgt.callsign} (${km.replace('.', ',')} km)`, `${ac.callsign}: ${shot.def.short} away at ${tgt.callsign} (${km} km)`), ac.team, 'combat');
  }

  /** Sandbox ikmali: atılan füze raydan gerçekten gider; raylar boşalıp son füzesi de bitince hepsi yeniden dolar. Flare ve chaff da. */
  private reloadMissiles(ac: Aircraft): void {
    if (ac.spec.decoys && (!ac.decoy.flares || !ac.decoy.chaff)) ac.fillDecoys();
    if (ac.missileCount > 0) return;
    for (const m of this.missiles) if (m.ownerId === ac.id) return;
    for (const s of ac.stores.slots) if (s.store.kind === 'missile') s.n = s.n0;
  }

  nextMissileId(): number {
    return this.missileSeq++;
  }

  missileById(id: number): Missile | undefined {
    for (const m of this.missiles) if (m.id === id) return m;
    return undefined;
  }

  /** İsabet: bileşen hasarı, yangın, düşürme kaydı. */
  hitAircraft(
    target: Aircraft, amount: number, caliber: Caliber, dir: Vector3, attacker: Aircraft | null, sourceName: string, sourceTeam: number,
    belt: BeltDef | null = null, zone: HitZone | null = null, engine = -1, weapon = '',
  ): void {
    if (target.status !== 'flying') return;
    if (target.santa) {
      santaHit(this, target, amount * (belt?.air ?? 1), attacker, sourceTeam);
      return;
    }
    const res = applyHit(target, amount * (belt?.air ?? 1), dir, caliber, belt, zone, engine);
    target.lastHitTime = this.time;
    target.lastHitFrom = attacker?.id ?? null;
    target.lastHitTeam = sourceTeam;
    target.lastHitWeapon = weapon;
    if (res.event) this.log(`${target.callsign}: ${res.event}`, target.team, 'combat');
    if (res.fatal) this.kill(target, res.fatal, attacker, sourceName, sourceTeam, res.explode, weapon);
  }

  /**
   * Düşürme. explode: uçak havada infilak eder (gövde kalmaz, enkaz yağar).
   * Diğer durumlarda uçak nedenine göre farklı biçimde düşer; mürettebat paraşütle atlayabilir. weapon: haberde anılan silah (güdümlü füze).
   */
  private kill(target: Aircraft, cause: string, attacker: Aircraft | null, sourceName: string, sourceTeam: number, explode = false, weapon = ''): void {
    if (target.status !== 'flying') return;
    this.creditKill(target, attacker, sourceTeam, explode);
    this.loseAirframe(target);
    for (const s of this.structures) s.airbase?.cancelLanding(target.id);
    this.log(L(`${sourceName}, ${weapon ? `${weapon} ile ` : ''}${target.callsign} (${target.spec.abbr}) uçağını düşürdü — ${cause}`,
      `${sourceName} shot down ${target.callsign} (${target.spec.abbr})${weapon ? ` with a missile (${weapon})` : ''} — ${causeText(cause)}`), sourceTeam, 'kill');
    if (explode) {
      this.disintegrate(target);
      return;
    }
    target.status = 'falling';
    target.onGround = false;
    const side = rnd() < 0.5 ? -1 : 1;
    let bail = 0;
    switch (cause) {
      case 'pilot öldü':
        target.fallMode = rnd() < 0.7 ? 'glide' : 'dive';
        target.spin = side * rand(0.05, 0.25);
        break;
      case 'kanat koptu':
        target.fallMode = 'roll';
        target.spin = side * rand(4, 6.5);
        bail = 0.45;
        // Kopan kanat uçağın kendi modelinden ayrılır (çizim); uçak kanadının koptuğu yana yuvarlanır
        this.breakup(target, 'wing', side);
        break;
      case 'kumanda kaybı':
        target.fallMode = 'spin';
        target.spin = side * rand(1.6, 3.2);
        bail = 0.6;
        // Kumandayı çoğu zaman kuyruğa gelen isabetler koparır: bazen kuyruk da ayrılır
        if (rnd() < 0.25) this.breakup(target, 'tail', side);
        break;
      case 'motoru durdu, pilot uçağı terk etti':
        target.fallMode = 'glide';
        target.spin = side * rand(0.05, 0.2);
        bail = 1;
        break;
      case 'yangın':
        target.fallMode = 'dive';
        target.spin = side * rand(0.1, 0.6);
        bail = 0.8;
        break;
      default:
        target.fallMode = rnd() < 0.5 ? 'spin' : 'dive';
        target.spin = side * (target.fallMode === 'spin' ? rand(1.4, 3) : rand(0.1, 0.5));
        bail = 0.6;
        target.velocity(_v);
        this.events.push({ kind: 'debris', pos: target.pos.clone(), vel: _v.clone().multiplyScalar(0.8), count: 2, size: target.spec.size * 0.25, burning: true });
        // Gövde dağılınca çoğu zaman kuyruk kopar (yapı kırılması)
        if (cause === 'parçalandı' && rnd() < 0.55) this.breakup(target, 'tail', side);
    }
    if (target.damage.pilot === 2) bail = 0;
    if (target.mods.ejectSeat) bail = Math.min(0.95, bail * 1.4 + 0.2);
    // Atlama birkaç saniye sonra — o arada yere çakılırsa atlayamaz
    target.bailed = false;
    target.brain.bailAt = rnd() < bail
      ? this.time + rand(1.5, 4.5) + (target.fallMode === 'spin' || target.fallMode === 'roll' ? 2 : 0)
      : Infinity;
  }

  /** Düşürmenin hanesi: saldırganın sayısı, kolunun görev istatistiği, savaş puanı ve ganimet. */
  private creditKill(target: Aircraft, attacker: Aircraft | null, team: number, explode = false): void {
    let intercept = false;
    if (attacker) attacker.kills++;
    const at = attacker && attacker.team !== target.team ? this.teams[attacker.team] : undefined;
    if (at) (at.typeStats[attacker!.spec.id] ??= [0, 0])[1]++;
    const af = attacker?.flight;
    if (af && attacker!.team !== target.team) {
      af.stats.kills++;
      af.stats.killValue += aircraftPrice(target.spec);
      const tfid = target.flight?.id ?? -1;
      if (af.plan.type === 'intercept' && (target.id === af.plan.targetAircraftId || tfid === af.stats.targetFlightId || tfid === af.interceptFlightId)) {
        af.stats.targetKills++;
        intercept = true;
      }
    }
    this.teams[team]?.research.award(50 + target.hpMax * 0.3);
    if (team !== target.team && this.teams[team]) {
      this.teams[team].kills++;
      // Son isabet uçaktan gelmediyse (hitAircraft: lastHitFrom boş) düşüren yer ateşidir
      const aa = !attacker && target.lastHitFrom === null;
      this.noteQuest(team, { k: 'kill', role: target.spec.role, explode, intercept, aa, x: target.pos.x, z: target.pos.z });
    }
    if (team !== target.team) this.earn(team, Math.round(aircraftPrice(target.spec) * KILL_REWARD), `${L('Düşürülen', 'Kill')}: ${target.spec.abbr}`, 'kill');
  }

  /**
   * Son 3 dakikada vuran düşman (kayıp onun hanesine yazılır). Ağır hasarlı uçak o hasarla düşerse (üsse
   * sürünürken zorunlu iniş, irtifa tutamayıp yere değme) süre sınırı yok: kayıp hasarı verenindir.
   */
  private lastAttacker(ac: Aircraft): Aircraft | null {
    if (ac.lastHitFrom === null || (this.time - ac.lastHitTime > 180 && !isCrippled(ac))) return null;
    return this.aircraftById(ac.lastHitFrom) ?? null;
  }

  /** Motoru duran ve üsse yetişemeyen uçak: pilot atlar ya da araziye zorunlu iniş yapar. */
  abandon(ac: Aircraft, mode: 'bail' | 'forced'): void {
    if (ac.status !== 'flying') return;
    const att = this.lastAttacker(ac);
    const src = att?.callsign ?? null;
    if (mode === 'bail' && ac.damage.pilot < 2) {
      if (att) this.kill(ac, 'motoru durdu, pilot uçağı terk etti', att, att.callsign, att.team, false, ac.lastHitWeapon);
      else {
        this.loseAirframe(ac);
        for (const s of this.structures) s.airbase?.cancelLanding(ac.id);
        ac.status = 'falling';
        ac.fallMode = 'glide';
        ac.spin = rand(-0.2, 0.2);
        this.log(L(`${ac.callsign}: üsse ulaşamıyor, pilot uçağı terk etti`, `${ac.callsign}: cannot reach base, pilot bailed out`), ac.team, 'combat');
      }
      ac.brain.bailAt = this.time + rand(0.5, 2);
      ac.bailed = false;
      return;
    }
    this.loseAirframe(ac);
    for (const s of this.structures) s.airbase?.cancelLanding(ac.id);
    ac.status = 'dead';
    ac.pos.y = groundLevel(ac.pos.x, ac.pos.z);
    this.events.push({ kind: 'groundHit', pos: ac.pos.clone(), water: terrainHeight(ac.pos.x, ac.pos.z) < 0 });
    const water = terrainHeight(ac.pos.x, ac.pos.z) < 0;
    if (!water && ac.crewLost > 0) {
      const home = this.crewSurvives(ac.team, ac.pos.x, ac.pos.z, ac.crewLost);
      this.log(L(`${ac.callsign} mürettebatı ${home ? 'kurtuldu' : 'esir düştü'}`, `${ac.callsign} crew ${home ? 'rescued' : 'taken prisoner'}`), ac.team, 'combat');
    }
    const what = water ? L('denize zorunlu iniş yaptı', 'ditched in the sea') : L('araziye zorunlu iniş yaptı', 'force-landed in the field');
    if (att) {
      this.creditKill(ac, att, att.team);
      this.log(L(`${src}, ${ac.callsign} (${ac.spec.abbr}) uçağını düşürdü — ${what}`, `${src} shot down ${ac.callsign} (${ac.spec.abbr}) — ${what}`), att.team, 'kill');
    } else this.log(`${ac.callsign} ${what}`, ac.team, 'combat');
  }

  /** Motorsuz uçak üssün yanına zorunlu iniş yapar: gövde kurtulur ama uzun onarım gerekir. */
  deadStickLanding(ac: Aircraft, base: Airbase): void {
    if (ac.status !== 'flying') return;
    this.log(L(`${ac.callsign}: ${base.s.name} üssüne motorsuz zorunlu iniş yaptı`, `${ac.callsign}: dead-stick landing at ${base.s.name}`), ac.team, 'ops');
    ac.hp = Math.min(ac.hp, ac.hpMax * 0.3);
    this.recover(ac, base);
  }

  /** Havada infilak: büyük ateş topu, uçağın kendi parçaları (kanatlar, kuyruk, gövde) ve yağan küçük enkaz. */
  private disintegrate(ac: Aircraft): void {
    ac.status = 'dead';
    ac.velocity(_v);
    this.events.push({ kind: 'airExplosion', pos: ac.pos.clone(), size: ac.spec.size, vel: _v.clone(), spec: ac.spec.id, team: ac.team });
    this.breakup(ac, 'explode', 0);
    this.events.push({
      kind: 'debris', pos: ac.pos.clone(), vel: _v.clone().multiplyScalar(0.75), count: 2 + Math.round(ac.spec.size * 0.3),
      size: ac.spec.size * 0.16, burning: true,
    });
  }

  /** Parçalanma olayı (yalnız çizim; simülasyonda uçak tek parça düşer). */
  private breakup(ac: Aircraft, mode: 'explode' | 'wing' | 'tail', side: number): void {
    this.events.push({
      kind: 'breakup', id: ac.id, model: ac.spec.model, pos: ac.pos.clone(), quat: ac.quat.clone(), vel: ac.velocity(new Vector3()),
      mode, side: side >= 0 ? 1 : -1, fire: mode === 'explode' || ac.damage.fire > 0,
    });
  }

  private bailOut(ac: Aircraft): void {
    ac.bailed = true;
    const n = Math.min(ac.spec.crew, 3);
    // Atlayan kişi sayısı (ölen pilot atlayamaz); görünür paraşütlere paylaştırılır
    const survivors = Math.max(0, ac.crewLost - (ac.damage.pilot === 2 ? 1 : 0));
    ac.velocity(_v);
    for (let i = 0; i < n; i++) {
      const vel = _v.clone().multiplyScalar(0.25).add(new Vector3(rand(-6, 6), rand(-2, 4), rand(-6, 6)));
      const people = Math.floor(survivors / n) + (i < survivors % n ? 1 : 0);
      this.parachutes.push({
        id: this.nextChuteId++, pos: ac.pos.clone().add(new Vector3(rand(-3, 3), -2, rand(-3, 3))), vel, team: ac.team,
        name: ac.callsign, t: -i * 0.8, people,
      });
    }
    this.log(L(`${ac.callsign}: ${n > 1 ? 'mürettebat' : 'pilot'} paraşütle atladı`, `${ac.callsign}: ${n > 1 ? 'crew' : 'pilot'} bailed out`), ac.team, 'combat');
  }

  private updateParachutes(dt: number): void {
    let w = 0;
    for (const p of this.parachutes) {
      p.t += dt;
      if (p.t < 0) {
        this.parachutes[w++] = p;
        continue;
      }
      if (p.t < 2) {
        // Serbest düşüş
        p.vel.y -= G * dt;
        p.vel.multiplyScalar(dm.exp(-0.25 * dt));
      } else {
        // Paraşüt açık: 5,5 m/s iniş, yatay hız sönümlenir, hafif rüzgâr
        p.vel.x += (2.5 - p.vel.x) * Math.min(1, dt * 1.2);
        p.vel.z += (1 - p.vel.z) * Math.min(1, dt * 1.2);
        p.vel.y += (-5.5 - p.vel.y) * Math.min(1, dt * 2);
      }
      p.pos.addScaledVector(p.vel, dt);
      const g = groundLevel(p.pos.x, p.pos.z);
      if (p.pos.y <= g + 1) {
        const water = terrainHeight(p.pos.x, p.pos.z) < 0;
        const home = !water && this.crewSurvives(p.team, p.pos.x, p.pos.z, p.people);
        const where = water ? L('denize indi', 'came down in the sea')
          : home ? L('kendi bölgesine indi, kurtarıldı', 'landed in friendly territory, rescued') : L('düşman bölgesine indi, esir düştü', 'landed behind enemy lines, taken prisoner');
        this.log(L(`${p.name} mürettebatı ${where}`, `${p.name} crew ${where}`), p.team, 'combat');
        continue;
      }
      this.parachutes[w++] = p;
    }
    this.parachutes.length = w;
  }

  private crash(ac: Aircraft, reason: string | null): void {
    if (ac.status === 'flying') {
      this.loseAirframe(ac);
      for (const s of this.structures) s.airbase?.cancelLanding(ac.id);
      if (reason) this.log(`${ac.callsign} ${reason}`, ac.team, 'combat');
    }
    ac.status = 'dead';
    ac.pos.y = groundLevel(ac.pos.x, ac.pos.z);
    this.events.push({ kind: 'crash', pos: ac.pos.clone(), spec: ac.spec.id, team: ac.team });
  }

  // ------------------------------------------------------------------ adım

  step(dt: number): void {
    inSim(this, () => this.stepIn(dt));
  }

  private stepIn(dt: number): void {
    for (const a of this.aircraft) {
      a.prevPos.copy(a.pos);
      a.prevQuat.copy(a.quat);
      a.prevTiltDeg = a.tiltDeg;
      a.prevValid = true;
    }
    this.time += dt;

    for (const t of this.teams) {
      for (const id of t.research.update(dt, !!t.sandbox?.research)) {
        const node = TECH_BY_ID[id];
        const name = node.specId ? SPECS[node.specId]?.name ?? node.name : node.name;
        this.log(`${L('Araştırma tamamlandı', 'Research complete')}: ${name}${node.kind === 'aircraft' ? L(' (üretime hazır)', ' (ready for production)') : ''}`, t.id, 'research');
        this.noteQuest(t.id, { k: 'research' });
      }
    }
    for (const s of this.structures) this.updateStructure(s, dt);
    this.personnelTimer -= dt;
    if (this.personnelTimer <= 0) {
      this.personnelTimer = 1;
      this.updatePersonnel(1);
      this.updateMarket();
      if (this.economyEnabled) this.tickIncome();
      if (this.setup) this.updateCampaign();
    }
    for (const c of this.commanders) c.update(this, dt);
    this.slowTimer -= dt;
    if (this.slowTimer <= 0) {
      this.slowTimer = 3;
      // Barışçıl bot (sandbox) alarmla da kalkmaz
      // Korumadaki taraf (oyundan ayrılan oyuncu) da kalkmaz
      for (const t of this.teams) if (this.behaviorOf(t.id) !== 'peaceful' && !t.shield) alertScramble(this, t.id, t.ai, 3);
      if (this.standing.length) updateStanding(this);
      for (const t of this.teams) t.intel.prune(this.time, (id) => !!this.aircraftById(id)?.airborne);
    }
    this.observeTimer -= dt;
    if (this.observeTimer <= 0) {
      this.observeTimer = 2;
      this.groundObservers();
    }

    for (const fl of this.flights) fl.update(this, dt);
    for (let i = this.flights.length - 1; i >= 0; i--) {
      const fl = this.flights[i];
      if (fl.phase === 'done') {
        if (fl.expected <= 0) {
          // Bütün uçakları kalkmadan geri alındı (cancelTakeoffs): görev sayılmaz
          this.log(L(`${fl.name} kolu kalkmadan geri alındı`, `${fl.name} flight was called off before takeoff`), fl.team, 'ops');
          calledOff(this, fl.id);
        } else {
          if (fl.landed > 0 || fl.members.length > 0) {
            this.log(L(`${fl.name} kolu görevi bitirdi: ${fl.landed}/${fl.expected} uçak döndü`, `${fl.name} flight finished its mission: ${fl.landed}/${fl.expected} aircraft returned`), fl.team, 'ops');
          }
          this.finishMission(fl);
        }
        this.flights.splice(i, 1);
        const so = fl.sortie;
        if (so && --so.open === 0) this.noteQuest(fl.team, { k: 'sortie', type: so.type, size: so.size, lost: so.lost, success: so.success });
      }
    }

    this.santa.update(this, dt);
    for (const ac of this.aircraft) {
      if (ac.santa) {
        if (ac.status === 'flying') stepSanta(ac, this, dt);
        continue;
      }
      if (ac.status === 'flying') {
        if (ac.onGround) {
          ac.brain.groundUpdate(ac, this, dt);
        } else {
          ac.brain.update(ac, this, dt);
          stepFlight(ac, dt);
          this.fireWeapons(ac, dt);
          updateTurrets(ac, this, dt);
          this.updateFire(ac, dt);
          this.updateHeat(ac, dt);
          // G yorgunluğu: 4,5 G üstü birikir, düşük G'de toparlanır; tecrübeli pilot daha dayanıklı. G elbisesi eşiği
          // ~1 G yükseltir ve birikimi yarıya indirir (Kore'de F-86 pilotlarının MiG pilotlarına karşı üstünlüklerinden biri)
          const gLim = ac.mods.gSuit ? 5.5 : 4.5;
          const gRate = ac.mods.gSuit ? 0.006 : 0.012;
          ac.fatigue = clamp(ac.n > gLim ? ac.fatigue + ((ac.n - gLim) * dt * gRate) / ac.skill : ac.fatigue - dt * 0.02, 0, 1);
          this.checkDeparture(ac, dt);
          this.checkGround(ac);
        }
        if (ac.brain.ops.mode !== 'none' || ac.tiltDeg !== 0) stepTilt(ac, this.time, dt);
        // Sandbox ikmali: yakıt bitmez (sızıntı da)
        // Taksinin yakıtı sayılmaz: planlayıcının en az yakıtı kalkıştan başlar
        if (this.instant(ac.team, 'supply')) this.reloadMissiles(ac);
        else if (ac.brain.ops.mode !== 'taxi') burnFuel(ac, dt);
      } else if (ac.status === 'falling') {
        this.stepFalling(ac, dt);
      }
    }
    for (let i = this.aircraft.length - 1; i >= 0; i--) {
      const ac = this.aircraft[i];
      if (ac.status === 'dead' || ac.status === 'recovered') {
        this.aircraft.splice(i, 1);
        this.acById.delete(ac.id);
      }
    }
    this.updateBullets(dt);
    this.updateRockets(dt);
    stepDecoys(this, dt);
    stepMissiles(this, dt);
    this.updateBombs(dt);
    this.updateFlak(dt);
    this.updateParachutes(dt);
  }

  /** Vurulan uçağın düşüşü: biçimine göre kumanda, atlama ve dalışta parçalanma. */
  private stepFalling(ac: Aircraft, dt: number): void {
    const c = ac.controls;
    c.diveBrake = false;
    c.flaps = false;
    c.wep = false;
    c.afterburner = false;
    c.rollRate = ac.spin;
    switch (ac.fallMode) {
      case 'glide':
        // Pilot öldü: uçak hafif yatışla süzülür, yavaş yavaş burun düşer
        c.nCmd = 0.9;
        c.throttle = 0.3;
        break;
      case 'dive':
        c.nCmd = 0.15;
        c.throttle = 0.5;
        break;
      case 'roll':
        c.nCmd = 0.1;
        c.throttle = 0;
        break;
      default:
        c.nCmd = 0.4;
        c.throttle = 0;
    }
    stepFlight(ac, dt);
    if (!ac.bailed && this.time >= ac.brain.bailAt) this.bailOut(ac);
    // Kontrolsüz dalış yapısal sınırı aşınca uçak havada dağılır
    if (iasOf(ac) > ac.spec.vne * 1.3 && rnd() < dt * 2) {
      this.log(L(`${ac.callsign} dalışta parçalandı`, `${ac.callsign} broke up in a dive`), ac.team, 'combat');
      this.disintegrate(ac);
      return;
    }
    if (ac.pos.y <= groundLevel(ac.pos.x, ac.pos.z)) this.crash(ac, null);
  }

  /** Bu tarafın sandbox anahtarı açık mı (basic sandbox mode). */
  instant(team: number, k: SandboxKey): boolean {
    return !!this.teams[team]?.sandbox?.[k];
  }

  /** Botun davranışı (sandbox; oyuncu ve eski kayıtlar normal). */
  behaviorOf(team: number): Behavior {
    return this.commanders.find((c) => c.team === team)?.opts.behavior ?? 'normal';
  }

  /** Anında onarımda bu kadar can bir seferde onarılabilir: istenen dh'nin kasanın yettiği kadarı (rate: elle 1, itfaiye 0,5). */
  affordableRepair(s: Structure, dh: number, rate = 1): number {
    if (!this.economyEnabled || dh <= 0) return Math.max(0, dh);
    const perHp = (STRUCTURE_COST[s.kind] * REPAIR_COST * rate) / s.maxHp;
    const money = this.teams[s.team]?.money ?? 0;
    return perHp > 0 ? Math.max(0, Math.min(dh, (money / perHp) * 0.999)) : dh;
  }

  private updateStructure(s: Structure, dt: number): void {
    if (s.build < 1 && !s.destroyed && this.instant(s.team, 'build')) {
      s.build = 1;
      this.log(L(`${s.name} tamamlandı`, `${s.name} completed`), s.team, 'build');
    }
    if (s.build < 1 && !s.destroyed) {
      const busy = this.structures.filter((o) => o.team === s.team && o.build < 1 && !o.destroyed && o.def.category === s.def.category);
      if (busy.indexOf(s) < (s.def.category === 'city' ? 4 : s.def.category === 'economy' ? 2 : 3)) {
        s.build = Math.min(1, s.build + dt / s.def.buildTime);
        if (s.build >= 1) this.log(L(`${s.name} tamamlandı`, `${s.name} completed`), s.team, 'build');
      }
      return;
    }
    if (s.deepen && s.active) {
      s.deepen.left -= this.instant(s.team, 'build') ? s.deepen.left : dt;
      if (s.deepen.left <= 0) this.finishDeepen(s);
    }
    if (isMine(s.kind) && s.active && this.economyEnabled) {
      const inc = this.mineOutput(s) * dt;
      const t = this.teams[s.team];
      s.earned += inc;
      this.credit(t, inc, 'mine');
      t.mineAcc += inc;
    }
    if (s.active && this.economyEnabled && HOUSE_INCOME[s.kind]) {
      const inc = this.houseOutput(s) * dt;
      const t = this.teams[s.team];
      s.earned += inc;
      this.credit(t, inc, 'rent');
      t.houseAcc += inc;
    }
    if (s.active && this.economyEnabled && SHOPS[s.kind]) {
      // Müşteriler saniyede bir sayılır: her adımda bütün evler dolaşılmasın
      if (this.time >= s.tradeAt) {
        s.trade = this.shopTrade(s.team, s.kind, s.pos.x, s.pos.z, s).bonus;
        s.tradeAt = this.time + 1;
      }
      const inc = this.shopOutput(s, s.trade) * dt;
      const t = this.teams[s.team];
      s.earned += inc;
      this.credit(t, inc, 'shop');
      t.shopAcc += inc;
    }
    if (s.repairing) this.updateRepair(s, dt);
    s.airbase?.update(this, dt);
    // Korumadaki tarafın uçaksavarı ateş etmez (vurulamayan mevzi saldıranı düşürmesin)
    if (!this.teams[s.team]?.shield) s.aa?.update(this, s, dt);
    s.radar?.update(this, s, dt);
    s.fire?.update(this, s, dt);
    s.factory?.update(this, s, dt);
  }

  /** Onarımı başlat ya da durdur (bitmiş, ayakta ve hasarlı yapı). */
  setRepair(s: Structure, on: boolean): boolean {
    if (on && (!s.active || s.hp >= s.maxHp || s.repairing)) return false;
    // İtfaiyenin baktığı binada paralı onarım açılmaz (sandbox anında onarımında açılır: ekibi beklemek gerekmesin)
    if (on && this.fireCovers(s) && !this.instant(s.team, 'repair')) return false;
    s.repairing = on;
    // Botların onarımları günlüğü doldurmasın
    if (on && !this.teams[s.team]?.ai) this.log(L(`${s.name}: onarım başladı`, `${s.name}: repairs started`), s.team, 'build');
    return true;
  }

  /** Tam onarıma kalan bedel (kr) ve süre (s). */
  repairEstimate(s: Structure, rate = 1): { cost: number; time: number } {
    const f = Math.max(0, 1 - s.hp / s.maxHp);
    return { cost: this.economyEnabled ? Math.round((STRUCTURE_COST[s.kind] * REPAIR_COST * rate * f) / 50) * 50 : 0, time: f * REPAIR_TIME };
  }

  /**
   * Onarım bedelini öde: dh can artışının karşılığı (yapı fiyatının REPAIR_COST'u, hasarla orantılı). rate: elle onarım 1,
   * itfaiye 0,5 (FIRE_COST_RATE). Para yetmezse false: onarım o adımda ilerlemez, para gelince sürer. Deftere 30 sn'de
   * bir tek satır "Onarım" (tickIncome).
   */
  chargeRepair(s: Structure, dh: number, rate = 1): boolean {
    if (!this.economyEnabled || dh <= 0) return true;
    const cost = (dh / s.maxHp) * STRUCTURE_COST[s.kind] * REPAIR_COST * rate;
    const t = this.teams[s.team];
    if (!t || t.money < cost) return false;
    t.money -= cost;
    t.spent += cost;
    t.repairAcc += cost;
    t.flow.repair = (t.flow.repair ?? 0) + cost;
    return true;
  }

  /** Onarım bekliyor mu (son isabetten sonra REPAIR_DELAY); bekliyorsa kalan süre. */
  repairWait(s: Structure): number {
    return Math.max(0, REPAIR_DELAY - (this.time - s.lastHit));
  }

  /**
   * Onarım ilerler, bedeli adım adım ödenir (para yetmezse bekler). Sandbox anında onarımı: son isabeti beklemez, kasanın
   * yettiği kadarı hemen onarılır.
   */
  private updateRepair(s: Structure, dt: number): void {
    if (!s.active) return;
    const fast = this.instant(s.team, 'repair');
    if (!fast && this.repairWait(s) > 0) return;
    const dh = fast ? this.affordableRepair(s, s.maxHp - s.hp) : Math.min(s.maxHp - s.hp, (s.maxHp / REPAIR_TIME) * dt);
    if (dh <= 0 || !this.chargeRepair(s, dh)) return;
    s.hp += dh;
    if (s.hp >= s.maxHp - 1e-6) {
      s.hp = s.maxHp;
      s.repairing = false;
      if (!this.teams[s.team]?.ai) this.log(L(`${s.name} onarıldı`, `${s.name} repaired`), s.team, 'build');
    }
  }

  /** Yer gözcüleri: her yapı çevresini gözle tarar (6 km, arazi görüşü). */
  private groundObservers(): void {
    for (const s of this.structures) {
      if (!s.active) continue;
      const intel = this.teams[s.team].intel;
      const range = 6000 * (this.teams[s.team].research.has('observer') ? 1.5 : 1);
      for (const ac of this.aircraft) {
        if (ac.team === s.team || !ac.airborne) continue;
        const d = ac.pos.distanceTo(s.pos);
        if (d > range * Math.sqrt(ac.spec.size / 6.5)) continue;
        if (rnd() > 0.65) continue;
        if (!lineOfSight(s.pos.x, s.pos.y + 15, s.pos.z, ac.pos.x, ac.pos.y, ac.pos.z)) continue;
        intel.report(ac, 'visual', this.time);
      }
    }
  }

  private updateFire(ac: Aircraft, dt: number): void {
    const d = ac.damage;
    if (d.fire <= 0) return;
    d.fire += dt;
    ac.hp -= (d.fireSource === 'fuel' ? 3 : 2.2) * dt;
    // Dalışla hız kazanmak alevi söndürebilir
    const diving = ac.speed > ac.spec.cruiseSpeed * 1.2 && ac.fwd.y < -0.3;
    if (rnd() < (diving ? 0.16 : 0.02) * dt) {
      d.fire = 0;
      d.fireSource = null;
      this.log(L(`${ac.callsign}: yangın söndü`, `${ac.callsign}: fire is out`), ac.team, 'combat');
      return;
    }
    const attacker = ac.lastHitFrom !== null ? this.aircraftById(ac.lastHitFrom) ?? null : null;
    const src = attacker?.callsign ?? L('Yangın', 'Fire');
    const team = attacker?.team ?? (ac.lastHitTeam >= 0 ? ac.lastHitTeam : ac.team);
    // Yangın depoya ulaşırsa infilak
    const reach = (d.fireSource === 'fuel' ? 0.16 : 0.08) * (hasSealedTanks(ac) ? 0.5 : 1);
    if (d.fire > 2 && rnd() < reach * dt) {
      this.kill(ac, 'yangın depoya ulaştı, infilak etti', attacker, src, team, true, attacker ? ac.lastHitWeapon : '');
      return;
    }
    if (d.fire > 28 || ac.hp <= 0) this.kill(ac, 'yangın', attacker, src, team, false, attacker ? ac.lastHitWeapon : '');
  }

  /** Radyatör / yağ kaybı: motor ısınır, sonunda kilitlenir. */
  private updateHeat(ac: Aircraft, dt: number): void {
    const d = ac.damage;
    if (d.coolant <= 0 || ac.totalFuel <= 0) return;
    d.heat = Math.min(1, d.heat + d.coolant * dt * 0.02 * (0.5 + ac.controls.throttle));
    if (d.heat < 1) return;
    // En hasarlı çalışan motor kilitlenir
    let worst = -1;
    for (let i = 0; i < d.engines.length; i++) if (d.engines[i] < 1 && (worst < 0 || d.engines[i] > d.engines[worst])) worst = i;
    if (worst < 0) return;
    d.engines[worst] = 1;
    this.log(L(`${ac.callsign}: motor hararet yaptı ve kilitlendi`, `${ac.callsign}: engine overheated and seized`), ac.team, 'combat');
    if (d.engines.some((e) => e < 1)) {
      d.heat = 0.4;
      d.coolant *= 0.5;
    } else d.coolant = 0;
  }

  /**
   * Dalaşta tutunma eşiğinde uzun süre çeken pilot vrilleye düşebilir (acemide daha olası).
   * Vrilleden çıkmak birkaç saniye ve irtifa ister; yere yakınsa uçak kaybedilir.
   */
  private checkDeparture(ac: Aircraft, dt: number): void {
    if (ac.departure > 0 || ac.brain.ops.mode !== 'none') return;
    if (!ac.brain.target && !ac.brain.threat) return;
    // Vrilleye yatkın uçak tutunmanın biraz altında da (uyarısız) kaçar
    const prone = ac.spec.spinProne;
    if (ac.stallRatio < clamp(0.97 - 0.05 * (prone - 1), 0.88, 0.99) || ac.speed > stallSpeed(ac) * 1.7) return;
    const p = 0.04 * prone * Math.max(0.25, 1.25 - 0.55 * ac.skill) * (ac.damage.pilot === 1 ? 1.5 : 1);
    if (rnd() >= p * dt) return;
    ac.departure = rand(2.5, 5);
    ac.lastDepart = this.time;
    ac.departSpin = (rnd() < 0.5 ? -1 : 1) * rand(2, 3.5);
    this.log(L(`${ac.callsign}: tutunma kaybı, vrilleye girdi`, `${ac.callsign}: stalled and entered a spin`), ac.team, 'combat');
  }

  private checkGround(ac: Aircraft): void {
    const g = groundLevel(ac.pos.x, ac.pos.z);
    if (ac.pos.y - gearHeight(ac.spec) > g) return;
    if (canTouchDown(ac, ac.brain, this)) {
      touchDown(ac, ac.brain, this);
      return;
    }
    if (ac.pos.y > g) return;
    // Dalaşta vrilleden çıkamayan uçak: kovalayana "manevra düşürmesi" yazılır
    if (ac.departure > 0 || this.time - ac.lastDepart < 10) {
      const chaser = ac.brain.threat ?? ac.brain.target ?? this.lastAttacker(ac);
      if (chaser && chaser.team !== ac.team) {
        this.creditKill(ac, chaser, chaser.team);
        this.log(L(`${chaser.callsign}, ${ac.callsign} (${ac.spec.abbr}) uçağını düşürdü — vrilleden çıkamadı (manevra düşürmesi)`, `${chaser.callsign} shot down ${ac.callsign} (${ac.spec.abbr}) — could not recover from a spin (manoeuvre kill)`), chaser.team, 'kill');
        this.crash(ac, null);
        return;
      }
    }
    // Düşman ateşiyle ağır hasar almış (irtifa tutamayan, kumandası/kanadı/motoru bozuk) uçağın yere düşmesi savaşın
    // sonucudur: düşürme, hasarı veren uçağa ya da uçaksavara yazılır. "Yere çakıldı" yalnız gerçek kendi kazası içindir.
    // Ağır hasarlıysa süre sınırı yok (o hasarla üsse sürünürken düştü)
    const hitRecently = this.time - ac.lastHitTime < 300 && ac.hp < ac.hpMax * 0.75;
    if (ac.lastHitTeam >= 0 && ac.lastHitTeam !== ac.team && (isCrippled(ac) || hitRecently)) {
      const att = this.lastAttacker(ac);
      const team = att?.team ?? ac.lastHitTeam;
      this.creditKill(ac, att, team);
      const water = terrainHeight(ac.pos.x, ac.pos.z) < 0;
      const wp = att ? ac.lastHitWeapon : '';
      this.log(L(`${att?.callsign ?? 'Uçaksavar'}, ${wp ? `${wp} ile ` : ''}${ac.callsign} (${ac.spec.abbr}) uçağını düşürdü — hasarlı uçak ${water ? 'denize' : 'yere'} düştü`,
        `${att?.callsign ?? 'Flak'} shot down ${ac.callsign} (${ac.spec.abbr})${wp ? ` with a missile (${wp})` : ''} — the damaged aircraft fell ${water ? 'into the sea' : 'to the ground'}`), team, 'kill');
      this.crash(ac, null);
      return;
    }
    const water = terrainHeight(ac.pos.x, ac.pos.z) < 0;
    // Dalaştaki sağlam uçağın yere çarpması pilot hatasıdır (dalıştan geç çıkma, alçakta yanlış kestirme): seyrek ve
    // acemide daha olası; günlükte ayrı yazılır
    const fighting = !!(ac.brain.target || ac.brain.threat);
    const spun = ac.departure > 0 || this.time - ac.lastDepart < 10;
    const reason = ac.brain.ops.mode === 'landing' ? L('iniş kazası yaptı', 'crashed on landing')
      : spun ? L(`alçakta vrilleden çıkamayıp ${water ? 'denize' : 'yere'} çakıldı (pilot hatası)`, `spun in low ${water ? 'into the sea' : 'into the ground'} (pilot error)`)
      : fighting ? L(`dalaşta ${water ? 'denize' : 'yere'} çakıldı (pilot hatası)`, `flew ${water ? 'into the sea' : 'into the ground'} in a dogfight (pilot error)`)
      : water ? L('denize düştü', 'went down in the sea') : L('yere çakıldı', 'crashed into the ground');
    this.crash(ac, reason);
  }

  // ------------------------------------------------------------------ mermiler

  private updateBullets(dt: number): void {
    const list = this.bullets;
    let w = 0;
    for (let i = 0; i < list.length; i++) {
      const b = list[i];
      b.prev.copy(b.pos);
      b.vel.y -= G * dt;
      if (b.drag) b.vel.multiplyScalar(1 / (1 + b.drag * b.vel.length() * dt));
      b.pos.addScaledVector(b.vel, dt);
      b.life -= dt;
      let alive = true;
      for (const ac of this.aircraft) {
        if (ac.team === b.team || ac.status !== 'flying' || ac.onGround) continue;
        const dx = ac.pos.x - b.pos.x;
        const dz = ac.pos.z - b.pos.z;
        if (dx * dx + dz * dz > 90000) continue;
        if (b.proximity && b.burstRadius > 0 && ac.pos.distanceTo(b.pos) < b.burstRadius * 0.8) {
          this.burst(b);
          alive = false;
          break;
        }
        const hb = hitBoxOf(ac.spec);
        if (!segmentHitsSphere(b.prev, b.pos, ac.pos, hb.bound + 20)) continue;
        // Hedefe göre bağıl mermi yolu (hedef de bu adımda ilerledi)
        _rs.subVectors(b.prev, ac.prevValid ? ac.prevPos : ac.pos);
        _re.subVectors(b.pos, ac.pos);
        _rt.crossVectors(ac.fwd, ac.upv);
        const hit = segmentHitsAircraft(hb, ac.fwd, ac.upv, _rt, _rs, _re);
        if (hit) {
          const owner = b.ownerId > 0 ? this.aircraftById(b.ownerId) ?? null : null;
          _v.copy(ac.pos).add(_re.lerp(_rs, 1 - hit.t));
          this.events.push({ kind: 'hit', pos: _v.clone() });
          this.hitAircraft(ac, b.damage, b.caliber, b.vel, owner, owner?.callsign ?? b.sourceName, b.team, b.belt ?? null, hit.zone);
          if (b.ownerId < 0) this.creditAA(-b.ownerId, ac);
          alive = false;
          break;
        }
      }
      if (!alive) continue;
      const g = groundLevel(b.pos.x, b.pos.z);
      if (b.pos.y <= g) {
        b.pos.y = g;
        this.events.push({ kind: 'groundHit', pos: b.pos.clone(), water: terrainHeight(b.pos.x, b.pos.z) < 0 });
        this.bulletHitsGround(b);
        continue;
      }
      if (b.life <= 0) {
        if (b.burstRadius > 0) this.burst(b);
        continue;
      }
      list[w++] = b;
    }
    list.length = w;
  }

  /** Kendini imha eden / yakınlık tapalı orta kalibre mermi patlaması. */
  private burst(b: Bullet): void {
    this.events.push({ kind: 'flak', pos: b.pos.clone(), size: 0.5 });
    for (const ac of this.aircraft) {
      if (ac.team === b.team || ac.status !== 'flying' || ac.onGround) continue;
      const d = ac.pos.distanceTo(b.pos);
      if (d < b.burstRadius) {
        _dir.subVectors(ac.pos, b.pos);
        this.markSplash(ac, _dir, false);
        this.hitAircraft(ac, b.damage * (1 - d / b.burstRadius) * 0.8, 'cannon', _dir, null, b.sourceName, b.team);
        if (b.ownerId < 0) this.creditAA(-b.ownerId, ac);
      }
    }
  }

  /** Taciz ateşi: yer hedefinin yakınına düşen mermi hasar verir. */
  private bulletHitsGround(b: Bullet): void {
    if (b.ownerId <= 0) return;
    for (const s of this.structures) {
      if (s.team === b.team || s.destroyed || this.teams[s.team]?.shield) continue;
      const d = dm.hypot2(s.pos.x - b.pos.x, s.pos.z - b.pos.z);
      if (d < s.def.radius + 15) {
        const fl = this.aircraftById(b.ownerId)?.flight;
        this.damageStructure(s, b.damage * 0.35 * (b.belt?.ground ?? 1), b.sourceName, b.team, fl?.id ?? 0);
      }
    }
  }

  private updateRockets(dt: number): void {
    const list = this.rockets;
    let w = 0;
    for (const r of list) {
      rocketStep(r.vel, r.burn > 0, r.def, dt);
      r.burn -= dt;
      r.pos.addScaledVector(r.vel, dt);
      r.life -= dt;
      const g = groundLevel(r.pos.x, r.pos.z);
      if (r.pos.y <= g) {
        r.pos.y = g;
        this.explodeGround(r.pos, r.blastRadius, r.damage, r.team, r.sourceName, r.flightId);
        continue;
      }
      if (r.life > 0) list[w++] = r;
    }
    list.length = w;
  }

  private updateBombs(dt: number): void {
    const list = this.bombs;
    let w = 0;
    for (const b of list) {
      b.vel.y -= G * dt;
      b.pos.addScaledVector(b.vel, dt);
      const g = groundLevel(b.pos.x, b.pos.z);
      if (b.pos.y <= g) {
        b.pos.y = g;
        this.explodeGround(b.pos, b.blastRadius, b.damage, b.team, b.ownerName, b.flightId);
      } else list[w++] = b;
    }
    list.length = w;
  }

  private explodeGround(pos: Vector3, blast: number, damage: number, team: number, source: string, flightId = 0): void {
    this.events.push({ kind: 'groundExplosion', pos: pos.clone(), size: blast });
    // Taksideki uçak açıkta: yanına düşen bomba onu yok eder
    for (const a of this.aircraft) {
      if (a.brain.ops.mode !== 'taxi' || a.status !== 'flying' || a.team === team || this.teams[a.team]?.shield) continue;
      if (dm.hypot2(a.pos.x - pos.x, a.pos.z - pos.z) < blast * 0.45 + a.spec.length * 0.3) this.crash(a, L('takside bombayla vuruldu', 'was hit by a bomb while taxiing'));
    }
    for (const s of this.structures) {
      // Korumadaki tarafın üssü: hangardaki uçaklar da yok olmaz
      if (s.team === team || s.destroyed || this.teams[s.team]?.shield) continue;
      const d = dm.hypot2(s.pos.x - pos.x, s.pos.z - pos.z);
      let dmg = 0;
      if (s.airbase && s.airbase.bombHit(pos.x, pos.z, blast, damage)) dmg = damage * 0.4;
      // Büyük yapıda bomba ancak çevresindeki binaları yıkar: merkeze yakın isabet daha etkili
      const edge = d - s.def.radius;
      if (edge < blast) dmg = Math.max(dmg, damage * (edge <= 0 ? 0.55 + 0.45 * (1 - d / s.def.radius) : 0.55 * (1 - edge / blast)));
      if (dmg <= 0) continue;
      // Hangardaki uçaklar
      const shelter = s.airbase?.upgrades.has('revetments') ? 0.3 : 1;
      if (s.airbase && d < 700 && s.airbase.inventory.length > 0 && rnd() < 0.08 * (damage / 95) * shelter) {
        const idle = s.airbase.inventory.filter((a) => a.status !== 'airborne');
        if (idle.length) {
          const af = idle[Math.floor(rnd() * idle.length)];
          s.airbase.removeAirframe(af);
          s.airbase.lostCount++;
          this.log(L(`${s.name}: hangarda bir ${SPECS[af.specId].abbr} yok edildi`, `${s.name}: a ${SPECS[af.specId].abbr} destroyed in the hangar`), team, 'strike');
        }
      }
      this.damageStructure(s, dmg, source, team, flightId);
    }
  }

  damageStructure(s: Structure, dmg: number, source: string, team: number, flightId = 0): void {
    // Korumadaki taraf (oyundan ayrılan oyuncu): yapıları hasar almaz
    if (s.destroyed || this.teams[s.team]?.shield) return;
    s.lastHit = this.time;
    // Kamuflaj ve sahte mevziler: uçaksavar bataryaları daha az isabet alır
    if (s.aa && this.teams[s.team]?.research.has('hd_camo')) dmg *= 0.75;
    // Mevzi tahkimatı: seviye 3 ve 4 başına hasar −%15
    if (s.aa && s.aa.level > 2) dmg *= 1 - 0.15 * (s.aa.level - 2);
    const before = s.hp;
    s.hp = Math.max(0, s.hp - dmg);
    // Görev sonucu: saldıran kolun hanesine; savunan tarafın bu bölgedeki devriyesinin hanesine
    const done = before - s.hp;
    const fl = flightId ? this.flightById(flightId) : undefined;
    if (fl) {
      fl.stats.anyDamage += done;
      if (fl.plan.targetStructureId === s.id) fl.stats.targetDamage += done;
    }
    for (const f of this.flights) {
      if (f.team !== s.team || f.plan.type !== 'cap' || f.phase !== 'action' || !f.plan.targetPos) continue;
      if (dm.hypot2(f.plan.targetPos.x - s.pos.x, f.plan.targetPos.z - s.pos.z) < f.plan.patrolRadius + 3000) f.stats.areaDamage += done;
    }
    this.teams[team]?.research.award((before - s.hp) * 0.5);
    if (s.hp <= 0) {
      this.teams[team]?.research.award(250);
      this.earn(team, Math.round(STRUCTURE_COST[s.kind] * STRUCTURE_REWARD), `${L('Yıkılan düşman yapısı', 'Enemy structure destroyed')}: ${s.def.name}`, 'wreck');
      this.events.push({ kind: 'structureDestroyed', id: s.id });
      if (team !== s.team) this.noteQuest(team, { k: 'wreck', aa: !!s.aa, mission: fl?.plan.type ?? null });
      s.repairing = false;
      this.log(L(`${source}: ${s.name} imha edildi!`, `${source}: ${s.name} destroyed!`), team, 'strike');
      if (s.factory) {
        s.factory.queue.length = 0;
        s.factory.gunQueue.length = 0;
      }
      return;
    }
    const last = this.hitLogTimes.get(s.id) ?? -1e9;
    if (this.time - last > 6) {
      this.hitLogTimes.set(s.id, this.time);
      // Ayaktaki yapı en az %1 yazar: binde birkaçı kalan üs "%0" görünüyor, yıkıldı sanılıyordu (2026-12-28, oyuncu bildirimi #116)
      const left = Math.max(1, Math.round((s.hp / s.maxHp) * 100));
      this.log(L(`${s.name} vuruldu (%${left} sağlam)`, `${s.name} hit (${left}% intact)`), team, 'strike');
    }
  }

  private updateFlak(dt: number): void {
    let w = 0;
    for (const sh of this.flak) {
      sh.t -= dt;
      if (sh.t > 0) {
        this.flak[w++] = sh;
        continue;
      }
      this.events.push({ kind: 'flak', pos: sh.pos, size: 1 });
      for (const ac of this.aircraft) {
        if (ac.team === sh.team || ac.status !== 'flying' || ac.onGround) continue;
        const d = ac.pos.distanceTo(sh.pos);
        // Yakına düşen patlamayı mürettebat görür: kol zikzağa başlar
        if (d < 400) {
          ac.flakTime = this.time;
          if (ac.flight) ac.flight.flakTime = this.time;
        }
        if (d < sh.radius) {
          _dir.subVectors(ac.pos, sh.pos);
          // Parçacıklar: birkaç ayrı isabet
          const hits = d < sh.radius * 0.4 ? 3 : 1;
          this.markSplash(ac, _dir, hits > 1);
          for (let k = 0; k < hits; k++) {
            this.hitAircraft(ac, (sh.damage * (1 - d / sh.radius)) / hits, 'cannon', _dir, null, sh.sourceName, sh.team);
          }
          this.creditAA(sh.structId, ac);
        }
      }
    }
    this.flak.length = w;
  }
}

export function clonePlan(p: MissionPlan): MissionPlan {
  return {
    ...p,
    targetPos: p.targetPos?.clone() ?? null,
    waypoints: p.waypoints.map((w) => w.clone()),
  };
}

export type { AircraftSpec };
