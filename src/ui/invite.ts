// Discord daveti (2027-01-02, kullanıcı isteği): ana menüde arada bir açılan pencere. Sunucuya gelmek için dört neden ve davet bağlantısı.
// Oyun hesabı Discord'a bağlı oyuncuya hiç çıkmaz: pencere açılmadan sunucuya sorulur (GET /discord). Misafirin sunucuda olup olmadığı
// bilinemez; "Zaten oradayım" derse bir daha çıkmaz. Yeni oyuncuya (bu cihazda yarım saatten az oynamış), internetsizken ve aynı
// açılışta başka bir bildirim ya da tanıtım görene çıkmaz (game.ts inviteFrame). "Şimdi değil"den sonra 7, 14, sonra 30 günde bir;
// katıldıktan sonra hesabı bağlanmadıysa 30 gün sonra. Durum cihazda (`warsim.davet`).
// Resim: beş ülkenin avcıları birlikte uçuyor; zemin ayrı resim, altlarında yavaşça kayar.

import { L } from '../i18n';
import { OLD_SITE } from '../net/api';
import { currentAccount, discordStatus } from '../persist';
import { SOCIAL } from './social';

const KEY = 'warsim.davet';
const DAY = 24 * 3600 * 1000;
/** Yeni oyuncu: bu cihazda bu kadar oynamadan (sn) çıkmaz. */
const MIN_PLAY = 30 * 60;
/** Kapatınca kaç gün sonra yeniden (kaçıncı kapatma olduğuna göre; sonuncusu yinelenir). */
const AGAIN = [7, 14, 30];
/** Katıldıktan ya da hesabın bağlı olduğu görüldükten sonra yeniden bakılana dek geçen gün. */
const LONG = 30;
/** Oyuncu menüde bir şeye dokunduktan sonra bu kadar ms beklenir. */
const QUIET = 2500;

interface State {
  /** "Şimdi değil" sayısı. */
  n: number;
  /** Bundan önce çıkmaz (ms). */
  next: number;
  /** Bir daha hiç çıkmaz. */
  off?: boolean;
}

function load(): State {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? '') as Partial<State>;
    return { n: Number(s.n) || 0, next: Number(s.next) || 0, off: !!s.off };
  } catch {
    return { n: 0, next: 0 };
  }
}

// Simgeler sunucunun kendi simgeleriyle aynı çizimde (koyu kenar, sol yarı ışıkta)
const G = ['#a6d0bb', '#6fa78c'];
const A = ['#f3cd74', '#d39a35'];
const K = '#1f2527';
const jet = (x: number, y: number, s: number, [l, d]: string[]): string => {
  const h = (k: number): string => `M0,-12 L${2.6 * k},-3 L${11.5 * k},4.4 L${11.5 * k},7.6 L${2.6 * k},5 L${2.2 * k},8 L${5.6 * k},11.4 L${5.6 * k},13.2 L0,12 Z`;
  return `<g transform="translate(${x} ${y}) scale(${s})"><path d="${h(1)}${h(-1)}" fill="none" stroke="${K}" stroke-width="3.2" stroke-linejoin="round"/><path d="${h(-1)}" fill="${l}"/><path d="${h(1)}" fill="${d}"/></g>`;
};
const icon = (body: string): string => `<svg viewBox="0 0 128 128" aria-hidden="true">${body}</svg>`;
const flat = (body: string): string => `<g stroke="${K}" stroke-width="5" stroke-linejoin="round" paint-order="stroke">${body}</g>`;
const DEFS = `<svg width="0" height="0" aria-hidden="true"><defs>
  <linearGradient id="dcv-g"><stop offset=".5" stop-color="${G[0]}"/><stop offset=".5" stop-color="${G[1]}"/></linearGradient>
  <linearGradient id="dcv-a"><stop offset=".5" stop-color="${A[0]}"/><stop offset=".5" stop-color="${A[1]}"/></linearGradient></defs></svg>`;
