// Yılbaşı görünümlerinin parça geometrileri (2026-12-11): ren geyiği boynuzu ve çanlar, Noel Baba'nın kızağı (yan panolar, kayaklar,
// oturak, hediye çuvalı, hediyeler, fenerler, şeker kamışı, çobanpüskülü). festive.ts uçağa yerleştirir, festiveFx.ts patlamada
// saçılan hediyeleri buradan alır. Hepsi köşe renkli ve indekssiz (birleştirilebilir), yerel eksende: +y yukarı, +z ileri (uçağın
// burnu), +x sol. Ölçüler metre, k katıyla büyür. fine: önizlemedeki ince bölünme (oyunda kaba).

import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export type Geo = THREE.BufferGeometry;
export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** Köşe rengini bütün geometriye yaz. */
export function paint(g: Geo, color: number | THREE.Color): Geo {
  const c = color instanceof THREE.Color ? color : new THREE.Color(color);
  const n = g.getAttribute('position').count;
  const a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    a[i * 3] = c.r;
    a[i * 3 + 1] = c.g;
    a[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return g;
}

/** İndekssiz; yalnız yer, normal ve renk kalır (birleştirmeye hazır). */
export function clean(g: Geo): Geo {
  const n = g.index ? g.toNonIndexed() : g;
  for (const k of Object.keys(n.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'color') n.deleteAttribute(k);
  return n;
}

/** Boya ve temizle. */
const pc = (g: Geo, color: number | THREE.Color) => paint(clean(g), color);

/** x'te aynala: sarım da ters çevrilir (tek yüzlü malzemede içi dışına dönmesin). */
export function mirrorX(g: Geo): Geo {
  const m = clean(g.clone()).scale(-1, 1, 1);
  for (const name of Object.keys(m.attributes)) {
    const a = m.getAttribute(name);
    const s = a.itemSize;
    const arr = a.array as Float32Array;
    for (let t = 0; t + 2 < a.count; t += 3) {
      for (let c = 0; c < s; c++) {
        const i1 = (t + 1) * s + c;
        const i2 = (t + 2) * s + c;
        const x = arr[i1];
        arr[i1] = arr[i2];
        arr[i2] = x;
      }
    }
  }
  return m;
}

/** Geometrileri tek geometride birleştir (boşsa null). */
export function merge(list: Geo[]): Geo | null {
  if (!list.length) return null;
  return list.length === 1 ? list[0] : mergeGeometries(list)!;
}

/**
 * Sivrilen boru (boynuz, dal, kayak, sap): yol boyunca yarıçap r0'dan r1'e, köşe rengi c0'dan c1'e; uçta yuvarlak kapak. Halkalar
 * paralel taşınan çerçeveyle (kıvrımda burulmaz); normaller pürüzsüz.
 */
export function taperTube(
  path: THREE.Vector3[], r0: number, r1: number, radial: number, segs: number, c0: number | THREE.Color, c1: number | THREE.Color, cap = true,
): Geo {
  const curve = new THREE.CatmullRomCurve3(path, false, 'centripetal');
  const fr = curve.computeFrenetFrames(segs, false);
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  const ca = new THREE.Color(c0);
  const cb = new THREE.Color(c1);
  const c = new THREE.Color();
  const n = new THREE.Vector3();
  for (let i = 0; i <= segs; i++) {
    const t = i / segs;
    const p = curve.getPointAt(t);
    const r = r0 + (r1 - r0) * Math.pow(t, 0.85);
    c.copy(ca).lerp(cb, Math.pow(t, 1.6));
    for (let j = 0; j < radial; j++) {
      const a = (j / radial) * Math.PI * 2;
      n.copy(fr.normals[i]).multiplyScalar(Math.cos(a)).addScaledVector(fr.binormals[i], Math.sin(a));
      pos.push(p.x + n.x * r, p.y + n.y * r, p.z + n.z * r);
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < segs; i++) {
    for (let j = 0; j < radial; j++) {
      const a = i * radial + j;
      const b = i * radial + ((j + 1) % radial);
      const d = (i + 1) * radial + j;
      const e = (i + 1) * radial + ((j + 1) % radial);
      idx.push(a, b, d, b, e, d);
    }
  }
  if (cap) {
    const end = curve.getPointAt(1);
    const tan = curve.getTangentAt(1);
    const tip = pos.length / 3;
    pos.push(end.x + tan.x * r1 * 1.3, end.y + tan.y * r1 * 1.3, end.z + tan.z * r1 * 1.3);
    col.push(cb.r, cb.g, cb.b);
    for (let j = 0; j < radial; j++) idx.push(segs * radial + j, segs * radial + ((j + 1) % radial), tip);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return clean(g);
}

// ------------------------------------------------------------------ ren geyiği

/** Boynuz rengi: dipte koyu kahve, uçlarda açık fildişi (gerçek ren geyiği boynuzu gibi). */
const ANTLER = { base: 0x4e3220, mid: 0x7b5636, tip: 0xe3d2ad };

export interface Antler {
  /** Sol boynuz (+x), dibi yerel başlangıçta; sağı aynası. */
  geo: Geo;
  /** Çanların asılacağı dal uçları (dalın ucundan biraz geride, alt yüzü). */
  hang: THREE.Vector3[];
  /** Çarpışma yoklaması için örnekler (nokta ve yarıçap; dipteki ilk 8 cm hariç). */
  probe: { p: THREE.Vector3; r: number }[];
}

/**
 * Dallı boynuz (sol, +x), H boyunda: kalın ana dal önce yana ve geriye, sonra yukarı ve öne kıvrılır; öne uzanan kaş dalı (gerçek ren
 * geyiğinde yüzün üstüne uzanan "kürek"), öne ikinci dal, geriye bir dal, tepede öne ve dışa iki uç (ana dalın ucuyla üç uçlu taç).
 * Dipte boynuz kökü halkası; dip gövdenin içine iner (eğik yüzeyde boşluk kalmasın).
 */
export function antlerGeo(H: number, fine: boolean): Antler {
  const S = (x: number, y: number, z: number) => V(x * H, y * H, z * H);
  const radial = fine ? 8 : 5;
  const parts: Geo[] = [];
  const probe: Antler['probe'] = [];
  const hang: THREE.Vector3[] = [];
  const beam = [S(0, -0.1, 0), S(0.02, 0.05, -0.01), S(0.1, 0.22, -0.09), S(0.24, 0.42, -0.18), S(0.4, 0.62, -0.18), S(0.52, 0.8, -0.09), S(0.58, 0.93, 0.04), S(0.6, 1.0, 0.15)];
  const rb0 = 0.078 * H;
  const rb1 = 0.034 * H;
  parts.push(taperTube(beam, rb0, rb1, radial, fine ? 22 : 9, ANTLER.base, ANTLER.tip));
  const beamCurve = new THREE.CatmullRomCurve3(beam, false, 'centripetal');
  /** Ana daldan t noktasında çıkan dal. */
  const tine = (t: number, pts: THREE.Vector3[], scale = 1, bell = false) => {
    const o = beamCurve.getPointAt(t);
    const path = [o, ...pts.map((p) => o.clone().add(p.multiplyScalar(scale)))];
    const r0 = (rb0 + (rb1 - rb0) * Math.pow(t, 0.85)) * 0.72;
    parts.push(taperTube(path, r0, 0.022 * H, radial, fine ? 9 : 5, ANTLER.mid, ANTLER.tip));
    const c = new THREE.CatmullRomCurve3(path, false, 'centripetal');
    for (let i = 1; i <= 6; i++) probe.push({ p: c.getPointAt(i / 6), r: r0 * (1 - i / 9) + 0.012 });
    if (bell) {
      // Çan dal ucunun biraz gerisinden, alt yüzünden asılır
      const p = c.getPointAt(0.86);
      hang.push(p.setY(p.y - r0 * 0.4));
    }
  };
  // Kaş dalı: öne ve yukarı (burnun üstüne)
  tine(0.09, [S(0.03, 0.08, 0.11), S(0.05, 0.14, 0.23), S(0.04, 0.16, 0.34)], 1, true);
  // İkinci dal: öne ve dışa
  tine(0.3, [S(0.06, 0.09, 0.11), S(0.1, 0.19, 0.21)], 1, false);
  // Geriye dal
  tine(0.52, [S(0.09, 0.1, -0.1), S(0.13, 0.22, -0.15)], 1, true);
  // Tepe: öne ve dışa iki uç
  tine(0.74, [S(0.03, 0.11, 0.1), S(0.05, 0.2, 0.17)], 1, false);
  tine(0.86, [S(0.1, 0.08, -0.02), S(0.18, 0.16, -0.01)], 1, true);
  for (let i = 0; i <= 12; i++) {
    const t = i / 12;
    const p = beamCurve.getPointAt(t);
    if (p.y < 0.08 * H) continue;
    probe.push({ p, r: rb0 + (rb1 - rb0) * Math.pow(t, 0.85) + 0.012 });
  }
  // Boynuz kökü halkası (pürüzlü taç)
  const burr = new THREE.TorusGeometry(rb0 * 1.08, rb0 * 0.38, fine ? 5 : 3, fine ? 12 : 7).rotateX(Math.PI / 2);
  const bp = burr.getAttribute('position');
  for (let i = 0; i < bp.count; i++) {
    const a = Math.atan2(bp.getZ(i), bp.getX(i));
    const k = 1 + 0.18 * Math.sin(a * 7) * Math.sin(a * 3 + 1);
    bp.setXYZ(i, bp.getX(i) * k, bp.getY(i), bp.getZ(i) * k);
  }
  burr.computeVertexNormals();
  parts.push(pc(burr.translate(0, 0.07 * H, -0.006 * H), ANTLER.base));
  return { geo: merge(parts)!, hang, probe };
}

/** Çan (asılma noktası başlangıçta, h boyunda aşağı sarkar): kubbe, açılan ağız, içte tokmak, üstte halka. */
export function bellGeo(h: number, fine: boolean): Geo {
  const seg = fine ? 14 : 8;
  // Dıştan: tepeden ağza; ağızdan içe döner (içi koyu)
  const outer = [[0.0, -0.06], [0.17, -0.07], [0.28, -0.16], [0.33, -0.36], [0.37, -0.6], [0.46, -0.84], [0.6, -0.98], [0.63, -1.02]]
    .map(([r, y]) => new THREE.Vector2(r * h, y * h));
  const inner = [[0.63, -1.02], [0.56, -1.0], [0.44, -0.86], [0.33, -0.6], [0.27, -0.35], [0.0, -0.3]].map(([r, y]) => new THREE.Vector2(r * h, y * h));
  const shell = new THREE.LatheGeometry(outer.reverse(), seg);
  const cave = new THREE.LatheGeometry(inner.reverse(), seg);
  const parts = [pc(shell, 0xe0ad3a), pc(cave, 0x7a5a1c)];
  parts.push(pc(new THREE.SphereGeometry(0.14 * h, fine ? 8 : 5, fine ? 6 : 4).translate(0, -1.0 * h, 0), 0xb8862a));
  // Dudak: ağızda kalın halka (ışığı yakalar)
  parts.push(pc(new THREE.TorusGeometry(0.62 * h, 0.035 * h, 4, seg).rotateX(Math.PI / 2).translate(0, -1.0 * h, 0), 0xf2c860));
  parts.push(pc(new THREE.TorusGeometry(0.11 * h, 0.032 * h, 4, fine ? 10 : 6).translate(0, 0.04 * h, 0), 0xd9a632));
  return merge(parts)!;
}

/** Küçük kırmızı fiyonk (dal ucuna ya da ipe bağlı): iki ilmek, iki uç, düğüm; s boyunda. */
export function bowGeo(s: number, color: number, fine: boolean): Geo {
  const parts: Geo[] = [];
  for (const sd of [-1, 1]) {
    parts.push(pc(new THREE.TorusGeometry(s * 0.32, s * 0.1, 3, fine ? 10 : 6).scale(1, 0.62, 0.6).rotateZ(sd * 0.5).translate(sd * s * 0.3, 0, 0), color));
    parts.push(pc(new THREE.BoxGeometry(s * 0.14, s * 0.55, s * 0.05).rotateZ(sd * 0.35).translate(sd * s * 0.16, -s * 0.36, 0), color));
  }
  parts.push(pc(new THREE.SphereGeometry(s * 0.13, fine ? 8 : 5, fine ? 6 : 3), color));
  return merge(parts)!;
}

// ------------------------------------------------------------------ hediyeler

/** Hediye paketi (tabanı y = 0): kutu, iki kurdele bandı ve üstte fiyonk. */
export function giftGeo(w: number, h: number, d: number, paper: number, ribbon: number, fine: boolean): Geo {
  const p = giftParts(w, h, d, fine);
  return merge([paint(p.paper, paper), paint(p.ribbon, ribbon)])!;
}

/** Hediyenin kağıdı ve kurdelesi ayrı (patlamada örnekli çizimde renkleri ayrı verilir); beyaz. */
export function giftParts(w: number, h: number, d: number, fine: boolean): { paper: Geo; ribbon: Geo } {
  const box = fine ? new RoundedBoxGeometry(w, h, d, 2, Math.min(w, h, d) * 0.06) : new THREE.BoxGeometry(w, h, d);
  const paper = pc(box.translate(0, h / 2, 0), 0xffffff);
  const e = Math.min(w, d) * 0.03 + 0.004;
  const rb: Geo[] = [
    new THREE.BoxGeometry(w + e, h + e, d * 0.16).translate(0, h / 2, 0),
    new THREE.BoxGeometry(w * 0.16, h + e, d + e).translate(0, h / 2, 0),
  ].map((g) => pc(g, 0xffffff));
  const s = Math.min(w, d) * 0.55;
  const bow = bowGeo(s, 0xffffff, fine).rotateX(-Math.PI / 2 + 0.5).translate(0, h + s * 0.18, 0);
  rb.push(bow);
  return { paper, ribbon: merge(rb)! };
}

/** Şeker kamışı: kırmızı-beyaz sarmal çizgili, tepesi kıvrık; dibi başlangıçta, L boyunda. */
export function candyCaneGeo(L: number, fine: boolean): Geo {
  const r = L * 0.055;
  const path = [V(0, 0, 0), V(0, L * 0.4, 0), V(0, L * 0.78, 0), V(0, L * 0.92, -L * 0.04), V(0, L * 0.98, -L * 0.14), V(0, L * 0.93, -L * 0.25), V(0, L * 0.82, -L * 0.28)];
  const g = taperTube(path, r, r * 0.95, fine ? 10 : 6, fine ? 26 : 12, 0xffffff, 0xffffff);
  // Sarmal çizgi: yol boyunca konum ve çevre açısından
  const pos = g.getAttribute('position');
  const col = g.getAttribute('color');
  const red = new THREE.Color(0xd0141c);
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const x = pos.getX(i);
    const s = y + Math.max(0, -z) * 1.4;
    const a = Math.atan2(x, z + (y > L * 0.8 ? L * 0.14 : 0));
    const stripe = (s / (L * 0.16) + a / (Math.PI * 2)) % 1;
    if ((stripe + 1) % 1 < 0.42) col.setXYZ(i, red.r, red.g, red.b);
  }
  return g;
}

// ------------------------------------------------------------------ kızak

/** Kızağın yerel ölçüleri (k = 1; büyük bombardıman uçağında 0,85–1,35 kat). */
export const SLEIGH = {
  /** Kayak dibinden zemine (taban altı). */
  floor: 0.34,
  /** Dış en. */
  width: 1.5,
  /** Pano kalınlığı. */
  panel: 0.07,
  /** Kayakların arası (yarısı). */
  runnerX: 0.62,
  /** Kayakların önü ve arkası (z). */
  front: 1.98,
  back: -1.76,
};

/**
 * Kızağın hacmini kaplayan küreler (k = 1, yerel eksen: x, y, z, yarıçap): yerleştirmede uçağın yüzeylerine (anten teli, namlu,
 * taret kubbesi) değmesin diye. Hepsi tabanın üstünde (en alt nokta y ≈ 0,4): taban sırta oturduğu için gövdeye değmeleri sayılmaz.
 */
export const SLEIGH_PROBES: [number, number, number, number][] = [
  ...[-1.4, -0.7, 0, 0.7].flatMap((z): [number, number, number, number][] => [[0.72, 0.62, z, 0.2], [-0.72, 0.62, z, 0.2]]),
  [0.72, 1.1, -1.4, 0.2], [-0.72, 1.1, -1.4, 0.2], [0.72, 1.35, -1.65, 0.15], [-0.72, 1.35, -1.65, 0.15],
  [0.7, 1.0, 1.35, 0.22], [-0.7, 1.0, 1.35, 0.22],
  [0, 1.2, -1.6, 0.25], [0.45, 1.15, -1.6, 0.2], [-0.45, 1.15, -1.6, 0.2],
  [0, 1.05, -1.05, 0.45], [0, 1.6, -1.0, 0.3], [0, 0.65, 0.45, 0.25],
  [0.95, 1.0, 1.2, 0.15], [-0.95, 1.0, 1.2, 0.15], [0.62, 0.6, 1.85, 0.18], [-0.62, 0.6, 1.85, 0.18],
];

export interface SleighParts {
  lacquer: Geo[];
  gold: Geo[];
  matte: Geo[];
  /** Fener camı (kendinden ışıklı). */
  glass: Geo[];
  /** Fenerlerin ortası (gece lambası). */
  lanterns: THREE.Vector3[];
  /** Kayakların altında ayakların z'si (yerleştirmede gövdeye uzatılır). */
  feet: number[];
}

/** Yan panonun dış çizgisi (z, y): kıvrık ön uç, alçak kapı, yüksek arka. */
function panelShape(): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-1.55, 0.34);
  s.lineTo(1.05, 0.34);
  s.bezierCurveTo(1.35, 0.34, 1.62, 0.48, 1.68, 0.78);
  s.bezierCurveTo(1.74, 1.08, 1.6, 1.3, 1.4, 1.28);
  s.bezierCurveTo(1.22, 1.26, 1.18, 1.08, 1.32, 1.03);
  s.bezierCurveTo(1.38, 1.0, 1.3, 0.95, 1.16, 0.96);
  s.bezierCurveTo(0.8, 0.98, 0.45, 0.8, 0.05, 0.8);
  s.bezierCurveTo(-0.45, 0.8, -0.85, 0.98, -1.15, 1.22);
  s.bezierCurveTo(-1.35, 1.4, -1.52, 1.58, -1.72, 1.56);
  s.bezierCurveTo(-1.86, 1.55, -1.9, 1.42, -1.8, 1.34);
  s.bezierCurveTo(-1.7, 1.26, -1.62, 1.0, -1.62, 0.8);
  s.lineTo(-1.55, 0.34);
  return s;
}

/** Spiral (süs): merkez (z, y), dıştan içe r0 → r1, dönüş sayısı, başlangıç açısı ve yönü. */
function spiral(cz: number, cy: number, r0: number, r1: number, turns: number, a0: number, dir: number, n: number): THREE.Vector2[] {
  const out: THREE.Vector2[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const a = a0 + dir * t * turns * Math.PI * 2;
    const r = r0 + (r1 - r0) * t;
    out.push(new THREE.Vector2(cz + Math.cos(a) * r, cy + Math.sin(a) * r));
  }
  return out;
}

/**
 * Noel Baba'nın kızağı (k = 1 ölçüsünde, yerel eksende; kayakların dibi y = 0, ön +z): kızıl cilalı yan panolar, altın kenar şeridi, yanlarda
 * altın sarmal süs, kıvrık ön uç ve altın top, pirinç kayaklar ve dikmeler, yeşil kadife oturak ve arkalık, oturakta ağzına kadar dolu
 * hediye çuvalı (altın ipli), ağzından taşan hediyeler ve şeker kamışı, ayak boşluğunda hediyeler, önde iki fener, yanlarda çanlar,
 * ön uçlarda çobanpüskülü.
 */
export function sleighGeo(fine: boolean, giftColors: number[], seed: () => number): SleighParts {
  const out: SleighParts = { lacquer: [], gold: [], matte: [], glass: [], lanterns: [], feet: [] };
  const RED = 0xb0101c;
  const GOLD = 0xe2b040;
  const VELVET = 0x1d5a34;
  const W = SLEIGH.width;
  const t = SLEIGH.panel;
  const shape = panelShape();
  const curveSeg = fine ? 10 : 5;
  for (const sd of [1, -1]) {
    const panel = new THREE.ExtrudeGeometry(shape, { depth: t, bevelEnabled: true, bevelThickness: 0.014, bevelSize: 0.014, bevelSegments: fine ? 2 : 1, curveSegments: curveSeg });
    panel.rotateY(-Math.PI / 2).translate(sd > 0 ? W / 2 : -W / 2 + t, 0, 0);
    out.lacquer.push(pc(panel, RED));
    // Altın kenar şeridi: panonun üst kenarı boyunca (ön kıvrımdan arka kıvrıma), dış yüzde
    const xo = sd * (W / 2 + 0.006);
    const top: THREE.Vector3[] = [];
    for (const c of shape.curves.slice(1, 10)) for (const p of c.getPoints(fine ? 10 : 5)) {
      const q = V(xo, p.y, p.x);
      if (!top.length || top[top.length - 1].distanceTo(q) > 0.02) top.push(q);
    }
    out.gold.push(taperTube(top, 0.026, 0.026, fine ? 6 : 4, fine ? 90 : 40, GOLD, GOLD));
    // Alt şerit ve öne kıvrılan ucu
    const low = [V(xo + sd * 0.012, 0.47, -1.5), V(xo + sd * 0.012, 0.47, 0.2), V(xo + sd * 0.012, 0.5, 0.95), V(xo + sd * 0.008, 0.62, 1.38), V(xo, 0.8, 1.56)];
    out.gold.push(taperTube(low, 0.018, 0.016, fine ? 6 : 4, fine ? 30 : 14, GOLD, GOLD));
    // Yan süs: ortada iki aynalı altın sarmal ve aralarında küçük yaprak
    for (const m of [1, -1]) {
      const sp = spiral(0.05 + m * 0.24, 0.62, 0.13, 0.025, 1.35, m > 0 ? Math.PI : 0, -m, fine ? 40 : 18).map((p) => V(xo + sd * 0.012, p.y, p.x));
      out.gold.push(taperTube(sp, 0.014, 0.011, fine ? 5 : 3, fine ? 40 : 16, GOLD, GOLD));
    }
    out.gold.push(pc(new THREE.SphereGeometry(0.035, fine ? 8 : 5, fine ? 6 : 4).scale(0.5, 1, 1).translate(xo + sd * 0.012, 0.62, 0.05), GOLD));
    // Ön kıvrımın içinde altın top
    out.gold.push(pc(new THREE.SphereGeometry(0.06, fine ? 10 : 6, fine ? 8 : 4).translate(sd * (W / 2 - t / 2), 1.11, 1.3), GOLD));
  }
  const inner = W - 2 * t;
  // Taban, ön pano (üstü öne yatık), arkalık (kemerli, üstü arkaya yatık)
  out.lacquer.push(pc(new THREE.BoxGeometry(inner, 0.05, 2.6).translate(0, 0.365, -0.25), 0x7c0c14));
  out.lacquer.push(pc(new THREE.BoxGeometry(inner, 0.66, 0.06).rotateX(0.32).translate(0, 0.66, 1.16), RED));
  const back = new THREE.Shape();
  back.moveTo(-inner / 2, 0);
  back.lineTo(inner / 2, 0);
  back.lineTo(inner / 2, 1.0);
  back.quadraticCurveTo(0, 1.34, -inner / 2, 1.0);
  back.lineTo(-inner / 2, 0);
  const backG = new THREE.ExtrudeGeometry(back, { depth: 0.07, bevelEnabled: false, curveSegments: curveSeg });
  const backM = new THREE.Matrix4().makeRotationX(-0.14).setPosition(0, 0.36, -1.62);
  out.lacquer.push(pc(backG.applyMatrix4(backM), RED));
  const arch: THREE.Vector3[] = [];
  for (let i = 0; i <= (fine ? 16 : 8); i++) {
    const u = i / (fine ? 16 : 8);
    const x = -inner / 2 + inner * u;
    const y = 1.0 + (1 - (2 * u - 1) ** 2) * 0.17;
    arch.push(V(x, y, 0.08).applyMatrix4(backM));
  }
  out.gold.push(taperTube(arch, 0.022, 0.022, fine ? 6 : 4, fine ? 24 : 10, GOLD, GOLD));
  // Oturak ve arkalık minderi (yeşil kadife)
  out.matte.push(pc(new RoundedBoxGeometry(inner - 0.04, 0.18, 0.62, fine ? 3 : 1, 0.06).translate(0, 0.48, -1.22), VELVET));
  out.matte.push(pc(new RoundedBoxGeometry(inner - 0.08, 0.62, 0.13, fine ? 3 : 1, 0.05).rotateX(-0.14).translate(0, 0.9, -1.5), VELVET));
  // Kayaklar: arkada hafif kalkık, önde yukarı ve geriye kıvrılan sarmal
  const rx = SLEIGH.runnerX;
  for (const sd of [1, -1]) {
    const x = sd * rx;
    const run = [V(x, 0.07, -1.76), V(x, 0.018, -1.6), V(x, 0.018, -0.6), V(x, 0.018, 0.6), V(x, 0.02, 1.25), V(x, 0.07, 1.62), V(x, 0.3, 1.9), V(x, 0.6, 1.98), V(x, 0.82, 1.85), V(x, 0.83, 1.66), V(x, 0.69, 1.6), V(x, 0.6, 1.7)];
    out.gold.push(taperTube(run, 0.04, 0.03, fine ? 7 : 4, fine ? 70 : 30, 0xc99a3a, GOLD));
    // Dikmeler: kayaktan tabana (hafif içe)
    for (const z of [-1.25, -0.25, 0.75]) {
      out.gold.push(taperTube([V(x, 0.03, z), V(x * 0.96, 0.2, z), V(x * 0.9, 0.36, z + 0.02)], 0.026, 0.022, fine ? 6 : 4, 3, 0xc99a3a, 0xc99a3a, false));
    }
    // Ön kıvrımla pano arasında ince çubuk
    out.gold.push(taperTube([V(x, 0.62, 1.7), V(sd * (W / 2 - 0.02), 0.86, 1.6)], 0.016, 0.016, 4, 2, GOLD, GOLD, false));
  }
  out.feet.push(-1.25, -0.25, 0.75);
  // Hediye çuvalı: oturakta, arkalığa yaslanmış
  const sackH = 1.12;
  const sack = sackGeo(0.5, sackH, fine, seed);
  const sackM = new THREE.Matrix4().makeRotationX(-0.1).setPosition(0, 0.55, -1.05);
  out.matte.push(sack.applyMatrix4(sackM));
  // Boyundaki altın ip ve fiyonk
  const neckY = sackH * 0.83;
  out.gold.push(pc(new THREE.TorusGeometry(0.255, 0.032, fine ? 6 : 4, fine ? 22 : 12).rotateX(Math.PI / 2).translate(0, neckY, 0).applyMatrix4(sackM), GOLD));
  out.gold.push(bowGeo(0.22, 0xffffff, fine).translate(0, neckY, 0.27).applyMatrix4(sackM));
  for (const sd of [-1, 1]) {
    const end = [V(sd * 0.02, neckY - 0.02, 0.29), V(sd * 0.07, neckY - 0.14, 0.33), V(sd * 0.05, neckY - 0.3, 0.36)].map((p) => p.applyMatrix4(sackM));
    out.gold.push(taperTube(end, 0.018, 0.012, 4, fine ? 8 : 4, GOLD, GOLD));
  }
  // Ağızdan taşan hediyeler ve şeker kamışı
  const col = (i: number) => giftColors[i % giftColors.length];
  const rib = (c: number) => (c === 0xe0a82a ? 0xc8141e : 0xf0c445);
  const put = (g: Geo, m: THREE.Matrix4) => out.lacquer.push(g.applyMatrix4(m));
  const mouth = (x: number, z: number, rx_: number, rz: number, ry: number, y: number) => new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx_, ry, rz)).setPosition(x, y, z).premultiply(sackM);
  const r = () => seed();
  const giftsAt: [number, number, number, number, number, number, number, number, number][] = [
    // w, h, d, x, z, rx, rz, ry, y (çuval ekseninde)
    [0.3, 0.26, 0.28, -0.1, 0.06, 0.25, 0.32, 0.4, sackH * 0.86],
    [0.24, 0.3, 0.22, 0.13, -0.05, -0.2, -0.36, -0.3, sackH * 0.84],
    [0.2, 0.18, 0.2, 0.02, -0.1, 0.1, 0.05, 1.1, sackH * 0.97],
  ];
  giftsAt.forEach(([w, h, d, x, z, ax, az, ay, y], i) => {
    const c = col(i);
    put(giftGeo(w, h, d, c, rib(c), fine), mouth(x, z, ax, az, ay, y));
  });
  out.lacquer.push(candyCaneGeo(0.62, fine).applyMatrix4(mouth(0.17, 0.1, -0.25, -0.35, 0.6, sackH * 0.7)));
  // Ayak boşluğunda hediyeler
  const floorY = 0.39;
  const foot: [number, number, number, number, number, number][] = [
    [0.44, 0.36, 0.4, -0.24, 0.42, 0.2],
    [0.32, 0.5, 0.32, 0.27, 0.5, -0.35],
    [0.3, 0.22, 0.28, -0.2, 0.47, 0.9],
  ];
  foot.forEach(([w, h, d, x, z, ay], i) => {
    const c = col(i + 3);
    const y = i === 2 ? floorY + 0.36 : floorY;
    put(giftGeo(w, h, d, c, rib(c), fine), new THREE.Matrix4().makeRotationY(ay + (r() - 0.5) * 0.2).setPosition(x, y, z));
  });
  // Fenerler: ön köşelerde altın kollara asılı
  for (const sd of [1, -1]) {
    const arm = [V(sd * (W / 2 - 0.02), 0.96, 1.12), V(sd * (W / 2 + 0.1), 1.08, 1.16), V(sd * (W / 2 + 0.2), 1.08, 1.2)];
    out.gold.push(taperTube(arm, 0.018, 0.016, 4, fine ? 8 : 4, GOLD, GOLD, false));
    const at = V(sd * (W / 2 + 0.2), 1.06, 1.2);
    const l = lanternGeo(0.3, fine);
    out.gold.push(l.frame.translate(at.x, at.y, at.z));
    out.glass.push(l.glass.translate(at.x, at.y, at.z));
    out.lanterns.push(V(at.x, at.y - 0.15, at.z));
  }
  // Çanlar: yanlarda üç yerde, kenar şeridinden asılı
  for (const sd of [1, -1]) {
    for (const [z, y] of [[1.43, 1.0], [0.62, 0.85], [-0.95, 1.06]]) {
      const x = sd * (W / 2 + 0.075);
      out.gold.push(taperTube([V(sd * (W / 2 + 0.01), y + 0.02, z), V(x, y - 0.02, z), V(x, y - 0.06, z)], 0.008, 0.008, 3, 3, 0xd8a838, 0xd8a838, false));
      out.gold.push(bellGeo(0.13, fine).translate(x, y - 0.06, z));
      out.lacquer.push(bowGeo(0.09, 0xc8141e, fine).translate(x, y + 0.01, z + 0.0));
    }
  }
  // Çobanpüskülü: ön kıvrımların dış yüzünde
  for (const sd of [1, -1]) {
    const h = hollyGeo(0.16, fine);
    const m = new THREE.Matrix4().makeRotationZ(sd * 0.0).setPosition(sd * (W / 2 + 0.02), 1.12, 1.46);
    const mm = sd < 0 ? new THREE.Matrix4().makeScale(-1, 1, 1).premultiply(m) : m;
    const leaves = h.leaves.applyMatrix4(mm);
    out.matte.push(sd < 0 ? mirrorWinding(leaves) : leaves);
    out.lacquer.push(h.berries.applyMatrix4(m));
  }
  return out;
}

