// Ana menü: arkada saydam harita (yapay zekâ ülkeleri kendi aralarında oynar), ortada komutan adı, başlat, harita ve
// düşman sayısı; sağ üstte giriş. Giriş yapanlar kayıtlarını buradan açar. Harita seçilince arka plan o haritaya geçer.
// Hesabı açık oyuncunun komutanı hesabın adıdır, ad alanı yalnız misafire (2026-12-03). Görünüm oyun içi panellerin koyu
// yarı saydam teması (style.css "Ana menü koyu").

import type { Game } from '../game';
import { MAX_ENEMIES, type SandboxSetup } from '../sim/campaign';
import { BEHAVIORS, type Behavior } from '../sim/commander';
import { START_MONEY } from '../sim/economy';
import { ERA_START, START_ERAS, eraAircraft, eraFleet, eraName, fleetText, type StartEra } from '../sim/eras';
import { settings } from './settings';
import { BEHAVIOR_MARK, SB_ICONS, SB_ORDER_ICON, eraTile, mark, sandboxScene, seasonTile, skyTile, type Mark } from './sandboxScene';
import { PRESETS, SB_MONEY_MAX, applyPreset, loadMine, matchOf, newConfig, presetOf, sameMatch, saveMine, setEra, type SbConfig, type SbMatch, type SbSeason } from './sandboxMatch';
import { MAP_BASE, MAP_SIZES, MAP_SIZE_DEFAULT, TEAM_SITES, mapSizeName } from '../sim/mapData';
import { MAPS, mapById } from '../sim/maps';
import { mapKey, terrainMap } from '../sim/terrain';
import { buildStartSitePool, rollStartSites, setStartSiteSalt, startSitesReady } from '../sim/startSites';
import { freshSeed } from '../sim/rng';
import type { StartLayout } from '../game';
import type { SiteDef } from '../sim/mapData';
import type { SandboxKey } from '../sim/world';
import { mapPreview } from './mapPreview';
import { SANDBOX_TIER, earlyAccess, sandboxAccess } from '../net/shared';
import { type Account, NAME_MAX, cleanName, currentAccount, legacyAccountName, logout, nameError, saveKeepCount, saveSlotCount, accountTier, isFounder, testerUntil } from '../persist';
import { SavesPanel } from './savesList';
import { autoSlotFor } from '../saveSlots';
import { NEWS, newsCard, syncNewsMarks } from './news';
import { enterFullscreen, fullscreenSupported, isFullscreen, toggleFullscreen } from './fullscreen';
import { $, esc, focusField } from './dom';
import { SHOP_ICON, SHOP_ON, shopCard } from './shop';
import { keyCount } from '../hangarKeys';
import { QUEST_ICON, questMarks, questMarksTitle, questsReady } from './quests';
import { POLL_ICON, pollLeft, pollTitle } from './poll';
import { localVote, pollRunning } from '../net/poll';
import { FRIENDS_ICON, MULTI_ON } from './friends';
import { createRoom, friendsPending } from '../net/friends';
import { RoomsPanel } from './roomsList';
import { ROOM_SIDES_MAX, roomSlotsFor } from '../net/social';
import { refreshQuests } from '../questStore';
import { QUESTS_ON } from '../questTracker';
import { LANG, L, count, lower, saveLang } from '../i18n';
import { playLangSwap } from './langSwap';
import { socialLinks } from './social';
import { LeaderboardPanel } from './leaderboard';
import { ApiError, NEW_SITE, OLD_SITE, api, apiMessage, authToken } from '../net/api';
import { EARLY, EARLY_FEATURES, EARLY_URL, LOOKS, MAIN_URL } from '../edition';
import { DESKTOP, IN_PLAY_APP } from '../platform';
import { TURTLES_ON, TURTLE_NAME, fmtTurtles, turtleSvg } from './turtles';
import { encUrl } from '../ansiklopedi/liste';
import { legalUrl } from '../yasal/liste';
import { badgeSvg, testerSvg } from './badges';
import { SUPPORT_ICON, SUPPORT_ON } from './support';
import { nationPickHtml } from './nationPick';
import { NATIONS, nationOf, type NationId } from '../sim/nations';
import { originName } from '../sim/aircraft/specs';
import { XM_LIGHTS, attachSnow, xmasSeason } from './xmas';

type Tab = 'new' | 'saves' | 'scores';

/** Dil değişirken (sayfa yeniden açılır) menüde yazılanlar kaybolmasın. */
const DRAFT = 'warsim.menuDraft';
/** Dil lobideyken değişti: yeniden açılınca dönülecek oda (oturum boyunca, bir kez okunur). */
const LOBBY_RESUME = 'warsim.odaDonus';
/** Tek oyunculu seçeneğinin simgesi (üstten uçak; arkadaşlar simgesi gibi çizgi). */
const SOLO_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6c.8 0 1.3 1.1 1.3 2.9v3.7l7.4 4.1v1.9l-7.4-2.2v4.4l2.5 1.9v1.6L12 19.8l-3.8 1.1v-1.6l2.5-1.9v-4.4l-7.4 2.2v-1.9l7.4-4.1V5.5c0-1.8.5-2.9 1.3-2.9z"/></svg>';
interface Draft { name: string; enemies: number; mapId: string; size?: number }

/** Öğretici düğmesinin kitap simgesi (oyunun üst çubuğundakiyle aynı). */
const TUT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5.5c3-1.2 6-1.2 9 .6 3-1.8 6-1.8 9-.6v13c-3-1.2-6-1.2-9 .6-3-1.8-6-1.8-9-.6z"/><path d="M12 6.1v13.1"/></svg>';
/** Özelleştirme: süs topu (askısı ve parıltısıyla). */
const CZ_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.2 5.2h3.6v2.6h-3.6z"/><path d="M12 5.2V2.8"/><circle cx="12" cy="14.6" r="6.8"/><path d="M5.6 12.6c2.2 1.4 4.4 1.4 6.4 0s4.2-1.4 6.4 0"/><path d="M8.6 16.4l.6.6M14.6 16.6l1-1"/></svg>';
/** Haberler: kıvrık kenarlı gazete, manşet kutusu ve satırlar (dar ekranda üst çubukta yalnız simge). */
/** Bilgisayara indir (masaüstü uygulaması): ekran ve aşağı ok */
const DL_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.5h16v10.5H4z"/><path d="M9 20h6M12 16v4"/><path d="M12 7.5v5.2M9.6 10.4 12 12.8l2.4-2.4"/></svg>';
const NEWS_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" stroke-linecap="round"><path d="M7 4.5h13v13.8a1.7 1.7 0 0 1-1.7 1.7H5a2 2 0 0 1-2-2V9h4"/><path d="M7 4.5V18a2 2 0 0 1-2 2"/><path d="M10 8h7v3.4h-7z"/><path d="M10 14.6h7M10 17.2h4.6"/></svg>';
/** Geri bildirim: konuşma balonu (dar ekranda üst çubukta yalnız simge). */
const FB_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" stroke-linecap="round"><path d="M5 4.5h14a2 2 0 0 1 2 2V15a2 2 0 0 1-2 2h-7.5L7 20.5V17H5a2 2 0 0 1-2-2V6.5a2 2 0 0 1 2-2z"/><path d="M7.5 9h9M7.5 12.4H13"/></svg>';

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
  return `<div class="mm-map${pick ? ' pick' : ''}"${tip}><img src="${mapPreview(def)}" alt=""><svg viewBox="0 0 ${S} ${S}" aria-hidden="true">${dots}</svg></div>`;
}

/**
 * Basic sandbox modu: başlangıç parasının kaydırıcı basamakları (dönemlerin olağan parası da bunlardan; kutuya ara değer yazılır,
 * üst sınır sandboxMatch.ts SB_MONEY_MAX).
 */
const SB_STEPS = [0, 10000, 25000, START_MONEY, 50000, 75000, 100000, 150000, 250000, 400000, 600000, 800000, SB_MONEY_MAX];
/** Tutara en yakın kaydırıcı basamağı. */
const stepOf = (v: number): number => SB_STEPS.reduce((best, s, k) => (Math.abs(s - v) < Math.abs(SB_STEPS[best] - v) ? k : best), 0);
/** Anında bitebilecek işler (oyunda duraklatma menüsünden de değişir). */
const SB_FAST: [SandboxKey, string, string, Mark][] = [['build', 'İnşaat', 'Build', 'hammer'], ['research', 'Araştırma', 'Research', 'flask'], ['produce', 'Üretim', 'Production', 'plant'], ['repair', 'Onarım', 'Repair', 'wrench']];
const fmtKr = (v: number): string => v.toLocaleString(LANG === 'en' ? 'en-US' : 'tr-TR');
/** Sandbox penceresinin sekmeleri. */
type SbTab = 'match' | 'rivals' | 'start' | 'rules' | 'world';
/** Başlangıç saatleri ve gün akışı (WorldRules.clock: start saat, rate günün normal hızına oranı). */
const SB_CLOCKS: [number, string, string][] = [[8, 'Sabah', 'Morning'], [12, 'Öğle', 'Noon'], [18, 'Akşam', 'Evening'], [22, 'Gece', 'Night']];
const SB_FLOWS: [number, string, string][] = [[1, 'Normal', 'Normal'], [0.25, 'Yavaş', 'Slow'], [0, 'Durur', 'Stopped']];
/** Bot davranışları: ad ve ne yaptığı (sırası saldırganlık ölçeğinin basamakları). */
const BEHAVIOR_TEXT: Record<Behavior, [string, string, string, string]> = {
  peaceful: ['Barışçıl', 'Peaceful', 'Uçak üretmez, kaldırmaz; bataryaları yine ateş eder.', 'Builds and launches no aircraft; its guns still fire.'],
  defensive: ['Savunmacı', 'Defensive', 'Saldırmaz; avcı ve batarya biriktirir, üssüne geleni karşılar.', 'Never attacks; stacks fighters and guns and meets whoever comes.'],
  normal: ['Normal', 'Normal', 'Oyunun her zamanki botu.', 'The usual bot of the game.'],
  aggressive: ['Saldırgan', 'Aggressive', 'Erken saldırır, saldırı uçağı biriktirir; büyük akınları sık gelir.', 'Attacks early and builds strike aircraft; its big raids come often.'],
};
/** Lastik damga (görevler penceresindeki gibi çift çerçeve, eğik): kapalı sandbox'ın fotoğrafında ve bedavayken para kutusunda. */
const sbStamp = (text: string): string => `<span class="sbx-stamp" aria-hidden="true"><b>${text}</b></span>`;
const behaviorLabel = (b: Behavior): string => L(BEHAVIOR_TEXT[b][0], BEHAVIOR_TEXT[b][1]);
/** Botların sayısı ve davranışı ("3 bot, saldırgan"; farklılarsa karışık). */
function rivalText(n: number, behaviors: readonly Behavior[]): string {
  const all = behaviors.slice(0, n);
  const kind = all.every((b) => b === all[0]) ? lower(behaviorLabel(all[0])) : L('karışık', 'mixed');
  return L(`${n} bot, ${kind}`, `${n} bot${n > 1 ? 's' : ''}, ${kind}`);
}
/** Takvime göre mevsim şu an kış mı (ayarlarda kış açık ve yılbaşı dönemi; xmas.ts winterOn ile aynı kural). */
const calendarWinter = (): boolean => settings.graphics.winter && xmasSeason();
/** Sandbox düğmesinin sağındaki kilit (seviyesi yetmeyen hesapta ve misafirde). */
const LOCK_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 11V8a4 4 0 0 1 8 0v3"/><path d="M6 11h12v9H6z"/><path d="M12 14.6v2.2"/></svg>';

