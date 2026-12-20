// Belirlenimci matematik: simülasyon her cihazda bit bit aynı sonucu vermeli (çok oyunculu kilit adım). Math.sin, Math.exp,
// Math.pow… motora (V8, SpiderMonkey, JavaScriptCore), sürümüne ve işletim sistemine göre son bitte ayrışır: güncel Chrome
// (153 ve 158'de denendi) bütün Math.* için LLVM libc'nin doğru yuvarlanmış işlevlerine geçti, Firefox fdlibm'in bir kısmını,
// Safari kendi libm'ini kullanır. Burada V8 13.6'nın uygulamaları (Node 24'teki) düz JavaScript'e aktarıldı: her motorda aynı sonuç.
// Toplama, çarpma, bölme, Math.sqrt, abs, floor, ceil, round, trunc, sign, min, max, fround, imul her motorda kesin (IEEE
// 754), onlar olduğu gibi kullanılır.
// - sin, cos: V8 13.6'nın Chrome derlemesindeki glibc (third_party/glibc s_sin.c, branred.c).
// - tan, asin, acos, atan, atan2, exp, log, log2: V8 13.6 src/base/ieee754.cc (FreeBSD msun / fdlibm aktarımı); Node 24'te
//   Math.* ile bit bit aynı.
// - pow: V8'in math::pow özel durumları + ieee754.cc legacy::pow (fdlibm); Node'da --no-use-std-math-pow ile Math.pow'a eşit.
// - hypot2, hypot3: V8 Torque MathHypot (2 ve 3 bağımsız değişkenli hızlı yol).
// - wave: yaklaşık sinüs (|hata| < 6e-8), yalnız davranıştaki yavaş salınımlar için; Math.sin'in karşılığı değil.
// - acosFast, atan2Fast: yaklaşık (|hata| < 2,2e-8 rad), yalnız pilotun denetim açıları için.
// Güncel Chrome'un Math.*'ından en çok 1 ULP ayrışır (girdilerin %0,1–14'ünde; motorlar.mjs tablosu). Simülasyonda
// Math.sin/cos/tan/asin/acos/atan/atan2/exp/log/log2/pow/hypot ve ** yerine bunlar kullanılır.
// Denetim: node tools/sim/calistir.mjs dmath_dene (Node'a karşı), node tools/sim/motorlar.mjs (Node ve tarayıcılarda aynı özet).
import { Quaternion } from 'three';
import { SINCOS_TAB } from './dmathTables';

// Sözcük erişimi (fdlibm GET_HIGH_WORD vb.): ortak 8 baytlık tampon
const F64 = new Float64Array(1);
const I32 = new Int32Array(F64.buffer);
const U32 = new Uint32Array(F64.buffer);
F64[0] = 1;
const HI = U32[1] === 0x3ff00000 ? 1 : 0;
const LO = 1 - HI;

/** Üst 32 bit, işaretli (int32_t). */
function hiWord(x: number): number {
  F64[0] = x;
  return I32[HI];
}
/** Alt 32 bit, işaretsiz (uint32_t). */
function loWord(x: number): number {
  F64[0] = x;
  return U32[LO];
}

// Sözcüklerden sayı kurmak bellek yerine kesin aritmetikle: 4 baytlık yazıdan sonra 8 baytlık okuma işlemcide
// "store forwarding" takılması yapıyor (pow'u iki kat yavaşlatıyordu). Değer = işaret · (üst anlamlı · 2^(e−1043) + alt · 2^(e−1075)).
const P2H = new Float64Array(2048);
const P2L = new Float64Array(2048);
for (let e = 0; e < 2047; e++) {
  const k = (e === 0 ? 1 : e) - 1043; // −1042 … 1003
  // 2^k: normal aralıkta bitlerden, altında 2^−1000 ile çarparak (kesin)
  I32[HI] = k >= -1022 ? (k + 1023) << 20 : (k + 1000 + 1023) << 20;
  U32[LO] = 0;
  let p = F64[0];
  if (k < -1022) {
    I32[HI] = (-1000 + 1023) << 20;
    p *= F64[0];
  }
  P2H[e] = p;
  I32[HI] = (-32 + 1023) << 20;
  P2L[e] = p * F64[0];
}

function fromWords(hi: number, lo: number): number {
  hi |= 0;
  const e = (hi >>> 20) & 0x7ff;
  if (e === 0x7ff) return (hi & 0xfffff) | lo ? NaN : hi < 0 ? -Infinity : Infinity;
  const m = e === 0 ? hi & 0xfffff : (hi & 0xfffff) | 0x100000;
  const v = m * P2H[e] + (lo >>> 0) * P2L[e];
  return hi < 0 ? -v : v;
}
/** SET_LOW_WORD(x, 0): alt 32 biti sıfırlar. */
function clearLow(x: number): number {
  F64[0] = x;
  const hi = I32[HI];
  const e = (hi >>> 20) & 0x7ff;
  if (e === 0x7ff) return x;
  const v = (e === 0 ? hi & 0xfffff : (hi & 0xfffff) | 0x100000) * P2H[e];
  return hi < 0 ? -v : v;
}
/** SET_HIGH_WORD(x, hi). */
function withHigh(x: number, hi: number): number {
  F64[0] = x;
  return fromWords(hi, U32[LO]);
}

/** POW2[k + 1074] = 2^k, k = −1074 … 1023 (son girdi sonsuz). */
const POW2 = new Float64Array(2099);
for (let k = -1022; k <= 1023; k++) POW2[k + 1074] = fromWords((k + 1023) << 20, 0);
for (let k = -1023; k >= -1074; k--) POW2[k + 1074] = POW2[k + 1075] / 2;
POW2[2098] = Infinity;
const P2_1023 = fromWords(0x7fe00000, 0);
const P2_M969 = fromWords((0x3ff - 969) << 20, 0); // 2^-1022 · 2^53
/** x · 2^n, tek yuvarlamayla (musl scalbn). */
function scalbn(x: number, n: number): number {
  let y = x;
  if (n > 1023) {
    y *= P2_1023;
    n -= 1023;
    if (n > 1023) {
      y *= P2_1023;
      n -= 1023;
      if (n > 1023) n = 1023;
    }
  } else if (n < -1022) {
    y *= P2_M969;
    n += 1022 - 53;
    if (n < -1022) {
      y *= P2_M969;
      n += 1022 - 53;
      if (n < -1022) n = -1022;
    }
  }
  return y * POW2[n + 1074];
}

function copysign(m: number, s: number): number {
  const a = Math.abs(m);
  return s < 0 || (s === 0 && 1 / s < 0) ? -a : a;
}

// ---------------------------------------------------------------------------------------------------------------------
// sin, cos (glibc dbl-64 s_sin.c, V8 third_party/glibc)

const S1 = -0.16666666666666666;
const S2 = 0.008333333333332329;
const S3 = -0.00019841269834414642;
const S4 = 0.000002755729806860771;
const S5 = -2.5022014848318398e-8;
const BIG = 52776558133248; // 1,5 · 2^45: |x| + BIG, x'i 1/128'e yuvarlar
const HP0 = 1.5707963267948966;
const HP1 = 6.123233995736766e-17;
const MP1 = 1.5707963407039642;
const MP2 = -1.3909067564377153e-8;
const PP3 = -4.97899623147991e-17;
const PP4 = -1.9034889620193266e-25;
const HPINV = 0.6366197723675814;
const TOINT = 6755399441055744;
const SN3 = -1.66666666666664880952546298448555e-1;
const SN5 = 8.33333214285722277379541354343671e-3;
const CS2 = 4.99999999999999999999950396842453e-1;
const CS4 = -4.16666666666664434524222570944589e-2;
const CS6 = 1.38888874007937613028114285595617e-3;
// Yüksek sözcük eşikleri |x| ile karşılaştırılır (üst sözcük < T  ⇔  |x| < T·2^32 sözcüklü sayı)
const K_3E4 = fromWords(0x3e400000, 0);
const K_3E5 = fromWords(0x3e500000, 0);
const K_3FEB6 = fromWords(0x3feb6000, 0);
const K_40036 = fromWords(0x400368fd, 0);
const K_41992 = fromWords(0x419921fb, 0);

