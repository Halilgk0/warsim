// Ses motoru: Web Audio bağlamı, kanallar (savaş, uyarı, arayüz), ses düzeyleri, açık hava yankısı ve kayıt bankası.
// Sesler gerçek kayıtlardan hazırlanmış kısa MP3'ler (public/sounds; künyesi credits.ts). Tarayıcı ilk dokunuştan önce
// ses çalmaz: bağlam ilk dokunuşta (ya da tuşta) kurulur, kayıtlar önem sırasıyla arka planda yüklenir (önce arayüz ve
// uyarılar). Sekme gizlenince durur.

import { reverbImpulse } from './reverb';
import { onSettingsChange, saveSettings, settings, type SoundLevel } from '../ui/settings';

/** Ses listesinin sürümü (vite.config.ts define; Vite dışında paketlenince boş). */
declare const __SOUNDS_REV__: string;
const SOUNDS_REV = typeof __SOUNDS_REV__ === 'string' ? __SOUNDS_REV__ : '';

export type Bus = 'world' | 'alerts' | 'ui';

/** Ses grupları: her grup bir ya da birkaç çeşit kayıttan rastgele çalar. */
const GROUPS = {
  click: ['ui_click'], tap: ['ui_tap'], place: ['ui_place'], error: ['ui_error'], spot: ['spot1', 'spot2', 'spot3'],
  wind: ['hangar_wind'], musicbox: ['music_box'], doorUp: ['door_up1', 'door_up2'], doorDown: ['door_down1', 'door_down2'],
  siren: ['siren'], bell: ['bell'], typewriter: ['typewriter'], morse: ['morse'], bugle: ['bugle'], taps: ['taps'],
  eng_inline: ['eng_inline'], eng_radial: ['eng_radial'], eng_bomber: ['eng_bomber'], eng_jet: ['eng_jet'], stuka: ['stuka_siren'],
  gun_mg4: ['gun_mg4'], gun_mg1: ['gun_mg1'], gun_hmg4: ['gun_hmg4'], gun_hmg1: ['gun_hmg1'],
  gun_c20x1: ['gun_c20x1'], gun_c20x2: ['gun_c20x2'], gun_c20x4: ['gun_c20x4'], gun_c30x2: ['gun_c30x2'],
  tail_mg: ['gun_tail_mg'], tail_can: ['gun_tail_can'],
  aa_pom: ['aa_pom1', 'aa_pom2'], aa_heavy: ['aa_heavy1', 'aa_heavy2', 'aa_heavy3'],
  expl_bomb: ['expl_bomb1', 'expl_bomb2', 'expl_bomb3'], expl_far: ['expl_far1', 'expl_far2', 'expl_far3'],
  expl_air: ['expl_air1', 'expl_air2', 'expl_air3'], expl_huge: ['expl_huge'], flak: ['flak1', 'flak2', 'flak3'], hit: ['hit1', 'hit2'],
  rocket: ['rocket'],
  fly_inline: ['fly_inline1', 'fly_inline2', 'fly_inline3', 'fly_inline4'], fly_radial: ['fly_radial1', 'fly_radial2', 'fly_radial3'],
  fly_bomber: ['fly_bomber1', 'fly_bomber2', 'fly_bomber3'], fly_jet: ['fly_jet1', 'fly_jet2', 'fly_jet3'],
  // Yeni savaş sesleri (2026-12-19), yalnız gerektiğinde yüklenir (battle.ts): silah ailelerinin tek atış bankaları (yakın gb_, uzak
  // gf_; atışların yeri manifestte `bank`), seri sonu yankıları, motor aileleri (düşük ve tam güç katmanı), dört motorlu uğultu, hava
  // akımı, mermi vızıltısı, metale isabet, ortam döngüleri. Listede olup manifestte olmayan dosya yüklenmez.
  gb_mg: ['gb_mg'], gb_hmg: ['gb_hmg'], gb_c20: ['gb_c20'], gb_c30: ['gb_c30'], gb_c37: ['gb_c37'],
  gf_mg: ['gf_mg'], gf_hmg: ['gf_hmg'], gf_c20: ['gf_c20'], gf_c30: ['gf_c30'], gf_c37: ['gf_c37'],
  gt_mg: ['gt_mg1', 'gt_mg2', 'gt_mg3'], gt_can: ['gt_can1', 'gt_can2', 'gt_can3'],
  eng_merlin_lo: ['eng_merlin_lo'], eng_merlin_hi: ['eng_merlin_hi'], eng_db_lo: ['eng_db_lo'], eng_db_hi: ['eng_db_hi'],
  eng_rbig_lo: ['eng_rbig_lo'], eng_rbig_hi: ['eng_rbig_hi'], eng_rsmall_lo: ['eng_rsmall_lo'], eng_rsmall_hi: ['eng_rsmall_hi'],
  eng_jcf_lo: ['eng_jcf_lo'], eng_jcf_hi: ['eng_jcf_hi'], eng_jax0_lo: ['eng_jax0_lo'], eng_jax0_hi: ['eng_jax0_hi'],
  eng_jax_lo: ['eng_jax_lo'], eng_jax_hi: ['eng_jax_hi'], eng_jab_lo: ['eng_jab_lo'], eng_jab_hi: ['eng_jab_hi'], eng_bomber4: ['eng_bomber4'], airflow: ['airflow'],
  whiz: ['whiz1', 'whiz2', 'whiz3', 'whiz4'], hit_metal: ['hit_metal'],
  amb_wind_high: ['amb_wind_high'], amb_day: ['amb_day'], amb_night: ['amb_night'], amb_sea: ['amb_sea'],
  amb_winter: ['amb_winter'], amb_desert: ['amb_desert'], amb_rumble: ['amb_rumble'],
  amb_rain: ['amb_rain'], amb_rain_metal: ['amb_rain_metal'],
  // İkinci nesil jetler (2026-12-25): art yakıcının gürlemesi, art yakıcılı geçiş, ses patlaması (uzaktan üç çeşit; yakından geçen
  // jetin patlaması ve peşinden gelen gürlemesi), füzenin ateşlenmesi (üç çeşit), yakından geçişi ve harp başlığı; flare ve chaff atışı
  eng_ab: ['eng_ab'], fly_ab: ['fly_ab1', 'fly_ab2', 'fly_ab3'],
  boom: ['boom1', 'boom2', 'boom3'], boom_near: ['boom_near'], missile: ['missile1', 'missile2', 'missile3'], missile_by: ['missile_by'],
  expl_burst: ['expl_burst1', 'expl_burst2'], flare: ['flare1', 'flare3'], chaff: ['chaff1', 'chaff2'],
  // Noel Baba'nın kızağı (sleigh.ts): sert toprakta toynak vuruşları ve iki takım koşum çıngırağı (bankalar), ho ho ho (beş çeşit)
  // ve seyrek "Ho ho ho, Merry Christmas!"
  hoof: ['hoof'], sleigh_bell: ['sleigh_bell'], sleigh_jingle: ['sleigh_jingle'],
  hohoho: ['hohoho1', 'hohoho2', 'hohoho3', 'hohoho4', 'hohoho5'], hohoho_mc: ['hohoho_mc'],
} as const;
export type SoundId = keyof typeof GROUPS;

