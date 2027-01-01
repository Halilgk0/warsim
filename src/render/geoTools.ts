// Model kurulumunun sık kullanılan geometri işleri: three.js'inkilerle aynı sonuç, nesne ve metin anahtar kurmadan (2027-01-01; yeni bir
// uçak türü ilk göründüğünde oyun takılıyordu: süre kurulumda geçiyordu).

import * as THREE from 'three';

type Geo = THREE.BufferGeometry;

/**
 * Köşe normalleri: aynı yerdeki (1 cm'lik hücre) yüzlerden arası crease'ten dar olanların ortalaması. three.js toCreasedNormals'ın aynısı;
 * hücreler metin yerine tam sayıyla aranır.
 */
export function creasedNormals(g: Geo, crease = Math.PI / 3): Geo {
  const o = g.index ? g.toNonIndexed() : g;
  const p = o.getAttribute('position').array;
  const n = o.getAttribute('position').count;
  const limit = Math.cos(crease);
  const R = (1 + 1e-10) * 1e2;
  const F = new Float64Array(n);
  for (let i = 0; i + 8 < n * 3; i += 9) {
    const [bx, by, bz] = [p[i + 3], p[i + 4], p[i + 5]];
    const ux = p[i + 6] - bx, uy = p[i + 7] - by, uz = p[i + 8] - bz;
    const vx = p[i] - bx, vy = p[i + 1] - by, vz = p[i + 2] - bz;
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
    const k = 1 / (Math.sqrt(x * x + y * y + z * z) || 1);
    const f = i / 3;
    F[f] = x * k;
    F[f + 1] = y * k;
    F[f + 2] = z * k;
  }
  // Hücre → köşelerin bağlı listesi (giriş sırasıyla)
  let cap = 16;
  while (cap < n * 2) cap *= 2;
  const mask = cap - 1;
  const slot = new Int32Array(cap).fill(-1);
  const C = new Int32Array(n * 3);
  const cell = new Int32Array(n);
  const next = new Int32Array(n).fill(-1);
  const tail = new Int32Array(n);
  for (let v = 0; v < n; v++) {
    const q = v * 3;
    const x = (C[q] = ~~(p[q] * R));
    const y = (C[q + 1] = ~~(p[q + 1] * R));
    const z = (C[q + 2] = ~~(p[q + 2] * R));
    let h = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & mask;
    let c = slot[h];
    while (c >= 0 && (C[c * 3] !== x || C[c * 3 + 1] !== y || C[c * 3 + 2] !== z)) {
      h = (h + 1) & mask;
      c = slot[h];
    }
    if (c < 0) {
      slot[h] = c = v;
    } else next[tail[c]] = v;
    tail[c] = v;
    cell[v] = c;
  }
  const out = new Float32Array(n * 3);
  for (let v = 0; v < n; v++) {
    const f = v - (v % 3);
    const [fx, fy, fz] = [F[f], F[f + 1], F[f + 2]];
    let x = 0, y = 0, z = 0;
    for (let u = cell[v]; u >= 0; u = next[u]) {
      const e = u - (u % 3);
      if (fx * F[e] + fy * F[e + 1] + fz * F[e + 2] > limit) {
        x += F[e];
        y += F[e + 1];
        z += F[e + 2];
      }
    }
    const k = 1 / (Math.sqrt(x * x + y * y + z * z) || 1);
    out[v * 3] = x * k;
    out[v * 3 + 1] = y * k;
    out[v * 3 + 2] = z * k;
  }
  o.setAttribute('normal', new THREE.BufferAttribute(out, 3));
  return o;
}

/** İndekssiz kopya, yalnız istenen öznitelikler (atılacak uv boşuna açılmasın); indekssizse kendisi. */
export function flatGeo(g: Geo, names: string[]): Geo {
  if (!g.index) return g;
  const ix = g.index.array;
  const o = new THREE.BufferGeometry();
  for (const name of names) {
    const a = g.getAttribute(name) as THREE.BufferAttribute | undefined;
    if (!a) continue;
    const s = a.itemSize;
    const src = a.array;
    const to = new Float32Array(ix.length * s);
    let q = 0;
    for (let i = 0; i < ix.length; i++) {
      let f = ix[i] * s;
      for (let c = 0; c < s; c++) to[q++] = src[f++];
    }
    o.setAttribute(name, new THREE.BufferAttribute(to, s));
  }
  return o;
}

/** Sınır küresi: three.js computeBoundingSphere'in aynısı (kutunun ortası, en uzak köşe), köşe başına nesne işlevi çağırmadan. */
export function setBall(g: Geo): void {
  const a = g.getAttribute('position') as THREE.BufferAttribute;
  const p = a.array;
  const n = a.count * 3;
  let x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < n; i += 3) {
    const x = p[i], y = p[i + 1], z = p[i + 2];
    if (x < x0) x0 = x;
    if (x > x1) x1 = x;
    if (y < y0) y0 = y;
    if (y > y1) y1 = y;
    if (z < z0) z0 = z;
    if (z > z1) z1 = z;
  }
  const cx = (x0 + x1) * 0.5, cy = (y0 + y1) * 0.5, cz = (z0 + z1) * 0.5;
  let r = 0;
  for (let i = 0; i < n; i += 3) {
    const dx = cx - p[i], dy = cy - p[i + 1], dz = cz - p[i + 2];
    const d = dx * dx + dy * dy + dz * dz;
    if (d > r) r = d;
  }
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(cx, cy, cz), Math.sqrt(r));
}
