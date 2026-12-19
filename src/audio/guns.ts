// Silah sesleri (2026-12-19): her silah kendi gerçek atış hızında atar.
// - Aile: kalibreden (tüfek, ağır makineli, 20–23 mm, 30 mm, 37 mm ve üstü). Her ailenin gerçek tek atışlardan bir yakın ve bir uzak
//   bankası var (public/sounds gb_*/gf_*; manifestte atışların yeri `bank`).
// - Seri: atışlar namlu başına gerçek atış hızında (GunSpec.rpm), her namlu kendi evresiyle, hafif düzensiz aralık, perde ve
//   düzeyle bankadan rastgele seçilip bir döngüye dizilir (tarayıcıda, ilk gerektiğinde; önbellekte). Yakın ve uzak döngü aynı
//   zamanlamayla birlikte çalar, uzaklığa göre biri ötekine geçer. Seri bitince yankı kuyruğu.
// - Yavaş atan toplar (saniyede 7 atıştan az: 37 mm, 57 mm, gondoldaki 40 mm): her atış ayrı çalınır.
// Bankalar yüklenmemişse eski seri döngüleri (gun_mg1 …) çalar.

import type { GunSpec } from '../sim/aircraft/specs';
import { sound, type SoundId } from './sound';
import type { Hearing } from './hearing';

export type GunFam = 'mg' | 'hmg' | 'c20' | 'c30' | 'c37';

/** Ailenin varsayılan atış hızı (namlu başına, dakikada): GunSpec.rpm yoksa. */
const DEFAULT_RPM: Record<GunFam, number> = { mg: 1000, hmg: 800, c20: 650, c30: 550, c37: 200 };
/** Seri döngüsünün başvuru düzeyi (iki namlu, ailenin varsayılan hızı; RMS). */
const LOOP_RMS = 0.13;
/** Ailenin karışımdaki düzeyi (bankalar ayrı ayrı düzeylenmiş). */
const FAM_GAIN: Record<GunFam, number> = { mg: 0.62, hmg: 0.72, c20: 0.8, c30: 0.9, c37: 1 };

export function gunFamOf(g: { name: string; caliber: string }): GunFam {
  const m = g.name.match(/(\d+(?:[.,]\d+)?)\s*mm/);
  const mm = m ? Number(m[1].replace(',', '.')) : NaN;
  if (!Number.isNaN(mm)) return mm < 10 ? 'mg' : mm < 16 ? 'hmg' : mm < 26 ? 'c20' : mm < 34 ? 'c30' : 'c37';
  return g.caliber === 'cannon' ? 'c20' : g.caliber === 'heavy' ? 'hmg' : 'mg';
}

/** Silah grubundaki namlu sayısı ("4 × 7,7 mm …"). */
export const barrelsOf = (g: GunSpec): number => g.count ?? Number(g.name.match(/^(\d+) ×/)?.[1] ?? 1);
export const rpmOf = (g: GunSpec, fam = gunFamOf(g)): number => g.rpm ?? DEFAULT_RPM[fam];

const NEAR: Record<GunFam, SoundId> = { mg: 'gb_mg', hmg: 'gb_hmg', c20: 'gb_c20', c30: 'gb_c30', c37: 'gb_c37' };
const FAR: Record<GunFam, SoundId> = { mg: 'gf_mg', hmg: 'gf_hmg', c20: 'gf_c20', c30: 'gf_c30', c37: 'gf_c37' };
const TAIL: Record<GunFam, SoundId> = { mg: 'gt_mg', hmg: 'gt_mg', c20: 'gt_can', c30: 'gt_can', c37: 'gt_can' };
const OLD_TAIL: Record<GunFam, SoundId> = { mg: 'tail_mg', hmg: 'tail_mg', c20: 'tail_can', c30: 'tail_can', c37: 'tail_can' };

