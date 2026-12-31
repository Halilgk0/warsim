// Ayarlar penceresi (2026-11-20, çelik tema): başlık sacında sekmeler, altta koyu kuyuda gruplanmış satırlar. Her satırda
// solda simge plakası, ad, kısa açıklama ve sağda denetim (anahtar, bölümlü seçici ya da kaydırıcı). Açık satır yeşilden
// siyaha, kapalı satır soğuk gri. Kaliteye bağlı seçenekler (bulut, güneş gölgesi, ışık efektleri) o kalitede yoksa soluk ve kilitli.
// Takılma önerisiyle açılınca (perfWatch.ts) önerilen seçenek işaretli. Ayarların kendisi settings.ts.

import {
  FLORA_DIST, FPS_CAPS, INFO_FIELDS, LIGHT_FX, LOG_CATEGORIES, MAP_LAYERS, QUALITY, RESOLUTIONS, SOUND_LEVELS, WEATHER_FX, device, dropBatterySaver, markQualityOffered,
  qualityLevels, setBatterySaver, settings, weatherAllowed, weatherLevel, type FloraDist, type FpsCap, type GraphicsQuality, type InfoField, type LightFx, type MapLayer, type Resolution,
  type SoundLevel, type WeatherFx,
} from './settings';
import type { LogCategory } from '../sim/world';
import type { PerfHint } from '../perfWatch';
import { clearGlGuard } from '../glGuard';
import { L } from '../i18n';
import { LOOKS } from '../edition';
import { RICH } from '../platform';
import { winterOn, xmasSeason } from './xmas';

export type SettingsTab = 'grafik' | 'ses' | 'harita' | 'panel' | 'oyun';

export const SETTINGS_TABS: { id: SettingsTab; name: string }[] = [
  { id: 'grafik', name: L('Grafik', 'Graphics') },
  { id: 'ses', name: L('Ses', 'Sound') },
  { id: 'harita', name: L('Harita', 'Map') },
  { id: 'panel', name: L('Bilgi paneli', 'Info panel') },
  { id: 'oyun', name: L('Oyun', 'Game') },
];

/** Kalite basamağının oyuncuya kısa anlatımı. */
const QUALITY_DESC: Record<GraphicsQuality, string> = {
  low: L('Sade uçak ve top modelleri, bulut yok. Zemin ve deniz her kalitede ayrıntılı.', 'Simple aircraft and gun models, no clouds. Ground and sea are detailed at every quality.'),
  medium: L('Dokulu uçak ve toplar, ayrıntılı ağaçlar, az bulut; zemin daha net.', 'Textured aircraft and guns, detailed trees, a few clouds; sharper ground.'),
  high: L('Ortadakilere ek olarak tam bulut, yakından güneş gölgesi, parlama, ışık huzmeleri ve sabah pusu; zemin en net, ağaç ve köyler daha uzakta.', 'On top of Medium: full clouds, sun shadows up close, glow, light rays and morning mist; the sharpest ground, trees and villages farther out.'),
  ultra: L('Yalnız bilgisayarda. Yüksek kaliteye ek olarak ağaç, köy ve ayrıntılı modeller daha uzakta, gölge daha keskin ve daha uzağa düşer, zemin daha net, daha çok duman. '
    + (RICH ? 'Uygulamada bazı uçaklar yakından 4K dokuyla çizilir (gerekince iner); ' : 'İndirilen dosyalar aynı; ') + 'güçlü ekran kartı ister.',
    'Computer only. On top of High: trees, villages and detailed models farther out, sharper shadows that reach farther, a crisper ground and more smoke. '
    + (RICH ? 'In the app some aircraft use 4K textures up close (downloaded when needed); ' : 'Same downloads; ') + 'needs a strong graphics card.'),
};
/** Işık efektleri basamağının kısa anlatımı. */
const LIGHT_DESC: Record<LightFx, string> = {
  off: L('Parlama, ışık huzmesi ve sabah pusu yok', 'No glow, light rays or morning mist'),
  glow: L('Güneş, ateş, patlamalar, lambalar ve parlak metal çevresine hafifçe ışır', 'The sun, fire, explosions, lamps and shiny metal glow softly around them'),
  full: L('Parlamaya ek olarak bulutların arasından inen ışık huzmeleri ve sabahları vadilerde pus', 'On top of the glow: rays of light coming down between the clouds and morning mist in the valleys'),
};
/** Hava olayları basamağının kısa anlatımı (çizilen basamağın: kalite üstünü çizdirmez). */
const WEATHER_DESC: Record<WeatherFx, string> = {
  off: L('Gök her yerde ve her zaman aynı; yağmur yok', 'The sky is the same everywhere, all the time; no rain'),
  simple: L('Bulutlar ve güneş yerden yere, zamanla değişir; koyu bulutların altında ince yağmur yağar', 'Clouds and sunlight change from place to place and over time; fine rain falls under the dark clouds'),
  medium: L('Sadeye ek olarak zemin, pist ve yapılar ıslanır, su birikintileri oluşur, damlaların çarptığı görülür', 'On top of Simple: ground, runway and buildings get wet, puddles form and you see the drops hit'),
  high: L('Ortaya ek olarak uçaklardan, toplardan ve binalardan su akar, damlalar modellere çarpar, uzakta yağmur perdeleri görünür',
    'On top of Medium: water runs down aircraft, guns and buildings, drops hit the models and curtains of rain show in the distance'),
};
/** Seçici düğmelerinin alt yazısı. */
const QUALITY_SUB: Record<GraphicsQuality, string> = { low: L('akıcı', 'smooth'), medium: L('dengeli', 'balanced'), high: L('en ayrıntılı', 'most detail'), ultra: L('güçlü bilgisayar', 'strong PC') };
const FLORA_SUB: Record<FloraDist, string> = { near: L('hızlı', 'faster'), far: L('dengeli', 'balanced'), vfar: L('güçlü cihaz', 'strong device') };
const RES_SUB: Record<Resolution, string> = { auto: L('kareye göre', 'adapts'), '1': L('en keskin', 'sharpest'), '0.75': L('hızlı', 'faster'), '0.5': L('en hızlı', 'fastest') };

