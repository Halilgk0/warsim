// Toplanmış iniş takımının yuvaya oturması: hesap ve denetim (tools/ucak/yuva.mjs sayfada çalıştırır).
// Gövdenin (boyalı ağ, kumanda yüzeyleri, yuva kabuğu) her 2 cm'lik (x, z) sütununda en alt ve en üst yüzeyi alınır; bacağın, tekerin ve
// bacaktaki kapağın örnek noktaları bu aralığın içinde kalacak biçimde açı, kayma ve basıklık aranır. Ayrı kapakta en küçük kapanma açısı;
// yuvası gerçekten açık (ya da koyu levhalı) uçakta kapağın dış yüzü gövdenin yüzeyine, onun 4 mm içine oturur (son anda sıçrama olmasın).
import * as THREE from 'three';
import { buildAircraftModel, ensureSkin, type AircraftModel } from '../../src/render/models';
import { moveMatrix, setTuck, twistMatrix, type GearMove } from '../../src/render/gearMotion';

const CELL = 0.02;
/** Yüzeyden bu kadar içeride kalsın (m): iki ayrıntı düzeyi ve hücre payı. */
const PAY = 0.007;

/** Sütunlar: her hücrede gövdenin en alt ve en üst y'si (NaN: gövde yok). */
export interface Hull { x0: number; z0: number; nx: number; nz: number; lo: Float32Array; hi: Float32Array }

/** Takımın parçası olmayan boyalı ağlar (gövde, kumanda yüzeyleri, yuva kabuğu). */
function shell(m: AircraftModel): THREE.Mesh[] {
  const skip = new Set<THREE.Object3D>(m.gearRig!.moves.map((q) => q.o));
  const out: THREE.Mesh[] = [];
  const walk = (o: THREE.Object3D) => {
    if (skip.has(o) || o === m.disc || o === m.landing || o === m.landingPool || m.props.includes(o)) return;
    const q = o as THREE.Mesh;
    if (q.isMesh && (q.material as THREE.Material).userData.acSkin) out.push(q);
    for (const c of o.children) walk(c);
  };
  walk(m.root);
  return out;
}

export function hullOf(models: AircraftModel[], bb: THREE.Box3): Hull {
  const x0 = bb.min.x - 0.6, z0 = bb.min.z - 0.6;
  const nx = Math.ceil((bb.max.x + 0.6 - x0) / CELL), nz = Math.ceil((bb.max.z + 0.6 - z0) / CELL);
  const H: Hull = { x0, z0, nx, nz, lo: new Float32Array(nx * nz).fill(NaN), hi: new Float32Array(nx * nz).fill(NaN) };
  models.forEach((m, k) => {
    m.root.updateMatrixWorld(true);
    const lo = new Float32Array(nx * nz).fill(NaN), hi = new Float32Array(nx * nz).fill(NaN);
    const a = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    for (const mesh of shell(m)) {
      const p = mesh.geometry.getAttribute('position'), ix = mesh.geometry.index;
      const r = mesh.geometry.drawRange, n = ix ? ix.count : p.count;
      for (let i = r.start; i < Math.min(n, r.start + r.count); i += 3) {
        for (let c = 0; c < 3; c++) a[c].fromBufferAttribute(p, ix ? ix.getX(i + c) : i + c).applyMatrix4(mesh.matrixWorld);
        const u = a.map((q) => (q.x - x0) / CELL - 0.5), v = a.map((q) => (q.z - z0) / CELL - 0.5);
        const i0 = Math.max(0, Math.ceil(Math.min(...u) - 0.01)), i1 = Math.min(nx - 1, Math.floor(Math.max(...u) + 0.01));
        const j0 = Math.max(0, Math.ceil(Math.min(...v) - 0.01)), j1 = Math.min(nz - 1, Math.floor(Math.max(...v) + 0.01));
        if (i0 > i1 || j0 > j1) continue;
        const d = (v[1] - v[2]) * (u[0] - u[2]) + (u[2] - u[1]) * (v[0] - v[2]);
        if (Math.abs(d) < 1e-9) continue;
        for (let j = j0; j <= j1; j++) for (let x = i0; x <= i1; x++) {
          const l0 = ((v[1] - v[2]) * (x - u[2]) + (u[2] - u[1]) * (j - v[2])) / d, l1 = ((v[2] - v[0]) * (x - u[2]) + (u[0] - u[2]) * (j - v[2])) / d, l2 = 1 - l0 - l1;
          if (l0 < -0.01 || l1 < -0.01 || l2 < -0.01) continue;
          const y = l0 * a[0].y + l1 * a[1].y + l2 * a[2].y, q = j * nx + x;
          if (!(lo[q] <= y)) lo[q] = y;
          if (!(hi[q] >= y)) hi[q] = y;
        }
      }
    }
    // Kokpitin altında üst yüzey yok (cam ayrı ağ): sütunun tepesi 55 cm yukarıda sayılır
    for (let q = 0; q < lo.length; q++) if (hi[q] - lo[q] < 0.012 && Math.abs(x0 + ((q % nx) + 0.5) * CELL) < 0.75) hi[q] = lo[q] + 0.55;
    // İki ayrıntı düzeyinin kesişimi (Düşük modelin düz yüzleri içeride kalır)
    for (let q = 0; q < lo.length; q++) {
      H.lo[q] = k ? Math.max(H.lo[q], lo[q]) : lo[q];
      H.hi[q] = k ? Math.min(H.hi[q], hi[q]) : hi[q];
    }
  });
  return H;
}

