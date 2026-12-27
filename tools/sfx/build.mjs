// Oyun seslerini gerçek kayıtlardan üretir: public/sounds/<ad>.mp3 + manifest.json + CREDITS.txt ve src/audio/credits.ts.
// Önce: npm install && node fetch.mjs (ham kayıtlar raw/ altına; depoya girmez). Kaynaklar ve lisanslar: sources.json.
// Motor: en kararlı bölüm → dikişsiz döngü. Silah: gerçek tek atışlar gerçek ateş hızında üst üste → seri döngüsü.
// Diğerleri: kesim, yumuşatma, alçak frekans temizliği, düzey eşitleme.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { decode, decodeStereo, encode, encodeStereo, fft, rmsTrack, spectrum } from './audio.mjs';

const SR = 48000;
const OUT = '../../public/sounds';
mkdirSync(OUT, { recursive: true });
const meta = JSON.parse(readFileSync('sources.json', 'utf8'));
const cache = new Map();
const load = (id) => {
  if (!cache.has(id)) cache.set(id, decode(`raw/${id}.ogg`, SR));
  return cache.get(id);
};
const used = new Set();
const manifest = {};
const only = process.argv[2] ? new Set(process.argv[2].split(',')) : null;

// ---------------------------------------------------------------- yardımcılar
const cut = (x, t0, t1) => x.slice(Math.max(0, Math.round(t0 * SR)), Math.min(x.length, Math.round(t1 * SR)));
function fade(x, inS = 0.005, outS = 0.05) {
  const y = x.slice();
  const a = Math.round(inS * SR), b = Math.round(outS * SR);
  for (let i = 0; i < a && i < y.length; i++) y[i] *= i / a;
  for (let i = 0; i < b && i < y.length; i++) y[y.length - 1 - i] *= Math.pow(i / b, 1.5);
  return y;
}
/** İkinci dereceden süzgeç (RBJ): 'hp' | 'lp' | 'notch' (dar çentik: şebeke uğultusu, kamera tonu). */
function biquad(x, type, f, q = 0.707) {
  const w = (2 * Math.PI * f) / SR, al = Math.sin(w) / (2 * q), c = Math.cos(w);
  let b0, b1, b2;
  if (type === 'hp') { b0 = (1 + c) / 2; b1 = -(1 + c); b2 = (1 + c) / 2; }
  else if (type === 'notch') { b0 = 1; b1 = -2 * c; b2 = 1; }
  else { b0 = (1 - c) / 2; b1 = 1 - c; b2 = (1 - c) / 2; }
  const a0 = 1 + al, a1 = -2 * c, a2 = 1 - al;
  const y = new Float32Array(x.length);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < x.length; i++) {
    const v = (b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
    x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v;
  }
  return y;
}
const rmsDb = (x) => { let s = 0; for (const v of x) s += v * v; return 10 * Math.log10(s / x.length + 1e-12); };
const peakOf = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); return p; };
/** Yumuşak sınırlayıcı (kırpılmış kaynaklarda sertliği alır). */
function soft(x, ceil = 0.95) {
  const y = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) y[i] = ceil * Math.tanh(x[i] / ceil);
  return y;
}
function gain(x, g) { const y = new Float32Array(x.length); for (let i = 0; i < x.length; i++) y[i] = x[i] * g; return y; }
/** Ortalama düzeyi hedefe getir, tepe -1 dBFS'i aşarsa yumuşak sınırla. */
function levelRms(x, target) { return soft(gain(x, Math.pow(10, (target - rmsDb(x)) / 20)), 0.89); }
function levelPeak(x, target = -1) { return gain(x, Math.pow(10, target / 20) / (peakOf(x) || 1)); }
/** Dokuz oktav bandı (30 Hz-15 kHz): sıfır evreli FFT süzgeci, komşular log frekansta yumuşak geçişli; toplamları kaydın kendisi. */
function octaves(x) {
  const E = [30, 60, 120, 240, 480, 960, 1920, 3840, 7680, 15360];
  let n = 1;
  while (n < x.length + 4096) n *= 2;
  const R = new Float64Array(n), I = new Float64Array(n);
  R.set(x); fft(R, I);
  return E.slice(1).map((e, k) => {
    const c = Math.sqrt(E[k] * e), re = new Float64Array(n), im = new Float64Array(n);
    for (let b = 1; b < n / 2; b++) {
      const l = Math.log2((b * SR) / n / c);
      const w = (k === 0 && l < 0) || (k === E.length - 2 && l > 0) ? 1 : Math.abs(l) < 1 ? 0.5 + 0.5 * Math.cos(Math.PI * l) : 0;
      re[b] = R[b] * w; im[b] = -I[b] * w; re[n - b] = R[n - b] * w; im[n - b] = -I[n - b] * w;
    }
    fft(re, im); // eşleniğin dönüşümü: ters dönüşümün gerçek kısmı
    return Float32Array.from({ length: x.length }, (_, i) => re[i] / n);
  });
}
/** Kaydın 0,25 sn'lik (t) başındaki ortalama düzeyi hedefe getirir (vuruşlar karşılaştırılabilsin). */
const levelHead = (x, db, t = 0.25) => gain(x, Math.pow(10, (db - rmsDb(cut(x, 0, t))) / 20));
// Dik (24 dB/oktav) geçişler: l4 + h4 toplamı düz kalır; lp4/hp4 biraz daha keskin köşeli
const l4 = (x, f) => biquad(biquad(x, 'lp', f), 'lp', f), h4 = (x, f) => biquad(biquad(x, 'hp', f), 'hp', f);
const lp4 = (x, f) => biquad(biquad(x, 'lp', f, 0.54), 'lp', f, 1.3), hp4 = (x, f) => biquad(biquad(x, 'hp', f, 0.54), 'hp', f, 1.3);
/** Altı bant (Hz): karışımların dengesi bunlarla ölçülür ve ayarlanır. */
const BANDS = [80, 250, 800, 2500, 8000];
function splitBands(x) {
  const out = [];
  let r = x;
  for (const f of BANDS) { out.push(l4(r, f)); r = h4(r, f); }
  out.push(r);
  return out;
}
/** Döngünün bant dengesini hedefe getirir (dB, toplama göre). Döngü üç kez dizilip ortası alınır: dikişsiz kalır. */
function balanceLoop(x, target) {
  const n = x.length, t = new Float32Array(n * 3), g = target.map(() => 0);
  for (let k = 0; k < 3; k++) t.set(x, k * n);
  const bs = splitBands(t);
  let y = x;
  for (let r = 0; r < 5; r++) {
    y = new Float32Array(n);
    bs.forEach((b, k) => { const a = Math.pow(10, g[k] / 20); for (let j = 0; j < n; j++) y[j] += b[n + j] * a; });
    const T = rmsDb(y), yy = new Float32Array(n * 2);
    yy.set(y); yy.set(y, n);
    splitBands(yy).forEach((b, k) => { g[k] += target[k] - (rmsDb(b.subarray(n)) - T); });
    const m = g[1];
    for (let k = 0; k < g.length; k++) g[k] -= m;
  }
  return y;
}
/** Döngünün yavaş düzey dalgalanmasını düzler (hep aynı yerde öne çıkan kabarma tekrarı belli eder). */
function evenLoop(x, win = 0.4) {
  const n = x.length, W = Math.round(win * SR), c = new Float64Array(3 * n + 1), y = new Float32Array(n);
  for (let i = 0; i < 3 * n; i++) c[i + 1] = c[i] + x[i % n] ** 2;
  const T = Math.sqrt(c[n] / n);
  for (let i = 0; i < n; i++) y[i] = (x[i] * T) / Math.sqrt((c[n + i + W] - c[n + i - W]) / (2 * W) + 1e-9);
  return y;
}
/** Döngüleri üst üste koyar: her birinin ortalama düzeyi db. */
function layerLoops(len, parts) {
  const y = new Float32Array(Math.round(len * SR));
  for (const [x, db] of parts) { const g = Math.pow(10, (db - rmsDb(x)) / 20); for (let i = 0; i < y.length; i++) y[i] += x[i % x.length] * g; }
  return y;
}
/** Çatırtıyı öne çıkarır: kısa (1,5 ms) darbe düzeyi uzun (30 ms) düzeyi aştıkça büyür (kaydın kendi darbeleri belirginleşir). */
function crackleUp(x, k = 0.6) {
  const y = new Float32Array(x.length), a = Math.exp(-1 / (0.0015 * SR)), b = Math.exp(-1 / (0.03 * SR));
  let f = 1e-6, s = 1e-6;
  for (let i = 0; i < x.length; i++) {
    const e = x[i] * x[i];
    f = a * f + (1 - a) * e; s = b * s + (1 - b) * e;
    y[i] = x[i] * Math.min(4, Math.pow((f + 1e-9) / (s + 1e-9), k / 2));
  }
  return y;
}
/**
 * Uzaklaşan füze: x düzgün bir roket gürlemesi, r0 kameraya uzaklık (m), acc ivme (m/sn²), v0 raydan çıkış hızı. Düzey r0/r ile
 * düşer, perde uzaklaşma hızıyla (Doppler, dop payıyla) iner, tiz uzaklıkla yutulur (2,5 ve 7 kHz üstü ayrı ayrı: a2, a7 dB/m).
 */
function recede(x, len, { r0 = 26, acc = 260, v0 = 14, dop = 0.8, a2 = 0.035, a7 = 0.11 } = {}) {
  const n = Math.round(len * SR), y = new Float32Array(n), dist = new Float32Array(n);
  let p = 0;
  for (let i = 0; i < n; i++) {
    const t = i / SR, r = r0 + v0 * t + 0.5 * acc * t * t, k = Math.floor(p), f = p - k;
    dist[i] = r;
    y[i] = ((x[k] ?? 0) * (1 - f) + (x[k + 1] ?? 0) * f) * (r0 / r);
    p += 1 / (1 + (dop * (v0 + acc * t)) / 343);
  }
  const lo = lp4(y, 2500), hi = y.map((v, i) => v - lo[i]), hh = hp4(hi, 7000);
  return y.map((_, i) => lo[i] + (hi[i] - hh[i]) * Math.pow(10, (-a2 * (dist[i] - r0)) / 20) + hh[i] * Math.pow(10, (-a7 * (dist[i] - r0)) / 20));
}
/**
 * Kayan tepe: pts'teki ([sn, Hz], logaritmik ara) frekansın çevresini db kadar öne çıkarır. Uzaklaşan roketin tınısı yerden ve
 * gövdeden yansıyan sesle birlikte aşağı kayar; kayıtlardaki bu kayma (2 kHz'ten 0,8 kHz'e) böyle belirginleşir.
 */
function glide(x, pts, db = 9, q = 1.6) {
  const y = new Float32Array(x.length), A = Math.pow(10, db / 40);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0, b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0;
  for (let i = 0; i < x.length; i++) {
    if (i % 32 === 0) {
      const t = i / SR;
      let k = 0;
      while (k < pts.length - 2 && t > pts[k + 1][0]) k++;
      const [t0, f0] = pts[k], [t1, f1] = pts[k + 1];
      const w = (2 * Math.PI * f0 * Math.pow(f1 / f0, Math.max(0, Math.min(1, (t - t0) / (t1 - t0))))) / SR;
      const al = Math.sin(w) / (2 * q), c = Math.cos(w), a0 = 1 + al / A;
      b0 = (1 + al * A) / a0; b1 = (-2 * c) / a0; b2 = (1 - al * A) / a0; a1 = b1; a2 = (1 - al / A) / a0;
    }
    const v = b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
    x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v;
  }
  return y;
}
/** Sesin kendi kabarması: s saniyede dolar (k büyüdükçe geç açılır). */
const swell = (x, s, k = 1.3) => x.map((v, i) => (i < s * SR ? v * Math.pow(i / (s * SR), k) : v));
/** Perde kaydırma (yeniden örnekleme; süre de değişir). */
function resample(x, rate) {
  const n = Math.floor(x.length / rate);
  const y = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const p = i * rate, k = Math.floor(p), f = p - k;
    y[i] = (x[k] ?? 0) * (1 - f) + (x[k + 1] ?? 0) * f;
  }
  return y;
}
function mix(len, parts) {
  const y = new Float32Array(Math.round(len * SR));
  for (const [x, at, g = 1] of parts) {
    const o = Math.round(at * SR);
    for (let i = 0; i < x.length && o + i < y.length; i++) if (o + i >= 0) y[o + i] += x[i] * g;
  }
  return y;
}

