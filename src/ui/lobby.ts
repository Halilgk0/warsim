// Oda lobisi (2026-12-20, çok oyunculu; kullanıcı: "odaya girerken önce bir lobi karşılamalı, arka planda oynanan oyunun haritası,
// önde oynayanların bilgileri ve seçtikleri ülkeler"). Ana menünün 3B arka planı odanın haritasına geçer, menünün kartı gizlenir;
// sağda koyu kart: odanın adı ve ayarları, koltuklar (oyuncunun adı, etiketi, rozetleri, ülkesi, hazır mı, bağlı mı), boş
// koltukta kurana "Arkadaş çağır". Herkes istediği ülkeyi seçer (aynı ülke birden çok oyuncuda olabilir). Kuran oyuncu sayısını
// (2–5), botları ve ayrılanın tarafını botun yönetip yönetmeyeceğini seçer, herkes hazır olunca oyunu başlatır. Bağlantı
// net/room.ts; oyun başlayınca bağlantı oyuna geçer (onBegin, onLoad).

import { NATIONS, type NationId } from '../sim/nations';
import { originName } from '../sim/aircraft/specs';
import { MAPS, mapById } from '../sim/maps';
import { MAP_BASE, MAP_SIZES, TEAM_SITES, mapSizeName, type SiteDef } from '../sim/mapData';
import { mapKey, terrainMap } from '../sim/terrain';
import { buildStartSitePool, rollStartSites, startSitesReady } from '../sim/startSites';
import { RoomClient, type RoomHandlers } from '../net/room';
import { friendsView, inviteToRoom, refreshFriends, renameRoom } from '../net/friends';
import { ROOM_SEATS_MAX, ROOM_SEATS_MIN, ROOM_SIDES_MAX, cleanRoomName, type RoomInfo, type RoomSettings, ROOM_NAME_MAX } from '../net/social';
import type { LobbyPlayer, LobbyState, RoomStart } from '../net/roomProto';
import { contribRank } from '../net/shared';
import { ApiError, apiMessage } from '../net/api';
import { badgeSvg, rankSvg, testerSvg } from './badges';
import { NATION_COLOR } from './nationPick';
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
  return n ? originName(n.origin) : L('Ülke seçilmedi', 'No country yet');
};

const badges = (r: LobbyPlayer): string =>
  `${r.badge ? badgeSvg(r.badge, '1.1em', !!r.founder) : ''}${r.tester ? testerSvg('1.1em') : ''}${r.contrib ? rankSvg(contribRank(r.contrib), '1.1em', r.contrib) : ''}`;

/** Taç (kuran). */
const CROWN = '<svg class="oda-crown" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 10H5z"/></svg>';

export class LobbyBox {
  readonly el: HTMLElement;
  isOpen = false;
  room: RoomInfo | null = null;
  private client: RoomClient | null = null;
  /** Lobinin dinleyicisini kaldırır (bağlantı oyuna geçince ya da kapanınca). */
  private unlisten: (() => void) | null = null;
  /** Bu açılışta izleme başladı mı (oyun sürüyorsa bir kez). */
  private watching = false;
  private state: LobbyState | null = null;
  private notice = '';
  private conn: 'wait' | 'open' | 'retry' = 'wait';
  /** Açık küçük pencere: ülke seçimi, arkadaş çağırma, ad değiştirme. */
  private pop: '' | 'nation' | 'invite' | 'rename' = '';
  private invited = new Set<string>();
  private inviteErr = '';
  private armedKick = 0;
  private starting = false;
  /** Oyun sürerken "Oyuna katıl"a basıldı: oyun yükleniyor. */
  private joining = false;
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
  open(room: RoomInfo): void {
    this.close(true);
    this.room = room;
    this.isOpen = true;
    this.state = null;
    this.notice = '';
    this.pop = '';
    this.invited.clear();
    this.starting = false;
    this.joining = false;
    this.conn = 'wait';
    this.layout = null;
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
    this.unlisten?.();
    this.unlisten = null;
    if (!keep) this.client?.close();
    this.client = null;
    this.el.classList.add('hidden');
    this.el.innerHTML = '';
    document.getElementById('mainmenu')?.classList.remove('lobby-on');
  }

  /** Esc ve geri tuşu: önce küçük pencere, sonra lobiden çıkış. */
  escape(): void {
    if (this.pop) {
      this.pop = '';
      this.render();
      return;
    }
    this.leave();
  }

  private leave(): void {
    this.close();
    this.host.leave();
  }