// Ara sonuçlar tipli dizide: modül düzeyindeki ondalık değişkene her yazış V8'de kutulu sayı ayırıyor.
const RED = new Float64Array(2);

function doCos(x: number, dx: number): number {
  if (x < 0) dx = -dx;
  const ax = Math.abs(x);
  const u = BIG + ax;
  const k = (u - BIG) * 512;
  x = ax - (u - BIG) + dx;
  const xx = x * x;
  const s = x + x * xx * (SN3 + xx * SN5);
  const c = xx * (CS2 + xx * (CS4 + xx * CS6));
  const sn = SINCOS_TAB[k];
  const ssn = SINCOS_TAB[k + 1];
  const cs = SINCOS_TAB[k + 2];
  const ccs = SINCOS_TAB[k + 3];
  const cor = ccs - s * ssn - cs * c - sn * s;
  return cs + cor;
}

function doSin(x: number, dx: number): number {
  const xold = x;
  if (Math.abs(x) < 0.126) {
    const xx = x * x;
    const t = (((((S5 * xx + S4) * xx + S3) * xx + S2) * xx + S1) * x - 0.5 * dx) * xx + dx;
    return x + t;
  }
  if (x <= 0) dx = -dx;
  const ax = Math.abs(x);
  const u = BIG + ax;
  const k = (u - BIG) * 512;
  x = ax - (u - BIG);
  const xx = x * x;
  const s = x + (dx + x * xx * (SN3 + xx * SN5));
  const c = x * dx + xx * (CS2 + xx * (CS4 + xx * CS6));
  const sn = SINCOS_TAB[k];
  const ssn = SINCOS_TAB[k + 1];
  const cs = SINCOS_TAB[k + 2];
  const ccs = SINCOS_TAB[k + 3];
  const cor = ssn + s * ccs - sn * c + cs * s;
  return copysign(sn + cor, xold);
}

function reduceSincos(x: number): number {
  const t = x * HPINV + TOINT;
  const xn = t - TOINT;
  const y = x - xn * MP1 - xn * MP2;
  const n = xn & 3;
  let t1 = xn * PP3;
  const t2 = y - t1;
  let db = y - t2 - t1;
  t1 = xn * PP4;
  const b = t2 - t1;
  db += t2 - b - t1;
  RED[0] = b;
  RED[1] = db;
  return n;
}

/** doSin(x, 0): dx'li terimler düşer (dx = 0 iken sonuç bit bit aynı). */
function doSin0(x: number): number {
  const ax = Math.abs(x);
  if (ax < 0.126) {
    const xx = x * x;
    return x + ((((S5 * xx + S4) * xx + S3) * xx + S2) * xx + S1) * x * xx;
  }
  const u = BIG + ax;
  const k = (u - BIG) * 512;
  const xr = ax - (u - BIG);
  const xx = xr * xr;
  const s = xr + xr * xx * (SN3 + xx * SN5);
  const c = xx * (CS2 + xx * (CS4 + xx * CS6));
  const sn = SINCOS_TAB[k];
  const r = sn + (SINCOS_TAB[k + 1] + s * SINCOS_TAB[k + 3] - sn * c + SINCOS_TAB[k + 2] * s);
  return x < 0 ? -r : r;
}

/** doCos(x, 0). */
function doCos0(x: number): number {
  const ax = Math.abs(x);
  const u = BIG + ax;
  const k = (u - BIG) * 512;
  const xr = ax - (u - BIG);
  const xx = xr * xr;
  const s = xr + xr * xx * (SN3 + xx * SN5);
  const c = xx * (CS2 + xx * (CS4 + xx * CS6));
  const cs = SINCOS_TAB[k + 2];
  return cs + (SINCOS_TAB[k + 3] - s * SINCOS_TAB[k + 1] - cs * c - SINCOS_TAB[k] * s);
}

function doSincos(a: number, da: number, n: number): number {
  const r = n & 1 ? doCos(a, da) : doSin(a, da);
  return n & 2 ? -r : r;
}

// branred.c: çok büyük bağımsız değişkenin π/2'ye göre kalanı
const TOVERP = [
  10680707, 7228996, 1387004, 2578385, 16069853, 12639074, 9804092, 4427841, 16666979, 11263675, 12935607, 2387514, 4345298, 14681673,
  3074569, 13734428, 16653803, 1880361, 10960616, 8533493, 3062596, 8710556, 7349940, 6258241, 3772886, 3769171, 3798172, 8675211,
  12450088, 3874808, 9961438, 366607, 15675153, 9132554, 7151469, 3571407, 2607881, 12013382, 4155038, 6285869, 7677882, 13102053,
  15825725, 473591, 9065106, 15363067, 6271263, 9264392, 5636912, 4652155, 7056368, 13614112, 10155062, 1944035, 9527646, 15080200,
  6658437, 6231200, 6832269, 16767104, 5075751, 3212806, 1398474, 7579849, 6349435, 12618859, 4703257, 12806093, 14477321, 2786137,
  12875403, 9837734, 14528324, 13719321, 343717,
];
const BR_TM600 = fromWords(0x1a700000, 0);
const BR_TM24 = fromWords(0x3e700000, 0);
const BR_BIG = fromWords(0x43380000, 0);
const BR_BIG1 = fromWords(0x43580000, 0);
const BR_MP1 = fromWords(0x3ff921fb, 0x58000000);
const BR_MP2 = fromWords(0xbe4dde97, 0x40000000);
const SPLIT = 134217729; // 2^27 + 1
const BR_R = [0, 0, 0, 0, 0, 0];
const BRP = new Float64Array(3);

function branPart(xi: number): void {
  let sum = 0;
  let k = (hiWord(xi) >> 20) & 2047;
  k = ((k - 450) / 24) | 0;
  if (k < 0) k = 0;
  let gor = fromWords(0x63f00000 - ((k * 24) << 20), 0);
  const r = BR_R;
  for (let i = 0; i < 6; i++) {
    r[i] = xi * TOVERP[k + i] * gor;
    gor *= BR_TM24;
  }
  for (let i = 0; i < 3; i++) {
    const s = r[i] + BR_BIG - BR_BIG;
    sum += s;
    r[i] -= s;
  }
  let t = 0;
  for (let i = 0; i < 6; i++) t += r[5 - i];
  let bb = r[0] - t + r[1] + r[2] + r[3] + r[4] + r[5];
  let s = t + BR_BIG - BR_BIG;
  sum += s;
  t -= s;
  const b = t + bb;
  bb = t - b + bb;
  s = sum + BR_BIG1 - BR_BIG1;
  sum -= s;
  BRP[0] = sum;
  BRP[1] = b;
  BRP[2] = bb;
}

function branred(x: number): number {
  x *= BR_TM600;
  let t = x * SPLIT;
  const x1 = t - (t - x);
  const x2 = x - x1;
  branPart(x1);
  const sum1 = BRP[0];
  const b1 = BRP[1];
  const bb1 = BRP[2];
  branPart(x2);
  const sum2 = BRP[0];
  const b2 = BRP[1];
  const bb2 = BRP[2];
  let sum = sum1 + sum2;
  let b = b1 + b2;
  let bb = Math.abs(b1) > Math.abs(b2) ? b1 - b + b2 : b2 - b + b1;
  if (b > 0.5) {
    b -= 1.0;
    sum += 1.0;
  } else if (b < -0.5) {
    b += 1.0;
    sum -= 1.0;
  }
  let s = b + (bb + bb1 + bb2);
  t = b - s + bb + (bb1 + bb2);
  b = s * SPLIT;
  const t1 = b - (b - s);
  const t2 = s - t1;
  b = s * HP0;
  bb = t1 * BR_MP1 - b + t1 * BR_MP2 + t2 * BR_MP1 + (t2 * BR_MP2 + s * HP1 + t * HP0);
  s = b + bb;
  t = b - s + bb;
  RED[0] = s;
  RED[1] = t;
  return (sum | 0) & 3;
}