/** Aralıktaki en kararlı len saniyelik pencere (düzey ve parlaklık değişimi en az, başı ve sonu benzer). */
function stableStart(x, t0, t1, len) {
  const hop = 0.05, n = Math.round(hop * SR);
  const feats = [];
  for (let t = t0; t + hop <= t1; t += hop) {
    const s = cut(x, t, t + hop);
    const sp = spectrum(s, 0, 2048);
    let num = 0, den = 0;
    for (let k = 2; k < sp.length; k++) { const e = Math.pow(10, sp[k] / 10); num += e * k; den += e; }
    feats.push({ t, db: rmsDb(s), c: num / den });
  }
  const w = Math.round(len / hop);
  let best = null;
  for (let i = 0; i + w < feats.length; i += 2) {
    const f = feats.slice(i, i + w);
    const mdb = f.reduce((a, b) => a + b.db, 0) / w, mc = f.reduce((a, b) => a + b.c, 0) / w;
    const sdb = Math.sqrt(f.reduce((a, b) => a + (b.db - mdb) ** 2, 0) / w);
    const sc = Math.sqrt(f.reduce((a, b) => a + ((b.c - mc) / mc) ** 2, 0) / w);
    const ends = Math.abs(f[0].db - f[w - 1].db) + Math.abs(f[1].db - f[w - 2].db);
    const score = sdb + 20 * sc + 0.5 * ends - 0.05 * mdb;
    if (!best || score < best.score) best = { t: f[0].t, score, sdb, sc };
  }
  void n;
  return best;
}
/** Dikişsiz döngü: sonun devamı başla eşit güçte karışır. */
function makeLoop(x, t, len, xf = 0.35) {
  const s = cut(x, t, t + len + xf);
  const L = Math.round(len * SR), X = Math.round(xf * SR);
  const y = new Float32Array(L);
  for (let i = 0; i < L; i++) {
    if (i < X) {
      const a = (i / X) * (Math.PI / 2);
      y[i] = s[i] * Math.sin(a) + s[i + L] * Math.cos(a);
    } else y[i] = s[i];
  }
  return y;
}
/** Ani yükselişler (atış başları), saniye. */
function onsets(x, t0, t1, thr = 12, minGap = 0.05) {
  const seg = cut(x, t0, t1);
  const r = rmsTrack(seg, SR, 0.002);
  const out = [];
  let last = -1e9;
  for (let i = 8; i < r.length; i++) {
    const prev = r.slice(i - 8, i - 2).reduce((a, b) => a + b, 0) / 6;
    if (r[i] - prev > thr && r[i] > -40 && (i - last) * 0.002 > minGap) { out.push(t0 + i * 0.002); last = i; }
  }
  return out;
}
/** Tek atış: başlangıçtan len saniye, sonu yumuşak. */
function shot(x, t, len) { return fade(cut(x, t - 0.003, t + len), 0.002, len * 0.45); }
/**
 * Seri döngüsü: guns silahın her biri rpm hızında, kendi evresiyle; döngü sonunda sarar (dikişsiz).
 * Atışlar örnek bankasından rastgele, hafif düzey ve perde farkıyla.
 */
function burstLoop(bank, guns, rpm, len, seed = 1) {
  let s = seed;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const L = Math.round(len * SR);
  const y = new Float32Array(L);
  const iv = 60 / rpm;
  for (let g = 0; g < guns; g++) {
    // Her silahın aralığı döngüye tam sığsın (ritim dikişte bozulmasın)
    const n = Math.max(1, Math.round(len / iv));
    const step = len / n;
    const phase = rnd() * step;
    for (let k = 0; k < n; k++) {
      const t = phase + k * step + (rnd() - 0.5) * step * 0.12;
      const b = resample(bank[Math.floor(rnd() * bank.length)], 0.97 + rnd() * 0.06);
      const gg = 0.8 + rnd() * 0.4;
      const o = Math.round(t * SR);
      for (let i = 0; i < b.length; i++) y[(o + i) % L] += b[i] * gg;
    }
  }
  return y;
}
/** En yüksek düzeyin zamanı (geçiş sesinde uçağın en yakın anı). */
function peakTime(x) {
  const r = rmsTrack(x, SR, 0.1);
  let k = 0;
  for (let i = 1; i < r.length; i++) if (r[i] > r[k]) k = i;
  return (k + 0.5) * 0.1;
}

function save(name, x, o = {}) {
  if (only && !only.has(name)) return;
  const kbps = o.kbps ?? 96;
  encode(`${OUT}/${name}.mp3`, x, SR, ['-codec:a', 'libmp3lame', '-b:a', `${kbps}k`]);
  manifest[name] = { len: +(x.length / SR).toFixed(4), loop: !!o.loop, ...(o.peak !== undefined ? { peak: +o.peak.toFixed(3) } : {}), ...(o.bank ? { bank: o.bank } : {}), src: o.src };
  for (const id of o.src) used.add(id);
  console.log(`${name.padEnd(14)} ${(x.length / SR).toFixed(2)}s rms ${rmsDb(x).toFixed(1)} peak ${(20 * Math.log10(peakOf(x))).toFixed(1)}${o.peak !== undefined ? ` tepe@${o.peak.toFixed(2)}` : ''} ${o.note ?? ''}`);
}

/**
 * Banka: tek sesler arka arkaya (aralarında 40 ms sessizlik), yerleri manifestte (`bank`: [baş, uzunluk] sn). Oyun her atışta
 * bankadan rastgele birini seçer (audio/guns.ts seri döngüsünü tarayıcıda gerçek atış hızında kurar). Her ses aynı tepeye
 * getirilir; doğal düzey farkı oyunda eklenir.
 */
function saveBank(name, shots, o = {}) {
  const gap = Math.round(0.04 * SR);
  const y = new Float32Array(shots.reduce((a, s) => a + s.length + gap, 0));
  const bank = [];
  let at = 0;
  for (const s of shots) {
    y.set(gain(s, Math.pow(10, (o.peak ?? -3) / 20) / (peakOf(s) || 1)), at);
    bank.push([+(at / SR).toFixed(4), +(s.length / SR).toFixed(4)]);
    at += s.length + gap;
  }
  save(name, y, { ...o, bank, peak: undefined, note: `${shots.length} ses` });
}

/** Ortam döngüsü (iki kanal): kaydın iki kanalı aynı yerden dikişsiz döngüye; yer iki kanalın ortalamasıyla seçilir. */
const stCache = new Map();
const loadSt = (id) => {
  if (!stCache.has(id)) stCache.set(id, decodeStereo(`raw/${id}.ogg`, SR));
  return stCache.get(id);
};
function saveStereo(name, l, r, o = {}) {
  if (only && !only.has(name)) return;
  encodeStereo(`${OUT}/${name}.mp3`, l, r, SR, ['-codec:a', 'libmp3lame', '-b:a', `${o.kbps ?? 112}k`]);
  manifest[name] = { len: +(l.length / SR).toFixed(4), loop: !!o.loop, src: o.src };
  for (const id of o.src) used.add(id);
  const m = l.map((v, i) => 0.5 * (v + r[i]));
  console.log(`${name.padEnd(14)} ${(l.length / SR).toFixed(2)}s rms ${rmsDb(m).toFixed(1)} peak ${(20 * Math.log10(Math.max(peakOf(l), peakOf(r)))).toFixed(1)} (stereo) ${o.note ?? ''}`);
}
/**
 * Döngüde tek tük gür olayı (mikrofona yakın kuş) yumuşatır: ortancanın db üstündeki zarf 1:3 sıkıştırılır (iki kanal birlikte;
 * 10 ms atak, 300 ms bırakış). Her döngüde aynı yerde öne çıkan olay tekrarı belli ediyordu.
 */
function tame(l, r, db) {
  const W = Math.round(0.02 * SR), n = Math.ceil(l.length / W), env = new Float32Array(n);
  for (let k = 0; k < n; k++) {
    let s = 0;
    const e = Math.min(l.length, (k + 1) * W);
    for (let i = k * W; i < e; i++) s += 0.5 * (l[i] * l[i] + r[i] * r[i]);
    env[k] = 10 * Math.log10(s / Math.max(1, e - k * W) + 1e-20);
  }
  const thr = [...env].sort((a, b) => a - b)[Math.floor(n / 2)] + db;
  const yl = new Float32Array(l.length), yr = new Float32Array(r.length);
  const at = Math.exp(-1 / (0.01 * SR)), rel = Math.exp(-1 / (0.3 * SR));
  let g = 0;
  for (let i = 0; i < l.length; i++) {
    const over = Math.max(0, env[Math.floor(i / W)] - thr);
    const want = over * (1 - 1 / 3);
    g = want > g ? want + (g - want) * at : want + (g - want) * rel;
    const k = Math.pow(10, -g / 20);
    yl[i] = l[i] * k; yr[i] = r[i] * k;
  }
  return [yl, yr];
}
function bedLoop(name, id, t0, t1, len, o = {}) {
  const xf = o.xf ?? 1.5;
  const [l0, r0] = loadSt(id);
  let l = biquad(cut(l0, t0, t1), 'hp', o.hp ?? 40), r = biquad(cut(r0, t0, t1), 'hp', o.hp ?? 40);
  if (o.lp) { l = biquad(l, 'lp', o.lp); r = biquad(r, 'lp', o.lp); }
  if (o.tame) [l, r] = tame(l, r, o.tame);
  const m = l.map((v, i) => 0.5 * (v + r[i]));
  const b = stableStart(m, 0, t1 - t0, len + xf);
  const yl = makeLoop(l, b.t, len, xf), yr = makeLoop(r, b.t, len, xf);
  const g = Math.pow(10, ((o.rms ?? -24) - rmsDb(makeLoop(m, b.t, len, xf))) / 20);
  saveStereo(name, soft(gain(yl, g), 0.89), soft(gain(yr, g), 0.89), { loop: true, src: [id], kbps: o.kbps, note: `başlangıç ${(t0 + b.t).toFixed(2)} sn` });
}

// ---------------------------------------------------------------- motorlar (döngü)
/** Kaydın [t0, t1] aralığındaki en kararlı yerden len saniyelik dikişsiz döngü (düzeyi ayarlanmamış). */
function loopOf(id, t0, t1, len, o = {}) {
  let x = load(id);
  x = biquad(cut(x, t0 - 1, t1 + 1), 'hp', o.hp ?? 35);
  for (const f of [o.notch ?? []].flat()) x = biquad(x, 'notch', f, 12);
  const b = stableStart(x, 1, t1 - t0 + 1, len + 0.35);
  let y = makeLoop(x, b.t, len);
  if (o.lp) y = biquad(y, 'lp', o.lp);
  return { y, note: `${id} @${(t0 - 1 + b.t).toFixed(2)} sn, sapma ${b.sdb.toFixed(2)} dB` };
}
function engineLoop(name, id, t0, t1, len, o = {}) {
  const l = loopOf(id, t0, t1, len, o);
  save(name, levelRms(l.y, o.rms ?? -16), { loop: true, src: [id], note: l.note });
}
/**
 * Birkaç kaydın döngüsü üst üste (aynı uzunlukta; ikisi de dikişsiz olduğu için toplam da dikişsiz). Parça: [kayıt, t0, t1, dB,
 * seçenekler]; dB parçanın kendi ortalama düzeyine göre (0 = eşit). Ör. jetin gürlemesi + kompresör tonları.
 */
function engineMix(name, parts, len, o = {}) {
  const ls = parts.map(([id, t0, t1, db = 0, po = {}]) => ({ ...loopOf(id, t0, t1, len, po), db }));
  const y = new Float32Array(Math.round(len * SR));
  for (const l of ls) {
    const g = Math.pow(10, (l.db - rmsDb(l.y)) / 20);
    for (let i = 0; i < y.length; i++) y[i] += (l.y[i] ?? 0) * g;
  }
  save(name, levelRms(y, o.rms ?? -16), { loop: true, src: parts.map((p) => p[0]), note: ls.map((l) => l.note).join(' + ') });
}
engineLoop('eng_inline', 142898, 36, 70, 4.0);
engineLoop('eng_radial', 143556, 1.5, 16.5, 4.0);
engineLoop('eng_bomber', 437863, 4, 31, 5.0, { lp: 7000 });
engineLoop('eng_jet', 704945, 28, 100, 4.0);
// Motor aileleri (2026-12-19): rölanti ya da düşük güç (_lo) ve tam güç (_hi); oyun gaza göre birinden ötekine geçer
// (audio/engines.ts). Düşük güç 2 dB kısık. Dönemin her motorunun özgür kaydı yok: Jumo 004 / BMW 003 yerine başka bir erken jet.
engineLoop('eng_merlin_lo', 142897, 8.1, 12.1, 2.8, { rms: -18 }); // Spitfire Mk Vc ve Mk IXe taksi (Merlin)
engineLoop('eng_merlin_hi', 143561, 13.4, 16.4, 2.4); // P-51B kalkış gücü (Packard Merlin)
engineLoop('eng_db_lo', 142898, 12.0, 18.5, 4.0, { rms: -18 }); // Bf 109E-3 (DB 601) düşük güç
engineLoop('eng_db_hi', 142898, 49.5, 54.5, 4.0); // aynı motor, en yüksek devir
engineLoop('eng_rbig_lo', 143563, 15.0, 19.4, 3.4, { rms: -18 }); // Fw 190 A-5 (BMW 801) taksi rölantisi
engineLoop('eng_rbig_hi', 143559, 26.1, 29.1, 2.4); // B-25J kalkış koşusu (R-2600)
engineLoop('eng_rsmall_lo', 437802, 40.5, 46.5, 4.0, { rms: -18, notch: 60.3 }); // DC-3 (R-1830) rölanti; şebeke uğultusu süzülür
// Küçük yıldızın tam gücü: dört motorlu bir uçağın (büyük ihtimalle B-17, R-1820) yerde tam güç denemesi. Ju 52'nin tırmanışı
// uzaklaşırken kaydedildiği için rölantiden boğuktu: gaz açılınca ses kısılmış gibi duyuluyordu.
engineLoop('eng_rsmall_hi', 437847, 8.0, 12.0, 3.4, { notch: 60 });
// B-17 dört motor, dışarıdan, seyir (çok koyu: 220 Hz) + yerde tam güç denemesinin parlaklığı, 6 dB altta
engineMix('eng_bomber4', [[437850, 129.0, 135.0, 0], [437847, 15.5, 19.5, -6, { notch: 60 }]], 3.4);
engineLoop('eng_jcf_lo', 437896, 16.0, 19.5, 2.8, { rms: -18 }); // F-80 (J33) taksi
engineLoop('eng_jcf_hi', 437913, 6.6, 11.6, 4.0); // tek tonlu jet kalkışı (merkezkaç kompresör)
engineLoop('eng_jax0_lo', 437891, 23.0, 28.0, 4.0, { rms: -18 }); // erken jet rölantisi (çok tonlu)
engineLoop('eng_jax0_hi', 437911, 73.0, 78.0, 4.0); // jet tam güç uğultusu
engineLoop('eng_jax_lo', 437909, 90.0, 95.0, 4.0, { rms: -18 }); // eksenel jet rölantisi
// Eksenel jetin tam gücü: sürekli jet gürlemesi (tek başına çok koyu: 380 Hz) + aynı tür motorun yüksek devirdeki kompresör tonları
engineMix('eng_jax_hi', [[437886, 16.0, 21.0, 0], [437909, 112.0, 116.5, -2]], 4.0);
engineLoop('airflow', 438883, 41.5, 46.5, 4.0, { hp: 150, rms: -20 }); // hava akımı (izlenen uçakta, hızla artar)

