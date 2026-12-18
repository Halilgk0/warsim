// Hava üssünün yer personeli (2026-12-11, erken erişim; 2026-12-18 kış kıyafetleri ve işler, uzak figürler, siviller): park
// eden uçakların yanında çalışanlar ve bekleyenler, işaretçi, hangar kapılarını kürekleyenler (kışın), apronda yürüyenler; kış
// panayırının ziyaretçileri (winterFair.ts). Model public/personel/personel.glb (tools/blender/personel.py): tek iskelette sekiz
// kıyafet ('tulum' yazlık iş tulumu; kışın 'kaban', 'parka', 'deri' pilot; panayırda dört sivil: 'sivil_a', 'sivil_b', 'kadin_a',
// 'kadin_b', paltolarının rengi figür başına) ve ele bağlı aletler (anahtar, kürek, iki işaret raketi, pano, alet çantası); her
// kıyafetin seyreltilmiş kopyası '<kıyafet>-lod'. Animasyonlar yuru, tasi, calis, bekle, isin, kurek, isaret, pano, paten, sohbet.
// Köşe rengi, ortam gölgesi pişmiş, Draco; kıyafet başına ~4–6 bin üçgen (uzak kopya ~0,8–1,2 bin), dosya ~535 KB. Yalnız Orta ve
// Yüksek kalitede, ilk gerekince yüklenir (açılışta inmez). Animasyon simülasyon zamanıyla akar (oyun duraklayınca durur). Figür
// +z'ye bakar, ayak tabanı y = 0.

import * as THREE from 'three';
import { gltf } from './models';
import { linkAtmosphere } from './atmosphere';

export type Outfit = 'tulum' | 'kaban' | 'parka' | 'deri' | 'sivil_a' | 'sivil_b' | 'kadin_a' | 'kadin_b';
/** Ele bağlı alet (ağ adının başı: 'p_raket' iki eli de kapsar). */
export type Tool = 'p_anahtar' | 'p_kurek' | 'p_raket' | 'p_pano' | 'p_canta';
export type CrewAnim = 'yuru' | 'tasi' | 'calis' | 'bekle' | 'isin' | 'kurek' | 'isaret' | 'pano' | 'paten' | 'sohbet';
/** Figürün isteğe bağlı ayarları: palto rengi (yalnız sivillerde etkili, sRGB) ve boy (çocuk ~0,62). */
export interface FigOpts { tint?: number; scale?: number }

interface CrewModel {
  scene: THREE.Object3D;
  clips: Map<string, THREE.AnimationClip>;
  /** Yüklenen ağların adları (uzak kopya ve alet ağlarını bulmak için). */
  names: string[];
}

let crew: CrewModel | null = null;
let cloneSkinned: ((o: THREE.Object3D) => THREE.Object3D) | null = null;
let loading = false;
let stamp = 0;

/** Kameranın konumu (gameRenderer her kare yazar): uzaktaki üslerin personeli gizlenir. */
export const crewCam = new THREE.Vector3(1e9, 1e9, 1e9);
/**
 * Görüş piramidi ve 1 m uzaktaki metrenin CSS pikseli (gameRenderer her kare yazar; video kaydında Infinity: hepsi iskeletli
 * çizilir ve her karede oynar).
 */
export const crewView = { frustum: new THREE.Frustum(), pxPerM: 1000 };
/** Grubun merkezinden bu uzaklıkta (m) ötede personel çizilmez (apron üssün merkezinden ~400 m). */
const CREW_FAR = 3000;
/** Ekranda bundan kısa (CSS px) figür çizilmez ve oynamaz. */
const HIDE_PX = 1.5;
/** Bundan uzun figür iskeletli çizilir (en çok MAX_SKIN, en büyük görünenler); kısası pişmiş duruşla, hepsi tek çizimde. */
const NEAR_PX = 50;
const MAX_SKIN = 12;
/** İskeletli figürün animasyonu bundan kısaysa üç karede bir ilerler. */
const SLOW_PX = 80;
/**
 * Uzak figürün animasyon başına pişmiş duruş sayısı: yürüyen ve kayanın bacakları oynasın, yerinde duranın bir iki duruşu yeter
 * (birkaç piksellik figürde fark edilmez; her duruş ekran kartında ~25 KB).
 */
