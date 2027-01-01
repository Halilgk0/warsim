// Özelleştirme (2026-12-10; sahnesi 2026-12-27): ana menüden açılan uçak görünümleri penceresi. Solda ülke sekmeleri ve uçaklar, ortada
// uçağın durduğu kapalı sergi hangarı (render/showroom.ts: uçak tekerlekleri üstünde, sürükleyince çevresinde kamera döner), sağda uçağın
// görünümleri ve standart boya (nadirlik, kaç uçakta bulunduğu). Karta dokunmak önizler, "Kuşan" seçer (skins.ts; seçim hesaba yazılır,
// looksSync.ts). Görünümler günlük mağazada hangar anahtarıyla alınır (ui/shop.ts): sahip olunmayan kilitli, önizlenir ama kuşanılmaz.
// Gece kipinde hangarın lambaları ve süslerin ışıkları yanar. Görüntü değişmiyorken çizilmez (telefon ısınmasın); süslerin ampulleri
// kıpırdıyorsa saniyede 30 kare. Hangar çizilemezse (internet yok, eski ekran kartı) uçağın hazır resmi durur.

import * as THREE from 'three';
import { SPEC_LIST, originName, type AircraftSpec } from '../sim/aircraft/specs';
import { aircraftNode } from '../sim/tech';
import { NATIONS, nationOf, type NationId } from '../sim/nations';
import { quietShaders } from '../render/warm';
import { ensurePaint, ensureSkin, wantRich } from '../render/models';
import { canReveal } from '../render/reveal';
import { SHOW_TILT, Showroom, dropRoom, loadRoom } from '../render/showroom';
import { RICH } from '../platform';
import { RARITY, SKINS, collection, equipSkin, equippedCount, equippedSkin, ownsSkin, skinCount, skinsFor, type SkinDef } from '../skins';
import { KEY_COST, type ShopOffer } from '../net/shop';
import { KEY_ICON } from '../hangarKeys';
import { frameGap, saveSettings, settings } from './settings';
import { SHOP_ICON, SHOP_ON, todayOffers } from './shop';
import { Turntable } from './turn';
import { esc } from './dom';
import { L } from '../i18n';

/** Yıldızın köşeleri (merkez 10,10; dış yarıçap 8,6, iç 3,3): ABD ve Sovyet işaretleri. */
const STAR = 'M10 1.4L11.93 7.34H18.18L13.13 11.02L15.05 16.96L10 13.29L4.95 16.96L6.87 11.02L1.82 7.34H8.07Z';

/**
 * Ülke sekmelerinde uçakların ulusal işareti (2026-12-18, kullanıcı: sağ üstteki ülkeler kötü duruyordu): RAF'ın sarı halkalı A1
 * yuvarlağı, ABD'nin mavi daire içindeki beyaz yıldızı, Luftwaffe'nin beyaz kenarlı Balkenkreuz'u, Sovyet kızıl yıldızı (beyaz
 * kenarlı), Japon hinomarusu (koyu yeşil gövdedeki gibi beyaz halkalı). Elle yazılmış SVG, dosya inmez.
 */
const NATION_MARK: Record<NationId, string> = {
  uk: '<circle cx="10" cy="10" r="9.4" fill="#e3bd3c"/><circle cx="10" cy="10" r="8.1" fill="#25428a"/><circle cx="10" cy="10" r="5.4" fill="#f3efe4"/><circle cx="10" cy="10" r="2.7" fill="#c53a2e"/>',
  us: `<circle cx="10" cy="10" r="9.4" fill="#273a76"/><path d="${STAR}" fill="#f3efe4"/>`,
  de: '<path d="M1 6.6H6.6V1H13.4V6.6H19V13.4H13.4V19H6.6V13.4H1Z" fill="#f3efe4"/><path d="M1 8.3H8.3V1H11.7V8.3H19V11.7H11.7V19H8.3V11.7H1Z" fill="#151515"/>',
  su: `<path d="${STAR}" transform="translate(10 10.6) scale(1.07) translate(-10 -10)" fill="#c8302a" stroke="#f3efe4" stroke-width="1.1" stroke-linejoin="round"/>`,
  jp: '<circle cx="10" cy="10" r="9.4" fill="#f3efe4"/><circle cx="10" cy="10" r="8" fill="#c4302b"/>',
};

