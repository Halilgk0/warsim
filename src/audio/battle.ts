// Savaş sesleri (gerçek kayıtlar; 2026-12-19'da yeniden kuruldu): motor, silah, uçaksavar, isabet, patlama ve ortam sesleri.
// - Kulak kameranın baktığı yerdedir (hearing.ts): ekranın ortası duyulur, kenarı ve ötesi susar; kamera uzaklaştıkça savaş kısılır,
//   strateji görünümünde susar. Eskiden uzaklık sıkıştırılıyordu: normal görünümde haritadaki bütün uçaklar yakındaymış gibi
//   duyuluyordu (kullanıcı, 2026-12-19). Ses kulağa ses hızıyla gelir (uzaktaki patlama ışığından sonra).
// - Motorlar (engines.ts): motor ailesine göre düşük ve tam güç katmanı, en yakın çok motorlularda dalgalı uğultu, yöne göre ton
//   (jet arkasından gürler), Doppler. Ju 87 B dalışta siren öttürür. İzlenen uçakta hava akımı.
// - Yakından geçen uçak: tipine göre gerçek geçiş kaydı en yakın ana denk getirilir; o sırada motor döngüsü kısılır.
// - Silahlar (guns.ts): her silah ailesi kendi gerçek atış hızında ve namlu sayısıyla; yavaş toplar tek tek. Seri bitince yankı.
// - Uçaksavar: hafif toplar seri, 37–40 mm tek tek, 85–128 mm ağır top; havada şarapnel patlaması.
// - İzlenen uçağın yanından geçen düşman mermisi vızıldar; isabet metal sesi.
// - Ses üstü (2026-12-25, updateShock): sesinden hızlı gelen uçak duyulmaz; Mach konisi dinleyicinin üstünden geçince patlama ve
//   ardından motorun gürlemesi gelir. İzlenen uçak ses duvarını geçerken de patlama duyulur. Art yakıcı ateşlenince güm sesi.
// - Füze (2026-12-25): raydan çıkışta ateşleme, kameranın yakınından geçişte hışırtı, harp başlığının patlaması.
// - Ortam (ambience.ts): yere yakın bakarken gündüz, gece, kış, çöl ve deniz; yüksekte rüzgâr; uzaktan bakarken savaşın gürlemesi.
// Yeni kayıtlar türü ilk duyulunca yüklenir, iki dakika duyulmayan bırakılır; yüklenmemişse eski döngüler çalar.

import * as THREE from 'three';
import type { World, SimEvent } from '../sim/world';
import type { Aircraft } from '../sim/aircraft/aircraft';
import { AA_WEAPONS } from '../sim/structures/aaWeapons';
import { mapById } from '../sim/maps';
import { terrainMap, groundLevel } from '../sim/terrain';
import { soundSpeed } from '../sim/atmosphere';
import { worldHour, sunAt } from '../render/atmosphere';
import { settings } from '../ui/settings';
import { winterOn } from '../ui/xmas';
import { sound, type SoundId } from './sound';
import { Ear, h0, type Hearing } from './hearing';
import { EngineVoice, AirflowVoice, wantEngine, engineReady, engineAvailable, engineIds } from './engines';
import { GunVoice, gunFamOf, barrelsOf, rpmOf, wantGuns, prewarmGun, gunShot, gunIds, gunReady, gunPlayable, releaseIdleLoops, type GunFam } from './guns';
import { AmbienceBeds, type AmbienceEnv } from './ambience';
import { SleighSound } from './sleigh';

/** Aynı anda duyulan en fazla motor, ateş eden silah ve yakın geçiş. */
const MAX_ENGINES = 6;
const MAX_GUNS = 6;
const MAX_FLYBYS = 2;
/** Dalgalı uğultu (ikinci motor kümesi) en yakın bu kadar çok motorlu pervanelide. */
const MAX_BEATS = 2;
/** Silah ailesinin seçimdeki ağırlığı (top makineliden önce duyulsun). */
const FAM_W: Record<GunFam, number> = { mg: 0.7, hmg: 0.85, c20: 1, c30: 1.1, c37: 1.2 };
/** Bu kadar saniye duyulmayan yeni kayıtlar bellekten bırakılır. */
const IDLE_RELEASE = 120;

const _v = new THREE.Vector3();
const _w = new THREE.Vector3();
const _p = new THREE.Vector3();

const flybySound = (ac: Aircraft): SoundId =>
  (ac.engine.flame ?? 0) > 0.3 && sound.sample('fly_ab') ? 'fly_ab'
  : ac.spec.engine.kind === 'jet' ? 'fly_jet' : ac.spec.engines > 1 ? 'fly_bomber' : ac.spec.engine.kind === 'radial' ? 'fly_radial' : 'fly_inline';

/** Uçağın ses dalgalarına göre durumu: heard = sesi dinleyiciye ulaşıyor (ses altında ya da Mach konisinin içinde). */
interface Shock {
  heard: boolean;
  /** Ses duvarının üstünde (izlenen uçak: geçiş anı). */
  over: boolean;
}

