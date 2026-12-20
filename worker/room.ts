// Oda sunucusu (2026-12-20, çok oyunculu): Cloudflare Durable Object, oda başına bir tane. Oyuncular WebSocket'le bağlanır
// (worker/index.ts roomSocket bileti doğrular, oyuncunun bilgisini başlıkla verir). Biçim ve kurallar src/net/roomProto.ts.
//
// - Lobi: ülke seçimi, hazır, koltuk sayısı ve ayarlar (yalnız kuran), oyuncu çıkarma, başlat. Lobide kimse bir şey yapmazken
//   nesne uyur (WebSocket Hibernation: uyurken süre ücreti yok); durum depoda (ctx.storage).
// - Oyun: her TURN_MS'de bir tur; turda o ana dek gelen emirler ve olaylar (oyuncu ayrıldı/döndü). Oyun akarken nesne uyanık kalır.
//   Odaya ilk giren oyunu yönetir (authority): oda kaydını yükler, anlık kaydı verir. Yeni gelen ya da özeti tutmayan olunca herkes
//   aynı turda authority'nin anlık kaydını yükler; o sırada tur gelmez.
// - Odadaki oyuncu sayısı veritabanına yazılır (kayıt listesinde "şu an N kişi oynuyor").

import { DurableObject } from 'cloudflare:workers';
import { ASKS_MAX, CMD_MAX, HASH_EVERY, LOG_TURNS, PICK_MS, PROTO, ROOM_SPEEDS, SAVE_EVERY, STEPS_PER_TURN, TURN_MS, type ClientMsg, type LobbyPlayer, type LobbyState, type RoomAsk, type RoomStart, type RoomWatcher, type ServerMsg, type TurnEvent } from '../src/net/roomProto';
import { HERE_EVERY_MS, ROOM_SEATS_MAX, ROOM_SEATS_MIN, ROOM_WATCHERS_MAX, cleanRoomSettings, validNation, type RoomSettings } from '../src/net/social';
import { NATION_IDS, type PlayerBadges } from '../src/net/shared';

interface RoomEnv { DB: D1Database }

interface RoomRow { id: string; host: number; name: string; seats: number; settings: string; state: string }

/** Bağlantının eki (uyuyup uyanınca da durur): oyuncu, bağlanma anı, oyunu yüklediği tur (null: yüklemedi). */
interface Peer extends PlayerBadges {
  id: number;
  tag: string;
  name: string;
  host: boolean;
  looks: Record<string, string>;
  at: number;
  loaded: number | null;
  /** Oyunda olmak istiyor (oyun lobiden başladı, "Oyuna katıl" dedi ya da oyundayken yeniden bağlandı); yoksa yalnız lobiyi görür. */
  want?: boolean;
  /** Arkadaş listesi için odada olduğunu en son yazdığı an (here). */
  hereAt?: number;
  /** Lobide oyunu izliyor (oyuncu sayılmaz; Watch). */
  watch?: Watch;
}

/**
 * İzleyici: kaydını bekliyor (wait: canlı kayıt ya da herkesin yüklediği eşitleme kaydı), dünyası oyunla aynı (live), oyunda kimse
 * yokken oda kaydına bakıyor (frozen) ya da bekleme (yükleme, eşitleme) bitince başlayacak (pending). wait ve live izleyiciye turlar gider.
 */
interface Watch {
  st: 'wait' | 'live' | 'frozen' | 'pending';
  /** Beklenen kaydın kimliği, turu ve dünyanın sürümü. */
  id: number;
  turn: number;
  epoch: number;
  /** Beklenen kayıt canlı kayıt mı (değilse eşitleme kaydı: snap iletileri). */
  live: boolean;
  /** Kaydı gelmeden "Oyuna katıl" dedi: dünyasını kurunca katılır. */
  join?: boolean;
  /** Özeti tutmadığı için son yeniden kayıt (en çok RESYNC_GAP_MS'de bir). */
  fixAt?: number;
}

/** Depodaki kalıcı durum. */
interface Saved {
  phase: 'lobby' | 'play';
  ready: Record<number, boolean>;
  nations: Record<number, string>;
  start: RoomStart | null;
  turn: number;
  speed: number;
  /** Dünyanın sürümü (roomProto.ts begin): yeni başlangıç, oda kaydı ya da anlık kayıtla artar. */
  epoch?: number;
  /** Ülke seçimi sürüyor (lobi evresinde): bitiş anı, kuranın tohumu ve dizilişi. */
  pick?: { until: number; seed: number; layout: unknown } | null;
  /** Odaya girmek için kurucunun iznini bekleyenler (worker/index.ts roomAsk). */
  asks?: RoomAsk[];
}

/** Bekleme: anlık kayıt ya da başlangıç yüklenene dek tur yok. */
interface Hold { turn: number; wait: Set<number>; since: number; snap: number | null }

/** Başlangıç dizilişindeki yerler (lobinin küçük haritası için yalnız konum). */
function layoutSites(layout: unknown): { x: number; z: number }[] | null {
  const sites = (layout as { sites?: unknown } | null)?.sites;
  if (!Array.isArray(sites)) return null;
  const out = sites.filter((x): x is { x: number; z: number } => !!x && Number.isFinite((x as { x: number }).x) && Number.isFinite((x as { z: number }).z));
  return out.map((x) => ({ x: Math.round(x.x), z: Math.round(x.z) }));
}

/** Bekleme bu kadar sürerse yükleyemeyen bağlantı kapanır. */
const HOLD_MS = 45000;
/** Özet tutmazsa iki eşitleme arası en az. */
const RESYNC_GAP_MS = 30000;

export class RoomServer extends DurableObject<RoomEnv> {
  private room: RoomRow | null = null;
  private s: Saved | null = null;
  private queue: [number, unknown][] = [];
  private events: TurnEvent[] = [];
  private timer: ReturnType<typeof setInterval> | null = null;
  private hold: Hold | null = null;
  private snapId = 0;
  /** Turun özetleri: tur → authority'nin özeti. */
  private hashes = new Map<number, string>();
  private lastResync = 0;
  /** Ülke seçiminin süresi (nesne uyursa kaybolur; iletilerde de bakılır). */
  private pickTimer: ReturnType<typeof setTimeout> | null = null;
  /** Kuranın önizlediği başlangıç yerleri (bellekte; ayar değişince düşer, kuranın cihazı yeniden yollar). */
  private sites: { x: number; z: number }[] | null = null;
  /** Son turlar (bellekte; nesne uyuyunca gider): log[0] logFrom. turunun iletisi. */
  private log: Extract<ServerMsg, { t: 'turn' }>[] = [];
  private logFrom = Number.POSITIVE_INFINITY;