/** Eski seri döngüsü (bankalar yoksa). */
function oldLoop(fam: GunFam, n: number): { id: SoundId; gain: number } {
  switch (fam) {
    case 'mg': return n >= 3 ? { id: 'gun_mg4', gain: Math.sqrt(n / 4) } : { id: 'gun_mg1', gain: Math.sqrt(n) };
    case 'hmg': return n >= 2 ? { id: 'gun_hmg4', gain: Math.sqrt(n / 4) } : { id: 'gun_hmg1', gain: 1 };
    case 'c20': return n >= 3 ? { id: 'gun_c20x4', gain: Math.sqrt(n / 4) } : n === 2 ? { id: 'gun_c20x2', gain: 1 } : { id: 'gun_c20x1', gain: 1 };
    default: return { id: 'gun_c30x2', gain: Math.sqrt(n / 2) };
  }
}

// ---------------------------------------------------------------- seri döngüsü üretimi

interface Synth {
  near: AudioBuffer;
  far: AudioBuffer | null;
  /** Döngüdeki atış başları (s): ses bir atışın başından açılır. */
  onsets: number[];
}
const cache = new Map<string, Synth>();
const CACHE_MAX = 24;

/** Bankadan tek atış dilimleri (kanal 0). */
function slices(id: SoundId): Float32Array[] | null {
  const s = sound.sample(id);
  if (!s?.bank?.length) return null;
  const d = s.buffer.getChannelData(0);
  const sr = s.buffer.sampleRate;
  return s.bank.map((b) => d.subarray(Math.round(b.start * sr), Math.min(d.length, Math.round((b.start + b.len) * sr))));
}

/** Basit tohumlu rastgele (aynı imza her seferinde aynı döngü). */
function rng(seed: number): () => number {
  let s = (seed % 2147483646) + 1;
  return () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
}

/**
 * count namlu, namlu başına rpm: len saniyelik dikişsiz döngü. Her namlunun aralığı döngüye tam sığar (ritim dikişte bozulmaz),
 * namlular arasında ±%3 hız farkı ve kendi evresi, atış başına ±%4 düzensizlik, ±%4 perde ve düzey farkı.
 */
function mixLoop(bank: Float32Array[], count: number, rpm: number, sr: number, len: number, seed: number, onsets: number[] | null, level: number): Float32Array {
  const L = Math.round(len * sr);
  const y = new Float32Array(L);
  const rnd = rng(seed);
  for (let b = 0; b < count; b++) {
    const iv = 60 / (rpm * (1 + (rnd() - 0.5) * 0.06));
    const n = Math.max(1, Math.round(len / iv));
    const step = len / n;
    const phase = rnd() * step;
    for (let k = 0; k < n; k++) {
      const t = phase + k * step + (rnd() - 0.5) * 0.08 * step;
      onsets?.push(((t % len) + len) % len);
      const x = bank[Math.floor(rnd() * bank.length)];
      const r = 0.96 + rnd() * 0.08;
      const g = (0.85 + rnd() * 0.25) * level;
      const o = Math.round(t * sr);
      const m = Math.floor((x.length - 1) / r);
      for (let i = 0; i < m; i++) {
        const p = i * r;
        const j = Math.floor(p);
        const f = p - j;
        const idx = (((o + i) % L) + L) % L;
        y[idx] += (x[j] * (1 - f) + x[j + 1] * f) * g;
      }
    }
  }
  let peak = 0;
  for (let i = 0; i < L; i++) peak = Math.max(peak, Math.abs(y[i]));
  if (peak > 0.95) for (let i = 0; i < L; i++) y[i] = 0.95 * Math.tanh(y[i] / 0.95);
  return y;
}

