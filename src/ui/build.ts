// İnşa menüsü: maket rafı (2026-12-17, üç taslaktan kullanıcı seçti). Altta çelik raf, üstünde her yapının oyun modelinden küçük
// maketi (public/uretim/raf-<tür>.webp; tools/uretim/yapilar.mjs). Parası yetmeyen yapı boyasız alçı maket, araştırma isteyen yalnız
// çizgi çizim, kasabanın o an ihtiyacı olan makette küçük bayrak. Dört sekme, sekmede en çok dört yapı: telefonda kaydırma yok.
// Ayrıntı kartı (çizim, ölçü, açıklama) masaüstünde fareyle üstüne gelince, telefonda makete basılı tutunca açılır.
// Yer seçerken telefonda raf kapanır; kazanç, düğmeler ve haritadaki paylar placing.ts'te.

import type { Game } from '../game';
import { STRUCTURE_DEFS, isMine, type StructureKind } from '../sim/structures/structure';
import { TECH_BY_ID } from '../sim/tech';
import { HOUSE_INCOME, ROAD_COST, SHOPS, fmtMoney } from '../sim/economy';
import { ROAD_MAX } from '../sim/roads';
import { FIRE_STAFF } from '../sim/structures/fireStation';
import { $, esc, jobDur, nf } from './dom';
import { isCompact } from './layout';
import { structDesc } from './structText';
import { L, count } from '../i18n';

export type BuildTab = 'military' | 'homes' | 'economy' | 'city';
/** Raftaki yer: yapı ya da iki noktayla çizilen yol. */
export type BuildSlot = StructureKind | 'road';

/** Sekmeler ve raftaki dizilim. Çarşı, iş merkezi ve ambar 2026-11-11'de kalktı (eski kayıtlarda duranlar kalır). */
const SHELF: Record<BuildTab, BuildSlot[]> = {
  military: ['airbase', 'aa', 'radar', 'factory'],
  homes: ['smallhouse', 'midhouse', 'house', 'apartment'],
  economy: ['cornershop', 'store', 'mine', 'deepmine'],
  city: ['townhall', 'road', 'firestation', 'park'],
};
const TAB_NAMES: Record<BuildTab, string> = {
  military: L('Askerî', 'Military'), homes: L('Konut', 'Homes'), economy: L('Ekonomi', 'Economy'), city: L('Şehir', 'City'),
};
const TABS = Object.keys(SHELF) as BuildTab[];

/** Yapının durduğu sekme. */
export function buildTabOf(kind: BuildSlot): BuildTab {
  return TABS.find((t) => SHELF[t].includes(kind)) ?? 'city';
}

/** Kartta fiyatla yan yana sığan kısa ad (tam ad ayrıntı kartında). */
const SHORT: Partial<Record<BuildSlot, string>> = {
  aa: L('Uçaksavar', 'Flak battery'), radar: L('Radar', 'Radar'), factory: L('Fabrika', 'Factory'), apartment: L('Apartman', 'Apartments'),
  townhall: L('Belediye', 'Town hall'), firestation: L('İtfaiye', 'Fire station'), road: L('Yol', 'Road'), store: L('Mağaza', 'Dept. store'), deepmine: L('Derin maden', 'Deep mine'),
};
export function slotName(k: BuildSlot): string {
  return SHORT[k] ?? (k === 'road' ? '' : STRUCTURE_DEFS[k].name);
}

/** Maketin (line: çizgi çizimin) resmi. */
export function shelfArt(k: BuildSlot | 'roaddel', line = false): string {
  return `${import.meta.env.BASE_URL}uretim/raf-${k}${line ? '-cizgi' : ''}.webp`;
}

/**
 * Çizimde tabanın köşeleri: en/boy oranı, sol köşenin yüksekliği, ön köşenin yeri, sağ köşenin yüksekliği (0–1). Ölçü çizgileri
 * buraya oturur; değerleri tools/uretim/yapilar.mjs çıktısında verir. Üs, batarya, radar ve fabrikanın maketi tesisin bir parçası: ölçüsü yazıyla.
 */