/** Satır simgeleri (24 × 24, çizgi). */
const ICONS: Record<string, string> = {
  quality: '<path d="M12 3l9 4.5-9 4.5-9-4.5z"/><path d="M3 12l9 4.5 9-4.5"/><path d="M3 16.5l9 4.5 9-4.5"/>',
  saver: '<path d="M3 8h15v8H3z"/><path d="M18 10.5h2.5v3H18"/><path d="M10.5 9.5l-2 3h3l-2 3"/>',
  fps: '<circle cx="12" cy="13" r="8"/><path d="M12 13l4-4"/><path d="M10 3h4"/>',
  showFps: '<path d="M4.2 18a9 9 0 1 1 15.6 0"/><path d="M12 14l4-5"/><circle cx="12" cy="14" r="1.2"/>',
  resolution: '<path d="M4 4h16v16H4z"/><path d="M4 9.3h16M4 14.7h16M9.3 4v16M14.7 4v16"/>',
  flora: '<path d="M12 21v-8"/><path d="M12 13c0-3.5 2.5-6 6-6 0 3.5-2.5 6-6 6z"/><path d="M12 15c0-3-2.2-5-5-5 0 3 2.2 5 5 5z"/><path d="M8 21h8"/>',
  dayCycle: '<circle cx="12" cy="12" r="4.5"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
  clouds: '<path d="M7 18h10.5a3.8 3.8 0 0 0 .4-7.6A6 6 0 0 0 6.4 11.6 3.2 3.2 0 0 0 7 18z"/>',
  shadows: '<path d="M7 4h5v14H7z"/><path d="M3 20h18"/><path d="M12 18l8 2"/><path d="M16 4l2-2"/>',
  // Bulut ve altında düşen kar taneleri
  snowfall: '<path d="M7 13.5h10.5a3.6 3.6 0 0 0 .4-7.2A5.7 5.7 0 0 0 6.5 7.4 3 3 0 0 0 7 13.5z"/><path d="M8 16.6v.1M12 17.6v.1M16 16.6v.1M10 20.4v.1M14 20.4v.1" stroke-width="2.4" stroke-linecap="round"/>',
  // Bulut ve altında eğik yağmur çizgileri
  weather: '<path d="M7 13.5h10.5a3.6 3.6 0 0 0 .4-7.2A5.7 5.7 0 0 0 6.5 7.4 3 3 0 0 0 7 13.5z"/><path d="M8.6 16.2l-1.3 4M12.6 16.2l-1.3 4M16.6 16.2l-1.3 4"/>',
  // Dört kollu ışıltı ve küçüğü
  bloom: '<path d="M10.5 3.5c.7 4.4 2.1 5.8 6.5 6.5-4.4.7-5.8 2.1-6.5 6.5-.7-4.4-2.1-5.8-6.5-6.5 4.4-.7 5.8-2.1 6.5-6.5z"/><path d="M18 15.5c.3 1.9.9 2.5 2.8 2.8-1.9.3-2.5.9-2.8 2.8-.3-1.9-.9-2.5-2.8-2.8 1.9-.3 2.5-.9 2.8-2.8z"/>',
  scenery: '<path d="M12 3l6 8.5h-3.5l4.5 6H5l4.5-6H6z"/><path d="M12 17.5V21"/>',
  effects: '<path d="M12 3c1.5 3.5 6 5.5 6 11a6 6 0 0 1-12 0c0-2.8 1.6-4.6 3-6.5.8 1.6 1.6 2.6 3 2.8-.3-2.6-.8-4.6 0-7.3z"/>',
  muted: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 9l5 6M22 9l-5 6"/>',
  master: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/>',
  world: '<path d="M12 2.5l1.8 5.4 5.2-2.6-2.6 5.2 5.4 1.8-5.4 1.8 2.6 5.2-5.2-2.6L12 21.5l-1.8-5.4L5 18.7l2.6-5.2L2.2 11.7l5.4-1.8L5 4.7l5.2 2.6z"/>',
  alerts: '<path d="M6 17h12l-1.6-2.2V11a4.4 4.4 0 0 0-8.8 0v3.8z"/><path d="M10 20h4"/>',
  ui: '<path d="M9 13V5.5a1.5 1.5 0 0 1 3 0V12"/><path d="M12 11.5a1.5 1.5 0 0 1 3 0V13"/><path d="M15 12.5a1.5 1.5 0 0 1 3 0V16a5.5 5.5 0 0 1-5.5 5.5H12a5 5 0 0 1-4-2l-2.8-3.7a1.5 1.5 0 0 1 2.3-1.9L9 15.5"/>',
  labels: '<path d="M3.5 11.5V4h7.5l9.5 9.5-7.5 7.5z"/><circle cx="7.8" cy="8.3" r="1.2"/>',
  buildingLabels: '<path d="M4 20V9l8-5 8 5v11z"/><path d="M9 20v-6h6v6"/>',
  icons: '<path d="M12 3l7 18-7-4.2L5 21z"/>',
  trails: '<path d="M3 19c4.5 0 4.5-7 9-7s4.5-7 9-7" stroke-dasharray="2.5 2.5"/><path d="M19 3l2 2-2 2"/>',
  dropLines: '<path d="M7 4.5l5 3.5 5-3.5"/><path d="M12 8v11" stroke-dasharray="2 2"/><path d="M7 20h10"/>',
  shadows_ac: '<path d="M12 3.5l5 8H7z"/><ellipse cx="12" cy="18.5" rx="7" ry="2"/>',
  tracers: '<path d="M3.5 20.5L20.5 3.5" stroke-dasharray="4.5 3"/><circle cx="20" cy="4" r="1.3"/>',
  tracerScale: '<path d="M4 6h16" stroke-width="1"/><path d="M4 12h16" stroke-width="2.2"/><path d="M4 18h16" stroke-width="3.6"/>',
  routes: '<circle cx="5" cy="18.5" r="2"/><circle cx="19" cy="5.5" r="2"/><path d="M7 18.5h6a3.3 3.3 0 0 0 0-6.5h-2a3.3 3.3 0 0 1 0-6.5h6"/>',
  lockCone: '<path d="M3 12L16 5.5v13z"/><ellipse cx="16" cy="12" rx="2.2" ry="6.5"/><path d="M20.5 9.5v5M18.5 12h4"/>',
  aaRanges: '<circle cx="12" cy="12" r="2"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="9.5" stroke-dasharray="3 2.5"/>',
  radarCoverage: '<circle cx="12" cy="12" r="9"/><path d="M12 12l6.5-6.2"/><path d="M12 3a9 9 0 0 1 6.5 2.8"/><circle cx="12" cy="12" r="1.2"/>',
  radarAgl: '<path d="M12 4v13"/><path d="M8 8l4-4 4 4"/><path d="M4 20h16"/>',
  contacts: '<path d="M12 4l6 8-6 8-6-8z"/><path d="M12 9.5v5"/>',
  fogOfWar: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/><path d="M4 4l16 16"/>',
  autoFast: '<path d="M3 6.5l8 5.5-8 5.5z"/><path d="M13 6.5l8 5.5-8 5.5z"/>',
  festive: '<path d="M12 2.8l1.2 2.4 2.6.4-1.9 1.8.5 2.6-2.4-1.2-2.4 1.2.5-2.6-1.9-1.8 2.6-.4z"/><path d="M12 9.5L7 15.5h3l-4.5 5h13L14 15.5h3z"/>',
  // Sarkan tel ve üç ampul (ui/xmas.ts)
  xmasDecor: '<path d="M2.5 6c3 3.6 6.2 5.2 9.5 5.2S18.5 9.6 21.5 6"/><path d="M6.6 9.4v1.6M12 11.2v1.6M17.4 9.4v1.6"/><path d="M6.6 11c-1.4 0-1.9 1.2-1.9 2.2 0 1.5 1.2 3 1.9 3s1.9-1.5 1.9-3c0-1-.5-2.2-1.9-2.2zM12 12.8c-1.4 0-1.9 1.2-1.9 2.2 0 1.5 1.2 3 1.9 3s1.9-1.5 1.9-3c0-1-.5-2.2-1.9-2.2zM17.4 11c-1.4 0-1.9 1.2-1.9 2.2 0 1.5 1.2 3 1.9 3s1.9-1.5 1.9-3c0-1-.5-2.2-1.9-2.2z"/>',
  // Kar tanesi (kış haritası)
  winter: '<path d="M12 2.5v19M3.8 7.25l16.4 9.5M3.8 16.75l16.4-9.5"/><path d="M9.6 4.1L12 6.2l2.4-2.1M9.6 19.9l2.4-2.1 2.4 2.1M4.3 10.6l3.1-.6-1-3M19.7 13.4l-3.1.6 1 3M4.3 13.4l3.1.6-1 3M19.7 10.6l-3.1-.6 1-3"/>',
};

