// Yükleme ekranında hazırlık (gameRenderer.ts warm; 2026-12-13): gölgelendirici ilk kullanıldığı karede derlenirse oyun o an donar
// (bilgisayarda program başına 0,1–4 sn). Kamera yaklaşınca ya da ilk inşaatta kurulan ağların malzemeleri burada boş bir ağla
// sahnede bekler: hepsi yükleme ekranında derlenmeye başlar. Ekran yalnız o an çizilecekleri bekler (compileVisible), öbürleri
// arka planda biter.

import * as THREE from 'three';

/** Ağın derlemeyi değiştiren özellikleri: örnekli, örnek renkli, köşe rengi dört bileşenli (glb modelleri). */
type Kind = 'tek' | 'örnekli' | 'renkli' | 'renkli4';

/** Malzemeyi yükleme ekranında derletecek boş ağ (hiç çizilmez). */
export function warmMesh(mat: THREE.Material, kind: Kind): THREE.Mesh {
  const g = new THREE.BufferGeometry();
  if (kind === 'renkli4') g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(4), 4));
  let m: THREE.Mesh;
  if (kind === 'tek') m = new THREE.Mesh(g, mat);
  else {
    const i = new THREE.InstancedMesh(g, mat, 1);
    if (kind !== 'örnekli') i.setColorAt(0, new THREE.Color(1, 1, 1));
    m = i;
  }
  m.visible = false;
  m.name = 'hazırlık';
  return m;
}

/** Örnek sayısı ya da çizim aralığı sıfıra inen ağlar: skipEmpty'nin bakacağı liste. */
export function emptyable(roots: THREE.Object3D[]): THREE.Object3D[] {
  const out: THREE.Object3D[] = [];
  for (const r of roots) r.traverse((o) => { if ((o as THREE.Mesh).isMesh || (o as THREE.Line).isLine) out.push(o); });
  return out;
}

/**
 * O an boş olan ağlar bu karede çizilmez. three.js boş ağı da sıraya alır, malzemesini ve köşelerini kurardı: sakin bir karede
 * çizimlerin beşte biri boşunaydı. visible'a dokunmaz (ayarlar ve derleme onu kullanıyor), katmanı kapatır.
 */
export function skipEmpty(list: THREE.Object3D[]): void {
  for (const o of list) {
    const m = o as THREE.InstancedMesh;
    o.layers.mask = (m.isInstancedMesh ? m.count : m.geometry.drawRange.count) > 0 ? 1 : 0;
  }
}

const _px = new Uint8Array(4);

/**
 * Verilen iş ekran kartında bitince true; bağlantı koptuysa false. read: tek piksel okunarak beklenir (fenceSync PowerVR'ın bazı
 * sürücülerinde çöküyor).
 */
export async function gpuDone(gl: WebGL2RenderingContext, read = false): Promise<boolean> {
  if (read) {
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, _px);
    // Kopma olayı ve yükleme ekranı araya girebilsin
    await new Promise((k) => setTimeout(k, 0));
    return !gl.isContextLost();
  }
  const s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  gl.flush();
  const until = performance.now() + 15000;
  for (;;) {
    if (!s || gl.isContextLost()) return false;
    const r = gl.clientWaitSync(s, 0, 0);
    if (r === gl.ALREADY_SIGNALED || r === gl.CONDITION_SATISFIED || performance.now() > until) break;
    if (r === gl.WAIT_FAILED) return false;
    await new Promise((k) => setTimeout(k, 1));
  }
  gl.deleteSync(s);
  return true;
}

/**
 * Gölgelendirici hata denetimi yalnız geliştirmede ve ?glsl ile: three.js her gölgelendiricinin ilk kullanımında ekran kartından derleme
 * günlüklerini ister, oyun o sırada bekler (telefonda gölgelendirici başına ~10 ms; 2027-01-01 ölçümü).
 */
export function quietShaders<R extends THREE.WebGLRenderer>(r: R): R {
  r.debug.checkShaderErrors = import.meta.env.DEV || /[?&]glsl/.test(location.search);
  return r;
}

type Program = { isReady(): boolean };
const _frustum = new THREE.Frustum();
const _m = new THREE.Matrix4();

/** Derleme başlatmanın bir dilimi (ms): arada sayfa çizilir, dokunuşlar işlenir. */
const SLICE = 8;
/** Bekleyen iş varsa sırayı ona ver (iç içe setTimeout her seferinde en az 4 ms bekletir). */
const yieldNow = (): Promise<void> => new Promise((r) => {
  const c = new MessageChannel();
  c.port1.onmessage = () => r();
  c.port2.postMessage(0);
});

