// Noel Baba'nın kızağının sesi (2026-12-19, kullanıcının tarifi; yalnız yerel, git'te `noel-ucak` dalı):
// - Sekiz geyik koşar: her geyik kendi adımıyla ve kendi yerinden duyulur (tek bir toynak döngüsü değil). Adım döngüsü kızağın uçuş
//   animasyonuyla aynı (1 sn, geyik evreleri tools/blender/noel.py OFFS); her adımda dört toynak (dörtnal: arka sol, arka sağ, ön sağ,
//   ön sol; ön ayağın ilk vuruşu en güçlü). Kullanıcı (12-19 akşam): toynaklar betona basan at gibi değil, biraz uzaktan gelen tok
//   "güm güm" bir at koşusu gibi: vuruşlar toprakta, tizi kesik ve pes (ses bankası, tools/sfx), yankı payı yüksek.
// - Çeşitlilik (kullanıcı: "çeşitlilik kat"): her geyiğin kendi ağırlığı (perde, düzey), kendi adım düzeni (vuruş aralıkları ±15 ms),
//   kendi çıngırak takımı (büyük ya da küçük), perdesi ve sıklığı. Çiftin iki geyiği birbirine yakın basar (animasyonda 70 ms, seste
//   25–45 ms): çift ağır bir "güm-güm" olur, dört çiftin adımları arasında kısa bir boşluk kalır, koşunun dalgası duyulur. Adımdan adıma
//   güç dalgalanır; arada bir vuruş hafif kalır ya da toynak kayar (hemen ardından hafif ikinci vuruş).
// - Noel Baba ara sıra doğal hızında "ho ho ho" der (beş çeşit), seyrek "Ho ho ho, Merry Christmas!"; bazen hemen ardından bir kez daha.
// Kulak savaş sesleriyle aynı (hearing.ts): kızak ekranın ortasındaysa duyulur. Hızlandırılmış zamanda (2×'ten çok) susar.

import * as THREE from 'three';
import type { Aircraft } from '../sim/aircraft/aircraft';
import { sound, type SoundId } from './sound';
import { h0, type Ear, type Hearing } from './hearing';

/** Uçuş animasyonunun bir adımı (sn; render/santa.ts 'ucus'). */
const STRIDE = 1;
/** Geyiklerin adım evresi (noel.py OFFS; sıra: çift çift önden arkaya değil, kızağa en yakın çiftten başlar, sol önce). */
const OFFS = [0.0, 0.07, 0.19, 0.26, 0.37, 0.44, 0.56, 0.63];
/** Geyiklerin toynak düzlemindeki yeri (model ekseni: +z burun, +x sol, +y yukarı; noel.py PAIR_*). */
const DEER = [0, 1, 2, 3].flatMap((k) => [1, -1].map((s) => new THREE.Vector3(s * 0.55, -0.95 + 0.18 * k, [-1.7, 0.85, 3.4, 5.95][k])));
/** Noel Baba'nın yeri (kızakta). */
const SANTA_AT = new THREE.Vector3(0, 0.6, -5.4);
/** Bir adımdaki dört toynak vuruşu (adımın kesri) ve düzeyi: arka toynaklar hafif, ön ayağın ilk vuruşu en güçlü. */
const BEATS: [number, number][] = [[0, 0.62], [0.09, 0.72], [0.21, 1], [0.29, 0.86]];
/** Sıradaki ho ho ho (sn): ilk duyuluşta ve sonra arada; bu olasılıkla birkaç saniye sonra bir kez daha. */
const HO_FIRST = [4, 9];
const HO_GAP = [24, 50];
const HO_AGAIN = 0.18;
/** "Ho ho ho, Merry Christmas!" payı. */
const HO_MC = 0.2;

const _w = new THREE.Vector3();
const _l = new THREE.Vector3();
const rnd = (a: number, b: number): number => a + Math.random() * (b - a);

