// Yılbaşı görünümlerinin 3B süsleri (skins.ts): ışık zincirleri (yanıp sönen ampuller, gece parlar), sim, kanat altında toplar,
// dikey kuyrukta yıldız, burunda çelenk, buz sarkıtları, üst yüzeylerde kar ya da kırağı, gövdeye sarılı hediye kurdelesi. Yerleşim uçağın kendi geometrisinden ölçülür
// (models.ts `modelShape`): kanat ve yatay kuyruğun hücum ve firar kenarları plan görünüşü ızgarasından (motor naseli ve gövde
// kenarı örttüğü yerde zincir kesilir), dikey kuyruk ve gövde sırtı ışın yoklamasıyla; kurdele, sim, toplar ve çelenk gövdenin z
// kesitlerine oturur (`Slices`; süs gövdeye, kanada, nasele girmesin). Tür başına bir kez
// ölçülür; geometri tür, görünüm ve ayrıntı başına bir kez kurulur, uçaklar paylaşır. Ampuller örnekli tek ağ (cam ve duy aynı
// geometride), zincir, sim, toplar, yıldız ve çelenk birer birleşik ağ; gece parıltısı lamps.ts lambaları (akşam yanar).

import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { ensurePaint, isSkinMaterial, modelShape, paintMaterial, paintTrim, requestPaint, type AircraftModel, type ModelShape } from './models';
import { linkAtmosphere } from './atmosphere';
import { FOG_FADE, LampSet } from './lamps';
import { archU } from './arch';
import { antlerGeo, bellGeo, bowGeo, clean, merge, mirrorX, paint, sleighGeo, SLEIGH, SLEIGH_PROBES } from './festiveGeo';
import { SPEC_LIST, type AircraftSpec } from '../sim/aircraft/specs';
import type { SkinDef } from '../skins';

type Geo = THREE.BufferGeometry;
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** Süslerin ortak zamanı (ampullerin yanıp sönmesi): oyun ve önizleme her karede günceller. */
/** festLit: süslerin kendi ışığı (1 yanık; satın alma sahnesinde en son yanar, render/reveal.ts). */
export const festU = { festTime: { value: 0 }, festLit: { value: 1 } };

export function festiveTick(seconds: number): void {
  festU.festTime.value = seconds;
}

// ------------------------------------------------------------------ plan görünüşü ızgarası

/** Plan görünüşünde (xz) ızgara: her hücrede yüzeyin en üst ve en alt y'si (yalnız x ≥ 0 yarısı; uçak simetrik). */
class PlanGrid {
  readonly nx: number;
  readonly nz: number;
  readonly top: Float32Array;
  readonly bot: Float32Array;

  constructor(readonly x0: number, readonly z0: number, readonly cell: number, x1: number, z1: number) {
    this.nx = Math.ceil((x1 - x0) / cell) + 1;
    this.nz = Math.ceil((z1 - z0) / cell) + 1;
    this.top = new Float32Array(this.nx * this.nz).fill(-Infinity);
    this.bot = new Float32Array(this.nx * this.nz).fill(Infinity);
  }

  xOf(ix: number): number { return this.x0 + ix * this.cell; }
  zOf(iz: number): number { return this.z0 + iz * this.cell; }
  ix(x: number): number { return Math.round((x - this.x0) / this.cell); }
  iz(z: number): number { return Math.round((z - this.z0) / this.cell); }

  occ(ix: number, iz: number): boolean {
    return ix >= 0 && iz >= 0 && ix < this.nx && iz < this.nz && this.top[iz * this.nx + ix] > -Infinity;
  }

  /** Hücrenin üst ve alt yüzeyinin ortası (boşsa null). */
  mid(ix: number, iz: number): number | null {
    if (!this.occ(ix, iz)) return null;
    const i = iz * this.nx + ix;
    return (this.top[i] + this.bot[i]) / 2;
  }

  bottom(ix: number, iz: number): number | null {
    return this.occ(ix, iz) ? this.bot[iz * this.nx + ix] : null;
  }

  /** Yüzeyin bir noktasını en yakın hücreye işle. */
  private put(x: number, y: number, z: number): void {
    const i = Math.round((x - this.x0) / this.cell);
    const k = Math.round((z - this.z0) / this.cell);
    if (i < 0 || k < 0 || i >= this.nx || k >= this.nz) return;
    const j = k * this.nx + i;
    if (y > this.top[j]) this.top[j] = y;
    if (y < this.bot[j]) this.bot[j] = y;
  }

  /** (x, z)'ye en yakın hücrenin üst ve alt yüzeyi (boşsa null). */
  topAt(x: number, z: number): number | null {
    const i = this.ix(x);
    const k = this.iz(z);
    return this.occ(i, k) ? this.top[k * this.nx + i] : null;
  }

  botAt(x: number, z: number): number | null {
    const i = this.ix(x);
    const k = this.iz(z);
    return this.occ(i, k) ? this.bot[k * this.nx + i] : null;
  }

  /**
   * Üçgenleri hücre merkezlerine göre işler; kenarları da örneklenir: plan görünüşünde alansız dikey yüzeylerin (dikey kuyruk,
   * gövde yanı) üst kenarı da ızgaraya girer (dikey kuyruğun profili buradan okunur, ışın yoklaması gerekmez).
   */
  add(geo: Geo): void {
    const pos = geo.getAttribute('position');
    const idx = geo.index;
    const n = idx ? idx.count : pos.count;
    const c = this.cell;
    const edge = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number) => {
      const m = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(z1 - z0)) / c));
      for (let s = 0; s <= m; s++) {
        const f = s / m;
        this.put(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z0 + (z1 - z0) * f);
      }
    };
    for (let t = 0; t < n; t += 3) {
      const a = idx ? idx.getX(t) : t;
      const b = idx ? idx.getX(t + 1) : t + 1;
      const d = idx ? idx.getX(t + 2) : t + 2;
      const ax = pos.getX(a), ay = pos.getY(a), az = pos.getZ(a);
      const bx = pos.getX(b), by = pos.getY(b), bz = pos.getZ(b);
      const cx = pos.getX(d), cy = pos.getY(d), cz = pos.getZ(d);
      if (ax < -0.05 && bx < -0.05 && cx < -0.05) continue;
      edge(ax, ay, az, bx, by, bz);
      edge(bx, by, bz, cx, cy, cz);
      edge(cx, cy, cz, ax, ay, az);
      const area = (bx - ax) * (cz - az) - (cx - ax) * (bz - az);
      if (Math.abs(area) < 1e-9) continue;
      const i0 = Math.max(0, Math.ceil((Math.min(ax, bx, cx) - this.x0) / c));
      const i1 = Math.min(this.nx - 1, Math.floor((Math.max(ax, bx, cx) - this.x0) / c));
      const k0 = Math.max(0, Math.ceil((Math.min(az, bz, cz) - this.z0) / c));
      const k1 = Math.min(this.nz - 1, Math.floor((Math.max(az, bz, cz) - this.z0) / c));
      for (let k = k0; k <= k1; k++) {
        const pz = this.z0 + k * c;
        for (let i = i0; i <= i1; i++) {
          const px = this.x0 + i * c;
          const w0 = ((bx - px) * (cz - pz) - (cx - px) * (bz - pz)) / area;
          const w1 = ((cx - px) * (az - pz) - (ax - px) * (cz - pz)) / area;
          const w2 = 1 - w0 - w1;
          if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
          const y = w0 * ay + w1 * by + w2 * cy;
          const j = k * this.nx + i;
          if (y > this.top[j]) this.top[j] = y;
          if (y < this.bot[j]) this.bot[j] = y;
        }
      }
    }
  }
}

/** Bir sütunda (sabit x) dolu hücre dizisi: f öndeki (büyük z), b arkadaki hücre. */
interface Run { f: number; b: number }

function runsAt(g: PlanGrid, ix: number, izMin: number, izMax: number): Run[] {
  const out: Run[] = [];
  let cur: Run | null = null;
  for (let iz = izMax; iz >= izMin; iz--) {
    const o = g.occ(ix, iz);
    // Tek hücrelik boşluk dizinin içinde sayılır (ince üçgenler hücre merkezini kaçırabilir)
    if (o || (cur && g.occ(ix, iz - 1))) {
      if (!cur) cur = { f: iz, b: iz };
      if (o) cur.b = iz;
    } else if (cur) {
      out.push(cur);
      cur = null;
    }
  }
  if (cur) out.push(cur);
  return out;
}

interface Station { ix: number; run: Run | null }

/**
 * Kanat ya da yatay kuyruk boyunca istasyonlar (dış uçtan köke). Başlangıç istasyonunda en uzun dizi seçilir (bölgenin önündeki
 * sınıra değen dizi gövde ya da kiriş sayılır), sonra her istasyonda öncekiyle en çok örtüşen dizi izlenir. Dizi birden uzar ya
 * da önü öne fırlarsa motor naseli ya da gövde kenarı örtüyordur: istasyon null (zincir orada kesilir), izleme son geçerli
 * diziyle sürer.
 */
function trackSurface(g: PlanGrid, xOut: number, xIn: number, izMin: number, izMax: number): Station[] {
  const ixOut = Math.min(g.nx - 1, g.ix(xOut));
  const ixIn = Math.max(0, g.ix(xIn));
  const seedIx = Math.round(ixOut - (ixOut - ixIn) * 0.08);
  const pick = (ix: number): Run | null => {
    let best: Run | null = null;
    for (const r of runsAt(g, ix, izMin, izMax)) {
      if (r.f >= izMax - 1 && izMax < g.nz - 1) continue;
      if (!best || r.f - r.b > best.f - best.b) best = r;
    }
    return best;
  };
  const walk = (from: number, to: number, step: number, seed: Run): Station[] => {
    const out: Station[] = [];
    let prev = seed;
    let prevLen = seed.f - seed.b;
    for (let ix = from; step < 0 ? ix >= to : ix <= to; ix += step) {
      let best: Run | null = null;
      let bestOv = 0;
      for (const r of runsAt(g, ix, izMin, izMax)) {
        const ov = Math.min(r.f, prev.f) - Math.max(r.b, prev.b);
        if (ov > bestOv) {
          bestOv = ov;
          best = r;
        }
      }
      if (!best) break;
      const len = best.f - best.b;
      const covered = len > prevLen * 1.45 + 3 || best.f - prev.f > Math.max(3, prevLen * 0.22);
      // Uca doğru veter hızla daralır: dışa yürürken yalnız boyu bir anda büyüyen (uç tankı) istasyon örtülü
      if (step > 0 ? len > prevLen * 1.3 + 2 : covered) {
        out.push({ ix, run: null });
        if (step > 0) break;
        continue;
      }
      prev = best;
      prevLen = len;
      out.push({ ix, run: best });
    }
    return out;
  };
  let seed: Run | null = null;
  let s0 = seedIx;
  for (; s0 >= ixIn && !seed; s0--) seed = pick(s0);
  if (!seed) return [];
  s0++;
  const inner = walk(s0 - 1, ixIn, -1, seed);
  const outer = walk(s0 + 1, ixOut, 1, seed);
  return [...outer.reverse(), { ix: s0, run: seed }, ...inner];
}

/** İstasyonlardan kenar çizgileri (kökten uca sıralı; örtülü istasyonda kesilir). Kenar y'si hücrenin üst ve alt yüzeyinin ortası. */
function edgeLines(g: PlanGrid, st: Station[], edge: 'le' | 'te', minPts = 3): THREE.Vector3[][] {
  const out: THREE.Vector3[][] = [];
  let cur: THREE.Vector3[] = [];
  const list = [...st].sort((a, b) => a.ix - b.ix);
  const flush = () => {
    if (cur.length >= minPts) out.push(smooth(cur));
    cur = [];
  };
  for (const s of list) {
    if (!s.run) {
      flush();
      continue;
    }
    const iz = edge === 'le' ? s.run.f : s.run.b;
    const inside = edge === 'le' ? Math.max(s.run.b, iz - 1) : Math.min(s.run.f, iz + 1);
    const y = g.mid(s.ix, inside) ?? g.mid(s.ix, iz);
    if (y === null) {
      flush();
      continue;
    }
    cur.push(V(g.xOf(s.ix), y, g.zOf(iz) + (edge === 'le' ? g.cell * 0.5 : -g.cell * 0.5)));
  }
  flush();
  return out;
}

/** Izgara basamaklarını yumuşat (uçlar yerinde kalır). */
function smooth(p: THREE.Vector3[]): THREE.Vector3[] {
  if (p.length < 4) return p;
  const q = p.map((v) => v.clone());
  for (let pass = 0; pass < 2; pass++) {
    for (let i = 1; i < q.length - 1; i++) {
      q[i].y = (p[i - 1].y + p[i].y * 2 + p[i + 1].y) / 4;
      q[i].z = (p[i - 1].z + p[i].z * 2 + p[i + 1].z) / 4;
    }
    for (let i = 0; i < q.length; i++) p[i].copy(q[i]);
  }
  return p;
}

/** Çizgi boyunca eşit aralıklı noktalar (uçlardan yarım aralık içeride). */
function resample(line: THREE.Vector3[], step: number): THREE.Vector3[] {
  const seg: number[] = [];
  let total = 0;
  for (let i = 1; i < line.length; i++) {
    const d = line[i].distanceTo(line[i - 1]);
    seg.push(d);
    total += d;
  }
  const n = Math.floor(total / step);
  if (n < 1) return total > step * 0.5 ? [line[0].clone().lerp(line[line.length - 1], 0.5)] : [];
  const out: THREE.Vector3[] = [];
  const start = (total - (n - 1) * step) / 2;
  let i = 0;
  let acc = 0;
  for (let k = 0; k < n; k++) {
    const want = start + k * step;
    while (i < seg.length - 1 && acc + seg[i] < want) acc += seg[i++];
    const t = seg[i] > 0 ? (want - acc) / seg[i] : 0;
    out.push(line[i].clone().lerp(line[i + 1], Math.min(1, Math.max(0, t))));
  }
  return out;
}

// ------------------------------------------------------------------ ölçüm

interface Fin { x: number; le: THREE.Vector3[]; top: THREE.Vector3; height: number }

/** Simin sarıldığı gövde kesiti: z, merkez (x, y), yarı en, yarı yükseklik. */
interface Section { z: number; xc: number; yc: number; a: number; b: number }

interface Survey {
  span: number;
  len: number;
  /** Kanat hücum ve firar kenarları (yalnız sol, +x; yapılırken aynalanır). */
  wingLE: THREE.Vector3[][];
  wingTE: THREE.Vector3[][];
  tailLE: THREE.Vector3[][];
  tailTE: THREE.Vector3[][];
  /** Dikey kuyruklar (x > 0,3 ise çift kuyruk: aynalanır). */
  fins: Fin[];
  /** Gövde sırtı (x = 0), cam ve taretler hariç. */
  spine: THREE.Vector3[][];
  /** Kanat altında asma noktaları (sol). */
  hang: { p: THREE.Vector3; chord: number }[];
  /** Simin sarıldığı gövde ya da kiriş parçaları (kiriş sol yanda; xc > 0 ise aynalanır). */
  rear: Section[][];
  /** Kurdelenin sarıldığı kesitler: `rear`; orada yer yoksa kabin camının arkasıyla kanadın önü arası. */
  wrap: Section[][];
  /** Çelenk (sol yan, +x; aynalanır). */
  nose: { p: THREE.Vector3; r: number } | null;
  /** Burnun önündeki sınır: tek motorluda pervanenin gerisi (çelenk bunun önüne geçmez). */
  front: number;
  bb: THREE.Box3;
  /** Eksen boyunca ilk cam (kabinin ön camı; yoksa null): ren geyiğinin boynuzları bunun önüne. */
  glassFront: number | null;
  /** Kanadın gövdeye girdiği yerde hücum ve firar kenarı (z). */
  rootLE: number;
  rootTE: number;
  /** Tek dikey kuyruğun kökü (yoksa null) ve kuyruk yüzeylerinin en önü (z): kızak bunların önünde kalır. */
  finRoot: number | null;
  tailFront: number;
  /** z'de eksen boyunca (|x| ≤ w) cam var mı. */
  glassAt: (z: number, w: number) => boolean;
}

