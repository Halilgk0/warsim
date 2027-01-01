// İnşa menüsünün maketleri ve teknik çizimleri: yapıların oyundaki modelleri, saydam zeminde 3/4 üstten. yapilar.mjs bu modülü
// oyunun sayfasına yükler. Şehir ve ekonomi yapıları kendi arsasıyla çizilir. Üs, batarya, radar ve fabrika büyüktür: kurulu
// oyundaki yapının bir parçası kesilip küçük bir tabana oturtulur (üs: hangar, apron ve pist parçası). Yol elle kurulur.

import * as THREE from 'three';
import type { Game } from '../../src/game';
import { buildCityModel } from '../../src/render/cityModels';
import { ArchBatch, archMaterial } from '../../src/render/arch';
import { buildAAGun } from '../../src/render/structures';
import { buildAircraftModel } from '../../src/render/models';
import { SPECS } from '../../src/sim/aircraft/specs';
import { AASite } from '../../src/sim/structures/airDefense';
import type { Structure, StructureKind } from '../../src/sim/structures/structure';
import { mulberry32 } from '../../src/core/math';

const W = 560;
const H = 420;
const GRASS = 0x557a2c;

/** Renkli maket ve aynı kadrajda çizgi çizim (PNG). */
interface Shot { color: string; line: string }
type Rect = [x0: number, z0: number, x1: number, z1: number];

/** Modelin çeşidi (tohum): raftaki örnek. Kurulan yapının tasarımı bundan bağımsızdır. */
const SEEDS: Partial<Record<StructureKind, number>> = {
  townhall: 3, firestation: 2, smallhouse: 18, midhouse: 20, house: 10, apartment: 9, cornershop: 15, store: 1, park: 9, mine: 977, deepmine: 4,
};
/** Tesislerden kesilen parça (yapının kendi ekseninde, m); üs ayrı kurulur. */
const CUTS: Partial<Record<StructureKind, Rect>> = { radar: [-25, -25, 25, 25], factory: [-170, -190, 170, 150] };
const SITES: StructureKind[] = ['airbase', 'aa', 'radar', 'factory'];

/** Çizilecek maketler; yol ve sökülen yol da. */
export const names = (): string[] => [...Object.keys(SEEDS), ...SITES, 'road', 'roaddel'];

let renderer: THREE.WebGLRenderer | null = null;
function canvas(): THREE.WebGLRenderer {
  if (!renderer) {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1);
    renderer.setSize(W, H, false);
    renderer.setClearColor(0x000000, 0);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  }
  return renderer;
}

/** Gün ışığı ve gölge; r: modelin yarıçapı, c: merkezi. */
function lit(r: number, c: THREE.Vector3): THREE.Scene {
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xffffff, 1e6, 2e6); // yapı malzemesi sis tanımı ister
  scene.add(new THREE.HemisphereLight(0xf4f8ff, 0xb9a98f, 1.55));
  const sun = new THREE.DirectionalLight(0xfff1d8, 2.3);
  sun.position.set(c.x - r * 1.3, c.y + r * 2.1, c.z + r * 1.5);
  sun.target.position.copy(c);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const q = sun.shadow.camera;
  q.left = q.bottom = -r * 1.15;
  q.right = q.top = r * 1.15;
  q.near = 0.1;
  q.far = r * 6;
  sun.shadow.bias = -0.0006;
  sun.shadow.normalBias = 0.08;
  scene.add(sun, sun.target);
  return scene;
}

/** Dolu piksellerin kutusu (üstten satır): x0, y0, x1, y1. */
function bounds(r: THREE.WebGLRenderer): [number, number, number, number] {
  const gl = r.getContext();
  const px = new Uint8Array(W * H * 4);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
  let x0 = W;
  let x1 = -1;
  let y0 = H;
  let y1 = -1;
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      if (px[(y * W + x) * 4 + 3] <= 16) continue;
      x0 = Math.min(x0, x);
      x1 = Math.max(x1, x);
      y0 = Math.min(y0, y);
      y1 = Math.max(y1, y);
    }
  }
  return [x0, H - 1 - y1, x1, H - 1 - y0];
}

