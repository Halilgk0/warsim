// Açılışta üretilen dokuların pikselleri (2026-12-31): saf hesap, ekran kartı ve sayfa bilmez. Oyun açılırken işçilerde
// hesaplanır (pixelWorker.ts, pixelLoad.ts), işçi yoksa ihtiyaç anında aynı işlevlerle. Zayıf telefonda bu hesaplar ana menüyü bir
// saniyeden uzun donduruyordu. Tohumlar sabit: her cihazda aynı doku.

import { mulberry32, smoothstep } from '../core/pure';

/** Basit değer gürültüsü (doku üretimi için, tohumlu). */
function valueNoise(seed: number, cells: number): (u: number, v: number) => number {
  const g: number[] = [];
  let s = seed;
  for (let i = 0; i < (cells + 1) * (cells + 1); i++) {
    s = (s * 16807) % 2147483647;
    g.push(s / 2147483647);
  }
  const at = (x: number, y: number) => g[y * (cells + 1) + x];
  return (u, v) => {
    const x = Math.min(Math.max(u, 0), 0.9999) * cells;
    const y = Math.min(Math.max(v, 0), 0.9999) * cells;
    const ix = Math.floor(x);
    const iy = Math.floor(y);
    const fx = x - ix;
    const fy = y - iy;
    const sx = fx * fx * (3 - 2 * fx);
    const sy = fy * fy * (3 - 2 * fy);
    const a = at(ix, iy) + (at(ix + 1, iy) - at(ix, iy)) * sx;
    const b = at(ix, iy + 1) + (at(ix + 1, iy + 1) - at(ix, iy + 1)) * sx;
    return a + (b - a) * sy;
  };
}

/**
 * Parçacık dokusu: 2×2 hücre. Üçü topak topak duman (iç içe yumuşak lekeler, ince gürültü), dördüncüsü yumuşak yuvarlak (parlama).
 * Renk beyaz (ton örnek renginden gelir), saydamlık hücre kenarında sıfır.
 */
function puff(): Uint8ClampedArray {
  const N = 256;
  const data = new Uint8ClampedArray(N * 2 * N * 2 * 4);
  let seed = 11;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let cell = 0; cell < 4; cell++) {
    // Doku dikey çevrilir: uv'de (c % 2, ⌊c / 2⌋) hücresi tuvalde alttan yukarı
    const ox = (cell % 2) * N;
    const oy = (1 - Math.floor(cell / 2)) * N;
    const blobs: { x: number; y: number; r: number }[] = [];
    if (cell < 3) {
      blobs.push({ x: (rnd() - 0.5) * 0.1, y: (rnd() - 0.5) * 0.1, r: 0.42 });
      for (let i = 0; i < 9; i++) {
        const a = rnd() * Math.PI * 2;
        const d = 0.18 + rnd() * 0.24;
        blobs.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, r: 0.16 + rnd() * 0.14 });
      }
    }
    const n1 = valueNoise(37 + cell * 101, 6);
    const n2 = valueNoise(91 + cell * 57, 14);
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) {
        const u = ((x + 0.5) / N) * 2 - 1;
        const v = ((y + 0.5) / N) * 2 - 1;
        const r = Math.sqrt(u * u + v * v);
        let a: number;
        let shade = 1;
        if (cell === 3) a = Math.exp(-r * r * 4.5);
        else {
          let sum = 0;
          for (const b of blobs) sum += Math.exp(-(((u - b.x) ** 2 + (v - b.y) ** 2) / (b.r * b.r)) * 2.2);
          const n = 0.6 * n1((u + 1) / 2, (v + 1) / 2) + 0.4 * n2((u + 1) / 2, (v + 1) / 2);
          a = (1 - Math.exp(-sum * 2.6)) * (0.7 + 0.3 * n);
          // Lekelerin iç kısımları biraz koyu: topak topak hacim
          shade = 0.78 + 0.22 * n;
        }
        a *= 1 - smoothstep(0.8, 1, r);
        const i = ((oy + y) * N * 2 + ox + x) * 4;
        const c = Math.round(255 * shade);
        data[i] = c;
        data[i + 1] = c;
        data[i + 2] = c;
        data[i + 3] = Math.round(255 * Math.min(1, a));
      }
    }
  }
  return data;
}

/**
 * 2×2 hücre: üçü krater (çukur, dudak, ışınsal saçılma; kenar düzensiz), dördüncüsü is lekesi (düzensiz kara leke,
 * kül benekleri). Renk gri değer (ton malzeme renginden: toprak ya da çöl), saydamlık kapsama.
 */
