// Başka bir oyuncunun profili (2026-12-15, kullanıcı isteği): skor tablosunda sıra ile ad arasındaki simgeli düğmeden açılır, yalnız
// bakılır. Görünenler: ad, hesap seviyesi (seviyesi olmayanda "Ücretsiz hesap"), rozetler (adlarıyla: telefonda ipucu yok), skorlar
// (Toplam ve haritalar, sıra, bu hafta), ülke istatistikleri ve en çok uçtuğu uçaklar. Seviye ve ülkeler verisi olmayan oyuncuda da
// yerinde durur. Sunucu yalnız bunları gönderir (worker playerProfile): e-posta, kayıtlar, hesap tarihleri, ödeme tutarı, geri
// bildirimler ve sandbox sonuçları gelmez; skorlarını gizleyen oyuncu tabloda olmadığı için profili de açılmaz.
// Oyuncunun kendi satırındaki düğme kendi Profil penceresini açar (profile.ts). Çizimler ortak: profileStats.ts.
// Adın altında oyuncunun etiketi (arkadaş eklemek için; kullanıcı isteği 2026-12-20). Arkadaş listesinden de açılır (openPeer):
// etiketle sorulur; skorunu gizleyen arkadaşın adı, etiketi ve rozetleri görünür, skorları görünmez. En altta Engelle ve Bildir
// (2026-12-24, playerActs.ts; yalnız hesabı açık oyuncuda).

import { ApiError, api } from '../net/api';
import { type LeaderRow, type Metric, type PlayerBadges, type PlayerProfile, contribRank } from '../net/shared';
import { L, LOCALE } from '../i18n';
import { $, esc } from './dom';
import { tagText } from './friends';
import { badgeName, badgeSvg, founderName, founderSvg, rankName, rankSvg, testerName, testerSvg } from './badges';
import { dropMissingCards, flownBox, hasNations, scoreBox } from './profileStats';
import { XM_LIGHTS } from './xmas';
import { currentAccount } from '../persist';
import { blockPlayer, isBlocked, reportPlayer, unblockPlayer } from '../net/friends';
import type { ReportReason } from '../net/social';
import { actsHtml, reportedText, type ActMode } from './playerActs';

/** Aynı profil yeniden açılınca bir dakika sunucuya sorulmaz (skor tablosuyla aynı). */
const CACHE_MS = 60000;
/** Bu süre içinde gelen profil doğrudan dolu açılır; küçük "Yükleniyor" kartı görünüp büyümez (arka plan hemen kararır). */
const WAIT_MS = 400;
/** Düğmeye çift dokunuşun ikincisi pencerenin dışına denk gelirse kapatma sayılmaz. */
const DOUBLE_TAP_MS = 350;

export class PlayerBox {
  isOpen = false;
  private readonly el: HTMLElement;
  /** Açılan satır: profil gelene kadar ad ve rozetler buradan görünür. */
  private row: LeaderRow | null = null;
  private data: PlayerProfile | null = null;
  private error = '';
  /** Yeniden denemenin anlamı var mı (bağlantı ya da sunucu sorunu; profil yoksa yok). */
  private canRetry = false;
  private tab = 'all';
  /** Son isteğin sırası: önce açılan oyuncunun geç gelen yanıtı sonrakinin üstüne yazılmaz. */
  private req = 0;
  private openedAt = 0;
  private readonly cache = new Map<string, { at: number; data: PlayerProfile }>();
  /** Arkadaş listesinden açıldı: etiketle sorulur. */
  private tag = '';
  /** Engelle ve Bildir: gösterilen düğmeler, süren iş, sonuç yazısı. */
  private mode: ActMode = 'menu';
  private busy = false;
  private note = '';
  private noteBad = false;
  /** Pencereyi açan düğme (kapanınca odak ona döner). */
  private opener: HTMLElement | null = null;