/** Nesnenin dikdörtgenin içindeki parçası (nesnenin kendi ekseninde): sınırdaki üçgenler bölünür, örnekler merkezine göre alınır. */
function cut(root: THREE.Object3D, [x0, z0, x1, z1]: Rect): THREE.Group {
  const out = new THREE.Group();
  root.updateMatrixWorld(true);
  const inv = root.matrixWorld.clone().invert();
  const planes: [axis: number, sign: number, at: number][] = [[0, 1, x0], [0, -1, x1], [2, 1, z0], [2, -1, z1]];
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    for (let q: THREE.Object3D | null = m; q; q = q.parent) if (!q.visible) return;
    const M = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld);
    const im = m as THREE.InstancedMesh;
    if (im.isInstancedMesh) {
      const kept: THREE.Matrix4[] = [];
      const v = new THREE.Vector3();
      for (let i = 0; i < im.count; i++) {
        const a = new THREE.Matrix4();
        im.getMatrixAt(i, a);
        a.premultiply(M);
        v.setFromMatrixPosition(a);
        if (v.x > x0 + 4 && v.x < x1 - 4 && v.z > z0 + 4 && v.z < z1 - 4) kept.push(a);
      }
      if (!kept.length) return;
      const n = new THREE.InstancedMesh(im.geometry, im.material, kept.length);
      kept.forEach((a, i) => n.setMatrixAt(i, a));
      n.frustumCulled = false;
      out.add(n);
      return;
    }
    const g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
    g.applyMatrix4(M);
    const keys = Object.keys(g.attributes);
    const attrs = keys.map((k) => g.attributes[k] as THREE.BufferAttribute);
    const data: number[][] = keys.map(() => []);
    const pi = keys.indexOf('position');
    const P = attrs[pi];
    const read = (i: number) => attrs.map((a) => Array.from({ length: a.itemSize }, (_, c) => a.getComponent(i, c)));
    for (let i = 0; i < P.count; i += 3) {
      const xs = [P.getX(i), P.getX(i + 1), P.getX(i + 2)];
      const zs = [P.getZ(i), P.getZ(i + 1), P.getZ(i + 2)];
      if (Math.max(...xs) <= x0 || Math.min(...xs) >= x1 || Math.max(...zs) <= z0 || Math.min(...zs) >= z1) continue;
      let poly = [read(i), read(i + 1), read(i + 2)];
      if (Math.min(...xs) < x0 || Math.max(...xs) > x1 || Math.min(...zs) < z0 || Math.max(...zs) > z1) {
        for (const [axis, sign, at] of planes) {
          const next: typeof poly = [];
          for (let a = 0; a < poly.length; a++) {
            const A = poly[a];
            const B = poly[(a + 1) % poly.length];
            const da = sign * (A[pi][axis] - at);
            const db = sign * (B[pi][axis] - at);
            if (da >= 0) next.push(A);
            if (da >= 0 !== db >= 0) next.push(A.map((q, k) => q.map((v, c) => v + (B[k][c] - v) * (da / (da - db)))));
          }
          poly = next;
          if (!poly.length) break;
        }
      }
      for (let a = 1; a + 1 < poly.length; a++) for (const V of [poly[0], poly[a], poly[a + 1]]) V.forEach((q, k) => data[k].push(...q));
    }
    if (!data[pi].length) return;
    const n = new THREE.BufferGeometry();
    keys.forEach((k, i) => n.setAttribute(k, new THREE.BufferAttribute(new Float32Array(data[i]), attrs[i].itemSize)));
    out.add(new THREE.Mesh(n, m.material));
  });
  return out;
}