/** Yükleme sırası: önce az yer tutan ve hemen gereken sesler. Görünüm açılışının uzun döngüleri burada yok (ON_DEMAND). */
const LOAD_ORDER: SoundId[] = [
  'click', 'tap', 'place', 'error', 'spot', 'doorUp', 'doorDown', 'siren', 'bell', 'typewriter', 'morse', 'bugle', 'taps',
  'eng_inline', 'eng_radial', 'eng_bomber', 'eng_jet',
  'gun_mg4', 'gun_mg1', 'gun_hmg4', 'gun_hmg1', 'gun_c20x1', 'gun_c20x2', 'gun_c20x4', 'gun_c30x2', 'tail_mg', 'tail_can',
  'flak', 'aa_heavy', 'aa_pom', 'hit', 'expl_air', 'expl_bomb', 'expl_far', 'expl_huge', 'rocket', 'stuka',
  'fly_inline', 'fly_radial', 'fly_bomber', 'fly_jet',
];

/**
 * Eski motor ve seri döngüleri: yerine gelen kayıt manifestte varsa başta yüklenmez (bellek). Yenisi yüklenemezse savaş sesleri
 * eskisini kendisi ister.
 */
const LEGACY: Partial<Record<SoundId, SoundId>> = {
  eng_inline: 'eng_merlin_hi', eng_radial: 'eng_rbig_hi', eng_bomber: 'eng_bomber4', eng_jet: 'eng_jax_hi',
  gun_mg4: 'gb_mg', gun_mg1: 'gb_mg', gun_hmg4: 'gb_hmg', gun_hmg1: 'gb_hmg',
  gun_c20x1: 'gb_c20', gun_c20x2: 'gb_c20', gun_c20x4: 'gb_c20', gun_c30x2: 'gb_c30', tail_mg: 'gt_mg', tail_can: 'gt_can',
};