function synth(fam: GunFam, count: number, rpm: number): Synth | null {
  const key = `${fam}|${count}|${Math.round(rpm)}`;
  const hit = cache.get(key);
  if (hit) {
    cache.delete(key);
    cache.set(key, hit);
    return hit;
  }
  const ctx = sound.ctx;
  const near = slices(NEAR[fam]);
  if (!ctx || !near) return null;
  const far = slices(FAR[fam]);
  const sr = ctx.sampleRate;
  // Düzey: ailenin iki namlusu kendi varsayılan hızında atarken döngü LOOP_RMS olsun; daha çok namlu ve daha hızlı atış doğal
  // toplamla gürleşir (namlu sayısı iki katına çıkınca +3 dB)
  const scale = (bank: Float32Array[]): number => {
    let s = 0;
    let n = 0;
    for (const x of bank) {
      for (let i = 0; i < x.length; i++) s += x[i] * x[i];
      n += x.length;
    }
    const overlap = ((2 * DEFAULT_RPM[fam]) / 60) * (n / bank.length / sr);
    return LOOP_RMS / (Math.sqrt((s / Math.max(1, n)) * overlap) || 1);
  };
  // Döngü 2,4 sn: tekrar duyulmasın diye ne kısa ne de bellekte ağır (yakın + uzak ~0,9 MB)
  const len = 2.4;
  const seed = count * 7919 + Math.round(rpm) * 31 + fam.length;
  const onsets: number[] = [];
  const mk = (pcm: Float32Array): AudioBuffer => {
    const b = ctx.createBuffer(1, pcm.length, sr);
    b.getChannelData(0).set(pcm);
    return b;
  };
  const s: Synth = {
    near: mk(mixLoop(near, count, rpm, sr, len, seed, onsets, scale(near))),
    far: far ? mk(mixLoop(far, count, rpm, sr, len, seed, null, scale(far))) : null,
    onsets: onsets.sort((a, b) => a - b),
  };
  cache.set(key, s);
  if (cache.size > CACHE_MAX) cache.delete(cache.keys().next().value!);
  return s;
}

/** Ailenin yeni kayıtları. */
export const gunIds = (fam: GunFam): SoundId[] => [NEAR[fam], FAR[fam], TAIL[fam]];

/** Ailenin yeni bankası yüklü mü. */
export const gunReady = (fam: GunFam): boolean => !!sound.sample(NEAR[fam]);

/** Bu seri şimdi çalınabilir mi (yavaş top hep; seri yeni bankayla ya da eski döngüyle). */
export const gunPlayable = (fam: GunFam, count: number, rpm: number): boolean =>
  count * rpm < 420 || gunReady(fam) || !!sound.sample(oldLoop(fam, count).id);

/** Bankaların yüklenmesini iste (aile ilk duyulduğunda); yeni kayıtlar listede yoksa eski seri döngüleri. */
export function wantGuns(fam: GunFam): void {
  if (sound.known(NEAR[fam])) void sound.want(gunIds(fam));
  else void sound.want([...new Set([oldLoop(fam, 1).id, oldLoop(fam, 2).id, oldLoop(fam, 4).id, OLD_TAIL[fam]])]);
}

/**
 * Seri döngüsünü önceden hazırla (tür ilk görüldüğünde, ateş açmadan): ilk seride kare takılmasın. Banka yüklenmediyse false
 * (sonra yeniden denenir).
 */
export function prewarmGun(fam: GunFam, count: number, rpm: number): boolean {
  if (count * rpm < 420) return true;
  if (!sound.sample(NEAR[fam])) return !sound.known(NEAR[fam]);
  return !!synth(fam, count, rpm);
}

/** Tek atış (orta uçaksavar mevzisi): ailenin yakın ya da uzak bankasından; banka yoksa false. */
export function gunShot(fam: GunFam, h: Hearing, when: number, gain = 1, rate = 1): boolean {
  const id = smooth(300, 1800, h.dist) > 0.5 && sound.sample(FAR[fam]) ? FAR[fam] : NEAR[fam];
  if (!sound.sample(id)?.bank) return false;
  sound.play(id, 'world', {
    slice: true, gain: h.gain * gain * FAM_GAIN[fam], rate: rate * (0.97 + Math.random() * 0.06),
    lowpass: h.lowpass, pan: h.pan, reverb: h.reverb, when,
  });
  return true;
}

