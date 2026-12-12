// Yılbaşı ikmal sandığı (erken erişim, 2026-12-10; kullanıcı isteği: "yılbaşı etkinliği için bir kutu ya da paket … oyunlardaki skin
// sandığı gibi ama daha farklı ve yaratıcı; açılış efekti hep 3B; içinden tamamen rastgele değil skinler çıksın; basit olanlar daha
// olası, 3B ve ayrıntılı olanlar daha nadir; 2 olasılık olmasın"). Ana menüden açılan pencere: solda karlı gece sahnesi, sağda
// mağaza, olasılıklar, garantiler ve koleksiyon. Sandık mağazadan alınır (kullanıcı: "sandığın yeri satın alma yeri olsun, şimdilik
// ücretsiz, Polar'a ürün bağlamayalım; fiyatı herkese açarken ayarlarız"): skins.ts `buyCrates`, sayısı cihazda.
//
// Sahne: ladinlerin arasında, vadiye ve aylı göğe bakan karlı açıklık (çevresi render/giftScene.ts). Pencere açılınca bir sandık karda bekler; "Sandığı aç" (ya da sandığa dokunmak) yanındaki
// işaret fişeğini yakar (sandık yoksa açıklık boştur, "Sandık al" ister): dumanı yaygının renginden başlar, sandığın basamağına kadar basamak basamak renk değiştirir (her basamakta
// kıvılcım). Sonra dokununca fiyonk fırlar, kapak uçar, dört yan karın üstüne açılır; basamağın renginde ışık sütunu, konfeti
// (destansı ve efsanevide havai fişek) ve içinden kazanılan görünümü giymiş uçağın maketi yükselir. Alınan her sandığı ülkenin
// bombardıman uçağı ışık zinciriyle sahnenin üstünden geçip paraşütle atar (teslimat). Sandığın içeriği skins.ts `openBox`
// (olasılıklar, garantiler, tekrarsızlık). Erken erişimde deneme: sandıklar ücretsiz, "Sıfırla" ve "Hepsini aç".

import * as THREE from 'three';
import { SPECS, originName, type AircraftSpec } from '../sim/aircraft/specs';
import { nationOf, type NationId } from '../sim/nations';
import { buildAircraftModel, ensureSkin, requestSkin, type AircraftModel } from '../render/models';
import { applyFestive, festiveTick } from '../render/festive';
import { archU } from '../render/arch';
import { lampU, updateLamps } from '../render/lamps';
import {
  CRATE, Confetti, Puffs, Sparks, buildBeam, buildCrate, buildDropZone, buildFlare, buildGroundGlow, buildParachute, setCrateOpen, softTexture,
  type CrateParts,
} from '../render/giftCrate';
import { GIFT_FOG, GIFT_HAZE, buildGiftScene, type GiftScene } from '../render/giftScene';
import {
  CRATE_OFFERS, PITY, RARITIES, RARITY, SKINS, boxState, buyCrates, collection, equipSkin, equippedSkin, openBox, ownsSkin, resetBoxes, skinPlanes, skinsFor, unlockAllSkins,
  type BoxDrop, type Rarity,
} from '../skins';
import { GIFT_ICON, flakeTexture, stars } from './customize';
import { settings } from './settings';
import { esc } from './dom';
import { L } from '../i18n';

/** Sandığı atan uçak: ülkenin bombardıman uçağı (ışık zinciriyle). */
const DELIVERY: Record<NationId, string> = { uk: 'lancaster', us: 'b17g', de: 'he111', su: 'pe8', jp: 'g4m2' };

/** empty: sandık yok (alınmalı); idle: sandık karda bekler; drop/land: teslimat; tease: fişek; ready: açılmayı bekler. */
type Phase = 'empty' | 'idle' | 'drop' | 'land' | 'tease' | 'ready' | 'open' | 'reveal';

const FLAKES = 320;
const TAU = Math.PI * 2;
/** Fişeğin dumanı bir basamak bu kadar sürer (sn). */
const STEP = 0.85;
const FESTIVE = [0xd8262e, 0xf2c14e, 0x2fa35c, 0xf4f1ea, 0x3d7bff];

/** Kamera: sandık karda beklerken ve açılınca (maket yükselmiş, sonuç kartı altta). */
const REST_POS = new THREE.Vector3(0, 2.15, 8.6);
const REST_LOOK = new THREE.Vector3(0, 1.05, 0);
const OPEN_POS = new THREE.Vector3(0.9, 3.2, 7.4);
const OPEN_LOOK = new THREE.Vector3(0, 2.0, 0);

const ease = (t: number) => 1 - (1 - t) ** 3;
const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
function bounce(t: number): number {
  const n = 7.5625;
  const d = 2.75;
  if (t < 1 / d) return n * t * t;
  if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75;
  if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375;
  return n * (t -= 2.625 / d) * t + 0.984375;
}
const clamp01 = (t: number) => Math.min(1, Math.max(0, t));

