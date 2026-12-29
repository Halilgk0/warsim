// Dış yüklerin modelleri (2026-12-19): bomba, yakıt tankı, roket, top gondolu ve askıları gerçek ölçüde (metre; burun +z,
// üst +y, yükün ortası başlangıçta). Eskiden yük türü başına tek renkli 6–8 yüzlü kaba gövde ve kutu askıydı.
// Renk ve parlaklık köşelerde (models.ts ayrıntı malzemesi: color, dk): yük ayrı gölgelendirici istemez, örnekli ağla çizilir.
//  - Bomba ülkesine göre: ABD ve İngiliz GP bombaları kutu kuyruk, burun tapası ve kanatçığı, iki askı kulağı; ABD zeytin
//    yeşili ve sarı bantlı (dolu), İngiliz koyu yeşil ve kırmızı bantlı; Alman SC bombaları yuvarlak burun, yan tapa, tek askı
//    kuşağı, halka destekli kuyruk ve kuyruk konisinde sarı şeritler; Sovyet FAB sivri burun, kutu kuyruk; Japon bombaları
//    halka destekli kuyruk, iki askı kuşağı.
//  - Yakıt tankı uçağın alt renginde (ABD'de çıplak metal), yatay birleşme flanşı (ABD: çevre dikişleri), dolum kapağı; jet
//    tankı kuyruk kanatçıklı; karın tankı yassı.
//  - Roket gerçek ölçüsünde (RS-82, RP-3, HVAR): harp başlığı, motor borusu, lüle, dört kanatçık; rayı ülkesine göre (RS-82
//    ve RP-3 uzun ray, HVAR sıfır boylu iki ayak).
//  - Askı (pilon) profilli, altında kilit ve yalpa destekleri; yük atılınca askı yerinde kalır (ayrı örnekli ağ).
// Ayrıntı: 1 yakın (Orta, Yüksek), 0 Düşük kalite, 2 uzak (uçak seyrek kopyaya geçince; birkaç düzine üçgen).

import * as THREE from 'three';
import type { HardpointKind, StoreDef } from '../sim/aircraft/stores';

export interface Look { color: number; shine: number }
type Prof = [number, number][];

const _e1 = new THREE.Vector3();
const _e2 = new THREE.Vector3();
const _fn = new THREE.Vector3();
const _av = new THREE.Vector3();

/** İndekssiz üçgen kümesi: konum, normal, köşe rengi ve dk (ışıma 0, parlaklık). */
class Tris {
  private readonly p: number[] = [];
  private readonly n: number[] = [];
  private readonly c: number[] = [];
  private readonly k: number[] = [];
  private readonly col = new THREE.Color();
  private m: THREE.Matrix4 | null = null;
  private readonly nm = new THREE.Matrix3();
  private readonly v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
  private readonly w = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];

  place(m: THREE.Matrix4 | null): void {
    this.m = m;
    if (m) this.nm.getNormalMatrix(m);
  }

  tri(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, na: THREE.Vector3, nb: THREE.Vector3, nc: THREE.Vector3, look: Look): void {
    const [p0, p1, p2] = this.v;
    const [n0, n1, n2] = this.w;
    p0.copy(a); p1.copy(b); p2.copy(c);
    n0.copy(na); n1.copy(nb); n2.copy(nc);
    if (this.m) {
      for (const p of this.v) p.applyMatrix4(this.m);
      for (const n of this.w) n.applyMatrix3(this.nm).normalize();
    }
    _fn.crossVectors(_e1.subVectors(p1, p0), _e2.subVectors(p2, p0));
    if (_fn.lengthSq() < 1e-14) return;
    // Sarım normale uysun: çift yüzlü malzeme ön yüzü sarımdan bilir, ters sarımda ışık normali de ters döner
    const flip = _fn.dot(_av.copy(n0).add(n1).add(n2)) < 0;
    const order = flip ? [0, 2, 1] : [0, 1, 2];
    this.col.setHex(look.color);
    for (const i of order) {
      const p = this.v[i];
      const n = this.w[i];
      this.p.push(p.x, p.y, p.z);
      this.n.push(n.x, n.y, n.z);
      this.c.push(this.col.r, this.col.g, this.col.b);
      this.k.push(0, look.shine);
    }
  }

  geo(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('dk', new THREE.Float32BufferAttribute(this.k, 2));
    g.computeBoundingSphere();
    return g;
  }
}

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

interface RevOpt {
  seg: number;
  look: Look | ((z: number, a: number) => Look);
  /** Keskin köşeler (profil sırası): normal iki yanda ayrı. */
  sharp?: number[];
  /** Kesit ölçeği (yassı tank, oval gondol) ve eksenin yüksekliği. */
  sx?: number;
  sy?: number;
  cy?: number;
}

/**
 * Eksen (z) çevresinde döndürülmüş profil. prof [z, r]: burundan kuyruğa (z azalarak) dış yüz, tersi iç yüz. Açı tepeden (+y)
 * +x'e doğru; dilim ortaları 0, 2π/seg… (tepede ve yanlarda dilim ortası: şerit ve askı kulağı düz yüze oturur).
 */
function revolve(t: Tris, prof: Prof, o: RevOpt): void {
  const { seg } = o;
  const sx = o.sx ?? 1;
  const sy = o.sy ?? 1;
  const cy = o.cy ?? 0;
  const a0 = -Math.PI / seg;
  const look = typeof o.look === 'function' ? o.look : () => o.look as Look;
  const sn: [number, number][] = [];
  for (let i = 0; i < prof.length - 1; i++) {
    const dz = prof[i + 1][0] - prof[i][0];
    const dr = prof[i + 1][1] - prof[i][1];
    const l = Math.hypot(dz, dr) || 1;
    sn.push([-dz / l, dr / l]);
  }
  const sharp = new Set(o.sharp ?? []);
  const nAt = (i: number, s: number): [number, number] => {
    if (sharp.has(i)) return sn[s];
    const a = sn[i - 1];
    const b = sn[i];
    if (!a) return b;
    if (!b) return a;
    const r = a[0] + b[0];
    const z = a[1] + b[1];
    const l = Math.hypot(r, z) || 1;
    return [r / l, z / l];
  };
  const P = (z: number, r: number, a: number) => V(r * sx * Math.sin(a), cy + r * sy * Math.cos(a), z);
  const N = (n: [number, number], a: number) => V((n[0] * Math.sin(a)) / sx, (n[0] * Math.cos(a)) / sy, n[1]).normalize();
  for (let i = 0; i < prof.length - 1; i++) {
    const [z0, r0] = prof[i];
    const [z1, r1] = prof[i + 1];
    if (z0 === z1 && r0 === r1) continue;
    const m0 = nAt(i, i);
    const m1 = nAt(i + 1, i);
    for (let k = 0; k < seg; k++) {
      const aa = a0 + (k * 2 * Math.PI) / seg;
      const ab = a0 + ((k + 1) * 2 * Math.PI) / seg;
      const lk = look((z0 + z1) / 2, k * ((2 * Math.PI) / seg));
      const p00 = P(z0, r0, aa);
      const p01 = P(z0, r0, ab);
      const p10 = P(z1, r1, aa);
      const p11 = P(z1, r1, ab);
      const n00 = N(m0, aa);
      const n01 = N(m0, ab);
      const n10 = N(m1, aa);
      const n11 = N(m1, ab);
      if (r1 > 1e-6) t.tri(p00, p10, p11, n00, n10, n11, lk);
      if (r0 > 1e-6) t.tri(p00, p11, p01, n00, n11, n01, lk);
    }
  }
}

/** Profilin z'deki yarıçapı (burundan kuyruğa sıralı profil). */
function profR(prof: Prof, z: number): number {
  for (let i = 0; i < prof.length - 1; i++) {
    const [z0, r0] = prof[i];
    const [z1, r1] = prof[i + 1];
    if (z <= z0 && z >= z1 && z0 !== z1) return r0 + ((r1 - r0) * (z - z0)) / (z1 - z0);
  }
  return 0;
}

/** Profili verilen z'lerde böl (renk bandının kenarı keskin olsun). */
function cut(prof: Prof, zs: number[]): Prof {
  const out: Prof = [];
  for (let i = 0; i < prof.length; i++) {
    out.push(prof[i]);
    const b = prof[i + 1];
    if (!b) break;
    const [z0, r0] = prof[i];
    const inner = zs.filter((z) => (z < z0 && z > b[0]) || (z > z0 && z < b[0])).sort((p, q) => (b[0] < z0 ? q - p : p - q));
    for (const z of inner) out.push([z, r0 + ((b[1] - r0) * (z - z0)) / (b[0] - z0)]);
  }
  return out;
}

/** Düz levha: dış hat (u, v) düzleminde dışbükey çokgen, o + u·U + v·W; kalınlık w (0: tek yüz, çift yüzlü malzeme). */
function plate(t: Tris, pts: [number, number][], o: THREE.Vector3, U: THREE.Vector3, W: THREE.Vector3, w: number, look: Look): void {
  const n = V(0, 0, 0).crossVectors(U, W).normalize();
  const at = (u: number, v: number, s: number) => o.clone().addScaledVector(U, u).addScaledVector(W, v).addScaledVector(n, s);
  const top = pts.map(([u, v]) => at(u, v, w / 2));
  const bot = pts.map(([u, v]) => at(u, v, -w / 2));
  const nn = n.clone().negate();
  for (let i = 1; i < pts.length - 1; i++) {
    t.tri(top[0], top[i], top[i + 1], n, n, n, look);
    if (w > 0) t.tri(bot[0], bot[i + 1], bot[i], nn, nn, nn, look);
  }
  if (w <= 0) return;
  let cu = 0;
  let cv = 0;
  for (const [u, v] of pts) {
    cu += u / pts.length;
    cv += v / pts.length;
  }
  const c = at(cu, cv, 0);
  for (let i = 0; i < pts.length; i++) {
    const j = (i + 1) % pts.length;
    const e = V(0, 0, 0).subVectors(top[j], top[i]);
    const s = V(0, 0, 0).crossVectors(e, n).normalize();
    const mid = top[i].clone().add(top[j]).multiplyScalar(0.5);
    if (s.dot(mid.sub(c)) < 0) s.negate();
    t.tri(top[i], top[j], bot[j], s, s, s, look);
    t.tri(top[i], bot[j], bot[i], s, s, s, look);
  }
}

/** Dikdörtgen kutu (eksenlere paralel). */
function box(t: Tris, x: number, y: number, z: number, sx: number, sy: number, sz: number, look: Look): void {
  const hx = sx / 2;
  const hz = sz / 2;
  plate(t, [[-hx, -hz], [hx, -hz], [hx, hz], [-hx, hz]], V(x, y, z), V(1, 0, 0), V(0, 0, 1), sy, look);
}

