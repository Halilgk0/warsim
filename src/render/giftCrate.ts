// Yılbaşı ikmal sandığının 3B parçaları (ui/giftBox.ts sahnesi; erken erişim, 2026-12-10). Hepsi kodla, köşe renkli low-poly:
// ahşap sandık (yatay tahtalar, çerçeve, çapraz destek, köşe sacları, şablon yazı; dört yanı alt kenarından menteşeli, kapak ayrı,
// üstünde kurdele ve fiyonk), şeker çubuğu çizgili paraşüt ve askıları, işaret fişeği, karlı ladinler, kıvılcım (toplamalı noktalar),
// duman ve kar bulutu (yumuşak kartlar), konfeti (örnekli kâğıtlar), ışık sütunu ve yerde parıltı. Telefonda hafif kalsın diye
// parçacık sayıları sabit havuzlarda.

import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { L } from '../i18n';

type Geo = THREE.BufferGeometry;

/** Sandığın ölçüleri (m): genişlik, yükseklik, derinlik, tahta kalınlığı. */
export const CRATE = { w: 2.0, h: 1.25, d: 1.3, t: 0.07 };

const RIBBON = 0xc8182a;
const RIBBON_EDGE = 0xf0c24a;

function rng(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13;
    s ^= s >>> 17;
    s ^= s << 5;
    return ((s >>> 0) % 100000) / 100000;
  };
}

/** Geometriyi köşe renkli, dizinsiz ve yalnız konum/normal/renk taşıyan hâle getir. */
function paint(g: Geo, color: number | THREE.Color): Geo {
  const n = g.index ? g.toNonIndexed() : g;
  for (const k of Object.keys(n.attributes)) if (k !== 'position' && k !== 'normal') n.deleteAttribute(k);
  const c = color instanceof THREE.Color ? color : new THREE.Color(color);
  const count = n.getAttribute('position').count;
  const a = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    a[i * 3] = c.r;
    a[i * 3 + 1] = c.g;
    a[i * 3 + 2] = c.b;
  }
  n.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return n;
}

function box(w: number, h: number, d: number, x: number, y: number, z: number, color: number | THREE.Color, rz = 0): Geo {
  const g = new THREE.BoxGeometry(w, h, d);
  if (rz) g.rotateZ(rz);
  return paint(g.translate(x, y, z), color);
}

function shade(hex: number, k: number): THREE.Color {
  const c = new THREE.Color(hex);
  return c.multiplyScalar(k);
}