const EDGES: Partial<Record<BuildSlot, [number, number, number, number]>> = {
  townhall: [1.811, 0.615, 0.659, 0.545],
  firestation: [1.518, 0.669, 0.658, 0.611],
  smallhouse: [1.811, 0.631, 0.612, 0.478],
  midhouse: [1.819, 0.632, 0.612, 0.485],
  house: [1.946, 0.609, 0.611, 0.452],
  apartment: [2.06, 0.543, 0.682, 0.509],
  cornershop: [1.474, 0.695, 0.611, 0.569],
  store: [1.3, 0.724, 0.611, 0.613],
  park: [1.766, 0.646, 0.612, 0.503],
  mine: [2.243, 0.519, 0.668, 0.453],
  deepmine: [1.763, 0.617, 0.67, 0.568],
};

/** Çizimin iki ön kenarına ölçü çizgileri (en ve boy, metre). */
function dimLines(k: StructureKind): string {
  const e = EDGES[k];
  if (!e) return '';
  const [ratio, l, b, r] = e;
  const W = 150;
  const H = W / ratio;
  const d = STRUCTURE_DEFS[k];
  const line = (x0: number, y0: number, x1: number, y1: number, m: number): string => {
    const n = Math.hypot(x1 - x0, y1 - y0);
    const nx = (y0 - y1) / n;
    const ny = (x1 - x0) / n;
    const at = (x: number, y: number, o: number) => `${(x + nx * o).toFixed(1)} ${(y + ny * o).toFixed(1)}`;
    const t = at((x0 + x1) / 2, (y0 + y1) / 2, 15).split(' ');
    const deg = (Math.atan2(y1 - y0, x1 - x0) * 57.296).toFixed(1);
    return `<path d="M${at(x0, y0, 7)}L${at(x1, y1, 7)}M${at(x0, y0, 3)}L${at(x0, y0, 10)}M${at(x1, y1, 3)}L${at(x1, y1, 10)}"/>`
      + `<text x="${t[0]}" y="${t[1]}" transform="rotate(${deg} ${t[0]} ${t[1]})">${Math.round(m)} m</text>`;
  };
  return `<svg viewBox="-16 0 ${W + 32} ${(H + 26).toFixed(1)}" aria-hidden="true">${line(0, l * H, b * W, H, d.halfW * 2)}${line(b * W, H, W, r * H, d.halfL * 2)}</svg>`;
}

const FLAG = '<svg viewBox="0 0 22 30" aria-hidden="true"><path d="M4 2v27"/><path d="M5 3l15 5.5L5 14z"/></svg>';

interface CardEls { root: HTMLElement; img: HTMLImageElement; name: HTMLElement; cost: HTMLElement; line: HTMLElement; n: HTMLElement }

const put = (el: HTMLElement, text: string): void => {
  if (el.textContent !== text) el.textContent = text;
};

export class BuildBar {
  isOpen = false;
  private el = $('buildbar');
  private box: HTMLElement;
  private info: HTMLElement;
  private sheet: HTMLElement;
  private next = 0;
  private tab: BuildTab = 'military';
  /** Rafta duran sekme ve kartları: raf yarım saniyede bir tazelenir ama kart yeniden kurulmaz, yalnız değişen yazısı yazılır. */
  private shown: BuildTab | null = null;
  private cards = new Map<BuildSlot, CardEls>();
  private lastInfo = '';
  /** Ayrıntı kartındaki yapı. */
  private peek: BuildSlot | null = null;
  private lastSheet = '';
  private peekTimer = 0;
  /** Basılı tutma ayrıntıyı açtı: parmak kalkınca gelen tıklama yapıyı seçmesin. */
  private held = false;
  private warm = false;