/** Ağların gölgelendiricilerini dilim dilim derlemeye başla; each: her ağdan sonra. Işıklar sahneden okunur. */
async function compileList(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, list: THREE.Mesh[], each?: (q: THREE.Mesh) => void, stop?: () => boolean): Promise<void> {
  for (let i = 0; i < list.length && !stop?.();) {
    const until = performance.now() + SLICE;
    const some = {
      traverse(cb: (o: THREE.Object3D) => void): void {
        do {
          cb(list[i]);
          each?.(list[i]);
        } while (++i < list.length && performance.now() < until);
      },
      traverseVisible(): void { /* ışıklar sahneden */ },
    };
    renderer.compile(some as unknown as THREE.Object3D, camera, scene);
    if (i < list.length) await yieldNow();
  }
}

const drawn = (o: THREE.Object3D): o is THREE.Mesh => {
  const q = o as THREE.Mesh & { isPoints?: boolean; isLine?: boolean; isSprite?: boolean };
  return !!(q.isMesh || q.isPoints || q.isLine || q.isSprite) && !!q.material;
};

/** Sahnedeki her ağın (görünmeyenler dahil) gölgelendiricilerini derlemeye başla; bitmeleri beklenmez. */
export function compileAll(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, stop?: () => boolean): Promise<void> {
  const list: THREE.Mesh[] = [];
  scene.traverse((o) => { if (drawn(o)) list.push(o); });
  return compileList(renderer, scene, camera, list, undefined, stop);
}

/**
 * Şimdi çizilecek ağların (görünen ve kameranın görüşündeki) gölgelendiricilerini derlemeye başla; hepsi hazır olunca biter.
 * three.js'in compileAsync'i görünmeyenleri de bekler: ana menü, orada hiç çizilmeyen yapı gölgelendiricisini 3–4 sn bekliyordu.
 * stop: true dönünce beklemeyi bırakır (derleme arka planda sürer).
 */
export async function compileVisible(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, stop?: () => boolean): Promise<void> {
  scene.updateMatrixWorld();
  camera.updateMatrixWorld();
  _frustum.setFromProjectionMatrix(_m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  const list: THREE.Mesh[] = [];
  scene.traverseVisible((o) => { if (drawn(o) && (!o.frustumCulled || _frustum.intersectsObject(o))) list.push(o); });
  const need = new Set<Program>();
  await compileList(renderer, scene, camera, list, (q) => {
    for (const m of Array.isArray(q.material) ? q.material : [q.material]) {
      const p = renderer.properties.get(m) as { currentProgram?: Program; programs?: Map<string, Program> };
      if (p.currentProgram) need.add(p.currentProgram);
      // İki yüzlü saydam malzeme iki geçişte çizilir (arka, ön): ikisi de gerekli
      if (m.transparent && m.side === THREE.DoubleSide && !m.forceSinglePass) p.programs?.forEach((v) => need.add(v));
    }
  }, stop);
  await new Promise<void>((done) => {
    const until = performance.now() + 60000;
    const poll = (): void => {
      for (const p of need) if (p.isReady()) need.delete(p);
      if (!need.size || performance.now() > until || stop?.()) done();
      else setTimeout(poll, 15);
    };
    poll();
  });
}

/**
 * Gölge haritasının kendi gölgelendiricileri (tek, örnekli ve renkli örnekli ağ): boş bir sahnede küçük üçgenler çizilir (three.js
 * bunları compile ile derlemez). Üçgenler ışığın görüş alanında, kameranınkinin dışında: yalnız gölge geçişinde çizilirler.
 */
export function warmShadowDepth(renderer: THREE.WebGLRenderer): void {
  const scene = new THREE.Scene();
  const sun = new THREE.DirectionalLight();
  sun.position.set(0, 10, 0);
  sun.shadow.mapSize.set(16, 16);
  // Derlenen sürüm sahnedeki ışıkların sayısına bağlı: oyundakiyle aynı
  scene.add(sun, new THREE.HemisphereLight());
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 0, 0, 1]), 3));
  const mat = new THREE.MeshBasicMaterial();
  for (let k = 0; k < 3; k++) {
    const m = k ? new THREE.InstancedMesh(g, mat, 1) : new THREE.Mesh(g, mat);
    if (k) (m as THREE.InstancedMesh).setMatrixAt(0, new THREE.Matrix4());
    if (k === 2) (m as THREE.InstancedMesh).setColorAt(0, new THREE.Color());
    m.castShadow = true;
    scene.add(m);
  }
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 1);
  camera.position.z = -100;
  const target = new THREE.WebGLRenderTarget(1, 1);
  const was = renderer.getRenderTarget();
  const { needsUpdate } = renderer.shadowMap;
  renderer.setRenderTarget(target);
  // Gölge geçişi bir önceki karenin ışık sayılarıyla derler: ışıklar (1), gölgenin açıldığı kare (2), sonrakiler (3)
  for (let k = 0; k < 3; k++) {
    sun.castShadow = k > 0;
    renderer.shadowMap.needsUpdate = true;
    renderer.render(scene, camera);
  }
  renderer.setRenderTarget(was);
  renderer.shadowMap.needsUpdate = needsUpdate;
  target.dispose();
  sun.dispose();
  g.dispose();
  mat.dispose();
}