const _q = new THREE.Quaternion();
const _zAxis = new THREE.Vector3(0, 0, 1);

/** a'dan b'ye boru (uçlar kapalı): çubuk, namlu, yalpa desteği. */
function tube(t: Tris, a: THREE.Vector3, b: THREE.Vector3, ra: number, rb: number, seg: number, look: Look, caps = true): void {
  const d = V(0, 0, 0).subVectors(b, a);
  const L = d.length();
  if (L < 1e-6) return;
  _q.setFromUnitVectors(_zAxis, d.divideScalar(L));
  t.place(new THREE.Matrix4().compose(a, _q, V(1, 1, 1)));
  const prof: Prof = caps ? [[L, 0], [L, rb], [0, ra], [0, 0]] : [[L, rb], [0, ra]];
  revolve(t, prof, { seg, look, sharp: caps ? [1, 2] : [] });
  t.place(null);
}

/** Dikey uzatılmış kesit (xz düzleminde, dışbükey kapalı halka; burundan saat yönünde): askı gövdesi. Yanlar yumuşak, alt kapak düz. */
function prism(t: Tris, sec: [number, number][], y0: number, y1: number, look: Look, sharpTail = true): void {
  const n = sec.length;
  const en: THREE.Vector3[] = [];
  let cx = 0;
  let cz = 0;
  for (const [x, z] of sec) {
    cx += x / n;
    cz += z / n;
  }
  for (let i = 0; i < n; i++) {
    const [x0, z0] = sec[i];
    const [x1, z1] = sec[(i + 1) % n];
    const s = V(z1 - z0, 0, -(x1 - x0)).normalize();
    if (s.x * ((x0 + x1) / 2 - cx) + s.z * ((z0 + z1) / 2 - cz) < 0) s.negate();
    en.push(s);
  }
  // Arka kenar (en geride kalan noktalar) keskin
  const zMin = Math.min(...sec.map((p) => p[1]));
  const vn = (i: number, e: number) => (sharpTail && sec[i][1] < zMin + 1e-6 ? en[e] : en[(i + n - 1) % n].clone().add(en[i]).normalize());
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const a0 = V(sec[i][0], y0, sec[i][1]);
    const a1 = V(sec[i][0], y1, sec[i][1]);
    const b0 = V(sec[j][0], y0, sec[j][1]);
    const b1 = V(sec[j][0], y1, sec[j][1]);
    const na = vn(i, i);
    const nb = vn(j, i);
    t.tri(a0, b0, b1, na, nb, nb, look);
    t.tri(a0, b1, a1, na, nb, na, look);
  }
  const down = V(0, -1, 0);
  const c = V(cx, y0, cz);
  for (let i = 0; i < n; i++) t.tri(c, V(sec[(i + 1) % n][0], y0, sec[(i + 1) % n][1]), V(sec[i][0], y0, sec[i][1]), down, down, down, look);
}

/** Simetrik kanat kesiti (ön +z): veter c, en kalın yer th; nokta sayısı ayrıntıya göre. */
function airfoil(c: number, th: number, q: number, z0 = 0): [number, number][] {
  const st = q === 1 ? [0.04, 0.12, 0.25, 0.42, 0.62, 0.82, 1] : [0.2, 0.55, 1];
  // NACA 00xx kalınlık dağılımı (yarı kalınlık, en çok 0,5·th); arka kenar 4 mm küt
  const half = (u: number) => Math.max(0.002 / th, 5 * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4));
  const right: [number, number][] = st.map((u) => [-half(u) * th, z0 + c / 2 - u * c]);
  const left: [number, number][] = st.slice().reverse().map((u) => [half(u) * th, z0 + c / 2 - u * c]);
  return [[0, z0 + c / 2], ...right, ...left];
}

// ---------------------------------------------------------------- renkler

const METAL = { color: 0x3c3c41, shine: 1 };
const BRASS = { color: 0x9b8f67, shine: 1.6 };
const STEEL = { color: 0x8d9094, shine: 1.6 };
const NOZZLE = { color: 0x232325, shine: 0.6 };
const BARREL = { color: 0x2c2c30, shine: 1.3 };

/** Bomba ülkesi: boya, kuyruk, burun. */
type BombStyle = 'us' | 'uk' | 'de' | 'su' | 'jpn' | 'jpa';

export function bombStyle(id: string, nation: string | null): BombStyle {
  if (id.startsWith('sc')) return 'de';
  if (id.startsWith('fab')) return 'su';
  if (id.startsWith('jpa')) return 'jpa';
  if (id.startsWith('jp')) return 'jpn';
  return nation === 'uk' || nation === 'ukd' || nation === 'ukn' ? 'uk' : 'us';
}

interface BombPaint {
  body: number;
  /** Renk bantları: burundan oran [başı, sonu, renk]. */
  bands: [number, number, number][];
  tail: 'box' | 'ring';
  nose: 'fuze' | 'round';
  /** Askı: iki kulak (ABD, İngiliz, Sovyet), tek kuşak (Alman), iki kuşak (Japon). */
  hang: 'lugs' | 'band' | 'bands';
  prof: Prof;
}

const YELLOW = 0xc9a42c;
// Profiller: [burundan oran, yarıçap oranı]; tapa ve kuyruk ayrı
const GP: Prof = [[0.05, 0.16], [0.06, 0.34], [0.09, 0.58], [0.13, 0.77], [0.18, 0.9], [0.24, 0.975], [0.3, 1], [0.56, 1], [0.6, 0.985], [0.67, 0.88], [0.75, 0.7], [0.82, 0.55], [0.86, 0.5]];
const SC: Prof = [[0, 0], [0.008, 0.3], [0.03, 0.56], [0.07, 0.78], [0.12, 0.92], [0.18, 0.985], [0.24, 1], [0.54, 1], [0.6, 0.97], [0.68, 0.84], [0.76, 0.66], [0.83, 0.5], [0.85, 0.47]];
const FAB: Prof = [[0.05, 0.13], [0.08, 0.34], [0.13, 0.58], [0.19, 0.78], [0.26, 0.92], [0.33, 0.99], [0.38, 1], [0.6, 1], [0.66, 0.95], [0.74, 0.8], [0.82, 0.62], [0.87, 0.52]];
const JPB: Prof = [[0.05, 0.15], [0.07, 0.36], [0.11, 0.6], [0.16, 0.8], [0.22, 0.93], [0.28, 0.99], [0.33, 1], [0.55, 1], [0.6, 0.97], [0.68, 0.84], [0.77, 0.64], [0.85, 0.47], [0.88, 0.42]];

const BOMB: Record<BombStyle, BombPaint> = {
  // ABD: zeytin yeşili, dolu bombada burun ve kuyrukta sarı bant (1942'den)
  us: { body: 0x4d4f35, bands: [[0.165, 0.195, YELLOW], [0.535, 0.56, YELLOW]], tail: 'box', nose: 'fuze', hang: 'lugs', prof: GP },
  // İngiliz: koyu yeşil, burunda kırmızı bant (dolu)
  uk: { body: 0x37432f, bands: [[0.14, 0.17, 0xa3332b]], tail: 'box', nose: 'fuze', hang: 'lugs', prof: GP },
  // Alman SC: gri yeşil, kuyruk konisinde sarı şeritler (yarıçapta, kanatçıkların arasında)
  de: { body: 0x62665a, bands: [], tail: 'ring', nose: 'round', hang: 'band', prof: SC },
  su: { body: 0x5a625a, bands: [], tail: 'box', nose: 'fuze', hang: 'lugs', prof: FAB },
  jpn: { body: 0x50555a, bands: [], tail: 'ring', nose: 'fuze', hang: 'bands', prof: JPB },
  jpa: { body: 0x5f604d, bands: [], tail: 'ring', nose: 'fuze', hang: 'bands', prof: JPB },
};

/** Profil oranlarını gerçek ölçüye çevir (z burundan geriye). */
const scaleProf = (prof: Prof, L: number, R: number): Prof => prof.map(([f, r]) => [L / 2 - f * L, r * R]);

/** Uzak görünüşte profilin seyrek hâli: uçlar ve en geniş yerin iki ucu. */
function thinProf(prof: Prof): Prof {
  if (prof.length <= 6) return prof;
  const keep = new Set([0, prof.length - 1]);
  const max = Math.max(...prof.map((p) => p[1]));
  const wide = prof.map((p, i) => (p[1] >= max * 0.97 ? i : -1)).filter((i) => i >= 0);
  keep.add(wide[0]);
  keep.add(wide[wide.length - 1]);
  keep.add(Math.round(wide[0] / 2));
  keep.add(Math.round((wide[wide.length - 1] + prof.length - 1) / 2));
  return prof.filter((_, i) => keep.has(i));
}

/** Kanatçıklar (X düzeni: askıya ve yere çarpmasın): kökü eksende, dış ucu rTip; ön kenar geriye yatık. */
function fins(t: Tris, rTip: number, zFront: number, zBack: number, sweep: number, w: number, look: Look, q: number, rRoot = 0): void {
  for (let k = 0; k < (q === 2 ? 2 : 4); k++) {
    const a = Math.PI / 4 + (k * Math.PI) / 2;
    const U = V(Math.sin(a), Math.cos(a), 0);
    // Uzakta iki çapraz levha (eksenden iki yana)
    const r0 = q === 2 ? -rTip : rRoot;
    const pts: [number, number][] = q === 2
      ? [[r0, zBack], [rTip, zBack], [rTip, zFront - sweep], [r0, zFront - sweep]]
      : [[r0, zBack], [rTip, zBack], [rTip, zFront - sweep], [r0, zFront]];
    plate(t, pts, V(0, 0, 0), U, V(0, 0, 1), q === 2 ? 0 : w, look);
  }
}

/** Askı kulağı (halka) tepede; z'de, gövdenin yarıçapı R. */
function lug(t: Tris, z: number, R: number, q: number): void {
  const r = THREE.MathUtils.clamp(R * 0.09, 0.016, 0.03);
  if (q !== 1) {
    box(t, 0, R + r * 0.7, z, r * 0.5, r * 1.6, r * 2, METAL);
    return;
  }
  const g = new THREE.TorusGeometry(r, r * 0.26, 4, 10).rotateY(Math.PI / 2).translate(0, R + r * 0.8, z).toNonIndexed();
  const p = g.getAttribute('position');
  const n = g.getAttribute('normal');
  const a = [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)];
  const b = [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)];
  for (let i = 0; i < p.count; i += 3) {
    for (let j = 0; j < 3; j++) {
      a[j].fromBufferAttribute(p, i + j);
      b[j].fromBufferAttribute(n, i + j);
    }
    t.tri(a[0], a[1], a[2], b[0], b[1], b[2], METAL);
  }
  box(t, 0, R + 0.002, z, r * 0.9, r * 0.5, r * 2.6, METAL);
}

