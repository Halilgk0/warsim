// Basic sandbox modu penceresinin sahnesi (2026-12-14, erken erişim; kullanıcı: "tasarım yaratıcı olsun"): seçimlerle değişen
// küçük low-poly diorama. Gök ve güneş (ya da ay) başlangıç saatine, tepeler mevsime göre; botların uçakları davranışlarına göre
// durur: barışçıl kendi üssünde park etmiş, savunmacı kendi üssünün üstünde döner, normal düz uçar, saldırgan senin üssüne dalar.
// Yalnız SVG, hareket yok: sahne her seçimde yeniden çizilir. Saat ve mevsim kutucukları da aynı renklerle.
// 2026-12-15 (kullanıcı: "görevler menüsü gibi, biraz daha askeri"): sahne krem kenarlı keşif fotoğrafı (kenar ortalarında
// fotogrametri işaretleri), seçenekler görevler penceresindeki gibi gövdeye boyanmış işaretlerle (`mark`).

import type { Behavior } from '../sim/commander';

interface Sky { top: string; mid: string; low: string; light: number }

/** Başlangıç saatlerinin gökleri (light: arazinin aydınlığı). */
const SKIES: Record<number, Sky> = {
  8: { top: '#6f9fd4', mid: '#b7cde3', low: '#f2cfa6', light: 0.92 },
  12: { top: '#4c89cf', mid: '#8ebde6', low: '#d4e9f3', light: 1 },
  18: { top: '#3a4a80', mid: '#a5708a', low: '#f19c66', light: 0.74 },
  22: { top: '#0c1530', mid: '#16244a', low: '#2c3f66', light: 0.42 },
};
const skyOf = (h: number): Sky => SKIES[h] ?? SKIES[12];
const isNight = (h: number): boolean => h >= 20 || h < 6;

/** Yaz ve kış arazisi: uzak sırt, tepe yüzleri, zemin. */
const LAND = {
  summer: { far: '#9cb7a4', hillA: '#7da868', hillB: '#6a9659', facet: '#93bb79', ground: '#5f8c4f', ground2: '#6e9b5b', tree: '#3f6b3c' },
  winter: { far: '#c4d2dd', hillA: '#eef3f7', hillB: '#d6e1e9', facet: '#ffffff', ground: '#e6edf2', ground2: '#d8e2ea', tree: '#4f6b5c' },
};
type Land = typeof LAND.summer;
const landOf = (winter: boolean): Land => (winter ? LAND.winter : LAND.summer);

/** SVG kimlikleri (degrade, maske) her çizimde tekil: aynı sayfada birden çok sahne ve kutucuk olabilir. */
let seq = 0;

/** Renk koyulaştır (akşam ve gece tonları). */
function shade(hex: string, f: number): string {
  const n = parseInt(hex.slice(1), 16);
  const c = (v: number) => Math.round(Math.min(255, v * f)).toString(16).padStart(2, '0');
  return `#${c((n >> 16) & 255)}${c((n >> 8) & 255)}${c(n & 255)}`;
}

/** Hilal: ay dairesinden kaydırılmış ikinci daire maskeyle çıkarılır (gökyüzü degradesi bozulmaz). */
function moon(x: number, y: number, r: number): string {
  const id = `sbm${++seq}`;
  return `<mask id="${id}"><circle cx="${x}" cy="${y}" r="${r}" fill="#fff"/><circle cx="${x + r * 0.48}" cy="${y - r * 0.33}" r="${r * 0.87}" fill="#000"/></mask>
    <circle cx="${x}" cy="${y}" r="${r * 1.7}" fill="#e9eefb" opacity="0.1"/><circle cx="${x}" cy="${y}" r="${r}" fill="#eef2fa" mask="url(#${id})"/>`;
}

