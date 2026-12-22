// dmath denetiminin ortak parçası: Node (dmath_dene.ts) ve tarayıcılar (motorlar.mjs) aynı girdileri üretir.
// Girdiler motor bağımsızdır (32 bitlik tohumlu üreteç + kesin işlemler); her işlevin çıktısının özeti her motorda aynı çıkmalı.
import * as dm from '../../src/sim/dmath';

const F = new Float64Array(1);
const U = new Uint32Array(F.buffer);
const B = new BigInt64Array(F.buffer);
const LE = (() => {
  F[0] = 1;
  return U[1] === 0x3ff00000;
})();

function bitsToDouble(hi: number, lo: number): number {
  U[LE ? 1 : 0] = hi;
  U[LE ? 0 : 1] = lo;
  return F[0];
}

/** sfc32: girdi üretimi için (simülasyonun üreteci değil). */
function makeRng(seed: number): () => number {
  let a = 0x9e3779b9;
  let b = 0x243f6a88;
  let c = 0xb7e15162;
  let d = seed | 0;
  const next = (): number => {
    const t = (((a + b) | 0) + d) | 0;
    d = (d + 1) | 0;
    a = b ^ (b >>> 9);
    b = (c + (c << 3)) | 0;
    c = (c << 21) | (c >>> 11);
    c = (c + t) | 0;
    return t >>> 0;
  };
  for (let i = 0; i < 15; i++) next();
  return next;
}

const PI = 3.141592653589793;
const EDGES = [
  0, -0, 5e-324, -5e-324, 2.2250738585072014e-308, -2.2250738585072014e-308, 2.225073858507201e-308, 1.7976931348623157e308,
  -1.7976931348623157e308, Infinity, -Infinity, NaN, 1, -1, 0.5, -0.5, 2, -2, 3, -3, 10, 0.1, 1e-300, 1e300, -1e300, 1e-20, 7e-9, 1.5e-8,
  PI / 4, PI / 2, PI, 1.5 * PI, 2 * PI, -PI / 2, -PI, 0.85546875, 0.855, 2.426, 2.4262657165527344, 105414350, 105414360, 1e8, 1e9, 1e15,
  1e22, 2 ** 52, 2 ** 53, 2 ** 31, 2 ** 31 - 1, 2 ** 1023, 2 ** -1022, 2 ** -1074, 0.126, 0.125, 0.7853981633974483, 709.782712893384,
  709.79, -745.1332191019411, -745.2, 0.34657359027997264, 1.0397207708399179, 1.0000000000000002, 0.9999999999999999, 4.2559, 1.3,
];

type Gen = (r: () => number) => number;
const u01 = (r: () => number): number => r() / 4294967296;
const sym = (r: () => number): number => u01(r) * 2 - 1;
const genBits: Gen = (r) => bitsToDouble(r(), r());
const genSmall: Gen = (r) => sym(r) * 2 ** -(r() % 61);
const genUnit: Gen = (r) => sym(r);
const genMid: Gen = (r) => sym(r) * 10;
const genBig: Gen = (r) => sym(r) * 1e6;
const genHuge: Gen = (r) => (r() & 1 ? 1 : -1) * (1 + u01(r)) * 2 ** (20 + (r() % 1004));
const genPi2: Gen = (r) => {
  const k = (r() % 20001) - 10000;
  const base = k * (PI / 2);
  const m = r() % 4;
  if (m === 0) return base;
  if (m === 1) return base + sym(r) * 1e-6;
  if (m === 2) return base * (1 + sym(r) * 2 ** -50);
  return base + sym(r) * 1e-12;
};
const genNear1: Gen = (r) => 1 + sym(r) * 2 ** -(1 + (r() % 52));
const genInt: Gen = (r) => (r() % 200001) - 100000;
const genPos: Gen = (r) => u01(r) * 2 ** ((r() % 80) - 40);

function mix(gens: Gen[]): Gen {
  return (r) => gens[r() % gens.length](r);
}