const surveys = new Map<string, Survey>();

function specOf(kind: string): AircraftSpec | undefined {
  return SPEC_LIST.find((s) => s.model === kind);
}

/** Kenarı sivri sıçramalardan (anten direği, küçük çıkıntı) arındır: komşularının ortancasından çok yükselen nokta atılır. */
function despike(line: THREE.Vector3[], tol: number): THREE.Vector3[] {
  return line.filter((p, i) => {
    const near = line.slice(Math.max(0, i - 3), i + 4).map((q) => q.y).sort((a, b) => a - b);
    return p.y - near[Math.floor(near.length / 2)] < tol;
  });
}

/**
 * Süslerin yerleşimi için uçağın ölçümü (tür ve ayrıntı başına bir kez). Plan görünüşü ızgarası (gövde ve hareketli yüzeyler,
 * kenarlar dahil) ve camın ızgarası; gövde yanı yalnız birkaç ışınla. Eskiden her şey ışın yoklamasıydı: büyük uçakta
 * 330 ms sürüyordu (telefonda bir saniyeyi aşan takılma).
 */
function survey(kind: string, detail: number): Survey {
  const key = `${kind}|${detail}`;
  const hit = surveys.get(key);
  if (hit) return hit;
  const sh = modelShape(kind, detail);
  const spec = specOf(kind);
  const bb = sh.bb;
  const half = Math.max(bb.max.x, 1);
  const len = bb.max.z - bb.min.z;
  const cell = Math.max(0.04, Math.min(0.14, (half * 2) / 260));
  const g = new PlanGrid(-cell, bb.min.z - cell, cell, half + cell, bb.max.z + cell);
  for (const geo of sh.airframe) g.add(geo);
  const gl = new PlanGrid(-cell, bb.min.z - cell, cell, half + cell, bb.max.z + cell);
  for (const geo of sh.glassGeos) gl.add(geo);
  /** z'de eksen boyunca (|x| ≤ w) cam var mı. */
  const glassAt = (z: number, w = 0.12) => {
    for (let x = 0; x <= w + 1e-6; x += cell) if (gl.topAt(x, z) !== null) return true;
    return false;
  };

  // Kanat: uçtan köke (gövde kenarında ya da 0,3 m'de durur)
  const wingSt = trackSurface(g, half * 0.985, Math.min(0.5, half * 0.08), 0, g.nz - 1);
  const wingLE = edgeLines(g, wingSt, 'le');
  const wingTE = edgeLines(g, wingSt, 'te');

  // Yatay kuyruk: arka bölgede, kanat açıklığının %55'inden içeride
  const izTail = g.iz(bb.min.z + len * 0.3);
  let tailHalf = 0;
  for (let ix = g.ix(half * 0.55); ix > 0 && !tailHalf; ix--) {
    for (let iz = 0; iz <= izTail; iz++) if (g.occ(ix, iz)) {
      tailHalf = g.xOf(ix);
      break;
    }
  }
  const tailSt = tailHalf > 0.6 ? trackSurface(g, tailHalf, 0.25, 0, izTail) : [];
  const tailLE = edgeLines(g, tailSt, 'le');
  const tailTE = edgeLines(g, tailSt, 'te');

  // Dikey kuyruk: arka bölgede ortadaki sütunun ve iki yandaki sütunların (çift kuyruk) üst kenar profili; kökünden en yüksek
  // olan seçilir (ortadaki eşitlikte önde: He 162'de motor sırtı, B-25'te kuyruk taretinin camı kuyruk sayılmasın)
  const izF0 = g.iz(bb.min.z);
  const zF1 = bb.min.z + len * 0.38;
  const izEnd = Math.min(g.nz - 1, g.iz(bb.min.z + len * 0.5));
  const finAt = (ix: number): Fin | null => {
    const finX = Math.max(0, g.xOf(ix));
    const prof: { z: number; y: number }[] = [];
    // Üç sütunluk şerit: ince dikey kuyruğun kenarları yuvarlamada komşu sütuna düşebilir
    for (let iz = izF0; iz <= izEnd; iz++) {
      let y = -Infinity;
      for (let k = Math.max(0, ix - 1); k <= Math.min(g.nx - 1, ix + 1); k++) if (g.occ(k, iz)) y = Math.max(y, g.top[iz * g.nx + k]);
      if (y > -Infinity) prof.push({ z: g.zOf(iz), y });
    }
    let pk = -1;
    for (let i = 0; i < prof.length; i++) if (prof[i].z <= zF1 && (pk < 0 || prof[i].y > prof[pk].y)) pk = i;
    if (pk < 0) return null;
    // Profil: tepeden öne doğru yükseklik düşerken hücum kenarı; eğim yatıklaşınca (gövde sırtı ya da kiriş) kök
    let lo = pk;
    let hi = pk;
    while (lo > 0 && prof[lo - 1].y > prof[pk].y - 0.03) lo--;
    while (hi < prof.length - 1 && prof[hi + 1].y > prof[pk].y - 0.03) hi++;
    const top = V(finX, prof[pk].y, (prof[lo].z + prof[hi].z) / 2);
    const le: THREE.Vector3[] = [V(finX, prof[hi].y, prof[hi].z)];
    let flat = 0;
    for (let i = hi + 1; i < prof.length; i++) {
      // Boşlukta durur (kuyruktan öndeki nasele ya da gövde yanına atlamasın)
      if (prof[i].z - prof[i - 1].z > cell * 2.5) break;
      const slope = (prof[i - 1].y - prof[i].y) / Math.max(1e-3, prof[i].z - prof[i - 1].z);
      // Yuvarlak ya da basamaklı tepe (B-17, Fw 190) düzlük sayılmaz: tepeden 20 cm inmeden kök aranmaz
      if (slope < 0.22) {
        if (top.y - prof[i - 1].y > 0.2 && ++flat >= 2) break;
      } else flat = 0;
      le.push(V(finX, prof[i].y, prof[i].z));
    }
    const height = top.y - le[le.length - 1].y;
    return height > 0.25 && le.length >= 2 ? { x: finX, le: smooth(le.reverse()), top, height } : null;
  };
  let fin = finAt(g.ix(0));
  for (let ix = g.ix(0.4); ix <= g.ix(Math.max(0.5, tailHalf + 0.4)) && ix < g.nx; ix++) {
    const f = finAt(ix);
    if (f && (!fin || f.height > fin.height + 0.15)) fin = f;
  }
  const fins: Fin[] = fin ? [fin] : [];
  const twin = fins.length > 0 && fins[0].x > 0.3;

  // Gövde sırtı: pervanenin ve burnun gerisinden dikey kuyruğun köküne; cam, taret ve dikey kuyruk dışında
  const single = spec?.engine.kind !== 'jet' && sh.props.some((p) => Math.abs(p.x) < 0.3);
  const nose = single ? sh.props.filter((p) => Math.abs(p.x) < 0.3).reduce((m, p) => Math.min(m, p.z - p.r * 0.12 - 0.15), bb.max.z - 0.25) : bb.max.z - 0.35;
  const finRoot = fins.length && !twin ? fins[0].le[0].z + 0.05 : bb.min.z + len * 0.12;
  const turrets = (spec?.turrets ?? []).map((t) => t.offset);
  // Sırt tareti 0,9 m, yan silah penceresi 0,45 m kapatır
  const nearTurret = (z: number) => turrets.some((t) => t[1] > 0 && Math.abs(t[2] - z) < (Math.abs(t[0]) > 0.3 ? 0.45 : 0.9));
  const spine: THREE.Vector3[][] = [];
  {
    let cur: THREE.Vector3[] = [];
    const flush = () => {
      if (cur.length > 4) spine.push(despike(cur, 0.12));
      cur = [];
    };
    for (let iz = g.iz(nose); iz >= g.iz(finRoot); iz--) {
      const z = g.zOf(iz);
      const y = g.topAt(0, z);
      if (y === null || glassAt(z) || glassAt(z + 0.12) || glassAt(z - 0.12) || nearTurret(z)) {
        flush();
        continue;
      }
      cur.push(V(0, y, z));
    }
    flush();
    for (const s of spine) s.reverse();
  }

  // Kanat altı asma noktaları: açıklık oranlarına en yakın geçerli istasyon, veterin ortası
  const big = half * 2 > 16;
  const fr = big ? [0.24, 0.4, 0.56, 0.72, 0.88] : [0.3, 0.55, 0.8];
  const valid = wingSt.filter((s): s is Station & { run: Run } => !!s.run);
  const hang: Survey['hang'] = [];
  for (const f of fr) {
    const want = g.ix(half * f);
    const s = valid.reduce<(Station & { run: Run }) | null>((m, x) => (!m || Math.abs(x.ix - want) < Math.abs(m.ix - want) ? x : m), null);
    if (!s || Math.abs(s.ix - want) > g.nx * 0.06) continue;
    const izm = Math.round((s.run.f + s.run.b) / 2);
    const y = g.bottom(s.ix, izm);
    if (y === null) continue;
    if (hang.some((h) => Math.abs(h.p.x - g.xOf(s.ix)) < half * 0.1)) continue;
    hang.push({ p: V(g.xOf(s.ix), y, g.zOf(izm)), chord: (s.run.f - s.run.b) * cell });
  }

  // Sim: gövdede kanadın firar kenarının gerisinden kuyruğun önüne, cam ve taret olmayan en uzun aralık. Gövdesi kısa çift kirişli
  // uçakta (P-38) kirişlere sarılır.
  const rear: Section[][] = [];
  // Kanadın gövdeye girdiği yerdeki firar kenarı: gövde yanının hemen dışındaki kanat istasyonu (en içteki geçerli istasyon
  // kök kaplamasıyla gövdeye kaynaşmış olabiliyor: Il-2 ve Beaufighter'da firar kenarı kuyruğa kayıyordu)
  const inner = (from: number) => valid.filter((x) => x.ix >= from).reduce<(Station & { run: Run }) | null>((m, x) => (!m || x.ix < m.ix ? x : m), null);
  let rootSt = inner(0);
  if (rootSt) {
    const zm = g.zOf(Math.round((rootSt.run.f + rootSt.run.b) / 2));
    const t = g.topAt(0, zm);
    const b = g.botAt(0, zm);
    const side = t !== null && b !== null ? sh.side((t + b) / 2, zm) : null;
    if (side !== null) rootSt = inner(g.ix(side + cell * 2)) ?? rootSt;
  }
  const rootTE = rootSt ? g.zOf(rootSt.run.b) : bb.min.z + len * 0.55;
  const tailFront = Math.max(tailLE.length ? Math.max(...tailLE.map((l) => l[0].z)) : bb.min.z, fins.length && !twin ? fins[0].le[0].z : bb.min.z);
  const sectionsAt = (xc: number, z: number, axis: boolean): Section | null => {
    const t = g.topAt(xc, z);
    const b = g.botAt(xc, z);
    if (t === null || b === null || t - b < 0.15) return null;
    const yc = (t + b) / 2;
    let a: number | null;
    if (axis) a = sh.side(yc, z);
    else {
      // Kiriş: kesitin yanları ızgaradan (iki yana dolu hücre sayısı)
      let l = g.ix(xc);
      let r = l;
      const k = g.iz(z);
      while (l > 0 && g.occ(l - 1, k)) l--;
      while (r < g.nx - 1 && g.occ(r + 1, k)) r++;
      a = ((r - l + 1) * cell) / 2;
      xc = (g.xOf(l) + g.xOf(r)) / 2;
    }
    if (a === null || a < 0.08 || a > (t - b) * 2.5) return null;
    return { z, xc, yc, a, b: (t - b) / 2 };
  };
  const longest = (z0: number, z1: number, blocked: (z: number) => boolean): [number, number] | null => {
    let best: [number, number] | null = null;
    let start: number | null = null;
    const step = Math.max(cell, len / 120);
    for (let z = z0; z >= z1 - 1e-6; z -= step) {
      if (!blocked(z)) {
        if (start === null) start = z;
        if (!best || start - z > best[0] - best[1]) best = [start, z];
      } else start = null;
    }
    return best && best[0] - best[1] > Math.max(0.5, len * 0.045) ? best : null;
  };
  const sweep = (xc: number, axis: boolean, za: number, zb: number) => {
    const out: Section[] = [];
    for (let k = 0; k <= 8; k++) {
      const s = sectionsAt(xc, za - ((za - zb) * k) / 8, axis);
      if (s) out.push(s);
    }
    if (out.length >= 3) rear.push(out);
  };
  const taken = (z: number) => glassAt(z, 0.3) || nearTurret(z) || g.topAt(0, z) === null;
  const run = longest(rootTE - Math.max(0.15, len * 0.02), tailFront + Math.max(0.12, len * 0.015), taken);
  if (run) sweep(0, true, run[0], run[1]);
  else if (twin) {
    // Kiriş: kuyruğun ve dikey kuyruğun önüne kadar, kanadın firar kenarının gerisinden
    const fx = fins[0].x;
    const teAt = wingTE.flat().reduce((m, p) => (Math.abs(p.x - fx) < Math.abs(m.x - fx) ? p : m), V(0, 0, rootTE));
    const finFront = fins[0].le[0].z;
    const za = teAt.z - Math.max(0.15, len * 0.02);
    const zb = Math.max(finFront, tailLE.length ? Math.max(...tailLE.map((l) => l[0].z)) : bb.min.z) + Math.max(0.12, len * 0.015);
    if (za - zb > Math.max(0.6, len * 0.08)) sweep(fx, false, za, zb);
  }

  // Çelenk: tek motorluda pervaneyle kabin camı arası; ötekilerde camlı burnun hemen gerisi (yoksa burundan boyun 12'si),
  // gövdenin yan yüzünde
  let noseRing: Survey['nose'] = null;
  {
    let zc: number;
    if (single) {
      let glassFront: number | null = null;
      for (let z = nose; z > bb.min.z + len * 0.3; z -= cell) if (glassAt(z)) {
        glassFront = z;
        break;
      }
      zc = glassFront !== null && glassFront < nose - 0.4 ? glassFront + (nose - glassFront) * 0.45 : nose - len * 0.12;
    } else {
      let z = bb.max.z - 0.2;
      let seen = false;
      for (; z > bb.max.z - len * 0.35; z -= cell) {
        const gls = glassAt(z, 0.45);
        if (gls) seen = true;
        else if (seen) break;
      }
      zc = seen ? z - 0.35 : bb.max.z - len * 0.12;
      if (glassAt(zc, 0.45)) zc = bb.max.z - len * 0.12;
    }
    const t = g.topAt(0, zc);
    const b = g.botAt(0, zc);
    if (t !== null && b !== null && t - b > 0.3) {
      const yc = b + (t - b) * 0.45;
      const x = sh.side(yc, zc);
      if (x !== null && x > 0.15) noseRing = { p: V(x, yc, zc), r: Math.min(0.55, Math.max(0.12, (t - b) * 0.26)) };
    }
  }

  // Kabinin ön camı: burnun gerisinden ilk cam (ren geyiğinin boynuzları)
  let glassFront: number | null = null;
  for (let z = nose; z > bb.min.z + len * 0.25; z -= cell) if (glassAt(z, 0.3)) {
    glassFront = z;
    break;
  }
  const rootLE = rootSt ? g.zOf(rootSt.run.f) : bb.min.z + len * 0.7;
  // Dikey kuyruğun sırt uzantısı kanada dek gelen uçakta (F8U-2, B-66B) kanadın gerisinde fiyonga yer yok. Karnın alçaklığı aralığın en
  // alçak yerinden: bomba bölmesi ve teker yuvası gövdede delik, orada alt yüz sırtın içinden ölçülüyordu (B-66B)
  let wrap = rear;
  if (!rear.length) {
    wrap = [];
    const r = longest(glassFront ?? nose - len * 0.2, rootLE + Math.max(0.12, len * 0.015), taken);
    const zs = r ? Array.from({ length: 9 }, (_, k) => r[0] - ((r[0] - r[1]) * k) / 8) : [];
    const low = Math.min(...zs.map((z) => g.botAt(0, z) ?? Infinity));
    const out: Section[] = [];
    for (const z of zs) {
      const t = g.topAt(0, z)!;
      const a = t - low > 0.15 && t - low < Infinity ? sh.side((t + low) / 2, z) : null;
      if (a !== null && a >= 0.08) out.push({ z, xc: 0, yc: (t + low) / 2, a, b: (t - low) / 2 });
    }
    if (out.length >= 3) wrap.push(out);
  }
  const s: Survey = {
    span: half * 2, len, wingLE, wingTE, tailLE, tailTE, fins, spine, hang, rear, wrap, nose: noseRing, front: nose, bb,
    glassFront, rootLE, rootTE, finRoot: fins.length && !twin ? fins[0].le[0].z : null, tailFront, glassAt,
  };
  surveys.set(key, s);
  return s;
}

