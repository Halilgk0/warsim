'use strict';
// WarSimBox masaüstü uygulaması (Windows; 2026-12-22). İki pencere:
// - Launcher: haberler, ayarlar, hesap, indirme ve güncelleme, "Oyna". Arayüzü uygulamanın içinde (ui/), sitenin adresinde açılır
//   (https://warsimbox.com/__launcher/): oyunla aynı yerel depoyu (hesap, dil, grafik ayarı) okur.
// - Oyun: sitenin kendisi, ama dosyaları diskten (lib/oyun.cjs indirir). Sitenin adresine giden her istek burada karşılanır:
//   inmiş dosya diskten, /api ve listede olmayanlar (haber görselleri, ansiklopedi) ağdan. Oda bağlantısı (WebSocket) doğrudan
//   sunucuya gider. Service worker yok (sw.js 404).
// Ekran kartı: dizüstünde güçlü kart seçilir, sürücüsü kara listede olan kartta da donanım hızlandırma açık, örtülen pencere
// yavaşlatılmaz.
// Erken erişim sürümü (npm run dist:erken; package.json'a wsbEdition: 'erken' yazılır): erken.warsimbox.com'a bağlanır, "WarSimBox Erken"
// adıyla ayrı kurulur, verisi ayrı klasörde (%LOCALAPPDATA%\WarSimBox Erken). Ad, kurulumun ürün adıyla aynı olmalı (build/installer.nsh).
// Güncelleme: açılışta, oyun kapanıp launcher'a dönünce ve launcher boşta açık dururken (pencereye dönülünce ya da görünürken)
// son kontrolden RECHECK_MS geçtiyse. Bu sonuncusu sessiz: yeni sürüm yoksa ekranda bir şey değişmez, Oyna kapanmaz.
// Denemede: WSB_URL (ör. http://localhost:5329) başka sunucu, WSB_DATA başka veri klasörü, WSB_DEVTOOLS=1 geliştirici araçları,
// WSB_RECHECK_MS yeniden kontrol aralığı, WSB_RETRY_MS hatalı güncellemenin yeniden deneme aralıkları (virgüllü, ms).

const { app, BrowserWindow, protocol, net, ipcMain, shell, dialog, Menu, screen, session } = require('electron');
const path = require('node:path');
const fs = require('node:fs');
const fsp = require('node:fs/promises');
const { GameFiles } = require('./lib/oyun.cjs');

const EDITION = require('./package.json').wsbEdition === 'erken' ? 'erken' : 'ana';
const NAME = EDITION === 'erken' ? 'WarSimBox Erken' : 'WarSimBox';
const SITE = process.env.WSB_URL || (EDITION === 'erken' ? 'https://erken.warsimbox.com' : 'https://warsimbox.com');
const ORIGIN = new URL(SITE).origin;
const SCHEME = new URL(SITE).protocol.slice(0, -1);
const DATA = process.env.WSB_DATA || path.join(process.env.LOCALAPPDATA || app.getPath('appData'), NAME);
const UI_DIR = path.join(__dirname, 'ui');
const ICON = path.join(__dirname, 'ui', 'simge.png');
const DEVTOOLS = !app.isPackaged || process.env.WSB_DEVTOOLS === '1';
const LAUNCHER_URL = `${ORIGIN}/__launcher/index.html`;
/** Launcher boşta açıkken güncellemeye yeniden bakma aralığı (2026-12-22). */
const RECHECK_MS = Number(process.env.WSB_RECHECK_MS) || 10 * 60 * 1000;
/**
 * Güncelleme hatayla biterse kendiliğinden yeniden denenir, bu aralıklarla (1.0.2): site yayınlanırken birkaç dakika bazı dosyalar
 * inmeyebiliyor (eski sürüm hâlâ yayılıyor), dosya başına kısa denemeler buna yetmiyor. Başarı ya da elle deneme sayacı sıfırlar.
 */
const RETRY_MS = (process.env.WSB_RETRY_MS || '20000,40000,60000').split(',').map(Number).filter((n) => n > 0);