/**
 * Yalnız gerektiğinde yüklenen, işi bitince bırakılan uzun döngüler (görünüm açılışının hangar rüzgârı ve çalar kutusu): 36 sn'lik
 * bir kaydın çözülmüş hâli ~7 MB bellek; mağazaya hiç girmeyen oyuncunun telefonunda durmasın.
 */
export const ON_DEMAND: SoundId[] = ['wind', 'musicbox'];

/** Kayıtların karışımdaki payı (kayıtlar ayrı ayrı düzeylenmiş; algılanan yüksekliği eşitler). */
const BASE_GAIN: Record<SoundId, number> = {
  click: 0.45, tap: 0.5, place: 0.6, error: 0.55, spot: 1.2,
  // Açılıştaki hangar rüzgârı şalterlerin ~15 dB altında (2026-12-18 kullanıcı: örnekten biraz kısık); çalar kutu rüzgârın ~6 dB
  // altında, en arkada (aynı gün kullanıcı)
  wind: 0.45, musicbox: 0.18,
  // Mağazanın sac kapıları: dördü birlikte ~-28 LUFS, açılışın şalterlerinden ~9 dB kısık (aynı gün kullanıcı: çok yüksek olmasın)
  doorUp: 0.2, doorDown: 0.2,
  siren: 0.6, bell: 0.5, typewriter: 0.6, morse: 0.55, bugle: 0.6, taps: 0.6,
  eng_inline: 1, eng_radial: 1, eng_bomber: 1, eng_jet: 1, stuka: 0.8,
  gun_mg4: 0.85, gun_mg1: 0.85, gun_hmg4: 0.85, gun_hmg1: 0.85, gun_c20x1: 0.85, gun_c20x2: 0.85, gun_c20x4: 0.85, gun_c30x2: 0.85,
  tail_mg: 0.7, tail_can: 0.7, aa_pom: 0.7, aa_heavy: 0.85,
  expl_bomb: 1, expl_far: 0.9, expl_air: 0.9, expl_huge: 1, flak: 0.85, hit: 0.45, rocket: 0.6,
  fly_inline: 0.9, fly_radial: 0.9, fly_bomber: 0.9, fly_jet: 0.9,
  // Bankalar ve döngüler -16 LUFS'a düzeylenir (tools/sfx); aile farkı guns.ts FAM_GAIN ve engines.ts düzeyinde
  gb_mg: 1, gb_hmg: 1, gb_c20: 1, gb_c30: 1, gb_c37: 1, gf_mg: 1, gf_hmg: 1, gf_c20: 1, gf_c30: 1, gf_c37: 1,
  gt_mg: 0.6, gt_can: 0.7,
  eng_merlin_lo: 1, eng_merlin_hi: 1, eng_db_lo: 1, eng_db_hi: 1, eng_rbig_lo: 1, eng_rbig_hi: 1, eng_rsmall_lo: 1, eng_rsmall_hi: 1,
  eng_jcf_lo: 1, eng_jcf_hi: 1, eng_jax0_lo: 1, eng_jax0_hi: 1, eng_jax_lo: 1, eng_jax_hi: 1, eng_jab_lo: 1, eng_jab_hi: 1, eng_bomber4: 1, airflow: 0.8,
  whiz: 0.55, hit_metal: 0.5,
  eng_ab: 1, fly_ab: 0.95, boom: 1.25, boom_near: 1, missile: 1, missile_by: 0.6, expl_burst: 0.85, flare: 0.6, chaff: 0.6,
  amb_wind_high: 0.8, amb_day: 0.7, amb_night: 0.7, amb_sea: 0.75, amb_winter: 0.8, amb_desert: 0.75, amb_rumble: 0.9, amb_rain: 0.9, amb_rain_metal: 0.9,
  hoof: 0.9, sleigh_bell: 1.25, sleigh_jingle: 1.25, hohoho: 1.6, hohoho_mc: 1.6,
};

