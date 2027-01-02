// Profil penceresi (ana menüde ad etiketine ya da oyunda Menü → Profil'e dokununca): hesap bilgisi, hesabın dili, e-posta
// (yeni adres kodla doğrulanır) ve yenilik izni, skorlar (tüm zamanlar, sıra, bu hafta), buluttaki kayıt sayısı, şifre
// değiştirme, hesabı silme ve skorların herkese açık tabloda görünüp görünmeyeceği. Destekçi rozeti adın yanında; destekçi
// paketi düğmesi (Google Play uygulamasında yok). Ülke ve uçak istatistikleri (2026-12-10; 2026-12-16'dan beri skorların hemen
// altında ve oyuncu penceresiyle aynı genişlikte: bilgisayarda ülkeler ve uçaklar yan yana, kaydırmadan görünür).
// Sandbox (2026-12-15): sandbox harekâtlarının sonuçları ayrı bölümde; skorlara yalnız oynama süreleri girer.
// Skor kutucukları, ülkeler ve uçaklar profileStats.ts'te: skor tablosundan açılan başka oyuncunun profili de onları kullanır.
// Discord (2026-12-31): hesap kısa bir kodla Discord'daki hesaba bağlanır; kod Discord sunucusundaki bota yazılır, burası bağlandığını
// birkaç saniyede bir sorup görür. Bağlı oyuncu sohbette /profil yazınca herkese açık oyuncu profili kart olarak gelir.