/** Noktanın gövdenin dışında kalan payı (m; içerideyse 0; altında eksi yerine `below` payı düşülür). */
export function outside(H: Hull, x: number, y: number, z: number, below = 0): number {
  const i = Math.round((x - H.x0) / CELL - 0.5), j = Math.round((z - H.z0) / CELL - 0.5);
  const at = (a: number, b: number): number => {
    if (a < 0 || b < 0 || a >= H.nx || b >= H.nz) return NaN;
    const q = b * H.nx + a, lo = H.lo[q] + PAY, hi = H.hi[q] - PAY;
    if (!(hi > lo)) return NaN;
    return y < lo ? Math.max(0, lo - y - below) : y > hi ? y - hi : 0;
  };
  const d = at(i, j);
  if (d === d) return d;
  // Sütunda gövde yok: en yakın dolu sütuna uzaklık
  for (let r = 1; r <= 40; r += r < 6 ? 1 : 3) {
    let best = Infinity;
    for (const [a, b] of [[r, 0], [-r, 0], [0, r], [0, -r], [r, r], [r, -r], [-r, r], [-r, -r]]) {
      const e = at(i + a, j + b);
      if (e === e) best = Math.min(best, Math.hypot(e, r * CELL * (a && b ? 1.41 : 1)));
    }
    if (best < Infinity) return best;
  }
  return 1;
}

/** Ağların yüzeyinden alana göre örnek noktalar (o'nun üst uzayında: model ekseni, takım inik). nor verilirse noktaların yüzey yönü de. */
function sample(list: THREE.Mesh[], to: THREE.Matrix4, n: number, nor?: Float32Array): Float32Array {
  const tri: number[] = [], cum: number[] = [], dir: number[] = [];
  let sum = 0;
  const p = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], e = new THREE.Vector3(), f = new THREE.Vector3(), M = new THREE.Matrix4();
  for (const mesh of list) {
    const g = mesh.geometry, pos = g.getAttribute('position');
    if (!pos) continue;
    M.multiplyMatrices(to, mesh.matrixWorld);
    const nn = g.getAttribute('normal');
    const c = g.index ? g.index.count : pos.count, r = g.drawRange;
    for (let i = r.start; i < Math.min(c, r.start + r.count); i += 3) {
      for (let k = 0; k < 3; k++) p[k].fromBufferAttribute(pos, g.index ? g.index.getX(i + k) : i + k).applyMatrix4(M);
      sum += e.copy(p[1]).sub(p[0]).cross(f.copy(p[2]).sub(p[0])).length();
      cum.push(sum);
      for (const q of p) tri.push(q.x, q.y, q.z);
      if (nor) dir.push(...e.fromBufferAttribute(nn, g.index ? g.index.getX(i) : i).transformDirection(M).toArray());
    }
  }
  if (!sum) return new Float32Array(0);
  const out = new Float32Array(n * 3);
  let s = 12345;
  const rnd = () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
  for (let i = 0, t = 0; i < n; i++) {
    const want = ((i + 0.5) / n) * sum;
    while (t < cum.length - 1 && cum[t] < want) t++;
    let u = rnd(), v = rnd();
    if (u + v > 1) [u, v] = [1 - u, 1 - v];
    for (let k = 0; k < 3; k++) {
      out[i * 3 + k] = tri[t * 9 + k] * (1 - u - v) + tri[t * 9 + 3 + k] * u + tri[t * 9 + 6 + k] * v;
      if (nor) nor[i * 3 + k] = dir[t * 3 + k];
    }
  }
  return out;
}