/** Yandan görünen küçük uçak, burnu solda (yerel 20 birim boy). */
function plane(color: string, x: number, y: number, rot: number, s: number, trail = false): string {
  const dark = shade(color, 0.72);
  const lines = trail ? `<path d="M12 -2.2 L24 -6.4 M12 1.2 L21 -2" stroke="${color}" stroke-width="0.9" stroke-linecap="round" opacity="0.55" fill="none"/>` : '';
  return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${rot}) scale(${s})">${lines}
    <path d="M-3.5 0.6 L2.5 0.6 L5 3.8 L0.6 3.8 Z" fill="${dark}"/>
    <path d="M-10 0.2 L-8 -1.3 L-4 -1.9 L6 -1.3 L9.5 -0.6 L9.5 0.7 L6 1.1 L-8 1.4 Z M5 -1.3 L8 -5.2 L10 -5.2 L9.5 -0.6 Z" fill="${color}"/>
    <path d="M6.6 0.3 L10.2 0.3 L11 1.6 L7.6 1.6 Z" fill="${dark}"/>
    <path d="M-6 -1.6 L-4.2 -3.1 L-1.8 -3.1 L-0.6 -1.7 Z" fill="#d6e6f2" opacity="0.85"/>
    <ellipse cx="-10.4" cy="0.2" rx="0.5" ry="2.6" fill="#ffffff" opacity="0.35"/></g>`;
}

/** Aynı uçağın jeti (ilk jetler ve sonrası): pervanesiz sivri burun, ok kanat ve kuyruk, arkada egzoz izi. */
function jet(color: string, x: number, y: number, rot: number, s: number, trail = false): string {
  const dark = shade(color, 0.72);
  const lines = trail ? `<path d="M11.5 -0.4 L27 -0.4" stroke="#ffffff" stroke-width="1.1" stroke-linecap="round" opacity="0.5" fill="none"/>` : '';
  return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${rot}) scale(${s})">${lines}
    <path d="M-2.6 0.6 L2.8 0.6 L8.4 4 L4.6 4 Z" fill="${dark}"/>
    <path d="M-11.4 0.1 L-7 -1.4 L-2 -1.8 L6 -1.3 L9.8 -0.8 L9.8 0.7 L5 1.2 L-7 1.3 Z M4 -1.3 L8.6 -5.8 L11 -5.8 L9.8 -0.8 Z" fill="${color}"/>
    <path d="M6.6 -0.2 L9.6 -0.2 L12 1.4 L9.4 1.4 Z" fill="${dark}"/>
    <path d="M-6.6 -1.5 L-4.6 -2.9 L-2.4 -2.9 L-0.4 -1.8 Z" fill="#d6e6f2" opacity="0.85"/></g>`;
}

const STARS: [number, number][] = [[18, 12], [40, 24], [62, 8], [84, 18], [104, 6], [130, 14], [170, 10], [188, 26], [52, 34], [118, 30], [8, 30], [186, 6]];
/** Sahnede güneşin (gecede ayın) yeri: sabah ve akşam uzak sırtın arkasından doğar ve batar. */
const SUN_AT: Record<number, [number, number]> = { 8: [36, 57], 12: [64, 18], 18: [172, 58], 22: [150, 24] };
/** Uzak sırtın kırılma noktaları. */
const RIDGE: [number, number][] = [[0, 72], [14, 60], [28, 66], [44, 52], [60, 63], [76, 55], [92, 64], [110, 50], [128, 61], [146, 53], [164, 62], [182, 55], [200, 60]];

/** Uzak sırtın doruklarında yüzler: sağ yamaç gölgede; kışın doruklarda kar başlığı (alt kenarı girintili). */
function ridgeDetail(winter: boolean): string {
  let out = '';
  for (let i = 1; i < RIDGE.length - 1; i++) {
    const [x, y] = RIDGE[i];
    const [lx, ly] = RIDGE[i - 1];
    const [rx, ry] = RIDGE[i + 1];
    if (y >= ly || y >= ry) continue;
    out += `<polygon points="${x},${y} ${rx},${ry} ${x + 3},${y + 18}" fill="#000" opacity="0.07"/>`;
    if (!winter) continue;
    const t = 0.45;
    const ax = x + (lx - x) * t;
    const ay = y + (ly - y) * t;
    const bx = x + (rx - x) * t;
    const by = y + (ry - y) * t;
    const low = Math.max(ay, by);
    out += `<polygon points="${ax.toFixed(1)},${ay.toFixed(1)} ${x},${y} ${bx.toFixed(1)},${by.toFixed(1)} ${(x + (bx - x) * 0.5).toFixed(1)},${(by + 1.6).toFixed(1)} ${(x - 0.4).toFixed(1)},${(low - 0.4).toFixed(1)} ${(x + (ax - x) * 0.5).toFixed(1)},${(ay + 1.4).toFixed(1)}" fill="#ffffff" opacity="0.92"/>`;
  }
  return out;
}