const icon = (id: string) => `<span class="st-ic" aria-hidden="true"><svg viewBox="0 0 24 24">${ICONS[id] ?? ''}</svg></span>`;
const text = (name: string, desc?: string) => `<span class="st-t"><b>${name}</b>${desc ? `<small>${desc}</small>` : ''}</span>`;
const head = (name: string) => `<h3 class="st-h">${name}</h3>`;

/** Takılma önerisi: işaretlenecek denetim. */
let hint: PerfHint | null = null;
const recSeg = (set: string, v: string) => !!hint && hint.set === set && hint.v === v;
const recRow = (set: string, k: string | null) => !!hint && hint.set === set && (hint.k ?? null) === k;
const recTag = () => `<em class="st-rec">${L('önerilen', 'suggested')}</em>`;

/** Anahtarlı satır: satırın her yerine dokunmak değiştirir. ic: simge (yoksa simgesiz sık satır). */
function sw(set: string, k: string | null, on: boolean, name: string, desc?: string, ic?: string, off = false): string {
  const rec = recRow(set, k);
  return `<label class="st-row${off ? ' dis' : ''}${rec ? ' rec' : ''}">${ic ? icon(ic) : ''}${text(name, desc)}${rec ? recTag() : ''}<input type="checkbox" class="sw" data-set="${set}"${k ? ` data-k="${k}"` : ''}${on && !off ? ' checked' : ''}${off ? ' disabled' : ''}></label>`;
}

