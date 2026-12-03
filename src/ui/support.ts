// Destekçi paketi penceresi (2026-11-21; çelik görünüm, ana menünün ve profilin üstünde açılır). Üç seviye yan yana
// karşılaştırılır. 2026-12-02'den beri aylık abonelik (3, 7, 10 $ / ay; birikme yok): oyuncu seviyeyi seçer, sunucu Polar'da o
// seviyenin aylık ürünüyle ödeme oturumu açar, ödeme Polar'ın gömülü sayfasında oyunun üstünde yapılır (embed): kart alanları
// Polar'ın çerçevesinde kalır, kart bilgisi oyuna ve sunucuya gelmez. Başka seviyeye geçince yeni abonelik o gün başlar, eskisi
// hemen biter. Ödeme bitince Polar sunucuya bildirir (worker supportWebhook); pencere kapanır, hesap yenilenir, abonelik gelince
// teşekkür penceresi açılır (yeni sekmede ödenirse sekmeye dönünce). Aboneliği yönet (iptal, kart) Polar'ın müşteri sayfasında.
// Kurucu destekçinin (eski tek seferlik paket) seviyesi kalıcı. Rozetler sende olmadan gösterilmez: yerlerinde kilitli işaret durur.
// Google Play uygulamasında (Play kuralı) ve eski adreste gösterilmez (SUPPORT_ON).

import type { Game } from '../game';
import { L, LANG, LOCALE } from '../i18n';
import { api, OLD_SITE } from '../net/api';
import { EARLY_ACCESS_TIER, LEVEL_PRICES, REFUND_DAYS, REFUND_PLAY_SEC, earlyAccess, extraSlots, slotsFor } from '../net/shared';
import { type Account, accountTier, currentAccount, founderTier, refreshSession } from '../persist';
import { IN_PLAY_APP } from '../platform';
import { EARLY } from '../edition';
import { legalUrl } from '../yasal/liste';
import { badgeName, badgeSvg } from './badges';
import { esc } from './dom';

/**
 * Polar hesabı ödeme almaya açık mı. 2026-11-24: Polar onayladı, canlıda 1 $ ödeme ve bildirim denendi; paket herkese açık.
 * Kayıt yeri kuralı (3 yer) paketten bağımsız olarak geçerli.
 */
const PAYMENTS_LIVE = true;

/**
 * Herkese açılmadan canlıda deneme (2026-11-24, Polar onaylandı): adrese `?destek=1` eklenen tarayıcıda paket görünür ve
 * bu tarayıcıda kalır (`warsim.destekTest`); `?destek=0` kapatır. Oyunculara bağlantı verilmez.
 */
function supportTest(): boolean {
  try {
    const q = new URLSearchParams(location.search).get('destek');
    if (q === '1') localStorage.setItem('warsim.destekTest', '1');
    if (q === '0') localStorage.removeItem('warsim.destekTest');
    return localStorage.getItem('warsim.destekTest') === '1';
  } catch {
    return false;
  }
}

/** Destekçi paketi bu sürümde gösterilir mi (erken erişimde yok: oraya yalnız 3. seviye girer, ödeme ana oyunda). */
export const SUPPORT_ON = (PAYMENTS_LIVE || supportTest()) && !IN_PLAY_APP && !OLD_SITE && !EARLY;

/** Polar'ın ödeme sayfası adresleri (gömülü pencerenin mesajları yalnız buradan kabul edilir). */
const POLAR_ORIGINS = ['https://polar.sh', 'https://sandbox.polar.sh'];

/** Ödeme sayfası açıldıktan sonra sekmeye dönülünce bu süre içinde rozet beklenir. */
const WAIT_MS = 2 * 3600 * 1000;

/** Süren aboneliğin seviyesi (yoksa ya da süresi dolduysa 0). */
function liveSubLevel(acc: Account | null): number {
  const sub = acc?.sub;
  return sub && sub.until > Date.now() ? sub.level : 0;
}

/** Hesabın destek durumunun özeti: ödemeden sonra değişince yeni abonelik gelmiş demektir. */
function supportKey(): string {
  const acc = currentAccount();
  return `${accountTier(acc)}:${acc?.sub?.level ?? 0}:${acc?.sub?.end ?? 0}:${acc?.sub?.until ?? 0}`;
}

