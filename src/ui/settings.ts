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
  { id: 'throttle', name: L('Gaz, flap, fren', 'Throttle, flaps, brakes'), desc: L('Gaz yüzdesi, acil güç, art yakıcı, flap ve frenler; jette devir', 'Throttle, emergency power, afterburner, flaps and brakes; rpm on jets') },
  { id: 'fuel', name: L('Yakıt', 'Fuel'), desc: L('Kalan yakıt ve bu tüketimle kaç dakika yeteceği', 'Fuel left and how many minutes it lasts at this rate') },
  { id: 'mass', name: L('Anlık kütle', 'Current mass'), desc: L('Yakıt ve yük azaldıkça düşer', 'Falls as fuel and load are used up') },
  { id: 'ammo', name: L('Mühimmat', 'Ammo'), desc: L('Kalan mermi ve kuşak türü; taretlerin mermisi', 'Rounds left and belt type; turret ammunition') },
  { id: 'stores', name: L('Dış yük', 'Stores'), desc: L('Taşınan bomba, roket, füze ve tanklar', 'Bombs, rockets, missiles and tanks carried') },
  { id: 'damage', name: L('Hasar ayrıntısı', 'Damage details'), desc: L('Motor, yangın, sızıntı, hararet, kumanda, kanat', 'Engine, fire, leaks, overheating, controls, wings') },
  { id: 'pilot', name: L('Pilot', 'Pilot'), desc: L('Ustalığı; yaralı ya da yorgunsa', 'Skill; whether wounded or tired') },
  { id: 'kills', name: L('Düşürülen', 'Kills'), desc: L('Bu uçağın düşürdüğü düşmanlar', 'Enemies this aircraft has shot down') },
];

export type MapLayer =
  | 'scenery' | 'labels' | 'buildingLabels' | 'icons' | 'trails' | 'dropLines' | 'shadows' | 'tracers' | 'effects' | 'routes'
  | 'aaRanges' | 'radarCoverage' | 'fogOfWar' | 'contacts' | 'lockCone';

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
  { id: 'lockCone', name: L('Füze kilit alanı', 'Missile lock zone'), desc: L('Seçili uçağının füzesinin kilitlenebildiği alan ve kilitlendiği hedef', 'Where your selected aircraft\'s missile can lock, and the target it locks onto') },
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

export type GraphicsQuality = 'low' | 'medium' | 'high' | 'ultra';
/** Çözünürlük: otomatik ya da cihaz piksel oranının katı. */
export type Resolution = 'auto' | '1' | '0.75' | '0.5';

/** Kalite basamakları: telefon kare hızına göre ağır görsellerin uzaklığı ve yoğunluğu. */
export interface QualityPreset {
  name: string;
  /**
   * Boyalı zemin (2026-12-13; groundBake.ts, her kalitede): ring 3B ağaç halkası (m), n doku boyu (piksel; telefon ve tablette
   * tn: bellek dar), bias netlik payı (düzey; 0 ekran pikseliyle bire bir), taps yatık bakıştaki örnek sayısı, mix düzeylerin
   * karışmaya başladığı yer, mesh arazi ağının sıklığı.
   */
  ground: { ring: number; n: number; tn: number; bias: number; taps: number; mix: number; mesh: number };
  /** Ayrıntılı bitki modelleri (leafTrees.ts, desertFlora.ts, pillars.ts): 0 yok, 1, 2. */
  plants: number;
  /** Yapıların ekranda bundan (piksel) küçük parçaları çizilmez (arch.ts cutParts). */
  cut: number;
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
  /** Uçak, top ve lamba modelleri: 0 sade, 1 ayrıntılı ve dokulu. Çizilen ayrıntı arka planda hazırlanınca değişir (modelDetail). */
  models: number;
  /** Yakın güneş gölgesi (yapılar, çiftlikler, park eden uçaklar, ağaçlar; render/shadows.ts). Zemindeki gölgeler her kalitede. */
  shadows: boolean;
  /** Işık efektleri: parlama (render/bloom.ts), huzmeler (render/shafts.ts), sabah pusu; ışık ayarıyla azalır (LightFx). */
  bloom: boolean;
  /** Model uzaklık eşiklerinin böleni: ayrıntılı uçak, top ve park eden uçak bu kat uzakta da çizilir (Ultra 1,6). */
  lod: number;
  /** Güneş gölgesi: harita boyu (piksel) ve kapsamının çarpanı (Bitki uzaklığı ayarının çarpanıyla birlikte; render/shadows.ts). */
  sun: { map: number; reach: number };
  /** Zemin dokularının yönlü süzmesi (anisotropy; render/aniso.ts). */
  aniso: number;
  /** Küçük canlılık: kuşlar, baca dumanı, gece göğünün ayrıntısı (render/birds.ts, hearth.ts, atmosphere.ts): 0 az, 1, 2. */
  life: number;
}

