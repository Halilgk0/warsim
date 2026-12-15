// Profilin ortak parçaları (2026-12-15): skor kutucukları, ülke istatistikleri ve en çok uçurulan uçaklar. Oyuncunun kendi Profil
// penceresi (profile.ts) ve skor tablosundan açılan başka oyuncunun profili (player.ts) aynı çizimi kullanır; `own` metnin kime
// yazıldığını söyler ("Skorların" / "Skorları", "En çok uçtuğun uçak" / "En çok uçtuğu uçak").

import { METRICS, type AircraftStats, type MapStats, type Metric, type NationStats } from '../net/shared';
import { MAPS } from '../sim/maps';
import { NATIONS, type NationId } from '../sim/nations';
import { SPECS, originName } from '../sim/aircraft/specs';
import { L } from '../i18n';
import { esc } from './dom';
import { HINT, LABEL, fmtValue } from './leaderboard';
import { NATION_COLOR } from './nationPick';

/** Ülke satırındaki çubuğun açık ucu (koyu zeminde seçilsin): ülke kartının renginin açığı. */
const NATION_LIGHT: Record<NationId, string> = { uk: '#86a6cc', us: '#a6b276', de: '#a9b1b8', su: '#d27e70', jp: '#9897d2' };

/** Beş köşeli yıldız (24×24 kutunun ortasında; k iç yarıçap oranı). */
function starPath(r: number, k: number): string {
  const pts: string[] = [];
  for (let i = 0; i < 10; i++) {
    const a = (-90 + i * 36) * (Math.PI / 180);
    const rr = i % 2 ? r * k : r;
    pts.push(`${(12 + Math.cos(a) * rr).toFixed(2)},${(12 + Math.sin(a) * rr).toFixed(2)}`);
  }
  return `M${pts.join('L')}Z`;
}

/** Ülkenin küçük arması: uçaklardaki gövde armasının oranları ve renkleri (render/skin.ts). */
function nationMark(id: NationId): string {
  const c = (r: number, fill: string) => `<circle cx="12" cy="12" r="${r}" fill="${fill}"/>`;
  const body: Record<NationId, string> = {
    uk: c(11, '#d8b63c') + c(9.24, '#2b3a64') + c(6.16, '#eeeee8') + c(3.3, '#a8302c'),
    us: c(11, '#223a6a') + `<path d="${starPath(10.5, 0.4)}" fill="#eeeee8"/>`,
    de: '<path d="M8.6,1H15.4V8.6H23V15.4H15.4V23H8.6V15.4H1V8.6H8.6Z" fill="#eeeee8"/><path d="M10.24,2.54H13.76V10.24H21.46V13.76H13.76V21.46H10.24V13.76H2.54V10.24H10.24Z" fill="#1c1c1e"/>',
    su: `<path d="${starPath(11.6, 0.42)}" fill="#eeeee8"/><path d="${starPath(9.3, 0.42)}" fill="#b02a26"/>`,
    jp: c(11, '#eeeee8') + c(8.8, '#b4262a'),
  };
  return `<svg class="pf-nmk" viewBox="0 0 24 24" aria-hidden="true">${body[id]}</svg>`;
}

/** Uçağın resmi: planlayıcının kart görseli (public/uretim/kart-<uçak>.webp, 320×140, saydam). Dosyası yoksa gizlenir (dropMissingCards). */
function kartImg(specId: string, cls: string): string {
  return `<img class="${cls}" src="${import.meta.env.BASE_URL}uretim/kart-${specId}.webp" alt="" decoding="async" loading="lazy">`;
}

/** Kart görseli olmayan uçak (araştırma ağacı dışı): boş çerçeve kalmasın. Pencerenin kök öğesine bir kez bağlanır. */
export function dropMissingCards(root: HTMLElement): void {
  root.addEventListener('error', (e) => {
    const t = e.target as HTMLElement;
    if (t instanceof HTMLImageElement && t.classList.contains('pf-kart')) t.remove();
  }, true);
}

/** "312 kalkış · 87 düşürme". */
function flownText(a: AircraftStats): string {
  return `${L(`${a.sorties} kalkış`, `${a.sorties} ${a.sorties === 1 ? 'sortie' : 'sorties'}`)} · ${L(`${a.kills} düşürme`, `${a.kills} ${a.kills === 1 ? 'kill' : 'kills'}`)}`;
}

/** Skor kutucuklarının verisi (Profile ve PlayerProfile bunu karşılar). */
export interface ScoreData {
  all: Record<Metric, number> | null;
  week: Record<Metric, number> | null;
  campaigns?: number;
  maps?: MapStats[];
}

