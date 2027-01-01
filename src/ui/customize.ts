// Özelleştirme (2026-12-10): ana menüden açılan yılbaşı görünümleri penceresi. Hangara benzer ama aynısı değil:
// gece mavisi sahne, kar yağar, uçak karlı zeminin üstünde süzülür; solda ülke sekmeleri ve uçaklar, sağda uçağın iki ya da üç görünümü
// ve standart boya (nadirlik, kaç uçakta bulunduğu). Karta dokunmak önizler, "Kuşan" seçer (skins.ts; seçim hesaba yazılır, looksSync.ts).
// Görünümler günlük mağazada hangar anahtarıyla alınır (ui/shop.ts): sahip olunmayan kilitli, önizlenir ama kuşanılmaz.
// Önizlemede gece kipinde yapı ışıkları da yanar (archNight 1, yalnız bu pencerenin çiziminde). Sürükleyerek döner.
// Süslerin ışıkları (ren geyiğinin kırmızı burnu, kızağın fenerleri) gerçek nokta ışık; anahtar ışık gölge düşürür (Düşük kalitede yok).

import * as THREE from 'three';
import { SPEC_LIST, originName, type AircraftSpec } from '../sim/aircraft/specs';
import { aircraftNode } from '../sim/tech';
import { NATIONS, nationOf, type NationId } from '../sim/nations';
import { buildAircraftModel, ensureSkin, requestSkin, type AircraftModel } from '../render/models';
import { applyFestive, festiveTick } from '../render/festive';
import { archU } from '../render/arch';
import { updateLamps } from '../render/lamps';
import { quietShaders } from '../render/warm';
import { RARITY, SKINS, collection, equipSkin, equippedCount, equippedSkin, ownsSkin, skinCount, skinsFor, type SkinDef } from '../skins';
import { KEY_COST, type ShopOffer } from '../net/shop';
import { KEY_ICON } from '../hangarKeys';
import { saveSettings, settings } from './settings';
import { SHOP_ICON, SHOP_ON, todayOffers } from './shop';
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
  + `${SHOP_ICON}<span>${L('Bugün mağazada', 'In the shop today')}</span><em><img src="${KEY_ICON}" alt="${L('anahtar', 'keys')}">${KEY_COST[o.rarity]}</em></button>`;

const inTree = (s: AircraftSpec): boolean => {
  const node = aircraftNode(s.id);
  return !!node && !node.future && s.playable;
};

/** Yumuşak beyaz nokta (kar tanesi). */
export function flakeTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 32;
  const x = c.getContext('2d')!;
  const g = x.createRadialGradient(16, 16, 0, 16, 16, 16);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.45, 'rgba(255,255,255,0.75)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g;
  x.fillRect(0, 0, 32, 32);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Karlı zemin: ortası dolu, kenara doğru sönen, ince parıltılı. */
