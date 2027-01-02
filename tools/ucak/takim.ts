// İniş takımı denetimi (tools/ucak/takim.mjs bu modülü vite geliştirme sunucusunda, başsız Chrome'da çalıştırır).
// Her uçak modelinde, oyunun yer duruşunda (kuyruk tekerlekliler groundAngle ile burun yukarı, öbürleri düz):
//   - her tekerleğin en alt noktasının yere uzaklığı (cm; + havada, − gömülü), iki yerleşimle: eski yerleşim (2026-12-19'a
//     dek oyunda: gövde ekseni yerden gearHeight kadar yukarıda, sim'in değeri; hangar vitrininde zemin −0,35 yarıçap) ve oyunun
//     şimdiki yerleşimi (groundLift: en alttaki teker yerde; uçuştaki çizim, park, hangar vitrini, mağaza ve kutu açılışı);
//   - bacak ve destek uçlarının gövdeye (kanat, nasel, gövde) uzaklığı (cm; + boşluk, − gömülü), takım kapaklarının üst kenarı;
//   - pervane ucu ve gövdenin yerden yüksekliği; üçgen sayıları.
// Göz denetimi için yan görünüş tabakaları (sheet): tam yan görünüş, ana teker ve kuyruk/burun tekeri yakın plan, ana takım 3/4.

import * as THREE from 'three';
import { buildAircraftModel, doorFixOf, GEAR_EXTRA, gearRecord, groundLift, isSkinMaterial, type AircraftModel, type GearWheel } from '../../src/render/models';
import { SPECS } from '../../src/sim/aircraft/specs';
import { gearHeight, groundAngle } from '../../src/sim/aircraft/flightModel';

const GEAR_JOINTS = new Set(['takimL', 'takimR', 'takimN', 'kapakL', 'kapakR', ...GEAR_EXTRA.map(([n]) => n)]);

export interface Kind { kind: string; ids: string[]; td: boolean; gh: number[]; deg: number[] }

/** Modeli olan bütün uçaklar (model başına bir satır; aynı modeli paylaşan kimlikler birlikte). */
export function kinds(): Kind[] {
  const out = new Map<string, Kind>();
  for (const s of Object.values(SPECS)) {
    let k = out.get(s.model);
    if (!k) out.set(s.model, (k = { kind: s.model, ids: [], td: s.tailDragger, gh: [], deg: [] }));
    k.ids.push(s.id);
    k.gh.push(gearHeight(s));
    k.deg.push(s.tailDragger ? groundAngle(s) : 0);
  }
  return [...out.values()];
}

type Role = 'main' | 'nose' | 'tail';
function roles(ws: GearWheel[]): Role[] {
  const mains = ws.filter((w) => Math.abs(w.x) > 0.45);
  const zm = mains.length ? mains.reduce((a, w) => a + w.z, 0) / mains.length : 0;
  return ws.map((w) => (Math.abs(w.x) > 0.45 ? 'main' : w.z > zm ? 'nose' : 'tail'));
}

/** Ağların üçgenleri tek dizide (model ekseninde; eklemler dinlenme konumunda, dış ve iç grup birbirini götürür). */
function trianglesOf(meshes: THREE.Mesh[]): Float32Array {
  let n = 0;
  for (const m of meshes) {
    const g = m.geometry;
    n += g.index ? g.index.count : g.getAttribute('position').count;
  }
  const T = new Float32Array(n * 3);
  let o = 0;
  for (const m of meshes) {
    const g = m.geometry;
    const p = g.getAttribute('position');
    const cnt = g.index ? g.index.count : p.count;
    for (let i = 0; i < cnt; i++) {
      const k = g.index ? g.index.getX(i) : i;
      T[o++] = p.getX(k);
      T[o++] = p.getY(k);
      T[o++] = p.getZ(k);
    }
  }
  return T;
}