// ------------------------------------------------------------------ kesitler (süsler gövdeye oturur)

/**
 * Uçağın yüzeyleri (gövde, hareketli yüzeyler, cam) z dilimlerinde; bir z düzleminin yüzeylerle kesişimi (kesit) yalnız o
 * dilimin üçgenlerinden çıkar. Kurdele ve sim kesitin dış zarfına sarılır, çelenk yeri, topların ve buz sarkıtlarının boşluğu
 * kesitlerden bulunur. Işın yoklamasından çok daha hızlı (ışın her üçgeni dener). Süs kurulurken kurulur, sonra bırakılır.
 */
class Slices {
  private readonly bins: Float32Array[] = [];
  private readonly cuts = new Map<number, Float32Array>();
  private readonly dz: number;
  private readonly n: number;

  constructor(geos: Geo[], private readonly z0: number, z1: number) {
    this.dz = Math.max(0.15, (z1 - z0) / 64);
    const n = (this.n = Math.ceil((z1 - z0) / this.dz) + 1);
    // Önce dilim başına üçgen sayılır, sonra yazılır (telefonda da birkaç ms)
    const src = geos.map((geo) => {
      const pos = geo.getAttribute('position');
      const p = pos instanceof THREE.BufferAttribute && pos.itemSize === 3 && !pos.normalized ? (pos.array as ArrayLike<number>) : null;
      const idx = geo.index ? (geo.index.array as ArrayLike<number>) : null;
      const cnt = idx ? idx.length : pos.count;
      const read = p ?? Float32Array.from({ length: pos.count * 3 }, (_, i) => pos.getComponent(Math.floor(i / 3), i % 3));
      return { p: read, idx, cnt };
    });
    const count = new Int32Array(n);
    for (const { p, idx, cnt } of src) {
      for (let t = 0; t + 2 < cnt; t += 3) {
        const za = p[(idx ? idx[t] : t) * 3 + 2];
        const zb = p[(idx ? idx[t + 1] : t + 1) * 3 + 2];
        const zc = p[(idx ? idx[t + 2] : t + 2) * 3 + 2];
        const i1 = this.bin(Math.max(za, zb, zc));
        for (let i = this.bin(Math.min(za, zb, zc)); i <= i1; i++) count[i] += 9;
      }
    }
    const fill = new Int32Array(n);
    for (let i = 0; i < n; i++) this.bins.push(new Float32Array(count[i]));
    for (const { p, idx, cnt } of src) {
      for (let t = 0; t + 2 < cnt; t += 3) {
        const a = (idx ? idx[t] : t) * 3;
        const b = (idx ? idx[t + 1] : t + 1) * 3;
        const c = (idx ? idx[t + 2] : t + 2) * 3;
        const i1 = this.bin(Math.max(p[a + 2], p[b + 2], p[c + 2]));
        for (let i = this.bin(Math.min(p[a + 2], p[b + 2], p[c + 2])); i <= i1; i++) {
          const o = this.bins[i];
          let f = fill[i];
          o[f++] = p[a];
          o[f++] = p[a + 1];
          o[f++] = p[a + 2];
          o[f++] = p[b];
          o[f++] = p[b + 1];
          o[f++] = p[b + 2];
          o[f++] = p[c];
          o[f++] = p[c + 1];
          o[f++] = p[c + 2];
          fill[i] = f;
        }
      }
    }
  }

  private bin(z: number): number {
    return Math.max(0, Math.min(this.n - 1, Math.floor((z - this.z0) / this.dz)));
  }

  /** z düzleminin yüzeylerle kesişimi: [x, y, x, y, …] (kesişim parçaları en çok 4 cm aralıkla bölünür; 1 cm'ye yuvarlanmış z). */
  cut(zq: number): Float32Array {
    const key = Math.round(zq * 100);
    let c = this.cuts.get(key);
    if (c) return c;
    const z = key / 100;
    const t = this.bins[this.bin(z)];
    const out: number[] = [];
    const e: number[] = [];
    const edge = (p: number, q: number, sp: number, sq: number) => {
      if (sp <= 0 === sq <= 0) return;
      const f = sp / (sp - sq);
      e.push(t[p] + (t[q] - t[p]) * f, t[p + 1] + (t[q + 1] - t[p + 1]) * f);
    };
    for (let k = 0; k < t.length; k += 9) {
      const sa = t[k + 2] - z;
      const sb = t[k + 5] - z;
      const sc = t[k + 8] - z;
      if ((sa > 0 && sb > 0 && sc > 0) || (sa < 0 && sb < 0 && sc < 0)) continue;
      e.length = 0;
      edge(k, k + 3, sa, sb);
      edge(k + 3, k + 6, sb, sc);
      edge(k + 6, k, sc, sa);
      if (e.length < 4) continue;
      const n = Math.max(1, Math.ceil(Math.hypot(e[2] - e[0], e[3] - e[1]) / 0.04));
      for (let i = 0; i <= n; i++) out.push(e[0] + ((e[2] - e[0]) * i) / n, e[1] + ((e[3] - e[1]) * i) / n);
    }
    c = new Float32Array(out);
    this.cuts.set(key, c);
    return c;
  }

  /** (x, y, z) çevresinde r yarıçapında yüzey var mı (z, z ± r/2 kesitlerinde). */
  near(x: number, y: number, z: number, r: number): boolean {
    for (const dz of [0, r * 0.5, -r * 0.5]) {
      const c = this.cut(z + dz);
      const rr = r * r - dz * dz;
      for (let k = 0; k < c.length; k += 2) if ((c[k] - x) ** 2 + (c[k + 1] - y) ** 2 < rr) return true;
    }
    return false;
  }

  /** (x, z)'de |x' − x| ≤ w içindeki en üst ya da en alt yüzey (yoksa null). */
  edgeY(x: number, z: number, w: number, top: boolean): number | null {
    const c = this.cut(z);
    let y = top ? -Infinity : Infinity;
    for (let k = 0; k < c.length; k += 2) if (Math.abs(c[k] - x) <= w) y = top ? Math.max(y, c[k + 1]) : Math.min(y, c[k + 1]);
    return Number.isFinite(y) ? y : null;
  }
}

function slicesOf(kind: string, detail: number): Slices {
  const sh = modelShape(kind, detail);
  return new Slices([...sh.airframe, ...sh.glassGeos], sh.bb.min.z - 1, sh.bb.max.z + 1);
}

/** Küçük parçalar dahil (anten teli, namlu, pitot): yalnız değme yoklaması için (sırt çizgisi tel yüzünden şaşmasın). */
function fullSlicesOf(kind: string, detail: number): Slices {
  const sh = modelShape(kind, detail);
  return new Slices([...sh.airframe, ...sh.glassGeos, ...sh.details], sh.bb.min.z - 1, sh.bb.max.z + 1);
}

/** Kesit zarfının açı sayısı (kurdele ve sim). */
const NR = 48;

function convexHull(p: [number, number][]): [number, number][] {
  const s = [...p].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o: [number, number], a: [number, number], b: [number, number]) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: [number, number][] = [];
  const up: [number, number][] = [];
  for (const q of s) {
    while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop();
    lo.push(q);
  }
  for (let i = s.length - 1; i >= 0; i--) {
    const q = s[i];
    while (up.length >= 2 && cross(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop();
    up.push(q);
  }
  lo.pop();
  up.pop();
  return lo.concat(up);
}

/** Merkezden (dx, dy) yönünde çokgenin kenarına uzaklık. */
function radialOf(h: [number, number][], dx: number, dy: number): number {
  let best = 0;
  for (let i = 0; i < h.length; i++) {
    const a = h[i];
    const b = h[(i + 1) % h.length];
    const ex = b[0] - a[0];
    const ey = b[1] - a[1];
    const den = dx * ey - dy * ex;
    if (Math.abs(den) < 1e-12) continue;
    const t = (a[0] * ey - a[1] * ex) / den;
    const u = (a[0] * dy - a[1] * dx) / den;
    if (u >= -1e-6 && u <= 1 + 1e-6 && t > best) best = t;
  }
  return best;
}

/** Elips kesitin merkezden uzaklığı (kesit boşsa). */
function ellipseR(a: number, b: number): (th: number) => number {
  return (th) => (a * b) / Math.max(1e-6, Math.hypot(b * Math.cos(th), a * Math.sin(th)));
}

/**
 * z kesitinin (xc, yc) çevresindeki dış zarfı: NR açıda merkezden uzaklık. Kesitin merkeze maxR'den yakın noktalarının
 * dışbükey örtüsü (uzaktaki kanat ucu sayılmaz): kurdele ve sim gerili bir şerit gibi girintilerin üstünden geçer. Eskiden kesit
 * elips sayılıyordu: köşeli ya da altı şişkin gövdede şerit gövdenin içine giriyordu. Elipsin çok dışına taşan açı (kuyruk
 * yüzeyinin ucu, anten) elipse göre kırpılır.
 */
function hullRing(sl: Slices, xc: number, yc: number, z: number, maxR: number, fb: (th: number) => number): Float32Array {
  const c = sl.cut(z);
  const pts: [number, number][] = [];
  for (let k = 0; k < c.length; k += 2) {
    const dx = c[k] - xc;
    const dy = c[k + 1] - yc;
    if (dx * dx + dy * dy <= maxR * maxR) pts.push([dx, dy]);
  }
  const hull = pts.length >= 3 ? convexHull(pts) : null;
  const out = new Float32Array(NR);
  for (let i = 0; i < NR; i++) {
    const th = (i / NR) * Math.PI * 2;
    const r = hull && hull.length >= 3 ? radialOf(hull, Math.cos(th), Math.sin(th)) : 0;
    out[i] = r > 0.02 ? Math.min(r, fb(th) * 1.6 + 0.05) : fb(th);
  }
  return out;
}

function ringAt(r: Float32Array, th: number): number {
  let f = (th / (Math.PI * 2)) * NR;
  f = ((f % NR) + NR) % NR;
  const i = Math.floor(f);
  const t = f - i;
  return r[i % NR] * (1 - t) + r[(i + 1) % NR] * t;
}

/** Çelengin yeri (+x yanı; öbür yan aynası): orta düzleminin merkezi, dışa bakan normali ve yarıçapı. */
interface Wreath { c: THREE.Vector3; n: THREE.Vector3; r: number }

const wreathCache = new Map<string, Wreath | null>();

/** 3×3 doğrusal denklem (Gauss); tekilse null. */
function solve3(m: number[][], v: number[]): number[] | null {
  const a = m.map((row, i) => [...row, v[i]]);
  for (let c = 0; c < 3; c++) {
    let p = c;
    for (let r = c + 1; r < 3; r++) if (Math.abs(a[r][c]) > Math.abs(a[p][c])) p = r;
    if (Math.abs(a[p][c]) < 1e-9) return null;
    [a[c], a[p]] = [a[p], a[c]];
    for (let r = 0; r < 3; r++) {
      if (r === c) continue;
      const f = a[r][c] / a[c][c];
      for (let k = c; k < 4; k++) a[r][k] -= f * a[c][k];
    }
  }
  return [a[0][3] / a[0][0], a[1][3] / a[1][1], a[2][3] / a[2][2]];
}

/** Kesitte (x, y) noktası bir gövdenin içinde mi: dışa, yukarı ve aşağı doğru yüzey var. */
function enclosed(c: Float32Array, x: number, y: number): boolean {
  const band = 0.05;
  let out = false;
  let up = false;
  let dn = false;
  for (let k = 0; k < c.length; k += 2) {
    const qx = c[k];
    const qy = c[k + 1];
    if (Math.abs(qy - y) < band && qx > x && qx < x + 3) out = true;
    if (Math.abs(qx - x) < band) {
      if (qy > y && qy < y + 2) up = true;
      else if (qy < y && qy > y - 2) dn = true;
    }
  }
  return out && up && dn;
}

/**
 * Çelenk yeri: gövdenin yan yüzünde kanada, kanat köküne, motor naseline değmeyen, camı örtmeyen, gövdeye gömülmeyen yer. Burnun
 * kesitlerinden yan yüzün haritası çıkar (her yükseklikte dıştaki yüzey; kanat ya da nasel o yükseklikte yanı dışa taşırır).
 * Ölçülen yere en yakın, en büyük çelengin sığdığı yer seçilir; çelenk yan yüzün eğimine yatırılır (daralan burunda öne, içe yatık
 * yanda yukarı) ve halkasının ya da fiyonğunun içinden başka yüzey geçmez. Hiçbir yerde sığmazsa çelenk yok. Eskiden yer
 * denetlenmiyordu: alçak kanatlı uçakta çelengin alt yarısı kanat kökünün, daralan burunda arka yarısı gövdenin içinde kalıyordu.
 */
function placeWreath(sl: Slices, glass: Slices | null, sv: Survey): Wreath | null {
  const n0 = sv.nose!;
  const R0 = n0.r;
  const x0 = n0.p.x + 0.5 + R0 * 1.5;
  let yMin = Infinity;
  let yMax = -Infinity;
  const c0 = sl.cut(n0.p.z);
  for (let k = 0; k < c0.length; k += 2) {
    if (Math.abs(c0[k]) > n0.p.x + 0.05) continue;
    yMin = Math.min(yMin, c0[k + 1]);
    yMax = Math.max(yMax, c0[k + 1]);
  }
  const H = yMax > yMin ? yMax - yMin : R0 * 3;
  const cell = Math.max(0.04, R0 * 0.22);
  const zLo = Math.max(sv.bb.min.z + sv.len * 0.4, n0.p.z - R0 * 3);
  const yLo = n0.p.y - H * 0.6;
  const nz = Math.floor((sv.front - zLo) / cell) + 1;
  const ny = Math.floor((H * 1.2) / cell) + 1;
  if (nz < 3 || ny < 3) return null;
  // Yan yüz haritası: her hücrede dıştaki yüzeyin x'i (x0'ın ötesi sayılmaz); yüzeyi cam olan hücre boş
  const side = new Float32Array(nz * ny).fill(NaN);
  const cols: Float32Array[] = [];
  const gcols: Float32Array[] = [];
  for (let i = 0; i < nz; i++) {
    const z = zLo + i * cell;
    const c = sl.cut(z);
    cols.push(c);
    for (let k = 0; k < c.length; k += 2) {
      const x = c[k];
      if (x < 0.05 || x > x0) continue;
      const j = Math.round((c[k + 1] - yLo) / cell);
      if (j < 0 || j >= ny) continue;
      const q = j * nz + i;
      if (!(side[q] >= x)) side[q] = x;
    }
    const g = glass ? glass.cut(z) : new Float32Array(0);
    gcols.push(g);
    for (let k = 0; k < g.length; k += 2) {
      const j = Math.round((g[k + 1] - yLo) / cell);
      if (j < 0 || j >= ny) continue;
      const q = j * nz + i;
      if (g[k] > 0.05 && g[k] >= side[q] - 0.02) side[q] = -1;
    }
  }
  /** Haritadan gövdenin yanı (çift doğrusal; boş ya da camlı hücrede null). */
  const at = (y: number, z: number): number | null => {
    const fi = (z - zLo) / cell;
    const fj = (y - yLo) / cell;
    if (fi < 0 || fj < 0 || fi > nz - 1 || fj > ny - 1) return null;
    const i = Math.min(nz - 2, Math.floor(fi));
    const j = Math.min(ny - 2, Math.floor(fj));
    const ti = fi - i;
    const tj = fj - j;
    const k = j * nz + i;
    const a = side[k];
    const b = side[k + 1];
    const c = side[k + nz];
    const d = side[k + nz + 1];
    if (!(a > 0 && b > 0 && c > 0 && d > 0)) return null;
    return (a * (1 - ti) + b * ti) * (1 - tj) + (c * (1 - ti) + d * ti) * tj;
  };
  const cands: { y: number; z: number; k: number; cost: number }[] = [];
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nz; i++)
      for (const k of [1, 0.86, 0.74, 0.62, 0.52]) {
        const y = yLo + j * cell;
        const z = zLo + i * cell;
        cands.push({ y, z, k, cost: (1 - k) * 4 + (Math.abs(z - n0.p.z) / R0) * 0.35 + (Math.abs(y - n0.p.y) / H) * 4 });
      }
  cands.sort((p, q) => p.cost - q.cost);
  const pts: [number, number, number][] = [];
  for (const c of cands) {
    const R = R0 * c.k;
    const tube = R * 0.3;
    const out = R + tube;
    pts.length = 0;
    const add = (py: number, pz: number) => {
      const x = at(c.y + py, c.z + pz);
      if (x === null) return false;
      pts.push([py, pz, x]);
      return true;
    };
    let ok = add(0, 0) && add(-1.42 * R, 0.25 * R) && add(-1.42 * R, -0.25 * R) && add(-1.7 * R, 0);
    for (let i = 0; ok && i < 12; i++) {
      const sn = Math.sin((i / 12) * Math.PI * 2);
      const cs = Math.cos((i / 12) * Math.PI * 2);
      ok = add(sn * out, cs * out) && add(sn * R, cs * R) && (i % 2 === 1 || add(sn * (R - tube), cs * (R - tube)));
    }
    if (!ok) continue;
    // Yan yüzün düzlemi: x = a + gy·dy + gz·dz (en küçük kareler; eğim en çok ~40°)
    const M = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    const rhs = [0, 0, 0];
    for (const [py, pz, x] of pts) {
      const row = [1, py, pz];
      for (let i = 0; i < 3; i++) {
        rhs[i] += row[i] * x;
        for (let j = 0; j < 3; j++) M[i][j] += row[i] * row[j];
      }
    }
    const fit = solve3(M, rhs);
    if (!fit) continue;
    const pa = fit[0];
    const gy = Math.max(-0.85, Math.min(0.85, fit[1]));
    const gz = Math.max(-0.85, Math.min(0.85, fit[2]));
    const nl = Math.hypot(1, gy, gz);
    let maxd = -Infinity;
    for (const [py, pz, x] of pts) maxd = Math.max(maxd, (x - (pa + gy * py + gz * pz)) / nl);
    // Düzlemden çok taşan yüzey: düz çelenk burada gövdeden kopuk durur
    if (maxd > tube * 0.8 + 0.03) continue;
    const n = V(1, -gy, -gz).divideScalar(nl);
    const u = V(0, 1, 0).addScaledVector(n, -n.y).normalize();
    const v = new THREE.Vector3().crossVectors(n, u);
    // Halkanın ya da fiyonğun içinden geçen yüzey (kanat kökü, nasel, anten), altında kalan cam
    const dLo = maxd + tube * 0.1 + 0.01;
    const dHi = maxd + tube * 2.3 + 0.02;
    const hit = (list: Float32Array[], glassy: boolean) => {
      for (let i = 0; i < nz; i++) {
        const z = zLo + i * cell;
        if (Math.abs(z - c.z) > out * 1.2 + 0.05) continue;
        const pz = z - c.z;
        const cc = list[i];
        for (let k = 0; k < cc.length; k += 2) {
          if (cc[k] < 0) continue;
          const py = cc[k + 1] - c.y;
          const d = (cc[k] - (pa + gy * py + gz * pz)) / nl;
          if (glassy ? d < maxd - 0.03 : d < dLo || d > dHi) continue;
          // Düzlemdeki konum (merkezden): u yukarı, v ileri
          const qx = cc[k] - pa;
          const pu = qx * u.x + py * u.y + pz * u.z;
          const pv = qx * v.x + py * v.y + pz * v.z;
          const r = Math.hypot(pu, pv);
          if (glassy ? r <= out : Math.abs(r - R) <= tube * 1.05 || (pu < -0.75 * R && pu > -1.78 * R && Math.abs(pv) < 0.6 * R)) return true;
        }
      }
      return false;
    };
    if (hit(cols, false) || (glass && hit(gcols, true))) continue;
    const ctr = V(pa, c.y, c.z).addScaledVector(n, maxd + tube * 1.1 + 0.015);
    // Motor naselinin iç duvarı yan yüz sanılmasın (Ki-21): merkezin dışında, üstünde ve altında yüzey varsa çelenk bir gövdenin içinde
    if (enclosed(sl.cut(ctr.z), ctr.x, ctr.y)) continue;
    return { c: ctr, n, r: R };
  }
  return null;
}