export function snowFloor(): THREE.CanvasTexture {
  const S = 512;
  const c = document.createElement('canvas');
  c.width = c.height = S;
  const x = c.getContext('2d')!;
  const g = x.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
  g.addColorStop(0, 'rgba(246, 250, 255, 0.95)');
  g.addColorStop(0.55, 'rgba(226, 236, 250, 0.7)');
  g.addColorStop(1, 'rgba(210, 224, 245, 0)');
  x.fillStyle = g;
  x.fillRect(0, 0, S, S);
  // Rüzgârın bıraktığı hafif dalgalar ve parıltılar (yalnız dolu yerde)
  x.globalCompositeOperation = 'source-atop';
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  x.strokeStyle = 'rgba(150, 172, 210, 0.16)';
  x.lineWidth = 3;
  for (let i = 0; i < 14; i++) {
    const y = rnd() * S;
    x.beginPath();
    x.moveTo(0, y);
    x.bezierCurveTo(S * 0.3, y + (rnd() - 0.5) * 60, S * 0.7, y + (rnd() - 0.5) * 60, S, y + (rnd() - 0.5) * 40);
    x.stroke();
  }
  for (let i = 0; i < 260; i++) {
    x.fillStyle = `rgba(255,255,255,${0.35 + rnd() * 0.6})`;
    x.fillRect(rnd() * S, rnd() * S, 1.5, 1.5);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

/** Uçağın altında yumuşak gölge. */
export function blobTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const x = c.getContext('2d')!;
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(20, 30, 60, 0.55)');
  g.addColorStop(1, 'rgba(20, 30, 60, 0)');
  x.fillStyle = g;
  x.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

const FLAKES = 460;
const TAU = Math.PI * 2;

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
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.PerspectiveCamera(30, 1, 0.3, 3000);
  private readonly pivot = new THREE.Group();
  // Sahne ilk açılışta kurulur (setup)
  private floor!: THREE.Mesh;
  private blob!: THREE.Mesh;
  private snow!: THREE.Points;
  private readonly flake = { speed: new Float32Array(FLAKES), phase: new Float32Array(FLAKES) };
  private lights!: { hemi: THREE.HemisphereLight; key: THREE.DirectionalLight; rim: THREE.DirectionalLight };
  /** Gölge alan zemin (anahtar ışığın gölgesi). */
  private shade!: THREE.Mesh;
  /**
   * Süs ışıkları havuzu (kırmızı burun, fenerler): sayısı sabit, kullanılmayan söner; ışık sayısı değişse bütün gölgelendiriciler
   * yeniden derlenirdi (uçak değiştirirken takılma).
   */
  private readonly glowLights: THREE.PointLight[] = [];
  private model: AircraftModel | null = null;
  private spec: AircraftSpec | null = null;
  /** Önizlenen görünüm ('' standart boya). */
  private look = '';
  private origin = '';
  private night = true;
  private raf = 0;
  private last = 0;
  private t0 = performance.now();
  private radius = 6;
  private yaw = 0.6;
  private tilt = 0;
  private drag: { x: number; y: number; yaw: number; tilt: number } | null = null;
  private zoom = 1;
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
    window.addEventListener('resize', () => this.isOpen && this.resize());
  }

  /** Işıklar, karlı zemin, gölge ve kar taneleri (ilk açılışta bir kez). */
  private setup(): void {
    const hemi = new THREE.HemisphereLight(0x8aa6e0, 0x1c2840, 1.2);
    const key = new THREE.DirectionalLight(0xffd9a8, 1.2);
    key.position.set(3, 2.5, 4);
    const rim = new THREE.DirectionalLight(0xbfd2ff, 0.9);
    rim.position.set(-3, 5, -3);
    // Gölge: boynuz, çan, kızak ve hediyeler gövdeye ve kara gölge düşürür (çerçeve modelin boyuna göre, placeModel)
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.bias = -0.0005;
    key.shadow.normalBias = 0.03;
    this.lights = { hemi, key, rim };
    this.scene.add(hemi, key, rim, this.pivot);
    for (let i = 0; i < 4; i++) this.glowLights.push(new THREE.PointLight(0xffffff, 0, 3, 1.6));

    this.floor = new THREE.Mesh(new THREE.CircleGeometry(1, 64).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: snowFloor(), transparent: true, depthWrite: false }));
    this.floor.renderOrder = -2;
    this.blob = new THREE.Mesh(new THREE.CircleGeometry(1, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTexture(), transparent: true, depthWrite: false }));
    this.blob.renderOrder = -1;
    this.shade = new THREE.Mesh(new THREE.CircleGeometry(1, 64).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ color: 0x0b1630, opacity: 0.3, depthWrite: false }));
    this.shade.receiveShadow = true;
    this.shade.renderOrder = -1;
    this.scene.add(this.floor, this.blob, this.shade);

    const pos = new Float32Array(FLAKES * 3);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
    this.snow = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.12, map: flakeTexture(), transparent: true, depthWrite: false, color: 0xffffff, sizeAttenuation: true }));
    this.snow.frustumCulled = false;
    this.scene.add(this.snow);
    for (let i = 0; i < FLAKES; i++) {
      this.flake.speed[i] = 0.35 + Math.random() * 0.65;
      this.flake.phase[i] = Math.random() * TAU;
    }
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
    if (!this.renderer) {
      this.setup();
      this.renderer = quietShaders(new THREE.WebGLRenderer({ antialias: true, alpha: true }));
      this.renderer.setClearColor(0x000000, 0);
      this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      // Gölge yalnız Orta ve Yüksek kalitede (pencere ilk açılırken)
      this.renderer.shadowMap.enabled = settings.graphics.quality !== 'low';
      this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      this.bindDrag(this.renderer.domElement);
    }
    this.el.querySelector('.cz-stage')!.prepend(this.renderer.domElement);
    this.resize();
    const first = this.spec && this.spec.origin === this.origin ? this.spec : (own ? SPEC_LIST.find((s) => s.id === own.fighter && s.origin === this.origin) : undefined) ?? this.list.find((s) => s.origin === this.origin)!;
    this.show(first);
    if (fs && focus) this.setLook(focus.look);
    this.last = performance.now();
    cancelAnimationFrame(this.raf);
    this.raf = requestAnimationFrame(this.animate);
    this.el.querySelector<HTMLElement>('.cz-card')?.focus({ preventScroll: true });
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.el.classList.add('hidden');
    cancelAnimationFrame(this.raf);
    this.drag = null;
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
        <p class="cz-desc">${L('Her uçağa iki ya da üç görünüm; günlük mağazada her gün dördü çıkar. Kuşandığın görünüm oyunda kendi uçaklarında görünür.', 'Two or three looks for every aircraft; the daily shop offers four of them each day. The one you equip appears on your own aircraft in game.')}</p>
      </div>
      <div class="cz-body">
        <div class="cz-list"></div>
        <div class="cz-stage">
          <div class="cz-cap"><b></b><small></small></div>
          <div class="cz-tools">
            <button data-cz="night" title="${L('Gece ve gündüz', 'Night and day')}"></button>
          </div>
          <span class="cz-hint">${L('↔ Sürükleyerek çevir', '↔ Drag to turn')}</span>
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
        this.applyLight();
        return;
      case 'show': {
        const on = (b as HTMLInputElement).checked;
        settings.graphics.festive = on;
        saveSettings();
        return;
      }
    }
  }

  /** Uçağı seç: liste, kartlar ve model. Önizleme: kuşanılmış görünüm, yoksa en nadiri (süsler hemen görünsün). */
  private show(spec: AircraftSpec): void {
    this.spec = spec;
    this.origin = spec.origin;
    const eq = equippedSkin(spec);
    const own = skinsFor(spec);
    this.look = eq ? eq.id : own[own.length - 1].id;
    for (const b of this.el.querySelectorAll<HTMLElement>('[data-cz="nat"]')) b.classList.toggle('active', b.dataset.v === this.origin);
    this.renderList();
    this.renderSkins();
    this.placeModel();
    const cap = this.el.querySelector('.cz-cap');
    if (cap) {
      cap.querySelector('b')!.textContent = spec.abbr;
      cap.querySelector('small')!.textContent = spec.name;
    }
    this.applyLight();
    // Blender dokusu henüz inmediyse kodla boyanmış model; inince yenilenir
    if (!requestSkin(spec.model)) void ensureSkin(spec.model).then(() => {
      if (this.isOpen && this.spec === spec) this.placeModel();
    });
  }

  private setLook(id: string): void {
    this.look = id;
    this.renderSkins();
    this.placeModel();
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
        ${worn ? `<span class="cz-worn">✓ ${L('Kuşanıldı', 'Equipped')}</span>` : sale ? saleButton(sale) : locked ? `<span class="cz-lock">🔒 ${L('Günlük mağazada çıkar', 'Comes up in the daily shop')}</span>` : `<button class="primary cz-equip" data-cz="equip" data-v="${id}">${L('Kuşan', 'Equip')}</button>`}
      </div>`;
    };
    const tag = (s: SkinDef) => `<span class="cz-rar r-${s.rarity}"><i>${stars(RARITY[s.rarity].rank)}</i>${esc(RARITY[s.rarity].name)}</span>`
      + `<span class="cz-n">${L(`${skinCount(s.type)} uçakta`, `on ${skinCount(s.type)} aircraft`)}</span>`;
    box.innerHTML = card('', L('Standart', 'Standard'), '', L('Uçağın kendi boyası, süssüz.', 'The aircraft’s own paint, no decorations.'), `<span class="cz-rar r-std">${L('Boya', 'Paint')}</span>`, 'std')
      + skinsFor(spec).map((s) => card(s.id, s.name, s.variant, s.desc, tag(s), `r-${s.rarity}`)).join('');
  }

  /** Modeli kur (görünümüyle); çerçeve ve zemin modelin boyuna göre. */
  private placeModel(): void {
    const spec = this.spec;
    if (!spec) return;
    this.pivot.clear();
    const model = buildAircraftModel(spec.model, { gear: false });
    // Takım toplanmış (uçak karın üstünde süzülür)
    for (const n of ['takimL', 'takimR', 'takimN', 'kapakL', 'kapakR']) if (model.joints[n]) model.joints[n].visible = false;
    const skin = skinsFor(spec).find((s) => s.id === this.look);
    const view = skin ? applyFestive(model, spec.model, skin, true, 1) : null;
    // Uçak ve süsleri (saydam olmayan parçalar) kendine ve zemine gölge düşürür
    model.root.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh || Array.isArray(m.material) || m.material.transparent) return;
      m.castShadow = true;
      m.receiveShadow = true;
    });
    this.pivot.add(model.root);
    this.model = model;
    const r = model.radius;
    this.radius = r;
    const fy = -r * 0.5;
    // Süs ışıkları modelle döner; fazlası söner
    const glow = view?.glow ?? [];
    this.glowLights.forEach((l, i) => {
      const g = glow[i];
      l.userData.k = g ? g.k : 0;
      if (g) {
        l.color.setHex(g.color);
        l.position.copy(g.p);
      }
      l.distance = Math.max(2.5, r * 0.45);
      this.pivot.add(l);
    });
    this.applyGlow();
    // Gölge çerçevesi modelin boyunda (ışık yönü aynı)
    const key = this.lights.key;
    key.position.set(3, 2.5, 4).normalize().multiplyScalar(r * 3);
    const sc = key.shadow.camera;
    sc.left = sc.bottom = -r * 1.4;
    sc.right = sc.top = r * 1.4;
    sc.near = r * 0.5;
    sc.far = r * 6;
    sc.updateProjectionMatrix();
    this.shade.scale.setScalar(r * 2.6);
    this.shade.position.y = fy + r * 0.004;
    this.floor.scale.setScalar(r * 2.6);
    this.floor.position.y = fy;
    this.blob.scale.set(spec.span * 0.5, 1, model.length * 0.5);
    this.blob.position.y = fy + r * 0.005;
    (this.snow.material as THREE.PointsMaterial).size = Math.max(0.05, r * 0.016);
    const pos = this.snow.geometry.getAttribute('position') as THREE.BufferAttribute;
    for (let i = 0; i < FLAKES; i++) {
      const a = Math.random() * TAU;
      const d = Math.sqrt(Math.random()) * r * 2.4;
      pos.setXYZ(i, Math.cos(a) * d, fy + Math.random() * r * 2.2, Math.sin(a) * d);
    }
    pos.needsUpdate = true;
    this.frame();
  }

  private applyLight(): void {
    const n = this.night;
    const { hemi, key, rim } = this.lights;
    hemi.color.setHex(n ? 0x8aa6e0 : 0xffffff);
    hemi.groundColor.setHex(n ? 0x1c2840 : 0xd5deea);
    hemi.intensity = n ? 1.15 : 1.75;
    key.color.setHex(n ? 0xffd2a0 : 0xffffff);
    key.intensity = n ? 1.15 : 1.6;
    rim.intensity = n ? 0.9 : 0.5;
    (this.floor.material as THREE.MeshBasicMaterial).color.setHex(n ? 0x9fb3d9 : 0xffffff);
    this.el.querySelector('.cz-stage')?.classList.toggle('day', !n);
    const b = this.el.querySelector<HTMLElement>('[data-cz="night"]');
    if (b) b.innerHTML = n ? `☾ <span>${L('Gece', 'Night')}</span>` : `☀ <span>${L('Gündüz', 'Day')}</span>`;
    this.applyGlow();
  }

  /** Süs ışıkları: gece çevresini aydınlatır (kırmızı burun gövdenin ucunu kızıla boyar), gündüz soluk. */
  private applyGlow(): void {
    for (const l of this.glowLights) l.intensity = (l.userData.k as number ?? 0) * (this.night ? 2.6 : 0.6);
  }

  private bindDrag(cv: HTMLCanvasElement): void {
    cv.style.touchAction = 'none';
    cv.addEventListener('pointerdown', (e) => {
      cv.setPointerCapture(e.pointerId);
      this.drag = { x: e.clientX, y: e.clientY, yaw: this.yaw, tilt: this.tilt };
    });
    cv.addEventListener('pointermove', (e) => {
      if (!this.drag) return;
      this.yaw = this.drag.yaw + (e.clientX - this.drag.x) * 0.011;
      this.tilt = Math.max(-0.35, Math.min(0.55, this.drag.tilt + (e.clientY - this.drag.y) * 0.006));
    });
    const end = () => {
      this.drag = null;
    };
    cv.addEventListener('pointerup', end);
    cv.addEventListener('pointercancel', end);
    cv.addEventListener('wheel', (e) => {
      e.preventDefault();
      this.zoom = Math.max(0.6, Math.min(1.5, this.zoom * (e.deltaY > 0 ? 1.08 : 1 / 1.08)));
    }, { passive: false });
  }

  private resize(): void {
    if (!this.renderer) return;
    const st = this.el.querySelector<HTMLElement>('.cz-stage');
    const w = st?.clientWidth || 600;
    const h = st?.clientHeight || 400;
    this.renderer.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  private frame(): void {
    const r = this.radius;
    // Uçağın sınır küresi dar yöndeki görüş açısına sığsın (dar sahnede yatay, geniş sahnede dikey); döndükçe kanat ucu kesilmesin
    const vf = (this.camera.fov * Math.PI) / 360;
    const half = Math.min(vf, Math.atan(Math.tan(vf) * this.camera.aspect));
    const d = ((r * 0.98) / Math.sin(half)) * this.zoom;
    const el = 0.32 + this.tilt;
    this.camera.position.set(Math.sin(0.62) * d * Math.cos(el), Math.sin(el) * d, Math.cos(0.62) * d * Math.cos(el));
    this.camera.lookAt(0, -r * 0.12, 0);
  }

  private animate = (now: number): void => {
    if (!this.isOpen || !this.renderer) return;
    const dt = Math.min((now - this.last) / 1000, 0.1);
    this.last = now;
    const t = (now - this.t0) / 1000;
    this.pivot.rotation.y = this.yaw;
    // Süzülme: hafif yatış ve iniş çıkış
    this.pivot.rotation.z = Math.sin(t * 0.55) * 0.07;
    this.pivot.position.y = Math.sin(t * 0.8) * this.radius * 0.018;
    if (this.model) for (const p of this.model.props) p.rotation.z += dt * 2.2;
    (this.blob.material as THREE.MeshBasicMaterial).opacity = 0.85 - this.pivot.position.y / this.radius;
    this.stepSnow(dt, t);
    this.frame();
    festiveTick(t);
    const nightWas = archU.archNight.value;
    archU.archNight.value = this.night ? 1 : 0;
    updateLamps(this.camera, this.renderer.domElement.clientHeight, t);
    this.renderer.render(this.scene, this.camera);
    archU.archNight.value = nightWas;
    this.raf = requestAnimationFrame(this.animate);
  };

  private stepSnow(dt: number, t: number): void {
    const r = this.radius;
    const pos = this.snow.geometry.getAttribute('position') as THREE.BufferAttribute;
    const a = pos.array as Float32Array;
    const fy = -r * 0.5;
    const top = fy + r * 2.2;
    const fall = r * 0.16;
    for (let i = 0; i < FLAKES; i++) {
      const k = i * 3;
      const ph = this.flake.phase[i];
      a[k] += Math.sin(t * 0.9 + ph) * r * 0.012 * dt;
      a[k + 2] += Math.cos(t * 0.7 + ph) * r * 0.01 * dt;
      a[k + 1] -= fall * this.flake.speed[i] * dt;
      if (a[k + 1] < fy) a[k + 1] = top;
    }
    pos.needsUpdate = true;
  }
}
