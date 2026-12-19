// Günlük mağazanın hangar bölmesi (ui/shop.ts): gece bir hangar gözü; uçak tekerlekleri üstünde, ikaz şeritli döner tablada durur.
// Aynı sahne iki yerde: mağazanın dört bölmesindeki hazır resimler (tools/uretim/magaza.ts → public/magaza) ve bir bölmeye girince
// açılan canlı 3B vitrin. Nadirlik, arka duvarın dibindeki gizli ışık oluğunun rengidir: oluklu sacı alttan yıkar, uçağın arkasına düşer.
//
// Bölme uçağın ekranda kapladığı ene göre kurulur (R: tablanın yarıçapı), duvar ve zemin çizgisi bu yüzden her resimde aynı yerdedir:
// yan yana duran dört bölme tek hangar gibi görünür. Varil, merdiven, sandık gibi eşya gerçek boydadır (bombardıman uçağının yanında küçük kalır).
// Kamera sabit, uçak tablayla döner. Süslerin ampulleri yapı ışıklarıyla aynı anahtara bağlı: çizerken archNight 1.

import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { buildAircraftModel, groundLift, type AircraftModel } from './models';
import { applyFestive, festiveTick } from './festive';
import { archU } from './arch';
import { updateLamps } from './lamps';
import { gearHeight, groundAngle } from '../sim/aircraft/flightModel';
import type { AircraftSpec } from '../sim/aircraft/specs';
import type { Rarity, SkinDef } from '../skins';
import { mulberry32 } from '../core/math';

/** Bölmenin ölçüleri (R katı). */
const WALL_Z = -1.62;
const WALL_H = 1.9;
const WALL_W = 10;
const FLOOR_D = 7;
const TABLE_R = 1;
const TABLE_H = 0.028;

/** Uçağın tabladaki ilk duruşu: burun öne ve sağa. */
export const BAY_YAW = 0.74;

/** Nadirliğin duvar ışığı: kartlardaki renklerden (skins.ts RARITY) biraz daha doygun, gri saca vurunca kirlenmesin. */
export const BAY_TINT: Record<Rarity, number> = { yaygin: 0xb9d4ee, siradisi: 0x3fd07a, nadir: 0x3a78ff, destansi: 0x9d4dff, efsanevi: 0xffa31f };

/** Kameranın yüksekliği (radyan): hangarın asma katından bakış. */
const ELEVATION = 0.46;
/** Kameranın uzaklığı (R katı): hazır resimde ve canlı vitrinde aynı bakış; kadrajı mercek (fov) kurar, resim canlı kareyle çakışır. */
const DIST = 5.6;
/** Uçağın tablanın enine oranı. */
const FILL = 0.9;

/** Hazır resim (640×800): tabla enini doldurur, baktığı nokta resmin ortasından eninin bu kadarı aşağıda. */
export const BAY_SHOT = { aspect: 1.25, down: 0.165 };

const STEEL = 0x4a5552;
const STEEL_DARK = 0x2f3735;
const YELLOW = 0xc9932a;
const BLACK = 0x1b1d1c;

/** Kutu ve silindirleri köşe rengiyle tek ağda toplar. */
class Parts {
  private readonly list: THREE.BufferGeometry[] = [];

  add(g: THREE.BufferGeometry, color: number, x: number, y: number, z: number, ry = 0, rz = 0): this {
    const n = g.index ? g.toNonIndexed() : g;
    n.deleteAttribute('uv');
    if (rz) n.rotateZ(rz);
    if (ry) n.rotateY(ry);
    n.translate(x, y, z);
    const c = new THREE.Color(color);
    const count = n.getAttribute('position').count;
    const col = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) col.set([c.r, c.g, c.b], i * 3);
    n.setAttribute('color', new THREE.BufferAttribute(col, 3));
    this.list.push(n);
    return this;
  }

  /** y: kutunun altı. */
  box(w: number, h: number, l: number, x: number, y: number, z: number, color: number, ry = 0, rz = 0): this {
    return this.add(new THREE.BoxGeometry(w, h, l), color, x, y + h / 2, z, ry, rz);
  }

  build(mat: THREE.Material): THREE.Mesh {
    const g = mergeGeometries(this.list, false)!;
    for (const x of this.list) x.dispose();
    const m = new THREE.Mesh(g, mat);
    m.castShadow = true;
    m.receiveShadow = true;
    return m;
  }
}

