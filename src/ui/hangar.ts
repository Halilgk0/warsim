// Hangar: ülke sekmeleri ve seçili ülkenin uçakları (nesil satırlarında), dönen 3B model, gerçek veriler ve irtifaya göre hız/tırmanma grafiği.
// Yalnız araştırma ağacında olan, uçurulabilen uçaklar listelenir. Hava savunma bölümü aynı pencerede: sınıf sekmeleri ve silahlar,
// namlusu kalkıp inen ve gerçek ritmiyle ateş eden model (bilgiler hangarAA.ts).

import * as THREE from 'three';
import { ENGINE_NAMES, GENERATIONS, ROLE_NAMES, SPEC_LIST, generationInfo, originName, type AircraftSpec } from '../sim/aircraft/specs';
import { aircraftNode, LINE_ORDER, TECH, TECH_BY_ID, requiresOf, techVisible, type Research } from '../sim/tech';
import { NATIONS, nationOf, type NationId } from '../sim/nations';
import { modAppliesTo } from '../sim/mods';
import { quietShaders } from '../render/warm';
import { buildAircraftModel, ensureSkin, groundLift, requestSkin, wantRich } from '../render/models';
import { groundAngle } from '../sim/aircraft/flightModel';
import { sound, type Ambience } from '../audio/sound';
import { barrelOf, buildAAGun, muzzleDevice, poseStores, recoilAt, recoilLenAt } from '../render/structures';
import { ShowroomFlash } from '../render/effects';
import { missileGeometry, missileSize, storeMaterial } from '../render/storeModels';
import { MISSILES } from '../sim/aircraft/stores';
import { ensureGunSkin, requestGunSkin } from '../render/gunSkins';
import { AA_CLASS_NAMES, AA_CLASS_ORDER, AA_VEHICLE_ORDER, AA_WEAPONS, AA_WEAPON_ORDER, vehicleFloor, type AAWeaponId } from '../sim/structures/airDefense';

/** Hava savunması sekmeleri: topların üç sınıfı ve araçlar. */
const AA_TABS: { id: string; name: string; sub: string; list: AAWeaponId[] }[] = [
  ...AA_CLASS_ORDER.map((c) => ({ ...AA_CLASS_NAMES[c], id: c as string, list: AA_WEAPON_ORDER.filter((id) => AA_WEAPONS[id].cls === c && !AA_WEAPONS[id].vehicle) })).filter((t) => t.list.length > 0),
  { id: 'arac', name: L('Araçlar', 'Vehicles'), sub: L('kendinden yürüyen', 'self-propelled'), list: AA_VEHICLE_ORDER },
];
const aaTabOf = (id: AAWeaponId): string => (AA_WEAPONS[id].vehicle ? 'arac' : AA_WEAPONS[id].cls);
/** Vitrindeki aracın taret yönü (rad; aracın önünden soluna): namlular sol öne bakar. */
const SHOW_YAW = 0.6;
import { aaDetails } from './hangarAA';
import { esc, nf } from './dom';
import { EN, L, LOCALE } from '../i18n';
import { ENCYCLOPEDIA, encUrl } from '../ansiklopedi/liste';
import { XM_LIGHTS_HEAD } from './xmas';
import { QUALITY_RANK, settings } from './settings';
import { RICH } from '../platform';

const nf1 = new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 1 });
/** Vitrindeki art yakıcı: ağzın açılma, alevin büyüme ve sönme süreleri (sn; oyundaki uçuş modeliyle aynı), alevin ışın adımı. */
const AB = { open: 1.5, close: 1.8, light: 1.8, out: 1.1, at: 0.8 };
const AB_STEPS = { low: 14, medium: 22, high: 34, ultra: 48 };
const AB_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7.5h7.5l2 1.6v5.8l-2 1.6H3z" fill="currentColor"/><path d="M13.6 9.2C17 9.4 20 10.6 22.6 12 20 13.4 17 14.6 13.6 14.8 14.7 13 14.7 11 13.6 9.2z" fill="#ff9a3c"/><path d="M13.9 10.6c2 .2 3.7.8 5.1 1.4-1.4.6-3.1 1.2-5.1 1.4.5-.9.5-1.9 0-2.8z" fill="#ffe3a3"/></svg>';
/** Vitrindeki atışın namlu ucu ve doğrultusu (geçici). */
const _mz = new THREE.Vector3();
const _md = new THREE.Vector3();

const KMH = L('sa', 'h');
const SN = L('sn', 's');

/** İrtifaya göre azami hız (düz çizgi, alt eksen) ve tırmanma hızı (kesikli, üst eksen). */
function perfChart(s: AircraftSpec): string {
  const W = 320;
  const H = 170;
  const pad = { l: 34, r: 10, t: 18, b: 22 };
  const top = Math.max(s.ceiling + 1000, 6000);
  const n = s.perf.alt.findIndex((a) => a > top);
  const alt = s.perf.alt.slice(0, n < 0 ? undefined : n);
  const vmax = s.perf.vmax.slice(0, alt.length).map((v) => v * 3.6);
  const climb = s.perf.climb.slice(0, alt.length);
  const vTop = Math.ceil((Math.max(...vmax) * 1.08) / 100) * 100;
  const cTop = Math.max(5, Math.ceil(Math.max(...climb) / 5) * 5);
  const y = (h: number) => pad.t + (1 - h / top) * (H - pad.t - pad.b);
  const xv = (v: number) => pad.l + (v / vTop) * (W - pad.l - pad.r);
  const xc = (c: number) => pad.l + (c / cTop) * (W - pad.l - pad.r);
  const lineV = alt.map((h, i) => `${xv(vmax[i]).toFixed(1)},${y(h).toFixed(1)}`).filter((_, i) => vmax[i] > 0).join(' ');
  const lineC = alt.map((h, i) => `${xc(climb[i]).toFixed(1)},${y(h).toFixed(1)}`).join(' ');
  const grid = [0.25, 0.5, 0.75, 1].map((f) => `<line x1="${pad.l}" x2="${W - pad.r}" y1="${y(top * f)}" y2="${y(top * f)}" class="g"/>
    <text x="${pad.l - 4}" y="${y(top * f) + 3}" text-anchor="end">${nf.format((top * f) / 1000)} km</text>`).join('');
  return `<svg class="pchart" viewBox="0 0 ${W} ${H}">
    ${grid}
    <line x1="${pad.l}" x2="${pad.l}" y1="${pad.t}" y2="${H - pad.b}" class="a"/>
    <line x1="${pad.l}" x2="${W - pad.r}" y1="${H - pad.b}" y2="${H - pad.b}" class="a"/>
    <polyline points="${lineV}" class="v"/>
    <polyline points="${lineC}" class="c"/>
    <text x="${W - pad.r}" y="${H - 6}" text-anchor="end">${L('azami hız', 'top speed')} → ${nf.format(vTop)} km/${L('sa', 'h')}</text>
    <text x="${W - pad.r}" y="11" text-anchor="end" class="ct">${L('tırmanma', 'climb')} → ${cTop} m/${L('sn', 's')}</text>
    <circle cx="${xv(s.vMax * 3.6)}" cy="${y(s.vMaxAlt)}" r="3" class="v"/>
  </svg>`;
}