app.setName(NAME);
app.setPath('userData', path.join(DATA, 'profil'));
app.commandLine.appendSwitch('force_high_performance_gpu');
app.commandLine.appendSwitch('ignore-gpu-blocklist');
app.commandLine.appendSwitch('enable-gpu-rasterization');
app.commandLine.appendSwitch('disable-backgrounding-occluded-windows');
app.enableSandbox();

// ---------------------------------------------------------------- günlük ve ayarlar

const LOG = path.join(DATA, 'launcher.log');
function log(line) {
  try {
    fs.mkdirSync(DATA, { recursive: true });
    const st = fs.existsSync(LOG) ? fs.statSync(LOG) : null;
    if (st && st.size > 512 * 1024) fs.renameSync(LOG, LOG + '.1');
    fs.appendFileSync(LOG, `${new Date().toISOString()} ${line}\n`);
  } catch {
    /* günlük yazılamadı */
  }
}

const SETTINGS = path.join(DATA, 'ayar.json');
// speedLimit: indirme hızı sınırı, MB/sn (0 sınırsız; SPEED_LIMITS)
const DEFAULTS = { screen: 'full', hideOnPlay: true, afterGame: 'launcher', speedLimit: 0, bounds: null, maximized: true };
const SPEED_LIMITS = [0, 10, 5, 2, 1];
let settings = { ...DEFAULTS };
try {
  settings = { ...DEFAULTS, ...JSON.parse(fs.readFileSync(SETTINGS, 'utf8')) };
} catch {
  /* ilk açılış */
}
function saveSettings() {
  try {
    fs.mkdirSync(DATA, { recursive: true });
    fs.writeFileSync(SETTINGS, JSON.stringify(settings, null, 1));
  } catch (e) {
    log(`ayar yazılamadı: ${e.message}`);
  }
}

// Pencerelerin dili: açılışta sistemin dili, launcher açılınca oyunun dili (warsim.lang)
let lang = 'tr';
const L = (tr, en) => (lang === 'en' ? en : tr);

// ---------------------------------------------------------------- dosyalar ve durum

const bypass = (input, init = {}) => net.fetch(input, { ...init, bypassCustomProtocolHandlers: true });
/** Ağdan indirme: 20 sn'de yanıt gelmezse vazgeçilir (bağlantı asılı kalmasın). signal: durdurma ve veri gelmeyince kesme (lib/oyun.cjs). */
function download(url, signal) {
  const ac = new AbortController();
  const t = setTimeout(() => ac.abort(), 20000);
  const sig = signal ? AbortSignal.any([ac.signal, signal]) : ac.signal;
  return bypass(url, { cache: 'no-store', signal: sig }).finally(() => clearTimeout(t));
}
const files = new GameFiles(path.join(DATA, 'oyun'), ORIGIN, download, log);
files.setLimit((SPEED_LIMITS.includes(settings.speedLimit) ? settings.speedLimit : 0) * 1048576);

/** Launcher'a gösterilen durum. phase: checking | downloading | paused | ready | online | offline | noconnection | error | verifying */
const state = {
  phase: 'checking',
  progress: null,
  error: null,
  version: files.version,
  built: files.built,
  launcher: app.getVersion(),
  newLauncher: null,
  /** Hatalı güncelleme birazdan kendiliğinden yeniden denenecek. */
  retrying: false,
  playing: false,
  site: ORIGIN,
  edition: EDITION,
};

let launcherWin = null;
let gameWin = null;

function push() {
  state.version = files.version;
  state.built = files.built;
  state.playing = !!gameWin;
  if (launcherWin && !launcherWin.isDestroyed()) launcherWin.webContents.send('wsb:durum', state);
}

let lastPush = 0;
function progress(p) {
  state.progress = p;
  const now = Date.now();
  if (now - lastPush > 120 || p.done === p.total) {
    lastPush = now;
    push();
  }
}

