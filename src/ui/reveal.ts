// Görünüm açılışının akışı (2026-12-18, kullanıcı tasarımı; hangarın kendisi render/reveal.ts). Günlük mağazada bir görünüm alınınca
// ekran kararır, uçak yılbaşı için süslenmiş geniş bir hangarda karanlıkta durur. Lamba sıraları şalter sesiyle arkadan öne yanar,
// kamera bu sırada yaklaşır; en son görünümün kendi ışıkları, adı ve düğmeler gelir. Sonra uçak sürüklenerek çevrilir, hangar ışığı
// kapatılıp açılır (küçük ortam ışıkları hep yanar), görünüm buradan kuşanılır. Arkada hangarın sac duvarlarında esen rüzgâr: ışıklar
// yanmaya başlarken açılır, oyuncu ekranı kapatana dek döner; en arkada, rüzgârdan da kısık, uzak köşeden bir çalar kutu O Tannenbaum
// çalar (2026-12-18, kullanıcı). İkisi de mağazada yüklenir, mağaza kapanınca bellekten çıkar.
//
// Mağazanın çizicisiyle çalışır (ikinci WebGL bağlamı açılmaz): tuvali alır, kapanınca geri verir. Hangar dosyaları gelmezse ya da
// ekran kartı çizemiyorsa açılış atlanır; görünüm zaten oyuncunundur.

import type * as THREE from 'three';
import { originName, type AircraftSpec } from '../sim/aircraft/specs';
import { ensurePaint, ensureSkin, requestSkin } from '../render/models';
import { BAY_TINT, BAY_YAW } from '../render/bay';
import { OWN_AT, REVEAL_END, ROW_AT, RevealScene, canReveal, dropHall, loadHall, strike } from '../render/reveal';
import { RARITY, equipSkin, equippedSkin, type Rarity, type SkinDef } from '../skins';
import { ON_DEMAND, sound, type Ambience } from '../audio/sound';
import { Turntable } from './turn';
import { frameGap, settings } from './settings';
import { esc } from './dom';
import { L } from '../i18n';

export interface Unveiled {
  spec: AircraftSpec;
  skin: SkinDef;
  rarity: Rarity;
}

/** load: perde kapalı, hangar hazırlanıyor; show: ışıklar yanıyor; free: oyuncu uçağı inceliyor; leave: perde kapanıyor. */
type Phase = 'off' | 'load' | 'show' | 'free' | 'leave';

const TOUCH = matchMedia('(pointer: coarse)').matches;
/** Perdenin kapanması (ms; style.css .rv-veil ile aynı). */
const VEIL = 380;
/** Dosyalar bu sürede gelmezse açılışsız devam edilir (ms). */
const PATIENCE = 14_000;
/** Hangar dosyaları gelince sesler hâlâ inmekteyse en çok bu kadar beklenir (ms); gelmezse açılış sessiz başlar. */
const SOUND_WAIT = 1500;
/** Bu andan sonra dokunuş ya da Esc açılışı hızlandırır (s): satın alma düğmesine çift basan oyuncu kaçırmasın. */
const SKIP_FROM = 0.8;
/** Görüntünün yukarı kayması: alttaki adın payı (yüksekliğin oranı). */
const LIFT = 0.05;
/** Çizilen nokta sayısı (Düşük, Orta, Yüksek): telefonda ekranın tamamı değil. */
const PIXELS = TOUCH ? [1.0e6, 1.6e6, 2.2e6] : [1.3e6, 2.4e6, 3.4e6];

const sleep = (ms: number) => new Promise<void>((ok) => setTimeout(ok, ms));
const paint = () => new Promise<void>((ok) => requestAnimationFrame(() => setTimeout(ok, 0)));
const ramp = (t: number, a: number, b: number) => Math.min(1, Math.max(0, (t - a) / (b - a)));

const small = (): boolean => TOUCH || settings.graphics.quality === 'low';
const fine = (): 0 | 1 | 2 => ({ low: 0, medium: 1, high: 2, ultra: 2 } as const)[settings.graphics.quality];

export class RevealBox {
  /** Görünüm buradan kuşanıldı (mağaza kendi penceresini yeniler). */
  onEquip: (() => void) | null = null;
  private phase: Phase = 'off';
  private el: HTMLElement | null = null;
  private look: Unveiled | null = null;
  private done: (() => void) | null = null;
  private r: THREE.WebGLRenderer | null = null;
  private scene: RevealScene | null = null;
  private level: 0 | 1 | 2 = 0;
  private readonly turn = new Turntable({ tilt: [-0.07, 0.5], zoom: [0.8, 2.6] });
  /** Açılışın saniyesi ve hızı; sıradaki sesin lamba sırası. */
  private t = 0;
  private speed = 1;
  private next = 0;
  private k = 0;
  /** Hangar ışığı: açık mı, şalterden beri geçen süre, sıraların şalter anındaki parlaklığı. */
  private light = true;
  private since = 99;
  private readonly from = new Float32Array(6);
  /** Hangar rüzgârı ve çalar kutu (ekran açıkken döner). */
  private tunes: Ambience[] = [];
  private raf = 0;
  private last = 0;
  private lastRaf = 0;
  private slow = 0;
  private size = '';
  private ratio = 1;
  private ratioWas = 1;
  /** Yarıda kesilen hazırlıkları ayırır. */
  private serial = 0;
  private readonly t0 = performance.now();