function scorch(): Uint8ClampedArray {
  const N = 256;
  const data = new Uint8ClampedArray(N * 2 * N * 2 * 4);
  for (let cell = 0; cell < 4; cell++) {
    const ox = (cell % 2) * N;
    const oy = (1 - Math.floor(cell / 2)) * N;
    const n1 = valueNoise(13 + cell * 71, 5);
    const n2 = valueNoise(57 + cell * 29, 16);
    // Açıya bağlı gürültü: ışınlar (0–1 açı ekseni, 28 hücre: krater başına ~10 belirgin ışın)
    const n3 = valueNoise(101 + cell * 43, 28);
    const n4 = valueNoise(211 + cell * 17, 40);
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) {
        const u = ((x + 0.5) / N) * 2 - 1;
        const v = ((y + 0.5) / N) * 2 - 1;
        const r = Math.sqrt(u * u + v * v);
        const ang = Math.atan2(v, u) / (Math.PI * 2) + 0.5;
        const m1 = n1((u + 1) / 2, (v + 1) / 2);
        const m2 = n2((u + 1) / 2, (v + 1) / 2);
        let a: number;
        let val: number;
        if (cell < 3) {
          // Işın: açı gürültüsünün tepeleri; uzakta incelir
          const ray = Math.pow(n3(ang, 0.5), 3) * 1.6;
          const edge = 0.42 + 0.18 * m1 + 0.42 * Math.min(ray, 1);
          a = 1 - smoothstep(edge * 0.55, edge, r);
          // Çukur koyu, dudak açık (yeni atılmış toprak), saçılan toprak orta; çukurun çevresi isli
          const pit = 1 - smoothstep(0.02, 0.24, r);
          const rim = Math.exp(-(((r - 0.27) / 0.1) ** 2)) * (0.75 + 0.5 * m1);
          const soot = 1 - smoothstep(0.12, 0.55, r);
          val = (0.6 + 0.24 * rim) * (1 - 0.8 * pit) * (1 - 0.3 * soot * (1 - rim));
          val *= 0.8 + 0.3 * m2;
          // Saçılmış topaklar: dış kenarda seyrek koyu benekler
          if (n4((u + 1) / 2, (v + 1) / 2) > 0.72 && r > 0.3) {
            val *= 0.7;
            a = Math.max(a, 0.55 * (1 - smoothstep(0.75, 0.95, r)));
          }
          a *= 0.92;
        } else {
          // Is lekesi: düzensiz kara leke, ortası daha koyu, kül benekleri
          const d = r + 0.38 * (m1 - 0.5);
          a = (1 - smoothstep(0.35, 0.85, d)) * (0.75 + 0.25 * m2);
          val = 0.16 + 0.22 * smoothstep(0.1, 0.7, d) + 0.12 * m2;
          if (n4((u + 1) / 2, (v + 1) / 2) > 0.78) val += 0.25;
        }
        a *= 1 - smoothstep(0.9, 1, r);
        const i = ((oy + y) * N * 2 + ox + x) * 4;
        const c = Math.round(255 * Math.min(1, Math.max(0, val)));
        data[i] = c;
        data[i + 1] = c;
        data[i + 2] = c;
        data[i + 3] = Math.round(255 * Math.min(1, Math.max(0, a)));
      }
    }
  }
  return data;
}

/**
 * Kar gürültüsü: döşenen 128 × 128 doku, bir kez (kış haritası ilk açılınca). Ortalama 0,5: uzakta küçültülmüş düzeyler
 * nötre döner, kıpırtı olmaz. R büyük dalga (karede 4–16 tepe), G orta (12–40), B ince (40–64), A boyuna çizgi (enine ~35, boyuna
 * 3; küreme ve teker izi). Rastgele yerlere serpilen yumuşak lekelerden: kafes gürültüsünün ızgarası eğik bakışta karda
 * kareli desen olarak görünüyordu. Hesaplanan gürültü hem pahalı hem de hücre sınırında sert kenar veriyordu.
 */