interface GunGroup {
  fam: GunFam;
  count: number;
  rpm: number;
}
interface GunReq extends GunGroup {
  key: string;
  h: Hearing;
  weight: number;
}
const sigOf = (g: GunGroup): string => `${g.count}|${Math.round(g.rpm)}`;

export interface FrameOpts {
  /** Kendi başına hareket eden kameranın hızı (sinematik kayıt); verilirse izlenen uçağınkinin yerine geçer. */
  vel?: THREE.Vector3;
  /** Kameranın baktığı nokta: kulak (yoksa kameranın önünde bakış uzaklığında). */
  focus?: THREE.Vector3;
  /** Günün saatinin kayması (render clockShift): ortam seslerinde gece ve gündüz. */
  clockShift?: number;
}

export class BattleSound {
  private readonly ear = new Ear();
  private readonly engines = new Map<number, EngineVoice>();
  private readonly guns = new Map<string, GunVoice>();
  /** Yakın geçişi çalınan uçaklar: tekrar çalınabileceği an (bağlam saati). */
  private readonly flybys = new Map<number, number>();
  private flybyEnds: number[] = [];
  /** Jetlerin ses üstü durumu (updateShock). */
  private readonly shocks = new Map<number, Shock>();
  /** Geçiş sesi çalınan füzeler. */
  private readonly passed = new Set<number>();
  private readonly airflow = new AirflowVoice();
  private readonly amb = new AmbienceBeds();
  /** Noel Baba'nın kızağı (sleigh.ts): geyiklerin toynakları, çıngıraklar, ho ho ho. */
  private readonly sleigh = new SleighSound();
  private readonly camVel = new THREE.Vector3();
  /** Kulak bu kare kuruldu (loudness için). */
  private ready = false;
  /** Bir ses çalıyor olabilir (duraklatınca hepsi susar). */
  private running = false;
  private lastWorldTime = -1;
  private lastHit = 0;
  private lastSalvo = 0;
  private lastWhiz = 0;
  private frameNo = 0;
  /** Motor ve silah seslerinin son güncellendiği an (bağlam saati): saniyede ~30 kez yeterli. */
  private lastTick = 0;
  private open = -1;
  /** Kayıtların en son istendiği an (aynı istek beş saniyede bir). */
  private readonly askedAt = new Map<string, number>();
  /** Önceden hazırlanacak seri döngüleri (kare başına biri). */
  private prewarm: GunGroup[] = [];
  private readonly prewarmed = new Set<string>();
  /** Yeni kayıtların son duyulduğu an. */
  private readonly used = new Map<SoundId, number>();
  private lastSweep = 0;
  private readonly env: AmbienceEnv = { sunElev: 30, winter: false, desert: false, rain: 0, metal: 0 };
  /** Yağmurun kulağa gelen payları (gameRenderer.ts rainHeard; game.ts verir). */
  setRain(rain: number, metal: number): void {
    this.env.rain = rain;
    this.env.metal = metal;
  }
  private envAt = -1e9;

  /** Dünya değişti (yeni oyun, kayıt yükleme, ana menü) ya da oyun durdu: bütün sürekli sesler susar. */
  reset(): void {
    this.stopVoices();
    this.airflow.stop();
    this.amb.stop();
    this.sleigh.stop();
    this.lastWorldTime = -1;
    this.running = false;
  }

  private stopVoices(): void {
    for (const v of this.engines.values()) v.stop();
    this.engines.clear();
    for (const g of this.guns.values()) g.stop(false);
    this.guns.clear();
    this.flybys.clear();
    this.flybyEnds = [];
    this.shocks.clear();
    this.passed.clear();
  }

  /**
   * Her karede (render olayları tüketmeden önce). active: oyun akıyor ve oyun kipinde.
   * listener: takip edilen uçak (kulak onunla birlikte gider: Doppler, yakın geçiş, mermi vızıltısı, hava akımı).
   */
  frame(w: World, camera: THREE.PerspectiveCamera, camDist: number, active: boolean, timeScale: number,
    listener: Aircraft | null, visible: (ac: Aircraft) => boolean, o: FrameOpts = {}): void {
    const ctx = sound.ctx;
    // Hızlandırılmış zamanda savaş sesleri biraz kısılır (karışım kalabalıklaşır)
    const open = active ? (timeScale > 4 ? 0.7 : 1) : 0;
    if (open !== this.open && ctx) {
      this.open = open;
      sound.setWorldOpen(open);
    }
    if (!ctx || !active || !sound.audible('world')) {
      if (this.running) this.reset();
      this.lastWorldTime = w.time;
      this.ready = false;
      return;
    }
    if (o.vel) this.camVel.copy(o.vel);
    else if (listener) listener.velocity(this.camVel);
    else this.camVel.set(0, 0, 0);
    this.ear.update(camera, camDist, o.focus ?? null, listener, this.camVel);
    this.ready = true;
    this.running = true;
    // Olaylar her karede (render sonra siler); sürekli sesler saniyede ~30 kez
    this.consume(w.events, w);
    if (ctx.currentTime - this.lastTick < 0.03) return;
    this.lastTick = ctx.currentTime;
    const since = this.lastWorldTime < 0 || this.lastWorldTime > w.time ? w.time : this.lastWorldTime;
    this.lastWorldTime = w.time;
    this.frameNo++;
    if (this.ear.zoomGain > 0) {
      this.updateShock(w, visible, listener);
      this.updateEngines(w, visible);
      this.updateGuns(w, visible, since);
      if (timeScale <= 2) {
        this.updateFlybys(w, visible, listener, timeScale);
        this.updateWhiz(w, listener);
        this.updateMissilePass(w, timeScale);
      }
    } else if (this.engines.size || this.guns.size) this.stopVoices();
    this.sleigh.update(w.aircraft.find((a) => a.santa && a.status === 'flying' && visible(a)) ?? null, this.ear, timeScale);
    const lh = listener && this.ear.zoomGain > 0 ? this.ear.hear(listener.pos, h0(), 0) : null;
    this.airflow.update(ctx, listener, camDist, lh);
    if (lh) this.used.set('airflow', ctx.currentTime);
    this.updateEnv(w, o.clockShift ?? 0);
    this.amb.update(this.ear, this.env, listener ? listener.pos.y - groundLevel(listener.pos.x, listener.pos.z) : null);
    this.prewarmOne();
    this.sweep();
  }