/** Oyuncu indirmeyi durdurdu: süren istekler kesilir, inenler kalır; "Devam et" kaldığı yerden sürdürür (check). */
let paused = false;
/** "Devam et"e, durdurulan indirme daha kapanırken basıldı: kapanınca yeniden başlar */
let resumeAsked = false;
function pauseDownload() {
  if (state.phase !== 'downloading') return false;
  paused = true;
  resumeAsked = false;
  files.pause();
  state.phase = 'paused';
  if (state.progress) state.progress = { ...state.progress, rate: 0, eta: null };
  push();
  return true;
}

let lastCheck = 0;
let checking = false;
let retryTimer = null;
let retryCount = 0;

function cancelRetry() {
  clearTimeout(retryTimer);
  retryTimer = null;
  state.retrying = false;
}

/** Hatayla biten güncellemeyi bir süre sonra kendiliğinden yeniden dene (en çok RETRY_MS kadar kez). */
function scheduleRetry() {
  if (retryTimer || retryCount >= RETRY_MS.length) return;
  const ms = RETRY_MS[retryCount++];
  state.retrying = true;
  log(`güncelleme ${Math.round(ms / 1000)} sn sonra yeniden denenecek (${retryCount}/${RETRY_MS.length})`);
  push();
  retryTimer = setTimeout(() => {
    retryTimer = null;
    state.retrying = false;
    if (state.phase === 'error' && !gameWin) check(true);
    else push();
  }, ms);
}

/** Güncelleme kontrolü ve indirme. quiet: launcher boşta açıkken yapılan yeniden kontrol; yeni sürüm yoksa durum değişmez. */
async function check(quiet = false) {
  if (checking || files.busy || gameWin) return;
  cancelRetry();
  checking = true;
  try {
    await runCheck(quiet);
  } finally {
    checking = false;
  }
  if (state.phase === 'error') scheduleRetry();
  else if (state.phase === 'ready') retryCount = 0;
  if (state.phase === 'paused' && resumeAsked) {
    resumeAsked = false;
    check();
  }
}

async function runCheck(quiet) {
  lastCheck = Date.now();
  paused = false;
  if (!quiet) {
    state.phase = 'checking';
    state.error = null;
    state.progress = null;
    push();
  }
  let m;
  try {
    m = await files.remote();
  } catch (e) {
    log(`liste alınamadı: ${e.message}`);
    if (!quiet || !files.ready) {
      state.phase = files.ready ? 'offline' : 'noconnection';
      push();
    }
    return;
  }
  checkLauncher();
  // Liste beklenirken oyun açıldıysa (diskteki sürümle) güncelleme oyun kapanınca yapılır
  if (gameWin) {
    state.phase = files.ready ? 'ready' : 'online';
    push();
    return;
  }
  if (!m) {
    // Sitede liste yok: oyun ağdan açılır (tarayıcıdaki gibi)
    state.phase = 'online';
    push();
    return;
  }
  if (files.version === m.version && files.plan(m).length === 0) {
    if (quiet && state.phase === 'ready') return;
    state.phase = 'ready';
    state.error = null;
    push();
    return;
  }
  if (quiet) log(`yeni sürüm bulundu: ${m.version}`);
  state.phase = 'downloading';
  state.error = null;
  state.progress = null;
  push();
  try {
    const done = await files.update(m, progress);
    state.phase = done ? 'ready' : paused ? 'paused' : files.ready ? 'offline' : 'noconnection';
    if (done) log(`sürüm ${m.version} hazır`);
  } catch (e) {
    state.phase = paused ? 'paused' : 'error';
    state.error = e.message;
  }
  if (state.phase === 'paused') {
    if (state.progress) state.progress = { ...state.progress, rate: 0, eta: null };
  } else state.progress = null;
  push();
}

/** Launcher boşta açıkken (oyun kapalı, indirme ya da denetim yok, durdurulmamış) son kontrolden RECHECK_MS geçtiyse sessiz kontrol. */
function recheckIfIdle(why) {
  if (!launcherWin || gameWin || checking || files.busy) return;
  if (!['ready', 'online', 'offline', 'noconnection', 'error'].includes(state.phase)) return;
  if (Date.now() - lastCheck < RECHECK_MS) return;
  log(`yeniden kontrol (${why})`);
  check(true);
}

