// Sergi hangarı (2026-12-27, kullanıcı: "özelleştirmede uçaklar boşlukta havada duruyor, kapalı bir hangarda durmalı; açılıştaki gibi ama
// orası olmasın"): özelleştirme penceresinin sahnesi. Aydınlık, kapalı bir salon: ahşap kemerler, boydan boya tepe penceresi, sürme kapı;
// uçak tekerlekleri üstünde, zemindeki pusula gülünün ortasında durur. Uçak kıpırdamaz, çevresinde kamera döner ve hep salonun içinde kalır.
//
// Salon Blender'da kurulur ve pişirilir (tools/blender/vitrin.py → public/vitrin). Ölçüleri gerçektir (66 × 67,5 m, mahya 20,6 m) ve hiçbir
// uçakta değişmez (kullanıcı, 12-28: "P-51, F-104'ten büyük duruyor, boyutları korumalıyız"): bütün avcılara aynı kamera, aynı uzaklıktan
// bakar, büyükler ekranda da büyük durur; yalnız bombardıman uçağında kamera geri çekilir, salonun içinde kalır. Yöntem açılış hangarıyla
// ortak (render/reveal.ts): pişmiş ışık, yansıma, gölge, son geçişler.

import * as THREE from 'three';
import { buildAircraftModel, gltf, groundLift, propU, type AircraftModel } from './models';
import { applyFestive, festU, festiveTick } from './festive';
import { archU } from './arch';
import { atmoU } from './atmosphere';
import { lampU, updateLamps } from './lamps';
import { Film, compactGeo, concreteTile, planar, plainTexture } from './reveal';
import { gearHeight, groundAngle } from '../sim/aircraft/flightModel';
import type { AircraftSpec } from '../sim/aircraft/specs';
import type { SkinDef } from '../skins';
import * as GL from './showroomShaders';

interface Room {
  geos: Map<string, THREE.BufferGeometry>;
  govde: THREE.Texture;
  zemin: THREE.Texture;
  /** Yüzeylerin ayrıntısı, kat kat (tuğla, tahta, çelik…) ve zeminin izleri. */
  yuzey: THREE.DataArrayTexture;
  iz: THREE.Texture;
  /** Kanal ölçekleri: gün, lamba, kemer dibi. */
  scale: [number, number, number];
  /** Uçağın çevresindeki eşya: açı (derece), kadraj dairesinden uzaklık (m). */
  kume: [number, number][];
}

let room: Promise<Room> | null = null;

/** Salonun dosyalarını indirip çöz (pencere açılınca). small: telefonda yarı boy dokular. */
export function loadRoom(small: boolean): Promise<Room> {
  room ??= fetchRoom(small).catch((e: unknown) => {
    room = null;
    throw e;
  });
  return room;
}

/** Pencere kapanınca bırakılır (oyunun belleği rahatlasın; yeniden açılınca tarayıcının önbelleğinden gelir). */
export function dropRoom(): void {
  void room?.then((h) => {
    for (const g of h.geos.values()) g.dispose();
    for (const t of [h.govde, h.zemin, h.yuzey, h.iz]) t.dispose();
  }, () => undefined);
  room = null;
}