/** Aynı anda çalan tek seferlik savaş sesi sınırı (hızlandırılmış zamanda bile karışım boğulmasın). */
const MAX_ONESHOTS = 28;

interface ManifestEntry {
  /** Kaydın süresi (s). */
  len: number;
  loop: boolean;
  /** Geçiş seslerinde uçağın en yakın olduğu an (s). */
  peak?: number;
  /** Banka: arka arkaya dizilmiş tek seslerin başı ve uzunluğu (s; silah atışları, isabetler). */
  bank?: [number, number][];
}

export interface Sample {
  buffer: AudioBuffer;
  /** Döngüde çalınacak bölge (MP3 kodlayıcısının başa eklediği sessizlik atlanır). */
  loopStart: number;
  loopEnd: number;
  peak: number;
  /** Bankadaki tek seslerin yeri (s; tampondaki gerçek yer). */
  bank?: { start: number; len: number }[];
}

export interface PlayOpts {
  /** Düzey çarpanı. */
  gain?: number;
  /** Çalma hızı (perde; 1 = özgün). */
  rate?: number;
  /** Sağ-sol (−1..1). */
  pan?: number;
  /** Sağ-sol bu değere panAt anına kadar kayar (yanından geçen uçak). */
  panTo?: number;
  panAt?: number;
  /** Alçak geçiren kesim frekansı (uzaklık boğuklaştırır). */
  lowpass?: number;
  /** Bağlam saatine göre başlama zamanı (s). */
  when?: number;
  /** Kaydın içinden başlama noktası (s). */
  offset?: number;
  /** Yankı payı (savaş sesleri). */
  reverb?: number;
  /** Eşzamanlı ses sınırına takılmasın (patlamalar; silah seslerine yer kalmasa da duyulur). */
  important?: boolean;
  /** Bankadan rastgele tek bir ses çal (kaydın bankası yoksa bütün kayıt). */
  slice?: boolean;
}

/** Bankadan tek ses: bir düğüme (kendi süzgeci ve düzeyi olan ses zinciri). */
export interface SliceOpts {
  when?: number;
  rate?: number;
  gain?: number;
}

/** Çalan ortam sesi; release saniyede söner. */
export interface Ambience {
  stop(release?: number): void;
}

type AudioCtor = typeof AudioContext;

/** Bankadan rastgele bir ses (bankası yoksa null). */
const pick = <T>(list: readonly T[] | undefined): T | null => (list?.length ? list[Math.floor(Math.random() * list.length)] : null);

/** Ana çıkışın yumuşak sınırı (WaveShaper eğrisi, giriş yarıya indirilmiş): |x| ≤ 0,8 aynen, üstü tanh ile 1'e yaklaşır. */
function limitCurve(): Float32Array<ArrayBuffer> {
  const n = 4097, c = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const x = (i / (n - 1)) * 4 - 2, a = Math.abs(x);
    c[i] = Math.sign(x) * (a <= 0.8 ? a : 0.8 + 0.2 * Math.tanh((a - 0.8) / 0.2));
  }
  return c;
}

class SoundEngine {
  ctx: BaseAudioContext | null = null;
  /** Video kaydı: ses gerçek zamanda değil, kare kare (OfflineAudioContext) üretiliyor. */
  private offline = false;
  /** Video kaydı sürüyor (tekrarlanabilir olsun diye arka plan işleri ana iş parçacığında yapılır). */
  get recording(): boolean {
    return this.offline;
  }
  private master: GainNode | null = null;
  private readonly buses = {} as Record<Bus, GainNode>;
  /** Savaş kanalını duraklatmada ve ana menüde kısan kapı. */
  private gate: GainNode | null = null;
  /** Motor ve hava akımı döngülerinin kanalı (savaş kanalına girer): yakındaki çok gür ses onları kısa süre geri çeker (dip). */
  bed: GainNode | null = null;
  /** Yankı girişi: savaş sesleri buraya da gönderilir. */
  reverbIn: GainNode | null = null;
  private readonly samples = new Map<string, Sample>();
  private manifest: Promise<Record<string, ManifestEntry> | null> | null = null;
  /** Yüklenmekte olan isteğe bağlı kayıtlar (bırakılınca silinir: yükleme bitse de tutulmaz). */
  private readonly pending = new Map<string, Promise<void>>();
  private active = 0;
  private lastUi = 0;