// ---------------------------------------------------------------- geçişler (yakından geçen uçak)
function flyby(name, id, t0, t1, o = {}) {
  // Uzun kayıtlar en yakın anın çevresinde kısaltılır (en çok ±span/2)
  const span = o.span ?? 10;
  if (t1 - t0 > span) {
    const p = t0 + peakTime(cut(load(id), t0, t1));
    t0 = Math.max(t0, p - span * 0.45);
    t1 = Math.min(t1, t0 + span);
  }
  let x = biquad(cut(load(id), t0, t1), 'hp', o.hp ?? 40);
  x = fade(x, 0.4, 1.2);
  x = levelPeak(soft(gain(x, 1 / (peakOf(x) || 1)), 0.95), -1.5);
  save(name, x, { peak: peakTime(x), src: [id], kbps: 80 });
}
flyby('fly_inline1', 142901, 13, 28);
flyby('fly_inline2', 143558, 0, 11.6);
flyby('fly_radial1', 143560, 0, 11.6);
flyby('fly_radial2', 143562, 0, 8.3);
flyby('fly_bomber1', 325563, 10, 45);
flyby('fly_bomber2', 162240, 0, 22.7);
flyby('fly_jet1', 536809, 0, 7.2);
flyby('fly_jet2', 40625, 0, 30.8);
flyby('fly_inline3', 170477, 1, 16);
flyby('fly_inline4', 143561, 12.8, 21.5); // P-51 kalkışta geçiş
flyby('fly_radial3', 191009, 24, 45); // T-6 Texan
flyby('fly_bomber3', 142887, 14, 34); // B-25 kalkıştan sonra tepeden
flyby('fly_jet3', 437899, 12.8, 30.4); // jet, yüksekten
{
  // Roket ateşlemesi (2026-12-19): gerçek bir havai fişek roketinin kalkışı (ateşleme, Doppler'le düşen hışırtı), altında ağır
  // roket motorunun uğultusu
  const ig = biquad(cut(load(840511), 0.0, 2.05), 'hp', 120);
  const roar = fade(biquad(biquad(cut(load(854469), 0.3, 2.2), 'lp', 1400), 'hp', 50), 0.15, 0.9);
  save('rocket', levelPeak(fade(mix(2.05, [[levelPeak(ig, 0), 0, 1], [levelPeak(roar, 0), 0.12, 0.35]]), 0.003, 0.6), -2), { src: [840511, 854469], kbps: 80 });
}

// ---------------------------------------------------------------- ikinci nesil jetler (2026-12-25): art yakıcı, ses patlaması, füze
/** Kaydın birkaç bölümü uç uca (eşit düzeyde, xf sn'lik geçişle): tek başına döngüye yetmeyen kısa bölümler birleşir. */
function joined(id, parts, o = {}) {
  const xf = o.xf ?? 0.25;
  const segs = parts.map(([a, b]) => levelRms(biquad(cut(load(id), a, b), 'hp', o.hp ?? 40), -18));
  const X = Math.round(xf * SR);
  const y = new Float32Array(segs.reduce((n, s) => n + s.length, 0) - X * (segs.length - 1));
  let at = 0;
  segs.forEach((s, k) => {
    for (let i = 0; i < s.length; i++) {
      const a = k > 0 && i < X ? Math.sin((i / X) * (Math.PI / 2)) : 1;
      const b = k < segs.length - 1 && i >= s.length - X ? Math.cos(((i - (s.length - X)) / X) * (Math.PI / 2)) : 1;
      y[at + i] += s[i] * a * b;
    }
    at += s.length - X;
  });
  return y;
}
/** Yavaş düzey değişimini (geçişte yaklaşıp uzaklaşma) düzler, çıtırtının kısa darbelerine dokunmaz: 0,4 sn'lik zarfa böler. */
function flatten(x, win = 0.4) {
  const W = Math.round(win * SR), y = new Float32Array(x.length), cum = new Float64Array(x.length + 1);
  for (let i = 0; i < x.length; i++) cum[i + 1] = cum[i] + x[i] * x[i];
  for (let i = 0; i < x.length; i++) {
    const a = Math.max(0, i - W), b = Math.min(x.length, i + W);
    y[i] = (x[i] * 0.1) / Math.sqrt((cum[b] - cum[a]) / (b - a) + 1e-9);
  }
  return y;
}
/** Zamana göre düzey (dB): [[sn, dB], …] noktaları arasında doğrusal. */
function shape(x, pts) {
  const y = new Float32Array(x.length);
  let k = 0;
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    while (k < pts.length - 2 && t > pts[k + 1][0]) k++;
    const [t0, a] = pts[k], [t1, b] = pts[k + 1];
    y[i] = x[i] * Math.pow(10, (a + (b - a) * Math.min(1, Math.max(0, (t - t0) / (t1 - t0)))) / 20);
  }
  return y;
}
/** Kaydın bantları ayrı ayrı söner: cuts sınırlarında (Hz) ayrılır, her bandın kendi düzey eğrisi vardır. */
function bandShape(x, cuts, curves) {
  const y = new Float32Array(x.length);
  curves.forEach((pts, k) => {
    let b = x;
    if (k > 0) b = biquad(biquad(b, 'hp', cuts[k - 1]), 'hp', cuts[k - 1]);
    if (k < cuts.length) b = biquad(biquad(b, 'lp', cuts[k]), 'lp', cuts[k]);
    b = shape(b, pts);
    for (let i = 0; i < y.length; i++) y[i] += b[i];
  });
  return y;
}
{
  // İkinci kuşak jetler (J57, J65…; 2026-12-26, ikinci tur). Eski döngü (eng_jax_hi) pesten yoksundu (20-80 Hz toplamın 18 dB
  // altında) ve tizi fazlaydı: arkadan izlenen jet gürlemiyor, tıslıyordu; art yakıcı da yalnız 4 dB yükseltiyordu. Denge, kullanıcının
  // örnek videosundaki jetten ölçüldü: pes ağırlıklı, tize doğru düzgün azalan. Pes gerçek F-4 kalkışından ve gösteri geçişinden,
  // üstü sürekli jet gürlemesinden, en üstte kompresör tonları.
  const len = 5.6;
  const f4 = makeLoop(biquad(load(104883), 'hp', 24), 24.2, len, 0.5);
  const show = evenLoop(makeLoop(biquad(load(40625), 'hp', 24), 8.4, 4.2, 0.5));
  const con = makeLoop(biquad(load(437886), 'hp', 26), 15.6, len, 0.5);
  const tone = makeLoop(h4(load(437909), 1400), 112, 4.4, 0.5);
  const deep = evenLoop(layerLoops(len, [[l4(f4, 230), 0], [l4(show, 230), -3]]));
  const top = h4(con, 230);
  save('eng_jab_hi', levelRms(balanceLoop(evenLoop(layerLoops(len, [[deep, 0], [top, -4], [tone, -18]])), [-5, -3.5, -8, -12, -17, -36]), -16),
    { loop: true, src: [40625, 104883, 437886, 437909], note: 'tam güç' });
  save('eng_jab_lo', levelRms(balanceLoop(evenLoop(layerLoops(len, [[deep, -3], [top, -4], [tone, -8]])), [-8, -4, -6, -9, -12, -30]), -18),
    { loop: true, src: [40625, 104883, 437886, 437909], note: 'düşük güç' });
  // Art yakıcı: gerçek F-4'ün (J79) kalkış koşusu ve gösteri geçişi, üstünde gerçek CF-18 geçişinin çıtırtısı (ses üstü egzozun
  // yırtılır gibi sesi; tek kayıttan, ilişkisiz birkaç gürültü üst üste binince darbeler eriyor).
  const cr1 = makeLoop(h4(load(349713), 420), 12.4, 2.9, 0.3), cr2 = makeLoop(h4(load(349713), 420), 6.4, 2.9, 0.3);
  save('eng_ab', levelRms(balanceLoop(evenLoop(layerLoops(len, [[f4, 0], [show, -4], [cr1, -6], [cr2, -9]])), [-4, -3.5, -7.5, -12, -18, -40]), -16),
    { loop: true, src: [40625, 104883, 349713], note: 'art yakıcı' });
}
flyby('fly_ab1', 437867, 18.6, 31.2, { span: 10 }); // F-100: geçerken art yakıcıyı açar
flyby('fly_ab2', 276296, 10, 24, { span: 9 }); // F-16 art yakıcılı kalkış
flyby('fly_ab3', 349713, 9, 22, { span: 9 }); // CF-18, art yakıcıyla dik tırmanış
/**
 * Ses patlaması: burun ve kuyruk şokunun iki darbesi ve yuvarlanan kuyruğu; kaydın sürekli uğultusu patlamanın sönüşüyle kısılır.
 * lift: uzaktan kaydedilen patlama neredeyse yalnız 20-60 Hz, telefon hoparlöründe duyulmuyordu; kaydın kendi 500 Hz üstü
 * yükseltilir. Eskiden darbelere başka bir kaydın kısa çatlağı bindiriliyordu: tek örneklik sıçraması kapı çarpması gibi
 * duyuluyordu (2026-12-26).
 */
function boom(name, id, t0, hit, t1, o = {}) {
  let x = biquad(cut(load(id), t0, t1), 'hp', o.hp ?? 40);
  if (o.lp) x = biquad(x, 'lp', o.lp);
  const k = o.tail ?? 1.5, at = Math.round((hit - t0 + (o.hold ?? 0.5)) * SR), a = Math.round((hit - t0) * SR);
  for (let i = 0; i < x.length; i++) {
    if (i < a) x[i] *= Math.pow(i / a, 3);
    else if (i > at) x[i] *= Math.exp(-(i - at) / SR / k);
  }
  x = fade(x, 0.004, o.out ?? 0.8);
  if (o.lift) {
    const h = biquad(x, 'hp', 500);
    x = x.map((v, i) => v + h[i] * o.lift);
  }
  save(name, levelPeak(soft(gain(x, (o.drive ?? 1.8) / (peakOf(x) || 1)), 0.95), -1), { src: [id], kbps: 80 });
}
boom('boom1', 134829, 43.38, 43.44, 47.3, { lift: 2, hold: 0.35, tail: 0.8, lp: 4500, drive: 3.6 }); // iki darbe 0,1 sn arayla: avcı boyunda uçak (sivri tepesi yumuşar)
boom('boom2', 134829, 19.02, 19.09, 23.0, { lift: 2.5 });
boom('boom3', 134829, 3.55, 3.64, 7.6, { lift: 2.5 });
// Yakından, ses üstünde geçen jet: çatlak ve peşinden motorun gürlemesi (patlamaya dek hiçbir şey duyulmaz)
boom('boom_near', 182050, 0.72, 0.77, 7.6, { hold: 1.4, tail: 1.9, hp: 30, drive: 1.15, out: 0.4 });
/**
 * Füze ateşlemesinin düzey eğrisi: örnek videodaki dört atıştan ölçüldü (motorun üstünde kalan kısım): satır başına [sn, dokuz
 * oktav bandının dB'si; 30-60 Hz'ten 7,7-15 kHz'e]. Örneğin sesinden örnek alınmaz, yalnız biçimi: 50 ms'de dolan tok gövde,
 * 0,2-0,3 sn'de yarıya inip iki saniye süren gürleme, orta tizde çatırtı.
 */