/** Uçağın bugünkü dörtlüde olan ve sahip olunmayan görünümü (listede mağaza işareti). */
const offerFor = (offers: ShopOffer[], spec: string): ShopOffer | undefined => offers.find((o) => o.spec === spec && !ownsSkin(spec, o.skin));

/** Kilitli görünüm bugün mağazadaysa kartta "Bugün mağazada" ve fiyatı: mağazayı o görünümün bölmesinde açar (2026-12-18). */
const saleButton = (o: ShopOffer): string =>
  `<button class="cz-sale" data-cz="sale" data-v="${esc(o.skin)}" title="${L('Günlük mağazada bu görünümün bölmesini aç', 'Open this look in the daily shop')}">`
  + `${SHOP_ICON}<span>${L('Bugün mağazada', 'In shop today')}</span><em><img src="${KEY_ICON}" alt="${L('anahtar', 'keys')}">${KEY_COST[o.rarity]}</em></button>`;

const inTree = (s: AircraftSpec): boolean => {
  const node = aircraftNode(s.id);
  return !!node && !node.future && s.playable;
};

/** Çizilecek en çok nokta (Düşük, Orta, Yüksek): pencere büyüdükçe çözünürlük buna göre iner. */
const TOUCH = matchMedia('(pointer: coarse)').matches;
const PIXELS = TOUCH ? [0.7e6, 1.1e6, 1.6e6] : [1.0e6, 2.0e6, 3.0e6];
const level = (): 0 | 1 | 2 => ({ low: 0, medium: 1, high: 2, ultra: 2 } as const)[settings.graphics.quality];
/** Pencere açılınca kameranın uçağa yaklaşma süresi (sn). */
const APPROACH = 1.1;

/** Nadirlik yıldızları (yaygın bir, efsanevi beş): dolu ve sönük (☆ kimi yazı tiplerinde ★ gibi dolu çiziliyor). */
export const stars = (n: number) => '★'.repeat(n) + (n < 5 ? `<span class="cz-off">${'★'.repeat(5 - n)}</span>` : '');

