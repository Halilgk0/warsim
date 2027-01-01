// Yer seçerken (2026-12-17, maket rafıyla birlikte): alttaki maketli şerit ve haritadaki pay etiketleri.
// Şerit (#hint) yapının maketini, o yerin kazancını ve düğmeleri gösterir; yapı kurulamıyorsa nedenini yazar. Haritada dükkânın
// müşterisi olan her evin üstünde getireceği pay ("+%5"), parkta evlerin kira artışı, evde yararlanacağı park ve dükkân yazılır;
// kesik çizgiler onları seçilen yere bağlar. Kurallar world.ts'te (shopHomes, shopTrade); burası yalnız gösterir.

import { Vector3 } from 'three';
import type { Game } from '../game';
import type { Structure, StructureKind } from '../sim/structures/structure';
import { STRUCTURE_DEFS, isMine } from '../sim/structures/structure';
import { APARTMENT_HOMES, HOUSE_INCOME, PARK_BONUS, PARK_RANGE, ROAD_COST, SHOPS, SHOP_CAP, fmtMoney } from '../sim/economy';
import { groundLevel } from '../sim/terrain';
import { shelfArt, slotName } from './build';
import { $, esc, nf } from './dom';
import { pressedIn } from './press';
import { L, count } from '../i18n';

/** Haritadaki bir pay: hangi yapının üstünde, ne yazar. */
interface Tag { s: Structure; text: string }
/** Şeridin ortası: asıl bilgi (kazanç ya da engel) ve altındaki ayrıntı. */
interface Verdict { big: string; small: string; bad?: boolean; tags: Tag[] }

/** Etiketler yalnız yakından: uzakta üst üste biner, asıl bilgi şeritte kalır (m, kamera uzaklığı). */
const TAG_FAR = 2600;
const SVG = 'http://www.w3.org/2000/svg';
const _v = new Vector3();
const pct = (v: number) => Math.round(v * 100);
const perMin = (v: number) => L(`${nf.format(Math.round(v))} kr/dk`, `${nf.format(Math.round(v))} kr/min`);

export class Placing {
  private el = $('hint');
  private labels = $('labels');
  /** Şeridin parçaları: yalnız değişen yeniden yazılır (basılan düğme silinmesin). */
  private parts: { m: HTMLElement; img: HTMLImageElement; n: HTMLElement; k: HTMLElement; b: HTMLElement } | null = null;
  private last = { n: '', k: '', b: '' };
  private tagBox: HTMLElement | null = null;
  private path: SVGPathElement | null = null;
  private tagEls: HTMLElement[] = [];
  private tags: Tag[] = [];
  private tagKey = '';
  private lines = '';

  constructor(private readonly game: Game) {}

  /** Yapı, taşıma ya da yol kipinde mi (şerit bu kiplerin). */
  get on(): boolean {
    const m = this.game.interaction.mode;
    return m === 'build' || m === 'road';
  }

