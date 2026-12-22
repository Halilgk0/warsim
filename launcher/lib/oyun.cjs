'use strict';
// Oyun dosyaları (2026-12-22): sitenin derlemesindeki liste (dist/launcher/manifest.json; tools/launcher/vite.ts) diske indirilir,
// sonraki açılışlarda yalnız değişen dosyalar iner. Diskteki her dosyanın özeti dosyalar.json'da; oyun yalnız tam inmiş sürümle
// açılır (sürüm yarıda kalırsa eski dosyalar yerinde kalır, eksikler bir sonraki denemede iner).
//
// Sıra: önce index.html dışındaki dosyalar, en son index.html (adı içeriğe göre değişen paket dosyaları yeni adla iner, eski sayfa
// eski paketi bulmaya devam eder). Sunucudaki dosya listedeki özetle uyuşmazsa (yayın sürerken) dosya atlanır, sonra yeniden denenir.
//
// İndirme durdurulabilir (pause: süren istekler kesilir, inmiş dosyalar kalır; devam edince yalnız kalanlar iner) ve hızı
// sınırlanabilir (setLimit; bütün istekler tek kovadan pay alır). İlerleme ve hız saniyede dört kez bildirilir.
// Sitenin sunucusu (Cloudflare) dosyanın bir parçasını vermiyor (Range isteğine bütün dosya döner): durdurunca o an inmekte olan
// dosyalar atılır, devam edince baştan iner. Durmuş ilerleme yalnız tamamlanan dosyaları sayar (devam edince geri kaymasın).

const fs = require('node:fs');
const fsp = require('node:fs/promises');
const path = require('node:path');
const crypto = require('node:crypto');