const ICONS = {
  pair: icon(jet(46, 46, 3.1, A) + jet(88, 84, 3.1, G)),
  card: icon(flat(`<path d="M14 24h100l8 8v64l-8 8H14l-8-8V32z" fill="url(#dcv-g)"/><path d="M16 36h42v56H16zM68 42h44v10H68zM68 61h44v8H68zM68 78h30v8H68z" fill="${K}" stroke="none"/>`) + jet(37, 64, 1.75, A)),
  idea: icon(flat(`<path d="M64 8c24 0 40 17 40 38 0 16-9 24-16 34l-4 8H44l-4-8c-7-10-16-18-16-34C24 25 40 8 64 8z" fill="url(#dcv-a)"/><path d="M46 92h36v10H46z" fill="${G[0]}"/><path d="M50 106h28l-6 12H56z" fill="${G[1]}"/>`)),
  clip: icon(flat(`<path d="M14 20h100l8 8v72l-8 8H14l-8-8V28z" fill="url(#dcv-g)"/><path d="M18 32h92v64H18z" fill="${K}" stroke="none"/><path d="M50 43l34 21-34 21z" fill="${A[0]}" stroke="none"/><path d="M50 64h34L50 85z" fill="${A[1]}" stroke="none"/>`)),
};

export class DiscordInvite {
  private el: HTMLElement | null = null;
  private readonly state = load();
  private asking = false;
  /** Bu açılışta çıktı ya da sunucu yanıt vermedi: yeniden denenmez. */
  private done = false;
  /** Bağlı olmadığı bu açılışta öğrenilen hesap (pencere o an açılamadıysa yeniden sorulmaz). */
  private unlinked: string | null = null;
  private touched = 0;
  private readonly keys = (e: KeyboardEvent): void => {
    // Oyunun kısayolları çalışmasın; sekme ve Enter pencerede kalır (tarayıcının kendi davranışı)
    e.stopImmediatePropagation();
    if (e.code !== 'Escape') return;
    e.preventDefault();
    this.later();
  };

  /** link: hesabı açık oyuncu "Zaten oradayım" dedi: Profil'de bağlama kodu açılır. */
  constructor(private readonly link: () => void) {
    const mark = (): void => { this.touched = performance.now(); };
    for (const ev of ['pointerdown', 'keydown', 'wheel']) window.addEventListener(ev, mark, { capture: true, passive: true });
  }

  get isOpen(): boolean {
    return !!this.el;
  }

  /** Sırası geldi mi. played: bu cihazda harekâtta geçen gerçek süre (sn). */
  due(played: number): boolean {
    return !OLD_SITE && !this.el && !this.asking && !this.done && !this.state.off && played >= MIN_PLAY && Date.now() >= this.state.next
      && navigator.onLine && performance.now() - this.touched > QUIET;
  }

  /** Hesap Discord'a bağlı değilse pencereyi açar. free: yanıt gelince menü hâlâ boş mu. */
  async offer(free: () => boolean): Promise<void> {
    this.asking = true;
    try {
      const acc = currentAccount();
      if (acc && this.unlinked !== acc.key) {
        if (await discordStatus()) return this.rest(LONG);
        this.unlinked = acc.key;
      }
      const imgs = await this.images();
      if (free() && currentAccount()?.key === acc?.key) this.show(imgs);
    } catch {
      this.done = true;
    } finally {
      this.asking = false;
    }
  }

  /** Yalnız geliştirmede: adreste ?davet varsa kurallara bakmadan açılır (görünüşünü denemek için). */
  async preview(): Promise<void> {
    if (!import.meta.env.DEV || this.done || this.asking || !new URLSearchParams(location.search).has('davet')) return;
    this.asking = true;
    this.show(await this.images());
    this.asking = false;
  }

  private async images(): Promise<HTMLImageElement[]> {
    const imgs = ['zemin', 'kol'].map((n) => Object.assign(new Image(), { src: `${import.meta.env.BASE_URL}davet/${n}.webp` }));
    await Promise.all(imgs.map((i) => i.decode()));
    return imgs;
  }

  /** "Şimdi değil", Esc, geri tuşu ya da boşluğa dokunuş. */
  later(): void {
    this.rest(AGAIN[Math.min(this.state.n, AGAIN.length - 1)]);
    this.state.n++;
    this.save();
    this.close();
  }

  private rest(days: number): void {
    this.state.next = Date.now() + days * DAY;
    this.save();
  }

  private save(): void {
    try {
      localStorage.setItem(KEY, JSON.stringify(this.state));
    } catch {
      /* gizli pencere: yalnız bu oturumda */
    }
  }