const LAUNCH = [
  [0, -75, -75, -75, -75, -75, -75, -75, -75, -75], [0.012, -50, -44, -40, -39, -39, -41, -33, -39, -44], [0.04, -42, -36, -29, -37, -38, -41, -37, -42, -49],
  [0.07, -32, -30, -32, -36, -40, -44, -42, -44, -49], [0.1, -36, -31, -33, -38, -44, -43, -41, -44, -48], [0.15, -43, -32, -34, -40, -45, -44, -42, -43, -47],
  [0.2, -45, -35, -37, -43, -46, -45, -43, -44, -48], [0.3, -48, -39, -43, -47, -49, -48, -49, -47, -51], [0.4, -50, -44, -47, -50, -49, -52, -54, -50, -55],
  [0.5, -52, -47, -50, -53, -52, -55, -56, -54, -59], [0.6, -54, -47, -48, -54, -53, -57, -58, -57, -62], [0.8, -54, -45, -48, -54, -54, -58, -60, -59, -65],
  [1, -55, -45, -48, -55, -56, -61, -63, -61, -69], [1.25, -57, -47, -51, -58, -59, -64, -67, -69, -76], [1.5, -62, -49, -54, -62, -64, -69, -72, -75, -82],
  [2.2, -72, -62, -66, -72, -76, -82, -88, -90, -95],
];
{
  // Füze ateşlemesi (2026-12-27, dördüncü tur; kullanıcı: "tff-fouu" sürümü "berbat", "War Thunder seslerine yakın olmalı ya da eski
  // seslerine"). İkisi birden, yalnız gerçek kayıtlardan, üç çeşit:
  // - Altta beğenilen ikinci tur: tanksavar füzesinin kısa, tok vuruşu, pes gövdesi ve 0,1 sn'de kabarıp uzaklaşan gürleme (recede).
  // - Üstünde aynı tür kayıtların bantları, örnekten ölçülen eğriye (LAUNCH) getirilmiş: pes ve orta roketle atılan mayın temizleme
  //   hattından ve bir roketin fırlatılışından, tiz Tomahawk, Hellfire ve hobi roketinin çatırtısından.
  // Paylar oyunun karışımında, art yakıcı yanarken binden çok denemeyle seçildi: örnek atışlara ses benzerliği 0,56 (üçüncü tur) ve
  // 0,74'ten (ikinci tur) 0,77'ye çıktı; örneğin kendi dört atışı birbirine 0,75-0,82 benziyor. Üçüncü turun hatası: pesi ve gövdesi
  // yoktu, 0,8-8 kHz motorun 20 dB üstünde sert bir hışırtıydı. Vuruş çok öne alınırsa ses top atışına döner.
  const hit = biquad(cut(load(184274), 19.988, 21.4), 'hp', 34);
  const roar = flatten(biquad(cut(load(182794), 19.82, 23.8), 'hp', 38), 0.25);
  const hell = crackleUp(flatten(biquad(cut(load(162368), 0.05, 1.95), 'hp', 45), 0.25));
  const toma = crackleUp(flatten(biquad(cut(load(162379), 0.55, 4.4), 'hp', 45), 0.25), 0.7);
  const body = fade(cut(lp4(resample(hit, 0.7), 230), 0, 0.9), 0.002, 0.5);
  /** İkinci turun atışı; layers: [kayıt, düzey dB, kabarma sn, en alt Hz] */
  const base = (len, ph, hitDb, layers) => {
    const parts = [[levelHead(hit, hitDb), 0], [levelHead(body, -10), 0.002]];
    for (const [x, db, sw, hp] of layers) {
      const r = fade(swell(recede(x, Math.min(len - 0.1, x.length / SR - 0.05), ph), sw), 0, 0.3);
      parts.push([levelHead(hp ? hp4(r, hp) : r, db), hp ? 0.01 : 0.008]);
    }
    const x = mix(len, parts);
    return levelPeak(soft(gain(fade(x, 0.0008, 0.7), 2.4 / (peakOf(x) || 1)), 0.95), -0.5);
  };
  // Eğriye getirilen kayıtlar bant bant düzlenir (kaydın kendi inişi çıkışı eğriyi bozmasın)
  const flatBands = (x) => octaves(x).map((b, k) => flatten(b, k < 2 ? 0.35 : k < 5 ? 0.22 : 0.16));
  const hatF = flatBands(biquad(cut(load(854511), 0.05, 3.2), 'hp', 28)), roarF = flatBands(biquad(cut(load(182794), 19.9, 23.8), 'hp', 28));
  const tomaF = flatBands(crackleUp(biquad(cut(load(162379), 0.55, 4.4), 'hp', 28), 0.7)), hellF = flatBands(crackleUp(biquad(cut(load(162368), 0.2, 3), 'hp', 28), 0.6));
  const hobiF = flatBands(biquad(cut(load(730041), 0.35, 2.4), 'hp', 60));
  /**
   * eq: bant payları (dB); top: tizin kaynakları [Tomahawk, Hellfire, hobi roketi, hat]; late: 0,2-0,4 sn'den sonra [pes, tiz] payı;
   * hitDb, hitHp: vuruş; bodyDb: gövde; drive: yumuşak sınırlayıcıya giriş.
   */
  const launch = (name, len, old, { eq, top, rise, late, hitDb, hitHp, bodyDb, drive }) => {
    const n = Math.round(len * SR), y = new Float32Array(n);
    eq.forEach((e, k) => {
      const srcs = k < 5 ? [[roarF[k], 1], [hatF[k], 0.8]] : [[tomaF[k], top[0]], [hellF[k], top[1]], [hobiF[k], top[2]], [hatF[k], top[3]]];
      const norm = 1 / Math.sqrt(srcs.reduce((a, [, g]) => a + g * g * 0.01, 0));
      let r = 0, g = 0;
      for (let i = 0; i < n; i++) {
        if (i % 64 === 0) {
          const t = i / SR, tt = Math.max(t, 0.04);
          while (r < LAUNCH.length - 2 && tt > LAUNCH[r + 1][0]) r++;
          const [a, b] = [LAUNCH[r], LAUNCH[r + 1]], db = a[k + 1] + (b[k + 1] - a[k + 1]) * Math.min(1, (tt - a[0]) / (b[0] - a[0]));
          const lift = Math.max(0, Math.min(1, (t - 0.18) / 0.25)) * late[k < 5 ? 0 : 1];
          g = norm * Math.pow(10, (db + e + 17 + lift) / 20) * Math.min(1, Math.pow(t / rise[k < 5 ? 0 : 1], 1.4)) * Math.pow(Math.max(0, Math.min(1, (len - t) / 0.5)), 1.3);
        }
        let v = 0;
        for (const [b, w] of srcs) v += b[i % b.length] * w;
        y[i] += v * g;
      }
    });
    const x = fade(mix(len, [[y, 0], [old, 0, 0.9], [levelHead(biquad(hit, 'hp', hitHp), hitDb), 0], [levelHead(body, bodyDb), 0.002]]), 0.0008, 0.3);
    save(name, levelPeak(soft(gain(x, drive / (peakOf(x) || 1)), 0.95), -1), { src: [162368, 162379, 182794, 184274, 730041, 854511], kbps: 160 }); // 112'de roketin çatırtısı eziliyor
  };
  launch('missile1', 2.5, base(2.8, { r0: 20, acc: 273, dop: 1.35 }, -10.4, [[roar, -12.5, 0.1], [toma, -16.2, 0.16, 1800]]), { // dengeli
    eq: [-9.7, 3, 0, 3.5, 3.3, 3.4, -0.2, 0.6, 1.3], top: [0.35, 0.09, 0.47, 0.21], rise: [0.053, 0.0206], late: [1.4, 3], hitDb: -26, hitHp: 40, bodyDb: -28, drive: 2.46,
  });
  launch('missile2', 2.3, base(2.8, { r0: 21, acc: 520, dop: 1 }, -10.5, [[roar, -9.9, 0.08], [toma, -14.2, 0.1, 1800]]), { // kısa ve sert
    eq: [-6.6, 2.3, 0.4, 3.8, 1.9, 4.9, -0.9, 2.4, 1], top: [0.3, 0.11, 0.47, 0.15], rise: [0.056, 0.0145], late: [1.6, 4.2], hitDb: -18.7, hitHp: 41, bodyDb: -23.5, drive: 2.6,
  });
  launch('missile3', 3, base(3.4, { r0: 30, acc: 220, dop: 1.2 }, -12, [[roar, -10.5, 0.1], [hell, -17, 0.12, 900], [toma, -14.5, 0.12, 1800]]), { // uzun, yırtılan
    eq: [-6.6, 2.3, 0.4, 3.8, 1.9, 4.9, -0.9, 2.4, 1], top: [0.3, 0.11, 0.47, 0.15], rise: [0.056, 0.0145], late: [2.2, 4.6], hitDb: -18.7, hitHp: 41, bodyDb: -23.5, drive: 2.6,
  });
}
{
  // Flare ve chaff (2026-12-26). Flare 2026-12-27'de üçüncü kez: kullanıcı iki uçaktan flare atışı kaydetti ("ona benzetmeye
  // çalışalım"). Örneğin sesinden örnek alınmaz; 13 atıştan yalnız düzey eğrisi ölçüldü (FLARE: satır oktav bandı, 30-60 Hz'ten
  // 7,7-15 kHz'e; sütun FT anı, dB; iki uçak ayrı) ve gerçek kayıtlar o eğriye getirildi. Eskisinin hatası: vuruşla "fuuş" tek parça,
  // 1-4 kHz'te sürekli bir üflemeydi. Örnekte önce 30 ms'lik tok bir vuruş, kısa boşluk, sonra art arda iki küçük parlama ve bir
  // saniyede sönen hafif, geniş bir "fşş" var; gövdesi pes.
  const FT = [0, 0.01, 0.02, 0.03, 0.045, 0.06, 0.08, 0.1, 0.125, 0.15, 0.18, 0.21, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.8, 1, 1.2, 1.4, 1.65];
  const FLARE = [[ // F-16
    [-46, -38, -52, -55, -50, -53, -61, -49, -52, -51, -54, -61, -49, -46, -48, -51, -48, -49, -52, -54, -56, -58, -62],
    [-35, -40, -50, -53, -47, -49, -42, -44, -41, -42, -49, -53, -49, -51, -48, -48, -49, -49, -51, -53, -57, -59, -62],
    [-35, -43, -48, -51, -54, -43, -39, -46, -50, -49, -53, -52, -49, -51, -53, -55, -56, -59, -61, -63, -65, -67, -69],
    [-43, -49, -52, -57, -54, -52, -48, -55, -49, -52, -55, -57, -56, -54, -53, -61, -61, -61, -67, -69, -71, -73, -76],
    [-51, -57, -62, -65, -61, -57, -54, -57, -54, -56, -62, -63, -60, -59, -62, -64, -71, -75, -79, -83, -85, -87, -89],
    [-56, -64, -67, -67, -63, -63, -65, -60, -59, -60, -65, -66, -65, -65, -67, -69, -72, -71, -73, -76, -80, -84, -86],
    [-54, -65, -64, -63, -61, -64, -66, -60, -54, -57, -62, -59, -59, -61, -59, -61, -62, -63, -65, -70, -74, -77, -81],
    [-60, -69, -69, -68, -66, -69, -70, -66, -60, -61, -62, -57, -57, -59, -60, -61, -63, -62, -64, -70, -73, -75, -77],
    [-68, -77, -77, -75, -73, -78, -80, -72, -65, -70, -69, -65, -64, -68, -67, -69, -71, -71, -73, -75, -77, -81, -84],
  ], [ // Su-30
    [-47, -42, -43, -55, -60, -52, -72, -72, -75, -50, -47, -47, -73, -63, -52, -48, -48, -48, -51, -54, -56, -71, -73],
    [-35, -33, -41, -55, -50, -44, -47, -42, -43, -40, -44, -46, -52, -51, -57, -52, -50, -52, -56, -58, -60, -62, -64],
    [-44, -44, -48, -54, -55, -57, -53, -43, -47, -50, -52, -53, -57, -52, -55, -52, -58, -55, -57, -59, -61, -63, -65],
    [-43, -47, -53, -57, -57, -58, -57, -49, -54, -49, -48, -53, -58, -58, -57, -54, -60, -64, -68, -70, -72, -74, -76],
    [-52, -54, -64, -63, -64, -62, -64, -60, -62, -57, -58, -60, -65, -63, -62, -63, -68, -72, -76, -78, -83, -85, -87],
    [-57, -63, -69, -70, -67, -65, -69, -70, -72, -61, -59, -63, -66, -65, -64, -66, -69, -68, -70, -73, -75, -77, -79],
    [-57, -66, -82, -74, -66, -64, -70, -69, -70, -59, -56, -60, -58, -59, -59, -60, -61, -61, -64, -68, -72, -74, -82],
    [-65, -68, -72, -76, -69, -69, -71, -73, -82, -64, -61, -63, -61, -59, -61, -61, -63, -65, -67, -71, -76, -78, -80],
    [-79, -81, -80, -79, -78, -77, -76, -75, -74, -73, -72, -78, -74, -71, -72, -75, -77, -80, -82, -84, -86, -88, -90],
  ]];
  const pw = (v) => Math.pow(10, v / 10);
  const lev = (x, t0, t1) => rmsDb(cut(x, t0, t1));
  /** Kaynak [kayıt, baş, süre, perde, düzleme sn, çatırtı, pay]: bantlarına ayrılıp düzlenir (kaydın kendi inişi çıkışı eğriyi bozmasın). */
  const flat = ([id, t0, sec, rate, win, cr, g]) => {
    const x = resample(cut(load(id), t0, t0 + sec), rate);
    return [octaves(cr ? crackleUp(x, cr) : x).map((q, k) => flatten(q, k < 2 ? Math.max(0.3, win) : win)), g];
  };
  /**
   * hit: vuruş [kayıt, baş, süre, perde]; low, mid, high: 30-480 Hz, 480-1920 Hz ve üstünün kaynakları; pops: parlamalar [sn, dB, sönme sn];
   * air: 0,5-3,8 kHz'in ve üstünün payı (dB; oyunda motorun üstünden seçilsin); drive: yumuşak sınırlayıcıya giriş.
   */
  const flare = (name, { curve, hit, low, mid, high, pops, air, drive }) => {
    const LEN = 1.6, n = Math.round(LEN * SR), c = FLARE[curve], N = FT.length - 1, eq = c.map((q) => q.map(() => 0));
    const mids = FT.slice(0, -1).map((q, i) => (q + FT[i + 1]) / 2);
    const h = cut(resample(cut(load(hit[0]), hit[1], hit[1] + 0.12), hit[3]), 0, hit[2]), H = new Float32Array(h.length);
    octaves(h).forEach((q, k) => {
      const g = Math.pow(10, (10 * Math.log10((pw(c[k][0]) + pw(c[k][1])) / 2) - lev(q, 0, 0.02)) / 20);
      for (let i = 0; i < H.length; i++) H[i] += q[i] * g;
    });
    const head = fade(H, 0.0006, hit[2] * 0.7);
    const srcs = [low, mid, high].map((l) => l.map(flat));
    const beds = c.map((_, k) => {
      const l = srcs[k < 4 ? 0 : k < 6 ? 1 : 2], nm = 1 / Math.sqrt(l.reduce((s, [, g]) => s + g * g, 0)), y = new Float32Array(n);
      for (const [q, g] of l) for (let i = 0; i < n; i++) y[i] += q[k][i % q[k].length] * g * nm;
      return y;
    });
    const render = (last) => {
      const y = new Float32Array(n);
      beds.forEach((q, k) => {
        let j = 0, g = 0;
        for (let i = 0; i < n; i++) {
          if (i % 32 === 0) {
            const t = i / SR;
            while (j < N - 2 && t > mids[j + 1]) j++;
            const f = Math.max(0, Math.min(1, (t - mids[j]) / (mids[j + 1] - mids[j]))), a = c[k][j] + eq[k][j], b = c[k][j + 1] + eq[k][j + 1];
            let d = a + (b - a) * f + 20;
            if (last && k > 4) { d += k < 7 ? air[0] : air[1]; for (const [at, up, dec] of pops) if (t >= at - 0.004) d += up * Math.min(1, (t - at + 0.004) / 0.004) * Math.exp(-Math.max(0, t - at) / dec); }
            g = Math.pow(10, d / 20) * Math.pow(Math.min(1, t / 0.012), 1.5) * Math.min(1, (LEN - t) / 0.35);
          }
          y[i] += q[i] * g;
        }
      });
      for (let i = 0; i < head.length; i++) y[i] += head[i];
      return y;
    };
    for (let r = 0; r < 4; r++) {
      const p = new Float32Array(n + SR);
      p.set(render(false), SR / 2);
      octaves(p).forEach((q, k) => { for (let i = 1; i < N; i++) eq[k][i] = Math.max(-30, Math.min(14, eq[k][i] + 0.7 * Math.max(-12, Math.min(8, c[k][i] - lev(q, 0.5 + FT[i], 0.5 + FT[i + 1]))))); });
    }
    const x = render(true);
    save(name, levelPeak(soft(gain(x, drive / (peakOf(x) || 1)), 0.95), -2), { src: [...new Set([hit[0], ...[...low, ...mid, ...high].map((q) => q[0])])].sort((p, q) => p - q), kbps: 128 });
  };
  // Oyunun karışımında, art yakıcı yanarken seçildi: daha azında motorun altında kalıyor, daha çoğunda örnekten uzaklaşıp tıslıyor
  const AIR = [3, 3], DRIVE = 3.2;
  flare('flare1', { // işaret tabancası, Roma mumu, hobi roketinin kuyruğu
    curve: 0, hit: [675635, 0.098, 0.05, 1.2], low: [[675778, 3.5, 1.05, 1, 0.2, 0, 1]], mid: [[736643, 2.95, 1.4, 0.85, 0.15, 0.6, 0.6], [675778, 6.05, 0.5, 0.85, 0.08, 0, 0.4]],
    high: [[730041, 5.4, 2.2, 0.9, 0.25, 0, 0.8], [730041, 4.7, 0.8, 0.75, 0.06, 0.5, 0.55]], pops: [[0.12, 7, 0.02], [0.215, 6, 0.03]], air: AIR, drive: DRIVE,
  });
  flare('flare2', { // yol meşalesinin çatırtısı
    curve: 1, hit: [736643, 2.862, 0.08, 1.2], low: [[675778, 3.5, 1.05, 1, 0.35, 0, 1]], mid: [[854511, 0.3, 2.4, 0.7, 0.08, 0, 1]],
    high: [[348767, 1.4, 3, 1, 0.12, 0.9, 0.85], [348767, 1.4, 3, 0.9, 0.12, 0.9, 0.6]], pops: [[0.15, 6, 0.025], [0.27, 8, 0.03]], air: AIR, drive: DRIVE,
  });
  flare('flare3', { // meşale ve roket çatırtısı, daha geniş
    curve: 0, hit: [675635, 0.098, 0.035, 1.05], low: [[854511, 0.3, 2.4, 1, 0.2, 0, 1]], mid: [[736643, 2.95, 1.4, 1, 0.15, 0, 0.8], [730041, 4.7, 1.6, 0.7, 0.15, 0.6, 0.95]],
    high: [[348767, 1.4, 3, 1, 0.25, 0.5, 0.7], [162379, 0.55, 3, 1, 0.12, 0, 0.3]], pops: [[0.14, 6, 0.02], [0.2, 5, 0.02], [0.31, 7, 0.03]], air: AIR, drive: DRIVE,
  });
  // Chaff'ta savrulan liflerin hışırtısı (konfeti topu), önünde işaret fişeği tabancasının boğuk "pof"u
  const gun = biquad(cut(load(675635), 0.052, 0.6), 'hp', 70);
  const paper = biquad(cut(load(458398), 0, 0.36), 'hp', 180);
  // Vuruş tam başta: yavaşlatılan kayıtta geç kalınca düzey ilk 50 ms'in sessizliğinden ölçülüyor, "fşşş" 30 dB altta kalıyordu
  const pof = (rate, lp, sec, db) => {
    const x = biquad(biquad(resample(gun, rate), 'lp', lp), 'lp', lp);
    const p = peakOf(x);
    const at = Math.max(0, x.findIndex((v) => Math.abs(v) > p * 0.15) / SR - 0.003);
    return levelHead(fade(cut(x, at, at + sec), 0.001, sec * 0.75), db, 0.05);
  };
  const chaff = (name, rate) => {
    const x = fade(mix(0.62, [[pof(rate, 1500, 0.22, -11), 0], [levelHead(fade(resample(paper, rate), 0.002, 0.2), -13, 0.08), 0.012]]), 0.0008, 0.2);
    save(name, levelPeak(soft(gain(x, 1.2 / (peakOf(x) || 1)), 0.95), -2), { src: [458398, 675635], kbps: 112 });
  };
  chaff('chaff1', 0.8);
  chaff('chaff2', 0.68);
}
{
  // Yakından geçen füze: gerçek bir roketin geçişi (Doppler'le düşen hışırtı)
  const x = fade(biquad(cut(load(479517), 0.05, 3.6), 'hp', 120), 0.12, 1.4);
  save('missile_by', levelPeak(x, -1.5), { peak: peakTime(x), src: [479517], kbps: 80 });
}

