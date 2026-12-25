// Anket penceresinin sahnesi (ui/poll.ts): sabah pistinde arkadan bir M42. Kulesi oyuncunun işaretlediği yere döner, oy verilince
// seçeneğe kısa bir seri atar. 3B sahne değil, oyunun kendi modelinden ve namlu alevinden önceden çekilmiş kareler (public/anket):
// ucuz, telefonda da akıcı. `taret` 21 açı (−50…+50°, 5° arayla), yalnız arka plandan ayrılan pikseller; aradaki açıları pollTurret.ts çizer; `fl`/`fr` iki uç açıda ateş.
// Bütün ölçüler 1280×720'lik çekime göre; arka plan iki yana 640 px daha uzanır (yatay telefonda pencere çok geniş).

import { PollTurret } from './pollTurret';

const W = 1280;
const H = 720;
const SIDE = 640;
const TURRET = { x: 344, y: 308, w: 592, h: 412, cols: 6, keys: 21, side: SIDE } as const;
const FIRE = { x: [176, 704], y: 200, w: 400, h: 300, cols: 7, frames: 24, fps: 30 } as const;
/** Atışların anı (ateş karelerindeki alevlerle aynı) ve hangi namludan çıktığı. */
const SHOTS = [0.05, 0.3, 0.55] as const;
/** Merminin namludan seçeneğe varışı (sn). */
const FLIGHT = 0.12;
/** Kulenin açısı AIM satırıyla ölçülür (kesirli): 0 en sol (−50°), 40 en sağ; satır başına 2,5°. */
const LAST = 40;
/** Dönüşün ağırlığı (sn; kalkış ve duruş yumuşar) ve en yüksek hızı (satır/sn). */
const EASE = 0.2;
const SPEED = 48;
/** Açı başına (2,5°) sol ve sağ namlu ucu, namlu doğrultusunda uzak bir nokta: [x, y, x, y, uzak x, uzak y] */
const AIM: readonly (readonly number[])[] = [
  [361, 412, 385, 411, -912, -936], [376, 402, 402, 401, -790, -977], [391, 393, 417, 392, -678, -1016], [406, 384, 433, 384, -573, -1053],
  [421, 376, 449, 375, -475, -1088], [436, 369, 464, 369, -382, -1120], [450, 363, 479, 362, -295, -1152], [464, 357, 493, 357, -213, -1183],
  [478, 352, 507, 352, -134, -1212], [491, 347, 522, 347, -59, -1240], [504, 343, 535, 343, 14, -1265], [518, 338, 549, 338, 83, -1289],
  [530, 335, 561, 335, 150, -1312], [542, 332, 573, 332, 216, -1331], [555, 330, 587, 330, 278, -1349], [566, 328, 598, 328, 340, -1364],
  [578, 326, 610, 327, 401, -1376], [590, 325, 622, 325, 460, -1387], [601, 324, 633, 324, 519, -1394], [612, 324, 645, 324, 577, -1398],
  [624, 324, 656, 324, 636, -1399], [635, 324, 668, 324, 693, -1398], [647, 324, 679, 324, 752, -1393], [658, 325, 690, 325, 811, -1386],
  [670, 327, 702, 326, 870, -1375], [682, 328, 714, 328, 931, -1362], [693, 330, 725, 330, 992, -1346], [707, 332, 738, 332, 1056, -1329],
  [719, 335, 750, 335, 1121, -1308], [731, 338, 762, 338, 1188, -1286], [745, 343, 776, 343, 1257, -1262], [758, 347, 789, 347, 1329, -1236],
  [773, 352, 802, 352, 1404, -1208], [787, 357, 816, 357, 1482, -1179], [801, 362, 830, 363, 1566, -1148], [816, 369, 844, 369, 1652, -1116],
  [831, 375, 859, 376, 1744, -1082], [847, 384, 874, 384, 1842, -1048], [863, 392, 889, 393, 1947, -1011], [878, 401, 904, 402, 2059, -971],
  [895, 411, 919, 412, 2179, -930],
];

