// Üretim listesi resimleri ve araştırma siluetleri: oyunun kendi modelleri, tarayıcıda (vite geliştirme sunucusu) çizilir. gorseller.mjs
// bu modülü sayfaya yükleyip her uçak ve top için webp alır. Oyun bu dosyaları kullanır: telefon bu pencereler için model kurmaz.

import * as THREE from 'three';
import { buildAircraftModel } from '../../src/render/models';
import { buildAAGun, showcasePose } from '../../src/render/structures';
import { buildCityModel } from '../../src/render/cityModels';
import { ArchBatch, archMaterial } from '../../src/render/arch';
import type { StructureKind } from '../../src/sim/structures/structure';
import { mulberry32 } from '../../src/core/math';
import { SPECS } from '../../src/sim/aircraft/specs';
import { TECH } from '../../src/sim/tech';
import { AA_WEAPON_ORDER, type AAWeaponId } from '../../src/sim/structures/airDefense';
import { measured, poseEl } from './kadraj';

const W = 480;
const H = 256;
let renderer: THREE.WebGLRenderer | null = null;

function canvas(): THREE.WebGLRenderer {
  if (!renderer) {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1);
    renderer.setSize(W, H, false);
    renderer.setClearColor(0x000000, 0);
  }
  return renderer;
}

function lit(): THREE.Scene {
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0xcfc4b4, 1.9));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-3, 6, 4);
  scene.add(sun);
  return scene;
}

/**
 * Modeli çerçeveye oturtur. Modellerin merkezi ve kapladığı alan farklı olduğu için önce geniş çizer, dolu pikselleri ölçer,
 * kadrajı onlara göre daraltıp yeniden çizer: hiçbir model kesilmez, hepsi çerçeveyi doldurur.
 */
/** Yakın kadraj (yalnız uçaklar): sağdaki burun sabit kalır, kuyruk soldan taşabilir; yükseklik hiç kesilmez. */
interface NoseZoom { zoom: number }

function framedShot(sc: THREE.Scene, cam: THREE.PerspectiveCamera, margin = 1.05, nose?: NoseZoom, aaGun?: AAWeaponId): string {
  const r = canvas();
  measured(r, aaGun, () => r.render(sc, cam));
  const gl = r.getContext();
  const w = gl.drawingBufferWidth;
  const h = gl.drawingBufferHeight;
  const px = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  let x0 = w;
  let x1 = -1;
  let y0 = h;
  let y1 = -1;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (px[(y * w + x) * 4 + 3] <= 16) continue;
      if (x < x0) x0 = x;
      if (x > x1) x1 = x;
      if (y < y0) y0 = y;
      if (y > y1) y1 = y;
    }
  }
  if (x1 >= x0) {
    const bh = y1 - y0 + 1;
    let vh = Math.max(bh, (x1 - x0 + 1) * (H / W)) * margin;
    // readPixels satırları alttan sayar, setViewOffset üstten.
    let cx = (x0 + x1 + 1) / 2;
    const cy = h - (y0 + y1 + 1) / 2;
    if (nose) {
      vh = Math.max(vh / nose.zoom, bh * margin);
      cx = x1 + 1 + vh * (W / H) * 0.02 - (vh * (W / H)) / 2;
    }
    const vw = vh * (W / H);
    cam.setViewOffset(w, h, cx - vw / 2, cy - vh / 2, vw, vh);
    r.render(sc, cam);
    cam.clearViewOffset();
  }
  return r.domElement.toDataURL('image/webp', 0.86);
}

/** Uçak: tam yandan profil, burnu sağa bakar (sağ yanı görünür), yakın kadraj. */
function aircraft(id: string): string {
  const scene = lit();
  const model = buildAircraftModel(SPECS[id].model);
  model.root.rotation.set(0, Math.PI / 2, 0);
  for (const p of model.props) p.rotation.z = 0.4;
  scene.add(model.root);
  const rad = model.radius;
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.5, 2000);
  cam.position.set(0, 0, rad * 3);
  cam.lookAt(0, 0, 0);
  return framedShot(scene, cam, 1.02, { zoom: 1.7 });
}

/** Top: 3/4 açıdan, namlu kalkık. Yapı malzemesi sis tanımı ister; bu kadar yakında sis görünmez. */
function gun(id: AAWeaponId): string {
  const scene = lit();
  scene.fog = new THREE.Fog(0xffffff, 1e6, 2e6);
  const g = buildAAGun(id);
  showcasePose(g, id, poseEl(id), -0.5);
  g.rotation.y = 1.0;
  scene.add(g);
  g.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(g);
  const c = box.getCenter(new THREE.Vector3());
  const r = Math.max(box.getSize(new THREE.Vector3()).length() * 0.5, 1);
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.5, 2000);
  cam.position.set(c.x, c.y + r * 0.6, c.z + r * 3);
  cam.lookAt(c);
  return framedShot(scene, cam, 1.05, undefined, id);
}

/** Maden ocağı görsellerinin sayısı (hazine penceresi: render/thumbs.ts mineThumb aynı sayıyı kullanır). */
const MINE_SHOTS = 3;

/** Yapı (maden ocağı): 3/4 üstten; tohum modelin çeşidini seçer. */
function structure(kind: StructureKind, seed: number): string {
  const scene = lit();
  scene.fog = new THREE.Fog(0xffffff, 1e6, 2e6);
  const b = new ArchBatch();
  buildCityModel(kind, mulberry32((seed + 1) * 977), b);
  const g = new THREE.Group();
  b.build(g, archMaterial());
  g.rotation.y = -0.65 + seed * 0.5;
  scene.add(g);
  g.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(g);
  const c = box.getCenter(new THREE.Vector3());
  const r = Math.max(box.getSize(new THREE.Vector3()).length() * 0.5, 1);
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.5, 4000);
  cam.position.set(c.x, c.y + r * 1.5, c.z + r * 2.8);
  cam.lookAt(c);
  return framedShot(scene, cam);
}