// ---------------------------------------------------------------- silahlar
{
  // Tüfek çaplı makineli (Maxim, İkinci Dünya Savaşı): yakın kayıttan tek atışlar
  const mx = biquad(load(160773), 'hp', 60);
  const mgBank = onsets(mx, 0.6, 5.0, 14, 0.09).map((t) => shot(mx, t, 0.16));
  // 12,7 mm (.50 BMG tek atışlar)
  const b1 = biquad(load(668071), 'hp', 45), b2 = biquad(load(169170), 'hp', 45);
  const hmgBank = [shot(b1, 0.03, 0.22), shot(b2, 14.21, 0.22), shot(b2, 25.265, 0.22), shot(b2, 14.445, 0.22)];
  // 20 mm: uçaksavar serisi kaydının (~0,9 sn'de 8 atış) tek atışları; kaydın seri sonu yankısı ayrıca kullanılır.
  // (Önceki kaynağın arka planında konuşma vardı.)
  const fx = biquad(load(260939), 'hp', 40);
  const c20On = onsets(fx, 0, 1.2, 7, 0.07);
  // Atış, bir sonrakinin hemen öncesine kadar (seri kaydında atışlar 0,08–0,14 sn arayla)
  const c20All = c20On.map((t, i) => shot(fx, t, Math.min(0.11, (c20On[i + 1] ?? t + 1) - t - 0.006)));
  // Kayıttaki yankı "atışları" (en güçlüden 10 dB'den kısık) seride eksik atış gibi duyulur: çıkarılır
  const rms = (y) => Math.sqrt(y.reduce((a, v) => a + v * v, 0) / y.length);
  const loud = Math.max(...c20All.map(rms));
  const c20Bank = c20All.filter((y) => rms(y) > loud * 0.32);
  // 25 mm otomatik top → 30 mm ve 37–40 mm için pes
  const ax = biquad(load(854186), 'hp', 35);
  const acBank = [0.0, 0.28, 0.555].map((t) => shot(ax, t + 0.005, 0.26));
  console.log(`atış bankaları: mg ${mgBank.length}, hmg ${hmgBank.length}, 20mm ${c20Bank.length}, 25mm ${acBank.length}`);

  const loop = (name, bank, guns, rpm, len, rms, src) => save(name, levelRms(burstLoop(bank, guns, rpm, len, guns * 7 + rpm), rms), { loop: true, src });
  loop('gun_mg4', mgBank, 4, 1150, 1.6, -13, [160773]);
  loop('gun_mg1', mgBank, 1, 1000, 1.2, -15, [160773]);
  loop('gun_hmg4', hmgBank, 4, 800, 1.6, -12, [668071, 169170]);
  loop('gun_hmg1', hmgBank, 1, 550, 1.2, -14, [668071, 169170]);
  loop('gun_c20x2', c20Bank, 2, 650, 1.6, -12, [260939]);
  loop('gun_c20x1', c20Bank, 1, 450, 1.6, -13, [260939]);
  loop('gun_c20x4', c20Bank, 4, 450, 1.6, -11, [260939]);
  loop('gun_c30x2', acBank.map((b) => resample(b, 0.82)), 2, 620, 1.6, -11, [854186]);
  // Seri sonu yankısı: tek atışın uzun kuyruğu
  save('gun_tail_mg', levelPeak(fade(cut(mx, 1.85 + 0.02, 3.2), 0.02, 0.8), -6), { src: [160773] });
  save('gun_tail_can', levelPeak(fade(cut(fx, c20On[c20On.length - 1] + 0.1, 2.9), 0.02, 0.9), -6), { src: [260939] });
  // 37–40 mm "pom": tek atış
  save('aa_pom1', levelPeak(fade(resample(cut(ax, 0.0, 0.27), 0.74), 0.002, 0.15), -1), { src: [854186] });
  save('aa_pom2', levelPeak(fade(resample(cut(ax, 0.28, 0.55), 0.7), 0.002, 0.15), -1), { src: [854186] });
  // 88 / 128 mm ağır top
  const cs = biquad(load(187767), 'hp', 30);
  save('aa_heavy1', levelPeak(soft(fade(cut(cs, 0.1, 3.6), 0.002, 1.2)), -1), { src: [187767] });
  save('aa_heavy2', levelPeak(soft(fade(cut(cs, 6.36, 9.6), 0.002, 1.2)), -1), { src: [187767] });
  const ar = biquad(load(182822), 'hp', 30);
  save('aa_heavy3', levelPeak(soft(fade(cut(ar, 7.39, 9.2), 0.002, 0.8)), -1), { src: [182822] });

  // Gerçek atış bankaları (2026-12-19): oyun seriyi silahın gerçek atış hızında ve namlu sayısıyla kurar (audio/guns.ts).
  // Yakın (gb_), uzak (gf_; kamera 300 m–1,8 km arasında birinden ötekine geçer) ve seri sonu yankısı (gt_). Dönemin uçak
  // silahlarının özgür ve temiz kaydı yok: kaynakların çoğu bugünün benzer çaplı silahları ve eski film arşivinin kayıtları.
  // Atış, bir sonrakinin hemen öncesine dek (en çok max sn): seri kaydında bir sonraki atış dilime sızmasın.
  const upTo = (x, ts, max, gap = 0.004) => ts.map((t, i) => shot(x, Math.max(0.003, t), Math.min(max, (ts[i + 1] ?? t + 9) - t - gap)));
  const every = (a, n) => a.filter((_, i) => i % n === 0);
  // Tüfek çaplı makineli, yakın: aynı kaynaktan iki seri (ikincisinde kameranın 5,8 kHz tonu süzülür)
  const m1 = biquad(load(482121), 'hp', 70);
  const m2 = biquad(biquad(load(482122), 'hp', 70), 'notch', 5800, 6);
  const gbMg = [
    ...upTo(m1, [0.092, 0.19, 0.291, 0.392, 0.491, 0.591, 0.69, 0.895, 0.994, 1.092, 1.191, 1.285], 0.09),
    ...upTo(m2, [0.114, 0.202, 0.287, 0.378, 0.468, 0.555, 0.642, 0.728, 0.822, 0.907, 0.993, 1.079, 1.168, 1.257, 1.341], 0.085),
  ];
  // 12,7 mm, yakın: Humvee'deki .50 tek atışları, Avenger'in M3P'sinin seriden önceki atışı, .50 BMG çatlaması
  const h1 = biquad(load(76361), 'hp', 45), h2 = biquad(load(76362), 'hp', 45), h3 = biquad(load(160355), 'hp', 45), h4 = biquad(load(668071), 'hp', 45);
  const gbHmg = [
    ...upTo(h1, [0.143, 0.216], 0.2), ...upTo(h1, [2.174, 2.328, 2.403, 2.943], 0.2),
    ...upTo(h2, [0.173, 0.231, 0.472, 0.713, 0.924, 1.151], 0.2), shot(h3, 0.63, 0.092), shot(h4, 0.018, 0.2),
  ];
  // 20–25 mm, yakın: M242 tek atışları (4,25–4,85 ve 5,2–5,5 sn'de başka silah var: alınmaz)
  const k1 = biquad(load(162262), 'hp', 40);
  const gbC20 = [
    ...upTo(k1, [0.277, 0.537], 0.22), ...upTo(k1, [1.428, 1.693, 1.955], 0.22), ...upTo(k1, [2.527, 2.852], 0.22),
    shot(k1, 3.873, 0.22), shot(k1, 5.02, 0.17), shot(k1, 5.814, 0.22),
  ];
  // 30 mm, yakın: Mk 46 serisinin tek atışları (ilk saniyede kırpılma, 10,5 sn'den sonra gemi gürültüsü: alınmaz) + tek atış
  const k3 = biquad(load(162259), 'hp', 35);
  const on30 = [1.078, 1.375, 1.669, 1.967, 2.259, 2.55, 2.839, 3.129, 3.421, 3.709, 4.002, 4.291, 4.58, 4.872, 5.163, 5.452,
    5.742, 6.031, 6.32, 6.61, 6.893, 7.182, 7.471, 7.76, 8.048, 8.337, 8.632, 8.921, 9.212, 9.499, 9.784, 10.072];
  const k58 = biquad(load(162258), 'hp', 35);
  const gbC30 = [...every(upTo(k3, on30, 0.25), 3), shot(k58, 0.047, 0.3)];
  // 37 mm ve üstü, yakın: 30 mm'nin keskin atışı pes (gövde) + gerçek 37 mm tanksavarın gürlemesi (eski film arşivi;
  // 0,4–3,3 sn konuşma: alınmaz)
  const at = biquad(load(675587), 'hp', 40);
  const crack = [shot(k58, 0.047, 0.3), shot(k3, on30[5], 0.25), shot(k3, on30[17], 0.25)].map((c) => levelPeak(resample(c, 0.72), 0));
  const boom = [[3.395, 0.9], [7.819, 1.1], [8.975, 0.9]].map(([t, l]) => levelPeak(fade(cut(at, t - 0.003, t + l), 0.004, 0.5), 0));
  const gbC37 = [];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) {
    const c = crack[(i + j) % 3];
    gbC37.push(mix(Math.max(c.length, boom[i].length + 0.004 * SR) / SR, [[c, 0, 1], [boom[i], 0.004, 0.55]]));
  }
  console.log(`yakın bankalar: mg ${gbMg.length}, hmg ${gbHmg.length}, 20mm ${gbC20.length}, 30mm ${gbC30.length}, 37mm ${gbC37.length}`);
  saveBank('gb_mg', gbMg, { src: [482121, 482122] });
  saveBank('gb_hmg', gbHmg, { src: [76361, 76362, 160355, 668071] });
  saveBank('gb_c20', gbC20, { src: [162262] });
  saveBank('gb_c30', gbC30, { src: [162259, 162258] });
  saveBank('gb_c37', gbC37, { src: [162258, 162259, 675587] });

  // Uzak bankalar: tüfek çaplı (uzaktan Bren, ~450 atış/dk), 12,7 mm (Avenger'in serisi, uzaktan ve yankılı),
  // 20–40 mm (uzaktan boğuk 25 mm tek atışlar; 30 ve 37 mm için pes), 37 mm tanksavar gürlemesi
  const fb = biquad(load(675591), 'hp', 60);
  const onF = [[0.1, 1.7], [5.9, 7.3], [11.6, 13.0], [18.3, 19.7]].flatMap(([a, b]) => onsets(fb, a, b, 6, 0.1));
  const gfMg = every(upTo(fb, onF, 0.14), Math.max(1, Math.floor(onF.length / 16)));
  const gfHmg = upTo(h3, [0.63, 0.726, 0.819, 0.895, 0.967, 1.035, 1.1, 1.165, 1.236, 1.306, 1.374, 1.441, 1.504, 1.572, 1.636,
    1.702, 1.77, 1.835, 1.901, 1.965, 2.026, 2.09, 2.153, 2.217, 2.278], 0.075, 0.002);
  const d = [854183, 854184, 854185].map((id) => biquad(load(id), 'hp', 35));
  const dx = biquad(load(854186), 'hp', 35);
  const far25 = [shot(d[0], 0.003, 0.45), shot(d[1], 0.008, 0.45), shot(d[2], 0.003, 0.45), ...upTo(dx, [0.003, 0.279, 0.557], 0.45)];
  console.log(`uzak bankalar: mg ${gfMg.length} (${onF.length} atış bulundu), hmg ${gfHmg.length}, 20–40 mm ${far25.length}`);
  saveBank('gf_mg', gfMg, { src: [675591] });
  saveBank('gf_hmg', gfHmg, { src: [160355] });
  saveBank('gf_c20', far25, { src: [854183, 854184, 854185, 854186] });
  saveBank('gf_c30', far25.map((s) => resample(s, 0.85)), { src: [854183, 854184, 854185, 854186] });
  saveBank('gf_c37', [...boom, ...far25.slice(0, 3).map((s) => resample(s, 0.7))], { src: [675587, 854183, 854184, 854185] });

  // Seri sonu yankısı: uzaktan Maxim serilerinin doğal sönümü (4 sn), topta gürlemenin sönümü
  const mt = biquad(load(160771), 'hp', 50);
  [[10.0, 14.0], [20.95, 24.9], [28.0, 31.9]].forEach(([a, b], i) => save(`gt_mg${i + 1}`, levelPeak(fade(cut(mt, a, b), 0.02, 1.2), -6), { src: [160771] }));
  const ct = biquad(load(675613), 'hp', 35);
  save('gt_can1', levelPeak(fade(cut(at, 3.75, 6.1), 0.03, 1.0), -6), { src: [675587] });
  save('gt_can2', levelPeak(fade(cut(at, 9.33, 11.5), 0.03, 1.0), -6), { src: [675587] });
  save('gt_can3', levelPeak(fade(cut(ct, 3.75, 6.95), 0.03, 1.2), -6), { src: [675613] });

  // Yakından geçen mermi (izlenen uçağa ateş edilirken): .50 Browning'in hedef ucundaki kaydından "vız" (altındaki gümleme alınmaz)
  const zx = biquad(load(675602), 'hp', 500);
  const zips = [2.379, 3.006, 3.592, 4.207, 4.78, 5.371, 5.938].map((t) => fade(cut(zx, t - 0.004, t + 0.12), 0.003, 0.05));
  zips.map((z, i) => [peakOf(z), i]).sort((a, b) => b[0] - a[0]).slice(0, 4)
    .forEach(([, i], k) => save(`whiz${k + 1}`, levelPeak(zips[i], -2), { src: [675602] }));
  // Metale isabet: gerçek mermilerin sac levhaya vuruşu, kısa kesilir (ince gövde sacı)
  const hx = biquad(load(835914), 'hp', 200);
  const hits = [0.136, 1.834, 3.482, 4.954, 6.383, 8.231, 10.765, 12.457, 13.793, 15.523, 17.707, 19.25, 20.766, 22.526, 23.809,
    25.603, 27.184, 28.771, 29.827, 31.133, 32.485, 33.758, 35.372, 36.578, 37.883, 39.066, 40.252, 41.428, 42.674]
    .map((t) => fade(cut(hx, t - 0.002, t + 0.13), 0.001, 0.07));
  saveBank('hit_metal', every(hits, 2), { src: [835914] });
}