type Pt = { x: number; y: number };
type Box = { x: number; y: number; w: number; h: number };
type Hit = { at: number; x: number; y: number; seed: number };
type Salvo = { side: 0 | 1; t: number; from: Pt[]; to: Pt[]; done: number; onHit: (i: number) => void; end: () => void };

export class PollScene {
  /** Kuleyi çizen: WebGL (her açı) ya da, kurulamazsa, 2B en yakın kare. */
  private turret: PollTurret | null = null;
  private bg: CanvasRenderingContext2D | null = null;
  private readonly fx: CanvasRenderingContext2D;
  private stopped = false;
  private img: Record<'zemin' | 'taret' | 'fl' | 'fr', HTMLImageElement> | null = null;
  private raf = 0;
  private last = 0;
  private time = 0;
  /** Sahnenin ekrandaki yeri: çekim pikseli → tuval (CSS px). */
  private k = 1;
  private ox = 0;
  private oy = 0;
  private cw = 0;
  private ch = 0;
  private dpr = 1;
  /** Kulenin açısı ve dönüş hızı (AIM satırı). */
  private cur = LAST / 2;
  private vel = 0;
  private drawn = NaN;
  private pointer: Pt | null = null;
  private lockAt: { side: 0 | 1; c: Pt } | null = null;
  private sight = 0;
  private sightAt: Pt = { x: 0, y: 0 };
  private salvo: Salvo | null = null;
  private hits: Hit[] = [];
  private fxDirty = false;
  private readonly calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  constructor(private readonly bgEl: HTMLCanvasElement, private readonly fxEl: HTMLCanvasElement) {
    this.fx = fxEl.getContext('2d')!;
  }

  async load(): Promise<void> {
    const get = async (n: string): Promise<HTMLImageElement> => {
      const i = new Image();
      i.src = `${import.meta.env.BASE_URL}anket/${n}.webp`;
      await i.decode();
      return i;
    };
    const [zemin, taret, fl, fr] = await Promise.all(['zemin', 'taret', 'fl', 'fr'].map(get));
    if (this.stopped) return;
    this.turret = await PollTurret.create(this.bgEl, `${import.meta.env.BASE_URL}anket/kule.bin`, zemin, taret, TURRET);
    if (this.stopped) {
      this.turret?.dispose();
      return;
    }
    if (!this.turret) this.bg = this.bgEl.getContext('2d');
    this.img = { zemin, taret, fl, fr };
    this.drawn = NaN;
  }

  start(): void {
    this.resize();
    this.last = performance.now();
    cancelAnimationFrame(this.raf);
    const step = (now: number): void => {
      this.raf = requestAnimationFrame(step);
      const dt = Math.min(0.05, (now - this.last) / 1000);
      this.last = now;
      this.tick(dt);
    };
    this.raf = requestAnimationFrame(step);
  }

  /** Pencere kapandı: kareler bellekten düşsün. Süren seri tamamlanmış sayılır. */
  stop(): void {
    this.stopped = true;
    cancelAnimationFrame(this.raf);
    this.raf = 0;
    this.finish();
    this.img = null;
    this.turret?.dispose();
    this.turret = null;
    this.bgEl.width = this.fxEl.width = 1;
  }

  resize(): void {
    this.cw = this.bgEl.clientWidth;
    this.ch = this.bgEl.clientHeight;
    if (!this.cw || !this.ch) return;
    this.dpr = Math.min(2, window.devicePixelRatio || 1);
    for (const c of [this.bgEl, this.fxEl]) {
      c.width = Math.round(this.cw * this.dpr);
      c.height = Math.round(this.ch * this.dpr);
    }
    // Kule altta ortada; geniş ve basık pencerede gök de görünsün diye sahne küçülür, yanları geniş arka plan doldurur
    this.k = Math.max(this.cw / (W + 2 * SIDE), this.ch / H, Math.min(this.cw / W, this.ch / (0.8 * H)));
    this.ox = this.cw / 2 - (W / 2) * this.k;
    this.oy = this.ch - H * this.k;
    this.drawn = NaN;
    this.fxDirty = true;
  }

