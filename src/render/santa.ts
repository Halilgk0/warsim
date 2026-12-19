// Yılbaşı sürprizi (sim/santa.ts): Noel Baba'nın kızağı ve sekiz geyiği (2026-12-19; yalnız yerel, git'te `noel` dalı).
//
// Model Blender'da kurulur (tools/blender/noel.py 3. sürüm → public/noel): iskeletli ağ, pişmiş dokulu (boya; normal: kadife, ahşap
// damarı, oyma, kürk, kıl, post, deri; kapalılık, pürüz ve metal: altın, pirinç), ışıklar ayrı ışıksız ağda (fener camı ve alevi,
// korkuluk lambaları). Ekrandaki boyuna göre üç ayrıntı (aynı iskelet, geometri değişir): yakın ~635 bin üçgen, orta ~98 bin, uzak
// ~21 bin. Kızak ilk kez gelince orta ve uzak ayrıntı, dokular ve animasyonlar iner (~4,1 MB); yakın ayrıntı ayrı dosyada
// (noel_yakin.glb, ~2,5 MB), yalnız kızak ekranda büyüyünce (requestNear; telefonda neredeyse hiç). Kopya sahneye gölgelendiricileri
// ve gece göğü yansıması (PMREM) arka planda hazırlanınca girer (gameRenderer.ts warmSanta; ilk gelişte kare donmasın; telefon
// benzetiminde en uzun kare 2. sürümde ~460 ms idi). Düşük kalitede en çok orta ayrıntı ve ışık modeli Lambert.
// 'ucus' (1 sn döngü): geyikler havada dörtnala, kızak sallanır; 'el' (4 sn): Noel Baba sol eliyle el sallar,
// başını çevirir. İkisi birlikte oynar: el sallama yalnız sol kolu ve başı sürer, arada bir yeniden başlar.
//
// Gece seçilsin diye kendi ışıkları var (büyü; sahneye ışık eklenmez, yoksa bütün malzemeler yeniden derlenirdi): iki fenerin
// sıcak ışığı Noel Baba'yı, kızağın önünü ve öndeki geyikleri aydınlatır (titrer, uzaklıkla söner), kenarlarda ay ışığı süzmesi,
// boyada hafif kendi ışıması. Sabah solarken beyaza döner ve saydamlaşır. Kızağın ve geyiklerin arkasından dökülen sim tozu
// festiveFx.ts'te (gameRenderer.ts her kare çağırır; çıkış noktaları SPARKLE_POINTS).

import * as THREE from 'three';
import { modelDetail } from '../ui/settings';
import { linkAtmosphere } from './atmosphere';
import { bakedTexture, gltf } from './models';

/** El sallamanın kemikleri (uçuş döngüsü bunları sürmez). */
const WAVE_BONES = new Set(['n_kolL', 'n_onkolL', 'n_elL', 'n_bas']);

interface Maps {
  albedo: THREE.Texture;
  normal: THREE.Texture;
  /** Kapalılık (R), pürüz (G), metal (B). */
  orm: THREE.Texture;
}

interface Art {
  scene: THREE.Group;
  fly: THREE.AnimationClip;
  wave: THREE.AnimationClip;
  maps: Maps;
}

let art: Art | null = null;
let loading = false;
let failed = false;
let cloneSkinned: ((o: THREE.Object3D) => THREE.Object3D) | null = null;

