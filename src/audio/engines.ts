// Motor sesleri (2026-12-19): motor ailesine göre gerçek kayıt döngüleri.
// - Aile motor adından: İngiliz/ABD/Sovyet V-12 (Merlin, Allison, Klimov…), Alman ters V-12 (DB, Jumo), büyük yıldız (R-2800,
//   BMW 801, ASh-82…), küçük yıldız (R-1820, Sakae, Mercury…), merkezkaç jet (Derwent, Nene, VK-1…), ilk eksenel jet (Jumo 004,
//   BMW 003), eksenel jet (J47, Avon…), ikinci kuşak eksenel jet (J57, J65; derinden gürler, 2026-12-26).
// - Ailenin iki katmanı: rölanti/düşük güç ve tam güç; gaza göre biri ötekine geçer, devir perdeyi de biraz kaydırır.
// - Çok motorlu pervaneli: motorlar tam eş devirde dönmez; ikinci bir kopya hafif farklı devirle çalar, kulağa gelen dalgalı
//   uğultu (en yakın iki uçakta). Dört motorlu ağır bombardıman için ayrı uğultu kaydı (varsa).
// - Yön: jet arkasından gürler (boğuk, gür), önünden ince ve kısık; pervaneli yandan biraz gür, arkadan boğuk.
// - İzlenen uçakta hava akımı (hızla artar).
// - Art yakıcı (2026-12-25): yandıkça üstüne binen ayrı bir gürleme (gerçek F-4 kalkışından); arkadan çok gür, önden kısık. Kuru
//   motorun belirgin üstüne çıkar (~9 dB). İkinci kuşağın motoru bu yüzden kısık: kuru < art yakıcı < füze ve top, aralarında
//   ~8 ve ~12 dB kalır. Eskiden art yakıcı tavanda çalıyordu, füzeye yükselecek yer kalmıyordu.
//   Ayrı bir ateşleme sesi yok (2026-12-26, kullanıcı: "hızlı ve patlama gibi"): gürleme alevle birlikte iki saniyede kabarır, sönerken
//   bir saniyede çekilir.
// Yeni kayıtlar yüklenmemişse eski dört döngüye (eng_inline …) düşer.

import * as THREE from 'three';
import type { Aircraft } from '../sim/aircraft/aircraft';
import type { AircraftSpec } from '../sim/aircraft/specs';
import { sound, type Sample, type SoundId } from './sound';
import type { Ear, Hearing } from './hearing';

export type EngFam = 'merlin' | 'db' | 'radial_big' | 'radial_small' | 'jet_cf' | 'jet_ax0' | 'jet_ax' | 'jet_ab';

export function engineFamOf(s: AircraftSpec): EngFam {
  const n = s.engine.name;
  if (s.engine.kind === 'jet') {
    if (/Jumo 004|BMW 003|RD-10|RD-20|Ne-20/.test(n)) return 'jet_ax0';
    if (/Derwent|Nene|Goblin|J33|J42|J48|VK-1/.test(n)) return 'jet_cf';
    if (/J57|J65/.test(n)) return 'jet_ab';
    return 'jet_ax';
  }
  if (s.engine.kind === 'inline') return /Daimler|DB \d|Jumo 21|Ha-40/.test(n) ? 'db' : 'merlin';
  return /R-2800|BMW 801|ASh-82|R-2600|R-3350|Centaurus|Hercules|Kasei|Homare|Ha-45|NK9H|Ha-10[249]|Ha-112|M-88|Ha-5/.test(n) ? 'radial_big' : 'radial_small';
}

const LO: Record<EngFam, SoundId> = {
  merlin: 'eng_merlin_lo', db: 'eng_db_lo', radial_big: 'eng_rbig_lo', radial_small: 'eng_rsmall_lo', jet_cf: 'eng_jcf_lo', jet_ax0: 'eng_jax0_lo', jet_ax: 'eng_jax_lo', jet_ab: 'eng_jab_lo',
};
const HI: Record<EngFam, SoundId> = {
  merlin: 'eng_merlin_hi', db: 'eng_db_hi', radial_big: 'eng_rbig_hi', radial_small: 'eng_rsmall_hi', jet_cf: 'eng_jcf_hi', jet_ax0: 'eng_jax0_hi', jet_ax: 'eng_jax_hi', jet_ab: 'eng_jab_hi',
};
/** Eski döngü (yeni kayıtlar yoksa): eskisi gibi çok motorlu pervaneliye dört motorlu kaydı. */
const legacyOf = (s: AircraftSpec): SoundId =>
  s.engine.kind === 'jet' ? 'eng_jet' : s.engines > 1 ? 'eng_bomber' : s.engine.kind === 'radial' ? 'eng_radial' : 'eng_inline';

