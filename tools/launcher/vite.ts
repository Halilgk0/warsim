// Masaüstü uygulaması (launcher/, 2026-12-22): derlemede dist/launcher/'a üç dosya yazılır.
// - manifest.json: oyunun çalışması için gereken dosyalar (yol, bayt, sha256'nın ilk 20 hanesi). Launcher oyunu bu listeyle diske
//   indirir, sonraki açılışlarda yalnız değişen dosyaları indirir ve oyunu diskten açar. Ansiklopedi, yasal sayfalar ve haber
//   videoları listede yok (launcher onları ağdan ister); 4K uçak dokuları da yok (ucak4k: yalnız Ultra'da, uçağa yakından bakılınca ağdan
//   iner; herkesin indirmesi büyümesin); haber görselleri var (menüdeki haber, tanıtım arası ve duyurular
//   bağlantısız da görünsün).
// - haberler.json: haberlerin son altısı (Türkçe ve İngilizce başlık, özet, kapak); launcher'ın haber bölümü.
// - surum.json: launcher'ın son sürümü (launcher/package.json) ve indirme adresi; eski launcher yeni sürüm olduğunu söyler.
// Oyunun kendi dosyaları değişmez: dist/ aynı kalır, yalnız bu klasör eklenir.

import { readdirSync, readFileSync, statSync, writeFileSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, relative, sep } from 'node:path';
import type { Plugin } from 'vite';

/** Listeye girmeyen klasörler (oyun bunları açmaz ya da yalnız bağlantıyla açar) ve kökteki dosyalar. */
const SKIP_DIRS = ['launcher', 'ansiklopedi', 'en', 'gizlilik', 'kvkk', 'hesap-silme', 'destekci-paketi-kosullari', 'destek', 'indir', 'ucak4k'];
const SKIP_EXT = /\.(mp4|webm|mov)$/i;
const SKIP_FILES = ['404.html', 'sitemap.xml', 'robots.txt', '_headers', 'sw.js', 'og.jpg'];

/** Launcher'ın indirme sayfası (public/indir/; kurulum KV'de, worker/index.ts `installer`): eski launcher yeni sürümde buraya yollar. */
const DOWNLOAD_URL = (early: boolean) => `https://${early ? 'erken.' : ''}warsimbox.com/indir/`;

function walk(dir: string): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) out.push(...walk(p));
    else out.push(p);
  }
  return out;
}

export function launcherFiles(early = false): Plugin {
  let outDir = 'dist';
  return {
    name: 'warsim-launcher',
    apply: 'build',
    configResolved(c) {
      outDir = c.build.outDir;
    },
    async closeBundle() {
      const files = walk(outDir)
        .map((p) => relative(outDir, p).split(sep).join('/'))
        .filter((f) => !SKIP_FILES.includes(f) && !SKIP_DIRS.some((d) => f.startsWith(d + '/')) && !SKIP_EXT.test(f))
        .sort();
      const list: [string, number, string][] = [];
      const all = createHash('sha256');
      let bytes = 0;
      for (const f of files) {
        const buf = readFileSync(join(outDir, f));
        const h = createHash('sha256').update(buf).digest('hex').slice(0, 20);
        list.push([f, buf.length, h]);
        all.update(f).update(h);
        bytes += buf.length;
      }
      const version = all.digest('hex').slice(0, 16);
      const index = readFileSync(join(outDir, 'index.html'), 'utf8');
      const entry = /assets\/index-[\w-]+\.js/.exec(index)?.[0] ?? null;
      const dir = join(outDir, 'launcher');
      mkdirSync(dir, { recursive: true });
      writeFileSync(join(dir, 'manifest.json'), JSON.stringify({ v: 1, version, built: new Date().toISOString(), entry, bytes, files: list }));

      // Haberler: oyunun haber verisinden (newsData.ts ve newsEn.ts DOM'a bağlı değil, sunucu da okuyor)
      const { NEWS_TR, img } = await import('../../src/ui/newsData');
      const { NEWS_EN } = await import('../../src/ui/newsEn');
      const news = NEWS_TR.slice(0, 6).map((n) => {
        const en = NEWS_EN[n.id];
        return {
          id: n.id,
          date: n.date,
          tr: { title: n.title, summary: n.summary, cover: n.cover },
          en: en ? { title: en.title, summary: en.summary, cover: en.cover ? img(en.cover) : n.cover } : null,
        };
      });
      writeFileSync(join(dir, 'haberler.json'), JSON.stringify({ v: 1, news }));

      const pkg = JSON.parse(readFileSync('launcher/package.json', 'utf8')) as { version: string };
      writeFileSync(join(dir, 'surum.json'), JSON.stringify({ v: 1, launcher: pkg.version, url: DOWNLOAD_URL(early) }));
      console.log(`launcher: ${list.length} dosya, ${(bytes / 1048576).toFixed(1)} MB (${version}), ${news.length} haber`);
    },
  };
}
