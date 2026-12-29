// Görsel efektler: duman, toz ve ateş parçacıkları (kameraya dönük yumuşak dokulu kareler, iki InstancedMesh), kalın
// iz mermileri (InstancedMesh) ve roketler.
//
// Parçacıklar iki katmanda:
//   - duman, toz, flak: ışıkla gölgelenir (güneşe bakan yanı aydınlık, gece kararır), içinden ışık geçer;
//   - ateş ve parlama: ışıktan etkilenmez; renk ömür boyunca sıcak çekirdekten kora geçer. Karışım parçacık başına:
//     alev normal karışır, parlama ışık gibi eklenir (aynı çizim çağrısında).
// Kare dokunun köşe normalleri küre gibi dışa açılır: duman topu düz bir kart gibi değil, güneşe bakan yanı aydınlık
// görünür. Yere yakın kareler zemine gömülüp düz kesik vermesin diye biraz kameraya doğru çekilir; kamera dumanın
// içine girince parçacık söner (ekranı kaplayan saydam kareler telefonda pahalı). Duman rüzgârla sürüklenir.
//
// Gerçekçilik (2026-11-21):
// - Duman izi mesafeyle atılır (`trail`): kaynağın son bıraktığı yerden bu yere eşit aralıkla, topaklar üst üste biner,
//   kesintisiz şerit olur. Eskiden saniyede 10 topak atılıyordu: 100 m/sn'de 10 m arayla boncuk dizisi gibiydi. Aralık
//   topak boyuyla orantılı: uzaktan bakışta (büyük topak) seyrek, toplam sayı aynı sınırda.
// - Parçacık hız ya da verilen yön doğrultusunda uzayabilir (`stretch`): alev dili rüzgârla geriye uzanır, kıvılcım çizgi.
// - Renk saniyeyle soğuyabilir (`cool`): ateşin aydınlattığı kahverengi duman bir saniyede griye döner.
// - Yanan alev beyaz çekirdekten turuncuya, kora; arkasındaki dumanın içinde soluk turuncu parıltı.
// - Havada infilak evreli: flaş, ateş topu, kıvılcım çizgileri, ateşin aydınlattığı ve yarım dakika asılı kalan bulut.
// - Flak bulutu 20 sn'ye kadar asılı kalır, yavaş genişler, rüzgârla kayar ("flak dolu gök").
// - Düşen uçak yerde 30–60 sn yanar: dipte alev, rüzgârla yatan duman sütunu (`burns`).
// - Kalıcılık kaliteye bağlı (`persist`): Düşükte bulutlar ve yangınlar kısa sürer, parçacık sınırı yeni efekte yer bıraksın.
//
// Patlama ve duman (2026-12-11, kullanıcı: "dumanlar, patlamalar toz bulutu gibi görünüyor"): yer patlamasının parçacıklarının
// çoğu toz rengiydi, duman 5–8 sn'de kayboluyordu, toprak fışkırması yoktu. Şimdi kısa ateş topu, koyu toprak dilleri (taç),
// kara-kahverengi duman sütunu, soluk toprak renkli toz halkası ve yarım dakika asılı kalan pus; suda beyaz su sütunu.
// Duman topakları alttan koyu, üstten açık gölgelenir (hacim) ve dokunun lekeleri belirgin. Yer patlaması uzaktan bakışta
// biraz büyür (strateji görünümünde birkaç piksellik leke kalıyordu). Çakılan uçağın yangını yoğun kara duman verir.

import * as THREE from 'three';
import type { Bullet, Parachute, Rocket } from '../sim/world';
import type { MuzzleDevice } from './structures';
import { PALETTE } from './palette';
import { groundLevel, terrainHeight, terrainMap } from '../sim/terrain';
import { mapById } from '../sim/maps';
import { G, rand, smoothstep } from '../core/math';
import { WIND, linkAtmosphere } from './atmosphere';
import { snowU } from './snow';
import { muzzleGlow } from './arch';
import { canopyGeometry, jumperGeometry, rocketGeometry } from './munitions';
import { GroundGlow, Scorch } from './scorch';
import { glowTwin, glowTwinMaterial } from './bloom';
import flameAtlasUrl from './doku/namlu_alevi.webp';

interface Puff {
  pos: THREE.Vector3;
  vel: THREE.Vector3;
  age: number;
  life: number;
  size: number;
  grow: number;
  drag: number;
  rise: number;
  color: THREE.Color;
  /** Ömür sonundaki renk (ateş soğur); yoksa renk sabit. */
  end: THREE.Color | null;
  alpha: number;
  opaque: number;
  fadeIn: number;
  fadeOut: number;
  /** Doku hücresi: 0–2 topak duman, 3 yumuşak yuvarlak. */
  shape: number;
  rot: number;
  spin: number;
  /** Doğduğu yerdeki zemin yüksekliği: kare zemine yaklaştıkça saydamlaşır. */
  ground: number;
  /** Uzama (1 yuvarlak): kare `dir` (yoksa hız) doğrultusunda bu kat uzun çizilir. */
  stretch: number;
  dir: THREE.Vector3 | null;
  /** Renk ömür yerine bu kadar saniyede sona döner (0: ömür boyunca). */
  cool: number;
}

export interface PuffOpts {
  vel?: THREE.Vector3;
  size: number;
  life: number;
  color: number;
  /** Ömür sonundaki renk (alev → kor). */
  end?: number;
  /** Başlangıç renginin parlaklık çarpanı (ateş 1'in üstünde: ton eşlemesi sıcak, beyaza yakın çekirdek verir). */
  bright?: number;
  /** Rastgele parlaklık oynaması (±): duman bulutu tek düze gri olmasın. */
  tint?: number;
  grow?: number;
  drag?: number;
  rise?: number;
  /** En yüksek opaklık (duman 0,85, ateş 1). */
  alpha?: number;
  /** Ateş, namlu alevi, kıvılcım: ışıktan etkilenmez. */
  glow?: boolean;
  /** Yalnız ateşte: 1 normal karışım (alev), 0 ışık gibi eklenir (patlama parlaması). */
  opaque?: number;
  /** Ömrün hangi oranında belirir / sönmeye başlar. */
  fadeIn?: number;
  fadeOut?: number;
  /** Yumuşak yuvarlak doku (parlama); yoksa topak topak duman. */
  soft?: boolean;
  /** Uzama katı: alev dili ve kıvılcım çizgisi. Yön `dir`, yoksa parçacığın o anki hızı (yerçekimiyle eğilen çizgi). */
  stretch?: number;
  dir?: THREE.Vector3;
  /** Renk sona kaç saniyede döner (ateşin aydınlattığı dumanın griye dönmesi); yoksa ömür boyunca. */
  cool?: number;
}

/**
 * Kesintisiz iz türleri: topak boyu (efekt büyütmesi başına) ve topaklar arası aralık (boyun katı). Topak doğduktan
 * ~0,1 sn sonra boyunun iki katı çapında, sonra büyür: boy kadar aralık şeridi kesintisiz tutar. (Yarım boy aralık
 * yoğun savaşta parçacığı yedi katına çıkarıyordu: telefon benzetiminde Ortada kare başına +6 ms.)
 */
export type TrailKind = 'burning' | 'damaged' | 'leak' | 'rocket';
const TRAIL: Record<TrailKind, { size: number; gap: number }> = {
  burning: { size: 2.4, gap: 1.1 },
  damaged: { size: 1.8, gap: 1.2 },
  leak: { size: 0.9, gap: 1.0 },
  rocket: { size: 1.2, gap: 1.2 },
};
/** Bir çağrıda en çok kaç iz topağı (düşük kare hızında aralık açılır, sayı patlamaz). */
const TRAIL_MAX = 6;

interface TrailSlot {
  p: THREE.Vector3;
  t: number;
}

/** Yerde yanan enkaz. */
interface Burn {
  pos: THREE.Vector3;
  age: number;
  life: number;
  /** Sonraki alev ve duman topağına kalan süre. */
  fire: number;
  smoke: number;
}
/** Aynı anda en çok kaç enkaz yangını (eskisi söner). */
const BURN_MAX = 14;

/** Kare kenarı (birim boy başına): yumuşak doku karenin ~%75'ini kaplar, eski ponponla aynı görünen boy. */
const QUAD = 2.6;

const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _qz = new THREE.Quaternion();
const _s = new THREE.Vector3();
const _p = new THREE.Vector3();
const _d = new THREE.Vector3();
const _c = new THREE.Color();
const _z = new THREE.Vector3(0, 0, 1);
const _dir = new THREE.Vector3();
const _v = new THREE.Vector3();
const _qi = new THREE.Quaternion();
const _tv = new THREE.Vector3();
const _tp = new THREE.Vector3();
const _fb = new THREE.Vector3();
const _fp = new THREE.Vector3();
const _bp = new THREE.Vector3();
const _bv = new THREE.Vector3();
const _bd = new THREE.Vector3();
const _up = new THREE.Vector3(0, 1, 0);
const _dv = new THREE.Vector3();
const _shift = new THREE.Vector3();
const _side = new THREE.Vector3();
const _upx = new THREE.Vector3();

/**
 * Örnekli ağın yalnız kullanılan kısmını yükle (kare başına). Eskiden her karede bütün kapasite yükleniyordu
 * (ponpon ve iz mermisi 5.000 örnek × 16 sayı); boşken hiç yükleme yok (WebGL 2'de boş aralık dizinin sonuna kadar
 * demek).
 */
function markUsed(m: THREE.InstancedMesh, n: number): void {
  if (n === 0) return;
  const im = m.instanceMatrix;
  im.clearUpdateRanges();
  im.addUpdateRange(0, n * 16);
  im.needsUpdate = true;
  const ic = m.instanceColor;
  if (ic) {
    ic.clearUpdateRanges();
    ic.addUpdateRange(0, n * 3);
    ic.needsUpdate = true;
  }
}

/** Basit değer gürültüsü (doku üretimi için, tohumlu). */
function valueNoise(seed: number, cells: number): (u: number, v: number) => number {
  const g: number[] = [];
  let s = seed;
  for (let i = 0; i < (cells + 1) * (cells + 1); i++) {
    s = (s * 16807) % 2147483647;
    g.push(s / 2147483647);
  }
  const at = (x: number, y: number) => g[y * (cells + 1) + x];
  return (u, v) => {
    const x = Math.min(Math.max(u, 0), 0.9999) * cells;
    const y = Math.min(Math.max(v, 0), 0.9999) * cells;
    const ix = Math.floor(x);
    const iy = Math.floor(y);
    const fx = x - ix;
    const fy = y - iy;
    const sx = fx * fx * (3 - 2 * fx);
    const sy = fy * fy * (3 - 2 * fy);
    const a = at(ix, iy) + (at(ix + 1, iy) - at(ix, iy)) * sx;
    const b = at(ix, iy + 1) + (at(ix + 1, iy + 1) - at(ix, iy + 1)) * sx;
    return a + (b - a) * sy;
  };
}

let atlas: THREE.Texture | null = null;

/**
 * Parçacık dokusu: 2×2 hücre. Üçü topak topak duman (iç içe yumuşak lekeler, ince gürültü), dördüncüsü yumuşak
 * yuvarlak (parlama). Renk beyaz (ton örnek renginden gelir), saydamlık hücre kenarında sıfır. Bulutlar da kullanır.
 */
export function puffTexture(): THREE.Texture {
  atlas ??= puffAtlas();
  return atlas;
}

function puffAtlas(): THREE.Texture {
  const N = 256;
  const cv = document.createElement('canvas');
  cv.width = N * 2;
  cv.height = N * 2;
  const g = cv.getContext('2d')!;
  const img = g.createImageData(N * 2, N * 2);
  let seed = 11;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let cell = 0; cell < 4; cell++) {
    // Doku dikey çevrilir: uv'de (c % 2, ⌊c / 2⌋) hücresi tuvalde alttan yukarı
    const ox = (cell % 2) * N;
    const oy = (1 - Math.floor(cell / 2)) * N;
    const blobs: { x: number; y: number; r: number }[] = [];
    if (cell < 3) {
      blobs.push({ x: (rnd() - 0.5) * 0.1, y: (rnd() - 0.5) * 0.1, r: 0.42 });
      for (let i = 0; i < 9; i++) {
        const a = rnd() * Math.PI * 2;
        const d = 0.18 + rnd() * 0.24;
        blobs.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, r: 0.16 + rnd() * 0.14 });
      }
    }
    const n1 = valueNoise(37 + cell * 101, 6);
    const n2 = valueNoise(91 + cell * 57, 14);
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) {
        const u = ((x + 0.5) / N) * 2 - 1;
        const v = ((y + 0.5) / N) * 2 - 1;
        const r = Math.hypot(u, v);
        let a: number;
        let shade = 1;
        if (cell === 3) a = Math.exp(-r * r * 4.5);
        else {
          let sum = 0;
          for (const b of blobs) sum += Math.exp(-(((u - b.x) ** 2 + (v - b.y) ** 2) / (b.r * b.r)) * 2.2);
          const n = 0.6 * n1((u + 1) / 2, (v + 1) / 2) + 0.4 * n2((u + 1) / 2, (v + 1) / 2);
          a = (1 - Math.exp(-sum * 2.6)) * (0.7 + 0.3 * n);
          // Lekelerin iç kısımları biraz koyu: topak topak hacim
          shade = 0.78 + 0.22 * n;
        }
        a *= 1 - smoothstep(0.8, 1, r);
        const i = ((oy + y) * N * 2 + ox + x) * 4;
        const c = Math.round(255 * shade);
        img.data[i] = c;
        img.data[i + 1] = c;
        img.data[i + 2] = c;
        img.data[i + 3] = Math.round(255 * Math.min(1, a));
      }
    }
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/**
 * Kameraya dönük sekizgen: doku dairedir, karenin köşeleri boşuna boyanıyordu (pikselin %17'si). Normaller karenin köşe
 * normallerinin (dışa açık: küre gibi gölgelensin) ara değeri.
 */
export function puffQuad(): THREE.BufferGeometry {
  const r = QUAD / 2;
  const t = Math.SQRT2 - 1;
  const at = [[1, t], [t, 1], [-t, 1], [-1, t], [-1, -t], [-t, -1], [t, -1], [1, -t]];
  _v.set(1, 1, 0.6).normalize();
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(at.flatMap(([x, y]) => [x * r, y * r, 0]), 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(at.flatMap(([x, y]) => [x * _v.x, y * _v.y, _v.z]), 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(at.flatMap(([x, y]) => [(x + 1) / 2, (y + 1) / 2]), 2));
  g.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 5, 6, 0, 6, 7]);
  return g;
}