const meshesOf = (o: THREE.Object3D, skip: Set<THREE.Object3D>): THREE.Mesh[] => {
  const out: THREE.Mesh[] = [];
  const walk = (q: THREE.Object3D, root: boolean) => {
    if (!root && skip.has(q)) return;
    if ((q as THREE.Mesh).isMesh && q.visible) out.push(q as THREE.Mesh);
    for (const c of q.children) walk(c, false);
  };
  walk(o, true);
  return out;
};

/** Parçanın örnekleri: kapak (burulmaz) ve bacak-teker (burulur); ikisi de model ekseninde, takım inik. */
interface Part { m: GearMove; fix: Float32Array; nor: Float32Array; leg: Float32Array; tyre: Float32Array }

const _m = new THREE.Matrix4(), _t = new THREE.Matrix4(), _w = new THREE.Matrix4();
/** Noktanın alt yüzeyden içeri derinliği (m; dışarıda ya da gövdesiz sütunda 0). */
function depth(H: Hull, x: number, y: number, z: number): number {
  const i = Math.round((x - H.x0) / CELL - 0.5), j = Math.round((z - H.z0) / CELL - 0.5);
  if (i < 0 || j < 0 || i >= H.nx || j >= H.nz) return 0;
  const lo = H.lo[j * H.nx + i];
  return lo === lo ? Math.max(0, y - lo) : 0;
}
/** Toplanmış hâldeki dışarıda kalan pay: [ortalama (m), en çok (m), 3 mm'den çok dışarıda olanların payı, ortalama derinlik (m)]. */
function rate(H: Hull, q: Part, below = 0): [number, number, number, number] {
  moveMatrix(q.m, 1, _m).multiply(_t.makeTranslation(-q.m.p.x, -q.m.p.y, -q.m.p.z));
  let sum = 0, max = 0, n = 0, k = 0, dep = 0;
  const run = (a: Float32Array, M: THREE.Matrix4, below: number) => {
    const e = M.elements;
    for (let i = 0; i < a.length; i += 3) {
      const x = a[i], y = a[i + 1], z = a[i + 2];
      const X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
      const d = outside(H, X, Y, Z, below);
      dep += depth(H, X, Y, Z);
      sum += d;
      if (d > max) max = d;
      if (d > 0.003) k++;
      n++;
    }
  };
  run(q.fix, _m, 0);
  _w.multiplyMatrices(_m, twistMatrix(q.m, 1, _t));
  run(q.leg, _w, below);
  run(q.tyre, _w, below);
  return n ? [sum / n, max, k / n, dep / n] : [0, 0, 0, 0];
}

/**
 * Yuvası açık (ya da koyu levhalı) uçakta kapağın yüzeye oturması: dış yüzünün yüzeyin `d` altındaki yerden (eksi: içinde) ortalama
 * sapması ve kapağın bundan dışarı taşan payı (m).
 */
