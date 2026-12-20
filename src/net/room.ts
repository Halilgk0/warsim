// Oda bağlantısı (2026-12-20, çok oyunculu): oda sunucusuna (worker/room.ts) WebSocket. Bilet oturumlu istekle alınır (tarayıcı
// WebSocket'e başlık koyamaz), bağlantı koparsa kendiliğinden yeniden kurulur (atıldıysa, oda silindiyse ya da bilerek kapatıldıysa
// kurulmaz). Biçim roomProto.ts. Anlık kayıt (snap) parça parça gider ve gelir: gelen parçalar burada birleşir.
// Oyun sürerken kopan bağlantı yeniden kurulurken son turunu ve dünyanın sürümünü (epoch) yollar: sunucu kaçırılan turları
// yeniden yollar (resumed), dünya yeniden yüklenmez.

import { ApiError, apiSocketUrl } from './api';
import { roomTicket } from './friends';
import { SNAP_CHUNK, type ClientMsg, type LobbyState, type RoomStart, type ServerMsg, type TurnEvent } from './roomProto';

/** Yeniden bağlanma bekleyişleri (ms): ilk kopuşta hemen, sonra giderek uzar. */
const RETRY_MS = [300, 1000, 2000, 4000, 8000];
/** Bağlantı canlı mı: ping aralığı. */
const PING_MS = 15000;

export interface TurnMsg {
  n: number;
  s: number;
  c?: [number, unknown][];
  e?: TurnEvent[];
}

export interface RoomHandlers {
  lobby?(l: LobbyState): void;
  begin?(start: RoomStart, turn: number): void;
  /** Boş odaya ilk giren: oda kaydını yükle (turn turundaki kayıt). */
  load?(turn: number, start: RoomStart): void;
  /** Kopmadan döndü: dünya yerinde, ardından kaçırılan turlar gelir. */
  resumed?(turn: number): void;
  turn?(t: TurnMsg): void;
  /** Bu cihaz oyunu yönetiyor: anlık kaydını yolla (sendSnap). */
  snapNeed?(id: number, turn: number): void;
  /** Başkası anlık kayıt yolluyor: turlar durur, kayıt gelince yüklenir. */
  snapWait?(id: number, turn: number, start: RoomStart): void;
  /** Anlık kayıt tamamlandı (parçalar birleşti). */
  snap?(id: number, turn: number, data: string): void;
  saveNow?(turn: number): void;
  renamed?(name: string): void;
  deleted?(): void;
  kicked?(): void;
  error?(code: string): void;
  /** Bağlantı durumu: bağlı, yeniden bağlanıyor, bitti (yeniden kurulmayacak; neden: atıldı, silindi, kapatıldı, hata). */
  status?(s: 'open' | 'retry' | 'closed', why?: string): void;
}

export class RoomClient {
  /** Bu cihazdaki hesabın kimliği (welcome). */
  you = 0;
  lobby: LobbyState | null = null;
  /** Gidiş-dönüş süresi (ms) ve sunucu saatiyle fark. */
  rtt = 0;
  /** Dünyanın sürümü ve gelen son tur (sunucudan). */
  epoch = 0;
  lastTurn = 0;
  /**
   * Bu cihazın dünyası lastTurn. tura kadar sunucuyla aynı (oyun bunu yükleyince açar): kopunca kaldığı yerden sürmek ister.
   * Yeni başlangıç, oda kaydı ya da anlık kayıt beklenirken kapalı.
   */
  synced = false;
  /**
   * Oyun sürerken yeniden bağlanınca oyuna kendiliğinden katıl (oyun oturumu açar). Kapalıyken oyunu süren odaya bağlanan yalnız lobiyi
   * görür, oyuna "Oyuna katıl"la girer (join).
   */
  autoJoin = false;
  private ws: WebSocket | null = null;
  private tries = 0;
  private stopped = false;
  private retryTimer = 0;
  private pingTimer = 0;
  private parts = new Map<number, { n: number; got: string[]; have: number }>();