function snow(): Uint8Array {
  const TEX = 128;
  const rng = mulberry32(271828);
  const data = new Uint8Array(TEX * TEX * 4);
  const acc = new Float32Array(TEX * TEX);
  // Yumuşak lekeler (yarıçap sx, sy piksel; kenarda sarar): alanı beş kat örtecek sayıda, ağırlık w
  const add = (sx: number, sy: number, w: number): void => {
    const n = Math.round((TEX * TEX * 1.6) / (sx * sy));
    const rx = Math.ceil(sx * 2.2);
    const ry = Math.ceil(sy * 2.2);
    const ex = new Float32Array(rx * 2 + 1);
    const ey = new Float32Array(ry * 2 + 1);
    const amp = w / Math.sqrt(1.6);
    for (let k = 0; k < n; k++) {
      const cx = rng() * TEX;
      const cy = rng() * TEX;
      const ix = Math.floor(cx);
      const iy = Math.floor(cy);
      const a = (rng() < 0.5 ? -1 : 1) * amp;
      for (let i = -rx; i <= rx; i++) ex[i + rx] = Math.exp(-(((ix + i - cx) / sx) ** 2));
      for (let j = -ry; j <= ry; j++) ey[j + ry] = a * Math.exp(-(((iy + j - cy) / sy) ** 2));
      for (let j = -ry; j <= ry; j++) {
        const row = ((iy + j) & (TEX - 1)) * TEX;
        const q = ey[j + ry];
        for (let i = -rx; i <= rx; i++) acc[row + ((ix + i) & (TEX - 1))] += q * ex[i + rx];
      }
    }
  };
  // Ortalama 0,5, standart sapma 0,19 (uçlar kırpılır): bütün kanallar aynı güçte
  const put = (ch: number): void => {
    let m = 0;
    for (const v of acc) m += v;
    m /= acc.length;
    let d = 0;
    for (const v of acc) d += (v - m) ** 2;
    d = Math.sqrt(d / acc.length);
    for (let i = 0; i < acc.length; i++) data[i * 4 + ch] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + (0.19 * (acc[i] - m)) / d)));
    acc.fill(0);
  };
  add(12, 12, 1);
  add(5.5, 5.5, 0.5);
  add(2.8, 2.8, 0.25);
  put(0);
  add(4.2, 4.2, 1);
  add(2.1, 2.1, 0.6);
  put(1);
  add(1.35, 1.35, 1);
  put(2);
  add(1.5, 17, 1);
  add(0.9, 10, 0.5);
  put(3);
  return data;
}

/**
 * Kar yüzeyinin kabartması (2026-12-18; kullanıcı: "kar çok basit duruyor, açık alanlardaki kar tepeleri ve gölgeleri jpeg gibi"):
 * eskiden tümsekler renge boyanmış mavi lekelerdi, güneşle ilgisi yoktu. Bu doku yükseklik alanıdır, gölgelendirici eğimini
 * normale katar: sırtı güneş aydınlatır, arkası gökyüzünün mavisinde kalır. 256 × 256, döşenir; u (x) rüzgâr boyunca.
 * - Rüzgâra dik sırtlar (kar dalgaları): rüzgârın geldiği yüz yatık, arkası dik; üç boyda.
 * - Rüzgâr boyunca ince oluklar (sastrugi) ve yuvarlak topaklar.
 * rg eğim (0,5 düz; standart sapma ~0,17), b yükseklik (0,5 orta). Küçültülmüş düzeyler düzleşir: uzakta kıpırtı yok.
 */