/** (x, z) dikeyinde bütün yüzey kesişimlerinin y'si, sıralı (yakın kopyalar teke iner). */
function column(T: Float32Array, x: number, z: number): number[] {
  const ys: number[] = [];
  for (let i = 0; i < T.length; i += 9) {
    const ax = T[i], ay = T[i + 1], az = T[i + 2], bx = T[i + 3], by = T[i + 4], bz = T[i + 5], cx = T[i + 6], cy = T[i + 7], cz = T[i + 8];
    if (x < Math.min(ax, bx, cx) || x > Math.max(ax, bx, cx) || z < Math.min(az, bz, cz) || z > Math.max(az, bz, cz)) continue;
    const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
    if (Math.abs(d) < 1e-12) continue;
    const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d;
    const l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d;
    const l3 = 1 - l1 - l2;
    if (l1 < -1e-7 || l2 < -1e-7 || l3 < -1e-7) continue;
    ys.push(l1 * ay + l2 * by + l3 * cy);
  }
  ys.sort((a, b) => a - b);
  return ys.filter((y, i) => i === 0 || y - ys[i - 1] > 2e-4);
}

/** Noktanın en yakın yüzeye uzaklığı (üçgenlere en yakın nokta; kutusu en iyiden uzak üçgen atlanır). max'tan uzaksa max. */
function nearest(T: Float32Array, px: number, py: number, pz: number, max = 2): number {
  let best = max * max;
  const v = (i: number, o: THREE.Vector3) => o.set(T[i], T[i + 1], T[i + 2]);
  const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), P = new THREE.Vector3(px, py, pz), Q = new THREE.Vector3();
  const tri = new THREE.Triangle();
  for (let i = 0; i < T.length; i += 9) {
    const r = Math.sqrt(best);
    if (px < Math.min(T[i], T[i + 3], T[i + 6]) - r || px > Math.max(T[i], T[i + 3], T[i + 6]) + r) continue;
    if (py < Math.min(T[i + 1], T[i + 4], T[i + 7]) - r || py > Math.max(T[i + 1], T[i + 4], T[i + 7]) + r) continue;
    if (pz < Math.min(T[i + 2], T[i + 5], T[i + 8]) - r || pz > Math.max(T[i + 2], T[i + 5], T[i + 8]) + r) continue;
    tri.set(v(i, A), v(i + 3, B), v(i + 6, C));
    tri.closestPointToPoint(P, Q);
    const d = Q.distanceToSquared(P);
    if (d < best) best = d;
  }
  return Math.sqrt(best);
}

/**
 * Bağlantı: nokta gövdenin içinde mi (dikeyinde altında yakın bir yüzey ve üstünde yüzey var ya da üstündeki yüzey sayısı tek),
 * değilse en yakın yüzeye (her yönde) uzaklık. gap: + boşluk (m), − içeride (yüzeye uzaklık); out: üst yüzeyin üstünde (m);
 * none: 2 m içinde gövde yok.
 */
export interface Attach { gap: number | null; out?: number; none?: boolean }
function attach(T: Float32Array, x: number, y: number, z: number): Attach {
  const ys = column(T, x, z);
  const above = ys.filter((v) => v >= y);
  const below = ys.filter((v) => v < y);
  const d = nearest(T, x, y, z);
  const yb = below.length ? below[below.length - 1] : null;
  if (above.length && yb !== null && (y - yb <= 1.0 || above.length % 2 === 1)) return { gap: -d };
  if (d >= 1.99) return { gap: null, none: true };
  if (!above.length && yb !== null && y - yb < 0.6 && y - yb > 0.01) return { gap: d, out: y - yb };
  return { gap: d };
}

const tris = (g: THREE.BufferGeometry) => (g.index ? g.index.count : g.getAttribute('position').count) / 3;
function meshesOf(o: THREE.Object3D): THREE.Mesh[] {
  const out: THREE.Mesh[] = [];
  o.traverse((c) => {
    if ((c as THREE.Mesh).isMesh) out.push(c as THREE.Mesh);
  });
  return out;
}