  /** İlk dokunuşta bağlamı kur ve aç; sayfadaki düğmelere tıklama sesi bağla. */
  install(): void {
    const unlock = (): void => this.unlock();
    for (const ev of ['pointerdown', 'touchend', 'keydown', 'click']) window.addEventListener(ev, unlock, { capture: true, passive: true });
    document.addEventListener('click', (e) => this.uiClick(e), { capture: true });
    document.addEventListener('visibilitychange', () => {
      if (!(this.ctx instanceof AudioContext)) return;
      if (document.visibilityState === 'hidden') void this.ctx.suspend();
      else void this.ctx.resume();
    });
    onSettingsChange(() => this.applyLevels());
  }

  private unlock(): void {
    if (!this.ctx) this.init();
    const ctx = this.ctx;
    if (ctx instanceof AudioContext && ctx.state !== 'running' && document.visibilityState === 'visible') void ctx.resume();
  }

  private init(): void {
    const w = window as unknown as { AudioContext?: AudioCtor; webkitAudioContext?: AudioCtor };
    const AC = w.AudioContext ?? w.webkitAudioContext;
    if (!AC) return;
    let ctx: AudioContext;
    try {
      ctx = new AC({ latencyHint: 'interactive' });
    } catch {
      return;
    }
    this.connect(ctx);
    void this.loadAll();
  }

  /**
   * Video kaydı: sesler verilen çevrimdışı bağlama çizilir (savaş kanalı açık). Kayıtlar ilk seferde yüklenir;
   * sonraki çekimlerde aynı kayıtlar kullanılır. İsteğe bağlı savaş sesleri (motor katmanları, atış bankaları) de baştan:
   * kayıt gerçek zamandan hızlı ilerler, sonradan inen ses çekimin başında eksik kalırdı.
   */
  async startOffline(ctx: BaseAudioContext): Promise<void> {
    this.offline = true;
    this.active = 0;
    this.connect(ctx);
    this.gate!.gain.value = 1;
    await this.loadAll(true);
  }

  /** Kanallar, sıkıştırıcı ve yankı. */
  private connect(ctx: BaseAudioContext): void {
    this.ctx = ctx;
    // Ana çıkış: sıkıştırıcı aynı anda çok patlamada bozulmayı önler, ardından düzey biraz yükseltilir
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -10;
    comp.knee.value = 8;
    comp.ratio.value = 4;
    comp.attack.value = 0.004;
    comp.release.value = 0.25;
    const makeup = ctx.createGain();
    makeup.gain.value = 1.4 / 2;
    comp.connect(makeup);
    // Son sınır: yakın patlamanın ve füze vuruşunun tepesi 0 dB'yi 1-2 dB aşıp sert kırpılıyordu (çatırtı). 0,8'in altı aynen geçer,
    // üstü 1'e yumuşakça yaklaşır. Eğri ±2'yi kapsar (makeup yarıya indirildi).
    const lim = ctx.createWaveShaper();
    lim.curve = limitCurve();
    makeup.connect(lim);
    lim.connect(ctx.destination);
    this.master = ctx.createGain();
    this.master.connect(comp);
    for (const b of ['world', 'alerts', 'ui'] as Bus[]) this.buses[b] = ctx.createGain();
    this.gate = ctx.createGain();
    this.gate.gain.value = 0;
    this.buses.world.connect(this.gate);
    this.bed = ctx.createGain();
    this.bed.connect(this.buses.world);
    this.gate.connect(this.master);
    this.buses.alerts.connect(this.master);
    this.buses.ui.connect(this.master);
    // Açık hava yankısı (savaş sesleri uzaktan yankılanır)
    const conv = ctx.createConvolver();
    const [l, r] = reverbImpulse(ctx.sampleRate);
    const ir = ctx.createBuffer(2, l.length, ctx.sampleRate);
    ir.getChannelData(0).set(l);
    ir.getChannelData(1).set(r);
    conv.buffer = ir;
    this.reverbIn = ctx.createGain();
    this.reverbIn.connect(conv);
    conv.connect(this.buses.world);
    this.applyLevels();
  }