  /** Bu noktadaki bir sesin savaş kanalında ne kadar duyulacağı (0 = duyulmaz: uyarılar uzak patlamayı kendisi çalar). */
  loudness(p: THREE.Vector3): number {
    if (!this.ready || !sound.audible('world')) return 0;
    return this.ear.hear(p, h0(), 2.5)?.gain ?? 0;
  }

  /** Kayıt isteği (aynı anahtar beş saniyede bir; yüklenemeyen kayıt her karede yeniden istenmesin). */
  private need(key: string, fn: () => void): void {
    const now = sound.ctx!.currentTime;
    if (now - (this.askedAt.get(key) ?? -1e9) < 5) return;
    this.askedAt.set(key, now);
    fn();
  }

  /** Uçak türü ilk duyulunca: motor ve silah kayıtları istenir, seri döngüleri sıraya girer (ilk seride kare takılmasın). */
  private ask(ac: Aircraft): void {
    const key = `ac:${ac.spec.id}`;
    if (this.askedAt.has(key)) return;
    this.askedAt.set(key, sound.ctx!.currentTime);
    wantEngine(ac.spec);
    if (ac.spec.supersonic) this.need('boom', () => void sound.want(['boom', 'boom_near']));
    if (ac.missileCount > 0) this.need('missile', () => void sound.want(['missile', 'missile_by', 'expl_burst']));
    const groups = this.groupsOf(ac, true);
    ac.turrets.forEach((t) => {
      const fam = gunFamOf(t.gun);
      groups.push({ fam, count: barrelsOf(t.gun), rpm: rpmOf(t.gun, fam) });
    });
    for (const g of groups) {
      this.need(`gun:${g.fam}`, () => wantGuns(g.fam));
      const k = `${g.fam}|${sigOf(g)}`;
      if (!this.prewarmed.has(k)) {
        this.prewarmed.add(k);
        this.prewarm.push(g);
      }
    }
  }

  private prewarmOne(): void {
    const g = this.prewarm.shift();
    if (!g) return;
    // Banka henüz inmediyse sıranın sonuna (inmeyecekse prewarmGun true döner, düşer)
    if (!prewarmGun(g.fam, g.count, g.rpm)) this.prewarm.push(g);
  }

  /** İki dakika duyulmayan yeni kayıtların belleğini bırak (on saniyede bir bakılır). */
  private sweep(): void {
    const now = sound.ctx!.currentTime;
    if (now - this.lastSweep < 10) return;
    this.lastSweep = now;
    const idle: SoundId[] = [];
    for (const [id, t] of this.used) {
      if (now - t < IDLE_RELEASE) continue;
      idle.push(id);
      this.used.delete(id);
    }
    if (idle.length) sound.release(idle);
    releaseIdleLoops(IDLE_RELEASE);
  }

  private updateEnv(w: World, shift: number): void {
    const t = sound.ctx!.currentTime;
    if (t - this.envAt < 0.5) return;
    this.envAt = t;
    this.env.sunElev = sunAt(worldHour(w.time, w.rules?.clock, settings.graphics.dayCycle, shift)).elevation;
    this.env.winter = winterOn();
    this.env.desert = mapById(terrainMap.id).biome === 'desert';
  }