function flush(H: Hull, q: Part, d: number): [number, number] {
  moveMatrix(q.m, 1, _m).multiply(_t.makeTranslation(-q.m.p.x, -q.m.p.y, -q.m.p.z));
  const e = _m.elements;
  let sum = 0, n = 0, far = 0;
  for (let i = 0; i < q.fix.length; i += 3) {
    const x = q.fix[i], y = q.fix[i + 1], z = q.fix[i + 2];
    const X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
    const a = Math.round((X - H.x0) / CELL - 0.5), b = Math.round((Z - H.z0) / CELL - 0.5);
    const lo = a < 0 || b < 0 || a >= H.nx || b >= H.nz ? NaN : H.lo[b * H.nx + a];
    const s = lo === lo ? lo - Y : 0.1;
    far += Math.max(0, s - d - 0.012);
    if (e[1] * q.nor[i] + e[5] * q.nor[i + 1] + e[9] * q.nor[i + 2] > -0.6) continue;
    sum += Math.min(0.1, Math.abs(s - d));
    n++;
  }
  return [n > q.fix.length / 60 ? sum / n : 0.1, far / (q.fix.length / 3)];
}

/** Nelder–Mead. */
function nm(f: (v: number[]) => number, x0: number[], step: number[], it = 260): [number[], number] {
  const n = x0.length;
  const S: [number[], number][] = [[x0, f(x0)], ...step.map((s, i) => { const v = [...x0]; v[i] += s; return [v, f(v)] as [number[], number]; })];
  for (let k = 0; k < it; k++) {
    S.sort((a, b) => a[1] - b[1]);
    if (S[n][1] - S[0][1] < 1e-7) break;
    const c = Array.from({ length: n }, (_, i) => S.slice(0, n).reduce((q, s) => q + s[0][i], 0) / n);
    const at = (t: number) => c.map((v, i) => v + (S[n][0][i] - v) * t);
    const r = at(-1), fr = f(r);
    if (fr < S[0][1]) { const e = at(-2), fe = f(e); S[n] = fe < fr ? [e, fe] : [r, fr]; }
    else if (fr < S[n - 1][1]) S[n] = [r, fr];
    else {
      const o = fr < S[n][1] ? at(-0.5) : at(0.5), fo = f(o);
      if (fo < Math.min(fr, S[n][1])) S[n] = [o, fo];
      else for (let i = 1; i <= n; i++) { S[i][0] = S[i][0].map((v, j) => (v + S[0][0][j]) / 2); S[i][1] = f(S[i][0]); }
    }
  }
  S.sort((a, b) => a[1] - b[1]);
  return S[0];
}

const DEG = Math.PI / 180;
const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
const rnd = (v: number, k: number) => Math.round(v * k) / k;

/** Gerçekte toplanırken tekeri 90° burulup yatan bacaklar (yansız ad → derece; işaret yatış yönü). */
const TWIST: Record<string, Record<string, number>> = {
  p40: { takim: 90 }, f4u: { takim: 90 }, f6f: { takim: 90 }, ad4: { takim: 90 }, il10: { takim: 90 }, ju88: { takim: 90 }, me410: { takim: 90 },
  sabre: { takimN: 90 }, sabre40: { takimN: 90 }, cl13: { takimN: 90 }, lightning: { takim: 56, takimN: 90 },
};

/** Gerçekte tekeri toplanınca da yarı dışarıda kalanlar: yüzeyin altında kalan pay (m). */
const EXPOSED: Record<string, number> = { b17: 0.42, il2: 0.26, il2m3: 0.26, blenheim: 0.2, halifax: 0.24, pe8: 0.35, hs129: 0.16, ki21: 0.22 };

/** Koyu yuvası kapaklarıyla aynı eklemde kurulan, kapağı yüzeye oturan uçaklar. */
const OPEN = new Set(['f104', 'f104g', 'f104j', 'f8u', 'he162', 'f9f']);