/** Gün ve ay (ör. 2 Ocak). */
const day = (t: number) => new Date(t).toLocaleDateString(LOCALE, { day: 'numeric', month: 'long' });

/** Sunucunun iptal yanıtı (worker supportCancel). */
interface CancelInfo {
  refund: boolean;
  amount: number;
  level: number;
  until: number;
  why: 'no_order' | 'free' | 'days' | 'play' | null;
}

const dollars = (cents: number) => `${(cents / 100).toLocaleString(LANG === 'en' ? 'en-US' : 'tr-TR', { maximumFractionDigits: 2 })} $`;

/** Kilitli rozet: ödemeden önce rozetin yerinde durur. */
const LOCK = `<svg class="sbadge sp-lock" viewBox="0 0 64 64" aria-hidden="true"><polygon points="32,4 56,18 56,46 32,60 8,46 8,18" fill="#26302c" stroke="#56635d" stroke-width="2"/>
  <path d="M24 30v-5a8 8 0 0 1 16 0v5" fill="none" stroke="#8d9b94" stroke-width="4"/><rect x="20" y="29" width="24" height="17" rx="3" fill="#8d9b94"/><circle cx="32" cy="37" r="2.6" fill="#26302c"/></svg>`;

/** Üst çubuktaki düğmenin simgesi: madalya (rozeti yoksa). */
export const SUPPORT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 2.5l4 6 4-6"/><circle cx="12" cy="14.5" r="6"/><path d="M12 11.6l.9 1.9 2 .2-1.5 1.4.4 2-1.8-1-1.8 1 .4-2-1.5-1.4 2-.2z"/></svg>';

export class SupportBox {
  /** Seçili seviye (1–3; 0: seçilebilecek seviye yok). */
  private level = 3;
  private busy = false;
  private error = '';
  /** Ödeme ya da abonelik sayfası açılamadı (açılır pencere engeli): bağlantı gösterilir. */
  private link = '';
  /** Ödeme sayfasının açıldığı an ve o andaki seviye durumu: sekmeye dönünce yeni seviye beklenir. */
  private pendingAt = 0;
  private before = '';
  private beforeTier = 0;
  private polling = false;
  /** Aboneliği yönet sayfasının açıldığı an: sekmeye dönünce hesap yenilenir (iptal, iptali geri alma). */
  private manageAt = 0;

