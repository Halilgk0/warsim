// Yerelde kaplumbağa satışı: gerçek ödeme yapmayan sahte Xsolla (ödeme oturumu, ödeme sayfası, imzalı bildirimler). Kullanım:
// .dev.vars'a (ya da wrangler dev'e --var ile) şunları yaz, sonra node tools/xsolla-dev.mjs ve npm run serve:
//   XSOLLA_PROJECT_ID=1  XSOLLA_API_KEY=deneme  XSOLLA_WEBHOOK_SECRET=deneme-sir  XSOLLA_SANDBOX=1
//   XSOLLA_API=http://localhost:2527/api  XSOLLA_PAGE=http://localhost:2527/pay  SITE_URL=http://localhost:5173
// Gerçek deneme ortamında görülen kurallar burada da var (2026-12-12): external_id reddedilir (panelde kapalı), gizli paket satılmaz,
// fiyatsız para birimi listede gösterilemez, tek varsayılan fiyat olur, dönüş adresine yalnız ödeme bitince status eklenir. Fiyat
// oyuncunun ülkesininkidir; istenen para o değilse dolar fiyatı Xsolla'nın kuruyla (piyasanın ~%6 üstü) çevrilir.
// Ödeme sayfasındaki düğmeler: öde, bildirimi yinele, iade et, ödemeden dön. Siparişler burada listelenir: http://localhost:2527
// Katalog aracı da (tools/xsolla-katalog.mjs) aynı kimliklerle burada denenir.
// Gerçek Xsolla deneme ortamı için XSOLLA_API ve XSOLLA_PAGE silinir, kimlikler ve SITE_URL gerçek olur; Xsolla'nın bildirimi
// yereldeki sunucuya ancak herkese açık bir adresten (tünel) ulaşır.

import { createHash } from 'node:crypto';
import { createServer } from 'node:http';

const PORT = 2527;
const PROJECT = '1';
const KEY = 'deneme';
const SECRET = 'deneme-sir';
const HOOK = process.env.WARSIM_WEBHOOK ?? 'http://localhost:8787/api/turtles/webhook';

/** Katalog (tools/xsolla-katalog.mjs buna da yazabilir): yol → kimlik → ürün. */
const items = { virtual_currency: new Map(), 'virtual_currency/package': new Map() };
const orders = new Map();
/** Katalog burada yazılmadıysa paketlerin dolar fiyatı. */
const USD = { t800: 2.99, t1200: 3.99, t1700: 4.99, t3000: 7.99 };
/** Dolar karşılıkları (deneme için yaklaşık) ve ülkenin parası. */
const RATE = { USD: 1, TRY: 54.1, EUR: 0.98, GBP: 0.824, JPY: 171 };
const LOCAL = { TR: 'TRY', DE: 'EUR', FR: 'EUR', GB: 'GBP', JP: 'JPY' };
/** Ödeme sayfasının tutarı: ülkenin fiyatı istenen paradaysa o, değilse varsayılan fiyat istenen paraya (yoksa ülkenin parasına) çevrilir. */
function priceOf(sku, country, currency) {
  const prices = items['virtual_currency/package'].get(sku)?.prices ?? [{ currency: 'USD', amount: USD[sku], is_default: true, is_enabled: true }];
  const own = prices.find((p) => p.country_iso === country && p.is_enabled);
  if (own && (!currency || own.currency === currency)) return { amount: Number(own.amount), currency: own.currency };
  const base = prices.find((p) => p.is_default && !p.country_iso);
  const to = currency ?? LOCAL[country] ?? 'USD';
  return { amount: Math.round((Number(base.amount) / RATE[base.currency]) * RATE[to] * 100) / 100, currency: to };
}
let nextId = Math.floor(Date.now() / 1000);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

/** İmzalı bildirim; sunucunun yanıtı döner. */
async function send(event) {
  const body = JSON.stringify(event);
  const sign = createHash('sha1').update(body + SECRET).digest('hex');
  const r = await fetch(HOOK, { method: 'POST', headers: { 'content-type': 'application/json', authorization: `Signature ${sign}` }, body }).catch((e) => ({ status: 0, text: async () => String(e) }));
  const text = await r.text();
  console.log(`${event.notification_type} → ${r.status} ${text}`);
  return { status: r.status, text };
}

