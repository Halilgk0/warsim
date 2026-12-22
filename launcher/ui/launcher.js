'use strict';
// Launcher arayüzü. Sitenin adresinde açılır (main.cjs): oyunla aynı yerel depo. Okunan oyun anahtarları: warsim.lang (dil),
// warsim.auth.v1 (hesabın adı), warsim.settings.v2 (grafik kalitesi; yazarken yalnız kalite ve "otomatik seçim bitti").
// Launcher'ın kendi anahtarları warsim.launcher.* (arka plan sırası, haberlerin son hâli).

const SOCIAL = [{"name":"Instagram","url":"https://www.instagram.com/warsimbox/","path":"M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"},{"name":"YouTube","url":"https://www.youtube.com/@Warsimbox","path":"M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"},{"name":"TikTok","url":"https://www.tiktok.com/@warsimbox0","path":"M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"}];
const $ = (id) => document.getElementById(id);
const api = window.wsb;

// ---------------------------------------------------------------- dil

let lang = (() => {
  try {
    const s = localStorage.getItem('warsim.lang');
    if (s === 'tr' || s === 'en') return s;
  } catch {
    /* depo kapalı */
  }
  return (navigator.language || 'tr').toLowerCase().startsWith('tr') ? 'tr' : 'en';
})();
const L = (tr, en) => (lang === 'en' ? en : tr);

function applyLang() {
  document.documentElement.lang = lang;
  for (const el of document.querySelectorAll('[data-tr]')) el.textContent = lang === 'en' ? el.dataset.en : el.dataset.tr;
  for (const el of document.querySelectorAll('[data-tr-label]')) {
    const t = lang === 'en' ? el.dataset.enLabel : el.dataset.trLabel;
    el.title = t;
    el.setAttribute('aria-label', t);
  }
  api.dil(lang);
}

function setLang(l) {
  lang = l;
  try {
    localStorage.setItem('warsim.lang', l);
  } catch {
    /* depo kapalı */
  }
  applyLang();
  renderAll();
}