/** Davranışa göre uçakların yerleri (aynı davranıştan birden çok bot olunca sıradaki yer). */
const SLOTS: Record<Behavior, [number, number][]> = {
  aggressive: [[104, 40], [124, 52], [88, 29], [136, 34], [114, 23]],
  normal: [[128, 25], [152, 33], [172, 21], [144, 14], [186, 36]],
  defensive: [[0.4, 0], [2.3, 0], [4.1, 0], [5.4, 0], [1.4, 0]],
  peaceful: [[150, 100.5], [164, 101.5], [178, 100.5], [138, 101.8], [190, 102]],
};
/** Savunmacı botların döndüğü çember (kendi üslerinin üstü). */
const ORBIT = { cx: 162, cy: 44, rx: 22, ry: 6 };

export interface SceneOpts {
  /** Başlangıç saati (8, 12, 18, 22). */
  hour: number;
  winter: boolean;
  /** Oyuncunun rengi (hangar çatısı). */
  player: string;
  /** Uçaklar jet mi (başlangıç dönemi ilk jetler ya da sonrası). */
  jets: boolean;
  bots: { color: string; b: Behavior }[];
}

/** Pencerenin sol üstündeki sahne. */
export function sandboxScene(o: SceneOpts): string {
  const u = `sbd${++seq}`;
  const sky = skyOf(o.hour);
  const f = sky.light;
  const land = landOf(o.winter);
  const c = (k: keyof Land) => shade(land[k], f);
  const night = isNight(o.hour);
  const [sx, sy] = SUN_AT[o.hour] ?? SUN_AT[12];
  const celestial = night
    ? `${STARS.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="0.7" fill="#fff" opacity="0.8"/>`).join('')}${moon(sx, sy, 5.5)}`
    : `<circle cx="${sx}" cy="${sy}" r="17" fill="url(#${u}-halo)"/><circle cx="${sx}" cy="${sy}" r="6.5" fill="${o.hour >= 17 ? '#ffc477' : '#fff6cf'}"/>`;
  const top = RIDGE.map(([x, y]) => `${x},${y}`).join(' ');
  // Botların uçakları: davranışa göre yer
  const used: Record<Behavior, number> = { aggressive: 0, normal: 0, defensive: 0, peaceful: 0 };
  let orbit = '';
  const draw = o.jets ? jet : plane;
  const planes = o.bots.map(({ color, b }) => {
    const k = used[b]++ % 5;
    const [px, py] = SLOTS[b][k];
    if (b === 'aggressive') return draw(color, px, py, -24, 1.15, true);
    if (b === 'normal') return draw(color, px, py, -2, 1.05);
    if (b === 'defensive') {
      orbit = `<ellipse cx="${ORBIT.cx}" cy="${ORBIT.cy}" rx="${ORBIT.rx}" ry="${ORBIT.ry}" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.7" stroke-dasharray="2 2.2"/>`;
      return draw(color, ORBIT.cx + ORBIT.rx * Math.cos(px), ORBIT.cy + ORBIT.ry * Math.sin(px), 6 * Math.sin(px), 0.85);
    }
    return `<ellipse cx="${px}" cy="${py + 2.6}" rx="6" ry="1" fill="#000" opacity="0.18"/>${draw(color, px, py, 0, 0.62)}`;
  }).join('');
  const lamps = night || o.hour >= 18
    ? [[13, 99.5], [37, 96.5], [70, 99]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3.2" fill="#ffd98a" opacity="0.22"/><circle cx="${x}" cy="${y}" r="0.9" fill="#ffe6a8"/>`).join('')
    : '';
  return `<svg viewBox="0 0 200 112" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <defs>
      <linearGradient id="${u}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky.top}"/><stop offset="0.55" stop-color="${sky.mid}"/><stop offset="0.72" stop-color="${sky.low}"/></linearGradient>
      <radialGradient id="${u}-halo"><stop offset="0" stop-color="#fff4cc" stop-opacity="0.75"/><stop offset="1" stop-color="#fff4cc" stop-opacity="0"/></radialGradient>
      <linearGradient id="${u}-haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky.low}" stop-opacity="0"/><stop offset="0.6" stop-color="${sky.low}" stop-opacity="0.4"/><stop offset="1" stop-color="${sky.low}" stop-opacity="0"/></linearGradient>
    </defs>
    <rect width="200" height="112" fill="url(#${u}-sky)"/>${celestial}
    <polygon points="${top} 200,96 0,96" fill="${c('far')}"/>${ridgeDetail(o.winter)}
    <rect y="56" width="200" height="30" fill="url(#${u}-haze)"/>
    <polygon points="0,84 22,70 46,80 64,74 86,86 86,94 0,94" fill="${c('hillA')}"/>
    <polygon points="22,70 46,80 30,88" fill="${c('facet')}" opacity="0.5"/>
    <polygon points="92,88 118,68 140,78 166,66 200,80 200,94 92,94" fill="${c('hillB')}"/>
    <polygon points="118,68 140,78 124,90" fill="${c('facet')}" opacity="0.45"/><polygon points="166,66 200,80 180,88" fill="${c('facet')}" opacity="0.4"/>
    ${[[52, 84], [58, 86], [100, 87], [192, 84]].map(([x, y]) => `<polygon points="${x - 2.4},${y} ${x},${y - 7} ${x + 2.4},${y}" fill="${c('tree')}"/>${o.winter ? `<polygon points="${x - 1.2},${y - 3.6} ${x},${y - 7} ${x + 1.2},${y - 3.6}" fill="#ffffff" opacity="0.9"/>` : ''}`).join('')}
    <polygon points="0,90 200,88 200,112 0,112" fill="${c('ground')}"/>
    <polygon points="0,98 70,92 130,104 0,112" fill="${c('ground2')}"/>
    <polygon points="156,94 176,94 176,89 166,86 156,89" fill="${shade('#9aa3a8', f)}"/><polygon points="155,89 166,85.2 177,89" fill="${shade('#7d868b', f)}"/>
    <polygon points="10,104 66,97.5 73,100.5 18,108.5" fill="${shade('#4d5356', f)}"/>
    <line x1="17" y1="105.8" x2="68" y2="99.8" stroke="#e9ecee" stroke-width="0.7" stroke-dasharray="3 3" opacity="0.8"/>
    <polygon points="14,97.5 30,97.5 30,90.5 14,90.5" fill="${shade('#9aa3a8', f)}"/><polygon points="30,97.5 35,95.5 35,89 30,90.5" fill="${shade('#7d868b', f)}"/>
    <polygon points="13,90.5 22,85 31,90.5" fill="${shade(o.player, f)}"/><polygon points="31,90.5 22,85 26,84 35.5,89" fill="${shade(o.player, f * 0.8)}"/>
    <rect x="18" y="93" width="8" height="4.5" fill="${shade('#3d4346', f)}"/>
    ${lamps}${orbit}${planes}
    <path d="M100 0v6M100 106v6M0 56h6M194 56h6" stroke="#f4efdd" stroke-width="1.1" opacity="0.85"/><path d="M97 56h6M100 53v6" stroke="#f4efdd" stroke-width="0.7" opacity="0.5"/>
  </svg>`;
}

