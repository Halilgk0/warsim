// Arkadaşlar penceresi (2026-12-20, çok oyunculu; kullanıcının sırası: önce arkadaş ekleme). Ana menünün üst çubuğundaki
// Arkadaşlar düğmesinden açılır. Üstte oyuncunun kendi etiketi (büyük harf, kopyalanır), altında arama: oyuncu adı ya da etiket
// (büyük/küçük harf fark etmez; sunucu worker/index.ts friendSearch). Sonra sırayla oda davetleri, gelen istekler, arkadaşlar
// (çevrimiçiler önce) ve yanıt bekleyen giden istekler. Görünüm görevler penceresinin koyusu (style.css .fr): düz satırlar, yeşil
// dolgu yalnız isteği gönderen ve kabul eden düğmede. Arkadaşlıktan çıkarmak iki dokunuşla.
// Ada dokununca oyuncunun profili (skor tablosundakiyle aynı pencere, player.ts; etiketle açılır). Bir odaya bağlı arkadaşın altında
// "Şu an lobide / oyunda" ve odanın adı (kullanıcı isteği 2026-12-20): girebiliyorsa "Şimdi gir", davetle girilen odada ya da kurucunun
// arkadaşı değilse "İzin iste" (kurucu lobide izin verince kendiliğinden girilir).
// Satırdaki "⋯" Engelle ve Bildir'i açar (2026-12-24, playerActs.ts); engellenenler listenin sonunda, engeli oradan kalkar.

import { addFriend, askRoom, blockPlayer, declineRoom, friendsView, joinRoom, onFriends, refreshFriends, removeFriend, reportPlayer, searchPlayers, unblockPlayer } from '../net/friends';
import { SEARCH_MIN, isTag, normTag, type FoundPlayer, type FriendRoom, type FriendRow, type ReportReason, type RoomInvite } from '../net/social';
import { contribRank, type PlayerBadges } from '../net/shared';
import { ApiError, apiMessage } from '../net/api';
import { currentAccount } from '../persist';
import { badgeSvg, rankSvg, testerSvg } from './badges';
import { esc, focusField } from './dom';
import { actsHtml, reportedText, type ActMode } from './playerActs';
import { L } from '../i18n';
import type { RoomInfo } from '../net/social';

/** İki kişi simgesi (ana menünün üst çubuğu, pencerenin başlığı). */
export const FRIENDS_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8.2" r="3.4"/><path d="M2.8 20.2c.6-3.7 3.1-5.8 6.2-5.8s5.6 2.1 6.2 5.8"/><circle cx="16.8" cy="9.4" r="2.7"/><path d="M15.9 14.7c2.9-.3 4.9 1.5 5.5 4.7"/></svg>';

/** Çok oyunculu (arkadaşlar, odalar) açık mı: yerelde hazırlanıyor, yılbaşı güncellemesiyle çıkacak (kullanıcı kararı 2026-12-20). */
export const MULTI_ON = true;

/** Listenin kendiliğinden yenilenmesi (çevrimiçi işareti, yeni istekler) pencere açıkken. */
const POLL_MS = 20000;
/** Yazmayı bırakınca arama (sunucu sınırı dakikada 40). */
const SEARCH_DELAY_MS = 650;
/** İzin beklerken liste daha sık yenilenir; yanıtsız istek bu kadar sonra yeniden istenebilir (kurucu reddetmiş ya da yok). */
const ASK_POLL_MS = 4000;
const ASK_WAIT_MS = 90000;

const badges = (r: PlayerBadges): string =>
  `${r.badge ? badgeSvg(r.badge, '1.15em', !!r.founder) : ''}${r.tester ? testerSvg('1.15em') : ''}${r.contrib ? rankSvg(contribRank(r.contrib), '1.15em', r.contrib) : ''}`;

/** "#7PT7GN": etiket hep büyük harfle (kullanıcı kararı). */
export const tagText = (tag: string | null | undefined): string => (tag ? `#${tag.toUpperCase()}` : '');