/** Bomba (askısız): gövde, tapa, kuyruk, askı kulakları ya da kuşakları. */
function bomb(t: Tris, style: BombStyle, L: number, R: number, q: number): void {
  const s = BOMB[style];
  const seg = q === 1 ? 20 : q === 0 ? 8 : 6;
  const paint = { color: s.body, shine: 0.45 };
  const zOf = (f: number) => L / 2 - f * L;
  const bandAt = (z: number) => s.bands.find(([b0, b1]) => z <= zOf(b0) && z >= zOf(b1));
  let prof = scaleProf(s.prof, L, R);
  const tailEnd = prof[prof.length - 1];
  // Kuyruk ucu: konik başlık (kuyruk tapası) ya da düz kapak
  prof = [...prof, [tailEnd[0] - R * 0.08, tailEnd[1] * 0.7], [tailEnd[0] - R * 0.16, 0]];
  if (q === 2) prof = thinProf(prof);
  else if (q === 1) prof = cut(prof, s.bands.flatMap(([b0, b1]) => [zOf(b0), zOf(b1)]));
  const nose = prof[0];
  if (s.nose === 'fuze' && nose[1] > 0) prof = [[nose[0], 0], ...prof];
  const coneStart = zOf(style === 'de' ? 0.6 : 0.62);
  revolve(t, prof, {
    seg, sharp: s.nose === 'fuze' ? [1, prof.length - 3] : [prof.length - 3],
    look: (z, a) => {
      const b = q === 1 ? bandAt(z) : undefined;
      if (b) return { color: b[2], shine: 0.45 };
      // Alman SC: kuyruk konisinde tepe, alt ve yanlarda sarı şerit (kanatçıklar 45°'de)
      if (style === 'de' && q === 1 && z < coneStart && z > tailEnd[0]) {
        const m = a % (Math.PI / 2);
        if (m < 0.2 || m > Math.PI / 2 - 0.2) return { color: YELLOW, shine: 0.45 };
      }
      return paint;
    },
  });
  // Burun tapası ve kanatçıklı kurma pervanesi (ABD, İngiliz, Sovyet, Japon)
  const zn = nose[0];
  if (s.nose === 'fuze' && q !== 2) {
    const fr = nose[1];
    const fl = L * 0.05;
    revolve(t, [[zn + fl, 0], [zn + fl, fr * 0.42], [zn + fl * 0.7, fr * 0.7], [zn + fl * 0.25, fr * 0.92], [zn, fr * 0.95]], {
      seg: q === 1 ? 12 : 6, sharp: [1, 4], look: BRASS,
    });
    if (q === 1) {
      // Kurma teli: askının önünden gövdenin sırtı boyunca tapanın pervanesine (bomba düşünce tel askıda kalır, pervane döner)
      const body = scaleProf(s.prof, L, R);
      const wire = [0.23, 0.17, 0.12, 0.085, 0.06].map((f) => V(0, profR(body, zOf(f)) + 0.012, zOf(f)));
      wire.push(V(0, fr * 0.75, zn + fl * 0.5));
      for (let i = 0; i < wire.length - 1; i++) tube(t, wire[i], wire[i + 1], 0.0025, 0.0025, 4, STEEL, false);
      const zv = zn + fl * 0.55;
      for (const sg of [-1, 1]) {
        const tw = 0.45 * sg;
        plate(t, [[fr * 0.5, -fl * 0.12], [fr * 2.6, -fl * 0.16], [fr * 2.6, fl * 0.16], [fr * 0.5, fl * 0.12]], V(0, 0, zv), V(sg, 0, 0), V(0, Math.sin(tw), Math.cos(tw)), 0.002, STEEL);
      }
    }
  }
  if (q === 2) {
    fins(t, R * 0.95, zOf(0.66), zOf(1), 0, 0, paint, 2);
    return;
  }
  // Kuyruk: X düzeninde dört kanatçık; kutu (kare, kenarları yatay ve dikey) ya da halka destek
  const wFin = Math.max(0.004, R * 0.025);
  const zf0 = zOf(style === 'de' ? 0.58 : 0.62);
  const zf1 = zOf(1);
  const finLook = { color: s.body, shine: 0.4 };
  if (s.tail === 'box') {
    const h = R * 0.95;
    fins(t, h * Math.SQRT2, zf0, zf1, L * 0.06, wFin, finLook, q);
    const zb = zOf(style === 'su' ? 0.8 : 0.83);
    const sides: [THREE.Vector3, THREE.Vector3][] = [[V(0, h, 0), V(1, 0, 0)], [V(0, -h, 0), V(1, 0, 0)], [V(h, 0, 0), V(0, 1, 0)], [V(-h, 0, 0), V(0, 1, 0)]];
    for (const [o, U] of sides) plate(t, [[-h, zf1], [h, zf1], [h, zb], [-h, zb]], o, U, V(0, 0, 1), wFin, finLook);
    // İç çapraz destekler (kutunun ön kenarında)
    if (q === 1) for (const [o, U] of sides) plate(t, [[-h * 0.98, zb - L * 0.012], [h * 0.98, zb - L * 0.012], [h * 0.98, zb], [-h * 0.98, zb]], o, U, V(0, 0, 1), wFin * 2.2, finLook);
  } else {
    const rr = R * 0.93;
    fins(t, rr, zf0, zf1, L * 0.05, wFin, finLook, q);
    const zr = zOf(0.86);
    const th = Math.max(0.004, R * 0.03);
    revolve(t, [[zr, rr + th], [zf1, rr + th], [zf1, rr - th], [zr, rr - th], [zr, rr + th]], { seg, sharp: [0, 1, 2, 3, 4], look: finLook });
    // Alman SC 250 ve üstü: kanatçık köklerinde ikinci (iç) destek çemberi
    if (style === 'de' && q === 1 && R > 0.15) {
      const zi = zOf(0.93);
      revolve(t, [[zi, R * 0.62], [zi - L * 0.02, R * 0.62], [zi - L * 0.02, R * 0.58], [zi, R * 0.58], [zi, R * 0.62]], { seg: 12, sharp: [0, 1, 2, 3, 4], look: finLook });
    }
  }
  // Kanatçık takımının gövdeye bağlandığı bilezik
  if (q === 1) {
    const zc = coneStart + L * 0.01;
    const rb = (z: number) => profR(prof, z);
    revolve(t, [[zc + L * 0.012, rb(zc + L * 0.012) - 0.002], [zc + L * 0.006, rb(zc) + R * 0.025], [zc - L * 0.006, rb(zc) + R * 0.025], [zc - L * 0.012, rb(zc - L * 0.012) - 0.002]], { seg, look: { color: s.body, shine: 0.6 } });
    // Kuyruk tapası ve kurma kanatçıkları (arkadan görünür)
    const zt = tailEnd[0] - R * 0.3;
    tube(t, V(0, 0, tailEnd[0] - R * 0.1), V(0, 0, zt), R * 0.14, R * 0.12, 8, BRASS);
    if (s.nose === 'fuze') for (const sg of [-1, 1]) plate(t, [[R * 0.08, -R * 0.03], [R * 0.36, -R * 0.04], [R * 0.36, R * 0.04], [R * 0.08, R * 0.03]], V(0, 0, zt - R * 0.03), V(0, sg, 0), V(0.4 * sg, 0, 0.92), 0.002, STEEL);
  }
  // Askı: kulaklar ya da kuşak(lar)
  if (s.hang === 'lugs') {
    const d = THREE.MathUtils.clamp(L * 0.11, 0.17, 0.38);
    const zc = zOf(0.4);
    lug(t, zc + d, R, q);
    lug(t, zc - d, R, q);
  } else {
    const zs = s.hang === 'band' ? [zOf(0.4)] : [zOf(0.3), zOf(0.52)];
    for (const zb of zs) {
      if (q === 1) revolve(t, [[zb + L * 0.018, R * 0.995], [zb + L * 0.015, R * 1.025], [zb - L * 0.015, R * 1.025], [zb - L * 0.018, R * 0.995]], { seg, look: METAL });
      lug(t, zb, R * 1.02, q);
    }
  }
  // Alman SC: yan tapa (gövdenin sağında, enine elektrikli tapanın başı)
  if (style === 'de' && q === 1) {
    const zt = zOf(0.33);
    tube(t, V(-R * 0.96, 0, zt), V(-R * 1.03, 0, zt), R * 0.11, R * 0.1, 10, BRASS);
  }
}

/** Yakıt tankı biçimleri. */
const TANK: Prof = [[0, 0], [0.012, 0.25], [0.035, 0.47], [0.07, 0.66], [0.12, 0.81], [0.19, 0.92], [0.28, 0.985], [0.38, 1], [0.5, 0.985], [0.62, 0.93], [0.73, 0.82], [0.83, 0.65], [0.91, 0.44], [0.97, 0.2], [1, 0.05], [1, 0]];
const JET_TANK: Prof = [[0, 0], [0.01, 0.2], [0.035, 0.42], [0.08, 0.66], [0.15, 0.85], [0.23, 0.96], [0.3, 1], [0.62, 1], [0.7, 0.96], [0.8, 0.82], [0.9, 0.58], [0.97, 0.3], [1, 0.12], [1, 0]];
const TIP_TANK: Prof = [[0, 0], [0.012, 0.18], [0.04, 0.4], [0.09, 0.64], [0.16, 0.84], [0.25, 0.96], [0.33, 1], [0.66, 1], [0.75, 0.95], [0.85, 0.8], [0.93, 0.56], [0.98, 0.3], [1, 0.1], [1, 0]];

/** F-104'ün kanat ucu (170 galon) ve kanat altı (195 galon) tankı: uzun sivri burun, sivrilen kuyruk (fotoğraftan ölçüldü). */
const STAR_TANK: Prof = [[0, 0], [0.005, 0.15], [0.038, 0.32], [0.09, 0.55], [0.146, 0.73], [0.222, 0.885], [0.28, 0.96], [0.37, 1], [0.56, 1], [0.656, 0.965], [0.75, 0.84], [0.844, 0.59], [0.89, 0.42], [0.94, 0.25], [1, 0.04], [1, 0]];
const STAR_TANKS = new Set(['tip500', 'tank575']);

export interface StoreColors {
  /** Uçağın alt rengi (askı, tank, gondol). */
  under: number;
  /** Çıplak metal tank (ABD). */
  metalTanks: boolean;
}

const darker = (c: number, k: number) => new THREE.Color(c).multiplyScalar(k).getHex();

/**
 * İngiliz gövde altı tankı (Spitfire'ın "slipper" tankı, Meteor'un karın tankı): askısız, gövdeye yaslı yassı tank (2026-12-19;
 * yuvarlak tank askıda sarkıyor, Spitfire'da duruşta yere değiyordu). Attacker'ınki zaten yassı (tank850).
 */
