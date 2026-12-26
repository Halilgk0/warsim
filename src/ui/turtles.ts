// Zümrüt Kaplumbağa (2026-12-11, kullanıcı tasarımı): satın alınan oyun parası. Simge "keskin bronz": yukarıdan bakılan deniz
// kaplumbağası, sırtı zümrüt kesim taş, gövde ve ok açılı yüzgeçler eskitilmiş bronz (pah, kazınmış panel çizgisi, kubbeli perçin;
// büyük boyda ince metal tanesi). Bu pencere yalnız kaplumbağa paketlerini satar (kullanıcı kararı: kayıt yeri kiralama kayıt
// listesinde, savesList.ts; hangar anahtarı günlük mağazada, shop.ts). Bakiye ve harcama sunucuda (persist.ts buyTurtles / spendTurtles,
// worker turtleBuy / turtleSpend). Yalnız ana sitede: Google Play uygulamasında (Play kuralı), eski adreste ve erken erişimde yok.
//
// Ödeme (2026-12-12): satıcı Xsolla, ödeme sayfası yeni sekmede. Kaplumbağaları Xsolla'nın sunucumuza gönderdiği onay ekler; oyuncu
// oyunun sekmesine dönünce hesap yenilenir ve bakiye artınca pencere bunu yazar. Masaüstü uygulamasında sayfa bilgisayarın
// tarayıcısında açılır (uygulama boş sekme açtırmaz); tarayıcı yeni sekmeyi engellerse pencere sayfanın düğmesini gösterir.

import { L, LANG } from '../i18n';
import { EARLY, TURTLES } from '../edition';
import { DESKTOP, IN_PLAY_APP } from '../platform';
import { OLD_SITE, apiMessage } from '../net/api';
import { TURTLE_PACKS, type TurtlePackId } from '../net/shared';
import { buyTurtles, currentAccount, refreshSession, turtleBalance, turtleSales, watchAccount, type Account, type TurtleSales } from '../persist';
import { legalUrl } from '../yasal/liste';
import { esc } from './dom';

/** Kaplumbağa mağazası bu sitede var mı. */
export const TURTLES_ON = TURTLES && !IN_PLAY_APP && !OLD_SITE && !EARLY;
export const TURTLE_NAME = L('Zümrüt Kaplumbağa', 'Emerald Turtle');
export const fmtTurtles = (n: number): string => n.toLocaleString(LANG === 'en' ? 'en-GB' : 'tr-TR');
/** Para tutarı, ödeme sayfasının yazdığı gibi: ₺99,99 · €1.99 · $1.99. */
const fmtMoney = (cents: number, currency: string): string =>
  new Intl.NumberFormat(LANG === 'en' ? 'en-US' : 'tr-TR', { style: 'currency', currency, currencyDisplay: 'narrowSymbol' }).format(cents / 100);

// ------------------------------------------------------------------ simge

const LD = (() => { const x = -0.6, y = -0.8, n = Math.hypot(x, y); return [x / n, y / n] as const; })();
const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a: string, b: string, t: number): string => {
  const A = hex(a), B = hex(b);
  const k = Math.max(0, Math.min(1, t));
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join('');
};
const ramp = (stops: string[]) => (t: number): string => {
  const k = Math.max(0, Math.min(1, t)) * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(k));
  return mix(stops[i], stops[i + 1], k - i);
};
type P = [number, number];
const pts = (a: P[]) => a.map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join(' ');
const shade = (nx: number, ny: number) => 0.5 + 0.5 * (nx * LD[0] + ny * LD[1]);
const BRZ = ramp(['#130a03', '#3f280f', '#7f5826', '#c0924e', '#f2d9a2']);
const EM1 = ramp(['#000c07', '#022a1b', '#0b5c3d', '#1a8c5c']);
const EM2 = ramp(['#011c13', '#074a33', '#138856', '#36c98a']);
const EDGE = '#090502';
let uid = 0;

