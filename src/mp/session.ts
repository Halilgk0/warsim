// Çok oyunculu oyun oturumu (2026-12-20): lobi oyunu başlatınca odanın bağlantısı buraya geçer. Kilit adım: dünyayı her cihaz
// kendisi yürütür, sunucunun turları (roomProto.ts) saat olur. Turun emirleri ve oyuncu olayları turun başında, sonra `s` adım
// (60 Hz). Cihaz sunucunun önüne geçmez (tur gelmeden adım yok); geride kalırsa (ağ, yavaş cihaz) biraz hızlı yürüyüp yetişir.
// - Başlangıç (begin): herkes aynı tohum, taraflar ve başlangıç yerleriyle aynı dünyayı kurar.
// - Oda kaydı (load): boş odaya ilk giren kaydı indirip açar. Oyunu yöneten (authority) sunucu isteyince kaydı yükler (saveNow).
// - Eşitleme (snapNeed / snapWait): özet tutmazsa ya da biri oyunun ortasında gelirse herkes yönetenin anlık kaydını aynı turda
//   yükler. Kayıt havadaki kolları saklamaz: yöneten de kendi kaydını yükler, herkes aynı dünyada kalır.
// - Kısa kopma: dünya yerindeyken bağlantı yeniden kurulur, kaçırılan turlar sunucudan gelir (net/room.ts resumed).
// - Ayrılan oyuncunun tarafı (away): kimse yönetmez (bot yok). Oda ayarı açıksa korumaya girer (sim Team.shield: yapıları hasar
//   almaz, uçaksavarı susar, botlar hedef almaz, havadaki kolları üsse döner); dönünce (back) kalkar.
// - İzleme (lobide arka plan, watch): oyuncu sayılmayan izleyici oyunu yönetenin canlı kaydını (mp/liveSnap.ts: kayıpsız, yönetenin
//   dünyası yerinde kalır, kimse beklemez) ve ardından turları alır; oynayanlarla bit bit aynı dünyayı yürütür, emir ve kayıt yok.
//   Oyunda kimse yoksa oda kaydı donuk gösterilir. "Oyuna katıl" izlenen dünyayla olur (yeniden yükleme yok; sunucu joined der).
// Bu dosya oyunun arayüzünü bilmez: oyunla SessionHost üzerinden konuşur (game.ts).

import { L } from '../i18n';
import { gunzip, gzip } from '../net/api';
import { getRoomSave, putRoomSave } from '../net/friends';
import type { RoomClient, TurnMsg } from '../net/room';
import { HASH_EVERY, STEPS_PER_TURN, type LobbyState, type RoomAsk, type RoomStart, type TurnEvent } from '../net/roomProto';
import { ROOM_SHIELD_MS, type RoomInfo } from '../net/social';
import { setupCampaign } from '../sim/campaign';
import { MAP_BASE, type SiteDef } from '../sim/mapData';
import type { NationId } from '../sim/nations';
import { deserializeWorld, serializeWorld, type SaveData } from '../sim/save';
import { terrainMap } from '../sim/terrain';
import type { World } from '../sim/world';
import { liveSnapshot, reviveLive, type LiveSnap } from './liveSnap';
import { inSim, seededWorld, worldHash } from './simHooks';

/** Simülasyon adımı (game.ts STEP ile aynı). */
const STEP = 1 / 60;
/** Kayıtta ve anlık kayıtta harekâtın türü (game.ts scenarioId). */
export const ROOM_SCENARIO = 'oda';
/** Bu kadar tur gelmezse oyuncuya "bekleniyor" denir (ms). */
const STALL_MS = 1500;

/** Canlı kayıt paketi: dünya ve oyundan ayrılmış insan taraflar (ayrılış ve dönüş olaylarının işlenişi buna bağlı). */
interface LivePack {
  w: LiveSnap;
  away: number[];
}