const UNARY_ALL = mix([genBits, genSmall, genUnit, genMid, genBig, genHuge, genPi2, genNear1, genInt]);
const UNARY: Record<string, { f: (x: number) => number; m: (x: number) => number; gen: Gen }> = {
  sin: { f: dm.sin, m: Math.sin, gen: UNARY_ALL },
  cos: { f: dm.cos, m: Math.cos, gen: UNARY_ALL },
  tan: { f: dm.tan, m: Math.tan, gen: UNARY_ALL },
  asin: { f: dm.asin, m: Math.asin, gen: mix([genUnit, genUnit, genSmall, genNear1, genBits, (r) => 1 - u01(r) * 2 ** -(r() % 53)]) },
  acos: { f: dm.acos, m: Math.acos, gen: mix([genUnit, genUnit, genSmall, genNear1, genBits, (r) => -1 + u01(r) * 2 ** -(r() % 53)]) },
  atan: { f: dm.atan, m: Math.atan, gen: UNARY_ALL },
  exp: { f: dm.exp, m: Math.exp, gen: mix([genUnit, genMid, (r) => sym(r) * 750, genSmall, genBits, (r) => sym(r) * 40]) },
  log: { f: dm.log, m: Math.log, gen: mix([genPos, genNear1, genBits, genHuge, genMid, genSmall]) },
  log2: { f: dm.log2, m: Math.log2, gen: mix([genPos, genNear1, genBits, genHuge, genMid, genSmall, (r) => 2 ** ((r() % 2098) - 1074)]) },
  // Yaklaşık sinüs (salınımlar için) ve denetim açıları: Math.*'tan ayrışmaları beklenir, özetleri motorlarda aynı olmalı
  wave: { f: dm.wave, m: Math.sin, gen: mix([genUnit, genMid, (r) => sym(r) * 1e6]) },
  acosFast: { f: dm.acosFast, m: Math.acos, gen: mix([genUnit, genUnit, genSmall, genNear1, genBits, (r) => -1 + u01(r) * 2 ** -(r() % 53)]) },
};

const POW_EXPS = [1.3, 1.6, 0.75, 6, 1.8, 4.2559, 1.5, 4, 0.19, -1.5, 2, 0.5, 3, -1, -2, 1 / 3, 2.5, 0.25, 5.2559];
const genPowPair = (r: () => number): [number, number] => {
  const m = r() % 9;
  if (m === 0) return [u01(r) * 10, sym(r) * 10];
  if (m === 1) return [genNear1(r), sym(r) * 2 ** (r() % 40)];
  if (m === 2) return [(r() % 61) - 30 + (r() & 1 ? 0 : 0.5), (r() % 61) - 30];
  if (m === 3) return [u01(r), POW_EXPS[r() % POW_EXPS.length]];
  if (m === 4) return [genBits(r), genBits(r)];
  if (m === 5) return [genPos(r), sym(r) * 300];
  if (m === 6) return [u01(r) * 2 + 0.5, POW_EXPS[r() % POW_EXPS.length]];
  if (m === 7) return [-u01(r) * 4, (r() % 21) - 10];
  return [EDGES[r() % EDGES.length], EDGES[r() % EDGES.length]];
};
const genPair2 = (r: () => number): [number, number] => {
  const m = r() % 5;
  if (m === 0) return [genBits(r), genBits(r)];
  if (m === 1) return [genBig(r), genBig(r)];
  if (m === 2) return [genMid(r), genSmall(r)];
  if (m === 3) return [EDGES[r() % EDGES.length], EDGES[r() % EDGES.length]];
  return [genUnit(r), genUnit(r)];
};

export interface FnReport {
  name: string;
  n: number;
  /** Math.* ile bit bit ayrışan sonuç sayısı (NaN'ler eşit sayılır, ±0 ayrı). */
  diff: number;
  example: string;
  /** dmath çıktılarının özeti (motor bağımsız olmalı). */
  digest: string;
  /** Ayrışmalarda en büyük fark (ULP; sonsuz ya da NaN farkında Infinity). */
  maxUlp: number;
}

/** İki sonlu sayı arasındaki ULP uzaklığı (NaN ya da sonsuzda -1). */
function ulpDist(a: number, b: number): number {
  if (!Number.isFinite(a) || !Number.isFinite(b)) return -1;
  F[0] = a;
  let ia = B[0];
  F[0] = b;
  let ib = B[0];
  if (ia < 0n) ia = -(ia & 0x7fffffffffffffffn);
  if (ib < 0n) ib = -(ib & 0x7fffffffffffffffn);
  const d = ia > ib ? ia - ib : ib - ia;
  return d > 1000000n ? 1000000 : Number(d);
}