/** Kenar pahı: ışığa bakan kenar parlak, karşısı gölge. */
function bevel(poly: P[], k = 1.1): string {
  const c: P = poly.reduce<P>((a, p) => [a[0] + p[0] / poly.length, a[1] + p[1] / poly.length], [0, 0]);
  const inset = poly.map(([x, y]): P => { const dx = c[0] - x, dy = c[1] - y, n = Math.hypot(dx, dy) || 1; return [x + (dx / n) * k, y + (dy / n) * k]; });
  let s = '';
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    let nx = b[1] - a[1], ny = -(b[0] - a[0]);
    const n = Math.hypot(nx, ny) || 1;
    nx /= n; ny /= n;
    if (nx * ((a[0] + b[0]) / 2 - c[0]) + ny * ((a[1] + b[1]) / 2 - c[1]) < 0) { nx = -nx; ny = -ny; }
    const d = nx * LD[0] + ny * LD[1];
    if (Math.abs(d) < 0.15) continue;
    const p = inset[i], q = inset[(i + 1) % poly.length];
    s += `<line x1="${p[0].toFixed(2)}" y1="${p[1].toFixed(2)}" x2="${q[0].toFixed(2)}" y2="${q[1].toFixed(2)}" stroke="${d > 0 ? '#ffeec4' : '#000'}" stroke-width="${d > 0 ? 1.1 : 1.3}" opacity="${((d > 0 ? 0.75 : 0.45) * Math.min(1, Math.abs(d) + 0.2)).toFixed(2)}" stroke-linecap="round"/>`;
  }
  return s;
}
const rivet = (x: number, y: number, r = 1.35) =>
  `<circle cx="${(x + 0.55).toFixed(2)}" cy="${(y + 0.6).toFixed(2)}" r="${r}" fill="#1a0e04" opacity="0.8"/><circle cx="${x.toFixed(2)}" cy="${y.toFixed(2)}" r="${(r * 0.9).toFixed(2)}" fill="#b98c4b"/>`
  + `<circle cx="${(x - r * 0.3).toFixed(2)}" cy="${(y - r * 0.32).toFixed(2)}" r="${(r * 0.38).toFixed(2)}" fill="#fff1cf"/>`;
const groove = (a: P, b: P) =>
  `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="#0e0702" stroke-width="1.15" opacity="0.9"/>`
  + `<line x1="${a[0] + 0.7}" y1="${a[1] + 0.75}" x2="${b[0] + 0.7}" y2="${b[1] + 0.75}" stroke="#f0d49a" stroke-width="0.6" opacity="0.4"/>`;

