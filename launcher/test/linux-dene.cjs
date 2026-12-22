'use strict';
// Linux paketlerinin denemesi (GitHub Actions, .github/workflows/masaustu-linux.yml; Playwright _electron, xvfb altında).
// Uygulama açılır, oyun dosyaları sitenin listesine göre iner ("Oyun hazır"), Oyna ile oyun penceresi açılır ve ana menü gelir.
// Ekran görüntüleri ve sonuç satırları çıktı klasörüne (SONUC.txt). Oyun dosyaları WSB_DATA'ya iner; denemeler aynı klasörü
// paylaşırsa yalnız ilki indirir.
// Kullanım: node linux-dene.cjs <çalıştırılabilir> <ad> <çıktı klasörü>
const fs = require('fs');
const path = require('path');
const { _electron } = require('playwright-core');

const [exe, name, out] = process.argv.slice(2);
const t0 = Date.now();
const log = (s) => {
  const line = `[${name}] ${((Date.now() - t0) / 1000).toFixed(1)} sn: ${s}`;
  console.log(line);
  fs.appendFileSync(path.join(out, 'SONUC.txt'), line + '\n');
};

(async () => {
  let app;
  try {
    app = await _electron.launch({ executablePath: exe, env: { ...process.env }, timeout: 90000 });
    const proc = app.process();
    proc.stderr.on('data', (d) => fs.appendFileSync(path.join(out, `${name}-stderr.txt`), d));
    const l = await app.firstWindow();
    const errors = [];
    l.on('pageerror', (e) => errors.push(e.message));
    let s = { phase: '?' };
    for (;;) {
      s = await l.evaluate(() => window.wsb.durum());
      if (s.phase === 'ready' || Date.now() - t0 > 300000) break;
      await l.waitForTimeout(500);
    }
    await l.waitForTimeout(800);
    await l.screenshot({ path: path.join(out, `${name}-launcher.png`) });
    const st = await l.evaluate(() => `${document.getElementById('st').textContent} | ${document.getElementById('sub').textContent}`);
    log(`launcher: ${s.phase} | ${st} | hatalar ${JSON.stringify(errors)}`);
    if (s.phase !== 'ready') throw new Error('oyun hazır olmadı');
    const next = app.waitForEvent('window', { timeout: 60000 });
    await l.click('#play');
    const g = await next;
    await g.waitForSelector('#mainmenu .mm-top', { timeout: 180000 });
    await g.waitForTimeout(4000);
    await g.screenshot({ path: path.join(out, `${name}-oyun.png`) });
    log('oyun penceresi: ana menü açıldı');
    log('TAMAM');
  } catch (e) {
    log(`HATA ${(e && e.message ? e.message : String(e)).split('\n')[0]}`);
    process.exitCode = 1;
  } finally {
    if (app) await app.close().catch(() => {});
  }
})();
