// Tanıtım penceresi ("reklam", 2026-11-27 kullanıcı kararı): oyunun kendi tanıtımları, sırayla: yılbaşı habercisi (radarda kanatsız
// temas), destekçi paketi, soğuk hava dalgası (hava haritası), Basic sandbox modu (harekât emri), geri bildirim
// (katkı puanı ve rütbe), yeni harita Kanyonlar (2026-12-03'ten beri herkese açık), yine sandbox (başlangıç dönemi), ansiklopedi (görselde rastgele bir uçak, düğme ana sayfayı açar). Dışarıdan reklam ağı
// yok, veri toplanmaz. Ekranı kaplayan pencere, arka plan buğulu; en çok 10 sn açık kalır, sonra kendiliğinden
// kapanır. Ücretsiz oyuncu 5. saniyeden sonra kapatabilir, destekçi hemen.
// Ne zaman: maça girişte (harekât başlatılınca ya da kaydı açılınca), maçtan ana menüye çıkışta ve oyunda gerçek oynama süresiyle
// 30 dakikada bir (2. seviye destekçide 45). 3. seviye destekçide ve erken erişim sunucusunda hiç yok. İlk 1 saatlik oyunda (yeni oyuncu) yok. Google Play
// uygulamasında yalnız satın almaya yönlendirmeyenler (Play kuralı: uygulamada başka ödeme yoluna yönlendirilmez). Sandbox'ın iki
// tanıtımı orada da çıkar ama yalnız kimde açık olduğunu ve nereden oynandığını söyler (sandboxEnd). Öğreticide, senaryolarda ve
// kayıt kipinde yok.
// Süre kalıcı (`warsim.reklam`): oyunu kapatıp açınca sayaç kaldığı yerden sürer. Sayaç yalnız oyun akarken (harekâtta, hız > 0)
// ilerler; duraklatma, pencere ve reklamın kendisi saymaz.
// Pencere açıkken simülasyon durur (game.ts tick), ama hiçbir şey kapanmaz ya da sıfırlanmaz: planlayıcı, açık pencereler, seçim
// ve seçilen oyun hızı olduğu gibi kalır; reklam yalnız üstte bir katmandır. Tuşlar, dokunuşlar ve geri tuşu reklamda kalır.

import { accountTier, currentAccount } from '../persist';
import { IN_PLAY_APP } from '../platform';
import { badgeSvg, rankSvg } from './badges';
import { ENCYCLOPEDIA, encUrl } from '../ansiklopedi/liste';
import { SPECS } from '../sim/aircraft/specs';
import { MAX_ENEMIES } from '../sim/campaign';
import { START_MONEY } from '../sim/economy';
import { START_ERAS, eraName } from '../sim/eras';
import { EN, L } from '../i18n';
import { EARLY } from '../edition';
import { SANDBOX_TIER, sandboxAccess } from '../net/shared';
import { SB_MONEY_MAX } from './sandboxMatch';
import { eraTile } from './sandboxScene';
import { SUPPORT_ON } from './support';

/**
 * Reklam türleri (sıra döngüsü). buy: satın almaya yönlendirir (Play uygulamasında gösterilmez).
 * 2026-12-11 (kullanıcı kararı): Japon uçakları ve beş hangar tanıtımları kalktı, yerine yılbaşı habercisi (radar)
 * ve soğuk hava dalgası (cold) geldi; ikisi arka arkaya gelmesin diye araya destekçi paketi girer.
 * 2026-12-15 (kullanıcı kararı): Basic sandbox modunun iki tanıtımı (order, era) eklendi, aralarında başka iki tanıtım var.
 */
const KINDS = [
  { id: 'radar', buy: false },
  { id: 'support', buy: true },
  { id: 'cold', buy: false },
  { id: 'order', buy: false },
  { id: 'feedback', buy: false },
  { id: 'canyon', buy: false },
  { id: 'era', buy: false },
  { id: 'encyclopedia', buy: false },
] as const;
type Kind = (typeof KINDS)[number]['id'];