/**
 * Skorlar (2026-12-03): sekmeler (Toplam ve her harita) ve altı kutucuk. Toplam skor tablosunun değerleridir (sıra ve bu hafta);
 * harita sekmeleri haritası bilinen harekâtların toplamı (sunucu campaigns tablosu; sıra yok, skor tablosu değişmedi).
 * `rank`: kutucuktaki sıra yazısı ("#3" ya da "–"). Sekme düğmeleri `data-pf="tab"`.
 */
export function scoreBox(p: ScoreData, tab: string, own: boolean, rank: (m: Metric) => string): string {
  const tabs = [{ id: 'all', name: L('Toplam', 'Total') }, ...MAPS.map((m) => ({ id: m.id, name: m.name }))]
    .map((t) => `<button type="button" class="${t.id === tab ? 'on' : ''}" data-pf="tab" data-v="${t.id}" aria-pressed="${t.id === tab}">${esc(t.name)}</button>`).join('');
  const tile = (label: string, value: string, side: string, sub: string, hint = '') => `<div class="pf-tile"${hint ? ` title="${esc(hint)}"` : ''}>
        <span class="pf-tl">${label}${side}</span><b>${value}</b><span class="pf-tw">${sub || '&nbsp;'}</span></div>`;
  const winRate = (wins: number, n: number) => (n > 0 ? L(`Zafer oranı %${Math.round((wins / n) * 100)}`, `Win rate ${Math.round((wins / n) * 100)}%`) : '');
  const camps = (n: number | undefined, wins: number) => tile(L('Harekât', 'Campaigns'), n === undefined ? '–' : String(n), '',
    n ? winRate(wins, n) : '', L('Bir dakikadan uzun oynanan harekâtlar', 'Campaigns played for more than a minute'));
  let tiles: string;
  let note = '';
  if (tab === 'all') {
    tiles = camps(p.campaigns, p.all?.wins ?? 0) + METRICS.map((m) => tile(
      LABEL[m](), fmtValue(m, p.all?.[m] ?? 0), `<span class="pf-rank" data-m="${m}">${rank(m)}</span>`,
      `${L('Bu hafta', 'This week')} ${fmtValue(m, p.week?.[m] ?? 0)}`, HINT[m](),
    )).join('');
  } else {
    const s = p.maps?.find((x) => x.map === tab) ?? { campaigns: 0, kills: 0, wins: 0, earned: 0, peak: 0, play_sec: 0 };
    const share = (m: Metric) => {
      const all = p.all?.[m] ?? 0;
      // Filo toplanmaz (en büyüğü); yüzdeye ek gelmesin diye "Toplam içinde" (%14'ü, %16'sı…)
      if (m === 'peak') return '';
      return all > 0 && s[m] > 0 ? L(`Toplam içinde %${Math.round((s[m] / all) * 100)}`, `${Math.round((s[m] / all) * 100)}% of total`) : '';
    };
    tiles = camps(s.campaigns, s.wins) + METRICS.map((m) => tile(LABEL[m](), fmtValue(m, s[m]), '', share(m), HINT[m]())).join('');
    if (!s.campaigns) {
      note = `<p class="muted small pf-mapnote">${own
        ? L(
          'Bu haritada sayılmış harekâtın yok. Harita skorları 3 Aralık 2026\'dan beri tutuluyor; eski bir kayda devam edersen o harekât da bütünüyle sayılır.',
          'No counted campaigns on this map yet. Map scores are kept since 3 December 2026; if you continue an older save, that whole campaign counts too.',
        )
        : L('Bu haritada sayılmış harekâtı yok. Harita skorları 3 Aralık 2026\'dan beri tutuluyor.',
          'No counted campaigns on this map. Map scores are kept since 3 December 2026.')}</p>`;
    }
  }
  return `<div class="pf-shead"><h3 class="pf-h">${own ? L('Skorların', 'Your scores') : L('Skorları', 'Scores')}</h3><div class="pf-tabs" role="group">${tabs}</div></div>
      <div class="pf-tiles">${tiles}</div>${note}`;
}

/** "4 harekât · 2 zafer · 312 düşürme": 0 olan zafer ve düşürme yazılmaz (erken erişim harekâtında zafer sayılmaz). */
function nationText(s: NationStats): string {
  return [
    L(`${s.campaigns} harekât`, `${s.campaigns} ${s.campaigns === 1 ? 'campaign' : 'campaigns'}`),
    s.wins ? L(`${s.wins} zafer`, `${s.wins} ${s.wins === 1 ? 'win' : 'wins'}`) : '',
    s.kills ? L(`${fmtValue('kills', s.kills)} düşürme`, `${fmtValue('kills', s.kills)} ${s.kills === 1 ? 'kill' : 'kills'}`) : '',
  ].filter(Boolean).join(' · ');
}