  /** Kayıtları önem sırasıyla yükle (aynı anda birkaç tane); `all`: isteğe bağlı savaş sesleri de (video kaydı). */
  private async loadAll(all = false): Promise<void> {
    const manifest = await this.manifestOf();
    if (!manifest) return;
    const has = (g: SoundId): boolean => (GROUPS[g] as readonly string[]).some((f) => manifest[f]);
    const groups = all ? [...LOAD_ORDER, ...(Object.keys(GROUPS) as SoundId[]).filter((g) => !LOAD_ORDER.includes(g) && !ON_DEMAND.includes(g))] : LOAD_ORDER;
    const files = groups.filter((g) => !(LEGACY[g] && has(LEGACY[g]!)))
      .flatMap((g) => GROUPS[g] as readonly string[]).filter((f) => manifest[f] && !this.samples.has(f));
    let next = 0;
    const worker = async (): Promise<void> => {
      while (next < files.length) {
        const name = files[next++];
        const smp = await this.fetchSample(name, manifest[name]);
        if (smp) this.samples.set(name, smp);
      }
    };
    await Promise.all([worker(), worker(), worker()]);
  }

  private manifestOf(): Promise<Record<string, ManifestEntry> | null> {
    // Liste sürüme bağlı adresle istenir: güncellemeden sonraki ilk açılışta sayfayı hâlâ eski service worker yönetir ve listeyi
    // önbellekten (eski hâliyle) verirdi; yeni sesler o oturum boyunca hiç çalmazdı (2026-12-18, erken'de mağaza sesleri).
    this.manifest ??= fetch(`${import.meta.env.BASE_URL}sounds/manifest.json${SOUNDS_REV ? `?v=${SOUNDS_REV}` : ''}`)
      .then((r) => r.json() as Promise<Record<string, ManifestEntry>>)
      .then((m) => (this.listed = m))
      .catch(() => {
        this.manifest = null;
        return null;
      });
    return this.manifest;
  }

  /** Kaydı indir ve çöz (yüklenemezse null: çalınmaz). */
  private async fetchSample(name: string, m: ManifestEntry): Promise<Sample | null> {
    try {
      const data = await (await fetch(`${import.meta.env.BASE_URL}sounds/${name}.mp3`)).arrayBuffer();
      return this.prepare(await this.ctx!.decodeAudioData(data), m);
    } catch {
      return null;
    }
  }

  /** İsteğe bağlı uzun döngüleri yükle (ON_DEMAND); hazır olunca biter, yüklenemezse de biter. */
  want(ids: SoundId[]): Promise<void> {
    if (!this.ctx) return Promise.resolve();
    const names = ids.flatMap((g) => GROUPS[g] as readonly string[]).filter((n) => !this.samples.has(n));
    return Promise.all(
      names.map((name) => {
        let p = this.pending.get(name);
        if (!p) {
          const job: Promise<void> = this.manifestOf().then(async (m) => {
            const smp = m?.[name] ? await this.fetchSample(name, m[name]) : null;
            // Bu arada bırakıldıysa tutma
            if (this.pending.get(name) === job) {
              this.pending.delete(name);
              if (smp) this.samples.set(name, smp);
            }
          });
          this.pending.set(name, (p = job));
        }
        return p;
      }),
    ).then(() => undefined);
  }

  /** İsteğe bağlı döngülerin belleğini bırak (çalmakta olan ses kendi kopyasıyla biter). */
  release(ids: SoundId[]): void {
    for (const name of ids.flatMap((g) => GROUPS[g] as readonly string[])) {
      this.samples.delete(name);
      this.pending.delete(name);
    }
  }

  /**
   * MP3 çözücüsü kaydın başına kısa bir sessizlik ekleyebilir (tarayıcıya göre değişir): döngüler dikişsiz olsun diye
   * sesin başladığı yer bulunur, döngü bölgesi kaydın gerçek uzunluğu kadar alınır.
   */
  private prepare(buffer: AudioBuffer, m: ManifestEntry): Sample {
    const d = buffer.getChannelData(0);
    let lead = 0;
    const win = 32;
    const limit = Math.min(d.length - win, Math.round(buffer.sampleRate * 0.1));
    for (let i = 0; i < limit; i += win) {
      let s = 0;
      for (let j = i; j < i + win; j++) s += d[j] * d[j];
      if (s / win > 1e-7) break;
      lead = i + win;
    }
    const start = lead / buffer.sampleRate;
    const end = Math.min(buffer.duration, start + m.len);
    const bank = m.bank?.map(([s, l]) => ({ start: start + s, len: Math.min(l, buffer.duration - start - s) })).filter((b) => b.len > 0.01);
    return { buffer, loopStart: start, loopEnd: end, peak: start + (m.peak ?? 0), ...(bank?.length ? { bank } : {}) };
  }