  constructor(private readonly game: Game) {
    this.el.innerHTML = `
      <div class="btabs">${TABS.map((t) => `<button data-tab="${t}">${TAB_NAMES[t]}</button>`).join('')}</div>
      <div class="bcards"></div>
      <p class="binfo"><span></span></p>
      <button class="bclose" data-act="close" title="${L('Kapat', 'Close')}" aria-label="${L('Kapat', 'Close')}">✕</button>
      <div class="bsheet hidden"></div>`;
    this.box = this.el.querySelector('.bcards')!;
    this.info = this.el.querySelector('.binfo span')!;
    this.sheet = this.el.querySelector('.bsheet')!;
    this.el.addEventListener('click', (e) => {
      if (this.held) {
        this.held = false;
        return;
      }
      const t = e.target as HTMLElement;
      const b = t.closest<HTMLButtonElement>('button[data-kind]');
      if (b) {
        this.pick(b.dataset.kind as BuildSlot | 'roaddel');
        return;
      }
      const tab = t.closest<HTMLButtonElement>('button[data-tab]');
      if (tab) {
        this.tab = tab.dataset.tab as BuildTab;
        this.hideSheet();
        this.render();
        return;
      }
      if (t.closest('[data-act="close"]')) this.close();
    });
    this.bindSheet();
  }

  toggle(): void {
    if (this.isOpen) this.close();
    else this.open();
  }

  open(tab?: BuildTab): void {
    if (tab) this.tab = tab;
    this.isOpen = true;
    this.el.classList.remove('hidden');
    this.game.planner.close();
    this.game.layout.tuck();
    this.render();
    // Öteki sekmelerin maketleri de insin: sekme değişince raf boş görünmesin
    if (this.warm) return;
    this.warm = true;
    for (const t of TABS) for (const k of SHELF[t]) new Image().src = shelfArt(k);
  }

  close(): void {
    this.isOpen = false;
    this.el.classList.add('hidden');
    this.hideSheet();
    if (this.game.interaction.mode === 'build' || this.game.interaction.mode === 'road') this.game.stopPlacing();
  }

  /** Kip dışarıdan değişince (panelden "Yol ekle", şeritten rafa dönüş) kartları tazele. */
  refresh(): void {
    if (this.isOpen) this.render();
  }

  update(): void {
    if (!this.isOpen) return;
    const mode = this.game.interaction.mode;
    // Telefonda yan panel açılınca (yapıya dokunuldu) raf çekilir: ikisi aynı yerde
    if (isCompact() && this.game.layout.anyOpen && mode !== 'build' && mode !== 'road') {
      this.close();
      return;
    }
    const now = performance.now();
    if (now < this.next) return;
    this.next = now + 500;
    this.render();
  }

  /** Maket seçildi: yer seçmeye geç. Araştırma isteyen yapıda araştırma ağacı açılır. */
  private pick(k: BuildSlot | 'roaddel'): void {
    const g = this.game;
    this.hideSheet();
    if (k === 'roaddel') g.beginRoad(true);
    else if (k === 'road') g.beginRoad();
    else if (this.lockedBy(k)) {
      this.close();
      g.modals.openTech(this.lockedBy(k)!);
      return;
    } else g.beginBuild(k);
    this.render();
  }

  private lockedBy(k: BuildSlot): string | null {
    const r = k === 'road' ? undefined : STRUCTURE_DEFS[k].requires;
    return r && !this.game.world.teams[this.game.playerTeam].research.has(r) ? r : null;
  }

  private cost(k: BuildSlot): number {
    return k === 'road' ? 0 : this.game.world.structureCost(this.game.playerTeam, k);
  }

  private poor(k: BuildSlot): boolean {
    const w = this.game.world;
    return w.economyEnabled && w.teams[this.game.playerTeam].money < this.cost(k);
  }