  /**
   * Ses üstü jetler: M > 1'de ses uçağın arkasındaki koninin (yarım açısı asin 1/M) içinde kalır. Koni dinleyiciye varana dek uçak
   * duyulmaz; vardığı anda ses patlaması, sesin geldiği yönden (uçağın o anki yerinden değil, sesi çıkardığı noktadan). Dinleyici
   * yakın görünümde kamera, uzaktan bakışta bakılan yerdir. İzlenen uçakla birlikte giden kamera koniye girip çıkmaz: onda patlama
   * ses duvarını geçtiği an (buhar konisiyle birlikte).
   */
  private updateShock(w: World, visible: (ac: Aircraft) => boolean, listener: Aircraft | null): void {
    const mic = this.ear.camDist < 4000 ? this.ear.camPos : this.ear.pos;
    const now = sound.ctx!.currentTime;
    for (const ac of w.aircraft) {
      if (ac.spec.engine.kind !== 'jet') continue;
      if (ac.status !== 'flying') {
        this.shocks.delete(ac.id);
        continue;
      }
      const M = ac.speed / soundSpeed(ac.pos.y);
      let st = this.shocks.get(ac.id);
      if (M < 0.95) {
        if (st) {
          st.over = false;
          st.heard = true;
        }
        continue;
      }
      if (!sound.sample('boom')) this.need('boom', () => void sound.want(['boom', 'boom_near']));
      else {
        this.used.set('boom', now);
        this.used.set('boom_near', now);
      }
      let heard = true;
      let along = 0;
      let off = 0;
      if (M > 1.005 && ac !== listener) {
        // Dinleyici uçağın kaç metre gerisinde (along) ve uçuş çizgisinin ne kadar yanında (off)
        _p.subVectors(mic, ac.pos);
        ac.velocity(_v).normalize();
        along = -_p.dot(_v);
        off = Math.sqrt(Math.max(0, _p.lengthSq() - along * along));
        // Koninin içi: off < along · tan(asin 1/M) = along / √(M² − 1)
        heard = along > off * Math.sqrt(M * M - 1) - (st?.heard ? 40 : 0);
      }
      const over = M > (st?.over ? 0.97 : 1);
      if (!st) {
        this.shocks.set(ac.id, { heard, over });
        continue;
      }
      if (visible(ac)) {
        if (ac === listener) {
          if (over && !st.over) this.boom(ac.pos, 60, 1);
        } else if (heard && !st.heard) {
          // Şimdi duyulan patlamanın çıktığı nokta: ses uçuş çizgisinden 90° − μ açıyla ayrılır
          _w.copy(ac.pos).addScaledVector(_v, -along - (M > 1.005 ? off / Math.sqrt(M * M - 1) : 0));
          this.boom(_w, _w.distanceTo(mic), 1);
        }
      }
      st.heard = heard;
      st.over = over;
    }
    if (this.shocks.size > 60) for (const id of this.shocks.keys()) if (!w.aircraftById(id)) this.shocks.delete(id);
  }

  /** Ses patlaması: p sesin çıktığı yer, r dinleyiciye uzaklığı (m). Yakından geçende ardından motorun gürlemesi de vardır. */
  private boom(p: THREE.Vector3, r: number, level: number): void {
    const h = this.ear.hear(p, h0(), 0);
    if (!h || r > 30000) return;
    const near = r > 60 && r < 1400;
    const gain = Math.min(1, h.gain * level * 1.7 * Math.pow(1500 / (r + 1500), 0.35));
    sound.play(near ? 'boom_near' : 'boom', 'world', {
      gain, rate: 0.94 + Math.random() * 0.1, lowpass: Math.max(900, h.lowpass), pan: h.pan * 0.7, reverb: Math.max(0.25, h.reverb), important: true,
    });
    this.amb.note(0.8);
  }

  private updateEngines(w: World, visible: (ac: Aircraft) => boolean): void {
    const ctx = sound.ctx!;
    const now = ctx.currentTime;
    const cand: { ac: Aircraft; h: Hearing; score: number }[] = [];
    for (const ac of w.aircraft) {
      // Noel Baba'nın kızağının motoru yok (sim/santa.ts; sesi sleigh.ts)
      if (ac.status !== 'flying' || ac.santa || !visible(ac)) continue;
      // Park yerinde motoru daha çalışmadı (render/gameRenderer.ts ENGINE_CATCH)
      const run = ac.brain.ops.mode === 'taxi' ? ac.brain.ops.taxi : null;
      if (run && w.time < run.startAt - 1.7) continue;
      // Ses üstünde yaklaşan uçak: sesi henüz ulaşmadı
      if (this.shocks.get(ac.id)?.heard === false) {
        this.ask(ac);
        continue;
      }
      // Art yakıcı daha uzaktan duyulur
      const h = this.ear.hear(ac.pos, h0(), 1 + 0.6 * (ac.engine.flame ?? 0));
      if (!h) continue;
      this.ask(ac);
      cand.push({ ac, h, score: h.gain * (ac.spec.engines > 1 ? 1.4 : 1) * (ac.onGround ? 0.6 : 1) });
    }
    cand.sort((a, b) => b.score - a.score);
    const keep = new Set<number>();
    let beats = 0;
    // Sıralama değişince ses sık sık kopup başlamasın: listenin son iki yeri yalnız çalmakta olanı tutar
    for (let i = 0; i < cand.length && i < MAX_ENGINES + 2; i++) {
      const { ac, h } = cand[i];
      let v = this.engines.get(ac.id);
      if (v?.fallback && engineReady(ac.spec)) {
        // Yeni kayıtlar indi: eski döngüyle kurulan ses yenisiyle değişir
        v.stop();
        this.engines.delete(ac.id);
        v = undefined;
      }
      if (!v) {
        if (i >= MAX_ENGINES) continue;
        if (!engineReady(ac.spec)) this.need(`ac:${ac.spec.id}:eng`, () => wantEngine(ac.spec));
        if (!engineAvailable(ac.spec)) continue;
        v = new EngineVoice(ctx, ac);
        this.engines.set(ac.id, v);
      }
      keep.add(ac.id);
      const beat = i < MAX_ENGINES && beats < MAX_BEATS && ac.spec.engine.kind !== 'jet' && ac.spec.engines > 1;
      if (beat) beats++;
      v.setBeat(beat);
      v.update(h, this.ear);
      if (ac.spec.engine.abKn) {
        // Motor ailesinin kaydını art yakıcısız bir jet yüklemiş olabilir: art yakıcınınkiler ayrıca istenir
        if (!sound.sample('eng_ab')) this.need('ab', () => void sound.want(['eng_ab', 'fly_ab']));
        v.lit = (ac.engine.flame ?? 0) > 0.3;
      }
      if (!v.fallback) for (const id of engineIds(ac.spec)) this.used.set(id, now);
    }
    for (const [id, v] of this.engines) {
      if (keep.has(id)) continue;
      v.stop();
      this.engines.delete(id);
    }
  }