// ---------------------------------------------------------------- ses

const smooth = (a: number, b: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

/** Bir uçağın (ya da mevzinin) bir silah ailesinin serisi. */
export class GunVoice {
  seen = 0;
  h: Hearing;
  private readonly out: GainNode;
  private readonly lp: BiquadFilterNode;
  private readonly pan: StereoPannerNode | null;
  private readonly send: GainNode | null;
  private near: { src: AudioBufferSourceNode; g: GainNode } | null = null;
  private far: { src: AudioBufferSourceNode; g: GainNode } | null = null;
  /** Yavaş topta sıradaki atışın zamanı (bağlam saati). */
  private next = 0;
  private readonly slow: boolean;
  private alive = true;
  private readonly level: number;
  /** Sesin açıldığı an (bağlam saati; uzaktaki seri gecikmeyle başlar). */
  private readonly begin: number;

  /** Seri imzası: namlu sayısı ya da hız değişince (bir silahın mermisi bitti) ses yeniden kurulur. */
  get sig(): string {
    return `${this.count}|${Math.round(this.rpm)}`;
  }

  constructor(private readonly ctx: BaseAudioContext, readonly fam: GunFam, private readonly count: number, private readonly rpm: number, h: Hearing) {
    this.h = h;
    const now = ctx.currentTime;
    this.out = ctx.createGain();
    this.out.gain.value = 0;
    this.lp = ctx.createBiquadFilter();
    this.lp.type = 'lowpass';
    this.lp.Q.value = 0.4;
    this.lp.frequency.value = h.lowpass;
    this.pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
    this.lp.connect(this.out);
    const dest = sound.bus('world')!;
    if (this.pan) {
      this.pan.pan.value = h.pan;
      this.out.connect(this.pan);
      this.pan.connect(dest);
    } else this.out.connect(dest);
    this.send = sound.reverbIn ? ctx.createGain() : null;
    if (this.send) {
      this.send.gain.value = h.reverb * 0.6;
      this.out.connect(this.send);
      this.send.connect(sound.reverbIn!);
    }
    this.slow = count * rpm < 420;
    const start = now + h.delay;
    let lvl = FAM_GAIN[fam];
    if (this.slow) {
      this.next = start;
    } else {
      const s = synth(fam, count, rpm);
      if (s) {
        // Bir atışın başından aç: ilk atış yarıda kalmasın
        const at = s.onsets.length ? Math.max(0, s.onsets[Math.floor(Math.random() * s.onsets.length)] - 0.002) : 0;
        this.near = this.layer(s.near, start, at);
        if (s.far) this.far = this.layer(s.far, start, at);
      } else {
        // Bankalar yok: eski seri döngüsü
        const o = oldLoop(fam, count);
        const smp = sound.sample(o.id);
        if (smp) {
          const src = ctx.createBufferSource();
          src.buffer = smp.buffer;
          src.loop = true;
          src.loopStart = smp.loopStart;
          src.loopEnd = smp.loopEnd;
          const g = ctx.createGain();
          src.connect(g);
          g.connect(this.lp);
          src.start(start, smp.loopStart + Math.random() * (smp.loopEnd - smp.loopStart));
          this.near = { src, g };
          lvl = 0.85 * o.gain * sound.baseGain(o.id);
        }
      }
    }
    this.level = lvl;
    this.begin = start + 0.006;
    this.out.gain.setValueAtTime(0, now);
    this.out.gain.setValueAtTime(0, start);
    this.out.gain.linearRampToValueAtTime(this.level * h.gain, start + 0.006);
  }

  private layer(buf: AudioBuffer, start: number, at: number): { src: AudioBufferSourceNode; g: GainNode } {
    const src = this.ctx.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    const g = this.ctx.createGain();
    src.connect(g);
    g.connect(this.lp);
    src.start(start, at);
    return { src, g };
  }

  get playable(): boolean {
    return this.slow || !!this.near;
  }

  update(h: Hearing, gain = 1): void {
    if (!this.alive) return;
    this.h = h;
    const t = this.ctx.currentTime;
    // Yakın katman kameraya 300 m'den yakınken, uzak katman 1,8 km'den uzakta tam
    const wf = this.far ? smooth(300, 1800, h.dist) : 0;
    this.near?.g.gain.setTargetAtTime(this.far ? Math.cos(wf * Math.PI / 2) : 1, t, 0.05);
    this.far?.g.gain.setTargetAtTime(Math.sin(wf * Math.PI / 2), t, 0.05);
    // Gecikmeli açılış sürerken düzeye dokunma (açılış rampası kurulu)
    if (t >= this.begin) this.out.gain.setTargetAtTime(this.level * h.gain * gain, t, 0.04);
    this.lp.frequency.setTargetAtTime(h.lowpass, t, 0.08);
    this.pan?.pan.setTargetAtTime(h.pan, t, 0.06);
    this.send?.gain.setTargetAtTime(h.reverb * 0.6, t, 0.1);
    if (this.slow) this.schedule(h);
  }

  /** Yavaş top: önümüzdeki 0,15 sn'deki atışları kur. */
  private schedule(h: Hearing): void {
    const now = this.ctx.currentTime;
    const iv = 60 / (this.rpm * this.count);
    while (this.next < now + h.delay + 0.15) {
      const at = Math.max(this.next, now);
      const wf = smooth(300, 1800, h.dist);
      const id = wf > 0.5 && sound.sample(FAR[this.fam]) ? FAR[this.fam] : NEAR[this.fam];
      const ok = sound.playSlice(id, this.lp, { when: at, rate: 0.96 + Math.random() * 0.08, gain: 0.85 + Math.random() * 0.25 });
      if (!ok) {
        // Banka yok: orta uçaksavar kaydı, biraz pes (eski 50 mm sesi)
        sound.play('aa_pom', 'world', { gain: h.gain * 1.1, rate: 0.84 + Math.random() * 0.05, lowpass: h.lowpass, pan: h.pan, reverb: h.reverb, when: at });
      }
      this.next += iv * (0.95 + Math.random() * 0.1);
    }
  }

  /** Seri bitti: hızla kısılır, yankı kuyruğu çalar. */
  stop(tail = true): void {
    if (!this.alive) return;
    this.alive = false;
    const h = this.h;
    const end = this.ctx.currentTime + (this.slow ? 0 : h.delay);
    this.out.gain.cancelScheduledValues(end);
    this.out.gain.setTargetAtTime(0, end, this.slow ? 0.3 : 0.02);
    const stopAt = end + (this.slow ? 1.6 : 0.2);
    this.near?.src.stop(stopAt);
    this.far?.src.stop(stopAt);
    const fin = this.near?.src ?? null;
    const cleanup = (): void => {
      this.out.disconnect();
      this.pan?.disconnect();
      this.send?.disconnect();
    };
    if (fin) fin.onended = cleanup;
    else if (this.ctx.createConstantSource) {
      // Yavaş top: bağlam saatiyle bekle (video kaydında ses gerçek zamandan yavaş üretilir; setTimeout erken keserdi)
      const timer = this.ctx.createConstantSource();
      timer.offset.value = 0;
      timer.connect(this.out);
      timer.onended = () => {
        timer.disconnect();
        cleanup();
      };
      timer.start();
      timer.stop(stopAt);
    } else setTimeout(cleanup, (stopAt - this.ctx.currentTime) * 1000 + 50);
    if (tail && !this.slow) {
      const id = sound.sample(TAIL[this.fam]) ? TAIL[this.fam] : OLD_TAIL[this.fam];
      sound.play(id, 'world', { gain: h.gain * (this.fam === 'mg' ? 0.8 : 1), lowpass: h.lowpass, pan: h.pan, reverb: h.reverb, when: end });
    }
  }
}