/**
 * Parçacık malzemesinin gölgelendirici eki: örnek başına opaklık (fx.x), karışım (fx.y), doku hücresi (fx.z) ve
 * zemin yüksekliği (fx.w). Karenin zemine yakın kısmı saydamlaşır: yere değen duman düz bir çizgiyle kesilmez
 * (derinlik dokusu gerektiren yumuşak parçacığın ucuz karşılığı; arazi parçacık boyunda düz sayılır).
 * Işıklı katmanda gölgede kalan yüz de rengini kısmen gösterir (ışık dumanın içinden geçer). Işıksız katmanda renk
 * önceden çarpılmış saydamlıkla karışır: fx.y = 1 normal, 0 eklemeli (eklemeli kısım sisle söner, sis rengine dönmez).
 */
function fxShader(shader: { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string }, lit: boolean): void {
  linkAtmosphere(shader);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nattribute vec4 fx;\nvarying vec3 vFx;')
    .replace(
      '#include <uv_vertex>',
      '#include <uv_vertex>\nvMapUv = vMapUv * 0.5 + vec2( mod( fx.z, 2.0 ), floor( fx.z * 0.5 ) ) * 0.5;',
    )
    .replace(
      '#include <project_vertex>',
      `#include <project_vertex>
      float fxY = ( modelMatrix * instanceMatrix * vec4( transformed, 1.0 ) ).y;
      vFx = vec3( fx.xy, ( fxY - fx.w ) / max( 0.6 * length( instanceMatrix[ 0 ].xyz ), 0.01 ) );`,
    );
  let fs = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vFx;')
    .replace('#include <map_fragment>', `#include <map_fragment>
      diffuseColor.a *= vFx.x * smoothstep( 0.0, 1.0, vFx.z );
      // Görünmeyen piksel ışık ve sis hesabına girmez
      if ( diffuseColor.a < 0.003 ) discard;`);
  if (lit) {
    // Gök ışığının katı (gece kararır; sabit eklenince karanlıkta parlıyordu)
    fs = fs.replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= 2.4;\n#include <aomap_fragment>');
    // Duman hacmi (2026-12-11): dokunun lekeleri belirgin (doku bulutlarla ortak, koyuluk burada artar) ve topağın alt
    // yüzü koyu, üstü açık (kendi gölgesi; göğe bakan yüz aydınlık). Köşe normalleri kare dönse de ekranda dışa bakar.
    fs = fs
      .replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= sampledDiffuseColor.r;')
      .replace(
        '#include <opaque_fragment>',
        `float fxUp = dot( normal, normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ) );
        outgoingLight *= mix( 0.55, 1.1, smoothstep( -0.75, 0.75, fxUp ) );
        #include <opaque_fragment>`,
      );
  } else {
    fs = fs.replace(
      '#include <premultiplied_alpha_fragment>',
      `#include <premultiplied_alpha_fragment>
      #ifdef USE_FOG
        gl_FragColor.rgb *= 1.0 - fogFactor * ( 1.0 - vFx.y );
      #endif
      gl_FragColor.a *= vFx.y;`,
    );
  }
  shader.fragmentShader = fs;
}

/** Parçacık katmanı: tek InstancedMesh; ömrü dolan parçacık düşer. */
class PuffLayer {
  readonly mesh: THREE.InstancedMesh;
  readonly puffs: Puff[] = [];
  /** Kalite ayarının üst sınırı (kapasiteden küçük olabilir). */
  limit: number;
  private readonly fx: THREE.InstancedBufferAttribute;

  constructor(material: THREE.Material, readonly max: number) {
    this.limit = max;
    const geo = puffQuad();
    this.fx = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('fx', this.fx);
    this.mesh = new THREE.InstancedMesh(geo, material, max);
    this.mesh.count = 0;
    this.mesh.frustumCulled = false;
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.setColorAt(0, new THREE.Color(1, 1, 1));
    this.mesh.instanceColor!.setUsage(THREE.DynamicDrawUsage);
  }

  clear(): void {
    this.puffs.length = 0;
    this.mesh.count = 0;
  }

  update(dt: number, cam: THREE.Camera): void {
    const list = this.puffs;
    let w = 0;
    for (let i = 0; i < list.length; i++) {
      const p = list[i];
      // Bu karede doğan parçacık en çok ömrünün üçte biri kadar yaşlanır: kısa parlama (namlu alevi ~0,05 sn) hızlandırmada
      // ve düşük kare hızında da en az bir kare görünür (eskiden 4×'te çizilmeden sönüyordu)
      p.age += p.age > 0 ? dt : Math.min(dt, p.life * 0.35);
      if (p.age >= p.life) continue;
      // Hava sürtünmesi durgun havaya değil rüzgâra göre: parçacık yavaşlarken rüzgârla sürüklenir. Rüzgâr yerden
      // yükseldikçe güçlenir (dipte zayıf, ~300 m'de üç katı): duman sütunu tepede bükülür
      const k = Math.exp(-p.drag * dt);
      const shear = Math.min(3, 0.6 + (p.pos.y - p.ground) / 120);
      p.vel.x = WIND.x * shear + (p.vel.x - WIND.x * shear) * k;
      p.vel.y = p.vel.y * k + p.rise * dt;
      p.vel.z = WIND.z * shear + (p.vel.z - WIND.z * shear) * k;
      p.pos.addScaledVector(p.vel, dt);
      list[w++] = p;
    }
    list.length = w;
    const cp = cam.position;
    const fx = this.fx.array as Float32Array;
    _qi.copy(cam.quaternion).invert();
    for (let i = 0; i < w; i++) {
      const p = list[i];
      const t = p.age / p.life;
      const fi = p.fadeIn > 0 ? smoothstep(0, p.fadeIn, t) : 1;
      // Hızla şişer, sonra genişleyerek söner (eski ponpon küçülerek kayboluyordu)
      const sc = p.size * (0.45 + 0.55 * fi) * (1 + t * p.grow);
      _d.subVectors(cp, p.pos);
      const dist = _d.length();
      _p.copy(p.pos).addScaledVector(_d, Math.min(sc * 0.9, dist * 0.5) / Math.max(dist, 1e-3));
      let ang = p.rot + p.spin * p.age;
      let sx = sc;
      if (p.stretch > 1) {
        // Uzayan parçacık: kare, doğrultunun ekrandaki izdüşümüne döner; doğrultu bakış eksenine yaklaştıkça kısalır
        const dv = p.dir ?? p.vel;
        const n = dv.length();
        if (n > 1e-4) {
          _dir.copy(dv).applyQuaternion(_qi);
          const l = Math.hypot(_dir.x, _dir.y) / n;
          if (l > 1e-3) {
            ang = Math.atan2(_dir.y, _dir.x);
            sx = sc * (1 + (p.stretch - 1) * l);
          }
        }
      }
      _qz.setFromAxisAngle(_z, ang);
      _q.copy(cam.quaternion).multiply(_qz);
      _s.set(sx, sc, sc);
      _m.compose(_p, _q, _s);
      this.mesh.setMatrixAt(i, _m);
      const tc = p.cool > 0 ? Math.min(1, p.age / p.cool) : t;
      this.mesh.setColorAt(i, p.end ? _c.copy(p.color).lerp(p.end, Math.pow(tc, 0.6)) : p.color);
      fx[i * 4] = p.alpha * fi * (1 - smoothstep(p.fadeOut, 1, t)) * smoothstep(sc * 0.4, sc * 1.6, dist);
      fx[i * 4 + 1] = p.opaque;
      fx[i * 4 + 2] = p.shape;
      fx[i * 4 + 3] = p.ground;
    }
    this.mesh.count = w;
    markUsed(this.mesh, w);
    if (w > 0) {
      this.fx.clearUpdateRanges();
      this.fx.addUpdateRange(0, w * 4);
      this.fx.needsUpdate = true;
    }
  }
}

// --- Namlu alevi ---------------------------------------------------------------

let flashTex: THREE.Texture | null = null;

/**
 * Namlu alevi dokusu (2026-12-24, üçüncü sürüm): üç boyutlu gaz hacminden önceden çekilmiş kareler (`tools/efekt/namlu_patlama.py`;
 * elle çizilmiş alev dilleri ayrıntılı top modellerinin yanında basit kalıyordu). Ateş topu kare kare açılır, içeriden soğur ve
 * kendi gölgesi olan dumana döner. Tek kanal: her kare ardışık üç hücre (dumanın gölgelenmesi, alev, örtücülük); sıra BLAST'te.
 */
function flashAtlas(): THREE.Texture {
  if (flashTex) return flashTex;
  const t = new THREE.TextureLoader().load(flameAtlasUrl);
  t.colorSpace = THREE.NoColorSpace;
  t.format = THREE.RedFormat;
  flashTex = t;
  return t;
}

/** Dokudaki kare dizileri (namlu_patlama.py SETS ile aynı sıra): ilk kare, alevin bittiği kare ve toplam kare. */
interface BlastSet {
  side: number[];
  end: number;
  fire: number;
  n: number;
}
const BLAST: Record<'heavy' | 'light', BlastSet> = {
  // Ağır (gaz topu): 6 kare alev, 6 kare duman
  heavy: { side: [0, 12], end: 24, fire: 6, n: 12 },
  // Hafif (küçük, yırtık gaz): 3 kare alev, sonra ince duman
  light: { side: [36, 40, 44, 48], end: 52, fire: 2.4, n: 4 },
};
type BlastKind = keyof typeof BLAST;

/** Alevin renk çizelgesi: sıcaklık (0–1) → koyu kırmızı, turuncu, sarı, beyaza yakın. */
const FLASH_GLSL = `
varying vec4 vFf;
vec3 flashCell( float f, vec2 uv ) {
  // Tek kanallı doku: karenin üç hücresi (192×120 px, satırda 10)
  vec2 q = vec2( clamp( uv.x, 0.004, 0.996 ) * 192.0, ( 1.0 - clamp( uv.y, 0.006, 0.994 ) ) * 120.0 );
  vec3 r;
  for ( int p = 0; p < 3; p ++ ) {
    float c = f * 3.0 + float( p );
    vec2 o = vec2( mod( c, 10.0 ) * 192.0, floor( c * 0.1 + 0.001 ) * 120.0 ) + q;
    float v = texture2D( map, vec2( o.x, 2048.0 - o.y ) / 2048.0 ).r;
    if ( p == 0 ) r.x = v; else if ( p == 1 ) r.y = v; else r.z = v;
  }
  // Hücre kenarı: uzakta (küçültülmüş dokuda) komşu hücre sızıp alevin çevresine ince kırmızı çerçeve çiziyordu
  vec2 e = vec2( 0.5 - abs( uv - 0.5 ) ) * vec2( 192.0, 120.0 );
  vec2 w = max( fwidth( uv ) * vec2( 192.0, 120.0 ), vec2( 1.0 ) );
  return r * clamp( min( e.x / w.x, e.y / w.y ) - 0.5, 0.0, 1.0 );
}
vec3 flashRamp( float h ) {
  // Tepeler 1 dolayında: ton eşlemesi daha parlak turuncuyu pembeye soldurur
  // (soğuk uç kırmızı değil kehribar: yarı saydam kırmızı karda pembe duruyordu)
  vec3 c = mix( vec3( 0.0 ), vec3( 0.42, 0.075, 0.006 ), smoothstep( 0.0, 0.1, h ) );
  c = mix( c, vec3( 0.98, 0.24, 0.014 ), smoothstep( 0.07, 0.28, h ) );
  c = mix( c, vec3( 1.18, 0.52, 0.05 ), smoothstep( 0.24, 0.5, h ) );
  c = mix( c, vec3( 1.42, 1.0, 0.32 ), smoothstep( 0.46, 0.76, h ) );
  return mix( c, vec3( 1.85, 1.7, 1.25 ), smoothstep( 0.76, 1.0, h ) );
}`;

/**
 * Namlu alevinin gölgelendirici eki. ff: x duman ve alevin saydamlığı, y kare (kesirli: iki kare karışır), z alevin gücü. Işıklı
 * malzemede duman sahnenin ışığıyla aydınlanır (gece kararır, akşam kızarır), alev kendi ışır; parlama ikizinde yalnız alev var.
 */
function flashShader(shader: { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string }, lit: boolean): void {
  linkAtmosphere(shader);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nattribute vec4 ff;\nvarying vec4 vFf;')
    .replace('#include <uv_vertex>', '#include <uv_vertex>\nvFf = ff;');
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <map_pars_fragment>', `#include <map_pars_fragment>\n${FLASH_GLSL}\nfloat fCov; vec3 fFire;`)
    .replace(
      '#include <map_fragment>',
      `float fI = floor( vFf.y );
      vec3 fTex = mix( flashCell( fI, vMapUv ), flashCell( fI + 1.0, vMapUv ), vFf.y - fI );
      float fHeat = clamp( fTex.g * vFf.z, 0.0, 1.0 );
      fFire = flashRamp( fHeat );
      // Alevin kenarı yarı saydam (tam örtünce kesilmiş kâğıt gibi duruyordu)
      fCov = pow( clamp( fHeat * 1.9, 0.0, 1.0 ), 1.2 ) * 0.95 * min( 1.0, vFf.x * 1.4 );
      ${lit
        ? `float fSm = fTex.b * 0.94 * vFf.x;
      float fA = 1.0 - ( 1.0 - fSm ) * ( 1.0 - fCov );
      if ( fA < 0.004 ) discard;
      // Saydamlık tek: duman ve alevin payı ayrı (alev dumanı örter)
      diffuseColor = vec4( diffuseColor.rgb * fTex.r * 1.08 * vFf.x * ( 1.0 - 0.92 * fCov ) / fA, fA );
      fFire *= fCov / max( fA, 0.02 );`
        : `if ( fCov < 0.01 ) discard;
      diffuseColor = vec4( fFire * 1.7, fCov );`}`,
    );
  if (!lit) {
    // Parlama ikizi: örnek rengi dumanın rengi, aleve karışmaz
    shader.fragmentShader = shader.fragmentShader.replace('#include <color_fragment>', '');
    return;
  }
  shader.fragmentShader = shader.fragmentShader
    // Gaz hacmi: ışık yönüne göre yüz yok; normal yukarı ve biraz kameraya (gölgelenme dokuda)
    .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz + vec3( 0.0, 0.0, 0.7 ) );\nvec3 nonPerturbedNormal = normal;')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += fFire;')
    .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= 1.9;\n#include <aomap_fragment>');
}

/** Alevin bağlı olduğu uçak: çizilen (ara) konumu ve yönü. */
export interface FlashHost {
  ip: THREE.Vector3;
  iq: THREE.Quaternion;
}

