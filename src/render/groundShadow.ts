// Yapıların zemine düşen gölgesi (2026-12-13; boyalı haritalar, her kalite). Üs, fabrika, ev, çiftlik ve köylerin yüksek
// parçaları güneşin karşı yanına yatırılıp boyanan zemine bir kez işlenir (groundBake.ts): gölge karede yeniden çizilmez,
// telefonda maliyeti yoktur. Eskiden yalnız Yüksek kalitede, kamera yakınken gölge haritası vardı; ötekilerde yapılar
// yere değmiyor gibi duruyordu. Güneş döndükçe zeminle birlikte yenilenir.
//
// - Kaynak, yapının kendi ağıdır (ArchBatch, userData.parts): yalnız yerden yüksek ve ince olmayan parçaların üçgenleri,
//   köşeler paylaşılır (bellek: parça başına yalnız sıra). Kaba düzeylerde yalnız büyük parçalar çizilir.
// - Yapının kendi yere yatan zeminleri (pist, apron, avlu) ve yollar gölgeyi aynı dokudan okur (BAKE_SUN_GLSL).
// - Kökler her kare verilir (sync): yeni gelen gölgesi hemen işlenir, gidenin yeri yeniden boyanır.

import * as THREE from 'three';

/** Pikseli bundan kaba düzeylere gölge işlenmez (m). */
const MAX_TEXEL = 14;
/** Bundan kaba düzeylerde yalnız büyük parçalar (m). */
const BIG_TEXEL = 2.2;

interface Caster {
  mesh: THREE.Mesh;
  src: THREE.BufferGeometry;
  /** Sıranın başındaki büyük parçaların uzunluğu. */
  big: number;
  all: number;
}

interface Entry {
  casters: Caster[];
  /** Yerdeki alan (m; gölge payı hariç) ve en yüksek parça. */
  x0: number;
  z0: number;
  x1: number;
  z1: number;
  top: number;
  seen: number;
  repaint: boolean;
}

const U = {
  uBase: { value: new THREE.Vector2() },
  uT: { value: 1 },
  uN: { value: 1 },
  uShift: { value: new THREE.Vector2() },
  uJit: { value: new THREE.Vector2() },
};

/** Boyacı (groundBake.ts): alanı yeniden boya ya da yalnız üstüne gölge işle. */
export interface ShadowSink {
  touch(x0: number, z0: number, x1: number, z1: number): void;
  stamp(x0: number, z0: number, x1: number, z1: number): void;
}