/** Modelin parçaları: gövde (yoklama için), takım (eklemler ve takım ağı), pervaneler. */
function parts(m: AircraftModel) {
  const body = m.base[0];
  // Gövde yoklaması: boyalı yüzeyler ve cam (küçük koyu parçalar, pilot, lambalar köşe renkli ayrıntı ağında: sayılmaz)
  const solidish = (x: THREE.Mesh) => !(x.material as THREE.Material & { vertexColors?: boolean }).vertexColors;
  const frame: THREE.Mesh[] = m.base.filter(solidish);
  const all: THREE.Mesh[] = [...m.base];
  const gear: THREE.Mesh[] = m.gear ? [m.gear as THREE.Mesh] : [];
  const doors: { name: string; mesh: THREE.Mesh }[] = [];
  const props: { pivot: THREE.Vector3; meshes: THREE.Mesh[] }[] = [];
  for (const [name, j] of Object.entries(m.joints)) {
    const ms = meshesOf(j);
    if (name.startsWith('pervane')) props.push({ pivot: j.position.clone(), meshes: ms });
    else if (GEAR_JOINTS.has(name)) {
      gear.push(...ms);
      for (const x of ms) if (isSkinMaterial(x.material as THREE.Material)) doors.push({ name, mesh: x });
    } else {
      all.push(...ms);
      frame.push(...ms.filter(solidish));
    }
  }
  return { body, frame, all, gear, doors, props };
}

export interface WheelRow { role: Role; x: number; y: number; z: number; r: number; game: number; fit: number; hangar: number; roll: number }
export interface PointRow { what: string; x: number; y: number; z: number; a: Attach }
export interface DoorRow { name: string; worst: number | null; attached: number; n: number; none: number }
export interface Row {
  kind: string; ids: string[]; td: boolean; deg: number; gh: number; lift: number | null; lift0: number | null; radius: number;
  wheels: WheelRow[]; points: PointRow[]; doors: DoorRow[];
  propClear: number | null; frameClear: number | null; frameLowAt: [number, number, number]; tris: number; gearTris: number; lodTris: number;
  /** Kapağı kodda gövdeye uzatılan eklemler (Blender modelinde yüklemede aynı kayma). */
  doorFix: string[];
  /** Sonlu olmayan konum ve normal sayıları (sıfır boylu silindir NaN normal verir: B-29 aksı, 2026-12-19). */
  nonFinite: number;
}

/** Modelin bütün ağlarında sonlu olmayan konum ve normal sayısı. */
function nonFiniteOf(root: THREE.Object3D): number {
  let n = 0;
  root.traverse((o) => {
    const g = (o as THREE.Mesh).isMesh ? (o as THREE.Mesh).geometry : null;
    if (!g) return;
    for (const name of ['position', 'normal']) {
      const a = g.getAttribute(name)?.array;
      if (a) for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) n++;
    }
  });
  return n;
}

const DEG = Math.PI / 180;