export function slipperTank(st: StoreDef, kind: HardpointKind, nation: string | null): boolean {
  return st.kind === 'tank' && kind === 'center' && st.id !== 'tank850' && (nation === 'uk' || nation === 'ukd' || nation === 'ukn');
}

/** Tankın biçimi: kesit ölçeği ve tepe yüksekliği (yassı karın tankı ekseni yukarı kayar, askısı kısa kalır). */
function tankShape(id: string, slipper = false): { prof: Prof; sx: number; sy: number } {
  if (slipper) return { prof: TANK, sx: 1.4, sy: 0.5 };
  if (id === 'tank850') return { prof: TANK, sx: 1.3, sy: 0.62 };
  if (id === 'tank450') return { prof: JET_TANK, sx: 1, sy: 1 };
  if (id === 'tip550') return { prof: TIP_TANK, sx: 1, sy: 1 };
  if (STAR_TANKS.has(id)) return { prof: STAR_TANK, sx: 1, sy: 1 };
  return { prof: TANK, sx: 1, sy: 1 };
}

function tank(t: Tris, st: StoreDef, L: number, R: number, q: number, col: StoreColors, slipper = false): void {
  const { prof: p0, sx, sy } = tankShape(st.id, slipper);
  const cy = (1 - sy) * R;
  const metal = col.metalTanks;
  const paint = metal ? { color: 0xb3b7bb, shine: 1.5 } : { color: col.under, shine: 0.6 };
  const seam = metal ? { color: 0x83878c, shine: 1.2 } : { color: darker(col.under, 0.82), shine: 0.5 };
  const seg = q === 1 ? 22 : q === 0 ? 8 : 6;
  let prof = scaleProf(p0, L, R);
  if (q === 2) prof = thinProf(prof);
  const girth = [0.3, 0.64].map((f) => L / 2 - f * L);
  if (q === 1 && metal) prof = cut(prof, girth.flatMap((z) => [z + 0.012, z - 0.012]));
  revolve(t, prof, {
    seg, sx, sy, cy, sharp: [prof.length - 2],
    look: (z) => (q === 1 && metal && girth.some((g) => Math.abs(z - g) < 0.012) ? seam : paint),
  });
  if (q === 2) return;
  const rAt = (z: number) => profR(prof, z);
  if (q === 1) {
    // Birleşme flanşı (iki yarım: yatay düzlemde) ya da çevre dikişleri (ABD)
    if (!metal) {
      const steps = prof.filter(([, r]) => r > 0.01);
      const out = 0.013;
      // Sol ve sağ şerit (parça parça: dış hat dışbükey değil)
      for (const sg of [-1, 1]) {
        for (let i = 0; i < steps.length - 1; i++) {
          const [za, ra] = steps[i];
          const [zb, rb] = steps[i + 1];
          plate(t, [[sg * (ra * sx - 0.01), za], [sg * (ra * sx + out), za], [sg * (rb * sx + out), zb], [sg * (rb * sx - 0.01), zb]], V(0, cy, 0), V(1, 0, 0), V(0, 0, 1), 0.007, seam);
        }
      }
    }
    // Dolum kapağı (tepede, önde) ve havalandırma borusu (arkada)
    const zc = L / 2 - L * 0.24;
    const top = cy + rAt(zc) * sy;
    tube(t, V(0, top - 0.01, zc), V(0, top + 0.022, zc), 0.045, 0.04, 12, seam);
    tube(t, V(0, top + 0.022, zc), V(0, top + 0.03, zc), 0.028, 0.02, 10, METAL);
    const zv = -L / 2 + L * 0.1;
    tube(t, V(0, cy + rAt(zv) * sy - 0.01, zv), V(0, cy + rAt(zv) * sy + 0.035, zv - 0.05), 0.008, 0.008, 5, METAL);
    // Yakıt ve hava borusu: askının arkasından tankın sırtına (dirsekli)
    if (st.id !== 'tip550' && st.id !== 'tip500' && !slipper) {
      const zp = L * 0.07 - THREE.MathUtils.clamp(L * 0.3, 0.34, 1.1) * 0.3;
      const y0 = cy + rAt(zp) * sy;
      const a = V(0.035, y0 + 0.1, zp);
      const b = V(0.05, y0 + 0.03, zp - 0.06);
      tube(t, a, b, 0.012, 0.012, 6, METAL);
      tube(t, b, V(0.05, y0 - 0.01, zp - 0.07), 0.016, 0.016, 6, METAL);
    }
  }
  // F-104 tankı: kuyrukta iki yatay kanatçık; uçtakinde ayrıca yüksek dik kanatçık ve altında kısa bir tane
  if (STAR_TANKS.has(st.id)) {
    const zt = (f: number) => L / 2 - f * L;
    const fin = (u: THREE.Vector3, h: number, f0: number, f1: number, f2: number, f3: number) =>
      plate(t, [[0.03, zt(f3)], [h, zt(f2)], [h, zt(f1)], [0.03, zt(f0)]], V(0, 0, 0), u, V(0, 0, 1), q === 2 ? 0 : 0.016, paint);
    for (const s of [1, -1]) fin(V(s, 0, 0), 0.36, 0.875, 0.93, 0.985, 0.998);
    if (st.id === 'tip500') {
      fin(V(0, 1, 0), 0.48, 0.885, 0.912, 0.985, 1.012);
      if (q !== 2) fin(V(0, -1, 0), 0.22, 0.89, 0.9, 0.98, 1);
    }
  }
  // Jet tankı: kuyrukta dört küçük kanatçık
  if (st.id === 'tank450' && !slipper) fins(t, R * 1.35, -L / 2 + L * 0.2, -L / 2 + L * 0.01, L * 0.08, Math.max(0.006, R * 0.025), paint, q);
}

/** Roketler: gerçek ölçü (RS-82: 82 mm, 0,6 m; RP-3: 76 mm motor, 60 lb harp başlığı 152 mm; HVAR: 127 mm, 1,73 m). */
interface RocketDef { L: number; head: Prof; motor: Prof; headLook: Look; motorLook: Look; band?: [number, number, number]; fin: { r: number; c: number; sweep: number }; bodyR: number; topR: number }
const ROCKET_DEFS: Record<string, RocketDef> = {
  rs82: {
    L: 0.66, bodyR: 0.041, topR: 0.041,
    head: [[0, 0], [0, 0.007], [0.025, 0.011], [0.03, 0.02], [0.06, 0.031], [0.1, 0.038], [0.14, 0.041]],
    motor: [[0.14, 0.041], [0.6, 0.041], [0.635, 0.036], [0.635, 0.02], [0.66, 0.017], [0.66, 0]],
    headLook: { color: 0x707262, shine: 0.6 }, motorLook: { color: 0x4b5446, shine: 0.6 },
    fin: { r: 0.1, c: 0.13, sweep: 0.0 },
  },
  rp3: {
    L: 1.4, bodyR: 0.038, topR: 0.076,
    head: [[0, 0], [0, 0.02], [0.03, 0.046], [0.08, 0.068], [0.13, 0.076], [0.33, 0.076], [0.36, 0.07], [0.37, 0.04]],
    motor: [[0.37, 0.038], [1.37, 0.038], [1.39, 0.03], [1.39, 0.018], [1.4, 0.017], [1.4, 0]],
    headLook: { color: 0x3f4739, shine: 0.5 }, motorLook: { color: 0x7d7f77, shine: 0.7 },
    fin: { r: 0.13, c: 0.25, sweep: 0.0 },
  },
  hvar: {
    L: 1.73, bodyR: 0.0635, topR: 0.0635,
    head: [[0, 0], [0, 0.012], [0.04, 0.03], [0.1, 0.05], [0.16, 0.06], [0.22, 0.0635], [0.42, 0.0635]],
    motor: [[0.42, 0.0635], [1.67, 0.0635], [1.7, 0.055], [1.7, 0.03], [1.73, 0.028], [1.73, 0]],
    headLook: { color: 0x4d4f35, shine: 0.45 }, motorLook: { color: 0x8a8d91, shine: 0.8 }, band: [0.28, 0.31, YELLOW],
    fin: { r: 0.155, c: 0.27, sweep: 0.05 },
  },
};
const rocketDef = (id: string) => ROCKET_DEFS[id] ?? ROCKET_DEFS.hvar;

function rocket(t: Tris, st: StoreDef, q: number): void {
  const d = rocketDef(st.id);
  const z = (s: number) => d.L / 2 - s;
  const seg = q === 1 ? 12 : q === 0 ? 6 : 5;
  const toZ = (p: Prof): Prof => p.map(([s, r]) => [z(s), r]);
  let head = toZ(d.head);
  let motor = toZ(d.motor);
  if (q === 2) {
    head = [head[0], head[head.length - 1]];
    motor = [motor[0], motor[motor.length - 2], motor[motor.length - 1]];
  }
  const band = d.band;
  if (band && q === 1) head = cut(head, [z(band[0]), z(band[1])]);
  revolve(t, head, { seg, sharp: [1], look: (zz) => (band && q === 1 && zz <= z(band[0]) && zz >= z(band[1]) ? { color: band[2], shine: 0.45 } : d.headLook) });
  revolve(t, motor, { seg, sharp: [motor.length - 4, motor.length - 3, motor.length - 2], look: (zz) => (zz < z(d.L - 0.03) ? NOZZLE : d.motorLook) });
  fins(t, d.fin.r, z(d.L - d.fin.c - 0.03), z(d.L - 0.03), d.fin.sweep, 0.004, d.motorLook, q, d.bodyR * 0.8);
}

/** Top gondolları: kaporta, namlu, ağız freni ya da alev gizleyici, kovan atma oluğu. */
interface PodDef { L: number; prof: Prof; sx: number; barrel: { len: number; r: number }; muzzle: { len: number; r: number; brake: boolean } }
const POD_DEFS: Record<string, PodDef> = {
  // MG 151/20 kanat altı gondolu (Bf 109 G, Fw 190): kısa, oval kesitli kaporta
  pod151: { L: 1.35, sx: 0.88, prof: [[0, 0.03], [0.02, 0.07], [0.08, 0.105], [0.18, 0.13], [0.32, 0.14], [0.9, 0.14], [1.1, 0.12], [1.25, 0.08], [1.35, 0.03], [1.35, 0]], barrel: { len: 0.42, r: 0.02 }, muzzle: { len: 0.07, r: 0.027, brake: false } },
  // MK 101 (Hs 129 B-2/R2): gövde altında uzun gondol, uzun namlu ve ağız freni
  pod101: { L: 1.75, sx: 1.15, prof: [[0, 0.04], [0.03, 0.08], [0.1, 0.12], [0.22, 0.15], [0.4, 0.16], [1.2, 0.16], [1.45, 0.13], [1.65, 0.07], [1.75, 0.03], [1.75, 0]], barrel: { len: 0.95, r: 0.03 }, muzzle: { len: 0.16, r: 0.048, brake: true } },
  // Vickers S (Hurricane IID): uzun ince kaporta, küt burun, uzun namlu
  podvs: { L: 1.75, sx: 1, prof: [[0, 0.035], [0.015, 0.075], [0.05, 0.105], [0.12, 0.125], [0.22, 0.13], [1.35, 0.13], [1.55, 0.11], [1.7, 0.06], [1.75, 0.02], [1.75, 0]], barrel: { len: 0.7, r: 0.026 }, muzzle: { len: 0.11, r: 0.034, brake: false } },
};
const podDef = (id: string) => POD_DEFS[id] ?? POD_DEFS.pod151;