// ------------------------------------------------------------------ geometriler

/** Ampul (birim boy, +y dışa): C9 biçimi cam ve duy. fg özniteliği camda 1 (kendinden ışıklı), duyda 0. */
function bulbGeo(fine: boolean): Geo {
  const prof = [[0.0, 0.0], [0.17, 0.0], [0.2, 0.06], [0.2, 0.2]].map(([r, y]) => new THREE.Vector2(r, y));
  const glassProf = [[0.0, 0.18], [0.15, 0.2], [0.22, 0.38], [0.2, 0.62], [0.12, 0.86], [0.0, 1.0]].map(([r, y]) => new THREE.Vector2(r, y));
  const seg = fine ? 10 : 5;
  const duy = new THREE.LatheGeometry(prof, seg).toNonIndexed();
  const cam = new THREE.LatheGeometry(glassProf, seg).toNonIndexed();
  const mark = (geo: Geo, v: number) => {
    geo.deleteAttribute('uv');
    geo.setAttribute('fg', new THREE.BufferAttribute(new Float32Array(geo.getAttribute('position').count).fill(v), 1));
    return geo;
  };
  const m = mergeGeometries([mark(duy, 0), mark(cam, 1)])!;
  m.computeVertexNormals();
  return m;
}

const bulbGeos = [bulbGeo(false), bulbGeo(true)];

type Shader = { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string };

/** Ampul malzemesi: duy koyu yeşil (ışıkla gölgelenir), cam kendi renginde ve kendinden ışıklı, örnek başına evreyle yanıp söner. */
function bulbMaterial(): THREE.Material {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff });
  m.onBeforeCompile = (shader: Shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, festU);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float fg;\nuniform float festTime;\nvarying float vFg;\nvarying float vTw;')
      .replace('#include <begin_vertex>', /* glsl */ `#include <begin_vertex>
        vFg = fg;
        #ifdef USE_INSTANCING
          float fph = fract( sin( float( gl_InstanceID ) * 12.9898 + 4.1 ) * 43758.5453 );
        #else
          float fph = 0.37;
        #endif
        // Yavaş nefes + ara sıra kısa sönme (gerçek zincirlerdeki gibi)
        float fw = 0.5 + 0.5 * sin( festTime * ( 1.1 + fph * 1.6 ) + fph * 6.2832 );
        float fb = step( 0.93, fract( festTime * ( 0.21 + fph * 0.17 ) + fph ) );
        vTw = ( 0.55 + 0.45 * fw ) * ( 1.0 - 0.75 * fb );`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float festLit;\nvarying float vFg;\nvarying float vTw;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = mix( vec3( 0.05, 0.13, 0.06 ), diffuseColor.rgb, vFg );')
      .replace('#include <opaque_fragment>', 'outgoingLight = mix( outgoingLight, diffuseColor.rgb * ( 0.55 + 0.95 * vTw ), vFg * festLit );\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'festBulb';
  return m;
}

const MAT = {
  bulb: bulbMaterial(),
  wire: new THREE.MeshLambertMaterial({ color: 0x173a1c }),
  ice: new THREE.MeshPhongMaterial({ color: 0xdff2ff, specular: 0xffffff, shininess: 110, transparent: true, opacity: 0.82, emissive: 0x1a2a38 }),
  shiny: new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0xd8d8d8, shininess: 90 }),
  tinsel: new Map<number, THREE.Material>(),
  star: new THREE.MeshPhongMaterial({ color: 0xf2c64a, specular: 0xfff2c0, shininess: 80, emissive: 0x6a4a08, flatShading: true }),
  wreath: new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }),
  ribbon: new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0x9a9a9a, shininess: 55, side: THREE.DoubleSide }),
  /** Altın (çanlar, kızağın şeritleri, kayaklar): renkli yansıma metal gibi parlar. */
  gold: new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0xffe2a0, shininess: 120, emissive: 0x2a1c04, side: THREE.DoubleSide }),
  /** Boynuz: mat, hafif ipeksi. */
  antler: new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0x30281e, shininess: 18 }),
  /** Kumaş (çuval, kadife minder, yaprak). */
  matte: new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }),
  /** Cilalı kızıl ahşap ve hediye kağıdı. */
  lacquer: new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0xffffff, shininess: 70 }),
  nose: noseMaterial(),
  halo: haloMaterial(),
  lantern: lanternMaterial(),
};

/** Ren geyiğinin kırmızı burnu: parlak cilalı kırmızı, kendinden ışıklı; yavaşça nefes alır gibi parlayıp söner. */
function noseMaterial(): THREE.Material {
  const m = new THREE.MeshPhongMaterial({ color: 0xc80c08, specular: 0xffd8d0, shininess: 90, emissive: 0xff2010 });
  m.onBeforeCompile = (shader: Shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, festU);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float festTime;\nuniform float festLit;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= festLit;\ntotalEmissiveRadiance *= 0.5 + 0.42 * ( 0.5 + 0.5 * sin( festTime * 2.4 ) );');
  };
  m.customProgramCacheKey = () => 'festNose';
  return m;
}

/**
 * Burnun çevresindeki kızıl hale: kenarı parlayan, ortası saydam küre (eklemeli). Gündüz soluk, akşam güçlü; burnun nefesiyle
 * aynı evrede. Sisin içinde söner (eklemeli ışık sis rengini eklemez).
 */
function haloMaterial(): THREE.Material {
  const m = new THREE.MeshBasicMaterial({ color: 0xff2a12, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  m.onBeforeCompile = (shader: Shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, festU, archU);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vHaloN;\nvarying vec3 vHaloV;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvHaloN = normalize( normalMatrix * normal );\nvHaloV = normalize( - mvPosition.xyz );');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float festTime;\nuniform float festLit;\nuniform float archNight;\nvarying vec3 vHaloN;\nvarying vec3 vHaloV;')
      .replace(
        '#include <color_fragment>',
        /* glsl */ `#include <color_fragment>
        float haloF = 1.0 - abs( dot( normalize( vHaloN ), normalize( vHaloV ) ) );
        float haloK = pow( haloF, 1.4 ) * ( 0.3 + 0.7 * archNight ) * festLit * ( 0.72 + 0.28 * sin( festTime * 2.4 ) );
        diffuseColor.rgb *= haloK * 1.6;`,
      )
      .replace('#include <fog_fragment>', FOG_FADE);
  };
  m.customProgramCacheKey = () => 'festHalo';
  return m;
}

/** Fener camı: sıcak, kendinden ışıklı; mum alevi gibi hafifçe titrer. */
function lanternMaterial(): THREE.Material {
  const m = new THREE.MeshBasicMaterial({ color: 0xffc46a, side: THREE.DoubleSide });
  m.onBeforeCompile = (shader: Shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, festU);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float festTime;\nuniform float festLit;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= 0.04 + 0.96 * festLit;\ndiffuseColor.rgb *= 1.25 + 0.18 * sin( festTime * 11.0 ) * sin( festTime * 5.3 + 1.7 );');
  };
  m.customProgramCacheKey = () => 'festLantern';
  return m;
}

function tinselMat(color: number): THREE.Material {
  let m = MAT.tinsel.get(color);
  if (!m) {
    const c = new THREE.Color(color);
    m = new THREE.MeshPhongMaterial({ color, specular: 0xffffff, shininess: 60, flatShading: true, emissive: c.clone().multiplyScalar(0.18) });
    MAT.tinsel.set(color, m);
  }
  return m;
}

/** Noktaları birleştiren ince tel (zincirin kablosu). */
function wireGeo(lines: THREE.Vector3[][], r: number, fine: boolean): Geo | null {
  const parts: Geo[] = [];
  for (const l of lines) {
    if (l.length < 2) continue;
    const curve = new THREE.CatmullRomCurve3(l, false, 'centripetal');
    const t = new THREE.TubeGeometry(curve, Math.max(4, l.length * (fine ? 4 : 2)), r, fine ? 5 : 3, false);
    t.deleteAttribute('uv');
    parts.push(t.toNonIndexed());
  }
  return parts.length ? mergeGeometries(parts)! : null;
}

/** Yıldız (beş köşeli, iki yüzü piramit): birim yarıçap, düzlemi yz (yandan görünür). */
function starGeo(): Geo {
  const pos: number[] = [];
  const rim: THREE.Vector3[] = [];
  for (let i = 0; i < 10; i++) {
    const a = Math.PI / 2 + (i * Math.PI) / 5;
    const r = i % 2 ? 0.42 : 1;
    rim.push(V(0, Math.sin(a) * r, Math.cos(a) * r));
  }
  const f = V(0.32, 0, 0);
  const b = V(-0.32, 0, 0);
  for (let i = 0; i < 10; i++) {
    const p = rim[i];
    const q = rim[(i + 1) % 10];
    pos.push(f.x, f.y, f.z, q.x, q.y, q.z, p.x, p.y, p.z);
    pos.push(b.x, b.y, b.z, p.x, p.y, p.z, q.x, q.y, q.z);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}

/** Kararlı sözde rastgele (tür ve sıra numarasından). */
function rnd(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13;
    s ^= s >>> 17;
    s ^= s << 5;
    return ((s >>> 0) % 100000) / 100000;
  };
}

function seedOf(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
}

// ------------------------------------------------------------------ süs takımı

interface BulbAt { p: THREE.Vector3; dir: THREE.Vector3; color: number }

interface DecoSet {
  meshes: { geo: Geo; mat: THREE.Material; instanced?: { m: THREE.Matrix4[]; c: THREE.Color[] } }[];
  lamps: { p: THREE.Vector3; color: number; r: number; px: number; blink: number; phase: number }[];
  /** Kaplamanın karlı (kar) ya da kırağılı (kiragi) kopyası. */
  snow: 'kar' | 'kiragi' | null;
  /** Etrafını aydınlatan ışıklar (önizlemede gerçek nokta ışığı: kırmızı burun, fenerler); model ekseninde. */
  glow: FestiveGlow[];
  /** Ölçüm dökümü (deneme betikleri). */
  info: Record<string, number>;
}

export interface FestiveGlow { p: THREE.Vector3; color: number; k: number }

const decoCache = new Map<string, DecoSet>();

/** Deneme betikleri için: kurulan süsleri parça adıyla topla (kırpma denetimi, `festivePieces`). */
let collect: Map<string, Geo[]> | null = null;
function tag(name: string, g: Geo): Geo {
  if (collect) {
    let l = collect.get(name);
    if (!l) collect.set(name, (l = []));
    l.push(g);
  }
  return g;
}