  // ------------------------------------------------------------ giriş

  async fetch(req: Request): Promise<Response> {
    const url = new URL(req.url);
    if (url.pathname === '/tell') return this.tell(await req.json() as Record<string, unknown>);
    const player = JSON.parse(decodeURIComponent(req.headers.get('x-wsb-player') ?? '%7B%7D')) as Peer & { nation: string | null; seat: number | null };
    this.room = JSON.parse(decodeURIComponent(req.headers.get('x-wsb-room') ?? '%7B%7D')) as RoomRow;
    await this.ctx.storage.put('room', this.room);
    const s = await this.state();
    // Hesap başına bir bağlantı: aynı hesabın eski bağlantısı (başka sekme, kopan telefon) kapanır
    for (const ws of this.ctx.getWebSockets()) if (this.peer(ws)?.id === player.id) this.drop(ws, 4000, 'replaced');
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    this.ctx.acceptWebSocket(server);
    // Üye olmayan izleyicidir (oda ya da oyun dolu); izleyici yeri doluysa bağlantı hemen kapanır (yeniden denenmez)
    const ids = new Set((await this.members()).map((m) => m.id));
    if (!ids.has(player.id) && this.watchers(ids).length >= ROOM_WATCHERS_MAX) {
      this.drop(server, 4006, 'watch_full');
      return new Response(null, { status: 101, webSocket: client });
    }
    const peer: Peer = { id: player.id, tag: player.tag, name: player.name, host: player.host, looks: player.looks ?? {}, at: Date.now(), loaded: null,
      badge: player.badge, founder: player.founder, tester: player.tester, contrib: player.contrib, hereAt: Date.now() };
    server.serializeAttachment(peer);
    await this.here(player.id, true);
    // İzin isteyen davetle girdi: istek düşer
    if (s.asks?.some((x) => x.id === player.id)) {
      s.asks = s.asks.filter((x) => x.id !== player.id);
      await this.ctx.storage.put('saved', s);
    }
    this.send(server, { t: 'welcome', you: player.id, lobby: await this.lobby(), proto: PROTO });
    // Oyun sürerken: yeniden bağlanan oturum (kaldığı tur ya da join=1) hemen oyuna girer; yeni gelen önce lobiyi görür ("Oyuna katıl")
    if (s.phase === 'play' && (url.searchParams.has('from') || url.searchParams.get('join') === '1')
      && s.start?.players.some((x) => x.id === player.id)) {
      this.setPeer(server, { ...peer, want: true });
      const from = url.searchParams.has('from') ? Number(url.searchParams.get('from')) : NaN;
      if (!(await this.resume(server, from, Number(url.searchParams.get('epoch'))))) await this.joinGame(server);
    }
    await this.presence();
    return new Response(null, { status: 101, webSocket: client });
  }

  /** Sunucudan haber (worker/index.ts tellRoom): ad değişti, oda silindi, oyuncu lobiden ayrıldı. */
  private async tell(msg: Record<string, unknown>): Promise<Response> {
    if (msg.t === 'renamed' && typeof msg.name === 'string') {
      if (this.room) {
        this.room.name = msg.name;
        await this.ctx.storage.put('room', this.room);
      }
      this.broadcast({ t: 'renamed', name: msg.name });
    } else if (msg.t === 'deleted') {
      this.broadcast({ t: 'deleted' });
      for (const ws of this.ctx.getWebSockets()) this.drop(ws, 4004, 'deleted');
      this.stop();
      await this.ctx.storage.deleteAll();
      this.s = null;
    } else if (msg.t === 'left' && typeof msg.account === 'number') {
      for (const ws of this.ctx.getWebSockets()) if (this.peer(ws)?.id === msg.account) this.drop(ws, 4003, 'left');
      await this.presence();
    } else if (msg.t === 'ask' && typeof msg.id === 'number' && typeof msg.name === 'string') {
      // İzin isteği (lobide ve oyun sürerken): aynı kişinin eskisi yenilenir, en çok ASKS_MAX; kurucu lobide ya da oyunun içinde görür
      const s = await this.state();
      s.asks = [...(s.asks ?? []).filter((x) => x.id !== msg.id), { id: msg.id, tag: String(msg.tag ?? ''), name: msg.name.slice(0, 40), at: Date.now() }].slice(-ASKS_MAX);
      await this.ctx.storage.put('saved', s);
      if (this.room && this.open().length) await this.show();
    } else if (msg.t === 'members') {
      // Üye oldu (izlerken oturan da): lobidekiler hemen görür
      if (this.room && this.open().length) await this.presence();
    }
    return new Response('ok');
  }