function gunpod(t: Tris, st: StoreDef, R: number, q: number, col: StoreColors): void {
  const d = podDef(st.id);
  const k = R / Math.max(...d.prof.map((p) => p[1]));
  const total = d.L + d.barrel.len + d.muzzle.len;
  const z0 = -total / 2 + d.L;
  const paint = { color: col.under, shine: 0.6 };
  const seg = q === 1 ? 18 : q === 0 ? 8 : 6;
  let prof: Prof = [[z0, 0], ...d.prof.map(([s, r]): [number, number] => [z0 - s, r * k])];
  const seams = [z0 - d.L * 0.2, z0 - d.L * 0.7];
  if (q === 2) prof = thinProf(prof);
  else if (q === 1) prof = cut(prof, seams.flatMap((z) => [z + 0.006, z - 0.006]));
  const seamLook = { color: darker(col.under, 0.72), shine: 0.5 };
  revolve(t, prof, { seg, sx: d.sx, sharp: [1, prof.length - 2], look: (z) => (q === 1 && seams.some((s) => Math.abs(z - s) < 0.006) ? seamLook : paint) });
  // Namlu ve ağzı
  const zm = z0 + d.barrel.len;
  if (q === 2) {
    box(t, 0, 0, z0 + (d.barrel.len + d.muzzle.len) / 2, d.barrel.r * 2, d.barrel.r * 2, d.barrel.len + d.muzzle.len, BARREL);
    return;
  }
  tube(t, V(0, 0, z0 - 0.02), V(0, 0, zm), d.barrel.r, d.barrel.r * 0.92, q === 1 ? 10 : 5, BARREL);
  if (d.muzzle.brake && q === 1) {
    // Ağız freni: iki halka arasında yarıklar
    tube(t, V(0, 0, zm), V(0, 0, zm + d.muzzle.len * 0.35), d.muzzle.r, d.muzzle.r, 12, BARREL);
    tube(t, V(0, 0, zm + d.muzzle.len * 0.35), V(0, 0, zm + d.muzzle.len * 0.6), d.muzzle.r * 0.62, d.muzzle.r * 0.62, 10, NOZZLE);
    tube(t, V(0, 0, zm + d.muzzle.len * 0.6), V(0, 0, zm + d.muzzle.len), d.muzzle.r, d.muzzle.r * 0.92, 12, BARREL);
  } else tube(t, V(0, 0, zm), V(0, 0, zm + d.muzzle.len), d.muzzle.r, d.muzzle.r * 0.9, q === 1 ? 10 : 5, BARREL);
  if (q === 1) {
    // Namlunun kaportaya girdiği bilezik, kovan atma oluğu (altta), erişim kapağı (yanda)
    tube(t, V(0, 0, z0 + 0.01), V(0, 0, z0 - 0.03), d.barrel.r * 1.7, d.barrel.r * 1.7, 12, METAL);
    const zs = z0 - d.L * 0.55;
    box(t, 0, -R * 0.97, zs, R * 0.32, R * 0.12, d.L * 0.14, NOZZLE);
    for (const sg of [-1, 1]) plate(t, [[-d.L * 0.12, -R * 0.2], [d.L * 0.12, -R * 0.2], [d.L * 0.12, R * 0.18], [-d.L * 0.12, R * 0.18]], V(sg * R * d.sx * 0.99, 0, z0 - d.L * 0.42), V(0, 0, 1), V(0, 1, 0), 0.005, { color: darker(col.under, 0.88), shine: 0.6 });
  }
}

/** Askının ölçüleri: yükün tepesi (askının alt ucu) ve uçağın yüzeyi (askının üst ucu, 5 cm içeride). */
export interface Mount {
  kind: HardpointKind;
  /** Gövdeye yaslı yassı tank (slipperTank): askı yok. */
  slipper?: boolean;
  /** Direk uçağın modelinde (G.91): yalnız kilit ve direğin altından inen yalpa destekleri çizilir. */
  own?: boolean;
  /** Yükle yüzey arası (models.ts hardpointSlots: gövde altı 0,12, kanat altı ve ray 0,1 m). */
  gap: number;
  /** Yerleşimdeki yarıçap (yükün zarfı). */
  R: number;
  L: number;
  /**
   * Askının üst ucu (yükün ekseninden): uçağın yüzeyi askının önünde, ortasında ve arkasında yoklanır, en yükseğinin 5 cm
   * içi (kanadın alt yüzü hücum kenarına doğru kalkar: sabit yükseklikte askının ön ucu havada kalıyordu). Yoksa R + gap + 0,05.
   */
  top?: number;
}

/** Askının boyu ve yükün ortasına göre yeri (z): yoklama da bunu kullanır. */
export function pylonSpan(st: StoreDef, m: Mount): { z0: number; z1: number } | null {
  if (m.kind === 'tip' || m.kind === 'bay') return null;
  if (st.kind === 'rocket') {
    const d = rocketDef(st.id);
    if (st.id === 'hvar') return { z0: d.L / 2 - 1.32 - 0.08, z1: d.L / 2 - 0.52 + 0.08 };
    const r0 = st.id === 'rs82' ? -0.12 : 0.1;
    const r1 = st.id === 'rs82' ? d.L + 0.1 : d.L + 0.15;
    const len = r1 - r0;
    return { z0: d.L / 2 - (r0 + len * 0.78) - 0.09, z1: d.L / 2 - (r0 + len * 0.18) + 0.09 };
  }
  if (st.kind === 'gunpod') {
    const d = podDef(st.id);
    const z0 = -(d.L + d.barrel.len + d.muzzle.len) / 2 + d.L;
    const c = d.L * 0.72;
    const zc = z0 - d.L * 0.48;
    return { z0: zc - c / 2, z1: zc + c / 2 };
  }
  const { c, zc } = pylonChord(st, m);
  return { z0: zc - c / 2, z1: zc + c / 2 };
}

function pylonChord(st: StoreDef, m: Mount): { c: number; zc: number } {
  const c = THREE.MathUtils.clamp(m.L * (st.kind === 'tank' ? 0.3 : 0.34), 0.34, m.kind === 'center' ? 1.3 : 1.1);
  return { c, zc: m.L * (st.kind === 'tank' ? 0.07 : 0.1) };
}

/** Askı (pilon), kilit ve yalpa destekleri; roketlerde ray ya da ayaklar; gondollarda geniş kaporta. */
function pylon(t: Tris, st: StoreDef, m: Mount, q: number, col: StoreColors): void {
  if (m.kind === 'tip' || m.kind === 'bay' || m.slipper) return;
  const yTop = m.top ?? m.R + m.gap + 0.05;
  const paint = { color: darker(col.under, 0.94), shine: 0.55 };
  if (st.kind === 'rocket') {
    const d = rocketDef(st.id);
    const z = (s: number) => d.L / 2 - s;
    if (st.id === 'hvar') {
      // Sıfır boylu rampa: önde ve arkada birer ayak, altında roketin kulağını tutan pabuç
      for (const s of [0.52, 1.32]) {
        const zc = z(s);
        if (q === 2) {
          box(t, 0, (d.topR + yTop) / 2, zc, 0.03, yTop - d.topR, 0.12, paint);
          continue;
        }
        prism(t, airfoil(0.16, 0.035, q, zc), d.topR + 0.025, yTop, paint);
        box(t, 0, d.topR + 0.014, zc, 0.034, 0.024, 0.07, METAL);
      }
      return;
    }
    // Ray (RS-82 ve RP-3): roketin üstünde boylu boyunca, iki ayakla kanada bağlı
    const yr = d.topR + 0.012;
    const r0 = st.id === 'rs82' ? -0.12 : 0.1;
    const r1 = st.id === 'rs82' ? d.L + 0.1 : d.L + 0.15;
    const zc = (z(r0) + z(r1)) / 2;
    const len = r1 - r0;
    box(t, 0, yr + 0.012, zc, 0.034, 0.024, len, paint);
    if (q === 1) {
      box(t, 0, yr - 0.002, zc, 0.05, 0.006, len * 0.98, METAL);
      // Roketi raya asan iki eyer (RP-3 motor borusu harp başlığından ince)
      for (const s of st.id === 'rp3' ? [0.62, 1.2] : [0.2, 0.5]) box(t, 0, (d.bodyR + yr) / 2, z(s), 0.028, yr - d.bodyR + 0.004, 0.05, METAL);
    }
    for (const s of [r0 + len * 0.18, r0 + len * 0.78]) {
      if (q === 2) box(t, 0, (yr + yTop) / 2, z(s), 0.03, yTop - yr, 0.12, paint);
      else prism(t, airfoil(0.18, 0.032, q, z(s)), yr + 0.02, yTop, paint);
    }
    return;
  }
  // Gondol: geniş, uzun kaporta (top kanadın altına neredeyse yapışık)
  if (st.kind === 'gunpod') {
    const d = podDef(st.id);
    const total = d.L + d.barrel.len + d.muzzle.len;
    const z0 = -total / 2 + d.L;
    const c = d.L * 0.72;
    const zc = z0 - d.L * 0.48;
    const y0 = m.R * 0.75;
    if (q === 2) box(t, 0, (y0 + yTop) / 2, zc, m.R * 0.9, yTop - y0, c, paint);
    else prism(t, airfoil(c, m.R * 0.95, q, zc), y0, yTop, { color: col.under, shine: 0.6 });
    return;
  }
  // Bomba ve tank askısı: profilli gövde; altında kilit, önünde ve arkasında yalpa destekleri
  const { sy, sx } = st.kind === 'tank' ? tankShape(st.id) : { sy: 1, sx: 1 };
  const cy = st.kind === 'tank' ? (1 - sy) * m.R : 0;
  const topY = cy + m.R * sy;
  const { c, zc } = pylonChord(st, m);
  if (m.own) {
    // Direğin alt kenarı ince (22 mm): kilit bloğu onu sarar
    const y1 = topY + m.gap + 0.03;
    box(t, 0, (topY - 0.012 + y1) / 2, zc, 0.052, y1 - topY + 0.012, c * 0.8, METAL);
    if (q !== 1) return;
    const an = (46 * Math.PI) / 180;
    for (const dz of [c * 0.3, -c * 0.3]) {
      for (const sg of [-1, 1]) {
        const b = V(sg * m.R * sx * Math.sin(an) * 1.02, cy + m.R * sy * Math.cos(an) * 1.02, zc + dz);
        tube(t, V(sg * 0.022, topY + m.gap + 0.014, zc + dz), b, 0.011, 0.011, 6, METAL);
        tube(t, b, b.clone().add(V(sg * Math.sin(an), Math.cos(an), 0).multiplyScalar(-0.012)), 0.022, 0.022, 8, METAL);
      }
    }
    return;
  }
  const th = THREE.MathUtils.clamp(c * 0.11, 0.045, 0.1);
  const yBot = topY - 0.012;
  if (q === 2) {
    box(t, 0, (yBot + yTop) / 2, zc, th, yTop - yBot, c, paint);
    return;
  }
  prism(t, airfoil(c, th, q, zc), yBot, yTop, paint);
  if (q !== 1) return;
  // Kilit (bomba rafı): askının altında koyu blok
  if (st.kind === 'bomb') box(t, 0, yBot + 0.012, zc, th * 0.8, 0.035, c * 0.5, METAL);
  // Yalpa destekleri: askının iki yanından yükün omzuna (50°) inen çubuklar, uçta tampon
  const ang = (50 * Math.PI) / 180;
  for (const dz of [c * 0.36, -c * 0.36]) {
    for (const sg of [-1, 1]) {
      const zz = zc + dz;
      const a = V(sg * th * 0.45, yBot + 0.035, zz);
      const b = V(sg * m.R * sx * Math.sin(ang) * 1.02, cy + m.R * sy * Math.cos(ang) * 1.02, zz);
      tube(t, a, b, 0.011, 0.011, 6, METAL);
      tube(t, b, b.clone().add(V(sg * Math.sin(ang), Math.cos(ang), 0).multiplyScalar(-0.012)), 0.022, 0.022, 8, METAL);
    }
  }
}