// ------------------------------------------------------------------ araştırma siluetleri

/** Çelik zeminde durum renkleri (research.ts INK aynı adları kullanır). */
const INKS: Record<string, number> = { done: 0xa6dcc0, active: 0xeccb8a, avail: 0xf0f4f1, locked: 0xaab4ae };
const PLAN = 192;
let planRenderer: THREE.WebGLRenderer | null = null;

function planCanvas(): THREE.WebGLRenderer {
  if (!planRenderer) {
    planRenderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    planRenderer.setPixelRatio(1);
    planRenderer.setSize(PLAN, PLAN, false);
    planRenderer.setClearColor(0x000000, 0);
  }
  return planRenderer;
}

const flat = (ink: number): THREE.Scene => {
  const sc = new THREE.Scene();
  sc.overrideMaterial = new THREE.MeshBasicMaterial({ color: ink, side: THREE.DoubleSide });
  return sc;
};

/** Uçağın üstten siluet çizimi, tek renk. */
function aircraftPlan(id: string, ink: number): string {
  const sc = flat(ink);
  const model = buildAircraftModel(SPECS[id].model, { detail: 0 });
  for (const p of model.props) p.visible = false;
  sc.add(model.root);
  // Kadraj model merkezinden; burnu ya da kuyruğu merkeze göre uzun uçakta (F-100D'nin burun borusu) taşan kadar kayar ve büyür.
  // Yalnız görünen parçalar ölçülür: iniş farının 40 m öndeki gizli ışık havuzu da sayılınca siluet kartta minicik kalıyordu
  model.root.updateMatrixWorld(true);
  const box = new THREE.Box3();
  const part = new THREE.Box3();
  model.root.traverseVisible((o) => {
    const geo = (o as THREE.Mesh).geometry as THREE.BufferGeometry | undefined;
    if (!geo) return;
    if (!geo.boundingBox) geo.computeBoundingBox();
    box.union(part.copy(geo.boundingBox!).applyMatrix4(o.matrixWorld));
  });
  const [half, mid] = [(box.max.z - box.min.z) / 2, (box.max.z + box.min.z) / 2];
  const r = Math.max(model.radius * 1.02, half * 1.02);
  const cz = Math.max(0, Math.abs(mid) + half * 1.02 - r) * Math.sign(mid);
  const cam = new THREE.OrthographicCamera(-r, r, r, -r, 0.1, 200);
  cam.position.set(0, 80, cz);
  cam.up.set(0, 0, 1);
  cam.lookAt(0, 0, cz);
  const pr = planCanvas();
  pr.render(sc, cam);
  return pr.domElement.toDataURL('image/webp', 0.9);
}

/** Topun yandan siluet çizimi, tek renk. Namlu kalkık, en tanınır duruş. */
function gunPlan(id: AAWeaponId, ink: number): string {
  const sc = flat(ink);
  const gun = buildAAGun(id);
  showcasePose(gun, id, 0.75);
  sc.add(gun);
  gun.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(gun);
  const c = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const r = Math.max(size.y, size.z) * 0.53;
  const cam = new THREE.OrthographicCamera(-r, r, r, -r, 0.1, 200);
  cam.position.set(60, c.y, c.z);
  cam.lookAt(0, c.y, c.z);
  const pr = planCanvas();
  pr.render(sc, cam);
  return pr.domElement.toDataURL('image/webp', 0.9);
}

/** Üretilecek dosya adları: ağaçtaki uçurulabilir uçaklar ve bütün toplar; siluetler her durum renginde. Sonraki aşama uçakları yalnız soluk. */
export function names(): string[] {
  const planes = TECH.filter((t) => t.kind === 'aircraft' && !t.future && t.specId && SPECS[t.specId]).map((t) => t.specId!);
  const later = TECH.filter((t) => t.kind === 'aircraft' && t.future && t.specId && SPECS[t.specId]).map((t) => t.specId!);
  const inks = Object.keys(INKS);
  return [
    ...planes.map((id) => `ac-${id}`),
    ...AA_WEAPON_ORDER.map((id) => `gun-${id}`),
    ...['mine', 'deepmine'].flatMap((k) => Array.from({ length: MINE_SHOTS }, (_, i) => `yapi-${k}-${i}`)),
    ...planes.flatMap((id) => inks.map((k) => `plan/ac-${id}-${k}`)),
    ...AA_WEAPON_ORDER.flatMap((id) => inks.map((k) => `plan/gun-${id}-${k}`)),
    ...later.map((id) => `plan/ac-${id}-locked`),
  ];
}

export function shot(name: string): string {
  if (name.startsWith('plan/')) {
    const rest = name.slice(5);
    const dash = rest.lastIndexOf('-');
    const ink = INKS[rest.slice(dash + 1)];
    const gunName = rest.startsWith('gun-');
    const planId = rest.slice(rest.indexOf('-') + 1, dash);
    return gunName ? gunPlan(planId as AAWeaponId, ink) : aircraftPlan(planId, ink);
  }
  if (name.startsWith('yapi-')) {
    const [, kind, seed] = name.split('-');
    return structure(kind as StructureKind, Number(seed));
  }
  const id = name.slice(name.indexOf('-') + 1);
  return name.startsWith('gun-') ? gun(id as AAWeaponId) : aircraft(id);
}