  /**
   * Uçağın silahları aileye göre (namlu sayısı toplanır, atış hızı namlulara göre ortalanır). all: bütün silahlar (önceden
   * hazırlık); değilse yalnız şu an ateş edenler (mermisi var ve ateş sayacı işliyor: ~300 m'ye saklanan top ateş etmiyor).
   */
  private groupsOf(ac: Aircraft, all: boolean): GunGroup[] {
    const out: GunGroup[] = [];
    ac.guns.forEach((g, i) => {
      if (!all && !(ac.gunAmmo[i] > 0 && ac.gunCooldown[i] > 0)) return;
      const fam = gunFamOf(g);
      const n = barrelsOf(g);
      const r = rpmOf(g, fam);
      const e = out.find((x) => x.fam === fam);
      if (e) {
        e.rpm = (e.rpm * e.count + r * n) / (e.count + n);
        e.count += n;
      } else out.push({ fam, count: n, rpm: r });
    });
    return out;
  }

  /** Uçak silahları, taretler ve uçaksavar mevzileri. */
  private updateGuns(w: World, visible: (ac: Aircraft) => boolean, since: number): void {
    const ctx = sound.ctx!;
    const now = ctx.currentTime;
    const req: GunReq[] = [];
    for (const ac of w.aircraft) {
      if (ac.status !== 'flying' || !visible(ac)) continue;
      const turret = ac.turrets.some((t) => t.firing);
      if (!ac.firing && !turret) continue;
      const h = this.ear.hear(ac.pos, h0());
      if (!h) continue;
      if (ac.firing) for (const g of this.groupsOf(ac, false)) req.push({ ...g, key: `${ac.id}:${g.fam}`, h, weight: h.gain * FAM_W[g.fam] });
      ac.turrets.forEach((t, i) => {
        if (!t.firing) return;
        const fam = gunFamOf(t.gun);
        req.push({ fam, count: barrelsOf(t.gun), rpm: rpmOf(t.gun, fam), key: `${ac.id}:t${i}`, h, weight: h.gain * 0.8 });
      });
    }
    // Uçaksavar: hafif toplar ve hızlı 35 mm'likler son ateşten 0,35 sn geçmediyse seri sürüyor sayılır; öteki orta ve ağır toplarda her atış ayrı
    for (const s of w.structures) {
      if (!s.aa || s.destroyed) continue;
      const h = this.ear.hear(s.pos, h0());
      if (!h) continue;
      s.aa.mounts.forEach((m, i) => {
        const wd = AA_WEAPONS[m.weapon];
        // Füzeli aracın sesi füzenin kendisinden (missileLaunch)
        if (wd.missile) return;
        const fresh = m.lastFire > since && m.lastFire <= w.time;
        const when = now + h.delay;
        if (wd.kind === 'flak') {
          // 110 mm ve üstü (12,8 cm, 12 cm'ler, 4,5 inç) daha pes ve gür, 100–105 mm biraz pes; gerisi her atışta hafif farklı
          const big = wd.bore >= 110;
          if (fresh) sound.play('aa_heavy', 'world', { gain: h.gain * (big ? 1 : 0.85), rate: big ? 0.85 : wd.bore >= 100 ? 0.9 : 0.95 + Math.random() * 0.1, lowpass: h.lowpass, pan: h.pan, reverb: h.reverb, when, important: true });
        } else if (wd.medium && wd.rate < 12) {
          if (!fresh) return;
          if (!gunReady('c37')) this.need('gun:c37', () => wantGuns('c37'));
          // 57 mm (S-60) daha pes
          if (gunShot('c37', h, when, 1, wd.bore >= 50 ? 0.9 : wd.bore >= 40 ? 0.96 : 1.03)) this.used.set('gb_c37', now);
          else sound.play('aa_pom', 'world', { gain: h.gain, rate: m.weapon === 'aa40' ? 1 : wd.bore >= 50 ? 0.92 : 1.06, lowpass: h.lowpass, pan: h.pan, reverb: h.reverb, when });
        } else if (w.time - m.lastFire < 0.35) {
          const fam = gunFamOf({ name: `${wd.bore} mm`, caliber: wd.caliber });
          const n = wd.barrels ?? 1;
          req.push({ fam, count: n, rpm: (wd.rate * 60) / n, key: `aa:${s.id}:${i}`, h, weight: h.gain * FAM_W[fam] });
        }
      });
    }
    req.sort((a, b) => b.weight - a.weight);
    for (let i = 0; i < req.length && i < MAX_GUNS; i++) {
      const f = req[i];
      let g = this.guns.get(f.key);
      if (g && g.sig !== sigOf(f)) {
        // Bir silahın mermisi bitti ya da top saklandı: seri yeni namlu sayısıyla
        g.stop(false);
        this.guns.delete(f.key);
        g = undefined;
      }
      if (!g) {
        if (!gunReady(f.fam)) this.need(`gun:${f.fam}`, () => wantGuns(f.fam));
        if (!gunPlayable(f.fam, f.count, f.rpm)) continue;
        g = new GunVoice(ctx, f.fam, f.count, f.rpm, f.h);
        this.guns.set(f.key, g);
      }
      g.seen = this.frameNo;
      g.update(f.h);
      if (gunReady(f.fam)) for (const id of gunIds(f.fam)) this.used.set(id, now);
    }
    // Seri bitti: hızla kısılır, yankı kuyruğu çalar
    for (const [k, g] of this.guns) {
      if (g.seen === this.frameNo) continue;
      g.stop(true);
      this.guns.delete(k);
    }
  }