/** Aynalanmış geometride sarımı çevir. */
function mirrorWinding(g: Geo): Geo {
  for (const name of Object.keys(g.attributes)) {
    const a = g.getAttribute(name);
    const s = a.itemSize;
    const arr = a.array as Float32Array;
    for (let t = 0; t + 2 < a.count; t += 3) {
      for (let c = 0; c < s; c++) {
        const i1 = (t + 1) * s + c;
        const i2 = (t + 2) * s + c;
        const x = arr[i1];
        arr[i1] = arr[i2];
        arr[i2] = x;
      }
    }
  }
  return g;
}

/** Hediye çuvalı (çuval bezi): şişkin gövde, büzülmüş boyun, açık ağız; kıvrımlar düzensiz. Tabanı y = 0. */
export function sackGeo(R: number, H: number, fine: boolean, seed: () => number): Geo {
  const prof = [[0.0, 0.0], [0.62, 0.015], [0.9, 0.09], [1.0, 0.27], [0.98, 0.47], [0.86, 0.64], [0.6, 0.77], [0.46, 0.83], [0.5, 0.88], [0.66, 0.95], [0.72, 1.0]]
    .map(([r, y]) => new THREE.Vector2(r * R, y * H));
  const seg = fine ? 26 : 12;
  const g = new THREE.LatheGeometry(prof, seg);
  const pos = g.getAttribute('position');
  const ph = seed() * 6.28;
  const light = new THREE.Color(0xb48a56);
  const dark = new THREE.Color(0x6e4c2c);
  const c = new THREE.Color();
  const col = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const a = Math.atan2(z, x);
    const v = y / H;
    // Kıvrımlar: boyuna doğru sıklaşır; ağızda kenar dalgalı
    const fold = Math.sin(a * 5 + ph + v * 3) * 0.06 + Math.sin(a * 9 - v * 5 + ph * 2) * 0.035 + (v > 0.8 ? Math.sin(a * 13 + ph) * 0.05 : 0);
    const kx = 1 + fold;
    pos.setXYZ(i, x * kx, y + (v > 0.95 ? Math.sin(a * 7 + ph) * 0.03 * H : 0), z * kx * 0.9);
    c.copy(dark).lerp(light, Math.min(1, Math.max(0, 0.55 + fold * 6 + v * 0.15)));
    col[i * 3] = c.r;
    col[i * 3 + 1] = c.g;
    col[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.computeVertexNormals();
  return clean(g);
}

/** Fener (asılma noktası başlangıçta, s boyunda): altıgen cam, altın tepe, taban ve dikmeler, üstte halka. */
export function lanternGeo(s: number, fine: boolean): { frame: Geo; glass: Geo } {
  const GOLD = 0xd9a638;
  const r = s * 0.3;
  const frame: Geo[] = [];
  frame.push(pc(new THREE.ConeGeometry(r * 1.25, s * 0.26, 6).translate(0, -s * 0.16, 0), GOLD));
  frame.push(pc(new THREE.CylinderGeometry(r * 1.15, r * 1.05, s * 0.08, 6).translate(0, -s * 0.33, 0), GOLD));
  frame.push(pc(new THREE.CylinderGeometry(r * 1.05, r * 1.25, s * 0.08, 6).translate(0, -s * 0.86, 0), GOLD));
  frame.push(pc(new THREE.SphereGeometry(r * 0.35, fine ? 8 : 5, fine ? 6 : 3).translate(0, -s * 0.95, 0), GOLD));
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    frame.push(pc(new THREE.BoxGeometry(r * 0.12, s * 0.48, r * 0.12).translate(Math.cos(a) * r * 1.02, -s * 0.6, Math.sin(a) * r * 1.02), GOLD));
  }
  frame.push(pc(new THREE.TorusGeometry(r * 0.35, r * 0.07, 3, fine ? 10 : 6).translate(0, -s * 0.02, 0), GOLD));
  const glass = clean(new THREE.CylinderGeometry(r * 0.98, r * 0.98, s * 0.46, 6, 1, true).translate(0, -s * 0.6, 0));
  return { frame: merge(frame)!, glass };
}