/** Kaplumbağa simgesi (SVG). tex: bronzda metal tanesi (yalnız büyük boyda; küçükte kumlu görünür). */
export function turtleSvg(px: number, tex = px >= 64): string {
  const id = `zk${uid++}`;
  const cx = 120, cy = 126, W = 44, H = 58, k = 18;
  const O: P[] = [[cx - W + k, cy - H], [cx + W - k, cy - H], [cx + W, cy - H + k], [cx + W, cy + H - k], [cx + W - k, cy + H], [cx - W + k, cy + H], [cx - W, cy + H - k], [cx - W, cy - H + k]];
  const sc = (s: number) => O.map(([x, y]): P => [cx + (x - cx) * s, cy + (y - cy) * s]);
  const I1 = sc(0.72), I2 = sc(0.46);
  const ol = (p: P[], w = 1.5) => `<polygon points="${pts(p)}" fill="none" stroke="${EDGE}" stroke-width="${w}" stroke-linejoin="miter"/>`;
  let s = `<defs>
    <linearGradient id="${id}t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2fcf89"/><stop offset="0.45" stop-color="#0f7a4e"/><stop offset="1" stop-color="#032a1b"/></linearGradient>
    <linearGradient id="${id}b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe6b6"/><stop offset="0.3" stop-color="#c8994f"/><stop offset="0.65" stop-color="#6e4919"/><stop offset="1" stop-color="#211305"/></linearGradient>
    ${tex ? `<filter id="${id}n" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="1.3 0.45" numOctaves="2" seed="11" result="n"/>
      <feColorMatrix in="n" type="saturate" values="0" result="g"/>
      <feComponentTransfer in="g" result="g2"><feFuncR type="linear" slope="0.34" intercept="0.76"/><feFuncG type="linear" slope="0.34" intercept="0.76"/><feFuncB type="linear" slope="0.34" intercept="0.76"/><feFuncA type="linear" slope="0" intercept="1"/></feComponentTransfer>
      <feBlend in="SourceGraphic" in2="g2" mode="multiply" result="m"/><feComposite in="m" in2="SourceGraphic" operator="in"/></filter>` : ''}
  </defs>`;
  let metal = '';
  const fin = (sx: number, root1: P, tip: P, aft: P, root2: P, rivets: number) => {
    const m: P = [(root1[0] + root2[0]) / 2, (root1[1] + root2[1]) / 2];
    const nrm = (a: P, b: P): P => { const nx = (b[1] - a[1]) * sx, ny = -(b[0] - a[0]) * sx; const n = Math.hypot(nx, ny) || 1; return [nx / n, ny / n]; };
    const f1 = nrm(root1, tip), f2 = nrm(tip, aft);
    let o = `<polygon points="${pts([root1, tip, m])}" fill="${BRZ(0.3 + 0.65 * shade(f1[0], f1[1]))}"/>`;
    o += `<polygon points="${pts([m, tip, aft, root2])}" fill="${BRZ(0.08 + 0.42 * shade(f2[0], f2[1]))}"/>`;
    o += groove(m, tip);
    for (let i = 1; i <= rivets; i++) { const t = i / (rivets + 1); o += rivet(m[0] + (tip[0] - m[0]) * t, m[1] + (tip[1] - m[1]) * t + 3.6); }
    return o + bevel([root1, tip, aft, root2]) + ol([root1, tip, aft, root2]);
  };
  for (const sx of [-1, 1]) {
    const X = (d: number) => cx + sx * d;
    metal += fin(sx, [X(W - 2), cy - H + 16], [X(W + 64), cy + 6], [X(W + 50), cy + 16], [X(W - 2), cy - 6], 3);
    metal += fin(sx, [X(W - 8), cy + H - 20], [X(W + 22), cy + H + 10], [X(W + 12), cy + H + 16], [X(W - 14), cy + H - 4], 1);
  }
  const tail: P[] = [[cx - 7, cy + H - 2], [cx, cy + H + 22], [cx + 7, cy + H - 2]];
  metal += `<polygon points="${pts([tail[0], tail[1], [cx, cy + H - 2]])}" fill="${BRZ(0.7)}"/><polygon points="${pts([[cx, cy + H - 2], tail[1], tail[2]])}" fill="${BRZ(0.22)}"/>` + ol(tail);
  const hy = cy - H;
  const head: P[] = [[cx - 13, hy + 6], [cx - 14, hy - 10], [cx - 7, hy - 26], [cx, hy - 32], [cx + 7, hy - 26], [cx + 14, hy - 10], [cx + 13, hy + 6]];
  metal += `<polygon points="${pts([head[0], head[1], head[2], head[3], [cx, hy + 6]])}" fill="${BRZ(0.82)}"/>`;
  metal += `<polygon points="${pts([[cx, hy + 6], head[3], head[4], head[5], head[6]])}" fill="${BRZ(0.3)}"/>`;
  metal += groove([cx, hy - 29], [cx, hy + 3]) + bevel(head) + ol(head);
  const bez = O.map(([x, y]): P => [cx + (x - cx) * 1.09, cy + (y - cy) * 1.09]);
  metal += `<polygon points="${pts(bez)}" fill="url(#${id}b)" stroke="${EDGE}" stroke-width="1.7" stroke-linejoin="miter"/>` + bevel(bez, 1.2);
  for (const [x, y] of bez) { const dx = cx - x, dy = cy - y, n = Math.hypot(dx, dy); metal += rivet(x + (dx / n) * 3.4, y + (dy / n) * 3.4, 1.3); }
  s += tex ? `<g filter="url(#${id}n)">${metal}</g>` : metal;
  // Zümrüt: koyu dip, canlı yüzler, keskin yüzey kenarları
  for (let i = 0; i < 8; i++) {
    const a = O[i], b = O[(i + 1) % 8];
    const nx = b[1] - a[1], ny = -(b[0] - a[0]), n = Math.hypot(nx, ny);
    s += `<polygon points="${pts([a, b, I1[(i + 1) % 8], I1[i]])}" fill="${EM1(shade(nx / n, ny / n))}"/>`;
  }
  for (let i = 0; i < 8; i++) {
    const a = I1[i], b = I1[(i + 1) % 8];
    const nx = b[1] - a[1], ny = -(b[0] - a[0]), n = Math.hypot(nx, ny);
    s += `<polygon points="${pts([a, b, I2[(i + 1) % 8], I2[i]])}" fill="${EM2(shade(nx / n, ny / n))}"/>`;
  }
  s += `<polygon points="${pts(I2)}" fill="url(#${id}t)"/>`;
  s += `<polygon points="${pts([I2[4], I2[5], [cx, cy + 6]])}" fill="#011a10" opacity="0.35"/><polygon points="${pts([I2[0], I2[7], [cx - 4, cy - 10]])}" fill="#bfffe0" opacity="0.16"/>`;
  const edge = (a: P, b: P, op: number) => `<line x1="${a[0].toFixed(2)}" y1="${a[1].toFixed(2)}" x2="${b[0].toFixed(2)}" y2="${b[1].toFixed(2)}" stroke="#8ff0c2" stroke-width="0.6" opacity="${op.toFixed(2)}"/>`;
  for (let i = 0; i < 8; i++) {
    const a = O[i], b = O[(i + 1) % 8];
    const nx = b[1] - a[1], ny = -(b[0] - a[0]), n = Math.hypot(nx, ny);
    const lit = shade(nx / n, ny / n);
    s += edge(O[i], I1[i], 0.25) + edge(I1[i], I2[i], 0.3) + edge(I1[i], I1[(i + 1) % 8], 0.15 + 0.4 * lit) + edge(I2[i], I2[(i + 1) % 8], 0.2 + 0.45 * lit);
  }
  s += `<polygon points="${pts(O)}" fill="none" stroke="#000a06" stroke-width="1.2"/>`;
  s += `<polygon points="${pts([[I2[7][0] + 3, I2[7][1] + 3], [I2[0][0] + 7, I2[0][1] + 2], [I2[0][0] + 14, I2[0][1] + 2], [I2[6][0] + 3, I2[6][1] - 7]])}" fill="#e6fff2" opacity="0.14"/>`;
  s += `<polyline points="${pts([O[6], O[7], O[0], O[1]])}" fill="none" stroke="#9cf5c9" stroke-width="0.9" opacity="0.5"/>`;
  return `<svg class="zk-ic" viewBox="8 26 224 200" width="${px}" height="${px}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">${s}</svg>`;
}