  /**
   * Yakından geçen uçak: kameraya en yakın geleceği an ve uzaklık hesaplanır; yakın geçecekse tipine göre gerçek geçiş kaydı,
   * kaydın en gürültülü anı o ana denk gelecek şekilde çalar. Sağ-sol şimdiki yönden geçişten 2 sn sonraki yöne kayar.
   */
  private updateFlybys(w: World, visible: (ac: Aircraft) => boolean, listener: Aircraft | null, timeScale: number): void {
    const ear = this.ear;
    if (ear.camDist > 3500) return;
    const ctx = sound.ctx!;
    const now = ctx.currentTime;
    this.flybyEnds = this.flybyEnds.filter((t) => t > now);
    if (this.flybyEnds.length >= MAX_FLYBYS) return;
    const near = Math.max(220, ear.camDist * 0.3);
    const cam = ear.camPos;
    for (const ac of w.aircraft) {
      if (ac === listener || ac.status !== 'flying' || ac.onGround || ac.santa || !visible(ac)) continue;
      // Ses üstünde geçen jetin sesi patlamasıyla gelir (updateShock)
      if (this.shocks.get(ac.id)?.over) continue;
      if ((this.flybys.get(ac.id) ?? 0) > now) continue;
      _p.subVectors(ac.pos, cam);
      // Zaten yanımızdaki uçak geçmiyor: ondan ayrılan kamera (yakınlaşma, izlemeyi bırakma) onu geçiş sanıyordu
      if (_p.lengthSq() < 150 * 150) continue;
      ac.velocity(_v).sub(this.camVel);
      const vv = _v.lengthSq();
      if (vv < 40 * 40) continue;
      const tc = -_p.dot(_v) / vv;
      if (tc <= 0 || tc > 6) continue;
      _w.copy(_p).addScaledVector(_v, tc);
      if (_w.length() > near) continue;
      const id = flybySound(ac);
      const smp = sound.sample(id);
      if (!smp) continue;
      const real = tc / timeScale;
      const lead = smp.peak - smp.loopStart;
      const offset = Math.max(0, lead - real);
      const when = now + Math.max(0, real - lead);
      _w.add(cam);
      const h = ear.hear(_w, h0(), 0);
      if (!h) continue;
      const pan0 = ear.hear(ac.pos, h0(), 0)?.pan ?? h.pan;
      _w.copy(_p).addScaledVector(_v, tc + 2).add(cam);
      const pan1 = ear.hear(_w, h0(), 0)?.pan ?? h.pan;
      const src = sound.play(id, 'world', {
        gain: Math.min(1, h.gain * 1.3), offset, when, pan: pan0, panTo: pan1, panAt: now + real + 2, reverb: 0.15, important: true,
      });
      if (!src) continue;
      const end = when + (smp.loopEnd - smp.loopStart - offset);
      this.flybyEnds.push(end);
      this.flybys.set(ac.id, end + 4);
      const ev = this.engines.get(ac.id);
      if (ev) {
        ev.duckFrom = when;
        ev.duckUntil = end - 0.5;
      }
      if (this.flybyEnds.length >= MAX_FLYBYS) return;
    }
  }

