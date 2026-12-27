// Anket penceresi (2026-12-25, kullanıcı isteği: genel temaya uygun, askeri görselli, etkileşimli). Soru: uçaksavar araçları ana
// oyuna şimdi mi gelsin, 2. nesil uçaklarla mı. Sahnede arkadan bir M42 (pollScene.ts): kule imleci izler, seçilen levhaya döner;
// oy verilince üç el ateş eder, levhaya damga vurulur ve sonuçlar dolan fişek şeritleriyle açılır. Kurallar net/shared.ts POLL.
//
// Oy vermenin tek şartı hesap: misafir levhayı seçebilir, düğmesi giriş penceresini açar, girince seçimi durur. Sonuç oy verince
// (ya da süre bitince) görünür. Oy POLL.locks anına dek değiştirilebilir; sonra levhalar kilitlenir, yalnız henüz oy vermemiş olan
// oy verebilir. Yeşil dolgu yalnız asıl düğmede.
//
// Uyarı şeridi (2026-12-26, kullanıcı): oyuncular 2. nesil jetleri hazır sanıp o seçeneğe yönelmişti. Sahnenin altında, oylama
// sürerken hep görünür; o seçenek seçilince koyulaşır. Aynı metin sonraki girişte herkese bir kez açılan pencerede de var (game.ts
// showPollNote); oylama artık kendiliğinden açılmaz, o pencerenin düğmesi açar.

import { ApiError, apiMessage } from '../net/api';
import { castVote, loadPoll, pollLocked, pollRunning, pollShares } from '../net/poll';
import { POLL, type PollChoice, type PollReply } from '../net/shared';
import { currentAccount } from '../persist';
import { sound } from '../audio/sound';
import { EARLY } from '../edition';
import { LANG, L } from '../i18n';
import { $, esc } from './dom';
import { PollScene } from './pollScene';

/** Halka nişangâh (menüdeki düğme ve pencerenin başlığı). */
export const POLL_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.2"/><circle cx="12" cy="12" r="4"/><path d="M12 1.8v6.4M12 15.8v6.4M1.8 12h6.4M15.8 12h6.4"/></svg>';

/** Uyarı üçgeni (oylamadaki şerit ve giriş penceresi). */
export const POLL_WARN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.6 21.6 20H2.4zM12 9.6v5M12 17v.4"/></svg>';

export const pollTitle = (): string => L('Uçaksavar araçları ne zaman gelsin?', 'When should the anti-aircraft vehicles arrive?');

const TEXT: Readonly<Record<PollChoice, () => { title: string; line: string }>> = {
  simdi: () => ({
    title: L('Hemen gelsin', 'Release them now'),
    line: L('29 araç ve 12 yeni top ana oyunun sıradaki güncellemesinde. 2. nesil uçaklar sonra gelir.', '29 vehicles and 12 new guns in the next main game update. 2nd-gen aircraft come later.'),
  }),
  nesil2: () => ({
    title: L('2. nesil uçaklarla gelsin', 'Bring them with 2nd-gen aircraft'),
    line: EARLY ? L('Hepsi süpersonik jetlerle birlikte tek büyük güncellemede. O güncelleme daha hazır değil.', 'Everything comes with the supersonic jets in one big update. That update is not ready yet.')
      : L('Hepsi süpersonik jetlerle birlikte tek büyük güncellemede. Jetler daha hazır değil.', 'Everything comes with the supersonic jets in one big update. The jets are not ready yet.'),
  }),
};

/**
 * 2. nesil jetler hazır değil: uyarının başı ve gerisi (pencerede ve bir kezlik bildirimde). Erken erişimde ABD'nin ilk yedi jeti var
 * (2026-12-27): orada güncellemenin hazır olmadığı yazar.
 */
export const pollNote = (): { head: string; text: string } => (EARLY ? {
  head: L('2. nesil güncellemesi henüz hazır değil.', 'The 2nd-gen update is not ready yet.'),
  text: L('Erken erişimdeki yedi jet onun yalnız ilk parçası; çok daha fazla yenilik olacak. Bu yüzden o seçenek kazanırsa uzun bir süre önemli bir güncelleme gelmeyecek.',
    'The seven jets in early access are only its first part; it brings far more, so if that option wins there will be no major update for a long time.'),
} : {
  head: L('2. nesil jetler henüz hazır değil.', 'The 2nd-gen jets are not ready yet.'),
  text: L('O güncellemede yalnız jetler değil, çok daha fazla yenilik olacak. Bu yüzden o seçenek kazanırsa uzun bir süre önemli bir güncelleme gelmeyecek.',
    'That update brings far more than jets, so if that option wins there will be no major update for a long time.'),
});

