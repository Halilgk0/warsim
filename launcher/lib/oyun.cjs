'use strict';
// Oyun dosyaları (2026-12-22): sitenin derlemesindeki liste (dist/launcher/manifest.json; tools/launcher/vite.ts) diske indirilir,
// sonraki açılışlarda yalnız değişen dosyalar iner. Diskteki her dosyanın özeti dosyalar.json'da; oyun yalnız tam inmiş sürümle
// açılır (sürüm yarıda kalırsa eski dosyalar yerinde kalır, eksikler bir sonraki denemede iner).
//
// Sıra: önce index.html dışındaki dosyalar, en son index.html (adı içeriğe göre değişen paket dosyaları yeni adla iner, eski sayfa
// eski paketi bulmaya devam eder). Sunucudaki dosya listedeki özetle uyuşmazsa (yayın sürerken) dosya atlanır, sonra yeniden denenir.

const fs = require('node:fs');
const fsp = require('node:fs/promises');
const path = require('node:path');
const crypto = require('node:crypto');

// Aynı anda inen dosya: binlerce küçük dosyada (ses, görsel) süreyi istek gecikmesi belirler; HTTP/2 tek bağlantıda taşır.
// Canlı sitede 6 ile 140 MB ~90 sn sürdü.
const PARALLEL = 16;
const RETRIES = 3;

class GameFiles {
  /**
   * @param {string} dir oyun klasörü (%LOCALAPPDATA%\WarSimBox\oyun)
   * @param {string} origin sitenin kökü (https://warsimbox.com)
   * @param {(url: string) => Promise<Response>} fetch ağdan indirme (Electron net.fetch, özel protokol atlanır)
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
   * Listedeki eksik ve değişen dosyaları indir. onProgress({ done, total, bytes, totalBytes }).
   * Tamamı inerse sürüm yazılır ve listede olmayan eski dosyalar silinir.
   */
  async update(m, onProgress) {
    if (this.busy) return false;
    this.busy = true;
    this.cancelled = false;
    try {
      const need = this.plan(m);
      const totalBytes = need.reduce((s, f) => s + f.size, 0);
      const st = { done: 0, total: need.length, bytes: 0, totalBytes };
      onProgress({ ...st });
      if (need.length) this.log(`güncelleme: ${need.length} dosya, ${(totalBytes / 1048576).toFixed(1)} MB (${m.version})`);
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
            const ok = await this.download(f);
            if (ok) {
              this.have.set(f.rel, f.hash);
              st.bytes += f.size;
            } else failed.push(f.rel);
            st.done++;
            onProgress({ ...st });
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
        await this.save().catch(() => {});
        return false;
      }
      if (failed.length) {
        await this.save().catch(() => {});
        this.log(`inemeyen ${failed.length} dosya: ${failed.slice(0, 5).join(', ')}`);
        throw new Error(`inemeyen ${failed.length} dosya`);
      }
      this.version = m.version;
      this.built = m.built;
      await this.prune(m);
      await this.save();
      return true;
    } finally {
      this.busy = false;
    }
  }

  async download(f) {
    const url = `${this.origin}/${f.rel.split('/').map(encodeURIComponent).join('/')}?v=${f.hash}`;
    const dest = path.join(this.dir, 'dosyalar', ...f.rel.split('/'));
    for (let attempt = 0; attempt < RETRIES && !this.cancelled; attempt++) {
      try {
        const res = await this.fetch(url);
        if (!res.ok) throw new Error(`${res.status}`);
        const buf = Buffer.from(await res.arrayBuffer());
        const h = crypto.createHash('sha256').update(buf).digest('hex').slice(0, 20);
        if (h !== f.hash) throw new Error('özet uyuşmuyor');
        await fsp.mkdir(path.dirname(dest), { recursive: true });
        await fsp.writeFile(dest + '.part', buf);
        await fsp.rename(dest + '.part', dest);
        return true;
      } catch (e) {
        if (attempt === RETRIES - 1) this.log(`indirilemedi ${f.rel}: ${e.message}`);
        await new Promise((r) => setTimeout(r, 600 * (attempt + 1)));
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