/** Bölümlü seçici satırı; seçeneklerin alt yazısı olabilir. off: kilitli (seçenekte: yalnız o seçilemez). */
function seg(set: string, cur: string, opts: { v: string; name: string; sub?: string; off?: boolean }[], name: string, desc: string, ic: string, off = false): string {
  return `<div class="st-row st-pick${off ? ' dis' : ''}">${icon(ic)}${text(name, desc)}<div class="st-seg${opts.some((o) => o.sub) ? ' two' : ''}">${opts.map((o) =>
    `<button class="${o.v === cur && !off ? 'active' : ''}${recSeg(set, o.v) ? ' rec' : ''}" data-act="sset" data-set="${set}" data-v="${o.v}"${off || o.off ? ' disabled' : ''}><b>${o.name}</b>${o.sub ? `<small>${o.sub}</small>` : ''}${recSeg(set, o.v) ? recTag() : ''}</button>`).join('')}</div></div>`;
}

/** Kaydırıcı satırı; değer yanında. */
function range(set: string, k: string | null, v: number, min: number, max: number, step: number, shown: string, name: string, desc: string | undefined, ic: string): string {
  return `<div class="st-row">${icon(ic)}${text(name, desc)}<span class="st-rng"><input type="range" min="${min}" max="${max}" step="${step}" value="${v}" data-set="${set}"${k ? ` data-k="${k}"` : ''}><b>${shown}</b></span></div>`;
}