  /** Asıl işleyiciler (lobi ya da oyun oturumu) ve ek dinleyiciler (listen); h ikisini sırayla çağırır. */
  private primary: RoomHandlers;
  private extra: RoomHandlers[] = [];
  private h: RoomHandlers;

  constructor(readonly room: string, h: RoomHandlers) {
    this.primary = h;
    this.h = h;
  }

  /** Lobiden oyuna geçince işleyiciler değişir (bağlantı aynı kalır). Ek dinleyiciler (listen) kalır. */
  setHandlers(h: RoomHandlers): void {
    this.primary = h;
    this.h = this.merged();
  }

  /**
   * Ek dinleyici: asıl işleyiciden sonra her ileti ona da gelir (lobi, oyun izlenirken de oyuncu listesini görür). Dönen işlev
   * dinleyiciyi kaldırır.
   */
  listen(h: RoomHandlers): () => void {
    this.extra.push(h);
    this.h = this.merged();
    return () => {
      this.extra = this.extra.filter((x) => x !== h);
      this.h = this.merged();
    };
  }

  private merged(): RoomHandlers {
    const all = [this.primary, ...this.extra];
    if (all.length === 1) return this.primary;
    const out: Record<string, (...a: unknown[]) => void> = {};
    for (const x of all) {
      for (const k of Object.keys(x)) {
        out[k] ??= (...a: unknown[]) => {
          for (const y of all) (y as Record<string, ((...b: unknown[]) => void) | undefined>)[k]?.(...a);
        };
      }
    }
    return out as RoomHandlers;
  }