/**
 * AIM-9B Sidewinder: 2,83 m, 127 mm. Önde cam başlık ve çıplak metal güdüm bölümü, X düzeninde delta kumanda kanatçıkları (38 cm);
 * sarı bantlı harp başlığı, camlı tapa halkası, kahverengi bantlı motor; arkada 56 cm açıklıklı kanatlar ve uçlarında dişli
 * çark biçimli rolleronlar (dönüşü söndüren küçük jiroskoplar). Eksen +z, askı kulakları +y'de.
 */
export const AIM9 = { L: 2.83, R: 0.0635 } as const;
const MISSILE = {
  body: { color: 0xdbdbd4, shine: 0.6 }, guide: { color: 0x8b8a82, shine: 1.3 }, glass: { color: 0x17201d, shine: 2.6 },
  canard: { color: 0x474845, shine: 0.7 }, wing: { color: 0xd2d2cb, shine: 0.6 }, seam: { color: 0x55554f, shine: 0.7 },
  brown: { color: 0x5a3b22, shine: 0.45 }, clear: { color: 0x9aa3a0, shine: 2.4 }, radome: { color: 0xe4e0d2, shine: 0.35 },
} as const;

/**
 * Türün kendine özgü burnu, kumanda kanatçığı ve kanat açıklığı (2026-12-26; designation-systems.net'in ölçülü çizimi ve China Lake
 * fotoğrafı: B, D ve C yan yana). s, AIM-9B'nin burnundan geriye metre; bütün türlerin kuyruğu s = 2,83'te, uzun burun eksi s'ye uzar:
 * ray, askı ve kulakların yeri değişmez. Kanatçık [eksenden uzaklık, s] köşelerinden, dışbükey parçalar hâlinde.
 */
interface MissileShape {
  /** Arayıcının camı ya da radom ve onu tutan halka. */
  dome: [number, number][];
  glass: Look;
  ring: [number, number][];
  /** Halkadan tam çapa genişleyen güdüm bölümü. */
  nose: [number, number][];
  guide: Look;
  canard: [number, number][][];
  canardLook: Look;
  /** Kanatçığın döndüğü mil. */
  shaft: number;
  /** Arka kanatların yarı açıklığı. */
  fin: number;
}

const AR = AIM9.R;
const MISSILE_SHAPES: Record<string, MissileShape> = {
  // Küt burun: neredeyse tam çapta cam kubbe; ok biçimli küçük kanatçıklar
  aim9b: {
    dome: [[0, 0], [0.003, 0.018], [0.011, 0.034], [0.025, 0.0475], [0.043, 0.0555], [0.056, 0.058]], glass: MISSILE.glass,
    ring: [[0.054, 0.0605], [0.074, 0.0625]], nose: [[0.074, 0.0625], [0.12, AR]], guide: MISSILE.guide,
    canard: [[[0.066, 0.27], [0.188, 0.488], [0.188, 0.508], [0.066, 0.455]]], canardLook: MISSILE.canard, shaft: 0.385, fin: 0.28,
  },
  // Hava Kuvvetleri: uzun konik burunda küçük kubbe
  aim9e: {
    dome: [[-0.17, 0], [-0.168, 0.012], [-0.162, 0.021], [-0.15, 0.0285], [-0.135, 0.0325]], glass: MISSILE.glass,
    ring: [[-0.137, 0.0352], [-0.12, 0.0378]], nose: [[-0.12, 0.0378], [-0.04, 0.0485], [0.03, 0.0575], [0.08, 0.0622], [0.11, AR]], guide: MISSILE.guide,
    canard: [[[0.066, 0.262], [0.195, 0.548], [0.195, 0.571], [0.066, 0.555]]], canardLook: MISSILE.canard, shaft: 0.43, fin: 0.28,
  },
  // Kare uçlu çift delta kanatçıklar: türün imzası
  aim9j: {
    dome: [[-0.22, 0], [-0.218, 0.016], [-0.21, 0.031], [-0.196, 0.042], [-0.18, 0.0465]], glass: MISSILE.glass,
    ring: [[-0.182, 0.0488], [-0.166, 0.0505]], nose: [[-0.166, 0.0505], [-0.05, 0.0562], [0.06, 0.061], [0.16, AR]], guide: MISSILE.body,
    canard: [[[0.066, 0.315], [0.195, 0.622], [0.195, 0.73], [0.066, 0.7]], [[0.195, 0.622], [0.275, 0.654], [0.275, 0.749], [0.195, 0.73]]], canardLook: MISSILE.wing, shaft: 0.55, fin: 0.29,
  },
  // Donanma: sivrilen beyaz burun, saydam kubbe, uzun ok kanatçıklar, geniş kanatlar
  aim9d: {
    dome: [[-0.04, 0], [-0.038, 0.015], [-0.031, 0.027], [-0.019, 0.0355], [-0.005, 0.0395]], glass: MISSILE.clear,
    ring: [[-0.007, 0.0418], [0.01, 0.045]], nose: [[0.01, 0.045], [0.11, 0.0535], [0.21, 0.0602], [0.3, AR]], guide: MISSILE.body,
    canard: [[[0.066, 0.32], [0.19, 0.545], [0.19, 0.566], [0.066, 0.512]]], canardLook: MISSILE.wing, shaft: 0.435, fin: 0.315,
  },
  // Radar güdümlü: tam çapta yarım küre radom, kanatçıklar daha geride
  aim9c: {
    dome: [[-0.04, 0], [-0.037, 0.019], [-0.027, 0.0375], [-0.01, 0.052], [0.012, 0.061], [0.03, AR]], glass: MISSILE.radome,
    ring: [[0.03, AR], [0.2, AR]], nose: [[0.2, AR], [0.21, AR]], guide: MISSILE.body,
    canard: [[[0.066, 0.42], [0.19, 0.64], [0.19, 0.662], [0.066, 0.612]]], canardLook: MISSILE.wing, shaft: 0.535, fin: 0.315,
  },
};