const layer = (id: MapLayer) => MAP_LAYERS.find((l) => l.id === id)!;
const mapRow = (id: MapLayer, ic: string = id) => sw('map', id, settings.map[id], layer(id).name, layer(id).desc || undefined, ic);

/** Hava olayları: kalitenin çizmediği basamaklar seçilemez, çizilen basamak seçili görünür. */
function weatherRow(): string {
  const ids = Object.keys(WEATHER_FX) as WeatherFx[];
  const cur = ids[weatherLevel()];
  const capped = ids.some((v) => !weatherAllowed(v));
  return seg('weather', cur, ids.map((v) => ({ v, ...WEATHER_FX[v], off: !weatherAllowed(v) })), L('Hava olayları', 'Weather'),
    `${WEATHER_DESC[cur]}${cur === 'off' ? '' : xmasSeason() ? L('. Kış etkinliği sürerken yalnız sandbox modunda, mevsim Yaz seçilince', '. While the winter event is on: only in sandbox mode, with the season set to Summer') : winterOn() ? L('. Kış haritasında yok', '. Not on the winter map') : ''}`
    + (capped ? L('. Daha ayrıntılısı için kaliteyi yükselt', '. Raise the quality for more detail') : '') + '.', 'weather');
}

function graphics(): string {
  const g = settings.graphics;
  const q = QUALITY[g.quality];
  // Cihaza önerilen kalite (ölçülen hızdan); takılma önerisiyle açıldıysa onun işareti yeter
  const best = hint?.set === 'quality' ? null : device.quality;
  return [
    head(L('Görüntü', 'Image')),
    sw('saver', null, !!g.saverPrev, L('Pil tasarrufu', 'Battery saver'),
      L('Tek dokunuşla en hafif ayarlar: Düşük kalite, %75 çözünürlük, 30 kare/sn, yakın ağaçlar. Kapatınca önceki ayarların döner.',
        'One tap for the lightest settings: Low quality, 75% resolution, 30 fps, trees only up close. Turning it off brings your previous settings back.'), 'saver'),
    seg('quality', g.quality, qualityLevels().map((v) => ({ v, name: QUALITY[v].name, sub: v === best ? L('önerilen', 'suggested') : QUALITY_SUB[v] })), L('Kalite', 'Quality'),
      `${QUALITY_DESC[g.quality]}${best && best !== g.quality ? ` ${L('Bu cihaz için önerilen', 'Suggested for this device')}: ${QUALITY[best].name}.` : ''}`, 'quality'),
    seg('resolution', g.resolution, RESOLUTIONS.map((r) => ({ v: r.id, name: r.name, sub: RES_SUB[r.id] })), L('Çözünürlük', 'Resolution'),
      L('Ekranın kaç pikselinin çizileceği. Otomatik: kare hızı düşünce görüntü biraz yumuşar, rahatlayınca yine netleşir.', 'How many of the screen’s pixels are drawn. Auto: the image softens slightly when the frame rate drops and sharpens again when there is room.'), 'resolution'),
    seg('fps', g.fps, FPS_CAPS.map((f) => ({ v: f.id, name: f.name, sub: f.sub })), L('Kare hızı sınırı', 'Frame rate limit'),
      L('Saniyede en çok kaç kare çizileceği. 30 telefonun pilini ve ısınmasını belirgin azaltır.', 'The most frames drawn per second. 30 noticeably cuts battery use and heat on phones.'), 'fps'),
    sw('showFps', null, g.showFps, L('Kare hızını göster', 'Show the frame rate'),
      L('Oyunda sol altta; otomatik çözünürlük görüntüyü yumuşattıysa oranı da yazar', 'At the bottom left in game; also shows the resolution when Auto has lowered it'), 'showFps'),
    head(L('Gökyüzü ve ışık', 'Sky and light')),
    sw('dayCycle', null, g.dayCycle, L('Gün döngüsü', 'Day cycle'), L('Oyunda 48 dakikada bir gün; kapalıyken hep gündüz', 'One day every 48 minutes in game; always daytime when off'), 'dayCycle'),
    sw('clouds', null, g.clouds, L('Bulutlar', 'Clouds'),
      q.clouds ? L('Uzaktan bakınca söner', 'They fade when zoomed out') : L('Düşük kalitede yok', 'Not on Low quality'), 'clouds', !q.clouds),
    weatherRow(),
    sw('shadows', null, g.shadows, L('Güneş gölgesi', 'Sun shadows'),
      q.shadows ? L('Yakından bakınca binalar, park eden uçaklar ve ağaçlar birbirinin üstüne de gölge düşürür', 'Up close, buildings, parked aircraft and trees also cast shadows on each other') : L('Yalnız Yüksek kalitede', 'High quality only'), 'shadows', !q.shadows),
    seg('light', g.light, (Object.keys(LIGHT_FX) as LightFx[]).map((v) => ({ v, name: LIGHT_FX[v].name, sub: LIGHT_FX[v].sub })), L('Işık efektleri', 'Light effects'),
      !device.hdr ? L('Bu cihazda yok', 'Not available on this device')
        : q.bloom ? LIGHT_DESC[g.light]
          : L('Yalnız Yüksek ve Ultra kalitede', 'High and Ultra quality only'), 'bloom', !q.bloom || !device.hdr),
    head(L('Sahne', 'Scene')),
    mapRow('scenery'),
    seg('floraDist', g.floraDist, (Object.keys(FLORA_DIST) as FloraDist[]).map((v) => ({ v, name: FLORA_DIST[v].name, sub: FLORA_SUB[v] })), L('Ağaç ve bitki uzaklığı', 'Tree and plant distance'),
      L('Ağaç, çalı ve gölgelerin ne kadar uzağa dek üç boyutlu çizileceği; ötesi zemine boyalı görünür', 'How far trees, shrubs and shadows are drawn in 3D; beyond that they are painted on the ground'), 'flora'),
    mapRow('effects'),
    LOOKS ? sw('festive', null, g.festive, L('Uçak görünümleri', 'Aircraft looks'),
      L('Özelleştirmede seçtiğin boyalar, süsler, ışıklar ve kar kendi uçaklarında görünür', 'The paints, ornaments, lights and snow you pick in Customise appear on your own aircraft'), 'festive') : '',
    sw('xmasDecor', null, g.xmasDecor, L('Yılbaşı süsleri', 'Holiday decorations'),
      xmasSeason()
        ? L('Menülerde ve pencerelerde ışık zinciri ve şeker çubuğu şeritleri; ana menüde ve duraklatmada kar yağar (pil tasarrufunda yağmaz)', 'String lights and candy-cane stripes in menus and windows; snow falls in the main menu and the pause menu (not in battery saver)')
        : L('Yalnız 1 Aralık – 15 Ocak arası', 'Only from 1 December to 15 January'), 'xmasDecor', !xmasSeason()),
    sw('winter', null, g.winter, L('Kış haritası', 'Winter map'),
      xmasSeason()
        ? L('Haritanın her yerinde kar; evlerde yılbaşı ışıkları ve çelenkler, kasabada yılbaşı ağacı, hava üssünde küçük bir panayır', 'Snow across the whole map; holiday lights and wreaths on houses, a Christmas tree in town and a small fair at the airbase')
        : L('Yalnız 1 Aralık – 15 Ocak arası', 'Only from 1 December to 15 January'), 'winter', !xmasSeason()),
    sw('snowfall', null, g.snowfall, L('Kar yağışı', 'Snowfall'),
      winterOn()
        ? L('Kış haritasında kar ara sıra yağar, sonra diner; yağarken gök kapanır. Uzaktan bakınca söner.', 'On the winter map snow falls now and then, then stops; the sky turns grey while it snows. It fades when zoomed out.')
        : L('Yalnız kış haritasında', 'Winter map only'), 'snowfall', !winterOn()),
    `<p class="st-note">${L('Telefon ısınır ya da takılırsa önce kaliteyi, sonra çözünürlüğü düşür. Oyun takıldığını fark ederse kendisi de önerir.', 'If your phone gets hot or stutters, lower the quality first, then the resolution. The game also suggests it when it notices stutter.')}</p>`,
  ].join('');
}