  async webSocketMessage(ws: WebSocket, raw: string | ArrayBuffer): Promise<void> {
    if (typeof raw !== 'string' || raw.length > 600000) return;
    let m: ClientMsg;
    try {
      m = JSON.parse(raw) as ClientMsg;
    } catch {
      return;
    }
    const p = this.peer(ws);
    if (!p) return;
    const s = await this.state();
    // Ülke seçiminin süresi doldu (zamanlayıcı nesne uyuyunca kaybolabilir: her iletide de bakılır; istemci birkaç saniyede bir ping atar)
    if (s.pick && Date.now() >= s.pick.until) await this.endPick();
    switch (m.t) {
      case 'ping':
        this.send(ws, { t: 'pong', at: m.at, now: Date.now() });
        // Arkadaş listesindeki "şu an odada" tazelenir
        if (Date.now() - (p.hereAt ?? 0) >= HERE_EVERY_MS) {
          this.setPeer(ws, { ...p, hereAt: Date.now() });
          await this.here(p.id, true);
        }
        return;
      case 'answer': {
        // Kurucu izin isteğini yanıtlar (lobide ya da oyunun içinde): izin verirse davet yazılır, isteyen arkadaş listesinden davetle girer
        if (!p.host || typeof m.id !== 'number' || !s.asks?.some((x) => x.id === m.id)) return;
        s.asks = s.asks.filter((x) => x.id !== m.id);
        if (m.allow) {
          await this.env.DB.prepare('INSERT OR REPLACE INTO room_invites (room, account, by, at) VALUES (?, ?, ?, ?)').bind(this.room!.id, m.id, p.id, Date.now()).run().catch(() => undefined);
        }
        return this.saveAndShow();
      }
      case 'nation':
        // Yalnız ülke seçiminde (oyuna girerken) ve üyeler; herkes seçince oyun başlar
        if (s.phase !== 'lobby' || !s.pick || !validNation(m.nation) || !(await this.isMember(p.id))) return;
        s.nations[p.id] = m.nation;
        await this.env.DB.prepare('UPDATE room_members SET nation = ? WHERE room = ? AND account = ?').bind(m.nation, this.room!.id, p.id).run();
        if ((await this.members()).every((x) => s.nations[x.id])) return this.endPick();
        return this.saveAndShow();
      case 'pickCancel':
        if (s.phase !== 'lobby' || !s.pick || !p.host) return;
        return this.cancelPick();
      case 'sites': {
        if (s.phase !== 'lobby' || !p.host || !Array.isArray(m.sites) || m.sites.length > 8) return;
        const ok = m.sites.every((x) => x && Number.isFinite(x.x) && Number.isFinite(x.z) && Math.abs(x.x) < 400000 && Math.abs(x.z) < 400000);
        if (!ok) return;
        this.sites = m.sites.map((x) => ({ x: Math.round(x.x), z: Math.round(x.z) }));
        return this.show();
      }
      case 'ready':
        if (s.phase !== 'lobby' || s.pick || !(await this.isMember(p.id))) return;
        s.ready[p.id] = !!m.on;
        return this.saveAndShow();
      case 'seats': {
        if (s.phase !== 'lobby' || s.pick || !p.host) return;
        const n = Math.round(Number(m.n));
        const members = (await this.members()).length;
        if (!(n >= ROOM_SEATS_MIN && n <= ROOM_SEATS_MAX) || n < members) return this.send(ws, { t: 'error', code: 'seats_low' });
        const settings = cleanRoomSettings(JSON.parse(this.room!.settings), n);
        await this.env.DB.prepare('UPDATE rooms SET seats = ?, settings = ?, updated = ? WHERE id = ?').bind(n, JSON.stringify(settings), Date.now(), this.room!.id).run();
        this.room = { ...this.room!, seats: n, settings: JSON.stringify(settings) };
        await this.ctx.storage.put('room', this.room);
        this.sites = null;
        return this.saveAndShow();
      }
      case 'settings': {
        if (s.phase !== 'lobby' || s.pick || !p.host) return;
        const settings = cleanRoomSettings(m.settings, this.room!.seats);
        await this.env.DB.prepare('UPDATE rooms SET settings = ?, updated = ? WHERE id = ?').bind(JSON.stringify(settings), Date.now(), this.room!.id).run();
        this.room = { ...this.room!, settings: JSON.stringify(settings) };
        await this.ctx.storage.put('room', this.room);
        // Ayar değişince hazırlar düşer: herkes yeni ayarı görsün
        s.ready = {};
        this.sites = null;
        return this.saveAndShow();
      }
      case 'kick': {
        if (s.phase !== 'lobby' || s.pick || !p.host || m.id === p.id) return;
        await this.env.DB.prepare('DELETE FROM room_members WHERE room = ? AND account = ?').bind(this.room!.id, m.id).run();
        for (const w of this.ctx.getWebSockets()) if (this.peer(w)?.id === m.id) {
          this.send(w, { t: 'kicked' });
          this.drop(w, 4002, 'kicked');
        }
        delete s.ready[m.id];
        return this.saveAndShow();
      }
      case 'start':
        return this.startPick(ws, p, m.seed, m.layout);
      case 'join': {
        // Lobiden oyuna: tarafı olan, oyunda olmayan ve zaten yüklemeyi beklemeyen
        if (s.phase !== 'play' || p.loaded !== null || this.hold?.wait.has(p.id) || !s.start?.players.some((x) => x.id === p.id)) return;
        // İzlerken: dünyası oyunla aynıysa yeniden yükleme yok, kimse beklemez; kaydı daha kurulmadıysa kurunca katılır
        if (p.watch && p.watch.st !== 'frozen') {
          if (p.watch.st === 'live' && p.watch.epoch === (s.epoch ?? 0)) return this.joinWatched(ws);
          this.setPeer(ws, { ...p, watch: { ...p.watch, join: true } });
          return;
        }
        this.setPeer(ws, { ...p, want: true, watch: undefined });
        return this.joinGame(ws);
      }
      case 'cmd': {
        if (s.phase !== 'play' || p.loaded === null) return;
        const seat = s.start?.players.findIndex((x) => x.id === p.id) ?? -1;
        if (seat < 0 || JSON.stringify(m.c).length > CMD_MAX) return;
        this.queue.push([seat, m.c]);
        return;
      }
      case 'speed': {
        if (s.phase !== 'play' || !(ROOM_SPEEDS as readonly number[]).includes(m.s)) return;
        // Hızı kuran, kuran oyunda yoksa oyunu yöneten belirler
        const lead = this.peers().some((x) => x.host && x.loaded !== null) ? p.host : this.authority()?.id === p.id;
        if (!lead) return;
        s.speed = m.s;
        await this.ctx.storage.put('saved', s);
        return this.show();
      }
      case 'hash':
        return this.checkHash(ws, p, m.turn, String(m.h));
      case 'snap':
        return this.relaySnap(ws, p, m);
      case 'loaded':
        // İzleyici oyuncu olmaz (oyuna katılmak join ile); katılmaya geçen izleyicinin izlemesi biter
        if (p.watch && !p.want) return;
        return this.loaded(ws, { ...p, watch: undefined }, m.turn);
      case 'watch':
        return this.startWatch(ws);
      case 'live':
        return this.relayLive(p, m);
      case 'watching':
        return this.watching(ws, p, m.turn, m.epoch);
    }
  }

