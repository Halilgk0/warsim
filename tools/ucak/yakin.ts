// Uçak modelinin yakın çekimleri (yakin.mjs sayfaya yükler): doku, panel çizgisi, takım, pervane ve küçük parçalar
// gözle denetlensin. Oyunun kendi modeli ve Blender dokusu (Orta/Yüksek kalitedeki görünüş), yalın stüdyo ışığı.
//   tam    3/4 önden bütün uçak, takım inik
//   burun  burun ve kokpit, 3/4 önden yakın (motor, pervane, egzoz, kanopi)
//   yan    gövdenin ortası yandan yakın (panel çizgileri, perçin, armalar)
//   kanat  sol kanat kökü yukarıdan (kanat üstü dikişler, basma yeri, namlular)
//   takim  ana takım önden-alttan yakın (tekerlek, bacak, kapaklar)
//   motor  pervanesiz, önden kaporta ağzı (yıldız motor yüzü; çok motorluda sol motor)
//   park   park eden uçağın üç görünüşü yan yana (yakın, orta, uzak; structures.ts parkedLevels)
//   alt    alttan 3/4 önden (soğutucular, yağ soğutucusu, hava girişleri, askılar)
//   sogutucu  en büyük soğutucu ağzı önden yakın (radFace peteği; soğutucusu kayıtlı olmayan uçakta 'alt')
// loadShot: yüklü uçak (oyunun yük modelleri, storeModels.ts), alttan ya da ilk yüke yakın.
// storeClearance: yüklerin ve askıların yerden yüksekliği duruşta ve kuyruk kalkınca (kalkış koşusu).

import * as THREE from 'three';
import { attachStores, buildAircraftModel, buildStoreMeshes, ensureSkin, gearRecord, groundLift, parkedParts, radiatorSpots, setRadialFaces, type GearWheel } from '../../src/render/models';
import { groundAngle } from '../../src/sim/aircraft/flightModel';
import { SPEC_LIST } from '../../src/sim/aircraft/specs';
import { STORES, pylonsOf } from '../../src/sim/aircraft/stores';

export type CloseView = 'tam' | 'burun' | 'yan' | 'kanat' | 'takim' | 'motor' | 'alt' | 'sogutucu';

const W = 1280;
const H = 800;

let renderer: THREE.WebGLRenderer | null = null;

function studio(): THREE.Scene {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xc9d3d8);
  // Yapı ve kaplama malzemeleri sis ister; bu yakınlıkta görünmez
  scene.fog = new THREE.Fog(0xc9d3d8, 1e6, 2e6);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8f8676, 1.5));
  // Güneş öne ve yana yatık: panel dikişleri ve perçinler gölge verir
  const sun = new THREE.DirectionalLight(0xffffff, 2.0);
  sun.position.set(4, 5, 3);
  scene.add(sun);
  return scene;
}

/**
 * Park eden uçağın üç görünüşü yan yana, soldan sağa yakın, orta, uzak (models.ts parkedParts level; oyunda orta 45 px, uzak
 * 10 px altında çizilir). Büyütülmüş bakış: uzak görünüşte eksik kalan parça (teker, pervane, kumanda yüzeyi) seçilsin.
 */
function parkShot(r: THREE.WebGLRenderer, scene: THREE.Scene, kind: string): string {
  const sets = [0, 1, 2].map((level) => parkedParts(kind, 1, level));
  const rad = sets[0][0].geo.boundingSphere?.radius ?? 8;
  const row = new THREE.Group();
  sets.forEach((list, i) => {
    const g = new THREE.Group();
    for (const p of list) g.add(new THREE.Mesh(p.geo, p.mat));
    g.position.x = (i - 1) * rad * 2.05;
    row.add(g);
  });
  scene.add(row);
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 4000);
  cam.position.set(-rad * 1.6, rad * 1.5, rad * 6.2);
  cam.lookAt(0, -rad * 0.05, 0);
  cam.updateMatrixWorld(true);
  r.render(scene, cam);
  const url = r.domElement.toDataURL('image/png');
  scene.remove(row);
  return url;
}