class Digest {
  private h1 = 0x811c9dc5;
  private h2 = 0x01000193;
  add(x: number): void {
    let hi: number;
    let lo: number;
    if (x !== x) {
      hi = 0x7ff80000;
      lo = 0;
    } else {
      F[0] = x;
      hi = U[LE ? 1 : 0];
      lo = U[LE ? 0 : 1];
    }
    this.h1 = Math.imul(this.h1 ^ lo, 0x01000193) >>> 0;
    this.h1 = Math.imul(this.h1 ^ hi, 0x01000193) >>> 0;
    this.h2 = Math.imul((this.h2 + hi) ^ (lo >>> 7), 0x85ebca6b) >>> 0;
  }
  hex(): string {
    return this.h1.toString(16).padStart(8, '0') + this.h2.toString(16).padStart(8, '0');
  }
}

/** Her işlevde n girdi (kenar değerleri dahil): Math.* ile karşılaştırma ve dmath çıktı özeti. */
export function dmathCompare(n: number, only?: string[]): FnReport[] {
  const out: FnReport[] = [];
  const want = (name: string): boolean => !only || only.length === 0 || only.includes(name);
  for (const [name, def] of Object.entries(UNARY)) {
    if (!want(name)) continue;
    const r = makeRng(0x1234 + name.length * 977 + name.charCodeAt(0));
    const dg = new Digest();
    let diff = 0;
    let maxUlp = 0;
    let example = '';
    const test = (x: number): void => {
      const a = def.f(x);
      const b = def.m(x);
      dg.add(a);
      if (!Object.is(a, b)) {
        diff++;
        const u = ulpDist(a, b);
        if (u < 0) maxUlp = Infinity;
        else if (u > maxUlp) maxUlp = u;
        if (!example) example = `${name}(${x}) = ${a}, Math: ${b}`;
      }
    };
    for (const e of EDGES) {
      test(e);
      test(-e);
    }
    for (let i = 0; i < n; i++) test(def.gen(r));
    out.push({ name, n: n + EDGES.length * 2, diff, example, digest: dg.hex(), maxUlp });
  }
  const pairs: [string, (a: number, b: number) => number, (a: number, b: number) => number, (r: () => number) => [number, number]][] = [
    ['atan2', dm.atan2, Math.atan2, genPair2],
    ['atan2Fast', dm.atan2Fast, Math.atan2, genPair2],
    ['pow', dm.pow, Math.pow, genPowPair],
    ['hypot2', dm.hypot2, Math.hypot, genPair2],
  ];
  for (const [name, f, m, gen] of pairs) {
    if (!want(name)) continue;
    const r = makeRng(0x5678 + name.length * 131 + name.charCodeAt(1));
    const dg = new Digest();
    let diff = 0;
    let maxUlp = 0;
    let example = '';
    const test = (x: number, y: number): void => {
      const a = f(x, y);
      const b = m(x, y);
      dg.add(a);
      if (!Object.is(a, b)) {
        diff++;
        const u = ulpDist(a, b);
        if (u < 0) maxUlp = Infinity;
        else if (u > maxUlp) maxUlp = u;
        if (!example) example = `${name}(${x}, ${y}) = ${a}, Math: ${b}`;
      }
    };
    for (const e of EDGES) for (const g of EDGES) test(e, g);
    for (let i = 0; i < n; i++) {
      const [x, y] = gen(r);
      test(x, y);
    }
    out.push({ name, n: n + EDGES.length * EDGES.length, diff, example, digest: dg.hex(), maxUlp });
  }
  if (want('hypot3')) {
    const r = makeRng(0x9abc);
    const dg = new Digest();
    let diff = 0;
    let maxUlp = 0;
    let example = '';
    const pick = mix([genBig, genMid, genUnit, genSmall, genBits, (q) => EDGES[q() % EDGES.length]]);
    for (let i = 0; i < n; i++) {
      const x = pick(r);
      const y = pick(r);
      const z = pick(r);
      const a = dm.hypot3(x, y, z);
      const b = Math.hypot(x, y, z);
      dg.add(a);
      if (!Object.is(a, b)) {
        diff++;
        const u = ulpDist(a, b);
        if (u < 0) maxUlp = Infinity;
        else if (u > maxUlp) maxUlp = u;
        if (!example) example = `hypot3(${x}, ${y}, ${z}) = ${a}, Math: ${b}`;
      }
    }
    out.push({ name: 'hypot3', n, diff, example, digest: dg.hex(), maxUlp });
  }
  return out;
}