function snowRelief(): Uint8Array {
  const S = 256;
  const rng = mulberry32(161803);
  const h = new Float32Array(S * S);
  const ex = new Float32Array(S);
  const ey = new Float32Array(S);
  /** lu, lv: u ve v yarıçapı (piksel); lee: rüzgâraltı yüzün oranı (1 bakışımlı); cover: alanı kaç kat örtsün; w ağırlık. */
  const blobs = (lu: number, lv: number, lee: number, cover: number, w: number): void => {
    const n = Math.round((S * S * cover) / (Math.PI * lu * lv * (1 + lee) * 0.5));
    const ru = Math.min(S / 2 - 1, Math.ceil(lu * 2.6));
    const rv = Math.min(S / 2 - 1, Math.ceil(lv * 2.6));
    for (let k = 0; k < n; k++) {
      const cu = rng() * S;
      const cv = rng() * S;
      const iu = Math.floor(cu);
      const iv = Math.floor(cv);
      const a = w * (0.45 + 1.1 * rng()) * (rng() < 0.18 ? -0.6 : 1);
      for (let i = -ru; i <= ru; i++) {
        const du = iu + i - cu;
        ex[i + ru] = Math.exp(-((du / (du > 0 ? lu * lee : lu)) ** 2));
      }
      for (let j = -rv; j <= rv; j++) ey[j + rv] = a * Math.exp(-(((iv + j - cv) / lv) ** 2));
      for (let j = -rv; j <= rv; j++) {
        const row = ((iv + j) & (S - 1)) * S;
        const q = ey[j + rv];
        for (let i = -ru; i <= ru; i++) h[row + ((iu + i) & (S - 1))] += q * ex[i + ru];
      }
    }
  };
  // Yumuşak kar dalgaları (rüzgâra dik biraz uzun, rüzgâraltı yüzü dik) ve yuvarlak topaklar. İnce uzun sastrugi denendi:
  // uzaktan fırçalanmış metal gibi çizgi çizgi görünüyordu
  blobs(9, 15, 0.5, 2.0, 1);
  blobs(4.6, 7.5, 0.5, 2.0, 0.46);
  blobs(2.3, 3.6, 0.55, 2.0, 0.2);
  blobs(6, 6, 1, 1.2, 0.34);
  blobs(1.4, 1.4, 1, 1.2, 0.06);
  const gx = new Float32Array(S * S);
  const gy = new Float32Array(S * S);
  let m = 0;
  let r = 0;
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const o = y * S + x;
      gx[o] = (h[y * S + ((x + 1) & (S - 1))] - h[y * S + ((x - 1) & (S - 1))]) * 0.5;
      gy[o] = (h[((y + 1) & (S - 1)) * S + x] - h[((y - 1) & (S - 1)) * S + x]) * 0.5;
      m += h[o];
      r += gx[o] ** 2 + gy[o] ** 2;
    }
  }
  m /= S * S;
  let d = 0;
  for (let i = 0; i < S * S; i++) d += (h[i] - m) ** 2;
  d = Math.sqrt(d / (S * S)) || 1;
  const k = 0.17 / (Math.sqrt(r / (2 * S * S)) || 1);
  const data = new Uint8Array(S * S * 4);
  const u8 = (v: number): number => Math.round(255 * Math.min(1, Math.max(0, v)));
  for (let i = 0; i < S * S; i++) {
    data[i * 4] = u8(0.5 + gx[i] * k);
    data[i * 4 + 1] = u8(0.5 + gy[i] * k);
    data[i * 4 + 2] = u8(0.5 + (0.19 * (h[i] - m)) / d);
    data[i * 4 + 3] = 255;
  }
  return data;
}

/**
 * Kabartma dokusu (256², kenarları birbirine oturur): sivri sırtlı, aşınmış yamaç. rg eğim, b yükseklik. Kaya, orman tepesi ve
 * çayırın engebesi bunu üç ölçekte okur.
 */
function relief(): Uint8Array {
  const S = 256;
  const rng = mulberry32(7723);
  const lat = (k: number) => Float32Array.from({ length: k * k }, () => rng());
  const at = (l: Float32Array, k: number, x: number, y: number): number => {
    const fx = ((x / S) * k + k * 4) % k;
    const fy = ((y / S) * k + k * 4) % k;
    const ix = Math.floor(fx);
    const iy = Math.floor(fy);
    let tx = fx - ix;
    let ty = fy - iy;
    tx = tx * tx * tx * (tx * (tx * 6 - 15) + 10);
    ty = ty * ty * ty * (ty * (ty * 6 - 15) + 10);
    const jx = (ix + 1) % k;
    const jy = (iy + 1) % k;
    const a = l[iy * k + ix];
    const b = l[iy * k + jx];
    const c = l[jy * k + ix];
    const d = l[jy * k + jx];
    return a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty;
  };
  const wx = lat(5);
  const wy = lat(5);
  const oct = [5, 10, 21, 43, 85].map((k) => ({ k, l: lat(k) }));
  const h = new Float32Array(S * S);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      // Bükülmüş koordinat: sırtlar kıvrılır
      const qx = x + (at(wx, 5, x, y) - 0.5) * 60;
      const qy = y + (at(wy, 5, x, y) - 0.5) * 60;
      let sum = 0;
      let amp = 1;
      let w = 1;
      for (const o of oct) {
        const r = 1 - Math.abs(2 * at(o.l, o.k, qx, qy) - 1);
        const v = r * r * w;
        sum += v * amp;
        w = Math.min(1, Math.max(0, v * 1.7));
        amp *= 0.52;
      }
      h[y * S + x] = sum;
    }
  }
  let lo = 1e9;
  let hi = -1e9;
  for (const v of h) {
    lo = Math.min(lo, v);
    hi = Math.max(hi, v);
  }
  const d = new Uint8Array(S * S * 4);
  const hAt = (x: number, y: number) => (h[((y + S) % S) * S + ((x + S) % S)] - lo) / (hi - lo);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const gx = (hAt(x + 1, y) - hAt(x - 1, y)) * 4.5;
      const gy = (hAt(x, y + 1) - hAt(x, y - 1)) * 4.5;
      const k = (y * S + x) * 4;
      d[k] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gx * 0.5)));
      d[k + 1] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gy * 0.5)));
      d[k + 2] = Math.round(255 * hAt(x, y));
      d[k + 3] = 255;
    }
  }
  return d;
}