/** İki yana aynala (+x sol kanat). */
function both(lines: THREE.Vector3[][]): THREE.Vector3[][] {
  return [...lines, ...lines.map((l) => l.map((p) => V(-p.x, p.y, p.z)))];
}

function buildDeco(kind: string, skin: SkinDef, fine: boolean, detail: number): DecoSet {
  const sv = survey(kind, detail);
  const span = sv.span;
  // Işın yoklaması yalnız gereken görünümde kurulur (kurdele, sim, çelenk, toplar)
  let probe: Slices | null = null;
  const pr = () => (probe ??= slicesOf(kind, detail));
  const rand = rnd(seedOf(kind + skin.id));
  const bulbLen = Math.min(0.24, Math.max(0.075, span * 0.0085));
  const step = Math.min(0.65, Math.max(0.2, span / 42));
  const ty = skin.type;
  const set: DecoSet = { meshes: [], lamps: [], snow: ty === 'kar' || ty === 'gece' ? 'kar' : ty === 'kiragi' ? 'kiragi' : null, glow: [], info: {} };
  const bulbs: BulbAt[] = [];
  const wires: THREE.Vector3[][] = [];
  let ci = 0;
  const color = () => skin.bulbs[ci++ % skin.bulbs.length];
  /** Kenar boyunca ampuller: yön, kenarın normali (dışa); tel ampul tabanlarından geçer. */
  const string = (line: THREE.Vector3[], out: (p: THREE.Vector3, i: number, pts: THREE.Vector3[]) => THREE.Vector3, gap = step) => {
    const pts = resample(line, gap);
    if (pts.length < 2) return;
    const base: THREE.Vector3[] = [];
    pts.forEach((p, i) => {
      const d = out(p, i, pts).normalize();
      const at = p.clone().addScaledVector(d, bulbLen * 0.05);
      bulbs.push({ p: at, dir: d, color: color() });
      base.push(at);
    });
    wires.push(base);
  };
  const forward = () => V(0, 0.18, 1);
  // Yılbaşı gecesi (efsanevi) ışık zincirinin, karın ve süslerin hepsini taşır; kızakta hücum kenarında sıcak ışıklar
  const lights = ty === 'isik' || ty === 'sus' || ty === 'gece' || ty === 'kizak';
  if (lights) {
    // Kanat hücum kenarı (her iki yan)
    for (const l of both(sv.wingLE)) string(l, forward);
  }
  if (ty === 'isik' || ty === 'gece') {
    for (const l of both(sv.tailLE)) string(l, forward, step * 0.85);
    for (const f of sv.fins) {
      const sides = f.x > 0.3 ? [1, -1] : [1];
      for (const s of sides) {
        const le = f.le.map((p) => V(p.x * s, p.y, p.z));
        string(le, () => V(0, 0.35, 1), step * 0.8);
      }
    }
    for (const l of sv.spine) string(l, () => V(0, 1, 0.05), step * 0.9);
  }

  if (bulbs.length) {
    const m4: THREE.Matrix4[] = [];
    const cs: THREE.Color[] = [];
    const q = new THREE.Quaternion();
    const up = V(0, 1, 0);
    const sc = V(bulbLen, bulbLen, bulbLen);
    for (const b of bulbs) {
      q.setFromUnitVectors(up, b.dir);
      m4.push(new THREE.Matrix4().compose(b.p, q, sc));
      cs.push(new THREE.Color(b.color));
      if (collect) tag('ampul', bulbGeos[0].clone().applyMatrix4(m4[m4.length - 1]));
    }
    set.meshes.push({ geo: bulbGeos[fine ? 1 : 0], mat: MAT.bulb, instanced: { m: m4, c: cs } });
    const w = wireGeo(wires, bulbLen * 0.06, fine);
    if (w) set.meshes.push({ geo: w, mat: MAT.wire });
    bulbs.forEach((b, i) => {
      const tip = b.p.clone().addScaledVector(b.dir, bulbLen * 0.6);
      set.lamps.push({ p: tip, color: b.color, r: bulbLen * 0.32, px: 0.8, blink: i % 3 === 0 ? 1.3 + rand() * 1.4 : 0, phase: rand() });
    });
  }

  if (ty === 'kar' || ty === 'gece') {
    // Buz sarkıtları: kanat ve yatay kuyruğun firar kenarından, öbek öbek
    const parts: Geo[] = [];
    const icicle = (p: THREE.Vector3, L: number) => {
      const r = L * 0.16;
      const c = new THREE.ConeGeometry(r, L, fine ? 6 : 4, 1).rotateX(Math.PI).translate(p.x, p.y - L / 2, p.z);
      parts.push(tag('buz', clean(c)));
    };
    const gap = Math.max(0.09, span / 110);
    for (const l of [...both(sv.wingTE), ...both(sv.tailTE)]) {
      for (const p of resample(l, gap)) {
        const k = rand();
        if (k < 0.18) continue;
        const L = (0.05 + 0.2 * k * k) * Math.min(1.8, Math.max(0.8, span / 11));
        icicle(V(p.x, p.y - 0.01, p.z + 0.02), L);
      }
    }
    if (parts.length) set.meshes.push({ geo: mergeGeometries(parts)!, mat: MAT.ice });
  }

  if (ty === 'sus' || ty === 'gece') {
    const k = Math.min(2.2, Math.max(0.8, span / 11));
    // Toplar: kanat altında, iplikle asılı
    const shiny: Geo[] = [];
    let bi = 0;
    for (const h of sv.hang) {
      for (const s of [1, -1]) {
        const r = Math.min(0.24, Math.max(0.07, h.chord * 0.075)) * (0.85 + rand() * 0.3);
        const thread = r * (1.2 + rand() * 1.6);
        const at = hangAt(pr(), h.p.x * s, h.p.z, thread, r, span);
        if (!at) continue;
        const { top, c } = at;
        const ball = new THREE.SphereGeometry(r, fine ? 14 : 8, fine ? 10 : 6).translate(c.x, c.y, c.z);
        shiny.push(tag('top', paint(clean(ball), skin.balls[bi++ % skin.balls.length])));
        const cap = new THREE.CylinderGeometry(r * 0.26, r * 0.3, r * 0.3, fine ? 8 : 5).translate(c.x, c.y + r * 1.02, c.z);
        shiny.push(tag('top', paint(clean(cap), 0xd9b25a)));
        const str = new THREE.CylinderGeometry(r * 0.03 + 0.004, r * 0.03 + 0.004, thread, 3).translate(top.x, top.y - thread / 2, top.z);
        shiny.push(tag('top-ip', paint(clean(str), 0x9aa0a8)));
      }
    }
    // Yıldız: dikey kuyruğun tepesinde (çift kuyrukta ikisinde de)
    const starParts: Geo[] = [];
    for (const f of sv.fins) {
      const R = Math.min(0.85, Math.max(0.22, f.height * 0.3));
      for (const s of f.x > 0.3 ? [1, -1] : [1]) {
        const p = V(f.top.x * s, f.top.y + R * 1.15, f.top.z);
        starParts.push(tag('yildiz', clean(starGeo().scale(R, R, R).translate(p.x, p.y, p.z))));
        starParts.push(clean(new THREE.CylinderGeometry(R * 0.05, R * 0.05, R * 0.5, 4).translate(p.x, f.top.y + R * 0.2, p.z)));
        set.lamps.push({ p, color: 0xffd36a, r: R * 0.45, px: 2.2, blink: 0, phase: 0 });
      }
    }
    if (starParts.length) set.meshes.push({ geo: mergeGeometries(starParts)!, mat: MAT.star });
    // Sim: arka gövdeye (çift kirişli uçakta iki kirişe) sarmal
    const tinsel: Geo[] = [];
    for (const sec of sv.rear) {
      if (sec.length < 3) continue;
      const z0 = sec[0].z;
      const z1 = sec[sec.length - 1].z;
      // Her kesitin dış zarfı: sim gövdeye gömülmeden sarılır (eskiden kesit elips sayılıyordu)
      const rings = sec.map((x) => hullRing(pr(), x.xc, x.yc, x.z, Math.max(x.a, x.b) * 1.7 + 0.15, ellipseR(x.a, x.b)));
      const at = (z: number, th: number) => {
        const i = Math.max(0, sec.findIndex((s) => s.z <= z) - 1);
        const j = Math.min(sec.length - 1, i + 1);
        const a = sec[i];
        const b = sec[j];
        const t = a.z === b.z ? 0 : (a.z - z) / (a.z - b.z);
        return { xc: a.xc + (b.xc - a.xc) * t, yc: a.yc + (b.yc - a.yc) * t, r: ringAt(rings[i], th) * (1 - t) + ringAt(rings[j], th) * t };
      };
      const boom = sec[0].xc > 0.3;
      const kk = boom ? k * 0.75 : k;
      const turns = Math.max(1.5, (z0 - z1) / (0.85 * kk));
      const n = Math.round(turns * (fine ? 36 : 20));
      const tr = 0.045 * kk;
      for (const side of boom ? [1, -1] : [1]) {
        const pts: THREE.Vector3[] = [];
        for (let i = 0; i <= n; i++) {
          const t = i / n;
          const z = z0 - (z0 - z1) * t;
          // Öbür kiriş aynası (sarmal ters yönde döner, iki yan simetrik)
          const th = t * turns * Math.PI * 2;
          const s = at(z, th);
          pts.push(V((s.xc + Math.cos(th) * (s.r + tr * 0.85)) * side, s.yc + Math.sin(th) * (s.r + tr * 0.85), z));
        }
        tinsel.push(tag('sim', tinselGeo(pts, tr, fine)));
      }
    }
    if (tinsel.length) set.meshes.push({ geo: tinsel.length > 1 ? mergeGeometries(tinsel)! : tinsel[0], mat: tinselMat(skin.tinsel) });
    // Çelenk: burnun iki yanında, kurdeleli
    const wk = `${kind}|${detail}`;
    if (sv.nose && !wreathCache.has(wk)) {
      const sh = modelShape(kind, detail);
      const glass = sh.glassGeos.length ? new Slices(sh.glassGeos, sh.bb.min.z - 1, sh.bb.max.z + 1) : null;
      wreathCache.set(wk, placeWreath(pr(), glass, sv));
    }
    const wr = sv.nose ? wreathCache.get(wk) : null;
    if (wr) {
      for (const s of [1, -1]) shiny.push(...wreathParts(wr, s, fine, rand).map((g) => tag('celenk', g)));
    }
    if (shiny.length) set.meshes.push({ geo: mergeGeometries(shiny)!, mat: MAT.shiny });
  }

  if (ty === 'kurdele' && skin.ribbon) {
    const parts = ribbonParts(sv, pr(), skin.ribbon, fine, rand);
    if (parts.length) set.meshes.push({ geo: mergeGeometries(parts)!, mat: MAT.ribbon });
  }
  if (ty === 'geyik') reindeer(kind, detail, sv, pr(), fullSlicesOf(kind, detail), set, fine);
  if (ty === 'kizak') {
    const sh = modelShape(kind, detail);
    const glass = sh.glassGeos.length ? new Slices(sh.glassGeos, sh.bb.min.z - 1, sh.bb.max.z + 1) : null;
    sleigh(kind, sv, pr(), glass, fullSlicesOf(kind, detail), set, fine, skin, rand);
  }
  return set;
}

// ------------------------------------------------------------------ ren geyiği

/**
 * Burnun ucu: önden geriye taranan kesitlerde eksene yakın ilk gövde (pervaneli uçakta pervane ekseninde, kesitler küçük parçalar
 * dahil: pervane göbeği küçük parça sayılır). İnce çıkıntı (pitot borusu, namlu ağzı) sayılmaz: kesitin yarıçapı 5 cm'yi geçince
 * gövde başlar. Burnu hava girişi olan jette (MiG-15, F-86) kesit içi boş halkadır: merkez girişin ortası.
 */
function noseTip(sl: Slices, sv: Survey, ay: number | null, w = 0.75, zStart = sv.bb.max.z): { z: number; y: number; r: number; hollow: boolean } | null {
  const z0 = sv.bb.max.z - sv.len * 0.2;
  for (let z = zStart + 0.04; z > z0; z -= 0.02) {
    const c = sl.cut(z);
    const near = (k: number) => Math.abs(c[k]) <= w && (ay === null || Math.abs(c[k + 1] - ay) <= w);
    let n = 0;
    let sy = 0;
    for (let k = 0; k < c.length; k += 2) if (near(k)) {
      n++;
      sy += c[k + 1];
    }
    if (!n) continue;
    const cy = ay ?? sy / n;
    let rmax = 0;
    let rmin = Infinity;
    for (let k = 0; k < c.length; k += 2) if (near(k)) {
      const r = Math.hypot(c[k], c[k + 1] - cy);
      rmax = Math.max(rmax, r);
      rmin = Math.min(rmin, r);
    }
    if (rmax < 0.05) continue;
    return { z, y: cy, r: rmax, hollow: rmax > 0.15 && rmin > rmax * 0.55 };
  }
  return null;
}

/**
 * Ren geyiği (destansı): burnun üstünde, kabinin ön camının önünde iki dallı boynuz; dal uçlarında kırmızı fiyonklu küçük altın
 * çanlar; burnun ucunda yanıp sönen kırmızı top ve halesi (gece lambası uzaktan görünür). Boynuz yeri kesitlerle yoklanır: cama,
 * gövdeye ve pervane düzlemine değmeyen, ön cama en yakın yer; sığmazsa boynuz küçülür. Deri koşum yok (kullanıcı kararı).
 */