function soundTab(): string {
  const lv = (id: SoundLevel) => settings.sound[id];
  return [
    sw('muted', null, settings.sound.muted, L('Sessiz', 'Mute'), L('N tuşu ya da üst çubuktaki hoparlör', 'N key or the speaker in the top bar'), 'muted'),
    head(L('Düzeyler', 'Levels')),
    ...SOUND_LEVELS.map((l) => range('sound', l.id, lv(l.id), 0, 1, 0.05, String(Math.round(lv(l.id) * 100)), l.name, l.desc || undefined, l.id)),
    `<p class="st-note">${L(
      'Seslerin hepsi gerçek kayıt; künyesi Haberler → “Sesler geldi”de. Telefonun sessiz düğmesi açıksa ses gelmeyebilir.',
      'Every sound is a real recording; credits are in News → “Sounds are here”. With the phone’s silent switch on, you may hear nothing.',
    )}</p>`,
  ].join('');
}

function mapTab(): string {
  return [
    head(L('Uçaklar', 'Aircraft')),
    mapRow('labels'), mapRow('buildingLabels'), mapRow('icons'), mapRow('trails'), mapRow('dropLines'), mapRow('shadows', 'shadows_ac'),
    head(L('Mermiler', 'Rounds')),
    mapRow('tracers'),
    range('tracerScale', null, settings.tracerScale, 0.4, 2.5, 0.1, `${settings.tracerScale.toFixed(1)}×`, L('Mermi izi kalınlığı', 'Tracer thickness'),
      L('Uzaktan görmek için kalınlaştır', 'Thicken to see them from afar'), 'tracerScale'),
    head(L('Görev ve savunma', 'Missions and defence')),
    mapRow('routes'), mapRow('lockCone'), mapRow('aaRanges'), mapRow('radarCoverage'),
    seg('radarAgl', String(settings.radarAgl), [100, 200, 300, 600, 1500, 3000].map((v) => ({ v: String(v), name: `${v}` })),
      L('Radar kapsama yüksekliği (m)', 'Radar coverage height (m)'), L('Kapsama bu yükseklikte uçan uçağa göre çizilir; alçakta radar az görür', 'Coverage is drawn for an aircraft at this height; radar sees little down low'), 'radarAgl'),
    mapRow('contacts'), mapRow('fogOfWar'),
  ].join('');
}