/** Dalga normalleri (256², tekrarlı): rastgele yönlü 36 dalga; boyu büyük olan yüksek. rg eğim (0,5 düz). */
function wave(): Uint8Array {
  const S = 256;
  const rng = mulberry32(3391);
  const gx = new Float32Array(S * S);
  const gy = new Float32Array(S * S);
  // Tam sayı dalga sayıları: doku kenarları birbirine oturur. Rüzgâr yönünde (+x) yoğun
  const tab = new Float32Array(S);
  for (let i = 0; i < 36; i++) {
    const m = 3 + Math.floor(rng() ** 1.6 * 26);
    const a = (rng() - 0.5) * 2.4;
    const kx = Math.round(Math.cos(a) * m);
    const ky = Math.round(Math.sin(a) * m);
    const kl = Math.hypot(kx, ky);
    if (!kl) continue;
    const ph = rng() * Math.PI * 2;
    const s = 1 / Math.sqrt(kl);
    // Dalga dokuda tam sayıda döner: değerleri S girişli tablodan. Sivri tepe: ikinci uyum biraz eklenir
    for (let q = 0; q < S; q++) {
      const p = (q / S) * Math.PI * 2 + ph;
      tab[q] = (Math.cos(p) + 0.35 * Math.cos(2 * p)) * s;
    }
    const ux = kx / kl;
    const uy = ky / kl;
    for (let y = 0, o = 0; y < S; y++) {
      let q = (ky * y) & (S - 1);
      for (let x = 0; x < S; x++, o++) {
        gx[o] += ux * tab[q];
        gy[o] += uy * tab[q];
        q = (q + kx) & (S - 1);
      }
    }
  }
  let r = 0;
  for (let i = 0; i < S * S; i++) r += gx[i] ** 2 + gy[i] ** 2;
  const k = 0.19 / Math.sqrt(r / (S * S));
  const d = new Uint8Array(S * S * 4);
  for (let i = 0; i < S * S; i++) {
    d[i * 4] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gx[i] * k)));
    d[i * 4 + 1] = Math.round(255 * Math.min(1, Math.max(0, 0.5 + gy[i] * k)));
    d[i * 4 + 2] = 128;
    d[i * 4 + 3] = 255;
  }
  return d;
}

/** Zemin ve yaprak dokusunun kenarı (groundTex.ts). */
const GRASS = 256;