/** Görevler düğmesinin köşesinde (geniş ekranda Geri bildirim'in altında, dar ekranda üst çubukta) anahtarı alınabilecek görev sayısı. */
const questDot = (n: number): string => `<i class="mm-qb-dot${n > 0 ? '' : ' hidden'}" aria-hidden="true">${n > 0 ? n : ''}</i>`;

export class MainMenu {
  isOpen = false;
  private el = $('mainmenu');
  private enemies = 2;
  /** Seçili harita. Menü harita yüklenmeden açılır: açılışta ilk harita (main.ts onu yükler). */
  private mapId = terrainMap.id || MAPS[0].id;
  private size = savedSize();
  private name = '';
  private tab: Tab = 'new';
  /** Son çizilen sekme: aynı sekme yeniden çizilince kartın kaydırması korunur. */
  private drawnTab: Tab | null = null;
  private error = '';
  private notice = '';
  /** Görevleri sunucudan istenen hesap (menü açılınca hesap başına bir kez). */
  private questFetched = '';
  /** Önizlemedeki rastgele başlangıç dizilişi (oyun başlarken aynısı kullanılır). */
  private layout: (StartLayout & { enemies: number; at: { x: number; z: number } | null }) | null = null;
  /**
   * Basic sandbox mode (2026-12-03 erken erişimde; 2026-12-15'ten beri ana oyunda da, 2. ve 3. seviyeye: `sandboxAllowed`): hazır
   * maçlar, başlangıç dönemi, botlar, para, üs yeri, kurallar, saat ve mevsim (sandboxMatch.ts). Oyuncunun anahtarları oyunda
   * duraklatma menüsünden de değişir. Seçim açık kalsa da seviyesi olmayan hesapta (çıkış yapınca) geçmez: `sandboxOn`.
   */
  private sandbox = false;
  /** Penceredeki seçimler: dönem, para, botların davranışı ve ülkesi, kurallar, saat ve mevsim (sandboxMatch.ts). */
  private sb: SbConfig = newConfig();
  private sbAt: { x: number; z: number } | null = null;
  /** Oyuncunun sakladığı maç ("Kendi maçın"), son dokunulan maç satırı ve "Üstüne yaz"ın ilk dokunuşu. */
  private sbMine: SbMatch | null = loadMine();
  private sbPick = '';
  private sbArm = false;
  /** Sandbox ayar penceresi açık mı ("Oyuna başla"nın altındaki düğmeden). */
  private sbOpen = false;
  /** Davranış ölçeğinde son dokunulan basamak: altında ne yaptığı yazar. */
  private sbHint: Behavior | null = null;
  private sbTab: SbTab = 'match';
  /**
   * Ülke seçimi (yalnız erken erişim, 2026-12-08 kullanıcı isteği): "Oyuna başla" önce ülke kartlarını açar; seçilen ülkenin
   * başlangıç uçakları, araştırma panosu ve üretim listesi (nations.ts). Öğreticinin konu listesinden başlayan harekât son seçimi alır.
   */
  private natOpen = false;
  /** "Oyuna başla"nın ilk sorusu: tek oyunculu mu, oda mı (çok oyunculu). */
  private modeOpen = false;
  /** Ülke kartlarında "ile başla"ya basıldı: sıradaki başlatma sormadan geçer (harekât kurulunca sıfırlanır). */
  private natPicked = false;
  /** Öğreticiden (konu ya da tur) gelen başlatma: ülke seçilince sürer, kartlar kapatılırsa öğretici durur. */
  private natThen: (() => void) | null = null;
  private nation: NationId = savedNation();
  private slicing = false;
  readonly saves: SavesPanel;
  /** Çok oyunculu odalar (kayıtlar sekmesinde, kayıt yerlerinin üstünde). */
  readonly rooms: RoomsPanel;
  readonly board: LeaderboardPanel;
  /** Oda kuruluyor (düğme kapalı). */
  private roomBusy = false;