/** Nesneyi 3/4 üstten çizer: kadraj dolu piksellere oturur. part verilirse yalnız o parçası, çim tabanın üstünde. */
function shoot(obj: THREE.Object3D, part?: Rect): Shot {
  const g = new THREE.Group();
  g.add(part ? cut(obj, part) : obj);
  if (part) {
    const [x0, z0, x1, z1] = part;
    const t = Math.max(x1 - x0, z1 - z0) * 0.035;
    const slab = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0 - 0.02, t, z1 - z0 - 0.02), new THREE.MeshLambertMaterial({ color: GRASS }));
    slab.position.set((x0 + x1) / 2, -t / 2 - 0.02, (z0 + z1) / 2);
    g.add(slab);
  }
  g.rotation.y = -0.6;
  g.updateMatrixWorld(true);
  const box = new THREE.Box3();
  if (part) {
    const [x0, z0, x1, z1] = part;
    for (const x of [x0, x1]) for (const z of [z0, z1]) for (const y of [0, (x1 - x0) * 0.3]) box.expandByPoint(new THREE.Vector3(x, y, z).applyMatrix4(g.matrixWorld));
  } else box.setFromObject(g);
  const c = box.getCenter(new THREE.Vector3());
  const r = Math.max(box.getSize(new THREE.Vector3()).length() * 0.5, 1);
  const scene = lit(r, c);
  g.traverse((m) => {
    if ((m as THREE.Mesh).isMesh) m.castShadow = m.receiveShadow = true;
  });
  scene.add(g);
  const cam = new THREE.PerspectiveCamera(22, W / H, r * 0.2, r * 20);
  cam.position.set(c.x, c.y + Math.sin(0.42) * r * 6, c.z + Math.cos(0.42) * r * 6);
  cam.lookAt(c);
  const R = canvas();
  R.render(scene, cam);
  const [x0, y0, x1, y1] = bounds(R);
  const m = 1.03;
  let vw = (x1 - x0 + 1) * m;
  let vh = (y1 - y0 + 1) * m;
  if (vw / vh > W / H) vh = vw * (H / W);
  else vw = vh * (W / H);
  cam.setViewOffset(W, H, (x0 + x1 + 1) / 2 - vw / 2, y1 + 1 + ((y1 - y0 + 1) * (m - 1)) / 2 - vh, vw, vh);
  R.render(scene, cam);
  const color = R.domElement.toDataURL('image/png');
  const line = drawing(scene, cam, r);
  cam.clearViewOffset();
  return { color, line };
}

/** Teknik çizim: yüzey yönü ve derinliğin sıçradığı kenarlar, iki kat çözünürlükte bulunup küçültülür. */
function drawing(scene: THREE.Scene, cam: THREE.Camera, r: number): string {
  const R = canvas();
  const w = W * 2;
  const h = H * 2;
  const target = new THREE.WebGLRenderTarget(w, h, { type: THREE.FloatType, samples: 0 });
  const mat = new THREE.ShaderMaterial({
    vertexShader: 'varying vec3 vN; varying float vZ; void main(){ vec4 p = modelViewMatrix * vec4(position,1.0); vN = normalMatrix * normal; vZ = -p.z; gl_Position = projectionMatrix * p; }',
    fragmentShader: 'varying vec3 vN; varying float vZ; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n, vZ); }',
    side: THREE.DoubleSide,
  });
  const fog = scene.fog;
  scene.overrideMaterial = mat;
  scene.fog = null;
  R.setRenderTarget(target);
  R.clear();
  R.render(scene, cam);
  const d = new Float32Array(w * h * 4);
  R.readRenderTargetPixels(target, 0, 0, w, h, d);
  R.setRenderTarget(null);
  scene.overrideMaterial = null;
  scene.fog = fog;
  target.dispose();
  mat.dispose();
  const big = document.createElement('canvas');
  big.width = w;
  big.height = h;
  const bx = big.getContext('2d')!;
  const im = bx.createImageData(w, h);
  const at = (i: number, j: number, k: number) => d[(Math.min(h - 1, j) * w + Math.min(w - 1, i)) * 4 + k];
  const clamp = (v: number, top: number) => Math.min(top, Math.max(0, v));
  for (let j = 0; j < h; j++) {
    for (let i = 0; i < w; i++) {
      const z = at(i, j, 3);
      const full = z > 0;
      const depth = (ii: number, jj: number) => {
        const a = at(ii, jj, 3);
        return a > 0 !== full ? 1 : Math.abs(a - z) / (r * 0.02);
      };
      const turn = (ii: number, jj: number) =>
        full && at(ii, jj, 3) > 0 ? 1 - (at(ii, jj, 0) * at(i, j, 0) + at(ii, jj, 1) * at(i, j, 1) + at(ii, jj, 2) * at(i, j, 2)) : 0;
      const e = Math.max(
        clamp(depth(i + 1, j) - 0.35, 1), clamp(depth(i, j + 1) - 0.35, 1),
        clamp(turn(i + 1, j) * 1.6, 0.75), clamp(turn(i, j + 1) * 1.6, 0.75),
      );
      const q = ((h - 1 - j) * w + i) * 4;
      im.data[q] = 214;
      im.data[q + 1] = 238;
      im.data[q + 2] = 226;
      im.data[q + 3] = Math.round(255 * Math.max(e, full ? 0.06 : 0));
    }
  }
  bx.putImageData(im, 0, 0);
  const small = document.createElement('canvas');
  small.width = W;
  small.height = H;
  const sx = small.getContext('2d')!;
  sx.imageSmoothingQuality = 'high';
  sx.drawImage(big, 0, 0, W, H);
  return small.toDataURL('image/png');
}

