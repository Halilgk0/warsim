// Oda lobisi (2026-12-20, çok oyunculu; kullanıcı: "odaya girerken önce bir lobi karşılamalı, arka planda oynanan oyunun haritası,
// önde oynayanların bilgileri ve seçtikleri ülkeler"). Ana menünün 3B arka planı odanın haritasına geçer, menünün kartı ve haber
// sütunu gizlenir; üst çubuk (profil, tam ekran, dil, arkadaşlar, görevler) kalır. Solda yarı saydam kart, sağ kenarı yumuşakça
// söner: odanın adı ve ayarları, koltuklar (oyuncunun adı, etiketi, rozetleri, ülkesi, hazır mı, bağlı mı), boş koltukta kurana
// "Arkadaş çağır". Küçük haritada başlangıç yerleri, üstlerinde oyuncuların adları (kuranın cihazı atar, sunucu herkese yollar).
// Ülke lobide seçilmez (kullanıcı kararı): kuran "Oyunu başlat" deyince herkesin önüne ülke kartları gelir, aynı ülke birden çok
// oyuncuda olabilir; herkes seçince ya da süre dolunca oyun başlar. Kuran oyuncu sayısını (2–5), botları ve ayrılanın tarafını
// botun yönetip yönetmeyeceğini yalnız odayı kurarken ("Oda kur"un açtığı lobide) seçer; kayıtlardan girilen odada ayar yok,
// yalnız harita ve "Oyuna gir" (kullanıcı). Odaya giriş de kurulurken seçilir: kurucunun her arkadaşı arkadaş listesinden girer ya
// da yalnız davetle; izin isteyenler lobide kurucuya görünür (İzin ver / Reddet; oyunun içinde ui/roomAsks.ts). Oyuncular ve botlar
// en çok 5 (botlar da yer tutar). Oda ya da oyun doluyken gelen izler (kullanıcı kararı): lobiye girer, arkada süren oyunu görür,
// oyuna giremez; lobide koltuk boşalırsa "Yer al" ile oturur. Bağlantı net/room.ts; oyun başlayınca bağlantı oyuna geçer (onBegin,
// onLoad).

import { NATIONS, type NationId } from '../sim/nations';
import { originName } from '../sim/aircraft/specs';
import { MAPS, mapById } from '../sim/maps';
import { MAP_BASE, MAP_SIZES, TEAM_SITES, mapSizeName, type SiteDef } from '../sim/mapData';
import { mapKey, terrainMap } from '../sim/terrain';
import { buildStartSitePool, rollStartSites, startSitesReady } from '../sim/startSites';
import { RoomClient, type RoomHandlers } from '../net/room';
import { friendsView, inviteToRoom, joinRoom, refreshFriends, renameRoom } from '../net/friends';
import { ROOM_SEATS_MAX, ROOM_SEATS_MIN, ROOM_SIDES_MAX, cleanRoomName, type RoomInfo, type RoomSettings, ROOM_NAME_MAX } from '../net/social';
import type { LobbyPlayer, LobbyState, RoomStart } from '../net/roomProto';
import { contribRank } from '../net/shared';
import { ApiError, apiMessage } from '../net/api';
import { badgeSvg, rankSvg, testerSvg } from './badges';
import { NATION_COLOR, nationCard } from './nationPick';
import { XM_LIGHTS } from './xmas';
import { mapPreview } from './mapPreview';
import { esc, focusField } from './dom';
import { L } from '../i18n';
import { tagText } from './friends';

/** Oyunun lobiye verdikleri (game.ts). */
export interface LobbyHost {
  /** Arka plan odanın haritasına geçer (yüklüyse bir şey yapmaz). */
  previewMap(mapId: string, size: number): void;
  /** Oyun başladı (herkes aynı tohum ve dizilişle kurar) ya da sürüyor (kayıttan, anlık kayıttan): bağlantı oyuna geçer. */
  begin(client: RoomClient, start: RoomStart, turn: number, room: RoomInfo): void;
  load(client: RoomClient, turn: number, start: RoomStart, room: RoomInfo): void;
  snapWait(client: RoomClient, id: number, turn: number, start: RoomStart, room: RoomInfo): void;
  /**
   * Oyun sürüyor (lobi iletisi 'play'): arka planda o anki oyun canlı izlenir (gece ve gündüz dahil). Lobi açık kaldıkça izlenir;
   * lobi kapanınca (leave ya da oyuna geçiş) biter.
   */
  watch(client: RoomClient, room: RoomInfo): void;
  /** İzlerken "Oyuna katıl": izlenen dünya yeniden yüklenmeden oyuna döner. false: izleme hazır değil (eski yol: join iletisi). */
  joinWatched(): boolean;
  /** Lobiden çıkıldı: ana menü geri gelir. */
  leave(): void;
}

export const nationName = (id: string | null): string => {
  const n = NATIONS.find((x) => x.id === id);
  return n ? originName(n.origin) : L('Ülke seçilmedi', 'No country selected');
};

const badges = (r: LobbyPlayer): string =>
  `${r.badge ? badgeSvg(r.badge, '1.1em', !!r.founder) : ''}${r.tester ? testerSvg('1.1em') : ''}${r.contrib ? rankSvg(contribRank(r.contrib), '1.1em', r.contrib) : ''}`;

/** Taç (kuran). */
const CROWN = '<svg class="oda-crown" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 10H5z"/></svg>';

