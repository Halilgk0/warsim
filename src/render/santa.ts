// Yılbaşı sürprizi (sim/santa.ts): Noel Baba'nın kızağı ve sekiz geyiği (2026-12-19; yalnız yerel, git'te `noel` dalı).
//
// Model Blender'da kurulur (tools/blender/noel.py → public/noel/noel.glb, ~0,9 MB; kızak ilk kez gelince iner): iskeletli tek ağ
// (boya, ışık ve kapalılık köşe renginde), altın parçalar ayrı ağda (parlak), ışıklar ışıksız ağda (fener, yıldız, öndeki geyiğin
// burnu). Uzakta seyrek ağlar (aynı iskelet; geometri değişir). 'ucus' (1 sn döngü): geyikler havada dörtnala, kızak sallanır;
// 'el' (4 sn): Noel Baba sol eliyle el sallar, başını çevirir. İkisi birlikte oynar: el sallama yalnız sol kolu ve başı sürer,
// arada bir yeniden başlar.
//
// Gece seçilsin diye boya hafifçe kendi ışığıyla parlar (büyü). Sabah solarken beyaza döner ve saydamlaşır. Kızağın ve geyiklerin
// arkasından dökülen sim tozu festiveFx.ts'te (gameRenderer.ts her kare çağırır; çıkış noktaları SPARKLE_POINTS).

import * as THREE from 'three';
import { linkAtmosphere } from './atmosphere';
import { gltf } from './models';

/** El sallamanın kemikleri (uçuş döngüsü bunları sürmez). */
const WAVE_BONES = new Set(['n_kolL', 'n_onkolL', 'n_elL', 'n_bas']);

interface Art {
  scene: THREE.Group;
  fly: THREE.AnimationClip;
  wave: THREE.AnimationClip;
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
      const [loader, su] = await Promise.all([gltf(), import('three/examples/jsm/utils/SkeletonUtils.js')]);
      const g = await loader.loadAsync(`${import.meta.env.BASE_URL}noel/noel.glb`);
      const fly = g.animations.find((a) => a.name === 'ucus');
      const wave = g.animations.find((a) => a.name === 'el');
      if (!fly || !wave) throw new Error('noel.glb: animasyon eksik');
      const bone = (t: THREE.KeyframeTrack) => t.name.slice(0, t.name.lastIndexOf('.'));
      fly.tracks = fly.tracks.filter((t) => !WAVE_BONES.has(bone(t)));
      wave.tracks = wave.tracks.filter((t) => WAVE_BONES.has(bone(t)));
      art = { scene: g.scene, fly, wave };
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

type Uniforms = { santaGlow: THREE.IUniform<number>; santaWhite: THREE.IUniform<number> };

/** Boyaya büyü ışığı: gece seçilsin, solarken beyaza dönsün (toplam yayılan ışığa eklenir). */
function magic<T extends THREE.MeshLambertMaterial | THREE.MeshPhongMaterial>(m: T, u: Uniforms): T {
  m.onBeforeCompile = (sh) => {
    linkAtmosphere(sh as unknown as Parameters<typeof linkAtmosphere>[0]);
    Object.assign(sh.uniforms, u);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float santaGlow;\nuniform float santaWhite;')
      .replace(
        '#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\n  totalEmissiveRadiance += diffuseColor.rgb * santaGlow + vec3( 1.0, 0.97, 0.9 ) * santaWhite;',
      );
  };
  m.customProgramCacheKey = () => 'santaMagic';
  return m;
}

/** Bir kızağın çizimi: iskeletli kopya, animasyon, büyü ışığı ve solma. */
export class SantaRig {
  readonly root = new THREE.Group();
  private mixer: THREE.AnimationMixer | null = null;
  private waveAct: THREE.AnimationAction | null = null;
  private nextWave = 2.5;
  private lods: { mesh: THREE.Mesh; full: THREE.BufferGeometry; lod: THREE.BufferGeometry }[] = [];
  private mats: THREE.Material[] = [];
  private readonly u: Uniforms = { santaGlow: { value: 0.08 }, santaWhite: { value: 0 } };
  private lodOn = false;
  private t = Math.random() * 10;
  /** Hale: kızağın çevresinde ve kafilenin ortasında (model yüklenmeden de görünür). */
  private readonly auras = [auraSprite(0, -0.3, -5.3, 9), auraSprite(0, -0.5, 1.6, 12)];
  built = false;

  constructor() {
    this.root.add(...this.auras);
  }

  /** Model yüklüyse kopyayı kurar (bir kez); kurulduysa true. */
  build(): boolean {
    if (this.built) return true;
    if (!santaArtReady() || !art || !cloneSkinned) return false;
    const o = cloneSkinned(art.scene);
    // Hepsi saydam çizilir (solarken derleme beklemesin); tam opakken görünüş aynı
    const main = magic(new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true }), this.u);
    const gold = magic(new THREE.MeshPhongMaterial({ vertexColors: true, transparent: true, specular: 0xffe2a8, shininess: 70 }), this.u);
    const light = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, color: new THREE.Color(1.6, 1.6, 1.6) });
    this.mats = [main, gold, light];
    const byName = new Map<string, THREE.SkinnedMesh>();
    o.traverse((c) => {
      const m = c as THREE.SkinnedMesh;
      if (!m.isMesh) return;
      // İskelet modeli sınır küresinin dışına taşırabilir: kırpılıp kaybolmasın (tek nesne)
      m.frustumCulled = false;
      byName.set(m.name, m);
      m.material = m.name.startsWith('noel_altin') ? gold : m.name.startsWith('noel_isik') ? light : main;
    });
    // Seyrek ağlar ayrı nesne olarak çizilmez: uzakta ana ağın geometrisi onlarınkiyle değişir (aynı deri)
    for (const [n, ln] of [['noel', 'noel-lod'], ['noel_altin', 'noel_altin-lod']] as const) {
      const full = byName.get(n);
      const lod = byName.get(ln);
      if (!full || !lod) continue;
      this.lods.push({ mesh: full, full: full.geometry, lod: lod.geometry });
      lod.removeFromParent();
    }
    // Ağlar tek iskeleti paylaşır (kemik matrisleri karede bir kez)
    const meshes = [...byName.values()].filter((m) => m.parent);
    const sk = meshes[0]?.skeleton;
    for (const m of meshes) if (sk && m.skeleton !== sk) m.bind(sk, m.bindMatrix);
    this.mixer = new THREE.AnimationMixer(o);
    const fly = this.mixer.clipAction(art.fly);
    // Her kızak kendi evresinde
    fly.time = Math.random() * art.fly.duration;
    fly.play();
    this.waveAct = this.mixer.clipAction(art.wave);
    this.waveAct.setLoop(THREE.LoopOnce, 1);
    this.root.add(o);
    this.built = true;
    return true;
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
    this.u.santaGlow.value = 0.06 + 0.22 * night + 0.5 * fade;
    this.u.santaWhite.value = 0.75 * fade * fade;
    const a = 1 - fade;
    for (const m of this.mats) m.opacity = a;
    if (lod !== this.lodOn) {
      this.lodOn = lod;
      for (const l of this.lods) l.mesh.geometry = lod ? l.lod : l.full;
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

  dispose(): void {
    this.mixer?.stopAllAction();
    for (const m of this.mats) m.dispose();
    for (const sp of this.auras) sp.material.dispose();
  }
}