/** Oluklu sac: dalga gerçek geometri (alttan vuran ışık her oluğu ayrı yakalar); levha tonu ve dipteki kir köşe renginde. */
function corrugated(w: number, h: number, pitch: number, color: number): THREE.BufferGeometry {
  const per = 6;
  const cols = Math.round(w / pitch) * per;
  const rows = [0, 0.05, 0.16, 0.45, 0.452, 0.8, 1];
  const pos: number[] = [];
  const nrm: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  const rnd = mulberry32(41);
  const tone = Array.from({ length: Math.ceil(cols / (per * 9)) * 2 + 2 }, () => 0.94 + rnd() * 0.12);
  const depth = pitch * 0.2;
  const base = new THREE.Color(color);
  rows.forEach((v, j) => {
    for (let i = 0; i <= cols; i++) {
      const a = (i / per) * Math.PI * 2;
      pos.push(-w / 2 + (w * i) / cols, h * v, depth * Math.cos(a));
      const n = new THREE.Vector3(((depth * Math.PI * 2) / pitch) * Math.sin(a), 0, 1).normalize();
      nrm.push(n.x, n.y, n.z);
      const sheet = Math.floor(i / (per * 9)) * 2 + (j > 3 ? 1 : 0);
      const dirt = v < 0.02 ? 0.55 : v < 0.1 ? 0.8 : 1;
      // Üst levhanın altı (bindirme) koyu bir çizgi bırakır
      const lap = j === 3 ? 0.62 : 1;
      const k = tone[sheet % tone.length] * dirt * lap * (0.94 + 0.06 * Math.cos(a));
      col.push(base.r * k, base.g * k, base.b * k);
    }
  });
  const row = cols + 1;
  for (let j = 0; j + 1 < rows.length; j++) {
    for (let i = 0; i < cols; i++) {
      const a = j * row + i;
      idx.push(a, a + 1, a + row, a + 1, a + row + 1, a + row);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  return g;
}

/** Eğik ikaz çizgili halka (yere yatık). */
function hazardRing(r0: number, r1: number, n: number): THREE.BufferGeometry {
  const pos: number[] = [];
  const col: number[] = [];
  const skew = ((r1 - r0) / r1) * 1.1;
  const y = new THREE.Color(YELLOW);
  const k = new THREE.Color(BLACK);
  const at = (r: number, a: number) => [Math.sin(a) * r, 0, Math.cos(a) * r];
  for (let i = 0; i < n; i++) {
    const c = i % 2 ? y : k;
    const sub = 2;
    for (let q = 0; q < sub; q++) {
      const a0 = ((i + q / sub) / n) * Math.PI * 2;
      const a1 = ((i + (q + 1) / sub) / n) * Math.PI * 2;
      const [A, B, C, D] = [at(r0, a0), at(r1, a0 + skew), at(r1, a1 + skew), at(r0, a1)];
      pos.push(...A, ...B, ...C, ...A, ...C, ...D);
      for (let v = 0; v < 6; v++) col.push(c.r, c.g, c.b);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  return g;
}

function canvasTexture(w: number, h: number, draw: (x: CanvasRenderingContext2D) => void): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

/** Beton zemin: plakalar, derzler, yağ lekeleri, lastik izleri ve bölmenin sarı kenar çizgileri (WALL_W × FLOOR_D, R katı). */
function floorTexture(): THREE.CanvasTexture {
  const S = 168; // R başına piksel
  const W = Math.round(WALL_W * S);
  const H = Math.round(FLOOR_D * S);
  return canvasTexture(W, H, (x) => {
    const rnd = mulberry32(9);
    x.fillStyle = '#5f5e59';
    x.fillRect(0, 0, W, H);
    // Plaka tonu
    const step = S * 0.94;
    const ox = (W / 2) % step;
    for (let i = -1; i * step < W + step; i++) {
      for (let j = 0; j * step < H; j++) {
        const t = rnd();
        x.fillStyle = t < 0.5 ? `rgba(40,42,42,${(0.5 - t) * 0.2})` : `rgba(214,206,190,${(t - 0.5) * 0.16})`;
        x.fillRect(i * step + ox, j * step, step, step);
      }
    }
    // Leke ve aşınma
    for (let i = 0; i < 150; i++) {
      const r = S * (0.1 + rnd() * 0.5);
      const px = rnd() * W;
      const py = rnd() * H;
      const g = x.createRadialGradient(px, py, 0, px, py, r);
      const dark = rnd() < 0.6;
      g.addColorStop(0, dark ? `rgba(32,32,30,${0.05 + rnd() * 0.09})` : `rgba(226,220,204,${0.04 + rnd() * 0.06})`);
      g.addColorStop(1, 'rgba(0,0,0,0)');
      x.fillStyle = g;
      x.fillRect(px - r, py - r, r * 2, r * 2);
    }
    for (let i = 0; i < 2600; i++) {
      x.fillStyle = rnd() < 0.5 ? 'rgba(30,30,28,0.1)' : 'rgba(235,230,218,0.09)';
      x.fillRect(rnd() * W, rnd() * H, 1 + rnd() * 2, 1 + rnd() * 2);
    }
    // Yağ damlaları
    for (let i = 0; i < 16; i++) {
      x.fillStyle = `rgba(22,20,18,${0.14 + rnd() * 0.2})`;
      x.beginPath();
      x.ellipse(W / 2 + (rnd() - 0.5) * S * 3.4, H * 0.5 + (rnd() - 0.5) * S * 2.6, 2 + rnd() * 9, 2 + rnd() * 6, rnd() * 3, 0, 7);
      x.fill();
    }
    // Derzler
    x.lineWidth = 2.2;
    x.strokeStyle = 'rgba(30,31,30,0.62)';
    x.beginPath();
    for (let i = -1; i * step < W + step; i++) {
      x.moveTo(i * step + ox, 0);
      x.lineTo(i * step + ox, H);
    }
    for (let j = 1; j * step < H; j++) {
      x.moveTo(0, j * step);
      x.lineTo(W, j * step);
    }
    x.stroke();
    // Bölmenin sarı kenar çizgileri, önden gelen kılavuz çizgisi (aşınmış boya)
    const paint = (px: number, py: number, w: number, h: number) => {
      x.fillStyle = 'rgba(206,158,52,0.72)';
      x.fillRect(px, py, w, h);
      for (let i = 0; i < (w * h) / 60; i++) {
        x.fillStyle = `rgba(112,110,102,${0.25 + rnd() * 0.6})`;
        x.fillRect(px + rnd() * w, py + rnd() * h, 1 + rnd() * 3, 1 + rnd() * 3);
      }
    };
    const z0 = H / 2 + WALL_Z * S * 0.82; // duvarın az önü
    for (const s of [-1, 1]) paint(W / 2 + s * S * 1.4 - 4, z0, 8, H - z0);
    for (let z = H / 2 + S * 1.14; z < H; z += S * 0.3) paint(W / 2 - 4, z, 8, S * 0.17);
  });
}

/** Baklavalı sac (döner tablanın üstü): yinelenen küçük karo. */
function treadTexture(): THREE.CanvasTexture {
  const t = canvasTexture(64, 64, (x) => {
    x.fillStyle = '#8b918e';
    x.fillRect(0, 0, 64, 64);
    x.lineCap = 'round';
    for (const [cx, cy, s] of [[16, 16, 1], [48, 48, 1], [48, 16, -1], [16, 48, -1]]) {
      x.strokeStyle = 'rgba(30,34,33,0.75)';
      x.lineWidth = 6.5;
      x.beginPath();
      x.moveTo(cx - 8 + 1, cy - 8 * s + 1.5);
      x.lineTo(cx + 8 + 1, cy + 8 * s + 1.5);
      x.stroke();
      x.strokeStyle = '#b9bfbb';
      x.lineWidth = 4.6;
      x.beginPath();
      x.moveTo(cx - 8, cy - 8 * s);
      x.lineTo(cx + 8, cy + 8 * s);
      x.stroke();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}

/** Üst pencerelerden görünen gece: koyu gök, yıldızlar, karlı ağaç silüeti. */
function nightTexture(): THREE.CanvasTexture {
  return canvasTexture(1024, 128, (x) => {
    const rnd = mulberry32(5);
    const g = x.createLinearGradient(0, 0, 0, 128);
    g.addColorStop(0, '#0c1626');
    g.addColorStop(1, '#30486a');
    x.fillStyle = g;
    x.fillRect(0, 0, 1024, 128);
    for (let i = 0; i < 130; i++) {
      x.fillStyle = `rgba(255,255,255,${0.25 + rnd() * 0.6})`;
      x.fillRect(rnd() * 1024, rnd() * 80, 1.4, 1.4);
    }
    for (const [tone, low, n] of [['#1c2c42', 30, 90], ['#101a28', 12, 70]] as const) {
      x.fillStyle = tone;
      for (let i = 0; i < n; i++) {
        const px = (i + rnd()) * (1024 / n);
        const h = low + rnd() * 34;
        const w = 9 + rnd() * 10;
        x.beginPath();
        x.moveTo(px - w, 128);
        x.lineTo(px, 128 - h);
        x.lineTo(px + w, 128);
        x.fill();
      }
    }
  });
}

/** Yumuşak yuvarlak leke (ışık havuzu, duvarın zemindeki yansıması). */
function softTexture(): THREE.CanvasTexture {
  return canvasTexture(128, 128, (x) => {
    const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.4, 'rgba(255,255,255,0.5)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g;
    x.fillRect(0, 0, 128, 128);
  });
}

export interface BayOptions {
  /** Gölge (Orta ve Yüksek kalite, hazır resimler). */
  shadows: boolean;
  shadowSize?: number;
}

/** Süs ışıkları (kırmızı burun, fenerler) ve duvar ışıkları: sayıları sabit, ışık sayısı değişse gölgelendiriciler yeniden derlenirdi. */
const GLOWS = 4;
const WASHES = 3;

export class HangarBay {
  readonly scene = new THREE.Scene();
  readonly camera = new THREE.PerspectiveCamera(25, 1, 0.3, 4000);
  /** Döner tabla: uçak bununla döner. */
  readonly table = new THREE.Group();
  private readonly shell = new THREE.Group();
  private readonly hemi = new THREE.HemisphereLight(0xc6d3dd, 0x4a4238, 1);
  private readonly key = new THREE.SpotLight(0xfff0da, 1, 0, 0.36, 0.85, 0);
  private readonly rim = new THREE.DirectionalLight(0xd5e4ff, 1);
  private readonly wash: THREE.PointLight[] = [];
  private readonly glow: THREE.PointLight[] = [];
  private readonly mats: Record<'wall' | 'steel' | 'floor' | 'tread' | 'pane' | 'strip' | 'spill' | 'prop', THREE.Material>;
  private model: AircraftModel | null = null;
  private R = 0;
  private on = 1;
  private tint = new THREE.Color(0xffffff);

  constructor(opts: BayOptions) {
    const std = (p: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(p);
    const tread = treadTexture();
    tread.repeat.set(26, 26);
    this.mats = {
      wall: std({ vertexColors: true, roughness: 0.55, metalness: 0.15 }),
      steel: std({ vertexColors: true, roughness: 0.6, metalness: 0.2 }),
      prop: std({ vertexColors: true, roughness: 0.62, metalness: 0.05 }),
      floor: std({ map: floorTexture(), roughness: 0.62 }),
      tread: std({ map: tread, color: 0x9aa19d, roughness: 0.5, metalness: 0.35 }),
      pane: new THREE.MeshBasicMaterial({ map: nightTexture() }),
      strip: new THREE.MeshBasicMaterial({ color: 0xffffff }),
      spill: new THREE.MeshBasicMaterial({ map: softTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
    };
    this.scene.background = new THREE.Color(0x0d1112);
    this.scene.add(this.shell, this.table, this.hemi, this.key, this.key.target, this.rim);
    if (opts.shadows) {
      this.key.castShadow = true;
      this.key.shadow.mapSize.setScalar(opts.shadowSize ?? 1024);
      this.key.shadow.bias = -0.0004;
      this.key.shadow.normalBias = 0.02;
      this.key.shadow.radius = 4;
    }
    for (let i = 0; i < WASHES; i++) {
      const l = new THREE.PointLight(0xffffff, 1, 0, 1.6);
      this.wash.push(l);
      this.scene.add(l);
    }
    for (let i = 0; i < GLOWS; i++) this.glow.push(new THREE.PointLight(0xffffff, 0, 3, 1.6));
  }

  /** Bölmeyi R boyunda kurar (uçak değişince yalnız boy değiştiyse). */
  private build(R: number): void {
    if (Math.abs(R - this.R) < 0.01) return;
    this.R = R;
    this.shell.traverse((o) => (o as THREE.Mesh).geometry?.dispose());
    this.shell.clear();
    const mesh = (g: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => {
      const o = new THREE.Mesh(g, m);
      o.position.set(x, y, z);
      o.receiveShadow = true;
      this.shell.add(o);
      return o;
    };
    const wz = WALL_Z * R;
    mesh(new THREE.PlaneGeometry(WALL_W * R, FLOOR_D * R).rotateX(-Math.PI / 2), this.mats.floor);
    mesh(corrugated(WALL_W * R, WALL_H * R, 0.062 * R, 0x8c9392), this.mats.wall, 0, 0, wz);

    // Taşıyıcı: I kesitli dikmeler, boydan boya kuşak, dış gözlerde çapraz gergi, dipte ışık oluğu
    const s = new Parts();
    const post = (x: number) => {
      const d = 0.1 * R;
      s.box(0.1 * R, WALL_H * R, 0.014 * R, x, 0, wz + 0.02 * R + d, STEEL);
      s.box(0.1 * R, WALL_H * R, 0.014 * R, x, 0, wz + 0.02 * R, STEEL);
      s.box(0.014 * R, WALL_H * R, d, x, 0, wz + 0.02 * R + d / 2, STEEL_DARK);
      s.box(0.17 * R, 0.03 * R, 0.19 * R, x, 0, wz + 0.02 * R + d / 2, STEEL_DARK);
    };
    for (const x of [-4.2, -2.9, -1.5, 1.5, 2.9, 4.2]) post(x * R);
    for (const y of [0.66, 1.3]) {
      s.box(WALL_W * R, 0.055 * R, 0.02 * R, 0, y * R, wz + 0.035 * R, STEEL_DARK);
      s.box(WALL_W * R, 0.012 * R, 0.05 * R, 0, (y + 0.055) * R, wz + 0.045 * R, STEEL);
    }
    for (const [a, b] of [[-2.9, -1.5], [1.5, 2.9], [-4.2, -2.9], [2.9, 4.2]]) {
      const w = (b - a) * R;
      const h = 0.66 * R;
      const len = Math.hypot(w, h);
      for (const k of [1, -1]) s.box(len, 0.022 * R, 0.012 * R, ((a + b) / 2) * R, h / 2, wz + 0.05 * R, STEEL_DARK, 0, k * Math.atan2(h, w));
    }
    s.box(2.5 * R, 0.05 * R, 0.02 * R, 0, 0, wz + 0.2 * R, STEEL_DARK);
    this.shell.add(s.build(this.mats.steel));
    mesh(new THREE.BoxGeometry(2.44 * R, 0.012 * R, 0.03 * R), this.mats.strip, 0, 0.028 * R, wz + 0.178 * R);

    // Üst pencere kuşağı: gece mavisi camlar, ince kayıtlar
    const frame = new Parts();
    const paneW = 0.24;
    for (const [a, b] of [[-1.5, 1.5], [1.5, 2.9], [-2.9, -1.5]]) {
      const from = a + 0.12;
      const n = Math.floor((b - a - 0.24) / paneW);
      const w = (b - a - 0.24) / n;
      mesh(new THREE.PlaneGeometry((b - a - 0.24) * R, 0.36 * R), this.mats.pane, ((a + b) / 2) * R, 0.98 * R, wz + 0.03 * R);
      for (let i = 0; i <= n; i++) frame.box(0.012 * R, 0.36 * R, 0.014 * R, (from + i * w) * R, 0.8 * R, wz + 0.035 * R, STEEL_DARK);
      for (const y of [0.8, 0.98, 1.16]) frame.box((b - a - 0.24) * R, 0.012 * R, 0.014 * R, ((a + b) / 2) * R, y * R, wz + 0.035 * R, STEEL_DARK);
    }
    this.shell.add(frame.build(this.mats.steel));
    this.shell.add(this.props(R));

    // Duvar ışığının cilalı betondaki yansıması
    const spill = mesh(new THREE.PlaneGeometry(3.6 * R, 1.5 * R).rotateX(-Math.PI / 2), this.mats.spill, 0, 0.004 * R, wz + 0.3 * R);
    spill.receiveShadow = false;
    spill.renderOrder = 1;

    // Döner tabla (uçakla döner): baklavalı sac, ikaz şeritli kenar, çevresinde koyu aralık
    for (const o of [...this.table.children]) if (o.userData.bay) this.table.remove(o);
    const own = (o: THREE.Object3D) => {
      o.userData.bay = true;
      this.table.add(o);
      return o;
    };
    const gap = mesh(new THREE.RingGeometry(TABLE_R * R, (TABLE_R + 0.022) * R, 72).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x101312 }), 0, 0.003 * R);
    gap.receiveShadow = false;
    const top = new THREE.Mesh(new THREE.CircleGeometry(0.945 * R, 72).rotateX(-Math.PI / 2), this.mats.tread);
    top.position.y = TABLE_H * R;
    const side = new THREE.Mesh(new THREE.CylinderGeometry(TABLE_R * R, TABLE_R * R, TABLE_H * R, 72, 1, true), new THREE.MeshStandardMaterial({ color: 0x3a4340, roughness: 0.6 }));
    side.position.y = (TABLE_H * R) / 2;
    const ring = new THREE.Mesh(hazardRing(0.945 * R, TABLE_R * R, 92), this.mats.steel);
    ring.position.y = TABLE_H * R;
    for (const m of [top, side, ring]) m.receiveShadow = true;
    own(top);
    own(side);
    own(ring);
  }

  /** Duvar dibindeki eşya (gerçek boy): variller, sandıklar, takım dolabı, merdiven, sehpa. */
  private props(R: number): THREE.Mesh {
    const p = new Parts();
    const wz = WALL_Z * R;
    const drum = (x: number, z: number, color: number) => {
      p.add(new THREE.CylinderGeometry(0.29, 0.29, 0.88, 16), color, x, 0.44, z);
      for (const y of [0.3, 0.59]) p.add(new THREE.CylinderGeometry(0.302, 0.302, 0.03, 16), color, x, y, z);
      p.add(new THREE.CylinderGeometry(0.27, 0.27, 0.01, 16), 0x2a2f2d, x, 0.882, z);
    };
    const crate = (w: number, h: number, l: number, x: number, y: number, z: number, ry: number) => {
      const c = 0x9a7b4f;
      p.box(w, h, l, x, y, z, c, ry);
      for (const k of [0.06, 0.94]) p.box(w + 0.05, 0.09, l + 0.05, x, y + h * k - 0.045, z, 0x7c6039, ry);
    };
    // Sol: sandıklar ve variller
    const lx = -1.22 * R;
    crate(1.3, 0.9, 0.9, lx - 0.4, 0, wz + 0.9, 0.06);
    crate(0.9, 0.7, 0.7, lx - 0.5, 0.9, wz + 0.88, -0.14);
    drum(lx + 0.85, wz + 0.8, 0x3f6f86);
    drum(lx + 1.5, wz + 0.72, 0x5b6a3c);
    // Sağ: takım dolabı, merdiven, varil
    const rx = 1.2 * R;
    p.box(1.15, 0.95, 0.5, rx, 0.12, wz + 0.75, 0x9c3a30);
    for (const y of [0.3, 0.5, 0.7, 0.9]) p.box(1.06, 0.012, 0.02, rx, y, wz + 1.005, 0x5c201b);
    p.box(1.15, 0.03, 0.52, rx, 1.07, wz + 0.75, 0x2f3331);
    for (const s of [-0.42, 0.42]) p.add(new THREE.CylinderGeometry(0.06, 0.06, 0.1, 10).rotateZ(Math.PI / 2), 0x222625, rx + s, 0.06, wz + 0.85);
    drum(rx - 1.15, wz + 0.8, 0xb08a2e);
    // A merdiven
    const ax = rx + 1.45;
    for (const s of [-1, 1]) {
      const tilt = new THREE.BoxGeometry(0.06, 2.5, 0.06).rotateX(s * 0.2);
      for (const q of [-0.26, 0.26]) p.add(tilt.clone(), 0xb7a06c, ax + q, 1.22, wz + 1 + s * 0.25);
    }
    for (let i = 0; i < 7; i++) p.box(0.5, 0.03, 0.09, ax, 0.3 + i * 0.32, wz + 1.44 - i * 0.065, 0xb7a06c);
    return p.build(this.mats.prop);
  }

  /** Uçağı görünümüyle tablaya koy; ışıklar ve kadraj ona göre. tint: nadirlik rengi. */
  show(spec: AircraftSpec, skin: SkinDef | null, tint: number): void {
    if (this.model) this.table.remove(this.model.root);
    const model = buildAircraftModel(spec.model, { gear: true });
    const view = skin ? applyFestive(model, spec.model, skin, true, 1) : null;
    model.root.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh || Array.isArray(m.material) || m.material.transparent) return;
      m.castShadow = true;
      m.receiveShadow = true;
    });
    for (const p of model.props) p.rotation.z = 0.5;
    this.model = model;
    const root = model.root;
    root.rotation.order = 'YXZ';
    root.rotation.set(spec.tailDragger ? -(groundAngle(spec) * Math.PI) / 180 : 0, 0, 0);
    // Modelin merkezi burun ile kuyruğun ortasında değil: uçak tablada ortalanır
    const ends = new THREE.Box3();
    for (const m of model.base) {
      m.geometry.computeBoundingBox();
      ends.union(m.geometry.boundingBox!);
    }
    // Tekerlekler tablada: yükseklik modelin tekerleklerinden (gearHeight sim'in iki duruşunun ortası)
    root.position.set(0, groundLift(spec.model, -root.rotation.x, 1) ?? gearHeight(spec), -((ends.min.z + ends.max.z) / 2) * Math.cos(root.rotation.x));
    const R = this.reach();
    this.build(R);
    root.position.y += TABLE_H * R;
    this.table.add(root);

    // Süs ışıkları modelle döner; fazlası söner
    const spots = view?.glow ?? [];
    this.glow.forEach((l, i) => {
      const g = spots[i];
      l.userData.k = g ? g.k : 0;
      if (g) {
        l.color.setHex(g.color);
        l.position.copy(g.p);
      }
      l.distance = Math.max(2.5, R * 0.45);
      root.add(l);
    });

    this.tint.set(tint);
    this.place();
    this.light();
  }

  /** Işıkların yeri (R boyunda). */
  private place(): void {
    const R = this.R;
    this.key.position.set(-1.1 * R, 3.1 * R, 2.2 * R);
    this.key.target.position.set(0, 0.1 * R, -0.05 * R);
    const c = this.key.shadow.camera;
    c.near = 0.8 * R;
    c.far = 6 * R;
    c.updateProjectionMatrix();
    this.rim.position.set(0.9 * R, 1.7 * R, -1.5 * R);
    this.wash.forEach((l, i) => l.position.set((i - 1) * 0.92 * R, 0.07 * R, (WALL_Z + 0.2) * R));
  }

  /** Tablanın yarıçapı: uçak ilk duruşunda tablanın ekrandaki eninin FILL payını kaplar (köşelerden seyrek ölçülür). */
  private reach(): number {
    const el = ELEVATION;
    const up = new THREE.Vector3(0, Math.cos(el), -Math.sin(el));
    const to = new THREE.Vector3(0, Math.sin(el), Math.cos(el));
    const yaw = new THREE.Matrix4().makeRotationY(BAY_YAW);
    const v = new THREE.Vector3();
    const pts: [number, number, number][] = [];
    const root = this.model!.root;
    const M = new THREE.Matrix4().makeRotationFromEuler(root.rotation).setPosition(root.position).premultiply(yaw);
    for (const m of this.model!.base) {
      const p = m.geometry.getAttribute('position');
      const step = Math.max(1, Math.floor(p.count / 4000));
      for (let i = 0; i < p.count; i += step) {
        v.fromBufferAttribute(p as THREE.BufferAttribute, i).applyMatrix4(M);
        pts.push([Math.abs(v.x), v.dot(up), v.dot(to)]);
      }
    }
    // Kameraya yakın kanat ucu perspektifle büyür; kamera uzaklığı R ile orantılı olduğu için iki turda oturur
    let R = 0;
    for (let k = 0; k < 3; k++) {
      const d = R * DIST;
      let [w, y0, y1] = [0, Infinity, -Infinity];
      for (const [x, y, z] of pts) {
        const s = R ? d / Math.max(d - z, d * 0.4) : 1;
        w = Math.max(w, x * s);
        y0 = Math.min(y0, y * s);
        y1 = Math.max(y1, y * s);
      }
      R = Math.max(w, (y1 - y0) * 0.72) / FILL;
    }
    return R;
  }

  /**
   * Kadraj: tablanın çapı w × h boyundaki görüntüde fitW piksel kaplar; dx, dy tablanın görüntü ortasından kayması (sağa ve aşağı artı).
   * zoom 1'den büyükse yakın, tilt kameranın ek yüksekliği (radyan).
   */
  frame(w: number, h: number, fitW: number, dx = 0, dy = 0, zoom = 1, tilt = 0): void {
    const cam = this.camera;
    const R = this.R;
    cam.aspect = w / h;
    // Yakınlaşırken kamera da biraz yaklaşır (yarısı mercek, yarısı yol)
    const d = (DIST * R) / Math.sqrt(zoom);
    cam.fov = (Math.atan((R * h) / (fitW * zoom * d)) * 360) / Math.PI;
    const el = ELEVATION + tilt;
    const aim = new THREE.Vector3(0, 0.17 * R, 0);
    cam.position.set(0, aim.y + Math.sin(el) * d, Math.cos(el) * d);
    // Yakınlaşınca ve eğilince kamera betona girmesin
    cam.position.y = Math.max(cam.position.y, 0.12 * R);
    cam.lookAt(aim);
    cam.near = Math.max(0.1, d * 0.05);
    cam.far = d + 12 * R;
    if (dx || dy) cam.setViewOffset(w, h, -dx, -dy, w, h);
    else cam.clearViewOffset();
    cam.updateProjectionMatrix();
  }

  /** Hangar ışığı (1 açık, 0 kapalı: ampuller ve duvar ışığı kalır). */
  setLight(on: number): void {
    this.on = on;
    this.light();
  }

  private light(): void {
    const k = this.on;
    const R = this.R;
    this.hemi.intensity = 0.16 + 0.6 * k;
    this.key.intensity = 5 * k;
    this.rim.intensity = 0.16 + 0.9 * k;
    // Beyaz yayılım rengi yutmasın: renk doygun, parlaklığı basamağa göre değil göze göre eşit
    const c = this.tint.clone();
    const lum = c.r * 0.3 + c.g * 0.59 + c.b * 0.11;
    const e = (R ** 1.6) * (0.62 / Math.max(0.28, lum)) * (0.55 + 0.45 * k);
    for (const l of this.wash) {
      l.color.copy(c);
      l.intensity = e * 1.15;
    }
    (this.mats.strip as THREE.MeshBasicMaterial).color.copy(c).lerp(new THREE.Color(0xffffff), 0.35);
    (this.mats.spill as THREE.MeshBasicMaterial).color.copy(c).multiplyScalar(0.24 * (0.6 + 0.4 * k));
    (this.mats.pane as THREE.MeshBasicMaterial).color.setScalar(0.8 + 0.2 * k);
    for (const l of this.glow) l.intensity = (l.userData.k as number ?? 0) * (2.8 - 1.8 * k);
  }

  /** Gölgelendiricileri ilk kareden önce, arka planda derler. */
  async compile(r: THREE.WebGLRenderer): Promise<void> {
    await r.compileAsync(this.scene, this.camera).catch(() => undefined);
  }

  /** Tek kare: yaw uçağın dönüşü, t saniye (ampuller). viewH: çizim alanının CSS yüksekliği. */
  render(r: THREE.WebGLRenderer, yaw: number, t: number, viewH: number): void {
    this.table.rotation.y = yaw;
    festiveTick(t);
    const was = archU.archNight.value;
    archU.archNight.value = 1;
    updateLamps(this.camera, viewH, t);
    r.render(this.scene, this.camera);
    archU.archNight.value = was;
  }
}