/** Çobanpüskülü: üç dikenli yaprak (yelpaze) ve üç kırmızı meyve; s boyunda, düzlemi yz (yandan görünür). */
export function hollyGeo(s: number, fine: boolean): { leaves: Geo; berries: Geo } {
  const leaves: Geo[] = [];
  const berries: Geo[] = [];
  const leaf = (): Geo => {
    // Kenarı dişli yaprak: ortadan iki yana yatık (orta damar kıvrımı)
    const pts: [number, number][] = [];
    const n = 7;
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      const w = Math.sin(u * Math.PI) * 0.32 * (i % 2 ? 1.15 : 0.85);
      pts.push([u, w]);
    }
    const pos: number[] = [];
    for (let i = 0; i < n; i++) {
      const [u0, w0] = pts[i];
      const [u1, w1] = pts[i + 1];
      for (const sd of [1, -1]) {
        // Orta damar hafif yüksekte
        const m0 = V(0.02, 0, u0);
        const m1 = V(0.02, 0, u1);
        const e0 = V(-0.03, sd * w0, u0);
        const e1 = V(-0.03, sd * w1, u1);
        if (sd > 0) pos.push(m0.x, m0.y, m0.z, e0.x, e0.y, e0.z, e1.x, e1.y, e1.z, m0.x, m0.y, m0.z, e1.x, e1.y, e1.z, m1.x, m1.y, m1.z);
        else pos.push(m0.x, m0.y, m0.z, e1.x, e1.y, e1.z, e0.x, e0.y, e0.z, m0.x, m0.y, m0.z, m1.x, m1.y, m1.z, e1.x, e1.y, e1.z);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.computeVertexNormals();
    return g;
  };
  const greens = [0x1c6b2c, 0x24803a, 0x175a26];
  [[0.5, 0.0], [-0.4, 0.2], [1.6, -0.1]].forEach(([a, tw], i) => {
    const g = leaf().scale(s, s * 0.9, s).rotateY(tw).rotateX(-a);
    leaves.push(paint(g, greens[i]));
  });
  for (const [y, z] of [[0.04, 0.0], [-0.03, 0.05], [0.05, 0.07]]) {
    berries.push(pc(new THREE.SphereGeometry(s * 0.12, fine ? 8 : 5, fine ? 6 : 4).translate(s * 0.06, y * s * 2, z * s * 2), 0xd0101a));
  }
  return { leaves: merge(leaves)!, berries: merge(berries)! };
}