/** Uçağın yeni motor kayıtları. */
export function engineIds(s: AircraftSpec): SoundId[] {
  const f = engineFamOf(s);
  const ids: SoundId[] = [LO[f], HI[f]];
  if (s.engine.kind !== 'jet' && s.engines >= 3) ids.push('eng_bomber4');
  if (s.engine.abKn) ids.push('eng_ab', 'fly_ab');
  return ids;
}

/** Kayıtları iste (tür ilk duyulduğunda); yeni kayıtlar listede yoksa eskisi. */
export function wantEngine(s: AircraftSpec): void {
  const ids = engineIds(s);
  void sound.want(ids.filter((id) => sound.known(id)).length ? ids : [legacyOf(s)]);
}

/** Yeni kayıtlar hazır mı (eski döngüyle kurulmuş ses yenisiyle değiştirilir). */
export function engineReady(s: AircraftSpec): boolean {
  return s.engine.kind !== 'jet' && s.engines >= 3 ? !!sound.sample('eng_bomber4') : !!sound.sample(HI[engineFamOf(s)]);
}

/** Bu uçağın sesi kurulabilir mi (yeni ya da eski bir kayıt yüklü). */
export function engineAvailable(s: AircraftSpec): boolean {
  return engineReady(s) || !!sound.sample(legacyOf(s));
}

const clamp = (v: number, a: number, b: number): number => Math.min(b, Math.max(a, v));
const _vel = new THREE.Vector3();

/** Sürekli çalan döngü: süzgeç, düzey, sağ-sol, yankı gönderimi. */
export class LoopVoice {
  readonly src: AudioBufferSourceNode;
  readonly out: GainNode;
  readonly lp: BiquadFilterNode;
  private readonly pan: StereoPannerNode | null;
  private readonly send: GainNode | null;
  alive = true;
  private fadeIn: number;

  constructor(protected readonly ctx: BaseAudioContext, smp: Sample, dest: AudioNode, reverb: AudioNode | null, send: number, fadeIn = 0.15, when = 0) {
    this.src = ctx.createBufferSource();
    this.src.buffer = smp.buffer;
    this.src.loop = true;
    this.src.loopStart = smp.loopStart;
    this.src.loopEnd = smp.loopEnd;
    this.lp = ctx.createBiquadFilter();
    this.lp.type = 'lowpass';
    this.lp.Q.value = 0.4;
    this.out = ctx.createGain();
    this.out.gain.value = 0;
    this.pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
    this.src.connect(this.lp);
    this.lp.connect(this.out);
    if (this.pan) {
      this.out.connect(this.pan);
      this.pan.connect(dest);
    } else this.out.connect(dest);
    this.send = reverb ? ctx.createGain() : null;
    if (this.send && reverb) {
      this.send.gain.value = send;
      this.out.connect(this.send);
      this.send.connect(reverb);
    }
    // Aynı kayıttan iki ses aynı evrede çalmasın: döngünün rastgele bir yerinden başla
    this.src.start(Math.max(when, ctx.currentTime), smp.loopStart + Math.random() * (smp.loopEnd - smp.loopStart));
    this.fadeIn = fadeIn;
  }

  set(h: Hearing, gain: number, rate: number, lpMul = 1): void {
    const t = this.ctx.currentTime;
    this.out.gain.setTargetAtTime(h.gain * gain, t, this.fadeIn);
    this.fadeIn = 0.08;
    this.lp.frequency.setTargetAtTime(Math.max(300, h.lowpass * lpMul), t, 0.1);
    this.src.playbackRate.setTargetAtTime(rate, t, 0.12);
    if (this.pan) this.pan.pan.setTargetAtTime(h.pan, t, 0.08);
    this.send?.gain.setTargetAtTime(h.reverb * 0.5, t, 0.2);
  }