interface Flash {
  pos: THREE.Vector3;
  /** Gazın doğrultusu (namlu ya da frenin yan deliği). */
  dir: THREE.Vector3;
  /** Uçağın topunda alev uçakla birlikte gider: yeri ve doğrultusu uçağın ekseninde. */
  host: FlashHost | null;
  at: THREE.Vector3 | null;
  to: THREE.Vector3 | null;
  set: BlastSet;
  /** Yandan görünüşteki çeşidin ilk karesi. */
  first: number;
  /** Alevin boyu (m): dokuda hücre eni. */
  len: number;
  wid: number;
  age: number;
  /** Alevin ve ardından dumanın süresi (sn); duman 0 ise alev dumansız söner. */
  fire: number;
  smoke: number;
  alpha: number;
  heat: number;
  /** Önden görünüşün dönüklüğü. */
  roll: number;
}

const _fq = new THREE.Quaternion();
const _fqz = new THREE.Quaternion();
const _fqi = new THREE.Quaternion();
const _fx = new THREE.Vector3();
const _fd = new THREE.Vector3();
const _fpos = new THREE.Vector3();
const _fsc = new THREE.Vector3();
const _fm = new THREE.Matrix4();
const _fdv = new THREE.Vector3();
const FLASH_SMOKE = new THREE.Color(0xc9c3b8);

/**
 * Namlu alevleri ve barut dumanı (2026-12-24, üçüncü sürüm): kameraya dönük kareler, dokunun kareleri zamanla akar. Yandan
 * görünüşün kökü namlu ucunda, boyu bakış açısıyla kısalır; namlu kameraya dönükse önden kareler (geçişte ikisi karışır).
 * Dokunun ışığı üstten: kare ekranda ters dönünce (alev sola bakınca) dikey aynalanır. Alev ömrünün ilk bölümü, duman gerisi:
 * genişler, ileri savrulup yavaşlar, rüzgârla kayar.
 */
class MuzzleFlashes {
  readonly mesh: THREE.InstancedMesh;
  /** Parlama ışığı ikizi (bloom.ts glowTwin). */
  readonly twin: THREE.InstancedMesh;
  private readonly ff: THREE.InstancedBufferAttribute;
  private readonly list: Flash[] = [];
  private glow = 0;
  private glowLife = 1;

  /** world: oyun dünyasında (atışın ışığı topun modeline yazılır); hangar vitrininde değil. */
  constructor(private readonly max = 512, private readonly world = true) {
    // Hücre: namlu ucu soldan 0,06'da, dikey ortada
    const geo = new THREE.PlaneGeometry(1, 0.625);
    this.ff = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4);
    this.ff.setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('ff', this.ff);
    const tex = flashAtlas();
    const mat = new THREE.MeshLambertMaterial({ map: tex, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
    mat.onBeforeCompile = (s) => flashShader(s, true);
    mat.customProgramCacheKey = () => 'muzzle4';
    this.mesh = new THREE.InstancedMesh(geo, mat, max);
    this.mesh.count = 0;
    this.mesh.frustumCulled = false;
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.setColorAt(0, FLASH_SMOKE);
    this.mesh.instanceColor!.setUsage(THREE.DynamicDrawUsage);
    // Dumanın üstünde (duman derinlik yazmaz), ateş katmanından sonra
    this.mesh.renderOrder = 4.3;
    this.twin = glowTwin(this.mesh, glowTwinMaterial({ map: tex, side: THREE.DoubleSide, forceSinglePass: true }, (s) => flashShader(s, false), 'muzzle4'));
  }

  add(pos: THREE.Vector3, dir: THREE.Vector3, kind: BlastKind, o: { len: number; wid?: number; fire: number; smoke: number; alpha?: number; heat?: number; host?: FlashHost | null }): void {
    if (this.list.length >= this.max / 2) return;
    const set = BLAST[kind];
    const host = o.host ?? null;
    if (host) _fqi.copy(host.iq).invert();
    this.list.push({
      pos: pos.clone(),
      dir: dir.clone().normalize(),
      host,
      at: host ? pos.clone().sub(host.ip).applyQuaternion(_fqi) : null,
      to: host ? dir.clone().normalize().applyQuaternion(_fqi) : null,
      set,
      first: set.side[Math.floor(Math.random() * set.side.length)],
      len: o.len,
      wid: o.wid ?? 1,
      age: 0,
      fire: o.fire,
      smoke: o.smoke,
      alpha: o.alpha ?? 1,
      heat: o.heat ?? 1,
      roll: kind === 'light' ? Math.random() * Math.PI * 2 : rand(-0.35, 0.35),
    });
  }

  /** Atışın ışığı: sönmekte olandan güçlüyse yerini alır. */
  light(pos: THREE.Vector3, radius: number, power: number, life: number): void {
    if (power < this.glow) return;
    this.glow = power;
    this.glowLife = life;
    muzzleGlow.muzzlePos.value.set(pos.x, pos.y, pos.z, radius);
  }

  clear(): void {
    this.list.length = 0;
    this.mesh.count = 0;
    this.twin.count = 0;
    this.glow = 0;
    if (this.world) muzzleGlow.muzzleLight.value = 0;
  }

  update(dt: number, cam: THREE.Camera): void {
    if (this.world) muzzleGlow.muzzleLight.value = this.glow;
    this.glow = this.glow > 0.02 ? this.glow * Math.exp((-3 * dt) / this.glowLife) : 0;
    const list = this.list;
    let w = 0;
    for (let i = 0; i < list.length; i++) {
      const f = list[i];
      // İlk karede en çok alevin üçte biri kadar yaşlanır (hızlandırmada ve düşük kare hızında da görünür)
      f.age += f.age > 0 ? dt : Math.min(dt, f.fire * 0.1);
      if (f.age < f.fire + f.smoke) list[w++] = f;
    }
    list.length = w;
    _fqi.copy(cam.quaternion).invert();
    let k = 0;
    for (let i = 0; i < w; i++) {
      const f = list[i];
      const s = f.set;
      if (f.host) {
        f.pos.copy(f.at!).applyQuaternion(f.host.iq).add(f.host.ip);
        f.dir.copy(f.to!).applyQuaternion(f.host.iq);
      }
      // Kare: alevde ve dumanda ayrı hız; duman hızla açılıp ağır ağır dağılır
      const ts = f.smoke > 0 ? Math.max(0, (f.age - f.fire) / f.smoke) : 0;
      const fr = f.age < f.fire ? s.fire * Math.pow(f.age / f.fire, 0.8) : s.fire + (s.n - 1 - s.fire) * Math.pow(ts, 0.75);
      const frame = Math.min(fr, s.n - 1.001);
      // Dumansız atış alevin sonunda kaybolur
      const a = f.alpha * (f.smoke > 0 ? 1 - smoothstep(0.55, 1, ts) : 1 - smoothstep(0.7, 1, f.age / f.fire));
      const grow = 1 + 0.75 * Math.sqrt(ts);
      const L = f.len * grow;
      _fd.copy(f.dir).applyQuaternion(_fqi);
      // Doğrultunun ekrandaki payı: 1 yandan bakış, 0 namlu kameraya (ya da tam ters yöne) dönük
      const l = Math.min(1, Math.hypot(_fd.x, _fd.y));
      const side = smoothstep(0.28, 0.5, l);
      // Duman ileri savrulup yavaşlar, rüzgârla kayar, biraz yükselir
      const adv = f.len * 0.3 * (1 - Math.exp(-2.2 * ts));
      _fpos.copy(f.pos).addScaledVector(f.dir, adv);
      const drift = Math.max(0, f.age - f.fire);
      _fpos.x += WIND.x * 0.6 * drift;
      _fpos.y += 0.35 * drift;
      _fpos.z += WIND.z * 0.6 * drift;
      const x0 = _fpos.x;
      const y0 = _fpos.y;
      const z0 = _fpos.z;
      if (side > 0.01) {
        const ang = Math.atan2(_fd.y, _fd.x);
        _fqz.setFromAxisAngle(_z, ang);
        _fq.copy(cam.quaternion).multiply(_fqz);
        const sx = L * (0.3 + 0.7 * l);
        // Karenin ortası: namlu ucu hücrenin solundan 0,06'da
        _fpos.addScaledVector(_fx.set(1, 0, 0).applyQuaternion(_fq), sx * 0.44);
        // Uçağın alevi kameraya doğru geliyorsa derinlikte de öne çıkar: gövdenin yanındaki alev burnun kaplamasında kaybolmaz
        if (f.host) _fpos.addScaledVector(_fx.set(0, 0, 1).applyQuaternion(cam.quaternion), _fd.z * L * 0.44);
        // Işık hep üstten: sola bakan alevde kare dikey aynalanır
        this.put(k++, sx, L * f.wid * (_fd.x < 0 ? -1 : 1), a * side, f.first + frame, f.heat);
      }
      if (side < 0.99) {
        // Önden: gaz topunun ortası namlunun önünde
        _fpos.set(x0, y0, z0).addScaledVector(f.dir, L * 0.36);
        _fqz.setFromAxisAngle(_z, f.roll);
        _fq.copy(cam.quaternion).multiply(_fqz);
        this.put(k++, L * f.wid, L * f.wid, a * (1 - side), s.end + frame, f.heat);
      }
    }
    this.mesh.count = k;
    this.twin.count = k;
    markUsed(this.mesh, k);
    if (k > 0) {
      this.ff.clearUpdateRanges();
      this.ff.addUpdateRange(0, k * 4);
      this.ff.needsUpdate = true;
    }
  }

  private put(k: number, sx: number, sy: number, a: number, frame: number, heat: number): void {
    _fm.compose(_fpos, _fq, _fsc.set(sx, sy, 1));
    this.mesh.setMatrixAt(k, _fm);
    this.mesh.setColorAt(k, FLASH_SMOKE);
    const ff = this.ff.array as Float32Array;
    ff[k * 4] = a;
    ff[k * 4 + 1] = frame;
    ff[k * 4 + 2] = heat;
    ff[k * 4 + 3] = 0;
  }
}

/** Namlu alevinin ve dumanının ölçüsü (m, s): çapa göre, ara çaplarda doğrusal. Ağız düzeneği gunFire'da çarpar. */
interface MuzzleStyle {
  /** Alevin boyu (dokunun hücre eni; görünen alev ~%80'i) ve süresi. */
  len: number;
  fire: number;
  /** Barut dumanının süresi, koyuluğu ve her atışta çıkma olasılığı. */
  smoke: number;
  smokeA: number;
  smokeP: number;
}

const MUZZLE_STYLE: [number, MuzzleStyle][] = [
  [12.7, { len: 1.1, fire: 0.045, smoke: 0.5, smokeA: 0.55, smokeP: 0.35 }],
  [20, { len: 1.8, fire: 0.05, smoke: 0.7, smokeA: 0.65, smokeP: 0.5 }],
  [37, { len: 2.7, fire: 0.075, smoke: 1.1, smokeA: 0.72, smokeP: 1 }],
  [57, { len: 3.7, fire: 0.095, smoke: 1.7, smokeA: 0.78, smokeP: 1 }],
  [88, { len: 5.4, fire: 0.12, smoke: 2.6, smokeA: 0.84, smokeP: 1 }],
  [128, { len: 7.4, fire: 0.15, smoke: 3.4, smokeA: 0.9, smokeP: 1 }],
];

function muzzleStyle(bore: number): MuzzleStyle {
  const T = MUZZLE_STYLE;
  if (bore <= T[0][0]) return T[0][1];
  for (let i = 1; i < T.length; i++) {
    if (bore > T[i][0]) continue;
    const [b0, s0] = T[i - 1];
    const [b1, s1] = T[i];
    const k = (bore - b0) / (b1 - b0);
    const out = { ...s0 };
    for (const key of Object.keys(s0) as (keyof MuzzleStyle)[]) out[key] = s0[key] + (s1[key] - s0[key]) * k;
    return out;
  }
  return T[T.length - 1][1];
}

/** Atışın yan ve üst doğrultusu (_side, _upx). */
function muzzleBasis(dir: THREE.Vector3): void {
  _side.set(dir.z, 0, -dir.x);
  if (_side.lengthSq() < 1e-6) _side.set(1, 0, 0);
  _side.normalize();
  _upx.crossVectors(_side, dir).normalize();
}

/** Bir atışın alevi ve barut dumanı (kareler): önde bir, ağız freninde iki yanda birer. s: büyütme, smokeK: duman süresinin katı, host: alevi taşıyan uçak. */
function gunFlash(
  fl: MuzzleFlashes, pos: THREE.Vector3, dir: THREE.Vector3, bore: number, device: MuzzleDevice, s: number, smokeK: number, host: FlashHost | null = null,
): void {
  const st = muzzleStyle(bore);
  const hider = device === 'hider';
  const brake = device === 'brake';
  const kind: BlastKind = bore >= 45 ? 'heavy' : 'light';
  const fwd = hider ? 0.68 : brake ? 0.8 : 1;
  const heat = hider ? 0.85 : 1;
  const smoke = Math.random() < st.smokeP ? st.smoke * rand(0.85, 1.15) * smokeK : 0;
  // Her atış biraz başka: çeşit rastgele, boy ve en oynar, doğrultu birkaç derece sapar
  muzzleBasis(dir);
  _fdv.copy(dir).addScaledVector(_side, rand(-0.04, 0.04)).addScaledVector(_upx, rand(-0.04, 0.04));
  fl.add(pos, _fdv, kind, {
    len: st.len * fwd * rand(0.88, 1.12) * s, wid: rand(0.9, 1.1) * (hider ? 0.85 : 1), fire: st.fire * rand(0.9, 1.1), smoke, alpha: st.smokeA, heat, host,
  });
  if (!brake) return;
  for (const sg of [1, -1]) {
    _fdv.copy(_side).multiplyScalar(sg).addScaledVector(dir, rand(-0.35, -0.15)).addScaledVector(_upx, rand(-0.08, 0.08));
    // Kökü namlu ağzında, öteki jetlerle iç içe: üç ayrı top değil, yanlara taşan tek gaz
    fl.add(_fp.copy(pos).addScaledVector(_fdv, -0.1 * st.len * s).addScaledVector(dir, 0.04 * st.len * s), _fdv, kind, {
      len: st.len * 0.62 * rand(0.9, 1.1) * s, wid: rand(1, 1.2), fire: st.fire * 0.95, smoke: smoke * 0.85, alpha: st.smokeA * 0.9, heat,
    });
  }
}

/**
 * Hangar vitrininin namlu alevi (2026-12-25; eskiden namlu ucunda sarı bir elips): oyundakiyle aynı kareler, vitrine sığacak boyda.
 * Işığı, tozu ve kıvılcımı yok. Sahnede sis tanımlı olmalı (linkAtmosphere): alev yokken ağ görünmez, gölgelendiricisi derlenmez.
 */
export class ShowroomFlash {
  private readonly flashes = new MuzzleFlashes(96, false);
  readonly mesh = this.flashes.mesh;

  constructor() {
    this.mesh.visible = false;
  }

  fire(pos: THREE.Vector3, dir: THREE.Vector3, bore: number, device: MuzzleDevice): void {
    gunFlash(this.flashes, pos, dir, bore, device, bore >= 45 ? 0.5 : 0.75, 0.6);
  }

