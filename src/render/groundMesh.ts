// Arazi ağı (2026-12-13; bütün haritalar, Kanyonlar da): uzaklığa göre seyrelen dörtlü ağaç. Renk, normal ve gölge dokudan
// geldiği için ağ yalnız biçimi taşır; seyrelince görünüş değişmez. Eskiden 43 km'ye dek hep 98 m'lik ızgara çiziliyordu
// (~1,5 milyon üçgen) ve uzaktaki sırtlar testere dişi gibiydi. Malzeme haritaya göre (style): boyalı zemin (groundMaterial.ts)
// ya da çöl (terrain.ts desertGroundMaterial).
//
// - Düğüm 32 × 32 kare; kök bütün harita, her düzey yarı boy. Kameraya boyunun K katından yakın düğüm dörde bölünür: ekranda
//   kareler hep aynı büyüklükte (~10 piksel). Görünen ~60 düğüm, ~130 bin üçgen.
// - Kaba düzeylerin yüksekliği süzülmüştür (her düzey bir altındakinin yumuşatılmış hâli): uzaktaki sırt hücre hücre
//   zıplamaz. En ince düzey simülasyonun yükseklikleridir, birebir.
// - Yapı ve yolların altında kaba düzey çevrenin en alçak noktasına iner: pist ve yollar uzaktan bakınca toprağa gömülmez.
// - Bütün düğümler tek çizimdir: aynı ızgara her görünen düğüme bir örnek olarak serilir; köşelerin yüksekliği bir dokudan
//   okunur (düğüm başına bir satır). Düğüm başına ayrı çizim telefonda işlemciyi yoruyordu (karede ~60 çağrı).
// - Sade zeminde (plainGround.ts; ekran kartı çöken telefon) yine düğüm başına ayrı, sıradan bir ağ var: köşede doku okuma ve
//   örnekleme bazı sürücülerin zayıf yanı.

import * as THREE from 'three';
import { MAP_HALF, MAP_SIZE } from '../sim/mapData';
import { TERRAIN_CELL, TERRAIN_N, TERRAIN_W, heights } from '../sim/terrain';
import { coverData } from './groundFn';
import { groundMatU } from './groundMaterial';
import { texRect } from './groundPaint';
import { still } from './props';

/** Düğümün kenarındaki kare sayısı ve düzey sayısı (kök: 2^6 hücrelik kareler). */
const Q = 32;
const TOP = Math.round(Math.log2(TERRAIN_N / Q));
/** Kare başına üretilen en çok düğüm (yükleme ekranında sınırsız). */
const BUILD = 10;
/** Düğüm başına köşe (yüzey ve etek), dokudaki satır (bellekte tutulan en çok düğüm) ve bir karede çizilen en çok düğüm. */
const VERTS = (Q + 1) * (Q + 1) + 4 * Q;
const ROWS = 420;
const SHOWN = 256;

interface Node {
  level: number;
  i: number;
  j: number;
  /** Yükseklik dokusundaki satırı ve en yüksek köşesi (m). */
  row: number;
  top: number;
  used: number;
  split: boolean;
}

const _frustum = new THREE.Frustum();
const _m = new THREE.Matrix4();
const _sphere = new THREE.Sphere();

/**
 * Zeminin çizim sırası: ağaç, yapı ve uçaklardan sonra, gökyüzünden (1000) önce. Derinlik düz olduğu için örtülen yeri kart
 * boyamadan geçer (ormanda karenin yükü %12–20 azaldı).
 */
export const GROUND_ORDER = 500;

const key = (l: number, i: number, j: number) => l * 0x100000 + j * 0x400 + i;

/** Yapı yeri aramanın karosu: 2^TILE hücre; kenar başına karo. */
const TILE = 5;
const TILES = (TERRAIN_N >> TILE) + 1;