/** Model yüklü mü; değilse yüklemeyi başlatır (bir kez; internetsizken ya da dosya yoksa kızak simgesiyle uçar). */
export function santaArtReady(): boolean {
  if (art) return true;
  if (loading || failed) return false;
  loading = true;
  void (async () => {
    try {
      const base = import.meta.env.BASE_URL;
      // Dokular ekran kartına gitmiş olarak döner (models.ts bakedTexture; telefonda yarı boy)
      const [loader, su, albedo, normal, orm] = await Promise.all([
        gltf(), import('three/examples/jsm/utils/SkeletonUtils.js'),
        bakedTexture('noel/noel_albedo.webp', true, true), bakedTexture('noel/noel_normal.webp', false, true),
        bakedTexture('noel/noel_orm.webp', false, true),
      ]);
      const g = await loader.loadAsync(`${base}noel/noel.glb`);
      const fly = g.animations.find((a) => a.name === 'ucus');
      const wave = g.animations.find((a) => a.name === 'el');
      if (!fly || !wave) throw new Error('noel.glb: animasyon eksik');
      const bone = (t: THREE.KeyframeTrack) => t.name.slice(0, t.name.lastIndexOf('.'));
      fly.tracks = fly.tracks.filter((t) => !WAVE_BONES.has(bone(t)));
      wave.tracks = wave.tracks.filter((t) => WAVE_BONES.has(bone(t)));
      art = { scene: g.scene, fly, wave, maps: { albedo, normal, orm } };
      cloneSkinned = su.clone;
    } catch (e) {
      failed = true;
      console.warn('Noel Baba modeli yüklenemedi', e);
    } finally {
      loading = false;
    }
  })();
  return false;
}

/** Yakın ayrıntının geometrisi (noel_yakin.glb; bütün kızaklar paylaşır). */
let near: THREE.BufferGeometry | null = null;
let nearLoading = false;
let nearFailed = false;

/**
 * Yakın ayrıntıyı indir (bir kez): yalnız kızak ekranda büyüyünce (Orta ve Yüksek kalite; telefonda neredeyse hiç). İki dosya aynı
 * iskeletten; ağın kemik sırası yine de adlarıyla ana iskelete eşlenir (sıra aynıysa dokunulmaz).
 */
function requestNear(bones: readonly THREE.Bone[]): void {
  if (near || nearLoading || nearFailed) return;
  nearLoading = true;
  void (async () => {
    try {
      const loader = await gltf();
      const g = await loader.loadAsync(`${import.meta.env.BASE_URL}noel/noel_yakin.glb`);
      const m = g.scene.getObjectByProperty('isSkinnedMesh', true) as THREE.SkinnedMesh | undefined;
      if (!m) throw new Error('noel_yakin.glb: ağ yok');
      const geo = m.geometry;
      const own = m.skeleton.bones.map((b) => b.name);
      if (own.some((n, k) => bones[k]?.name !== n)) {
        const idx = new Map(bones.map((b, k) => [b.name, k]));
        const map = own.map((n) => idx.get(n) ?? 0);
        const si = geo.getAttribute('skinIndex') as THREE.BufferAttribute;
        const a = si.array;
        for (let k = 0; k < a.length; k++) a[k] = map[a[k]];
        si.needsUpdate = true;
      }
      near = geo;
    } catch (e) {
      nearFailed = true;
      console.warn('Noel Baba yakın ayrıntısı yüklenemedi', e);
    } finally {
      nearLoading = false;
    }
  })();
}

/**
 * Sim tozunun çıkış noktaları (model ekseni, gerçek ölçek; noel.py yerleşimi): kızağın patenlerinin arka uçları ve yanları,
 * her geyik çiftinin toynakları. İlk dördü kızak (gameRenderer.ts tozun yarısını oradan döker).
 */
export const SPARKLE_POINTS: readonly THREE.Vector3[] = [
  new THREE.Vector3(0.62, -0.95, -7.0),
  new THREE.Vector3(-0.62, -0.95, -7.0),
  new THREE.Vector3(0.85, -0.45, -5.6),
  new THREE.Vector3(-0.85, -0.45, -5.6),
  ...[-1.7, 0.85, 3.4, 5.95].flatMap((z, k) => [1, -1].map((s) => new THREE.Vector3(s * 0.55, -0.85 + 0.18 * k, z))),
];

/** Model yarıçapı (m; kafile ~14,5 m): ekrandaki boyutu, seçim ve gölge için. */
export const SANTA_RADIUS = 8;

/** Fenerlerin alevi (model ekseni; noel.py lantern: kızağın önünde iki yanda). */
const LAMPS = [new THREE.Vector3(0.77, 0.56, -3.75), new THREE.Vector3(-0.77, 0.56, -3.75)];
/** Fener ışığının yarı sönme uzaklığı (m). */
const LAMP_REACH = 1.7;
/** Yakın ayrıntıya geçiş: kafilenin ekrandaki yarıçapı (CSS piksel; altında orta, gameRenderer LOD_PX altında uzak). */
const FULL_PX = 220;