  update(dt: number, cam: THREE.Camera): void {
    this.flashes.update(dt, cam);
    this.mesh.visible = this.mesh.count > 0;
  }

  clear(): void {
    this.flashes.clear();
    this.mesh.visible = false;
  }
}

export class Effects {
  /** Duman ve toz (ışıkla gölgelenir) ile ateş ve parlamalar (ışıktan etkilenmez) birlikte. */
  readonly mesh = new THREE.Group();
  private readonly lit: PuffLayer;
  private readonly glow: PuffLayer;
  /** Ateş katmanının parlama ikizi (bloom.ts glowTwin). */
  private readonly glowTwin: THREE.InstancedMesh;
  /** İz kaynaklarının son topak yeri (kaynak silinince kendiliğinden düşer). */
  private readonly trails = new WeakMap<object, (TrailSlot | undefined)[]>();
  /** Efekt saati (oyun saatiyle akar; duraklatınca durur). */
  private clock = 0;
  private burns: Burn[] = [];
  /** Uzun süren bulut ve yangınların süre katı (kaliteye bağlı: Yüksek 1, Orta 0,7, Düşük 0,4). */
  private persist = 1;
  /** Krater ve yanık izleri (zeminde, dakikalarca kalır). */
  readonly scorch = new Scorch();
  /** Ateşin yeri aydınlatması (gece belirgin). */
  readonly groundGlow = new GroundGlow();
  /** Namlu alevleri (kendi dokusuyla: alev dili ve yıldız). */
  private readonly flashes = new MuzzleFlashes();

  constructor(max = 8000) {
    const atlas = puffTexture();
    const litMat = new THREE.MeshLambertMaterial({ map: atlas, transparent: true, depthWrite: false });
    litMat.onBeforeCompile = (s) => fxShader(s, true);
    litMat.customProgramCacheKey = () => 'fx-lit';
    const glowMat = new THREE.MeshBasicMaterial({ map: atlas, transparent: true, depthWrite: false, premultipliedAlpha: true });
    glowMat.onBeforeCompile = (s) => fxShader(s, false);
    glowMat.customProgramCacheKey = () => 'fx-glow';
    this.lit = new PuffLayer(litMat, max);
    this.glow = new PuffLayer(glowMat, 2600);
    // Saydamlar arasında: yoğuşma izinden sonra duman, en son ateş (dumanın içinden parlar)
    this.lit.mesh.renderOrder = 3;
    this.glow.mesh.renderOrder = 4;
    // Parlama ışığı (bloom.ts): ateşin ve parlamaların ışığı ikiz çizimle
    this.glowTwin = glowTwin(this.glow.mesh, glowTwinMaterial({ map: atlas }, (s) => fxShader(s, false), 'fx-glow'));
    this.mesh.add(this.lit.mesh, this.glow.mesh, this.glowTwin, this.flashes.mesh, this.flashes.twin, this.scorch.mesh, this.groundGlow.mesh);
  }

  /** Parlama ışığı açık mı (gameRenderer her karede verir): ateşin ışık ikizi çizilir. */
  set bloom(on: boolean) {
    this.glowTwin.visible = on;
    this.flashes.twin.visible = on;
  }

  /** Grafik kalitesi: aynı anda en çok kaç duman parçacığı (ateş ve parlamalar orantılı). */
  setLimit(n: number): void {
    this.lit.limit = Math.min(this.lit.max, n);
    this.glow.limit = Math.min(this.glow.max, Math.round(n * 0.32));
    this.persist = n >= 4000 ? 1 : n >= 2000 ? 0.7 : 0.4;
    this.scorch.setQuality(this.persist);
  }

  clear(): void {
    this.lit.clear();
    this.glow.clear();
    this.glowTwin.count = 0;
    this.flashes.clear();
    this.burns.length = 0;
    this.scorch.clear();
    this.groundGlow.clear();
  }

  spawn(pos: THREE.Vector3, o: PuffOpts): void {
    const layer = o.glow ? this.glow : this.lit;
    if (layer.puffs.length >= layer.limit) return;
    layer.puffs.push({
      pos: pos.clone(),
      vel: o.vel ? o.vel.clone() : new THREE.Vector3(),
      age: 0,
      life: o.life,
      size: o.size,
      grow: o.grow ?? 1,
      drag: o.drag ?? 1.5,
      rise: o.rise ?? 0,
      color: new THREE.Color(o.color).multiplyScalar((o.bright ?? 1) * (1 + rand(-1, 1) * (o.tint ?? 0))),
      end: o.end !== undefined ? new THREE.Color(o.end) : null,
      alpha: o.alpha ?? (o.glow ? 1 : 0.85),
      opaque: o.opaque ?? 0.8,
      fadeIn: o.fadeIn ?? 0.08,
      fadeOut: o.fadeOut ?? (o.glow ? 0.25 : 0.4),
      shape: o.soft ? 3 : Math.floor(Math.random() * 3),
      rot: Math.random() * Math.PI * 2,
      spin: rand(-0.4, 0.4),
      ground: groundLevel(pos.x, pos.z),
      stretch: o.stretch ?? 1,
      dir: o.dir ? o.dir.clone() : null,
      cool: o.cool ?? 0,
    });
  }

  /**
   * emit: efektler açık ve oyun akıyor (yerdeki yangınlar yeni topak atar). vis: efekt büyütmesi (kamera uzaklığı;
   * yangının alevi ve sütunu uzaktan da seçilsin).
   */
  update(dt: number, cam: THREE.Camera, emit = true, vis = 1): void {
    this.clock += dt;
    if (emit) this.updateBurns(dt, vis);
    this.lit.update(dt, cam);
    this.glow.update(dt, cam);
    this.glowTwin.count = this.glow.mesh.count;
    this.flashes.update(dt, cam);
    this.scorch.update(this.clock);
    this.groundGlow.update(this.clock);
  }

  // --- Kesintisiz iz ----------------------------------------------------------

  /**
   * Kaynağın (nesne + yuva: uçağın motoru, düşen parça, roket) izi: son bıraktığı yerden bu yere eşit aralıkla topak.
   * Her karede çağrılır. vel: kaynağın hızı (alev dili ondan geriye uzanır, duman biraz sürüklenir).
   */
  trail(src: object, slot: number, pos: THREE.Vector3, vis: number, kind: TrailKind, vel?: THREE.Vector3): void {
    if (kind === 'burning') this.flame(pos, vis, vel);
    let slots = this.trails.get(src);
    if (!slots) this.trails.set(src, (slots = []));
    const st = slots[slot];
    // Düşük ve Orta kalitede aralık biraz açılır (topak daha az, şerit yine kesintisiz)
    const gap = Math.max(0.3, TRAIL[kind].size * vis * TRAIL[kind].gap * (this.persist >= 1 ? 1 : this.persist >= 0.7 ? 1.2 : 1.4));
    // İlk topak, uzun aradan (duraklatma değil: oyun durunca saat de durur) ya da sıçramadan sonra baştan başla
    if (!st || this.clock - st.t > 0.5 || st.p.distanceToSquared(pos) > (gap * 40) ** 2) {
      slots[slot] = { p: pos.clone(), t: this.clock };
      this.smokePuff(pos, vis, kind, vel);
      return;
    }
    const d = st.p.distanceTo(pos);
    let n = Math.floor(d / gap);
    if (n < 1) {
      // Yavaş kaynak (yaprak gibi süzülen parça) yine de ara sıra topak bırakır
      if (this.clock - st.t > 0.25) {
        st.p.copy(pos);
        st.t = this.clock;
        this.smokePuff(pos, vis, kind, vel);
      }
      return;
    }
    const capped = n > TRAIL_MAX;
    if (capped) n = TRAIL_MAX;
    const step = capped ? d / n : gap;
    _tv.subVectors(pos, st.p).divideScalar(d);
    for (let i = 1; i <= n; i++) this.smokePuff(_tp.copy(st.p).addScaledVector(_tv, step * i), vis, kind, vel);
    if (capped) st.p.copy(pos);
    else st.p.addScaledVector(_tv, step * n);
    st.t = this.clock;
  }

  /**
   * Gondoldan atılan küçük roketin izi (2026-12-29): motoru yanarken uçuş yönünde uzayan tek ince şerit. Raydan atılan roketin
   * topaklı dumanı (`trail`) onlarca roketlik salvoda uçağı bütünüyle örtüyordu.
   */
  streak(src: object, pos: THREE.Vector3, vis: number): void {
    let slots = this.trails.get(src);
    if (!slots) this.trails.set(src, (slots = []));
    const st = slots[0];
    if (!st || this.clock - st.t > 0.5) {
      slots[0] = { p: pos.clone(), t: this.clock };
      return;
    }
    const size = 0.17 * vis;
    const d = st.p.distanceTo(pos);
    if (d < (this.persist >= 1 ? 8 : this.persist >= 0.7 ? 14 : 20)) return;
    _tv.subVectors(pos, st.p);
    this.spawn(_tp.copy(st.p).addScaledVector(_tv, 0.5), {
      size: size * rand(0.85, 1.15), life: rand(0.5, 0.75), color: 0xf0eeee, tint: 0.05, stretch: (d * 0.8) / size, dir: _tv,
      grow: 1.1, drag: 1.5, rise: 0.3, alpha: 0.34, fadeIn: 0.03, fadeOut: 0.25,
    });
    st.p.copy(pos);
    st.t = this.clock;
  }

  /** İzin tek topağı. Yanan izin dumanı ateşin aydınlattığı kahverengiden bir saniyede koyu griye döner. */
  private smokePuff(pos: THREE.Vector3, vis: number, kind: TrailKind, vel?: THREE.Vector3): void {
    const burn = kind === 'burning';
    const leak = kind === 'leak';
    const rocket = kind === 'rocket';
    const size = TRAIL[kind].size * vis;
    // Yer ve boy oynar: şerit düz bir boru değil, kenarları kabaran duman
    _bp.copy(pos).addScaledVector(randDir(), size * rand(0, 0.3));
    this.spawn(_bp, {
      // Uçağın arkasındaki hava akımı dumanı bir an sürükler, sonra durgun havada kalır
      vel: vel ? _v.copy(vel).multiplyScalar(0.2) : undefined,
      size: size * rand(0.7, 1.3),
      life: burn ? rand(2.8, 3.6) : leak ? 1.2 : rocket ? 1.6 : rand(1.8, 2.2),
      color: burn ? 0x735442 : leak ? 0xeef1f2 : rocket ? 0xe9e6ea : PALETTE.smoke,
      end: burn ? PALETTE.smokeDark : undefined,
      cool: burn ? 0.9 : 0,
      tint: 0.08,
      grow: burn ? 1.9 : leak ? 2.2 : rocket ? 1.8 : 1.6,
      drag: vel ? 2.5 : 1.5,
      rise: 0.5 * vis,
      // Topaklar üst üste bindiği için tek tek biraz daha saydam (eskiden 0,85 / 0,6 / 0,45; aralıklıydı)
      alpha: burn ? 0.65 : leak ? 0.35 : rocket ? 0.6 : 0.5,
      fadeIn: 0.04,
    });
  }

  /**
   * Yanan kaynağın alevi (her karede): dipte küçük, beyaza yakın çekirdek; hava akımıyla geriye uzanan, yana savrulan
   * iki dil (biri sarı, biri turuncu; boyları ve saydamlıkları her karede oynar: düzgün bir egzoz alevi değil, yırtık
   * ve titreyen yangın); ucunda dumanın içini aydınlatan soluk parıltı. Hızı olmayan kaynakta alev yukarı uzanır.
   */
  private flame(pos: THREE.Vector3, vis: number, vel?: THREE.Vector3): void {
    const speed = vel ? vel.length() : 0;
    const back = speed > 1 ? _fb.copy(vel!).divideScalar(-speed) : _fb.copy(_up);
    const s = vis;
    const L = Math.min(2 + speed * 0.05, 7) * vis;
    this.spawn(_fp.copy(pos).addScaledVector(back, L * 0.08), {
      vel, size: 0.35 * s * rand(0.8, 1.2), life: 0.06, color: PALETTE.fire[0], bright: 1.6, glow: true, opaque: 0.3, soft: true,
      stretch: 1.5, dir: back, drag: 4, fadeIn: 0,
    });
    for (let j = 0; j < 2; j++) {
      _fp.copy(pos).addScaledVector(back, L * rand(0.2, 0.7)).addScaledVector(randDir(), 0.3 * s);
      this.spawn(_fp, {
        vel, size: rand(0.45, 0.8) * s, life: rand(0.12, 0.22), color: j ? PALETTE.fire[1] : 0xffc46b, end: PALETTE.fire[2],
        bright: 1.35, tint: 0.15, glow: true, opaque: 0.7, alpha: rand(0.6, 0.9), stretch: rand(1.8, 3), dir: back, drag: 4,
        fadeIn: 0, fadeOut: 0.4,
      });
    }
    if (Math.random() < 0.5) {
      this.spawn(_fp.copy(pos).addScaledVector(back, L * 0.8), {
        vel, size: 1.4 * s, life: 0.5, color: PALETTE.fire[1], end: PALETTE.fire[2], bright: 1.1, glow: true, opaque: 0,
        soft: true, alpha: 0.3, drag: 3, fadeIn: 0.1, fadeOut: 0.3,
      });
    }
  }

  // --- Yerde yanan enkaz -----------------------------------------------------

  /** Enkaz yangını başlat (düşen uçağın ya da gövde parçasının yere çarptığı yer; suda yanmaz). */
  burn(pos: THREE.Vector3): void {
    if (terrainHeight(pos.x, pos.z) < 0) return;
    if (this.burns.length >= BURN_MAX) this.burns.shift();
    const life = rand(30, 60) * Math.max(0.5, this.persist);
    this.burns.push({ pos: pos.clone(), age: 0, life, fire: 0, smoke: 0 });
    this.groundGlow.add(pos, rand(28, 36), 'burn', this.clock, life);
  }