/** Örtüde yapı yeri olan karolar: haritanın çoğunda yok, süzgeç oralarda aramasın. */
function builtTiles(): Uint8Array {
  const out = new Uint8Array(TILES * TILES);
  for (let j = 0, o = 2; j < TERRAIN_W; j++) {
    const row = (j >> TILE) * TILES;
    for (let i = 0; i < TERRAIN_W; i++, o += 4) if (coverData[o] > 24) out[row + (i >> TILE)] = 1;
  }
  return out;
}

/**
 * En ince düzeyin görünen kotu: ızgaranın bir köşesi sivri sırtın üstüne, komşusu yamacına düşünce sırt testere dişi gibi
 * çıkıyordu. Çevresinin ortalamasından çok ayrılan köşe ortalamaya yaklaşır (yalnız görüntü; düz yerde ve yapıların
 * altında birebir).
 */
function shown(i: number, j: number): number {
  const h = heights[j * TERRAIN_W + i];
  if (h < 250 || i < 2 || j < 2 || i > TERRAIN_N - 2 || j > TERRAIN_N - 2) return h;
  let s = 0;
  for (let b = -2; b <= 2; b++) {
    const k = (j + b) * TERRAIN_W + i;
    s += (heights[k - 2] + heights[k + 2] + 4 * (heights[k - 1] + heights[k + 1]) + 6 * heights[k]) * (b === 0 ? 6 : b === 1 || b === -1 ? 4 : 1);
  }
  const d = h - s / 256;
  const a = Math.min(1, Math.max(0, (Math.abs(d) - 14) / 26));
  return h - d * 0.85 * a * a * (3 - 2 * a);
}

/** Boyalı haritada zeminin görünen kotu (m): kayalar sırtların üstünde havada kalmasın. */
export function shownHeight(x: number, z: number): number {
  const gx = Math.min(TERRAIN_N - 0.001, Math.max(0, (x + MAP_HALF) / TERRAIN_CELL));
  const gz = Math.min(TERRAIN_N - 0.001, Math.max(0, (z + MAP_HALF) / TERRAIN_CELL));
  const i = Math.floor(gx);
  const j = Math.floor(gz);
  const fx = gx - i;
  const fz = gz - j;
  const a = shown(i, j);
  const d = shown(i + 1, j + 1);
  const h = fx >= fz ? a + (shown(i + 1, j) - a) * fx + (d - shown(i + 1, j)) * fz : a + (shown(i, j + 1) - a) * fz + (d - shown(i, j + 1)) * fx;
  return h > 0 ? h : 0;
}

export class GroundMesh {
  readonly group = new THREE.Group();
  private readonly mesh: THREE.Mesh;
  private readonly geo = gridOf();
  /** Görünen düğümler: köşesinin yeri (ağın yerine göre xz), kare boyu, satırı. */
  private readonly spots = new THREE.InstancedBufferAttribute(new Float32Array(SHOWN * 4), 4).setUsage(THREE.DynamicDrawUsage);
  private count = 0;
  private changed = false;
  private readonly tall = new Float32Array(VERTS * ROWS);
  private readonly tex: THREE.DataTexture;
  /** Sade zemin: satır başına sıradan ağ (ilk gerektiğinde kurulur) ve bu karede görünenleri. */
  private simple = false;
  private readonly plain: (THREE.Mesh | undefined)[] = [];
  private lit: THREE.Mesh[] = [];
  private index: THREE.BufferAttribute | null = null;
  private readonly free: number[] = [];
  /** Bölünme uzaklığı (düğüm boyunun katı; kaliteye göre). */
  k = 2;
  /** Çöl haritası (style): en ince düzey birebir, etek derin. */
  private exact = false;
  private skirtK = 1;
  /** Düzey başına süzülmüş yükseklikler (0: ızgaranın kendisi) ve düğüm başına en yüksek nokta. */
  private readonly level: Float32Array[] = [];
  private readonly high: Float32Array[] = [];
  private readonly nodes = new Map<number, Node>();
  private frame = 0;
  private left = 0;