  constructor(private readonly game: Game) {
    const back = () => {
      void this.checkReturn();
      if (this.manageAt && Date.now() - this.manageAt < WAIT_MS) void refreshSession().then(() => this.refreshViews());
    };
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') back();
    });
    window.addEventListener('focus', back);
  }

  /** Seviyenin sütunu seçilebilir mi: kurucu seviyesi ve altı kalıcı, süren aboneliğin seviyesi zaten sende. */
  private selectable(t: number): boolean {
    const acc = currentAccount();
    return t > founderTier(acc) && t !== liveSubLevel(acc);
  }

  /** level: önceden seçili seviye (erken erişim penceresinden 3, biten aboneliği yenilerken onun seviyesi). */
  open(level?: number): void {
    if (!SUPPORT_ON) return;
    const tier = accountTier();
    const pick = [level, Math.min(3, tier + 1), this.level, 3, 2, 1].find((t) => t && this.selectable(t));
    this.level = pick ?? 0;
    this.error = '';
    this.link = '';
    // Arkadaki yazı alanı (komutan adı) odakta kalırsa Esc oraya gider, pencere kapanmaz
    (document.activeElement as HTMLElement | null)?.blur?.();
    this.game.modals.openSupport();
  }

  title(): string {
    return L('Destekçi paketi', 'Supporter pack');
  }

  body(): string {
    const acc = currentAccount();
    const f = founderTier(acc);
    const sub = acc?.sub;
    const subLv = liveSubLevel(acc);
    const yes = '<span class="sp-yes" aria-label="✓">✓</span>';
    const no = '<span class="sp-no" aria-label="–">–</span>';
    if (this.level && !this.selectable(this.level)) this.level = 0;
    // Seviyeleri karşılaştıran tablo: sütun başına seviye, satır başına ne kazandırdığı. Kurucu seviyesi ve altı "Kalıcı", süren
    // abonelik "Aboneliğin"; öteki sütunlar seçilir (üstü yükseltme, altı düşürme)
    const cols = [1, 2, 3];
    const have = (t: number) => t <= f || t === subLv;
    const head = cols.map((t) => {
      const mine = have(t);
      const sel = !mine && this.level === t;
      const tag = t <= f ? L('Kalıcı', 'For good') : t === subLv ? L('Aboneliğin', 'Your plan') : '';
      return `<th class="${mine ? 'have' : ''}${sel ? ' sel' : ''}${t === EARLY_ACCESS_TIER ? ' top' : ''}"><button type="button" data-act="sp" data-v="lvl" data-l="${t}" ${mine ? 'disabled' : ''}>
        ${t <= Math.max(f, subLv) ? badgeSvg(t, '2.2em', t <= f) : LOCK}<span class="sp-lv">${L(`${t}. seviye`, `Level ${t}`)}</span>
        <span class="sp-price">${dollars(LEVEL_PRICES[t - 1])} <small>${L('/ ay', '/ month')}</small></span>${tag ? `<span class="sp-tag">${tag}</span>` : ''}</button></th>`;
    }).join('');
    const row = (label: string, cell: (t: number) => string) =>
      `<tr><td class="sp-what">${label}</td>${cols.map((t) => `<td class="${have(t) ? 'have' : ''}${!have(t) && this.level === t ? ' sel' : ''}">${cell(t)}</td>`).join('')}</tr>`;
    const table = `<table class="sp-cmp"><thead><tr><th class="sp-what"></th>${head}</tr></thead><tbody>
      ${row(L('Özel rozet', 'Special badge'), (t) => (t <= Math.max(f, subLv) ? `<b>${badgeName(t)}</b>` : yes))}
      ${row(L('Kayıt yeri', 'Save slots'), (t) => `<b>${slotsFor(t)}</b>${extraSlots(t) ? ` <small>(+${extraSlots(t)})</small>` : ''}`)}
      ${row(L('Geri bildirimden katkı puanı', 'Contribution points from feedback'), (t) => `<b>${L(`+%${50 * t}`, `+${50 * t}%`)}</b>`)}
      ${row(L('Tanıtım arası', 'Promo breaks'), (t) => (t >= 3 ? `<b>${L('Yok', 'None')}</b>` : t === 2 ? `<b>${L('45 dk', '45 min')}</b> <small>${L('hemen kapat', 'skip now')}</small>` : `<b>${L('30 dk', '30 min')}</b> <small>${L('hemen kapat', 'skip now')}</small>`))}
      ${row(L('Erken erişim sunucusu: yapım aşamasındaki harita ve özellikler', 'Early access server: maps and features in development'), (t) => (t >= EARLY_ACCESS_TIER ? yes : no))}
      ${row('Basic sandbox mode',
        (t) => (t >= EARLY_ACCESS_TIER ? `<span class="sp-now">${L('Erken erişimde', 'In early access')}</span>` : t === 2 ? `<span class="sp-soon">${L('Yakında', 'Upcoming')}</span>` : no))}
    </tbody></table>`;
    // Durum: kurucu seviyesi, süren aboneliğin yenilenme ya da bitiş günü (Aboneliği yönet), biten abonelik
    const lines: string[] = [];
    if (f) lines.push(L(`<b>Kurucu destekçisin:</b> ${f}. seviye kalıcı olarak sende. Teşekkür ederiz!`, `<b>You are a founding supporter:</b> level ${f} is yours for good. Thank you!`));
    if (sub && subLv) {
      lines.push(sub.renews
        ? L(`<b>${sub.level}. seviye</b> aboneliğin ${day(sub.end)} tarihinde kendiliğinden yenilenir.`, `Your <b>level ${sub.level}</b> subscription renews on ${day(sub.end)}.`)
        : L(`<b>${sub.level}. seviye</b> aboneliğin ${day(sub.until)} tarihinde biter; yenilenmeyecek.`, `Your <b>level ${sub.level}</b> subscription ends on ${day(sub.until)} and will not renew.`));
    } else if (sub) lines.push(L(`${sub.level}. seviye aboneliğin ${day(sub.until)} tarihinde bitti.`, `Your level ${sub.level} subscription ended on ${day(sub.until)}.`));
    if (!lines.length) lines.push(`<span class="muted">${L('Aylık abonelik: her ay kendiliğinden yenilenir, istediğin zaman iptal edebilirsin.', 'A monthly subscription: it renews every month, and you can cancel any time.')}</span>`);
    const manage = acc && sub && navigator.onLine ? `<button class="mini" data-act="sp" data-v="manage" ${this.busy ? 'disabled' : ''}>${L('Aboneliği yönet', 'Manage subscription')}</button>` : '';
    const cancel = acc && sub && subLv && sub.renews && navigator.onLine ? `<button class="mini" data-act="sp" data-v="cancel" ${this.busy ? 'disabled' : ''}>${L('Aboneliği iptal et', 'Cancel subscription')}</button>` : '';
    const status = `<div class="sp-sub"><p>${lines.join('<br>')}</p>${cancel}${manage}</div>`;
    let action: string;
    const lv = this.level;
    if (!acc) {
      action = `<p>${L('Seviye hesabına eklenir: önce giriş yap ya da hesap aç.', 'The level goes to your account: log in or create an account first.')}</p>
        <div class="btn-row"><button class="primary" data-act="sp" data-v="login">${L('Giriş yap', 'Log in')}</button></div>`;
    } else if (!navigator.onLine) {
      action = `<p class="muted">${L('Ödeme için internet gerekiyor.', 'Paying needs an internet connection.')}</p>`;
    } else if (!lv) {
      action = accountTier(acc) >= 3 ? `<p class="sp-next">${L('En yüksek seviye sende. Katkın için teşekkür ederiz!', 'You have the top level. Thank you for your support!')}</p>` : '';
    } else {
      const label = !subLv
        ? L(`${lv}. seviyeye abone ol · ${dollars(LEVEL_PRICES[lv - 1])} / ay`, `Subscribe to level ${lv} · ${dollars(LEVEL_PRICES[lv - 1])} / month`)
        : lv > subLv
          ? L(`${lv}. seviyeye yükselt · ${dollars(LEVEL_PRICES[lv - 1])} / ay`, `Upgrade to level ${lv} · ${dollars(LEVEL_PRICES[lv - 1])} / month`)
          : L(`${lv}. seviyeye geç · ${dollars(LEVEL_PRICES[lv - 1])} / ay`, `Switch to level ${lv} · ${dollars(LEVEL_PRICES[lv - 1])} / month`);
      action = `${this.error ? `<p class="login-err">${esc(this.error)}</p>` : ''}
        ${this.link ? `<p><a class="sp-open" href="${esc(this.link)}" target="_blank" rel="noopener">${L('Sayfayı aç', 'Open the page')}</a></p>` : ''}
        ${subLv ? `<p class="sp-swap">${L(`Yeni abonelik ödeme günü başlar ve 1 ay sürer. Şu anki ${subLv}. seviye aboneliğin hemen biter; kalan günleri aktarılmaz.`, `The new subscription starts on the day you pay and runs for a month. Your current level ${subLv} subscription ends right away; its remaining days do not carry over.`)}</p>` : ''}
        ${this.waiting() ? `<p class="sp-wait">${L('Ödemeyi bitirdiysen seviyen birkaç saniye içinde gelir.', 'If you have finished paying, your level arrives in a few seconds.')}
          <button class="link" data-act="sp" data-v="check">${L('Şimdi bak', 'Check now')}</button></p>` : ''}
        <div class="btn-row"><button class="primary" data-act="sp" data-v="buy" ${this.busy ? 'disabled' : ''}>${this.busy ? L('Sayfa açılıyor…', 'Opening the page…') : label}</button></div>`;
    }
    return `<div class="sp">
      <p class="sp-lead">${L(
        'Destekçi paketi WarSimBox’ın gelişmesine katkı olur; katkın için şimdiden teşekkür ederiz! Aboneliğin sürdükçe hesabına sana özel bir rozet ve seviyesine göre ayrıcalıklar eklenir; rozetin profilinde ve skor tablosunda görünür.',
        'The supporter pack helps WarSimBox grow, and we thank you for it! While your subscription runs, your account gets a special badge and perks by level; your badge shows in your profile and on the leaderboard.',
      )}</p>
      ${table}
      ${status}
      ${action}
      <p class="sp-fine">${L(
        `Aylık abonelik her ay kendiliğinden yenilenir; istediğin zaman Aboneliği iptal et ile iptal edebilirsin. Abonelik bitince ayrıcalıklar kalkar; fazladan kayıt yerlerindeki kayıtların silinmez, yüklenir ama üstüne kaydedilmez. Ödeme Polar’ın güvenli ödeme penceresinde yapılır; kart bilgilerin oyuna ve sunucumuza hiç gelmez. Satıcı Polar’dır; ülkene göre vergi ekleyebilir, son tutar ödeme sayfasında görünür. İptal ettiğinde son ödemenin üstünden 7 gün geçmemişse ve o zamandan beri toplam 2 saatten az oynadıysan o ödeme iade edilir ve abonelik hemen biter; yoksa iade yok, abonelik dönem sonuna kadar sürüp biter. Seviye değiştirince biten eski aboneliğe iade yok. <a href="${legalUrl('support', false)}" target="_blank" rel="noopener">Destekçi paketi koşulları</a> · <a href="${legalUrl('privacy', false)}" target="_blank" rel="noopener">Gizlilik</a>`,
        `The monthly subscription renews every month; you can cancel any time with Cancel subscription. When it ends, the perks go; the saves in your extra slots are not deleted, and you can load them but not overwrite them. You pay in Polar’s secure payment window; your card details never reach the game or our server. Polar is the seller and may add tax depending on your country; the final amount is shown on the payment page. When you cancel, if no more than 7 days have passed since your last payment and you have played less than 2 hours in total since then, that payment is refunded and the subscription ends right away; otherwise there is no refund, and the subscription runs to the end of the period and ends. A subscription that ends because you change level is not refunded. <a href="${legalUrl('support', true)}" target="_blank" rel="noopener">Supporter pack terms</a> · <a href="${legalUrl('privacy', true)}" target="_blank" rel="noopener">Privacy</a>`,
      )}</p>
    </div>`;
  }

  private waiting(): boolean {
    return !!this.pendingAt && Date.now() - this.pendingAt < WAIT_MS;
  }

  /** Pencerenin düğmesi (data-act="sp"). */
  act(b: HTMLElement): void {
    switch (b.dataset.v) {
      case 'lvl':
        this.level = Number(b.dataset.l) || 3;
        this.link = '';
        this.error = '';
        this.game.modals.rerender('support');
        return;
      case 'login':
        this.game.modals.close();
        this.game.login.open((a, created) => {
          if (this.game.mode === 'menu') this.game.menu.loggedIn(a, created);
          this.open();
        });
        return;
      case 'buy':
        void this.buy();
        return;
      case 'manage':
        void this.manage();
        return;
      case 'cancel':
        void this.cancel();
        return;
      case 'check':
        void this.checkReturn(true);
        return;
    }
  }

  private async buy(): Promise<void> {
    if (this.busy || !currentAccount() || !this.level) return;
    this.busy = true;
    this.error = '';
    this.link = '';
    this.game.modals.rerender('support');
    try {
      const r = await api<{ url: string }>('POST', '/support/checkout', { level: this.level, lang: LANG });
      if (!/^https:\/\//.test(r.url)) throw new Error(L('Ödeme sayfası açılamadı', 'Could not open the payment page'));
      this.pendingAt = Date.now();
      this.before = supportKey();
      this.beforeTier = accountTier();
      this.embed(r.url);
    } catch (e) {
      this.error = (e as Error).message;
    }
    this.busy = false;
    this.game.modals.rerender('support');
  }

  /**
   * Aboneliği yönet: Polar'ın müşteri sayfası yeni sekmede (iptal, iptali geri alma, kart, faturalar). Sekme tıklama anında
   * açılır (açılır pencere engeli), adres sunucudan gelince oraya gider; sekmeye dönünce hesap yenilenir.
   */
  private async manage(): Promise<void> {
    if (this.busy || !currentAccount()) return;
    const w = window.open('', '_blank');
    this.busy = true;
    this.error = '';
    this.link = '';
    this.game.modals.rerender('support');
    try {
      const r = await api<{ url: string }>('POST', '/support/portal', {});
      if (!/^https:\/\//.test(r.url)) throw new Error(L('Abonelik sayfası açılamadı', 'Could not open the subscription page'));
      this.manageAt = Date.now();
      if (w) {
        w.opener = null;
        w.location.href = r.url;
      } else this.link = r.url;
    } catch (e) {
      w?.close();
      this.error = (e as Error).message;
    }
    this.busy = false;
    this.game.modals.rerender('support');
  }

  /**
   * Aboneliği iptal et (2026-12-02): sunucu önce ne olacağını söyler (iade koşulları: son ödemeden beri 7 gün ve 2 saat
   * oynama), oyuncu onaylarsa iptal eder. Koşullar uyuyorsa ödeme iade edilir ve abonelik hemen biter; uymuyorsa iade yok,
   * abonelik dönem sonunda biter.
   */
  private async cancel(): Promise<void> {
    if (this.busy || !currentAccount()) return;
    this.busy = true;
    this.error = '';
    this.game.modals.rerender('support');
    let info: CancelInfo;
    try {
      info = await api<CancelInfo>('POST', '/support/cancel', {});
    } catch (e) {
      this.busy = false;
      this.error = (e as Error).message;
      this.game.modals.rerender('support');
      return;
    }
    this.busy = false;
    const back = () => this.game.modals.openSupport();
    const why = info.why === 'free'
      ? L('bu dönem için ödeme yapılmadı', 'nothing was paid for this period')
      : info.why === 'no_order'
      ? L('son ödemenin kaydı henüz gelmedi; birkaç dakika sonra yeniden dene ya da bize yaz', 'your last payment has not been recorded yet; try again in a few minutes or write to us')
      : info.why === 'play'
      ? L(`son ödemenden beri ${REFUND_PLAY_SEC / 3600} saatten fazla oynadın`, `you have played more than ${REFUND_PLAY_SEC / 3600} hours since your last payment`)
      : L(`son ödemenin üstünden ${REFUND_DAYS} gün geçti`, `more than ${REFUND_DAYS} days have passed since your last payment`);
    const body = info.refund
      ? `<p>${L(
        `Son ödemen <b>${REFUND_DAYS} gün</b> içinde ve o zamandan beri <b>${REFUND_PLAY_SEC / 3600} saatten az</b> oynadın: iptal edersen bu ödeme (${dollars(info.amount)}) iade edilir ve <b>${info.level}. seviye</b> aboneliğin <b>hemen</b> biter.`,
        `Your last payment was within <b>${REFUND_DAYS} days</b> and you have played <b>less than ${REFUND_PLAY_SEC / 3600} hours</b> since: if you cancel, this payment (${dollars(info.amount)}) is refunded and your <b>level ${info.level}</b> subscription ends <b>right away</b>.`,
      )}</p><p class="muted">${L('İade kartına birkaç iş günü içinde yansır.', 'The refund reaches your card within a few business days.')}</p>`
      : `<p>${L(
        `İade yok: ${why}. İptal edersen bir daha ücret alınmaz; <b>${info.level}. seviye</b> aboneliğin <b>${day(info.until)}</b> tarihine kadar sürer, sonra biter.`,
        `No refund: ${why}. If you cancel, you are not charged again; your <b>level ${info.level}</b> subscription runs until <b>${day(info.until)}</b>, then ends.`,
      )}</p>`;
    this.game.modals.openNotice(L('Aboneliği iptal et', 'Cancel subscription'), `${body}<p class="muted">${L('Fazladan yerlerdeki kayıtların silinmez: eski yer olarak kalır, yüklenir ama üstüne kaydedilmez.', 'The saves in your extra slots are not deleted: they stay as old slots that you can load but not overwrite.')}</p>`, [
      { label: info.refund ? L('İptal et ve iade al', 'Cancel and refund') : L('Aboneliği iptal et', 'Cancel subscription'), run: () => void this.confirmCancel() },
      { label: L('Vazgeç', 'Keep it'), run: back },
    ]);
  }

  private async confirmCancel(): Promise<void> {
    const g = this.game;
    try {
      const r = await api<CancelInfo>('POST', '/support/cancel', { confirm: true });
      await refreshSession();
      g.modals.openNotice(L('Abonelik iptal edildi', 'Subscription cancelled'), `<p>${r.refund
        ? L(`Ödemen (${dollars(r.amount)}) iade edildi; aboneliğin bitti. Desteğin için teşekkür ederiz!`, `Your payment (${dollars(r.amount)}) has been refunded and your subscription has ended. Thank you for your support!`)
        : L(`Bir daha ücret alınmayacak. ${r.level}. seviye aboneliğin ${day(r.until)} tarihine kadar sürer. Desteğin için teşekkür ederiz!`, `You will not be charged again. Your level ${r.level} subscription runs until ${day(r.until)}. Thank you for your support!`)}</p>`,
        [{ label: L('Tamam', 'OK'), primary: true, run: () => {} }]);
    } catch (e) {
      this.error = (e as Error).message;
      g.modals.openSupport();
    }
    this.refreshViews(false);
  }

  /** Oyunun üstündeki ödeme penceresi açık mı (geri tuşu ve Esc önce onu kapatır). */
  private embedClose: (() => boolean) | null = null;

  /** Ödeme penceresi açık (kısayollar çalışmaz). */
  get paying(): boolean {
    return !!this.embedClose;
  }

  /** Geri tuşu / Esc: ödeme penceresi açıksa kapatır (ödeme işlenirken kapanmaz); bir şey yaptıysa true. */
  closeEmbed(): boolean {
    if (!this.embedClose) return false;
    this.embedClose();
    return true;
  }

  /**
   * Polar'ın gömülü ödeme sayfası (2026-11-21): oyunun üstünde tam ekran çerçeve. Kart alanları Polar'ın çerçevesinde kalır,
   * oyun yalnız Polar'ın mesajlarını dinler (yüklendi, onaylandı: ödeme işlenirken kapanmaz, kapat, başarılı). Polar'ın
   * @polar-sh/checkout/embed paketiyle aynı düzen. Çerçeve yüklenmezse sayfa yeni sekmede açılabilir.
   */
  private embed(url: string): void {
    const u = new URL(url);
    u.searchParams.set('embed', 'true');
    u.searchParams.set('embed_origin', location.origin);
    u.searchParams.set('theme', 'dark');
    const wrap = document.createElement('div');
    wrap.className = 'sp-embed';
    wrap.innerHTML = `<div class="sp-embed-wait">${L('Ödeme sayfası açılıyor…', 'Opening the payment page…')}</div>`;
    const frame = document.createElement('iframe');
    frame.src = u.toString();
    frame.title = L('Ödeme', 'Payment');
    frame.allow = `payment 'self' ${POLAR_ORIGINS.join(' ')}; publickey-credentials-get 'self' ${POLAR_ORIGINS.join(' ')};`;
    wrap.append(frame);
    document.body.append(wrap);
    let closable = true;
    let loaded = false;
    const close = () => {
      if (!closable) return false;
      window.removeEventListener('message', onMsg);
      clearTimeout(slow);
      wrap.remove();
      this.embedClose = null;
      // Ödeyip pencereyi kendisi kapatan oyuncu için de rozet beklenir (ödemediyse birkaç sorgudan sonra durur)
      void this.checkReturn();
      return true;
    };
    const onMsg = (e: MessageEvent) => {
      const d = e.data as { type?: string; event?: string } | null;
      if (!POLAR_ORIGINS.includes(e.origin) || d?.type !== 'POLAR_CHECKOUT') return;
      if (d.event === 'loaded') {
        loaded = true;
        wrap.classList.add('ready');
      } else if (d.event === 'confirmed') closable = false;
      else if (d.event === 'close') close();
      else if (d.event === 'success') {
        // Polar'ın teşekkür sayfasına gidilmez: pencere kapanır, rozet gelene kadar hesap yenilenir
        closable = true;
        close();
      }
    };
    window.addEventListener('message', onMsg);
    // Çerçeve açılmazsa (ağ, tarayıcı engeli): yeni sekmede açma bağlantısı
    const slow = setTimeout(() => {
      if (loaded) return;
      const w = wrap.querySelector('.sp-embed-wait');
      if (w) w.innerHTML = `${L('Ödeme sayfası yüklenemedi.', 'The payment page did not load.')}
        <a href="${esc(url)}" target="_blank" rel="noopener">${L('Yeni sekmede aç', 'Open in a new tab')}</a>
        <button type="button" class="link">${L('Kapat', 'Close')}</button>`;
      w?.querySelector('button')?.addEventListener('click', () => close());
    }, 15000);
    this.embedClose = close;
  }

  /** Ödeme sayfasından dönülünce: hesap yenilenir, seviye durumu değişince teşekkür (birkaç kez, bildirim gecikebilir). */
  private async checkReturn(force = false): Promise<void> {
    if (this.polling || (!force && !this.waiting())) return;
    this.polling = true;
    for (let i = 0; i < 8; i++) {
      await refreshSession();
      if (currentAccount() && supportKey() !== this.before && liveSubLevel(currentAccount())) {
        this.pendingAt = 0;
        this.thank(this.beforeTier);
        break;
      }
      if (force && i >= 1) break;
      await new Promise((r) => setTimeout(r, 4000));
    }
    this.polling = false;
    this.game.modals.rerender('support');
  }

  /** Açık menüler yeni rozet ve yer sayısıyla (support: açık destekçi penceresi de). */
  private refreshViews(support = true): void {
    const g = this.game;
    const acc = currentAccount();
    g.menu.scoresChanged();
    if (g.mode === 'menu') {
      g.menu.render();
      if (acc) void g.menu.saves.refresh(acc.key);
    }
    if (g.profile.isOpen) void g.profile.open();
    if (support) g.modals.rerender('support');
  }

  private thank(t0: number): void {
    const g = this.game;
    const acc = currentAccount();
    const t = accountTier(acc);
    const sub = acc?.sub;
    const s0 = slotsFor(t0);
    const s = slotsFor(t);
    g.modals.openNotice(
      L('Teşekkürler!', 'Thank you!'),
      `${t !== t0 ? `<div class="sp-got">${badgeSvg(t, '4.5em', founderTier(acc) > 0)}<p>${L(`<b>${badgeName(t)}</b> rozetin hesabına eklendi. Profilinde ve skor tablosunda görünür.`, `Your <b>${badgeName(t)}</b> badge has been added to your account. It shows in your profile and on the leaderboard.`)}</p></div>` : ''}
      ${s !== s0 ? `<p>${L(`Kayıt yerin artık <b>${s}</b>.`, `You now have <b>${s}</b> save slots.`)}</p>` : ''}
      ${earlyAccess(t) && !earlyAccess(t0) ? `<p>${L('<b>Erken erişim sunucusu</b> açıldı: yapım aşamasındaki haritalar ve özellikler artık sende. Ana menüde "Oyuna başla"nın altından girersin.', '<b>Early access server</b> is unlocked: maps and features in development are now yours. Enter it below Start game in the main menu.')}</p>` : ''}
      ${sub ? `<p>${L(`<b>${sub.level}. seviye</b> aboneliğin başladı; ${day(sub.end)} tarihinde kendiliğinden yenilenir. Oyunun gelişmesine katkın için teşekkür ederiz.`, `Your <b>level ${sub.level}</b> subscription has started; it renews on ${day(sub.end)}. Thank you for helping the game grow.`)}</p>` : ''}`,
      [{ label: L('Devam et', 'Continue'), primary: true, run: () => {} }],
    );
    this.refreshViews(false);
  }
}