/** Bir uçağın bir yakın çekimi (PNG veri adresi). view 'park': park eden uçağın üç görünüşü (parkShot). */
export async function closeShot(kind: string, view: CloseView | 'park'): Promise<string> {
  await ensureSkin(kind);
  if (!renderer) {
    renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1);
    renderer.setSize(W, H, false);
  }
  const r = renderer;
  const scene = studio();
  if (view === 'park') return parkShot(r, scene, kind);
  const m = buildAircraftModel(kind, { gear: true, detail: 1 });
  if (m.disc) m.disc.visible = false;
  for (const p of m.props) p.rotation.z = 0.35;
  if (m.gear) m.gear.visible = true;
  scene.add(m.root);
  m.root.updateMatrixWorld(true);
  // Kutu yalnız ana ağlardan (iniş farının ışık havuzu ve konisi kutuyu bozuyordu)
  const bb = new THREE.Box3();
  for (const b of m.base) bb.expandByObject(b);
  const size = bb.getSize(new THREE.Vector3());
  const c = bb.getCenter(new THREE.Vector3());
  const L = size.z;
  const half = size.x / 2;
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 2000);
  const look = new THREE.Vector3();
  const dir = new THREE.Vector3();
  let dist = 1;
  // Soğutucu: sol ya da ortadaki en büyük ağız; pervane gizli (çene soğutucusunu kapatıyordu)
  const spot = view === 'sogutucu' ? radiatorSpots(kind).filter((p) => p.x > -0.05).sort((a, b) => b.size - a.size)[0] : undefined;
  if (spot) {
    for (const p of m.props) p.visible = false;
    look.set(spot.x, spot.y, spot.z);
    dir.set(spot.x > 0.3 ? 0.42 : 0.3, -0.22, spot.facing);
    dist = THREE.MathUtils.clamp(spot.size * 3.6, 0.9, 3.6);
  } else if (view === 'tam') {
    look.copy(c);
    dir.set(0.85, 0.42, 1.0);
    dist = Math.max(size.x, size.z) * 1.65;
  } else if (view === 'burun') {
    look.set(0, c.y + size.y * 0.05, bb.max.z - L * 0.24);
    dir.set(0.95, 0.4, 0.75);
    dist = Math.min(L, 12) * 0.62;
  } else if (view === 'yan') {
    look.set(0, c.y + size.y * 0.08, bb.max.z - L * 0.48);
    dir.set(1, 0.14, 0.04);
    dist = Math.min(L, 14) * 0.58;
  } else if (view === 'kanat') {
    look.set(Math.min(half * 0.32, 3.2), c.y + size.y * 0.1, c.z + L * 0.08);
    dir.set(0.45, 1.0, -0.55);
    dist = Math.min(half, 9) * 0.85;
  } else if (view === 'alt' || view === 'sogutucu') {
    look.set(0, c.y - size.y * 0.1, c.z + L * 0.06);
    dir.set(0.62, -0.62, 0.72);
    dist = Math.max(size.x * 0.75, size.z) * 1.25;
  } else if (view === 'motor') {
    // Sol (ya da tek) motorun göbeği; pervane gizli, kaporta ağzı önden ve biraz yandan-üstten
    const hub = m.props.length ? m.props.reduce((a, p) => (p.position.x > a.position.x ? p : a)).position : new THREE.Vector3(0, c.y, bb.max.z);
    for (const p of m.props) p.visible = false;
    look.copy(hub);
    dir.set(0.32, 0.2, 1);
    dist = 3.4;
  } else {
    // Sol ana teker, takımın kaydından (katlanır ve sabit takımda aynı; eskiden m.gear kutusuna bakılıyordu, katlanır takımın
    // parçaları orada olmadığı için kamera gövdenin altına bakıyordu): göbeğin biraz üstü, bacak da görünsün
    const wl = gearRecord(kind, 1).wheels.reduce<GearWheel | null>((a, w) => (!a || w.x > a.x ? w : a), null);
    if (wl && wl.x > 0.05) look.set(wl.x, wl.y + wl.r * 0.6, wl.z);
    else look.set(half * 0.2, bb.min.y, c.z);
    // Soldan, biraz önden ve alttan (önden bakınca pervane kapatıyordu)
    dir.set(1.0, -0.08, 0.4);
    dist = Math.max(2.2, Math.min(L, 14) * 0.3);
  }
  cam.position.copy(look).addScaledVector(dir.normalize(), dist);
  cam.lookAt(look);
  cam.updateMatrixWorld(true);
  r.render(scene, cam);
  const url = r.domElement.toDataURL('image/png');
  scene.remove(m.root);
  return url;
}

/**
 * Yıldız motor yüzü yerleşimi (models.ts RADIAL_FACES tablosu için): her pervanenin ekseninde önden atılan ışınlarla kaporta
 * ağzının iç yarıçapı (R), ağzın önü (zLip) ve içerideki koyu motor yüzünün derinliği (zFace). Motor yüzü kapalı modelde ölçülür.
 */