const settings = { project_id: Number(PROJECT), merchant_id: 1 };
const validation = (o) => ({ notification_type: 'user_validation', settings, user: { id: o.user, country: o.country } });
const orderEvent = (o, type) => ({
  notification_type: type,
  items: [
    { sku: o.sku, type: 'bundle', is_pre_order: false, quantity: 1, amount: o.price.amount.toFixed(2), promotions: [] },
    { sku: 'kaplumbaga', type: 'virtual_currency', is_pre_order: false, quantity: Number(o.sku.slice(1)), amount: null, promotions: [] },
  ],
  order: { id: o.id, mode: o.sandbox ? 'sandbox' : 'default', currency_type: 'real', currency: o.price.currency, amount: o.price.amount.toFixed(2), status: type === 'order_paid' ? 'paid' : 'canceled', platform: 'xsolla', invoice_id: String(o.id) },
  user: { external_id: o.user, country: o.country },
  billing: {
    notification_type: type === 'order_paid' ? 'payment' : 'refund', settings,
    purchase: { total: { currency: o.price.currency, amount: o.price.amount } },
    transaction: { id: o.id + 5000, external_id: '', dry_run: o.sandbox ? 1 : 0 },
    ...(type === 'order_canceled' ? { refund_details: { code: 1, reason: 'Deneme iadesi' } } : {}),
  },
});

const page = (body) => `<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Sahte Xsolla</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#1b1d24;color:#eceef4;font:500 16px/1.5 system-ui,sans-serif}main{width:min(420px,calc(100% - 40px));padding:20px;background:#262933;border-radius:12px}
h1{font-size:19px;margin:0 0 8px}button{display:block;width:100%;min-height:42px;margin-top:10px;border:0;border-radius:8px;background:#3a3f4e;color:#fff;font:700 15px system-ui;cursor:pointer}button.pay{background:#2f7d57}small{color:#a7adbd}pre{white-space:pre-wrap;font-size:13px}</style>
<main>${body}</main></html>`;

