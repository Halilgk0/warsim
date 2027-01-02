// Tanıtım penceresi ("reklam", 2026-11-27 kullanıcı kararı): oyunun kendi tanıtımları, sırayla: günlük görevler (anahtar ve yılbaşı
// görünümleri), destekçi paketi, arkadaşlarla oyna (çok oyunculu oda), bilgisayar uygulaması (yalnız bilgisayardaki tarayıcıda), Basic sandbox modu (harekât emri), geri bildirim
// (katkı puanı ve rütbe), yeni harita Kanyonlar (2026-12-03'ten beri herkese açık), yine sandbox (başlangıç dönemi), ansiklopedi (görselde rastgele bir uçak, düğme ana sayfayı açar). Dışarıdan reklam ağı
// yok, veri toplanmaz. Ekranı kaplayan pencere, arka plan buğulu; en çok 10 sn açık kalır, sonra kendiliğinden
// kapanır. Ücretsiz oyuncu 5. saniyeden sonra kapatabilir, destekçi hemen.
// Ne zaman: maça girişte (harekât başlatılınca ya da kaydı açılınca), maçtan ana menüye çıkışta ve oyunda gerçek oynama süresiyle
// 30 dakikada bir (2. seviye destekçide 45). 3. seviye destekçide ve erken erişim sunucusunda hiç yok. İlk 1 saatlik oyunda (yeni oyuncu) yok. Google Play
// uygulamasında yalnız satın almaya yönlendirmeyenler (Play kuralı: uygulamada başka ödeme yoluna yönlendirilmez). Zümrüt Kaplumbağa ve kayıt
// yeri kiralama tanıtımları yalnız kaplumbağanın satıldığı ana sitede. Sandbox'ın iki
// tanıtımı orada da çıkar ama yalnız kimde açık olduğunu ve nereden oynandığını söyler (sandboxEnd). Öğreticide, senaryolarda ve
// kayıt kipinde yok.
// Süre kalıcı (`warsim.reklam`): oyunu kapatıp açınca sayaç kaldığı yerden sürer. Sayaç yalnız oyun akarken (harekâtta, hız > 0)
// ilerler; duraklatma, pencere ve reklamın kendisi saymaz.
// Pencere açıkken simülasyon durur (game.ts tick), ama hiçbir şey kapanmaz ya da sıfırlanmaz: planlayıcı, açık pencereler, seçim
// ve seçilen oyun hızı olduğu gibi kalır; reklam yalnız üstte bir katmandır. Tuşlar, dokunuşlar ve geri tuşu reklamda kalır.

import { accountTier, currentAccount, saveSlotCount } from '../persist';
import { QUESTS_ON } from '../questTracker';
import { questView } from '../questStore';
import { questMarksTitle, questsReady } from './quests';
import { DESKTOP, IN_PLAY_APP } from '../platform';
import { badgeSvg, rankSvg } from './badges';
import { ENCYCLOPEDIA, encUrl } from '../ansiklopedi/liste';
import { SPECS } from '../sim/aircraft/specs';
import { MAX_ENEMIES } from '../sim/campaign';
import { START_MONEY } from '../sim/economy';
import { START_ERAS, eraName } from '../sim/eras';
import { EN, L } from '../i18n';
import { EARLY } from '../edition';
import { EARLY_ACCESS_TIER, SANDBOX_TIER, TURTLE_ITEMS, rentActive, sandboxAccess } from '../net/shared';
import { SB_MONEY_MAX } from './sandboxMatch';
import { eraTile } from './sandboxScene';
import { SUPPORT_ON } from './support';
import { TURTLES_ON, fmtTurtles, turtlePrice } from './turtles';