export const QUALITY: Record<GraphicsQuality, QualityPreset> = {
  low: {
    name: L('Düşük', 'Low'), ground: { ring: 1000, n: 1024, tn: 1024, bias: 0.5, taps: 1, mix: 0.65, mesh: 1.7 }, plants: 0, cut: 0.8,
    treeNear: 500, treeThin: 1200, treeFade: [2500, 4500], settle: 6000, puffs: 1500, clouds: 0, models: 0, shadows: false, bloom: false,
    lod: 1, sun: { map: 2048, reach: 1 }, aniso: 4, life: 0,
  },
  medium: {
    name: L('Orta', 'Medium'), ground: { ring: 1250, n: 1536, tn: 1280, bias: 0.25, taps: 2, mix: 0.55, mesh: 2 }, plants: 1, cut: 0.6,
    treeNear: 800, treeThin: 1600, treeFade: [3500, 5500], settle: 7000, puffs: 2500, clouds: 0.5, models: 1, shadows: false, bloom: false,
    lod: 1, sun: { map: 2048, reach: 1 }, aniso: 4, life: 1,
  },
  high: {
    name: L('Yüksek', 'High'), ground: { ring: 1500, n: 2048, tn: 1536, bias: 0, taps: 3, mix: 0.4, mesh: 2.4 }, plants: 2, cut: 0.45,
    treeNear: 1300, treeThin: 2500, treeFade: [5500, 8500], settle: 10000, puffs: 5000, clouds: 1, models: 1, shadows: true, bloom: true,
    lod: 1, sun: { map: 2048, reach: 1 }, aniso: 4, life: 2,
  },
  // Ultra (2026-12-23): yalnız bilgisayarda (dokunmatikte seçilemez). Aynı dosyalar, indirme büyümez; ağırlaşan yalnız çizim: daha
  // uzağa ağaç, köy, yakın model ve gölge, keskin gölge (4096) ve zemin (3072, 16× süzme), daha çok duman. 4K dokular sonra.
  ultra: {
    name: L('Ultra', 'Ultra'), ground: { ring: 1800, n: 3072, tn: 1536, bias: 0, taps: 4, mix: 0.35, mesh: 2.8 }, plants: 2, cut: 0.3,
    treeNear: 1800, treeThin: 3500, treeFade: [7500, 11500], settle: 13000, puffs: 8000, clouds: 1, models: 1, shadows: true, bloom: true,
    lod: 1.6, sun: { map: 4096, reach: 1.5 }, aniso: 16, life: 2,
  },
};

/** Dokunmatik cihaz (telefon, tablet). */
export const TOUCH = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;

/**
 * Cihazın hızı (gameRenderer.ts yükleme ekranında ölçer): önerilen kalite. null: daha ölçülmedi (Kanyonlar'da ölçülmez).
 * hdr: yarım kayan noktalı hedefe çizebiliyor (parlama ışığı; yoksa ayar kilitli).
 */
export const device: { quality: GraphicsQuality | null; hdr: boolean } = { quality: null, hdr: true };

/**
 * Ölçülen boyama hızından (ms / milyon piksel; 2026-12-13) önerilen kalite. Bir karenin ekran kartı süresi boyama hızıyla
 * orantılı sayılır: sabit bölüm (köşeler) ~0,3 milyon piksellik boyamaya, ekran pikseli Yüksek'te ~0,14, Orta'da ~0,11 boyama
 * pikseline denk (Arc B580 ölçümü, en ağır görünüşler). Telefon ve tablette en çok Orta: bellek dar, ısınma.
 */