/** Elle verilen satırlar (hesap bulamayınca): model → parça → satır. */
const FIXED: Record<string, Record<string, number[]>> = {
  // Teker yukarı ve içe, gövdenin yanındaki yuvasına kayar; dış yüzü gövdeyle aynı hizada kalır
  f4f: { takim: [0, 0, -0.38, 0.97, -0.191, 1, 1, 1, 0] },
  // Gövdenin yanından alt kenarı menteşeli büyük kapak kurulduğu açıyla kapanır; burnun tek kapağı yuvanın öbür kenarına dek
  // Teker kapağının bombesi (7 cm) kapanınca kanadın içine yassılır
  mig19ddr: { kapak: [90, 0, 0, 0, 0, 1, 0.2, 1, 0] },
  mig19pt: { kapak: [90, 0, 0, 0, 0, 1, 0.2, 1, 0] },
  // Yandaki büyük kapak kurucunun açtığı açıyla kapanır
  f104: { kapak: [51.2, 0, -0.016, 0.026, -0.001, 1, 1, 1, 0.3] },
  f104g: { kapak: [24.8, 0, -0.011, 0.015, 0.001, 1, 1, 1, -0.2] },
  f104j: { kapak: [24.8, 0, -0.011, 0.015, 0.001, 1, 1, 1, -0.2] },
  f8u: { kapak: [40.4, 0, -0.003, 0.028, 0, 1, 1, 1, -1.9] },
  // İniş farları takımla döner, camı deliğin ağzında kalır
  su7b: { kapakF: [90, 0, 0, 0, 0, 1, 1, 1, 0] },
  // Bacak ve geniş teker ince kanadın içinde kalsın: hesabın bulduğundan biraz daha yassı ve alçak
  lightning: { takim: [86.9, -56, -0.028, 0.128, 0.036, 0.99, 0.46, 0.94, 0.6] },
  b66: { kapak3: [159.8, 0, -0.005, 0, 0, 1, 1, 1, 0], kapakN: [91.5, 0, 0, 0.005, 0, 1.17, 1, 1, 0] },
};

/** Kayma sınırları (m) ve en küçük en-boy payı (k): naseli tekerin önünde ya da gövdesi, hücum kenarı dar olanlar. */
const LOOSE: Record<string, { x?: number; y?: number; z?: number; k?: number }> = {
  mig21: { x: 0.4, z: 0.4 }, me410: { y: 0.8, z: 0.25, k: 0.65 }, do217: { k: 0.6 }, he177: { z: 0.35, k: 0.7 }, f8f: { z: 0.25, k: 0.75 }, yak3: { z: 0.25, k: 0.75 }, ki84: { z: 0.25, k: 0.75 }, ad4: { z: 0.25, k: 0.7 },
};

export interface Fit { base: string; t: number[]; out: [number, number, number, number]; was: [number, number, number, number] }