export class GroundShadows {
  private readonly scene = new THREE.Scene();
  private readonly entries = new Map<THREE.Object3D, Entry>();
  private readonly material = new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3,
    uniforms: U,
    vertexShader: /* glsl */ `
      uniform vec2 uBase;
      uniform float uT;
      uniform float uN;
      uniform vec2 uShift;
      uniform vec2 uJit;
      void main() {
        vec3 p = ( modelMatrix * vec4( position, 1.0 ) ).xyz;
        vec2 q = ( p.xz - uShift * max( 0.0, p.y - modelMatrix[ 3 ].y ) ) / uT - uBase + uJit;
        gl_Position = vec4( q / uN * 2.0 - 1.0, 0.0, 1.0 );
      }`,
    // Çarparak karışır: renk ve yüzey değişmez, yalnız güneş görünürlüğü (yardımcı dokunun mavisi) koyulaşır
    fragmentShader: /* glsl */ `
      layout( location = 0 ) out vec4 oCol;
      layout( location = 1 ) out vec4 oAux;
      void main() { oCol = vec4( 1.0 ); oAux = vec4( 1.0, 1.0, 0.6, 1.0 ); }`,
    blending: THREE.CustomBlending,
    blendSrc: THREE.ZeroFactor,
    blendDst: THREE.SrcColorFactor,
    blendSrcAlpha: THREE.ZeroFactor,
    blendDstAlpha: THREE.SrcAlphaFactor,
    depthTest: false,
    depthWrite: false,
    side: THREE.DoubleSide,
    toneMapped: false,
    fog: false,
  });
  private frame = 0;
  /** Sırayla yeniden bakılan kök (yapıya sonradan eklenen bina, seviye atlama). */
  private turn = 0;
  /** Yalnız bunun gölgesi işleniyor (yeni gelen yapı). */
  private only: Entry | null = null;

  constructor() {
    this.scene.matrixWorldAutoUpdate = false;
    // Gölgelendirici yapı yokken de derlenebilsin (yükleme ekranı)
    const m = new THREE.Mesh(new THREE.BufferGeometry(), this.material);
    m.visible = false;
    this.scene.add(m);
  }

  /** Derlenecek sahne. */
  get root(): THREE.Scene {
    return this.scene;
  }

  /** Her şeyi bırak (harita değişti). */
  clear(): void {
    for (const e of this.entries.values()) this.drop(e);
    this.entries.clear();
  }

  /** Her kare: gölge düşüren kökler. userData.shadowGone: giden kökün yeri yeniden boyansın (yıkılan, taşınan yapı). */
  sync(sink: ShadowSink, roots: THREE.Object3D[]): void {
    this.frame++;
    let k = 0;
    if (++this.turn >= roots.length) this.turn = 0;
    for (const root of roots) {
      let e = this.entries.get(root);
      const look = k++ === this.turn;
      if (e && look && !this.same(root, e)) {
        this.drop(e);
        this.entries.delete(root);
        sink.touch(e.x0 - e.top * 3, e.z0 - e.top * 3, e.x1 + e.top * 3, e.z1 + e.top * 3);
        e = undefined;
      }
      if (!e) {
        e = this.make(root);
        e.repaint = !!root.userData.shadowGone;
        this.entries.set(root, e);
        if (e.casters.length) {
          const r = e.top * 3;
          this.only = e;
          sink.stamp(e.x0 - r, e.z0 - r, e.x1 + r, e.z1 + r);
          this.only = null;
        }
      }
      e.seen = this.frame;
    }
    if (this.entries.size > roots.length) {
      for (const [r, e] of this.entries) {
        if (e.seen === this.frame) continue;
        this.drop(e);
        this.entries.delete(r);
        if (e.repaint && e.casters.length) sink.touch(e.x0 - e.top * 3, e.z0 - e.top * 3, e.x1 + e.top * 3, e.z1 + e.top * 3);
      }
    }
  }

  private drop(e: Entry): void {
    for (const c of e.casters) {
      this.scene.remove(c.mesh);
      // Köşeler yapının kendi ağıyla ortak: yalnız sıra bırakılır
      c.mesh.geometry.deleteAttribute('position');
      c.mesh.geometry.dispose();
    }
  }

  private static meshes(root: THREE.Object3D): THREE.Mesh[] {
    const out: THREE.Mesh[] = [];
    root.traverse((o) => {
      if ((o as THREE.Mesh).isMesh && o.userData.parts && !(o as THREE.InstancedMesh).isInstancedMesh) out.push(o as THREE.Mesh);
    });
    return out;
  }

  private same(root: THREE.Object3D, e: Entry): boolean {
    const m = GroundShadows.meshes(root);
    let n = 0;
    for (const o of m) if (e.casters.some((c) => c.src === o.geometry)) n++;
    return n === e.casters.length && m.filter((o) => !o.userData.noShadow).length === n;
  }

  private make(root: THREE.Object3D): Entry {
    const e: Entry = { casters: [], x0: 1e9, z0: 1e9, x1: -1e9, z1: -1e9, top: 0, seen: 0, repaint: false };
    root.updateMatrixWorld(true);
    for (const m of GroundShadows.meshes(root)) {
      const g = tall(m);
      if (!g) {
        m.userData.noShadow = true;
        continue;
      }
      const mesh = new THREE.Mesh(g.geometry, this.material);
      mesh.matrixAutoUpdate = false;
      mesh.matrix.copy(m.matrixWorld);
      mesh.matrixWorld.copy(m.matrixWorld);
      mesh.frustumCulled = false;
      this.scene.add(mesh);
      e.casters.push({ mesh, src: m.geometry, big: g.big, all: g.all });
      const b = g.box.applyMatrix4(m.matrixWorld);
      e.x0 = Math.min(e.x0, b.min.x);
      e.z0 = Math.min(e.z0, b.min.z);
      e.x1 = Math.max(e.x1, b.max.x);
      e.z1 = Math.max(e.z1, b.max.z);
      e.top = Math.max(e.top, b.max.y - m.matrixWorld.elements[13]);
    }
    return e;
  }

  /**
   * Az önce boyanan dikdörtgene (m) gölgeleri işle; hedef ve makas bağlı. base: dokunun (0,0) pikselinin dünya sırası,
   * t: piksel (m), n: doku kenarı.
   */
  draw(renderer: THREE.WebGLRenderer, cam: THREE.Camera, x0: number, z0: number, x1: number, z1: number, base: THREE.Vector2, t: number, n: number, sun: THREE.Vector3): void {
    if (t > MAX_TEXEL || !this.entries.size) return;
    const cot = Math.min(3, Math.hypot(sun.x, sun.z) / Math.max(sun.y, 0.1));
    const l = Math.hypot(sun.x, sun.z) || 1;
    let some = false;
    for (const e of this.entries.values()) {
      const r = e.top * cot;
      const hit = (!this.only || e === this.only) && e.casters.length > 0 && e.x0 - r < x1 && e.x1 + r > x0 && e.z0 - r < z1 && e.z1 + r > z0;
      for (const c of e.casters) {
        c.mesh.visible = hit;
        if (!hit) continue;
        c.mesh.geometry.setDrawRange(0, t > BIG_TEXEL ? c.big : c.all);
        some = true;
      }
    }
    if (!some) return;
    U.uBase.value.copy(base);
    U.uT.value = t;
    U.uN.value = n;
    U.uShift.value.set((sun.x / l) * cot, (sun.z / l) * cot);
    // İki geçiş, yarım piksel arayla: kenar basamaklı durmasın
    for (const j of [0.25, -0.25]) {
      U.uJit.value.set(j, -j * 0.6);
      renderer.render(this.scene, cam);
    }
  }
}

