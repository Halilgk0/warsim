// Günlük görevler penceresi (2026-12-14, görünümü kullanıcıyla kararlaştırıldı; 12-18'de ödül yılbaşı sandığından hangar anahtarına
// döndü). Görevler ve kurallar net/quests.ts, ilerleme ve anahtar alma questStore.ts. Ana menüden (geniş ekranda Geri bildirim'in altındaki
// düğme, dar ekranda üst çubukta simge) ve duraklatma menüsünden açılır.
//
// Görünüm duraklatma menüsünün koyusu (style.css .qb): düz satırlar. İlk taslağın gece mavisi, kurdelesi ve parıltıları kullanıcıya
// "fazla Roblox" geldi, ikincisi "fazla sade": üçüncüde süs konunun kendisinden. İlerleme uçak gövdesine boyanan işaretler gibi
// (düşürmede uçak, saldırıda bomba, üs işlerinde anahtar; büyük hedefte bölmeli gösterge), biten göreve yeşil "TAMAMLANDI" damgası
// (dile göre, altında günün tarihi; bu cihazda ilk görülüşte bir kez vurulur), kartın üstünde öteki pencerelerdeki ışık zinciri.
// Biten görevde "Anahtarı al" (yeşil dolgu: ekranın asıl eylemi), bitmeyende ödül ipucu. Görev değiştirme kullanıcının tasarımı:
// listenin sağ üstündeki "Görev değiştir" değiştirme kipini açar, değişebilecek görevlerde "Anahtarı al"ın yerinde titreyen
// "Değiştir" çıkar, dokunulan görev hemen değişir ve günün hakkı biter. Dün bitip anahtarı alınmamış görevler altta. En altta anahtar
// sayısı ve günlük mağazaya geçiş (oyunun içinde mağaza açılmaz: 3B sahne yalnız ana menüde).

import { QUEST_BY_ID, QUEST_GROUPS, QUEST_KEYS, questDone, questText, type QuestDayState } from '../net/quests';
import { claimQuest, onQuests, questStamped, questView, refreshQuests, rerollQuest, stampQuest, type QuestView } from '../questStore';
import { currentAccount } from '../persist';
import { ApiError, apiMessage } from '../net/api';
import { esc } from './dom';
import { LANG, L } from '../i18n';
import { KEY_ICON, keyCount } from '../hangarKeys';
import { XM_LIGHTS } from './xmas';

/** Görev listesi simgesi (dar ekranda ana menünün üst çubuğu, pencerenin başlığı). */
export const QUEST_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4.5" y="4" width="15" height="17.5" rx="1.6"/><path d="M9 4V2.6h6V4"/><path d="M8 10.3l1.5 1.5 2.7-2.9M8 16l1.5 1.5 2.7-2.9M14.6 10.6h2.6M14.6 16.3h2.6"/></svg>';

/** Hedefin birimi (tanımda yazılı; kalanlar adet). */
const UNIT: Readonly<Record<string, string>> = { 'agir-yuk': 'kg', 'maden-ocagi': 'kr' };

/**
 * İlerleme işaretleri: pilotların gövdeye boyadığı düşürme ve görev işaretleri gibi (uçak üstten, bomba yandan). Bir satırda en çok
 * MARKS_MAX işaret; hedefi daha büyük görev (kg, kr) bölmeli göstergeyle.
 */