function missile(t: Tris, id: string, q: number): void {
  const { L, R } = AIM9;
  const f = MISSILE_SHAPES[id] ?? MISSILE_SHAPES.aim9b;
  const z = (s: number) => L / 2 - s;
  const zr = (p: [number, number][]) => p.map(([s, r]): [number, number] => [z(s), r]);
  const seg = q === 1 ? 20 : q === 0 ? 10 : 6;
  if (q === 2) {
    const full = f.nose[f.nose.length - 1][0];
    const d = f.dome[f.dome.length - 1];
    revolve(t, zr([f.dome[0], [d[0], d[1]], [full, R]]), { seg, look: (zz) => (zz > z(d[0]) ? f.glass : f.guide) });
    revolve(t, [[z(full), R], [z(0.62), R]], { seg, look: f.guide });
    revolve(t, [[z(0.62), R], [z(L), R], [z(L), 0]], { seg, sharp: [1], look: (zz) => (zz < z(L - 0.001) ? NOZZLE : MISSILE.body) });
  } else {
    // Cam kubbe (radar güdümlüde radom) ve onu tutan halka, sonra güdüm bölümü
    revolve(t, zr(f.dome), { seg: q === 1 ? 16 : 8, look: f.glass });
    revolve(t, zr(f.ring), { seg, sharp: [0], look: id === 'aim9c' ? f.glass : STEEL });
    revolve(t, zr([...f.nose, [0.62, R]]), { seg, look: f.guide });
    // Bölümler: birleşme çizgileri, sarı harp başlığı bandı, tapanın camları, kahverengi motor bandı, arka halka
    const at: [number, number, Look][] = [
      [0.62, 0.632, MISSILE.seam], [0.632, 0.7, MISSILE.body], [0.7, 0.735, { color: YELLOW, shine: 0.5 }], [0.735, 0.985, MISSILE.body],
      [0.985, 0.995, MISSILE.seam], [0.995, 1.09, MISSILE.guide], [1.09, 1.1, MISSILE.seam], [1.1, 1.3, MISSILE.body], [1.3, 1.335, MISSILE.brown],
      [1.335, 2.77, MISSILE.body], [2.77, 2.82, STEEL],
    ];
    for (const [a, b, l] of at) revolve(t, [[z(a), R], [z(b), R]], { seg, look: l });
    revolve(t, [[z(2.82), R], [z(L), R * 0.93], [z(L), R * 0.8], [z(L - 0.04), R * 0.62], [z(L - 0.07), 0]], { seg, sharp: [1, 2], look: (zz) => (zz > z(L - 0.004) ? NOZZLE : STEEL) });
    if (q === 1) {
      // Etki tapasının pencereleri: çepeçevre sekiz koyu cam
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2 + Math.PI / 8;
        const U = V(Math.cos(a), -Math.sin(a), 0);
        plate(t, [[-0.013, -0.024], [0.013, -0.024], [0.013, 0.024], [-0.013, 0.024]], V(Math.sin(a) * R * 0.998, Math.cos(a) * R * 0.998, z(1.042)), U, V(0, 0, 1), 0.004, MISSILE.glass);
      }
    }
  }
  const n = q === 2 ? 2 : 4;
  for (let k = 0; k < n; k++) {
    const a = Math.PI / 4 + (k * Math.PI) / 2;
    const U = V(Math.sin(a), Math.cos(a), 0);
    const W = V(0, 0, 1);
    const o = V(0, 0, 0);
    if (q === 2) {
      const w = f.fin - 0.01;
      plate(t, [[-w, z(2.8)], [w, z(2.8)], [w, z(2.45)], [-w, z(2.45)]], o, U, W, 0, MISSILE.wing);
      const all = f.canard.flat();
      const tip = Math.max(...all.map((p) => p[0])) - 0.015;
      const back = Math.max(...all.map((p) => p[1])) - 0.02;
      plate(t, [[-tip, z(back)], [tip, z(back)], [0.05, z(all[0][1])], [-0.05, z(all[0][1])]], o, U, W, 0, f.canardLook);
      continue;
    }
    // Kumanda kanatçığı ve kökünde dönme mili
    for (const part of f.canard) plate(t, part.map(([r, s]): [number, number] => [r, z(s)]), o, U, W, 0.0065, f.canardLook);
    // Arka kanat: ince sac, hücum kenarı geriye yatık; arka uçta rolleron kapağı ve dışa taşan tırtıklı çark
    const e = f.fin - 0.28;
    plate(t, [[0.058, z(2.8)], [0.232 + e, z(2.8)], [0.232 + e, z(2.47 + e)], [0.058, z(2.27)]], o, U, W, 0.007, MISSILE.wing);
    plate(t, [[0.232 + e, z(2.7)], [0.28 + e, z(2.7)], [0.28 + e, z(2.53 + e)], [0.232 + e, z(2.47 + e)]], o, U, W, 0.007, MISSILE.wing);
    plate(t, [[0.236 + e, z(2.805)], [0.281 + e, z(2.805)], [0.281 + e, z(2.712)], [0.236 + e, z(2.712)]], o, U, W, 0.0125, STEEL);
    if (q === 1) {
      const nn = V(0, 0, 0).crossVectors(U, W).normalize();
      const c = U.clone().multiplyScalar(0.259 + e).add(V(0, 0, z(2.716)));
      tube(t, c.clone().addScaledVector(nn, -0.007), c.clone().addScaledVector(nn, 0.007), 0.025, 0.025, 14, METAL);
      tube(t, c.clone().addScaledVector(nn, -0.0105), c.clone().addScaledVector(nn, 0.0105), 0.007, 0.007, 8, STEEL);
      // Kanatçık mili
      tube(t, U.clone().multiplyScalar(R * 0.96).add(V(0, 0, z(f.shaft))), U.clone().multiplyScalar(R * 1.16).add(V(0, 0, z(f.shaft))), 0.016, 0.013, 10, STEEL);
    }
  }
  if (q === 1) {
    // Raya oturan üç kulak ve başlığı uçağa bağlayan göbek kablosu
    for (const s of [0.93, 1.52, 2.4]) box(t, 0, R + 0.006, z(s), 0.034, 0.018, 0.07, STEEL);
    tube(t, V(0, R * 0.9, z(0.5)), V(0, R + 0.03, z(0.545)), 0.009, 0.009, 6, METAL);
    tube(t, V(0, R + 0.03, z(0.545)), V(0, R + 0.03, z(0.62)), 0.009, 0.009, 6, METAL);
  }
}

/** Eksene (z) paralel çokgen kesitli kiriş; uçları daralır (nose, tail: uçtaki kesitin oranı, daralma boyu). */
function beam(t: Tris, sec: [number, number][], z0: number, z1: number, look: Look, nose: [number, number], tail: [number, number]): void {
  let cx = 0;
  let cy = 0;
  for (const [x, y] of sec) {
    cx += x / sec.length;
    cy += y / sec.length;
  }
  const rings: [number, number][] = [[z1, nose[0]], [z1 - nose[1], 1], [z0 + tail[1], 1], [z0, tail[0]]];
  const at = (i: number, k: number) => {
    const [z, s] = rings[i];
    const [x, y] = sec[(k + sec.length) % sec.length];
    return V(cx + (x - cx) * s, cy + (y - cy) * s, z);
  };
  const quad = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, d: THREE.Vector3, out: THREE.Vector3) => {
    const n = V(0, 0, 0).crossVectors(b.clone().sub(a), c.clone().sub(a)).normalize();
    if (n.dot(out) < 0) n.negate();
    t.tri(a, b, c, n, n, n, look);
    t.tri(a, c, d, n, n, n, look);
  };
  for (let i = 0; i < 3; i++) for (let k = 0; k < sec.length; k++) {
    const a = at(i, k);
    const b = at(i, k + 1);
    const m = a.clone().add(b).multiplyScalar(0.5).sub(V(cx, cy, a.z));
    quad(a, b, at(i + 1, k + 1), at(i + 1, k), m);
  }
  for (const [i, s] of [[0, 1], [3, -1]] as const) {
    const n = V(0, 0, s);
    for (let k = 1; k < sec.length - 1; k++) t.tri(at(i, 0), at(i, k), at(i, k + 1), n, n, n, look);
  }
}

/** Füzelerin askısı: raylar, çift raylı ara kiriş ve kanat askısı ya da F-8'in gövde yanındaki Y askısı. Model ekseninde kurulur. */
export interface MissileMount {
  kind: 'wing' | 'cheek' | 'tip' | 'center';
  /** Füzelerin eksen konumları (model ekseni) ve askı yönü (füzeden raya, birim). */
  at: { p: THREE.Vector3; up: THREE.Vector3 }[];
  /** Kanadın alt yüzü (x, z) ya da gövdenin yan yüzü (y, z → |x|). */
  surface: (a: number, z: number) => number | null;
  /** Ters Y çift rayın kollara ayrıldığı yer (|x|, y). */
  fork?: readonly [number, number];
}

/**
 * Yassı askı gövdesi: a'dan b'ye (xy düzleminde; z'leri sıfır) uzanan, boyuna (z) levha. Ön kenarı yuvarlak, yanları düz, arkası incelir.
 * za, zb: iki uçtaki [arka, ön] z; ya: a ucunun yüksekliği z'ye göre değişiyorsa (kanadın alt yüzünü izler).
 */
function vane(t: Tris, a: THREE.Vector3, b: THREE.Vector3, za: [number, number], zb: [number, number], w: number, look: Look, q: number, ya?: (z: number) => number): void {
  const side = V(0, 0, 0).crossVectors(b.clone().sub(a), V(0, 0, 1)).normalize();
  // Kesit: önden arkaya oran ve yarı kalınlık oranı
  const half: [number, number][] = q === 1 ? [[0, 0], [0.006, 0.5], [0.02, 0.82], [0.045, 1], [0.78, 1], [1, 0.16]] : [[0, 0.4], [0.035, 1], [0.8, 1], [1, 0.16]];
  const ring = [...half.map(([u, s]) => [u, s] as const), ...half.slice().reverse().filter(([, s]) => s > 0).map(([u, s]) => [u, -s] as const)];
  const n = ring.length;
  const at = (i: number, end: 0 | 1) => {
    const [u, s] = ring[i % n];
    const [z0, z1] = end ? zb : za;
    const z = z1 + (z0 - z1) * u;
    const p = (end ? b : a).clone().addScaledVector(side, (s * w) / 2).setZ(z);
    if (!end && ya) p.y = ya(z);
    return p;
  };
  const len = (za[1] - za[0] + zb[1] - zb[0]) / 2;
  const en = ring.map(([u, s], i) => {
    const [v, r] = ring[(i + 1) % n];
    // Kenarın dış normali (yan, z): halka önden +yana, arkadan −yana döner
    const ds = ((r - s) * w) / 2;
    const dz = -(v - u) * len;
    return side.clone().multiplyScalar(-dz).add(V(0, 0, ds)).normalize();
  });
  const mid = half.length;
  // Arka kenar keskin, gerisi yumuşak
  const vn = (i: number, e: number) => (i % n === mid - 1 || i % n === mid ? en[e % n] : en[(i + n - 1) % n].clone().add(en[i % n]).normalize());
  for (let i = 0; i < n; i++) {
    const [a0, a1, b0, b1] = [at(i, 0), at(i + 1, 0), at(i, 1), at(i + 1, 1)];
    const na = vn(i, i);
    const nb = vn(i + 1, i);
    t.tri(a0, a1, b1, na, nb, nb, look);
    t.tri(a0, b1, b0, na, nb, na, look);
  }
  // Alt uç kapağı (üst uç kanadın içinde)
  const out = b.clone().sub(a).normalize();
  for (let i = 1; i < n - 1; i++) t.tri(at(0, 1), at(i, 1), at(i + 1, 1), out, out, out, look);
}

/** F-100D'nin ters Y çift rayı (Type IX): kanat altından inen askı, iki kola ayrılıp füzelere uzanır; kolun dibinde perçinli flanş. */
function forkRack(t: Tris, m: MissileMount, fork: readonly [number, number], col: StoreColors, q: number): void {
  const { L, R } = AIM9;
  const metal = { color: darker(col.under, 0.97), shine: col.metalTanks ? 1.1 : 0.6 };
  const seam = { color: darker(col.under, 0.66), shine: 0.6 };
  for (const sg of [-1, 1]) {
    const side = m.at.filter((s) => Math.sign(s.p.x) === sg);
    if (!side.length) continue;
    const zc = side[0].p.z;
    const z = (s: number) => zc + L / 2 - s;
    const knee = V(sg * fork[0], fork[1], 0);
    // Dikey askı: ön kenarı kanadın hücum kenarında, arka kenarı aşağı doğru geriye uzar
    let front = z(0.7);
    while (front > z(1.6) && m.surface(fork[0], front) === null) front -= 0.02;
    const under = (zz: number) => (m.surface(fork[0], Math.min(zz, front)) ?? fork[1] + 0.3) + 0.04;
    const top = V(knee.x, 0, 0);
    vane(t, top, V(knee.x, knee.y - 0.012, 0), [z(1.75), front], [z(2.06), z(0.63)], 0.075, metal, q, under);
    for (const s of side) {
      // Füzenin sırtındaki ray: kanatçıkların arasında, arka kanatların önünde biter
      const y = R + 0.006;
      const a = Math.atan2(s.up.x, s.up.y);
      const r0 = z(2.12) - zc;
      const r1 = z(0.6) - zc;
      t.place(new THREE.Matrix4().makeRotationZ(-a).setPosition(s.p));
      if (q === 2) box(t, 0, y + 0.02, (r0 + r1) / 2, 0.06, 0.045, r1 - r0, metal);
      else beam(t, [[-0.032, y], [0.032, y], [0.036, y + 0.02], [0.03, y + 0.046], [-0.03, y + 0.046], [-0.036, y + 0.02]], r0, r1, metal, [0.45, 0.1], [0.5, 0.12]);
      if (q === 1) {
        // Füzeyi tutan iki kulak ve rayın iki yanında perçin sırası
        for (const k of [0.95, 1.85]) box(t, 0, R + 0.004, z(k) - zc, 0.03, 0.016, 0.07, METAL);
        for (const e of [-1, 1]) for (let i = 0; i < 12; i++) plate(t, [[-0.005, -0.005], [0.005, -0.005], [0.005, 0.005], [-0.005, 0.005]], V(e * 0.0365, y + 0.021, r1 - 0.14 - i * ((r1 - r0 - 0.28) / 11)), V(0, 1, 0), V(0, 0, 1), 0, seam);
      }
      t.place(null);
      const end = s.p.clone().addScaledVector(s.up, y + 0.03).setZ(0);
      vane(t, knee, end, [z(2.04), z(0.64)], [z(2.1), z(0.62)], 0.07, metal, q);
    }
    // Askıdaki bağlantı kapağının derzleri
    if (q === 1) for (const e of [-1, 1]) for (const [y, a, b] of [[knee.y + 0.17, 1.0, 1.62], [knee.y + 0.05, 1.0, 1.62]]) box(t, knee.x + e * 0.0378, y, (z(a) + z(b)) / 2, 0.0015, 0.005, z(a) - z(b), seam);
  }
}