export class LobbyBox {
  readonly el: HTMLElement;
  isOpen = false;
  room: RoomInfo | null = null;
  /** Lobi "Oda kur"la açıldı: kurana ayarlar açık. Kayıtlardan, davetten ya da arkadaş listesinden girilende ayar yok. */
  setup = false;
  private client: RoomClient | null = null;
  /** Lobinin dinleyicisini kaldırır (bağlantı oyuna geçince ya da kapanınca). */
  private unlisten: (() => void) | null = null;
  /** Bu açılışta izleme başladı mı (oyun sürüyorsa bir kez). */
  private watching = false;
  private state: LobbyState | null = null;
  private notice = '';
  private conn: 'wait' | 'open' | 'retry' = 'wait';
  /** Açık küçük pencere: arkadaş çağırma, ad değiştirme. */
  private pop: '' | 'invite' | 'rename' = '';
  /** Ülke seçimi (oyuna girerken): bitiş anı (bu cihazın saatiyle), geri sayım, bu cihazda seçilen (sunucu yanıtlayana dek). */
  private pickEnd = 0;
  private pickTimer = 0;
  private myPick: string | null = null;
  private pickDrawn = '';
  /** Kuranın sunucuya yolladığı başlangıç yerleri ve anı (yanıt gelmezse yeniden yollanır). */
  private sentSites = '';
  private sentAt = 0;
  private invited = new Set<string>();
  private inviteErr = '';
  private armedKick = 0;
  private starting = false;
  /** Oyun sürerken "Oyuna katıl"a basıldı: oyun yükleniyor. */
  private joining = false;
  /** İzleyici "Yer al"a bastı (sunucu yanıtlayana dek). */
  private sitting = false;
  /** Kuranın cihazında atılan başlangıç yerleri (önizleme ve başlatma; taraf sayısı ya da harita değişince yeniden). */
  private layout: { key: string; sides: number; sites: SiteDef[] } | null = null;
  private slicing = false;
  private waitTimer = 0;