/** Bir modelin ölçümü. detail 0/1; glb yüklüyse ayrıntılı model Blender geometrisiyle kurulur. */
export function measure(k: Kind, detail: number): Row {
  const deg = k.deg[0];
  const gh = k.gh[0];
  const th = deg * DEG;
  const c = Math.cos(th);
  const s = Math.sin(th);
  const m = buildAircraftModel(k.kind, { gear: true, detail });
  const P = parts(m);
  const rec = gearRecord(k.kind, detail);
  const lift = groundLift(k.kind, th, detail);
  const lift0 = groundLift(k.kind, 0, detail);
  const rl = roles(rec.wheels);
  const yy = (y: number, z: number) => y * c + z * s;
  const wheels: WheelRow[] = rec.wheels.map((w, i) => ({
    role: rl[i], x: w.x, y: w.y, z: w.z, r: w.r,
    // Eski yerleşim: duruşta (kuyruk yerde) gövde ekseni gearHeight yukarıda
    game: gh + yy(w.y, w.z) - w.r,
    // Şimdiki yerleşim (groundLift): en alttaki teker yerde
    fit: lift === null ? NaN : lift + yy(w.y, w.z) - w.r,
    // Eski hangar vitrini: düz, zemin −0,35 yarıçap
    hangar: m.radius * 0.35 + w.y - w.r,
    // Kalkış koşusunda kuyruk kalkmış (burun açısı 0), gövde ekseni yine gearHeight yukarıda
    roll: gh + w.y - w.r,
  }));
  const T = trianglesOf(P.frame);
  const points: PointRow[] = rec.points.map((p) => ({ what: p.what, x: p.x, y: p.y, z: p.z, a: attach(T, p.x, p.y, p.z) }));
  const doors: DoorRow[] = P.doors.map(({ name, mesh }) => {
    const pos = mesh.geometry.getAttribute('position');
    // Kapağın üst kenarı: en üstteki köşenin 3 cm altına dek köşeler (kenar boyunca en çok 12 nokta)
    const vs: THREE.Vector3[] = [];
    for (let i = 0; i < pos.count; i++) vs.push(new THREE.Vector3().fromBufferAttribute(pos, i));
    const ymax = Math.max(...vs.map((v) => v.y));
    const edge = vs.filter((v) => v.y >= ymax - 0.03);
    const step = Math.max(1, Math.floor(edge.length / 12));
    const tops = edge.filter((_, i) => i % step === 0);
    let worst: number | null = null;
    let attached = 0, none = 0;
    for (const v of tops) {
      const a = attach(T, v.x, v.y + 0.002, v.z);
      if (a.none) none++;
      else if (a.gap !== null) {
        if (a.gap <= 0.03) attached++;
        worst = worst === null ? a.gap : Math.max(worst, a.gap);
      } else attached++;
    }
    return { name, worst, attached, n: tops.length, none };
  });
  // Pervane ucu: palaların göbekten en uzak noktası döner; en alt nokta (merkez − R) yer duruşunda
  let propClear: number | null = null;
  const H = lift ?? gh;
  for (const p of P.props) {
    let R = 0;
    for (const x of p.meshes) {
      const q = x.geometry.getAttribute('position');
      for (let i = 0; i < q.count; i++) R = Math.max(R, Math.hypot(q.getX(i) - p.pivot.x, q.getY(i) - p.pivot.y));
    }
    const low = H + yy(p.pivot.y - R, p.pivot.z);
    propClear = propClear === null ? low : Math.min(propClear, low);
  }
  // Gövdenin en alçak noktası (tekerlekler sayılmaz)
  let frameLow = Infinity;
  const lowAt = new THREE.Vector3();
  const inWheel = (x: number, y: number, z: number) => rec.wheels.some((w) => Math.abs(x - w.x) < w.w * 0.75 && Math.hypot(y - w.y, z - w.z) < w.r * 1.02);
  for (const x of P.all) {
    const q = x.geometry.getAttribute('position');
    for (let i = 0; i < q.count; i++) {
      const vx = q.getX(i), vy = q.getY(i), vz = q.getZ(i);
      if (inWheel(vx, vy, vz)) continue;
      const h = yy(vy, vz);
      if (h < frameLow) {
        frameLow = h;
        lowAt.set(vx, vy, vz);
      }
    }
  }
  let total = 0, gearT = 0, lodSave = 0;
  for (const x of meshesOf(m.root)) if (x !== (m.disc as unknown)) total += tris(x.geometry);
  for (const x of P.gear) gearT += tris(x.geometry);
  for (const l of m.lods) lodSave += tris(l.full) - tris(l.lod);
  return {
    kind: k.kind, ids: k.ids, td: k.td, deg, gh, lift, lift0, radius: m.radius, wheels, points, doors,
    propClear, frameClear: Number.isFinite(frameLow) ? H + frameLow : null, frameLowAt: [lowAt.x, lowAt.y, lowAt.z], tris: total, gearTris: gearT, lodTris: total - lodSave,
    doorFix: doorFixOf(k.kind, detail), nonFinite: nonFiniteOf(m.root),
  };
}

/**
 * Kalkışta burun kalkarken kuyruk payı (derece): ana tekerlekler yerdeyken gövdenin (kapalı parçalar, dış yük hariç) ana tekerin
 * arkasındaki köşelerinden yere (gap verilirse yerin o kadar metre üstüne) ilk değenin açısı; at: o köşe. Kuyruk tekerleklide kuyruk tekeri de (groundAngle'a yakın çıkar).
 */
