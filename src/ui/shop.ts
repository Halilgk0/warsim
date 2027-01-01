// Günlük mağaza (2026-12-17, kullanıcı: "günlük 4 görünüm, basınca showroom"): ana menüden açılır. Vitrin gece bir hangardır, dört
// bölmesinde günün dört görünümü durur (net/shop.ts; rastgele ülkelerin uçakları, herkese aynı, gün Türkiye saatiyle dönünce yenilenir).
// En nadiri geniş bölmede; nadirlik bölmenin arka duvarını yıkayan ışığın rengi. Günün ilk açılışında sac kapılar yaygından nadire
// doğru sırayla kalkar. Üst kirişte oyuncunun hangar anahtarları (dokununca anahtar paneli), günde bir kez bedava Yenile (kapılar
// iner, öbür dörtlüyle kalkar) ve Kapılar. Kapıların sesi hareketlerine göre (tools/sfx: kalkışta mandal tıkı, hızla açılıp kısılan
// takırtı, tepede dayanma; inişte hızlanan takırtı, 0,36 sn'de çarpma, sekme), bölmenin ekrandaki yerine göre sağdan ya da soldan.
// Görünümler hangar anahtarıyla alınır (net/shop.ts KEY_COST). Anahtar, yenileme hakkı ve sahiplik hesaptadır: alım ve yenileme
// sunucuda (looksSync.ts buyLook, persist.ts rollShop), anahtar paneli nereden kazanıldığını söyler (günlük görevler; ana sitede
// zümrüt kaplumbağayla da alınır). Misafir vitrine bakar, almak için giriş yapar. Erken erişimde anahtar, görünüm ve görevler ana
// oyundan ayrıdır (worker/index.ts `wallet`; her hesaba 30 anahtar), anahtar panelinde bu yazar.
// Bölme resimleri hazır dosya (public/magaza, tools/uretim/magaza.mjs): telefon dört model kurmaz. Bölmeye dokununca aynı sahnenin
// canlı 3B hâli açılır (render/bay.ts): uçak döner tablada sürüklenerek çevrilir (ui/turn.ts), yakınlaşır, hangar ışığı kapanınca
// ampuller parlar; yanında künyesi, fiyatı ve satın alma. Alınan görünüm yılbaşı hangarında açılır (ui/reveal.ts).
// Eski adreste mağaza yok (SHOP_ON). Google Play uygulamasında var ama kaplumbağa anılmaz (TURTLES_ON): anahtar yalnız görevlerden.

import * as THREE from 'three';
import { SPECS, ROLE_NAMES, originName, type AircraftSpec } from '../sim/aircraft/specs';
import { quietShaders } from '../render/warm';
import { ensureSkin, requestSkin } from '../render/models';
import { BAY_SHOT, BAY_TINT, BAY_YAW, HangarBay } from '../render/bay';
import { RARITIES, RARITY, SKINS, equipSkin, equippedSkin, ownsSkin, skinVersion, type SkinDef } from '../skins';
import { KEY_COST, dailyOffers, shopDay, shopDayEnd, type ShopOffer } from '../net/shop';
import { KEY_BUY_MAX, TURTLE_ITEMS } from '../net/shared';
import { KEY_ICON, KEY_IMG, keyCount } from '../hangarKeys';
import { buyLook } from '../looksSync';
import { currentAccount, rollShop, spendTurtles, turtleBalance } from '../persist';
import type { Rarity } from '../net/looks';
import { ApiError, OLD_SITE, serverNow } from '../net/api';
import { EARLY, SHOP } from '../edition';
import { frameGap, settings } from './settings';
import { TURTLES_ON, fmtTurtles, turtlePrice } from './turtles';
import { RevealBox } from './reveal';
import { sound } from '../audio/sound';
import { Turntable } from './turn';
import { esc } from './dom';
import { L } from '../i18n';

/** Mağaza bu sürümde gösterilir mi (eski adreste yok). */
export const SHOP_ON = SHOP && !OLD_SITE;

/** Hangar simgesi: kemerli çatı ve kapı kanatları. */
export const SHOP_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20V11c1.8-4.2 5-6.4 9-6.4s7.2 2.2 9 6.4v9"/><path d="M6.8 20v-7.6h10.4V20M6.8 16.2h10.4M2 20h20"/></svg>';

const ROLL_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.5 12a7.5 7.5 0 1 1-2.3-5.4"/><path d="M19.8 3.2v4.4h-4.4"/></svg>';
const DOOR_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 20V4.5h17V20"/><path d="M6.8 8h10.4M6.8 11.2h10.4"/><path d="M12 20.4v-5.6M9.4 17l2.6-2.6 2.6 2.6"/></svg>';

/** Kapıların bu gün (ve yenileme) için açıldığı (cihazda: yalnız gösteri). */
const SEEN_KEY = 'warsim.magaza.gorulen';
/** Bir anahtarın kaplumbağa bedeli. */
const KEY_TURTLES = TURTLE_ITEMS.key.turtles;

const read = (k: string): string => {
  try {
    return localStorage.getItem(k) ?? '';
  } catch {
    return '';
  }
};
const write = (k: string, v: string): void => {
  try {
    localStorage.setItem(k, v);
  } catch {
    /* gizli sekme: bu oturumda geçerli */
  }
};

/** Bugünün günü (sunucunun saatiyle: cihazın saati yanlışsa da vitrin herkesle aynı anda döner). */
const today = (): number => shopDay(serverNow());
/** Oyuncunun o günkü dörtlüsü: yenilemediyse ilk, yenilediyse ikinci (hesapta; misafirde hep ilk). */
const rollOf = (day: number): number => (currentAccount()?.shopRoll === day ? 1 : 0);

/** Oyuncunun bugünkü dört görünümü (özelleştirmenin "Bugün mağazada" işareti; mağaza kapalıyken de). */
export function todayOffers(): ShopOffer[] {
  if (!SHOP_ON) return [];
  const d = today();
  return dailyOffers(d, rollOf(d));
}

const img = (o: ShopOffer): string => `${import.meta.env.BASE_URL}magaza/${o.spec}-${o.skin}.webp`;
const tint = (r: Rarity): string => `#${BAY_TINT[r].toString(16).padStart(6, '0')}`;

/** Fiyat: anahtar simgesi ve sayısı. */
const price = (r: Rarity): string => `<img class="sh-key" src="${KEY_ICON}" alt="${L('anahtar', 'keys')}"><b>${KEY_COST[r]}</b>`;