  private handlers(): RoomHandlers {
    return {
      status: (s, why) => {
        if (!this.isOpen) return;
        if (s === 'closed') {
          const text = why === 'kicked' ? L('Kurucu seni odadan çıkardı.', 'The host removed you from the room.')
            : why === 'deleted' ? L('Kurucu odayı sildi.', 'The host deleted the room.')
            : why === 'replaced' ? L('Oda başka bir sekmede ya da cihazda açıldı.', 'The room was opened in another tab or device.')
            : why === 'not_member' || why === 'no_room' ? apiMessage(why) : L('Odayla bağlantı kesildi.', 'Lost the connection to the room.');
          this.leave();
          this.onNotice?.(text);
          return;
        }
        this.conn = s;
        // Katılırken bağlantı koptu: yeniden bağlanınca yine lobide (katılmak yeniden düğmeyle)
        if (s === 'retry') this.joining = false;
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
      this.el.innerHTML = '<div class="oda-card" tabindex="-1" role="dialog"><div class="oda-in"></div><div class="oda-popat"></div></div>';
      card = this.el.querySelector<HTMLElement>('.oda-card')!;
    }
    card.setAttribute('aria-label', `${L('Oda', 'Room')}: ${st?.name ?? room.name}`);
    card.querySelector<HTMLElement>('.oda-in')!.innerHTML = `<div class="oda-head">
        <div class="oda-title"><h2><span>${esc(st?.name ?? room.name)}</span>${host ? `<button class="oda-ren" data-oda="rename" title="${L('Odanın adını değiştir', 'Rename the room')}" aria-label="${L('Odanın adını değiştir', 'Rename the room')}">✎</button>` : ''}</h2>
          <p>${meta}${playing ? ` · <b class="oda-live">${L('oyun sürüyor', 'game in progress')}</b>` : ''}</p></div>
        <button class="close" data-oda="leave" title="${L('Odadan çık (Esc)', 'Leave the room (Esc)')}" aria-label="${L('Odadan çık', 'Leave the room')}">✕</button>
      </div>
      ${conn}${note}
      <div class="oda-body">
        <div class="oda-seats"><div class="oda-sec"><b>${L('Oyuncular', 'Players')}</b><span>${players.length} / ${seats}</span></div>${rows}</div>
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

  private seatRow(p: LobbyPlayer, i: number, host: boolean): string {
    const mine = p.id === this.client?.you;
    const color = TEAM_SITES[i]?.color ?? '#888';
    const nc = p.nation ? NATION_COLOR[p.nation as NationId] : 'transparent';
    const nation = mine && this.state?.phase === 'lobby'
      ? `<button class="oda-nat${p.nation ? '' : ' none'}" data-oda="nation" style="--nc:${nc}">${esc(nationName(p.nation))}<i aria-hidden="true">▾</i></button>`
      : `<span class="oda-nat ro${p.nation ? '' : ' none'}" style="--nc:${nc}">${esc(nationName(p.nation))}</span>`;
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

  private emptyRow(i: number, host: boolean): string {
    const color = TEAM_SITES[i]?.color ?? '#888';
    const act = host && this.state?.phase === 'lobby' ? `<button class="oda-inv" data-oda="invite">${L('Arkadaş çağır', 'Invite a friend')}</button>` : '';
    return `<div class="oda-row empty" style="--tc:${color}"><i class="oda-team" aria-hidden="true"></i><i class="oda-dot" aria-hidden="true"></i>
      <span class="oda-who"><b class="muted">${L('Boş koltuk', 'Empty seat')}</b><small>${host ? L('Arkadaşın davetle girer', 'Friends join by invite') : L('Kurucu çağıracak', 'The host will invite')}</small></span>${act}</div>`;
  }

  /** Sağ sütun: odanın küçük haritası (başlangıç yerleri) ve ayarlar (kurana düğmeler, ötekilere yazı). */
  private sideHtml(set: RoomSettings, seats: number, host: boolean): string {
    const sides = seats + set.bots;
    const sites = this.layoutFor(set, sides);
    const map = this.seatMap(set, sites);
    if (!host || this.state?.phase !== 'lobby') {
      return `${map}<p class="oda-rule">${set.botTakeover
        ? L('Ayrılan oyuncunun tarafını bot yönetir, dönünce kendisine geçer.', 'A bot runs the side of a player who leaves until they come back.')
        : L('Ayrılan oyuncunun tarafı kendi otomatik işleriyle bekler.', 'A player who leaves keeps their side; it waits with its automatic jobs.')}</p>`;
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
      <label class="oda-check"><input type="checkbox" data-oda="take"${set.botTakeover ? ' checked' : ''}><span>${L('Ayrılan oyuncunun tarafını bot yönetsin', 'A bot runs the side of a player who leaves')}</span></label>`;
  }

  private footHtml(players: LobbyPlayer[], seats: number, host: boolean): string {
    const st = this.state;
    if (!st) return '';
    if (st.phase === 'play') {
      // Oyun sürüyor: lobi kimin oynadığını gösterir, oyuna düğmeyle girilir (tarafı olan)
      const me = this.me();
      if (this.joining) return `<span class="oda-why">${L('Oyun yükleniyor…', 'Loading the game…')}</span>`;
      if (!me || me.seat === null || me.seat < 0) {
        return `<span class="oda-why">${L('Bu oyunda tarafın yok: oyun sen odaya girmeden başladı.', 'You have no side in this game: it started before you joined the room.')}</span>`;
      }
      const n = players.filter((p) => p.playing).length;
      const why = n ? L(`Oyun sürüyor, şu an ${n} kişi oynuyor.`, `The game is on, ${n} playing now.`)
        : L('Oyunda şu an kimse yok; girince kaldığı yerden sürer.', 'Nobody is in the game right now; it picks up where it left off when you join.');
      return `<span class="oda-why">${why}</span><button class="primary oda-go" data-oda="join">${L('Oyuna katıl', 'Join the game')}</button>`;
    }
    const full = players.length === seats;
    const allHere = players.every((p) => p.online);
    const allReady = players.every((p) => p.host || p.ready);
    const noNation = players.some((p) => !p.nation);
    if (host) {
      const why = !full ? L(`Oyunu başlatmak için ${seats - players.length} oyuncu daha gerekli.`, `${seats - players.length} more ${seats - players.length === 1 ? 'player is' : 'players are'} needed to start.`)
        : !allHere ? L('Herkes odada olmalı.', 'Everyone must be in the room.')
        : noNation ? L('Herkes bir ülke seçmeli.', 'Everyone must pick a country.')
        : !allReady ? L('Herkes hazır olmalı.', 'Everyone must be ready.') : '';
      const can = !why && !this.starting && this.layoutFor(st.settings, seats + st.settings.bots) !== null;
      return `<span class="oda-why">${why || (can ? L('Herkes hazır.', 'Everyone is ready.') : L('Harita hazırlanıyor…', 'Preparing the map…'))}</span>
        <button class="primary oda-go" data-oda="start"${can ? '' : ' disabled'}>${this.starting ? L('Başlıyor…', 'Starting…') : L('Oyunu başlat', 'Start the game')}</button>`;
    }
    const me = this.me();
    const ready = !!me?.ready;
    const why = !me?.nation ? L('Önce ülkeni seç.', 'Pick your country first.') : ready ? L('Kurucunun başlatması bekleniyor.', 'Waiting for the host to start.') : L('Hazır olunca kurucu oyunu başlatabilir.', 'When you are ready, the host can start.');
    return `<span class="oda-why">${why}</span><button class="${ready ? '' : 'primary '}oda-go" data-oda="ready"${me?.nation ? '' : ' disabled'}>${ready ? L('Hazır değilim', 'Not ready') : L('Hazırım', 'Ready')}</button>`;
  }

  private popHtml(): string {
    if (this.pop === 'nation') {
      const cur = this.me()?.nation;
      return `<div class="oda-pop" data-oda="popclose"><div class="oda-popcard" role="dialog" aria-label="${L('Ülke seç', 'Pick a country')}">
        <div class="oda-sec"><b>${L('Ülkeni seç', 'Pick your country')}</b><span>${L('aynı ülkeyi başkası da seçebilir', 'others may pick the same one')}</span></div>
        ${NATIONS.map((n) => `<button class="oda-natrow${n.id === cur ? ' active' : ''}" data-oda="pick" data-v="${n.id}" style="--nc:${NATION_COLOR[n.id]}"><i aria-hidden="true"></i><b>${esc(originName(n.origin))}</b>${n.id === cur ? `<small>${L('seçili', 'selected')}</small>` : ''}</button>`).join('')}
      </div></div>`;
    }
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

  /** Odanın küçük haritası: önizleme ve koltukların renginde başlangıç yerleri (oyuncular önce, sonra botlar). */
  private seatMap(set: RoomSettings, sites: SiteDef[] | null): string {
    const S = 150;
    const k = (S / MAP_BASE) * (MAP_BASE / set.size);
    const n = this.state?.seats ?? this.room?.seats ?? 2;
    const dots = (sites ?? []).map((s, i) => `<circle cx="${(S / 2 + s.x * k).toFixed(1)}" cy="${(S / 2 + s.z * k).toFixed(1)}" r="${i < n ? 6.5 : 4.5}" fill="${TEAM_SITES[i]?.color ?? '#888'}" stroke="#fff" stroke-width="${i < n ? 2 : 1.2}"/>`).join('');
    return `<div class="oda-map"><img src="${mapPreview(mapById(set.map), 150)}" alt=""><svg viewBox="0 0 ${S} ${S}" aria-hidden="true">${dots}</svg></div>`;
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
      case 'nation':
        this.pop = 'nation';
        return this.render();
      case 'pick':
        c?.send({ t: 'nation', nation: v });
        this.pop = '';
        return this.render();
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
      case 'bots':
      case 'map':
      case 'size':
      case 'take': {
        if (!st) return;
        const set: RoomSettings = { ...st.settings };
        if (act === 'bots') set.bots = Number(v);
        else if (act === 'map') set.map = v;
        else if (act === 'size') set.size = Number(v);
        else set.botTakeover = (b as HTMLInputElement).checked;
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