/** Saat kutucuğu: o saatin göğü, güneş ya da ay, alçak bir sırt. Ad sol altta durur: güneş ve ay sağ yarıda (sabah ve akşam
 *  sırtın arkasında yarım). Kutucuk telefonda geniş ve alçak, masaüstünde dar: içerik ortadaki bölgede kalır. */
export function skyTile(hour: number, winter: boolean): string {
  const sky = skyOf(hour);
  const land = landOf(winter);
  const pos: Record<number, [number, number]> = { 8: [46, 21], 12: [46, 10.5], 18: [50, 22.5], 22: [46, 11] };
  const [x, y] = pos[hour] ?? pos[12];
  const id = `sbt${++seq}`;
  const body = isNight(hour)
    ? `${[[10, 8], [22, 14], [30, 6], [56, 20]].map(([a, b]) => `<circle cx="${a}" cy="${b}" r="0.6" fill="#fff" opacity="0.85"/>`).join('')}${moon(x, y, 4)}`
    : `<circle cx="${x}" cy="${y}" r="8" fill="#fff4cc" opacity="0.25"/><circle cx="${x}" cy="${y}" r="4" fill="${hour >= 17 ? '#ffc477' : '#fff6cf'}"/>`;
  return `<svg viewBox="0 0 64 30" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky.top}"/><stop offset="0.6" stop-color="${sky.mid}"/><stop offset="1" stop-color="${sky.low}"/></linearGradient></defs>
    <rect width="64" height="30" fill="url(#${id})"/>${body}
    <polygon points="0,25 14,20 26,24 40,18 52,23 64,20 64,30 0,30" fill="${shade(land.hillB, sky.light)}"/><polygon points="0,28 64,26 64,30 0,30" fill="${shade(land.ground, sky.light)}"/></svg>`;
}