  /** Şeridi çiz (hud.renderHint çağırır). */
  draw(): void {
    const g = this.game;
    const w = g.world;
    const it = g.interaction;
    if (it.mode !== 'build' && it.mode !== 'road') return;
    const touch = g.renderer.rig.lastTouch;
    const key = (k: string) => (touch ? '' : ` <kbd>${k}</kbd>`);
    const btn = (act: string, label: string, cls = '', on = true, title = '') =>
      `<button data-hint="${act}" class="${cls}" ${on ? '' : 'disabled'}${title ? ` title="${title}" aria-label="${title}"` : ''}>${label}</button>`;
    const grid = btn('grid', `${L('Izgara', 'Grid')}${key('X')}`, g.buildGrid ? 'on' : '', true,
      L('Izgara açıkken yapı yola ve ızgaraya oturur, kapalıyken serbest gezer', 'Grid on: it snaps to roads and the grid; off: it moves freely'));
    let art: string;
    let name: string;
    let sub: string;
    let v: Verdict;
    let buttons: string;
    let back = true;
    if (it.mode === 'build') {
      const mv = it.move !== undefined ? w.structureById(it.move) : undefined;
      v = this.verdict(it.kind, it.x, it.z, mv);
      art = shelfArt(it.kind);
      back = !mv;
      name = mv ? mv.name : slotName(it.kind);
      const price = mv ? w.moveCost(mv) : w.structureCost(g.playerTeam, it.kind);
      sub = !w.economyEnabled ? '' : mv ? L(`taşıma ${fmtMoney(price)}`, `move ${fmtMoney(price)}`) : fmtMoney(price);
      buttons = btn('rotate', `${L('Döndür', 'Rotate')}${key('R')}`) + grid
        + btn('place', mv ? L('Taşı', 'Move') : L('Yerleştir', 'Place'), 'go', it.ok) + btn('cancel', '✕', 'x', true, L('Vazgeç (Esc)', 'Cancel (Esc)'));
    } else {
      const del = !!it.del;
      art = shelfArt(del ? 'roaddel' : 'road');
      name = del ? L('Yol kaldır', 'Remove road') : slotName('road');
      sub = !w.economyEnabled ? '' : del ? L('yarısı iade', 'half back') : `${ROAD_COST} kr/m`;
      v = this.roadVerdict(it, touch);
      const many = w.roads.filter((r) => r.team === g.playerTeam).length > 1;
      const swap = del ? btn('road', L('Yol çiz', 'Draw road'), 'swap') : many ? btn('roaddel', L('Yol kaldır', 'Remove road'), 'swap') : '';
      buttons = swap + (del
        ? btn('place', L('Kaldır', 'Remove'), 'go', it.ok)
        : grid + (it.start ? btn('place', L('Yolu kur', 'Build road'), 'go', it.ok) : touch ? '' : btn('place', L('Başlat', 'Start'), 'go', it.ok)))
        + (it.start ? btn('cancel', L('Baştan', 'Restart')) : btn('cancel', '✕', 'x', true, L('Bitir (Esc)', 'Done (Esc)')));
    }
    this.mount();
    const p = this.parts!;
    if (p.img.getAttribute('src') !== art) p.img.src = art;
    p.m.toggleAttribute('disabled', !back);
    this.write('n', p.n, `<b>${esc(name)}</b><small>${sub}</small>`);
    this.write('k', p.k, `<b>${esc(v.big)}</b>${v.small ? `<small>${esc(v.small)}</small>` : ''}`);
    p.k.classList.toggle('bad', !!v.bad);
    if (!pressedIn(p.b)) this.write('b', p.b, buttons);
    this.tags = v.tags;
  }

  /** Kip bitti: şerit boşalır, etiketler kalkar. */
  clear(): void {
    if (!this.parts) return;
    this.parts = null;
    this.last = { n: '', k: '', b: '' };
    this.el.classList.remove('pstrip');
    this.el.innerHTML = '';
    this.tags = [];
    this.labels.classList.remove('placing');
    this.syncTags();
  }

  private mount(): void {
    if (this.parts) return;
    this.el.classList.add('pstrip');
    this.labels.classList.add('placing');
    this.el.innerHTML = `<button class="ps-m" data-hint="shelf" title="${L('Rafa dön', 'Back to the shelf')}" aria-label="${L('Rafa dön', 'Back to the shelf')}"><img alt="" draggable="false"></button>
      <div class="ps-n"></div><div class="ps-k"></div><div class="ps-b"></div>`;
    const q = <T extends HTMLElement>(s: string) => this.el.querySelector<T>(s)!;
    this.parts = { m: q('.ps-m'), img: q('img'), n: q('.ps-n'), k: q('.ps-k'), b: q('.ps-b') };
  }

  private write(k: 'n' | 'k' | 'b', el: HTMLElement, html: string): void {
    if (this.last[k] === html) return;
    this.last[k] = html;
    el.innerHTML = html;
  }

  // ------------------------------------------------------------------ bu yer ne kazandırır

