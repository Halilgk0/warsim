// Oyun denetleyicisi: dünya, render ve arayüzü bağlar; seçim ve etkileşim kiplerini yönetir.
// Kipler: ana menü (arkada yapay zekâ ülkelerinin oynadığı saydam harita) ve oyun. Kayıt: elle ve 5 dakikada bir.

import { World } from './sim/world';
import { runCommand, type Command, type CommandResult } from './sim/commands';
import { freshSeed } from './sim/rng';
import { mulberry32 } from './core/math';
import { SCENARIOS } from './sim/scenarios';
import type { Aircraft } from './sim/aircraft/aircraft';
import { STRUCTURE_DEFS, type Structure, type StructureKind } from './sim/structures/structure';
import { GRID, LOT_LINE, ROAD_MIN, lotAt, nearestRoad, type RoadHit } from './sim/roads';
import type { GridFrame } from './render/roads';
import type { FlightGroup } from './sim/ai/flightGroup';
import { GameRenderer } from './render/gameRenderer';
import { Hud } from './ui/hud';
import { LeftPanel } from './ui/panels';
import { Planner } from './ui/planner';
import { Modals } from './ui/modals';
import { Hangar } from './ui/hangar';
import { CustomizeBox } from './ui/customize';
import { ShopBox } from './ui/shop';
import { NationSwitch } from './ui/nationSwitch';
import { canSwitch } from './sim/nationSwitch';
import { BuildBar, buildTabOf } from './ui/build';
import { Layout } from './ui/layout';
import { FLORA_DIST, MAP_LAYERS, QUALITY, QUALITY_RANK, TOUCH, WEATHER_FX, device, frameGap, markQualityOffered, onSettingsChange, pickQuality, qualityUpOffer, saveSettings, settings, type FloraDist, type GraphicsQuality, type WeatherFx } from './ui/settings';
import { FpsMeter } from './ui/fpsMeter';
import { PerfWatch, silencePerfHint, type PerfHint } from './perfWatch';
import { aircraftNode, setTechNation } from './sim/tech';
import { SPECS } from './sim/aircraft/specs';
import { fmtMoney } from './sim/economy';
import { groundLevel, mapKey, terrainMap } from './sim/terrain';
import { loadMapParallel, mapBusy, mapSettled } from './render/mapLoad';
import { pixelsReady } from './render/pixelLoad';
import { mapById } from './sim/maps';
import { setupCampaign, type MaintGift, type SandboxSetup } from './sim/campaign';
import { forceSeason, winterOn, xmasSeason } from './ui/xmas';
import { KEY_IMG } from './hangarKeys';
import type { NationId } from './sim/nations';
import { deserializeWorld, serializeWorld } from './sim/save';
import { type Account, type SaveKind, type SaveMeta, accountTier, currentAccount, founderTier, isFounder, knowCampaigns, listSaves, readSave, refreshSession, saveKeepCount, saveSlotCount, savesCleanupBy, shouldAskEmail, syncPending, writeSave, markThanksShown, thanksShown, noteTester, testerUntil, watchAccount } from './persist';
import { startLooks } from './looksSync';
import { type AutoKey, autoSlotFor, isOldSlot, isOwnAuto, legacyCampaign, newCampaignId, replaceableAutos } from './saveSlots';
import { rollStartSites } from './sim/startSites';
import type { SiteDef } from './sim/mapData';

/** Ana menünün gösterdiği başlangıç dizilişi: hangi harita (terrainMap.key) için atıldığıyla. */
export interface StartLayout { key: string; sites: SiteDef[] }
import { StatsTracker } from './net/stats';
import { THANKS_PLAY_SEC } from './ui/thanks';

/** Geri bildirim teşekkürü ve katkı puanı bildirisinin hesaptaki izi (2026-12-01; bir kez gösterilir). */
const FEEDBACK_NOTICE = 'bildiri-geri-bildirim-1';
/** Google Play kapalı test çağrısı (2026-12): hesapta haber izi, misafirde bu tarayıcıda; bir kez gösterilir. */
const PLAY_TEST_NOTICE = 'bildiri-play-test';
const PLAY_TEST_GUEST = 'warsim.playtest';
/** Kış güncellemesinin yenilikler penceresi (2026-12-21): hesapta haber izi, misafirde bu tarayıcıda. */
const WINTER_NOTICE = 'bildiri-kis-2026';
const WINTER_GUEST = 'warsim.kisyenilik';
/** Hoş geldin hediyesinin penceresi (net/shop.ts WELCOME_KEYS; yalnız hesapta). */
const GIFT_NOTICE = 'bildiri-hosgeldin-hediyesi';
const PLAY_TEST_GROUP = 'https://groups.google.com/g/warsimbox-testers';
const PLAY_TEST_OPTIN = 'https://play.google.com/apps/testing/com.warsimbox.app';
import { IN_PLAY_APP } from './platform';
import { EARLY, SHOP } from './edition';
import { ApiError, OLD_SITE } from './net/api';
import { AdBox } from './ui/ads';
import { DiscordInvite } from './ui/invite';
import { MainMenu } from './ui/mainMenu';
import { PauseMenu } from './ui/pauseMenu';
import { EndScreen } from './ui/endScreen';
import { LoginBox } from './ui/loginBox';
import { ProfileBox } from './ui/profile';
import { PlayerBox } from './ui/player';
import { NewsView } from './ui/news';
import { FeedbackBox } from './ui/feedback';
import { installKeyboardFit } from './ui/keyboard';
import { isFullscreen, onFullscreenChange } from './ui/fullscreen';
import { $, esc, fmtTime } from './ui/dom';
import { sound } from './audio/sound';
import { BattleSound } from './audio/battle';
import { AlertSound } from './audio/alerts';
import { Vector3 } from 'three';
import { L, LOCALE, count } from './i18n';
import { SANDBOX_TIER, SAVE_SLOTS_BASE, contribRank, earlyAccess, sandboxAccess, slotsFor } from './net/shared';
import { founderSvg, rankName, testerSvg } from './ui/badges';
import { overText, saveInfo } from './ui/savesList';
import { SUPPORT_ON, SupportBox, fmtLeft } from './ui/support';
import { Tutorial } from './ui/tutorial';
import { MAP_BASE, MAP_SCALE } from './sim/mapData';
import { AutoFast } from './autoFast';
import { diagText, setDiagProvider } from './diag';
import { glLevel, takeGlTold } from './glGuard';
import { GlLost, takeResumeId } from './ui/glLost';
import { QUESTS_ON, QuestTracker } from './questTracker';
import { claimSanta, flushQuests, onQuests, onWelcomeGift } from './questStore';
import { SANTA_KEYS } from './net/quests';
import type { Airbase } from './sim/structures/airbase';
import { dayHour } from './render/atmosphere';
import { QuestBox, watchQuestDone } from './ui/quests';
import { POLL_WARN, PollBox, dayBefore, pollNote } from './ui/poll';
import { loadPoll, localVote, pollRunning } from './net/poll';
import { POLL } from './net/shared';
import { FriendsBox, MULTI_ON } from './ui/friends';
import { onFriends, refreshFriends, resetFriends } from './net/friends';
import { LobbyBox } from './ui/lobby';
import type { RoomClient } from './net/room';
import type { RoomInfo } from './net/social';
import type { RoomStart } from './net/roomProto';
import { ROOM_SCENARIO, RoomSession, type SessionHost } from './mp/session';
import { RoomBar } from './ui/roomBar';
import { RoomAsks } from './ui/roomAsks';

const STEP = 1 / 60;

/** Yılbaşı mevsimi (cihazın takvimi; Noel Baba yalnız o zaman gelir, sim/santa.ts): 1 Aralık – 15 Ocak. */
function santaSeason(d = new Date()): boolean {
  return d.getMonth() === 11 || (d.getMonth() === 0 && d.getDate() <= 15);
}
/** En yüksek oyun hızı (düğmeler 1×, 2×, 4×). */
const MAX_SPEED = 4;
/** Otomatik kayıt aralığı (gerçek zaman, oyun akarken). */
const AUTOSAVE_SEC = 300;
/** Sekme arka plana geçince kayıt: son kayıttan bu kadar oyun saniyesi geçmişse. */
const HIDE_SAVE_MIN = 30;

export type Interaction =
  | { mode: 'none' }
  | { mode: 'pickTarget' }
  | { mode: 'pickWaypoint' }
  /** Avcıya hava hedefi verme: sıradaki dokunuş düşman uçağını seçer. */
  | { mode: 'pickAir'; acId: number }
  /** Saldırı koluna yeni hedef: sıradaki dokunuş düşman yapısını seçer. */
  | { mode: 'pickStrike'; flightId: number }
  /**
   * heading: oyuncunun R ile verdiği yön (şehir yapısı yolun yanındaysa yolun açısından sayılır: 0 ön cephe yola bakar);
   * face: kurulacak yön. onRoad: yapı şu an bir yola göre yerleşiyor. px, pz: imlecin yerdeki yeri.
   */
  | { mode: 'build'; kind: StructureKind; heading: number; face: number; x: number; z: number; px: number; pz: number; ok: boolean; reason?: string; move?: number; onRoad?: boolean }
  /** Yol çizimi: önce başlangıç (mevcut yolun üstünde), sonra uç; kurulunca uçtan devam eder. ux, uz: ızgaranın doğrultusu. */
  | { mode: 'road'; start: { x: number; z: number; ux: number; uz: number } | null; x: number; z: number; ux: number; uz: number; px: number; pz: number; ok: boolean; reason?: string; cost: number; length: number; del?: boolean; hit?: number | null };

/** Araya tarayıcı girsin: dokunuş işlensin, ekran çizilsin. */
const breathe = (): Promise<void> => new Promise((r) => setTimeout(r, 0));

/** Yerleşim ızgarası açık mı (tarayıcıda saklanır). */
const GRID_KEY = 'warsim.grid';
/** İnşada döndürme adımı (R, "Döndür"): 15°. */
const ROT_STEP = Math.PI / 12;

/** Tarayıcı geçmişinde geri tuşunun nöbetçi kaydındayız (`Game.bindBackButton`). */
function onSentinel(): boolean {
  return !!(history.state as { wsb?: number } | null)?.wsb;
}

/** Tarayıcı deposu (gizli sekmede ya da kapalıysa sessizce boş). */
function storeGet(k: string): string | null {
  try {
    return localStorage.getItem(k);
  } catch {
    return null;
  }
}
function storeSet(k: string, v: string): void {
  try {
    localStorage.setItem(k, v);
  } catch {
    /* depo kapalı */
  }
}

/** Oylama uyarısının (2. nesil jetler hazır değil) bir kezlik penceresinin izi: hesapta haber izi, misafirde bu tarayıcıda. */
const POLL_NOTE = `anket-uzadi-${POLL.id}`;
const POLL_NOTE_GUEST = `warsim.${POLL_NOTE}`;

export class Game {
  world = new World();
  /** 3B sahne: ana menü onu beklemeden açılır, arkada kurulur (start). Kurulana dek null; sahne isteyen işler (harekât, kayıt) withMap'te sıraya girer. */
  private scene: GameRenderer | null = null;
  /** Grafik bağlantısı kopunca (WebGL bağlamı) oyunu durduran ekran (ui/glLost.ts). */
  private glLost: GlLost | null = null;
  /** Sahne hazır olunca yapılacak işler (start); null: sahne hazır. */
  private waiting: (() => void)[] | null = [];
  /** Sahnede bir dünya var mı (attachWorld). */
  private attached = false;
  /** Süren hazırlık (warmUp) ve sırası: yenisi başlayınca eskisi kısa kesilir, ekranı ve döngüyü yenisi açar. */
  private warmRun: Promise<void> = Promise.resolve();
  private warmTurn = 0;
  /** Oyuncu yeniden yüklemeyi seçti: sayfadan çıkarken "kaydedilmemiş ilerleme" sorusu sorulmaz. */
  private reloading = false;
  /** Açılış hazırlığı bitince yapılacak iş (yeniden yüklemeden sonra kayıttan sürmek). */
  private afterWarm: (() => void) | null = null;
  readonly hud: Hud;
  readonly left: LeftPanel;
  readonly planner: Planner;
  readonly modals: Modals;
  readonly hangar = new Hangar();
  readonly build: BuildBar;
  readonly layout = new Layout();
  readonly login = new LoginBox();
  readonly profile = new ProfileBox((notice) => this.showMainMenu(notice), () => this.menu.scoresChanged(), () => this.support.open());
  /** Başka bir oyuncunun profili (skor tablosundaki profil düğmesinden; ui/player.ts). */
  readonly player = new PlayerBox();
  /** Destekçi paketi penceresi (Google Play uygulamasında kapalı). */
  readonly support = new SupportBox(this);
  /** Tanıtım penceresi (ui/ads.ts): açıkken simülasyon durur, alttaki hiçbir şey değişmez. */
  readonly ads = new AdBox({
    support: (level) => this.support.open(level),
    feedback: () => this.feedback.open(),
    quests: () => this.questBox.open(this.mode !== 'menu'),
  });
  readonly news = new NewsView((level) => this.support.open(level));
  /** Özelleştirme: yılbaşı görünümleri (erken erişim, ana menüden; ui/customize.ts). */
  readonly customize = new CustomizeBox();
  /** Günlük mağaza (ana menüden; ui/shop.ts). */
  readonly shop = new ShopBox();
  /** Günlük görevler (ana menüden ve duraklatma menüsünden; ui/quests.ts). */
  readonly questBox = new QuestBox();
  /** Oyun içi anket (2026-12-25; yalnız ana menüde). */
  readonly poll = new PollBox();
  /** Arkadaşlar (ana menünün üst çubuğundan; ui/friends.ts). */
  readonly friends = new FriendsBox();
  /** Oda lobisi (çok oyunculu; ui/lobby.ts): arka planda odanın haritası. */
  readonly lobby = new LobbyBox({
    previewMap: (m, s) => this.previewMap(m, s),
    begin: (c, start, turn, room) => this.enterRoom(c, room, { k: 'begin', start, turn }),
    load: (c, turn, start, room) => this.enterRoom(c, room, { k: 'load', start, turn }),
    snapWait: (c, id, turn, start, room) => this.enterRoom(c, room, { k: 'snap', id, start, turn }),
    watch: (c, room) => this.watchRoom(c, room),
    joinWatched: () => this.joinWatched(),
    leave: () => {
      this.stopWatching();
      this.menu.lobbyClosed();
    },
  });
  /** Ülke seçiminden önceki harekâtın ülkeye geçişi (ui/nationSwitch.ts): kayıt açılınca bir kez, sonra duraklatma menüsünden. */
  readonly nationSwitch = new NationSwitch(this);
  /** Kayıt açıldı, ülkeye geçiş sorulacak (yükleme ekranı ve öteki pencereler kapanınca). */
  private nationAskDue = false;
  /** Kayıttan sonra oyun zamanı ilerlemeden değişen durum (ülkeye geçiş): çıkarken kaydetmesi sorulsun. */
  private dirty = false;
  readonly feedback = new FeedbackBox({
    login: () => this.login.open((a, created) => {
      if (this.mode === 'menu') this.menu.loggedIn(a, created);
      else if (this.pause.isOpen) this.pause.render();
    }),
    addEmail: () => this.login.askEmail(),
    support: () => this.support.open(),
  });
  readonly menu: MainMenu;
  readonly pause: PauseMenu;
  /** Harekât sonu (zafer / yenilgi) ve son üs geri sayımı. */
  readonly end: EndScreen;
  /** Öğretici ("Oyuna başla"da sorulur; duraklatma menüsünden de açılır). */
  readonly tutorial: Tutorial;
  /** Boş yolda otomatik 2× (HUD'daki 1× düğmesi gösterir). */
  readonly autoFast = new AutoFast();
  /** Skor tablosu istatistikleri (hesap açıkken harekâtta). */
  readonly stats = new StatsTracker();
  /** Günlük görevlerin sayacı (hesap açıkken harekâtta; questTracker.ts). */
  readonly quests = new QuestTracker();
  /** Takılma algılama: uzun süre akıcı değilse grafik ayarlarını düşürmeyi önerir (perfWatch.ts). */
  private readonly perf = new PerfWatch();
  /** Otomatik 2× ilk kez devreye girince bir kez açıklanır. */
  private autoFastTold = false;
  /** Ekrandaki kare hızı göstergesi (ayardan açılır). */
  private readonly fpsMeter = new FpsMeter(() => this.renderer.resolutionShare);
  /** Son 5 saniyenin kare hızı (tanı bilgisi, diag.ts). */
  private fpsNow = 0;
  private fpsT = 0;
  private fpsN = 0;
  /** Discord daveti (ui/invite.ts): ana menüde arada bir; hesabı Discord'a bağlı oyuncuya çıkmaz. */
  readonly invite = new DiscordInvite(() => void this.profile.open(true));
  /** Ana menünün önü bu andan beri boş (ms); bu açılışta başka bir bildirim ya da tanıtım çıktı (davet onun ardından gelmesin). */
  private menuFree = performance.now();
  private toldHere = false;
  /** Oturum denetlendi ya da biraz beklendi: menü bildirimleri bundan sonra (hesabın gördükleri sunucudan gelsin). */
  private noticesFrom = performance.now() + 4000;
  /** Yazılımla çizim uyarısı bu açılışta gösterilecek mi (harekâtta, pencere yokken; tarayıcı başına bir kez). */
  private gpuWarnDue = false;
  /** Düşükte kalan bilgisayar oyuncusuna önerilecek kalite (qualityUpOffer) ve önermeden önce akıcı geçmesi gereken oyun süresi (sn). */
  private qualityUp: GraphicsQuality | null = null;
  private qualityUpWait = 0;
  /** Savaş sesleri (yakınlaştıkça) ve oyuncuya uyarılar. */
  private readonly battle = new BattleSound();
  private readonly alerts = new AlertSound();
  /** Kameranın takip ettiği uçak (motor seslerinde Doppler dinleyicisi). */
  private followId: number | null = null;
  /** "Üsse dön" kaç kez kullanıldı (öğretici adımı bunu bekler). */
  homeCount = 0;
  /** Ana menü ya da oyun. */
  mode: 'menu' | 'play' = 'menu';
  /** Son kayıt (gerçek zaman, oyun zamanı, tür). */
  lastSave: { real: number; gameTime: number; kind: SaveKind } | null = null;
  private autosaveClock = 0;
  /** Otomatik kayıt için yer olmadığı söylendi (yer açılınca sıfırlanır). */
  private autoNoSlotTold = false;
  /**
   * Boş kayıt yeri yokken oyuncunun "üstüne yaz" dediği eski otomatik kayıt (kimliği): sıradaki oyun için seçilir, oyun kurulunca
   * onun olur. Onaylanmadan başka harekâtın otomatik kaydına yazılmaz (2026-12-12).
   */
  nextAutoOver: string | null = null;
  private autoOver: string | null = null;
  /** Kayıt açılmadan önce harekâtlara bakılıyor (ikinci dokunuş sayılmaz). */
  private opening = false;
  /** Gösterilecek fazla kayıt uyarısı (silme tarihi, kayıt sayısı). */
  private cleanupDue: { by: number; count: number } | null = null;
  private toastTimer = 0;
  timeScale = 1;
  scenarioId = SCENARIOS[0].id;
  selectedAircraftId: number | null = null;
  selectedStructureId: number | null = null;
  interaction: Interaction = { mode: 'none' };
  /** Son seçilen hız (0 dışı): duraklatmadan dönerken kullanılır. */
  lastScale = 1;
  private acc = 0;
  /** Pencere açıkken seyrek çizim: bu kare çizilecek mi, çizilmeyen karelerin süresi (kamera sonraki çizimde yetişir). */
  private drawTurn = true;
  /** Teşekkür penceresi bekliyor (toplam süre): pencere ya da öğretici açıkken açılmaz. */
  private thanksDue = 0;
  private drawDebt = 0;
  /** Son dokunuş, tuş ya da hareket: duran oyun bundan 1,5 sn sonra seyrek çizilir (tick). */
  private stirAt = 0;
  private last = performance.now();
  private lastErrorLog = 0;
  /** withMap haritayı işçilerde yüklerken (döngü bekler). */
  private mapLoading = false;
  /** warmUp sahneyi hazırlayıp gölgelendiricileri derlerken (döngü bekler, yükleme ekranı açık). */
  private warming = false;
  /** Son işlenen karenin zamanı (kare sınırı). */
  private lastDraw = 0;
  private errorShown = false;