function missileRack(t: Tris, m: MissileMount, col: StoreColors, q: number): void {
  const paint = { color: darker(col.under, 0.97), shine: 0.6 };
  const { L, R } = AIM9;
  const z0 = L / 2 - 2.74;
  const z1 = L / 2 - 0.64;
  // Ray: füzenin üstünde boylu boyunca; altında kulakların kaydığı koyu yarık
  const rail = (p: THREE.Vector3, up: THREE.Vector3) => {
    const a = Math.atan2(up.x, up.y);
    t.place(new THREE.Matrix4().makeRotationZ(-a).setPosition(p));
    const y = R + 0.012;
    const w = 0.037;
    if (q === 2) box(t, 0, y + 0.045, (z0 + z1) / 2, 0.075, 0.09, z1 - z0, paint);
    else {
      beam(t, [[-w, y], [w, y], [w, y + 0.062], [w * 0.55, y + 0.09], [-w * 0.55, y + 0.09], [-w, y + 0.062]], z0, z1, paint, [0.35, 0.16], [0.55, 0.1]);
      box(t, 0, y + 0.001, (z0 + z1) / 2, 0.026, 0.006, (z1 - z0) * 0.86, METAL);
      if (q === 1) for (const s of [0.3, -0.42]) box(t, 0, y + 0.045, s, 0.079, 0.02, 0.05, { color: darker(col.under, 0.7), shine: 0.5 });
    }
    t.place(null);
    return R + 0.012 + 0.08;
  };
  if (m.kind === 'tip') {
    // Kanat ucu (F-104): ray doğrudan uca takılı; kökü ucu boydan boya saran ince kaporta
    for (const s of m.at) {
      const y = rail(s.p, s.up);
      t.place(new THREE.Matrix4().makeRotationZ(-Math.atan2(s.up.x, s.up.y)).setPosition(s.p));
      const c: [number, number][] = [[-0.036, y - 0.012], [0.036, y - 0.012], [0.03, y + 0.075], [-0.03, y + 0.075]];
      if (q === 2) box(t, 0, y + 0.03, -0.32, 0.06, 0.09, 1.5, paint);
      else beam(t, c, -1.06, 0.5, paint, [0.45, 0.2], [0.5, 0.14]);
      t.place(null);
    }
    return;
  }
  if (m.kind === 'cheek') {
    for (const sg of [-1, 1]) {
      const side = m.at.filter((s) => Math.sign(s.p.x) === sg);
      if (!side.length) continue;
      for (const s of side) rail(s.p, s.up);
      // Gövdeye oturan kısa kök, ondan yukarı ve aşağı açılan iki kol (tek füzede de ikisi takılı)
      const y0 = (Math.max(...side.map((s) => s.p.y)) + Math.min(...side.map((s) => s.p.y))) / 2;
      const zc = side[0].p.z - 0.15;
      const xs = m.surface(y0, zc) ?? 0.7;
      const knee = V(sg * (xs + 0.1), y0, 0);
      plate(t, [[-0.62, -0.03], [0.5, -0.03], [0.36, 0.17], [-0.5, 0.17]], V(sg * (xs - 0.04), y0, zc), V(0, 0, 1), V(sg, 0, 0), 0.085, paint);
      for (const s of side) {
        const end = s.p.clone().addScaledVector(s.up, R + 0.05).setZ(0);
        const d = end.clone().sub(knee);
        const len = d.length();
        d.normalize();
        plate(t, [[0, -0.48], [len, -0.42], [len, 0.24], [0, 0.34]], V(knee.x, knee.y, zc), d, V(0, 0, 1), 0.06, paint);
      }
    }
    return;
  }
  if (m.fork) {
    forkRack(t, m, m.fork, col, q);
    return;
  }
  if (m.kind === 'center') {
    // F-104'ün gövde altındaki "katamaran"ı: karından inen kısa ayak, iki yana uzanan yassı kol, kolun uçlarında raylar
    let y = -Infinity;
    for (const s of m.at) y = Math.max(y, s.p.y + rail(s.p, s.up));
    y += 0.016;
    const z = m.at[0].p.z - 0.05;
    const h = Math.max(...m.at.map((s) => Math.abs(s.p.x))) + 0.055;
    if (q === 2) box(t, 0, y, z - 0.05, h * 2, 0.05, 1.1, paint);
    else plate(t, [[-h, -0.6], [-0.13, -0.84], [0.13, -0.84], [h, -0.6], [h, 0.34], [0.13, 0.74], [-0.13, 0.74], [-h, 0.34]], V(0, y, z), V(1, 0, 0), V(0, 0, 1), 0.05, paint);
    let up = -Infinity;
    for (const dz of [0.6, 0, -0.7]) up = Math.max(up, m.surface(0, z + dz) ?? -Infinity);
    if (!Number.isFinite(up)) up = y + 0.2;
    if (q === 2) box(t, 0, (y + up) / 2 + 0.02, z - 0.05, 0.15, up - y + 0.05, 1.5, paint);
    else prism(t, airfoil(1.62, 0.17, q, z - 0.05), y + 0.01, up + 0.05, paint);
    return;
  }
  // Kanat altı: aynı yandaki füzeler ortak askıda (ikiyse yatay ara kirişle)
  for (const sg of [-1, 1]) {
    const side = m.at.filter((s) => Math.sign(s.p.x) === sg);
    if (!side.length) continue;
    let top = 0;
    for (const s of side) top = s.p.y + rail(s.p, s.up);
    const xs = side.map((s) => s.p.x);
    const xm = (Math.min(...xs) + Math.max(...xs)) / 2;
    const z = side[0].p.z;
    const wide = Math.max(...xs) - Math.min(...xs);
    let foot = top - 0.02;
    if (wide > 0.1) {
      const h = wide / 2 + 0.05;
      const y = top + 0.012;
      if (q === 2) box(t, xm, y, z - 0.08, h * 2, 0.06, 0.8, paint);
      else plate(t, [[-h, -0.46], [h, -0.46], [h, 0.18], [0.1, 0.4], [-0.1, 0.4], [-h, 0.18]], V(xm, y, z - 0.08), V(1, 0, 0), V(0, 0, 1), 0.055, paint);
      foot = y + 0.02;
    }
    const c = 1.02;
    const zc = z - 0.1;
    let up = -Infinity;
    for (const dz of [c * 0.42, 0, -c * 0.42]) {
      const h = m.surface(Math.abs(xm), zc + dz);
      if (h !== null) up = Math.max(up, h);
    }
    if (!Number.isFinite(up)) up = foot + 0.3;
    t.place(new THREE.Matrix4().makeTranslation(xm, 0, 0));
    if (q === 2) box(t, 0, (foot + up) / 2 + 0.02, zc, 0.08, up - foot + 0.05, c, paint);
    else prism(t, airfoil(c, 0.085, q, zc), foot, up + 0.05, paint);
    t.place(null);
  }
}

const missileGeos = new Map<string, THREE.BufferGeometry>();
/** Türün ortak geometrisi (id: MissileDef.id; q: 1 yakın, 0 Düşük, 2 uzak): askıda ve uçuşta aynı model. */
export function missileGeometry(id: string, q: number): THREE.BufferGeometry {
  const key = `${id}|${q}`;
  let g = missileGeos.get(key);
  if (!g) {
    const t = new Tris();
    missile(t, id, q);
    missileGeos.set(key, (g = t.geo()));
  }
  return g;
}

/** Füze askısının geometrisi (model ekseninde, önbelleksiz: çağıran saklar). */
export function missileRackGeometry(m: MissileMount, col: StoreColors, q: number): THREE.BufferGeometry {
  const t = new Tris();
  missileRack(t, m, col, q);
  return t.geo();
}

const geoCache = new Map<string, { store: THREE.BufferGeometry; pylon: THREE.BufferGeometry | null }>();

/** Bir yükün ve askısının geometrisi (q: 1 yakın, 0 Düşük, 2 uzak); nation: uçağın ülkesi (bomba boyası). */
export function storeGeometry(st: StoreDef, m: Mount, nation: string | null, col: StoreColors, q: number): { store: THREE.BufferGeometry; pylon: THREE.BufferGeometry | null } {
  const key = `${st.id}|${m.kind}|${m.slipper ? 'y' : m.own ? 'd' : ''}${m.gap}|${m.R.toFixed(3)}|${m.L.toFixed(3)}|${(m.top ?? 0).toFixed(3)}|${nation}|${col.under}|${col.metalTanks}|${q}`;
  const hit = geoCache.get(key);
  if (hit) return hit;
  const t = new Tris();
  if (st.kind === 'bomb') bomb(t, bombStyle(st.id, nation), m.L, m.R, q);
  else if (st.kind === 'tank') tank(t, st, m.L, m.R, q, col, m.slipper);
  else if (st.kind === 'rocket') rocket(t, st, q);
  else gunpod(t, st, m.R, q, col);
  const p = new Tris();
  pylon(p, st, m, q, col);
  const pg = p.geo();
  const out = { store: t.geo(), pylon: pg.getAttribute('position').count ? pg : null };
  geoCache.set(key, out);
  return out;
}