/**
 * Ağın gölge düşüren parçaları: yerden yüksek, ince (tel, boru, çit) olmayanlar; büyükler başta. Kar parçaları (yüzey 32 ve
 * üstü: yığın, küreme seti, çatı karı) düşürmez: boyalı zemindeki iri dokulu gölgeleri kar yığınının çevresinde bulanık, köşeli
 * leke gibi duruyordu (2026-12-18); dipleri köşe renginde koyulaşır (snowPile.ts), Yüksek'te güneş gölgesi gerçek gölgeyi verir.
 */
function tall(m: THREE.Mesh): { geometry: THREE.BufferGeometry; big: number; all: number; box: THREE.Box3 } | null {
  const meta = m.userData.parts as Float32Array;
  const surfs = m.userData.surfs as Uint8Array | undefined;
  const p = m.geometry.getAttribute('position') as THREE.BufferAttribute;
  const a = p.array as Float32Array;
  const big: number[] = [];
  const small: number[] = [];
  let tris = 0;
  const box = new THREE.Box3();
  for (let k = 0, v = 0; k < meta.length; k += 7) {
    const n = meta[k];
    const from = v;
    v += n;
    const h = meta[k + 5] - meta[k + 2];
    const wx = meta[k + 4] - meta[k + 1];
    const wz = meta[k + 6] - meta[k + 3];
    if (meta[k + 5] < 1.9 || (h < 0.5 && meta[k + 2] < 1.9) || Math.max(h, wx, wz) < 0.9 || (surfs && surfs[k / 7] >= 32)) continue;
    let area = 0;
    for (let q = from * 3; q < v * 3; q += 9) {
      const ux = a[q + 3] - a[q];
      const uy = a[q + 4] - a[q + 1];
      const uz = a[q + 5] - a[q + 2];
      const wwx = a[q + 6] - a[q];
      const wwy = a[q + 7] - a[q + 1];
      const wwz = a[q + 8] - a[q + 2];
      area += Math.hypot(uy * wwz - uz * wwy, uz * wwx - ux * wwz, ux * wwy - uy * wwx) / 2;
    }
    if (area / Math.hypot(h, wx, wz) < 0.8) continue;
    (h > 3 && Math.max(wx, wz) > 5 ? big : small).push(from, n);
    tris += n;
    box.expandByPoint(_p.set(meta[k + 1], Math.min(0, meta[k + 2]), meta[k + 3]));
    box.expandByPoint(_p.set(meta[k + 4], meta[k + 5], meta[k + 6]));
  }
  if (!tris) return null;
  const idx = p.count > 65535 ? new Uint32Array(tris) : new Uint16Array(tris);
  let o = 0;
  let nb = 0;
  for (const list of [big, small]) {
    for (let i = 0; i < list.length; i += 2) for (let q = 0; q < list[i + 1]; q++) idx[o++] = list[i] + q;
    if (list === big) nb = o;
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', p);
  geometry.setIndex(new THREE.BufferAttribute(idx, 1));
  return { geometry, big: nb, all: o, box };
}

const _p = new THREE.Vector3();