  async webSocketClose(ws: WebSocket): Promise<void> {
    await this.left(ws);
  }

  async webSocketError(ws: WebSocket): Promise<void> {
    await this.left(ws);
  }

  // ------------------------------------------------------------ durum

  private async state(): Promise<Saved> {
    if (this.s) return this.s;
    this.room ??= (await this.ctx.storage.get<RoomRow>('room')) ?? null;
    this.s = (await this.ctx.storage.get<Saved>('saved')) ?? {
      phase: this.room?.state === 'play' ? 'play' : 'lobby', ready: {}, nations: {}, start: null, turn: 0, speed: 1,
    };
    return this.s;
  }

  private peer(ws: WebSocket): Peer | null {
    try {
      return (ws.deserializeAttachment() as Peer | null) ?? null;
    } catch {
      return null;
    }
  }

  private setPeer(ws: WebSocket, p: Peer): void {
    ws.serializeAttachment(p);
  }

  /** Açık bağlantılar (kapanmakta olan, kapanış olayı gelene dek listede durur: sayılmaz). */
  private open(): WebSocket[] {
    return this.ctx.getWebSockets().filter((w) => w.readyState === WebSocket.OPEN);
  }

  private peers(): Peer[] {
    return this.open().map((w) => this.peer(w)).filter((p): p is Peer => !!p);
  }

  private socketOf(id: number): WebSocket | null {
    return this.open().find((w) => this.peer(w)?.id === id) ?? null;
  }

  /** Oyunu yöneten: oyunu yüklemiş bağlantılardan en önce gelen. */
  private authority(): Peer | null {
    const ps = this.peers().filter((p) => p.loaded !== null).sort((a, b) => a.at - b.at);
    return ps[0] ?? null;
  }

  private send(ws: WebSocket, m: ServerMsg): void {
    try {
      ws.send(JSON.stringify(m));
    } catch {
      /* kapanan bağlantı */
    }
  }

  private broadcast(m: ServerMsg, only?: (p: Peer) => boolean): void {
    const text = JSON.stringify(m);
    for (const ws of this.open()) {
      const p = this.peer(ws);
      if (!p || (only && !only(p))) continue;
      try {
        ws.send(text);
      } catch {
        /* kapanan bağlantı */
      }
    }
  }

  private drop(ws: WebSocket, code: number, reason: string): void {
    try {
      ws.close(code, reason);
    } catch {
      /* zaten kapalı */
    }
  }

  private async isMember(id: number): Promise<boolean> {
    return (await this.members()).some((m) => m.id === id);
  }

  /** Odayı izleyenler: bağlı olup üye olmayanlar (oda ya da oyun doluyken girenler). ids: üyeler. */
  private watchers(ids: Set<number>): RoomWatcher[] {
    const out = new Map<number, RoomWatcher>();
    for (const p of this.peers()) if (p.id > 0 && !ids.has(p.id)) out.set(p.id, { id: p.id, tag: p.tag, name: p.name });
    return [...out.values()];
  }

  /** Odanın üyeleri (veritabanından, katılma sırasıyla). */
  private async members(): Promise<{ id: number; name: string; tag: string | null; nation: string | null; seat: number | null }[]> {
    const { results } = await this.env.DB.prepare(
      'SELECT m.account AS id, x.name AS name, x.tag AS tag, m.nation AS nation, m.seat AS seat FROM room_members m JOIN accounts x ON x.id = m.account WHERE m.room = ? ORDER BY m.joined',
    ).bind(this.room!.id).all<{ id: number; name: string; tag: string | null; nation: string | null; seat: number | null }>();
    return results;
  }

  private async lobby(): Promise<LobbyState> {
    const s = await this.state();
    const peers = this.peers();
    const room = this.room!;
    const list = await this.members();
    const players: LobbyPlayer[] = list.map((m) => {
      const p = peers.find((x) => x.id === m.id);
      const seat = s.start ? s.start.players.findIndex((x) => x.id === m.id) : -1;
      return {
        // Ülke lobide yok (oyuna girerken seçilir): seçim sürerken seçtiği, oyunda tarafının ülkesi
        id: m.id, tag: m.tag ?? '', name: m.name, nation: s.phase === 'play' ? s.nations[m.id] ?? m.nation : s.pick ? s.nations[m.id] ?? null : null,
        ready: !!s.ready[m.id] || m.id === room.host,
        host: m.id === room.host, online: !!p, playing: !!p && p.loaded !== null, seat: seat >= 0 ? seat : m.seat, looks: p?.looks ?? {},
        badge: p?.badge, founder: p?.founder, tester: p?.tester, contrib: p?.contrib,
      };
    });
    let settings: unknown = {};
    try { settings = JSON.parse(room.settings); } catch { /* varsayılan */ }
    return {
      name: room.name, seats: room.seats, settings: cleanRoomSettings(settings, room.seats), phase: s.phase, players, authority: this.authority()?.id ?? null, speed: s.speed,
      pick: s.phase === 'lobby' && s.pick ? { left: Math.max(0, s.pick.until - Date.now()) } : null,
      // Oyun sürerken harekâtın gerçek başlangıç yerleri
      sites: s.phase === 'lobby' ? this.sites : layoutSites(s.start?.layout),
      asks: s.asks ?? [],
      watchers: this.watchers(new Set(list.map((m) => m.id))),
    };
  }

  private async show(): Promise<void> {
    this.broadcast({ t: 'lobby', lobby: await this.lobby() });
  }

  private async saveAndShow(): Promise<void> {
    await this.ctx.storage.put('saved', this.s);
    await this.show();
  }

  /**
   * Arkadaş listesindeki "şu an lobide / oyunda" (accounts.room_id, room_at; migration 0021): bağlanınca, bağlıyken HERE_EVERY_MS'de
   * bir, ayrılınca 0. Sütun yoksa (eski veritabanı) sessizce geçer.
   */
  private async here(id: number, on: boolean): Promise<void> {
    if (!this.room) return;
    const now = Date.now();
    const q = on
      ? this.env.DB.prepare('UPDATE accounts SET room_id = ?, room_at = ?, seen_at = MAX(seen_at, ?) WHERE id = ?').bind(this.room.id, now, now, id)
      : this.env.DB.prepare('UPDATE accounts SET room_at = 0 WHERE id = ? AND room_id = ?').bind(id, this.room.id);
    await q.run().catch(() => undefined);
  }