export function sin(x: number): number {
  const ax = Math.abs(x);
  if (ax < K_3E5) return x;
  if (ax < K_3FEB6) return doSin0(x);
  if (ax < K_40036) return copysign(doCos(HP0 - ax, HP1), x);
  if (ax < K_41992) {
    const n = reduceSincos(x);
    return doSincos(RED[0], RED[1], n);
  }
  if (ax < Infinity) {
    const n = branred(x);
    return doSincos(RED[0], RED[1], n);
  }
  return x / x;
}

export function cos(x: number): number {
  const ax = Math.abs(x);
  if (ax < K_3E4) return 1;
  if (ax < K_3FEB6) return doCos0(x);
  if (ax < K_40036) {
    const y = HP0 - ax;
    const a = y + HP1;
    return doSin(a, y - a + HP1);
  }
  if (ax < K_41992) {
    const n = reduceSincos(x);
    return doSincos(RED[0], RED[1], n + 1);
  }
  if (ax < Infinity) {
    const n = branred(x);
    return doSincos(RED[0], RED[1], n + 1);
  }
  return x / x;
}

// ---------------------------------------------------------------------------------------------------------------------
// tan (fdlibm __ieee754_rem_pio2, __kernel_rem_pio2, __kernel_tan)

const TWO_OVER_PI = [
  0xa2f983, 0x6e4e44, 0x1529fc, 0x2757d1, 0xf534dd, 0xc0db62, 0x95993c, 0x439041, 0xfe5163, 0xabdebb, 0xc561b7, 0x246e3a, 0x424dd2,
  0xe00649, 0x2eea09, 0xd1921c, 0xfe1deb, 0x1cb129, 0xa73ee8, 0x8235f5, 0x2ebb44, 0x84e99c, 0x7026b4, 0x5f7e41, 0x3991d6, 0x398353,
  0x39f49c, 0x845f8b, 0xbdf928, 0x3b1ff8, 0x97ffde, 0x05980f, 0xef2f11, 0x8b5a0a, 0x6d1f6d, 0x367ecf, 0x27cb09, 0xb74f46, 0x3f669e,
  0x5fea2d, 0x7527ba, 0xc7ebe5, 0xf17b3d, 0x0739f7, 0x8a5292, 0xea6bfb, 0x5fb11f, 0x8d5d08, 0x560330, 0x46fc7b, 0x6babf0, 0xcfbc20,
  0x9af436, 0x1da9e3, 0x91615e, 0xe61b08, 0x659985, 0x5f14a0, 0x68408d, 0xffd880, 0x4d7327, 0x310606, 0x1556ca, 0x73a8c9, 0x60e27b,
  0xc08c6b,
];
const NPIO2_HW = [
  0x3ff921fb, 0x400921fb, 0x4012d97c, 0x401921fb, 0x401f6a7a, 0x4022d97c, 0x4025fdbb, 0x402921fb, 0x402c463a, 0x402f6a7a, 0x4031475c,
  0x4032d97c, 0x40346b9c, 0x4035fdbb, 0x40378fdb, 0x403921fb, 0x403ab41b, 0x403c463a, 0x403dd85a, 0x403f6a7a, 0x40407e4c, 0x4041475c,
  0x4042106c, 0x4042d97c, 0x4043a28c, 0x40446b9c, 0x404534ac, 0x4045fdbb, 0x4046c6cb, 0x40478fdb, 0x404858eb, 0x404921fb,
];
const TWO24 = 1.6777216e7;
const TWON24 = 5.9604644775390625e-8;
const INVPIO2 = 6.36619772367581382433e-1;
const PIO2_1 = 1.57079632673412561417e0;
const PIO2_1T = 6.07710050650619224932e-11;
const PIO2_2 = 6.0771005063039659766e-11;
const PIO2_2T = 2.02226624879595063154e-21;
const PIO2_3 = 2.0222662487111664558e-21;
const PIO2_3T = 8.47842766036889956997e-32;
const PIO2_PARTS = [
  1.57079625129699707031e0, 7.54978941586159635335e-8, 5.39030252995776476554e-15, 3.28200341580791294123e-22,
  1.27065575308067607349e-29, 1.22933308981111328932e-36, 2.73370053816464559624e-44, 2.16741683877804819444e-51,
];
const REM = new Float64Array(2);
const KR_TX = [0, 0, 0];
const KR_IQ = new Int32Array(20);
const KR_F = new Float64Array(20);
const KR_FQ = new Float64Array(20);
const KR_Q = new Float64Array(20);

/** __kernel_rem_pio2, prec = 2 (53 bit + kuyruk). Sonuç REM[0], REM[1]'de. */
function kernelRemPio2(x: number[], e0: number, nx: number): number {
  const ipio2 = TWO_OVER_PI;
  const iq = KR_IQ;
  const f = KR_F;
  const fq = KR_FQ;
  const q = KR_Q;
  const jk = 4;
  const jp = jk;
  const jx = nx - 1;
  let jv = ((e0 - 3) / 24) | 0;
  if (jv < 0) jv = 0;
  let q0 = e0 - 24 * (jv + 1);
  let j = jv - jx;
  const m = jx + jk;
  for (let i = 0; i <= m; i++, j++) f[i] = j < 0 ? 0 : ipio2[j];
  for (let i = 0; i <= jk; i++) {
    let fw = 0;
    for (j = 0; j <= jx; j++) fw += x[j] * f[jx + i - j];
    q[i] = fw;
  }
  let jz = jk;
  let z = 0;
  let n = 0;
  let ih = 0;
  let fw = 0;
  for (;;) {
    let i = 0;
    for (j = jz, z = q[jz]; j > 0; i++, j--) {
      fw = (TWON24 * z) | 0;
      iq[i] = z - TWO24 * fw;
      z = q[j - 1] + fw;
    }
    z = scalbn(z, q0);
    z -= 8.0 * Math.floor(z * 0.125);
    n = z | 0;
    z -= n;
    ih = 0;
    if (q0 > 0) {
      i = iq[jz - 1] >> (24 - q0);
      n += i;
      iq[jz - 1] -= i << (24 - q0);
      ih = iq[jz - 1] >> (23 - q0);
    } else if (q0 === 0) {
      ih = iq[jz - 1] >> 23;
    } else if (z >= 0.5) {
      ih = 2;
    }
    if (ih > 0) {
      n += 1;
      let carry = 0;
      for (i = 0; i < jz; i++) {
        j = iq[i];
        if (carry === 0) {
          if (j !== 0) {
            carry = 1;
            iq[i] = 0x1000000 - j;
          }
        } else {
          iq[i] = 0xffffff - j;
        }
      }
      if (q0 > 0) {
        if (q0 === 1) iq[jz - 1] &= 0x7fffff;
        else if (q0 === 2) iq[jz - 1] &= 0x3fffff;
      }
      if (ih === 2) {
        z = 1 - z;
        if (carry !== 0) z -= scalbn(1, q0);
      }
    }
    if (z === 0) {
      j = 0;
      for (i = jz - 1; i >= jk; i--) j |= iq[i];
      if (j === 0) {
        let k = 1;
        while (jk >= k && iq[jk - k] === 0) k++;
        for (i = jz + 1; i <= jz + k; i++) {
          f[jx + i] = ipio2[jv + i];
          fw = 0;
          for (j = 0; j <= jx; j++) fw += x[j] * f[jx + i - j];
          q[i] = fw;
        }
        jz += k;
        continue;
      }
    }
    break;
  }
  if (z === 0) {
    jz -= 1;
    q0 -= 24;
    while (iq[jz] === 0) {
      jz--;
      q0 -= 24;
    }
  } else {
    z = scalbn(z, -q0);
    if (z >= TWO24) {
      fw = (TWON24 * z) | 0;
      iq[jz] = z - TWO24 * fw;
      jz += 1;
      q0 += 24;
      iq[jz] = fw;
    } else {
      iq[jz] = z;
    }
  }
  fw = scalbn(1, q0);
  for (let i = jz; i >= 0; i--) {
    q[i] = fw * iq[i];
    fw *= TWON24;
  }
  for (let i = jz; i >= 0; i--) {
    fw = 0;
    for (let k = 0; k <= jp && k <= jz - i; k++) fw += PIO2_PARTS[k] * q[i + k];
    fq[jz - i] = fw;
  }
  fw = 0;
  for (let i = jz; i >= 0; i--) fw += fq[i];
  REM[0] = ih === 0 ? fw : -fw;
  fw = fq[0] - fw;
  for (let i = 1; i <= jz; i++) fw += fq[i];
  REM[1] = ih === 0 ? fw : -fw;
  return n & 7;
}