/** Zemin ve yaprak dokusu (groundTex.ts). near: büyük lekeler çıkarılır, yalnız taneler ve saplar kalır. */
function grass(near: boolean): Uint8Array {
  const S = GRASS;
  const rng = mulberry32(90210);
  // Dönemli değer gürültüsü: k hücrelik kafes kenarda sarar
  const lattice = (k: number): Float32Array => Float32Array.from({ length: k * k }, () => rng());
  const sample = (l: Float32Array, k: number, x: number, y: number): number => {
    const fx = (x / S) * k;
    const fy = (y / S) * k;
    const ix = Math.floor(fx);
    const iy = Math.floor(fy);
    let tx = fx - ix;
    let ty = fy - iy;
    tx = tx * tx * (3 - 2 * tx);
    ty = ty * ty * (3 - 2 * ty);
    const a = l[(iy % k) * k + (ix % k)];
    const b = l[(iy % k) * k + ((ix + 1) % k)];
    const c = l[((iy + 1) % k) * k + (ix % k)];
    const d = l[((iy + 1) % k) * k + ((ix + 1) % k)];
    return a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty;
  };
  const l6 = lattice(6);
  const l19 = lattice(19);
  const l64 = lattice(64);
  const lt = lattice(9);
  const lum = new Float32Array(S * S);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      lum[y * S + x] = 0.5 + 0.2 * (sample(l6, 6, x, y) - 0.5) + 0.22 * (sample(l19, 19, x, y) - 0.5) + 0.2 * (sample(l64, 64, x, y) - 0.5);
    }
  }
  // Ot sapları: çoğu dike yakın kısa çizgiler; açık olanlar ışık alan, koyular gölgede kalan saplar
  for (let i = 0; i < 11000; i++) {
    let x = rng() * S;
    let y = rng() * S;
    const a = -Math.PI / 2 + (rng() - 0.5) * 1.5;
    const len = 3 + rng() * 6;
    const d = (rng() < 0.6 ? 1 : -1) * (0.07 + rng() * 0.13);
    const dx = Math.cos(a);
    const dy = Math.sin(a);
    for (let t = 0; t < len; t++) {
      const ix = ((Math.floor(x) % S) + S) % S;
      const iy = ((Math.floor(y) % S) + S) % S;
      lum[iy * S + ix] += d * (1 - t / len);
      x += dx;
      y += dy;
    }
  }
  if (near) highPass(lum, 9);
  let mean = 0;
  for (const v of lum) mean += v;
  mean /= lum.length;
  const data = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const v = Math.min(1, Math.max(0, lum[y * S + x] - mean + 0.5));
      const tint = near ? 0 : sample(lt, 9, x, y) - 0.5;
      const k = (y * S + x) * 4;
      data[k] = Math.round(255 * Math.min(1, Math.max(0, v * (1 + 0.1 * tint))));
      data[k + 1] = Math.round(255 * v);
      data[k + 2] = Math.round(255 * Math.min(1, Math.max(0, v * (1 - 0.16 * tint))));
      data[k + 3] = 255;
    }
  }
  return data;
}

/** Büyük lekeleri çıkar (sarmalı kutu ortalaması, iki geçiş): geriye yalnız taneler ve saplar kalır. */
function highPass(a: Float32Array, r: number): void {
  const S = GRASS;
  let src = a;
  for (let pass = 0; pass < 2; pass++) {
    for (const [sx, sy] of [[1, S], [S, 1]]) {
      const out = new Float32Array(S * S);
      for (let j = 0; j < S; j++) {
        let sum = 0;
        for (let k = -r; k <= r; k++) sum += src[j * sy + ((k + S) % S) * sx];
        for (let i = 0; i < S; i++) {
          out[j * sy + i * sx] = sum / (2 * r + 1);
          sum += src[j * sy + ((i + r + 1) % S) * sx] - src[j * sy + ((i - r + S) % S) * sx];
        }
      }
      src = out;
    }
  }
  for (let i = 0; i < a.length; i++) a[i] = 0.5 + (a[i] - src[i]) * 1.35;
}

/** Döşenebilir yumuşak gürültü (128², üç oktav): ince bulutun yarıkları. */
function gap(): Uint8Array {
  const N = 128;
  let s = 20261227;
  const rnd = () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
  const sum = new Float32Array(N * N);
  let lo = Infinity;
  let hi = -Infinity;
  for (const [P, a] of [[8, 1], [16, 0.7], [32, 0.35]] as const) {
    const g = Float32Array.from({ length: P * P }, rnd);
    const c = N / P;
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const x = i / c;
        const y = j / c;
        const i0 = Math.floor(x);
        const j0 = Math.floor(y);
        const fx = x - i0;
        const fy = y - j0;
        const u = fx * fx * (3 - 2 * fx);
        const v = fy * fy * (3 - 2 * fy);
        const at = (p: number, q: number) => g[(q % P) * P + (p % P)];
        sum[j * N + i] += a * ((at(i0, j0) * (1 - u) + at(i0 + 1, j0) * u) * (1 - v) + (at(i0, j0 + 1) * (1 - u) + at(i0 + 1, j0 + 1) * u) * v);
      }
    }
  }
  for (const v of sum) {
    lo = Math.min(lo, v);
    hi = Math.max(hi, v);
  }
  return Uint8Array.from(sum, (v) => Math.round((255 * (v - lo)) / (hi - lo)));
}

export const PIXELS = {
  puff,
  scorch,
  snow,
  snowRelief,
  relief,
  wave,
  gap,
  grass: () => grass(false),
  nearGrass: () => grass(true),
} satisfies Record<string, () => Uint8Array | Uint8ClampedArray>;

export type PixelName = keyof typeof PIXELS;