  /**
   * Yangınlar: dipte yükselip kora dönen alev dilleri, üstünde rüzgârla yatan duman sütunu (sıcak duman ~10 m/sn
   * yükselir, yapı dumanı gibi 200 m'yi bulur). Son %45'inde söner: alevler küçülür, duman açılıp incelir.
   */
  private updateBurns(dt: number, vis: number): void {
    if (dt <= 0) return;
    const rate = Math.max(0.5, this.persist);
    // Uzaktan bakışta büyür (yakında gerçek boy; 2,5 km'de ~2,3 kat, en çok 4 kat)
    const g = Math.min(Math.max(Math.sqrt(vis), 1), 4);
    for (let i = this.burns.length - 1; i >= 0; i--) {
      const b = this.burns[i];
      b.age += dt;
      if (b.age >= b.life) {
        this.burns.splice(i, 1);
        continue;
      }
      const k = 1 - smoothstep(0.55, 1, b.age / b.life);
      b.fire -= dt;
      b.smoke -= dt;
      if (b.fire <= 0) {
        b.fire = rand(0.06, 0.12) / rate;
        // Başta 5–10 m'lik alevler (yakıt), sönerken küçülür
        _bp.set(b.pos.x + rand(-4, 4), b.pos.y + rand(0.3, 1.5), b.pos.z + rand(-4, 4));
        this.spawn(_bp, {
          vel: _bv.set(rand(-0.5, 0.5), rand(3, 6), rand(-0.5, 0.5)), size: rand(2.5, 4.5) * (0.35 + 0.65 * k) * g, life: rand(0.5, 0.9),
          color: PALETTE.fire[Math.random() < 0.3 ? 0 : 1], end: PALETTE.fire[2], bright: 1.4, tint: 0.1, glow: true, opaque: 0.85,
          stretch: 1.7, dir: _up, rise: 2, drag: 1.5, grow: 0.3, fadeIn: 0.08, fadeOut: 0.4,
        });
      }
      if (b.smoke <= 0) {
        b.smoke = rand(0.22, 0.32) / rate;
        _bp.set(b.pos.x + rand(-3, 3), b.pos.y + 2.5, b.pos.z + rand(-3, 3));
        // Yakıt yangını: dipte yoğun kara duman, yükseldikçe koyu griye açılır; sönerken griye döner (2026-12-11; eskiden
        // ince açık gri bir ipti)
        this.spawn(_bp, {
          vel: _bv.set(rand(-1, 1), rand(7, 10) * (0.5 + 0.5 * k), rand(-1, 1)), size: rand(3.6, 5.5) * (0.6 + 0.4 * k) * g,
          life: rand(14, 20) * rate, color: k > 0.5 ? 0x2b2725 : PALETTE.smokeDark, end: k > 0.5 ? 0x57524f : PALETTE.smoke,
          cool: rand(8, 12), tint: 0.12, grow: 3, rise: 2.5, drag: 0.25, alpha: 0.55 + 0.3 * k, fadeIn: 0.03,
        });
      }
    }
  }

  // --- Hazır efektler -------------------------------------------------------

  /**
   * Havada infilak, evreleriyle (vel: uçağın hızı; ateş topu ve bulut bir an onunla sürüklenir):
   * 1. Flaş: göz kamaştıran kısa beyaz parlama (0,12 sn), ardından turuncu parıltı.
   * 2. Ateş topu: yakıt ve cephane; beyaz-sarı çekirdekten turuncuya, kora döner; çabuk genişler, yavaşlayıp yükselir.
   * 3. Kıvılcım ve yanan küçük parçalar: hız yönünde uzayan çizgiler, yerçekimiyle eğilir.
   * 4. Bulut: ateşin aydınlattığı kahverengiden iki saniyede koyu griye; yavaş genişler, rüzgârla kayar, yarım dakika
   *    kadar asılı kalır (eskiden tek düze koyu yığın 3–6 sn'de kayboluyordu). İçinde bir süre soluk turuncu parıltı.
   * Yanan büyük parçaların duman izleri (`Debris`, `Wrecks`) bulutun dışına kollar gibi uzanır.
   */
  airExplosion(pos: THREE.Vector3, vis: number, size = 6, vel?: THREE.Vector3): void {
    const k = Math.max(1, size / 6);
    const s = Math.max(vis, 1);
    const carry = (f: number) => (vel ? _bv.copy(vel).multiplyScalar(f) : _bv.set(0, 0, 0));
    this.spawn(pos, {
      size: 11 * k + 4 * s, life: 0.12, color: PALETTE.fire[0], bright: 2, glow: true, opaque: 0, soft: true, grow: 0.8,
      fadeIn: 0, fadeOut: 0.05,
    });
    this.spawn(pos, {
      vel: carry(0.5), size: 6 * k + 2 * s, life: 0.3, color: 0xffb35a, end: PALETTE.fire[2], bright: 1.4, glow: true, opaque: 0,
      alpha: 0.7, soft: true, grow: 1, drag: 3, fadeIn: 0, fadeOut: 0.2,
    });
    // Ateş topu çok sayıda küçük, renkleri karışık dilden: tek düze turuncu top değil, sarı çekirdekler ve kızıl kenarlar
    const balls = [PALETTE.fire[0], PALETTE.fire[1], PALETTE.fire[1], 0xe0642a];
    for (let i = 0; i < 18; i++) {
      const d = randDir();
      this.spawn(_bp.copy(pos).addScaledVector(d, rand(0, 2.5) * k), {
        vel: d.multiplyScalar(rand(6, 18) * k + rand(1, 4) * s).add(carry(0.5)),
        size: rand(1.8, 3.2) * k + rand(0.6, 1.4) * s, life: rand(0.6, 1.3),
        color: balls[i % 4], end: PALETTE.fire[2], bright: 1.5, tint: 0.2, glow: true, opaque: rand(0.6, 1), grow: 1.6, drag: 3,
        rise: 3, fadeIn: 0.03, fadeOut: 0.35,
      });
    }
    for (let i = 0; i < 12; i++) {
      this.spawn(pos, {
        vel: randDir().multiplyScalar(rand(25, 60) * Math.sqrt(k)).add(carry(0.6)),
        size: rand(0.25, 0.45) * Math.sqrt(k) * Math.min(s, 4), life: rand(0.5, 1.2), color: 0xffc070, end: PALETTE.fire[2], bright: 1.6,
        glow: true, opaque: 0, soft: true, stretch: 6, drag: 1.2, rise: -G * 0.8, grow: 0, fadeIn: 0, fadeOut: 0.5,
      });
    }
    // Bulut: çok sayıda küçük topak; her biri uçağın hızından farklı pay alır, bulut uçuş yönünde uzar (havada infilak
    // eden uçak yolunda uzun bir is lekesi bırakır). Kimi topak hemen belirir: kara duman ateş topunun içinden çıkar.
    const life = 20 * this.persist;
    for (let i = 0, n = this.persist >= 1 ? 22 : 16; i < n; i++) {
      const d = randDir();
      this.spawn(_bp.copy(pos).addScaledVector(d, rand(0, 3) * k), {
        vel: d.multiplyScalar(rand(3, 10) * k + s).add(carry(rand(0.05, 0.7))),
        size: rand(2.2, 4) * k + rand(0.8, 1.6) * s, life: life * rand(0.8, 1.4),
        color: 0x6e4a36, end: i % 3 ? 0x4a4543 : PALETTE.smokeDark, cool: rand(1.5, 2.5), tint: 0.12, grow: 2.6, rise: 0.8,
        drag: 1.4, alpha: 0.8, fadeIn: (i % 4 ? 0.03 : 0.005) / Math.max(this.persist, 0.4), fadeOut: 0.45,
      });
    }
    for (let i = 0; i < 3; i++) {
      this.spawn(_bp.copy(pos).addScaledVector(randDir(), rand(0, 3) * k), {
        vel: carry(0.35), size: (6 + i * 2) * k + 2 * s, life: rand(1.2, 1.8), color: PALETTE.fire[1], end: PALETTE.fire[2],
        bright: 1.1, glow: true, opaque: 0, soft: true, alpha: 0.4, drag: 1.4, grow: 0.8, fadeIn: 0.1, fadeOut: 0.3,
      });
    }
  }

  /** Dumanın ömür payı (kalite): füze dumanı da buna uyar. */
  get keep(): number {
    return this.persist;
  }

  /**
   * Füze raydan çıkıyor: ağır beyaz duman öbeği uçağın arkasında asılı kalır (öbek hızla yavaşlar, uçak onu geride bırakır).
   * İlk alevin parlaması füzeyle gider: missiles.ts. vel: uçağın hızı.
   */
  missileLaunch(pos: THREE.Vector3, vel: THREE.Vector3, vis: number): void {
    const s = Math.min(Math.max(vis, 1), 6);
    const back = _bd.copy(vel).normalize().multiplyScalar(-1);
    const n = this.persist >= 1 ? 9 : this.persist >= 0.7 ? 6 : 4;
    for (let i = 0; i < n; i++) {
      const d = randDir();
      this.spawn(_bp.copy(pos).addScaledVector(back, rand(0.8, 4.2)).addScaledVector(d, rand(0, 0.35)), {
        vel: _bv.copy(vel).multiplyScalar(rand(0.25, 0.8)).addScaledVector(d, rand(0.5, 2.2)), size: rand(0.35, 0.65) + 0.25 * s, life: rand(2.2, 4.2) * Math.max(this.persist, 0.5),
        color: 0xf3f4f7, bright: 2.3, tint: 0.06, grow: 3.4, rise: 0.3, drag: 3.4, alpha: 0.42, fadeIn: 0.02, fadeOut: 0.75,
      });
    }
  }

  /** Flare ya da chaff kutudan fırlıyor: fişeğin kısa çakması ve gri dumanı; chaff'ta açılan demetin gümüşi pusu. vel: fişeğin hızı. */
  decoyEject(pos: THREE.Vector3, vel: THREE.Vector3, flare: boolean, vis: number): void {
    const s = Math.min(Math.max(vis, 1), 5);
    this.spawn(pos, { vel, size: 0.2 + 0.12 * s, life: 0.05, color: 0xffd9a0, bright: 1.2, glow: true, opaque: 0, soft: true, alpha: 0.6, drag: 3, grow: 0.8, fadeIn: 0, fadeOut: 0.03 });
    for (let i = 0, n = this.persist >= 0.7 ? 3 : 2; i < n; i++) {
      const d = randDir();
      this.spawn(_bp.copy(pos).addScaledVector(d, 0.1), {
        vel: _bv.copy(vel).multiplyScalar(rand(0.6, 0.95)).addScaledVector(d, rand(0.5, 2)), size: rand(0.25, 0.4) + 0.12 * s, life: rand(0.35, 0.6), color: 0xf6f7f9, bright: 2.7, tint: 0.04,
        soft: true, grow: 3.4, drag: 4, alpha: 0.3, fadeIn: 0.02, fadeOut: 0.85,
      });
    }
    if (flare) return;
    // Chaff'ın gümüşi pusu: ince ve yumuşak, demetle birlikte uzar
    for (let i = 0, n = this.persist >= 1 ? 7 : 4; i < n; i++) {
      const d = randDir();
      this.spawn(_bp.copy(pos).addScaledVector(d, 0.15), {
        vel: _bv.copy(vel).multiplyScalar((i + 0.5) / n).addScaledVector(d, rand(0.5, 2.5)), size: rand(1, 1.5) + 0.3 * s, life: rand(3, 5.5) * Math.max(this.persist, 0.5), color: 0xf4f7fb, bright: 2.7, tint: 0.03,
        soft: true, grow: 2.6, rise: -0.3, drag: 9, alpha: 0.13, fadeIn: 0.05, fadeOut: 0.8,
      });
    }
  }

  /** Yanan flare'den bu karede damlayan kıvılcımlar (saniyede ~26 tane; k: yanma payı). */
  flareSparks(pos: THREE.Vector3, vel: THREE.Vector3, k: number, dt: number, night: number): void {
    const want = 26 * k * dt * Math.max(this.persist, 0.35);
    for (let i = 0, n = Math.floor(want) + (Math.random() < want % 1 ? 1 : 0); i < n; i++) {
      const d = randDir();
      this.spawn(_bp.copy(pos).addScaledVector(vel, -rand(0, dt)), {
        vel: _bv.copy(vel).multiplyScalar(rand(0.55, 0.85)).addScaledVector(d, rand(2, 9)), size: rand(0.02, 0.045), life: rand(0.2, 0.6), color: night > 0.5 ? 0xffe2b0 : 0xffa446, end: 0xff7a26, bright: 1 + 0.3 * night,
        // Gündüz göğe ışık gibi eklenince beyaz çizgi oluyordu: arkasını örter, turuncu kalır
        glow: true, opaque: 0.8 * (1 - night), soft: true, stretch: rand(7, 16), drag: 1.7, rise: -G * 0.8, grow: 0, fadeIn: 0, fadeOut: 0.55,
      });
    }
  }

  /**
   * Füzenin harp başlığı (4,5 kg, parçacıklı): keskin beyaz flaş, bir an süren küçük ateş topu, dört yana iğne gibi parça
   * çizgileri, füzenin gidiş yönünde uzayan kirli gri bulut. Uçağın infilakından belirgin küçük; isabette (hit) kıvılcımı bol.
   */
  missileBurst(pos: THREE.Vector3, vel: THREE.Vector3, hit: boolean, vis: number): void {
    const s = Math.min(Math.max(vis, 1), 9);
    const q = this.persist;
    this.spawn(pos, { size: 3.6 + 2 * s, life: 0.08, color: 0xfff6e6, bright: 1.9, glow: true, opaque: 0, soft: true, grow: 0.7, fadeIn: 0, fadeOut: 0.04 });
    this.spawn(pos, {
      vel: _bv.copy(vel).multiplyScalar(0.12), size: 3.4 + 1.3 * s, life: 0.24, color: 0xffc070, end: PALETTE.fire[2], bright: 1.4, glow: true, opaque: 0, alpha: 0.75,
      soft: true, grow: 1, drag: 4, fadeIn: 0, fadeOut: 0.15,
    });
    for (let i = 0, n = q >= 1 ? 9 : 6; i < n; i++) {
      const d = randDir();
      this.spawn(_bp.copy(pos).addScaledVector(d, rand(0, 0.7)), {
        vel: d.multiplyScalar(rand(8, 20) + rand(1, 3) * s).addScaledVector(vel, 0.09), size: rand(0.7, 1.3) + rand(0.25, 0.6) * s, life: rand(0.22, 0.5),
        color: i % 3 ? 0xffe0a0 : 0xffffff, end: i % 2 ? PALETTE.fire[2] : 0x6e4a36, bright: 1.6, tint: 0.18, glow: true, opaque: rand(0.5, 1), grow: 1.7, drag: 5,
        fadeIn: 0, fadeOut: 0.3,
      });
    }
    // Parçalar: füzenin hızını taşıdıkları için koni öne yatık; isabette sıcak kıvılcım daha uzun sürer
    for (let i = 0, n = Math.round((hit ? 44 : 32) * Math.max(q, 0.45)); i < n; i++) {
      const d = randDir();
      const v = rand(70, 210);
      this.spawn(_bp.copy(pos).addScaledVector(d, 0.6), {
        vel: d.multiplyScalar(v).addScaledVector(vel, 0.22), size: rand(0.05, 0.11) * Math.min(s, 5) + 0.02, life: rand(0.14, 0.4) * (hit ? 1.5 : 1), color: i % 3 ? 0xffd08a : 0xfff4de, end: 0xff7a2a,
        bright: 1.7, glow: true, opaque: 0, soft: true, stretch: rand(10, 24), drag: 3.2, rise: -G * 0.5, grow: 0, fadeIn: 0, fadeOut: 0.6,
      });
    }
    // Bulut: önce ateşin rengi, sonra kirli gri; merkez yoğun, kenarda topaklar kopar
    const life = 9 * Math.max(q, 0.45);
    for (let i = 0, n = q >= 1 ? 13 : q >= 0.7 ? 9 : 6; i < n; i++) {
      const d = randDir();
      const f = rand(0, 1) ** 1.6;
      this.spawn(_bp.copy(pos).addScaledVector(d, rand(0.1, 1.1)), {
        vel: d.multiplyScalar(rand(2, 11)).addScaledVector(vel, 0.02 + 0.15 * f), size: rand(0.9, 1.6) + rand(0.3, 0.6) * s, life: life * rand(0.7, 1.4),
        color: 0xa87a58, end: i % 3 ? 0x9d9893 : 0x726c67, bright: 1.35, cool: rand(0.25, 0.6), tint: 0.12, grow: 2.7, rise: 0.4, drag: 3.6, alpha: 0.78, fadeIn: i % 3 ? 0.012 : 0.002, fadeOut: 0.5,
      });
    }
  }