  /** Bu ses manifestte var mı (liste inmediyse bilinmez: false). */
  known(id: SoundId): boolean {
    return (GROUPS[id] as readonly string[]).some((n) => this.samples.has(n) || this.listed?.[n]);
  }

  /** İnen ses listesi (known için). */
  private listed: Record<string, ManifestEntry> | null = null;

  /** Gruptan rastgele bir çeşit (yüklenmediyse null). */
  sample(id: SoundId): Sample | null {
    const names = GROUPS[id] as readonly string[];
    const ready = names.filter((n) => this.samples.has(n));
    if (!ready.length) return null;
    return this.samples.get(ready[Math.floor(Math.random() * ready.length)])!;
  }

  baseGain(id: SoundId): number {
    return BASE_GAIN[id];
  }

  private applyLevels(): void {
    const ctx = this.ctx;
    if (!ctx || !this.master) return;
    const s = settings.sound;
    // Kaydırıcı algıya göre: düzeyin karesi
    const now = ctx.currentTime;
    this.master.gain.setTargetAtTime(s.muted ? 0 : s.master * s.master, now, 0.03);
    for (const b of ['world', 'alerts', 'ui'] as Bus[]) this.buses[b].gain.setTargetAtTime(s[b] * s[b], now, 0.03);
  }

  /** Sessize al / aç (üst çubuktaki düğme ve N tuşu). */
  toggleMute(): void {
    settings.sound.muted = !settings.sound.muted;
    saveSettings();
  }

  get muted(): boolean {
    return settings.sound.muted;
  }

  setLevel(id: SoundLevel, v: number): void {
    settings.sound[id] = Math.min(1, Math.max(0, v));
    this.applyLevels();
  }

  /** Savaş kanalı ne kadar açık (0 = duraklatıldı ya da ana menü). */
  setWorldOpen(open: number): void {
    if (!this.ctx || !this.gate) return;
    this.gate.gain.setTargetAtTime(open, this.ctx.currentTime, 0.12);
  }

  /** Bu kanal duyuluyor mu (kapalıysa ses hiç kurulmaz). */
  audible(bus: Bus): boolean {
    const s = settings.sound;
    return !!this.ctx && (this.offline || this.ctx.state === 'running') && !s.muted && s.master > 0 && s[bus] > 0;
  }

  /**
   * Motor döngülerini at anında db kadar geri çeker, hold saniye sonra yavaşça geri getirir (rec: zaman sabiti). Kulağın gür sese
   * uyumu gibi: ana kanal zaten dolu olduğu için yakındaki füze motorun altında kalıyordu (2026-12-26).
   */
  dip(db: number, at: number, hold = 0.22, rec = 0.35): void {
    if (!this.ctx || !this.bed || db < 0.5) return;
    const g = this.bed.gain;
    const t = Math.max(at, this.ctx.currentTime);
    g.cancelScheduledValues(t);
    g.setTargetAtTime(Math.pow(10, -db / 20), t, 0.012);
    g.setTargetAtTime(1, t + hold, rec);
  }

  bus(b: Bus): GainNode | null {
    return this.ctx ? this.buses[b] : null;
  }