  /** Odadaki oyuncu sayısı veritabanına (kayıt listesi: oyun sürerken oynayanlar, lobide odadakiler) ve herkese. */
  private async presence(): Promise<void> {
    const s = await this.state();
    const peers = this.peers();
    // Lobide odadaki üyeler (izleyiciler sayılmaz), oyunda oynayanlar
    const ids = s.phase === 'play' ? null : new Set((await this.members()).map((m) => m.id));
    const n = ids ? new Set(peers.filter((p) => ids.has(p.id)).map((p) => p.id)).size : peers.filter((p) => p.loaded !== null).length;
    if (this.room) {
      await this.env.DB.prepare('UPDATE rooms SET online = ?, online_at = ? WHERE id = ?').bind(n, Date.now(), this.room.id).run().catch(() => undefined);
    }
    await this.show();
  }

  // ------------------------------------------------------------ oyun

  /**
   * Kuran "Başlat" der: koltuklar dolu, herkes hazır. Önce ülke seçimi (PICK_MS): herkes seçince ya da süre dolunca oyun başlar.
   * Tohum ve diziliş kuranın cihazından, seçim boyunca saklanır.
   */
  private async startPick(ws: WebSocket, p: Peer, seed: number, layout: unknown): Promise<void> {
    const s = await this.state();
    if (s.phase !== 'lobby' || s.pick || !p.host) return;
    const room = this.room!;
    const list = await this.members();
    const online = new Set(this.peers().map((x) => x.id));
    if (list.length !== room.seats || list.some((m) => !online.has(m.id))) return this.send(ws, { t: 'error', code: 'seats_empty' });
    if (list.some((m) => m.id !== room.host && !s.ready[m.id])) return this.send(ws, { t: 'error', code: 'not_ready' });
    if (!Number.isInteger(seed) || seed < 0 || seed > 0xffffffff || JSON.stringify(layout ?? null).length > 20000) return this.send(ws, { t: 'error', code: 'bad_start' });
    s.pick = { until: Date.now() + PICK_MS, seed, layout };
    s.nations = {};
    if (this.pickTimer) clearTimeout(this.pickTimer);
    this.pickTimer = setTimeout(() => void this.state().then((x) => (x.pick ? this.endPick() : undefined)), PICK_MS + 200);
    await this.saveAndShow();
  }

  /** Ülke seçimi bitti (herkes seçti ya da süre doldu): seçmeyene rastgele ülke, sonra oyun başlar. */
  private async endPick(): Promise<void> {
    const s = await this.state();
    const pick = s.pick;
    if (!pick || s.phase !== 'lobby') return;
    s.pick = null;
    if (this.pickTimer) clearTimeout(this.pickTimer);
    this.pickTimer = null;
    const list = await this.members();
    const online = new Set(this.peers().map((x) => x.id));
    // Bu arada biri çıktıysa başlamaz (left zaten iptal eder; çift güvence)
    if (list.length !== this.room!.seats || list.some((m) => !online.has(m.id))) return this.saveAndShow();
    for (const m of list) s.nations[m.id] ??= NATION_IDS[Math.floor(Math.random() * NATION_IDS.length)];
    return this.begin(pick.seed, pick.layout);
  }

  /** Ülke seçimi iptal (kuran vazgeçti ya da biri ayrıldı): lobiye dönülür, hazırlar durur. */
  private async cancelPick(): Promise<void> {
    const s = await this.state();
    if (!s.pick) return;
    s.pick = null;
    s.nations = {};
    if (this.pickTimer) clearTimeout(this.pickTimer);
    this.pickTimer = null;
    await this.saveAndShow();
  }

  /** Oyun başlar: taraflar lobideki sırayla, ülkeler seçimden; tohum ve diziliş kuranın cihazından. */
  private async begin(seed: number, layout: unknown): Promise<void> {
    const s = await this.state();
    if (s.phase !== 'lobby') return;
    const room = this.room!;
    const list = await this.members();
    let settings: RoomSettings;
    try { settings = cleanRoomSettings(JSON.parse(room.settings), room.seats); } catch { settings = cleanRoomSettings({}, room.seats); }
    const peers = this.peers();
    const start: RoomStart = {
      seed, layout, settings,
      players: list.map((m) => ({ id: m.id, tag: m.tag ?? '', name: m.name, nation: s.nations[m.id] ?? m.nation ?? NATION_IDS[0], looks: peers.find((x) => x.id === m.id)?.looks ?? {} })),
    };
    s.phase = 'play';
    s.start = start;
    s.turn = 0;
    s.speed = 1;
    this.newEpoch(s, 0);
    await this.env.DB.batch([
      this.env.DB.prepare("UPDATE rooms SET state = 'play', updated = ? WHERE id = ?").bind(Date.now(), room.id),
      ...start.players.map((pl, i) => this.env.DB.prepare('UPDATE room_members SET seat = ?, nation = ? WHERE room = ? AND account = ?').bind(i, pl.nation, room.id, pl.id)),
    ]);
    this.room = { ...room, state: 'play' };
    await this.ctx.storage.put('room', this.room);
    await this.ctx.storage.put('saved', s);
    this.queue = [];
    this.events = [];
    this.hashes.clear();
    // Herkes aynı başlangıcı kurar; yükleyince 'loaded' der, sonra turlar başlar. İzleyiciler (üye değil) oyuna girmez: lobide
    // oyunun başladığını görür, izlemeye geçer (watch; bekleme bitince canlı kayıt)
    const ids = new Set(list.map((m) => m.id));
    this.hold = { turn: 0, wait: new Set(ids), since: Date.now(), snap: null };
    for (const w of this.ctx.getWebSockets()) {
      const q = this.peer(w);
      if (q && ids.has(q.id)) this.setPeer(w, { ...q, loaded: null, want: true });
    }
    this.broadcast({ t: 'begin', start, turn: 0, epoch: s.epoch! }, (q) => ids.has(q.id));
    await this.show();
    this.run();
  }