/** Dönem kutucuklarının gökleri: sabah pusu, açık gün, ikindi, yüksek irtifa (dönem ilerledikçe daha yukarı). */
const ERA_SKY: readonly [string, string, string][] = [['#7fa6c4', '#b9cbd2', '#ecd6b0'], ['#4f87bd', '#8fbadb', '#d6e6ea'], ['#44608f', '#8d93ad', '#e8b684'], ['#122a54', '#2f5f9c', '#8fbfe0']];

/**
 * Dönem kutucuğu: dönemin göğünde ülkenin avcısı (üretim kartının saydam resmi, `img` adresi). İlk üç dönemde altta sırt, sonda
 * ufuk çizgisi ve duman izi.
 */
export function eraTile(era: 1 | 2 | 3 | 4, img: string, winter: boolean): string {
  const [top, mid, low] = ERA_SKY[era - 1];
  const id = `sbe${++seq}`;
  const land = landOf(winter);
  const f = era === 1 ? 0.94 : era === 2 ? 1 : 0.78;
  const ground = era === 4
    ? '<path d="M0 27.5Q32 23 64 27.5V30H0Z" fill="#dfeef7" opacity="0.85"/>'
    : `<polygon points="0,25 12,21.5 25,24.5 39,20 52,23.5 64,21 64,30 0,30" fill="${shade(land.hillB, f)}"/><polygon points="0,28 64,26.5 64,30 0,30" fill="${shade(land.ground, f)}"/>`;
  return `<svg viewBox="0 0 64 30" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="0.6" stop-color="${mid}"/><stop offset="1" stop-color="${low}"/></linearGradient></defs>
    <rect width="64" height="30" fill="url(#${id})"/>${ground}</svg><img src="${img}" alt="" decoding="sync" draggable="false">`;
}

/** Mevsim kutucuğu: yaz, kış ya da takvime göre (çapraz yarısı yaz, yarısı kış). */
export function seasonTile(kind: 'auto' | 'summer' | 'winter'): string {
  const sky = skyOf(12);
  // Kutucuk geniş ve alçak (kesit ortası görünür): tepeler ve güneş ortadaki şeritte
  const scene = (land: Land, winter: boolean) => `<polygon points="0,20 14,12.5 28,17.5 42,10.5 54,15.5 64,12.5 64,30 0,30" fill="${land.hillA}"/>
    <polygon points="14,12.5 28,17.5 18,22" fill="${land.facet}" opacity="0.5"/><polygon points="42,10.5 54,15.5 46,20" fill="${land.facet}" opacity="0.4"/>
    <polygon points="0,21.5 64,20 64,30 0,30" fill="${land.ground}"/>
    ${[[8, 21], [12, 21.5], [36, 20.5], [58, 20]].map(([x, y]) => `<polygon points="${x - 1.8},${y} ${x},${y - 5.5} ${x + 1.8},${y}" fill="${land.tree}"/>${winter ? `<polygon points="${x - 0.9},${y - 2.8} ${x},${y - 5.5} ${x + 0.9},${y - 2.8}" fill="#fff"/>` : ''}`).join('')}`;
  const id = `sbs${++seq}`;
  const sum = scene(LAND.summer, false);
  const win = scene(LAND.winter, true);
  const land = kind === 'auto'
    ? `<clipPath id="${id}-c"><polygon points="0,0 40,0 24,30 0,30"/></clipPath><clipPath id="${id}-w"><polygon points="40,0 64,0 64,30 24,30"/></clipPath>
      <g clip-path="url(#${id}-c)">${sum}</g><g clip-path="url(#${id}-w)">${win}</g><line x1="40" y1="0" x2="24" y2="30" stroke="#fff" stroke-width="0.8" opacity="0.7"/>`
    : kind === 'winter' ? win : sum;
  return `<svg viewBox="0 0 64 30" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky.top}"/><stop offset="1" stop-color="${sky.low}"/></linearGradient></defs>
    <rect width="64" height="30" fill="url(#${id})"/><circle cx="55" cy="11" r="5" fill="#fff4cc" opacity="0.25"/><circle cx="55" cy="11" r="2.6" fill="#fff6cf"/>${land}</svg>`;
}