/** __ieee754_rem_pio2: x = n·π/2 + (REM[0] + REM[1]). */
function remPio2(x: number): number {
  const hx = hiWord(x);
  const ix = hx & 0x7fffffff;
  if (ix <= 0x3fe921fb) {
    REM[0] = x;
    REM[1] = 0;
    return 0;
  }
  if (ix < 0x4002d97c) {
    if (hx > 0) {
      let z = x - PIO2_1;
      if (ix !== 0x3ff921fb) {
        REM[0] = z - PIO2_1T;
        REM[1] = z - REM[0] - PIO2_1T;
      } else {
        z -= PIO2_2;
        REM[0] = z - PIO2_2T;
        REM[1] = z - REM[0] - PIO2_2T;
      }
      return 1;
    }
    let z = x + PIO2_1;
    if (ix !== 0x3ff921fb) {
      REM[0] = z + PIO2_1T;
      REM[1] = z - REM[0] + PIO2_1T;
    } else {
      z += PIO2_2;
      REM[0] = z + PIO2_2T;
      REM[1] = z - REM[0] + PIO2_2T;
    }
    return -1;
  }
  if (ix <= 0x413921fb) {
    let t = Math.abs(x);
    const n = (t * INVPIO2 + 0.5) | 0;
    const fn = n;
    let r = t - fn * PIO2_1;
    let w = fn * PIO2_1T;
    if (n < 32 && ix !== NPIO2_HW[n - 1]) {
      REM[0] = r - w;
    } else {
      const j = ix >> 20;
      REM[0] = r - w;
      let i = j - ((hiWord(REM[0]) >> 20) & 0x7ff);
      if (i > 16) {
        t = r;
        w = fn * PIO2_2;
        r = t - w;
        w = fn * PIO2_2T - (t - r - w);
        REM[0] = r - w;
        i = j - ((hiWord(REM[0]) >> 20) & 0x7ff);
        if (i > 49) {
          t = r;
          w = fn * PIO2_3;
          r = t - w;
          w = fn * PIO2_3T - (t - r - w);
          REM[0] = r - w;
        }
      }
    }
    REM[1] = r - REM[0] - w;
    if (hx < 0) {
      REM[0] = -REM[0];
      REM[1] = -REM[1];
      return -n;
    }
    return n;
  }
  if (ix >= 0x7ff00000) {
    REM[0] = REM[1] = x - x;
    return 0;
  }
  const e0 = (ix >> 20) - 1046;
  let z = fromWords(ix - (e0 << 20), loWord(x));
  const tx = KR_TX;
  for (let i = 0; i < 2; i++) {
    tx[i] = z | 0;
    z = (z - tx[i]) * TWO24;
  }
  tx[2] = z;
  let nx = 3;
  while (tx[nx - 1] === 0) nx--;
  const n = kernelRemPio2(tx, e0, nx);
  if (hx < 0) {
    REM[0] = -REM[0];
    REM[1] = -REM[1];
    return -n;
  }
  return n;
}

const TT = [
  3.33333333333334091986e-1, 1.33333333333201242699e-1, 5.39682539762260521377e-2, 2.18694882948595424599e-2, 8.86323982359930005737e-3,
  3.59207910759131235356e-3, 1.45620945432529025516e-3, 5.88041240820264096874e-4, 2.46463134818469906812e-4, 7.817944429395570923e-5,
  7.14072491382608190305e-5, -1.85586374855275456654e-5, 2.59073051863633712884e-5,
];
const PIO4 = 7.85398163397448278999e-1;
const PIO4LO = 3.06161699786838301793e-17;

function kernelTan(x: number, y: number, iy: number): number {
  const T = TT;
  let z: number, r: number, v: number, w: number, s: number;
  const hx = hiWord(x);
  const ix = hx & 0x7fffffff;
  if (ix < 0x3e300000) {
    if ((x | 0) === 0) {
      const low = loWord(x);
      if ((ix | low | (iy + 1)) === 0) return 1 / Math.abs(x);
      if (iy === 1) return x;
      w = x + y;
      z = clearLow(w);
      v = y - (z - x);
      const a = -1 / w;
      const t = clearLow(a);
      s = 1 + t * z;
      return t + a * (s + t * v);
    }
  }
  if (ix >= 0x3fe59428) {
    if (hx < 0) {
      x = -x;
      y = -y;
    }
    z = PIO4 - x;
    w = PIO4LO - y;
    x = z + w;
    y = 0.0;
  }
  z = x * x;
  w = z * z;
  r = T[1] + w * (T[3] + w * (T[5] + w * (T[7] + w * (T[9] + w * T[11]))));
  v = z * (T[2] + w * (T[4] + w * (T[6] + w * (T[8] + w * (T[10] + w * T[12])))));
  s = z * x;
  r = y + z * (s * (r + v) + y);
  r += T[0] * s;
  w = x + r;
  if (ix >= 0x3fe59428) {
    v = iy;
    return (1 - ((hx >> 30) & 2)) * (v - 2.0 * (x - ((w * w) / (w + v) - r)));
  }
  if (iy === 1) return w;
  z = clearLow(w);
  v = r - (z - x);
  const a = -1.0 / w;
  const t = clearLow(a);
  s = 1.0 + t * z;
  return t + a * (s + t * v);
}

export function tan(x: number): number {
  const ix = hiWord(x) & 0x7fffffff;
  if (ix <= 0x3fe921fb) return kernelTan(x, 0, 1);
  if (ix >= 0x7ff00000) return x - x;
  const n = remPio2(x);
  return kernelTan(REM[0], REM[1], 1 - ((n & 1) << 1));
}

// ---------------------------------------------------------------------------------------------------------------------
// asin, acos, atan, atan2 (fdlibm)

const PI = 3.141592653589793116;
const PIO2_HI = 1.57079632679489655800e0;
const PIO2_LO = 6.12323399573676603587e-17;
const PIO4_HI = 7.85398163397448278999e-1;
const PS0 = 1.66666666666666657415e-1;
const PS1 = -3.25565818622400915405e-1;
const PS2 = 2.01212532134862925881e-1;
const PS3 = -4.00555345006794114027e-2;
const PS4 = 7.91534994289814532176e-4;
const PS5 = 3.4793310759602116757e-5;
const QS1 = -2.40339491173441421878e0;
const QS2 = 2.02094576023350569471e0;
const QS3 = -6.8828397160545329303e-1;
const QS4 = 7.70381505559019352791e-2;