  /** İmleç ya da parmak (sahnenin CSS pikseli); null: sahneden çıktı. */
  aim(p: Pt | null): void {
    this.pointer = p;
  }

  /** Seçilen seçeneğe kilitlen (kutusu sahnenin CSS pikseliyle); null: serbest. */
  lock(side: 0 | 1 | null, box?: Box): void {
    this.lockAt = side === null || !box ? null : { side, c: { x: box.x + box.w / 2, y: box.y + box.h / 2 } };
    this.fxDirty = true;
  }

  /** Seçeneğe üç atış; her isabette onHit, sonunda söz tutulur. Azaltılmış harekette hemen biter. */
  fire(side: 0 | 1, box: Box, onHit: (i: number) => void): Promise<void> {
    this.finish();
    if (this.calm || !this.img || !this.raf) {
      onHit(SHOTS.length - 1);
      return Promise.resolve();
    }
    const a = AIM[side ? LAST : 0];
    const from = SHOTS.map((_, i) => this.toScreen(a[(i % 2) * 2], a[(i % 2) * 2 + 1]));
    const far = this.toScreen(a[4], a[5]);
    // İsabetler namlu doğrultusunda, resmin içinde alttan yukarı üç yerde; doğrultu resmin dışına düşerse içine çekilir
    const to = from.map((f, i) => {
      const y = box.y + box.h * (0.64 - 0.16 * i);
      const x = f.x + ((y - f.y) * (far.x - f.x)) / (far.y - f.y);
      return { x: Math.min(box.x + box.w * 0.84, Math.max(box.x + box.w * 0.16, x)), y };
    });
    return new Promise((end) => {
      this.salvo = { side, t: -1, from, to, done: 0, onHit, end };
    });
  }

  private finish(): void {
    const s = this.salvo;
    this.salvo = null;
    if (!s) return;
    if (s.done < SHOTS.length) s.onHit(SHOTS.length - 1);
    s.end();
  }

  private toScreen(x: number, y: number): Pt {
    return { x: this.ox + x * this.k, y: this.oy + y * this.k };
  }

  /** Namlusu bu noktaya bakan açı: nokta hangi iki doğrultunun arasındaysa oranla (kesirli; kule işaretçiyi basamaksız izler). */
  private angleFor(p: Pt): number {
    const x = (p.x - this.ox) / this.k;
    const y = Math.min(300, (p.y - this.oy) / this.k);
    let prev = 0;
    for (let i = 0; i <= LAST; i++) {
      const a = AIM[i];
      const mx = (a[0] + a[2]) / 2;
      const dx = a[4] - mx;
      const dy = a[5] - a[1];
      // Doğrultunun solunda eksi, sağında artı
      const d = ((y - a[1]) * dx - (x - mx) * dy) / Math.hypot(dx, dy);
      if (d <= 0) return i ? i - 1 + prev / (prev - d) : 0;
      prev = d;
    }
    return LAST;
  }

  private tick(dt: number): void {
    if (!this.img) return;
    this.time += dt;
    const s = this.salvo;
    // Hedef: ateş ve seçim uç açıda; yoksa imleç; o da yoksa kule yavaşça ufku tarar
    const want = s ? (s.side ? LAST : 0) : this.pointer ? this.angleFor(this.pointer) : this.lockAt ? (this.lockAt.side ? LAST : 0)
      : this.calm ? LAST / 2 : LAST / 2 + 13 * Math.sin(this.time * 0.55);
    if (this.calm) this.cur = want;
    else this.turn(want, dt);
    if (this.cur !== this.drawn) this.drawTurret();
    if (s && s.t < 0 && Math.abs(want - this.cur) < 0.12) s.t = 0;
    else if (s && s.t >= 0) s.t += dt;
    this.drawFx(dt);
  }

  /** Kritik sönümlü yay: durmadan hızlanır, hedefe yavaşlayarak oturur, geçip geri gelmez. */
  private turn(want: number, dt: number): void {
    const w = 2 / EASE;
    const off = Math.max(-SPEED * EASE, Math.min(SPEED * EASE, this.cur - want));
    const q = w * dt;
    const e = 1 / (1 + q + 0.48 * q * q + 0.235 * q * q * q);
    const a = (this.vel + w * off) * dt;
    this.vel = (this.vel - w * a) * e;
    this.cur += (off + a) * e - off;
    if (Math.abs(want - this.cur) < 0.004 && Math.abs(this.vel) < 0.05) {
      this.cur = want;
      this.vel = 0;
    }
  }