  private verdict(kind: StructureKind, x: number, z: number, self?: Structure): Verdict {
    const g = this.game;
    const it = g.interaction;
    if (it.mode !== 'build') return { big: '', small: '', tags: [] };
    const touch = g.renderer.rig.lastTouch;
    if (!it.ok) {
      const none = !it.reason;
      return none
        ? { big: touch ? L('Haritada yer seç', 'Pick a spot on the map') : L('Yer seç', 'Pick a spot'), small: touch ? L('dokun, sonra Yerleştir', 'tap, then Place') : L('tıkla ve kur', 'click to build'), tags: [] }
        : { big: it.reason!, small: '', bad: true, tags: [] };
    }
    const w = g.world;
    const team = g.playerTeam;
    const good: Verdict = { big: L('Uygun yer', 'Good spot'), small: touch ? L('Yerleştir\'e dokun', 'tap Place') : L('tıkla ve kur', 'click to build'), tags: [] };
    if (!w.economyEnabled) return good;
    const shop = SHOPS[kind];
    if (shop) {
      const { homes, taken } = w.shopHomes(team, kind, x, z, self);
      const { bonus } = w.shopTrade(team, kind, x, z, self);
      const away = taken ? L(`, ${taken} ev başka dükkâna gidiyor`, `, ${count(taken, 'house')} shop elsewhere`) : '';
      return {
        big: perMin(shop.income * (1 + bonus)),
        small: homes.length
          ? L(`${homes.length} ev yakında, +%${pct(bonus)}${away}`, `${count(homes.length, 'house')} nearby, +${pct(bonus)}%${away}`)
          : L(`yakında ev yok${away}`, `no houses nearby${away}`),
        tags: homes.map((s) => ({ s, text: L(`+%${pct(shop.perHome * (s.kind === 'apartment' ? APARTMENT_HOMES : 1))}`, `+${pct(shop.perHome * (s.kind === 'apartment' ? APARTMENT_HOMES : 1))}%`) })),
      };
    }
    const near = (s: Structure, r: number) => s !== self && s.team === team && s.active && Math.hypot(s.pos.x - x, s.pos.z - z) <= r;
    if (kind === 'park') {
      const homes = w.structures.filter((s) => HOUSE_INCOME[s.kind] && near(s, PARK_RANGE));
      const gain = homes.reduce((a, s) => a + HOUSE_INCOME[s.kind]! * PARK_BONUS, 0);
      const text = L(`+%${pct(PARK_BONUS)} kira`, `+${pct(PARK_BONUS)}% rent`);
      return {
        big: homes.length ? `+${perMin(gain)}` : L('Yakında ev yok', 'No houses nearby'),
        small: homes.length ? L(`${homes.length} evin kirası artar`, `raises the rent of ${count(homes.length, 'house')}`) : L(`${PARK_RANGE} m içindeki evlere yarar`, `helps houses within ${PARK_RANGE} m`),
        tags: homes.map((s) => ({ s, text })),
      };
    }
    const rent = HOUSE_INCOME[kind];
    if (rent) {
      const parks = w.structures.filter((s) => s.kind === 'park' && near(s, PARK_RANGE));
      const units = kind === 'apartment' ? APARTMENT_HOMES : 1;
      const tags: Tag[] = parks.map((s) => ({ s, text: L(`+%${pct(PARK_BONUS)} kira`, `+${pct(PARK_BONUS)}% rent`) }));
      const gains: string[] = [];
      for (const k of Object.keys(SHOPS) as StructureKind[]) {
        const r = SHOPS[k]!;
        let best: Structure | null = null;
        let d = r.range;
        for (const s of w.structures) {
          const e = Math.hypot(s.pos.x - x, s.pos.z - z);
          if (s.kind === k && near(s, r.range) && (!best || e < d)) {
            best = s;
            d = e;
          }
        }
        if (!best) continue;
        // Taşınan ev eski yerinde sayılmaz; pay tavana gelince artmaz
        const now = w.shopHomes(team, k, best.pos.x, best.pos.z, best).homes.reduce((a, h) => a + (h === self ? 0 : h.kind === 'apartment' ? APARTMENT_HOMES : 1), 0);
        const add = Math.min(SHOP_CAP, (now + units) * r.perHome) - Math.min(SHOP_CAP, now * r.perHome);
        if (add < 0.005) continue;
        tags.push({ s: best, text: L(`+%${pct(add)}`, `+${pct(add)}%`) });
        gains.push(k === 'store' ? L(`mağazaya +%${pct(add)}`, `dept. store +${pct(add)}%`) : L(`bakkala +%${pct(add)}`, `corner shop +${pct(add)}%`));
      }
      const people = STRUCTURE_DEFS[kind].population ?? 0;
      return { big: `${self ? '' : '+'}${perMin(rent * (1 + PARK_BONUS * parks.length))}`, small: [L(`${people} kişi`, `${people} people`), ...gains].join(', '), tags };
    }
    if (isMine(kind)) return { ...good, small: L('damarın verimi kurulunca belli olur', 'the yield is known once it is built') };
    return good;
  }