  private close(): void {
    window.removeEventListener('keydown', this.keys, true);
    this.el?.remove();
    this.el = null;
  }

  private show(imgs: HTMLImageElement[]): void {
    this.done = true;
    const dc = SOCIAL.find((s) => s.name === 'Discord')!;
    const mark = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${dc.path}"/></svg>`;
    const row = (ic: string, head: string, text: string): string => `<li>${ic}<span><b>${head}</b>${text}</span></li>`;
    const el = document.createElement('div');
    el.className = 'dcv';
    el.innerHTML = `${DEFS}<div class="dcv-card" role="dialog" aria-modal="true" aria-labelledby="dcv-h" tabindex="-1">
      <div class="dcv-art"><span class="dcv-plate"><span>${mark}<span><b>WarSimBox</b><small>${dc.url.replace('https://', '')}</small></span></span></span></div>
      <div class="dcv-text">
        <h2 id="dcv-h">${L('Discord sunucumuza katıl', 'Join our Discord server')}</h2>
        <p>${L('Beş ülkenin pilotları aynı yerde: rakibin de, takım arkadaşın da, oyunu yapanlar da orada.', 'Pilots of all five nations in one place: your rivals, your wingmen and the people who make the game.')}</p>
        <ul>
          ${row(ICONS.pair, L('Birlikte oyna', 'Play together'), L('Oyuncu ara, ses odası aç, aynı harekâtta karşılaşın.', 'Find players, open a voice room, meet in the same campaign.'))}
          ${row(ICONS.card, L('Pilot kartını göster', 'Show your pilot card'), L('Sohbete /profil yaz: rozetlerin, skorların, gözde uçağın.', 'Type /profile in the chat: your badges, scores and top aircraft.'))}
          ${row(ICONS.idea, L('Oyunu sen de yönlendir', 'Help shape the game'), L('Hata ve önerini yaz, durumunu aynı kanalda izle.', 'Report bugs, suggest ideas and see what happens to them.'))}
          ${row(ICONS.clip, L('En güzel anlarını paylaş', 'Share your best moments'), L('Klip ve görüntü kanalı, bir de Türkçe sohbet kanalı var.', 'There is a channel just for clips and screenshots.'))}
        </ul>
      </div>
      <div class="dcv-foot">
        <button type="button" class="dcv-in" data-act="in" title="${currentAccount() ? L('Oyun hesabını Discord’a bağla; bu davet bir daha çıkmaz', 'Link your game account to Discord; this invitation will not show again') : L('Bu davet bir daha çıkmaz', 'This invitation will not show again')}">${L('Zaten oradayım', 'I’m already there')}</button>
        <button type="button" data-act="later">${L('Şimdi değil', 'Not now')}</button>
        <a class="dcv-go" href="${dc.url}" target="_blank" rel="noopener" data-act="go">${mark}${L('Sunucuya katıl', 'Join the server')}</a>
      </div>
    </div>`;
    const [ground, planes] = imgs;
    ground.className = 'dcv-ground';
    planes.className = 'dcv-planes';
    for (const i of imgs) {
      i.alt = '';
      i.draggable = false;
    }
    el.querySelector('.dcv-art')!.prepend(ground, planes);
    // Dokunuş ve tekerlek arkadaki menüye geçmesin
    for (const ev of ['pointerdown', 'pointermove', 'pointerup', 'touchstart', 'touchmove', 'wheel']) el.addEventListener(ev, (e) => e.stopPropagation(), { passive: true });
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      if (e.target === el) return this.later();
      const act = (e.target as HTMLElement).closest<HTMLElement>('[data-act]')?.dataset.act;
      if (act === 'later') this.later();
      else if (act === 'go') {
        // Bağlantıyı tarayıcı açar; hesabını bağlamazsa bir ay sonra yeniden sorulur
        this.rest(LONG);
        this.close();
      } else if (act === 'in') {
        if (currentAccount()) {
          this.rest(LONG);
          this.close();
          this.link();
        } else {
          this.state.off = true;
          this.save();
          this.close();
        }
      }
    });
    document.body.appendChild(el);
    window.addEventListener('keydown', this.keys, true);
    this.el = el;
    el.querySelector<HTMLElement>('.dcv-card')!.focus({ preventScroll: true });
  }
}