/**
 * Boyalı işaretler (dolgu, 24 birim): günlük görevlerdeki düşürme işaretlerinin dili. Davranışlar: hangar (barışçıl), kalkan
 * (savunmacı), uçak (normal), bomba (saldırgan); kurallar: çekiç, deney şişesi, fabrika, anahtar, bidon, kişi, para, sancak, hızlı
 * ileri; hazır maçlar: ayrıca sonsuz ve yıldız (oyuncunun kendi maçı).
 */
export type Mark = 'hangar' | 'shield' | 'plane' | 'bomb' | 'hammer' | 'flask' | 'plant' | 'wrench' | 'can' | 'crew' | 'coin' | 'flag' | 'fast' | 'watch' | 'infinity' | 'star';
const MARKS: Readonly<Record<Mark, string>> = {
  hangar: 'M2 20.5V12.2C2 7.2 6.4 4 12 4S22 7.2 22 12.2V20.5H18.4V12.4H5.6V20.5ZM7.4 14.2H16.6V16.2H7.4ZM7.4 18.2H16.6V20.5H7.4Z',
  shield: 'M12 2L20.2 4.8V11.2C20.2 16.2 16.8 20.2 12 22 7.2 20.2 3.8 16.2 3.8 11.2V4.8ZM11 6.1L6.6 7.6V11.2H11ZM13 18.5C15.6 17.1 17.4 15.1 17.4 12.9H13Z',
  plane: 'M12 1.5C13.3 1.5 14 2.6 14 4V7.5L21.8 8.9C22.6 9.05 23 9.7 23 10.5V11.3C23 12.1 22.5 12.6 21.7 12.6L14 13.2V17.4L17.2 18C17.7 18.1 18 18.5 18 19V19.7C18 20.2 17.6 20.6 17.1 20.6L13.2 21 12 22 10.8 21 6.9 20.6C6.4 20.6 6 20.2 6 19.7V19C6 18.5 6.3 18.1 6.8 18L10 17.4V13.2L2.3 12.6C1.5 12.6 1 12.1 1 11.3V10.5C1 9.7 1.4 9.05 2.2 8.9L10 7.5V4C10 2.6 10.7 1.5 12 1.5Z',
  bomb: 'M7 8H15.5C19.4 8 22.5 9.8 22.5 12S19.4 16 15.5 16H7L4.8 14.3V9.7ZM1.5 6.5H4.4L6.8 9.6V14.4L4.4 17.5H1.5L3 13.8V10.2Z',
  hammer: 'M3 7.2L6.6 3.6H15.4L19.4 6V8.6H14.4V10.4H9.8V8.6H6.4L4.8 10.2ZM10.3 11.8H13.9V21.6H10.3Z',
  flask: 'M8.6 2.2H15.4V4.4H14.2V9.4L19.6 18.8C20.5 20.4 19.5 22 17.8 22H6.2C4.5 22 3.5 20.4 4.4 18.8L9.8 9.4V4.4H8.6ZM11.6 10L9 14.6H15L12.4 10Z',
  plant: 'M2.5 21V11.2L8 14.4V11.2L13.5 14.4V3.6H17.4L18.6 21ZM19.8 21L19.2 12.4H21.5V21Z',
  wrench: 'M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z',
  can: 'M5.6 4.6H13.6L19 9.2V20.4C19 21.3 18.3 22 17.4 22H5.6C4.7 22 4 21.3 4 20.4V6.2C4 5.3 4.7 4.6 5.6 4.6ZM6 2H12.4V3.4H6ZM11.5 13.1L8.7 10.3 7.3 11.7 10.1 14.5 7.3 17.3 8.7 18.7 11.5 15.9 14.3 18.7 15.7 17.3 12.9 14.5 15.7 11.7 14.3 10.3Z',
  crew: 'M12 2.6C14.6 2.6 16.6 4.6 16.6 7.2S14.6 11.8 12 11.8 7.4 9.8 7.4 7.2 9.4 2.6 12 2.6ZM3.4 21.4C3.4 16.6 7.2 13.6 12 13.6S20.6 16.6 20.6 21.4Z',
  coin: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zm0 2.6a6.4 6.4 0 1 1 0 12.8 6.4 6.4 0 0 1 0-12.8zM12 8.4a3.6 3.6 0 1 0 0 7.2 3.6 3.6 0 0 0 0-7.2z',
  flag: 'M4.5 2H6.8V22H4.5ZM8.2 3.4H20.5L17 8.2 20.5 13H8.2Z',
  fast: 'M2.5 5L11.5 12 2.5 19ZM12.5 5L21.5 12 12.5 19Z',
  infinity: 'M7 6.6C9.2 6.6 10.6 7.9 12 9.5 13.4 7.9 14.8 6.6 17 6.6 20.2 6.6 22.6 9 22.6 12S20.2 17.4 17 17.4C14.8 17.4 13.4 16.1 12 14.5 10.6 16.1 9.2 17.4 7 17.4 3.8 17.4 1.4 15 1.4 12S3.8 6.6 7 6.6ZM7 9.4C5.4 9.4 4.3 10.5 4.3 12S5.4 14.6 7 14.6C8.3 14.6 9.2 13.6 10.3 12 9.2 10.4 8.3 9.4 7 9.4ZM17 9.4C15.7 9.4 14.8 10.4 13.7 12 14.8 13.6 15.7 14.6 17 14.6 18.6 14.6 19.7 13.5 19.7 12S18.6 9.4 17 9.4Z',
  star: 'M12 2.3L14.6 9.3 22.1 9.6 16.3 14.3 18.2 21.5 12 17.4 5.8 21.5 7.7 14.3 1.9 9.6 9.4 9.3Z',
  watch: 'M9.4 1.6H14.6V3.6H13V5.1A8.6 8.6 0 1 1 11 5.1V3.6H9.4ZM11 8.6V14.6H13V8.6Z',
};
export const mark = (m: Mark, cls = ''): string => `<svg class="sb-mark${cls ? ` ${cls}` : ''}" viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="${MARKS[m]}"/></svg>`;
/** Davranışın işareti (Rakipler'deki seçici, açıklama listesi ve ana menü düğmesi). */
export const BEHAVIOR_MARK: Readonly<Record<Behavior, Mark>> = { peaceful: 'hangar', defensive: 'shield', normal: 'plane', aggressive: 'bomb' };

