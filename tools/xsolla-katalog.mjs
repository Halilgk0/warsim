// Xsolla kataloğunu oyunla eşitler: Zümrüt Kaplumbağa para birimi ve dört paket (kimlik, adet ve dolar fiyatı shared.ts
// TURTLE_PACKS'ten, ülke fiyatları TURTLE_MARKETS'ten).
//   node tools/xsolla-katalog.mjs        ne değişecek, yalnız gösterir
//   node tools/xsolla-katalog.mjs yaz    Xsolla'ya yazar, geri okuyup denetler
//   node tools/xsolla-katalog.mjs yaz gizli   paketler ne görünür ne satılır (ödeme oturumu "Cart is empty" ile reddedilir): yayından önce
// Paket ya da fiyat değişince yeniden çalıştır. Panelde elle girilen görsel, uzun açıklama, bölge ve gruplar korunur; ürün silmez:
// katalogda olup oyunda olmayan paket (ör. 2026-12-18'de kalkan t500) yazarken kapatılır (ne görünür ne satılır).
// Panelde elle girilen ülke fiyatı silinir: oyun onu bilmez, oyuncu ödeme sayfasında oyundakinden başka fiyat görürdü.
// XSOLLA_PROJECT_ID ve XSOLLA_API_KEY .dev.vars'tan (WARSIM_VARS ile başka dosyadan) ya da ortamdan okunur; anahtar ekrana yazılmaz.
// Katalog deneme ve gerçek ödemede aynıdır. Belge: developers.xsolla.com/api/catalog/virtual-items-currency-admin

import { build } from 'esbuild';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const FILE = process.env.WARSIM_VARS ?? join(ROOT, '.dev.vars');
const write = process.argv[2] === 'yaz';
const hidden = process.argv.includes('gizli', 2);

const inFile = existsSync(FILE) ? readFileSync(FILE, 'utf8') : '';
/** Yalnız istenen satırı okur: dosyada başka sırlar da var. */
const setting = (k) => process.env[k] ?? new RegExp(`^${k}\\s*=\\s*"?([^"\\r\\n]*)"?\\s*$`, 'm').exec(inFile)?.[1]?.trim();
const PROJECT = setting('XSOLLA_PROJECT_ID');
const KEY = setting('XSOLLA_API_KEY');
const API = setting('XSOLLA_API') ?? 'https://store.xsolla.com/api';
if (!PROJECT || !KEY) {
  console.log(`XSOLLA_PROJECT_ID ve XSOLLA_API_KEY gerekli (${FILE} ya da ortam değişkeni).`);
  process.exit(2);
}

const js = await build({ entryPoints: [join(ROOT, 'src/net/shared.ts')], bundle: true, write: false, format: 'esm', logLevel: 'error' });
const { TURTLE_PACKS, TURTLE_MARKETS } = await import(`data:text/javascript;base64,${Buffer.from(js.outputFiles[0].text).toString('base64')}`);

const CURRENCY = 'kaplumbaga';
const about = {
  en: 'In-game currency of WarSimBox. It buys hangar keys (each look in the daily shop costs a set number of keys, shown before you buy) and extra save slots.',
  tr: 'WarSimBox’ın oyun içi parası. Hangar anahtarı (günlük mağazadaki her görünümün anahtar fiyatı almadan önce yazar) ve ek kayıt yeri bununla alınır.',
};
// Rastgele ödül yok (yılbaşı ikmal sandığı 2026-12-18'de kalktı): Xsolla'daki "ücretli rastgele ödül" işareti kapalı
const flags = { is_enabled: true, is_show_in_store: !hidden, is_free: false, is_paid_randomized_reward: false };
const want = [
  // Para birimi tek başına satılmaz, fiyatı yok: listede gösterilemez (Xsolla 4055 verir), paketin içinde verilir
  { path: 'virtual_currency', body: { sku: CURRENCY, name: { en: 'Emerald Turtle', tr: 'Zümrüt Kaplumbağa' }, description: about, ...flags, is_show_in_store: false } },
  ...TURTLE_PACKS.map((p, i) => ({
    path: 'virtual_currency/package',
    body: {
      sku: p.id, name: { en: `${p.turtles.toLocaleString('en-US')} Emerald Turtles`, tr: `${p.turtles.toLocaleString('tr-TR')} Zümrüt Kaplumbağa` },
      description: about, ...flags, order: i + 1, content: [{ sku: CURRENCY, quantity: p.turtles }],
      // Varsayılan fiyat bir tane olabilir (4063): ülke fiyatları varsayılan değil
      prices: [
        { currency: 'USD', amount: p.cents / 100, is_default: true, is_enabled: true },
        ...TURTLE_MARKETS.flatMap((m) => m.countries.map((c) => ({ currency: m.currency, amount: m.cents[p.id] / 100, is_default: false, is_enabled: true, country_iso: c }))),
      ],
    },
  })),
];