  /** Tek seferlik ses çal; çalan kaynağı döndürür (geçiş seslerinde sonradan kısmak için). */
  play(id: SoundId, bus: Bus, o: PlayOpts = {}): AudioBufferSourceNode | null {
    const ctx = this.ctx;
    if (!ctx || !this.audible(bus)) return null;
    if (bus === 'world' && !o.important && this.active >= MAX_ONESHOTS) return null;
    const smp = this.sample(id);
    if (!smp) return null;
    const src = ctx.createBufferSource();
    src.buffer = smp.buffer;
    if (o.rate) src.playbackRate.value = o.rate;
    let node: AudioNode = src;
    if (o.lowpass !== undefined && o.lowpass < 16000) {
      const f = ctx.createBiquadFilter();
      f.type = 'lowpass';
      f.frequency.value = Math.max(80, o.lowpass);
      f.Q.value = 0.5;
      node.connect(f);
      node = f;
    }
    const g = ctx.createGain();
    g.gain.value = (o.gain ?? 1) * BASE_GAIN[id];
    node.connect(g);
    node = g;
    if ((o.pan || o.panTo !== undefined) && ctx.createStereoPanner) {
      const p = ctx.createStereoPanner();
      const clamp = (v: number): number => Math.min(1, Math.max(-1, v));
      p.pan.value = clamp(o.pan ?? 0);
      if (o.panTo !== undefined && o.panAt !== undefined) {
        p.pan.setValueAtTime(clamp(o.pan ?? 0), Math.max(o.when ?? 0, ctx.currentTime));
        p.pan.linearRampToValueAtTime(clamp(o.panTo), o.panAt);
      }
      node.connect(p);
      node = p;
    }
    node.connect(this.buses[bus]);
    if (o.reverb && this.reverbIn) {
      const send = ctx.createGain();
      send.gain.value = o.reverb;
      node.connect(send);
      send.connect(this.reverbIn);
    }
    if (bus === 'world') this.active++;
    const end = node;
    src.onended = () => {
      if (bus === 'world') this.active--;
      end.disconnect();
    };
    const at = Math.max(o.when ?? 0, ctx.currentTime);
    const cut = o.slice ? pick(smp.bank) : null;
    if (cut) src.start(at, cut.start, cut.len);
    else src.start(at, smp.loopStart + Math.max(0, o.offset ?? 0));
    return src;
  }

  /**
   * Bankadan rastgele tek bir sesi verilen düğüme çal (silah serisinin kendi süzgeci, düzeyi ve yönü olan zinciri). Bankası olmayan
   * ya da yüklenmemiş kayıtta false.
   */
  playSlice(id: SoundId, dest: AudioNode, o: SliceOpts = {}): boolean {
    const ctx = this.ctx;
    if (!ctx || !this.audible('world')) return false;
    const smp = this.sample(id);
    const cut = pick(smp?.bank);
    if (!smp || !cut) return false;
    const src = ctx.createBufferSource();
    src.buffer = smp.buffer;
    if (o.rate) src.playbackRate.value = o.rate;
    const g = ctx.createGain();
    g.gain.value = (o.gain ?? 1) * BASE_GAIN[id];
    src.connect(g);
    g.connect(dest);
    src.onended = () => g.disconnect();
    src.start(Math.max(o.when ?? 0, ctx.currentTime), cut.start, cut.len);
    return true;
  }

  /** Ekran açık kaldıkça dönen ortam sesi (görünüm açılışındaki hangar rüzgârı): yavaşça açılır, stop ile söner. */
  ambience(id: SoundId, bus: Bus, fadeIn = 0.8): Ambience | null {
    const ctx = this.ctx;
    if (!ctx || !this.audible(bus)) return null;
    const smp = this.sample(id);
    if (!smp) return null;
    const src = ctx.createBufferSource();
    src.buffer = smp.buffer;
    src.loop = true;
    src.loopStart = smp.loopStart;
    src.loopEnd = smp.loopEnd;
    const g = ctx.createGain();
    const now = ctx.currentTime;
    g.gain.setValueAtTime(0, now);
    g.gain.linearRampToValueAtTime(BASE_GAIN[id], now + fadeIn);
    src.connect(g);
    g.connect(this.buses[bus]);
    src.onended = () => g.disconnect();
    src.start(now, smp.loopStart);
    let on = true;
    return {
      stop: (release = 0.35) => {
        if (!on) return;
        on = false;
        const t = ctx.currentTime;
        const v = g.gain.value;
        g.gain.cancelScheduledValues(t);
        g.gain.setValueAtTime(v, t);
        g.gain.linearRampToValueAtTime(0, t + release);
        src.stop(t + release + 0.05);
      },
    };
  }

  /** Düğme tıklaması: birincil düğmede daha tok bir şalter. Etiketli onay kutusu iki tıklama üretir: tekine ses. */
  private uiClick(e: Event): void {
    const el = (e.target as HTMLElement | null)?.closest<HTMLElement>('button, .mm-mapcard, .news-card, label.check, [data-sv]');
    if (!el || (el as HTMLButtonElement).disabled) return;
    const now = performance.now();
    if (now - this.lastUi < 60) return;
    this.lastUi = now;
    this.play(el.classList.contains('primary') ? 'tap' : 'click', 'ui');
  }
}

export const sound = new SoundEngine();