  constructor(material: THREE.Material, private readonly renderer: THREE.WebGLRenderer) {
    this.geo.setAttribute('node', this.spots);
    this.geo.instanceCount = 0;
    this.mesh = new THREE.Mesh(this.geo, material);
    this.mesh.frustumCulled = false;
    this.mesh.receiveShadow = true;
    this.mesh.renderOrder = GROUND_ORDER;
    this.mesh.visible = false;
    this.group.add(this.mesh);
    still(this.group);
    const t = new THREE.DataTexture(this.tall, VERTS, ROWS, THREE.RedFormat, THREE.FloatType);
    t.internalFormat = 'R32F';
    t.colorSpace = THREE.NoColorSpace;
    t.needsUpdate = true;
    this.tex = t;
    groundMatU.gTall.value = t;
    for (let r = ROWS - 1; r >= 0; r--) this.free.push(r);
  }

  /**
   * Haritanın zemin malzemesi ve biçimi (ardından load). Çölde (Kanyonlar) en ince düzey yumuşatılmaz: yarlar ve kaya kaideleri
   * keskin kalır, bitkiler ve yapılar simülasyonun zeminiyle aynı yüzeyde durur. Etekler üç kat derin: yarlarda iki düzeyin
   * kenarı arasındaki fark yüzlerce metre (sığ etekte gök görünürdü).
   */
  style(material: THREE.Material, desert: boolean, simple = false): void {
    this.mesh.material = material;
    if (this.simple && !simple) {
      for (const m of this.plain) {
        if (!m) continue;
        this.group.remove(m);
        m.geometry.dispose();
      }
      this.plain.length = 0;
      this.lit.length = 0;
    }
    this.simple = simple;
    for (const m of this.plain) if (m) m.material = material;
    this.exact = desert;
    this.skirtK = desert ? 3 : 1;
  }

  /** Eteğin boyu (m): düzeyi farklı komşuyla aradaki yarığı kapatır; rengi yüzeyin kenarıyla aynı. */
  private skirt(l: number): number {
    return (50 + 35 * (1 << l)) * this.skirtK;
  }

  /** Harita yüklendi: süzülmüş düzeyler ve boş ağaç. */
  load(): void {
    this.clear();
    this.level[0] = heights;
    this.near = builtTiles();
    for (let l = 1; l <= TOP; l++) {
      const w = (TERRAIN_N >> l) + 1;
      this.level[l] = new Float32Array(w * w);
      this.filter(l, 0, 0, w - 1, w - 1);
    }
    this.near = null;
    for (let l = 0; l <= TOP; l++) {
      const n = TERRAIN_N / Q >> l;
      this.high[l] = new Float32Array(n * n);
      this.tops(l, 0, 0, n - 1, n - 1);
    }
  }

  clear(): void {
    for (const n of this.nodes.values()) this.free.push(n.row);
    this.nodes.clear();
    this.geo.instanceCount = 0;
    this.mesh.visible = false;
    for (const m of this.lit) m.visible = false;
    this.lit.length = 0;
  }

  /** Düğümü bırak: satırı boşalır. */
  private drop(n: Node): void {
    this.nodes.delete(key(n.level, n.i, n.j));
    this.free.push(n.row);
  }

  /** Boş satır; yoksa en uzun süredir çizilmeyen düğümünki. */
  private take(): number {
    if (!this.free.length) {
      let old: Node | null = null;
      for (const n of this.nodes.values()) if (n.used < this.frame && (!old || n.used < old.used)) old = n;
      if (!old) return -1;
      this.drop(old);
    }
    return this.free.pop()!;
  }