  /** İzlenen uçağın 14 m yakınından geçen düşman mermisi vızıldar (yakın takipte). */
  private updateWhiz(w: World, listener: Aircraft | null): void {
    if (!listener || this.ear.camDist > 600) return;
    const now = sound.ctx!.currentTime;
    if (now - this.lastWhiz < 0.09) return;
    if (!sound.sample('whiz')) {
      this.need('whiz', () => void sound.want(['whiz']));
      return;
    }
    this.used.set('whiz', now);
    const L = listener.pos;
    for (const b of w.bullets) {
      if (b.team === listener.team) continue;
      // Merminin son iki adımdaki yolu (sesler 30 Hz'de bakar, simülasyon 60 Hz)
      _p.copy(b.vel).multiplyScalar(1 / 30);
      const len2 = _p.lengthSq();
      if (len2 < 1) continue;
      _v.copy(b.pos).sub(_p);
      _w.subVectors(L, _v);
      const t = _w.dot(_p) / len2;
      if (t < 0 || t > 1) continue;
      _w.addScaledVector(_p, -t);
      if (_w.lengthSq() > 14 * 14) continue;
      _v.addScaledVector(_p, t);
      const h = this.ear.hear(_v, h0(), 0);
      if (!h) continue;
      this.lastWhiz = now;
      const rate = (b.caliber === 'cannon' ? 0.8 : b.caliber === 'heavy' ? 0.92 : 1.05) * (0.95 + Math.random() * 0.1);
      sound.play('whiz', 'world', { gain: Math.min(1, h.gain * 1.2), rate, pan: h.pan, reverb: 0.05 });
      return;
    }
  }

  /** Kameranın 220 m yakınından geçecek füze: gerçek bir roket geçişi, en gürültülü anı en yakın ana denk (yakın görünümde). */
  private updateMissilePass(w: World, timeScale: number): void {
    if (!w.missiles.length) {
      if (this.passed.size) this.passed.clear();
      return;
    }
    if (this.ear.camDist > 2500) return;
    const now = sound.ctx!.currentTime;
    for (const m of w.missiles) {
      if (m.t < 0.7 || this.passed.has(m.id)) continue;
      _p.subVectors(m.pos, this.ear.camPos);
      _v.subVectors(m.vel, this.camVel);
      const vv = _v.lengthSq();
      if (vv < 60 * 60) continue;
      const tc = -_p.dot(_v) / vv;
      if (tc <= 0 || tc > 0.9) continue;
      _w.copy(_p).addScaledVector(_v, tc);
      if (_w.length() > 220) continue;
      this.passed.add(m.id);
      const smp = sound.sample('missile_by');
      if (!smp) {
        this.need('missile', () => void sound.want(['missile', 'missile_by', 'expl_burst']));
        continue;
      }
      this.used.set('missile_by', now);
      const h = this.ear.hear(_w.add(this.ear.camPos), h0(), 0);
      if (!h) continue;
      const real = tc / timeScale;
      const lead = smp.peak - smp.loopStart;
      _w.copy(_p).addScaledVector(_v, tc + 0.8).add(this.ear.camPos);
      sound.play('missile_by', 'world', {
        gain: Math.min(1, h.gain * 1.4), rate: 1.05 + Math.random() * 0.1, offset: Math.max(0, lead - real), when: now + Math.max(0, real - lead),
        pan: h.pan, panTo: this.ear.hear(_w, h0(), 0)?.pan ?? h.pan, panAt: now + real + 0.8, reverb: 0.1, important: true,
      });
    }
  }

  /** Uzak gürleme için savaşın yoğunluğu: kulağın çevresindeki (ekrandaki) patlamalar. */
  private noteActivity(e: SimEvent, pos: THREE.Vector3): void {
    const ear = this.ear;
    if (Math.hypot(pos.x - ear.pos.x, pos.z - ear.pos.z) > Math.max(3000, 0.8 * ear.camDist)) return;
    switch (e.kind) {
      case 'airExplosion': this.amb.note(1.2); break;
      case 'groundExplosion': this.amb.note(Math.min(2, 0.5 + e.size / 40)); break;
      case 'crash': this.amb.note(1); break;
      case 'flak': this.amb.note(e.size >= 1 ? 0.35 : 0.2); break;
      case 'structureDestroyed': this.amb.note(2); break;
      default:
    }
  }

  /** Kameranın 400 m yakınında art yakıcısı yanan uçak var mı (motor o kadar gürken yakındaki atış için daha çok çekilir). */
  private nearLit(): boolean {
    for (const v of this.engines.values()) if (v.lit && v.ac.pos.distanceTo(this.ear.camPos) < 400) return true;
    return false;
  }