let auraTex: THREE.Texture | null = null;

/** Hale dokusu: yumuşak beyaz-sıcak ışık (tek kez, 128 px). */
function auraTexture(): THREE.Texture {
  if (auraTex) return auraTex;
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)');
  gr.addColorStop(0.18, 'rgba(255,251,238,0.62)');
  gr.addColorStop(0.45, 'rgba(255,244,220,0.2)');
  gr.addColorStop(0.75, 'rgba(255,240,214,0.05)');
  gr.addColorStop(1, 'rgba(255,240,214,0)');
  g.fillStyle = gr;
  g.fillRect(0, 0, 128, 128);
  auraTex = new THREE.CanvasTexture(c);
  auraTex.colorSpace = THREE.SRGBColorSpace;
  return auraTex;
}

let envTex: THREE.Texture | null = null;

/**
 * Altının ve pirincin yansıttığı gece göğü (tek kez; eşdikdörtgen, 256×128): koyu mavi tepe, aydınlık ufuk, ay, karanlık yer.
 * three.js ilk çizimde yansıma haritasına çevirir (PMREM). Sahnenin kendi ortam haritası yok; bu yalnız kızağın malzemesinde.
 */
function nightSky(): THREE.Texture {
  if (envTex) return envTex;
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 128;
  const g = c.getContext('2d')!;
  const gr = g.createLinearGradient(0, 0, 0, 128);
  gr.addColorStop(0, '#26375c');
  gr.addColorStop(0.36, '#3d5280');
  gr.addColorStop(0.49, '#8c9bbd');
  gr.addColorStop(0.515, '#4a4438');
  gr.addColorStop(0.62, '#2a251d');
  gr.addColorStop(1, '#14110d');
  g.fillStyle = gr;
  g.fillRect(0, 0, 256, 128);
  // Ay ve çevresindeki hale; ufukta sıcak köy ışıkları
  const moon = (x: number, y: number, r: number, col: string) => {
    const m = g.createRadialGradient(x, y, 0, x, y, r);
    m.addColorStop(0, col);
    m.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = m;
    g.fillRect(x - r, y - r, r * 2, r * 2);
  };
  moon(70, 30, 26, 'rgba(200,215,255,0.5)');
  moon(70, 30, 6, 'rgba(255,255,255,1)');
  moon(190, 62, 34, 'rgba(255,190,120,0.28)');
  envTex = new THREE.CanvasTexture(c);
  envTex.mapping = THREE.EquirectangularReflectionMapping;
  envTex.colorSpace = THREE.SRGBColorSpace;
  return envTex;
}

/** Kızağın ve kafilenin halesi (toplamalı, sis ve derinlik yazmadan). */
function auraSprite(x: number, y: number, z: number, size: number): THREE.Sprite {
  const m = new THREE.SpriteMaterial({
    map: auraTexture(), color: 0xfff3dc, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0,
  });
  const sp = new THREE.Sprite(m);
  sp.position.set(x, y, z);
  sp.scale.setScalar(size);
  sp.userData.size = size;
  sp.frustumCulled = false;
  return sp;
}

type Uniforms = {
  santaGlow: THREE.IUniform<number>;
  santaWhite: THREE.IUniform<number>;
  /** Fenerlerin görüş uzayındaki yeri, ışık gücü ve sönme katsayısı (1 / (uzaklık ölçeği)²). */
  santaLamp: THREE.IUniform<THREE.Vector3[]>;
  santaLampI: THREE.IUniform<number>;
  santaLampK: THREE.IUniform<number>;
  /** Kenar süzmesi (ay ışığı). */
  santaRim: THREE.IUniform<number>;
};

/**
 * Büyü ışığı (toplam yayılan ışığa eklenir): iki fenerin sıcak ışığı (normal haritalı yüzey normaliyle; uzaklıkla söner), kenarlarda
 * soğuk süzme (yüzeyin düz normaliyle: kabartmalı normalle beyaz sakal ve saç cam gibi pırıl pırıl parlıyordu), boyanın hafif kendi
 * ışıması; solarken beyaza döner.
 */