  constructor(private readonly host: HTMLElement) {
    this.turn.onGrab = () => this.hurry();
  }

  get isOpen(): boolean {
    return this.phase !== 'off';
  }

  /** Hangar dosyalarını önceden indir: alınabilecek bir görünüme bakılırken (veri tasarrufu açıksa beklenir). */
  preload(): void {
    if ((navigator as { connection?: { saveData?: boolean } }).connection?.saveData) return;
    loadHall(small()).catch(() => undefined);
    void sound.want(ON_DEMAND);
  }

  /** Açılışı oynat. done: pencere kapandı (ya da açılamadı), tuval geri alınabilir. */
  async play(r: THREE.WebGLRenderer, look: Unveiled, done: () => void): Promise<void> {
    if (this.isOpen || !canReveal(r)) {
      done();
      return;
    }
    const serial = ++this.serial;
    const here = () => serial === this.serial;
    this.phase = 'load';
    this.r = r;
    this.look = look;
    this.done = done;
    this.ratioWas = r.getPixelRatio();
    const heard = sound.want(ON_DEMAND);
    this.build(look);
    const dark = sleep(VEIL);
    const late = sleep(PATIENCE).then(() => {
      throw new Error('hangar dosyaları gecikti');
    });
    late.catch(() => undefined);
    try {
      const files = Promise.all([
        loadHall(small()),
        requestSkin(look.spec.model) ? null : ensureSkin(look.spec.model),
        look.skin.paint ? ensurePaint(look.spec.model, look.skin.paint) : null,
      ]);
      const [hall] = await Promise.race([files, late]);
      await Promise.race([heard, sleep(SOUND_WAIT)]);
      await dark;
      if (!here()) return;
      this.el!.querySelector('.rv-stage')!.append(r.domElement);
      await this.prepare(r, hall, look, here);
      if (!here()) return;
    } catch (e) {
      console.warn('açılış', e);
      await dark;
      if (here()) this.finish();
      return;
    }
    this.phase = 'show';
    this.speed = 1;
    this.next = 0;
    this.light = true;
    this.since = 99;
    this.turn.enabled = false;
    this.turn.reset(BAY_YAW);
    this.t = matchMedia('(prefers-reduced-motion: reduce)').matches ? REVEAL_END : 0;
    if (this.t) this.next = ROW_AT.length;
    this.el!.classList.add('on');
    this.hush(0);
    // Rüzgâr karanlıkta hemen; çalar kutu ışıklar yandıkça uzaktan belirir
    this.tunes = [sound.ambience('wind', 'ui'), sound.ambience('musicbox', 'ui', OWN_AT)].filter((a): a is Ambience => !!a);
    this.slow = 0;
    this.last = this.lastRaf = performance.now();
    this.raf = requestAnimationFrame(this.animate);
  }

  /** Esc, Android geri tuşu: açılış sürerken hızlandırır, bitince kapatır; hazırlık uzadıysa vazgeçer. */
  back(): void {
    if (this.phase === 'show') this.hurry();
    else if (this.phase === 'free') void this.leave();
    else if (this.phase === 'load') this.finish();
  }

  /** Mağaza kapandı: hangar bellekten çıkar. */
  drop(): void {
    this.serial++;
    this.hush();
    sound.release(ON_DEMAND);
    cancelAnimationFrame(this.raf);
    this.phase = 'off';
    this.el?.remove();
    this.el = null;
    this.done = null;
    this.r = null;
    this.scene?.dispose();
    this.scene = null;
    dropHall();
  }

  // ---------------------------------------------------------------- pencere