export function acos(x: number): number {
  const hx = hiWord(x);
  const ix = hx & 0x7fffffff;
  let z: number, p: number, q: number, r: number, w: number, s: number;
  if (ix >= 0x3ff00000) {
    if (((ix - 0x3ff00000) | loWord(x)) === 0) return hx > 0 ? 0.0 : PI + 2.0 * PIO2_LO;
    return NaN;
  }
  if (ix < 0x3fe00000) {
    if (ix <= 0x3c600000) return PIO2_HI + PIO2_LO;
    z = x * x;
    p = z * (PS0 + z * (PS1 + z * (PS2 + z * (PS3 + z * (PS4 + z * PS5)))));
    q = 1 + z * (QS1 + z * (QS2 + z * (QS3 + z * QS4)));
    r = p / q;
    return PIO2_HI - (x - (PIO2_LO - x * r));
  }
  if (hx < 0) {
    z = (1 + x) * 0.5;
    p = z * (PS0 + z * (PS1 + z * (PS2 + z * (PS3 + z * (PS4 + z * PS5)))));
    q = 1 + z * (QS1 + z * (QS2 + z * (QS3 + z * QS4)));
    s = Math.sqrt(z);
    r = p / q;
    w = r * s - PIO2_LO;
    return PI - 2.0 * (s + w);
  }
  z = (1 - x) * 0.5;
  s = Math.sqrt(z);
  const df = clearLow(s);
  const c = (z - df * df) / (s + df);
  p = z * (PS0 + z * (PS1 + z * (PS2 + z * (PS3 + z * (PS4 + z * PS5)))));
  q = 1 + z * (QS1 + z * (QS2 + z * (QS3 + z * QS4)));
  r = p / q;
  w = r * s + c;
  return 2.0 * (df + w);
}

export function asin(x: number): number {
  const hx = hiWord(x);
  const ix = hx & 0x7fffffff;
  let t = 0;
  let w: number, p: number, q: number;
  if (ix >= 0x3ff00000) {
    if (((ix - 0x3ff00000) | loWord(x)) === 0) return x * PIO2_HI + x * PIO2_LO;
    return NaN;
  }
  if (ix < 0x3fe00000) {
    if (ix < 0x3e400000) return x;
    t = x * x;
    p = t * (PS0 + t * (PS1 + t * (PS2 + t * (PS3 + t * (PS4 + t * PS5)))));
    q = 1 + t * (QS1 + t * (QS2 + t * (QS3 + t * QS4)));
    w = p / q;
    return x + x * w;
  }
  w = 1 - Math.abs(x);
  t = w * 0.5;
  p = t * (PS0 + t * (PS1 + t * (PS2 + t * (PS3 + t * (PS4 + t * PS5)))));
  q = 1 + t * (QS1 + t * (QS2 + t * (QS3 + t * QS4)));
  const s = Math.sqrt(t);
  if (ix >= 0x3fef3333) {
    w = p / q;
    t = PIO2_HI - (2.0 * (s + s * w) - PIO2_LO);
  } else {
    w = clearLow(s);
    const c = (t - w * w) / (s + w);
    const r = p / q;
    p = 2.0 * s * r - (PIO2_LO - 2.0 * c);
    q = PIO4_HI - 2.0 * w;
    t = PIO4_HI - (p - q);
  }
  return hx > 0 ? t : -t;
}

const ATANHI = [4.63647609000806093515e-1, 7.85398163397448278999e-1, 9.82793723247329054082e-1, 1.570796326794896558e0];
const ATANLO = [2.26987774529616870924e-17, 3.06161699786838301793e-17, 1.39033110312309984516e-17, 6.12323399573676603587e-17];
const AT0 = 3.33333333333329318027e-1;
const AT1 = -1.99999999998764832476e-1;
const AT2 = 1.42857142725034663711e-1;
const AT3 = -1.1111110405462355788e-1;
const AT4 = 9.09088713343650656196e-2;
const AT5 = -7.69187620504482999495e-2;
const AT6 = 6.66107313738753120669e-2;
const AT7 = -5.83357013379057348645e-2;
const AT8 = 4.97687799461593236017e-2;
const AT9 = -3.6531572744216915527e-2;
const AT10 = 1.62858201153657823623e-2;

export function atan(x: number): number {
  const hx = hiWord(x);
  const ix = hx & 0x7fffffff;
  let id: number;
  if (ix >= 0x44100000) {
    if (x !== x) return x + x;
    return hx > 0 ? ATANHI[3] + ATANLO[3] : -ATANHI[3] - ATANLO[3];
  }
  if (ix < 0x3fdc0000) {
    if (ix < 0x3e400000) return x;
    id = -1;
  } else {
    x = Math.abs(x);
    if (ix < 0x3ff30000) {
      if (ix < 0x3fe60000) {
        id = 0;
        x = (2.0 * x - 1) / (2.0 + x);
      } else {
        id = 1;
        x = (x - 1) / (x + 1);
      }
    } else if (ix < 0x40038000) {
      id = 2;
      x = (x - 1.5) / (1 + 1.5 * x);
    } else {
      id = 3;
      x = -1.0 / x;
    }
  }
  const z = x * x;
  const w = z * z;
  const s1 = z * (AT0 + w * (AT2 + w * (AT4 + w * (AT6 + w * (AT8 + w * AT10)))));
  const s2 = w * (AT1 + w * (AT3 + w * (AT5 + w * (AT7 + w * AT9))));
  if (id < 0) return x - x * (s1 + s2);
  const r = ATANHI[id] - (x * (s1 + s2) - ATANLO[id] - x);
  return hx < 0 ? -r : r;
}

const TINY = 1.0e-300;
const PI_O_4 = 7.85398163397448279e-1;
const PI_O_2 = 1.570796326794896558e0;
const PI_LO = 1.2246467991473531772e-16;

export function atan2(y: number, x: number): number {
  if (x !== x || y !== y) return x + y;
  if (x === 1) return atan(y);
  const hx = hiWord(x);
  const lx = U32[LO];
  const ix = hx & 0x7fffffff;
  const hy = hiWord(y);
  const ly = U32[LO];
  const iy = hy & 0x7fffffff;
  let m = ((hy >> 31) & 1) | ((hx >> 30) & 2);
  if ((iy | ly) === 0) {
    if (m < 2) return y;
    return m === 2 ? PI + TINY : -PI - TINY;
  }
  if ((ix | lx) === 0) return hy < 0 ? -PI_O_2 - TINY : PI_O_2 + TINY;
  if (ix === 0x7ff00000) {
    if (iy === 0x7ff00000) {
      if (m === 0) return PI_O_4 + TINY;
      if (m === 1) return -PI_O_4 - TINY;
      if (m === 2) return 3.0 * PI_O_4 + TINY;
      return -3.0 * PI_O_4 - TINY;
    }
    if (m === 0) return 0;
    if (m === 1) return -0;
    if (m === 2) return PI + TINY;
    return -PI - TINY;
  }
  if (iy === 0x7ff00000) return hy < 0 ? -PI_O_2 - TINY : PI_O_2 + TINY;
  const k = (iy - ix) >> 20;
  let z: number;
  if (k > 60) {
    z = PI_O_2 + 0.5 * PI_LO;
    m &= 1;
  } else if (hx < 0 && k < -60) {
    z = 0.0;
  } else {
    z = atan(Math.abs(y / x));
  }
  if (m === 0) return z;
  if (m === 1) return -z;
  if (m === 2) return PI - (z - PI_LO);
  return z - PI_LO - PI;
}

// ---------------------------------------------------------------------------------------------------------------------
// exp, log, log2 (fdlibm)