function reindeer(kind: string, detail: number, sv: Survey, sl: Slices, full: Slices, set: DecoSet, fine: boolean): void {
  const sh = modelShape(kind, detail);
  const spec = specOf(kind);
  const prop = spec?.engine.kind !== 'jet' ? sh.props.find((p) => Math.abs(p.x) < 0.3) : undefined;
  // Pervane göbeği gövdenin kutusunun önünde olabilir (küçük parça): tarama pervane düzleminin 1,2 m önünden başlar
  const tip = prop ? noseTip(full, sv, prop.y, 0.45, Math.max(sv.bb.max.z, prop.z + 1.2)) : noseTip(sl, sv, null);
  if (!tip) return;
  // Kırmızı burun (pervaneli uçakta pervane göbeğinin ucunda)
  const noseR = Math.min(0.25, Math.max(0.16, sv.len * 0.022));
  const R = tip.hollow ? Math.min(noseR, tip.r * 0.62) : noseR;
  const nc = V(0, tip.y, tip.z + (tip.hollow ? R * 0.15 : R * 0.35));
  set.meshes.push({ geo: tag('geyik-burun', clean(new THREE.SphereGeometry(R, fine ? 28 : 14, fine ? 20 : 10).translate(nc.x, nc.y, nc.z))), mat: MAT.nose });
  set.meshes.push({ geo: clean(new THREE.SphereGeometry(R * 1.55, fine ? 20 : 12, fine ? 14 : 8).translate(nc.x, nc.y, nc.z)), mat: MAT.halo });
  // Gece lambası: küçük çekirdek (lambanın beyaz ışıyan ortası burnu kaplamasın), kızıl halesi uzaktan görünür
  set.lamps.push({ p: nc.clone().add(V(0, R * 0.2, R * 0.75)), color: 0xff2410, r: R * 0.32, px: 2.2, blink: 0, phase: 0 });
  set.glow.push({ p: nc.clone().add(V(0, 0, R * 1.2)), color: 0xff2a14, k: 1 });
  set.info.burunZ = Math.round(nc.z * 100) / 100;
  set.info.burunR = Math.round(R * 100) / 100;
  // Boynuzlar: kabinin ön camıyla burun arasında, ön cama yakın
  const zw = sv.glassFront ?? tip.z - sv.len * 0.3;
  const zFront = prop ? Math.min(prop.z - 0.3, tip.z - 0.3) : tip.z - 0.3;
  let H = Math.min(1.3, Math.max(0.85, sv.len * 0.11));
  for (let attempt = 0; attempt < 5; attempt++, H *= 0.88) {
    // Kısa burunda son denemelerde geri yatan dal ön camın üstüne taşabilir (yine de cama değmez)
    const strict = attempt < 3;
    const ant = antlerGeo(H, fine);
    const reach = Math.max(...ant.probe.map((q) => q.p.z + q.r));
    const back = Math.min(...ant.probe.map((q) => q.p.z - q.r));
    const zLo = zw + 0.08;
    const zHi = zFront - reach;
    if (zHi < zLo) continue;
    const pref = zLo + (zHi - zLo) * 0.4;
    const cands: number[] = [];
    for (let z = zLo; z <= zHi + 1e-6; z += 0.04) cands.push(z);
    cands.sort((a, b) => Math.abs(a - pref) - Math.abs(b - pref));
    for (const zb of cands) {
      const yTop = sl.edgeY(0, zb, 0.05, true);
      if (yTop === null) continue;
      const c = sl.cut(zb);
      let hw = 0;
      for (let k = 0; k < c.length; k += 2) if (c[k + 1] > yTop - 0.3 && Math.abs(c[k]) < 1.2) hw = Math.max(hw, Math.abs(c[k]));
      // Dip: sırtın iki yanında; ortası kabarık burunda (La-5FN'in hava girişi) daha dışta
      let xb = 0;
      let yb: number | null = null;
      for (const xf of [0.5, 0.62, 0.75]) {
        const x = Math.min(0.42, Math.max(0.1, hw * xf));
        const y = sl.edgeY(x, zb, 0.03, true);
        if (y === null || yTop - y > 0.3) continue;
        // Dallar hiçbir yüzeye (gövde, cam, anten, namlu) değmesin; geri yatan dal ön camın üstüne taşmasın
        if (strict && sv.glassAt(zb + back - 0.05, x + 0.6)) continue;
        if (ant.probe.some((q) => full.near(x + q.p.x, y - 0.015 + q.p.y, zb + q.p.z, q.r))) continue;
        xb = x;
        yb = y;
        break;
      }
      if (yb === null) continue;
      const base = V(xb, yb - 0.015, zb);
      const left = ant.geo.clone().translate(base.x, base.y, base.z);
      const right = mirrorX(ant.geo).translate(-base.x, base.y, base.z);
      set.meshes.push({ geo: tag('geyik-boynuz', merge([left, right])!), mat: MAT.antler });
      // Çanlar: dal uçlarında, kırmızı fiyonkla
      const hb = Math.min(0.11, Math.max(0.065, H * 0.17));
      const gold: Geo[] = [];
      const bows: Geo[] = [];
      for (const s of [1, -1]) {
        for (const hp of ant.hang) {
          const top = V(s * (base.x + hp.x), base.y + hp.y, base.z + hp.z);
          const drop = hb * 0.35;
          const bc = top.clone().add(V(0, -drop - hb * 0.55, 0));
          if (full.near(bc.x, bc.y, bc.z, hb * 0.7)) continue;
          gold.push(tag('geyik-can', bellGeo(hb, fine).translate(top.x, top.y - drop, top.z)));
          gold.push(paint(clean(new THREE.CylinderGeometry(hb * 0.025, hb * 0.025, drop, 3).translate(top.x, top.y - drop / 2, top.z)), 0xc9a03a));
          bows.push(bowGeo(hb * 0.55, 0xc8141e, fine).rotateY(s * Math.PI / 2).translate(top.x + s * hb * 0.08, top.y + hb * 0.02, top.z));
        }
      }
      if (gold.length) set.meshes.push({ geo: merge(gold)!, mat: MAT.gold });
      if (bows.length) set.meshes.push({ geo: merge(bows)!, mat: MAT.lacquer });
      set.info.boynuzZ = Math.round(zb * 100) / 100;
      set.info.boynuzH = Math.round(H * 100) / 100;
      set.info.can = gold.length / 2;
      return;
    }
  }
  set.info.boynuzYok = 1;
}

// ------------------------------------------------------------------ Noel Baba'nın kızağı

/**
 * Kızağın yeri: gövdenin sırtında, kanadın ortasına en yakın uygun aralık. Uygun değil: cam (kabin, astrodom, taret kubbesi; kızağın
 * eninin 35 cm ötesine kadar), sırt taretinin ve sırttaki silahın dönüş alanı (namlu boyu ve payı: 2,5 m), dikey kuyruk ve kuyruk
 * yüzeyleri, anten direği gibi sivri çıkıntılar, kayakların altında gövde kalmayan dar yer, kayak çizgisinden 28 cm'den çok sarkan
 * eğri sırt. Sığmazsa kızak küçülür (en çok %40). Uçağın altına hiçbir şey konmaz: bomba bölmesi, alt taretler, iniş takımı ve
 * park serbest kalır.
 */
function placeSleigh(spec: AircraftSpec | undefined, sv: Survey, sl: Slices, glass: Slices | null, full: Slices): { zc: number; y0: number; slope: number; k: number; c: number } | null {
  const dz = 0.1;
  const z0 = Math.max(sv.tailFront, sv.finRoot ?? -Infinity) + 0.35;
  const z1 = sv.bb.max.z - 0.4;
  const n = Math.floor((z1 - z0) / dz) + 1;
  if (n < 20) return null;
  const top = new Float32Array(n);
  for (let i = 0; i < n; i++) top[i] = sl.edgeY(0, z0 + i * dz, 0.06, true) ?? NaN;
  // Sırtın düzgün çizgisi: ±0,5 m ortanca (anten direği, kubbe sayılmaz)
  const ref = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const w: number[] = [];
    for (let j = Math.max(0, i - 5); j <= Math.min(n - 1, i + 5); j++) if (!Number.isNaN(top[j])) w.push(top[j]);
    w.sort((a, b) => a - b);
    ref[i] = w.length ? w[w.length >> 1] : NaN;
  }
  const blocked = new Uint8Array(n);
  // İkinci arama için: dar açılı silahın atış alanı sayılmaz, yalnız yuvası (bkz. aşağıda geçişler)
  const loose = new Uint8Array(n);
  const block = (za: number, zb: number, why = 1, both = true) => {
    for (let i = Math.max(0, Math.ceil((za - z0) / dz)); i <= Math.min(n - 1, Math.floor((zb - z0) / dz)); i++) {
      blocked[i] = blocked[i] || why;
      if (both) loose[i] = loose[i] || why;
    }
  };
  for (let i = 0; i < n; i++) {
    const z = z0 + i * dz;
    if (Number.isNaN(top[i]) || Number.isNaN(ref[i])) blocked[i] = loose[i] = 1;
    else if (top[i] - ref[i] > 0.1) block(z - 0.3, z + 0.3, 2);
  }
  // Sırttaki taretler ve silahlar. Dönen taret: namluların döndüğü daire (1,35 m) boş kalır. Dar açılı silah (B-17'nin telsizci
  // silahı): yuvası ve baktığı yönde, en düşük ateş açısındaki çizgi kızağın tepesini (sırttan ~1,6 m) aşana dek.
  for (const t of spec?.turrets ?? []) {
    const [tx, ty, tz] = t.offset;
    if (Math.abs(tx) > 1.2) continue;
    const i = Math.round((tz - z0) / dz);
    const yr = i >= 0 && i < n && !Number.isNaN(ref[i]) ? ref[i] : sv.bb.max.y;
    if (ty < yr - 0.8) continue;
    if (t.yawHalf >= 150) {
      block(tz - 1.35, tz + 1.35, 3);
      continue;
    }
    const reach = Math.min(4.5, Math.max(1.35, 1.6 / Math.tan((Math.max(5, t.pitchMin) * Math.PI) / 180)));
    block(tz - 0.4, tz + 0.4, 3);
    if (Math.cos((t.yaw * Math.PI) / 180) < 0) block(tz - reach, tz + 0.4, 3, false);
    else block(tz - 0.4, tz + reach, 3, false);
  }
  // Camın eksenden en yakın üst noktası (|x|): kızağın eni bunun 35 cm içinde kalmalı
  const gx = new Float32Array(n).fill(Infinity);
  if (glass) {
    for (let i = 0; i < n; i++) {
      if (Number.isNaN(ref[i])) continue;
      for (const d of [-0.05, 0.05]) {
        const c = glass.cut(z0 + i * dz + d);
        for (let k = 0; k < c.length; k += 2) if (c[k + 1] > ref[i] - 0.5) gx[i] = Math.min(gx[i], Math.abs(c[k]));
      }
    }
  }
  if (sleighDebug) Object.assign(sleighDebug, { z0, dz, top: [...top], ref: [...ref], blocked: [...blocked], gx: [...gx], finRoot: sv.finRoot, tailFront: sv.tailFront, rootLE: sv.rootLE, rootTE: sv.rootTE });
  const pref = (sv.rootLE + sv.rootTE) / 2;
  const k0 = Math.min(1.5, Math.max(0.95, sv.len / 19));
  if (sleighDebug) {
    const xr = SLEIGH.runnerX * k0;
    sleighDebug.side = Array.from({ length: n }, (_, i) => {
      const yl = sl.edgeY(xr, z0 + i * dz, 0.04, true);
      const yr = sl.edgeY(-xr, z0 + i * dz, 0.04, true);
      return yl === null || yr === null ? null : Math.round((Math.min(yl, yr) - ref[i]) * 100) / 100;
    });
  }
  // Denenecek boylar: önce büyük kızak; dar aralıkta boyu biraz kısalır (c: boyuna sıkıştırma, en çok %24), en son küçülür
  const tries: [number, number][] = [];
  for (const f of [1, 0.9, 0.8, 0.7, 0.6, 0.5]) for (const c of [1, 0.88, 0.76]) tries.push([f, c]);
  tries.sort((a, b) => b[0] * (0.55 + 0.45 * b[1]) - a[0] * (0.55 + 0.45 * a[1]));
  // Puan: boy, eksi kanadın ortasından uzaklık (uçak boyunun oranıyla); her boyda kanada en yakın uygun yer
  let best: { zc: number; y0: number; slope: number; k: number; c: number } | null = null;
  let bestScore = -Infinity;
  const why: Record<string, number> = { blk: 0, kayak: 0, egri: 0, hacim: 0 };
  const M = new THREE.Matrix4();
  const q = new THREE.Vector3();
  // İki geçiş. İlki yukarıdaki kurallarla; yeri bulunan uçak orada kalır. Bulunamazsa (B-17E: kanat üstü kısa ve anten teli alçak,
  // telsiz odasının arkası telsizci silahının alanı) ikincisinde dar açılı silahın atış alanı sayılmaz (yuvası ve namlusu yine boş
  // kalır) ve yayvan sırtta taban açıklığı 0,36 k'ye kadar kabul edilir (kayaklar sırtın hemen altına basar, ayaklar yine kısa).
  for (const pass of [0, 1]) {
    const blk = pass ? loose : blocked;
    const lim = pass ? 0.36 : 0.3;
    for (const [f, c] of tries) {
      const size = f * (0.55 + 0.45 * c);
      if (size <= bestScore) break;
      const k = k0 * f;
      const half = (SLEIGH.width / 2) * k;
      const xr = SLEIGH.runnerX * k;
      const zf = SLEIGH.front * k * c;
      const zb = SLEIGH.back * k * c;
      const cands: number[] = [];
      for (let i = 0; i < n; i++) cands.push(z0 + i * dz);
      cands.sort((a, b) => Math.abs(a - pref) - Math.abs(b - pref));
      for (const zc of cands) {
        const ia = Math.floor((zc + zb - 0.15 - z0) / dz);
        const ib = Math.ceil((zc + zf + 0.15 - z0) / dz);
        if (ia < 0 || ib >= n) continue;
        let ok = true;
        for (let i = ia; i <= ib && ok; i++) if (blk[i] || gx[i] < half + 0.35) ok = false;
        if (!ok) {
          why.blk++;
          continue;
        }
        // Kızağın altı: taban (y = 0,34, eni boyunca) sırtın, kayaklar (y = 0,02) yanlardaki gövdenin üstünde kalır. Yuvarlak sırtta
        // taban sırta oturur, kayaklar yanlarda kısa ayaklarla gövdeye iner; geniş sırtta kayaklar gövdeye basar. pts: kızağın
        // dibinin olması gereken en düşük yer; side: kayakların altındaki gövde.
        const pts: [number, number][] = [];
        const side: [number, number][] = [];
        const floorGap: [number, number][] = [];
        for (let z = zc + zb; z <= zc + zf + 1e-6 && ok; z += 0.1) {
          const i = Math.round((z - z0) / dz);
          const u = (z - zc) / (k * c);
          const yl = sl.edgeY(xr, z, 0.04, true);
          const yr = sl.edgeY(-xr, z, 0.04, true);
          if (yl === null || yr === null || yl < ref[i] - 1.1 || yr < ref[i] - 1.1) {
            ok = false;
            break;
          }
          const ys = Math.max(yl, yr);
          let need = u <= 1.62 ? ys + 0.022 * k : -Infinity;
          if (u >= -1.62 && u <= 1.1) {
            need = Math.max(need, top[i] - 0.34 * k + 0.015);
            floorGap.push([z - zc, top[i]]);
          }
          if (need > -Infinity) pts.push([z - zc, need]);
          side.push([z - zc, ys]);
        }
        if (!ok || pts.length < 6) {
          why.kayak++;
          continue;
        }
        // Kızağın dip çizgisi: en küçük kareler, sonra en yüksek gereğe değecek kadar yukarı
        let sx = 0;
        let sy = 0;
        let sxx = 0;
        let sxy = 0;
        for (const [x, y] of pts) {
          sx += x;
          sy += y;
          sxx += x * x;
          sxy += x * y;
        }
        const m = pts.length;
        const slope = Math.max(-0.12, Math.min(0.12, (m * sxy - sx * sy) / Math.max(1e-9, m * sxx - sx * sx)));
        let y0 = (sy - slope * sx) / m;
        let lift = -Infinity;
        for (const [x, y] of pts) lift = Math.max(lift, y - (y0 + slope * x));
        y0 += lift;
        // Ayaklar (kayaktan gövdeye) ve taban ile sırt arası çok açılmasın: kızak gövdeye oturmuş görünsün
        let gap = 0;
        for (const fz of [-1.25, -0.25, 0.75]) {
          const x = fz * k * c;
          let ys = -Infinity;
          for (const [sx_, y] of side) if (Math.abs(sx_ - x) < 0.06) ys = Math.max(ys, y);
          if (ys > -Infinity) gap = Math.max(gap, y0 + slope * x - ys);
        }
        let lift2 = 0;
        for (const [x, y] of floorGap) lift2 = Math.max(lift2, y0 + slope * x + 0.34 * k - y);
        if (gap > 0.3 * k || lift2 > lim * k) {
          why.egri++;
          continue;
        }
        // Kızağın hacmi uçağın hiçbir yüzeyine (anten teli, namlu, taret kubbesi, kuyruk) değmesin
        M.makeRotationX(-Math.atan(slope)).scale(V(k, k, k * c)).setPosition(0, y0, zc);
        if (SLEIGH_PROBES.some(([px, py, pz, r]) => (q.set(px, py, pz).applyMatrix4(M), full.near(q.x, q.y, q.z, r * k)))) {
          why.hacim++;
          continue;
        }
        const score = size - (0.8 * Math.abs(zc - pref)) / sv.len;
        if (score > bestScore) {
          bestScore = score;
          best = { zc, y0, slope, k, c };
        }
        break;
      }
    }
    if (best) break;
  }
  if (sleighDebug) sleighDebug.why = why;
  return best;
}

/** Deneme betikleri için: kızak yerleşiminin dökümü (sırt çizgisi, engeller). */
let sleighDebug: Record<string, unknown> | null = null;

