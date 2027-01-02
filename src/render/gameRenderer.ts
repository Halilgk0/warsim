import * as THREE from 'three';
import { BuildGrid, FootprintGhost, RangeRing, RoadGhost, RoadLayer, RoadMarks, type GridFrame } from './roads';
import type { Bullet, World } from '../sim/world';
import type { Aircraft } from '../sim/aircraft/aircraft';
import { STRUCTURE_DEFS, STRUCT_GLYPH, type Structure, type StructureKind } from '../sim/structures/structure';
import { FIRE_RADIUS } from '../sim/structures/fireStation';
import { SHOPS } from '../sim/economy';
import { fireVehicle } from './fireVehicles';
import { Traffic } from './traffic';
import { Birds } from './birds';
import { Hearth } from './hearth';
import { groundMatU } from './groundMaterial';
import { AA_WEAPONS, AASite } from '../sim/structures/airDefense';
import { detectProbabilityAt } from '../sim/structures/radar';
import { RUNWAY_HALF, corridorMargin } from '../sim/structures/airbase';
import { TAXI_V } from '../sim/structures/taxi';
import { turretWorldPos } from '../sim/ai/gunner';
import { groundLevel, loadMap, terrainEdits, terrainMap } from '../sim/terrain';
import { gearHeight } from '../sim/aircraft/flightModel';
import { MAPS } from '../sim/maps';
import { CameraRig } from './camera';
import { TerrainView, setRockDetail, waterU } from './terrain';
import { AutoResolution } from './autoRes';
import { StructureRings, StructureView, muzzleDevice, parkedLooks, placeKeyOf, viewRadius } from './structures';
import { backgroundModels, modelReady } from './modelLoad';
import { WRECK_PARTS, aircraftMaterials, attachStores, buildAircraftModel, buildStoreMeshes, fractureModel, groundLift, modelBuilt, parkedParts, propU, releaseRich, requestSkin, setTextureUploader, tearStores, wantRich, type AircraftModel, type WreckPart } from './models';
import { Wrecks } from './wreck';
import type { SimEvent } from '../sim/world';
import { Scenery } from './scenery';
import { baseRects } from './groundPaint';
import { DecorLayer } from './decor';
import { skipHidden } from './props';
import { FarmLayer } from './farms';
import { bombGeometry } from './munitions';
import { clearHook, computeLandcover, setClearings } from './landcover';
import type { Circle } from './landcoverGen';
import { Debris, Effects, ParachuteViews, Tracers, type TrailKind } from './effects';
import { RocketViews } from './rockets';
import { LockCone } from './lockCone';
import { PALETTE } from './palette';
import { Atmosphere, WIND, sunAt, worldHour } from './atmosphere';
import { warmFlames, type NozzleState } from './nozzle';
import { sigma, soundSpeed } from '../sim/atmosphere';
import { ShadowRig } from './shadows';
import { SelfShadows, SLOTS, type SelfShadowCaster } from './selfShadow';
import { setSkinGround, skinBurn } from './skin';
import { RICH } from '../platform';
import { Bloom, setFxNight } from './bloom';
import { Contrails, contrailAmount } from './contrails';
import { MissileViews } from './missiles';
import { DecoyViews } from './decoys';
import { BurnerGlow } from './burnerGlow';
import { VaporCones, vaporAmount } from './transonic';
import { Clouds, cloudU } from './clouds';
import { Mist } from './mist';
import { Snowfall } from './snowfall';
import { Rain } from './rain';
import { RainMap } from './rainMap';
import { Weather, rainOf } from './weather';
import { wetU } from './wet';
import { smoothstep } from '../core/math';
import { archBakedMaterial, archMaterial, archU, archView, setArchCut } from './arch';
import { VEHICLE_SNOW } from './vehicleModels';
import { scaffoldMaterial } from './construction';
import { glBare, glLevel, glPlain, glStep, glThin } from '../glGuard';
import { compileAll, compileVisible, emptyable, gpuDone, skipEmpty, warmMesh, warmShadowDepth, quietShaders } from './warm';
import { updateLamps } from './lamps';
import { applyFestive, festiveTick, removeFestive, type FestiveView } from './festive';
import { FestiveFx } from './festiveFx';
import { SANTA_RADIUS, SPARKLE_POINTS, SantaRig } from './santa';
import { SANTA } from '../sim/santa';
import { equippedSkin, skinVersion, skinsFor, type SkinDef } from '../skins';
import { SPECS, type AircraftSpec } from '../sim/aircraft/specs';
import { LOOKS } from '../edition';
import { FLORA_DIST, QUALITY_RANK, device, modelDetail, onSettingsChange, quality, rateDevice, setModelDetail, settings, weatherLevel } from '../ui/settings';
import { applyAniso } from './aniso';
import { winterOn } from '../ui/xmas';
import { crewCam, crewView } from './groundCrew';
import { SNOW_Q, compileAs, markSnowQ, setSnowMap, setSnowQ, snowQMeshes, snowQRev } from './snow';
import { plantShadow, plantShadowMaterial } from './plantShadow';
import { L } from '../i18n';
import { gpuInfo, type GpuInfo } from '../diag';

const TRAIL_N = 90;
const TRAIL_DT = 0.12;
const MAX_AC = 256;
/**
 * Yapının tabanından (köşesinden) ormana uzaklık (m). Ağaçlar ~20 m boyunda, kamera en çok 15°'ye yatar: 25 m'de orman yatık
 * bakışta evin önünü kapatıyordu (2026-12-17, oyuncu bildirimi #96).
 */
const WOOD_GAP = 50;
/** Yükleme ekranında ekran kartına bir kerede verilecek zemin boyası (ms). */
const SLICE_MS = 30;
/** Bu hızın altında (piksel / ms) ekran kartı zayıf: zeminin tamamı Düşük'te bile 2 sn'den uzun sürerdi. */
const WEAK_RATE = 1200;
/** Telefon ve tablet: bellek dar (fitGround). */
const LOW_MEMORY = window.matchMedia('(pointer: coarse)').matches;

export type Pick = { kind: 'aircraft'; ac: Aircraft } | { kind: 'structure'; s: Structure } | null;

interface AircraftView {
  ac: Aircraft;
  root: THREE.Group;
  model: AircraftModel;
  /** Askılardaki mühimmat ağları (ac.stores.slots sırasıyla). */
  stores: (THREE.InstancedMesh | null)[];
  /** Simülasyon adımları arasında ara değerlenmiş konum ve yönelim (titremesiz hareket). */
  ip: THREE.Vector3;
  iq: THREE.Quaternion;
  shadow: THREE.Mesh;
  trail: THREE.Line;
  trailBuf: Float32Array;
  trailHead: number;
  trailCount: number;
  lastSample: number;
  lastMuzzle: number;
  /** Alevin sırası: sonraki namlu ağzı (model.guns). */
  gunAt: number;
  trailColor: THREE.Color;
  label: HTMLDivElement;
  visible: boolean;
  /** Küçük ayrıntılar çiziliyor mu (ekrandaki boyuta göre, eşikte gidip gelmesin diye payla). */
  fine: boolean;
  /** Blender modelinde seyrek geometri çiziliyor mu (uzakta; payla). */
  lod: boolean;
  /** Türün Blender modeli yüklü mü (değilse yüklenince model yerinde yenilenir; düşük ayrıntıda hep evet). */
  skinReady: boolean;
  /** Hareketli parçaların o anki konumu (rad; takım 0 kalkık … 1 inik): kumandaya yumuşakça yaklaşır. */
  /**
   * Kumanda yüzeyleri ve hareketli parçaların anlık açıları. bay: bomba kapakları (0 kapalı, 1 açık); drop: son bombadan
   * bu yana süre; bombs: önceki karedeki bomba sayısı. rato: kalkış roketlerinin durumu (0 takılı, 1 yanıyor, 2 atıldı),
   * ratoT yanma süresi.
   */
  surf: { ail: number; ele: number; rud: number; flap: number; brake: number; slat: number; gear: number; chk: number; bay: number; drop: number; bombs: number; rato: number; ratoT: number; wing: number; steer: number };
  /** Yer ölçeğinin payı (1: pistteki ölçek, 0: havadaki): kalkış ve inişte yükseklikle yumuşakça geçer. */
  low: number;
  /** Takside (1) park eden uçaklar gibi gerçek boyda; piste girerken pistteki ölçeğe geçer (0). */
  road: number;
  /** Tekerlerin bastığı kaplamanın kotu (m; slabTop, kaplamadan kaplamaya yumuşakça; eksi: daha bilinmiyor). */
  slab: number;
  /** Park yerinde, motoru daha ateşlemedi. */
  cold: boolean;
  /** Uçağa özgü sayı (0–1; kimlikten): takımın toplandığı yükseklik, bacakların sırası, pistte burnun salınımı. */
  own: number;
  /** Parçalanmış uçak (kanadı ya da kuyruğu koptu): ana ağlar parçalara bölündü, kopanlar gizli. */
  broken?: Set<WreckPart>;
  parts?: Partial<Record<WreckPart, THREE.Group>>;
  /** Yılbaşı görünümü (erken erişim, oyuncunun uçağında; festive.ts) ve takılı görünümün kimliği ('' yok). */
  fest?: FestiveView | null;
  festKey?: string;
  /** Boya görünümüyle parçalanan uçağın kaplaması (kırık parçalar da o boyayla). */
  coat?: ((m: THREE.Material) => THREE.Material) | null;
  /** Noel Baba'nın kızağı (sim/santa.ts; render/santa.ts) ve sim tozunun birikmiş kıvılcım payı. */
  santa?: SantaRig;
  sparkAcc?: number;
  auraAcc?: number;
}

const _jq = new THREE.Vector3(0, 1, 0);
/** Eklemi menteşe ekseninde döndür (eksen yoksa dikey). */
const _tAim = new THREE.Vector3();
const _rainAt = new THREE.Vector3();
const _tLoc = new THREE.Vector3();
const _tRest = new THREE.Vector3(0, 0, -1);
const KULE = ['kule0', 'kule1', 'kule2', 'kule3', 'kule4'];
const NAMLU = ['namlu0', 'namlu1', 'namlu2', 'namlu3', 'namlu4'];
const _tInv = new THREE.Quaternion();
const _tGoal = new THREE.Quaternion();
const _rp = new THREE.Vector3();
/** Paraşütle sarkan kapsülün duruşu: dikey, paraşüt üstte (yerel y yukarı). */
const _ratoUp = new THREE.Quaternion();
/** Askıdayken kapsülün ekseni (yerel y) uçağın burnuna (yerel z) bakar. */
const _podFwd = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2);
/** Ar 234 C'nin kalkış roketi nozulları ve askıları (model ekseninde; models.ts ar234c ile aynı). */
const RATO_NOZZLE: [number, number, number][] = [[3.85, -0.12, -1.05], [-3.85, -0.12, -1.05]];
/** Walter HWK 109-500'ün yanma süresi (sn). */
const RATO_BURN = 30;

function hingeTo(j: THREE.Object3D | undefined, a: number): void {
  if (j) j.quaternion.setFromAxisAngle((j.userData.axis as THREE.Vector3 | undefined) ?? _jq, a * ((j.userData.k as number | undefined) ?? 1));
}
const noHinge = (): void => undefined;

/** Kamera gözle görülür kadar oynadı mı (yumuşatma son hanelerde sonsuza dek kıpırdar). */
function moved(a: THREE.Matrix4, b: THREE.Matrix4, dist: number): boolean {
  const slack = dist * 3e-5;
  for (let i = 0; i < 15; i++) if (Math.abs(a.elements[i] - b.elements[i]) > (i < 12 ? 1e-5 : slack)) return true;
  return false;
}
const clampN = (x: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, x));
/** Pist betonunun araziden yüksekliği (structures.ts: pist kutusu 1,2 m). */
const RUNWAY_TOP = 1.2;
/**
 * Üssün kaplamalarının üst kotu (m; structures.ts buildAirbase ve airfieldGrounds): taksideki ve pist başındaki uçağın tekeri bastığı
 * betona değsin. u: pist boyunca, v: pist ekseninden aprona doğru.
 */
function slabTop(u: number, v: number): number {
  const a = Math.abs(u);
  if (a > 1161) return 0.95;
  if (Math.abs(v) < 38) return a > RUNWAY_HALF ? 1 : Math.abs(v) < 32 ? RUNWAY_TOP : 1.05;
  return v > TAXI_V + 11 ? 0.9 : 1;
}
/** Park yerindeki uçağın motoru, harekete geçmeden bu kadar önce ateşler (sn). */
const ENGINE_CATCH = 1.7;

/**
 * Küçük ayrıntıların (cam, koyu parçalar, pilot, lambalar, küçük eklemler) çizildiği en küçük ekran yarıçapı
 * (CSS piksel). Bu boyutta kanopi ve namlular 1–2 pikselin altında kalır; gizlenince fark görünmez, kalabalık kolda
 * çizim sayısı yarıya iner. Video kaydında yarısı.
 */
const FINE_PX = 10;
/**
 * Blender modelinde seyrek geometriye geçilen ekran yarıçapı (CSS piksel): aynı doku, üçgenin %20–40'ı. Bu boyutta (kanat
 * açıklığı ekranın yüksekliğinin ~beşte biri, telefonda) seyreltme görünmez; kalabalık gökte uçak başına üçgen üçte bire iner.
 */
const LOD_PX = 45;
/** Uçağın ekran yarıçapı bunu geçince 4K dokusu istenir (CSS pikseli; masaüstü uygulamasının Ultra'sı). */
const RICH_PX = 130;
/** Masaüstü uygulamasının Ultra'sında takip edilen uçağa en yakın uzaklık: modelin yarıçapının bu katı (kanat ucu ekrana değer). */
const RICH_CLOSE = 1.25;
/** Art yakıcı alevinde ışın başına en çok adım (nozzle.ts; ekranda küçük uçakta kendiliğinden azalır). */
const FLAME_STEPS = { low: 10, medium: 16, high: 26, ultra: 40 } as const;
/** Buhar konisinin ışın adımları (yarı başına). */
const VAPOR_STEPS = { low: 9, medium: 14, high: 24, ultra: 36 } as const;
const _noz: NozzleState = { open: 0, flame: 0, spool: 0, mach: 0, sigma: 1, time: 0, night: 0 };

/** Kurulacak yolun önizlemesi: b yoksa yalnız başlangıç işareti. */
export interface RoadPreview {
  ax: number;
  az: number;
  bx?: number;
  bz?: number;
  ok: boolean;
}

export interface Ghost {
  kind: StructureKind;
  x: number;
  z: number;
  heading: number;
  ok: boolean;
}

const _v = new THREE.Vector3();
const _w = new THREE.Vector3();
const _dark = new THREE.Color();
/** Yapı etiketleri: bu karede görünen üs ve fabrika etiketleri (çakışma denetimi). */
const _bases: { lbl: HTMLDivElement; x: number; y: number; w: number; h: number }[] = [];
const _facs: { lbl: HTMLDivElement; x: number; y: number; w: number; h: number }[] = [];
const _acVel = new THREE.Vector3();
const _aaDir = new THREE.Vector3();
const _aaGround = new THREE.Vector3();
const _shotTip = new THREE.Vector3();
const _shotSim = new THREE.Vector3();
/** Uçaksavar iz mermisinin namlu ucundan sim yoluna oturduğu süre (sn): ~900 m/sn'de ~350 m. */
const TRACER_SETTLE = 0.4;
const _m = new THREE.Matrix4();
const _frustum = new THREE.Frustum();
const _sphere = new THREE.Sphere();
const _q = new THREE.Quaternion();
const _s = new THREE.Vector3();
const _up = new THREE.Vector3(0, 1, 0);
/** Uçağın yan ekseni (sol kanat): gövdenin burun açısı onun etrafında. */
const _side = new THREE.Vector3(1, 0, 0);
const _white = new THREE.Color(0xffffff);
/** Noel Baba'nın simgesi, izi ve etiketi altın. */
const _santaGold = new THREE.Color(0xffc94a);
const _glit = new THREE.Vector3();
const _glitCarry = new THREE.Vector3();
const SANTA_TRAIL = new THREE.Color(0xfff0c0);
const _glow = new THREE.Color();

/**
 * Çizici. Derinlik düz (24 bit); ölçek 40 m'den 90 km'ye değişse de yakın düzlem kameranın yerden yüksekliğiyle büyüdüğü için
 * uzaktaki yollar ve pistler titremez (camera.ts apply). Eskiden logaritmikti: her piksel kendi derinliğini yazınca ekran kartı
 * örtülen pikseli boyamadan eleyemiyordu. Piksel başına yük telefon ayarında %62, Yüksek'te %49 azaldı (2026-12-13 ölçümü).
 * Logaritmik yol video kaydında (kamerasının yakın düzlemi sabit) ve derinliği 24 bitten az cihazda kalır.
 * İki ekran kartlı bilgisayarda güçlü kart istenir (yoksa tarayıcı çoğu zaman dahili kartı seçer; 2026-11-25).
 */
function makeRenderer(record: boolean): THREE.WebGLRenderer {
  const powerPreference = 'high-performance';
  if (!record && !(import.meta.env.DEV && /[?&]logz/.test(location.search))) {
    const canvas = document.createElement('canvas');
    // Ekran kartı daha önce çöktüyse kenar yumuşatma yok (glGuard.ts): çizim yüzeyi dörtte bire iner
    const antialias = glLevel() === 0;
    const context = canvas.getContext('webgl2', { alpha: true, depth: true, stencil: false, antialias, premultipliedAlpha: true, powerPreference });
    if (context) {
      return new THREE.WebGLRenderer({ canvas, context, antialias, powerPreference, logarithmicDepthBuffer: (context.getParameter(context.DEPTH_BITS) as number) < 24 });
    }
  }
  return new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true, preserveDrawingBuffer: record, powerPreference });
}

export class GameRenderer {
  readonly renderer: THREE.WebGLRenderer;
  /** Ekran kartının adı ve yazılımla çizilip çizilmediği (diag.ts). */
  readonly gpu: GpuInfo;
  readonly scene = new THREE.Scene();
  readonly camera = new THREE.PerspectiveCamera(45, 1, 10, 200000);
  readonly rig: CameraRig;
  selectedAircraftId: number | null = null;
  selectedStructureId: number | null = null;
  /** Rotası gösterilecek kol. */
  routeFlightId: number | null = null;
  /** Görev planlayıcı önizlemesi. */
  plannerRoute: THREE.Vector3[] | null = null;
  /** Planlayıcının devriye bölgesi (yoksa null). */
  plannerArea: { x: number; z: number; r: number } | null = null;
  ghost: Ghost | null = null;
  /** Yol önizlemesi ve yerleşim ızgarası (inşa kipinde Game doldurur). */
  roadGhost: RoadPreview | null = null;
  gridFrame: GridFrame | null = null;
  /** Yol çizerken vurgulanan yolların sahibi (yol kipinde Game verir; yoksa null). */
  roadMarkTeam: number | null = null;
  playerTeam = 0;
  /**
   * Çok oyunculu (2026-12-20, kullanıcı kararı: seçili görünümler öteki oyunculara da görünür): öbür insan tarafların takılı
   * görünümleri (taraf → uçak türü → görünüm; oda başlangıcından, sunucu hesabın takılı görünümlerini verir). Yerel tarafınki
   * skins.ts'ten. Değişince setTeamLooks.
   */
  private teamLooks: ReadonlyMap<number, Readonly<Record<string, string>>> | null = null;
  private teamLooksVer = 0;
  /** Yapıların takım halkaları (sinematik kayıtta kapalı). */
  rings = true;
  /** Tuvalin ekrandaki yeri: etiketler her karede okur, tarayıcıya sormak düzeni yeniden hesaplatıyordu. */
  private domRect = new DOMRect();

  private world: World | null = null;
  private lastTime = 0;
  /** Son simülasyon adımından bu yana geçen oran (0..1). */
  private alpha = 1;
  private terrain: TerrainView;
  readonly atmosphere: Atmosphere;
  /** Güneş gölgesi (yalnız Yüksek kalite). */
  readonly shadows: ShadowRig;
  private readonly selfShadows: SelfShadows;
  /** Masaüstü uygulamasının Ultra'sı: 4K uçak dokuları, iki kat keskin uçak gölgesi (platform.ts RICH). */
  private rich = false;
  /** Parlama ışığı ve ışık huzmeleri (yalnız Yüksek ve Ultra, ışık ayarıyla; bloom.ts, shafts.ts). */
  private readonly bloom: Bloom;
  /** Sabah pusu (ışık ayarı Tam). */
  private readonly mist = new Mist();
  readonly clouds: Clouds;
  /** Yağmur (normal haritada, hava olayları açıkken; rain.ts) ve damlaların çarptığı yüzeylerin haritası (rainMap.ts). */
  readonly rain: Rain;
  private readonly rainMap: RainMap;
  /** Kar yağışı (kış haritasında ara sıra; snowfall.ts). */
  readonly snowfall: Snowfall;
  /** Hava olayları (weather.ts): yerden yere değişen bulut, güneş ve yağmur. */
  readonly weather = new Weather();
  /** Ekranda yağmur ya da ıslak yüzey çiziliyor (takılma önerisi, perfWatch.ts). */
  get rainy(): boolean {
    return this.wx > 0 && (this.weather.here.rain > 0.05 || this.wetNow.x > 0.05);
  }