/** Şablon yazı (sandığın önü ve arkası): saydam zeminde koyu boya; ortada kurdele geçtiği için iki sütun. */
function stencilTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 256;
  const x = c.getContext('2d')!;
  x.fillStyle = 'rgba(38, 32, 22, 0.82)';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  // Kurdele ortada ~66 px: sütunlar kenardan 10 px, ortadan 60 px uzakta
  const col = (a: string, b: string, cx: number) => {
    x.font = '900 58px "Arial Black", Impact, sans-serif';
    x.fillText(a, cx, 78, 176);
    x.font = '800 40px "Arial Black", Impact, sans-serif';
    x.fillText(b, cx, 146, 168);
  };
  col(L('YILBAŞI', 'NEW YEAR'), '31.12', 98);
  col(L('İKMALİ', 'SUPPLY'), L('KIRILIR', 'FRAGILE'), 414);
  x.font = '700 25px Arial, sans-serif';
  x.fillText(L('▲  BU TARAF', '▲  THIS SIDE'), 98, 208, 176);
  x.fillText(L('YUKARI  ▲', 'UP  ▲'), 414, 208, 176);
  // Boyanın yer yer aşınması
  x.globalCompositeOperation = 'destination-out';
  const r = rng(11);
  for (let i = 0; i < 420; i++) {
    x.fillStyle = `rgba(0,0,0,${0.25 + r() * 0.6})`;
    x.fillRect(r() * 512, r() * 256, 2 + r() * 5, 1 + r() * 3);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

/**
 * Ahşap panel: yerel x genişlik, y yükseklik (alt kenar y = 0), dış yüz z = 0 (tahtalar z < 0, çerçeve dışa taşar). Menteşe ekseni
 * dış alt kenar: panel bu kenarın çevresinde döner.
 */
function panelGeo(w: number, h: number, seed: number, ribbon: 'v' | 'none'): Geo {
  const { t } = CRATE;
  const r = rng(seed);
  const parts: Geo[] = [];
  const n = 4;
  const gap = 0.012;
  const ph = (h - gap * (n - 1)) / n;
  for (let i = 0; i < n; i++) {
    const k = 0.9 + r() * 0.2;
    parts.push(box(w, ph, t, 0, ph / 2 + i * (ph + gap), -t / 2, shade(0xc8955c, k)));
  }
  // Çerçeve (dışa 2,5 cm taşar), çapraz destek, köşe sacları
  const fw = 0.13;
  const fd = 0.026;
  const frame = shade(0xa8743f, 0.95 + r() * 0.1);
  parts.push(box(w, fw, fd, 0, fw / 2, fd / 2, frame));
  parts.push(box(w, fw, fd, 0, h - fw / 2, fd / 2, frame));
  parts.push(box(fw, h - fw * 2, fd, -w / 2 + fw / 2, h / 2, fd / 2, frame));
  parts.push(box(fw, h - fw * 2, fd, w / 2 - fw / 2, h / 2, fd / 2, frame));
  const iw = w - fw * 2;
  const ih = h - fw * 2;
  const diag = Math.hypot(iw, ih);
  parts.push(box(diag - 0.05, 0.11, fd * 0.9, 0, h / 2, fd * 0.45, shade(0xb57f49, 1), Math.atan2(ih, iw)));
  const metal = 0x3c4146;
  for (const sx of [-1, 1]) {
    for (const sy of [0, 1]) {
      const y = sy ? h - 0.09 : 0.09;
      parts.push(box(0.18, 0.18, 0.008, sx * (w / 2 - 0.09), y, fd + 0.004, metal));
      parts.push(box(0.035, 0.035, 0.012, sx * (w / 2 - 0.09), y, fd + 0.01, 0x7a8088));
    }
  }
  if (ribbon === 'v') {
    parts.push(box(0.17, h + 0.004, 0.012, 0, h / 2, fd + 0.012, RIBBON));
    parts.push(box(0.025, h + 0.004, 0.014, -0.075, h / 2, fd + 0.014, RIBBON_EDGE));
    parts.push(box(0.025, h + 0.004, 0.014, 0.075, h / 2, fd + 0.014, RIBBON_EDGE));
  }
  return mergeGeometries(parts)!;
}

const WOOD = new THREE.MeshLambertMaterial({ vertexColors: true });

export interface CrateParts {
  root: THREE.Group;
  /** Dört yan (menteşe grupları): ön (+z), arka (−z), sağ (+x), sol (−x). */
  sides: THREE.Group[];
  lid: THREE.Group;
  bow: THREE.Group;
}

/** Sandık: taban, dört menteşeli yan, kapak (kurdele bantları) ve kapaktan ayrı fiyonk. */
export function buildCrate(): CrateParts {
  const { w, h, d, t } = CRATE;
  const root = new THREE.Group();
  root.name = 'sandik';
  const base = new THREE.Mesh(mergeGeometries([
    box(w, t, d, 0, t / 2, 0, shade(0xb0804c, 1)),
    // Kızaklar: sandık yerden biraz yüksek dursun, forkliftle kaldırılırdı
    box(0.12, 0.08, d, -w * 0.36, -0.04, 0, shade(0x8d6236, 1)),
    box(0.12, 0.08, d, w * 0.36, -0.04, 0, shade(0x8d6236, 1)),
  ])!, WOOD);
  root.add(base);
  const stencil = new THREE.MeshLambertMaterial({ map: stencilTexture(), transparent: true, alphaTest: 0.05, depthWrite: false });
  const sideH = h - t;
  const make = (pw: number, seed: number, decal: boolean) => {
    const g = new THREE.Group();
    const m = new THREE.Mesh(panelGeo(pw, sideH, seed, 'v'), WOOD);
    g.add(m);
    if (decal) {
      // Yazı tahtaların ve çapraz desteğin üstüne boyalı (desteğin önü 2,3 cm), kurdelenin arkasında (3,2 cm)
      const p = new THREE.Mesh(new THREE.PlaneGeometry(pw * 0.78, pw * 0.39), stencil);
      p.position.set(0, sideH * 0.5, 0.027);
      p.renderOrder = 1;
      g.add(p);
    }
    return g;
  };
  const front = make(w, 3, true);
  front.position.set(0, t, d / 2);
  const back = make(w, 5, true);
  back.position.set(0, t, -d / 2);
  back.rotation.y = Math.PI;
  const inner = d - 2 * t;
  const right = make(inner, 7, false);
  right.position.set(w / 2, t, 0);
  right.rotation.y = Math.PI / 2;
  const left = make(inner, 9, false);
  left.position.set(-w / 2, t, 0);
  left.rotation.y = -Math.PI / 2;
  // Menteşe grupları dönüşü yerel x ekseninde yapar (panelin alt kenarı); yön grubun kendi dönüşünden
  const sides = [front, back, right, left].map((p) => {
    const hinge = new THREE.Group();
    hinge.position.copy(p.position);
    hinge.rotation.y = p.rotation.y;
    p.position.set(0, 0, 0);
    p.rotation.set(0, 0, 0);
    const tilt = new THREE.Group();
    tilt.name = 'menteşe';
    tilt.add(p);
    hinge.add(tilt);
    root.add(hinge);
    return tilt;
  });

  // Kapak: tahtalar x boyunca, üstte iki kurdele bandı çapraz
  const lid = new THREE.Group();
  const lidGeo = panelGeo(w + 0.04, d + 0.04, 13, 'none').translate(0, -(d + 0.04) / 2, 0).rotateX(-Math.PI / 2);
  const bands = [
    box(0.17, 0.014, d + 0.06, 0, 0.034, 0, RIBBON),
    box(w + 0.06, 0.014, 0.17, 0, 0.036, 0, RIBBON),
    box(0.025, 0.016, d + 0.06, -0.075, 0.038, 0, RIBBON_EDGE),
    box(0.025, 0.016, d + 0.06, 0.075, 0.038, 0, RIBBON_EDGE),
  ];
  lid.add(new THREE.Mesh(mergeGeometries([lidGeo, ...bands])!, WOOD));
  lid.position.set(0, h + t, 0);
  root.add(lid);

  // Fiyonk: iki yassı halka, düğüm ve iki uç (kapaktan ayrı uçar)
  const bow = new THREE.Group();
  const loops: Geo[] = [];
  for (const s of [1, -1]) {
    const ring = new THREE.TorusGeometry(0.2, 0.05, 6, 18).scale(1.25, 0.85, 0.32).rotateZ(s * 0.5).translate(s * 0.2, 0.17, 0);
    loops.push(paint(ring, RIBBON));
    const tail = new THREE.BoxGeometry(0.11, 0.012, 0.42).rotateY(s * 0.55).translate(s * 0.14, 0.02, 0.16);
    loops.push(paint(tail, RIBBON));
  }
  loops.push(paint(new THREE.SphereGeometry(0.075, 8, 6).scale(1, 0.8, 1).translate(0, 0.07, 0), shade(RIBBON, 0.85)));
  bow.add(new THREE.Mesh(mergeGeometries(loops)!, new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 60, specular: 0x6a6a6a })));
  bow.position.set(0, h + t + 0.06, 0);
  root.add(bow);
  return { root, sides, lid, bow };
}