  /** Yeni dünya sürümü: turlar `turn`'den sonra yeniden sayılır, eski tur kaydı geçersiz. */
  private newEpoch(s: Saved, turn: number): void {
    s.epoch = (s.epoch ?? 0) + 1;
    this.log = [];
    this.logFrom = turn + 1;
  }

  /**
   * Kısa kopmadan dönen bağlantı: dünyası elinde (from. tura kadar), sürüm aynı. Kaçırdığı turlar bellekte duruyorsa ona gider,
   * öbürleri hiçbir şey yüklemez. Oyunu yürüten kimse kalmamışsa (nesne uyudu, tur kaydı gitti) dönen cihazın dünyası en yenisidir:
   * oda kaydı daha yeni değilse oyun onunla sürer. Olmazsa false: herkes anlık kaydı yükler (joinGame).
   */
  private async resume(ws: WebSocket, from: number, epoch: number): Promise<boolean> {
    const s = await this.state();
    if (!s.start || this.hold || !Number.isInteger(from) || from < 0 || epoch !== (s.epoch ?? 0)) return false;
    const p = this.peer(ws);
    const seat = p ? s.start.players.findIndex((x) => x.id === p.id) : -1;
    if (!p || seat < 0) return false;
    const others = this.peers().some((x) => x.id !== p.id && x.loaded !== null);
    if (others || this.logFrom <= from + 1) {
      // Turlar bellekte olmalı
      if (from > s.turn || this.logFrom > from + 1) return false;
    } else {
      const row = await this.env.DB.prepare('SELECT turn FROM room_saves WHERE room = ?').bind(this.room!.id).first<{ turn: number }>();
      if (row && row.turn > from) return false;
      s.turn = from;
      this.log = [];
      this.logFrom = from + 1;
      this.queue = [];
      this.hashes.clear();
      await this.ctx.storage.put('saved', s);
    }
    this.setPeer(ws, { ...p, loaded: from });
    this.send(ws, { t: 'resumed', turn: from, epoch: s.epoch ?? 0 });
    for (const m of this.log) if (m.n > from) this.send(ws, m);
    this.events.push({ k: 'back', seat });
    this.run();
    this.rewatchFrozen();
    return true;
  }

  /**
   * Oyun sürerken gelen bağlantı. Oyunu yükleyen başka kimse yoksa: oda kaydı varsa ondan (turu kaydın turu), yoksa baştan. Oyun
   * akıyorsa: herkes aynı turda authority'nin anlık kaydını yükler.
   */
  private async joinGame(ws: WebSocket): Promise<void> {
    const s = await this.state();
    if (!s.start) {
      // Oyun başlamış ama başlangıç bilgisi yok (depo silinmiş): veritabanındaki oda kaydından
      const row = await this.env.DB.prepare('SELECT turn FROM room_saves WHERE room = ?').bind(this.room!.id).first<{ turn: number }>();
      if (!row) return this.send(ws, { t: 'error', code: 'no_save' });
    }
    const auth = this.authority();
    if (!auth) {
      const row = await this.env.DB.prepare('SELECT turn FROM room_saves WHERE room = ?').bind(this.room!.id).first<{ turn: number }>();
      const p = this.peer(ws)!;
      this.queue = [];
      this.events = [];
      this.hashes.clear();
      if (row && s.start) {
        s.turn = row.turn;
        this.newEpoch(s, row.turn);
        this.hold = { turn: row.turn, wait: new Set([p.id]), since: Date.now(), snap: null };
        this.send(ws, { t: 'load', turn: row.turn, start: s.start, epoch: s.epoch! });
      } else if (s.start) {
        s.turn = 0;
        this.newEpoch(s, 0);
        this.hold = { turn: 0, wait: new Set([p.id]), since: Date.now(), snap: null };
        this.send(ws, { t: 'begin', start: s.start, turn: 0, epoch: s.epoch! });
      }
      await this.ctx.storage.put('saved', s);
      this.run();
      return;
    }
    await this.resync('join');
  }

  /** Herkes aynı turda authority'nin anlık kaydını yükler (yeni gelen, tutmayan özet). */
  private async resync(_why: string): Promise<void> {
    const s = await this.state();
    const auth = this.authority();
    if (!auth || !s.start) return;
    const id = ++this.snapId;
    const turn = this.hold ? this.hold.turn : s.turn;
    this.newEpoch(s, turn);
    await this.ctx.storage.put('saved', s);
    // Yalnız oyundakiler ve katılanlar bekler (lobide bakan beklenmez, oyuna sokulmaz)
    const inGame = (p: Peer) => p.loaded !== null || !!p.want;
    this.hold = { turn, wait: new Set(this.peers().filter(inGame).map((p) => p.id)), since: Date.now(), snap: id };
    this.lastResync = Date.now();
    const aw = this.socketOf(auth.id);
    if (aw) this.send(aw, { t: 'snapNeed', id, turn, epoch: s.epoch! });
    this.broadcast({ t: 'snapWait', id, turn, epoch: s.epoch!, start: s.start }, (p) => p.id !== auth.id && inGame(p));
    // İzleyiciler de aynı kaydı yükler (beklenmez; turlar sürünce yetişirler): dünyaları oynayanlarınkiyle aynı kalır
    for (const w of this.open()) {
      const q = this.peer(w);
      if (!q?.watch || inGame(q)) continue;
      this.setPeer(w, { ...q, watch: { st: 'wait', id, turn, epoch: s.epoch!, live: false, join: q.watch.join, fixAt: q.watch.fixAt } });
      this.send(w, { t: 'watchWait', id, turn, epoch: s.epoch!, start: s.start, live: false });
    }
  }

  /** Authority'nin anlık kaydı parça parça gelir, yükleyecek olanlara (oyundakiler, katılanlar, izleyiciler) aynen gider. */
  private relaySnap(ws: WebSocket, p: Peer, m: Extract<ClientMsg, { t: 'snap' }>): void {
    if (!this.hold || this.hold.snap !== m.id || this.authority()?.id !== p.id) return;
    this.broadcast({ t: 'snap', id: m.id, i: m.i, n: m.n, d: m.d, turn: this.hold.turn },
      (q) => q.id !== p.id && (q.loaded !== null || !!q.want || q.watch?.id === m.id));
    void ws;
  }