// ---------------------------------------------------------------- patlamalar
{
  const ex = (name, id, t0, t1, o = {}) => {
    let x = biquad(cut(load(id), t0, t1), 'hp', o.hp ?? 30);
    if (o.rate) x = resample(x, o.rate);
    x = fade(x, 0.003, o.out ?? 1.0);
    save(name, levelPeak(soft(gain(x, 1.3 / (peakOf(x) || 1)), 0.95), -1), { src: [id] });
  };
  // Bomba (yakın): gerçek patlayıcı kayıtları
  ex('expl_bomb1', 182432, 1.05, 4.0);
  ex('expl_bomb2', 108641, 0.07, 4.0);
  ex('expl_bomb3', 486018, 0.4, 3.6);
  // Uzak patlamalar (yankılı gürleme)
  ex('expl_far1', 438693, 19.05, 22.5);
  ex('expl_far2', 438693, 28.8, 32.5);
  ex('expl_far3', 438693, 48.15, 50.6);
  // Havada infilak eden uçak (2026-12-26, kullanıcı: "torpil patlatıyor gibi fazla tız ve kısa"; eskisi iki saniyelik tiz tek bir
  // çatlamaydı). Yakıtı tutuşan uçak: başında yakın patlamanın tok vuruşu, altında büyük patlamanın pes gövdesi, üstünde gerçek büyük
  // patlamanın yuvarlanan gürlemesi, ardında kısa parça çatırtısı ve dört saniyede sönen yankı. Bant payları gerçek büyük patlamanınki.
  const air = (name, t0, o) => {
    const boom = shape(resample(biquad(cut(load(486018), t0, t0 + 4.6), 'hp', 26), o.rate), [[0, 0], [0.35, 0], [1.2, -5], [2.6, -13], [4.2, -24], [5.4, -40]]);
    const hit = shape(resample(cut(load(o.hit[0]), o.hit[1], o.hit[1] + 2.4), o.hit[2]), [[0, 0], [0.25, 0], [0.7, -8], [1.6, -22], [2.6, -44]]);
    const low = shape(biquad(biquad(cut(load(182797), 0.45, 5), 'lp', 115), 'lp', 160), [[0, 0], [0.5, 1], [1.6, -6], [3, -18], [4.5, -36]]);
    const roll = shape(biquad(biquad(cut(load(187767), o.roll, o.roll + 4.8), 'lp', 1500), 'hp', 90), [[0, -30], [0.25, 0], [1.5, -3], [4.7, -14]]);
    const bits = shape(biquad(cut(load(108641), 0.7, 3.3), 'hp', 420), [[0, -24], [0.2, 0], [1, -2], [2.5, -20]]);
    const x = mix(o.len, [[levelHead(boom, 0, 0.6), 0, 1], [levelHead(hit, 0, 0.3), 0, 0.85], [levelHead(low, 0, 0.6), 0, 0.8], [levelHead(roll, 0, 1.2), 0.1, 0.34], [levelHead(bits, 0, 1), 0.22, 0.12]]);
    save(name, levelPeak(soft(gain(fade(x, 0.002, 1.4), 1.7 / (peakOf(x) || 1)), 0.95), -1), { src: [486018, o.hit[0], 182797, 187767, 108641], kbps: 80 });
  };
  air('expl_air1', 11.2, { rate: 0.84, hit: [108641, 0.07, 0.9], roll: 6.25, len: 5 });
  air('expl_air2', 45.1, { rate: 0.8, hit: [182432, 1.05, 0.82], roll: 0.1, len: 5.2 });
  air('expl_air3', 56, { rate: 0.82, hit: [182432, 1.05, 0.94], roll: 0.1, len: 5 });
  // Füzenin harp başlığı (4,5 kg): kısa ama tok; düşürdüğü uçağın infilakının altında kalır
  const burst = (name, id, t0, rate, t1) => {
    const h = shape(resample(biquad(cut(load(id), t0, t0 + 2.4), 'hp', 32), rate), [[0, 0], [0.2, 0], [0.7, -9], [1.6, -24], [2.4, -44]]);
    const g = shape(resample(biquad(cut(load(486018), t1, t1 + 2.6), 'lp', 1400), 0.95), [[0, -2], [0.3, 0], [1, -8], [2.4, -30]]);
    const x = mix(2.4, [[levelHead(h, 0, 0.3), 0, 1], [levelHead(g, 0, 0.5), 0.01, 0.5]]);
    save(name, levelPeak(soft(gain(fade(x, 0.002, 0.7), 1.4 / (peakOf(x) || 1)), 0.95), -1), { src: [id, 486018] });
  };
  burst('expl_burst1', 182432, 1.05, 0.95, 16.2);
  burst('expl_burst2', 108641, 0.07, 1.02, 50.1);
  // Yapı yıkılması: uzun gürleme
  ex('expl_huge', 182797, 0.45, 9.0, { out: 3.0 });
  // Havada flak mermisi (havai fişek kabuğu: sert çatlama ve yankı)
  ex('flak1', 736643, 2.75, 4.5, { hp: 50, out: 0.9 });
  ex('flak2', 718960, 0.17, 1.6, { hp: 50, out: 0.7 });
  ex('flak3', 616286, 0.05, 1.45, { hp: 50, out: 0.7 });
  // Gövdeye isabet (metal)
  ex('hit1', 410364, 0.025, 0.3, { hp: 200, out: 0.15 });
  ex('hit2', 406562, 0.0, 0.4, { hp: 200, out: 0.2 });
}