  constructor() {
    this.customize.onShop = (focus) => this.shop.open(focus);
    this.shop.onChange = () => this.menu.render();
    // Görünümler ve anahtarlar hesaptan (ana menü çizilmeden: vitrindeki ve uçaklardaki görünümler baştan doğru). Hesap değişince
    // (görev anahtarı alındı, görünüm alındı, başka cihazda harcandı) pencereler ve menüdeki sayılar yenilenir;
    // looksSync önce dinler
    startLooks();
    watchAccount((acc) => {
      // Arkadaş listesi hesaba bağlı: hesap değişince eskisi silinir, yenisi istenir
      if (MULTI_ON && resetFriends(acc?.key ?? '')) {
        this.friends.refresh();
        if (acc) void refreshFriends().catch(() => undefined);
      }
      this.questBox.refresh();
      this.poll.refresh();
      this.shop.accountChanged();
      if (this.mode === 'menu') this.menu.syncWallet();
    });
    // Günlük görevler: pencereden mağazaya; ana menü kartı ve duraklatma menüsündeki sayı yenilenir
    this.questBox.onShop = () => this.shop.open();
    this.questBox.onLogin = () => this.login.open((a, created) => {
      if (this.mode === 'menu') this.menu.loggedIn(a, created);
      this.questBox.refresh();
    });
    // Anket: misafire giriş (seçtiği levha durur), oy verilince menüdeki düğme yenilenir
    this.poll.onLogin = () => this.login.open((a, created) => {
      if (this.mode === 'menu') this.menu.loggedIn(a, created);
      this.poll.refresh();
    });
    this.poll.onChange = () => {
      // Oylamayı kendisi açan (ya da uyarıdan geçip giriş yapan) uyarıyı görmüştür: sonraki girişte ayrıca çıkmaz
      if (currentAccount() ? !thanksShown(POLL_NOTE) : !storeGet(POLL_NOTE_GUEST)) this.markPollNote();
      if (this.mode === 'menu') this.menu.syncPoll();
    };
    // Arkadaşlar: misafire giriş; ana menünün üst çubuğundaki sayı (gelen istek ve oda daveti) liste her gelince yenilenir. Ana
    // menü açıkken liste dakikada bir istenir (çevrimiçi işareti de bu isteklerle tazelenir: sunucu seen_at)
    this.friends.onLogin = () => this.login.open((a, created) => {
      if (this.mode === 'menu') this.menu.loggedIn(a, created);
      this.friends.refresh();
    });
    // Kurucunun içinde de çağrılabilir (hesap hatırlanınca): menü henüz kurulmamış olabilir
    onFriends(() => {
      if (this.mode === 'menu') this.menu?.syncFriends();
    });
    // Davete katılınca lobiye; lobiden atılınca ya da oda silinince menüde bildirim
    this.friends.onJoin = (room) => {
      // Başka bir odanın lobisindeyken arkadaş listesinden girilen oda: öteki lobiden çıkılır (bağlantısı kapanır)
      if (this.lobby.isOpen && this.lobby.room?.id === room.id) return;
      this.lobby.exit();
      this.lobby.open(room);
    };
    this.friends.onProfile = (p) => this.player.openPeer(p);
    this.lobby.onNotice = (text) => this.menu.note(text);
    if (MULTI_ON) {
      const acc = currentAccount();
      if (acc && resetFriends(acc.key)) void refreshFriends().catch(() => undefined);
      window.setInterval(() => {
        if (this.mode === 'menu' && currentAccount() && !this.friends.isOpen && document.visibilityState === 'visible') void refreshFriends().catch(() => undefined);
      }, 60000);
    }
    this.questBox.onClose = () => {
      if (this.pause.isOpen) this.pause.render();
      // Mağazanın anahtar panelinden açıldıysa odak mağazaya döner (Esc ve Tab orada sürer)
      if (this.shop.isOpen) this.shop.focus();
    };
    onQuests(() => {
      if (this.mode === 'menu') this.menu.syncQuests();
    });
    // Hoş geldin hediyesi (ana oyunda her hesaba bir kez, net/shop.ts WELCOME_KEYS): penceresi ana menüde, hesap başına bir kez
    onWelcomeGift((n) => {
      if (!thanksShown(GIFT_NOTICE) && !this.shownOnce.has(GIFT_NOTICE)) this.giftDue = n;
    });
    // Oyunun içinde görev bitince kısa bildirim (anahtarı duraklatma menüsünden alınır)
    watchQuestDone((title) => {
      if (!QUESTS_ON || this.mode !== 'play') return;
      this.toast(L(`Görev bitti: ${title}. Anahtarını duraklatma menüsündeki Günlük görevler'den al.`, `Quest complete: ${title}. Collect your key from Daily quests in the pause menu.`));
    });
    // Mağazadan görevlere (anahtar) ve girişe
    this.shop.onQuests = () => this.questBox.open(this.mode !== 'menu');
    this.shop.onLogin = () => this.login.open((a, created) => {
      if (this.mode === 'menu') this.menu.loggedIn(a, created);
    });
    // Hata raporuna eklenen teknik bilgi (diag.ts; menüden, sahne kurulmadan da yazılabilir)
    setDiagProvider(() => {
      const w = this.world;
      const r = this.scene;
      return {
        kare: Math.round(this.fpsNow),
        gpu: r?.gpu.name || 'bilinmiyor',
        yazilim: !!r?.gpu.software,
        kalite: `${settings.graphics.quality}/${settings.graphics.resolution}/${settings.graphics.fps}${settings.graphics.saverPrev ? '/pil' : ''}${r?.glowOn ? '/parlama' : ''}`,
        kip: this.mode,
        hiz: this.timeScale,
        oynanan_dk: Math.round(w.playTime / 60),
        oyun_dk: Math.round(w.time / 60),
        harita_km: Math.round(w.mapSize / 1000),
        bot: w.setup?.enemies ?? 0,
        ucak: w.aircraft.length,
        yapi: w.structures.length,
        yol: w.roads.length,
        ucgen: r?.renderer.info.render.triangles ?? 0,
        cagri: r?.renderer.info.render.calls ?? 0,
      };
    });
    this.hud = new Hud(this);
    this.left = new LeftPanel(this);
    this.planner = new Planner(this);
    this.modals = new Modals(this);
    this.build = new BuildBar(this);
    this.menu = new MainMenu(this);
    this.pause = new PauseMenu(this);
    this.end = new EndScreen(this);
    this.tutorial = new Tutorial(this);
    this.stats.onTotal = (sec) => {
      if (sec >= THANKS_PLAY_SEC && !thanksShown()) this.thanksDue = sec;
    };
    onSettingsChange(() => this.scene?.invalidateCoverage());
    onFullscreenChange(() => {
      document.querySelector('.fs-btn')?.classList.toggle('active', isFullscreen());
      this.menu.render();
    });
    this.login.onClosed = () => {
      if (this.feedback.isOpen) this.feedback.refresh();
    };
    installKeyboardFit();
    this.bindKeys();
    this.bindBackButton();
    this.bindPageLifecycle();
    sound.install();
    this.showFlat(true);
    this.showMainMenu();
    // Dil değişince sayfa yeniden açıldı: ana menüdeki öğretici kaldığı yerden sürer
    this.tutorial.resume();
    // Oturum hâlâ geçerli mi; bu cihazda bekleyen kayıtlar buluta
    void refreshSession().then(() => {
      if (this.mode === 'menu') this.menu.render();
      const acc = currentAccount();
      if (acc) {
        void syncPending(acc.key).catch(() => {});
        // İnternetsiz oynanan harekâtların skorları: bağlantı varsa şimdi gönderilir
        void this.stats.flushPending();
        this.noteContrib(acc.key, acc.contrib ?? 0);
      }
      // E-postası olmayan eski hesaba her açılışta sorulur (adres bağlanana kadar; pencere kapatılabilir)
      if (shouldAskEmail() && this.mode === 'menu' && !this.login.isOpen) this.login.askEmail();
      void this.checkSaveCleanup();
      this.noticesFrom = 0;
    });
    // Bağlantı geri gelince: bekleyen kayıtlar ve skorlar gönderilir, açık menü yenilenir
    window.addEventListener('online', () => {
      const acc = currentAccount();
      if (!acc) return;
      void syncPending(acc.key).catch(() => {});
      void this.stats.flushPending();
      if (this.mode === 'menu') this.menu.render();
    });
    window.addEventListener('offline', () => {
      if (this.mode === 'menu') this.menu.render();
    });
    requestAnimationFrame(this.loop);
    // Grafik bağlantısı kopup kaydedilerek yeniden yüklendiyse harekât o kayıttan sürer (ui/glLost.ts): yükleme ekranı kalkmaz
    const resume = takeResumeId();
    if (!resume) $('loading').classList.add('hidden');
    else void this.loadSave(resume).then((ok) => { if (!ok) $('loading').classList.add('hidden'); });
  }

  /** Sahne hazır mı (denemeler de buna bakar). Ana menü sahneyi beklemeden kullanılır. */
  get ready(): boolean {
    return !this.waiting;
  }

  /** 3B sahne. Kurulmadan okunması kod hatasıdır (sahne isteyen iş withMap ile bekler). */
  get renderer(): GameRenderer {
    if (!this.scene) throw new Error('sahne daha kurulmadı');
    return this.scene;
  }

  /**
   * Açılışın ikinci yarısı (2026-12-31, telefon): ana menü kurucuda hemen açılır, arkasında açılış resmi durur; harita işçilerde
   * üretilirken (cihazda saklıysa okunurken) oyuncu menüyü kullanır. Harita gelince 3B sahne arkada kurulup derlenir ve resmin
   * yerinde belirir. Eskiden menü hepsini bekliyordu: yavaş telefonda 10 sn'den uzun. Oyuncu bu sırada harekât başlatır ya da kayıt
   * açarsa yükleme ekranı açılır, menünün sahnesi hazırlanmadan onunkine geçilir.
   */
  async start(): Promise<void> {
    await pixelsReady();
    // Harita bu arada menüden değişebilir: yarım haritayla kurulmasın
    do {
      await mapSettled();
      await breathe();
    } while (mapBusy());
    this.buildScene();
    await breathe();
    if (!this.waiting?.length) {
      this.buildBackdrop();
      this.menu.refreshLayout();
      await breathe();
      // En hafif çizimde (glGuard.ts) menünün arkasında harita çizilmez: resim durur
      if (!this.waiting?.length && glLevel() !== 2) await this.renderer.warm().catch((e) => this.reportError(e));
      await breathe();
    }
    const todo = this.waiting ?? [];
    this.waiting = null;
    this.warmedAt = performance.now();
    this.last = this.warmedAt;
    if (glLevel() === 2 && takeGlTold()) this.toast(this.lightText());
    const later = this.menuMap;
    this.menuMap = null;
    // Sahne kurulurken menüde başka harita seçildi (harekât başlatılmadıysa)
    if (!todo.length) later?.();
    for (const fn of todo) fn();
    // Kendi hazırlığını (warmUp) başlatmayan iş (koddan açılan senaryo): yükleme ekranı burada kalkar
    if (todo.length && !this.warming && !this.mapLoading) $('loading').classList.add('hidden');
  }

  /** Sahne kurulduktan sonra, hazır olmadan menüde seçilen harita (previewMap). */
  private menuMap: (() => void) | null = null;

  /** Çizici ve kameranın olayları. */
  private buildScene(): void {
    const r = new GameRenderer(document.getElementById('viewport')!, document.getElementById('labels')!);
    this.scene = r;
    this.glLost = new GlLost(this, r.renderer.domElement);
    if (this.flatShown) r.dom.style.visibility = 'hidden';
    r.setTeamLooks(this.roomLooks);
    try {
      this.gpuWarnDue = r.gpu.software && !localStorage.getItem('warsim.gpuWarn');
    } catch {
      /* depolama kapalı */
    }
    r.rig.onClick = (x, y) => this.handleClick(x, y);
    r.rig.onDoubleClick = (x, y) => this.handleDoubleClick(x, y);
    r.rig.onRightClick = () => this.cancelStep();
    r.rig.onHover = (x, y) => this.handleHover(x, y);
  }

  /** Yükleme ekranı. */
  private showLoading(text: string): void {
    const el = $('loading');
    el.querySelector('span')!.textContent = text;
    el.classList.remove('hidden');
  }

  /**
   * Yükleme ekranı açıkken sahneyi bir kez çizmeden hazırla ve gölgelendiricileri arka planda derle (GameRenderer.warm),
   * sonra ekranı kaldır. İlk kare derlemeyi beklemez: telefonda açılışta ve harekât başında saniyelerce donuyordu.
   */
  private warmUp(text?: string, quiet = false): void {
    // Yeni oyuncunun kalitesi: ilk harekâtın yükleme ekranında, ana menüde ölçülen hıza göre (yalnız bilgisayar)
    let picked = false;
    const pick = (): boolean => {
      if (picked || this.mode !== 'play' || !pickQuality()) return false;
      picked = true;
      this.renderer.applyGraphics(true);
      saveSettings();
      return true;
    };
    pick();
    const el = $('loading');
    if (text) el.querySelector('span')!.textContent = text;
    if (!quiet) el.classList.remove('hidden');
    // Menünün sahnesi hâlâ hazırlanıyorsa (harita değişmişti) bırakılır, ardından bu başlar
    if (this.warming) this.renderer.hurry = true;
    this.warming = true;
    const turn = ++this.warmTurn;
    const prepare = async (): Promise<void> => {
      if (this.flatMenu || turn !== this.warmTurn) return;
      await this.renderer.warm();
      // Menünün sahnesi beklenmeden başlandıysa hız ilk kez şimdi ölçüldü
      if (turn === this.warmTurn && pick()) await this.renderer.warm();
    };
    this.warmRun = this.warmRun.then(prepare)
      .catch((e) => this.reportError(e))
      .finally(() => {
        if (turn !== this.warmTurn) return;
        this.warming = false;
        this.warmedAt = performance.now();
        if (!this.mapLoading) el.classList.add('hidden');
        if (this.flatMenu && takeGlTold()) this.toast(this.lightText());
        if (picked) {
          const name = QUALITY[settings.graphics.quality].name;
          this.toast(L(`Grafik kalitesi bilgisayarına göre seçildi: ${name}. Ayarlar → Grafik’ten değiştirebilirsin.`, `Graphics quality picked for your computer: ${name}. You can change it in Settings → Graphics.`));
        }
        // Eski bilgisayar oyuncusu Düşük'te kalmışsa: harekâtın ilk dakikası akıcı geçerse bir kez öneri (offerQualityUp)
        if (this.mode === 'play') {
          this.qualityUp = qualityUpOffer();
          this.qualityUpWait = 45;
        }
        const next = this.afterWarm;
        this.afterWarm = null;
        next?.();
      });
  }

  /**
   * Harita gerekiyorsa önce onu yükle, sonra devam et. Arazi ve örtüsü işçilerde paralel üretilir (render/mapLoad.ts);
   * bu sırada yükleme ekranı açık kalır, oyun döngüsü durur (eski dünya yarı yüklenmiş araziyi okumasın). Açılışta sahne daha
   * hazır değilse iş sahneyi de bekler (start).
   */
  private withMap(mapId: string, size: number, then: () => void, quiet = false): void {
    const key = mapKey(mapById(mapId).id, size);
    if (!this.waiting && terrainMap.key === key) {
      then();
      return;
    }
    const el = $('loading');
    const name = `${mapById(mapId).name} · ${size / 1000} km`;
    // quiet: yükleme ekranı açılmaz (ana menü ve oda lobisi: arkadaki son kare durur)
    if (!quiet) this.showLoading(L(`${name} hazırlanıyor…`, `Preparing ${name}…`));
    if (this.waiting) {
      this.waiting.push(() => this.withMap(mapId, size, then, quiet));
      // Sahne kurulmadıysa istenen harita hemen yüklenmeye başlar (açılıştaki başkaysa bırakılır); kurulduysa menünün hazırlığı kısa kesilir
      if (this.scene) this.scene.hurry = true;
      else void loadMapParallel(mapId, size);
      return;
    }
    // Aynı harita zaten yükleniyor (menünün ya da lobinin arka planı, izlenen oyun): bitince bu iş de çalışır
    if (this.mapWait?.key === key) {
      this.mapWait.then.push(then);
      return;
    }
    const wait = { key, then: [then] };
    this.mapWait = wait;
    this.mapLoading = true;
    // Yükleme ekranı çizilsin diye iki kare bekle
    requestAnimationFrame(() => requestAnimationFrame(() => {
      // Bu arada başka harita istendi: işi onunki yapar
      if (this.mapWait !== wait) return;
      void loadMapParallel(mapId, size)
        .then((loaded) => {
          if (!loaded || this.mapWait !== wait) return;
          this.renderer.prepareMap();
          if (this.mapWait === wait) this.mapWait = null;
          for (const fn of wait.then) fn();
        })
        .catch((e) => this.reportError(e))
        .finally(() => {
          if (this.mapWait && this.mapWait !== wait) return;
          this.mapWait = null;
          this.mapLoading = false;
          // Ardından sahne hazırlanıyorsa (warmUp) ekran o bitince kalkar
          if (!this.warming) el.classList.add('hidden');
        });
    }));
  }

  /** Yüklenmekte olan harita ve yüklenince yapılacak işler (withMap). */
  private mapWait: { key: string; then: (() => void)[] } | null = null;

  // ------------------------------------------------------------------ kipler

  /** Ana menü: arkada yapay zekâ ülkelerinin oynadığı harita yavaşça döner. */
  showMainMenu(notice = ''): void {
    this.stopWatching(false);
    // Çok oyunculu oyundan başka bir yoldan (hesap silindi, oturum kapandı) menüye dönülürse oda da bırakılır
    if (this.session) {
      const s = this.session;
      this.closeSession();
      void s.leave();
    }
    // Açılışta sahne daha yok: arka planı start kurar
    if (!this.waiting) this.buildBackdrop();
    this.mode = 'menu';
    document.body.classList.remove('hud-off');
    $('app').classList.add('menu-mode');
    this.pause.close(false);
    this.end.close(false);
    this.menu.open(notice);
  }

  /** Ana menünün arka planı: yüklü haritada yapay zekâ ülkeleri. */
  private buildBackdrop(): void {
    const w = new World();
    setupCampaign(w, { enemies: 3, playerName: '', demo: true });
    this.attachWorld(w, 'menu');
    // Haritanın tamamı görünür: üsler birkaç piksel, yalnız halkaları çizilir (ağır görünümleri kurulmaz)
    this.renderer.viewMinPx = 8;
    this.setTimeScale(2);
    const rig = this.renderer.rig;
    // Haritanın tamamı görünsün (küçük haritada kamera da yakın)
    rig.target.set(0, 0, 6000 * MAP_SCALE);
    rig.distance = 215000 * MAP_SCALE;
    rig.pitch = 0.98;
  }

  /**
   * Çok oyunculu oturum (mp/session.ts): açıkken dünya odanın turlarıyla yürür, oyuncunun işleri emir olarak odaya gider (sendCommand)
   * ve her cihazda aynı turda çalışır. Hız odanın (kuran seçer); kişisel ve otomatik kayıt, tanıtım arası, Noel Baba ve skor yok.
   */
  session: RoomSession | null = null;
  /**
   * Lobide izlenen oyun (oyun sürerken lobinin arka planı; mp/session.ts izleme): dünyası oynayanlarınkiyle aynı yürür (gece ve gündüz
   * dahil). "Oyuna katıl"la session olur (yeniden yüklemeden); lobi kapanınca biter.
   */
  watched: RoomSession | null = null;
  /** Çok oyunculu oyunda bağlantı satırı ("yeniden bağlanılıyor", "öbür oyuncular bekleniyor"). */
  private readonly roomBar = new RoomBar();
  /** Kurucuya oyunun içinde gelen izin istekleri (İzin ver / Reddet). */
  private readonly roomAsks = new RoomAsks();

  /** Oturumun oyunla konuştuğu yer (ref: oturum kurulunca dolar; izlerken lobinin arka planı, oyuncuyken oyun). */
  private roomHost(ref: { s: RoomSession | null }): SessionHost {
    return {
      enter: (w, first, same) => this.enterRoomWorld(w, first, same),
      withMap: (m, size, fn, quiet) => this.withMap(m, size, fn, quiet),
      watch: (w, first) => this.showWatched(ref.s, w, first),
      adopt: (reload) => this.adoptWatched(ref.s, reload),
      run: (team, cmd) => void this.runIssued(team, cmd as Command),
      end: (text) => {
        if (ref.s && ref.s === this.watched) this.watchEnded(ref.s);
        else this.roomEnded(text);
      },
      toast: (text, bad) => this.toast(text, bad),
      // Gösterge odanın hızına eşitlenir (setTimeScale çok oyunculuda odanın hızını okur)
      speed: (s) => this.setTimeScale(s),
      status: (text) => this.roomBar.set(text),
      looks: (m) => this.setRoomLooks(m),
      // Oturum yalnız oynarken ve kurucuyken dolu liste verir (izlerken istekler lobinin listesinde)
      asks: (list) => this.roomAsks.set(list, (id, allow) => ref.s?.answer(id, allow) ?? false),
    };
  }

  /** Odadaki oyuncuların uçak görünümleri; lobi açılışta sahneden önce gelebilir (sayfa yenilenince), sahne kurulunca verilir. */
  private roomLooks: Parameters<GameRenderer['setTeamLooks']>[0] = null;
  private setRoomLooks(m: Parameters<GameRenderer['setTeamLooks']>[0]): void {
    this.roomLooks = m;
    this.scene?.setTeamLooks(m);
  }

  /** Oyuncunun emirleri odaya gider (turla döner, her cihazda aynı adımda çalışır). */
  private roomCommands(s: RoomSession): void {
    this.sendCommand = (cmd) => s.send(cmd)
      ? { ok: true, pending: true }
      : { ok: false, error: 'refused', reason: L('Odayla bağlantı yok; emir gitmedi.', 'No connection to the room; the order was not sent.') };
  }

  /** Oyunun dünyası gelene dek yükleme ekranı (harita çoğunlukla lobide yüklendi; oda kaydı inerken de). */
  private showRoomLoading(): void {
    const el = $('loading');
    el.querySelector('span')!.textContent = L('Oyun yükleniyor…', 'Loading the game…');
    el.classList.remove('hidden');
  }

  /** Çok oyunculu oyuna gir (lobiden: oyun başladı, oda kaydından sürüyor ya da oyunu yönetenin anlık kaydı geliyor). */
  private enterRoom(client: RoomClient, info: RoomInfo, how: { k: 'begin' | 'load'; start: RoomStart; turn: number } | { k: 'snap'; id: number; start: RoomStart; turn: number }): void {
    // İzlenen oturum bu iletiyle zaten oyuna geçti (adoptWatched)
    if (this.session?.client === client) return;
    // İzleyen oturumun işleyicileri yenisine geçer (bağlantı aynı)
    this.watched = null;
    void this.session?.leave();
    const ref: { s: RoomSession | null } = { s: null };
    const s = new RoomSession(client, info, how.start, this.roomHost(ref));
    ref.s = s;
    this.session = s;
    this.roomCommands(s);
    this.showRoomLoading();
    s.begin(how.k === 'snap' ? { k: 'snap', turn: how.turn } : { k: how.k, turn: how.turn });
  }

  /**
   * Odanın dünyası oyuna gelir: ilk girişte (lobiden, izlenen dünyadan da) kamera ana üsse, eşitlemede (yeni gelen, tutmayan özet)
   * yerinde kalır. same: dünya zaten arka planda (izlenen dünyayla katılma): görünümler kalır, hazırlık ekranı yok.
   */
  private enterRoomWorld(w: World, first: boolean, same = false): void {
    first ||= this.mode !== 'play';
    const rig = this.renderer.rig;
    const cam = first ? null : { x: rig.target.x, z: rig.target.z, distance: rig.distance, yaw: rig.yaw, pitch: rig.pitch };
    this.enterPlay(w, ROOM_SCENARIO, same);
    this.lastSave = null;
    if (cam) {
      rig.target.set(cam.x, groundLevel(cam.x, cam.z), cam.z);
      rig.distance = cam.distance;
      rig.yaw = cam.yaw;
      rig.pitch = cam.pitch;
    } else this.focusHome();
    if (first && !same) this.warmUp(L('Oyun hazırlanıyor…', 'Preparing the game…'));
  }

  /** Oturum bitti (atıldı, oda silindi, bağlantı kesildi): ana menüye, nedeni bildirimle. */
  private roomEnded(text: string): void {
    this.closeSession();
    if (!this.warming && !this.mapLoading) $('loading').classList.add('hidden');
    if (this.mode === 'play') this.showMainMenu(text);
    else if (text) this.menu.note(text);
  }

  private closeSession(): void {
    this.session = null;
    this.sendCommand = null;
    this.setRoomLooks(null);
    this.roomBar.set('');
  }

