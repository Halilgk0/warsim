// Profil penceresi (ana menüde ad etiketine ya da oyunda Menü → Profil'e dokununca): hesap bilgisi, hesabın dili, e-posta
// (yeni adres kodla doğrulanır) ve yenilik izni, skorlar (tüm zamanlar, sıra, bu hafta), buluttaki kayıt sayısı, şifre
// değiştirme, hesabı silme ve skorların herkese açık tabloda görünüp görünmeyeceği. Destekçi rozeti adın yanında; destekçi
// paketi düğmesi (Google Play uygulamasında yok). Ülkeler ve uçaklar (2026-12-10): ülke başına oynama süresi, en çok uçurulan uçaklar.
// Sandbox (2026-12-15): sandbox harekâtlarının sonuçları ayrı bölümde; skorlara yalnız oynama süreleri girer.

import { type Profile, accountTier, changePassword, deleteAccount, fetchProfile, isFounder, requestEmailCode, saveEmail, saveScorePublic } from '../persist';
import { apiMessage } from '../net/api';
import { CONTRIB_RANKS, METRICS, PASS_MAX, PASS_MIN, type FeedbackStatus, type Metric, cleanEmail, contribRank, slotsFor, validEmail } from '../net/shared';
import { $, esc, focusField } from './dom';
import { HINT, LABEL, fmtValue } from './leaderboard';
import { codeInput, codeSentText, consentBoxes, emailInput } from './loginBox';
import { L, LANG, LOCALE } from '../i18n';
import { type PendingSummary, pendingSummary } from '../net/statsOutbox';
import { legalUrl } from '../yasal/liste';
import { badgeName, badgeSvg, lockedRankSvg, rankName, rankSvg, testerSvg } from './badges';
import { SUPPORT_ON } from './support';
import { MAPS } from '../sim/maps';
import { NATIONS, type NationId } from '../sim/nations';
import { SPECS, originName } from '../sim/aircraft/specs';
import { NATION_COLOR } from './nationPick';
import { type AircraftStats, type NationStats, sandboxAccess } from '../net/shared';
import { XM_LIGHTS } from './xmas';

/** Bekleyen skorun kısa dökümü: "3 düşürme, 12.400 kr, 1 zafer, 25 dk". */
function pendingText(p: PendingSummary): string {
  const parts: string[] = [];
  if (p.kills) parts.push(`${fmtValue('kills', p.kills)} ${L('düşürme', p.kills === 1 ? 'kill' : 'kills')}`);
  if (p.wins) parts.push(`${p.wins} ${L('zafer', p.wins === 1 ? 'win' : 'wins')}`);
  if (p.earned) parts.push(fmtValue('earned', p.earned));
  if (p.playSec >= 60) parts.push(fmtValue('play_sec', p.playSec));
  return parts.length ? parts.join(', ') : L('oynama süresi', 'play time');
}

const dateFmt = new Intl.DateTimeFormat(LOCALE, { day: 'numeric', month: 'long', year: 'numeric' });

/** İncelenen geri bildirimin durumu (Profil listesi). */
const STATUS: Record<FeedbackStatus, () => string> = {
  review: () => L('İncelemede', 'Under review'),
  verified: () => L('Doğrulandı', 'Verified'),
  accepted: () => L('Kabul edildi', 'Accepted'),
  done: () => L('Yapıldı', 'Done'),
  rejected: () => L('Uygun değil', 'Not accepted'),
  duplicate: () => L('Tekrar', 'Duplicate'),
};

/** Ülke satırındaki çubuğun açık ucu (koyu zeminde seçilsin): ülke kartının renginin açığı. */
const NATION_LIGHT: Record<NationId, string> = { uk: '#86a6cc', us: '#a6b276', de: '#a9b1b8', su: '#d27e70', jp: '#9897d2' };

/** Beş köşeli yıldız (24×24 kutunun ortasında; k iç yarıçap oranı). */
function starPath(r: number, k: number): string {
  const pts: string[] = [];
  for (let i = 0; i < 10; i++) {
    const a = (-90 + i * 36) * (Math.PI / 180);
    const rr = i % 2 ? r * k : r;
    pts.push(`${(12 + Math.cos(a) * rr).toFixed(2)},${(12 + Math.sin(a) * rr).toFixed(2)}`);
  }
  return `M${pts.join('L')}Z`;
}

/** Ülkenin küçük arması: uçaklardaki gövde armasının oranları ve renkleri (render/skin.ts). */
function nationMark(id: NationId): string {
  const c = (r: number, fill: string) => `<circle cx="12" cy="12" r="${r}" fill="${fill}"/>`;
  const body: Record<NationId, string> = {
    uk: c(11, '#d8b63c') + c(9.24, '#2b3a64') + c(6.16, '#eeeee8') + c(3.3, '#a8302c'),
    us: c(11, '#223a6a') + `<path d="${starPath(10.5, 0.4)}" fill="#eeeee8"/>`,
    de: '<path d="M8.6,1H15.4V8.6H23V15.4H15.4V23H8.6V15.4H1V8.6H8.6Z" fill="#eeeee8"/><path d="M10.24,2.54H13.76V10.24H21.46V13.76H13.76V21.46H10.24V13.76H2.54V10.24H10.24Z" fill="#1c1c1e"/>',
    su: `<path d="${starPath(11.6, 0.42)}" fill="#eeeee8"/><path d="${starPath(9.3, 0.42)}" fill="#b02a26"/>`,
    jp: c(11, '#eeeee8') + c(8.8, '#b4262a'),
  };
  return `<svg class="pf-nmk" viewBox="0 0 24 24" aria-hidden="true">${body[id]}</svg>`;
}