async function checkLauncher() {
  try {
    const res = await bypass(`${ORIGIN}/launcher/surum.json?t=${Date.now()}`, { cache: 'no-store' });
    if (!res.ok) return;
    const j = await res.json();
    const newer = (a, b) => {
      const x = String(a).split('.').map(Number);
      const y = String(b).split('.').map(Number);
      for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
      return false;
    };
    state.newLauncher = j.launcher && newer(j.launcher, app.getVersion()) ? { version: j.launcher, url: j.url || null } : null;
    push();
  } catch {
    /* bağlantı yok */
  }
}

// ---------------------------------------------------------------- sitenin adresine giden istekler

const TYPES = {
  html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', mjs: 'text/javascript; charset=utf-8',
  css: 'text/css; charset=utf-8', json: 'application/json; charset=utf-8', webmanifest: 'application/manifest+json',
  txt: 'text/plain; charset=utf-8', xml: 'application/xml', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg',
  jpeg: 'image/jpeg', webp: 'image/webp', gif: 'image/gif', ico: 'image/x-icon', avif: 'image/avif', glb: 'model/gltf-binary',
  gltf: 'model/gltf+json', bin: 'application/octet-stream', wasm: 'application/wasm', mp3: 'audio/mpeg', ogg: 'audio/ogg',
  opus: 'audio/ogg', wav: 'audio/wav', m4a: 'audio/mp4', mp4: 'video/mp4', webm: 'video/webm', woff2: 'font/woff2',
  woff: 'font/woff', ttf: 'font/ttf',
};
const typeOf = (p) => TYPES[path.extname(p).slice(1).toLowerCase()] || 'application/octet-stream';

async function serveFile(file, req) {
  const buf = await fsp.readFile(file);
  const headers = { 'content-type': typeOf(file), 'cache-control': 'no-cache', 'accept-ranges': 'bytes' };
  const range = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range') || '');
  if (range && (range[1] || range[2])) {
    const size = buf.length;
    let start = range[1] ? Number(range[1]) : size - Number(range[2]);
    let end = range[1] && range[2] ? Number(range[2]) : size - 1;
    start = Math.max(0, start);
    end = Math.min(size - 1, end);
    if (start > end) return new Response(null, { status: 416, headers: { 'content-range': `bytes */${size}` } });
    headers['content-range'] = `bytes ${start}-${end}/${size}`;
    return new Response(req.method === 'HEAD' ? null : buf.subarray(start, end + 1), { status: 206, headers });
  }
  headers['content-length'] = String(buf.length);
  return new Response(req.method === 'HEAD' ? null : buf, { status: 200, headers });
}

async function handle(req) {
  const url = new URL(req.url);
  if (url.origin !== ORIGIN) return bypass(req);
  let p;
  try {
    p = decodeURIComponent(url.pathname);
  } catch {
    return bypass(req);
  }
  if (p.startsWith('/__launcher/')) {
    const file = path.normalize(path.join(UI_DIR, p.slice('/__launcher/'.length)));
    if (!file.startsWith(UI_DIR + path.sep)) return new Response('', { status: 404 });
    try {
      return await serveFile(file, req);
    } catch {
      return new Response('', { status: 404 });
    }
  }
  if (p === '/sw.js') return new Response('', { status: 404 });
  if ((req.method !== 'GET' && req.method !== 'HEAD') || p.startsWith('/api/') || p.startsWith('/launcher/')) return bypass(req);
  const rel = p === '/' ? 'index.html' : p.endsWith('/') ? `${p.slice(1)}index.html` : p.slice(1);
  const local = files.localPath(rel);
  if (local) {
    try {
      return await serveFile(local, req);
    } catch (e) {
      log(`diskten okunamadı ${rel}: ${e.message}`);
    }
  }
  return bypass(req);
}