/** Bir geyiğin ses zinciri: süzgeç → düzey → sağ-sol (+ yankı); toynak ve çıngırak dilimleri buraya çalar. */
class DeerVoice {
  readonly lp: BiquadFilterNode;
  private readonly out: GainNode;
  private readonly pan: StereoPannerNode | null;
  private readonly send: GainNode | null;
  /** Sıradaki adımın başı (bağlam saati). */
  next = 0;
  /** Toynak perdesi: ağır geyik pes basar. */
  readonly hoof = rnd(0.86, 0.98);
  /** Düzeyi: ağır (pes) geyik daha gür. */
  readonly weight = 0.8 + (0.98 - this.hoof) * 2.5 + rnd(-0.05, 0.05);
  /** Kendi adım düzeni: vuruş aralıkları ve düzeyleri biraz farklı. */
  readonly gait: [number, number][] = BEATS.map(([f, g], k) => [k === 0 ? 0 : f + rnd(-0.015, 0.015), g * rnd(0.9, 1.1)]);
  /** Taşıdığı çıngırak takımı, perdesi ve sıklığı (adım başına). */
  readonly bellId: SoundId = Math.random() < 0.5 ? 'sleigh_bell' : 'sleigh_jingle';
  readonly bell = rnd(0.92, 1.1);
  readonly bellChance = rnd(0.15, 0.4);
  /** Adımdan adıma dalgalanan güç. */
  energy = 1;

  constructor(private readonly ctx: BaseAudioContext) {
    this.lp = ctx.createBiquadFilter();
    this.lp.type = 'lowpass';
    this.lp.Q.value = 0.4;
    this.out = ctx.createGain();
    this.out.gain.value = 0;
    this.pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
    this.lp.connect(this.out);
    const dest = sound.bus('world')!;
    if (this.pan) {
      this.out.connect(this.pan);
      this.pan.connect(dest);
    } else this.out.connect(dest);
    this.send = sound.reverbIn ? ctx.createGain() : null;
    if (this.send) {
      this.send.gain.value = 0;
      this.out.connect(this.send);
      this.send.connect(sound.reverbIn!);
    }
  }

  set(h: Hearing): void {
    const t = this.ctx.currentTime;
    this.out.gain.setTargetAtTime(h.gain, t, 0.08);
    this.lp.frequency.setTargetAtTime(h.lowpass, t, 0.1);
    this.pan?.pan.setTargetAtTime(h.pan, t, 0.08);
    // Biraz uzaktan gelsin: yankı payı kulağın verdiğinden yüksek
    this.send?.gain.setTargetAtTime(h.reverb * 0.7 + 0.1, t, 0.2);
  }

  stop(): void {
    const t = this.ctx.currentTime;
    this.out.gain.setTargetAtTime(0, t, 0.1);
    // Kuyruklar bitsin: bağlam saatiyle bekle (video kaydında ses gerçek zamandan yavaş üretilir)
    const timer = this.ctx.createConstantSource();
    timer.offset.value = 0;
    timer.connect(this.out);
    timer.onended = () => {
      timer.disconnect();
      this.out.disconnect();
      this.pan?.disconnect();
      this.send?.disconnect();
    };
    timer.start();
    timer.stop(t + 1.5);
  }
}

export class SleighSound {
  private deer: DeerVoice[] = [];
  private santaId = -1;
  private hoAt = 0;
  private asked = -1e9;