  get open(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  async connect(): Promise<void> {
    this.stopped = false;
    window.clearTimeout(this.retryTimer);
    let ticket: string;
    try {
      ticket = await roomTicket(this.room);
    } catch (e) {
      // Üyelik yok ya da oda silindi: yeniden denemenin anlamı yok
      if (e instanceof ApiError && (e.code === 'not_member' || e.code === 'no_room')) return this.finish(e.code);
      return this.retry();
    }
    if (this.stopped) return;
    const from = this.synced ? `&from=${this.lastTurn}&epoch=${this.epoch}` : this.autoJoin ? '&join=1' : '';
    const ws = new WebSocket(apiSocketUrl(`/rooms/${this.room}/ws?t=${encodeURIComponent(ticket)}${from}`));
    this.ws = ws;
    ws.onopen = () => {
      if (this.ws !== ws) return;
      this.tries = 0;
      this.h.status?.('open');
      window.clearInterval(this.pingTimer);
      this.pingTimer = window.setInterval(() => this.send({ t: 'ping', at: Date.now() }), PING_MS);
    };
    ws.onmessage = (e) => {
      if (this.ws !== ws || typeof e.data !== 'string') return;
      let m: ServerMsg;
      try {
        m = JSON.parse(e.data) as ServerMsg;
      } catch {
        return;
      }
      this.handle(m);
    };
    ws.onclose = (e) => {
      if (this.ws !== ws) return;
      this.ws = null;
      window.clearInterval(this.pingTimer);
      // 4000 başka sekmede açıldı, 4002 atıldı, 4003 odadan çıktı, 4004 oda silindi: yeniden bağlanılmaz
      if (this.stopped || e.code === 4000 || e.code === 4002 || e.code === 4003 || e.code === 4004) {
        return this.finish(e.code === 4000 ? 'replaced' : e.code === 4002 ? 'kicked' : e.code === 4004 ? 'deleted' : 'closed');
      }
      this.retry();
    };
  }

  private retry(): void {
    if (this.stopped) return;
    this.h.status?.('retry');
    const ms = RETRY_MS[Math.min(this.tries, RETRY_MS.length - 1)];
    this.tries++;
    window.clearTimeout(this.retryTimer);
    this.retryTimer = window.setTimeout(() => void this.connect(), ms);
  }

  private finish(why: string): void {
    this.stopped = true;
    window.clearTimeout(this.retryTimer);
    window.clearInterval(this.pingTimer);
    this.h.status?.('closed', why);
  }

  /** Bilerek kapat (odadan çık, oyundan ayrıl). */
  close(): void {
    this.stopped = true;
    window.clearTimeout(this.retryTimer);
    window.clearInterval(this.pingTimer);
    const ws = this.ws;
    this.ws = null;
    try {
      ws?.close(1000, 'bye');
    } catch {
      /* zaten kapalı */
    }
  }

  /** Bağlantıyı bırakıp yeniden kur: aradan tur kaçtıysa (synced kapalı) sunucu baştan katar (oda kaydı ya da eşitleme). */
  reconnect(): void {
    const ws = this.ws;
    this.ws = null;
    window.clearInterval(this.pingTimer);
    try {
      ws?.close(1000, 'again');
    } catch {
      /* zaten kapalı */
    }
    void this.connect();
  }

  send(m: ClientMsg): boolean {
    if (!this.open) return false;
    this.ws!.send(JSON.stringify(m));
    return true;
  }

  /** Anlık kaydı parça parça yolla (oyunu yöneten cihaz, snapNeed). */
  sendSnap(id: number, data: string): void {
    const n = Math.max(1, Math.ceil(data.length / SNAP_CHUNK));
    for (let i = 0; i < n; i++) this.send({ t: 'snap', id, i, n, d: data.slice(i * SNAP_CHUNK, (i + 1) * SNAP_CHUNK) });
  }

  /** Yeni dünya sürümü: oyun yükleyene dek kaldığı yerden sürülemez. */
  private newWorld(epoch: number, turn: number): void {
    this.epoch = epoch;
    this.lastTurn = turn;
    this.synced = false;
  }

  private handle(m: ServerMsg): void {
    switch (m.t) {
      case 'welcome':
        this.you = m.you;
        this.lobby = m.lobby;
        this.h.lobby?.(m.lobby);
        return;
      case 'lobby':
        this.lobby = m.lobby;
        this.h.lobby?.(m.lobby);
        return;
      case 'begin':
        this.parts.clear();
        this.newWorld(m.epoch, m.turn);
        this.h.begin?.(m.start, m.turn);
        return;
      case 'load':
        this.newWorld(m.epoch, m.turn);
        this.h.load?.(m.turn, m.start);
        return;
      case 'resumed':
        this.epoch = m.epoch;
        this.h.resumed?.(m.turn);
        return;
      case 'turn':
        this.lastTurn = m.n;
        this.h.turn?.(m);
        return;
      case 'snapNeed':
        // Oyunu yöneten bu cihaz: dünyası yerinde, kaydını yollar ve kendi de yeniden yükler
        this.newWorld(m.epoch, m.turn);
        this.h.snapNeed?.(m.id, m.turn);
        return;
      case 'snapWait':
        this.parts.clear();
        this.newWorld(m.epoch, m.turn);
        this.h.snapWait?.(m.id, m.turn, m.start);
        return;
      case 'snap': {
        let p = this.parts.get(m.id);
        if (!p) {
          p = { n: m.n, got: new Array<string>(m.n), have: 0 };
          this.parts.set(m.id, p);
        }
        if (p.got[m.i] === undefined) {
          p.got[m.i] = m.d;
          p.have++;
        }
        if (p.have === p.n) {
          this.parts.delete(m.id);
          this.h.snap?.(m.id, m.turn, p.got.join(''));
        }
        return;
      }
      case 'saveNow':
        this.h.saveNow?.(m.turn);
        return;
      case 'renamed':
        if (this.lobby) this.lobby = { ...this.lobby, name: m.name };
        this.h.renamed?.(m.name);
        return;
      case 'deleted':
        this.h.deleted?.();
        return;
      case 'kicked':
        this.h.kicked?.();
        return;
      case 'pong':
        this.rtt = Date.now() - m.at;
        return;
      case 'error':
        this.h.error?.(m.code);
    }
  }
}
