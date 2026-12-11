// Ayarlar: ses düzeyleri, haritada ne çizileceği, bilgi panelinde hangi değerlerin görüneceği, günlük filtreleri.
// Tarayıcıda saklanır (yalnız bu tarayıcıya özel tercih).

import type { LogCategory } from '../sim/world';
import { L } from '../i18n';

export type InfoField =
  | 'flight' | 'mission' | 'status' | 'speed' | 'alt' | 'agl' | 'g' | 'heading' | 'attitude'
  | 'throttle' | 'fuel' | 'mass' | 'ammo' | 'stores' | 'damage' | 'pilot' | 'kills';

export const INFO_FIELDS: { id: InfoField; name: string; desc: string }[] = [
  { id: 'flight', name: L('Kol ve formasyon', 'Flight and formation'), desc: L('Kolun adı, uçağın yeri (lider, kanat adamı) ve düzen', 'The flight’s name, the aircraft’s place (leader, wingman) and formation') },
  { id: 'mission', name: L('Görev ve aşama', 'Mission and phase'), desc: L('Görev türü ve aşaması; inişte yaklaşma basamağı', 'Mission type and phase; the approach step when landing') },
  { id: 'status', name: L('Anlık davranış', 'Current behaviour'), desc: L('Pilotun o an yaptığı iş; yere çok yaklaşınca uyarı', 'What the pilot is doing right now; a warning near the ground') },
  { id: 'speed', name: L('Hız (gerçek, gösterge, Mach)', 'Speed (true, indicated, Mach)'), desc: L('km/sa, pilotun göstergesindeki hız ve Mach sayısı', 'km/h, the speed on the pilot’s dial and the Mach number') },
  { id: 'alt', name: L('İrtifa (deniz)', 'Altitude (sea level)'), desc: L('Deniz seviyesinden metre', 'Metres above sea level') },
  { id: 'agl', name: L('Yerden yükseklik', 'Height above ground'), desc: L('Altındaki araziden metre', 'Metres above the ground below') },
  { id: 'g', name: L('Yük (G)', 'Load (G)'), desc: L('Uçağa binen yük; sert dönüşte artar', 'The load on the airframe; it rises in hard turns') },
  { id: 'heading', name: L('Yön', 'Heading'), desc: L('Pusula derecesi', 'Compass degrees') },
  { id: 'attitude', name: L('Yatış / yunuslama', 'Bank / pitch'), desc: L('Kanat yatışı ve burun açısı', 'Wing bank and nose angle') },
  { id: 'throttle', name: L('Gaz, flap, fren', 'Throttle, flaps, brakes'), desc: L('Gaz yüzdesi, acil güç, flap ve frenler; jette devir', 'Throttle, emergency power, flaps and brakes; rpm on jets') },
  { id: 'fuel', name: L('Yakıt', 'Fuel'), desc: L('Kalan yakıt ve bu tüketimle kaç dakika yeteceği', 'Fuel left and how many minutes it lasts at this rate') },
  { id: 'mass', name: L('Anlık kütle', 'Current mass'), desc: L('Yakıt ve yük azaldıkça düşer', 'Falls as fuel and load are used up') },
  { id: 'ammo', name: L('Mühimmat', 'Ammo'), desc: L('Kalan mermi ve kuşak türü; taretlerin mermisi', 'Rounds left and belt type; turret ammunition') },
  { id: 'stores', name: L('Dış yük', 'Stores'), desc: L('Taşınan bomba, roket ve tanklar', 'Bombs, rockets and tanks carried') },
  { id: 'damage', name: L('Hasar ayrıntısı', 'Damage details'), desc: L('Motor, yangın, sızıntı, hararet, kumanda, kanat', 'Engine, fire, leaks, overheating, controls, wings') },
  { id: 'pilot', name: L('Pilot', 'Pilot'), desc: L('Ustalığı; yaralı ya da yorgunsa', 'Skill; whether wounded or tired') },
  { id: 'kills', name: L('Düşürülen', 'Kills'), desc: L('Bu uçağın düşürdüğü düşmanlar', 'Enemies this aircraft has shot down') },
];

export type MapLayer =
  | 'scenery' | 'labels' | 'buildingLabels' | 'icons' | 'trails' | 'dropLines' | 'shadows' | 'tracers' | 'effects' | 'routes'
  | 'aaRanges' | 'radarCoverage' | 'fogOfWar' | 'contacts';