const O_THRESHOLD = 7.09782712893383973096e2;
const U_THRESHOLD = -7.4513321910194110842e2;
const LN2HI = [6.9314718036912381649e-1, -6.9314718036912381649e-1];
const LN2LO = [1.90821492927058770002e-10, -1.90821492927058770002e-10];
const HALF = [0.5, -0.5];
const INVLN2 = 1.442695040888963387;
const P1 = 1.66666666666666019037e-1;
const P2 = -2.77777777770155933842e-3;
const P3 = 6.61375632143793436117e-5;
const P4 = -1.6533902205465251539e-6;
const P5 = 4.13813679705723846039e-8;
const E = 2.718281828459045;
const HUGE = 1.0e300;
const TWOM1000 = 9.3326361850321887899e-302;
const TWO1023 = 8.988465674311579539e307;

export function exp(x: number): number {
  let hi = 0;
  let lo = 0;
  let k = 0;
  let hx = hiWord(x);
  const xsb = (hx >> 31) & 1;
  hx &= 0x7fffffff;
  if (hx >= 0x40862e42) {
    if (hx >= 0x7ff00000) {
      if (x !== x) return x + x;
      return xsb === 0 ? x : 0.0;
    }
    if (x > O_THRESHOLD) return HUGE * HUGE;
    if (x < U_THRESHOLD) return TWOM1000 * TWOM1000;
  }
  if (hx > 0x3fd62e42) {
    if (hx < 0x3ff0a2b2) {
      if (x === 1.0) return E;
      hi = x - LN2HI[xsb];
      lo = LN2LO[xsb];
      k = 1 - xsb - xsb;
    } else {
      k = (INVLN2 * x + HALF[xsb]) | 0;
      const t = k;
      hi = x - t * LN2HI[0];
      lo = t * LN2LO[0];
    }
    x = hi - lo;
  } else if (hx < 0x3e300000) {
    return 1 + x;
  } else {
    k = 0;
  }
  const t = x * x;
  const twopk = k >= -1021 ? POW2[k + 1074] : POW2[k + 2074];
  const c = x - t * (P1 + t * (P2 + t * (P3 + t * (P4 + t * P5))));
  if (k === 0) return 1 - ((x * c) / (c - 2.0) - x);
  const y = 1 - (lo - (x * c) / (2.0 - c) - hi);
  if (k >= -1021) {
    if (k === 1024) return y * 2.0 * TWO1023;
    return y * twopk;
  }
  return y * twopk * TWOM1000;
}

const LN2_HI = 6.9314718036912381649e-1;
const LN2_LO = 1.90821492927058770002e-10;
const TWO54 = 1.8014398509481984e16;
const LG1 = 6.66666666666673513e-1;
const LG2 = 3.999999999940941908e-1;
const LG3 = 2.857142874366239149e-1;
const LG4 = 2.222219843214978396e-1;
const LG5 = 1.818357216161805012e-1;
const LG6 = 1.531383769920937332e-1;
const LG7 = 1.479819860511658591e-1;

export function log(x: number): number {
  let hx = hiWord(x);
  const lx = U32[LO];
  let k = 0;
  if (hx < 0x00100000) {
    if (((hx & 0x7fffffff) | lx) === 0) return -Infinity;
    if (hx < 0) return NaN;
    k -= 54;
    x *= TWO54;
    hx = hiWord(x);
  }
  if (hx >= 0x7ff00000) return x + x;
  k += (hx >> 20) - 1023;
  hx &= 0x000fffff;
  let i = (hx + 0x95f64) & 0x100000;
  x = withHigh(x, hx | (i ^ 0x3ff00000));
  k += i >> 20;
  const f = x - 1.0;
  let dk: number;
  if ((0x000fffff & (2 + hx)) < 3) {
    if (f === 0) {
      if (k === 0) return 0;
      dk = k;
      return dk * LN2_HI + dk * LN2_LO;
    }
    const R = f * f * (0.5 - 0.33333333333333333 * f);
    if (k === 0) return f - R;
    dk = k;
    return dk * LN2_HI - (R - dk * LN2_LO - f);
  }
  const s = f / (2.0 + f);
  dk = k;
  const z = s * s;
  i = hx - 0x6147a;
  const w = z * z;
  const j = 0x6b851 - hx;
  const t1 = w * (LG2 + w * (LG4 + w * LG6));
  const t2 = z * (LG1 + w * (LG3 + w * (LG5 + w * LG7)));
  i |= j;
  const R = t2 + t1;
  if (i > 0) {
    const hfsq = 0.5 * f * f;
    if (k === 0) return f - (hfsq - s * (hfsq + R));
    return dk * LN2_HI - (hfsq - (s * (hfsq + R) + dk * LN2_LO) - f);
  }
  if (k === 0) return f - s * (f - R);
  return dk * LN2_HI - (s * (f - R) - dk * LN2_LO - f);
}

function kLog1p(f: number): number {
  const s = f / (2.0 + f);
  const z = s * s;
  const w = z * z;
  const t1 = w * (LG2 + w * (LG4 + w * LG6));
  const t2 = z * (LG1 + w * (LG3 + w * (LG5 + w * LG7)));
  const R = t2 + t1;
  const hfsq = 0.5 * f * f;
  return s * (hfsq + R);
}

const IVLN2HI = 1.44269504072144627571e0;
const IVLN2LO = 1.67517131648865118353e-10;

export function log2(x: number): number {
  let hx = hiWord(x);
  const lx = U32[LO];
  let k = 0;
  if (hx < 0x00100000) {
    if (((hx & 0x7fffffff) | lx) === 0) return -Infinity;
    if (hx < 0) return NaN;
    k -= 54;
    x *= TWO54;
    hx = hiWord(x);
  }
  if (hx >= 0x7ff00000) return x + x;
  if (x === 1) return 0;
  k += (hx >> 20) - 1023;
  hx &= 0x000fffff;
  const i = (hx + 0x95f64) & 0x100000;
  x = withHigh(x, hx | (i ^ 0x3ff00000));
  k += i >> 20;
  const y = k;
  const f = x - 1.0;
  const hfsq = 0.5 * f * f;
  const r = kLog1p(f);
  const hi = clearLow(f - hfsq);
  const lo = f - hi - hfsq + r;
  let valHi = hi * IVLN2HI;
  let valLo = (lo + hi) * IVLN2LO + lo * IVLN2HI;
  const w = y + valHi;
  valLo += y - w + valHi;
  valHi = w;
  return valLo + valHi;
}

// ---------------------------------------------------------------------------------------------------------------------
// pow: V8 math::pow özel durumları + fdlibm (ieee754.cc legacy::pow)

const BP = [1.0, 1.5];
const DP_H = [0.0, 5.84962487220764160156e-1];
const DP_L = [0.0, 1.35003920212974897128e-8];
const TWO53 = 9007199254740992.0;
const L1 = 5.99999999999994648725e-1;
const L2 = 4.28571428578550184252e-1;
const L3 = 3.33333329818377432918e-1;
const L4 = 2.72728123808534006489e-1;
const L5 = 2.30660745775561754067e-1;
const L6 = 2.06975017800338417784e-1;
const LG2P = 6.93147180559945286227e-1;
const LG2_H = 6.93147182464599609375e-1;
const LG2_L = -1.90465429995776804525e-9;
const OVT = 8.0085662595372944372e-17;
const CP = 9.61796693925975554329e-1;
const CP_H = 9.61796700954437255859e-1;
const CP_L = -7.02846165095275826516e-9;
const IVLN2 = 1.442695040888963387;
const IVLN2_H = 1.44269502162933349609e0;
const IVLN2_L = 1.92596299112661746887e-8;

