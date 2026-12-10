// Ana menü: arkada saydam harita (yapay zekâ ülkeleri kendi aralarında oynar), ortada komutan adı, başlat, harita ve
// düşman sayısı; sağ üstte giriş. Giriş yapanlar kayıtlarını buradan açar. Harita seçilince arka plan o haritaya geçer.
// Hesabı açık oyuncunun komutanı hesabın adıdır, ad alanı yalnız misafire (2026-12-03). Görünüm oyun içi panellerin koyu
// yarı saydam teması (style.css "Ana menü koyu").

import type { Game } from '../game';
import { MAX_ENEMIES } from '../sim/campaign';
import { MAP_BASE, MAP_SIZES, MAP_SIZE_DEFAULT, TEAM_SITES, mapSizeName } from '../sim/mapData';
import { MAPS, mapById } from '../sim/maps';
import { mapKey, terrainMap } from '../sim/terrain';
import { buildStartSitePool, rollStartSites, startSitesReady } from '../sim/startSites';
import type { StartLayout } from '../game';
import type { SiteDef } from '../sim/mapData';
import type { Sandbox } from '../sim/world';
import { mapPreview } from './mapPreview';
import { earlyAccess } from '../net/shared';
import { type Account, NAME_MAX, cleanName, currentAccount, legacyAccountName, logout, nameError, saveKeepCount, saveSlotCount, accountTier, isFounder, testerUntil } from '../persist';
import { SavesPanel } from './savesList';
import { autoSlotFor, isOldSlot } from '../saveSlots';
import { NEWS, newsCard, syncNewsMarks } from './news';
import { enterFullscreen, fullscreenSupported, isFullscreen, toggleFullscreen } from './fullscreen';
import { $, esc, focusField } from './dom';
import { GIFT_ICON } from './customize';
import { LANG, L, lower, saveLang } from '../i18n';
import { playLangSwap } from './langSwap';
import { socialLinks } from './social';
import { LeaderboardPanel } from './leaderboard';
import { ApiError, NEW_SITE, OLD_SITE, api, authToken } from '../net/api';
import { EARLY, EARLY_FEATURES, EARLY_URL, MAIN_URL } from '../edition';
import { IN_PLAY_APP } from '../platform';
import { encUrl } from '../ansiklopedi/liste';
import { legalUrl } from '../yasal/liste';
import { badgeSvg, testerSvg } from './badges';
import { SUPPORT_ICON, SUPPORT_ON } from './support';
import { nationPickHtml } from './nationPick';
import { NATIONS, nationOf, type NationId } from '../sim/nations';
import { originName } from '../sim/aircraft/specs';
import { XM_LIGHTS, attachSnow } from './xmas';

type Tab = 'new' | 'saves' | 'scores';

/** Dil değişirken (sayfa yeniden açılır) menüde yazılanlar kaybolmasın. */
const DRAFT = 'warsim.menuDraft';
interface Draft { name: string; enemies: number; mapId: string; size?: number }

/** Öğretici düğmesinin kitap simgesi (oyunun üst çubuğundakiyle aynı). */
const TUT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5.5c3-1.2 6-1.2 9 .6 3-1.8 6-1.8 9-.6v13c-3-1.2-6-1.2-9 .6-3-1.8-6-1.8-9-.6z"/><path d="M12 6.1v13.1"/></svg>';
/** Özelleştirme: süs topu (askısı ve parıltısıyla). */
const CZ_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.2 5.2h3.6v2.6h-3.6z"/><path d="M12 5.2V2.8"/><circle cx="12" cy="14.6" r="6.8"/><path d="M5.6 12.6c2.2 1.4 4.4 1.4 6.4 0s4.2-1.4 6.4 0"/><path d="M8.6 16.4l.6.6M14.6 16.6l1-1"/></svg>';

/** Seçilen harita büyüklüğü bu tarayıcıda hatırlanır. */
const SIZE_KEY = 'warsim.mapSize';

/** Son seçilen ülke (erken erişim): ülke penceresi onunla açılır, öğreticinin başlattığı harekât da onu alır. */
const NATION_KEY = 'warsim.ulke';

function savedNation(): NationId {
  try {
    const v = localStorage.getItem(NATION_KEY);
    if (nationOf(v)) return v as NationId;
  } catch {
    /* yok say */
  }
  return NATIONS[0].id;
}

/** Oyuncunun seçtiği harita büyüklüğü (main.ts açılışta da bu büyüklükte yükler: ilk harekât beklemeden başlar). */
export function savedSize(): number {
  try {
    const v = Number(localStorage.getItem(SIZE_KEY));
    if ((MAP_SIZES as readonly number[]).includes(v)) return v;
  } catch {
    /* depolama kapalı */
  }
  return MAP_SIZE_DEFAULT;
}

/** Oyuncu üssünden en yakın düşman üssü (km): atılan dizilişte (yüklü haritanın ölçeğinde). */
function nearestEnemyKm(sites: SiteDef[]): number {
  const d = sites.slice(1).map((o) => Math.hypot(o.x - sites[0].x, o.z - sites[0].z));
  return Math.round(Math.min(...d) / 5000) * 5;
}

/** Diziliş henüz atılmadıysa: haritanın sabit yerlerinde en yakın rakip uzaklıklarının ortalaması (km; rastgele yerler buna yakın). */
function meanNearestKm(mapId: string, enemies: number, size: number): number {
  const k = size / MAP_BASE;
  const s = mapById(mapId).sites.slice(0, enemies + 1);
  const near = s.map((a, i) => Math.min(...s.filter((_, j) => j !== i).map((b) => Math.hypot(a.x - b.x, a.z - b.z) * k)));
  return Math.round(near.reduce((p, q) => p + q, 0) / near.length / 5000) * 5;
}

/**
 * Küçük harita: seçili haritanın önizlemesi üstünde tarafların ana üs yerleri (atılan rastgele diziliş; size: dizilişin
 * atıldığı büyüklük). Diziliş yoksa yalnız harita.
 */
function siteMap(mapId: string, sites: SiteDef[] | null, size: number, pick = false): string {
  const S = 150;
  // Yerler her büyüklükte aynı oranda: taban ölçekte çizilir
  const k = (S / MAP_BASE) * (MAP_BASE / size);
  const def = mapById(mapId);
  const dots = (sites ?? []).map((site, i) => {
    const t = TEAM_SITES[i];
    const x = S / 2 + site.x * k;
    const y = S / 2 + site.z * k;
    // Yalnız oyuncu yazılır (düşmanların adları renkli çiplerde)
    return `<g><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${i === 0 ? 7 : 5.5}" fill="${t.color}" stroke="#fff" stroke-width="2"/>
      ${i === 0 ? `<text x="${x.toFixed(1)}" y="${(y + (y > S / 2 ? -11 : 18)).toFixed(1)}" text-anchor="middle">${L('Sen', 'You')}</text>` : ''}</g>`;
  }).join('');
  const tip = pick ? ` title="${L('Üssünün yerini seçmek için dokun', 'Tap to choose where your base starts')}"` : '';
  return `<div class="mm-map${pick ? ' pick' : ''}"${tip}><img src="${mapPreview(def, 150)}" alt=""><svg viewBox="0 0 ${S} ${S}" aria-hidden="true">${dots}</svg></div>`;
}