export const MAP_LAYERS: { id: MapLayer; name: string; desc: string }[] = [
  { id: 'scenery', name: L('Ağaç, kaya ve yerleşimler', 'Trees, rocks and settlements'), desc: L('Orman, kaya, çiftlik ve köyler (yavaş cihazda kapat)', 'Forests, rocks, farms and villages (turn off on slow devices)') },
  { id: 'labels', name: L('Uçak etiketleri', 'Aircraft labels'), desc: L('Çağrı adı ve tip', 'Callsign and type') },
  { id: 'buildingLabels', name: L('Yapı etiketleri', 'Building labels'), desc: L('Üs, fabrika ve binaların adı (kapalıyken hiç çizilmez)', 'Names of bases, factories and buildings (not drawn at all when off)') },
  { id: 'icons', name: L('Uzak görünüm simgeleri', 'Distant view icons'), desc: L('Uzaklaşınca uçaklar takım renginde okla gösterilir', 'When zoomed out, aircraft show as arrows in team colours') },
  { id: 'trails', name: L('Uçuş izleri', 'Flight trails'), desc: L('Son ~10 saniyelik yol', 'The last ~10 seconds of the path') },
  { id: 'dropLines', name: L('İrtifa çizgileri', 'Altitude lines'), desc: L('Uçaktan yere dikey çizgi', 'A vertical line from aircraft to ground') },
  { id: 'shadows', name: L('Gölgeler', 'Shadows'), desc: L('Uçağın yerdeki gölgesi', 'The aircraft\'s shadow on the ground') },
  { id: 'tracers', name: L('Mermi izleri', 'Tracers'), desc: L('Uçak ve uçaksavar mermileri', 'Aircraft and flak rounds') },
  { id: 'effects', name: L('Duman ve patlamalar', 'Smoke and explosions'), desc: L('Kapalıyken duman, ateş ve patlama çizilmez (yavaş cihazda)', 'When off, smoke, fire and explosions are not drawn (for slow devices)') },
  { id: 'routes', name: L('Görev rotaları', 'Mission routes'), desc: L('Seçili kolun rotası ve hedefi', 'Route and target of the selected flight') },
  { id: 'aaRanges', name: L('Uçaksavar menzilleri', 'Flak ranges'), desc: L('Kendi mevzilerinin etkili menzili', 'Effective range of your own batteries') },
  { id: 'radarCoverage', name: L('Radar kapsaması', 'Radar coverage'), desc: L('Seçilen irtifada radarın görebildiği alan', 'The area radar can see at the chosen height') },
  { id: 'contacts', name: L('Radar temas işaretleri', 'Radar contact markers'), desc: L('Radarın gördüğü düşmanlar', 'Enemies seen by radar') },
  { id: 'fogOfWar', name: L('Savaş sisi', 'Fog of war'), desc: L('Görülmeyen düşman uçaklarını gizle', 'Hide enemy aircraft that nobody has spotted') },
];

export const LOG_CATEGORIES: { id: LogCategory; name: string; desc: string }[] = [
  { id: 'kill', name: L('Düşürmeler', 'Kills'), desc: L('Düşen uçaklar ve kimin düşürdüğü', 'Aircraft shot down and by whom') },
  { id: 'combat', name: L('Çatışma ve hasar', 'Combat and damage'), desc: L('Çatışmaya girişler ve alınan isabetler', 'Engagements and the hits taken') },
  { id: 'strike', name: L('Bombalama ve isabetler', 'Bombing and hits'), desc: L('Bomba bırakma, vurulan ve yıkılan yapılar', 'Bombs away, buildings hit and destroyed') },
  { id: 'ops', name: L('Kalkış, iniş, kollar', 'Takeoffs, landings, flights'), desc: L('Kolların kalkışı, yolu, dönüşü ve inişi', 'Flights taking off, travelling, returning and landing') },
  { id: 'defense', name: L('Hava savunma', 'Air defence'), desc: L('Uçaksavar kurulumu, radar, önleme kalkışları', 'Gun installs, radar, interceptor scrambles') },
  { id: 'build', name: L('İnşaat ve üretim', 'Construction and production'), desc: L('Biten, taşınan ve kaldırılan yapılar', 'Buildings finished, moved and removed') },
  { id: 'research', name: L('Araştırma', 'Research'), desc: L('Başlayan ve biten araştırmalar', 'Research started and finished') },
  { id: 'info', name: L('Genel', 'General'), desc: L('Harekâtın genel haberleri', 'General campaign news') },
];