  /** Her ses karesinde (~30 Hz): kızak yoksa, duyulmuyorsa ya da hızlandırılmış zamanda susar. */
  update(ac: Aircraft | null, ear: Ear, timeScale: number): void {
    const ctx = sound.ctx;
    const h = ac && ctx && timeScale <= 2 ? ear.hear(ac.pos, h0(), 1.5) : null;
    if (!ac || !ctx || !h) {
      this.stop();
      return;
    }
    const now = ctx.currentTime;
    if (!sound.sample('hoof')) {
      if (now - this.asked > 5) {
        this.asked = now;
        void sound.want(['hoof', 'sleigh_bell', 'sleigh_jingle', 'hohoho', 'hohoho_mc']);
      }
      return;
    }
    if (this.santaId !== ac.id) {
      this.stop();
      this.santaId = ac.id;
      // Geyikler aynı adım saatinde, kendi evrelerinde (animasyondaki gibi); çiftin ikincisi eşinin 25–45 ms önünde
      const t0 = now + 0.05;
      this.deer = DEER.map((_, i) => {
        const d = new DeerVoice(ctx);
        const off = i % 2 === 0 ? OFFS[i] : OFFS[i - 1] + rnd(0.025, 0.045);
        d.next = t0 + ((1 - off) % 1) * STRIDE;
        return d;
      });
      this.hoAt = now + rnd(HO_FIRST[0], HO_FIRST[1]);
    }
    const stride = STRIDE / Math.max(0.25, timeScale);
    _l.crossVectors(ac.upv, ac.fwd);
    const hd = h0();
    this.deer.forEach((d, i) => {
      const p = DEER[i];
      _w.copy(ac.pos).addScaledVector(_l, p.x).addScaledVector(ac.upv, p.y).addScaledVector(ac.fwd, p.z);
      const dh = ear.hear(_w, hd, 1.5);
      if (!dh) return;
      d.set(dh);
      // Önümüzdeki 0,25 sn'nin adımları (gecikme: ses kulağa ses hızıyla gelir)
      // Kare takıldıysa kaçan adımlar atlanır (birikip bir anda çalmasın)
      if (d.next + dh.delay < now - 0.1) d.next = now - dh.delay;
      while (d.next + dh.delay < now + 0.25) {
        const at = Math.max(d.next + dh.delay, now);
        d.energy = Math.min(1.12, Math.max(0.82, d.energy + rnd(-0.08, 0.08)));
        // Arada bir adımın bir vuruşu hafif kalır (toynak yumuşak yere basar)
        const soft = Math.random() < 0.06 ? Math.floor(Math.random() * 4) : -1;
        d.gait.forEach(([f, g], k) => {
          const when = at + f * stride + rnd(-0.006, 0.006);
          const gain = g * d.weight * d.energy * rnd(0.85, 1.08) * (k === soft ? 0.35 : 1);
          sound.playSlice('hoof', d.lp, { when, rate: d.hoof * rnd(0.96, 1.04), gain });
          // Toynak kayar: hemen ardından hafif ikinci vuruş
          if (Math.random() < 0.03) {
            sound.playSlice('hoof', d.lp, { when: when + rnd(0.035, 0.06), rate: d.hoof * rnd(1, 1.08), gain: gain * 0.3 });
          }
        });
        if (Math.random() < d.bellChance) {
          const bw = at + d.gait[2][0] * stride + rnd(0, 0.03);
          sound.playSlice(d.bellId, d.lp, { when: bw, rate: d.bell * rnd(0.98, 1.02), gain: rnd(0.2, 0.38) });
          // Bazen çıngırak adımın arka vuruşunda da sallanır
          if (Math.random() < 0.25) {
            sound.playSlice(d.bellId, d.lp, { when: at + rnd(0, 0.02), rate: d.bell * rnd(0.98, 1.02), gain: rnd(0.1, 0.22) });
          }
        }
        d.next += stride * rnd(0.98, 1.02);
      }
    });
    // Noel Baba ara sıra, doğal hızında; bazen hemen ardından bir kez daha
    if (now >= this.hoAt) {
      this.hoAt = now + (Math.random() < HO_AGAIN ? rnd(3.5, 6) : rnd(HO_GAP[0], HO_GAP[1]));
      _w.copy(ac.pos).addScaledVector(_l, SANTA_AT.x).addScaledVector(ac.upv, SANTA_AT.y).addScaledVector(ac.fwd, SANTA_AT.z);
      const sh = ear.hear(_w, h0(), 1.5);
      if (sh) {
        sound.play(Math.random() < HO_MC ? 'hohoho_mc' : 'hohoho', 'world', {
          gain: Math.min(1, sh.gain * 1.1), rate: rnd(0.95, 1.02), lowpass: sh.lowpass, pan: sh.pan,
          reverb: sh.reverb + 0.05, when: now + sh.delay, important: true,
        });
      }
    }
  }

  stop(): void {
    for (const d of this.deer) d.stop();
    this.deer = [];
    this.santaId = -1;
  }
}