/** Hangar zemini: beton plakalar, ortada ışık havuzu, kenara doğru söner. Arka plan CSS'te (`.steel .preview`), sahne saydam. */
function hangarFloor(): THREE.CanvasTexture {
  const S = 512;
  const c = document.createElement('canvas');
  c.width = S;
  c.height = S;
  const x = c.getContext('2d')!;
  const g = x.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
  g.addColorStop(0, 'rgba(200, 226, 210, 0.36)');
  g.addColorStop(0.55, 'rgba(150, 182, 165, 0.17)');
  g.addColorStop(1, 'rgba(120, 150, 135, 0)');
  x.fillStyle = g;
  x.fillRect(0, 0, S, S);
  // Derzler yalnız ışığın düştüğü yerde görünür
  x.globalCompositeOperation = 'source-atop';
  x.strokeStyle = 'rgba(6, 10, 8, 0.4)';
  x.lineWidth = 2;
  for (let i = 1; i < 8; i++) {
    const p = (S * i) / 8;
    x.beginPath();
    x.moveTo(p, 0);
    x.lineTo(p, S);
    x.moveTo(0, p);
    x.lineTo(S, p);
    x.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

/** Listede görünen uçaklar: araştırma ağacında olup uçurulabilenler. */
const inTree = (s: AircraftSpec): boolean => {
  const node = aircraftNode(s.id);
  return !!node && !node.future;
};

export class Hangar {
  isOpen = false;
  private el = document.getElementById('hangar')!;
  private renderer: THREE.WebGLRenderer | null = null;
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(32, 1, 0.5, 2000);
  private pivot = new THREE.Group();
  private raf = 0;
  private spec: AircraftSpec = SPEC_LIST[0];
  private preview!: HTMLElement;
  private details!: HTMLElement;
  private last = 0;
  /** Vitrin sürüklenerek döner (2026-12-10 kullanıcı isteği: kendiliğinden dönmesin, oyuncu sağa sola çevirsin). */
  private drag: { x: number; yaw: number } | null = null;
  /**
   * Yakınlaştırma (2026-12-19: top modelleri çok ayrıntılandı, telefonda vitrin küçük kalıyordu): tekerlek ve iki parmak.
   * 1 = çerçeve; küçüldükçe kamera bakılan noktaya yaklaşır. Model değişince sıfırlanır, çift dokunuş da sıfırlar.
   */
  private zoom = 1;
  /**
   * Işık (2026-12-19, kullanıcı: "toplar plastik gibi"): top vitrininde güçlü anahtar ışık ve kendi gölgesi, arkadan kenar ışığı,
   * az dolgu ve oyunla aynı ton eşleme; uçak vitrini eski ışıkta.
   */
  private readonly hemi = new THREE.HemisphereLight(0xffffff, 0xd9cfbf, 1.8);
  private readonly sun = new THREE.DirectionalLight(0xffffff, 1.7);
  private readonly rim = new THREE.DirectionalLight(0xfff6ec, 0);
  private readonly catcher = new THREE.Mesh(new THREE.CircleGeometry(1, 48).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.42 }));
  private readonly view = { pos: new THREE.Vector3(), look: new THREE.Vector3() };
  private readonly touches = new Map<number, { x: number; y: number }>();
  private pinch: { d: number; zoom: number } | null = null;
  /** Araştırma durumu için (oyun bağlanınca). */
  hasAircraft: (id: string) => boolean = () => true;
  /** Oyuncunun araştırması (geliştirmelerin listesi için). */
  research: () => Research | null = () => null;
  /** Oyuncunun ülkesi (erken erişim): hangar o ülkenin sekmesiyle açılır; öteki ülkelerin uçaklarına da bakılır. */
  nation: () => NationId | undefined = () => undefined;
  /** Son açılıştaki ülke: ülke değişince (yeni harekât) hangar o ülkenin ilk uçağıyla açılır. */
  private lastNation: NationId | undefined | null = null;
  private mode: 'ac' | 'aa' = 'ac';
  private gunId: AAWeaponId = 'aa88';
  private readonly guns = new Map<AAWeaponId, THREE.Group>();
  /** Namlu alevi (oyundakiyle aynı kareler); ilk top gösterilince kurulur. */
  private flash: ShowroomFlash | null = null;
  /** Vitrindeki topun ateş ritmi. */
  private shot = { cooldown: 1, rounds: 0, recoilT: 1e9, reloading: false };
  /** Vitrinde namlunun çıktığı en dik açı (rad). */
  private showTop = 1.25;
  /** Rampadan ayrılan füze: doğrultusu, hızı, yaşı ve son alevin anı (sn). */
  private missile: { mesh: THREE.Mesh; dir: THREE.Vector3; v: number; t: number; lit: number } | null = null;
  /** Yapı malzemesi sis tanımlarını ister (arch.ts atmoSky); bu kadar yakında sis görünmez. */
  private readonly aaFog = new THREE.Fog(0xf6f1ea, 1e6, 2e6);
  private stateEl!: HTMLElement;
  private subEl!: HTMLElement;
  /** Art yakıcı gösterisi: düğme basılıyken ağız açılır, alev tutuşur, gerçek motorun sesi duyulur. */
  private readonly ab = { on: false, open: 0, flame: 0, spool: 0.3, lit: false };
  private abEl!: HTMLButtonElement;
  private abHum: Ambience | null = null;
  private rig: ReturnType<typeof buildAircraftModel>['rig'] = null;

  constructor() {
    // Ülke sekmeleri (2026-12-09 kullanıcı isteği: hangi ülke seçilirse seçilsin bütün uçaklara bakılsın ama karışık durmasın).
    // Ülkenin uçakları nesil satırlarında; satırda önce şerit sırası (hafif avcı → bombardıman), sonra yıl.
    const list = SPEC_LIST.filter(inTree);
    const origins = [...NATIONS.map((n) => n.origin), ...new Set(list.map((s) => s.origin))].filter((o, i, a) => a.indexOf(o) === i && list.some((s) => s.origin === o));
    const lineRank = (s: AircraftSpec): number => {
      const i = LINE_ORDER.indexOf(aircraftNode(s.id)?.line ?? 'hafif');
      return i < 0 ? LINE_ORDER.length : i;
    };
    const natPlanes = (o: string): string => GENERATIONS.map((g) => {
      const ps = list.filter((s) => s.origin === o && s.generation === g.id).sort((a, b) => lineRank(a) - lineRank(b) || a.year - b.year);
      return ps.length ? `<div class="gp-row"><span class="gp-gen" title="${esc(`${g.name} · ${g.era}`)}"><b>${g.label}</b><small>${esc(g.name)}</small></span>`
        + `<div class="gp-list">${ps.map((s) => `<button data-spec="${s.id}" title="${esc(s.name)}">${esc(s.abbr)}</button>`).join('')}</div></div>` : '';
    }).join('');
    // Araçlar da ülke satırlarında (tek listede ülkeler karışıyordu), ülke içinde güce göre
    const gunBtn = (id: AAWeaponId): string => `<button data-gun="${id}">${esc(AA_WEAPONS[id].name)}</button>`;
    const vehicleRows = (ids: AAWeaponId[]): string => NATIONS.map((n) => {
      const vs = ids.filter((id) => AA_WEAPONS[id].origin === n.origin);
      return vs.length ? `<div class="gp-row"><span class="gp-gen"><b>${esc(originName(n.origin))}</b></span><div class="gp-list">${vs.map(gunBtn).join('')}</div></div>` : '';
    }).join('');
    this.el.innerHTML = `
      <div class="modal-card hangar-card steel">
        <div class="modal-head">
          <div>
            <h2>${L('Hangar', 'Hangar')}</h2>
            <p class="muted hg-sub"></p>
          </div>
          <div class="seg hg-mode"><button data-mode="ac">${L('Uçaklar', 'Aircraft')}</button><button data-mode="aa">${L('Hava savunma', 'Air defence')}</button></div>
          <button class="close" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button>${XM_LIGHTS_HEAD}
        </div>
        <div class="gens gens-aa hidden">
          <div class="gen-tabs">${AA_TABS.map((c) => `<button data-cls="${c.id}"><b>${c.name}</b><small>${c.sub}</small></button>`).join('')}</div>
          ${AA_TABS.map((c) => (c.id === 'arac' ? `<div class="gen-planes nat-planes veh-planes" data-cls="arac">${vehicleRows(c.list)}</div>`
            : `<div class="gen-planes" data-cls="${c.id}">${c.list.map(gunBtn).join('')}</div>`)).join('')}
        </div>
        <div class="gens gens-ac">
          <div class="gen-tabs nat-tabs">${origins.map((o) => `<button data-nat="${esc(o)}"><b>${esc(originName(o))}</b><small>${list.filter((s) => s.origin === o).length}</small></button>`).join('')}</div>
          ${origins.map((o) => `<div class="gen-planes nat-planes" data-nat="${esc(o)}">${natPlanes(o)}</div>`).join('')}
        </div>
        <div class="hangar-body">
          <div class="preview"><span class="aa-state hidden"></span><button class="pv-ab hidden" aria-pressed="false">${AB_ICON}<span>${L('Art yakıcı', 'Afterburner')}</span></button><span class="pv-hint">${L('↔ Sürükleyerek çevir · yakınlaştır', '↔ Drag to turn · zoom')}</span></div>
          <div class="details"></div>
        </div>
      </div>`;
    this.preview = this.el.querySelector('.preview')!;
    this.details = this.el.querySelector('.details')!;
    this.stateEl = this.el.querySelector('.aa-state')!;
    this.subEl = this.el.querySelector('.hg-sub')!;
    this.abEl = this.el.querySelector('.pv-ab')!;
    this.abEl.addEventListener('click', () => this.setBurner(!this.ab.on));
    this.el.querySelector('.close')!.addEventListener('click', () => this.close());
    this.el.addEventListener('click', (e) => {
      if (e.target === this.el) this.close();
      const mode = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-mode]');
      if (mode) this.setMode(mode.dataset.mode as 'ac' | 'aa');
      const cls = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-cls]');
      if (cls) {
        const ids = AA_TABS.find((c) => c.id === cls.dataset.cls)?.list ?? [];
        const own = cls.dataset.cls === 'arac' ? nationOf(this.nation())?.origin : undefined;
        const first = ids.find((id) => AA_WEAPONS[id].origin === own) ?? ids[0];
        if (first) this.showGun(first);
      }
      const gun = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-gun]');
      if (gun) this.showGun(gun.dataset.gun as AAWeaponId);
      const tab = (e.target as HTMLElement).closest<HTMLButtonElement>('.gen-tabs button[data-nat]');
      if (tab) this.showNat(tab.dataset.nat!);
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-spec]');
      if (b) {
        const s = SPEC_LIST.find((x) => x.id === b.dataset.spec);
        if (s) this.show(s);
      }
    });

    this.scene.add(this.hemi);
    this.sun.position.set(-3, 6, 4);
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.bias = -0.0004;
    this.scene.add(this.sun, this.sun.target, this.rim);
    this.catcher.receiveShadow = true;
    this.catcher.visible = false;
    this.scene.add(this.catcher);
    const floor = new THREE.Mesh(new THREE.CircleGeometry(1, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: hangarFloor(), transparent: true, depthWrite: false }));
    floor.name = 'floor';
    floor.renderOrder = -1;
    this.scene.add(floor);
    this.scene.add(this.pivot);
    // Pencere boyu kadar vitrinin kendisi de değişir (uçak satırları iki sıraya kayınca kısalır): tuval onu izler, yoksa uçak alttan kesiliyordu
    new ResizeObserver(() => this.isOpen && this.resize()).observe(this.preview);
  }

  toggle(): void {
    if (this.isOpen) this.close();
    else this.open();
  }

  /** Hava savunma bölümünde belirli silahı aç. */
  openGun(id: AAWeaponId): void {
    this.gunId = id;
    this.mode = 'aa';
    this.open();
  }

  /** Art yakıcıyı aç ya da kapat. */
  private setBurner(on: boolean): void {
    this.ab.on = on && !!this.rig;
    this.abEl.classList.toggle('active', this.ab.on);
    this.abEl.setAttribute('aria-pressed', String(this.ab.on));
    if (this.ab.on) void sound.want(['eng_ab']);
    else this.hush();
  }

  private hush(): void {
    this.abHum?.stop(0.5);
    this.abHum = null;
    this.ab.lit = false;
  }

  /** Lülenin ve alevin her karesi (uçak yerde: Mach 0, deniz seviyesi). */
  private animateBurner(now: number, dt: number): void {
    const a = this.ab;
    const rig = this.rig;
    if (!rig) return;
    const to = (v: number, goal: number, step: number): number => v + Math.max(-step, Math.min(step, goal - v));
    a.spool = to(a.spool, a.on ? 1 : 0.3, dt / 1.2);
    const want = a.on && a.spool > 0.9;
    a.open = to(a.open, want || a.flame > 0.05 ? 1 : 0, dt / (want ? AB.open : AB.close));
    a.flame = to(a.flame, want && a.open >= AB.at ? 1 : 0, dt / (want ? AB.light : AB.out));
    if (a.on && a.flame > 0 && !a.lit) {
      a.lit = true;
      this.abHum = sound.ambience('eng_ab', 'ui', 1.4);
    }
    const px = (this.preview.clientHeight || 400) * 0.45 * (this.renderer?.getPixelRatio() ?? 1);
    rig.update({ open: a.open, flame: a.flame, spool: a.spool, mach: 0, sigma: 1, time: now / 1000, night: 0.6 }, px, AB_STEPS[settings.graphics.quality], false);
  }

  private setMode(mode: 'ac' | 'aa'): void {
    this.mode = mode;
    if (mode === 'aa') this.showGun(this.gunId);
    else this.show(this.spec);
  }

  /** Bölüm düğmeleri, başlık altı metni ve sekme satırları. */
  private syncMode(): void {
    const aa = this.mode === 'aa';
    for (const b of this.el.querySelectorAll<HTMLElement>('button[data-mode]')) b.classList.toggle('active', b.dataset.mode === this.mode);
    this.el.querySelector('.gens-aa')!.classList.toggle('hidden', !aa);
    this.el.querySelector('.gens-ac')!.classList.toggle('hidden', aa);
    this.stateEl.classList.add('hidden');
    this.setBurner(false);
    if (aa) {
      this.rig = null;
      this.abEl.classList.add('hidden');
    }
    this.dropMissile();
    if (!aa) this.flash?.clear();
    this.scene.fog = aa ? this.aaFog : null;
    this.hemi.color.set(aa ? 0xe4e9ee : 0xffffff);
    this.hemi.groundColor.set(aa ? 0x6b5e4c : 0xd9cfbf);
    this.hemi.intensity = aa ? 1.0 : 1.8;
    this.sun.color.set(aa ? 0xfff3e2 : 0xffffff);
    this.sun.intensity = aa ? 3.4 : 1.7;
    // Gölge kaliteye göre: Düşük'te yok, Orta'da yalnız yerde (1024, PCF), Yüksek'te top kendi üstüne de gölge alır (2048, yumuşak)
    const q = settings.graphics.quality;
    const sh = aa && q !== 'low';
    this.sun.castShadow = sh;
    this.rim.intensity = aa ? 1.3 : 0;
    this.catcher.visible = sh;
    const res = q === 'ultra' ? 4096 : q === 'high' ? 2048 : 1024;
    if (this.sun.shadow.mapSize.x !== res) {
      this.sun.shadow.mapSize.set(res, res);
      this.sun.shadow.map?.dispose();
      this.sun.shadow.map = null;
    }
    if (this.renderer) {
      this.renderer.toneMapping = aa ? THREE.NeutralToneMapping : THREE.NoToneMapping;
      this.renderer.shadowMap.enabled = sh;
      this.renderer.shadowMap.type = QUALITY_RANK[q] >= 2 ? THREE.PCFSoftShadowMap : THREE.PCFShadowMap;
    }
    this.subEl.textContent = aa
      ? L('Gerçek uçaksavar sistemlerinden alınmış kalibre, mermi ve atış verileri. Menzil, tavan ve mermi uçuş süresi oyundaki hesapla aynıdır.',
        'Calibre, shell and rate-of-fire data taken from real anti-aircraft systems. Range, ceiling and shell flight time use the same calculation as the game.')
      : L('Gerçek uçaklardan alınmış kütle, kanat, motor ve silah verileri. Azami hız, tırmanış, dönüş ve menzil aynı uçuş modelinden türetilir: oyunda uçak tam olarak burada yazdığı gibi uçar.',
        'Mass, wing, engine and weapon data taken from the real aircraft. Top speed, climb, turn and range all come from the same flight model: in game, each aircraft flies exactly as written here.');
  }

  open(specId?: string): void {
    this.isOpen = true;
    if (specId) this.mode = 'ac';
    this.el.classList.remove('hidden');
    if (!this.renderer) {
      this.renderer = quietShaders(new THREE.WebGLRenderer({ antialias: true, alpha: true }));
      this.renderer.setClearColor(0x000000, 0);
      this.renderer.shadowMap.enabled = false;
      this.renderer.toneMappingExposure = 1.2;
      this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      this.preview.appendChild(this.renderer.domElement);
      this.bindDrag(this.renderer.domElement);
    }
    this.resize();
    let s = specId ? SPEC_LIST.find((x) => x.id === specId) : undefined;
    const nat = this.nation();
    if (nat !== this.lastNation) {
      // Yeni harekât başka ülkeyle: hangar o ülkenin avcısıyla açılır
      this.lastNation = nat;
      const n = nationOf(nat);
      if (!s && n) s = SPEC_LIST.find((x) => x.id === n.fighter);
    }
    if (this.mode === 'aa') this.showGun(this.gunId);
    else this.show(s ?? this.spec);
    this.last = performance.now();
    cancelAnimationFrame(this.raf);
    this.raf = requestAnimationFrame(this.animate);
  }

  /** Uçan füzeyi sahneden al. */
  private dropMissile(): void {
    this.missile?.mesh.removeFromParent();
    this.missile = null;
  }

  close(): void {
    this.dropMissile();
    this.isOpen = false;
    this.el.classList.add('hidden');
    this.setBurner(false);
    cancelAnimationFrame(this.raf);
  }

  private resize(): void {
    if (!this.renderer) return;
    const w = this.preview.clientWidth || 600;
    const h = this.preview.clientHeight || 400;
    this.renderer.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  /** Ülke sekmesi: o ülkenin uçakları görünür; satır sayısı değişirse önizleme yeni boyuta uyar. */
  private showNat(origin: string): void {
    for (const t of this.el.querySelectorAll<HTMLElement>('.gen-tabs button[data-nat]')) t.classList.toggle('active', t.dataset.nat === origin);
    for (const p of this.el.querySelectorAll<HTMLElement>('.gen-planes[data-nat]')) p.classList.toggle('hidden', p.dataset.nat !== origin);
    this.resize();
  }

  private showGun(id: AAWeaponId): void {
    this.gunId = id;
    const w = AA_WEAPONS[id];
    const r = this.research();
    this.syncMode();
    const cls = aaTabOf(id);
    for (const t of this.el.querySelectorAll<HTMLElement>('button[data-cls]')) t.classList.toggle('active', t.dataset.cls === cls);
    for (const p of this.el.querySelectorAll<HTMLElement>('.gen-planes[data-cls]')) p.classList.toggle('hidden', p.dataset.cls !== cls);
    for (const b of this.el.querySelectorAll<HTMLButtonElement>('button[data-gun]')) {
      const g = AA_WEAPONS[b.dataset.gun as AAWeaponId];
      b.classList.toggle('active', g.id === id);
      b.classList.toggle('locked', !!r && !r.has(g.requires ?? undefined));
      const box = g.id === id ? b.closest<HTMLElement>('.gen-planes') : null;
      if (box) {
        // Yalnız listeyi kaydır: scrollIntoView pencereyi de oynatabiliyor
        const a = b.getBoundingClientRect(), z = box.getBoundingClientRect();
        if (a.top < z.top) box.scrollTop -= z.top - a.top;
        else if (a.bottom > z.bottom) box.scrollTop += a.bottom - z.bottom;
      }
    }
    this.resize();
    this.pivot.clear();
    this.pivot.userData.props = [];
    this.pivot.rotation.z = 0;
    // Blender dokulu model henüz yüklenmediyse kodla kurulan görünür; yüklenince vitrin yenilenir
    let gun = this.guns.get(id);
    if (!gun || (!gun.userData.baked && requestGunSkin(id))) {
      gun = buildAAGun(id);
      this.guns.set(id, gun);
    }
    if (!gun.userData.baked) void ensureGunSkin(id).then(() => { if (requestGunSkin(id) && this.isOpen && this.mode === 'aa' && this.gunId === id) this.showGun(id); });
    const u = gun.userData;
    // Araç yandan (sol yanı ve önü görünür), top önden
    this.pivot.rotation.y = w.vehicle ? -0.45 : 0.5;
    // Aracın taret ekseni gövdenin ortasında değil: vitrin gövdenin ortası çevresinde döner
    if (w.vehicle) {
      gun.removeFromParent();
      gun.position.set(0, 0, 0);
      gun.updateMatrixWorld(true);
      const c = new THREE.Box3().setFromObject(gun).getCenter(new THREE.Vector3());
      gun.position.set(-c.x, 0, -c.z);
    }
    this.pivot.add(gun);
    // Araçta taret yana döner (namlular gövdenin üstünden yukarı); topta dönen kısım hep önde
    (u.yaw as THREE.Object3D).rotation.y = w.vehicle ? SHOW_YAW : 0;
    // Çerçeve: topun boyuna göre; namlu ucuna ateş işareti
    // Çerçeve namlu en dik açıdayken ölçülür: top yukarı bakınca da sığsın
    // Çok uzun namlulu araçta (Gepard, XM246, ZSU-57-2) uçlar yine de sahnenin üstünden taşardı: onlarda namlu daha az kalkar
    const size = new THREE.Vector3();
    for (const top of [1.25, 0.85]) {
      this.showTop = top;
      (u.pitch as THREE.Object3D).rotation.x = -top;
      gun.updateMatrixWorld(true);
      new THREE.Box3().setFromObject(gun).getSize(size);
      if (!w.vehicle || size.y < 5.8) break;
    }
    (u.pitch as THREE.Object3D).rotation.x = -0.6;
    // Yerdeki uzun kollar (90 mm) çerçeveyi büyütüp topu küçültmesin: yükseklik ölçü, kollar taşabilir
    // Araç uzun ve alçak: bütün boyu sığsın; uzun namlusu dik kalkan araçta (M19A1) namlu uçları da
    const rad = w.vehicle ? Math.max(size.x, size.y * 1.2, size.z) * 0.9 : Math.min(Math.max(size.x, size.y, size.z), size.y * 1.15);
    if (!this.flash) {
      this.flash = new ShowroomFlash();
      this.scene.add(this.flash.mesh);
    }
    this.flash.clear();
    const floor = this.scene.getObjectByName('floor')!;
    floor.scale.setScalar(rad * 1.7);
    floor.position.y = 0;
    const self = QUALITY_RANK[settings.graphics.quality] >= 2;
    gun.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) {
        o.castShadow = true;
        o.receiveShadow = self;
      }
    });
    this.catcher.scale.setScalar(rad * 1.7);
    this.catcher.position.y = 0.003;
    this.sun.position.set(-rad * 0.45, rad * 3.0, rad * 2.6);
    this.sun.target.position.set(0, size.y * 0.25, 0);
    this.rim.position.set(-rad * 1.6, rad * 1.6, -rad * 1.9);
    const sc = this.sun.shadow.camera;
    sc.left = sc.bottom = -rad * 1.3;
    sc.right = sc.top = rad * 1.3;
    sc.near = rad * 0.5;
    sc.far = rad * 8;
    sc.updateProjectionMatrix();
    this.sun.shadow.normalBias = rad * 0.004;
    this.setView(rad * 1.2, rad * 0.82, rad * 1.42, 0, size.y * (this.showTop < 1 ? 0.4 : w.vehicle ? 0.36 : 0.26), 0);
    this.shot = { cooldown: 0.8, rounds: w.mag, recoilT: 1e9, reloading: false };
    this.details.innerHTML = aaDetails(w, r);
    this.details.scrollTop = 0;
  }

  /** Vitrindeki topun hareketi: namlu yavaşça kalkıp iner, simülasyonla aynı seri ve şarjör ritmiyle ateş eder. */
  private animateGun(now: number, dt: number): void {
    const w = AA_WEAPONS[this.gunId];
    const gun = this.guns.get(this.gunId);
    if (!gun) return;
    const u = gun.userData;
    const pitch = u.pitch as THREE.Object3D;
    // Araçta namlu ölü bölgenin altına inmez (kabinin ve gövdenin üstünden)
    const lo = w.vehicle ? vehicleFloor(w.id, SHOW_YAW) + 0.08 : -1;
    pitch.rotation.x = -Math.max(lo, (this.showTop + 0.35) / 2 + (Math.sin(now / 3200) * (this.showTop - 0.35)) / 2);
    const s = this.shot;
    s.cooldown -= dt;
    s.recoilT += dt;
    if (w.missile) return this.animateMissile(w, u, dt);
    poseStores(u, w.mag, dt);
    if (s.cooldown <= 0) {
      s.reloading = false;
      s.recoilT = 0;
      // Çok namlulu topta alev, oyundaki ateş sırasıyla namlu uçlarında (paralel parçadaki namlu dahil: dünya konumundan). Kodla
      // kurulan modelde tek uç var: dörtlü ve ikiz topta modeldeki namlu aralığı (Type 96 ikiz namluları ±0,135–0,15 m)
      const muzzles = u.muzzles as THREE.Object3D[] | undefined;
      if (muzzles?.length) muzzles[barrelOf(w.id, w.mag - s.rounds + 1, muzzles.length)].getWorldPosition(_mz);
      else {
        if (w.barrels === 4) _mz.set(s.rounds % 2 ? 0.25 : -0.25, s.rounds % 4 < 2 ? 0.2 : -0.18, 0);
        else _mz.set(w.barrels === 2 ? (s.rounds % 2 ? 0.14 : -0.14) : 0, 0, 0);
        (u.muzzle as THREE.Object3D).localToWorld(_mz);
      }
      this.flash?.fire(_mz, pitch.getWorldDirection(_md), w.bore, muzzleDevice(w.id));
      s.cooldown += 1 / w.rate;
      if (w.mag > 0 && --s.rounds <= 0) {
        s.rounds = w.mag;
        // Radarlı aracın dakikalar süren doldurması vitrinde kısa
        s.cooldown += w.stock ? 6 : w.reload;
        s.reloading = true;
      } else if (w.burst && (w.mag - s.rounds) % w.burst.n === 0) s.cooldown += w.burst.pause;
    }
    (u.recoil as THREE.Object3D).position.z = -recoilAt(s.recoilT, recoilLenAt(u, -pitch.rotation.x), u.recoilBack as number);
    this.flash?.update(dt, this.camera);
    const busy = s.reloading && s.recoilT > 0.15;
    this.stateEl.classList.toggle('hidden', !busy);
    if (busy) this.stateEl.textContent = w.stock ? L('Mermi yükleniyor', 'Loading ammunition') : w.drum ? L('Tambur değişiyor', 'Changing drum') : w.clip ? L('Tarak değişiyor', 'Changing clip') : L('Şarjör değişiyor', 'Changing magazine');
  }

  /** Füzeli araç: birkaç saniyede bir füze rampadan kendi motoruyla ayrılıp çıkar; dördüncüden sonra rampa bir süre boş kalır, yeniden dolar. */
  private animateMissile(w: (typeof AA_WEAPONS)[AAWeaponId], u: Record<string, unknown>, dt: number): void {
    const s = this.shot;
    const def = MISSILES[w.missile!.id];
    const { L: len } = missileSize(def.id);
    const pitch = u.pitch as THREE.Object3D;
    if (s.cooldown <= 0) {
      if (s.rounds <= 0) {
        s.rounds = w.mag;
        s.cooldown = 1.5;
      } else {
        this.dropMissile();
        const tips = u.muzzles as THREE.Object3D[];
        const mesh = new THREE.Mesh(missileGeometry(def.id, 1), storeMaterial());
        mesh.castShadow = true;
        pitch.getWorldQuaternion(mesh.quaternion);
        const dir = pitch.getWorldDirection(new THREE.Vector3());
        tips[(w.mag - s.rounds) % tips.length].getWorldPosition(mesh.position).addScaledVector(dir, -len / 2);
        this.scene.add(mesh);
        this.missile = { mesh, dir, v: 0, t: 0, lit: 0 };
        s.cooldown = --s.rounds > 0 ? 3.4 : 6;
      }
    }
    poseStores(u, s.rounds, dt);
    const m = this.missile;
    if (m) {
      m.t += dt;
      m.v += (def.thrust / def.mass) * dt;
      m.mesh.position.addScaledVector(m.dir, m.v * dt);
      // Motorun alevi lüleden geriye; kısa aralıkla yenilenir
      if (m.t - m.lit > 0.02) {
        m.lit = m.t;
        this.flash?.fire(_mz.copy(m.mesh.position).addScaledVector(m.dir, -len / 2), _md.copy(m.dir).negate(), 40, 'plain');
      }
      if (m.t > 1.2) this.dropMissile();
    }
    this.flash?.update(dt, this.camera);
    const empty = s.rounds <= 0 && !this.missile;
    this.stateEl.classList.toggle('hidden', !empty);
    if (empty) this.stateEl.textContent = L('Füzeler takılıyor', 'Loading missiles');
  }

  /** Vitrine uçağın modelini koy (pervaneler döndürülmek için kaydedilir). Uçak yerdeki duruşunda: kuyruk tekerlekli kuyruğu üstünde. */
  private placeModel(spec: AircraftSpec): ReturnType<typeof buildAircraftModel> {
    this.pivot.clear();
    this.rig?.dispose();
    const model = buildAircraftModel(spec.model, { gear: true, live: true });
    this.rig = model.rig;
    this.abEl.classList.toggle('hidden', !model.rig);
    model.root.rotation.x = spec.tailDragger ? -(groundAngle(spec) * Math.PI) / 180 : 0;
    this.pivot.add(model.root);
    this.pivot.userData.props = model.props;
    return model;
  }

  private show(spec: AircraftSpec): void {
    this.spec = spec;
    this.syncMode();
    for (const b of this.el.querySelectorAll<HTMLButtonElement>('button[data-spec]')) {
      b.classList.toggle('active', b.dataset.spec === spec.id);
      b.classList.toggle('locked', !this.hasAircraft(b.dataset.spec!));
    }
    this.showNat(spec.origin);
    const model = this.placeModel(spec);
    // Blender modeli henüz yüklenmediyse kodla boyanmış model görünür; yüklenince yalnız model değişir
    if (!requestSkin(spec.model)) void ensureSkin(spec.model).then(() => { if (this.spec === spec) this.placeModel(spec); });
    const r = model.radius;
    const floor = this.scene.getObjectByName('floor')!;
    floor.scale.setScalar(r * 2);
    // Zemin tekerleklerin altında (eskiden r × 0,35 aşağıdaydı: büyük uçaklar tekerlekleriyle metrelerce havada duruyordu)
    floor.position.y = -(groundLift(spec.model, -model.root.rotation.x, 1) ?? r * 0.35);
    this.pivot.rotation.z = 0;
    this.setView(r * 2.3, r * 1.25, r * 2.6, 0, -r * 0.08, 0);
    this.details.scrollTop = 0;

    const gen = generationInfo(spec.generation);
    const e = spec.engine;
    const m = spec.massEmpty + spec.fuelKg * 0.75;
    const engine = e.kind === 'jet'
      ? `${esc(e.name)} · ${nf1.format((e.kn ?? 0) * e.count)} kN${e.abKn ? L(` (art yakıcıyla ${nf1.format(e.abKn * e.count)} kN)`, ` (${nf1.format(e.abKn * e.count)} kN with afterburner)`) : ''} · ${L('gaz tepkisi', 'spool-up')} ~${e.spool} ${L('sn', 's')}`
      : `${esc(e.name)} · ${nf.format((e.kw ?? 0) * e.count)} kW (${nf.format(((e.kw ?? 0) * e.count) / 0.7355)} ${L('bg', 'hp')}) · ${L('kritik irtifa', 'critical altitude')} ${nf.format(e.critAlt)} m${e.wep > 1 ? ` · ${L('acil güç', 'WEP')} +${Math.round((e.wep - 1) * 100)}%` : ''}`;
    const node = aircraftNode(spec.id);
    const own = nationOf(this.nation());
    // Karışık (ülkesiz) harekâtta ülke ağaçlarının yeni uçakları yok: yalnız ülke seçilen harekâtta araştırılır
    const research = !spec.playable ? L('sonraki aşama', 'later stage') : own && own.origin !== spec.origin ? L('başka ülkenin ağacında', 'in another nation’s tree') : node && !techVisible(node, this.nation()) ? L('ülke seçilen harekâtta', 'in campaigns with a nation') : node?.starting ? L('başlangıçta açık', 'available from the start') : this.hasAircraft(spec.id) ? L('araştırıldı', 'researched') : `${L('araç ağacında', 'in the aircraft tree')}: ${node ? requiresOf(node, this.nation()).map((q) => TECH_BY_ID[q]?.specId ? SPEC_LIST.find((x) => x.id === TECH_BY_ID[q].specId)?.abbr : TECH_BY_ID[q]?.name).join(', ') : '—'}`;
    const rows: [string, string][] = [
      [L('Azami hız', 'Top speed'), L(`${nf.format(spec.vMax * 3.6)} km/sa · ${nf.format(spec.vMaxAlt)} m’de`, `${nf.format(spec.vMax * 3.6)} km/h at ${nf.format(spec.vMaxAlt)} m`)],
      [L('Deniz seviyesinde', 'At sea level'), `${nf.format(spec.vMaxSL * 3.6)} km/${KMH}`],
      [L('Tırmanma (deniz s.)', 'Climb (sea level)'), `${nf1.format(spec.climbRate)} m/${SN}`],
      [L('En iyi sürekli dönüş', 'Best sustained turn'), `${nf1.format(spec.turnTime)} ${SN} · ${nf.format(spec.turnSpeed * 3.6)} km/${KMH}`],
      [L('Tutunma hızı', 'Stall speed'), `${nf.format(spec.vStall * 3.6)} km/${KMH}`],
      [L('Kanat yükü', 'Wing loading'), `${nf.format(m / spec.wingArea)} kg/m²`],
      [e.kind === 'jet' ? L('İtki / ağırlık', 'Thrust / weight') : L('Güç / ağırlık', 'Power / weight'), e.kind === 'jet' ? nf1.format(((e.kn ?? 0) * e.count * 1000) / (m * 9.81)) : `${nf1.format((((e.kw ?? 0) * e.count) / m) * 1000)} W/kg`],
      [L('Yuvarlanma', 'Roll rate'), L(`${nf.format((spec.rollPeak * 180) / Math.PI)}°/sn · ${nf.format(spec.rollIas * 3.6)} km/sa’de`, `${nf.format((spec.rollPeak * 180) / Math.PI)}°/s at ${nf.format(spec.rollIas * 3.6)} km/h`)],
      [L('Dalış sınırı (Vne)', 'Dive limit (Vne)'), L(`${nf.format(spec.vne * 3.6)} km/sa gösterge · kritik Mach ${nf1.format(spec.mcrit)}`, `${nf.format(spec.vne * 3.6)} km/h IAS · critical Mach ${nf1.format(spec.mcrit)}`)],
      [L('Servis tavanı', 'Service ceiling'), `${nf.format(spec.ceiling)} m`],
      [L('Seyir', 'Cruise'), `${nf.format(spec.cruiseSpeed * 3.6)} km/${KMH} · ${nf.format(spec.cruiseAlt)} m`],
      [L('Dayanıklılık / menzil', 'Endurance / range'), `${nf.format(spec.fuelMinutes)} ${L('dk', 'min')} · ~${nf.format((spec.cruiseSpeed * spec.fuelMinutes * 60) / 1000)} km`],
      [L('Kütle (boş / yakıt)', 'Mass (empty / fuel)'), `${nf.format(spec.massEmpty)} kg / ${nf.format(spec.fuelKg)} kg`],
      ...(spec.radar ? [[L('Radar', 'Radar'), `${spec.radar.name} · ${spec.radar.ranging
        ? L(`nişangâha uzaklık verir (${nf1.format(spec.radar.track / 1000)} km)`, `gives the gunsight the range (${nf1.format(spec.radar.track / 1000)} km)`)
        : L(`avcıyı ~${nf.format(spec.radar.track / 1000)} km’den izler`, `tracks a fighter from ~${nf.format(spec.radar.track / 1000)} km`)}`] as [string, string]] : []),
      ...(spec.decoys ? [[L('Füzeye karşı', 'Against missiles'), `${spec.decoys.name} · ${spec.decoys.flares} flare + ${spec.decoys.chaff} chaff`] as [string, string]] : []),
      [L('Mürettebat / zırh', 'Crew / armour'), `${spec.crew} · ${spec.armor > 0.5 ? L('ağır zırh', 'heavy armour') : spec.armor > 0.12 ? L('hafif zırh', 'light armour') : L('zırh yok', 'no armour')}`],
      [L('Üretim', 'Production'), `${spec.buildTime} ${SN} · ${research}`],
    ];
    const guns = spec.guns.map((g) => `<span class="chip">${esc(g.name)}</span>`).join('') || `<span class="muted small">${L('yok', 'none')}</span>`;
    const turrets = spec.turrets.map((t) => `<span class="chip">${esc(t.name)}: ${esc(t.gun.name)}</span>`).join('');
    const loadouts = spec.loadouts.map((l) =>
      `<span class="chip">${esc(l.name)}${l.reqs.length ? ` · ${esc(l.reqs.map((r) => TECH_BY_ID[r]?.name ?? r).join(', '))}` : ''}</span>`).join('');
    const hps = spec.hardpoints.map((h) =>
      `<span class="chip">${esc(h.name)}${h.pylons > 1 ? ` ×${h.pylons}` : ''} · ${h.cap}${h.heavyCap ? `/${h.heavyCap}` : ''} kg</span>`).join('');
    this.details.innerHTML = `
      <div class="info-title">${esc(spec.name)} <span class="abbr">${esc(spec.abbr)}</span></div>
      <div class="badges"><span class="badge">${esc(originName(spec.origin))} · ${spec.year}</span><span class="badge">${gen.label} · ${gen.name}</span><span class="badge">${ROLE_NAMES[spec.role]}</span><span class="badge">${ENGINE_NAMES[e.kind]}</span></div>
      <p>${esc(spec.description)}</p>
      ${ENCYCLOPEDIA[spec.id] ? `<p><a class="enc-link" href="${encUrl(EN, spec.id)}" target="_blank" rel="noopener">${L('Tarihçesini ansiklopedide oku', 'Read its history in the encyclopedia')} ↗</a></p>` : ''}
      ${perfChart(spec)}
      <div class="kv"><span>${L('Motor', 'Engine')}</span><span>${engine}</span>${rows.map(([k, v]) => `<span>${k}</span><span>${esc(v)}</span>`).join('')}</div>
      <h3>${L('Silahlar', 'Guns')}</h3><div class="chips">${guns}</div>
      ${turrets ? `<h3>${L('Savunma taretleri', 'Defensive turrets')}</h3><div class="chips">${turrets}</div>` : ''}
      <h3>${L(`Askı noktaları · azami ${nf.format(spec.maxLoad)} kg`, `Hardpoints · max ${nf.format(spec.maxLoad)} kg`)}</h3><div class="chips">${hps || `<span class="muted small">${L('dış yük taşımaz', 'carries no external stores')}</span>`}</div>
      <h3>${L('Hazır yükler', 'Preset loadouts')}</h3><div class="chips">${loadouts}</div>
      ${this.upgrades(spec)}
      <h3>${L('Nesil özellikleri', 'Generation features')}</h3>
      <p class="muted">${esc(gen.summary)}</p>
      ${spec.playable ? '' : `<p class="note">${L('Bu uçak radar ve füze sistemiyle birlikte sonraki aşamada savaşa girecek.', 'This aircraft enters the war in a later stage, together with radar and missiles.')}</p>`}`;
  }

  /**
   * Bu uçağa etki eden geliştirmeler: uçağı açmak için gerekmez, araştırıldıkça değerlerine eklenir. Yalnız araştıran
   * tarafın uçaklarına uygulanır.
   */
  private upgrades(spec: AircraftSpec): string {
    const r = this.research();
    // Ülke seçen oyuncu (erken erişim): kendi ülkesinin uçağında ülkenin mühendisliği (nationTech.ts); başka ülkenin uçağı onun
    // ağacında, liste gösterilmez
    const nat = this.nation();
    if (nat && nationOf(nat)?.origin !== spec.origin) return '';
    const list = TECH.filter((t) => t.kind === 'mod' && !t.future && techVisible(t, nat) && modAppliesTo(t.id, spec, nat));
    if (!list.length) return '';
    const chips = list.map((t) => {
      const done = r?.has(t.id) ?? false;
      return `<span class="chip ${done ? '' : 'chip-off'}" title="${esc(t.desc)}">${done ? '✓' : '○'} ${esc(t.name)}${t.effect ? ` · ${esc(t.effect)}` : ''}</span>`;
    }).join('');
    return `<h3>${L('Geliştirmeler', 'Upgrades')}</h3>
      <p class="muted small">${L('Uçağı açmak için gerekmez; araştırdıkça bu uçağın değerlerine eklenir (✓ araştırıldı).', 'Not needed to unlock the aircraft; each one improves its figures once researched (✓ researched).')}</p>
      <div class="chips">${chips}</div>`;
  }

  /** Vitrinin çerçevesi (yeni model): yakınlaştırma sıfırlanır. */
  private setView(px: number, py: number, pz: number, lx: number, ly: number, lz: number): void {
    this.view.pos.set(px, py, pz);
    this.view.look.set(lx, ly, lz);
    this.zoom = 1;
    this.applyView();
  }

  private applyView(): void {
    const { pos, look } = this.view;
    this.camera.position.copy(look).addScaledVector(pos.clone().sub(look), this.zoom);
    this.camera.lookAt(look);
  }

  private setZoom(z: number): void {
    this.zoom = Math.min(1.15, Math.max(0.28, z));
    this.applyView();
  }

  /** Yatay sürükleme vitrini çevirir; dikey kaydırma sayfaya kalır (telefonda bilgiler kaydırılır). İki parmak ve tekerlek yakınlaştırır. */
  private bindDrag(cv: HTMLCanvasElement): void {
    cv.style.touchAction = 'pan-y';
    cv.style.cursor = 'grab';
    const spread = () => {
      const [a, b] = [...this.touches.values()];
      return Math.hypot(a.x - b.x, a.y - b.y);
    };
    cv.addEventListener('pointerdown', (e) => {
      this.touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
      cv.setPointerCapture(e.pointerId);
      if (this.touches.size === 2) {
        // İkinci parmak: çevirme biter, yakınlaştırma başlar
        this.drag = null;
        this.pinch = { d: Math.max(1, spread()), zoom: this.zoom };
        return;
      }
      this.drag = { x: e.clientX, yaw: this.pivot.rotation.y };
      cv.style.cursor = 'grabbing';
    });
    cv.addEventListener('pointermove', (e) => {
      if (this.touches.has(e.pointerId)) this.touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (this.pinch && this.touches.size === 2) {
        this.setZoom((this.pinch.zoom * this.pinch.d) / Math.max(1, spread()));
        return;
      }
      if (this.drag) this.pivot.rotation.y = this.drag.yaw + (e.clientX - this.drag.x) * 0.011;
    });
    const end = (e: PointerEvent) => {
      this.touches.delete(e.pointerId);
      if (this.touches.size < 2) this.pinch = null;
      this.drag = null;
      cv.style.cursor = 'grab';
    };
    cv.addEventListener('pointerup', end);
    cv.addEventListener('pointercancel', end);
    cv.addEventListener('wheel', (e) => {
      e.preventDefault();
      this.setZoom(this.zoom * Math.exp(e.deltaY * 0.0012));
    }, { passive: false });
    cv.addEventListener('dblclick', () => this.setZoom(1));
  }

  private animate = (now: number): void => {
    if (!this.isOpen || !this.renderer) return;
    // Karenin damgası pencerenin açıldığı andan önce olabilir: eksi süre art yakıcıyı bir an yakıyordu
    const dt = Math.max(0, Math.min((now - this.last) / 1000, 0.1));
    this.last = now;
    // Uçak tekerlekleri üstünde durur, sallanmaz (eskiden havada yana yatıp doğruluyordu)
    if (this.mode === 'aa') this.animateGun(now, dt);
    else if (this.rig) this.animateBurner(now, dt);
    // Masaüstü uygulamasının Ultra'sı: vitrindeki uçak da 4K dokusuyla (inene dek 2K; dokusu yoksa istek boşa düşer)
    if (this.mode === 'ac' && RICH && settings.graphics.quality === 'ultra') wantRich(this.spec.model);
    const props = (this.pivot.userData.props ?? []) as THREE.Object3D[];
    for (const p of props) p.rotation.z += dt * 30;
    this.renderer.render(this.scene, this.camera);
    this.raf = requestAnimationFrame(this.animate);
  };
}