/** Sık ızgara: simgesiz, açıklamalı anahtarlar. */
const grid = (rows: string[]) => `<div class="st-grid">${rows.join('')}</div>`;
const field = (id: InfoField) => {
  const f = INFO_FIELDS.find((x) => x.id === id)!;
  return sw('info', id, settings.info[id], f.name, f.desc);
};

function panelTab(): string {
  return `<p class="st-note top">${L('Seçili uçağın bilgi panelinde görünecek satırlar. Kapattığın satır panelde yer kaplamaz.', 'The lines shown in the selected aircraft’s info panel. Lines you turn off take no space.')}</p>
    ${head(L('Kimlik ve görev', 'Identity and mission'))}${grid((['flight', 'mission', 'status', 'pilot', 'kills'] as InfoField[]).map(field))}
    ${head(L('Uçuş', 'Flight'))}${grid((['speed', 'alt', 'agl', 'g', 'heading', 'attitude', 'throttle'] as InfoField[]).map(field))}
    ${head(L('Yük ve hasar', 'Load and damage'))}${grid((['fuel', 'mass', 'ammo', 'stores', 'damage'] as InfoField[]).map(field))}`;
}

function gameTab(): string {
  return sw('autoFast', null, settings.game.autoFast, L('Boş yolda otomatik 2×', 'Automatic 2× on the open road'), L(
    '1× seçiliyken kolların yalnız yoldaysa oyun 2× akar; çatışma, görev, kalkış ve inişte 1×',
    'While 1× is selected and your flights are only travelling, the game runs at 2×; 1× in combat, missions, takeoff and landing',
  ), 'autoFast') + head(L('Olay günlüğü', 'Event log'))
    + `<p class="st-note top">${L('Sol paneldeki günlükte görünecek olaylar.', 'The events shown in the log on the left panel.')}</p>`
    + grid(LOG_CATEGORIES.map((c) => sw('log', c.id as LogCategory, settings.log[c.id], c.name, c.desc)));
}

