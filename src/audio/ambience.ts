// Ortam sesleri (2026-12-19): kameranın baktığı yere göre hafif arka plan döngüleri (gerçek kayıtlar, stereo).
// - Yere yakın bakarken: gündüz esinti ve uzak kuşlar, gece cırcır böcekleri; kışın karlı rüzgâr, Kanyonlar'da kuru çöl rüzgârı;
//   kıyıda dalga (kulağın çevresindeki su payına göre).
// - Yüksekte (izlenen uçak irtifada ya da kamera yüksekte): irtifa rüzgârı.
// - Uzaktan bakarken savaş sürüyorsa: uzak top gürlemesi (son patlama ve flak sayısına göre).
// - Yağarken (2026-12-31, render/rain.ts): damlaların çarptığı yere yakınlığa göre. Kamera uzaklaştıkça ve bulutun üstünde susar;
//   uçağın, hangarın, topun yanında sacda tıpırtı eklenir. Yağmurda kuş ve cırcır böceği susar.
// Döngüler yalnız gerekince yüklenir, bir dakika susan bırakılır (bellek).

import { isWater, groundLevel } from '../sim/terrain';
import { sound, type SoundId } from './sound';
import type { Ear } from './hearing';

type Bed = 'amb_wind_high' | 'amb_day' | 'amb_night' | 'amb_sea' | 'amb_winter' | 'amb_desert' | 'amb_rumble' | 'amb_rain' | 'amb_rain_metal';
const BEDS: Bed[] = ['amb_wind_high', 'amb_day', 'amb_night', 'amb_sea', 'amb_winter', 'amb_desert', 'amb_rumble', 'amb_rain', 'amb_rain_metal'];

const smooth = (a: number, b: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

interface Voice {
  src: AudioBufferSourceNode;
  g: GainNode;
  /** Son duyulduğu an (bağlam saati). */
  last: number;
}

export interface AmbienceEnv {
  /** Güneşin yüksekliği (derece). */
  sunElev: number;
  winter: boolean;
  desert: boolean;
  /** Kulağa gelen yağmur (0..1): yerde ve bitkide, sacda (gameRenderer.ts rainHeard). */
  rain: number;
  metal: number;
}

export class AmbienceBeds {
  private readonly voices = new Map<Bed, Voice>();
  /** Savaşın yoğunluğu: son patlamalar (8 sn'de yarıya iner). */
  private activity = 0;
  private lastT = 0;
  private water = 0;
  private waterAt = -1e9;
  /** Yüklenmesi istenen döngüler (her karede yeniden istenmesin). */
  private readonly asked = new Set<Bed>();

  /** Patlama, flak, çakılma: uzak gürlemenin yoğunluğu. */
  note(weight: number): void {
    this.activity = Math.min(12, this.activity + weight);
  }

  update(ear: Ear, env: AmbienceEnv, listenerAlt: number | null): void {
    const ctx = sound.ctx;
    if (!ctx) return;
    const now = ctx.currentTime;
    const dt = Math.min(1, Math.max(0, now - this.lastT));
    this.lastT = now;
    this.activity *= Math.exp(-dt / 11.5);
    const cd = ear.camDist;
    // Yere yakın görünüm: 1,5 km'ye dek tam, 8 km'de susar
    const ground = 1 - smooth(1500, 8000, cd);
    const day = smooth(-4, 6, env.sunElev);
    // Kulağın çevresindeki su payı (saniyede bir; dokuz nokta)
    if (now - this.waterAt > 1) {
      this.waterAt = now;
      let n = 0;
      const r = 700;
      for (let i = 0; i < 9; i++) {
        const a = (i / 8) * Math.PI * 2;
        const x = ear.pos.x + (i === 8 ? 0 : Math.cos(a) * r);
        const z = ear.pos.z + (i === 8 ? 0 : Math.sin(a) * r);
        if (isWater(x, z)) n++;
      }
      this.water = n / 9;
    }
    // Yükseklik: izlenen uçağın yerden yüksekliği, yoksa kameranın
    const agl = listenerAlt ?? ear.camPos.y - groundLevel(ear.camPos.x, ear.camPos.z);
    const high = smooth(1200, 3500, agl);
    const wet = Math.min(1, env.rain * 1.6);
    const target: Record<Bed, number> = {
      amb_wind_high: 0.32 * high * (listenerAlt !== null ? 1 : 0.6) * (1 - smooth(20000, 40000, cd)),
      amb_day: !env.winter && !env.desert ? 0.3 * ground * day * (1 - high) * (1 - this.water) * (1 - 0.85 * wet) : 0,
      amb_night: !env.winter ? 0.3 * ground * (1 - day) * (1 - high) * (1 - this.water) * (1 - 0.95 * wet) : 0,
      amb_winter: env.winter ? 0.32 * ground * (1 - high) : 0,
      amb_desert: env.desert && !env.winter ? 0.3 * ground * (1 - high) * (0.5 + 0.5 * day) : 0,
      amb_sea: 0.38 * ground * this.water * (1 - high),
      // En sert yağmur yakından yaklaşık -23 LUFS: taksi yapan ve kalkan uçağın altında kalır
      amb_rain: 0.44 * env.rain,
      amb_rain_metal: 0.34 * env.metal,
      amb_rumble: 0.34 * Math.min(1, this.activity / 6) * smooth(2500, 8000, cd) * (1 - smooth(40000, 90000, cd)),
    };
    for (const b of BEDS) {
      const v = target[b];
      let voice = this.voices.get(b);
      if (v > 0.01 && !voice) {
        const smp = sound.sample(b as SoundId);
        if (!smp) {
          if (!this.asked.has(b)) {
            this.asked.add(b);
            void sound.want([b as SoundId]);
          }
          continue;
        }
        const src = ctx.createBufferSource();
        src.buffer = smp.buffer;
        src.loop = true;
        src.loopStart = smp.loopStart;
        src.loopEnd = smp.loopEnd;
        const g = ctx.createGain();
        g.gain.value = 0;
        src.connect(g);
        g.connect(sound.bus('world')!);
        src.start(now, smp.loopStart + Math.random() * (smp.loopEnd - smp.loopStart));
        voice = { src, g, last: now };
        this.voices.set(b, voice);
      }
      if (!voice) continue;
      voice.g.gain.setTargetAtTime(v * sound.baseGain(b as SoundId), now, 1.2);
      if (v > 0.01) voice.last = now;
      else if (now - voice.last > 8) {
        // Sustu: döngüyü durdur, bir dakika daha duymazsak belleği bırak
        voice.src.stop(now + 0.1);
        voice.src.onended = () => voice!.g.disconnect();
        this.voices.delete(b);
        const id = b as SoundId;
        setTimeout(() => {
          if (this.voices.has(b)) return;
          sound.release([id]);
          this.asked.delete(b);
        }, 60000);
      }
    }
  }

  stop(): void {
    const ctx = sound.ctx;
    if (!ctx) return;
    for (const v of this.voices.values()) {
      v.g.gain.setTargetAtTime(0, ctx.currentTime, 0.3);
      v.src.stop(ctx.currentTime + 1.5);
      v.src.onended = () => v.g.disconnect();
    }
    this.voices.clear();
    this.activity = 0;
  }
}