const fmtDate = (iso) => {
  const d = new Date(`${iso}T12:00:00`);
  return Number.isNaN(d.getTime()) ? iso : new Intl.DateTimeFormat(lang === 'en' ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long', year: 'numeric' }).format(d);
};
const num = (x, d) => new Intl.NumberFormat(lang === 'en' ? 'en-GB' : 'tr-TR', { minimumFractionDigits: d, maximumFractionDigits: d }).format(x);
const mb = (b) => `${num(b / 1048576, b < 10485760 ? 1 : 0)} MB`;
const perSec = (r) => `${num(r / 1048576, r < 10485760 ? 1 : 0)} MB/${L('sn', 's')}`;
/** Kalan süre: 45 sn, 3 dk, 1 sa 5 dk */
function timeLeft(sec) {
  const s = Math.max(1, Math.round(sec));
  if (s < 60) return L(`${s} sn kaldı`, `${s} s left`);
  const min = Math.round(s / 60);
  if (min < 60) return L(`${min} dk kaldı`, `${min} min left`);
  const h = Math.floor(min / 60);
  const m = min % 60;
  return m ? L(`${h} sa ${m} dk kaldı`, `${h} h ${m} min left`) : L(`${h} sa kaldı`, `${h} h left`);
}
const percent = (f) => (lang === 'en' ? `${Math.floor(f * 100)}%` : `%${Math.floor(f * 100)}`);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

// ---------------------------------------------------------------- arka plan

(function pickArt() {
  let last = 0;
  try {
    last = Number(localStorage.getItem('warsim.launcher.arka')) || 0;
  } catch {
    /* depo kapalı */
  }
  let n = 1 + Math.floor(Math.random() * 8);
  if (n === last) n = (n % 8) + 1;
  try {
    localStorage.setItem('warsim.launcher.arka', String(n));
  } catch {
    /* depo kapalı */
  }
  const img = $('art');
  img.onload = () => img.classList.add('on');
  img.src = `arka/${n}.webp`;
})();

// ---------------------------------------------------------------- hesap

function account() {
  try {
    const raw = localStorage.getItem('warsim.auth.v1');
    const j = raw ? JSON.parse(raw) : null;
    return j && j.token ? { name: (j.account && j.account.name) || null } : null;
  } catch {
    return null;
  }
}

function renderWho() {
  const acc = account();
  const who = $('who');
  if (acc && acc.name) {
    who.innerHTML = `<span class="av">${esc(acc.name.trim().charAt(0).toLocaleUpperCase(lang))}</span><div><b>${esc(acc.name)}</b><small>${L('Kayıtların bulutta', 'Your saves are in the cloud')}</small></div>`;
  } else if (acc) {
    who.innerHTML = `<span class="av">?</span><div><b>${L('Hesabın açık', 'Logged in')}</b><small>${L('Kayıtların bulutta', 'Your saves are in the cloud')}</small></div>`;
  } else {
    who.innerHTML = `<span class="av guest"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="8.5" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4.5 20c1.2-3.6 4-5.5 7.5-5.5s6.3 1.9 7.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></span><div><b>${L('Misafir', 'Guest')}</b><small>${L('Oyunda giriş yapınca kayıtların buluta gider', 'Log in from the game to keep your saves in the cloud')}</small></div>`;
  }
}

// ---------------------------------------------------------------- haberler

let news = null;
let lead = 0;

function cachedNews() {
  try {
    return JSON.parse(localStorage.getItem('warsim.launcher.haberler') || 'null');
  } catch {
    return null;
  }
}

async function loadNews() {
  news = cachedNews();
  renderNews();
  try {
    const res = await fetch(`/launcher/haberler.json?t=${Date.now()}`, { cache: 'no-store' });
    if (!res.ok) throw new Error(String(res.status));
    const j = await res.json();
    if (!j || !Array.isArray(j.news)) throw new Error('biçim');
    news = j;
    try {
      localStorage.setItem('warsim.launcher.haberler', JSON.stringify(j));
    } catch {
      /* depo dolu */
    }
    renderNews();
  } catch {
    /* bağlantı yok: son görülen haberler */
  }
}

function renderNews() {
  const pane = $('tab-news');
  const items = news && news.news ? news.news : [];
  if (!items.length) {
    pane.innerHTML = `<p class="empty">${L('Haberler bağlantı gelince burada görünür.', 'News appears here once you are online.')}</p>`;
    return;
  }
  const text = (n) => (lang === 'en' && n.en ? n.en : n.tr);
  lead = Math.min(lead, items.length - 1);
  const n = items[lead];
  const t = text(n);
  pane.innerHTML = `
    <div class="cover"><img src="${esc(t.cover)}" alt=""></div>
    <article class="lead"><time>${fmtDate(n.date)}</time><h2>${esc(t.title)}</h2><p>${esc(t.summary)}</p></article>
    <div class="list">${items
      .map((x, i) => `<button data-n="${i}" aria-current="${i === lead}"><time>${fmtDate(x.date)}</time><span>${esc(text(x).title)}</span></button>`)
      .join('')}</div>`;
  const img = pane.querySelector('.cover img');
  if (img) img.addEventListener('error', () => img.remove());
}

$('tab-news').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-n]');
  if (!b) return;
  lead = Number(b.dataset.n);
  renderNews();
});

// ---------------------------------------------------------------- sekmeler

for (const tab of document.querySelectorAll('.tabs button')) {
  tab.addEventListener('click', () => {
    for (const t of document.querySelectorAll('.tabs button')) t.setAttribute('aria-selected', String(t === tab));
    for (const p of document.querySelectorAll('.pane')) p.hidden = p.id !== `tab-${tab.dataset.tab}`;
    if (tab.dataset.tab === 'about') renderAbout();
    if (tab.dataset.tab === 'settings') renderSettings();
  });
}

// ---------------------------------------------------------------- ayarlar

let prefs = { screen: 'full', hideOnPlay: true, afterGame: 'launcher', speedLimit: 0 };

function gameSettings() {
  try {
    return JSON.parse(localStorage.getItem('warsim.settings.v2') || 'null');
  } catch {
    return null;
  }
}