/** Pencerenin gövdesi: sekmeler (başlık sacında) ve seçili sekmenin satırları. rec: takılma önerisi (işaretlenir). */
export function settingsBody(tab: SettingsTab, rec: PerfHint | null = null): string {
  hint = rec;
  const tabs = `<div class="rtabs st-tabs">${SETTINGS_TABS.map((t) =>
    `<button class="${t.id === tab ? 'active' : ''}" data-act="stab" data-tab="${t.id}"><b>${t.name}</b></button>`).join('')}</div>`;
  const body = tab === 'grafik' ? graphics() : tab === 'ses' ? soundTab() : tab === 'harita' ? mapTab() : tab === 'panel' ? panelTab() : gameTab();
  hint = null;
  return `${tabs}<div class="st-list">${body}</div>`;
}

/**
 * Ayarı uygula (kaydetmez). set: data-set, k: data-k, v: kutuda işaret, kaydırıcı ve seçicide değer. Dönüş: pencere
 * yeniden çizilmeli mi (bağımlı satırlar değişir).
 */
export function applySetting(set: string, k: string | undefined, v: string | boolean): boolean {
  const on = v === true;
  if (set === 'map') settings.map[k as MapLayer] = on;
  else if (set === 'info') settings.info[k as InfoField] = on;
  else if (set === 'log') settings.log[k as LogCategory] = on;
  else if (set === 'radarAgl') settings.radarAgl = Number(v);
  else if (set === 'tracerScale') settings.tracerScale = Number(v);
  else if (set === 'saver') {
    setBatterySaver(on);
    if (!on) clearGlGuard();
    return true;
  } else if (set === 'quality') {
    dropBatterySaver();
    settings.graphics.quality = v as GraphicsQuality;
    settings.graphics.auto = false;
    // Hafif çizimden (glGuard.ts) oyuncu kendisi çıkıyor
    if (v !== 'low') clearGlGuard();
    // Elle seçen oyuncuya kalite önerisi yapılmaz (game.ts offerQualityUp)
    markQualityOffered();
    return true;
  } else if (set === 'resolution') {
    dropBatterySaver();
    settings.graphics.resolution = v as Resolution;
  } else if (set === 'fps') {
    dropBatterySaver();
    settings.graphics.fps = v as FpsCap;
  }
  else if (set === 'floraDist') {
    dropBatterySaver();
    settings.graphics.floraDist = v as FloraDist;
  } else if (set === 'showFps') settings.graphics.showFps = on;
  else if (set === 'dayCycle') settings.graphics.dayCycle = on;
  else if (set === 'clouds') {
    dropBatterySaver();
    settings.graphics.clouds = on;
  } else if (set === 'weather') {
    dropBatterySaver();
    settings.graphics.weather = v as WeatherFx;
  } else if (set === 'shadows') {
    dropBatterySaver();
    settings.graphics.shadows = on;
  } else if (set === 'light') settings.graphics.light = v as LightFx;
  else if (set === 'festive') settings.graphics.festive = on;
  else if (set === 'xmasDecor') settings.graphics.xmasDecor = on;
  else if (set === 'winter') settings.graphics.winter = on;
  else if (set === 'snowfall') {
    dropBatterySaver();
    settings.graphics.snowfall = on;
  }
  else if (set === 'autoFast') settings.game.autoFast = on;
  else if (set === 'muted') settings.sound.muted = on;
  else if (set === 'sound') settings.sound[k as SoundLevel] = Number(v);
  return set === 'radarAgl' || set === 'resolution' || set === 'floraDist' || set === 'fps' || set === 'clouds' || set === 'shadows' || set === 'light' || set === 'winter' || set === 'snowfall' || set === 'weather';
}