createServer(async (req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);
  const out = (status, type, text) => {
    res.writeHead(status, { 'content-type': `${type}; charset=utf-8` });
    res.end(text);
  };
  let raw = '';
  for await (const c of req) raw += c;

  const m = /^\/api\/v3\/project\/(\w+)\/admin\/payment\/token$/.exec(url.pathname);
  if (m && req.method === 'POST') {
    const auth = Buffer.from((req.headers.authorization ?? '').replace(/^Basic /, ''), 'base64').toString();
    if (auth !== `${PROJECT}:${KEY}` || m[1] !== PROJECT) return out(401, 'application/json', '{"errorCode":1501,"errorMessage":"[0401-1501]: Authorization failed"}');
    const b = JSON.parse(raw);
    const sku = b.purchase?.items?.[0]?.sku;
    if (!/^t\d+$/.test(sku ?? '')) return out(422, 'application/json', '{"errorCode":4001,"errorMessage":"unknown sku"}');
    if (b.settings?.external_id) return out(422, 'application/json', '{"statusCode":422,"errorCode":2000,"errorMessage":"[0401-2000]: Exception with PayStation service"}');
    if (items['virtual_currency/package'].get(sku)?.is_show_in_store === false) return out(422, 'application/json', '{"statusCode":422,"errorCode":1455,"errorMessage":"[0401-1455]: Cart is empty"}');
    const id = nextId++;
    const token = createHash('sha256').update(`${id}`).digest('hex').slice(0, 32);
    orders.set(token, {
      id, sku, name: b.purchase.items[0].name, user: b.user.id.value, country: b.user.country?.value, sandbox: !!b.sandbox,
      price: priceOf(sku, b.user.country?.value, b.settings.currency), back: b.settings.return_url, request: b, log: [],
    });
    console.log(`oturum: hesap ${b.user.id.value}, ${sku}, ${b.user.country?.value}, ${b.settings.language}`);
    return out(201, 'application/json', JSON.stringify({ token, order_id: id }));
  }

  const c = /^\/api\/v2\/project\/(\w+)\/admin\/items\/(virtual_currency(?:\/package)?)(?:\/sku\/([\w.-]+))?$/.exec(url.pathname);
  if (c) {
    const auth = Buffer.from((req.headers.authorization ?? '').replace(/^Basic /, ''), 'base64').toString();
    if (auth !== `${PROJECT}:${KEY}` || c[1] !== PROJECT) return out(401, 'application/json', '{"statusCode":401,"errorCode":1020,"errorMessage":"[0401-1020]: Error in Authentication method occurred"}');
    const list = items[c[2]];
    if (req.method === 'GET') return out(200, 'application/json', JSON.stringify({ has_more: false, total_items_count: list.size, items: [...list.values()] }));
    const b = JSON.parse(raw);
    const bad = !/^[\w.-]+$/.test(b.sku ?? '') || !b.name || (c[2] !== 'virtual_currency' && (b.content?.length !== 1 || !items.virtual_currency.has(b.content[0].sku)));
    if (c[2] === 'virtual_currency' && b.is_show_in_store && !b.prices?.length) return out(422, 'application/json', '{"statusCode":422,"errorCode":4055,"errorMessage":"[0401-4055]: Item default price not set"}');
    if ((b.prices ?? []).filter((p) => p.is_default).length > 1) return out(422, 'application/json', '{"statusCode":422,"errorCode":4063,"errorMessage":"[0401-4063]: Store default price cannot be more than one."}');
    if (bad || (req.method === 'POST' ? list.has(b.sku) : !list.has(c[3]))) return out(422, 'application/json', '{"statusCode":422,"errorCode":1102,"errorMessage":"[0401-1102]: Unprocessable Entity"}');
    list.set(b.sku, { prices: [], regions: [], groups: [], ...b, groups: (b.groups ?? []).map((id) => ({ external_id: id })) });
    if (req.method === 'POST') return out(201, 'application/json', JSON.stringify({ sku: b.sku }));
    res.writeHead(204);
    return res.end();
  }

  const o = orders.get(url.searchParams.get('token') ?? '');
  if (url.pathname === '/pay' && o) {
    const act = url.searchParams.get('act');
    if (req.method === 'POST') {
      const say = (r) => o.log.push(`${act}: ${r.status} ${r.text}`);
      const leave = (status) => {
        res.writeHead(303, { location: `${o.back}&user_id=${o.user}${status ? `&status=${status}` : ''}&invoice_id=${status ? o.id : ''}` });
        res.end();
      };
      if (act === 'back') return leave('');
      if (act === 'pay') {
        const v = await send(validation(o));
        say(v);
        if (v.status < 300) {
          const r = await send(orderEvent(o, 'order_paid'));
          say(r);
          if (r.status < 300) return leave('done');
        }
      }
      if (act === 'again') say(await send(orderEvent(o, 'order_paid')));
      if (act === 'refund') say(await send(orderEvent(o, 'order_canceled')));
      res.writeHead(303, { location: `/pay?token=${url.searchParams.get('token')}` });
      return res.end();
    }
    const btn = (a, text, cls = '') => `<form method="post" action="/pay?token=${esc(url.searchParams.get('token'))}&act=${a}"><button class="${cls}">${text}</button></form>`;
    const total = new Intl.NumberFormat(o.request.settings.language === 'en' ? 'en-US' : 'tr-TR', { style: 'currency', currency: o.price.currency, currencyDisplay: 'narrowSymbol' }).format(o.price.amount);
    return out(200, 'text/html', page(`<h1>${esc(o.name)}</h1><p><b id="total">${esc(total)}</b>${o.country === 'US' ? ' + vergi' : ''}</p><small>Sahte ödeme sayfası · sipariş ${o.id} · hesap ${esc(o.user)} · ${esc(o.country)}${o.sandbox ? ' · deneme kipi' : ''}</small>
      ${btn('pay', 'Öde', 'pay')}${btn('again', 'Ödeme bildirimini yinele')}${btn('refund', 'İade et')}${btn('back', 'Ödemeden dön')}<pre>${esc(o.log.join('\n'))}</pre>`));
  }
  if (url.pathname === '/orders.json') return out(200, 'application/json', JSON.stringify([...orders].map(([token, v]) => ({ token, ...v }))));
  if (url.pathname === '/') {
    return out(200, 'text/html', page(`<h1>Sahte Xsolla</h1>${[...orders].reverse().map(([t, v]) => `<p><a style="color:#9fc0ff" href="/pay?token=${t}">${v.id} · ${esc(v.name)} · hesap ${esc(v.user)}</a></p>`).join('') || '<p>Henüz ödeme oturumu yok.</p>'}`));
  }
  return out(404, 'text/plain', 'yok');
}).listen(PORT, () => console.log(`Sahte Xsolla: http://localhost:${PORT} (bildirimler ${HOOK})`));