/** Yanları kapat (yeni sandık) ya da aç: t 0 kapalı, 1 yerde yatar. */
export function setCrateOpen(c: CrateParts, t: number[]): void {
  c.sides.forEach((s, i) => {
    s.rotation.x = (t[i] ?? 0) * (Math.PI / 2) * 0.985;
  });
}

/** Paraşüt: şeker çubuğu çizgili kubbe, askılar; sandığın tepesi yerel y = −3,1'de. */
export function buildParachute(): { root: THREE.Group; canopy: THREE.Mesh; lines: THREE.LineSegments } {
  const root = new THREE.Group();
  root.name = 'parasut';
  const prof = [[0.2, 1.3], [0.8, 1.22], [1.42, 1.01], [1.9, 0.68], [2.2, 0.3], [2.3, 0.0]].map(([r, y]) => new THREE.Vector2(r, y));
  const seg = 16;
  const lathe = new THREE.LatheGeometry(prof, seg).toNonIndexed();
  lathe.deleteAttribute('uv');
  const pos = lathe.getAttribute('position');
  const col = new Float32Array(pos.count * 3);
  const red = new THREE.Color(0xd8423e);
  const cream = new THREE.Color(0xf6eedf);
  for (let i = 0; i < pos.count; i += 3) {
    const x = (pos.getX(i) + pos.getX(i + 1) + pos.getX(i + 2)) / 3;
    const z = (pos.getZ(i) + pos.getZ(i + 1) + pos.getZ(i + 2)) / 3;
    const a = Math.atan2(z, x) + Math.PI;
    const c = Math.floor((a / (Math.PI * 2)) * seg) % 2 ? red : cream;
    for (let k = 0; k < 3; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
  }
  lathe.setAttribute('color', new THREE.BufferAttribute(col, 3));
  lathe.computeVertexNormals();
  const canopy = new THREE.Mesh(lathe, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, transparent: true }));
  root.add(canopy);
  const lp: number[] = [];
  const conf = new THREE.Vector3(0, -2.55, 0);
  for (let k = 0; k < 8; k++) {
    const a = (k / 8) * Math.PI * 2;
    lp.push(Math.cos(a) * 2.3, 0, Math.sin(a) * 2.3, conf.x, conf.y, conf.z);
  }
  const { w, d } = CRATE;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) lp.push(conf.x, conf.y, conf.z, sx * w * 0.45, -3.1, sz * d * 0.45);
  const lg = new THREE.BufferGeometry();
  lg.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3));
  const lines = new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: 0xd8d2c4, transparent: true }));
  root.add(lines);
  return { root, canopy, lines };
}