function magic<T extends THREE.MeshLambertMaterial | THREE.MeshStandardMaterial>(m: T, u: Uniforms): T {
  m.onBeforeCompile = (sh) => {
    linkAtmosphere(sh as unknown as Parameters<typeof linkAtmosphere>[0]);
    Object.assign(sh.uniforms, u);
    sh.fragmentShader = sh.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>
uniform float santaGlow;
uniform float santaWhite;
uniform vec3 santaLamp[ 2 ];
uniform float santaLampI;
uniform float santaLampK;
uniform float santaRim;`,
      )
      .replace(
        '#include <emissivemap_fragment>',
        `#include <emissivemap_fragment>
  {
    vec3 sgP = - vViewPosition;
    float sgL = 0.0;
    for ( int i = 0; i < 2; i ++ ) {
      vec3 d = santaLamp[ i ] - sgP;
      float r2 = dot( d, d );
      sgL += max( dot( normal, d * inversesqrt( r2 ) ), 0.0 ) / ( 1.0 + r2 * santaLampK );
    }
    float sgRim = 1.0 - max( dot( nonPerturbedNormal, normalize( vViewPosition ) ), 0.0 );
    sgRim *= sgRim * sgRim;
    totalEmissiveRadiance += diffuseColor.rgb * ( santaGlow + santaLampI * sgL * vec3( 1.0, 0.7, 0.4 ) )
      + santaRim * sgRim * vec3( 0.5, 0.62, 0.95 ) * ( 0.3 + 0.7 * diffuseColor.rgb )
      + vec3( 1.0, 0.97, 0.9 ) * santaWhite;
  }`,
      );
  };
  m.customProgramCacheKey = () => 'santaMagic';
  return m;
}

const _p = new THREE.Vector3();
const _c = new THREE.Vector3();

/** Bir kızağın çizimi: iskeletli kopya, ayrıntı düzeyi, animasyon, büyü ışığı ve solma. */
export class SantaRig {
  readonly root = new THREE.Group();
  private mixer: THREE.AnimationMixer | null = null;
  private waveAct: THREE.AnimationAction | null = null;
  private nextWave = 2.5;
  /** Ana ağın üç geometrisi (yakın, orta, uzak; aynı deri). */
  private body: { mesh: THREE.SkinnedMesh; geos: THREE.BufferGeometry[] } | null = null;
  private level = 1;
  /** En yakın ayrıntı (Düşük kalitede orta). */
  private best = 0;
  /** Kafilenin son çizimdeki ekran yarıçapı (CSS piksel). */
  private px = 0;
  private mats: THREE.Material[] = [];
  private light: THREE.MeshBasicMaterial | null = null;
  private readonly u: Uniforms = {
    santaGlow: { value: 0.06 },
    santaWhite: { value: 0 },
    santaLamp: { value: [new THREE.Vector3(), new THREE.Vector3()] },
    santaLampI: { value: 0 },
    santaLampK: { value: 1 },
    santaRim: { value: 0 },
  };
  private t = Math.random() * 10;
  /** Kopya kuruldu, gölgelendiricileri derleniyor (sahneye henüz girmedi). */
  private warming = false;
  /** Kızak gitti (dispose): derleme sonradan biterse kopya sahneye girmez. */
  private gone = false;
  /** Hale: kızağın çevresinde ve kafilenin ortasında (model yüklenmeden de görünür). */
  private readonly auras = [auraSprite(0, -0.3, -5.3, 9), auraSprite(0, -0.5, 1.6, 12)];
  built = false;

  constructor() {
    this.root.add(...this.auras);
  }

  /**
   * Model yüklüyse kopyayı kurar (bir kez); kurulduysa true. warm verilirse kopya sahneye gölgelendiricileri arka planda derlendikten
   * sonra girer (gameRenderer.ts warmSanta): ilk gelişte derleme çizimi bekletmesin, o arada hale ve simge görünür.
   */
  build(warm?: (o: THREE.Object3D) => Promise<void>): boolean {
    if (this.built) return true;
    if (this.warming || !santaArtReady() || !art || !cloneSkinned) return false;
    const o = cloneSkinned(art.scene);
    const { albedo, normal, orm } = art.maps;
    const fine = modelDetail() > 0;
    this.best = fine ? 0 : 1;
    // Hepsi saydam çizilir (solarken derleme beklemesin); tam opakken görünüş aynı. Normal haritası Blender'ın teğet uzayında:
    // glTF'nin ters v'siyle three.js'in türev teğetinde y eksi (GLTFLoader da böyle yapar).
    const flipY = new THREE.Vector2(1, -1);
    const main = fine
      ? magic(new THREE.MeshStandardMaterial({
        map: albedo, normalMap: normal, normalScale: flipY, aoMap: orm, aoMapIntensity: 0.6, roughnessMap: orm, metalnessMap: orm,
        roughness: 1, metalness: 1, envMap: nightSky(), envMapIntensity: 1, transparent: true,
      }), this.u)
      : magic(new THREE.MeshLambertMaterial({ map: albedo, normalMap: normal, normalScale: flipY, aoMap: orm, aoMapIntensity: 0.6, transparent: true }), this.u);
    const light = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, color: new THREE.Color(1.6, 1.6, 1.6) });
    this.mats = [main, light];
    this.light = light;
    const byName = new Map<string, THREE.SkinnedMesh>();
    o.traverse((c) => {
      const m = c as THREE.SkinnedMesh;
      if (!m.isMesh) return;
      byName.set(m.name, m);
      m.material = m.name.startsWith('noel_isik') ? light : main;
    });
    // Seyrek ağ ayrı nesne olarak çizilmez: orta ayrıntının ağı kalır, geometrisi ekrandaki boyuna göre değişir (aynı deri). Yakın
    // ayrıntı ayrı dosyada (requestNear): inene dek yerinde orta.
    const full = byName.get('noel-orta');
    if (full) {
      const geos = [near ?? full.geometry, full.geometry, byName.get('noel-lod')?.geometry ?? full.geometry];
      byName.get('noel-lod')?.removeFromParent();
      this.body = { mesh: full, geos };
      full.geometry = geos[this.level];
      // Ekran boyu çizimde ölçülür (kamera burada belli); sonraki karede ayrıntı ona göre seçilir. Fener ışığı da görüş uzayına.
      full.onBeforeRender = (renderer, _s, camera) => this.measure(o, renderer, camera);
    }
    // Ağlar tek iskeleti paylaşır (kemik matrisleri karede bir kez). Sınır küresi baştan verilir: iskeletli ağın küresini three.js
    // her köşeyi kemiklerle dönüştürerek hesaplıyordu (yakın ağda yüz binlerce köşe); kanat çırpan bacaklar ve el için pay.
    const meshes = [...byName.values()].filter((m) => m.parent);
    const sk = meshes[0]?.skeleton;
    for (const m of meshes) {
      if (sk && m.skeleton !== sk) m.bind(sk, m.bindMatrix);
      const g = m.geometry;
      if (!g.boundingSphere) g.computeBoundingSphere();
      m.boundingSphere = g.boundingSphere!.clone();
      m.boundingSphere.radius += 1.5;
      m.frustumCulled = true;
    }
    this.mixer = new THREE.AnimationMixer(o);
    const fly = this.mixer.clipAction(art.fly);
    // Her kızak kendi evresinde
    fly.time = Math.random() * art.fly.duration;
    fly.play();
    this.waveAct = this.mixer.clipAction(art.wave);
    this.waveAct.setLoop(THREE.LoopOnce, 1);
    if (warm) {
      this.warming = true;
      void warm(o).catch(() => undefined).then(() => {
        this.warming = false;
        if (this.gone) return;
        this.root.add(o);
        this.built = true;
      });
      return false;
    }
    this.root.add(o);
    this.built = true;
    return true;
  }

  /** Çizimden hemen önce: kafilenin ekran yarıçapı ve fenerlerin görüş uzayındaki yeri. */
  private measure(o: THREE.Object3D, renderer: THREE.WebGLRenderer, camera: THREE.Camera): void {
    const cam = camera as THREE.PerspectiveCamera;
    const mw = o.matrixWorld;
    const s = mw.getMaxScaleOnAxis();
    for (let i = 0; i < 2; i++) this.u.santaLamp.value[i].copy(LAMPS[i]).applyMatrix4(mw).applyMatrix4(camera.matrixWorldInverse);
    this.u.santaLampK.value = 1 / (LAMP_REACH * s) ** 2;
    if (!cam.isPerspectiveCamera) return;
    const d = Math.max(1, _p.setFromMatrixPosition(mw).distanceTo(_c.setFromMatrixPosition(cam.matrixWorld)));
    this.px = (SANTA_RADIUS * s * renderer.domElement.clientHeight) / (2 * Math.tan((cam.fov * Math.PI) / 360) * d);
  }

  /**
   * Her kare: dt oyun saatiyle (duraklatınca geyikler durur), night 0 gündüz … 1 gece, fade 0 … 1 solma (sabah), lod seyrek
   * geometri (uzakta).
   */
  update(dt: number, night: number, fade: number, lod: boolean): void {
    if (!this.built) {
      this.glow(dt, night, fade);
      return;
    }
    this.nextWave -= dt;
    if (this.nextWave <= 0 && fade <= 0) {
      this.nextWave = 7 + Math.random() * 9;
      this.waveAct!.reset().play();
    }
    this.mixer!.update(dt);
    this.glow(dt, night, fade);
    // Fener alevi titrer (iki dalga; duraklatınca durur)
    const flick = 0.82 + 0.1 * Math.sin(this.t * 13.1) + 0.08 * Math.sin(this.t * 29.7 + 1.3);
    this.u.santaGlow.value = 0.04 + 0.12 * night + 0.5 * fade;
    this.u.santaWhite.value = 0.75 * fade * fade;
    this.u.santaLampI.value = (0.3 + 1.0 * night) * flick * (1 - fade);
    this.u.santaRim.value = (0.06 + 0.3 * night) * (1 - fade);
    this.light!.color.setScalar(1.35 + 0.35 * flick);
    const a = 1 - fade;
    for (const m of this.mats) m.opacity = a;
    const b = this.body;
    if (!b) return;
    let lv = lod ? 2 : this.level === 0 ? (this.px > FULL_PX / 1.15 ? 0 : 1) : this.px > FULL_PX ? 0 : 1;
    lv = Math.max(lv, this.best);
    // Yakın ayrıntı gerekmeden biraz önce iner; inene dek orta
    if (this.best === 0 && !lod && this.px > FULL_PX * 0.7) requestNear(b.mesh.skeleton.bones);
    if (lv === 0) {
      if (near) b.geos[0] = near;
      else lv = 1;
    }
    if (lv !== this.level) {
      this.level = lv;
      b.mesh.geometry = b.geos[lv];
    }
  }

  /**
   * Hale: gece hafifçe nabız atar; sabah solarken parlayıp genişler, sonra söner (sin eğrisi: solmanın ortasında en parlak).
   */
  private glow(dt: number, night: number, fade: number): void {
    this.t += dt;
    const pulse = 0.5 + 0.5 * Math.sin(this.t * 2.1);
    const base = (0.06 + 0.1 * night) * (0.8 + 0.2 * pulse);
    const bright = 0.75 * Math.sin(Math.PI * fade);
    const a = (base + bright) * (1 - fade * fade * fade);
    this.auras.forEach((sp, i) => {
      const m = sp.material;
      m.opacity = i === 0 ? a : a * 0.55;
      sp.scale.setScalar((sp.userData.size as number) * (1 + 1.3 * fade));
    });
  }

  /** Dokular ve gece göğü ortak (sonraki kızaklar da kullanır): yalnız malzemeler bırakılır. */
  dispose(): void {
    this.gone = true;
    this.mixer?.stopAllAction();
    for (const m of this.mats) m.dispose();
    for (const sp of this.auras) sp.material.dispose();
  }
}