/**
 * Reklam türleri (sıra döngüsü). buy: satın almaya yönlendirir (Play uygulamasında gösterilmez).
 * 2026-12-11 (kullanıcı kararı): Japon uçakları ve beş hangar tanıtımları kalktı, yerine yılbaşı habercisi (radar)
 * ve soğuk hava dalgası (cold) geldi; ikisi arka arkaya gelmesin diye araya destekçi paketi girer.
 * 2026-12-15 (kullanıcı kararı): Basic sandbox modunun iki tanıtımı (order, era) eklendi, aralarında başka iki tanıtım var.
 * 2026-12-21 (kullanıcı kararı, kış yayını): radar ve soğuk hava kalktı (sandık yok, kış geldi); yerlerine günlük görev hatırlatıcısı
 * (quests) ve arkadaşlarla oyna (friends). Sıra uzunluğu aynı: kayıtlı sıra numarası (`warsim.reklam` next) geçerli kalır.
 * 2026-12-22 (kullanıcı isteği): bilgisayar uygulaması (desktop); yalnız bilgisayardaki tarayıcıda (desktopAd), sıra bir uzadı.
 * 2026-12-24 (kullanıcı isteği): uçaksavar araçları (vehicles, erken erişim); her cihazda ilk fırsatta bir kez öne geçti (FRESH), sonra sırasında.
 * 2026-12-26 (kullanıcı isteği): yeni para birimi (turtles; öne geçen artık bu) ve kayıt yeri kiralama (slots). Satın almaya götürenler
 * arka arkaya gelmesin diye sıra bir böyle bir öyle dizildi; Basic sandbox'ın iki tanıtımının arasında yine başka tanıtımlar var.
 * 2026-12-28 (kullanıcı isteği): F-100D Super Sabre (sabre, erken erişim; öne geçen artık bu). Sona eklendi: kayıtlı sıra numarası geçerli kalır.
 */
const KINDS = [
  { id: 'quests', buy: false },
  { id: 'support', buy: true },
  { id: 'friends', buy: false },
  { id: 'vehicles', buy: true },
  { id: 'feedback', buy: false },
  { id: 'turtles', buy: true },
  { id: 'canyon', buy: false },
  { id: 'order', buy: false },
  { id: 'desktop', buy: false },
  { id: 'slots', buy: true },
  { id: 'encyclopedia', buy: false },
  { id: 'era', buy: false },
  { id: 'sabre', buy: true },
] as const;
type Kind = (typeof KINDS)[number]['id'];
/** Yeni tanıtım: bu cihazda daha çıkmadıysa sıradakinin önüne geçer (sıra yerinde kalır). */
const FRESH: Kind = 'sabre';

/** Oyunun reklama verdikleri. */
export interface AdHooks {
  /** Destekçi paketi; level verilirse o seviye seçili açılır. */
  support(level?: number): void;
  feedback(): void;
  /** Günlük görevler penceresi (misafire giriş orada). */
  quests(): void;
  /** Zümrüt Kaplumbağa penceresi (misafire giriş orada). */
  turtles(): void;
  /** Kayıt listesi, kiralama kutusu görünür. */
  saves(): void;
  /** Kayıt listesi şu an açılabilir mi (çok oyunculu oyunda yok). */
  hasSaves(): boolean;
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
  /** Öne geçip gösterilmiş yeni tanıtım (FRESH). */
  fresh?: string;
}