/** Pencerenin başlığı ve ana menü düğmesi: harekât emri (pano, üstünde nişangâh). */
export const SB_ORDER_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4.5" y="4" width="15" height="17.5" rx="1.6"/><path d="M9 4V2.6h6V4"/><circle cx="12" cy="12" r="3.4"/><path d="M12 7.2v2.6M12 14.2v2.6M7.2 12h2.6M14.2 12h2.6M8.2 18.9h7.6"/></svg>';

/** Sekme simgeleri (çizgi). */
export const SB_ICONS = {
  match: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 7V5.6A1.6 1.6 0 0 1 10.1 4h8.3A1.6 1.6 0 0 1 20 5.6v9.8a1.6 1.6 0 0 1-1.6 1.6H16"/><rect x="4" y="7" width="12" height="13" rx="1.6"/><path d="M7.4 11.2h5.2M7.4 14.2h5.2"/></svg>',
  rivals: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.2"/><path d="M12 2.5v4M12 17.5v4M2.5 12h4M17.5 12h4"/></svg>',
  start: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 21V3.5"/><path d="M6 4.5h11.5l-2.5 4 2.5 4H6"/></svg>',
  rules: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h9.5M18.5 7H20M4 17h3.5M12.5 17H20"/><circle cx="16" cy="7" r="2.3"/><circle cx="10" cy="17" r="2.3"/></svg>',
  world: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 18h18"/><path d="M6.5 18a5.5 5.5 0 0 1 11 0"/><path d="M12 5.5v2.5M5.3 9.3l1.7 1.7M18.7 9.3 17 11"/></svg>',
};