/** Şehir ya da ekonomi yapısı, arsasıyla. */
function city(kind: StructureKind): Shot {
  const b = new ArchBatch();
  buildCityModel(kind, mulberry32(SEEDS[kind]!), b);
  const g = new THREE.Group();
  b.build(g, archMaterial());
  return shoot(g);
}

/** Kutulardan kurulan küçük sahne. */
function boxes(): { g: THREE.Group; put: (w: number, h: number, l: number, x: number, y: number, z: number, color: number) => THREE.Mesh } {
  const g = new THREE.Group();
  return {
    g,
    put: (w, h, l, x, y, z, color) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, l), new THREE.MeshLambertMaterial({ color }));
      m.position.set(x, y + h / 2, z);
      g.add(m);
      return m;
    },
  };
}

/** Yol: kavşak, ağaçlar ve sokak lambaları; del: ortası sökülmüş yol, iki ucunda bariyer. */
function road(del: boolean): Shot {
  const { g, put } = boxes();
  put(40, 1.6, 40, 0, -1.6, 0, GRASS);
  const lane = (a: number, b: number, along: 'x' | 'z') => {
    const l = b - a;
    const c = (a + b) / 2;
    const strip = (w: number, h: number, len: number, at: number, color: number) =>
      along === 'x' ? put(len, h, w, at, 0, 0, color) : put(w, h, len, 0, 0, at, color);
    strip(11, 0.2, l, c, 0xa39a88);
    strip(7.4, 0.28, l, c, 0x67635c);
    for (let k = a + 2; k < b - 1; k += 5) strip(0.35, 0.32, 2.4, k + 1.2, 0xe8e2d2);
  };
  if (del) {
    lane(-20, -8, 'x');
    lane(9, 20, 'x');
    put(17, 0.12, 10, 0.5, 0, 0, 0x7d6748);
    for (let i = 0; i < 16; i++) {
      const r = mulberry32(i * 91 + 5);
      put(1.2 + r() * 1.8, 0.4 + r() * 0.8, 1 + r() * 1.6, -6.5 + r() * 14, 0, -3.5 + r() * 7.5, [0x67635c, 0x7a756c, 0xa39a88][i % 3]).rotation.y = r() * 3;
    }
    for (const x of [-7.6, 8.6]) {
      put(0.35, 1.5, 6.4, x, 0.2, 0, 0x8a5a3a);
      for (let i = 0; i < 5; i++) put(0.42, 0.5, 0.64, x, 1.1, -2.6 + i * 1.3, i % 2 ? 0xf1ece0 : 0xc2483a);
    }
  } else {
    lane(-20, 20, 'x');
    lane(-20, 20, 'z');
  }
  for (const [x, z, s] of [[-13, -13, 1.25], [13.5, -12, 1.05], [12.5, 13, 0.9]]) {
    put(0.6 * s, 2.4 * s, 0.6 * s, x, 0, z, 0x6d5238);
    for (const [a, b, c, r] of [[0, 3.8, 0, 2.2], [1.1, 3.2, 0.6, 1.6], [-1, 3.1, -0.5, 1.5]]) {
      const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r * s, 1), new THREE.MeshLambertMaterial({ color: 0x5f8f43 }));
      m.position.set(x + a * s, b * s, z + c * s);
      g.add(m);
    }
  }
  for (const [x, z] of del ? [[-14, 6.6], [15, 6.6]] : [[-6.8, 6.8], [6.8, -6.8]]) {
    put(0.3, 5.4, 0.3, x, 0, z, 0x2f3234);
    put(0.9, 0.8, 0.9, x, 5.3, z, 0xf2e3b0);
  }
  return shoot(g);
}