  /** Düzeyin köşeleri: bir altındaki düzeyin 3 × 3 yumuşatması; yakınında yapı ya da yol varsa çevrenin en alçağı. */
  private filter(l: number, i0: number, j0: number, i1: number, j1: number): void {
    const a = this.level[l - 1];
    const out = this.level[l];
    const wa = (TERRAIN_N >> (l - 1)) + 1;
    const w = (TERRAIN_N >> l) + 1;
    for (let j = j0; j <= j1; j++) {
      const jm = Math.max(0, 2 * j - 1) * wa;
      const jc = 2 * j * wa;
      const jp = Math.min(wa - 1, 2 * j + 1) * wa;
      // Sütun toplamı (1 2 1); sağdaki, sonraki köşenin soldakidir. Deniz dibinin derinliği kıyıyı aşağı çekmesin: en az −12
      let left = 0;
      for (let i = i0; i <= i1; i++) {
        if (i === i0) {
          const x = Math.max(0, 2 * i - 1);
          left = Math.max(-12, a[jm + x]) + 2 * Math.max(-12, a[jc + x]) + Math.max(-12, a[jp + x]);
        }
        const c = 2 * i;
        const r = Math.min(wa - 1, c + 1);
        const right = Math.max(-12, a[jm + r]) + 2 * Math.max(-12, a[jc + r]) + Math.max(-12, a[jp + r]);
        out[j * w + i] = (left + 2 * (Math.max(-12, a[jm + c]) + 2 * Math.max(-12, a[jc + c]) + Math.max(-12, a[jp + c])) + right) / 16;
        left = right;
      }
      if (this.near && !this.nearBuilt(0, j << l, TERRAIN_N, j << l, 1 << l)) continue;
      for (let i = i0; i <= i1; i++) {
        const low = this.lowest(i << l, j << l, 1 << l);
        if (low < out[j * w + i]) out[j * w + i] = low;
      }
    }
  }

  /** Yapı yeri olan karolar (builtTiles); yalnız bütün harita süzülürken. */
  private near: Uint8Array | null = null;

  /** Dikdörtgenin (hücre) ±r çevresindeki karolarda yapı yeri var mı. */
  private nearBuilt(i0: number, j0: number, i1: number, j1: number, r: number): boolean {
    const near = this.near!;
    const a = Math.max(0, i0 - r) >> TILE;
    const b = Math.min(TERRAIN_N, i1 + r) >> TILE;
    const d = Math.min(TERRAIN_N, j1 + r) >> TILE;
    for (let j = Math.max(0, j0 - r) >> TILE; j <= d; j++) for (let i = a; i <= b; i++) if (near[j * TILES + i]) return true;
    return false;
  }

  /** Köşenin ±r hücre çevresinde yapı yeri varsa oradaki en alçak yükseklik, yoksa sonsuz. */
  private lowest(ci: number, cj: number, r: number): number {
    if (this.near && !this.nearBuilt(ci, cj, ci, cj, r)) return Infinity;
    // Seyrek bakış yeter: yapı yerinin kenarı örtüde yumuşak yayılır
    const s = Math.max(1, r >> 2);
    const a = Math.max(0, ci - r);
    const b = Math.min(TERRAIN_N, ci + r);
    const c = Math.max(0, cj - r);
    const d = Math.min(TERRAIN_N, cj + r);
    let built = false;
    for (let j = c; j <= d && !built; j += s) {
      for (let i = a; i <= b; i += s) {
        if (coverData[(j * TERRAIN_W + i) * 4 + 2] > 24) {
          built = true;
          break;
        }
      }
    }
    if (!built) return Infinity;
    let low = Infinity;
    for (let j = c; j <= d; j += s) for (let i = a; i <= b; i += s) low = Math.min(low, heights[j * TERRAIN_W + i]);
    return low - 0.5;
  }

  private tops(l: number, i0: number, j0: number, i1: number, j1: number): void {
    const n = TERRAIN_N / Q >> l;
    const out = this.high[l];
    for (let j = j0; j <= j1; j++) {
      for (let i = i0; i <= i1; i++) {
        let m = 0;
        if (l) {
          const b = this.high[l - 1];
          m = Math.max(b[2 * j * 2 * n + 2 * i], b[2 * j * 2 * n + 2 * i + 1], b[(2 * j + 1) * 2 * n + 2 * i], b[(2 * j + 1) * 2 * n + 2 * i + 1]);
        } else {
          for (let b = j * Q; b <= (j + 1) * Q; b += 2) for (let a = i * Q; a <= (i + 1) * Q; a += 2) m = Math.max(m, heights[b * TERRAIN_W + a]);
        }
        out[j * n + i] = m;
      }
    }
  }