  /**
   * Yerde patlama (2026-12-11; size: bombanın etki yarıçapı, m). Bomba toprağı ve dumanı fışkırtır:
   * 1. Flaş ve kısa ateş topu (0,2–0,6 sn): beyaz çekirdekten turuncuya, kora. Kara duman ateşin içinden hemen çıkar.
   * 2. Toprak dilleri (taç): koyu toprak dik ve yana fırlar, hız yönünde uzar, yerçekimiyle yavaşlayıp dağılır.
   * 3. Kara-kahverengi duman sütunu: hızla yükselir, yavaşlayıp genişler, rüzgârla yatar, griye açılır (15–20 sn).
   * 4. Yere yayılan toz halkası: soluk toprak renginde, kısa.
   * 5. Pus: vurulan yerin üstünde yarım dakika kadar seyrek, griye dönen bulut.
   * Suda ateş ve toprak yok (`waterBurst`). fuel: düşen uçak (büyük yakıt ateşi, kara duman, az toprak).
   * vis: kamera uzaklığı büyütmesi (fxScale): toprak ve duman uzaktan bakışta biraz büyür (en çok 3 kat).
   * Düşük ve Orta kalitede topak sayısı azalır, duman kısa sürer (`persist`). mark: yerde krater (yakıtta is lekesi)
   * bırakır (`scorch.ts`; yıkılan yapının patlamasında yok: yıkıntı modeli var).
   */
  groundExplosion(pos: THREE.Vector3, size: number, vis = 1, fuel = false, mark = true): void {
    const g = Math.min(Math.max(Math.sqrt(vis) * 0.85, 1), 3);
    const q = this.persist;
    const cnt = (k: number) => Math.max(1, Math.round(k * (q >= 1 ? 1 : q >= 0.7 ? 0.8 : 0.6)));
    if (terrainHeight(pos.x, pos.z) < -0.5) {
      this.waterBurst(pos, size, g, cnt);
      return;
    }
    if (mark) this.scorch.add(pos, fuel ? rand(12, 16) : size * 0.55, fuel ? 'burn' : 'crater', this.clock);
    this.groundGlow.add(pos, size * (fuel ? 2.2 : 1.5), 'flash', this.clock, 1.2);
    const desert = mapById(terrainMap.id).biome === 'desert';
    const fb = Math.min(g, 2);
    this.spawn(_p.copy(pos).setY(pos.y + size * 0.2), {
      size: size * 0.55 * fb, life: 0.1, color: PALETTE.fire[0], bright: 1.8, glow: true, opaque: 0, soft: true, fadeIn: 0, fadeOut: 0.1,
    });
    // Ateş topu: renkleri karışık küçük diller (düz turuncu bir top değil); yakıtta büyük, uzun ve yükselen
    const balls = [PALETTE.fire[0], 0xffc46b, PALETTE.fire[1], 0xe0642a];
    for (let i = 0, n = fuel ? 18 : 12; i < n; i++) {
      const v = randDir();
      v.y = Math.abs(v.y) * 1.3 + 0.2;
      this.spawn(_p.copy(pos).addScaledVector(v, size * 0.05), {
        vel: v.multiplyScalar(rand(0.4, 1.1) * size * (fuel ? 0.5 : 1)), size: size * rand(0.12, 0.24) * (fuel ? 1.6 : 1) * fb,
        life: fuel ? rand(0.8, 1.6) : rand(0.25, 0.6), color: balls[i % 4], end: PALETTE.fire[2], bright: 1.5, tint: 0.2, glow: true,
        opaque: rand(0.6, 1), grow: fuel ? 1.6 : 1.2, drag: 3, rise: fuel ? 8 : 2, fadeIn: 0.03, fadeOut: 0.3,
      });
    }
    // Toprak dilleri: her dil aynı doğrultuda üç topak (hızları farklı: fışkıran bir şerit); hız yönünde uzar
    const earth = desert ? 0x6e4630 : 0x3d3229;
    const earthEnd = desert ? 0x9c7a5e : 0x7a6e62;
    for (let i = 0, n = cnt(fuel ? 6 : 11); i < n; i++) {
      const a = rand(0, Math.PI * 2);
      const tilt = rand(0.15, 0.8);
      _dv.set(Math.cos(a) * tilt, 1, Math.sin(a) * tilt).normalize();
      const sp = rand(1.4, 2.6) * Math.min(size, 55) * (fuel ? 0.6 : 1);
      for (let j = 0; j < 3; j++) {
        this.spawn(pos, {
          vel: _v.copy(_dv).multiplyScalar(sp * (1 - j * 0.22)), size: size * rand(0.05, 0.085) * g * (1 + j * 0.3),
          life: rand(1.5, 2.3), color: earth, end: earthEnd, tint: 0.12, grow: 1.4 + j * 0.6, drag: 1.1, rise: -G * 1.5,
          alpha: 0.95 - j * 0.15, fadeIn: 0.01, fadeOut: 0.5, stretch: 2.4,
        });
      }
    }
    // Duman sütunu: kara-kahverengi, ateşin içinden çıkar, yükselip genişler, griye açılır
    const life = Math.max(q, 0.7);
    for (let i = 0, n = cnt(8); i < n; i++) {
      const v = randDir().multiplyScalar(0.25);
      v.y = rand(0.55, 1);
      this.spawn(_p.copy(pos).setY(pos.y + size * 0.05), {
        vel: v.multiplyScalar(size * rand(0.9, 1.3) * (fuel ? 0.6 : 1)), size: size * rand(0.14, 0.24) * g * (fuel ? 1.3 : 1),
        life: rand(8, 12) * life, color: fuel ? 0x2a2624 : 0x3f352d, end: fuel ? 0x4a4643 : 0x6b645d, cool: rand(4, 7), tint: 0.12,
        grow: 2.2, rise: fuel ? 3 : 1.5, drag: 1.2, alpha: 0.85, fadeIn: i % 3 ? 0.015 : 0.004, fadeOut: 0.35,
      });
    }
    // Toz halkası: yere yayılır (soluk toprak rengi, koyu dumanın dibinde)
    const surge = desert ? 0xb08c6c : 0x9a8b74;
    for (let i = 0, n = cnt(12); i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rand(-0.25, 0.25);
      this.spawn(_p.copy(pos).setY(pos.y + size * 0.06), {
        vel: _v.set(Math.cos(a), 0.05, Math.sin(a)).multiplyScalar(rand(1.5, 2.3) * size), size: size * rand(0.12, 0.2) * g,
        life: rand(2, 3.5) * Math.max(q, 0.6), color: surge, end: 0xa8a197, tint: 0.12, grow: 2.2, drag: 2.4, rise: 0.4, alpha: 0.6,
        fadeIn: 0.04, fadeOut: 0.3,
      });
    }
    // Pus: sütun dağılırken yavaşça belirir, rüzgârla kayar (yalnız Yüksek ve Orta: ekranı en çok dolduran parça)
    for (let i = 0, n = q >= 1 ? 2 : q >= 0.7 ? 1 : 0; i < n; i++) {
      _p.set(pos.x + rand(-0.4, 0.4) * size, pos.y + size * rand(0.4, 0.9), pos.z + rand(-0.4, 0.4) * size);
      this.spawn(_p, {
        vel: _v.set(rand(-2, 2), rand(1, 3), rand(-2, 2)), size: size * rand(0.26, 0.36) * g, life: rand(18, 26) * life,
        color: fuel ? 0x45413e : 0x5f5850, end: 0x8f8b86, cool: 10, tint: 0.1, grow: 1.6, rise: 0.3, drag: 0.6, alpha: 0.4,
        fadeIn: 0.12, fadeOut: 0.4,
      });
    }
  }

  /** Suya düşen bomba: beyaz su sütunu (yerçekimiyle çöker), yana yayılan sıçrama halkası, sonra buğu. */
  private waterBurst(pos: THREE.Vector3, size: number, g: number, cnt: (k: number) => number): void {
    this.spawn(_p.copy(pos).setY(pos.y + size * 0.1), {
      size: size * 0.3 * Math.min(g, 2), life: 0.08, color: PALETTE.fire[0], bright: 1.4, glow: true, opaque: 0, soft: true, fadeIn: 0,
    });
    for (let i = 0, n = cnt(12); i < n; i++) {
      const a = rand(0, Math.PI * 2);
      const tilt = rand(0, 0.35);
      _dv.set(Math.cos(a) * tilt, 1, Math.sin(a) * tilt).normalize();
      const sp = rand(1.6, 3) * Math.min(size, 55);
      for (let j = 0; j < 2; j++) {
        this.spawn(_p.copy(pos).setY(pos.y + 0.5), {
          vel: _v.copy(_dv).multiplyScalar(sp * (1 - j * 0.3)), size: size * rand(0.06, 0.1) * g * (1 + j * 0.4),
          life: rand(2, 3), color: PALETTE.splash, end: 0xdfe6e8, bright: 1.15, tint: 0.05, grow: 1.6 + j * 0.6, drag: 0.9, rise: -G * 1.4,
          alpha: 0.9 - j * 0.2, fadeIn: 0.01, fadeOut: 0.5, stretch: 2.6,
        });
      }
    }
    for (let i = 0, n = cnt(12); i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rand(-0.25, 0.25);
      this.spawn(_p.copy(pos).setY(pos.y + size * 0.05), {
        vel: _v.set(Math.cos(a), 0.12, Math.sin(a)).multiplyScalar(rand(1.8, 2.6) * size), size: size * rand(0.1, 0.16) * g,
        life: rand(1.5, 2.5), color: 0xe8eef0, bright: 1.15, grow: 2, drag: 2.4, rise: -1, alpha: 0.65, fadeIn: 0.03, fadeOut: 0.35,
      });
    }
    for (let i = 0, n = cnt(5); i < n; i++) {
      _p.set(pos.x + rand(-0.3, 0.3) * size, pos.y + size * rand(0.3, 1.2), pos.z + rand(-0.3, 0.3) * size);
      this.spawn(_p, {
        vel: _v.set(rand(-1, 1), rand(0.5, 2), rand(-1, 1)), size: size * rand(0.25, 0.4) * g, life: rand(6, 10) * Math.max(this.persist, 0.5),
        color: 0xdfe5e8, tint: 0.05, grow: 2.5, rise: 0.3, drag: 0.8, alpha: 0.35, fadeIn: 0.15, fadeOut: 0.4,
      });
    }
  }

  /**
   * Yapı yıkıldı (2026-12-11; size: yapının yarıçapı, m): patlamanın üstüne çöken binanın tozu. Tuğla ve sıva tozu açık
   * gri-bej, yere yayılan geniş halka ve yavaş kabaran bulut. Krater bırakmaz (yıkıntı modeli var).
   */
  collapse(pos: THREE.Vector3, size: number, vis: number): void {
    this.groundExplosion(pos, size * 0.7, vis, false, false);
    const g = Math.min(Math.max(Math.sqrt(vis) * 0.85, 1), 3);
    const q = this.persist;
    const n = Math.round(16 * (q >= 1 ? 1 : q >= 0.7 ? 0.8 : 0.6));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rand(-0.2, 0.2);
      this.spawn(_p.copy(pos).setY(pos.y + size * 0.1), {
        vel: _v.set(Math.cos(a), 0.08, Math.sin(a)).multiplyScalar(rand(0.9, 1.5) * size), size: size * rand(0.14, 0.22) * g,
        life: rand(6, 10) * Math.max(q, 0.6), color: 0xa39a8c, end: 0xb9b4ac, tint: 0.1, grow: 2.2, drag: 1.6, rise: 0.6, alpha: 0.7,
        fadeIn: 0.03, fadeOut: 0.4,
      });
    }
    for (let i = 0, m = Math.ceil(n / 3); i < m; i++) {
      const v = randDir().multiplyScalar(0.3);
      v.y = rand(0.3, 0.6);
      this.spawn(_p.copy(pos).setY(pos.y + size * 0.15), {
        vel: v.multiplyScalar(size), size: size * rand(0.2, 0.3) * g, life: rand(8, 12) * Math.max(q, 0.6), color: 0x8f877b, end: 0xaaa59d,
        cool: 5, tint: 0.1, grow: 2.4, drag: 1.2, rise: 0.8, alpha: 0.6, fadeIn: 0.05, fadeOut: 0.4,
      });
    }
  }

  /** Uçak yere çakıldı: yakıt ateşi ve kara duman, sonra enkaz yarım dakika ile bir dakika yanar. */
  crash(pos: THREE.Vector3, vis: number): void {
    this.groundExplosion(pos, 30, vis, true);
    this.burn(pos);
  }