export function radialFit(kind: string): { props: { x: number; y: number; z: number; zLip: number; zDisc: number; R: number; d: number; hub: number; hubH: number; ok: boolean; n: number }[] } {
  setRadialFaces(false);
  const m = buildAircraftModel(kind, { gear: false, detail: 1 });
  m.root.updateMatrixWorld(true);
  const meshes = m.base.filter((b) => !(b.material as THREE.Material).transparent);
  const props = m.props.map((p) => p.position.clone());
  const out: ReturnType<typeof radialFit>['props'] = [];
  const ray = new THREE.Raycaster();
  const STEP = 0.01;
  const rho = (k: number) => 0.04 + k * STEP;
  const med = (v: number[]) => { const c = [...v].sort((a, b) => a - b); return c.length ? c[Math.floor(c.length / 2)] : NaN; };
  for (const hub of props) {
    // Kaportanın çevresindeki üçgenler (ışın sayısı çok: süzülmüş küçük ağ)
    const near = (g: THREE.BufferGeometry, mw: THREE.Matrix4): THREE.Mesh => {
      const src = g.index ? g.toNonIndexed() : g;
      const pa = src.getAttribute('position');
      const keep: number[] = [];
      const a = new THREE.Vector3();
      for (let t = 0; t < pa.count; t += 3) {
        let ok = false;
        for (let k = 0; k < 3; k++) {
          a.fromBufferAttribute(pa, t + k).applyMatrix4(mw);
          if (a.z > hub.z - 1.6 && a.z < hub.z + 3 && Math.hypot(a.x - hub.x, a.y - hub.y) < 1.7) ok = true;
        }
        if (ok) for (let k = 0; k < 3; k++) {
          a.fromBufferAttribute(pa, t + k).applyMatrix4(mw);
          keep.push(a.x, a.y, a.z);
        }
      }
      const ng = new THREE.BufferGeometry();
      ng.setAttribute('position', new THREE.Float32BufferAttribute(keep, 3));
      return new THREE.Mesh(ng, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
    };
    const all = meshes.map((b) => near(b.geometry, b.matrixWorld));
    const firstZ = (x: number, y: number): number => {
      ray.set(new THREE.Vector3(x, y, hub.z + 3), new THREE.Vector3(0, 0, -1));
      ray.far = 4.6;
      const h = ray.intersectObjects(all, false)[0];
      return h ? h.point.z : -99;
    };
    const per: { R: number; zLip: number; prof: number[] }[] = [];
    const N = 16;
    for (let i = 0; i < N; i++) {
      const th = (i / N) * Math.PI * 2 + 0.13;
      const prof: number[] = [];
      for (let k = 0; rho(k) <= 1.5; k++) prof.push(firstZ(hub.x + Math.cos(th) * rho(k), hub.y + Math.sin(th) * rho(k)));
      // Göbek kapağı (pervane düzleminin önü ya da ilk düşüşe dek): ağız ölçümüne girmez
      let ks = 0;
      for (let k = 1; k < prof.length; k++) if (prof[k] < prof[k - 1] - 0.04) { ks = k; break; }
      for (let k = 0; k < prof.length; k++) if (prof[k] > hub.z - 0.03) ks = Math.max(ks, k + 1);
      // Kaportanın dış kenarı: göbekten sonraki ilk büyük düşüş (ya da ışının boşa gitmesi)
      let e = prof.length;
      for (let k = ks + 1; k < prof.length; k++) if (prof[k] < prof[k - 1] - 0.3) { e = k; break; }
      if (e < ks + 5) continue;
      // Dudağın önü (dış kenara yakın en öndeki nokta), içeri doğru ilk çukur ağzın iç kenarı (dış yamaçtan değil)
      // (ağzın içindeki ince halka, ör. B-17'nin dudak halkası, dudak sayılmaz: en dıştaki öndeki nokta; çukur en az 3 cm geniş)
      let zLip = -99;
      for (let k = Math.max(ks, e - 25); k < e; k++) zLip = Math.max(zLip, prof[k]);
      let kLip = -1;
      for (let k = Math.max(ks, e - 25); k < e; k++) if (prof[k] >= zLip - 0.03) kLip = k;
      let kin = -1;
      for (let k = kLip - 1; k >= ks + 2; k--) if (prof[k] < zLip - 0.035 && prof[k - 1] < zLip - 0.035 && prof[k - 2] < zLip - 0.035) { kin = k; break; }
      if (kin < ks + 2) continue;
      per.push({ R: rho(kin) + STEP / 2, zLip, prof: prof.slice(0, kin + 1) });
    }
    const Rs = per.map((p) => p.R).sort((a, b) => a - b);
    const R = Rs.length ? Rs[Math.floor(Rs.length * 0.25)] : 0;
    const zLip = med(per.map((p) => p.zLip));
    // Yüz kesiti: her yarıçapta açıların ortancası
    const face: number[] = [];
    for (let k = 0; rho(k) < R; k++) face.push(med(per.filter((p) => k < p.prof.length).map((p) => p.prof[k])));
    const zDisc = med(face.filter((_, k) => rho(k) >= 0.75 * R && rho(k) <= 0.92 * R));
    let hk = -1;
    for (let k = face.length - 1; k >= 0; k--) if (rho(k) < 0.75 * R && face[k] > zDisc + 0.015) { hk = k; break; }
    const hubR = hk >= 0 ? rho(hk) + STEP / 2 : 0;
    const hubZ = hk >= 0 ? med(face.filter((_, k) => k <= hk && k >= hk - 6)) : zDisc;
    const d = zLip - zDisc;
    out.push({
      x: hub.x, y: hub.y, z: hub.z, zLip, zDisc, R, d, hub: hubR, hubH: Math.max(0, Math.min(d, hubZ - zDisc)),
      ok: per.length >= 10 && R > 0.15 && R < 1.1 && d > 0.02 && d < 0.6, n: per.length,
    });
  }
  setRadialFaces(true);
  return { props: out };
}

/** Modelin üçgen sayıları (ayrıntılı model Blender geometrisiyle, sade model kodla): bütçe denetimi için. */
export async function triCounts(kind: string): Promise<Record<string, number>> {
  await ensureSkin(kind);
  const tris = (g: THREE.BufferGeometry | null | undefined) => (g ? (g.index ? g.index.count : g.getAttribute('position').count) / 3 : 0);
  const out: Record<string, number> = {};
  for (const detail of [1, 0]) {
    const m = buildAircraftModel(kind, { gear: true, detail });
    let all = 0;
    let fine = 0;
    m.root.traverse((o) => {
      const mesh = o as THREE.Mesh;
      if (!mesh.isMesh) return;
      const t = tris(mesh.geometry);
      all += t;
      if (mesh.material === m.base[m.base.length - 1]?.material) fine += t;
    });
    out[detail ? 'ayrintili' : 'sade'] = Math.round(all);
    if (detail) out.detayAgi = Math.round(fine);
  }
  // Park eden uçak (Orta/Yüksek): yakın, orta, uzak görünüş (structures.ts parkedLevels)
  ['parkYakin', 'parkOrta', 'parkUzak'].forEach((name, level) => {
    out[name] = Math.round(parkedParts(kind, 1, level).reduce((s, p) => s + tris(p.geo), 0));
  });
  return out;
}

/** Dış yükü olan yükler (bölme dışı askıda en az bir yük): yük listesindeki sırasıyla. */
export function storeLoadouts(id: string): string[] {
  const spec = SPEC_LIST.find((x) => x.id === id) ?? SPEC_LIST.find((x) => x.model === id);
  if (!spec) return [];
  return spec.loadouts.filter((l) => l.place.some((p) => spec.hardpoints.find((h) => h.id === p.hp)?.kind !== 'bay')).map((l) => l.id);
}

/**
 * Yüklü uçak (oyunun yük modelleri: models.ts buildStoreMeshes, storeModels.ts): id uçak (specs.ts id ya da model adı), lo yük
 * kimliği. close: ilk yüke (en sol askı) yakından, yandan ve biraz alttan; değilse alttan 3/4 önden bütün uçak.
 */
export async function loadShot(id: string, lo: string, close: boolean): Promise<string | null> {
  const spec = SPEC_LIST.find((x) => x.id === id) ?? SPEC_LIST.find((x) => x.model === id);
  const load = spec?.loadouts.find((l) => l.id === lo);
  if (!spec || !load) return null;
  const kind = spec.model;
  await ensureSkin(kind);
  if (!renderer) {
    renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1);
    renderer.setSize(W, H, false);
  }
  const r = renderer;
  const scene = studio();
  const m = buildAircraftModel(kind, { gear: true, detail: 1 });
  if (m.disc) m.disc.visible = false;
  for (const p of m.props) p.rotation.z = 0.35;
  if (m.gear) m.gear.visible = true;
  const slots = load.place.map((p) => {
    const h = spec.hardpoints.find((x) => x.id === p.hp)!;
    return { hp: p.hp, store: STORES[p.store], n0: p.n * pylonsOf(h, p), side: p.side };
  });
  const stores = buildStoreMeshes(kind, spec, slots, 1);
  attachStores(m, stores);
  scene.add(m.root);
  m.root.updateMatrixWorld(true);
  const bb = new THREE.Box3();
  for (const b of m.base) bb.expandByObject(b);
  const size = bb.getSize(new THREE.Vector3());
  const c = bb.getCenter(new THREE.Vector3());
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 2000);
  const look = new THREE.Vector3();
  const dir = new THREE.Vector3();
  let dist: number;
  if (close) {
    // En soldaki (x en büyük) yük; yoksa ilk
    let best: THREE.Vector3 | null = null;
    let len = 1.5;
    const mt = new THREE.Matrix4();
    for (const sm of stores) {
      if (!sm) continue;
      sm.geometry.computeBoundingBox();
      for (let i = 0; i < sm.count; i++) {
        sm.getMatrixAt(i, mt);
        const p = new THREE.Vector3().setFromMatrixPosition(mt);
        if (!best || p.x > best.x + 0.05) {
          best = p;
          len = sm.geometry.boundingBox!.max.z - sm.geometry.boundingBox!.min.z;
        }
      }
    }
    look.copy(best ?? c);
    look.y += 0.08;
    dir.set(1, -0.28, 0.5);
    dist = THREE.MathUtils.clamp(len * 1.9, 1.5, 6);
  } else {
    look.set(0, c.y - size.y * 0.15, c.z + size.z * 0.05);
    dir.set(0.62, -0.5, 0.78);
    dist = Math.max(size.x * 0.72, size.z) * 1.3;
  }
  cam.position.copy(look).addScaledVector(dir.normalize(), dist);
  cam.lookAt(look);
  cam.updateMatrixWorld(true);
  r.render(scene, cam);
  const url = r.domElement.toDataURL('image/png');
  scene.remove(m.root);
  return url;
}