export interface SessionHost {
  /**
   * Dünyayı oyuna koy. first: ilk giriş (kamera ana üsse); değilse eşitleme (kamera yerinde kalır). same: dünya zaten gösteriliyor
   * (izlenen dünyayla katılma: görünümler yeniden kurulmaz, hazırlık ekranı yok).
   */
  enter(w: World, first: boolean, same?: boolean): void;
  /** Haritası yüklü değilse yükle (yükleme ekranıyla; quiet: ekransız, lobide izlerken), sonra fn. */
  withMap(map: string, size: number, fn: () => void, quiet?: boolean): void;
  /** İzlenen dünyayı lobinin arka planına koy. first: bu izlemenin ilk dünyası (kamera bu cihazın ana üssüne). */
  watch(w: World, first: boolean): void;
  /** İzleyen oturum oyuncu oldu: oyun bu oturumla sürer (reload: dünya yeniden kurulacak, yükleme ekranı). */
  adopt(reload: boolean): void;
  /** Turun emri (game.ts runIssued): dünyada çalışır, sonucu emri veren cihazın arayüzüne gider. */
  run(team: number, cmd: unknown): void;
  /** Oturum bitti: ana menüye (bildirim boş değilse gösterilir). */
  end(text: string): void;
  toast(text: string, bad?: boolean): void;
  /** Odanın hızı değişti (üst çubuk). */
  speed(s: number): void;
  /** Bağlantı çubuğu: kopma, bekleme ("" gizler). */
  status(text: string): void;
  /** Öbür insan tarafların takılı görünümleri (taraf → uçak → görünüm). */
  looks(map: ReadonlyMap<number, Readonly<Record<string, string>>>): void;
  /** Kurucuya oyunun içinde gelen izin istekleri (ui/roomAsks.ts; boş: gizle). Yanıt answer ile. */
  asks(list: RoomAsk[]): void;
}

type Phase = 'build' | 'play' | 'wait' | 'over';

/** Odanın başlangıcından dünya: herkes aynı tohumla aynı tarafları ve yerleri kurar. */
export function roomWorld(start: RoomStart, seat: number, roomId: string): World {
  const set = start.settings;
  const humans = start.players.map((p) => ({ name: p.name, nation: p.nation as NationId }));
  const sides = humans.length + set.bots;
  const lay = start.layout as { key?: unknown; sites?: unknown } | null;
  // Kuranın attığı yerler bu haritanın mı (yoksa haritanın sabit yerleri: her cihazda aynı)
  const sites = lay && lay.key === terrainMap.key && Array.isArray(lay.sites) && lay.sites.length === sides ? (lay.sites as SiteDef[]) : undefined;
  const w = seededWorld(start.seed >>> 0);
  setupCampaign(w, { enemies: sides - 1, playerName: start.players[seat]?.name ?? '', sites, humans });
  w.campaignId = `oda:${roomId}`;
  w.playerTeam = seat;
  return w;
}

export class RoomSession {
  start: RoomStart;
  world: World | null = null;
  /** Bu cihaz oyunu yönetiyor mu (oda kaydını o yükler, eşitlemede kaydı o verir). */
  authority = false;
  /** Odanın hızı (0 durdu). */
  speedNow = 1;
  /** Şu an oyunda olanlar (hesap kimlikleri; lobi iletisinden). */
  playingNow = new Set<number>();
  private phase: Phase = 'build';
  private queue: TurnMsg[] = [];
  /** Sıraya giren son tur. */
  private queued = 0;
  /** İşlenen tur ve kalan adımı; biten son tur. */
  private cur = 0;
  private left = 0;
  private done = 0;
  private due = 0;
  /** Son turun hızı (adım ÷ 6). */
  private rate = 1;
  private saveAt = 0;
  private snapAt: { id: number; turn: number } | null = null;
  /** Oyundan ayrılmış insan taraflar (olaylarla değişir). */
  private away = new Set<number>();
  private lastTurnAt = performance.now();
  /** Son turun sunucu saati (ms; koruma süresi ve kalan süre). */
  private lastAt = 0;
  private stalled = false;
  private conn: 'open' | 'retry' = 'open';
  private saving = false;
  /** Dünya kurma sırası: eski bir yüklemenin geç gelen sonucu yenisinin yerine geçmesin. */
  private gen = 0;
  /** Oyunun içinde bir dünya gösterildi (oyuncu olarak; izlerken değil). */
  private entered = false;
  /** Lobide izliyor: oyuncu değil (emir yok, kayıt yok, yükledim demez), dünyası oyunla aynı yürür. */
  watching = false;
  /** İzlenen dünya oda kaydı ya da başlangıç (oyunda kimse yok): tur gelmez. */
  frozen = false;
  /** İzleyicinin beklediği kayıt (canlı kayıt ya da eşitleme kaydı). */
  private expect: { id: number; live: boolean } | null = null;
  /** İzlerken "Oyuna katıl" dendi: sunucu katınca (joined) oyuna geçer. */
  private joinWanted = false;
  /** Oyunu yöneten: izleyiciler için alınacak canlı kayıtlar (kimlik, en erken tur). */
  private liveAt: { id: number; turn: number }[] = [];
  /** Sayaçlar (denemeler ve tanı): işlenen tur, dünya yüklemesi, eşitleme, yollanan canlı kayıt; son özetler (tur, özet). */
  readonly stats = { turns: 0, loads: 0, syncs: 0, lives: 0 };
  readonly hashLog: [number, string][] = [];