  /** Dünya olayları (patlama, flak, isabet, roket, yıkılan yapı). */
  private consume(events: SimEvent[], w: World): void {
    const ear = this.ear;
    const now = sound.ctx!.currentTime;
    const h = h0();
    let flak = 0;
    for (const e of events) {
      const pos = e.kind === 'structureDestroyed' ? w.structureById(e.id)?.pos : e.kind === 'debris' || e.kind === 'groundHit' || e.kind === 'breakup' ? null : e.pos;
      if (!pos) continue;
      this.noteActivity(e, pos);
      if (!ear.hear(pos, h, 2.5)) continue;
      // Kameradan 3 km'den uzak patlama tok ve boğuk (uzak kayıt)
      const far = h.dist > 3000;
      const base = { lowpass: h.lowpass, pan: h.pan, reverb: h.reverb, when: now + h.delay, important: true };
      switch (e.kind) {
        case 'airExplosion':
          // Büyük uçağın yakıtı çok: daha pes ve uzun
          sound.play('expl_air', 'world', { ...base, gain: h.gain * Math.min(1, 0.6 + e.size / 14), rate: (e.size > 12 ? 0.86 : 1) * (0.94 + Math.random() * 0.1) });
          break;
        case 'groundExplosion':
          sound.play(far ? 'expl_far' : 'expl_bomb', 'world', { ...base, gain: h.gain * Math.min(1, 0.4 + e.size / 70), rate: Math.min(1.2, Math.max(0.8, 1.25 - e.size / 120)) });
          break;
        case 'crash':
          sound.play(far ? 'expl_far' : 'expl_bomb', 'world', { ...base, gain: h.gain * 0.7, rate: 1.1 });
          break;
        case 'flak':
          // Aynı karede çok patlama: ilk birkaçı duyulsun
          if (flak++ > 3) break;
          sound.play('flak', 'world', { ...base, gain: h.gain * (e.size >= 1 ? 1 : 0.5), rate: (e.size >= 1 ? 1 : 1.3) * (0.92 + Math.random() * 0.16) });
          break;
        case 'hit': {
          // Yalnız yakında ve seyrek (çok isabette tıkırtı yağmuru olmasın): yeni banka yüklüyse sacı delen mermi
          if (h.gain < 0.08 || now - this.lastHit < 0.035) break;
          this.lastHit = now;
          const metal = !!sound.sample('hit_metal');
          if (metal) this.used.set('hit_metal', now);
          else if (ear.camDist < 3000) this.need('hit_metal', () => void sound.want(['hit_metal']));
          sound.play(metal ? 'hit_metal' : 'hit', 'world', { ...base, gain: h.gain * 0.8, rate: 0.85 + Math.random() * 0.3, when: now, slice: metal });
          break;
        }
        case 'rocket':
          // Gondol salvosu: roket başına değil, saniyede en çok on kısık vuruş
          if (e.pod && now - this.lastSalvo < 0.1) break;
          if (e.pod) this.lastSalvo = now;
          sound.play('rocket', 'world', { ...base, gain: h.gain * (e.pod ? 0.6 : 1), when: now, ...(e.pod ? { rate: 0.94 + Math.random() * 0.14 } : {}) });
          break;
        case 'missileLaunch': {
          const own = !!sound.sample('missile');
          if (own) this.used.set('missile', now);
          else this.need('missile', () => void sound.want(['missile', 'missile_by', 'expl_burst', 'flare', 'chaff']));
          // Yakındaki atış motorun altında kalmasın: kayıt gürleşir, motorlar geri çekilir (art yakıcı yanıyorsa daha çok; AI önlemede
          // hep art yakıcıyla atar) ve füzenin "fouu"su sönerken yavaşça geri gelir. Eskiden motorun yalnız 3-5 dB üstündeydi, geriye
          // tiz bir "tıss" kalıyordu; şimdi ~12 dB (2026-12-26)
          const near = Math.min(1, Math.max(0, 1 - (h.dist - 120) / 900));
          sound.play(own ? 'missile' : 'rocket', 'world', {
            ...base, gain: own ? Math.min(1.4, h.gain * (0.85 + 1.7 * near)) : h.gain * 1.25, rate: 0.96 + Math.random() * 0.08,
          });
          sound.dip((this.nearLit() ? 13 : 9) * near * Math.min(1, h.gain / 0.4), base.when, 0.35, 0.45);
          break;
        }
        case 'decoy': {
          const id = e.flare ? 'flare' : 'chaff';
          if (sound.sample(id)) this.used.set(id, now);
          else this.need(id, () => void sound.want(['flare', 'chaff']));
          // Yarım saniyede bir atılır. Flare'in vuruşu ve parlaması motorun üstünde duyulsun diye yakında motor geri çekilir, art yakıcı
          // yanıyorsa daha çok (AI füzeden kaçarken hep yakar): yeni flare'in gövdesi pes, çekilmezse motorun altında kayboluyordu
          // (2026-12-27). Chaff'ta motor bir an hafifçe çekilir
          sound.play(id, 'world', { ...base, gain: Math.min(1.1, h.gain * 1.25), rate: 0.93 + Math.random() * 0.14 });
          const close = Math.min(1, h.gain / 0.4) * Math.min(1, Math.max(0, 1 - (h.dist - 100) / 500));
          if (e.flare) sound.dip((this.nearLit() ? 8 : 5) * close, base.when, 0.32, 0.45);
          else sound.dip(4 * close, base.when, 0.1, 0.25);
          break;
        }
        case 'missileBurst':
          // Küçük harp başlığı: kısa ama tok; uçağı düşürdüyse infilakın altında kalır (2026-12-26: tizleştirilen uçak patlaması
          // torpil gibi duyuluyordu)
          sound.play('expl_burst', 'world', { ...base, gain: h.gain * (e.hit ? 0.7 : 0.55), rate: 0.94 + Math.random() * 0.12 });
          break;
        case 'structureDestroyed':
          sound.play('expl_huge', 'world', { ...base, gain: h.gain });
          break;
        default:
      }
    }
  }
}