type Glyph = 'p' | 'b' | 'w' | 's' | 'c';
const GLYPHS: Readonly<Record<Glyph, string>> = {
  p: 'M12 1.5C13.3 1.5 14 2.6 14 4V7.5L21.8 8.9C22.6 9.05 23 9.7 23 10.5V11.3C23 12.1 22.5 12.6 21.7 12.6L14 13.2V17.4L17.2 18C17.7 18.1 18 18.5 18 19V19.7C18 20.2 17.6 20.6 17.1 20.6L13.2 21 12 22 10.8 21 6.9 20.6C6.4 20.6 6 20.2 6 19.7V19C6 18.5 6.3 18.1 6.8 18L10 17.4V13.2L2.3 12.6C1.5 12.6 1 12.1 1 11.3V10.5C1 9.7 1.4 9.05 2.2 8.9L10 7.5V4C10 2.6 10.7 1.5 12 1.5Z',
  b: 'M7 8H15.5C19.4 8 22.5 9.8 22.5 12S19.4 16 15.5 16H7L4.8 14.3V9.7ZM1.5 6.5H4.4L6.8 9.6V14.4L4.4 17.5H1.5L3 13.8V10.2Z',
  w: 'M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z',
  s: 'M12 2l1.53 6.3 5.54-3.37-3.37 5.54L22 12l-6.3 1.53 3.37 5.54-5.54-3.37L12 22l-1.53-6.3-5.54 3.37 3.37-5.54L2 12l6.3-1.53-3.37-5.54 5.54 3.37z',
  c: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zm0 2.6a6.4 6.4 0 1 1 0 12.8 6.4 6.4 0 0 1 0-12.8zM12 8.4a3.6 3.6 0 1 0 0 7.2 3.6 3.6 0 0 0 0-7.2z',
};
/** Grubun işareti (düşürme uçak, saldırı bomba, üs işi anahtar); ayrık görevler kendi işaretiyle. */
const GROUP_GLYPH: Readonly<Record<string, Glyph>> = { hava: 'p', saldiri: 'b', us: 'w' };
const QUEST_GLYPH: Readonly<Record<string, Glyph>> = { 'havai-fisek': 's', 'uretim-bandi': 'p', 'kale-duvari': 'p', 'maden-ocagi': 'c' };
const MARKS_MAX = 10;
const glyphOf = (id: string): Glyph => QUEST_GLYPH[id] ?? GROUP_GLYPH[QUEST_BY_ID[id]?.group ?? ''] ?? 'p';
const DEFS = `<svg class="qb-defs" aria-hidden="true">${(Object.keys(GLYPHS) as Glyph[])
  .map((k) => `<symbol id="qbg-${k}" viewBox="0 0 24 24"><path d="${GLYPHS[k]}"${k === 'c' ? ' fill-rule="evenodd"' : ''}/></symbol>`).join('')}</svg>`;
const mark = (g: Glyph, on: boolean): string => `<svg${on ? ' class="on"' : ''}><use href="#qbg-${g}"/></svg>`;

const num = (v: number): string => v.toLocaleString(LANG === 'en' ? 'en-US' : 'tr-TR');
const lang = (): 'tr' | 'en' => (LANG === 'en' ? 'en' : 'tr');

/** Damganın tarihi: görev günü (Türkiye saatiyle; net/quests.ts questDay), "14 ARALIK" / "14 DEC". */
function stampDate(day: number): string {
  const at = new Date(day * 86400000);
  const tr = at.toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', timeZone: 'UTC' }).toLocaleUpperCase('tr-TR');
  const en = at.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' }).toUpperCase();
  return L(tr, en);
}

/** Anahtarı alınabilecek görev sayısı (bugün ve dün; ana menü ve duraklatma menüsündeki sayı). */
export function questsReady(v: QuestView | null = questView()): number {
  if (!v) return 0;
  let n = 0;
  for (const d of [v.today, ...v.earlier]) for (const id of d.picks) if (questDone(d, id) && !d.claimed.includes(id)) n++;
  return n;
}

/**
 * Bugünün üç görevi işaret olarak (ana menüdeki görevler düğmesi; pencerenin işaretleriyle aynı, yolları satır içinde: pencere
 * açılmadan sembolleri sayfada yok). Biten görev yeşil. Misafirde grupların işaretleri, hepsi soluk.
 */
export function questMarks(v: QuestView | null = questView()): string {
  const items: [Glyph, boolean][] = v
    ? v.today.picks.map((id) => [glyphOf(id), questDone(v.today, id)])
    : QUEST_GROUPS.map((g) => [GROUP_GLYPH[g], false]);
  return `<span class="mm-qmarks" aria-hidden="true">${items
    .map(([g, on]) => `<svg viewBox="0 0 24 24"${on ? ' class="on"' : ''}><path d="${GLYPHS[g]}"${g === 'c' ? ' fill-rule="evenodd"' : ''}/></svg>`).join('')}</span>`;
}

/** Görevler düğmesinin ipucu: bugün kaç görev bitti (misafirde yalnız ad). */
export function questMarksTitle(v: QuestView | null = questView()): string {
  if (!v) return L('Günlük görevler', 'Daily quests');
  const n = v.today.picks.filter((id) => questDone(v.today, id)).length;
  return L(`Günlük görevler: bugün ${n} / ${v.today.picks.length} bitti`, `Daily quests: ${n} / ${v.today.picks.length} done today`);
}