  /** Kasabanın o anki açık ihtiyacı: sekme başına en çok bir yapı (makette bayrak, sekmede işaret). Yalnız olguyu yazar. */
  private need(tab: BuildTab): { k: BuildSlot; why: string } | null {
    const w = this.game.world;
    const team = this.game.playerTeam;
    const mine = w.structures.filter((s) => s.team === team && !s.destroyed);
    const has = (k: StructureKind) => mine.some((s) => s.kind === k);
    const can = (k: BuildSlot, why: string) => (this.poor(k) || this.lockedBy(k) ? null : { k, why });
    const homes = mine.filter((s) => s.def.population);
    if (tab === 'military') {
      if (!has('aa')) return can('aa', L('bataryan yok', 'no battery yet'));
      if (!has('radar')) return can('radar', L('radarın yok', 'no radar yet'));
    } else if (tab === 'homes') {
      if (!w.personnelOn(team)) return null;
      const free = w.crewFree(team);
      const coming = homes.reduce((a, s) => a + (s.build < 1 ? s.def.population! : 0), 0);
      if (free + coming > 2 || !has('townhall')) return null;
      const best = [...SHELF.homes].reverse().find((k) => !this.poor(k));
      return best ? { k: best, why: free > 0 ? L(`boşta ${free} kişi kaldı`, `only ${free} people free`) : L('boşta kimse yok', 'nobody is free') } : null;
    } else if (tab === 'economy') {
      if (!w.economyEnabled) return null;
      if (!mine.some((s) => isMine(s.kind))) return can('mine', L('madenin yok', 'no mine yet'));
      if (homes.length >= 3 && !has('cornershop') && !has('store')) return can('cornershop', L('dükkânın yok', 'no shop yet'));
    } else {
      if (!has('townhall')) return can('townhall', L('yollar buradan başlar', 'roads start here'));
      if (homes.length >= 6 && !has('firestation') && this.staffed()) return can('firestation', L('itfaiyen yok', 'no fire station yet'));
    }
    return null;
  }

  /** İtfaiyenin istediği kadro boşta mı. */
  private staffed(): boolean {
    const w = this.game.world;
    return !w.personnelOn(this.game.playerTeam) || w.crewFree(this.game.playerTeam) >= FIRE_STAFF[1];
  }

  /** Karttaki tek kısa bilgi: yapının asıl işi. */
  private fact(k: BuildSlot): string {
    const w = this.game.world;
    const econ = w.economyEnabled;
    switch (k) {
      case 'airbase': return L('pist, 24 uçak', 'runway, 24 aircraft');
      case 'aa': return L('iki topla başlar', 'starts with two guns');
      case 'radar': return L('erken ihbar', 'early warning');
      case 'factory': return L('uçak ve top üretir', 'builds planes, guns');
      case 'mine': return econ ? L('verim yere göre', 'yield varies') : L('gelir getirmez', 'no income');
      case 'deepmine': return econ ? L('damar en az orta', 'average vein or better') : L('gelir getirmez', 'no income');
      case 'townhall': return L('ana cadde açar', 'opens a main street');
      case 'road': return w.roads.some((r) => r.team === this.game.playerTeam) ? L('evler için', 'for homes') : L('önce belediye', 'town hall first');
      case 'firestation': return this.staffed() ? L('yakını onarır', 'repairs nearby') : L(`${FIRE_STAFF[1]} boşta kişi ister`, `needs ${FIRE_STAFF[1]} free people`);
      case 'park': return econ ? L('evlere +%10 kira', 'homes +10% rent') : L('kasabayı süsler', 'greens the town');
      case 'cornershop':
      case 'store': return econ ? L(`+${SHOPS[k]!.income} kr/dk`, `+${SHOPS[k]!.income} kr/min`) : L('kasabayı süsler', 'livens the town');
      default: {
        const n = STRUCTURE_DEFS[k].population ?? 0;
        const rent = econ ? `, +${HOUSE_INCOME[k] ?? 0} kr/${L('dk', 'min')}` : '';
        return L(`${n} kişi${rent}`, `${n} people${rent}`);
      }
    }
  }