function renderSettings() {
  const gs = gameSettings();
  const q = gs && gs.graphics && ['low', 'medium', 'high'].includes(gs.graphics.quality) && gs.graphics.auto !== true ? gs.graphics.quality : null;
  const vals = { lang, screen: prefs.screen, hideOnPlay: prefs.hideOnPlay ? '1' : '0', afterGame: prefs.afterGame, quality: q, speedLimit: String(prefs.speedLimit || 0) };
  for (const seg of document.querySelectorAll('.seg')) {
    for (const b of seg.querySelectorAll('button')) b.setAttribute('aria-pressed', String(vals[seg.dataset.set] === b.dataset.v));
  }
  $('qhint').textContent = q
    ? L('Oyunun Ayarlar penceresinden de değişir.', 'You can also change it in the game settings.')
    : L('Seçmezsen ilk oyunda bilgisayarının hızına göre seçilir.', 'If you leave it, the first game picks it for your computer.');
  const ready = state && (state.phase === 'ready' || state.phase === 'error' || state.phase === 'offline');
  $('verify').disabled = !ready || (state && state.playing);
  $('fhint').textContent = state && state.version
    ? L(`Sürüm ${fmtDate((state.built || '').slice(0, 10))}`, `Version ${fmtDate((state.built || '').slice(0, 10))}`)
    : L('Henüz indirilmedi.', 'Not downloaded yet.');
}

function setQuality(q) {
  // Oyunun ayar kaydı: eksik alanları oyun varsayılanla doldurur; yalnız kalite ve "otomatik seçim bitti" yazılır
  const gs = gameSettings() || {};
  gs.graphics = gs.graphics || {};
  gs.graphics.quality = q;
  gs.graphics.auto = false;
  gs.graphics.saverPrev = null;
  try {
    localStorage.setItem('warsim.settings.v2', JSON.stringify(gs));
    localStorage.setItem('warsim.kaliteOneri', '1');
  } catch {
    /* depo kapalı */
  }
}

document.querySelector('.settings').addEventListener('click', (e) => {
  const b = e.target.closest('.seg button');
  if (!b) return;
  const set = b.closest('.seg').dataset.set;
  const v = b.dataset.v;
  if (set === 'lang') {
    setLang(v);
    return;
  }
  if (set === 'quality') setQuality(v);
  else if (set === 'screen') {
    prefs.screen = v;
    api.ayarla('screen', v);
  } else if (set === 'hideOnPlay') {
    prefs.hideOnPlay = v === '1';
    api.ayarla('hideOnPlay', prefs.hideOnPlay);
  } else if (set === 'afterGame') {
    prefs.afterGame = v;
    api.ayarla('afterGame', v);
  } else if (set === 'speedLimit') {
    prefs.speedLimit = Number(v);
    api.ayarla('speedLimit', prefs.speedLimit);
  }
  renderSettings();
});
$('verify').addEventListener('click', () => api.dogrula());
$('folder').addEventListener('click', () => api.klasor());

// ---------------------------------------------------------------- hakkında

async function renderAbout() {
  const sys = await api.sistem();
  const site = state ? state.site : 'https://warsimbox.com';
  const rows = [
    [L('Launcher', 'Launcher'), sys ? sys.launcher : '?'],
    [L('Oyun sürümü', 'Game version'), state && state.built ? fmtDate(state.built.slice(0, 10)) : L('İndirilmedi', 'Not downloaded')],
    [L('Diskte', 'On disk'), sys && sys.size ? mb(sys.size) : '0 MB'],
    [L('Ekran kartı', 'Graphics card'), (sys && sys.gpu) || L('Bilinmiyor', 'Unknown')],
    [L('Motor', 'Engine'), sys ? `Electron ${sys.electron}, Chromium ${sys.chrome}` : '?'],
  ];
  $('facts').innerHTML = rows.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('');
  const en = lang === 'en';
  const links = [
    [L('Ansiklopedi', 'Encyclopedia'), `${site}${en ? '/en/encyclopedia/' : '/ansiklopedi/'}`],
    [L('Gizlilik Politikası', 'Privacy Policy'), `${site}${en ? '/en/privacy/' : '/gizlilik/'}`],
    [L('KVKK Aydınlatma Metni', 'KVKK Notice'), `${site}${en ? '/en/kvkk/' : '/kvkk/'}`],
    ['warsimbox.com', site],
  ];
  $('links').innerHTML =
    links.map(([t, u]) => `<button data-url="${esc(u)}">${esc(t)}<small>↗</small></button>`).join('') +
    `<div class="soc">${SOCIAL.map((s) => `<button data-url="${esc(s.url)}" title="${esc(s.name)}" aria-label="${esc(s.name)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${s.path}"/></svg></button>`).join('')}</div>`;
}
$('links').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-url]');
  if (b) api.dis(b.dataset.url);
});