  /**
   * size: 1 ağır flak, 0.5 orta kalibre kendini imha. Patlayan mermi: bir an kırmızı-turuncu flaş, sıcak parça
   * çizgileri ve keskin kenarlı kara bulut. Bulut ağır topta 20 sn'ye kadar asılı kalır, yavaşça genişleyip incelir ve
   * rüzgârla kayar (eskiden 2–3 sn'de sönüyordu; bombardıman kolunun geçtiği gök hiç dolmuyordu). Orta kalibrenin
   * bulutu küçük ve açık gri, 6–9 sn.
   */
  flak(pos: THREE.Vector3, vis: number, size = 1): void {
    const heavy = size >= 1;
    const s = Math.min(Math.max(vis, 1), 4) * size;
    this.spawn(pos, { size: 3 * s, life: 0.08, color: PALETTE.fire[0], bright: 1.8, glow: true, opaque: 0, soft: true, fadeIn: 0 });
    // Kırmızı-turuncu parıltı eklemeli: sönerken kahverengi bir leke bırakmasın
    this.spawn(pos, {
      size: 3.6 * s, life: 0.2, color: 0xff7a3a, end: PALETTE.fire[2], bright: 1.4, glow: true, opaque: 0, alpha: 0.8, soft: true, fadeIn: 0,
    });
    for (let i = 0; i < (heavy ? 5 : 2); i++) {
      this.spawn(pos, {
        vel: randDir().multiplyScalar(rand(120, 180)), size: 0.22 * s, life: rand(0.08, 0.14), color: 0xffb060, bright: 1.5,
        glow: true, opaque: 0, soft: true, stretch: 8, drag: 0.5, grow: 0, fadeIn: 0, fadeOut: 0.3,
      });
    }
    const life = (heavy ? rand(16, 24) : rand(6, 9)) * this.persist;
    // Ağır topun bulutu bir bombardıman uçağı boyunda (çapı ~8 m, ömür sonunda ~25 m)
    // (2026-12-11) Birkaç küçük topaktan düzensiz biçim; kara başlar, rüzgârda incelirken griye açılır (eskiden düz kara leke)
    for (let i = 0, n = heavy ? (this.persist >= 1 ? 5 : 3) : 2; i < n; i++) {
      this.spawn(_bp.copy(pos).addScaledVector(randDir(), (heavy ? 2.2 : 1.6) * s * rand(0.3, 1)), {
        vel: randDir().multiplyScalar(rand(3, 8) * s), drag: 2.5, size: (heavy ? rand(3, 4.2) : rand(2.4, 3.4)) * s, life: life * rand(0.85, 1.15),
        color: heavy ? 0x2e2c30 : 0x8d8a8e, end: heavy ? 0x77747a : 0xa3a0a4, cool: life * 1.2, tint: 0.1, grow: heavy ? 2.4 : 1.6,
        alpha: 0.9, fadeIn: 0.004, fadeOut: 0.3,
      });
    }
  }

  hit(pos: THREE.Vector3, vis: number): void {
    this.spawn(pos, { size: 1.6 * Math.min(vis, 8), life: 0.18, color: 0xfff0b0, bright: 1.4, glow: true, opaque: 0, soft: true, fadeIn: 0 });
  }

  /** Yere düşen mermi: toz ya da su sıçraması. */
  groundHit(pos: THREE.Vector3, vis: number, water: boolean): void {
    const s = Math.min(Math.max(vis, 1), 5);
    this.spawn(pos, {
      vel: new THREE.Vector3(0, rand(2, 5) * s, 0), size: rand(1.2, 2.2) * s, life: rand(0.5, 0.9),
      color: water ? PALETTE.splash : PALETTE.dust, grow: 0.8, drag: 3, alpha: 0.8, fadeIn: 0.05,
    });
  }

  muzzle(pos: THREE.Vector3, vis: number): void {
    this.spawn(pos, { size: 0.9 * Math.min(vis, 6), life: 0.06, color: PALETTE.fire[0], bright: 1.5, glow: true, opaque: 0.3, soft: true, fadeIn: 0 });
  }

  /** Uçağın topu: namlu ağzında kısa, yırtık alev; uçakla birlikte gider (host) ve duman bırakmaz. s: modelin büyütmesi. */
  airGun(pos: THREE.Vector3, dir: THREE.Vector3, bore: number, s: number, host: FlashHost): void {
    gunFlash(this.flashes, pos, dir, bore, 'plain', s, 0, host);
  }

  /**
   * Uçaksavar topunun atışı (namlu ucunda, namlu doğrultusunda; bore mm; device: ağız düzeneği, structures.ts muzzleDevice).
   * 45 mm ve üstünde gaz topu (alev içeriden soğuyup barut dumanına döner), altında küçük, yırtık alev ve ince duman; ikisi de
   * gerçek hacimden çekilmiş karelerle (MuzzleFlashes). Ağız freninde öndeki alev kısa, gazın çoğu iki yana (biraz geriye) çıkar;
   * alev gizleyicide alev kısa ve sönük. Ağır topta (75 mm ve üstü) namlunun altından toz (kışın kar) kalkar. Atışın ışığı topu
   * ve mevzisini bir an aydınlatır (gece belirgin). vis: uzaklıkla büyütme (fxScale).
   */
  gunFire(pos: THREE.Vector3, dir: THREE.Vector3, vis: number, bore: number, ground: THREE.Vector3 | null, device: MuzzleDevice = 'plain'): void {
    const st = muzzleStyle(bore);
    const s = Math.min(Math.max(vis, 1), 4);
    const hider = device === 'hider';
    const heavy = bore >= 75;
    gunFlash(this.flashes, pos, dir, bore, device, s, this.persist >= 1 ? 1 : 0.35 + 0.65 * this.persist);
    muzzleBasis(dir);
    // Ağır topta birkaç kıvılcım: yanan barut taneleri, kısa çizgiler (hafif topta alevden çıkan düz çizgi gibi duruyordu)
    if (heavy && this.persist > 0.5) {
      for (let i = 0; i < 5; i++) {
        _v.copy(dir).addScaledVector(_side, rand(-0.35, 0.35)).addScaledVector(_upx, rand(-0.35, 0.35)).multiplyScalar(st.len * rand(5, 9) * s);
        this.spawn(_p.copy(pos).addScaledVector(dir, st.len * 0.15 * s), {
          vel: _v, size: 0.011 * st.len * s, life: rand(0.1, 0.22), color: 0xffa040, end: 0xff4a10, bright: 1.1,
          glow: true, opaque: 0.2, soft: true, stretch: 11, drag: 5, rise: -5, grow: 0, fadeIn: 0, fadeOut: 0.4,
        });
      }
    }
    // Işık: topun modeli ve mevzisi (arch.ts)
    this.flashes.light(_fp.copy(pos).addScaledVector(dir, st.len * 0.2), st.len * 1.3, (hider ? 0.6 : 1) * (heavy ? 1.5 : bore >= 37 ? 1.1 : 0.7), st.fire * 1.6);
    if (!ground || !heavy) return;
    // Ağır top: ağız basıncı namlunun altındaki toprağı (kışın karı) kaldırır, topun çevresinde, namlunun baktığı yana ağır
    const snow = snowU.snowOn.value > 0;
    for (let i = 0; i < 5; i++) {
      const a = Math.atan2(dir.x, dir.z) + rand(-1.3, 1.3);
      _p.set(ground.x + Math.sin(a) * 2.2 * s, ground.y + 0.4, ground.z + Math.cos(a) * 2.2 * s);
      _v.set(Math.sin(a), 0.25, Math.cos(a)).multiplyScalar(rand(2, 4) * s);
      this.spawn(_p, { vel: _v, size: 1.4 * s, life: 1.8, color: snow ? 0xf1f4f8 : PALETTE.dust, grow: 2.2, drag: 1.6, rise: 0.2, alpha: 0.4, tint: snow ? 0.03 : 0.1, fadeIn: 0.05 });
    }
  }

  /**
   * Hasarlı yapının duman sütunu: sıcak duman ~10 m/s yükselir (yüz metreleri bulur), dipte dar, yükseldikçe
   * genişler, rüzgârla yatar; ağır hasarda koyu ve dibinde alev.
   */
  buildingSmoke(pos: THREE.Vector3, heavy: boolean, scale = 1): void {
    // scale (kayıt kipi): ömür ve büyüme çarpanı; sütun yüzlerce metre daha yükselir, tepede rüzgârla yayılır
    this.spawn(pos, {
      vel: new THREE.Vector3(rand(-2, 2), rand(10, 14), rand(-2, 2)),
      // (uzun sütunda ömürler geniş dağılır: tepe düz bir uçla değil, düzensiz ve dağınık biter)
      size: rand(6, heavy ? 10 : 8) * (1 + (scale - 1) * 0.3), life: rand(18, 24) * scale * (scale > 1 ? rand(0.55, 1.35) : 1),
      color: heavy ? 0x3a3634 : PALETTE.smoke, end: heavy ? PALETTE.smokeDark : undefined, cool: 8, tint: 0.1,
      grow: (heavy ? 3.2 : 2.6) * scale ** 1.3, rise: 2.5, drag: 0.25,
      alpha: heavy ? 0.85 : 0.65, fadeIn: 0.02, fadeOut: scale > 1 ? 0.15 : undefined,
    });
    if (heavy) {
      this.spawn(_p.copy(pos).setY(pos.y - 9), {
        vel: _v.set(rand(-1, 1), rand(3, 6), rand(-1, 1)), size: rand(6, 11), life: rand(0.8, 1.4),
        color: PALETTE.fire[1], end: PALETTE.fire[2], bright: 1.3, glow: true, grow: 0.5, rise: 2, fadeIn: 0.1, fadeOut: 0.35,
      });
    }
  }
}

function randDir(): THREE.Vector3 {
  const v = new THREE.Vector3(rand(-1, 1), rand(-1, 1), rand(-1, 1));
  if (v.lengthSq() < 1e-4) v.set(0, 1, 0);
  return v.normalize();
}

/**
 * İz mermisi çizgisi: gölgelendiricide kameraya dönük şerit. Örnek matrisinde yalnız merminin yeri (öteleme) ve
 * uçuş yönü (z sütunu) var; şeridin eni ve boyu derinlikten hesaplanır: yakında gerçek ölçüde ince (~10 cm parıltı,
 * bir karede aldığı yol kadar uzun), uzakta en az ~2 piksel en ve ~12 piksel boy (strateji görünümünde de seçilir).
 * Kesit yumuşak: ortası beyaza yakın sıcak çekirdek, kenarı renkli hale; baş yuvarlak, kuyruk söner. Karışım yarı
 * eklemeli: parlak gökte de görünür, sisle eklemeli kısım söner.
 */
function tracerShader(shader: { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string }, u: Record<string, THREE.IUniform>): void {
  linkAtmosphere(shader);
  Object.assign(shader.uniforms, u);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nuniform vec2 trPx;\nvarying vec4 vTr;')
    .replace(
      '#include <project_vertex>',
      /* glsl */ `
      vec4 hv = viewMatrix * vec4( instanceMatrix[ 3 ].xyz, 1.0 );
      vec3 dv = normalize( mat3( viewMatrix ) * instanceMatrix[ 2 ].xyz );
      float depth = max( - hv.z, 0.5 );
      // Bu derinlikte bir pikselin metre karşılığı
      float pxm = trPx.x * depth;
      float w = max( 0.1, pxm * 2.2 ) * trPx.y;
      float len = max( 14.0, pxm * 12.0 ) * ( 0.5 + 0.5 * trPx.y );
      vec3 side = cross( dv, normalize( hv.xyz ) );
      float sl = length( side );
      side = sl > 1e-3 ? side / sl : vec3( 1.0, 0.0, 0.0 );
      // Kameraya çok yakın geçen mermi ekranı kaplamasın; çok uzaktaki soluklaşır. w: gerçek en / çizilen en (en
      // piksel sınırına dayanınca kesit dolu çizilir, yoksa 2 piksellik çizgide yumuşak kenar ortayı söndürür)
      vTr = vec4( position.x * 2.0, position.y, smoothstep( 2.0, 8.0, depth ) * ( 1.0 - 0.6 * smoothstep( 6000.0, 14000.0, depth ) ),
        clamp( 0.1 * trPx.y / w, 0.0, 1.0 ) );
      vec4 mvPosition = vec4( hv.xyz - dv * len * position.y + side * w * position.x, 1.0 );
      gl_Position = projectionMatrix * mvPosition;`,
    );
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying vec4 vTr;')
    .replace(
      '#include <color_fragment>',
      /* glsl */ `#include <color_fragment>
      float trX = abs( vTr.x );
      float trEdge = 1.0 - smoothstep( 0.6, 1.0, trX );
      float trCore = mix( trEdge * 0.4, exp( - trX * trX * 14.0 ), vTr.w );
      float trHalo = mix( trEdge, exp( - trX * trX * 3.5 ) * trEdge, vTr.w );
      float trHead = smoothstep( 0.0, 0.03, vTr.y );
      float trTail = pow( 1.0 - vTr.y, 1.4 );
      diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 1.0, 0.96, 0.86 ), trCore * 0.75 ) * 2.2;
      diffuseColor.a = ( 0.45 * trHalo + 0.55 * trCore ) * trHead * trTail * vTr.z;`,
    )
    .replace(
      '#include <premultiplied_alpha_fragment>',
      `#include <premultiplied_alpha_fragment>
      #ifdef USE_FOG
        gl_FragColor.rgb *= 1.0 - fogFactor * 0.5;
      #endif
      gl_FragColor.a *= 0.5;`,
    );
}

/**
 * İz mermileri: her mermi kameraya dönük parlak bir çizgi (tek InstancedMesh, şerit gölgelendiricide kurulur).
 * Takım renginde hafif ton farkı.
 */
export class Tracers {
  readonly mesh: THREE.InstancedMesh;
  /** Parlama ışığı ikizi (bloom.ts glowTwin; ana ağın çocuğu: iz mermileri kapanınca o da gizlenir). */
  private readonly twin: THREE.InstancedMesh;
  private readonly colors = PALETTE.tracer.map((c) => new THREE.Color(c));
  private readonly aaColor = new THREE.Color(0xffc27a);
  private readonly u = { trPx: { value: new THREE.Vector2(0.002, 1) } };

  constructor(private readonly max = 5000) {
    // x: −0,5..0,5 en, y: 0 (baş, merminin yeri) .. 1 (kuyruk)
    const geo = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
    const mat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, side: THREE.DoubleSide, forceSinglePass: true });
    mat.onBeforeCompile = (s) => tracerShader(s, this.u);
    mat.customProgramCacheKey = () => 'tracer';
    this.mesh = new THREE.InstancedMesh(geo, mat, max);
    this.mesh.count = 0;
    this.mesh.frustumCulled = false;
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.setColorAt(0, new THREE.Color(1, 1, 1));
    // Dumandan sonra: duman derinlik yazmaz, önce çizilen iz mermisinin üstünü örterdi
    this.mesh.renderOrder = 5;
    this.twin = glowTwin(this.mesh, glowTwinMaterial({ side: THREE.DoubleSide, forceSinglePass: true }, (s) => tracerShader(s, this.u), 'tracer'));
    this.mesh.add(this.twin);
  }

  /** Parlama ışığı açık mı (gameRenderer her karede verir). */
  set bloom(on: boolean) {
    this.twin.visible = on;
  }

  /**
   * scale: ayarlardaki iz kalınlığı; viewH: ekran yüksekliği (CSS piksel); shift: merminin çizimdeki kayması (uçaksavar
   * mermisi namlu ucundan çıkar: gameRenderer.ts tracerShift).
   */
  update(bullets: Bullet[], scale: number, cam: THREE.PerspectiveCamera, viewH: number, shift?: (b: Bullet, out: THREE.Vector3) => boolean): void {
    const n = Math.min(bullets.length, this.max);
    this.u.trPx.value.set((2 * Math.tan((cam.fov * Math.PI) / 360)) / Math.max(viewH, 1), scale);
    const a = this.mesh.instanceMatrix.array as Float32Array;
    for (let i = 0; i < n; i++) {
      const b = bullets[i];
      _dir.copy(b.vel).normalize();
      const o = i * 16;
      a.fill(0, o, o + 16);
      a[o + 8] = _dir.x;
      a[o + 9] = _dir.y;
      a[o + 10] = _dir.z;
      if (shift && b.born !== undefined && shift(b, _shift)) _shift.add(b.pos);
      else _shift.copy(b.pos);
      a[o + 12] = _shift.x;
      a[o + 13] = _shift.y;
      a[o + 14] = _shift.z;
      a[o + 15] = 1;
      this.mesh.setColorAt(i, b.ownerId < 0 ? this.aaColor : this.colors[b.team] ?? this.colors[0]);
    }
    this.mesh.count = n;
    this.twin.count = n;
    markUsed(this.mesh, n);
  }
}