  private render(): void {
    const g = this.game;
    const w = g.world;
    const team = w.teams[g.playerTeam];
    const it = g.interaction;
    const active = it.mode === 'build' ? it.kind : it.mode === 'road' ? (it.del ? 'roaddel' : 'road') : null;
    this.el.classList.toggle('placing', !!active);
    if (this.shown !== this.tab) this.stock();
    const need = this.need(this.tab);
    for (const b of this.el.querySelectorAll<HTMLElement>('.btabs button')) {
      const t = b.dataset.tab as BuildTab;
      b.classList.toggle('active', t === this.tab);
      b.classList.toggle('need', t !== this.tab && !!this.need(t));
    }
    const roads = w.roads.filter((r) => r.team === g.playerTeam).length;
    for (const [k, c] of this.cards) {
      const locked = !!this.lockedBy(k);
      const poor = !locked && this.poor(k);
      const flag = need?.k === k;
      const n = k === 'road' ? 0 : w.structures.filter((s) => s.team === g.playerTeam && s.kind === k && !s.destroyed).length;
      c.root.classList.toggle('active', active === k);
      c.root.classList.toggle('poor', poor);
      c.root.classList.toggle('locked', locked);
      c.root.classList.toggle('flag', flag);
      c.root.classList.toggle('short', k === 'firestation' && !this.staffed());
      const src = shelfArt(k, locked);
      if (c.img.getAttribute('src') !== src) c.img.src = src;
      put(c.cost, !w.economyEnabled ? '' : k === 'road' ? `${ROAD_COST} kr/m` : fmtMoney(this.cost(k)));
      put(c.line, locked ? L('araştırma ister', 'needs research')
        : poor ? L(`${fmtMoney(this.cost(k) - team.money)} eksik`, `${fmtMoney(this.cost(k) - team.money)} short`)
          : flag ? need.why : this.fact(k));
      put(c.n, n ? String(n) : '');
    }
    const del = this.box.querySelector<HTMLButtonElement>('.bdel');
    if (del) {
      del.disabled = roads < 2;
      del.classList.toggle('active', active === 'roaddel');
    }
    // Alt satır (masaüstü): boştaki personel; inşaat sürüyorsa sayısı, yoksa gelir
    const busy = w.structures.filter((s) => s.team === g.playerTeam && s.build < 1 && !s.destroyed).length;
    const income = w.economyEnabled ? w.houseRate(g.playerTeam) + w.shopRate(g.playerTeam) + w.mineRate(g.playerTeam) : 0;
    const info = [
      w.personnelOn(g.playerTeam) ? L(`<b>${nf.format(w.crewFree(g.playerTeam))}</b> kişi boşta`, `<b>${nf.format(w.crewFree(g.playerTeam))}</b> people free`) : '',
      busy ? L(`<b>${busy}</b> inşaat sürüyor`, `<b>${count(busy, 'building')}</b> under way`)
        : w.economyEnabled ? L(`gelir <b>${fmtMoney(income)}/dk</b>`, `income <b>${fmtMoney(income)}/min</b>`) : '',
    ].filter(Boolean).join(', ');
    if (info !== this.lastInfo) {
      this.lastInfo = info;
      this.info.innerHTML = info;
    }
    if (this.peek) this.drawSheet();
  }

  /** Sekmenin maketlerini rafa diz. */
  private stock(): void {
    this.shown = this.tab;
    this.cards.clear();
    this.box.innerHTML = SHELF[this.tab].map((k, i) => {
      const card = `<button class="bcard" data-kind="${k}" style="--i:${i}">
        <span class="bm"><img alt="" draggable="false">${FLAG}</span><i class="bn"></i>
        <span class="bt"><b>${esc(slotName(k))}</b><span class="cost"></span><small></small></span></button>`;
      return k !== 'road' ? card : `<div class="bslot">${card}<button class="bdel" data-kind="roaddel"
        title="${L('Bir yol parçasını kaldır: bedelinin yarısı geri döner', 'Remove a piece of road: half its cost comes back')}">${L('Kaldır', 'Remove')}</button></div>`;
    }).join('');
    for (const root of this.box.querySelectorAll<HTMLElement>('.bcard')) {
      const q = <T extends HTMLElement>(s: string) => root.querySelector<T>(s)!;
      this.cards.set(root.dataset.kind as BuildSlot, { root, img: q('img'), name: q('b'), cost: q('.cost'), line: q('small'), n: q('.bn') });
    }
  }

  // ------------------------------------------------------------------ ayrıntı kartı