  stop(release = 0.12): void {
    if (!this.alive) return;
    this.alive = false;
    const t = this.ctx.currentTime;
    this.out.gain.cancelScheduledValues(t);
    this.out.gain.setTargetAtTime(0, t, release);
    this.src.stop(t + release * 6);
    // Bağlam saatine göre (video kaydında ses gerçek zamandan yavaş üretilir)
    this.src.onended = () => {
      this.out.disconnect();
      this.pan?.disconnect();
      this.send?.disconnect();
    };
  }
}

/** Bir uçağın motor sesi (ve Ju 87 B'de dalış sireni). */
export class EngineVoice {
  private readonly lo: LoopVoice | null;
  private readonly hi: LoopVoice;
  /** Çok motorlu pervanelide hafif farklı devirdeki ikinci motor kümesi (dalgalı uğultu). */
  private beat: LoopVoice | null = null;
  private siren: LoopVoice | null = null;
  /** Art yakıcının gürlemesi (yalnız yanarken). */
  private ab: LoopVoice | null = null;
  /** Art yakıcı yanıyor (füze atışında motorun ne kadar geri çekileceği; battle.ts). */
  lit: boolean;
  private readonly level: number;
  private readonly baseRate: number;
  private readonly jet: boolean;
  /** İkinci kümenin devir farkı (uçağa özgü, %0,6–1,6). */
  private readonly detune: number;
  /**
   * Uçağa özgü devir (±%2) ve tını (tiz süzgeci ×0,88–1,08) farkı: motorlar hiç aynı devirde dönmez; aynı tipten bir kol tek kaydın
   * kopyaları gibi değil, birbirine karışan ayrı motorlar gibi duyulur (kullanıcı: "çeşitlilik kat", 2026-12-19).
   */
  private readonly tune: number;
  private readonly tone: number;
  private readonly layered: boolean;
  /** Ana döngünün kaydı (dalgalı uğultu kopyası da bundan). */
  private readonly main: Sample;
  /** Eski döngüyle kuruldu (yeni kayıtlar inince değiştirilir). */
  readonly fallback: boolean;
  /**
   * Yakın geçiş kaydı çalarken motor döngüsü kısılır: kayıt başlayınca (duckFrom) 1,5 sn'de, duckUntil'e dek (eskiden geçiş
   * planlanır planlanmaz kısılıyordu; kayıt 1-2 sn sonra başladığı için arada motor sesi kesiliyordu).
   */
  duckFrom = 0;
  duckUntil = 0;
  /** Yerde düşük güçte (1): motor kısık ve kalın döner; gaz açılınca ve havada 0. Geçişler yumuşak (sesin saatiyle). */
  private idle: number;
  private idleAt: number;

  /** engineAvailable(spec) doğruysa kurulur. */
  constructor(private readonly ctx: BaseAudioContext, readonly ac: Aircraft) {
    const s = ac.spec;
    const fam = engineFamOf(s);
    this.jet = s.engine.kind === 'jet';
    this.lit = (ac.engine.flame ?? 0) > 0.04;
    const dest = sound.bed!;
    const rev = sound.reverbIn;
    const heavy = !this.jet && s.engines >= 3 ? sound.sample('eng_bomber4') : null;
    const hiS = heavy ?? sound.sample(HI[fam]);
    const loS = heavy ? null : sound.sample(LO[fam]);
    this.layered = !!hiS && !!loS;
    this.fallback = !hiS;
    this.main = hiS ?? sound.sample(legacyOf(s)) ?? sound.sample('eng_inline')!;
    this.hi = new LoopVoice(ctx, this.main, dest, rev, 0.18);
    this.lo = loS ? new LoopVoice(ctx, loS, dest, rev, 0.18) : null;
    // Eski döngüler tek ya da dört motorlu: iki motorlu uçakta motorlar daha küçük, devri biraz yüksek
    this.baseRate = !hiS && !this.jet && s.engines === 2 ? 1.06 : 1;
    // Yeni jet kayıtları eskisinden koyu (gürleme): aynı gürlük için jet +1,5 dB
    this.level = this.jet ? (fam === 'jet_ab' ? 0.56 : 1.05) * Math.sqrt(s.engines) : s.engines > 1 ? 0.75 * Math.pow(s.engines, 0.4) : 0.85;
    this.detune = 0.006 + ((ac.id * 2654435761) % 1000) / 1000 * 0.01;
    this.tune = 0.98 + (((ac.id * 40503 + 977) % 1009) / 1009) * 0.04;
    this.tone = 0.88 + (((ac.id * 69069 + 331) % 997) / 997) * 0.2;
    this.idle = ac.onGround ? 1 : 0;
    this.idleAt = ctx.currentTime;
    if (s.id === 'ju87b') {
      const sm = sound.sample('stuka');
      if (sm) this.siren = new LoopVoice(ctx, sm, dest, rev, 0.2);
    }
  }