  /** watch: lobide izle (start izleme iletisiyle gelir); değilse oyuna gir (begin). */
  constructor(readonly client: RoomClient, readonly room: RoomInfo, start: RoomStart | null, private readonly host: SessionHost, watch = false) {
    // İzlerken odanın başlangıcı izleme iletisiyle gelir: o zamana dek taraf yok
    this.start = start ?? { seed: 0, layout: null, settings: room.settings, players: [] };
    this.watching = watch;
    // Bağlantı koparsa oyuna kendiliğinden yeniden katılır (lobide katılmak düğmeyle; izleyici yeniden izler)
    client.autoJoin = !watch;
    client.setHandlers({
      lobby: (l) => this.lobby(l),
      begin: (s, turn) => {
        this.play(true);
        this.start = s;
        this.fresh(turn);
      },
      load: (turn, s) => {
        this.play(true);
        this.start = s;
        void this.loadSave(turn);
      },
      resumed: () => {
        this.lastTurnAt = performance.now();
      },
      turn: (t) => this.onTurn(t),
      snapNeed: (id, turn) => this.snapNeed(id, turn),
      snapWait: (_id, turn, s) => {
        this.play(true);
        this.start = s;
        this.wait(turn);
      },
      // İzleyici de eşitleme kaydını yükler (beklediği kayıtsa): dünyası oynayanlarınkiyle aynı kalır
      snap: (id, turn, data) => {
        if (this.watching && (this.expect?.id !== id || this.expect.live)) return;
        void this.snapGot(turn, data);
      },
      saveNow: (turn) => {
        this.saveAt = Math.max(this.saveAt, turn);
        if (this.phase === 'play' && this.left === 0) this.pending();
      },
      renamed: (name) => {
        this.room.name = name;
      },
      error: (code) => {
        if (code === 'no_save') this.finish(L('Odanın kaydı bulunamadı.', 'The room\'s save could not be found.'));
      },
      status: (s, why) => this.onStatus(s, why),
      liveNeed: (id, turn) => this.liveNeed(id, turn),
      watchWait: (id, turn, s, live) => this.watchWait(id, turn, s, live),
      live: (id, turn, data) => void this.liveGot(id, turn, data),
      watchSave: (turn, s, save) => this.watchSave(turn, s, save),
      joined: () => this.joined(),
    });
    if (client.lobby) this.lobby(client.lobby);
    if (watch) client.send({ t: 'watch' });
  }

  /** Bu cihazın tarafı (yoksa -1: oyun odaya girmeden başladı). */
  get seat(): number {
    return this.start.players.findIndex((p) => p.id === this.client.you);
  }

  /** Oturum açıldı: lobiden gelen ilk ileti (başlangıç, oda kaydı ya da anlık kayıt beklenir). */
  begin(how: { k: 'begin' | 'load'; turn: number } | { k: 'snap'; turn: number }): void {
    if (this.seat < 0) {
      this.finish(L('Bu odada tarafın yok.', 'You have no side in this room.'));
      return;
    }
    if (how.k === 'begin') this.fresh(how.turn);
    else if (how.k === 'load') void this.loadSave(how.turn);
    else this.wait(how.turn);
  }

  get playing(): boolean {
    return this.phase === 'play';
  }

  /** Sıradaki adımın geçen payı (çizimde ara konum). */
  get frac(): number {
    return Math.min(Math.max(this.due, 0), 1);
  }

  /** Bu cihaz hızı değiştirebilir mi (kuran; kuran odada yoksa oyunu yöneten). */
  get leads(): boolean {
    const l = this.client.lobby;
    if (!l) return false;
    const host = l.players.find((p) => p.host);
    return host?.playing ? host.id === this.client.you : l.authority === this.client.you;
  }

  /** Emri yolla (game.ts sendCommand): turla geri gelir, o zaman her cihazda çalışır. */
  send(cmd: unknown): boolean {
    return this.client.send({ t: 'cmd', c: cmd });
  }

  setSpeed(s: number): void {
    this.client.send({ t: 'speed', s });
  }

  /**
   * Bu karede atılacak adımlar (game.ts tick, yerel saat yerine). Turlar gerçek zamana yayılır; birkaç tur birikince (ağ dalgalanması,
   * yavaş kare) biraz hızlanır. Döndürür: atılan adım.
   */
  advance(real: number): number {
    const w = this.world;
    if (this.phase !== 'play' || !w) return 0;
    // Adımsız turlar (duraklatılmış oyun) ve sıradaki turun emirleri hemen işlenir (adım sayısı aynı kalır)
    if (!this.next()) {
      this.checkStall();
      return 0;
    }
    let avail = this.left;
    for (const t of this.queue) avail += t.s;
    const normal = this.rate * STEPS_PER_TURN * 2;
    this.due += real * 60 * this.rate;
    if (avail > normal + STEPS_PER_TURN) this.due += (avail - normal) * Math.min(1, real * 2);
    if (this.due > avail) this.due = avail;
    const until = performance.now() + (avail > normal * 4 ? 30 : 14);
    let n = 0;
    while (this.due >= 1 && this.next()) {
      w.step(STEP);
      this.left--;
      this.due--;
      n++;
      if (this.left === 0) this.afterTurn();
      if (this.phase !== 'play' || this.world !== w) break;
      if (performance.now() > until) {
        this.due = Math.min(this.due, 1);
        break;
      }
    }
    this.checkStall();
    return n;
  }