// ---------------------------------------------------------------- durum ve Oyna

let state = null;

function renderState() {
  const s = state;
  if (!s) return;
  const st = $('st');
  const sub = $('sub');
  const play = $('play');
  const retry = $('retry');
  const trail = $('trail');
  const plane = $('plane');
  const bar = $('contrail');
  const status = st.parentElement;
  status.className = 'status';
  bar.className = 'contrail';
  retry.hidden = true;
  play.disabled = true;
  play.classList.remove('soft');
  play.textContent = L('Oyna', 'Play');
  $('ed').hidden = s.edition !== 'erken';
  const ver = s.built ? fmtDate(s.built.slice(0, 10)) : '';
  const pct = (p) => (p && p.totalBytes ? p.bytes / p.totalBytes : p && p.total ? p.done / p.total : 0);
  const setPct = (f) => {
    const x = `${Math.max(2, Math.min(100, f * 100)).toFixed(1)}%`;
    trail.style.width = x;
    plane.style.left = x;
  };

  if (s.playing) {
    st.textContent = L('Oyun açık', 'The game is running');
    sub.textContent = '';
    bar.classList.add('idle');
    play.disabled = false;
    play.classList.add('soft');
    play.textContent = L('Oyuna dön', 'Back to game');
    return;
  }
  switch (s.phase) {
    case 'checking':
      st.textContent = L('Güncellemeler denetleniyor', 'Checking for updates');
      sub.textContent = '';
      bar.classList.add('taxi');
      break;
    case 'downloading':
    case 'paused': {
      const p = s.progress || {};
      const f = pct(p);
      const running = s.phase === 'downloading';
      const what = s.version ? L('Güncelleme', 'Update') : L('Oyun', 'Game');
      st.textContent = running
        ? `${s.version ? L('Güncelleme indiriliyor', 'Downloading the update') : L('Oyun indiriliyor', 'Downloading the game')} ${p.totalBytes ? percent(f) : ''}`
        : `${L(`${what} indirmesi durduruldu`, `${what} download paused`)} ${p.totalBytes ? percent(f) : ''}`;
      const parts = [];
      if (p.totalBytes) parts.push(`<span>${esc(`${mb(p.bytes)} / ${mb(p.totalBytes)}`)}</span>`);
      if (running && p.rate > 0) parts.push(`<span class="rate">${esc(perSec(p.rate))}</span>`);
      if (running && p.eta != null && p.rate > 0) parts.push(`<span>${esc(timeLeft(p.eta))}</span>`);
      sub.innerHTML = parts.join('');
      setPct(f);
      if (!running) status.classList.add('warn');
      // Büyük düğme: inerken durdurur (ikincil), durunca sürdürür (asıl eylem)
      play.disabled = false;
      if (running) play.classList.add('soft');
      play.textContent = running ? L('Durdur', 'Pause') : L('Devam et', 'Resume');
      break;
    }
    case 'verifying': {
      st.textContent = L('Dosyalar doğrulanıyor', 'Verifying files');
      const p = s.progress || {};
      sub.textContent = p.total ? `${p.done} / ${p.total}` : '';
      setPct(pct(p));
      break;
    }
    case 'ready':
      st.textContent = L('Oyun hazır', 'Ready to play');
      sub.textContent = ver ? L(`Sürüm ${ver}`, `Version ${ver}`) : '';
      bar.classList.add('idle');
      play.disabled = false;
      break;
    case 'online':
      st.textContent = L('Oyun hazır', 'Ready to play');
      sub.textContent = L('Oyun internetten açılır', 'The game loads from the internet');
      bar.classList.add('idle');
      play.disabled = false;
      break;
    case 'offline':
      status.classList.add('warn');
      st.textContent = L('Çevrimdışı', 'Offline');
      sub.textContent = L('İndirilmiş sürümle oynanır. Kayıt ve skor bağlantı gelince gider.', 'You play the downloaded version. Saves and scores sync when you are back online.');
      bar.classList.add('idle');
      play.disabled = false;
      retry.hidden = false;
      break;
    case 'noconnection':
      status.classList.add('bad');
      st.textContent = L('İnternet bağlantısı yok', 'No internet connection');
      sub.textContent = L('Oyunu ilk kez indirmek için bağlantı gerekir.', 'You need a connection to download the game the first time.');
      bar.classList.add('off');
      play.disabled = false;
      play.classList.add('soft');
      play.textContent = L('Yeniden dene', 'Try again');
      break;
    case 'error':
      status.classList.add('bad');
      st.textContent = L('Güncelleme tamamlanmadı', 'The update did not finish');
      if (s.version) {
        sub.textContent = s.retrying
          ? L('Bazı dosyalar inmedi, birazdan yeniden denenecek. Önceki sürümle oynayabilirsin.', 'Some files did not download; trying again shortly. You can play the previous version.')
          : L('Bazı dosyalar inmedi. Önceki sürümle oynayabilirsin.', 'Some files did not download. You can play the previous version.');
        play.disabled = false;
        retry.hidden = false;
      } else {
        sub.textContent = s.retrying
          ? L('Bazı dosyalar inmedi, birazdan yeniden denenecek.', 'Some files did not download; trying again shortly.')
          : L('Bazı dosyalar inmedi. Biraz sonra yeniden dene.', 'Some files did not download. Try again in a moment.');
        play.disabled = false;
        play.classList.add('soft');
        play.textContent = L('Yeniden dene', 'Try again');
      }
      bar.classList.add('off');
      break;
  }
}