/** Üs: oyundaki üsten kesilen hangar, önünde apron, pist parçası, büyütülmüş bir uçak ve rüzgâr tulumu. */
function airbase(view: THREE.Object3D): Shot {
  const { g, put } = boxes();
  const hangar = cut(view, [-446, -40, -372, 40]);
  hangar.position.x = 393;
  g.add(hangar);
  put(128, 4.4, 104, 10, -4.4, 0, GRASS);
  put(30, 0.5, 76, 32, 0, 0, 0x8d8c84);
  put(26, 0.7, 104, 58, 0, 0, 0x7b7a74);
  for (let k = -46; k < 50; k += 13) put(1.2, 0.8, 7, 58, 0, k, 0xefece2);
  for (const x of [46.4, 69.6]) put(0.8, 0.8, 104, x, 0, 0, 0xd9d5c6);
  const plane = buildAircraftModel(SPECS.p51d.model).root;
  plane.scale.setScalar(2.5);
  plane.position.set(58, 6.2, 8);
  plane.rotation.y = Math.PI;
  g.add(plane);
  put(0.7, 13, 0.7, 27, 0, 42, 0xd9d5c6);
  const sock = new THREE.Mesh(new THREE.ConeGeometry(2, 9, 8, 1, true), new THREE.MeshLambertMaterial({ color: 0xd9683a, side: THREE.DoubleSide }));
  sock.rotation.z = Math.PI / 2;
  sock.position.set(22, 12.4, 42);
  g.add(sock);
  return shoot(g);
}

/** Oyundaki yapının görünümünden: görünüm sahneden alınır, kendi ekseninde çizilir, yerine konur. */
async function site(kind: StructureKind): Promise<Shot> {
  const g = (window as unknown as { game: Game }).game;
  const w = g.world;
  const base = w.airbasesOf(0)[0].s;
  let s: Structure | undefined = kind === 'airbase' ? base : w.structures.find((q) => q.team === 0 && q.kind === kind);
  if (!s) {
    // Zemin yalnız düz olsun diye uygun yer aranır; bulunamazsa üssün yanı (çekimde arazi görünmez)
    let at: { x: number; z: number } | null = null;
    for (let q = 0; q < 12 && !at; q++) at = w.findSpot(0, kind, base.pos.x, base.pos.z, 1500, 26000, q, 0, true, true);
    s = w.addStructure(0, kind, kind, at?.x ?? base.pos.x + 3000, at?.z ?? base.pos.z + 3000, 0);
    s.build = 1;
  }
  const rig = g.renderer.rig;
  rig.stopFly();
  rig.target.copy(s.pos);
  rig.distance = 500;
  rig.pitch = 0.8;
  await new Promise((ok) => setTimeout(ok, 5000));
  const views = (g.renderer as unknown as { structViews: Map<number, { group: THREE.Object3D }> }).structViews;
  const view = views.get(s.id)!.group;
  const parent = view.parent!;
  const pos = view.position.clone();
  const rot = view.rotation.clone();
  parent.remove(view);
  view.position.set(0, 0, 0);
  view.rotation.set(0, 0, 0);
  let gun: THREE.Group | null = null;
  let rect = CUTS[kind];
  if (kind === 'aa') {
    // Bataryanın bir yuvası, içinde 8,8 cm top
    const [x, z] = AASite.mountOffset(1);
    rect = [x - 9, z - 9, x + 9, z + 9];
    gun = buildAAGun('aa88') as THREE.Group;
    (gun.userData.pitch as THREE.Object3D).rotation.x = -0.7;
    gun.rotation.y = 0.9;
    gun.position.set(x, 0.1, z);
    view.add(gun);
  }
  const out = kind === 'airbase' ? airbase(view) : shoot(view, rect);
  if (gun) view.remove(gun);
  view.position.copy(pos);
  view.rotation.copy(rot);
  parent.add(view);
  return out;
}

/** Üs, batarya, radar ve fabrika açık harekât ister. */
export const needsGame = (name: string): boolean => SITES.includes(name as StructureKind);

export async function shot(name: string): Promise<Shot> {
  if (name === 'road' || name === 'roaddel') return road(name === 'roaddel');
  return needsGame(name) ? site(name as StructureKind) : city(name as StructureKind);
}