export function festiveSleighDebug(kind: string, detail = 1): Record<string, unknown> {
  sleighDebug = {};
  try {
    const sv = survey(kind, detail);
    const sh = modelShape(kind, detail);
    const glass = sh.glassGeos.length ? new Slices(sh.glassGeos, sh.bb.min.z - 1, sh.bb.max.z + 1) : null;
    const at = placeSleigh(specOf(kind), sv, slicesOf(kind, detail), glass, fullSlicesOf(kind, detail));
    return { ...sleighDebug, at };
  } finally {
    sleighDebug = null;
  }
}

/**
 * Noel Baba'nın kızağı (efsanevi, büyük bombardıman uçağı): sırtta kızak (festiveGeo.ts `sleighGeo`), kayakların altında gövdeye
 * inen pirinç ayaklar, fenerlerde gece lambası; hücum kenarındaki sıcak ışıklar buildDeco'da.
 */
function sleigh(kind: string, sv: Survey, sl: Slices, glass: Slices | null, full: Slices, set: DecoSet, fine: boolean, skin: SkinDef, rand: () => number): void {
  const at = placeSleigh(specOf(kind), sv, sl, glass, full);
  if (!at) {
    set.info.kizakYok = 1;
    return;
  }
  const { zc, y0, slope, k, c } = at;
  const sp = sleighGeo(fine, skin.balls, rand);
  const M = new THREE.Matrix4().makeRotationX(-Math.atan(slope)).scale(V(k, k, k * c)).setPosition(0, y0, zc);
  const tf = (list: Geo[]) => list.map((g) => g.applyMatrix4(M));
  const gold = tf(sp.gold);
  // Ayaklar: kayaktan gövdenin yüzüne (kayak çizgisi sırtın en yüksek yerine değer, başka yerde arada boşluk kalır)
  for (const fz of sp.feet) {
    for (const s of [1, -1]) {
      const p = V(s * SLEIGH.runnerX, 0, fz).applyMatrix4(M);
      const ys = sl.edgeY(p.x, p.z, 0.04, true);
      if (ys === null) continue;
      const h = p.y - ys + 0.05;
      gold.push(paint(clean(new THREE.BoxGeometry(0.09 * k, h, 0.18 * k).translate(p.x, ys - 0.03 + h / 2, p.z)), 0xb08530));
    }
  }
  set.meshes.push({ geo: tag('kizak-govde', merge(tf(sp.lacquer))!), mat: MAT.lacquer });
  set.meshes.push({ geo: tag('kizak-altin', merge(gold)!), mat: MAT.gold });
  set.meshes.push({ geo: tag('kizak-kumas', merge(tf(sp.matte))!), mat: MAT.matte });
  set.meshes.push({ geo: merge(tf(sp.glass))!, mat: MAT.lantern });
  for (const l of sp.lanterns) {
    const p = l.applyMatrix4(M);
    set.lamps.push({ p, color: 0xffb35a, r: 0.16 * k, px: 2.2, blink: 0, phase: 0 });
    set.glow.push({ p, color: 0xffb060, k: 0.8 });
  }
  set.info.kizakZ = Math.round(zc * 100) / 100;
  set.info.kizakK = Math.round(k * 100) / 100;
  set.info.kizakBoy = Math.round(c * 100) / 100;
  set.info.kizakEgim = Math.round(slope * 1000) / 1000;
}

/**
 * Topun asılacağı yer: kanadın (altında nasel varsa onun) en alt yüzeyinden iplikle; top başka yüzeye değmez. Değerse açıklık
 * boyunca biraz dışa ya da içe kayar, yer yoksa top yok (eskiden jetin ve ikiz motorlunun naseline gömülüyordu).
 */
function hangAt(sl: Slices, x: number, z: number, thread: number, r: number, span: number): { top: THREE.Vector3; c: THREE.Vector3 } | null {
  const sx = Math.sign(x) || 1;
  for (const d of [0, 0.03, -0.03, 0.06, -0.06, 0.1, -0.1]) {
    const xx = x + sx * d * span * 0.5;
    const y = sl.edgeY(xx, z, 0.03, false);
    if (y === null) continue;
    const top = V(xx, y, z);
    const c = V(xx, y - thread - r * 1.05, z);
    if (!sl.near(c.x, c.y, c.z, r * 1.1)) return { top, c };
  }
  return null;
}

/** Noktalar boyunca şerit (her noktada genişlik yönü verilir): iki yüzlü malzemeyle çizilir. */
function strip(pts: THREE.Vector3[], across: (i: number) => THREE.Vector3, width: (i: number) => number, color: number): Geo {
  const pos: number[] = [];
  const side = pts.map((p, i) => {
    const d = across(i).clone().normalize().multiplyScalar(width(i) / 2);
    return [p.clone().sub(d), p.clone().add(d)];
  });
  for (let i = 0; i < pts.length - 1; i++) {
    const [a, b] = side[i];
    const [c, e] = side[i + 1];
    pos.push(a.x, a.y, a.z, b.x, b.y, b.z, e.x, e.y, e.z, a.x, a.y, a.z, e.x, e.y, e.z, c.x, c.y, c.z);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return paint(g, color);
}

/**
 * Hediye kurdelesi: gövdenin (çift kirişte iki kirişin) kanat gerisindeki, yer yoksa kabinle kanat arasındaki kesitine sarılı saten bant, iki kenarında ince şerit,
 * sırtta iki halkalı fiyonk ve düğüm, düğümden arkaya rüzgârda dalgalanan iki uç. Bant kesitin gerçek dış zarfına sarılır (bandın
 * önü ve arkası kendi kesitinde: daralan gövdede koni gibi); fiyonk ve uçlar gövdenin üstünde kalır.
 */
function ribbonParts(sv: Survey, pr: Slices, [main, edge]: [number, number], fine: boolean, rand: () => number): Geo[] {
  const out: Geo[] = [];
  const step = fine ? 1 : 2;
  for (const sec of sv.wrap) {
    if (sec.length < 3) continue;
    const s = sec[Math.min(sec.length - 1, Math.round((sec.length - 1) * 0.3))];
    const boom = s.xc > 0.3;
    const size = Math.max(s.a, s.b);
    const W = Math.min(0.75, Math.max(0.14, size * 0.42));
    const off = Math.max(0.012, size * 0.025);
    const zs = [s.z - W / 2, s.z, s.z + W / 2];
    const rings = zs.map((z) => hullRing(pr, s.xc, s.yc, z, size * 1.7 + 0.15, ellipseR(s.a, s.b)));
    /** i. açıda z'deki zarf (üç halka arasında doğrusal). */
    const rad = (i: number, z: number) => {
      const t = Math.min(2, Math.max(0, ((z - zs[0]) / (zs[2] - zs[0])) * 2));
      const k = Math.min(1, Math.floor(t));
      const f = t - k;
      return rings[k][i % NR] * (1 - f) + rings[k + 1][i % NR] * f;
    };
    const radMax = (th: number) => Math.max(ringAt(rings[0], th), ringAt(rings[1], th), ringAt(rings[2], th));
    const parts: Geo[] = [];
    /** zl boyunca halkadan halkaya kuşak (zarfın o kadar dışında). */
    const belt = (zl: number[], o: number, color: number): Geo => {
      const pos: number[] = [];
      const P = (i: number, z: number) => {
        const th = (i / NR) * Math.PI * 2;
        const r = rad(i, z) + o;
        return [s.xc + Math.cos(th) * r, s.yc + Math.sin(th) * r, z];
      };
      for (let k = 0; k < zl.length - 1; k++) {
        for (let i = 0; i < NR; i += step) {
          const a = P(i, zl[k]);
          const b = P(i + step, zl[k]);
          const c = P(i, zl[k + 1]);
          const d = P(i + step, zl[k + 1]);
          pos.push(...a, ...b, ...d, ...a, ...d, ...c);
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.computeVertexNormals();
      return paint(g, color);
    };
    // Bant ve iki kenarındaki şerit (bandın biraz dışında)
    parts.push(tag('kurdele-bant', belt(zs, off, main)));
    for (const e of [1, -1]) {
      const zc = s.z + e * W * 0.4;
      parts.push(tag('kurdele-bant', belt([zc - W * 0.055, zc + W * 0.055], off * 1.6, edge)));
    }
    /** Nokta kesitin içine düşerse zarfın clear kadar dışına itilir. */
    const lift = (p: THREE.Vector3, clear: number) => {
      const dx = p.x - s.xc;
      const dy = p.y - s.yc;
      const rr = Math.hypot(dx, dy);
      const need = radMax(Math.atan2(dy, dx)) + clear;
      if (rr > 1e-6 && rr < need) {
        p.x = s.xc + (dx / rr) * need;
        p.y = s.yc + (dy / rr) * need;
      }
      return p;
    };
    // Fiyonk: sırtta iki halka (yassı, genişliği gövde boyunca) ve düğüm
    const topR = Math.max(rings[0][NR / 4], rings[1][NR / 4], rings[2][NR / 4]);
    const top = V(s.xc, s.yc + topR + off * 2, s.z);
    const R = W * 1.05;
    const m = fine ? 22 : 12;
    const along = () => V(0, 0, 1);
    for (const sd of [1, -1]) {
      const tilt = sd * 0.42;
      const pts = Array.from({ length: m + 1 }, (_, i) => {
        const ph = (i / m) * Math.PI * 2;
        // Damla biçimi: düğümden çıkıp yana ve yukarı açılan halka
        const x = (Math.sin(ph / 2) ** 2) * R * 1.35;
        const y = Math.sin(ph) * R * 0.42;
        return lift(V(top.x + sd * (x * Math.cos(tilt) - y * Math.sin(tilt) * sd), top.y + R * 0.12 + x * Math.sin(Math.abs(tilt)) + y * Math.cos(tilt), top.z), off * 2);
      });
      parts.push(tag('kurdele-fiyonk', strip(pts, along, (i) => W * (0.75 + 0.2 * Math.sin((i / m) * Math.PI)), main)));
    }
    const knot = new THREE.SphereGeometry(W * 0.22, fine ? 10 : 6, fine ? 8 : 4).scale(1, 0.8, 1.3).translate(top.x, top.y + W * 0.17, top.z);
    parts.push(tag('kurdele-fiyonk', paint(clean(knot), main)));
    // Uçlar: düğümden arkaya ve yana, dalgalı; genişlik yönü yataya yakın. Şeridin iki kenarı da altındaki yüzeyin üstünde kalır
    // (eskiden uçlar gövdenin yan yüzüne gömülüyordu).
    const tail = W * (2.2 + rand() * 0.6);
    for (const sd of [1, -1]) {
      const k = fine ? 14 : 8;
      const across = V(1, sd * 0.35, 0).normalize();
      const pts = Array.from({ length: k + 1 }, (_, i) => {
        const t = i / k;
        const p = V(top.x + sd * (W * 0.15 + t * W * 0.55), top.y + R * 0.05 - t * W * 0.35 + Math.sin(t * Math.PI * 2.2 + sd) * W * 0.12, top.z - t * tail);
        const half = W * 0.31 * (i === k ? 0.35 : 1);
        let need = 0;
        for (const e of [1, -1]) {
          const ex = p.x + across.x * half * e;
          const ey = p.y + across.y * half * e;
          const h = pr.edgeY(ex, p.z, 0.03, true);
          if (h !== null && h < top.y + size * 0.6) need = Math.max(need, h + off * 2 - ey);
        }
        if (need > 0) p.y += Math.min(need, size * 0.6);
        return p;
      });
      parts.push(tag('kurdele-uc', strip(pts, () => across, (i) => W * 0.62 * (i === k ? 0.35 : 1), main)));
    }
    out.push(...parts);
    // Öbür kiriş: aynası
    if (boom) for (const g of parts) out.push(g.clone().scale(-1, 1, 1));
  }
  return out;
}

/** Sim: yıldız kesitli, boyunca burulan şerit (yüzeyleri ışığı kırar). */
function tinselGeo(path: THREE.Vector3[], r: number, fine: boolean): Geo {
  const curve = new THREE.CatmullRomCurve3(path, false, 'centripetal');
  const n = path.length * 2;
  const frames = curve.computeFrenetFrames(n, false);
  const spikes = fine ? 7 : 5;
  const ring = spikes * 2;
  const pos: number[] = [];
  const ringAt: THREE.Vector3[][] = [];
  for (let i = 0; i <= n; i++) {
    const c = curve.getPointAt(i / n);
    const nn = frames.normals[i];
    const bn = frames.binormals[i];
    const twist = i * 0.55;
    const row: THREE.Vector3[] = [];
    for (let j = 0; j < ring; j++) {
      const a = (j / ring) * Math.PI * 2 + twist;
      const rr = j % 2 ? r * 0.42 : r;
      row.push(c.clone().addScaledVector(nn, Math.cos(a) * rr).addScaledVector(bn, Math.sin(a) * rr));
    }
    ringAt.push(row);
  }
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < ring; j++) {
      const a = ringAt[i][j];
      const b = ringAt[i][(j + 1) % ring];
      const c = ringAt[i + 1][j];
      const d = ringAt[i + 1][(j + 1) % ring];
      pos.push(a.x, a.y, a.z, c.x, c.y, c.z, b.x, b.y, b.z, b.x, b.y, b.z, c.x, c.y, c.z, d.x, d.y, d.z);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}

/** Çelenk: gür yapraklı halka, kırmızı fiyonk ve kırmızı meyveler; düzlemi gövdenin yan yüzü (s: +1 sol, −1 sağ). */
function wreathParts(w: Wreath, s: number, fine: boolean, rand: () => number): Geo[] {
  const out: Geo[] = [];
  const R = w.r;
  const tube = R * 0.3;
  const ring = new THREE.TorusGeometry(R, tube, fine ? 7 : 5, fine ? 30 : 16);
  // Gürlük: yüzey normali boyunca düzensiz kabarma, iki ton yeşil
  const pos = ring.getAttribute('position');
  const nor = ring.getAttribute('normal');
  const col = new Float32Array(pos.count * 3);
  const dark = new THREE.Color(0x1b4d26);
  const light = new THREE.Color(0x3b8a46);
  const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const k = Math.sin(pos.getX(i) * 41.3 + pos.getY(i) * 17.9) * 0.5 + Math.sin(pos.getY(i) * 63.1 - pos.getX(i) * 23.7) * 0.5;
    const d = tube * 0.32 * k;
    pos.setXYZ(i, pos.getX(i) + nor.getX(i) * d, pos.getY(i) + nor.getY(i) * d, pos.getZ(i) + nor.getZ(i) * d);
    c.copy(dark).lerp(light, 0.5 + 0.5 * k);
    col[i * 3] = c.r;
    col[i * 3 + 1] = c.g;
    col[i * 3 + 2] = c.b;
  }
  ring.setAttribute('color', new THREE.BufferAttribute(col, 3));
  ring.computeVertexNormals();
  out.push(clean(ring));
  // Fiyonk: altta iki ilmek, iki uç ve düğüm
  const red = 0xc4141d;
  for (const side of [-1, 1]) {
    const loop = new THREE.TorusGeometry(R * 0.32, R * 0.08, 4, fine ? 12 : 8).scale(1, 0.62, 0.5).rotateZ(side * 0.45).translate(side * R * 0.3, -R * 0.98, tube * 0.6);
    out.push(paint(clean(loop), red));
    const tail = new THREE.BoxGeometry(R * 0.14, R * 0.6, R * 0.04).rotateZ(side * 0.32).translate(side * R * 0.2, -R * 1.42, tube * 0.6);
    out.push(paint(clean(tail), red));
  }
  out.push(paint(clean(new THREE.SphereGeometry(R * 0.12, 6, 4).translate(0, -R * 0.98, tube * 0.75)), 0xa80f17));
  // Meyveler: üst solda üç-dört tane
  for (let i = 0; i < 4; i++) {
    const a = Math.PI * 0.62 + (rand() - 0.5) * 0.5;
    const rr = R + (rand() - 0.5) * tube * 0.8;
    out.push(paint(clean(new THREE.SphereGeometry(R * 0.07, 6, 4).translate(Math.cos(a) * rr, Math.sin(a) * rr, tube * 0.85)), 0xd0101a));
  }
  // Halka düzlemi xy, normali +z: gövdenin yan yüzüne (eğimiyle) çevir, yere oturt; öbür yan aynası (halkanın x'i arkaya bakar)
  const n = V(w.n.x * s, w.n.y, w.n.z);
  const u = V(0, 1, 0).addScaledVector(n, -n.y).normalize();
  const v = new THREE.Vector3().crossVectors(n, u);
  const m = new THREE.Matrix4().makeBasis(v.negate(), u, n).setPosition(w.c.x * s, w.c.y, w.c.z);
  for (const g of out) g.applyMatrix4(m);
  // Yalnız köşe rengi olan parçalar (yeşil halka ve kırmızılar) aynı malzemeyle çizilir
  return out;
}

// ------------------------------------------------------------------ kar örtüsü

const snowCache = { kar: new WeakMap<THREE.Material, THREE.Material>(), kiragi: new WeakMap<THREE.Material, THREE.Material>() };

/** Kaplamanın karlı kopyası: model ekseninde yukarı bakan yüzeyler bembeyaz, kenarı düzensiz (gürültüyle). */
function snowMaterial(base: THREE.Material, kind: 'kar' | 'kiragi'): THREE.Material {
  let m = snowCache[kind].get(base);
  if (m) return m;
  m = base.clone();
  const b = base as THREE.Material & { defines?: Record<string, string> };
  (m as THREE.Material & { defines?: Record<string, string> }).defines = { ...(b.defines ?? {}) };
  m.userData = { ...base.userData, snow: true };
  const prev = base.onBeforeCompile.bind(base);
  m.onBeforeCompile = (shader, r) => {
    prev(shader, r);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSnowN;\nvarying vec3 vSnowP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvSnowN = normal;\nvSnowP = position;');
    const body = /* glsl */ `
          float up = normalize( vSnowN ).y;
          ${kind === 'kar' ? `float nz = snowNoise( vSnowP * 2.3 ) * 0.65 + snowNoise( vSnowP * 7.1 ) * 0.35;
          float snowCover = smoothstep( 0.28, 0.62, up + ( nz - 0.5 ) * 0.55 ) * 0.92;
          diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.93, 0.95, 0.99 ), snowCover );`
          // Kırağı: yanlara da iner, ince ve damarlı; kristal benekleri ışıkta parlar
          : `float nz = snowNoise( vSnowP * 5.0 ) * 0.5 + snowNoise( vSnowP * 17.0 ) * 0.5;
          float frost = smoothstep( -0.25, 0.55, up + ( nz - 0.5 ) * 0.7 );
          float vein = smoothstep( 0.62, 0.8, snowNoise( vSnowP * 31.0 ) );
          float glint = step( 0.965, snowHash( floor( vSnowP * 55.0 ) ) );
          float snowCover = frost * ( 0.42 + 0.3 * vein );
          diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.84, 0.91, 0.99 ), snowCover );
          diffuseColor.rgb += glint * frost * 0.35;`}`;
    const fs = shader.fragmentShader.replace('#include <common>', /* glsl */ `#include <common>
        varying vec3 vSnowN;
        varying vec3 vSnowP;
        float snowHash( vec3 p ) { return fract( sin( dot( p, vec3( 12.9898, 78.233, 37.719 ) ) ) * 43758.5453 ); }
        float snowNoise( vec3 p ) {
          vec3 i = floor( p ); vec3 f = fract( p ); f = f * f * ( 3.0 - 2.0 * f );
          return mix( mix( mix( snowHash( i ), snowHash( i + vec3( 1, 0, 0 ) ), f.x ), mix( snowHash( i + vec3( 0, 1, 0 ) ), snowHash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
                      mix( mix( snowHash( i + vec3( 0, 0, 1 ) ), snowHash( i + vec3( 1, 0, 1 ) ), f.x ), mix( snowHash( i + vec3( 0, 1, 1 ) ), snowHash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z );
        }`);
    // Uçak boyasında kar desenin üstüne (armaları da örter) ve metal değil, mat (skin.ts); öbür malzemelerde renge
    shader.fragmentShader = fs.includes('/* sk:renk */')
      ? fs.replace('/* sk:renk */', `{ ${body}\n skMetal *= 1.0 - snowCover; skRough = mix( skRough, 0.85, snowCover ); }`)
      : fs.replace('#include <color_fragment>', `#include <color_fragment>\n{ ${body} }`);
  };
  const key = base.customProgramCacheKey.bind(base);
  m.customProgramCacheKey = () => `${key()}-${kind}`;
  snowCache[kind].set(base, m);
  return m;
}

