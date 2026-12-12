// Filo penceresi (2026-12-12, oyuncu bildirimi #90: "hangi uçak hangi üste, karışıyor"): bütün hava üsleri alt alta, her birinde
// uçak türleri ve hazır / havada / bakımda sayıları. Uçağa dokununca görev planlayıcı o üsten ve o uçakla açılır; üs başlığında görev,
// üs transferi ve haritada gösterme. Girişleri: Üretim penceresi ("Serviste" sayısı ve Filo düğmesi), üs paneli, sol paneldeki üs listesi.
//
// Üretim penceresi gibi yalnız değişen hücreler güncellenir (`data-cell`, sınıf için `data-rowkey`; modals.ts): basılan düğme kaçmasın.

import type { Game } from '../game';
import type { Airbase } from '../sim/structures/airbase';
import { ROLE_NAMES, SPECS, type AircraftSpec, type Role } from '../sim/aircraft/specs';
import { esc, fmtDur, pct } from './dom';
import { L, count } from '../i18n';

const ROLE_ORDER: Role[] = ['fighter', 'attacker', 'diveBomber', 'bomber'];

interface TypeCount {
  sp: AircraftSpec;
  ready: number;
  air: number;
  service: number;
  /** Bakımdakilerden ilkinin hazır olacağı an. */
  next: number;
}

/** Üsteki türler: rol sırasıyla, yeni tip önce (sıra sayılarla değişmez, kartlar yerinden oynamaz). */
function typesOf(ab: Airbase): TypeCount[] {
  const m = new Map<string, TypeCount>();
  for (const af of ab.inventory) {
    let r = m.get(af.specId);
    if (!r) m.set(af.specId, r = { sp: SPECS[af.specId], ready: 0, air: 0, service: 0, next: Infinity });
    if (af.status === 'ready') r.ready++;
    else if (af.status === 'airborne') r.air++;
    else {
      r.service++;
      r.next = Math.min(r.next, af.readyAt);
    }
  }
  return [...m.values()].sort((a, b) => ROLE_ORDER.indexOf(a.sp.role) - ROLE_ORDER.indexOf(b.sp.role) || b.sp.year - a.sp.year || a.sp.id.localeCompare(b.sp.id));
}

/** Kalan süre: bir dakikadan uzunsa dakika (saniyesi akmasın). */
const wait = (sec: number): string => (sec > 60 ? fmtDur(Math.ceil(sec / 60) * 60) : fmtDur(Math.max(1, sec)));

/** Bu üsten (verilirse bu türle) görev neden planlanamaz; planlanabiliyorsa null. */
export function fleetBlock(game: Game, ab: Airbase, specId?: string): string | null {
  const w = game.world;
  const s = ab.s;
  if (s.destroyed) return L(`${s.name} yıkık`, `${s.name} is destroyed`);
  if (s.build < 1) return L(`${s.name} inşaat hâlinde`, `${s.name} is under construction`);
  if (!ab.usable) return L(`${s.name}: pist kapalı, onarılıyor`, `${s.name}: runway closed, under repair`);
  const sp = specId ? SPECS[specId] : null;
  const own = sp ? ab.inventory.filter((a) => a.specId === sp.id) : ab.inventory;
  if (!own.some((a) => a.status === 'ready')) {
    const next = Math.min(...own.filter((a) => a.status === 'servicing').map((a) => a.readyAt));
    const t = Number.isFinite(next) ? wait(next - w.time) : '';
    return sp
      ? L(`${s.name}: hazır ${sp.abbr} yok${t ? `, ilki ${t} sonra hazır` : ''}`, `${s.name}: no ${sp.abbr} ready${t ? `, the first in ${t}` : ''}`)
      : L(`${s.name}: hazır uçak yok${t ? `, ilki ${t} sonra hazır` : ''}`, `${s.name}: no aircraft ready${t ? `, the first in ${t}` : ''}`);
  }
  const free = w.crewFree(s.team);
  if (sp && free < sp.crew) return L(`${sp.abbr} ${sp.crew} kişiyle uçar, ${free} kişi boşta (ev kur)`, `${sp.abbr} flies with a crew of ${sp.crew}, ${free} free (build houses)`);
  return null;
}

/** Bir hücre: yeri sabit, içeriği değişince yalnız o yenilenir. */
const cell = (id: string, cls: string, html: string) => `<span class="${cls}" data-cell="${id}">${html}</span>`;