  /** Dalgalı uğultu kopyası (yalnız en yakın çok motorlu uçaklarda; düğüm sayısı az kalsın). */
  setBeat(on: boolean): void {
    if (on && !this.beat && !this.jet && this.ac.spec.engines > 1) {
      this.beat = new LoopVoice(this.ctx, this.main, sound.bed!, sound.reverbIn, 0.15, 0.4);
    } else if (!on && this.beat) {
      this.beat.stop(0.3);
      this.beat = null;
    }
  }

  update(h: Hearing, ear: Ear): void {
    const ac = this.ac;
    const spool = clamp(ac.engine.spool, 0, 1);
    const dead = ac.damage.engines.every((x) => x >= 1) || ac.totalFuel <= 0 || ac.carbCut > 0;
    // Hasarlı motor tekler (ara ara düşer)
    const worst = Math.max(...ac.damage.engines);
    const sputter = worst > 0.4 && Math.random() < worst * 0.15 ? 0.35 : 1;
    const now = this.ctx.currentTime;
    const duck = now < this.duckFrom || now >= this.duckUntil ? 1 : 1 - 0.8 * Math.min(1, (now - this.duckFrom) / 1.5);
    const boost = ac.engine.wep ? 1.15 : 1;
    // Yön: c = 1 kulak önde, −1 arkada
    const c = ear.facing(ac.pos, ac.fwd);
    let dir: number;
    let lpMul: number;
    if (this.jet) {
      dir = 0.7 + 0.25 * (1 - c) + 0.15 * Math.max(0, -c);
      lpMul = c >= 0 ? 1 : 1 - 0.45 * -c;
    } else {
      dir = 0.9 + 0.15 * (1 - Math.abs(c));
      lpMul = 1 - 0.25 * Math.max(0, -c);
    }
    // Taksi ve pist başı: kayıtlar uçuş gücünde, rölantideki motor onun yarısı kadar gür ve kalın sesli
    const idle = ac.onGround ? 1 - clamp((spool - 0.35) / 0.4, 0, 1) : 0;
    this.idle += (idle - this.idle) * (1 - Math.exp((this.idleAt - now) / 0.6));
    this.idleAt = now;
    const lvl = dead ? 0 : this.level * (this.layered ? 0.75 + 0.25 * spool : 0.55 + 0.45 * spool) * (1 - 0.5 * this.idle) * boost * sputter * duck * dir;
    // Katmanlı ailede güç katmanlarla duyulur, perde az kayar; tek döngüde perde gazla daha çok kayar
    const rpm = this.jet
      ? (this.layered ? 0.9 + 0.15 * spool : 0.8 + 0.3 * spool)
      : (this.layered ? 0.96 + 0.06 * spool : 0.9 + 0.16 * spool) + (ac.engine.wep ? 0.03 : 0);
    const dop = ear.doppler(ac.pos, ac.velocity(_vel));
    const rate = this.baseRate * this.tune * rpm * dop * (1 - (this.jet ? 0.12 : 0.26) * this.idle);
    lpMul *= this.tone;
    if (this.lo) {
      // Eşit güçte geçiş: düşük gazda rölanti katmanı, yükseldikçe tam güç
      const k = clamp((spool - 0.25) / 0.6, 0, 1);
      this.lo.set(h, lvl * Math.cos(k * Math.PI / 2), rate, lpMul);
      this.hi.set(h, lvl * Math.sin(k * Math.PI / 2 + 0.15), rate, lpMul);
    } else this.hi.set(h, lvl, rate, lpMul);
    if (this.beat) this.beat.set(h, lvl * 0.7, rate * (1 + this.detune), lpMul * 0.9);
    this.burner(h, duck, c, dop);
    if (this.siren) {
      // Dalışa geçince açılır, hızlandıkça yükselir ve tizleşir (pervane rüzgârıyla dönen siren)
      const diving = ac.fwd.y < -0.5 ? clamp((ac.speed - 60) / 70, 0, 1) : 0;
      this.siren.set(h, 0.8 * diving * duck, clamp(0.45 + (ac.speed - 60) / 160, 0.5, 1.3) * dop);
    }
  }

