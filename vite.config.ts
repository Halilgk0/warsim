import { defineConfig, type Plugin } from 'vite';
import { appendFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { encyclopedia } from './tools/ansiklopedi/vite';
import { serviceWorker } from './tools/sw/vite';

// Göreli adresler: oyun bir alt klasörde de açılabilsin (itch.io).
// Geliştirmede /api istekleri yerel sunucuya (npm run serve, wrangler dev: 8787) gider.
// Ansiklopedi sayfaları (düz HTML) ve site haritası derlemede üretilir (tools/ansiklopedi/vite.ts); internetsiz oyun için
// service worker da (tools/sw/vite.ts).
// Erken erişim (--mode erken, .env.erken; src/edition.ts): çıktı dist-erken/, geliştirmede 5174 ve yerel sunucusu 8788
// (npm run dev:erken, npm run serve:erken). Arama motorlarına kapalı: ana sitenin kopyası olarak çıkmasın.
export default defineConfig(({ mode }) => {
  const early = mode === 'erken';
  // Node tarafında yüklenen kod da (derlemede ansiklopedi sayfaları ve site haritası) sürümü bilsin: src/edition.ts
  if (early) process.env.VITE_EDITION = 'erken';
  return {
    base: './',
    build: early ? { outDir: 'dist-erken' } : {},
    server: early ? { port: 5174, strictPort: true, proxy: { '/api': 'http://localhost:8788' } } : { proxy: { '/api': 'http://localhost:8787' } },
    plugins: [...(early ? [noIndex()] : []), encyclopedia(), serviceWorker()],
  };
});

/** Erken erişim derlemesi: robots.txt her şeyi kapatır, her yanıta noindex başlığı (Cloudflare _headers). */
function noIndex(): Plugin {
  let outDir = 'dist-erken';
  return {
    name: 'erken-noindex',
    apply: 'build',
    configResolved(c) {
      outDir = c.build.outDir;
    },
    writeBundle() {
      writeFileSync(join(outDir, 'robots.txt'), 'User-agent: *\nDisallow: /\n');
      appendFileSync(join(outDir, '_headers'), '\n# Erken erişim: arama motorlarına kapalı\n/*\n  X-Robots-Tag: noindex\n');
    },
  };
}