/** Oyunun reklama verdikleri. */
export interface AdHooks {
  /** Destekçi paketi; level verilirse o seviye seçili açılır. */
  support(level?: number): void;
  feedback(): void;
}

const KEY = 'warsim.reklam';
/** Yeni oyuncu: ilk bu kadar oynama süresinde (sn) reklam yok. */
const GRACE = 3600;
/** Pencerenin en uzun açık kalma süresi ve ücretsiz oyuncunun kapatabilmesi için beklemesi (sn). */
const SHOW = 10;
const MIN = 5;
/** Maça girişte bekleyen reklam bu kadar sn içinde gösterilemezse (öğretici, yükleme) bırakılır. */
const ENTER_WAIT = 30;
/** Hareketli tanıtım, resimleri ve yazı tipleri inince başlar; en geç bu kadar ms sonra. */
const ART_WAIT = 2500;

interface State {
  /** Toplam oynama (sn, bu cihazda). */
  total: number;
  /** Son reklamdan beri oynama (sn). */
  since: number;
  /** Sıradaki reklam (KINDS sırası). */
  next: number;
}

function load(): State {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? '') as Partial<State>;
    return { total: Number(s.total) || 0, since: Number(s.since) || 0, next: Number(s.next) || 0 };
  } catch {
    return { total: 0, since: 0, next: 0 };
  }
}

/** Destekçi seviyesi (misafir 0). */
function tier(): number {
  return accountTier();
}

export class AdBox {
  private el: HTMLDivElement | null = null;
  private readonly state = load();
  private open = 0;
  private dirty = 0;
  private enterLeft = 0;
  private closeBtn: HTMLButtonElement | null = null;
  private bar: HTMLElement | null = null;
  private readonly hooks: AdHooks;
  private action: (() => void) | null = null;
  private readonly keyGuard = (e: KeyboardEvent) => {
    if (!this.el) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (e.code === 'Escape') this.tryClose();
  };

  constructor(hooks: AdHooks) {
    this.hooks = hooks;
  }

  get isOpen(): boolean {
    return !!this.el;
  }

  /**
   * Bu oyuncuya reklam gösterilir mi (seviye, yeni oyuncu). Erken erişim sunucusunda hiç yok (2026-12-11 kullanıcı kararı; oraya
   * yalnız 3. seviye girer, ona zaten gösterilmez, ama seviye okunamasa da çıkmasın).
   */
  private allowed(): boolean {
    return !EARLY && tier() < 3 && this.state.total >= GRACE;
  }

  private interval(): number {
    return tier() >= 2 ? 45 * 60 : 30 * 60;
  }

  private persist(): void {
    try {
      localStorage.setItem(KEY, JSON.stringify(this.state));
    } catch {
      /* gizli pencere: yalnız bu oturumda */
    }
    this.dirty = 0;
  }

  /** Maça girildi (harekât): yükleme bitince ve öğretici yoksa giriş reklamı. */
  enteredMatch(): void {
    this.enterLeft = this.allowed() ? ENTER_WAIT : 0;
  }

  /** Maçtan ana menüye çıkıldı (harekât): çıkış reklamı hemen. */
  leftMatch(): void {
    this.enterLeft = 0;
    if (this.allowed() && !this.el) this.show();
  }

  /**
   * Her karede. playing: harekâtta oyun akıyor (hız > 0, pencere değil oyun); canShow: şimdi gösterilebilir (yükleme ekranı yok,
   * öğretici ve oyun sonu ekranı kapalı). real: gerçek kare süresi.
   */
  update(real: number, playing: boolean, canShow: boolean): void {
    if (this.el) {
      this.open += real;
      const left = SHOW - this.open;
      if (this.bar) this.bar.style.transform = `scaleX(${Math.max(0, left / SHOW)})`;
      if (this.closeBtn && this.closeBtn.disabled) {
        const wait = Math.ceil(MIN - this.open);
        if (wait <= 0) {
          this.closeBtn.disabled = false;
          this.closeBtn.textContent = L('Kapat', 'Close');
        } else this.closeBtn.textContent = L(`Kapat (${wait})`, `Close (${wait})`);
      }
      if (left <= 0) this.close();
      return;
    }
    if (playing) {
      this.state.total += real;
      this.state.since += real;
      this.dirty += real;
      if (this.dirty > 15) this.persist();
    }
    if (this.enterLeft > 0) {
      this.enterLeft -= real;
      if (canShow) {
        this.enterLeft = 0;
        this.show();
      }
      return;
    }
    if (canShow && playing && this.allowed() && this.state.since >= this.interval()) this.show();
  }

