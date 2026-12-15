// Yılbaşı süsleri (2026-12-10, kullanıcı isteği: ana menüye, duraklatma menüsüne, alt menülere, profile ve ayarlara yılbaşı
// süsü; tasarım değişmesin, hava katsın). Yalnız erken erişimde, 1 Aralık – 15 Ocak arası ve Ayarlar → Grafik → "Yılbaşı süsleri"
// açıkken <html> `xmas` sınıfını alır; görünüm style.css sonundaki "Yılbaşı süsleri" bölümünde:
// - kartların ve çelik pencerelerin ikaz şeritleri şeker çubuğu olur (Özelleştirme penceresindeki gibi);
// - kartların üst şeridinden (XM_LIGHTS) ya da başlık sacının altından (XM_LIGHTS_HEAD) ışık zinciri sarkar, ampullerin yarısı
//   yavaşça söner (zincir başına tek animasyon, yalnız opaklık);
// - ana menüde ve duraklatmada kartların arkasında kar yağar (attachSnow, buildSnow: az sayıda öbek, yalnız transform; menü
//   gizliyken hiç çalışmaz);
// - "Oyuna başla" ve "Devam et"in üstünde kar, logoda ve profildeki baş harfte Noel Baba şapkası.
// Öğeler şablonlarda hep durur, sınıf yoksa görünmez: ayar değişince yeniden çizim gerekmez. Ana sürümde öğeler boş.
// "Hareketi azalt" açık cihazda kar yağmaz, ampuller sönmez.

import { EARLY } from '../edition';
import { onSettingsChange, settings } from './settings';

/** Kartın üst şeridinden sarkan ışık zinciri: kartın ilk öğesi (kart position: relative). */
export const XM_LIGHTS = EARLY ? '<i class="xm-lights" aria-hidden="true"></i>' : '';
/** Başlık sacının altından sarkan ışık zinciri: başlığın son öğesi (çelik pencereler, haberler, öğretici). */
export const XM_LIGHTS_HEAD = EARLY ? '<i class="xm-lights hd" aria-hidden="true"></i>' : '';

/** Süs mevsimi: 1 Aralık – 15 Ocak (cihazın saati). */
export function xmasSeason(d = new Date()): boolean {
  const m = d.getMonth();
  return m === 11 || (m === 0 && d.getDate() <= 15);
}

/** Süsler şu an görünüyor mu. */
export function xmasOn(): boolean {
  return EARLY && settings.graphics.xmasDecor && xmasSeason();
}

let seasonAt = -1e9;
let seasonNow = false;
/** Sandbox maçının mevsimi (2026-12-14): takvimi ve ayarı ezer; null takvime göre. game.ts attachWorld her dünyada koyar. */
let forced: 'winter' | 'summer' | null = null;

export function forceSeason(s: 'winter' | 'summer' | null | undefined): void {
  forced = EARLY ? s ?? null : null;
}

/**
 * Kış haritası (karlı harita ve süslü binalar) şu an açık mı. Yapı görünümleri her karede sorar: mevsim dakikada bir
 * yeniden hesaplanır (her çağrıda Date kurulmasın). Sandbox maçında seçilen mevsim tarihten bağımsızdır.
 */
export function winterOn(): boolean {
  if (forced) return forced === 'winter';
  if (!EARLY || !settings.graphics.winter) return false;
  const t = performance.now();
  if (t - seasonAt > 60000) {
    seasonAt = t;
    seasonNow = xmasSeason();
  }
  return seasonNow;
}

/** Açılışta bir kez: sınıfı koyar, ayar değişince günceller. */
export function initXmas(): void {
  if (!EARLY) return;
  const root = document.documentElement.classList;
  const apply = () => {
    root.toggle('xmas', xmasOn());
    // Pil tasarrufunda süsler durgun: kar yağmaz, ampuller sönmez. Oyun 30 kare/sn sınırında da her ekran tazelemesinde kare
    // ister (game.ts loop), CSS animasyonları o hızda örneklenirdi.
    root.toggle('xmas-still', !!settings.graphics.saverPrev);
  };
  apply();
  onSettingsChange(apply);
}

/** Kar öbeği: d düşüş süresi (sn), p evre (0–1). */
interface Clump { d: number; p: number }

let snow: HTMLElement | null = null;
let clumps: Clump[] = [];

/**
 * Üç derinlikte kar: uzaktakiler küçük, soluk ve yavaş. Oyun her karede çizdiği için Chrome birleştiricideki CSS
 * animasyonlarını da her karede ana iş parçacığında örnekler: maliyet hareket eden öğe sayısıyla artar (tek tek 34 tanecik
 * telefon benzetiminde karede ~4 ms'ydi). Bu yüzden 11 öbek düşer ve salınır, taneler öbeğin içinde durgundur (öbek
 * ekran yüksekliğinin %45'i boyunda, aynı derinlikteki taneler birlikte hareket eder). Kareler değişkensizdir (var()
 * içeren kare örneklemesi ~4 kat pahalı). Öbek sayısı sabit; geniş ekranda öbek başına tane artar.
 */
function buildSnow(): HTMLElement {
  const el = document.createElement('div');
  el.className = 'xm-snow';
  el.setAttribute('aria-hidden', 'true');
  const f = Math.min(2.2, Math.max(1, (innerWidth * innerHeight) / (844 * 390)));
  const DEPTH = [
    { n: 4, per: 5, size: 2.6, fall: 30 },
    { n: 4, per: 3, size: 3.7, fall: 22 },
    { n: 3, per: 2, size: 5.3, fall: 15 },
  ];
  let html = '';
  clumps = [];
  DEPTH.forEach((g, k) => {
    const w = 100 / g.n;
    for (let j = 0; j < g.n; j++) {
      const c = { d: g.fall * (0.85 + Math.random() * 0.3), p: Math.random() };
      clumps.push(c);
      const left = (j + (Math.random() - 0.5) * 0.24) * w;
      let flakes = '';
      for (let m = Math.round(g.per * f); m > 0; m--) {
        const s = g.size * (0.8 + Math.random() * 0.45);
        flakes += `<b style="left:${(3 + Math.random() * 94).toFixed(1)}%;top:${(3 + Math.random() * 94).toFixed(1)}%;--s:${s.toFixed(2)}"></b>`;
      }
      html += `<i class="d${k}${Math.random() < 0.5 ? ' l' : ''}" style="left:${left.toFixed(1)}%;width:${w.toFixed(1)}%;animation-duration:${c.d.toFixed(2)}s">${flakes}</i>`;
    }
  });
  el.innerHTML = html;
  return el;
}

/**
 * Karı host'un içine, before'un önüne koy (ana menü ve duraklatma her çizimde innerHTML'i yeniler: kar her seferinde yeniden
 * eklenir). Belgeden çıkan öğenin CSS animasyonu baştan başlar; gecikmeler saatten hesaplanır, tanecikler kaldığı yerden sürer.
 */
export function attachSnow(host: HTMLElement, before: Node | null): void {
  // Mevsim dışında hiç kurulmaz (ayar kapalıyken kurulur: oyuncu açınca hemen yağsın)
  if (!EARLY || !xmasSeason()) return;
  if (!snow) snow = buildSnow();
  if (snow.parentNode === host && snow.isConnected) return;
  snow.remove();
  const t = performance.now() / 1000;
  const items = snow.children;
  for (let i = 0; i < items.length; i++) {
    const c = clumps[i];
    (items[i] as HTMLElement).style.animationDelay = `${(-((t / c.d + c.p) % 1) * c.d).toFixed(2)}s`;
  }
  host.insertBefore(snow, before);
}