export type GraphicsQuality = 'low' | 'medium' | 'high';
/** Çözünürlük: otomatik ya da cihaz piksel oranının katı. */
export type Resolution = 'auto' | '1' | '0.75' | '0.5';

/** Kalite basamakları: telefon kare hızına göre ağır görsellerin uzaklığı ve yoğunluğu. */
export interface QualityPreset {
  name: string;
  /** Ağaçlar: tam model yarıçapı, sık taç yarıçapı, sönme aralığı (m, kameraya). */
  treeNear: number;
  treeThin: number;
  treeFade: [number, number];
  /** Köy ve dekor şehirleri görünme yarıçapı (m). */
  settle: number;
  /** Duman/ateş parçacığı üst sınırı. */
  puffs: number;
  /** Bulut sayısı çarpanı (0: bulut yok). */
  clouds: number;
  /** Deniz: dalga ve yansıma. */
  water: boolean;
  /** Uçak ve yapı modelleri: 0 low-poly, 1 yüksek çözünürlük ve ayrıntılı doku. */
  models: number;
  /**
   * Arazinin yakın ayrıntısı (tarla izleri, orman benekleri, kaya katmanları): 0 kapalı, 1 açık. Ekran kartı
   * süresinin %30–60'ı (2026-10-27 ölçümü); Orta bu yüzden kapalı.
   */
  ground: number;
  /** Güneş gölgesi (yapılar, çiftlikler, park eden uçaklar; render/shadows.ts). */
  shadows: boolean;
}

export const QUALITY: Record<GraphicsQuality, QualityPreset> = {
  low: { name: L('Düşük', 'Low'), treeNear: 500, treeThin: 1200, treeFade: [2500, 4500], settle: 6000, puffs: 1500, clouds: 0, water: false, models: 0, ground: 0, shadows: false },
  medium: { name: L('Orta', 'Medium'), treeNear: 800, treeThin: 1600, treeFade: [3500, 5500], settle: 7000, puffs: 2500, clouds: 0.5, water: true, models: 1, ground: 0, shadows: false },
  high: { name: L('Yüksek', 'High'), treeNear: 1300, treeThin: 2500, treeFade: [5500, 8500], settle: 10000, puffs: 5000, clouds: 1, water: true, models: 1, ground: 1, shadows: true },
};

/** Kare hızı sınırı (2026-12-09, oyuncu isteği #64): telefonda pil ve ısınma. '60' eski davranış (yüksek Hz ekranda ~60). */
export type FpsCap = '30' | '60' | 'max';
export const FPS_CAPS: { id: FpsCap; name: string; sub: string }[] = [
  { id: '30', name: '30', sub: L('pil dostu', 'saves battery') },
  { id: '60', name: '60', sub: L('akıcı', 'smooth') },
  { id: 'max', name: L('Sınırsız', 'Unlimited'), sub: L('ekran kadar', 'screen rate') },
];
/** İki çizim arasındaki en kısa süre (ms); rAF zamanlamasının oynaması için birkaç ms pay. */
export function frameGap(): number {
  const f = settings.graphics.fps;
  return f === '30' ? 30 : f === '60' ? 10 : 0;
}

/** Pil tasarrufu (#64): tek dokunuşla bu değerler; kapatınca önceki ayarlar döner. */
type SaverKeys = Pick<Settings['graphics'], 'quality' | 'resolution' | 'fps' | 'clouds' | 'shadows'>;
const SAVER: SaverKeys = { quality: 'low', resolution: '0.75', fps: '30', clouds: false, shadows: false };
export function setBatterySaver(on: boolean): void {
  const g = settings.graphics;
  if (on === !!g.saverPrev) return;
  if (on) {
    g.saverPrev = { quality: g.quality, resolution: g.resolution, fps: g.fps, clouds: g.clouds, shadows: g.shadows };
    Object.assign(g, SAVER);
  } else {
    Object.assign(g, g.saverPrev);
    g.saverPrev = null;
  }
}
/** Pil tasarrufu açıkken oyuncu ayarlarından birini değiştirirse tasarruf biter (önceki ayarlar geri gelmez). */
export function dropBatterySaver(): void {
  settings.graphics.saverPrev = null;
}