  /** Odadan çık (duraklatma menüsü, harekât sonu): oyunu yöneten cihaz önce son hâli odaya kaydeder. Oda öbürleri için sürer. */
  async leaveRoom(): Promise<void> {
    const s = this.session;
    if (!s) return;
    // Skor: çıkarken hemen bildir (dakikalık bildirimi beklemeden)
    if (this.mode === 'play' && currentAccount() && s.seat >= 0 && !s.watching) this.stats.flush(this.world, this.playerTeam);
    this.closeSession();
    this.timeScale = 0;
    await s.leave();
    this.showMainMenu();
  }

  /** Çok oyunculu: bu cihazın emrinin sonucu (emir turla döner, her cihazda aynı adımda çalışır; sonucu yalnız veren görür). */
  private roomResult(cmd: Command, r: CommandResult): void {
    if (!r.ok) {
      if (r.reason) this.toast(r.reason, true);
      return;
    }
    const w = this.world;
    switch (cmd.op) {
      case 'build':
        // Şehir binaları art arda kurulur; ötekiler kurulunca seçilir (oyuncu bu arada başka bir şey seçmediyse)
        if (r.id !== undefined && STRUCTURE_DEFS[cmd.kind].category !== 'city' && this.interaction.mode === 'none'
          && this.selectedStructureId === null && this.selectedAircraftId === null) this.selectStructure(r.id);
        break;
      case 'launch':
        if (r.flights?.length) this.renderer.routeFlightId = r.flights[0];
        break;
      case 'airOrder':
        if (r.text) this.toast(r.text);
        break;
      case 'redirect': {
        const fl = w.flightById(cmd.flight);
        const e = w.aircraftById(cmd.target);
        const n = r.n ?? 0;
        if (!fl || !e || !n) break;
        const rest = fl.alive.filter((m) => m.airborne).length - n;
        this.toast(L(`${fl.name} kolu: ${n} uçak ${e.callsign} (${e.spec.abbr}) hedefine dönüyor${rest > 0 ? `, ${rest} uçak iniyor` : ''}`,
          `${fl.name} flight: ${n} aircraft turning back onto ${e.callsign} (${e.spec.abbr})${rest > 0 ? `, ${rest} landing` : ''}`));
        break;
      }
      case 'disposeAircraft':
      case 'disposeGun': {
        const sold = r.n ?? 0;
        const gun = cmd.op === 'disposeGun';
        if (sold && !w.economyEnabled) this.toast(gun ? L(`${sold} top elden çıkarıldı.`, `${sold} ${sold === 1 ? 'gun' : 'guns'} scrapped.`) : L(`${sold} uçak elden çıkarıldı.`, `${sold} aircraft scrapped.`));
        else if (sold) this.toast(gun ? L(`${sold} top satıldı.`, `${sold} ${sold === 1 ? 'gun' : 'guns'} sold.`) : L(`${sold} uçak satıldı.`, `${sold} aircraft sold.`));
        break;
      }
      case 'refill':
        if ((r.n ?? 0) > 0) this.toast(L(`Kasa yenilendi: +${fmtMoney(r.n!)}`, `Treasury refilled: +${fmtMoney(r.n!)}`));
        break;
      case 'baseFactory':
        this.renderer.invalidateCoverage();
        break;
    }
  }

  previewMap(mapId: string, size: number): void {
    if (this.mode !== 'menu') return;
    // Lobi başka bir odaya geçti: eski odanın izlenmesi biter
    if (this.watched && this.watched.room.id !== this.lobby.room?.id) this.stopWatching();
    // Oda lobisinde yükleme ekranı yok (kullanıcı isteği 12-20): arka plan yüklenince değişir
    // Ana menüde de yok (2026-12-31): oyuncu menüyü kullanmayı sürdürür, harita arkada hazırlanır
    const quiet = true;
    if (this.waiting) {
      if (this.scene) this.menuMap = () => this.previewMap(mapId, size);
      else void loadMapParallel(mapId, size);
      return;
    }
    this.withMap(mapId, size, () => {
      // Harita gelene dek oyuna girildiyse arka plan kurulmaz
      if (this.mode !== 'menu') return;
      // Lobide izlenen oyun arka plandaysa o kalır (yeni dünya kurmak arazi düzleştirmelerini de sıfırlardı)
      if (!this.watchShown()) this.buildBackdrop();
      // Harita yüklendi: menü önizlemesinde rastgele başlangıç yerleri atılabilir
      this.menu.refreshLayout();
      this.warmUp(undefined, quiet);
    }, quiet);
  }

  /**
   * Oda lobisi, oyun sürerken: arka planda o anki oyun canlı (gece ve gündüz dahil; mp/session.ts izleme). Oyunu yöneten cihaz sessiz
   * canlı kayıt yollar, sonra turlar gelir: dünya oynayanlarınkiyle aynı yürür. Oyunda kimse yoksa oda kaydı donuk görünür.
   */
  private watchRoom(client: RoomClient, room: RoomInfo): void {
    if (this.mode !== 'menu' || this.session || this.watched?.client === client) return;
    this.stopWatching();
    const ref: { s: RoomSession | null } = { s: null };
    const s = new RoomSession(client, room, null, this.roomHost(ref), true);
    ref.s = s;
    this.watched = s;
  }

  /** İzlenen oyuna katıl (yeniden yüklemeden; sunucu katınca). false: izlenen dünyayla olmaz (oda kaydı, taraf yok): lobi join yollar. */
  private joinWatched(): boolean {
    return !!this.watched && this.watched.wantJoin();
  }

  /** İzlenen dünya arka planda mı. */
  private watchShown(): boolean {
    return !!this.watched?.world && this.world === this.watched.world;
  }

  /** Lobi kapandı (ya da menü baştan açılıyor): izleme biter; izlenen dünya arkadaysa ana menünün dünyası geri gelir (rebuild). */
  private stopWatching(rebuild = true): void {
    const s = this.watched;
    if (!s) return;
    const shown = this.watchShown();
    this.watched = null;
    void s.leave();
    this.setRoomLooks(null);
    if (rebuild && shown && this.mode === 'menu') this.buildBackdrop();
  }

  /** İzleyen oturumun işi bitti (bağlantı kapandı, oda silindi): lobi kendi bildirimini gösterir. */
  private watchEnded(s: RoomSession): void {
    if (this.watched !== s) return;
    const shown = this.watchShown();
    this.watched = null;
    this.setRoomLooks(null);
    if (shown && this.mode === 'menu') this.buildBackdrop();
  }

  /**
   * İzlenen dünya lobinin arka planına: ilk dünyada kamera bu cihazın ana üssüne (yavaşça döner), sonrakilerde (eşitleme, yeniden
   * izleme) yerinde kalır. Uzaktaki yapılar da çizilir (oyundaki gibi).
   */
  private showWatched(s: RoomSession | null, w: World, first: boolean): void {
    if (!s || s !== this.watched || this.mode !== 'menu') return;
    const rig = this.renderer.rig;
    const cam = first ? null : { x: rig.target.x, z: rig.target.z, distance: rig.distance, yaw: rig.yaw, pitch: rig.pitch };
    this.attachWorld(w, ROOM_SCENARIO);
    this.renderer.viewMinPx = 3;
    if (cam) {
      rig.target.set(cam.x, groundLevel(cam.x, cam.z), cam.z);
      rig.distance = cam.distance;
      rig.yaw = cam.yaw;
      rig.pitch = cam.pitch;
    } else {
      const base = w.airbasesOf(w.playerTeam)[0];
      rig.yaw = 0;
      rig.pitch = 52 * (Math.PI / 180);
      if (base) {
        rig.target.set(base.s.pos.x, base.s.pos.y, base.s.pos.z);
        rig.distance = 34000;
      }
    }
    // İlk dünyanın gölgelendiricileri sessizce derlenir (yükleme ekranı yok; son kare durur)
    if (first) this.warmUp(undefined, true);
  }

  /** İzleyen oturum oyuncu oldu: oyun onunla sürer, lobi kapanır (bağlantı oyunda kalır). reload: dünya yeniden kurulacak. */
  private adoptWatched(s: RoomSession | null, reload: boolean): void {
    if (!s || s !== this.watched) return;
    this.watched = null;
    void this.session?.leave();
    this.session = s;
    this.roomCommands(s);
    if (this.lobby.isOpen) this.lobby.close(true);
    if (reload) this.showRoomLoading();
  }

  /**
   * Yeni harekât: oyuncu + düşmanlar, herkes aynı varlıklarla başlar. Ana üsler rastgele yerlerde (ana menünün gösterdiği
   * diziliş; uymuyorsa yeniden atılır, bulunamazsa haritanın sabit yerleri).
   */
  newCampaign(playerName: string, enemies: number, mapId = terrainMap.id, size = terrainMap.size, layout?: StartLayout, sandbox?: SandboxSetup, nation?: NationId, bots?: (NationId | null)[], seed = freshSeed()): void {
    this.withMap(mapId, size, () => {
      // Tohum: tek oyunculuda kriptografik rastgele; çok oyunculuda odanın tohumu (herkeste aynı dünya, rng.ts)
      const w = new World(seed);
      const sites = layout && layout.key === terrainMap.key && layout.sites.length === enemies + 1 ? layout.sites : rollStartSites(enemies + 1, mulberry32(seed)) ?? undefined;
      setupCampaign(w, { enemies, playerName, sites, sandbox, nation, bots });
      w.campaignId = newCampaignId();
      this.enterPlay(w, 'kampanya');
      this.lastSave = null;
      this.focusHome();
      this.warmUp(L('Harekât hazırlanıyor…', 'Preparing the campaign…'));
    });
  }

  /** Kayıttan devam (kaydın haritası gerekiyorsa önce o yüklenir). false: açılamadı. */
  async loadSave(id: string): Promise<boolean> {
    try {
      const d = await readSave(id);
      if (d.v !== 2 || !d.mapId) throw new Error(L('bu kayıt eski bir harita sürümüne ait; yeni haritalarda açılamaz', 'this save belongs to an old map version and cannot be opened on the new maps'));
      // Yapım aşamasındaki haritanın kaydı yalnız erken erişimle açılır (seviye iade edildiyse)
      // Geliştirme sunucusunda (npm run dev) erken erişim kilidi yok: yerelde deneme için; derlemede bu yol yoktur
      if (mapById(d.mapId).earlyAccess && !import.meta.env.DEV && !earlyAccess(accountTier())) {
        this.showEarlyAccess(mapById(d.mapId).name);
        return false;
      }
      // Sandbox kaydı 2. ve 3. seviyeyle açılır (listede işareti olmayan eski kayıtlar da: kaydın kendisine bakılır)
      if (d.teams[d.playerTeam]?.sandbox && !sandboxAccess(accountTier())) {
        this.showSandboxLocked(true);
        return false;
      }
      // Büyüklüğü olmayan (önceki) kayıtlar 300 km
      await new Promise<void>((resolve, reject) => this.withMap(d.mapId, d.mapSize ?? MAP_BASE, () => {
        try {
          this.applySave(d);
          // Kimliksiz (eski) harekât kaydı: kimlik kayıttan türer, aynı kayıt yeniden yüklenince yine aynı
          if (d.scenarioId === 'kampanya' && !this.world.campaignId) this.world.campaignId = legacyCampaign(id);
          resolve();
        } catch (e) {
          reject(e);
        }
      }));
      return true;
    } catch (e) {
      this.toast(`${L('Kayıt yüklenemedi', 'Could not load the save')}: ${(e as Error).message}`, true);
      return false;
    }
  }

  private applySave(d: Awaited<ReturnType<typeof readSave>>): void {
    const w = deserializeWorld(d);
    this.enterPlay(w, d.scenarioId);
    this.lastSave = { real: performance.now(), gameTime: w.time, kind: 'manual' };
    const cam = d.camera;
    const rig = this.renderer.rig;
    if (cam) {
      rig.target.set(cam.x, groundLevel(cam.x, cam.z), cam.z);
      rig.distance = cam.distance;
      rig.yaw = cam.yaw;
      rig.pitch = cam.pitch;
    } else this.focusHome();
    this.warmUp(L('Kayıt açılıyor…', 'Opening the save…'));
    this.toast(`${L('Kayıt yüklendi', 'Save loaded')} · ${mapById(d.mapId).name} · ${L('oyun', 'game')} ${fmtTime(w.playTime)}`);
    // Kayıt havadaki kolları saklamaz: kayıt anında havadaki uçaklar üslerine dönmüş, hazır bekliyor
    const back = d.returned?.[this.playerTeam] ?? 0;
    if (back > 0) {
      this.toast(L(`Kayıt anında havada olan ${back} uçağın üssüne döndü ve hazır (kayıt havadaki görevleri saklamaz).`,
        `${back} aircraft that were in the air when you saved are back at their base and ready (saves don't keep missions in the air).`));
    }
    // Bakım personeli kuralından önceki kayıt: kural ve bedava konut bir kez söylenir (sonraki kayıtta maintRule var)
    const gift = w.maintGift;
    w.maintGift = null;
    if (gift) this.showMaintGift(gift);
    // Ülke seçiminden önce başlamış harekât: ülkeye geçiş bir kez sorulur ("Karışık devam et" denmişse sorulmaz)
    if (d.scenarioId === 'kampanya' && canSwitch(w, w.playerTeam) && !w.setup?.mixed) this.nationAskDue = true;
  }

  private showMaintGift(g: MaintGift): void {
    const built = g.buildings > 0
      ? L(`Filon eskisi gibi uçabilsin diye kasabana <b>${g.buildings} konut (${g.people} kişi)</b> bedava kuruldu.`,
        `So your fleet can fly as before, <b>${count(g.buildings, 'home')} (${g.people} people)</b> were built in your town for free.`)
      : L('Konutun yetiyordu, ek bina gerekmedi.', 'Your housing was enough; no new buildings were needed.');
    const exempt = g.exempt > 0
      ? `<p>${L(`Kasabada yer kalmadığı için ${g.exempt} uçak bakımcısız uçmaya devam edecek.`, `There was no room left in town, so ${count(g.exempt, 'aircraft', 'aircraft')} keep flying without ground crew.`)}</p>`
      : '';
    this.modals.openNotice(
      L('Yeni kural: bakım personeli', 'New rule: ground crew'),
      `<p>${L(
        'Artık her uçak <b>1 bakım personeli</b> ister: üretimde ayrılır, uçak düşene ya da satılana dek onda kalır. Uçuş mürettebatı ayrıca gerekir.',
        'Every aircraft now needs <b>1 ground crew</b>: assigned when it is built, they stay with it until it is lost or sold. Its flight crew is needed on top.',
      )}</p><p>${built}</p>${exempt}`,
      [{ label: L('Devam et', 'Continue'), primary: true, run: () => {} }],
    );
  }

  exitToMenu(): void {
    if (this.session) {
      void this.leaveRoom();
      return;
    }
    // Skor bildirimi dakikada birdi: misafir oynayıp hesap açan, kaydedip bir dakika dolmadan menüye dönen oyuncunun hiç
    // bildirimi gitmiyordu (2026-11-13). Menüye dönerken hemen bildir
    if (this.mode === 'play' && currentAccount()) this.stats.flush(this.world, this.playerTeam);
    const campaign = this.mode === 'play' && this.scenarioId === 'kampanya';
    this.showMainMenu();
    this.menuFree = performance.now();
    if (campaign) this.ads.leftMatch();
  }

  /** keep: dünya zaten arka planda çiziliyorsa görünümleri yeniden kurulmaz (izlenen dünyayla katılma). */
  private enterPlay(w: World, scenarioId: string, keep = false): void {
    this.attachWorld(w, scenarioId, keep);
    this.renderer.viewMinPx = 3;
    this.mode = 'play';
    document.body.classList.remove('hud-off');
    $('app').classList.remove('menu-mode');
    this.menu.close();
    this.pause.close(false);
    this.end.close(false);
    this.login.close();
    this.news.close();
    this.feedback.close();
    this.autosaveClock = 0;
    this.autoOver = this.nextAutoOver;
    this.nextAutoOver = null;
    this.autoNoSlotTold = false;
    this.setTimeScale(1);
    if (scenarioId === 'kampanya') this.ads.enteredMatch();
    this.santaSeen = null;
    if (import.meta.env.DEV && new URLSearchParams(location.search).has('noel')) setTimeout(() => this.noel(), 4000);
    // Deneme (yalnız geliştirmede, adreste ?kar): kar hemen yağmaya başlar
    if (import.meta.env.DEV && new URLSearchParams(location.search).has('kar')) this.renderer.snowfall.startNow();
    // Deneme (?yagmur): üssümüzün üstüne sağanak gelir
    if (import.meta.env.DEV && new URLSearchParams(location.search).has('yagmur')) this.renderer.bringRain();
  }