// ------------------------------------------------------------------ uçağa takma

export interface FestiveView {
  /** Boya görünümünde boyanın adı ve kaplamayı değiştiren (parçalanan uçakta da kalır); öbürlerinde null. */
  paint: { name: string; of: (m: THREE.Material) => THREE.Material } | null;
  group: THREE.Group;
  /** Modelin ekleminde duran parçalar (boya görünümünün takım kapağındaki numarası). */
  held?: THREE.Object3D[];
  /** Küçük ayrıntılar (uçak ekranda küçülünce gizlenir). */
  fine: THREE.Object3D[];
  /** Gece parıltısı (lambalar; uzakta da görünür). */
  lamps: THREE.Group | null;
  /** Çevresini aydınlatan ışıkların yeri (model ekseninde; önizleme gerçek ışık koyar, oyunda yalnız lamba). */
  glow: FestiveGlow[];
}

/** Süs takımı kurulu mu (tür, görünüm, ampul ayrıntısı ve model ayrıntısı başına bir kez ölçülür ve kurulur). */
export function festiveReady(kind: string, skin: SkinDef, fine: boolean, detail: number): boolean {
  if (skin.paint) return true;
  return decoCache.has(`${kind}|${skin.id}|${fine ? 1 : 0}|${detail}`);
}

function decoOf(kind: string, skin: SkinDef, fine: boolean, detail: number): DecoSet {
  const key = `${kind}|${skin.id}|${fine ? 1 : 0}|${detail}`;
  let d = decoCache.get(key);
  if (!d) {
    d = buildDeco(kind, skin, fine, detail);
    decoCache.set(key, d);
  }
  return d;
}

/**
 * Görünümü modele tak: süsler modelin kökünde, karlı görünümde kaplama karlı kopyasıyla değişir. fine: önizlemedeki ince
 * ampuller (oyunda kaba); detail: modelin ayrıntısı (yerleşim o modelden ölçülür).
 */
export function applyFestive(model: AircraftModel, kind: string, skin: SkinDef, fine: boolean, detail: number): FestiveView {
  if (skin.paint) return applyPaint(model, kind, skin.paint, detail);
  const d = decoOf(kind, skin, fine, detail);
  const group = new THREE.Group();
  group.name = 'yilbasi';
  const fineList: THREE.Object3D[] = [];
  for (const m of d.meshes) {
    let mesh: THREE.Mesh;
    if (m.instanced) {
      const im = new THREE.InstancedMesh(m.geo, m.mat, m.instanced.m.length);
      m.instanced.m.forEach((x, i) => im.setMatrixAt(i, x));
      m.instanced.c.forEach((c, i) => im.setColorAt(i, c));
      im.computeBoundingSphere();
      mesh = im;
    } else mesh = new THREE.Mesh(m.geo, m.mat);
    group.add(mesh);
    fineList.push(mesh);
  }
  model.root.add(group);
  let lamps: THREE.Group | null = null;
  if (d.lamps.length) {
    const ls = new LampSet();
    for (const l of d.lamps) ls.lamp(l.p.x, l.p.y, l.p.z, l.color, l.r, l.px, l.blink, l.phase);
    lamps = new THREE.Group();
    lamps.name = 'yilbasiIsik';
    ls.build(lamps);
    model.root.add(lamps);
  }
  if (d.snow) wearCoat(model, (m) => snowMaterial(m, d.snow!));
  return { paint: null, group, fine: fineList, lamps, glow: d.glow };
}

/** Uçağın kaplaması yerine coat'unki (kar örtülü kopyası ya da başka boya); çıkınca eskisi döner (removeFestive). */
function wearCoat(model: AircraftModel, coat: (m: THREE.Material) => THREE.Material): void {
  model.root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh || Array.isArray(mesh.material) || !isSkinMaterial(mesh.material)) return;
    mesh.userData.preSnow ??= mesh.material;
    mesh.material = coat(mesh.material);
  });
}

/** Kaplamayı boya görünümünün malzemesine çevirir; dokusu yoldaysa uçağın kendi boyası kalır. */
const paintOf = (kind: string, paint: string, detail: number) => (m: THREE.Material): THREE.Material =>
  (isSkinMaterial(m) ? paintMaterial(kind, paint, detail) ?? m : m);

/** Boyanın dokuya girmeyen parçaları (models.ts paintTrim), tür başına bir kez kurulur. joint: bağlı olduğu eklem (yoksa modelin kökü). */
const trims = new Map<string, { geo: THREE.BufferGeometry; mat: THREE.Material; joint?: string }[]>();
function trimOf(kind: string, paint: string): { geo: THREE.BufferGeometry; mat: THREE.Material; joint?: string }[] {
  const key = `${kind}-${paint}`;
  let l = trims.get(key);
  if (!l) {
    l = paintTrim(kind, paint).map((t) => {
      const geo = t.geo.clone();
      geo.deleteAttribute('color');
      const o = t.off ?? 0;
      const c = t.pivot ?? [0, 0, 0];
      const [p, n] = [geo.getAttribute('position'), geo.getAttribute('normal')];
      for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * o - c[0], p.getY(i) + n.getY(i) * o - c[1], p.getZ(i) + n.getZ(i) * o - c[2]);
      return { geo, mat: new THREE.MeshPhongMaterial({ color: t.color, shininess: t.shine, specular: 0x333333 }), joint: t.joint };
    });
    if (l.length) trims.set(key, l);
  }
  return l;
}

/** Boya görünümü (skins.ts 'boya'): süs, ışık ve kar yok, yalnız kaplama değişir. Dokusu inmediyse inince yerinde değişir. */
function applyPaint(model: AircraftModel, kind: string, name: string, detail: number): FestiveView {
  const group = new THREE.Group();
  group.name = 'yilbasi';
  model.root.add(group);
  const held: THREE.Object3D[] = [];
  for (const t of detail ? trimOf(kind, name) : []) {
    const mesh = new THREE.Mesh(t.geo, t.mat);
    const at = t.joint ? model.joints[t.joint] : null;
    (at ?? group).add(mesh);
    if (at) held.push(mesh);
  }
  const v: FestiveView = { paint: { name, of: paintOf(kind, name, detail) }, group, held, fine: [], lamps: null, glow: [] };
  wearCoat(model, v.paint!.of);
  // Grup çıkarıldıysa görünüm değişmiştir (removeFestive)
  if (detail && !requestPaint(kind, name)) void ensurePaint(kind, name).then(() => { if (group.parent === model.root) wearCoat(model, v.paint!.of); });
  return v;
}

/** Görünümü modelden çıkar (kaplama eski hâline döner). */
export function removeFestive(model: AircraftModel, v: FestiveView): void {
  model.root.remove(v.group);
  for (const o of v.held ?? []) o.removeFromParent();
  if (v.lamps) model.root.remove(v.lamps);
  model.root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (mesh.isMesh && mesh.userData.preSnow) {
      mesh.material = mesh.userData.preSnow as THREE.Material;
      delete mesh.userData.preSnow;
    }
  });
}

/**
 * Park eden uçakların görünümü (2026-12-20, kullanıcı: "skinler sadece uçaklar uçuyorken aktif olmamalı her zaman olmalı";
 * structures.ts placeParked): aynı tür ve görünümdeki park uçaklarının her süs parçası tek çizimde, uçak sayısınca örneklenir
 * (parça kendisi örnekliyse uçak × örnek; örnek renkleri yuvaya göre sabit). Gece ampulleri park grubunda tek takım, uçak başına
 * yanıp sönme evresi kayık. Karlı görünümde kaplama karlı kopyasıyla. ms: uçakların park grubundaki matrisleri.
 */
export interface ParkedFestive {
  /** Süs parçaları; sub: parçanın uçak içindeki örnek matrisleri (örneksiz parçada null). */
  parts: { im: THREE.InstancedMesh; sub: THREE.Matrix4[] | null }[];
  /** Gece ampulleri (park grubunun ekseninde). */
  lamps: THREE.Group | null;
  /** Uçağın kaplamasıysa karlı kopyası ya da başka boyası, değilse aynısı. */
  paint: (m: THREE.Material) => THREE.Material;
}

export function parkedFestive(kind: string, skin: SkinDef, detail: number, ms: THREE.Matrix4[]): ParkedFestive {
  // Boya görünümü: doku inince skinStamp artar, uçaklar yeni boyayla yeniden yerleşir (structures.ts)
  if (skin.paint) return { parts: [], lamps: null, paint: paintOf(kind, skin.paint, detail) };
  const d = decoOf(kind, skin, false, detail);
  const parts = d.meshes.map((m) => {
    const sub = m.instanced ? m.instanced.m : null;
    const per = sub ? sub.length : 1;
    const im = new THREE.InstancedMesh(m.geo, m.mat, Math.max(1, ms.length * per));
    if (m.instanced) for (let i = 0; i < ms.length; i++) m.instanced.c.forEach((c, j) => im.setColorAt(i * per + j, c));
    im.name = 'yilbasiPark';
    return { im, sub };
  });
  let lamps: THREE.Group | null = null;
  if (d.lamps.length && ms.length) {
    const ls = new LampSet();
    const p = new THREE.Vector3();
    ms.forEach((m, i) => {
      for (const l of d.lamps) {
        p.copy(l.p).applyMatrix4(m);
        ls.lamp(p.x, p.y, p.z, l.color, l.r, l.px, l.blink, l.blink ? (l.phase + i * 0.37) % 1 : l.phase);
      }
    });
    lamps = new THREE.Group();
    lamps.name = 'yilbasiParkIsik';
    ls.build(lamps);
  }
  const snow = d.snow;
  return { parts, lamps, paint: (m) => (snow && isSkinMaterial(m) ? snowMaterial(m, snow) : m) };
}

/** Ölçüm dökümü (deneme betikleri için): süs sayıları. */
export function festiveStats(kind: string, skin: SkinDef, detail = 1): Record<string, number> {
  const t0 = performance.now();
  const sv = survey(kind, detail);
  const t1 = performance.now();
  const d = decoOf(kind, skin, false, detail);
  const t2 = performance.now();
  const tris = d.meshes.reduce((n, m) => n + ((m.geo.index ? m.geo.index.count : m.geo.getAttribute('position').count) / 3) * (m.instanced ? m.instanced.m.length : 1), 0);
  return {
    kanatHK: sv.wingLE.length, kanatFK: sv.wingTE.length, kuyrukHK: sv.tailLE.length, dikey: sv.fins.length, sirt: sv.spine.length,
    asma: sv.hang.length, gövde: sv.rear.length, celenk: sv.nose ? 1 : 0, lamba: d.lamps.length, ucgen: Math.round(tris),
    olcMs: Math.round((t1 - t0) * 10) / 10, kurMs: Math.round((t2 - t1) * 10) / 10, ...d.info,
  };
}

/** Deneme betikleri için: süsler parça adıyla (önbelleğe girmez). */
export function festivePieces(kind: string, skin: SkinDef, detail = 1): Record<string, Geo[]> {
  collect = new Map();
  try {
    buildDeco(kind, skin, false, detail);
    return Object.fromEntries(collect);
  } finally {
    collect = null;
  }
}

/** Deneme betikleri için: ölçüm sonucu. */
export function festiveSurvey(kind: string, detail = 1): unknown {
  return survey(kind, detail);
}

export type { ModelShape };