// ---------------------------------------------------------------- pencereler

function windowSize() {
  const wa = screen.getPrimaryDisplay().workAreaSize;
  const width = Math.min(1180, Math.round(wa.width * 0.9));
  const height = Math.min(700, Math.round(wa.height * 0.9), Math.round(width * 0.6));
  return { width, height };
}

function openLauncher() {
  const { width, height } = windowSize();
  launcherWin = new BrowserWindow({
    width,
    height,
    minWidth: Math.min(860, width),
    minHeight: Math.min(500, height),
    frame: false,
    resizable: true,
    maximizable: false,
    fullscreenable: false,
    show: false,
    backgroundColor: '#1b1f20',
    title: NAME,
    icon: ICON,
    webPreferences: {
      preload: path.join(__dirname, 'preload.cjs'),
      contextIsolation: true,
      sandbox: true,
      spellcheck: false,
      devTools: DEVTOOLS,
    },
  });
  guardNavigation(launcherWin, (u) => u.pathname.startsWith('/__launcher/'));
  launcherWin.once('ready-to-show', () => launcherWin.show());
  launcherWin.on('focus', () => recheckIfIdle('pencereye dönüldü'));
  launcherWin.on('closed', () => {
    launcherWin = null;
    if (!gameWin) app.quit();
  });
  launcherWin.loadURL(LAUNCHER_URL);
}

function openGame() {
  if (gameWin) {
    if (gameWin.isMinimized()) gameWin.restore();
    gameWin.focus();
    return;
  }
  const wa = screen.getPrimaryDisplay().workArea;
  const b = settings.bounds;
  const fits = b && screen.getAllDisplays().some((d) => {
    const a = d.workArea;
    return b.x >= a.x - 40 && b.y >= a.y - 40 && b.x + 200 <= a.x + a.width && b.y + 120 <= a.y + a.height;
  });
  gameWin = new BrowserWindow({
    ...(fits ? b : { width: Math.min(1600, wa.width), height: Math.min(900, wa.height) }),
    minWidth: 800,
    minHeight: 450,
    show: false,
    backgroundColor: '#1d2224',
    title: NAME,
    icon: ICON,
    autoHideMenuBar: true,
    fullscreen: settings.screen === 'full',
    webPreferences: {
      preload: path.join(__dirname, 'preload-game.cjs'),
      contextIsolation: true,
      sandbox: true,
      spellcheck: false,
      devTools: DEVTOOLS,
    },
  });
  const g = gameWin;
  if (settings.screen !== 'full' && (settings.maximized || !fits)) g.maximize();
  guardNavigation(g, (u) => u.pathname === '/' || u.pathname === '/index.html');
  g.once('ready-to-show', () => g.show());
  const fsEvent = () => !g.isDestroyed() && g.webContents.send('wsb:tamekran', g.isFullScreen());
  g.on('enter-full-screen', fsEvent);
  g.on('leave-full-screen', fsEvent);
  g.webContents.on('before-input-event', (e, input) => {
    if (input.type !== 'keyDown') return;
    if (input.key === 'F11' || (input.alt && input.key === 'Enter')) {
      g.setFullScreen(!g.isFullScreen());
      e.preventDefault();
    } else if (DEVTOOLS && input.key === 'F12') {
      g.webContents.toggleDevTools();
    }
  });
  // Kaydedilmemiş ilerleme (oyunun beforeunload'ı): pencere kapanmadan sorulur
  g.webContents.on('will-prevent-unload', (e) => {
    const r = dialog.showMessageBoxSync(g, {
      type: 'question',
      buttons: [L('Çık', 'Quit'), L('Oyuna dön', 'Back to the game')],
      defaultId: 1,
      cancelId: 1,
      noLink: true,
      title: NAME,
      message: L('Son kayıttan sonraki ilerleme kaydedilmedi.', 'Progress since the last save has not been saved.'),
      detail: L('Yine de çıkılsın mı?', 'Quit anyway?'),
    });
    if (r === 0) e.preventDefault();
  });
  g.webContents.on('render-process-gone', (_e, d) => {
    log(`oyun süreci kapandı: ${d.reason} (${d.exitCode})`);
    if (d.reason === 'clean-exit' || g.isDestroyed()) return;
    const r = dialog.showMessageBoxSync(g, {
      type: 'error',
      buttons: [L('Yeniden aç', 'Reopen'), L('Kapat', 'Close')],
      defaultId: 0,
      noLink: true,
      title: NAME,
      message: L('Oyun beklenmedik biçimde kapandı.', 'The game closed unexpectedly.'),
      detail: L('Kayıtların bulutta ve bu bilgisayarda duruyor.', 'Your saves are safe in the cloud and on this computer.'),
    });
    if (r === 0) g.reload();
    else g.close();
  });
  g.on('close', () => {
    if (g.isFullScreen()) return;
    settings.maximized = g.isMaximized();
    if (!g.isMaximized() && !g.isMinimized()) settings.bounds = g.getBounds();
    saveSettings();
  });
  g.on('closed', () => {
    gameWin = null;
    push();
    if (settings.afterGame === 'quit' || !launcherWin) {
      app.quit();
      return;
    }
    launcherWin.show();
    launcherWin.focus();
    check();
  });
  g.loadURL(`${ORIGIN}/`);
  if (settings.hideOnPlay && launcherWin) launcherWin.hide();
  push();
}