  /**
   * Google Play kapalı test çağrısı gösterilsin mi: Play uygulamasında (zaten test kullanıcısı), erken erişim ve eski sitede, iPhone ve
   * iPad'de hiç; ötekilerde bir kez (hesapta haber izi, misafirde bu tarayıcıda).
   */
  private playTestDue(): boolean {
    if (IN_PLAY_APP || EARLY || OLD_SITE || currentAccount()?.tester) return false;
    if (/iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)) return false;
    return currentAccount() ? !thanksShown(PLAY_TEST_NOTICE) : !storeGet(PLAY_TEST_GUEST);
  }

  /** Kış güncellemesinin yenilikleri gösterilsin mi: kış döneminde, erken erişimde ve eski sitede değil, bir kez. */
  /**
   * Oylama uyarısı herkese bir kez (2026-12-26, kullanıcı: "herkesin görmesi için sonraki girişlerde pop-up"): misafire ve oyunu vermiş
   * olana da. 2026-12-30'da oylama uzayınca yeni metinle herkese bir kez daha (yeni kimlik). İlk kez gelen misafir o girişte kış yeniliklerini görür, uyarı bir sonraki girişine kalır.
   */
  private pollNoteDue(): boolean {
    if (OLD_SITE || !pollRunning() || this.shownOnce.has(POLL_NOTE) || this.winterDue()) return false;
    return currentAccount() ? !thanksShown(POLL_NOTE) : !storeGet(POLL_NOTE_GUEST) && !this.shownOnce.has(WINTER_NOTICE);
  }

  /** Uyarının son satırı oyuncunun durumuna göre: oyu başka cihazda verilmiş olabilir, önce sunucuya sorulur (en çok 4 sn beklenir). */
  private pollNoteAsk: 'no' | 'wait' | 'ready' = 'no';
  private pollNoteReady(): boolean {
    if (this.pollNoteAsk === 'no') {
      this.pollNoteAsk = currentAccount() ? 'wait' : 'ready';
      const ready = (): void => { this.pollNoteAsk = 'ready'; };
      if (this.pollNoteAsk === 'wait') {
        void loadPoll().then(ready, ready);
        setTimeout(ready, 4000);
      }
    }
    return this.pollNoteAsk === 'ready';
  }

  private showPollNote(): void {
    this.markPollNote();
    const n = pollNote();
    const last = dayBefore(POLL.ends);
    const status = localVote()
      ? L('Daha önce verdiğin oyu artık değiştirebilirsin.', 'You can now change the vote you already cast.')
      : currentAccount() ? L('Henüz oy vermedin, sonucu senin oyun belirleyebilir.', 'You have not voted yet, and your vote could decide it.')
        : L('Oy vermek için ücretsiz bir hesap yeterli.', 'A free account is all you need to vote.');
    this.modals.openNotice(
      L('Oylama bir gün uzadı', 'Voting extended by one day'),
      `<div class="nt-poll"><img src="${import.meta.env.BASE_URL}anket/nesil.webp" alt="" draggable="false"><div>
        <p class="nt-ask">${L('Uçaksavar araçları hemen mi gelsin, 2. nesil uçaklarla mı?', 'Should the anti-aircraft vehicles arrive now, or together with the 2nd-gen aircraft?')}</p>
        <p>${L(`Oylar başa baş gidiyor, bu yüzden oylama ${last} sonuna dek sürecek.`, `The vote is neck and neck, so it now runs until the end of ${last}.`)} ${status}</p>
        <p class="nt-warn">${POLL_WARN}<span><b>${n.head}</b> ${n.text}</span></p></div></div>`,
      [
        { label: L('Tamam', 'OK'), run: () => {} },
        { label: L('Oylamaya bak', 'See the vote'), primary: true, run: () => this.poll.open() },
      ],
    );
  }

  private markPollNote(): void {
    this.shownOnce.add(POLL_NOTE);
    if (currentAccount()) markThanksShown(POLL_NOTE);
    else storeSet(POLL_NOTE_GUEST, '1');
  }

  private winterDue(): boolean {
    if (EARLY || OLD_SITE || !xmasSeason() || this.shownOnce.has(WINTER_NOTICE)) return false;
    return currentAccount() ? !thanksShown(WINTER_NOTICE) : !storeGet(WINTER_GUEST);
  }

  /** Kış güncellemesinin yenilikleri (2026-12-21, kullanıcı: "oyuna girince neler geldiğinden bahsetmeli"). */
  private showWinterNotice(): void {
    this.shownOnce.add(WINTER_NOTICE);
    if (currentAccount()) markThanksShown(WINTER_NOTICE);
    else storeSet(WINTER_GUEST, '1');
    const item = (head: string, text: string) => `<li><b>${head}</b> ${text}</li>`;
    this.modals.openNotice(
      L('Kış güncellemesi geldi', 'The winter update is here'),
      `<img class="nt-cover" src="${import.meta.env.BASE_URL}news/kis-kapak.webp" alt=""><ul class="nt-list">${[
        item(L('Kar ve panayır.', 'Snow and a winter fair.'), L('Haritalar karla kaplandı, kar ara sıra yağıyor, üslerde yılbaşı panayırı kuruldu.', 'The maps are covered in snow, it snows now and then, and every airbase has a winter fair.')),
        item(L('13 yılbaşı görünümü.', '13 holiday looks.'), L('Uçakların onları park ederken de taşır.', 'Your aircraft keep them on, even parked on the apron.')),
        item(L('Günlük görevler ve mağaza.', 'Daily quests and shop.'), L('Biten her görev bir hangar anahtarı; anahtarla günlük mağazadan görünüm alırsın.', 'Every finished quest earns a hangar key; spend keys on looks in the daily shop.')),
        item(L('Arkadaşlarla oyna.', 'Play with friends.'), L('Oda kur, aynı harekâtta en çok 5 taraf.', 'Open a room: up to 5 sides in one campaign.')),
        item(L('Daha canlı üsler.', 'Livelier airbases.'), L('Yer personeli, yeni araçlar, daha ayrıntılı uçaklar ve gerçek kayıtlardan yeni sesler.', 'Ground crew, new vehicles, more detailed aircraft and new sounds from real recordings.')),
      ].join('')}</ul><p class="nt-hint">${L('Gece olunca gökyüzüne bir göz at.', 'And when night falls, keep an eye on the sky.')}</p>`,
      [
        { label: L('Haberi oku', 'Read the news'), run: () => this.news.open('kis-guncellemesi') },
        { label: L('Devam et', 'Continue'), primary: true, run: () => {} },
      ],
    );
  }

  /** Hoş geldin hediyesinin anahtar sayısı (sunucu söyledi, pencere henüz açılmadı); 0: yok. */
  private giftDue = 0;
  /** Bu oturumda açılmış bir kezlik pencereler: iz sunucuya gidene dek de yeniden açılmasın. */
  private readonly shownOnce = new Set<string>();

  /** Hoş geldin hediyesi (net/shop.ts WELCOME_KEYS): hesap başına bir kez. */
  private showGiftNotice(): void {
    const n = this.giftDue;
    this.giftDue = 0;
    if (!currentAccount() || thanksShown(GIFT_NOTICE) || this.shownOnce.has(GIFT_NOTICE)) return;
    this.shownOnce.add(GIFT_NOTICE);
    markThanksShown(GIFT_NOTICE);
    this.modals.openNotice(
      L('Hoş geldin hediyesi', 'A welcome gift'),
      `<div class="nt-gift"><img src="${KEY_IMG}" alt=""><p>${L(`Hesabına <b>${n} hangar anahtarı</b> eklendi.`, `<b>${n} hangar keys</b> have been added to your account.`)}</p></div>
      <p>${L('Günlük mağazada her gün dört yılbaşı görünümü var, anahtarla alırsın. Yeni anahtar günlük görevlerden gelir: biten her görev bir anahtar.',
        'The daily shop has four holiday looks every day, and you buy them with keys. More keys come from daily quests: every finished quest earns one.')}</p>`,
      [
        { label: L('Sonra', 'Later'), run: () => {} },
        { label: L('Mağazayı aç', 'Open the shop'), primary: true, run: () => this.shop.open() },
      ],
    );
  }

  private showPlayTestNotice(): void {
    if (currentAccount()) markThanksShown(PLAY_TEST_NOTICE);
    else storeSet(PLAY_TEST_GUEST, '1');
    const link = (href: string, text: string) => `<a href="${href}" target="_blank" rel="noopener">${text}</a>`;
    this.modals.openNotice(
      L('WarSimBox Google Play’e geliyor', 'WarSimBox is coming to Google Play'),
      `<p>${L(
        'Oyunun Android uygulaması Google Play’de kapalı testte. Herkese açılabilmesi için en az 12 kişinin <b>14 gün</b> boyunca test etmesi gerekiyor. Android telefonun varsa bize yardım et:',
        'The game’s Android app is in a closed test on Google Play. Before it can open to everyone, at least 12 people need to test it for <b>14 days</b>. If you have an Android phone, please help us:',
      )}</p><ol><li>${L(
        `Telefonundaki Play Store’da açık olan Google hesabıyla ${link(PLAY_TEST_GROUP, 'test grubuna katıl')}.`,
        `With the Google account you use in the Play Store on your phone, ${link(PLAY_TEST_GROUP, 'join the test group')}.`,
      )}</li><li>${L(
        `${link(PLAY_TEST_OPTIN, 'Test sayfasında')} “Test kullanıcısı ol”a bas.`,
        `Tap “Become a tester” on the ${link(PLAY_TEST_OPTIN, 'test page')}.`,
      )}</li><li>${L(
        'WarSimBox’ı Google Play’den kur, bir kez aç ve 14 gün silme.',
        'Install WarSimBox from Google Play, open it once and keep it for 14 days.',
      )}</li></ol><p>${L(
        'Uygulama siteyle aynı oyun: hesabınla girince kayıtların ikisinde de aynı. Adımlar Haberler’de de duruyor.',
        'The app is the same game as the website: log in and your saves are the same on both. The steps are in News too.',
      )}</p>`,
      [
        { label: L('Kapat', 'Close'), run: () => {} },
        { label: L('Test grubuna katıl', 'Join the test group'), primary: true, run: () => { window.open(PLAY_TEST_GROUP, '_blank', 'noopener'); } },
      ],
    );
  }

  /** Geri bildirim teşekkürü ve katkı puanının ne işe yaradığı; destekçi seviyelerinin yeni puan çarpanı (shared.ts contribMul). */
  private showFeedbackNotice(): void {
    markThanksShown(FEEDBACK_NOTICE);
    this.modals.openNotice(
      L('Geri bildirimleriniz için teşekkürler', 'Thank you for your feedback'),
      `<p>${L(
        'Son günlerde gönderdiğiniz hata raporları ve öneriler oyunu her gün biraz daha iyi yapıyor. Hepsini tek tek okuyoruz. Gelen her mesajı dikkate alıyoruz ve yapılacaklar listemize ekliyoruz.',
        'The bug reports and ideas you’ve sent lately make the game a little better every day. We read every single one. We take every message into account and add it to our to-do list.',
      )}</p><p>${L(
        'Yazmaya devam edin: Menü → Geri bildirim. Her doğrulanan hata ve kabul edilen öneri size katkı puanı kazandırır.',
        'Keep writing to us: Menu → Feedback. Every confirmed bug and accepted idea earns you contribution points.',
      )}</p><h3>${L('Katkı puanı ne işe yarar?', 'What are contribution points for?')}</h3><ul><li>${L(
        'Doğrulanan hata 50, kabul edilen öneri 30 puan; öneri oyuna girince +20 puan daha.',
        'A confirmed bug is worth 50 points, an accepted idea 30; when the idea makes it into the game, another 20.',
      )}</li><li>${L(
        'Puan topladıkça 13 rütbe boyunca yükselirsin. Rütbe rozetin Profil’inde ve skor tablosunda adının yanında görünür.',
        'As you collect points you climb through 13 ranks. Your rank badge shows in your Profile and next to your name on the leaderboard.',
      )}</li><li>${L(
        '<b>Yeni:</b> destekçi seviyeleri artık kazandığın puanı artırıyor: 1. seviye +%50, 2. seviye +%100, 3. seviye +%150. Herkes günde 3 geri bildirim gönderebilir.',
        '<b>New:</b> supporter levels now boost the points you earn: level 1 +50%, level 2 +100%, level 3 +150%. Everyone can send 3 feedback messages a day.',
      )}</li></ul>`,
      [
        { label: L('Tamam', 'OK'), run: () => {} },
        { label: L('Geri bildirim yaz', 'Send feedback'), primary: true, run: () => this.feedback.open() },
      ],
    );
  }

  /** Dünyayı render ve arayüze bağla (seçimler ve açık pencereler sıfırlanır). keep: aynı dünyanın görünümleri kalır. */
  private attachWorld(w: World, scenarioId: string, keep = false): void {
    const same = keep && this.world === w;
    this.attached = true;
    this.scenarioId = scenarioId;
    this.world = w;
    // Sandbox maçının mevsimi (yoksa takvime göre); yeni dünyanın en yüksek hızını aşan hız kırpılır
    forceSeason(w.rules?.season);
    if (this.timeScale > this.maxSpeed) this.setTimeScale(this.maxSpeed);
    this.lastScale = Math.min(this.lastScale, this.maxSpeed);
    if (scenarioId === 'kampanya') this.quests.attach(w, w.playerTeam);
    else this.quests.detach();
    this.perf.reset();
    if (!same) {
      this.battle.reset();
      this.renderer.setWorld(w);
    }
    this.hangar.hasAircraft = (id) => !aircraftNode(id) || this.world.teams[this.playerTeam].research.hasAircraft(id);
    this.hangar.research = () => this.world.teams[this.playerTeam]?.research ?? null;
    this.hangar.nation = () => this.world.teams[this.playerTeam]?.nation;
    // Mühendislik düğümlerinin adları oyuncunun ülkesine göre (nationTech.ts)
    setTechNation(w.teams[w.playerTeam]?.nation);
    this.nationAskDue = false;
    this.dirty = false;
    // Ana menünün arka planı oyuncu menüdeyken değişir (sahne arkada hazırlandı, başka harita seçildi): açtığı pencere kapanmaz
    if (scenarioId !== 'menu' || this.mode !== 'menu') {
      this.nationSwitch.close();
      this.planner.close();
      this.build.close();
      if (this.modals.isOpen) this.modals.close();
      if (this.hangar.isOpen) this.hangar.close();
    }
    this.interaction = { mode: 'none' };
    this.selectAircraft(null);
    this.selectStructure(null);
    const rig = this.renderer.rig;
    rig.followFn = null;
    rig.stopFly();
    this.hud.onScenarioChanged();
    this.left.render(true);
    const sub = document.querySelector('.brand span');
    if (sub) sub.textContent = w.playerName ? `${L('Komutan', 'Commander')} ${w.playerName}` : '';
  }

  /** Kamera oyuncunun ana üssüne. */
  private focusHome(): void {
    const base = this.world.airbasesOf(this.playerTeam)[0];
    const rig = this.renderer.rig;
    rig.yaw = 0;
    rig.pitch = 58 * (Math.PI / 180);
    if (base) {
      rig.target.set(base.s.pos.x, base.s.pos.y, base.s.pos.z);
      rig.distance = 26000;
    } else {
      rig.target.set(0, 0, 0);
      rig.distance = 250000;
    }
  }

  /**
   * Üsse dön (üst çubuktaki ev düğmesi, G): kamera nerede olursa olsun ana üsse; takip bırakılır. Üs kalmadıysa oyuncunun
   * başka bir yapısına, hiç yapı yoksa söyler. Yön korunur (oyuncu haritada yönünü kaybetmesin), üs ekrana sığar.
   */
  goHome(): void {
    this.homeCount++;
    const rig = this.renderer.rig;
    if (rig.following) rig.release();
    const base = this.world.airbasesOf(this.playerTeam).find((b) => b.s.active) ?? this.world.airbasesOf(this.playerTeam)[0];
    const s = base?.s ?? this.world.structures.find((x) => x.team === this.playerTeam && !x.destroyed);
    if (!s) {
      this.toast(L('Üs ya da yapı kalmadı', 'No base or structure left'));
      return;
    }
    rig.target.set(s.pos.x, s.pos.y, s.pos.z);
    rig.distance = base ? 9000 : 4000;
    rig.pitch = 52 * (Math.PI / 180);
  }

  // ------------------------------------------------------------------ kayıt

  defaultSaveTitle(): string {
    const who = this.world.playerName || L('Senaryo', 'Scenario');
    return `${who} · ${fmtTime(this.world.playTime)}`;
  }

  /** Son kayıttan sonra oyun ilerledi mi. */
  unsavedProgress(): boolean {
    // Çok oyunculu oyun odada kalır (oyunu yöneten cihaz kaydeder)
    if (this.session) return false;
    return this.dirty || !this.lastSave || this.world.time - this.lastSave.gameTime > 2;
  }

  /** Harekât ülkeye geçti (ui/nationSwitch.ts): arayüz yeni ülkeyle yeniden çizilir, çıkarken kaydetmesi sorulur. */
  afterNationSwitch(): void {
    this.dirty = true;
    this.hud.onScenarioChanged();
    this.left.render(true);
  }

  /** Sıradaki otomatik kayda kalan (gerçek saniye). */
  autosaveLeft(): number {
    return AUTOSAVE_SEC - this.autosaveClock;
  }

  ago(real: number): string {
    const s = Math.max(0, (performance.now() - real) / 1000);
    if (s < 60) return L('az önce', 'just now');
    const m = Math.round(s / 60);
    return m < 60 ? L(`${m} dk önce`, `${m} min ago`) : L(`${Math.floor(m / 60)} sa ${m % 60} dk önce`, `${Math.floor(m / 60)} h ${m % 60} min ago`);
  }

  /**
   * Katkı puanı arttıysa (incelenen geri bildirim onaylandı; 2026-11-24) ana menüde kısa bildirim: bu cihazda görülen son puan
   * hesaba göre saklanır (warsim.katki.<ad anahtarı>). Yeni rütbede rütbenin adı söylenir.
   */
  private noteContrib(key: string, points: number): void {
    const store = `warsim.katki.${key}`;
    let seen = 0;
    try {
      seen = Number(localStorage.getItem(store) ?? '0') || 0;
      localStorage.setItem(store, String(points));
    } catch {
      return;
    }
    if (points <= seen || this.mode !== 'menu') return;
    const rank = contribRank(points);
    const name = rankName(rank);
    this.menu.note(rank > contribRank(seen)
      ? L(`Yeni rütbe: ${name}! Geri bildirimin onaylandı, katkı puanın ${points} oldu.`, `New rank: ${name}! Your feedback was approved; you now have ${points} contribution points.`)
      : L(`Geri bildirimin onaylandı: +${points - seen} katkı puanı (toplam ${points}).`, `Your feedback was approved: +${points - seen} contribution points (${points} in total).`), true);
  }

  /**
   * Destekçi bildirimleri (2026-12-02; ana menüde başka pencere yokken, bir kez): aboneliği biten hesaba neyin kalktığı (dönem
   * sonu başına bir kez, warsim.abonelik.<ad>), kurucu destekçiye seviyesinin kalıcı olduğu (warsim.kurucu.<ad>).
   */
  private supportDue: 'ended' | 'founder' | 'tester' | 'testerOff' | null = null;

  private checkSupportNotice(): void {
    const acc = currentAccount();
    this.supportDue = null;
    if (!acc) return;
    const sub = acc.sub;
    if (sub && sub.until > 0 && sub.until <= Date.now() && accountTier(acc) < sub.level && storeGet(`warsim.abonelik.${acc.key}`) !== String(sub.until)) this.supportDue = 'ended';
    else if (acc.tester && !storeGet(`warsim.testpilotu.${acc.key}`)) this.supportDue = 'tester';
    // Rozet penceresi Play uygulamasında açıldıysa indirim orada anılmadı (Play kuralı): sitede ilk girişte ayrıca bir kez
    else if (SUPPORT_ON && testerUntil(acc) && !storeGet(`warsim.testpilotu.indirim.${acc.key}`)) this.supportDue = 'testerOff';
    else if (isFounder(acc) && !storeGet(`warsim.kurucu.${acc.key}`)) this.supportDue = 'founder';
  }

  /**
   * Test pilotu bildirimi (2026-12-09): rozet geldiğinde bir kez teşekkür; sitede (destekçi paketi görünürken) indirim de anılır,
   * kalan süreyle. Play uygulamasında indirimden söz edilmez: uygulama içinden Play dışı ödemeye yönlendirmek yasak.
   */
  private showTesterNotice(acc: Account, badge: boolean): void {
    const until = SUPPORT_ON ? testerUntil(acc) : 0;
    storeSet(`warsim.testpilotu.${acc.key}`, '1');
    if (until) storeSet(`warsim.testpilotu.indirim.${acc.key}`, '1');
    const left = until ? fmtLeft(until - Date.now()) : '';
    const deal = until
      ? `<p>${L(
        `Teşekkür olarak <b>destekçi paketinde %20 indirimin</b> var. İndirim <b>${left}</b> sonra biter; hesap yükseltme penceresinde indirimli fiyatı ve kalan süreyi görürsün.`,
        `As a thank-you, you get <b>20% off the supporter pack</b>. The discount ends in <b>${left}</b>; the upgrade window shows the discounted price and the time left.`,
      )}</p>`
      : '';
    this.modals.openNotice(
      L('Test pilotu', 'Test pilot'),
      `${badge ? `<div class="sp-got">${testerSvg('4.5em')}<p>${L(
        'Google Play kapalı testine katıldığın için hesabına <b>Test pilotu</b> rozeti eklendi. Rozetin profilinde ve skor tablosunda adının yanında görünür.',
        'You joined the Google Play closed test, so your account now has the <b>Test pilot</b> badge. It shows in your profile and next to your name on the leaderboard.',
      )}</p></div>` : `<div class="sp-got">${testerSvg('4.5em')}<p>${L('Google Play kapalı testine katıldığın için teşekkür ederiz.', 'Thank you for joining the Google Play closed test.')}</p></div>`}
      ${deal}
      ${badge ? `<p>${L('Oyunun Android uygulamasının herkese açılmasına yardım ettiğin için teşekkür ederiz!', 'Thank you for helping the game’s Android app open to everyone!')}</p>` : ''}`,
      until
        ? [
          { label: L('Kapat', 'Close'), run: () => {} },
          { label: L('Destekçi paketi', 'Supporter pack'), primary: true, run: () => this.support.open() },
        ]
        : [{ label: L('Devam et', 'Continue'), primary: true, run: () => {} }],
    );
  }

  private showSupportNotice(): void {
    const kind = this.supportDue;
    this.supportDue = null;
    const acc = currentAccount();
    if (!acc || !kind) return;
    if (kind === 'tester' || kind === 'testerOff') {
      this.showTesterNotice(acc, kind === 'tester');
      return;
    }
    const f = founderTier(acc);
    if (kind === 'founder') {
      storeSet(`warsim.kurucu.${acc.key}`, '1');
      this.modals.openNotice(
        L('Kurucu destekçi', 'Founding supporter'),
        `<div class="sp-got">${founderSvg('4.5em')}<p>${L(
          `Destekçi paketini ilk alanlardan olduğun için hesabına seviye rozetinin yanında ayrı bir <b>kurucu destekçi rozeti</b> eklendi. <b>${f}. seviyen kalıcı olarak sende.</b>`,
          `You were one of the first to get the supporter pack, so your account now has a separate <b>founding supporter badge</b> next to your level badge. <b>Your level ${f} is yours for good.</b>`,
        )}</p></div>
        ${f < 3 ? `<p>${L('Üst seviyeye geçerken yalnız fark ödenir.', 'Moving up a level, you pay only the difference.')}</p>` : ''}
        <p>${L('Oyunu ilk destekleyenlerden olduğun için teşekkür ederiz!', 'Thank you for being one of the first to support the game!')}</p>`,
        [{ label: L('Devam et', 'Continue'), primary: true, run: () => {} }],
      );
      return;
    }
    const sub = acc.sub!;
    storeSet(`warsim.abonelik.${acc.key}`, String(sub.until));
    const t = accountTier(acc);
    const lost: string[] = [];
    if (t === 0) lost.push(L('profilindeki ve skor tablosundaki rozet', 'the badge in your profile and on the leaderboard'));
    const old = slotsFor(sub.level) > slotsFor(t);
    if (old) lost.push(L(`fazladan kayıt yerleri (kayıt yerin artık ${slotsFor(t)})`, `the extra save slots (you now have ${slotsFor(t)})`));
    lost.push(L('geri bildirimden kazanılan katkı puanı eki', 'the bonus on contribution points from feedback'));
    lost.push(L('tanıtım arası ayrıcalığı', 'the promo break perk'));
    if (earlyAccess(sub.level) && !earlyAccess(t)) lost.push(L('erken erişim sunucusu', 'early access server'));
    const day = new Date(sub.until).toLocaleDateString(LOCALE, { day: 'numeric', month: 'long' });
    this.modals.openNotice(
      L('Destekçi seviyenin süresi doldu', 'Your supporter level has expired'),
      `<p>${L(`<b>${sub.level}. seviyenin</b> süresi ${day} tarihinde doldu. Bu seviyenin getirdikleri kalktı:`, `Your <b>level ${sub.level}</b> expired on ${day}. Its perks are gone:`)}</p>
      <ul>${lost.map((x) => `<li>${x}</li>`).join('')}</ul>
      ${old ? `<p>${L('Fazladan yerlerdeki kayıtların <b>silinmez</b>: "eski yer" olarak kalır, yüklenir ama üstüne kaydedilmez. Oradan açtığın oyunun son hâlini başka bir yere kaydedebilirsin.', 'The saves in your extra slots are <b>not deleted</b>: they stay as "old slots" that you can load but not overwrite. You can save the latest state of a game you open from there in another slot.')}</p>` : ''}
      ${f ? `<p>${L(`Kalıcı destekçi seviyen (${f}. seviye) sende kalır.`, `Your permanent supporter level (level ${f}) stays yours.`)}</p>` : ''}
      <p>${L('Desteğin için teşekkür ederiz!', 'Thank you for your support!')}</p>`,
      SUPPORT_ON
        ? [
          { label: L('Destekçi paketi', 'Supporter pack'), primary: true, run: () => this.support.open(sub.level) },
          { label: L('Kapat', 'Close'), run: () => {} },
        ]
        : [{ label: L('Kapat', 'Close'), primary: true, run: () => {} }],
    );
  }

  /**
   * Kayda girerken (ana menü ve duraklatma menüsü): oyunun otomatik kaydı için yer yoksa önce sorulur (askAutoSlot). Eski yerdeki
   * kayıt (2026-12-02; yer, kayıt yeri sayısının dışında: abonelik bitti ya da eski hesap düzeni) yüklenir ama üstüne
   * kaydedilmez: oyunun son hâlinin nereye yazılacağı söylenir. Gerekmiyorsa hemen girer.
   */
  async openSaveFrom(list: SaveMeta[], m: SaveMeta | undefined, go: () => void): Promise<void> {
    const n = saveSlotCount();
    this.nextAutoOver = null;
    if (!m || !currentAccount()) {
      go();
      return;
    }
    if (m.sandbox && !sandboxAccess(accountTier())) {
      this.showSandboxLocked(true);
      return;
    }
    if (this.opening) return;
    // Harekâtı listede yazmayan eski kayıtlar: öteki otomatik kayıtlar bu harekâtın mı, kayıtların içinden okunur
    const others = replaceableAutos(list, n).filter((x) => x !== m);
    if (others.some((x) => !x.campaign || !m.campaign)) {
      this.opening = true;
      await knowCampaigns([m, ...others]);
      this.opening = false;
    }
    const auto = autoSlotFor(list, { campaign: m.campaign ?? legacyCampaign(m.id), playerName: m.playerName }, n, saveKeepCount());
    if (!isOldSlot(m, n)) {
      if (auto !== null) go();
      else this.askAutoSlot(list, go, L('Üstüne yaz ve devam et', 'Overwrite and continue'), L('Otomatik kayıtsız devam et', 'Continue without autosave'));
      return;
    }
    this.modals.openNotice(
      L('Eski kayıt yeri', 'Old save slot'),
      `<p>${L(`Bu kayıt <b>${m.slot}. yerde</b>. Bu yer artık kayıt yerlerinin dışında (${n} kayıt yerin var): kayıt açılır ama <b>üstüne kaydedilmez</b>.`,
        `This save is in <b>slot ${m.slot}</b>, which is now outside your save slots (you have ${n}): the save opens, but it <b>is not overwritten</b>.`)}</p>
      <p>${auto !== null
        ? L(`Oyunun son hâli otomatik kayıtla <b>${auto}. yere</b> yazılır; Menü → Kaydet'ten başka bir yere de kaydedebilirsin.`, `The latest state of the game is autosaved to <b>slot ${auto}</b>; you can also save to another slot with Menu → Save.`)
        : L('Boş kayıt yeri yok: bu oyun otomatik kaydedilmez. İlerlemeni korumak için Menü → Kaydet\'ten bir yerin üstüne yaz ya da Kayıtlar\'dan birini sil.', 'There is no free save slot, so this game will not autosave. To keep your progress, overwrite a slot with Menu → Save or delete one in Saves.')}</p>`,
      [
        { label: L('Oyuna gir', 'Enter the game'), primary: true, run: go },
        { label: L('Vazgeç', 'Cancel'), run: () => {} },
      ],
    );
  }

  /**
   * Otomatik kayıt için boş yer yok (yeni harekât ya da kayıttan devam): oyuncu en eski otomatik kaydın üstüne yazılmasını
   * onaylar, otomatik kayıtsız girer ya da ana menüde Kayıtlar'ı açar. Elle alınan kayıtlar önerilmez.
   */
  askAutoSlot(list: SaveMeta[], go: () => void, overLabel: string, goLabel: string): void {
    const n = saveSlotCount();
    const old = replaceableAutos(list, n)[0];
    const full = L('Kayıt yerlerinin hepsi dolu.', 'All your save slots are full.');
    const free = L(
      'Kayıtlar\'dan birini silersen otomatik kayıt kendiliğinden başlar; oyunun içinden de silebilirsin (Menü → Kayıtlar).',
      'Delete one in Saves and autosave starts by itself; you can also do that during the game (Menu → Saves).',
    );
    this.modals.openNotice(
      L('Otomatik kayıt için boş yer yok', 'No free slot for autosave'),
      old
        ? `<p>${full} ${L(`Bu oyunun otomatik kaydı <b>${old.slot}. yerdeki</b> eski otomatik kaydın üstüne yazılsın mı?`, `Should this game autosave over the old autosave in <b>slot ${old.slot}</b>?`)}</p>
        <p class="nt-save"><b>${esc(old.title)}</b><small>${saveInfo(old)}</small></p>
        <p>${L('Eski oyuna devam etmek istiyorsan üstüne yazma.', 'If you still want to continue the old game, do not overwrite it.')} ${free}</p>`
        : `<p>${full} ${L('Böyle girersen oyun otomatik kaydedilmez.', 'If you go on like this, the game will not autosave.')}</p><p>${free}</p>`,
      [
        ...(old ? [{ label: overLabel, primary: true, run: () => { this.nextAutoOver = old.id; go(); } }] : []),
        ...(this.mode === 'menu' ? [{ label: L('Kayıtları aç', 'Open saves'), primary: !old, run: () => this.menu.openSaves() }] : []),
        { label: goLabel, run: go },
      ],
    );
  }

  /**
   * Kayıt yerlerinden önceki fazla kayıtlar: sunucu silme tarihini verdiyse (savesCleanupBy) uyarı her girişte (oyun açılınca
   * ve hesaba girince) gösterilir, ana menüde başka pencere yokken.
   */
  async checkSaveCleanup(): Promise<void> {
    // Test pilotu: Play uygulamasından giren hesap işaretlenir, işaretli hesabın indirimi bu girişte başlar (gerekiyorsa tek istek)
    if ((await noteTester(IN_PLAY_APP)) && this.mode === 'menu') this.menu.render();
    this.checkSupportNotice();
    const acc = currentAccount();
    if (!acc) return;
    const list = await listSaves(acc.key).catch(() => null);
    if (!list || !savesCleanupBy()) return;
    this.cleanupDue = { by: savesCleanupBy()!, count: list.length };
  }

  private showCleanup(): void {
    const c = this.cleanupDue!;
    this.cleanupDue = null;
    const n = saveSlotCount();
    const keep = saveKeepCount();
    if (c.count <= keep) return;
    const k = c.count - keep;
    this.modals.openNotice(
      k === 1 ? L('Bir kaydını sil', 'Delete one save') : L(`${k} kaydını sil`, `Delete ${k} saves`),
      // Temel yer sayısı indi (2026-11-21'de 4 → 3, 2026-11-25'te 3 → 2): eski hesaplara nedeni de söylenir
      `${n === SAVE_SLOTS_BASE ? `<p>${L(`Kayıt yeri sayısı artık <b>${SAVE_SLOTS_BASE}</b>.`, `The number of save slots is now <b>${SAVE_SLOTS_BASE}</b>.`)}${keep > n ? L(` Eski hesaplarda üçüncü kayıt silinmez: yüklenir, üstüne yazılmaz.`, ` Older accounts keep a third save: it can be loaded but not overwritten.`) : ''}</p>` : ''}
      <p>${overText(n, c.count, c.by, keep)}</p>`,
      [
        { label: L('Kayıtları aç', 'Open saves'), primary: true, run: () => this.menu.openSaves() },
        { label: L('Sonra', 'Later'), run: () => {} },
      ],
    );
  }

  /**
   * Hesaba kaydet (giriş yoksa false). Elle kayıtta yer verilir; otomatikte yer kayıt listesinden seçilir (saveSlots.ts
   * autoSlotFor). Otomatik kayıt için boş yer yoksa kaydedilmez, oyuncuya bir kez söylenir.
   */
  async saveNow(kind: SaveKind, title?: string, slot?: number): Promise<boolean> {
    return (await this.writeNow(kind, title, slot)) !== null;
  }

  /** saveNow gibi; yazılan kaydın kimliğini verir (yazılamadıysa null). */
  private async writeNow(kind: SaveKind, title?: string, slot?: number): Promise<string | null> {
    const acc = currentAccount();
    if (!acc || this.mode !== 'play') return null;
    try {
      if (kind === 'auto') {
        // Yalnız bu harekâtın önceki otomatik kaydının ya da oyuncunun onayladığı kaydın üstüne (2026-12-12)
        const key: AutoKey = { campaign: this.world.campaignId, playerName: this.world.playerName };
        const list = await listSaves(acc.key);
        const mine = replaceableAutos(list, saveSlotCount()).filter((m) => isOwnAuto(m, key));
        // Harekâtı yazmayan, yalnız adı tutan eski kayıt: kendi kaydı yoksa içine bakılır
        if (key.campaign && mine.length && !mine.some((m) => m.campaign)) await knowCampaigns(mine);
        const s = autoSlotFor(list, key, saveSlotCount(), saveKeepCount(), this.autoOver);
        if (s === null) {
          if (!this.autoNoSlotTold) this.toast(L('Otomatik kayıt alınamadı: boş kayıt yeri yok. Menü → Kayıtlar\'dan birini silebilirsin.', 'Could not autosave: no free save slot. You can delete one in Menu → Saves.'), true);
          this.autoNoSlotTold = true;
          this.autosaveClock = 0;
          return null;
        }
        slot = s;
        this.autoNoSlotTold = false;
      }
      if (slot === undefined) return null;
      const d = serializeWorld(this.world, this.scenarioId);
      const rig = this.renderer.rig;
      d.camera = { x: rig.target.x, z: rig.target.z, distance: rig.distance, yaw: rig.yaw, pitch: rig.pitch };
      const { cloud, meta } = await writeSave(acc.key, title ?? this.defaultSaveTitle(), kind, d, slot);
      this.lastSave = { real: performance.now(), gameTime: this.world.time, kind };
      this.dirty = false;
      this.autosaveClock = 0;
      // Kayıtla birlikte skor da bildirilir (misafirken oynanıp hesap açılınca alınan ilk kayıt dahil)
      this.stats.flush(this.world, this.playerTeam);
      if (!cloud) this.toast(L('Bu cihaza kaydedildi; bağlantı gelince buluta yüklenecek', 'Saved on this device; it will upload when you are online'));
      else this.toast(kind === 'auto' ? L('Otomatik kayıt alındı', 'Autosaved') : L('Oyun kaydedildi', 'Game saved'));
      return meta.id;
    } catch (e) {
      this.toast(`${L('Kayıt başarısız', 'Save failed')}: ${(e as Error).message}`, true);
      return null;
    }
  }

  /** Grafik bağlantısı ekranı: harekât hesaba kaydedilebilir mi. */
  canSave(): boolean {
    return !!currentAccount() && this.mode === 'play';
  }

  /** Grafik bağlantısı geri gelmedi: otomatik kayıt yerine kaydet, kimliğini ver (sayfa yeniden yüklenince o açılır). */
  saveForReload(): Promise<string | null> {
    return this.writeNow('auto', `${L('Otomatik', 'Auto')} · ${this.defaultSaveTitle()}`);
  }

  /** Sayfayı yeniden yükle (oyuncu seçti): kaydedilmemiş ilerleme sorusu sorulmaz. */
  reloadPage(): void {
    this.reloading = true;
    this.leavePage(() => location.reload());
  }

  /** Grafik bağlantısı geri geldi (three.js her şeyi yeniden yükler): oyun kaldığı yerden akar. */
  glRestored(): void {
    const light = takeGlTold();
    if (light) this.renderer.applyGraphics(true);
    // Harekât açılırken koptuysa onun bekleyen işi de çalışır
    const next = this.afterWarm;
    this.afterWarm = () => {
      next?.();
      this.toast(light ? this.lightText() : L('Grafik bağlantısı geri geldi', 'Graphics connection restored'));
    };
    // Gölgelendiriciler ve zemin yükleme ekranında yeniden hazırlanır: hepsi tek karede verilince zayıf telefon yine çöküyordu
    this.warmUp(L('Grafik geri geliyor…', 'Bringing the graphics back…'));
  }

  private lightText(): string {
    return L('Ekran kartı oyuna yetişemedi, oyun hafif çizime geçti. Ayarlar → Grafik’ten değiştirebilirsin.',
      'The graphics chip could not keep up, so the game switched to lighter graphics. You can change it in Settings → Graphics.');
  }

  /** Yükleme ekranı kalkalı 20 sn olmadı (glLost.ts: açılışta çöken cihaz doğrudan en hafif çizime geçer). */
  get justStarted(): boolean {
    return !!this.waiting || this.warming || performance.now() - this.warmedAt < 20000;
  }
  private warmedAt = 0;

  /** Ana menünün arkasında harita yerine resim durur: sahne hazırlanırken ve en hafif çizimde (glGuard.ts) hep. */
  private get flatMenu(): boolean {
    return this.mode === 'menu' && (!!this.waiting || glLevel() === 2);
  }

  /** Oyuncunun kollarının evresi: dönüşe geçen kol kısa bildirimle söylenir (neden panelde de yazar; 2026-11-21 oyuncu bildirimi). */
  private flightPhases = new Map<number, string>();
  private flightWatchAt = 0;
  /** Noel Baba (sim/santa.ts): gelişi bir kez duyurulur; anahtar isteği bağlantı yoksa yeniden denenir. */
  private santaSeen: Aircraft | null = null;
  private santaClaimAt = -1;
  private santaClaimTries = 0;

  /**
   * Yılbaşı sürprizi: Noel Baba geldi mi, düşürüldü mü. Oyuncu düşürdüyse (mağaza açıkken, harekâtta, hesapla) günde bir kez SANTA_KEYS
   * hangar anahtarı (sunucu sayar); botun düşürmesi anahtar vermez.
   */
  private watchSanta(): void {
    const sky = this.world.santa;
    const cur = sky.current;
    if (cur !== this.santaSeen) {
      this.santaSeen = cur;
      if (cur) {
        this.toast(SHOP
          ? L(`Gökte çan sesleri: Noel Baba kızağıyla haritada! Sabah olmadan düşürürsen ${SANTA_KEYS} hangar anahtarı kazanırsın.`,
            `Sleigh bells in the sky: Santa is over the map! Bring him down before dawn to win ${SANTA_KEYS} hangar keys.`)
          : L('Gökte çan sesleri: Noel Baba kızağıyla haritada! Sabah olmadan yakalayabilir misin?', 'Sleigh bells in the sky: Santa is over the map! Can you catch him before dawn?'));
      }
    }
    if (this.santaClaimAt >= 0 && performance.now() >= this.santaClaimAt) this.claimSantaKeys();
    const d = sky.down;
    if (!d) return;
    sky.down = null;
    if (d.team !== this.playerTeam) {
      this.toast(L(`${d.callsign} Noel Baba'nın kızağını düşürdü. Rakipler anahtar almaz; hediyeler herkese!`,
        `${d.callsign} brought down Santa's sleigh. Rivals get no keys; the presents are for everyone!`));
      return;
    }
    if (!SHOP) {
      this.toast(L('Noel Baba\'nın kızağını düşürdün! Hediyeler gökten yağıyor.', 'You brought down Santa\'s sleigh! Presents are raining from the sky.'));
      return;
    }
    if (this.world.teams[this.playerTeam]?.sandbox) {
      this.toast(L('Noel Baba\'nın kızağını düşürdün! Sandbox maçında anahtar verilmez.', 'You brought down Santa\'s sleigh! Sandbox matches give no keys.'));
      return;
    }
    if (!currentAccount()) {
      this.toast(L('Noel Baba\'nın kızağını düşürdün! Anahtarlar hesapla kazanılır: giriş yaparsan bir dahaki sefere senin.',
        'You brought down Santa\'s sleigh! Keys need an account: log in and the next ones are yours.'));
      return;
    }
    this.santaClaimTries = 0;
    this.claimSantaKeys();
  }

  /** Noel Baba'ya önleme kaldırılacak üs: oyuncunun hazır avcısı olan, ona en yakın sağlam hava üssü (yoksa null). */
  santaBase(ac: Aircraft): Airbase | null {
    let best: Airbase | null = null;
    let bd = Infinity;
    for (const s of this.world.structures) {
      const b = s.airbase;
      if (!b || s.team !== this.playerTeam || s.destroyed) continue;
      if (!b.inventory.some((a) => a.status === 'ready' && SPECS[a.specId]?.airDuty)) continue;
      const d = Math.hypot(s.pos.x - ac.pos.x, s.pos.z - ac.pos.z);
      if (d < bd) {
        bd = d;
        best = b;
      }
    }
    return best;
  }

  private claimSantaKeys(): void {
    this.santaClaimAt = -1;
    void claimSanta().then(
      (fresh) => this.toast(fresh
        ? L(`Noel Baba'nın kızağını düşürdün! +${SANTA_KEYS} hangar anahtarı`, `You brought down Santa's sleigh! +${SANTA_KEYS} hangar keys`)
        : L('Noel Baba\'nın kızağını düşürdün! Bugünün anahtarlarını zaten almıştın (günde bir kez).', 'You brought down Santa\'s sleigh! You already got today\'s keys (once a day).')),
      (e: unknown) => {
        // Bağlantı yoksa yarım dakikada bir yeniden (en çok 20 kez; oyun kapanırsa ödül gider)
        if (e instanceof ApiError && e.code === 'offline' && this.santaClaimTries++ < 20) {
          if (this.santaClaimTries === 1) this.toast(L('Bağlantı yok: anahtarlar bağlantı gelince eklenecek.', 'No connection: the keys will be added once you are online.'));
          this.santaClaimAt = performance.now() + 30000;
          return;
        }
        this.toast(`${L('Anahtarlar alınamadı', 'Could not get the keys')}: ${(e as Error).message}`, true);
      },
    );
  }

  /**
   * Deneme (yalnız geliştirmede çağrılır: konsoldan game.noel() ya da adreste ?noel): gündüzse saat geceye alınır, Noel Baba hemen gelir
   * ve kamera onu izler. Simülasyonun gecesi zorlanır (forceNight); gün döngüsü ayarı kapalıysa gök gündüz kalır.
   */
  noel(): void {
    if (this.mode !== 'play') return;
    const r = this.renderer;
    if (!r.nightNow && !this.world.rules?.clock) {
      const h = dayHour(this.world.time, r.clockShift);
      r.clockShift += (((22 - h) % 24) + 24) % 24;
      r.nightNow = true;
    }
    this.world.santa.forceNight = true;
    const ac = this.world.run(() => this.world.santa.summon(this.world));
    this.follow(ac.id);
    this.renderer.rig.distance = 900;
  }

  private watchFlights(): void {
    const now = performance.now();
    if (now < this.flightWatchAt) return;
    this.flightWatchAt = now + 500;
    const seen = new Set<number>();
    for (const f of this.world.flights) {
      if (f.team !== this.playerTeam) continue;
      seen.add(f.id);
      const prev = this.flightPhases.get(f.id);
      if (prev !== undefined && prev !== f.phase && f.phase === 'egress') {
        const why = f.rtbReason ? `: ${f.rtbReason}` : '';
        this.toast(L(`${f.name} kolu üsse dönüyor${why}`, `${f.name} flight is returning to base${why}`));
      }
      this.flightPhases.set(f.id, f.phase);
    }
    for (const id of this.flightPhases.keys()) if (!seen.has(id)) this.flightPhases.delete(id);
    this.watchFactories();
    this.watchTreasury();
  }

  /** Teslim bekleyen fabrikalar (bildirildi): yeni bekleme başlayınca bir kez kısa uyarı (2026-12-08, oyuncu bildirimi #73). */
  private stalledFactories = new Set<number>();

  private watchFactories(): void {
    const now = new Set<number>();
    for (const s of this.world.structures) {
      const f = s.factory;
      if (s.team !== this.playerTeam || !f?.stalled) continue;
      now.add(s.id);
      if (this.stalledFactories.has(s.id)) continue;
      const name = SPECS[f.queue[0]?.specId]?.name ?? '';
      this.toast(f.stalled === 'full'
        ? L(`${s.name}: ${name} teslim edilemiyor, bütün hangarlar dolu`, `${s.name}: ${name} cannot be delivered, every hangar is full`)
        : L(`${s.name}: ${name} teslim edilemiyor, sağlam hava üssü yok`, `${s.name}: ${name} cannot be delivered, no working airbase`), true);
    }
    this.stalledFactories = now;
  }

  private cashWorld: World | null = null;
  private cashArmed = false;

  /**
   * Kasa azaldı (basic sandbox mode, 2026-12-15): para başta girilen tutarın onda birinin altına inince nereden yenileneceğini bir kez
   * söyler. Kasa dörtte birin üstüne çıkınca yeniden kurulur; 0 kr ile başlayan ya da az parayla yüklenen oyunda hemen çıkmaz.
   */
  private watchTreasury(): void {
    if (this.cashWorld !== this.world) {
      this.cashWorld = this.world;
      this.cashArmed = false;
    }
    const to = this.world.refillTo(this.playerTeam);
    if (to === null) return;
    const money = this.world.teams[this.playerTeam].money;
    if (money > to * 0.25) this.cashArmed = true;
    else if (this.cashArmed && money < to * 0.1) {
      this.cashArmed = false;
      this.toast(L(`Kasan azaldı. Hazine penceresinden yeniden ${fmtMoney(to)} yapabilirsin.`, `Your treasury is low. You can bring it back to ${fmtMoney(to)} in the Treasury window.`));
    }
  }

  toast(text: string, bad = false): void {
    const el = $('toast');
    el.textContent = text;
    el.classList.toggle('bad', bad);
    el.classList.remove('hidden');
    window.clearTimeout(this.toastTimer);
    this.toastTimer = window.setTimeout(() => el.classList.add('hidden'), bad ? 5000 : 2600);
  }

  get playerTeam(): number {
    return this.world.playerTeam;
  }

  /** Çalışan her komut, sonucu ve takımı (deneme betikleri, arayüz). */
  onCommand: ((cmd: Command, result: CommandResult, team: number) => void) | null = null;

  /**
   * Çok oyunculuda ağ katmanı bağlar: komutu gönderir ve `{ ok: true, pending: true }` döner, komut burada çalışmaz. Komut sonra her
   * istemcide aynı adımda `runIssued(koltuğun takımı, komut)` ile çalışır. Boşken (tek oyunculu) `issue` komutu hemen çalıştırır.
   */
  sendCommand: ((cmd: Command) => CommandResult) | null = null;

  /**
   * Oyuncunun dünyayı değiştiren her işi buradan geçer (sim/commands.ts). Tek oyunculuda komut hemen çalışır ve sonucu döner. Çok
   * oyunculuda `sendCommand`'a gider; sonucu bekleyen yerler (`// çok oyunculu: sonuç sonra gelir`) sonucu komutun çalıştığı adımda alır.
   */
  issue(cmd: Command): CommandResult {
    if (this.sendCommand) return this.sendCommand(cmd);
    return this.runIssued(this.playerTeam, cmd);
  }

  /** Komutu bu dünyada, verilen takım adına çalıştırır: tek oyunculuda `issue`, çok oyunculuda ağdan gelen komut kendi adımında. */
  runIssued(team: number, cmd: Command): CommandResult {
    const r = runCommand(this.world, team, cmd);
    this.onCommand?.(cmd, r, team);
    if (this.session && team === this.playerTeam) this.roomResult(cmd, r);
    return r;
  }

  get selectedAircraft(): Aircraft | null {
    return this.selectedAircraftId !== null ? this.world.aircraftById(this.selectedAircraftId) ?? null : null;
  }

  get selectedStructure(): Structure | null {
    return this.selectedStructureId !== null ? this.world.structureById(this.selectedStructureId) ?? null : null;
  }

  /**
   * Hazır senaryo: it dalaşı, saldırı denemeleri, 1 düşmanlı harekât. Oyuncu arayüzünde yok (kafa karıştırıyordu, 2026-11-05);
   * test betikleri, video kayıt kipi ve ölçüm araçları koddan çağırır (konsoldan da: game.loadScenario('b17_raid')).
   */
  loadScenario(id: string): void {
    const sc = SCENARIOS.find((s) => s.id === id);
    if (!sc) return;
    // Hazır senaryolar Anakara'da kurulu
    this.withMap('anakara', MAP_BASE, () => {
      const w = new World();
      w.run(() => sc.build(w));
      this.enterPlay(w, id);
      this.lastSave = null;
      const rig = this.renderer.rig;
      // Kamera: oyuncunun uçakları varsa onların üstüne, yoksa ana üsse
      const mine = this.world.aircraft.filter((a) => a.team === this.playerTeam);
      if (mine.length && sc.group !== 'harekat') {
        const c = mine.reduce((s, a) => ({ x: s.x + a.pos.x / mine.length, z: s.z + a.pos.z / mine.length }), { x: 0, z: 0 });
        rig.target.set(c.x, 0, c.z);
        rig.distance = 9000;
      } else this.focusHome();
    });
  }

  selectAircraft(id: number | null): void {
    this.selectedAircraftId = id;
    this.renderer.selectedAircraftId = id;
    const ac = id !== null ? this.world.aircraftById(id) : undefined;
    this.renderer.routeFlightId = ac?.flight?.id ?? null;
    if (id !== null) this.selectStructure(null, false);
    if (this.renderer.rig.following && id !== null) this.follow(id);
    // Telefonda seçim bilgisi sağ panelde: kapalıysa açılır
    if (id !== null) this.layout.reveal('right');
  }

  selectStructure(id: number | null, render = true): void {
    this.selectedStructureId = id;
    this.renderer.selectedStructureId = id;
    if (id !== null) {
      this.selectedAircraftId = null;
      this.renderer.selectedAircraftId = null;
      this.renderer.routeFlightId = null;
      this.layout.reveal('left');
    }
    if (render) this.left.render(true);
  }

  selectFlight(fl: FlightGroup): void {
    const lead = fl.leader() ?? fl.alive[0];
    if (lead) this.selectAircraft(lead.id);
    this.renderer.routeFlightId = fl.id;
    if (lead) {
      const rig = this.renderer.rig;
      rig.flyTo(new Vector3(lead.pos.x, groundLevel(lead.pos.x, lead.pos.z), lead.pos.z), rig.distance > 16000 ? 6000 : rig.distance);
    }
  }

  focusStructure(s: Structure): void {
    this.selectStructure(s.id);
    this.renderer.rig.flyTo(s.pos, this.focusDistance(s));
  }

  /** Yapıya bakış uzaklığı (türüne göre yakın plan). */
  private focusDistance(s: Structure): number {
    return s.kind === 'airbase' ? 4200 : s.kind === 'factory' ? 1900 : s.def.category === 'city' ? 650 : 1000;
  }

  /** Çift tık: kendi yapımıza kamera uçar; uçağa çift tık onu takip eder. */
  private handleDoubleClick(x: number, y: number): void {
    if (this.interaction.mode !== 'none') return;
    const hit = this.renderer.pick(x, y);
    if (hit?.kind === 'structure') {
      this.selectStructure(hit.s.id);
      this.renderer.rig.flyTo(hit.s.pos, this.focusDistance(hit.s));
    } else if (hit?.kind === 'aircraft') {
      this.selectAircraft(hit.ac.id);
      this.follow(hit.ac.id);
    }
  }

  follow(id: number): void {
    this.followId = id;
    const rig = this.renderer.rig;
    rig.followFn = () => {
      const a = this.world.aircraftById(id);
      return a && a.status !== 'dead' ? this.renderer.viewPos(a) : null;
    };
    rig.followMin = () => this.renderer.closest(id);
    if (rig.distance > 8000) rig.distance = 1200;
  }

  /** Kolu üsse geri çağır. */
  recallFlight(fl: FlightGroup): void {
    this.issue({ op: 'recall', flight: fl.id });
  }

  /** Avcı kendi kolunda emir alabilir mi: havada, silahlı, kopmamış, kolu görevde. */
  canOrder(ac: Aircraft): boolean {
    return ac.team === this.playerTeam && this.world.canOrder(ac);
  }

  /**
   * Dönüşteki avcı kolu (2026-12-12, oyuncu bildirimi #89): "Hedef ver" bütün kolu yeniden dövüşe gönderir (world.redirectFlight).
   * why: neden gönderilemez (null = gönderilebilir). Uçak dönüşteki bir avcı kolunda değilse null.
   */
  returnOrder(ac: Aircraft): { fl: FlightGroup; why: string | null } | null {
    const fl = ac.flight;
    if (!fl || ac.team !== this.playerTeam || ac.status !== 'flying' || !ac.airborne || !this.world.returningFighters(fl)) return null;
    return { fl, why: ac.brain.detached ? ac.brain.detachReason : this.world.redirectBlock(fl) };
  }

  /** Hedef verme: oyuncu sıradaki dokunuşla düşman uçağını seçer. Dönüşteki kol gönderilemiyorsa nedenini söyler. */
  beginAirOrder(acId: number): void {
    const ac = this.world.aircraftById(acId);
    const back = ac && this.returnOrder(ac);
    if (back?.why) {
      this.toast(L(`${back.fl.name} kolu dövüşe dönemez: ${back.why}`, `${back.fl.name} flight cannot go back to fight: ${back.why}`), true);
      return;
    }
    this.planner.close();
    this.interaction = { mode: 'pickAir', acId };
  }

  /** Avcıya hava hedefi ver (kol o avcıya bu hedefi atar; hedef düşünce kol yeniden seçer). */
  orderTarget(ac: Aircraft, e: Aircraft): void {
    const r = this.issue({ op: 'airOrder', ac: ac.id, target: e.id });
    // çok oyunculu: sonuç sonra gelir
    if (r.text) this.toast(r.text);
  }

  clearOrder(ac: Aircraft): void {
    this.issue({ op: 'clearOrder', ac: ac.id });
  }

  /** Oyuncunun saldırı koluna (yatay bombardıman, pike, taarruz) yeni hedef verilebilir mi (world.canRetargetStrike). */
  canRetarget(fl: FlightGroup | null | undefined): fl is FlightGroup {
    return !!fl && fl.team === this.playerTeam && this.world.canRetargetStrike(fl);
  }

  /** Yeni hedef: oyuncu sıradaki dokunuşla düşman yapısını seçer (2026-12-11, oyuncu bildirimi #68). */
  beginStrikeOrder(flightId: number): void {
    this.planner.close();
    this.interaction = { mode: 'pickStrike', flightId };
  }

  toggleFollow(): void {
    const rig = this.renderer.rig;
    if (rig.following) rig.release();
    else if (this.selectedAircraftId !== null) this.follow(this.selectedAircraftId);
  }

  /** En yüksek oyun hızı: 4× (2026-11-10 kararı); sandbox maçında kural seçilmişse 8× (2026-12-14). */
  get maxSpeed(): number {
    return this.mode === 'play' ? this.world.rules?.maxSpeed ?? MAX_SPEED : MAX_SPEED;
  }

  /** Oyun hızı: duraklat, 1×, 2×, 4× (sandbox'ta 8×). */
  setTimeScale(n: number): void {
    // Çok oyunculuda hız odanın (chooseSpeed): pencerelerin ve öğreticinin istekleri yalnız göstergeyi odanın hızına eşitler
    if (this.session) n = this.session.speedNow;
    n = Math.min(n, this.maxSpeed);
    this.timeScale = n;
    if (n > 0) this.lastScale = n;
  }

  /** Oyuncunun seçtiği hız (üst çubuk, tuşlar). Çok oyunculuda odaya gider: kuran (kuran odada yoksa oyunu yöneten) değiştirir. */
  chooseSpeed(n: number): void {
    const s = this.session;
    if (!s) {
      this.setTimeScale(n);
      return;
    }
    if (!s.leads) {
      this.toast(L('Oyunun hızını odayı kuran belirler.', 'The host sets the game speed.'));
      return;
    }
    s.setSpeed(Math.min(n, MAX_SPEED));
  }

  togglePause(): void {
    this.chooseSpeed(this.timeScale === 0 ? this.lastScale : 0);
  }

  /** İptal düğmesi, Esc, sağ tık: yol çiziminde önce başlangıç noktasını bırakır, sonra kipten çıkar. */
  cancelStep(): void {
    const it = this.interaction;
    if (it.mode === 'road' && it.start) {
      it.start = null;
      this.refreshBuild();
      return;
    }
    this.cancelInteraction();
  }

  /** Yerleşim ızgarası: açıkken yapı ızgarada gezer (şehir yapıları yola dizilir), kapalıyken serbest. */
  buildGrid = ((): boolean => {
    try {
      return localStorage.getItem(GRID_KEY) !== '0';
    } catch {
      return true;
    }
  })();

  toggleGrid(): void {
    this.buildGrid = !this.buildGrid;
    try {
      localStorage.setItem(GRID_KEY, this.buildGrid ? '1' : '0');
    } catch { /* gizli pencere: yalnız bu oturum */ }
    this.refreshBuild();
  }

  /** Yer seçme ya da yol çizme biter: hayalet, yol önizlemesi ve ızgara kalkar. */
  stopPlacing(): void {
    this.interaction = { mode: 'none' };
    this.renderer.ghost = null;
    this.renderer.roadGhost = null;
    this.renderer.gridFrame = null;
  }

  /** Yer seçerken şeritteki makete basıldı: yapıyı bırak, rafı o yapının sekmesiyle aç. */
  backToShelf(): void {
    const it = this.interaction;
    if (it.mode !== 'road' && (it.mode !== 'build' || it.move !== undefined)) return;
    const tab = buildTabOf(it.mode === 'road' ? 'road' : it.kind);
    this.stopPlacing();
    this.build.open(tab);
  }

  cancelInteraction(): void {
    const mode = this.interaction.mode;
    if (mode === 'build' || mode === 'road') this.build.close();
    this.stopPlacing();
    // Haritadan seçim bitince planlayıcının düğmeleri ("Ekleniyor… (Esc bitir)") eski hâlinde kalmasın
    if ((mode === 'pickTarget' || mode === 'pickWaypoint') && this.planner.isOpen) this.planner.refresh();
  }

  beginBuild(kind: StructureKind): void {
    this.planner.close();
    this.renderer.roadGhost = null;
    this.interaction = { mode: 'build', kind, heading: 0, face: 0, x: 0, z: 0, px: 0, pz: 0, ok: false };
  }

  /** Şehir binasını taşı ya da döndür: inşa kipi, ama yerleştirince bina yeni yerine geçer (bedel kuruluşun beşte biri). */
  beginMove(s: Structure): void {
    this.planner.close();
    this.renderer.roadGhost = null;
    // Yolun yanındaki bina: yön yolun açısından sayılır (refreshBuild), 15°'lik adıma oturur; yolsuz yerdeki kendi yönüyle
    const road = this.roadFor(s.kind, s.pos.x, s.pos.z);
    const turn = Math.PI * 2;
    const rel = road ? ((((s.heading - lotAt(road, road.s, road.side, 0).heading) % turn) + turn) % turn) : s.heading;
    const heading = road ? (Math.round(rel / ROT_STEP) * ROT_STEP) % turn : s.heading;
    this.interaction = { mode: 'build', kind: s.kind, heading, face: s.heading, x: s.pos.x, z: s.pos.z, px: s.pos.x, pz: s.pos.z, ok: false, move: s.id };
    this.refreshBuild();
  }

  /** Şehir yapısının (belediye hariç) dizileceği yol: noktaya yakın kendi yolu (yoksa null). */
  private roadFor(kind: StructureKind, x: number, z: number): RoadHit | null {
    const def = STRUCTURE_DEFS[kind];
    if (def.category !== 'city' || kind === 'townhall') return null;
    return nearestRoad(this.world.roads, this.playerTeam, x, z, LOT_LINE + 2 * Math.max(def.halfW, def.halfL) + 20);
  }

  /** Yol çizimine başla (İnşa → Şehir → Yol); del: yol kaldırma kipi (aynı kartta Kaldır). */
  beginRoad(del = false): void {
    this.planner.close();
    this.renderer.ghost = null;
    this.interaction = { mode: 'road', start: null, x: 0, z: 0, ux: 1, uz: 0, px: 0, pz: 0, ok: false, cost: 0, length: 0, del, hit: null };
  }

  private handleHover(x: number, y: number): void {
    const it = this.interaction;
    if (it.mode !== 'build' && it.mode !== 'road') return;
    const p = this.renderer.groundPoint(x, y);
    if (!p) return;
    it.px = p.x;
    it.pz = p.z;
    this.refreshBuild();
  }

  /**
   * Yerleşimi imlecin yerine göre yeniden değerlendir. Izgara açıkken yapı ızgara noktalarına oturur; şehir yapıları
   * kendi yolunun yakınındaysa yolun kenarındaki arsaya dizilir ve ön cephesiyle yola döner (ızgara da yolun
   * doğrultusuna döner). Izgara kapalıyken yapı imlecin durduğu yerde kalır.
   * Yön (2026-12-11, oyuncu bildirimi #85: döndürülen ev yola hizalanmıyordu): yolun yanındaki şehir yapısında oyuncunun
   * yönü yolun açısından sayılır. Izgarada 90°'lik adımlar (yan dönen yapı yola eniyle yaslanır), serbestte 15°'lik
   * adımlar; böylece her yönde yola tam hizalanır. Yolsuz yerde ve askerî yapılarda yön eskisi gibi kuzeyden.
   */
  private refreshBuild(): void {
    const it = this.interaction;
    if (it.mode === 'road') {
      this.refreshRoad();
      return;
    }
    if (it.mode !== 'build') return;
    const def = STRUCTURE_DEFS[it.kind];
    let x = it.px;
    let z = it.pz;
    let face = it.heading;
    let frame: GridFrame | null = null;
    const road = this.roadFor(it.kind, x, z);
    it.onRoad = !!road;
    if (road && !this.buildGrid) face = lotAt(road, road.s, road.side, 0).heading + it.heading;
    if (this.buildGrid) {
      const radius = Math.min(260, Math.max(120, Math.max(def.halfW, def.halfL) + 90));
      if (road) {
        const q = ((Math.round(it.heading / (Math.PI / 2)) % 4) + 4) % 4;
        const lot = lotAt(road, Math.min(road.len, Math.round(road.s / GRID) * GRID), road.side, q % 2 ? def.halfW : def.halfL);
        x = lot.x;
        z = lot.z;
        face = lot.heading + q * (Math.PI / 2);
        // Arsa çizgisi (LOT_LINE) ızgara çizgisine denk gelsin: başlangıç yarım hücre yana
        frame = { x, z, ox: road.road.ax - road.dz * (GRID / 2), oz: road.road.az + road.dx * (GRID / 2), ux: road.dx, uz: road.dz, radius };
      } else {
        x = Math.round(x / GRID) * GRID;
        z = Math.round(z / GRID) * GRID;
        frame = { x, z, ox: 0, oz: 0, ux: 1, uz: 0, radius };
      }
    }
    it.x = x;
    it.z = z;
    it.face = face;
    const moving = it.move !== undefined ? this.world.structureById(it.move) : undefined;
    const chk = moving ? this.world.checkMove(moving, x, z, face) : this.world.checkPlacement(this.playerTeam, it.kind, x, z, face);
    it.ok = chk.ok;
    it.reason = chk.reason;
    this.renderer.ghost = { kind: it.kind, x, z, heading: face, ok: chk.ok };
    this.renderer.gridFrame = frame;
  }

  /** Yol çizimi: başlangıç mevcut yolun üstüne yapışır; uç önce yakındaki yola, yoksa (ızgara açıksa) ızgaraya. */
  private refreshRoad(): void {
    const it = this.interaction;
    if (it.mode !== 'road') return;
    const w = this.world;
    const team = this.playerTeam;
    let x = it.px;
    let z = it.pz;
    if (it.del) {
      // Yol kaldırma: imlecin altındaki kendi yol parçası kırmızı vurgulanır; iade ya da neden alt satırda
      const h = nearestRoad(w.roads, team, x, z, 14);
      const chk = h ? w.roadRemoval(team, h.road.id) : null;
      it.hit = h ? h.road.id : null;
      it.ok = !!chk?.ok;
      it.reason = chk ? chk.reason : L('Kaldırılacak yolun üstünü seç', 'Pick a road to remove');
      it.cost = chk?.refund ?? 0;
      it.length = h ? Math.hypot(h.road.bx - h.road.ax, h.road.bz - h.road.az) : 0;
      this.renderer.roadGhost = h ? { ax: h.road.ax, az: h.road.az, bx: h.road.bx, bz: h.road.bz, ok: false } : null;
      this.renderer.gridFrame = null;
      return;
    }
    const snapEnds = (h: { s: number; len: number }): number => (h.s < 6 ? 0 : h.len - h.s < 6 ? h.len : h.s);
    if (!it.start) {
      const h = nearestRoad(w.roads, team, x, z, 60);
      if (h) {
        const s = snapEnds({ s: this.buildGrid ? Math.min(h.len, Math.round(h.s / GRID) * GRID) : h.s, len: h.len });
        it.x = h.road.ax + h.dx * s;
        it.z = h.road.az + h.dz * s;
        it.ux = h.dx;
        it.uz = h.dz;
        it.ok = true;
        it.reason = undefined;
      } else {
        it.x = x;
        it.z = z;
        it.ok = false;
        it.reason = w.roads.some((r) => r.team === team)
          ? (this.renderer.rig.lastTouch
            ? L('Vurgulu yollarından birine dokun: yeni yol oradan başlar', 'Tap one of your highlighted roads: the new road starts there')
            : L('Yolun başlayacağı yeri vurgulu yollarından birinin üstünde seç', 'Pick the starting point on one of your highlighted roads'))
          : L('Önce belediye binası kur: yollar onun caddesinden başlar', 'Build a town hall first: roads start from its street');
      }
      it.cost = 0;
      it.length = 0;
      this.renderer.roadGhost = { ax: it.x, az: it.z, ok: it.ok };
      this.renderer.gridFrame = this.buildGrid && h ? { x: it.x, z: it.z, ox: it.x, oz: it.z, ux: it.ux, uz: it.uz, radius: 150 } : null;
      return;
    }
    const st = it.start;
    const h = nearestRoad(w.roads, team, x, z, 8);
    if (h && Math.hypot(h.x - st.x, h.z - st.z) > ROAD_MIN) {
      const s = snapEnds(h);
      x = h.road.ax + h.dx * s;
      z = h.road.az + h.dz * s;
    } else if (this.buildGrid) {
      const u = Math.round(((x - st.x) * st.ux + (z - st.z) * st.uz) / GRID) * GRID;
      const v = Math.round(((x - st.x) * -st.uz + (z - st.z) * st.ux) / GRID) * GRID;
      x = st.x + st.ux * u - st.uz * v;
      z = st.z + st.uz * u + st.ux * v;
    }
    const chk = w.checkRoad(team, st.x, st.z, x, z);
    it.x = x;
    it.z = z;
    it.ok = chk.ok;
    it.reason = chk.reason;
    it.cost = chk.cost;
    it.length = chk.length;
    this.renderer.roadGhost = { ax: st.x, az: st.z, bx: x, bz: z, ok: chk.ok };
    this.renderer.gridFrame = this.buildGrid ? { x, z, ox: st.x, oz: st.z, ux: st.ux, uz: st.uz, radius: 150 } : null;
  }

  /**
   * İnşa: yapıyı döndür (R). Yolun yanında ızgarada 90° (yapı yola hizalı kalır), öbür durumlarda 15°. Şehir yapıları ve
   * taşıma tam tur: ön cephe her yöne dönebilsin (eskiden yeni şehir yapısı yarım turda kalıyor, kapı yolun öbür yanına
   * dönemiyordu).
   */
  rotateBuild(): void {
    const it = this.interaction;
    if (it.mode !== 'build') return;
    const quarter = !!it.onRoad && this.buildGrid;
    const step = quarter ? Math.PI / 2 : ROT_STEP;
    const turn = STRUCTURE_DEFS[it.kind].category === 'city' || it.move !== undefined ? 2 * Math.PI : Math.PI;
    const base = Math.round(it.heading / step) * step;
    it.heading = ((Math.round((base + step) / ROT_STEP) * ROT_STEP) % turn + turn) % turn;
    this.refreshBuild();
  }

  /** İnşa: hayaletin durduğu yere kur (tıklama ya da "Yerleştir"). */
  placeBuild(): void {
    const it = this.interaction;
    if (it.mode === 'road') {
      if (!it.ok) {
        sound.play('error', 'ui');
        return;
      }
      if (it.del) {
        // çok oyunculu: sonuç sonra gelir
        if (it.hit === null || it.hit === undefined || !this.issue({ op: 'roadRemove', id: it.hit }).ok) {
          sound.play('error', 'ui');
          return;
        }
        sound.play('place', 'ui');
        this.refreshBuild();
        this.build.refresh();
        return;
      }
      if (!it.start) {
        it.start = { x: it.x, z: it.z, ux: it.ux, uz: it.uz };
        sound.play('click', 'ui');
      } else {
        const st = it.start;
        // çok oyunculu: sonuç sonra gelir
        if (!this.issue({ op: 'road', ax: st.x, az: st.z, bx: it.x, bz: it.z }).ok) {
          sound.play('error', 'ui');
          return;
        }
        sound.play('place', 'ui');
        // Yol uçtan devam eder; ızgara yeni yolun doğrultusunda
        const len = Math.hypot(it.x - st.x, it.z - st.z) || 1;
        it.start = { x: it.x, z: it.z, ux: (it.x - st.x) / len, uz: (it.z - st.z) / len };
      }
      this.refreshBuild();
      return;
    }
    if (it.mode !== 'build') return;
    if (!it.ok) {
      sound.play('error', 'ui');
      return;
    }
    if (it.move !== undefined) {
      const id = it.move;
      // çok oyunculu: sonuç sonra gelir
      if (!this.issue({ op: 'move', id, x: it.x, z: it.z, heading: it.face }).ok) {
        sound.play('error', 'ui');
        return;
      }
      sound.play('place', 'ui');
      this.cancelInteraction();
      this.selectStructure(id);
      return;
    }
    const r = this.issue({ op: 'build', kind: it.kind, x: it.x, z: it.z, heading: it.face });
    // çok oyunculu: sonuç sonra gelir (kurulunca roomResult seçer; kurulamazsa nedeni orada söylenir)
    if (!r.ok || (r.id === undefined && !r.pending)) {
      sound.play('error', 'ui');
      return;
    }
    sound.play('place', 'ui');
    // Şehir binaları art arda yerleştirilir (Esc ya da sağ tık bitirir)
    if (STRUCTURE_DEFS[it.kind].category === 'city') {
      this.refreshBuild();
      return;
    }
    this.cancelInteraction();
    if (r.id !== undefined) this.selectStructure(r.id);
  }

  private handleClick(x: number, y: number): void {
    const it = this.interaction;
    if (it.mode === 'build' || it.mode === 'road') {
      this.handleHover(x, y);
      // Dokunmatikte üzerine gelme yok: dokunuş hayaleti taşır, "Yerleştir" kurar. Yolun başlangıcı ise dokununca seçilir
      // (2026-12-11, oyuncu bildirimi #84: kendi yoluna dokunan oyuncu "Başlat"ı görmeyip yolun kurulamadığını sanıyordu);
      // para harcatan "Yolu kur" onayı kalır
      const roadStart = it.mode === 'road' && !it.del && !it.start && it.ok;
      if (!this.renderer.rig.lastTouch || roadStart) this.placeBuild();
      return;
    }
    if (it.mode === 'pickTarget' || it.mode === 'pickWaypoint') {
      this.planner.handleMapClick(x, y, it.mode);
      return;
    }
    if (it.mode === 'pickAir') {
      const ac = this.world.aircraftById(it.acId);
      const back = ac && this.returnOrder(ac);
      if (!ac || (!this.canOrder(ac) && (!back || back.why))) {
        this.cancelInteraction();
        return;
      }
      // Yalnız düşman uçakları: dövüşte yanındaki dost uçak dokunuşu kapmasın
      const e = this.renderer.pickAircraft(x, y, 40, (a) => a.team !== ac.team && a.airborne);
      if (e && back) {
        const all = back.fl.alive.filter((m) => m.airborne).length;
        const r = this.issue({ op: 'redirect', flight: back.fl.id, target: e.id });
        // çok oyunculu: sonuç sonra gelir (roomResult söyler)
        if (r.pending) {
          this.cancelInteraction();
          return;
        }
        const n = r.n ?? 0;
        if (!n) {
          this.toast(`${L(`${back.fl.name} kolu`, `${back.fl.name} flight`)}: ${r.reason ?? ''}`, true);
          return;
        }
        const rest = all - n;
        this.toast(L(`${back.fl.name} kolu: ${n} uçak ${e.callsign} (${e.spec.abbr}) hedefine dönüyor${rest ? `, ${rest} uçak iniyor` : ''}`,
          `${back.fl.name} flight: ${n} aircraft turning back onto ${e.callsign} (${e.spec.abbr})${rest ? `, ${rest} landing` : ''}`));
        this.cancelInteraction();
      } else if (e) {
        this.orderTarget(ac, e);
        this.cancelInteraction();
      } else this.toast(this.renderer.rig.lastTouch ? L('Düşman uçağına dokun', 'Tap an enemy aircraft') : L('Düşman uçağına tıkla', 'Click an enemy aircraft'));
      return;
    }
    if (it.mode === 'pickStrike') {
      const fl = this.world.flightById(it.flightId);
      if (!this.canRetarget(fl)) {
        this.cancelInteraction();
        return;
      }
      const s = this.renderer.pickStructure(x, y, (s) => s.team !== this.playerTeam && !s.destroyed);
      // çok oyunculu: sonuç sonra gelir
      if (s && this.issue({ op: 'retarget', flight: fl.id, target: s.id }).ok) {
        this.toast(L(`${fl.name} kolu: yeni hedef ${s.name}`, `${fl.name} flight: new target ${s.name}`));
        this.cancelInteraction();
      } else this.toast(this.renderer.rig.lastTouch ? L('Düşman yapısına dokun', 'Tap an enemy building') : L('Düşman yapısına tıkla', 'Click an enemy building'));
      return;
    }
    const hit = this.renderer.pick(x, y);
    if (hit?.kind === 'aircraft') this.selectAircraft(hit.ac.id);
    else if (hit?.kind === 'structure') this.selectStructure(hit.s.id);
    else {
      this.selectAircraft(null);
      this.selectStructure(null);
    }
  }

  private cycle(dir: number): void {
    const list = this.world.aircraft
      .filter((a) => a.status === 'flying' && !a.onGround && this.renderer.isVisible(a))
      .sort((a, b) => a.team - b.team || a.id - b.id);
    if (!list.length) return;
    const idx = list.findIndex((a) => a.id === this.selectedAircraftId);
    this.selectAircraft(list[(idx + dir + list.length) % list.length].id);
  }

  private bindKeys(): void {
    window.addEventListener('keydown', (e) => {
      const tgt = e.target as HTMLElement;
      if (tgt instanceof HTMLInputElement || tgt instanceof HTMLSelectElement || tgt instanceof HTMLTextAreaElement) return;
      // Ödeme penceresi, destekçi paketi ve bildirim en üstte: Esc önce onları kapatır, kısayollar çalışmaz
      if (this.support.paying) {
        if (e.code === 'Escape') this.support.closeEmbed();
        return;
      }
      const top = this.modals.openKind;
      if (top === 'support' || top === 'notice') {
        if (e.code === 'Escape') this.modals.close();
        return;
      }
      // Profil penceresi ana menüde de açılır: odak dışındayken de Esc kapatsın
      if (this.profile.isOpen) {
        if (e.code === 'Escape') this.profile.close();
        return;
      }
      if (this.player.isOpen) {
        if (e.code === 'Escape') this.player.close();
        return;
      }
      // Giriş penceresi mağazanın ve görevlerin üstünde de açılır (geri tuşundaki sırayla)
      if (this.login.isOpen) {
        if (e.code === 'Escape') this.login.escape();
        return;
      }
      if (this.friends.isOpen) {
        if (e.code === 'Escape') this.friends.close();
        return;
      }
      if (this.lobby.isOpen) {
        if (e.code === 'Escape') this.lobby.escape();
        return;
      }
      if (this.questBox.isOpen) {
        if (e.code === 'Escape') this.questBox.escape();
        return;
      }
      if (this.poll.isOpen) {
        if (e.code === 'Escape') this.poll.close();
        return;
      }
      if (this.customize.isOpen) {
        if (e.code === 'Escape') this.customize.close();
        return;
      }
      if (this.shop.isOpen) {
        if (e.code === 'Escape') this.shop.back();
        return;
      }
      if (this.nationSwitch.isOpen) {
        if (e.code === 'Escape') this.nationSwitch.close();
        return;
      }
      if (this.mode === 'menu') {
        // Ülke kartları ve sandbox ayarları: odak menünün dışındayken de Esc kapatsın (içindeyken menünün kendi dinleyicisi)
        if (e.code === 'Escape' && !this.modals.isOpen) this.menu.back();
        return;
      }
      // Öğretici açıkken kısayollar kapalı (yalnız gösterilen yere tıklanır)
      if (this.tutorial.capturesKeys) return;
      if (this.feedback.isOpen || this.news.isOpen) return;
      // Harekât sonu penceresi: Esc haritada kalır
      if (this.end.isOpen) {
        if (e.code === 'Escape') this.end.close();
        return;
      }
      // Duraklatma menüsü açıkken yalnız Esc (üstte ayar penceresi varsa önce o kapanır)
      if (this.pause.isOpen) {
        if (e.code === 'Escape') {
          if (this.modals.isOpen) this.modals.close();
          else this.pause.close();
        }
        return;
      }
      switch (e.code) {
        case 'Space':
          e.preventDefault();
          this.togglePause();
          break;
        case 'Digit1': this.chooseSpeed(1); break;
        case 'Digit2': this.chooseSpeed(2); break;
        case 'Digit3': this.chooseSpeed(4); break;
        case 'Digit4': if (this.maxSpeed > 4) this.chooseSpeed(8); break;
        case 'KeyF': this.toggleFollow(); break;
        case 'KeyG': this.goHome(); break;
        case 'KeyH': this.hangar.toggle(); break;
        case 'KeyI': this.toggleHud(); break;
        case 'KeyB': this.build.toggle(); break;
        case 'KeyU': this.modals.toggleFactory(); break;
        case 'KeyT': this.modals.open('research'); break;
        case 'KeyV': this.modals.open('settings'); break;
        case 'KeyM': this.modals.open('market'); break;
        case 'KeyN': sound.toggleMute(); break;
        case 'KeyP': {
          const s = this.selectedStructure;
          if (s?.airbase && s.team === this.playerTeam) this.planner.open(s.airbase);
          break;
        }
        case 'KeyR':
          this.rotateBuild();
          break;
        case 'KeyX':
          if (this.interaction.mode === 'build' || this.interaction.mode === 'road') this.toggleGrid();
          break;
        case 'Tab':
          e.preventDefault();
          this.cycle(e.shiftKey ? -1 : 1);
          break;
        case 'Escape':
          this.escapeInPlay();
          break;
      }
    });
  }

  /** Oyunda Esc ve geri tuşu: en üstteki pencere ya da adım kapanır; boştaysa duraklatma menüsü açılır. */
  /**
   * Seyir kipi (2026-12-01, oyuncu önerisi): oyun arayüzü (üst çubuk, paneller, ipucu, inşa çubuğu) gizlenir, yalnız sahne ve
   * etiketler kalır. I tuşu, üst çubuktaki göz düğmesi; gizliyken köşedeki küçük düğme, Esc ya da geri tuşu geri getirir.
   * Kayda ve ayarlara yazılmaz.
   */
  toggleHud(show?: boolean): void {
    const off = show === undefined ? !document.body.classList.contains('hud-off') : !show;
    document.body.classList.toggle('hud-off', off);
  }

  private escapeInPlay(): void {
    if (this.nationSwitch.isOpen) this.nationSwitch.close();
    else if (document.body.classList.contains('hud-off')) this.toggleHud(true);
    else if (this.hangar.isOpen) this.hangar.close();
    else if (this.modals.isOpen) this.modals.close();
    else if (this.interaction.mode !== 'none') this.cancelStep();
    else if (this.planner.isOpen) this.planner.escape();
    else if (this.build.isOpen) this.build.close();
    else if (this.selectedAircraftId !== null || this.selectedStructureId !== null) {
      this.selectAircraft(null);
      this.selectStructure(null);
    } else this.pause.open();
  }

  /**
   * Android geri tuşu (2026-11-19; Play'deki TWA ve telefon tarayıcısı). Tarayıcı geçmişine bir nöbetçi kayıt konur; geri tuşu
   * onu geri alınca popstate gelir ve nöbetçi yeniden konur: Esc gibi en üstteki pencere kapanır, oyunda boştaysa duraklatma
   * menüsü açılır (geri tuşu oyundan hiç çıkmaz). Ana menüde boşta ilk basış uyarır, nöbetçi oyuncu ekrana dokunana dek konmaz:
   * ikinci basış oyundan çıkar (TWA kapanır, tarayıcıda önceki sayfa).
   * Chrome, kullanıcı dokunmadan eklenen geçmiş kaydını geri tuşunda atlar: nöbetçi açılışta değil ilk dokunuşta konur.
   * Sayfadan ayrılırken (dil değişimi, ansiklopedi bağlantısı) önce nöbetçi geri alınır (`leavePage`): yoksa dönüşte altındaki
   * kayıt eski sayfanındır ve geri tuşu oyunu yeniden yükler.
   */
  private bindBackButton(): void {
    // Sayfa nöbetçi kayıtta açıldı (ör. telefon sekmeyi atıp geri getirdi): alttaki kayıt eski sayfanın, kullanılmaz
    if (onSentinel()) history.replaceState(null, '');
    const arm = () => {
      if (!onSentinel()) history.pushState({ wsb: 1 }, '');
    };
    window.addEventListener('pointerdown', arm, true);
    window.addEventListener('keydown', arm, true);
    const stir = () => (this.stirAt = performance.now());
    for (const t of ['pointerdown', 'pointermove', 'pointerup', 'wheel', 'keydown', 'resize']) window.addEventListener(t, stir, { capture: true, passive: true });
    window.addEventListener('popstate', () => {
      if (this.leaving) {
        const go = this.leaving;
        this.leaving = null;
        go();
        return;
      }
      if (onSentinel()) return; // ileri tuşuyla nöbetçiye dönüldü
      if (this.onBack()) arm();
      else this.toast(L('Çıkmak için geri tuşuna bir kez daha bas.', 'Press back again to exit.'));
    });
    // Aynı sekmede açılan bağlantılar (ansiklopedi) da önce nöbetçiyi geri alır
    document.addEventListener('click', (e) => {
      const a = (e.target as HTMLElement | null)?.closest?.<HTMLAnchorElement>('a[href]');
      if (!a || a.target || e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      if (a.origin !== location.origin || !onSentinel()) return;
      e.preventDefault();
      this.leavePage(() => location.assign(a.href));
    });
  }

  private leaving: (() => void) | null = null;

  /** Sayfadan ayrıl (yeniden yükleme ya da başka adres): önce geri tuşunun nöbetçi kaydı geri alınır. */
  leavePage(go: () => void): void {
    if (!onSentinel()) {
      go();
      return;
    }
    this.leaving = go;
    history.back();
    // Geri alma gelmezse yine de git
    setTimeout(() => {
      if (this.leaving !== go) return;
      this.leaving = null;
      go();
    }, 500);
  }

  /** Geri tuşu: bir şey kapandıysa ya da yok sayıldıysa true; ana menüde boştaysa false (sonraki basış çıkar). */
  private onBack(): boolean {
    if (this.invite.isOpen) {
      this.invite.later();
      return true;
    }
    // Tanıtım penceresi en üstte: kapatılabiliyorsa kapanır, yoksa geri tuşu yok sayılır (alttaki pencereler kapanmaz)
    if (this.ads.isOpen) {
      this.ads.tryClose();
      return true;
    }
    if (this.tutorial.back()) return true;
    // Ödeme penceresi (Polar) en üstte
    if (this.support.closeEmbed()) return true;
    // Destekçi paketi ve bildirim pencereleri profilin ve ana menünün üstünde açılır: önce onlar kapanır
    const top = this.modals.openKind;
    if (top === 'support' || top === 'notice') this.modals.close();
    else if (this.profile.isOpen) this.profile.close();
    else if (this.player.isOpen) this.player.close();
    else if (this.login.isOpen) this.login.close();
    else if (this.friends.isOpen) this.friends.close();
    else if (this.lobby.isOpen) this.lobby.escape();
    else if (this.feedback.isOpen) this.feedback.close();
    else if (this.news.isOpen) this.news.close();
    else if (this.questBox.isOpen) this.questBox.escape();
    else if (this.poll.isOpen) this.poll.close();
    else if (this.customize.isOpen) this.customize.close();
    else if (this.shop.isOpen) this.shop.back();
    else if (this.nationSwitch.isOpen) this.nationSwitch.close();
    else if (this.mode === 'menu') {
      if (this.modals.isOpen) this.modals.close();
      // Ana menünün üstündeki ülke seçimi ve sandbox ayarları
      else if (this.menu.back()) return true;
      // Ana menü öğreticisi yürürken geri tuşu bir şey yapmaz (öğreticinin kendi kapatma düğmesi var)
      else if (!this.tutorial.capturesKeys) return false;
    } else if (this.tutorial.capturesKeys || this.mode !== 'play') {
      /* öğretici adımı ya da yükleme: yok say */
    } else if (this.end.isOpen) this.end.close();
    else if (this.pause.isOpen) {
      if (this.modals.isOpen) this.modals.close();
      else this.pause.close();
    } else this.escapeInPlay();
    return true;
  }

  /**
   * Telefonda uygulama değiştirince ya da ekran kilitlenince tarayıcı sekmeyi her an kapatabilir: arka plana geçerken
   * otomatik kayıt al. Kaydedilmemiş ilerlemeyle sayfa kapatılırken tarayıcı onay sorar.
   */
  private bindPageLifecycle(): void {
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState !== 'hidden' || this.mode !== 'play' || !currentAccount()) return;
      this.stats.flush(this.world, this.playerTeam);
      flushQuests();
      if (this.lastSave && this.world.time - this.lastSave.gameTime < HIDE_SAVE_MIN) return;
      void this.saveNow('auto', `${L('Otomatik', 'Auto')} · ${this.defaultSaveTitle()}`);
    });
    window.addEventListener('beforeunload', (e) => {
      if (this.reloading || this.mode !== 'play' || !this.unsavedProgress()) return;
      e.preventDefault();
      e.returnValue = '';
    });
  }

  /** Kare döngüsü: bir sonraki kare önce istenir, karedeki hata oyunu dondurmaz. */
  private loop = (now: number): void => {
    requestAnimationFrame(this.loop);
    // Kare hızı sınırı (Ayarlar → Grafik): 60'ta 90–144 Hz ekranlarda saniyede ~60 kare (telefon ısınıp yavaşlamaz),
    // 30'da 60 Hz ekranda her ikinci kare. Telefonda ana menü de 30: arkadaki harita yavaş döner
    if (now - this.lastDraw < (TOUCH && this.mode === 'menu' ? 30 : frameGap())) return;
    this.lastDraw = now;
    try {
      if (this.waiting || this.mapLoading || this.warming) {
        // Harita yükleniyor (withMap) ya da sahne hazırlanıyor (start, warmUp): dünya ve çizim bekler; dönüşte uzun bir adım atılmasın.
        // Menü bu sırada da kullanılır: öğreticisi ve bildirimleri yürür
        this.last = now;
        if (this.mode === 'menu') this.menuFrame();
        return;
      }
      if (!this.attached) {
        // Açılışta bekleyen iş dünya kurmadı (kayıt açılamadı, oda kapandı): ana menünün arka planı
        this.buildBackdrop();
        this.menu.refreshLayout();
        this.warmUp(undefined, true);
        return;
      }
      this.tick(now);
    } catch (e) {
      this.reportError(e);
    }
  };

  /** Hata konsola yazılır (en çok 5 sn'de bir), oyuncuya bir kez bildirilir. */
  private reportError(e: unknown): void {
    const now = performance.now();
    if (now - this.lastErrorLog > 5000) {
      this.lastErrorLog = now;
      console.error(e);
    }
    if (!this.errorShown) {
      this.errorShown = true;
      this.toast(L('Beklenmeyen bir hata oldu; oyun sürüyor. Sorun devam ederse kaydedip sayfayı yenile.', 'Something unexpected went wrong; the game goes on. If it keeps happening, save and reload the page.'), true);
    }
  }

  /** Teşekkür penceresi: bir kez (hesapta haber izi, misafirde tarayıcı). */
  private showThanks(): void {
    const sec = this.thanksDue;
    this.thanksDue = 0;
    if (thanksShown()) return;
    markThanksShown();
    this.modals.openThanks(this.world.playerName || currentAccount()?.name || '', sec);
  }

  /**
   * Takılma önerisi (perfWatch.ts): neyin önerildiği yazılır; kabul edilirse ayarlar Grafik sekmesinde, önerilen seçenek
   * işaretli açılır, oyuncu istediğini seçer. Pencere dışına dokunmak "Şimdi değil" sayılır (öneri 10 dk susar).
   */
  private offerPerfHint(h: PerfHint): void {
    this.perf.snooze();
    const fps = Math.round(h.fps);
    // Bu cihazda seçili kalite ağır geldi: pencere artık daha düşüğünü önerir
    if (h.set === 'quality') device.quality = h.v as GraphicsQuality;
    const what = h.set === 'quality' ? `${L('Kalite', 'Quality')}: ${QUALITY[h.v as GraphicsQuality].name}`
      : h.set === 'floraDist' ? `${L('Ağaç ve bitki uzaklığı', 'Tree and plant distance')}: ${FLORA_DIST[h.v as FloraDist].name}`
      : h.set === 'resolution' ? `${L('Çözünürlük', 'Resolution')}: ${L('%50', '50%')}`
        : h.set === 'light' ? `${L('Işık efektleri', 'Light effects')}: ${L('kapalı', 'off')}`
        : h.set === 'weather' ? `${L('Hava olayları', 'Weather')}: ${WEATHER_FX[h.v as WeatherFx].name}`
          : `${MAP_LAYERS.find((l) => l.id === h.k)?.name ?? ''}: ${L('kapalı', 'off')}`;
    const why = h.stutter
      ? L('Son 20 saniyede kareler sık sık takıldı: her dört kareden birinden fazlası gecikti.', 'Over the last 20 seconds the picture kept hitching: more than one frame in four was late.')
      : L(`Son 20 saniyede ortalama <b>${fps} kare/sn</b> çizilebildi: bu cihazda oyun akıcı değil.`, `Over the last 20 seconds only <b>${fps} frames per second</b> were drawn on average: the game is not running smoothly on this device.`);
    this.modals.openNotice(L('Oyun takılıyor', 'The game is stuttering'), `<p>${why}</p>
      <p>${L('Grafik ayarlarını düşürmek oyunu akıcılaştırır. Önerimiz', 'Lowering the graphics settings makes the game smoother. Our suggestion')}: <b>${what}</b>. ${L('Ayarlarda işaretli olacak; istediğini seçebilirsin.', 'It will be marked in the settings; choose whatever you like.')}</p>`, [
      { label: L('Grafik ayarlarını aç', 'Open graphics settings'), primary: true, run: () => this.modals.openSettings('grafik', h) },
      { label: L('Şimdi değil', 'Not now'), run: () => undefined },
      { label: L('Bir daha sorma', 'Don’t ask again'), run: silencePerfHint },
    ]);
  }

  /**
   * Kalite önerisi (2026-12-13): Düşük'te ya da Orta'da kalmış bilgisayar oyuncusuna, cihazın ölçülen hızı daha yükseğini
   * kaldırıyorsa ve harekâtın ilk dakikası akıcı geçtiyse bir kez. Kabul edilirse kalite hemen değişir (modeller arka planda
   * hazırlanır); ağır gelirse takılma önerisi (perfWatch.ts) yine düşürmeyi önerir.
   */
  private offerQualityUp(): void {
    // Kare hızı daha ölçülmediyse (ilk 5 sn) biraz daha beklenir
    if (this.fpsNow <= 0) {
      this.qualityUpWait = 5;
      return;
    }
    const q = this.qualityUp;
    this.qualityUp = null;
    // Şimdiki kalitede bile akıcı değilse önerilmez (sonraki açılışta yeniden bakılır; 45: 50 Hz ekran da akıcı); bu arada ayar değiştiyse de
    const smooth = this.fpsNow >= (settings.graphics.fps === '30' ? 27 : 45);
    if (!q || !smooth || qualityUpOffer() !== q) return;
    markQualityOffered();
    const from = settings.graphics.quality;
    const name = QUALITY[q].name;
    const gain = q === 'medium'
      ? L('dokulu uçaklar ve toplar, ayrıntılı ağaçlar, bulutlar ve daha net bir zemin', 'textured aircraft and guns, detailed trees, clouds and sharper ground')
      : QUALITY_RANK[from] === 1
        ? L('tam bulutlar, yakından güneş gölgesi, parlama ışığı ve en net zemin', 'full clouds, sun shadows up close, glow and the sharpest ground')
        : L('dokulu uçaklar ve toplar, ayrıntılı ağaçlar, tam bulutlar, yakından güneş gölgesi, parlama ışığı ve en net zemin', 'textured aircraft and guns, detailed trees, full clouds, sun shadows up close, glow and the sharpest ground');
    this.modals.openNotice(L('Daha iyi grafik', 'Better graphics'), `<p>${L(`Oyun şu an <b>${QUALITY[from].name}</b> kalitede. Bilgisayarın <b>${name}</b> kaliteyi rahatça kaldırır: ${gain}.`, `The game is on <b>${QUALITY[from].name}</b> quality right now. Your computer can easily handle <b>${name}</b>: ${gain}.`)}</p>
      <p>${L('Ayarlar → Grafik’ten istediğin zaman değiştirebilirsin.', 'You can change it any time in Settings → Graphics.')}</p>`, [
      {
        label: L(`${name} kaliteye geç`, `Switch to ${name}`), primary: true, run: () => {
          settings.graphics.quality = q;
          settings.graphics.auto = false;
          saveSettings();
          this.toast(L(`Grafik kalitesi: ${name}.`, `Graphics quality: ${name}.`));
        },
      },
      { label: L('Böyle kalsın', 'Keep it as is'), run: () => undefined },
    ]);
  }

  /**
   * Tarayıcı oyunu ekran kartıyla değil işlemciyle çiziyor (Chrome'da donanım hızlandırma kapalı: SwiftShader). En düşük ayar bile
   * yavaş kalır; çözüm tarayıcı ayarında. Tarayıcı başına bir kez söylenir (2026-11-25, oyuncu bildirimi: güçlü PC'de 5 kare/sn).
   */
  private warnSoftwareGpu(): void {
    this.gpuWarnDue = false;
    try {
      localStorage.setItem('warsim.gpuWarn', '1');
    } catch {
      /* depolama kapalı */
    }
    this.modals.openNotice(L('Ekran kartı kullanılmıyor', 'Your graphics card is not being used'), `<p>${L('Tarayıcın oyunu ekran kartıyla değil işlemciyle çiziyor. Böyle olunca güçlü bilgisayarda ve en düşük grafik ayarında bile oyun yavaş akar.', 'Your browser is drawing the game with the processor instead of the graphics card. That makes the game slow even on a strong computer and at the lowest graphics settings.')}</p>
      <p>${L('Chrome ve Edge’de: Ayarlar → Sistem → <b>Mümkün olduğunda grafik hızlandırmayı kullan</b> seçeneğini aç ve tarayıcıyı yeniden başlat.', 'In Chrome and Edge: Settings → System → turn on <b>Use graphics acceleration when available</b> and restart the browser.')}</p>
      <p>${L('O zamana dek çözünürlüğü düşürmek oyunu biraz rahatlatır.', 'Until then, lowering the resolution helps a little.')}</p>`, [
      { label: L('Tamam', 'OK'), primary: true, run: () => undefined },
      { label: L('Çözünürlüğü düşür', 'Lower the resolution'), run: () => this.modals.openSettings('grafik', { set: 'resolution', v: '0.5', fps: this.fpsNow, stutter: false }) },
    ]);
  }

  /**
   * Erken erişim penceresi (2026-11-25): yapım aşamasındaki harita ya da özellik yalnız 3. seviye destekçiye açık. Destekçi
   * paketi açıksa seviye yükseltme ekranına götüren düğme; Google Play uygulamasında ve eski adreste (paket kapalı) yalnız bilgi.
   */
  showEarlyAccess(what: string): void {
    const canBuy = SUPPORT_ON;
    this.modals.openNotice(L('Yapım aşamasında', 'In development'), `<p>${L(
      `<b>${esc(what)}</b> henüz yapım aşamasında. Haritayı ana menüde inceleyebilirsin; tamamlanınca herkese açılacak ve haberlerde duyuracağız.`,
      `<b>${esc(what)}</b> is still in development. You can look around it in the main menu; when it is finished it opens to everyone and we announce it in the news.`,
    )}</p>${canBuy ? `<p>${L(
      'Erken erişim <b>3. seviye</b> destekçilere açık: yapım aşamasındaki harita ve özellikleri herkesten önce oynarsın.',
      'Early access is open to <b>level 3</b> supporters: you play maps and features in development before everyone else.',
    )}</p>` : ''}`, canBuy
      ? [
        { label: L('Seviyeni yükselt', 'Upgrade your level'), primary: true, run: () => this.support.open(3) },
        { label: L('Tamam', 'OK'), run: () => undefined },
      ]
      : [{ label: L('Tamam', 'OK'), primary: true, run: () => undefined }]);
  }

  /**
   * Sandbox kilidi (2026-12-15, kullanıcı kararı): basic sandbox modu 2. ve 3. seviyeye açık. Sitede ana menüdeki düğme destekçi
   * paketini açar; Google Play uygulamasında (SUPPORT_ON kapalı) yalnız neden oynanamadığı söylenir, pakete yönlendirilmez.
   * save: seviyesi iade edilmiş hesabın sandbox kaydı; kayıt silinmez, seviye gelince yine açılır.
   */
  showSandboxLocked(save = false): void {
    if (!save && SUPPORT_ON) {
      this.support.open(SANDBOX_TIER);
      return;
    }
    const who = L('Basic sandbox modunu yalnız <b>2. ve 3. seviye</b> destekçiler oynayabilir.', 'Only <b>level 2 and level 3</b> supporters can play Basic sandbox mode.');
    const tier = accountTier();
    const you = !currentAccount()
      ? L('Şu an misafirsin. Bu seviyelerden birinde hesabın varsa giriş yapman yeter.', 'You are playing as a guest. If you have an account at one of these levels, just log in.')
      : tier
        ? L(`Hesabın ${tier}. seviyede.`, `Your account is at level ${tier}.`)
        : L('Hesabında bu seviye yok.', 'Your account does not have this level.');
    const text = save
      ? `<p>${L('Bu kayıt bir sandbox harekâtı.', 'This save is a sandbox campaign.')} ${who} ${you}</p><p>${L('Kaydın durur: seviyen yetince yeniden açılır.', 'Your save stays: it opens again once your level allows it.')}</p>`
      : `<p>${who} ${you}</p>`;
    this.modals.openNotice(L('Basic sandbox modu', 'Basic sandbox mode'), text, SUPPORT_ON
      ? [
        { label: L('Seviyeni yükselt', 'Upgrade your level'), primary: true, run: () => this.support.open(SANDBOX_TIER) },
        { label: L('Tamam', 'OK'), run: () => undefined },
      ]
      : [{ label: L('Tamam', 'OK'), primary: true, run: () => undefined }]);
  }

  /** Hata raporuna eklenen teknik bilgi satırı (diag.ts; konsoldan denemek için de). */
  diag(): string {
    return diagText();
  }

  /** Oyunun önünde pencere var mı (arka plan buğulu ya da örtülü). */
  private get windowOpen(): boolean {
    return this.coverOpen || this.friends.isOpen || this.lobby.isOpen;
  }

  /** Ekranı kaplayan pencere: arkadaki oyun iki karede bir çizilir. Arkadaşlar paneli ve lobi kaplamaz (yanda; arkası akar). */
  private get coverOpen(): boolean {
    return this.modals.isOpen || this.hangar.isOpen || this.pause.isOpen || this.news.isOpen || this.feedback.isOpen || this.login.isOpen || this.profile.isOpen || this.player.isOpen || this.ads.isOpen || this.customize.isOpen || this.shop.isOpen || this.questBox.isOpen || this.poll.isOpen || this.nationSwitch.isOpen || this.invite.isOpen;
  }

  private flatShown = false;
  private showFlat(on: boolean): void {
    this.flatShown = on;
    const img = (window as unknown as { __acilis?: string }).__acilis ?? 'yukleme.jpg';
    const app = $('app');
    if (on) app.style.background = `#2a3439 url("${import.meta.env.BASE_URL}${img}") center 40% / cover`;
    const dom = this.scene?.dom;
    if (dom) dom.style.visibility = on ? 'hidden' : '';
    if (on) return;
    const clear = (): void => { if (!this.flatShown) app.style.background = ''; };
    // Menü açıkken sahne resmin üstünde belirir (oyuna girerken yükleme ekranı örter)
    if (this.mode === 'menu' && dom?.animate && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      dom.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 900, easing: 'ease-out' }).finished.then(clear, clear);
    } else clear();
  }

  /**
   * Discord daveti: ana menünün önü birkaç saniye boş kalınca. Aynı açılışta başka bir bildirim, giriş penceresi ya da tanıtım gören
   * oyuncuya ikinci pencere çıkmaz.
   */
  private inviteFrame(): void {
    if (import.meta.env.DEV && $('loading').classList.contains('hidden')) void this.invite.preview();
    const now = performance.now();
    const free = (): boolean => this.mode === 'menu' && !this.coverOpen && !this.friends.isOpen && !this.lobby.isOpen && this.menu.calm
      && !this.tutorial.busy && !this.supportDue && !this.cleanupDue && !this.giftDue && $('loading').classList.contains('hidden');
    if (!free()) {
      this.menuFree = now;
      if (this.ads.isOpen || this.login.isOpen || this.modals.openKind === 'notice') this.toldHere = true;
    } else if (!this.toldHere && now - this.menuFree > 3000 && this.invite.due(this.ads.played)) void this.invite.offer(free);
  }

  /** Ana menünün karesi (çizim dışında): öğretici ve bekleyen bildirimler. */
  private menuFrame(): void {
    this.tutorial.update();
    if (performance.now() < this.noticesFrom) return;
    this.inviteFrame();
    // Fazla kayıt uyarısı: e-posta penceresi ya da öğretici açıksa onlar kapanınca
    if (this.cleanupDue && !this.login.isOpen && !this.modals.isOpen && !this.tutorial.busy) this.showCleanup();
    // Destekçi bildirimi (abonelik bitti, kurucu destekçi): yükleme ekranı ve öteki pencereler kapanınca
    if (this.supportDue && !this.cleanupDue && !this.login.isOpen && !this.modals.isOpen && !this.tutorial.busy && !this.ads.isOpen
      && $('loading').classList.contains('hidden')) this.showSupportNotice();
    // Kış güncellemesinin yenilikleri, sonra hoş geldin hediyesi (2026-12-21): öteki pencereler kapanınca, birer kez
    if (!this.supportDue && !this.cleanupDue && !this.login.isOpen && !this.modals.isOpen && !this.tutorial.busy && !this.ads.isOpen
      && !this.feedback.isOpen && !this.news.isOpen && !this.shop.isOpen && !this.poll.isOpen && $('loading').classList.contains('hidden')) {
      if (this.winterDue()) this.showWinterNotice();
      else if (this.giftDue) this.showGiftNotice();
    }
    // Geri bildirim teşekkürü (2026-12-01): hesabı olana ana menüde bir kez (hesabın haber izi; geri bildirim hesap ister)
    if (currentAccount() && !thanksShown(FEEDBACK_NOTICE) && !this.cleanupDue && !this.login.isOpen && !this.modals.isOpen && !this.tutorial.busy
      && !this.ads.isOpen && !this.feedback.isOpen && !this.poll.isOpen && $('loading').classList.contains('hidden')) this.showFeedbackNotice();
    // Oylama uyarısı (2026-12-26): herkese bir kez; süreli olduğu için Play çağrısından önce
    else if (this.pollNoteDue() && this.pollNoteReady() && !this.coverOpen && !this.friends.isOpen && !this.lobby.isOpen && !this.supportDue && !this.cleanupDue && !this.giftDue
      && !this.tutorial.busy && $('loading').classList.contains('hidden')) this.showPollNote();
    // Google Play kapalı test çağrısı: öteki bildirimler ve pencereler kapanınca, bir kez
    else if (!this.supportDue && !this.cleanupDue && !this.login.isOpen && !this.modals.isOpen && !this.tutorial.busy && !this.ads.isOpen
      && !this.feedback.isOpen && !this.news.isOpen && !this.poll.isOpen && $('loading').classList.contains('hidden') && !this.shownOnce.has(POLL_NOTE) && this.playTestDue()) this.showPlayTestNotice();
  }

  private tick(now: number): void {
    const raw = (now - this.last) / 1000;
    const real = Math.min(raw, 0.1);
    this.last = now;
    // Oyunun bu karedeki hızı: seçilen hız, 1× seçiliyken boş yolda 2×
    // Tanıtım penceresi açıkken simülasyon durur; seçilen hız (timeScale) ve açık pencereler olduğu gibi kalır
    // Ülkeye geçiş penceresi de simülasyonu durdurur (karar verilirken oyun akmasın)
    // Grafik bağlantısı kopukken de durur (ekran boş: oyuncu göremediği savaşı kaybetmesin)
    // Ana menüde günlük mağaza açıkken arkadaki harita donar: mağazanın kendi 3B sahnesi var, telefon ikisini birden çizmesin
    // Anket de öyle: ekranı kendi sahnesi kaplar. Telefonda pencere ekranın çoğunu örter: hepsinde donar
    const flat = this.flatMenu;
    if (flat !== this.flatShown) this.showFlat(flat);
    const still = this.mode === 'menu' && (this.shop.isOpen || this.poll.isOpen || flat || (TOUCH && this.coverOpen));
    // Çok oyunculu oyunda dünya odanın turlarıyla yürür (pencereler, tanıtım ve grafik kopması onu durdurmaz: oyun öbürlerinde sürüyor).
    // Lobide izlenen oyun da (arka plandaysa); oyuna geçilirken (dünya yükleniyor) yerel adım yok
    const room = this.mode === 'play' ? this.session
      : this.watched ? (this.watchShown() ? this.watched : null)
      : this.session;
    const scale = room ? this.timeScale : still || this.ads.isOpen || this.nationSwitch.isOpen || this.glLost?.active ? 0 : this.mode === 'play'
      ? this.autoFast.update(this.world, this.playerTeam, this.timeScale, real, settings.game.autoFast, this.renderer.rig.distance < 5000 ? this.renderer.rig.target : null)
      : this.timeScale;
    {
      const campaign = this.mode === 'play' && this.scenarioId === 'kampanya';
      const shown = document.visibilityState === 'visible';
      const canShow = shown && $('loading').classList.contains('hidden') && !this.tutorial.busy
        && !this.end.isOpen && !this.support.paying && (this.mode !== 'play' || campaign);
      this.ads.update(real, campaign && shown && scale > 0 && !this.pause.isOpen, canShow);
    }
    if (this.autoFast.active && !this.autoFastTold && this.mode === 'play') {
      this.autoFastTold = true;
      this.toast(L('Boş yol: kolların yoldayken oyun 2× akar; çatışma ve görevde 1×\'e döner.', 'Open road: while your flights travel the game runs at 2×; it drops to 1× for combat and missions.'));
    }
    if (!room) this.acc += real * scale;
    // Oyun süresi sayacı gerçek zamanlı: hızlandırma etkilemez, duraklatınca durur. Yavaş karede de geri kalmasın diye kırpılmamış süre;
    // üst sınır sekmeye dönüş için (arka planda kare çizilmez).
    if (this.mode === 'play' && scale > 0) this.world.playTime += Math.min(raw, 1);
    // Pencere açıkken arkadaki oyun iki karede bir çizilir: pencerenin kaydırması akıcı kalır (4× yavaş işlemcide en yavaş kareler
    // ~110 ms'den ~20 ms'ye iner), buğulu arka planda fark edilmez. Ses de yalnız çizilen karede çalışır: olayları çizim siler,
    // atlanan karenin olayları sonraki karede ikisine birden gider; ne iki kez çalar ne kaybolur.
    const covered = this.mode === 'play' && this.coverOpen;
    this.drawDebt += real;
    // Oyun duruyor, kamera oynamıyor ve hazırlık bitti: resim değişmez, saniyede 8 kez çizilir (2026-12-31: telefon ısınmasın, pil
    // bitmesin). Pencerenin arkasında her cihazda; açık haritada yalnız telefonda, 1,5 sn dokunulmayınca ve inşa ederken değil
    const rest = this.mode === 'play' && !room && scale === 0 && this.acc < STEP && !this.renderer.unsettled
      && (covered || (TOUCH && this.interaction.mode === 'none' && now - this.stirAt > 1500));
    this.drawTurn = covered ? !this.drawTurn : true;
    const draw = rest ? this.drawDebt >= 0.12 : this.drawTurn;
    let steps = 0;
    const maxSteps = 80;
    // 8×'te (sandbox) adımlar karede ~12 ms'yi aşmaz: yavaş cihazda kare hızı düşüp her karede daha çok adım birikmesin; yetişemeyen
    // cihazda oyun 8×'ten yavaş akar
    const budget = scale > MAX_SPEED ? performance.now() + 12 : Infinity;
    // Yılbaşı sürprizi (sim/santa.ts): gece gökte Noel Baba, yalnız harekâtta ve yılbaşı mevsiminde (öğreticide gelmez). Geceyi
    // simülasyon kendisi hesaplar (sim/daylight.ts, varsayılan gün döngüsü). "Hep gündüz" ayarında gelmez: gök gece olmuyor
    // (sandbox saati varsa gök ona uyar)
    const sky = this.world.santa;
    sky.enabled = this.mode === 'play' && this.scenarioId === 'kampanya' && !this.tutorial.busy && santaSeason() &&
      (settings.graphics.dayCycle || !!this.world.rules?.clock);
    // Kar yağışı (render/snowfall.ts): yalnız harekâtta ve çok oyunculu oyunda (ana menüde ve senaryolarda yağmaz; video kaydı kendisi ister)
    this.renderer.snowfall.allowed = (this.mode === 'play' || this.watchShown()) && (this.scenarioId === 'kampanya' || this.scenarioId === ROOM_SCENARIO);
    // Hava olayları (render/weather.ts) normal haritada; kış etkinliği sürerken yalnız sandbox'ta (kullanıcı 2026-12-31)
    this.renderer.weather.allowed = this.renderer.snowfall.allowed && !winterOn() && (!!this.world.teams[this.playerTeam]?.sandbox || !xmasSeason());
    if (room) {
      steps = room.advance(real);
      this.acc = room.frac * STEP;
    } else {
      while (this.acc >= STEP && steps < maxSteps) {
        this.world.step(STEP);
        this.acc -= STEP;
        steps++;
        if (budget !== Infinity && performance.now() > budget) {
          this.acc = Math.min(this.acc, STEP);
          break;
        }
      }
      if (steps >= maxSteps) this.acc = 0;
    }
    // Sesler render'dan önce: dünya olaylarını render tüketip siler. Sesteki bir hata görüntüyü durdurmasın.
    const rig = this.renderer.rig;
    try {
      const playing = this.mode === 'play' && !this.pause.isOpen && this.timeScale > 0 && !this.ads.isOpen;
      const listener = rig.following && this.followId !== null ? this.world.aircraftById(this.followId) ?? null : null;
      if (draw) {
        this.battle.setRain(this.renderer.rainHeard.rain, this.renderer.rainHeard.metal);
        this.battle.frame(this.world, this.renderer.camera, rig.distance, playing, scale, listener, (ac) => this.renderer.isVisible(ac),
          { focus: rig.target, clockShift: this.renderer.clockShift });
      }
      if (this.mode === 'play') {
        this.alerts.update(this.world, this.playerTeam, (p) => this.battle.loudness(p));
        this.watchFlights();
        this.watchSanta();
      }
    } catch (e) {
      this.reportError(e);
    }
    // Yol çizerken başlangıç seçilene dek oyuncunun yolları vurgulu (#84); sonra yalnız yeni yolun önizlemesi
    const marks = this.mode === 'play' && this.interaction.mode === 'road' && !this.interaction.start && !this.interaction.del;
    this.renderer.roadMarkTeam = marks ? this.playerTeam : null;
    if (this.mode === 'menu') {
      // Donuk harita yine de saniyede bir çizilir (pencere boyu değişirse boş kalmasın); uçak dokuları kuyruktayken her kare
      if (still && this.drawDebt < 1 && !this.renderer.uploading) return;
      // Arka plan: harita yavaşça döner; oyun arayüzü gizli
      if (!still) rig.yaw += real * 0.025;
      this.drawDebt = 0;
      // Çizilmeyen dünyanın olayları birikmesin (olayları çizim siler)
      if (flat) this.world.events.length = 0;
      else this.renderer.frame(real, Math.min(this.acc / STEP, 1));
      this.menuFrame();
      return;
    }
    const visible = document.visibilityState === 'visible';
    // Çok oyunculu oyun da skora sayılır (2026-12-20, kullanıcı kararı): yalnız oyunda tarafı olan (izleyen ve lobideki sayılmaz);
    // her oyuncu kendi tarafını bildirir, harekât satırı odanın kimliğiyle (oda:<kimlik>)
    if (!room || (this.mode === 'play' && room === this.session && room.seat >= 0 && !room.watching)) {
      if (currentAccount()) this.stats.update(real, this.world, this.playerTeam, visible);
      else this.stats.guest(real, this.world, visible);
    }
    this.quests.update(real);
    if (this.thanksDue && !this.windowOpen && !this.tutorial.busy && !this.end.isOpen) this.showThanks();
    // Takılma: yalnız harekâtta (senaryolar test ve kayıt içindir), oyunun önünde pencere yokken, sekme görünürken ve 4× dışında
    // sayılır (4×'te yavaş kare simülasyondan gelir, grafikten değil)
    const slow = this.perf.update(raw, (this.scenarioId === 'kampanya' || !!room) && visible && !this.windowOpen && !this.tutorial.busy && !this.end.isOpen && this.timeScale < 4, this.renderer.rainy);
    if (slow) this.offerPerfHint(slow);
    this.fpsMeter.update(raw);
    this.fpsT += raw;
    this.fpsN++;
    if (this.fpsT >= 5) {
      this.fpsNow = this.fpsN / this.fpsT;
      this.fpsT = 0;
      this.fpsN = 0;
    }
    if (this.gpuWarnDue && (this.scenarioId === 'kampanya' || !!room) && visible && !this.windowOpen && !this.tutorial.busy && !this.end.isOpen) this.warnSoftwareGpu();
    if (this.qualityUp && (this.scenarioId === 'kampanya' || !!room) && visible && !this.windowOpen && !this.tutorial.busy && !this.end.isOpen
      && !this.gpuWarnDue && $('loading').classList.contains('hidden')) {
      this.qualityUpWait -= real;
      if (this.qualityUpWait <= 0) this.offerQualityUp();
    }
    if (this.nationAskDue && visible && !this.windowOpen && !this.tutorial.busy && !this.end.isOpen && $('loading').classList.contains('hidden')) {
      this.nationAskDue = false;
      this.nationSwitch.open();
    }
    // Otomatik kayıt: oyun akarken her 5 dakikada bir (giriş yapılmışsa; çok oyunculu oyunu oda kaydeder)
    if (!room && !this.pause.isOpen && !this.nationSwitch.isOpen && this.timeScale > 0) {
      this.autosaveClock += real;
      if (this.autosaveClock >= AUTOSAVE_SEC) {
        this.autosaveClock = 0;
        if (currentAccount()) void this.saveNow('auto', `${L('Otomatik', 'Auto')} · ${this.defaultSaveTitle()}`);
      }
    }
    // Seçili uçak indi/düştüyse seçim kalksın
    if (this.selectedAircraftId !== null && !this.world.aircraftById(this.selectedAircraftId)) this.selectAircraft(null);
    if (draw) {
      this.renderer.frame(this.drawDebt, Math.min(this.acc / STEP, 1), covered || rest);
      this.drawDebt = 0;
    }
    this.hud.update();
    this.end.update();
    this.left.update();
    this.layout.update(this.planner.isOpen);
    this.planner.update();
    this.build.update();
    this.modals.update();
    this.tutorial.update();
  }
}