  constructor() {
    this.el = document.createElement('div');
    this.el.className = 'login profile player hidden';
    $('app').append(this.el);
    this.el.addEventListener('click', (e) => {
      const t = e.target as HTMLElement;
      if (t === this.el) {
        // Dokunuşun kendi zamanı: yavaş telefonda olay geç işlense de çift dokunuş tanınır
        if (e.timeStamp - this.openedAt > DOUBLE_TAP_MS) this.close();
        return;
      }
      const b = t.closest<HTMLElement>('[data-pf]');
      switch (b?.dataset.pf) {
        case 'close': this.close(); break;
        case 'retry': void this.load(); break;
        case 'menu': case 'arm': case 'why':
          this.mode = b.dataset.pf === 'why' ? 'report' : (b.dataset.pf as ActMode);
          this.note = '';
          this.drawActs();
          break;
        case 'block': void this.act(() => blockPlayer(b.dataset.tag ?? ''), L('Oyuncu engellendi.', 'Player blocked.')); break;
        case 'unblock': void this.act(() => unblockPlayer(b.dataset.tag ?? ''), L('Engel kaldırıldı.', 'Player unblocked.')); break;
        case 'report': void this.act(() => reportPlayer(b.dataset.tag ?? '', b.dataset.r as ReportReason), reportedText()); break;
        case 'tab': {
          this.tab = b.dataset.v ?? 'all';
          const box = this.el.querySelector<HTMLElement>('.pf-scores');
          if (box && this.data) box.innerHTML = this.scores(this.data);
          // Düğmeler yeniden çizildi: klavyeyle gezen odağını kaybetmesin
          this.el.querySelector<HTMLElement>(`.pf-tabs [data-v="${this.tab}"]`)?.focus({ preventScroll: true });
          break;
        }
      }
    });
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.close();
      e.stopPropagation();
    });
    dropMissingCards(this.el);
  }

  /** Satırdaki oyuncunun profilini aç. */
  open(row: LeaderRow): void {
    this.tag = '';
    this.show(row);
  }

  /** Arkadaş listesindeki oyuncunun profilini aç (etiketle). */
  openPeer(p: { name: string; tag: string } & PlayerBadges): void {
    this.tag = p.tag;
    this.show({ ...p, rank: 0, value: 0 });
  }

  private show(row: LeaderRow): void {
    this.opener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    this.isOpen = true;
    this.openedAt = performance.now();
    this.row = row;
    this.tab = 'all';
    this.mode = 'menu';
    this.note = '';
    this.busy = false;
    this.el.classList.remove('hidden');
    this.el.scrollTop = 0;
    this.el.classList.add('wait');
    void this.load();
    const n = this.req;
    setTimeout(() => {
      if (n === this.req) this.reveal();
    }, WAIT_MS);
  }

  /** Bekletilen kart görünür; odak pencereye geçer. */
  private reveal(): void {
    if (!this.el.classList.contains('wait')) return;
    this.el.classList.remove('wait');
    this.focusClose();
  }

  private focusClose(): void {
    this.el.querySelector<HTMLButtonElement>('[data-pf="close"]')?.focus({ preventScroll: true });
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.req++;
    this.el.classList.add('hidden');
    // Odak, pencereyi açan düğmeye döner (menü bu arada yeniden çizilmiş olabilir)
    if (this.opener?.isConnected) {
      this.opener.focus({ preventScroll: true });
      return;
    }
    const name = this.row?.name;
    [...document.querySelectorAll<HTMLElement>('[data-lb="player"]')].find((b) => b.dataset.v === name)?.focus({ preventScroll: true });
  }

  private async load(): Promise<void> {
    const row = this.row;
    if (!row) return;
    const n = ++this.req;
    const key = this.tag ? `#${this.tag}` : row.name;
    const hit = this.cache.get(key);
    this.data = hit && Date.now() - hit.at < CACHE_MS ? hit.data : null;
    this.error = '';
    if (this.data) this.el.classList.remove('wait');
    this.render();
    if (this.data) return;
    try {
      const data = await api<PlayerProfile>('GET', this.tag ? `/player?tag=${encodeURIComponent(this.tag)}` : `/player?name=${encodeURIComponent(row.name)}`);
      this.cache.set(key, { at: Date.now(), data });
      if (n !== this.req) return;
      this.data = data;
    } catch (e) {
      if (n !== this.req) return;
      this.error = (e as Error).message;
      this.canRetry = !(e instanceof ApiError && ['no_player', 'need_tier', 'no_session'].includes(e.code));
    }
    this.el.classList.remove('wait');
    this.render();
  }

  /** Engelle ve Bildir: hesabı açık oyuncuda, kendisi olmayan oyuncunun profilinde. */
  private acts(): string {
    const tag = this.data?.tag;
    const me = currentAccount();
    if (!tag || !me || me.tag === tag || me.name === this.data?.name) return '';
    return `${this.note ? `<p class="pa-note${this.noteBad ? ' bad' : ''}" role="status">${esc(this.note)}</p>` : ''}${actsHtml('data-pf', tag, this.mode, isBlocked(tag), this.busy)}`;
  }

  private drawActs(): void {
    const box = this.el.querySelector<HTMLElement>('.pl-acts');
    if (!box) return;
    box.innerHTML = this.acts();
    box.scrollIntoView({ block: 'nearest' });
  }

  private async act(run: () => Promise<unknown>, done: string): Promise<void> {
    if (this.busy) return;
    const n = this.req;
    this.busy = true;
    this.note = '';
    this.drawActs();
    let note = done;
    let bad = false;
    try {
      await run();
    } catch (e) {
      note = (e as Error).message;
      bad = true;
    }
    // Bu arada başka profil açıldıysa sonuç ona yazılmaz
    if (n !== this.req) return;
    this.busy = false;
    this.mode = 'menu';
    this.note = note;
    this.noteBad = bad;
    this.drawActs();
  }

  private scores(p: PlayerProfile): string {
    return scoreBox(p, this.tab, false, (m: Metric) => (p.ranks?.[m] ? `#${p.ranks[m]}` : '–'));
  }

  /** Adın altı: hesap seviyesi (rozetiyle; yoksa ücretsiz hesap), sonra öteki rozetler adlarıyla (kurucu, test pilotu, katkı rütbesi). */
  private badges(p: PlayerBadges): string {
    const rank = contribRank(p.contrib ?? 0);
    const level = p.badge
      ? `<span class="pl-level">${badgeSvg(p.badge, '1.6em')}<b>${L(`${p.badge}. seviye hesap`, `Level ${p.badge} account`)}</b> <em>${badgeName(p.badge)}</em></span>`
      : `<span class="pl-level"><em>${L('Ücretsiz hesap', 'Free account')}</em></span>`;
    const items = [
      p.founder ? `${founderSvg('1.6em')}${founderName()}` : '',
      p.tester ? `${testerSvg('1.6em')}${testerName()}` : '',
      rank ? `${rankSvg(rank, '1.6em', p.contrib)}${rankName(rank)} <em>${L(`${p.contrib} katkı puanı`, `${p.contrib} contribution points`)}</em>` : '',
    ].filter(Boolean);
    return `<span class="pl-badges">${level}${items.map((x) => `<span>${x}</span>`).join('')}</span>`;
  }

  /**
   * Ülke ve uçak istatistikleri: ülkeler veri olmasa da yerinde durur, neden boş olduğu altında yazar. Eski sunucu göndermezse
   * (migration 0017'siz) bölüm çizilmez.
   */
  private flown(p: PlayerProfile): string {
    if (!p.nations && !p.aircraft) return '';
    return `<section class="pf-sec">
        <h3 class="pf-h">${L('Ülke ve uçak istatistikleri', 'Nation and aircraft statistics')}</h3>
        ${flownBox(p.nations, p.aircraft, false)}
        <p class="muted small pf-nnote">${hasNations(p.nations)
          ? L('10 Aralık 2026\'dan beri sayılıyor.', 'Counted since 10 December 2026.')
          : L('10 Aralık 2026\'dan beri sayılıyor; bu oyuncunun o günden beri ülke seçtiği bir harekâtı yok.',
            'Counted since 10 December 2026; this player has no campaign with a chosen nation since then.')}</p>
      </section>`;
  }

  private render(): void {
    const row = this.row;
    if (!row) return;
    const p = this.data;
    const name = p?.name ?? row.name;
    const initial = esc([...name.trim()][0]?.toLocaleUpperCase(LOCALE) ?? '?');
    const tag = p?.tag ?? this.tag;
    const body = p?.hidden
      ? `<p class="muted pl-hidden">${L('Bu oyuncu skorlarını gizliyor.', 'This player keeps their scores hidden.')}</p>`
      : p
      ? `<section class="pf-sec"><div class="pf-scores">${this.scores(p)}</div></section>
      ${this.flown(p)}`
      : this.error
        ? `<p class="login-err">${esc(this.error)}</p>${this.canRetry ? `<div class="pf-acts"><button type="button" class="mini" data-pf="retry">${L('Yeniden dene', 'Try again')}</button></div>` : ''}`
        : `<p class="muted">${L('Yükleniyor…', 'Loading…')}</p>`;
    this.el.innerHTML = `<div class="login-card pf-card" role="dialog" aria-modal="true" aria-label="${esc(`${L('Oyuncu profili', 'Player profile')}: ${name}`)}">${XM_LIGHTS}
      <div class="login-head"><b>${L('Oyuncu profili', 'Player profile')}</b><button type="button" class="icon" data-pf="close" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button></div>
      <div class="pf-hero">
        <span class="pf-av" aria-hidden="true">${initial}</span>
        <div class="pf-who"><b><span>${esc(name)}</span></b>${tag ? `<small class="pl-tag" title="${L('Oyuncunun etiketi: arkadaş eklemek için', 'Player tag: use it to add a friend')}">${tagText(tag)}</small>` : ''}${this.badges(p ?? row)}</div>
      </div>
      ${body}
      <div class="pl-acts">${this.acts()}</div>
    </div>`;
    this.focusClose();
  }
}
