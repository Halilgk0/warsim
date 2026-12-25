// Xsolla (2026-12-12): Zümrüt Kaplumbağa paketlerinin satıcısı (ödeme, vergi, iade onlarda). Destekçi paketi Polar'da kalır.
// Kaplumbağayla hangar anahtarı ve ek kayıt yeri alınır; rastgele çıkan bir şey satılmaz.
//
// Akış: oyuncu paketi seçer, sunucu Xsolla'da ödeme oturumu açar (hesap numarası, ülke ve dil gider; ad ve e-posta gitmez), ödeme
// Xsolla'nın sayfasında yapılır, kart bilgisi buraya gelmez. Kaplumbağayı yalnız Xsolla'nın imzalı bildirimi (order_paid) ekler.
// Paketler Xsolla katalogunda aynı kimlikle (t800, t1200, t1700, t3000) durur: fiyat orada, verilen kaplumbağa TURTLE_PACKS'te.
// Belge: developers.xsolla.com/api/catalog (admin-create-payment-token) ve /webhooks.

import { TURTLE_PACKS, turtleMarket, type TurtlePackId } from '../src/net/shared';

export interface XsollaEnv {
  /** Proje numarası (gizli değil) ve API anahtarı (gizli): ödeme oturumu açmak için. */
  XSOLLA_PROJECT_ID?: string;
  XSOLLA_API_KEY?: string;
  /** Bildirim imzasının sırrı (gizli): proje ayarları → Webhooks. */
  XSOLLA_WEBHOOK_SECRET?: string;
  /** '1': deneme ödemeleri (sandbox). Deneme kartları herkese açık olduğu için canlı sitede yok sayılır (`xsollaSandbox`). */
  XSOLLA_SANDBOX?: string;
  /** Yalnız yerel denemede: sahte Xsolla'nın adresleri (tools/xsolla-dev.mjs). */
  XSOLLA_API?: string;
  XSOLLA_PAGE?: string;
  SITE_URL?: string;
}

export const xsollaReady = (env: XsollaEnv): boolean => !!env.XSOLLA_PROJECT_ID && !!env.XSOLLA_API_KEY && !!env.XSOLLA_WEBHOOK_SECRET;

/**
 * Deneme kipi: SITE_URL açıkça başka bir adrese (yerel sunucu) ayarlıysa. Canlıda XSOLLA_SANDBOX yanlışlıkla açılsa da deneme
 * kartıyla bedava kaplumbağa alınamaz.
 */
export const xsollaSandbox = (env: XsollaEnv): boolean => env.XSOLLA_SANDBOX === '1' && !!env.SITE_URL && !/warsimbox\.com/i.test(env.SITE_URL);

/** Ödeme sayfasının koyu teması (Xsolla'nın hazır kimliği). */
const DARK_THEME = '63295aab2e47fab76f7708e3';

/** Ödeme oturumu açar; ödeme sayfasının adresi döner (olmazsa null, nedeni günlükte). */
export async function payPage(
  env: XsollaEnv,
  o: { account: number; pack: TurtlePackId; country: string; en: boolean; site: string },
): Promise<string | null> {
  const sandbox = xsollaSandbox(env);
  const turtles = TURTLE_PACKS.find((p) => p.id === o.pack)!.turtles;
  // Ülke fiyatı ve vergiyi belirler. Bilinmiyorsa (Tor gibi) oyuncu ödeme sayfasında seçer
  const known = /^[A-Z]{2}$/.test(o.country) && o.country !== 'XX';
  const payload = {
    ...(sandbox ? { sandbox: true } : {}),
    user: { id: { value: String(o.account) }, country: { value: known ? o.country : 'US', allow_modify: !known } },
    purchase: { items: [{ sku: o.pack, quantity: 1, name: o.en ? `${turtles.toLocaleString('en-US')} Emerald Turtles` : `${turtles.toLocaleString('tr-TR')} Zümrüt Kaplumbağa` }] },
    settings: {
      // external_id yok: panelde "Use external ID" açılmadan gönderilirse Xsolla oturumu reddediyor (2000). Siparişi order.id ayırt eder
      language: o.en ? 'en' : 'tr',
      // Oyundaki fiyatın parası: verilmezse Xsolla doları ülkenin parasına kendi kuruyla çeviriyor, tutar oyundakinden farklı çıkıyor
      currency: turtleMarket(o.country).currency,
      return_url: `${o.site}/destek/?ne=kaplumbaga&l=${o.en ? 'en' : 'tr'}`,
      redirect_policy: {
        redirect_conditions: 'successful', delay: 5, status_for_manual_redirection: 'any',
        redirect_button_caption: o.en ? 'Back to the game' : 'Oyuna dön',
      },
      ui: { theme: DARK_THEME, desktop: { header: { close_button: true } }, mobile: { header: { close_button: true } } },
    },
  };
  const res = await fetch(`${env.XSOLLA_API ?? 'https://store.xsolla.com/api'}/v3/project/${env.XSOLLA_PROJECT_ID}/admin/payment/token`, {
    method: 'POST',
    headers: { authorization: `Basic ${btoa(`${env.XSOLLA_PROJECT_ID}:${env.XSOLLA_API_KEY}`)}`, 'content-type': 'application/json' },
    body: JSON.stringify(payload),
  }).catch((e: unknown) => {
    console.error('xsolla', e);
    return null;
  });
  const out = res ? await res.json().catch(() => null) as { token?: unknown } | null : null;
  if (!res?.ok || typeof out?.token !== 'string') {
    console.error('xsolla token', res?.status ?? 0, JSON.stringify(out).slice(0, 300));
    return null;
  }
  const page = env.XSOLLA_PAGE ?? (sandbox ? 'https://sandbox-secure.xsolla.com/paystation4/' : 'https://secure.xsolla.com/paystation4/');
  return `${page}?token=${encodeURIComponent(out.token)}`;
}