  /** Art yakıcı katmanı: alevin gücüyle açılır, sönünce kısılıp kapanır. c: 1 kulak önde, −1 arkada. */
  private burner(h: Hearing, duck: number, c: number, dop: number): void {
    const fl = this.ac.engine.flame ?? 0;
    if (fl <= 0.01) {
      this.ab?.stop(0.4);
      this.ab = null;
      return;
    }
    if (!this.ab) {
      const smp = sound.sample('eng_ab');
      if (!smp) return;
      this.ab = new LoopVoice(this.ctx, smp, sound.bed!, sound.reverbIn, 0.25, 0.2);
    }
    // Düzey alev büyüdükçe dB olarak düzgün yükselir: başta motorun altında, iki saniyede 9-10 dB üstünde (ani dolunca patlama gibiydi)
    const sw = Math.min(1, fl / 0.2) * Math.pow(10, (-13 * (1 - fl)) / 20);
    // Gürleme egzozun arkasına ve yanına yayılır; önden kısık ve boğuk
    const dir = 0.45 + 0.4 * (1 - Math.max(0, c)) + 0.45 * Math.max(0, -c);
    this.ab.set(h, this.level * 2.8 * sw * dir * duck, this.tune * (0.93 + 0.07 * sw) * dop, this.tone * (c > 0 ? 1 - 0.4 * c : 1));
  }

  stop(): void {
    this.hi.stop();
    this.lo?.stop();
    this.beat?.stop();
    this.siren?.stop();
    this.ab?.stop();
  }
}

/** İzlenen uçağın çevresindeki hava akımı: hızla gürleşir ve tizleşir; dalışta çığlığa döner. */
export class AirflowVoice {
  private v: LoopVoice | null = null;

  update(ctx: BaseAudioContext, ac: Aircraft | null, camDist: number, h: Hearing | null): void {
    const want = !!ac && !!h && camDist < 700 && ac.status === 'flying' && !ac.onGround;
    if (!want) {
      this.v?.stop(0.4);
      this.v = null;
      return;
    }
    if (!this.v) {
      const smp = sound.sample('airflow');
      if (!smp) {
        void sound.want(['airflow']);
        return;
      }
      this.v = new LoopVoice(ctx, smp, sound.bed!, null, 0, 0.6);
    }
    const sp = ac!.speed;
    const near = 1 - clamp((camDist - 150) / 550, 0, 1);
    // İkinci kuşak jet hep bu hızlarda uçar: tam gür rüzgâr motorun orta ve tizini örtüp her şeyi düz bir hışırtıya çeviriyordu
    const g = Math.pow(clamp((sp - 60) / 190, 0, 1), 1.6) * near * (engineFamOf(ac!.spec) === 'jet_ab' ? 0.25 : 0.55);
    const dive = ac!.fwd.y < -0.35 ? clamp((sp - 160) / 80, 0, 1) : 0;
    this.v.set({ ...h!, gain: 1, pan: 0, lowpass: 16000 }, g * (1 + 0.4 * dive), 0.7 + sp / 420 + 0.15 * dive);
  }

  stop(): void {
    this.v?.stop(0.2);
    this.v = null;
  }
}