  /** Yükseklik ya da yapı yeri değişti (m): süzülmüş düzeyler ve o yerin düğümleri yenilenir. */
  touch(x0: number, z0: number, x1: number, z1: number): void {
    if (!this.level.length) return;
    const c = (v: number) => Math.min(TERRAIN_N, Math.max(0, v));
    const i0 = c(Math.floor((x0 + MAP_HALF) / TERRAIN_CELL) - 1);
    const j0 = c(Math.floor((z0 + MAP_HALF) / TERRAIN_CELL) - 1);
    const i1 = c(Math.ceil((x1 + MAP_HALF) / TERRAIN_CELL) + 1);
    const j1 = c(Math.ceil((z1 + MAP_HALF) / TERRAIN_CELL) + 1);
    for (let l = 1; l <= TOP; l++) {
      const w = TERRAIN_N >> l;
      const s = 1 << l;
      this.filter(l, Math.max(0, Math.floor(i0 / s) - 2), Math.max(0, Math.floor(j0 / s) - 2), Math.min(w, Math.ceil(i1 / s) + 2), Math.min(w, Math.ceil(j1 / s) + 2));
    }
    for (let l = 0; l <= TOP; l++) {
      const s = Q << l;
      const n = TERRAIN_N / s - 1;
      this.tops(l, Math.min(n, Math.floor(i0 / s)), Math.min(n, Math.floor(j0 / s)), Math.min(n, Math.floor(i1 / s)), Math.min(n, Math.floor(j1 / s)));
    }
    for (const n of this.nodes.values()) {
      const s = Q << n.level;
      // Düzey süzgeci komşu hücrelere taşar: pay düzeyle büyür
      const pad = 3 << n.level;
      if (n.i * s > i1 + pad || (n.i + 1) * s < i0 - pad || n.j * s > j1 + pad || (n.j + 1) * s < j0 - pad) continue;
      this.fill(n);
    }
  }