export function tailStrike(k: Kind, detail: number, gap = 0): { kind: string; ids: string[]; td: boolean; rest: number; strike: number; at: [number, number, number] } {
  const m = buildAircraftModel(k.kind, { gear: true, detail });
  const P = parts(m);
  const rec = gearRecord(k.kind, detail);
  const rl = roles(rec.wheels);
  const mains = rec.wheels.filter((_, i) => rl[i] === 'main');
  const rest = rec.wheels.filter((_, i) => rl[i] !== 'main');
  let best = Infinity;
  const at: [number, number, number] = [0, 0, 0];
  // Açı arttıkça yükseklik: teker altı −(y·c + z·s) + r; köşe y·c + z·s. İkili arama yerine köşe başına kapalı çözüm (en arka ana teker)
  const test = (x: number, y: number, z: number, r: number) => {
    for (const w of mains) {
      const dy = y - w.y, dz = w.z - z;
      if (dz < 0.5) continue;
      // (dy·cosθ − dz·sinθ) + w.r − r = 0
      const R = Math.hypot(dy, dz);
      const a = Math.atan2(dy, dz) + Math.asin(Math.max(-1, Math.min(1, (w.r - r - gap) / R)));
      if (a < best) {
        best = a;
        at[0] = x; at[1] = y; at[2] = z;
      }
    }
  };
  for (const x of P.all) {
    const q = x.geometry.getAttribute('position');
    for (let i = 0; i < q.count; i++) {
      const vx = q.getX(i), vy = q.getY(i), vz = q.getZ(i);
      if (rest.some((w) => Math.abs(vx - w.x) < Math.max(w.w, 0.2) && Math.hypot(vy - w.y, vz - w.z) < w.r * 1.3)) continue;
      test(vx, vy, vz, 0);
    }
  }
  return { kind: k.kind, ids: k.ids, td: k.td, rest: k.deg[0], strike: best / DEG, at };
}

/** Art yakıcılı uçakların lülesi: y, z, yarıçap (models.ts nozzles); alev ~9,6 yarıçap boyunda (nozzle.ts LOOKS). */
const NOZZLES: Record<string, [number, number, number]> = { f100: [-0.008, -5.93, 0.488], f8u: [-0.4, -6.71, 0.5], f104: [0.43, -6.312, 0.49], f104g: [0.43, -6.212, 0.49], f104j: [0.43, -6.212, 0.49], t2: [-0.345, -5.474, 0.3], f1: [-0.345, -5.474, 0.3], mig19ddr: [0, -4.27, 0.337], mig19pt: [0, -4.27, 0.337], mig17: [0.017, -4.72, 0.33], mig21: [-0.09, -5.4, 0.372], su7b: [0.1285, -6.5, 0.625], yak23: [-0.553, -1.42, 0.235], yak28: [-0.53, -3.83, 0.385], javelin: [-0.742, -7.05, 0.322], lightning: [-0.487, -7.245, 0.3605] };

/** Kalkış ve iniş serisinden (tools/sim/govde_acisi seri=) ana tekerin arkasındaki gövdenin pistten en az yüksekliği (m); art yakıcılıda alevin ucu da. */
export function tailClear(id: string, s: { up: [number, number, number][]; dn: [number, number, number][] }, detail: number): { id: string; up: number; upAng: number; upT: number; dn: number; dnAng: number; flame: number | null } | null {
  const k = kinds().find((x) => x.ids.includes(id));
  if (!k) return null;
  const m = buildAircraftModel(k.kind, { gear: true, detail });
  const rec = gearRecord(k.kind, detail);
  const rl = roles(rec.wheels);
  const mains = rec.wheels.filter((_, i) => rl[i] === 'main');
  const rest = rec.wheels.filter((_, i) => rl[i] !== 'main');
  const zm = Math.min(...mains.map((w) => w.z)) - 0.5;
  // Boyun her 10 cm'sinde en alçak köşe yeter
  const low = new Map<number, [number, number]>();
  for (const x of parts(m).all) {
    const q = x.geometry.getAttribute('position');
    for (let i = 0; i < q.count; i++) {
      const vx = q.getX(i), vy = q.getY(i), vz = q.getZ(i);
      if (vz > zm || rest.some((w) => Math.abs(vx - w.x) < Math.max(w.w, 0.2) && Math.hypot(vy - w.y, vz - w.z) < w.r * 1.3)) continue;
      const b = Math.round(vz * 10);
      const o = low.get(b);
      if (!o || vy < o[0]) low.set(b, [vy, vz]);
    }
  }
  const pts = [...low.values()];
  const min = (l: [number, number, number][]): [number, number, number] => {
    let best: [number, number, number] = [Infinity, 0, 0];
    for (const [t, deg, h] of l) {
      const a = deg * DEG;
      const c = Math.cos(a), sn = Math.sin(a);
      const base = h + (groundLift(k.kind, a, detail) ?? 0);
      for (const [y, z] of pts) {
        const v = base + y * c + z * sn;
        if (v < best[0]) best = [v, deg, t];
      }
    }
    return best;
  };
  const u = min(s.up), d = min(s.dn);
  let flame: number | null = null;
  const n = NOZZLES[k.kind];
  if (n) for (const [, deg, h] of s.up) {
    const a = deg * DEG;
    flame = Math.min(flame ?? Infinity, h + (groundLift(k.kind, a, detail) ?? 0) + (n[0] - n[2] * 0.5) * Math.cos(a) + (n[1] - n[2] * 9.6) * Math.sin(a));
  }
  return { id, up: u[0], upAng: u[1], upT: u[2], dn: d[0], dnAng: d[1], flame };
}