/** Küçük roketin motor alevi: kuyruktan geriye uzanan, ucunda sönen dar dil (roketle aynı ölçüde, z = uçuş yönü). */
function rocketFlameGeometry(): THREE.BufferGeometry {
  const rows = [
    [-0.92, 0.07, 2.0, 1.75, 1.2, 1],
    [-1.5, 0.19, 1.9, 1.25, 0.6, 0.95],
    [-2.8, 0.15, 1.6, 0.75, 0.24, 0.75],
    [-5.2, 0.03, 1.1, 0.4, 0.12, 0],
  ];
  const N = 6;
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  rows.forEach(([z, r, cr, cg, cb, a], i) => {
    for (let j = 0; j < N; j++) {
      const t = (j / N) * Math.PI * 2;
      pos.push(Math.cos(t) * r, Math.sin(t) * r, z);
      col.push(cr, cg, cb, a);
      if (i === 0) continue;
      const p = (i - 1) * N + j, q = (i - 1) * N + ((j + 1) % N);
      idx.push(p, p + N, q, q, p + N, q + N);
    }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  g.setIndex(idx);
  return g;
}

/** Roketler: RP-3 gövdesi (munitions.ts) + duman izi; gondoldan atılanlar küçük, motoru yanarken kuyruğunda alev. */
export class RocketViews {
  readonly mesh: THREE.InstancedMesh;
  private readonly flame: THREE.InstancedMesh;

  constructor(private readonly max = 400) {
    this.mesh = new THREE.InstancedMesh(
      rocketGeometry(),
      new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.2, roughness: 0.6 }),
      max,
    );
    this.mesh.count = 0;
    this.mesh.frustumCulled = false;
    this.flame = new THREE.InstancedMesh(
      rocketFlameGeometry(),
      new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide }),
      max,
    );
    this.flame.count = 0;
    this.flame.frustumCulled = false;
    this.flame.visible = false;
    this.mesh.add(this.flame);
  }

  update(rockets: Rocket[], vis: number, effects: Effects, emit: boolean): void {
    let fl = 0;
    const n = Math.min(rockets.length, this.max);
    for (let i = 0; i < n; i++) {
      const r = rockets[i];
      _dir.copy(r.vel).normalize();
      _q.setFromUnitVectors(_z, _dir);
      const sc = Math.min(Math.max(vis, 1), 12) * (r.pod ? 0.65 : 1);
      _s.set(sc, sc, sc);
      _m.compose(r.pos, _q, _s);
      this.mesh.setMatrixAt(i, _m);
      if (r.pod && r.burn > 0) this.flame.setMatrixAt(fl++, _m);
      if (!emit) continue;
      if (!r.pod) effects.trail(r, 0, r.pos, Math.min(vis, 5), 'rocket', r.vel);
      else if (r.burn > 0) effects.streak(r, r.pos, Math.min(vis, 4));
    }
    this.mesh.count = n;
    markUsed(this.mesh, n);
    this.flame.count = fl;
    this.flame.visible = fl > 0;
    if (fl) markUsed(this.flame, fl);
  }
}

interface DebrisPiece {
  pos: THREE.Vector3;
  vel: THREE.Vector3;
  rot: THREE.Euler;
  spin: THREE.Vector3;
  size: THREE.Vector3;
  /** Kalan yanma süresi (sn): yanarken alev ve kara duman izi, sonra bir süre yalnız duman. */
  burn: number;
  /** Yanması bittikten sonra duman bırakacağı süre. */
  smolder: number;
  age: number;
  /** Kopan kanat parçası (ayrı biçim ve renk). */
  wing: boolean;
  /** Hava direnci (1/sn): ince sac yaprak gibi yavaş düşer. */
  drag: number;
  /** Renk (SHARD_COLORS sırası; yanan parça kararmış). */
  tint: number;
}

/**
 * Sac parçası: düzensiz altıgen levha, ortasından bükük (kopmuş kaplama). İki yüzlü, düz gölgeli; boy birim, ölçek örnekte.
 * Eskiden birim kutuydu: yakından karton kutu gibi duruyordu.
 */
function shardGeometry(): THREE.BufferGeometry {
  const rim: [number, number][] = [[0.5, 0.05], [0.28, 0.42], [-0.12, 0.5], [-0.5, 0.18], [-0.38, -0.36], [0.1, -0.5], [0.42, -0.3]];
  const pos: number[] = [];
  // Bükülme: x > 0 yarısı yukarı kalkar
  const y = (x: number, z: number) => (x > 0 ? x * 0.45 : 0) + z * z * 0.12;
  for (let i = 0; i < rim.length; i++) {
    const [ax, az] = rim[i];
    const [bx, bz] = rim[(i + 1) % rim.length];
    pos.push(0, 0, 0, ax, y(ax, az), az, bx, y(bx, bz), bz);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}

/** Parça renkleri: çıplak alüminyum, boyalı (koyu yeşil, mavi-gri), yanmış koyu. */
const SHARD_COLORS = [0xb8bcc0, 0x9a9ea3, 0x5f6a48, 0x7d8a96, 0x3d3836].map((c) => new THREE.Color(c));

/**
 * Kopan kanat: uca doğru daralan, incelen ve geriye açılı yassı parça (x açıklık, z veter, y kalınlık; kök x = −0,5).
 * Eskiden düz kutuydu: koyu, keskin köşeli bir levha gibi duruyordu.
 */
function wingPieceGeometry(): THREE.BufferGeometry {
  const g = new THREE.BoxGeometry(1, 1, 1, 2, 1, 1);
  const pos = g.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const k = pos.getX(i) + 0.5;
    const chord = 1 - 0.55 * k;
    pos.setZ(i, pos.getZ(i) * chord - 0.18 * k);
    // Profil: hücum kenarı (z > 0) kalın ve yuvarlak, firar kenarı ince
    const front = pos.getZ(i) > -0.18 * k;
    pos.setY(i, pos.getY(i) * (1 - 0.5 * k) * (front ? 1 : 0.35));
  }
  g.computeVertexNormals();
  return g;
}

/** Aynı anda çizilen en çok kanat paneli. */
const WING_MAX = 160;

/** Enkaz: infilak eden ya da parçalanan uçaktan kopan, dönerek düşen parçalar (görsel). */
const _e = new THREE.Euler();

export class Debris {
  /** Küçük parçalar ve kopan kanatlar (iki çizim). */
  readonly mesh = new THREE.Group();
  private readonly bits: THREE.InstancedMesh;
  private readonly wings: THREE.InstancedMesh;
  private pieces: DebrisPiece[] = [];

  constructor(private readonly max = 600) {
    const make = (geo: THREE.BufferGeometry, mat: THREE.Material, n: number) => {
      const m = new THREE.InstancedMesh(geo, mat, n);
      m.count = 0;
      m.frustumCulled = false;
      m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      return m;
    };
    this.bits = make(shardGeometry(), new THREE.MeshLambertMaterial({ flatShading: true, side: THREE.DoubleSide }), max);
    this.bits.setColorAt(0, SHARD_COLORS[0]);
    this.bits.instanceColor!.setUsage(THREE.DynamicDrawUsage);
    // Kanat: boyalı ya da çıplak metal ortalaması, açık gri; iki yüz de görünsün (ince parça döner)
    this.wings = make(wingPieceGeometry(), new THREE.MeshLambertMaterial({ color: 0xb4b7ba, side: THREE.DoubleSide }), WING_MAX);
    this.mesh.add(this.bits, this.wings);
  }

  clear(): void {
    this.pieces.length = 0;
    this.bits.count = 0;
    this.wings.count = 0;
  }

  /**
   * count parça; size ≈ parça boyu (m). count = 1 ise kopan kanat: tek büyük levha yerine birkaç ince kanat paneli. Uçağın
   * modeli kanadını yitirmediği için kanat boyunda tek levha (B-17'de 14 × 5 m) gökte koyu bir dikdörtgen gibi duruyordu.
   */
  /**
   * Sac parçaları: verilen sayının üç katı, boyun yarısı (çok sayıda küçük parça büyük kutulardan gerçekçi). Yanan
   * patlamada en çok üç parça yanar ve kollar gibi uzanan duman izi bırakır (hepsi yansa gök dumanla dolardı).
   */
  spawn(pos: THREE.Vector3, vel: THREE.Vector3, count: number, size: number, burning: boolean): void {
    const wingPiece = count === 1;
    const n = wingPiece ? 3 + Math.floor(Math.random() * 2) : count * 3;
    let fires = burning ? (wingPiece ? n : Math.min(3, Math.ceil(n * 0.3))) : 0;
    for (let i = 0; i < n && this.pieces.length < this.max; i++) {
      const lit = fires-- > 0;
      // Yanan parça ağır ve hızlı (yakıtlı gövde parçası), sac hafif
      const v = vel.clone().add(randDir().multiplyScalar(lit ? rand(18, 35) : rand(5, 22)));
      const s = wingPiece
        ? new THREE.Vector3(size * rand(0.16, 0.28), Math.max(0.06, size * 0.008), size * rand(0.09, 0.15))
        : new THREE.Vector3(rand(0.6, 1.4), rand(0.6, 1.2), rand(0.5, 1.1)).multiplyScalar(size * (lit ? 0.7 : 0.5));
      this.pieces.push({
        pos: pos.clone().add(randDir().multiplyScalar(size * 0.3)), vel: v, rot: new THREE.Euler(rand(0, 6), rand(0, 6), rand(0, 6)),
        spin: new THREE.Vector3(rand(-6, 6), rand(-6, 6), rand(-6, 6)), size: s,
        burn: lit ? rand(3, 8) : 0, smolder: lit ? rand(2, 5) : 0, age: 0, wing: wingPiece,
        drag: wingPiece ? 0.5 : lit ? 0.3 : 0.9, tint: lit ? 4 : Math.floor(Math.random() * 4),
      });
    }
  }

  update(dt: number, effects: Effects, emit: boolean, scale: number): void {
    let w = 0;
    for (const p of this.pieces) {
      p.age += dt;
      // Parçalar hızla yavaşlar (yüksek sürükleme), sonra düşer
      p.vel.multiplyScalar(Math.exp(-p.drag * dt));
      p.vel.y -= G * dt;
      p.pos.addScaledVector(p.vel, dt);
      p.rot.x += p.spin.x * dt;
      p.rot.y += p.spin.y * dt;
      p.rot.z += p.spin.z * dt;
      if (emit && (p.burn > 0 || p.smolder > 0)) {
        if (p.burn > 0) p.burn -= dt;
        else p.smolder -= dt;
        // İnce kol: ana bulutun yanında yanan parçanın izi ince kalır
        effects.trail(p, 0, p.pos, Math.min(scale, 6) * 0.4, p.burn > 0 ? 'burning' : 'damaged', p.vel);
      }
      if (p.pos.y <= groundLevel(p.pos.x, p.pos.z) || p.age > 90) {
        // Küçük sac sessizce düşer; büyük ve yanan parça toz kaldırır
        if (emit && (p.wing || p.tint === 4 || Math.random() < 0.3)) effects.groundHit(p.pos, Math.min(scale, 4), false);
        continue;
      }
      this.pieces[w++] = p;
    }
    this.pieces.length = w;
    const k = Math.min(Math.max(scale, 1), 6);
    let nb = 0;
    let nw = 0;
    for (let i = 0; i < w; i++) {
      const p = this.pieces[i];
      // Kanat yavaş döner (yassı parça havada süzülerek yuvarlanır)
      _q.setFromEuler(p.wing ? _e.set(p.rot.x * 0.35, p.rot.y * 0.2, p.rot.z * 0.35) : p.rot);
      _s.copy(p.size).multiplyScalar(k);
      _m.compose(p.pos, _q, _s);
      if (p.wing) {
        if (nw < WING_MAX) this.wings.setMatrixAt(nw++, _m);
      } else {
        this.bits.setColorAt(nb, SHARD_COLORS[p.tint]);
        this.bits.setMatrixAt(nb++, _m);
      }
    }
    this.bits.count = nb;
    this.wings.count = nw;
    markUsed(this.bits, nb);
    markUsed(this.wings, nw);
  }
}

/** Paraşütler: beyaz kubbe ve altında küçük asılı pilot. */
export class ParachuteViews {
  readonly group = new THREE.Group();
  private readonly canopy: THREE.InstancedMesh;
  private readonly pilot: THREE.InstancedMesh;

  constructor(private readonly max = 120) {
    this.canopy = new THREE.InstancedMesh(
      // Askı ipleri kubbe biriminde: etekten pilotun omuzlarına (kubbe pilotun 5,5 m üstünde, yarıçapı 4,2 m)
      canopyGeometry(0.8),
      new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }),
      max,
    );
    this.pilot = new THREE.InstancedMesh(jumperGeometry(), new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }), max);
    for (const m of [this.canopy, this.pilot]) {
      m.count = 0;
      m.frustumCulled = false;
      m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      this.group.add(m);
    }
  }

  update(list: Parachute[], scale: number): void {
    const k = Math.min(Math.max(scale, 1), 10);
    let n = 0;
    for (const p of list) {
      if (n >= this.max || p.t < 0) continue;
      const open = Math.min(1, Math.max(0, (p.t - 2) / 1.2));
      _q.identity();
      _s.setScalar(4.2 * k * Math.max(open, 0.05));
      _p.copy(p.pos).setY(p.pos.y + 5.5 * k);
      _m.compose(_p, _q, _s);
      this.canopy.setMatrixAt(n, _m);
      _s.setScalar(k);
      _m.compose(p.pos, _q, _s);
      this.pilot.setMatrixAt(n, _m);
      n++;
    }
    this.canopy.count = n;
    this.pilot.count = n;
    markUsed(this.canopy, n);
    markUsed(this.pilot, n);
  }
}