  private build(look: Unveiled): void {
    const el = document.createElement('div');
    el.className = 'rv';
    el.tabIndex = -1;
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-modal', 'true');
    el.setAttribute('aria-label', L('Yeni görünümün', 'Your new look'));
    el.style.setProperty('--tint', `#${BAY_TINT[look.rarity].toString(16).padStart(6, '0')}`);
    el.innerHTML = `<div class="rv-stage"></div>
      <i class="rv-veil"></i>
      <p class="rv-wait" role="status">${L('Hangar hazırlanıyor…', 'Getting the hangar ready…')}</p>
      <div class="rv-foot">
        <div class="rv-name"><em>${esc(RARITY[look.rarity].name)}</em><h3>${esc(look.skin.name)}</h3><p><b>${esc(look.spec.name)}</b><span>${esc(originName(look.spec.origin))}</span></p></div>
        <div class="rv-act"></div>
      </div>
      <button class="close rv-x" data-rv="close" title="${L('Mağazaya dön (Esc)', 'Back to the shop (Esc)')}">✕</button>`;
    el.addEventListener('click', (e) => this.onClick(e));
    el.addEventListener('keydown', (e) => {
      if ((e.key === 'Enter' || e.key === ' ') && this.phase === 'show') {
        e.preventDefault();
        this.hurry();
      }
    });
    this.el = el;
    this.paintAct();
    this.turn.bind(el.querySelector<HTMLElement>('.rv-stage')!);
    this.host.append(el);
    el.focus({ preventScroll: true });
  }

  private paintAct(): void {
    const { spec, skin } = this.look!;
    const worn = equippedSkin(spec)?.id === skin.id;
    this.el!.querySelector('.rv-act')!.innerHTML = `<button class="sh-light" data-rv="light" aria-pressed="${this.light}"><i aria-hidden="true"></i><span>${L('Hangar ışığı', 'Hangar lights')}</span></button>
      ${worn ? `<button class="rv-worn" data-rv="close"><span>${L('Kuşanıldı', 'Equipped')}</span></button>` : `<button class="primary" data-rv="equip">${L('Kuşan', 'Equip')}</button>`}`;
  }

  private onClick(e: Event): void {
    const b = (e.target as HTMLElement).closest<HTMLElement>('[data-rv]');
    if (!b || this.phase !== 'free') return;
    switch (b.dataset.rv) {
      case 'close':
        void this.leave();
        return;
      case 'equip':
        equipSkin(this.look!.spec.id, this.look!.skin.id);
        this.paintAct();
        this.onEquip?.();
        return;
      case 'light':
        this.light = !this.light;
        b.setAttribute('aria-pressed', String(this.light));
        this.from.set(this.scene!.row);
        this.since = 0;
        this.clunk(this.light ? 3 : 1, this.light ? 0.6 : 0.4);
        return;
    }
  }

  private hurry(): void {
    if (this.phase === 'show' && this.t > SKIP_FROM) this.speed = 5;
  }

  /** Perde kapanır, tuval mağazaya döner. */
  private async leave(): Promise<void> {
    const serial = ++this.serial;
    this.phase = 'leave';
    this.el!.classList.add('off');
    this.hush();
    await sleep(VEIL * 0.75);
    if (serial === this.serial) this.finish();
  }

  private finish(): void {
    this.serial++;
    this.hush();
    cancelAnimationFrame(this.raf);
    this.phase = 'off';
    // Çizim hedefleri bırakılır; hangar ve gölgelendiriciler sıradaki alışverişe kalır
    this.scene?.dispose();
    this.r?.setPixelRatio(this.ratioWas);
    const { el, done } = this;
    this.el = this.done = this.r = null;
    done?.();
    if (!el) return;
    el.classList.add('gone');
    setTimeout(() => el.remove(), 420);
  }

  // ---------------------------------------------------------------- çizim

  private async prepare(r: THREE.WebGLRenderer, hall: Awaited<ReturnType<typeof loadHall>>, look: Unveiled, here: () => boolean): Promise<void> {
    const level = fine();
    if (!this.scene || this.level !== level) {
      this.scene?.dispose();
      this.scene = new RevealScene(hall, level);
      this.level = level;
    }
    const s = this.scene;
    s.show(look.spec, look.skin, BAY_TINT[look.rarity]);
    this.turn.reset(BAY_YAW);
    this.k = s.stage(REVEAL_END);
    this.size = '';
    this.ratio = 0;
    this.fit();
    // Gölgelendiriciler arka planda derlensin, ilk kareler perdenin arkasında çizilsin: açılış takılarak başlamasın
    await s.compile(r);
    const gl = r.getContext();
    const px = new Uint8Array(4);
    /** Bu çözünürlükte bir karenin süresi (ms): ilk çizim hedefleri kurar, ikincisi ölçülür. */
    const cost = async (ratio: number): Promise<number> => {
      this.ratio = ratio;
      this.size = '';
      let ms = 0;
      for (let i = 0; i < 2; i++) {
        await paint();
        if (!here()) return 0;
        const a = performance.now();
        this.draw(a);
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        ms = performance.now() - a;
      }
      return ms;
    };
    const full = this.ratio;
    const ms = await cost(full);
    if (ms < 7 && full < devicePixelRatio) await cost(Math.min(devicePixelRatio, full * 1.35));
    else if (ms > 21) {
      // Yarı çözünürlükte ne kadar kısalıyor: yük noktalardaysa süreye sığacak boy, işlemcideyse düşürmek işe yaramaz
      const half = await cost(full * Math.SQRT1_2);
      const fill = Math.max(0.01, 2 * (ms - half));
      const share = fill < 0.3 * ms ? 1 : Math.min(1, Math.max(0.32, (18 - (ms - fill)) / fill));
      await cost(full * Math.sqrt(share));
    }
  }