/** Uçağın resmi: planlayıcının kart görseli (public/uretim/kart-<uçak>.webp, 320×140, saydam). Dosyası yoksa gizlenir. */
function kartImg(specId: string, cls: string): string {
  return `<img class="${cls}" src="${import.meta.env.BASE_URL}uretim/kart-${specId}.webp" alt="" decoding="async" loading="lazy">`;
}

/** "312 kalkış · 87 düşürme". */
function flownText(a: AircraftStats): string {
  return `${L(`${a.sorties} kalkış`, `${a.sorties} ${a.sorties === 1 ? 'sortie' : 'sorties'}`)} · ${L(`${a.kills} düşürme`, `${a.kills} ${a.kills === 1 ? 'kill' : 'kills'}`)}`;
}

export class ProfileBox {
  isOpen = false;
  private readonly el: HTMLElement;
  private profile: Profile | null = null;
  private error = '';
  private pwOpen = false;
  private pwMsg = '';
  private pwErr = '';
  private mailOpen = false;
  private mailErr = '';
  /** Kod beklenirken doğrulanacak adres ve yenilik izni. */
  private mailCode: { email: string; news: boolean } | null = null;
  private delOpen = false;
  private busy = false;
  /** Skorlarda seçili sekme: 'all' ya da harita kimliği. */
  private scoreTab = 'all';