/** Bir uçağın bütün parçaları: tablo satırları ve dışarıda kalan paylar (önce: kurucunun 90°'si). */
export async function solve(kind: string): Promise<Fit[]> {
  await ensureSkin(kind);
  const models = [1, 0].map((detail) => buildAircraftModel(kind, { moving: true, detail }));
  const m = models[0], rig = m.gearRig!;
  for (const q of models) q.gearRig!.update(1, 0.2, true, false);
  m.root.updateMatrixWorld(true);
  if (!rig.moves.length) return [];
  const bb = new THREE.Box3();
  for (const q of rig.moves) bb.expandByObject(q.o);
  const pad = Math.max(bb.max.y - bb.min.y, 1);
  bb.min.x -= pad * 0.6; bb.max.x += pad * 0.6; bb.min.z -= pad; bb.max.z += pad;
  for (const q of models) q.gearRig!.update(0, 0.2, true, false);
  for (const q of models) for (const n of ['ortuL', 'ortuR', 'ortuN']) if (q.joints[n]) q.joints[n].visible = true;
  const H = hullOf(models, bb);
  // Örnekler toplanırken çizilen bacaktan (destekler ayrı, kökü kesik); takım daha yerinde
  for (const q of models) q.gearRig!.update(0.9999, 0.2, true, false);
  m.root.updateMatrixWorld(true);
  const I = new THREE.Matrix4();
  const all = new Set<THREE.Object3D>(rig.moves.map((q) => q.o));
  const kids = (q: GearMove) => rig.moves.filter((c) => c.parent === q.name);
  const out: Fit[] = [];
  const parts = rig.moves.filter((q) => !q.parent && q.side >= 0 && !q.given);
  // Gerçekten açık yuvası (ortu: kapanış kabuğu) ya da koyu levhası olanlar: kapaklar içeri girmez, yüzeye, levhanın hemen dışına oturur
  const open = !!(m.joints.kapakY || m.joints.ortuL || m.joints.ortuN) || OPEN.has(kind);
  const lip = -0.004;
  for (const q of parts) {
    // Bacağın kendi parçaları ve uç parçaları (burulan teker, katlanan kol): uç parça toplanmış açısında
    const own = meshesOf(q.o, all);
    const isLeg = (x: THREE.Mesh) => !(x.material as THREE.Material).userData.acSkin;
    const legs = own.filter(isLeg), fix = own.filter((x) => !isLeg(x));
    const tyres = legs.filter((x) => x.parent !== q.o && x.parent!.children.length === 1 && x.position.lengthSq() === 0 && !x.matrixWorld.equals(q.o.matrixWorld) && x.parent!.position.lengthSq() > 0 && x.parent!.parent !== q.o);
    const n = 900;
    const chunks = [sample(legs.filter((x) => !tyres.includes(x)), I, n)];
    for (const c of kids(q)) {
      const M = moveMatrix(c, 1, new THREE.Matrix4()).multiply(new THREE.Matrix4().makeTranslation(-c.p.x, -c.p.y, -c.p.z));
      chunks.push(sample(meshesOf(c.o, new Set()), M, n));
    }
    const leg = new Float32Array(chunks.reduce((a, b) => a + b.length, 0));
    chunks.reduce((a, b) => (leg.set(b, a), a + b.length), 0);
    const nf = open ? 1100 : q.door ? 900 : 500;
    const nor = new Float32Array(nf * 3);
    const P: Part = { m: q, fix: sample(open && q.door ? own : fix, I, nf, nor), nor, leg: open && q.door ? new Float32Array(0) : leg, tyre: sample(tyres, I, n) };
    if (!P.fix.length && !P.leg.length && !P.tyre.length) continue;
    const base0 = q.ang0;
    const deg0 = Math.abs(base0) / DEG;
    if (!q.ang0 && q.door) continue;
    const saved = { ang: q.ang, twist: q.twist };
    setTuck(q, [90 * (deg0 / 90)], base0);
    const was = rate(H, P);
    let best: { t: number[]; e: number } | null = null as { t: number[]; e: number } | null;
    const tw = TWIST[kind]?.[q.base] ?? 0;
    const below = q.door || q.base !== 'takim' ? 0 : EXPOSED[kind] ?? 0;
    const lim = { x: 0.12, y: 0.4, z: 0.12, k: 0.85, ...LOOSE[kind] };
    const off = (v: number, lo: number, hi: number) => (v < lo ? lo - v : v > hi ? v - hi : 0);
    // Puan: dışarıda kalan; ardından gerçekçi kalsın diye küçük cezalar (açı, kayma, basıklık, sapma) ve sınırlar
    const cost = (t: number[], ref: number): number => {
      setTuck(q, t, base0);
      const [a, , dx, dy, dz, kx, ky, kz, yaw] = t;
      if (open && q.door) {
        // Yüzeye oturan kapak: kurulduğu açıyla kapanır, birkaç santim kayar, ezilmez
        const [f, far] = flush(H, P, lip);
        return f * 100 + far * 200 + ((a - ref) / 30) ** 2 * 0.05 + (dx * dx + dy * dy + dz * dz) * 60 + ((1 - kx) ** 2 + (1 - ky) ** 2 + (1 - kz) ** 2) * 400 + (yaw / 30) ** 2 * 4;
      }
      const [mean, , part, dep] = rate(H, P, below);
      const skin = open && P.fix.length ? flush(H, P, lip) : null;
      return (skin ? skin[0] * 8 : 0) + mean * 100 + part * 0.5 + (q.door ? dep * 2 : 0)
        + ((a - ref) / 30) ** 2 * 0.05 + (dx * dx) * 6 + dz * dz * (lim.z > 0.2 ? 0.2 : 6) + dy * dy * 1.5 + (1 - ky) ** 2 * 0.25 + ((1 - kx) ** 2 + (1 - kz) ** 2) * (lim.k < 0.85 ? 0.3 : 4) + (yaw / 30) ** 2 * 0.06
        + (off(ky, q.door ? 0.7 : below ? 0.85 : 0.3, 1) + off(kx, lim.k, 1) + off(kz, lim.k, 1)) * 40 + (off(dx, -lim.x, lim.x) + off(dz, -lim.z, lim.z) + off(dy, -0.12, lim.y)) * 40
        + off(yaw, -30, 30) * 0.5 + off(a, ref - 40, ref + 40) * 0.2;
    };
    const fit = (t: number[]): number[] => [t[0], t[1], t[2], t[3], t[4], clamp(t[5], lim.k, 1), clamp(t[6], q.door ? 0.7 : 0.3, 1), clamp(t[7], lim.k, 1), t[8]];
    const seek = (v0: number[], w: number, ref: number, step: number[]): void => {
      const [v, e] = nm((x) => cost(fit([x[0], w, x[1], x[2], x[3], x[4], x[5], x[6], x[7]]), ref), v0, step, 520);
      if (!best || e < best.e) best = { t: fit([v[0], w, v[1], v[2], v[3], v[4], v[5], v[6], v[7]]), e };
    };
    if (q.door) {
      // Kapak: önce en iyi kapanma açısı, sonra birkaç santim kayma
      let a0 = 0, e0 = Infinity;
      for (let a = 15; a <= 150; a += 1) {
        const e = cost([a, 0, 0, 0, 0, 1, 1, 1, 0], a);
        if (e < e0) [a0, e0] = [a, e];
      }
      for (const k of [0, -14, 14]) seek([a0 + k, 0, 0.01, 0, 1, 1, 1, 0], 0, a0, [6, 0.03, 0.03, 0.03, -0.04, -0.08, -0.04, 4]);
    } else {
      for (const w of tw ? [tw, -tw] : [0]) for (const a of [deg0 - 12, deg0 + 2, deg0 + 14]) for (const ky of [1, 0.7]) for (const yaw of [0, 12, -12])
        seek([a, 0, 0.02, 0, 0.99, ky, 0.99, yaw], w, deg0, [8, 0.04, 0.06, 0.04, -0.03, -0.12, -0.03, 6]);
    }
    const b: number[] = FIXED[kind]?.[q.base] ?? best!.t;
    const t = [rnd(b[0], 10), b[1], rnd(b[2], 1000), rnd(b[3], 1000), rnd(b[4], 1000), rnd(b[5], 100), rnd(b[6], 100), rnd(b[7], 100), rnd(b[8], 10)];
    setTuck(q, t, base0);
    // Yüzeye oturanlarda: [sapma, taşan pay, levhanın payı, —]
    const res: Fit['out'] = open && q.door ? [...flush(H, P, lip), lip, 0] : rate(H, P, below);
    if (open && !q.door && P.fix.length) res[3] = flush(H, P, lip)[0];
    q.ang = saved.ang;
    q.twist = saved.twist;
    out.push({ base: q.base, t, out: res, was });
  }
  return out;
}