export const RESOLUTIONS: { id: Resolution; name: string }[] = [
  { id: 'auto', name: L('Otomatik', 'Auto') },
  { id: '1', name: L('Tam', 'Full') },
  { id: '0.75', name: L('%75', '75%') },
  { id: '0.5', name: L('%50', '50%') },
];

export type SoundLevel = 'master' | 'world' | 'alerts' | 'ui';

export const SOUND_LEVELS: { id: SoundLevel; name: string; desc: string }[] = [
  { id: 'master', name: L('Genel ses', 'Master volume'), desc: L('Bütün seslerin üst sınırı', 'The ceiling for all sounds') },
  { id: 'world', name: L('Savaş sesleri', 'Battle sounds'), desc: L('Motor, silah, uçaksavar, patlama (yakınlaştıkça duyulur)', 'Engines, guns, flak, explosions (heard as you zoom in)') },
  { id: 'alerts', name: L('Uyarılar', 'Alerts'), desc: L('Hava saldırısı sireni, üs alarmı, araştırma ve görev sonuçları', 'Air raid siren, base alarm, research and mission results') },
  { id: 'ui', name: L('Arayüz', 'Interface'), desc: L('Düğme tıklamaları', 'Button clicks') },
];

export interface Settings {
  /** Ses düzeyleri (0..1) ve sessiz kip. */
  sound: Record<SoundLevel, number> & { muted: boolean };
  map: Record<MapLayer, boolean>;
  info: Record<InfoField, boolean>;
  log: Record<LogCategory, boolean>;
  /** Radar kapsama katmanının hesaplandığı yerden yükseklik (m). */
  radarAgl: number;
  /** İz mermisi kalınlık çarpanı. */
  tracerScale: number;
  /** Grafik kalitesi ve çözünürlük. */
  /**
   * festive: oyuncunun uçaklarında yılbaşı görünümleri (erken erişim; skins.ts, render/festive.ts). xmasDecor: menülerde yılbaşı süsleri
   * (ui/xmas.ts). winter: haritada kar ve binalarda yılbaşı süsleri (erken erişim, mevsimde; render/snow.ts, render/winterDecor.ts).
   */
  graphics: {
    quality: GraphicsQuality; resolution: Resolution; dayCycle: boolean; clouds: boolean; shadows: boolean; floraDist: FloraDist;
    fps: FpsCap;
    /** Pil tasarrufu açıksa öncesindeki ayarlar; kapalıysa null. */
    saverPrev: SaverKeys | null;
    festive: boolean;
    xmasDecor: boolean;
    winter: boolean;
  };
  /** Oyun: boş yolda otomatik 2× (autoFast.ts). */
  game: { autoFast: boolean };
}

const KEY = 'warsim.settings.v2';

/** Ayrıntılı bitkilerin (Kanyonlar, Orta ve Yüksek) görünmeye başladığı uzaklık: yarıçap çarpanı (2026-12-01). */
export type FloraDist = 'near' | 'far' | 'vfar';
/**
 * mul: bitki halkalarının çarpanı; shadow: gölgenin görüneceği uzaklık çarpanı (shadows.ts reach; bitki gölgesi de buna uyar).
 * 2026-12-02 (kullanıcı): seviyeler arası açıldı (eskiden 1 / 2 / 3,5), Çok uzak gerçekten uzak (6×), ayar gölgeyi de belirler.
 */
export const FLORA_DIST: Record<FloraDist, { mul: number; shadow: number; name: string }> = {
  near: { mul: 0.6, shadow: 0.65, name: L('Yakın', 'Near') },
  far: { mul: 1.8, shadow: 1, name: L('Uzak', 'Far') },
  vfar: { mul: 6, shadow: 1.8, name: L('Çok uzak', 'Very far') },
};