// ---------------------------------------------------------------- uyarılar
{
  const one = (name, id, t0, t1, o = {}) => {
    let x = biquad(cut(load(id), t0, t1), 'hp', o.hp ?? 60);
    if (o.rate) x = resample(x, o.rate);
    x = fade(x, o.in ?? 0.01, o.out ?? 0.4);
    save(name, o.rms !== undefined ? levelRms(x, o.rms) : levelPeak(x, -1), { src: [id], kbps: o.kbps ?? 96 });
  };
  one('siren', 382611, 0.5, 11.5, { in: 0.3, out: 2.5, rms: -16 });
  one('bell', 675682, 2.1, 5.2, { out: 0.8 });
  one('typewriter', 444813, 0.03, 1.7, { out: 0.6 });
  one('taps', 651204, 6.6, 13.6, { in: 0.05, out: 1.2 });
  one('bugle', 438633, 3.3, 8.2, { in: 0.05, out: 0.8 });
  one('morse', 343740, 13.5, 15.4, { in: 0.05, out: 0.3, hp: 150 });
  // Ju 87 B sireni: siren sesinin dalgalı bölümünden kısa döngü (perdesi hıza göre değişecek)
  const sx = biquad(cut(load(382611), 3, 11), 'hp', 120);
  const b = stableStart(sx, 0, 8, 1.6);
  save('stuka_siren', levelRms(makeLoop(sx, b.t, 1.6, 0.3), -16), { loop: true, src: [382611] });
}

// ---------------------------------------------------------------- hangar projektörü (görünüm açılışı)
{
  // Gövde: açık alanda yanan büyük projektörün kendi yankısı; üstünde yankılı salonda inen şalterin sert tıkırtısı
  const lamp = biquad(load(49013), 'hp', 38);
  const sw = biquad(load(381447), 'hp', 120);
  [[7.468, 1], [12.686, 0.96], [14.804, 1.045]].forEach(([at, rate], i) => {
    const body = resample(cut(lamp, 0, 3.1), rate);
    const click = cut(sw, at - 0.003, at + 0.9);
    const x = mix(2.7, [[body, 0], [biquad(body, 'lp', 150), 0, 0.6], [gain(click, (0.42 * peakOf(body)) / peakOf(click)), 0]]);
    save(`spot${i + 1}`, levelPeak(soft(fade(x, 0.001, 1.1)), -1.5), { src: [49013, 381447], kbps: 80 });
  });
}

// ---------------------------------------------------------------- hangar rüzgârı (görünüm açılışı, 2026-12-18 kullanıcı seçimi)
{
  // Sacdan barakanın içinde sert esintiler; 36 sn'lik döngü (esintiler tekrar ettiği belli olmasın). Üstüne 9 sn'de bir yavaş
  // kabarıp inme (±2,5 dB; ilk tepe 4,5 sn: açılışta lambalar yanarken) ve büyük salonun kısa yankısı. İkisi de döngünün
  // içinde halkasal: dikiş duyulmaz.
  const LEN = 36;
  const x = biquad(biquad(load(108668), 'hp', 45), 'lp', 11000);
  const base = makeLoop(x, 10.5, LEN, 1.5);
  const L = base.length;
  const y = new Float32Array(L);
  const taps = [[0.07, 0.22], [0.15, 0.15], [0.26, 0.09]].map(([d, g]) => [Math.round(d * SR), g]);
  for (let i = 0; i < L; i++) {
    let v = 0.8 * base[i];
    for (const [d, g] of taps) v += g * base[(i - d + L) % L];
    y[i] = v * Math.pow(10, (2.5 * Math.sin((2 * Math.PI * i) / SR / 9 - Math.PI / 2)) / 20);
  }
  save('hangar_wind', levelRms(y, -24), { loop: true, src: [108668], kbps: 80 });
}

// ---------------------------------------------------------------- mağazanın sac kapıları (2026-12-18 kullanıcı: hareketlerine uygun, kısık)
{
  // Ses kapının hareketini izler: style.css'teki iki animasyonun (sh-kapi kalkış, sh-iner iniş) konumu her segmentte kendi
  // cubic-bezier'iyle hesaplanır, takırtının düzeyi kapının hızına göre açılır ve kısılır. Takırtı büyük bir çelik hangar
  // kapısının yuvarlanması (klankbeeld 315943), çarpma sac kepengin yere vurması (kyles 407313), kalkıştaki tık metal mandal (383802).
  /** CSS cubic-bezier: zaman oranı u → ilerleme. */
  const bezier = (x1, y1, x2, y2) => (u) => {
    const B = (a, b, s) => 3 * a * s * (1 - s) ** 2 + 3 * b * s * s * (1 - s) + s ** 3;
    let lo = 0, hi = 1;
    for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (B(x1, x2, m) < u) lo = m; else hi = m; }
    return B(y1, y2, (lo + hi) / 2);
  };
  /** Anahtar karelerden konum eğrisi (CSS gibi her aralıkta aynı zamanlama işlevi). */
  const track = (dur, keys, ease) => (t) => {
    const f = Math.min(1, Math.max(0, t / dur));
    for (let k = 1; k < keys.length; k++) {
      const [a, pa] = keys[k - 1], [b, pb] = keys[k];
      if (f <= b) return pa + (pb - pa) * ease((f - a) / (b - a));
    }
    return keys[keys.length - 1][1];
  };
  /** Takırtıyı hızla biçimle: düzey (hız / en yüksek hız)^0,6, 15 ms yumuşatma; yalnız [t0, t1) aralığındaki hareket. */
  function shaped(rattle, pos, len, t0, t1) {
    const n = Math.round(len * SR), dt = 1 / SR;
    const v = new Float32Array(n);
    let top = 0;
    for (let i = 0; i < n; i++) {
      const t = i * dt;
      v[i] = t >= t0 && t < t1 ? Math.abs(pos(t + dt) - pos(t)) / dt : 0;
      top = Math.max(top, v[i]);
    }
    const y = new Float32Array(n);
    const k = 1 - Math.exp(-1 / (0.015 * SR));
    let e = 0;
    for (let i = 0; i < n; i++) {
      e += (Math.pow(v[i] / top, 0.6) - e) * k;
      y[i] = (rattle[i] ?? 0) * e;
    }
    return y;
  }
  const roll = biquad(load(315943), 'hp', 70);
  const shut = biquad(load(407313), 'hp', 60);
  const latch = biquad(load(383802), 'hp', 180);
  const hitAt = (x, t0, t1) => onsets(x, t0, t1, 10)[0] ?? t0;
  const tick = (() => { const at = hitAt(latch, 1.2, 1.5); return fade(cut(latch, at - 0.004, at + 0.42), 0.002, 0.25); })();
  const slams = [[0.2, 0.5], [8.4, 8.5]].map(([a, b]) => { const at = hitAt(shut, a, b); return fade(cut(shut, at - 0.004, at + 0.85), 0.002, 0.5); });
  /** Çarpmanın asıl vuruşu ilk temastan ne kadar sonra (en yüksek 10 ms'lik dilim, ilk 150 ms içinde). */
  const lead = slams.map((x) => { const r = rmsTrack(cut(x, 0, 0.15), SR, 0.01); return r.indexOf(Math.max(...r)) * 0.01; });
  console.log('kapı çarpmaları: asıl vuruş', lead.map((v) => v.toFixed(2)).join(', '), 'sn sonra');

  // Kalkış: 0,95 sn; mandal tıkı, kapı kilitten sıçrar (%3,5), yerine oturur, sonra yuvarlanarak kalkar; tepede dayanır.
  const up = track(0.95, [[0, 0], [0.14, 3.5], [0.26, 3], [1, 104]], bezier(0.45, 0, 0.18, 1));
  // Dayanma: çarpmanın asıl vuruşu kapı tepeye varınca
  [[2.0, 0], [5.3, 1]].forEach(([from, s], i) => {
    const r = shaped(cut(roll, from, from + 1.5), up, 1.5, 0.24, 0.95);
    const stop = biquad(slams[s], 'lp', 900);
    const x = mix(1.5, [[r, 0], [tick, 0, 0.55 * peakOf(r) / peakOf(tick)], [stop, 0.95 - lead[s], 0.22 * peakOf(r) / peakOf(stop)]]);
    save(`door_up${i + 1}`, levelPeak(fade(x, 0.002, 0.3), -3), { src: [315943, 383802, 407313], kbps: 64 });
  });

  // İniş: 0,5 sn; hızlanarak düşer, 0,36 sn'de yere vurur, %2,4 seker, 0,5 sn'de oturur.
  const down = track(0.5, [[0, 0], [0.72, 104], [0.84, 101.6], [1, 104]], bezier(0.5, 0, 0.75, 0.4));
  [[3.6, 0], [6.4, 1]].forEach(([from, s], i) => {
    const r = shaped(cut(roll, from, from + 0.4), down, 0.4, 0, 0.36);
    const knock = biquad(fade(cut(slams[s], lead[s], lead[s] + 0.09), 0.001, 0.06), 'lp', 2200);
    const x = mix(1.3, [[fade(r, 0.002, 0.02), 0, 0.22 * peakOf(slams[s]) / (peakOf(r) || 1)], [slams[s], 0.36 - lead[s]], [knock, 0.5, 0.2]]);
    save(`door_down${i + 1}`, levelPeak(fade(x, 0.002, 0.35), -3), { src: [315943, 407313], kbps: 64 });
  });
}

// ---------------------------------------------------------------- çalar kutu (görünüm açılışı, rüzgârın altında; 2026-12-18 kullanıcı)
{
  // Yaklaşık 100 yıllık Symphonion "O Tannenbaum" çalıyor. Ezgi bir kez (1,25–30,8 sn; öncesi ve sonrası mekanizma), ardından sessizlik:
  // 36 sn'lik döngü, rüzgârla aynı boy. Hangarın uzak köşesinden: tizi kısık, yankısı bol (halkasal, sessizlikte söner).
  const LEN = 36;
  const x = biquad(biquad(load(150026), 'hp', 150), 'lp', 3800);
  const base = mix(LEN, [[fade(cut(x, 1.25, 30.8), 0.02, 1.8), 0.1]]);
  const L = base.length;
  const y = new Float32Array(L);
  const taps = [[0.095, 0.4], [0.18, 0.32], [0.29, 0.24], [0.41, 0.16], [0.56, 0.1], [0.72, 0.06]].map(([d, g]) => [Math.round(d * SR), g]);
  for (let i = 0; i < L; i++) {
    let v = 0.6 * base[i];
    for (const [d, g] of taps) v += g * base[(i - d + L) % L];
    y[i] = v;
  }
  save('music_box', levelRms(y, -26), { loop: true, src: [150026], kbps: 56 });
}