  /** Kameraya göre düğümleri seç. all: eksikler beklemeden üretilir (yükleme ekranı, video kaydı). */
  update(camera: THREE.Camera, all: boolean): void {
    if (!this.level.length) return;
    this.frame++;
    this.left = all ? Infinity : BUILD;
    camera.updateMatrixWorld();
    _frustum.setFromProjectionMatrix(_m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    // Köşeler kameraya yakın bir noktaya göre yazılır: tek duyarlıklı sayıda yakındaki zemin titremez
    const cam = camera.position;
    const ox = Math.round(cam.x / 1024) * 1024;
    const oz = Math.round(cam.z / 1024) * 1024;
    const p = this.mesh.position;
    if (this.simple) {
      const was = this.lit;
      this.lit = [];
      this.visit(this.node(TOP, 0, 0, true)!, cam);
      for (const m of was) if (!this.lit.includes(m)) m.visible = false;
      return;
    }
    if (p.x !== ox || p.z !== oz || !this.mesh.visible) {
      p.set(ox, 0, oz);
      this.mesh.visible = true;
      this.mesh.matrixAutoUpdate = true;
      this.mesh.updateMatrixWorld(true);
      this.mesh.matrixAutoUpdate = false;
      this.changed = true;
    }
    this.count = 0;
    this.visit(this.node(TOP, 0, 0, true)!, cam);
    if (this.changed || this.geo.instanceCount !== this.count) {
      this.geo.instanceCount = this.count;
      this.spots.clearUpdateRanges();
      this.spots.addUpdateRange(0, this.count * 4);
      this.spots.needsUpdate = true;
      this.changed = false;
    }
  }

  /** Düğüm görüş alanındaysa çizilecekler listesine girer. */
  private show(n: Node): void {
    const cell = TERRAIN_CELL * (1 << n.level);
    const size = Q * cell;
    const x = -MAP_HALF + n.i * size;
    const z = -MAP_HALF + n.j * size;
    _sphere.center.set(x + size / 2, n.top / 2, z + size / 2);
    _sphere.radius = Math.hypot(size * Math.SQRT1_2, n.top / 2 + this.skirt(n.level));
    if (this.count >= SHOWN || !_frustum.intersectsSphere(_sphere)) return;
    if (this.simple) {
      const m = this.plain[n.row]!;
      m.visible = true;
      this.lit.push(m);
      return;
    }
    const a = this.spots.array as Float32Array;
    const o = this.count++ * 4;
    const p = this.mesh.position;
    if (a[o] === x - p.x && a[o + 1] === z - p.z && a[o + 2] === cell && a[o + 3] === n.row) return;
    a[o] = x - p.x;
    a[o + 1] = z - p.z;
    a[o + 2] = cell;
    a[o + 3] = n.row;
    this.changed = true;
  }

  private visit(n: Node, cam: THREE.Vector3): void {
    n.used = this.frame;
    const size = (Q << n.level) * TERRAIN_CELL;
    if (n.level > 0) {
      const x = -MAP_HALF + (n.i + 0.5) * size;
      const z = -MAP_HALF + (n.j + 0.5) * size;
      const dx = Math.max(0, Math.abs(cam.x - x) - size / 2);
      const dz = Math.max(0, Math.abs(cam.z - z) - size / 2);
      const dy = Math.max(0, cam.y - this.high[n.level][n.j * (TERRAIN_N / Q >> n.level) + n.i]);
      const lim = size * this.k * (n.split ? 1.08 : 1);
      if (dx * dx + dy * dy + dz * dz < lim * lim) {
        const kids: Node[] = [];
        // Yakındaki çeyrek önce
        const first = (cam.x > x ? 1 : 0) + (cam.z > z ? 2 : 0);
        for (let m = 0; m < 4; m++) {
          const q = first ^ m;
          const k = this.node(n.level - 1, n.i * 2 + (q & 1), n.j * 2 + (q >> 1), false);
          if (k) kids.push(k);
        }
        // Dördü de hazır değilse kendisi çizilir
        if (kids.length === 4) {
          n.split = true;
          for (const k of kids) this.visit(k, cam);
          return;
        }
      }
    }
    n.split = false;
    this.show(n);
  }

  private node(l: number, i: number, j: number, force: boolean): Node | null {
    const k = key(l, i, j);
    const old = this.nodes.get(k);
    if (old) {
      // Bu karede gerekli: boş satır aranırken bırakılmasın
      old.used = this.frame;
      return old;
    }
    if (this.left <= 0 && !force) return null;
    const row = this.take();
    if (row < 0) return null;
    this.left--;
    const n: Node = { level: l, i, j, row, top: 0, used: this.frame, split: false };
    this.fill(n);
    this.nodes.set(k, n);
    return n;
  }

  /** Düğümün köşe yükseklikleri dokudaki satırına (sıra gridOf'takiyle aynı). */
  private fill(n: Node): void {
    const l = n.level;
    const src = this.level[l];
    const sw = (TERRAIN_N >> l) + 1;
    const i0 = n.i * Q;
    const j0 = n.j * Q;
    const out = this.tall;
    let o = n.row * VERTS;
    let top = 0;
    const drop = this.skirt(l);
    each((a, b, skirt) => {
      const h = Math.max(0, l || this.exact ? src[(j0 + b) * sw + i0 + a] : shown(i0 + a, j0 + b));
      if (h > top) top = h;
      out[o++] = skirt ? h - drop : h;
    });
    n.top = top;
    if (this.simple) return this.build(n);
    texRect(this.renderer, this.tex, out, VERTS, 0, n.row, VERTS, 1, 'r');
  }

  /** Sade zemin: düğümün kendi ağı (köşeler düğümün köşesine göre; normal ve renk dokudan). */
  private build(n: Node): void {
    const cell = TERRAIN_CELL * (1 << n.level);
    const x = -MAP_HALF + n.i * Q * cell;
    const z = -MAP_HALF + n.j * Q * cell;
    let m = this.plain[n.row];
    if (!m) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(VERTS * 3), 3));
      g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(VERTS * 2), 2, true));
      g.setIndex(this.index ??= indexOf());
      m = new THREE.Mesh(g, this.mesh.material);
      m.frustumCulled = false;
      m.matrixAutoUpdate = false;
      m.renderOrder = GROUND_ORDER;
      m.visible = false;
      this.plain[n.row] = m;
      this.group.add(m);
    }
    const pos = m.geometry.getAttribute('position') as THREE.BufferAttribute;
    const uv = m.geometry.getAttribute('uv') as THREE.BufferAttribute;
    const p = pos.array as Float32Array;
    const u = uv.array as Uint16Array;
    let k = 0;
    each((a, b) => {
      p[k * 3] = a * cell;
      p[k * 3 + 1] = this.tall[n.row * VERTS + k];
      p[k * 3 + 2] = b * cell;
      u[k * 2] = uvOf(x + a * cell);
      u[k * 2 + 1] = uvOf(z + b * cell);
      k++;
    });
    pos.needsUpdate = true;
    uv.needsUpdate = true;
    m.position.set(x, 0, z);
    m.updateMatrix();
    m.matrixWorld.copy(m.matrix);
  }
}