  constructor(private readonly host: LobbyHost) {
    this.el = document.createElement('div');
    this.el.id = 'lobby';
    this.el.className = 'oda hidden';
    (document.getElementById('mainmenu') ?? document.body).after(this.el);
    this.el.addEventListener('click', (e) => this.onClick(e));
    window.addEventListener('resize', () => this.isOpen && this.fitTop());
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.escape();
      else if (e.key === 'Enter' && (e.target as HTMLElement).matches('input[name="rname"]')) {
        e.preventDefault();
        void this.rename();
      }
      e.stopPropagation();
    });
  }

  /** Odaya gir: bağlantı kurulur, lobi çizilir. */
  open(room: RoomInfo, setup = false): void {
    // Başka bir lobi açıksa bağlantısı kapanır (izleyici olarak tur almaya devam etmesin)
    this.close();
    this.room = room;
    this.setup = setup;
    this.isOpen = true;
    this.state = null;
    this.notice = '';
    this.pop = '';
    this.invited.clear();
    this.starting = false;
    this.joining = false;
    this.sitting = false;
    this.conn = 'wait';
    this.layout = null;
    this.myPick = null;
    this.pickDrawn = '';
    this.sentSites = '';
    document.getElementById('mainmenu')?.classList.add('lobby-on');
    this.el.classList.remove('hidden');
    this.watching = false;
    this.host.previewMap(room.settings.map, room.settings.size);
    // Lobi bağlantının ek dinleyicisidir: oyun izlenirken (oturum asıl işleyici olur) de oyuncu listesi ve durum gelir
    this.client = new RoomClient(room.id, {});
    this.unlisten = this.client.listen(this.handlers());
    void this.client.connect();
    this.render();
    void refreshFriends().catch(() => undefined);
  }

  /** Lobiden çık (bağlantı kapanır). keep: bağlantı oyuna geçti, kapatma. */
  close(keep = false): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.stopPickTimer();
    this.unlisten?.();
    this.unlisten = null;
    if (!keep) this.client?.close();
    this.client = null;
    this.el.classList.add('hidden');
    this.el.innerHTML = '';
    document.getElementById('mainmenu')?.classList.remove('lobby-on');
  }

  /** Esc ve geri tuşu: önce küçük pencere, ülke seçiminde kuran vazgeçer, sonra lobiden çıkış. */
  escape(): void {
    if (this.pop) {
      this.pop = '';
      this.render();
      return;
    }
    if (this.state?.pick && this.amHost()) {
      this.client?.send({ t: 'pickCancel' });
      return;
    }
    this.leave();
  }

  private leave(): void {
    this.close();
    this.host.leave();
  }

  /** Dışarıdan lobiden çıkış (ör. hesaptan çıkış): açıksa bağlantı kapanır, menü geri gelir. */
  exit(): void {
    if (this.isOpen) this.leave();
  }

  private handlers(): RoomHandlers {
    return {
      status: (s, why) => {
        if (!this.isOpen) return;
        if (s === 'closed') {
          const text = why === 'kicked' ? L('Kurucu seni odadan çıkardı.', 'The host removed you from the room.')
            : why === 'deleted' ? L('Kurucu odayı sildi.', 'The host deleted the room.')
            : why === 'replaced' ? L('Oda başka bir sekmede ya da cihazda açıldı.', 'The room was opened in another tab or device.')
            : why === 'watch_full' ? L('Bu odayı izleyenlerin sayısı dolu.', 'This room already has as many watchers as it allows.')
            : why === 'not_member' || why === 'no_room' ? apiMessage(why) : L('Odayla bağlantı kesildi.', 'Lost the connection to the room.');
          this.leave();
          this.onNotice?.(text);
          return;
        }
        this.conn = s;
        // Katılırken bağlantı koptu: yeniden bağlanınca yine lobide (katılmak yeniden düğmeyle)
        if (s === 'retry') this.joining = false;
        // Yeniden bağlanınca başlangıç yerleri yeniden yollanır (sunucu uyuduysa unuttu)
        if (s === 'open') this.sentSites = '';
        this.render();
      },
      lobby: (l) => {
        if (!this.isOpen) return;
        const was = this.state;
        this.state = l;
        if (this.room) this.room = { ...this.room, name: l.name, seats: l.seats, settings: l.settings };
        // Harita ya da büyüklük değişti: arka plan da geçer
        if (l.phase !== 'play' && (!was || was.settings.map !== l.settings.map || was.settings.size !== l.settings.size)) this.host.previewMap(l.settings.map, l.settings.size);
        // Oyun sürüyor: arkada o anki oyun izlenir (bir kez)
        if (l.phase === 'play' && !this.watching && this.client && this.room) {
          this.watching = true;
          this.host.watch(this.client, this.room);
        }
        // Ülke seçimi başladı ya da sürüyor (kalan süre her iletide tazelenir); iptal edildiyse söylenir
        if (l.pick) {
          this.pickEnd = Date.now() + l.pick.left;
          this.starting = false;
          if (!was?.pick) {
            this.pop = '';
            this.myPick = null;
            this.notice = '';
          }
        } else if (was?.pick && l.phase === 'lobby') {
          this.stopPickTimer();
          this.myPick = null;
          this.notice = L('Ülke seçimi iptal edildi: biri ayrıldı ya da kurucu vazgeçti.', 'The country pick was cancelled: someone left or the host called it off.');
        }
        this.render();
      },
      begin: (start, turn) => this.handOff((c, r) => this.host.begin(c, start, turn, r)),
      load: (turn, start) => this.handOff((c, r) => this.host.load(c, turn, start, r)),
      snapWait: (id, turn, start) => this.handOff((c, r) => this.host.snapWait(c, id, turn, start, r)),
      error: (code) => {
        this.starting = false;
        this.joining = false;
        this.notice = apiMessage(code);
        this.render();
      },
      renamed: (name) => {
        if (this.state) this.state = { ...this.state, name };
        if (this.room) this.room = { ...this.room, name };
        this.render();
      },
    };
  }

  /** Kapanınca menüde gösterilecek bildirim (game.ts toast). */
  onNotice: ((text: string) => void) | null = null;

  /** Oyun başladı: bağlantı oyuna geçer, lobi kapanır. */
  private handOff(go: (c: RoomClient, r: RoomInfo) => void): void {
    const c = this.client;
    const r = this.room;
    if (!c || !r) return;
    this.close(true);
    go(c, r);
  }

  private me(): LobbyPlayer | undefined {
    return this.state?.players.find((p) => p.id === this.client?.you);
  }

  private amHost(): boolean {
    return !!this.me()?.host;
  }

  // ------------------------------------------------------------------ çizim

  private render(): void {
    if (!this.isOpen || !this.room) return;
    const st = this.state;
    const room = this.room;
    const set = st?.settings ?? room.settings;
    const seats = st?.seats ?? room.seats;
    const host = this.amHost();
    const map = mapById(set.map);
    const meta = `${esc(map.name)} · ${mapSizeName(set.size)} ${set.size / 1000} km · ${set.bots ? L(`${set.bots} bot`, `${set.bots} bot${set.bots > 1 ? 's' : ''}`) : L('bot yok', 'no bots')}`;
    const players = st?.players ?? [];
    const rows = players.map((p, i) => this.seatRow(p, i, host)).join('')
      + Array.from({ length: Math.max(0, seats - players.length) }, (_, k) => this.emptyRow(players.length + k, host)).join('');
    const conn = this.conn === 'retry' ? `<p class="oda-note bad">${L('Bağlantı koptu, yeniden bağlanılıyor…', 'Connection lost, reconnecting…')}</p>`
      : !st ? `<p class="oda-note">${L('Odaya bağlanılıyor…', 'Connecting to the room…')}</p>` : '';
    const note = this.notice ? `<p class="oda-note bad">${esc(this.notice)}</p>` : '';
    const playing = st?.phase === 'play';
    // Kart bir kez kurulur; içi ve küçük pencere ayrı yenilenir: ad yazılırken gelen lobi güncellemesi alanı silmesin
    // (yazılan gitmesin, telefonda klavye kapanmasın)
    let card = this.el.querySelector<HTMLElement>('.oda-card');
    if (!card) {
      this.el.innerHTML = '<div class="oda-card" tabindex="-1" role="dialog"><div class="oda-in"></div><div class="oda-popat"></div></div><div class="oda-pickat"></div>';
      card = this.el.querySelector<HTMLElement>('.oda-card')!;
      this.pickDrawn = '';
    }
    this.renderPick();
    card.setAttribute('aria-label', `${L('Oda', 'Room')}: ${st?.name ?? room.name}`);
    this.fitTop();
    card.querySelector<HTMLElement>('.oda-in')!.innerHTML = `<div class="oda-head">
        <div class="oda-title"><h2><span>${esc(st?.name ?? room.name)}</span>${host ? `<button class="oda-ren" data-oda="rename" title="${L('Odanın adını değiştir', 'Rename the room')}" aria-label="${L('Odanın adını değiştir', 'Rename the room')}">✎</button>` : ''}</h2>
          <p>${meta}${playing ? ` · <b class="oda-live">${L('oyun sürüyor', 'game in progress')}</b>` : ''}</p></div>
        <button class="close" data-oda="leave" title="${L('Odadan çık (Esc)', 'Leave the room (Esc)')}" aria-label="${L('Odadan çık', 'Leave the room')}">✕</button>
      </div>
      ${conn}${note}
      <div class="oda-body">
        <div class="oda-seats">${this.asksHtml(players.length < seats, host)}<div class="oda-sec"><b>${L('Oyuncular', 'Players')}</b><span>${players.length} / ${seats}</span></div>${rows}${this.watchersHtml()}</div>
        <div class="oda-side">${this.sideHtml(set, seats, host)}</div>
      </div>
      <div class="oda-foot">${this.footHtml(players, seats, host)}</div>`;
    const at = card.querySelector<HTMLElement>('.oda-popat')!;
    // Ad penceresi açıkken dokunulmaz; öbür pencereler canlı bilgi gösterir, her seferinde yeniden çizilir
    if (this.pop === 'rename' && at.dataset.kind === 'rename') return;
    const active = document.activeElement;
    if (active instanceof HTMLElement && at.contains(active)) active.blur();
    at.dataset.kind = this.pop;
    at.innerHTML = this.popHtml();
    if (this.pop === 'rename') focusField(at.querySelector<HTMLInputElement>('input[name="rname"]'));
  }

  /** Kart ana menünün üst çubuğunun altından başlar (çubuk dar ekranda iki satıra inebilir: ölçülür). */
  private fitTop(): void {
    const bar = document.querySelector<HTMLElement>('#mainmenu .mm-top');
    const r = bar?.getBoundingClientRect();
    if (r && r.height) this.el.style.setProperty('--oda-top', `${Math.ceil(r.bottom + 8)}px`);
  }

  private seatRow(p: LobbyPlayer, i: number, host: boolean): string {
    const mine = p.id === this.client?.you;
    const color = TEAM_SITES[i]?.color ?? '#888';
    // Ülke oyuna girerken seçilir: lobide herkes "Ülke seçilmedi", seçim sürerken seçtiği, oyunda tarafının ülkesi
    const nat = this.state?.phase === 'play' || this.state?.pick ? p.nation : null;
    const nc = nat ? NATION_COLOR[nat as NationId] : 'transparent';
    const nation = `<span class="oda-nat ro${nat ? '' : ' none'}" style="--nc:${nc}">${esc(nationName(nat))}</span>`;
    const state = !p.online ? `<span class="oda-st off">${L('odada değil', 'not here')}</span>`
      // Oyun sürerken: oynuyor ya da lobide bekliyor
      : this.state?.phase === 'play' ? p.playing ? `<span class="oda-st play">${L('oynuyor', 'playing')}</span>` : `<span class="oda-st">${L('lobide', 'in the lobby')}</span>`
      : p.host ? `<span class="oda-st host">${CROWN}${L('kurucu', 'host')}</span>`
      : p.ready ? `<span class="oda-st ok">${L('hazır', 'ready')}</span>` : `<span class="oda-st">${L('bekliyor', 'not ready')}</span>`;
    const kick = host && !mine && this.state?.phase === 'lobby'
      ? `<button class="oda-kick${this.armedKick === p.id ? ' arm' : ''}" data-oda="kick" data-id="${p.id}" title="${L('Odadan çıkar', 'Remove from the room')}">${this.armedKick === p.id ? L('Emin misin?', 'Sure?') : '✕'}</button>`
      : '';
    return `<div class="oda-row${mine ? ' me' : ''}" style="--tc:${color}"><i class="oda-team" aria-hidden="true"></i><i class="oda-dot${p.online ? ' on' : ''}" aria-hidden="true"></i>
      <span class="oda-who"><b><span>${esc(p.name)}</span>${badges(p)}</b><small>${tagText(p.tag)}${mine ? ` · ${L('sen', 'you')}` : ''}</small></span>
      ${nation}${state}${kick}</div>`;
  }

  /**
   * Odaya girmek için izin isteyenler (kurucuya; listenin başında, telefonda kaydırmadan görünsün): izin verince davet yazılır. Boş
   * koltuk yoksa (oda ya da oyun dolu) izin verilen izleyici olarak girer.
   */
  private asksHtml(room: boolean, host: boolean): string {
    const asks = host ? this.state?.asks ?? [] : [];
    if (!asks.length) return '';
    const watch = !room || this.state?.phase === 'play';
    return `<div class="oda-sec oda-asksec"><b>${L('Girmek isteyenler', 'Asking to join')}</b><span>${asks.length}</span></div>${asks.map((a) => `<div class="oda-row ask">
      <i class="oda-team" aria-hidden="true"></i><i class="oda-dot on" aria-hidden="true"></i>
      <span class="oda-who"><b><span>${esc(a.name)}</span></b><small>${tagText(a.tag)}${watch ? ` · ${L('izleyici olarak girer', 'joins as a watcher')}` : ''}</small></span>
      <span class="oda-askact"><button class="primary" data-oda="allow" data-id="${a.id}">${L('İzin ver', 'Allow')}</button>
      <button data-oda="deny" data-id="${a.id}">${L('Reddet', 'Decline')}</button></span></div>`).join('')}`;
  }

  /** Odayı izleyenler (oda ya da oyun doluyken girenler): oyuna giremezler, lobide koltuk boşalınca oturabilirler. */
  private watchersHtml(): string {
    const list = this.state?.watchers ?? [];
    if (!list.length) return '';
    return `<div class="oda-sec oda-watchsec"><b>${L('İzleyenler', 'Watching')}</b><span>${list.length}</span></div>${list.map((w) => {
      const mine = w.id === this.client?.you;
      return `<div class="oda-row watch${mine ? ' me' : ''}"><i class="oda-eye" aria-hidden="true"></i>
        <span class="oda-who"><b><span>${esc(w.name)}</span></b><small>${tagText(w.tag)}${mine ? ` · ${L('sen', 'you')}` : ''}</small></span></div>`;
    }).join('')}`;
  }

  /** Bu cihaz odayı izliyor (üye değil): oda ya da oyun doluyken girdi. */
  private amWatcher(): boolean {
    return !!this.state && !this.me() && !!this.state.watchers?.some((w) => w.id === this.client?.you);
  }

  private emptyRow(i: number, host: boolean): string {
    const color = TEAM_SITES[i]?.color ?? '#888';
    const act = host && this.state?.phase === 'lobby' ? `<button class="oda-inv" data-oda="invite">${L('Arkadaş çağır', 'Invite a friend')}</button>` : '';
    const sub = host ? L('Arkadaşın davetle girer', 'Friends join by invite')
      : this.amWatcher() ? L('Yer alabilirsin', 'You can take it') : L('Kurucu çağıracak', 'The host will invite');
    return `<div class="oda-row empty" style="--tc:${color}"><i class="oda-team" aria-hidden="true"></i><i class="oda-dot" aria-hidden="true"></i>
      <span class="oda-who"><b class="muted">${L('Boş koltuk', 'Empty seat')}</b><small>${sub}</small></span>${act}</div>`;
  }

  /** Sağ sütun: odanın küçük haritası (başlangıç yerleri) ve ayarlar (kurana düğmeler, ötekilere yazı). */
  private sideHtml(set: RoomSettings, seats: number, host: boolean): string {
    const sides = seats + set.bots;
    // Lobide kuranın cihazı yerleri atar; oyun sürerken harekâtın gerçek yerleri sunucudan
    const own = this.state?.phase === 'lobby' ? this.layoutFor(set, sides) : null;
    if (own) this.shareSites(own);
    // Kurmayanlar kuranın attığı yerleri görür (sunucu yollar)
    const sites = own ?? (this.state?.sites?.length === sides ? this.state.sites : null);
    const map = this.seatMap(set, sites);
    if (!host || !this.setup || this.state?.phase !== 'lobby') {
      const entry = this.state?.phase === 'play' ? ''
        : set.access === 'invite' ? L(' Odaya davetle ya da kurucunun izniyle girilir.', ' Players join by invite or with the host\'s permission.')
        : L(' Kurucunun her arkadaşı arkadaş listesinden girebilir.', ' Any friend of the host can join from their friends list.');
      return `${map}<p class="oda-rule">${set.shield !== false
        ? L('Oyundan ayrılanın tarafını kimse yönetmez; üsleri ve yapıları o dönene dek, en çok 24 saat, hasar almaz.', 'Nobody runs the side of a player who leaves; their bases and buildings take no damage until they come back, for up to 24 hours.')
        : L('Oyundan ayrılanın tarafını kimse yönetmez; üsleri ve yapıları saldırıya açık kalır.', 'Nobody runs the side of a player who leaves; their bases and buildings stay open to attack.')}${entry}</p>`;
    }
    const seg = (name: string, vals: number[], cur: number, label: (v: number) => string, dis?: (v: number) => boolean) =>
      `<div class="seg oda-seg">${vals.map((v) => `<button class="${v === cur ? 'active' : ''}" data-oda="${name}" data-v="${v}"${dis?.(v) ? ' disabled' : ''}>${label(v)}</button>`).join('')}</div>`;
    const members = this.state?.players.length ?? 1;
    const seatVals = Array.from({ length: ROOM_SEATS_MAX - ROOM_SEATS_MIN + 1 }, (_, k) => ROOM_SEATS_MIN + k);
    const botVals = Array.from({ length: ROOM_SIDES_MAX - seats + 1 }, (_, k) => k);
    const maps = MAPS.filter((m) => !m.earlyAccess);
    return `${map}
      <div class="oda-set"><span class="oda-k">${L('Oyuncu', 'Players')}</span>${seg('seats', seatVals, seats, String, (v) => v < members)}</div>
      <div class="oda-set"><span class="oda-k">${L('Bot', 'Bots')}</span>${seg('bots', botVals, set.bots, String)}</div>
      <div class="oda-set"><span class="oda-k">${L('Harita', 'Map')}</span>${`<div class="seg oda-seg">${maps.map((m) => `<button class="${m.id === set.map ? 'active' : ''}" data-oda="map" data-v="${m.id}">${esc(m.name)}</button>`).join('')}</div>`}</div>
      <div class="oda-set"><span class="oda-k">${L('Büyüklük', 'Size')}</span>${seg('size', [...MAP_SIZES], set.size, (v) => `${v / 1000} km`)}</div>
      <div class="oda-set"><span class="oda-k">${L('Giriş', 'Entry')}</span><div class="seg oda-seg">
        <button class="${set.access !== 'invite' ? 'active' : ''}" data-oda="access" data-v="friends" title="${L('Arkadaşların arkadaş listesinden doğrudan girer', 'Your friends join straight from their friends list')}">${L('Her arkadaş girebilir', 'Any friend can join')}</button>
        <button class="${set.access === 'invite' ? 'active' : ''}" data-oda="access" data-v="invite" title="${L('Davet ettiğin ya da izin verdiğin girer', 'Only players you invite or allow can join')}">${L('Davetle girilir', 'Invite only')}</button></div></div>
      <label class="oda-check" title="${L('Oyundan ayrılanın tarafını kimse yönetmez. Açıkken o dönene dek, en çok 24 saat, yapıları hasar almaz, uçaksavarı ateş etmez, havadaki kolları üsse döner ve botlar ona saldırmaz.', 'Nobody runs the side of a player who leaves. When on, until they come back (up to 24 hours) their buildings take no damage, their guns hold fire, their flights return to base and bots leave them alone.')}"><input type="checkbox" data-oda="shield"${set.shield !== false ? ' checked' : ''}><span>${L('Oyundan ayrılanın üsleri ve yapıları korunsun', 'Protect the bases and buildings of a player who leaves')}</span></label>`;
  }

  private footHtml(players: LobbyPlayer[], seats: number, host: boolean): string {
    const st = this.state;
    if (!st) return '';
    if (st.phase === 'play') {
      // Oyun sürüyor: lobi kimin oynadığını gösterir, oyuna düğmeyle girilir (tarafı olan)
      const me = this.me();
      if (this.joining) return `<span class="oda-why">${L('Oyun yükleniyor…', 'Loading the game…')}</span>`;
      // Odayı izleyen (oyun doluyken geldi): oyuna giremez, arkada süren oyunu izler
      if (!me) return `<span class="oda-why">${L('Oyun dolu: yalnız izleyebilirsin. Arkada süren oyunu görüyorsun.', 'The game is full: you can only watch. The game behind is live.')}</span>`;
      if (me.seat === null || me.seat < 0) {
        return `<span class="oda-why">${L('Bu oyunda tarafın yok: oyun sen odaya girmeden başladı.', 'You have no side in this game: it started before you joined the room.')}</span>`;
      }
      const n = players.filter((p) => p.playing).length;
      const why = n ? L(`Oyun sürüyor, şu an ${n} kişi oynuyor.`, `The game is on, ${n} playing now.`)
        : L('Oyunda şu an kimse yok; girince kaldığı yerden sürer.', 'Nobody is in the game right now; it picks up where it left off when you join.');
      return `<span class="oda-why">${why}</span><button class="primary oda-go" data-oda="join">${L('Oyuna gir', 'Enter the game')}</button>`;
    }
    const full = players.length === seats;
    const allHere = players.every((p) => p.online);
    const allReady = players.every((p) => p.host || p.ready);
    if (st.pick) return `<span class="oda-why">${L('Herkes ülkesini seçiyor…', 'Everyone is picking a country…')}</span>`;
    if (!this.me()) {
      // İzleyen: boş koltuk varsa oturur; yoksa izler (oyun başlayınca arkada izler)
      if (full) return `<span class="oda-why">${L('Oda dolu: izliyorsun. Bir koltuk boşalırsa yer alabilirsin.', 'The room is full: you are watching. If a seat frees up, you can take it.')}</span>`;
      return `<span class="oda-why">${L('Boş koltuk var: yer alıp oyuna katılabilirsin.', 'There is an empty seat: take it to play.')}</span>
        <button class="primary oda-go" data-oda="sit"${this.sitting ? ' disabled' : ''}>${this.sitting ? L('Yer alınıyor…', 'Taking the seat…') : L('Yer al', 'Take a seat')}</button>`;
    }
    if (host) {
      const why = !full ? L(`Oyunu başlatmak için ${seats - players.length} oyuncu daha gerekli.`, `${seats - players.length} more ${seats - players.length === 1 ? 'player is' : 'players are'} needed to start.`)
        : !allHere ? L('Herkes odada olmalı.', 'Everyone must be in the room.')
        : !allReady ? L('Herkes hazır olmalı.', 'Everyone must be ready.') : '';
      const can = !why && !this.starting && this.layoutFor(st.settings, seats + st.settings.bots) !== null;
      return `<span class="oda-why">${why || (can ? L('Herkes hazır.', 'Everyone is ready.') : L('Harita hazırlanıyor…', 'Preparing the map…'))}</span>
        <button class="primary oda-go" data-oda="start"${can ? '' : ' disabled'}>${this.starting ? L('Başlıyor…', 'Starting…') : L('Oyunu başlat', 'Start the game')}</button>`;
    }
    const me = this.me();
    const ready = !!me?.ready;
    const why = ready ? L('Kurucunun başlatması bekleniyor. Ülkeni oyuna girerken seçeceksin.', 'Waiting for the host to start. You pick your country as the game starts.')
      : L('Hazır olunca kurucu oyunu başlatabilir.', 'When you are ready, the host can start.');
    return `<span class="oda-why">${why}</span><button class="${ready ? '' : 'primary '}oda-go" data-oda="ready">${ready ? L('Hazır değilim', 'Not ready') : L('Hazırım', 'Ready')}</button>`;
  }

  /**
   * Ülke seçimi (oyuna girerken, herkesin önünde): ülke kartları, kartın altında o ülkeyi seçenler, geri sayım. Kartlar yalnız
   * içerik değişince yeniden çizilir (dokunuşun geçişi kesilmesin); geri sayım ayrı yazılır.
   */
  private renderPick(): void {
    const at = this.el.querySelector<HTMLElement>('.oda-pickat');
    if (!at) return;
    const html = this.pickHtml();
    if (html !== this.pickDrawn) {
      this.pickDrawn = html;
      at.innerHTML = html;
    }
    if (html) this.tickPick();
    else this.stopPickTimer();
  }

  private pickHtml(): string {
    const st = this.state;
    // İzleyen ülke seçmez (oyuna girmez): seçim sürerken alt satırda bekler
    if (!st?.pick || st.phase !== 'lobby' || !this.me()) return '';
    const mine = this.me()?.nation ?? this.myPick;
    const color = (p: LobbyPlayer) => TEAM_SITES[st.players.indexOf(p)]?.color ?? '#888';
    const cards = NATIONS.map((n) => {
      const who = st.players.filter((p) => p.nation === n.id);
      const extra = who.length ? `<span class="oda-pickwho">${who.map((p) => `<span style="--tc:${color(p)}"><i aria-hidden="true"></i>${esc(p.name)}</span>`).join('')}</span>` : '';
      return nationCard(n, n.id === mine, 1, 'data-oda="pick"', extra);
    }).join('');
    const waiting = st.players.filter((p) => !p.nation);
    const host = this.amHost();
    return `<div class="np-pop oda-pickpop"><div class="np-card" role="dialog" aria-label="${L('Ülkeni seç', 'Choose your nation')}">${XM_LIGHTS}
      <div class="np-head"><h3>${L('Ülkeni seç', 'Choose your nation')}</h3>
        <p class="muted small">${L('Aynı ülkeyi başkası da seçebilir. Herkes seçince oyun başlar; süre dolunca seçmeyene rastgele bir ülke düşer.', 'Others may pick the same nation. The game starts once everyone has picked; when time runs out, anyone left gets a random nation.')}</p>
        <b class="oda-pickleft" aria-live="polite"></b></div>
      <div class="np-row">${cards}</div>
      <div class="np-foot"><span class="muted small">${waiting.length
        ? L(`Seçmeyen: ${waiting.map((p) => esc(p.name)).join(', ')}`, `Still picking: ${waiting.map((p) => esc(p.name)).join(', ')}`)
        : L('Herkes seçti, oyun başlıyor…', 'Everyone has picked, starting…')}</span>
        ${host ? `<button data-oda="pickcancel">${L('Vazgeç', 'Cancel')}</button>` : `<button data-oda="leave">${L('Odadan çık', 'Leave the room')}</button>`}</div>
    </div></div>`;
  }

  /** Geri sayım (yarım saniyede bir; yalnız yazı değişir). */
  private tickPick(): void {
    const el = this.el.querySelector<HTMLElement>('.oda-pickleft');
    const sec = Math.max(0, Math.ceil((this.pickEnd - Date.now()) / 1000));
    if (el) el.textContent = L(`${sec} sn`, `${sec} s`);
    if (!this.pickTimer) {
      this.pickTimer = window.setInterval(() => {
        if (!this.isOpen || !this.state?.pick) this.stopPickTimer();
        else this.tickPick();
      }, 500);
    }
  }

  private stopPickTimer(): void {
    if (this.pickTimer) window.clearInterval(this.pickTimer);
    this.pickTimer = 0;
  }

  private popHtml(): string {
    if (this.pop === 'invite') {
      const v = friendsView();
      const inRoom = new Set(this.state?.players.map((p) => p.tag));
      const list = (v?.friends ?? []).filter((f) => !inRoom.has(f.tag));
      const rows = list.length
        ? list.map((f) => `<div class="oda-frow"><i class="fr-dot${f.online ? ' on' : ''}" aria-hidden="true"></i><span class="oda-who"><b><span>${esc(f.name)}</span></b><small>${tagText(f.tag)}${f.online ? ` · ${L('çevrimiçi', 'online')}` : ''}</small></span>${
          this.invited.has(f.tag) ? `<span class="oda-got">${L('Çağrıldı', 'Invited')}</span>` : `<button data-oda="call" data-tag="${f.tag}">${L('Çağır', 'Invite')}</button>`}</div>`).join('')
        : `<p class="oda-empty">${v ? L('Çağrılacak arkadaşın yok. Arkadaşlar penceresinden ekleyebilirsin.', 'No friends to invite. You can add some from the Friends window.') : L('Yükleniyor…', 'Loading…')}</p>`;
      return `<div class="oda-pop" data-oda="popclose"><div class="oda-popcard" role="dialog" aria-label="${L('Arkadaş çağır', 'Invite a friend')}">
        <div class="oda-sec"><b>${L('Arkadaş çağır', 'Invite a friend')}</b><span>${L('davet arkadaşlar penceresine düşer', 'the invite shows in their Friends window')}</span></div>
        ${this.inviteErr ? `<p class="oda-note bad">${esc(this.inviteErr)}</p>` : ''}<div class="oda-flist">${rows}</div>
      </div></div>`;
    }
    if (this.pop === 'rename') {
      return `<div class="oda-pop" data-oda="popclose"><div class="oda-popcard" role="dialog" aria-label="${L('Odanın adı', 'Room name')}">
        <div class="oda-sec"><b>${L('Odanın adı', 'Room name')}</b><span>${L('herkesin listesinde değişir', 'changes in everyone\'s list')}</span></div>
        <div class="oda-renrow"><input name="rname" maxlength="${ROOM_NAME_MAX}" autocomplete="off" spellcheck="false" value="${esc(this.state?.name ?? this.room?.name ?? '')}">
        <button class="primary" data-oda="renok">${L('Kaydet', 'Save')}</button></div>
      </div></div>`;
    }
    return '';
  }

  /** Kuranın attığı başlangıç yerleri sunucuya (herkesin küçük haritası aynı olsun); sunucudaki aynıysa yollanmaz. */
  private shareSites(sites: SiteDef[]): void {
    const list = sites.map((s) => ({ x: Math.round(s.x), z: Math.round(s.z) }));
    const key = JSON.stringify(list);
    if (!this.state || JSON.stringify(this.state.sites ?? null) === key) return;
    if (this.sentSites === key && performance.now() - this.sentAt < 3000) return;
    if (this.client?.send({ t: 'sites', sites: list })) {
      this.sentSites = key;
      this.sentAt = performance.now();
    }
  }

  /**
   * Odanın küçük haritası: önizleme ve koltukların renginde başlangıç yerleri (oyuncular önce, sonra botlar); dairenin üstünde
   * oyuncunun adı (botlarda "Bot"), boş koltukta ad yok. Ad haritanın kenarına taşmaz; üst kenara yakın dairede altına yazılır.
   */
  private seatMap(set: RoomSettings, sites: { x: number; z: number }[] | null): string {
    const S = 150;
    const k = (S / MAP_BASE) * (MAP_BASE / set.size);
    const n = this.state?.seats ?? this.room?.seats ?? 2;
    const players = this.state?.players ?? [];
    const pts = (sites ?? []).map((s, i) => ({ x: S / 2 + s.x * k, y: S / 2 + s.z * k, i }));
    const dots = pts.map(({ x, y, i }) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${i < n ? 6.5 : 4.5}" fill="${TEAM_SITES[i]?.color ?? '#888'}" stroke="#fff" stroke-width="${i < n ? 2 : 1.2}"/>`).join('');
    const labels = pts.map(({ x, y, i }) => {
      const name = i < n ? players[i]?.name : L('Bot', 'Bot');
      if (!name) return '';
      const text = name.length > 12 ? `${name.slice(0, 11)}…` : name;
      const fs = i < n ? 10 : 8.5;
      // Yazının yaklaşık genişliği: kenarda içeri alınır
      const half = text.length * fs * 0.29;
      const tx = Math.min(S - 2 - half, Math.max(2 + half, x));
      const ty = y - (i < n ? 10 : 8) < fs ? y + (i < n ? 17 : 14) : y - (i < n ? 10 : 8);
      return `<text x="${tx.toFixed(1)}" y="${ty.toFixed(1)}" font-size="${fs}"${i < n ? ' class="pl"' : ''}>${esc(text)}</text>`;
    }).join('');
    return `<div class="oda-map"><img src="${mapPreview(mapById(set.map), 150)}" alt=""><svg viewBox="0 0 ${S} ${S}" aria-hidden="true">${dots}<g class="oda-maplab">${labels}</g></svg></div>`;
  }

  /**
   * Başlangıç yerleri: yalnız kuranın cihazında ve odanın haritası arka planda yüklüyken atılır (oyun başlarken herkese gider).
   * Öteki cihazlarda ve harita yüklenirken null.
   */
  private layoutFor(set: RoomSettings, sides: number): SiteDef[] | null {
    if (!this.amHost()) return null;
    const key = mapKey(set.map, set.size);
    if (terrainMap.key !== key) {
      // Arka plan yüklenince yeniden çizilir (tek bekleyiş: çizim bunu iki kez çağırır)
      if (!this.waitTimer) {
        this.waitTimer = window.setTimeout(() => {
          this.waitTimer = 0;
          if (this.isOpen) this.render();
        }, 1500);
      }
      return null;
    }
    if (this.layout?.key === key && this.layout.sides === sides) return this.layout.sites;
    if (startSitesReady()) {
      // Yerleri yalnız kuran atar ve başlatma iletisiyle herkese gider: burada ortak rastgelelik gerekmez
      const sites = rollStartSites(sides, Math.random);
      this.layout = sites ? { key, sides, sites } : null;
      return sites;
    }
    if (!this.slicing) {
      this.slicing = true;
      const step = () => {
        if (terrainMap.key !== key || buildStartSitePool(8)) {
          this.slicing = false;
          if (this.isOpen) this.render();
          return;
        }
        setTimeout(step, 0);
      };
      setTimeout(step, 0);
    }
    return null;
  }

  // ------------------------------------------------------------------ işler

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    const b = t.closest<HTMLElement>('[data-oda]');
    if (!b) return;
    const act = b.dataset.oda;
    if (act === 'popclose') {
      // Yalnız kartın dışına dokununca kapanır
      if (t === b) {
        this.pop = '';
        this.render();
      }
      return;
    }
    if ((b as HTMLButtonElement).disabled) return;
    const c = this.client;
    const st = this.state;
    const v = b.dataset.v ?? '';
    switch (act) {
      case 'leave':
        return this.leave();
      case 'pick':
        // Seçim değiştirilebilir (herkes seçene dek); sunucu yanıtlayana dek bu cihazda işaretli
        if (!st?.pick || !c?.send({ t: 'nation', nation: v })) return;
        this.myPick = v;
        if (this.me()) this.me()!.nation = v;
        return this.render();
      case 'pickcancel':
        c?.send({ t: 'pickCancel' });
        return;
      case 'sit':
        return void this.sit();
      case 'ready':
        c?.send({ t: 'ready', on: !this.me()?.ready });
        return;
      case 'join':
        // İzlenen dünya hazırsa yeniden yüklemeden oyuna geçer; değilse sunucudan yeni dünya istenir
        if (!this.host.joinWatched() && !c?.send({ t: 'join' })) return;
        this.joining = true;
        this.notice = '';
        return this.render();
      case 'invite':
        this.pop = 'invite';
        this.inviteErr = '';
        void refreshFriends().then(() => this.isOpen && this.pop === 'invite' && this.render()).catch(() => undefined);
        return this.render();
      case 'call':
        return void this.invite(b.dataset.tag ?? '');
      case 'rename':
        this.pop = 'rename';
        return this.render();
      case 'renok':
        return void this.rename();
      case 'kick': {
        const id = Number(b.dataset.id);
        if (this.armedKick !== id) {
          this.armedKick = id;
          window.setTimeout(() => {
            if (this.armedKick === id) {
              this.armedKick = 0;
              this.render();
            }
          }, 3500);
          return this.render();
        }
        this.armedKick = 0;
        c?.send({ t: 'kick', id });
        return;
      }
      case 'seats':
        c?.send({ t: 'seats', n: Number(v) });
        return;
      case 'allow':
      case 'deny':
        c?.send({ t: 'answer', id: Number(b.dataset.id), allow: act === 'allow' });
        return;
      case 'bots':
      case 'map':
      case 'size':
      case 'access':
      case 'shield': {
        if (!st) return;
        const set: RoomSettings = { ...st.settings };
        if (act === 'bots') set.bots = Number(v);
        else if (act === 'map') set.map = v;
        else if (act === 'size') set.size = Number(v);
        else if (act === 'access') set.access = v === 'invite' ? 'invite' : 'friends';
        else set.shield = (b as HTMLInputElement).checked;
        c?.send({ t: 'settings', settings: set });
        return;
      }
      case 'start': {
        if (!st) return;
        const sites = this.layoutFor(st.settings, st.seats + st.settings.bots);
        if (!sites) return;
        this.starting = true;
        this.notice = '';
        const seed = crypto.getRandomValues(new Uint32Array(1))[0];
        c?.send({ t: 'start', seed, layout: { key: mapKey(st.settings.map, st.settings.size), sites } });
        this.render();
        return;
      }
    }
  }

  /** İzleyen boş koltuğa oturur (üye olur; lobi durumu sunucudan gelir: herkes görür). */
  private async sit(): Promise<void> {
    if (!this.room || this.sitting) return;
    this.sitting = true;
    this.notice = '';
    this.render();
    try {
      await joinRoom(this.room.id);
    } catch (e) {
      this.notice = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
    }
    this.sitting = false;
    if (this.isOpen) this.render();
  }

  private async invite(tag: string): Promise<void> {
    if (!this.room || !tag) return;
    this.inviteErr = '';
    try {
      await inviteToRoom(this.room.id, tag);
      this.invited.add(tag);
    } catch (e) {
      this.inviteErr = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
    }
    if (this.isOpen) this.render();
  }

  private async rename(): Promise<void> {
    const input = this.el.querySelector<HTMLInputElement>('input[name="rname"]');
    const name = cleanRoomName(input?.value ?? '');
    if (!this.room || !name) return;
    try {
      await renameRoom(this.room.id, name);
      this.room = { ...this.room, name };
      if (this.state) this.state = { ...this.state, name };
      this.pop = '';
    } catch (e) {
      this.notice = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
      this.pop = '';
    }
    if (this.isOpen) this.render();
  }
}