// Aynı anda inen dosya: binlerce küçük dosyada (ses, görsel) süreyi istek gecikmesi belirler; HTTP/2 tek bağlantıda taşır.
// Canlı sitede 6 ile 140 MB ~90 sn sürdü, 16 ile ~45 sn.
const PARALLEL = 16;
const RETRIES = 3;
/** Bu kadar süre hiç veri gelmezse istek kesilir ve yeniden denenir (hız sınırının beklemesi sayılmaz). */
const IDLE_MS = 30000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** Hız sınırında veri bu boyda dilimlerle sayılır: ilerleme ve hız göstergesi düzgün aksın (ağdan gelen parça 1 MB'ı bulabiliyor). */
const SLICE = 64 * 1024;

/** Hız sınırı: jeton kovası. Bütün indirmeler sırayla pay alır; kova en çok çeyrek saniyelik veri biriktirir. */
class Limiter {
  constructor() {
    this.rate = 0;
    this.tokens = 0;
    this.last = performance.now();
    this.chain = Promise.resolve();
    /** flush() sırada bekleyenleri bırakır */
    this.gen = 0;
    this.wake = null;
  }

  /** @param {number} rate bayt/sn; 0 sınırsız. Bekleyenler hemen bırakılır, yeni sınır şimdiden geçerli. */
  set(rate) {
    this.rate = Math.max(0, rate || 0);
    this.flush();
  }

  /** Sırada bekleyen bütün payları bırak (durdurunca, sınır değişince). */
  flush() {
    this.gen++;
    this.tokens = 0;
    this.last = performance.now();
    if (this.wake) this.wake();
  }

  take(n) {
    if (!this.rate) return Promise.resolve();
    const gen = this.gen;
    const p = this.chain.then(async () => {
      if (!this.rate || gen !== this.gen) return;
      const now = performance.now();
      this.tokens = Math.min(this.rate / 4, this.tokens + ((now - this.last) / 1000) * this.rate);
      this.last = now;
      this.tokens -= n;
      if (this.tokens < 0) {
        await new Promise((resolve) => {
          const t = setTimeout(resolve, (-this.tokens / this.rate) * 1000);
          this.wake = () => {
            clearTimeout(t);
            resolve();
          };
        });
        this.wake = null;
      }
    });
    this.chain = p;
    return p;
  }
}

class GameFiles {
  /**
   * @param {string} dir oyun klasörü (%LOCALAPPDATA%\WarSimBox\oyun)
   * @param {string} origin sitenin kökü (https://warsimbox.com)
   * @param {(url: string, signal?: AbortSignal) => Promise<Response>} fetch ağdan indirme (Electron net.fetch, özel protokol atlanır)
   * @param {(line: string) => void} log
   */
  constructor(dir, origin, fetch, log) {
    this.dir = dir;
    this.origin = origin;
    this.fetch = fetch;
    this.log = log;
    /** @type {Map<string, string>} diskte doğrulanmış dosyalar: yol → özet */
    this.have = new Map();
    /** Diskteki tam sürüm (manifest.version) ya da null */
    this.version = null;
    this.built = null;
    this.busy = false;
    this.cancelled = false;
    this.limiter = new Limiter();
    /** Süren sürümün ilk denemedeki boyutu: durdurup sürdürünce ilerleme kaldığı yerden görünsün */
    this.session = null;
    /** @type {Set<AbortController>} süren istekler (durdurunca kesilir) */
    this.inflight = new Set();
    this.load();
  }

  get indexFile() {
    return path.join(this.dir, 'dosyalar.json');
  }

  load() {
    try {
      const j = JSON.parse(fs.readFileSync(this.indexFile, 'utf8'));
      this.have = new Map(Object.entries(j.files || {}));
      this.version = j.version || null;
      this.built = j.built || null;
    } catch {
      this.have = new Map();
      this.version = null;
    }
  }

  async save() {
    const j = { version: this.version, built: this.built, files: Object.fromEntries(this.have) };
    const tmp = this.indexFile + '.tmp';
    await fsp.mkdir(this.dir, { recursive: true });
    await fsp.writeFile(tmp, JSON.stringify(j));
    await fsp.rename(tmp, this.indexFile);
  }

  /** Oyun diskten açılabilir mi (bir sürüm tam indi). */
  get ready() {
    return !!this.version && this.have.has('index.html');
  }

  /** Hız sınırı (bayt/sn; 0 sınırsız). İndirme sürerken de geçerli olur. */
  setLimit(rate) {
    this.limiter.set(rate);
  }

  /** Süren indirmeyi durdur: istekler kesilir, inmiş dosyalar kayıtta kalır. update() false döner. */
  pause() {
    if (!this.busy) return;
    this.cancelled = true;
    for (const ac of this.inflight) ac.abort();
    this.limiter.flush();
  }

  /** Diskteki dosyanın yolu; listede yoksa null. Yol göreli ve '/' ayraçlı (ör. assets/index-x.js). */
  localPath(rel) {
    if (!this.ready || !this.have.has(rel)) return null;
    const p = path.join(this.dir, 'dosyalar', ...rel.split('/'));
    return p.startsWith(path.join(this.dir, 'dosyalar') + path.sep) ? p : null;
  }

  /** Sitedeki liste; yoksa (site henüz launcher listesini yayınlamadı) null, bağlantı yoksa hata. */
  async remote() {
    const res = await this.fetch(`${this.origin}/launcher/manifest.json?t=${Date.now()}`);
    if (res.status === 404) return null;
    if (!res.ok) throw new Error(`liste ${res.status}`);
    const m = await res.json();
    if (m.v !== 1 || !Array.isArray(m.files)) throw new Error('liste biçimi');
    return m;
  }

  /** Listeye göre inecek dosyalar. Hızlı denetim: kayıttaki özet ve diskteki boyut (tam denetim verify). */
  plan(m) {
    const need = [];
    for (const [rel, size, hash] of m.files) {
      if (this.have.get(rel) === hash) {
        const p = path.join(this.dir, 'dosyalar', ...rel.split('/'));
        try {
          if (fs.statSync(p).size === size) continue;
        } catch {
          /* dosya silinmiş */
        }
        this.have.delete(rel);
      }
      need.push({ rel, size, hash });
    }
    // index.html en sona
    need.sort((a, b) => (a.rel === 'index.html') - (b.rel === 'index.html'));
    return need;
  }

  /**
   * Listedeki eksik ve değişen dosyaları indir. onProgress({ done, total, bytes, totalBytes, rate, eta }): bytes inen veri (yarım
   * dosyalar dahil), rate bayt/sn (yumuşatılmış), eta kalan saniye ya da null.
   * Tamamı inerse sürüm yazılır ve listede olmayan eski dosyalar silinir. Durdurulursa false döner.
   */
  async update(m, onProgress) {
    if (this.busy) return false;
    this.busy = true;
    this.cancelled = false;
    let ticker = null;
    try {
      const need = this.plan(m);
      const needBytes = need.reduce((s, f) => s + f.size, 0);
      // Aynı sürüm durdurulup sürdürülüyorsa ilerleme kaldığı yerden görünür (sıfırdan değil)
      const prev = this.session && this.session.version === m.version ? this.session : null;
      const totalBytes = prev ? Math.max(prev.totalBytes, needBytes) : needBytes;
      const total = prev ? Math.max(prev.total, need.length) : need.length;
      const st = { done: total - need.length, total, bytes: totalBytes - needBytes, totalBytes, rate: 0, eta: null };
      this.session = { version: m.version, totalBytes, total };
      onProgress({ ...st });
      if (need.length) this.log(`güncelleme: ${need.length} dosya, ${(needBytes / 1048576).toFixed(1)} MB (${m.version})`);
      // Hız: 250 ms'lik ölçümlerin üstel ortalaması (~1 sn'lik pencere; sınır değişince çabuk otursun)
      let lastBytes = st.bytes;
      let lastT = performance.now();
      ticker = setInterval(() => {
        // Durdurulunca yarım dosyalar düşülürken ölçme (son bildirim aşağıda, yalnız tamamlananlarla)
        if (this.cancelled) return;
        const now = performance.now();
        const inst = ((st.bytes - lastBytes) * 1000) / Math.max(1, now - lastT);
        lastBytes = st.bytes;
        lastT = now;
        st.rate = st.rate ? st.rate * 0.75 + inst * 0.25 : inst;
        st.eta = st.rate > 1024 ? Math.max(0, (st.totalBytes - st.bytes) / st.rate) : null;
        onProgress({ ...st });
      }, 250);
      const failed = [];
      const index = need.filter((f) => f.rel === 'index.html');
      // Büyükler önce: sona tek başına inen büyük dosya kalmasın, küçükler aradaki boşluğu doldurur
      const rest = need.filter((f) => f.rel !== 'index.html').sort((x, y) => y.size - x.size);
      let lastSave = Date.now();
      const runList = async (list) => {
        let i = 0;
        const worker = async () => {
          while (i < list.length && !this.cancelled) {
            const f = list[i++];
            const ok = await this.download(f, st);
            if (ok) this.have.set(f.rel, f.hash);
            else if (!this.cancelled) failed.push(f.rel);
            if (ok) st.done++;
            if (Date.now() - lastSave > 3000) {
              lastSave = Date.now();
              await this.save().catch(() => {});
            }
          }
        };
        await Promise.all(Array.from({ length: Math.min(PARALLEL, list.length) }, worker));
      };
      await runList(rest);
      // Sayfa yalnız öbür her şey indiyse yenilenir
      if (!failed.length && !this.cancelled) await runList(index);
      if (this.cancelled) {
        onProgress({ ...st, rate: 0, eta: null });
        await this.save().catch(() => {});
        this.log(`indirme durduruldu (${st.done}/${st.total} dosya)`);
        return false;
      }
      if (failed.length) {
        await this.save().catch(() => {});
        this.log(`inemeyen ${failed.length} dosya: ${failed.slice(0, 5).join(', ')}`);
        throw new Error(`inemeyen ${failed.length} dosya`);
      }
      this.version = m.version;
      this.built = m.built;
      this.session = null;
      await this.prune(m);
      await this.save();
      return true;
    } finally {
      clearInterval(ticker);
      this.busy = false;
    }
  }

  /** Bir dosyayı indir: veri parça parça okunur (ilerleme ve hız sınırı için), özet tutarsa diske yazılır. */
  async download(f, st) {
    const url = `${this.origin}/${f.rel.split('/').map(encodeURIComponent).join('/')}?v=${f.hash}`;
    const dest = path.join(this.dir, 'dosyalar', ...f.rel.split('/'));
    for (let attempt = 0; attempt < RETRIES && !this.cancelled; attempt++) {
      const ac = new AbortController();
      this.inflight.add(ac);
      let idle = null;
      const arm = () => {
        clearTimeout(idle);
        idle = setTimeout(() => ac.abort(), IDLE_MS);
      };
      let got = 0;
      try {
        arm();
        const res = await this.fetch(url, ac.signal);
        if (!res.ok) throw new Error(`${res.status}`);
        const hash = crypto.createHash('sha256');
        const parts = [];
        const reader = res.body.getReader();
        for (;;) {
          arm();
          const { done, value } = await reader.read();
          clearTimeout(idle);
          if (done) break;
          hash.update(value);
          parts.push(value);
          // Veri sınırın izin verdiği hızda sayılır: gösterilen hız sınırla aynı olur (ağ, başta tampon kadar önden alır)
          for (let o = 0; o < value.length; o += SLICE) {
            const k = Math.min(SLICE, value.length - o);
            if (this.limiter.rate) await this.limiter.take(k);
            if (this.cancelled) throw new Error('durduruldu');
            got += k;
            st.bytes += k;
          }
        }
        if (hash.digest('hex').slice(0, 20) !== f.hash) throw new Error('özet uyuşmuyor');
        await fsp.mkdir(path.dirname(dest), { recursive: true });
        await fsp.writeFile(dest + '.part', Buffer.concat(parts));
        await fsp.rename(dest + '.part', dest);
        return true;
      } catch (e) {
        // Yarım kalan dosyanın verisi sayılmaz
        st.bytes -= got;
        if (this.cancelled) return false;
        if (attempt === RETRIES - 1) this.log(`indirilemedi ${f.rel}: ${e.message}`);
        await sleep(600 * (attempt + 1));
      } finally {
        clearTimeout(idle);
        this.inflight.delete(ac);
      }
    }
    return false;
  }

  /** Listede olmayan eski dosyaları sil (eski paketler, kalkan görseller). */
  async prune(m) {
    const keep = new Set(m.files.map((f) => f[0]));
    let n = 0;
    for (const rel of [...this.have.keys()]) {
      if (keep.has(rel)) continue;
      this.have.delete(rel);
      await fsp.rm(path.join(this.dir, 'dosyalar', ...rel.split('/')), { force: true }).catch(() => {});
      n++;
    }
    if (n) this.log(`eski ${n} dosya silindi`);
  }

  /** Bütün dosyaları yeniden özetle; bozuk ve eksik olanlar kayıttan düşer (sonraki güncelleme indirir). */
  async verify(onProgress) {
    const entries = [...this.have.entries()];
    let bad = 0;
    for (let i = 0; i < entries.length; i++) {
      const [rel, hash] = entries[i];
      const p = path.join(this.dir, 'dosyalar', ...rel.split('/'));
      try {
        const buf = await fsp.readFile(p);
        if (crypto.createHash('sha256').update(buf).digest('hex').slice(0, 20) !== hash) throw new Error('bozuk');
      } catch {
        this.have.delete(rel);
        bad++;
      }
      if (i % 40 === 0) onProgress({ done: i, total: entries.length });
    }
    if (bad) {
      this.version = null;
      await this.save();
    }
    this.log(`doğrulama: ${entries.length} dosya, ${bad} bozuk ya da eksik`);
    return bad;
  }

  /** Diskteki oyunun boyutu (bayt). */
  async size() {
    let total = 0;
    for (const rel of this.have.keys()) {
      try {
        total += (await fsp.stat(path.join(this.dir, 'dosyalar', ...rel.split('/')))).size;
      } catch {
        /* yok */
      }
    }
    return total;
  }
}

module.exports = { GameFiles };