import { type Profile, accountTier, changePassword, deleteAccount, discordCode, discordStatus, discordUnlink, fetchProfile, isFounder, requestEmailCode, saveEmail, saveScorePublic } from '../persist';
import { apiMessage } from '../net/api';
import { CONTRIB_RANKS, METRICS, PASS_MAX, PASS_MIN, type FeedbackStatus, type Metric, cleanEmail, contribRank, slotsFor, validEmail } from '../net/shared';
import { $, esc, focusField } from './dom';
import { LABEL, fmtValue } from './leaderboard';
import { codeInput, codeSentText, consentBoxes, emailInput } from './loginBox';
import { L, LANG, LOCALE } from '../i18n';
import { type PendingSummary, pendingSummary } from '../net/statsOutbox';
import { legalUrl } from '../yasal/liste';
import { badgeName, badgeSvg, lockedRankSvg, rankName, rankSvg, testerSvg } from './badges';
import { SUPPORT_ON } from './support';
import { IN_PLAY_APP } from '../platform';
import { EARLY } from '../edition';
import { dropMissingCards, flownBox, hasNations, scoreBox } from './profileStats';
import { sandboxAccess } from '../net/shared';
import { SOCIAL } from './social';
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
  /** Gösterilen Discord kodu; bağlantıyı kaldırma ilk dokunuşta onay ister. */
  private dc: { code: string; expires: number } | null = null;
  private dcAsk = false;
  private dcErr = '';
  private dcTimer = 0;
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
      // Başka bir form açılınca Discord kodu kapanır
      if (act === 'pw' || act === 'mail' || act === 'del') this.dropDiscord();
      if (act === 'close') this.close();
      else if (act === 'dc' || act === 'dcnew') void this.linkDiscord(act === 'dcnew');
      else if (act === 'dccopy') void this.copyDiscord(t as HTMLButtonElement);
      else if (act === 'dcoff') void this.unlinkDiscord();
      else if (act === 'support') this.onSupport();
      else if (act === 'tab') {
        // Yalnız skor bölümü yeniden çizilir: açık formlarda yazılanlar silinmesin
        this.scoreTab = t.closest<HTMLElement>('[data-v]')?.dataset.v ?? 'all';
        const box = this.el.querySelector<HTMLElement>('.pf-scores');
        if (box && this.profile) box.innerHTML = this.scores(this.profile);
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
    dropMissingCards(this.el);
    // Discord'dan oyuna dönünce beklemeden sor
    document.addEventListener('visibilitychange', () => { if (this.dc && !document.hidden) void this.pollDiscord(); });
  }

  /** link: Discord'a bağlama koduyla açılır (Discord davetinde "Zaten oradayım"). */
  async open(link = false): Promise<void> {
    this.isOpen = true;
    // Önceki hesabın bilgileri, yenisi gelene kadar bile görünmesin
    this.profile = null;
    this.pwOpen = false;
    this.mailOpen = false;
    this.mailCode = null;
    this.delOpen = false;
    this.dropDiscord();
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
    if (!this.isOpen) return;
    this.render();
    if (link && this.profile?.discord === null) void this.linkDiscord(false);
  }

  close(): void {
    this.isOpen = false;
    this.dropDiscord();
    this.el.classList.add('hidden');
  }

  /** Destekçi mi: hesap bağlanınca Discord'daki rolü de kendiliğinden gelir (servis verir). */
  private get supporter(): boolean {
    return !!this.profile && accountTier(this.profile.account) > 0;
  }

  private dropDiscord(): void {
    this.dc = null;
    this.dcAsk = false;
    this.dcErr = '';
    clearTimeout(this.dcTimer);
  }

  /** "Bağla": kod ister ve gösterir (ikinci basış kapatır); `fresh`: süresi dolunca yenisi. */
  private async linkDiscord(fresh: boolean): Promise<void> {
    const p = this.profile;
    if (this.busy || !p) return;
    if (this.dc && !fresh) {
      this.dropDiscord();
      return this.render();
    }
    this.pwOpen = this.mailOpen = this.delOpen = false;
    this.mailCode = null;
    this.pwMsg = '';
    this.dropDiscord();
    this.busy = true;
    try {
      const c = await discordCode();
      if (this.isOpen && this.profile === p) {
        this.dc = c;
        this.waitDiscord();
      }
    } catch (e) {
      this.dcErr = (e as Error).message;
    }
    this.busy = false;
    if (!this.isOpen || this.profile !== p) return;
    this.render();
    this.el.querySelector('.pf-dc')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  /** Kod görünürken: süresi dolana dek 4 saniyede bir sorulur (sekme arkadayken sorulmaz, dönünce hemen). */
  private waitDiscord(): void {
    clearTimeout(this.dcTimer);
    this.dcTimer = window.setTimeout(() => {
      if (!this.dc) return;
      if (document.hidden && Date.now() < this.dc.expires) this.waitDiscord();
      else void this.pollDiscord();
    }, 4000);
  }

  private async pollDiscord(): Promise<void> {
    const c = this.dc;
    const p = this.profile;
    if (!c || !p) return;
    const before = p.discord?.at ?? 0;
    const link = await discordStatus().catch(() => null);
    // Yanıt gelene dek pencere kapandı ya da kod değişti
    if (this.dc !== c || this.profile !== p) return;
    if (!link || link.at === before) return Date.now() >= c.expires ? this.render() : this.waitDiscord();
    p.discord = link;
    this.dropDiscord();
    this.pwMsg = L(`Discord hesabın bağlandı: ${link.name}. Sohbette /profil yazınca kartın gelir.`, `Your Discord account is linked: ${link.name}. Type /profile in the chat to show your card.`)
      + (this.supporter ? L(' Destekçi rolün de Discord’da birazdan gelir.', ' Your supporter role arrives in Discord in a moment.') : '');
    this.render();
  }

  private async copyDiscord(btn: HTMLButtonElement): Promise<void> {
    if (!this.dc) return;
    try {
      await navigator.clipboard.writeText(this.dc.code);
      btn.textContent = L('Kopyalandı', 'Copied');
    } catch {
      /* pano kapalı: kod seçilebilir */
    }
  }

  private async unlinkDiscord(): Promise<void> {
    const p = this.profile;
    if (this.busy || !p) return;
    if (!this.dcAsk) {
      this.dropDiscord();
      this.dcAsk = true;
      return this.render();
    }
    this.busy = true;
    this.dropDiscord();
    try {
      await discordUnlink();
      p.discord = null;
      this.pwMsg = L('Discord bağlantısı kaldırıldı.', 'Your Discord account is no longer linked.');
    } catch (e) {
      this.dcErr = (e as Error).message;
    }
    this.busy = false;
    if (this.isOpen && this.profile === p) this.render();
  }

  /** Discord satırı ve açıksa bağlama kodu. Sunucu bağlantıyı bilmiyorsa (eski sunucu) ve internetsizken çizilmez. */
  private discordRow(p: Profile): string {
    if (p.offline || p.discord === undefined) return '';
    const link = p.discord;
    const btn = link ? this.dcAsk ? L('Kaldırmak için yeniden dokun', 'Tap again to unlink') : L('Bağlantıyı kaldır', 'Unlink') : this.dc ? L('Vazgeç', 'Cancel') : L('Bağla', 'Link');
    const row = `<div class="pf-line pf-email"><span class="pf-k">Discord</span><span class="small ${link ? '' : 'muted'}"${link ? ` title="${esc(link.name)}"` : ''}>${link ? esc(link.name) : L('Bağlı değil', 'Not linked')}</span>
          <button type="button" class="mini${this.dcAsk ? ' pf-delbtn' : ''}" data-pf="${link ? 'dcoff' : 'dc'}">${btn}</button></div>`;
    const err = this.dcErr ? `<div class="login-err">${esc(this.dcErr)}</div>` : '';
    if (!this.dc) return row + err;
    const server = SOCIAL.find((s) => s.name === 'Discord')!.url;
    const over = Date.now() >= this.dc.expires;
    const code = over
      ? `<p class="small">${L('Kodun süresi doldu.', 'This code has expired.')}</p><button type="button" class="mini" data-pf="dcnew">${L('Yeni kod al', 'Get a new code')}</button>`
      : `<div class="login-code">${esc(this.dc.code)}</div><button type="button" class="mini" data-pf="dccopy">${L('Kopyala', 'Copy')}</button>`;
    return `${row}<div class="pf-dc">
          <div class="pf-dccode">${code}</div>
          <ol>
            <li><a href="${server}" target="_blank" rel="noopener">${L('Discord sunucumuzu aç', 'Open our Discord server')}</a></li>
            <li>${L('Bir sohbet kanalına <b>/profil</b> yazıp gönder', 'Send <b>/profile</b> in a chat channel')}</li>
            <li>${L('Gelen yanıtta <b>Kodu gir</b> düğmesine bas ve bu kodu yaz', 'Press <b>Enter code</b> in the reply and type this code')}</li>
          </ol>
          <p class="muted small">${L('Kod 10 dakika geçerli; kimseyle paylaşma. Sohbette yalnız herkese açık oyuncu profilin görünür: e-postan ve kayıtların görünmez.', 'The code works for 10 minutes; do not share it with anyone. The chat only ever sees your public player profile, never your email or saves.')}${this.supporter ? L(' Destekçi seviyenin rolü Discord’da kendiliğinden verilir; rolü sunucudaki herkes görür.', ' You also get the role of your supporter level in Discord; everyone in the server can see it.') : ''}</p>
        </div>`;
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
   * Destekçi satırı: rozet, kalıcı seviye (tek seferlik), kurucu destekçi, kayıt yeri; paket düğmesi. Play uygulamasında düğme yok (rozet
   * yine görünür), yerine paketin nereden alındığını söyleyen düz yazı: Play, içinde hiçbir şey satmayan uygulamada bağlantısız bilgiye izin
   * verir (support.google.com/googleplay/android-developer/answer/10281818). Bağlantı, düğme, fiyat ya da övgü eklenmez. "Adres çubuğuna
   * yaz" bilerek: uygulama yüklüyken dokunulan warsimbox.com bağlantısı tarayıcıda değil uygulamada açılır.
   */
  private supportRow(p: Profile): string {
    const a = p.account;
    const info = IN_PLAY_APP && !EARLY && accountTier(a) < 3 ? `<p class="muted small pf-playinfo">${L(
      'Destekçi paketi bu uygulamada satılmaz. Tarayıcının adres çubuğuna warsimbox.com yazıp bu hesapla girince oradan alabilirsin; seviyen burada da geçerli olur.',
      'The supporter pack is not sold in this app. Type warsimbox.com into your browser’s address bar and sign in with this account to get it there; your level works here too.',
    )}</p>` : '';
    const btn = SUPPORT_ON && !p.offline ? `<button type="button" class="link" data-pf="support">${L('Destekçi paketi', 'Supporter pack')}</button>` : '';
    const tier = accountTier(a);
    const founder = isFounder(a);
    if (!tier) return btn ? `<div class="pf-sup">${btn}</div>` : info;
    const parts: string[] = [];
    if (founder) parts.push(L('Kurucu destekçi', 'Founding supporter'));
    parts.push(L(`${tier}. seviye kalıcı`, `Level ${tier} for good`));
    parts.push(L(`${slotsFor(tier)} kayıt yeri`, `${slotsFor(tier)} save slots`));
    const badge = badgeSvg(tier, '2.2em', founder);
    return `<div class="pf-sup">${badge}<span><b>${tier ? badgeName(tier) : L('Destekçi', 'Supporter')}</b><span class="muted small">${parts.join(' · ')}</span></span>${btn}</div>${info}`;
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

  /** Skor kutucukları (profileStats.ts scoreBox): seçili sekme ve kendi sırası. */
  private scores(p: Profile): string {
    return scoreBox(p, this.scoreTab, true, (m) => this.rankText(p, m));
  }

  /**
   * Ülke ve uçak istatistikleri (2026-12-10, migration 0017): ülke başına oynama süresi, harekât, zafer ve düşürme (ülkesi bilinen,
   * bir dakikadan uzun harekâtlar; erken erişim harekâtları da) ve en çok uçurulan uçaklar (oyuncunun kendi uçaklarının kalkış ve
   * düşürme sayıları, bütün harekâtların toplamı; kalkışa göre). Eski sunucu göndermez: bölüm çizilmez.
   */
  private nationBox(p: Profile): string {
    if (!p.nations && !p.aircraft) return '';
    return `<section class="pf-sec">
        <h3 class="pf-h">${L('Ülke ve uçak istatistikleri', 'Nation and aircraft statistics')}</h3>
        ${flownBox(p.nations, p.aircraft, true)}
        <p class="muted small pf-nnote">${hasNations(p.nations)
          ? L('10 Aralık 2026\'dan beri sayılıyor.', 'Counted since 10 December 2026.')
          : L('10 Aralık 2026\'dan beri sayılıyor; ülke seçerek oynadığın harekâtlar burada görünür.',
            'Counted since 10 December 2026; campaigns you play with a chosen nation appear here.')}</p>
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
        ${s.nations || s.aircraft ? flownBox(s.nations, s.aircraft, true, true) : ''}
        <p class="muted small pf-nnote">${rule} ${L('15 Aralık 2026\'dan beri sayılıyor.', 'Counted since 15 December 2026.')}</p>
      </section>`;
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
        <div class="pf-scores">${this.scores(p)}</div>
        ${p.all || pending ? '' : `<p class="muted small">${L('Henüz skorun yok: hesabınla bir harekât oyna, skorların burada görünür.', 'No scores yet: play a campaign with your account and your scores appear here.')}</p>`}
        ${p.offline ? `<p class="muted small pf-offline">${L('İnternet yok: skorlar son bağlandığın andaki hâli.', 'No internet: these scores are from your last connection.')}</p>` : ''}
        ${pending ? `<p class="small pf-pending">${L(
          `Henüz gönderilmedi (yalnız bu cihazda): ${pendingText(pending)}. İnternete bağlanınca skorlarına ve tabloya eklenir.`,
          `Not sent yet (on this device only): ${pendingText(pending)}. Added to your scores and the leaderboard when you are back online.`,
        )}</p>` : ''}
      </section>`;
    // Skorların ve istatistiklerin altında: ikisini de kapsar
    const visibility = `<section class="pf-sec">
        <label class="login-check pf-public"><input type="checkbox" name="public" ${p.scorePublic ? 'checked' : ''}><span>${L(
          'Skorlarım ve oyuncu profilim herkese açık olsun', 'Show my scores and player profile to everyone',
        )}<small class="muted">${L(
          'Açıkken skor tablosunda görünürsün; hesap seviyene, rozetlerine, skorlarına, ülke ve uçak istatistiklerine oradan bakılabilir. E-postan ve kayıtların hiçbir zaman görünmez. Kapalıyken skorların yine kaydedilir.',
          'When on, you appear on the leaderboard and others can view your account level, badges, scores, and nation and aircraft statistics from there. Your email and saves are never shown. When off, your scores keep counting.',
        )}</small></span></label>
        <div class="login-err hidden pf-public-err"></div>
      </section>`;
    const account = `<section class="pf-sec">
        <h3 class="pf-h">${L('Hesap', 'Account')}</h3>
        ${p.offline ? '' : `<div class="pf-line pf-email"><span class="pf-k">${L('E-posta', 'Email')}</span><span class="small ${p.email ? '' : 'muted'}"${p.email ? ` title="${esc(p.email)}"` : ''}>${p.email ? esc(p.email) : L('Eklenmemiş', 'Not added')}</span>
          <button type="button" class="mini" data-pf="mail">${this.mailOpen ? L('Vazgeç', 'Cancel') : p.email ? L('Düzenle', 'Edit') : L('Ekle', 'Add')}</button></div>`}
        ${mail}
        ${this.discordRow(p)}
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
        <div class="pf-who"><b><span>${esc(a.name)}</span>${tier ? badgeSvg(tier, '1.3em', isFounder(a)) : ''}${a.tester ? testerSvg('1.3em') : ''}${rank ? rankSvg(rank, '1.3em', a.contrib) : ''}</b>${a.tag ? `<span class="pf-tag" title="${L('Arkadaşların seni bu etiketle bulur', 'Friends can find you by this tag')}">${L('Oyuncu etiketi', 'Player tag')} <b>#${esc(a.tag.toUpperCase())}</b></span>` : ''}<span class="pf-facts">${facts}</span></div>
      </div>
      ${scores}
      ${this.nationBox(p)}
      ${visibility}
      ${this.sandboxBox(p)}
      <div class="pf-cols${contrib ? '' : ' one'}">
        ${account}
        ${contrib ? `<section class="pf-sec"><h3 class="pf-h">${L('Katkı', 'Contribution')}</h3>${contrib}</section>` : ''}
      </div>
    </div>`;
    // Yeniden çizilince odak pencerede kalsın (klavye, ekran okuyucu)
    if (!this.pwOpen && !this.mailOpen && !this.delOpen) this.el.querySelector<HTMLButtonElement>('[data-pf="close"]')?.focus({ preventScroll: true });
  }
}