export class CustomizeBox {
  isOpen = false;
  /** Günlük mağazayı açar (game.ts bağlar): görünümler oradan alınır. */
  /** Mağazaya geç; focus: bugünkü dörtlüdeki görünüm (bölmesi açılır). */
  onShop: ((focus?: { spec: string; skin: string }) => void) | null = null;
  /** Ana menüde seçili ülke (pencere o ülkenin sekmesiyle açılır). */
  nation: NationId | undefined;
  private readonly el: HTMLElement;
  private renderer: THREE.WebGLRenderer | null = null;
  private room: Showroom | null = null;
  private readonly table = new Turntable({ tilt: SHOW_TILT, zoom: [0.85, 2.8] });
  private spec: AircraftSpec | null = null;
  /** Önizlenen görünüm ('' standart boya). */
  private look = '';
  private origin = '';
  private night = true;
  /** Işığın şimdiki yeri (0 gündüz, 1 gece): düğmeye basınca yumuşak geçer. */
  private nightNow = 1;
  private raf = 0;
  private last = 0;
  private lastRaf = 0;
  private readonly t0 = performance.now();
  /** Sahneye konan her uçak ya da görünüm: geç gelen eskisi atlanır. */
  private turn = 0;
  /** Görüntü değişti: durağan sahne de bir kez çizilir. */
  private dirty = true;
  private opened = 0;
  private size = '';
  private ratio = 1;
  private slow = 0;
  /** Süren derlemeler: pencere kapanınca çizici ancak onlar bitince bırakılır (three.js yoklarken malzemeyi bulamayıp hata veriyordu). */
  private busy: Promise<unknown> = Promise.resolve();
  private readonly list: AircraftSpec[];
  private readonly origins: string[];

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'customize';
    this.el.className = 'cz hidden';
    (document.getElementById('mainmenu') ?? document.body).after(this.el);
    this.list = SPEC_LIST.filter(inTree);
    this.origins = [...NATIONS.map((n) => n.origin), ...new Set(this.list.map((s) => s.origin))]
      .filter((o, i, a) => a.indexOf(o) === i && this.list.some((s) => s.origin === o));

    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.close();
      e.stopPropagation();
    });
    window.addEventListener('resize', () => (this.dirty = true));
  }

  /** nation: ana menüde seçili ülke (pencere ilk açılışta o ülkenin sekmesiyle ve avcısıyla açılır); focus: açılınca gösterilecek uçak. */
  open(nation?: NationId, focus?: { spec: string; look: string }): void {
    this.isOpen = true;
    this.el.classList.remove('hidden');
    if (nation) this.nation = nation;
    const own = nationOf(nation ?? this.nation);
    const fs = focus ? this.list.find((x) => x.id === focus.spec) : undefined;
    if (fs) {
      this.spec = fs;
      this.origin = fs.origin;
    }
    if (!this.origin) this.origin = own?.origin && this.origins.includes(own.origin) ? own.origin : this.origins[0];
    this.el.innerHTML = this.html();
    this.openStage();
    const first = this.spec && this.spec.origin === this.origin ? this.spec : (own ? SPEC_LIST.find((s) => s.id === own.fighter && s.origin === this.origin) : undefined) ?? this.list.find((s) => s.origin === this.origin)!;
    this.show(first);
    if (fs && focus) this.setLook(focus.look);
    this.el.querySelector<HTMLElement>('.cz-card')?.focus({ preventScroll: true });
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.el.classList.add('hidden');
    this.dropStage();
  }

  private html(): string {
    const tabs = this.origins.map((o) => {
      const id = NATIONS.find((n) => n.origin === o)?.id;
      const mark = id ? `<svg class="cz-mark" viewBox="0 0 20 20" aria-hidden="true">${NATION_MARK[id]}</svg>` : '';
      return `<button data-cz="nat" data-v="${esc(o)}">${mark}<b>${esc(originName(o))}</b></button>`;
    }).join('');
    return `<div class="cz-card" tabindex="-1">
      <div class="cz-head">
        <div class="cz-title"><h2>${L('Özelleştirme', 'Customise')}</h2></div>
        <div class="cz-nats">${tabs}</div>
        <button class="close" data-cz="close" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button>
        <p class="cz-desc">${L('Her uçağın kendi görünümleri var; günlük mağazada her gün dördü çıkar. Kuşandığın görünüm oyunda kendi uçaklarında görünür.', 'Every aircraft has its own looks; the daily shop offers four of them each day. The one you equip appears on your own aircraft in game.')}</p>
      </div>
      <div class="cz-body">
        <div class="cz-list"></div>
        <div class="cz-stage">
          <img class="cz-wait" alt="" onerror="this.removeAttribute('src')">
          <div class="cz-cap"><b></b><small></small></div>
          <div class="cz-tools">
            <button data-cz="night" title="${L('Gece ve gündüz', 'Night and day')}"></button>
          </div>
          <span class="cz-hint"></span>
        </div>
        <div class="cz-side">
          <div class="cz-skins"></div>
          <div class="cz-foot">
            <label class="cz-show"><input type="checkbox" data-cz="show"${settings.graphics.festive ? ' checked' : ''}><span>${L('Oyunda göster', 'Show in game')}</span></label>
            <p class="cz-note"><span class="cz-coll"></span> <span class="cz-count"></span></p>
            ${SHOP_ON ? `<button class="cz-boxbtn" data-cz="shop">${SHOP_ICON}<span>${L('Günlük mağazaya git', 'Go to the daily shop')}</span></button>` : ''}
          </div>
        </div>
      </div>
    </div>`;
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    if (t === this.el) {
      this.close();
      return;
    }
    const b = t.closest<HTMLElement>('[data-cz]');
    if (!b) return;
    switch (b.dataset.cz) {
      case 'close':
        this.close();
        return;
      case 'nat': {
        this.origin = b.dataset.v!;
        const s = this.list.find((x) => x.origin === this.origin);
        if (s) this.show(s);
        return;
      }
      case 'ac': {
        const s = SPEC_LIST.find((x) => x.id === b.dataset.v);
        if (s) this.show(s);
        return;
      }
      case 'look':
        // Kartın kendisi önizler; düğmesi (kuşan) ayrı
        if (t.closest('[data-cz="equip"]')) return;
        this.setLook(b.dataset.v ?? '');
        return;
      case 'equip':
        if (!this.spec || (b.dataset.v && !ownsSkin(this.spec.id, b.dataset.v))) return;
        equipSkin(this.spec.id, b.dataset.v || null);
        this.setLook(b.dataset.v ?? '');
        this.renderList();
        return;
      case 'shop':
        this.close();
        this.onShop?.();
        return;
      case 'sale':
        if (!this.spec || !b.dataset.v) return;
        this.close();
        this.onShop?.({ spec: this.spec.id, skin: b.dataset.v });
        return;
      case 'night':
        this.night = !this.night;
        this.nightButton();
        return;
      case 'show': {
        const on = (b as HTMLInputElement).checked;
        settings.graphics.festive = on;
        saveSettings();
        return;
      }
    }
  }

  /** Uçağı seç: liste, kartlar ve model. Önizleme: kuşanılmış görünüm, yoksa en nadiri (süsler hemen görünsün); hiç görünümü yoksa kendi boyası. */
  private show(spec: AircraftSpec): void {
    this.spec = spec;
    this.origin = spec.origin;
    const eq = equippedSkin(spec);
    const own = skinsFor(spec);
    this.look = eq?.id ?? own[own.length - 1]?.id ?? '';
    for (const b of this.el.querySelectorAll<HTMLElement>('[data-cz="nat"]')) b.classList.toggle('active', b.dataset.v === this.origin);
    this.renderList();
    this.renderSkins();
    this.nightButton();
    this.stage();
    const cap = this.el.querySelector('.cz-cap');
    if (cap) {
      cap.querySelector('b')!.textContent = spec.abbr;
      cap.querySelector('small')!.textContent = spec.name;
    }
  }

  private setLook(id: string): void {
    this.look = id;
    this.renderSkins();
    this.stage();
  }

  private renderList(): void {
    const box = this.el.querySelector<HTMLElement>('.cz-list');
    if (!box) return;
    const keep = box.scrollTop;
    const base = import.meta.env.BASE_URL;
    const offers = todayOffers();
    box.innerHTML = this.list.filter((s) => s.origin === this.origin).map((s) => {
      const eq = equippedSkin(s);
      const have = skinsFor(s).filter((k) => ownsSkin(s.id, k.id)).length;
      const sale = offerFor(offers, s.id);
      // Sağda: bugün mağazada, sende olan görünümler, kuşanılan görünüm (nadirlik renginde)
      const saleName = sale ? SKINS[sale.skin]?.name ?? '' : '';
      const marks = (sale ? `<i class="cz-shopmark" title="${esc(L(`Bugün mağazada: ${saleName}`, `In the shop today: ${saleName}`))}">${SHOP_ICON}</i>` : '')
        + (have ? `<em class="cz-have" title="${L('Sende olan görünümler', 'Looks you own')}">${have}/${skinsFor(s).length}</em>` : '')
        + (eq ? `<i class="cz-dot r-${eq.rarity}" title="${esc(L(`Kuşanıldı: ${eq.name} · ${eq.variant}`, `Equipped: ${eq.name} · ${eq.variant}`))}">✓</i>` : '');
      return `<button class="cz-ac${s === this.spec ? ' active' : ''}" data-cz="ac" data-v="${s.id}">
        <img src="${base}uretim/kart-${s.id}.webp" alt="" decoding="async" loading="lazy" onerror="this.remove()">
        <span><b>${esc(s.abbr)}</b><small>${esc(s.name)}</small></span>${marks ? `<span class="cz-marks">${marks}</span>` : ''}</button>`;
    }).join('');
    box.scrollTop = keep;
    const n = equippedCount();
    const c = this.el.querySelector('.cz-count');
    if (c) c.textContent = n ? L(`Kuşanılan: ${n} uçak.`, `Equipped: ${n} aircraft.`) : '';
    const col = collection();
    const cc = this.el.querySelector('.cz-coll');
    if (cc) cc.textContent = L(`Koleksiyon: ${col.have} / ${col.total} görünüm.`, `Collection: ${col.have} / ${col.total} looks.`);
    if (this.spec) box.querySelector<HTMLElement>('.cz-ac.active')?.scrollIntoView({ block: 'nearest' });
  }

  private renderSkins(): void {
    const box = this.el.querySelector<HTMLElement>('.cz-skins');
    const spec = this.spec;
    if (!box || !spec) return;
    const eq = equippedSkin(spec)?.id ?? '';
    const offers = todayOffers();
    const card = (id: string, title: string, sub: string, desc: string, tag: string, cls: string) => {
      const on = this.look === id;
      const worn = eq === id;
      const locked = !!id && !ownsSkin(spec.id, id);
      const sale = locked ? offers.find((o) => o.spec === spec.id && o.skin === id) : undefined;
      return `<div class="cz-skin ${cls}${on ? ' active' : ''}${locked ? ' locked' : ''}${sale ? ' sale' : ''}" data-cz="look" data-v="${id}" role="button" tabindex="0">
        <div class="cz-sk-top">${tag}${on ? `<em class="cz-pv">${L('Önizleme', 'Preview')}</em>` : ''}</div>
        <b>${esc(title)}</b>${sub ? `<small class="cz-var">${esc(sub)}</small>` : ''}
        <p>${esc(desc)}</p>
        ${worn ? `<span class="cz-worn">✓ ${L('Kuşanıldı', 'Equipped')}</span>` : sale ? saleButton(sale) : locked ? `<span class="cz-lock">🔒 ${L('Günlük mağazada çıkar', 'Daily shop item')}</span>` : `<button class="primary cz-equip" data-cz="equip" data-v="${id}">${L('Kuşan', 'Equip')}</button>`}
      </div>`;
    };
    const tag = (s: SkinDef) => `<span class="cz-rar r-${s.rarity}"><i>${stars(RARITY[s.rarity].rank)}</i>${esc(RARITY[s.rarity].name)}</span>`
      + `<span class="cz-n">${L(`${skinCount(s)} uçakta`, `on ${skinCount(s)} aircraft`)}</span>`;
    box.innerHTML = card('', L('Standart', 'Standard'), '', L('Uçağın kendi boyası, süssüz.', 'The aircraft’s own paint, no decorations.'), `<span class="cz-rar r-std">${L('Boya', 'Paint')}</span>`, 'std')
      + skinsFor(spec).map((s) => card(s.id, s.name, s.variant, s.desc, tag(s), `r-${s.rarity}`)).join('');
  }

  // ---------------------------------------------------------------- sergi hangarı

  /** Çizim alanını kur ve hangarın dosyalarını iste (pencere açılınca). */
  private openStage(): void {
    this.dropStage();
    this.opened = 0;
    this.nightNow = this.night ? 1 : 0;
    let r: THREE.WebGLRenderer;
    try {
      r = quietShaders(new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }));
    } catch {
      return;                   // ikinci 3B sahne açılamadı (bellek): hazır resim kalır
    }
    if (!canReveal(r)) {
      r.dispose();
      return;
    }
    r.shadowMap.enabled = level() > 0;
    r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer = r;
    this.size = '';
    this.slow = 0;
    this.table.reset(0);
    this.table.bind(r.domElement);
    r.domElement.style.touchAction = 'none';
    this.el.querySelector('.cz-stage')!.prepend(r.domElement);
  }

  private dropStage(): void {
    cancelAnimationFrame(this.raf);
    this.raf = 0;
    this.turn++;
    this.table.release();
    const { renderer: r, room } = this;
    this.room = null;
    this.renderer = null;
    dropRoom();
    r?.domElement.remove();
    // Ana sahnenin yanında ikinci bağlam telefonda bellek tutar: pencereyle birlikte bırakılır
    void this.busy.then(() => {
      room?.dispose();
      r?.dispose();
      r?.forceContextLoss();
    });
  }

  /** Seçili uçağı görünümüyle hangara koy. Dokuları inene dek eldeki görüntü durur (ilk açılışta uçağın hazır resmi). */
  private stage(): void {
    const { spec, renderer: r } = this;
    if (!spec) return;
    const box = this.el.querySelector<HTMLElement>('.cz-stage')!;
    const wait = box.querySelector<HTMLImageElement>('.cz-wait')!;
    wait.src = `${import.meta.env.BASE_URL}uretim/kart-${spec.id}.webp`;
    const hint = box.querySelector<HTMLElement>('.cz-hint')!;
    if (!r) {
      hint.textContent = '';
      return;
    }
    const skin = skinsFor(spec).find((s) => s.id === this.look) ?? null;
    const turn = ++this.turn;
    const here = () => this.isOpen && turn === this.turn;
    const late = setTimeout(() => {
      if (here()) hint.textContent = L('Uçak hazırlanıyor…', 'Getting the aircraft ready…');
    }, 250);
    void (async () => {
      try {
        const [files] = await Promise.all([loadRoom(TOUCH || !level()), ensureSkin(spec.model), skin?.paint ? ensurePaint(spec.model, skin.paint) : null]);
        // Önce pencere çizilsin: model kurmak telefonda birkaç yüz milisaniye
        await new Promise<void>((ok) => requestAnimationFrame(() => setTimeout(ok, 0)));
        if (!here()) return;
        const first = !this.room;
        const room = (this.room ??= new Showroom(files, level()));
        room.show(spec, skin);
        this.fit();
        // Gölgelendiriciler arka planda derlensin: ilk kare pencereyi dondurmasın
        const built = room.compile(r);
        this.busy = Promise.all([this.busy, built]);
        await built;
        if (!here()) return;
        this.dirty = true;
        if (first) this.opened = performance.now();
        hint.textContent = L('Sürükleyerek çevir', 'Drag to turn');
        if (!this.raf) {
          this.lastRaf = performance.now();
          this.raf = requestAnimationFrame(this.animate);
        }
      } catch (e) {
        console.warn('sergi hangarı', e);
        if (here()) hint.textContent = '';
      } finally {
        clearTimeout(late);
      }
    })();
  }

  private nightButton(): void {
    const b = this.el.querySelector<HTMLElement>('[data-cz="night"]');
    if (b) b.innerHTML = this.night ? `☾ <span>${L('Gece', 'Night')}</span>` : `☀ <span>${L('Gündüz', 'Day')}</span>`;
  }

  /** Çizim alanı kutuyla birlikte; nokta bütçesi ekran boyuna bölünür (düz ekranda 1,5 kata kadar keskin). */
  private fit(): { w: number; h: number } {
    const box = this.el.querySelector<HTMLElement>('.cz-stage')!;
    const w = Math.max(1, box.clientWidth);
    const h = Math.max(1, box.clientHeight);
    const size = `${w}x${h}`;
    if (size !== this.size) {
      this.size = size;
      const want = level() ? Math.min(Math.max(devicePixelRatio, 1.5), 2.5) : Math.min(devicePixelRatio, 1.5);
      this.ratio = Math.min(want, Math.sqrt(PIXELS[level()] / (w * h)));
      this.resize(w, h);
    }
    return { w, h };
  }

  private resize(w: number, h: number): void {
    this.renderer!.setPixelRatio(this.ratio);
    this.renderer!.setSize(w, h, false);
    this.dirty = true;
  }

  private animate = (now: number): void => {
    const { room, renderer: r } = this;
    if (!this.isOpen || !r || !room) {
      this.raf = 0;
      return;
    }
    this.raf = requestAnimationFrame(this.animate);
    const { w, h } = this.fit();
    const to = this.night ? 1 : 0;
    const into = Math.min(1, (now - this.opened) / 1000 / APPROACH);
    const moving = this.table.moving || this.nightNow !== to || into < 1 || this.dirty;
    const rich = RICH && settings.graphics.quality === 'ultra';
    if (moving) this.adapt(now - this.lastRaf, w, h);
    this.lastRaf = now;
    // Durağan sahne çizilmez; süslerin ampulleri kıpırdıyorsa 30 kare yeter
    if (now - this.last < (moving ? frameGap() : room.lively || rich ? 30 : Infinity)) return;
    const dt = Math.min((now - this.last) / 1000, 0.05);
    this.last = now;
    this.table.step(dt);
    if (this.nightNow !== to) {
      this.nightNow += (to - this.nightNow) * (1 - Math.exp(-dt * 6));
      if (Math.abs(to - this.nightNow) < 0.01) this.nightNow = to;
    }
    // Masaüstü uygulamasının Ultra'sı: uçak 4K dokusuyla (inene dek 2K)
    if (rich && this.spec) wantRich(this.spec.model, skinsFor(this.spec).find((s) => s.id === this.look)?.paint);
    this.dirty = false;
    room.frame(w, h, this.table.yaw, this.table.tilt, this.table.zoomNow, 1 - (1 - into) ** 3);
    room.render(r, this.nightNow, (now - this.t0) / 1000, h);
    this.el.querySelector('.cz-stage')!.classList.add('ready');
  };

  /** Kareler sürekli gecikiyorsa (28 kare/sn altı) çözünürlük bir basamak düşer. */
  private adapt(ms: number, w: number, h: number): void {
    this.slow = ms > 36 && ms < 400 ? this.slow + 1 : Math.max(0, this.slow - 1);
    if (this.slow < 10 || this.ratio <= 0.8) return;
    this.slow = 0;
    this.ratio = Math.max(0.8, this.ratio * 0.8);
    this.resize(w, h);
  }
}