  /** Odadan çık: oyunu yöneten çıkarken son hâli kaydeder. İzlerken yalnız izleme biter (bağlantı lobinin, lobi kapatır). */
  async leave(): Promise<void> {
    if (this.phase === 'over') return;
    const save = this.authority && !!this.world && this.phase === 'play';
    // Bundan sonra gelen hiçbir ileti oyuna dokunmaz (kayıt yüklenirken de); yarım kalan işler (kayıt indirme, açma) de durur
    this.phase = 'over';
    ++this.gen;
    if (this.watching) return;
    this.host.asks([]);
    if (save) await Promise.race([this.upload(this.done), new Promise((r) => setTimeout(r, 4000))]).catch(() => undefined);
    this.client.close();
  }

  /**
   * İzlerken "Oyuna katıl" (game.ts joinWatched): izlenen dünyayla katılınır (sunucu katınca joined; kayıt daha gelmediyse gelince).
   * false: bu yoldan olmaz (oda kaydına bakıyor, tarafı yok, bağlantı yok): lobi eski yolu kullanır (join, dünya yeniden yüklenir).
   */
  wantJoin(): boolean {
    if (!this.watching || this.frozen || this.seat < 0 || this.phase === 'over') return false;
    if (!this.client.send({ t: 'join' })) return false;
    this.joinWanted = true;
    return true;
  }

  // ------------------------------------------------------------------ dünya

  private fresh(turn: number): void {
    this.phase = 'build';
    this.reset(turn);
    const g = ++this.gen;
    const set = this.start.settings;
    this.host.withMap(set.map, set.size, () => {
      if (this.phase !== 'build' || g !== this.gen) return;
      this.attach(roomWorld(this.start, this.seat, this.room.id), turn);
    }, this.watching);
  }

  private async loadSave(turn: number): Promise<void> {
    this.phase = 'build';
    this.reset(turn);
    const g = ++this.gen;
    try {
      const r = await getRoomSave(this.room.id);
      const d = JSON.parse(await gunzip(r.data)) as SaveData;
      if (g !== this.gen) return;
      this.host.withMap(d.mapId, d.mapSize ?? MAP_BASE, () => {
        if (this.phase !== 'build' || g !== this.gen) return;
        this.attach(deserializeWorld(d), turn);
      }, this.watching);
    } catch {
      if (g === this.gen) this.finish(L('Odanın kaydı açılamadı.', 'The room\'s save could not be opened.'));
    }
  }

  /** Başkasının anlık kaydı bekleniyor: turlar durur. */
  private wait(turn: number): void {
    this.stats.syncs++;
    this.phase = 'wait';
    this.reset(turn);
    ++this.gen;
    this.host.status(L('Oyun eşitleniyor…', 'Syncing the game…'));
  }

  private async snapGot(turn: number, data: string): Promise<void> {
    if (this.phase !== 'wait') return;
    const g = this.gen;
    try {
      const d = JSON.parse(await gunzip(data)) as SaveData;
      if (g !== this.gen) return;
      this.host.withMap(d.mapId, d.mapSize ?? MAP_BASE, () => {
        if (this.phase !== 'wait' || g !== this.gen) return;
        this.attach(deserializeWorld(d), turn);
      }, this.watching);
    } catch {
      // İzleyicinin kaydı açılamadı: oyun etkilenmez, izleme yeniden kurulur
      if (g === this.gen && this.watching) this.rewatch();
      else if (g === this.gen) this.finish(L('Oyun eşitlenemedi.', 'The game could not be synced.'));
    }
  }

  /** Oyunu yöneten: istenen tura gelince anlık kaydını yollar, sonra kendisi de onu yükler. */
  private snapNeed(id: number, turn: number): void {
    this.stats.syncs++;
    this.snapAt = { id, turn };
    if (this.phase === 'play' && this.left === 0) this.pending();
  }

  private async takeSnap(id: number, turn: number): Promise<void> {
    const w = this.world;
    if (!w) return;
    this.phase = 'wait';
    const g = ++this.gen;
    this.host.status(L('Oyun eşitleniyor…', 'Syncing the game…'));
    const json = JSON.stringify(serializeWorld(w, ROOM_SCENARIO));
    const data = await gzip(json);
    if (g !== this.gen) return;
    this.client.sendSnap(id, data);
    const d = JSON.parse(json) as SaveData;
    this.host.withMap(d.mapId, d.mapSize ?? MAP_BASE, () => {
      if (this.phase !== 'wait' || g !== this.gen) return;
      this.attach(deserializeWorld(d), turn);
    });
  }