export function rateDevice(msPerMpx: number, software: boolean): void {
  if (software) {
    device.quality = 'low';
    return;
  }
  const mpx = (window.innerWidth * window.innerHeight * Math.min(window.devicePixelRatio, 2) ** 2) / 1e6;
  const high = msPerMpx * (0.3 + 0.14 * mpx);
  const medium = msPerMpx * (0.3 + 0.11 * mpx);
  device.quality = !TOUCH && high <= 7 ? 'high' : medium <= (TOUCH ? 7 : 9) ? 'medium' : 'low';
}

/**
 * Işık efektleri (2026-12-27; eskiden yalnız "Parlama ışığı" anahtarı): kapalı, sade (parlama), tam (parlama, bulutların arasından
 * inen huzmeler, sabah pusu). Yalnız Yüksek ve Ultra'da çizilir; telefon ve tablette kapalı başlar.
 */
export type LightFx = 'off' | 'glow' | 'full';
export const LIGHT_FX: Record<LightFx, { name: string; sub: string }> = {
  off: { name: L('Kapalı', 'Off'), sub: L('en hızlı', 'fastest') },
  glow: { name: L('Sade', 'Simple'), sub: L('parlama', 'glow only') },
  full: { name: L('Tam', 'Full'), sub: L('huzme ve pus', 'rays and mist') },
};

/**
 * Hava olayları (2026-12-31, kullanıcı isteği; render/weather.ts): yok (hep aynı gök), sade (değişen bulutlar ve ışık, yağmur
 * çizgileri, ses), orta (ıslak zemin ve yapılar, su birikintisi, çarpan damlalar), yüksek (uçaklardan, toplardan ve binalardan akan su,
 * modelin üstüne çarpan damlalar, uzaktan görünen yağmur perdeleri). Çizilen basamağı kalite de sınırlar (weatherLevel).
 */
export type WeatherFx = 'off' | 'simple' | 'medium' | 'high';
export const WEATHER_FX: Record<WeatherFx, { name: string; sub: string }> = {
  off: { name: L('Yok', 'None'), sub: L('hep açık', 'always clear') },
  simple: { name: L('Sade', 'Simple'), sub: L('en hafif', 'lightest') },
  medium: { name: L('Orta', 'Medium'), sub: L('ıslak zemin', 'wet ground') },
  high: { name: L('Yüksek', 'High'), sub: L('akan su', 'running water') },
};
const WEATHER_IDS = Object.keys(WEATHER_FX) as WeatherFx[];
/** Kalitenin izin verdiği en yüksek hava basamağı: Düşük'te modeller sade, su izleri çizilmez. */
const WEATHER_MAX: Record<GraphicsQuality, number> = { low: 1, medium: 2, high: 3, ultra: 3 };
/** Basamak bu kalitede seçilebilir mi. */
export function weatherAllowed(v: WeatherFx, q: GraphicsQuality = settings.graphics.quality): boolean {
  return WEATHER_IDS.indexOf(v) <= WEATHER_MAX[q];
}
/** Çizilecek hava basamağı: 0 yok, 1 sade, 2 orta, 3 yüksek. */
export function weatherLevel(): number {
  return Math.min(WEATHER_IDS.indexOf(settings.graphics.weather), WEATHER_MAX[settings.graphics.quality]);
}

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
type SaverKeys = Pick<Settings['graphics'], 'quality' | 'resolution' | 'fps' | 'clouds' | 'shadows' | 'floraDist' | 'snowfall' | 'weather'>;
const SAVER: SaverKeys = { quality: 'low', resolution: '0.75', fps: '30', clouds: false, shadows: false, floraDist: 'near', snowfall: false, weather: 'off' };
export function setBatterySaver(on: boolean): void {
  const g = settings.graphics;
  if (on === !!g.saverPrev) return;
  if (on) {
    g.saverPrev = { quality: g.quality, resolution: g.resolution, fps: g.fps, clouds: g.clouds, shadows: g.shadows, floraDist: g.floraDist, snowfall: g.snowfall, weather: g.weather };
    Object.assign(g, SAVER);
  } else {
    // 2026-12-13'ten önce açılmış tasarrufta bitki uzaklığı, 2026-12-20'den önce kar yağışı, 2026-12-31'den önce hava yok: varsayılana
    Object.assign(g, { floraDist: 'far', snowfall: true, weather: 'high' }, g.saverPrev);
    g.saverPrev = null;
  }
}
/** Ekran kartı çökünce hafif çizim (glGuard.ts): pil tasarrufu ayarları. quiet: çiziciye uygulanmaz (sayfa yenilenecek). */
export function goLight(quiet: boolean): void {
  setBatterySaver(true);
  settings.graphics.auto = false;
  if (!quiet) {
    saveSettings();
    return;
  }
  try {
    localStorage.setItem(KEY, JSON.stringify(settings));
  } catch {
    /* depolama kapalı */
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
    /** Işık efektleri (yalnız Yüksek ve Ultra'da çizilir). */
    light: LightFx;
    /** Kare hızı göstergesi (sol altta). */
    showFps: boolean;
    /**
     * Kalite daha seçilmedi (yeni oyuncu): ilk harekâtın yükleme ekranında cihazın hızına göre bir kez ayarlanır (yalnız
     * bilgisayarda; telefon ve tablet Düşük başlar). Oyuncu kaliteyi seçince biter.
     */
    auto: boolean;
    /** Pil tasarrufu açıksa öncesindeki ayarlar; kapalıysa null. */
    saverPrev: SaverKeys | null;
    festive: boolean;
    xmasDecor: boolean;
    winter: boolean;
    /** Kış haritasında kar ara sıra yağar, diner (render/snowfall.ts; 2026-12-20). */
    snowfall: boolean;
    /** Hava olayları: değişen bulut ve ışık, yağmur, ıslaklık (render/weather.ts; 2026-12-31). */
    weather: WeatherFx;
  };
  /** Oyun: boş yolda otomatik 2× (autoFast.ts). */
  game: { autoFast: boolean };
}

