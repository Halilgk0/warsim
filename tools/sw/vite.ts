// Service worker (2026-11-19, internetsiz oyun): derlemede dist/sw.js üretilir. Oyunun çalışması için gereken dosyalar
// (sayfa, kod, sesler, üretim/öğretici/açılış görselleri, simgeler) önbelleğe girer; sonra oyun internetsiz açılır.
// Ansiklopedi, haber görselleri ve yasal sayfalar önbelleğe alınmaz (bağlantı ister). /api hiç önbelleğe girmez.
//
// - Oyunun sayfası (index.html): önce ağ (yeni sürüm hemen gelsin; 4 sn'de yanıt yoksa önbellek), bağlantı yoksa önbellek.
// - Öbür dosyalar: önce önbellek, yoksa ağ.
// - Google yazı tipleri: önbellekten, arkada tazelenir.
//
// Yeni sürüm yalnız değişen dosyaları indirir (2026-12-31, telefon): dosyalar tek önbellekte içerik özetiyle durur (`<adres>?h=<özet>`;
// assets/ adları zaten içeriğe göre değişir). Eskiden her sürüm 900 dosyayı (15 MB) baştan indiriyordu. Kurulumda yalnız kod iner,
// kalanı oyun hazır olunca sayfanın iletisiyle (`fill`, src/main.ts) arkada tamamlanır; yarıda kesilirse sonraki açılışta sürer. Tarayıcının
// "veri tasarrufu" açıksa kalan inmez, kullanılan dosya kullanıldıkça girer. Son iki sürümün dosyaları tutulur (açık eski oyun
// parçalarını bulabilsin). Eski biçimin (`warsimbox-<sürüm>`) dosyaları özetleri uyuyorsa yeni önbelleğe taşınır.

import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, relative, sep } from 'node:path';
import type { Plugin } from 'vite';

/** Önbelleğe girecek klasörler ve kökteki dosyalar (sayfanın kendisi ayrıca, './' adıyla). */
const DIRS = ['assets', 'sounds', 'uretim', 'ogretici', 'acilis'];
const ROOT_FILES = ['manifest.webmanifest', 'icon.svg', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'favicon.ico', 'yukleme.jpg'];
/** İçerik özetinin boyu (onaltılık hane). */
const SUM = 12;

function walk(dir: string): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) out.push(...walk(p));
    else out.push(p);
  }
  return out;
}