/** Basic sandbox modu: hazır başlangıç paraları ve anında bitebilecek işler. */
const SB_MONEY = [100000, 500000, 1000000, 10000000];
const SB_FAST: [keyof Sandbox, string, string][] = [['build', 'İnşaat', 'Build'], ['research', 'Araştırma', 'Research'], ['produce', 'Üretim', 'Production']];
const fmtKr = (v: number): string => v.toLocaleString(LANG === 'en' ? 'en-US' : 'tr-TR');

export class MainMenu {
  isOpen = false;
  private el = $('mainmenu');
  private enemies = 2;
  private mapId = terrainMap.id;
  private size = savedSize();
  private name = '';
  private tab: Tab = 'new';
  private error = '';
  private notice = '';
  /** Önizlemedeki rastgele başlangıç dizilişi (oyun başlarken aynısı kullanılır). */
  private layout: (StartLayout & { enemies: number; at: { x: number; z: number } | null }) | null = null;
  /**
   * Basic sandbox mode (yalnız erken erişim, 2026-12-03 kullanıcı isteği): başlangıç parası ve haritaya dokunarak seçilen
   * ana üs yeri; inşaat, araştırma ve üretim sürelerini kaldıran anahtarlar oyunda (duraklatma menüsü). Yalnız oyuncuyu etkiler.
   */
  private sandbox = false;
  private sbMoney = 100000;
  private sbAt: { x: number; z: number } | null = null;
  /** Sandbox ayar penceresi açık mı ("Oyuna başla"nın altındaki düğmeden). */
  private sbOpen = false;
  /** Harekât başında anında bitecek işler (oyunda duraklatma menüsünden de değişir). */
  private sbFast: Sandbox = { build: false, research: false, produce: false };
  /** Sandbox'ta botların ülkeleri (1. bot ilk; boş olan rastgele; campaign.ts `bots`). */
  private sbBots: (NationId | null)[] = Array.from({ length: MAX_ENEMIES }, () => null);
  /**
   * Ülke seçimi (yalnız erken erişim, 2026-12-08 kullanıcı isteği): "Oyuna başla" önce ülke kartlarını açar; seçilen ülkenin
   * başlangıç uçakları, araştırma panosu ve üretim listesi (nations.ts). Öğreticinin konu listesinden başlayan harekât son seçimi alır.
   */
  private natOpen = false;
  /** Ülke kartlarında "ile başla"ya basıldı: sıradaki başlatma sormadan geçer (harekât kurulunca sıfırlanır). */
  private natPicked = false;
  /** Öğreticiden (konu ya da tur) gelen başlatma: ülke seçilince sürer, kartlar kapatılırsa öğretici durur. */
  private natThen: (() => void) | null = null;
  private nation: NationId = savedNation();
  private slicing = false;
  readonly saves: SavesPanel;
  readonly board: LeaderboardPanel;

