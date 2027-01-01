import { defineConfig, type Plugin } from 'vite';
import { appendFileSync, readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { encyclopedia } from './tools/ansiklopedi/vite';
import { serviceWorker } from './tools/sw/vite';
import { launcherFiles } from './tools/launcher/vite';
import { derivedSpecs } from './tools/turetim/vite';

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
  // Ses listesinin sürümü (src/audio/sound.ts listeyi ?v= ile ister): liste değişince adresi de değişir, güncellemeden sonraki ilk
  // açılışta eski service worker önbellekten eski listeyi veremez. Boşluk ve satır sonu sayılmaz: Windows'taki (CRLF) ve
  // Cloudflare'deki (LF) derlemenin paketi aynı kalsın.
  const soundsRev = createHash('sha1')
    .update(JSON.stringify(JSON.parse(readFileSync('public/sounds/manifest.json', 'utf8'))))
    .digest('hex')
    .slice(0, 10);
  return {
    base: './',
    define: { __SOUNDS_REV__: JSON.stringify(soundsRev) },
    build: {
      ...(early ? { outDir: 'dist-erken' } : {}),
      // Three.js ayrı parçada: sürümden sürüme değişmez, güncellemede yeniden inmez (tools/sw/vite.ts). Uçak modelleri (modelLoad.ts ve
      // içe aktardıkları) da: aynı parça işçide de çalışır, modeller arka planda kurulur
      rollupOptions: {
        output: {
          manualChunks: (id) => (id.includes('/node_modules/three/build/') ? 'three' : id.endsWith('/src/render/modelLoad.ts') ? 'modeller' : undefined),
        },
      },
    },
    // ws: oda bağlantısı (çok oyunculu, /api/rooms/<oda>/ws) da yerel sunucuya geçer. WSB_API: başka bir yerel sunucu (ör. ikinci
    // çalışma kopyası 127.0.0.1:8790)
    server: early
      ? { port: 5174, strictPort: true, proxy: { '/api': { target: process.env.WSB_API ?? 'http://localhost:8788', ws: true } } }
      : { proxy: { '/api': { target: process.env.WSB_API ?? 'http://localhost:8787', ws: true } } },
    // launcherFiles: masaüstü uygulamasının dosya listesi ve haberleri (dist/launcher/; erken erişimde dist-erken/launcher/, onu
    // "WarSimBox Erken" uygulaması okur)
    // derivedSpecs: uçakların türetilen başarımı derlemede hesaplanır (tools/turetim/vite.ts)
    plugins: [derivedSpecs(), ...(early ? [noIndex()] : []), launcherFiles(early), encyclopedia(), serviceWorker()],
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