/** Anahtarın nereden geldiği (kısa). */
const howKeys = (): string => (EARLY
  ? L('Biten her günlük görev 1 anahtar verir. Erken erişimdeki anahtarlar ve görünümler ana oyuna geçmez.', 'Every daily quest you finish gives 1 key. Keys and looks from early access do not carry over to the main game.')
  : TURTLES_ON
  ? L('Biten her günlük görev 1 anahtar verir; zümrüt kaplumbağayla da alınır.', 'Every daily quest you finish gives 1 key; you can also buy keys with emerald turtles.')
  : L('Biten her günlük görev 1 anahtar verir.', 'Every daily quest you finish gives 1 key.'));

/** Gün dönümüne kalan: 05:12:33. */
function clock(ms: number): string {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map((v) => String(v).padStart(2, '0')).join(':');
}

/** Ana menünün sol sütunundaki kutu: küçük hangar, günün dört bölmesi; hesapta anahtar sayısı. */
export function shopCard(): string {
  const day = today();
  const acc = currentAccount();
  const keys = acc ? `<em class="mm-shop-keys" title="${L('Hangar anahtarların', 'Your hangar keys')}"><img src="${KEY_ICON}" alt="${L('Anahtar', 'Keys')}"><b>${keyCount(acc)}</b></em>` : '';
  return `<button class="mm-shop" data-mm="shop"><span>${SHOP_ICON}<b>${L('Günlük mağaza', 'Daily shop')}</b>${keys}</span>
    <i>${dailyOffers(day, rollOf(day)).map((o) => `<img src="${img(o)}" alt="" style="--tint:${tint(o.rarity)}" onerror="this.style.visibility='hidden'">`).join('')}</i>
    <small>${L('Bugünün dört görünümü', 'Today’s four looks')}</small></button>`;
}

/** Anahtar paneli: kaç anahtar alınacak, ilk dokunuşu bekleyen satın alma, son ileti. */
interface KeyPanel {
  n: number;
  note: string;
  bad: boolean;
  busy: boolean;
  /** "Al" bir kez dokunuldu (onay bekliyor): zamanlayıcısı ve anı. */
  armed: number;
  armAt: number;
  /** Çizilen hâl: aynıysa yeniden çizilmez (tam o anda basılan düğme kaçmasın). */
  drawn: string;
}

export class ShopBox {
  isOpen = false;
  /** Sahiplenilen, kuşanılan görünüm ya da vitrin değişti (ana menü yeniden çizilir). */
  onChange: (() => void) | null = null;
  /** Anahtar panelinden günlük görevlere. */
  onQuests: (() => void) | null = null;
  /** Kaplumbağa yetmedi: kaplumbağa mağazası (iletiyle). */
  onTurtles: ((note: string) => void) | null = null;
  /** Misafir almak ya da yenilemek istedi: giriş penceresi. */
  onLogin: (() => void) | null = null;
  private readonly el: HTMLElement;
  private day = 0;
  /** Günün kaçıncı dörtlüsü (yenilenince 1). */
  private roll = 0;
  private offers: ShopOffer[] = [];
  /** İçine girilen bölme (−1: vitrin). */
  private at = -1;
  private timer = 0;
  /** Kapılar iniyor ya da yenileme sürüyor: bu sırada bölmeye girilmez. */
  private busy = false;
  /** Açılış doğrudan bir bölmeye: kapılar kalkmaz (open). */
  private quiet = false;
  /** Kapı dönüşünün sırası: pencere kapanınca ya da gün dönünce eski dönüş vitrini değiştirmez. */
  private cycleTurn = 0;
  /** Sırada bekleyen ya da çalan kapı sesleri (pencere kapanınca susar). */
  private doorSounds: AudioBufferSourceNode[] = [];
  /** Yenile düğmesi onay bekliyor (ikinci dokunuş). */
  private armed = 0;
  /** Görünüm alınıyor (sunucunun yanıtı bekleniyor). */
  private buying = false;
  /** Bölmenin içindeyken dörtlü başka cihazda yenilendi: vitrine dönünce değişir. */
  private stale = false;
  /** Görünümlerin son bilinen sürümü (skins.ts): değişince "Sende" işaretleri yenilenir. */
  private skinRev = -1;
  /** Satın almanın iletisi (bölmenin künyesinde; hangi bölme için). */
  private actNote: { at: number; text: string } | null = null;
  private noteTimer = 0;
  private kp: KeyPanel | null = null;