/** Bir noktanın dikeyindeki yüzeyler (hata ayıklama): model gövdesi ve eklemlerin boyalı parçaları. */
export function probeColumn(kind: string, detail: number, x: number, z: number): number[] {
  const P = parts(buildAircraftModel(kind, { gear: true, detail }));
  return column(trianglesOf(P.frame), x, z);
}

/** Bütün modeller (ya da verilenler). */
export function measureAll(detail: number, only?: string[]): Row[] {
  return kinds().filter((k) => !only || only.includes(k.kind)).map((k) => measure(k, detail));
}

// ---------------------------------------------------------------------------------------------------------------------
// Göz denetimi tabakaları

const LABEL = 30;

function gridTexture(): THREE.Texture {
  const S = 256;
  const cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const g = cv.getContext('2d')!;
  g.fillStyle = '#b9bdb4';
  g.fillRect(0, 0, S, S);
  g.strokeStyle = 'rgba(40,46,40,0.55)';
  g.lineWidth = 2;
  for (let i = 0; i <= 4; i++) {
    const p = (S * i) / 4;
    g.beginPath();
    g.moveTo(p, 0);
    g.lineTo(p, S);
    g.moveTo(0, p);
    g.lineTo(S, p);
    g.stroke();
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(200, 200);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Gövdenin dünya kutusunun orta z'si (yer çizgisi kadrajda kalsın diye kutuya y = 0 noktası eklenir). */
function box0(m: AircraftModel): number {
  const g = m.base[0].geometry;
  g.computeBoundingBox();
  return (g.boundingBox!.min.z + g.boundingBox!.max.z) / 2;
}

/**
 * Tabaka: satır başına bir uçak, dört kare (yan görünüş, ana teker yakın, kuyruk/burun tekeri yakın, ana takım 3/4 önden
 * alttan). place: 'game' eski yerleşim (gearHeight), 'fit' oyunun şimdiki yerleşimi (groundLift). scale: kare büyüklüğü (1: 300×190;
 * ayrıntıya yakından bakmak için 2–3).
 */
export function sheet(list: string[], place: 'game' | 'fit', title: string, scale = 1): string {
  const TW = Math.round(300 * scale);
  const TH = Math.round(190 * scale);
  const ks = kinds().filter((k) => list.includes(k.kind));
  const cols = 4;
  const cv = document.createElement('canvas');
  cv.width = TW * cols;
  cv.height = 44 + ks.length * (TH + LABEL);
  const g2 = cv.getContext('2d')!;
  g2.fillStyle = '#20262a';
  g2.fillRect(0, 0, cv.width, cv.height);
  g2.fillStyle = '#e8ecef';
  g2.font = 'bold 22px sans-serif';
  g2.fillText(title, 12, 30);
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setPixelRatio(1);
  r.setSize(TW, TH, false);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xdde4e8);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xcfc4b4, 1.9));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(3, 6, 4);
  scene.add(sun);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ map: gridTexture() }));
  scene.add(ground);
  // Yan görünüşte yer çizgisi (zemin düzlemi kenardan görünmez)
  const line = new THREE.Mesh(new THREE.BoxGeometry(0.002, 0.006, 2000).translate(0, -0.003, 0), new THREE.MeshBasicMaterial({ color: 0xd0202a }));
  line.position.x = 60;
  ks.forEach((k, row) => {
    const deg = k.deg[0];
    const th = deg * DEG;
    const m = buildAircraftModel(k.kind, { gear: true, detail: 1 });
    if (m.disc) m.disc.visible = false;
    for (const p of m.props) p.rotation.z = 0.35;
    const rec = gearRecord(k.kind, 1);
    const lift = groundLift(k.kind, th, 1);
    const H = place === 'game' || lift === null ? k.gh[0] : lift;
    m.root.rotation.x = -th;
    m.root.position.y = H;
    scene.add(m.root);
    m.root.updateMatrixWorld(true);
    const world = (w: GearWheel) => new THREE.Vector3(w.x, w.y - w.r, w.z).applyMatrix4(m.root.matrixWorld);
    const rl = roles(rec.wheels);
    const mains = rec.wheels.filter((_, i) => rl[i] === 'main');
    const mainL = mains.filter((w) => w.x > 0).sort((a, b) => b.x - a.x)[0] ?? mains[0];
    const other = rec.wheels.find((_, i) => rl[i] !== 'main');
    // Kadraj gövdeden (iniş farının yerdeki ışığı uçağın 24 m önüne düşer, kutuya girmesin)
    const bg = m.base[0].geometry;
    bg.computeBoundingBox();
    const box = bg.boundingBox!.clone().applyMatrix4(m.root.matrixWorld).expandByPoint(new THREE.Vector3(0, 0, box0(m)));
    const y0 = 44 + row * (TH + LABEL);
    const draw = (cam: THREE.Camera, col: number, side: boolean) => {
      if (side) scene.add(line);
      r.render(scene, cam);
      scene.remove(line);
      g2.drawImage(r.domElement, col * TW, y0);
    };
    const ortho = (cx: number, cy: number, cz: number, h: number) => {
      const w = (h * TW) / TH;
      const cam = new THREE.OrthographicCamera(-w / 2, w / 2, h / 2, -h / 2, 0.1, 400);
      cam.position.set(cx + 100, cy, cz);
      cam.lookAt(cx, cy, cz);
      return cam;
    };
    // 1: tam yan görünüş
    const ctr = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    draw(ortho(0, ctr.y, ctr.z, Math.max(size.y * 1.15, (size.z * 1.08 * TH) / TW)), 0, true);
    // 2: ana teker yakın plan (yandan)
    if (mainL) {
      const p = world(mainL);
      draw(ortho(0, p.y + mainL.r * 1.1, p.z, mainL.r * 4.2 + 0.5), 1, true);
    }
    // 3: kuyruk ya da burun tekeri yakın plan
    if (other) {
      const p = world(other);
      draw(ortho(0, p.y + other.r * 1.2, p.z, other.r * 5 + 0.6), 2, true);
    }
    // 4: ana takım 3/4 önden, alttan (bacağın gövdeye bağlandığı yer görünsün)
    if (mainL) {
      const p = world(mainL);
      const legTop = rec.points.find((q) => q.what === 'leg' && q.x > 0);
      const top = legTop ? new THREE.Vector3(legTop.x, legTop.y, legTop.z).applyMatrix4(m.root.matrixWorld) : p.clone().setY(p.y + mainL.r * 3);
      const mid = p.clone().lerp(top, 0.5);
      const d = Math.max(1.6, top.y - p.y) * 1.9;
      const cam = new THREE.PerspectiveCamera(40, TW / TH, 0.05, 500);
      cam.position.set(mid.x + d * 0.75, Math.max(0.25, p.y + 0.22), mid.z + d * 0.95);
      cam.lookAt(mid);
      draw(cam, 3, false);
    }
    scene.remove(m.root);
    // Etiket
    const wr = rec.wheels.map((w, i) => ({ role: rl[i], gap: H + w.y * Math.cos(th) + w.z * Math.sin(th) - w.r }));
    const gap = (role: Role) => {
      const l = wr.filter((w) => w.role === role);
      return l.length ? `${(Math.max(...l.map((w) => w.gap)) * 100).toFixed(1)}` : '–';
    };
    g2.fillStyle = '#e8ecef';
    g2.font = 'bold 15px sans-serif';
    g2.fillText(k.kind, 8, y0 + TH + 19);
    g2.font = '14px sans-serif';
    g2.fillText(`${k.td ? `kuyruk ${deg}°` : 'burun'} · gh ${k.gh[0].toFixed(2)} · lift ${lift === null ? '–' : lift.toFixed(3)} · ana ${gap('main')} cm · ${k.td ? 'kuyruk' : 'burun'} ${gap(k.td ? 'tail' : 'nose')} cm`, 150, y0 + TH + 19);
  });
  const url = cv.toDataURL('image/jpeg', 0.86);
  r.dispose();
  return url;
}