/** İşaret fişeği: kırmızı gövde, sarı bant, ucunda parıltı (renk sandığın basamağı). */
export function buildFlare(glowTex: THREE.Texture): { root: THREE.Group; glow: THREE.Sprite } {
  const root = new THREE.Group();
  const body = mergeGeometries([
    paint(new THREE.CylinderGeometry(0.045, 0.05, 0.4, 8).translate(0, 0.2, 0), 0xb8261f),
    paint(new THREE.CylinderGeometry(0.052, 0.052, 0.06, 8).translate(0, 0.27, 0), 0xe8c64a),
    paint(new THREE.CylinderGeometry(0.03, 0.045, 0.05, 8).translate(0, 0.425, 0), 0x2a2a2a),
  ])!;
  root.add(new THREE.Mesh(body, WOOD));
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffffff, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
  glow.position.set(0, 0.47, 0);
  glow.scale.setScalar(0.55);
  root.add(glow);
  root.rotation.z = -0.18;
  return { root, glow };
}

/** Karlı ladin: gövde ve üç kat; her katın üst yarısı karlı (köşe rengi). Birim yükseklik ~4 m. */
export function pineGeo(): Geo {
  const parts: Geo[] = [paint(new THREE.CylinderGeometry(0.12, 0.16, 0.9, 6).translate(0, 0.45, 0), 0x5a3d26)];
  const tiers = [[1.5, 1.6, 0.6], [1.15, 1.35, 1.55], [0.75, 1.15, 2.45]];
  for (const [r, hh, y] of tiers) {
    const c = new THREE.ConeGeometry(r, hh, 7, 2).translate(0, y + hh / 2, 0).toNonIndexed();
    c.deleteAttribute('uv');
    const p = c.getAttribute('position');
    const col = new Float32Array(p.count * 3);
    const snow = new THREE.Color(0xeef4fb);
    const green = new THREE.Color(0x2f5a46);
    for (let i = 0; i < p.count; i += 3) {
      const yc = (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3 - y;
      const k = yc > hh * 0.42 ? snow : green;
      for (let j = 0; j < 3; j++) col.set([k.r, k.g, k.b], (i + j) * 3);
    }
    c.setAttribute('color', new THREE.BufferAttribute(col, 3));
    c.computeVertexNormals();
    parts.push(c);
  }
  return mergeGeometries(parts)!;
}

export const PINE_MAT = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });

/** Yumuşak yuvarlak leke (kıvılcım, parıltı, duman). */
export function softTexture(hard = 0.35): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(hard, 'rgba(255,255,255,0.75)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g;
  x.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Toplamalı kıvılcımlar (sabit havuz): renk ömür boyunca söner, yerçekimi ve sürtünme. */
export class Sparks {
  readonly points: THREE.Points;
  private readonly pos: Float32Array;
  private readonly col: Float32Array;
  private readonly vel: Float32Array;
  private readonly base: Float32Array;
  private readonly age: Float32Array;
  private readonly life: Float32Array;
  private readonly grav: Float32Array;
  private next = 0;

  constructor(readonly cap: number, tex: THREE.Texture, size: number) {
    this.pos = new Float32Array(cap * 3).fill(-999);
    this.col = new Float32Array(cap * 3);
    this.vel = new Float32Array(cap * 3);
    this.base = new Float32Array(cap * 3);
    this.age = new Float32Array(cap).fill(1);
    this.life = new Float32Array(cap).fill(1);
    this.grav = new Float32Array(cap);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('color', new THREE.BufferAttribute(this.col, 3).setUsage(THREE.DynamicDrawUsage));
    this.points = new THREE.Points(g, new THREE.PointsMaterial({
      size, map: tex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true,
    }));
    this.points.frustumCulled = false;
  }

  /** n kıvılcım: başlangıç noktası, hız (rastgele küre × speed + up), renk, ömür, yerçekimi payı. */
  burst(n: number, o: THREE.Vector3, speed: number, color: THREE.Color, life: number, grav = 1, up = 0): void {
    for (let k = 0; k < n; k++) {
      const i = this.next;
      this.next = (this.next + 1) % this.cap;
      const u = Math.random() * 2 - 1;
      const a = Math.random() * Math.PI * 2;
      const r = Math.sqrt(1 - u * u);
      const s = speed * (0.45 + Math.random() * 0.55);
      this.pos.set([o.x, o.y, o.z], i * 3);
      this.vel.set([Math.cos(a) * r * s, u * s + up, Math.sin(a) * r * s], i * 3);
      const tint = 0.8 + Math.random() * 0.4;
      this.base.set([color.r * tint, color.g * tint, color.b * tint], i * 3);
      this.age[i] = 0;
      this.life[i] = life * (0.6 + Math.random() * 0.4);
      this.grav[i] = grav;
    }
  }

  update(dt: number): void {
    const drag = Math.exp(-1.6 * dt);
    for (let i = 0; i < this.cap; i++) {
      if (this.age[i] >= this.life[i]) {
        this.col[i * 3] = this.col[i * 3 + 1] = this.col[i * 3 + 2] = 0;
        continue;
      }
      this.age[i] += dt;
      const k = i * 3;
      this.vel[k] *= drag;
      this.vel[k + 2] *= drag;
      this.vel[k + 1] = this.vel[k + 1] * drag - 9.8 * this.grav[i] * dt;
      this.pos[k] += this.vel[k] * dt;
      this.pos[k + 1] = Math.max(0.02, this.pos[k + 1] + this.vel[k + 1] * dt);
      this.pos[k + 2] += this.vel[k + 2] * dt;
      const f = Math.max(0, 1 - this.age[i] / this.life[i]) ** 1.4;
      this.col[k] = this.base[k] * f;
      this.col[k + 1] = this.base[k + 1] * f;
      this.col[k + 2] = this.base[k + 2] * f;
    }
    this.points.geometry.getAttribute('position').needsUpdate = true;
    this.points.geometry.getAttribute('color').needsUpdate = true;
  }

  clear(): void {
    this.age.fill(1);
    this.life.fill(1);
  }
}

/** Duman ve kar bulutu: yumuşak kartlar (sabit havuz), büyür ve söner. */
export class Puffs {
  readonly group = new THREE.Group();
  private readonly items: { s: THREE.Sprite; v: THREE.Vector3; age: number; life: number; s0: number; s1: number; a: number }[] = [];
  private next = 0;

  constructor(cap: number, tex: THREE.Texture) {
    for (let i = 0; i < cap; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0 }));
      s.visible = false;
      this.group.add(s);
      this.items.push({ s, v: new THREE.Vector3(), age: 1, life: 1, s0: 1, s1: 1, a: 1 });
    }
  }

  spawn(p: THREE.Vector3, v: THREE.Vector3, color: THREE.Color, s0: number, s1: number, life: number, alpha: number): void {
    const it = this.items[this.next];
    this.next = (this.next + 1) % this.items.length;
    it.s.position.copy(p);
    it.v.copy(v);
    it.age = 0;
    it.life = life;
    it.s0 = s0;
    it.s1 = s1;
    it.a = alpha;
    (it.s.material as THREE.SpriteMaterial).color.copy(color);
    (it.s.material as THREE.SpriteMaterial).rotation = Math.random() * Math.PI * 2;
    it.s.visible = true;
  }

  update(dt: number, wind = 0.25): void {
    for (const it of this.items) {
      if (!it.s.visible) continue;
      it.age += dt;
      if (it.age >= it.life) {
        it.s.visible = false;
        continue;
      }
      const t = it.age / it.life;
      it.v.multiplyScalar(Math.exp(-1.2 * dt));
      it.s.position.addScaledVector(it.v, dt);
      it.s.position.x += wind * dt;
      it.s.scale.setScalar(it.s0 + (it.s1 - it.s0) * Math.sqrt(t));
      (it.s.material as THREE.SpriteMaterial).opacity = it.a * Math.min(1, t * 6) * (1 - t);
    }
  }

  clear(): void {
    for (const it of this.items) it.s.visible = false;
  }
}