/** Pencere yalnız kendi sayfasında kalır; öbür bağlantılar varsayılan tarayıcıda açılır. */
function guardNavigation(win, allowed) {
  win.webContents.setWindowOpenHandler(({ url }) => {
    openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e, url) => {
    let u;
    try {
      u = new URL(url);
    } catch {
      e.preventDefault();
      return;
    }
    if (u.origin === ORIGIN && allowed(u)) return;
    e.preventDefault();
    openExternal(url);
  });
  win.webContents.on('will-attach-webview', (e) => e.preventDefault());
}

function openExternal(url) {
  try {
    const u = new URL(url);
    if (u.protocol === 'https:' || u.protocol === 'http:' || u.protocol === 'mailto:') shell.openExternal(u.href);
  } catch {
    /* geçersiz adres */
  }
}

// ---------------------------------------------------------------- launcher ile konuşma

const fromLauncher = (e) => !!launcherWin && e.sender === launcherWin.webContents;
const fromGame = (e) => !!gameWin && e.sender === gameWin.webContents;

ipcMain.handle('wsb:durum', (e) => (fromLauncher(e) ? state : null));
ipcMain.handle('wsb:oyna', (e) => {
  if (!fromLauncher(e)) return false;
  if (!['ready', 'online', 'offline'].includes(state.phase) && !(state.phase === 'error' && files.ready)) return false;
  cancelRetry();
  openGame();
  return true;
});
ipcMain.handle('wsb:durdur', (e) => (fromLauncher(e) ? pauseDownload() : false));
ipcMain.handle('wsb:devam', (e) => {
  if (!fromLauncher(e) || state.phase !== 'paused') return false;
  if (files.busy) resumeAsked = true;
  else check();
  return true;
});
ipcMain.handle('wsb:yeniden', (e) => {
  if (!fromLauncher(e)) return;
  retryCount = 0;
  check();
});
ipcMain.handle('wsb:dogrula', async (e) => {
  if (!fromLauncher(e) || files.busy || gameWin || checking) return false;
  cancelRetry();
  retryCount = 0;
  state.phase = 'verifying';
  state.progress = { done: 0, total: files.have.size };
  push();
  const bad = await files.verify(progress);
  await check();
  return bad;
});
ipcMain.handle('wsb:ayar', (e) => (fromLauncher(e) ? { screen: settings.screen, hideOnPlay: settings.hideOnPlay, afterGame: settings.afterGame, speedLimit: settings.speedLimit } : null));
ipcMain.handle('wsb:ayarla', (e, k, v) => {
  if (!fromLauncher(e)) return;
  if (k === 'screen' && (v === 'full' || v === 'window')) settings.screen = v;
  else if (k === 'hideOnPlay') settings.hideOnPlay = !!v;
  else if (k === 'afterGame' && (v === 'launcher' || v === 'quit')) settings.afterGame = v;
  else if (k === 'speedLimit' && SPEED_LIMITS.includes(Number(v))) {
    settings.speedLimit = Number(v);
    files.setLimit(settings.speedLimit * 1048576);
  } else return;
  saveSettings();
});
ipcMain.handle('wsb:sistem', async (e) => {
  if (!fromLauncher(e)) return null;
  let gpu = null;
  try {
    const info = await app.getGPUInfo('complete');
    gpu = info.auxAttributes?.glRenderer || null;
    // ANGLE (Intel, Intel(R) Arc(TM) B580 Graphics (0x0000E20B) Direct3D11 vs_5_0 ps_5_0, D3D11-…) → kartın adı
    const m = gpu && /^ANGLE \([^,]+, (.+?)(?: \(0x[0-9a-f]+\))?(?: Direct3D| OpenGL| Vulkan|,)/i.exec(gpu);
    if (m) gpu = m[1];
  } catch {
    /* bilgi yok */
  }
  return { launcher: app.getVersion(), electron: process.versions.electron, chrome: process.versions.chrome, gpu, size: await files.size(), data: DATA };
});
ipcMain.on('wsb:dil', (e, l) => {
  if (fromLauncher(e) && (l === 'tr' || l === 'en')) lang = l;
});
ipcMain.on('wsb:pencere', (e, a) => {
  if (!fromLauncher(e)) return;
  if (a === 'kucult') launcherWin.minimize();
  else if (a === 'kapat') launcherWin.close();
});
ipcMain.on('wsb:dis', (e, url) => {
  if (fromLauncher(e)) openExternal(url);
});
ipcMain.on('wsb:klasor', (e) => {
  if (fromLauncher(e)) shell.openPath(DATA);
});

// Oyun penceresi
ipcMain.on('wsb:tamekran?', (e) => {
  e.returnValue = fromGame(e) ? gameWin.isFullScreen() : false;
});
ipcMain.on('wsb:tamekran', (e, on) => {
  if (fromGame(e)) gameWin.setFullScreen(!!on);
});
ipcMain.on('wsb:cik', (e) => {
  if (fromGame(e)) gameWin.close();
});

// ---------------------------------------------------------------- açılış

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => {
    const w = gameWin || launcherWin;
    if (!w) return;
    if (w.isMinimized()) w.restore();
    w.show();
    w.focus();
  });
  app.whenReady().then(() => {
    lang = app.getLocale().toLowerCase().startsWith('tr') ? 'tr' : 'en';
    log(`açılış ${app.getVersion()} (Electron ${process.versions.electron}), site ${ORIGIN}, oyun ${files.version || 'yok'}`);
    Menu.setApplicationMenu(null);
    protocol.handle(SCHEME, handle);
    // İzinler: yalnız sitenin kendisi, yalnız tam ekran ve panoya yazma
    const allow = new Set(['fullscreen', 'clipboard-sanitized-write']);
    session.defaultSession.setPermissionRequestHandler((wc, perm, cb, details) => {
      let ok = false;
      try {
        ok = allow.has(perm) && new URL(details.requestingUrl).origin === ORIGIN;
      } catch {
        ok = false;
      }
      cb(ok);
    });
    app.on('child-process-gone', (_e, d) => log(`alt süreç kapandı: ${d.type} ${d.reason}`));
    openLauncher();
    check();
    // açık duran launcher da yeni sürümü görsün (yalnız görünürken; küçültülmüş ya da gizliyken pencereye dönünce bakar)
    setInterval(() => {
      if (launcherWin && launcherWin.isVisible() && !launcherWin.isMinimized()) recheckIfIdle('süre doldu');
    }, Math.min(60 * 1000, RECHECK_MS));
  });
  app.on('window-all-closed', () => app.quit());
}