/** Alt alta duran kare katlardan dizi doku: her kat kendi içinde yinelenir ve süzülür. */
async function layers(url: string): Promise<THREE.DataArrayTexture> {
  const img = new Image();
  img.src = url;
  await img.decode();
  const S = img.naturalWidth;
  const n = Math.round(img.naturalHeight / S);
  const c = document.createElement('canvas');
  c.width = S;
  c.height = S * n;
  const g = c.getContext('2d', { willReadFrequently: true })!;
  g.drawImage(img, 0, 0);
  const t = new THREE.DataArrayTexture(new Uint8Array(g.getImageData(0, 0, S, S * n).data.buffer), S, S, n);
  c.width = c.height = 1;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

async function fetchRoom(small: boolean): Promise<Room> {
  const base = `${import.meta.env.BASE_URL}vitrin/`;
  const k = small ? '-k' : '';
  const [glb, meta, govde, zemin, yuzey, iz] = await Promise.all([
    gltf().then((l) => l.loadAsync(`${base}vitrin.glb`)),
    fetch(`${base}vitrin.json`).then((r) => {
      if (!r.ok) throw new Error(`vitrin.json ${r.status}`);
      return r.json() as Promise<{ olcek: [number, number, number]; kume: [number, number][] }>;
    }),
    plainTexture(`${base}govde${k}.jpg`), plainTexture(`${base}zemin${k}.jpg`),
    layers(`${base}yuzey${k}.jpg`), plainTexture(`${base}iz${k}.jpg`),
  ]);
  iz.anisotropy = 8;
  const geos = new Map<string, THREE.BufferGeometry>();
  glb.scene.traverse((o) => {
    const m = o as THREE.Mesh;
    if (m.isMesh) geos.set(m.name || m.parent?.name || '', compactGeo(m.geometry));
  });
  return { geos, govde, zemin, yuzey, iz, scale: meta.olcek, kume: meta.kume };
}

// ---------------------------------------------------------------- salonun ölçüleri (vitrin.py, metre)

const HALF_W = 33;
const EAVE = 8.6;
const RISE = 12;
/** Kameranın salonda kalabileceği daire: duvarların ve atölyenin önünde. */
const REACH = 31;
/** Kadraj dairesi (m): bundan küçük her uçağa aynı kamera bakar (en uzun avcılar F-104 ve F8U buna sığar), büyüğünde kamera geri çekilir. */
const FIGHTER = 9.3;
const FIGHTER_AIM = 1.85;
/** Süs ışığı (kırmızı burun, fener) sayısı sabit: değişse gölgelendiriciler yeniden derlenirdi. */
const GLOWS = 4;
const AIR = 1;
/** Kameranın uzaklığı (kadraj dairesinin katı) ve kadrajın sahnede kapladığı pay. */
const DIST = 2.6;
const FILL = 0.92;
/** Kameranın ilk yeri: burnun sağ önü, uçaktan biraz yukarıda. */
const AZIMUTH = 0.66;
const ELEVATION = 0.2;
/** Yükselme açısının sınırları (radyan). */
const EL_MIN = 0.035;
const EL_MAX = 1.02;

/** Açılışta ve sürüklemede yükselme açısının oynayabileceği aralık (ui/turn.ts `tilt`). */
export const SHOW_TILT: readonly [number, number] = [EL_MIN - ELEVATION, EL_MAX - ELEVATION];

export class Showroom {
  readonly scene = new THREE.Scene();
  readonly camera = new THREE.PerspectiveCamera(36, 1, 0.3, 400);
  /** Süslerin ampulleri kıpırdıyor: pencere boştayken de (daha seyrek) çizilir. */
  lively = false;
  /** Uçağın yatay yarıçapı (m). */
  R = FIGHTER;
  /** Kadraj dairesi: avcılarda hep aynı. */
  private F = FIGHTER;

  private readonly film: Film;
  private readonly holder = new THREE.Group();
  private readonly hall = new THREE.Group();
  private readonly near: { o: THREE.Mesh; fade: { value: number }; blob: number }[] = [];
  private readonly hidden: THREE.Object3D[] = [];
  private readonly hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, 1);
  /** Tepe penceresi ve lambalar (gölge düşüren), yan pencereler, kemer dipleri. */
  private readonly top = new THREE.DirectionalLight(0xffffff, 1);
  private readonly left = new THREE.DirectionalLight(0xffffff, 0.4);
  private readonly right = new THREE.DirectionalLight(0xffffff, 0.4);
  private readonly glow: THREE.PointLight[] = [];
  private glowK: number[] = [];
  private model: AircraftModel | null = null;
  /** Kendinden ışıklı süs malzemeleri: gündüz parlamasınlar. */
  private readonly lit: { m: THREE.MeshPhongMaterial; k: number }[] = [];
  private readonly U;
  private readonly lampGain = new THREE.Vector3();
  private readonly footGain = new THREE.Vector3();
  private readonly shadowRT: THREE.WebGLRenderTarget;
  private readonly shadowCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 400);
  private readonly masks: { mat: THREE.MeshBasicMaterial; at: THREE.Vector3 }[];
  private shadowDirty = true;
  private readonly mirror: THREE.WebGLRenderTarget | null;
  private readonly mirrorCam = new THREE.PerspectiveCamera();
  private readonly size = new THREE.Vector2();
  /** Uçağın uç noktaları (kadraj): her yöne en uzak köşeler. */
  private readonly ends: THREE.Vector3[] = [];
  private aimY = 1;
  /** Kadrajın ölçüsü: yükselme açısı → gereken yarı genişlik ve yükseklik (uzaklığın oranı), kameranın durduğu yer. */
  private need: { h: number; v: number; d: number }[] = [];
  private night = 1;

  /** fine: 0 Düşük (yansıma ve öz gölge yok), 1 Orta, 2 Yüksek. */
  constructor(private readonly room: Room, private readonly fine: 0 | 1 | 2) {
    const s = this.scene;
    s.background = new THREE.Color(0x000000);
    this.film = new Film(fine ? 6 : 5);
    this.shadowRT = new THREE.WebGLRenderTarget(fine ? 512 : 256, fine ? 512 : 256, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
    this.mirror = fine ? new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }) : null;
    const U = {
      uDay: { value: new THREE.Vector3() },
      uLamp: { value: new THREE.Vector3() },
      uFoot: { value: new THREE.Vector3() },
      uDet: { value: room.yuzey },
      uIz: { value: room.iz },
      uNear: { value: new THREE.Vector2(1, 2) },
      uWallUp: { value: new THREE.Vector3() },
      uWallDn: { value: new THREE.Vector3() },
      uSkyRef: { value: new THREE.Vector3() },
      uLampRef: { value: new THREE.Vector3() },
      uNight: { value: 1 },
      uTile: { value: concreteTile(fine ? 512 : 256) },
      uBlob: { value: room.kume.map(() => new THREE.Vector3(0, 0, 1)) },
      uShadow: { value: this.shadowRT.texture },
      uShadowExt: { value: 14 },
      uMirror: { value: this.mirror?.texture ?? null },
      uMirrorM: { value: new THREE.Matrix4() },
    };
    this.U = U;
    const side = THREE.DoubleSide;
    const relief: Record<string, string> = fine ? { RELIEF: '' } : {};
    const vertex = new THREE.ShaderMaterial({ vertexShader: GL.ROOM_VS, fragmentShader: GL.ROOM_FS, uniforms: U, defines: { VERTEX_LIT: '', NEAR_FADE: '', ...relief }, side });
    const body = new THREE.ShaderMaterial({ vertexShader: GL.ROOM_VS, fragmentShader: GL.ROOM_FS, uniforms: { ...U, uMap: { value: room.govde } }, defines: relief, side });
    const floor = new THREE.ShaderMaterial({ vertexShader: GL.PLAIN_VS, fragmentShader: GL.GROUND_FS, uniforms: { ...U, uMap: { value: room.zemin } }, defines: this.mirror ? { MIRROR: '' } : {}, side });
    const glass = new THREE.ShaderMaterial({ vertexShader: GL.PLAIN_VS, fragmentShader: GL.GLASS_FS, uniforms: U, side });
    const gain = (v: THREE.Vector3) => new THREE.ShaderMaterial({ vertexShader: GL.PLAIN_VS, fragmentShader: GL.GLOW_FS, uniforms: { ...U, uGain: { value: v } }, defines: { NEAR_FADE: '' }, side });
    const put = (name: string, m: THREE.Material, to: THREE.Object3D = this.hall): THREE.Mesh => {
      const g = room.geos.get(name);
      if (!g) throw new Error(`vitrin.glb: ${name} yok`);
      const o = new THREE.Mesh(g, m);
      o.frustumCulled = to !== this.hall;
      to.add(o);
      return o;
    };
    put('govde', body);
    put('ince', vertex);
    // Somunlar, borular, radyatörler: Düşük'te yok, yansımada da çizilmez
    if (fine) this.hidden.push(put('ayrinti', vertex));
    put('cam', glass);
    put('lamba', gain(this.lampGain));
    put('dip', gain(this.footGain));
    this.hidden.push(put('zemin', floor));
    s.add(this.hall);
    room.kume.forEach((_, i) => {
      const fade = { value: 1 };
      const m = new THREE.ShaderMaterial({ vertexShader: GL.ROOM_VS, fragmentShader: GL.ROOM_FS, uniforms: { ...U, uFade: fade }, defines: { VERTEX_LIT: '', FADE: '', ...relief }, side });
      this.near.push({ o: put(`yakin${i}`, m, s), fade, blob: i === 1 ? 2.6 : 2 });
    });

    s.add(this.holder, this.hemi, this.top, this.top.target, this.left, this.right);
    for (let i = 0; i < GLOWS; i++) this.glow.push(new THREE.PointLight(0xffffff, 0, 3, 1.6));
    if (fine) {
      this.top.castShadow = true;
      this.top.shadow.mapSize.setScalar(fine > 1 ? 2048 : 1024);
      this.top.shadow.bias = -0.0005;
      this.top.shadow.normalBias = 0.02;
      this.top.shadow.radius = 5;
    }
    // Gölge izdüşümü: her tavan noktası kendi kanalına yazar (en küçük değer kalır)
    const mask = (r: number, g: number, b: number, a: number) => new THREE.MeshBasicMaterial({
      color: new THREE.Color(r, g, b), opacity: a, transparent: true, depthTest: false, depthWrite: false, side, toneMapped: false, fog: false,
      blending: THREE.CustomBlending, blendEquation: THREE.MinEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    });
    this.masks = [mask(0, 1, 1, 1), mask(1, 0, 1, 1), mask(1, 1, 0, 1), mask(1, 1, 1, 0)].map((mat) => ({ mat, at: new THREE.Vector3() }));
    this.shadowCam.up.set(0, 0, -1);
    this.shadowCam.layers.set(AIR);
  }

  // ---------------------------------------------------------------- uçak

  /** Uçağı görünümüyle pusula gülünün ortasına koy: burun ön duvara, kuyruk sürme kapıya. */
  show(spec: AircraftSpec, skin: SkinDef | null): void {
    if (this.model) this.holder.remove(this.model.root);
    const model = buildAircraftModel(spec.model, { gear: true });
    const view = skin ? applyFestive(model, spec.model, skin, true, 1) : null;
    this.lively = !!skin && !skin.paint;
    for (const p of model.props) p.rotation.z = 0.5;
    this.model = model;
    const root = model.root;
    root.rotation.order = 'YXZ';
    root.rotation.set(spec.tailDragger ? -(groundAngle(spec) * Math.PI) / 180 : 0, 0, 0);
    const ends = new THREE.Box3();
    for (const m of model.base) {
      m.geometry.computeBoundingBox();
      ends.union(m.geometry.boundingBox!);
    }
    root.position.set(0, groundLift(spec.model, -root.rotation.x, 1) ?? gearHeight(spec), -((ends.min.z + ends.max.z) / 2) * Math.cos(root.rotation.x));
    this.holder.add(root);

    this.lit.length = 0;
    const seen = new Set<THREE.Material>();
    root.traverse((o) => {
      o.frustumCulled = false;
      const m = o as THREE.Mesh;
      if (!m.isMesh || Array.isArray(m.material)) return;
      const mat = m.material as THREE.MeshPhongMaterial;
      if (!mat.transparent) {
        m.castShadow = m.receiveShadow = true;
        o.layers.enable(AIR);
      }
      if (!seen.has(mat) && mat.emissive && mat.emissive.getHex() && mat.customProgramCacheKey() !== 'festNose') this.lit.push({ m: mat, k: mat.emissiveIntensity });
      seen.add(mat);
    });
    this.measure();
    const spots = view?.glow ?? [];
    this.glowK = this.glow.map((l, i) => {
      const g = spots[i];
      if (g) {
        l.color.setHex(g.color);
        l.position.copy(g.p);
      }
      l.distance = Math.max(2.5, this.R * 0.45);
      root.add(l);
      return g ? g.k : 0;
    });
    this.arrange();
    this.shadowDirty = true;
  }

  /** Uçağın yatay yarıçapı ve kadrajda dikkate alınan uç noktaları (süsler dahil: kızak ve geyikler de sığsın). */
  private measure(): void {
    const root = this.model!.root;
    root.updateMatrixWorld(true);
    const v = new THREE.Vector3();
    const dirs: THREE.Vector3[] = [];
    for (let i = 0; i < 16; i++) for (const y of [-0.5, 0, 0.6]) dirs.push(new THREE.Vector3(Math.sin((i / 16) * Math.PI * 2), y, Math.cos((i / 16) * Math.PI * 2)).normalize());
    dirs.push(new THREE.Vector3(0, 1, 0));
    const best = dirs.map(() => ({ d: -Infinity, p: new THREE.Vector3() }));
    let r = 0;
    let top = 0;
    root.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh || (o as THREE.InstancedMesh).isInstancedMesh || !m.visible || Array.isArray(m.material) || m.material.transparent) return;
      const p = m.geometry.getAttribute('position') as THREE.BufferAttribute | undefined;
      if (!p) return;
      const step = Math.max(1, Math.floor(p.count / 2500));
      for (let i = 0; i < p.count; i += step) {
        v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld);
        r = Math.max(r, Math.hypot(v.x, v.z));
        top = Math.max(top, v.y);
        for (let k = 0; k < dirs.length; k++) {
          const d = v.dot(dirs[k]);
          if (d > best[k].d) {
            best[k].d = d;
            best[k].p.copy(v);
          }
        }
      }
    });
    this.R = r * 1.02;
    this.ends.length = 0;
    for (const b of best) if (b.d > -Infinity) this.ends.push(b.p);
    this.aimY = top * 0.42;
    // Avcıların hepsinde aynı kadraj: uçağın kendi uçları değil, ortak dairenin uçları sığar. Gerçek boylar ekranda da korunur
    this.F = Math.max(FIGHTER, this.R);
    if (this.R <= FIGHTER) {
      this.aimY = FIGHTER_AIM;
      this.ends.length = 0;
      for (let i = 0; i < 24; i++) {
        const a = (i / 24) * Math.PI * 2;
        for (const y of [0, 2.4]) this.ends.push(new THREE.Vector3(Math.sin(a) * FIGHTER, y, Math.cos(a) * FIGHTER));
      }
      this.ends.push(new THREE.Vector3(0, 5.2, 0));
    }
    // Uçağa hangi yandan bakılırsa bakılsın sığsın; çevresinde dönerken büyüyüp küçülmesin (yükselme açısı başına bir ölçü)
    const cam = new THREE.PerspectiveCamera();
    const q = new THREE.Vector3();
    this.need = [];
    for (let e = 0; e <= 5; e++) {
      const el = (EL_MAX * e) / 5;
      let h = 0;
      let u = 0;
      let d = 0;
      for (let a = 0; a < 24; a++) {
        d = this.place(cam, (a / 24) * Math.PI * 2, el, DIST * this.F);
        cam.updateMatrixWorld();
        for (const p of this.ends) {
          q.copy(p).applyMatrix4(cam.matrixWorldInverse);
          h = Math.max(h, Math.abs(q.x / q.z));
          u = Math.max(u, Math.abs(q.y / q.z));
        }
      }
      this.need.push({ h, v: u, d });
    }
  }

  /** Uçağın boyuna göre: çevredeki eşya, gölge noktaları ve ışıkların yeri (salon hep aynı). */
  private arrange(): void {
    const { R, U, room } = this;
    room.kume.forEach(([deg, m], i) => {
      const a = (deg * Math.PI) / 180;
      const d = this.F + m;
      this.near[i].o.position.set(Math.cos(a) * d, 0, -Math.sin(a) * d);
      U.uBlob.value[i].set(Math.cos(a) * d, -Math.sin(a) * d, this.near[i].blob);
    });
    const e = R * 2.1 + 2;
    U.uShadowExt.value = e;
    Object.assign(this.shadowCam, { left: -e, right: e, top: e, bottom: -e });
    this.shadowCam.position.set(0, 180, 0);
    this.shadowCam.lookAt(0, 0, 0);
    this.shadowCam.updateProjectionMatrix();
    const H = Math.max(2.1 * R, 13);
    this.masks[0].at.set(-0.75 * R, H * 0.95, -0.6 * R);
    this.masks[1].at.set(0.75 * R, H * 0.95, -0.5 * R);
    this.masks[2].at.set(0.1 * R, H, 0.95 * R);
    this.masks[3].at.set(0, H * 1.15, 0);
    // Tepe ışığı biraz önden ve soldan: gövdenin hacmi görünsün
    this.top.position.set(-0.55, 1.5, 0.75).multiplyScalar(R * 1.6);
    const d = this.top.position.length();
    const c = this.top.shadow.camera;
    c.left = c.bottom = -R * 1.12;
    c.right = c.top = R * 1.12;
    c.near = Math.max(0.5, d - R * 1.5);
    c.far = d + R * 1.5;
    c.updateProjectionMatrix();
    this.left.position.set(-1, 0.42, 0.15);
    this.right.position.set(1, 0.42, -0.15);
    this.camera.near = 0.4;
    this.camera.far = 140;
  }

  // ---------------------------------------------------------------- kadraj

  /** Kamerayı uçağın çevresine koy; uzaklık salonun içinde kalacak kadar kısalır. */
  private place(cam: THREE.PerspectiveCamera, az: number, el: number, dist: number): number {
    const x = Math.sin(az) * Math.cos(el);
    const z = Math.cos(az) * Math.cos(el);
    const y = Math.sin(el);
    // Yandaki duvara göre değil daireye göre: uçağın çevresinde dönerken uzaklık değişmesin
    const flat = Math.cos(el);
    const fits = (d: number): boolean => flat * d <= REACH && this.aimY + y * d < EAVE + RISE * Math.sqrt(1 - ((flat * d) / HALF_W) ** 2) - 2.2;
    let d = dist;
    for (let i = 0; i < 80 && !fits(d); i++) d *= 0.985;
    cam.position.set(x * d, this.aimY + y * d, z * d);
    cam.lookAt(0, this.aimY, 0);
    return d;
  }

  /** yaw: oyuncunun çevirdiği açı (uçak döner gibi), tilt: yükselme payı, zoom: yakınlık, ease: açılışta kameranın yaklaşması (0–1). */
  frame(w: number, h: number, yaw: number, tilt: number, zoom: number, ease = 1): void {
    const cam = this.camera;
    const el = Math.min(EL_MAX, Math.max(EL_MIN, ELEVATION + tilt));
    const near = Math.sqrt(zoom);
    const back = 1 - ease;
    const d = this.place(cam, AZIMUTH - yaw - 0.32 * back, el + 0.05 * back, (DIST * this.F) / near);
    const f = (el / EL_MAX) * 5;
    const i = Math.min(4, Math.floor(f));
    const t = f - i;
    const [a, b] = [this.need[i], this.need[i + 1]];
    const nh = a.h + (b.h - a.h) * t;
    const nv = a.v + (b.v - a.v) * t;
    const at = a.d + (b.d - a.d) * t;
    const aspect = w / h;
    const tan = (Math.max(nv, nh / aspect) / FILL) * (at / d) / zoom * (1 + 0.16 * back);
    cam.fov = (Math.atan(Math.min(1.3, tan)) * 360) / Math.PI;
    cam.aspect = aspect;
    cam.updateProjectionMatrix();
    this.clearView();
  }

  /** Kamera ile uçağın arasında kalan eşya silinir (yukarıdan bakınca uçağı örtmez, kalır). */
  private clearView(): void {
    const { x, y, z } = this.camera.position;
    const flat = Math.hypot(x, z);
    const far = this.camera.position.length();
    // Büyük uçakta kamera duvara yakın durur: orada yalnız burnunun dibindeki silinir, vinç rayı bütün kalır
    const near = far * (FIGHTER / this.F) ** 1.6;
    this.U.uNear.value.set(near * 0.34, near * 0.5);
    const { smoothstep } = THREE.MathUtils;
    this.near.forEach((n, i) => {
      const p = n.o.position;
      const front = (p.x * x + p.z * z) / (flat * this.F);
      // Uçağın yakın ucuna bakan çizginin eşyanın üstünden geçtiği yükseklik
      const over = (y * (Math.hypot(p.x, p.z) - this.F)) / Math.max(flat - this.F, 0.1);
      const f = 1 - smoothstep(front, 0.3, 0.62) * (1 - smoothstep(over, 2.6, 3.6));
      n.fade.value = f;
      n.o.visible = f > 0.01;
      this.U.uBlob.value[i].z = n.blob * Math.max(0.01, f);
    });
  }

  // ---------------------------------------------------------------- çizim

  /** Bütün gölgelendiriciler ilk kareden önce, arka planda derlenir; dokular ekran kartına gider. */
  async compile(r: THREE.WebGLRenderer): Promise<void> {
    for (const t of [this.room.govde, this.room.zemin, this.room.yuzey, this.room.iz, this.U.uTile.value]) r.initTexture(t);
    r.getDrawingBufferSize(this.size);
    r.setRenderTarget(this.film.compile(r, Math.max(2, Math.floor(this.size.x)), Math.max(2, Math.floor(this.size.y))));
    const done = r.compileAsync(this.scene, this.camera);
    r.setRenderTarget(null);
    await done.catch(() => undefined);
  }

  /** Işıkların o anki payı. night: 0 gündüz, 1 gece (arada yumuşak geçiş). */
  private lights(): void {
    const n = this.night;
    const d = 1 - n;
    const U = this.U;
    const [sd, sl, sf] = this.room.scale;
    // Gündüz tepe penceresi, gece lambalar ve kemer dipleri; ay ışığı yok denecek kadar
    const day = sd * (1.02 * d + 0.012 * n);
    U.uDay.value.set(day * (1 - 0.45 * n), day * (0.985 - 0.2 * n), day * (0.95 + 0.35 * n));
    const lamp = sl * (0.10 * d + 0.40 * n);
    U.uLamp.value.set(lamp, lamp * 0.875, lamp * 0.70);
    const foot = sf * (0.10 * d + 1.55 * n);
    U.uFoot.value.set(foot, foot * 0.70, foot * 0.40);
    U.uNight.value = n;
    U.uWallUp.value.set(0.40 * d + 0.075 * n, 0.385 * d + 0.057 * n, 0.35 * d + 0.040 * n);
    U.uWallDn.value.set(0.30 * d + 0.095 * n, 0.285 * d + 0.078 * n, 0.25 * d + 0.057 * n);
    U.uSkyRef.value.set(1.05 * d + 0.012 * n, 1.12 * d + 0.022 * n, 1.2 * d + 0.055 * n);
    const lr = 0.5 * d + 3.4 * n;
    U.uLampRef.value.set(lr, lr * 0.88, lr * 0.70);
    const lg = 1.5 * d + 6.5 * n;
    this.lampGain.set(lg, lg * 0.90, lg * 0.74);
    const fg = 0.7 * d + 5 * n;
    this.footGain.set(fg, fg * 0.76, fg * 0.48);

    this.hemi.color.setRGB(0.70 * d + 0.260 * n, 0.70 * d + 0.236 * n, 0.70 * d + 0.215 * n);
    this.hemi.groundColor.setRGB(0.54 * d + 0.245 * n, 0.52 * d + 0.210 * n, 0.475 * d + 0.168 * n);
    this.hemi.intensity = Math.PI * 0.5;
    this.top.color.setRGB(1, 0.985 * d + 0.925 * n, 0.955 * d + 0.82 * n);
    this.top.intensity = 1.5 * d + 1.45 * n;
    this.left.color.setRGB(1 * d + 1 * n, 1 * d + 0.74 * n, 1.02 * d + 0.46 * n);
    this.right.color.copy(this.left.color);
    this.left.intensity = 0.34 * d + 0.30 * n;
    this.right.intensity = 0.42 * d + 0.30 * n;
    this.glow.forEach((l, i) => (l.intensity = this.glowK[i] * (0.4 * d + 2.2 * n)));
    for (const x of this.lit) x.m.emissiveIntensity = x.k * (0.85 * d + 0.5 * n);
  }

  /** Tek kare. night: gece payı (0–1), t: saniye, viewH: çizim alanının CSS yüksekliği. */
  render(r: THREE.WebGLRenderer, night: number, t: number, viewH: number): void {
    this.night = night;
    this.lights();
    festiveTick(t);
    updateLamps(this.camera, viewH, t);
    r.getDrawingBufferSize(this.size);
    // Ortak değerler (ana sahne de okur): çizimden sonra geri konur
    const was = { night: archU.archNight.value, lit: festU.festLit.value, scaled: lampU.lampScaled.value, halo: lampU.lampHalo.value, nav: propU.navLit.value };
    const sky = (['atmoZenith', 'atmoHorizon', 'atmoGround', 'atmoSunColor'] as const).map((k) => [atmoU[k].value, atmoU[k].value.clone()] as const);
    const sun = atmoU.atmoSunDir.value.clone();
    archU.archNight.value = night;
    festU.festLit.value = night;
    propU.navLit.value = night;
    lampU.lampScaled.value = 1;
    lampU.lampHalo.value = 0.3;
    this.surroundings();
    const tone = r.toneMapping;
    r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.autoUpdate = false;
    r.shadowMap.needsUpdate = false;
    if (this.shadowDirty) this.castShadow(r);
    r.shadowMap.needsUpdate = this.shadowDirty;
    this.shadowDirty = false;
    if (this.mirror) this.reflect(r);
    this.film.render(r, this.scene, this.camera, 1);

    r.toneMapping = tone;
    r.shadowMap.autoUpdate = true;
    archU.archNight.value = was.night;
    festU.festLit.value = was.lit;
    propU.navLit.value = was.nav;
    lampU.lampScaled.value = was.scaled;
    lampU.lampHalo.value = was.halo;
    for (const [v, old] of sky) v.copy(old);
    atmoU.atmoSunDir.value.copy(sun);
    for (const x of this.lit) x.m.emissiveIntensity = x.k;
  }

  /** Uçağın boyası göğü değil salonu yansıtır: tepe penceresi, krem duvarlar, açık zemin. */
  private surroundings(): void {
    const n = this.night;
    const d = 1 - n;
    atmoU.atmoHorizon.value.setRGB(0.42 * d + 0.125 * n, 0.40 * d + 0.108 * n, 0.36 * d + 0.088 * n);
    atmoU.atmoZenith.value.setRGB(0.52 * d + 0.110 * n, 0.555 * d + 0.112 * n, 0.585 * d + 0.122 * n);
    atmoU.atmoGround.value.setRGB(0.34 * d + 0.130 * n, 0.325 * d + 0.112 * n, 0.29 * d + 0.090 * n);
    atmoU.atmoSunDir.value.set(-0.2, 1, 0.3).normalize();
    atmoU.atmoSunColor.value.setRGB(0.55 * d + 0.45 * n, 0.55 * d + 0.41 * n, 0.54 * d + 0.35 * n);
  }

  /** Uçağın zemindeki gölgesi: dört tavan noktasından düzleme izdüşüm, her biri ayrı kanalda (uçak ya da görünüm değişince bir kez). */
  private castShadow(r: THREE.WebGLRenderer): void {
    const s = this.scene;
    const bg = s.background;
    s.background = null;
    const clear = new THREE.Color();
    r.getClearColor(clear);
    const alpha = r.getClearAlpha();
    r.setClearColor(0xffffff, 1);
    r.setRenderTarget(this.shadowRT);
    r.clear();
    r.autoClear = false;
    this.holder.matrixAutoUpdate = false;
    this.masks.forEach((m, i) => {
      planar(m.at, this.holder.matrix);
      this.holder.matrixWorldNeedsUpdate = true;
      s.overrideMaterial = m.mat;
      this.shadowRT.texture.generateMipmaps = i === this.masks.length - 1;
      r.render(s, this.shadowCam);
    });
    s.overrideMaterial = null;
    s.background = bg;
    this.holder.matrix.identity();
    this.holder.matrixWorldNeedsUpdate = true;
    this.holder.matrixAutoUpdate = true;
    r.autoClear = true;
    r.setClearColor(clear, alpha);
    r.setRenderTarget(null);
  }

  /** Cilalı zemindeki yansıma: kameranın y = 0'a göre eşi, yarı çözünürlükte; bulanıklığı basamaklardan. */
  private reflect(r: THREE.WebGLRenderer): void {
    const rt = this.mirror!;
    const k = this.fine > 1 ? 0.5 : 0.4;
    const w = Math.max(2, Math.round(this.size.x * k));
    const h = Math.max(2, Math.round(this.size.y * k));
    if (rt.width !== w || rt.height !== h) rt.setSize(w, h);
    const c = this.camera;
    const v = this.mirrorCam;
    c.updateMatrixWorld();
    const dir = c.getWorldDirection(new THREE.Vector3());
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(c.quaternion);
    v.position.set(c.position.x, -c.position.y, c.position.z);
    v.up.set(up.x, -up.y, up.z);
    v.lookAt(v.position.x + dir.x, v.position.y - dir.y, v.position.z + dir.z);
    v.updateMatrixWorld();
    v.projectionMatrix.copy(c.projectionMatrix);
    v.projectionMatrix.elements[8] *= -1;
    v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    this.U.uMirrorM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    for (const o of this.hidden) o.visible = false;
    r.setRenderTarget(rt);
    r.render(this.scene, v);
    r.setRenderTarget(null);
    r.shadowMap.needsUpdate = false;
    for (const o of this.hidden) o.visible = true;
  }

  dispose(): void {
    this.film.dispose();
    this.shadowRT.dispose();
    this.mirror?.dispose();
    this.U.uTile.value.dispose();
  }
}