  private bindSheet(): void {
    const kindAt = (e: Event) => ((e.target as HTMLElement).closest<HTMLElement>('.bcard')?.dataset.kind ?? null) as BuildSlot | null;
    this.el.addEventListener('pointerover', (e) => {
      if (e.pointerType !== 'mouse') return;
      const k = kindAt(e);
      window.clearTimeout(this.peekTimer);
      if (!k) this.hideSheet();
      else if (this.peek) this.showSheet(k);
      else this.peekTimer = window.setTimeout(() => this.showSheet(k), 180);
    });
    this.el.addEventListener('pointerleave', (e) => {
      if (e.pointerType === 'mouse') this.hideSheet();
    });
    // Dokunmatikte basılı tutunca açılır, sıradaki dokunuşta kapanır
    let x0 = 0;
    let y0 = 0;
    this.el.addEventListener('pointerdown', (e) => {
      this.held = false;
      if (e.pointerType === 'mouse') return;
      this.hideSheet();
      const k = kindAt(e);
      if (!k) return;
      x0 = e.clientX;
      y0 = e.clientY;
      this.peekTimer = window.setTimeout(() => {
        this.held = true;
        this.showSheet(k);
      }, 420);
    });
    this.el.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse' && !this.held && Math.hypot(e.clientX - x0, e.clientY - y0) > 12) window.clearTimeout(this.peekTimer);
    });
    for (const ev of ['pointerup', 'pointercancel'] as const) {
      this.el.addEventListener(ev, (e) => {
        if (e.pointerType !== 'mouse') window.clearTimeout(this.peekTimer);
      });
    }
    this.el.addEventListener('contextmenu', (e) => e.preventDefault());
    document.getElementById('viewport')?.addEventListener('pointerdown', () => this.hideSheet());
  }

  private hideSheet(): void {
    window.clearTimeout(this.peekTimer);
    if (!this.peek) return;
    this.peek = null;
    this.sheet.classList.add('hidden');
  }

  private showSheet(k: BuildSlot): void {
    const card = this.cards.get(k)?.root;
    if (!this.isOpen || !card) return;
    this.peek = k;
    this.sheet.classList.remove('hidden');
    this.drawSheet();
    // Kartın üstünde ortalanır, ekrandan ve panellerden taşmaz
    const bar = this.el.getBoundingClientRect();
    const r = card.getBoundingClientRect();
    const w = this.sheet.offsetWidth;
    const mid = r.left + r.width / 2 - bar.left;
    const left = Math.max(0, Math.min(bar.width - w, mid - w / 2));
    this.sheet.style.left = `${left.toFixed(0)}px`;
    this.sheet.style.setProperty('--uc', `${(mid - left).toFixed(0)}px`);
  }

  private drawSheet(): void {
    const k = this.peek!;
    const w = this.game.world;
    const team = this.game.playerTeam;
    const econ = w.economyEnabled;
    const d = k === 'road' ? null : STRUCTURE_DEFS[k];
    const lock = this.lockedBy(k);
    const size = d && !EDGES[k] ? `${nf.format(Math.round(d.halfW * 2))} × ${nf.format(Math.round(d.halfL * 2))} m` : '';
    const facts = (d
      ? [econ ? fmtMoney(this.cost(k)) : '', jobDur(w.instant(team, 'build'), d.buildTime), size]
      : [econ ? `${ROAD_COST} kr/m` : '', L('hemen biter', 'built at once'), L(`en çok ${ROAD_MAX} m`, `up to ${ROAD_MAX} m`)]).filter(Boolean).join(', ');
    const desc = d ? structDesc(w, team, k as StructureKind)
      : L('Mevcut bir yoldan başlayan sokak: başlangıcı ve ucu seç. Evler, dükkânlar ve itfaiye yolların yanına kurulur.',
        'A street that starts from an existing road: pick its start and its end. Homes, shops and the fire station go beside roads.');
    const html = `<div class="bs-d"><img src="${shelfArt(k, true)}" alt="">${d ? dimLines(d.kind) : ''}</div>
      <div class="bs-t"><b>${esc(d ? d.name : slotName(k))}</b><em>${facts}</em><p>${esc(desc)}</p>${
        lock ? `<p class="w">${L('Araştırma ister', 'Needs research')}: ${esc(TECH_BY_ID[lock].name)}</p>` : ''}</div>`;
    if (html === this.lastSheet) return;
    this.lastSheet = html;
    this.sheet.innerHTML = html;
  }
}
