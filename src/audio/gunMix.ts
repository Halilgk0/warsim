// Silah serisi döngüsünün saf hesabı (guns.ts): hem işçide (gunMixWorker.ts, telefonda kare takılmasın) hem ana iş parçacığında
// (video kaydı: tekrarlanabilir olsun; işçi açılamazsa) aynı işlev, aynı sonuç.

/** İşe giden: bir bankanın kanal verisi ve atışların yeri (örnek). */
export interface MixBank { data: Float32Array; cuts: Int32Array }

export interface MixJob {
  key: string;
  near: MixBank;
  far: MixBank | null;
  count: number;
  rpm: number;
  /** Düzey başvurusu: ailenin varsayılan hızı (iki namlu bu hızda atarken döngü `rms` olsun). */
  refRpm: number;
  rms: number;
  sr: number;
  len: number;
  seed: number;
}

export interface MixDone { key: string; sr: number; near: Float32Array; far: Float32Array | null; onsets: number[] }

/** Basit tohumlu rastgele (aynı imza her seferinde aynı döngü). */
export function rng(seed: number): () => number {
  let s = (seed % 2147483646) + 1;
  return () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
}

/** Atış perdesinin üç hâli (±%3,5): her atış bir kez yeniden örneklenir, döngüye yalnız toplanır. */
const RATES = [0.965, 1, 1.035];

function resample(x: Float32Array, r: number): Float32Array {
  if (r === 1) return x;
  const m = Math.floor((x.length - 1) / r);
  const y = new Float32Array(m);
  for (let i = 0; i < m; i++) {
    const p = i * r;
    const j = p | 0;
    const f = p - j;
    y[i] = x[j] * (1 - f) + x[j + 1] * f;
  }
  return y;
}

export function slicesOf(b: MixBank): Float32Array[] {
  const out: Float32Array[] = [];
  for (let i = 0; i + 1 < b.cuts.length; i += 2) {
    const a = Math.max(0, b.cuts[i]);
    const e = Math.min(b.data.length, a + b.cuts[i + 1]);
    if (e - a > 8) out.push(b.data.subarray(a, e));
  }
  return out;
}

/**
 * Bankanın düzey çarpanı: ailenin iki namlusu kendi varsayılan hızında atarken döngü `rms` olsun; daha çok namlu ve daha hızlı
 * atış doğal toplamla gürleşir (namlu sayısı iki katına çıkınca +3 dB).
 */
export function levelOf(bank: Float32Array[], refRpm: number, rms: number, sr: number): number {
  let s = 0;
  let n = 0;
  for (const x of bank) {
    for (let i = 0; i < x.length; i++) s += x[i] * x[i];
    n += x.length;
  }
  if (!n) return 1;
  const overlap = ((2 * refRpm) / 60) * (n / bank.length / sr);
  return rms / (Math.sqrt((s / n) * overlap) || 1);
}

/**
 * count namlu, namlu başına rpm: len saniyelik dikişsiz döngü. Her namlunun aralığı döngüye tam sığar (ritim dikişte bozulmaz),
 * namlular arasında ±%3 hız farkı ve kendi evresi, atış başına ±%4 düzensizlik, üç perde ve ±%12 düzey farkı.
 */
export function mixLoop(bank: Float32Array[], count: number, rpm: number, sr: number, len: number, seed: number, onsets: number[] | null, level: number): Float32Array {
  const L = Math.round(len * sr);
  const y = new Float32Array(L);
  if (!bank.length) return y;
  const rnd = rng(seed);
  const vs = bank.map((x) => RATES.map((r) => resample(x, r)));
  for (let b = 0; b < count; b++) {
    const iv = 60 / (rpm * (1 + (rnd() - 0.5) * 0.06));
    const n = Math.max(1, Math.round(len / iv));
    const step = len / n;
    const phase = rnd() * step;
    for (let k = 0; k < n; k++) {
      const t = phase + k * step + (rnd() - 0.5) * 0.08 * step;
      const v = vs[Math.floor(rnd() * vs.length)];
      const x = v[Math.floor(rnd() * v.length)];
      const g = (0.85 + rnd() * 0.25) * level;
      const o = ((Math.round(t * sr) % L) + L) % L;
      onsets?.push(o / sr);
      const m = Math.min(x.length, L);
      const a = Math.min(m, L - o);
      for (let i = 0; i < a; i++) y[o + i] += x[i] * g;
      for (let i = a; i < m; i++) y[o + i - L] += x[i] * g;
    }
  }
  // Çok namlulu yoğun seride tepe: yumuşak kırpma (yalnız gerekirse)
  let peak = 0;
  for (let i = 0; i < L; i++) {
    const q = y[i] < 0 ? -y[i] : y[i];
    if (q > peak) peak = q;
  }
  if (peak > 0.95) for (let i = 0; i < L; i++) y[i] = 0.95 * Math.tanh(y[i] / 0.95);
  return y;
}

/** İşin tamamı (işçi ve ana iş parçacığı aynı yolu kullanır). */
export function runMix(j: MixJob): MixDone {
  const near = slicesOf(j.near);
  const onsets: number[] = [];
  const n = mixLoop(near, j.count, j.rpm, j.sr, j.len, j.seed, onsets, levelOf(near, j.refRpm, j.rms, j.sr));
  let f: Float32Array | null = null;
  if (j.far) {
    const far = slicesOf(j.far);
    if (far.length) f = mixLoop(far, j.count, j.rpm, j.sr, j.len, j.seed, null, levelOf(far, j.refRpm, j.rms, j.sr));
  }
  return { key: j.key, sr: j.sr, near: n, far: f, onsets: onsets.sort((a, b) => a - b) };
}