/** Bildirimin beklenen imzası: SHA-1(ham gövde + sır), onaltılık; başlık `Authorization: Signature <imza>`. */
export async function xsollaSignature(secret: string, raw: string): Promise<string> {
  const d = await crypto.subtle.digest('SHA-1', new TextEncoder().encode(raw + secret));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

/** Bildirimin gövdesi (kullandığımız alanlar; hepsi denetlenmeden güvenilmez). */
export interface XsollaEvent {
  notification_type?: unknown;
  settings?: { project_id?: unknown };
  user?: { id?: unknown; external_id?: unknown; country?: unknown };
  items?: { sku?: unknown; quantity?: unknown }[];
  order?: { id?: unknown; mode?: unknown; currency?: unknown; amount?: unknown };
  purchase?: { total?: { currency?: unknown; amount?: unknown } };
  transaction?: { id?: unknown; dry_run?: unknown };
  refund_details?: { reason?: unknown };
  billing?: {
    settings?: { project_id?: unknown };
    transaction?: { id?: unknown; dry_run?: unknown };
    refund_details?: { reason?: unknown };
  };
}

/** order_paid ve order_canceled bildiriminin özeti; sipariş numarası yoksa null. */
export interface XsollaOrder {
  id: string;
  sandbox: boolean;
  /** Hesap numarası, gönderdiğimiz gibi (denetlenmemiş). */
  user: unknown;
  /** Deftere yazılan paket adı ('t1700', 't800x2+t1200') ve verilecek kaplumbağa (tanınmayan paket sayılmaz). */
  pack: string;
  turtles: number;
  amount: string;
  currency: string;
  country: string | null;
  transaction: string | null;
  reason: string | null;
}

const text = (v: unknown, max: number): string | null => (typeof v === 'string' || typeof v === 'number' ? String(v).slice(0, max) || null : null);

export function readOrder(ev: XsollaEvent): XsollaOrder | null {
  const id = text(ev.order?.id, 40);
  if (!id) return null;
  const sandbox = ev.order?.mode === 'sandbox' || Number(ev.billing?.transaction?.dry_run) === 1;
  const packs: string[] = [];
  let turtles = 0;
  for (const it of Array.isArray(ev.items) ? ev.items : []) {
    // Paketin içindeki para birimi ayrı satırda gelir (başka kimlikle): yalnız paketler sayılır
    const pack = TURTLE_PACKS.find((p) => p.id === it?.sku);
    const n = Number(it?.quantity);
    if (!pack || !Number.isInteger(n) || n < 1 || n > 100) continue;
    packs.push(n > 1 ? `${pack.id}x${n}` : pack.id);
    turtles += pack.turtles * n;
  }
  return {
    id: sandbox ? `sandbox:${id}` : id, sandbox, user: ev.user?.external_id, pack: packs.join('+'), turtles,
    amount: text(ev.order?.amount, 20) ?? '', currency: text(ev.order?.currency, 20) ?? '', country: text(ev.user?.country, 2),
    transaction: text(ev.billing?.transaction?.id, 40), reason: text(ev.billing?.refund_details?.reason, 200),
  };
}

/** Xsolla'ya ret: 400 yeniden denenmez (geçici sorunda 5xx dönmeli, o zaman 12 saat boyunca yeniden gönderir). */
export const xsollaNo = (code: 'INVALID_USER' | 'INVALID_PARAMETER' | 'INVALID_SIGNATURE', message: string): Response =>
  new Response(JSON.stringify({ error: { code, message } }), { status: 400, headers: { 'content-type': 'application/json; charset=utf-8' } });
export const xsollaOk = (): Response => new Response(null, { status: 204 });