const PROXY_FRAMES: Record<CrewAnim, number> = {
  yuru: 6, tasi: 6, paten: 6, isaret: 4, kurek: 4, calis: 2, isin: 2, sohbet: 2, pano: 1, bekle: 1,
};
const _p = new THREE.Vector3();
const _s = new THREE.Sphere();
const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _sc = new THREE.Vector3();
const _c = new THREE.Color();
const _Y = new THREE.Vector3(0, 1, 0);

/** Modeli iste (bir kez); yüklenince crewStamp artar, park yerleri yeniden kurulur. */
export function requestCrew(): void {
  if (crew || loading) return;
  loading = true;
  void (async () => {
    try {
      const [loader, su] = await Promise.all([gltf(), import('three/examples/jsm/utils/SkeletonUtils.js')]);
      const g = await loader.loadAsync(`${import.meta.env.BASE_URL}personel/personel.glb`);
      const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
      const names: string[] = [];
      g.scene.traverse((o) => {
        const m = o as THREE.Mesh;
        if (m.isMesh) {
          m.material = mat;
          // Figür küçük: sınır küresi iskeletle oynamaz, kırpılıp kaybolmasın (görüş denetimi CrewGroup'ta)
          m.frustumCulled = false;
          names.push(m.name);
        }
      });
      crew = { scene: g.scene, clips: new Map(g.animations.map((a) => [a.name, a])), names };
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

// --- Palto rengi ------------------------------------------------------------------------------------------------
// Sivil paltosunun köşeleri açık gri ve '_tint' 1: renk gölgelendiricide çarpılır (iskeletli figürde renk başına malzeme, uzak
// figürde örnek rengi). Personelin '_tint'i 0.

const TINT_PARS = 'attribute float _tint;';
const tintMats = new Map<number, THREE.MeshLambertMaterial>();

function tintMat(hex: number): THREE.MeshLambertMaterial {
  let m = tintMats.get(hex);
  if (m) return m;
  const col = new THREE.Color(hex);
  m = new THREE.MeshLambertMaterial({ vertexColors: true });
  m.onBeforeCompile = (sh) => {
    linkAtmosphere(sh);
    sh.uniforms.crewTint = { value: col };
    sh.vertexShader = sh.vertexShader
      .replace('#include <color_pars_vertex>', `#include <color_pars_vertex>\n${TINT_PARS}\nuniform vec3 crewTint;`)
      .replace('#include <color_vertex>', '#include <color_vertex>\nvColor.xyz *= mix( vec3( 1.0 ), crewTint, _tint );');
  };
  m.customProgramCacheKey = () => 'personel-boya';
  tintMats.set(hex, m);
  return m;
}

let proxyMat: THREE.MeshLambertMaterial | null = null;

/** Uzak figürlerin malzemesi: örnek rengi (palto) yalnız '_tint' köşelerine. */
function proxyMaterial(): THREE.MeshLambertMaterial {
  if (proxyMat) return proxyMat;
  const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  m.onBeforeCompile = (sh) => {
    linkAtmosphere(sh);
    sh.vertexShader = sh.vertexShader
      .replace('#include <color_pars_vertex>', `#include <color_pars_vertex>\n${TINT_PARS}`)
      .replace('#include <color_vertex>', /* glsl */ `
        vColor = vec3( 1.0 );
        vColor *= color;
        #ifdef USE_BATCHING_COLOR
          vColor *= mix( vec3( 1.0 ), getBatchingColor( getIndirectIndex( gl_DrawID ) ).xyz, _tint );
        #endif
      `);
  };
  m.customProgramCacheKey = () => 'personel-uzak';
  return (proxyMat = m);
}

// --- Pişmiş duruşlar ----------------------------------------------------------------------------------------------
// Uzak figürün ağı: iskelet işlemcide bir kez uygulanır (animasyonun PROXY_FRAMES duruşu), sonuç düz ağ. Bütün gruplar ortak
// kullanır; her grubun BatchedMesh'i yalnız kendi gerektirdiklerini kopyalar.

let baker: { root: THREE.Object3D; mx: THREE.AnimationMixer; meshes: Map<string, THREE.SkinnedMesh> } | null = null;
const poses = new Map<string, THREE.BufferGeometry[]>();

/** Ağın şu anki iskelet duruşu, figür kökünün ekseninde (kök dünyada birim konumda): konum, normal, renk, _tint. */
function skinPose(mesh: THREE.SkinnedMesh): THREE.BufferGeometry {
  const src = mesh.geometry;
  const pos = src.getAttribute('position');
  const nor = src.getAttribute('normal');
  const col = src.getAttribute('color');
  const tin = src.getAttribute('_tint');
  const si = src.getAttribute('skinIndex');
  const sw = src.getAttribute('skinWeight');
  const sk = mesh.skeleton;
  const bones = sk.bones.map((b, i) => new THREE.Matrix4().multiplyMatrices(b.matrixWorld, sk.boneInverses[i]).multiply(mesh.bindMatrix).elements);
  const n = pos.count;
  const P = new Float32Array(n * 3);
  const N = new Float32Array(n * 3);
  const C = new Float32Array(n * 3);
  const T = new Float32Array(n);
  const e = new Float64Array(16);
  for (let i = 0; i < n; i++) {
    e.fill(0);
    for (let k = 0; k < 4; k++) {
      const w = sw.getComponent(i, k);
      if (w === 0) continue;
      const b = bones[si.getComponent(i, k)];
      for (let j = 0; j < 16; j++) e[j] += w * b[j];
    }
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    P[i * 3] = e[0] * x + e[4] * y + e[8] * z + e[12];
    P[i * 3 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13];
    P[i * 3 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
    const a = nor.getX(i);
    const b = nor.getY(i);
    const c = nor.getZ(i);
    const nx = e[0] * a + e[4] * b + e[8] * c;
    const ny = e[1] * a + e[5] * b + e[9] * c;
    const nz = e[2] * a + e[6] * b + e[10] * c;
    const l = Math.hypot(nx, ny, nz) || 1;
    N[i * 3] = nx / l;
    N[i * 3 + 1] = ny / l;
    N[i * 3 + 2] = nz / l;
    C[i * 3] = col ? col.getX(i) : 1;
    C[i * 3 + 1] = col ? col.getY(i) : 1;
    C[i * 3 + 2] = col ? col.getZ(i) : 1;
    T[i] = tin ? tin.getX(i) : 0;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  g.setAttribute('color', new THREE.BufferAttribute(C, 3));
  g.setAttribute('_tint', new THREE.BufferAttribute(T, 1));
  g.setIndex(src.index);
  g.computeBoundingSphere();
  return g;
}

/** Ağın (ad) animasyondaki pişmiş duruşları (ilk istekte pişer, sonra ortak). */
function bakedPose(name: string, anim: CrewAnim): THREE.BufferGeometry[] {
  const key = `${name}|${anim}`;
  let list = poses.get(key);
  if (list) return list;
  if (!baker) {
    const root = cloneSkinned!(crew!.scene);
    const meshes = new Map<string, THREE.SkinnedMesh>();
    root.traverse((c) => {
      if ((c as THREE.SkinnedMesh).isSkinnedMesh) meshes.set(c.name, c as THREE.SkinnedMesh);
    });
    baker = { root, mx: new THREE.AnimationMixer(root), meshes };
  }
  const mesh = baker.meshes.get(name)!;
  const clip = crew!.clips.get(anim);
  const n = PROXY_FRAMES[anim];
  list = [];
  baker.mx.stopAllAction();
  const act = clip ? baker.mx.clipAction(clip).reset() : null;
  act?.play();
  for (let k = 0; k < n; k++) {
    // Duruşlar dilimlerin çeyreğinde (iki duruşlu çalışmada 0 ve yarı süre aynı duruşa düşüyordu)
    if (act && clip) act.time = ((k + 0.25) / n) * clip.duration;
    baker.mx.update(0);
    baker.root.updateMatrixWorld(true);
    list.push(skinPose(mesh));
  }
  poses.set(key, list);
  return list;
}

/** Uzak figürün ağları: kıyafetin seyreltilmiş kopyası (yoksa kendisi) ve aletleri. */
function proxyNames(outfit: Outfit, tools: Tool[]): string[] {
  const names = crew!.names;
  const out = [names.includes(`${outfit}-lod`) ? `${outfit}-lod` : outfit];
  for (const t of tools) for (const n of names) if (n.startsWith(t)) out.push(n);
  return out;
}

// --- Figürler -------------------------------------------------------------------------------------------------------

interface Skin { o: THREE.Object3D; mx: THREE.AnimationMixer; act: THREE.AnimationAction | null; dur: number }
/** Figür: yerel konum ve yön, animasyon saati, çizim kipi (0 gizli, 1 uzak, 2 iskeletli) ve iki görünüşü. */
interface Fig {
  outfit: Outfit;
  tools: Tool[];
  anim: CrewAnim;
  tint: number | null;
  scale: number;
  pos: THREE.Vector3;
  yaw: number;
  /** Animasyon saati (sn). */
  t: number;
  dur: number;
  mode: 0 | 1 | 2;
  skin: Skin | null;
  /** Uzak görünüşün örnekleri (ağ başına bir) ve ağ adları. */
  ids: number[];
  names: string[];
  frame: number;
  /** Yürüyen ya da kayan: uzak örneğin konumu her kare yazılır. */
  moving: boolean;
  n: number;
  px: number;
  vis: boolean;
}
interface Walker { f: Fig; a: THREE.Vector3; b: THREE.Vector3; t: number; dir: number; len: number; speed: number }
interface Circler { f: Fig; cx: number; cz: number; r: number; a: number; w: number }

/**
 * Bir üssün (ya da panayırın) personeli, grubun yerel ekseninde. Ekranda NEAR_PX'ten uzun en çok MAX_SKIN figür iskeletli
 * (animasyonlu kopya), öbürleri pişmiş duruşlarla tek BatchedMesh'te (tek çizim, kemik dokusu yok); ekran dışındaki ve HIDE_PX'ten
 * kısa olan çizilmez. Eskiden her figür iskeletliydi: her karede figür ve ağ başına kemik dokusu yükleniyordu, 32 figür telefon
 * benzetiminde 200 m'den bakarken bile kare başına +4–6 ms (2026-12-18 ölçümü).
 */
export class CrewGroup {
  readonly group = new THREE.Group();
  private figs: Fig[] = [];
  private walkers: Walker[] = [];
  private circlers: Circler[] = [];
  private batch: THREE.BatchedMesh | null = null;
  private geoIds = new Map<string, number>();
  private maxV = 0;
  private maxI = 0;
  private scores: number[] = [];

  /** Bütün figürleri kaldır (uzak görünüşün pişmiş ağları kalır: park yeri değişince yeniden yüklenmesin). */
  clear(): void {
    for (const f of this.figs) {
      if (f.skin) {
        f.skin.mx.stopAllAction();
        // Her kopyanın kendi iskeleti ve kemik dokusu var: bırakılmazsa park yeri her değiştiğinde ekran kartında birikir
        f.skin.o.traverse((o) => (o as THREE.SkinnedMesh).skeleton?.dispose());
        f.skin.o.removeFromParent();
      }
      if (this.batch) for (const id of f.ids) this.batch.deleteInstance(id);
    }
    this.figs = [];
    this.walkers = [];
    this.circlers = [];
  }

  /** Kaldırılırken: figürler ve uzak görünüşün ağı. */
  dispose(): void {
    this.clear();
    if (this.batch) {
      this.batch.dispose();
      this.batch.removeFromParent();
      this.batch = null;
    }
    this.geoIds.clear();
  }

  private fig(anim: CrewAnim, phase: number, outfit: Outfit, tools: Tool[], opts?: FigOpts): Fig | null {
    if (!crew) return null;
    const dur = crew.clips.get(anim)?.duration ?? 1;
    const f: Fig = {
      outfit, tools, anim, tint: opts?.tint ?? null, scale: opts?.scale ?? 1, pos: new THREE.Vector3(), yaw: 0,
      t: phase * dur, dur, mode: 0, skin: null, ids: [], names: proxyNames(outfit, tools), frame: -1, moving: false,
      n: this.figs.length, px: 0, vis: false,
    };
    this.figs.push(f);
    return f;
  }

  /** Yerinde çalışan, bekleyen ya da işaret veren; yaw: baktığı yön (radyan, +z'den). */
  add(x: number, y: number, z: number, yaw: number, anim: CrewAnim, outfit: Outfit, tools: Tool[] = [], phase = 0, opts?: FigOpts): void {
    const f = this.fig(anim, phase, outfit, tools, opts);
    if (!f) return;
    f.pos.set(x, y, z);
    f.yaw = yaw;
  }

  /** a ile b arasında gidip gelen (yürüyüş 1,4 m/sn; çanta taşıyan 1,2). */
  walker(a: THREE.Vector3, b: THREE.Vector3, outfit: Outfit, phase = 0, carry = false, opts?: FigOpts): void {
    const f = this.fig(carry ? 'tasi' : 'yuru', phase, outfit, carry ? ['p_canta'] : [], opts);
    if (!f) return;
    f.moving = true;
    f.pos.copy(a);
    this.walkers.push({ f, a: a.clone(), b: b.clone(), t: phase, dir: 1, len: a.distanceTo(b) || 1, speed: carry ? 1.2 : 1.4 });
  }

  /**
   * Çember üstünde kayan (buz pateni): merkez (cx, y, cz), yarıçap r, başlangıç açısı a (konum cx + r cos a, cz − r sin a; açı
   * +y çevresinde artar), açısal hız w (rad/sn).
   */
  circler(cx: number, y: number, cz: number, r: number, a: number, w: number, outfit: Outfit, anim: CrewAnim = 'paten', phase = 0, opts?: FigOpts): void {
    const f = this.fig(anim, phase, outfit, [], opts);
    if (!f) return;
    f.moving = true;
    f.pos.set(cx, y, cz);
    const c: Circler = { f, cx, cz, r, a, w };
    this.place(c);
    this.circlers.push(c);
  }

  private place(c: Circler): void {
    c.f.pos.x = c.cx + Math.cos(c.a) * c.r;
    c.f.pos.z = c.cz - Math.sin(c.a) * c.r;
    // Hız yönü: (−sin a, −cos a)·w
    const s = Math.sign(c.w) || 1;
    c.f.yaw = Math.atan2(-Math.sin(c.a) * s, -Math.cos(c.a) * s);
  }

  /** Kare başına: uzakta gizli ve durgun; yakında animasyon ve yürüyüş. at: grubun dünya konumu. */
  update(dt: number, at: THREE.Vector3): void {
    const near = crewCam.distanceToSquared(at) < CREW_FAR * CREW_FAR;
    this.group.visible = near;
    if (!near || !crew) return;
    if (dt > 0) this.move(dt);
    const all = !Number.isFinite(crewView.pxPerM);
    const gm = this.group.matrixWorld;
    // Görünürlük ve ekrandaki boy; iskelete aday olanlar (iskeletli olan %20 payla kalır: sınırda gidip gelmesin)
    let cand = 0;
    for (const f of this.figs) {
      if (dt > 0) f.t += dt;
      if (all) {
        f.vis = true;
        f.px = Infinity;
        continue;
      }
      _p.copy(f.pos).applyMatrix4(gm);
      _s.center.set(_p.x, _p.y + 0.95 * f.scale, _p.z);
      _s.radius = 1.6 * f.scale;
      f.px = (1.8 * f.scale * crewView.pxPerM) / Math.max(1, _p.distanceTo(crewCam));
      f.vis = f.px >= HIDE_PX && crewView.frustum.intersectsSphere(_s);
      if (f.vis && this.score(f) >= NEAR_PX) this.scores[cand++] = this.score(f);
    }
    // Aday çoksa en büyük görünen MAX_SKIN tanesi
    let cut = NEAR_PX;
    if (!all && cand > MAX_SKIN) {
      this.scores.length = cand;
      this.scores.sort((a, b) => b - a);
      cut = Math.max(NEAR_PX, this.scores[MAX_SKIN - 1]);
    }
    for (const f of this.figs) {
      let want: 0 | 1 | 2 = !f.vis ? 0 : all || this.score(f) >= cut ? 2 : 1;
      if (want === 2 && !f.skin) f.skin = this.makeSkin(f);
      if (want === 2 && !f.skin) want = 1;
      if (want !== f.mode) this.setMode(f, want);
      if (f.mode === 2) this.stepSkin(f, all);
      else if (f.mode === 1) this.stepProxy(f);
    }
  }

  private score(f: Fig): number {
    return f.mode === 2 ? f.px * 1.2 : f.px;
  }

  private setMode(f: Fig, mode: 0 | 1 | 2): void {
    const was = f.mode;
    f.mode = mode;
    if (f.skin) {
      const on = mode === 2;
      f.skin.o.visible = on;
      // Gizli figürün kemikleri sahne güncellemesinde gezilmez
      f.skin.o.matrixWorldAutoUpdate = on;
      if (on) this.poseSkin(f);
    }
    if (mode === 1) {
      if (!f.ids.length) this.makeProxy(f);
      f.frame = -1;
      this.stepProxy(f, true);
    }
    if ((was === 1 || mode === 1) && this.batch) for (const id of f.ids) this.batch.setVisibleAt(id, mode === 1);
  }

  /** İskeletli kopya (ilk yakınlaşmada): yalnız kıyafeti ve aleti kalır, ağları tek iskeleti paylaşır (karede tek kemik dokusu). */
  private makeSkin(f: Fig): Skin | null {
    if (!crew || !cloneSkinned) return null;
    const o = cloneSkinned(crew.scene);
    const keep: THREE.SkinnedMesh[] = [];
    const drop: THREE.Object3D[] = [];
    o.traverse((c) => {
      if (!(c as THREE.Mesh).isMesh) return;
      if (c.name === f.outfit || f.tools.some((t) => c.name.startsWith(t))) keep.push(c as THREE.SkinnedMesh);
      else drop.push(c);
    });
    for (const d of drop) d.removeFromParent();
    const sk = keep[0]?.skeleton;
    for (const m of keep) {
      if (sk && m.skeleton !== sk) m.bind(sk, m.bindMatrix);
      if (f.tint !== null && m.name === f.outfit) m.material = tintMat(f.tint);
    }
    const mx = new THREE.AnimationMixer(o);
    const clip = crew.clips.get(f.anim) ?? null;
    const act = clip ? mx.clipAction(clip) : null;
    act?.play();
    o.visible = false;
    o.matrixWorldAutoUpdate = false;
    o.scale.setScalar(f.scale);
    this.group.add(o);
    return { o, mx, act, dur: clip?.duration ?? 1 };
  }

  private poseSkin(f: Fig): void {
    const s = f.skin!;
    s.o.position.copy(f.pos);
    s.o.rotation.y = f.yaw;
    if (s.act) s.act.time = f.t % s.dur;
    s.mx.update(0);
  }

  private stepSkin(f: Fig, all: boolean): void {
    const s = f.skin;
    if (!s) return;
    if (f.moving) {
      s.o.position.copy(f.pos);
      s.o.rotation.y = f.yaw;
    }
    if (all || f.px >= SLOW_PX || ++f.n % 3 === 0) {
      if (s.act) s.act.time = f.t % s.dur;
      s.mx.update(0);
    }
  }

  /** Uzak görünüşün örnekleri: ağ başına bir (kıyafet ve aletler); paltonun rengi kıyafet örneğinin renginde. */
  private makeProxy(f: Fig): void {
    for (let i = 0; i < f.names.length; i++) {
      const geo = this.geoId(f.names[i], f.anim, 0);
      const b = this.batch!;
      if (b.instanceCount >= b.maxInstanceCount) b.setInstanceCount(b.maxInstanceCount * 2);
      const id = b.addInstance(geo);
      if (i === 0 && f.tint !== null) b.setColorAt(id, _c.set(f.tint));
      f.ids.push(id);
    }
  }

  private stepProxy(f: Fig, force = false): void {
    const b = this.batch;
    if (!b || !f.ids.length) return;
    const n = PROXY_FRAMES[f.anim];
    const k = n > 1 ? Math.floor(((f.t / f.dur) % 1) * n) % n : 0;
    if (k !== f.frame) {
      f.frame = k;
      for (let i = 0; i < f.ids.length; i++) b.setGeometryIdAt(f.ids[i], this.geoId(f.names[i], f.anim, k));
    }
    if (f.moving || force) {
      _m.compose(f.pos, _q.setFromAxisAngle(_Y, f.yaw), _sc.setScalar(f.scale));
      for (const id of f.ids) b.setMatrixAt(id, _m);
    }
  }

  /** Pişmiş duruşun bu gruptaki ağ kimliği (ilk istekte BatchedMesh'e eklenir; yer yetmezse büyütülür). */
  private geoId(name: string, anim: CrewAnim, k: number): number {
    const key = `${name}|${anim}|${k}`;
    let id = this.geoIds.get(key);
    if (id !== undefined) return id;
    const g = bakedPose(name, anim)[k];
    const nv = g.getAttribute('position').count;
    const ni = g.index!.count;
    let b = this.batch;
    if (!b) {
      this.maxV = Math.max(16384, nv * 4);
      this.maxI = Math.max(49152, ni * 4);
      b = this.batch = new THREE.BatchedMesh(Math.max(16, this.figs.length * 2), this.maxV, this.maxI, proxyMaterial());
      b.name = 'personel-uzak';
      b.sortObjects = false;
      // Örnekler kendi kürelerinden kırpılır; bütün ağın sınır küresi yürüyenlerle eskir
      b.frustumCulled = false;
      b.castShadow = true;
      this.group.add(b);
    } else if (b.unusedVertexCount < nv || b.unusedIndexCount < ni) {
      this.maxV = Math.max(this.maxV * 2, this.maxV + nv);
      this.maxI = Math.max(this.maxI * 2, this.maxI + ni);
      b.setGeometrySize(this.maxV, this.maxI);
    }
    id = b.addGeometry(g);
    this.geoIds.set(key, id);
    return id;
  }

  private move(dt: number): void {
    for (const w of this.walkers) {
      w.t += (w.dir * dt * w.speed) / w.len;
      if (w.t > 1 || w.t < 0) {
        w.dir = -w.dir;
        w.t = Math.min(1, Math.max(0, w.t));
      }
      const from = w.dir > 0 ? w.a : w.b;
      const to = w.dir > 0 ? w.b : w.a;
      w.f.pos.lerpVectors(w.a, w.b, w.t);
      w.f.yaw = Math.atan2(to.x - from.x, to.z - from.z);
    }
    for (const c of this.circlers) {
      c.a += c.w * dt;
      this.place(c);
    }
  }
}