function ago(at: number): string {
  const min = Math.max(0, Math.round((Date.now() - at) / 60000));
  if (min < 60) return L(`${Math.max(1, min)} dk önce`, `${Math.max(1, min)} min ago`);
  const h = Math.round(min / 60);
  if (h < 24) return L(`${h} sa önce`, `${h} h ago`);
  const d = Math.round(h / 24);
  return L(`${d} gün önce`, `${d} ${d === 1 ? 'day' : 'days'} ago`);
}

export class FriendsBox {
  readonly el: HTMLElement;
  isOpen = false;
  /** Giriş penceresi (misafir). */
  onLogin: (() => void) | null = null;
  /** Davet kabul edildi: lobiye gir. */
  onJoin: ((room: RoomInfo) => void) | null = null;
  onClose: (() => void) | null = null;
  /** Oyuncunun profili (skor tablosundaki pencere). */
  onProfile: ((p: { name: string; tag: string } & PlayerBadges) => void) | null = null;

  private off: (() => void) | null = null;
  private poll = 0;
  private searchTimer = 0;
  private query = '';
  private results: FoundPlayer[] | null = null;
  private searching = false;
  private searchErr = '';
  private notice = '';
  /** İyi haber (bildirim gönderildi): uyarı renginde değil. */
  private good = false;
  /** "⋯" ile açılan satır (bölüm:etiket) ve gösterdiği düğmeler. */
  private more = '';
  private mode: ActMode = 'menu';
  /** Süren işin anahtarı (etiket ya da oda): düğmesi kapalı. */
  private busy = '';
  /** İki dokunuşla çıkarma: kurulan satırın etiketi. */
  private armed = '';
  private armTimer = 0;
  private copied = 0;
  private loading = false;
  /** İzin istenen odalar: oda → isteğin anı (izin gelince, davet listede görününce kendiliğinden girilir). */
  private asked = new Map<string, number>();
  private askPoll = 0;

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'friendsbox';
    this.el.className = 'fr hidden';
    (document.getElementById('mainmenu') ?? document.body).after(this.el);
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.close();
      else if (e.key === 'Enter' && (e.target as HTMLElement).matches('input[name="q"]')) {
        e.preventDefault();
        this.search(true);
      }
      e.stopPropagation();
    });
    this.el.addEventListener('input', (e) => {
      const t = e.target as HTMLInputElement;
      if (t.name !== 'q') return;
      this.query = t.value;
      this.search(false);
    });
  }

  open(): void {
    this.isOpen = true;
    this.notice = '';
    this.busy = '';
    this.armed = '';
    this.more = '';
    this.el.classList.remove('hidden');
    this.el.innerHTML = this.html();
    this.off?.();
    this.off = onFriends(() => this.render());
    this.loading = !!currentAccount();
    this.render();
    this.reload();
    window.clearInterval(this.poll);
    this.poll = window.setInterval(() => this.reload(), POLL_MS);
    this.el.querySelector<HTMLElement>('.fr-card')?.focus({ preventScroll: true });
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.el.classList.add('hidden');
    this.off?.();
    this.off = null;
    window.clearInterval(this.poll);
    window.clearInterval(this.askPoll);
    this.askPoll = 0;
    window.clearTimeout(this.searchTimer);
    this.onClose?.();
  }

  /** Hesap değişti (giriş, çıkış). */
  refresh(): void {
    if (!this.isOpen) return;
    this.results = null;
    this.el.innerHTML = this.html();
    this.render();
    this.reload();
  }

  private reload(): void {
    if (!currentAccount()) {
      this.loading = false;
      return;
    }
    refreshFriends()
      .catch((e) => {
        if (this.isOpen && !friendsView()) this.notice = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
      })
      .finally(() => {
        this.loading = false;
        if (this.isOpen) this.render();
      });
  }

  // ------------------------------------------------------------------ arayüz

  private html(): string {
    const acc = currentAccount();
    const search = acc
      ? `<div class="fr-search"><input name="q" type="search" maxlength="40" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"
          placeholder="${L('Oyuncu adı ya da etiket', 'Player name or tag')}" aria-label="${L('Oyuncu ara', 'Find a player')}" value="${esc(this.query)}">
          <button data-fr="search">${L('Ara', 'Search')}</button></div>`
      : '';
    return `<div class="fr-card" tabindex="-1" role="dialog" aria-label="${L('Arkadaşlar', 'Friends')}">
      <div class="fr-head">
        <div><h2>${FRIENDS_ICON}<span>${L('Arkadaşlar', 'Friends')}</span></h2><p class="fr-me"></p></div>
        <button class="close" data-fr="close" title="${L('Kapat (Esc)', 'Close (Esc)')}" aria-label="${L('Kapat', 'Close')}">✕</button>
      </div>
      ${search}
      <div class="fr-list"></div>
    </div>`;
  }

  private render(): void {
    if (!this.isOpen) return;
    const me = this.el.querySelector<HTMLElement>('.fr-me');
    const list = this.el.querySelector<HTMLElement>('.fr-list');
    if (!me || !list) return;
    const acc = currentAccount();
    if (!acc) {
      me.textContent = '';
      list.innerHTML = `<div class="fr-guest"><p>${L('Arkadaş eklemek ve arkadaşlarınla oynamak için giriş yap.', 'Log in to add friends and play with them.')}</p>
        <button class="primary" data-fr="login">${L('Giriş yap', 'Log in')}</button></div>`;
      return;
    }
    const v = friendsView();
    if (v) this.checkAsked(v.invites);
    const tag = v?.tag ?? acc.tag ?? null;
    me.innerHTML = tag
      ? `<span>${L('Etiketin', 'Your tag')}</span><b class="fr-tag">${tagText(tag)}</b><button class="fr-copy" data-fr="copy" title="${L('Etiketi kopyala', 'Copy your tag')}">${
        this.copied > Date.now() ? L('Kopyalandı', 'Copied') : L('Kopyala', 'Copy')}</button><span class="fr-why">${L('Arkadaşların seni bu etiketle ya da adınla bulur.', 'Friends can find you by this tag or by your name.')}</span>`
      : `<span class="fr-why">${L('Etiketin hazırlanıyor…', 'Preparing your tag…')}</span>`;
    const parts: string[] = [];
    if (this.notice) parts.push(`<p class="fr-note${this.good ? '' : ' bad'}" role="status">${esc(this.notice)}</p>`);
    if (this.results !== null || this.searching || this.searchErr) parts.push(this.resultsHtml());
    if (!v) {
      parts.push(`<p class="fr-empty">${this.loading ? L('Yükleniyor…', 'Loading…') : ''}</p>`);
      list.innerHTML = parts.join('');
      return;
    }
    if (v.invites.length) {
      parts.push(`<div class="fr-sec"><b>${L('Oda davetleri', 'Room invites')}</b><span>${v.invites.length}</span></div>`);
      parts.push(...v.invites.map((r) => this.inviteRow(r)));
    }
    if (v.incoming.length) {
      parts.push(`<div class="fr-sec"><b>${L('Arkadaşlık istekleri', 'Friend requests')}</b><span>${v.incoming.length}</span></div>`);
      parts.push(...v.incoming.map((r) => this.row(r, `<button class="primary" data-fr="accept" data-tag="${r.tag}"${this.dis(r.tag)}>${L('Kabul et', 'Accept')}</button>
        <button data-fr="decline" data-tag="${r.tag}"${this.dis(r.tag)}>${L('Reddet', 'Decline')}</button>${this.dots('in', r.tag)}`, ago(r.at), this.moreLine('in', r.tag))));
    }
    const on = v.friends.filter((f) => f.online).length;
    parts.push(`<div class="fr-sec"><b>${L('Arkadaşlar', 'Friends')}</b><span>${v.friends.length ? L(`${v.friends.length} kişi · ${on} çevrimiçi`, `${v.friends.length} · ${on} online`) : ''}</span></div>`);
    if (!v.friends.length) {
      parts.push(`<p class="fr-empty">${L('Henüz arkadaşın yok. Arkadaşının adını ya da etiketini yukarıya yaz; o kabul edince burada görünür.', 'No friends yet. Type a friend\'s name or tag above; they appear here once they accept.')}</p>`);
    }
    parts.push(...v.friends.map((r) => {
      const armed = this.armed === r.tag;
      const act = `<button class="fr-drop${armed ? ' arm' : ''}" data-fr="drop" data-tag="${r.tag}"${this.dis(r.tag)}>${armed ? L('Emin misin?', 'Are you sure?') : L('Çıkar', 'Remove')}</button>${this.dots('fr', r.tag)}`;
      return this.row(r, act, r.online && !r.room ? L('çevrimiçi', 'online') : '', (r.room ? this.roomLine(r.room) : '') + this.moreLine('fr', r.tag));
    }));
    if (v.outgoing.length) {
      parts.push(`<div class="fr-sec"><b>${L('Gönderdiğin istekler', 'Requests you sent')}</b><span>${L('yanıt bekliyor', 'waiting for an answer')}</span></div>`);
      parts.push(...v.outgoing.map((r) => this.row(r, `<button data-fr="cancel" data-tag="${r.tag}"${this.dis(r.tag)}>${L('Geri al', 'Cancel')}</button>`, ago(r.at))));
    }
    if (v.blocked?.length) {
      parts.push(`<div class="fr-sec"><b>${L('Engellediğin oyuncular', 'Players you blocked')}</b><span>${v.blocked.length}</span></div>`);
      parts.push(...v.blocked.map((r) => this.row(r, `<button data-fr="unblock" data-tag="${r.tag}"${this.dis(r.tag)}>${L('Engeli kaldır', 'Unblock')}</button>`, '')));
    }
    // Davranış kuralı (Google Play kullanıcı içeriği kuralı); yeni hesap aynı kuralı hesap açarken onaylar (loginBox.ts consentBoxes)
    parts.push(`<p class="fr-empty fr-rule">${L('Rahatsız eden ad ve davranışlar ile hile yasaktır. Böyle bir oyuncuyu adının yanındaki ⋯ ile engelle ya da bildir.', 'Offensive names, harassment and cheating are not allowed. Block or report such a player with the ⋯ next to their name.')}</p>`);
    // Yazı alanı listenin dışında: yeniden çizim yazılanı ve odağı bozmaz
    list.innerHTML = parts.join('');
  }

  private dis(key: string): string {
    return this.busy === key ? ' disabled' : '';
  }

  /** "⋯": satırın altında Engelle ve Bildir'i açar, yeniden basınca kapatır. */
  private dots(sec: string, tag: string): string {
    const on = this.more === `${sec}:${tag}`;
    const name = L('Engelle ya da bildir', 'Block or report');
    return `<button class="fr-dots${on ? ' on' : ''}" data-fr="more" data-sec="${sec}" data-tag="${tag}" aria-expanded="${on}" title="${name}" aria-label="${name}">⋯</button>`;
  }

  private moreLine(sec: string, tag: string): string {
    return this.more === `${sec}:${tag}` ? `<div class="fr-more">${actsHtml('data-fr', tag, this.mode, false, this.busy === tag)}</div>` : '';
  }

  /** Ad, rozetler ve etiket; dokununca oyuncunun profili. */
  private who(r: { name: string; tag: string } & PlayerBadges, online?: boolean): string {
    return `<i class="fr-dot${online ? ' on' : ''}" aria-hidden="true"></i><button type="button" class="fr-who" data-fr="profile" data-tag="${r.tag}" title="${L('Profilini aç', 'Open the profile')}"><b><span>${esc(r.name)}</span>${badges(r)}</b><small>${tagText(r.tag)}</small></button>`;
  }

  private row(r: FriendRow, act: string, note: string, extra = ''): string {
    return `<div class="fr-row">${this.who(r, r.online)}<span class="fr-st">${esc(note)}</span><span class="fr-act">${act}</span>${extra}</div>`;
  }

  /** Arkadaşın bağlı olduğu oda: lobide mi oyunda mı, odanın adı ve doluluğu, girebiliyorsa düğme. */
  private roomLine(r: FriendRoom): string {
    const key = `oda:${r.id}`;
    const where = r.state === 'play' ? L('Şu an oyunda', 'In a game now') : L('Şu an lobide', 'In a lobby now');
    const asked = (this.asked.get(r.id) ?? 0) > Date.now() - ASK_WAIT_MS;
    // Oda ya da oyun dolu: girilirse izlenir (oyuna girilmez; oyun ancak bütün koltuklar dolunca başlar)
    const full = r.state === 'play' || r.members >= r.seats;
    const act = r.join === 'member' || r.join === 'open'
      ? `<button class="primary" data-fr="go" data-room="${r.id}"${this.dis(key)}>${L('Şimdi gir', 'Join now')}</button>`
      : r.join === 'watch'
        ? `<button data-fr="go" data-room="${r.id}"${this.dis(key)} title="${L('Oda dolu: lobiye girip oyunu izlersin', 'The room is full: you enter the lobby and watch')}">${L('İzle', 'Watch')}</button>`
        : asked ? `<span class="fr-got">${L('İzin bekleniyor…', 'Waiting for the host…')}</span>`
          : `<button data-fr="ask" data-room="${r.id}"${this.dis(key)} title="${full ? L('Kurucu izin verince izleyici olarak girersin', 'Once the host allows it, you enter as a watcher') : L('Kurucu izin verince girersin', 'You join once the host allows it')}">${L('İzin iste', 'Ask to join')}</button>`;
    return `<div class="fr-room${r.state === 'play' ? ' play' : ''}"><span class="fr-where"><i aria-hidden="true"></i>${where}<b>${esc(r.name)}</b><em>${r.members} / ${r.seats}</em></span>${act}</div>`;
  }

  /** İzin istenen odanın daveti geldi (kurucu izin verdi): pencere açıksa hemen girilir. */
  private checkAsked(invites: RoomInvite[]): void {
    for (const [room, at] of this.asked) {
      if (at < Date.now() - ASK_WAIT_MS) {
        this.asked.delete(room);
        continue;
      }
      if (!invites.some((i) => i.room === room) || this.busy) continue;
      this.asked.delete(room);
      void this.act(`oda:${room}`, async () => {
        const r = await joinRoom(room);
        this.close();
        this.onJoin?.(r);
      });
    }
    if (!this.asked.size && this.askPoll) {
      window.clearInterval(this.askPoll);
      this.askPoll = 0;
    }
  }

  /** Satırdaki oyuncu (rozetleriyle; arkadaşlar, istekler, arama sonuçları). */
  private player(tag: string): ({ name: string; tag: string } & PlayerBadges) | null {
    const v = friendsView();
    return [...(v?.friends ?? []), ...(v?.incoming ?? []), ...(v?.outgoing ?? []), ...(v?.blocked ?? []), ...(this.results ?? [])].find((r) => r.tag === tag) ?? null;
  }

  private inviteRow(r: RoomInvite): string {
    const key = `oda:${r.room}`;
    const seats = L(`${r.members} / ${r.seats} oyuncu`, `${r.members} / ${r.seats} players`);
    const started = r.state === 'play';
    return `<div class="fr-row fr-inv"><i class="fr-dot room" aria-hidden="true"></i><span class="fr-who"><b><span>${esc(r.name)}</span></b><small>${
      L(`${esc(r.by.name)} çağırdı`, `Invited by ${esc(r.by.name)}`)} · ${seats}</small></span><span class="fr-st">${started ? L('oyun başladı', 'in progress') : ago(r.at)}</span>
      <span class="fr-act"><button class="primary" data-fr="join" data-room="${r.room}"${this.dis(key)}>${started ? L('İzle', 'Watch') : L('Katıl', 'Join')}</button>
      <button data-fr="nojoin" data-room="${r.room}"${this.dis(key)}>${L('Reddet', 'Decline')}</button></span></div>`;
  }

  private resultsHtml(): string {
    const head = `<div class="fr-sec"><b>${L('Arama', 'Search')}</b><span>${esc(this.query.trim())}</span><button class="fr-clear" data-fr="clear">${L('Temizle', 'Clear')}</button></div>`;
    if (this.searchErr) return `${head}<p class="fr-note bad">${esc(this.searchErr)}</p>`;
    if (this.searching && !this.results?.length) return `${head}<p class="fr-empty">${L('Aranıyor…', 'Searching…')}</p>`;
    if (!this.results?.length) {
      return `${head}<p class="fr-empty">${L('Bu ad ya da etiketle oyuncu bulunamadı. Etiket 6 karakterdir (ör. 7PT7GN).', 'No player found with this name or tag. A tag has 6 characters (e.g. 7PT7GN).')}</p>`;
    }
    return head + this.results.map((r) => {
      let act: string;
      switch (r.state) {
        case 'self': act = `<span class="fr-got">${L('Sensin', 'You')}</span>`; break;
        case 'friend': act = `<span class="fr-got">${L('Arkadaşsınız', 'Friends')}</span>`; break;
        case 'sent': act = `<span class="fr-got">${L('İstek gönderildi', 'Request sent')}</span>`; break;
        case 'got': act = `<button class="primary" data-fr="accept" data-tag="${r.tag}"${this.dis(r.tag)}>${L('Kabul et', 'Accept')}</button>`; break;
        case 'blocked': act = `<button data-fr="unblock" data-tag="${r.tag}"${this.dis(r.tag)}>${L('Engeli kaldır', 'Unblock')}</button>`; break;
        default: act = `<button class="primary" data-fr="add" data-tag="${r.tag}"${this.dis(r.tag)}>${L('İstek gönder', 'Add friend')}</button>`;
      }
      if (r.state !== 'self' && r.state !== 'blocked') act += this.dots('ara', r.tag);
      return `<div class="fr-row fr-found">${this.who(r, r.online)}<span class="fr-st">${r.online ? L('çevrimiçi', 'online') : ''}</span><span class="fr-act">${act}</span>${this.moreLine('ara', r.tag)}</div>`;
    }).join('');
  }

  // ------------------------------------------------------------------ işler

  /** Arama: Enter ve Ara hemen; yazarken durunca (en az 3 karakter ya da tam etiket). */
  private search(now: boolean): void {
    window.clearTimeout(this.searchTimer);
    const q = this.query.trim();
    if (q.length < SEARCH_MIN) {
      if (now || !q) {
        this.results = null;
        this.searchErr = now && q ? L('En az 2 karakter yaz', 'Type at least 2 characters') : '';
        this.render();
      }
      return;
    }
    if (!now && q.length < 3 && !isTag(normTag(q))) return;
    this.searchTimer = window.setTimeout(() => void this.runSearch(q), now ? 0 : SEARCH_DELAY_MS);
  }

  private async runSearch(q: string): Promise<void> {
    this.searching = true;
    this.searchErr = '';
    this.render();
    try {
      const r = await searchPlayers(q);
      if (q !== this.query.trim()) return;
      this.results = r;
    } catch (e) {
      if (q === this.query.trim()) this.searchErr = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
    } finally {
      this.searching = false;
      if (this.isOpen) this.render();
    }
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    if (t === this.el) {
      this.close();
      return;
    }
    const b = t.closest<HTMLElement>('[data-fr]');
    if (!b || (b as HTMLButtonElement).disabled) return;
    const tag = b.dataset.tag ?? '';
    const room = b.dataset.room ?? '';
    switch (b.dataset.fr) {
      case 'close': return this.close();
      case 'login': return this.onLogin?.();
      case 'search': return this.search(true);
      case 'clear': {
        this.query = '';
        this.results = null;
        this.searchErr = '';
        const input = this.el.querySelector<HTMLInputElement>('input[name="q"]');
        if (input) input.value = '';
        this.render();
        focusField(input);
        return;
      }
      case 'copy': return void this.copyTag();
      case 'add':
      case 'accept':
        return void this.act(tag, async () => {
          const state = await addFriend(tag);
          this.mark(tag, state);
        });
      case 'decline':
      case 'cancel':
        return void this.act(tag, () => removeFriend(tag));
      case 'drop':
        if (this.armed !== tag) {
          this.armed = tag;
          window.clearTimeout(this.armTimer);
          this.armTimer = window.setTimeout(() => {
            this.armed = '';
            this.render();
          }, 3500);
          this.render();
          return;
        }
        this.armed = '';
        return void this.act(tag, async () => {
          await removeFriend(tag);
          this.mark(tag, 'none');
        });
      case 'more': {
        const k = `${b.dataset.sec}:${tag}`;
        this.more = this.more === k ? '' : k;
        this.mode = 'menu';
        this.notice = '';
        return this.render();
      }
      case 'menu':
      case 'arm':
      case 'why':
        this.mode = b.dataset.fr === 'why' ? 'report' : (b.dataset.fr as ActMode);
        return this.render();
      case 'block':
        return void this.act(tag, async () => {
          await blockPlayer(tag);
          this.more = '';
          this.mark(tag, 'blocked');
        });
      case 'unblock':
        return void this.act(tag, async () => {
          await unblockPlayer(tag);
          this.mark(tag, 'none');
        });
      case 'report':
        return void this.act(tag, async () => {
          await reportPlayer(tag, b.dataset.r as ReportReason);
          this.mode = 'menu';
          this.good = true;
          this.notice = reportedText();
        });
      case 'join':
      case 'go':
        return void this.act(`oda:${room}`, async () => {
          const r = await joinRoom(room);
          this.close();
          this.onJoin?.(r);
        });
      case 'ask':
        return void this.act(`oda:${room}`, async () => {
          await askRoom(room);
          this.asked.set(room, Date.now());
          window.clearInterval(this.askPoll);
          this.askPoll = window.setInterval(() => this.reload(), ASK_POLL_MS);
        });
      case 'profile': {
        const p = this.player(tag);
        if (p) this.onProfile?.(p);
        return;
      }
      case 'nojoin':
        return void this.act(`oda:${room}`, () => declineRoom(room));
    }
  }

  /** Arama sonucundaki satırın durumu (istek gönderildi, arkadaş oldunuz). */
  private mark(tag: string, state: FoundPlayer['state']): void {
    if (this.results) this.results = this.results.map((r) => (r.tag === tag ? { ...r, state } : r));
  }

  private async act(key: string, run: () => Promise<unknown>): Promise<void> {
    if (this.busy) return;
    this.busy = key;
    this.notice = '';
    this.good = false;
    this.render();
    try {
      await run();
    } catch (e) {
      this.good = false;
      this.notice = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
    } finally {
      this.busy = '';
      if (this.isOpen) {
        this.render();
        // Bildirim ya da hata listenin başında yazar: aşağı kaydırılmışsa görünsün
        if (this.notice) this.el.querySelector('.fr-note')?.scrollIntoView({ block: 'nearest' });
      }
    }
  }

  private async copyTag(): Promise<void> {
    const tag = friendsView()?.tag ?? currentAccount()?.tag;
    if (!tag) return;
    try {
      await navigator.clipboard.writeText(tag.toUpperCase());
      this.copied = Date.now() + 1600;
    } catch {
      // Pano izni yoksa (eski tarayıcı, http) etiket seçili kalır: oyuncu kendisi kopyalar
      const el = this.el.querySelector('.fr-tag');
      if (el) window.getSelection()?.selectAllChildren(el);
    }
    this.render();
    window.setTimeout(() => this.render(), 1700);
  }
}
