// Hava üssünün yer personeli (2026-12-11, erken erişim): park eden uçakların yanında çalışan ve bekleyen teknisyenler,
// apronda yürüyen biri. Model public/personel/personel.glb (tools/blender/personel.py: Blender'da kurulan iskeletli
// teknisyen; pürüzsüz gövde, kep, yaka, cepler, kemer; animasyonlar 'yuru', 'calis', 'bekle'; köşe rengi, ortam gölgesi
// pişmiş; ~3.900 üçgen, ~310 KB). Yalnız Orta ve Yüksek kalitede, ilk gerekince yüklenir (açılışta inmez). Kameradan CREW_FAR'dan uzakta
// gizlenir, animasyonu durur (1,8 m'lik figür orada bir pikselden küçük). Animasyon simülasyon zamanıyla akar (oyun
// duraklayınca durur). Figür +z'ye bakar, ayak tabanı y = 0.

import * as THREE from 'three';

let crew: { scene: THREE.Object3D; clips: Map<string, THREE.AnimationClip> } | null = null;
let cloneSkinned: ((o: THREE.Object3D) => THREE.Object3D) | null = null;
let loading = false;
let stamp = 0;

/** Kameranın konumu (gameRenderer her kare yazar): uzaktaki üslerin personeli gizlenir. */
export const crewCam = new THREE.Vector3(1e9, 1e9, 1e9);
/** Üssün merkezinden bu uzaklıkta (m) ötede personel çizilmez (apron merkezden ~400 m). */
const CREW_FAR = 3000;

/** Modeli iste (bir kez); yüklenince crewStamp artar, park yerleri yeniden kurulur. */
export function requestCrew(): void {
  if (crew || loading) return;
  loading = true;
  void (async () => {
    try {
      const [{ GLTFLoader }, su] = await Promise.all([
        import('three/examples/jsm/loaders/GLTFLoader.js'),
        import('three/examples/jsm/utils/SkeletonUtils.js'),
      ]);
      const gltf = await new GLTFLoader().loadAsync(`${import.meta.env.BASE_URL}personel/personel.glb`);
      const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
      gltf.scene.traverse((o) => {
        const m = o as THREE.Mesh;
        if (m.isMesh) {
          m.material = mat;
          // Figür küçük: sınır küresi iskeletle oynamaz, kırpılıp kaybolmasın
          m.frustumCulled = false;
        }
      });
      crew = { scene: gltf.scene, clips: new Map(gltf.animations.map((a) => [a.name, a])) };
      cloneSkinned = su.clone;
      stamp++;
    } catch (e) {
      // İnternetsiz ya da dosya yok: personelsiz devam (service worker bu klasörü saklamaz)
      console.warn('yer personeli yüklenemedi', e);
    }
  })();
}

/** Model yüklendikçe artar (park yerlerinin imzasına girer). */
export const crewStamp = (): number => stamp;
export const crewReady = (): boolean => crew !== null;

interface Walker { o: THREE.Object3D; a: THREE.Vector3; b: THREE.Vector3; t: number; dir: number; len: number }

/** Bir üssün personeli (üs grubunun yerel ekseninde). */
export class CrewGroup {
  readonly group = new THREE.Group();
  private mixers: THREE.AnimationMixer[] = [];
  private walkers: Walker[] = [];

  clear(): void {
    for (const m of this.mixers) m.stopAllAction();
    // Her kopyanın kendi iskeleti ve kemik dokusu var: bırakılmazsa park yeri her değiştiğinde ekran kartında birikir
    this.group.traverse((o) => (o as THREE.SkinnedMesh).skeleton?.dispose());
    this.group.clear();
    this.mixers = [];
    this.walkers = [];
  }

  private spawn(anim: string, phase: number): THREE.Object3D | null {
    if (!crew || !cloneSkinned) return null;
    const o = cloneSkinned(crew.scene);
    const mx = new THREE.AnimationMixer(o);
    const clip = crew.clips.get(anim) ?? crew.clips.values().next().value;
    if (clip) {
      const act = mx.clipAction(clip);
      act.time = phase * clip.duration;
      act.play();
    }
    mx.update(0);
    this.mixers.push(mx);
    this.group.add(o);
    return o;
  }

  /** Yerinde çalışan ya da bekleyen; yaw: baktığı yön (radyan, +z'den). */
  add(x: number, y: number, z: number, yaw: number, anim: 'calis' | 'bekle', phase = 0): void {
    const o = this.spawn(anim, phase);
    if (!o) return;
    o.position.set(x, y, z);
    o.rotation.y = yaw;
  }

  /** a ile b arasında gidip gelen (1,4 m/sn). */
  walker(a: THREE.Vector3, b: THREE.Vector3, phase = 0): void {
    const o = this.spawn('yuru', phase);
    if (!o) return;
    this.walkers.push({ o, a: a.clone(), b: b.clone(), t: phase, dir: 1, len: a.distanceTo(b) || 1 });
  }

  /** Kare başına: uzakta gizli ve durgun; yakında animasyon ve yürüyüş. at: üssün dünya konumu. */
  update(dt: number, at: THREE.Vector3): void {
    const near = crewCam.distanceToSquared(at) < CREW_FAR * CREW_FAR;
    this.group.visible = near;
    if (!near || dt <= 0) return;
    for (const m of this.mixers) m.update(dt);
    for (const w of this.walkers) {
      w.t += (w.dir * dt * 1.4) / w.len;
      if (w.t > 1 || w.t < 0) {
        w.dir = -w.dir;
        w.t = Math.min(1, Math.max(0, w.t));
      }
      const from = w.dir > 0 ? w.a : w.b;
      const to = w.dir > 0 ? w.b : w.a;
      w.o.position.lerpVectors(w.a, w.b, w.t);
      w.o.rotation.y = Math.atan2(to.x - from.x, to.z - from.z);
    }
  }
}