  /** Çizim alanı kutuyla birlikte; nokta bütçesi ekran boyuna bölünür. */
  private fit(): { w: number; h: number } {
    const box = this.el!.querySelector<HTMLElement>('.rv-stage')!;
    const w = Math.max(1, box.clientWidth);
    const h = Math.max(1, box.clientHeight);
    const size = `${w}x${h}`;
    if (size !== this.size) {
      if (this.size || !this.ratio) this.ratio = Math.min(devicePixelRatio, Math.sqrt(PIXELS[this.level] / (w * h)));
      this.size = size;
      this.r!.setPixelRatio(this.ratio);
      this.r!.setSize(w, h, false);
    }
    return { w, h };
  }

  private draw(now: number): void {
    const s = this.scene!;
    const { w, h } = this.fit();
    s.frame(w, h, this.k, this.turn.zoomNow, this.turn.tilt, LIFT);
    s.render(this.r!, this.turn.yaw, (now - this.t0) / 1000, h);
  }

  private animate = (now: number): void => {
    if (!this.el || !this.scene || !this.r) return;
    this.raf = requestAnimationFrame(this.animate);
    this.adapt(now - this.lastRaf);
    this.lastRaf = now;
    // Dokunulmuyorsa yalnız ampuller ve toz kıpırdar: 30 kare yeter
    const still = this.phase === 'free' && !this.turn.moving && this.since > 1.6;
    if (now - this.last < Math.max(frameGap(), still ? 30 : 0)) return;
    const dt = Math.min((now - this.last) / 1000, 0.066);
    this.last = now;
    if (this.phase === 'show') this.show(dt);
    else this.lamps(dt);
    this.turn.step(dt);
    this.draw(now);
  };

  private show(dt: number): void {
    this.t += dt * this.speed;
    this.k = this.scene!.stage(this.t);
    while (this.next < ROW_AT.length && this.t >= ROW_AT[this.next]) this.clunk(this.next++);
    if (this.t >= OWN_AT) this.el!.classList.add('named');
    if (this.t < REVEAL_END) return;
    this.k = this.scene!.stage(REVEAL_END);
    this.phase = 'free';
    this.turn.enabled = true;
    this.el!.classList.add('done');
  }

  /** Hangar ışığı düğmesi: yanarken arkadan öne, sönerken önden arkaya; karanlıkta göz alışır. */
  private lamps(dt: number): void {
    const s = this.scene!;
    if (this.since < 4) {
      this.since += dt;
      for (let i = 0; i < 6; i++) {
        const old = this.from[i] * (1 - ramp(this.since, this.light ? 0 : (5 - i) * 0.055, this.light ? 0.2 : (5 - i) * 0.055 + 0.16));
        s.row[i] = this.light ? Math.max(old, strike((this.since - i * 0.1) * 1.5)) : old;
      }
    }
    s.exposure += ((this.light ? 1 : 1.35) - s.exposure) * (1 - Math.exp(-dt * 3.2));
  }

  /** Kareler sürekli gecikiyorsa (28 kare/sn altı) çözünürlük bir basamak düşer. */
  private adapt(ms: number): void {
    this.slow = ms > 36 ? this.slow + 1 : Math.max(0, this.slow - 1);
    if (this.slow < 24 || this.ratio < 0.7) return;
    this.slow = 0;
    this.ratio *= 0.8;
    this.r!.setPixelRatio(this.ratio);
  }

  // ---------------------------------------------------------------- ses

  /** Rüzgâr ve çalar kutu söner (release sn). */
  private hush(release?: number): void {
    for (const a of this.tunes) a.stop(release);
    this.tunes = [];
  }

  /** Projektör şalteri: arkadaki sıralar uzak ve boğuk, öndekiler yakın ve tok. */
  private clunk(row: number, gain = 1): void {
    const near = row / 5;
    sound.play('spot', 'ui', {
      gain: (0.4 + 0.6 * near) * gain,
      rate: 1.06 - 0.1 * near + (row % 2 ? 0.015 : -0.015),
      lowpass: 1500 + 11_000 * near * near,
      pan: row % 2 ? 0.14 : -0.14,
    });
  }
}