function fdlibmPow(x: number, y: number): number {
  let hx = hiWord(x);
  const lx = U32[LO];
  const hy = hiWord(y);
  const ly = U32[LO];
  let ix = hx & 0x7fffffff;
  const iy = hy & 0x7fffffff;
  // Hepsi sayıyla başlar: başlangıç değeri olmayan değişken (undefined) derleyicide her ara sonucu kutulatıyordu (5 kat yavaş)
  let i = 0;
  let j = 0;
  let k = 0;
  let n = 0;
  let z = 0;
  let t = 0;
  let t1 = 0;
  let t2 = 0;
  let r = 0;
  let u = 0;
  let v = 0;
  let w = 0;
  if ((iy | ly) === 0) return 1;
  if (ix > 0x7ff00000 || (ix === 0x7ff00000 && lx !== 0) || iy > 0x7ff00000 || (iy === 0x7ff00000 && ly !== 0)) return x + y;
  let yisint = 0;
  if (hx < 0) {
    if (iy >= 0x43400000) {
      yisint = 2;
    } else if (iy >= 0x3ff00000) {
      k = (iy >> 20) - 0x3ff;
      if (k > 20) {
        j = ly >>> (52 - k);
        if ((j << (52 - k)) === (ly | 0)) yisint = 2 - (j & 1);
      } else if (ly === 0) {
        j = iy >> (20 - k);
        if ((j << (20 - k)) === iy) yisint = 2 - (j & 1);
      }
    }
  }
  if (ly === 0) {
    if (iy === 0x7ff00000) {
      if (((ix - 0x3ff00000) | lx) === 0) return y - y;
      if (ix >= 0x3ff00000) return hy >= 0 ? y : 0;
      return hy < 0 ? -y : 0;
    }
    if (iy === 0x3ff00000) return hy < 0 ? 1 / x : x;
    if (hy === 0x40000000) return x * x;
    if (hy === 0x3fe00000 && hx >= 0) return Math.sqrt(x);
  }
  let ax = Math.abs(x);
  if (lx === 0) {
    if (ix === 0x7ff00000 || ix === 0 || ix === 0x3ff00000) {
      z = ax;
      if (hy < 0) z = 1 / z;
      if (hx < 0) {
        if (((ix - 0x3ff00000) | yisint) === 0) z = NaN;
        else if (yisint === 1) z = -z;
      }
      return z;
    }
  }
  n = (hx >> 31) + 1;
  if ((n | yisint) === 0) return NaN;
  let s = 1;
  if ((n | (yisint - 1)) === 0) s = -1;
  if (iy > 0x41e00000) {
    if (iy > 0x43f00000) {
      if (ix <= 0x3fefffff) return hy < 0 ? HUGE * HUGE : TINY * TINY;
      if (ix >= 0x3ff00000) return hy > 0 ? HUGE * HUGE : TINY * TINY;
    }
    if (ix < 0x3fefffff) return hy < 0 ? s * HUGE * HUGE : s * TINY * TINY;
    if (ix > 0x3ff00000) return hy > 0 ? s * HUGE * HUGE : s * TINY * TINY;
    t = ax - 1;
    w = t * t * (0.5 - t * (0.3333333333333333333333 - t * 0.25));
    u = IVLN2_H * t;
    v = t * IVLN2_L - w * IVLN2;
    t1 = clearLow(u + v);
    t2 = v - (t1 - u);
  } else {
    n = 0;
    if (ix < 0x00100000) {
      ax *= TWO53;
      n -= 53;
      ix = hiWord(ax);
    }
    n += (ix >> 20) - 0x3ff;
    j = ix & 0x000fffff;
    ix = j | 0x3ff00000;
    if (j <= 0x3988e) {
      k = 0;
    } else if (j < 0xbb67a) {
      k = 1;
    } else {
      k = 0;
      n += 1;
      ix -= 0x00100000;
    }
    ax = withHigh(ax, ix);
    u = ax - BP[k];
    v = 1 / (ax + BP[k]);
    const ss = u * v;
    const sH = clearLow(ss);
    let tH = fromWords(((ix >> 1) | 0x20000000) + 0x00080000 + (k << 18), 0);
    let tL = ax - (tH - BP[k]);
    const sL = v * (u - sH * tH - sH * tL);
    let s2 = ss * ss;
    r = s2 * s2 * (L1 + s2 * (L2 + s2 * (L3 + s2 * (L4 + s2 * (L5 + s2 * L6)))));
    r += sL * (sH + ss);
    s2 = sH * sH;
    tH = clearLow(3.0 + s2 + r);
    tL = r - (tH - 3.0 - s2);
    u = sH * tH;
    v = sL * tH + tL * ss;
    const pH = clearLow(u + v);
    const pL = v - (pH - u);
    const zH = CP_H * pH;
    const zL = CP_L * pH + pL * CP + DP_L[k];
    t = n;
    t1 = clearLow(zH + zL + DP_H[k] + t);
    t2 = zL - (t1 - t - DP_H[k] - zH);
  }
  const y1 = clearLow(y);
  let pL = (y - y1) * t1 + y * t2;
  let pH = y1 * t1;
  z = pL + pH;
  j = hiWord(z);
  i = U32[LO];
  if (j >= 0x40900000) {
    if (((j - 0x40900000) | i) !== 0) return s * HUGE * HUGE;
    if (pL + OVT > z - pH) return s * HUGE * HUGE;
  } else if ((j & 0x7fffffff) >= 0x4090cc00) {
    if (((j - 0xc090cc00) | i) !== 0) return s * TINY * TINY;
    if (pL <= z - pH) return s * TINY * TINY;
  }
  i = j & 0x7fffffff;
  k = (i >> 20) - 0x3ff;
  n = 0;
  if (i > 0x3fe00000) {
    n = j + (0x00100000 >> (k + 1));
    k = ((n & 0x7fffffff) >> 20) - 0x3ff;
    t = fromWords(n & ~(0x000fffff >> k), 0);
    n = ((n & 0x000fffff) | 0x00100000) >> (20 - k);
    if (j < 0) n = -n;
    pH -= t;
  }
  t = clearLow(pL + pH);
  u = t * LG2_H;
  v = (pL - (t - pH)) * LG2P + t * LG2_L;
  z = u + v;
  w = v - (z - u);
  t = z * z;
  t1 = z - t * (P1 + t * (P2 + t * (P3 + t * (P4 + t * P5))));
  r = (z * t1) / (t1 - 2 - (w + z * w));
  z = 1 - (r - z);
  j = hiWord(z);
  j = (j + (n << 20)) | 0;
  if ((j >> 20) <= 0) z = scalbn(z, n);
  else z = withHigh(z, j);
  return s * z;
}

/** x^y; ** yerine de kullanılır. */
export function pow(x: number, y: number): number {
  if (y !== y) return NaN;
  if ((y === Infinity || y === -Infinity) && (x === 1 || x === -1)) return NaN;
  if (y === 2) return x * x;
  if (y === 0.5) return x === Infinity || x === -Infinity ? Infinity : Math.sqrt(x + 0);
  return fdlibmPow(x, y);
}

// ---------------------------------------------------------------------------------------------------------------------
// hypot (V8 Torque MathHypot hızlı yolu)

export function hypot2(a: number, b: number): number {
  a = Math.abs(a);
  b = Math.abs(b);
  if (a === Infinity || b === Infinity) return Infinity;
  if (a !== a || b !== b) return NaN;
  const max = a > b ? a : b;
  if (max === 0) return 0;
  const x = a / max;
  const y = b / max;
  return Math.sqrt(x * x + y * y) * max;
}

export function hypot3(a: number, b: number, c: number): number {
  a = Math.abs(a);
  b = Math.abs(b);
  c = Math.abs(c);
  if (a === Infinity || b === Infinity || c === Infinity) return Infinity;
  if (a !== a || b !== b || c !== c) return NaN;
  let max = a > b ? a : b;
  if (c > max) max = c;
  if (max === 0) return 0;
  const x = a / max;
  const y = b / max;
  const z = c / max;
  const powerA = x * x;
  const powerB = y * y;
  const compensation = powerA + powerB - powerA - powerB;
  const powerC = z * z - compensation;
  return Math.sqrt(powerA + powerB + powerC) * max;
}