/** Dünyadaki metre → sade zeminin renk dokusu (plainGround.ts; 0..1, 16 bit). */
const uvOf = (m: number): number => Math.min(65535, Math.max(0, Math.round((m / MAP_SIZE + 0.5) * 65535)));

/** Düğümün köşeleri sırayla: yüzey, sonra kenarı dolanan etek. */
function each(vert: (a: number, b: number, skirt: boolean) => void): void {
  for (let b = 0; b <= Q; b++) for (let a = 0; a <= Q; a++) vert(a, b, false);
  for (let a = 0; a < Q; a++) vert(a, 0, true);
  for (let b = 0; b < Q; b++) vert(Q, b, true);
  for (let a = Q; a > 0; a--) vert(a, Q, true);
  for (let b = Q; b > 0; b--) vert(0, b, true);
}

/** Bütün düğümlerin ortak ızgarası: köşenin karesi (x, z) ve dokudaki sırası (y); üçgenler. */
function gridOf(): THREE.InstancedBufferGeometry {
  const g = new THREE.InstancedBufferGeometry();
  const pos = new Float32Array(VERTS * 3);
  let o = 0;
  each((a, b) => {
    pos[o * 3] = a;
    pos[o * 3 + 1] = o;
    pos[o * 3 + 2] = b;
    o++;
  });
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setIndex(indexOf());
  return g;
}

/** Üçgen sırası: yüzey ve etek. */
function indexOf(): THREE.BufferAttribute {
  const w = Q + 1;
  const t = new Uint16Array(Q * Q * 6 + 4 * Q * 6);
  let q = 0;
  for (let b = 0; b < Q; b++) {
    for (let a = 0; a < Q; a++) {
      const v = b * w + a;
      t[q++] = v; t[q++] = v + w + 1; t[q++] = v + 1;
      t[q++] = v; t[q++] = v + w; t[q++] = v + w + 1;
    }
  }
  const ring = 4 * Q;
  const edge = (e: number): number => {
    const a = e % ring;
    if (a < Q) return a;
    if (a < 2 * Q) return (a - Q) * w + Q;
    if (a < 3 * Q) return Q * w + (3 * Q - a);
    return (4 * Q - a) * w;
  };
  for (let e = 0; e < ring; e++) {
    const a = edge(e);
    const b = edge(e + 1);
    const c = w * w + e;
    const d = w * w + ((e + 1) % ring);
    t[q++] = a; t[q++] = c; t[q++] = b;
    t[q++] = b; t[q++] = c; t[q++] = d;
  }
  return new THREE.BufferAttribute(t, 1);
}