/** Günün bitmesine kalan süre (saat ve dakika). */
export function questClock(ms: number): string {
  const m = Math.max(1, Math.ceil(ms / 60000));
  const h = Math.floor(m / 60);
  return h > 0 ? L(`${h} sa ${m % 60} dk`, `${h} h ${m % 60} min`) : L(`${m} dk`, `${m} min`);
}

/** Bugünün değiştirilebilecek görevleri: bitmemiş ve anahtarı alınmamış (sunucu da böyle sınar: quests.ts rerollPick). */
function swappable(v: QuestView): string[] {
  return v.today.picks.filter((id) => !questDone(v.today, id) && !v.today.claimed.includes(id));
}

/**
 * Görev biter bitmez haber ver (oyunun içinde kısa bildirim; game.ts bağlar). Açılışta zaten bitmiş olanlar ve hesap değişince
 * gelenler haber verilmez.
 */
export function watchQuestDone(f: (title: string) => void): void {
  let who = '';
  let seen = new Set<string>();
  onQuests(() => {
    const acc = currentAccount();
    const v = questView();
    if (!acc || !v) return;
    const now = new Set(v.today.picks.filter((id) => questDone(v.today, id)).map((id) => `${v.today.day}:${id}`));
    const me = `${acc.key}:${acc.created}:${v.today.day}`;
    if (me !== who) {
      who = me;
      seen = now;
      return;
    }
    for (const k of now) {
      if (seen.has(k)) continue;
      const q = QUEST_BY_ID[k.slice(k.indexOf(':') + 1)];
      if (q) f(q.title[lang()]);
    }
    seen = now;
  });
}