// ---------------------------------------------------------------------------------------------------------------------
// Salınım dalgası

const W_TAU = 6.283185307179586;
const W_INV_TAU = 0.15915494309189535;
const W_PI = 3.141592653589793;
const W_HALF_PI = 1.5707963267948966;
const W3 = -1 / 6;
const W5 = 1 / 120;
const W7 = -1 / 5040;
const W9 = 1 / 362880;
const W11 = -1 / 39916800;

/**
 * Ucuz sinüs: pilot alışkanlığı gibi yavaş salınımlar için (|hata| < 6e-8; uçuş fiziğinde ve açı hesabında sin kullanılır).
 * 2π'ye göre indirgenir, [−π/2, π/2]'de 11. dereceden Taylor çokterimlisi; yalnız toplama, çarpma ve Math.floor: her motorda
 * aynı. Formasyondaki her uçak her adımda büyük bağımsız değişkenli 6 sin ediyordu (simülasyondaki sin çağrılarının %90'ı).
 */
export function wave(x: number): number {
  let r = x - Math.floor(x * W_INV_TAU + 0.5) * W_TAU;
  if (r > W_HALF_PI) r = W_PI - r;
  else if (r < -W_HALF_PI) r = -W_PI - r;
  const r2 = r * r;
  return r + r * r2 * (W3 + r2 * (W5 + r2 * (W7 + r2 * (W9 + r2 * W11))));
}

// ---------------------------------------------------------------------------------------------------------------------
// Denetim açıları (Abramowitz-Stegun 4.4.46 ve 4.4.49 çokterimlileri)

const AC0 = 1.570796305;
const AC1 = -0.2145988016;
const AC2 = 0.0889789874;
const AC3 = -0.0501743046;
const AC4 = 0.030891881;
const AC5 = -0.0170881256;
const AC6 = 0.0066700901;
const AC7 = -0.0012624911;
const QT2 = -0.3333314528;
const QT4 = 0.1999355085;
const QT6 = -0.1420889944;
const QT8 = 0.1065626393;
const QT10 = -0.07528964;
const QT12 = 0.0429096138;
const QT14 = -0.0161657367;
const QT16 = 0.0028662257;

/**
 * Ucuz acos (|hata| < 2,2e-8 rad): pilotun hata açıları gibi denetim hesapları için; açının kendisi gereken yerde acos.
 * √(1 − |x|) ile 7. dereceden çokterimli; yalnız toplama, çarpma ve karekök: her motorda aynı. |x| ≥ 1 ve NaN tam işleve
 * gider (uçlar tam 0 ve π). Pilot her uçak için her adımda bir kez ediyordu; acos'un yarı süresi.
 */
export function acosFast(x: number): number {
  const a = Math.abs(x);
  if (!(a < 1)) return acos(x);
  const p = Math.sqrt(1 - a) * (AC0 + a * (AC1 + a * (AC2 + a * (AC3 + a * (AC4 + a * (AC5 + a * (AC6 + a * AC7)))))));
  return x < 0 ? W_PI - p : p;
}

/** atan(t), 0 ≤ t ≤ 1 (|hata| < 2e-8). */
function atanUnit(t: number): number {
  const t2 = t * t;
  return t * (1 + t2 * (QT2 + t2 * (QT4 + t2 * (QT6 + t2 * (QT8 + t2 * (QT10 + t2 * (QT12 + t2 * (QT14 + t2 * QT16))))))));
}

/**
 * Ucuz atan2 (|hata| < 2e-8 rad; acosFast gibi denetim açıları için, atan2'nin yarı süresinden az). Sıfır, sonsuz ve NaN
 * girdiler tam işleve gider: işaret kuralları (±0, ±π) aynı kalır.
 */
export function atan2Fast(y: number, x: number): number {
  const ax = Math.abs(x);
  const ay = Math.abs(y);
  if (!(ax > 0 && ay > 0 && ax < Infinity && ay < Infinity)) return atan2(y, x);
  let r = ay <= ax ? atanUnit(ay / ax) : W_HALF_PI - atanUnit(ax / ay);
  if (x < 0) r = W_PI - r;
  return y < 0 ? -r : r;
}

// ---------------------------------------------------------------------------------------------------------------------
// three.js'in trigonometri kullanan dönüşümleri (0.172 ile aynı işlem sırası, Math.* yerine yukarıdakiler)

const QC4 = 1 / 24;
const QC6 = 1 / 720;
const QC8 = 1 / 40320;
const QC10 = 1 / 3628800;

/**
 * Quaternion.setFromAxisAngle (eksen birim vektör). Küçük açıda (uçağın bir adımdaki dönüşü, |açı/2| < 0,126) sin ve cos
 * çokterimliyle birlikte: sin aynısı (doSin0), cos 10. dereceden Taylor (|hata| < 1 ULP; glibc'nin tablolu yolundan
 * son bitte ayrışabilir). Her uçak her adımda buradan geçiyor.
 */
export function quatFromAxisAngle(q: Quaternion, ax: number, ay: number, az: number, angle: number): Quaternion {
  const half = angle / 2;
  const a = Math.abs(half);
  let s: number;
  let c: number;
  if (a < 0.126) {
    const xx = half * half;
    s = a < K_3E5 ? half : half + ((((S5 * xx + S4) * xx + S3) * xx + S2) * xx + S1) * half * xx;
    c = 1 - xx * (0.5 - xx * (QC4 - xx * (QC6 - xx * (QC8 - xx * QC10))));
  } else {
    s = sin(half);
    c = cos(half);
  }
  return q.set(ax * s, ay * s, az * s, c);
}

/** Quaternion.setFromEuler(new Euler(x, y, z, 'YXZ')). */
export function quatFromEulerYXZ(q: Quaternion, x: number, y: number, z: number): Quaternion {
  const c1 = cos(x / 2);
  const c2 = cos(y / 2);
  const c3 = cos(z / 2);
  const s1 = sin(x / 2);
  const s2 = sin(y / 2);
  const s3 = sin(z / 2);
  return q.set(
    s1 * c2 * c3 + c1 * s2 * s3,
    c1 * s2 * c3 - s1 * c2 * s3,
    c1 * c2 * s3 - s1 * s2 * c3,
    c1 * c2 * c3 + s1 * s2 * s3,
  );
}

/** Quaternion.slerp(qb, t): q yerinde değişir. */
export function quatSlerp(q: Quaternion, qb: Quaternion, t: number): Quaternion {
  if (t === 0) return q;
  if (t === 1) return q.copy(qb);
  const x = q.x;
  const y = q.y;
  const z = q.z;
  const w = q.w;
  let cosHalfTheta = w * qb.w + x * qb.x + y * qb.y + z * qb.z;
  let bx = qb.x;
  let by = qb.y;
  let bz = qb.z;
  let bw = qb.w;
  if (cosHalfTheta < 0) {
    bw = -bw;
    bx = -bx;
    by = -by;
    bz = -bz;
    cosHalfTheta = -cosHalfTheta;
  }
  if (cosHalfTheta >= 1.0) return q.set(x, y, z, w);
  const sqrSinHalfTheta = 1.0 - cosHalfTheta * cosHalfTheta;
  if (sqrSinHalfTheta <= Number.EPSILON) {
    const s = 1 - t;
    return q.set(s * x + t * bx, s * y + t * by, s * z + t * bz, s * w + t * bw).normalize();
  }
  const sinHalfTheta = Math.sqrt(sqrSinHalfTheta);
  const halfTheta = atan2(sinHalfTheta, cosHalfTheta);
  const ratioA = sin((1 - t) * halfTheta) / sinHalfTheta;
  const ratioB = sin(t * halfTheta) / sinHalfTheta;
  return q.set(x * ratioA + bx * ratioB, y * ratioA + by * ratioB, z * ratioA + bz * ratioB, w * ratioA + bw * ratioB);
}