/** Ülke seçilerek oynanmış, sayılan harekât var mı. */
export const hasNations = (stats: NationStats[] | undefined): boolean => (stats ?? []).some((n) => n.play_sec > 0);

/**
 * Ülke istatistikleri (süre ve payı çubukla, altında harekât, zafer, düşürme) ve en çok uçurulan uçaklar; `playedOnly`: oynanmayan
 * ülkeler yazılmaz. Başka oyuncunun profilinde (`own` değil) ülke verisi olmasa da beş ülke sönük, yan yana durur: bölüm her profilde
 * aynı yerdedir (2026-12-16, kullanıcı isteği; eskiden verisi olmayanda hiç çizilmiyordu). Uçak verisi yoksa ülkeler bütün enine yayılır.
 */
export function flownBox(stats: NationStats[] | undefined, flown: AircraftStats[] | undefined, own: boolean, playedOnly = false): string {
  const played = (stats ?? []).filter((n) => n.play_sec > 0);
  const total = played.reduce((s, n) => s + n.play_sec, 0);
  const name = (n: (typeof NATIONS)[number]) => `<span class="pf-nname">${esc(originName(n.origin))}</span>`;
  let nations = '';
  if (!total && !own) {
    nations = NATIONS.map((n) => `<div class="pf-nrow off">${nationMark(n.id)}${name(n)}</div>`).join('');
  } else if (!total) {
    nations = `<p class="muted small pf-nnote">${L(
      'Ülke seçerek oynadığın harekâtlar burada görünür: hangi ülkeyle ne kadar oynadığın.',
      'Campaigns you play with a chosen nation appear here: how long you have played each nation.',
    )}</p>`;
  } else {
    // Oynanan ülkeler süreye göre, oynanmayanlar sönük ve sonda (merak uyandırsın)
    const rows = NATIONS.map((n) => ({ n, s: played.find((x) => x.nation === n.id) }))
      .filter((r) => !playedOnly || r.s)
      .sort((a, b) => (b.s?.play_sec ?? 0) - (a.s?.play_sec ?? 0));
    nations = rows.map(({ n, s }) => {
      if (!s) {
        return `<div class="pf-nrow off">${nationMark(n.id)}<span class="pf-ntop">${name(n)}<small>${L('henüz oynanmadı', 'not played yet')}</small></span></div>`;
      }
      const pct = Math.round((s.play_sec / total) * 100);
      return `<div class="pf-nrow" style="--nc:${NATION_COLOR[n.id]};--nl:${NATION_LIGHT[n.id]}">${nationMark(n.id)}
          <span class="pf-nmain"><span class="pf-ntop">${name(n)}<b>${fmtValue('play_sec', s.play_sec)}</b><small>${L(`%${pct}`, `${pct}%`)}</small></span>
          <span class="pf-nbar"><i style="width:${Math.max(2, pct)}%"></i></span><small class="pf-nsub">${nationText(s)}</small></span></div>`;
    }).join('');
  }
  const list = (flown ?? []).filter((a) => SPECS[a.spec] && a.sorties > 0);
  let planes = '';
  if (!list.length) {
    if (own) {
      planes = `<p class="muted small pf-nnote">${L(
        'En çok uçurduğun uçaklar burada görünür: kalkış ve düşürme sayılarıyla.',
        'Your most-flown aircraft appear here, with their sorties and kills.',
      )}</p>`;
    }
  } else {
    const [top, ...rest] = list;
    const spec = SPECS[top.spec];
    const more = rest.slice(0, 4).map((a, i) => `<li><span class="pf-acn">${i + 2}</span><span class="pf-acimg">${kartImg(a.spec, 'pf-kart sm')}</span>
          <span class="pf-acname" title="${esc(SPECS[a.spec].name)}">${esc(SPECS[a.spec].abbr)}</span><span class="pf-acv">${flownText(a)}</span></li>`).join('');
    planes = `<div class="pf-topac">${kartImg(top.spec, 'pf-kart')}
          <span class="pf-tl">${own ? L('En çok uçtuğun uçak', 'Your most-flown aircraft') : L('En çok uçtuğu uçak', 'Most-flown aircraft')}</span>
          <b>${esc(spec.name)}</b>
          <span class="pf-tw">${esc(originName(spec.origin))} · ${flownText(top)}</span></div>
        ${more ? `<ol class="pf-acl">${more}</ol>` : ''}`;
  }
  return `<div class="pf-na"><div class="pf-nations${total || own ? '' : ' none'}">${nations}</div>${planes ? `<div class="pf-planes">${planes}</div>` : ''}</div>`;
}