  private reset(turn: number): void {
    this.queue = [];
    this.queued = turn;
    this.cur = turn;
    this.done = turn;
    this.left = 0;
    this.due = 0;
    this.snapAt = null;
    // Yeni dünya: eskisi için istenen canlı kayıtlar geçersiz (sunucu izleyicileri yeni dünyaya yeniden yollar)
    this.liveAt = [];
  }

  /** Dünya hazır. away: canlı kayıttan gelen, ayrılmış insan taraflar (yoksa dünyanın koruma işaretlerinden). */
  private attach(w: World, turn: number, away?: number[]): void {
    const seat = this.seat;
    // İzlerken ilk dünya kamerayı bu cihazın üssüne götürür; oyuncuyken oyuna ilk giriş
    const first = this.watching ? !this.world : !this.entered;
    // Tarafı olmayan izleyici ilk tarafın gözünden bakar
    w.playerTeam = Math.max(0, seat);
    // Kayıttan ya da başkasının canlı kaydından gelen dünya o cihazdaki oyuncunun adını taşır
    const me = this.start.players[seat];
    if (me) w.playerName = me.name;
    // İnsan tarafı bot oynamaz: ayrılanın tarafını bot yönettiği eski oda kayıtlarında (2026-12-20 öncesi) o botlar kalkar.
    // Her cihaz aynı dünyaya aynı işi yapar (kayıt, eşitleme ve canlı kayıt herkeste aynı)
    const humans = this.start.players.length;
    for (let i = w.commanders.length - 1; i >= 0; i--) if (w.commanders[i].team < humans) w.commanders.splice(i, 1);
    for (const t of w.teams) if (t.id < humans) t.ai = false;
    // Ayrılmış insan taraflar kayıttan (dönüş/ayrılış olayları yüklemeden sonraki ilk turda gelir)
    this.away = new Set(away ?? w.teams.filter((t) => t.id < humans && (t.shield || t.awayAt !== undefined)).map((t) => t.id));
    this.world = w;
    // İzlerken kaydın turundan sonra gelmiş turlar sırada kalır (kayıt gelene dek birikenler)
    const kept = this.watching ? this.queue.filter((t) => t.n > turn) : [];
    const last = this.queued;
    this.reset(turn);
    const whole = kept.every((t, i) => t.n === turn + 1 + i);
    if (whole && kept.length) {
      this.queue = kept;
      this.queued = last;
    }
    this.stats.loads++;
    this.phase = 'play';
    this.lastTurnAt = performance.now();
    if (this.watching) {
      this.expect = null;
      this.host.watch(w, first);
      this.pushLooks();
      if (this.frozen) return;
      // Arada tur kaçtıysa dünya oyunla aynı değil: yeniden izlenir
      if (!whole) return this.rewatch();
      this.client.send({ t: 'watching', turn, epoch: this.client.epoch });
      return;
    }
    this.entered = true;
    this.host.enter(w, first);
    this.host.status('');
    this.client.synced = true;
    this.client.send({ t: 'loaded', turn });
    this.pushLooks();
  }

  // ------------------------------------------------------------------ izleme

  /** İzleyen oturum oyuncu olur (oyun yeniden kuruluyor ya da izlenen dünyayla katıldı). */
  private play(reload: boolean): void {
    if (!this.watching) return;
    this.watching = false;
    this.frozen = false;
    this.expect = null;
    this.joinWanted = false;
    this.client.autoJoin = true;
    this.host.adopt(reload);
  }

  /** Sunucu izleyiciyi oyuna kattı: izlenen dünya oyunun dünyası olur, sonraki turla tarafı kendisine döner. */
  private joined(): void {
    if (!this.watching) return;
    const w = this.world;
    if (this.phase !== 'play' || !w || this.frozen || this.expect) {
      // Dünyası hazır değil (kayıt bekliyordu): oyuncu olarak yeniden bağlanır, sunucu eşitler
      this.play(true);
      this.client.synced = false;
      this.client.reconnect();
      return;
    }
    this.play(false);
    this.client.synced = true;
    this.entered = true;
    this.host.enter(w, true, true);
    this.host.status('');
    this.host.speed(this.speedNow);
    this.lastTurnAt = performance.now();
    this.pushLooks();
  }