function renderNotice() {
  const n = $('notice');
  const nl = state && state.newLauncher;
  n.hidden = !nl;
  if (!nl) return;
  n.innerHTML = `${esc(L(`Launcher'ın yeni sürümü çıktı (${nl.version}).`, `A new launcher version is out (${nl.version}).`))}${
    nl.url ? `<button data-url="${esc(nl.url)}">${esc(L('İndir', 'Download'))}</button>` : ` ${esc(L("warsimbox.com'dan indirebilirsin.", 'Get it from warsimbox.com.'))}`
  }`;
}
$('notice').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-url]');
  if (b) api.dis(b.dataset.url);
});

function renderAll() {
  renderWho();
  renderNews();
  renderState();
  renderNotice();
  if (!$('tab-settings').hidden) renderSettings();
  if (!$('tab-about').hidden) renderAbout();
}

$('play').addEventListener('click', () => {
  const s = state;
  if (!s) return;
  if (!s.playing && s.phase === 'downloading') api.durdur();
  else if (!s.playing && s.phase === 'paused') api.devam();
  else if (!s.playing && (s.phase === 'noconnection' || (s.phase === 'error' && !s.version))) api.yeniden();
  else api.oyna();
});
$('retry').addEventListener('click', () => api.yeniden());
document.addEventListener('keydown', (e) => {
  // Enter yalnız oyunu açar (inerken yanlışlıkla durdurmasın)
  const playable = state && !state.playing && ['ready', 'online', 'offline'].includes(state.phase);
  if (e.key === 'Enter' && document.activeElement === document.body && playable && !$('play').disabled) $('play').click();
});
for (const b of document.querySelectorAll('.win button')) b.addEventListener('click', () => api.pencere(b.dataset.w));
// Oyundan dönünce hesap ve ayar değişmiş olabilir
window.addEventListener('focus', () => {
  renderWho();
  if (!$('tab-settings').hidden) renderSettings();
});
// Oyun penceresi aynı depoya yazar (giriş, çıkış, dil, grafik): launcher gizliyken de hemen izler. Pencere odağı her zaman
// gelmiyor (Windows arka plandan odak almayı engelleyebilir).
window.addEventListener('storage', (e) => {
  if (e.key === null || e.key === 'warsim.auth.v1') renderWho();
  if (e.key === null || e.key === 'warsim.lang') {
    const l = e.newValue === 'en' || e.newValue === 'tr' ? e.newValue : null;
    if (l && l !== lang) {
      lang = l;
      applyLang();
      renderAll();
    }
  }
  if ((e.key === null || e.key === 'warsim.settings.v2') && !$('tab-settings').hidden) renderSettings();
});

// ---------------------------------------------------------------- açılış

applyLang();
renderWho();
loadNews();
api.onDurum((s) => {
  state = s;
  renderState();
  renderNotice();
  if (!$('tab-settings').hidden) renderSettings();
});
api.ayar().then((p) => {
  if (p) prefs = p;
});
api.durum().then((s) => {
  if (s) state = s;
  renderState();
  renderNotice();
});