  constructor(private readonly game: Game) {
    if (EARLY) document.title = `WarSimBox · ${L('Erken erişim', 'Early access')}`;
    // Oyuna girerken tam ekran (tıklama anında istenmeli)
    this.saves = new SavesPanel((id) => {
      const m = this.saves.list.find((x) => x.id === id);
      const go = () => {
        enterFullscreen();
        void this.game.loadSave(id);
      };
      // Eski yerdeki kayıt (yüklenir, üstüne kaydedilmez): ayrı uyarı, oyunun son hâlinin nereye yazılacağını da söyler
      if (m && isOldSlot(m, saveSlotCount())) this.game.openSaveFrom(this.saves.list, m, go);
      else if (m && this.noAutoSlot(m.playerName)) this.warnNoAutoSlot(m.playerName, L('Otomatik kayıtsız devam et', 'Continue without autosave'), go);
      else go();
    }, () => this.render());
    this.board = new LeaderboardPanel(() => this.render());
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('input', (e) => {
      const t = e.target as HTMLInputElement;
      if (t.name === 'sbbot') {
        const i = Number(t.dataset.i);
        if (i >= 0 && i < MAX_ENEMIES) this.sbBots[i] = nationOf(t.value)?.id ?? null;
        this.render();
        return;
      }
      if (t.name === 'sbmoney') {
        const v = Math.round(Number(t.value));
        if (Number.isFinite(v)) this.sbMoney = Math.min(Math.max(v, 0), 100_000_000);
        return;
      }
      if (t.name === 'cmd') {
        this.name = t.value;
        if (this.error) {
          this.error = '';
          this.el.querySelector('.mm-err')?.remove();
        }
      }
    });
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && (e.target as HTMLElement).matches('input[name="cmd"]')) this.start();
      if (e.key === 'Escape' && (this.sbOpen || this.natOpen)) {
        e.stopPropagation();
        this.back();
      }
    });
  }

  /** Açık menüye kısa bildirim (ör. katkı puanı arttı). */
  note(text: string): void {
    this.notice = text;
    if (this.isOpen) this.render();
  }

  open(notice = ''): void {
    this.isOpen = true;
    // Arka plandaki harita (son oynanan) seçili gelsin
    this.mapId = terrainMap.id;
    this.notice = notice;
    this.restoreDraft();
    this.el.classList.remove('hidden');
    const acc = currentAccount();
    if (!this.name && acc) this.name = acc.name;
    if (!acc && this.tab === 'saves') this.tab = 'new';
    this.render();
    void this.saves.refresh(acc?.key ?? null);
    focusField(this.el.querySelector<HTMLInputElement>('input[name="cmd"]'));
  }

  close(): void {
    this.isOpen = false;
    this.el.classList.add('hidden');
  }

  /** Dil değişiminden önce yazılan ad, düşman sayısı ve harita (bir kez okunur). */
  private restoreDraft(): void {
    try {
      const raw = sessionStorage.getItem(DRAFT);
      if (!raw) return;
      sessionStorage.removeItem(DRAFT);
      const d = JSON.parse(raw) as Draft;
      this.name = d.name || this.name;
      if (d.enemies >= 1 && d.enemies <= MAX_ENEMIES) this.enemies = d.enemies;
      if (d.size && (MAP_SIZES as readonly number[]).includes(d.size)) this.size = d.size;
      if (MAPS.some((m) => m.id === d.mapId)) this.mapId = d.mapId;
      // Arka plan taslağın haritası ve büyüklüğüyle yeniden kurulur (başlangıç yerleri yalnız yüklü haritada atılır)
      if (terrainMap.key !== mapKey(this.mapId, this.size)) this.game.previewMap(this.mapId, this.size);
    } catch {
      /* bozuk taslak: yok say */
    }
  }

  /** Dil düğmesi: koyu yarı öbür yana kayar, eğlenceli geçiş ekranı, sonra sayfa yeni dille açılır. */
  private switchLang(btn: HTMLElement): void {
    const next = LANG === 'tr' ? 'en' : 'tr';
    btn.classList.remove('tr', 'en');
    btn.classList.add(next);
    btn.setAttribute('disabled', '');
    saveLang(next);
    try {
      sessionStorage.setItem(DRAFT, JSON.stringify({ name: this.name, enemies: this.enemies, mapId: this.mapId, size: this.size } satisfies Draft));
    } catch {
      /* taslak kaydedilemezse yalnız dil değişir */
    }
    playLangSwap(next, () => this.game.leavePage(() => location.reload()));
  }

  /** "Oyuna başla": ad geçerliyse öğretici sorulur (sorulmayacaksa oyun hemen başlar). */
  private start(): void {
    if (this.game.tutorial.busy || this.gated() || !this.validName()) return;
    // Kilitli haritada öğretici sorulmaz: önce erken erişim penceresi
    if (this.locked()) {
      this.game.showEarlyAccess(mapById(this.mapId).name);
      return;
    }
    // Önce ülke kartları; ülke seçilince öğretici sorusu ya da oyun
    this.natThen = null;
    this.natOpen = true;
    this.render();
  }

  /** Ülke seçildi: öğretici sorulur, sorulmayacaksa oyun hemen başlar. */
  private proceed(): void {
    if (!this.game.tutorial.ask()) this.launch();
  }

  /** Geri tuşu ve Esc: ana menünün üstündeki pencere (ülke seçimi, sandbox ayarları) kapanır. Kapandıysa true. */
  back(): boolean {
    if (!this.natOpen && !this.sbOpen) return false;
    if (this.natOpen) this.closeNat();
    else this.sbOpen = false;
    this.render();
    return true;
  }

  /** Ülke kartları seçimsiz kapandı: öğreticinin beklettiği başlatma da düşer. */
  private closeNat(): void {
    this.natOpen = false;
    if (this.natThen) {
      this.natThen = null;
      this.game.tutorial.cancelLaunch();
    }
  }

  /** Ülke kartlarında seçim: pencere yeniden çizilmeden işaret ve düğme değişir (kartın geçişi kesilmesin). */
  private pickNation(id: NationId): void {
    const n = nationOf(id);
    if (!n) return;
    this.nation = id;
    try {
      localStorage.setItem(NATION_KEY, id);
    } catch {
      /* yalnız bu oturum */
    }
    for (const c of this.el.querySelectorAll<HTMLElement>('.np-c')) {
      const on = c.dataset.v === id;
      c.classList.toggle('sel', on);
      c.setAttribute('aria-pressed', String(on));
    }
    const go = this.el.querySelector<HTMLElement>('[data-mm="natgo"]');
    const name = originName(n.origin);
    if (go) go.textContent = L(`${name} ile başla`, `Start as ${name}`);
  }

  /** Erken erişim sunucusu ve hesapta 3. seviye yok (misafir de): menü yalnız kapıyı gösterir. */
  private gated(): boolean {
    return EARLY && !earlyAccess(accountTier());
  }

  /**
   * Erken erişim sunucusuna geç (3. seviye, ana oyun): sunucu aynı hesaba yeni bir oturum açar, erken erişim yeni sekmede o
   * oturumla açılır (#oturum=…; edition.ts). Sekme dokunuşun içinde açılır (açılır pencere engeli), adresi oturum gelince verilir.
   */
  private async openEarly(btn: HTMLButtonElement): Promise<void> {
    const tab = window.open('', '_blank');
    btn.disabled = true;
    try {
      const r = await api<{ token: string }>('POST', '/session/fork');
      const url = `${EARLY_URL}#oturum=${r.token}`;
      if (tab) {
        tab.opener = null;
        tab.location.href = url;
      } else this.game.leavePage(() => location.assign(url));
    } catch (e) {
      tab?.close();
      this.notice = e instanceof ApiError ? e.message : L('Erken erişim açılamadı; biraz sonra tekrar dene', 'Could not open early access; try again later');
      this.render();
    } finally {
      btn.disabled = false;
    }
  }

  /** Erken erişimin kapısı: ne olduğu, kime açık; misafire giriş, 3. seviyesi olmayana ana oyuna dönüş. */
  private gateHtml(acc: Account | null): string {
    const action = acc
      ? `<p class="mm-gate-who">${L(`<b>${esc(acc.name)}</b> hesabında 3. seviye destekçi paketi yok. Paketi ana oyunda Destekçi paketi düğmesinden alabilirsin.`, `The <b>${esc(acc.name)}</b> account has no level 3 supporter pack. You can get it in the main game with the Supporter pack button.`)}</p>`
      : authToken()
        ? `<p class="mm-gate-who">${L('Hesabın denetleniyor…', 'Checking your account…')}</p>`
        : `<button class="primary" data-mm="login">${L('Giriş yap', 'Log in')}</button>`;
    return `<div class="mm-gate">
      <div class="mm-label">${L('Erken erişim sunucusu', 'Early access server')}</div>
      <p>${L('Burada yapım aşamasındaki haritalar ve özellikler oynanır. Sunucu 3. seviye destekçilere açık.', 'Maps and features still in development are played here. The server is open to level 3 supporters.')}</p>
      <ul>
        <li>${L('Kayıtların ana oyundaki kayıtlarından ayrı tutulur.', 'Your saves are kept apart from your main game saves.')}</li>
        <li>${L('Burada oynanan harekâtlar skor tablosuna sayılmaz.', 'Campaigns played here do not count towards the scores.')}</li>
        <li>${L('Özellikler bitmemiş olabilir; hata görürsen geri bildirimle yaz.', 'Features may be unfinished; if you see a bug, send feedback.')}</li>
      </ul>
      <div class="mm-gate-acts">${action}<button data-mm="main">${L('Ana oyuna dön', 'Back to the main game')}</button></div>
    </div>`;
  }

  /** Seçili harita yapım aşamasında ve hesapta erken erişim yok. */
  private locked(): boolean {
    // Geliştirme sunucusunda (npm run dev) kilit yok: yerelde deneme için; derlemede bu yol yoktur
    return !!mapById(this.mapId).earlyAccess && !import.meta.env.DEV && !earlyAccess(accountTier());
  }

  /**
   * Komutanın adı: hesabı açık oyuncuda hesabın adı (2026-12-03 kullanıcı kararı: ad alanı yalnız misafire), misafirde
   * yazılan ad.
   */
  private commander(): string {
    return currentAccount()?.name ?? cleanName(this.name);
  }

  /** Komutan adı geçerli mi; değilse hata yazılır ve alana odaklanılır. Hesabı açık oyuncuda hep geçerli (hesabın adı). */
  validName(): boolean {
    if (currentAccount()) return true;
    const err = nameError(this.name);
    if (!err) return true;
    this.error = `${L('Komutan adı', 'Commander name')}: ${lower(err)}`;
    this.render();
    focusField(this.el.querySelector<HTMLInputElement>('input[name="cmd"]'));
    return false;
  }

  /**
   * Harekâtı başlat (öğretici penceresi ya da ana menü bölümü bitince). Ad geçersizse false. Otomatik kayıt için boş yer
   * yoksa önce söylenir (force: oyuncu yine de başlattı). started: harekât kurulunca (öğreticinin konusu; kayıt yeri
   * uyarısından sonra başlatılırsa da çalışır).
   */
  launch(force = false, started?: () => void): boolean {
    if (!this.validName()) return false;
    // Yapım aşamasındaki harita: yalnız 3. seviye destekçi (erken erişim) başlatır
    if (this.locked()) {
      this.game.showEarlyAccess(mapById(this.mapId).name);
      return false;
    }
    // Her yeni harekât ülke seçerek başlar: öğreticiden doğrudan gelinirse önce ülke kartları (seçilince buradan sürer)
    if (!this.natPicked) {
      this.natThen = () => this.launch(force, started);
      this.natOpen = true;
      this.render();
      return true;
    }
    const name = this.commander();
    if (!force && this.noAutoSlot(name)) {
      this.warnNoAutoSlot(name, L('Otomatik kayıtsız başla', 'Start without autosave'), () => this.launch(true, started));
      return false;
    }
    enterFullscreen();
    // Önizlemede gösterilen diziliş; uymuyorsa (harita başka büyüklükte yüklü) oyun başlarken atılır
    const lay = this.currentLayout();
    this.game.newCampaign(name, this.enemies, this.mapId, this.size, lay ?? undefined, this.sandboxOn() ? { money: this.sbMoney, ...this.sbFast } : undefined, this.nation, this.sandboxOn() ? this.sbBots.slice(0, this.enemies) : undefined);
    this.layout = null;
    this.natPicked = false;
    started?.();
    return true;
  }

  /** Hesapta bu adlı oyunun otomatik kaydı için yer yok mu (liste henüz gelmediyse sorulmaz; oyunda ayrıca bakılır). */
  private noAutoSlot(playerName: string): boolean {
    return !!currentAccount() && !this.saves.loading && autoSlotFor(this.saves.list, playerName, saveSlotCount(), saveKeepCount()) === null;
  }

  private warnNoAutoSlot(playerName: string, goLabel: string, go: () => void): void {
    const n = saveSlotCount();
    this.game.modals.openNotice(
      L('Otomatik kayıt için boş yer yok', 'No free slot for autosave'),
      `<p>${L(
        `${n} kayıt yerinin hepsi dolu ve hiçbiri <b>${esc(playerName)}</b> oyununun otomatik kaydı değil. Böyle başlarsan oyun otomatik kaydedilmez.`,
        `All ${n} save slots are full and none of them holds the autosave of <b>${esc(playerName)}</b>. If you start like this, the game will not autosave.`,
      )}</p>
      <p>${L(
        'Kayıtlar\'dan birini silersen otomatik kayıt kendiliğinden başlar; oyunun içinden de silebilirsin (Menü → Kayıtlar).',
        'Delete one in Saves and autosave starts by itself; you can also do that during the game (Menu → Saves).',
      )}</p>`,
      [
        { label: L('Kayıtları aç', 'Open saves'), primary: true, run: () => this.openSaves() },
        { label: goLabel, run: go },
      ],
    );
  }

  /**
   * Gösterilen başlangıç dizilişi (rastgele ana üs yerleri). Seçili harita bu büyüklükte yüklü değilse null (oyun
   * başlarken atılır). Uygun nokta havuzu henüz kurulmadıysa dilimler hâlinde kurulur, bitince önizleme yenilenir.
   */
  private sandboxOn(): boolean {
    return EARLY && this.sandbox;
  }

  private currentLayout(): (StartLayout & { enemies: number }) | null {
    const key = mapKey(this.mapId, this.size);
    if (terrainMap.key !== key) return null;
    const at = this.sandboxOn() ? this.sbAt : null;
    if (this.layout?.key === key && this.layout.enemies === this.enemies && this.layout.at === at) return this.layout;
    if (startSitesReady()) {
      const sites = rollStartSites(this.enemies + 1, Math.random, at ?? undefined);
      this.layout = sites ? { key, enemies: this.enemies, sites, at } : null;
      return this.layout;
    }
    if (!this.slicing) {
      this.slicing = true;
      const step = () => {
        if (terrainMap.key !== key || buildStartSitePool(8)) {
          this.slicing = false;
          this.refreshLayout();
          return;
        }
        setTimeout(step, 0);
      };
      setTimeout(step, 0);
    }
    return null;
  }

  /** Erken erişim: "Oyuna başla"nın altında basic sandbox modu düğmesi (durumunu da söyler), dokununca ayar penceresi. */
  private sandboxBtn(): string {
    const fast = SB_FAST.filter(([k]) => this.sbFast[k]).map(([, tr, en]) => lower(L(tr, en)));
    const state = this.sandbox
      ? [L('Açık', 'On'), `${fmtKr(this.sbMoney)} kr`, this.sbAt ? L('üs yeri seçildi', 'base position set') : '', fast.length ? `${L('anında', 'instant')}: ${fast.join(', ')}` : '',
        this.sbBots.slice(0, this.enemies).some(Boolean) ? L('bot ülkeleri seçildi', 'bot nations set') : ''].filter(Boolean).join(' · ')
      : L('Kapalı · başlangıç parası, üs yeri, süreler, bot ülkeleri', 'Off · starting money, base position, timers, bot nations');
    return `<button class="mm-erken mm-sbbtn${this.sandbox ? ' on' : ''}" data-mm="sbopen"><span><b>${L('Basic sandbox modu', 'Basic sandbox mode')}</b><small>${state}</small></span><i aria-hidden="true">⚙</i></button>`;
  }

  /**
   * Basic sandbox modu penceresi: aç/kapa; açıkken solda başlangıç parası (hazır tutarlar) ve anında bitecek işler, sağda üs
   * yeri haritası; altta Oyuna başla.
   */
  private sandboxPop(): string {
    const seg = `<div class="seg mm-mode"><button class="${this.sandbox ? '' : 'active'}" data-mm="sbmode" data-v="0">${L('Kapalı', 'Off')}</button><button class="${this.sandbox ? 'active' : ''}" data-mm="sbmode" data-v="1">${L('Açık', 'On')}</button></div>`;
    const foot = `<div class="mm-sbfoot"><button data-mm="sbclose">${L('Tamam', 'Done')}</button><button class="primary" data-mm="start">${L('Oyuna başla', 'Start game')}</button></div>`;
    const head = `<div class="mm-sbhead"><h3>${L('Basic sandbox modu', 'Basic sandbox mode')}</h3>${seg}<button class="icon" data-mm="sbclose" title="${L('Kapat', 'Close')}">×</button></div>`;
    if (!this.sandbox) {
      return `<div class="mm-sbpop" data-mm="sbclose"><div class="mm-sbcard">${head}
        <p class="muted small">${L(
          'Açınca harekâta istediğin parayla ve haritada seçtiğin yerde başlarsın; inşaat, araştırma ve üretim anında bitebilir, hangi botun hangi ülkeyle oynayacağını da seçersin. Botlar normal oynar.',
          'When on, you start the campaign with the money you choose at the place you pick on the map; build, research and production can finish instantly, and you choose which nation each bot plays. Bots play normally.',
        )}</p>${foot}</div></div>`;
    }
    const presets = SB_MONEY.map((v) => `<button class="${v === this.sbMoney ? 'active' : ''}" data-mm="sbmoney" data-v="${v}">${fmtKr(v)}</button>`).join('');
    const toggles = SB_FAST.map(([k, tr, en]) => `<button class="${this.sbFast[k] ? 'on' : ''}" data-mm="sbfast" data-v="${k}" aria-pressed="${this.sbFast[k]}">${L(tr, en)}<small>${this.sbFast[k] ? L('anında', 'instant') : L('normal', 'normal')}</small></button>`).join('');
    return `<div class="mm-sbpop" data-mm="sbclose"><div class="mm-sbcard">${head}
      <div class="mm-sbcols">
        <div class="mm-sbleft">
          <label class="mm-label" for="mm-sbmoney">${L('Başlangıç parası', 'Starting money')}</label>
          <div class="mm-sb"><input id="mm-sbmoney" name="sbmoney" type="number" inputmode="numeric" min="0" max="100000000" step="1000" value="${this.sbMoney}"><span>kr</span></div>
          <div class="mm-sbchips">${presets}</div>
          <div class="mm-label">${L('Süreler', 'Timers')}</div>
          <div class="pm-sb-row">${toggles}</div>
          <p class="muted small">${L('Oyunda Menü’den de değiştirirsin. Botlar normal oynar.', 'You can change these in game from the Menu too. Bots play normally.')}</p>
          <div class="mm-label">${L('Botların ülkesi', 'Bot nations')}</div>
          <div class="mm-sbbots">${this.botRows()}</div>
        </div>
        <div class="mm-sbright">
          <div class="mm-label">${L('Üs yeri', 'Base position')}</div>
          ${siteMap(this.mapId, this.currentLayout()?.sites ?? null, this.size, true)}
          <p class="muted small">${this.sbAt ? L('Seçildi; değiştirmek için yeniden dokun.', 'Set; tap again to move it.') : L('Haritaya dokun (yoksa rastgele).', 'Tap the map (random otherwise).')}</p>
        </div>
      </div>${foot}
    </div></div>`;
  }

  /** Sandbox penceresinde bot başına ülke seçimi (renk, ad, seçim kutusu; "Rastgele" önce ve öteki botlardan farklı ülke alır). */
  private botRows(): string {
    const opts = (sel: NationId | null) => [`<option value=""${sel ? '' : ' selected'}>${L('Rastgele', 'Random')}</option>`,
      ...NATIONS.map((n) => `<option value="${n.id}"${n.id === sel ? ' selected' : ''}>${esc(originName(n.origin))}</option>`)].join('');
    return TEAM_SITES.slice(1, this.enemies + 1).map((t, i) => `<label class="mm-sbbot"><i style="background:${t.color}"></i><span>${esc(t.name)}</span>
      <select name="sbbot" data-i="${i}" aria-label="${esc(L(`${t.name} botunun ülkesi`, `${t.name} bot's nation`))}">${opts(this.sbBots[i])}</select></label>`).join('');
  }

  /** "En yakın düşman üssü" satırı ve "Yeni yerler" düğmesi. */
  private nearHtml(): string {
    const lay = this.currentLayout();
    if (!lay) {
      return `<span class="muted small mm-near">${L('Başlangıç yerleri rastgele; en yakın düşman ortalama', 'Random start positions; nearest enemy on average')} ≈ ${meanNearestKm(this.mapId, this.enemies, this.size)} km</span>`;
    }
    return `<span class="muted small mm-near">${L('En yakın düşman üssü', 'Nearest enemy base')} ≈ ${nearestEnemyKm(lay.sites)} km
      <button class="mini" data-mm="reroll" title="${L('Üslerin başlangıç yerlerini yeniden seç', 'Pick new start positions for the bases')}">↻ ${L('Yeni yerler', 'New positions')}</button></span>`;
  }

  /** Yalnız harita önizlemesi ve uzaklık satırı yenilenir (yazılan komutan adı ve odak bozulmasın). */
  refreshLayout(): void {
    if (!this.isOpen) return;
    for (const map of this.el.querySelectorAll('.mm-map')) map.outerHTML = siteMap(this.mapId, this.currentLayout()?.sites ?? null, this.size, map.classList.contains('pick'));
    const near = this.el.querySelector('.mm-near');
    if (near) near.outerHTML = this.nearHtml();
  }

  /** Kayıtlar sekmesi (fazla kayıt ve yer uyarılarından). */
  openSaves(): void {
    const acc = currentAccount();
    if (!acc) return;
    this.tab = 'saves';
    this.render();
    void this.saves.refresh(acc.key);
  }

  /** Giriş ya da yeni hesap sonrası: ileti, kayıt listesi ve skorlar yenilenir. */
  loggedIn(a: Account, created: boolean): void {
    if (!cleanName(this.name)) this.name = a.name;
    this.notice = created
      ? L(`Hesap açıldı: ${a.name}. Kayıtların bulutta saklanır.`, `Account created: ${a.name}. Your saves are kept in the cloud.`)
      : L(`Tekrar hoş geldin, ${a.name}.`, `Welcome back, ${a.name}.`);
    this.render();
    void this.saves.refresh(a.key);
    void this.board.refresh(true);
    // Fazla kayıt uyarısı her girişte
    void this.game.checkSaveCleanup();
  }

  /** Skor görünürlüğü değişti: tablo eski kalmasın. */
  scoresChanged(): void {
    this.board.invalidate();
    if (this.isOpen && this.tab === 'scores') void this.board.refresh(true);
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    const acc = currentAccount();
    if (this.saves.handle(t, acc?.key ?? null)) return;
    if (this.board.handle(t)) return;
    const pick = t.closest<HTMLElement>('.mm-map.pick');
    if (pick && e instanceof MouseEvent) {
      // Önizleme haritası bu büyüklüğün tamamını gösterir (merkez 0,0)
      const r = pick.getBoundingClientRect();
      this.sbAt = { x: ((e.clientX - r.left) / r.width - 0.5) * this.size, z: ((e.clientY - r.top) / r.height - 0.5) * this.size };
      this.render();
      return;
    }
    const b = t.closest<HTMLElement>('[data-mm]');
    if (!b) return;
    switch (b.dataset.mm) {
      case 'sbopen':
        this.sbOpen = true;
        this.render();
        return;
      case 'sbclose':
        // Arka plan da sbclose taşır: yalnız doğrudan ona (ya da kapat düğmelerine) dokunulunca
        if (b.classList.contains('mm-sbpop') && t !== b) return;
        this.sbOpen = false;
        this.render();
        return;
      case 'sbmoney':
        this.sbMoney = Number(b.dataset.v);
        this.render();
        return;
      case 'sbfast': {
        const k = b.dataset.v as keyof Sandbox;
        this.sbFast[k] = !this.sbFast[k];
        this.render();
        return;
      }
      case 'sbmode':
        this.sandbox = b.dataset.v === '1';
        this.layout = null;
        this.render();
        return;
      case 'start':
        // Sandbox penceresinden: önce pencere kapanır (öğretici sorusu ya da kayıt yeri uyarısı arkasında kalmasın)
        if (this.sbOpen) {
          this.sbOpen = false;
          this.render();
        }
        this.start();
        return;
      case 'nat':
        this.pickNation(b.dataset.v as NationId);
        return;
      case 'natclose':
        // Arka plan da natclose taşır: yalnız doğrudan ona (ya da kapat düğmelerine) dokunulunca
        if (b.classList.contains('np-pop') && t !== b) return;
        this.closeNat();
        this.render();
        return;
      case 'natgo': {
        const then = this.natThen;
        this.natThen = null;
        this.natOpen = false;
        this.natPicked = true;
        this.render();
        if (then) then();
        else this.proceed();
        return;
      }
      case 'tutorial':
        if (!this.game.tutorial.busy && !this.gated()) this.game.tutorial.openTopics();
        return;
      case 'early':
        if (earlyAccess(accountTier())) void this.openEarly(b as HTMLButtonElement);
        else this.earlyLocked();
        return;
      case 'welcome':
        this.earlyWelcome(true);
        return;
      case 'main':
        this.game.leavePage(() => location.assign(MAIN_URL));
        return;
      case 'enemies':
        this.enemies = Number(b.dataset.v);
        this.render();
        return;
      case 'reroll':
        this.layout = null;
        this.refreshLayout();
        return;
      case 'map':
        if (b.dataset.v === this.mapId) return;
        this.mapId = b.dataset.v!;
        this.sbAt = null;
        this.render();
        // Arka plan da seçilen haritaya geçer
        this.game.previewMap(this.mapId, this.size);
        return;
      case 'size':
        // Arka plan bu büyüklükte yeniden kurulur (işçilerde, birkaç saniye): başlangıç yerleri ve "Yeni yerler" yalnız yüklü
        // haritada atılabiliyordu, varsayılan dışındaki büyüklüklerde görünmüyordu
        if (Number(b.dataset.v) === this.size) return;
        this.size = Number(b.dataset.v);
        try {
          localStorage.setItem(SIZE_KEY, String(this.size));
        } catch {
          /* yalnız bu oturum */
        }
        this.layout = null;
        this.sbAt = null;
        this.render();
        this.game.previewMap(this.mapId, this.size);
        return;
      case 'tab':
        this.tab = b.dataset.v as Tab;
        this.render();
        if (this.tab === 'saves') void this.saves.refresh(acc?.key ?? null);
        // Oyundan dönünce yeni skor hemen görünsün: sekmeye her geçişte yeniden
        if (this.tab === 'scores') void this.board.refresh(true);
        return;
      case 'login':
        this.game.login.open((a, created) => this.loggedIn(a, created));
        return;
      case 'claim': {
        // Eski (şifresiz) hesabın sahibi: şifre belirler, bu tarayıcıdaki kayıtları yeni hesaba geçer
        const old = legacyAccountName() ?? '';
        this.game.login.open((a, created) => this.loggedIn(a, created), {
          mode: 'register', name: old,
          note: L(
            `Hesaplar artık şifreli. "${old}" için bir şifre belirle; bu cihazdaki kayıtların hesabına taşınır. Ad başkasınca alınmışsa başka bir ad seç, kayıtların yine taşınır.`,
            `Accounts now have passwords. Set a password for "${old}"; the saves on this device move to your account. If the name is taken, pick another one and your saves still move over.`,
          ),
        });
        return;
      }
      case 'newsite':
        this.game.leavePage(() => location.assign(NEW_SITE));
        return;
      case 'profile':
        void this.game.profile.open();
        return;
      case 'support':
        this.game.support.open();
        return;
      case 'news':
        this.game.news.open();
        return;
      case 'giftbox':
        if (EARLY && !this.gated()) {
          this.game.customize.nation = this.nation;
          this.game.giftBox.open(this.nation);
        }
        return;
      case 'customize':
        if (EARLY && !this.gated()) this.game.customize.open(this.nation);
        return;
      case 'feedback':
        this.game.feedback.open();
        return;
      case 'fullscreen':
        toggleFullscreen();
        return;
      case 'lang':
        this.switchLang(b);
        return;
      case 'logout':
        logout();
        if (this.tab === 'saves') this.tab = 'new';
        this.notice = L('Çıkış yapıldı. Misafir oyunlar kaydedilmez.', 'Logged out. Guest games are not saved.');
        this.saves.list = [];
        this.render();
        return;
    }
  }

  /** Test pilotu indiriminin bittiği an ana menü yeniden çizilir (düğmedeki indirim işareti kalkar). */
  private dealTimer = 0;

  render(): void {
    if (!this.isOpen) return;
    const acc = currentAccount();
    // Test pilotu indirimi (yalnız işaretli hesapta): destekçi paketi düğmesinde %20 işareti, süre bitince kalkar
    const dealUntil = SUPPORT_ON ? testerUntil(acc) : 0;
    clearTimeout(this.dealTimer);
    if (dealUntil) this.dealTimer = window.setTimeout(() => this.render(), dealUntil - Date.now() + 500);
    const deal = dealUntil && accountTier(acc) < 3 ? `<em class="sp-off">${L('%20', '20%')}</em>` : '';
    const fs = fullscreenSupported()
      ? `<button class="mm-login" data-mm="fullscreen" title="${L('Tam ekran', 'Fullscreen')}">${isFullscreen() ? L('Tam ekrandan çık', 'Exit fullscreen') : `⛶ ${L('Tam ekran', 'Fullscreen')}`}</button>`
      : '';
    // Dil: iki yarım (EN | TR), seçili dilin yarısı koyu; üst çubuktaki düğmelerin en solunda
    const lang = `<button class="mm-login mm-lang ${LANG}" data-mm="lang" title="${L('Dil: Türkçe (İngilizceye geç)', 'Language: English (switch to Turkish)')}"
      aria-label="${L('Dili değiştir', 'Change language')}"><span class="en">EN</span><span class="tr">TR</span></button><button class="mm-login tut-btn" data-mm="tutorial"
      title="${L('Öğretici: konu seç', 'Tutorial: pick a topic')}" aria-label="${L('Öğretici', 'Tutorial')}">${TUT_ICON}<span>${L('Öğretici', 'Tutorial')}</span></button>`;
    // Dar ekranda haber kutusu ve sağdaki geri bildirim düğmesi yerine üst çubukta düğme
    // Ansiklopedi gerçek bağlantı (arama motorları düğmeyi değil bağlantıyı izler)
    // Destekçi paketi (Google Play uygulamasında yok): rozeti olana kendi rozeti, olmayana madalya simgesi; telefonda yalnız simge
    const sup = SUPPORT_ON
      ? `<button class="mm-login tut-btn sp-btn" data-mm="support" title="${L('Destekçi paketi', 'Supporter pack')}" aria-label="${L('Destekçi paketi', 'Supporter pack')}">${accountTier(acc) ? badgeSvg(accountTier(acc), '1.25em', isFounder(acc)) : SUPPORT_ICON}<span>${L('Destekçi paketi', 'Supporter pack')}</span>${deal}</button>`
      : '';
    // Erken erişimde ana oyuna dönüş düğmesi; ansiklopedi bağlantısı yalnız ana sitede (telefonda üst çubuk sığsın)
    const back = EARLY ? `<button class="mm-login" data-mm="main">${L('Ana oyun', 'Main game')}</button>` : '';
    // Özelleştirme (erken erişim): geniş ekranda haber kutusunun altında kart, dar ekranda üst çubukta simge
    const custom = EARLY && !this.gated();
    const czBtn = custom ? `<button class="mm-login tut-btn mm-cz-btn" data-mm="customize" title="${L('Özelleştirme: yılbaşı görünümleri', 'Customise: holiday looks')}" aria-label="${L('Özelleştirme', 'Customise')}">${CZ_ICON}<span>${L('Özelleştirme', 'Customise')}</span></button>`
      + `<button class="mm-login tut-btn mm-cz-btn mm-gb-btn" data-mm="giftbox" title="${L('Yılbaşı ikmal sandığı', 'New Year supply crate')}" aria-label="${L('İkmal sandığı', 'Supply crate')}">${GIFT_ICON}<span>${L('Sandık', 'Crate')}</span></button>` : '';
    const newsBtn = `${lang}${back}${sup}${czBtn}${EARLY ? '' : `<a class="mm-login mm-link" href="${encUrl(LANG === 'en')}">${L('Ansiklopedi', 'Encyclopedia')}</a>`}<button class="mm-login mm-news-btn" data-mm="news">${L('Haberler', 'News')}</button><button class="mm-login mm-fb-btn" data-mm="feedback">${L('Geri bildirim', 'Feedback')}</button>`;
    const top = acc
      ? `<div class="mm-acc">${newsBtn}${fs}<span class="mm-user" role="button" tabindex="0" data-mm="profile" title="${L('Profil', 'Profile')}: ${esc(acc.name)}">${accountTier(acc) ? badgeSvg(accountTier(acc), '1.3em', isFounder(acc)) : acc.tester ? '' : '<i></i>'}${acc.tester ? testerSvg('1.3em') : ''}<b>${esc(acc.name)}</b></span><button class="mini" data-mm="logout">${L('Çıkış yap', 'Log out')}</button></div>`
      : `<div class="mm-acc">${newsBtn}${fs}<button class="mm-login" data-mm="login">${L('Giriş yap', 'Log in')}</button></div>`;
    const foes = TEAM_SITES.slice(1, this.enemies + 1)
      .map((t) => `<span class="mm-foe"><i style="background:${t.color}"></i>${t.name}</span>`).join('');
    const maps = MAPS.map((m) => `<button class="mm-mapcard ${m.id === this.mapId ? 'active' : ''}" data-mm="map" data-v="${m.id}" title="${esc(m.desc)}">
        <img src="${mapPreview(m, 96)}" alt="" width="96" height="96"><span><b>${esc(m.name)}${m.earlyAccess ? ` <i class="mm-early">${L('Erken erişim', 'Early access')}</i>` : ''}</b><small>${esc(m.desc)}</small></span></button>`).join('');
    const enemyBtns = Array.from({ length: MAX_ENEMIES }, (_, i) => i + 1)
      .map((n) => `<button class="${n === this.enemies ? 'active' : ''}" data-mm="enemies" data-v="${n}">${n}</button>`).join('');
    // Sekmeler: herkese yeni harekât ve skorlar; hesapla kayıtlar
    const tab = (v: Tab, label: string) => `<button class="${this.tab === v ? 'active' : ''}" data-mm="tab" data-v="${v}">${label}</button>`;
    const tabs = `<div class="mm-tabs">${tab('new', L('Yeni harekât', 'New campaign'))}
      ${acc ? tab('saves', `${L('Kayıtlar', 'Saves')}${this.saves.list.length ? ` <span class="cnt">${this.saves.list.length}</span>` : ''}`) : ''}
      ${tab('scores', L('Skorlar', 'Scores'))}</div>`;
    const legacy = legacyAccountName();
    const goNew = `<button class="primary mini" data-mm="newsite">${L('warsimbox.com\'a git', 'Go to warsimbox.com')}</button>`;
    // Eski adreste: önce kayıtlar buluta taşınır (şifre belirleyerek), sonra yeni adreste aynı ad ve şifreyle girilir
    const claim = OLD_SITE
      ? legacy
        ? `<div class="mm-note mm-claim"><span>${L(
          `WarSimBox artık <b>warsimbox.com</b> adresinde. Kayıtlarını taşımak için önce burada <b>${esc(legacy)}</b> hesabına şifre belirle, sonra yeni adreste aynı ad ve şifreyle gir.`,
          `WarSimBox has moved to <b>warsimbox.com</b>. To take your saves with you, first set a password for <b>${esc(legacy)}</b> here, then log in at the new address with the same name and password.`,
        )}</span><button class="primary mini" data-mm="claim">${L('Şifre belirle', 'Set password')}</button></div>`
        : `<div class="mm-note mm-claim"><span>${acc
          ? L(`WarSimBox artık <b>warsimbox.com</b> adresinde. Kayıtların bulutta: orada <b>${esc(acc.name)}</b> adı ve şifrenle gir.`,
            `WarSimBox has moved to <b>warsimbox.com</b>. Your saves are in the cloud: log in there as <b>${esc(acc.name)}</b> with your password.`)
          : L('WarSimBox artık <b>warsimbox.com</b> adresinde. Bu adres bir süre sonra kapanacak.',
            'WarSimBox has moved to <b>warsimbox.com</b>. This address will close soon.')}</span>${goNew}</div>`
      : legacy
      ? `<div class="mm-note mm-claim"><span>${L(
        `Hesaplar artık şifreli. Kayıtlarını korumak için <b>${esc(legacy)}</b> hesabına şifre belirle.`,
        `Accounts now have passwords. Set a password for <b>${esc(legacy)}</b> to keep your saves.`,
      )}</span><button class="primary mini" data-mm="claim">${L('Şifre belirle', 'Set password')}</button></div>`
      : '';
    // Erken erişim sunucusuna geçiş (ana oyunda, herkese; 2026-12-03 kullanıcı kararı): "Oyuna başla"nın altında. 3. seviyede yeni
    // sekmede açılır, öbürlerine kısa bilgi ve seviye yükseltme (earlyLocked). Google Play uygulamasında yalnız 3. seviyeye (Play
    // kuralı: uygulama dışı ödemeye yönlendiren tanıtım yok)
    const earlyBtn = !EARLY && !OLD_SITE && (!IN_PLAY_APP || earlyAccess(accountTier()))
      ? `<button class="mm-erken" data-mm="early" title="${L('Yeni sekmede açılır', 'Opens in a new tab')}"><span><b>${L('Erken erişim sunucusu', 'Early access server')}</b><small>${L('Yapım aşamasındaki özellikler · kayıtlar ayrı', 'Features in development · separate saves')}</small></span><i aria-hidden="true">↗</i></button>`
      : '';
    const body = this.tab === 'saves' && acc
      ? `<div class="mm-saves">${this.saves.html()}</div>`
      : this.tab === 'scores'
        ? `<div class="mm-saves">${this.board.html()}</div>`
        : `<div class="mm-body">
        <div class="mm-s-name">
        ${acc
          // Hesabı açık oyuncuda komutan hesabın adıdır: yazı alanı yok
          ? `<div class="mm-label">${L('Komutan', 'Commander')}</div>
        <div class="mm-row">
          <span class="mm-cmdname">${accountTier(acc) ? badgeSvg(accountTier(acc), '1.25em', isFounder(acc)) : ''}${acc.tester ? testerSvg('1.25em') : ''}<b>${esc(acc.name)}</b></span>
          <button class="primary mm-start" data-mm="start">${L('Oyuna başla', 'Start game')}</button>
        </div>${earlyBtn}${EARLY && !this.gated() ? this.sandboxBtn() : ''}`
          : `<label class="mm-label" for="mm-cmd">${L('Komutan adı', 'Commander name')}</label>
        <div class="mm-row">
          <input id="mm-cmd" name="cmd" maxlength="${NAME_MAX}" autocomplete="off" spellcheck="false" placeholder="${L('Adını yaz', 'Enter your name')}" value="${esc(this.name)}">
          <button class="primary mm-start" data-mm="start">${L('Oyuna başla', 'Start game')}</button>
        </div>${earlyBtn}${EARLY && !this.gated() ? this.sandboxBtn() : ''}
        ${this.error ? `<div class="mm-err">${esc(this.error)}</div>` : ''}`}
        </div>
        <div class="mm-sep"></div>
        <div class="mm-s-map">
        <div class="mm-label">${L('Harita', 'Map')}</div>
        <div class="mm-maps">${maps}</div>
        <div class="mm-size">
          <div class="seg">${MAP_SIZES.map((s) => `<button class="${s === this.size ? 'active' : ''}" data-mm="size" data-v="${s}">${mapSizeName(s)}<small>${s / 1000} km</small></button>`).join('')}</div>
          ${this.nearHtml()}
        </div>
        </div>
        <div class="mm-enemy">
          <div>
            <div class="mm-label">${L('Düşman sayısı', 'Enemies')}</div>
            <div class="seg">${enemyBtns}</div>
            <div class="mm-foes">${foes}</div>
            <p class="muted small">${L('Herkes herkese karşı. Her ülke ana hava üssü, uçak fabrikası, 1 maden ocağı ve 4 evle başlar.', 'Free for all. Every country starts with a main airbase, an aircraft factory, 1 mine and 4 houses.')}</p>
          </div>
          ${siteMap(this.mapId, this.currentLayout()?.sites ?? null, this.size)}
        </div>
        <div class="mm-foot"><p>${EARLY ? `${L('Erken erişim: kayıtlar ana oyundan ayrı, skorlar sayılmaz.', 'Early access: saves are separate from the main game, scores are not counted.')} ` : ''}${acc
          ? L(`Oyun <b>${esc(acc.name)}</b> hesabına kaydedilir; her 5 dakikada otomatik kayıt alınır.`, `The game is saved to the <b>${esc(acc.name)}</b> account and autosaved every 5 minutes.`)
          : L('Misafir olarak oynuyorsun: oyun kapanınca ilerleme silinir. Kaydetmek için sağ üstten <b>giriş yap</b>.', 'You are playing as a guest: progress is lost when the game closes. To save, <b>log in</b> at the top right.')}
          <span class="mm-legal"><a href="${legalUrl('privacy', LANG === 'en')}" target="_blank" rel="noopener">${L('Gizlilik', 'Privacy')}</a> · <a href="${legalUrl('kvkk', LANG === 'en')}" target="_blank" rel="noopener">KVKK</a></span></p>${socialLinks()}</div>
        </div>`;
    this.el.innerHTML = `
      <div class="mm-veil"></div>
      <div class="mm-top"><h1 class="mm-brand">WarSimBox${EARLY ? ` <button class="mm-ea" data-mm="welcome" title="${L('Erken erişim hakkında', 'About early access')}">${L('Erken erişim', 'Early access')}</button>` : ''}</h1>${top}</div>
      <div class="mm-news">
        <div class="mm-label">${L('Haberler', 'News')}</div>
        ${newsCard(NEWS[0], `data-mm="news" title="${L('Bütün haberler', 'All news')}"`, true)}
        ${custom ? `<button class="mm-cz" data-mm="customize"><i class="mm-cz-lights" aria-hidden="true"></i><span>${CZ_ICON}<b>${L('Özelleştirme', 'Customise')}</b></span><small>${L('Yılbaşı görünümleri: ışıklar, süsler, kar', 'Holiday looks: lights, ornaments, snow')}</small></button>
          <button class="mm-cz mm-gb" data-mm="giftbox"><i class="mm-gb-ribbon" aria-hidden="true"></i><span>${GIFT_ICON}<b>${L('Yılbaşı ikmal sandığı', 'New Year supply crate')}</b><em>${L('Ücretsiz', 'Free')}</em></span><small>${L('Mağaza: sandık al ve aç, içinden bir yılbaşı görünümü çıksın', 'Shop: get a crate and open it for a holiday look')}</small></button>` : ''}
      </div>
      <button class="mm-fb" data-mm="feedback">${L('Geri bildirim', 'Feedback')}</button>
      <div class="mm-card">${XM_LIGHTS}
        ${this.notice ? `<div class="mm-note">${esc(this.notice)}</div>` : ''}
        ${claim}
        ${this.gated() ? this.gateHtml(acc) : `${tabs}
        ${body}`}
      </div>${EARLY && this.sbOpen && !this.gated() ? this.sandboxPop() : ''}${this.natOpen && !this.gated() ? nationPickHtml(this.nation) : ''}`;
    // Yılbaşı süsü (erken erişim): örtünün üstünde, kartların arkasında kar
    attachSnow(this.el, this.el.querySelector('.mm-veil')?.nextSibling ?? null);
    syncNewsMarks();
    if (EARLY && !this.gated()) this.earlyWelcome(false);
  }

  /** Ana oyunda 3. seviyesi olmayan oyuncu erken erişim satırına dokundu: ne olduğu ve seviye yükseltme (paket açıksa). */
  private earlyLocked(): void {
    const buy = SUPPORT_ON;
    this.game.modals.openNotice(L('Erken erişim sunucusu', 'Early access server'), `<p>${L(
      'Erken erişim sunucusunda yapım aşamasındaki haritaları ve özellikleri herkesten önce oynarsın. Sunucu <b>3. seviye</b> destekçilere açık.',
      'On the early access server you play maps and features in development before everyone else. The server is open to <b>level 3</b> supporters.',
    )}</p>`, buy
      ? [
        { label: L('Seviyeni yükselt', 'Upgrade your level'), primary: true, run: () => this.game.support.open(3) },
        { label: L('Tamam', 'OK'), run: () => undefined },
      ]
      : [{ label: L('Tamam', 'OK'), primary: true, run: () => undefined }]);
  }

  /**
   * Erken erişime hoş geldin (erken sitede, 3. seviye hesapta): teşekkür, kısa uyarılar ve şu an erken erişimde olanlar
   * (edition.ts EARLY_FEATURES). Hesap başına bir kez; listeye yeni madde gelince yeniden, yenisi işaretli. Başlıktaki etiket
   * (force) her zaman açar. Başka pencere açıksa beklenir (sonraki çizimde).
   */
  private earlyWelcome(force: boolean): void {
    const acc = currentAccount();
    if (!acc || (!force && (this.game.modals.isOpen || this.game.tutorial.busy))) return;
    const key = `warsim.erkenHosgeldin.${acc.key}`;
    let seen: string[] | null = null;
    try {
      const raw = localStorage.getItem(key);
      seen = raw ? (JSON.parse(raw) as string[]) : null;
    } catch {
      seen = null;
    }
    const fresh = EARLY_FEATURES.filter((f) => !seen?.includes(f.id));
    if (!force && seen && !fresh.length) return;
    try {
      localStorage.setItem(key, JSON.stringify(EARLY_FEATURES.map((f) => f.id)));
    } catch {
      /* yazılamıyor: bu oturumda bir kez */
    }
    const isNew = (id: string) => seen !== null && fresh.some((f) => f.id === id);
    const list = EARLY_FEATURES.length
      ? `<div class="mm-label">${L('Şu an erken erişimde', 'In early access now')}</div><ul class="ea-list">${EARLY_FEATURES.map((f) => `<li>${isNew(f.id) ? `<i class="ea-new">${L('Yeni', 'New')}</i> ` : ''}${esc(L(f.tr, f.en))}</li>`).join('')}</ul>`
      : '';
    this.game.modals.openNotice(L(`Erken erişime hoş geldin, ${acc.name}`, `Welcome to early access, ${acc.name}`), `<p>${L(
      '3. seviye desteğin için teşekkür ederiz. WarSimBox’ı geliştirmeye devam edebilmemizin en büyük sebebi senin gibi destekçiler.',
      'Thank you for your level 3 support. Supporters like you are the main reason we can keep developing WarSimBox.',
    )}</p><p>${L('Burada yapım aşamasındaki haritaları ve özellikleri herkesten önce oynarsın. Bilmen gerekenler:', 'Here you play maps and features in development before everyone else. Good to know:')}</p><ul>
      <li>${L('Özellikler bitmemiş olabilir: hata, takılma ya da dengesizlik görebilirsin.', 'Features may be unfinished: you may see bugs, stutters or balance issues.')}</li>
      <li>${L('Kayıtların ana oyundan ayrı tutulur; burada oynanan harekâtlar skora sayılmaz.', 'Your saves are kept apart from the main game; campaigns played here do not count towards the scores.')}</li>
      <li>${L('Bir yenilik değişebilir ya da geri alınabilir; erken erişim kayıtları yeni sürümde açılmayabilir.', 'A feature may change or be removed; early access saves may not open in a newer version.')}</li>
    </ul>${list}<p>${L('Gördüğün hatayı Geri bildirim’den yaz. Erken erişimde bulduğun hata da katkı puanı kazandırır.', 'Report any bug you find with Feedback. Bugs found in early access earn contribution points too.')}</p>`, [
      { label: L('Başla', 'Start'), primary: true, run: () => undefined },
      { label: L('Geri bildirim yaz', 'Write feedback'), run: () => this.game.feedback.open() },
    ]);
  }
}
