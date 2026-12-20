// Simülasyonun tohumlu rastgele sayı üreteci ve etkin bağlamı (çok oyunculu kilit adım için determinizm).
// - Her dünyanın kendi üreteci (world.rng, sfc32) ve kimlik sayaçları (world.ids) var; durumları kayda yazılır.
// - Dünya, adımda (world.step) ve komutta (world.run) kendini etkin bağlam yapar; simülasyon kodu rnd(), rand(), gauss(),
//   pick(), shuffle() ve nextSimId() ile etkin dünyanınkini kullanır. Aynı süreçteki iki dünya (ikiz denemesi) birbirinin
//   durumuna dokunamaz: bağlam her girişte değişir.
// - Bağlam dışında (arayüz, çizim, önizleme) rnd() simülasyonun üretecine dokunmaz, Math.random döner; geliştirmede bu
//   çağrı bir kez yığın iziyle yazılır (simGuard): simülasyon durumunu değiştiren bir yol bağlam dışında kalmış olabilir.
// Math.random simülasyonda kullanılmaz; arayüz ve çizim kendi rastgeleliği için Math.random'ı (core/math rand, gauss) kullanır.

/** sfc32 (Chris Doty-Humphrey): 128 bit durum, 32 bit çıktı; yalnız 32 bitlik tamsayı işlemleri (her motorda aynı). */
export class Rng {
  private a = 0;
  private b = 0;
  private c = 0;
  private d = 1;

  constructor(seed = 0) {
    this.seed(seed);
  }

  /** splitmix32 ile 32 bitlik tohumdan durum. */
  seed(seed: number): void {
    let s = seed >>> 0;
    const mix = (): number => {
      s = (s + 0x9e3779b9) | 0;
      let z = s;
      z = Math.imul(z ^ (z >>> 16), 0x85ebca6b);
      z = Math.imul(z ^ (z >>> 13), 0xc2b2ae35);
      return (z ^ (z >>> 16)) | 0;
    };
    this.a = mix();
    this.b = mix();
    this.c = mix();
    this.d = 1;
    for (let i = 0; i < 12; i++) this.u32();
  }

  u32(): number {
    const t = (((this.a + this.b) | 0) + this.d) | 0;
    this.d = (this.d + 1) | 0;
    this.a = this.b ^ (this.b >>> 9);
    this.b = (this.c + (this.c << 3)) | 0;
    this.c = (this.c << 21) | (this.c >>> 11);
    this.c = (this.c + t) | 0;
    return t >>> 0;
  }

  /** [0, 1) */
  next(): number {
    return this.u32() / 4294967296;
  }

  getState(): [number, number, number, number] {
    return [this.a, this.b, this.c, this.d];
  }

  setState(s: readonly number[]): void {
    this.a = s[0] | 0;
    this.b = s[1] | 0;
    this.c = s[2] | 0;
    this.d = s[3] | 0;
  }
}

/** Dünyanın kimlik sayaçları: sıradaki kimlik. Kayda yazılır; yeni dünya 1'den başlar. */
export interface SimIds {
  aircraft: number;
  flight: number;
  structure: number;
  airframe: number;
  crew: number;
}

export function newSimIds(): SimIds {
  return { aircraft: 1, flight: 1, structure: 1, airframe: 1, crew: 1 };
}

/** Simülasyon bağlamı (World bunu uygular). */
export interface SimCtx {
  readonly rng: Rng;
  ids: SimIds;
}

let cur: SimCtx | null = null;
/** Bağlam dışında kurulan varlıkların kimliği için: en son kurulan ya da etkin olan dünya (tek dünyalı araçlar böyle çalışır). */
let last: SimCtx | null = null;
const LOOSE_IDS = newSimIds();

export function noteWorld(ctx: SimCtx): void {
  last = ctx;
}

/** fn'i ctx bağlamında çalıştırır (iç içe girilebilir). */
export function inSim<T>(ctx: SimCtx, fn: () => T): T {
  const prev = cur;
  cur = ctx;
  last = ctx;
  try {
    return fn();
  } finally {
    cur = prev;
  }
}