  /** Kapat düğmesi, Esc ve geri tuşu: ücretsiz oyuncuda ilk 5 sn kapanmaz. */
  tryClose(): void {
    if (this.el && (tier() >= 1 || this.open >= MIN)) this.close();
  }

  private show(): void {
    // Sıradaki tür (Play uygulamasında satın almaya yönlendirenler atlanır)
    let i = this.state.next % KINDS.length;
    for (let n = 0; n < KINDS.length && IN_PLAY_APP && KINDS[i].buy; n++) i = (i + 1) % KINDS.length;
    this.state.next = i + 1;
    const kind: Kind = KINDS[i].id;
    const ad = this.content(kind);
    this.action = ad.run;
    this.state.since = 0;
    this.persist();
    this.open = 0;
    const instant = tier() >= 1;
    const el = document.createElement('div');
    el.className = 'ad-wrap ad-wait';
    el.innerHTML = `<div class="ad-card" role="dialog" aria-modal="true">
      ${ad.html}
      <div class="ad-foot">
        <button class="ad-close" data-act="close" ${instant ? '' : 'disabled'}>${instant ? L('Kapat', 'Close') : L(`Kapat (${MIN})`, `Close (${MIN})`)}</button>
        <button class="primary" data-act="go">${ad.label}</button>
      </div>
      <div class="ad-bar"><i></i></div>
    </div>`;
    // Dokunuş ve tekerlek oyuna geçmesin (kamera kaymasın, arkadaki pencereye tıklanmasın)
    for (const ev of ['pointerdown', 'pointermove', 'pointerup', 'touchstart', 'touchmove', 'wheel', 'contextmenu']) {
      el.addEventListener(ev, (e) => e.stopPropagation(), { passive: ev !== 'contextmenu' });
    }
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      const act = (e.target as HTMLElement).closest<HTMLElement>('[data-act]')?.dataset.act;
      if (act === 'close') this.tryClose();
      else if (act === 'go') {
        const run = this.action;
        this.close();
        run?.();
      }
    });
    document.body.appendChild(el);
    window.addEventListener('keydown', this.keyGuard, true);
    this.el = el;
    this.closeBtn = el.querySelector<HTMLButtonElement>('.ad-close');
    if (instant) this.closeBtn = null;
    this.bar = el.querySelector<HTMLElement>('.ad-bar i');
    // Görselin hareketi resimleri ve yazı tipleri inince başlar: yavaş bağlantıda yarım kalan geçiş, boş kalan yazı görünmesin
    const parts: Promise<unknown>[] = [...el.querySelectorAll<HTMLImageElement>('.ad-art img')].map((i) => i.decode());
    if (kind === 'order') for (const f of ['Special Elite', 'Kalam']) parts.push(document.fonts.load(`16px '${f}'`));
    void Promise.race([Promise.allSettled(parts), new Promise((r) => setTimeout(r, ART_WAIT))]).then(() => el.classList.remove('ad-wait'));
  }

  private close(): void {
    window.removeEventListener('keydown', this.keyGuard, true);
    this.el?.remove();
    this.el = null;
    this.closeBtn = null;
    this.bar = null;
  }

  private content(kind: Kind): { html: string; label: string; run: () => void } {
    const buy = L('Destekçi ol', 'Become a supporter');
    if (kind === 'support') return { html: this.support(), label: buy, run: () => this.hooks.support() };
    if (kind === 'radar') return { html: this.radar(), label: L('Takipteyim', 'I’m tracking it'), run: () => {} };
    if (kind === 'cold') return { html: this.cold(), label: L('Atkımı aldım', 'Got my scarf'), run: () => {} };
    if (kind === 'order' || kind === 'era') {
      const end = this.sandboxEnd();
      return { html: kind === 'order' ? this.order(end.note) : this.era(end.note), label: end.label, run: end.run };
    }
    if (kind === 'canyon') return { html: this.canyon(), label: L('Sonraki harekâtta dene', 'Try it in your next campaign'), run: () => {} };
    if (kind === 'feedback') return { html: this.feedback(), label: L('Geri bildirim yaz', 'Send feedback'), run: () => this.hooks.feedback() };
    // Ansiklopedi: görselde rastgele bir uçak, düğme ansiklopedinin ana sayfası
    const ids = Object.keys(ENCYCLOPEDIA).filter((k) => SPECS[k]);
    const id = ids[Math.floor(Math.random() * ids.length)];
    const url = encUrl(EN);
    return {
      html: this.encyclopedia(id),
      label: L('Ansiklopediyi aç', 'Open the encyclopedia'),
      run: () => window.open(url, '_blank', 'noopener'),
    };
  }

  /** Geri bildirim: katkı puanı ve rütbe rozetleri. */
  private feedback(): string {
    const img = `${import.meta.env.BASE_URL}acilis/${1 + Math.floor(Math.random() * 7)}.webp`;
    const ranks = [1, 4, 8, 13].map((r) => rankSvg(r, '2.4em')).join('');
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-badges">${ranks}</span></div>
      <div class="ad-text">
        <h2>${L('Hata bul, rütbe kazan', 'Find bugs, earn ranks')}</h2>
        <p class="ad-lead">${L(
          'Oyunda bir hata mı gördün ya da aklına bir fikir mi geldi? Menüdeki Geri bildirim’den bize yaz; her mesajı okuyoruz.',
          'Spotted a bug or have an idea? Write to us from Feedback in the menu; we read every message.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Doğrulanan hata 50, kabul edilen öneri 30 puan; yapılınca +20', 'Confirmed bug 50 points, accepted idea 30; +20 when it ships')}</li>
          <li>${L('Puanla 13 rütbe boyunca yükselirsin', 'Climb through 13 ranks with your points')}</li>
          <li>${L('Rozetin skor tablosunda adının yanında görünür', 'Your badge shows next to your name on the leaderboard')}</li>
        </ul>
      </div>`;
  }

  /** Ansiklopedi: oyundaki uçakların gerçek tarihçesi (görselde rastgele bir uçak, kendi sayfa görseli). */
  private encyclopedia(id: string): string {
    const img = `${import.meta.env.BASE_URL}ansiklopedi/gorsel/${id}-og.jpg`;
    const n = Object.keys(ENCYCLOPEDIA).length;
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-tag">${L('Ansiklopedi', 'Encyclopedia')}</span></div>
      <div class="ad-text">
        <h2>${L('Uçakların gerçek hikâyesi', 'The real story of the aircraft')}</h2>
        <p class="ad-lead">${L(
          `Oyundaki ${n} uçağın her biri gerçekte nasıl doğdu, hangi savaşlarda uçtu, pilotları ne derdi? Hepsi WarSimBox ansiklopedisinde.`,
          `How was each of the game’s ${n} aircraft born, where did it fight, what did its pilots say? It is all in the WarSimBox encyclopedia.`,
        )}</p>
        <ul class="ad-list">
          <li>${L('Tarihçe, teknik bilgiler ve oyunda nasıl uçtuğu', 'History, specifications and how it flies in the game')}</li>
          <li>${L('Uçaksavar topları da var', 'Anti-aircraft guns too')}</li>
        </ul>
      </div>`;
  }

  /**
   * Yılbaşı habercisi (2026-12-11, kullanıcı kararı; metinde tarih, saat ya da süre yok, kendiliğinden de kalkmaz): radarda kanatsız bir temas, arkasından soğuk hava dalgası
   * (Noel Baba'nın kızağına adı anılmadan atıf). Görsel dosyasız: yeşil radar ekranı, 4 sn'de bir dönen tarama, 350° kerterizden
   * merkeze süzülen temas (tarama üstünden geçince parlar, sonra fosfor gibi söner; style.css rd-glow), üstte soğuk cephe yankısı,
   * hafif kar.
   */
  private radar(): string {
    const f = (n: number) => n.toFixed(1);
    const ticks = Array.from({ length: 36 }, (_, i) => {
      const a = (i * Math.PI) / 18;
      const r0 = i % 3 ? 92 : 86;
      const s = Math.sin(a);
      const c = -Math.cos(a);
      return `<line x1="${f(s * r0)}" y1="${f(c * r0)}" x2="${f(s * 96)}" y2="${f(c * 96)}"/>`;
    }).join('');
    const flakes = Array.from({ length: 10 }, (_, i) =>
      `<i style="left:${(i * 37 + 9) % 100}%;animation-duration:${f(5 + (i % 4) * 1.4)}s;animation-delay:-${f((i * 1.9) % 7)}s"></i>`).join('');
    const scope = `<div class="rd-scope"><svg viewBox="-100 -100 200 200" aria-hidden="true">
        <defs>
          <radialGradient id="rd-bg"><stop offset="0" stop-color="#14402a"/><stop offset="1" stop-color="#06120b"/></radialGradient>
          <radialGradient id="rd-front"><stop offset="0" stop-color="#d4efff" stop-opacity="0.5"/><stop offset="1" stop-color="#d4efff" stop-opacity="0"/></radialGradient>
          <clipPath id="rd-clip"><circle r="96"/></clipPath>
        </defs>
        <circle r="96" fill="url(#rd-bg)"/>
        <g clip-path="url(#rd-clip)">
          <ellipse cx="-6" cy="-88" rx="78" ry="17" fill="url(#rd-front)"/>
          <ellipse cx="34" cy="-77" rx="34" ry="9" fill="url(#rd-front)"/>
          <ellipse cx="-48" cy="-72" rx="28" ry="8" fill="url(#rd-front)"/>
        </g>
        <g class="rd-grid"><circle r="32"/><circle r="64"/><line x1="-96" x2="96"/><line y1="-96" y2="96"/>${ticks}</g>
        <text class="rd-n" x="9" y="-78">${L('K', 'N')}</text>
        <g transform="rotate(-10)"><g class="rd-blip">
          <circle class="rd-ghost" cy="-12" r="1.3" opacity="0.2"/><circle class="rd-ghost" cy="-6" r="1.7" opacity="0.4"/>
          <circle class="rd-halo" r="7"/><circle class="rd-dot" r="3"/><text x="5" y="2" transform="rotate(10 5 2)">?</text>
        </g></g>
        <circle r="96" fill="none" stroke="#4f9a6f" stroke-width="1.5"/>
      </svg><div class="rd-sweep"></div></div>`;
    const read = L('Kuzey radarı<br>Dış hava −18 °C', 'North radar<br>Outside −18 °C');
    const art = `<div class="ad-art ad-radar">${scope}<div class="rd-snow">${flakes}</div>
      <span class="ad-tag">${L('Kimliği belirsiz', 'Unidentified')}</span><span class="rd-read">${read}</span></div>`;
    return `${art}
      <div class="ad-text">
        <h2>${L('Radarda kanatsız bir temas', 'A wingless contact on radar')}</h2>
        <p class="ad-lead">${L(
          'Kuzey radar istasyonu az önce kanatsız, pervanesiz bir hava aracı yakaladı. Arkasından sert bir soğuk hava dalgası geliyor.',
          'The northern radar station has just picked up an aircraft with no wings and no propeller. A hard cold front is moving in right behind it.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Hız: ölçülemiyor · İrtifa: çatıların hemen üstü', 'Speed: off the scale · Altitude: just above the rooftops')}</li>
          <li>${L('Telsizde çan sesleri', 'Bells on the radio')}</li>
          <li>${L('Yükü: sandık. Çok sayıda sandık.', 'Cargo: crates. A great many crates.')}</li>
        </ul>
      </div>`;
  }

  /**
   * Soğuk hava dalgası (2026-12-11, kullanıcı kararı; metinde tarih, saat ya da süre yok, kendiliğinden kalkmaz): oyunun haritası
   * (ana menünün Anakara görüntüsü) üstünde hava durumu haritası. Kuzeyden mavi üçgenli soğuk cephe 10 sn'de haritanın ortasına iner,
   * arkasında kalan yer buz mavisine döner ve kar yağar; cephe geçince sıcaklık etiketleri eksiye döner (geçiş anı `--t`: cephe
   * alt kenarı %4'ten %64'e doğrusal iner), köşeleri kırağı sarar. Oyunda ne olacağı söylenmez (yılbaşı etkinliği erken erişimde).
   */
  private cold(): string {
    const img = `${import.meta.env.BASE_URL}ansiklopedi/arka.webp`;
    const f = (n: number) => n.toFixed(1);
    const flakes = Array.from({ length: 12 }, (_, i) =>
      `<i style="left:${(i * 29 + 7) % 100}%;animation-duration:${f(4 + (i % 4) * 1.2)}s;animation-delay:-${f((i * 1.3) % 5)}s"></i>`).join('');
    // Sıcaklık etiketi; cephe üstünden geçecekse (at) o anda eksiye döner
    const temp = (top: number, left: number, warm: string, cold?: string) => {
      const at = cold ? `;--t:${f(((top - 4) / 60) * 10)}s` : '';
      return `<span class="cw-t${cold ? ' cw-x' : ''}" style="top:${top}%;left:${left}%${at}"><b class="cw-w">${warm}</b>${cold ? `<b class="cw-c">${cold}</b>` : ''}</span>`;
    };
    const art = `<div class="ad-art ad-cold" style="background-image:url('${img}')">
        <div class="cw-mass"><div class="cw-snow">${flakes}</div><div class="cw-front"></div></div>
        ${temp(24, 36, '+4°', '−11°')}${temp(46, 64, '+6°', '−18°')}${temp(78, 42, '+9°')}
        <div class="cw-frost"></div>
        <span class="ad-tag">${L('Hava durumu uyarısı', 'Weather warning')}</span>
        <span class="cw-legend"><i></i>${L('Soğuk cephe', 'Cold front')}</span>
      </div>`;
    return `${art}
      <div class="ad-text">
        <h2>${L('Soğuk hava dalgası geliyor', 'A cold wave is coming')}</h2>
        <p class="ad-lead">${L(
          'Meteoroloji uyarıyor: kuzeyden sert bir soğuk hava dalgası iniyor. Termometreler sıfırın çok altını gösterecek.',
          'The weather service warns: a hard cold wave is moving down from the north. Thermometers will fall far below zero.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Sıcaklık: −18 °C’ye kadar', 'Temperature: down to −18 °C')}</li>
          <li>${L('Kuzeyden yoğun kar', 'Heavy snow from the north')}</li>
        </ul>
      </div>`;
  }

  /**
   * Sandbox tanıtımlarının alt satırı ve düğmesi. Sitede seviyesi yetmeyen oyuncuya düğme destekçi paketini açar. Google Play
   * uygulamasında yalnız hangi hesaplarda açık olduğu ve nereden oynandığı yazar; pakete, siteye ve fiyata gönderme yok (Play
   * kuralı; 2026-12-15 kullanıcı kararı).
   */
  private sandboxEnd(): { note: string; label: string; run: () => void } {
    const t = tier();
    const where = L('ana menüde “Oyuna başla”nın altında', 'below “Start game” in the main menu');
    const note = (text: string) => `<p class="ad-open">${badgeSvg(2, '1.9em')}${badgeSvg(3, '1.9em')}<span>${text}</span></p>`;
    if (sandboxAccess(t)) {
      return {
        note: note(L(`Basic sandbox modu <b>hesabında açık</b>: ${where}.`, `Basic sandbox mode is <b>open on your account</b>: ${where}.`)),
        label: L('Sonraki harekâtta dene', 'Try it in your next campaign'), run: () => {},
      };
    }
    if (SUPPORT_ON) {
      return {
        note: note(L('Basic sandbox modu <b>2. ve 3. seviye</b> destekçilere açık.', 'Basic sandbox mode is open to <b>level 2 and 3</b> supporters.')),
        label: t ? L('Seviyeni yükselt', 'Upgrade your level') : L('Destekçi ol', 'Become a supporter'),
        run: () => this.hooks.support(SANDBOX_TIER),
      };
    }
    const guest = currentAccount() ? '' : L(' Böyle bir hesabın varsa giriş yapman yeter.', ' If you have such an account, just log in.');
    return {
      note: note(L(`Basic sandbox modu <b>2. ve 3. seviye</b> hesaplarda açık: ${where}.${guest}`, `Basic sandbox mode is open on <b>level 2 and 3</b> accounts: ${where}.${guest}`)),
      label: L('Anladım', 'Got it'), run: () => {},
    };
  }

  /**
   * Harekât emri (2026-12-15, kullanıcı kararı; Basic sandbox modu): oyunun haritası üstünde daktilo yazılı emir. Olağan değerler
   * sırayla tükenmez kalemle çizilir, yanına yenisi yazılır (--t başlama, --d yazma süresi), sonunda karargâhın damgası vurulur.
   * Hepsi 4,5 sn'de biter: ücretsiz oyuncu 5. saniyede kapatabilir. Değerler oyunun kendi sınırları.
   */
  private order(note: string): string {
    const img = `${import.meta.env.BASE_URL}ansiklopedi/arka.webp`;
    const kr = (n: number) => `${n.toLocaleString(EN ? 'en-US' : 'tr-TR')} kr`;
    const rows: [string, string, string, number, string][] = [
      [L('Para', 'Money'), kr(START_MONEY), kr(SB_MONEY_MAX), 0.5, 'M1 12C22 7 40 14 62 9S90 7 99 8'],
      [L('Rakip', 'Rivals'), L('2 bot', '2 bots'), L(`${MAX_ENEMIES} bot, hepsi saldırgan`, `${MAX_ENEMIES} bots, all aggressive`), 0.75, 'M1 8C25 13 60 6 99 12'],
      [L('Yakıt', 'Fuel'), L('sınırlı', 'limited'), L('sınırsız', 'unlimited'), 0.45, 'M1 13C30 8 55 12 99 6'],
    ];
    let at = 0.6;
    const lines = rows.map(([name, was, now, d, line]) => {
      const html = `<p class="or-row" style="--t:${at.toFixed(2)}s;--d:${d}s"><i>${name}</i><s>${was}<svg viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true"><path vector-effect="non-scaling-stroke" d="${line}"/></svg></s><em>${now}</em></p>`;
      at += d + 0.6;
      return html;
    }).join('');
    return `<div class="ad-art ad-order" style="background-image:url('${img}')"><div class="or-sheet">
        <b class="or-h">${L('HAREKÂT EMRİ', 'OPERATION ORDER')}</b>${lines}
        <p class="or-sign"><i>${L('Karargâh:', 'HQ:')}</i><span class="sbx-stamp or-stamp"><b>${L('ONAYLANDI', 'APPROVED')}</b></span></p>
      </div></div>
      <div class="ad-text">
        <h2>${L('Bu harekâtın kurallarını sen yazıyorsun', 'You write the rules of this campaign')}</h2>
        <p class="ad-lead">${L(
          'Dönemi, rakipleri, parayı ve kuralları sen seç. Karargâh itiraz etmedi.',
          'Pick the era, the rivals, the money and the rules. Headquarters raised no objection.',
        )}</p>
        ${note}
      </div>`;
  }

  /**
   * Başlangıç dönemi (2026-12-15, kullanıcı kararı; Basic sandbox modu): hangarın önünde aynı kamerayla dört dönemin avcısı. Her
   * 1,25 sn'de sıradaki kare soldan açılır, alttaki dönem kareleri (sandbox penceresindekiler) üstünde çerçeve kayar; 4,3 sn'de sonda.
   * Uçaklar ABD'nin gerçek başlangıç avcıları (sim/eras.ts eraFleet: P-40E, F6F-5, F-80C, F-86F). Filo değişirse kareler
   * (public/reklam/donem-1…4.webp) yeniden çekilir; dördünde de arka plan birebir aynı olmalı.
   */
  private era(note: string): string {
    const base = import.meta.env.BASE_URL;
    const ids = ['p40e', 'f6f5', 'f80c', 'f86f'];
    const art = `<div class="ad-art ad-era">
        <div class="er-shots">${START_ERAS.map((e, i) => `<img src="${base}reklam/donem-${e}.webp" alt="" style="--k:${i}">`).join('')}</div>
        <span class="ad-tag">${L('Harekâtın 1. günü', 'Day 1 of the campaign')}</span>
        <div class="er-pick">
          <div class="er-names">${START_ERAS.map((e, i) => `<b style="--k:${i}">${eraName(e)}</b>`).join('')}</div>
          <div class="er-tiles">${START_ERAS.map((e, i) => `<span class="er-tile">${eraTile(e, `${base}uretim/kart-${ids[i]}.webp`, false)}</span>`).join('')}<i class="er-cur"></i></div>
        </div>
      </div>`;
    return `${art}
      <div class="ad-text">
        <h2>${L('Ya ilk günden jetlerin olsaydı?', 'What if you had jets from day one?')}</h2>
        <p class="ad-lead">${L(
          'Sandbox’ta hangi dönemden başlayacağını sen seçersin. Filon, paran ve araştırman o döneme göre hazır gelir.',
          'In sandbox mode you choose which era you start in. Your fleet, money and research come ready for it.',
        )}</p>
        ${note}
      </div>`;
  }

  /** Kanyonlar haritasının tanıtımı (2026-12-03 herkese açıldı; satın almaya yönlendirmez). */
  private canyon(): string {
    const img = `${import.meta.env.BASE_URL}news/kanyon-acik-kol.webp`;
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-tag">${L('Yeni harita', 'New map')}</span></div>
      <div class="ad-text">
        <h2>${L('Yeni harita: Kanyonlar', 'New map: Canyonlands')}</h2>
        <p class="ad-lead">${L(
          'Anıt vadisi kayaları, kıvrılan derin kanyonlar, nehir ve göl. Kanyonun dibinde alçaktan uçup radarın altından girin.',
          'Monument valley buttes, winding deep canyons, a river and a lake. Fly low along the canyon floor and slip under the radar.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Artık herkese açık: yeni harekâtta harita olarak Kanyonlar’ı seç', 'Now open to everyone: pick Canyonlands as the map for a new campaign')}</li>
          <li>${L('Üsler kaya sütunlarından uzakta kurulur, uçaklar sütunların yanından geçer', 'Bases are founded clear of the rock towers, and aircraft fly around them')}</li>
        </ul>
      </div>`;
  }

  /** Destekçi paketi: samimi, kısa. */
  private support(): string {
    // Açılış görsellerinden biri (yükleme ekranındakiler: uçaklar görselin üst yarısında)
    const img = `${import.meta.env.BASE_URL}acilis/${1 + Math.floor(Math.random() * 7)}.webp`;
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-badges">${badgeSvg(1, '2.2em')}${badgeSvg(2, '2.2em')}${badgeSvg(3, '2.2em')}</span></div>
      <div class="ad-text">
        <h2>${L('Kusura bakma, araya girdik', 'Sorry for the interruption')}</h2>
        <p class="ad-lead">${L(
          'WarSimBox’ı tek kişi geliştiriyor. Bu pencereyi görmeni biz de istemezdik, ama oyunun büyümesi için desteğe ihtiyacımız var.',
          'WarSimBox is made by one person. We would rather not show you this, but the game needs support to keep growing.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Reklamlar azalır ya da tamamen kalkar', 'Fewer ads, or none at all')}</li>
          <li>${L('Yeni haritalar seni önce bekler', 'New maps open to you first')}</li>
          <li>${L('Yeni uçaklar ve özellikler daha hızlı gelir', 'New aircraft and features arrive faster')}</li>
        </ul>
        <p class="ad-thanks">${L('Oynadığın için teşekkürler.', 'Thank you for playing.')}</p>
      </div>`;
  }
}