  /**
   * onDeleted: hesap silinince (ana menüye dönülür, ileti gösterilir). onScoresChanged: skor görünürlüğü değişince.
   * onSupport: destekçi paketi penceresi.
   */
  constructor(private readonly onDeleted: (notice: string) => void, private readonly onScoresChanged: () => void, private readonly onSupport: () => void) {
    this.el = document.createElement('div');
    this.el.className = 'login profile hidden';
    $('app').append(this.el);
    this.el.addEventListener('click', (e) => {
      const t = e.target as HTMLElement;
      if (t === this.el) return this.close();
      const act = t.closest<HTMLElement>('[data-pf]')?.dataset.pf;
      if (act === 'close') this.close();
      else if (act === 'support') this.onSupport();
      else if (act === 'tab') {
        // Yalnız skor bölümü yeniden çizilir: açık formlarda yazılanlar silinmesin
        this.scoreTab = t.closest<HTMLElement>('[data-v]')?.dataset.v ?? 'all';
        const box = this.el.querySelector<HTMLElement>('.pf-scores');
        if (box && this.profile) box.innerHTML = this.scoreBox(this.profile);
      }
      else if (act === 'pw') {
        this.pwOpen = !this.pwOpen;
        this.mailOpen = false;
        this.delOpen = false;
        this.pwErr = '';
        this.pwMsg = '';
        this.render();
        focusField(this.el.querySelector<HTMLInputElement>('input[name="old"]'));
      } else if (act === 'mail') {
        this.mailOpen = !this.mailOpen;
        this.mailCode = null;
        this.pwOpen = false;
        this.delOpen = false;
        this.mailErr = '';
        this.pwMsg = '';
        this.render();
        focusField(this.el.querySelector<HTMLInputElement>('input[name="email"]'));
      } else if (act === 'resend') void this.resendMail();
      else if (act === 'del') {
        this.delOpen = !this.delOpen;
        this.pwOpen = false;
        this.mailOpen = false;
        this.mailCode = null;
        this.pwMsg = '';
        this.render();
        focusField(this.el.querySelector<HTMLInputElement>('input[name="delpass"]'));
      }
    });
    this.el.addEventListener('change', (e) => {
      const t = e.target as HTMLInputElement;
      if (t.name === 'public') void this.savePublic(t);
    });
    this.el.addEventListener('submit', (e) => {
      e.preventDefault();
      const form = e.target as HTMLElement;
      void (form.closest('.pf-mail') ? this.submitMail() : form.closest('.pf-del') ? this.submitDelete() : this.submit());
    });
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.close();
      e.stopPropagation();
    });
    // Kart görseli olmayan uçak (araştırma ağacı dışı): boş çerçeve kalmasın
    this.el.addEventListener('error', (e) => {
      const t = e.target as HTMLElement;
      if (t instanceof HTMLImageElement && t.classList.contains('pf-kart')) t.remove();
    }, true);
  }

  async open(): Promise<void> {
    this.isOpen = true;
    // Önceki hesabın bilgileri, yenisi gelene kadar bile görünmesin
    this.profile = null;
    this.pwOpen = false;
    this.mailOpen = false;
    this.mailCode = null;
    this.delOpen = false;
    this.scoreTab = 'all';
    this.pwMsg = '';
    this.pwErr = '';
    this.mailErr = '';
    this.error = '';
    this.el.classList.remove('hidden');
    this.render();
    try {
      this.profile = await fetchProfile();
    } catch (e) {
      this.error = (e as Error).message;
    }
    if (this.isOpen) this.render();
  }

  close(): void {
    this.isOpen = false;
    this.el.classList.add('hidden');
  }

  /** Yerinde güncellenir: açık formlarda yazılanlar silinmesin. */
  private async savePublic(box: HTMLInputElement): Promise<void> {
    const p = this.profile;
    if (!p) return;
    const err = this.el.querySelector<HTMLElement>('.pf-public-err');
    const on = box.checked;
    box.disabled = true;
    err?.classList.add('hidden');
    try {
      await saveScorePublic(on);
      p.scorePublic = on;
      this.el.querySelectorAll<HTMLElement>('.pf-rank[data-m]').forEach((c) => { c.textContent = this.rankText(p, c.dataset.m as Metric); });
      this.onScoresChanged();
    } catch (e) {
      box.checked = !on;
      if (err) {
        err.textContent = (e as Error).message;
        err.classList.remove('hidden');
      }
    }
    box.disabled = false;
  }

  private rankText(p: Profile, m: Metric): string {
    return p.scorePublic && (p.all?.[m] ?? 0) > 0 && p.ranks ? `#${p.ranks[m]}` : '–';
  }

  private async submit(): Promise<void> {
    if (this.busy) return;
    const v = (n: string) => this.el.querySelector<HTMLInputElement>(`input[name="${n}"]`)?.value ?? '';
    const oldPass = v('old');
    const pass = v('pass');
    this.pwMsg = '';
    if (pass.length < PASS_MIN) this.pwErr = L(`Yeni şifre en az ${PASS_MIN} karakter olmalı`, `The new password must be at least ${PASS_MIN} characters`);
    else if (pass !== v('pass2')) this.pwErr = L('Yeni şifreler aynı değil', 'The new passwords do not match');
    else if (pass === oldPass) this.pwErr = L('Yeni şifre eskisiyle aynı', 'The new password is the same as the old one');
    else this.pwErr = '';
    if (this.pwErr) return this.showPwState();
    this.busy = true;
    this.showPwState();
    try {
      await changePassword(oldPass, pass);
      this.pwOpen = false;
      this.pwMsg = L('Şifren değişti. Öbür cihazlarda yeniden giriş yapman gerekecek.', 'Your password has changed. You will need to log in again on your other devices.');
      this.busy = false;
      this.render();
    } catch (e) {
      this.busy = false;
      this.pwErr = (e as Error).message;
      this.showPwState();
    }
  }

  private async submitMail(): Promise<void> {
    const p = this.profile;
    if (this.busy || !p) return;
    const box = (n: string) => this.el.querySelector<HTMLInputElement>(`input[name="${n}"]`);
    const pending = this.mailCode;
    const email = pending?.email ?? box('email')?.value ?? '';
    const news = pending?.news ?? !!box('news')?.checked;
    const code = pending ? (box('code')?.value ?? '').replace(/\D/g, '') : undefined;
    const accept = box('accept');
    this.pwMsg = '';
    this.mailErr = pending
      ? code!.length === 6 ? '' : L('Kod 6 haneli', 'The code has 6 digits')
      : !validEmail(email) ? apiMessage('email_bad') : accept && !accept.checked ? apiMessage('not_accepted') : '';
    if (this.mailErr) return this.showMailState();
    this.busy = true;
    this.showMailState();
    try {
      // Yeni adres önce kodla doğrulanır; adres aynıysa yalnız yenilik izni değişir
      if (!pending && cleanEmail(email) !== p.email) {
        await requestEmailCode(email);
        this.mailCode = { email, news };
        this.busy = false;
        this.render();
        focusField(box('code'));
        return;
      }
      const r = await saveEmail(email, news, code);
      p.email = r.email;
      p.news = r.news;
      p.accepted = true;
      this.mailOpen = false;
      this.mailCode = null;
      this.pwMsg = L('E-posta bilgilerin kaydedildi.', 'Your email settings have been saved.');
      this.busy = false;
      this.render();
    } catch (e) {
      this.busy = false;
      this.mailErr = (e as Error).message;
      this.showMailState();
    }
  }

  private async resendMail(): Promise<void> {
    const pending = this.mailCode;
    if (this.busy || !pending) return;
    this.busy = true;
    this.mailErr = '';
    this.showMailState();
    const note = this.el.querySelector<HTMLElement>('.pf-mail .mm-note');
    note?.classList.add('hidden');
    try {
      await requestEmailCode(pending.email);
      if (note) {
        note.textContent = L('Yeni kod gönderildi. Eski kod artık geçmez.', 'A new code has been sent. The old code no longer works.');
        note.classList.remove('hidden');
      }
    } catch (e) {
      this.mailErr = (e as Error).message;
    }
    this.busy = false;
    this.showMailState();
  }

  /** E-posta formunda yalnız ileti ve düğme güncellenir (yazılanlar silinmesin). */
  private showMailState(): void {
    const err = this.el.querySelector<HTMLElement>('.pf-mail .login-err');
    if (err) {
      err.textContent = this.mailErr;
      err.classList.toggle('hidden', !this.mailErr);
    }
    const btn = this.el.querySelector<HTMLButtonElement>('.pf-mail button[type="submit"]');
    if (btn) {
      btn.disabled = this.busy;
      btn.textContent = this.busy ? L('Bekle…', 'Please wait…') : this.mailButton();
    }
  }

  private mailButton(): string {
    return this.mailCode ? L('Doğrula', 'Verify') : L('Kaydet', 'Save');
  }

  private async submitDelete(): Promise<void> {
    if (this.busy) return;
    const pass = this.el.querySelector<HTMLInputElement>('input[name="delpass"]')?.value ?? '';
    const err = this.el.querySelector<HTMLElement>('.pf-del .login-err');
    const btn = this.el.querySelector<HTMLButtonElement>('.pf-del button[type="submit"]');
    const show = (msg: string) => {
      if (err) {
        err.textContent = msg;
        err.classList.toggle('hidden', !msg);
      }
    };
    if (!pass) return show(L('Şifreni yaz', 'Enter your password'));
    this.busy = true;
    show('');
    const label = btn?.textContent ?? '';
    if (btn) {
      btn.disabled = true;
      btn.textContent = L('Bekle…', 'Please wait…');
    }
    try {
      await deleteAccount(pass);
      this.busy = false;
      this.profile = null;
      this.close();
      this.onDeleted(L('Hesabın ve verilerin silindi.', 'Your account and data have been deleted.'));
    } catch (e) {
      this.busy = false;
      show((e as Error).message);
      if (btn) {
        btn.disabled = false;
        btn.textContent = label;
      }
    }
  }

  /** Şifre formunda yalnız ileti ve düğme güncellenir (yazılanlar silinmesin). */
  private showPwState(): void {
    const err = this.el.querySelector<HTMLElement>('.pf-pw .login-err');
    if (err) {
      err.textContent = this.pwErr;
      err.classList.toggle('hidden', !this.pwErr);
    }
    const btn = this.el.querySelector<HTMLButtonElement>('.pf-pw button[type="submit"]');
    if (btn) {
      btn.disabled = this.busy;
      btn.textContent = this.busy ? L('Bekle…', 'Please wait…') : L('Şifreyi değiştir', 'Change password');
    }
  }

  /**
   * Destekçi satırı: rozet, kalıcı seviye (tek seferlik), kurucu destekçi, kayıt yeri; paket düğmesi (Play uygulamasında yok,
   * rozet yine görünür).
   */
  private supportRow(p: Profile): string {
    const a = p.account;
    const btn = SUPPORT_ON && !p.offline ? `<button type="button" class="link" data-pf="support">${L('Destekçi paketi', 'Supporter pack')}</button>` : '';
    const tier = accountTier(a);
    const founder = isFounder(a);
    if (!tier) return btn ? `<div class="pf-sup">${btn}</div>` : '';
    const parts: string[] = [];
    if (founder) parts.push(L('Kurucu destekçi', 'Founding supporter'));
    parts.push(L(`${tier}. seviye kalıcı`, `Level ${tier} for good`));
    parts.push(L(`${slotsFor(tier)} kayıt yeri`, `${slotsFor(tier)} save slots`));
    const badge = badgeSvg(tier, '2.2em', founder);
    return `<div class="pf-sup">${badge}<span><b>${tier ? badgeName(tier) : L('Destekçi', 'Supporter')}</b><span class="muted small">${parts.join(' · ')}</span></span>${btn}</div>`;
  }

  /**
   * Katkı puanı (2026-11-24): rütbe rozeti, sıradaki rütbeye ilerleme (adı ve rozeti gizli) ve incelemeye gönderilen mesajların
   * durumu.
   */
  private contribRow(p: Profile): string {
    const pts = p.account.contrib ?? 0;
    const rank = contribRank(pts);
    const items = (p.feedback ?? []).map((f) => `<li><span class="pf-fk">${f.kind === 'bug' ? L('Hata', 'Bug') : L('Öneri', 'Idea')}</span>
        <span class="pf-ft">${esc(f.text)}</span>
        <span class="pf-fs s-${f.status}">${STATUS[f.status]?.() ?? ''}${f.points ? ` · +${f.points}` : ''}</span>${f.note ? `<span class="pf-fnote">${L('Not', 'Note')}: ${esc(f.note)}</span>` : ''}</li>`).join('');
    const list = items ? `<ul class="pf-fb">${items}</ul>` : '';
    // Puanı olmayan hesapta rütbe ve rozet yok (ilk rütbe ilk puanla görünür); incelemeye gönderdiği mesaj varsa yalnız durumları
    if (!rank) return list ? `<div class="pf-contrib"><b>${L('Geri bildirimlerin', 'Your feedback')}</b>${list}</div>` : '';
    const next: number | undefined = CONTRIB_RANKS[rank];
    const prev = CONTRIB_RANKS[rank - 1];
    const head = `${rankSvg(rank, '2.2em', pts)}<span><b>${rankName(rank)}</b><span class="muted small">${L(`${pts} katkı puanı`, `${pts} contribution points`)}</span></span>`;
    const fill = next === undefined ? 100 : Math.min(100, Math.round(((pts - prev) / (next - prev)) * 100));
    const progress = next === undefined
      ? `<p class="muted small pf-cnext">${L('En yüksek rütbedesin. Teşekkürler!', 'You hold the highest rank. Thank you!')}</p>`
      : `<div class="pf-cbar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${fill}"><div style="width:${fill}%"></div></div>
        <p class="muted small pf-cnext">${lockedRankSvg('1.25em')}<span>${L(`Sıradaki rütbe gizli: ${next - pts} puan kaldı`, `Next rank is hidden: ${next - pts} points to go`)}</span></p>`;
    return `<div class="pf-contrib"><div class="pf-sup">${head}</div>${progress}${list}</div>`;
  }

  /**
   * Skorlar (2026-12-03): sekmeler (Toplam ve her harita) ve altı kutucuk. Toplam skor tablosunun değerleridir (sıra ve bu hafta);
   * harita sekmeleri haritası bilinen harekâtların toplamı (sunucu campaigns tablosu; sıra yok, skor tablosu değişmedi).
   */
  private scoreBox(p: Profile): string {
    const tab = this.scoreTab;
    const tabs = [{ id: 'all', name: L('Toplam', 'Total') }, ...MAPS.map((m) => ({ id: m.id, name: m.name }))]
      .map((t) => `<button type="button" class="${t.id === tab ? 'on' : ''}" data-pf="tab" data-v="${t.id}" aria-pressed="${t.id === tab}">${esc(t.name)}</button>`).join('');
    const tile = (label: string, value: string, side: string, sub: string, hint = '') => `<div class="pf-tile"${hint ? ` title="${esc(hint)}"` : ''}>
        <span class="pf-tl">${label}${side}</span><b>${value}</b><span class="pf-tw">${sub || '&nbsp;'}</span></div>`;
    const winRate = (wins: number, n: number) => (n > 0 ? L(`Zafer oranı %${Math.round((wins / n) * 100)}`, `Win rate ${Math.round((wins / n) * 100)}%`) : '');
    const camps = (n: number | undefined, wins: number) => tile(L('Harekât', 'Campaigns'), n === undefined ? '–' : String(n), '',
      n ? winRate(wins, n) : '', L('Bir dakikadan uzun oynanan harekâtlar', 'Campaigns played for more than a minute'));
    let tiles: string;
    let note = '';
    if (tab === 'all') {
      tiles = camps(p.campaigns, p.all?.wins ?? 0) + METRICS.map((m) => tile(
        LABEL[m](), fmtValue(m, p.all?.[m] ?? 0), `<span class="pf-rank" data-m="${m}">${this.rankText(p, m)}</span>`,
        `${L('Bu hafta', 'This week')} ${fmtValue(m, p.week?.[m] ?? 0)}`, HINT[m](),
      )).join('');
    } else {
      const s = p.maps?.find((x) => x.map === tab) ?? { campaigns: 0, kills: 0, wins: 0, earned: 0, peak: 0, play_sec: 0 };
      const share = (m: Metric) => {
        const all = p.all?.[m] ?? 0;
        // Filo toplanmaz (en büyüğü); yüzdeye ek gelmesin diye "Toplam içinde" (%14'ü, %16'sı…)
        if (m === 'peak') return '';
        return all > 0 && s[m] > 0 ? L(`Toplam içinde %${Math.round((s[m] / all) * 100)}`, `${Math.round((s[m] / all) * 100)}% of total`) : '';
      };
      tiles = camps(s.campaigns, s.wins) + METRICS.map((m) => tile(LABEL[m](), fmtValue(m, s[m]), '', share(m), HINT[m]())).join('');
      if (!s.campaigns) {
        note = `<p class="muted small pf-mapnote">${L(
          'Bu haritada sayılmış harekâtın yok. Harita skorları 3 Aralık 2026\'dan beri tutuluyor; eski bir kayda devam edersen o harekât da bütünüyle sayılır.',
          'No counted campaigns on this map yet. Map scores are kept since 3 December 2026; if you continue an older save, that whole campaign counts too.',
        )}</p>`;
      }
    }
    return `<div class="pf-shead"><h3 class="pf-h">${L('Skorların', 'Your scores')}</h3><div class="pf-tabs" role="group">${tabs}</div></div>
      <div class="pf-tiles">${tiles}</div>${note}`;
  }

  /**
   * Ülkeler ve uçaklar (2026-12-10, migration 0017): ülke başına oynama süresi (ülke seçimi erken erişimde; ülkesi bilinen, bir
   * dakikadan uzun harekâtlar; erken erişim harekâtları da) ve en çok uçurulan uçaklar (oyuncunun kendi uçaklarının kalkış ve
   * düşürme sayıları, bütün harekâtların toplamı; kalkışa göre). Eski sunucu göndermez: bölüm çizilmez.
   */
  private nationBox(p: Profile): string {
    if (!p.nations && !p.aircraft) return '';
    return `<section class="pf-sec">
        <h3 class="pf-h">${L('Ülkeler ve uçaklar', 'Nations and aircraft')}</h3>
        ${this.flownBox(p.nations, p.aircraft)}
        <p class="muted small pf-nnote">${L('10 Aralık 2026\'dan beri sayılıyor.', 'Counted since 10 December 2026.')}</p>
      </section>`;
  }

  /**
   * Sandbox (2026-12-15, kullanıcı kararı): sandbox harekâtlarının sonuçları normal skorlardan ayrı durur, sırası yoktur; skor
   * tablosuna ve üstteki toplam süreye yalnız oynama süresi girer. Sandbox oynamış ya da seviyesi yeten hesapta görünür.
   */
  private sandboxBox(p: Profile): string {
    const s = p.sandbox;
    if (!s && !sandboxAccess(accountTier(p.account))) return '';
    const title = `<h3 class="pf-h">${L('Sandbox', 'Sandbox')}</h3>`;
    const rule = L('Sandbox maçlarından skor tablosuna yalnız oynama süren eklenir; kalan her şey burada durur.',
      'Sandbox matches add only your play time to the leaderboard; everything else stays here.');
    if (!s) {
      return `<section class="pf-sec pf-sbx">${title}
        <p class="muted small pf-nnote">${L('Henüz sandbox maçın yok.', 'No sandbox matches yet.')} ${rule}</p></section>`;
    }
    const tile = (label: string, value: string, sub = '', hint = '') => `<div class="pf-tile"${hint ? ` title="${esc(hint)}"` : ''}>
        <span class="pf-tl">${label}</span><b>${value}</b><span class="pf-tw">${sub || '&nbsp;'}</span></div>`;
    const rate = Math.round((s.wins / Math.max(1, s.campaigns)) * 100);
    const inTotal = L('Toplam süreye de eklendi', 'Also in your total time');
    const tiles = tile(L('Harekât', 'Campaigns'), String(s.campaigns), L(`Zafer oranı %${rate}`, `Win rate ${rate}%`),
      L('Bir dakikadan uzun oynanan sandbox harekâtları', 'Sandbox campaigns played for more than a minute'))
      + METRICS.map((m) => tile(LABEL[m](), fmtValue(m, s[m]), m === 'play_sec' ? inTotal : '')).join('');
    return `<section class="pf-sec pf-sbx">${title}
        <div class="pf-tiles">${tiles}</div>
        ${s.nations || s.aircraft ? this.flownBox(s.nations, s.aircraft, true) : ''}
        <p class="muted small pf-nnote">${rule} ${L('15 Aralık 2026\'dan beri sayılıyor.', 'Counted since 15 December 2026.')}</p>
      </section>`;
  }

  /** Ülke çubukları ve en çok uçurulan uçaklar; `playedOnly`: oynanmayan ülkeler yazılmaz (Sandbox bölümü kısa kalsın). */
  private flownBox(stats: NationStats[] | undefined, flown: AircraftStats[] | undefined, playedOnly = false): string {
    const played = (stats ?? []).filter((n) => n.play_sec > 0);
    const total = played.reduce((s, n) => s + n.play_sec, 0);
    let nations: string;
    if (!total) {
      nations = `<p class="muted small pf-nnote">${L(
        'Ülke seçerek oynadığın harekâtlar burada görünür: hangi ülkeyle ne kadar oynadığın.',
        'Campaigns you play with a chosen nation appear here: how long you have played each nation.',
      )}</p>`;
    } else {
      // Oynanan ülkeler süreye göre, oynanmayanlar sönük ve sonda (merak uyandırsın)
      const rows = NATIONS.map((n) => ({ n, s: played.find((x) => x.nation === n.id) }))
        .filter((r) => !playedOnly || r.s)
        .sort((a, b) => (b.s?.play_sec ?? 0) - (a.s?.play_sec ?? 0));
      nations = rows.map(({ n, s }) => {
        const sec = s?.play_sec ?? 0;
        const pct = Math.round((sec / total) * 100);
        const sub = s
          ? `${L(`%${pct}`, `${pct}%`)} · ${L(`${s.campaigns} harekât`, `${s.campaigns} ${s.campaigns === 1 ? 'campaign' : 'campaigns'}`)}`
          : L('henüz oynanmadı', 'not played yet');
        return `<div class="pf-nrow${s ? '' : ' off'}" style="--nc:${NATION_COLOR[n.id]};--nl:${NATION_LIGHT[n.id]}">${nationMark(n.id)}
          <span class="pf-nmain"><span class="pf-nname">${esc(originName(n.origin))}</span><span class="pf-nbar"><i style="width:${sec ? Math.max(2, pct) : 0}%"></i></span></span>
          <span class="pf-nval"><b>${sec ? fmtValue('play_sec', sec) : '–'}</b><small>${sub}</small></span></div>`;
      }).join('');
    }
    const list = (flown ?? []).filter((a) => SPECS[a.spec] && a.sorties > 0);
    let planes: string;
    if (!list.length) {
      planes = `<p class="muted small pf-nnote">${L(
        'En çok uçurduğun uçaklar burada görünür: kalkış ve düşürme sayılarıyla.',
        'Your most-flown aircraft appear here, with their sorties and kills.',
      )}</p>`;
    } else {
      const [top, ...rest] = list;
      const spec = SPECS[top.spec];
      const more = rest.slice(0, 4).map((a, i) => `<li><span class="pf-acn">${i + 2}</span><span class="pf-acimg">${kartImg(a.spec, 'pf-kart sm')}</span>
          <span class="pf-acname" title="${esc(SPECS[a.spec].name)}">${esc(SPECS[a.spec].abbr)}</span><span class="pf-acv">${flownText(a)}</span></li>`).join('');
      planes = `<div class="pf-topac">${kartImg(top.spec, 'pf-kart')}
          <span class="pf-tl">${L('En çok uçtuğun uçak', 'Your most-flown aircraft')}</span>
          <b>${esc(spec.name)}</b>
          <span class="pf-tw">${esc(originName(spec.origin))} · ${flownText(top)}</span></div>
        ${more ? `<ol class="pf-acl">${more}</ol>` : ''}`;
    }
    return `<div class="pf-na"><div class="pf-nations">${nations}</div><div class="pf-planes">${planes}</div></div>`;
  }

  private render(): void {
    const p = this.profile;
    const head = `<div class="login-head"><b>${L('Profil', 'Profile')}</b><button type="button" class="icon" data-pf="close" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button></div>`;
    if (!p) {
      this.el.innerHTML = `<div class="login-card pf-card" role="dialog" aria-modal="true">${XM_LIGHTS}${head}
        ${this.error ? `<p class="login-err">${esc(this.error)}</p>` : `<p class="muted">${L('Yükleniyor…', 'Loading…')}</p>`}</div>`;
      return;
    }
    const a = p.account;
    const pending = pendingSummary(a.key);
    const pw = this.pwOpen
      ? `<form class="pf-pw" novalidate>
          <input type="text" name="user" autocomplete="username" value="${esc(a.name)}" hidden>
          <input type="password" name="old" maxlength="${PASS_MAX}" autocomplete="current-password" placeholder="${L('Mevcut şifre', 'Current password')}">
          <input type="password" name="pass" maxlength="${PASS_MAX}" autocomplete="new-password" placeholder="${L('Yeni şifre (en az 6 karakter)', 'New password (at least 6 characters)')}">
          <input type="password" name="pass2" maxlength="${PASS_MAX}" autocomplete="new-password" placeholder="${L('Yeni şifre (tekrar)', 'New password (again)')}">
          <div class="login-err hidden"></div>
          <button type="submit" class="primary wide">${L('Şifreyi değiştir', 'Change password')}</button>
        </form>`
      : '';
    const mail = !this.mailOpen
      ? ''
      : this.mailCode
        ? `<form class="pf-pw pf-mail" novalidate>
            <p class="small">${codeSentText(this.mailCode.email)}</p>
            <div class="mm-note hidden"></div>
            ${codeInput()}
            <div class="login-err hidden"></div>
            <button type="submit" class="primary wide">${this.mailButton()}</button>
            <button type="button" class="link" data-pf="resend">${L('Yeni kod gönder', 'Send a new code')}</button>
          </form>`
        : `<form class="pf-pw pf-mail" novalidate>
            ${emailInput(p.email ?? '')}
            ${consentBoxes(!p.accepted, p.news)}
            <div class="login-err hidden"></div>
            <button type="submit" class="primary wide">${this.mailButton()}</button>
          </form>`;
    const del = this.delOpen
      ? `<form class="pf-pw pf-del" novalidate>
          <p class="small">${L(
            'Hesabın, buluttaki kayıtların ve skorların <b>kalıcı olarak</b> silinir; bu geri alınamaz. Açık oyunun kaydedilmez ve ana menüye dönersin.',
            'Your account, cloud saves and scores are deleted <b>permanently</b>; this cannot be undone. Any open game is not saved and you return to the main menu.',
          )} <a href="${legalUrl('deletion', LANG === 'en')}" target="_blank" rel="noopener">${L('Neler silinir, neler kalır', 'What is deleted and what is kept')}</a></p>
          <input type="text" name="user" autocomplete="username" value="${esc(a.name)}" hidden>
          <input type="password" name="delpass" maxlength="${PASS_MAX}" autocomplete="current-password" placeholder="${L('Şifren', 'Your password')}">
          <div class="login-err hidden"></div>
          <button type="submit" class="danger wide">${L('Hesabımı kalıcı olarak sil', 'Delete my account permanently')}</button>
        </form>`
      : '';
    const tier = accountTier(a);
    const rank = contribRank(a.contrib ?? 0);
    const initial = esc([...a.name.trim()][0]?.toLocaleUpperCase(LOCALE) ?? '?');
    const facts = [
      `${L('Hesap açılışı', 'Joined')} ${dateFmt.format(a.created)}`,
      p.offline ? '' : `${L('Bulutta', 'In the cloud')} ${p.saves} ${L('kayıt', p.saves === 1 ? 'save' : 'saves')}`,
      `${L('Dil', 'Language')}: ${LANG === 'en' ? 'English' : 'Türkçe'}`,
    ].filter(Boolean).map((t) => `<span>${t}</span>`).join('');
    const scores = `<section class="pf-sec">
        <div class="pf-scores">${this.scoreBox(p)}</div>
        ${p.all || pending ? '' : `<p class="muted small">${L('Henüz skorun yok: hesabınla bir harekât oyna, skorların burada görünür.', 'No scores yet: play a campaign with your account and your scores appear here.')}</p>`}
        ${p.offline ? `<p class="muted small pf-offline">${L('İnternet yok: skorlar son bağlandığın andaki hâli.', 'No internet: these scores are from your last connection.')}</p>` : ''}
        ${pending ? `<p class="small pf-pending">${L(
          `Henüz gönderilmedi (yalnız bu cihazda): ${pendingText(pending)}. İnternete bağlanınca skorlarına ve tabloya eklenir.`,
          `Not sent yet (on this device only): ${pendingText(pending)}. Added to your scores and the leaderboard when you are back online.`,
        )}</p>` : ''}
        <label class="login-check pf-public"><input type="checkbox" name="public" ${p.scorePublic ? 'checked' : ''}><span>${L('Skorlarım skor tablosunda herkese açık olsun', 'Show my scores on the public leaderboard')}<small class="muted">${L('Kapalıyken adın ve skorların tabloda görünmez; skorların kaydedilmeye devam eder.', 'When off, your name and scores stay off the leaderboard; your scores keep counting.')}</small></span></label>
        <div class="login-err hidden pf-public-err"></div>
      </section>`;
    const account = `<section class="pf-sec">
        <h3 class="pf-h">${L('Hesap', 'Account')}</h3>
        ${p.offline ? '' : `<div class="pf-line pf-email"><span class="pf-k">${L('E-posta', 'Email')}</span><span class="small ${p.email ? '' : 'muted'}"${p.email ? ` title="${esc(p.email)}"` : ''}>${p.email ? esc(p.email) : L('Eklenmemiş', 'Not added')}</span>
          <button type="button" class="mini" data-pf="mail">${this.mailOpen ? L('Vazgeç', 'Cancel') : p.email ? L('Düzenle', 'Edit') : L('Ekle', 'Add')}</button></div>`}
        ${mail}
        ${this.supportRow(p)}
        ${this.pwMsg ? `<div class="mm-note">${esc(this.pwMsg)}</div>` : ''}
        <div class="pf-acts">
          <button type="button" class="mini${this.pwOpen ? ' on' : ''}" data-pf="pw">${this.pwOpen ? L('Vazgeç', 'Cancel') : L('Şifre değiştir', 'Change password')}</button>
          <button type="button" class="mini pf-delbtn${this.delOpen ? ' on' : ''}" data-pf="del">${this.delOpen ? L('Vazgeç', 'Cancel') : L('Hesabımı sil', 'Delete my account')}</button>
        </div>
        ${pw}
        ${del}
      </section>`;
    const contrib = this.contribRow(p);
    this.el.innerHTML = `<div class="login-card pf-card" role="dialog" aria-modal="true">${XM_LIGHTS}${head}
      <div class="pf-hero">
        <span class="pf-av" aria-hidden="true">${initial}</span>
        <div class="pf-who"><b><span>${esc(a.name)}</span>${tier ? badgeSvg(tier, '1.3em', isFounder(a)) : ''}${a.tester ? testerSvg('1.3em') : ''}${rank ? rankSvg(rank, '1.3em', a.contrib) : ''}</b><span class="pf-facts">${facts}</span></div>
      </div>
      ${scores}
      ${this.nationBox(p)}
      ${this.sandboxBox(p)}
      <div class="pf-cols${contrib ? '' : ' one'}">
        ${account}
        ${contrib ? `<section class="pf-sec"><h3 class="pf-h">${L('Katkı', 'Contribution')}</h3>${contrib}</section>` : ''}
      </div>
    </div>`;
    // Yeniden çizilince odak pencerede kalsın (klavye, ekran okuyucu)
    if (!this.pwOpen && !this.mailOpen && !this.delOpen) this.el.querySelector<HTMLButtonElement>('[data-pf="close"]')?.focus();
  }
}