  /** Sunucu izleyiciye kaydı hazırlıyor: eski dünya görünür kalır (durur), kaydın turundan sonraki turlar sıraya girer. */
  private watchWait(id: number, turn: number, s: RoomStart, live: boolean): void {
    if (!this.watching || this.phase === 'over') return;
    this.start = s;
    this.expect = { id, live };
    this.frozen = false;
    this.phase = 'wait';
    this.reset(turn);
    ++this.gen;
  }

  /** Oyunu yönetenin canlı kaydı geldi: dünya kurulur, sıradaki turlarla oyuna yetişir. */
  private async liveGot(id: number, turn: number, data: string): Promise<void> {
    const ex = this.expect;
    if (!this.watching || this.phase !== 'wait' || !ex || ex.id !== id || !ex.live) return;
    const g = this.gen;
    let pack: LivePack;
    try {
      pack = JSON.parse(await gunzip(data)) as LivePack;
    } catch {
      if (g === this.gen) this.rewatch();
      return;
    }
    if (g !== this.gen || !this.watching) return;
    this.host.withMap(pack.w.mapId, pack.w.mapSize, () => {
      if (!this.watching || this.phase !== 'wait' || g !== this.gen) return;
      let w: World;
      try {
        w = reviveLive(pack.w);
      } catch (e) {
        // Kurulamayan kayıt (sürüm, tanınmayan değer): izleme kurulmaz, arka planda harita kalır
        console.error(e);
        this.expect = null;
        return;
      }
      this.attach(w, turn, pack.away);
    }, true);
  }

  /** Oyunda kimse yok: oda kaydı (yoksa başlangıç dünyası) donuk gösterilir. */
  private watchSave(turn: number, s: RoomStart, save: boolean): void {
    if (!this.watching || this.phase === 'over') return;
    this.start = s;
    this.expect = null;
    this.frozen = true;
    // Kaydı gelmeden katılmak istediyse: oda kaydından katılınır (sunucu yükletir, eski yol)
    if (this.joinWanted) {
      this.joinWanted = false;
      this.client.send({ t: 'join' });
    }
    if (save) void this.loadSave(turn);
    else this.fresh(turn);
  }

  /** İzlenen dünya artık oyunla aynı değil (tur kaçtı, bağlantı koptu, kayıt açılmadı): yeni kayıt istenir. */
  private rewatch(): void {
    if (!this.watching || this.phase === 'over') return;
    this.expect = null;
    this.phase = 'wait';
    ++this.gen;
    this.client.send({ t: 'watch' });
  }

  /** Oyunu yöneten: izleyici için turn. turdan sonra canlı kayıt (dünya yerinde kalır). */
  private liveNeed(id: number, turn: number): void {
    if (this.watching) return;
    this.liveAt.push({ id, turn });
    if (this.phase === 'play' && this.left === 0) this.pending();
  }

  /** Canlı kaydı al ve yolla (tur arasında; eşzamanlı yazılır, sonra sıkıştırılır). Hata oyunu durdurmaz: izleme kurulmaz. */
  private sendLive(ids: number[], turn: number): void {
    const w = this.world;
    if (!w) return;
    let json: string;
    try {
      json = JSON.stringify({ w: liveSnapshot(w), away: [...this.away] } satisfies LivePack);
    } catch (e) {
      console.error(e);
      return;
    }
    this.stats.lives++;
    void gzip(json).then((data) => {
      for (const id of ids) this.client.sendLive(id, turn, data);
    });
  }

  // ------------------------------------------------------------------ turlar

  private onTurn(t: TurnMsg): void {
    if (this.phase === 'over') return;
    // Yeniden gelen tur (kopup dönerken) atlanır; aradan tur kaçtıysa dünya artık eşit değil: baştan bağlanılır (eşitleme)
    if (t.n <= this.queued) return;
    if (t.n !== this.queued + 1 && this.phase === 'play') {
      // İzleyici yeni kayıt ister (oynayanlar etkilenmez)
      if (this.watching) return this.rewatch();
      this.client.synced = false;
      this.client.reconnect();
      return;
    }
    this.queued = t.n;
    this.queue.push(t);
    this.lastTurnAt = performance.now();
  }

  /** Sıradaki adımı hazırla: tur bittiyse yenisini başlat (emirler ve olaylar), adımsız turları geç. false: tur yok. */
  private next(): boolean {
    while (this.left === 0) {
      const t = this.queue.shift();
      if (!t) return false;
      this.startTurn(t);
      if (this.left === 0) this.afterTurn();
      if (this.phase !== 'play') return false;
    }
    return true;
  }

  private startTurn(t: TurnMsg): void {
    const w = this.world!;
    this.cur = t.n;
    this.left = t.s;
    this.stats.turns++;
    if (t.s > 0) this.rate = t.s / STEPS_PER_TURN;
    const told: string[] = [];
    inSim(w, () => {
      for (const e of t.e ?? []) {
        const text = this.event(w, e, t.at);
        if (text) told.push(text);
      }
      if (t.at) this.shieldClock(w, t.at, told);
      for (const [seat, cmd] of t.c ?? []) this.host.run(seat, cmd);
    });
    // İzlerken bildirim yok (lobi oyuncu listesini gösterir)
    if (!this.watching) for (const text of told) this.host.toast(text);
  }