  // ------------------------------------------------------------ izleme

  /**
   * İzleyici (lobide oyunu izleyen): oyuncu sayılmaz, kimse beklemez, kimse yeniden yüklemez. Oyun akıyorsa oyunu yönetenden sessiz
   * canlı kayıt istenir (kaydı verirken dünyası yerinde kalır); kaydın turundan sonraki turlar izleyiciye de gider. Oyunda kimse yoksa
   * oda kaydı donuk gösterilir. Bekleme (yükleme, eşitleme) sürüyorsa bitince başlar (endHold).
   */
  private async startWatch(ws: WebSocket): Promise<void> {
    const s = await this.state();
    const p = this.peer(ws);
    if (!p || s.phase !== 'play' || !s.start || p.loaded !== null || p.want || this.hold?.wait.has(p.id)) return;
    const epoch = s.epoch ?? 0;
    const keep = { join: p.watch?.join, fixAt: p.watch?.fixAt };
    if (this.hold) {
      this.setPeer(ws, { ...p, watch: { st: 'pending', id: 0, turn: 0, epoch, live: false, ...keep } });
      return;
    }
    const auth = this.authority();
    const aw = auth && this.socketOf(auth.id);
    if (!aw) {
      const row = await this.env.DB.prepare('SELECT turn FROM room_saves WHERE room = ?').bind(this.room!.id).first<{ turn: number }>();
      // Beklerken oyuna katılmaya geçtiyse (join) izleme yok
      const q = this.peer(ws);
      if (!q || q.loaded !== null || q.want || (this.hold as Hold | null)?.wait.has(q.id) || !s.start) return;
      const turn = row?.turn ?? 0;
      this.setPeer(ws, { ...q, watch: { st: 'frozen', id: 0, turn, epoch: s.epoch ?? 0, live: false } });
      this.send(ws, { t: 'watchSave', turn, epoch: s.epoch ?? 0, start: s.start, save: !!row });
      return;
    }
    const id = ++this.snapId;
    this.setPeer(ws, { ...p, watch: { st: 'wait', id, turn: s.turn, epoch, live: true, ...keep } });
    this.send(ws, { t: 'watchWait', id, turn: s.turn, epoch, start: s.start, live: true });
    this.send(aw, { t: 'liveNeed', id, turn: s.turn });
  }

  /** Canlı kayıt parça parça gelir (yalnız oyunu yönetenden), onu bekleyen izleyicilere aynen gider. */
  private relayLive(p: Peer, m: Extract<ClientMsg, { t: 'live' }>): void {
    if (this.authority()?.id !== p.id || !Number.isInteger(m.turn)) return;
    this.broadcast({ t: 'live', id: m.id, i: m.i, n: m.n, d: m.d, turn: m.turn }, (q) => q.watch?.st === 'wait' && q.watch.live && q.watch.id === m.id);
  }

  /** İzleyici dünyasını kurdu (turn. tur): canlı. Kaydı gelmeden katılmak istediyse şimdi katılır. */
  private async watching(ws: WebSocket, p: Peer, turn: number, epoch: number): Promise<void> {
    const s = await this.state();
    const w = p.watch;
    if (!w || w.st !== 'wait' || epoch !== (s.epoch ?? 0) || !Number.isInteger(turn) || turn < w.turn) return;
    this.setPeer(ws, { ...p, watch: { ...w, st: 'live' } });
    if (w.join) await this.joinWatched(ws);
  }

  /**
   * İzleyici oyuna girer: dünyası oyunla aynı (canlı kayıt ve sonraki bütün turlar), kimse yeniden yüklemez. Dönüş olayı sonraki turla
   * herkese gider: tarafının koruması kalkar. Oyunu yürüten kimse kalmadıysa oyun onun dünyasıyla sürer (resume gibi).
   */
  private async joinWatched(ws: WebSocket): Promise<void> {
    const s = await this.state();
    const p = this.peer(ws);
    const seat = p && s.start ? s.start.players.findIndex((x) => x.id === p.id) : -1;
    if (!p || seat < 0 || p.loaded !== null) return;
    if (!this.authority()) {
      this.queue = [];
      this.hashes.clear();
    }
    this.setPeer(ws, { ...p, loaded: s.turn, want: true, watch: undefined });
    this.send(ws, { t: 'joined', turn: s.turn });
    this.events.push({ k: 'back', seat });
    this.run();
    this.rewatchFrozen();
    await this.presence();
  }

  /** Oyun yeniden akıyor (oyunu yürüten kimse yokken biri dünyasıyla döndü): oda kaydına bakan izleyiciler canlı oyunu izler. */
  private rewatchFrozen(): void {
    for (const w of this.open()) {
      const q = this.peer(w);
      if (q?.watch?.st === 'frozen' && q.loaded === null) void this.startWatch(w);
    }
  }

  /** Bağlantı oyunu yükledi (başlangıç, oda kaydı ya da anlık kayıt): bekleyen kalmayınca turlar sürer. */
  private async loaded(ws: WebSocket, p: Peer, turn: number): Promise<void> {
    const s = await this.state();
    if (s.phase !== 'play') return;
    if (this.hold && turn !== this.hold.turn) return;
    this.setPeer(ws, { ...p, loaded: turn });
    if (this.hold) {
      this.hold.wait.delete(p.id);
      if (!this.hold.wait.size) this.endHold();
    }
    await this.presence();
  }

  /**
   * Bekleme bitti: bütün taraflar için kimin odada olduğu açıkça işlenir (yüklenen kayıt ya da anlık kayıt eski bir hâli taşıyabilir).
   * Olaylar sonraki turun başında herkeste aynı adımda işlenir: odada olmayan oyuncunun tarafı korumaya girer (oda ayarı).
   */
  private endHold(): void {
    this.hold = null;
    const here = new Set(this.peers().filter((p) => p.loaded !== null).map((p) => p.id));
    this.s?.start?.players.forEach((pl, seat) => this.events.push(here.has(pl.id) ? { k: 'back', seat } : { k: 'away', seat }));
    // Bekleyen ve eski dünyayı (önceki sürüm, donuk oda kaydı) izleyenler yeni oyunu izler
    const epoch = this.s?.epoch ?? 0;
    for (const w of this.open()) {
      const q = this.peer(w);
      if (q?.watch && q.loaded === null && (q.watch.st === 'pending' || q.watch.epoch !== epoch)) void this.startWatch(w);
    }
  }