export class GiftBox {
  isOpen = false;
  /** Koleksiyonda göster (game.ts bağlar: özelleştirme penceresi o uçak ve görünümle açılır). */
  onCollection: ((spec: string, look: string) => void) | null = null;
  private readonly el: HTMLElement;
  private renderer: THREE.WebGLRenderer | null = null;
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.PerspectiveCamera(38, 1, 0.3, 400);
  private nation: NationId | undefined;
  // Sahne ilk açılışta kurulur
  private crate!: CrateParts;
  private chute!: ReturnType<typeof buildParachute>;
  private flare!: ReturnType<typeof buildFlare>;
  private beam!: ReturnType<typeof buildBeam>;
  private glow!: THREE.Mesh;
  private zone!: THREE.Mesh;
  private light!: THREE.PointLight;
  private sparks!: Sparks;
  private puffs!: Puffs;
  private confetti!: Confetti;
  private snow!: THREE.Points;
  private env!: GiftScene;
  private readonly flake = { speed: new Float32Array(FLAKES), phase: new Float32Array(FLAKES) };
  private plane: { model: AircraftModel; nation: NationId; root: THREE.Group } | null = null;
  private prize: { model: AircraftModel; root: THREE.Group; spec: AircraftSpec } | null = null;
  private drop: BoxDrop | null = null;
  private phase: Phase = 'idle';
  private pt = 0;
  private shown = 1;
  private stepAt = 0;
  private smokeAt = 0;
  private released = false;
  private relT = 0;
  private relFrom = new THREE.Vector3();
  private vy = 0;
  private chuteT = -1;
  private chuteDrift = 0;
  private chuteSize = 1;
  private shake = 0;
  private fireworks: number[] = [];
  private raf = 0;
  private last = 0;
  private readonly t0 = performance.now();
  private readonly camPos = new THREE.Vector3(0, 2.6, 11);
  private readonly camLook = new THREE.Vector3(0, 1.1, 0);
  private dragX: number | null = null;
  private yaw = 0;
  private spin = 0;
  private notice = '';

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'giftbox';
    this.el.className = 'gb hidden';
    (document.getElementById('mainmenu') ?? document.body).after(this.el);
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.close();
      e.stopPropagation();
    });
    window.addEventListener('resize', () => this.isOpen && this.resize());
  }

  /** nation: ana menüde seçili ülke (sandığı o ülkenin uçağı atar, o ülkenin uçakları sık çıkar). */
  open(nation?: NationId): void {
    this.nation = nationOf(nation)?.id ?? 'uk';
    this.isOpen = true;
    this.el.classList.remove('hidden');
    this.el.innerHTML = this.html();
    if (!this.renderer) {
      const phone = Math.min(window.innerWidth, window.innerHeight) < 520;
      const dpr = Math.min(window.devicePixelRatio, phone ? 1.5 : 2);
      this.setup(dpr);
      this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      this.renderer.setClearColor(0x000000, 0);
      this.renderer.setPixelRatio(dpr);
      this.bindPointer(this.renderer.domElement);
      // Açılışta görünecek her şey (ışık sütunu, paraşüt, fişek, parçacıklar) şimdiden derlenir: ilk açılışta takılmasın
      const hidden = [this.beam.root, this.chute.root, this.flare.root];
      for (const o of hidden) o.visible = true;
      this.warm(this.scene);
      for (const o of hidden) o.visible = false;
    }
    this.el.querySelector('.gb-stage')!.prepend(this.renderer.domElement);
    this.resize();
    this.idle();
    // Kamera yerinde başlar (önceki açılıştan kalan yerden uçup gelmesin)
    this.place(Infinity);
    this.renderSide();
    this.last = performance.now();
    cancelAnimationFrame(this.raf);
    this.raf = requestAnimationFrame(this.animate);
    this.el.querySelector<HTMLElement>('.gb-card')?.focus({ preventScroll: true });
    // Atıcı uçak ve süsleri boşta kurulur (sandık istenince takılma olmasın)
    setTimeout(() => this.isOpen && this.ensurePlane(), 300);
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.el.classList.add('hidden');
    cancelAnimationFrame(this.raf);
  }

  // ------------------------------------------------------------------ arayüz

  private html(): string {
    return `<div class="gb-card" tabindex="-1" role="dialog" aria-label="${L('Yılbaşı ikmal sandığı', 'New Year supply crate')}">
      <div class="gb-head">
        <div class="gb-title">${GIFT_ICON}<div><h2>${L('Yılbaşı ikmal sandığı', 'New Year supply crate')}</h2>
          <p>${L('Mağazadan sandık al ve aç: her sandıktan bir yılbaşı görünümü çıkar. Basit görünümler sık, ışıklı ve süslü olanlar seyrek.', 'Get a crate from the shop and open it: every crate holds one holiday look. Simple looks are common; lit and decorated ones are rare.')}</p></div></div>
        <span class="gb-testtag">${L('Deneme: sandıklar ücretsiz', 'Test: crates are free')}</span>
        <button class="close" data-gb="close" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button>
      </div>
      <div class="gb-body">
        <div class="gb-stage">
          <div class="gb-ladder hidden"></div>
          <div class="gb-tier hidden"></div>
          <div class="gb-result hidden"></div>
          <div class="gb-actions"></div>
        </div>
        <div class="gb-side"></div>
      </div>
    </div>`;
  }

  private renderSide(): void {
    const box = this.el.querySelector<HTMLElement>('.gb-side');
    if (!box) return;
    const st = boxState();
    const planes = skinPlanes();
    const per = new Map<Rarity, { have: number; total: number; types: Set<string> }>(RARITIES.map((r) => [r, { have: 0, total: 0, types: new Set<string>() }]));
    const col = collection();
    for (const s of planes) {
      for (const k of skinsFor(s)) {
        const p = per.get(k.rarity)!;
        p.total++;
        p.types.add(k.name);
        if (ownsSkin(s.id, k.id)) p.have++;
      }
    }
    const pct = (x: number) => `${(x * 100).toLocaleString(L('tr-TR', 'en-GB'), { maximumFractionDigits: 1 })} %`;
    const odds = [...RARITIES].reverse().map((r) => {
      const p = per.get(r)!;
      return `<li style="--rc:${RARITY[r].color}"><span class="gb-st">${stars(RARITY[r].rank)}</span><b>${esc(RARITY[r].name)}</b><em>${pct(RARITY[r].odds)}</em>
        <small>${esc([...p.types].join(', '))}</small><span class="gb-have">${p.have}/${p.total}</span></li>`;
    }).join('');
    const pity = (['nadir', 'destansi', 'efsanevi'] as const).map((r) => {
      const left = PITY[r] - st.since[r];
      const name = r === 'nadir' ? L('Nadir ya da üstü', 'Rare or better') : r === 'destansi' ? L('Destansı ya da üstü', 'Epic or better') : L('Efsanevi', 'Legendary');
      return `<div class="gb-pity" style="--rc:${RARITY[r].color}"><div><b>${name}</b><span>${st.since[r]} / ${PITY[r]}</span></div>
        <i><u style="width:${Math.round((st.since[r] / PITY[r]) * 100)}%"></u></i><small>${left <= 1 ? L('Sıradaki sandıkta garanti', 'Guaranteed in the next crate') : L(`En geç ${PITY[r]} sandıkta bir · ${left} sandık kaldı`, `At least one in ${PITY[r]} crates · ${left} to go`)}</small></div>`;
    }).join('');
    const nat = nationOf(this.nation);
    const offer = (n: number) => `<div class="gb-offer"><span class="gb-ocr">${GIFT_ICON}${n > 1 ? `<i>×${n}</i>` : ''}</span>
      <div><b>${n === 1 ? L('Bir sandık', 'One crate') : L(`${n} sandık`, `${n} crates`)}</b><em>${L('Ücretsiz', 'Free')}</em></div>
      <button data-gb="buy" data-n="${n}">${L('Satın al', 'Buy')}</button></div>`;
    box.innerHTML = `<h3>${L('Mağaza', 'Shop')}</h3>
      <div class="gb-shop">${CRATE_OFFERS.map(offer).join('')}
        <p class="gb-own">${L('Sandıklarım', 'My crates')}<b>${st.stock}</b></p>
        <p class="gb-price">${L('Deneme süresince ücretsiz. Fiyat herkese açılınca belirlenecek.', 'Free during the test. The price will be set when it opens to everyone.')}</p></div>
      <h3>${L('Neler çıkar?', 'What’s inside?')}</h3>
      <ul class="gb-odds">${odds}</ul>
      <h3>${L('Garantiler', 'Guarantees')}</h3>
      ${pity}
      <p class="gb-rules">${L('Aynı görünüm iki kez çıkmaz.', 'You never get the same look twice.')} ${nat ? L(`${esc(originName(nat.origin))} uçakları üç kat sık çıkar.`, `${esc(originName(nat.origin))} aircraft come up three times as often.`) : ''}</p>
      <div class="gb-coll"><div><b>${L('Koleksiyon', 'Collection')}</b><span>${col.have} / ${col.total}</span></div><i><u style="width:${(col.have / Math.max(1, col.total)) * 100}%"></u></i>
        <small>${L(`${st.opened} sandık açıldı`, `${st.opened} crates opened`)}</small></div>
      <div class="gb-test"><span>${L('Deneme', 'Test')}</span><button data-gb="reset">${L('Sıfırla', 'Reset')}</button><button data-gb="all">${L('Hepsini aç', 'Unlock all')}</button></div>`;
  }

  /** Sahnenin altındaki asıl düğme (evreye göre). */
  private renderActions(): void {
    const box = this.el.querySelector<HTMLElement>('.gb-actions');
    if (!box) return;
    const p = this.phase;
    const big = (act: string, text: string) => `<button class="primary gb-go" data-gb="${act}">${GIFT_ICON}<span>${text}</span></button>`;
    const n = boxState().stock;
    const get = big('buy1', L('Sandık al · Ücretsiz', 'Get a crate · Free'));
    let html = '';
    if (p === 'empty') html = get;
    else if (p === 'idle') html = big('openidle', n > 1 ? L(`Sandığı aç (${n})`, `Open the crate (${n})`) : L('Sandığı aç', 'Open the crate'));
    else if (p === 'drop' || p === 'land' || p === 'tease') html = `<button class="gb-skip" data-gb="skip">${L('Geç', 'Skip')} ›</button>`;
    else if (p === 'ready') html = `<span class="gb-hint">${L('Sandığa dokun', 'Tap the crate')}</span>${big('open', L('Aç', 'Open'))}`;
    else if (p === 'reveal') html = n > 0 ? big('next', L(`Sıradaki sandık (${n})`, `Next crate (${n})`)) : get;
    if (this.notice) html = `<span class="gb-hint">${esc(this.notice)}</span>${html}`;
    box.innerHTML = html;
  }

  private renderLadder(): void {
    const lad = this.el.querySelector<HTMLElement>('.gb-ladder');
    const tier = this.el.querySelector<HTMLElement>('.gb-tier');
    if (!lad || !tier) return;
    const on = this.phase === 'tease' || this.phase === 'ready' || this.phase === 'open';
    lad.classList.toggle('hidden', !on);
    tier.classList.toggle('hidden', !on);
    if (!on) return;
    lad.innerHTML = RARITIES.map((r) => `<i class="${RARITY[r].rank <= this.shown ? 'on' : ''}" style="--rc:${RARITY[r].color}"></i>`).join('');
    const r = RARITIES[this.shown - 1];
    tier.style.setProperty('--rc', RARITY[r].color);
    tier.innerHTML = `<span>${stars(RARITY[r].rank)}</span><b>${esc(RARITY[r].name)}</b>`;
    tier.classList.remove('pop');
    void tier.offsetWidth;
    tier.classList.add('pop');
  }

  private renderResult(): void {
    const box = this.el.querySelector<HTMLElement>('.gb-result');
    if (!box) return;
    const d = this.drop;
    box.classList.toggle('hidden', !d || this.phase !== 'reveal');
    if (!d || this.phase !== 'reveal') return;
    const worn = equippedSkin(d.spec)?.id === d.skin.id;
    box.style.setProperty('--rc', RARITY[d.skin.rarity].color);
    box.innerHTML = `<div class="gb-rtop"><span class="gb-rar"><i>${stars(RARITY[d.skin.rarity].rank)}</i>${esc(RARITY[d.skin.rarity].name)}</span><em>${L('Yeni', 'New')}</em>${d.pity ? `<em class="gb-pityt">${L('Garanti', 'Guaranteed')}</em>` : ''}</div>
      <b>${esc(d.skin.name)}</b><small>${esc(d.skin.variant)}</small>
      <p>${esc(d.spec.abbr)} · ${esc(d.spec.name)} · ${esc(originName(d.spec.origin))}</p>
      <div class="gb-rbtns">${worn ? `<span class="gb-worn">✓ ${L('Kuşanıldı', 'Equipped')}</span>` : `<button class="primary" data-gb="equip">${L('Kuşan', 'Equip')}</button>`}
        <button data-gb="see">${L('Koleksiyonda gör', 'See in collection')}</button></div>`;
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    if (t === this.el) {
      this.close();
      return;
    }
    const b = t.closest<HTMLElement>('[data-gb]');
    if (!b) return;
    switch (b.dataset.gb) {
      case 'close':
        this.close();
        return;
      case 'openidle':
        this.openIdle();
        return;
      case 'open':
        this.openCrate();
        return;
      case 'next':
        this.startDrop();
        return;
      case 'buy1':
        // Büyük düğme: al ve hemen teslim et
        buyCrates(1);
        this.notice = '';
        this.renderSide();
        this.startDrop();
        return;
      case 'buy':
        // Mağaza satırı: sandıklara eklenir; açıklık boşsa teslimat başlar
        buyCrates(Number(b.dataset.n) || 1);
        this.notice = '';
        this.renderSide();
        if (this.phase === 'empty') this.startDrop();
        else this.renderActions();
        return;
      case 'skip':
        this.skip();
        return;
      case 'equip':
        if (this.drop) equipSkin(this.drop.spec.id, this.drop.skin.id);
        this.renderResult();
        return;
      case 'see':
        if (this.drop) {
          const { spec, skin } = this.drop;
          this.close();
          this.onCollection?.(spec.id, skin.id);
        }
        return;
      case 'reset':
        if (b.dataset.armed !== '1') {
          b.dataset.armed = '1';
          b.textContent = L('Emin misin?', 'Sure?');
          return;
        }
        resetBoxes();
        this.notice = L('Bütün görünümler ve sayaçlar sıfırlandı.', 'All looks and counters were reset.');
        this.idle();
        this.renderSide();
        return;
      case 'all':
        unlockAllSkins();
        this.notice = L('Bütün görünümler açıldı.', 'Every look is unlocked.');
        this.renderSide();
        this.renderActions();
        return;
    }
  }

  // ------------------------------------------------------------------ sahne

  /** dpr: çizicinin piksel oranı (yıldızların boyu). */
  private setup(dpr: number): void {
    const s = this.scene;
    s.fog = new THREE.Fog(GIFT_HAZE, GIFT_FOG[0], GIFT_FOG[1]);
    // Ay ışığı sol arkadan (gökteki ayın yanından), gökten soğuk dolgu; sandığın önüne yumuşak sıcak ışık
    s.add(new THREE.HemisphereLight(0x95b8e0, 0x2a3858, 1.35));
    const moon = new THREE.DirectionalLight(0xc4dcff, 1.15);
    moon.position.set(-5, 9, -7);
    const key = new THREE.DirectionalLight(0xffe2c0, 0.6);
    key.position.set(5, 4, 7);
    s.add(moon, key);
    this.light = new THREE.PointLight(0xffffff, 0, 9, 1.6);
    this.light.position.set(0, 2.2, 0.6);
    s.add(this.light);
    // Çevre: gök, dağlar, karlı zemin, ladinler, yılbaşı ağacı, fener (render/giftScene.ts); Düşük kalitede hafif
    this.env = buildGiftScene(dpr, settings.graphics.quality === 'low');
    s.add(this.env.root);

    this.zone = buildDropZone();
    s.add(this.zone);
    this.crate = buildCrate();
    s.add(this.crate.root);
    this.chute = buildParachute();
    this.chute.root.visible = false;
    s.add(this.chute.root);
    const soft = softTexture(0.3);
    this.flare = buildFlare(soft);
    this.flare.root.position.set(1.65, 0, 1.15);
    this.flare.root.visible = false;
    s.add(this.flare.root);
    this.beam = buildBeam();
    s.add(this.beam.root);
    this.glow = buildGroundGlow(soft);
    this.glow.scale.set(5.5, 1, 4.2);
    s.add(this.glow);
    this.sparks = new Sparks(700, soft, 0.16);
    this.puffs = new Puffs(56, softTexture(0.15));
    this.confetti = new Confetti(180);
    s.add(this.sparks.points, this.puffs.group, this.confetti.mesh);

    const pos = new Float32Array(FLAKES * 3);
    for (let i = 0; i < FLAKES; i++) {
      const a = Math.random() * TAU;
      const d = Math.sqrt(Math.random()) * 14;
      pos.set([Math.cos(a) * d, Math.random() * 12, Math.sin(a) * d - 2], i * 3);
      this.flake.speed[i] = 0.5 + Math.random() * 0.7;
      this.flake.phase[i] = Math.random() * TAU;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
    this.snow = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.09, map: flakeTexture(), transparent: true, depthWrite: false, sizeAttenuation: true }));
    this.snow.frustumCulled = false;
    s.add(this.snow);
  }

  /** Sandığı atacak uçak (ülke başına bir kez kurulur; ışık zinciriyle). */
  private ensurePlane(): void {
    const nat = this.nation ?? 'uk';
    if (this.plane?.nation === nat) return;
    if (this.plane) this.scene.remove(this.plane.root);
    const spec = SPECS[DELIVERY[nat]];
    const model = buildAircraftModel(spec.model, { gear: false });
    for (const n of ['takimL', 'takimR', 'takimN', 'kapakL', 'kapakR']) if (model.joints[n]) model.joints[n].visible = false;
    applyFestive(model, spec.model, SKINS['isik-renkli'], false, 1);
    const root = new THREE.Group();
    root.add(model.root);
    // Burun +x yönünde (sahnenin solundan sağına geçer); gerçek boyun dörtte biri: uzakta, sahneyi kaplamasın
    model.root.rotation.y = Math.PI / 2;
    root.scale.setScalar(0.27);
    root.visible = false;
    this.scene.add(root);
    this.plane = { model, nation: nat, root };
  }

  /** Sandık karda bekler (pencere açılınca ve sıfırlanınca); alınmış sandık yoksa açıklık boş. */
  private idle(): void {
    const has = boxState().stock > 0;
    this.phase = has ? 'idle' : 'empty';
    this.pt = 0;
    this.drop = null;
    this.resetCrate();
    this.crate.root.visible = has;
    this.zone.visible = !has;
    this.crate.root.position.set(0, 0, 0);
    this.chute.root.visible = false;
    this.flare.root.visible = false;
    if (this.plane) this.plane.root.visible = false;
    this.clearPrize();
    this.sparks.clear();
    this.puffs.clear();
    this.confetti.clear();
    this.fireworks = [];
    this.setBeam(0);
    this.camPos.copy(REST_POS);
    this.camLook.copy(REST_LOOK);
    this.renderActions();
    this.renderLadder();
    this.renderResult();
  }

  private resetCrate(): void {
    const c = this.crate;
    setCrateOpen(c, [0, 0, 0, 0]);
    c.lid.position.set(0, CRATE.h + CRATE.t, 0);
    c.lid.rotation.set(0, 0, 0);
    c.bow.position.set(0, CRATE.h + CRATE.t + 0.06, 0);
    c.bow.rotation.set(0, 0, 0);
    c.bow.scale.setScalar(1);
    c.bow.visible = true;
    c.root.rotation.set(0, 0, 0);
    c.root.scale.setScalar(1);
  }

  private clearPrize(): void {
    if (this.prize) this.scene.remove(this.prize.root);
    this.prize = null;
  }

  private setBeam(a: number, color?: THREE.Color): void {
    for (const m of this.beam.mats) {
      m.uniforms.opacity.value = a;
      if (color) (m.uniforms.color.value as THREE.Color).copy(color);
    }
    this.beam.root.visible = a > 0.001;
  }

  /** Sandığı aç: içerik şimdi belirlenir (sayaçlar ilerler). Her şey sendeyse uyarır. */
  private roll(): boolean {
    this.notice = '';
    const d = openBox(this.nation);
    if (!d) {
      this.notice = L('Bütün görünümler sende. Denemek için Sıfırla.', 'You have every look. Use Reset to try again.');
      this.renderActions();
      return false;
    }
    this.drop = d;
    this.renderSide();
    this.preparePrize();
    return true;
  }

  /** Bekleyen sandık: fişek yanar, basamaklar yükselir. */
  private openIdle(): void {
    if (!this.roll()) return;
    this.beginTease();
  }

  /** Teslimat: uçak geçer, alınmış sandıklardan biri paraşütle iner ve karda bekler. */
  private startDrop(): void {
    if (boxState().stock <= 0) return;
    this.notice = '';
    this.ensurePlane();
    this.clearPrize();
    this.drop = null;
    this.resetCrate();
    this.sparks.clear();
    this.confetti.clear();
    this.fireworks = [];
    this.setBeam(0);
    this.light.intensity = 0;
    (this.glow.material as THREE.MeshBasicMaterial).opacity = 0;
    this.flare.root.visible = false;
    this.crate.root.visible = false;
    this.zone.visible = true;
    this.chute.root.visible = false;
    this.chuteT = -1;
    this.chuteSize = 0.3;
    this.released = false;
    this.relT = 0;
    this.vy = 0;
    const p = this.plane!;
    p.root.visible = true;
    p.root.position.set(-50, 13, -14);
    this.phase = 'drop';
    this.pt = 0;
    this.shown = 1;
    this.renderActions();
    this.renderLadder();
    this.renderResult();
  }

  private beginTease(): void {
    this.phase = 'tease';
    this.pt = 0;
    this.shown = 1;
    this.stepAt = 0;
    this.flare.root.visible = true;
    const c = this.tierColor(1);
    this.sparks.burst(26, this.flareTip(), 2.2, c, 0.7, 0.6, 1.2);
    this.renderActions();
    this.renderLadder();
  }

  /** Teslim edilen sandık karda: oyuncu açar. */
  private arrived(): void {
    this.zone.visible = false;
    this.phase = 'idle';
    this.pt = 0;
    this.camPos.copy(REST_POS);
    this.camLook.copy(REST_LOOK);
    this.renderActions();
    this.renderLadder();
  }

  /** Atla: teslimat biter (sandık karda) ya da fişek sona varır. */
  private skip(): void {
    if (this.phase === 'drop' || this.phase === 'land') {
      if (this.plane) this.plane.root.visible = false;
      this.crate.root.visible = true;
      this.crate.root.position.set(0, 0, 0);
      this.crate.root.rotation.set(0, 0, 0);
      this.crate.root.scale.setScalar(1);
      this.chute.root.visible = false;
      this.chuteT = -1;
      this.chuteDrift = 0;
      this.arrived();
      return;
    }
    if (this.phase !== 'tease' || !this.drop) return;
    this.shown = RARITY[this.drop.skin.rarity].rank;
    this.phase = 'ready';
    this.pt = 0;
    this.renderActions();
    this.renderLadder();
  }

  private openCrate(): void {
    if (this.phase !== 'ready' || !this.drop) return;
    this.phase = 'open';
    this.pt = 0;
    this.fireworks = [];
    const rank = RARITY[this.drop.skin.rarity].rank;
    if (rank >= 4) this.fireworks = rank === 5 ? [0.5, 1.0, 1.5, 2.1, 2.8, 3.6, 4.5] : [0.6, 1.3, 2.1, 3.0];
    this.renderActions();
  }

  /** Kazanılan görünümü giymiş uçak (sandığın içinde bekler, açılınca yükselir). */
  private preparePrize(): void {
    this.clearPrize();
    const d = this.drop;
    if (!d) return;
    const build = () => {
      const model = buildAircraftModel(d.spec.model, { gear: false });
      for (const n of ['takimL', 'takimR', 'takimN', 'kapakL', 'kapakR']) if (model.joints[n]) model.joints[n].visible = false;
      applyFestive(model, d.spec.model, d.skin, true, 1);
      const root = new THREE.Group();
      const inner = new THREE.Group();
      inner.add(model.root);
      // Maket: çevre küresi 2,3 m (sandıktan geniş, yükselirken kanatlar dışarı taşar)
      inner.scale.setScalar(2.3 / Math.max(0.5, model.radius));
      root.add(inner);
      root.visible = this.phase === 'open' || this.phase === 'reveal';
      root.position.set(0, 0.4, 0);
      this.scene.add(root);
      return { model, root, spec: d.spec };
    };
    this.prize = build();
    this.warm(this.prize.root);
    if (!requestSkin(d.spec.model)) void ensureSkin(d.spec.model).then(() => {
      if (!this.isOpen || this.drop !== d || !this.prize) return;
      const old = this.prize;
      this.scene.remove(old.root);
      this.prize = build();
      this.warm(this.prize.root);
      this.prize.root.position.copy(old.root.position);
      this.prize.root.rotation.copy(old.root.rotation);
      this.prize.root.scale.copy(old.root.scale);
    });
  }

  /**
   * Gölgelendiricileri arka planda derler, dokuları ekran kartına yükler (gizli nesne de): maket fişek yanarken hazırlanır, açılış anında
   * takılmasın. Telefon benzetiminde (4× yavaş işlemci) efsanevi açılışın ilk karesi ~650 ms sürüyordu.
   */
  private warm(o: THREE.Object3D): void {
    const r = this.renderer;
    if (!r) return;
    const was = o.visible;
    o.visible = true;
    void r.compileAsync(o, this.camera, this.scene).catch(() => undefined);
    o.visible = was;
    o.traverse((x) => {
      const m = (x as THREE.Mesh).material as THREE.Material | THREE.Material[] | undefined;
      for (const mm of Array.isArray(m) ? m : m ? [m] : []) {
        for (const k of ['map', 'normalMap', 'aoMap', 'roughnessMap', 'metalnessMap', 'alphaMap', 'emissiveMap'] as const) {
          const t = (mm as unknown as Record<string, THREE.Texture | null | undefined>)[k];
          if (t?.isTexture) r.initTexture(t);
        }
      }
    });
  }

  private tierColor(rank: number): THREE.Color {
    return new THREE.Color(RARITY[RARITIES[Math.max(1, Math.min(5, rank)) - 1]].color);
  }

  private flareTip(): THREE.Vector3 {
    return this.flare.glow.getWorldPosition(new THREE.Vector3());
  }

  private bindPointer(cv: HTMLCanvasElement): void {
    cv.style.touchAction = 'none';
    let down: { x: number; y: number; yaw: number } | null = null;
    cv.addEventListener('pointerdown', (e) => {
      down = { x: e.clientX, y: e.clientY, yaw: this.yaw };
      this.dragX = e.clientX;
    });
    cv.addEventListener('pointermove', (e) => {
      if (!down || this.phase !== 'reveal') return;
      this.yaw = down.yaw + (e.clientX - down.x) * 0.012;
    });
    const up = (e: PointerEvent) => {
      if (!down) return;
      const tap = Math.hypot(e.clientX - down.x, e.clientY - down.y) < 10;
      down = null;
      this.dragX = null;
      if (!tap) return;
      // Dokunuş: bekleyen sandık açılır, hazır sandık açılır, iniş ve fişek atlanır
      if (this.phase === 'idle') this.openIdle();
      else if (this.phase === 'ready') this.openCrate();
      else if (this.phase === 'drop' || this.phase === 'land' || this.phase === 'tease') this.skip();
    };
    cv.addEventListener('pointerup', up);
    cv.addEventListener('pointercancel', () => {
      down = null;
      this.dragX = null;
    });
  }

  private resize(): void {
    if (!this.renderer) return;
    const st = this.el.querySelector<HTMLElement>('.gb-stage');
    const w = st?.clientWidth || 600;
    const h = st?.clientHeight || 400;
    this.renderer.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  // ------------------------------------------------------------------ zaman çizelgesi

  private animate = (now: number): void => {
    if (!this.isOpen || !this.renderer) return;
    // İlk karenin zamanı pencerenin kurulmasından önceye düşebilir: eksi süre kamerayı çok uzağa savuruyordu
    const dt = Math.min(Math.max(0, now - this.last) / 1000, 0.05);
    this.last = now;
    const t = (now - this.t0) / 1000;
    this.pt += dt;
    switch (this.phase) {
      case 'idle':
        // Sandık hafifçe kıpırdar: içinde bir şey var
        this.crate.root.rotation.z = Math.sin(t * 11) * 0.012 * Math.max(0, Math.sin(t * 1.3)) ** 8;
        break;
      case 'drop':
        this.stepDrop(dt, t);
        break;
      case 'land':
        this.stepLand(dt);
        break;
      case 'tease':
        this.stepTease(dt, t);
        break;
      case 'ready':
        this.stepReady(dt, t);
        break;
      case 'open':
        this.stepOpen(dt, t);
        break;
      case 'reveal':
        this.stepReveal(dt, t);
        break;
    }
    this.stepChute(dt);
    this.stepFlare(dt, t);
    this.stepPlane(dt);
    this.sparks.update(dt);
    this.puffs.update(dt);
    this.confetti.update(dt);
    this.stepSnow(dt, t);
    this.env.update(t, dt);
    this.place(dt);
    festiveTick(t);
    const nightWas = archU.archNight.value;
    archU.archNight.value = 1;
    // Maketler küçültülmüş: süs lambaları da onlarla küçülsün
    lampU.lampScaled.value = 1;
    updateLamps(this.camera, this.renderer.domElement.clientHeight, t);
    this.renderer.render(this.scene, this.camera);
    lampU.lampScaled.value = 0;
    archU.archNight.value = nightWas;
    this.raf = requestAnimationFrame(this.animate);
  };

  private stepPlane(dt: number): void {
    const p = this.plane;
    if (!p || !p.root.visible) return;
    p.root.position.x += 27 * dt;
    p.root.position.y += Math.sin(this.pt * 1.4) * 0.15 * dt;
    p.root.rotation.z = Math.sin(this.pt * 0.9) * 0.04;
    for (const pr of p.model.props) pr.rotation.z += dt * 40;
    if (p.root.position.x > 60) p.root.visible = false;
  }

  private stepDrop(dt: number, t: number): void {
    const p = this.plane!;
    const c = this.crate.root;
    if (!this.released && p.root.position.x >= -5) {
      this.released = true;
      this.relT = 0;
      this.relFrom.set(p.root.position.x, p.root.position.y - 1.4, p.root.position.z);
      c.position.copy(this.relFrom);
      c.visible = true;
      this.vy = -1;
    }
    if (!this.released) {
      this.camLook.set(p.root.position.x * 0.35, 7, -2);
      this.camPos.set(0, 2.4, 11.5);
      return;
    }
    this.relT += dt;
    if (this.relT > 0.5 && this.chuteT < 0) {
      this.chuteT = 0;
      this.chuteDrift = 0;
      this.chute.root.visible = true;
      (this.chute.canopy.material as THREE.Material).opacity = 1;
      (this.chute.lines.material as THREE.Material).opacity = 1;
    }
    // Serbest düşüş, sonra paraşütle ~4,6 m/s; yatayda iniş yerine (0, 0) süzülür
    if (this.chuteT < 0) this.vy -= 9.8 * dt;
    else this.vy += (-4.6 - this.vy) * Math.min(1, dt * 3.2);
    c.position.y += this.vy * dt;
    const total = 0.5 + (this.relFrom.y - 1.5) / 4.6;
    const u = clamp01(this.relT / total);
    c.position.x = this.relFrom.x * (1 - ease(u));
    c.position.z = this.relFrom.z * (1 - ease(u));
    c.rotation.z = Math.sin(t * 1.7) * 0.11 * (1 - u);
    c.rotation.x = Math.sin(t * 1.3 + 1) * 0.06 * (1 - u);
    // Uçağın ölçeğinde bırakılır (uçak küçültülmüş maket), inerken asıl boyuna büyür
    const sc = 0.3 + 0.7 * ease(u);
    c.scale.setScalar(sc);
    if (this.chuteT >= 0) {
      this.chute.root.position.set(c.position.x, c.position.y + (CRATE.h + CRATE.t + 3.1) * sc, c.position.z);
      this.chute.root.rotation.z = c.rotation.z * 0.6;
      this.chuteSize = sc;
    }
    this.camLook.set(c.position.x * 0.5, Math.max(1.2, c.position.y * 0.8 + 0.6), 0);
    this.camPos.set(0, 2.2 + Math.max(0, c.position.y) * 0.28, 11.5);
    if (c.position.y <= 0) this.land();
  }

  private land(): void {
    const c = this.crate.root;
    c.position.set(0, 0, 0);
    c.rotation.set(0, 0, 0);
    this.phase = 'land';
    this.pt = 0;
    this.shake = 0.3;
    const white = new THREE.Color(0xeaf2ff);
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * TAU;
      const r = 1.1;
      this.puffs.spawn(new THREE.Vector3(Math.cos(a) * r, 0.15, Math.sin(a) * r * 0.75), new THREE.Vector3(Math.cos(a) * 2.2, 0.6 + Math.random() * 0.6, Math.sin(a) * 1.6),
        white, 0.5, 1.7, 1.3, 0.75);
    }
    this.chuteDrift = 0.001;
    this.renderActions();
  }

  private stepLand(dt: number): void {
    // Kara oturma: kısa yaylanma
    const k = this.pt;
    this.crate.root.scale.set(1 + Math.sin(k * 18) * 0.04 * Math.max(0, 1 - k * 3), 1 - Math.sin(k * 18) * 0.06 * Math.max(0, 1 - k * 3), 1);
    if (k > 0.55) {
      this.crate.root.scale.setScalar(1);
      this.arrived();
    }
    void dt;
  }

  private stepChute(dt: number): void {
    if (!this.chute.root.visible) return;
    if (this.chuteT >= 0) this.chuteT += dt;
    // Açılış: küçük düğümden kubbeye
    const open = clamp01(this.chuteT / 0.55);
    const back = 1 + 2.2 * (open - 1) ** 3 + 1.2 * (open - 1) ** 2;
    const k = this.chuteSize;
    if (this.chuteDrift <= 0) {
      this.chute.root.scale.set((0.15 + 0.85 * back) * k, (0.35 + 0.65 * back) * k, (0.15 + 0.85 * back) * k);
      return;
    }
    // Sandık inince paraşüt rüzgârla arkaya ve yana sürüklenir, çöker, söner (kameranın önüne düşmesin)
    this.chuteDrift += dt;
    const d = this.chuteDrift;
    const r = this.chute.root;
    r.position.x += 2.2 * dt;
    r.position.z -= 2.6 * dt;
    r.position.y = Math.max(0.4, r.position.y - 3 * dt);
    const fold = clamp01(1 - d / 1.1);
    r.scale.set(0.4 + 0.6 * fold, Math.max(0.1, fold), 0.4 + 0.6 * fold);
    r.rotation.z = Math.min(1.2, r.rotation.z + dt * 1.4);
    const a = clamp01(1 - (d - 0.3) / 0.7);
    (this.chute.canopy.material as THREE.Material).opacity = a;
    (this.chute.lines.material as THREE.Material).opacity = a;
    if (d > 1.0) {
      r.visible = false;
      this.chuteDrift = 0;
      this.chuteT = -1;
    }
  }

  private stepTease(dt: number, t: number): void {
    const target = RARITY[this.drop!.skin.rarity].rank;
    this.stepAt += dt;
    if (this.shown < target && this.stepAt > STEP) {
      this.stepAt = 0;
      this.shown++;
      const c = this.tierColor(this.shown);
      const last = this.shown === target;
      this.sparks.burst(last ? 70 : 34, this.flareTip(), last ? 4.2 : 3, c, last ? 1.1 : 0.8, 0.5, 1.5);
      for (let i = 0; i < (last ? 6 : 3); i++) this.puffs.spawn(this.flareTip(), new THREE.Vector3((Math.random() - 0.5) * 1.4, 1 + Math.random(), (Math.random() - 0.5) * 1.4), c, 0.3, 1.2, 1.2, 0.8);
      this.shake = last ? 0.22 : 0.1;
      this.renderLadder();
    }
    if (this.shown >= target && this.stepAt > (target >= 3 ? 1.0 : 0.6)) {
      this.phase = 'ready';
      this.pt = 0;
      this.renderActions();
    }
    void t;
  }

  private stepReady(dt: number, t: number): void {
    const c = this.tierColor(this.shown);
    const g = this.glow.material as THREE.MeshBasicMaterial;
    g.color.copy(c);
    g.opacity = 0.22 + 0.12 * Math.sin(t * 3.2);
    // Sandık sabırsızlanır: iki saniyede bir kısa sallantı
    const w = Math.max(0, Math.sin(t * 1.6)) ** 10;
    this.crate.root.rotation.z = Math.sin(t * 22) * 0.02 * w;
    this.crate.root.position.y = Math.abs(Math.sin(t * 22)) * 0.03 * w;
    void dt;
  }

  private stepOpen(dt: number, t: number): void {
    const d = this.drop!;
    const rank = RARITY[d.skin.rarity].rank;
    const col = this.tierColor(rank);
    const k = this.pt;
    const c = this.crate;
    c.root.rotation.z = 0;
    c.root.position.y = 0;
    // Fiyonk fırlar ve küçülür
    const bt = clamp01(k / 0.75);
    c.bow.position.y = CRATE.h + CRATE.t + 0.06 + 3.2 * bt - 2.6 * bt * bt;
    c.bow.rotation.y += dt * 9;
    c.bow.scale.setScalar(Math.max(0.001, 1 - clamp01((k - 0.35) / 0.4)));
    c.bow.visible = k < 0.8;
    // Kapak yay çizip arkaya düşer
    const lt = clamp01((k - 0.08) / 1.05);
    const from = new THREE.Vector3(0, CRATE.h + CRATE.t, 0);
    const to = new THREE.Vector3(-0.5, 0.05, -2.5);
    c.lid.position.lerpVectors(from, to, ease(lt));
    c.lid.position.y += 2.6 * 4 * lt * (1 - lt);
    c.lid.rotation.set(-Math.PI * easeInOut(lt), 0, 0.35 * lt);
    // Yanlar sırayla açılır, karın üstünde zıplayıp yatar
    setCrateOpen(c, [0, 1, 2, 3].map((i) => bounce(clamp01((k - 0.2 - i * 0.06) / 0.6))));
    if (k > 1.2 && k - dt <= 1.2) {
      const w = new THREE.Color(0xeaf2ff);
      for (let i = 0; i < 5; i++) this.puffs.spawn(to.clone().add(new THREE.Vector3(Math.random() - 0.5, 0.1, Math.random() - 0.5)), new THREE.Vector3((Math.random() - 0.5) * 1.5, 0.5, (Math.random() - 0.5) * 1.5), w, 0.4, 1.2, 1, 0.6);
    }
    // Işık sütunu, konfeti ve kıvılcım
    const beamA = clamp01((k - 0.15) / 0.35) * (rank >= 5 ? 1.25 : 0.7 + rank * 0.08);
    this.setBeam(beamA, col);
    this.light.color.copy(col);
    this.light.intensity = beamA * 9;
    const g = this.glow.material as THREE.MeshBasicMaterial;
    g.color.copy(col);
    g.opacity = 0.2 + beamA * 0.35;
    if (k > 0.22 && k - dt <= 0.22) {
      const top = new THREE.Vector3(0, CRATE.h, 0);
      this.confetti.burst([40, 60, 80, 110, 160][rank - 1], top, [...FESTIVE, col.getHex()], 4.5 + rank * 0.4);
      if (rank >= 2) this.sparks.burst([0, 24, 50, 90, 150][rank - 1], top, 6, col, 1.3, 0.35, 2);
    }
    // Maket yükselir, hızla döner, yavaşlar
    const p = this.prize;
    if (p) {
      const u = clamp01((k - 0.35) / 1.35);
      p.root.visible = k > 0.3;
      p.root.position.set(0, 0.35 + (CRATE.h + 1.25) * ease(u), 0);
      p.root.scale.setScalar(0.55 + 0.45 * ease(u));
      p.root.rotation.y += dt * (0.6 + 7 * (1 - u) ** 2);
      for (const pr of p.model.props) pr.rotation.z += dt * 25;
    }
    this.stepFireworks(dt, rank, col);
    // Kamera yaklaşır
    const cu = easeInOut(clamp01(k / 1.6));
    this.camPos.lerpVectors(REST_POS, OPEN_POS, cu);
    // Maket kadrajın üst yarısında: alt köşelerde sonuç kartı ve düğme
    this.camLook.lerpVectors(REST_LOOK, OPEN_LOOK, cu);
    if (k > 1.55) {
      this.phase = 'reveal';
      this.pt = 0;
      this.yaw = p ? p.root.rotation.y : 0;
      this.spin = 0.6;
      this.renderActions();
      this.renderLadder();
      this.renderResult();
      this.renderSide();
    }
    void t;
  }

  private stepReveal(dt: number, t: number): void {
    const d = this.drop!;
    const rank = RARITY[d.skin.rarity].rank;
    const col = this.tierColor(rank);
    const p = this.prize;
    if (p) {
      // Açılıştaki dönüş yavaşlayıp durur; sonra oyuncu sürükleyerek sağa sola çevirir
      this.spin *= Math.exp(-dt * 1.6);
      if (this.dragX === null) this.yaw += dt * this.spin;
      p.root.rotation.y = this.yaw;
      p.root.position.y = 0.35 + CRATE.h + 1.25 + Math.sin(t * 1.1) * 0.06;
      p.root.rotation.z = Math.sin(t * 0.7) * 0.05;
      for (const pr of p.model.props) pr.rotation.z += dt * 6;
    }
    const a = (rank >= 5 ? 0.95 : 0.45 + rank * 0.06) * (0.92 + 0.08 * Math.sin(t * 2.3));
    this.setBeam(a, col);
    this.light.intensity = a * 8;
    this.stepFireworks(dt, rank, col);
  }

  private stepFireworks(dt: number, rank: number, col: THREE.Color): void {
    if (!this.fireworks.length) return;
    const k = this.phase === 'open' ? this.pt : 1.55 + this.pt;
    while (this.fireworks.length && k >= this.fireworks[0]) {
      this.fireworks.shift();
      const o = new THREE.Vector3((Math.random() - 0.5) * 12, 7.5 + Math.random() * 4, -7 - Math.random() * 5);
      const c = Math.random() < 0.5 ? col : new THREE.Color(rank >= 5 ? 0xfff0c0 : 0xffffff);
      this.sparks.burst(rank >= 5 ? 90 : 70, o, 5.5, c, 1.7, 0.18, 0);
    }
    void dt;
  }

  /** Fişeğin dumanı ve parıltısı (sandığın gösterilen basamağının renginde). */
  private stepFlare(dt: number, t: number): void {
    if (!this.flare.root.visible) return;
    const c = this.tierColor(this.shown);
    const g = this.flare.glow.material as THREE.SpriteMaterial;
    g.color.copy(c);
    this.flare.glow.scale.setScalar(0.45 + 0.12 * Math.sin(t * 17) + 0.06 * Math.sin(t * 31));
    // Duman açıldıktan sonra azalır
    const fade = this.phase === 'reveal' ? clamp01(1 - this.pt / 4) : 1;
    if (fade <= 0) return;
    this.smokeAt += dt;
    const every = 0.07 / Math.max(0.2, fade);
    while (this.smokeAt > every) {
      this.smokeAt -= every;
      const smoke = c.clone().lerp(new THREE.Color(0xffffff), 0.25);
      this.puffs.spawn(this.flareTip(), new THREE.Vector3(0.15 + Math.random() * 0.25, 1.1 + Math.random() * 0.5, (Math.random() - 0.5) * 0.3), smoke, 0.2, 1.5, 2.6, 0.55 * fade);
    }
  }

  private stepSnow(dt: number, t: number): void {
    const pos = this.snow.geometry.getAttribute('position') as THREE.BufferAttribute;
    const a = pos.array as Float32Array;
    for (let i = 0; i < FLAKES; i++) {
      const k = i * 3;
      const ph = this.flake.phase[i];
      a[k] += (Math.sin(t * 0.8 + ph) * 0.25 + 0.12) * dt;
      a[k + 2] += Math.cos(t * 0.6 + ph) * 0.15 * dt;
      a[k + 1] -= 0.9 * this.flake.speed[i] * dt;
      if (a[k + 1] < 0) a[k + 1] = 12;
    }
    pos.needsUpdate = true;
  }

  /** Kamera: hedefine yumuşakça; sarsıntı. Dar sahnede geri çekilir (sandık ve maket sığsın). */
  private place(dt: number): void {
    const cam = this.camera;
    const narrow = Math.max(1, 1.45 / Math.max(0.5, cam.aspect));
    const want = this.camPos.clone();
    want.z *= narrow;
    want.y += (narrow - 1) * 1.2;
    const k = 1 - Math.exp(-dt * 4);
    cam.position.lerp(want, k);
    const look = (cam.userData.look as THREE.Vector3 | undefined) ?? this.camLook.clone();
    look.lerp(this.camLook, k);
    cam.userData.look = look;
    cam.lookAt(look);
    if (this.shake > 0) {
      this.shake = Math.max(0, this.shake - dt);
      cam.position.x += (Math.random() - 0.5) * this.shake * 0.3;
      cam.position.y += (Math.random() - 0.5) * this.shake * 0.3;
    }
  }
}