  /** Çizilen hava basamağı (ui/settings.ts weatherLevel; 0: hava olayı yok). */
  private wx = 0;
  /**
   * Taban piksel oranı (çözünürlük ayarı bunun katı): cihazınki, en çok 2. Düşük kalitede 1,5 (telefonda sahne piksel sayısı
   * ~%44 azalır, keskinlik az düşer; arayüz yazıları DOM'da, etkilenmez); ekran kartı hızlıysa (sharpLow) ya da oyuncu "Tam"
   * çözünürlüğü seçtiyse 2.
   */
  private get baseRatio(): number {
    const { quality: q, resolution: r } = settings.graphics;
    if (this.weak || glLevel() > 0) return Math.min(window.devicePixelRatio, [1.25, 1, 0.75, 0.6][Math.min(3, glThin())]);
    return Math.min(window.devicePixelRatio, q !== 'low' || r === '1' || (r === 'auto' && this.sharpLow) ? 2 : 1.5);
  }
  /** Düşük kalitede de 2× keskinliğe yetecek kadar hızlı ekran kartı (warm ölçer). */
  private sharpLow = false;
  /** Zayıf ekran kartı (paintSliced ölçer; giriş seviyesi telefonlar): küçük zemin dokusu, düşük piksel oranı. */
  private weak = false;
  private readonly resAuto = new AutoResolution();
  /** Video kaydı: çözünürlük sabit. */
  private fixedBuffer = false;
  /** Boyalı zeminin seçildiği ekran ölçüsü (fitGround; 0: daha seçilmedi) ve netlik payı. */
  private groundFit = 0;
  private groundBias = 0;
  /** Zemine gölgesi işlenen görünümler (kare başına yeniden doldurulur). */
  private readonly shadowRoots: THREE.Object3D[] = [];
  /** Uçakların malzemeleri için boş ağlar (warm.ts). */
  private readonly acWarm = new THREE.Group();
  /** Gölgeli gölgelendiriciler derleniyor. */
  /** Gölgeli sürümleri derlenmekte olan kar ayrıntısı (−1: beklenen yok). */
  private shadowFor = -1;
  /** Günün saatine eklenen kaydırma (saat; kayıt kipi çekimin saatini ayarlar). */
  clockShift = 0;
  private scenery: Scenery;
  /** Harekâtın süsleri: köyler, tek evler, yıkıklar, terk edilmiş madenler (decor.ts). */
  private decor: DecorLayer;
  /** Haritanın çiftlikleri: yakında ayrıntılı model, uzakta kutular (yerleri scenery.ts seçer). */
  private farms: FarmLayer;
  private clearKey = '';
  private views = new Map<number, AircraftView>();
  /** Uçak modeli ayrıntısı (kalite ayarı: 0 low-poly, 1 yüksek çözünürlük). */
  private get modelDetail(): number {
    return modelDetail();
  }
  /** Ekran kartına gidecek Blender dokuları (models.ts uploadTextures): kare başına bir. */
  private readonly uploads: { t: THREE.Texture; done: () => void }[] = [];
  /** Ekran kartına gitmeyi bekleyen doku var mı (kareler sürsün). */
  get uploading(): boolean {
    return this.uploads.length > 0;
  }
  /** Son iki çizim arasında kamera oynadı ya da hazırlık sürüyor (boyanan zemin, kurulan yapı, süs, çiftlik): duran oyun seyrek çizilir, game.ts. */
  unsettled = true;
  private readonly drawnFrom = new THREE.Matrix4();
  private paintSeen = 0;
  /** Bu karede kurulmayı bekleyen yapı görünümü. */
  private viewsLeft = 0;
  /** Arka planda hazırlanan ayrıntı (prepareModels); yoksa null. */
  private detailNext: number | null = null;
  /** Hazırlık ağlarının (acWarm) ayrıntısı. */
  private warmFor = -1;
  /** Çizilen kar ayrıntısı (SNOW_Q) ve arka planda hazırlanan. */
  private snowQ = SNOW_Q[settings.graphics.quality] ?? 1;
  /** Islak yüzey sürümü (wet.ts; 0 kuru, 1–3 hava olayları düzeyi), kuru geçen süre ve arka planda önceden derlenen sürüm. */
  private wetWant = 0;
  private dryFor = 0;
  private wetWarm = -1;
  private wetWait = 0;
  /** Kameranın yerine inen güneşin payı (clouds.ts lightAt), hesaplandığı yer ve sonraki hesaba kalan süre. */
  private sunShare = 1;
  private sunIn = 0;
  private readonly sunEye = new THREE.Vector3(0, -1e9, 0);
  private readonly wetNow = new THREE.Vector4();
  private mapSure = 0;
  private snowQNext = this.snowQ;
  /** Görülen kar kalitesi sayacı (snow.ts snowQRev). */
  private snowQSeen = 0;
  /** Yılbaşı görünümlerinin son durumu (seçim sürümü, ayar, oyuncu takımı): değişince uçaklar yeniden giydirilir. */
  private festKey = '';
  /** Noel Baba'nın sim tozu ve hediyeleri efektler kapalıyken de çizilir (bu oyun saatine dek; kızak varken uzar). */
  private santaFxTill = 0;
  /** Gece mi (güneş ufkun 6° altında): oyun Noel Baba'nın gelişi için okur (sim/santa.ts SantaSky.night). */
  nightNow = false;
  /** Sinematik çekimde de kamera ile baktığı nokta arasındaki bulut açılsın (kayıt kipi, çekim seçeneği). */
  cinemaClearClouds = false;
  /** Yapı duman sütunlarının ömür çarpanı (kayıt kipi, çekim seçeneği; oyunda 1). */
  cinemaSmoke = 1;
  private structViews = new Map<number, StructureView>();
  /** Uçaksavar mermisinin çıkış kayması (namlu ucu − sim'in çıkış noktası); ilk görüldüğünde bulunur, null: kayma yok. */
  private readonly shotOff = new WeakMap<Bullet, THREE.Vector3 | null>();
  /**
   * Uçaksavar iz mermisi sim'de çukurun üstündeki noktadan çıkar (AASite.gunPoint); çizimde ateşleyen namlunun ucundan
   * (alevle aynı namlu) çıkıp TRACER_SETTLE saniyede sim yoluna oturur. Kayma birkaç metre: oturduğu yerde görünmez.
   */
  private readonly tracerShift = (b: Bullet, out: THREE.Vector3): boolean => {
    const w = this.world;
    if (!w || b.born === undefined || b.mount === undefined || b.shot === undefined) return false;
    const age = w.time - b.born;
    if (age >= TRACER_SETTLE) return false;
    let o = this.shotOff.get(b);
    if (o === undefined) {
      o = null;
      const s = w.structureById(-b.ownerId);
      const m = s?.aa?.mounts[b.mount];
      const v = s && this.structViews.get(s.id);
      if (s && m && v && v.muzzleAt(b.mount, b.shot, _shotTip)) {
        o = _shotTip.clone().sub(AASite.gunPoint(s, m.pit, _shotSim));
        // Yuva değişmiş ya da görünüm başka yerde: kayma yok
        if (o.lengthSq() > 30 * 30) o = null;
      }
      this.shotOff.set(b, o);
    }
    if (!o) return false;
    out.copy(o).multiplyScalar(1 - Math.max(0, age) / TRACER_SETTLE);
    return true;
  };
  /** Takım halkaları: her yapıda, görünüm ertelense de. */
  private structRings = new StructureRings();
  /** Görülmüş yapılar: yeni kurulan yapı komşularının arazisini değiştirmiş olabilir (yalnız onlarda yeniden oturtma). */
  /** Eşlenen yapılar ve türleri (maden ocağı derin ocağa dönünce tür değişir). */
  private knownStructs = new Map<number, StructureKind>();
  /** Dünya bağlandıktan sonraki ilk eşleme: görüşteki yapıların hepsi bütçesiz kurulur (yükleme ekranı açık). */
  private bulkViews = true;
  /**
   * Yapının ağır görünümü ekranda bu yarıçaptan (CSS px) büyük ve görüşteyse kurulur; küçüğün yalnız halkası ve etiketi
   * çizilir. Ana menünün arka planında (haritanın tamamı) 8, oyunda 3 (game.ts).
   */
  viewMinPx = 3;
  private structLabels = new Map<number, HTMLDivElement>();
  /** Yapı etiketinin ölçülen boyutu (CSS px), yazısı değişince yenilenir: üs ve fabrika etiketinin çakışması için. */
  private labelSize = new Map<number, [number, number]>();
  private structGroup = new THREE.Group();
  private bombViews = new Map<number, THREE.Mesh>();
  private effects = new Effects();
  /** Efsanevi yılbaşı görünümlerinin patlaması (erken erişim): havai fişek, paraşütlü hediyeler (festiveFx.ts). */
  private festFx = new FestiveFx();
  private tracers = new Tracers();
  private rockets = new RocketViews();
  private lockCone = new LockCone();
  /** Uçağın çizildiği yer (kilit işareti için); görünmüyorsa null. */
  private readonly spotOf = (a: Aircraft) => {
    const v = this.views.get(a.id);
    return v?.visible ? { pos: v.root.position, q: v.iq, r: v.model.radius * v.root.scale.x } : null;
  };
  /** Güdümlü füzeler: gövde, motor alevi ve duman (missiles.ts). */
  private missiles = new MissileViews();
  /** Flare ve chaff (decoys.ts). */
  private decoys = new DecoyViews();
  /** Ses duvarındaki buhar konileri (transonic.ts). */
  private vapor = new VaporCones();
  /** Jet efektlerinin derlenmeyi bekleyen ağları (prepareJets; null: henüz hızlı jet görülmedi) ve sıradaki bakışa kalan süre. */
  private jetWarm: THREE.Object3D[] | null = null;
  private jetLook = 0;
  private burnerGlow = new BurnerGlow();
  /** Öndeki bulutun geçirdiği ışık payı (clouds.ts veil). */
  private readonly veilAt = (p: THREE.Vector3): number => this.clouds.veil(p);
  private debris = new Debris();
  /** Atılmış kalkış roketleri: paraşütle süzülerek düşer (yalnız görüntü). */
  private ratoDrops: { g: THREE.Group; vel: THREE.Vector3; t: number }[] = [];
  private ratoGeo: { pod: THREE.BufferGeometry; chute: THREE.BufferGeometry; podMat: THREE.Material; chuteMat: THREE.Material } | null = null;
  /** Parçalanan uçakların düşen parçaları (uçağın kendi modelinden). */
  private wrecks = new Wrecks();
  private contrails = new Contrails();
  private chutes = new ParachuteViews();
  /** Uzak görünümde uçak simgeleri (takım renginde yön okları). */
  private icons: THREE.InstancedMesh;
  private dropLines: THREE.LineSegments;
  /** Çoğu zaman boş olan ağlar (roket, sac parçası, iz mermisi, simge…): boşken çizim sırasına girmez (warm.ts skipEmpty). */
  private readonly mayBeEmpty: THREE.Object3D[];
  private selRing: THREE.Mesh;
  private structRing: THREE.Mesh;
  private routeLine: THREE.Line;
  private plannerLine: THREE.Line;
  private missionCircle: THREE.LineLoop;
  /** Planlayıcıdaki devriye bölgesi (merkez ve yarıçap). */
  private plannerCircle: THREE.LineLoop;
  private ghostGroup = new THREE.Group();
  private roadLayer = new RoadLayer();
  private roadGhostView = new RoadGhost();
  private roadMarks = new RoadMarks();
  private buildGrid = new BuildGrid();
  /** Yerleşim işareti (yapının tabanı; silüet yok), itfaiye kapsama halkası ve yoldaki itfaiye araçları. */
  private footprint = new FootprintGhost();
  private fireRing = new RangeRing();
  private fireViews = new Map<string, THREE.Mesh>();
  /** Yollardaki sivil araçlar (yalnız görüntü). */
  private traffic = new Traffic();
  /** Küçük canlılık (2026-12-27; yalnız görüntü, updateLife): kuşlar ve baca dumanı; saati, kaç saniyedir durduğu, köy ve çiftlik modelleri. */
  private readonly birds = new Birds(this.scene);
  private readonly hearth = new Hearth(this.scene);
  private lifeT = 0;
  private lifeIdle = 0;
  private readonly lifeRoots: THREE.Object3D[] = [];
  private corridorMat = new THREE.LineBasicMaterial({ color: 0x4a4857, transparent: true, opacity: 0.6 });
  private coverage: THREE.InstancedMesh | null = null;
  private coverageKey = '';
  private aaRings = new THREE.Group();
  private aaKey = '';
  private shadowGeo = new THREE.CircleGeometry(1, 20).rotateX(-Math.PI / 2);
  private shadowMat = new THREE.MeshBasicMaterial({ color: 0x3a3542, transparent: true, opacity: 0.13, depthWrite: false });
  private bombGeo: THREE.BufferGeometry;
  private bombMat = new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.2, roughness: 0.6 });
  private trailMat = new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false });
  private teamColors = PALETTE.teamTrail.map((c) => new THREE.Color(c));
  private iconColors = PALETTE.team.map((c) => new THREE.Color(c));

  /** preserveBuffer: çizilen kare sonradan okunabilsin (video kaydı). */
  constructor(container: HTMLElement, private readonly labelLayer: HTMLElement, opts: { preserveBuffer?: boolean } = {}) {
    // Oyun haritayı önceden yükler (main.ts); kayıt kipi ve görsel denetim yüklemez: eskisi gibi ilk harita, 300 km
    if (!terrainMap.key) loadMap(MAPS[0].id);
    this.renderer = quietShaders(makeRenderer(!!opts.preserveBuffer));
    this.gpu = gpuInfo(this.renderer.getContext());
    this.renderer.setPixelRatio(this.baseRatio);
    container.appendChild(this.renderer.domElement);
    // Park eden uçaklar da seçili görünümle (structures.ts placeParked; uçuştaki uçağın dress'iyle aynı kural)
    parkedLooks.of = (team, spec) => (LOOKS && settings.graphics.festive ? this.skinOf(team, spec) : null);

    // Ton eşleme: renkler pastel kalır (Neutral orta tonlara dokunmaz), yalnız parlaklar yumuşakça sıkışır
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.renderer.toneMappingExposure = 1;
    this.bloom = new Bloom(this.renderer, cloudU);
    device.hdr = this.bloom.supported;
    this.atmosphere = new Atmosphere(this.scene);
    this.shadows = new ShadowRig(this.renderer, this.atmosphere.sun, this.scene);
    this.selfShadows = new SelfShadows(this.renderer, this.scene, groundLevel);
    this.clouds = new Clouds(this.scene, this.renderer);
    this.snowfall = new Snowfall(this.scene);
    this.rain = new Rain(this.scene);
    this.rainMap = new RainMap(this.renderer);

    computeLandcover();
    this.terrain = new TerrainView(this.scene, this.renderer);
    this.scenery = new Scenery(this.scene);
    this.decor = new DecorLayer(this.scene, this.labelLayer);
    this.farms = new FarmLayer(this.scene);
    this.scene.add(this.acWarm, this.structGroup, this.structRings.group, this.effects.mesh, this.tracers.mesh, this.rockets.group, this.lockCone.group, this.ghostGroup, this.aaRings);
    this.scene.add(this.roadLayer.mesh, this.roadGhostView.mesh, this.roadMarks.mesh, this.buildGrid.mesh, this.footprint.mesh, this.fireRing.line, this.traffic.group);
    this.scene.add(this.debris.mesh, this.wrecks.group, this.chutes.group, this.contrails.mesh, this.missiles.group, this.decoys.group, this.vapor.group, this.burnerGlow.mesh, this.festFx.group);
    // Yapıların, inşaattaki binanın ve iskelenin malzemesi yükleme ekranında derlensin (warm.ts). Yapı görünümleri ancak yakından
    // kurulur (syncStructures): harekât uzaktan başlayınca sahnede yapı malzemesi olmuyor, üsse ilk yaklaşınca oyun donuyordu
    const rising = archMaterial();
    setArchCut(rising, 0);
    this.scene.add(warmMesh(archMaterial(), 'tek'), warmMesh(rising, 'tek'), warmMesh(scaffoldMaterial(), 'tek'), warmMesh(plantShadowMaterial, 'örnekli'));
    // Blender dokulu topların malzemesi de (gunSkins.ts; ilk batarya bitince derlenip oyunu ~0,1 sn donduruyordu)
    const px = (): THREE.Texture => new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1);
    // Hava üssü araçları örnekli (vehicleModels.ts): açıktakiler kar tutar, araç hangarındakiler tutmaz
    const baked = (snow = 0.5): THREE.Material => archBakedMaterial(archMaterial(), { albedo: px(), normal: px(), ao: px() }, snow);
    this.scene.add(warmMesh(baked(), 'tek'), warmMesh(baked(VEHICLE_SNOW), 'örnekli'), warmMesh(baked(0), 'örnekli'));
    // Yeni top hattının metal kipi (gunSkins.ts metal: _aos G parlaklık)
    this.scene.add(warmMesh(archBakedMaterial(archMaterial(), { albedo: px(), normal: px(), ao: px() }, 0.5, 0, false, true), 'tek'));
    // Üs yapılarının modelleri (buildingModels.ts): camlar pencere kipinde, kar dokuda
    this.scene.add(warmMesh(archBakedMaterial(archMaterial(), { albedo: px(), normal: px(), ao: px() }, 0, 0, true), 'tek'));
    // Kuyruk kare başına bir doku boşalır
    setTextureUploader((list) => Promise.all(list.map((t) => new Promise<void>((done) => this.uploads.push({ t, done })))).then(() => undefined));
    // Ok biçimli simge: ucu +Z, XZ düzleminde (rotateX yeter; fazladan yarım tur ilk sürümden beri okları ters gösteriyordu, 2026-12-16)
    const arrow = new THREE.Shape();
    arrow.moveTo(0, 1);
    arrow.lineTo(0.62, -0.75);
    arrow.lineTo(0, -0.35);
    arrow.lineTo(-0.62, -0.75);
    arrow.lineTo(0, 1);
    this.icons = new THREE.InstancedMesh(
      new THREE.ShapeGeometry(arrow).rotateX(Math.PI / 2),
      new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.92, depthTest: false, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true }),
      MAX_AC,
    );
    this.icons.count = 0;
    this.icons.frustumCulled = false;
    this.icons.renderOrder = 8;
    this.icons.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.icons.setColorAt(0, new THREE.Color(1, 1, 1));
    this.scene.add(this.icons);

    const dl = new THREE.BufferGeometry();
    dl.setAttribute('position', new THREE.BufferAttribute(new Float32Array(MAX_AC * 6), 3).setUsage(THREE.DynamicDrawUsage));
    dl.setAttribute('color', new THREE.BufferAttribute(new Float32Array(MAX_AC * 8), 4).setUsage(THREE.DynamicDrawUsage));
    this.dropLines = new THREE.LineSegments(dl, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false }));
    this.dropLines.frustumCulled = false;
    this.scene.add(this.dropLines);
    this.mayBeEmpty = emptyable([
      this.rockets.group, this.debris.mesh, this.chutes.group, this.effects.mesh, this.contrails.mesh, this.tracers.mesh, this.icons, this.dropLines,
    ]);

    this.selRing = new THREE.Mesh(
      new THREE.RingGeometry(0.82, 1, 48).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.95, depthWrite: false }),
    );
    this.selRing.visible = false;
    this.scene.add(this.selRing);
    this.structRing = new THREE.Mesh(
      new THREE.RingGeometry(0.975, 1, 96).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, depthWrite: false, depthTest: false }),
    );
    this.structRing.visible = false;
    this.structRing.renderOrder = 6;
    this.scene.add(this.structRing);

    const mkLine = (color: number, opacity: number) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(64 * 3), 3).setUsage(THREE.DynamicDrawUsage));
      const l = new THREE.Line(g, new THREE.LineDashedMaterial({ color, dashSize: 100, gapSize: 70, transparent: true, opacity, depthTest: false }));
      l.frustumCulled = false;
      l.visible = false;
      l.renderOrder = 5;
      this.scene.add(l);
      return l;
    };
    // Seçili kolun rotası planlayıcının önizlemesiyle aynı renkte (2026-11-25: soluk gri rota fark edilmiyordu)
    this.routeLine = mkLine(0x2f5d4f, 0.85);
    this.plannerLine = mkLine(0x2f5d4f, 0.9);
    const circ: THREE.Vector3[] = [];
    for (let i = 0; i < 96; i++) {
      const a = (i / 96) * Math.PI * 2;
      circ.push(new THREE.Vector3(Math.cos(a), 0, Math.sin(a)));
    }
    const mkCircle = () => {
      const c = new THREE.LineLoop(
        new THREE.BufferGeometry().setFromPoints(circ),
        new THREE.LineBasicMaterial({ color: 0x2f5d4f, transparent: true, opacity: 0.85, depthTest: false }),
      );
      c.visible = false;
      c.renderOrder = 5;
      this.scene.add(c);
      return c;
    };
    this.missionCircle = mkCircle();
    this.plannerCircle = mkCircle();

    // Genel amaçlı bomba: bantlar, tapa, kanatçık kutusu (munitions.ts)
    this.bombGeo = bombGeometry();

    this.rig = new CameraRig(this.camera, this.renderer.domElement);
    this.rig.plainDepth = !this.renderer.capabilities.logarithmicDepthBuffer;
    window.addEventListener('resize', () => this.resize());
    this.resize();
    this.fixedBuffer = !!opts.preserveBuffer;
    // Video kaydı ilk kareden gölgeli olsun: derlemeyi bekler (oyunda arka planda derlenir, prepareShadows)
    this.shadows.ready = this.fixedBuffer;
    this.applyGraphics();
    onSettingsChange(() => this.applyGraphics());
  }

  /**
   * Grafik kalitesi ve çözünürlük ayarını uygula (ayar değişince de çağrılır). Uçak ve top modelleri arka planda hazırlanıp sonra
   * değişir; atOnce: yükleme ekranı açık, hepsi hemen.
   */
  applyGraphics(atOnce = false): void {
    const q = quality();
    const far = FLORA_DIST[settings.graphics.floraDist].ring;
    // Çölde (Kanyonlar) Düşük'te 3B ağaç halkası ve Blender bitkileri yok: ayar basit ağaçların uzaklığını değiştirir
    const k = q.plants ? 1 : far;
    this.scenery.setQuality(q.treeNear, q.treeThin * k, [q.treeFade[0] * k, q.treeFade[1] * k], q.settle, q.plants, q.ground.ring * far);
    this.groundFit = 0;
    this.fitGround();
    setRockDetail(q.plants > 0);
    this.effects.setLimit(q.puffs);
    this.festFx.setQuality(q.puffs);
    this.clouds.setDensity(settings.graphics.clouds ? q.clouds : 0);
    this.snowfall.setQuality(settings.graphics.quality);
    this.birds.setQuality(q.life);
    this.hearth.setQuality(q.life);
    this.atmosphere.setNightDetail(q.life);
    groundMatU.gWind.value.z = q.life >= 2 ? 1 : 0;
    this.shadows.setEnabled(settings.graphics.shadows && q.shadows);
    this.shadows.setMap(q.sun.map);
    if (!this.shadows.enabled) this.selfShadows.release();
    this.rich = RICH && settings.graphics.quality === 'ultra';
    this.selfShadows.setTile(this.rich ? 2048 : 1024);
    if (!this.rich) releaseRich();
    applyAniso(q.aniso);
    const sq = this.surfaceQ();
    if (atOnce || !this.world || this.fixedBuffer) {
      // Yükleme ekranında (yeni oyuncunun kalitesi ilk harekâtta kendiliğinden seçilir): yeni kalitenin gölgeli sürümleri de baştan
      // derlensin. Kar ayrıntısı aşağıdaki prepareShadows'tan önce değişmeli: gölgeli sürümler eski ayrıntıyla derleniyor, üsse ilk
      // yaklaşınca yenisi o karede derlenip oyunu donduruyordu
      if (sq !== this.snowQ) this.shadows.ready = false;
      this.snowQ = this.snowQNext = sq;
      setSnowQ(sq);
    }
    if (atOnce || !this.world || this.fixedBuffer) this.setDetail(q.models);
    else if (q.models !== (this.detailNext ?? this.modelDetail)) void this.prepareModels(q.models);
    // Ayar penceresi açık: çabuk geçilsin
    if (sq !== this.snowQNext) void this.prepareSnow(sq, 8);
    else if (this.world && sq === this.snowQ) this.prepareShadows();
    this.applyResolution();
  }

  /** Yüzeylerin gölgelendirici sürümü (snow.ts snowQ): kar ayrıntısı ve yağmurda ıslaklık düzeyi. */
  private surfaceQ(): number {
    return (SNOW_Q[settings.graphics.quality] ?? 1) + 10 * this.wetWant;
  }

  /**
   * Islak sürüme geçiş: baktığı yer ıslaksa ya da birkaç dakikaya yağmur geliyorsa; kuruyunca bir süre sonra geri. Sürüm arka planda
   * derlenir (prepareSnow). Harekât açıldıktan biraz sonra, yağmur beklemeden bir kez hazırlanır: kamera yağmurlu bir yere atlayınca
   * yüzeyler hemen ıslak görünsün.
   */
  private aimWet(wet: number, realDt: number): void {
    const t = this.rig.target;
    const w = this.weather;
    const soon = this.wx > 0 && (wet > 0 || [60, 120, 180].some((s) => rainOf(w.at(t.x, t.z, w.time + s)) > 0));
    this.dryFor = soon ? 0 : this.dryFor + realDt;
    const want = !this.wx ? 0 : soon ? this.wx : this.dryFor > 25 ? 0 : this.wetWant;
    if (want !== this.wetWant) {
      this.wetWant = want;
      const q = this.surfaceQ();
      if (q !== this.snowQNext) void this.prepareSnow(q);
    }
    const ahead = (SNOW_Q[settings.graphics.quality] ?? 1) + 10 * this.wx;
    if (!this.wx || this.wetWarm === ahead) return;
    this.wetWait += realDt;
    if (this.wetWait < 8 || this.snowQNext !== this.snowQ) return;
    this.wetWait = 0;
    this.wetWarm = ahead;
    this.rainMap.warm();
    const map = this.world;
    void this.compileSurfaces(ahead, 3, () => this.wetWarm !== ahead || this.world !== map || this.snowQNext !== this.snowQ);
  }

  /**
   * Yüzeylerin q sürümünü oyun akarken derletir (2026-12-31): bir seferde birkaç milisaniyelik iş, ardından dört katı ara; sürücüde
   * aynı anda en çok lanes derleme. Hepsi tek karede istenince telefon benzetiminde (işlemci 4× yavaş) oyun 1–2 sn donuyor, sonraki
   * beş saniye de sürücünün derlemeleri yüzünden takılıyordu. Güneş gölgesi hazırsa gölgeli sürümler de. false: yarıda kaldı.
   */
  private async compileSurfaces(q: number, lanes: number, stale: () => boolean): Promise<boolean> {
    // Işıklar bir kez toplanır: three.js her derleme isteğinde onları bulmak için bütün sahneyi gezer
    const lights: THREE.Object3D[] = [];
    this.scene.traverseVisible((o) => {
      if ((o as THREE.Light).isLight) lights.push(o);
    });
    const scene = Object.create(this.scene, { traverseVisible: { value: (cb: (o: THREE.Object3D) => void) => lights.forEach(cb) } }) as THREE.Scene;
    const pause = (ms: number): Promise<void> => new Promise((r) => setTimeout(() => requestAnimationFrame(() => r()), ms));
    const programs = (this.renderer.info.programs ?? []) as unknown as { isReady(): boolean }[];
    let busy: { isReady(): boolean }[] = [];
    let from = performance.now();
    const list = snowQMeshes(this.scene, q);
    const sun = this.atmosphere.sun;
    for (const lit of this.shadows.ready ? [false, true] : [false]) {
      for (const mesh of list) {
        while (busy.length >= lanes || performance.now() - from > 3) {
          await pause(Math.min(200, 4 * (performance.now() - from)));
          if (stale()) return false;
          busy = busy.filter((p) => !p.isReady());
          from = performance.now();
        }
        const n = programs.length;
        const was = sun.castShadow;
        sun.castShadow = lit;
        compileAs(mesh, q, (root) => this.renderer.compile(root, this.camera, scene));
        sun.castShadow = was;
        busy.push(...programs.slice(n));
      }
    }
    return true;
  }

  /** Oyun akarken kar ayrıntısını değiştir: yeni gölgelendiriciler arka planda derlenir (compileSurfaces), hazır olunca geçilir. */
  private async prepareSnow(q: number, lanes = 3): Promise<void> {
    this.snowQNext = q;
    // Gölge zaten hazırsa gölgeli sürümler de derlenir; değilse gölge yeni kaliteyle sonra hazırlanır
    const lit = this.shadows.ready;
    if (!(await this.compileSurfaces(q, lanes, () => this.snowQNext !== q))) return;
    const list = (this.renderer.info.programs ?? []) as unknown as { isReady(): boolean }[];
    while (this.snowQNext === q && !list.every((p) => p.isReady())) await new Promise((r) => setTimeout(r, 100));
    if (this.snowQNext !== q) return;
    this.snowQ = q;
    setSnowQ(q);
    if (!lit) this.shadows.ready = false;
    if (this.world) this.prepareShadows();
  }

  /** Uçakların malzemelerini derletecek boş ağlar: uçaklar kalkınca, park edenler kamera yaklaşınca kurulur. */
  private warmAircraft(detail: number): void {
    if (detail === this.warmFor) return;
    this.warmFor = detail;
    this.acWarm.clear();
    const mats = aircraftMaterials(detail);
    this.acWarm.add(warmMesh(mats.disc, 'tek'), ...mats.shared.flatMap((m) => [warmMesh(m, 'tek'), warmMesh(m, 'örnekli')]));
  }

  /** Model ayrıntısına geç: uçaklar ve yapıların park edenleri, topları sonraki karede yeni ayrıntıyla kurulur. */
  private setDetail(detail: number): void {
    this.detailNext = null;
    this.warmAircraft(detail);
    if (detail === this.modelDetail) return;
    setModelDetail(detail);
    for (const v of this.views.values()) this.removeView(v);
    this.views.clear();
  }

  /**
   * Yeni ayrıntıdaki uçak ve topları oyun akarken hazırla, sonra geç (2026-12-13): gölgelendiriciler arka planda derlenir, Blender
   * modelleri iner, türler kare başına bir kurulur ve dokuları ekran kartına tek tek gider. Eskiden hepsi ayarın değiştiği karede
   * yapılıyor, oyun 1–2 sn donuyordu.
   */
  private async prepareModels(detail: number): Promise<void> {
    this.detailNext = detail;
    const stale = (): boolean => this.detailNext !== detail;
    const wait = (ms: number): Promise<void> => new Promise((r) => setTimeout(r, ms));
    const until = async (ok: () => boolean, ms: number): Promise<void> => {
      for (const t = performance.now() + ms; !stale() && !ok() && performance.now() < t;) await wait(60);
    };
    this.warmAircraft(detail);
    // Güneş gölgesi açıksa gölgeli sürümleri de: kamera yaklaşınca onlar çizilir
    const sun = this.atmosphere.sun;
    const was = sun.castShadow;
    for (const on of this.shadows.enabled ? [false, true] : [was]) {
      sun.castShadow = on;
      this.renderer.compile(this.acWarm, this.camera, this.scene);
    }
    sun.castShadow = was;
    const kinds = new Set<string>();
    for (const v of this.views.values()) if (!v.santa) kinds.add(v.ac.spec.model);
    for (const v of this.structViews.values()) for (const k of v.parkedKinds()) kinds.add(k);
    if (detail) await until(() => [...kinds].filter((k) => !requestSkin(k)).length === 0 && [...this.structViews.values()].filter((v) => !v.gunsReady()).length === 0, 8000);
    await until(() => [...kinds].filter((k) => !modelReady(k, detail)).length === 0, 30000);
    const list = (this.renderer.info.programs ?? []) as unknown as { isReady(): boolean }[];
    await until(() => list.every((p) => p.isReady()), 15000);
    for (const k of kinds) {
      if (stale()) return;
      for (const p of parkedParts(k, detail)) {
        const m = p.mat as THREE.MeshPhongMaterial;
        for (const t of [m.map, m.normalMap, m.aoMap]) {
          if (!t?.image || stale()) continue;
          // Kuyruktan gitmiş doku (models.ts bakedTexture) yeniden çözülmez: resmi yerine konan img'dir
          if ((this.renderer.properties.get(t) as { __version?: number }).__version === t.version) continue;
          // Resim çözülmüş olsun: ekran kartına giderken çözülürse kareyi bekletir
          await (t.image as HTMLImageElement).decode?.().catch(() => undefined);
          this.renderer.initTexture(t);
          await wait(0);
        }
      }
      await wait(0);
    }
    if (!stale()) this.setDetail(detail);
  }

  /**
   * Boyalı zeminin doku boyu ve netliği ekrana göre. Telefon döndürülünce ya da pencere büyüyünce yeniden seçilir; adres
   * çubuğunun açılıp kapanması gibi küçük değişiklikte dokunulmaz (bütün zemin baştan boyanırdı).
   */
  private fitGround(): void {
    const g = quality().ground;
    const far = FLORA_DIST[settings.graphics.floraDist].ring;
    // Düşük'te sahne 2× keskinlikte çizilse de zemin 1,5×'e göre boyanır: boyama telefonda pahalı, zeminde fark görünmüyor
    const ratio = settings.graphics.quality === 'low' ? Math.min(this.baseRatio, 1.5) : this.baseRatio;
    const px = (2 * Math.tan((this.camera.fov * Math.PI) / 360)) / (window.innerHeight * ratio);
    // Zemin dokularının netliği: Yüksek'te ekran pikseliyle bire bir, Düşük'te ~1,4 kat kaba. Boyu ekranın enine göre
    const want = (window.innerWidth * ratio * 1.4) / 2 ** g.bias;
    const size = want / px;
    const bias = g.bias + Math.log2(this.baseRatio / ratio);
    if (this.groundFit && Math.abs(Math.log2(size / this.groundFit)) < 0.4 && bias === this.groundBias) return;
    this.groundFit = size;
    this.groundBias = bias;
    // Halkanın kenarında okunan düzey (m): orman tabanı ondan ince düzeylere, boyalı taçlar daha kabalarına. "Çok uzak" halkada
    // bir düzey daha ince boyanır, yoksa kameranın yanı bulanıklaşırdı
    const edge = 0.36 * g.ring * far * px * 2 ** g.bias;
    this.terrain.setFloor(edge * 1.01);
    this.terrain.setDetail(g.mesh);
    const n = this.weak || glLevel() > 0 ? 512 : Math.min(LOW_MEMORY ? g.tn : g.n, Math.max(768, Math.ceil(want / 128) * 128));
    this.terrain.setGround({ n, finest: far > 1.3 ? edge / 2 : edge, taps: g.taps, bias, mix: g.mix });
  }

  private applyResolution(): void {
    const r = settings.graphics.resolution;
    const k = r === 'auto' ? this.resAuto.scale : Number(r);
    const ratio = this.baseRatio * k;
    if (Math.abs(this.renderer.getPixelRatio() - ratio) < 1e-3) return;
    this.renderer.setPixelRatio(ratio);
    this.resize();
  }

  /** Otomatik çözünürlük (autoRes.ts). Video kaydında kapalı (kareler zaten zamandan bağımsız). */
  private autoResolution(realDt: number): void {
    const g = settings.graphics;
    if (this.fixedBuffer || g.resolution !== 'auto' || realDt <= 0 || realDt > 0.1) return;
    // Yüksek piksel oranlı telefonda %45'e kadar (Düşük'te 1,5'in %45'i), masaüstünde %75'e kadar
    const base = this.baseRatio;
    const min = base < 1.5 ? 0.75 : g.quality === 'low' ? 0.675 / base : 0.45;
    if (this.resAuto.update(realDt, g.fps === '30' ? 33.4 : 16.7, min)) this.applyResolution();
  }

  /** Sahnenin çizildiği çözünürlük (kalitenin tam netliği = 1): kare hızı göstergesi. */
  get resolutionShare(): number {
    return this.renderer.getPixelRatio() / this.baseRatio;
  }

  get dom(): HTMLCanvasElement {
    return this.renderer.domElement;
  }

  resize(): void {
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.renderer.setSize(w, h);
    this.domRect = new DOMRect(0, 0, w, h);
    this.rig.viewH = h;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    if (this.groundFit) this.fitGround();
  }

  setWorld(world: World): void {
    for (const v of this.views.values()) this.removeView(v);
    this.views.clear();
    for (const m of this.bombViews.values()) this.scene.remove(m);
    this.bombViews.clear();
    for (const v of this.structViews.values()) v.dispose();
    this.structViews.clear();
    this.structRings.clear();
    this.knownStructs = new Map(world.structures.map((s) => [s.id, s.kind]));
    this.bulkViews = true;
    for (const m of this.fireViews.values()) this.scene.remove(m);
    this.fireViews.clear();
    for (const l of this.structLabels.values()) l.remove();
    this.structLabels.clear();
    this.labelSize.clear();
    this.structGroup.clear();
    this.effects.clear();
    this.festFx.clear();
    this.santaFxTill = 0;
    this.contrails.clear();
    this.missiles.clear();
    this.decoys.clear();
    this.debris.clear();
    for (const d of this.ratoDrops) this.scene.remove(d.g);
    this.ratoDrops.length = 0;
    this.wrecks.clear();
    this.coverageKey = '';
    this.aaKey = '';
    this.world = world;
    this.playerTeam = world.playerTeam;
    this.lastTime = world.time;
    // Krater izi hava üssünde pist ve apron betonunun üstünde (beton zeminden ~1,2 m yukarıda)
    this.effects.scorch.lift = this.effects.groundGlow.lift = (x, z) => {
      for (const st of world.structures) {
        if (st.kind === 'airbase' && Math.abs(st.pos.x - x) < 1500 && Math.abs(st.pos.z - z) < 1500) return 1.3;
      }
      return 0.45;
    };
  }

  /** Takip edilen uçağa en çok ne kadar yaklaşılır (m): 30; zengin sürümde 4K doku görünsün diye uçağın boyuna göre daha yakın. */
  closest(id: number): number {
    const r = this.rich ? this.views.get(id)?.model.radius : 0;
    return r ? Math.min(30, Math.max(9, r * RICH_CLOSE)) : 30;
  }

  /**
   * Uçağın bu karede çizileceği (ara değerlenmiş) konum. Kamera uçaklardan önce güncellenir; geçen karede çizilen yer verilirse takip
   * hep bir kare geride kalır (330 m/sn'de 2× hızda 11 m, yavaş telefonda 4×'te 40 m: uçak kadrajın kenarına kayıyordu).
   */
  viewPos(ac: Aircraft): THREE.Vector3 {
    const v = this.views.get(ac.id);
    if (!v) return ac.pos;
    if (ac.prevValid && ac.status === 'flying') v.ip.lerpVectors(ac.prevPos, ac.pos, this.alpha);
    else v.ip.copy(ac.pos);
    return v.ip;
  }

  /** Yeni yüklenen harita için arazi örtüsü, arazi ve süsleri hemen kur (yükleme ekranı açıkken). */
  prepareMap(): void {
    computeLandcover();
    this.terrain.update(this.camera);
    this.scenery.rebuild();
  }

  /**
   * thinned: pencere açıkken kareler seyrek çizilir; otomatik çözünürlük bunu yavaşlama sanmasın. draw false: sahne eşlenir,
   * çizilmez (warm).
   */
  frame(realDt: number, alpha = 1, thinned = false, draw = true): void {
    const up = this.uploads.shift();
    if (up) {
      this.renderer.initTexture(up.t);
      up.done();
    }
    const w = this.world;
    if (!w) return;
    this.prepareJets(w, realDt);
    this.alpha = alpha;
    const simDt = Math.max(0, w.time - this.lastTime);
    this.lastTime = w.time;
    if (!thinned) this.autoResolution(realDt);
    this.rig.update(realDt);
    this.updateClearings(w);
    // Harita değiştiyse önce arazi örtüsü, sonra arazi ve süs yeniden kurulur
    computeLandcover();
    if (this.terrain.setWinter(winterOn())) this.scenery.reseason();
    this.terrain.update(this.camera, !!this.fixedBuffer || !draw);
    this.scenery.rebuild();
    for (const c of this.terrain.painter.changed) this.scenery.touchGround(c[0], c[1], c[2], c[3]);
    this.terrain.painter.changed.length = 0;
    // Yapıların ekranda bir pikselden küçük parçaları çizilmez (arch.ts cutParts); video kaydında hepsi çizilir
    archView.cam.copy(this.camera.position);
    const px1 = this.renderer.domElement.height / (2 * Math.tan((this.camera.fov * Math.PI) / 360));
    archView.min = this.fixedBuffer ? 0 : quality().cut / px1;
    archView.pxPerM = this.fixedBuffer ? Infinity : this.rig.viewH / (2 * Math.tan((this.camera.fov * Math.PI) / 360));
    this.scenery.update(this.rig.distance, settings.map.scenery, this.camera.position, this.fixedBuffer || !draw ? Infinity : 2.5);
    this.decor.sync(w, this.camera.position, this.rig.distance, settings.map.scenery);
    this.farms.sync(this.scenery.farmSpots, this.scenery.farmVersion, this.camera.position, this.rig.distance, settings.map.scenery);
    const vis = this.rig.fxScale;
    const ms = this.rig.modelScale;
    // Gün döngüsü: dünya zamanından saat (ayar kapalıysa hep gündüz; sandbox maçında seçilen saat ve akış)
    const hour = worldHour(w.time, w.rules?.clock, settings.graphics.dayCycle, this.clockShift);
    this.nightNow = sunAt(hour).elevation < -6;
    const snow = winterOn();
    // Hava olayları (weather.ts): kameranın bulunduğu yerin bulutu, yağışı ve güneşi
    const recording = !!this.rig.director || this.fixedBuffer;
    this.wx = this.weather.allowed && !recording && glLevel() === 0 ? weatherLevel() : 0;
    this.weather.setKey(`${terrainMap.key}:${w.campaignId}`);
    this.weather.sync(w.time, this.wx > 0);
    const eye = this.camera.position;
    // Güneşin payı saniyede on kez hesaplanır: geçişi look() zaten 0,7 saniyeye yayıyor
    this.sunIn -= realDt;
    if (this.sunIn <= 0 || this.sunEye.distanceToSquared(eye) > 3600) {
      this.sunIn = 0.1;
      this.sunEye.copy(eye);
      this.sunShare = this.wx ? this.clouds.lightAt(eye, this.atmosphere.sunDir, this.weather, w.time) : 1;
    }
    const wx = this.weather.look(eye, this.clouds.ceiling(eye.x, eye.z), this.sunShare, realDt);
    // Kar yağışı (snowfall.ts): yağış güçlendikçe gök kapanır; pusun artışı uzaktan bakınca azalır (harita okunur kalsın)
    const fall = this.snowfall.tick(simDt, snow && settings.graphics.snowfall, recording);
    const overcast = Math.round(Math.max(fall, wx.storm * 0.92) * 250) / 250;
    const gloom = Math.round(wx.storm * 100) / 100;
    const pour = Math.round(wx.rain * 50) / 50;
    const haze = Math.round((1 + 2.2 * fall * (1 - smoothstep(1500, 9000, this.rig.distance)) + 0.8 * wx.storm + 4.5 * wx.rain) * 100) / 100;
    if (hour !== this.atmosphere.hour || snow !== this.atmosphere.snow || overcast !== this.atmosphere.overcast || haze !== this.atmosphere.haze
      || gloom !== this.atmosphere.gloom || pour !== this.atmosphere.pour) {
      this.atmosphere.snow = snow;
      this.atmosphere.overcast = overcast;
      this.atmosphere.gloom = gloom;
      this.atmosphere.pour = pour;
      this.atmosphere.haze = haze;
      this.atmosphere.setTime(hour);
      this.scenery.setLight(this.atmosphere.skyLight);
    }
    this.atmosphere.setSunSeen(wx.sun);
    wetU.wetSunK.value = 1 - (1 - wx.sun) * (1 - smoothstep(0.08, 0.35, this.atmosphere.sunDir.y));
    this.shadowMat.opacity = 0.13 * (0.25 + 0.75 * wx.sun);
    this.atmosphere.setGroundFor(terrainMap.id);
    this.atmosphere.update(this.camera);
    this.snowfall.place(this.camera, this.rig.distance, realDt, this.atmosphere, this.rig.viewH, this.renderer.domElement.height);
    waterU.waterTime.value = w.time;
    archU.archNight.value = this.atmosphere.night;
    propU.navLit.value = 0.15 + 0.85 * this.atmosphere.night;
    updateLamps(this.camera, this.rig.viewH, w.time);
    // Süs ampulleri gerçek saatle yanıp söner (oyun durunca da)
    if (LOOKS) festiveTick(performance.now() / 1000);
    // Kış haritası (mevsimde): kar derinliği yüklü haritaya göre, ayrıntısı kaliteye göre (snow.ts)
    setSnowMap(terrainMap.id, snow, this.snowQ, this.atmosphere.lightDir);
    // Kar kalitesi derleme sabiti: kalite değişince eski kaliteyle derlenmiş zemin ve yapı malzemeleri yeniden derlenir
    if (snowQRev() !== this.snowQSeen) {
      this.snowQSeen = snowQRev();
      markSnowQ(this.scene);
    }
    this.clouds.update(
      this.camera, w.time, this.rig.distance, this.rig.target, this.atmosphere.sunDir, this.atmosphere.skyLight,
      this.atmosphere.cloudGlow, !this.rig.director || this.cinemaClearClouds, this.weather, wx.on ? 1 - wx.under : 0, this.atmosphere.sun,
      this.atmosphere.shadeFill,
    );
    // Yoğuşma izi ışıksız: gök kararınca o da kararır (gece yalnız ay ışığında soluk görünür). Gün batımında yüksek
    // bulutlar gibi güneşin son ışığını alır: beyazdan turuncu-pembeye döner
    const glow = this.atmosphere.glow;
    (this.contrails.mesh.material as THREE.MeshBasicMaterial).color.setScalar(0.98 * this.atmosphere.skyLight ** 2 * (1 - 0.55 * glow))
      .add(_glow.copy(this.atmosphere.cloudGlow).multiplyScalar(1.3));

    // Oyun akarken yeni türün modeli arka planda kurulur, hazır olunca çizilir (modelLoad.ts)
    backgroundModels(draw && !this.fixedBuffer);
    this.syncStructures(w, simDt);
    this.roadLayer.update(w, this.rig.distance);
    this.syncFire(w);
    this.traffic.update(w, simDt, this.rig.distance);
    this.updateLife(w, simDt, realDt);
    this.syncAircraft(w, simDt, vis, ms, draw && !this.fixedBuffer);
    this.syncIcons(w);
    this.syncBombs(w, ms);
    this.consumeEvents(w, vis);
    this.debris.update(simDt, this.effects, simDt > 0 && settings.map.effects, ms);
    this.updateRatoDrops(simDt);
    this.wrecks.group.visible = settings.map.effects;
    this.wrecks.update(simDt, this.effects, settings.map.effects, ms, vis);
    this.chutes.update(w.parachutes, ms);
    this.tracers.mesh.visible = settings.map.tracers;
    if (settings.map.tracers) this.tracers.update(w.bullets, settings.tracerScale, this.camera, this.rig.viewH, this.tracerShift);
    const pxAngle = (2 * Math.tan((this.camera.fov * Math.PI) / 360)) / this.renderer.domElement.clientHeight;
    this.rockets.update(w.rockets, this.camera, w.time, this.alpha, pxAngle, vis, this.effects, simDt > 0 && settings.map.effects);
    const shot = {
      ms, vis, atmo: this.atmosphere, pxAngle,
      pxRatio: this.renderer.domElement.height / Math.max(1, this.renderer.domElement.clientHeight),
      steps: FLAME_STEPS[settings.graphics.quality], bloom: this.glowOn, persist: this.effects.keep, effects: settings.map.effects, veil: this.veilAt,
      upOf: (id: number) => w.aircraftById(id)?.upv ?? null,
      sparks: (p: THREE.Vector3, vel: THREE.Vector3, k: number) => this.effects.flareSparks(p, vel, k, simDt, this.atmosphere.night),
    };
    this.missiles.update(w.missiles, this.camera, w.time, this.alpha, shot);
    this.decoys.update(w.decoys, this.camera, w.time, this.alpha, shot);
    this.effects.mesh.visible = settings.map.effects;
    this.effects.update(simDt, this.camera, simDt > 0 && settings.map.effects, vis);
    if (w.santa.current) this.santaFxTill = w.time + 90;
    if (settings.map.effects || w.time < this.santaFxTill) this.festFx.update(simDt, this.camera, this.renderer.domElement.clientHeight, this.rig.modelScale);
    else this.festFx.group.visible = false;
    this.syncOverlays(w);
    this.updateLabels(ms);
    if (this.wx > 0 || this.rain.shown || this.wetWant) this.pour(realDt);
    else {
      this.wetNow.x = this.rainHeard.rain = this.rainHeard.metal = 0;
      this.rainMap.setLevel(0);
    }
    if (!draw) return;
    this.unsettled = moved(this.drawnFrom, this.camera.matrixWorld, this.rig.distance) || this.uploading || this.viewsLeft > 0 || this.decor.busy || this.farms.busy
      || this.terrain.bake.painted !== this.paintSeen;
    this.drawnFrom.copy(this.camera.matrixWorld);
    this.paintSeen = this.terrain.bake.painted;
    const reach = FLORA_DIST[settings.graphics.floraDist].shadow * quality().sun.reach;
    this.shadows.reach = reach;
    this.shadows.update(this.rig.target, this.camera, this.rig.distance, this.atmosphere.lightDir, realDt, [this.structGroup, this.farms.group, this.decor.group]);
    // Bitki gölgesi (plantShadow.ts): gölge alanını kaplayacak kadar (kamera uzaklığıyla büyür), en çok ayarın izin verdiği kadar;
    // vekiller yalnız gölge haritasının yeniden çizildiği karede görünür
    plantShadow.radius = this.shadows.drawing ? Math.min(this.rig.distance * 2.3 + 300, 2000 * reach) : 0;
    this.scenery.setShadowDraw(this.renderer.shadowMap.needsUpdate && this.shadows.drawing);
    this.syncGroundShadows();
    this.paintGround(this.paintBudget(realDt));
    skipEmpty(this.mayBeEmpty);
    if (this.shadows.enabled) this.castAircraft();
    // Çıplak metal altındaki araziyi yansıtır (skin.ts): Yüksek ve üstü, zemini boyalı haritada
    if (this.terrain.painted && QUALITY_RANK[settings.graphics.quality] >= 2) {
      const g = this.terrain.painter.uniforms;
      setSkinGround(g.gHeightTex.value, g.gGrid.value.x, g.gGrid.value.y, snow);
    }
    // Yüzeyler yalnız oyun sahnesinde ıslak (vitrin ve küçük resimler aynı malzemeleri çizer)
    wetU.wetK.value.copy(this.wetNow);
    const bloomOn = this.glowOn;
    this.effects.bloom = bloomOn;
    this.tracers.bloom = bloomOn;
    setFxNight(this.atmosphere.night);
    this.mist.aim(this.airOn, this.atmosphere.hour, this.rig.distance, w.time, this.atmosphere.overcast);
    this.mist.show(true);
    if (bloomOn) {
      const a = this.atmosphere;
      this.bloom.air = this.airOn;
      this.bloom.shafts.aim(this.camera, a.sunDir, a.sun.color, this.airOn ? this.shaftStrength(w.time) : 0);
      this.bloom.render(this.scene, this.camera);
    } else {
      this.bloom.release();
      this.renderer.render(this.scene, this.camera);
    }
    this.mist.show(false);
    this.selfShadows.end();
    setSkinGround(null);
    wetU.wetK.value.x = 0;
  }

  /** Uçakların kendi üstüne ve yere düşen gölgesi (selfShadow.ts). */
  private castAircraft(): void {
    const { sun, hemi, lightDir } = this.atmosphere;
    // Gölgedeki zemine yalnız göğün ışığı düşer; yapı gölgeleriyle aynı koyulukta (shadows.ts: güneşin %82'si kesilir)
    const h = hemi.intensity;
    const d = sun.intensity * Math.max(0, lightDir.y) * (0.08 + 0.92 * this.weather.here.sun);
    const pay = (a: number, b: number) => (a * h + b * d * 0.18) / Math.max(1e-4, a * h + b * d);
    _dark.setRGB(pay(hemi.color.r, sun.color.r), pay(hemi.color.g, sun.color.g), pay(hemi.color.b, sun.color.b));
    const list = this.selfCasters();
    this.selfShadows.begin(list.map((x) => x.c), lightDir, this.camera, _dark);
    for (const { c, v } of list) if (c.grounded) v.shadow.visible = false;
  }

  /** Gölge düşürecek uçaklar: ekranda en büyük duranlar (yarıçapı 40, yere yakınsa 24 CSS pikselini geçen en çok dört). */
  private selfCasters(): { c: SelfShadowCaster; v: AircraftView; px: number }[] {
    const k = this.renderer.domElement.clientHeight / (2 * Math.tan((this.camera.fov * Math.PI) / 360));
    const list: { c: SelfShadowCaster; v: AircraftView; px: number }[] = [];
    for (const v of this.views.values()) {
      if (!v.root.visible) continue;
      const radius = v.model.radius * v.root.scale.x * 1.06;
      const px = (radius * k) / Math.max(1, this.camera.position.distanceTo(v.root.position));
      if (px > (v.ac.onGround ? 24 : 40)) list.push({ c: { root: v.root, center: v.root.position, radius }, v, px });
    }
    list.sort((a, b) => b.px - a.px);
    return list.slice(0, SLOTS);
  }

  /**
   * Deneme: oyuncunun ilk üssünün (ya da verilen yerin) üstüne istenen hava gelir, sonra kendiliğinden değişir. want: hava değeri
   * (0,72 sağanak, 0,5 parçalı bulutlu, 0,3 açık); null: harekâtın kendi havası.
   */
  bringRain(want: number | null = 0.72, x?: number, z?: number): void {
    this.clouds.refresh();
    if (want === null) {
      this.weather.setKey('');
      return;
    }
    const w = this.world;
    const s = w?.structures.find((q) => q.team === this.playerTeam && q.kind === 'airbase');
    if (!w || (x === undefined && !s)) return;
    this.weather.setKey(`${terrainMap.key}:${w.campaignId}`);
    this.weather.bring(x ?? s!.pos.x, z ?? s!.pos.z, w.time, want);
  }

  /** Yağmurun duyulan payları (0..1): x yerde ve bitkide, y sacda (uçak, top, hangar). Çarptığı yer uzaklaştıkça azalır (audio/ambience.ts). */
  readonly rainHeard = { rain: 0, metal: 0 };

  private hearRain(rain: number): void {
    const { rig, weather } = this;
    const h = this.rainHeard;
    const e = this.camera.position;
    const agl = Math.max(0, e.y - groundLevel(e.x, e.z));
    const near = (d: number) => Math.min(1, Math.max(0, 1.15 / (1 + d / 160) - 0.07));
    // İzlenen uçakta damla uçağa çarpar; yer ayrıca kameranın altında
    const fall = weather.here.rain;
    const ground = near(rig.following ? agl * 1.2 : Math.min(rig.distance, agl * 1.4));
    h.rain = Math.max(fall, rig.following ? 0 : rain) * ground;
    let sheet = rig.following ? 1 : 0;
    if (!sheet && rain > 0 && rig.distance < 900) {
      const t = rig.target;
      for (const v of this.views.values()) {
        if (v.ac.onGround && v.root.visible) sheet = Math.max(sheet, 1 - smoothstep(12, 60, Math.hypot(v.root.position.x - t.x, v.root.position.z - t.z)));
      }
      for (const s of this.world?.structures ?? []) {
        const d = Math.hypot(s.pos.x - t.x, s.pos.z - t.z);
        // Üste apron ve hangarlar pistin yanındadır: park eden uçaklar, sac çatılar
        if (d < 700) sheet = Math.max(sheet, s.kind === 'airbase' ? 0.75 * (1 - smoothstep(350, 650, d)) : s.kind === 'aa' || s.kind === 'radar' || s.kind === 'factory' ? 1 - smoothstep(20, 90, d) : 0);
      }
    }
    h.metal = Math.max(fall, rig.following ? 0 : rain) * sheet * near(rig.distance * 1.3);
  }

  /** Yağmur: damlaların çarpacağı yüzeylerin haritası, yağan ve sıçrayan damlalar, saçaktan akan su. */
  private pour(realDt: number): void {
    const { rig, weather } = this;
    const t = rig.target;
    const gy = groundLevel(t.x, t.z);
    const low = t.y - gy < 25;
    const rain = this.wx ? weather.rainAt(t.x, t.z) : 0;
    const wet = this.wx ? weather.wetAt(t.x, t.z) : 0;
    this.hearRain(rain);
    // Yalnız yere bakarken ve yakındayken; ıslaklık sürerken saçaklar damlar
    const on = this.wx >= 2 && low && rig.distance < 220 && wet > 0.2;
    _rainAt.set(t.x, gy, t.z);
    this.rainMap.setLevel(this.wx);
    const planes = (at: THREE.Vector3, r: number, out: THREE.Object3D[]) => {
      for (const v of this.views.values()) {
        const p = v.root.position;
        if (!v.root.visible || Math.hypot(p.x - at.x, p.z - at.z) > r + 40 || p.y - at.y > 60) continue;
        out.push(v.root);
        v.model.root.userData.whole = v.ac.onGround && !v.broken && !v.santa && !v.fest ? parkedParts(v.ac.spec.model, this.modelDetail, 2) : null;
        for (const l of v.model.lods) l.full.userData.coarse = l.lod;
      }
    };
    this.rainMap.update(on, _rainAt, rig.distance, this.camera, realDt, (at, r) => {
      const out: THREE.Object3D[] = [];
      for (const v of this.structViews.values()) {
        const p = v.group.position;
        if (Math.hypot(p.x - at.x, p.z - at.z) < r + 1500) out.push(v.group);
      }
      planes(at, r, out);
      if (settings.map.scenery) out.push(this.farms.group, this.decor.group);
      return out;
    }, (at, r, out) => {
      planes(at, r, out);
      for (const v of this.structViews.values()) {
        const p = v.group.position;
        if (v.group.visible && Math.hypot(p.x - at.x, p.z - at.z) < r + 60) v.turning(out);
      }
    });
    const dt = this.lifeIdle < 0.25 ? Math.min(realDt, 0.1) : 0;
    // Islak yüzeyler (wet.ts): uzaktan bakınca söner; haritanın okunduğu yerde saçak altı kuru
    const sure = this.rainMap.ready ? 1 - smoothstep(170, 215, rig.distance) : 0;
    this.mapSure = this.rainMap.ready ? this.mapSure + (sure - this.mapSure) * (1 - Math.exp(-realDt / 0.3)) : 0;
    this.wetNow.set(wet * (1 - smoothstep(6000, 14000, rig.distance)), rain, (this.wetNow.z + dt) % 4096, this.mapSure);
    this.aimWet(wet, realDt);
    // Yakındaki uçakların hızı: su yerde aşağı, havada kuyruğa süzülür (duran da yazılır: kaydı olmayan uçak hızlı sayılır, wet.ts)
    const near = wetU.wetAc.value;
    for (const q of near) q.set(0, -1e6, 0, 0);
    if (this.wetWant >= 2 && wet > 0) {
      let n = 0;
      const e = this.camera.position;
      const list = [...this.views.values()].filter((v) => v.root.visible && v.root.position.distanceToSquared(e) < 9e4);
      list.sort((a, b) => a.root.position.distanceToSquared(e) - b.root.position.distanceToSquared(e));
      for (const v of list.slice(0, near.length)) near[n++].set(v.root.position.x, v.root.position.y, v.root.position.z, v.ac.speed);
    }
    this.rain.place({
      cam: this.camera, target: t, dist: rig.distance, following: rig.following, dt, realDt,
      wx: weather.here, level: this.wx, rain, wet, mapped: this.rainMap.ready, atmo: this.atmosphere, bufferH: this.renderer.domElement.height,
    });
  }

  /** Kuşlar, baca dumanı, gece göğü. Kendi saatleri: oyun duruyorken durur, hızlandırmada gerçek hızda akar (kuşlar 4×'te vızıldamasın). */
  private updateLife(w: World, simDt: number, realDt: number): void {
    this.lifeIdle = simDt > 0 ? 0 : this.lifeIdle + realDt;
    const dt = this.lifeIdle < 0.25 ? Math.min(realDt, 0.1) : 0;
    const t = (this.lifeT += dt);
    const px = (2 * Math.tan((this.camera.fov * Math.PI) / 360)) / this.rig.viewH;
    const winter = winterOn();
    this.lifeRoots.length = 0;
    if (settings.map.scenery) {
      this.farms.roots(this.lifeRoots);
      this.decor.roots(this.lifeRoots);
    }
    this.hearth.update(t, this.camera, px, this.atmosphere.hour, winter, this.structViews.values(), this.lifeRoots, settings.map.effects);
    this.birds.update(t, dt, this.camera, this.rig.distance, px, this.atmosphere.sunDir.y, winter, w, settings.map.scenery);
    this.atmosphere.setNight(t, dt, w.time, winter);
  }

  /** Parlama ışığı çiziliyor mu: Yüksek ya da Ultra, ışık ayarı açık, cihaz destekliyor; video kaydında yok. */
  get glowOn(): boolean {
    return !this.fixedBuffer && this.bloom.supported && settings.graphics.light !== 'off' && quality().bloom;
  }

  /** Işık ayarı Tam: huzmeler ve pus da çizilir. */
  get airOn(): boolean {
    return this.glowOn && settings.graphics.light === 'full';
  }

  /**
   * Işık huzmelerinin gücü: güneş ufuktan biraz yükselince belirir, öğlede yarıya iner; kar yağarken ve uzaktan bakınca
   * söner. Hep aynı durmasın: havanın pusu gibi dakikalar içinde güçlenip zayıflar (ara ara belirgin, çoğu zaman hafif).
   */
  private shaftStrength(time: number): number {
    const y = this.atmosphere.sunDir.y;
    const beat = 0.5 + 0.28 * Math.sin(time / 211) + 0.22 * Math.sin(time / 83 + 1.7);
    return 4 * smoothstep(0.01, 0.12, y) * (1 - 0.45 * smoothstep(0.55, 0.93, y)) * (1 - this.atmosphere.overcast) * this.clouds.shown * (0.45 + smoothstep(0.35, 0.85, beat));
  }

  /**
   * Hazırlık bırakılsın: ana menünün sahnesi arkada hazırlanırken oyuncu harekât başlattı ya da kayıt açtı (game.ts withMap).
   * Yeni sahnenin hazırlığı (warm) onu baştan yapar; derlenen gölgelendiriciler kalır.
   */
  hurry = false;

  /**
   * Yükleme ekranı açıkken: sahne bir kez çizilmeden eşlenir (arazi, görüşteki yapılar, uçaklar), sonra gölgelendiriciler
   * arka planda derlenir (KHR_parallel_shader_compile; yoksa ilk kullanımda eskisi gibi). İlk çizim derlemeyi beklemez:
   * telefonda açılışın ilk karesi gölgelendiricileri bekleyerek saniyelerce donuyordu (2026-11-21).
   */
  async warm(): Promise<void> {
    this.hurry = false;
    if (this.world) this.prepareJets(this.world, Infinity);
    // Kalite değişince hazırlanmakta olan modeller: yükleme ekranı açıkken hemen geçilir
    this.setDetail(quality().models);
    this.frame(0, 1, false, false);
    if (glPlain() && !this.fixedBuffer) return this.warmPlain();
    this.syncGroundShadows();
    // Zemin, boyacısı hazır olur olmaz boyanır: ekran kartı onu ilk kullanımda kendi diline çevirirken öbürleri derlenmeyi sürdürür
    glStep('Z');
    const ready = this.terrain.bake.compile();
    // Telefonda önce hız ölçülür (öbür derlemeler ölçümü bozmasın), yavaşsa zemin dokusu küçülür
    if (LOW_MEMORY && !this.fixedBuffer) {
      await ready;
      if (!(await this.probe()) || this.hurry) return;
    }
    const ground = ready.then(() => this.paintSliced()).then(() => glStep('D'));
    // Yalnız şimdi çizilecekler beklenir; yakınlaşınca, ilk inşaatta ya da uçak kalkınca gelenler arka planda derlenir
    const stop = () => this.hurry;
    const seen = compileVisible(this.renderer, this.scene, this.camera, stop);
    const rest = glLevel() === 0 ? compileAll(this.renderer, this.scene, this.camera, stop) : null;
    this.bloom.air = this.airOn;
    if (this.glowOn) this.bloom.prepare();
    this.prepareShadows();
    await Promise.all([ground, seen, rest]);
    if (this.hurry) return;
    glStep('C');
    this.terrain.bake.measure();
    const { rate } = this.terrain.bake;
    if (!rate || this.fixedBuffer) return;
    rateDevice(1e6 / rate, this.gpu.software);
    // Düşük'te 2× keskinlik: ekran pikseli boyama pikselinin ~0,06'sı kadar sürüyor (ölçüm); tam ekran 5 ms'ye sığıyorsa
    const sharp = !this.gpu.software && !this.weak && (window.innerWidth * window.innerHeight * 4 * 0.06) / rate < 5;
    if (sharp === this.sharpLow) return;
    this.sharpLow = sharp;
    this.applyResolution();
    this.fitGround();
  }

  /**
   * Sade çizimin hazırlığı (glGuard.ts 2. düzey): sahnenin parçaları sırayla, her biri tek başına derlenip bir kez çizilir ve ekran
   * kartının bitirmesi beklenir. Ekran kartı yine çökerse hangisinde çöktüğü saklanır; o parça sonraki açılışta çizilmez (zemin ve
   * yapılar en yalın malzemeyle çizilir).
   */
  private async warmPlain(): Promise<void> {
    const gl = this.renderer.getContext() as WebGL2RenderingContext;
    const names = new Map<THREE.Object3D, string>();
    for (const o of this.terrain.roots) names.set(o, 'terrain');
    for (const [key, v] of Object.entries(this) as [string, { mesh?: unknown; group?: unknown; line?: unknown } | null][]) {
      for (const o of [v, v?.mesh, v?.group, v?.line]) if (o instanceof THREE.Object3D && o.parent === this.scene && !names.has(o)) names.set(o, key);
    }
    // Katmanların sahneye doğrudan eklediği ağlar (scenery, clouds, atmosphere…)
    for (const [key, v] of Object.entries(this)) {
      if (!v || typeof v !== 'object' || v instanceof THREE.Object3D) continue;
      for (const [k2, w] of Object.entries(v as object)) {
        for (const o of Array.isArray(w) ? w : [w]) if (o instanceof THREE.Object3D && o.parent === this.scene && !names.has(o)) names.set(o, `${key}.${k2}`);
      }
    }
    for (const [o, name] of names) if (name !== 'terrain' && name !== 'structGroup' && glBare(name)) this.scene.remove(o);
    const kids = this.scene.children.filter((c) => !(c as THREE.Light).isLight);
    const was = kids.map((c) => c.visible);
    kids.forEach((c) => (c.visible = false));
    let k = 0;
    for (; k < kids.length; k++) {
      const c = kids[k] as THREE.Mesh<THREE.BufferGeometry, THREE.MeshLambertMaterial>;
      // Yakınlaşınca gereken yapı malzemeleri (warm.ts boş ağlar): yalnız derlenir; Blender dokulu olanlar bu kalitede yok
      const only = c.name === 'hazırlık' && !c.material.map && (c.material as THREE.Material) !== plantShadowMaterial;
      if (!was[k] && !only) continue;
      const name = names.get(c) ?? `${c.name || c.type}${k}`;
      c.visible = true;
      if (only) c.frustumCulled = false;
      glStep(`D:${name}`);
      await compileVisible(this.renderer, this.scene, this.camera);
      if (!only) {
        glStep(`C:${name}`);
        this.renderer.render(this.scene, this.camera);
      }
      if (!(await gpuDone(gl, true))) break;
      c.visible = false;
    }
    kids.forEach((c, i) => (c.visible = was[i]));
    if (k === kids.length) glStep('C');
  }

  /** Boyama hızı (telefonda, zemin boyanmadan önce): ~0,1 sn'lik birkaç küçük parça. false: bağlantı koptu. */
  private async probe(): Promise<boolean> {
    if (!(await this.paintSliced(6))) return false;
    const { rate } = this.terrain.bake;
    if (!rate || rate >= WEAK_RATE || this.weak) return true;
    this.weak = true;
    this.applyResolution();
    this.groundFit = 0;
    this.fitGround();
    return true;
  }

  /**
   * Yükleme ekranında zemini boya: parça parça, her parçanın ekran kartında bitmesi beklenerek. Hepsi birden verilince iş zayıf
   * telefonda ~10 sn sürüyor, sürücü çökmüş sayıp kesiyordu (glGuard.ts). Parça ~30 ms'ye göre büyür ya da küçülür: hızlı kartta
   * birkaç parçada biter. false: bağlantı koptu.
   */
  private async paintSliced(max = 5000): Promise<boolean> {
    const { bake } = this.terrain;
    if (this.fixedBuffer || !this.terrain.painted) {
      this.paintGround(Infinity);
      this.renderer.getContext().flush();
      return true;
    }
    const gl = this.renderer.getContext() as WebGL2RenderingContext;
    let budget = bake.rate ? Math.max(8192, bake.rate * SLICE_MS) : 8192;
    for (let i = 0; i < max && !this.hurry; i++) {
      const before = bake.painted;
      const t = performance.now();
      this.paintGround(budget);
      const px = bake.painted - before;
      if (!(await gpuDone(gl))) return false;
      const ms = Math.max(0.5, performance.now() - t);
      // İlk parça sürücünün bekleyen işini de taşır: sayılmaz
      if (i > 0 && px >= 4096) bake.rate = Math.max(bake.rate, px / ms);
      if (bake.ready || !px) break;
      budget = Math.min(1048576, Math.max(8192, budget * Math.min(4, Math.max(0.25, SLICE_MS / ms))));
    }
    return true;
  }

  /**
   * Bir karede boyanacak zemin (piksel): yükleme ekranında ölçülen hıza göre karenin beşte biri kadar sürsün. Yavaş telefonda
   * kaydırırken takılma olmaz, yeni yer birkaç kare daha bulanık kalır; hızlı ekran kartında hemen netleşir.
   */
  private paintBudget(realDt: number): number {
    if (this.fixedBuffer) return Infinity;
    const rate = this.terrain.bake.rate;
    if (!rate) return QUALITY_RANK[settings.graphics.quality] >= 2 ? 262144 : 98304;
    return Math.min(524288, Math.max(this.weak || glLevel() > 0 ? 4096 : 16384, rate * Math.min(5, Math.max(2, realDt * 200))));
  }

  /**
   * Art yakıcı alevi, lüle, füze motoru ve buhar konisi: hızlı bir jet üste, bantta ya da havada ilk belirdiğinde arka planda derlenir
   * (kare başına bir ağ). Yoksa oyun ilk alevde ve ses hızını ilk aşışta birkaç yüz ms donuyordu. Böyle uçak yoksa hiç derlenmez.
   */
  private prepareJets(w: World, realDt: number): void {
    if (!this.jetWarm) {
      this.jetLook -= realDt;
      if (this.jetLook > 0) return;
      this.jetLook = 1;
      const fast = (id: string): boolean => SPECS[id]?.engine.kind === 'jet' && SPECS[id].vMax >= 277;
      if (!w.structures.some((s) => s.airbase?.inventory.some((a) => fast(a.specId)) || s.factory?.queue.some((q) => fast(q.specId)))
        && !w.aircraft.some((a) => fast(a.spec.id))) return;
      this.jetWarm = [...warmFlames(), this.vapor.warm()];
      const g = new THREE.Group();
      g.visible = false;
      g.add(...this.jetWarm.slice(0, -1));
      this.scene.add(g);
    }
    const o = this.jetWarm.shift();
    if (!o) return;
    const sun = this.atmosphere.sun;
    const was = sun.castShadow;
    for (const on of this.shadows.enabled ? [false, true] : [was]) {
      sun.castShadow = on;
      this.renderer.compile(o, this.camera, this.scene);
    }
    sun.castShadow = was;
  }

  /** Güneş gölgesinin gölgelendiricileri arka planda derlenir; bitince gölge açılır (shadows.ts ready). */
  private prepareShadows(): void {
    const sh = this.shadows;
    const q = this.snowQ;
    if (sh.ready || this.shadowFor === q || !sh.enabled) return;
    this.shadowFor = q;
    const sun = this.atmosphere.sun;
    const list = (this.renderer.info.programs ?? []) as unknown as { isReady(): boolean }[];
    const compile = (): void => {
      const was = sun.castShadow;
      sun.castShadow = true;
      this.renderer.compile(this.scene, this.camera);
      sun.castShadow = was;
    };
    compile();
    const poll = (): void => {
      // Beklerken kalite değişti: yenisi kendi sırasını başlattı
      if (this.shadowFor !== q) return;
      // Süre sınırı yok: 40 sn sonra hazır olmadan açılınca yavaş bilgisayarda oyun derleme bitene dek donuyordu (2026-12-25)
      if (!list.every((p) => p.isReady())) {
        setTimeout(poll, 150);
        return;
      }
      // Derleme sürerken kurulanların (yapılar, yeni ayrıntıdaki uçaklar) gölgeli sürümleri de; yenisi çıkmayana dek
      const n = list.length;
      compile();
      if (list.length > n) {
        setTimeout(poll, 150);
        return;
      }
      // Gölge haritasının küçük gölgelendiricileri en son: derleme sırası boşken kısa sürer
      warmShadowDepth(this.renderer);
      sh.ready = true;
      this.shadowFor = -1;
    };
    poll();
  }

  /** Yapıların, çiftliklerin ve köylerin boyalı zemine düşen gölgesi (groundShadow.ts): biten ve ayakta duran yapılar. */
  private syncGroundShadows(): void {
    if (!this.terrain.painted) return;
    const out = this.shadowRoots;
    out.length = 0;
    for (const v of this.structViews.values()) {
      if (v.s.build < 1 || v.s.hp <= 0) continue;
      v.group.userData.shadowGone = true;
      out.push(v.group);
    }
    this.farms.roots(out);
    this.decor.roots(out);
    this.terrain.bake.shadows.sync(this.terrain.bake, out);
  }

  /** Zemin dokularını kameranın şimdiki yerine göre boya (kare başına en çok budget piksel). */
  private paintGround(budget: number): void {
    this.camera.updateMatrixWorld();
    this.terrain.paint(this.camera, this.renderer.domElement.height, this.atmosphere.lightDir, budget);
  }

  /** Yapı tabanlarını süs katmanına bildir (ağaç, ev, tarla temizlenir). */
  private updateClearings(w: World): void {
    let key = `${w.roadVersion}:`;
    for (const s of w.structures) key += `${s.id}:${Math.round(s.pos.x)}:${Math.round(s.pos.z)}${s.kind === 'deepmine' ? 'd' : ''},`;
    if (key === this.clearKey) return;
    this.clearKey = key;
    // Yıkıntı da açıklıkta kalır: yıkılan yapının üstünde bir anda orman bitmesin (2026-12-17)
    const list: Circle[] = w.structures.map((s) => {
      const half = Math.hypot(s.def.halfW, s.def.halfL);
      return s.kind === 'airbase' ? { x: s.pos.x, z: s.pos.z, r: clearHook.airbaseR } : { x: s.pos.x, z: s.pos.z, r: half + 25, wood: half + WOOD_GAP };
    });
    // Yollar: şerit boyunca küçük daireler (yolda ağaç kalmasın)
    for (const r of w.roads) {
      const len = Math.hypot(r.bx - r.ax, r.bz - r.az);
      const n = Math.max(1, Math.ceil(len / 20));
      for (let i = 0; i <= n; i++) list.push({ x: r.ax + ((r.bx - r.ax) * i) / n, z: r.az + ((r.bz - r.az) * i) / n, r: 12 });
    }
    // Üssün çevresi: yeni zeminde tarla ve orman tel örgüye dek gelir
    baseRects.length = 0;
    for (const s of w.structures) {
      if (s.kind !== 'airbase') continue;
      baseRects.push({ x: s.pos.x + Math.cos(s.heading) * 244, z: s.pos.z + Math.sin(s.heading) * 244, hw: 500, hl: 1400, h: s.heading });
    }
    setClearings(list);
  }

  /** Savaş sisi: oyuncu bu düşmanı biliyor mu. */
  isVisible(ac: Aircraft): boolean {
    const w = this.world;
    if (!w || !settings.map.fogOfWar || ac.team === this.playerTeam) return true;
    if (w.teams[this.playerTeam].intel.contacts.has(ac.id)) return true;
    for (const f of w.flights) if (f.team === this.playerTeam && f.contacts.has(ac.id)) return true;
    return false;
  }

  /** Ekran noktasına en yakın uçak ya da yapı. */
  pick(x: number, y: number, filter?: (a: Aircraft) => boolean): Pick {
    const ac = this.pickAircraft(x, y, 26, filter);
    if (ac) return { kind: 'aircraft', ac };
    const s = this.pickStructure(x, y);
    return s ? { kind: 'structure', s } : null;
  }

  pickAircraft(x: number, y: number, maxPx = 26, filter?: (a: Aircraft) => boolean): Aircraft | null {
    const w = this.world;
    if (!w) return null;
    const r = this.dom.getBoundingClientRect();
    let best: Aircraft | null = null;
    let bestD = maxPx;
    for (const ac of w.aircraft) {
      if (ac.status !== 'flying' || !this.isVisible(ac)) continue;
      if (filter && !filter(ac)) continue;
      _v.copy(ac.pos).project(this.camera);
      if (_v.z > 1) continue;
      const d = Math.hypot(((_v.x + 1) / 2) * r.width - x, ((1 - _v.y) / 2) * r.height - y);
      if (d < bestD) {
        bestD = d;
        best = ac;
      }
    }
    return best;
  }

  pickStructure(x: number, y: number, filter?: (s: Structure) => boolean): Structure | null {
    const w = this.world;
    if (!w) return null;
    const g = this.groundPoint(x, y);
    const r = this.dom.getBoundingClientRect();
    let best: Structure | null = null;
    let bestD = Infinity;
    for (const s of w.structures) {
      if (filter && !filter(s)) continue;
      _v.copy(s.pos).project(this.camera);
      if (_v.z > 1) continue;
      let d = Math.hypot(((_v.x + 1) / 2) * r.width - x, ((1 - _v.y) / 2) * r.height - y);
      if (g) {
        const reach = s.kind === 'airbase' ? RUNWAY_HALF : s.def.radius * 2.2;
        const gd = Math.hypot(g.x - s.pos.x, g.z - s.pos.z);
        // Pistin alanındaki yapı öne geçer: skor eşitken listede önce gelen üs kazanıyor, bitişikteki fabrika hiç seçilemiyordu
        if (gd < reach) d = Math.min(d, s.kind === 'airbase' ? 10 : 9 * (gd / reach));
      }
      if (d < 30 && d < bestD) {
        bestD = d;
        best = s;
      }
    }
    return best;
  }

  groundPoint(x: number, y: number): THREE.Vector3 | null {
    const out = new THREE.Vector3();
    return this.rig.groundAt(x, y, out) ? out : null;
  }

  /** Radar kapsama katmanını yeniden hesaplanmaya zorla. */
  invalidateCoverage(): void {
    this.coverageKey = '';
  }

  // --- Yapılar -----------------------------------------------------------------

  /** Yeni kurulan ya da taşınan yapının düzleştirmesi yakındaki yapıların arazisini değiştirmiş olabilir: onları yeniden oturt. */
  private regroundNear(s: Structure): void {
    const reach = Math.hypot(s.def.halfW, s.def.halfL) + 600;
    for (const o of this.structViews.values()) {
      if (o.s !== s && Math.hypot(o.s.pos.x - s.pos.x, o.s.pos.z - s.pos.z) < reach + Math.hypot(o.s.def.halfW, o.s.def.halfL)) o.reground();
    }
  }

  /** Yapının ağır görünümü şimdi gerekli mi: görüş alanında ve ekranda viewMinPx'ten büyük. */
  private wantsView(s: Structure, pxPerM: number): boolean {
    // Video kaydı (sabit tampon): kamera uçarken yapılar kareye sonradan girmesin, hepsi baştan kurulur
    if (this.fixedBuffer) return true;
    const r = viewRadius(s);
    _sphere.center.copy(s.pos);
    _sphere.radius = r;
    if (!_frustum.intersectsSphere(_sphere)) return false;
    return (r / Math.max(1, this.camera.position.distanceTo(s.pos))) * pxPerM >= this.viewMinPx;
  }

  private syncStructures(w: World, simDt: number): void {
    // Ağır görünüm (on binlerce üçgenlik üs, fabrika, ev) yalnız görüşte ve ekranda birkaç pikselden büyük yapıya kurulur,
    // yakından uzağa ve kare başına ~6 ms bütçeyle (en az bir); halka ve etiket her yapıda. Eskiden bütün yapılar ilk karede
    // kuruluyordu: ana menü ve harekât başı telefonda saniyelerce donuyordu, ekranda 1–2 piksellik yapılar için (2026-11-21).
    const cam = this.camera;
    cam.updateMatrixWorld();
    crewCam.copy(cam.position);
    _frustum.setFromProjectionMatrix(_m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const pxPerM = this.rig.viewH / (2 * Math.tan((cam.fov * Math.PI) / 360));
    // Yer personeli: ekran dışındaki ve piksel boyundaki figür çizilmez, oynamaz (video kaydında hepsi)
    crewView.frustum.copy(_frustum);
    crewView.pxPerM = this.fixedBuffer ? Infinity : pxPerM;
    const bulk = this.bulkViews;
    this.bulkViews = false;
    const missing: Structure[] = [];
    const winter = winterOn();
    for (const s of w.structures) {
      const was = this.knownStructs.get(s.id);
      let v = this.structViews.get(s.id);
      if (was !== s.kind) {
        this.knownStructs.set(s.id, s.kind);
        this.regroundNear(s);
        if (was) {
          // Tür değişti (maden ocağı derin ocak oldu): yeni modeli, yeni adı
          if (v) {
            this.structGroup.remove(v.group);
            v.dispose();
            this.structViews.delete(s.id);
            v = undefined;
          }
          const lbl = this.structLabels.get(s.id);
          if (lbl) lbl.textContent = s.name;
          this.labelSize.delete(s.id);
        }
      }
      if (v && v.placeKey !== placeKeyOf(s)) {
        // Taşındı ya da döndürüldü: görünüm yeni yerinde yeniden kurulur, yeni yerin komşuları oturtulur
        this.structGroup.remove(v.group);
        v.dispose();
        this.structViews.delete(s.id);
        v = undefined;
        this.regroundNear(s);
      }
      if (v && v.winter !== winter) {
        // Kış haritası açıldı ya da kapandı (erken erişim): süslü ya da süssüz yeniden kurulur. Yer aynı: komşular oturtulmaz
        // (taşınma yoluyla her yapı komşularını yeniden oturtuyordu: kasabada yüzlerce gereksiz iş, telefonda saniyelerce donma)
        this.structGroup.remove(v.group);
        v.dispose();
        this.structViews.delete(s.id);
        v = undefined;
      }
      if (v && s.fire && v.fireLevel !== s.fire.level) {
        // İtfaiye merkezi seviye atladı: yeni seviyenin modeli
        this.structGroup.remove(v.group);
        v.dispose();
        this.structViews.delete(s.id);
        v = undefined;
      }
      if (!this.structLabels.has(s.id)) {
        const lbl = document.createElement('div');
        // Şehir binasının adı yer seçerken gizlenir: üstünde payı yazar (ui/placing.ts)
        lbl.className = `slabel t${s.team}${s.def.category === 'city' ? ' city' : ''}`;
        lbl.textContent = s.name;
        this.labelLayer.appendChild(lbl);
        this.structLabels.set(s.id, lbl);
      }
      if (!v && this.wantsView(s, pxPerM)) missing.push(s);
    }
    // Yıkılıp kaldırılan yapı (oyuncunun yıkımı, world.demolishStructure): görünümü, halkası ve etiketi gider
    if (this.knownStructs.size > w.structures.length) {
      const alive = new Set(w.structures.map((s) => s.id));
      for (const id of this.knownStructs.keys()) {
        if (alive.has(id)) continue;
        this.knownStructs.delete(id);
        const v = this.structViews.get(id);
        if (v) {
          this.structGroup.remove(v.group);
          v.dispose();
        }
        this.structViews.delete(id);
        this.structLabels.get(id)?.remove();
        this.structLabels.delete(id);
        this.labelSize.delete(id);
      }
    }
    this.structRings.sync(w.structures, this.rings);
    this.viewsLeft = missing.length;
    if (missing.length) {
      const t0 = performance.now();
      missing.sort((a, b) => cam.position.distanceToSquared(a.pos) - cam.position.distanceToSquared(b.pos));
      let made = 0;
      for (const s of missing) {
        if (!bulk && !this.fixedBuffer && made > 0 && performance.now() - t0 > 6) break;
        const v = new StructureView(s);
        this.structViews.set(s.id, v);
        this.structGroup.add(v.group);
        made++;
      }
    }
    for (const s of w.structures) {
      const v = this.structViews.get(s.id);
      if (!v) continue;
      v.sync(simDt, cam.position);
      v.cut();
      // Hasarlı yapı tüter
      const ratio = s.hp / s.maxHp;
      if (ratio < 0.7 && w.time >= v.nextSmoke && settings.map.effects) {
        // Yangın noktaları ilk dumanda seçilir (büyük yapıda üç, küçükte bir); her sütun kendi noktasından
        if (!v.firePts) {
          v.firePts = Array.from({ length: s.def.radius > 60 ? 3 : 1 }, () => {
            const a = Math.random() * Math.PI * 2;
            const r = Math.random() * s.def.radius * 0.55;
            return [Math.cos(a) * r, Math.sin(a) * r];
          });
        }
        v.nextSmoke = w.time + (0.25 + ratio * 0.6) / v.firePts.length;
        const [fx, fz] = v.firePts[Math.floor(Math.random() * v.firePts.length)];
        _v.set(s.pos.x + fx + (Math.random() - 0.5) * 8, s.pos.y + 15, s.pos.z + fz + (Math.random() - 0.5) * 8);
        this.effects.buildingSmoke(_v, ratio < 0.3, this.cinemaSmoke);
      }
      // Uçaksavar namlu alevleri: bu karede atılan her mermi için ateşleyen namlunun ucundan (sim'in mermi sayacı AAMount.shots;
      // çok namlulu silahta alev ve iz mermisi aynı namludan). Hızlandırmada bir karede namlu sayısından çok atış birleşir.
      if (s.aa) {
        s.aa.mounts.forEach((m, i) => {
          const last = v.aaSeen[i];
          v.aaSeen[i] = m.shots;
          if (last === undefined || m.shots <= last || !settings.map.effects) return;
          const wd = AA_WEAPONS[m.weapon];
          // Füzeli aracın ateşi ve dumanı füzenin kendisinden (missileLaunch)
          if (wd.missile) return;
          const [ox, oz] = AASite.mountOffset(m.pit);
          // Namlu doğrultusu (pusula açısı ve yükseliş) ve yuvanın zemini (ağır topta kalkan toz)
          const cp = Math.cos(m.pitch);
          _aaDir.set(Math.sin(m.yaw) * cp, Math.sin(m.pitch), -Math.cos(m.yaw) * cp);
          _aaGround.set(s.pos.x + ox, s.pos.y, s.pos.z + oz);
          const n = Math.min(m.shots - last, v.barrels(i));
          for (let k = m.shots - n + 1; k <= m.shots; k++) {
            // Alev modeldeki namlu ucundan (yükseliş açısı dahil); model yoksa yuvanın önünden
            if (!v.muzzleAt(i, k, _v)) {
              const reach = m.weapon === 'aa128' ? 8 : wd.medium ? 5 : 3;
              _v.set(s.pos.x + ox + Math.sin(m.yaw) * reach, s.pos.y + 3, s.pos.z + oz - Math.cos(m.yaw) * reach);
            }
            this.effects.gunFire(_v, _aaDir, this.rig.fxScale, wd.bore, _aaGround, muzzleDevice(m.weapon));
          }
        });
      }
    }
  }

  // --- Uçaklar ---------------------------------------------------------------

  /** Noel Baba'nın malzemesindeki gece göğü: eşdikdörtgen kaynak → hazır PMREM dokusu (bütün kızaklar paylaşır). */
  private readonly santaEnv = new WeakMap<THREE.Texture, THREE.Texture>();

  /**
   * Noel Baba'nın kopyası sahneye girmeden hazırlanır; hepsi bitince biter, ilk gelişte çizim hiçbirini beklemez:
   * - gece göğü yansımasının PMREM'i (santaPmrem; eskiden three.js ilk derlemede kendisi yapıyordu, bulanıklaştırma gölgelendiricisi
   *   orada derlenip telefon benzetiminde kareyi ~90 ms bekletiyordu),
   * - kızağın gölgelendiricileri (sahnenin ışıklarıyla, güneş gölgesi açıksa gölgeli sürümü de), arka planda derlenir,
   * - derlenen her programın ilk kullanım sorgusu (değişken yerleri; Orta'da ~30 ms) ayrı görevlerde, kızağın gireceği karede değil.
   */
  private async warmSanta(o: THREE.Object3D): Promise<void> {
    const mats = new Set<THREE.Material>();
    o.traverse((c) => {
      const m = (c as THREE.Mesh).material;
      if (m) for (const x of Array.isArray(m) ? m : [m]) mats.add(x);
    });
    for (const m of mats) {
      const sm = m as THREE.MeshStandardMaterial;
      const src = sm.envMap;
      if (!src || src.mapping !== THREE.EquirectangularReflectionMapping) continue;
      let cube = this.santaEnv.get(src);
      if (!cube) {
        cube = await this.santaPmrem(src);
        this.santaEnv.set(src, cube);
      }
      sm.envMap = cube;
    }
    const before = new Set(this.renderer.info.programs ?? []);
    const sun = this.atmosphere.sun;
    const was = sun.castShadow;
    for (const on of this.shadows.enabled ? [false, true] : [was]) {
      sun.castShadow = on;
      this.renderer.compile(o, this.camera, this.scene);
    }
    sun.castShadow = was;
    await this.programsReady();
    for (const p of [...(this.renderer.info.programs ?? [])].filter((q) => !before.has(q))) {
      await new Promise((r) => setTimeout(r, 0));
      p.getUniforms();
    }
  }

  /**
   * Eşdikdörtgen dokudan PMREM (Standard malzemenin yansıması). three.js'in bulanıklaştırma gölgelendiricisi dokunun boyuna bağlı ve
   * yalnız çizerken derleniyor: aynı boyla önceden kurulur, arka planda derlenir, hazır olunca çizilir (three r172'nin iç alanları;
   * yoksa doğrudan çizilir, eskisi gibi bekletir).
   */
  private async santaPmrem(src: THREE.Texture): Promise<THREE.Texture> {
    const pm = new THREE.PMREMGenerator(this.renderer);
    const inner = pm as unknown as {
      _setSize?: (n: number) => void;
      _allocateTargets?: () => THREE.WebGLRenderTarget;
      _compileMaterial?: (m: THREE.Material) => void;
      _blurMaterial?: THREE.Material | null;
    };
    const w = (src.image as { width?: number } | null)?.width;
    if (w && inner._setSize && inner._allocateTargets && inner._compileMaterial) {
      inner._setSize(w / 4);
      inner._allocateTargets().dispose();
      // Çizimdeki gibi bir hedefe (program anahtarında çıkış renk uzayı ve ton eşleme var: ekrana derlenen başka program olurdu)
      const prev = this.renderer.getRenderTarget();
      const tmp = new THREE.WebGLRenderTarget(1, 1);
      this.renderer.setRenderTarget(tmp);
      if (inner._blurMaterial) inner._compileMaterial(inner._blurMaterial);
      pm.compileEquirectangularShader();
      this.renderer.setRenderTarget(prev);
      tmp.dispose();
      await this.programsReady();
    }
    const rt = pm.fromEquirectangular(src);
    pm.dispose();
    return rt.texture;
  }

  /** Bütün gölgelendirici programları derlenince (KHR_parallel_shader_compile; yoksa hemen); en çok 20 sn. */
  private programsReady(): Promise<void> {
    const list = (this.renderer.info.programs ?? []) as unknown as { isReady(): boolean }[];
    const until = performance.now() + 20000;
    return new Promise((done) => {
      const poll = (): void => {
        if (list.every((p) => p.isReady()) || performance.now() > until) done();
        else setTimeout(poll, 30);
      };
      setTimeout(poll, 30);
    });
  }

  /**
   * Hareketli parçalar (eklemi olan modellerde): kanatçık yuvarlanma hızına, irtifa dümeni istenen yüke, istikamet
   * dümeni dönüşe uyum için yuvarlanmaya göre; flap kalkışta 20°, inişte 55°; hava freni 55°. Takım ~4 sn'de katlanır
   * (ana bacaklar içe, burun bacağı öne), kalkıkken gizlenir; iniş farı takım inikken açık. Hepsi yumuşak geçişle.
   */
  /**
   * Noel Baba'nın kızağı (her kare): model yüklenince kurulur, animasyon ve büyü ışığı oyun saatiyle; sabah solarken saydamlaşır.
   * Kızağın patenlerinden ve geyiklerin toynaklarından sim tozu dökülür (festiveFx.ts glitter; efektler kapalıyken yarısı):
   * kıvılcımlar karede geçilen yol boyunca dağıtılır (boncuk dizisi olmasın), kızağın hızının küçük bir payını taşır.
   */
  private syncSanta(v: AircraftView, w: World, simDt: number, scale: number, k: number): void {
    const rig = v.santa!;
    const s = v.ac.santa;
    rig.build((o) => this.warmSanta(o));
    const fade = s && s.fadeAt >= 0 ? Math.min(1, (w.time - s.fadeAt) / SANTA.fade) : 0;
    rig.update(simDt, this.atmosphere.night, fade, v.lod);
    if (!v.visible || simDt <= 0 || v.ac.status !== 'flying') return;
    const vel = s ? s.vel : _w.set(0, 0, 0);
    const q = this.festFx.quality * (settings.map.effects ? 1 : 0.5);
    v.sparkAcc = Math.min((v.sparkAcc ?? 0) + (80 + 220 * fade) * q * simDt, 14);
    v.auraAcc = Math.min((v.auraAcc ?? 0) + 55 * (1 - fade) * q * simDt, 10);
    const white = 0.7 + 0.25 * fade;
    _glitCarry.copy(vel).multiplyScalar(0.06);
    const pts = SPARKLE_POINTS;
    let i = 0;
    // Arkada kalan sim tozu: yarısı kızaktan, yarısı geyiklerin toynaklarından
    while (v.sparkAcc >= 1) {
      v.sparkAcc -= 1;
      const pt = i++ % 2 === 0 ? pts[Math.floor(Math.random() * 4)] : pts[4 + Math.floor(Math.random() * (pts.length - 4))];
      _glit.copy(pt).multiplyScalar(scale).applyQuaternion(v.iq).add(v.ip).addScaledVector(vel, -Math.random() * simDt);
      this.festFx.glitter(_glit, _glitCarry, k, white);
    }
    // Kafilenin çevresindeki pırıltı: herhangi bir çıkış noktasının 1,6 m yakınında, kızakla birlikte gider
    while (v.auraAcc >= 1) {
      v.auraAcc -= 1;
      const pt = pts[Math.floor(Math.random() * pts.length)];
      _glit.set((Math.random() - 0.5) * 3.2, (Math.random() - 0.3) * 2.4, (Math.random() - 0.5) * 3.2).add(pt);
      _glit.multiplyScalar(scale).applyQuaternion(v.iq).add(v.ip);
      this.festFx.aura(_glit, vel, k);
    }
  }

  private animateParts(v: AircraftView, dt: number, gearDown: boolean, pitch: number, lift: number): void {
    const j = v.model.joints;
    if (!j.aileronL && !j.takimL) return;
    const ac = v.ac;
    const c = ac.controls;
    const s = v.surf;
    const fly = ac.status === 'flying' && !ac.onGround;
    const k = 1 - Math.exp(-dt * 10);
    const slow = 1 - Math.exp(-dt * 1.6);
    const roll = fly ? clampN(ac.rollRate / 2.5, -1, 1) : 0;
    // Pist başında dururken kumanda denetimi: kanatçıklar, irtifa ve istikamet dümeni sırayla bir yana bir yana. Taksi sırasında her
    // duruşun ilk 9 saniyesinde
    const run = ac.brain.ops.mode === 'taxi' ? ac.brain.ops.taxi : null;
    const still = ac.onGround && ac.status === 'flying' && ac.speed < (run ? 0.3 : 4);
    s.chk = still ? s.chk + dt : 0;
    const check = still && (!run || s.chk < 9);
    const w = s.chk * 2.4;
    s.ail += ((check ? Math.sin(w) * 0.3 : roll * 0.3) - s.ail) * k;
    // Kalkış ve inişte pilot burnu kaldırırken lövyeyi çeker, kuyruğu kaldırırken iter (gövde açısının değişiminden)
    const ops = ac.brain.ops;
    const stick = ops.mode === 'none' ? 0 : clampN((ac.tiltDeg - ac.prevTiltDeg) * 60 * 0.06, -0.28, 0.32) + clampN(ac.tiltDeg, 0, 12) * 0.012;
    s.ele += ((check ? Math.sin(w - 1.6) * 0.3 : (fly ? clampN((c.nCmd - 1) / 6, -0.5, 1) * 0.35 : 0) + stick) - s.ele) * (ops.mode === 'none' ? k : 1 - Math.exp(-dt * 5));
    // Takside dönüşe istikamet dümeniyle ve dönen tekerle girer
    s.rud += ((check ? Math.sin(w * 0.7 - 3) * 0.35 : run ? clampN(run.yaw * 4, -1, 1) * 0.3 : roll * 0.07) - s.rud) * k;
    if (!run || ac.speed > 0.5) s.steer += ((run ? run.yaw / ac.speed : 0) - s.steer) * (1 - Math.exp(-dt * 5));
    // Flap: kalkış koşusunda 20° (taksiden gelen, piste girerken açar; havalanınca, takım toplanırken kalkar), inişte 55°; motorla ~12°/sn
    const takeoffFlap = (ac.onGround && (c.throttle > 0.6 || !!run?.cleared)) || (ops.mode === 'climbout' && (s.gear > 0.3 || c.flaps)) ? 0.35 : 0;
    const flapTo = c.flaps ? takeoffFlap || 0.96 : takeoffFlap;
    s.flap += clampN((flapTo - s.flap) * (1 - Math.exp(-dt * 3)), -dt * 0.22, dt * 0.22);
    s.brake += ((c.diveBrake || c.airBrake ? 0.96 : 0) - s.brake) * slow;
    // Takım: hafif uçakta ~4 sn, ağırda 8 sn'ye kadar; kapakları tekerden sonra kapanan uçakta yarısı kadar daha uzun
    const gearS = clampN(ac.spec.massEmpty / 2200, 4, 8) * (v.model.gearRig?.pace ?? 1);
    s.gear = gearDown ? Math.min(1, s.gear + dt / gearS) : Math.max(0, s.gear - dt / gearS);
    // Çizilmeyen uçakta yalnız kumandaların hâli yürür, eklemler görününce o hâle döner
    const hinge = v.root.visible ? hingeTo : noHinge;
    hinge(j.aileronL, -s.ail);
    hinge(j.aileronR, s.ail);
    hinge(j.elevatorL, s.ele);
    hinge(j.elevatorR, s.ele);
    hinge(j.flapL, -s.flap);
    hinge(j.flapR, -s.flap);
    hinge(j.flapDL, -s.flap);
    hinge(j.flapDR, -s.flap);
    hinge(j.rudder, s.rud);
    hinge(j.rudderR, s.rud);
    hinge(j.airbrakeL, -s.brake);
    hinge(j.airbrakeR, s.brake);
    // Su-7B: gövdenin iki yanında altta birer levha daha
    hinge(j.airbrake2L, -s.brake);
    hinge(j.airbrake2R, s.brake);
    // Hücum kenarı yarıkları (F-86F-40): hava akımıyla kendiliğinden açılır. Yerde açık durur; uçuşta ~410 km/sa altında
    // açılmaya başlar, ~290 km/sa altında tam açık; orta hızda sert dönüşte (hücum açısı büyüyünce) de açılır
    if (j.slat0L) {
      const slowOpen = clampN((115 - ac.speed) / 35, 0, 1);
      const pull = fly ? clampN((c.nCmd - 2.5) / 2, 0, 1) * clampN((230 - ac.speed) / 60, 0, 1) : 0;
      s.slat += ((ac.onGround ? 1 : Math.max(slowOpen, pull)) - s.slat) * (1 - Math.exp(-dt * 6));
      for (const n of ['slat0L', 'slat0R', 'slat1L', 'slat1R', 'slat2L', 'slat2R']) hinge(j[n], s.slat * 0.2);
    }
    // B-66B'nin kanat üstü bozucuları: kanatçıkla birlikte, yalnız alçalan kanatta kalkar
    hinge(j.spoilL, Math.max(0, -s.ail) * 2);
    hinge(j.spoilR, Math.max(0, s.ail) * 2);
    // Parmak frenleri (B-57B iç kanadı) hava frenleriyle birlikte dikilir
    hinge(j.fingerL, -s.brake * 1.5);
    hinge(j.fingerR, s.brake * 1.5);
    // Bomba kapakları: kol bomba koşusuna başlayınca açılır (1,5 sn), son bombadan 5 sn sonra kapanır. Tu-14'te iki
    // kapak yanlara açılır; B-57B'nin dönen kapağı 180° döner, iç yüzündeki bombalar gövdenin altına çıkar (kapakta
    // bomba kalmayınca gizlenir)
    if (j.bayL || j.bayRot) {
      if (ac.bombCount < s.bombs) s.drop = 0;
      else s.drop += dt;
      s.bombs = ac.bombCount;
      const run = ac.flight?.bomb;
      // Taarruza da çıkan Buccaneer'ın kapağı hedefe tırmanıp dalarken açılır
      const at = ac.brain.attack.phase;
      const dive = ac.spec.strikeDuty && ac.bombCount > 0 && ac.flight?.plan.type === 'attack' && (at === 'popup' || at === 'dive');
      const open = (!!run?.started && !run.released && ac.bombCount > 0) || dive || s.drop < 5;
      s.bay = clampN(s.bay + ((open ? 1 : -1) * dt) / 1.5, 0, 1);
      const e = s.bay * s.bay * (3 - 2 * s.bay);
      hinge(j.bayL, e * 1.5);
      hinge(j.bayR, e * 1.5);
      hinge(j.bay2L, e * 1.5);
      hinge(j.bay2R, e * 1.5);
      hinge(j.bayRot, e * Math.PI);
      hinge(j.bayBombs, e * Math.PI);
      if (j.bayBombs) j.bayBombs.visible = ac.bombCount > 0 && v.fine;
    }
    // Kuyruk tareti (Tu-14 KDU-81): nişancının hedefine döner, hedef yokken yavaşça geriye bakar
    const tj = j.taret0;
    if (tj) {
      const t = ac.turrets[0];
      _tAim.set(0, 0, -1);
      if (t && t.targetId !== null && fly) {
        _tLoc.copy(t.aim).applyQuaternion(_tInv.copy(v.iq).invert()).normalize();
        if (_tLoc.z < 0.1) _tAim.copy(_tLoc);
      }
      _tGoal.setFromUnitVectors(_tRest, _tAim);
      tj.quaternion.slerp(_tGoal, 1 - Math.exp(-dt * 5));
    }
    // B-29 ve Tu-4'ün uzaktan kumandalı taretleri: kubbe döner, namlular yükselir (kuyruktaki tek eklemde); hedef yokken geriye bakar
    if (j.namlu0 && v.fine) for (let i = 0; i < NAMLU.length; i++) {
      const nj = j[NAMLU[i]];
      const t = ac.turrets[i];
      if (!nj) continue;
      const kj = j[KULE[i]];
      _tAim.set(0, 0, -1);
      if (t && t.targetId !== null && fly) {
        _tLoc.copy(t.aim).applyQuaternion(_tInv.copy(v.iq).invert()).normalize();
        if (kj || _tLoc.z < 0.1) _tAim.copy(_tLoc);
      }
      const k = 1 - Math.exp(-dt * 4);
      if (kj) {
        const yaw = Math.atan2(-_tAim.x, -_tAim.z) - kj.rotation.y;
        kj.rotation.y += Math.atan2(Math.sin(yaw), Math.cos(yaw)) * k;
        const up = Math.asin(clampN(_tAim.y, -1, 1));
        nj.rotation.x += ((i < 2 ? Math.max(0, up) : Math.min(0, up)) - nj.rotation.x) * k;
      } else nj.quaternion.slerp(_tGoal.setFromUnitVectors(_tRest, _tAim), k);
    }
    // F-8'in kanadı: kalkışta ve inişte arka kirişinden 7° yukarı kalkar (gövde yatay kalır), havalanıp hızlanınca iner; takside inik
    if (j.kanat) {
      const raise = (ac.onGround && (!run || run.cleared)) || c.flaps || (fly && ac.speed < 95);
      s.wing = clampN(s.wing + ((raise ? 1 : -1) * dt) / 3, 0, 1);
      hinge(j.kanat, -s.wing * s.wing * (3 - 2 * s.wing) * 0.122);
    }
    if (j.rato) this.rato(v, dt);
    // Bacaklar, kapaklar, destekler ve yuvaların kabuğu; yerde dönen tekerler (gearMotion.ts)
    if (v.model.gearRig && v.root.visible) {
      v.model.gearRig.update(s.gear, v.own, v.fine, v.lod);
      v.model.gearRig.steer(s.steer);
      v.model.gearRig.spin(dt, ac.onGround ? ac.speed : null, s.gear);
    }
    // Far: takside yalnız karanlıkta
    if (v.model.landing) v.model.landing.visible = s.gear > 0.95 && (fly || (run ? !v.cold && this.atmosphere.dim > 0.2 : c.throttle > 0.3));
    const pool = v.model.landingPool;
    if (pool) {
      // Farın yerdeki ışığı piste yatık kalır (kuyruk üstü duran ve burnu kalkan uçakta havaya kalkıyordu)
      pool.visible = !!v.model.landing?.visible && ac.onGround && archU.archNight.value > 0.3;
      if (pool.visible) {
        const dy = 1.9 - lift;
        pool.rotation.x = pitch;
        pool.position.set(0, dy * Math.cos(pitch), dy * Math.sin(pitch));
      }
    }
  }

  private createView(ac: Aircraft): AircraftView {
    // Gerçek boya (takım rengi yok: dost ve düşman etiket renginden); ayrıntı kaliteye göre. Noel Baba'nın kızağı kendi modeliyle
    // (render/santa.ts; yüklenene dek boş, simgesi ve sim tozu görünür)
    const santa = ac.santa ? new SantaRig() : undefined;
    const model: AircraftModel = santa
      ? { root: santa.root, props: [], disc: null, joints: {}, fine: [], near: [], lods: [], emitters: [], guns: [], rig: null, gear: null, gearRig: null, landing: null, landingPool: null, length: 14.5, radius: SANTA_RADIUS, base: [] }
      : buildAircraftModel(ac.spec.model, { detail: this.modelDetail, live: true, moving: true });
    const root = new THREE.Group();
    skipHidden(root);
    root.add(model.root);
    const stores = santa ? [] : buildStoreMeshes(ac.spec.model, ac.spec, ac.stores.slots, this.modelDetail);
    attachStores(model, stores);
    this.scene.add(root);
    const shadow = new THREE.Mesh(this.shadowGeo, this.shadowMat);
    this.scene.add(shadow);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((TRAIL_N + 1) * 3), 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array((TRAIL_N + 1) * 4), 4).setUsage(THREE.DynamicDrawUsage));
    const trail = new THREE.Line(g, this.trailMat);
    trail.frustumCulled = false;
    this.scene.add(trail);
    const label = document.createElement('div');
    label.className = santa ? 'label santa' : `label t${ac.team}`;
    label.textContent = ac.label;
    this.labelLayer.appendChild(label);
    const taxi = ac.brain.ops.mode === 'taxi' ? ac.brain.ops.taxi : null;
    return {
      ac, root, model, stores, shadow, trail, ip: ac.pos.clone(), iq: ac.quat.clone(),
      trailBuf: new Float32Array(TRAIL_N * 3), trailHead: 0, trailCount: 0,
      lastSample: -1, lastMuzzle: -1, gunAt: 0,
      trailColor: santa ? SANTA_TRAIL : this.teamColors[ac.team] ?? this.teamColors[0],
      label, visible: true, fine: true, lod: false, low: ac.onGround ? 1 : 0, road: taxi && !taxi.cleared ? 1 : 0, slab: -1, cold: false, own: ((ac.id * 2654435761) >>> 0) / 4294967296,
      skinReady: santa || !this.modelDetail ? true : requestSkin(ac.spec.model),
      santa, sparkAcc: 0,
      surf: { ail: 0, ele: 0, rud: 0, flap: 0, brake: 0, slat: ac.onGround ? 1 : 0, gear: ac.onGround ? 1 : 0, chk: 0, bay: 0, drop: 99, bombs: ac.bombCount, rato: ac.onGround ? 0 : 2, ratoT: 0, wing: ac.onGround && (!taxi || taxi.cleared) ? 1 : 0, steer: 0 },
    };
  }

  /** Motor ateşleyince egzozdan birkaç soluk duman topağı: pervane rüzgârıyla geriye savrulur, birkaç saniyede dağılır. */
  private startSmoke(v: AircraftView): void {
    for (const e of v.model.emitters) {
      _w.copy(e).multiplyScalar(v.root.scale.x).applyQuaternion(v.iq).add(v.root.position);
      for (let i = 0; i < 4; i++) {
        this.effects.spawn(_w, {
          vel: _v.set(0, 0, -2 - Math.random() * 5).applyQuaternion(v.iq).add(_aaDir.set(Math.random() - 0.5, 0.3 + Math.random() * 0.8, Math.random() - 0.5)),
          size: 0.35 + Math.random() * 0.35, life: 1.5 + Math.random() * 1.6, color: 0xa7abb0, tint: 0.12, grow: 4, drag: 1.2, rise: 0.5, alpha: 0.4, fadeIn: 0.05, fadeOut: 0.2,
        });
      }
    }
  }

  /** Blender modeli yüklenince uçağın modelini yerinde yenile (iz, etiket ve gölge kalır). */
  private remodel(v: AircraftView): void {
    if (v.santa) {
      v.skinReady = true;
      return;
    }
    // Parçalanmış uçak yeni modelle bütünlenmesin
    if (v.broken) {
      v.skinReady = true;
      return;
    }
    v.root.remove(v.model.root);
    v.model.rig?.dispose();
    const model = buildAircraftModel(v.ac.spec.model, { detail: this.modelDetail, live: true, moving: true });
    const stores = buildStoreMeshes(v.ac.spec.model, v.ac.spec, v.ac.stores.slots, this.modelDetail);
    attachStores(model, stores);
    v.root.add(model.root);
    v.model = model;
    v.stores = stores;
    v.fine = true;
    v.lod = false;
    v.skinReady = true;
    // Süsler eski modelle gitti: yenisine yeniden takılır
    v.fest = null;
    v.festKey = undefined;
    this.dress(v);
  }

  /** Çok oyunculu: öbür insan tarafların takılı görünümleri (null: tek oyunculu, yalnız yerel taraf giyinir). */
  setTeamLooks(looks: ReadonlyMap<number, Readonly<Record<string, string>>> | null): void {
    this.teamLooks = looks;
    this.teamLooksVer++;
  }

  /** Tarafın bu uçak türündeki görünümü: yerel taraf Özelleştirme'deki seçimi, çok oyunculuda öbür insanlar kendi seçimleri. */
  private skinOf(team: number, spec: AircraftSpec): SkinDef | null {
    if (team === this.playerTeam) return equippedSkin(spec);
    const id = this.teamLooks?.get(team)?.[spec.id];
    return id ? skinsFor(spec).find((k) => k.id === id) ?? null : null;
  }

  /**
   * Yılbaşı görünümü (erken erişim): oyuncunun uçağında Özelleştirme'de seçilen görünüm, ayar açıksa (skins.ts, festive.ts).
   * Seçim ya da ayar değişince takılır ya da çıkarılır; parçalanan uçakta yok. Süslerin küçük parçaları uçak ekranda
   * küçülünce gizlenir (model.fine); gece parıltısı (lambalar) uzaktan da görünür.
   */
  private dress(v: AircraftView): void {
    const skin = LOOKS && settings.graphics.festive && !v.broken ? this.skinOf(v.ac.team, v.ac.spec) : null;
    const key = skin ? skin.id : '';
    if (key === (v.festKey ?? '')) return;
    if (v.fest) {
      const gone = new Set<THREE.Object3D>(v.fest.fine);
      v.model.fine = v.model.fine.filter((o) => !gone.has(o));
      removeFestive(v.model, v.fest);
      v.fest = null;
    }
    v.festKey = key;
    if (!skin) return;
    const f = applyFestive(v.model, v.ac.spec.model, skin, false, this.modelDetail);
    for (const o of f.fine) {
      o.visible = v.fine;
      v.model.fine.push(o);
    }
    v.fest = f;
  }

  private removeView(v: AircraftView): void {
    this.scene.remove(v.root, v.shadow, v.trail);
    v.model.rig?.dispose();
    v.santa?.dispose();
    v.trail.geometry.dispose();
    v.label.remove();
  }

  /** spread: yeni türlerin modeli arka planda kurulur (yükleme ekranında ve video kaydında hepsi aynı karede, burada). */
  private syncAircraft(w: World, simDt: number, vis: number, ms: number, spread: boolean): void {
    const alive = new Set<number>();
    const dlPos = this.dropLines.geometry.attributes.position.array as Float32Array;
    const dlCol = this.dropLines.geometry.attributes.color.array as Float32Array;
    let dl = 0;
    const m = settings.map;
    // Ekran yarıçapı (CSS piksel) = metre × pxPerM / uzaklık
    const pxPerM = this.rig.viewH / (2 * Math.tan((this.camera.fov * Math.PI) / 360));
    const finePx = this.rig.director ? FINE_PX / 2 : FINE_PX;
    // Ultra'da seyrek kopyaya daha uzakta geçilir
    const lodPx = LOD_PX / quality().lod;
    propU.discSpin.value += simDt * 1.7;
    // Yılbaşı görünümleri: seçim, ayar ya da ayrıntı değişince bütün uçaklar yeniden giydirilir
    const festKey = LOOKS ? `${skinVersion()}|${settings.graphics.festive ? 1 : 0}|${this.playerTeam}|${this.teamLooksVer}` : '';
    if (festKey !== this.festKey) {
      this.festKey = festKey;
      for (const v of this.views.values()) this.dress(v);
    }
    parkedLooks.stamp = festKey;

    this.contrails.begin();
    this.vapor.begin();
    this.burnerGlow.begin();
    skinBurn.skAb.value[0].w = skinBurn.skAb.value[1].w = 0;
    let burnPx = 20;
    // Yeni türün modeli arka planda kurulur, uçak hazır olunca çizilir (modelLoad.ts). İşçisiz cihazda burada kurulur (telefonda tür
    // başına 0,1–0,8 sn): aynı karede gelen öbür yeni türlerin görünümü sonraki karelere kalır (2026-12-13; büyük akında üç yeni tür
    // aynı karede ~0,9 sn donduruyordu)
    let built = false;
    for (const ac of w.aircraft) {
      let v = this.views.get(ac.id);
      if (!v) {
        if (!ac.santa && !modelReady(ac.spec.model, this.modelDetail)) continue;
        const cold = !modelBuilt(ac.spec.model, this.modelDetail);
        if (cold && built && spread) continue;
        built ||= cold;
        v = this.createView(ac);
        this.views.set(ac.id, v);
        if (LOOKS) this.dress(v);
      }
      alive.add(ac.id);
      if (!v.skinReady && requestSkin(ac.spec.model)) this.remodel(v);
      v.visible = this.isVisible(ac);
      // Uzak görünümde simge modelin yerini alır (üst üste binmesin)
      // Karar uçağın kameraya kendi uzaklığından (yüksekteki uçak yerdeki hedef noktadan yakın)
      const need = this.rig.sizeNeedAt(this.camera.position.distanceTo(ac.pos));
      const iconified = need > 14 && settings.map.icons && ac.status === 'flying' && !ac.onGround;
      v.root.visible = v.visible && !iconified;
      const ground = groundLevel(ac.pos.x, ac.pos.z);
      const wheels = ac.pos.y - ground - gearHeight(ac.spec);
      // Yerdeyken gerçek ölçek (pistte devasa görünmesin); kameraya yakın yüksek uçak gereğinden büyümesin. Kalkış ve inişte ölçek
      // yükseklikle değişir: tekerler kesildiği karede uçak uzaktan bakınca bir anda birkaç kat büyüyordu
      const low = ac.onGround ? 1 : ac.brain.ops.mode === 'none' ? 0 : 1 - smoothstep(8, 190, wheels);
      v.low = ac.onGround && v.low > 0.98 ? 1 : v.low + (low - v.low) * (1 - Math.exp(-simDt * 1.6));
      const run = ac.brain.ops.mode === 'taxi' ? ac.brain.ops.taxi : null;
      v.road += ((run && !run.cleared ? 1 : 0) - v.road) * (1 - Math.exp(-simDt * 0.9));
      const airScale = Math.min(ms, Math.max(1, Math.min(6, need)));
      const landScale = Math.min(ms, 2);
      const scale = airScale + (landScale + (1 - landScale) * v.road - airScale) * v.low;
      this.viewPos(ac);
      const live = ac.prevValid && ac.status === 'flying';
      if (live) v.iq.slerpQuaternions(ac.prevQuat, ac.quat, this.alpha);
      else v.iq.copy(ac.quat);
      // Kalkış ve inişte gövdenin burnu uçuş yolunun üstünde (ops.ts stepTilt); pistte hızla burun hafifçe salınır
      let tilt = live ? ac.prevTiltDeg + (ac.tiltDeg - ac.prevTiltDeg) * this.alpha : ac.tiltDeg;
      if (ac.onGround && ac.speed > 3) {
        const t = w.time + v.own * 60;
        tilt += (Math.sin(t * 5.3) * 0.11 + Math.sin(t * 8.7 + 1.3) * 0.06) * Math.min(1, ac.speed / 35) * (1 - Math.min(1, ac.brain.ops.rot * 2));
      }
      if (tilt !== 0) v.iq.multiply(_q.setFromAxisAngle(_side, (-tilt * Math.PI) / 180));
      let pitchNow = 0;
      let wheelLift = gearHeight(ac.spec);
      v.root.position.copy(v.ip);
      // Yere yakın uçak: tekerlekler pist betonunun üstünde (pist araziden 1,2 m yüksek çizilir) ve büyütülmüş model
      // de tekerleği üstünde kalsın (büyütme gövde ekseninden); 25 m'nin üstünde etkisi söner. Sim gövde eksenini her burun
      // açısında gearHeight yukarıda tutar (kuyruk tekerleklide düz ve kuyruk üstü duruşun ortası: duran uçak 5–25 cm havada,
      // kuyruğu kalkmış uçak o kadar gömülüydü); çizimde yükseklik modelin kendi tekerleklerinden, o anki burun açısıyla
      if (ac.status === 'flying') {
        const gh = gearHeight(ac.spec);
        const agl = v.ip.y - groundLevel(v.ip.x, v.ip.z) - gh;
        const near = 1 - Math.min(1, Math.max(0, (agl - 4) / 21));
        if (near > 0) {
          const q = v.iq;
          const pitch = Math.asin(Math.max(-1, Math.min(1, 2 * (q.y * q.z - q.w * q.x))));
          const fit = groundLift(ac.spec.model, pitch, this.modelDetail) ?? gh;
          pitchNow = pitch;
          wheelLift = fit;
          const at = ac.onGround ? w.airbaseById(ac.brain.ops.baseId)?.toRunway(v.ip.x, v.ip.z) : undefined;
          const top = at ? slabTop(at.u, at.v) : RUNWAY_TOP;
          v.slab = v.slab < 0 ? top : v.slab + (top - v.slab) * Math.min(1, simDt * Math.max(3, ac.speed) * 0.5);
          v.root.position.y += (v.slab + scale * fit - gh) * near;
        }
      }
      v.root.quaternion.copy(v.iq);
      v.root.scale.setScalar(scale);
      // Park yerinde motorunu çalıştıran uçak: pervane önce marşla ağır ağır döner, motor ateşleyince egzozundan soluk duman
      const cold = !!run && w.time < run.startAt - ENGINE_CATCH;
      if (v.cold && !cold && m.effects && v.root.visible && ac.spec.engine.kind !== 'jet') this.startSmoke(v);
      v.cold = cold;
      const running = ac.status === 'flying' && ac.totalFuel > 0 && !cold;
      const spin = running ? 45 + ac.controls.throttle * 30 : 6;
      for (const p of v.model.props) p.rotation.z += simDt * spin;
      // Hızlı dönen pervane: palalar yerine bulanık disk (60 kare/sn'de palalar zaten kareden kareye atlar)
      const blur = spin > 20;
      for (const p of v.model.props) p.visible = !blur;
      if (v.model.disc) v.model.disc.visible = blur;
      // Ekranda küçük kalan uçakta küçük ayrıntılar çizilmez (gövde, pervane diski ve askılar kalır)
      const px = (v.model.radius * scale * pxPerM) / Math.max(1, this.camera.position.distanceTo(v.ip));
      if (this.rich && px > RICH_PX && v.root.visible && v.skinReady) wantRich(ac.spec.model, v.fest?.paint?.name);
      const fine = v.fine ? px > finePx : px > finePx * 1.25;
      if (fine !== v.fine) {
        v.fine = fine;
        for (const o of v.model.fine) o.visible = fine;
      }
      const lod = v.lod ? px < lodPx * 1.15 : px < lodPx;
      if (lod !== v.lod) {
        v.lod = lod;
        for (const l of v.model.lods) l.mesh.geometry = lod ? l.lod : l.full;
        for (const o of v.model.near) o.visible = !lod;
      }
      // Yoğuşma izi: her motorun arkasından (irtifaya göre; motor çalışmıyorsa yok)
      if (m.effects && v.visible) {
        const k = running ? contrailAmount(ac.pos.y) : 0;
        v.model.emitters.forEach((e, i) => {
          _w.copy(e).applyQuaternion(v.iq).add(v.ip);
          this.contrails.feed(`${ac.id}:${i}`, _w, k, w.time);
        });
      }
      // Askılardaki mühimmat: kalan adet kadar
      ac.stores.slots.forEach((sl, i) => {
        const sm = v.stores[i];
        // (roket gondolu boşalınca da yerinde kalır)
        if (sm) sm.count = sl.store.rounds ? sl.n0 / sl.store.rounds : sl.n;
      });

      if (v.santa) this.syncSanta(v, w, simDt, scale, Math.max(vis, ms));

      const g = ground;
      // Takım tırmanış belli olunca toplanır (uçağa göre 5–17 m, bombardımanda 12–30 m; toplanmaya başlayan geri inmez)
      const gearUpAt = ac.spec.role === 'bomber' ? 12 + v.own * 18 : 5 + v.own * 12;
      const gearDown = ac.onGround || (ac.status === 'flying'
        && ((ac.brain.ops.mode === 'climbout' && v.surf.gear >= 1 && wheels < gearUpAt) || (ac.controls.flaps && ac.brain.ops.mode !== 'climbout' && ac.pos.y - g < 350)));
      if (v.model.gear) v.model.gear.visible = gearDown;
      this.animateParts(v, simDt, gearDown, pitchNow, wheelLift);
      // Art yakıcının lülesi ve alevi
      if (v.model.rig) {
        const e = ac.engine;
        _noz.open = e.nozzle ?? 0;
        _noz.flame = ac.status === 'flying' ? e.flame ?? 0 : 0;
        _noz.spool = e.spool;
        _noz.mach = ac.speed / soundSpeed(ac.pos.y);
        _noz.sigma = sigma(ac.pos.y);
        _noz.time = w.time;
        _noz.night = this.atmosphere.dim;
        _noz.veil = _noz.flame > 0 ? this.clouds.veil(v.ip) : 1;
        v.model.rig.group.visible = !v.broken?.has('tail');
        v.model.rig.update(_noz, px * this.renderer.getPixelRatio(), FLAME_STEPS[settings.graphics.quality], this.glowOn);
        // Alacakaranlıkta ve gece alevin ışığı piste vurur
        if (_noz.night > 0.05 && v.root.visible && !v.broken && ac.pos.y - g < 40 && m.effects) this.burnerGlow.add(v.model.rig, v.root, g + RUNWAY_TOP, _noz.night);
        if (v.model.rig.light.rose && v.model.rig.light.k > 0.02 && _noz.night > 0.05 && px > burnPx && v.root.visible) {
          burnPx = px;
          v.model.rig.lightTail(skinBurn.skAb.value, v.root, _noz.night);
          skinBurn.skAbFade.value = 0.13 / v.root.scale.x ** 2;
        }
      }
      if (m.effects && px > 5 && ac.spec.engine.kind === 'jet' && !v.broken && ac.status !== 'dead') {
        const { k, g: grow } = vaporAmount(ac.speed / soundSpeed(ac.pos.y), ac.pos.y, v.ip.x, v.ip.z);
        if (k > 0.01) this.vapor.add(v.ip, v.iq, ac.spec.span * 0.5 * ms, k, grow, ac.id, w.time, this.atmosphere, Math.max(6, Math.min(VAPOR_STEPS[settings.graphics.quality], px * 0.3)), this.clouds.veil(v.ip));
      }
      v.shadow.visible = m.shadows && v.visible && !ac.onGround;
      v.shadow.position.set(v.ip.x, g + 1, v.ip.z);
      v.shadow.scale.setScalar(scale * (ac.santa ? 6 : ac.spec.span) * 0.4);

      v.trail.visible = m.trails && v.visible && !ac.onGround;
      if (v.trail.visible) this.updateTrail(v, w.time);

      if (m.effects && v.visible && simDt > 0 && !v.santa) {
        const d = ac.damage;
        const burning = ac.status === 'falling' || d.fire > 0;
        const damaged = Math.max(...d.engines) > 0.3 || ac.hp < ac.hpMax * 0.5 || d.heat > 0.6;
        const leak = d.fuelLeak > 0.4;
        // Her karede: iz mesafeyle atılır (effects.ts trail), alev titrer
        if (burning || damaged || leak) this.damageSmoke(v, scale, Math.max(ms, Math.min(vis, 8) * 0.6), burning, leak);
        if (w.time - v.lastMuzzle > 0.07) {
          const ports = v.model.guns;
          if (ac.firing && ports.length) {
            // Namlu ağızları bilinen uçak: her seferinde namluların yarısı, iki yan sırayla
            const bore = ac.guns[0].caliber === 'cannon' ? 20 : 12.7;
            for (let i = Math.max(1, ports.length >> 1); i > 0; i--) {
              const gp = ports[v.gunAt++ % ports.length];
              _v.copy(gp.p).multiplyScalar(scale).applyQuaternion(v.iq).add(v.ip);
              _aaDir.copy(gp.d).applyQuaternion(v.iq);
              this.effects.airGun(_v, _aaDir, bore, Math.max(scale, Math.min(vis, 3)), v);
            }
            v.lastMuzzle = w.time;
          } else if (ac.firing) {
            // Çizilen uçağın (ara konum ve yön) burnunda: simülasyon konumu bir adım önde olabilir, alev burnun önünde kalıyordu
            _v.set(0, 0, 1).applyQuaternion(v.iq).multiplyScalar((ac.guns[0]?.muzzle ?? 5) * scale).add(v.ip);
            this.effects.muzzle(_v, vis);
            v.lastMuzzle = w.time;
          }
          for (const t of ac.turrets) {
            if (!t.firing) continue;
            turretWorldPos(ac, t, _v);
            _v.addScaledVector(t.aim, 2 * scale);
            this.effects.muzzle(_v, vis * 0.7);
            v.lastMuzzle = w.time;
          }
        }
      }

      if (m.dropLines && dl < MAX_AC && ac.status === 'flying' && !ac.onGround && v.visible) {
        const o = dl * 6;
        dlPos[o] = dlPos[o + 3] = v.ip.x;
        dlPos[o + 1] = v.ip.y;
        dlPos[o + 4] = g + 1;
        dlPos[o + 2] = dlPos[o + 5] = v.ip.z;
        const c = v.trailColor;
        const sel = ac.id === this.selectedAircraftId;
        const oc = dl * 8;
        dlCol[oc] = dlCol[oc + 4] = c.r;
        dlCol[oc + 1] = dlCol[oc + 5] = c.g;
        dlCol[oc + 2] = dlCol[oc + 6] = c.b;
        dlCol[oc + 3] = sel ? 0.9 : 0.4;
        dlCol[oc + 7] = sel ? 0.5 : 0.1;
        dl++;
      }
    }
    for (const [id, v] of this.views) {
      if (!alive.has(id)) {
        this.removeView(v);
        this.views.delete(id);
      }
    }
    this.vapor.end();
    this.burnerGlow.end();
    this.contrails.mesh.visible = m.effects;
    if (m.effects) this.contrails.end(this.camera, w.time);
    const dg = this.dropLines.geometry;
    dg.setDrawRange(0, dl * 2);
    dg.attributes.position.needsUpdate = true;
    dg.attributes.color.needsUpdate = true;

    // Seçim halkası
    const sel = this.selectedAircraftId !== null ? w.aircraftById(this.selectedAircraftId) : undefined;
    const ss = this.selectedStructureId !== null ? w.structureById(this.selectedStructureId) : undefined;
    this.selRing.visible = !!sel;
    if (sel) {
      const sp = this.viewPos(sel);
      this.selRing.position.set(sp.x, groundLevel(sp.x, sp.z) + 2, sp.z);
      this.selRing.scale.setScalar(Math.max(ms * (sel.santa ? 9 : sel.spec.span) * 0.9, 26 / this.rig.pixelsPerMeter));
    }
    this.structRing.visible = !!ss && !sel;
    if (ss) {
      this.structRing.position.set(ss.pos.x, ss.pos.y + 3, ss.pos.z);
      const pulse = 1 + Math.sin(performance.now() / 300) * 0.03;
      this.structRing.scale.setScalar(Math.max(ss.kind === 'airbase' ? 1500 : ss.def.radius * 1.6 + 40, 22 / this.rig.pixelsPerMeter) * pulse);
    }
  }

  /** Uzak görünüm: her uçak için ekran boyutu sabit, takım renginde yön oku. */
  private syncIcons(w: World): void {
    const on = settings.map.icons;
    this.icons.visible = on;
    if (!on) return;
    let n = 0;
    for (const ac of w.aircraft) {
      if (ac.status !== 'flying' || ac.onGround || n >= MAX_AC) continue;
      if (!this.isVisible(ac)) continue;
      // Yalnız kendi uzaklığında model birkaç piksele inen uçak simge olur (modelin yerine; aynı eşik)
      const need = this.rig.sizeNeedAt(this.camera.position.distanceTo(ac.pos));
      if (need <= 14) continue;
      const size = (9 * 11 * need) / 16;
      const h = Math.atan2(ac.fwd.x, ac.fwd.z);
      _q.setFromAxisAngle(_up, h);
      const sel = ac.id === this.selectedAircraftId;
      _s.setScalar(size * (sel ? 1.35 : 1) * (ac.spec.span > 20 ? 1.25 : 1));
      _m.compose(this.viewPos(ac), _q, _s);
      this.icons.setMatrixAt(n, _m);
      this.icons.setColorAt(n, sel ? _white : ac.santa ? _santaGold : this.iconColors[ac.team] ?? _white);
      n++;
    }
    this.icons.count = n;
    this.icons.instanceMatrix.needsUpdate = true;
    if (this.icons.instanceColor) this.icons.instanceColor.needsUpdate = true;
  }

  private updateTrail(v: AircraftView, time: number): void {
    const ac = v.ac;
    if (time - v.lastSample >= TRAIL_DT || time < v.lastSample) {
      v.lastSample = time;
      const i = v.trailHead * 3;
      v.trailBuf[i] = ac.pos.x;
      v.trailBuf[i + 1] = ac.pos.y;
      v.trailBuf[i + 2] = ac.pos.z;
      v.trailHead = (v.trailHead + 1) % TRAIL_N;
      v.trailCount = Math.min(v.trailCount + 1, TRAIL_N);
    }
    const geo = v.trail.geometry;
    const pos = geo.attributes.position.array as Float32Array;
    const col = geo.attributes.color.array as Float32Array;
    const n = v.trailCount;
    const start = (v.trailHead - n + TRAIL_N) % TRAIL_N;
    const c = v.trailColor;
    const maxA = ac.id === this.selectedAircraftId ? 0.95 : 0.7;
    for (let k = 0; k <= n; k++) {
      if (k < n) {
        const src = ((start + k) % TRAIL_N) * 3;
        pos[k * 3] = v.trailBuf[src];
        pos[k * 3 + 1] = v.trailBuf[src + 1];
        pos[k * 3 + 2] = v.trailBuf[src + 2];
      } else {
        pos[k * 3] = v.ip.x;
        pos[k * 3 + 1] = v.ip.y;
        pos[k * 3 + 2] = v.ip.z;
      }
      const a = Math.pow(k / Math.max(n, 1), 1.4) * maxA;
      col[k * 4] = c.r;
      col[k * 4 + 1] = c.g;
      col[k * 4 + 2] = c.b;
      col[k * 4 + 3] = a;
    }
    geo.setDrawRange(0, n + 1);
    geo.attributes.position.needsUpdate = true;
    geo.attributes.color.needsUpdate = true;
  }

  private updateLabels(ms: number): void {
    const w = this.world!;
    const show = settings.map.labels && this.rig.distance < 90000;
    const iconLift = this.rig.iconMode ? 12 / this.rig.pixelsPerMeter : 0;
    const r = this.domRect;
    const intel = w.teams[this.playerTeam].intel;
    for (const v of this.views.values()) {
      const ac = v.ac;
      // Uzak görünümde kol başına tek etiket (lider), yakında her uçak
      const fl = ac.flight;
      const grouped = this.rig.groupLabels && !!fl && ac.status === 'flying' && ac.id !== this.selectedAircraftId;
      const leader = grouped ? fl!.leader() : null;
      if (!show || !v.visible || ac.status === 'dead' || (grouped && leader !== ac)) {
        v.label.style.display = 'none';
        continue;
      }
      _v.copy(v.ip);
      _v.y += Math.max((ac.santa ? 7 : ac.spec.span) * 0.45 * (ms + (Math.min(ms, 2) - ms) * v.low), iconLift);
      _v.project(this.camera);
      if (_v.z > 1 || Math.abs(_v.x) > 1.2 || Math.abs(_v.y) > 1.2) {
        v.label.style.display = 'none';
        continue;
      }
      v.label.style.display = '';
      const txt = grouped ? `${fl!.name} · ${fl!.formed.length}× ${ac.spec.abbr}` : ac.label;
      if (v.label.textContent !== txt) v.label.textContent = txt;
      v.label.style.transform = `translate(${(((_v.x + 1) / 2) * r.width).toFixed(1)}px, ${(((1 - _v.y) / 2) * r.height).toFixed(1)}px) translate(-50%, -100%)`;
      v.label.classList.toggle('sel', ac.id === this.selectedAircraftId);
      v.label.classList.toggle('down', ac.status === 'falling');
      const c = ac.team !== this.playerTeam ? intel.contacts.get(ac.id) : undefined;
      v.label.classList.toggle('radar', !!c && settings.map.contacts && w.time - c.lastRadar < 8);
    }
    // Süslerin sönük işaretleri (decor.ts)
    this.decor.updateLabels(this.camera, r, settings.map.labels, this.rig.distance);
    // Yakında ad, uzakta yalnız yapı simgesi
    const named = this.rig.distance < 45000;
    // Yapı etiketleri ayarı kapalıysa ya da harita uzaktan (bütün harita) görülüyorsa hiç çizilmez (seçili yapı hariç)
    const showStruct = settings.map.buildingLabels && this.rig.distance < 90000;
    for (const [id, lbl] of this.structLabels) {
      if (!showStruct && id !== this.selectedStructureId) {
        if (lbl.style.display !== 'none') lbl.style.display = 'none';
        continue;
      }
      const s = w.structureById(id);
      // Şehir binaları kalabalık: yalnız yakında ya da seçiliyken etiketli
      if (!s || (s.def.category === 'city' && this.rig.distance > 7000 && id !== this.selectedStructureId)) {
        lbl.style.display = 'none';
        continue;
      }
      lbl.classList.toggle('icon', !named);
      _v.copy(s.pos);
      _v.y += 40;
      _v.project(this.camera);
      if (_v.z > 1 || Math.abs(_v.x) > 1.1 || Math.abs(_v.y) > 1.1) {
        lbl.style.display = 'none';
        continue;
      }
      lbl.style.display = '';
      const x = ((_v.x + 1) / 2) * r.width;
      const y = ((1 - _v.y) / 2) * r.height;
      lbl.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) translate(-50%, -50%)`;
      const pct = s.build < 1 ? L(` · inşaat %${Math.round(s.build * 100)}`, ` · building ${Math.round(s.build * 100)}%`) : s.destroyed ? L(' · yıkık', ' · destroyed') : '';
      const txt = named ? `${STRUCT_GLYPH[s.kind]} ${s.name}${pct}` : STRUCT_GLYPH[s.kind];
      const sel = id === this.selectedStructureId;
      if (lbl.textContent !== txt || lbl.classList.contains('sel') !== sel) {
        lbl.textContent = txt;
        lbl.classList.toggle('sel', sel);
        // Boyut yalnız yazı değişince ölçülür (her karede ölçmek düzeni yeniden hesaplatır)
        this.labelSize.set(id, [lbl.offsetWidth, lbl.offsetHeight]);
      }
      if (s.kind === 'airbase' || s.kind === 'factory') {
        const [lw, lh] = this.labelSize.get(id) ?? [0, 0];
        (s.kind === 'airbase' ? _bases : _facs).push({ lbl, x, y, w: lw, h: lh });
      }
    }
    // Fabrika üssün yanında: uzaktan iki etiket üst üste biner, fabrikanınki görünmez (oyuncu bildirimi #51, telefonda). Çakışan
    // fabrika etiketi üssünkünün altına iner.
    for (const f of _facs) {
      for (const b of _bases) {
        if (Math.abs(f.x - b.x) * 2 < f.w + b.w && Math.abs(f.y - b.y) < (f.h + b.h) / 2) {
          f.y = b.y + (f.h + b.h) / 2 + 1;
          f.lbl.style.transform = `translate(${f.x.toFixed(1)}px, ${f.y.toFixed(1)}px) translate(-50%, -50%)`;
        }
      }
    }
    _bases.length = 0;
    _facs.length = 0;
  }

  // --- Katmanlar -----------------------------------------------------------------

  private setLine(line: THREE.Line, pts: THREE.Vector3[]): void {
    const g = line.geometry;
    const arr = g.attributes.position.array as Float32Array;
    const n = Math.min(pts.length, 64);
    for (let i = 0; i < n; i++) {
      arr[i * 3] = pts[i].x;
      arr[i * 3 + 1] = pts[i].y;
      arr[i * 3 + 2] = pts[i].z;
    }
    g.setDrawRange(0, n);
    g.attributes.position.needsUpdate = true;
    g.computeBoundingSphere();
    line.computeLineDistances();
    const mat = line.material as THREE.LineDashedMaterial;
    const px = 1 / this.rig.pixelsPerMeter;
    mat.dashSize = 9 * px;
    mat.gapSize = 7 * px;
    line.visible = n >= 2;
  }

  private syncOverlays(w: World): void {
    // Seçili kolun rotası
    this.routeLine.visible = false;
    this.missionCircle.visible = false;
    const fl = this.routeFlightId !== null ? w.flightById(this.routeFlightId) : undefined;
    if (fl && settings.map.routes) {
      // Görevin bütün güzergâhı: kalkış üssü → rota → hedef → dönüş üssü (2026-11-25: eskiden yalnız uçaktan hedefe; gidip gelirken
      // ve devriyedeyken yolun tamamı görünsün)
      const pts: THREE.Vector3[] = [];
      const alt = (x: number, z: number) => (fl.plan.lowLevel ? groundLevel(x, z) + fl.plan.agl : Math.max(fl.plan.altitude, groundLevel(x, z) + 50));
      const home = w.airbaseById(fl.baseId);
      if (home) pts.push(home.s.pos.clone().setY(home.s.pos.y + 50));
      for (const p of fl.route) pts.push(new THREE.Vector3(p.x, alt(p.x, p.z), p.z));
      const tp = w.missionTargetPos(fl);
      if (tp) pts.push(new THREE.Vector3(tp.x, fl.plan.type === 'cap' || fl.plan.type === 'sweep' ? alt(tp.x, tp.z) : Math.max(tp.y, groundLevel(tp.x, tp.z)) + 20, tp.z));
      const back = w.airbaseById(fl.returnBaseId);
      if (back && fl.plan.type !== 'ferry') pts.push(back.s.pos.clone().setY(back.s.pos.y + 50));
      if (pts.length < 2) {
        const lead = fl.leader();
        if (lead) pts.unshift(lead.pos.clone());
      }
      this.setLine(this.routeLine, pts);
      if ((fl.plan.type === 'cap' || fl.plan.type === 'sweep') && fl.plan.targetPos) {
        this.missionCircle.visible = true;
        this.missionCircle.position.set(fl.plan.targetPos.x, groundLevel(fl.plan.targetPos.x, fl.plan.targetPos.z) + 30, fl.plan.targetPos.z);
        this.missionCircle.scale.setScalar(fl.plan.patrolRadius);
      }
    }
    // Planlayıcı önizlemesi
    if (this.plannerRoute && this.plannerRoute.length >= 2) this.setLine(this.plannerLine, this.plannerRoute);
    else this.plannerLine.visible = false;
    const pa = this.plannerArea;
    this.plannerCircle.visible = !!pa;
    if (pa) {
      this.plannerCircle.position.set(pa.x, groundLevel(pa.x, pa.z) + 30, pa.z);
      this.plannerCircle.scale.setScalar(pa.r);
    }

    const sel = settings.map.lockCone && this.selectedAircraftId !== null ? w.aircraftById(this.selectedAircraftId) : undefined;
    this.lockCone.update(w, sel?.team === this.playerTeam ? sel : null, this.spotOf, this.camera, (2 * Math.tan((this.camera.fov * Math.PI) / 360)) / this.renderer.domElement.clientHeight, performance.now() / 1000);

    this.syncGhost();
    this.syncCoverage(w);
    this.syncAARings(w);
  }

  /** Yoldaki itfaiye araçları: her ekibin aracı yol üstünde, gidiş yönüne dönük. */
  private syncFire(w: World): void {
    const seen = new Set<string>();
    for (const s of w.structures) {
      if (!s.fire) continue;
      for (const c of s.fire.crews) {
        if (c.wait > 0) continue;
        const key = `${s.id}:${c.id}`;
        seen.add(key);
        let m = this.fireViews.get(key);
        if (!m) {
          m = fireVehicle(c.big);
          this.fireViews.set(key, m);
          this.scene.add(m);
        }
        // Yolun sağından gider (karşıdan gelenle üst üste binmez)
        const ox = c.x - Math.cos(c.heading) * 1.75;
        const oz = c.z + Math.sin(c.heading) * 1.75;
        m.position.set(ox, groundLevel(ox, oz) + 0.45, oz);
        m.rotation.y = c.heading;
      }
    }
    for (const [k, m] of this.fireViews) {
      if (seen.has(k)) continue;
      this.scene.remove(m);
      this.fireViews.delete(k);
    }
  }

  private syncGhost(): void {
    this.roadGhostView.set(this.roadGhost);
    this.roadMarks.set(this.world, this.roadMarkTeam, this.rig.distance, performance.now() / 1000);
    this.buildGrid.set(this.gridFrame);
    const g = this.ghost;
    // Yerleşim işareti: yalnız taban (hangi tasarımın geleceği görünmez; kurulunca belli olur)
    const def = g ? STRUCTURE_DEFS[g.kind] : null;
    this.footprint.set(g && def ? { x: g.x, z: g.z, heading: g.kind === 'aa' ? 0 : g.heading, halfW: def.halfW, halfL: def.halfL, ok: g.ok, axis: g.kind === 'airbase' } : null);
    // İtfaiyenin kapsama alanı, dükkânın müşteri alanı: yerleştirirken ve kendi yapın seçiliyken
    const reach = (kind: StructureKind, fire?: number): number => SHOPS[kind]?.range ?? (kind === 'firestation' ? fire ?? FIRE_RADIUS[1] : 0);
    const sel = g ? null : this.world?.structures.find((x) => x.id === this.selectedStructureId && x.team === this.playerTeam && !x.destroyed);
    const at = g ? { x: g.x, z: g.z, r: reach(g.kind) } : sel ? { x: sel.pos.x, z: sel.pos.z, r: reach(sel.kind, sel.fire?.radius) } : null;
    this.fireRing.set(at && at.r > 0 ? at : null);
    if (!g) {
      this.ghostGroup.visible = false;
      return;
    }
    // Hava üssü: yaklaşma koridoru çizgileri
    this.ghostGroup.visible = g.kind === 'airbase';
    if (g.kind === 'airbase' && !this.ghostGroup.getObjectByName('corridor')) {
      const lineGeo = new THREE.BufferGeometry();
      lineGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6 * 3), 3));
      const corridor = new THREE.LineSegments(lineGeo, this.corridorMat);
      corridor.name = 'corridor';
      corridor.frustumCulled = false;
      this.ghostGroup.add(corridor);
    }
    const y = groundLevel(g.x, g.z);
    this.ghostGroup.position.set(g.x, y, g.z);
    // Uçaksavar yuvaları dünya ekseninde (StructureView gibi döndürülmez)
    this.ghostGroup.rotation.y = g.kind === 'aa' ? 0 : Math.PI - g.heading;
    const corridor = this.ghostGroup.getObjectByName('corridor') as THREE.LineSegments | undefined;
    if (corridor) {
      // Her iki yöndeki yaklaşma koridoru (yerel koordinatta, pist ekseni +Z). Tepeye çarpan koridor kırmızı.
      const arr = corridor.geometry.attributes.position.array as Float32Array;
      let i = 0;
      let clear = 0;
      for (const sign of [1, -1] as const) {
        if (corridorMargin(g.x, g.z, y, g.heading, sign, Math.tan((5.5 * Math.PI) / 180), 4200) >= 0) clear++;
        const zEnd = -sign * (RUNWAY_HALF + 5500);
        const zStart = -sign * RUNWAY_HALF;
        const h = 5500 * Math.tan((4 * Math.PI) / 180);
        arr.set([0, 10, zStart, 0, 10 + h, zEnd], i);
        i += 6;
      }
      arr.set([0, 0, 0, 0, 0, 0], i);
      corridor.geometry.attributes.position.needsUpdate = true;
      this.corridorMat.color.setHex(clear > 0 ? 0x4a4857 : PALETTE.bad);
    }
  }

  private syncCoverage(w: World): void {
    if (!settings.map.radarCoverage) {
      if (this.coverage) this.coverage.visible = false;
      return;
    }
    // Tüm bilinen radarlar (düşmanınki de): alçak uçuş rotasını planlamak için kör bölgeler görülsün
    const radars = w.structures.filter((s) => s.radar && s.active);
    // Arama radarı olan araçlar (Gepard, XM246): bataryadan gördükleri
    const eyes = w.structures.filter((s) => s.aa?.search && s.active);
    const key = radars.map((s) => `${s.id}:${s.radar!.level}`).concat(eyes.map((s) => `${s.id}:${s.aa!.search!.range}`)).join(',') + `|${settings.radarAgl}|${terrainEdits.version}`;
    if (key !== this.coverageKey) {
      this.coverageKey = key;
      if (this.coverage) {
        this.scene.remove(this.coverage);
        this.coverage.geometry.dispose();
      }
      const N = 96;
      const cells: { x: number; z: number; y: number; p: number; size: number; team: number }[] = [];
      for (const s of radars) {
        const r = s.radar!;
        const R = r.range * 1.1;
        const size = (2 * R) / N;
        for (let j = 0; j < N; j++) {
          for (let i = 0; i < N; i++) {
            const x = s.pos.x - R + (i + 0.5) * size;
            const z = s.pos.z - R + (j + 0.5) * size;
            if ((x - s.pos.x) ** 2 + (z - s.pos.z) ** 2 > R * R) continue;
            const gy = groundLevel(x, z);
            const p = detectProbabilityAt(s, r, x, gy + settings.radarAgl, z, 7);
            if (p > 0.05) cells.push({ x, z, y: gy, p, size, team: s.team });
          }
        }
      }
      for (const s of eyes) {
        const r = s.aa!.search!;
        const size = (2 * r.range) / N;
        for (let j = 0; j < N; j++) {
          for (let i = 0; i < N; i++) {
            const x = s.pos.x - r.range + (i + 0.5) * size;
            const z = s.pos.z - r.range + (j + 0.5) * size;
            const gy = groundLevel(x, z);
            if (AASite.searchSees(s, r, x, gy + settings.radarAgl, z)) cells.push({ x, z, y: gy, p: 0.95, size, team: s.team });
          }
        }
      }
      const mesh = new THREE.InstancedMesh(
        new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.38, depthWrite: false, depthTest: false }),
        Math.max(cells.length, 1),
      );
      const lo = new THREE.Color(0xffffff);
      const hi = PALETTE.team.map((t) => new THREE.Color(t));
      const c = new THREE.Color();
      cells.forEach((cell, k) => {
        _s.set(cell.size, 1, cell.size);
        _w.set(cell.x, cell.y + 25, cell.z);
        _m.compose(_w, _q.identity(), _s);
        mesh.setMatrixAt(k, _m);
        // Düşük ihtimal soluk, yüksek ihtimal koyu takım rengi
        mesh.setColorAt(k, c.copy(lo).lerp(hi[cell.team] ?? hi[0], 0.3 + 0.7 * cell.p));
      });
      mesh.count = cells.length;
      mesh.frustumCulled = false;
      mesh.renderOrder = 2;
      this.coverage = mesh;
      this.scene.add(mesh);
    }
    if (this.coverage) this.coverage.visible = true;
  }

  private syncAARings(w: World): void {
    this.aaRings.visible = settings.map.aaRanges;
    if (!settings.map.aaRanges) return;
    const sites = w.structures.filter((s) => s.team === this.playerTeam && s.aa && !s.destroyed);
    const key = sites.map((s) => `${s.id}:${s.aa!.mounts.map((m) => m.weapon).join('')}`).join(',');
    if (key === this.aaKey) return;
    this.aaKey = key;
    this.aaRings.clear();
    for (const s of sites) {
      const ranges = [...new Set(s.aa!.mounts.map((m) => AA_WEAPONS[m.weapon].range))];
      for (const R of ranges) {
        const pts: THREE.Vector3[] = [];
        for (let i = 0; i <= 96; i++) {
          const a = (i / 96) * Math.PI * 2;
          const x = s.pos.x + Math.cos(a) * R;
          const z = s.pos.z + Math.sin(a) * R;
          pts.push(new THREE.Vector3(x, groundLevel(x, z) + 30, z));
        }
        const line = new THREE.Line(
          new THREE.BufferGeometry().setFromPoints(pts),
          new THREE.LineBasicMaterial({ color: PALETTE.team[s.team], transparent: true, opacity: 0.55, depthTest: false, depthWrite: false }),
        );
        line.renderOrder = 3;
        this.aaRings.add(line);
      }
    }
  }

  // --- Bombalar ve olaylar -----------------------------------------------------

  private syncBombs(w: World, ms: number): void {
    const alive = new Set<number>();
    for (const b of w.bombs) {
      alive.add(b.id);
      let m = this.bombViews.get(b.id);
      if (!m) {
        m = new THREE.Mesh(this.bombGeo, this.bombMat);
        this.scene.add(m);
        this.bombViews.set(b.id, m);
      }
      m.position.copy(b.pos);
      _v.copy(b.pos).add(b.vel);
      m.lookAt(_v);
      m.scale.setScalar(Math.max(ms, 1) * (b.mass >= 450 ? 1.8 : b.mass >= 200 ? 1.4 : 1));
    }
    for (const [id, m] of this.bombViews) {
      if (!alive.has(id)) {
        this.scene.remove(m);
        this.bombViews.delete(id);
      }
    }
  }

  /**
   * Hasarlı uçağın dumanı ve alevi gerçek yerinden (2026-11-21; eskiden hep gövdenin ortasından): yanan ya da hasarlı
   * motor kendi egzozundan (çok motorluda o motordan), depo yangını ve yakıt sızıntısı kanat kökünden, gövde hasarı
   * ortadan. Düşen uçak gövdesiyle birlikte yanar. Her kaynak kendi izi (yuva: 0 yangın, 1 düşen gövde, 2+ motorlar,
   * 10 gövde hasarı, 11 sızıntı); alev uçağın hızından geriye uzanır.
   */
  /**
   * Ar 234 C'nin Walter 109-500 kalkış roketleri: kalkış koşusunda tam gazla ateşlenir, 30 sn yanar (beyaz duman ve
   * alev), uçak havadayken atılır ve paraşütle düşer; uçak yere inip durunca yenisi takılır. Yalnız görüntü:
   * simülasyonda ek itki yok.
   */
  private rato(v: AircraftView, dt: number): void {
    const s = v.surf;
    const ac = v.ac;
    const j = v.model.joints.rato;
    if (s.rato === 0 && ac.onGround && ac.status === 'flying' && ac.controls.throttle > 0.6 && ac.speed > 3) {
      s.rato = 1;
      s.ratoT = 0;
    }
    if (s.rato === 2 && ac.onGround && ac.speed < 2) s.rato = 0;
    j.visible = s.rato !== 2;
    if (s.rato !== 1 || dt <= 0) return;
    s.ratoT += dt;
    // Ekran dışındaki uçağın kökü her karede hesaplanmaz (skipHidden)
    v.root.updateWorldMatrix(true, false);
    const m = v.root.matrixWorld;
    const vel = ac.velocity(_acVel);
    if (s.ratoT < RATO_BURN && settings.map.effects) {
      const size = Math.max(v.root.scale.x, Math.min(this.rig.fxScale, 6) * 0.6);
      RATO_NOZZLE.forEach((n, i) => {
        _rp.set(n[0], n[1], n[2]).applyMatrix4(m);
        this.effects.trail(v, 20 + i, _rp, size * 1.4, 'rocket', vel);
        this.effects.muzzle(_rp, size * 0.55);
      });
    }
    // Yanma bitti, uçak havada: askıdan atılır
    if (s.ratoT >= RATO_BURN + 2 && !ac.onGround) {
      s.rato = 2;
      if (!settings.map.effects) return;
      this.ratoGeo ??= {
        pod: new THREE.CylinderGeometry(0.24, 0.24, 2.0, 10),
        chute: new THREE.SphereGeometry(2.2, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2),
        podMat: new THREE.MeshLambertMaterial({ color: 0x7d8178 }),
        chuteMat: new THREE.MeshLambertMaterial({ color: 0xe8e4d8, side: THREE.DoubleSide }),
      };
      for (const n of RATO_NOZZLE) {
        const g = new THREE.Group();
        const pod = new THREE.Mesh(this.ratoGeo.pod, this.ratoGeo.podMat);
        const chute = new THREE.Mesh(this.ratoGeo.chute, this.ratoGeo.chuteMat);
        chute.position.y = 5;
        chute.scale.setScalar(0.01);
        g.add(pod, chute);
        g.position.set(n[0], n[1], n[2] + 1).applyMatrix4(m);
        // Kapsül ekseni (yerel y) uçuş yönünde; paraşüt açılınca dikey sarkar
        g.quaternion.copy(v.iq).multiply(_podFwd);
        g.scale.setScalar(v.root.scale.x);
        this.scene.add(g);
        this.ratoDrops.push({ g, vel: vel.clone().multiplyScalar(0.92).add(new THREE.Vector3(Math.sign(n[0]) * 3, -1, 0).applyQuaternion(v.iq)), t: 0 });
      }
    }
  }

  /** Atılan kalkış roketleri: 1,5 sn serbest düşer, paraşüt açılır, ~7 m/s ile rüzgârla süzülür; yere değince kalkar. */
  private updateRatoDrops(dt: number): void {
    if (dt <= 0) return;
    for (let i = this.ratoDrops.length - 1; i >= 0; i--) {
      const d = this.ratoDrops[i];
      d.t += dt;
      const chute = d.g.children[1];
      if (d.t < 1.5) {
        d.vel.multiplyScalar(Math.exp(-0.25 * dt));
        d.vel.y -= 9.81 * dt;
      } else {
        const k = 1 - Math.exp(-dt * 1.6);
        d.vel.x += (WIND.x - d.vel.x) * k;
        d.vel.z += (WIND.z - d.vel.z) * k;
        d.vel.y += (-7 - d.vel.y) * k;
        chute.scale.setScalar(Math.min(1, (d.t - 1.5) / 1.2));
        // Kapsül paraşütün altında sarkar: dikleşir
        d.g.quaternion.slerp(_ratoUp, 1 - Math.exp(-dt * 1.2));
      }
      d.g.position.addScaledVector(d.vel, dt);
      if (d.g.position.y < groundLevel(d.g.position.x, d.g.position.z) || d.t > 300) {
        this.scene.remove(d.g);
        this.ratoDrops.splice(i, 1);
      }
    }
  }

  private damageSmoke(v: AircraftView, scale: number, size: number, burning: boolean, leak: boolean): void {
    const ac = v.ac;
    const d = ac.damage;
    const vel = ac.velocity(_acVel);
    const trail = (slot: number, p: THREE.Vector3, s: number, kind: TrailKind) => this.effects.trail(v, slot, p, s, kind, vel);
    const em = v.model.emitters;
    const half = ac.spec.span / 2;
    // Model ekseninde nokta → dünya (model büyütmesiyle)
    const at = (x: number, y: number, z: number) => _w.set(x, y, z).multiplyScalar(scale).applyQuaternion(v.iq).add(v.ip);
    const engineAt = (i: number) => {
      const e = em.length === d.engines.length ? em[i] : em[0];
      return e ? at(e.x, e.y, e.z + (em.length > 1 ? 1.5 : 0)) : at(0, 0, 0);
    };
    // Yanan parçanın yanı (sol +x): uçak kimliğinden, hep aynı kanat
    const wingSide = ac.id % 2 ? 1 : -1;
    let worst = 0;
    d.engines.forEach((e, i) => {
      if (e > d.engines[worst]) worst = i;
    });
    if (d.fire > 0) trail(0, d.fireSource === 'engine' ? engineAt(worst) : at(wingSide * half * 0.22, 0, 0), size, 'burning');
    else if (burning) trail(1, at(0, 0, 0), size, 'burning');
    let engineSmoke = false;
    d.engines.forEach((e, i) => {
      if (e <= 0.3) return;
      engineSmoke = true;
      trail(2 + i, engineAt(i), size * (0.7 + 0.3 * e), 'damaged');
    });
    if (!engineSmoke && !burning && (ac.hp < ac.hpMax * 0.5 || d.heat > 0.6)) trail(10, at(0, 0, 0), size, 'damaged');
    if (leak) trail(11, at(-wingSide * half * 0.3, 0, -0.5), size, 'leak');
  }

  /**
   * Uçak parçalanması (world.ts breakup): kanat ya da kuyruk kopunca uçağın görüntüsü parçalara bölünür ve kopan parça
   * ayrı düşer; havada infilakta bütün parçalar dağılır. Parçalar uçağın kendi modelinden (models.ts fractureModel).
   */
  private breakup(e: Extract<SimEvent, { kind: 'breakup' }>): void {
    const v = this.views.get(e.id);
    const pos = v ? v.ip : e.pos;
    const quat = v ? v.iq : e.quat;
    const scale = this.rig.modelScale;
    const detail = this.modelDetail;
    const fr = fractureModel(e.model, detail);
    const r = () => Math.random() * 2 - 1;
    const kick = (part: WreckPart, out: number) => {
      const pc = fr.parts[part];
      const dir = pc && pc.center.lengthSq() > 0.25 ? _w.copy(pc.center).normalize().applyQuaternion(quat) : _w.set(r(), r(), r()).normalize();
      return e.vel.clone().multiplyScalar(0.85).addScaledVector(dir, out).add(new THREE.Vector3(r(), r(), r()).multiplyScalar(4));
    };
    const spinOf = (part: WreckPart, k: number) => new THREE.Vector3(r(), r(), r()).normalize().multiplyScalar((part === 'body' ? 0.5 + Math.random() : 1.5 + 2.5 * Math.random()) * k);
    // Yükler ve uç tankları bağlı oldukları parçayla gider (gövdedekiler infilakta en son, kalanlar olarak)
    const load = (part: WreckPart) => (v ? tearStores(v.model, v.stores, part, fr.root) : []);
    // Boya görünümündeki uçak kendi süslü boyasıyla parçalanır (süsler ve kar ise kalmaz)
    const paint = (v && (v.fest?.paint?.of ?? v.coat)) || null;
    if (e.mode === 'explode') {
      for (const part of [...WRECK_PARTS].sort((a, b) => (a === 'body' ? 1 : 0) - (b === 'body' ? 1 : 0))) {
        this.wrecks.spawn(e.model, detail, part, pos, quat, scale, kick(part, 6 + Math.random() * 12), spinOf(part, 1), part === 'body' ? 6 + Math.random() * 6 : 2 + Math.random() * 5, load(part), paint);
      }
      return;
    }
    const part: WreckPart = e.mode === 'tail' ? 'tail' : e.side > 0 ? 'wingL' : 'wingR';
    if (v) this.breakView(v, part);
    this.wrecks.spawn(e.model, detail, part, pos, quat, scale, kick(part, 3 + Math.random() * 4), spinOf(part, 1.3), e.fire ? 4 + Math.random() * 4 : 0, load(part), paint);
  }

  /** Uçağın görüntüsünden bir parçayı çıkar: ana ağlar parçalara bölünür (ilk kırılmada), kopan parça ve eklemleri gizlenir. */
  private breakView(v: AircraftView, lost: WreckPart): void {
    if (v.broken?.has(lost)) return;
    const m = v.model;
    const fr = fractureModel(v.ac.spec.model, this.modelDetail);
    // Yılbaşı süsleri parçalanan uçakta kalmaz (kar da: kırık parçalar kendi boyasıyla); boya görünümü kalır
    if (v.fest) {
      const gone = new Set<THREE.Object3D>(v.fest.fine);
      m.fine = m.fine.filter((o) => !gone.has(o));
      if (v.fest.paint) v.coat = v.fest.paint.of;
      else removeFestive(m, v.fest);
      v.fest = null;
      v.festKey = '';
    }
    if (!v.broken) {
      m.gearRig?.release();
      const base = new Set<THREE.Object3D>(m.base);
      for (const b of m.base) m.root.remove(b);
      m.fine = m.fine.filter((o) => !base.has(o));
      m.lods = m.lods.filter((l) => !base.has(l.mesh));
      m.near = m.near.filter((o) => !base.has(o));
      v.parts = {};
      for (const part of WRECK_PARTS) {
        const pc = fr.parts[part];
        if (!pc) continue;
        const g = new THREE.Group();
        for (const mm of pc.meshes) {
          if (mm.joint) continue;
          const mesh = new THREE.Mesh(mm.geo, v.coat ? v.coat(mm.mat) : mm.mat);
          if (mm.fine) {
            mesh.visible = v.fine;
            m.fine.push(mesh);
          }
          g.add(mesh);
        }
        m.root.add(g);
        v.parts[part] = g;
      }
      // Pervane diski bütün motorları tek ağda taşır: kırık uçakta palalar görünür (motorlar zaten yavaşladı)
      if (m.disc) {
        m.root.remove(m.disc);
        m.disc = null;
      }
      v.broken = new Set();
    }
    v.broken.add(lost);
    const g = v.parts?.[lost];
    if (g) g.visible = false;
    const gone = new Set<THREE.Object3D>();
    for (const [name, part] of Object.entries(fr.jointPart)) {
      const j = m.joints[name];
      if (j && (part === lost || part === 'split')) {
        j.visible = false;
        gone.add(j);
      }
    }
    m.props = m.props.filter((p) => !gone.has(p));
    m.fine = m.fine.filter((o) => !gone.has(o));
    m.gearRig?.lose(gone);
  }

  /**
   * Oyuncunun efsanevi yılbaşı görünümlü uçağı patladı (ayar açık): olağan patlamanın içine "Yılbaşı gecesi"nde havai fişek,
   * "Noel Baba'nın kızağı"nda paraşütlü hediyeler ve altın toz karışır. ground: yere çakıldı.
   */
  private festiveBoom(specId: string | undefined, team: number | undefined, pos: THREE.Vector3, vel: THREE.Vector3 | undefined, ground: boolean, vis: number): void {
    if (!settings.graphics.festive || team === undefined || !specId) return;
    const spec = SPECS[specId];
    const skin = spec ? this.skinOf(team, spec) : null;
    // Uçak uzaktan büyütülerek çizilir (modelScale): fişekler de en az onun kadar büyür
    const k = Math.max(vis, this.rig.modelScale);
    if (skin?.type === 'gece') this.festFx.fireworks(pos, vel, ground, k, this.effects);
    else if (skin?.type === 'kizak') this.festFx.presents(pos, vel, ground, k, this.effects, this.camera.position);
  }

  private consumeEvents(w: World, vis: number): void {
    const fx = settings.map.effects;
    const k = Math.max(vis, this.rig.modelScale);
    for (const e of w.events) {
      // Noel Baba'nın büyüsü efektler kapalıyken de görünür (tek kızak, ucuz)
      switch (e.kind) {
        case 'santaArrive':
        case 'santaHit':
          this.festFx.santaSpark(e.pos, k);
          this.santaFxTill = w.time + 90;
          continue;
        case 'santaGift':
          this.festFx.dropGift(e.pos, e.vel, k);
          this.santaFxTill = w.time + 120;
          continue;
        case 'santaDown':
          this.festFx.santaDown(e.pos, e.vel, k, fx ? this.effects : null, this.camera.position);
          this.santaFxTill = w.time + 120;
          continue;
        case 'santaFade':
          this.festFx.santaFade(e.pos, e.vel, k);
          this.santaFxTill = w.time + 60;
          continue;
      }
      if (!fx) continue;
      switch (e.kind) {
        case 'breakup':
          this.breakup(e);
          break;
        case 'airExplosion':
          this.effects.airExplosion(e.pos, Math.min(vis, 12), e.size, e.vel);
          if (LOOKS) this.festiveBoom(e.spec, e.team, e.pos, e.vel, false, vis);
          break;
        case 'debris':
          this.debris.spawn(e.pos, e.vel, e.count, e.size, e.burning);
          break;
        case 'groundExplosion':
          this.effects.groundExplosion(e.pos, e.size, vis);
          this.birds.boom(e.pos);
          break;
        case 'crash':
          this.effects.crash(e.pos, vis);
          this.birds.boom(e.pos);
          if (LOOKS) this.festiveBoom(e.spec, e.team, e.pos, undefined, true, vis);
          break;
        case 'flak':
          this.effects.flak(e.pos, vis, e.size);
          break;
        case 'hit':
          this.effects.hit(e.pos, vis);
          break;
        case 'groundHit':
          if (Math.random() < 0.6) this.effects.groundHit(e.pos, vis, e.water);
          break;
        case 'rocket':
          this.effects.muzzle(e.pos, vis * (e.pod ? 0.6 : 1.5));
          break;
        case 'missileLaunch':
          this.effects.missileLaunch(e.pos, e.vel, vis);
          break;
        case 'missileBurst':
          this.effects.missileBurst(e.pos, e.vel, e.hit, vis);
          break;
        case 'decoy':
          this.effects.decoyEject(e.pos, e.vel, e.flare, vis);
          break;
        case 'structureDestroyed': {
          const s = w.structureById(e.id);
          if (s) this.effects.collapse(s.pos, s.kind === 'airbase' ? 120 : Math.min(Math.max(s.def.radius, 25), 70), vis);
          break;
        }
      }
    }
    w.events.length = 0;
  }
}