function defaults(): Settings {
  const map = Object.fromEntries(MAP_LAYERS.map((l) => [l.id, true])) as Record<MapLayer, boolean>;
  map.radarCoverage = false;
  map.fogOfWar = false;
  map.aaRanges = false;
  return {
    sound: { master: 0.9, world: 0.9, alerts: 0.85, ui: 0.6, muted: false },
    map,
    info: Object.fromEntries(INFO_FIELDS.map((f) => [f.id, true])) as Record<InfoField, boolean>,
    log: Object.fromEntries(LOG_CATEGORIES.map((c) => [c.id, true])) as Record<LogCategory, boolean>,
    radarAgl: 300,
    tracerScale: 1,
    // Varsayılan düşük kalite: zayıf telefonda da akıcı açılır; güçlü cihazda oyuncu Yüksek'e alır
    graphics: { quality: 'low', resolution: 'auto', dayCycle: true, clouds: true, shadows: true, floraDist: 'far', fps: '60', saverPrev: null, festive: true, xmasDecor: true, winter: true },
    game: { autoFast: true },
  };
}

function load(): Settings {
  const d = defaults();
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return d;
    const s = JSON.parse(raw) as Partial<Settings>;
    return {
      sound: { ...d.sound, ...(s.sound ?? {}) },
      map: { ...d.map, ...(s.map ?? {}) },
      info: { ...d.info, ...(s.info ?? {}) },
      log: { ...d.log, ...(s.log ?? {}) },
      radarAgl: s.radarAgl ?? d.radarAgl,
      tracerScale: s.tracerScale ?? d.tracerScale,
      graphics: {
        quality: s.graphics?.quality && s.graphics.quality in QUALITY ? s.graphics.quality : d.graphics.quality,
        resolution: RESOLUTIONS.some((r) => r.id === s.graphics?.resolution) ? s.graphics!.resolution : d.graphics.resolution,
        dayCycle: typeof s.graphics?.dayCycle === 'boolean' ? s.graphics.dayCycle : d.graphics.dayCycle,
        clouds: typeof s.graphics?.clouds === 'boolean' ? s.graphics.clouds : d.graphics.clouds,
        shadows: typeof s.graphics?.shadows === 'boolean' ? s.graphics.shadows : d.graphics.shadows,
        floraDist: s.graphics?.floraDist && s.graphics.floraDist in FLORA_DIST ? s.graphics.floraDist : d.graphics.floraDist,
        festive: typeof s.graphics?.festive === 'boolean' ? s.graphics.festive : d.graphics.festive,
        xmasDecor: typeof s.graphics?.xmasDecor === 'boolean' ? s.graphics.xmasDecor : d.graphics.xmasDecor,
        winter: typeof s.graphics?.winter === 'boolean' ? s.graphics.winter : d.graphics.winter,
        fps: FPS_CAPS.some((f) => f.id === s.graphics?.fps) ? s.graphics!.fps : d.graphics.fps,
        saverPrev: s.graphics?.saverPrev && s.graphics.saverPrev.quality in QUALITY ? s.graphics.saverPrev : null,
      },
      game: { autoFast: typeof s.game?.autoFast === 'boolean' ? s.game.autoFast : d.game.autoFast },
    };
  } catch {
    return d;
  }
}

/** Telefonda bir kerelik grafik sıfırlaması yapıldı mı (yeni anahtar; ayarların kendisi KEY'de). */
const PHONE_KEY = 'warsim.phoneLow';

/**
 * Telefonda (dokunmatik, kısa kenarı 600 px'ten küçük) bir kez: grafik Düşük, çözünürlük otomatik. Varsayılan Düşük
 * yalnız yeni oyunculara geçiyordu; eski kayıtlı Yüksek ayarla telefonda kasanlar için. Sonra oyuncu istediğini seçer.
 */
function phoneOnce(s: Settings): Settings {
  try {
    const phone = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 600;
    if (!phone || localStorage.getItem(PHONE_KEY)) return s;
    localStorage.setItem(PHONE_KEY, '1');
    s.graphics.quality = 'low';
    s.graphics.resolution = 'auto';
    localStorage.setItem(KEY, JSON.stringify(s));
  } catch {
    /* başsız simülasyon ya da depolama kapalı */
  }
  return s;
}

export const settings: Settings = phoneOnce(load());

/** Geçerli kalite basamağı. */
export function quality(): QualityPreset {
  return QUALITY[settings.graphics.quality];
}

const listeners: (() => void)[] = [];

export function onSettingsChange(fn: () => void): void {
  listeners.push(fn);
}

export function saveSettings(): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(settings));
  } catch {
    /* gizli pencere vb.: yalnız bu oturumda geçerli */
  }
  for (const fn of listeners) fn();
}