const KEY = 'warsim.settings.v2';

/** Üç boyutlu ağaç ve bitkilerin görünmeye başladığı uzaklık: yarıçap çarpanı (2026-12-01; 2026-12-13'ten beri her kalitede). */
export type FloraDist = 'near' | 'far' | 'vfar';
/**
 * mul: Blender bitkilerinin çarpanı (Orta ve Yüksek); ring: 3B ağaç halkasının çarpanı (groundTrees.ts; ötesinde ağaçlar zemine
 * boyalı); shadow: gölgenin görüneceği uzaklık çarpanı (shadows.ts reach; bitki gölgesi de buna uyar).
 * 2026-12-02 (kullanıcı): seviyeler arası açıldı (eskiden 1 / 2 / 3,5), Çok uzak gerçekten uzak (6×), ayar gölgeyi de belirler.
 */
export const FLORA_DIST: Record<FloraDist, { mul: number; ring: number; shadow: number; name: string }> = {
  near: { mul: 0.6, ring: 0.65, shadow: 0.65, name: L('Yakın', 'Near') },
  far: { mul: 1.8, ring: 1, shadow: 1, name: L('Uzak', 'Far') },
  vfar: { mul: 6, ring: 1.7, shadow: 1.8, name: L('Çok uzak', 'Very far') },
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
    // Varsayılan düşük kalite: zayıf telefonda da akıcı açılır; bilgisayarda ilk harekâtta ölçülen hıza göre yükselir (auto)
    graphics: { quality: 'low', resolution: 'auto', dayCycle: true, clouds: true, shadows: true, floraDist: 'far', fps: '60', light: TOUCH ? 'off' : 'full', showFps: false, auto: true, saverPrev: null, festive: true, xmasDecor: true, winter: true, snowfall: true, weather: 'high' },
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
        quality: s.graphics?.quality && s.graphics.quality in QUALITY ? (TOUCH && s.graphics.quality === 'ultra' ? 'high' : s.graphics.quality) : d.graphics.quality,
        resolution: RESOLUTIONS.some((r) => r.id === s.graphics?.resolution) ? s.graphics!.resolution : d.graphics.resolution,
        dayCycle: typeof s.graphics?.dayCycle === 'boolean' ? s.graphics.dayCycle : d.graphics.dayCycle,
        clouds: typeof s.graphics?.clouds === 'boolean' ? s.graphics.clouds : d.graphics.clouds,
        shadows: typeof s.graphics?.shadows === 'boolean' ? s.graphics.shadows : d.graphics.shadows,
        // 2026-12-27'den önce açık/kapalı "bloom": açık olan bilgisayarda Tam'a, telefonda Sade'ye geçer
        light: s.graphics?.light && s.graphics.light in LIGHT_FX ? (s.graphics.light as LightFx)
          : typeof (s.graphics as { bloom?: boolean } | undefined)?.bloom === 'boolean'
            ? ((s.graphics as { bloom?: boolean }).bloom ? (TOUCH ? 'glow' : 'full') : 'off') : d.graphics.light,
        floraDist: s.graphics?.floraDist && s.graphics.floraDist in FLORA_DIST ? s.graphics.floraDist : d.graphics.floraDist,
        festive: typeof s.graphics?.festive === 'boolean' ? s.graphics.festive : d.graphics.festive,
        xmasDecor: typeof s.graphics?.xmasDecor === 'boolean' ? s.graphics.xmasDecor : d.graphics.xmasDecor,
        winter: typeof s.graphics?.winter === 'boolean' ? s.graphics.winter : d.graphics.winter,
        snowfall: typeof s.graphics?.snowfall === 'boolean' ? s.graphics.snowfall : d.graphics.snowfall,
        weather: s.graphics?.weather && s.graphics.weather in WEATHER_FX ? s.graphics.weather
          // Pil tasarrufu bu ayardan önce açılmışsa hava da kapalı (kapanınca varsayılan döner)
          : s.graphics?.saverPrev ? 'off' : d.graphics.weather,
        fps: FPS_CAPS.some((f) => f.id === s.graphics?.fps) ? s.graphics!.fps : d.graphics.fps,
        showFps: s.graphics?.showFps === true,
        // Alan yoksa eski oyuncu: kalitesine dokunulmaz
        auto: s.graphics?.auto === true,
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
    s.graphics.auto = false;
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

let detail = quality().models;
/**
 * Uçak, top ve lamba modellerinin şu an çizilen ayrıntısı (0 sade, 1 ayrıntılı). Oyun içinde kalite değişince yenileri arka planda
 * hazırlanana dek eskisi (gameRenderer.ts): modeller ve gölgelendiriciler ilk çizimde kurulsa oyun 1–2 sn donardı.
 */
export function modelDetail(): number {
  return detail;
}
export function setModelDetail(d: number): void {
  detail = d;
}

/**
 * Yeni oyuncu, ilk harekât: kalite cihazın ölçülen hızına göre (yalnız bilgisayar). Kalite değiştiyse true; çağıran uygular ve
 * kaydeder (game.ts, yükleme ekranı açıkken).
 */
export function pickQuality(): boolean {
  const g = settings.graphics;
  if (!g.auto || TOUCH || !device.quality || g.saverPrev) return false;
  g.auto = false;
  markQualityOffered();
  if (g.quality === device.quality) return false;
  g.quality = device.quality;
  return true;
}

/** Kalitenin sırası (öneriler: daha yüksek mi). */
export const QUALITY_RANK: Record<GraphicsQuality, number> = { low: 0, medium: 1, high: 2, ultra: 3 };

/** Seçilebilen kaliteler: Ultra yalnız bilgisayarda. */
export function qualityLevels(): GraphicsQuality[] {
  return (Object.keys(QUALITY) as GraphicsQuality[]).filter((q) => q !== 'ultra' || !TOUCH);
}

/** Kalite önerisi yapıldı mı (bir kez; gösterilince, kalite otomatik ya da elle seçilince yazılır). */
const UP_KEY = 'warsim.kaliteOneri';

/**
 * Düşük kalitede kalmış bilgisayar oyuncusuna önerilecek kalite (2026-12-13; yoksa null). Otomatik seçim (pickQuality) yalnız
 * yeni oyuncuya yapılıyor; ondan önce gelenler eski varsayılan Düşük'te kaldı. Cihaz ölçülmüş olmalı ve şimdikinden yüksek
 * kaliteyi kaldırmalı; telefonda, pil tasarrufunda ve öneri bir kez yapıldıysa yok. Akıcılığı çağıran denetler (game.ts).
 */
export function qualityUpOffer(): GraphicsQuality | null {
  const g = settings.graphics;
  if (TOUCH || g.auto || g.saverPrev || !device.quality || QUALITY_RANK[device.quality] <= QUALITY_RANK[g.quality]) return null;
  try {
    if (localStorage.getItem(UP_KEY)) return null;
  } catch {
    return null;
  }
  return device.quality;
}

/** Kalite önerisi bir daha yapılmasın. */
export function markQualityOffered(): void {
  try {
    localStorage.setItem(UP_KEY, '1');
  } catch {
    /* depolama kapalı: öneri yine açılışta bir kez */
  }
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
