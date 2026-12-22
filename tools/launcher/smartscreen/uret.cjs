// İndirme sayfasının SmartScreen görselleri (public/indir/smartscreen-*.png). Kaynak: Windows'un Türkçe uyarısının ekran
// görüntüleri (kaynak-1/2.png, 2026-12-22). İkisi aynı çerçeveye kırpılır; İngilizcesinde yazılar zemin rengiyle örtülüp Segoe UI
// ile yeniden yazılır (ölçüler özgün görüntüye göre ayarlı: chk1/chk2 Türkçeyi aynı yolla çizer, karşılaştırmak için); tıklanacak
// yer işaretlenir. Yazı 2 kat çizilip küçültülür: Chrome'un 1 kat yazısı Windows'un ClearType'ından kalın görünüyor.
// Dosya adı launcher/package.json sürümünden: launcher sürümü değişince yeniden üret. Windows'ta çalışır (Segoe UI gerekir).
// Kullanım: PW=<playwright-core> FF=<ffmpeg> node tools/launcher/smartscreen/uret.cjs [çıktı klasörü] [ad...]
//   adlar: tr1 en1 tr2a en2a tr2e en2e (varsayılan: hepsi, public/indir'e), chk1 chk2 (yalnız adıyla)
const { chromium } = require(process.env.PW);
const fs = require('fs');
const path = require('path');

const OUT = process.argv[2] || path.join(__dirname, '../../../public/indir');
const ONLY = process.argv.slice(3);
const VER = require('../../../launcher/package.json').version;
const W = 523, H = 489; // ortak çerçeve (kaynak-1 koordinatları)
const BG = '#0067c0';
const SRC = {
  1: { file: path.join(__dirname, 'kaynak-1.png'), dx: 0, dy: 0 },
  2: { file: path.join(__dirname, 'kaynak-2.png'), dx: -5, dy: -3 },
};
// Yazı düzeni (çerçeve koordinatları). Ayarlar chk1/chk2 ile özgün görüntüye göre bulundu.
const K = {
  bodyLeft: 16, bodyTop: 73.6, bodyWidth: 495, lh: 20, body: 14,
  titleLeft: 13.2, titleTop: 16.4, title: 28.4, titleW: 350,
  rowGap: 13, rowPitch: 24, valueLeft: 88,
  btnSize: 13.33, btnWeight: 700, btnDy: 0, rowLeft: 17.5, underline: 4.5, linkDx: -1, enBodyWidth: 480,
};
Object.assign(K, JSON.parse(process.env.K || '{}'));
const BTN = { run: { x: 257, y: 435, w: 125, h: 35 }, dont: { x: 401, y: 435, w: 97, h: 35 } };

const T = {
  tr: {
    title: 'Windows kişisel bilgisayarınızı korudu',
    body: 'Microsoft Defender SmartScreen tanınmayan bir uygulamanın başlamasını engelledi. Bu uygulamayı çalıştırmak bilgisayarınızın güvenliğini tehlikeye sokabilir.',
    more: 'Ek bilgi', app: 'Uygulama:', pub: 'Yayımcı:', unknown: 'Bilinmeyen yayıncı', run: 'Yine de çalıştır', dont: 'Çalıştırma',
  },
  en: {
    title: 'Windows protected your PC',
    body: 'Microsoft Defender SmartScreen prevented an unrecognized app from starting. Running this app might put your PC at risk.',
    more: 'More info', app: 'App:', pub: 'Publisher:', unknown: 'Unknown publisher', run: 'Run anyway', dont: "Don't run",
  },
};
const FILE = { erken: `WarSimBox-Erken-Kurulum-${VER}.exe`, ana: `WarSimBox-Kurulum-${VER}.exe` };
// çıktı adları (sayfa: erken sitede -erken, Türkçe/İngilizce lang ile)
const NAMES = { tr1: 'smartscreen-1-tr', en1: 'smartscreen-1-en', tr2a: 'smartscreen-2-tr', en2a: 'smartscreen-2-en', tr2e: 'smartscreen-2-tr-erken', en2e: 'smartscreen-2-en-erken' };