/**
 * Yüklerin ve askıların yerden yüksekliği (cm), yük başına en alçak nokta: duruşta (kuyruk tekerleklide yer açısı) ve kuyruk
 * kalkınca (düz; kalkış koşusu). Oyunun yerleşimi: groundLift (tekerler yere değer), yük ağları model uzayında.
 */
export function storeClearance(id: string): { lo: string; rest: number; level: number; at: string }[] {
  const spec = SPEC_LIST.find((x) => x.id === id) ?? SPEC_LIST.find((x) => x.model === id);
  if (!spec) return [];
  const kind = spec.model;
  const pitches = spec.tailDragger ? [(groundAngle(spec) * Math.PI) / 180, 0] : [0, 0];
  const out: { lo: string; rest: number; level: number; at: string }[] = [];
  const mt = new THREE.Matrix4();
  const v = new THREE.Vector3();
  for (const lo of storeLoadouts(id)) {
    const load = spec.loadouts.find((l) => l.id === lo)!;
    const slots = load.place.map((p) => {
      const h = spec.hardpoints.find((x) => x.id === p.hp)!;
      return { hp: p.hp, store: STORES[p.store], n0: p.n * pylonsOf(h, p), side: p.side };
    });
    const stores = buildStoreMeshes(kind, spec, slots, 1);
    const res = pitches.map((pitch) => {
      const lift = groundLift(kind, pitch, 1) ?? 0;
      const c = Math.cos(pitch);
      const sn = Math.sin(pitch);
      let low = Infinity;
      let at = '';
      for (const sm of stores) {
        if (!sm) continue;
        const meshes = [sm, ...sm.children.filter((o): o is THREE.InstancedMesh => (o as THREE.InstancedMesh).isInstancedMesh)];
        for (const mesh of meshes) {
          const pa = mesh.geometry.getAttribute('position');
          for (let i = 0; i < mesh.count; i++) {
            mesh.getMatrixAt(i, mt);
            for (let k = 0; k < pa.count; k++) {
              v.fromBufferAttribute(pa, k).applyMatrix4(mt);
              const h = lift + v.y * c + v.z * sn;
              if (h < low) {
                low = h;
                at = `${mesh === sm ? 'yük' : 'askı'} (${v.x.toFixed(2)}, ${v.y.toFixed(2)}, ${v.z.toFixed(2)})`;
              }
            }
          }
        }
      }
      return { low, at };
    });
    out.push({ lo, rest: Math.round(res[0].low * 1000) / 10, level: Math.round(res[1].low * 1000) / 10, at: res[0].low <= res[1].low ? res[0].at : res[1].at });
  }
  return out;
}