const counts = (r: { ready: number; air: number; service: number }, next = Infinity, now = 0): string => [
  `<b class="${r.ready ? 'ok' : 'no'}">${r.ready} ${L('hazır', 'ready')}</b>`,
  r.air ? `<b class="air">${r.air} ${L('havada', 'airborne')}</b>` : '',
  r.service ? `<b class="svc">${r.service} ${L('bakımda', 'servicing')}${Number.isFinite(next) ? ` · ${wait(next - now)}` : ''}</b>` : '',
].join('');

export function fleetBody(game: Game, hit: string | null): string {
  const w = game.world;
  const me = game.playerTeam;
  const bases = w.airbasesOf(me);
  if (!bases.length) return `<p class="muted">${L('Hava üssün yok.', 'You have no airbase.')}</p>`;
  const free = w.personnelEnabled ? w.crewFree(me) : null;
  const sum = { ready: 0, air: 0, service: 0 };
  let total = 0;
  const html = bases.map((ab) => {
    const s = ab.s;
    const id = s.id;
    const types = typesOf(ab);
    for (const r of types) {
      sum.ready += r.ready;
      sum.air += r.air;
      sum.service += r.service;
    }
    total += ab.inventory.length;
    const state = s.build < 1 ? `${L('inşaat', 'building')} ${pct(s.build)}`
      : `${ab.usable ? '' : `<i class="bad">${L('pist kapalı', 'runway closed')}</i> · `}hangar ${ab.inventory.length}/${ab.capacity}`;
    const off = !!fleetBlock(game, ab);
    const send = bases.some((b) => b !== ab && b.s.active);
    const cards = types.map((r) => `<button class="fl-ac${fleetBlock(game, ab, r.sp.id) ? ' off' : ''}${hit === r.sp.id ? ' hit' : ''}" data-rowkey="fl-${id}-${r.sp.id}" data-act="fl-ac" data-id="${id}" data-spec="${r.sp.id}" title="${esc(`${r.sp.name} · ${ROLE_NAMES[r.sp.role]}`)}">
        <img src="${import.meta.env.BASE_URL}uretim/kart-${r.sp.id}.webp" alt="" loading="lazy" decoding="async">
        <span class="fl-t"><span class="fl-n">${esc(r.sp.abbr)}</span>${cell(`fl-${id}-${r.sp.id}`, 'fl-c', counts(r, r.next, w.time))}</span>
        <span class="fl-go">›</span></button>`).join('');
    return `<section class="fl-base">
      <div class="fl-bh">
        <button class="fl-name" data-act="fl-map" data-id="${id}" title="${L('Haritada göster', 'Show on the map')}"><b>✈ ${esc(s.name)}</b>${cell(`fl-${id}-st`, 'fl-st', state)}</button>
        ${send && types.length ? `<button class="mini${off ? ' off' : ''}" data-rowkey="fl-${id}-send" data-act="fl-ferry" data-id="${id}">⇄ ${L('Başka üsse gönder', 'Send to another base')}</button>` : ''}
        ${types.length ? `<button class="mini primary${off ? ' off' : ''}" data-rowkey="fl-${id}-plan" data-act="fl-plan" data-id="${id}">${L('Görev planla', 'Plan mission')}</button>` : ''}
      </div>
      ${cards ? `<div class="fl-grid">${cards}</div>` : `<p class="fl-empty">${L('Hangar boş.', 'The hangar is empty.')}</p>`}
    </section>`;
  }).join('');
  return `<div class="prd-head">
      ${cell('fl-sum', 'fl-sum', `${L(`${bases.length} üs`, count(bases.length, 'base'))} · ${L(`${total} uçak`, `${total} aircraft`)}<span class="fl-c">${counts(sum)}</span>`)}
      ${cell('fl-pers', 'prd-money', free === null ? '' : `<b class="${free ? '' : 'bad'}">${free}</b> ${L('kişi boşta', 'crew free')}`)}
    </div>
    <div class="fl-list">${html}</div>
    <div class="prd-foot"><span class="muted small">${L('Bir uçağa dokun: görev o üsten, o uçakla planlanır. Üssün adına dokun: haritada gösterilir.', 'Tap an aircraft to plan a mission with it from that base. Tap a base name to see it on the map.')}</span></div>`;
}