  /** Tur bitti: özet, oda kaydı, anlık kayıt. */
  private afterTurn(): void {
    const w = this.world;
    if (!w) return;
    this.done = this.cur;
    const n = this.done;
    if (n > 0 && n % HASH_EVERY === 0) {
      const h = worldHash(w);
      this.client.send({ t: 'hash', turn: n, h });
      this.hashLog.push([n, h]);
      if (this.hashLog.length > 40) this.hashLog.shift();
    }
    this.pending();
  }

  /** İstenen tura gelindiyse oda kaydı (oyunu yöneten) ve anlık kayıt (eşitleme). Tur arasında çağrılır. */
  private pending(): void {
    if (!this.world) return;
    const n = this.done;
    if (this.saveAt && n >= this.saveAt && this.authority) {
      this.saveAt = 0;
      void this.upload(n);
    }
    if (this.snapAt && n >= this.snapAt.turn) {
      const { id, turn } = this.snapAt;
      this.snapAt = null;
      void this.takeSnap(id, turn);
    }
    // İzleyicilerin canlı kaydı (eşitleme kaydı alındıysa dünya değişiyor: o zaman istekler düşer, sunucu yeniden ister)
    if (this.liveAt.length && this.phase === 'play') {
      const due = this.liveAt.filter((x) => n >= x.turn);
      if (due.length) {
        this.liveAt = this.liveAt.filter((x) => n < x.turn);
        this.sendLive(due.map((x) => x.id), n);
      }
    }
  }

  /** Ayrılan ya da dönen oyuncu (at: turun sunucu saati). Oyuncuya söylenecek metni döndürür (durum değiştiyse). */
  private event(w: World, e: TurnEvent, at?: number): string {
    const seat = e.seat;
    const team = w.teams[seat];
    const p = this.start.players[seat];
    if (!team || !p) return '';
    if (e.k === 'away') {
      if (this.away.has(seat)) return '';
      this.away.add(seat);
      // Ayrılış anı (saatsiz eski turda bir sonraki saatli turda başlar: shieldClock)
      if (at) team.awayAt = at;
      const guard = this.start.settings.shield !== false;
      if (guard) {
        team.shield = true;
        // Korumadaki taraf saldırmaz: görevdeki kolları üsse döner (tekrarlanan görevleri dönene dek bekler, standing.ts)
        for (const f of w.flights) {
          if (f.team === seat && (f.phase === 'ground' || f.phase === 'formup' || f.phase === 'enroute' || f.phase === 'action' || f.phase === 'egress')) w.recallFlight(f);
        }
      }
      const text = guard ? L(`${p.name} oyundan ayrıldı; üsleri ve yapıları 24 saat korumada.`, `${p.name} left the game; their bases and buildings are protected for 24 hours.`)
        : L(`${p.name} oyundan ayrıldı.`, `${p.name} left the game.`);
      w.log(text, null, 'info');
      return seat === this.seat ? '' : text;
    }
    const had = this.away.delete(seat);
    team.shield = false;
    delete team.awayAt;
    if (!had) return '';
    const text = L(`${p.name} oyuna döndü.`, `${p.name} is back in the game.`);
    w.log(text, null, 'info');
    return seat === this.seat ? '' : text;
  }

  /**
   * Koruma en çok ROOM_SHIELD_MS (24 saat, gerçek saat): sunucu her tura saatini koyar (her cihazda aynı), ayrılış anı dünyada
   * (Team.awayAt, kayıtta). Süre dolunca koruma kalkar: taraf saldırıya açılır, botlar yeniden hedef alır. Tur başında, sırayla.
   */
  private shieldClock(w: World, at: number, told: string[]): void {
    this.lastAt = at;
    for (let seat = 0; seat < this.start.players.length; seat++) {
      if (!this.away.has(seat)) continue;
      const team = w.teams[seat];
      if (!team) continue;
      // Saatsiz eski turda ya da ayrılış anı olmayan eski kayıtta süre şimdi başlar
      if (team.awayAt === undefined) team.awayAt = at;
      if (!team.shield || at - team.awayAt < ROOM_SHIELD_MS) continue;
      team.shield = false;
      const name = this.start.players[seat]?.name ?? team.name;
      const text = L(`${name} 24 saattir oyunda yok: üslerinin ve yapılarının koruması kalktı.`, `${name} has been away for 24 hours: their bases and buildings are no longer protected.`);
      w.log(text, null, 'info');
      if (seat !== this.seat) told.push(text);
    }
  }