  private async checkHash(ws: WebSocket, p: Peer, turn: number, h: string): Promise<void> {
    if (!Number.isInteger(turn) || turn % HASH_EVERY) return;
    const auth = this.authority();
    if (!auth) return;
    if (p.id === auth.id) {
      this.hashes.set(turn, h);
      if (this.hashes.size > 30) this.hashes.delete(Math.min(...this.hashes.keys()));
      return;
    }
    const want = this.hashes.get(turn);
    if (want === undefined || want === h) return;
    // İzleyicinin özeti tutmadı: yalnız ona yeni canlı kayıt (oynayanlar etkilenmez)
    if (p.watch) {
      if (p.watch.st !== 'live' || Date.now() - (p.watch.fixAt ?? 0) < RESYNC_GAP_MS) return;
      console.log('izleyicinin özeti tutmadı', this.room?.id, turn);
      this.setPeer(ws, { ...p, watch: { ...p.watch, fixAt: Date.now() } });
      return this.startWatch(ws);
    }
    if (Date.now() - this.lastResync < RESYNC_GAP_MS || this.hold) return;
    console.log('oda özet tutmadı', this.room?.id, turn);
    await this.resync('hash');
  }

  /** Bağlantı kapandı: oyun sürüyorsa tarafı bota geçer (oda ayarı); kimse kalmazsa saat durur. */
  private async left(ws: WebSocket): Promise<void> {
    const p = this.peer(ws);
    // Kapanan bağlantı açıklar listesinde yok (authority() onu görmez): oyundaydı ve ondan önce gelmiş oyuncu yoksa yöneten oydu
    const wasAuth = !!p && p.loaded !== null && !this.peers().some((x) => x.id !== p.id && x.loaded !== null && x.at < p.at);
    this.drop(ws, 1000, 'bye');
    const s = await this.state();
    const rest = this.open().filter((w) => w !== ws && this.peer(w));
    // Aynı hesap yeniden bağlandı (eski bağlantı kapandı): yeni bağlantının işi sürer
    if (p && rest.some((w) => this.peer(w)?.id === p.id)) return;
    if (p) await this.here(p.id, false);
    // Ülke seçimi sürerken bir oyuncu ayrıldı: oyun başlayamaz, lobiye dönülür (izleyici değil)
    if (p && s.phase === 'lobby' && s.pick && (await this.isMember(p.id))) {
      s.pick = null;
      s.nations = {};
      if (this.pickTimer) clearTimeout(this.pickTimer);
      this.pickTimer = null;
      await this.ctx.storage.put('saved', s);
    }
    if (p && s.phase === 'play') {
      const seat = s.start?.players.findIndex((x) => x.id === p.id) ?? -1;
      if (seat >= 0 && p.loaded !== null) this.events.push({ k: 'away', seat });
      if (this.hold) {
        this.hold.wait.delete(p.id);
        if (this.hold.snap !== null && wasAuth) {
          // Anlık kaydı verecek authority gitti: bekleyenler yeniden bağlanır (yeni authority ya da oda kaydıyla sürer)
          for (const id of this.hold.wait) {
            const w = this.socketOf(id);
            if (w) this.drop(w, 4005, 'retry');
          }
          this.hold = null;
        } else if (!this.hold.wait.size) this.endHold();
      }
      // Kaydını verecek yönetici gitti: kaydını bekleyen izleyiciler yeniden başlar (yeni yönetici ya da oda kaydı)
      if (wasAuth) {
        for (const w of rest) {
          const q = this.peer(w);
          if (q?.watch?.st === 'wait') void this.startWatch(w);
        }
      }
    }
    if (!rest.length) {
      this.stop();
      await this.ctx.storage.put('saved', s);
    }
    await this.presence();
  }

  /** Tur saati (oyun akarken; uyumayı engeller). */
  private run(): void {
    if (this.timer) return;
    this.timer = setInterval(() => void this.tick(), TURN_MS);
  }

  private stop(): void {
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
    this.hold = null;
  }

  private async tick(): Promise<void> {
    const s = this.s;
    if (!s || s.phase !== 'play') return this.stop();
    if (this.hold) {
      if (Date.now() - this.hold.since > HOLD_MS) {
        // Yükleyemeyen bağlantılar çıkar, oyun sürer (tarafları endHold'da odada yok sayılır)
        const late = [...this.hold.wait];
        this.hold.wait.clear();
        for (const id of late) {
          const w = this.socketOf(id);
          if (w) {
            this.setPeer(w, { ...this.peer(w)!, loaded: null });
            this.drop(w, 4001, 'timeout');
          }
        }
        this.endHold();
      }
      return;
    }
    if (!this.peers().some((p) => p.loaded !== null)) return;
    const n = ++s.turn;
    // at: sunucunun saati; istemciler koruma süresini bununla ölçer (her cihazda aynı turda dolar)
    const msg: Extract<ServerMsg, { t: 'turn' }> = { t: 'turn', n, s: s.speed * STEPS_PER_TURN, at: Date.now() };
    if (this.queue.length) msg.c = this.queue.splice(0);
    if (this.events.length) msg.e = this.events.splice(0);
    // Oyundakiler ve izleyiciler (kaydını bekleyen de: kaydın turundan sonrakileri sırada tutar)
    this.broadcast(msg, (p) => p.loaded !== null || p.watch?.st === 'wait' || p.watch?.st === 'live');
    if (this.logFrom === Number.POSITIVE_INFINITY) this.logFrom = n;
    this.log.push(msg);
    if (this.log.length > LOG_TURNS) {
      this.log.shift();
      this.logFrom++;
    }
    if (n % SAVE_EVERY === 0 || n === 50) {
      const auth = this.authority();
      const w = auth && this.socketOf(auth.id);
      if (w) this.send(w, { t: 'saveNow', turn: n });
      await this.ctx.storage.put('saved', s);
    }
  }
}