  // Canlı vitrin (ilk bölmeye girilince kurulur, pencere kapanınca bırakılır)
  private renderer: THREE.WebGLRenderer | null = null;
  private bay: HangarBay | null = null;
  private raf = 0;
  private last = 0;
  private lastRaf = 0;
  /** Sahne kurma sırası: pencere kapanınca ya da başka bölmeye geçince eskisi bırakılır. */
  private turn = 0;
  private size = '';
  /** Üst üste geciken kareler (adapt). */
  private slow = 0;
  private readonly t0 = performance.now();
  private readonly table = new Turntable({ tilt: [-0.34, 0.5], zoom: [0.8, 2.6] });
  private light = true;
  private lightNow = 1;
  /** Alınan görünümün açılışı. */
  private readonly reveal: RevealBox;

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'shop';
    this.el.className = 'sh-win hidden';
    (document.getElementById('mainmenu') ?? document.body).after(this.el);
    this.table.onGrab = () => this.el.querySelector('.sh-hint')?.classList.add('gone');
    this.reveal = new RevealBox(this.el);
    this.reveal.onEquip = () => this.changed();
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.back();
      e.stopPropagation();
    });
  }

  /** focus: özelleştirmeden gelinen görünüm; bugünkü dörtlüdeyse doğrudan bölmesi açılır (günün kapı gösterisi sonraki açılışa kalır). */
  open(focus?: { spec: string; skin: string }): void {
    if (!SHOP_ON) return;
    this.isOpen = true;
    this.el.classList.remove('hidden');
    const at = focus ? todayOffers().findIndex((o) => o.spec === focus.spec && o.skin === focus.skin) : -1;
    this.quiet = at >= 0;
    this.restart();
    this.quiet = false;
    if (at >= 0) this.enter(at);
    clearInterval(this.timer);
    this.timer = window.setInterval(() => this.tick(), 250);
    // Arkadaki yazı alanı (komutan adı) odakta kalırsa Esc oraya gider
    this.el.querySelector<HTMLElement>('.sh-card')?.focus({ preventScroll: true });
  }

  /** Geri (Esc, Android geri tuşu): anahtar panelinden, açılıştan bölmeye, bölmeden vitrine, vitrinden ana menüye. */
  back(): void {
    if (this.kp) this.closeKeys();
    else if (this.reveal.isOpen) this.reveal.back();
    else if (this.at >= 0) this.enter(-1);
    else this.close();
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.at = -1;
    this.el.classList.add('hidden');
    this.el.innerHTML = '';
    clearInterval(this.timer);
    clearTimeout(this.noteTimer);
    this.busy = false;
    this.cycleTurn++;
    this.disarm();
    this.hushDoors();
    this.dropKeys();
    this.reveal.drop();
    this.dropStage();
  }

  /** Hesap değişti (game.ts watchAccount): anahtar sayısı, yenileme hakkı. Alım ya da kapı dönüşü sürerken vitrine dokunulmaz. */
  accountChanged(): void {
    if (!this.isOpen) return;
    this.paintKeys();
    this.paintPanel();
    if (this.buying || this.busy) return;
    const roll = rollOf(this.day);
    if (roll !== this.roll) {
      // Başka cihazda yenilendi (ya da başka hesaba geçildi): vitrindeyse kapılar iner, bölmedeyse dönünce
      if (this.at < 0 && !this.reveal.isOpen) this.cycle(Promise.resolve(true));
      else this.stale = true;
      return;
    }
    this.paintRoll();
    this.paintAct();
  }

  /** Pencere açıldı ya da gün döndü: vitrin baştan. */
  private restart(): void {
    this.day = today();
    this.roll = rollOf(this.day);
    this.offers = dailyOffers(this.day, this.roll);
    this.at = -1;
    this.busy = false;
    this.stale = false;
    this.cycleTurn++;
    this.actNote = null;
    this.skinRev = skinVersion();
    this.disarm();
    this.dropKeys();
    this.stop();
    this.render();
  }

  private tick(): void {
    if (today() !== this.day) {
      // Açılış ya da alım sürerken gün dönerse vitrin sonra yenilenir
      if (!this.reveal.isOpen && !this.buying) this.restart();
      return;
    }
    const b = this.el.querySelector('.sh-clock b');
    const left = clock(shopDayEnd(this.day) - serverNow());
    if (b && b.textContent !== left) b.textContent = left;
    // Hesabın görünümleri geldi ya da değişti (giriş, başka cihazda alım): "Sende" işaretleri
    const v = skinVersion();
    if (v !== this.skinRev && !this.buying) {
      this.skinRev = v;
      this.paintOwned();
    }
  }

  // ---------------------------------------------------------------- arayüz

  private render(): void {
    this.el.innerHTML = `<div class="sh-card" role="dialog" aria-modal="true" aria-label="${L('Günlük mağaza', 'Daily shop')}" tabindex="-1">
      <header class="sh-beam">
        <button class="sh-back" data-sh="back" title="${L('Mağazaya dön (Esc)', 'Back to the shop (Esc)')}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5.5L8 12l6.5 6.5"/></svg></button>
        <div class="sh-sign"><h2>${L('Günlük mağaza', 'Daily shop')}</h2></div>
        <button class="sh-keys" data-sh="keys" title="${L('Hangar anahtarların: nereden gelir', 'Your hangar keys: where to get them')}"><img src="${KEY_ICON}" alt="${L('Anahtar', 'Keys')}"><b>${keyCount()}</b><i aria-hidden="true">+</i></button>
        <div class="sh-gear"><button data-sh="roll"></button><button data-sh="doors" title="${L('Kapıları indir ve kaldır', 'Drop and raise the doors')}">${DOOR_ICON}<span>${L('Kapılar', 'Doors')}</span></button></div>
        <p class="sh-clock"><span>${L('Yeni görünümlere', 'New looks in')}</span> <b>${clock(shopDayEnd(this.day) - serverNow())}</b></p>
        <button class="close" data-sh="close" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button>
      </header>
      <div class="sh-floor">
        <div class="sh-hall">${this.hallHtml()}</div>
        <div class="sh-room hidden"></div>
        <p class="sh-note" role="status"></p>
      </div>
    </div>`;
    this.paintRoll();
    this.raise();
  }

  private hallHtml(): string {
    return this.offers.map((o, i) => this.bayHtml(o, i)).join('');
  }

  /** Kirişteki anahtar sayısı. */
  private paintKeys(): void {
    const b = this.el.querySelector('.sh-keys b');
    if (b) b.textContent = String(keyCount());
  }

  /** Anahtar sayısı değişti: kirişteki levha kısa bir an yanar (harcandı kırmızı, geldi yeşil). */
  private flashKeys(kind: 'spent' | 'got'): void {
    const k = this.el.querySelector<HTMLElement>('.sh-keys');
    if (!k) return;
    this.paintKeys();
    k.classList.remove('spent', 'got');
    void k.offsetWidth;
    k.classList.add(kind);
  }

  /** Vitrinin altında kısa ileti (yenileme ve vitrin değişimi; 5 sn). */
  private say(text: string, bad = false): void {
    const p = this.el.querySelector<HTMLElement>('.sh-note');
    if (!p) return;
    p.textContent = text;
    p.classList.toggle('bad', bad);
    p.classList.add('on');
    clearTimeout(this.noteTimer);
    this.noteTimer = window.setTimeout(() => p.classList.remove('on'), 5000);
  }

  // ---------------------------------------------------------------- yenileme ve kapılar

  private paintRoll(): void {
    const b = this.el.querySelector<HTMLButtonElement>('[data-sh="roll"]');
    if (!b) return;
    const used = this.roll > 0;
    b.disabled = used || this.busy;
    b.classList.toggle('arm', !!this.armed);
    b.title = used ? L('Günde bir kez yenilenir; hakkın yarının görünümleriyle birlikte gelir', 'Once a day; you get it back with tomorrow’s looks')
      : currentAccount() ? L('Dört görünümü değiştir (günde bir kez)', 'Swap all four looks (once a day)')
        : L('Yenilemek için giriş yap (günde bir kez)', 'Log in to refresh (once a day)');
    b.innerHTML = `${ROLL_ICON}<span>${this.armed ? L('Dördü de değişsin mi?', 'Swap all four?') : used ? L('Yenilendi', 'Refreshed') : L('Yenile', 'Refresh')}</span>`;
  }

  private disarm(): void {
    clearTimeout(this.armed);
    this.armed = 0;
  }

  /** Günün bedava yenilemesi: ilk dokunuş sorar, ikincisi kapıları indirir; sunucu onaylayınca öbür dörtlüyle kalkar. */
  private refresh(): void {
    if (this.busy || this.roll) return;
    if (!currentAccount()) {
      this.onLogin?.();
      return;
    }
    if (!this.armed) {
      this.armed = window.setTimeout(() => {
        this.disarm();
        this.paintRoll();
      }, 3500);
      this.paintRoll();
      return;
    }
    this.disarm();
    const day = this.day;
    // Kapılar hemen iner, sunucunun yanıtı onların arkasında beklenir; yenilenemezse aynı dörtlüyle kalkar
    const work = rollShop(day).then(() => rollOf(day) === 1, (e: unknown) => {
      this.say((e as Error).message, true);
      return false;
    });
    this.cycle(work);
  }

  /** Kapılar iner; arkalarında vitrin değişir (fresh: hesabın dörtlüsü yeniden okunur), yeniden kalkar. */
  private cycle(work: Promise<boolean> = Promise.resolve(false)): void {
    if (this.busy || this.at >= 0) return;
    this.busy = true;
    this.stale = false;
    this.paintRoll();
    const turn = ++this.cycleTurn;
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const down = calm ? [] : [...this.el.querySelectorAll<HTMLElement>('.sh-view')].map((v, i) => {
      const d = document.createElement('i');
      d.className = 'sh-door fall';
      d.style.setProperty('--wait', `${i * 0.07}s`);
      this.doorSound('doorDown', v, i * 0.07, i);
      v.append(d);
      return new Promise((ok) => d.addEventListener('animationend', ok, { once: true }));
    });
    void Promise.all([work, ...down])
      .then(([fresh]) => new Promise<boolean>((ok) => setTimeout(() => ok(fresh as boolean), calm ? 0 : 160)))
      .then((fresh) => {
        if (!this.isOpen || turn !== this.cycleTurn) return;
        this.busy = false;
        if (fresh) {
          this.roll = rollOf(this.day);
          this.offers = dailyOffers(this.day, this.roll);
          // Odanın içi eski dörtlünün: girilince baştan kurulur
          this.el.querySelector('.sh-room')!.innerHTML = '';
          this.onChange?.();
        }
        this.el.querySelector('.sh-hall')!.innerHTML = this.hallHtml();
        this.paintRoll();
        if (!calm) this.raise(true);
      });
  }

  /**
   * Kapının sesi, animasyonuyla aynı anda (wait sn sonra): ses çıkışının gecikmesi düşülür (telefonda 40–100 ms; geriye alınamayan
   * kısım sesin başından atlanır: başlangıçları sessizden açılan takırtı), bölmenin ekrandaki
   * yerine göre sağ-sol, kapı başına hafif perde farkı (dört kapı aynı tınlamasın).
   */
  private doorSound(id: 'doorUp' | 'doorDown', el: HTMLElement, wait: number, i: number): void {
    const ctx = sound.ctx as AudioContext | null;
    if (!ctx) return;
    const lag = ctx.outputLatency || ctx.baseLatency || 0;
    const r = el.getBoundingClientRect();
    const pan = Math.max(-1, Math.min(1, ((r.left + r.width / 2) / innerWidth) * 2 - 1)) * 0.5;
    const at = wait + 0.016 - lag;
    const src = sound.play(id, 'ui', { when: ctx.currentTime + Math.max(0, at), offset: Math.max(0, -at), pan, rate: [1, 0.97, 1.03, 0.985][i % 4] });
    if (!src) return;
    this.doorSounds.push(src);
    src.addEventListener('ended', () => {
      const k = this.doorSounds.indexOf(src);
      if (k >= 0) this.doorSounds.splice(k, 1);
    });
  }

  private hushDoors(): void {
    for (const s of this.doorSounds) {
      try {
        s.stop();
      } catch {
        // Henüz başlamamış ya da bitmiş
      }
    }
    this.doorSounds = [];
  }

  private plateCost(o: ShopOffer): string {
    return ownsSkin(o.spec, o.skin) ? `<strong class="own">${L('Sende', 'Owned')}</strong>` : `<strong class="sh-cost">${price(o.rarity)}</strong>`;
  }

  private bayHtml(o: ShopOffer, i: number): string {
    const spec = SPECS[o.spec];
    const skin = SKINS[o.skin];
    return `<button class="sh-bay" data-sh="enter" data-i="${i}" style="--tint:${tint(o.rarity)}">
      <span class="sh-view"><img src="${img(o)}" alt="" decoding="async" onerror="this.remove()"></span>
      <span class="sh-plate">
        <em>${esc(RARITY[o.rarity].name)}</em>
        <b>${esc(skin.name)}</b>
        <small>${esc(spec.abbr)}<span>${esc(originName(spec.origin))}</span></small>
        ${this.plateCost(o)}
      </span>
    </button>`;
  }

  /** Görünümler değişti: levhalardaki fiyat ya da "Sende", bölme sırasındaki işaretler, künyedeki düğme (kapılara dokunmadan). */
  private paintOwned(): void {
    this.offers.forEach((o, i) => {
      const s = this.el.querySelector(`.sh-bay[data-i="${i}"] .sh-plate strong`);
      if (s) s.outerHTML = this.plateCost(o);
      this.el.querySelector(`.sh-stall[data-i="${i}"]`)?.classList.toggle('own', ownsSkin(o.spec, o.skin));
    });
    this.paintAct();
  }

  /** Günün ilk açılışında kapılar kapalı başlar ve en yaygından en nadire doğru kalkar. */
  private raise(force = false): void {
    if (this.quiet) return;
    const key = `${this.day}:${this.roll}`;
    const seen = read(SEEN_KEY);
    write(SEEN_KEY, key);
    if ((seen === key && !force) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const bays = [...this.el.querySelectorAll<HTMLElement>('.sh-bay')];
    bays.forEach((b, i) => {
      const d = document.createElement('i');
      d.className = 'sh-door';
      // Künye yazısı da kapıyla birlikte belirir (style.css .shut)
      const wait = 0.35 + (bays.length - 1 - i) * 0.26;
      b.style.setProperty('--wait', `${wait}s`);
      this.doorSound('doorUp', b, wait, i);
      b.classList.add('shut');
      d.addEventListener('animationend', () => d.remove());
      b.querySelector('.sh-view')!.append(d);
    });
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    if (t === this.el) {
      this.close();
      return;
    }
    // Anahtar panelinin dışına dokunmak paneli kapatır
    if (t.classList.contains('sh-kp')) {
      this.closeKeys();
      return;
    }
    const b = t.closest<HTMLElement>('[data-sh]');
    if (!b) return;
    const o = this.offers[this.at];
    switch (b.dataset.sh) {
      case 'close':
        this.close();
        return;
      case 'back':
        this.back();
        return;
      case 'roll':
        this.refresh();
        return;
      case 'doors':
        this.cycle();
        return;
      case 'enter':
        if (!this.busy) this.enter(Number(b.dataset.i));
        return;
      case 'light':
        this.light = !this.light;
        b.setAttribute('aria-pressed', String(this.light));
        return;
      case 'buy':
        if (o) void this.buy(o);
        return;
      case 'login':
        this.onLogin?.();
        return;
      case 'equip':
        if (o) equipSkin(o.spec, o.skin);
        this.changed();
        return;
      case 'unequip':
        if (o) equipSkin(o.spec, null);
        this.changed();
        return;
      case 'keys':
        this.openKeys(Number(b.dataset.need) || 1);
        return;
      case 'kclose':
        this.closeKeys();
        return;
      case 'quests':
        this.onQuests?.();
        return;
      case 'kless':
      case 'kmore':
        if (this.kp && !this.kp.busy) {
          this.kp.n = Math.min(KEY_BUY_MAX, Math.max(1, this.kp.n + (b.dataset.sh === 'kmore' ? 1 : -1)));
          this.kp.note = '';
          this.unarmKeys();
          this.paintPanel();
        }
        return;
      case 'kbuy':
        void this.buyKeys();
        return;
    }
  }

  /** Görünümü anahtarla al (sunucu düşer): yılbaşı hangarında açılır. */
  private async buy(o: ShopOffer): Promise<void> {
    if (this.buying || ownsSkin(o.spec, o.skin)) return;
    if (!currentAccount()) {
      this.onLogin?.();
      return;
    }
    const need = KEY_COST[o.rarity];
    if (keyCount() < need) {
      this.openKeys(need - keyCount());
      return;
    }
    const at = this.at;
    this.buying = true;
    this.actNote = null;
    this.paintAct();
    try {
      await buyLook(this.day, o.spec, o.skin);
    } catch (e) {
      this.buying = false;
      if (!this.isOpen) return;
      const code = e instanceof ApiError ? e.code : '';
      if (code === 'offer_gone') {
        // Gün döndü ya da dörtlü başka cihazda yenilendi: vitrin baştan, ileti altında
        this.restart();
        this.say((e as Error).message, true);
        return;
      }
      if (code === 'not_enough_keys') {
        this.paintKeys();
        this.paintAct();
        this.openKeys(Math.max(1, need - keyCount()));
        return;
      }
      this.actNote = { at, text: (e as Error).message };
      this.paintAct();
      return;
    }
    this.buying = false;
    this.skinRev = skinVersion();
    if (!this.isOpen) return;
    this.flashKeys('spent');
    this.changed();
    if (!this.renderer || this.at !== at) return;
    this.stop();
    void this.reveal.play(this.renderer, { spec: SPECS[o.spec], skin: SKINS[o.skin], rarity: o.rarity }, () => this.resume());
  }

  /** Açılış bitti: tuval bölmeye döner. */
  private resume(): void {
    const box = this.el.querySelector<HTMLElement>('.sh-stage');
    const o = this.offers[this.at];
    if (!this.isOpen || !box || !o || !this.renderer) return;
    this.size = '';
    if (box.classList.contains('ready')) {
      box.append(this.renderer.domElement);
      this.start();
    } else this.stage(SPECS[o.spec], SKINS[o.skin], o);
    this.el.querySelector<HTMLElement>('.sh-card')?.focus({ preventScroll: true });
  }

  private changed(): void {
    this.paintOwned();
    this.onChange?.();
  }

  // ---------------------------------------------------------------- anahtar paneli

  /** Anahtar paneli: kaç anahtarın var, nereden gelir (görevler; ana sitede kaplumbağayla al). need: eksik anahtar (ilk sayı). */
  private openKeys(need = 1): void {
    if (!this.kp) {
      const box = document.createElement('div');
      box.className = 'sh-kp';
      this.el.querySelector('.sh-card')!.append(box);
    } else clearTimeout(this.kp.armed);
    this.kp = { n: Math.min(KEY_BUY_MAX, Math.max(1, need)), note: '', bad: false, busy: false, armed: 0, armAt: 0, drawn: '' };
    this.paintPanel();
    this.el.querySelector<HTMLElement>('.sh-kp-card')?.focus({ preventScroll: true });
  }

  /** Üstteki pencere kapanınca odak mağazaya döner: anahtar paneli açıksa ona, değilse karta. */
  focus(): void {
    if (!this.isOpen) return;
    (this.el.querySelector<HTMLElement>('.sh-kp-card') ?? this.el.querySelector<HTMLElement>('.sh-card'))?.focus({ preventScroll: true });
  }

  private closeKeys(): void {
    this.dropKeys();
    this.el.querySelector<HTMLElement>('.sh-card')?.focus({ preventScroll: true });
  }

  private dropKeys(): void {
    if (this.kp) clearTimeout(this.kp.armed);
    this.kp = null;
    this.el.querySelector('.sh-kp')?.remove();
  }

  private unarmKeys(): void {
    if (!this.kp) return;
    clearTimeout(this.kp.armed);
    this.kp.armed = 0;
  }

  private paintPanel(): void {
    const box = this.el.querySelector<HTMLElement>('.sh-kp');
    const p = this.kp;
    if (!box || !p) return;
    const html = this.panelHtml(p);
    if (html === p.drawn) return;
    p.drawn = html;
    // Odak paneldeyse yeniden çizilince aynı düğmede kalsın (klavyeyle + ve −). Üstte başka pencere varken (görevler, kaplumbağa)
    // hesap yenilenip panel yeniden çizilirse odak alınmaz: Esc o pencereyi kapatmalı.
    const had = box.contains(document.activeElement);
    const focus = had ? (document.activeElement as HTMLElement).dataset?.sh : undefined;
    box.innerHTML = html;
    if (!had) return;
    const again = focus ? box.querySelector<HTMLElement>(`[data-sh="${focus}"]`) : null;
    (again ?? box.querySelector<HTMLElement>('.sh-kp-card'))?.focus({ preventScroll: true });
  }

  private panelHtml(p: KeyPanel): string {
    const acc = currentAccount();
    const keys = keyCount(acc);
    const costs = RARITIES.map((r) => `<span style="--tint:${tint(r)}"><em>${esc(RARITY[r].name)}</em><b>${KEY_COST[r]}</b><img src="${KEY_ICON}" alt=""></span>`).join('');
    let rows: string;
    if (!acc) {
      rows = `<div class="sh-kp-row"><div><b>${L('Anahtarlar hesabında durur', 'Keys are kept on your account')}</b><small>${L('Görevlerden anahtar kazanmak ve görünüm almak için giriş yap.', 'Log in to earn keys from quests and buy looks.')}</small></div>
        <button class="primary" data-sh="login">${L('Giriş yap', 'Log in')}</button></div>`;
    } else {
      rows = `<div class="sh-kp-row"><div><b>${L('Günlük görevler', 'Daily quests')}</b><small>${L('Biten her görev 1 anahtar verir. Görevler her gün yenilenir.', 'Each quest you finish gives 1 key. There are new quests every day.')}</small></div>
        <button data-sh="quests">${L('Görevlere git', 'Go to quests')}</button></div>`;
      // Erken erişim: her hesaba 30 anahtar (migration 0018 erken_keys); burada alınan ana oyuna geçmez
      if (EARLY) {
        rows += `<div class="sh-kp-row"><div><b>${L('Erken erişim', 'Early access')}</b><small>${L('Denemen için hesabına 30 anahtar konuldu. Burada aldıkların ve kazandıkların ana oyuna geçmez.', 'Your account got 30 keys to try the shop with. What you buy and earn here does not carry over to the main game.')}</small></div></div>`;
      } else if (TURTLES_ON) {
        const bal = turtleBalance(acc);
        const cost = p.n * KEY_TURTLES;
        rows += `<div class="sh-kp-row"><div><b>${L('Kaplumbağayla al', 'Buy with turtles')}</b><small>${L(`1 anahtar ${fmtTurtles(KEY_TURTLES)} kaplumbağa. Sende ${fmtTurtles(bal)} var.`, `1 key costs ${fmtTurtles(KEY_TURTLES)} turtles. You have ${fmtTurtles(bal)}.`)}</small></div>
          <div class="sh-kp-buy"><span class="sh-kp-n"><button data-sh="kless" aria-label="${L('Bir anahtar az', 'One key fewer')}" ${p.n <= 1 || p.busy ? 'disabled' : ''}>−</button><b aria-live="polite">${p.n}</b><button data-sh="kmore" aria-label="${L('Bir anahtar fazla', 'One key more')}" ${p.n >= KEY_BUY_MAX || p.busy ? 'disabled' : ''}>+</button></span>
          <button class="primary${p.armed ? ' arm' : ''}" data-sh="kbuy" ${p.busy ? 'disabled' : ''}><span>${p.busy ? L('Alınıyor…', 'Buying…') : p.armed ? L('Onayla', 'Confirm') : L('Al', 'Buy')}</span>${turtlePrice(cost, 16)}</button></div></div>`;
      }
    }
    return `<div class="sh-kp-card" role="dialog" aria-modal="true" aria-label="${L('Hangar anahtarı', 'Hangar key')}" tabindex="-1">
      <button class="close" data-sh="kclose" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button>
      <div class="sh-kp-head"><img src="${KEY_IMG}" alt=""><div><h3>${L('Hangar anahtarı', 'Hangar key')}</h3>
        <p>${acc ? `${L(`Sende <b>${keys}</b> anahtar var.`, `You have <b>${keys}</b> ${keys === 1 ? 'key' : 'keys'}.`)} ` : ''}${L('Mağazadaki görünümler anahtarla alınır; anahtarın süresi dolmaz.', 'Looks in the shop are bought with keys, and keys never expire.')}</p></div></div>
      <div class="sh-kp-cost" role="list" aria-label="${L('Görünümlerin fiyatı', 'Prices of looks')}">${costs}</div>
      ${rows}
      ${p.note ? `<p class="sh-kp-note${p.bad ? ' bad' : ''}" role="status">${esc(p.note)}</p>` : ''}
    </div>`;
  }

  /** Kaplumbağayla anahtar al: ilk dokunuş "Onayla" yapar, ikincisi harcar (4 sn). Kaplumbağa yetmezse kaplumbağa mağazası. */
  private async buyKeys(): Promise<void> {
    const p = this.kp;
    if (!p || p.busy || !TURTLES_ON) return;
    const n = p.n;
    const cost = n * KEY_TURTLES;
    const bal = turtleBalance();
    if (bal < cost) {
      this.unarmKeys();
      this.onTurtles?.(L(`${n} anahtar için ${fmtTurtles(cost)} kaplumbağa gerekiyor; sende ${fmtTurtles(bal)} var.`, `${n} ${n === 1 ? 'key needs' : 'keys need'} ${fmtTurtles(cost)} turtles; you have ${fmtTurtles(bal)}.`));
      return;
    }
    // İlk dokunuş onay ister; hemen ardından gelen ikinci dokunuş (çift tık) sayılmaz
    const now = performance.now();
    if (!p.armed || now - p.armAt < 400) {
      if (!p.armed) {
        p.armAt = now;
        p.armed = window.setTimeout(() => {
          p.armed = 0;
          this.paintPanel();
        }, 4000);
        p.note = '';
        this.paintPanel();
      }
      return;
    }
    this.unarmKeys();
    p.busy = true;
    p.note = '';
    this.paintPanel();
    try {
      await spendTurtles('key', n);
      p.note = L(`${n} anahtar eklendi.`, `${n} ${n === 1 ? 'key' : 'keys'} added.`);
      p.bad = false;
      if (this.isOpen) this.flashKeys('got');
    } catch (e) {
      if (e instanceof ApiError && e.code === 'not_enough_turtles') this.onTurtles?.(e.message);
      else {
        p.note = (e as Error).message;
        p.bad = true;
      }
    } finally {
      p.busy = false;
      if (this.kp === p) this.paintPanel();
      this.paintAct();
    }
  }

  // ---------------------------------------------------------------- bölmenin içi

  private enter(i: number): void {
    const was = this.at;
    this.at = i;
    const room = this.el.querySelector<HTMLElement>('.sh-room')!;
    this.el.querySelector('.sh-card')!.classList.toggle('in', i >= 0);
    this.el.querySelector('.sh-hall')!.classList.toggle('hidden', i >= 0);
    room.classList.toggle('hidden', i < 0);
    if (i < 0) {
      this.stop();
      this.el.querySelector<HTMLElement>(`.sh-bay[data-i="${was}"]`)?.focus({ preventScroll: true });
      // İçerideyken dörtlü başka cihazda yenilendi: şimdi değişir
      if (this.stale) this.cycle(Promise.resolve(true));
      return;
    }
    const o = this.offers[i];
    if (this.actNote?.at !== i) this.actNote = null;
    if (!room.firstElementChild) {
      room.innerHTML = `<div class="sh-stage"><div class="sh-wait" aria-hidden="true"><img alt=""><img alt=""></div></div>
        <nav class="sh-stalls" aria-label="${L('Bugünün görünümleri', 'Today’s looks')}">${this.offers.map((x, k) =>
          `<button class="sh-stall${ownsSkin(x.spec, x.skin) ? ' own' : ''}" data-sh="enter" data-i="${k}" style="--tint:${tint(x.rarity)}" title="${esc(`${SPECS[x.spec].abbr}, ${SKINS[x.skin].name}`)}"><img src="${img(x)}" alt="" onerror="this.remove()"></button>`).join('')}</nav>
        <div class="sh-tools"><button class="sh-light" data-sh="light" aria-pressed="${this.light}"><i aria-hidden="true"></i><span>${L('Hangar ışığı', 'Hangar lights')}</span></button><span class="sh-hint"></span></div>
        <aside class="sh-info"></aside>`;
      const box = room.querySelector<HTMLElement>('.sh-stage')!;
      this.table.bind(box);
      new ResizeObserver(() => this.place()).observe(box);
    }
    for (const b of room.querySelectorAll<HTMLElement>('.sh-stall')) b.classList.toggle('active', Number(b.dataset.i) === i);
    room.style.setProperty('--tint', tint(o.rarity));
    const spec = SPECS[o.spec];
    const skin = SKINS[o.skin];
    const info = room.querySelector<HTMLElement>('.sh-info')!;
    info.innerHTML = `<div class="sh-text">
        <em>${esc(RARITY[o.rarity].name)}</em>
        <h3>${esc(skin.name)}</h3>
        <p class="sh-var">${esc(skin.variant)}</p>
        <p class="sh-desc">${esc(skin.desc)}</p>
        <dl><dt>${L('Uçak', 'Aircraft')}</dt><dd>${esc(spec.name)}</dd><dt>${L('Ülkesi', 'Nation')}</dt><dd>${esc(originName(spec.origin))}</dd><dt>${L('Görevi', 'Role')}</dt><dd>${esc(ROLE_NAMES[spec.role])}, ${spec.year}</dd></dl>
      </div>
      <div class="sh-act">${this.actHtml(o)}</div>`;
    this.stage(spec, skin, o);
    this.el.querySelector<HTMLElement>('.sh-card')?.focus({ preventScroll: true });
  }

  /** Künyedeki düğme yeniden (anahtar sayısı, sahiplik, alım değişti); aynıysa dokunulmaz (tam o anda basılan düğme kaçmasın). */
  private paintAct(): void {
    const o = this.offers[this.at];
    const act = this.el.querySelector<HTMLElement>('.sh-act');
    if (!o || !act) return;
    const html = this.actHtml(o);
    if (act.dataset.drawn !== html) {
      act.dataset.drawn = html;
      act.innerHTML = html;
    }
  }

  private actHtml(o: ShopOffer): string {
    const note = this.actNote?.at === this.at ? `<p class="bad">${esc(this.actNote.text)}</p>` : '';
    if (!ownsSkin(o.spec, o.skin)) {
      if (!currentAccount()) {
        return `<button class="primary" data-sh="login"><span>${L('Giriş yap', 'Log in')}</span><i>${price(o.rarity)}</i></button>
          <p>${L('Görünümler hesabına yazılır: almak için giriş yap. Anahtarları günlük görevler verir.', 'Looks are kept on your account, so log in to buy one. Daily quests give you the keys.')}</p>`;
      }
      if (this.buying) return `<button class="primary" disabled><span>${L('Alınıyor…', 'Buying…')}</span><i>${price(o.rarity)}</i></button><p>${L('Hangar hazırlanıyor.', 'Getting the hangar ready.')}</p>`;
      const short = KEY_COST[o.rarity] - keyCount();
      if (short > 0) {
        return `<button class="primary short" data-sh="keys" data-need="${short}"><span>${L(`${short} anahtar eksik`, `${short} more ${short === 1 ? 'key' : 'keys'} needed`)}<small>${L('Anahtar edin', 'Get keys')}</small></span><i>${price(o.rarity)}</i></button>
          ${note || `<p>${howKeys()}</p>`}`;
      }
      return `<button class="primary" data-sh="buy"><span>${L('Satın al', 'Buy')}</span><i>${price(o.rarity)}</i></button>
        ${note || `<p>${L('Yalnız görünüm: uçağın gücünü değiştirmez. Bir kez alınır, hep sende kalır.', 'A look only: it does not change how the aircraft performs. Buy it once and keep it.')}</p>`}`;
    }
    if (equippedSkin(SPECS[o.spec])?.id !== o.skin) return `<button class="primary" data-sh="equip"><span>${L('Kuşan', 'Equip')}</span></button><p>${L('Görünüm sende. Kuşanınca oyunda bu uçakların hepsinde görünür.', 'You own this look. Equip it and every one of these aircraft you fly will wear it.')}</p>`;
    return `<div class="sh-worn"><span>${L('Kuşanıldı', 'Equipped')}</span><button data-sh="unequip">${L('Çıkar', 'Remove')}</button></div><p>${L('Oyunda bu uçakların hepsinde görünür.', 'Every one of these aircraft you fly wears it.')}</p>`;
  }

  // ---------------------------------------------------------------- canlı 3B

  /** Uçağı sahneye koy. Blender dokusu inene dek bölmenin hazır resmi aynı kadrajda durur; ilk kare çizilince canlısı yerine geçer. */
  private stage(spec: AircraftSpec, skin: SkinDef, o: ShopOffer): void {
    const box = this.el.querySelector<HTMLElement>('.sh-stage')!;
    for (const e of box.querySelectorAll<HTMLImageElement>('.sh-wait img')) e.src = img(o);
    box.classList.remove('ready');
    const hint = this.el.querySelector<HTMLElement>('.sh-hint')!;
    if (!hint.classList.contains('gone')) hint.textContent = L('Uçak hazırlanıyor…', 'Getting the aircraft ready…');
    if (!this.renderer) {
      const fine = settings.graphics.quality !== 'low';
      try {
        this.renderer = quietShaders(new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }));
      } catch {
        // İkinci 3B sahne açılamadı (bellek): hazır resim kalır, satın alma çalışır
        hint.textContent = '';
        return;
      }
      // Vitrin yakından bakılır: düz ekranda da 1,5 kat çizilir (armaların kenarı tırtıklı kalmasın); ağır gelirse adapt düşürür
      this.renderer.setPixelRatio(fine ? Math.min(Math.max(window.devicePixelRatio, 1.5), 2) : Math.min(window.devicePixelRatio, 1.5));
      this.size = '';
      this.slow = 0;
      this.renderer.shadowMap.enabled = fine;
      this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      this.bay = new HangarBay({ shadows: fine, shadowSize: 2048 });
    }
    box.append(this.renderer.domElement);
    this.stop();
    const turn = ++this.turn;
    const put = async () => {
      if (turn !== this.turn || !this.bay || !this.renderer) return;
      this.bay.show(spec, skin, BAY_TINT[o.rarity]);
      this.table.reset(BAY_YAW);
      this.lightNow = this.light ? 1 : 0;
      this.bay.setLight(this.lightNow);
      // Gölgelendiriciler arka planda derlensin: ilk kare pencereyi dondurmasın
      await this.bay.compile(this.renderer);
      if (turn === this.turn) this.start();
    };
    // Önce pencere çizilsin (model kurmak telefonda birkaç yüz milisaniye), sonra sahne
    const ready = requestSkin(spec.model) ? Promise.resolve() : ensureSkin(spec.model);
    void ready.then(() => requestAnimationFrame(() => setTimeout(() => void put(), 0)));
  }

  private start(): void {
    cancelAnimationFrame(this.raf);
    this.last = this.lastRaf = performance.now();
    this.raf = requestAnimationFrame(this.animate);
  }

  private stop(): void {
    cancelAnimationFrame(this.raf);
    this.raf = 0;
    this.turn++;
    this.table.release();
  }

  private dropStage(): void {
    this.stop();
    if (!this.renderer) return;
    this.renderer.domElement.remove();
    this.renderer.dispose();
    // Ana sahnenin yanında ikinci bağlam telefonda bellek tutar: pencereyle birlikte bırakılır
    this.renderer.forceContextLoss();
    this.renderer = null;
    this.bay = null;
  }

  private animate = (now: number): void => {
    if (!this.isOpen || this.at < 0 || !this.renderer || !this.bay) return;
    this.raf = requestAnimationFrame(this.animate);
    this.adapt(now - this.lastRaf);
    this.lastRaf = now;
    // Dokunulmuyorsa yalnız ampuller kıpırdar: 30 kare yeter (telefon ısınmasın)
    const still = !this.table.moving && this.lightNow === (this.light ? 1 : 0);
    if (now - this.last < Math.max(frameGap(), still ? 30 : 0)) return;
    const dt = Math.min((now - this.last) / 1000, 0.05);
    this.last = now;
    this.table.step(dt);
    const to = this.light ? 1 : 0;
    if (this.lightNow !== to) {
      this.lightNow += (to - this.lightNow) * (1 - Math.exp(-dt * 9));
      if (Math.abs(to - this.lightNow) < 0.01) this.lightNow = to;
      this.bay.setLight(this.lightNow);
    }
    const f = this.fit();
    // Tuvalin ekrandaki boyunu CSS verir; çizim alanı kutuyla birlikte değişir
    if (this.size !== `${f.w}x${f.h}`) {
      this.size = `${f.w}x${f.h}`;
      this.renderer.setSize(f.w, f.h, false);
    }
    this.bay.frame(f.w, f.h, f.fit, f.dx, f.dy, this.table.zoomNow, this.table.tilt);
    this.bay.render(this.renderer, this.table.yaw, (now - this.t0) / 1000, f.h);
    const box = this.el.querySelector('.sh-stage')!;
    if (box.classList.contains('ready')) return;
    // İlk kare çizildi: bekleme resminin yerine geçer
    box.classList.add('ready');
    this.el.querySelector('.sh-hint')!.textContent = L('Sürükleyerek çevir', 'Drag to turn');
    const o = this.offers[this.at];
    if (!ownsSkin(o.spec, o.skin) && keyCount() >= KEY_COST[o.rarity]) this.reveal.preload();
  };

  /** Kareler sürekli gecikiyorsa (28 kare/sn altı) çözünürlük bir basamak düşer (2 → 1,5 → 1). Yeni uçak kurulurken tek tük takılma sayılmaz. */
  private adapt(ms: number): void {
    this.slow = ms > 36 ? this.slow + 1 : Math.max(0, this.slow - 1);
    if (this.slow < 30) return;
    this.slow = 0;
    const r = this.renderer!.getPixelRatio();
    if (r > 1) this.renderer!.setPixelRatio(r > 1.5 ? 1.5 : 1);
  }

  /** Kadraj: tabla, soldaki bölme sırası ile sağdaki künye arasındaki boşluğun ortasında. */
  private fit(): { w: number; h: number; fit: number; dx: number; dy: number } {
    const q = (c: string) => this.el.querySelector<HTMLElement>(c)!;
    const { clientWidth: w, clientHeight: h } = q('.sh-stage');
    const left = q('.sh-stalls');
    const a = left.offsetLeft + left.offsetWidth;
    const b = q('.sh-info').offsetLeft;
    return { w, h, fit: Math.min((b - a) * 0.94, h * 1.34), dx: (a + b) / 2 - w / 2, dy: h * 0.015 };
  }

  /** Bekleme resmi canlı sahnenin kadrajında: tablalar üst üste gelir. */
  private place(): void {
    const e = this.el.querySelector<HTMLElement>('.sh-wait');
    if (!e || this.at < 0) return;
    const f = this.fit();
    const tall = f.fit * BAY_SHOT.aspect;
    e.style.width = `${f.fit}px`;
    e.style.height = `${tall}px`;
    e.style.transform = `translate(${f.w / 2 + f.dx - f.fit / 2}px, ${f.h / 2 + f.dy - f.fit * BAY_SHOT.down - tall / 2}px)`;
  }
}