async function call(method, path, body, left = 6) {
  const r = await fetch(`${API}/v2/project/${PROJECT}/admin/items/${path}`, {
    method, headers: { authorization: `Basic ${btoa(`${PROJECT}:${KEY}`)}`, 'content-type': 'application/json' }, body: body && JSON.stringify(body),
  });
  const text = await r.text();
  // Xsolla sık isteği kesiyor (429); yarıda kalırsa bazı paketler eski hâlinde kalır: bekleyip yeniden dene
  if (r.status === 429 && left) {
    await new Promise((ok) => setTimeout(ok, 1000 * Math.min(Number(r.headers.get('retry-after')) || 5, 30)));
    return call(method, path, body, left - 1);
  }
  if (!r.ok) throw new Error(`${method} ${path}: ${r.status} ${text.slice(0, 400)}`);
  return text ? JSON.parse(text) : null;
}
/** Katalogdaki ürün; yoksa undefined. */
const find = async (w) => (await call('GET', `${w.path}?limit=50`)).items.find((x) => x.sku === w.body.sku);

/** Ülke fiyatları, okunur: "99.99 TRY (TR), 1.99 EUR (AT BE …)". */
function local(prices) {
  const by = new Map();
  for (const p of prices ?? []) {
    if (!p.country_iso) continue;
    const k = `${Number(p.amount)} ${p.currency}${p.is_enabled === false ? ' kapalı' : ''}`;
    by.set(k, [...(by.get(k) ?? []), p.country_iso]);
  }
  return [...by].map(([k, c]) => `${k} (${c.sort().join(' ')})`).sort().join(', ') || undefined;
}

/** Oyundakiyle uymayan alanlar (okunur biçimde). */
function diff(w, has) {
  if (!has) return ['yok, oluşturulacak'];
  const out = [];
  const see = (name, a, b) => a !== b && out.push(`${name}: ${a ?? '—'} → ${b}`);
  for (const l of ['en', 'tr']) {
    see(`ad (${l})`, has.name?.[l], w.body.name[l]);
    if (has.description?.[l] !== w.body.description[l]) out.push(`açıklama (${l}) değişecek`);
  }
  for (const k of Object.keys(flags)) see(k, has[k], w.body[k]);
  if (w.body.prices) {
    const price = has.prices?.find((p) => p.is_default && !p.country_iso);
    see('fiyat', price && `${price.amount} ${price.currency}`, `${w.body.prices[0].amount} USD`);
    see('ülke fiyatları', local(has.prices), local(w.body.prices));
    see('kaplumbağa', has.content?.map((c) => `${c.quantity} ${c.sku}`).join('+'), `${w.body.content[0].quantity} ${CURRENCY}`);
  }
  return out;
}

/** Güncellerken panelde girilenler kalır: görsel, uzun açıklama, bölgeler, gruplar. */
const merged = (w, has) => ({
  ...w.body,
  ...(has.image_url ? { image_url: has.image_url } : {}),
  ...(has.long_description ? { long_description: has.long_description } : {}),
  ...(has.regions?.length ? { regions: has.regions.map((r) => ({ id: r.id })) } : {}),
  ...(has.groups?.length ? { groups: has.groups.map((g) => g.external_id) } : {}),
});

try {
  let left = 0;
  for (const w of want) {
    let has = await find(w);
    let d = diff(w, has);
    if (d.length && write) {
      if (has) await call('PUT', `${w.path}/sku/${w.body.sku}`, merged(w, has));
      else await call('POST', w.path, w.body);
      console.log(`${w.body.sku}: ${d.join('; ')} · yazıldı`);
      has = await find(w);
      d = diff(w, has);
    }
    if (d.length) left++;
    console.log(`${w.body.sku}: ${d.length ? d.join('; ') : 'oyunla aynı'}`);
  }
  // Oyunda olmayan paket (kalkan t500): satılmasın. Silinmez: eski siparişler ve iadeler onu kimliğiyle anar.
  const ours = new Set(TURTLE_PACKS.map((p) => p.id));
  for (const has of (await call('GET', 'virtual_currency/package?limit=50')).items.filter((x) => !ours.has(x.sku))) {
    if (!has.is_enabled && !has.is_show_in_store) {
      console.log(`${has.sku}: oyunda yok, kapalı`);
      continue;
    }
    if (write) {
      const body = { ...merged({ body: { sku: has.sku, name: has.name, description: has.description, content: (has.content ?? []).map((c) => ({ sku: c.sku, quantity: c.quantity })), prices: has.prices, order: has.order } }, has), is_enabled: false, is_show_in_store: false, is_free: false, is_paid_randomized_reward: false };
      await call('PUT', `virtual_currency/package/sku/${has.sku}`, body);
      console.log(`${has.sku}: oyunda yok · kapatıldı`);
    } else {
      left++;
      console.log(`${has.sku}: oyunda yok, kapatılacak`);
    }
  }
  if (!left) console.log('Katalog oyunla aynı.');
  else console.log(write ? `${left} ürün yazıldıktan sonra da uymuyor.` : `${left} ürün değişecek. Yazmak için: node tools/xsolla-katalog.mjs yaz${hidden ? ' gizli' : ''}`);
  process.exitCode = left && write ? 1 : 0;
} catch (e) {
  console.error(String(e.message ?? e));
  process.exitCode = 1;
}