// ---------------------------------------------------------------- ortam (iki kanallı döngüler; ambience.ts, 2026-12-19)
// Yerin ve günün sesi kameranın baktığı yere göre karışır; yüksekte rüzgâr, uzaktan bakarken savaşın gürlemesi.
bedLoop('amb_wind_high', 117773, 196.5, 226.5, 16, { hp: 70, kbps: 96 }); // derin, sürekli rüzgâr uğultusu (mikrofon çarpması alttan kesildi)
bedLoop('amb_day', 731819, 115, 141.2, 20, { hp: 150, kbps: 96, tame: 6 }); // kır: esinti ve uzak kuşlar (Loire vadisi)
bedLoop('amb_night', 138288, 64.5, 94.5, 16, { hp: 120, kbps: 96 }); // gece: cırcır böcekleri
bedLoop('amb_sea', 426074, 32, 62, 20, { hp: 40, kbps: 96 }); // uzak dalgalar (yalıyardan; rüzgârsız, insansız)
bedLoop('amb_winter', 117513, 181.5, 211.5, 16, { hp: 80, kbps: 96 }); // kış: ıslıklı soğuk rüzgâr
bedLoop('amb_desert', 156414, 65.5, 95.5, 16, { hp: 60, kbps: 96 }); // çöl: kuru rüzgâr, kaya ve dikenlerde (Atacama)
bedLoop('amb_rumble', 258204, 9.7, 47.9, 20, { hp: 30, lp: 700, kbps: 80 }); // uzak topçu (arşiv kaydı; mermi ıslığı alçak geçişle kesildi)

// ---------------------------------------------------------------- Noel Baba'nın kızağı (yalnız noel-ucak dalı; audio/sleigh.ts)
{
  /** Vuruşun gerçek başı: tahminin 30 ms öncesinden 30 ms sonrasına, 1 ms'lik tepe zarfı yerel tepenin %25'ini ilk aştığı yer. */
  const onsetNear = (x, t) => {
    const W = Math.round(0.001 * SR);
    const a = Math.max(0, Math.round((t - 0.03) * SR)), b = Math.min(x.length, Math.round((t + 0.12) * SR));
    const env = [];
    for (let i = a; i + W <= b; i += W) {
      let m = 0;
      for (let j = i; j < i + W; j++) m = Math.max(m, Math.abs(x[j]));
      env.push(m);
    }
    const peak = Math.max(...env);
    for (let k = 0; k < Math.min(env.length, 60); k++) if (env[k] >= 0.25 * peak) return (a + k * W) / SR;
    return t;
  };
  // Toynaklar (kullanıcı, 12-19: önce "sert toprakta koşar gibi, her biri ayrı"; sonra "betona basan at toynağı gibi olmuş, biraz
  // daha uzaktan gelen tok güm güm, at koşusu gibi olmalı"): yalnız sert toprakta tırıs (675422). Kaydın başında ve sonunda at
  // uzaktan gelip gidiyor: alçak bandı dolgun, tizi az, ardında 0,17 sn boşluk olan tek vuruşlar seçildi (scratchpad
  // ses/olcum/vurus_bul.mjs). alt ucu yükseltilir (gövde, "güm"), tiz yumuşakça kısılır (nal çıtı gider); içinde ikinci vuruş olan dilim
  // (topuk-uç ya da çapraz iki toynak) alınmaz.
  const dirt = load(675422);
  const dirtT = [[1.688, 0.26], [2.272, 0.26], [2.580, 0.26], [4.984, 0.26], [5.932, 0.26], [12.340, 0.18], [15.584, 0.16],
    [16.480, 0.25], [16.752, 0.17], [20.592, 0.17], [21.048, 0.26], [22.900, 0.24], [29.076, 0.26], [35.092, 0.26], [36.052, 0.19],
    [36.700, 0.21], [38.328, 0.26], [39.256, 0.26], [39.596, 0.19], [39.912, 0.26], [41.172, 0.26], [45.020, 0.26], [46.620, 0.26],
    [49.760, 0.26], [50.048, 0.26], [50.360, 0.26], [50.724, 0.26], [51.972, 0.24], [52.576, 0.26], [52.920, 0.26]];
  /** Alçak raf süzgeci (RBJ, S = 1): f altını db kadar yükseltir. */
  const lowShelf = (x, f, db) => {
    const A = Math.pow(10, db / 40), w = (2 * Math.PI * f) / SR, c = Math.cos(w), al = Math.sin(w) / Math.SQRT2, r = 2 * Math.sqrt(A) * al;
    const b0 = A * (A + 1 - (A - 1) * c + r), b1 = 2 * A * (A - 1 - (A + 1) * c), b2 = A * (A + 1 - (A - 1) * c - r);
    const a0 = A + 1 + (A - 1) * c + r, a1 = -2 * (A - 1 + (A + 1) * c), a2 = A + 1 + (A - 1) * c - r;
    const y = new Float32Array(x.length);
    let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    for (let i = 0; i < x.length; i++) {
      const v = (b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
      x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v;
    }
    return y;
  };
  /**
   * Tok vuruş: 70 Hz altı kesik (rüzgâr uğultusu çamurlaştırmasın), 180 Hz altı +4 dB (gövde, "güm"), tiz yumuşakça iner (2,4 + 3,2 kHz:
   * vuruşun "tok"u kalır, nal çıtı gider). İlk denemede 1,4 kHz'de dördüncü dereceden kesilip +6 dB yükseltilince 63 Hz bandı en gür
   * bandın 5 dB altına çıkıp vuruşlar uğultuya dönüyordu.
   */
  const thud = ([t, len]) => {
    const h = biquad(shot(dirt, Math.max(0.003, onsetNear(dirt, t)), len), 'hp', 70);
    return biquad(biquad(lowShelf(h, 180, 4), 'lp', 2400), 'lp', 3200);
  };
  /**
   * Dilimdeki ikinci vuruşun gürlüğü (dB, ilk tepeye göre): 12 ms'lik kayan tepe zarfı (alçak sesin salınımı zarfı bölmesin) ilk
   * tepeden sonra 6 dB'den çok düştükten ve en az 30 ms geçtikten sonra yeniden yükseldiği en gür yer; yoksa −99.
   */
  const second = (x) => {
    const H = Math.round(0.002 * SR), W = Math.round(0.012 * SR), env = [];
    for (let i = 0; i + W <= x.length; i += H) { let m = 0; for (let j = i; j < i + W; j++) m = Math.max(m, Math.abs(x[j])); env.push(m); }
    const k0 = env.indexOf(Math.max(...env)), top = env[k0];
    let low = top, best = 0;
    for (let k = k0 + 1; k < env.length; k++) {
      low = Math.min(low, env[k]);
      if (low < top * 0.5 && (k - k0) * 2 >= 30) best = Math.max(best, env[k] / low > 1.4 ? env[k] : 0);
    }
    return best ? 20 * Math.log10(best / top) : -99;
  };
  const thuds = dirtT.map(thud);
  const sec = thuds.map(second);
  const clean = thuds.filter((_, i) => sec[i] < -7);
  console.log(`  toynak: ${thuds.length} vuruştan ${clean.length} tek vuruş; ikinci vuruşlar: ${dirtT.map(([t], i) => `${t}:${sec[i].toFixed(0)}`).join(' ')}`);
  saveBank('hoof', clean, { src: [675422], peak: -2 });
  // Çıngıraklar (kullanıcı: geyiklerden biraz çan sesi; "çeşitlilik kat"): iki takım, her geyik birini taşır: büyük çıngıraklar tek tek
  // sallanış (856786, temiz kayıt), küçük zilli kayış (261006, öbekler).
  const jb = biquad(load(856786), 'hp', 300);
  const jbT = [[19.81, 20.72], [21.67, 22.63], [23.53, 24.6], [25.48, 26.44], [27.24, 28.05], [28.87, 29.8], [29.85, 30.82],
    [31.96, 32.58], [34.09, 35.0], [36.48, 37.3]];
  const zb = biquad(load(261006), 'hp', 300);
  const zbT = [[0.08, 0.52], [0.54, 0.94], [6.38, 6.68], [6.86, 7.16], [7.32, 7.56], [7.80, 8.12], [8.68, 8.92], [9.94, 10.3], [11.70, 12.02]];
  const bell = (x, [a, b]) => {
    const t = onsetNear(x, a + 0.02);
    const len = Math.min(b, t + 1) - t;
    return fade(cut(x, t - 0.003, t + len), 0.002, Math.min(0.4, len * 0.5));
  };
  saveBank('sleigh_bell', jbT.map((s) => bell(jb, s)), { src: [856786], peak: -3 });
  saveBank('sleigh_jingle', zbT.map((s) => bell(zb, s)), { src: [261006], peak: -3 });
  // Ho ho ho (kullanıcı: önce "biraz boğuk ve kısık, yavaş"; sonra "fazla boğuk ve yavaş olmuş"; "çeşitlilik kat"): heceler doğal
  // aralıkla (~0,4–0,48 sn; eskiden 0,8), tiz kesilmez. 258227 kalın ve koyu bir ses (tizi az): hafif parlaklık eklenir. 110641 ince
  // bir Noel Baba: heceler ~4 yarım ton pesleşir (hece kısa, yavaşlık duyulmaz). Beş çeşit + seyrek "Ho ho ho, Merry Christmas!".
  const ho = (x, a, b, r = 1) => resample(fade(cut(x, a, b), 0.01, 0.06), r);
  const bright = (x) => mix(x.length / SR, [[x, 0], [biquad(x, 'hp', 1800), 0, 0.6]]);
  const v1 = bright(biquad(load(258227), 'hp', 70));
  const a1 = ho(v1, 0.03, 0.35, 0.97), a2 = ho(v1, 0.41, 0.75, 0.97), a3 = ho(v1, 0.82, 1.145, 0.97);
  save('hohoho1', levelPeak(fade(resample(cut(v1, 0.02, 1.145), 0.97), 0.01, 0.03), -3), { src: [258227] });
  save('hohoho2', levelPeak(mix(1.45, [[a2, 0], [a3, 0.46], [ho(v1, 0.82, 1.145, 0.93), 0.95, 0.85]]), -3), { src: [258227] });
  save('hohoho3', levelPeak(mix(0.9, [[a2, 0], [a3, 0.44]]), -3), { src: [258227] });
  const v2 = biquad(biquad(load(110641), 'hp', 80), 'lp', 9000);
  const b1 = ho(v2, 0.0, 0.28, 0.8), b2 = ho(v2, 0.45, 0.72, 0.8), b3 = ho(v2, 0.84, 1.11, 0.81), b4 = ho(v2, 1.2, 1.47, 0.81);
  const bL = ho(v2, 1.51, 2.16, 0.82);
  save('hohoho4', levelPeak(mix(2.3, [[b1, 0], [b2, 0.45], [b3, 0.9], [bL, 1.37]]), -3), { src: [110641] });
  save('hohoho5', levelPeak(mix(1.9, [[b3, 0], [b4, 0.43], [bL, 0.9]]), -3), { src: [110641] });
  save('hohoho_mc', levelPeak(fade(resample(cut(v1, 0.02, 3.3), 0.98), 0.01, 0.15), -3), { src: [258227] });
}

// ---------------------------------------------------------------- arayüz
{
  const sw = biquad(load(423512), 'hp', 150);
  save('ui_click', levelPeak(fade(cut(sw, 3.19, 3.27), 0.001, 0.03), -6), { src: [423512] });
  save('ui_tap', levelPeak(fade(cut(sw, 1.96, 2.07), 0.001, 0.04), -4), { src: [423512] });
  const th = biquad(load(342535), 'hp', 40);
  save('ui_place', levelPeak(fade(cut(th, 0.2, 0.62), 0.002, 0.2), -3), { src: [342535] });
  save('ui_error', levelPeak(fade(mix(0.4, [[cut(sw, 2.59, 2.67), 0], [cut(sw, 2.59, 2.67), 0.12, 0.8]]), 0.001, 0.05), -6), { src: [423512] });
}

// ---------------------------------------------------------------- kaynak listesi
// Lisanslar sources.json'da (verify.mjs sayfalarından doğrular). Yalnız CC0 ve CC BY: ticari kullanıma açık.
// Yalnız bir kaç ses üretildiyse (node build.mjs ad1,ad2) öbürlerinin kaydı eski manifestten gelir.
const all = only ? { ...JSON.parse(readFileSync(`${OUT}/manifest.json`, 'utf8')), ...manifest } : manifest;
for (const m of Object.values(all)) for (const id of m.src) used.add(id);
const credits = [...used].sort((a, b) => a - b).map((id) => meta[id]);
for (const c of credits) if (!/^(CC0 1\.0|CC BY [\d.]+)$/.test(c.license)) throw new Error(`uygun olmayan lisans: ${c.title} ${c.license}`);
{
  writeFileSync(`${OUT}/manifest.json`, JSON.stringify(all, null, 1));
  const lines = credits.map((c) => `"${c.title}" — ${c.user} — ${c.license} — ${c.url}`);
  writeFileSync(`${OUT}/CREDITS.txt`, `WarSimBox ses kayıtları (Freesound.org)\n\n${lines.join('\n')}\n`);
  const ts = credits.map((c) => `  { title: ${JSON.stringify(c.title)}, user: ${JSON.stringify(c.user)}, license: ${JSON.stringify(c.license)}, url: ${JSON.stringify(c.url)} },`).join('\n');
  writeFileSync('../../src/audio/credits.ts', `// Ses kayıtlarının künyesi (Freesound.org; lisanslar sayfalarından doğrulandı). tools/sfx/build.mjs üretir.

export interface SoundCredit {
  title: string;
  user: string;
  license: string;
  url: string;
}

export const SOUND_CREDITS: SoundCredit[] = [
${ts}
];
`);
}
console.log(`\n${Object.keys(manifest).length} ses, ${used.size} kaynak kayıt`);