  constructor(private readonly game: Game) {
    // Başlangıç yeri havuzu her sayfa açılışında başka (havuzun kendisi tohumlu: dilimlense de aynı kurulur)
    setStartSiteSalt(freshSeed());
    window.addEventListener('resize', () => { if (this.isOpen) this.fitTop(); });
    void document.fonts?.ready.then(() => { if (this.isOpen) this.fitTop(); });
    if (EARLY) document.title = `WarSimBox · ${L('Erken erişim', 'Early access')}`;
    // Oyuna girerken tam ekran (tıklama anında istenmeli)
    this.saves = new SavesPanel((id) => {
      const m = this.saves.list.find((x) => x.id === id);
      // Otomatik kayıt için yer yoksa ya da kayıt eski yerdeyse önce söylenir
      void this.game.openSaveFrom(this.saves.list, m, () => {
        enterFullscreen();
        void this.game.loadSave(id);
      });
    }, () => this.render());
    this.rooms = new RoomsPanel((r) => this.game.lobby.open(r), () => this.render());
    // Satırdaki profil düğmesi (player.ts): kendi satırında kendi Profil penceresi
    this.board = new LeaderboardPanel(() => this.render(), (r, me) => (me ? void this.game.profile.open() : this.game.player.open(r)));
    // Kiralık kayıt yerine kaplumbağa yetmezse kaplumbağa mağazası
    this.saves.onTurtles = (note) => this.game.turtles.open(note);
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('input', (e) => {
      const t = e.target as HTMLInputElement;
      if (t.name === 'sbbot') {
        const i = Number(t.dataset.i);
        if (i >= 0 && i < MAX_ENEMIES) this.sb.bots[i] = nationOf(t.value)?.id ?? null;
        this.render();
        return;
      }
      // Başlangıç parası: kutu ve kaydırıcı birbirini izler; yeniden çizilmez (yazarken odak ve klavye kalsın)
      if (t.name === 'sbmoney') {
        // Yazı kutusu (binlik ayraçlı gösterilir): rakamlar okunur, ayraç ve harf atlanır
        const digits = t.value.replace(/\D/g, '');
        if (!digits) return;
        const v = Number(digits);
        this.sb.money = Math.min(v, SB_MONEY_MAX);
        // Sınırın üstü yazılamaz: kutu sınıra döner ve sınır yazısı bir an parlar
        if (v > SB_MONEY_MAX) {
          t.value = fmtKr(this.sb.money);
          const cap = this.el.querySelector<HTMLElement>('.sbx-moneycap');
          cap?.classList.remove('flash');
          void cap?.offsetWidth;
          cap?.classList.add('flash');
        }
        this.syncMoney(t);
        return;
      }
      if (t.name === 'sbmoneyr') {
        this.sb.money = SB_STEPS[Number(t.value)] ?? this.sb.money;
        this.syncMoney(t);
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
    // Para kutusundan çıkınca kutu geçerli tutarı gösterir (boş bırakıldıysa eski tutar)
    this.el.addEventListener('change', (e) => {
      const t = e.target as HTMLInputElement;
      if (t.name === 'sbmoney') t.value = fmtKr(this.sb.money);
    });
    this.el.addEventListener('keydown', (e) => {
      if (MULTI_ON) this.rooms.key(e, currentAccount()?.key ?? null);
      if (e.key === 'Enter' && (e.target as HTMLElement).matches('input[name="cmd"]')) this.start();
      if (e.key === 'Enter' && (e.target as HTMLElement).matches('input[name="sbmoney"]')) (e.target as HTMLElement).blur();
      if (e.key === 'Escape' && (this.sbOpen || this.natOpen || this.modeOpen)) {
        e.stopPropagation();
        this.back();
      }
    });
  }

  /**
   * Açık menüye kısa bildirim (ör. katkı puanı arttı). add: duran bildirimin altına eklenir (aynı anda gelen iki bilgi, ör. hoş geldin
   * hediyesi ve katkı puanı, birbirinin üstüne yazılmasın).
   */
  note(text: string, add = false): void {
    this.notice = add && this.notice && !this.notice.split('\n').includes(text) ? `${this.notice}\n${text}` : text;
    if (this.isOpen) this.render();
  }

  open(notice = ''): void {
    this.isOpen = true;
    // Arka plandaki harita (son oynanan) seçili gelsin
    this.mapId = terrainMap.id || this.mapId;
    this.notice = notice;
    this.restoreDraft();
    this.el.classList.remove('hidden');
    const acc = currentAccount();
    if (!this.name && acc) this.name = acc.name;
    if (!acc && this.tab === 'saves') this.tab = 'new';
    this.render();
    void this.saves.refresh(acc?.key ?? null);
    if (MULTI_ON) void this.rooms.refresh(acc?.key ?? null).then(() => this.resumeLobby());
    focusField(this.el.querySelector<HTMLInputElement>('input[name="cmd"]'));
  }

  /** Dil lobideyken değiştiyse sayfa yeniden açılınca aynı odanın lobisine dönülür (oda listesi gelince, hesap açıkken bir kez). */
  private resumeLobby(): void {
    let id: string | null = null;
    try {
      id = sessionStorage.getItem(LOBBY_RESUME);
    } catch {
      return;
    }
    if (!id || !currentAccount()) return;
    try {
      sessionStorage.removeItem(LOBBY_RESUME);
    } catch {
      /* bir kez denendi */
    }
    // "|kur": dil değişirken oda kuruluyordu, ayarlar açık kalır
    const [rid, kur] = id.split('|');
    const room = this.rooms.list.find((r) => r.id === rid);
    if (room && this.isOpen && !this.game.lobby.isOpen) this.game.lobby.open(room, kur === 'kur');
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
      // Lobideyken: yeni dille aynı odaya dönülür
      const room = this.game.lobby.isOpen ? this.game.lobby.room : null;
      if (room) sessionStorage.setItem(LOBBY_RESUME, `${room.id}${this.game.lobby.setup ? '|kur' : ''}`);
    } catch {
      /* taslak kaydedilemezse yalnız dil değişir */
    }
    playLangSwap(next, () => this.game.leavePage(() => location.reload()));
  }

  /**
   * "Oyuna başla": çok oyunculu açıksa önce nasıl oynanacağı sorulur (tek oyunculu ya da oda kur; kullanıcı 2026-12-20), tek
   * oyunculuda ad geçerliyse ülke kartları, sonra öğretici sorusu (sorulmayacaksa oyun hemen başlar).
   */
  private start(): void {
    if (this.game.tutorial.busy || this.gated()) return;
    if (this.multiOffered()) {
      this.modeOpen = true;
      this.render();
      this.el.querySelector<HTMLElement>('.mode-c')?.focus({ preventScroll: true });
      return;
    }
    this.startSolo();
  }

  /** Oda kurmak bu sayfadan sunulur mu (sandbox ve erken erişim kapısı tek oyunculu). */
  private multiOffered(): boolean {
    return MULTI_ON && !this.gated() && !this.sandboxOn();
  }

  /** Tek oyunculu: ad geçerliyse ülke kartları. */
  private startSolo(): void {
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

  /** Menünün önü boş mu: kendi penceresi (oyun biçimi, ülke seçimi, sandbox ayarları) kapalı, erken erişim kapısında değil. */
  get calm(): boolean {
    return !this.natOpen && !this.sbOpen && !this.modeOpen && !this.gated();
  }

  /** Geri tuşu ve Esc: ana menünün üstündeki pencere (oyun biçimi, ülke seçimi, sandbox ayarları) kapanır. Kapandıysa true. */
  back(): boolean {
    if (!this.natOpen && !this.sbOpen && !this.modeOpen) return false;
    if (this.modeOpen) this.modeOpen = false;
    else if (this.natOpen) this.closeNat();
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

  /** Görevler değişti (sunucunun yanıtı, anahtar alındı, gün döndü): görevler düğmelerindeki sayı. */
  /** Hesaptaki bakiye değişti (anahtar, kaplumbağa; game.ts watchAccount): yalnız sayılar ve görev işaretleri yenilenir. */
  syncWallet(): void {
    if (!this.isOpen) return;
    const acc = currentAccount();
    const t = this.el.querySelector('.mm-turtle b');
    if (t) t.textContent = fmtTurtles(acc?.turtles ?? 0);
    const k = this.el.querySelector('.mm-shop-keys b');
    if (k) k.textContent = String(keyCount(acc));
    this.syncQuests();
  }

  /**
   * "Oyuna başla"nın ilk sorusu (çok oyunculu, 2026-12-20): tek oyunculu ya da oda kur. Oda bu sayfadaki harita, büyüklük ve
   * düşman sayısıyla kurulur (lobide kuran değiştirebilir); misafire giriş penceresi açılır, oda yerleri doluysa seçenek kapalı.
   */
  private modePickHtml(): string {
    const acc = currentAccount();
    const slots = roomSlotsFor(accountTier(acc));
    const used = this.rooms.list.length;
    const full = !!acc && used >= slots;
    const note = !acc ? L('Arkadaşlarınla özel oda, 2–5 oyuncu. Önce giriş yaparsın.', 'A private room with friends, 2–5 players. You log in first.')
      : full ? L(`Oda yerlerin dolu (${used}/${slots}). Kayıtlar sekmesinden bir odayı sil.`, `Your room slots are full (${used}/${slots}). Delete a room in the Saves tab.`)
      : L(`Arkadaşlarınla özel oda, 2–5 oyuncu. Oda yerlerin: ${used}/${slots}.`, `A private room with friends, 2–5 players. Room slots: ${used}/${slots}.`);
    return `<div class="np-pop mode-pop" data-mm="modeclose"><div class="np-card mode-card" role="dialog" aria-label="${L('Nasıl oynayacaksın?', 'How do you want to play?')}">${XM_LIGHTS}
      <div class="np-head"><h3>${L('Nasıl oynayacaksın?', 'How do you want to play?')}</h3>
        <button class="icon" data-mm="modeclose" title="${L('Kapat', 'Close')}">×</button></div>
      <div class="mode-row">
        <button class="mode-c" data-mm="mode" data-v="solo">${SOLO_ICON}<span><b>${L('Tek oyunculu', 'Single player')}</b><small>${L('Botlara karşı harekât, kendi kayıt yerlerinle.', 'A campaign against bots, in your own save slots.')}</small></span></button>
        <button class="mode-c room" data-mm="mode" data-v="room"${full || this.roomBusy ? ' disabled' : ''}>${FRIENDS_ICON}<span><b>${this.roomBusy ? L('Oda kuruluyor…', 'Creating the room…') : L('Oda kur', 'Create a room')}</b><small>${note}</small></span></button>
      </div>
    </div></div>`;
  }

  private async makeRoom(): Promise<void> {
    const acc = currentAccount();
    if (!acc) {
      this.game.login.open((a, created) => this.loggedIn(a, created));
      return;
    }
    if (this.roomBusy) return;
    this.roomBusy = true;
    this.error = '';
    this.render();
    try {
      const room = await createRoom({
        name: L(`${acc.name} odası`, `${acc.name}'s room`),
        seats: 2,
        settings: { map: this.mapId, size: this.size, bots: Math.min(this.enemies, ROOM_SIDES_MAX - 2), shield: true, access: 'friends' },
        // Ülke oyuna girerken seçilir (lobide değil)
        nation: null,
      });
      this.roomBusy = false;
      this.render();
      this.game.lobby.open(room, true);
    } catch (e) {
      this.roomBusy = false;
      this.notice = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
      this.render();
    }
  }

  /** Lobiden çıkıldı: menü ve odalar listesi yenilenir. */
  lobbyClosed(): void {
    const acc = currentAccount();
    this.render();
    if (MULTI_ON && acc) void this.rooms.refresh(acc.key);
    // Arka plan menüde seçili haritaya döner
    if (terrainMap.key !== mapKey(this.mapId, this.size)) this.game.previewMap(this.mapId, this.size);
  }

  /** Arkadaşlar düğmesindeki sayı: yanıt bekleyen istekler ve oda davetleri. */
  private friendsMark(): string {
    const n = currentAccount() ? friendsPending() : 0;
    return n ? `<em aria-label="${L(`${n} yeni`, `${n} new`)}">${n > 9 ? '9+' : n}</em>` : '';
  }

  /** Arkadaş listesi yenilendi: yalnız düğmedeki sayı değişir (menünün tamamı yeniden çizilmez). */
  syncFriends(): void {
    const btn = this.el.querySelector<HTMLElement>('.mm-fr-btn');
    if (!btn) return;
    btn.querySelector('em')?.remove();
    btn.insertAdjacentHTML('beforeend', this.friendsMark());
  }

  syncQuests(): void {
    const n = questsReady();
    for (const dot of this.el.querySelectorAll<HTMLElement>('.mm-qb-dot')) dot.outerHTML = questDot(n);
    // Geniş ekrandaki düğmede bugünün görevleri (biten yeşil) ve ipucu
    const marks = this.el.querySelector<HTMLElement>('.mm-qmarks');
    if (marks) marks.outerHTML = questMarks();
    this.el.querySelector<HTMLElement>('.mm-quests')?.setAttribute('title', questMarksTitle());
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
    if (!force) {
      this.game.nextAutoOver = null;
      if (this.noAutoSlot(name)) {
        this.game.askAutoSlot(this.saves.list, () => this.launch(true, started), L('Üstüne yaz ve başla', 'Overwrite and start'), L('Otomatik kayıtsız başla', 'Start without autosave'));
        return false;
      }
    }
    enterFullscreen();
    // Önizlemede gösterilen diziliş; uymuyorsa (harita başka büyüklükte yüklü) oyun başlarken atılır
    const lay = this.currentLayout();
    this.game.newCampaign(name, this.enemies, this.mapId, this.size, lay ?? undefined, this.sandboxOn() ? this.sandboxSetup() : undefined, this.nation, this.sandboxOn() ? this.sb.bots.slice(0, this.enemies) : undefined);
    this.layout = null;
    this.natPicked = false;
    started?.();
    return true;
  }

  /** Yeni harekâtın otomatik kaydı için boş yer yok mu (liste henüz gelmediyse sorulmaz; oyunda ayrıca bakılır). */
  private noAutoSlot(playerName: string): boolean {
    return !!currentAccount() && !this.saves.loading && autoSlotFor(this.saves.list, { campaign: null, playerName }, saveSlotCount(), saveKeepCount()) === null;
  }

  /**
   * Sandbox düğmesi herkese görünür (seviyesi yetmeyene kilitli); eski adreste ve erken erişimin kapısında yok.
   */
  private sandboxShown(): boolean {
    return !OLD_SITE && !this.gated();
  }

  /** Bu hesap sandbox oynayabilir mi: 2. ve 3. seviye (erken erişime zaten yalnız 3. seviye girer). */
  private sandboxAllowed(): boolean {
    return this.sandboxShown() && sandboxAccess(accountTier());
  }

  private sandboxOn(): boolean {
    return this.sandbox && this.sandboxAllowed();
  }

  /**
   * Gösterilen başlangıç dizilişi (rastgele ana üs yerleri). Seçili harita bu büyüklükte yüklü değilse null (oyun
   * başlarken atılır). Uygun nokta havuzu henüz kurulmadıysa dilimler hâlinde kurulur, bitince önizleme yenilenir.
   */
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
        // Dilim başına ~8 ms (deneme deneme; havuz cihazın hızından bağımsız aynı kurulur)
        const t0 = performance.now();
        let done = terrainMap.key !== key;
        while (!done && performance.now() - t0 < 8) done = buildStartSitePool(1);
        if (done) {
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

  /** Başlangıç saati ve gün akışı: dokunulmadıysa ayarlardaki gün döngüsüne göre (açık: sabah ve akan gün; kapalı: öğle, durur). */
  private clockStart(): number {
    return this.sb.start ?? (settings.graphics.dayCycle ? 8 : 12);
  }

  private clockFlow(): number {
    return this.sb.flow ?? (settings.graphics.dayCycle ? 1 : 0);
  }

  /** Seçilen mevsim kış mı (takvime göre seçiliyse bugünün mevsimi). */
  private sbWinter(): boolean {
    return this.sb.season === 'winter' || (this.sb.season === 'auto' && calendarWinter());
  }

  /** Penceredeki seçimler: harekâtın sandbox kurulumu (campaign.ts SandboxSetup). */
  private sandboxSetup(): SandboxSetup {
    return {
      money: this.sb.money, era: this.sb.era, ...this.sb.fast, free: this.sb.free, endless: this.sb.endless, maxSpeed: this.sb.speed8 ? 8 : undefined,
      clock: { start: this.clockStart(), rate: this.clockFlow() }, season: this.sb.season === 'auto' ? undefined : this.sb.season,
      behaviors: this.sb.behaviors.slice(0, this.enemies),
    };
  }

  /**
   * Seçili maç: oyuncunun sakladığı ('mine'), hazır maçlardan biri (kimliği) ya da hiçbiri (null: ayarlar sonradan değişti). İkisi
   * birden uyuyorsa son dokunulan.
   */
  private activeMatch(): string | null {
    const p = presetOf(this.sb, this.enemies)?.id ?? null;
    const mine = !!this.sbMine && sameMatch(this.sbMine, matchOf(this.sb, this.enemies));
    return mine && (this.sbPick === 'mine' || !p) ? 'mine' : p;
  }

  /** Sekmelerin kısa özetleri (pencerenin solunda ve ana menüdeki sandbox satırında). */
  private matchSummary(): string {
    const id = this.activeMatch();
    const p = PRESETS.find((x) => x.id === id);
    const name = p ? L(...p.name) : id ? L('Kendi maçın', 'Your own match') : L('Kendi ayarların', 'Your settings');
    return `${name}, ${lower(eraName(this.sb.era))}`;
  }

  private rivalSummary(): string {
    return rivalText(this.enemies, this.sb.behaviors);
  }

  private startSummary(): string {
    const money = this.sb.free ? L('her şey bedava', 'everything free') : `${fmtKr(this.sb.money)} kr`;
    return this.sbAt ? `${money}, ${L('üs yeri seçili', 'base placed')}` : money;
  }

  private rulesSummary(): string {
    const n = [...Object.values(this.sb.fast), this.sb.free, this.sb.endless, this.sb.speed8].filter(Boolean).length;
    return n ? L(`${n} seçenek açık`, `${n} option${n > 1 ? 's' : ''} on`) : L('hepsi kapalı', 'all off');
  }

  private worldSummary(): string {
    const clock = SB_CLOCKS.find(([h]) => h === this.clockStart());
    const flow = this.clockFlow();
    return [clock ? L(clock[1], clock[2]) : '', flow === 0 ? L('saat durur', 'clock stopped') : flow < 1 ? L('yavaş gün', 'slow day') : '',
      this.sb.season === 'winter' ? L('kış', 'winter') : this.sb.season === 'summer' ? L('yaz', 'summer') : ''].filter(Boolean).join(', ');
  }

  /**
   * "Oyuna başla"nın altında basic sandbox modu düğmesi (durumunu da söyler), dokununca ayar penceresi. Seviyesi yetmeyen hesapta
   * ve misafirde kilitli: gereken seviyeyi söyler, dokununca sitede destekçi paketi, Google Play uygulamasında yalnız bilgi
   * (game.ts showSandboxLocked).
   */
  private sandboxBtn(): string {
    if (!this.sandboxAllowed()) {
      return `<button class="mm-erken mm-sbbtn lock" data-mm="sbopen">${SB_ORDER_ICON}<span><b>${L('Basic sandbox modu', 'Basic sandbox mode')}</b><small>${
        L('Kendi kurallarınla maç: dönem, botlar, para', 'Your own rules: era, bots, money')}</small></span><em class="mm-sblock">${LOCK_ICON}${L(`${SANDBOX_TIER}. seviye`, `Level ${SANDBOX_TIER}`)}</em></button>`;
    }
    // Hazır maç seçiliyse adı yeter (botları ve kuralları o söyler), değilse bölümlerin özetleri
    const state = this.sandbox
      ? [L('Açık', 'On'), this.matchSummary(), ...(this.activeMatch() ? [] : [this.rivalSummary(), this.rulesSummary()]), this.startSummary(), this.worldSummary()].filter(Boolean).join(' · ')
      : L('Kapalı · hazır maçlar, dönem, botlar, para ve kurallar', 'Off · preset matches, era, bots, money and rules');
    // Sağda botların davranış işaretleri kendi renkleriyle (kapalıyken soluk): görevler düğmesindeki işaretler gibi
    const marks = TEAM_SITES.slice(1, this.enemies + 1)
      .map((t, i) => `<span style="--tc:${t.color}">${mark(BEHAVIOR_MARK[this.sb.behaviors[i]], this.sandbox ? 'on' : '')}</span>`).join('');
    return `<button class="mm-erken mm-sbbtn${this.sandbox ? ' on' : ''}" data-mm="sbopen">${SB_ORDER_ICON}<span><b>${L('Basic sandbox modu', 'Basic sandbox mode')}</b><small>${esc(state)}</small></span><i class="mm-sbmarks" aria-hidden="true">${marks}</i></button>`;
  }

  /**
   * Basic sandbox modu penceresi (2026-12-14 yeniden; kullanıcı: "yerleşimleri iyi ayarla, tasarım yaratıcı olsun"). Solda
   * seçimlerle değişen küçük sahne (sandboxScene.ts: saat, mevsim, dönem, botların davranışı) ve beş bölüm; sağda seçili bölüm,
   * altta Tamam ve Oyuna başla. Kapalıyken bölümler kilitli, sahne soluk.
   * 2026-12-15 (kullanıcı: "biraz daha askeri, görevler menüsü gibi"): harekât emri. Sahne künyeli keşif fotoğrafı (kapalıyken
   * damgalı), seçenekler boyalı işaretlerle, para bölmeli gösterge, anahtarlar lambalı şalter.
   */
  private sandboxPop(): string {
    const on = this.sandbox;
    const seg = `<div class="seg mm-mode"><button class="${on ? '' : 'active'}" data-mm="sbmode" data-v="0">${L('Kapalı', 'Off')}</button><button class="${on ? 'active' : ''}" data-mm="sbmode" data-v="1">${L('Açık', 'On')}</button></div>`;
    const tabs: [SbTab, string, string, string][] = [
      ['match', L('Hazır maçlar', 'Preset matches'), on ? this.matchSummary() : L('tek dokunuşla, dönemiyle', 'one tap, any era'), SB_ICONS.match],
      ['rivals', L('Rakipler', 'Rivals'), on ? this.rivalSummary() : L('ülke ve davranış', 'nation, behaviour'), SB_ICONS.rivals],
      ['start', L('Başlangıç', 'Start'), on ? this.startSummary() : L('para ve üs yeri', 'money and base'), SB_ICONS.start],
      ['rules', L('Kurallar', 'Rules'), on ? this.rulesSummary() : L('süre, bedava, sonsuz', 'timers, free, endless'), SB_ICONS.rules],
      ['world', L('Dünya', 'World'), on ? this.worldSummary() : L('saat ve mevsim', 'time and season'), SB_ICONS.world],
    ];
    // Kapalıyken gövde: ne olduğu ve beş bölümün ne değiştirdiği (düz satırlar, soldaki simgelerle)
    const offList: [string, string, string][] = [
      [SB_ICONS.match, L('Hazır maçlar', 'Presets'), L('Tek dokunuşla kurulan beş maç; pervaneliden jete, istediğin dönemden başla.', 'Five matches set up with one tap; start in any era, from pistons to jets.')],
      [SB_ICONS.rivals, L('Rakipler', 'Rivals'), L('1–5 bot; her birinin ülkesi ve davranışı, barışçıldan saldırgana.', '1–5 bots; each one\'s nation and behaviour, from peaceful to aggressive.')],
      [SB_ICONS.start, L('Başlangıç', 'Start'), L(`${fmtKr(SB_MONEY_MAX)} kr'ye kadar para; üssünü haritada sen seçersin.`, `Up to ${fmtKr(SB_MONEY_MAX)} kr; you pick your base on the map.`)],
      [SB_ICONS.rules, L('Kurallar', 'Rules'), L('Anında biten işler, sınırsız yakıt ve mermi, personelsiz uçuş, her şey bedava, sonsuz oyun, 8× hız.', 'Instant jobs, unlimited fuel and ammo, no crews needed, everything free, endless game, 8× speed.')],
      [SB_ICONS.world, L('Dünya', 'World'), L('Başlangıç saati, günün akışı ve mevsim.', 'Starting time, how the day flows and the season.')],
    ];
    const nav = tabs.map(([v, name, sum, icon]) => {
      const cur = on && this.sbTab === v;
      return `<button class="sbx-tab${cur ? ' active' : ''}" data-mm="sbtab" data-v="${v}" aria-pressed="${cur}"${on ? '' : ' disabled'}>${icon}<span><b>${name}</b><small>${esc(sum)}</small></span></button>`;
    }).join('');
    const scene = sandboxScene({
      hour: this.clockStart(), winter: this.sbWinter(), player: TEAM_SITES[0].color, jets: this.sb.era >= 3,
      bots: TEAM_SITES.slice(1, this.enemies + 1).map((t, i) => ({ color: t.color, b: this.sb.behaviors[i] })),
    });
    const body = !on
      ? `<p class="sbx-off">${L(
        'Açınca harekâtı kendi kurallarınla kurarsın. Kapalıyken oyun her zamanki gibi başlar.',
        'When on, you set up the campaign with your own rules. When off, the game starts as usual.',
      )} ${L('Sandbox maçlarından skor tablosuna yalnız oynama süren eklenir; kalanı Profil\'de ayrı durur.',
        'Sandbox matches add only your play time to the leaderboard; the rest is kept apart in your Profile.')}</p>
      <ul class="sbx-offlist">${offList.map(([icon, name, text]) => `<li>${icon}<b>${name}</b><span>${text}</span></li>`).join('')}</ul>`
      : this.sbTab === 'match' ? this.matchHtml() : this.sbTab === 'start' ? this.startHtml() : this.sbTab === 'rules' ? this.rulesHtml()
        : this.sbTab === 'world' ? this.worldHtml() : this.rivalsHtml();
    return `<div class="mm-sbpop" data-mm="sbclose"><div class="mm-sbcard sbx${on ? '' : ' off'}" role="dialog" aria-label="${L('Basic sandbox modu', 'Basic sandbox mode')}">
      <aside class="sbx-rail"><figure class="sbx-photo"><div class="sbx-scene">${scene}</div><figcaption><b>${String(this.clockStart()).padStart(2, '0')}:00</b><span>${this.sbWinter() ? L('Kış', 'Winter') : L('Yaz', 'Summer')}</span><span>${L(`${this.enemies} bot`, `${this.enemies} bot${this.enemies > 1 ? 's' : ''}`)}</span></figcaption>${on ? '' : sbStamp(L('KAPALI', 'OFF'))}</figure><nav class="sbx-tabs">${nav}</nav></aside>
      <section class="sbx-main">
        <div class="sbx-head"><h3>${SB_ORDER_ICON}<span>${L('Basic sandbox modu', 'Basic sandbox mode')}</span></h3>${seg}<button class="icon" data-mm="sbclose" title="${L('Kapat', 'Close')}" aria-label="${L('Kapat', 'Close')}">×</button></div>
        <div class="sbx-body" data-tab="${on ? this.sbTab : 'off'}">${body}</div>
        <div class="sbx-foot"><button data-mm="sbclose">${L('Tamam', 'Done')}</button><button class="primary" data-mm="start">${L('Oyuna başla', 'Start game')}</button></div>
      </section>
    </div></div>`;
  }

  /**
   * Hazır maçlar (2026-12-15 kullanıcı isteği): solda tek dokunuşla öteki bölümleri dolduran beş maç ve oyuncunun kendi maçı, sağda
   * başlangıç dönemi (kutucukta seçili ülkenin o dönemki avcısı) ve dönemin ne verdiği. Sonradan değişen ayar maçın işaretini
   * kaldırır; "Kendi maçın" o hâli saklar.
   */
  private matchHtml(): string {
    const cur = this.activeMatch();
    const row = (id: string, m: Mark, name: string, desc: string, inner = '', side = ''): string => `<div class="sbx-set${cur === id ? ' on' : ''}">
        <button data-mm="sbset" data-v="${id}" aria-pressed="${cur === id}">${mark(m, cur === id ? 'on' : '')}<span class="sbx-txt"><b>${name}</b><small>${desc}</small></span>${inner}</button>${side}</div>`;
    const presets = PRESETS.map((p) => row(p.id, p.mark, L(...p.name), L(...p.desc))).join('');
    const m = this.sbMine;
    const own = m
      ? row('mine', 'star', L('Kendi maçın', 'Your own match'),
        esc([eraName(m.era), rivalText(m.enemies, m.behaviors), m.free ? L('bedava', 'free') : `${fmtKr(m.money)} kr`].join('; ')), '',
        cur === 'mine' ? '' : `<button class="sbx-save${this.sbArm ? ' arm' : ''}" data-mm="sbsave">${this.sbArm ? L('Emin misin?', 'Are you sure?') : L('Üstüne yaz', 'Overwrite')}</button>`)
      : row('mine', 'star', L('Kendi maçın', 'Your own match'), L('Şu anki ayarlarını sakla', 'Keep your current settings'), `<em class="sbx-save">${L('Kaydet', 'Save')}</em>`);
    const era = this.sb.era;
    const nation = nationOf(this.nation) ?? NATIONS[0];
    const tiles = START_ERAS.map((e) => `<button class="sbx-tile era${e === era ? ' active' : ''}" data-mm="sbera" data-v="${e}" aria-pressed="${e === era}">${
      eraTile(e, `${import.meta.env.BASE_URL}uretim/kart-${eraFleet(e, nation.id, 0).fighter}.webp`, this.sbWinter())}<span><b>${eraName(e)}</b></span></button>`).join('');
    const fleet = eraFleet(era, nation.id, 0);
    const open = eraAircraft(era, nation.id);
    const st = ERA_START[era];
    const fact = (k: string, v: string): string => `<dt>${k}</dt><dd>${v}</dd>`;
    return `<div class="sbx-cols sbx-match">
      <div><div class="sbx-h">${L('Hazır maçlar', 'Preset matches')}</div>${presets}${own}</div>
      <div>
        <div class="sbx-h">${L('Başlangıç dönemi', 'Starting era')}</div>
        <div class="sbx-tiles s2">${tiles}</div>
        <dl class="sbx-facts">${fact(esc(originName(nation.origin)), esc(fleetText(fleet)))}${
          fact(L('Araştırılmış', 'Researched'), open.open >= open.all ? L(`${open.all} uçağın hepsi`, `all ${open.all} aircraft`) : L(`${open.open} / ${open.all} uçak`, `${open.open} of ${open.all} aircraft`))}${
          fact(L('Herkese', 'Everyone'), this.sb.free ? L(`${st.mines} maden`, count(st.mines, 'mine')) : L(`${st.mines} maden; botlara ${fmtKr(st.money)} kr`, `${count(st.mines, 'mine')}; bots get ${fmtKr(st.money)} kr`))}</dl>
        <p class="sbx-note">${L('Dönem bütün taraflar için aynı. Ülkeni başlarken seçersin.', 'The era is the same for every side. You pick your nation when you start.')}</p>
      </div>
    </div>`;
  }

  /** Davranış seçici: dört boyalı işaret (hangar, kalkan, uçak, bomba), seçili olan takımın renginde (i < 0: bütün botlar). */
  private meter(i: number, cur: Behavior | null, color: string, label: string): string {
    return `<span class="sbx-meter" style="--tc:${color}" role="group" aria-label="${esc(label)}">${BEHAVIORS.map((b) =>
      `<button class="${b === cur ? 'cur' : ''}" data-mm="sbbeh" data-i="${i}" data-v="${b}" title="${esc(behaviorLabel(b))}" aria-label="${esc(behaviorLabel(b))}" aria-pressed="${b === cur}">${mark(BEHAVIOR_MARK[b])}</button>`).join('')}</span>`;
  }

  /**
   * Rakipler: bot sayısı; bot başına ülke ve davranış (birden çok botta önce hepsine birden); altta dört davranışın ne yaptığı,
   * son dokunulan (ya da botların ortak) davranış vurgulu.
   */
  private rivalsHtml(): string {
    const n = this.enemies;
    const opts = (sel: NationId | null) => [`<option value=""${sel ? '' : ' selected'}>${L('Rastgele', 'Random')}</option>`,
      ...NATIONS.map((x) => `<option value="${x.id}"${x.id === sel ? ' selected' : ''}>${esc(originName(x.origin))}</option>`)].join('');
    const all = this.sb.behaviors.slice(0, n);
    const same = all.every((b) => b === all[0]) ? all[0] : null;
    const rows = TEAM_SITES.slice(1, n + 1).map((t, i) => `<div class="sbx-bot">
        <span class="sbx-who"><i style="border-color:${t.color}"></i>${esc(t.name)}</span>
        <select name="sbbot" data-i="${i}" aria-label="${esc(L(`${t.name} botunun ülkesi`, `${t.name} bot's nation`))}">${opts(this.sb.bots[i])}</select>
        ${this.meter(i, this.sb.behaviors[i], t.color, L(`${t.name} botunun davranışı`, `${t.name} bot's behaviour`))}<span class="sbx-lv">${behaviorLabel(this.sb.behaviors[i])}</span>
      </div>`).join('');
    const allRow = n > 1 ? `<div class="sbx-bot all">
        <span class="sbx-who">${L('Hepsi', 'All')}</span><span class="sbx-note">${L('Bütün botlara aynı davranış', 'Same behaviour for every bot')}</span>
        ${this.meter(-1, same, '#cfd8d3', L('Bütün botların davranışı', 'Every bot\'s behaviour'))}<span class="sbx-lv">${same ? behaviorLabel(same) : L('Karışık', 'Mixed')}</span>
      </div>` : '';
    // Bot sayısı görevlerdeki gibi: beş uçak işareti, seçilen kadarı boyalı
    const count = Array.from({ length: MAX_ENEMIES }, (_, k) => k + 1)
      .map((k) => `<button class="${k <= n ? 'lit' : ''}" data-mm="enemies" data-v="${k}" aria-pressed="${k === n}" aria-label="${k} bot" title="${k} bot">${mark('plane')}</button>`).join('');
    const hint = this.sbHint ?? same ?? 'normal';
    const legend = BEHAVIORS.map((b) => `<li class="${b === hint ? 'on' : ''}">${mark(BEHAVIOR_MARK[b])}<b>${behaviorLabel(b)}</b><span>${L(BEHAVIOR_TEXT[b][2], BEHAVIOR_TEXT[b][3])}</span></li>`).join('');
    return `<div class="sbx-h"><span>${L('Bot sayısı', 'Bots')}</span><span class="sbx-count">${count}</span><em>${n} / ${MAX_ENEMIES}</em></div>
      <div class="sbx-bots">${allRow}${rows}</div>
      <ul class="sbx-legend">${legend}</ul>`;
  }

  /** Başlangıç: para (kutu ve basamaklı kaydırıcı, en çok 1.000.000 kr) ve haritada üs yeri. */
  private startHtml(): string {
    const free = this.sb.free;
    const idx = stepOf(this.sb.money);
    const pct = (k: number) => `${((k / (SB_STEPS.length - 1)) * 100).toFixed(1)}%`;
    const usual = ERA_START[this.sb.era].money;
    return `<div class="sbx-cols sbx-start">
      <div>
        <label class="sbx-h" for="mm-sbmoney">${L('Başlangıç parası', 'Starting money')}</label>
        <div class="sbx-pad"><div class="sbx-amt"><input id="mm-sbmoney" name="sbmoney" type="text" inputmode="numeric" autocomplete="off" spellcheck="false" value="${fmtKr(this.sb.money)}"${free ? ' disabled' : ''}><span>kr</span>${free ? sbStamp(L('BEDAVA', 'FREE')) : ''}</div>
        <div class="sbx-slide"><input class="sbx-range" name="sbmoneyr" type="range" min="0" max="${SB_STEPS.length - 1}" step="1" value="${idx}" style="--p:${pct(idx)}"${free ? ' disabled' : ''} aria-label="${L('Başlangıç parası', 'Starting money')}">
          <div class="sbx-scale" aria-hidden="true"><span>0</span><span class="n" style="--f:${(stepOf(usual) / (SB_STEPS.length - 1)).toFixed(3)}">${L('normal', 'normal')}</span><span>${L('1 milyon', '1 million')}</span></div></div>
        <p class="sbx-cap sbx-moneycap">${free ? L('Her şey bedava açık: para kullanılmaz.', 'Everything is free: money is not used.')
          : L(`En çok ${fmtKr(SB_MONEY_MAX)} kr. Yalnız senin paran: botlar ${fmtKr(usual)} kr ile başlar.`,
            `Up to ${fmtKr(SB_MONEY_MAX)} kr. Only your money: bots start with ${fmtKr(usual)} kr.`)}</p>
        ${free ? '' : `<p class="sbx-note">${L('Paran biterse maç içinde Hazine\'den yeniden bu tutara çıkarırsın.', 'If you run out, refill to this amount in the Treasury during the game.')}</p>`}</div>
      </div>
      <div class="sbx-base">
        <div class="sbx-h">${L('Üs yeri', 'Base position')}</div>
        <div class="sbx-pad">${siteMap(this.mapId, this.currentLayout()?.sites ?? null, this.size, true)}
        <p class="sbx-note">${this.sbAt ? L('Seçildi; değiştirmek için yeniden dokun.', 'Set; tap again to move it.') : L('Haritaya dokun; dokunmazsan rastgele.', 'Tap the map; random if you don\'t.')}</p></div>
      </div>
    </div>`;
  }

  /** Kurallar: yalnız oyuncuya (anında bitenler, sınırsız yakıt ve mermi, personel) ve herkese (bedava, oyun sonu, 8× hız). */
  private rulesHtml(): string {
    const sw = (mm: string, v: string, on: boolean, label: string) =>
      `<button class="sbx-sw${on ? ' on' : ''}" data-mm="${mm}"${v ? ` data-v="${v}"` : ''} role="switch" aria-checked="${on}" aria-label="${esc(label)}"><u></u><i></i></button>`;
    const row = (m: Mark, lit: boolean, name: string, desc: string, ctl: string) => `<div class="sbx-row">${mark(m, lit ? 'on' : '')}<span class="sbx-txt"><b>${name}</b><small>${desc}</small></span>${ctl}</div>`;
    const chips = SB_FAST.map(([k, tr, en, m]) => `<button class="sbx-chip${this.sb.fast[k] ? ' on' : ''}" data-mm="sbfast" data-v="${k}" aria-pressed="${!!this.sb.fast[k]}">${mark(m)}<span>${L(tr, en)}</span></button>`).join('');
    const supply = L('Sınırsız yakıt ve mermi', 'Unlimited fuel and ammo');
    const crew = L('Personel gerekmez', 'No personnel needed');
    const free = L('Her şey bedava', 'Everything is free');
    const speed = L('8× hız', '8× speed');
    const end = `<span class="seg sbx-seg"><button class="${this.sb.endless ? '' : 'active'}" data-mm="sbend" data-v="0">${L('Son kalan', 'Last one')}</button><button class="${this.sb.endless ? 'active' : ''}" data-mm="sbend" data-v="1">${L('Sonsuz', 'Endless')}</button></span>`;
    return `<div class="sbx-cols">
      <div>
        <div class="sbx-h">${L('Yalnız senin için', 'Just for you')}</div>
        <div class="sbx-row col">${mark('watch', SB_FAST.some(([k]) => this.sb.fast[k]) ? 'on' : '')}<span class="sbx-txt"><b>${L('Anında biter', 'Finishes instantly')}</b><small>${L('Süre beklenmez; bedeli yine ödenir.', 'No waiting; the cost is still paid.')}</small></span><div class="sbx-chips">${chips}</div></div>
        ${row('can', !!this.sb.fast.supply, supply, L('Bomba ve roket yine sayılır.', 'Bombs and rockets still count.'), sw('sbfast', 'supply', !!this.sb.fast.supply, supply))}
        ${row('crew', this.sb.fast.noCrew, crew, L('Ev kurmadan uçak üretir ve uçurursun.', 'Build and fly aircraft without houses.'), sw('sbfast', 'noCrew', this.sb.fast.noCrew, crew))}
      </div>
      <div>
        <div class="sbx-h">${L('Herkes için', 'For everyone')}</div>
        ${row('coin', this.sb.free, free, L('Kimse para harcamaz, botlar da.', 'Nobody spends money, bots included.'), sw('sbfree', '', this.sb.free, free))}
        ${row('flag', this.sb.endless, L('Oyun sonu', 'End of game'), this.sb.endless ? L('Kimse elenmez; istediğin kadar oyna.', 'Nobody is knocked out; play as long as you like.') : L('Son kalan taraf kazanır.', 'The last side standing wins.'), end)}
        ${row('fast', this.sb.speed8, speed, L('Hız düğmelerine 8× eklenir.', 'Adds 8× to the speed buttons.'), sw('sbspeed', '', this.sb.speed8, speed))}
      </div>
    </div>`;
  }

  /** Dünya: başlangıç saati (gök kutucukları) ve gün akışı, mevsim (yalnız erken erişimde). */
  private worldHtml(): string {
    const start = this.clockStart();
    const flow = this.clockFlow();
    const winter = this.sbWinter();
    const clocks = SB_CLOCKS.map(([h, tr, en]) => `<button class="sbx-tile${h === start ? ' active' : ''}" data-mm="sbclock" data-v="${h}" aria-pressed="${h === start}">${skyTile(h, winter)}<span><b>${L(tr, en)}</b><small>${String(h).padStart(2, '0')}:00</small></span></button>`).join('');
    const flows = SB_FLOWS.map(([r, tr, en]) => `<button class="${r === flow ? 'active' : ''}" data-mm="sbflow" data-v="${r}">${L(tr, en)}</button>`).join('');
    const seasons: [SbSeason, string, string][] = [['auto', 'Takvime göre', 'By calendar'], ['summer', 'Yaz', 'Summer'], ['winter', 'Kış', 'Winter']];
    const seasonBtns = seasons.map(([s, tr, en]) => `<button class="sbx-tile${s === this.sb.season ? ' active' : ''}" data-mm="sbseason" data-v="${s}" aria-pressed="${s === this.sb.season}">${seasonTile(s)}<span><b>${L(tr, en)}</b>${s === 'auto' ? `<small>${calendarWinter() ? L('şu an kış', 'winter now') : L('şu an yaz', 'summer now')}</small>` : ''}</span></button>`).join('');
    return `<div class="sbx-h"><span>${L('Başlangıç saati', 'Starting time')}</span><span class="sbx-flow">${L('Gün akışı', 'Day flow')}<span class="seg sbx-seg">${flows}</span></span></div>
      <div class="sbx-tiles">${clocks}</div>
      <div class="sbx-h">${L('Mevsim', 'Season')}</div>
      <div class="sbx-tiles s3">${seasonBtns}</div>`;
  }

  /** Şu anki ayarları "Kendi maçın" olarak sakla. */
  private keepMatch(): void {
    this.sbMine = matchOf(this.sb, this.enemies);
    this.sbPick = 'mine';
    saveMine(this.sbMine);
  }

  /** Para kutusu ya da kaydırıcı değişti: öbürü ve özetler yeniden çizilmeden güncellenir (yazarken odak kalsın). */
  private syncMoney(src: HTMLInputElement): void {
    const box = this.el.querySelector<HTMLInputElement>('input[name="sbmoney"]');
    const range = this.el.querySelector<HTMLInputElement>('input[name="sbmoneyr"]');
    if (box && box !== src) box.value = fmtKr(this.sb.money);
    if (range) {
      const k = stepOf(this.sb.money);
      if (range !== src) range.value = String(k);
      range.style.setProperty('--p', `${((k / (SB_STEPS.length - 1)) * 100).toFixed(1)}%`);
    }
    for (const [tab, text] of [['start', this.startSummary()], ['match', this.matchSummary()]]) {
      const sum = this.el.querySelector(`.sbx-tab[data-v="${tab}"] small`);
      if (sum) sum.textContent = text;
    }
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

  /** Kayıtlar sekmesi (fazla kayıt ve yer uyarılarından; rent: kiralama tanıtımından, kiralama kutusu görünür). */
  openSaves(rent = false): void {
    const acc = currentAccount();
    if (!acc) return;
    this.tab = 'saves';
    this.render();
    void this.saves.refresh(acc.key).then(() => rent && this.saves.showRent(this.el));
    if (MULTI_ON) void this.rooms.refresh(acc.key);
  }

  /** Giriş ya da yeni hesap sonrası: ileti, kayıt listesi ve skorlar yenilenir. */
  loggedIn(a: Account, created: boolean): void {
    if (!cleanName(this.name)) this.name = a.name;
    this.notice = created
      ? L(`Hesap açıldı: ${a.name}. Kayıtların bulutta saklanır.`, `Account created: ${a.name}. Your saves are kept in the cloud.`)
      : L(`Tekrar hoş geldin, ${a.name}.`, `Welcome back, ${a.name}.`);
    this.render();
    void this.saves.refresh(a.key);
    if (MULTI_ON) void this.rooms.refresh(a.key);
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
    if (MULTI_ON && this.rooms.handle(t, acc?.key ?? null)) return;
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
    if (b.dataset.mm !== 'sbsave') this.sbArm = false;
    switch (b.dataset.mm) {
      case 'sbopen':
        if (!this.sandboxAllowed()) {
          this.game.showSandboxLocked();
          return;
        }
        this.sbOpen = true;
        this.render();
        return;
      case 'sbclose':
        // Arka plan da sbclose taşır: yalnız doğrudan ona (ya da kapat düğmelerine) dokunulunca
        if (b.classList.contains('mm-sbpop') && t !== b) return;
        this.sbOpen = false;
        this.render();
        return;
      case 'sbtab':
        this.sbTab = b.dataset.v as SbTab;
        this.render();
        return;
      case 'sbset': {
        // Hazır maç ya da kendi maçı; kendi maçı henüz yoksa şu anki ayarlar saklanır
        const id = b.dataset.v!;
        const p = PRESETS.find((x) => x.id === id);
        if (p) this.enemies = applyPreset(this.sb, p);
        else if (this.sbMine) {
          const { enemies, ...c } = matchOf(this.sbMine, this.sbMine.enemies);
          this.enemies = enemies;
          this.sb = c;
        } else this.keepMatch();
        this.sbPick = id;
        this.sbHint = null;
        this.render();
        return;
      }
      case 'sbsave':
        // Saklanan maçın üstüne yazmadan önce ikinci dokunuş
        if (this.sbArm) this.keepMatch();
        this.sbArm = !this.sbArm;
        this.render();
        return;
      case 'sbera':
        setEra(this.sb, this.enemies, Number(b.dataset.v) as StartEra);
        this.render();
        return;
      case 'sbbeh': {
        // Davranış ölçeği: bot başına ya da (i < 0) bütün botlar
        const v = b.dataset.v as Behavior;
        const i = Number(b.dataset.i);
        if (!BEHAVIORS.includes(v)) return;
        if (i < 0) this.sb.behaviors.fill(v);
        else if (i < MAX_ENEMIES) this.sb.behaviors[i] = v;
        this.sbHint = v;
        this.render();
        return;
      }
      case 'sbfree':
        this.sb.free = !this.sb.free;
        this.render();
        return;
      case 'sbend':
        this.sb.endless = b.dataset.v === '1';
        this.render();
        return;
      case 'sbspeed':
        this.sb.speed8 = !this.sb.speed8;
        this.render();
        return;
      case 'sbclock':
        this.sb.start = Number(b.dataset.v);
        this.render();
        return;
      case 'sbflow':
        this.sb.flow = Number(b.dataset.v);
        this.render();
        return;
      case 'sbseason':
        this.sb.season = b.dataset.v as SbSeason;
        this.render();
        return;
      case 'sbfast': {
        const k = b.dataset.v as SandboxKey;
        this.sb.fast[k] = !this.sb.fast[k];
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
      case 'modeclose':
        // Arka plan da modeclose taşır: yalnız doğrudan ona (ya da kapat düğmesine) dokunulunca
        if (b.classList.contains('np-pop') && t !== b) return;
        this.modeOpen = false;
        this.render();
        return;
      case 'mode':
        this.modeOpen = false;
        this.render();
        if (b.dataset.v === 'room') void this.makeRoom();
        else this.startSolo();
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
        if (this.tab === 'saves') {
          void this.saves.refresh(acc?.key ?? null);
          if (MULTI_ON) void this.rooms.refresh(acc?.key ?? null);
        }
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
      case 'customize':
        if (LOOKS && !this.gated()) this.game.customize.open(this.nation);
        return;
      case 'shop':
        if (SHOP_ON && !this.gated()) this.game.shop.open();
        return;
      case 'friends':
        if (MULTI_ON && !this.gated()) this.game.friends.open();
        return;
      case 'room':
        if (this.multiOffered()) void this.makeRoom();
        return;
      case 'turtles':
        this.game.turtles.open();
        return;
      case 'quests':
        if (QUESTS_ON && !this.gated()) {
          this.game.questBox.open();
        }
        return;
      case 'poll':
        this.game.poll.open();
        return;
      case 'feedback':
        this.game.feedback.open();
        return;
      case 'fullscreen':
        toggleFullscreen();
        return;
      case 'quit':
        DESKTOP?.quit();
        return;
      case 'lang':
        this.switchLang(b);
        return;
      case 'logout':
        // Lobideyken çıkış: odadan da çıkılır (oda hesabın)
        this.game.lobby.exit();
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

  /**
   * Üst çubuk tek satırda kalsın (2026-12-26: kaplumbağa düğmesiyle 1366 px'te İngilizcede düğmeler iki satıra kırılıyordu): sığmazsa adım
   * adım kısalır (style.css fit1–fit4: tam ekran, öğretici/arkadaşlar/indir yalnız simge, ansiklopedi, destekçi paketi yalnız simge).
   */
  private fitTop(): void {
    const acc = this.el.querySelector<HTMLElement>('.mm-acc');
    if (!acc) return;
    acc.classList.remove('fit1', 'fit2', 'fit3', 'fit4');
    acc.classList.add('fitting');
    for (let i = 1; i <= 4 && acc.scrollWidth > acc.clientWidth + 1; i++) acc.classList.add(`fit${i}`);
    acc.classList.remove('fitting');
  }

  render(): void {
    if (!this.isOpen) return;
    // Pencere açıkken seviye kalktıysa (oturum başka yerde kapandı, iade) pencere kapanır
    if (this.sbOpen && !this.sandboxAllowed()) this.sbOpen = false;
    const acc = currentAccount();
    // Test pilotu indirimi (yalnız işaretli hesapta): destekçi paketi düğmesinde %20 işareti, süre bitince kalkar
    const dealUntil = SUPPORT_ON ? testerUntil(acc) : 0;
    clearTimeout(this.dealTimer);
    if (dealUntil) this.dealTimer = window.setTimeout(() => this.render(), dealUntil - Date.now() + 500);
    const deal = dealUntil && accountTier(acc) < 3 ? `<em class="sp-off">${L('%20', '20%')}</em>` : '';
    const fs = fullscreenSupported()
      ? `<button class="mm-login mm-fs" data-mm="fullscreen" title="${isFullscreen() ? L('Tam ekrandan çık', 'Exit fullscreen') : L('Tam ekran', 'Fullscreen')}">⛶<span> ${isFullscreen() ? L('Tam ekrandan çık', 'Exit fullscreen') : L('Tam ekran', 'Fullscreen')}</span></button>`
      : '';
    // Masaüstü uygulamasında oyun penceresini kapatan düğme (launcher'a dönülür; platform.ts DESKTOP)
    const quit = DESKTOP
      ? `<button class="mm-login mm-quit" data-mm="quit" title="${L('Oyundan çık', 'Quit the game')}"><svg viewBox="0 0 24 24" width="1em" height="1em" aria-hidden="true"><path d="M12 3v8M7.1 6.3a7 7 0 1 0 9.8 0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span> ${L('Çık', 'Quit')}</span></button>`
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
    // Bilgisayara indir (2026-12-22): masaüstü uygulamasının indirme sayfası; yalnız bilgisayardaki tarayıcıda (uygulamanın kendisinde,
    // Play uygulamasında yok; telefon ve tablette style.css gizler, sayfa ve sunucu da telefona vermez)
    const dl = !DESKTOP && !IN_PLAY_APP
      ? `<a class="mm-login mm-link tut-btn mm-dl" href="/indir/" target="_blank" rel="noopener" title="${L('WarSimBox\'ı bilgisayarına indir (Windows, Linux)', 'Download WarSimBox for your computer (Windows, Linux)')}">${DL_ICON}<span>${L('İndir', 'Download')}</span></a>`
      : '';
    // Günlük mağaza ve özelleştirme: geniş ekranda haber kutusunun altında kart, dar ekranda üst çubukta simge
    const custom = LOOKS && !this.gated();
    const shop = SHOP_ON && !this.gated();
    const quests = QUESTS_ON && !this.gated();
    // Zümrüt Kaplumbağa bakiyesi (yalnız ana sitede; Google Play uygulamasında yok): dokununca kaplumbağa mağazası
    const turtleBtn = TURTLES_ON ? `<button class="mm-login mm-turtle" data-mm="turtles" title="${esc(TURTLE_NAME)}" aria-label="${esc(TURTLE_NAME)}">${turtleSvg(22, false)}<b>${fmtTurtles(acc?.turtles ?? 0)}</b><span class="mm-tplus">+</span></button>` : '';
    const shopBtn = shop ? `<button class="mm-login tut-btn mm-cz-btn" data-mm="shop" title="${L('Günlük mağaza', 'Daily shop')}" aria-label="${L('Günlük mağaza', 'Daily shop')}">${SHOP_ICON}<span>${L('Mağaza', 'Shop')}</span></button>` : '';
    const czBtn = custom ? `<button class="mm-login tut-btn mm-cz-btn" data-mm="customize" title="${L('Özelleştirme: yılbaşı görünümleri', 'Customise: holiday looks')}" aria-label="${L('Özelleştirme', 'Customise')}">${CZ_ICON}<span>${L('Özelleştirme', 'Customise')}</span></button>` : '';
    // Günlük görevler: geniş ekranda Geri bildirim'in altında düğme, dar ekranda üst çubukta simge
    const questBtn = quests ? `<button class="mm-login tut-btn mm-cz-btn mm-qb-btn" data-mm="quests" title="${L('Günlük görevler', 'Daily quests')}" aria-label="${L('Günlük görevler', 'Daily quests')}">${QUEST_ICON}<span>${L('Görevler', 'Quests')}</span>${questDot(questsReady())}</button>` : '';
    // Görevlerin sunucudaki hâli hesap başına bir kez (sonra pencere açılınca ve harekâta girince)
    if (quests && acc && this.questFetched !== acc.key) {
      this.questFetched = acc.key;
      void refreshQuests();
    }
    // Arkadaşlar (çok oyunculu, 2026-12-20): bekleyen istek ve oda daveti sayısıyla
    const frBtn = MULTI_ON && !this.gated()
      ? `<button class="mm-login tut-btn mm-fr-btn" data-mm="friends" title="${L('Arkadaşlar', 'Friends')}" aria-label="${L('Arkadaşlar', 'Friends')}">${FRIENDS_ICON}<span>${L('Arkadaşlar', 'Friends')}</span>${this.friendsMark()}</button>`
      : '';
    const newsBtn = `${lang}${back}${sup}${turtleBtn}${frBtn}${shopBtn}${questBtn}${czBtn}${dl}${EARLY ? '' : `<a class="mm-login mm-link" href="${encUrl(LANG === 'en')}">${L('Ansiklopedi', 'Encyclopedia')}</a>`}<button class="mm-login tut-btn mm-news-btn" data-mm="news" title="${L('Haberler', 'News')}" aria-label="${L('Haberler', 'News')}">${NEWS_ICON}<span>${L('Haberler', 'News')}</span></button><button class="mm-login tut-btn mm-fb-btn" data-mm="feedback" title="${L('Geri bildirim', 'Feedback')}" aria-label="${L('Geri bildirim', 'Feedback')}">${FB_ICON}<span>${L('Geri bildirim', 'Feedback')}</span></button>`;
    const top = acc
      ? `<div class="mm-acc">${newsBtn}${fs}${quit}<span class="mm-user" role="button" tabindex="0" data-mm="profile" title="${L('Profil', 'Profile')}: ${esc(acc.name)}">${accountTier(acc) ? badgeSvg(accountTier(acc), '1.3em', isFounder(acc)) : acc.tester ? '' : '<i></i>'}${acc.tester ? testerSvg('1.3em') : ''}<b>${esc(acc.name)}</b></span><button class="mini" data-mm="logout">${L('Çıkış yap', 'Log out')}</button></div>`
      : `<div class="mm-acc">${newsBtn}${fs}${quit}<button class="mm-login" data-mm="login">${L('Giriş yap', 'Log in')}</button></div>`;
    const era = this.sandboxOn() ? this.sb.era : 1;
    const mines = ERA_START[era].mines;
    const foes = TEAM_SITES.slice(1, this.enemies + 1)
      .map((t) => `<span class="mm-foe"><i style="background:${t.color}"></i>${t.name}</span>`).join('');
    const maps = MAPS.map((m) => `<button class="mm-mapcard ${m.id === this.mapId ? 'active' : ''}" data-mm="map" data-v="${m.id}" title="${esc(m.desc)}">
        <img src="${mapPreview(m)}" alt="" width="96" height="96"><span><b>${esc(m.name)}${m.earlyAccess ? ` <i class="mm-early">${L('Erken erişim', 'Early access')}</i>` : ''}</b><small>${esc(m.desc)}</small></span></button>`).join('');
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
    const sandbox = this.sandboxShown() ? this.sandboxBtn() : '';
    const body = this.tab === 'saves' && acc
      ? `<div class="mm-saves">${MULTI_ON ? this.rooms.html() : ''}${this.saves.html()}</div>`
      : this.tab === 'scores'
        ? `<div class="mm-saves">${this.board.html()}</div>`
        : `<div class="mm-body">
        <div class="mm-s-name">
        ${acc
          // Hesabı açık oyuncuda komutan hesabın adıdır: yazı alanı yok, yazı alanı gibi de durmaz (oyuncu bildirimi #91)
          ? `<div class="mm-label">${L('Komutan', 'Commander')} <small>· ${L('hesabının adı', 'your account name')}</small></div>
        <div class="mm-row">
          <span class="mm-cmdname">${accountTier(acc) ? badgeSvg(accountTier(acc), '1.25em', isFounder(acc)) : ''}${acc.tester ? testerSvg('1.25em') : ''}<b>${esc(acc.name)}</b></span>
          <button class="primary mm-start" data-mm="start">${L('Oyuna başla', 'Start game')}</button>
        </div>${sandbox}${earlyBtn}`
          : `<label class="mm-label" for="mm-cmd">${L('Komutan adı', 'Commander name')}</label>
        <div class="mm-row">
          <input id="mm-cmd" name="cmd" maxlength="${NAME_MAX}" autocomplete="off" spellcheck="false" placeholder="${L('Adını yaz', 'Enter your name')}" value="${esc(this.name)}">
          <button class="primary mm-start" data-mm="start">${L('Oyuna başla', 'Start game')}</button>
        </div>${sandbox}${earlyBtn}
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
            <p class="muted small">${L(`Herkes herkese karşı. Her ülke ana hava üssü, uçak fabrikası, ${mines} maden ocağı ve 4 evle başlar.`, `Free for all. Every country starts with a main airbase, an aircraft factory, ${count(mines, 'mine')} and 4 houses.`)}</p>
          </div>
          ${siteMap(this.mapId, this.currentLayout()?.sites ?? null, this.size)}
        </div>
        <div class="mm-foot"><p>${EARLY ? `${L('Erken erişim: kayıtlar ana oyundan ayrı, skorlar sayılmaz.', 'Early access: saves are separate from the main game, scores are not counted.')} `
          : this.sandboxOn() ? `${L('Sandbox açık: skor tablosuna yalnız oynama süren eklenir.', 'Sandbox is on: only your play time goes to the leaderboard.')} ` : ''}${acc
          ? L(`Oyun <b>${esc(acc.name)}</b> hesabına kaydedilir; her 5 dakikada otomatik kayıt alınır.`, `The game is saved to the <b>${esc(acc.name)}</b> account and autosaved every 5 minutes.`)
          : L('Misafir olarak oynuyorsun: oyun kapanınca ilerleme silinir. Kaydetmek için sağ üstten <b>giriş yap</b>.', 'You are playing as a guest: progress is lost when the game closes. To save, <b>log in</b> at the top right.')}
          <span class="mm-legal"><a href="${legalUrl('privacy', LANG === 'en')}" target="_blank" rel="noopener">${L('Gizlilik', 'Privacy')}</a> · <a href="${legalUrl('kvkk', LANG === 'en')}" target="_blank" rel="noopener">KVKK</a></span></p>${socialLinks()}</div>
        </div>`;
    // Sandbox penceresi her seçimde yeniden çizilir: aynı bölümde kaydırma yeri ve klavye odağı korunur
    const sbPrev = this.el.querySelector<HTMLElement>('.sbx-body');
    const sbKeep = sbPrev ? { tab: sbPrev.dataset.tab, top: sbPrev.scrollTop } : null;
    const fa = document.activeElement instanceof HTMLElement && document.activeElement.closest('.mm-sbpop') ? document.activeElement : null;
    const faKey = !fa ? null : fa.dataset.mm
      ? `[data-mm="${fa.dataset.mm}"]${fa.dataset.v !== undefined ? `[data-v="${fa.dataset.v}"]` : ''}${fa.dataset.i !== undefined ? `[data-i="${fa.dataset.i}"]` : ''}`
      : fa.getAttribute('name') ? `[name="${fa.getAttribute('name')}"]${fa.dataset.i !== undefined ? `[data-i="${fa.dataset.i}"]` : ''}` : null;
    // Aynı sekme yeniden çizilince kart kaydırıldığı yerde kalsın (telefonda kiralama kutusu Kayıtlar'ın altında; işlemden sonra başa atlıyordu)
    const prevCard = this.el.querySelector<HTMLElement>('.mm-card');
    const keepScroll = prevCard && this.drawnTab === this.tab ? prevCard.scrollTop : 0;
    this.el.innerHTML = `
      <div class="mm-veil"></div>
      <div class="mm-top"><h1 class="mm-brand">WarSimBox${EARLY ? ` <button class="mm-ea" data-mm="welcome" title="${L('Erken erişim hakkında', 'About early access')}">${L('Erken erişim', 'Early access')}</button>` : ''}</h1>${top}</div>
      <div class="mm-news">
        <div class="mm-label">${L('Haberler', 'News')}</div>
        ${newsCard(NEWS[0], `data-mm="news" title="${L('Bütün haberler', 'All news')}"`, true)}
        ${shop ? shopCard() : ''}
        ${custom ? `<button class="mm-cz" data-mm="customize"><i class="mm-cz-lights" aria-hidden="true"></i><span>${CZ_ICON}<b>${L('Özelleştirme', 'Customise')}</b></span><small>${L('Yılbaşı görünümleri: ışıklar, süsler, kar', 'Holiday looks: lights, ornaments, snow')}</small></button>` : ''}
      </div>
      <button class="mm-fb" data-mm="feedback">${L('Geri bildirim', 'Feedback')}</button>${quests ? `
      <button class="mm-quests" data-mm="quests" title="${questMarksTitle()}"><span>${L('Günlük görevler', 'Daily quests')}</span>${questMarks()}${questDot(questsReady())}</button>` : ''}${this.pollBtn('mm-poll')}
      <div class="mm-card">${XM_LIGHTS}${this.pollBtn('mm-pollrow')}
        ${this.notice ? `<div class="mm-note">${this.notice.split('\n').map(esc).join('<br>')}</div>` : ''}
        ${claim}
        ${this.gated() ? this.gateHtml(acc) : `${tabs}
        ${body}`}
      </div>${this.sbOpen ? this.sandboxPop() : ''}${this.natOpen && !this.gated() ? nationPickHtml(this.nation, era) : ''}${this.modeOpen && this.multiOffered() ? this.modePickHtml() : ''}`;
    const sbNext = this.el.querySelector<HTMLElement>('.sbx-body');
    if (sbNext && sbKeep && sbKeep.tab === sbNext.dataset.tab) sbNext.scrollTop = sbKeep.top;
    if (faKey) this.el.querySelector<HTMLElement>(`.mm-sbpop ${faKey}`)?.focus({ preventScroll: true });
    // Yılbaşı süsü (erken erişim): örtünün üstünde, kartların arkasında kar
    this.drawnTab = this.tab;
    if (keepScroll) { const c = this.el.querySelector<HTMLElement>('.mm-card'); if (c) c.scrollTop = keepScroll; }
    this.fitTop();
    attachSnow(this.el, this.el.querySelector('.mm-veil')?.nextSibling ?? null);
    syncNewsMarks();
    if (EARLY && !this.gated()) this.earlyWelcome(false);
  }

  /**
   * Anket (2026-12-25): geniş ekranda sağda Günlük görevler'in altında resimli kart, dar ekranda ana kartın başında satır (ikisi de
   * çizilir, ekrana göre biri görünür). Oylama bittikten sonra da sonuçlarla durur.
   */
  private pollBtn(cls: 'mm-poll' | 'mm-pollrow'): string {
    if (this.gated() || OLD_SITE) return '';
    const state = pollRunning() ? (localVote() ? L('Oy verdin, sonuçlara bak', 'You voted, see the results') : pollLeft()) : L('Sonuçlar belli oldu', 'The results are in');
    const pic = cls === 'mm-poll' ? `<img src="${import.meta.env.BASE_URL}anket/nesil.webp" alt="" loading="lazy">` : '';
    return `<button class="${cls}" data-mm="poll">${pic}<span>${POLL_ICON}<span><b>${pollTitle()}</b><small>${state}</small></span></span></button>`;
  }

  /** Oy verildi ya da pencere kapandı: yalnız anket düğmelerinin yazısı yenilenir. */
  syncPoll(): void {
    for (const cls of ['mm-poll', 'mm-pollrow'] as const) {
      const b = this.el.querySelector(`.${cls}`);
      if (b) b.outerHTML = this.pollBtn(cls);
    }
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