/** Konfeti: örnekli küçük kâğıtlar; döne döne süzülür, yere düşünce yatar. */
export class Confetti {
  readonly mesh: THREE.InstancedMesh;
  private readonly p: Float32Array;
  private readonly v: Float32Array;
  private readonly rot: THREE.Euler[];
  private readonly spin: Float32Array;
  private readonly live: Uint8Array;
  private readonly m = new THREE.Matrix4();
  private readonly q = new THREE.Quaternion();
  private readonly one = new THREE.Vector3(1, 1, 1);
  private readonly at = new THREE.Vector3();
  private next = 0;

  constructor(readonly cap: number) {
    this.mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.07, 0.11), new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), cap);
    this.mesh.frustumCulled = false;
    this.p = new Float32Array(cap * 3);
    this.v = new Float32Array(cap * 3);
    this.spin = new Float32Array(cap);
    this.live = new Uint8Array(cap);
    this.rot = Array.from({ length: cap }, () => new THREE.Euler());
    const hide = new THREE.Matrix4().makeScale(0, 0, 0);
    for (let i = 0; i < cap; i++) {
      this.mesh.setMatrixAt(i, hide);
      this.mesh.setColorAt(i, new THREE.Color(0xffffff));
    }
  }

  burst(n: number, o: THREE.Vector3, colors: number[], speed: number): void {
    const c = new THREE.Color();
    for (let k = 0; k < n; k++) {
      const i = this.next;
      this.next = (this.next + 1) % this.cap;
      const a = Math.random() * Math.PI * 2;
      const r = speed * (0.25 + Math.random() * 0.75);
      this.p.set([o.x + (Math.random() - 0.5) * 0.8, o.y, o.z + (Math.random() - 0.5) * 0.5], i * 3);
      this.v.set([Math.cos(a) * r * 0.55, speed * (0.7 + Math.random() * 0.8), Math.sin(a) * r * 0.55], i * 3);
      this.rot[i].set(Math.random() * 6, Math.random() * 6, Math.random() * 6);
      this.spin[i] = 4 + Math.random() * 9;
      this.live[i] = 1;
      this.mesh.setColorAt(i, c.setHex(colors[(Math.random() * colors.length) | 0]));
    }
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }

  update(dt: number): void {
    const drag = Math.exp(-2.4 * dt);
    let any = false;
    for (let i = 0; i < this.cap; i++) {
      if (!this.live[i]) continue;
      any = true;
      const k = i * 3;
      this.v[k] *= drag;
      this.v[k + 2] *= drag;
      // Kâğıt hızla son hızına (~0,9 m/s) iner, yana salınır
      this.v[k + 1] = Math.max(-0.9, this.v[k + 1] * Math.exp(-1.1 * dt) - 9.8 * dt * 0.45);
      this.p[k] += (this.v[k] + Math.sin(this.rot[i].x * 2) * 0.25) * dt;
      this.p[k + 1] += this.v[k + 1] * dt;
      this.p[k + 2] += this.v[k + 2] * dt;
      if (this.p[k + 1] <= 0.012) {
        // Yerde yatar (yüzü yukarı, kendi yönünde)
        this.p[k + 1] = 0.012;
        this.live[i] = 2;
        this.rot[i].set(-Math.PI / 2, 0, this.rot[i].z);
      } else {
        this.rot[i].x += this.spin[i] * dt;
        this.rot[i].y += this.spin[i] * 0.6 * dt;
      }
      this.at.set(this.p[k], this.p[k + 1], this.p[k + 2]);
      this.m.compose(this.at, this.q.setFromEuler(this.rot[i]), this.one);
      this.mesh.setMatrixAt(i, this.m);
      if (this.live[i] === 2) this.live[i] = 0;
    }
    if (any) this.mesh.instanceMatrix.needsUpdate = true;
  }

  clear(): void {
    const hide = new THREE.Matrix4().makeScale(0, 0, 0);
    for (let i = 0; i < this.cap; i++) {
      this.live[i] = 0;
      this.mesh.setMatrixAt(i, hide);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** Işık sütunu: yukarı doğru sönen, kameraya bakan yüzü parlak iki iç içe huni (toplamalı). */
export function buildBeam(): { root: THREE.Group; mats: THREE.ShaderMaterial[] } {
  const root = new THREE.Group();
  const mats: THREE.ShaderMaterial[] = [];
  for (const [r0, r1, hh, k] of [[0.75, 1.5, 16, 0.55], [0.32, 0.6, 14, 1.0]] as const) {
    const g = new THREE.CylinderGeometry(r1, r0, hh, 24, 1, true).translate(0, hh / 2, 0);
    const mat = new THREE.ShaderMaterial({
      uniforms: { color: { value: new THREE.Color(0xffffff) }, opacity: { value: 0 }, height: { value: hh }, gain: { value: k } },
      vertexShader: /* glsl */ `
        varying float vH; varying float vF;
        uniform float height;
        void main() {
          vH = position.y / height;
          vec4 mv = modelViewMatrix * vec4( position, 1.0 );
          vec3 n = normalize( normalMatrix * normal );
          vF = abs( dot( n, normalize( -mv.xyz ) ) );
          gl_Position = projectionMatrix * mv;
        }`,
      fragmentShader: /* glsl */ `
        varying float vH; varying float vF;
        uniform vec3 color; uniform float opacity; uniform float gain;
        void main() {
          float a = pow( 1.0 - vH, 1.7 ) * pow( vF, 1.4 ) * opacity * gain;
          gl_FragColor = vec4( color * a, a );
        }`,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    });
    mats.push(mat);
    root.add(new THREE.Mesh(g, mat));
  }
  return { root, mats };
}

/** Yerde yumuşak parıltı (toplamalı). */
export function buildGroundGlow(tex: THREE.Texture): THREE.Mesh {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    map: tex, color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  m.position.y = 0.02;
  return m;
}

/** İniş yeri: karda kırmızı-beyaz kesik çember ve çarpı (sandık yokken ve teslimatta görünür). */
export function buildDropZone(): THREE.Mesh {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const x = c.getContext('2d')!;
  x.translate(128, 128);
  x.lineCap = 'butt';
  const n = 24;
  for (let i = 0; i < n; i++) {
    x.strokeStyle = i % 2 ? 'rgba(244, 241, 234, 0.85)' : 'rgba(200, 36, 44, 0.9)';
    x.lineWidth = 9;
    x.beginPath();
    x.arc(0, 0, 110, (i / n) * Math.PI * 2, ((i + 0.82) / n) * Math.PI * 2);
    x.stroke();
  }
  x.strokeStyle = 'rgba(200, 36, 44, 0.75)';
  x.lineWidth = 10;
  for (const a of [Math.PI / 4, -Math.PI / 4]) {
    x.beginPath();
    x.moveTo(Math.cos(a) * 42, Math.sin(a) * 42);
    x.lineTo(-Math.cos(a) * 42, -Math.sin(a) * 42);
    x.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 3.6).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.position.y = 0.02;
  m.renderOrder = -1;
  return m;
}