/** Fiyat etiketi: simge + miktar. */
export const turtlePrice = (n: number, px = 18): string => `<span class="zk-price">${turtleSvg(px, false)}<b>${fmtTurtles(n)}</b></span>`;

// ------------------------------------------------------------------ mağaza penceresi

/** Paketin yığın görünüşü: küçükten büyüğe 1–4 simge. */
function pile(i: number): string {
  const pos = [[0, 0], [-30, 12], [30, 12], [0, -16]] as const;
  let h = '';
  for (let k = i; k >= 0; k--) {
    const big = k === 0;
    const px = big ? 84 : 60;
    h += `<span class="zk-pi" style="left:calc(50% - ${px / 2 - pos[k][0]}px);top:${(big ? 8 : 18) + pos[k][1]}px">${turtleSvg(px, true)}</span>`;
  }
  return h;
}

/** Fiyatların altındaki satır: ödeme sayfasında ne göreceği (shared.ts turtleTax). */
const TAX_NOTE = {
  in: L('Vergi fiyata dahil: ödeme sayfasında da aynı tutarı görürsün.', 'Tax is included: you pay exactly this price.'),
  // Avro dışı Avrupa: dolarla ve vergi içinde (shared.ts TURTLE_MARKETS)
  inUsd: L('Fiyatlar dolardır ve vergi dahildir: kartla öderken de aynı tutarı görürsün. Yalnız yerel parayla çalışan ödeme yöntemlerinde tutar kendi parana çevrilir.', 'Prices are in US dollars and include tax, and you see the same amount when you pay by card. Payment methods that only take local money convert it to your currency.'),
  top: L('Satış vergisi fiyata dahil değil: posta kodunu yazınca eyaletine göre ödeme sayfasında eklenir.', 'Sales tax is not included. It depends on your state and is added on the payment page when you enter your ZIP code.'),
  page: L('Fiyatlar dolardır: kartla öderken de aynı tutarı görürsün. Yalnız yerel parayla çalışan ödeme yöntemlerinde tutar kendi parana çevrilir.', 'Prices are in US dollars, and you see the same amount when you pay by card. Payment methods that only take local money convert it to your currency.'),
};