// Görsel tanımları: kaynak, yeniden yazılacak dil (yoksa özgün yazı kalır), dosya adı, işaret
const JOBS = {
  chk1: { src: 1, lang: 'tr', dlg: 1 },
  chk2: { src: 2, lang: 'tr', dlg: 2, file: FILE.erken },
  tr1: { src: 1, mark: 'link', linkBox: { x: 14, y: 139, w: 47, h: 16 } },
  tr2e: { src: 2, mark: 'run', swapFile: FILE.erken }, // kaynaktaki ad 1.0.0'ın; güncel sürümün adı yazılır
  tr2a: { src: 2, mark: 'run', swapFile: FILE.ana },
  en1: { src: 1, lang: 'en', dlg: 1, mark: 'link' },
  en2e: { src: 2, lang: 'en', dlg: 2, file: FILE.erken, mark: 'run' },
  en2a: { src: 2, lang: 'en', dlg: 2, file: FILE.ana, mark: 'run' },
};

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const patch = (x, y, w, h, c = BG) => `<i style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:${c}"></i>`;

function html(job) {
  const s = SRC[job.src];
  const img = 'data:image/png;base64,' + fs.readFileSync(s.file).toString('base64');
  let parts = '';
  if (job.lang) {
    const t = T[job.lang];
    // eski yazıları ört: başlık, gövde (+ bağlantı ya da satırlar), düğme yazıları
    parts += patch(8, 18, 466, 40);
    parts += patch(8, 72, 510, job.dlg === 1 ? 88 : 124);
    parts += patch(BTN.dont.x + 3, BTN.dont.y + 4, BTN.dont.w - 6, BTN.dont.h - 8, '#fff');
    if (job.dlg === 2) parts += patch(BTN.run.x + 3, BTN.run.y + 4, BTN.run.w - 6, BTN.run.h - 8, '#fff');
    parts += `<div class="t" style="left:${K.titleLeft}px;top:${K.titleTop}px;font-size:${K.title}px;font-weight:${K.titleW};line-height:normal">${esc(t.title)}</div>`;
    // gövde akışı: metin, sonra bağlantı (1) ya da boşluk + uygulama/yayımcı satırları (2)
    let flow = `<p class="b">${esc(t.body)}</p>`;
    if (job.dlg === 1) flow += `<p class="b" style="margin-left:${K.linkDx}px"><span id="more" style="text-decoration:underline;text-underline-offset:${K.underline}px">${esc(t.more)}</span></p>`;
    else flow += `<div class="rows" style="margin-top:${K.rowGap}px">`
      + `<div class="r"><span>${esc(t.app)}</span><span class="v">${esc(job.file)}</span></div>`
      + `<div class="r"><span>${esc(t.pub)}</span><span class="v">${esc(t.unknown)}</span></div></div>`;
    parts += `<div class="t" style="left:${K.bodyLeft}px;top:${K.bodyTop}px;width:${job.lang === 'en' ? K.enBodyWidth : K.bodyWidth}px;font-size:${K.body}px;line-height:${K.lh}px">${flow}</div>`;
    const btn = (b, label) => `<div class="btn" id="btn-${b}" style="left:${BTN[b].x}px;top:${BTN[b].y + K.btnDy}px;width:${BTN[b].w}px;height:${BTN[b].h}px">${esc(label)}</div>`;
    parts += btn('dont', t.dont);
    if (job.dlg === 2) parts += btn('run', t.run);
  }
  if (job.swapFile) {
    // yalnız dosya adını değiştir (Türkçe, ana sürüm)
    parts += patch(K.valueLeft - 2, 148, 240, 21);
    parts += `<div class="t" style="left:${K.valueLeft}px;top:${K.bodyTop + 3 * K.lh + K.rowGap}px;font-size:${K.body}px;line-height:${K.lh}px">${esc(job.swapFile)}</div>`;
  }
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  html,body{margin:0;background:#000}
  #c{position:relative;width:${W}px;height:${H}px;overflow:hidden;background:url(${img}) ${s.dx}px ${s.dy}px no-repeat;image-rendering:pixelated}
  #c i{position:absolute;display:block}
  .t{position:absolute;color:#fff;font-family:"Segoe UI";white-space:normal}
  .t p{margin:0}
  .rows .r{display:grid;padding-left:${K.rowLeft - K.bodyLeft}px;grid-template-columns:${K.valueLeft - K.rowLeft}px auto;height:${K.rowPitch}px;line-height:${K.lh}px;white-space:nowrap}
  .btn{position:absolute;display:flex;align-items:center;justify-content:center;font-family:"Segoe UI";font-size:${K.btnSize}px;font-weight:${K.btnWeight};color:#000}
  .ring{position:absolute;border:3px solid #ffb81c;border-radius:7px;box-shadow:0 0 0 1px rgba(0,0,0,.45),0 0 8px 1px rgba(255,184,28,.5),inset 0 0 0 1px rgba(0,0,0,.25)}
  .cur{position:absolute;width:22px;height:32px;filter:drop-shadow(1px 2px 1.5px rgba(0,0,0,.55))}
  </style></head><body><div id="c">${parts}</div></body></html>`;
}

// tıklanacak yere halka ve fare oku
async function mark(page, job) {
  if (!job.mark) return;
  const box = await page.evaluate(({ job, BTN }) => {
    if (job.mark === 'run') return BTN.run;
    if (job.linkBox) return job.linkBox;
    const r = document.getElementById('more').getBoundingClientRect();
    const c = document.getElementById('c').getBoundingClientRect();
    return { x: r.left - c.left - 1, y: r.top - c.top + 4.7, w: r.width + 1, h: 16 };
  }, { job, BTN });
  const pad = job.mark === 'run' ? [5, 5] : [6, 3];
  await page.evaluate(({ box, pad, isBtn }) => {
    const c = document.getElementById('c');
    const ring = document.createElement('div');
    ring.className = 'ring';
    Object.assign(ring.style, { left: (box.x - pad[0] - 3) + 'px', top: (box.y - pad[1] - 3) + 'px', width: (box.w + 2 * pad[0]) + 'px', height: (box.h + 2 * pad[1]) + 'px' });
    c.appendChild(ring);
    const tipX = isBtn ? box.x + box.w - 11 : box.x + box.w + 1;
    const tipY = isBtn ? box.y + box.h * 0.5 : box.y + box.h * 0.55;
    const cur = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    cur.setAttribute('viewBox', '0 0 22 32');
    cur.setAttribute('class', 'cur');
    cur.innerHTML = '<path d="M1.5 1.5 L1.5 24.5 L7.2 19.2 L11 28.5 L15 26.8 L11.2 17.6 L19 17.6 Z" fill="#fff" stroke="#000" stroke-width="1.6" stroke-linejoin="round"/>';
    cur.style.left = (tipX - 1.5) + 'px';
    cur.style.top = (tipY - 1.5) + 'px';
    c.appendChild(cur);
  }, { box, pad, isBtn: job.mark === 'run' });
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const SS = Number(process.env.SS || 2);
  const ctx = await browser.newContext({ deviceScaleFactor: SS, viewport: { width: 700, height: 600 } });
  const page = await ctx.newPage();
  for (const [name, job] of Object.entries(JOBS)) {
    if (ONLY.length ? !ONLY.includes(name) : !NAMES[name]) continue;
    await page.setContent(html(job));
    await page.evaluate(() => document.fonts.ready);
    await mark(page, job);
    const lines = await page.evaluate(() => [...document.querySelectorAll('.t p, .rows .r')].map((e) => {
      const rs = [...e.getClientRects()]; return rs.length + ' kutu';
    }));
    const file = path.join(OUT, (NAMES[name] || name) + '.png');
    const big = file.replace(/\.png$/, '-2x.png');
    await page.locator('#c').screenshot({ path: SS > 1 ? big : file });
    if (SS > 1) {
      require('child_process').execFileSync(process.env.FF, ['-v', 'error', '-y', '-i', big, '-vf', `scale=${W}:${H}:flags=area`, '-frames:v', '1', '-update', '1', file]);
      fs.unlinkSync(big);
    }
    console.log(name, '→', file, lines.join(' | '));
  }
  await browser.close();
})();