  private drawTurret(): void {
    this.drawn = this.cur;
    if (this.turret) {
      this.turret.draw(this.cur * 2.5 - 50, { k: this.k, ox: this.ox, oy: this.oy, w: this.cw, h: this.ch });
      return;
    }
    const g = this.bg;
    if (!g) return;
    const { zemin, taret } = this.img!;
    const f = Math.round((this.cur / LAST) * (TURRET.keys - 1));
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.imageSmoothingQuality = 'high';
    g.drawImage(zemin, this.ox - SIDE * this.k, this.oy, (W + 2 * SIDE) * this.k, H * this.k);
    g.drawImage(taret, (f % TURRET.cols) * TURRET.w, Math.floor(f / TURRET.cols) * TURRET.h, TURRET.w, TURRET.h,
      this.ox + TURRET.x * this.k, this.oy + TURRET.y * this.k, TURRET.w * this.k, TURRET.h * this.k);
  }

  private drawFx(dt: number): void {
    const s = this.salvo;
    const aimed = !s && !!(this.pointer ?? this.lockAt);
    this.sight = Math.max(0, Math.min(1, this.sight + (aimed ? dt : -dt) * 6));
    if (!s && !this.hits.length && !this.sight && !this.fxDirty) return;
    this.fxDirty = !!s || this.hits.length > 0 || this.sight > 0;
    const g = this.fx;
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, this.cw, this.ch);
    if (this.sight > 0) this.drawSight(g, dt);
    if (s && s.t >= 0) this.drawSalvo(g, s);
    this.hits = this.hits.filter((h) => this.time - h.at < 0.7);
    for (const h of this.hits) this.drawHit(g, h);
  }

  /** Uçaksavar topunun halka nişangâhı: iç içe halkalar, aralarında dört tel. */
  private drawSight(g: CanvasRenderingContext2D, dt: number): void {
    const at = this.pointer ?? this.lockAt?.c;
    if (at) {
      const q = this.sight < 0.2 ? 1 : Math.min(1, dt * 18);
      this.sightAt = { x: this.sightAt.x + (at.x - this.sightAt.x) * q, y: this.sightAt.y + (at.y - this.sightAt.y) * q };
    }
    const { x, y } = this.sightAt;
    const locked = !!this.lockAt && !this.pointer;
    const r = Math.max(15, Math.min(26, this.ch * 0.05)) * (locked ? 1 : 1.15);
    g.save();
    g.globalAlpha = this.sight * (locked ? 0.95 : 0.8);
    g.translate(x, y);
    const path = (): void => {
      g.beginPath();
      for (const q of [1, 0.52]) {
        g.moveTo(r * q, 0);
        g.arc(0, 0, r * q, 0, Math.PI * 2);
      }
      for (let i = 0; i < 4; i++) {
        const c = Math.cos((i * Math.PI) / 2);
        const n = Math.sin((i * Math.PI) / 2);
        g.moveTo(c * r * 0.2, n * r * 0.2);
        g.lineTo(c * r * 1.22, n * r * 1.22);
      }
    };
    path();
    g.lineWidth = 4.2;
    g.strokeStyle = 'rgba(20, 22, 23, 0.72)';
    g.stroke();
    path();
    g.lineWidth = 1.5;
    g.strokeStyle = locked ? '#f0c67c' : '#f3ecd6';
    g.stroke();
    g.restore();
  }

  private drawSalvo(g: CanvasRenderingContext2D, s: Salvo): void {
    const { fl, fr } = this.img!;
    const f = Math.floor(s.t * FIRE.fps);
    if (f < FIRE.frames) {
      g.globalAlpha = Math.min(1, (FIRE.frames - f) / 5);
      g.drawImage(s.side ? fr : fl, (f % FIRE.cols) * FIRE.w, Math.floor(f / FIRE.cols) * FIRE.h, FIRE.w, FIRE.h,
        this.ox + FIRE.x[s.side] * this.k, this.oy + FIRE.y * this.k, FIRE.w * this.k, FIRE.h * this.k);
      g.globalAlpha = 1;
    }
    SHOTS.forEach((t0, i) => {
      const q = (s.t - t0) / FLIGHT;
      const a = s.from[i];
      const b = s.to[i];
      if (q >= 0 && q < 1) {
        // İzli mermi: ucu parlak, arkası sönen kısa iz
        const at = (v: number): Pt => ({ x: a.x + (b.x - a.x) * v, y: a.y + (b.y - a.y) * v });
        const head = at(q);
        const tail = at(Math.max(0, q - 0.38));
        const c = g.createLinearGradient(tail.x, tail.y, head.x, head.y);
        c.addColorStop(0, 'rgba(255, 196, 104, 0)');
        c.addColorStop(1, 'rgba(255, 238, 196, 1)');
        g.lineCap = 'round';
        g.strokeStyle = c;
        for (const [w, o] of [[7, 0.28], [2.6, 1]] as const) {
          g.globalAlpha = o;
          g.lineWidth = w;
          g.beginPath();
          g.moveTo(tail.x, tail.y);
          g.lineTo(head.x, head.y);
          g.stroke();
        }
        g.globalAlpha = 1;
      }
      if (q >= 1 && s.done === i) {
        s.done = i + 1;
        this.hits.push({ at: this.time, x: b.x, y: b.y, seed: i * 7 + 3 });
        s.onHit(i);
      }
    });
    if (s.done >= SHOTS.length && f >= FIRE.frames) this.finish();
  }

  /** İsabet: kısa parıltı, saçılan kıvılcım çizgileri, dağılan toz. */
  private drawHit(g: CanvasRenderingContext2D, h: Hit): void {
    const t = this.time - h.at;
    const u = Math.max(0.6, Math.min(1.2, this.ch / 460));
    const dust = Math.min(1, t / 0.7);
    const r = (10 + 34 * Math.sqrt(dust)) * u;
    const c = g.createRadialGradient(h.x, h.y - 10 * dust, 0, h.x, h.y - 10 * dust, r);
    c.addColorStop(0, `rgba(214, 200, 180, ${0.5 * (1 - dust)})`);
    c.addColorStop(1, 'rgba(214, 200, 180, 0)');
    g.fillStyle = c;
    g.fillRect(h.x - r, h.y - r - 10, r * 2, r * 2 + 10);
    if (t < 0.09) {
      const f = g.createRadialGradient(h.x, h.y, 0, h.x, h.y, 26 * u);
      f.addColorStop(0, `rgba(255, 246, 220, ${1 - t / 0.09})`);
      f.addColorStop(1, 'rgba(255, 190, 96, 0)');
      g.fillStyle = f;
      g.fillRect(h.x - 26 * u, h.y - 26 * u, 52 * u, 52 * u);
    }
    if (t < 0.4) {
      g.lineCap = 'round';
      for (let i = 0; i < 12; i++) {
        const n = Math.abs(Math.sin((h.seed + i) * 12.9898) * 43758.5453) % 1;
        const m = Math.abs(Math.sin((h.seed + i) * 78.233) * 12543.123) % 1;
        const an = (i / 12) * Math.PI * 2 + n * 0.6;
        const v = (90 + 190 * m) * u;
        const p = (q: number): Pt => ({ x: h.x + Math.cos(an) * v * q, y: h.y + Math.sin(an) * v * q + 260 * u * q * q });
        const a = p(Math.max(0, t - 0.045));
        const b = p(t);
        g.strokeStyle = `rgba(255, ${Math.round(226 - 90 * (t / 0.4))}, ${Math.round(150 - 90 * (t / 0.4))}, ${1 - t / 0.4})`;
        g.lineWidth = 1.7 * u;
        g.beginPath();
        g.moveTo(a.x, a.y);
        g.lineTo(b.x, b.y);
        g.stroke();
      }
    }
  }
}