/** Ödeme sayfası açıldıktan sonra sekmeye dönülünce bu süre içinde kaplumbağalar beklenir. */
const WAIT_MS = 2 * 3600 * 1000;

export class TurtleShop {
  private readonly el: HTMLDivElement;
  isOpen = false;
  /** Kaplumbağa eklendi (ana menü ve mağaza yenilensin). */
  onChange: (() => void) | null = null;
  /** Misafir: giriş penceresi. */
  onLogin: (() => void) | null = null;
  private note = '';
  private noteBad = false;
  private busy = false;
  /** Satış açık mı, ödemeler deneme mi, fiyatlar (sunucudan gelene dek null). */
  private shop: TurtleSales | null = null;
  /** Ödeme sayfası: adresi, hazır olduğu an, o andaki hesap ve bakiye, sekmesi açıldı mı. Bakiye artınca ödeme gelmiş demektir. */
  private pay: { url: string; at: number; who: string; balance: number; shown: boolean } | null = null;
  private polling = false;
  /** Çizilen hesap ve bakiye: hesap aynı kalınca pencere yeniden çizilmez (tam o anda basılan düğme kaçmasın). */
  private drawn = '';

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'turtles';
    this.el.className = 'zk hidden';
    document.body.appendChild(this.el);
    this.el.addEventListener('click', (e) => void this.onClick(e));
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') this.close();
      e.stopPropagation();
    });
    if (!TURTLES_ON) return;
    const back = () => void this.checkPaid();
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') back();
    });
    window.addEventListener('focus', back);
    watchAccount((acc) => this.accountChanged(acc));
  }

  open(note = ''): void {
    if (!TURTLES_ON) return;
    this.note = note;
    this.noteBad = !!note;
    this.isOpen = true;
    this.el.classList.remove('hidden');
    this.render();
    this.el.querySelector<HTMLElement>('.zk-card')?.focus();
    turtleSales().then((s) => {
      this.shop = s;
      if (!s.ready && !this.note) this.say(apiMessage('turtles_off'), true);
    }, (e: unknown) => this.say((e as Error).message, true)).finally(() => this.isOpen && this.render());
  }

  private say(note: string, bad = false): void {
    this.note = note;
    this.noteBad = bad;
  }

  private waiting(): boolean {
    return !!this.pay && Date.now() - this.pay.at < WAIT_MS;
  }

  private accountChanged(acc: Account | null): void {
    const p = this.pay;
    if (p) {
      const bal = turtleBalance(acc);
      if (acc?.key !== p.who) this.pay = null;
      else if (bal > p.balance) {
        this.pay = null;
        this.say(L(`${fmtTurtles(bal - p.balance)} kaplumbağa eklendi. İyi uçuşlar!`, `${fmtTurtles(bal - p.balance)} turtles added. Enjoy!`));
        this.onChange?.();
      } else p.balance = bal;
    }
    if (this.isOpen && this.drawn !== this.accountKey()) this.render();
  }

  private accountKey(): string {
    const acc = currentAccount();
    return `${acc?.key ?? ''}:${turtleBalance(acc)}`;
  }

  /** Ödeme sayfasından dönülünce: kaplumbağalar gelene dek hesap birkaç kez yenilenir (onay birkaç saniye gecikebilir). */
  private async checkPaid(): Promise<void> {
    if (this.polling || !this.waiting()) return;
    this.polling = true;
    if (this.isOpen) this.render();
    for (let i = 0; i < 8 && this.waiting(); i++) {
      if (i) await new Promise((r) => setTimeout(r, 4000));
      await refreshSession();
    }
    this.polling = false;
    if (this.isOpen) this.render();
  }

  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.el.classList.add('hidden');
  }

  private render(): void {
    const acc = currentAccount();
    const bal = turtleBalance(acc);
    const can = !!acc && !!this.shop?.ready && !this.busy;
    this.drawn = this.accountKey();
    const best = Math.max(...TURTLE_PACKS.map((p) => p.turtles / p.cents));
    const packs = TURTLE_PACKS.map((p, i) => {
      const isBest = p.turtles / p.cents === best;
      return `<div class="zk-pack${isBest ? ' best' : ''}">${isBest ? `<span class="zk-tag">${L('En avantajlı', 'Best value')}</span>` : ''}
        <div class="zk-pile">${pile(i)}</div>
        <div class="zk-amt">${fmtTurtles(p.turtles)}</div>
        <button class="primary" data-zk="buy" data-pack="${p.id}" ${can ? '' : 'disabled'}>${this.price(p.id)}</button></div>`;
    }).join('');
    const test = this.shop?.test ? `<p class="zk-dev">${L('Deneme ödemesi: gerçek para çekilmez, yalnız deneme kartları geçer.', 'Test payments: no real money is charged, only test cards work.')}</p>` : '';
    const wait = this.waiting() ? `<div class="zk-wait"><div><b>${this.payTitle()}</b>
        <small>${this.polling
    ? L('Ödemen denetleniyor…', 'Checking your payment…')
    : L('Ödedikten sonra buraya dön: kaplumbağalar birkaç saniye içinde hesabına eklenir.', 'Come back here after paying: the turtles are added to your account in a few seconds.')}</small></div>
        <a href="${esc(this.pay!.url)}" target="_blank" rel="noopener" data-zk="payopen">${L('Ödeme sayfasını aç', 'Open the payment page')}</a><button data-zk="unwait">${L('Vazgeçtim', 'Never mind')}</button></div>` : '';
    const body = this.el.querySelector('.zk-body');
    const top = body?.scrollTop ?? 0;
    const left = body?.querySelector('.zk-packs')?.scrollLeft ?? 0;
    const link = (kind: 'privacy' | 'turtles', en: boolean, text: string) => `<a href="${legalUrl(kind, en)}" target="_blank" rel="noopener">${text}</a>`;
    this.el.innerHTML = `<div class="zk-card" tabindex="-1" role="dialog" aria-label="${esc(TURTLE_NAME)}">
      <div class="zk-head">${turtleSvg(44, false)}<div><h2>${esc(TURTLE_NAME)}</h2>
        <p>${L('Oyun içi para: hangar anahtarı ve ek kayıt yeri bununla alınır. Süresi dolmaz.', 'In-game currency for hangar keys and extra save slots. It never expires.')}</p></div>
        <span class="zk-bal">${acc ? `${turtleSvg(26, false)}<b>${fmtTurtles(bal)}</b>` : L('Giriş yapılmadı', 'Not logged in')}</span>
        <button class="close" data-zk="close" title="${L('Kapat (Esc)', 'Close (Esc)')}">✕</button></div>
      <div class="zk-body">
        ${this.note ? `<p class="zk-note${this.noteBad ? ' bad' : ''}">${esc(this.note)}</p>` : ''}
        ${acc ? '' : `<p class="zk-note">${L('Kaplumbağa hesaba bağlıdır: almak ve harcamak için giriş yap.', 'Turtles belong to your account: log in to buy and spend them.')} <button class="primary mini" data-zk="login">${L('Giriş yap', 'Log in')}</button></p>`}
        ${wait}<h3>${L('Kaplumbağa al', 'Get turtles')}</h3>
        <div class="zk-packs">${packs}</div>${this.shop ? `<p class="zk-tax">${TAX_NOTE[this.shop.tax === 'in' && this.shop.currency === 'USD' ? 'inUsd' : this.shop.tax ?? 'page']}</p>` : ''}${test}
        <p class="zk-fine">${L(
    `Ödeme Xsolla’nın güvenli sayfasında yapılır; satıcı Xsolla’dır. Kart bilgilerin oyuna ve sunucumuza gelmez. 18 yaşından küçüksen önce velinden izin al. ${link('turtles', false, 'Koşullar ve iade')} · ${link('privacy', false, 'Gizlilik')}`,
    `You pay on Xsolla’s secure page, and Xsolla is the seller. Your card details never reach the game or our server. If you are under 18, ask a parent first. ${link('turtles', true, 'Terms and refunds')} · ${link('privacy', true, 'Privacy')}`,
  )}</p>
      </div>
    </div>`;
    this.el.querySelector('.zk-body')!.scrollTop = top;
    this.el.querySelector('.zk-packs')!.scrollLeft = left;
  }

  private payTitle(): string {
    if (!this.pay!.shown) return L('Ödeme sayfası hazır: düğmeyle aç', 'The payment page is ready: open it with the button');
    return DESKTOP ? L('Ödeme sayfası tarayıcında açıldı', 'The payment page is open in your browser') : L('Ödeme sayfası yeni sekmede açıldı', 'The payment page is open in a new tab');
  }

  /**
   * Düğmedeki fiyat: oyuncunun ülkesinin parasıyla (sunucudan; gelene dek boş). Yanında "+ vergi" yazmaz (2026-12-26, kullanıcı);
   * ABD'de verginin ödeme sayfasında ekleneceğini paketlerin altındaki satır söyler (TAX_NOTE).
   */
  private price(id: TurtlePackId): string {
    const s = this.shop;
    return s ? fmtMoney(s.prices[id], s.currency) : '…';
  }

  /** Paketi seç: ödeme sayfası yeni sekmede. Sekme dokunuşun içinde açılır; adresi beklenirse tarayıcı açılır pencere diye engelliyor. */
  private async buy(pack: TurtlePackId): Promise<void> {
    const acc = currentAccount();
    if (!acc) return;
    const tab = DESKTOP ? null : window.open('', '_blank');
    if (tab) {
      tab.opener = null;
      tab.document.title = TURTLE_NAME;
      tab.document.body.style.cssText = 'margin:0;height:100vh;display:grid;place-items:center;background:#12140f;color:#eef0ea;font:600 17px system-ui,sans-serif';
      tab.document.body.textContent = L('Ödeme sayfası açılıyor…', 'Opening the payment page…');
    }
    this.busy = true;
    this.say('');
    this.render();
    try {
      const url = await buyTurtles(pack);
      this.pay = { url, at: Date.now(), who: acc.key, balance: turtleBalance(), shown: !!tab || !!DESKTOP };
      if (DESKTOP) window.open(url, '_blank');
      else tab?.location.replace(url);
    } catch (e) {
      tab?.close();
      this.say((e as Error).message, true);
    }
    this.busy = false;
    if (this.isOpen) this.render();
  }

  private async onClick(e: MouseEvent): Promise<void> {
    const t = e.target as HTMLElement;
    if (t === this.el) { this.close(); return; }
    const b = t.closest<HTMLElement>('[data-zk]');
    if (!b || this.busy) return;
    const act = b.dataset.zk;
    if (act === 'close') { this.close(); return; }
    if (act === 'login') { this.close(); this.onLogin?.(); return; }
    if (act === 'payopen') {
      // Bağlantı sayfayı kendisi açar; başlık güncellensin
      if (this.pay) this.pay.shown = true;
      setTimeout(() => this.isOpen && this.render(), 0);
      return;
    }
    if (act === 'unwait') {
      this.pay = null;
      this.render();
      return;
    }
    if (act === 'buy') await this.buy(b.dataset.pack as TurtlePackId);
  }
}