/** Etkin bağlam (yoksa null). */
export function simContext(): SimCtx | null {
  return cur;
}

// ---------------------------------------------------------------------------------------------------------------------
// Bağlam dışı kullanım bekçisi

export type SimGuardMode = 'off' | 'warn' | 'throw';
let guard: SimGuardMode = (() => {
  try {
    return import.meta.env?.DEV ? 'warn' : 'off';
  } catch {
    return 'off';
  }
})();
const reported = new Set<string>();
let outsideCount = 0;

/** Bekçi: 'warn' her farklı çağrı yerini bir kez yığın iziyle yazar, 'throw' hata atar (denemeler için). */
export function setSimGuard(mode: SimGuardMode): void {
  guard = mode;
}

/** Bağlam dışındaki çağrı sayısı (denemeler için). */
export function simGuardCount(): number {
  return outsideCount;
}

function outside(what: string): void {
  outsideCount++;
  if (guard === 'off') return;
  const stack = new Error().stack ?? '';
  if (guard === 'throw') throw new Error(`simülasyon ${what} bağlam dışında (world.step / world.run)\n${stack}`);
  // Aynı çağrı yeri bir kez: yığının ilk satırları anahtar
  const key = stack.split('\n').slice(2, 6).join('\n');
  if (reported.has(key) || reported.size > 50) return;
  reported.add(key);
  console.warn(`[determinizm] simülasyon ${what} world.step / world.run dışında çağrıldı: ${stack}`);
}

// ---------------------------------------------------------------------------------------------------------------------
// Simülasyonun rastgeleliği

/** [0, 1): etkin dünyanın üreteci (bağlam dışında Math.random; simülasyon üretecine dokunmaz). */
export function rnd(): number {
  if (cur) return cur.rng.next();
  outside('rastgele sayısı');
  return Math.random();
}

export function rand(a: number, b: number): number {
  return a + rnd() * (b - a);
}

/** Yaklaşık normal dağılımlı (ortalama 0, sapma ~1). */
export function gauss(): number {
  return (rnd() + rnd() + rnd() - 1.5) * 2;
}

/** 0 … n−1 */
export function rndInt(n: number): number {
  return Math.floor(rnd() * n);
}

export function pick<T>(list: readonly T[]): T {
  return list[Math.floor(rnd() * list.length)];
}

/** Fisher–Yates, yerinde. */
export function shuffle<T>(list: T[]): T[] {
  for (let i = list.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    const t = list[i];
    list[i] = list[j];
    list[j] = t;
  }
  return list;
}

/** Sıradaki kimlik (etkin dünyanın sayacından; bağlam dışında en son dünyanınkinden). */
export function nextSimId(kind: keyof SimIds): number {
  const ctx = cur ?? last;
  if (!cur) outside(`kimliği (${kind})`);
  const ids = ctx ? ctx.ids : LOOSE_IDS;
  return ids[kind]++;
}

/** Kayıttan gelen kimliğin üstüne çıkar (sayaç geri gitmez). */
export function reserveSimId(kind: keyof SimIds, used: number): void {
  const ctx = cur ?? last;
  const ids = ctx ? ctx.ids : LOOSE_IDS;
  if (ids[kind] <= used) ids[kind] = used + 1;
}

/** Sıradaki kimliği tüketmeden okur. */
export function peekSimId(kind: keyof SimIds): number {
  const ctx = cur ?? last;
  return (ctx ? ctx.ids : LOOSE_IDS)[kind];
}

/** Simülasyon dışı rastgelelik (arayüz, önizleme): bilerek Math.random. */
export const uiRandom = (): number => Math.random();

/** Yeni harekât tohumu: tarayıcıda kriptografik, yoksa Math.random. */
export function freshSeed(): number {
  const c = (globalThis as { crypto?: { getRandomValues?: (a: Uint32Array) => Uint32Array } }).crypto;
  if (c?.getRandomValues) return c.getRandomValues(new Uint32Array(1))[0];
  return Math.floor(Math.random() * 4294967296) >>> 0;
}

/** 32 bitlik FNV-1a (eski kayıtta tohum yerine). */
export function hashSeed(text: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193);
  return h >>> 0;
}