let R: THREE.WebGLRenderer | null = null;

/** Göz denetimi: takımın toplanma kareleri (sütun: yolun payı t; satır: önden, alttan, arkadan). JPEG veri adresi. */
export async function sheet(kind: string, ts = [0, 0.25, 0.45, 0.6, 0.74, 0.86, 0.985, 1], w = 300, h = 200): Promise<string> {
  await ensureSkin(kind);
  if (!R) {
    R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    R.setPixelRatio(1);
  }
  R.setSize(w, h, false);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xc9d3d8);
  scene.fog = new THREE.Fog(0xc9d3d8, 1e6, 2e6);
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(4, 5, 3);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb8b0a2, 2), sun);
  const m = buildAircraftModel(kind, { moving: true, detail: 1 });
  scene.add(m.root);
  if (m.disc) m.disc.visible = false;
  if (m.landingPool) m.landingPool.visible = false;
  const rig = m.gearRig!;
  rig.update(1, 0.2, true, false);
  m.root.updateMatrixWorld(true);
  const bb = new THREE.Box3();
  for (const q of rig.moves) bb.expandByObject(q.o);
  if (bb.isEmpty()) return '';
  const c = bb.getCenter(new THREE.Vector3());
  const half = bb.getSize(new THREE.Vector3()).multiplyScalar(0.5);
  const views = [[0.55, -0.42, 1], [0.001, -1, 0.0012], [0.6, -0.4, -1]] as const;
  const cv = document.createElement('canvas');
  cv.width = w * ts.length;
  cv.height = h * views.length;
  const g = cv.getContext('2d')!;
  g.font = '13px sans-serif';
  views.forEach((d, j) => {
    const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 200);
    if (j === 1) cam.up.set(0, 0, 1);
    cam.position.copy(c).addScaledVector(new THREE.Vector3(...d).normalize(), 60);
    cam.lookAt(c);
    cam.updateMatrixWorld(true);
    const inv = cam.quaternion.clone().invert();
    let k = 0;
    for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) {
      const p = new THREE.Vector3(x * half.x, y * half.y, z * half.z).applyQuaternion(inv);
      k = Math.max(k, Math.abs(p.x) / (w / 2), Math.abs(p.y) / (h / 2));
    }
    k *= 1.12;
    [cam.left, cam.right, cam.top, cam.bottom] = [(-k * w) / 2, (k * w) / 2, (k * h) / 2, (-k * h) / 2];
    cam.updateProjectionMatrix();
    ts.forEach((t, i) => {
      rig.update(1 - t, 0.2, true, false);
      R!.render(scene, cam);
      g.drawImage(R!.domElement, i * w, j * h);
      g.fillStyle = '#123';
      g.fillText(`${i ? '' : `${kind} `}${t}`, i * w + 5, j * h + 15);
    });
  });
  return cv.toDataURL('image/jpeg', 0.86);
}