const DAY = 86_400_000;
/** O andan önceki son gün (oyuncunun kendi saatinde). */
export const dayBefore = (at: number): string => new Intl.DateTimeFormat(LANG === 'en' ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long' }).format(new Date(at - 1000));

/** Kalan süre: "5 gün kaldı", son günde saat, bitince "Oylama bitti". */
export function pollLeft(): string {
  const ms = POLL.ends - Date.now();
  if (ms <= 0) return L('Oylama bitti', 'Voting has ended');
  const h = Math.max(1, Math.ceil(ms / 3_600_000));
  if (h <= 24) return L(`${h} saat kaldı`, `${h} ${h === 1 ? 'hour' : 'hours'} left`);
  const d = Math.floor(ms / DAY);
  return L(`${d} gün kaldı`, `${d} ${d === 1 ? 'day' : 'days'} left`);
}

const pctText = (n: number): string => (LANG === 'en' ? `${n}%` : `%${n}`);
const votes = (n: number): string => L(`${n.toLocaleString('tr-TR')} oy`, `${n.toLocaleString('en-US')} ${n === 1 ? 'vote' : 'votes'}`);

export class PollBox {
  isOpen = false;
  /** Misafir: giriş penceresi (game.ts bağlar). */
  onLogin: (() => void) | null = null;
  /** Kapandı ya da oy verildi (ana menüdeki düğme yenilenir). */
  onChange: (() => void) | null = null;
  private readonly el: HTMLElement;
  private scene: PollScene | null = null;
  private view: PollReply | null = null;
  private pick: PollChoice | null = null;
  private busy = false;
  private error = '';
  /** Ateş sürerken sonuçlar bekler. */
  private firing = false;
  private readonly watch: ResizeObserver | null;

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'pollbox';
    this.el.className = 'ank hidden';
    ($('mainmenu') ?? document.body).after(this.el);
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.close();
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') this.choose(POLL.choices[e.key === 'ArrowLeft' ? 0 : 1], true);
      e.stopPropagation();
    });
    // Nişan: fare gezdikçe, telefonda parmak sürüklendikçe
    const move = (e: PointerEvent): void => this.scene?.aim(this.canAim(e) ? this.at(e) : null);
    this.el.addEventListener('pointermove', move);
    this.el.addEventListener('pointerdown', move);
    this.el.addEventListener('pointerleave', () => this.scene?.aim(null));
    for (const t of ['pointerup', 'pointercancel'] as const) this.el.addEventListener(t, (e) => { if (e.pointerType !== 'mouse') this.scene?.aim(null); });
    this.watch = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(() => this.relayout());
  }

  open(): void {
    if (this.isOpen) return;
    this.isOpen = true;
    this.error = '';
    this.busy = this.firing = false;
    this.pick = null;
    this.el.classList.remove('hidden');
    this.el.innerHTML = this.html();
    this.render();
    void sound.want(['aa_pom']);
    const scene = new PollScene(this.el.querySelector('.ank-bg')!, this.el.querySelector('.ank-fx')!);
    this.scene = scene;
    scene.start();
    void scene.load().then(() => {
      if (this.scene !== scene) return;
      scene.resize();
      this.el.querySelector('.ank-scene')?.classList.add('on');
      this.relock();
    }).catch(() => undefined);
    this.watch?.observe(this.el.querySelector('.ank-scene')!);
    this.el.querySelector<HTMLElement>('.ank-card')?.focus({ preventScroll: true });
    this.refresh();
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.watch?.disconnect();
    this.scene?.stop();
    this.scene = null;
    this.el.classList.add('hidden');
    this.el.innerHTML = '';
    this.onChange?.();
  }

  /** Durumu sunucudan al (açılışta ve hesap değişince). */
  refresh(): void {
    if (!this.isOpen) return;
    void loadPoll().then((r) => {
      if (!this.isOpen || this.busy) return;
      this.view = r;
      this.error = '';
      // Misafirken seçtiği levha girişten sonra da seçili; hesabın oyu varsa o
      if (r.mine && (!this.pick || pollLocked())) this.pick = r.mine;
      this.render();
      this.relock();
    }).catch((e: unknown) => {
      if (!this.isOpen) return;
      this.error = e instanceof ApiError ? e.message : apiMessage('');
      this.render();
    });
  }

  private canAim(e: PointerEvent): boolean {
    return !this.busy && !this.firing && e.target instanceof Element && !!e.target.closest('.ank-scene');
  }

  private at(e: PointerEvent): { x: number; y: number } {
    const b = this.el.querySelector('.ank-scene')!.getBoundingClientRect();
    return { x: e.clientX - b.left, y: e.clientY - b.top };
  }

  /** Levhanın resminin sahnedeki kutusu. */
  private boxOf(c: PollChoice): { x: number; y: number; w: number; h: number } | null {
    const s = this.el.querySelector('.ank-scene')?.getBoundingClientRect();
    const p = this.el.querySelector(`[data-ank="${c}"] .ank-pic`)?.getBoundingClientRect();
    return s && p ? { x: p.left - s.left, y: p.top - s.top, w: p.width, h: p.height } : null;
  }

  private relayout(): void {
    this.scene?.resize();
    this.relock();
  }

  private relock(): void {
    const box = this.pick ? this.boxOf(this.pick) : null;
    // Verilmiş oyda nişangâh kalkar (damga yerinde): yalnız henüz gönderilmemiş seçimde
    if (this.pick && box && pollRunning() && this.view?.mine !== this.pick) this.scene?.lock(this.pick === POLL.choices[0] ? 0 : 1, box);
    else this.scene?.lock(null);
  }

  /** Hesabın oyu kesinleşti: seçim değişmez. */
  private sealed(): boolean {
    return pollLocked() && !!currentAccount() && !!this.view?.mine;
  }

  private choose(c: PollChoice, focus = false): void {
    if (this.busy || this.firing || !pollRunning() || this.sealed()) return;
    this.pick = c;
    this.error = '';
    this.scene?.aim(null);
    this.render();
    this.relock();
    if (focus) this.el.querySelector<HTMLElement>(`[data-ank="${c}"]`)?.focus();
  }

  private onClick(e: MouseEvent): void {
    if (e.target === this.el) {
      this.close();
      return;
    }
    const act = (e.target as Element).closest<HTMLElement>('[data-ank]')?.dataset.ank;
    if (act === 'close') this.close();
    else if (act === 'login') this.onLogin?.();
    else if (act === 'retry') this.refresh();
    else if (act === 'vote') void this.vote();
    else if (act === 'simdi' || act === 'nesil2') this.choose(act);
  }

  private async vote(): Promise<void> {
    const c = this.pick;
    if (!c || this.busy || this.firing || this.view?.mine === c) return;
    this.busy = true;
    this.error = '';
    this.scene?.aim(null);
    this.render();
    let r: PollReply;
    try {
      r = await castVote(c);
    } catch (e) {
      this.busy = false;
      this.error = e instanceof ApiError ? e.message : apiMessage('');
      this.render();
      // Pencere açıkken oylar kesinleşti: hesabın gerçek oyu geri gelsin
      if (e instanceof ApiError && e.code === 'poll_locked') void loadPoll().then((v) => { if (this.isOpen) { this.view = v; this.pick = v.mine; this.render(); this.relock(); } }).catch(() => undefined);
      return;
    }
    if (!this.isOpen) return;
    this.busy = false;
    this.firing = true;
    const box = this.boxOf(c);
    const plate = this.el.querySelector<HTMLElement>(`[data-ank="${c}"]`);
    if (box) {
      await this.scene?.fire(c === POLL.choices[0] ? 0 : 1, box, (i) => {
        sound.play('aa_pom', 'ui', { gain: 0.55, rate: 0.98 + 0.03 * i });
        plate?.classList.remove('hit');
        void plate?.offsetWidth;
        plate?.classList.add('hit');
      });
    }
    this.firing = false;
    this.view = r;
    if (!this.isOpen) return;
    this.render(true);
    this.relock();
    this.onChange?.();
  }

  private html(): string {
    const plate = (c: PollChoice): string => {
      const t = TEXT[c]();
      return `<button type="button" class="ank-opt" data-ank="${c}" role="radio" aria-checked="false">
        <span class="ank-pic"><img src="${import.meta.env.BASE_URL}anket/${c === 'simdi' ? 'simdi' : 'nesil'}.webp" alt="" draggable="false"><span class="ank-stamp" aria-hidden="true"><b>${L('Oy verildi', 'Voted')}</b></span></span>
        <span class="ank-txt"><b>${t.title}</b><small>${t.line}</small>
          <span class="ank-res"><i class="ank-belt" aria-hidden="true"><i></i></i><em></em></span></span>
      </button>`;
    };
    return `<div class="ank-card" role="dialog" aria-modal="true" aria-labelledby="ank-h" tabindex="-1">
      <div class="ank-head">
        <div><h2 id="ank-h">${POLL_ICON}${pollTitle()}</h2><p class="ank-sub"></p></div>
        <button type="button" class="close" data-ank="close" title="${L('Kapat (Esc)', 'Close (Esc)')}" aria-label="${L('Kapat', 'Close')}">✕</button>
      </div>
      <div class="ank-scene">
        <canvas class="ank-bg" aria-hidden="true"></canvas>
        <div class="ank-opts" role="radiogroup" aria-labelledby="ank-h">${POLL.choices.map(plate).join('')}</div>
        <canvas class="ank-fx" aria-hidden="true"></canvas>
      </div>
      <p class="ank-note" role="note">${POLL_WARN}<span><b>${pollNote().head}</b> ${pollNote().text}</span></p>
      <div class="ank-foot"><p aria-live="polite"></p><span class="ank-btns"></span></div>
    </div>`;
  }

  /** Levhaların durumu, sonuçlar ve alt satır (sahne ve resimler yerinde kalır). */
  private render(reveal = false): void {
    const card = this.el.querySelector<HTMLElement>('.ank-card');
    if (!card) return;
    const v = this.view;
    const over = !pollRunning();
    const acc = currentAccount();
    const mine = acc ? v?.mine ?? null : null;
    const counts = (mine || over) && !this.firing ? v?.counts ?? null : null;
    const shares = counts ? pollShares(counts) : null;
    card.classList.toggle('res', !!shares);
    card.classList.toggle('over', over);
    card.querySelector('.ank-note')!.classList.toggle('on', this.pick === 'nesil2');
    card.querySelector('.ank-sub')!.textContent = over
      ? L('Oylama bitti. Katılan herkese teşekkürler.', 'Voting has ended. Thanks to everyone who took part.')
      : L(`Oy vermek için son gün ${dayBefore(POLL.ends)}, ${pollLeft()}.`, `Last day to vote: ${dayBefore(POLL.ends)}, ${pollLeft()}.`);
    POLL.choices.forEach((c, i) => {
      const b = card.querySelector<HTMLButtonElement>(`[data-ank="${c}"]`)!;
      b.classList.toggle('on', this.pick === c && !over);
      b.classList.toggle('mine', mine === c && !this.firing);
      b.classList.toggle('slam', mine === c && reveal);
      b.setAttribute('aria-checked', String(this.pick === c));
      b.disabled = over || this.busy || this.firing || this.sealed();
      if (!shares) return;
      const fill = b.querySelector<HTMLElement>('.ank-belt > i')!;
      const pct = b.querySelector('em')!;
      const rounds = shares[i] ? Math.max(1, Math.round(shares[i] / 5)) : 0;
      // Fişekler tek tek dolar: önce boş çizilir, sonraki karede hedefe
      if (reveal) {
        fill.style.setProperty('--n', '0');
        void fill.offsetWidth;
      }
      fill.style.setProperty('--n', String(rounds));
      fill.style.transitionTimingFunction = `steps(${Math.max(1, rounds)})`;
      pct.textContent = pctText(shares[i]);
      b.title = votes(counts![i]);
    });
    const say = card.querySelector('.ank-foot p')!;
    say.classList.toggle('err', !!this.error);
    const changed = !!this.pick && !!mine && this.pick !== mine;
    say.textContent = this.error
      || (over ? (v ? L(`Toplam ${votes(v.total)}.`, `${votes(v.total)} in total.`) : '')
        : this.firing || this.busy ? L('Ateş!', 'Fire!')
          : mine && !changed ? L(`Teşekkürler! Şu ana dek ${votes(v!.total)}. ${pollLocked() ? 'Verdiğin oy kesinleşti.' : `Verdiğin oyu ${dayBefore(POLL.locks)} sonuna dek değiştirebilirsin.`}`,
              `Thank you! ${votes(v!.total)} so far. ${pollLocked() ? 'Your vote is final.' : `You can change your vote until the end of ${dayBefore(POLL.locks)}.`}`)
            : !acc ? L('Oy vermek için bir hesabın olması yeterli. Hesap ücretsiz.', 'All you need to vote is an account. Accounts are free.')
              : pollLocked() && v ? L(`Şu ana dek ${votes(v.total)}. Verdiğin oyu sonradan değiştiremezsin.`, `${votes(v.total)} so far. You cannot change your vote afterwards.`)
              : !this.pick ? L('Bir seçeneğe nişan al, sonra oyunu ver.', 'Aim at one of the two, then cast your vote.')
                : v ? L(`Şu ana dek ${votes(v.total)}. Sonuçları oy verince görürsün.`, `${votes(v.total)} so far. You see the results once you vote.`) : '');
    const btn = (act: string, label: string, primary: boolean, off = false): string => `<button type="button"${primary ? ' class="primary"' : ''} data-ank="${act}"${off ? ' disabled' : ''}>${esc(label)}</button>`;
    card.querySelector('.ank-btns')!.innerHTML = this.error && !v ? btn('retry', L('Tekrar dene', 'Try again'), true)
      : over || (mine && !changed && !this.busy) ? btn('close', L('Tamam', 'OK'), false)
        : !acc ? btn('login', L('Giriş yap ve oy ver', 'Log in and vote'), true)
          : btn('vote', changed ? L('Oyumu değiştir', 'Change my vote') : L('Oyumu ver', 'Cast my vote'), true, !this.pick || this.busy || this.firing || !v);
  }
}