function worker(version: string, files: Record<string, string>): string {
  return `// Derlemede üretildi (tools/sw/vite.ts); elle düzenleme.
const VERSION = ${JSON.stringify(version)};
const STORE = 'warsimbox-dosya';
const FONTS = 'warsimbox-fonts';
// Dosya → içerik özeti (assets/ dosyalarında boş: adları içeriğe göre değişir)
const FILES = ${JSON.stringify(files)};
const NAV_TIMEOUT = 4000;

const scope = () => self.registration.scope;
const abs = (u) => new URL(u, scope()).href;
const keyOf = (f) => abs(f) + (FILES[f] ? '?h=' + FILES[f] : '');
const listKey = (v) => abs('__liste/' + v);

async function sumOf(r) {
  const d = new Uint8Array(await crypto.subtle.digest('SHA-256', await r.arrayBuffer()));
  return [...d.slice(0, ${SUM / 2})].map((x) => x.toString(16).padStart(2, '0')).join('');
}

/** Eski biçimin önbellekleri (sürüm başına bir tane), en yenisi önce. */
const oldCaches = async () => (await caches.keys()).filter((k) => /^warsimbox-[0-9a-f]{16}$/.test(k)).reverse();
async function oldCopy(f) {
  for (const k of await oldCaches()) {
    const r = await (await caches.open(k)).match(abs(f));
    if (r) return r;
  }
  return undefined;
}

/** Aynı anda en çok n iş. */
async function pool(list, n, fn) {
  let i = 0;
  await Promise.all(Array.from({ length: n }, async () => {
    while (i < list.length) await fn(list[i++]);
  }));
}

/** Dosyayı indirip önbelleğe koy. İçeriği bu sürümünki değilse (yayın sırasında eski ve yeni dosyalar karışık gelebilir) girmez. */
async function take(c, f) {
  try {
    for (const cache of FILES[f] ? ['no-cache', 'reload'] : ['default']) {
      const r = await fetch(new Request(abs(f), { cache }));
      if (r.ok && (!FILES[f] || (await sumOf(r.clone())) === FILES[f])) {
        await c.put(keyOf(f), r);
        return true;
      }
    }
  } catch {
    /* bağlantı koptu ya da yer kalmadı */
  }
  return false;
}

const missing = async (c) => {
  const have = new Set((await c.keys()).map((r) => r.url));
  return Object.keys(FILES).filter((f) => !have.has(keyOf(f)));
};

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(STORE);
    // Eski biçimden geçiş: aynı kalan dosyalar yeniden inmez
    if ((await oldCaches()).length) {
      await pool(await missing(c), 4, async (f) => {
        const r = await oldCopy(f);
        if (r && (!FILES[f] || (await sumOf(r.clone())) === FILES[f])) await c.put(keyOf(f), r).catch(() => {});
      });
    }
    // Oyunun kodu ve sayfası şart (biri inmezse kurulum sonraki açılışta kaldığı yerden sürer)
    let ok = true;
    await pool((await missing(c)).filter((f) => !FILES[f]), 4, async (f) => {
      ok = (await take(c, f)) && ok;
    });
    if (!ok) throw new Error('eksik dosya');
    const page = await fetch(new Request(scope(), { cache: 'no-cache' }));
    if (!page.ok) throw new Error('sayfa');
    await c.put(scope(), page);
    await c.delete(listKey(VERSION));
    await c.put(listKey(VERSION), new Response(JSON.stringify(Object.keys(FILES).map(keyOf)), { headers: { 'content-type': 'application/json' } }));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    await sweep().catch(() => {});
    await self.clients.claim();
  })());
});

/** Son iki sürümün dosyaları kalır. Bu sürümünki daha inmemiş dosyanın eski kopyası da kalır (internetsiz yedek). */
async function sweep() {
  const c = await caches.open(STORE);
  const all = (await c.keys()).map((r) => r.url);
  const lists = all.filter((u) => u.startsWith(abs('__liste/')));
  const keep = new Set([scope(), ...lists.slice(-2)]);
  for (const l of lists.slice(-2)) for (const u of await (await c.match(l)).json()) keep.add(u);
  const have = new Set(all);
  const wanted = new Set(Object.keys(FILES).filter((f) => !have.has(keyOf(f))).map(abs));
  await Promise.all(all.filter((u) => !keep.has(u) && !wanted.has(u.split('?')[0])).map((u) => c.delete(u)));
  // Eski biçim: geçiş sürümünde en yenisi durur (açık eski oyun için), sonraki sürümde o da silinir
  await Promise.all((await oldCaches()).slice(lists.length > 1 ? 0 : 1).map((k) => caches.delete(k)));
}

let filling = null;
/** Kalan dosyalar (sesler, görseller): oyun hazırken, arkada, ikişer ikişer. */
async function fill() {
  if (self.navigator.connection?.saveData) return;
  const c = await caches.open(STORE);
  await pool(await missing(c), 2, (f) => take(c, f));
}
self.addEventListener('message', (e) => {
  if (e.data !== 'fill') return;
  filling ??= fill().catch(() => {}).finally(() => (filling = null));
  e.waitUntil(filling);
});

const isGamePage = (url) => {
  const u = url.origin + url.pathname;
  return u === scope() || u === scope() + 'index.html';
};

async function gamePage(e) {
  const c = await caches.open(STORE);
  try {
    const net = await Promise.race([
      fetch(e.request),
      new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), NAV_TIMEOUT)),
    ]);
    if (net && net.ok) {
      e.waitUntil(c.put(scope(), net.clone()).catch(() => {}));
      return net;
    }
    throw new Error('bad');
  } catch {
    return (await c.match(scope())) || (await oldCopy('./')) || Response.error();
  }
}

async function asset(e) {
  const req = e.request;
  const c = await caches.open(STORE);
  const f = './' + req.url.slice(scope().length);
  const known = f in FILES;
  const hit = await c.match(known ? keyOf(f) : req.url);
  if (hit) return hit;
  let net;
  try {
    net = await fetch(req);
  } catch (err) {
    // İnternetsiz: başka sürümün kopyası (sürüm sorgulu adres de, ör. ses listesi ?v=, src/audio/sound.ts)
    const old = (await c.match(req.url, { ignoreSearch: true })) || (await oldCopy(f.split('?')[0]));
    if (old) return old;
    throw err;
  }
  if (net.status === 200 && net.type === 'basic' && ${JSON.stringify(DIRS)}.some((d) => f.startsWith('./' + d + '/'))) {
    const copy = net.clone();
    e.waitUntil((async () => {
      const own = !known || !FILES[f] || (await sumOf(copy.clone())) === FILES[f];
      await c.put(own && known ? keyOf(f) : req.url, copy);
    })().catch(() => {}));
  }
  return net;
}

async function font(req) {
  const c = await caches.open(FONTS);
  const hit = await c.match(req);
  const net = fetch(req).then((r) => {
    if (r.ok || r.type === 'opaque') void c.put(req, r.clone());
    return r;
  }).catch(() => undefined);
  return hit || (await net) || Response.error();
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    e.respondWith(font(req));
    return;
  }
  if (url.origin !== self.location.origin || url.pathname.includes('/api/')) return;
  if (req.mode === 'navigate') {
    if (isGamePage(url)) e.respondWith(gamePage(e));
    return;
  }
  e.respondWith(asset(e));
});
`;
}

/** Derlemede dist/sw.js yazar (geliştirme sunucusunda yok). */
export function serviceWorker(): Plugin {
  let outDir = 'dist';
  return {
    name: 'warsim-sw',
    apply: 'build',
    configResolved(c) {
      outDir = c.build.outDir;
    },
    closeBundle() {
      const names = walk(outDir)
        .map((p) => relative(outDir, p).split(sep).join('/'))
        .filter((f) => ROOT_FILES.includes(f) || DIRS.some((d) => f.startsWith(d + '/')))
        .sort();
      const hash = createHash('sha256').update(readFileSync(join(outDir, 'index.html')));
      const files: Record<string, string> = {};
      let size = 0;
      for (const f of names) {
        const data = readFileSync(join(outDir, f));
        const sum = createHash('sha256').update(data).digest('hex').slice(0, SUM);
        hash.update(f).update(sum);
        size += data.length;
        files['./' + f] = f.startsWith('assets/') ? '' : sum;
      }
      const version = hash.digest('hex').slice(0, 16);
      writeFileSync(join(outDir, 'sw.js'), worker(version, files));
      console.log(`service worker: ${names.length} dosya, ${(size / 1048576).toFixed(1)} MB (${version})`);
    },
  };
}