/** Dönen tekerler: yeri, yarıçapı, genişliği; yuvarlak değilse, tekerinden taşıyorsa ya da aksı tersse kusuru. */
export async function spinning(kind: string, detail: number): Promise<string[]> {
  if (detail) await ensureSkin(kind);
  const m = buildAircraftModel(kind, { moving: true, detail });
  m.gearRig!.update(1, 0.2, true, false);
  m.root.updateMatrixWorld(true);
  const SEG = 8;
  return m.gearRig!.wheels.map(({ hub, geo, r }) => {
    const p = geo.fast.getAttribute('position');
    const far = new Array<number>(SEG).fill(0);
    let [x0, x1] = [9, -9];
    for (let i = 0; i < p.count; i++) {
      const [y, z] = [p.getY(i), p.getZ(i)];
      x0 = Math.min(x0, p.getX(i));
      x1 = Math.max(x1, p.getX(i));
      const k = Math.floor(((Math.atan2(z, y) / Math.PI / 2 + 1) % 1) * SEG);
      far[k] = Math.max(far[k], Math.hypot(y, z));
    }
    const [lo, hi] = [Math.min(...far), Math.max(...far)];
    const at = new THREE.Vector3().setFromMatrixPosition(hub.matrixWorld);
    const flaw = [hi > r * 1.05 + 0.004 && 'TAŞIYOR', lo < hi * 0.93 && 'YUVARLAK DEĞİL', new THREE.Vector3(1, 0, 0).transformDirection(hub.matrixWorld).x < 0.9 && 'AKS TERS'].filter(Boolean);
    return `(${at.x.toFixed(2)}, ${at.z.toFixed(2)}) r ${r.toFixed(2)} en ${(x1 - x0).toFixed(2)}${flaw.length ? ` ${flaw.join(' ')}` : ''}`;
  });
}