export class QuestBox {
  isOpen = false;
  /** Günlük mağaza (game.ts bağlar; oyunun içinde yok). */
  onShop: (() => void) | null = null;
  /** Misafir: giriş penceresi. */
  onLogin: (() => void) | null = null;
  /** Pencere kapandı (duraklatma menüsündeki sayı yenilenir). */
  onClose: (() => void) | null = null;
  private readonly el: HTMLElement;
  private off: (() => void) | null = null;
  private clockTimer = 0;
  private flashTimer = 0;
  /** Oyunun içinden açıldı (mağaza düğmesi yerine bilgi). */
  private inGame = false;
  /** Sunucudan ilk yanıt bekleniyor (bağlantı uyarısı hemen çıkmasın, damga vurulmasın). */
  private loading = false;
  /** İstek süren görev (gün:kimlik). */
  private busy = '';
  /** Değiştirme kipi: değişebilecek görevlerde titreyen "Değiştir". */
  private changing = false;
  private notice = '';
  /** Az önce değişen ya da anahtarı alınan satır (gün:sıra): kısa aydınlanma. */
  private flash = '';
  /** Liste ve alt kısmın son yazılan içeriği (put). */
  private readonly shown = new WeakMap<HTMLElement, string>();

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'questbox';
    this.el.className = 'qb hidden';
    (document.getElementById('mainmenu') ?? document.body).after(this.el);
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.escape();
      e.stopPropagation();
    });
  }

  open(inGame = false): void {
    this.inGame = inGame;
    this.isOpen = true;
    this.notice = '';
    this.busy = '';
    this.changing = false;
    this.el.classList.toggle('ig', inGame);
    this.el.classList.remove('hidden');
    this.el.innerHTML = this.html();
    this.loading = !!currentAccount();
    this.render();
    this.off?.();
    this.off = onQuests(() => this.render());
    if (this.loading) {
      void refreshQuests().finally(() => {
        this.loading = false;
        if (this.isOpen) this.render();
      });
    }
    window.clearInterval(this.clockTimer);
    this.clockTimer = window.setInterval(() => this.renderClock(), 15000);
    this.el.querySelector<HTMLElement>('.qb-card')?.focus({ preventScroll: true });
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.changing = false;
    this.el.classList.add('hidden');
    this.off?.();
    this.off = null;
    window.clearInterval(this.clockTimer);
    this.onClose?.();
  }

  /** Esc ve geri tuşu: değiştirme kipi açıksa önce ondan çıkar, sonra pencereyi kapatır. */
  escape(): void {
    if (this.changing) {
      this.changing = false;
      this.render();
      return;
    }
    this.close();
  }

  /** Hesap değişti (giriş, çıkış, anahtar sayısı). */
  refresh(): void {
    if (this.isOpen) this.render();
  }

  // ------------------------------------------------------------------ arayüz

  private html(): string {
    return `<div class="qb-card" tabindex="-1" role="dialog" aria-label="${L('Günlük görevler', 'Daily quests')}">${XM_LIGHTS}${DEFS}
      <div class="qb-head">
        <div><h2>${QUEST_ICON}<span>${L('Günlük görevler', 'Daily quests')}</span></h2>
          <p><span class="qb-why">${L('Biten her görev bir hangar anahtarı kazandırır.', 'Each finished quest earns a hangar key.')}</span> <span class="qb-clock"></span></p></div>
        <button class="close" data-qb="close" title="${L('Kapat (Esc)', 'Close (Esc)')}" aria-label="${L('Kapat', 'Close')}">✕</button>
      </div>
      <div class="qb-list"></div>
      <div class="qb-foot"></div>
    </div>`;
  }

  private render(): void {
    if (!this.isOpen) return;
    this.renderClock();
    const list = this.el.querySelector<HTMLElement>('.qb-list');
    const foot = this.el.querySelector<HTMLElement>('.qb-foot');
    if (!list || !foot) return;
    const v = questView();
    if (!v) {
      this.changing = false;
      this.put(list, `<div class="qb-guest"><p>${L('Günlük görevler hesaba bağlıdır: görev almak ve anahtar kazanmak için giriş yap.', 'Daily quests belong to your account: log in to get quests and earn keys.')}</p>
        <button class="primary" data-qb="login">${L('Giriş yap', 'Log in')}</button></div>`);
      this.put(foot, '');
      return;
    }
    const can = swappable(v);
    // Hak bitti (başka cihazda da olabilir), değişecek görev kalmadı ya da bağlantı gitti: kip kapanır
    if (this.changing && !this.busy && (v.today.rerolled || !v.synced || !can.length)) this.changing = false;
    const notes: string[] = [];
    if (this.notice) notes.push(`<p class="qb-note bad">${esc(this.notice)}</p>`);
    if (!v.synced && !this.loading) notes.push(`<p class="qb-note">${L('Sunucuya ulaşılamadı: ilerleme bu cihazda sayılıyor, anahtarlar bağlantı gelince alınır.', 'Could not reach the server: progress is counted on this device; keys can be collected once you are back online.')}</p>`);
    const done = v.today.picks.filter((id) => questDone(v.today, id)).length;
    // Listenin sağ üstü: değiştirme kipini açan düğme; kipteyken Vazgeç; hak kullanıldıysa ne zaman yenileneceği
    let tool = '';
    if (v.today.rerolled) tool = `<span class="qb-used">${L('Yarın yine değiştirebilirsin', 'You can change one again tomorrow')}</span>`;
    else if (this.changing) tool = `<button class="qb-mode on" data-qb="mode" ${this.busy ? 'disabled' : ''}>${L('Vazgeç', 'Cancel')}</button>`;
    else if (can.length) {
      tool = `<button class="qb-mode" data-qb="mode" ${v.synced ? '' : 'disabled'}
        title="${L('Günde bir görevi aynı türden başka bir görevle değiştirebilirsin', 'Once a day you can swap a quest for another of the same kind')}">${L('Görev değiştir', 'Change a quest')}</button>`;
    }
    let html = `${notes.join('')}<div class="qb-sec"><b>${L('Bugün', 'Today')}</b><span>${L(`${done} / ${v.today.picks.length} bitti`, `${done} / ${v.today.picks.length} done`)}</span>${tool}</div>`;
    if (this.changing) {
      html += `<p class="qb-hint">${L('Değiştireceğin göreve dokun: yerine aynı türden başka bir görev gelir, bugün yaptıkların ona da sayılır. Günde bir kez.', 'Tap the quest to change: another quest of the same kind takes its place, and what you did today counts toward it too. Once a day.')}</p>`;
    }
    html += v.today.picks.map((id, i) => this.row(v, v.today, id, i, true)).join('');
    for (const d of v.earlier) {
      const left = d.picks.filter((id) => questDone(d, id) && !d.claimed.includes(id));
      if (!left.length) continue;
      html += `<div class="qb-sec"><b>${L('Dünden kalan', 'From yesterday')}</b><span>${L('anahtarını bugün alabilirsin', 'collect the key today')}</span></div>`;
      html += left.map((id) => this.row(v, d, id, d.picks.indexOf(id), false)).join('');
    }
    this.put(list, html);
    this.stamp(list);
    const keys = keyCount();
    const own = keys > 0
      ? L(`<b>${keys}</b> hangar anahtarın var`, `You have <b>${keys}</b> hangar ${keys === 1 ? 'key' : 'keys'}`)
      : L('Hangar anahtarın yok', 'No hangar keys yet');
    this.put(foot, `<span class="qb-own"><img class="qb-key" src="${KEY_ICON}" alt=""><span>${own}</span></span>
      ${this.inGame
    ? `<span class="qb-later">${L('Görünümler ana menüdeki günlük mağazada', 'Looks are in the daily shop in the main menu')}</span>`
    : `<button class="qb-open" data-qb="shop">${L('Günlük mağaza', 'Daily shop')}</button>`}
      <p class="qb-rule">${L('Görevler harekâtta sayılır; senaryolarda ve Basic sandbox modunda sayılmaz.', 'Quests count in campaigns, not in scenarios or Basic sandbox mode.')}</p>`);
  }

  /** İçerik değiştiyse yaz (aynısı yeniden yazılmaz: sunucu yanıtı gelince düğme dokunuşun ortasında yenilenmesin). */
  private put(el: HTMLElement, html: string): void {
    if (this.shown.get(el) === html) return;
    this.shown.set(el, html);
    el.innerHTML = html;
  }

  /**
   * Damga bu cihazda ilk görülüşte bir kez vurulur (sırayla, araya kısa bekleme). Sınıf şablona yazılmaz: sonraki çizimler aynı
   * içerikte listeyi yeniden yazmaz, vuruş yarıda kalmaz; liste başka nedenle yeniden yazılırsa damga yerinde görünür. Sunucunun
   * ilk yanıtı beklenirken damga gizli bekler (yanıtla liste yeniden yazılıp vuruş kesilmesin).
   */
  private stamp(list: HTMLElement): void {
    let n = 0;
    for (const el of list.querySelectorAll<HTMLElement>('.qb-stamp:not(.old)')) {
      const day = Number(el.dataset.day);
      const id = el.dataset.id ?? '';
      if (el.classList.contains('slam') || questStamped(day, id)) continue;
      if (this.loading) {
        el.classList.add('wait');
        continue;
      }
      el.classList.remove('wait');
      el.style.animationDelay = `${(0.15 + n++ * 0.38).toFixed(2)}s`;
      el.classList.add('slam');
      stampQuest(day, id);
    }
  }

  private row(v: QuestView, d: QuestDayState, id: string, i: number, today: boolean): string {
    const q = QUEST_BY_ID[id];
    if (!q) return '';
    const have = d.progress[id] ?? 0;
    const done = questDone(d, id);
    const got = d.claimed.includes(id);
    const key = `${d.day}:${id}`;
    const unit = UNIT[id] ? ` ${UNIT[id]}` : '';
    // Değiştirme kipinde bugünün bitmemiş görevi değişebilir (satırın tamamı dokunulur); ötekiler soluk ve eylemsiz
    const swap = this.changing && today && !done && !got;
    const cls = ['qb-row'];
    if (done) cls.push('done');
    if (got) cls.push('got');
    if (this.changing) cls.push(swap ? 'can' : 'off');
    if (this.flash === `${d.day}:${i}`) cls.push('flash');
    let act = '';
    if (swap) {
      act = this.busy === key
        ? `<button class="qb-swap" disabled>${L('Değişiyor…', 'Changing…')}</button>`
        : `<button class="qb-swap" data-qb="swap" data-id="${id}" ${this.busy ? 'disabled' : ''}>${L('Değiştir', 'Change')}</button>`;
    } else if (this.changing) act = '';
    else if (got) act = `<span class="qb-got">${L('Anahtar alındı', 'Key collected')}</span>`;
    else if (done) {
      act = this.busy === key
        ? `<button class="primary qb-claim" disabled>${L('Alınıyor…', 'Collecting…')}</button>`
        : `<button class="primary qb-claim" data-qb="claim" data-day="${d.day}" data-id="${id}" ${v.synced && !this.busy ? '' : 'disabled'}>${L('Anahtarı al', 'Collect key')}</button>`;
    } else act = `<span class="qb-prize"><img class="qb-key" src="${KEY_ICON}" alt=""><span>${L(`${QUEST_KEYS} anahtar`, `${QUEST_KEYS} key`)}</span></span>`;
    // İlerleme: hedef küçükse işaretler (biri bir düşürme, bir yapı…), büyükse bölmeli gösterge
    const g = glyphOf(id);
    const prog = q.target <= MARKS_MAX
      ? `<span class="qb-marks" aria-hidden="true">${Array.from({ length: q.target }, (_, k) => mark(g, k < have)).join('')}</span>`
      : `<span class="qb-gauge" aria-hidden="true">${mark(g, have > 0)}<i class="qb-bar"><u style="width:${Math.min(100, (have / q.target) * 100).toFixed(1)}%"></u></i></span>`;
    // Damga: dile göre yazı, altında görevin günü. Anahtarı alınmamışsa ve bu cihazda ilk kez görülüyorsa vurulur (stamp; şablon
    // damganın görülüp görülmediğine bakmaz, yoksa vuruştan sonraki ilk çizim listeyi yeniden yazıp vuruşu keserdi)
    const stamp = done
      ? `<span class="qb-stamp${got ? ' old' : ''}" data-day="${d.day}" data-id="${id}" aria-hidden="true"><span><b>${L('TAMAMLANDI', 'COMPLETED')}</b><small>${stampDate(d.day)}</small></span></span>`
      : '';
    const tap = swap && !this.busy ? ` data-qb="swap" data-id="${id}"` : '';
    // Titreme her satırda kendi gecikmesiyle (düğmeler birlikte sallanmasın)
    return `<div class="${cls.join(' ')}"${tap} style="--d:${(i * -0.11).toFixed(2)}s">
      <div class="qb-main"><b class="qb-t">${esc(q.title[lang()])}</b>
        <p>${esc(questText(q, lang()))}</p>
        <div class="qb-prog">${prog}<span class="qb-n">${num(have)} / ${num(q.target)}${unit}</span></div>${stamp}</div>
      <div class="qb-act">${act}</div></div>`;
  }

  private renderClock(): void {
    const el = this.el.querySelector<HTMLElement>('.qb-clock');
    const v = questView();
    if (el) el.textContent = v ? L(`Yeni görevler ${questClock(v.left)} sonra.`, `New quests in ${questClock(v.left)}.`) : '';
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    if (t === this.el) {
      this.close();
      return;
    }
    const b = t.closest<HTMLElement>('[data-qb]');
    if (!b || (b as HTMLButtonElement).disabled) return;
    switch (b.dataset.qb) {
      case 'close':
        this.close();
        return;
      case 'login':
        this.onLogin?.();
        return;
      case 'shop':
        this.close();
        this.onShop?.();
        return;
      case 'claim':
        void this.claim(Number(b.dataset.day), b.dataset.id ?? '');
        return;
      case 'mode':
        if (this.busy) return;
        this.changing = !this.changing;
        this.notice = '';
        this.render();
        // Kısa ekranda değişebilecek görev listenin altında kalabilir (780×300)
        if (this.changing) this.el.querySelector<HTMLElement>('.qb-row.can')?.scrollIntoView({ block: 'nearest' });
        return;
      case 'swap':
        if (this.changing) void this.swap(b.dataset.id ?? '');
    }
  }

  private async claim(day: number, id: string): Promise<void> {
    if (this.busy) return;
    const v = questView();
    const d = v && [v.today, ...v.earlier].find((x) => x.day === day);
    const i = d ? d.picks.indexOf(id) : -1;
    this.busy = `${day}:${id}`;
    this.notice = '';
    this.render();
    try {
      await claimQuest(day, id);
      this.flashRow(`${day}:${i}`);
    } catch (e) {
      this.fail(e);
    } finally {
      this.busy = '';
      this.render();
    }
  }

  /** Dokunulan görev hemen değişir; kip kapanır, günün hakkı biter (başarısızsa da kip kapanır, neden yazılır). */
  private async swap(id: string): Promise<void> {
    if (this.busy) return;
    const v = questView();
    if (!v) return;
    const i = v.today.picks.indexOf(id);
    this.busy = `${v.today.day}:${id}`;
    this.notice = '';
    this.render();
    try {
      await rerollQuest(id);
      this.flashRow(`${v.today.day}:${i}`);
    } catch (e) {
      this.fail(e);
    } finally {
      this.busy = '';
      this.changing = false;
      this.render();
    }
  }

  private flashRow(key: string): void {
    this.flash = key;
    window.clearTimeout(this.flashTimer);
    // Aydınlanma bir kez oynar: sonraki çizimlerde (sayaç, yanıt) yeniden başlamasın
    this.flashTimer = window.setTimeout(() => (this.flash = ''), 1400);
  }

  private fail(e: unknown): void {
    this.notice = e instanceof ApiError ? apiMessage(e.code) : L('Bir sorun çıktı; biraz sonra yeniden dene.', 'Something went wrong; try again shortly.');
  }
}