  /** Korumadaki tarafın kalan koruma süresi (ms; korumada değilse ya da saat bilinmiyorsa null). */
  shieldLeft(team: number): number | null {
    const t = this.world?.teams[team];
    if (!t?.shield || t.awayAt === undefined || !this.lastAt) return null;
    return Math.max(0, ROOM_SHIELD_MS - (this.lastAt - t.awayAt));
  }

  // ------------------------------------------------------------------ kayıt

  private async upload(turn: number): Promise<void> {
    const w = this.world;
    if (!w || this.saving) return;
    this.saving = true;
    try {
      const d = serializeWorld(w, ROOM_SCENARIO);
      const meta = { title: this.room.name, gameTime: w.playTime, time: w.time, map: d.mapId, size: d.mapSize };
      await putRoomSave(this.room.id, turn, meta, await gzip(JSON.stringify(d)));
    } catch {
      /* sonraki kayıtta yeniden */
    } finally {
      this.saving = false;
    }
  }

  // ------------------------------------------------------------------ bağlantı

  private lobby(l: LobbyState): void {
    if (this.phase === 'over') return;
    this.authority = l.authority === this.client.you;
    this.playingNow = new Set(l.players.filter((p) => p.playing).map((p) => p.id));
    if (l.speed !== this.speedNow) {
      this.speedNow = l.speed;
      // İzlerken gösterge yok (oyuna katılınca eşitlenir)
      if (!this.watching) this.host.speed(l.speed);
    }
    // Kurucu oyundayken izin istekleri oyunun içinde görünür (lobide lobinin listesinde)
    const me = l.players.find((p) => p.id === this.client.you);
    this.host.asks(!this.watching && me?.host ? l.asks ?? [] : []);
    this.pushLooks();
  }

  /** Kurucu oyunun içinde izin isteğini yanıtlar (izin verirse davet yazılır; oyun dolu olduğu için izleyici olarak girer). */
  answer(id: number, allow: boolean): boolean {
    return this.phase !== 'over' && this.client.send({ t: 'answer', id, allow });
  }

  /** Öbür oyuncuların görünümleri: odadakilerin şu anki seçimi, yoksa başlangıçtaki. */
  private pushLooks(): void {
    const map = new Map<number, Readonly<Record<string, string>>>();
    const live = this.client.lobby?.players ?? [];
    this.start.players.forEach((p, seat) => {
      if (seat === this.seat) return;
      const now = live.find((x) => x.id === p.id);
      map.set(seat, now && Object.keys(now.looks).length ? now.looks : p.looks);
    });
    this.host.looks(map);
  }

  private onStatus(s: 'open' | 'retry' | 'closed', why?: string): void {
    if (s === 'closed') {
      const text = why === 'kicked' ? L('Kurucu seni odadan çıkardı.', 'The host removed you from the room.')
        : why === 'deleted' ? L('Kurucu odayı sildi.', 'The host deleted the room.')
        : why === 'replaced' ? L('Oda başka bir sekmede ya da cihazda açıldı.', 'The room was opened in another tab or device.')
        : this.phase === 'over' ? '' : L('Odayla bağlantı kesildi.', 'Lost the connection to the room.');
      this.finish(text);
      return;
    }
    if (this.phase === 'over') return;
    this.conn = s;
    if (this.watching) {
      // Sunucu izleyiciyi bağlantıyla unutur: yeniden bağlanınca yeniden izlenir
      if (s === 'open') this.rewatch();
      return;
    }
    this.host.status(s === 'retry' ? L('Bağlantı koptu, yeniden bağlanılıyor…', 'Connection lost, reconnecting…') : this.phase === 'wait' ? L('Oyun eşitleniyor…', 'Syncing the game…') : '');
    if (s === 'open') this.lastTurnAt = performance.now();
  }

  /** Tur gelmiyorsa (öbürleri yüklüyor, sunucu bekliyor) oyuncuya söylenir. */
  private checkStall(): void {
    if (this.watching || this.conn !== 'open' || this.phase !== 'play') return;
    const stalled = this.queue.length === 0 && this.left === 0 && performance.now() - this.lastTurnAt > STALL_MS;
    if (stalled === this.stalled) return;
    this.stalled = stalled;
    this.host.status(stalled ? L('Öbür oyuncular bekleniyor…', 'Waiting for the other players…') : '');
  }

  private finish(text: string): void {
    if (this.phase === 'over' && !text) return;
    this.phase = 'over';
    ++this.gen;
    // İzlerken bağlantı lobinin (lobi kendi kapatır ve bildirimini gösterir)
    if (!this.watching) {
      this.client.close();
      this.host.asks([]);
    }
    this.host.end(text);
  }
}