function load(): State {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? '') as Partial<State>;
    return { total: Number(s.total) || 0, since: Number(s.since) || 0, next: Number(s.next) || 0, fresh: s.fresh };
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

  /** Bu cihazda harekâtta geçen gerçek süre (sn; Discord daveti yeni oyuncuya çıkmasın). */
  get played(): number {
    return this.state.total;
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
    // (görevler yalnız görevlerin açık olduğu sitede)
    const skip = (k: (typeof KINDS)[number]) =>
      (IN_PLAY_APP && k.buy) || (k.id === 'quests' && !QUESTS_ON) || (k.id === 'desktop' && !desktopAd())
      || ((k.id === 'vehicles' || k.id === 'sabre') && !SUPPORT_ON) || (k.id === 'turtles' && !TURTLES_ON) || (k.id === 'slots' && !this.slotsAd());
    for (let n = 0; n < KINDS.length && skip(KINDS[i]); n++) i = (i + 1) % KINDS.length;
    const fresh = this.state.fresh !== FRESH && !skip(KINDS.find((k) => k.id === FRESH)!);
    if (!fresh) this.state.next = i + 1;
    const kind: Kind = fresh ? FRESH : KINDS[i].id;
    if (kind === FRESH) this.state.fresh = FRESH;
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
    if (kind === 'quests') return { html: this.quests(), label: L('Görevlere bak', 'See my quests'), run: () => this.hooks.quests() };
    if (kind === 'friends') return { html: this.friends(), label: L('Sonraki harekâtta dene', 'Try it in your next campaign'), run: () => {} };
    if (kind === 'vehicles' || kind === 'sabre') {
      return { html: kind === 'sabre' ? this.sabre() : this.vehicles(), label: tier() ? L('Seviyeni yükselt', 'Upgrade your level') : buy, run: () => this.hooks.support(EARLY_ACCESS_TIER) };
    }
    if (kind === 'turtles') return { html: this.turtles(), label: L('Kaplumbağalara bak', 'See the turtles'), run: () => this.hooks.turtles() };
    if (kind === 'slots') return { html: this.slots(), label: L('Kayıt yeri kirala', 'Rent a save slot'), run: () => this.hooks.saves() };
    if (kind === 'desktop') {
      const url = `${import.meta.env.BASE_URL}indir/`;
      return { html: this.desktop(), label: L('İndirme sayfasını aç', 'Open the download page'), run: () => window.open(url, '_blank', 'noopener') };
    }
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
   * Günlük görev hatırlatıcısı (2026-12-21, kullanıcı kararı; radarın yerine): biten her görev bir hangar anahtarı, anahtarlarla günlük
   * mağazadan yılbaşı görünümleri. Hesapta alınmayı bekleyen anahtar ya da bugünkü ilerleme yazar, misafire görevlerin hesaba bağlı
   * olduğu. Düğme Günlük görevler penceresini açar. Görsel: hangarda Noel Baba'nın kızağıyla B-17E (tanıtım videosunun açılış sahnesi).
   */
  private quests(): string {
    const img = `${import.meta.env.BASE_URL}news/reklam-gorev.webp`;
    const acc = currentAccount();
    const view = acc ? questView() : null;
    const ready = view ? questsReady(view) : 0;
    const now = !acc
      ? L('Görevler hesabına bağlı: giriş yapınca başlar', 'Quests belong to your account: they start once you log in')
      : ready > 0
        ? L(`Alınmayı bekleyen ${ready} anahtarın var`, `You have ${ready} ${ready === 1 ? 'key' : 'keys'} waiting to be collected`)
        : view ? questMarksTitle(view) : '';
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-tag">${L('Günlük görevler', 'Daily quests')}</span></div>
      <div class="ad-text">
        <h2>${L('Günlük görevlerin seni bekliyor', 'Your daily quests are waiting')}</h2>
        <p class="ad-lead">${L(
          'Her gün yeni görevler: biten her görev bir hangar anahtarı kazandırır. Anahtarlarla günlük mağazadan yılbaşı görünümleri alırsın.',
          'New quests every day: each one you finish earns a hangar key. Spend your keys on festive looks in the daily shop.',
        )}</p>
        <ul class="ad-list">
          ${now ? `<li>${now}</li>` : ''}
          <li>${L('Görevler her gün yenilenir; dünden kalan anahtarı bugün de alırsın', 'Quests renew every day; a key left from yesterday can still be collected today')}</li>
          <li>${L('Görünüm uçakta kalır, park ederken de', 'Looks stay on the aircraft, even when parked')}</li>
        </ul>
      </div>`;
  }

  /**
   * Arkadaşlarla oyna (2026-12-21, kullanıcı kararı; soğuk hava dalgasının yerine): oda kurup arkadaşlarla aynı harekât, en çok 5 taraf
   * (boş yerlere bot), ayrılanın üssü 24 saat korumada, skor sayılır. Görsel: yılbaşı ışıklı iki Spitfire gece üssün üstünde. Düğme
   * yalnız kapatır (Kanyonlar gibi): oda ana menüdeki "Oyuna başla"dan kurulur.
   */
  private friends(): string {
    const img = `${import.meta.env.BASE_URL}news/reklam-arkadas.webp`;
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-tag">${L('Çok oyunculu', 'Multiplayer')}</span></div>
      <div class="ad-text">
        <h2>${L('Arkadaşlarınla oyna', 'Play with friends')}</h2>
        <p class="ad-lead">${L(
          'Bir oda kur, arkadaşlarını davet et, aynı haritada birbirinize karşı oynayın. Odada en çok 5 taraf olur; boş yerlere istersen bot koyarsın.',
          'Create a room, invite your friends and play against each other on the same map. A room holds up to 5 sides; put bots in the empty seats if you like.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Ana menüde Oyuna başla → Oda kur', 'In the main menu: Start game → Create a room')}</li>
          <li>${L('Oyunda olan arkadaşına, arkadaş listesindeki “Şimdi gir” ile katılırsın', 'Join a friend who is playing with “Join now” in your friends list')}</li>
          <li>${L('Oyundan çıkanın üssü 24 saat korunur, skorlar sayılır', 'A player who leaves keeps their base protected for 24 hours, and scores count')}</li>
        </ul>
      </div>`;
  }

  /**
   * Uçaksavar araçları (2026-12-24, kullanıcı isteği; erken erişim): sessiz döngü video (Wirbelwind, ZSU-23-4M2, M163), gelenler ve
   * yoldakiler. Düğme destekçi paketini 3. seviye seçili açar. Araçlar ana oyuna gelince kaldırılmalı ya da metni değişmeli.
   */
  private vehicles(): string {
    const base = `${import.meta.env.BASE_URL}news/reklam-arac`;
    return `<div class="ad-art" style="background-image:url('${base}.webp')"><video src="${base}.mp4" poster="${base}.webp" autoplay muted loop playsinline disablepictureinpicture></video><span class="ad-tag">${L('Erken erişim', 'Early access')}</span></div>
      <div class="ad-text">
        <h2>${L('Uçaksavar araçları cephede', 'Anti-aircraft vehicles are here')}</h2>
        <p class="ad-lead">${L(
          'Wirbelwind, ZSU-23-4M2, M163 ve 14 araç daha erken erişim sunucusunda. Üssünü onlarla koru, herkesten önce sen kullan.',
          'Wirbelwind, ZSU-23-4M2, M163 and 14 more are on the early access server. Defend your base with them before everyone else.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Yanlarında 12 yeni uçaksavar topu', '12 new anti-aircraft guns alongside them')}</li>
          <li>${L('Sırada İngiltere ve Japonya’nın araçları var', 'British and Japanese vehicles are next')}</li>
        </ul>
        <p class="ad-open">${badgeSvg(3, '1.9em')}<span>${L('Erken erişim <b>3. seviye</b> destekçilere açık. Tek seferlik ödeme.', 'Early access is open to <b>level 3</b> supporters. One-time payment.')}</span></p>
      </div>`;
  }

  /**
   * F-100D Super Sabre (2026-12-28, kullanıcı isteği; erken erişim). Görselde gece üssün üstünde iki F-100D; video yok (kullanıcı kararı).
   * Öteki yeni jetlerin adı bilerek geçmez (kullanıcı: "F100 dışında eklenen uçaklar gizli kalmalı"). Düğme destekçi paketini 3. seviye
   * seçili açar. 2. nesil ana oyuna gelince kaldırılmalı ya da metni değişmeli.
   */
  private sabre(): string {
    const img = `${import.meta.env.BASE_URL}news/reklam-sabre.webp`;
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-tag">${L('Erken erişim', 'Early access')}</span></div>
      <div class="ad-text">
        <h2>${L('Sabre’dan Super Sabre’a', 'From Sabre to Super Sabre')}</h2>
        <p class="ad-lead">${L(
          'F-100D Super Sabre erken erişim sunucusunda: art yakıcısı, ses duvarını aşan hızı ve dört güdümlü füzesiyle. Herkesten önce sen uçur.',
          'The F-100D Super Sabre is on the early access server, with an afterburner, supersonic speed and four guided missiles. Fly it before everyone else.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Şimdilik sır olan öteki yeni jetleri de ilk sen görürsün', 'Be the first to see our other, still secret jets')}</li>
          <li>${L('F-86F Sabre’ın baştan yapılan modeli de orada', 'The rebuilt F-86F Sabre is there too')}</li>
        </ul>
        <p class="ad-open">${badgeSvg(3, '1.9em')}<span>${L('Erken erişim <b>3. seviye</b> destekçilere açık. Tek seferlik ödeme.', 'Early access is open to <b>level 3</b> supporters. One-time payment.')}</span></p>
      </div>`;
  }

  /**
   * Yeni para birimi (2026-12-26, kullanıcı isteği): Zümrüt Kaplumbağa ve şu an onunla yapılabilenler. Görsel oyunun kendi simgesinin
   * Blender'da kurulmuş hâli (tools/blender/kaplumbaga.py). Düğme kaplumbağa penceresini açar.
   */
  private turtles(): string {
    const img = `${import.meta.env.BASE_URL}news/reklam-kaplumbaga.webp`;
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-tag">${L('Yeni para birimi', 'New currency')}</span></div>
      <div class="ad-text">
        <h2>${L('Zümrüt Kaplumbağa geldi', 'The Emerald Turtle has landed')}</h2>
        <p class="ad-lead">${L(
          'Oyunun yeni para birimi. Kaplumbağayla hangar anahtarı alır ya da kendine ek kayıt yeri kiralarsın.',
          'It is the game’s new currency. Spend turtles on hangar keys or rent an extra save slot.',
        )}</p>
        <ul class="ad-list">
          <li>${L(`Hangar anahtarı ${fmtTurtles(TURTLE_ITEMS.key.turtles)} kaplumbağa: anahtarla günlük mağazadan görünüm alırsın`, `A hangar key costs ${fmtTurtles(TURTLE_ITEMS.key.turtles)} turtles, and keys buy looks in the daily shop`)}</li>
          <li>${L(`Ek kayıt yeri haftalık ${fmtTurtles(TURTLE_ITEMS.slot7.turtles)} kaplumbağa`, `An extra save slot costs ${fmtTurtles(TURTLE_ITEMS.slot7.turtles)} turtles a week`)}</li>
          <li>${L('Savaşta üstünlük vermez, süresi dolmaz', 'No advantage in battle, and turtles never expire')}</li>
        </ul>
      </div>`;
  }

  /** Kiralama tanıtımı kime: kayıtları olan (hesaplı), kiralık yeri sürmeyen oyuncuya; kayıt listesi açılabiliyorsa. */
  private slotsAd(): boolean {
    const acc = currentAccount();
    return TURTLES_ON && !!acc && !rentActive(acc.rentUntil) && this.hooks.hasSaves();
  }

  /**
   * Ek kayıt yeri kiralama (2026-12-26, kullanıcı isteği). Görselde oyuncunun son iki kayıt yeri dolu, altına kiralık yer oturur
   * (3,2 sn'de biter: ücretsiz oyuncu 5. saniyede kapatabilir). Düğme kayıt listesini açar: kiralama orada (savesList.ts rentBox).
   */
  private slots(): string {
    const img = `${import.meta.env.BASE_URL}acilis/${1 + Math.floor(Math.random() * 7)}.webp`;
    const n = saveSlotCount();
    const row = (no: number, name: string, info: string, k: number) =>
      `<p class="as-row" style="--k:${k}"><i>${no}</i><span><b>${name}</b><small>${info}</small></span><em>${L('Dolu', 'Full')}</em></p>`;
    return `<div class="ad-art ad-slots" style="background-image:url('${img}')"><span class="ad-tag">${L('Kayıt yerleri', 'Save slots')}</span><div class="as-rack">
        ${row(n - 1, L('Anakara', 'Mainland'), L('14. gün', 'Day 14'), 0)}
        ${row(n, L('Kanyonlar', 'Canyonlands'), L('6. gün', 'Day 6'), 1)}
        <div class="as-bay"><p class="as-row as-new"><i>${n + 1}</i><span><b>${L('Kiralık yer', 'Rented slot')}</b><small>${L('1 hafta', '1 week')}</small></span>${turtlePrice(TURTLE_ITEMS.slot7.turtles, 22)}</p></div>
      </div></div>
      <div class="ad-text">
        <h2>${L('Kayıt yeri sıkıntısı mı çekiyorsun?', 'Running out of save slots?')}</h2>
        <p class="ad-lead">${L(
          'Zümrüt Kaplumbağayla bir kayıt yeri daha kirala. Yeni bir harekâta başlamak için eskisini silmene gerek kalmaz.',
          'Rent one more save slot with Emerald Turtles. You won’t have to delete an old campaign to start a new one.',
        )}</p>
        <ul class="ad-list">
          <li>${L(
    `1 hafta ${fmtTurtles(TURTLE_ITEMS.slot7.turtles)}, 2 hafta ${fmtTurtles(TURTLE_ITEMS.slot14.turtles)}, 1 ay ${fmtTurtles(TURTLE_ITEMS.slot30.turtles)} kaplumbağa`,
    `1 week ${fmtTurtles(TURTLE_ITEMS.slot7.turtles)}, 2 weeks ${fmtTurtles(TURTLE_ITEMS.slot14.turtles)}, 1 month ${fmtTurtles(TURTLE_ITEMS.slot30.turtles)} turtles`,
  )}</li>
          <li>${L('İstediğin zaman uzatırsın', 'Extend it whenever you like')}</li>
          <li>${L('Süre dolunca kaydın silinmez: açılır, yalnız üstüne yazılmaz', 'When it ends your save is kept: you can load it, just not overwrite it')}</li>
        </ul>
      </div>`;
  }

  /** Bilgisayar uygulaması: launcher görüntüsü (yazısı dile göre), ne kazandırdığı. */
  private desktop(): string {
    const img = `${import.meta.env.BASE_URL}news/reklam-masaustu${EN ? '-en' : ''}.webp`;
    return `<div class="ad-art" style="background-image:url('${img}')"><span class="ad-tag">${L('Bilgisayar uygulaması', 'Desktop app')}</span></div>
      <div class="ad-text">
        <h2>${L('WarSimBox bilgisayarında', 'WarSimBox on your computer')}</h2>
        <p class="ad-lead">${L(
          'Oyunu Windows ya da Linux bilgisayarına kur. Kendi launcher’ı var; oyun ayrı pencerede ya da tam ekranda açılır.',
          'Install the game on your Windows or Linux computer. It has its own launcher, and the game opens in its own window or full screen.',
        )}</p>
        <ul class="ad-list">
          <li>${L('Güncellemeler kendiliğinden iner, yalnız değişen dosyalar', 'Updates download by themselves, only the files that changed')}</li>
          <li>${L('İnternet yokken son indirilen sürümle oynarsın', 'Play the last downloaded version without internet')}</li>
          <li>${L('Aynı hesap: kayıtların, skorların ve görünümlerin seninle gelir', 'Same account: your saves, scores and looks come with you')}</li>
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

/**
 * Bilgisayar uygulamasının tanıtımı yalnız bilgisayardaki tarayıcıda: uygulamanın kendisinde, Play uygulamasında, dokunmatik
 * cihazda (telefon, tablet; menüdeki İndir düğmesiyle aynı kural, style.css .mm-dl) ve Mac'te (uygulama yok) çıkmaz.
 */
function desktopAd(): boolean {
  if (DESKTOP || IN_PLAY_APP) return false;
  if (window.matchMedia?.('(pointer: coarse)').matches) return false;
  return !/Mac OS X|Macintosh|iPhone|iPad|CrOS/.test(navigator.userAgent);
}