  private roadVerdict(it: Extract<Game['interaction'], { mode: 'road' }>, touch: boolean): Verdict {
    const tags: Tag[] = [];
    const econ = this.game.world.economyEnabled;
    const m = `${Math.round(it.length)} m`;
    if (it.del) {
      return it.ok
        ? { big: L(`Bu yol kalkar, ${m}`, `Removes this road, ${m}`), small: econ ? L(`iade ${fmtMoney(it.cost)}`, `refund ${fmtMoney(it.cost)}`) : '', tags }
        : { big: it.hit !== null && it.hit !== undefined && it.reason ? it.reason : touch ? L('Kaldırılacak yola dokun', 'Tap the road to remove') : L('Kaldırılacak yola tıkla', 'Click the road to remove'),
          small: '', bad: it.hit !== null && it.hit !== undefined, tags };
    }
    if (!it.start) {
      return it.ok
        ? { big: L('Yol buradan başlar', 'The road starts here'), small: touch ? L('dokun', 'tap') : L('tıkla, sonra bitişi seç', 'click, then pick the end'), tags }
        : { big: L('Yolun başını seç', 'Pick where the road starts'), small: it.reason ?? (touch ? L('vurgulu yollarından birine dokun', 'tap one of your highlighted roads') : L('vurgulu yollarından birinin üstüne tıkla', 'click one of your highlighted roads')), tags };
    }
    if (it.ok) return { big: econ ? `${m}, ${fmtMoney(it.cost)}` : m, small: touch ? L('Yolu kur\'a dokun', 'tap Build road') : L('tıkla ve kur', 'click to build'), tags };
    return it.length < 1
      ? { big: L('Yolun sonunu seç', 'Pick where the road ends'), small: touch ? L('haritaya dokun', 'tap the map') : L('haritaya tıkla', 'click the map'), tags }
      : { big: it.reason ?? '', small: m, bad: true, tags };
  }

  // ------------------------------------------------------------------ haritadaki etiketler

  /** Her karede: etiketler evlerin, çizgiler seçilen yerin üstünde kalsın. */
  frame(): void {
    if (!this.tags.length && !this.tagEls.length) return;
    const g = this.game;
    const it = g.interaction;
    if (it.mode !== 'build' || !it.ok || g.renderer.rig.distance > TAG_FAR) {
      if (this.tagBox) this.tagBox.style.display = 'none';
      return;
    }
    this.syncTags();
    if (!this.tagBox) return;
    this.tagBox.style.display = '';
    const cam = g.renderer.camera;
    const W = this.labels.clientWidth;
    const H = this.labels.clientHeight;
    const at = (x: number, y: number, z: number): [number, number, boolean] => {
      _v.set(x, y, z).project(cam);
      return [((_v.x + 1) / 2) * W, ((1 - _v.y) / 2) * H, _v.z < 1 && Math.abs(_v.x) < 1.1 && Math.abs(_v.y) < 1.1];
    };
    const [cx, cy] = at(it.x, groundLevel(it.x, it.z) + 4, it.z);
    let d = '';
    this.tags.forEach((t, i) => {
      const el = this.tagEls[i];
      const p = t.s.pos;
      const [x, y, seen] = at(p.x, p.y + (t.s.kind === 'apartment' || t.s.kind === 'store' ? 17 : 9), p.z);
      el.style.visibility = seen ? '' : 'hidden';
      if (!seen) return;
      el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) translate(-50%, -100%)`;
      d += `M${cx.toFixed(1)} ${cy.toFixed(1)}Q${((cx + x) / 2).toFixed(1)} ${(Math.min(cy, y) - 18).toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    });
    if (d !== this.lines) {
      this.lines = d;
      this.path!.setAttribute('d', d);
    }
  }

  /** Etiket öğeleri listeyle aynı olsun (yalnız liste değişince). */
  private syncTags(): void {
    const key = this.tags.map((t) => `${t.s.id}${t.text}`).join('|');
    if (key === this.tagKey) return;
    this.tagKey = key;
    if (!this.tagBox) {
      this.tagBox = document.createElement('div');
      this.tagBox.className = 'ptags';
      const svg = document.createElementNS(SVG, 'svg');
      this.path = document.createElementNS(SVG, 'path');
      svg.appendChild(this.path);
      this.tagBox.appendChild(svg);
      this.labels.appendChild(this.tagBox);
    }
    for (const el of this.tagEls) el.remove();
    this.tagEls = this.tags.map((t) => {
      const el = document.createElement('div');
      el.textContent = t.text;
      this.tagBox!.appendChild(el);
      return el;
    });
    this.lines = '';
    if (!this.tags.length) this.path!.setAttribute('d', '');
  }
}
