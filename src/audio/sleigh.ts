// Noel Baba'nın kızağının sesi (2026-12-19, kullanıcının tarifi; yalnız yerel, git'te `noel-ucak` dalı):
// - Sekiz geyik sert toprakta koşar gibi: her geyik kendi adımıyla ve kendi yerinden duyulur (tek bir toynak döngüsü değil). Adım
//   döngüsü kızağın uçuş animasyonuyla aynı (1 sn, geyik evreleri tools/blender/noel.py OFFS); her adımda dört toynak (dörtnal:
//   arka sağ, arka sol, ön sağ, ön sol), her vuruş toynak bankasından rastgele, hafif perde, düzey ve zaman farkıyla. Geyikler atlardan
//   hafif: perde biraz yukarıda.
// - Koşumlarındaki çıngıraklar adımla arada bir şıngırdar (biraz; her geyiğin çıngırağı kendi perdesinde).
// - Noel Baba ara sıra yavaş, boğuk ve kısık "ho ho ho" der (kayıt yavaşlatılır ve tizi kısılır).
// Kulak savaş sesleriyle aynı (hearing.ts): kızak ekranın ortasındaysa duyulur. Hızlandırılmış zamanda (2×'ten çok) susar.

import * as THREE from 'three';
import type { Aircraft } from '../sim/aircraft/aircraft';
import { sound } from './sound';
import { h0, type Ear, type Hearing } from './hearing';

/** Uçuş animasyonunun bir adımı (sn; render/santa.ts 'ucus'). */
const STRIDE = 1;
/** Geyiklerin adım evresi (noel.py OFFS; sıra: çift çift önden arkaya değil, kızağa en yakın çiftten başlar, sol önce). */
const OFFS = [0.0, 0.07, 0.19, 0.26, 0.37, 0.44, 0.56, 0.63];
/** Geyiklerin toynak düzlemindeki yeri (model ekseni: +z burun, +x sol, +y yukarı; noel.py PAIR_*). */
const DEER = [0, 1, 2, 3].flatMap((k) => [1, -1].map((s) => new THREE.Vector3(s * 0.55, -0.95 + 0.18 * k, [-1.7, 0.85, 3.4, 5.95][k])));
/** Noel Baba'nın yeri (kızakta). */
const SANTA_AT = new THREE.Vector3(0, 0.6, -5.4);
/** Bir adımdaki dört toynak vuruşu (adımın kesri) ve düzeyi: arka toynaklar biraz hafif. */
const BEATS: [number, number][] = [[0, 0.8], [0.09, 0.85], [0.21, 1], [0.29, 0.95]];
/** Çıngırak: adımın ön toynak vuruşunda, bu olasılıkla. */
const BELL_CHANCE = 0.45;
/** Sıradaki ho ho ho (sn): ilk duyuluşta ve sonra arada. */
const HO_FIRST = [5, 10];
const HO_GAP = [28, 55];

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
  /** Bu geyiğin çıngırak perdesi. */
  readonly bell = rnd(0.94, 1.08);
  /** Bu geyiğin toynak perdesi (geyikler atlardan hafif). */
  readonly hoof = rnd(1.08, 1.2);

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
    this.send?.gain.setTargetAtTime(h.reverb * 0.6, t, 0.2);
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
        void sound.want(['hoof', 'sleigh_bell', 'hohoho']);
      }
      return;
    }
    if (this.santaId !== ac.id) {
      this.stop();
      this.santaId = ac.id;
      // Geyikler aynı adım saatinde, kendi evrelerinde (animasyondaki gibi)
      const t0 = now + 0.05;
      this.deer = DEER.map((_, i) => {
        const d = new DeerVoice(ctx);
        d.next = t0 + ((1 - OFFS[i]) % 1) * STRIDE;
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
        for (const [f, g] of BEATS) {
          const when = at + f * stride + rnd(-0.008, 0.008);
          sound.playSlice('hoof', d.lp, { when, rate: d.hoof * rnd(0.96, 1.04), gain: g * rnd(0.8, 1.1) });
        }
        if (Math.random() < BELL_CHANCE) {
          sound.playSlice('sleigh_bell', d.lp, { when: at + BEATS[2][0] * stride + rnd(0, 0.03), rate: d.bell * rnd(0.98, 1.02), gain: rnd(0.25, 0.45) });
        }
        d.next += stride * rnd(0.98, 1.02);
      }
    });
    // Noel Baba ara sıra: yavaş, boğuk ve kısık
    if (now >= this.hoAt) {
      this.hoAt = now + rnd(HO_GAP[0], HO_GAP[1]);
      _w.copy(ac.pos).addScaledVector(_l, SANTA_AT.x).addScaledVector(ac.upv, SANTA_AT.y).addScaledVector(ac.fwd, SANTA_AT.z);
      const sh = ear.hear(_w, h0(), 1.5);
      if (sh) {
        sound.play('hohoho', 'world', {
          gain: Math.min(1, sh.gain * 1.1), rate: rnd(0.86, 0.9), lowpass: Math.min(sh.lowpass, 2300), pan: sh.pan,
          reverb: sh.reverb + 0.1, when: now + sh.delay, important: true,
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
